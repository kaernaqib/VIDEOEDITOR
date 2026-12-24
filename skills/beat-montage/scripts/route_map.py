"""Animated route map (9:16) in the style of a map fly-over: dark teal terrain, glowing route that draws itself,
pins with ripple rings, labels, camera that pans and zooms from the start point to the destination.
usage: python route_map.py map.json out.mp4
map.json: {"points": [{"name": "Tanjung Malim", "lat": 3.6847, "lon": 101.5182, "sub": ""}, ...],
           "segments": ["dash", "solid"],          # style of each leg between consecutive points
           "osm": "osm.json" (optional, Overpass `out geom` with roads / rivers),
           "dur": 6.0, "fps": 30, "seed": 7, "title": "LATA PERANGIN", "credit": "© OpenStreetMap contributors"}
Terrain is decorative (generated noise); pins, route order and distances follow the real coordinates.
"""
import json, math, os, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

CFG = json.load(open(sys.argv[1], encoding="utf-8"))
OUT = sys.argv[2]
W, H = 1080, 1920
FPS = int(CFG.get("fps", 30))
DUR = float(CFG.get("dur", 6.0))
FONTS = os.environ.get("REEL_FONTS", "D:/CLAUDE/kerja/_fonts")
PTS = CFG["points"]
SEGS = CFG.get("segments", ["solid"] * (len(PTS) - 1))
CYAN, BLUE, WHITE = (120, 235, 255), (70, 150, 255), (245, 248, 255)


def font(size, wght=700):
    for n in ("Montserrat-VF.ttf", "Montserrat[wght].ttf"):
        p = os.path.join(FONTS, n)
        if os.path.exists(p):
            f = ImageFont.truetype(p, size)
            try:
                f.set_variation_by_axes([wght])
            except Exception:
                pass
            return f
    return ImageFont.load_default()


# ---- world: metres east/north of the first point
lat0 = PTS[0]["lat"]
def to_m(lat, lon):
    return ((lon - PTS[0]["lon"]) * 111320 * math.cos(math.radians(lat0)), (lat - lat0) * 110540)

P = [to_m(p["lat"], p["lon"]) for p in PTS]
xs, ys = [p[0] for p in P], [p[1] for p in P]
span = max(max(xs) - min(xs), max(ys) - min(ys))
pad = span * 0.55
X0, X1, Y0, Y1 = min(xs) - pad, max(xs) + pad, min(ys) - pad * 1.6, max(ys) + pad * 1.6
SC = 4200 / (X1 - X0)                       # map canvas pixels per metre
MW, MH = int((X1 - X0) * SC), int((Y1 - Y0) * SC)
def to_px(x, y):
    return ((x - X0) * SC, (Y1 - y) * SC)

# ---- terrain canvas: fractal noise -> hillshade, dark teal
rng = np.random.default_rng(int(CFG.get("seed", 7)))
def noise(h, w, octaves=6):
    out = np.zeros((h, w), np.float32)
    for o in range(octaves):
        s = 2 ** o
        g = rng.standard_normal((4 * s + 2, 4 * s + 2)).astype(np.float32)
        img = Image.fromarray(g).resize((w, h), Image.BICUBIC)
        out += np.asarray(img) / (1.7 ** o)
    return out
sh, sw = MH // 4, MW // 4
elev = noise(sh, sw, 4)
yy, xx = np.mgrid[0:sh, 0:sw]
elev += 2.2 * (xx / sw) + 2.6 * (1 - yy / sh)          # hills rise to the north-east (towards the falls)
elev = (elev - elev.min()) / (elev.max() - elev.min())
gy, gx = np.gradient(elev * 60)
shade = np.clip(0.55 + (-gx * 0.7 + gy * 0.7) * 0.9, 0, 1)
base = np.stack([10 + 22 * elev, 40 + 62 * elev, 38 + 40 * elev], -1) * (0.40 + 0.85 * shade[..., None])
cont = (np.abs(((elev * 12) % 1) - 0.5) < 0.018).astype(np.float32)        # contour lines
base += cont[..., None] * np.array([25, 70, 75])
terrain = Image.fromarray(np.clip(base, 0, 255).astype(np.uint8)).resize((MW, MH), Image.BICUBIC)
d = ImageDraw.Draw(terrain)

