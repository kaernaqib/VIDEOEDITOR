"""Prepare footage for Susun Klip: from a local folder (D:, G:) OR a Google Drive link (works in a cloud session).

usage:
  PY prep_footage.py ingest   --work DIR --title "Tajuk" (--folder PATH | --drive URL [--list files.json])
  PY prep_footage.py finalize --work DIR --urls urls.json
  PY prep_footage.py fetch    --lib library.json --dest DIR [--timeline timeline.json]

ingest   : (Drive) downloads the videos + photos into DIR/src, probes every file, skips broken ones,
           makes a 360p proxy per clip (DIR/proxy/cNNN.mp4) and one thumbnail sprite (DIR/sprite.jpg),
           photos (jpg/png/heic/webp) become an 8 s still proxy video, clip "kind": "photo";
           writes DIR/library.json (urls empty) and DIR/uploads.json (files to upload as Susun Klip assets).
           --drive takes a folder link or a file link; the folder must be "Anyone with the link".
           gdown lists at most 50 files per folder: for bigger folders list the files with the Drive
           connector and pass --list files.json ([{"id": "...", "name": "IMG_1.MOV"}, ...]).
finalize : urls.json maps the uploaded file (path relative to DIR, e.g. "proxy/c000.mp4", "sprite.jpg")
           to the asset url upload_asset returned; writes the final DIR/library.json, ready for db library/<key>.
fetch    : a fresh cloud session has no originals. Downloads (from Drive, by id) only the clips the
           timeline uses into DEST and prints the folder to pass to render_timeline.py --folder.
"""
import argparse, json, os, re, subprocess, sys

VIDEO_EXT = {".mp4", ".mov", ".m4v", ".mkv", ".avi", ".mts", ".webm", ".3gp"}
PHOTO_EXT = {".jpg", ".jpeg", ".png", ".heic", ".heif", ".webp"}
MEDIA_EXT = VIDEO_EXT | PHOTO_EXT
PHOTO_DUR = 8.0  # photo proxy length = longest a photo can be trimmed to in Susun Klip (added at 3 s)
TILE_W, TILE_H, COLS = 160, 90, 10


def run(cmd, check=True):
    r = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace")
    if check and r.returncode:
        raise RuntimeError(r.stderr[-1500:])
    return r


def drive_id(url):
    m = re.search(r"/folders/([\w-]+)", url) or re.search(r"/file/d/([\w-]+)", url) or re.search(r"[?&]id=([\w-]+)", url)
    return m.group(1) if m else None


def gdown_file(fid, out):
    import gdown
    if os.path.exists(out) and os.path.getsize(out) > 0:
        return out
    got = gdown.download(id=fid, output=out, quiet=True)
    if not got or not os.path.exists(out):
        raise RuntimeError(f"gagal muat turun {fid}: pastikan fail/folder 'Anyone with the link'")
    return out


def download_drive(url, listing, src):
    """Returns [(local_path, drive_id)]."""
    os.makedirs(src, exist_ok=True)
    files = []
    if listing:
        items = json.load(open(listing, encoding="utf-8"))
    elif "/folders/" in url:
        import gdown
        try:
            got = gdown.download_folder(url=url, output=src, quiet=True, skip_download=True)
        except TypeError:
            sys.exit("gdown terlalu lama: pip install -U gdown")
        except Exception as e:
            sys.exit(f"Folder Drive tak boleh dibaca ({type(e).__name__}). Tukar sharing folder ke 'Anyone with the link', "
                     "atau senaraikan fail dengan connector Drive dan guna --list.")
        if not got:
            sys.exit("Folder Drive tak boleh dibaca. Tukar sharing folder ke 'Anyone with the link'.")
        items = [{"id": g.id, "name": os.path.relpath(g.local_path, src)} for g in got]
        if len(items) >= 50:
            print("AMARAN: gdown baca 50 fail sahaja. Senaraikan folder dengan connector Drive dan guna --list.", flush=True)
    else:
        fid = drive_id(url)
        if not fid:
            sys.exit("Link Drive tak dikenali.")
        items = [{"id": fid, "name": None}]
    # skip macOS resource forks (._IMG.MOV) and non-video files
    items = [it for it in items if it.get("name") is None or (os.path.splitext(it["name"])[1].lower() in MEDIA_EXT
                                                              and not os.path.basename(it["name"]).startswith("._"))]
    for k, it in enumerate(items):
        name = it.get("name") or f"{it['id']}.mp4"
        out = os.path.join(src, name)
        os.makedirs(os.path.dirname(out), exist_ok=True)
        try:
            gdown_file(it["id"], out)
            files.append((out, it["id"]))
            print(f"muat turun {k + 1}/{len(items)} {name}", flush=True)
        except Exception as e:
            print(f"GAGAL {name}: {e}", flush=True)
    return files


