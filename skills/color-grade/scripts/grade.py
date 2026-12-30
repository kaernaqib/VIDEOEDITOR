"""color-grade: betulkan warna (correction) dahulu, kemudian beri look (grading), semak dengan scope.

usage:
  PY grade.py check CLIP [--out DIR]                      ukur + gambar scope sebelum / selepas (tiada render)
  PY grade.py looks CLIP [--at SAAT] [--out DIR]          satu gambar: asal, dibetulkan, dan semua look
  PY grade.py run   CLIP... --look NAMA --out DIR         render video + simpan LUT .cube
  PY grade.py lut   CLIP --look NAMA --out DIR            .cube sahaja (CapCut / DaVinci / Premiere / ffmpeg lut3d)
  PY grade.py learn REF... --name NAMA [--for KLIP] --out DIR   tiru warna video / gambar rujukan, simpan jadi look NAMA
                                                          (--for = footage dia sendiri: jauh lebih tepat, dan buat gambar banding)

pilihan:
  --look      natural | clean | teal-orange | warm-film | moody | golden | forest | dense-film | bw | none  (asal: natural)
  --strength  0-1, kekuatan look (asal 0.4, julat elok 0.25-0.5; look dari `learn` asal 0.85)
  --input     auto | rec709 | hlg | pq | slog3 | applelog | vlog     (auto kenal HLG / PQ sahaja, LOG mesti diberitahu)
  --input-lut FAIL.cube    LUT rasmi kamera -> Rec.709 (cth. D-Log M), dipakai sebelum semua langkah lain
  --look-lut  FAIL.cube    LUT kreatif Rec.709 sendiri / beli, ganti --look (ikut --strength juga)
  --shots     video dah siap potong: kesan setiap shot dan betulkan satu-satu
  --match REF klip / gambar rujukan: samakan putih, cerah dan tepu shot ni dengan REF
  --skin x,y,w,h   kotak muka (0-1): betulkan HUE kulit ke garisan kulit vectorscope (tak ubah cerah kulit)
  --wb 0-1    kekuatan white balance auto (asal 0.7; 0 = kekalkan, cth. senja / lilin)
  --temp / --tint / --contrast   pelarasan tangan (-1..1, asal 0; contrast berpaksi middle gray)
  --exposure  dalam STOP cahaya (cth. -0.3), hitam dan putih kekal
  --highlights / --shadows   -1..1; highlights -0.4 + shadows 0.3 = lembut "milky"
  --sat       pekatkan warna cara filem (makin tepu makin gelap); --vibrance = utamakan warna pudar
  --slice "kuning:hue=-20,sat=-0.3,luma=0.05"   ubah satu warna sahaja (boleh ulang)
              warna: merah oren kuning hijau cyan biru ungu
  --pop WARNA      pudarkan semua kecuali satu warna (kulit dijaga)
  --no-correct     langkau pembetulan auto
  --glow / --grain / --vignette   tindih nilai look (0 = tutup); --grain-size 1-4 (asal 1.5)
  --ss S --t T     render sebahagian (sampel)      --keep-name   nama fail sama macam asal (folder lain)
"""
import argparse, glob, json, math, os, re, subprocess, sys, tempfile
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
    # highlight ditekan, midtone diangkat, hitam kekal pekat, warna redup tapi padat
    "dense-film":  dict(curve=[(0, .01), (.25, .22), (.5, .50), (.75, .68), (1, .84)], sat=.72, ls=(.8, .6),
                        sh=(-.02, 0, .03), hi=(.05, .02, -.06), dens=1.35,
                        bands={230: (35, -20, .7, -.05), 355: (40, -12, .8, -.03)}, finish=(.10, 6, .25)),
    "bw":          dict(curve=[(0, .02), (.25, .16), (.5, .5), (.75, .84), (1, .98)], sat=0, finish=(.08, 6, .3)),
}


LEARNED = os.path.join(HERE, "..", "looks")                            # look yang ditiru dari rujukan


def load_learned():
    for p in sorted(glob.glob(os.path.join(LEARNED, "*.json"))):
        d = json.load(open(p, encoding="utf-8"))
        L = d["look"]
        L["bands"] = {float(k): tuple(v) for k, v in L.get("bands", {}).items()}
        LOOKS[os.path.splitext(os.path.basename(p))[0]] = dict(L, learned=True)


HUES = {"merah": (103, 14), "oren": (123, 14), "kuning": (172, 24), "hijau": (228, 32), "cyan": (283, 26), "biru": (350, 32), "ungu": (50, 28)}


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


