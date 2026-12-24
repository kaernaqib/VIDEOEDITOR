"""Animasi peta satelit gaya dokumentari (rujukan animation.mp4 dia, 24 Dis): peta gelap kebiruan,
pin berdenyut dengan label, garisan bercahaya putus-putus antara lokasi, kamera zum masuk.

Imej: Sentinel-2 cloudless 2016 oleh EOX (CC BY 4.0, "Contains modified Copernicus Sentinel data 2016"),
kredit kecil di bawah skrin (wajib). Lapisan tahun lain EOX ialah CC BY-NC-SA: jangan guna.

usage: PY map_anim.py OUT.mp4 --work FOLDER [--dur 7.5]
"""
import argparse, math, subprocess, sys
from io import BytesIO
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

REPO = Path(__file__).resolve().parents[3]
FONTS = REPO / "skills" / "clipper-agent" / "fonts"
W, H, FPS = 1080, 1920, 30
Z = 15
BBOX = (2.96, 101.55, 3.23, 101.77)        # lat0, lon0, lat1, lon1
KL = (3.1579, 101.7123, "KUALA LUMPUR")          # KLCC
BW = (3.0247, 101.6299, "BUKIT WAWASAN")         # trailhead utama (OSM node 4493524349)
TILE = "https://tiles.maps.eox.at/wmts/1.0.0/s2cloudless_3857/default/g/{z}/{y}/{x}.jpg"
CYAN = (90, 225, 255)


def px(lat, lon, z=Z):
    n = 256 * 2 ** z
    x = (lon + 180) / 360 * n
    s = math.sin(math.radians(lat))
    y = (0.5 - math.log((1 + s) / (1 - s)) / (4 * math.pi)) * n
    return x, y


