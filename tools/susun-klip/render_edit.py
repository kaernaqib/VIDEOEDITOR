"""Editor Susun Klip (doc timelines/<key> dengan "edit": 1): penukar pelan, semakan dan render.

usage:
  PY render_edit.py from-montage plan.json library.json songs.json SONG_ID SONG_START out_doc.json [--key KEY] [--note TEKS] [--grade forest]
  PY render_edit.py check  doc.json library.json
  PY render_edit.py render doc.json library.json songs.json out.mp4 [--folder DIR] [--song FAIL] [--draft]
  (semua JSON boleh terus dari db_get / db_list as_file; --song = fail lagu, cth asset yang diambil dengan read_asset)

doc (satu format untuk semua gaya; dia ubah dalam editor, renderer baca terus):
  items [{id, clip, in, out, fx: ["zin"|"zout"|"punch"|"flash"|"fast"], vol 0-1}]   klip ikut urutan; vol = bunyi asal
  texts [{id, t, d, small, big, y 0-1 (atas blok teks), size 0.5-1.6}]       teks besar kuning + baris kecil putih
  subs  [{id, t, d, text}], subY 0-1                                         subtitle putih di bawah muka
  music {id, start, vol} atau null                                           lagu dari koleksi db music/<id>
  grade "default" | "cinematic" | "none" (lama, satu tetapan untuk semua klip)
        atau nama look skill color-grade ("forest", "clean", look dari `learn`; "forest@0.6" = kekuatan):
        setiap klip dibetulkan sendiri dulu, baru look. Teks dan subtitle tak terusik.
  base  {items, texts, subs, subY, music, grade}                             versi terakhir yang Claude render
songs.json: {"<id>": {"title", "file" (laluan penuh), "gid" (id Drive, pilihan), "bpm", "phase"}}

Rupa beat-montage sama macam skills/beat-montage/scripts/montage.py (grade, zoom, kad teks, -14 LUFS).
"""
import argparse, json, os, subprocess, sys
from concurrent.futures import ThreadPoolExecutor

FPS = 30
HERE = os.path.dirname(os.path.abspath(__file__))
GRADES = {
    "none": "null",
    "default": "eq=contrast=1.06:saturation=1.12",
    "cinematic": ("eq=contrast=1.06:saturation=0.9:gamma=0.97,"
                  "colorbalance=rs=-0.06:gs=0.0:bs=0.07:rm=0.03:gm=-0.01:bm=-0.02:rh=0.05:gh=-0.01:bh=-0.05,"
                  "curves=master='0/0.03 0.2/0.16 0.5/0.5 0.8/0.84 1/0.96',vignette=PI/5.5,noise=alls=3:allf=t"),
}


def load(p, many=False):
    """JSON biasa, atau fail db_get / db_list (as_file): satu dokumen {id, data} setiap baris. many = pulangkan {id: data}."""
    txt = open(p, encoding="utf-8").read()
    try:
        rows = [json.loads(txt)]
    except json.JSONDecodeError:
        rows = [json.loads(x) for x in txt.splitlines() if x.strip()]
    if many and all("id" in x and isinstance(x.get("data"), dict) for x in rows):
        return {x["id"]: x["data"] for x in rows}
    d = rows[0]
    return d["data"] if isinstance(d.get("data"), dict) else d


def run(cmd, **kw):
    r = subprocess.run(cmd, stdin=subprocess.DEVNULL, capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=600, **kw)
    if r.returncode:
        raise RuntimeError("ffmpeg gagal: " + r.stderr[-1500:])
    return r


def seg(it):
    return it["out"] - it["in"]


def speed(it):
    """fast: out - in kekal panjang atas timeline; footage dimainkan 1.6x (guna 1.6x sumber dari "in")."""
    return 1.6 if "fast" in (it.get("fx") or []) else 1.0