def decode(x, kind):
    """log / HDR -> cahaya linear Rec.709; warna luar gamut dimampatkan, bukan dipotong"""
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
    lin = lin @ _mat(GAMUT[kind]).T
    top = np.maximum(lin.max(1, keepdims=True), 1e-6)                  # cara ACES: jarak dari saluran paling terang
    d = (top - lin) / top
    d = np.where(d > .8, .8 + .2 * (1 - np.exp(-(d - .8) / .2)), d)
    return np.maximum(top * (1 - d), 0)


def tone(lin, kind):
    pk = lin.max(1, keepdims=True)                                     # gulung highlight, kekalkan hue
    roll = np.where(pk > .6, .6 + .4 * (1 - np.exp(-(pk - .6) / .4)), pk)
    lin = lin * roll / np.maximum(pk, 1e-6)
    if kind in ("hlg", "pq"):                                          # cahaya skrin -> songsang gamma skrin 2.4
        return lin ** (1 / 2.4)
    return np.where(lin < .018, 4.5 * lin, 1.099 * lin ** .45 - .099)


def to_709(x, kind):
    return tone(decode(x, kind), kind)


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


def dense(rgb, gain=1., vib=0.):
    """tepu dalam HSV (V tetap): warna makin pekat makin gelap, macam filem.
    gain utamakan warna yang dah tepu, vib utamakan warna pudar. Kulit dan bayang bising kena separuh."""
    if gain == 1 and not vib:
        return rgb
    mx = rgb.max(1); S = (mx - rgb.min(1)) / np.maximum(mx, 1e-4)
    f = gain / (1 + (gain - 1) * S * S) if gain > 1 else np.full(len(S), float(gain))
    f = f * (1 + vib * (1 - S) ** 2)
    _, cb, cr = split(rgb)
    w = smooth(.02, .12, mx) * (1 - .5 * near(hue(cb, cr), SKIN, 18) * smooth(.02, .06, np.hypot(cb, cr)))
    f = np.minimum(1 + (f - 1) * w, 1 / np.maximum(S, 1e-4))
    out = mx[:, None] - (mx[:, None] - rgb) * f[:, None]
    lo = np.minimum(f, 1) < 1                                          # kurangkan tepu: kekalkan cerah asal
    if lo.any():
        out[lo] += ((rgb[lo] - out[lo]) @ LUMA)[:, None]
    return out


def slices(rgb, o):
    """ubah satu warna / serlahkan satu warna (macam Color Slice dan Hue vs Sat)"""
    if not o.slice and not o.pop:
        return rgb
    y, cb, cr = split(rgb)
    h, s = hue(cb, cr), np.hypot(cb, cr)
    chroma, rot, mul, dy = smooth(.015, .07, s), 0, 1, 0
    if o.pop:
        c, w = HUES[o.pop]
        keep = np.maximum(near(h, c, w * 1.2), .75 * near(h, SKIN, 18))
        mul = .55 + .6 * keep
    for n, v in o.slice:
        g = near(h, *HUES[n]) * chroma
        rot, mul, dy = rot + v["hue"] * g, mul * (1 + v["sat"] * g), dy + v["luma"] * g
    a = np.radians(h + rot)
    return np.clip(join(y + dy, s * mul * np.cos(a), s * mul * np.sin(a)), 0, 1)


