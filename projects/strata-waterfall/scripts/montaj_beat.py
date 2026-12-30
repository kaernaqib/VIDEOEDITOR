"""Flash cut reel Strata: potongan 1/4 hingga 1 beat (On & On, 87 BPM), drop lagu = air terjun.
usage: PY flash_cut.py SRC_DIR SONG.mp3 WORKDIR OUT.mp4
Kilat putih hanya atas beat (paling banyak ~1.5 sesaat, bawah had 3 sesaat untuk penonton sensitif cahaya)."""
import os, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
from PIL import Image, ImageDraw, ImageFont, ImageFilter

SRC, SONG, WORK, OUT = sys.argv[1:5]
os.makedirs(WORK, exist_ok=True)
FONTS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../../assets/fonts")
W, H, FPS = 1080, 1920, 30
B, DROP, PRE = 60 / 87, 55.17, 16          # diukur: 87.0 BPM, bukan 88; saat satu beat, drop dalam lagu, beat sebelum drop
A, G = "7bb6e72f-3d6a-4a27-affb-b906897d5e67.MP4", "IMG_9443.MP4"
def I(n): return f"IMG_{n}.MOV"
def P(*ns): return [(f"P{n}.mp4", 1.0, .25, "still") for n in ns]

SHOTS = [
    # bar 1: umpan air terjun, kemudian mula jalan
    (I(9586), 4.4, 1, "punch"), (I(9581), 3.4, 1, "flash zin"), (I(9581), .4, .5, ""), (I(9582), .4, .5, ""), (G, 1.6, 1, "zin"),
    # bar 2: masuk hutan, jumpa sungai
    (G, 11.4, .5, "punch"), (I(9582), 2.0, .5, ""), (I(9582), 5.6, .5, "zin"), (I(9583), 3.4, .5, ""),
    (I(9583), 10.6, .5, "punch"), (G, 13.0, .5, ""), (I(9583), 8.3, .5, ""), (G, 16.6, .5, "zin"),
    # bar 3: posing tepi jeram (stop-motion), hampir sampai
    *P(6492, 6493, 6494, 6495), (I(9583), 12.2, .5, "flash"), (G, 5.0, .5, ""), (I(9584), .8, .5, ""), (I(9584), 3.4, .5, "zin"),
    (I(9584), 5.2, .5, ""), (I(9584), 10.4, .5, "zin"),
    # bar 4: 1/4 beat, sekilas air antara hutan
    (G, 2.6, .25, "flash"), (I(9585), 3.0, .25, ""), (I(9583), 5.6, .25, ""), (G, 12.2, .25, ""),
    (I(9582), 4.2, .25, "flash"), (I(9584), 7.0, .25, ""), (I(9581), 1.2, .25, ""), (I(9585), 1.0, .25, ""),
    (G, 14.6, .25, "flash"), (I(9582), .9, .25, ""), (I(9584), 2.4, .25, ""), (I(6643), 11.4, .25, ""),
    (G, 17.6, .25, "flash"), (I(9584), 12.4, .25, ""), (None, 0, .5, "black"),
    # DROP. bar 5
    (I(9586), 2.6, 1.5, "flash punch"), (A, 6.0, .5, ""), (I(6522), .5, 1, "flash zin"), (I(6649), 11.4, 1, "zin"),
    # bar 6: bawah air terjun
    *P(6519, 6521, 6573, 6574, 6568, 6569, 6570, 6571), (I(6645), 8.0, 1, "flash zin"), (I(6578), .3, .5, "punch"), (I(6644), 11.4, .5, ""),
    # bar 7
    *P(9587, 9588, 9590, 9598, 9600, 1803, 1804, 1806), (A, 13.1, 1, "flash punch"), (A, .4, .5, ""), (A, 8.5, .5, "zin"),
    # bar 8
    ("P6583.mp4", 1.0, .5, "flash still"), ("P6594.mp4", 1.0, .5, "still"), (I(6643), 13.0, .5, "zin"),
    *P("41e3b90e", "9be9ac71", "a988874f", "d3d4e2c7", "ed67ba4a", "a4f72f05"), (I(9585), 3.6, 1, "flash zin"),
    # bar 9: balik naik pickup, makan
    (I(9601), 4.9, .5, "flash"), (I(9601), 5.8, .5, ""), (I(9601), 8.8, .5, "punch"), (I(9601), 10.0, .5, ""),
    (I(9601), 13.0, .5, "flash"), (I(9601), 18.6, .5, ""), (I(9693), 10.7, .5, "punch"), (I(9693), 7.4, .5, ""),
    # bar 10: penutup
    (I(9585), 9.0, 4, "flash zout"),
]
TOTAL = sum(s[2] for s in SHOTS); assert TOTAL == 40, TOTAL
TEXTS = [(0.08, 2.65, "Jalan dua jam masuk hutan", "SEMATA-MATA\nSEBAB NI"),
         (PRE * B, (PRE + 3) * B, "Tanjung Malim, Perak", "AIR TERJUN\nSTRATA"),
         (36.15 * B, 40 * B, "Korang rasa", "BERBALOI TAK?")]
VOL = {I(9601): .55}
XOFF = {"P6519.mp4": .1, "P6521.mp4": .1, "P6573.mp4": .3, "Pa988874f.mp4": .85, "P41e3b90e.mp4": .7}   # 0 kiri, 1 kanan

