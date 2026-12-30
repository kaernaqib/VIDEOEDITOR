#!/usr/bin/env python3
"""Gunung Irau versi flash-cut (rujukan: 'A day in LOS ANGELES'). usage: irau.py <src> <work> <out.mp4> [--still t1 t2 ..]
Masa ikut langkah 1/16 @ 86 BPM. SAM_DIR = folder model slimsam onnx; FONTS = pilihan, asal skills/flash-cut-reel/fonts."""
import glob, json, os, subprocess, sys
from multiprocessing import get_context
import cv2, numpy as np
from PIL import Image, ImageDraw, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__)); SKILLS = os.path.join(HERE, "../..")
sys.path[:0] = [os.path.join(HERE, "../scripts"), os.path.join(SKILLS, "documentary-reel/scripts")]
import cine_grade as cg, sam, score
SRC, WORK, OUT = sys.argv[1:4]; os.makedirs(WORK, exist_ok=True)
STILL = [float(x) for x in sys.argv[5:]] if "--still" in sys.argv else None
W, H, FPS, BPM = 1080, 1920, 30, 86.0
LONG = os.environ.get("VERSI") == "30"  # VERSI=30: versi 30 saat (172 langkah), asal 14 saat
ST = 60 / BPM / 4; STEPS = 172 if LONG else 80; NF = round(STEPS * ST * FPS); F = lambda s: round(s * ST * FPS)
COL = json.load(open(os.path.join(SKILLS, "brand-style/brand/flash-cut/style.json"), encoding="utf-8"))["colors"]
bgr = lambda h: np.array([int(h[i:i + 2], 16) for i in (5, 3, 1)], np.float32)
WHITE, RED, RED2 = bgr(COL["flash"]), bgr(COL["title"]), bgr(COL["title_flash"])
FD = os.environ.get("FONTS", os.path.join(HERE, "../fonts"))

# (langkah mula, klip, saat mula, kelajuan, gerak)
SHOTS = [(0, "7369", 0.0, .80, "in"), (20, "7363", .72, .8, "whip"), (26, "7352", 3.0, 1, "cut"), (27, "7717", .3, 1, "cut"), (28, "7354", 8.0, 1.5, "cut"),
         (30, "7356", 1.2, 1, "cut"), (32, "7341", .4, 1, "in"), (38, "7355", 6.5, 1, "whip"), (41, "7607", 16.2, 1.3, "cut"), (44, "7491", 5.2, 1.2, "whip"),
         (48, "7362", 6.2, 0, "push"), (58, "7697", .2, 1, "in")]
Q = [("7609", 2.0), ("7442", 2.0), ("7607", 19.0), ("7443", 1.0), ("7691", 2.4), ("7494", 5.0), ("7452", 14.0), ("7691", 11.4), ("7450", 4.2), ("7414", .8), ("7408", .5), ("7453", 6.0)]
SHOTS += [(64 + 8 * i / len(Q), n, t, 1, "none") for i, (n, t) in enumerate(Q)] + [(72, "7450", 5.75, .5, "in")]
if LONG:
    burst = lambda a, b, q: [(a + (b - a) * i / len(q), n, t, 1, "none") for i, (n, t) in enumerate(q)]
    SHOTS = SHOTS[:12] + burst(64, 72, [("7609", 2.0), ("7442", 2.0), ("7607", 19.0), ("7443", 1.0), ("7691", 2.4), ("7494", 5.0), ("7570", 1.0), ("7441", 1.0), ("7501", .4), ("7377", 17.0), ("7440", 4.2), ("7724", 5.6)])
    SHOTS += [(72, "7724", 3.0, 1, "in"), (80, "7494", .7, 1, "whip"), (84, "7452", 12.0, 1.3, "cut"), (88, "7609", 2.7, 1.3, "whip"), (92, "7442", 3.0, 1.2, "cut"), (95, "7691", 11.3, 1, "cut"),
              (98, "7552", .15, .9, "in"), (114, "7414", .2, 1, "whip")]
    SHOTS += burst(120, 126, [("7725", 1.6), ("7379", 6.7), ("7724", 8.0), ("7443", 2.0), ("7501", 1.5), ("7440", 7.4), ("7570", 2.0), ("7441", 3.0), ("7609", 4.4)])
    SHOTS += [(126, "7450", 3.75, .42, "in"), (140, "7450", 5.65, .6, "whip"), (146, "7450", 9.3, 1, "cut"), (149, "7450", 1.0, 1, "cut"), (152, "7453", 7.0, 1, "whip"), (155, "7408", .3, 1, "cut"), (158, "7498", .05, 1, "in")]


