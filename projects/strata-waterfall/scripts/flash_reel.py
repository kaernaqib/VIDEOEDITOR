#!/usr/bin/env python3
"""Strata Waterfall gaya flash-cut 30 saat (skill flash-cut-reel). usage: SAM_DIR=.. flash_reel.py SRC WORK OUT.mp4 [--still langkah ..]
Masa ikut langkah 1/16 @ 86 BPM (172 langkah). ONLY=3,4 = render semula shot itu sahaja."""
import os, subprocess, sys
os.environ["VERSI"] = "30"
from multiprocessing import get_context
SK = os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../../skills/flash-cut-reel")
_a = sys.argv; STILL = [float(x) for x in _a[5:]] if "--still" in _a else None
sys.argv = _a[:4]; sys.path.insert(0, SK + "/examples")
import irau as I, cv2, numpy as np
sys.argv = _a
from irau import W, H, FPS, ST, F, NF, STEPS, WHITE, RED2, WORK, OUT, glow, title, titled, flashes, solid, soft, smooth, bright, sam
_seg = I.seg_pts
def kecil(E, pts, cap=.05):
    """topeng SAM paling yakin yang tak lebih cap x bingkai (orang jauh; elak satu sungai menyala)."""
    C = [sam.mask(E, pts, pick=k) for k in range(3)]; ok = [(float(iou[k]), k) for k, (m, iou) in enumerate(C) if 400 < (m > 0).sum() < cap * W * H]
    if not ok: return np.zeros((H, W), np.float32)
    m = (C[max(ok)[1]][0] > 0).astype(np.uint8); n, lab, st, _ = cv2.connectedComponentsWithStats(m)
    return cv2.GaussianBlur((lab == 1 + st[1:, 4].argmax()).astype(np.float32), (0, 0), 1.6)
K = lambda *p, cap=.05: (lambda f: kecil(sam.embed(f), list(p), cap))
I.seg_pts = lambda f, m: m(f) if callable(m) else _seg(f, m)
seg = lambda f, m: I.seg_pts(f, m)

burst = lambda a, b, q: [(a + (b - a) * i / len(q), n, t, 1, "none") for i, (n, t) in enumerate(q)]
SHOTS = [(0, "9581", 3.3, .58, "in"), (20, "9581", .2, .8, "whip"), (26, "9582", .3, 1, "cut"), (27, "9443", 11.4, 1, "cut"), (28, "9583", 8.0, 1, "cut"), (30, "9582", 3.4, 1, "cut"),
         (32, "9583", 2.9, .3, "in"), (48, "P6493", 1.0, 0, "push"), (58, "9443", 12.9, 1, "in")]
SHOTS += burst(64, 72, [("9443", 2.0), ("9582", 5.4), ("9584", .8), ("9583", 12.2), ("P6492", 1), ("P6494", 1), ("9443", 5.0), ("9584", 3.4), ("9582", 2.0), ("9443", 17.0), ("9584", 7.4), ("9585", 3.0)])
SHOTS += [(72, "9586", 2.8, 1, "in"), (80, "P9588", 1.0, 1, "whip"), (98, "6645", 7.9, 1, "whip"), (104, "P6573", 1, 1, "cut"), (105, "P6574", 1, 1, "none"), (106, "P6568", 1, 1, "none"),
          (107, "P6569", 1, 1, "none"), (108, "7bb6", 13.0, 1, "whip"), (114, "P6583", 1, 1, "cut")]
SHOTS += burst(120, 126, [("P9587", 1), ("P9590", 1), ("P9598", 1), ("P9600", 1), ("P1803", 1), ("P1804", 1), ("P1806", 1), ("6522", 1.0), ("9585", 3.6)])
SHOTS += [(126, "7bb6", 7.05, .9, "in"), (140, "6644", 10.8, 1.2, "whip"), (143, "6578", .3, 1, "cut"), (146, "9601", 4.8, 1, "whip"), (149, "9601", 8.7, 1, "cut"), (152, "9601", 9.9, 1, "whip"),
          (155, "9693", 10.7, 1, "cut"), (158, "9586", 8.1, .45, "in")]
