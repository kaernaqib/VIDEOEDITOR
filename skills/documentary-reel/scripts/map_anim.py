#!/usr/bin/env python3
"""Peta 3D animasi (gaya peta dokumentari: navy gelap, rabung bercahaya cyan, garisan laluan dilukis, label ditaip).

Ketinggian: AWS Terrain Tiles (terrarium). Garisan: fail geo dari geo_make.py (GPX / OpenStreetMap).
render_map(spec, nframes, out, work) ; spec:
  cam:    [[t, lat, lon, jarak_m, yaw_deg, pitch_deg], ...]   yaw 0 = pandang utara, pitch 90 = tepat dari atas
  lines:  [{"path": nama garisan dalam fail geo, "t0":, "t1":, "color": "cyan|gold|dash"}]
  labels: [{"at": [lat, lon], "text":, "sub":, "t":, "side": "r|l|t", "dot": true, "size": 46}]
"""
import io, json, math, os, subprocess, sys, urllib.request
import numpy as np, cv2
from numba import njit, prange
from PIL import Image, ImageDraw, ImageFont

W, H, FPS = 1080, 1920, 30
HERE = os.path.dirname(os.path.abspath(__file__))
CACHE = os.environ.get("GEO_CACHE", os.path.expanduser("~/.cache/doku_geo"))
LAT0 = LON0 = 0.0                              # asal koordinat ("origin" dalam fail geo)
BOX = (0, 0, 0, 0)                             # lat0 lon0 lat1 lon1 ("box")
ELEV = (0.0, 1000.0)                           # julat tinggi untuk warna ("tinggi")
EX = 1.7                                       # besarkan ketinggian
FOV = 38.0
CY, GOLD = (120, 225, 255), (255, 205, 90)
FONT_URL = "https://raw.githubusercontent.com/google/fonts/main/ofl/kronaone/KronaOne-Regular.ttf"


def xy(lat, lon):
    return (np.asarray(lon) - LON0) * 110980.0, (np.asarray(lat) - LAT0) * 110570.0


def setup(path):
    global LAT0, LON0, BOX, ELEV
    g = json.load(open(path, encoding="utf-8"))
    LAT0, LON0 = g["origin"]; BOX = tuple(g["box"]); ELEV = tuple(map(float, g["tinggi"]))
    return g


def fetch(url, path):
    if not os.path.exists(path):
        os.makedirs(os.path.dirname(path), exist_ok=True)
        b = urllib.request.urlopen(url, timeout=60).read()
        open(path, "wb").write(b)
    return path