# ---- optional OSM roads / rivers
if CFG.get("osm") and os.path.exists(CFG["osm"]):
    try:
        els = json.load(open(CFG["osm"]))["elements"]
    except Exception:
        els = []
    for e in els:
        t, g = e.get("tags", {}), e.get("geometry")
        if not g:
            continue
        pts = [to_px(*to_m(q["lat"], q["lon"])) for q in g]
        if t.get("waterway"):
            d.line(pts, fill=(60, 190, 230), width=10 if t["waterway"] == "river" else 4)
        elif t.get("highway") in ("motorway", "trunk", "primary"):
            d.line(pts, fill=(150, 170, 180), width=9)
        elif t.get("highway") in ("secondary", "tertiary"):
            d.line(pts, fill=(110, 130, 140), width=6)
        elif t.get("highway") in ("path", "footway", "track"):
            d.line(pts, fill=(90, 160, 150), width=3)
        else:
            d.line(pts, fill=(80, 100, 110), width=3)
terrain = terrain.filter(ImageFilter.GaussianBlur(1.2))

# ---- route: gentle curve per leg (quadratic bezier with a sideways bend)
def leg_points(a, b, bend=0.18, n=120):
    (ax, ay), (bx, by) = a, b
    mx, my = (ax + bx) / 2, (ay + by) / 2
    nx, ny = -(by - ay), bx - ax
    cx, cy = mx + nx * bend, my + ny * bend
    return [((1 - t) ** 2 * ax + 2 * (1 - t) * t * cx + t * t * bx, (1 - t) ** 2 * ay + 2 * (1 - t) * t * cy + t * t * by)
            for t in np.linspace(0, 1, n)]
LEGS = [leg_points(to_px(*P[i]), to_px(*P[i + 1]), 0.14 if i % 2 == 0 else -0.22) for i in range(len(P) - 1)]
PXP = [to_px(*p) for p in P]

# ---- timeline: hold 0.6 s, draw legs, hold at the end
t_draw0, t_draw1 = 0.6, DUR - 1.2
leg_len = [sum(math.dist(l[i], l[i + 1]) for i in range(len(l) - 1)) for l in LEGS]
tot_len = sum(leg_len)
def ease(x):
    return 0.5 - 0.5 * math.cos(math.pi * min(1, max(0, x)))

def route_at(prog):
    """points of the route drawn up to prog (0..1 of total length) and current head position"""
    want, done, drawn = prog * tot_len, 0.0, []
    for li, l in enumerate(LEGS):
        cur = [l[0]]
        for i in range(len(l) - 1):
            seg = math.dist(l[i], l[i + 1])
            if done + seg >= want:
                f = (want - done) / seg if seg else 0
                head = (l[i][0] + (l[i + 1][0] - l[i][0]) * f, l[i][1] + (l[i + 1][1] - l[i][1]) * f)
                cur.append(head); drawn.append((li, cur)); return drawn, head
            done += seg; cur.append(l[i + 1])
        drawn.append((li, cur))
    return drawn, LEGS[-1][-1]

def camera(t, prog, head):
    """centre + zoom: start wide on the first point, follow the head, end close on the destination"""
    allx, ally = [p[0] for p in PXP], [p[1] for p in PXP]
    wide_c = ((min(allx) + max(allx)) / 2, (min(ally) + max(ally)) / 2)
    wide_z = min(W / (max(allx) - min(allx) + 900), H / (max(ally) - min(ally) + 1400))
    k = ease(t / 0.9) if t < 0.9 else 1.0
    if t < t_draw0:
        c, z = PXP[0], wide_z * 1.9
    else:
        c = (head[0] * 0.65 + wide_c[0] * 0.35, head[1] * 0.65 + wide_c[1] * 0.35)
        z = wide_z * 1.45
    end = ease((t - t_draw1) / 1.0) if t > t_draw1 else 0
    c = (c[0] * (1 - end) + PXP[-1][0] * end, c[1] * (1 - end) + PXP[-1][1] * end)
    z = z * (1 - end) + wide_z * 2.4 * end
    return c, z * (0.92 + 0.08 * k)