def color_grade(name):
    """(modul grade, look, kekuatan) untuk look skill color-grade, None untuk tiga grade lama"""
    if (name or "default") in GRADES:
        return None
    d = next((x for x in (os.path.join(HERE, "..", "..", "skills", "color-grade", "scripts"),
                          os.path.expanduser("~/.claude/skills/color-grade/scripts")) if os.path.exists(os.path.join(x, "grade.py"))), None)
    if not d:
        sys.exit("skill color-grade tak jumpa")
    if d not in sys.path:
        sys.path.insert(0, d)
    import grade as cg
    cg.load_learned()
    look, _, k = name.partition("@")
    if look not in cg.LOOKS:
        sys.exit(f"warna '{name}' tak dikenali. Ada: {', '.join([*GRADES, *cg.LOOKS])}")
    return cg, look, k


def ranges(items):
    """julat footage untuk diukur bagi setiap item. Potongan bersambung dari klip sama kongsi julat, supaya warna tak melompat bila klip dipotong dua."""
    R, by = {}, {}
    for i, it in enumerate(items):
        by.setdefault(it["clip"], []).append((it["in"], it["in"] + seg(it) * speed(it), i))
    for L in by.values():
        L.sort(); g, end = [], -9
        for a, b, i in L + [(1e9, 1e9, None)]:
            if a > end + 1 and g:
                for j in g:
                    R[j] = (start, end)
                g = []
            if not g:
                start, end = a, b
            g.append(i); end = max(end, b)
    return R


def full_range(src):
    r = run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=color_range", "-of", "csv=p=0", src])
    return r.stdout.strip().strip(",").startswith("pc")


