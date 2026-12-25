"""color-grade: betulkan warna (correction) dahulu, kemudian beri look (grading), semak dengan scope.

usage:
  PY grade.py check CLIP [--out DIR]                      ukur + gambar scope sebelum / selepas (tiada render)
  PY grade.py looks CLIP [--at SAAT] [--out DIR]          satu gambar: asal, dibetulkan, dan semua look
  PY grade.py run   CLIP... --look NAMA --out DIR         render video + simpan LUT .cube
  PY grade.py lut   CLIP --look NAMA --out DIR            .cube sahaja (CapCut / DaVinci / Premiere / ffmpeg lut3d)

pilihan:
  --look      natural | clean | teal-orange | warm-film | moody | golden | forest | bw | none  (asal: natural)
  --strength  0-1, kekuatan look (asal 0.4; julat elok 0.25-0.5)
  --input     auto | rec709 | hlg | pq | slog3 | applelog | vlog     (auto kenal HLG / PQ sahaja, LOG mesti diberitahu)
  --input-lut FAIL.cube    LUT rasmi kamera -> Rec.709 (cth. D-Log M), dipakai sebelum semua langkah lain
  --shots     video dah siap potong: kesan setiap shot dan betulkan satu-satu
  --match REF klip / gambar rujukan: samakan putih, cerah dan tepu shot ni dengan REF
  --skin x,y,w,h   kotak muka (0-1): betulkan HUE kulit ke garisan kulit vectorscope (tak ubah cerah kulit)
  --wb 0-1    kekuatan white balance auto (asal 0.7; 0 = kekalkan, cth. senja / lilin)
  --temp / --tint / --exposure / --contrast / --sat   pelarasan tangan (-1..1, asal 0)
  --no-correct     langkau pembetulan auto
  --glow / --grain / --vignette   tindih nilai look (0 = tutup)
  --ss S --t T     render sebahagian (sampel)      --keep-name   nama fail sama macam asal (folder lain)
"""
import argparse, json, math, os, subprocess, sys, tempfile
from concurrent.futures import ThreadPoolExecutor

import numpy as np
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
LUMA = np.array([0.2126, 0.7152, 0.0722])
SKIN = 123.0                       # garisan kulit pada vectorscope (darjah dari paksi Cb)
IMG = {".jpg", ".jpeg", ".png", ".webp"}

# Look penuh (strength 1.0) sengaja kuat; ia dicampur 25-50%.
# curve: titik luma. sh/mid/hi: tambahan RGB ikut bayang / tengah / highlight. ls: tepu di bayang, highlight.
# bands: {hue vectorscope: (lebar, putar hue, darab tepu, tambah luma)}. finish: glow, grain, vignette.
# Hue: merah 103, kulit 123, kuning 175, hijau 230, cyan 283, biru 355, magenta 50.
LOOKS = {
    "none":        dict(finish=(0, 0, 0)),
    "natural":     dict(curve=[(0, 0), (.25, .19), (.5, .52), (.75, .82), (1, 1)], sat=1.22, ls=(.75, .85), finish=(0, 0, 0)),
    "clean":       dict(curve=[(0, 0), (.25, .24), (.5, .57), (.75, .84), (1, .99)], sat=1.0, ls=(.4, .7),
                        sh=(-.02, 0, .03), bands={175: (28, 0, .6, 0), 230: (35, 0, .6, 0)}, finish=(0, 0, 0)),
    "teal-orange": dict(curve=[(0, .03), (.25, .16), (.5, .49), (.75, .83), (1, .97)], sat=1.1, ls=(.9, .85),
                        sh=(-.20, .03, .17), mid=(.05, 0, -.05), hi=(.17, .04, -.17),
                        bands={230: (35, 35, .55, -.05), 355: (40, -50, .95, 0), 175: (25, -25, .85, 0)}, finish=(.12, 3, .25)),
    "warm-film":   dict(curve=[(0, .14), (.25, .27), (.5, .51), (.75, .72), (1, .88)], sat=.75, ls=(.7, .6),
                        sh=(.03, .01, .05), mid=(.06, .02, -.07), hi=(.13, .05, -.17),
                        bands={230: (35, -28, .45, -.04), 355: (40, -15, .55, 0)}, finish=(.14, 5, .25)),
    "moody":       dict(curve=[(0, .09), (.25, .14), (.5, .35), (.75, .60), (1, .80)], sat=.35, ls=(.7, .6),
                        sh=(-.09, .01, .08), hi=(.01, .02, -.02), bands={230: (40, -15, .4, -.08)}, finish=(.08, 5, .4)),
    "golden":      dict(curve=[(0, .05), (.25, .24), (.5, .55), (.75, .81), (1, .96)], sat=1.02, ls=(.8, .95),
                        sh=(.02, -.01, .03), mid=(.12, .03, -.13), hi=(.22, .08, -.24),
                        bands={230: (35, -38, .75, 0)}, finish=(.18, 4, .25)),
    # hutan / air terjun Malaysia: hijau neon jadi olive, bayang sejuk sedikit, kulit dan tanah kekal hangat
    "forest":      dict(curve=[(0, .03), (.25, .19), (.5, .48), (.75, .77), (1, .95)], sat=.95, ls=(.7, .8),
                        sh=(-.09, .02, .07), hi=(.11, .05, -.11),
                        bands={215: (40, -30, .3, -.10)}, finish=(.12, 3, .3)),
    "bw":          dict(curve=[(0, .02), (.25, .16), (.5, .5), (.75, .84), (1, .98)], sat=0, finish=(.08, 6, .3)),
}


