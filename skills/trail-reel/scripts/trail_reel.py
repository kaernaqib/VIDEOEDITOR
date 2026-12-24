"""trail-reel: reel hiking gaya b-roll aesthetic + quote inspiring + grade bermood + muzik dijana kod.

    python trail_reel.py plan.json            # render
    python trail_reel.py sheet <folder> <out.jpg> [--min 5]   # contact sheet footage untuk pilih shot
    python trail_reel.py steady <klip>                         # skor goyang setiap saat (<10 = stabil)
    python trail_reel.py music <preset> <saat> <out.wav>       # dengar lagu sahaja

Jalankan dengan venv video-effect (ada numpy + Pillow):
    skills/video-effect/.venv/Scripts/python.exe skills/trail-reel/scripts/trail_reel.py plan.json

plan.json (lihat SKILL.md untuk penuh):
{
  "out": "D:/CLAUDE/kerja/<projek>/trail/q01.mp4",
  "footage": "D:/CLAUDE/kerja/<projek>/footage",
  "mode": "quote",                  # quote = satu perenggan statik | phrases = frasa pendek bertukar
  "shots": [{"file": "IMG_1.MOV", "s": 3.0, "d": 10.0, "move": "push"}],
  "quote": {"text": "Ayat biasa *frasa italic* sambung..", "handle": "@akaun"},
  "phrases": [{"t0": 0.0, "t1": 1.2, "text": "bila kau naik bukit..."}],
  "grade": "cinematic",             # cinematic | moody | overcast | golden | none
  "music": "piano"                  # piano | rain | emotive | path ke fail lagu sendiri
}
"""
import json, os, shutil, subprocess, sys, tempfile, wave
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

W, H, FPS = 1080, 1920, 30
HERE = os.path.dirname(os.path.abspath(__file__))
FONT_DIRS = [os.environ.get("REEL_FONTS", "D:/CLAUDE/kerja/_fonts"), os.path.join(HERE, "..", "..", "video-effect", "fonts")]
FONT_FILES = {"roman": ["PlayfairDisplay-VF.ttf", "PlayfairDisplay.ttf"],
              "italic": ["PlayfairDisplay-Italic-VF.ttf", "PlayfairDisplay-Italic.ttf"]}

# Grade diukur dari 5 reel rujukan: tepu rendah (SATAVG 9-14), purata Y gelap (70-100),
# bayang teal, hijau ke arah olive, highlight pudar (matte). Semua preset tambah vignette + grain.
GRADES = {
    # ref 1/2/5: langit teal, rumput olive keemasan, kontras sederhana
    "cinematic": ("eq=saturation=0.92:contrast=1.08:gamma=0.95,"
                  "selectivecolor=greens='-0.25 0.02 0.22 0':yellows='-0.10 0.04 0.18 0':blues='0.15 0 -0.10 0':cyans='0.12 0 -0.06 0':whites='0.04 0 -0.02 0':magentas='0 -0.25 0 0':reds='0 -0.08 0 0',"
                  "curves=r='0/0.03 0.5/0.49 1/0.94':g='0/0.04 0.5/0.50 1/0.95':b='0/0.08 0.5/0.49 1/0.94',"
                  "colorbalance=rs=-0.08:gs=0.03:bs=0.04:rm=0.01:gm=0.02:bm=-0.04:rh=-0.04:gh=0.02:bh=0.01"),
    # ref 4: pudar, hitam diangkat, highlight dipotong (YMAX ~183), sejuk
    "moody": ("eq=saturation=0.62:contrast=0.94:gamma=0.93,"
              "selectivecolor=greens='-0.10 0.10 0.08 0.04':yellows='0 0 -0.04 0',"
              "curves=r='0/0.07 0.5/0.43 1/0.78':g='0/0.09 0.5/0.47 1/0.81':b='0/0.10 0.5/0.46 1/0.79',"
              "colorbalance=rs=-0.06:gs=0.03:bs=0.03:rm=-0.02:gm=0.02:bm=-0.01:rh=-0.02:gh=0.02"),
    # ref 3: mendung / hujan, gelap dan biru
    "overcast": ("eq=saturation=0.55:contrast=1.02:gamma=0.90,"
                 "curves=r='0/0.04 0.5/0.43 1/0.88':g='0/0.05 0.5/0.47 1/0.90':b='0/0.08 0.5/0.50 1/0.90',"
                 "colorbalance=rs=-0.06:gs=0.01:bs=0.06:rm=-0.03:bm=0.03"),
    # matahari terbit / petang, masih tepu rendah tapi highlight hangat
    "golden": ("eq=saturation=0.85:contrast=1.03:gamma=0.98,"
               "curves=r='0/0.04 0.5/0.53 1/0.98':g='0/0.04 0.5/0.50 1/0.94':b='0/0.07 0.5/0.46 1/0.85',"
               "colorbalance=rs=-0.03:bs=0.04:rh=0.06:bh=-0.05"),
    "none": "null",
}
GRADE_DEFAULTS = {  # vignette angle, grain, glow (bloom highlight), sky (gelapkan langit, macam penapis ND)
    "cinematic": (0.55, 4, 0.10, 0.30), "moody": (0.62, 5, 0.08, 0.35), "overcast": (0.62, 5, 0.05, 0.35),
    "golden": (0.50, 4, 0.16, 0.20), "none": (0, 0, 0, 0)}