def from_montage(a):
    P, lib, songs = load(a.plan), load(a.lib), load(a.songs, many=True)
    # pelan lama guna nombor klip 1.. ikut nama fail MOV; library susun ikut nama fail juga
    vids = [c for c in lib["clips"] if c.get("kind") != "photo"]
    items = []
    for i, s in enumerate(P["shots"]):
        c = vids[s["c"] - 1]
        if s["s"] + s["d"] * speed(s) > c["dur"] + 0.05:
            sys.exit(f"klip {i + 1} melebihi panjang {c['name']} ({c['dur']} s): nombor klip tak padan?")
        items.append({"id": f"k{i + 1:02d}", "clip": c["id"], "in": s["s"], "out": round(s["s"] + s["d"], 4), "fx": s.get("fx", []), "vol": s.get("vol", 0)})
    texts = [{"id": f"t{i + 1:02d}", "t": t["t0"], "d": round(t["t1"] - t["t0"], 3), "small": t.get("small", ""), "big": t.get("big", ""),
              "y": round(t.get("y", 300) / 1920, 4), "size": 1} for i, t in enumerate(P.get("texts", []))]
    if a.song not in songs:
        sys.exit("lagu tiada dalam songs.json")
    core = {"items": items, "texts": texts, "subs": [], "subY": 0.76, "grade": a.grade or P.get("grade", "default"),
            "music": {"id": a.song, "start": float(a.start), "vol": P.get("music_vol", 0.9)}}
    doc = {"project": a.key, "edit": 1, "style": "beat-montage", "opts": {}, "note": "", **core, "base": json.loads(json.dumps(core)),
           "total": round(sum(map(seg, items)), 3), "status": None, "sentAt": None, "draft": None, "feedback": [], "claudeNote": a.note, "changes": []}
    json.dump(doc, open(a.out, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(f"{len(items)} klip, {len(texts)} teks, {doc['total']} s -> {a.out}")


def check(doc, lib, songs=None):
    """Amaran sebelum render. Senarai kosong = bersih."""
    clips, out, t = {c["id"]: c for c in lib["clips"]}, [], 0.0
    total = sum(map(seg, doc["items"]))
    if not doc["items"]:
        return ["tiada klip"]
    m = doc.get("music")
    song = (songs or {}).get(m["id"], {}) if m else {}
    used = {}
    for i, it in enumerate(doc["items"], 1):
        c = clips.get(it["clip"])
        if not c:
            out.append(f"klip {i}: {it['clip']} tiada dalam library"); continue
        if it["in"] < 0 or it["in"] + seg(it) * speed(it) > c["dur"] + 0.05 or seg(it) < 0.1:
            out.append(f"klip {i}: julat {it['in']:.2f}-{it['out']:.2f} di luar {c['name']} ({c['dur']} s)")
        for j, a, b in used.get(it["clip"], []):
            if it["in"] < b - 0.05 and it["out"] > a + 0.05:
                out.append(f"klip {i} mengulang footage klip {j} ({c['name']})")
        used.setdefault(it["clip"], []).append((i, it["in"], it["out"]))
        if song.get("bpm") and i > 1:
            beat = 60 / song["bpm"]
            off = (m["start"] + t - song.get("phase", 0)) % beat
            off = min(off, beat - off)
            if off > 0.06:
                out.append(f"potongan ke klip {i} pada {t:.2f} s lari {off:.2f} s dari beat")
        t += seg(it)
    for k, name in (("texts", "teks"), ("subs", "subtitle")):
        for x in doc.get(k) or []:
            if x["t"] + x["d"] > total + 0.05:
                out.append(f"{name} \"{(x.get('big') or x.get('small') or x.get('text') or '')[:30]}\" tamat {x['t'] + x['d']:.2f} s, video {total:.2f} s")
    if m and song.get("duration") and m["start"] + total > song["duration"]:
        out.append("lagu habis sebelum video tamat")
    return out


def render(doc, lib, songs, out, folder=None, draft=False):
    from PIL import Image, ImageDraw, ImageFont
    W, H = (720, 1280) if draft else (1080, 1920)
    k = W / 1080
    enc = ["-c:v", "libx264", "-preset", "veryfast" if draft else "medium", "-crf", "24" if draft else "18", "-pix_fmt", "yuv420p"]
    fonts = next(d for d in [os.environ.get("REEL_FONTS", ""), "D:/CLAUDE/kerja/_fonts", os.path.join(HERE, "..", "..", "assets", "fonts")] if d and os.path.isdir(d))
    clips = {c["id"]: c for c in lib["clips"]}
    folder = folder or lib["folder"]
    out = os.path.abspath(out)
    work = os.path.splitext(out)[0] + "_work"
    os.makedirs(work, exist_ok=True)
    cg = color_grade(doc.get("grade"))
    grade = GRADES["none" if cg else doc.get("grade") or "default"]
    span = ranges(doc["items"])
    # bingkai tepat: potongan dibundarkan dari jumlah terkumpul, jadi kekal atas beat
    jobs, t = [], 0.0
    for i, it in enumerate(doc["items"]):
        nf = round((t + seg(it)) * FPS) - round(t * FPS)
        jobs.append((i, it, nf)); t += seg(it)
    total = round(t * FPS) / FPS

    def part(job):
        i, it, nf = job
        c, fx, d = clips[it["clip"]], it.get("fx") or [], nf / FPS
        src, photo = os.path.join(folder, c["name"]), c.get("kind") == "photo"
        if photo and not fx:
            fx = ["zin"]
        zoom = next((f for f in fx if f in ("zin", "zout", "punch")), None)
        s = 2 if zoom else 1                      # zoompan perlu 2x supaya tak bergetar
        w, h = W * s, H * s
        fill = f"scale={w}:{h}:force_original_aspect_ratio=increase,crop={w}:{h}"
        base = fill if c["h"] >= c["w"] else (f"split[a][b];[a]{fill},boxblur={20 * s}:4,eq=brightness=-0.12[bg];[b]scale={w}:-2[fg];[bg][fg]overlay=0:(H-h)/2")
        z = {"zin": f"1+0.10*on/{nf}", "zout": f"1.10-0.10*on/{nf}", "punch": "if(lt(on,4),1.18-0.045*on,1.0)"}.get(zoom)
        # klip julat warna penuh (WhatsApp, gambar): tukar ke julat video, kalau tak ia jadi lebih kontras
        full = "scale=in_range=pc:out_range=tv:out_color_matrix=bt709,format=yuv420p," if photo or full_range(src) else ""
        lut = ""
        if photo:
            sys.path.insert(0, HERE)
            from prep_footage import open_photo
            jpg = f"{work}/photo{i:03d}.jpg"
            im = open_photo(src); im.thumbnail((3840, 3840)); im.save(jpg, quality=92)
        if cg:                                     # betulkan klip ni + look, terus pada footage asal (sebelum blur, zoom dan teks)
            G, name, strength = cg
            o = G.options(["lut", jpg if photo else src, "--look", name] + (["--strength", strength] if strength else []))
            C = G.Clip(o.clips[0], o, span=None if photo else (span[i][0], min(span[i][1], c["dur"])))
            C.lut(f"{work}/g{i:03d}.cube", C.parts[0]["c"])
            full, lut = "", f"{G.in_rgb(C.i, 'gbrp10le')},lut3d=g{i:03d}.cube:interp=tetrahedral,{G.TO_YUV},"
        vf = f"setpts=(PTS-STARTPTS)/{speed(it)},fps={FPS},{full}{lut}{base}"
        if z:
            vf += f",zoompan=z='{z}':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d=1:s={W}x{H}:fps={FPS}"
        if cg:
            vf += "," + G.finish(o, W, H)
        # tag warna mesti sama pada semua potongan, kalau tak ffmpeg mula semula graf cantuman dan teks hilang
        vf += f",setsar=1,{grade},format=yuv420p,setparams=range=tv:color_primaries=bt709:color_trc=bt709:colorspace=bt709,tpad=stop_mode=clone:stop_duration=3"
        if "flash" in fx:
            vf += ",fade=t=in:st=0:d=0.16:color=white"
        if photo:
            vin = ["-loop", "1", "-framerate", str(FPS), "-t", f"{d + 0.3:.3f}", "-i", os.path.abspath(jpg)]
        else:
            vin = ["-ss", f"{it['in']:.4f}", "-t", f"{d * speed(it) + 0.3:.3f}", "-i", os.path.abspath(src)]
        vol = float(it.get("vol") or 0)
        au = f"[0:a]atempo={speed(it)},volume={vol},aresample=48000,aformat=channel_layouts=stereo[a0];[a0][1:a]amix=inputs=2:duration=longest:normalize=0[a]" if vol and c.get("audio") and not photo else "[1:a]anull[a]"
        p = f"{work}/p{i:03d}.mov"                # PCM: tiada sela priming AAC pada setiap potongan
        run(["ffmpeg", "-v", "error", "-y", "-threads", "4"] + vin + ["-f", "lavfi", "-t", f"{d + 0.3:.3f}", "-i", "anullsrc=r=48000:cl=stereo",
             "-filter_complex", f"[0:v]{vf}[v];{au}", "-map", "[v]", "-map", "[a]", "-frames:v", str(nf), "-t", f"{d:.5f}",
             "-c:v", "libx264", "-preset", "veryfast", "-crf", "16", "-pix_fmt", "yuv420p", "-threads", "4", "-c:a", "pcm_s16le", os.path.abspath(p)], cwd=work)
        return p

    with ThreadPoolExecutor(3) as ex:
        parts = list(ex.map(part, jobs))
    print(f"{len(parts)} klip siap", flush=True)
    open(f"{work}/list.txt", "w", encoding="utf-8").write("".join(f"file '{os.path.basename(p)}'\n" for p in parts))

    def font(size, wght):
        f = ImageFont.truetype(f"{fonts}/Montserrat-VF.ttf", max(8, round(size)))
        try:
            f.set_variation_by_axes([wght])
        except Exception:
            pass
        return f

    def card(tx, path):
        sz, lines = float(tx.get("size") or 1) * k, []
        for ln in (tx.get("small") or "").split("\n"):
            if ln:
                lines.append((ln, font(46 * sz, 600), (255, 255, 255)))
        for ln in (tx.get("big") or "").split("\n"):
            if ln:
                px = 104 * sz
                while font(px, 800).getlength(ln) > 960 * k and px > 50 * k:
                    px -= 4 * k
                lines.append((ln, font(px, 800), (255, 214, 0)))
        im = Image.new("RGBA", (W, round(120 * k) + sum(sum(f.getmetrics()) + 8 for _, f, _ in lines)), (0, 0, 0, 0))
        d, y = ImageDraw.Draw(im), 60 * k
        for txt, f, col in lines:
            x = (W - f.getlength(txt)) / 2
            for dx, dy in ((0, 5), (2, 6), (-2, 6)):
                d.text((x + dx * k, y + dy * k), txt, font=f, fill=(0, 0, 0, 150))
            d.text((x, y), txt, font=f, fill=col + (255,))
            y += sum(f.getmetrics()) + 6 * k
        im.save(path)

    def subcard(text, path):
        im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        d, f = ImageDraw.Draw(im), font(58 * k, 700)
        lines = []
        for raw in text.split("\n"):
            cur = ""
            for w in raw.split():
                if cur and f.getlength(cur + " " + w) > 900 * k:
                    lines.append(cur); cur = w
                else:
                    cur = (cur + " " + w).strip()
            if cur:
                lines.append(cur)
        lh = 70 * k
        y = H * float(doc.get("subY") or 0.76) - lh * len(lines) / 2
        for ln in lines:
            d.text((W / 2, y + lh / 2), ln, font=f, anchor="mm", fill=(255, 255, 255, 255), stroke_width=round(5 * k), stroke_fill=(0, 0, 0, 215))
            y += lh
        im.save(path)

    ins, fc, last, n = ["-f", "concat", "-safe", "0", "-i", "list.txt"], "", "[0:v]", 1
    for i, tx in enumerate(x for x in doc.get("texts") or [] if (x.get("small") or x.get("big")) and x["t"] < total):
        card(tx, f"{work}/text{i}.png")
        t0, t1 = float(tx["t"]), min(total, float(tx["t"]) + float(tx["d"]))
        ins += ["-i", f"text{i}.png"]             # penapis loop, bukan -loop 1: ffmpeg 9 tersekat dengan PNG berulang
        fc += (f"[{n}:v]format=rgba,loop={max(1, round((t1 - t0) * FPS))}:1:0,setpts=N/{FPS}/TB,fade=t=in:st=0:d=0.15:alpha=1,fade=t=out:st={max(0, t1 - t0 - 0.15):.3f}:d=0.15:alpha=1,setpts=PTS+{t0:.4f}/TB[t{i}];"
               f"{last}[t{i}]overlay=0:{round(float(tx.get('y', 0.135)) * H)}:enable='between(t,{t0:.3f},{t1:.3f})':eof_action=pass[v{i}];")
        last = f"[v{i}]"; n += 1
    subs = sorted((s for s in doc.get("subs") or [] if (s.get("text") or "").strip() and s["t"] < total), key=lambda s: s["t"])
    if subs:                                       # semua subtitle = satu trek gambar
        Image.new("RGBA", (W, H), (0, 0, 0, 0)).save(f"{work}/sub_blank.png")
        rows, cur = ["ffconcat version 1.0"], 0.0
        for i, s in enumerate(subs):
            a, b = max(cur, s["t"]), min(total, s["t"] + s["d"], subs[i + 1]["t"] if i + 1 < len(subs) else total)
            if b - a < 1 / FPS:
                continue
            if a > cur + 1e-3:
                rows += ["file 'sub_blank.png'", f"duration {a - cur:.4f}"]
            subcard(s["text"].strip(), f"{work}/sub{i}.png")
            rows += [f"file 'sub{i}.png'", f"duration {b - a:.4f}"]; cur = b
        rows += ["file 'sub_blank.png'", f"duration {max(0.1, total - cur + 0.5):.4f}", "file 'sub_blank.png'"]
        open(f"{work}/subs.ffconcat", "w").write("\n".join(rows) + "\n")
        ins += ["-f", "concat", "-safe", "0", "-i", "subs.ffconcat"]
        fc += f"[{n}:v]fps={FPS},format=rgba[sb];{last}[sb]overlay=0:0:eof_action=pass[vs];"
        last = "[vs]"; n += 1
    m, ain, afc = doc.get("music"), ["-f", "concat", "-safe", "0", "-i", "list.txt"], ""
    if m:
        s = songs[m["id"]]
        if not os.path.exists(s["file"]):
            if not s.get("gid"):
                sys.exit(f"fail lagu tiada: {s['file']}")
            sys.path.insert(0, HERE)
            from prep_footage import gdown_file
            s["file"] = gdown_file(s["gid"], f"{work}/song" + os.path.splitext(s["file"])[1])
        ain += ["-ss", f"{m['start']:.3f}", "-t", f"{total:.3f}", "-i", os.path.abspath(s["file"])]
        afc += (f"[1:a]aresample=48000,aformat=channel_layouts=stereo,afade=t=in:d=0.25,afade=t=out:st={max(0, total - 1.5):.3f}:d=1.5,volume={float(m.get('vol', 1))}[mus];"
               f"[0:a][mus]amix=inputs=2:duration=first:normalize=0[mx];")
        aud = "[mx]"
    else:
        aud = "[0:a]"
    silent = not m and not any(float(it.get("vol") or 0) for it in doc["items"])
    afc += f"{aud}{'anull' if silent else 'loudnorm=I=-14:TP=-1.5:LRA=11,aresample=48000'}[ao]"
    # video dan audio dua proses berasingan: satu graf besar boleh buntu (deadlock) dalam ffmpeg baru
    ff = ["ffmpeg", "-v", "error", "-y"]
    with ThreadPoolExecutor(2) as ex:
        v = ex.submit(run, ff + ["-reinit_filter", "0"] + ins + ["-filter_complex", fc + f"{last}null[vo]", "-map", "[vo]"] + enc + ["-r", str(FPS), "-t", f"{total:.4f}", "video.mp4"], cwd=work)
        s = ex.submit(run, ff + ain + ["-filter_complex", afc, "-map", "[ao]", "-c:a", "aac", "-b:a", "192k", "-t", f"{total:.4f}", "audio.m4a"], cwd=work)
        v.result(); s.result()
    run(ff + ["-i", "video.mp4", "-i", "audio.m4a", "-map", "0:v", "-map", "1:a", "-c", "copy", "-movflags", "+faststart", out], cwd=work)
    print("done", out, f"{total:.2f}s", f"{os.path.getsize(out) / 1e6:.1f} MB")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    sp = ap.add_subparsers(dest="cmd", required=True)
    p = sp.add_parser("from-montage")
    for x in ("plan", "lib", "songs", "song", "start", "out"):
        p.add_argument(x)
    p.add_argument("--key", default=""); p.add_argument("--note", default=""); p.add_argument("--grade", help="cth. forest")
    p = sp.add_parser("check"); p.add_argument("doc"); p.add_argument("lib"); p.add_argument("songs", nargs="?")
    p = sp.add_parser("render")
    for x in ("doc", "lib", "songs", "out"):
        p.add_argument(x)
    p.add_argument("--folder"); p.add_argument("--song"); p.add_argument("--draft", action="store_true")
    a = ap.parse_args()
    if a.cmd == "from-montage":
        from_montage(a)
    elif a.cmd == "check":
        w = check(load(a.doc), load(a.lib), load(a.songs, many=True) if a.songs else None)
        print("\n".join(w) or "bersih")
    else:
        d, l, s = load(a.doc), load(a.lib), load(a.songs, many=True)
        if a.song and d.get("music"):
            s[d["music"]["id"]]["file"] = a.song
        for w in check(d, l, s):
            print("AMARAN", w)
        render(d, l, s, a.out, a.folder, a.draft)
