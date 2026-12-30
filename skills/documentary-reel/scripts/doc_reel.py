"""Reel dokumentari 9:16 (TikTok): VO ElevenLabs + footage + freeze frame + kad info + peta 3D.
Gaya (warna, fon, suara, kedudukan) dibaca dari skills/brand-style/brand/dokumentari/style.json; "brand" dalam plan pilih brand lain.

usage: python doc_reel.py doc_plan.json <part id> <src dir> <out.mp4> [--work DIR] [--tts-only]

Plan (doc_plan.json):
  voice, model, voice_settings          pilihan, asal dari brand. Key: env ELEVENLABS_API_KEY (sesi cloud: proxy yang isi)
  geo                                   fail geo untuk peta (lihat geo_make.py), relatif kepada plan. Perlu kalau ada beat "map"
  parts[]: id, headline[2], badge, music{style,drop,gain,seed}, beats[]
  beat VO:  {"vo": "teks", "clips": [[IMG, in, out, {speed, zoom, vol, fit}] ...], "hl": [kata], "post": 0.35,
             "freeze": [IMG, t] , "card": {...}}   (freeze -> gambar beku + kad, ganti clips)
  parts[].look = "moody": warna moody_grade.py. Setiap klip/freeze boleh pilih "look": "near" (orang dekat, latar kabur) |
             "wide" (default) | "cine" (warna lama, contoh makanan) | "natural" (warna asal, langit & tanah dibetulkan) | "none" (footage asal, tiada grade; boleh juga untuk seluruh part). parts[].level = "terang" | "normal"
  beat NAT: {"nat": [IMG, in, out, {vol, speed}], "subs": [[in, out, teks, hl]]}  (bunyi asal, tiada VO)

- Masa setiap beat VO = panjang suara + jeda; klip dibahagi ikut nisbah panjang, klip terakhir dibeku kalau tak cukup.
- Caption VO ikut masa huruf dari ElevenLabs (/with-timestamps), 1-3 perkataan, di ~76% tinggi skrin.
- Audio: ambien (rendah bawah VO), VO, muzik music_gen.py (di-duck ikut VO), SFX sfx.py, -14 LUFS.
"""
import inspect
import argparse, base64, hashlib, json, math, os, re, subprocess, sys, tempfile, wave
import urllib.request

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
SKILLS = os.path.abspath(os.path.join(HERE, "..", ".."))
FONTS = os.path.join(SKILLS, "clipper-agent", "fonts")
sys.path.insert(0, HERE)
import cine_grade  # noqa: E402
import moody_grade  # noqa: E402
import natural_lut  # noqa: E402
import sfx  # noqa: E402

W, H, FPS, SR = 1080, 1920, 30, 48000


def load_brand(name="dokumentari"):
    """nama brand dalam skills/brand-style/brand/, atau laluan style.json"""
    p = name if name.endswith(".json") else os.path.join(SKILLS, "brand-style", "brand", name, "style.json")
    return json.load(open(p, encoding="utf-8"))


ST = load_brand()


def rgba(key, a=255):
    h = ST["colors"][key].lstrip("#")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4)) + (a,)


def bgr(key):
    """warna gaya ASS (BBGGRR)"""
    h = ST["colors"][key].lstrip("#").upper()
    return h[4:6] + h[2:4] + h[0:2]


def run(cmd, **kw):
    subprocess.run(cmd, check=True, stdin=subprocess.DEVNULL, **kw)


def find(src, name):
    num = name.split("_")[-1]
    for f in sorted(os.listdir(src)):
        if num in f:
            return os.path.join(src, f)
    raise FileNotFoundError(name)


def src_dur(path):
    out = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", path],
                         capture_output=True, text=True).stdout
    return float(out.strip())


def is_landscape(path, cache={}):
    if path not in cache:
        png = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-frames:v", "1", "-f", "image2pipe", "-c:v", "png", "-"],
                             capture_output=True, stdin=subprocess.DEVNULL).stdout
        from io import BytesIO
        w, h = Image.open(BytesIO(png)).size
        cache[path] = w > h
    return cache[path]


# ------------------------------------------------------------------ TTS
MARK = re.compile(r"\{([^|{}]+)\|([^{}]+)\}")


def split_markup(text):
    """'{2,110|dua ribu seratus sepuluh}' -> teks sebutan + senarai (mula, akhir, paparan) dalam teks sebutan."""
    spoken, spans, pos = "", [], 0
    for m in MARK.finditer(text):
        spoken += text[pos:m.start()]
        s = len(spoken); spoken += m.group(2)
        spans.append((s, len(spoken), m.group(1)))
        pos = m.end()
    return spoken + text[pos:], spans