def ff(*a): subprocess.run(["ffmpeg", "-v", "error", "-y", *map(str, a)], check=True)

def render(job):
    k, (src, ss, beats, fx), t0 = job
    n = round((t0 + beats) * B * FPS) - round(t0 * B * FPS)
    p, d = f"{WORK}/s{k:03d}.mp4", n / FPS
    enc = ["-frames:v", n, "-r", FPS, "-c:v", "libx264", "-preset", "veryfast", "-crf", 14, "-pix_fmt", "yuv420p"]
    if src is None:
        ff("-f", "lavfi", "-i", f"color=black:s={W}x{H}:r={FPS}", *enc, p); return p
    z = "1.0"
    if "zin" in fx: z = f"1+0.09*on/{n}"
    if "zout" in fx: z = f"1.12-0.12*on/{n}"
    if "punch" in fx: z = "if(lt(on,5),1.22-0.044*on,1.0)"
    if "still" in fx: z = "1.10" if k % 2 else "1.0"
    vf = (f"fps={FPS},scale=1620:2880:force_original_aspect_ratio=increase:flags=bicubic,crop=1620:2880:(iw-ow)*{XOFF.get(src, .5)}:(ih-oh)/2,zoompan=z='{z}':x='iw/2-(iw/zoom/2)':"
          f"y='ih/2-(ih/zoom/2)':d=1:s={W}x{H}:fps={FPS},setsar=1,eq=contrast=1.06:saturation=1.1,tpad=stop_mode=clone:stop_duration=1")
    if "flash" in fx: vf += ",fade=t=in:st=0:d=0.13:color=white"
    ff("-ss", ss, "-t", d + .2, "-i", f"{SRC}/{src}", "-an", "-vf", vf, *enc, p)
    return p

def text_png(small, big, path):
    im = Image.new("RGBA", (W, 460), (0, 0, 0, 0)); sh = im.copy()
    def f(s, w):
        x = ImageFont.truetype(f"{FONTS}/Montserrat-VF.ttf", s); x.set_variation_by_axes([w]); return x
    y = 30
    for ln, s, w, c in [(small, 58, 700, "white")] + [(b, 118, 800, "#FFD600") for b in big.split("\n")]:
        ft = f(s, w)
        while ft.getlength(ln) > 960: s -= 4; ft = f(s, w)
        x = (W - ft.getlength(ln)) / 2
        ImageDraw.Draw(sh).text((x, y + 5), ln, font=ft, fill=(0, 0, 0, 230), stroke_width=5, stroke_fill=(0, 0, 0, 200))
        ImageDraw.Draw(im).text((x, y), ln, font=ft, fill=c)
        y += int(s * 1.2) + 4
    Image.alpha_composite(sh.filter(ImageFilter.GaussianBlur(9)), im).save(path)

jobs, t = [], 0
for k, s in enumerate(SHOTS): jobs.append((k, s, t)); t += s[2]
with ThreadPoolExecutor(4) as ex: parts = list(ex.map(render, jobs))
open(f"{WORK}/list.txt", "w").write("".join(f"file '{os.path.abspath(p)}'\n" for p in parts))
dur = TOTAL * B
inp, fc, last = ["-f", "concat", "-safe", 0, "-i", f"{WORK}/list.txt"], "", "[0:v]"
for i, (a, b, small, big) in enumerate(TEXTS):
    text_png(small, big, f"{WORK}/t{i}.png")
    inp += ["-loop", 1, "-framerate", FPS, "-t", dur, "-i", f"{WORK}/t{i}.png"]
    fc += f"{last}[{i+1}:v]overlay=0:1180:enable='between(t,{a:.3f},{b:.3f})'[v{i}];"; last = f"[v{i}]"
m = len(TEXTS) + 1
inp += ["-ss", DROP - PRE * B, "-t", dur, "-i", SONG]
fc += f"[{m}:a]aresample=48000,volume=0.85,afade=t=out:st={dur-1.3:.3f}:d=1.3[m];"
mix, n = "[m]", 1
for k, (src, ss, beats, fx), t0 in jobs:          # bunyi asal: gelak atas pickup sahaja
    if src in VOL:
        inp += ["-ss", ss, "-t", beats * B, "-i", f"{SRC}/{src}"]
        fc += (f"[{m+n}:a]aresample=48000,aformat=channel_layouts=stereo,volume={VOL[src]},afade=t=in:d=0.03,"
               f"afade=t=out:st={beats*B-.04:.3f}:d=0.04,adelay={int(t0*B*1000)}:all=1[o{n}];"); mix += f"[o{n}]"; n += 1
fc += f"{mix}amix=inputs={n}:duration=first:normalize=0,loudnorm=I=-14:TP=-1.5:LRA=11,volume=-0.4dB,aresample=192000,alimiter=limit=0.82:level=false,aresample=48000[a]"
ff(*inp, "-filter_complex", fc, "-map", last, "-map", "[a]", "-t", dur, "-r", FPS, "-c:v", "libx264", "-preset", "fast", "-crf", 18,
   "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", OUT)
print("siap", OUT, len(SHOTS), "potongan", round(dur, 2), "s")