class Terrain:
    def __init__(self, z=14, n=1500):
        t = lambda la, lo: ((lo + 180) / 360 * 2**z,
                            (1 - math.asinh(math.tan(math.radians(la))) / math.pi) / 2 * 2**z)
        x0, y1 = t(BOX[0], BOX[1]); x1, y0 = t(BOX[2], BOX[3])
        X0, X1, Y0, Y1 = int(x0), int(x1), int(y0), int(y1)
        big = np.zeros(((Y1 - Y0 + 1) * 256, (X1 - X0 + 1) * 256), np.float32)
        for X in range(X0, X1 + 1):
            for Y in range(Y0, Y1 + 1):
                p = fetch(f"https://s3.amazonaws.com/elevation-tiles-prod/terrarium/{z}/{X}/{Y}.png",
                          os.path.join(CACHE, f"{z}_{X}_{Y}.png"))
                a = np.asarray(Image.open(p).convert("RGB")).astype(np.float32)
                big[(Y - Y0) * 256:(Y - Y0 + 1) * 256, (X - X0) * 256:(X - X0 + 1) * 256] = a[..., 0] * 256 + a[..., 1] + a[..., 2] / 256 - 32768
        big = cv2.GaussianBlur(big, (0, 0), 4.0)
        self.n = n
        la = np.linspace(BOX[0], BOX[2], n); lo = np.linspace(BOX[1], BOX[3], n)
        gx = np.array([(t(0, v)[0] - X0) * 256 for v in lo], np.float32)
        gy = np.array([(t(v, 0)[1] - Y0) * 256 for v in la], np.float32)
        MX, MY = np.meshgrid(gx, gy)
        self.z = cv2.remap(big, MX, MY, cv2.INTER_CUBIC)
        self.x, self.y = xy(la, lo)[0], xy(la, lo)[1]
        self.tex = self.texture()

    def at(self, lat, lon):
        u = (np.asarray(lon, np.float32) - BOX[1]) / (BOX[3] - BOX[1]) * (self.n - 1)
        v = (np.asarray(lat, np.float32) - BOX[0]) / (BOX[2] - BOX[0]) * (self.n - 1)
        return cv2.remap(self.z, np.atleast_1d(u).astype(np.float32), np.atleast_1d(v).astype(np.float32), cv2.INTER_LINEAR).ravel()

    def texture(self, S=4500):
        z = cv2.GaussianBlur(cv2.resize(self.z, (S, S), interpolation=cv2.INTER_CUBIC), (0, 0), 3.0)
        px = (self.x[-1] - self.x[0]) / S
        dzx = cv2.Sobel(z, cv2.CV_32F, 1, 0, scale=1 / 8) / px * EX
        dzy = cv2.Sobel(z, cv2.CV_32F, 0, 1, scale=1 / 8) / px * EX
        nn = 1 / np.sqrt(dzx**2 + dzy**2 + 1)
        L = np.array([-0.62, 0.45, 0.64]); L /= np.linalg.norm(L)
        sh = np.clip((-dzx * L[0] - dzy * L[1] + L[2]) * nn, 0, 1)
        # rabung = lebih tinggi dari purata sekeliling: ini yang "bercahaya" macam pulau dalam rujukan
        small = cv2.resize(z, (750, 750), interpolation=cv2.INTER_AREA)
        ridge = np.clip((z - cv2.resize(cv2.GaussianBlur(small, (0, 0), 16), (S, S))) / 110, -1, 1)
        h = np.clip((z - ELEV[0]) / (ELEV[1] - ELEV[0]), 0, 1)
        g = np.clip(h**2.0 * (0.55 + 0.75 * np.clip(ridge, 0, 1)) + 0.10 * np.clip(ridge, 0, 1), 0, 1) * (0.25 + 1.05 * sh)
        lo, mid, hi = (np.array(c, np.float32) for c in ((5, 13, 40), (16, 96, 128), (150, 238, 240)))
        g = np.clip(g, 0, 1)[..., None]
        c = np.where(g < 0.45, lo + (mid - lo) * (g / 0.45), mid + (hi - mid) * ((g - 0.45) / 0.55))
        c *= (0.55 + 0.6 * sh)[..., None]
        for step, w, a in ((50, 0.9, 0.10), (250, 1.3, 0.22)):      # garisan kontur
            f = np.abs((z / step + 0.5) % 1 - 0.5) * step
            gr = np.sqrt(dzx**2 + dzy**2) / EX * px + 1e-3
            k = np.clip(w - f / gr, 0, 1)[..., None] * a
            c = c * (1 - k) + np.array((110, 215, 240), np.float32) * k
        return np.clip(c, 0, 255).astype(np.uint8)


@njit(parallel=True, fastmath=True, cache=True)
def raster(sx, sy, sd, W, H):
    """z-buffer mesh; pulang inverse-depth + koordinat grid (u,v). Dibahagi ikut jalur mendatar supaya selari."""
    n, m = sx.shape
    zb = np.zeros((H, W), np.float32); U = np.full((H, W), -1.0, np.float32); V = np.full((H, W), -1.0, np.float32)
    B = 16
    for b in prange(B):
        y0b, y1b = b * H // B, (b + 1) * H // B
        for i in range(n - 1):
            for j in range(m - 1):
                if sd[i, j] <= 0 or sd[i + 1, j] <= 0 or sd[i, j + 1] <= 0 or sd[i + 1, j + 1] <= 0: continue
                for k in range(2):
                    if k == 0: ia, ja, ib, jb, ic, jc = i, j, i, j + 1, i + 1, j
                    else: ia, ja, ib, jb, ic, jc = i + 1, j + 1, i + 1, j, i, j + 1
                    ax, ay, bx, by, cx, cy = sx[ia, ja], sy[ia, ja], sx[ib, jb], sy[ib, jb], sx[ic, jc], sy[ic, jc]
                    ymin = max(y0b, int(math.ceil(min(ay, by, cy)))); ymax = min(y1b - 1, int(math.floor(max(ay, by, cy))))
                    if ymin > ymax: continue
                    xmin = max(0, int(math.ceil(min(ax, bx, cx)))); xmax = min(W - 1, int(math.floor(max(ax, bx, cx))))
                    if xmin > xmax: continue
                    ar = (bx - ax) * (cy - ay) - (by - ay) * (cx - ax)
                    if abs(ar) < 1e-9: continue
                    wa, wb, wc = sd[ia, ja], sd[ib, jb], sd[ic, jc]
                    for y in range(ymin, ymax + 1):
                        for x in range(xmin, xmax + 1):
                            l1 = ((x - ax) * (cy - ay) - (y - ay) * (cx - ax)) / ar
                            l2 = ((bx - ax) * (y - ay) - (by - ay) * (x - ax)) / ar
                            l0 = 1 - l1 - l2
                            if l0 < -1e-5 or l1 < -1e-5 or l2 < -1e-5: continue
                            q = l0 * wa + l1 * wb + l2 * wc
                            if q > zb[y, x]:
                                zb[y, x] = q
                                U[y, x] = (l0 * ja * wa + l1 * jb * wb + l2 * jc * wc) / q
                                V[y, x] = (l0 * ia * wa + l1 * ib * wb + l2 * ic * wc) / q
    return zb, U, V