def tts(text, plan, cache_dir):
    text, spans = split_markup(text)
    os.makedirs(cache_dir, exist_ok=True)
    vs = plan["voice_settings"]
    key = hashlib.sha1(json.dumps([text, plan["voice"], plan["model"], vs], sort_keys=True).encode()).hexdigest()[:16]
    mp3, js = os.path.join(cache_dir, key + ".mp3"), os.path.join(cache_dir, key + ".json")
    if not os.path.exists(js):
        body = json.dumps({"text": text, "model_id": plan["model"], "voice_settings": vs}).encode()
        req = urllib.request.Request(
            f"https://api.elevenlabs.io/v1/text-to-speech/{plan['voice']}/with-timestamps?output_format=mp3_44100_128",
            data=body, headers={"xi-api-key": os.environ.get("ELEVENLABS_API_KEY", "proxy"), "Content-Type": "application/json"})
        with urllib.request.urlopen(req, timeout=180) as r:
            d = json.load(r)
        open(mp3, "wb").write(base64.b64decode(d["audio_base64"]))
        json.dump(d.get("normalized_alignment") or d["alignment"], open(js, "w"))
    al = json.load(open(js))
    wav = os.path.join(cache_dir, key + ".wav")
    if not os.path.exists(wav):
        run(["ffmpeg", "-y", "-v", "error", "-i", mp3, "-ar", str(SR), "-ac", "2", "-c:a", "pcm_s16le", wav])
    with wave.open(wav) as w:
        a = np.frombuffer(w.readframes(w.getnframes()), np.int16).reshape(-1, 2).astype(np.float32) / 32767
    # buang senyap hujung
    amp = np.abs(a).max(1)
    nz = np.nonzero(amp > 0.01)[0]
    end = (nz[-1] + int(0.08 * SR)) if len(nz) else len(a)
    a = a[:end]
    return a, merge_spans(words_from_alignment(al), spans)


def words_from_alignment(al):
    ch, st, en = al["characters"], al["character_start_times_seconds"], al["character_end_times_seconds"]
    words, cur, t0, ci = [], "", None, 0
    lead = next((i for i, c in enumerate(ch) if not c.isspace()), 0)   # normalized_alignment ada ruang di depan
    for i, (c, s, e) in enumerate(zip(ch, st, en)):
        if c.isspace():
            if cur:
                words.append([cur, t0, last, ci])
            cur, t0 = "", None
            continue
        if t0 is None:
            t0, ci = s, i - lead
        cur += c
        last = e
    if cur:
        words.append([cur, t0, last, ci])
    return words


def merge_spans(words, spans):
    out, i = [], 0
    while i < len(words):
        w = words[i]
        sp = next((x for x in spans if x[0] <= w[3] < x[1]), None)
        if sp is None:
            out.append(w[:3]); i += 1; continue
        j = i
        while j + 1 < len(words) and sp[0] <= words[j + 1][3] < sp[1]:
            j += 1
        tail = words[j][0][len(words[j][0].rstrip(".,!?…:;")):]
        out.append([sp[2] + tail, w[1], words[j][2]]); i = j + 1
    return out


def chunk_words(words, maxw=None):
    """kumpul 1-3 perkataan; pecah pada tanda baca."""
    maxw = maxw or ST["subtitle"]["max_words"]
    out, cur = [], []
    for w in words:
        cur.append(w)
        if len(cur) >= maxw or w[0][-1] in ".,!?…:;" or len(" ".join(x[0] for x in cur)) > 16:
            out.append(cur); cur = []
    if cur:
        out.append(cur)
    return out


# ------------------------------------------------------------------ kad info (PNG)
def font(name, size):
    return ImageFont.truetype(os.path.join(FONTS, name), size)


