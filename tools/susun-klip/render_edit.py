"""Editor Susun Klip (doc timelines/<key> dengan "edit": 1): penukar pelan, semakan dan render.

usage:
  PY render_edit.py from-montage plan.json library.json songs.json SONG_ID SONG_START out_doc.json [--key KEY] [--note TEKS]
  PY render_edit.py check  doc.json library.json
  PY render_edit.py render doc.json library.json songs.json out.mp4 [--folder DIR] [--song FAIL] [--draft] [--cache DIR] [--fresh]
  (semua JSON boleh terus dari db_get / db_list as_file; --song = fail lagu, cth asset yang diambil dengan read_asset)

doc (satu format untuk semua gaya; dia ubah dalam editor, renderer baca terus):
  items [{id, clip, in, out, fx: ["zin"|"zout"|"punch"|"flash"|"fast"], vol 0-1}]   klip ikut urutan; vol = bunyi asal
  texts [{id, t, d, small, big, y 0-1 (atas blok teks), size 0.5-1.6}]       teks besar kuning + baris kecil putih
  subs  [{id, t, d, text}], subY 0-1                                         subtitle putih di bawah muka
  music {id, start, vol} atau null                                           lagu dari koleksi db music/<id>
  grade "default" | "cinematic" | "none"
  base  {items, texts, subs, subY, music, grade}                             versi terakhir yang Claude render
songs.json: {"<id>": {"title", "file" (laluan penuh), "gid" (id Drive, pilihan), "bpm", "phase"}}

Render ikut bahagian: setiap klip (c_*) dan setiap klip + teks (v_*) disimpan dalam cache ("_cache" sebelah out.mp4).
Nama fail = hash arahan ffmpeg + isi footage, jadi cuma yang berubah dirender semula; audio sentiasa dicampur semula (cepat).
Guna folder output yang sama untuk semua versi. --fresh = abaikan cache. Fail tak dipakai 14 hari dibuang sendiri.

Rupa beat-montage sama macam skills/beat-montage/scripts/montage.py (grade, zoom, kad teks, -14 LUFS).
"""
import argparse, functools, hashlib, json, math, os, re, shutil, subprocess, sys, time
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


@functools.lru_cache(None)
def full_range(src):
    r = run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=color_range", "-of", "csv=p=0", src])
    return r.stdout.strip().strip(",").startswith("pc")


@functools.lru_cache(None)
def fingerprint(src):
    """Isi fail (saiz + hujung-hujung), bukan tarikh: footage yang dimuat turun semula kekal sama."""
    n = os.path.getsize(src)
    h = hashlib.sha1(str(n).encode())
    with open(src, "rb") as f:
        h.update(f.read(1 << 20))
        f.seek(max(0, n - (1 << 20)))
        h.update(f.read())
    return h.hexdigest()


def digest(*x):
    return hashlib.sha1(json.dumps(x, ensure_ascii=False).encode("utf-8")).hexdigest()[:20]


