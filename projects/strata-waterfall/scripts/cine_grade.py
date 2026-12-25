#!/usr/bin/env python3
"""Grade sinematik per klip: (1) samakan pendedahan + white balance setiap klip, (2) look filem dalam OKLCh.

Hasil: satu fail .cube untuk setiap klip + rantai filter ffmpeg (bloom highlight, vignette sudut, grain halus).
"""
import hashlib, os, subprocess
import numpy as np

M1 = np.array([[.4122214708, .5363325363, .0514459929], [.2119034982, .6806995451, .1073969566], [.0883024619, .2817188376, .6299787005]])
M2 = np.array([[.2104542553, .7936177850, -.0040720468], [1.9779984951, -2.4285922050, .4505937099], [.0259040371, .7827717662, -.8086757660]])
LW = np.array([.2126, .7152, .0722])


# laras ikut klip: cool = kekuatan tint sejuk pada kelabu/bayang (makanan: 0), ev = darab pendedahan
PER = {"7453": {"cool": 0.0, "ev": 1.0}, "7451": {"cool": 0.8, "ev": 0.74}}


def lin(x): return np.where(x <= .04045, x / 12.92, ((np.maximum(x, 0) + .055) / 1.055) ** 2.4)
def gam(x): x = np.maximum(x, 0); return np.where(x <= .0031308, x * 12.92, 1.055 * x ** (1 / 2.4) - .055)
def to_lab(l): return np.cbrt(np.maximum(l @ M1.T, 0)) @ M2.T
def from_lab(o): return ((o @ np.linalg.inv(M2).T) ** 3) @ np.linalg.inv(M1).T


def bump(h, c, w):
    d = np.abs((h - c + 180) % 360 - 180)
    return np.where(d < w, .5 + .5 * np.cos(np.pi * d / w), 0)


def analyse(frames):
    """frames: (N,3) sRGB 0..1 dari beberapa saat dalam klip -> gain linear RGB."""
    Y = frames @ LW
    # white balance: hanya piksel neutral (kabus, jalan, langit) supaya hutan hijau tak ditarik ke magenta
    mx, mn = frames.max(1), frames.min(1)
    neu = ((mx - mn) < .14) & (Y > .25) & (Y < .93)
    wb = np.ones(3)
    if neu.mean() > .04:
        m = lin(frames[neu]).mean(0); wb = (m @ LW) / m
        cool = m[2] > m[0]                       # kabus/langit memang sejuk: kekalkan mood tu
        wb = np.clip(wb, .8, 1.25) ** (.25 if cool else .75)
    med = float(np.median(lin(Y)))
    ev = np.clip((.200 / max(med, .01)) ** .5, .84, 1.7)
    p99 = float(np.percentile(lin(Y), 97))
    if ev > 1: ev = min(ev, max(1.0, .95 / max(p99, .01)))      # jangan pecahkan langit
    return wb * ev


