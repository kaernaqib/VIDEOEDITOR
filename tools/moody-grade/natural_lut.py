"""Grade "natural": kekalkan warna footage; turunkan langit supaya kabus nampak, pekatkan hitam sikit, buang ungu pada tanah.
Satu LUT .cube setiap klip (tiada mask, tiada blur). usage: natural_lut.py src t0 dur out.cube"""
import os, subprocess, sys
import numpy as np

LW = np.array([.2126, .7152, .0722])
CX, CY = [0, .05, .15, .30, .50, .70, .85, 1], [0, .030, .118, .283, .510, .708, .822, .965]   # cerun di atas .85 lebih curam = tekstur kabus
HDR = "scale=in_color_matrix=bt2020:out_color_matrix=bt709,format=yuv420p,"


def ss(x, a, b):
    t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)


def look(x, gain=1.0, k=1.0):
    """k = kekuatan lengkung tona: 1 untuk HLG (flat), .55 untuk SDR yang phone dah bagi kontras"""
    cy = np.array(CX) + (np.array(CY) - np.array(CX)) * k
    x = np.clip(x * gain, 0, 1)
    L = x @ LW; L2 = np.interp(L, CX, cy)
    y = np.interp(x, CX, cy) * .5 + x * (L2 / np.maximum(L, 1e-4))[:, None] * .5
    mx, mn = x.max(1), x.min(1); d = mx - mn; s = d / np.maximum(mx, 1e-6)
    r, g, b = x.T; dd = np.maximum(d, 1e-6)
    h = 60 * np.where(mx == r, ((g - b) / dd) % 6, np.where(mx == g, (b - r) / dd + 2, (r - g) / dd + 4))
    y = L2[:, None] + (y - L2[:, None]) * 1.08
    # tanah keunguan: ke coklat neutral. Baju/beg ungu & merah jambu (tepu) tak disentuh
    mg = ss(h, 265, 295) * (1 - ss(h, 352, 360)) * (1 - ss(s, .32, .50)) * ss(s, .02, .08)
    Y = (y @ LW)[:, None]; soil = Y * np.array([1.05, .992, .93])
    y = y + (soil - y) * (.75 * mg)[:, None]
    # hijau: padat sikit, bukan neon
    gr = ss(h, 55, 80) * (1 - ss(h, 160, 190)) * ss(s, .1, .3)
    y = y * (1 - .05 * gr)[:, None]
    return np.clip(y, 0, 1)


def analyse(src, t0, dur, hdr):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{t0:.3f}", "-t", f"{max(dur, .3):.3f}", "-i", src, "-vf",
                          (HDR if hdr else "") + f"fps={5 / max(dur, .3):.4f},scale=96:170", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"],
                         capture_output=True).stdout
    f = np.frombuffer(raw, np.uint8).reshape(-1, 3) / 255.
    return float(np.clip((.43 / max(np.median(f @ LW), .05)) ** .5, .94, 1.12)) if len(f) else 1.0


def cube(src, t0, dur, out, n=33):
    trc = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=color_transfer",
                          "-of", "csv=p=0", src], capture_output=True, text=True).stdout
    g = analyse(src, t0, dur, "b67" in trc)
    v = np.linspace(0, 1, n); b, gg, r = np.meshgrid(v, v, v, indexing="ij")
    o = look(np.stack([r, gg, b], -1).reshape(-1, 3), g, 1.0 if "b67" in trc else .55)
    open(out, "w").write(f"LUT_3D_SIZE {n}\n" + "".join("%.5f %.5f %.5f\n" % tuple(p) for p in o))
    return out


def chain(lut):
    return f"lut3d={lut}:interp=tetrahedral,unsharp=5:5:0.35:5:5:0"


if __name__ == "__main__":
    cube(sys.argv[1], float(sys.argv[2]), float(sys.argv[3]), sys.argv[4])