class Cam:
    def __init__(self, tx, ty, tz, dist, yaw, pitch):
        a, p = math.radians(yaw), math.radians(pitch)
        f = np.array([math.sin(a) * math.cos(p), math.cos(a) * math.cos(p), -math.sin(p)])
        r = np.array([math.cos(a), -math.sin(a), 0.0])
        u = np.cross(r, f)
        self.R = np.stack([r, u, f]); self.o = np.array([tx, ty, tz]) - f * dist
        self.f = (H / 2) / math.tan(math.radians(FOV / 2)); self.dist = dist

    def __call__(self, x, y, z):
        d = [np.asarray(x) - self.o[0], np.asarray(y) - self.o[1], np.asarray(z) - self.o[2]]
        a, b, c = (sum(self.R[i, k] * d[k] for k in range(3)) for i in range(3))
        iz = np.where(c > 50, 1 / np.maximum(c, 50), 0)
        # pusat sedikit ke atas supaya subject tak duduk belakang sari kata
        return (W / 2 + a * iz * self.f).astype(np.float32), (H * 0.42 - b * iz * self.f).astype(np.float32), iz.astype(np.float32)


def ease(p):
    p = min(1.0, max(0.0, p)); return p * p * p * (p * (6 * p - 15) + 10)


def cam_at(keys, t):
    ks = [np.array(k, float) for k in keys]
    if t <= ks[0][0]: return ks[0][1:]
    for a, b in zip(ks, ks[1:]):
        if t <= b[0]:
            e = ease((t - a[0]) / (b[0] - a[0])); v = a[1:] + (b[1:] - a[1:]) * e
            v[2] = math.exp(math.log(a[3]) + (math.log(b[3]) - math.log(a[3])) * e)
            return v
    return ks[-1][1:]


def densify(P, step=12.0):
    x, y = xy(P[:, 0], P[:, 1]); d = np.r_[0, np.cumsum(np.hypot(np.diff(x), np.diff(y)))]
    s = np.arange(0, d[-1], step)
    return np.stack([np.interp(s, d, P[:, 0]), np.interp(s, d, P[:, 1])], 1), s


def font(sz):
    return ImageFont.truetype(fetch(FONT_URL, os.path.join(CACHE, "KronaOne.ttf")), sz)