def load(i):
    s0, n, t, sp, _ = SHOTS[i]; s1 = SHOTS[i + 1][0] if i + 1 < len(SHOTS) else STEPS
    nf = F(s1) - F(s0); p = glob.glob(f"{SRC}/*{n}*")[0]; d = max(nf / FPS * sp, .3); need = 1 if sp == 0 else nf
    lut = cg.clip_lut(p, max(0, t - .1), d + .2, WORK + "/lut")
    vf = (cg.PRE_HDR if cg.is_hdr(p) else "") + f"scale={W}:{H}:force_original_aspect_ratio=increase:flags=lanczos,crop={W}:{H}:{'0' if i == 0 else '(iw-ow)/2'}:(ih-oh)/2" + (f",setpts=PTS/{sp}" if sp else "") + f",fps={FPS}," + cg.chain(lut, W, H, 2) + ",tpad=stop_mode=clone:stop_duration=4"
    raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{t}", "-i", p, "-an", "-filter_complex", vf, "-frames:v", str(need), "-f", "rawvideo", "-pix_fmt", "bgr24", "-"], capture_output=True, check=True).stdout
    a = np.frombuffer(raw, np.uint8).reshape(-1, H, W, 3)
    return a if sp else np.repeat(a, nf, 0)


def smooth(x, a, b): x = np.clip((x - a) / (b - a), 0, 1); return x * x * (3 - 2 * x)
def solid(m):
    m = cv2.morphologyEx((m > 0).astype(np.uint8), cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (31, 31)))
    m = cv2.morphologyEx(m, cv2.MORPH_OPEN, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (17, 17)))
    c = max(cv2.findContours(m, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)[0], key=cv2.contourArea)
    return cv2.GaussianBlur(cv2.drawContours(np.zeros((H, W), np.float32), [c], -1, 1.0, -1), (0, 0), 3)


def soft(m): return cv2.GaussianBlur((m > 0).astype(np.float32), (0, 0), 1.6)
def fill(im, a, col): a = a[..., None]; return im * (1 - a) + col * a