def sky_png(path, strength, depth=0.42):
    """Gradien hitam di atas (langit) pudar ke telus pada `depth` tinggi skrin: langit putih telefon jadi bermood."""
    a = np.zeros((H, 1), np.float32)
    n = int(H * depth)
    a[:n, 0] = strength * (1 - np.linspace(0, 1, n)) ** 1.6
    al = np.repeat((a * 255).astype(np.uint8), W, 1)
    im = Image.new("RGBA", (W, H), (8, 14, 18, 0))
    im.putalpha(Image.fromarray(al))
    im.save(path)


# ---------------------------------------------------------------- util
def run(cmd):
    r = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace")
    if r.returncode:
        sys.exit("ffmpeg gagal:\n" + r.stderr[-3000:])
    return r


def probe(p):
    r = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
                        "stream=width,height:stream_side_data=rotation:format=duration", "-of", "json", p],
                       capture_output=True, text=True)
    j = json.loads(r.stdout)
    s = j["streams"][0]
    w, h = s["width"], s["height"]
    for sd in s.get("side_data_list", []):
        if abs(int(sd.get("rotation", 0))) == 90:
            w, h = h, w
    return w, h, float(j["format"].get("duration", 0))


def has_audio(p):
    r = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "a", "-show_entries", "stream=index",
                        "-of", "csv=p=0", p], capture_output=True, text=True)
    return bool(r.stdout.strip())


def font(kind, size, weight):
    for d in FONT_DIRS:
        for n in FONT_FILES[kind]:
            p = os.path.join(d, n)
            if os.path.exists(p):
                f = ImageFont.truetype(p, size)
                try:
                    f.set_variation_by_name(weight if kind == "roman" else
                                            ("Italic" if weight == "Regular" else f"{weight} Italic"))
                except Exception:
                    pass
                return f
    sys.exit("Fon Playfair Display tak jumpa dalam " + " / ".join(FONT_DIRS))


def sans_font(size, wght=600):
    """Montserrat VF (gaya teks TikTok). Cari dalam FONT_DIRS dan fonts skill lain."""
    here = os.path.dirname(os.path.abspath(__file__))
    for d in FONT_DIRS + [os.path.join(here, "..", "..", "clipper-agent", "fonts")]:
        for n in ("Montserrat-VF.ttf", "Montserrat[wght].ttf", "Montserrat-SemiBold.ttf"):
            p = os.path.join(d, n)
            if os.path.exists(p):
                f = ImageFont.truetype(p, size)
                try:
                    f.set_variation_by_axes([wght])
                except Exception:
                    pass
                return f
    sys.exit("Fon Montserrat tak jumpa dalam " + " / ".join(FONT_DIRS))


# ---------------------------------------------------------------- teks (Pillow -> PNG)
def tokens(text):
    """'biasa *italic* biasa' -> [(perkataan, italic)], '\\n' = baris baru paksa."""
    out, it = [], False
    for para_i, para in enumerate(text.split("\n")):
        if para_i:
            out.append(("\n", False))
        for w in para.split():
            st = w.startswith("*")
            if st:
                it = True
                w = w[1:]
            en = w.endswith("*") or w.endswith("*.") or w.endswith("*,")
            if en:
                w = w.replace("*", "")
            if w:
                out.append((w, it))
            if en:
                it = False
    return out