def correct(rgb, c):
    if not c:
        return rgb
    lin = np.maximum(rgb, 0) ** 2.2 * np.array(c["gain"])
    x = lin ** (1 / 2.2)
    y = x @ LUMA
    y1 = np.clip((y - c["black"]) / (c["white"] - c["black"]), 0, None)
    y1 = np.where(y1 < 1, np.minimum(y1, 1) ** c["gamma"], y1)
    y1 = np.clip(y1, 0, 1)
    if c["ev"]:                                                        # stop dalam cahaya linear; 0 dan 1 kekal
        k, l = 2 ** c["ev"], y1 ** 2.2
        y1 = (k * l / (1 + (k - 1) * l)) ** (1 / 2.2)
    if c["contrast"]:                                                  # paksi middle gray (18% = 0.41)
        e, p = 1 + c["contrast"], .41
        y1 = np.where(y1 < p, p * (y1 / p) ** e, 1 - (1 - p) * ((1 - y1) / (1 - p)) ** e)
    if c["highlights"] or c["shadows"]:
        y1 = y1 + .2 * c["highlights"] * smooth(.35, 1, y1) + .12 * c["shadows"] * (1 - y1) ** 4
    x = relum(x, y, y1)
    y, cb, cr = split(x)
    if c.get("skin_rot"):
        h, s = hue(cb, cr), np.hypot(cb, cr)
        a = np.radians(h + c["skin_rot"] * near(h, c["skin_hue"], 22))
        cb, cr = s * np.cos(a), s * np.sin(a)
    x = dense(join(y, cb * c["sat"], cr * c["sat"]), c["dens"], c["vib"])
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
    if L.get("cube") is not None:
        return np.clip(rgb + k * (sample_cube(L["cube"], rgb) - rgb), 0, 1)
    y0 = rgb @ LUMA
    y1 = curve(y0, L.get("curve", [(0, 0), (1, 1)]))
    x = relum(rgb, y0, y1)
    w_sh, w_hi = (1 - y0) ** 2 * smooth(0, .12, y0), smooth(.35, 1, y0) * (1 - .7 * smooth(.9, 1, y0))
    w_mid = np.clip(1 - np.abs(y0 - .5) * 2, 0, 1)
    tint = sum(w[:, None] * np.array(L.get(n, (0, 0, 0))) for n, w in (("sh", w_sh), ("mid", w_mid), ("hi", w_hi)))
    x = dense(np.clip(x + tint - (tint @ LUMA)[:, None], 0, 1), max(L.get("sat", 1), L.get("dens", 1)))
    y, cb, cr = split(x)
    h0, s0 = hue(*split(rgb)[1:]), np.hypot(*split(rgb)[1:])
    h, s = hue(cb, cr), np.hypot(cb, cr)
    chroma = smooth(.01, .06, s0)
    rot, mul, dy = 0, 1, 0
    for c, (w, r, m, l) in L.get("bands", {}).items():
        g = near(h0, c, w) * chroma
        rot, mul, dy = rot + r * g, mul * (1 + (m - 1) * g), dy + l * g
    lo, hi = L.get("ls", (1, 1))
    s = s * mul * min(L.get("sat", 1), 1) * (lo + (1 - lo) * smooth(0, .3, y)) * (hi + (1 - hi) * (1 - smooth(.7, 1, y)))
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


def skin_wb(box, d):
    """anjakan temp / tint terkecil yang bawa hue kulit ke garisan kulit"""
    best = (1e9, np.zeros(2))
    for t in np.linspace(-.3, .3, 13):
        for m in np.linspace(-.12, .12, 7):
            e = np.array([t + m, -t + m])
            x = (np.maximum(box, 0) ** 2.2 * np.exp([d[0] + e[0], 0, d[1] + e[1]])) ** (1 / 2.2)
            _, cb, cr = split(x)
            cost = (np.median(hue(cb, cr)) - SKIN) ** 2 / 100 + np.sum(e * e) * 12
            if cost < best[0]:
                best = (cost, e)
    return best[1]


def solve(px, o, ref=None, box=None):
    """nilai pembetulan. Had kecil disengajakan: grading bukan penyelamat footage"""
    s = stats(px)
    c = dict(gain=[1, 1, 1], black=0., white=1., gamma=1., sat=1., contrast=o.contrast * .6,
             ev=o.exposure, highlights=o.highlights, shadows=o.shadows, dens=1 + o.sat, vib=o.vibrance)
    if not o.no_correct:
        tgt = np.array([ref["rg"], ref["bg"]]) if ref else np.zeros(2)
        k = s["conf"] * (1. if ref and ref["conf"] > .2 else o.wb)
        d = np.clip((tgt - [s["rg"], s["bg"]]) * k, -.42, .42)
        if box is not None and s["conf"] < .3 and not ref and o.wb:    # tiada benda kelabu: guna kulit untuk white balance
            d = d + skin_wb(box, d) * o.wb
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
    if box is not None:
        h = stats(correct(box, c), correct(box, c))["skin_hue"]
        if h is not None and abs(h - SKIN) < 45:
            c["skin_hue"], c["skin_rot"] = h, float(np.clip((SKIN - h) * .6, -8, 8))
        else:
            print("amaran: kotak --skin tak nampak macam kulit, hue kulit tak diubah")
    return c


