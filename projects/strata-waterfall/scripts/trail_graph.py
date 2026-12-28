"""Infografik trail Strata (masa lawan ketinggian) dari GPS/jam metadata footage 21 Jul 2024.
python trail_graph.py <gambar latar> <folder docsrc>  ->  GRAF1..4.mp4 (6 s, senyap)"""
import os, subprocess, sys
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageFont, ImageOps
import pillow_heif; pillow_heif.register_heif_opener()
W, H, FPS, NF = 1080, 1920, 30, 180
F = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "skills", "clipper-agent", "fonts")
an = lambda s: ImageFont.truetype(os.path.join(F, "Anton-Regular.ttf"), s)
mo = lambda s: ImageFont.truetype(os.path.join(F, "Montserrat-ExtraBold.ttf"), s)
V, Y, WH = (170, 60, 255), (255, 214, 10), (255, 255, 255)
# minit sejak 08:24, tinggi (m, GPS telefon, dibundarkan)
P = [(0, 70), (69, 260), (101, 260), (130, 370)]
LAB = [("08:24", "70 m", "MULA"), ("09:33", "260 m", "SUNGAI"), None, ("10:34", "370 m", "SAMPAI")]
X0, X1, Y0, Y1 = 130, 950, 1130, 600
xy = lambda m, a: (X0 + (X1 - X0) * m / 130, Y0 - (Y0 - Y1) * (a - 40) / 350)
PT = [xy(*p) for p in P]
SEG = {1: (0, 0, "MULA JALAN", "08:24 pagi"), 2: (0, 1, "KE SUNGAI PERTAMA", "69 minit"),
       3: (2, 3, "KE AIR TERJUN", "29 minit, paling curam"), 4: (0, 3, "2 JAM 10 MINIT", "campur rehat, naik ~300 m")}


def ease(t): return 1 - (1 - min(1, max(0, t))) ** 3


def at(m):
    for (m0, a0), (m1, a1) in zip(P, P[1:]):
        if m <= m1:
            return xy(m, a0 + (a1 - a0) * (m - m0) / (m1 - m0))
    return PT[-1]


def tx(d, x, y, s, f, c, anchor="mm"): d.text((x, y), s, font=f, fill=c, anchor=anchor, stroke_width=3, stroke_fill=(0, 0, 0))


def main(img, out):
    bg = ImageOps.fit(ImageOps.exif_transpose(Image.open(img)).convert("RGB"), (W, H)).filter(ImageFilter.GaussianBlur(14))
    bg = ImageEnhance.Brightness(bg).enhance(0.34)
    for n, (a, b, t1, t2) in SEG.items():
        p = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                              "-f", "lavfi", "-i", "anullsrc=r=48000:cl=stereo", "-shortest", "-c:v", "libx264", "-preset", "veryfast", "-crf", "15",
                              "-pix_fmt", "yuv420p", "-c:a", "aac", os.path.join(out, f"GRAF{n}.mp4")], stdin=subprocess.PIPE)
        for i in range(NF):
            q = ease(i / FPS / 1.6)
            m = P[a][0] + (P[b][0] - P[a][0]) * q
            im = bg.copy(); d = ImageDraw.Draw(im, "RGBA")
            tx(d, W / 2, 330, t1, an(104), WH); tx(d, W / 2, 440, t2, mo(48), Y)
            for h in (100, 200, 300):
                yy = xy(0, h)[1]; d.line([(X0, yy), (X1, yy)], fill=(255, 255, 255, 45), width=2)
                d.text((X0 - 14, yy), f"{h}", font=mo(28), fill=(255, 255, 255, 150), anchor="rm")
            for k in range(X0, X1, 26): d.line([at((k - X0) / (X1 - X0) * 130), at((k + 13 - X0) / (X1 - X0) * 130)], fill=(255, 255, 255, 90), width=5)
            line = [PT[j] for j in range(4) if P[j][0] < m] + [at(m)]
            if len(line) > 1:
                d.polygon([(X0, Y0)] + line + [(line[-1][0], Y0)], fill=(*V, 80)); d.line(line, fill=V, width=14, joint="curve")
            for j, l in enumerate(LAB):
                if l and P[j][0] <= m + 0.5:
                    x, y = PT[j]; d.ellipse([x - 17, y - 17, x + 17, y + 17], fill=Y, outline=(0, 0, 0), width=4)
                    lx = min(max(x, 190), 900); dn = j == 0
                    tx(d, lx, y + (58 if dn else -128), l[2], mo(34), Y); tx(d, lx, y + (-60 if dn else -76), f"{l[0]}", an(54), WH)
                    tx(d, lx + (0 if dn else 0), y + (100 if dn else 52), l[1], mo(34), WH)
            if m > 69 and n != 2: tx(d, (PT[1][0] + PT[2][0]) / 2 + 18, PT[1][1] + 105, "rehat 30 min", mo(30), (210, 210, 210))
            x, y = at(m); r = 24 + 8 * abs((i % 30) / 15 - 1); d.ellipse([x - r, y - r, x + r, y + r], outline=Y, width=5)
            p.stdin.write(im.tobytes())
        p.stdin.close(); p.wait()


main(*sys.argv[1:3])