def make_card(card, path):
    """kad kaca gelap. jenis:
       stats: title, rows [[nilai besar, label]]
       bars:  title, unit, rows [[label, nilai]] (bar mendatar ikut nilai, highlight index 'hl')
       note:  title, lines [ayat]"""
    pad, cw = 60, ST["card"]["width"]
    kind = card.get("type", "stats")
    f_title, f_big, f_lab, f_txt = font(ST["fonts"]["display"], 84), font(ST["fonts"]["display"], 96), \
        font(ST["fonts"]["body"], 40), font(ST["fonts"]["body"], 44)
    rows = card.get("rows", [])
    if kind == "stats":
        body_h = len(rows) * 170
    elif kind == "bars":
        body_h = len(rows) * 130
    else:
        lines = []
        for ln in card.get("lines", []):
            cur, first = "", True
            for w in ln.split():
                t = (cur + " " + w).strip()
                if f_txt.getlength(t) > cw - 2 * pad - 30 and cur:
                    lines.append((cur, first)); cur, first = w, False
                else:
                    cur = t
            lines.append((cur, first))
        card = dict(card, lines=lines)
        body_h = len(lines) * 66
    kicker_h = 60 if card.get("kicker") else 0
    ch = pad + kicker_h + 110 + body_h + pad
    img = Image.new("RGBA", (cw + 40, ch + 40), (0, 0, 0, 0))
    sh = Image.new("RGBA", img.size, (0, 0, 0, 0))
    ImageDraw.Draw(sh).rounded_rectangle([20, 26, cw + 20, ch + 26], 44, fill=(0, 0, 0, 150))
    img = Image.alpha_composite(img, sh.filter(ImageFilter.GaussianBlur(14)))
    d = ImageDraw.Draw(img)
    d.rounded_rectangle([20, 20, cw + 20, ch + 20], 44, fill=rgba("card_bg", 215), outline=rgba("accent"), width=4)
    d.rounded_rectangle([20 + pad, 20 + pad - 8, 20 + pad + 90, 20 + pad], 4, fill=rgba("accent"))
    x, y = 20 + pad, 20 + pad + 14
    if card.get("kicker"):
        d.text((x, y + 40), card["kicker"].upper(), font=f_lab, fill=rgba("highlight"), anchor="ls")
        y += kicker_h
    ft = f_title
    while ft.getlength(card["title"].upper()) > cw - 2 * pad and ft.size > 50:
        ft = font(ST["fonts"]["display"], ft.size - 4)
    d.text((x, y + 80), card["title"].upper(), font=ft, fill=(255, 255, 255, 255), anchor="ls")
    y += 120
    if kind == "stats":
        for val, lab in rows:
            d.text((x, y + 92), val, font=f_big, fill=rgba("number"), anchor="ls")
            fl = f_lab
            while fl.getlength(lab) > cw - 2 * pad and fl.size > 26:
                fl = font(ST["fonts"]["body"], fl.size - 2)
            d.text((x, y + 140), lab, font=fl, fill=(225, 225, 235, 255), anchor="ls")
            y += 170
    elif kind == "bars":
        vmax = max(r[1] for r in rows)
        vmin = card.get("min", 0)
        hl = card.get("hl", len(rows) - 1)
        for i, (lab, val) in enumerate(rows):
            col = rgba("number") if i == hl else rgba("highlight")
            d.text((x, y + 40), lab, font=f_lab, fill=(235, 235, 240, 255), anchor="ls")
            bw = int((cw - 2 * pad - 230) * (val - vmin) / (vmax - vmin + 1e-9)) + 30
            d.rounded_rectangle([x, y + 54, x + bw, y + 104], 12, fill=col)
            d.text((x + bw + 20, y + 104), f"{val:,}{card.get('unit', '')}", font=font(ST["fonts"]["display"], 62), fill=col, anchor="ls")
            y += 130
    else:
        for ln, first in card.get("lines", []):
            d.text((x + 30, y + 50), ln, font=f_txt, fill=(240, 240, 245, 255), anchor="ls")
            if first:
                d.ellipse([x, y + 22, x + 14, y + 36], fill=rgba("number"))
            y += 66
    img.save(path)
    return img.size


# ------------------------------------------------------------------ ASS
def ass_time(t):
    h, t = divmod(max(t, 0), 3600); m, s = divmod(t, 60)
    return f"{int(h)}:{int(m):02d}:{s:05.2f}"