def solve_light(lin, kind, o, ref=None, box=None):
    """LOG / HDR: white balance dan exposure dalam cahaya linear SEBELUM tone map, jadi highlight masih boleh dikejar"""
    px, g, ev = tone(lin, kind), np.ones(3), o.exposure
    if not o.no_correct:
        first = argparse.Namespace(**{**vars(o), "exposure": 0.})
        g = np.array(solve(px, first, ref, None if box is None else tone(box, kind))["gain"])
        hdr = kind in ("hlg", "pq")                                     # HDR telefon dah terdedah betul; LOG selalu sengaja terlebih dedah
        m = float(np.median(lin @ LUMA))
        t = ref["mid"] if ref else float(np.clip(tone(np.full((1, 3), m), kind)[0, 0], *((.33, .5) if hdr else (.37, .43))))
        e = np.linspace(-2, 1.5, 141) if not hdr else np.linspace(-.5, .5, 41)
        got = tone(np.repeat(m * 2 ** e[:, None], 3, 1), kind)[:, 0]
        ev += float(e[np.abs(got - t).argmin()])
    else:
        g = np.array(solve(px, o)["gain"])
    pre = g * 2 ** ev
    rest = argparse.Namespace(**{**vars(o), "exposure": 0., "wb": 0., "temp": 0., "tint": 0.})
    c = solve(tone(lin * pre, kind), rest, None, None if box is None else tone(box * pre, kind))
    return dict(c, pre=[float(v) for v in pre], light_ev=ev)


# ---------- tiru rujukan ----------
Q = [.5, 2, 10, 25, 50, 75, 90, 98, 99.5]
ZONES = {"sh": (.04, .30), "mid": (.30, .60), "hi": (.60, .96)}
SECTORS = {215.: (160, 258, 42), 320.: (258, 385, 48)}                 # daun (kuning-hijau-cyan), langit / biru: (dari, hingga, lebar band)


def typical(n=24000):
    """footage biasa yang neutral, dipakai bila tiada --for"""
    g = np.random.default_rng(7)
    y = np.interp(g.random(n) * 100, [0] + Q + [100], [0, .02, .05, .14, .26, .42, .62, .80, .92, .95, 1])
    t = g.random(n)
    h = np.where(t < .28, g.normal(120, 14, n), np.where(t < .50, g.normal(205, 18, n), g.normal(340, 22, n)))
    c = np.where(t < .60, g.gamma(3, .022, n), g.gamma(2, .006, n)) * np.minimum(1, y * 4) * np.minimum(1, (1 - y) * 5)
    return np.clip(join(y, c * np.cos(np.radians(h)), c * np.sin(np.radians(h))), 0, 1)


def peak(cb, cr):
    """warna paling kerap berhampiran kelabu = warna yang diberi pada benda neutral"""
    H, ex, ey = np.histogram2d(cb, cr, bins=48, range=[[-.15, .15]] * 2)
    for _ in range(3):
        P = np.pad(H, 1, mode="edge")
        H = (P[:-2, 1:-1] + 2 * P[1:-1, 1:-1] + P[2:, 1:-1]); P = np.pad(H, 1, mode="edge")
        H = (P[1:-1, :-2] + 2 * P[1:-1, 1:-1] + P[1:-1, 2:]) / 16
    m = (ex[:-1] + ex[1:]) / 2
    H = H * np.exp(-(m[:, None] ** 2 + m[None] ** 2) / (2 * .07 ** 2))
    i, j = np.unravel_index(H.argmax(), H.shape)
    w = np.hypot(cb - m[i], cr - m[j]) < .02
    return np.array([cb[w].mean(), cr[w].mean()]) if w.any() else np.array([m[i], m[j]])


def feature(px):
    y, cb, cr = split(px)
    f = dict(q=np.percentile(y, Q), tint={}, sat={}, sec={})
    for n, (a, b) in ZONES.items():
        k = (y > a) & (y < b)
        if k.mean() < .02 or k.sum() < 150:
            continue
        t = peak(cb[k], cr[k])
        f["tint"][n], f["sat"][n] = t, float(np.hypot(cb[k] - t[0], cr[k] - t[1]).mean())
    f["chroma"] = float(np.hypot(cb, cr).mean())
    h, c = hue(cb, cr), np.hypot(cb, cr)
    for n, (a, b, _) in SECTORS.items():
        k = ((h - a) % 360 < b - a) & (c > .045) & (y > .08) & (y < .9)
        if k.mean() > .015 and k.sum() > 150:
            f["sec"][n] = (float(a + np.average((h[k] - a) % 360, weights=c[k])), float(c[k].mean()), float(k.mean()))
    return f


