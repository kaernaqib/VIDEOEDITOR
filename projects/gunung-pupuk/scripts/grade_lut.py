"""Grade "hijau premium": bina 2 LUT 3D (.cube). sdr = klip bt709 biasa, hlg = klip HDR iPhone (HLG bt2020 -> bt709).
Hijau kekuningan ditolak ke hijau hutan yang dalam, kulit dan papan tanda kuning dilindungi, highlight hangat, bayang sejuk.
python grade_lut.py <folder keluar> [kekuatan 0-1]"""
import json, os, subprocess, sys, threading
import numpy as np

M1 = np.array([[.4122214708, .5363325363, .0514459929], [.2119034982, .6806995451, .1073969566], [.0883024619, .2817188376, .6299787005]])
M2 = np.array([[.2104542553, .7936177850, -.0040720468], [1.9779984951, -2.4285922050, .4505937099], [.0259040371, .7827717662, -.8086757660]])
B2020 = np.array([[1.6605, -.5876, -.0728], [-.1246, 1.1329, -.0083], [-.0182, -.1006, 1.1187]])
sm = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))


def hlg(v):
    a, b, c = .17883277, .28466892, .55991073
    s = np.where(v <= .5, v * v / 3, (np.exp((v - c) / a) + b) / 12)
    y = s @ np.array([.2627, .678, .0593])
    s = s * np.maximum(y, 1e-6)[:, None] ** .08            # OOTF lembut, 1.0 = 1000 nit
    x = s / .203 * .66                                     # putih rujukan 203 nit -> bawah putih SDR
    m = x.max(1, keepdims=True); k = .6                    # lutut lembut, ikut nisbah warna
    mm = np.where(m > k, k + (1 - k) * (1 - np.exp(-(m - k) / (1 - k))), m)
    return np.clip(x * mm / np.maximum(m, 1e-6), 0, 1) @ B2020.T


def grade(lin, s):
    lab = np.cbrt(np.clip(lin, 0, None) @ M1.T) @ M2.T
    L, a, b = lab.T; C = np.hypot(a, b); h = np.degrees(np.arctan2(b, a)) % 360
    g = sm(102, 118, h) * (1 - sm(150, 175, h)) * sm(.015, .05, C)      # daun: kuning-hijau hingga hijau
    sky = sm(215, 235, h) * (1 - sm(265, 285, h)) * sm(.02, .05, C)
    h = h + s * g * (9 * (1 - sm(124, 142, h)))                         # kuning-hijau -> hijau hutan
    C = C * (1 + s * (g * (.28 + .42 * np.clip(1 - C / .12, 0, 1)) + .10 * sky))
    kn = .155 - .03 * g * s; C = np.where(C > kn, kn + (C - kn) * .55, C)   # tiada hijau neon
    L = L * (1 - s * (g * (.055 + .125 * sm(.52, .82, L)) + .03 * sky))           # daun cerah diturunkan paling banyak
    L = L + s * .035 * np.sin(2 * np.pi * (L - .56) / .9) * sm(.0, .25, L) * (1 - sm(.93, 1, L)) # S-curve lembut
    r = np.radians(h); a, b = C * np.cos(r), C * np.sin(r)
    hi, lo = sm(.6, .95, L), (1 - sm(.12, .5, L)) * sm(0, .1, L)
    a += s * (.0025 * hi - .004 * lo); b += s * (.010 * hi - .005 * lo)  # highlight hangat, bayang sejuk
    return (np.stack([L, a, b], 1) @ np.linalg.inv(M2).T) ** 3 @ np.linalg.inv(M1).T