def shadowed(layer_rgba, strength=150, radius=7, dy=3, halo=0.0):
    """Bayang lembut di belakang teks (macam rujukan: tiada outline, cuma bayang kabur).
    halo 0..1 = awan gelap sangat lembut keliling teks, untuk latar terang (kabus, langit putih)."""
    a = layer_rgba.split()[3]
    base = Image.new("RGBA", layer_rgba.size, (0, 0, 0, 0))
    if halo > 0:
        big = a.filter(ImageFilter.MaxFilter(15)).filter(ImageFilter.GaussianBlur(60))
        mx = max(1, big.getextrema()[1])
        hl = Image.new("RGBA", layer_rgba.size, (6, 10, 12, 0))
        hl.putalpha(big.point(lambda v: min(255, int(v * 255 / mx * halo))))
        base.alpha_composite(hl)
    sh = Image.new("RGBA", layer_rgba.size, (0, 0, 0, 0))
    sh.putalpha(a.point(lambda v: v * strength // 255))
    sh = sh.filter(ImageFilter.GaussianBlur(radius))
    base.alpha_composite(sh, (0, dy))
    base.alpha_composite(layer_rgba)
    return base


def render_quote(q, path, halo=0.0):
    """Perenggan rata kiri, Playfair Bold, frasa *italic*, handle kecil di bawah."""
    size = int(q.get("size", 48))
    x0 = int(W * q.get("x", 0.235))
    maxw = int(W * q.get("width", 0.54))
    lh = int(size * q.get("leading", 1.28))
    weight = q.get("weight", "Bold")
    tiktok = q.get("style") == "tiktok"   # sans putih rata tengah + garis luar + bayang pekat (teks gaya TikTok, mudah dibaca)
    if tiktok:
        fr = fi = sans_font(size, int(q.get("wght", 600)))
        x0 = 0
        maxw = int(W * q.get("width", 0.80))
    else:
        fr, fi = font("roman", size, weight), font("italic", size, weight)
    col = tuple(int(q.get("color", "F7F4EC" if not tiktok else "FFFFFF")[i:i + 2], 16) for i in (0, 2, 4)) + (255,)
    lines, cur, cw = [], [], 0
    sp = fr.getlength(" ")
    for w, it in tokens(q["text"]):
        if w == "\n":
            lines.append(cur); cur, cw = [], 0; continue
        ww = (fi if it else fr).getlength(w)
        if cur and cw + sp + ww > maxw:
            lines.append(cur); cur, cw = [], 0
        cur.append((w, it, ww)); cw += (sp if len(cur) > 1 else 0) + ww
    if cur:
        lines.append(cur)
    # elak satu perkataan tergantung di baris akhir: tarik satu perkataan dari baris sebelum
    if len(lines) >= 2 and len(lines[-1]) == 1 and len(lines[-2]) >= 3:
        lines[-1].insert(0, lines[-2].pop())
    block_h = lh * len(lines)
    y0 = int(H * q["y"]) if "y" in q else int(H * 0.40)
    if q.get("anchor", "top") == "center":
        y0 -= block_h // 2
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    sw = int(q.get("stroke", max(2, size // 16))) if tiktok else 0
    for i, ln in enumerate(lines):
        lw = sum(ww for _, _, ww in ln) + sp * max(0, len(ln) - 1)
        x = (W - lw) / 2 if tiktok else x0
        for w, it, ww in ln:
            if sw:
                d.text((x, y0 + i * lh), w, font=fr, fill=col, stroke_width=sw, stroke_fill=(0, 0, 0, 150))
            else:
                d.text((x, y0 + i * lh), w, font=fi if it else fr, fill=col)
            x += ww + sp
    if tiktok:
        shadowed(img, strength=230, radius=9, dy=3, halo=max(halo, float(q.get("min_halo", 0.25)))).save(path)
        return y0, block_h
    if q.get("handle"):
        hf = font("roman", int(size * 0.52), "Bold")
        d.text((x0, y0 + block_h + int(size * 0.12)), q["handle"], font=hf, fill=col[:3] + (235,))
    shadowed(img, halo=halo).save(path)
    return y0, block_h


def render_phrase(text, path, size=37, y=0.50, weight="Medium", halo=0.0):
    """Frasa pendek di tengah (gaya ref 4): huruf kecil, Playfair Medium, ellipsis '...'."""
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    lines = text.split("\n")
    lh = int(size * 1.3)
    for i, ln in enumerate(lines):
        toks = tokens(ln)
        fr, fi = font("roman", size, weight), font("italic", size, weight)
        sp = fr.getlength(" ")
        tw = sum((fi if it else fr).getlength(w) for w, it in toks) + sp * (len(toks) - 1)
        x = (W - tw) / 2
        yy = int(H * y) - (lh * len(lines)) // 2 + i * lh
        for w, it in toks:
            f = fi if it else fr
            d.text((x, yy), w, font=f, fill=(247, 244, 236, 255))
            x += f.getlength(w) + sp
    shadowed(img, strength=170, radius=6, dy=2, halo=halo).save(path)


def bg_luma(video, t, box):
    """Purata kecerahan (0..1) kawasan teks pada saat t, untuk tentukan halo automatik."""
    png = video + f".{t:.2f}.png"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{t:.2f}", "-i", video, "-frames:v", "1", png])
    try:
        im = Image.open(png).convert("L").crop(box)
        return float(np.asarray(im).mean()) / 255
    except Exception:
        return 0.5
    finally:
        if os.path.exists(png):
            os.remove(png)


def auto_halo(val, luma):
    """'auto': tiada halo atas latar gelap (macam rujukan), makin kuat bila latar makin terang."""
    if val != "auto":
        return float(val)
    return float(np.clip((luma - 0.45) * 1.6, 0, 0.45))


# ---------------------------------------------------------------- muzik dijana kod
SR = 44100


def note(n):  # 'A3' -> Hz
    names = {"C": -9, "C#": -8, "D": -7, "D#": -6, "E": -5, "F": -4, "F#": -3, "G": -2, "G#": -1,
             "A": 0, "A#": 1, "B": 2}
    return 440.0 * 2 ** ((names[n[:-1]] + 12 * (int(n[-1]) - 4)) / 12)


def lowpass(x, fc):
    X = np.fft.rfft(x, axis=0)
    f = np.fft.rfftfreq(len(x), 1 / SR)
    g = 1 / np.sqrt(1 + (f / fc) ** 4)
    return np.fft.irfft(X * (g[:, None] if x.ndim == 2 else g), n=len(x), axis=0)


def bandpass(x, lo, hi):
    X = np.fft.rfft(x)
    f = np.fft.rfftfreq(len(x), 1 / SR)
    g = (1 / np.sqrt(1 + (f / hi) ** 4)) * (1 / np.sqrt(1 + (lo / np.maximum(f, 1)) ** 4))
    return np.fft.irfft(X * g, n=len(x))


def reverb(x, secs=2.6, wet=0.32, seed=3):
    rng = np.random.default_rng(seed)
    n = int(secs * SR)
    t = np.arange(n) / SR
    out = []
    for ch in range(2):
        ir = rng.standard_normal(n) * np.exp(-t / (secs / 4.5))
        ir = lowpass(ir, 4500); ir[: int(0.012 * SR)] = 0
        ir /= np.sqrt((ir ** 2).sum())
        L = len(x) + n
        y = np.fft.irfft(np.fft.rfft(x, L) * np.fft.rfft(ir, L), L)[: len(x)]
        out.append(x * (1 - wet) + y * wet * 2.2)
    return np.stack(out, 1)


def piano_note(f, dur, vel=1.0, bright=1.0):
    t = np.arange(int(dur * SR)) / SR
    v = np.zeros_like(t)
    for k in range(1, 9):
        fk = f * k * np.sqrt(1 + 0.0004 * k * k)
        if fk > 9000:
            break
        v += (bright ** (k - 1)) / k ** 1.3 * np.sin(2 * np.pi * fk * t) * np.exp(-t * (0.9 + 0.55 * k))
    att = np.clip(t / 0.006, 0, 1)
    rel = np.clip((dur - t) / 0.25, 0, 1)
    return v * att * rel * vel


def pluck_note(f, dur, vel=1.0):
    t = np.arange(int(dur * SR)) / SR
    v = np.zeros_like(t)
    for k in range(1, 12):
        fk = f * k
        if fk > 9000:
            break
        v += np.sin(2 * np.pi * fk * t + k) / k ** 1.05 * np.exp(-t * (2.2 + 1.6 * k))
    return v * np.clip(t / 0.003, 0, 1) * np.clip((dur - t) / 0.08, 0, 1) * vel


def pad(chords, seg, dur, amp=0.18):
    t = np.arange(int(dur * SR)) / SR
    out = np.zeros_like(t)
    for i in range(int(np.ceil(dur / seg)) + 1):
        a, b = i * seg - 0.6, (i + 1) * seg + 0.6
        m = (t >= a) & (t < b)
        if not m.any():
            continue
        tt = t[m] - a
        env = np.sin(np.pi * np.clip(tt / (b - a), 0, 1)) ** 1.5
        v = np.zeros_like(tt)
        for n in chords[i % len(chords)]:
            fr = note(n)
            for det in (-0.12, 0.0, 0.12):
                v += np.sin(2 * np.pi * (fr + det) * tt) + 0.22 * np.sin(2 * np.pi * 2 * (fr + det) * tt)
        out[m] += v * env
    out /= np.abs(out).max() + 1e-9
    return out * amp


def place(buf, sig, at):
    i = int(at * SR)
    if i >= len(buf):
        return
    j = min(len(buf), i + len(sig))
    buf[i:j] += sig[: j - i]


def make_music(preset, dur, path, seed=11):
    """3 preset ikut lagu dalam reel rujukan (A major/minor, ~86 BPM, -14 LUFS selepas mix):
       piano   = ref 1/2/5: kord piano lembut + pad hangat + nota tinggi jarang, lo-fi (centroid ~470 Hz)
       rain    = ref 3: pad A minor perlahan + bunyi hujan
       emotive = ref 4: petikan arpeggio A minor, lebih terang, rasa 'perjalanan'"""
    rng = np.random.default_rng(seed)
    n = int((dur + 3) * SR)
    mono = np.zeros(n)
    bpm = 86.0
    beat = 60 / bpm
    bar = beat * 4
    if preset == "piano":
        prog = [("A2", ["A3", "C#4", "E4"]), ("F#2", ["F#3", "A3", "C#4"]),
                ("D2", ["F#3", "A3", "D4"]), ("E2", ["G#3", "B3", "E4"])]
        mel = ["C#5", "E5", "F#5", "A5", "B5", "E5", "C#5", "A4"]
        up = lambda n: n[:-1] + str(int(n[-1]) + 1)
        for b in range(int(dur / bar) + 2):
            root, ch = prog[b % 4]
            t0 = b * bar
            place(mono, piano_note(note(root), bar + 1.0, 0.32, 0.5), t0)
            for k, nn in enumerate(ch):   # kord lembut di ketukan 1
                place(mono, piano_note(note(nn), bar * 0.9, 0.30, 0.7), t0 + 0.03 * k)
            arp = [ch[0], ch[1], ch[2], up(ch[0]), up(ch[1]), up(ch[0]), ch[2], ch[1]]
            for i, nn in enumerate(arp):  # arpeggio not 1/8, macam piano dalam ref 1/2/5
                place(mono, piano_note(note(nn), beat * 1.6, 0.20 + 0.06 * (i % 4 == 0), 0.85), t0 + i * beat / 2 + 0.01)
            for s in (1.5, 3.0):
                if rng.random() < 0.5:
                    place(mono, piano_note(note(rng.choice(mel)), 2.0, 0.17, 0.9), t0 + s * beat)
        mono += pad([["A2", "E3", "A3"], ["F#2", "C#3", "A3"], ["D2", "A2", "F#3"], ["E2", "B2", "G#3"]], bar, len(mono) / SR, 0.07)
        mono = lowpass(mono, 4500)
        mono = mono - lowpass(mono, 70)  # buang dengung bawah 70 Hz
        mono /= np.abs(mono).max() + 1e-9
        hiss = bandpass(rng.standard_normal(len(mono)), 2000, 9000) * 0.012   # desis pita lo-fi
        for _ in range(int(dur * 6)):  # retak piring hitam, jarang
            place(hiss, rng.standard_normal(30) * np.exp(-np.arange(30) / 6) * rng.uniform(0.03, 0.09), rng.uniform(0, dur + 2))
        mono += hiss
    elif preset == "rain":
        mono += pad([["A2", "E3", "C4"], ["F2", "C3", "A3"], ["C3", "G3", "E4"], ["G2", "D3", "B3"]], bar * 1.5, len(mono) / SR, 0.30)
        for b in range(int(dur / bar) + 2):
            for s in (0, 2.5):
                if rng.random() < 0.7:
                    place(mono, piano_note(note(rng.choice(["E5", "A5", "C6", "B5", "G5"])), 3.0, 0.16, 0.9), b * bar + s * beat)
        mono = lowpass(mono, 3000)
        noise = rng.standard_normal(len(mono))
        rain = bandpass(noise, 900, 7000) * (0.75 + 0.25 * np.sin(2 * np.pi * 0.13 * np.arange(len(mono)) / SR))
        rain = rain / (np.abs(rain).max() + 1e-9) * 0.22
        for _ in range(int(dur * 9)):  # titik air
            d = rng.standard_normal(int(0.004 * SR)) * np.exp(-np.arange(int(0.004 * SR)) / 40)
            place(rain, bandpass(np.pad(d, (0, 400)), 1500, 6000) * rng.uniform(0.05, 0.25), rng.uniform(0, dur + 2))
        mono += rain
    elif preset == "emotive":
        prog = [["A2", "E3", "A3", "C4", "E4"], ["F2", "C3", "F3", "A3", "C4"],
                ["C3", "G3", "C4", "E4", "G4"], ["E2", "B2", "E3", "G#3", "B3"]]
        patt = [0, 2, 3, 4, 3, 2, 4, 3]
        for b in range(int(dur / bar) + 2):
            ch = prog[b % 4]
            for i, p in enumerate(patt):
                place(mono, pluck_note(note(ch[p]), beat * 1.8, 0.5 if i else 0.75), b * bar + i * beat / 2)
            place(mono, piano_note(note(ch[0]) / 2 * 2, bar + 1, 0.5, 0.5), b * bar)
        mono += pad([["A2", "E3", "C4"], ["F2", "C3", "A3"], ["C3", "G3", "E4"], ["E2", "B2", "G#3"]], bar, len(mono) / SR, 0.16)
        mono = lowpass(mono, 6500)
    elif preset == "kalimba":   # kalimba / music box D major 72 BPM, rasa pagi yang ringan
        beat = 60 / 72.0; bar = beat * 4
        prog = [["D3", "A3", "D4"], ["B2", "F#3", "B3"], ["G2", "D3", "G3"], ["A2", "E3", "A3"]]
        scale = ["D5", "E5", "F#5", "A5", "B5", "D6", "A4", "F#5"]
        def tine(f, dur, vel):
            t = np.arange(int(dur * SR)) / SR
            v = np.sin(2 * np.pi * f * t) * np.exp(-t * 2.2) + 0.35 * np.sin(2 * np.pi * f * 5.4 * t) * np.exp(-t * 14)
            return v * np.clip(t / 0.002, 0, 1) * np.clip((dur - t) / 0.1, 0, 1) * vel
        for b in range(int(dur / bar) + 2):
            ch = prog[b % 4]
            place(mono, tine(note(ch[0]), bar, 0.45), b * bar)
            for i in range(8):
                if i in (0, 3, 5) or rng.random() < 0.35:
                    place(mono, tine(note(rng.choice(scale)), beat * 2.5, 0.28 + 0.1 * (i == 0)), b * bar + i * beat / 2)
        mono += pad([["D3", "A3", "F#4"], ["B2", "F#3", "D4"], ["G2", "D3", "B3"], ["A2", "E3", "C#4"]], bar, len(mono) / SR, 0.10)
        mono = lowpass(mono, 7000)
    elif preset == "strings":   # strings sinematik D minor, swell perlahan + cello
        beat = 60 / 64.0; bar = beat * 4
        chords = [["D3", "F3", "A3", "D4"], ["A#2", "D3", "F3", "A#3"], ["F2", "A2", "C3", "F3"], ["C3", "E3", "G3", "C4"]]
        t = np.arange(len(mono)) / SR
        for i in range(int(dur / bar) + 2):
            a = i * bar - 0.8
            m = (t >= a) & (t < a + bar + 1.6)
            tt = t[m] - a
            env = np.sin(np.pi * np.clip(tt / (bar + 1.6), 0, 1)) ** 2
            v = np.zeros_like(tt)
            for nn in chords[i % 4]:
                f0 = note(nn)
                for det in (-0.18, 0.0, 0.21):
                    fv = (f0 + det) * (1 + 0.004 * np.sin(2 * np.pi * 5.2 * tt + det * 9))
                    ph = 2 * np.pi * np.cumsum(fv) / SR
                    v += sum(np.sin(k * ph) / k for k in range(1, 7))
            cel = note(chords[i % 4][0]) / 2
            v += 1.6 * sum(np.sin(2 * np.pi * k * cel * tt) / k ** 1.4 for k in range(1, 6))
            mono[m] += v * env
        mono = lowpass(mono, 2600)
        mono = mono - lowpass(mono, 55)
    elif preset == "guitar":    # gitar akustik fingerpicking G major 92 BPM, hangat
        beat = 60 / 92.0; bar = beat * 4
        prog = [["G2", "B3", "D4", "G4"], ["E2", "B3", "E4", "G4"], ["C3", "C4", "E4", "G4"], ["D3", "A3", "D4", "F#4"]]
        patt = [(0, 0), (2, 0.5), (1, 1), (3, 1.5), (0, 2), (2, 2.5), (1, 3), (3, 3.5)]
        for b in range(int(dur / bar) + 2):
            ch = prog[b % 4]
            for k, (p, s) in enumerate(patt):
                f = note(ch[p]) if p else note(ch[0]) * (1.5 if k == 4 else 1)
                place(mono, pluck_note(f, beat * 2.2, 0.55 if p == 0 else 0.38), b * bar + s * beat + rng.uniform(0, 0.012))
        mono += pad([["G2", "D3", "B3"], ["E2", "B2", "G3"], ["C3", "G3", "E4"], ["D3", "A3", "F#3"]], bar, len(mono) / SR, 0.05)
        mono = lowpass(mono, 5000)
    elif preset == "ambient":   # drone lembut sahaja; naikkan orig_vol supaya bunyi alam (air terjun) jadi utama
        bar = 60 / 60.0 * 4
        mono += pad([["D2", "A2", "E3"], ["C2", "G2", "D3"]], bar * 2, len(mono) / SR, 0.35)
        for b in range(int(dur / bar) + 2):
            if rng.random() < 0.6:
                place(mono, piano_note(note(rng.choice(["A4", "E5", "D5", "F#5"])), 4.0, 0.12, 0.6), b * bar + rng.uniform(0, 2))
        mono = lowpass(mono, 1800)
    else:
        sys.exit(f"preset muzik tak dikenali: {preset}")
    st = reverb(mono / (np.abs(mono).max() + 1e-9))
    t = np.arange(len(st)) / SR
    st *= (np.clip(t / 0.8, 0, 1) * np.clip((dur - t) / 1.2, 0, 1))[:, None]
    st = st[: int(dur * SR)]
    st /= np.abs(st).max() + 1e-9
    st *= 0.6
    with wave.open(path, "wb") as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes((st * 32767).astype(np.int16).tobytes())


# ---------------------------------------------------------------- video
def shot_filter(sh, w, h, d):
    """Isi kanvas 9:16 (b-roll penuh skrin) + gerakan kamera perlahan."""
    move = sh.get("move", "push")
    amt = float(sh.get("amount", 0.07))
    speed = float(sh.get("speed", 1.0))
    pre = f"setpts=PTS/{speed}," if speed != 1.0 else ""
    if w > h and move in ("push", "pull", "none", "pan_l", "pan_r", "auto"):
        # landskap: crop 9:16 dari tengah (atau sapu kiri/kanan sepanjang shot)
        if move == "auto":
            move = "pan_r"
        sc = f"scale=-2:{H}:flags=lanczos"
        sw = int(round(w * H / h / 2) * 2)
        span = max(0, sw - W)
        if move in ("pan_l", "pan_r"):
            frac = float(sh.get("pan", 0.6))
            a, b = (span * (1 - frac) / 2, span * (1 + frac) / 2)
            if move == "pan_l":
                a, b = b, a
            return f"{pre}{sc},crop={W}:{H}:'{a:.1f}+({b - a:.1f})*t/{d:.3f}':0"
        cx = span * float(sh.get("x", 0.5))
        pre = f"{pre}{sc},crop={W}:{H}:{cx:.0f}:0,"
    else:
        pre = f"{pre}scale={W}:{H}:force_original_aspect_ratio=increase:flags=lanczos,crop={W}:{H},"
    # zoom = skala asas (1.15 = potong 15% tepi, cth. buang orang di bawah); fx/fy = titik fokus 0..1
    z0 = float(sh.get("zoom", 1.0))
    fx, fy = float(sh.get("fx", 0.5)), float(sh.get("fy", 0.5))
    if move in ("push", "pull") or z0 != 1.0:
        if move == "push":
            z = f"({z0}+{amt}*t/{d:.3f})"
        elif move == "pull":
            z = f"({z0}+{amt}-{amt}*t/{d:.3f})"
        else:
            z = f"({z0})"
        return (f"{pre}scale=w='trunc({W}*{z}/2)*2':h='trunc({H}*{z}/2)*2':eval=frame:flags=bicubic,"
                f"crop={W}:{H}:'(iw-{W})*{fx}':'(ih-{H})*{fy}'")
    if move in ("drift_up", "drift_down"):
        z = 1 + amt
        y = f"(ih-{H})*t/{d:.3f}" if move == "drift_down" else f"(ih-{H})*(1-t/{d:.3f})"
        return f"{pre}scale={int(W * z) // 2 * 2}:-2,crop={W}:{H}:'(iw-{W})/2':'{y}'"
    return pre.rstrip(",")


def render(P):
    tmp = tempfile.mkdtemp(prefix="trail_")
    grade = P.get("grade", "cinematic")
    vig, grain, glow, sky = GRADE_DEFAULTS[grade]
    vig, grain, glow, sky = (P.get("vignette", vig), P.get("grain", grain), P.get("glow", glow),
                             P.get("sky", sky))
    parts, dur = [], 0.0
    for i, sh in enumerate(P["shots"]):
        src = os.path.join(P["footage"], sh["file"]) if P.get("footage") else sh["file"]
        w, h, _ = probe(src)
        d = float(sh["d"])
        speed = float(sh.get("speed", 1.0))
        vf = shot_filter(sh, w, h, d) + f",fps={FPS},setsar=1,format=yuv420p"
        p = os.path.join(tmp, f"s{i}.mp4")
        cmd = ["ffmpeg", "-v", "error", "-y", "-ss", str(sh.get("s", 0)), "-t", f"{d * speed:.3f}", "-i", src]
        if has_audio(src):
            af = (f"atempo={max(speed, 0.5)}," if speed != 1.0 else "") + "aresample=44100,aformat=channel_layouts=stereo"
            cmd += ["-vf", vf, "-af", af, "-t", f"{d:.3f}"]
        else:
            cmd += ["-f", "lavfi", "-t", f"{d:.3f}", "-i", "anullsrc=r=44100:cl=stereo", "-vf", vf, "-map", "0:v", "-map", "1:a"]
        cmd += ["-c:v", "libx264", "-preset", "fast", "-crf", "14", "-c:a", "aac", "-b:a", "192k", "-shortest", p]
        run(cmd)
        parts.append(p)
        dur += d
    # penapis concat (bukan demuxer -c copy: klip iPhone dengan metadata putaran berbeza jadi rosak)
    cat = os.path.join(tmp, "cat.mp4")
    ins = sum([["-i", p] for p in parts], [])
    cf = "".join(f"[{k}:v][{k}:a]" for k in range(len(parts))) + f"concat=n={len(parts)}:v=1:a=1[v][a]"
    run(["ffmpeg", "-v", "error", "-y", *ins, "-filter_complex", cf, "-map", "[v]", "-map", "[a]",
         "-c:v", "libx264", "-preset", "fast", "-crf", "14", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", cat])

    # teks
    overlays = []  # (png, t0, t1, fade)
    mode = P.get("mode", "quote")
    if mode == "quote" and P.get("quote"):
        q = P["quote"]
        png = os.path.join(tmp, "quote.png")
        x0, y0 = int(W * q.get("x", 0.235)), int(H * q.get("y", 0.40))
        lum = bg_luma(cat, min(dur / 2, 2.0), (x0, y0, x0 + int(W * q.get("width", 0.54)), y0 + 380))
        render_quote(q, png, auto_halo(q.get("halo", "auto"), lum))
        overlays.append((png, q.get("t0", 0.0), q.get("t1", dur), q.get("fade", 0.0)))
    for k, ph in enumerate(P.get("phrases", [])):
        png = os.path.join(tmp, f"ph{k}.png")
        py = int(H * P.get("phrase_y", 0.50))
        lum = bg_luma(cat, (ph["t0"] + ph["t1"]) / 2, (W // 4, py - 60, W * 3 // 4, py + 60))
        render_phrase(ph["text"], png, P.get("phrase_size", 37), P.get("phrase_y", 0.50), P.get("phrase_weight", "Medium"),
                      auto_halo(ph.get("halo", P.get("halo", "auto")), lum))
        print(f"  frasa {k + 1}: latar {lum:.2f} -> halo {auto_halo(ph.get('halo', P.get('halo', 'auto')), lum):.2f}")
        overlays.append((png, ph["t0"], ph["t1"], ph.get("fade", 0.18)))

    # muzik
    music = P.get("music", "piano")
    if music in ("piano", "rain", "emotive", "kalimba", "strings", "guitar", "ambient"):
        mp = os.path.join(tmp, "music.wav")
        make_music(music, dur, mp, P.get("seed", 11))
        music = mp

    # graf filter akhir: grade -> glow -> vignette -> grain -> teks (teks tak kena grade)
    fc = [f"[0:v]{GRADES[grade]}[g0]"]
    last = "g0"
    if glow > 0:
        fc.append(f"[{last}]split[ga][gb];[gb]curves=all='0/0 0.6/0 1/1',gblur=sigma=40[gl];"
                  f"[ga][gl]blend=all_mode=screen:all_opacity={glow}[g1]")
        last = "g1"
    inputs = ["-i", cat]
    if sky:
        sp = os.path.join(tmp, "sky.png")
        sky_png(sp, float(sky), float(P.get("sky_depth", 0.42)))
        inputs += ["-loop", "1", "-t", f"{dur:.3f}", "-i", sp]
        fc.append(f"[1:v]format=rgba[skyl];[{last}][skyl]overlay=0:0:format=auto[g1s]")
        last = "g1s"
    post = []
    if vig:
        post.append(f"vignette=angle={vig}")
    if grain:
        post.append(f"noise=alls={grain}:allf=t")
    fi, fo = P.get("fade_in", 0.0), P.get("fade_out", 0.0)
    if fi:
        post.append(f"fade=t=in:d={fi}")
    if fo:
        post.append(f"fade=t=out:st={dur - fo:.3f}:d={fo}")
    if post:
        fc.append(f"[{last}]{','.join(post)}[g2]")
        last = "g2"
    base = inputs.count("-i")  # bilangan input setakat ni
    for k, (png, t0, t1, fd) in enumerate(overlays):
        inputs += ["-loop", "1", "-t", f"{dur:.3f}", "-i", png]
        idx = base + k
        chain = "format=rgba"
        if fd:
            chain += f",fade=t=in:st={t0}:d={fd}:alpha=1,fade=t=out:st={max(t0, t1 - fd):.3f}:d={fd}:alpha=1"
        fc.append(f"[{idx}:v]{chain}[t{k}]")
        fc.append(f"[{last}][t{k}]overlay=0:0:enable='between(t,{t0},{t1})':format=auto[o{k}]")
        last = f"o{k}"
    mi = inputs.count("-i")
    inputs += ["-i", music]
    ov, mv = P.get("orig_vol", 0.0), P.get("music_vol", 1.0)
    afo = P.get("audio_fade_out", 1.0)
    fc.append(f"[0:a]volume={ov}[oa];[{mi}:a]aresample=44100,aformat=channel_layouts=stereo,volume={mv},atrim=0:{dur:.3f}[ma];"
              f"[oa][ma]amix=inputs=2:duration=first:normalize=0,afade=t=out:st={max(0, dur - afo):.3f}:d={afo},"
              f"loudnorm=I=-14:TP=-1.5:LRA=11[a]")
    os.makedirs(os.path.dirname(os.path.abspath(P["out"])), exist_ok=True)
    run(["ffmpeg", "-v", "error", "-y", *inputs, "-filter_complex", ";".join(fc),
         "-map", f"[{last}]", "-map", "[a]", "-t", f"{dur:.3f}", "-c:v", "libx264", "-preset", "medium", "-crf", "18",
         "-maxrate", "14M", "-bufsize", "28M",
         "-pix_fmt", "yuv420p", "-r", str(FPS), "-c:a", "aac", "-b:a", "192k", "-ar", "44100",
         "-movflags", "+faststart", P["out"]])
    if not P.get("keep_tmp"):
        shutil.rmtree(tmp, ignore_errors=True)
    print(P["out"], round(dur, 2), "s")


def shake(p, d=None, s=None, t=None):
    """Skor goyang kamera: purata beza frame (160 px, 10 fps). <10 stabil (b-roll elok), >18 goyang (jalan sambil rakam).
    Tanpa s/t: ukur 6 s di tengah klip. Dengan --per-sec dalam sheet, guna untuk cari segmen stabil."""
    if s is None:
        d = d or probe(p)[2]
        s, t = max(0.0, d / 2 - 3), min(6.0, d)
    r = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{s:.2f}", "-t", f"{t:.2f}", "-i", p, "-vf",
                        "scale=160:-2,fps=10,format=gray,tblend=all_mode=difference,signalstats,"
                        "metadata=print:key=lavfi.signalstats.YAVG:file=-", "-f", "null", "-"],
                       capture_output=True, text=True)
    v = [float(x.split("=")[1]) for x in r.stdout.split() if x.startswith("lavfi.signalstats.YAVG=")]
    return float(np.mean(v[1:])) if len(v) > 1 else 99.0


def sheet(folder, out, min_d=5.0):
    """Contact sheet: satu frame dari tengah setiap klip >= min_d saat, bernombor, untuk pilih b-roll."""
    exts = (".mov", ".mp4", ".m4v", ".mkv")
    files = sorted(f for f in os.listdir(folder) if f.lower().endswith(exts))
    tiles, idx = [], []
    tmp = tempfile.mkdtemp(prefix="sheet_")
    for f in files:
        p = os.path.join(folder, f)
        try:
            w, h, d = probe(p)
        except Exception:
            continue
        if d < min_d:
            continue
        png = os.path.join(tmp, f"{len(tiles):03d}.png")
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{d / 2:.2f}", "-i", p, "-frames:v", "1",
                        "-vf", "scale=200:200:force_original_aspect_ratio=decrease,pad=200:220:(ow-iw)/2:0", png])
        if os.path.exists(png):
            sh = shake(p, d)
            tag = "STABIL" if sh < 10 else ("sederhana" if sh < 18 else "goyang")
            im = Image.open(png).convert("RGB")
            ImageDraw.Draw(im).text((4, 202), f"{len(tiles) + 1}. {d:.0f}s {'L' if w > h else 'P'} {tag}",
                                    fill=(120, 255, 120) if sh < 10 else (255, 220, 0) if sh < 18 else (255, 90, 90))
            tiles.append(im)
            idx.append({"n": len(tiles), "file": f, "dur": round(d, 2), "w": w, "h": h, "shake": round(sh, 1)})
    cols = 8
    rows = (len(tiles) + cols - 1) // cols
    S = Image.new("RGB", (cols * 200, max(1, rows) * 220))
    for i, im in enumerate(tiles):
        S.paste(im, ((i % cols) * 200, (i // cols) * 220))
    S.save(out, quality=88)
    json.dump(idx, open(os.path.splitext(out)[0] + ".json", "w", encoding="utf-8"), indent=1)
    print(out, len(tiles), "klip")


if __name__ == "__main__":
    a = sys.argv[1:]
    if not a:
        sys.exit(__doc__)
    if a[0] == "sheet":
        sheet(a[1], a[2], float(a[a.index("--min") + 1]) if "--min" in a else 5.0)
    elif a[0] == "steady":  # skor goyang setiap saat untuk satu klip: cari julat s..s+d yang stabil
        d = probe(a[1])[2]
        print(" ".join(f"{i}s:{shake(a[1], s=i, t=1.1):.0f}" for i in range(int(d))))
    elif a[0] == "music":
        make_music(a[1], float(a[2]), a[3]); print(a[3])
    else:
        render(json.load(open(a[0], encoding="utf-8")))