I.SHOTS = SHOTS; I.STEPS = STEPS
_load = I.load
def load(i):                            # simpan bingkai yang dah digred, supaya pindaan topeng/tajuk laju
    n, t, sp = SHOTS[i][1:4]; nf = (F(SHOTS[i + 1][0]) if i + 1 < len(SHOTS) else NF) - F(SHOTS[i][0]); p = f"{WORK}/c_{n}_{t}_{sp}_{nf}.npy"
    if not os.path.exists(p):
        if not 0 < sp < .7: np.save(p, _load(i))
        else:                           # slow-mo dari 30 fps: bingkai antara dijana ikut optical flow
            k = int(nf * sp) + 3; I.SHOTS = [(0 if i == 0 else 1, n, t, 1, "none")]; sf, sn = I.F, I.NF; I.F = lambda x: k if x == STEPS else 0; I.NF = k
            if i: I.SHOTS = [None] * i + I.SHOTS
            a = _load(i); I.SHOTS, I.F, I.NF = SHOTS, sf, sn; dis = cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM); out = np.lib.format.open_memmap(p + ".tmp", "w+", np.uint8, (nf, H, W, 3)); last = -1
            gx, gy = np.meshgrid(np.arange(W, dtype=np.float32), np.arange(H, dtype=np.float32))
            for j in range(nf):
                q = min(j * sp, k - 1.001); c = int(q); u = np.float32(q - c)
                if c != last:
                    small = [cv2.cvtColor(cv2.resize(a[c + d], (W // 2, H // 2)), cv2.COLOR_BGR2GRAY) for d in (0, 1)]
                    fl = cv2.resize(dis.calc(*small, None), (W, H)) * 2; last = c
                A = cv2.remap(a[c], gx - u * fl[..., 0], gy - u * fl[..., 1], cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
                B = cv2.remap(a[c + 1], gx + (1 - u) * fl[..., 0], gy + (1 - u) * fl[..., 1], cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
                out[j] = cv2.addWeighted(A, float(1 - u), B, float(u), 0)
            out.flush(); del out, a; os.replace(p + ".tmp", p)
    return np.load(p, mmap_mode="r")
gray = lambda f: cv2.cvtColor(f, cv2.COLOR_BGR2GRAY)
X = np.arange(W)[None].astype(np.float32); Y = np.arange(H)[:, None].astype(np.float32)
box = lambda x0, x1, y0, y1: ((X >= x0) & (X < x1) & (Y >= y0) & (Y < y1)).astype(np.float32)
NAMA = lambda y, pos, w=900, x0=90: title((("AIR TERJUN", y), ("STRATA", y + 260)), w, x0, "sehari di", pos)


def opener(fr):
    L, sc = NAMA(400, (100, 235)); front = lambda i, f: bright(f, *TH["open"])
    items = [(8, [(100, 900), (250, 1000), (120, 1150)]), (9, [(950, 900), (820, 1080), (1000, 1100)]), (10, people)]
    return titled(fr, L, sc, 2, front, items, [(12 + j, 10 + j) for j in range(6)], WHITE)


def people(f):
    g = gray(f); m = np.zeros((H, W), np.float32); E = sam.embed(f)
    for p in PEOPLE: m = np.maximum(m, kecil(E, p, .02))
    return m


PEOPLE = [[(345, 1240), (345, 1290)], [(530, 1250), (530, 1310)], [(645, 1230), (640, 1290)], [(787, 1220), (787, 1290)]]
TH = dict(open=(62, 84), sungai=(66, 88), tutup=(80, 120))


def sungai(fr):
    L, sc = title((("SUNGAI", 370), ("SEKIAH", 640)), 780, 230, "singgah", (240, 200))
    y = smooth(Y, 420, 470)
    return titled(fr, L, sc, 2, lambda i, f: bright(f, *TH["sungai"]) * y, [(6, SWIM[0]), (7, SWIM[1]), (8, SWIM[2])], [(9 + j, 6 + j) for j in range(6)], WHITE)


SWIM = [K((155, 1560), (155, 1595)), K((335, 1600), (330, 1620)), K((775, 1590), (770, 1470), (765, 1690))]


def beku(fr, nxt):
    f = fr[0]; g = f.astype(np.float32); E = sam.embed(f)
    M = [solid(sam.mask(E, [(400, 350), (150, 340), (900, 350)])[0]), kecil(E, [(680, 110), (675, 180)], .03), solid(sam.mask(E, [(560, 900), (560, 1300), (560, 680)])[0])]
    man = solid(sam.mask(sam.embed(nxt), [(600, 900), (590, 1300), (640, 740)])[0])
    for i in range(len(fr)):
        step = i / FPS / ST; im = g * .92
        for j, m in enumerate(M):
            if 2 + j * 1.5 <= step < 3.1 + j * 1.5: im = glow(im, m, WHITE)
        z = 1 + .035 * i / len(fr); im = cv2.warpAffine(im, cv2.getRotationMatrix2D((W / 2, H / 2), 0, z), (W, H))
        if step >= 8: im = glow(im, man, WHITE, .4)
        yield im


def every2(fr, pts):
    M = {}
    def m(i, f):
        k = i - i % 2
        if k not in M: M[k] = _seg(fr[k], pts)
        return M[k]
    return m


def sampai(fr):
    L, sc = title((("10:34", 960),), 940, 70, "sampai pukul", (110, 640))
    return titled(fr, L, sc, 2, every2(fr, ORANG), [(6, ORANG)], [(8 + j, j) for j in range(5)], WHITE)


ORANG = [(530, 1130), (540, 1400), (520, 910)]


def carbo(fr):
    L, sc = title((("CARBO", 940), ("LOADING", 1230)), 890, 75, "masa untuk", (90, 640)); M = {}
    def food(i, f):
        """bungkus nasi: tepi atas bungkus dicari ikut warna (coklat/oren), semua di bawahnya kira depan tajuk."""
        h = cv2.cvtColor(cv2.GaussianBlur(f, (0, 0), 4), cv2.COLOR_BGR2HSV); m = cv2.inRange(h, (6, 95, 70), (24, 255, 255)); m[:1000] = 0
        m = cv2.morphologyEx(m, cv2.MORPH_OPEN, np.ones((41, 41), np.uint8)); n, lab, st, _ = cv2.connectedComponentsWithStats(m)
        big = [j for j in range(1, n) if st[j, 2] > 500]
        if not big or i / FPS * .9 + 7.05 < 7.3: return np.zeros((H, W), np.float32)
        k = lab == max(big, key=lambda j: st[j, 4]); top = np.where(k.any(0), k.argmax(0), H).astype(np.float32)
        ok = top < H; top = np.interp(np.arange(W), np.where(ok)[0], top[ok]); top = cv2.GaussianBlur(top[None].astype(np.float32), (0, 0), 9)
        return smooth(Y - top, -8, 4)
    return titled(fr, L, sc, 1, food, [], [(8 + j, q) for j, q in enumerate(range(5))], WHITE)


def tutup(fr):
    L, sc = NAMA(330, (390, 165), 840, 175)
    return titled(fr, L, sc, 1, lambda i, f: bright(f, *TH["tutup"]), [], [(5 + j, 10 + j) for j in range(6)], WHITE)


FX = {0: opener, 32: sungai, 80: sampai, 126: carbo, 158: tutup,
      20: lambda fr: flashes(fr, [(3, [(560, 1300), (560, 950), (560, 1600)])]),
      98: lambda fr: flashes(fr, [(1, K((190, 1230), (200, 1270))), (2, K((340, 1060), (355, 1190))), (3, K((710, 1010), (710, 1180)))]),
      108: lambda fr: flashes(fr, [(2, [(500, 700), (480, 1200), (330, 1300), (720, 1300)])]),
      114: lambda fr: flashes(fr, [(3, [(430, 1100), (420, 1500), (200, 1700)])])}


def shot(i):
    cv2.setNumThreads(2); sh = SHOTS[i]; a, b = F(sh[0]), F(SHOTS[i + 1][0]) if i + 1 < len(SHOTS) else NF
    fr = load(i); assert len(fr) == b - a, (sh, len(fr), b - a)
    o = beku(fr, load(i + 1)[0]) if sh[0] == 48 else FX[sh[0]](fr) if sh[0] in FX else fr
    p = f"{WORK}/seg{i:02d}.mkv"
    if not STILL: e = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-c:v", "libx264rgb", "-preset", "ultrafast", "-qp", "4", p], stdin=subprocess.PIPE)
    for j, im in enumerate(o):
        im = np.clip(I.move(im, j, sh[4]), 0, 255).astype(np.uint8)
        if a + j >= NF - 5: im = (im * ((NF - a - j - 1) / 5)).astype(np.uint8)
        if not STILL: e.stdin.write(im.tobytes())
        else:
            for t in STILL:
                if F(t) == a + j: cv2.imwrite(f"{WORK}/st_{t:06.2f}.png", cv2.resize(im, (432, 768), interpolation=cv2.INTER_AREA))
    if not STILL: e.stdin.close(); assert e.wait() == 0
    return p


def audio():
    import wave
    pop = [8, 9, 10, 12, 13, 14, 15, 16, 17, 23, 38, 39, 40, 41, 42, 43, 44, 45, 46, 50, 51.5, 53, 86, 88, 89, 90, 91, 92, 99, 100, 101, 110, 117, 134, 135, 136, 137, 138, 163, 164, 165, 166, 167, 168]
    note = [(j * 2) % 7 for j in range(len(pop))]
    ev = dict(impact=[2, 34, 58, 72, 82, 127, 159], pop=pop, note=note, cut=[20, 26, 27, 28, 30, 32, 98, 104, 105, 106, 107, 108, 114, 140, 143, 146, 149, 152, 155, 158],
              drop=[[32, 48], [72, 98], [126, 140]], roll=[[64, 72, 12], [120, 126, 9]], sil=[56, 126])
    x = I.score.make(ev, STEPS, I.BPM); x = x / abs(x).max() * .9; n = int(NF / FPS * 48000); x = np.pad(x, ((0, max(0, n - len(x))), (0, 0)))[:n]
    x[-9600:] *= np.linspace(1, 0, 9600)[:, None]
    w = wave.open(WORK + "/m.wav", "wb"); w.setparams((2, 2, 48000, 0, "NONE", "")); w.writeframes((x * 32767).astype(np.int16).tobytes()); w.close()


def main():
    end = lambda i: F(SHOTS[i + 1][0]) if i + 1 < len(SHOTS) else NF
    todo = [i for i, s in enumerate(SHOTS) if not STILL or any(F(s[0]) <= F(t) < end(i) for t in STILL)]; only = os.environ.get("ONLY")
    if not STILL: audio()
    with get_context("spawn").Pool(int(os.environ.get("N", 3))) as pool: pool.map(shot, [i for i in todo if not only or str(i) in only.split(",")], 1)
    if STILL: return
    open(WORK + "/seg.txt", "w").write("".join(f"file '{os.path.abspath(f'{WORK}/seg{i:02d}.mkv')}'\n" for i in todo))
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", WORK + "/seg.txt", "-i", WORK + "/m.wav", "-af", "loudnorm=I=-14:TP=-1.5:LRA=11,aresample=48000",
                    "-vf", "scale=out_color_matrix=bt709,format=yuv420p", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-c:v", "libx264", "-preset", "medium", "-crf", "17",
                    "-maxrate", "18M", "-bufsize", "30M", "-c:a", "aac", "-b:a", "256k", "-movflags", "+faststart", OUT], check=True); print("siap", NF, OUT)


if __name__ == "__main__": main()