def lumut(lin, s):
    """Lapisan kedua untuk klip lumut dalam teduh: padankan dengan lumut kena matahari (P070 0-4 s).
    Hijau sejuk -> hijau kekuningan, lebih pekat dan cerah; tanah, kulit dan langit hampir tak berubah."""
    lab = np.cbrt(np.clip(lin, 0, None) @ M1.T) @ M2.T
    L, a, b = lab.T; C = np.hypot(a, b); h = np.degrees(np.arctan2(b, a)) % 360
    g = sm(88, 108, h) * (1 - sm(155, 180, h)) * sm(.012, .036, C)
    h = np.where(h > 114, h + s * g * (114 - h) * .62, h)
    C = C * (1 + s * g * (1.25 - .95 * sm(.06, .16, C)))                 # yang pucat dinaikkan paling banyak
    kn = .19; C = np.where(C > kn, kn + (C - kn) * .4, C)
    L = L + s * g * (.05 * sm(.35, .55, L) * (1 - sm(.68, .82, L)) - .07 * sm(.74, .92, L))  # tengah cerah, pucat diturunkan
    L = L + s * .04 * np.sin(2 * np.pi * (L - .5) / .9) * sm(.0, .2, L) * (1 - sm(.9, 1, L))  # kontras: bayang dalam, lumut timbul
    r = np.radians(h); a, b = C * np.cos(r), C * np.sin(r)
    b = b + s * .007 * sm(.25, .6, L) * (1 - sm(.88, .98, L))                                  # hangat sikit, macam cahaya pagi
    return (np.stack([L, a, b], 1) @ np.linalg.inv(M2).T) ** 3 @ np.linalg.inv(M1).T


def write(p, f, n=33):
    v = np.linspace(0, 1, n); B, G, R = np.meshgrid(v, v, v, indexing="ij")
    o = np.clip(f(np.stack([R.ravel(), G.ravel(), B.ravel()], 1)), 0, 1) ** (1 / 2.2)
    with open(p, "w") as fh:
        fh.write(f"LUT_3D_SIZE {n}\n" + "\n".join("%.5f %.5f %.5f" % tuple(x) for x in o) + "\n")


def build(out, s=1.0):
    os.makedirs(out, exist_ok=True)
    write(os.path.join(out, "sdr.cube"), lambda x: grade(x ** 2.2, s))
    write(os.path.join(out, "hlg.cube"), lambda x: grade(np.clip(hlg(x), 0, 1), s))


def moss_cube(d, s):
    p = os.path.join(d, f"lumut2_{round(s * 100):03d}.cube")
    if not os.path.exists(p):
        t = f"{p}.{threading.get_ident()}"; write(t, lambda x: lumut(x ** 2.2, s)); os.replace(t, p)
    return p


TO709 = "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p,setparams=range=tv:color_primaries=bt709:color_trc=bt709:colorspace=bt709"


def meta(path):
    q = json.loads(subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=color_transfer,color_space,color_range", "-of", "json", path],
                                  capture_output=True, text=True, check=True).stdout)["streams"][0]
    return {"trc": q.get("color_transfer"), "space": q.get("color_space"), "range": q.get("color_range")}


def rgb(lut_dir, m, size="", moss=0):
    """YUV klip -> RGB (matriks betul) -> LUT. size: cth "1080:1920:force_original_aspect_ratio=increase"."""
    h = m.get("trc") == "arib-std-b67"
    mt = "bt2020" if h else ("smpte170m" if m.get("space") in ("smpte170m", "bt470bg") else "bt709")
    return (f"scale={size + ':' if size else ''}in_color_matrix={mt}:in_range={'pc' if m.get('range') == 'pc' else 'tv'}:out_range=pc,format=gbrp10le,"
            f"lut3d={os.path.join(lut_dir, 'hlg' if h else 'sdr')}.cube:interp=tetrahedral" + (f",lut3d={moss_cube(lut_dir, moss)}:interp=tetrahedral" if moss else ""))


def vf(lut_dir, m, size="", moss=0):
    return rgb(lut_dir, m, size, moss) + "," + TO709


if __name__ == "__main__":
    build(sys.argv[1], float(sys.argv[2]) if len(sys.argv) > 2 else 1.0)