def frames(path):
    r = run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-count_packets", "-show_entries", "stream=nb_read_packets", "-of", "csv=p=0", path])
    return int(r.stdout.strip().strip(",") or 0)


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
    core = {"items": items, "texts": texts, "subs": [], "subY": 0.76, "grade": P.get("grade", "default"),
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


def render(doc, lib, songs, out, folder=None, draft=False, cache=None, fresh=False):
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
    cache = os.path.abspath(cache or os.path.join(os.path.dirname(out), "_cache"))
    os.makedirs(cache, exist_ok=True)
    made = set()

    def cached(name, build):
        """build(tmp) dipanggil hanya kalau fail belum ada; tulis ke tmp dulu supaya render yang terputus tak tinggal fail rosak."""
        path = os.path.join(cache, name)
        if os.path.exists(path) and (not fresh or name in made):
            os.utime(path)
            return path
        tmp = os.path.join(cache, f"tmp{os.getpid()}_{name}")
        build(tmp)
        os.replace(tmp, path)
        made.add(name)
        return path

    grade = GRADES[doc.get("grade") or "default"]
    # bingkai tepat: potongan dibundarkan dari jumlah terkumpul, jadi kekal atas beat
    jobs, t = [], 0.0
    for i, it in enumerate(doc["items"]):
        nf = round((t + seg(it)) * FPS) - round(t * FPS)
        jobs.append((i, it, nf)); t += seg(it)
    total = round(t * FPS) / FPS

    def plan(it):
        """Arahan ffmpeg untuk satu klip, tanpa kedudukan dalam timeline: alih klip = guna semula."""
        # bundar terkumpul boleh beza satu bingkai ikut kedudukan: render lebih, potong kemudian
        nf = math.ceil(seg(it) * FPS - 1e-6) + 1
        c, fx, d = clips[it["clip"]], it.get("fx") or [], nf / FPS
        src, photo = os.path.join(folder, c["name"]), c.get("kind") == "photo"
        if photo and not fx:
            fx = ["zin"]
        zoom = next((f for f in fx if f in ("zin", "zout", "punch")), None)
        s = 2 if zoom else 1                      # zoompan perlu 2x supaya tak bergetar
        w, h = W * s, H * s
        fill = f"scale={w}:{h}:force_original_aspect_ratio=increase,crop={w}:{h}"
        base = fill if c["h"] >= c["w"] else (f"split[a][b];[a]{fill},boxblur={20 * s}:4,eq=brightness=-0.12[bg];[b]scale={w}:-2[fg];[bg][fg]overlay=0:(H-h)/2")
        nz = max(1, round(seg(it) * FPS))         # kelajuan zoom ikut panjang sebenar, bukan bingkai lebihan
        z = {"zin": f"1+0.10*on/{nz}", "zout": f"1.10-0.10*on/{nz}", "punch": "if(lt(on,4),1.18-0.045*on,1.0)"}.get(zoom)
        # klip julat warna penuh (WhatsApp, gambar): tukar ke julat video, kalau tak ia jadi lebih kontras
        full = "scale=in_range=pc:out_range=tv:out_color_matrix=bt709,format=yuv420p," if photo or full_range(src) else ""
        vf = f"setpts=(PTS-STARTPTS)/{speed(it)},fps={FPS},{full}{base}"
        if z:
            vf += f",zoompan=z='{z}':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d=1:s={W}x{H}:fps={FPS}"
        # tag warna mesti sama pada semua potongan, kalau tak ffmpeg mula semula graf cantuman dan teks hilang
        vf += f",setsar=1,{grade},format=yuv420p,setparams=range=tv:color_primaries=bt709:color_trc=bt709:colorspace=bt709,tpad=stop_mode=clone:stop_duration=3"
        if "flash" in fx:
            vf += ",fade=t=in:st=0:d=0.16:color=white"
        vol = float(it.get("vol") or 0)
        au = f"[0:a]atempo={speed(it)},volume={vol},aresample=48000,aformat=channel_layouts=stereo[a0];[a0][1:a]amix=inputs=2:duration=longest:normalize=0[a]" if vol and c.get("audio") and not photo else "[1:a]anull[a]"
        return {"src": src, "photo": photo, "in": it["in"], "read": d * speed(it) + 0.3, "nf": nf, "fc": f"[0:v]{vf}[v];{au}",
                "key": digest(fingerprint(src), photo, 0 if photo else round(it["in"], 4), nf, vf, au)}

    def part(p):
        d, wav = p["nf"] / FPS, os.path.join(cache, f"c_{p['key']}.pcm")

        def build(tmp):
            if p["photo"]:
                sys.path.insert(0, HERE)
                from prep_footage import open_photo
                jpg = tmp + ".jpg"
                im = open_photo(p["src"]); im.thumbnail((3840, 3840)); im.save(jpg, quality=92)
                vin = ["-loop", "1", "-framerate", str(FPS), "-t", f"{d + 0.3:.3f}", "-i", jpg]
            else:
                vin = ["-ss", f"{p['in']:.4f}", "-t", f"{p['read']:.3f}", "-i", p["src"]]
            run(["ffmpeg", "-v", "error", "-y", "-threads", "4"] + vin + ["-f", "lavfi", "-t", f"{d + 0.3:.3f}", "-i", "anullsrc=r=48000:cl=stereo",
                 "-filter_complex", p["fc"], "-map", "[v]", "-frames:v", str(p["nf"]),
                 "-c:v", "libx264", "-preset", "veryfast", "-crf", "16", "-pix_fmt", "yuv420p", "-threads", "4", tmp,
                 "-map", "[a]", "-t", f"{d:.5f}", "-ar", "48000", "-ac", "2", "-f", "s16le", tmp + ".pcm"])
            if p["photo"]:
                os.remove(jpg)
            os.replace(tmp + ".pcm", wav)
        if not os.path.exists(wav):               # video dan bunyi mesti berpasangan
            made.discard(f"c_{p['key']}.mov")
            if os.path.exists(os.path.join(cache, f"c_{p['key']}.mov")):
                os.remove(os.path.join(cache, f"c_{p['key']}.mov"))
        path = cached(f"c_{p['key']}.mov", build)
        os.utime(wav)
        return path

    plans = [plan(it) for _, it, _ in jobs]
    uniq = {p["key"]: p for p in plans}
    with ThreadPoolExecutor(3) as ex:
        parts = dict(zip(uniq, ex.map(part, uniq.values())))
    print(f"klip: {len(made)} dirender, {len(uniq) - len(made)} guna semula", flush=True)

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

    def picture(draw, *args):
        """PNG teks dinamakan ikut isinya."""
        tmp = f"{work}/card.png"
        draw(*args, tmp)
        name = f"t_{hashlib.sha1(open(tmp, 'rb').read()).hexdigest()[:20]}.png"
        return os.path.basename(cached(name, lambda t: shutil.copyfile(tmp, t)))

    # lapisan teks dalam bingkai global: (gambar, y, mula, tamat, pudar)
    layers = []
    for tx in doc.get("texts") or []:
        if (tx.get("small") or tx.get("big")) and tx["t"] < total:
            t0, t1 = float(tx["t"]), min(total, float(tx["t"]) + float(tx["d"]))
            g0 = math.ceil(t0 * FPS - 1e-6)
            layers.append((picture(card, tx), round(float(tx.get("y", 0.135)) * H), g0, g0 + max(1, round((t1 - t0) * FPS)), True))
    subs = sorted((s for s in doc.get("subs") or [] if (s.get("text") or "").strip() and s["t"] < total), key=lambda s: s["t"])
    cur = 0.0
    for i, s in enumerate(subs):
        a, b = max(cur, s["t"]), min(total, s["t"] + s["d"], subs[i + 1]["t"] if i + 1 < len(subs) else total)
        if b - a < 1 / FPS:
            continue
        layers.append((picture(subcard, s["text"].strip()), 0, round(a * FPS), round(b * FPS), False)); cur = b

    # satu potongan video akhir setiap klip, teks sekali; masa teks dikira dari mula potongan
    chunks, f0 = [], 0
    for (_, _, nf), p in zip(jobs, plans):
        if nf < 1:
            continue
        ins, fc, last = [], f"[0:v]trim=end_frame={nf},setpts=N/{FPS}/TB[b]", "[b]"
        for png, y, g0, g1, fade in layers:
            if g0 >= f0 + nf or g1 <= f0:
                continue
            j, skip, lead, L = len(ins) + 1, max(0, f0 - g0), max(0, g0 - f0), g1 - g0
            fd = f",fade=t=in:st=0:d=0.15:alpha=1,fade=t=out:st={max(0, L / FPS - 0.15):.3f}:d=0.15:alpha=1" if fade else ""
            ins.append(png)                       # penapis loop, bukan -loop 1: ffmpeg 9 tersekat dengan PNG berulang
            fc += (f";[{j}:v]format=rgba,loop={L}:1:0,trim=end_frame={L},setpts=N/{FPS}/TB{fd},trim=start_frame={skip},setpts=(N+{lead})/{FPS}/TB[t{j}];"
                   f"{last}[t{j}]overlay=0:{y}:eof_action=pass[v{j}]")
            last = f"[v{j}]"
        chunks.append((digest(p["key"], nf, ins, fc, enc), parts[p["key"]], nf, ins, fc + f";{last}null[vo]"))
        f0 += nf
    made.clear()

    def chunk(c):
        key, src, nf, ins, fc = c

        def build(tmp):
            run(["ffmpeg", "-v", "error", "-y", "-i", src] + [x for p in ins for x in ("-i", os.path.join(cache, p))] +
                ["-filter_complex", fc, "-map", "[vo]", "-an", "-frames:v", str(nf)] + enc + ["-r", str(FPS), "-video_track_timescale", "15360", "-threads", "4", tmp])
            if frames(tmp) != nf:
                raise RuntimeError(f"potongan {os.path.basename(src)}: bilangan bingkai tak tepat")
        return cached(f"v_{key}.mp4", build)

    uniq = {c[0]: c for c in chunks}
    with ThreadPoolExecutor(3) as ex:
        done = dict(zip(uniq, ex.map(chunk, uniq.values())))
    print(f"potongan akhir: {len(made)} dirender, {len(uniq) - len(made)} guna semula", flush=True)
    with open(f"{work}/list.txt", "w", encoding="utf-8") as f:
        for c in chunks:
            f.write("file '" + done[c[0]].replace("\\", "/").replace("'", "'\\''") + "'\n")
    with open(f"{work}/orig.pcm", "wb") as f:     # 1600 sampel stereo s16 setiap bingkai: tepat, tiada sela antara klip
        for (_, _, nf), p in zip(jobs, plans):
            with open(os.path.join(cache, f"c_{p['key']}.pcm"), "rb") as g:
                f.write(g.read(nf * 6400).ljust(nf * 6400, b"\0"))
    m, ain, afc = doc.get("music"), ["-f", "s16le", "-ar", "48000", "-ac", "2", "-i", "orig.pcm"], ""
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
    ff = ["ffmpeg", "-v", "error", "-y"]
    run(ff + ain + ["-filter_complex", afc, "-map", "[ao]", "-c:a", "aac", "-b:a", "192k", "-t", f"{total:.4f}", "audio.m4a"], cwd=work)
    run(ff + ["-f", "concat", "-safe", "0", "-i", "list.txt", "-i", "audio.m4a", "-map", "0:v", "-map", "1:a", "-c", "copy", "-movflags", "+faststart", out], cwd=work)
    if frames(out) != round(total * FPS):
        raise RuntimeError(f"video {frames(out)} bingkai, patut {round(total * FPS)}: cuba --fresh")
    os.remove(f"{work}/orig.pcm")
    for f in os.listdir(cache):                   # hanya fail yang skrip ni buat
        if re.fullmatch(r"(tmp\d+_)?[cvt]_[0-9a-f]{20}\..+", f) and time.time() - os.path.getmtime(os.path.join(cache, f)) > 14 * 86400:
            os.remove(os.path.join(cache, f))
    print("done", out, f"{total:.2f}s", f"{os.path.getsize(out) / 1e6:.1f} MB")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    sp = ap.add_subparsers(dest="cmd", required=True)
    p = sp.add_parser("from-montage")
    for x in ("plan", "lib", "songs", "song", "start", "out"):
        p.add_argument(x)
    p.add_argument("--key", default=""); p.add_argument("--note", default="")
    p = sp.add_parser("check"); p.add_argument("doc"); p.add_argument("lib"); p.add_argument("songs", nargs="?")
    p = sp.add_parser("render")
    for x in ("doc", "lib", "songs", "out"):
        p.add_argument(x)
    p.add_argument("--folder"); p.add_argument("--song"); p.add_argument("--draft", action="store_true")
    p.add_argument("--cache", help="folder cache (asal: _cache sebelah out)"); p.add_argument("--fresh", action="store_true", help="render semua semula")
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
        render(d, l, s, a.out, a.folder, a.draft, a.cache, a.fresh)