def gap(a, b):
    """jarak rasa warna antara dua set (0 = sama)"""
    d = [np.abs(a["q"] - b["q"]).mean() * 2]
    d += [np.hypot(*(a["tint"][n] - b["tint"][n])) * 4 for n in ZONES if n in a["tint"] and n in b["tint"]]
    d += [abs(a["sat"][n] - b["sat"][n]) * 4 for n in ZONES if n in a["sat"] and n in b["sat"]]
    return float(np.mean(d))


def learn(ref, base, face=False):
    """cari nilai look supaya footage neutral `base` dapat rasa warna `ref`. Pulang (look, jarak sebelum, jarak selepas)"""
    R, B = feature(ref), feature(base)
    mono = R["chroma"] < .008
    # lengkung: hitam dan putih diikut penuh, midtone separuh sahaja (cerah midtone banyak datang dari babak, bukan grade)
    kx = np.array([0, .25, .5, .75, 1.])
    bq, rq = np.maximum.accumulate(B["q"] + np.arange(len(Q)) * 1e-4), R["q"]
    d = np.interp(kx, bq, rq - bq)
    y = kx + np.clip(d * [1, .6, .6, .6, 1], [0] + ([-.02] * 3 if face else [-.10, -.12, -.12]) + [-.25], [.14, .10, .12, .10, 0])
    y[1:] = np.maximum(y[1:], y[:-1] + .08)
    L = dict(curve=[(float(a), float(min(b, 1))) for a, b in zip(kx, y)], sat=1., ls=(1., 1.), sh=(0, 0, 0), mid=(0, 0, 0), hi=(0, 0, 0),
             bands={}, finish=(0, 0, 0))
    if mono:
        L["sat"] = 0
    tint = {n: np.zeros(2) for n in ZONES}
    sat, zs = 1., {n: 1. for n in ZONES}
    best = (1e9, None)
    for it in range(9):
        L.update({n: tuple(float(v) for v in join(np.zeros(1), t[:1], t[1:])[0]) for n, t in tint.items()})
        LOOKS["_cuba"] = L
        F = feature(look(base, "_cuba", 1.))
        g = gap(F, R)
        if g < best[0]:
            best = (g, json.loads(json.dumps({k: v for k, v in L.items() if k != "bands"})) | {"bands": dict(L["bands"])})
        if mono:
            break
        for n in ZONES:
            if n in R["tint"] and n in F["tint"]:
                t = tint[n] + .8 * (R["tint"][n] - F["tint"][n]) * {"sh": 1.6, "mid": 1.2, "hi": 1.2}[n]
                m = {"sh": .16, "mid": .10, "hi": .14}[n]
                tint[n] = t * min(1, m / max(np.hypot(*t), 1e-6))
        both = [n for n in ZONES if n in R["sat"] and n in F["sat"]]
        if both:
            k = np.mean([R["sat"][n] for n in both]) / max(np.mean([F["sat"][n] for n in both]), .004)
            sat = float(np.clip(sat * np.clip(k, .6, 1.6) ** .6, .25, 1.6)); L["sat"] = sat
            rel = {n: (R["sat"][n] / max(F["sat"][n], .004)) / max(k, .1) for n in both}
            zs = {n: float(np.clip(zs[n] * rel.get(n, 1) ** .4, .4, 1.)) for n in ZONES}
            L["ls"] = (zs["sh"], zs["hi"])
        for n, (_, _, w) in SECTORS.items():
            if n in R["sec"] and n in F["sec"]:
                o = L["bands"].get(n, (w, 0., 1., 0.))
                L["bands"][n] = (w, float(np.clip(o[1] + .6 * (R["sec"][n][0] - F["sec"][n][0]), *((-35, 35) if n < 300 else (-25, 8)))),   # langit tak boleh jadi ungu
                                
                                 float(np.clip(o[2] * (R["sec"][n][1] / F["sec"][n][1]) ** .4, .4, 1.4)), 0.)
    LOOKS.pop("_cuba", None)
    return best[1], gap(B, R), best[0], R


# ---------- satu klip ----------
def kind_of(i, o):
    if o.input != "auto":
        return o.input
    return {"arib-std-b67": "hlg", "smpte2084": "pq"}.get(i["trc"], "rec709")