def add_glow(img, layer, sig, k):
    s = cv2.resize(layer, (W // 4, H // 4), interpolation=cv2.INTER_AREA)
    s = cv2.resize(cv2.GaussianBlur(s, (0, 0), sig / 4), (W, H))
    img += s * k


def render_map(spec, nf, out, frames=None):
    geo = setup(spec["geo"]); T = Terrain()
    X, Y = np.meshgrid(T.x, T.y); Z = T.z * EX
    paths = {}
    for k, v in geo["lines"].items():
        P = np.array(v, float); P = P[(P[:, 0] > BOX[0]) & (P[:, 0] < BOX[2]) & (P[:, 1] > BOX[1]) & (P[:, 1] < BOX[3])]
        paths[k] = densify(P)[0]
    zs = {k: T.at(p[:, 0], p[:, 1]) for k, p in paths.items()}
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    vig = np.clip(1.12 - 0.62 * np.hypot((xx - W / 2) / W, (yy - H * 0.42) / H) ** 1.6 * 1.9, 0.25, 1)[..., None]
    foc = cv2.GaussianBlur(np.clip((np.abs(yy - H * 0.42) / H - 0.24) / 0.22, 0, 1), (0, 0), 20)[..., None]
    fog = np.array((7, 14, 38), np.float32)
    pr = None
    if out:
        pr = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS),
                               "-i", "-", "-f", "lavfi", "-i", "anullsrc=r=48000:cl=stereo", "-af", f"atrim=end_sample={round(nf / FPS * 48000)}",
                               "-frames:v", str(nf), "-c:v", "libx264", "-preset", "fast", "-crf", "16", "-pix_fmt", "yuv420p", "-c:a", "pcm_s16le", out],
                              stdin=subprocess.PIPE)
    got = []
    rng = np.random.default_rng(1); grain = rng.normal(0, 2.2, (H + 64, W + 64, 1)).astype(np.float32)
    for fi in (range(nf) if frames is None else frames):
        t = fi / FPS
        la, lo, dist, yaw, pitch = cam_at(spec["cam"], t)
        yaw += 0.7 * t; tx, ty = xy(la, lo)
        C = Cam(float(tx), float(ty), float(T.at(la, lo)[0]) * EX, dist, yaw, pitch)
        sx, sy, sd = C(X, Y, Z)
        zb, U, V = raster(sx, sy, sd, W, H)
        k = T.tex.shape[0] / T.n
        img = cv2.remap(T.tex, U * k, V * k, cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=(7, 14, 38)).astype(np.float32)
        dep = np.where(zb > 0, 1 / np.maximum(zb, 1e-9), 1e9)
        fo = np.clip((dep / dist - 1.15) / 1.5, 0, 1)[..., None] ** 0.8
        img = img * (1 - fo) + fog * fo
        bl = cv2.resize(cv2.GaussianBlur(cv2.resize(img, (W // 2, H // 2), interpolation=cv2.INTER_AREA), (0, 0), 5), (W, H))
        img = img * (1 - foc) + bl * foc
        hi = np.clip(img - 105, 0, None); add_glow(img, hi, 26, 0.75)

        # garisan
        for ln in spec.get("lines", []):
            p = ease((t - ln["t0"]) / max(0.01, ln["t1"] - ln["t0"]))
            if p <= 0: continue
            P, zz = paths[ln["path"]], zs[ln["path"]]
            if "range" in ln:        # sebahagian laluan [mula, akhir] 0..1; mula > akhir = arah balik
                r0, r1 = ln["range"]; i0, i1 = sorted((round(r0 * len(P)), round(r1 * len(P))))
                P, zz = P[i0:i1], zz[i0:i1]
                if r0 > r1: P, zz = P[::-1], zz[::-1]
            n = max(2, int(len(P) * p)); x, y = xy(P[:n, 0], P[:n, 1])
            px, py, pd = C(x, y, (zz[:n] + 14) * EX)
            ix, iy = np.clip(px.astype(int), 0, W - 1), np.clip(py.astype(int), 0, H - 1)
            vis = (pd > 0) & (pd >= zb[iy, ix] * 0.985)
            lay = np.zeros((H, W, 3), np.float32)
            dash = ln.get("color") == "dash"
            col = {"gold": GOLD, "dash": (205, 225, 255)}.get(ln.get("color"), CY)
            wd = 3 if dash else ln.get("width", 7)
            q = np.stack([px, py], 1) * 8
            # potong putus-putus ikut panjang di skrin, bukan jarak bumi
            sl = np.r_[0, np.cumsum(np.hypot(np.diff(px), np.diff(py)))]
            for v, lum in ((vis, 1.0), (~vis, 0.22)):
                i = 0
                while i < n - 1:
                    if not v[i] or pd[i] <= 0: i += 1; continue
                    if dash and (sl[i] % 24) > 13: i += 1; continue
                    j = i + 1
                    while j < n - 1 and v[j] and not (dash and (sl[j] % 24) > 13): j += 1
                    cv2.polylines(lay, [q[i:j + 1].astype(np.int32)], False, [c * lum for c in col], wd, cv2.LINE_AA, 3)
                    i = j
            m = lay.max(2, keepdims=True) / 255
            if dash:
                img = img * (1 - m * 0.85) + lay * 0.85
            else:
                core = np.clip(lay + 45 * m, 0, 255)
                img = img * (1 - m) + core * m
                add_glow(img, lay, 9, 0.7); add_glow(img, lay, 34, 1.0)
                if p < 1:
                    h = np.zeros((H, W, 3), np.float32); cv2.circle(h, (int(px[-1]), int(py[-1])), 13, (255, 255, 255), -1, cv2.LINE_AA)
                    img = np.maximum(img, h); add_glow(img, h, 30, 1.6)

        # denyut + label
        lab = Image.new("RGBA", (W, H), (0, 0, 0, 0)); D = ImageDraw.Draw(lab)
        for L in spec.get("labels", []):
            a = t - L["t"]
            if a < 0: continue
            if "until" in L and t > L["until"]: continue
            x, y = xy(*L["at"]); s = C(x, y, (T.at(*L["at"])[0] + 14) * EX); X_, Y_ = float(s[0]), float(s[1])
            fade = min(1, a / 0.2) * (min(1, (L["until"] - t) / 0.25) if "until" in L else 1)
            if L.get("dot", True):
                pu = np.zeros((H, W, 3), np.float32); sq = max(0.35, math.sin(math.radians(pitch)))
                a1 = min(1, a / 0.45); r = 95 * (1 - (1 - a1) ** 3); al = max(0, 1 - max(0, a - 0.45) / 0.7)
                if al > 0:
                    cv2.ellipse(pu, (int(X_), int(Y_)), (int(r), int(r * sq)), 0, 0, 360, (24 * al, 88 * al, 135 * al), -1, cv2.LINE_AA)
                    cv2.ellipse(pu, (int(X_), int(Y_)), (int(r), int(r * sq)), 0, 0, 360, (90 * al, 210 * al, 255 * al), 3, cv2.LINE_AA)
                ph = (a % 1.8) / 1.8
                if a > 1.2: cv2.ellipse(pu, (int(X_), int(Y_)), (int(20 + 80 * ph), int((20 + 80 * ph) * sq)), 0, 0, 360, tuple(c * (1 - ph) * 0.8 for c in CY), 2, cv2.LINE_AA)
                img += pu; add_glow(img, pu, 20, 0.5)
                D.ellipse([X_ - 14, Y_ - 14, X_ + 14, Y_ + 14], fill=(6, 16, 40, int(255 * fade)), outline=(255, 255, 255, int(255 * fade)), width=4)
                D.ellipse([X_ - 5, Y_ - 5, X_ + 5, Y_ + 5], fill=(255, 255, 255, int(255 * fade)))
            f1 = font(L.get("size", 46)); f2 = font(int(L.get("size", 46) * 0.62))
            a2 = a - (0.2 if L.get("dot", True) else 0)
            txt = L["text"][:max(0, int(a2 * 26))]; sub = L.get("sub", "")
            if "count" in L:
                c0, c1, dur = L["count"]; v = round(c0 + (c1 - c0) * ease((a2 - 0.3) / dur)); sub = f"{v:,} m"
                if a2 < 0.3: sub = ""
            else: sub = sub[:max(0, int((a2 - 0.35) * 26))]
            w = max(D.textlength(L["text"], f1), D.textlength(sub, f2)); side = L.get("side", "r"); hh = L.get("size", 46)
            bx, by = {"r": (X_ + 34, Y_ - hh * 0.75), "l": (X_ - 34 - w, Y_ - hh * 0.75), "t": (X_ - w / 2, Y_ - 2.6 * hh - 14), "c": (X_ - w / 2, Y_), "b": (X_ - w / 2, Y_ + 40)}[side]
            by += L.get("off", 0)
            if L.get("dot", True) or L.get("clamp"): bx = min(max(bx, 40), W - 40 - w)
            o = int(255 * fade * L.get("alpha", 1))
            for s_, f_, y_, c_ in ((txt, f1, by, tuple(L.get("color", (255, 255, 255)))), (sub, f2, by + hh * 1.32, GOLD)):
                if s_: D.text((bx, y_), s_, font=f_, fill=(*c_, o), stroke_width=3, stroke_fill=(4, 10, 28, int(o * 0.75)))
        A = np.asarray(lab).astype(np.float32); al = A[..., 3:] / 255
        img *= vig
        g = A[..., :3] * al; add_glow(img, g, 14, 0.35)
        img = img * (1 - al) + g
        ox, oy = rng.integers(0, 64, 2); img += grain[oy:oy + H, ox:ox + W]
        if spec.get("fade_in", True) and t < 0.25: img = img * (t / 0.25) + (1 - t / 0.25) * np.array((190, 225, 255), np.float32)
        fr = np.clip(img, 0, 255).astype(np.uint8)
        if pr: pr.stdin.write(fr.tobytes())
        else: got.append(fr)
    if pr:
        pr.stdin.close()
        if pr.wait(): raise SystemExit("ffmpeg peta gagal")
    return got


if __name__ == "__main__":      # semakan: map_anim.py plan.json part beat out.jpg t1 t2 ...
    plan = json.load(open(sys.argv[1])); b = next(p for p in plan["parts"] if str(p["id"]) == sys.argv[2])["beats"][int(sys.argv[3])]
    b["map"]["geo"] = os.path.join(os.path.dirname(os.path.abspath(sys.argv[1])), plan["geo"])
    fr = render_map(b["map"], 0, None, [int(float(t) * FPS) for t in sys.argv[5:]])
    Image.fromarray(np.hstack(fr)).resize((540 * len(fr), 960)).save(sys.argv[4], quality=88)
