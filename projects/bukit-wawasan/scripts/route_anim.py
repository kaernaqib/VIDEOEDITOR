"""Animasi peta laluan dari GPS video iPhone (tag com.apple.quicktime.location.ISO6709), TANPA nama tempat
(30 Dis: dia mahu lokasi kekal misteri; cerita jarak & elevation sahaja).

Titik muncul ikut masa, garisan bercahaya putus-putus dilukis segmen demi segmen, pengira jarak berjalan,
pin berdenyut + label (masa / nama momen), graf elevation pilihan di bawah. Gaya & imej ikut map_anim.py
(Sentinel-2 cloudless 2016 oleh EOX, CC BY 4.0, kredit wajib di bucu).

usage: PY route_anim.py route.json OUT.mp4 --work FOLDER
route.json: {dur, points:[{lat, lon, alt, label?, sub?}], profile: bool, unit_title}
"""
import argparse, json, math, subprocess, sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

sys.path.insert(0, str(Path(__file__).resolve().parent))
from map_anim import W, H, FPS, CYAN, px, mosaic, grade, ease, font  # noqa: E402

YEL = (246, 211, 74)


def hav(a, b):
    la1, lo1, la2, lo2 = map(math.radians, (a["lat"], a["lon"], b["lat"], b["lon"]))
    h = math.sin((la2 - la1) / 2) ** 2 + math.cos(la1) * math.cos(la2) * math.sin((lo2 - lo1) / 2) ** 2
    return 2 * 6371 * math.asin(math.sqrt(h))


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("route"); ap.add_argument("out"); ap.add_argument("--work", required=True)
    A = ap.parse_args()
    R = json.load(open(A.route, encoding="utf-8"))
    P, dur = R["points"], R.get("dur", 7.5)
    base, ox, oy = mosaic(A.work)
    base = grade(base)
    big = font("Anton-Regular.ttf", R.get("label_size", 64)); mid_f = font("Anton-Regular.ttf", 110)
    small = font("Montserrat-Black.ttf", 32); tiny = font("Montserrat-Black.ttf", 22)
    xy = [tuple(p - o for p, o in zip(px(q["lat"], q["lon"]), (ox, oy))) for q in P]
    seg = [hav(P[i], P[i + 1]) for i in range(len(P) - 1)]
    cum = np.concatenate([[0], np.cumsum(seg)]); total = cum[-1]
    # kamera: muat semua titik (lebar portret), hanyut + zum perlahan
    xs, ys = [p[0] for p in xy], [p[1] for p in xy]
    cx0, cy0 = (min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2 - (120 if R.get("profile") else 0)
    s0 = min((W - 300) / max(1, max(xs) - min(xs)), (H * 0.45) / max(1, max(ys) - min(ys)), R.get("max_scale", 0.9))
    t_draw0, t_draw1 = 0.8, dur - 1.6                     # garisan dilukis dalam tempoh ni (ikut jarak)
    yy, xx = np.mgrid[0:H, 0:W]
    vig = (1 - 0.55 * (((xx - W / 2) / (W * 0.75)) ** 2 + ((yy - H / 2) / (H * 0.75)) ** 2)).clip(0.35, 1)[..., None]
    alts = [q.get("alt") for q in P]
    ff = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS),
                           "-i", "-", "-c:v", "libx264", "-preset", "medium", "-crf", "16", "-pix_fmt", "yuv420p", A.out],
                          stdin=subprocess.PIPE)
    n = int(dur * FPS)
    for i in range(n):
        t = i / FPS
        s = s0 * (1 + 0.06 * t / dur)
        cx, cy = cx0 + 12 * math.sin(t * 0.5), cy0 + 8 * math.cos(t * 0.4)
        bw_, bh_ = W / s, H / s
        crop = base.crop((int(cx - bw_ / 2), int(cy - bh_ / 2), int(cx + bw_ / 2), int(cy + bh_ / 2))).resize((W, H), Image.BICUBIC)
        crop = crop.filter(ImageFilter.GaussianBlur(1.2))
        S = lambda p: ((p[0] - (cx - bw_ / 2)) * s, (p[1] - (cy - bh_ / 2)) * s)
        glow = Image.new("RGB", (W, H)); g = ImageDraw.Draw(glow)
        top = Image.new("RGBA", (W, H)); d = ImageDraw.Draw(top)
        q = ease((t - t_draw0) / (t_draw1 - t_draw0))
        done = q * total                                       # km yang dah dilukis
        # garisan putus-putus segmen demi segmen
        for k in range(len(P) - 1):
            if done <= cum[k]:
                break
            f = min(1, (done - cum[k]) / max(seg[k], 1e-6))
            a, b = S(xy[k]), S(xy[k + 1])
            e = (a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f)
            L = math.hypot(e[0] - a[0], e[1] - a[1]); dash = 22
            for j in range(int(L // dash) + 1):
                if j % 2:
                    continue
                a0, a1 = j * dash / max(L, 1), min((j + 1) * dash / max(L, 1), 1)
                p0 = (a[0] + (e[0] - a[0]) * a0, a[1] + (e[1] - a[1]) * a0); p1 = (a[0] + (e[0] - a[0]) * a1, a[1] + (e[1] - a[1]) * a1)
                g.line([p0, p1], fill=CYAN, width=10); d.line([p0, p1], fill=(235, 250, 255, 255), width=4)
        # pin pada titik berlabel yang dah dicapai
        lab_y = {}
        for k, qd in enumerate(P):
            if not qd.get("label"):
                continue
            t0 = t_draw0 + (t_draw1 - t_draw0) * (cum[k] / total if total else 0) if k else 0.3
            if t < t0:
                continue
            p = S(xy[k]); pop = ease((t - t0) / 0.35); r = 11 * pop
            for w in range(2):
                ph = ((t - t0) * 0.9 + w / 2) % 1; rr = 16 + 70 * ph
                g.ellipse([p[0] - rr, p[1] - rr, p[0] + rr, p[1] + rr], outline=tuple(int(c * (1 - ph)) for c in CYAN), width=5)
            g.ellipse([p[0] - r * 2, p[1] - r * 2, p[0] + r * 2, p[1] + r * 2], fill=CYAN)
            d.ellipse([p[0] - r, p[1] - r, p[0] + r, p[1] + r], fill=(255, 255, 255, 255))
            al = int(255 * ease((t - t0 - 0.15) / 0.35))
            up = qd.get("below") is not True
            ty = p[1] - 46 if up else p[1] + 40
            clamp = lambda txt, f: min(max(p[0], d.textlength(txt, font=f) / 2 + 30), W - d.textlength(txt, font=f) / 2 - 30)
            d.text((clamp(qd["label"], big), ty), qd["label"], font=big, fill=(255, 255, 255, al), anchor="ms" if up else "mt",
                   stroke_width=4, stroke_fill=(0, 0, 0, al))
            if qd.get("sub"):
                sy = ty + 10 if up else ty + 70
                d.text((clamp(qd["sub"], small), sy), qd["sub"], font=small, fill=YEL + (al,), anchor="mt", stroke_width=3, stroke_fill=(0, 0, 0, al))
        # pengira jarak di atas
        al = int(255 * ease((t - 0.2) / 0.4))
        d.text((W / 2, 300), R.get("unit_title", "JARAK"), font=small, fill=YEL + (al,), anchor="mm", stroke_width=3, stroke_fill=(0, 0, 0, al))
        d.text((W / 2, 400), f"{done:.1f} KM", font=mid_f, fill=(255, 255, 255, al), anchor="mm", stroke_width=5, stroke_fill=(0, 0, 0, al))
        # graf elevation (pilihan) di bawah: y 1480 - 1720
        if R.get("profile") and all(a is not None for a in alts):
            x0, x1, y0, y1 = 120, W - 120, 1720, 1500
            lo, hi = min(alts) - 10, max(alts) + 10
            pts = [(x0 + (x1 - x0) * cum[k] / total, y0 + (y1 - y0) * (alts[k] - lo) / (hi - lo)) for k in range(len(P))]
            d.line([(x0, y0), (x1, y0)], fill=(255, 255, 255, 90), width=2)
            d.text((x0, y0 + 14), "ELEVATION (GPS TELEFON)", font=tiny, fill=(220, 220, 220, 200), anchor="lt")
            vis = [pt for k, pt in enumerate(pts) if cum[k] <= done + 1e-9]
            if done > 0 and len(vis) < len(pts):
                k = len(vis) - 1; f = (done - cum[k]) / max(seg[k], 1e-6)
                vis.append((pts[k][0] + (pts[k + 1][0] - pts[k][0]) * f, pts[k][1] + (pts[k + 1][1] - pts[k][1]) * f))
            if len(vis) > 1:
                poly = vis + [(vis[-1][0], y0), (vis[0][0], y0)]
                d.polygon(poly, fill=(90, 225, 255, 60))
                g.line(vis, fill=CYAN, width=8); d.line(vis, fill=(235, 250, 255, 255), width=3)
            hk = int(np.argmax(alts))
            if cum[hk] <= done:
                hp = pts[hk]
                d.text((hp[0], hp[1] - 18), f"±{alts[hk]:.0f} M", font=small, fill=YEL + (255,), anchor="ms", stroke_width=3, stroke_fill=(0, 0, 0, 255))
        frame = Image.fromarray(np.clip(np.asarray(crop, np.int16) + np.asarray(glow.filter(ImageFilter.GaussianBlur(9)), np.int16), 0, 255).astype(np.uint8))
        frame.paste(top, (0, 0), top)
        ImageDraw.Draw(frame).text((W - 24, H - 24), "Sentinel-2 cloudless 2016 by EOX (Copernicus data)", font=tiny, fill=(200, 200, 200), anchor="rs")
        fr = np.asarray(frame).astype(np.float32) * vig
        fade = min(1, t / 0.4, (dur - t) / 0.3)
        ff.stdin.write((fr * max(fade, 0)).astype(np.uint8).tobytes())
    ff.stdin.close(); ff.wait()
    print(A.out, f"{dur}s", f"jarak {total:.2f} km")


if __name__ == "__main__":
    main()