def build_ass(path, part, caps, total):
    hd, sb, fn = ST["headline"], ST["subtitle"], ST["fonts"]; hsecs = float(part.get("headline_seconds", hd["seconds"]))
    sub_y, hi, ac = int(H * sb["y_frac"]), bgr("highlight"), bgr("accent")
    head = f"""[Script Info]
ScriptType: v4.00+
PlayResX: {W}
PlayResY: {H}
WrapStyle: 2

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: H1,{fn["display_name"]},{hd["size"]},&H00{ac},&H00FFFFFF,&H00000000,&H96000000,0,0,0,0,100,100,1,0,1,7,4,8,40,40,0,1
Style: H2,{fn["display_name"]},{hd["size"]},&H00FFFFFF,&H00FFFFFF,&H00000000,&H96000000,0,0,0,0,100,100,1,0,1,7,4,8,40,40,0,1
Style: Badge,{fn["body_name"]},52,&H00FFFFFF,&H00FFFFFF,&H00{ac},&H00{ac},0,0,0,0,100,100,3,0,3,14,0,8,40,40,0,1
Style: Sub,{fn["body_name"]},{sb["size"]},&H00FFFFFF,&H00FFFFFF,&H00{hi},&H00000000,0,0,0,0,100,100,0,0,1,3,0,5,60,60,0,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
    ev = []
    pop = "\\fscx60\\fscy60\\t(0,180,\\fscx108\\fscy108)\\t(180,300,\\fscx100\\fscy100)\\fad(120,350)"
    h0 = part.get("headline_at", 0.0)
    e = ass_time(h0 + hsecs)
    ev.append(f"Dialogue: 3,{ass_time(h0)},{e},Badge,,0,0,0,,{{\\pos({W//2},{hd["badge_y"]})\\fad(150,300)}}{part['badge']}")
    ev.append(f"Dialogue: 2,{ass_time(h0)},{e},H1,,0,0,0,,{{\\pos({W//2},{hd["y"][0]}){pop}}}{part['headline'][0]}")
    ev.append(f"Dialogue: 2,{ass_time(h0 + 0.12)},{e},H2,,0,0,0,,{{\\pos({W//2},{hd["y"][1]}){pop}}}{part['headline'][1]}")
    for t0, t1, text, hl in caps:
        words = text.split()
        hls = {h.lower().strip(".,!?") for h in (hl or [])}
        if not hls & {w.lower().strip(".,!?…") for w in words}:
            nums = [w for w in words if any(c.isdigit() for c in w)]
            cand = nums or [max(words, key=len)] if words else []
            hls = {c.lower().strip(".,!?…") for c in cand[:1]}
        sharp, glow = [], []
        for w in words:
            if w.lower().strip(".,!?…") in hls:
                sharp.append(f"{{\\c&H{hi}&}}{w}{{\\c&HFFFFFF&}}")
            else:
                sharp.append(w)
            glow.append(w)
        st, en = ass_time(t0), ass_time(t1)
        pos = f"\\pos({W//2},{sub_y})"
        anim = "\\fscx85\\fscy85\\t(0,90,\\fscx100\\fscy100)"
        ev.append(f"Dialogue: 0,{st},{en},Sub,,0,0,0,,{{{pos}{anim}\\bord14\\blur12\\3c&H{hi}&\\1a&HFF&\\3a&H70&}}{' '.join(glow)}")
        ev.append(f"Dialogue: 1,{st},{en},Sub,,0,0,0,,{{{pos}{anim}\\bord3\\3c&H000000&}}{' '.join(sharp)}")
    open(path, "w").write(head + "\n".join(ev) + "\n")


# ------------------------------------------------------------------ video parts
def vf_for(path, zoom=1.0, fit=None):
    zw, zh = int(W * zoom) // 2 * 2, int(H * zoom) // 2 * 2
    if fit is None:
        fit = is_landscape(path)
    if fit:
        return (f"split[a][b];[a]scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},gblur=sigma=40,"
                f"eq=brightness=-0.12[bg];[b]scale={int(W * zoom)//2*2}:-2[fg];[bg][fg]overlay=(W-w)/2:(H-h)/2-40")
    return f"scale={zw}:{zh}:force_original_aspect_ratio=increase,crop={W}:{H}"


LUTS = None        # folder cache LUT per klip


def grade(path, t0, dur, out_fmt="yuv420p"):
    # HLG iPhone dah serasi SDR; tone-map penuh buat hijau jadi neon. Tukar matriks + tag saja.
    lut = cine_grade.clip_lut(path, t0, dur, LUTS)
    return cine_grade.PRE_HDR if cine_grade.is_hdr(path) else "", f",{cine_grade.chain(lut, W, H)},format={out_fmt}"


def lift(opt):
    """"lift": saat -> cerahkan bayang/mid (muka lawan cahaya) dari mula klip, pudar 0.4 s selepas saat itu"""
    if not opt.get("lift"):
        return ""
    return (",format=yuva444p,split[lf0][lf1];[lf1]format=gbrap,curves=all='0/0 0.12/0.14 0.3/0.42 0.5/0.61 0.72/0.75 1/1',"
            f"format=yuva444p,fade=t=out:st={float(opt['lift']):.2f}:d=0.4:alpha=1[lf2];[lf0][lf2]overlay=format=auto")


def plain(look, path, t0, dur, out):
    """rantai warna untuk look none / natural (tiada mask)"""
    return "," + natural_lut.chain(natural_lut.cube(path, t0, dur, out + ".cube")) if look == "natural" else ""


def render_clip(src, name, t0, t1, nf, opt, out):
    path = find(src, name)
    sp = float(opt.get("speed", 1.0))
    vol = float(opt.get("vol", 0.3))
    ns = round(nf / FPS * SR)
    base = vf_for(path, float(opt.get("zoom", 1.0)), opt.get("fit"))
    g0, g1 = grade(path, t0, t1 - t0)
    vf = (f"{g0}{base},setpts=PTS/{sp},fps={FPS},setsar=1{g1}")
    if opt.get("flash"):
        vf += ",fade=t=in:st=0:d=0.15:color=white"
    vf += ",tpad=stop_mode=clone:stop_duration=30"
    at, r = [], sp
    while r > 2.0:
        at.append("atempo=2.0"); r /= 2.0
    at.append(f"atempo={r:.4f}")
    af = ("aresample=48000:async=1:first_pts=0,aformat=sample_fmts=s16:channel_layouts=stereo," + ",".join(at)
          + f",volume={vol},apad,atrim=end_sample={ns},asetpts=N/SR/TB")
    vin, vsrc = [], "0:v"
    look = opt.get("look", "cine")
    if look in ("none", "natural"):
        vf = f"{g0}{base},setpts=PTS/{sp},fps={FPS},setsar=1{plain(look, path, t0, t1 - t0, out)}{lift(opt)},format=yuv420p" + (
            ",fade=t=in:st=0:d=0.15:color=white" if opt.get("flash") else "") + ",tpad=stop_mode=clone:stop_duration=30"
    elif look != "cine":
        tmp = out + ".moody.mp4"
        run([sys.executable, moody_grade.__file__, path, str(t0), str(t1 - t0 + 0.5), tmp, "--nf", str(nf), "--speed", str(sp),
             "--mode", look, "--level", opt.get("level", "terang")])     # proses berasingan: numba tak selamat merentas thread
        vin, vsrc = ["-i", tmp], "1:v"
        vf = "fade=t=in:st=0:d=0.15:color=white" if opt.get("flash") else "null"
    run(["ffmpeg", "-y", "-v", "error", "-ss", f"{t0:.3f}", "-t", f"{(t1 - t0) + 0.5:.3f}", "-i", path, *vin,
         "-filter_complex", f"[{vsrc}]{vf}[v];[0:a]{af}[a]", "-map", "[v]", "-map", "[a]",
         "-frames:v", str(nf), "-c:v", "libx264", "-preset", "fast", "-crf", "18", "-c:a", "pcm_s16le", out])


def render_freeze(src, name, t, nf, card_png, out, work, dy=0, look="cine", level="terang"):
    path = find(src, name)
    fr = os.path.join(work, f"fr_{name}_{t}.png")
    fit = is_landscape(path)
    g0, g1 = grade(path, max(0, t - 0.75), 1.5, "rgb24")
    if look in ("none", "natural"):
        run(["ffmpeg", "-y", "-v", "error", "-ss", f"{t:.3f}", "-i", path, "-frames:v", "1", "-vf", g0 + vf_for(path, 1.0, fit) + plain(look, path, max(0, t - 0.75), 1.5, fr) + ",format=rgb24", fr])
    elif look != "cine":
        run([sys.executable, moody_grade.__file__, path, str(t), "1", fr, "--mode", look, "--level", level, "--frame"])
    else:
        run(["ffmpeg", "-y", "-v", "error", "-ss", f"{t:.3f}", "-i", path, "-frames:v", "1", "-vf", g0 + vf_for(path, 1.0, fit) + g1, fr])
    ns = round(nf / FPS * SR)
    z = f"zoompan=z='1+0.06*on/{nf}':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d=1:s={W}x{H}:fps={FPS}"
    fc = (f"[0:v]{z},{'' if look in ('none', 'natural') else 'eq=saturation=0.85:brightness=-0.05,'}format=yuv420p,"
          f"fade=t=in:st=0:d=0.18:color=white[bgv]")
    inputs = ["-loop", "1", "-framerate", str(FPS), "-t", f"{nf / FPS + 0.5:.3f}", "-i", fr]
    if card_png:
        inputs += ["-loop", "1", "-framerate", str(FPS), "-t", f"{nf / FPS + 0.5:.3f}", "-i", card_png]
        fc += (";[1:v]format=rgba,fade=t=in:st=0.35:d=0.35:alpha=1[cd];"
               f"[bgv][cd]overlay=x=(W-w)/2:y='(H-h)/2+{ST['card']['dy']}+{dy}+max(0,(0.7-t))*160':format=auto,format=yuv420p[v]")
    else:
        fc += ";[bgv]null[v]"
    run(["ffmpeg", "-y", "-v", "error", *inputs, "-f", "lavfi", "-i", f"anullsrc=r={SR}:cl=stereo",
         "-filter_complex", fc + f";[{2 if card_png else 1}:a]atrim=end_sample={ns}[a]",
         "-map", "[v]", "-map", "[a]", "-frames:v", str(nf), "-c:v", "libx264", "-preset", "fast", "-crf", "18",
         "-c:a", "pcm_s16le", out])


def run_jobs(jobs):
    """Klip/freeze: 3 serentak. Peta: satu-satu (dia dah guna semua core). Langkau yang input dia tak berubah."""
    from concurrent.futures import ThreadPoolExecutor
    src = {}

    def one(j):
        fn, args = j
        out = next(x for x in args if isinstance(x, str) and x.endswith(".mkv"))
        f = sys.modules[fn.__module__].__file__
        src.setdefault(f, open(f).read())
        body = src[f] if fn.__name__ == "render_map" else "".join(inspect.getsource(x) for x in (fn, vf_for, grade)) + open(cine_grade.__file__).read() + open(moody_grade.__file__).read() + open(natural_lut.__file__).read()
        extra = "".join(hashlib.md5(open(x, "rb").read()).hexdigest() for x in args if isinstance(x, str) and x.endswith(".png"))
        key = hashlib.md5((body + json.dumps(args, default=str) + extra).encode()).hexdigest()
        kf = out + ".key"
        if os.path.exists(out) and os.path.exists(kf) and open(kf).read() == key:
            return
        if os.path.exists(kf):
            os.remove(kf)
        fn(*args)
        open(kf, "w").write(key)

    with ThreadPoolExecutor(3) as ex:
        list(ex.map(one, [j for j in jobs if j[0].__name__ != "render_map"]))
    for j in jobs:
        if j[0].__name__ == "render_map":
            one(j)


# ------------------------------------------------------------------ audio
def _load(path, n, af="anull"):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-vn", "-af", af, "-ar", str(SR), "-ac", "2", "-f", "f32le", "-"],
                         check=True, stdin=subprocess.DEVNULL, capture_output=True).stdout
    a = np.frombuffer(raw, np.float32).reshape(-1, 2)[:n]
    return np.pad(a, ((0, n - len(a)), (0, 0))).astype(np.float32)


def _db(a):
    return 20 * math.log10(max(1e-6, float(np.sqrt(np.mean(a ** 2)))))


def mix_voice_first(base, vow, mus, fxw, out, n, vo_place, under, gap, quiet=()):
    """Suara di depan. Paras muzik diukur, bukan diagak: 'under' dB bawah suara masa VO, 'gap' dB bawah suara masa tiada VO.
    Muzik juga dikurangkan pada 1.2-4.5 kHz (kawasan sebutan) masa VO. Tiada loudnorm dinamik (dia yang naikkan muzik balik)."""
    vo = _load(vow, n, "highpass=f=85,equalizer=f=280:t=q:w=1:g=-2,equalizer=f=3300:t=q:w=0.9:g=3,"
                       "acompressor=threshold=0.09:ratio=3:attack=6:release=120:makeup=1.6,deesser=i=0.25")
    m, mcut = _load(mus, n), _load(mus, n, "equalizer=f=2400:t=q:w=0.7:g=-7,equalizer=f=500:t=q:w=1:g=-3")
    amb, fx = _load(base, n), _load(fxw, n)
    on = np.zeros(n, np.float32)
    for at, au in vo_place:
        on[max(0, round((at - 0.25) * SR)): min(n, round(at * SR) + len(au) + round(0.15 * SR))] = 1
    k = round(0.3 * SR)

    def smooth(x):
        c = np.cumsum(np.concatenate([np.repeat(x[:1], k // 2), x, np.repeat(x[-1:], k - k // 2)]))
        return ((c[k:] - c[:-k]) / k)[:n, None]
    onm = on.copy()
    for q0, q1 in quiet:
        onm[round(q0 * SR): min(n, round(q1 * SR))] = 1
    env, envm = smooth(on), smooth(onm)
    speech = np.abs(vo).max(1) > 0.02
    ref = _db(vo[speech])
    act = on > 0
    # muzik diratakan ikut tetingkap 3 s supaya chorus tak tiba-tiba menenggelamkan suara
    w = 3 * SR
    p = np.cumsum(np.concatenate([[0.0], (m.astype(np.float64) ** 2).mean(1)]))
    lo = np.clip(np.arange(n) - w // 2, 0, n); hi = np.clip(np.arange(n) + w // 2, 0, n)
    rms = np.sqrt((p[hi] - p[lo]) / np.maximum(1, hi - lo))[:, None]
    rms = np.maximum(rms, 0.3 * float(np.sqrt(np.mean(m ** 2))))
    g_on, g_off = 10 ** ((ref - under) / 20) / rms, 10 ** ((ref - gap) / 20) / rms
    music = m * (g_off * (1 - envm)) + mcut * (g_on * envm)
    # bunyi asal: masa VO sekurang-kurangnya 22 dB bawah suara; masa NAT ikut asal, dihadkan 3 dB bawah suara
    ga = 1.0
    if act.any():
        ga = min(1.0, 10 ** ((ref - 22 - _db(amb[act])) / 20))
    off = ~act
    gn = 10 ** ((ref - 3 - _db(amb[off])) / 20) if off.any() else 1.0
    amb = amb * (ga * env + min(gn, 2.5) * (1 - env))
    fx = fx * (0.18 * env + 0.45 * (1 - env))
    y = vo + music.astype(np.float32) + amb.astype(np.float32) + fx.astype(np.float32)
    tmp = out + ".f32"
    y.astype(np.float32).tofile(tmp)
    src = ["-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", tmp]
    g = 0.0
    lim = "aresample=192000,alimiter=limit=0.79:attack=3:release=60:level=0,aresample=48000"
    for _ in range(3):      # gain tetap sampai -14 LUFS
        r = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", *src, "-af", f"volume={g:.2f}dB,{lim},ebur128", "-f", "null", "-"],
                           capture_output=True, text=True, stdin=subprocess.DEVNULL).stderr
        g += -14.0 - float(re.findall(r"I:\s+(-?[\d.]+) LUFS", r)[-1])
    run(["ffmpeg", "-y", "-v", "error", *src, "-af", f"volume={g:.2f}dB,{lim},atrim=end_sample={n}", "-c:a", "pcm_s16le", out])
    os.remove(tmp)
    print(f"suara {ref:.1f} dB | muzik masa VO {_db(music[act]) - ref:+.1f} dB | bunyi asal masa VO {_db(amb[act]) - ref:+.1f} dB | gain {g:+.1f}")


# ------------------------------------------------------------------ main
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("plan"); ap.add_argument("part"); ap.add_argument("src"); ap.add_argument("out")
    ap.add_argument("--work"); ap.add_argument("--tts-only", action="store_true")
    a = ap.parse_args()
    plan = json.load(open(a.plan, encoding="utf-8"))
    global ST
    ST = load_brand(plan.get("brand", "dokumentari"))
    vc = ST["voice"]
    for k_, v_ in (("voice", vc["id"]), ("model", vc["model"]), ("voice_settings", vc["settings"])):
        plan.setdefault(k_, v_)
    part = next(p for p in plan["parts"] if str(p["id"]) == str(a.part))
    work = os.path.abspath(a.work or tempfile.mkdtemp(prefix=f"doku{a.part}_"))
    os.makedirs(work, exist_ok=True)
    global LUTS
    LUTS = os.path.join(work, "lut")
    cache = os.path.join(os.path.dirname(work), "tts_cache")     # dikongsi semua part: ayat sama tak dibayar dua kali

    # 1) suara
    vo = {}
    for i, b in enumerate(part["beats"]):
        if "vo" in b:
            vo[i] = tts(b["vo"], plan, cache)
            print(f"beat {i}: VO {len(vo[i][0]) / SR:.2f}s  {b['vo'][:50]}")
    if a.tts_only:
        return

    # 2) beat -> parts (kerja dikumpul, dirender selari, dan dicache ikut hash)
    jobs = []

    def job(fn, *args):
        jobs.append((fn, args))
    t = 0.0
    parts, caps, vo_place, events = [], [], [], []
    quiet = []   # nat yang ada orang cakap ("voice": true): muzik turun macam masa VO
    cards = []   # kad atas klip bergerak: (png, mula, tamat)
    k = 0
    dlook, level = {"moody": "wide", "none": "none", "natural": "natural"}.get(part.get("look", ST["look"]), "cine"), part.get("level", "terang")

    def add_map(spec, nf, at):
        nonlocal k
        from map_anim import render_map
        gp = os.path.join(os.path.dirname(os.path.abspath(a.plan)), plan["geo"])
        spec = dict(spec, geo=gp, geo_md5=hashlib.md5(open(gp, "rb").read()).hexdigest())
        out = os.path.join(work, f"p{k:03d}.mkv"); k += 1
        job(render_map, spec, nf, out); parts.append(out)
        events.append(("whoosh", max(0, at - 0.1), 0.35))

    for i, b in enumerate(part["beats"]):
        if "vo" in b:
            audio, words = vo[i]
            pre = float(b.get("pre", 0.15)); post = float(b.get("post", 0.35))
            D = pre + len(audio) / SR + post
            nf_total = round(D * FPS)
            vo_place.append((t + pre, audio))
            for grp in chunk_words(words):
                caps.append((t + pre + grp[0][1], t + pre + grp[-1][2] + 0.05, " ".join(w[0] for w in grp), b.get("hl")))
            if "freeze" in b:
                cp = None
                if b.get("card"):
                    cp = os.path.join(work, f"card{i}.png"); make_card(b["card"], cp)
                nf_fr = round(float(b["map_from"]) * FPS) if "map" in b else nf_total
                out = os.path.join(work, f"p{k:03d}.mkv"); k += 1
                job(render_freeze, a.src, b["freeze"][0], float(b["freeze"][1]), nf_fr, cp, out, work, int((b.get("card") or {}).get("dy", 0)),
                    b.get("look", dlook), level)
                parts.append(out)
                events += [("shutter", t, 0.5), ("whoosh", t + 0.25, 0.35)]
                if "map" in b:
                    add_map(b["map"], nf_total - nf_fr, t + nf_fr / FPS)
            elif "map" in b and "clips" not in b:
                add_map(b["map"], nf_total, t)
            else:
                clips = b["clips"]
                if b.get("card"):
                    cp = os.path.join(work, f"card{i}.png"); make_card(b["card"], cp)
                    cards.append((cp, t + float(b.get("card_at", 0.3)), t + float(b.get("card_end", nf_total / FPS - 0.15))))
                    events.append(("whoosh", t + float(b.get("card_at", 0.3)), 0.3))
                lens = [(c[2] - c[1]) / float((c[3] if len(c) > 3 else {}).get("speed", 1.0)) for c in clips]
                L = sum(lens)
                nf_all = nf_total
                first = round(float(b.get("map_first", 0)) * FPS)   # peta dulu, kemudian klip
                if first:
                    add_map(b["map"], first, t); nf_total -= first
                elif "map" in b:    # klip dulu, kemudian peta mula pada saat map_from
                    nf_total = round(float(b["map_from"]) * FPS)
                scale = min(1.0, nf_total / FPS / L)
                nfs = [max(6, round(l * scale * FPS)) for l in lens]
                nfs[-1] = max(6, nf_total - sum(nfs[:-1]))  # klip terakhir isi baki (dibeku kalau perlu)
                for c, nf in zip(clips, nfs):
                    opt = dict(c[3]) if len(c) > 3 else {}
                    opt.setdefault("vol", 0.18); opt.setdefault("look", dlook); opt.setdefault("level", level)
                    sp = float(opt.get("speed", 1.0))
                    out = os.path.join(work, f"p{k:03d}.mkv"); k += 1
                    job(render_clip, a.src, c[0], c[1], c[1] + nf / FPS * sp, nf, opt, out)
                    parts.append(out)
                nf_total, nf_clips = nf_all, nf_total
                if "map" in b and not first:
                    add_map(b["map"], nf_total - nf_clips, t + nf_clips / FPS)
            t += nf_total / FPS
        else:
            name, t0, t1 = b["nat"][:3]
            opt = dict(b["nat"][3]) if len(b["nat"]) > 3 else {}
            opt.setdefault("vol", 1.4); opt.setdefault("look", dlook); opt.setdefault("level", level)
            sp = float(opt.get("speed", 1.0))
            nf = round((t1 - t0) / sp * FPS)
            out = os.path.join(work, f"p{k:03d}.mkv"); k += 1
            job(render_clip, a.src, name, t0, t1, nf, opt, out)
            parts.append(out)
            for s in b.get("subs", []):
                caps.append((t + (s[0] - t0) / sp, t + (s[1] - t0) / sp, s[2], [s[3]] if len(s) > 3 else None))
            for s in b.get("sfx", []):
                events.append((s[0], t + (s[1] - t0) / sp, s[2]))
            if b.get("voice"):
                quiet.append((t, t + nf / FPS))
            t += nf / FPS
        if b.get("whoosh"):
            events.append(("whoosh", max(0, t - 0.2), 0.3))
    run_jobs(jobs)
    total = round(t, 3)
    print(f"jumlah {total:.2f}s, {len(parts)} bahagian")

    lst = os.path.join(work, "list.txt")
    open(lst, "w").write("".join(f"file '{p}'\n" for p in parts))
    base = os.path.join(work, "base.mkv")
    run(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", lst, "-c", "copy", base])

    # 3) audio: VO, muzik, sfx
    n = round(total * SR)
    vot = np.zeros((n, 2), np.float32)
    for at, au in vo_place:
        i = round(at * SR); j = min(n, i + len(au)); vot[i:j] += au[: j - i]
    vow = os.path.join(work, "vo.wav")
    with wave.open(vow, "wb") as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes((np.clip(vot, -1, 1) * 32767).astype(np.int16).tobytes())
    mu = part.get("music", {})
    mus = os.path.join(work, "music.wav")
    if mu.get("file"):     # lagu sedia ada (cth NCS dari Susun Klip): potong dari "start", fade masuk/keluar
        mf = mu["file"] if os.path.isabs(mu["file"]) else os.path.join(os.path.dirname(work), mu["file"])
        run(["ffmpeg", "-y", "-v", "error", "-ss", f"{float(mu.get('start', 0)):.3f}", "-t", f"{total:.3f}", "-i", mf,
             "-af", f"aresample={SR},aformat=channel_layouts=stereo,afade=t=in:d=0.3,afade=t=out:st={max(0, total - 1.8):.3f}:d=1.8,apad",
             "-t", f"{total:.3f}", "-c:a", "pcm_s16le", mus])
    else:
        run([sys.executable, os.path.join(HERE, "music_gen.py"), mu.get("style", "epic"), f"{total:.3f}", mus,
             "--drop", str(mu.get("drop", 9.0)), "--seed", str(mu.get("seed", 3))])
    fxw = os.path.join(work, "sfx.wav")
    sfx.track(events, total, fxw)
    mix = os.path.join(work, "mix.wav")
    mix_voice_first(base, vow, mus, fxw, mix, n, vo_place, float(mu.get("under", ST["audio"]["music_under_voice_db"])), float(mu.get("gap", ST["audio"]["music_gap_db"])), quiet)

    # 4) video + teks
    ass = os.path.join(work, "text.ass")
    caps = [(c[0], min(c[1], caps[n + 1][0]) if n + 1 < len(caps) else c[1], *c[2:]) for n, c in enumerate(caps)]  # tak bertindih
    build_ass(ass, part, caps, total)
    vid = os.path.join(work, "video.mp4")
    inp, fc, last = [], "", "0:v"
    for q, (cp, c0, c1) in enumerate(cards):
        inp += ["-loop", "1", "-framerate", str(FPS), "-t", f"{total:.3f}", "-i", cp]
        fc += (f"[{q + 1}:v]format=rgba,fade=t=in:st={c0:.3f}:d=0.25:alpha=1,fade=t=out:st={c1 - 0.25:.3f}:d=0.25:alpha=1[k{q}];"
               f"[{last}][k{q}]overlay=x=(W-w)/2:y='(H-h)/2+{ST['card']['dy']}+max(0,({c0:.3f}+0.35-t))*160':enable='between(t,{c0:.3f},{c1:.3f})':format=auto[o{q}];")
        last = f"o{q}"
    fc += f"[{last}]ass={ass}:fontsdir={FONTS}[v]"
    run(["ffmpeg", "-y", "-v", "error", "-i", base, *inp, "-filter_complex", fc, "-map", "[v]", "-frames:v", str(round(total * FPS)), "-an",
         "-c:v", "libx264", "-preset", "veryfast", "-crf", "19", "-maxrate", "14M", "-bufsize", "28M", "-pix_fmt", "yuv420p", vid])
    run(["ffmpeg", "-y", "-v", "error", "-i", vid, "-i", mix, "-map", "0:v", "-map", "1:a", "-c:v", "copy",
         "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", a.out])
    pk = subprocess.run(["ffprobe", "-v", "error", "-count_packets", "-select_streams", "a", "-show_entries",
                         "stream=nb_read_packets", "-of", "csv=p=0", a.out], capture_output=True, text=True).stdout
    if abs(int(pk.strip()) * 1024 / SR - total) > 0.15:
        raise SystemExit(f"audio pendek: {pk} paket vs {total}s")
    json.dump({"total": total, "caps": caps}, open(os.path.join(work, "info.json"), "w"), indent=1)
    print("siap", a.out, total)


if __name__ == "__main__":
    main()
