"""Reel "reveal" gaya giuliogroebert: mula tunduk (tanah / kaki), kamera naik perlahan, nampak pemandangan + langit dramatik.
Satu shot, teks kecil, 10-15 s. usage: reveal.py plan.json <id> <footage> <out.mp4> [--still 0.1,0.5,0.95 out.png]
plan: {"<id>": {file,s,e,step,horizon,z0,z1,tilt,text,text_t,frames,slow(1=regang optical flow | pan=homografi),intro:{file,s,e,x,horizon,mode:whip|dissolve},sky,music (preset | fail audio),seed}}  step = ambil setiap frame ke-n (60fps, step 1 = 0.5x)."""
import json, os, re, subprocess, sys, tempfile
from concurrent.futures import ProcessPoolExecutor
import cv2, numpy as np
from PIL import Image, ImageDraw, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
FONTS = os.path.join(HERE, "../../../assets/fonts")
W, H, FPS = 1080, 1920, 30
LW = np.array([.2126, .7152, .0722], np.float32)
cv2.setNumThreads(1)
ss = lambda x, a, b: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))


def read(src, s, e, fx=.5, fps=""):
    trc = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=color_transfer", "-of", "csv=p=0", src], capture_output=True, text=True).stdout
    pre = "scale=in_color_matrix=bt2020:out_color_matrix=bt709,format=yuv420p," if "b67" in trc else ""
    p = subprocess.run(["ffmpeg", "-v", "error", "-ss", str(s), "-t", str(e - s), "-i", src, "-an", "-vf",
                        pre + fps + f"scale={W}:{H}:force_original_aspect_ratio=increase:flags=lanczos,crop={W}:{H}:(iw-ow)*{fx}:0", "-pix_fmt", "rgb24", "-f", "rawvideo", "-"], capture_output=True).stdout
    return np.frombuffer(p, np.uint8).reshape(-1, H, W, 3)


