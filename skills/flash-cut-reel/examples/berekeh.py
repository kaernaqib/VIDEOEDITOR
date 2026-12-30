#!/usr/bin/env python3
"""Bukit Berekeh, flash-cut 30 saat. usage: berekeh.py <src> <work> <out.mp4> [--still t1 t2 ..]
Enjin dari irau.py. <src> = folder klip IMG_xxxx (footage asal .MOV atau proxy .mp4, nombor IMG sama).
Kecuali: klip dengan orang berbaju teal (IMG_8580 8585 8586 8587, 8523 @0-6s, 8526 @7s, 8589 @2-6s, 8572, 8591 @10s ke atas)."""
import glob, os, subprocess, sys, wave
from multiprocessing import get_context
import cv2, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import irau as I
from irau import F, FPS, H, OUT, SRC, ST, STILL, W, WHITE, WORK, RED2, cg, flashes, glow, move, sam, score, seg_pts, title, titled, BPM
STEPS = 172; NF = round(STEPS * ST * FPS)

burst = lambda a, b, q: [(a + (b - a) * i / len(q), n, t, 1, "none") for i, (n, t) in enumerate(q)]
# (langkah mula, klip, saat mula, kelajuan, gerak)
SHOTS = [(0, "8565", 0, .68, "in"), (20, "8519", .9, 1, "whip"), (26, "8519", 3.6, 1, "cut"), (28, "8523", 6.5, 1, "cut"), (30, "8519", 5.2, 1, "cut"),
         (32, "8529", .3, 1, "in"), (38, "8534", .5, 1, "whip"), (41, "8541", .9, 1, "cut"), (44, "8708", .3, 1, "whip"), (48, "8531", .15, .9, "in"), (62, "8584", .02, .5, "cut")]
SHOTS += burst(66, 74, [("8555", 1.0), ("8712", .3), ("8545", .5), ("8584", 2.4), ("8556", 12.2), ("8546", 5.6), ("8555", 18.0), ("8545", 5.0), ("8712", 6.0), ("8556", 18.0), ("8584", 9.0), ("8548", 2.5)])
SHOTS += [(74, "8546", .3, 1.2, "in"), (80, "8547", 2.3, 1, "whip"), (86, "8594", .5, .9, "in"), (92, "8562", 0, .78, "in"), (112, "8589", 12.2, 1, "whip"), (116, "8551", 1.0, 1.3, "cut"),
          (120, "8643", .1, .9, "in"), (128, "8649", .4, 1, "whip"), (134, "8658", .3, 1.2, "cut")]
SHOTS += burst(138, 144, [("8601", 3.0), ("8655", .4), ("8601", 11.5), ("8651", .8), ("8601", 17.0), ("8575", 3.3), ("8601", 23.0), ("8728", 1.0), ("8703", .6)])
SHOTS += [(144, "8728", 4.0, 1, "in"), (150, "8665", .2, 1, "in"), (158, "8647", .1, 1, "in")]