# ---------- log / HDR -> Rec.709 ----------
def _mat(prim, dst=((.64, .33), (.30, .60), (.15, .06)), w=(.3127, .3290)):
    def m(p):
        M = np.array([[x / y, 1, (1 - x - y) / y] for x, y in p]).T
        return M * np.linalg.solve(M, np.array([w[0] / w[1], 1, (1 - w[0] - w[1]) / w[1]]))
    return np.linalg.inv(m(dst)) @ m(prim)


BT2020 = ((.708, .292), (.170, .797), (.131, .046))
GAMUT = {"hlg": BT2020, "pq": BT2020, "applelog": BT2020,
         "slog3": ((.766, .275), (.225, .800), (.089, -.087)),        # S-Gamut3.Cine
         "vlog": ((.730, .280), (.165, .840), (.100, -.030))}


def to_709(x, kind):
    if kind == "slog3":
        v = x * 1023
        lin = np.where(v >= 171.2102946929, 10 ** ((v - 420) / 261.5) * .19 - .01, (v - 95) * .01125 / (171.2102946929 - 95))
    elif kind == "vlog":
        lin = np.where(x < .181, (x - .125) / 5.6, 10 ** ((x - .598206) / .241514) - .00873)
    elif kind == "applelog":
        r0, c, b, g, d = -.05641088, 47.28711236, .00964052, .08550479, .69336945
        lin = np.where(x >= c * (.01 - r0) ** 2, 2 ** ((x - d) / g) - b, np.sqrt(np.maximum(x, 0) / c) + r0)
    elif kind == "hlg":
        lin = np.where(x <= .5, x * x / 3, (np.exp((x - .55991073) / .17883277) + .28466892) / 12)
        lin = lin * np.maximum(lin @ np.array([.2627, .6780, .0593]), 1e-6)[:, None] ** .2 / .203   # 203 nit = putih
    elif kind == "pq":
        p = np.maximum(x, 0) ** (1 / 78.84375)
        lin = 10000 / 203 * (np.maximum(p - .8359375, 0) / (18.8515625 - 18.6875 * p)) ** (1 / .1593017578125)
    lin = np.maximum(lin @ _mat(GAMUT[kind]).T, 0)
    pk = lin.max(1, keepdims=True)                                     # gulung highlight, kekalkan hue
    roll = np.where(pk > .6, .6 + .4 * (1 - np.exp(-(pk - .6) / .4)), pk)
    lin = lin * roll / np.maximum(pk, 1e-6)
    if kind in ("hlg", "pq"):                                          # cahaya skrin -> songsang gamma skrin 2.4
        return lin ** (1 / 2.4)
    return np.where(lin < .018, 4.5 * lin, 1.099 * lin ** .45 - .099)


def read_cube(p):
    n, rows = 0, []
    for ln in open(p, encoding="utf-8", errors="replace"):
        s = ln.split()
        if not s or s[0].startswith("#"):
            continue
        if s[0] == "LUT_3D_SIZE":
            n = int(s[1])
        elif s[0].lstrip("+-")[0].isdigit() or s[0].lstrip("+-")[0] == ".":
            rows.append([float(v) for v in s[:3]])
    if not n or len(rows) != n ** 3:
        sys.exit(f"{p}: bukan LUT 3D .cube yang sah")
    return np.array(rows).reshape(n, n, n, 3)                          # indeks [b][g][r]


def sample_cube(c, x):
    n = c.shape[0]
    f = np.clip(x, 0, 1) * (n - 1)
    i = np.minimum(f.astype(int), n - 2); f = f - i
    out = 0
    for k in range(8):
        d = np.array([k & 1, k >> 1 & 1, k >> 2])
        w = np.prod(np.where(d, f, 1 - f), 1, keepdims=True)
        j = i + d
        out = out + w * c[j[:, 2], j[:, 1], j[:, 0]]
    return out