def glow(im, a, col, g=.30):
    s = cv2.resize(a, (W // 8, H // 8)); s = cv2.resize(cv2.GaussianBlur(s, (0, 0), 7), (W, H))[..., None]
    return fill(255 - (255 - im) * (1 - s * g * col / 255), a, col)


def title(rows=(("GUNUNG", 560), ("IRAU", 830)), w=800, x0=46, text="sehari di", pos=(62, 388)):
    """layer huruf: list (alpha penuh kanvas) + skrip tulisan tangan. Baris kedua dirapatkan ke bawah baris pertama."""
    L = []; FP = FD + "/ArchivoBlack-Regular.ttf"; prev = None
    for word, y in rows:
        f = ImageFont.truetype(FP, 400); tr = -8; k = w / (sum(f.getlength(c) + tr for c in word)); f = ImageFont.truetype(FP, int(400 * k)); x = x0; row = []
        for c in word:
            im = Image.new("L", (W, H)); ImageDraw.Draw(im).text((x, y), c, font=f, fill=255, anchor="ls")
            row.append(np.asarray(im, np.float32) / 255); x += f.getlength(c) + tr * k
        ys = np.where(sum(row).max(1) > .5)[0]
        if prev is not None: d = prev + 34 - ys[0]; row = [np.roll(a, d, 0) for a in row]; ys = ys + d
        prev = ys[-1]; L += row
    s = Image.new("L", (W, H)); ImageDraw.Draw(s).text(pos, text, font=ImageFont.truetype(FD + "/ReenieBeanie.ttf", 205), fill=255, anchor="ls")
    s = s.rotate(4, center=(300, pos[1] - 8), resample=Image.BICUBIC)
    return L, np.asarray(s, np.float32) / 255


def seg_pts(f, pts): return solid(sam.mask(sam.embed(f), pts)[0])


def flashes(fr, items):
    """items: (langkah relatif, titik atau fungsi topeng)."""
    for i, f in enumerate(fr):
        im = f.astype(np.float32)
        for st, m in items:
            if st <= i / FPS / ST < st + .8: im = glow(im, m(f) if callable(m) else seg_pts(f, m), WHITE)
        yield im


def yellow(f):
    h = cv2.cvtColor(f, cv2.COLOR_BGR2HSV); m = cv2.inRange(h, (14, 120, 110), (34, 255, 255)); m[:300] = 0
    m = cv2.morphologyEx(m, cv2.MORPH_OPEN, np.ones((15, 15), np.uint8)); c = np.concatenate([c for c in cv2.findContours(m, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)[0] if cv2.contourArea(c) > 25000])
    return cv2.GaussianBlur(cv2.fillConvexPoly(np.zeros((H, W), np.float32), cv2.convexHull(c), 1.0), (0, 0), 2)


def titled(fr, letters, script, tin, front, items, lit, lcol, scol=WHITE):
    """Tajuk di langit yang ikut gerak kamera. front(i, f) = topeng benda di depan tajuk; lit = [(langkah, indeks huruf)]."""
    full = np.clip(sum(letters), 0, 1); i0 = round(tin * ST * FPS); A = np.array([[1, 0, 0], [0, 1, 0]], np.float64); g0 = p0 = None
    for i, f in enumerate(fr):
        im = f.astype(np.float32); step = i / FPS / ST; t = (i - i0) / FPS; g = cv2.cvtColor(f, cv2.COLOR_BGR2GRAY)
        if g0 is None: g0 = g; p0 = cv2.goodFeaturesToTrack(g0, 400, .01, 20)
        elif i > i0:
            p1, ok, _ = cv2.calcOpticalFlowPyrLK(g0, g, p0, None, winSize=(41, 41), maxLevel=4); ok = ok[:, 0] == 1
            B = cv2.estimateAffinePartial2D(p0[ok], p1[ok])[0] if ok.sum() > 8 else None
            if B is not None and .8 < np.hypot(B[0, 0], B[1, 0]) < 1.25: A = B
        if i == i0: g0 = g; p0 = cv2.goodFeaturesToTrack(g0, 400, .01, 20)
        if t >= 0:
            fg = front(i, f); e = 1 - (1 - min(t / .28, 1)) ** 3
            M = np.vstack([A, [0, 0, 1]]) @ np.array([[1, 0, 0], [0, 1, (1 - e) * 150], [0, 0, 1]], np.float64); a = cv2.warpAffine(full, M[:2], (W, H))
            if e < .97: a = cv2.blur(a, (1, max(1, int((1 - e) * 90))))
            im = fill(im, a * (1 - fg) * min(t / .1, 1) * .96, RED)
            for st, q in lit:
                if st <= step < st + .85: im = glow(im, cv2.warpAffine(letters[q], A, (W, H)) * (1 - fg), lcol)
            s = cv2.warpAffine(script, A, (W, H)) * smooth((t - .12) / .5 - np.arange(W)[None] / W * 1.7 + .15, 0, .12).astype(np.float32); im = fill(im, s * (1 - fg), scol)
        for st, m in items:
            if st <= step < st + .8: im = glow(im, m(f) if callable(m) else seg_pts(f, m), WHITE)
        yield im


G = lambda *a: [(x * 2.516, y * 2.516) for x, y in a]
bright = lambda f, lo, hi: 1 - smooth(cv2.GaussianBlur(cv2.cvtColor(f, cv2.COLOR_BGR2GRAY), (0, 0), .8).astype(np.float32), lo, hi)


def mini(fr):
    L, sc = title((("MINI IRAU", 345),), 950, 62, "baru sampai", (66, 205)); y = smooth(np.arange(H)[:, None].astype(np.float32), 270, 300)
    sky = np.percentile(cv2.cvtColor(fr[0], cv2.COLOR_BGR2GRAY)[:200, 300:900], 50)
    return titled(fr, L, sc, 2, lambda i, f: bright(f, sky * .72, sky * .88) * y, [(6, G((225, 520), (170, 470), (300, 550))), (7, G((110, 640), (60, 690))), (8, G((75, 390), (60, 440), (40, 510)))],
                  [(9 + j, q) for j, q in enumerate((0, 1, 5, 6, 7, 8))], RED2, np.array([40, 34, 30], np.float32))


def summit(fr):
    L, sc = title((("2110", 400),), 800, 130, "puncak", (140, 150)); M = {}
    def man(i, f):
        k = i - i % 2
        if k not in M: M[k] = seg_pts(fr[k], MAN)
        return M[k]
    return titled(fr, L, sc, 2, man, [(6, MAN)], [(8 + j, j) for j in range(4)], WHITE)


MAN = [(540, 500), (640, 1100), (600, 1500)]


def closing(fr):
    L, sc = title((("GUNUNG", 420), ("IRAU", 700)), 700, 60, "sehari di", (72, 215)); y = (np.arange(H)[:, None] > 560).astype(np.float32)
    sky = np.percentile(cv2.cvtColor(fr[0], cv2.COLOR_BGR2GRAY)[:500], 50)
    people = [G((92, 500), (85, 580)), G((157, 510), (157, 590)), G((237, 480), (237, 560)), G((337, 530), (335, 590)), G((382, 490), (382, 560))]
    return titled(fr, L, sc, 7, lambda i, f: bright(f, sky * .5, sky * .72) * y, [(1.5 + j, p) for j, p in enumerate(people)], [], WHITE)


LONG_FX = {80: lambda fr: flashes(fr, [(2, yellow)]), 95: lambda fr: flashes(fr, [(1, G((208, 290), (120, 270), (310, 280)))]), 98: mini, 126: summit, 158: closing,
           114: lambda fr: flashes(fr, [(2, G((171, 425), (160, 520), (190, 640))), (3, G((331, 320), (330, 400), (325, 470))), (4, G((41, 370), (45, 450)))])}


def man_masks(fr, pts, idx):
    return {i: soft(sam.mask(sam.embed(fr[i]), pts)[0]) for i in idx}


k = 1080 / 430
P = lambda *a: [(x * k, y * k) for x, y in a]


def opener(fr):
    letters, script = title(); full = np.clip(sum(letters), 0, 1); n = len(fr)
    M = man_masks(fr, [(x + 180, y) for x, y in P((205, 520), (222, 390), (200, 630))], range(0, n, 3))
    g0 = cv2.cvtColor(fr[0], cv2.COLOR_BGR2GRAY); p0 = cv2.goodFeaturesToTrack(g0, 300, .01, 20)
    rail_y = np.zeros((H, W), np.float32); rail_y[1140:1690] = 1
    for i, f in enumerate(fr):
        im = f.astype(np.float32); g = cv2.cvtColor(f, cv2.COLOR_BGR2GRAY)
        p1, st, _ = cv2.calcOpticalFlowPyrLK(g0, g, p0, None, winSize=(31, 31)); ok = st[:, 0] == 1
        A = cv2.estimateAffinePartial2D(p0[ok], p1[ok])[0]
        man = M[i - i % 3]
        sky = np.median(g[300:900, 40:400]); dark = 1 - smooth(cv2.GaussianBlur(g, (0, 0), .8).astype(np.float32), sky * .70, sky * .90)
        fg = np.maximum(dark, man)
        step = i / FPS / ST; t = (step - 2) * ST
        if t >= 0:
            e = 1 - (1 - min(t / .28, 1)) ** 3; op = min(t / .10, 1)
            Z = np.vstack([A, [0, 0, 1]]) @ np.array([[1, 0, 0], [0, 1, (1 - e) * 150], [0, 0, 1]], np.float64)
            def wp(a):
                a = cv2.warpAffine(a, Z[:2], (W, H))
                return cv2.blur(a, (1, max(1, int((1 - e) * 90)))) if e < .97 else a
            a = wp(full) * (1 - fg) * op; im = fill(im, a * .96, RED)
            s = cv2.warpAffine(script, A, (W, H)); x = np.arange(W)[None] / W                      # tulisan tangan "ditulis" kiri ke kanan
            s = s * smooth((t - .12) / .5 - x * 1.7 + .15, 0, .12).astype(np.float32); im = fill(im, s * (1 - fg), WHITE)
        lit = lambda a, b=.8: a <= step < a + b
        if lit(8): im = glow(im, dark * (np.arange(H)[:, None] < 1130) * (1 - man) * (np.arange(W)[None] > 520), WHITE)
        b, gg, r = cv2.split(cv2.GaussianBlur(f, (0, 0), 1.2).astype(np.float32))
        if lit(9): im = glow(im, smooth(r - b, 4, 18) * rail_y * (1 - man), WHITE)
        if lit(10): im = glow(im, man, WHITE)
        for j, q in enumerate((0, 2, 4, 6, 7, 8, 9)):
            if lit(12 + j): im = glow(im, cv2.warpAffine(letters[q], A, (W, H)) * (1 - fg), WHITE)
        yield im


def truck(fr):
    for i, f in enumerate(fr):
        im = f.astype(np.float32)
        for st, pts in ((34, P((60, 430), (50, 360), (80, 600))), (35, P((180, 590), (200, 690))), (36, P((370, 460), (350, 370)))):
            if st - 32 <= i / FPS / ST < st - 32 + .8: im = glow(im, solid(sam.mask(sam.embed(f), pts)[0]), WHITE)
        yield im


def letters_shot(fr, nxt):
    f = fr[0]; hsv = cv2.cvtColor(f, cv2.COLOR_BGR2HSV); g = f.astype(np.float32)
    # huruf MOSSY: cerah + tepu rendah, jalur y tetap, dipisah ikut komponen bersambung
    m = ((hsv[..., 2] > LET[0]) & (hsv[..., 1] < LET[1])).astype(np.uint8); m[np.arange(H)[:, None] < 838 + .062 * np.arange(W)[None]] = 0; m[1090:] = 0; m[:, 860:] = 0
    m = cv2.morphologyEx(m, cv2.MORPH_OPEN, np.ones((5, 5), np.uint8)); n, lab, stt, cen = cv2.connectedComponentsWithStats(m)
    big = sorted([j for j in range(1, n) if stt[j, 3] > 120 and stt[j, 4] > 5000], key=lambda j: cen[j][0]); print("huruf", [tuple(stt[j]) for j in big])
    L = [cv2.GaussianBlur((lab == j).astype(np.float32), (0, 0), 1.2) for j in big]
    man = soft(sam.mask(sam.embed(nxt), P((190, 500), (200, 440), (190, 600)))[0])
    for i in range(len(fr)):
        step = i / FPS / ST; im = g * .88
        for j, a in enumerate(L):
            if 2 + j <= step < 2.85 + j: im = glow(im, a, RED2, .5)
        z = 1 + .035 * i / len(fr); im = cv2.warpAffine(im, cv2.getRotationMatrix2D((W / 2, H * .5), 0, z), (W, H), flags=cv2.INTER_LINEAR)
        if step >= 8: im = glow(im, man, WHITE, .4)
        yield im


LET = (150, 45)


def move(im, i, kind):
    if kind in ("in", "cut"): z = 1 + (.07 if kind == "cut" else .05) * (1 - min(i / 7, 1)) ** 3
    elif kind == "whip":
        z = 1.10 - .10 * (1 - (1 - min(i / 6, 1)) ** 3)
        if i < 4: im = cv2.blur(im, (1 + int(150 * (1 - i / 4) ** 2), 1))
    else: return im
    return cv2.warpAffine(im, cv2.getRotationMatrix2D((W / 2, H / 2), 0, z), (W, H), flags=cv2.INTER_LINEAR) if z > 1.0005 else im


def shot(i):
    cv2.setNumThreads(2); sh = SHOTS[i]; a, b = F(sh[0]), F(SHOTS[i + 1][0]) if i + 1 < len(SHOTS) else NF
    fr = load(i); assert len(fr) == b - a, (sh, len(fr), b - a)
    o = opener(fr) if i == 0 else truck(fr) if sh[1] == "7341" else letters_shot(fr, load(i + 1)[0]) if sh[1] == "7362" else LONG_FX[sh[0]](fr) if LONG and sh[0] in LONG_FX else fr
    seg = f"{WORK}/seg{i:02d}.mkv"
    if not STILL: e = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-c:v", "libx264rgb", "-preset", "ultrafast", "-qp", "4", seg], stdin=subprocess.PIPE)
    for j, im in enumerate(o):
        im = np.clip(move(im, j, sh[4]), 0, 255).astype(np.uint8)
        if a + j >= NF - 5: im = (im * ((NF - a - j - 1) / 5)).astype(np.uint8)
        if not STILL: e.stdin.write(im.tobytes())
        elif any(int(t * FPS) == a + j for t in STILL): cv2.imwrite(f"{WORK}/st_{(a + j) / FPS:06.2f}.png", cv2.resize(im, (432, 768), interpolation=cv2.INTER_AREA))
    if not STILL: e.stdin.close(); assert e.wait() == 0
    return seg


def main():
    if not STILL:
        ev = dict(impact=[2, 20, 58, 72], pop=[8, 9, 10, 12, 13, 14, 15, 16, 17, 18, 34, 35, 36, 50, 51, 52, 53, 54], note=[0, 2, 4, 0, 1, 2, 3, 4, 5, 6, 2, 3, 4, 0, 1, 2, 3, 4],
                  cut=[26, 27, 28, 30, 38, 41, 44, 48], drop=[32, 48], roll=[64, 72, 12], sil=56)
        if LONG:
            pops = [82, 96, 104, 105, 106, 107, 108, 109, 110, 111, 112, 116, 117, 118, 132, 134, 135, 136, 137, 159.5, 160.5, 161.5, 162.5, 163.5]
            ev.update(impact=[2, 20, 58, 72, 100, 128, 140, 165], pop=ev["pop"] + pops, note=ev["note"] + [2, 3, 0, 1, 2, 3, 4, 5, 6, 4, 6, 0, 2, 4, 1, 2, 3, 4, 6, 0, 2, 4, 5, 6], cut=ev["cut"] + [80, 84, 88, 92, 95, 98, 114, 146, 149, 152, 155, 158],
                      drop=[[32, 48], [72, 98], [140, 158]], roll=[[64, 72, 12], [120, 126, 9]], sil=[56, 126])
        import wave
        x = score.make(ev, STEPS, BPM); x = x / abs(x).max() * .9; n = int(NF / FPS * 48000); x = np.pad(x, ((0, max(0, n - len(x))), (0, 0)))[:n]
        x[-9600:] *= np.linspace(1, 0, 9600)[:, None]
        w = wave.open(WORK + "/m.wav", "wb"); w.setparams((2, 2, 48000, 0, "NONE", "")); w.writeframes((x * 32767).astype(np.int16).tobytes()); w.close()
        enc = (["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", WORK + "/seg.txt", "-i", WORK + "/m.wav", "-af", "loudnorm=I=-14:TP=-1.2:LRA=11,aresample=48000",
                                "-vf", "scale=out_color_matrix=bt709,format=yuv420p", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-c:v", "libx264", "-preset", "medium", "-crf", "17", "-maxrate", "18M", "-bufsize", "30M", "-c:a", "aac", "-b:a", "256k", "-movflags", "+faststart", OUT])
    todo = [i for i, sh in enumerate(SHOTS) if not STILL or any(F(sh[0]) <= t * FPS < (F(SHOTS[i + 1][0]) if i + 1 < len(SHOTS) else NF) for t in STILL)]
    with get_context("spawn").Pool(3) as pool: 
        only = os.environ.get("ONLY")  # cth. ONLY=16,17: render semula shot itu sahaja, yang lain guna segN.mkv sedia ada
        pool.map(shot, [i for i in todo if not only or str(i) in only.split(",")], 1); segs = [f"{WORK}/seg{i:02d}.mkv" for i in todo]
    if not STILL:
        open(WORK + "/seg.txt", "w").write("".join(f"file '{os.path.abspath(x)}'\n" for x in segs)); subprocess.run(enc, check=True); print("siap", NF, OUT)


if __name__ == "__main__": main()