class Clip:
    def __init__(s, p, o, ref=None, span=None):                         # span = (dari, hingga) saat: ukur bahagian yang dipakai sahaja
        s.p, s.o, s.i = p, o, probe(p)
        s.kind = kind_of(s.i, o)
        s.cube = read_cube(o.input_lut) if o.input_lut else None
        if o.shots and not s.i["img"]:
            s.spans, small = shots(p, s.i)
        else:
            s.spans, small = [(0, s.i["dur"])], [frames(p, s.i, *(span or ()))]
        s.parts = []
        for f in small:
            raw, box = pixels(f), crop(f, o.skin)
            if s.light:
                c = solve_light(decode(raw, s.kind), s.kind, o, ref, None if box is None else decode(box, s.kind))
            else:
                c = solve(s.base(raw), o, ref, None if box is None else s.base(box))
            s.parts.append(dict(raw=raw, box=box, c=c))

    @property
    def light(s):
        return s.kind != "rec709" and s.cube is None

    def base(s, f, pre=None):
        x = f.reshape(-1, 3)
        if s.cube is not None:
            x = sample_cube(s.cube, x)
        elif s.light:
            x = tone(decode(x, s.kind) * (1 if pre is None else np.array(pre)), s.kind)
        return np.clip(x, 0, 1).reshape(f.shape)

    def full(s, f, c, name=None, k=None):
        x = look(correct(s.base(f.reshape(-1, 3), c.get("pre")), c), name or s.o.look, s.o.strength if k is None else k)
        return (x if name == "none" else slices(x, s.o)).reshape(f.shape)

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
        bx = P["box"]
        a = stats(s.base(P["raw"]), None if bx is None else s.base(bx))
        out = s.full(P["raw"], P["c"])
        b, w = stats(out, None if bx is None else s.full(bx, P["c"])), []
        neon = float(((out.max(1) > .97) & (out.min(1) < .03)).mean() * 100)
        if neon > 1:
            w.append(f"{neon:.1f}% pixel dah tepu habis (neon): turunkan --sat atau --strength")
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
    sh = Image.new("RGB", (6 * (W + 8) + 8, -(-len(cells) // 6) * (H + 42) + 8), (18, 18, 18)); d = ImageDraw.Draw(sh)
    for n, (t, x) in enumerate(cells):
        X, Y = 8 + n % 6 * (W + 8), n // 6 * (H + 42)
        d.text((X, Y + 8), t, font=font(22), fill="white"); sh.paste(pic(x), (X, Y + 40))
    sh.save(path, quality=90)


def learn_sheet(cl, refs, path, at=None):
    """rujukan | asal | hasil tiru, dengan scope"""
    t = at if at is not None else cl.i["dur"] / 2
    k = next((n for n, (a, b) in enumerate(cl.spans) if a <= t < b), 0)
    f = frame(cl.p, cl.i, t, 640 if cl.i["w"] > cl.i["h"] else 400)
    ims = [("Rujukan", refs)] + [("Asal", cl.base(f)), (f"Tiru {cl.o.strength:.0%}", cl.full(f, cl.parts[k]["c"]))]
    H = max(x.shape[0] for _, x in ims); cw = max(630, *(x.shape[1] for _, x in ims))
    sh = Image.new("RGB", (cw * 3 + 40, H + 260), (18, 18, 18)); d = ImageDraw.Draw(sh)
    for n, (t, x) in enumerate(ims):
        X = 10 + n * (cw + 10)
        d.text((X, 8), t, font=font(24), fill="white")
        sh.paste(pic(x), (X + (cw - x.shape[1]) // 2, 44)); sh.paste(scope(x), (X, H + 54))
    sh.save(path, quality=90)


def cmd_learn(o):
    if not o.name or not re.fullmatch(r"[a-z0-9][a-z0-9-]{1,40}", o.name):
        sys.exit("--name perlu huruf kecil, nombor dan sengkang, cth. --name bali-senja")
    dst = os.path.join(LEARNED, o.name + ".json")
    if o.name in LOOKS and not (LOOKS[o.name].get("learned") and o.replace):
        sys.exit(f"look '{o.name}' dah ada: guna nama lain" + (", atau --replace" if LOOKS[o.name].get("learned") else ""))
    px, shown = [], None
    for p in o.clips:
        i = probe(p)
        kind = {"arib-std-b67": "hlg", "smpte2084": "pq"}.get(i["trc"])
        f = frames(p, i, n=24)
        x = pixels(f)
        px.append((np.clip(to_709(x, kind), 0, 1) if kind else x)[::max(1, len(x) // 60000)])
        if shown is None:
            g = frame(p, i, o.ref_at if o.ref_at is not None else i["dur"] / 2, 640 if i["w"] > i["h"] else 400)
            shown = np.clip(to_709(g.reshape(-1, 3), kind), 0, 1).reshape(g.shape) if kind else g
    ref = np.concatenate(px)
    cl = None
    if o.target:
        o.look = "none"
        cl = Clip(o.target, o)
        base = np.concatenate([cl.full(P["raw"], P["c"], "none") for P in cl.parts])
        base = base[::max(1, len(base) // 60000)]
    else:
        base = typical()
    L, before, after, R = learn(ref, base, bool(o.skin))
    w = []
    if before > .02 and after > before * .6:
        w.append("babak rujukan terlalu lain dari footage: warna cuma dekat, tengok dengan mata")
    if R["q"][4] < .2:
        w.append("rujukan gelap (malam?): footage siang tak akan jadi malam, cerah midtone cuma diikut separuh")
    if 215. not in R["sec"]:
        w.append("sikit sangat hijau dalam rujukan: warna daun tak dapat ditiru")
    if 320. not in R["sec"]:
        w.append("sikit sangat biru dalam rujukan: warna langit tak dapat ditiru")
    os.makedirs(LEARNED, exist_ok=True)
    json.dump(dict(dari=[os.path.basename(p) for p in o.clips], untuk=o.target and os.path.basename(o.target), look=L), open(dst, "w", encoding="utf-8"),
              ensure_ascii=False, indent=1)
    res = dict(look=o.name, fail=os.path.normpath(dst), jarak_sebelum=round(before, 4), jarak_selepas=round(after, 4), nilai=L, amaran=w)
    if cl:
        LOOKS[o.name] = L; o.look = o.name
        res["gambar"] = os.path.join(o.out, o.name + "_tiru.jpg")
        learn_sheet(cl, shown, res["gambar"], o.at)
    print(json.dumps(res, ensure_ascii=False, indent=1))


# ---------- render ----------
def finish(o, w, h):
    """glow, vignette, grain ikut look, untuk video saiz w x h. Masuk RGB / YUV, keluar yuv420p bt709 tv."""
    fin = [v if u is None else u for u, v in zip((o.glow, o.grain, o.vignette), LOOKS[o.look].get("finish", (0, 0, 0)))]
    scale = 1. if o.strength <= 0 else min(1., o.strength / .4)
    glow, grain, vig = [v if u is not None else v * scale for u, v in zip((o.glow, o.grain, o.vignette), fin)]
    fc = "null"
    if glow > 0:
        q = max(2, round(min(w, h) / 40))                               # glow dikira pada saiz 1/4, jimat masa
        fc = (f"format=gbrp10le,split[cga][cgb];[cgb]scale=iw/4:ih/4,curves=all='0/0 0.6/0 1/1',gblur=sigma={q / 2:.1f},scale={w}:{h}:flags=bilinear,format=gbrp10le[cgg];"
              f"[cga][cgg]blend=all_mode=screen:all_opacity={min(1, glow * 2):.3f}")
    fc += "," + TO_YUV
    if vig > 0:
        fc += f",vignette=angle={vig:.3f}"
    if grain > 0:                                                      # penuh di bayang dan highlight, 30% di midtone (kulit kekal bersih)
        gs = max(1., o.grain_size * min(w, h) / 1080)
        gw, gh = max(2, round(w / gs / 2) * 2), max(2, round(h / gs / 2) * 2)
        fc += (f",split=3[cgc][cgn][cgm];[cgn]scale={gw}:{gh}:flags=fast_bilinear,lutyuv=y=128:u=128:v=128,"
               f"noise=c0s={max(1, round(grain * 1.6))}:c0f=t,scale={w}:{h}:flags=bicubic[cgn1];[cgc]split[cgc1][cgc2];"
               "[cgc1][cgn1]blend=c0_mode=grainmerge:c1_mode=normal:c1_opacity=1:c2_mode=normal:c2_opacity=1[cgr];"
               "[cgm]lutyuv=y='255*(0.3+0.7*min(1,pow(abs(val-120)/85,2)))':u=0:v=0[cgk];[cgc2][cgr][cgk]maskedmerge")
    return fc + ",setparams=range=tv:color_primaries=bt709:color_trc=bt709:colorspace=bt709"


TO_YUV = "scale=out_color_matrix=bt709:out_range=tv:flags=accurate_rnd+full_chroma_int,format=yuv420p"


def render(cl, out, tmp):
    o, i = cl.o, cl.i
    luts, off = [], o.ss or 0
    for k, (a, b) in enumerate(cl.spans):
        if b <= off or (o.t and a >= off + o.t):
            continue                                                   # shot di luar sampel
        cl.lut(os.path.join(tmp, f"s{k}.cube"), cl.parts[k]["c"])
        e = .5 / i["fps"]
        en = f":enable='gte(t,{a - off - e:.4f})*lt(t,{b - off - e:.4f})'" if len(cl.spans) > 1 else ""
        luts.append(f"lut3d=s{k}.cube:interp=tetrahedral{en}")
    fc = f"[0:v:0]{in_rgb(i, 'gbrp10le')},{','.join(luts)},{finish(o, i['w'], i['h'])}[v]"
    seek = (["-ss", str(o.ss)] if o.ss else []) + (["-t", str(o.t)] if o.t else [])
    au = ["-c:a", "copy"] if i["audio"] in ("aac", "mp3", "ac3") and not seek else ["-c:a", "aac", "-b:a", "256k"]
    part = out + ".part" + os.path.splitext(out)[1]
    run(["ffmpeg", "-v", "error", "-y", *seek, "-i", os.path.abspath(cl.p), "-filter_complex", fc, "-map", "[v]", "-map", "0:a:0?",
         "-fps_mode", "passthrough", "-c:v", "libx264", "-preset", o.preset, "-crf", str(o.crf), "-pix_fmt", "yuv420p", *au,
         "-movflags", "+faststart", os.path.abspath(part)], cwd=tmp)
    os.replace(part, out)


def parse_slice(t):
    n, _, rest = t.partition(":")
    v = dict(hue=0., sat=0., luma=0.)
    try:
        v.update({k.strip(): float(x) for k, x in (q.split("=") for q in rest.split(","))})
    except ValueError:
        raise argparse.ArgumentTypeError(f"{t}: tulis macam kuning:hue=-20,sat=-0.3,luma=0.05")
    if n not in HUES or len(v) != 3:
        raise argparse.ArgumentTypeError(f"{t}: warna mesti satu dari {', '.join(HUES)}; nilai hue, sat, luma")
    return n, v


def options(argv=None):
    """baca pilihan. Skrip lain (render_edit.py) guna options(["lut", klip, "--look", nama])"""
    load_learned()
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("cmd", choices=["check", "looks", "run", "lut", "learn"]); ap.add_argument("clips", nargs="+")
    ap.add_argument("--out", default="."); ap.add_argument("--look", default="natural", choices=list(LOOKS))
    ap.add_argument("--strength", type=float); ap.add_argument("--wb", type=float, default=.7)
    ap.add_argument("--input", default="auto", choices=["auto", "rec709", *GAMUT]); ap.add_argument("--input-lut")
    ap.add_argument("--match"); ap.add_argument("--skin", type=lambda s: [float(v) for v in s.split(",")])
    ap.add_argument("--name"); ap.add_argument("--for", dest="target"); ap.add_argument("--ref-at", type=float)
    ap.add_argument("--look-lut"); ap.add_argument("--slice", action="append", type=parse_slice, default=[])
    ap.add_argument("--pop", choices=list(HUES)); ap.add_argument("--grain-size", type=float, default=1.5)
    for n in ("temp", "tint", "exposure", "contrast", "sat", "highlights", "shadows", "vibrance"):
        ap.add_argument("--" + n, type=float, default=0.)
    for n in ("glow", "grain", "vignette", "at", "ss", "t"):
        ap.add_argument("--" + n, type=float)
    for n in ("shots", "no-correct", "keep-name", "replace"):
        ap.add_argument("--" + n, action="store_true")
    ap.add_argument("--crf", type=int, default=16); ap.add_argument("--preset", default="fast")
    o = ap.parse_args(argv)
    if o.strength is None:
        o.strength = .85 if o.cmd == "learn" or LOOKS[o.look].get("learned") else .4
    if not 0 <= o.strength <= 1:
        sys.exit("--strength mesti 0 hingga 1")
    if o.skin and len(o.skin) != 4:
        sys.exit("--skin perlu x,y,w,h")
    if o.look_lut:
        o.look = "lut-" + os.path.splitext(os.path.basename(o.look_lut))[0]
        LOOKS[o.look] = dict(cube=read_cube(o.look_lut), finish=(0, 0, 0))
    for n in ("contrast", "sat", "highlights", "shadows", "vibrance", "temp", "tint"):
        if abs(getattr(o, n)) > 1:
            sys.exit(f"--{n} mesti -1 hingga 1")
    if o.shots and o.cmd == "lut":
        sys.exit("lut: satu .cube untuk satu shot, jangan guna --shots")
    return o


def main():
    o = options()
    os.makedirs(o.out, exist_ok=True)
    if o.cmd == "learn":
        return cmd_learn(o)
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