work = os.path.splitext(OUT)[0] + "_frames"
os.makedirs(work, exist_ok=True)
F_BIG, F_SUB, F_TITLE = font(58, 800), font(36, 600), font(72, 800)
nf = int(DUR * FPS)
reach = [0.0] + [sum(leg_len[:i + 1]) / tot_len for i in range(len(LEGS))]   # progress at which each pin is reached
for fi in range(nf):
    t = fi / FPS
    prog = ease((t - t_draw0) / (t_draw1 - t_draw0))
    drawn, head = route_at(prog)
    (cx, cy), z = camera(t, prog, head)
    cw, ch = W / z, H / z
    box = (cx - cw / 2, cy - ch / 2, cx + cw / 2, cy + ch / 2)
    fr = terrain.crop(tuple(int(v) for v in box)).resize((W, H), Image.BICUBIC).convert("RGBA")
    tr = lambda p: ((p[0] - box[0]) * z, (p[1] - box[1]) * z)
    glow = Image.new("RGBA", (W, H), (0, 0, 0, 0)); g = ImageDraw.Draw(glow)
    top = Image.new("RGBA", (W, H), (0, 0, 0, 0)); o = ImageDraw.Draw(top)
    for li, pts in drawn:
        q = [tr(p) for p in pts]
        if len(q) < 2:
            continue
        g.line(q, fill=BLUE + (230,), width=34)
        if SEGS[li] == "dash":
            acc = 0.0
            for i in range(len(q) - 1):
                seg = math.dist(q[i], q[i + 1])
                if int(acc / 26) % 2 == 0:
                    o.line([q[i], q[i + 1]], fill=WHITE + (255,), width=8)
                acc += seg
        else:
            o.line(q, fill=CYAN + (255,), width=11)
    hx, hy = tr(head)
    g.ellipse([hx - 26, hy - 26, hx + 26, hy + 26], fill=CYAN + (220,))
    o.ellipse([hx - 9, hy - 9, hx + 9, hy + 9], fill=WHITE + (255,))
    for i, pp in enumerate(PXP):
        if prog + 1e-6 < reach[i]:
            continue
        px, py = tr(pp)
        since = max(0.0, t - (t_draw0 + (t_draw1 - t_draw0) * reach[i]) if i else t)
        for r in range(3):                                   # ripple rings
            ph = (since * 0.9 + r / 3) % 1
            rad = 20 + ph * 110
            o.ellipse([px - rad, py - rad, px + rad, py + rad], outline=CYAN + (int(200 * (1 - ph)),), width=4)
        o.ellipse([px - 20, py - 20, px + 20, py + 20], fill=(255, 255, 255, 255), outline=BLUE + (255,), width=6)
        a = int(255 * min(1, since / 0.35)) if i else 255
        name, sub = PTS[i]["name"], PTS[i].get("sub", "")
        right = px + 34 + max(F_BIG.getlength(name), F_SUB.getlength(sub) if sub else 0) < W - 30
        lx = px + 34 if right else px - 34 - F_BIG.getlength(name)
        o.text((lx, py - 50), name, font=F_BIG, fill=WHITE + (a,), stroke_width=4, stroke_fill=(0, 0, 0, int(a * 0.7)))
        if sub:
            sx = px + 34 if right else px - 34 - F_SUB.getlength(sub)
            o.text((sx, py + 16), sub, font=F_SUB, fill=CYAN + (a,), stroke_width=3, stroke_fill=(0, 0, 0, int(a * 0.7)))
    fr.alpha_composite(glow.filter(ImageFilter.GaussianBlur(14)))
    fr.alpha_composite(top)
    if CFG.get("title"):
        ta = int(255 * min(1, t / 0.5))
        tw = F_TITLE.getlength(CFG["title"])
        ImageDraw.Draw(fr).text(((W - tw) / 2, 230), CFG["title"], font=F_TITLE, fill=(255, 214, 0, ta),
                                stroke_width=5, stroke_fill=(0, 0, 0, int(ta * 0.75)))
    if CFG.get("credit"):
        ImageDraw.Draw(fr).text((24, H - 54), CFG["credit"], font=font(22, 500), fill=(220, 230, 235, 170))
    vig = Image.new("L", (W, H), 0)                         # soft vignette
    ImageDraw.Draw(vig).ellipse([-W * 0.35, -H * 0.2, W * 1.35, H * 1.2], fill=255)
    vig = vig.filter(ImageFilter.GaussianBlur(160))
    dark = Image.new("RGBA", (W, H), (0, 0, 0, 255)); dark.putalpha(vig.point(lambda v: int((255 - v) * 0.75)))
    fr.alpha_composite(dark)
    fr.convert("RGB").save(f"{work}/f{fi:04d}.jpg", quality=92)
subprocess.run(["ffmpeg", "-v", "error", "-y", "-framerate", str(FPS), "-i", f"{work}/f%04d.jpg",
                "-f", "lavfi", "-t", f"{DUR:.3f}", "-i", "anullsrc=r=48000:cl=stereo",
                "-c:v", "libx264", "-preset", "medium", "-crf", "16", "-pix_fmt", "yuv420p", "-c:a", "aac", "-shortest", OUT], check=True)
print("done", OUT, DUR, "s")
