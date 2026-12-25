"""Grade "moody": background teal gelap (boleh kabur), orang terang & hangat. Mask orang = RobustVideoMatting.

usage: moody_grade.py src t0 dur out.mp4 [--mode near|wide] [--level normal|terang] [--speed 1] [--nf N] [--still]
  near = orang dekat kamera: background kabur + lebih gelap
  wide = shot ramai / pemandangan: warna sahaja (kalau kabur, muka orang belakang ikut hilang)
Output video tiada audio (kecuali dipanggil dari doc_reel.py). --still: PNG asal | hasil | mask.
Perlu: numpy numba opencv-python-headless onnxruntime ffmpeg. Model RVM (15 MB) dimuat turun sendiri ke ~/.cache/moody.
"""
import argparse, os, subprocess, urllib.request
import cv2, numpy as np
from numba import njit, prange

W, H, FPS = 1080, 1920, 30
URL = "https://github.com/PeterL1n/RobustVideoMatting/releases/download/v1.0.0/rvm_mobilenetv3_fp32.onnx"
CX = [0, .06, .15, .3, .5, .7, .85, 1]
LEVEL = {  # bg/fg = pendedahan [near], [wide]; med = sasaran median; cy = lengkung tona; vig = vignette
    "normal": dict(near=(.72, 1.06), wide=(.92, 1.0), med=.46, vig=.28, cy=[0, .022, .085, .235, .475, .69, .81, .88]),
    "terang": dict(near=(.88, 1.05), wide=(1.0, 1.04), med=.49, vig=.16, cy=[0, .026, .098, .262, .505, .715, .835, .915]),
}


def model():
    p = os.path.expanduser("~/.cache/moody/rvm_mobilenetv3_fp32.onnx")
    if not os.path.exists(p):
        os.makedirs(os.path.dirname(p), exist_ok=True)
        urllib.request.urlretrieve(URL, p + ".tmp"); os.replace(p + ".tmp", p)
    return p