# ---------- warna ----------
def smooth(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def split(rgb):
    y = rgb @ LUMA
    return y, (rgb[:, 2] - y) / 1.8556, (rgb[:, 0] - y) / 1.5748


def join(y, cb, cr):
    r, b = y + 1.5748 * cr, y + 1.8556 * cb
    return np.stack([r, (y - .2126 * r - .0722 * b) / .7152, b], 1)


def hue(cb, cr):
    return np.degrees(np.arctan2(cr, cb)) % 360


def near(h, c, w):
    return np.exp(-(((h - c + 180) % 360 - 180) / w) ** 2)


def curve(x, pts):
    """monotone cubic (tiada scipy)"""
    px, py = np.array(pts, float).T
    h, d = np.diff(px), np.diff(py) / np.diff(px)
    m = np.concatenate([[d[0]], np.where(d[1:] * d[:-1] > 0, 2 * d[1:] * d[:-1] / np.where(d[1:] + d[:-1] == 0, 1, d[1:] + d[:-1]), 0), [d[-1]]])
    x = np.clip(x, 0, 1)
    i = np.clip(np.searchsorted(px, x, "right") - 1, 0, len(h) - 1)
    t = (x - px[i]) / h[i]
    return ((1 + 2 * t) * (1 - t) ** 2 * py[i] + t * (1 - t) ** 2 * h[i] * m[i]
            + t * t * (3 - 2 * t) * py[i + 1] + t * t * (t - 1) * h[i] * m[i + 1])


def relum(rgb, y0, y1):
    """tukar luma, kekalkan hue; tepu ikut skala lembut supaya bayang tak jadi neon"""
    s = np.clip((y1 + .02) / (y0 + .02), .3, 2.2)[:, None]
    return y1[:, None] + (rgb - y0[:, None]) * s ** .8


def correct(rgb, c):
    if not c:
        return rgb
    lin = np.maximum(rgb, 0) ** 2.2 * np.array(c["gain"])
    x = lin ** (1 / 2.2)
    y = x @ LUMA
    y1 = np.clip((y - c["black"]) / (c["white"] - c["black"]), 0, None)
    y1 = np.where(y1 < 1, np.minimum(y1, 1) ** c["gamma"], y1)
    if c["contrast"]:
        y1 = y1 + c["contrast"] * .5 * np.sin(2 * np.pi * (np.clip(y1, 0, 1) - .5)) / math.pi
    x = relum(x, y, y1)
    y, cb, cr = split(x)
    if c.get("skin_rot"):
        h, s = hue(cb, cr), np.hypot(cb, cr)
        a = np.radians(h + c["skin_rot"] * near(h, c["skin_hue"], 22))
        cb, cr = s * np.cos(a), s * np.sin(a)
    x = join(y, cb * c["sat"], cr * c["sat"])
    over = x.max(1) > 1                                                # hampir putih: kurangkan tepu, bukan potong saluran
    if over.any():
        yy = np.minimum(x[over] @ LUMA, 1)[:, None]
        d = x[over] - yy
        x[over] = yy + d * np.minimum(1, (1 - yy) / np.maximum(d.max(1, keepdims=True), 1e-6))
    return np.clip(x, 0, 1)


def look(rgb, name, k):
    L = LOOKS[name]
    if name == "none" or k <= 0:
        return rgb
    y0 = rgb @ LUMA
    y1 = curve(y0, L.get("curve", [(0, 0), (1, 1)]))
    x = relum(rgb, y0, y1)
    w_sh, w_hi = (1 - y0) ** 2 * smooth(0, .12, y0), smooth(.35, 1, y0) * (1 - .7 * smooth(.9, 1, y0))
    w_mid = np.clip(1 - np.abs(y0 - .5) * 2, 0, 1)
    tint = sum(w[:, None] * np.array(L.get(n, (0, 0, 0))) for n, w in (("sh", w_sh), ("mid", w_mid), ("hi", w_hi)))
    x = x + tint - (tint @ LUMA)[:, None]
    y, cb, cr = split(x)
    h0, s0 = hue(*split(rgb)[1:]), np.hypot(*split(rgb)[1:])
    h, s = hue(cb, cr), np.hypot(cb, cr)
    chroma = smooth(.01, .06, s0)
    rot, mul, dy = 0, 1, 0
    for c, (w, r, m, l) in L.get("bands", {}).items():
        g = near(h0, c, w) * chroma
        rot, mul, dy = rot + r * g, mul * (1 + (m - 1) * g), dy + l * g
    lo, hi = L.get("ls", (1, 1))
    s = s * mul * L.get("sat", 1) * (lo + (1 - lo) * smooth(0, .3, y)) * (hi + (1 - hi) * (1 - smooth(.7, 1, y)))
    a = np.radians(h + rot)
    cb, cr = s * np.cos(a), s * np.sin(a)
    if L.get("sat", 1) > 0:                                            # lindung kulit: warna kulit ikut look 40% sahaja
        _, b0, r0 = split(relum(rgb, y0, y1))
        p = .6 * near(h0, SKIN, 20) * smooth(.02, .06, s0)
        cb, cr = cb + (b0 - cb) * p, cr + (r0 - cr) * p
    if L.get("sat", 1) == 0:                                           # hitam putih: tepu mesti sifar pada apa-apa kekuatan
        rgb = np.repeat(y0[:, None], 3, 1)
    return np.clip(rgb + k * (join(y + dy, cb, cr) - rgb), 0, 1)


# ---------- baca klip ----------
def run(cmd, **kw):
    r = subprocess.run(cmd, stdin=subprocess.DEVNULL, capture_output=True, **kw)
    if r.returncode:
        sys.exit("ffmpeg gagal: " + r.stderr.decode("utf-8", "replace")[-1500:])
    return r


def probe(p):
    d = json.loads(run(["ffprobe", "-v", "error", "-show_streams", "-show_format", "-of", "json", p]).stdout)
    v = next((s for s in d["streams"] if s["codec_type"] == "video"), None)
    if not v:
        sys.exit(f"{p}: tiada video")
    a = next((s for s in d["streams"] if s["codec_type"] == "audio"), None)
    rot = next((abs(int(s["rotation"])) for s in v.get("side_data_list", []) if "rotation" in s), 0)
    w, h = (v["height"], v["width"]) if rot % 180 == 90 else (v["width"], v["height"])
    n, m = map(int, v["r_frame_rate"].split("/"))
    img = os.path.splitext(p)[1].lower() in IMG
    return dict(w=w, h=h, fps=n / m if m else 30, dur=0 if img else float(d["format"].get("duration") or v.get("duration") or 0), img=img,
                space=v.get("color_space"), trc=v.get("color_transfer"), pix=v.get("pix_fmt", ""), audio=a and a["codec_name"])


def in_rgb(i, fmt):
    """YUV -> RGB dengan matriks betul (klip tanpa tag dikira bt709, bukan bt601)"""
    if "rgb" in i["pix"] or i["pix"].startswith("gbr"):
        return f"format={fmt}"
    m = {"bt2020nc": "bt2020", "bt2020c": "bt2020", "smpte170m": "bt601", "bt470bg": "bt601"}.get(i["space"], "bt601" if i["img"] else "bt709")
    return f"scale=in_color_matrix={m}:out_range=pc:flags=accurate_rnd+full_chroma_int,format={fmt}"


def frame(p, i, t, width):
    w, h = width, max(2, round(i["h"] * width / i["w"]))
    ss = [] if i["img"] else ["-ss", f"{t:.3f}"]
    r = run(["ffmpeg", "-v", "error", *ss, "-i", p, "-frames:v", "1", "-vf", f"scale={w}:{h}:flags=area,{in_rgb(i, 'rgb48le')}", "-f", "rawvideo", "-"])
    a = np.frombuffer(r.stdout, "<u2")
    return a[:w * h * 3].reshape(h, w, 3) / 65535 if a.size >= w * h * 3 else None


def frames(p, i, a=0, b=None, n=8, width=192):
    b = i["dur"] if b is None else b
    ts = [0] if i["img"] else [a + (b - a) * (k + .5) / n for k in range(n)]
    with ThreadPoolExecutor(4) as ex:
        f = [x for x in ex.map(lambda t: frame(p, i, t, width), ts) if x is not None]
    if not f:
        sys.exit(f"{p}: tak dapat baca frame")
    return np.stack(f)


def shots(p, i, width=160):
    """sekali baca: titik potong + frame kecil untuk ukuran setiap shot"""
    w, h = width, max(2, round(i["h"] * width / i["w"]))
    fps = min(6, 900 / max(i["dur"], 1))
    with tempfile.TemporaryDirectory() as tmp:
        r = run(["ffmpeg", "-v", "error", "-i", os.path.abspath(p), "-an", "-filter_complex",
                 f"[0:v:0]scale={w}:{h}:flags=area,split[a][b];[a]select='gt(scene,0.3)',metadata=print:file=c.txt[x];"
                 f"[b]fps={fps:.4f}:round=down,{in_rgb(i, 'rgb24')}[y]", "-map", "[x]", "-f", "null", "-", "-map", "[y]", "-f", "rawvideo", "-"], cwd=tmp)
        c = os.path.join(tmp, "c.txt")
        txt = open(c).read() if os.path.exists(c) else ""
    f = np.frombuffer(r.stdout, np.uint8)
    f = f[:len(f) // (w * h * 3) * w * h * 3].reshape(-1, h, w, 3)
    cuts = [0.0]
    for ln in txt.splitlines():
        if "pts_time:" in ln:
            t = float(ln.split("pts_time:")[1].split()[0])
            if t - cuts[-1] >= .3 and i["dur"] - t >= .2:
                cuts.append(t)
    spans, small = list(zip(cuts, cuts[1:] + [i["dur"] + 1])), []
    t = np.arange(len(f)) / fps
    for a, b in spans:
        k = np.flatnonzero((t > a + .04) & (t < b - .04))
        k = k[np.linspace(0, len(k) - 1, min(4, len(k))).astype(int)] if len(k) else k
        small.append(f[k] / 255 if len(k) else frames(p, i, a, min(b, i["dur"]), 1, width))
    return spans, small


# ---------- ukur ----------
def pixels(f):
    px = f.reshape(len(f), -1, 3)
    live = px.max((0, 2)) > .03                                        # buang bar hitam (letterbox)
    return px[:, live if live.mean() > .05 else slice(None)].reshape(-1, 3)


def neutral(px):
    """anggaran warna cahaja dari pixel hampir kelabu; pulang log(r/g), log(b/g) dan keyakinan"""
    g = np.zeros(2)
    lin = np.maximum(px, 1e-4) ** 2.2
    frac = 0
    for lim in (.30, .24, .18, .18):
        x = (lin * np.exp([-g[0], 0, -g[1]])) ** (1 / 2.2)
        mx, y = x.max(1), x @ LUMA
        ok = ((mx - x.min(1)) / np.maximum(mx, .01) < lim) & (y > .12) & (px.max(1) < .97)
        frac = ok.mean()
        if ok.sum() < 200:
            return np.zeros(2), 0.0
        q = np.log(lin[ok])
        g = np.array([np.median(q[:, 0] - q[:, 1]), np.median(q[:, 2] - q[:, 1])])
    return g, float(min(1, frac / .12))


def stats(px, box=None):
    y, cb, cr = split(px)
    q = np.percentile(y, [.5, 50, 99.5])
    g, conf = neutral(px)
    s = dict(black=q[0], mid=q[1], white=q[2], sat=float(np.hypot(cb, cr).mean()), clip_hi=float((px.min(1) > .985).mean() * 100),
             clip_lo=float((px.max(1) < .012).mean() * 100), rg=g[0], bg=g[1], conf=conf)
    if box is not None:
        _, b, r = split(box)
        c = np.hypot(b, r) > .03
        s["skin_hue"] = float(np.median(hue(b, r)[c])) if c.sum() > 30 else None
    return {k: v if v is None else round(float(v), 4) for k, v in s.items()}


def crop(f, box):
    if not box:
        return None
    x, y, w, h = box
    H, W = f.shape[1:3]
    c = f[:, int(y * H):max(int((y + h) * H), int(y * H) + 1), int(x * W):max(int((x + w) * W), int(x * W) + 1)]
    return c.reshape(-1, 3)


def solve(px, o, ref=None, box=None):
    """nilai pembetulan. Had kecil disengajakan: grading bukan penyelamat footage"""
    s = stats(px)
    c = dict(gain=[1, 1, 1], black=0., white=1., gamma=1., sat=1., contrast=o.contrast * .3)
    if not o.no_correct:
        tgt = np.array([ref["rg"], ref["bg"]]) if ref else np.zeros(2)
        k = s["conf"] * (1. if ref and ref["conf"] > .2 else o.wb)
        d = np.clip((tgt - [s["rg"], s["bg"]]) * k, -.42, .42)
        if not ref:                                                    # daun hutan bukan cast lampu: buang hijau separuh sahaja
            d = d - .5 * max(0, d.mean())
        c["gain"] = [math.exp(d[0]), 1., math.exp(d[1])]
        tb, tw = (ref["black"], ref["white"]) if ref else (.02, .93)
        c["black"] = float(np.clip(s["black"] - tb, 0, .08))
        c["white"] = float(np.clip(1 - (tw - s["white"]) if s["white"] < tw else 1, .84, 1))
        m = float(np.clip((s["mid"] - c["black"]) / (c["white"] - c["black"]), .02, .98))
        t = ref["mid"] if ref else float(np.clip(m, .33, .52))
        c["gamma"] = float(np.clip(math.log(np.clip(t, .05, .95)) / math.log(m), .78, 1.25 if ref else 1.08))
        if box is not None and not ref and np.median(box @ LUMA) < .55:
            c["gamma"] = min(c["gamma"], 1.)                           # langit cerah jangan gelapkan muka
        if ref:
            c["sat"] = float(np.clip(ref["sat"] / max(s["sat"], .005), .75, 1.3))
    g = np.array(c["gain"]) * np.exp([.35 * o.temp + .12 * o.tint, -.12 * o.tint, -.35 * o.temp + .12 * o.tint])
    c["gain"] = [float(v) for v in g / (g @ LUMA)]                     # cerah kekal, cuma warna berubah
    c["gamma"] *= math.exp(-.5 * o.exposure)
    c["sat"] *= 1 + o.sat
    if box is not None:
        h = stats(correct(box, c), correct(box, c))["skin_hue"]
        if h is not None and abs(h - SKIN) < 45:
            c["skin_hue"], c["skin_rot"] = h, float(np.clip((SKIN - h) * .6, -8, 8))
        else:
            print("amaran: kotak --skin tak nampak macam kulit, hue kulit tak diubah")
    return c


# ---------- satu klip ----------
def kind_of(i, o):
    if o.input != "auto":
        return o.input
    return {"arib-std-b67": "hlg", "smpte2084": "pq"}.get(i["trc"], "rec709")


class Clip:
    def __init__(s, p, o, ref=None):
        s.p, s.o, s.i = p, o, probe(p)
        s.kind = kind_of(s.i, o)
        s.cube = read_cube(o.input_lut) if o.input_lut else None
        if o.shots and not s.i["img"]:
            s.spans, small = shots(p, s.i)
        else:
            s.spans, small = [(0, s.i["dur"])], [frames(p, s.i)]
        s.parts = []
        for f in small:
            f = s.base(f)
            px, bx = pixels(f), crop(f, o.skin)
            s.parts.append(dict(px=px, box=bx, c=solve(px, o, ref, bx)))

    def base(s, f):
        x = f.reshape(-1, 3)
        x = sample_cube(s.cube, x) if s.cube is not None else x
        return np.clip(to_709(x, s.kind) if s.kind != "rec709" else x, 0, 1).reshape(f.shape)

    def full(s, f, c, name=None, k=None):
        x = correct(s.base(f).reshape(-1, 3), c)
        return look(x, name or s.o.look, s.o.strength if k is None else k).reshape(f.shape)

    def lut(s, path, c):
        n = 65 if s.kind != "rec709" or s.cube is not None else 33
        v = np.linspace(0, 1, n)
        b, g, r = np.meshgrid(v, v, v, indexing="ij")
        t = s.full(np.stack([r, g, b], -1).reshape(-1, 3), c)
        with open(path, "w", encoding="ascii", newline="\n") as f:
            f.write(f'TITLE "color-grade {s.o.look} {s.o.strength}"\nLUT_3D_SIZE {n}\n')
            np.savetxt(f, t, fmt="%.6f")

    def report(s, k=0):
        P = s.parts[k]
        a, b = stats(P["px"], P["box"]), None
        out = look(correct(P["px"], P["c"]), s.o.look, s.o.strength)
        bx = None if P["box"] is None else look(correct(P["box"], P["c"]), s.o.look, s.o.strength)
        b, w = stats(out, bx), []
        if s.kind == "rec709" and s.cube is None and a["white"] - a["black"] < .6 and a["sat"] < .05 and "10" in s.i["pix"]:
            w.append("kelabu dan 10-bit: mungkin LOG. Semak kamera, guna --input atau --input-lut")
        if a["clip_hi"] > 3:
            w.append(f"{a['clip_hi']:.1f}% highlight dah terbakar dalam footage asal, tak boleh diselamatkan")
        if b["clip_hi"] > a["clip_hi"] + 1 or b["clip_lo"] > a["clip_lo"] + 2:
            w.append("grade menambah clipping: turunkan --strength / --contrast / --exposure")
        if a["conf"] < .3:
            w.append("sikit sangat pixel kelabu: white balance auto dilemahkan, tengok dengan mata")
        if b.get("skin_hue") is not None and 10 < abs(b["skin_hue"] - SKIN) < 45:
            w.append(f"hue kulit {b['skin_hue']:.0f} (garisan {SKIN:.0f}): " + ("terlalu merah jambu" if b["skin_hue"] < SKIN else "terlalu kuning / hijau"))
        c = {k2: ([round(x, 3) for x in v] if isinstance(v, list) else round(v, 3)) for k2, v in P["c"].items()}
        return dict(sebelum=a, selepas=b, pembetulan=c, amaran=w)


# ---------- gambar semakan ----------
def font(sz):
    for p in (os.path.join(HERE, "../../../assets/fonts/Inter-VF.ttf"), "D:/CLAUDE/kerja/_fonts/Inter-VF.ttf"):
        if os.path.exists(p):
            return ImageFont.truetype(p, sz)
    return ImageFont.load_default(sz)


def pic(a):
    return Image.fromarray((np.clip(a, 0, 1) * 255 + .5).astype(np.uint8))


def scope(f, w=420, h=200):
    """parade RGB + vectorscope dengan garisan kulit"""
    x = f.reshape(-1, 3)
    im = np.zeros((h, w, 3))
    cols = np.tile(np.arange(f.shape[1]), f.shape[0])
    pw = w // 3
    for c in range(3):
        H = np.histogram2d((1 - x[:, c]) * (h - 1), cols * pw / f.shape[1], bins=[h, pw], range=[[0, h], [0, pw]])[0]
        im[:, c * pw:(c + 1) * pw] += np.clip(H / max(np.percentile(H[H > 0], 95), 1), 0, 1)[..., None] ** .6 * np.where(np.arange(3) == c, 1, .25)
    im[[0, h // 2, h - 1]] += .25
    _, cb, cr = split(x)
    H = np.histogram2d((.35 - cr) / .7 * h, (cb + .35) / .7 * h, bins=[h, h], range=[[0, h], [0, h]])[0]
    v = np.repeat((np.clip(H / max(np.percentile(H[H > 0], 95), 1), 0, 1) ** .6)[..., None], 3, 2)
    vi = pic(v); d = ImageDraw.Draw(vi); a = math.radians(SKIN)
    d.line([h / 2, h / 2, h / 2 + math.cos(a) * h / 2, h / 2 - math.sin(a) * h / 2], fill=(255, 170, 90))
    d.ellipse([1, 1, h - 2, h - 2], outline=(70, 70, 70))
    out = Image.new("RGB", (w + h + 10, h)); out.paste(pic(im), (0, 0)); out.paste(vi, (w + 10, 0))
    return out


def check_sheet(cl, k, path, at=None):
    a, b = cl.spans[k]
    f = frame(cl.p, cl.i, at if at is not None else (a + min(b, cl.i["dur"])) / 2, 640 if cl.i["w"] > cl.i["h"] else 400)
    c = cl.parts[k]["c"]
    rows = [("Asal", cl.base(f)), ("Dibetulkan", cl.full(f, c, "none")), (f"{cl.o.look} {cl.o.strength:.0%}", cl.full(f, c))]
    H, W = f.shape[:2]
    cw = max(W, 630)
    sh = Image.new("RGB", (cw * 3 + 40, H + 260), (18, 18, 18)); d = ImageDraw.Draw(sh)
    for n, (t, x) in enumerate(rows):
        X = 10 + n * (cw + 10)
        d.text((X, 8), t, font=font(24), fill="white")
        sh.paste(pic(x), (X + (cw - W) // 2, 44)); sh.paste(scope(x), (X, H + 54))
    sh.save(path, quality=90)


def looks_sheet(cl, path, at=None):
    t = at if at is not None else cl.i["dur"] / 2
    k = next((n for n, (a, b) in enumerate(cl.spans) if a <= t < b), 0)
    f = frame(cl.p, cl.i, t, 480 if cl.i["w"] > cl.i["h"] else 330)
    c, H, W = cl.parts[k]["c"], *f.shape[:2]
    cells = [("asal", cl.base(f)), ("dibetulkan", cl.full(f, c, "none"))] + [(n, cl.full(f, c, n)) for n in LOOKS if n != "none"]
    sh = Image.new("RGB", (5 * (W + 8) + 8, 2 * (H + 42) + 8), (18, 18, 18)); d = ImageDraw.Draw(sh)
    for n, (t, x) in enumerate(cells):
        X, Y = 8 + n % 5 * (W + 8), n // 5 * (H + 42)
        d.text((X, Y + 8), t, font=font(22), fill="white"); sh.paste(pic(x), (X, Y + 40))
    sh.save(path, quality=90)


# ---------- render ----------
def render(cl, out, tmp):
    o, i = cl.o, cl.i
    fin = [v if u is None else u for u, v in zip((o.glow, o.grain, o.vignette), LOOKS[o.look].get("finish", (0, 0, 0)))]
    scale = 1. if o.strength <= 0 else min(1., o.strength / .4)
    glow, grain, vig = [v if u is not None else v * scale for u, v in zip((o.glow, o.grain, o.vignette), fin)]
    luts, off = [], o.ss or 0
    for k, (a, b) in enumerate(cl.spans):
        if b <= off or (o.t and a >= off + o.t):
            continue                                                   # shot di luar sampel
        cl.lut(os.path.join(tmp, f"s{k}.cube"), cl.parts[k]["c"])
        e = .5 / i["fps"]
        en = f":enable='gte(t,{a - off - e:.4f})*lt(t,{b - off - e:.4f})'" if len(cl.spans) > 1 else ""
        luts.append(f"lut3d=s{k}.cube:interp=tetrahedral{en}")
    fc = f"[0:v:0]{in_rgb(i, 'gbrp10le')},{','.join(luts)}"
    if glow > 0:
        q = max(2, round(min(i["w"], i["h"]) / 40))                     # glow dikira pada saiz 1/4, jimat masa
        fc += (f",split[a][b];[b]scale=iw/4:ih/4,curves=all='0/0 0.6/0 1/1',gblur=sigma={q / 2:.1f},scale={i['w']}:{i['h']}:flags=bilinear,format=gbrp10le[g];"
               f"[a][g]blend=all_mode=screen:all_opacity={min(1, glow * 2):.3f}")
    fc += ",scale=out_color_matrix=bt709:out_range=tv:flags=accurate_rnd+full_chroma_int,format=yuv420p"
    if vig > 0:
        fc += f",vignette=angle={vig:.3f}"
    if grain > 0:
        fc += f",noise=c0s={max(1, round(grain))}:c0f=t"
    fc += ",setparams=range=tv:color_primaries=bt709:color_trc=bt709:colorspace=bt709[v]"
    seek = (["-ss", str(o.ss)] if o.ss else []) + (["-t", str(o.t)] if o.t else [])
    au = ["-c:a", "copy"] if i["audio"] in ("aac", "mp3", "ac3") and not seek else ["-c:a", "aac", "-b:a", "256k"]
    part = out + ".part" + os.path.splitext(out)[1]
    run(["ffmpeg", "-v", "error", "-y", *seek, "-i", os.path.abspath(cl.p), "-filter_complex", fc, "-map", "[v]", "-map", "0:a:0?",
         "-fps_mode", "passthrough", "-c:v", "libx264", "-preset", o.preset, "-crf", str(o.crf), "-pix_fmt", "yuv420p", *au,
         "-movflags", "+faststart", os.path.abspath(part)], cwd=tmp)
    os.replace(part, out)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("cmd", choices=["check", "looks", "run", "lut"]); ap.add_argument("clips", nargs="+")
    ap.add_argument("--out", default="."); ap.add_argument("--look", default="natural", choices=list(LOOKS))
    ap.add_argument("--strength", type=float, default=.4); ap.add_argument("--wb", type=float, default=.7)
    ap.add_argument("--input", default="auto", choices=["auto", "rec709", *GAMUT]); ap.add_argument("--input-lut")
    ap.add_argument("--match"); ap.add_argument("--skin", type=lambda s: [float(v) for v in s.split(",")])
    for n in ("temp", "tint", "exposure", "contrast", "sat"):
        ap.add_argument("--" + n, type=float, default=0.)
    for n in ("glow", "grain", "vignette", "at", "ss", "t"):
        ap.add_argument("--" + n, type=float)
    for n in ("shots", "no-correct", "keep-name"):
        ap.add_argument("--" + n, action="store_true")
    ap.add_argument("--crf", type=int, default=16); ap.add_argument("--preset", default="fast")
    o = ap.parse_args()
    if not 0 <= o.strength <= 1:
        sys.exit("--strength mesti 0 hingga 1")
    if o.skin and len(o.skin) != 4:
        sys.exit("--skin perlu x,y,w,h")
    if o.shots and o.cmd == "lut":
        sys.exit("lut: satu .cube untuk satu shot, jangan guna --shots")
    os.makedirs(o.out, exist_ok=True)
    ref = None
    if o.match:
        ri = probe(o.match)
        x = pixels(frames(o.match, ri)); k = {"arib-std-b67": "hlg", "smpte2084": "pq"}.get(ri["trc"])
        ref = stats(np.clip(to_709(x, k), 0, 1) if k else x)
    for p in o.clips:
        cl = Clip(p, o, ref)
        stem = os.path.join(o.out, os.path.splitext(os.path.basename(p))[0])
        if o.cmd == "looks":
            looks_sheet(cl, stem + "_looks.jpg", o.at); print(stem + "_looks.jpg"); continue
        rep = [dict(shot=[round(a, 2), round(min(b, cl.i["dur"]), 2)], **cl.report(k)) for k, (a, b) in enumerate(cl.spans)]
        res = dict(klip=os.path.basename(p), input=cl.kind, look=o.look, strength=o.strength, shots=rep)
        if o.cmd == "check":
            k = next((n for n, (a, b) in enumerate(cl.spans) if o.at is not None and a <= o.at < b), 0)
            check_sheet(cl, k, stem + "_scope.jpg", o.at); res["gambar"] = stem + "_scope.jpg"
        if o.cmd in ("lut", "run") and len(cl.spans) == 1:
            cl.lut(f"{stem}_{o.look}.cube", cl.parts[0]["c"]); res["cube"] = f"{stem}_{o.look}.cube"
        if o.cmd == "run":
            if cl.i["img"]:
                sys.exit("run untuk video sahaja; gambar guna check / looks / lut")
            out = os.path.join(o.out, os.path.basename(p)) if o.keep_name else f"{stem}_{o.look}.mp4"
            if os.path.exists(out) and os.path.samefile(out, p):
                sys.exit("folder --out sama dengan footage asal: pilih folder lain supaya asal tak ditindih")
            with tempfile.TemporaryDirectory() as tmp:
                render(cl, out, tmp)
            res["video"] = out
        print(json.dumps(res, ensure_ascii=False, indent=None if len(rep) > 1 else 1), flush=True)


if __name__ == "__main__":
    main()