def look(rgb, gain=(1, 1, 1), s=1.0, cool=1.0):
    l = lin(rgb) * np.asarray(gain)
    l = np.where(l > .75, .75 + .25 * (1 - np.exp(-(l - .75) / .25)), l)       # bahu lembut
    o = to_lab(l); L, a, b = o.T
    C, h = np.hypot(a, b), np.degrees(np.arctan2(b, a)) % 360
    skin = bump(h, 52, 34)
    green, yel, blue, pink = bump(h, 134, 38), bump(h, 104, 20), bump(h, 245, 60), bump(h, 350, 45)
    # hue: daun ke hijau pekat (bukan neon), biru ke teal
    h2 = h + s * (12 * green - 5 * yel - 22 * blue * np.sign((h - 218 + 180) % 360 - 180))
    k = 1 + s * (.10 * skin - .34 * green - .16 * yel - .10 * blue - .14 * pink)
    C2 = C * k
    C2 = C2 / (1 + .9 * np.maximum(C2 - .13, 0) / .13)                         # warna tepu digulung macam filem
    # tona: hitam pekat, mid terkawal, highlight kekal terang
    L2 = L - s * C * (.42 * green + .20 * blue + .10 * yel)                    # daun & langit biru lebih padat
    x = np.clip(L2, 0, 1); p = .56
    S = np.where(x < p, p * (x / p) ** 1.42, 1 - (1 - p) * ((1 - x) / (1 - p)) ** 1.30)
    L3 = x + (S - x) * .80 * s
    L3 = .050 + L3 * .945
    # split tone: bayang teal, highlight hangat; kulit dilindungi
    sh = np.clip(1 - L3 / .62, 0, 1) ** 1.1
    pro = 1 - .65 * skin * np.clip(C / .06, 0, 1)
    r = np.radians(h2)
    neu = np.exp(-(C / .040) ** 2) * np.clip(L3 / .30, 0, 1) * np.clip((1.0 - L3) / .16, 0, 1)   # kabus, langit, jalan
    warm = bump(h, 62, 50) * np.clip(C / .05, 0, 1)                                             # kulit, kayu, tanah
    a2 = C2 * np.cos(r) + s * (cool * (sh * -.030 * pro - .012 * neu) + .006 * warm)
    b2 = C2 * np.sin(r) + s * (cool * (sh * -.024 * pro - .019 * neu) + (1 - cool) * .008 * neu + .012 * warm)
    return np.clip(gam(from_lab(np.stack([L3, a2, b2], 1))), 0, 1)


def cube(path, gain, n=33, cool=1.0):
    v = np.linspace(0, 1, n); b, g, r = np.meshgrid(v, v, v, indexing="ij")
    out = look(np.stack([r, g, b], -1).reshape(-1, 3), gain, cool=cool)
    with open(path + ".tmp", "w") as f:
        f.write(f"LUT_3D_SIZE {n}\n" + "".join("%.5f %.5f %.5f\n" % tuple(p) for p in out))
    os.replace(path + ".tmp", path)
    return path


def is_hdr(path):
    return "b67" in subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
                                    "stream=color_transfer", "-of", "csv=p=0", path], capture_output=True, text=True).stdout


PRE_HDR = ("scale=in_color_matrix=bt2020:out_color_matrix=bt709,format=yuv420p,"
           "setparams=color_primaries=bt709:color_trc=bt709:colorspace=bt709,")


def clip_lut(path, t0, dur, cache):
    """LUT untuk satu potongan klip (analisis 5 frame dalam julat yang dipakai)."""
    os.makedirs(cache, exist_ok=True)
    key = hashlib.md5((open(__file__).read() + f"{os.path.basename(path)}{t0:.2f}{dur:.2f}").encode()).hexdigest()[:14]
    out = os.path.join(cache, key + ".cube")
    if not os.path.exists(out):
        raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{t0:.3f}", "-t", f"{max(dur, .3):.3f}", "-i", path, "-vf",
                              (PRE_HDR if is_hdr(path) else "") + f"fps={5 / max(dur, .3):.4f},scale=96:170", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"],
                             capture_output=True).stdout
        fr = np.frombuffer(raw, np.uint8).reshape(-1, 3) / 255.
        o = next((v for k, v in PER.items() if k in os.path.basename(path)), {})
        cube(out, (analyse(fr) if len(fr) else np.ones(3)) * o.get("ev", 1), cool=o.get("cool", 1))
    return out


def chain(lut, w=1080, h=1920, grain=3):
    """lepas crop/scale ke w x h. Bloom: highlight dikaburkan dan di-screen semula (halation lembut)."""
    return (f"lut3d={lut}:interp=tetrahedral,format=gbrp,split[cg0][cg1];"
            f"[cg1]scale={w // 6 // 2 * 2}:{h // 6 // 2 * 2},curves=r='0/0 0.62/0 1/0.85':g='0/0 0.66/0 1/0.62':b='0/0 0.70/0 1/0.45',"
            f"gblur=sigma=11,scale={w}:{h}[cg2];[cg0][cg2]blend=all_mode=screen:all_opacity=0.30,format=yuv420p,"
            f"vignette=angle=PI/9,noise=alls={grain}:allf=t")