def mosaic(work):
    x0, y0 = px(BBOX[2], BBOX[1]); x1, y1 = px(BBOX[0], BBOX[3])
    tx0, ty0, tx1, ty1 = int(x0 // 256), int(y0 // 256), int(x1 // 256), int(y1 // 256)
    cache = Path(work) / "tiles"; cache.mkdir(parents=True, exist_ok=True)
    img = Image.new("RGB", ((tx1 - tx0 + 1) * 256, (ty1 - ty0 + 1) * 256))
    for ty in range(ty0, ty1 + 1):
        for tx in range(tx0, tx1 + 1):
            f = cache / f"{Z}_{tx}_{ty}.jpg"
            if not f.exists():
                r = subprocess.run(["curl", "-s", "-m", "30", "-f", TILE.format(z=Z, x=tx, y=ty)], capture_output=True)
                if r.returncode:
                    sys.exit(f"tile {tx},{ty} gagal")
                f.write_bytes(r.stdout)
            img.paste(Image.open(f).convert("RGB"), ((tx - tx0) * 256, (ty - ty0) * 256))
    return img, tx0 * 256, ty0 * 256


def grade(img):
    """Gaya rujukan: bandar jadi biru gelap, hutan tebal menyala hijau-biru (macam pulau dalam laut gelap)."""
    a = np.asarray(img).astype(np.float32) + 1
    R, G, B = a[..., 0], a[..., 1], a[..., 2]
    lum = 0.3 * R + 0.59 * G + 0.11 * B
    raw = ((lum < 54) & (G > R * 1.35)).astype(np.uint8) * 255          # hutan tebal: paling gelap & kehijauan
    mk = Image.fromarray(raw).filter(ImageFilter.MedianFilter(9)).filter(ImageFilter.GaussianBlur(5))
    mk = np.clip((np.asarray(mk).astype(np.float32) / 255 - 0.3) / 0.4, 0, 1)[..., None]
    l = (lum / 255)[..., None]
    city = np.concatenate([l * 0.25 + 0.02, l * 0.35 + 0.04, l * 0.55 + 0.09], -1)
    tex = (l / 0.17).clip(0.6, 1.5)
    forest = np.array([0.12, 0.82, 0.72]) * tex * 0.75
    out = city * (1 - mk) + forest * mk
    return Image.fromarray((np.clip(out, 0, 1) * 255).astype(np.uint8))


def ease(t):
    t = min(max(t, 0), 1)
    return t * t * (3 - 2 * t)


def font(name, size):
    return ImageFont.truetype(str(FONTS / name), size)


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("out"); ap.add_argument("--work", required=True)
    ap.add_argument("--dur", type=float, default=7.5)
    A = ap.parse_args()
    base, ox, oy = mosaic(A.work)
    base = grade(base)
    big = font("Anton-Regular.ttf", 74); small = font("Montserrat-Black.ttf", 34); tiny = font("Montserrat-Black.ttf", 22)
    kl = [p - o for p, o in zip(px(*KL[:2]), (ox, oy))]
    bw = [p - o for p, o in zip(px(*BW[:2]), (ox, oy))]
    km = 6371 * math.acos(math.sin(math.radians(KL[0])) * math.sin(math.radians(BW[0])) +
                          math.cos(math.radians(KL[0])) * math.cos(math.radians(BW[0])) * math.cos(math.radians(KL[1] - BW[1])))
    mid = ((kl[0] + bw[0]) / 2, (kl[1] + bw[1]) / 2)
    # kamera: mula nampak KL & Bukit Wawasan (skala muat), akhir zum dekat Bukit Wawasan
    s0 = min(W / (abs(kl[0] - bw[0]) + 1700), H / (abs(kl[1] - bw[1]) + 1700)); s1 = 1.15
    n = int(A.dur * FPS)
    ff = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS),
                           "-i", "-", "-c:v", "libx264", "-preset", "medium", "-crf", "16", "-pix_fmt", "yuv420p", A.out],
                          stdin=subprocess.PIPE)
    for i in range(n):
        t = i / FPS
        k = ease((t - 3.0) / 3.6)                                   # zum masuk 3.0 - 6.6 s
        s = s0 * (s1 / s0) ** k
        m0 = mid
        cx = m0[0] + (bw[0] - m0[0]) * k; cy = m0[1] + (bw[1] - m0[1]) * k
        cx += 30 * math.sin(t * 0.6); cy += 20 * math.cos(t * 0.5)  # hanyut perlahan
        # potong & skala peta
        bwid, bhei = W / s, H / s
        crop = base.crop((int(cx - bwid / 2), int(cy - bhei / 2), int(cx + bwid / 2), int(cy + bhei / 2))).resize((W, H), Image.BILINEAR)
        S = lambda p: ((p[0] - (cx - bwid / 2)) * s, (p[1] - (cy - bhei / 2)) * s)
        glow = Image.new("RGB", (W, H)); g = ImageDraw.Draw(glow)
        top = Image.new("RGBA", (W, H)); d = ImageDraw.Draw(top)
        pk, pb = S(kl), S(bw)
        # garisan putus-putus KL -> Bukit Wawasan (dilukis 1.0 - 3.0 s)
        q = ease((t - 1.0) / 2.0)
        if q > 0:
            ex, ey = pk[0] + (pb[0] - pk[0]) * q, pk[1] + (pb[1] - pk[1]) * q
            L = math.hypot(ex - pk[0], ey - pk[1]); seg = 26
            for j in range(int(L // seg) + 1):
                if j % 2:
                    continue
                a0, a1 = j * seg / max(L, 1), min((j + 1) * seg / max(L, 1), 1)
                p0 = (pk[0] + (ex - pk[0]) * a0, pk[1] + (ey - pk[1]) * a0); p1 = (pk[0] + (ex - pk[0]) * a1, pk[1] + (ey - pk[1]) * a1)
                g.line([p0, p1], fill=CYAN, width=10); d.line([p0, p1], fill=(235, 250, 255, 255), width=4)
            if q >= 1 and t < 3.6:
                al = int(255 * min(1, (t - 3.0) / 0.3) if t < 3.3 else 255 * max(0, (3.6 - t) / 0.3))
                al = 255 if 2.9 < t < 3.3 else al
                lx, ly = (pk[0] + pb[0]) / 2 + 40, (pk[1] + pb[1]) / 2
                d.text((lx, ly), f"{km:.0f} KM", font=big, fill=(255, 255, 255, al), anchor="lm", stroke_width=3, stroke_fill=(0, 0, 0, al))
        # pin + denyut + label
        for (p, label, t0, sub) in ((pk, KL[2], 0.3, ""), (pb, BW[2], 3.4, "Hutan Simpan Ayer Hitam, Puchong")):
            if t < t0 or (label == KL[2] and t > 4.2):
                continue
            pop = ease((t - t0) / 0.35)
            r = 12 * pop
            for w in range(3):                                         # gelang berdenyut
                ph = ((t - t0) * 0.9 + w / 3) % 1
                rr = 18 + 90 * ph
                g.ellipse([p[0] - rr, p[1] - rr, p[0] + rr, p[1] + rr], outline=tuple(int(c * (1 - ph)) for c in CYAN), width=5)
            g.ellipse([p[0] - r * 2, p[1] - r * 2, p[0] + r * 2, p[1] + r * 2], fill=CYAN)
            d.ellipse([p[0] - r, p[1] - r, p[0] + r, p[1] + r], fill=(255, 255, 255, 255))
            al = int(255 * ease((t - t0 - 0.2) / 0.4))
            fnt = big if label == BW[2] else small
            ty = p[1] - 70 if label == BW[2] else p[1] - 40
            clamp = lambda txt, f: min(max(p[0], d.textlength(txt, font=f) / 2 + 40), W - d.textlength(txt, font=f) / 2 - 40)
            d.text((clamp(label, fnt), ty), label, font=fnt, fill=(255, 255, 255, al), anchor="ms", stroke_width=4, stroke_fill=(0, 0, 0, al))
            if sub:
                d.text((clamp(sub, small), p[1] + 70), sub, font=small, fill=(246, 211, 74, al), anchor="mt", stroke_width=3, stroke_fill=(0, 0, 0, al))
        frame = Image.composite(crop, crop, Image.new("L", (W, H), 255))
        frame = Image.fromarray(np.clip(np.asarray(frame, np.int16) + np.asarray(glow.filter(ImageFilter.GaussianBlur(9)), np.int16), 0, 255).astype(np.uint8))
        # vignette
        frame.paste(top, (0, 0), top)
        d2 = ImageDraw.Draw(frame)
        d2.text((W - 24, H - 24), "Sentinel-2 cloudless 2016 by EOX (Copernicus data)", font=tiny, fill=(200, 200, 200), anchor="rs")
        f = np.asarray(frame).astype(np.float32)
        if i == 0:
            yy, xx = np.mgrid[0:H, 0:W]
            vig = (1 - 0.55 * (((xx - W / 2) / (W * 0.75)) ** 2 + ((yy - H / 2) / (H * 0.75)) ** 2)).clip(0.35, 1)[..., None]
        f = f * vig
        fade = min(1, t / 0.4, (A.dur - t) / 0.3)
        ff.stdin.write((f * max(fade, 0)).astype(np.uint8).tobytes())
    ff.stdin.close(); ff.wait()
    print(A.out, f"{A.dur}s", f"KL-BW {km:.1f} km")


if __name__ == "__main__":
    main()