def load(i):
    s0, n, t, sp, _ = SHOTS[i]; s1 = SHOTS[i + 1][0] if i + 1 < len(SHOTS) else STEPS
    nf = F(s1) - F(s0); p = glob.glob(f"{SRC}/*IMG_{n}*")[0]
    w = int(subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width", "-of", "csv=p=0", p], capture_output=True, text=True).stdout.split(",")[0])
    lut = cg.clip_lut(p, max(0, t - .1), max(nf / FPS * sp, .3) + .2, WORK + "/lut")
    vf = (cg.PRE_HDR if cg.is_hdr(p) else "") + ("hqdn3d=2:2:5:5,deband," if w < 700 else "") + f"scale={W}:{H}:force_original_aspect_ratio=increase:flags=lanczos,crop={W}:{H}"
    vf += (",unsharp=7:7:0.7" if w < 700 else "") + f",setpts=(PTS-STARTPTS)/{sp},fps={FPS}," + cg.chain(lut, W, H, 2) + ",tpad=stop_mode=clone:stop_duration=1"
    raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{t}", "-i", p, "-an", "-filter_complex", vf, "-frames:v", str(nf), "-f", "rawvideo", "-pix_fmt", "bgr24", "-"], capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.uint8).reshape(-1, H, W, 3)


def front(fr, *objs):
    """topeng gabungan benda di depan tajuk, dikira setiap 3 bingkai (embed sekali sahaja)."""
    M = {}
    def m(i, f):
        k = i - i % 3
        if k not in M:
            M.clear(); e = sam.embed(fr[k]); M[k] = np.max([I.solid(sam.mask(e, o)[0]) for o in objs], 0)
        return M[k]
    return m


def then_sil(gen, n, nxt, pts, k=2):
    """k langkah terakhir: siluet putih orang dari shot seterusnya."""
    m = seg_pts(nxt, pts)
    for i, im in enumerate(gen): yield glow(im.astype(np.float32), m, WHITE, .4) if i >= n - round(k * ST * FPS) else im


NAME = lambda y, sy, w=960, x=58: title((("BUKIT", y), ("BEREKEH", y + 200)), w, x, "sehari di", (72, sy))
OPEN = [(500, 1300), (460, 1140), (510, 1650)]; HILL = [(850, 980), (720, 1080)]
ARMS = [(460, 850), (470, 1200), (460, 700)]; FOG = [(560, 1050), (560, 880), (540, 1350)]
PEAK = [(540, 1090), (540, 1150)]; FALL = [(415, 1130), (415, 1290), (415, 1030)]; END = [(500, 1000), (540, 1500), (300, 1200)]


def fx(i, fr):
    s = SHOTS[i][0]
    if s == 0:
        L, sc = NAME(730, 475)
        return titled(fr, L, sc, 2, front(fr, OPEN, HILL), [(8, HILL), (9, [(800, 1600), (900, 1500)]), (10, OPEN)], [(12 + j, q) for j, q in enumerate((0, 2, 4, 5, 7, 9, 11))], WHITE)
    if s == 20: return flashes(fr, [(2, [(490, 970), (440, 965)])])
    if s == 48:
        L, sc = title((("6:53", 660),), 900, 90, "pukul", (90, 330))
        return titled(fr, L, sc, 1, front(fr, ARMS), [(6, ARMS)], [(8 + j, j) for j in range(4)], WHITE)
    if s == 62: return flashes(fr, [(1, [(600, 1200), (520, 1100), (800, 1300)])])
    if s == 80: return then_sil(flashes(fr, []), len(fr), load(i + 1)[0], FOG)
    if s == 86: return flashes(fr, [(3, FOG)])
    if s == 92:
        ridge = 1 - seg_pts(fr[len(fr) // 2], SKY)  # kamera pegun: satu topeng cukup; SAM lebih stabil ambil langit, jadi terbalikkan
        L, sc = title((("AWAN", 860), ("KARPET", 1060)), 940, 70, "akhirnya", (90, 500))
        return titled(fr, L, sc, 2, lambda i, f: ridge, [(7, lambda f: ridge)], [(9 + j, q) for j, q in enumerate((0, 2, 4, 5, 6, 7, 8, 9))], WHITE)
    if s == 120: return flashes(fr, [(2, PEAK), (4, [(500, 1300), (540, 1500)])])
    if s == 128: return flashes(fr, [(1, [(500, 400), (600, 550)]), (3, [(500, 1000), (500, 1300)])])
    if s == 144: return then_sil(flashes(fr, []), len(fr), load(i + 1)[16], FALL)
    if s == 150: return flashes(fr, [(3, FALL)])
    if s == 158:
        L, sc = NAME(600, 345)
        return titled(fr, L, sc, 2, front(fr, END), [(5, END)], [(6 + j, q) for j, q in enumerate((5, 7, 9, 11))], WHITE)
    return fr


SKY = [(540, 300), (200, 600), (850, 700), (540, 900)]


def shot(i):
    cv2.setNumThreads(2); sh = SHOTS[i]; a, b = F(sh[0]), F(SHOTS[i + 1][0]) if i + 1 < len(SHOTS) else NF
    fr = load(i); assert len(fr) == b - a, (sh, len(fr), b - a); seg = f"{WORK}/seg{i:02d}.mkv"
    if not STILL: e = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-c:v", "libx264rgb", "-preset", "ultrafast", "-qp", "4", seg], stdin=subprocess.PIPE)
    for j, im in enumerate(fx(i, fr)):
        if STILL and not any(int(t * FPS) == a + j for t in STILL): continue
        im = np.clip(move(im, j, sh[4]), 0, 255).astype(np.uint8)
        if a + j >= NF - 5: im = (im * ((NF - a - j - 1) / 5)).astype(np.uint8)
        if STILL: cv2.imwrite(f"{WORK}/st_{(a + j) / FPS:06.2f}.png", cv2.resize(im, (432, 768), interpolation=cv2.INTER_AREA))
        else: e.stdin.write(im.tobytes())
    if not STILL: e.stdin.close(); assert e.wait() == 0


def main():
    end = lambda i: F(SHOTS[i + 1][0]) if i + 1 < len(SHOTS) else NF
    only = os.environ.get("ONLY")  # cth. ONLY=0,9: render semula shot itu sahaja
    todo = [i for i, sh in enumerate(SHOTS) if (not STILL or any(F(sh[0]) <= int(t * FPS) < end(i) for t in STILL)) and (not only or str(i) in only.split(","))]
    with get_context("spawn").Pool(int(os.environ.get("JOBS", 3))) as pool: pool.map(shot, todo, 1)
    if STILL: return
    pops = [8, 9, 10] + list(range(12, 19)) + [22, 54, 56, 57, 58, 59, 63, 89, 99] + list(range(101, 109)) + [122, 124, 129, 131, 153, 163, 164, 165, 166, 167]
    ev = dict(impact=[2, 20, 49, 62, 86, 94, 120, 150, 160], pop=pops, note=[(0, 2, 4, 1, 3, 5, 6)[j % 7] for j in range(len(pops))], cut=[26, 28, 30, 32, 38, 41, 44, 48, 74, 80, 92, 112, 116, 128, 134, 144, 158],
              drop=[[32, 48], [74, 138], [150, 158]], roll=[[66, 74, 12], [138, 144, 9]], sil=[84, 148])
    x = score.make(ev, STEPS, BPM); x = x / abs(x).max() * .9; n = int(NF / FPS * 48000); x = np.pad(x, ((0, max(0, n - len(x))), (0, 0)))[:n]
    x[-9600:] *= np.linspace(1, 0, 9600)[:, None]
    w = wave.open(WORK + "/m.wav", "wb"); w.setparams((2, 2, 48000, 0, "NONE", "")); w.writeframes((x * 32767).astype(np.int16).tobytes()); w.close()
    open(WORK + "/seg.txt", "w").write("".join(f"file '{os.path.abspath(WORK)}/seg{i:02d}.mkv'\n" for i in range(len(SHOTS))))
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", WORK + "/seg.txt", "-i", WORK + "/m.wav", "-af", "loudnorm=I=-14:TP=-1.2:LRA=11,aresample=48000", "-vf", "scale=out_color_matrix=bt709,format=yuv420p",
                    "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-c:v", "libx264", "-preset", "medium", "-crf", "17", "-maxrate", "18M", "-bufsize", "30M", "-c:a", "aac", "-b:a", "256k", "-movflags", "+faststart", OUT], check=True)
    print("siap", NF, OUT)


if __name__ == "__main__": main()