class Matte:
    def __init__(self, threads=2):
        import onnxruntime as ort
        so = ort.SessionOptions(); so.intra_op_num_threads = threads
        self.s = ort.InferenceSession(model(), so, providers=["CPUExecutionProvider"])
        self.rec = None

    def __call__(self, x):
        s = cv2.resize(x, (W // 2, H // 2), interpolation=cv2.INTER_AREA).transpose(2, 0, 1)[None]
        n = 1
        if self.rec is None:
            self.rec, n = [np.zeros((1, 1, 1, 1), np.float32)] * 4, 5     # panaskan memori pada frame pertama
        for _ in range(n):
            o = self.s.run(None, dict(src=s, r1i=self.rec[0], r2i=self.rec[1], r3i=self.rec[2], r4i=self.rec[3],
                                      downsample_ratio=np.array([.6], np.float32)))
            self.rec = o[2:]
        m = cv2.resize(cv2.GaussianBlur(o[1][0, 0], (0, 0), .8), (W, H), interpolation=cv2.INTER_CUBIC)
        return np.ascontiguousarray(m.clip(0, 1))


@njit(fastmath=True, inline="always")
def ss(x, a, b):
    t = min(max((x - a) / (b - a), 0.), 1.)
    return t * t * (3 - 2 * t)


@njit(parallel=True, fastmath=True)
def colour(x, m, vig, tab, bg, fg, out, lum):
    h_, w_ = m.shape
    for i in prange(h_):
        for j in range(w_):
            r, g, b = x[i, j, 0], x[i, j, 1], x[i, j, 2]
            r, g, b = min(max(r, 0.), 1.), min(max(g, 0.), 1.), min(max(b, 0.), 1.)
            k = m[i, j]; q = 1 - k
            v = max(r, g, b); d = v - min(r, g, b); s = d / v if v > 1e-6 else 0.
            if d < 1e-6: h = 0.
            elif v == r: h = 60 * (((g - b) / d) % 6)
            elif v == g: h = 60 * ((b - r) / d + 2)
            else: h = 60 * ((r - g) / d + 4)
            jacket = ss(s, .64, .78) * ss(v, .58, .72)                                 # kain / papan kuning terang, bukan lumut
            gr = ss(h, 48, 75) * (1 - ss(h, 165, 200)) * ss(s, .05, .2) * q * (1 - jacket)   # daun
            ye = ss(h, 30, 46) * (1 - ss(h, 60, 80)) * ss(s, .1, .3) * q * (1 - jacket)      # lumut kuning
            ne = 1 - ss(s, .04, .18)
            mg = ss(h, 270, 300) * (1 - ss(s, .30, .48)) * q                                # tanah keunguan (WB phone)
            h2 = h + 48 * gr + 14 * ye
            s2 = min(max(s * (1 - .52 * gr - .42 * ye - .12 * k) * (1 - .65 * mg), 0.), 1.)
            v2 = v * (1 - .20 * gr - .14 * ye) * (bg + (fg - bg) * k) * vig[i, j]
            hh = (h2 % 360) / 60; f = hh - int(hh); c = int(hh)
            p, t, u = v2 * (1 - s2), v2 * (1 - s2 * (1 - f)), v2 * (1 - s2 * f)
            if c == 0: r, g, b = v2, t, p
            elif c == 1: r, g, b = u, v2, p
            elif c == 2: r, g, b = p, v2, t
            elif c == 3: r, g, b = p, u, v2
            elif c == 4: r, g, b = t, p, v2
            else: r, g, b = v2, p, u
            L = .2126 * r + .7152 * g + .0722 * b
            L2 = tab[int(min(max(L, 0.), 1.) * 4095)]; a = .6 * L2 / max(L, 1e-3)
            sh = (1 - ss(L2, .05, .5)) * q * ss(L2, 0., .05); nb = ne * q * ss(L2, .2, .6); wm = k * ss(L2, .2, .6)
            out[i, j, 0] = r * a + .4 * tab[int(min(max(r, 0.), 1.) * 4095)] - .016 * sh - .022 * nb + .016 * wm
            out[i, j, 1] = g * a + .4 * tab[int(min(max(g, 0.), 1.) * 4095)] + .004 * sh - .002 * nb + .002 * wm
            out[i, j, 2] = b * a + .4 * tab[int(min(max(b, 0.), 1.) * 4095)] + .010 * sh + .012 * nb - .012 * wm
            lum[i, j] = L2


@njit(parallel=True, fastmath=True)
def finish(x, lum, blur, m, noise, oy, ox, out):
    h_, w_ = m.shape
    for i in prange(h_):
        for j in range(w_):
            e = (lum[i, j] - blur[i, j]) * .45 * m[i, j] + noise[i + oy, j + ox]
            for c in range(3):
                out[i, j, c] = int(min(max(x[i, j, c] + e, 0.), 1.) * 255 + .5)


class Grader:
    def __init__(self, mode="near", level="terang", blur=3.5, threads=2):
        o = LEVEL[level]
        self.matte, self.blur, self.med = Matte(threads), blur if mode == "near" else 0, o["med"]
        self.bg, self.fg = o[mode]
        self.tab = np.interp(np.linspace(0, 1, 4096), CX, o["cy"]).astype(np.float32)
        r = np.hypot((np.arange(W) - W / 2) / (W / 2), ((np.arange(H) - H * .47) / (H / 2))[:, None])
        t = ((r - .6) / .9).clip(0, 1); self.vig = (1 - o["vig"] * t * t * (3 - 2 * t)).astype(np.float32)
        y = ((np.arange(H) / H - .72) / .26).clip(0, 1)[:, None]
        self.ground = (1 - y * y * (3 - 2 * y) * .8).astype(np.float32)      # tanah dekat kaki kekal tajam
        self.rng = np.random.default_rng(1); self.noise = self.rng.normal(0, .006, (H + 64, W + 64)).astype(np.float32)
        self.out, self.lum, self.u8 = np.empty((H, W, 3), np.float32), np.empty((H, W), np.float32), np.empty((H, W, 3), np.uint8)
        self.gain = None

    def __call__(self, u8):
        x = u8.astype(np.float32) / 255
        self.m = m = self.matte(x)
        if self.gain is None:       # satu pendedahan untuk seluruh klip: tiada kelip
            self.gain = float(np.clip(self.med / np.median(x[::4, ::4] @ np.float32([.2126, .7152, .0722])), .85, 1.35))
            self.gain = min(self.gain, max(.9, .97 / float(np.percentile(x[::4, ::4].max(2), 88))))   # jangan pecahkan muka/langit
        x *= self.gain
        if self.blur:               # kabur ternormal: warna orang tak meleleh ke background
            bm = 1 - m
            q = cv2.resize(np.dstack([x * bm[..., None], bm]), (W // 2, H // 2), interpolation=cv2.INTER_AREA)
            q = cv2.resize(cv2.GaussianBlur(q, (0, 0), self.blur / 2), (W, H))
            t = ((bm - .5) * 2).clip(0, 1); far = (t * t * (3 - 2 * t) * self.ground)[..., None]
            x += (q[..., :3] / np.maximum(q[..., 3:], .02) - x) * far
        colour(x, m, self.vig, self.tab, self.bg, self.fg, self.out, self.lum)
        oy, ox = self.rng.integers(0, 64, 2)
        finish(self.out, self.lum, cv2.GaussianBlur(self.lum, (0, 0), 1.6), m, self.noise, oy, ox, self.u8)
        return self.u8


def reader(src, t0, dur, speed=1.0):
    trc = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=color_transfer",
                          "-of", "csv=p=0", src], capture_output=True, text=True).stdout
    pre = ("scale=in_color_matrix=bt2020:out_color_matrix=bt709,format=yuv420p,setparams=color_primaries=bt709:"
           "color_trc=bt709:colorspace=bt709,") if "b67" in trc else ""
    return subprocess.Popen(["ffmpeg", "-v", "error", "-ss", f"{t0:.3f}", "-t", f"{dur:.3f}", "-i", src, "-vf",
                             f"{pre}setpts=PTS/{speed},fps={FPS},scale={W}:{H}:force_original_aspect_ratio=increase:flags=lanczos,crop={W}:{H}",
                             "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE, stdin=subprocess.DEVNULL)


def frames(p):
    while True:
        r = p.stdout.read(W * H * 3)
        if len(r) < W * H * 3:
            return
        yield np.frombuffer(r, np.uint8).reshape(H, W, 3)


def grade_clip(src, t0, dur, out, nf=None, speed=1.0, **kw):
    """nf = bilangan frame tepat; frame akhir diulang kalau footage pendek."""
    g, rd, n, last = Grader(**kw), reader(src, t0, dur, speed), 0, None
    w = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS),
                          "-i", "-", "-vf", "scale=out_color_matrix=bt709,format=yuv420p", "-c:v", "libx264", "-crf", "16",
                          "-preset", "veryfast", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", out],
                         stdin=subprocess.PIPE)
    for f in frames(rd):
        last = g(f).tobytes(); w.stdin.write(last); n += 1
        if nf and n >= nf:
            break
    rd.kill()
    if last is None:
        raise RuntimeError(f"tiada frame: {src} {t0}")
    for _ in range((nf or 0) - n):
        w.stdin.write(last)
    w.stdin.close()
    if w.wait():
        raise RuntimeError("ffmpeg gagal")


def grade_still(src, t, out, triple=False, **kw):
    rd = reader(src, t, .5); f = next(frames(rd)); rd.kill()
    g = Grader(**kw); o = g(f)
    cv2.imwrite(out, (np.hstack([f, o, np.dstack([(g.m * 255).astype(np.uint8)] * 3)]) if triple else o)[..., ::-1])


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("src"); ap.add_argument("t0", type=float); ap.add_argument("dur", type=float); ap.add_argument("out")
    ap.add_argument("--mode", default="near", choices=["near", "wide"]); ap.add_argument("--level", default="terang", choices=list(LEVEL))
    ap.add_argument("--blur", type=float, default=3.5); ap.add_argument("--speed", type=float, default=1.0)
    ap.add_argument("--nf", type=int); ap.add_argument("--still", action="store_true")
    ap.add_argument("--frame", action="store_true", help="satu PNG hasil sahaja")
    a = ap.parse_args(); kw = dict(mode=a.mode, level=a.level, blur=a.blur)
    if a.still or a.frame: grade_still(a.src, a.t0, a.out, triple=a.still, **kw)
    else: grade_clip(a.src, a.t0, a.dur, a.out, a.nf, a.speed, **kw)