def probe(path):
    r = run(["ffprobe", "-v", "error", "-show_streams", "-show_format", "-of", "json", path], check=False)
    if r.returncode:
        return None
    j = json.loads(r.stdout or "{}")
    v = next((s for s in j.get("streams", []) if s.get("codec_type") == "video"), None)
    if not v:
        return None
    w, h = int(v.get("width") or 0), int(v.get("height") or 0)
    rot = 0
    try:
        rot = int(float(v.get("tags", {}).get("rotate", 0)))
    except ValueError:
        pass
    for sd in v.get("side_data_list", []) or []:
        if "rotation" in sd:
            rot = int(float(sd["rotation"]))
    if abs(rot) % 180 == 90:
        w, h = h, w
    dur = float(j.get("format", {}).get("duration") or v.get("duration") or 0)
    audio = any(s.get("codec_type") == "audio" for s in j.get("streams", []))
    if w < 16 or h < 16 or dur < 0.3:
        return None
    return {"dur": round(dur, 3), "w": w, "h": h, "audio": audio}


def open_photo(path):
    """PIL image, upright (EXIF), RGB. HEIC needs pillow-heif."""
    from PIL import Image, ImageOps
    if os.path.splitext(path)[1].lower() in (".heic", ".heif"):
        try:
            import pillow_heif
            pillow_heif.register_heif_opener()
        except ImportError:
            raise RuntimeError("HEIC perlukan pillow-heif: pip install pillow-heif")
    im = Image.open(path)
    return ImageOps.exif_transpose(im).convert("RGB")


def photo_proxy(path, proxy):
    """Still photo -> PHOTO_DUR s silent 360p-ish video, so the page player/trim works unchanged."""
    im = open_photo(path)
    w, h = im.size
    k = 640 / max(w, h)
    small = im.resize((max(2, round(w * k / 2) * 2), max(2, round(h * k / 2) * 2)))
    jpg = proxy[:-4] + "_src.jpg"
    small.save(jpg, quality=88)
    run(["ffmpeg", "-v", "error", "-y", "-loop", "1", "-framerate", "30", "-t", str(PHOTO_DUR), "-i", jpg,
         "-f", "lavfi", "-t", str(PHOTO_DUR), "-i", "anullsrc=r=48000:cl=stereo", "-c:v", "libx264", "-preset", "veryfast",
         "-tune", "stillimage", "-crf", "28", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "32k", "-shortest", "-movflags", "+faststart", proxy])
    return {"dur": PHOTO_DUR, "w": w, "h": h, "audio": False, "kind": "photo"}