def _mid(a):
    A, B, ts = a; g = [cv2.resize(cv2.cvtColor(x, cv2.COLOR_RGB2GRAY), (W // 2, H // 2), interpolation=cv2.INTER_AREA) for x in (A, B)]
    d = cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM); up = lambda q: cv2.resize(cv2.GaussianBlur(q, (0, 0), 2), (W, H)) * 2
    F, K = up(d.calc(g[0], g[1], None)), up(d.calc(g[1], g[0], None)); yy, xx = np.mgrid[0:H, 0:W].astype(np.float32); o = []
    for t in ts:
        if t < .02: o.append(A); continue
        p = cv2.remap(A, xx - t * F[..., 0], yy - t * F[..., 1], cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
        q = cv2.remap(B, xx - (1 - t) * K[..., 0], yy - (1 - t) * K[..., 1], cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
        o.append(cv2.addWeighted(p, 1 - t, q, t, 0))
    return o


def _midH(a):
    """pan kamera sahaja: homografi, garis lurus (pagar, lantai) kekal lurus"""
    A, B, ts = a; g = [cv2.cvtColor(x, cv2.COLOR_RGB2GRAY) for x in (A, B)]
    p = cv2.goodFeaturesToTrack(g[0], 1200, .005, 14); q, st, _ = cv2.calcOpticalFlowPyrLK(g[0], g[1], p, None, winSize=(31, 31), maxLevel=5)
    b, s2, _ = cv2.calcOpticalFlowPyrLK(g[1], g[0], q, None, winSize=(31, 31), maxLevel=5); ok = (st.ravel() == 1) & (np.abs(b - p).max((1, 2)) < 1)
    M, _ = cv2.findHomography(p[ok], q[ok], cv2.RANSAC, 2.0); I3 = np.eye(3); o = []
    for t in ts:
        Mt = I3 + (M - I3) * t; k = dict(flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
        o.append(cv2.addWeighted(cv2.warpPerspective(A, Mt, (W, H), **k), 1 - t, cv2.warpPerspective(B, Mt @ np.linalg.inv(M), (W, H), **k), t, 0))
    return o


def slowmo(fr, n, fn=_mid):
    """regangkan klip pendek jadi n frame (optical flow dua arah)"""
    p = np.linspace(0, len(fr) - 1.001, n); i = p.astype(int)
    J = [(fr[k], fr[k + 1], [float(x - k) for x in p[i == k]]) for k in range(len(fr) - 1) if (i == k).any()]
    with ProcessPoolExecutor(4) as ex: return np.stack([x for c in ex.map(fn, J) for x in c])


def stab(fr, horizon, sig=22):
    """gegaran sahaja (y + putaran, x sikit): ikut titik jauh di sekitar kaki langit, gerakan perlahan dikekalkan"""
    k = 3; g = [cv2.resize(cv2.cvtColor(f, cv2.COLOR_RGB2GRAY), (W // k, H // k), interpolation=cv2.INTER_AREA) for f in fr]
    m = np.zeros_like(g[0]); h = int(horizon * H / k); m[max(0, h - 60):h + 60] = 255; path = [np.zeros(3)]
    for a, b in zip(g, g[1:]):
        p = cv2.goodFeaturesToTrack(a, 250, .01, 6, mask=m); d = np.zeros(3)
        if p is not None and len(p) > 12:
            q, st, _ = cv2.calcOpticalFlowPyrLK(a, b, p, None, winSize=(21, 21)); ok = st.ravel() == 1
            M, _ = cv2.estimateAffinePartial2D(p[ok], q[ok], ransacReprojThreshold=1.5) if ok.sum() > 10 else (None, 0)
            if M is not None:
                c = M @ np.array([W / k / 2, h, 1]); d = np.array([(c[0] - W / k / 2) * k, (c[1] - h) * k, np.arctan2(M[1, 0], M[0, 0])])
        path.append(path[-1] + d)
    path = np.array(path); n = len(path); x = np.arange(-3 * sig, 3 * sig + 1); w = np.exp(-x ** 2 / 2 / sig ** 2); w /= w.sum()
    P = np.pad(path, ((3 * sig, 3 * sig), (0, 0)), mode="reflect", reflect_type="odd")
    off = np.stack([np.convolve(P[:, i], w, "valid") for i in range(3)], 1)[:n] - path
    return np.clip(off, [-15, -60, -.025], [15, 60, .025])


def grade(f, hz, sky):
    H, W = f.shape[:2]; sky, leaf = sky if isinstance(sky, (list, tuple)) else (sky, 1)   # [kuat langit, gelapkan dahan 0/1]
    x = f.astype(np.float32) / 255; L = x @ LW; mx, mn = x.max(2), x.min(2); s = (mx - mn) / np.maximum(mx, 1e-3)
    yy = (np.arange(H, dtype=np.float32) / H)[:, None]
    m = ss(L, .50, .72) * (1 - ss(s, .16, .34)) * (1 - ss(yy, hz - .01, hz + .05))
    sm = cv2.resize(L * m, (W // 8, H // 8), interpolation=cv2.INTER_AREA); ms = cv2.resize(m, (W // 8, H // 8), interpolation=cv2.INTER_AREA)
    base = cv2.GaussianBlur(sm, (0, 0), 16) / np.maximum(cv2.GaussianBlur(ms, (0, 0), 16), 1e-3); base = cv2.resize(base, (W, H))
    det = np.clip(L - base, -.22, .22); t = np.clip(yy / hz, 0, 1)
    S = np.clip((.46 + .38 * t ** 1.8) + det * 2.4, .16, .98)
    tint = np.stack([.80 + .20 * t ** 2 + 0 * L, .96 + .04 * t ** 2 + 0 * L, 1.15 - .13 * t ** 2 + 0 * L], 2)
    hi = ss(S, .62, .92)[..., None]; skyc = S[..., None] * (tint * (1 - hi) + np.array([1.01, 1, .985], np.float32) * hi)
    # tanah: kontras, hijau ke kuning keemasan pada bahagian terang, bayang sejuk
    G = np.interp(L, [0, .1, .25, .45, .65, .85, 1], [0, .055, .185, .42, .67, .86, .97]).astype(np.float32)
    y = x * (G / np.maximum(L, 1e-3))[..., None]; Y = (y @ LW)[..., None]; y = Y + (y - Y) * 1.03
    y = y * (1 - .62 * leaf * min(1, sky * 1.2) * (1 - ss(yy, hz - .16, hz - .03)) * ss(L, .10, .30) * (1 - ss(s, .30, .5)))[..., None]   # daun/dahan depan langit jadi siluet
    gr = (ss(x[..., 1] - np.maximum(x[..., 0], x[..., 2]), .0, .07))[..., None]; w = ss(L, .30, .60)[..., None]
    y = y * (1 + gr * (w * np.array([.07, -.03, -.08], np.float32) + (1 - w) * np.array([-.05, -.05, .02], np.float32)))
    y = y * (1 + (1 - ss(L, .05, .30))[..., None] * np.array([-.05, 0, .06], np.float32))
    m3 = cv2.GaussianBlur(m, (0, 0), 1.0)[..., None] * sky
    o = y * (1 - m3) + skyc * m3
    if sky == 0: o = o * (1 - .30 * (1 - ss(yy, .05, .45)) * ss(L, .45, .95))[..., None]   # dalam hutan: turunkan cahaya putih di atas
    if sky == 0:      # buang rona ungu pada tanah & cahaya celah daun (baju tepu tak disentuh)
        mg = np.clip(np.minimum(o[..., 0], o[..., 2]) - o[..., 1], 0, None) * (1 - ss(s, .30, .50)); o = o - mg[..., None] * np.array([.75, 0, 1.0], np.float32)
    return np.clip(o, 0, 1)


def still_photo(path, hz, sky, x):
    from PIL import ImageOps
    im = ImageOps.fit(ImageOps.exif_transpose(Image.open(path)).convert("RGB"), (2 * W, 2 * H), Image.LANCZOS, centering=(x, .5))
    fd = tempfile.mkdtemp() + "/s.npy"; np.save(fd, grade(np.asarray(im), hz, sky).astype(np.float32)); return fd


def text_layer(txt):
    """teks kecil putih; emoji di hujung (jika ada) dilukis warna guna Noto Color Emoji"""
    m = re.match(r"^(.*?)\s*([\u2600-\u27bf\U0001f000-\U0001faff][\ufe0f\u200d\u2600-\u27bf\U0001f000-\U0001faff]*)?$", txt); t, emo = m.group(1), m.group(2)
    im = Image.new("RGBA", (W, 160), (255, 255, 255, 0)); d = ImageDraw.Draw(im); f = ImageFont.truetype(f"{FONTS}/Montserrat-VF.ttf", 46); f.set_variation_by_axes([500])
    w = d.textlength(t, font=f); e = None
    if emo:
        g = ImageFont.truetype("/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf", 109); e = Image.new("RGBA", (400, 180)); ImageDraw.Draw(e).text((20, 20), emo, font=g, embedded_color=True)
        e = e.crop(e.getbbox()); e = e.resize((round(e.width * 50 / e.height), 50), Image.LANCZOS)
    x = (W - w - (e.width + 16 if e else 0)) / 2; d.text((x, 80), t, font=f, fill=(255, 255, 255, 255), anchor="lm")
    if e: im.alpha_composite(e, (round(x + w + 16), 56))
    a = np.asarray(im).astype(np.float32) / 255; al = a[..., 3]; sh = np.clip(cv2.GaussianBlur(al, (0, 0), 9) * .75 + cv2.GaussianBlur(al, (0, 0), 26) * .9, 0, .62)
    return a[..., :3], al, sh


def work(a):
    if isinstance(a, list):
        k = a[2]; return (work(a[0]) * (1 - k) + work(a[1]) * k + .5).astype(np.uint8)
    f, mode, z, cy, off, hz, sky, ta, lay, blur, vig = a
    if isinstance(f, str): x = np.load(f, mmap_mode='r'); x = np.asarray(x)
    else: x = grade(f, hz, sky)
    k0 = x.shape[0] / H
    ch = H / z; cw = W / z; k = z
    M = np.array([[k, 0, W / 2 - k * W / 2], [0, k, H / 2 - k * cy]], np.float32)
    if off is not None:
        c, s = np.cos(off[2]), np.sin(off[2]); A = np.eye(3); A[:2] = [[c, -s, W / 2 - c * W / 2 + s * hz * H + off[0]], [s, c, hz * H - s * W / 2 - c * hz * H + off[1]]]
        M = (np.vstack([M, [0, 0, 1]]) @ A)[:2]
    M = M @ np.diag([1 / k0, 1 / k0, 1])
    o = cv2.warpAffine(x, M.astype(np.float32), (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT)
    if blur > 2: o = cv2.blur(o, (1, int(blur) | 1))
    else: o = o + (o - cv2.GaussianBlur(o, (0, 0), 1.4)) * (.30 if mode else 0)
    o = np.clip(o, 0, 1) * vig
    if ta > 0:
        col, t, sh = lay; r = slice(int(.182 * H) - 80, int(.182 * H) + 80); o[r] *= 1 - (sh * ta)[..., None]; o[r] = o[r] * (1 - (t * ta)[..., None]) + col * (t * ta)[..., None]
    return (np.clip(o, 0, 1) * 255 + .5).astype(np.uint8)


def main():
    plan, i, src, out = sys.argv[1:5]; P = json.load(open(plan))[i]; still = sys.argv[sys.argv.index("--still") + 1] if "--still" in sys.argv else None
    hz = P["horizon"]; n = P.get("frames")
    if P["file"].endswith("jpg"):      # gambar: gred sekali pada 2x, kamera maya sahaja
        A = [still_photo(f"{src}/{P['file']}", hz, P.get("sky", 1.0), P.get("x", .5))] * n; off = [None] * n
    else:
        A = read(f"{src}/{P['file']}", P["s"], P["e"])[::P.get("step", 1)]
        if P.get("slow"): A = slowmo(A, n, _midH if P["slow"] == "pan" else _mid)
        n = min(n or len(A), len(A)); A = A[:n]; off = stab(A, hz)
    z0, z1 = P.get("z0", 1.6), P.get("z1", 1.10); T = P.get("tilt", 5.0) * FPS
    if P.get("intro", {}).get("file", "").endswith("jpg"): q = P["intro"]; I = [still_photo(f"{src}/{q['file']}", q["horizon"], q.get("sky", 1.0), q.get("x", .5))] * q["frames"]
    else:
        I = read(f"{src}/{P['intro']['file']}", P["intro"]["s"], P["intro"]["e"], P["intro"].get("x", .5), "fps=30,")[:80] if P.get("intro") else []
        if P.get("intro", {}).get("frames"): I = slowmo(I, P["intro"]["frames"])
    ni = len(I); Q = P.get('intro', {}); dis = Q.get('mode') == 'dissolve'; X = 24 if dis else 0; N = ni + n - X
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32); vig = (1 - .20 * ss(np.hypot((xx - W / 2) / W, (yy - H / 2) / H), .42, .80))[..., None]
    lay = text_layer(P["text"]); tt = P.get("text_t", 1.6) * FPS
    def arg(j):
        ta = float(ss(j, tt, tt + 18))
        if dis:
            p = (I[min(j, ni - 1)], 1, Q.get('z', 1.05) + .05 * j / ni, H * (Q.get('cy', .5) - .02 * j / ni), None, Q["horizon"], Q.get("sky", P.get("sky", 1.0)), ta, lay, 0, vig)
            if j < ni - X: return p
            q = j - ni + X; u = float(ss(q, 0, T)); z = z0 + (z1 - z0) * u; lo = H - H / z / 2 - 14
            v = (A[q], 1, z, lo + (H * P.get('cy1', .5) - lo) * u, off[q], hz, P.get("sky", 1.0), ta, lay, 0, vig)
            return v if j >= ni else [p, v, float(ss(q, 0, X))]
        if j < ni:
            r = ss(j, ni - 9, ni); return (I[j], 0, 1.04, H / 2, None, .001, 0, ta, lay, 130 * r, vig)
        q = j - ni; u = min(1, q / T); u = 1 - (1 - u) ** 1.9 if ni else ss(u, 0, 1)      # lepas whip: laju dulu, mendarat perlahan
        z = z0 + (z1 - z0) * u; lo = H - H / z / 2 - 14; hi = H / 2; cy = lo + (hi - lo) * u
        return (A[q], 1, z, cy, off[q], hz, P.get("sky", 1.0), ta, lay, 130 * (1 - ss(q, 0, 8)) if ni else 0, vig)
    if still:
        ims = [work(arg(min(N - 1, int(float(t) * N)))) for t in still.split(",")]
        cv2.imwrite(out, cv2.cvtColor(np.hstack([cv2.resize(x, (450, 800), interpolation=cv2.INTER_AREA) for x in ims]), cv2.COLOR_RGB2BGR)); print(N, N / FPS, "goyang maks", '' if off[0] is None else np.abs(off).max(0)); return
    import cinematic_quote as cq
    d = N / FPS; tmp = tempfile.mkdtemp(); mus = P.get("music", "piano"); ms = P.get("music_s", 0)
    if not os.path.exists(mus): p = mus; mus = f"{tmp}/m.wav"; cq.make_music(p, d + 1, mus, P.get("seed", 11))
    af = f"afade=t=in:d=0.25,afade=t=out:st={d - 2:.2f}:d=2,acompressor=threshold=-30dB:ratio=1.6:attack=80:release=600"
    m = subprocess.run(["ffmpeg", "-hide_banner", "-ss", str(ms), "-t", f"{d}", "-i", mus, "-af", af + ",ebur128", "-f", "null", "-"], capture_output=True, text=True).stderr
    g = -14 - float(m.split("I:")[-1].split("LUFS")[0])
    af = f"[1:a]{af},volume={g:.2f}dB,aresample=192000,alimiter=limit=0.75:attack=5:release=120:level=false,aresample=48000[a]"
    e = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-ss", str(ms), "-t", f"{d}", "-i", mus, "-filter_complex", af,
                          "-map", "0:v", "-map", "[a]", "-t", f"{d:.3f}", "-vf", "scale=out_color_matrix=bt709:out_range=tv,noise=alls=2:allf=t,format=yuv420p", "-c:v", "libx264", "-preset", "medium", "-crf", "20", "-maxrate", "18M", "-bufsize", "36M",
                          "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", out], stdin=subprocess.PIPE)
    with ProcessPoolExecutor(4) as ex:
        for k in range(0, N, 24):
            for r in ex.map(work, [arg(j) for j in range(k, min(N, k + 24))]): e.stdin.write(r.tobytes())
    e.stdin.close(); e.wait(); print("siap", out, d)


if __name__ == "__main__": main()