def ingest(a):
    work = os.path.abspath(a.work)
    os.makedirs(os.path.join(work, "proxy"), exist_ok=True)
    if a.drive:
        pairs = download_drive(a.drive, a.list, os.path.join(work, "src"))
        folder = os.path.join(work, "src")
    else:
        folder = a.folder
        pairs = []
        for root, _, names in os.walk(folder):
            for n in names:
                if os.path.splitext(n)[1].lower() in MEDIA_EXT and not n.startswith("._"):
                    pairs.append((os.path.join(root, n), None))
    pairs.sort(key=lambda p: os.path.relpath(p[0], folder).lower())
    clips, broken = [], []
    for path, gid in pairs:
        name = os.path.relpath(path, folder).replace("\\", "/")
        i = len(clips)
        cid = f"c{i:03d}"
        proxy = os.path.join(work, "proxy", f"{cid}.mp4")
        if os.path.splitext(path)[1].lower() in PHOTO_EXT:
            try:
                info = photo_proxy(path, proxy)
            except Exception as e:
                broken.append(name); print(f"ROSAK (gambar) {name}: {e}", flush=True); continue
        else:
            info = probe(path)
        if not info:
            broken.append(name); print(f"ROSAK {name}", flush=True); continue
        if info.get("kind") != "photo" and not os.path.exists(proxy):
            sc = "scale=-2:360" if info["w"] >= info["h"] else "scale=360:-2"
            try:
                run(["ffmpeg", "-v", "error", "-y", "-i", path, "-vf", f"{sc},fps=30", "-c:v", "libx264", "-preset", "veryfast", "-crf", "30",
                     "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "64k", "-ac", "2", "-movflags", "+faststart", proxy])
            except RuntimeError:
                broken.append(name); print(f"ROSAK (encode) {name}", flush=True); continue
        thumb = os.path.join(work, "proxy", f"{cid}.jpg")
        t = min(1.0, info["dur"] / 2)
        run(["ffmpeg", "-v", "error", "-y", "-ss", f"{t:.2f}", "-i", proxy, "-frames:v", "1", "-vf",
             f"scale={TILE_W}:{TILE_H}:force_original_aspect_ratio=decrease,pad={TILE_W}:{TILE_H}:(ow-iw)/2:(oh-ih)/2:color=0x111111", thumb], check=False)
        c = {"id": cid, "i": i, "name": name, **info, "url": ""}
        if gid:
            c["gid"] = gid
        clips.append(c)
        tag = "foto" if info.get("kind") == "photo" else f"{info['dur']:.1f}s"
        print(f"preview {i + 1}: {name} {tag} {info['w']}x{info['h']}", flush=True)
    if not clips:
        sys.exit("Tiada video yang boleh dibaca.")
    # sprite: COLS tiles per row, in clip order (Susun Klip reads background-position from c.i)
    from PIL import Image
    rows = (len(clips) + COLS - 1) // COLS
    sheet = Image.new("RGB", (COLS * TILE_W, rows * TILE_H), (17, 17, 17))
    for c in clips:
        p = os.path.join(work, "proxy", f"{c['id']}.jpg")
        if os.path.exists(p):
            sheet.paste(Image.open(p).convert("RGB"), ((c["i"] % COLS) * TILE_W, (c["i"] // COLS) * TILE_H))
    sheet.save(os.path.join(work, "sprite.jpg"), quality=82)
    lib = {"title": a.title, "folder": folder.replace("\\", "/"), "sprite": {"url": "", "cols": COLS, "w": TILE_W, "h": TILE_H}, "clips": clips}
    if a.drive:
        lib["source"] = {"type": "gdrive", "url": a.drive}
    json.dump(lib, open(os.path.join(work, "library.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    ups = ["sprite.jpg"] + [f"proxy/{c['id']}.mp4" for c in clips]
    json.dump(ups, open(os.path.join(work, "uploads.json"), "w"), indent=0)
    mb = sum(os.path.getsize(os.path.join(work, u)) for u in ups) / 1e6
    print(json.dumps({"clips": len(clips), "photos": sum(c.get("kind") == "photo" for c in clips), "broken": broken, "uploads": len(ups), "upload_mb": round(mb, 1),
                      "total_min": round(sum(c["dur"] for c in clips) / 60, 1)}, ensure_ascii=False))


def finalize(a):
    work = os.path.abspath(a.work)
    lib = json.load(open(os.path.join(work, "library.json"), encoding="utf-8"))
    urls = json.load(open(a.urls, encoding="utf-8"))
    norm = {k.replace("\\", "/").split(work.replace("\\", "/") + "/")[-1]: v for k, v in urls.items()}
    lib["sprite"]["url"] = norm.get("sprite.jpg", lib["sprite"]["url"])
    missing = []
    for c in lib["clips"]:
        c["url"] = norm.get(f"proxy/{c['id']}.mp4", c.get("url", ""))
        if not c["url"]:
            missing.append(c["id"])
    json.dump(lib, open(os.path.join(work, "library.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(json.dumps({"ok": not missing and bool(lib["sprite"]["url"]), "missing": missing}))


def fetch(a):
    lib = json.load(open(a.lib, encoding="utf-8"))
    lib = lib.get("data", lib)
    want = None
    if a.timeline:
        tl = json.load(open(a.timeline, encoding="utf-8"))
        tl = tl.get("data", tl)
        want = {it["clip"] for it in tl.get("items", [])}
    os.makedirs(a.dest, exist_ok=True)
    n = 0
    for c in lib["clips"]:
        if want is not None and c["id"] not in want:
            continue
        out = os.path.join(a.dest, c["name"])
        if os.path.exists(out) and os.path.getsize(out) > 0:
            continue
        if not c.get("gid"):
            sys.exit(f"{c['name']} tiada id Drive: library ni bukan dari Drive, render di PC.")
        os.makedirs(os.path.dirname(out), exist_ok=True)
        gdown_file(c["gid"], out)
        n += 1
        print(f"muat turun {c['name']}", flush=True)
    print(json.dumps({"folder": os.path.abspath(a.dest).replace("\\", "/"), "downloaded": n}))


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("ingest"); p.add_argument("--work", required=True); p.add_argument("--title", default="Susun Klip")
    g = p.add_mutually_exclusive_group(required=True); g.add_argument("--folder"); g.add_argument("--drive")
    p.add_argument("--list")
    p = sub.add_parser("finalize"); p.add_argument("--work", required=True); p.add_argument("--urls", required=True)
    p = sub.add_parser("fetch"); p.add_argument("--lib", required=True); p.add_argument("--dest", required=True); p.add_argument("--timeline")
    a = ap.parse_args()
    {"ingest": ingest, "finalize": finalize, "fetch": fetch}[a.cmd](a)
