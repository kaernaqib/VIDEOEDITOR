#!/usr/bin/env python3
"""ClippersFarm clipper agent: long video -> engaging 9:16 shorts (OpusClip-style).

Subcommands (run in order; Claude does the creative choice between 3 and 4):
  ingest      <source> --work DIR [--cookies-from-browser chrome]
              source = YouTube URL, Google Drive share link, or local file path
  transcribe  --work DIR [--model small|medium|large-v3] [--lang ms|en]
  candidates  --work DIR [--brief brief.json] [--top 25]
  render      --work DIR --clips clips.json [--only c01,c02] [--still] [--preview]
  check       --work DIR --clips clips.json [--brief brief.json]
  small       --work DIR [--max-mb 7.2] [--height 1280]   720p copies small enough for the Drive connector (~7.5 MB)

Everything lives in the work folder:
  source.mp4, meta.json, words.json, transcript.md, energy.json,
  candidates.json/.md, clips/<id>/ (base.mp4, faces.json, subs.ass, <id>.mp4, thumb.jpg),
  report.json
"""
import argparse, json, math, os, re, shutil, subprocess, sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import stylefx  # noqa: E402

HERE = Path(__file__).resolve().parent
SKILL = HERE.parent
FONTS = SKILL / "fonts"
W, H = 1080, 1920


# ---------------------------------------------------------------- helpers
def run(cmd, **kw):
    print("  $", " ".join(str(c) for c in cmd)[:300], flush=True)
    return subprocess.run([str(c) for c in cmd], check=True, **kw)


def probe(path):
    out = subprocess.run(["ffprobe", "-v", "error", "-show_entries",
                          "format=duration:stream=codec_type,width,height,r_frame_rate",
                          "-of", "json", str(path)], capture_output=True, text=True, check=True).stdout
    d = json.loads(out)
    v = next((s for s in d["streams"] if s["codec_type"] == "video"), None)
    num, den = (v["r_frame_rate"].split("/") if v else ("30", "1"))
    return {"duration": float(d["format"]["duration"]),
            "width": v["width"] if v else 0, "height": v["height"] if v else 0,
            "fps": float(num) / float(den or 1),
            "has_audio": any(s["codec_type"] == "audio" for s in d["streams"])}


def jload(p):
    return json.loads(Path(p).read_text(encoding="utf-8"))


def jsave(p, obj):
    Path(p).write_text(json.dumps(obj, ensure_ascii=False, indent=1), encoding="utf-8")


def ts(t):
    t = max(0, t)
    return f"{int(t // 3600):d}:{int(t % 3600 // 60):02d}:{t % 60:05.2f}" if t >= 3600 else f"{int(t // 60):02d}:{t % 60:05.2f}"


def parse_t(v):
    """Accept seconds or 'mm:ss(.x)' / 'h:mm:ss'."""
    if isinstance(v, (int, float)):
        return float(v)
    parts = [float(p) for p in str(v).split(":")]
    s = 0.0
    for p in parts:
        s = s * 60 + p
    return s


# ---------------------------------------------------------------- 1. ingest
def cmd_ingest(a):
    work = Path(a.work); work.mkdir(parents=True, exist_ok=True)
    src, out = a.source, work / "source.mp4"
    meta = {"source": src}
    if out.exists() and not a.force:
        print("source.mp4 already there (use --force to fetch again)")
    elif re.search(r"(youtube\.com|youtu\.be)/", src):
        cmd = [sys.executable, "-m", "yt_dlp", "-f",
               f"bv*[height<={a.max_height}][ext=mp4]+ba[ext=m4a]/bv*[height<={a.max_height}]+ba/b",
               "--merge-output-format", "mp4", "-o", str(work / "source.%(ext)s"),
               "--write-info-json", "--no-playlist"]
        if a.cookies_from_browser:
            cmd += ["--cookies-from-browser", a.cookies_from_browser]
        if a.cookies:
            cmd += ["--cookies", a.cookies]
        run(cmd + [src])
        info = next(work.glob("source*.info.json"), None)
        if info:
            i = jload(info)
            meta.update(title=i.get("title"), channel=i.get("channel"), url=i.get("webpage_url"),
                        upload_date=i.get("upload_date"), chapters=i.get("chapters"))
    elif "drive.google.com" in src or "docs.google.com" in src:
        import gdown
        try:
            got = gdown.download(src, str(out), quiet=False, fuzzy=True)
        except TypeError:  # gdown >= 6 dropped `fuzzy` (share links are parsed by default)
            got = gdown.download(src, str(out), quiet=False)
        if not got:
            sys.exit("Google Drive download failed. Make the file 'Anyone with the link', "
                     "or download it to the PC (Drive desktop) and pass the local path.")
    else:
        p = Path(src)
        if not p.exists():
            sys.exit(f"not found: {src}")
        meta["title"] = p.stem
        if p.suffix.lower() == ".mp4":
            shutil.copy2(p, out)
        else:
            run(["ffmpeg", "-v", "error", "-y", "-i", p, "-c:v", "libx264", "-crf", "18",
                 "-preset", "veryfast", "-c:a", "aac", "-b:a", "192k", out])
    meta.update(probe(out))
    jsave(work / "meta.json", meta)
    print(f"OK source.mp4  {meta['width']}x{meta['height']}  {meta['duration'] / 60:.1f} min  {meta.get('title') or ''}")


# ---------------------------------------------------------------- 2. transcribe
def load_audio(path, sr=16000):
    import numpy as np
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(path), "-ac", "1", "-ar", str(sr),
                          "-f", "s16le", "-"], capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.int16).astype(np.float32) / 32768.0


def cmd_transcribe(a):
    import numpy as np
    from faster_whisper import WhisperModel
    work = Path(a.work)
    audio = load_audio(work / "source.mp4")
    # loudness per 0.5 s (dB) for scoring
    hop = 8000
    n = len(audio) // hop
    rms = np.sqrt(np.mean(audio[:n * hop].reshape(n, hop) ** 2, axis=1) + 1e-9)
    jsave(work / "energy.json", {"hop": 0.5, "db": [round(float(x), 1) for x in 20 * np.log10(rms)]})

    print(f"whisper {a.model} on {len(audio) / 16000 / 60:.1f} min of audio ...", flush=True)
    model = WhisperModel(a.model, device=a.device, compute_type=a.compute)
    segs, info = model.transcribe(audio, language=a.lang, word_timestamps=True, vad_filter=True,
                                  vad_parameters={"min_silence_duration_ms": 400})
    words, sents = [], []
    for s in segs:
        ws = [w for w in (s.words or []) if w.word.strip()]
        for w in ws:
            words.append({"w": w.word.strip(), "s": round(w.start, 2), "e": round(w.end, 2),
                          "p": round(w.probability, 2)})
        if ws:
            print(f"  [{ts(ws[0].start)}] {s.text.strip()[:90]}", flush=True)
    jsave(work / "words.json", {"language": info.language, "words": words})
    write_transcript(work, words)
    print(f"OK {len(words)} words, language={info.language}. Read transcript.md")


def sentences(words, gap=0.7):
    """Split word list into sentence-ish units (punctuation or pause)."""
    out, cur = [], []
    for i, w in enumerate(words):
        cur.append(i)
        nxt = words[i + 1] if i + 1 < len(words) else None
        end_p = w["w"][-1:] in ".?!"
        pause = nxt is not None and nxt["s"] - w["e"] > gap
        if nxt is None or end_p or pause or len(cur) > 40:
            out.append((cur[0], cur[-1]))
            cur = []
    return out


def write_transcript(work, words):
    lines = []
    for a, b in sentences(words):
        txt = " ".join(w["w"] for w in words[a:b + 1])
        lines.append(f"[{ts(words[a]['s'])}-{ts(words[b]['e'])}] {txt}")
    (work / "transcript.md").write_text("\n".join(lines) + "\n", encoding="utf-8")


# ---------------------------------------------------------------- 3. candidates (heuristic, Claude decides)
HOOK = {
    # English
    "why", "how", "what", "secret", "never", "always", "stop", "mistake", "mistakes", "truth", "nobody",
    "everyone", "actually", "biggest", "worst", "best", "crazy", "insane", "money", "million", "billion",
    "rich", "broke", "fail", "failed", "wrong", "lie", "lied", "problem", "warning", "hate", "love",
    "realize", "realized", "honestly", "imagine", "you", "your", "if", "fact", "secretly", "first", "only",
    # Malay
    "kenapa", "macam", "mana", "rahsia", "jangan", "tak", "takkan", "sebenarnya", "silap", "salah",
    "duit", "kaya", "miskin", "juta", "ribu", "gila", "paling", "semua", "orang", "korang", "kau", "anda",
    "betul", "tipu", "masalah", "bahaya", "nak", "cara", "tips", "pertama", "terus", "rugi", "untung",
}
WEAK_START = {"and", "so", "but", "um", "uh", "yeah", "like", "dan", "tapi", "so", "lepas", "pastu",
              "then", "or", "because", "sebab", "emm", "erm", "okay", "ok"}


def norm(w):
    return re.sub(r"[^\w']", "", w.lower())


def cmd_candidates(a):
    work = Path(a.work)
    words = jload(work / "words.json")["words"]
    db = jload(work / "energy.json")["db"]
    brief = jload(a.brief) if a.brief else {}
    lo, hi = float(brief.get("min_sec", 20)), float(brief.get("max_sec", 75))
    kws = [k.lower() for k in brief.get("keywords", []) + brief.get("must_mention", [])]
    sents = sentences(words)
    import statistics as st
    med_db = st.median(db) if db else -30

    def energy(t0, t1):
        xs = db[int(t0 / 0.5):max(int(t0 / 0.5) + 1, int(t1 / 0.5))]
        return (sum(xs) / len(xs) - med_db) if xs else 0

    cands = []
    for i, (a0, _) in enumerate(sents):
        t0 = words[a0]["s"]
        for j in range(i, len(sents)):
            b1 = sents[j][1]
            t1 = words[b1]["e"]
            dur = t1 - t0
            if dur > hi:
                break
            if dur < lo:
                continue
            ws = words[a0:b1 + 1]
            first = words[a0:sents[i][1] + 1]
            toks = [norm(w["w"]) for w in ws]
            ftoks = [norm(w["w"]) for w in first]
            text = " ".join(w["w"] for w in ws).lower()
            hook = sum(t in HOOK for t in ftoks) / max(4, len(ftoks)) * 10
            hook += 2 if first[-1]["w"].endswith("?") else 0
            hook += 1.5 if any(re.search(r"\d", t) for t in ftoks) else 0
            hook -= 3 if ftoks and ftoks[0] in WEAK_START else 0
            rate = len(ws) / dur                                   # words / sec
            pace = -abs(rate - 2.8)
            ending = 2 if ws[-1]["w"][-1:] in ".!?" else -2
            speech = sum(w["e"] - w["s"] for w in ws) / dur        # how much is speech vs silence
            kw = sum(text.count(k) for k in kws)
            score = hook * 1.6 + energy(t0, t1) * 0.4 + pace + ending + speech * 3 + min(kw, 4) * 2.5
            cands.append({"start": round(max(0, t0 - 0.15), 2), "end": round(t1 + 0.25, 2),
                          "dur": round(dur, 1), "score": round(score, 2), "hook": round(hook, 1),
                          "kw": kw, "first": " ".join(w["w"] for w in first)[:140],
                          "text": " ".join(w["w"] for w in ws)})
    cands.sort(key=lambda c: -c["score"])
    picked = []
    for c in cands:  # non-max suppression: no overlap > 30 %
        if all(min(c["end"], p["end"]) - max(c["start"], p["start"]) < 0.3 * c["dur"] for p in picked):
            picked.append(c)
        if len(picked) >= a.top:
            break
    for k, c in enumerate(picked, 1):
        c["id"] = f"k{k:02d}"
    jsave(work / "candidates.json", picked)
    md = [f"# Candidates ({len(picked)}), {lo:.0f}-{hi:.0f}s, heuristic score (hook / energy / pace / ending / brief keywords)\n"]
    for c in picked:
        md.append(f"## {c['id']}  {ts(c['start'])} -> {ts(c['end'])}  ({c['dur']}s)  score {c['score']}  hook {c['hook']}  kw {c['kw']}\n"
                  f"{c['text']}\n")
    (work / "candidates.md").write_text("\n".join(md), encoding="utf-8")
    print(f"OK {len(picked)} candidates -> candidates.md")
    for c in picked[:10]:
        print(f"  {c['id']} {ts(c['start'])} {c['dur']:>5}s  {c['score']:>6}  {c['first'][:80]}")


# ---------------------------------------------------------------- 4. render
def clip_segments(words, start, end, cuts, max_gap, fillers):
    """Speech segments inside [start,end] minus cuts; long pauses and filler words removed."""
    cuts = [(parse_t(c[0]), parse_t(c[1])) for c in cuts]
    keep = []
    for w in words:
        if w["e"] <= start or w["s"] >= end:
            continue
        if any(c0 <= (w["s"] + w["e"]) / 2 <= c1 for c0, c1 in cuts):
            continue
        if fillers and norm(w["w"]) in fillers:
            continue
        keep.append(w)
    if not keep:
        return [], []
    segs = []
    for w in keep:
        s0, s1 = max(start, w["s"] - 0.08), min(end, w["e"] + 0.15)
        if segs and s0 - segs[-1][1] <= max_gap:
            segs[-1][1] = max(segs[-1][1], s1)
        else:
            if segs and s0 < segs[-1][1]:
                s0 = segs[-1][1]
            segs.append([s0, s1])
    segs = [s for s in segs if s[1] - s[0] > 0.12]
    return segs, keep


def remap(t, segs):
    """Source time -> time in the cut clip."""
    acc = 0.0
    for s0, s1 in segs:
        if t < s0:
            return acc
        if t <= s1:
            return acc + t - s0
        acc += s1 - s0
    return acc


def trim_black(src, segs, edge=0.25):
    """Drop black frames (fades / title cards in the source) at the edges of each piece,
    so a jump cut never flashes black. Interior blacks are left alone."""
    out = []
    for s0, s1 in segs:
        r = subprocess.run(["ffmpeg", "-v", "info", "-ss", f"{s0:.3f}", "-t", f"{s1 - s0:.3f}", "-i", str(src),
                            "-vf", "scale=160:-2,blackdetect=d=0.02:pic_th=0.85", "-an", "-f", "null", "-"],
                           capture_output=True, text=True)
        a, b = s0, s1
        for m in re.finditer(r"black_start:([\d.]+) black_end:([\d.]+)", r.stderr):
            bs, be = float(m.group(1)), float(m.group(2))
            if bs <= edge:
                a = max(a, s0 + be + 0.02)
            if be >= (s1 - s0) - edge:
                b = min(b, s0 + bs - 0.02)
        if b - a > 0.12:
            out.append([round(a, 3), round(b, 3)])
    return out or segs


def build_base(src, segs, out, fps):
    # One seeked input per segment: a single trim-graph over a long span buffers every
    # decoded frame between far-apart pieces and gets OOM-killed on long sources.
    ins, parts, labels = [], [], ""
    for k, (s0, s1) in enumerate(segs):
        ln = s1 - s0
        ins += ["-ss", f"{s0:.3f}", "-t", f"{ln:.3f}", "-i", src]
        parts.append(f"[{k}:v]setpts=PTS-STARTPTS[v{k}];"
                     f"[{k}:a]asetpts=PTS-STARTPTS,"
                     f"afade=t=in:d=0.02,afade=t=out:st={max(0, ln - 0.03):.3f}:d=0.03[a{k}];")
        labels += f"[v{k}][a{k}]"
    fc = "".join(parts) + f"{labels}concat=n={len(segs)}:v=1:a=1[v][a]"
    run(["ffmpeg", "-v", "error", "-y", *ins, "-filter_complex", fc, "-map", "[v]", "-map", "[a]", "-r", f"{fps:.3f}",
         "-c:v", "libx264", "-crf", "16", "-preset", "veryfast", "-c:a", "aac", "-b:a", "256k", out])


# ---- face analysis on the cut clip
_DET = None


def face_detector():
    global _DET
    import cv2
    if _DET is None:
        model = SKILL / "models" / "face_detection_yunet_2023mar.onnx"
        if not model.exists():
            model.parent.mkdir(exist_ok=True)
            url = ("https://media.githubusercontent.com/media/opencv/opencv_zoo/main/models/"
                   "face_detection_yunet/face_detection_yunet_2023mar.onnx")
            print("  downloading face model (230 KB) ...")
            import urllib.request
            urllib.request.urlretrieve(url, model)
        _DET = cv2.FaceDetectorYN.create(str(model), "", (320, 320), 0.75, 0.3, 50)
    return _DET


def analyze_faces(path, sample_fps=5.0):
    import cv2, numpy as np
    cap = cv2.VideoCapture(str(path))
    fps = cap.get(cv2.CAP_PROP_FPS) or 30
    step = max(1, round(fps / sample_fps))
    det = face_detector()
    out, prev_hist, i = [], None, 0
    while True:
        ok = cap.grab()
        if not ok:
            break
        if i % step == 0:
            ok, fr = cap.retrieve()
            if not ok:
                break
            h, w = fr.shape[:2]
            sc = 640 / w
            small = cv2.resize(fr, (640, round(h * sc)))
            det.setInputSize((small.shape[1], small.shape[0]))
            _, faces = det.detect(small)
            fs = []
            for f in (faces if faces is not None else []):
                x, y, fw, fh = (float(v) / sc for v in f[:4])
                fs.append([round(x / w, 4), round(y / h, 4), round(fw / w, 4), round(fh / h, 4), round(float(f[-1]), 2)])
            fs.sort(key=lambda f: -f[2] * f[3])
            hsv = cv2.cvtColor(cv2.resize(small, (160, 90)), cv2.COLOR_BGR2HSV)
            hist = cv2.calcHist([hsv], [0, 1], None, [16, 16], [0, 180, 0, 256])
            cv2.normalize(hist, hist)
            cut = prev_hist is not None and cv2.compareHist(prev_hist, hist, cv2.HISTCMP_BHATTACHARYYA) > 0.45
            prev_hist = hist
            out.append({"t": round(i / fps, 3), "faces": fs[:4], "cut": bool(cut)})
        i += 1
    cap.release()
    return out


def choose_layout(samples, src_w, src_h):
    import statistics as st
    n = len(samples) or 1
    with_face = [s for s in samples if s["faces"]]
    crop_w = (src_h * 9 / 16) / src_w            # crop width as fraction of source width
    if src_w / src_h < 0.8:
        return "vertical", {}
    if len(with_face) / n < 0.3:
        return "fit", {}
    main = [s["faces"][0] for s in with_face]
    med_h = st.median(f[3] for f in main)
    cx = [f[0] + f[2] / 2 for f in main]
    cy = [f[1] + f[3] / 2 for f in main]
    mcx, mcy = st.median(cx), st.median(cy)
    corner = abs(mcx - 0.5) > 0.22 and (mcy < 0.35 or mcy > 0.65)   # webcam overlay in a corner
    if med_h < 0.33 and st.pstdev(cx) < 0.04 and st.pstdev(cy) < 0.05 and (corner or (med_h < 0.2 and abs(mcx - 0.5) > 0.2)):
        f = [st.median(v) for v in zip(*main)]
        return "screencam", {"cam": f[:4]}
    two = 0
    for s in with_face:
        big = [f for f in s["faces"] if f[3] > 0.6 * s["faces"][0][3] and f[3] > 0.12]
        if len(big) >= 2 and abs((big[0][0] + big[0][2] / 2) - (big[1][0] + big[1][2] / 2)) > crop_w * 0.8:
            two += 1
    if two / n > 0.5:
        return "split2", {}
    return "track", {}


def detect_cam_rect(path, face):
    """Find the webcam overlay rectangle around a small static face (screen-share + facecam).
    Looks for the overlay's straight borders next to the face; falls back to a box anchored to the nearest corner.
    face/return: [x, y, w, h] as fractions of the frame."""
    import cv2, numpy as np
    cap = cv2.VideoCapture(str(path))
    n = int(cap.get(cv2.CAP_PROP_FRAME_COUNT)) or 1
    acc = None
    for k in range(6):
        cap.set(cv2.CAP_PROP_POS_FRAMES, int(n * (k + 0.5) / 6))
        ok, fr = cap.read()
        if not ok:
            continue
        g = cv2.cvtColor(fr, cv2.COLOR_BGR2GRAY).astype(np.float32)
        gx, gy = np.abs(cv2.Sobel(g, cv2.CV_32F, 1, 0)), np.abs(cv2.Sobel(g, cv2.CV_32F, 0, 1))
        acc = (gx, gy) if acc is None else (np.minimum(acc[0], gx), np.minimum(acc[1], gy))  # keep edges present in all frames
    cap.release()
    fx, fy, fw, fh = face
    right, bottom = fx + fw / 2 > 0.5, fy + fh / 2 > 0.5
    # fallback: corner-anchored box ~3 face widths x 1.9 face heights
    bw, bh = min(1, fw * 3.0), min(1, fh * 1.9)
    box = [1 - bw if right else 0, 1 - bh if bottom else 0, bw, bh]
    if acc is None:
        return box
    gx, gy = acc
    Hh, Ww = gx.shape
    X0, X1, Y0, Y1 = (int(v) for v in (fx * Ww, (fx + fw) * Ww, fy * Hh, (fy + fh) * Hh))
    ys = slice(max(0, Y0 - (Y1 - Y0)), min(Hh, Y1 + (Y1 - Y0)))
    xs = slice(max(0, X0 - (X1 - X0)), min(Ww, X1 + (X1 - X0)))

    def best(profile, lo, hi):
        lo, hi = max(1, lo), min(len(profile) - 1, hi)
        if hi - lo < 3:
            return None
        seg = profile[lo:hi]
        i = int(np.argmax(seg))
        return lo + i if seg[i] > 4 * (np.median(profile) + 1) else None

    colp, rowp = gx[ys].mean(axis=0), gy[:, xs].mean(axis=1)
    x_edge = best(colp, int(Ww * 0.35), X0 - 2) if right else best(colp, X1 + 2, int(Ww * 0.65))
    y_edge = best(rowp, Y1 + 2, int(Hh * 0.85)) if not bottom else best(rowp, int(Hh * 0.15), Y0 - 2)
    if x_edge is not None:
        box[0], box[2] = (x_edge / Ww, 1 - x_edge / Ww) if right else (0, x_edge / Ww)
    if y_edge is not None:
        box[1], box[3] = (0, y_edge / Hh) if not bottom else (y_edge / Hh, 1 - y_edge / Hh)
    return [round(v, 4) for v in box]


def track_path(samples, src_w, src_h, dur, fps):
    """Per-frame crop x (pixels) for a 9:16 window that follows the main face like a calm camera operator."""
    cw = round(src_h * 9 / 16 / 2) * 2
    max_x = src_w - cw
    # target per sample: centre of the largest face (keep last target when none)
    tgt, last = [], 0.5
    cen = [(s["faces"][0][0] + s["faces"][0][2] / 2) if s["faces"] else None for s in samples]
    for i, s in enumerate(samples):
        if cen[i] is not None:
            last = cen[i]
        else:   # no face (profile after a camera switch): look ahead up to 1.5 s for the next detected face
            nxt = next((cen[j] for j in range(i + 1, len(samples))
                        if samples[j]["t"] - s["t"] <= 1.5 and cen[j] is not None), None)
            if nxt is not None:
                last = nxt
        tgt.append((s["t"], last * src_w, s["cut"]))
    xs, cam, vel = [], None, 0.0
    k = 0
    dead = cw * 0.12
    for fi in range(int(dur * fps) + 1):
        t = fi / fps
        while k + 1 < len(tgt) and tgt[k + 1][0] <= t:
            k += 1
        tx, is_cut = tgt[k][1], tgt[k][2] and abs(tgt[k][0] - t) < 1 / fps + 1e-6
        if cam is None or is_cut or abs(tx - cam) > cw * 0.45:
            cam = tx                                   # hard cut (or a missed one: face far away): jump, no pan
        elif abs(tx - cam) > dead:
            goal = tx - math.copysign(dead * 0.5, tx - cam)
            cam += (goal - cam) * 0.08                 # smooth ease towards the face
        x = min(max_x, max(0, cam - cw / 2))
        xs.append(round(x))
    return cw, xs


def zoom_expr(segs, fps, punch=1.12, drift=0.035, min_len=0.6):
    """zoompan z-expression (by input frame number `in`): alternate 1.0 / punch at every jump cut,
    plus a slow push-in inside each piece. Very short pieces keep the previous level (no flicker)."""
    pieces, t = [], 0.0
    for s0, s1 in segs:
        d = s1 - s0
        if pieces and d < min_len:
            pieces[-1][1] += d
        else:
            pieces.append([t, t + d])
        t += d
    terms = []
    for k, (a, b) in enumerate(pieces):
        f0, f1 = round(a * fps), max(round(a * fps) + 1, round(b * fps))
        base = punch if k % 2 else 1.0
        terms.append((f1, f"{base:.3f}+{drift:.3f}*(in-{f0})/{f1 - f0}"))
    expr = terms[-1][1]
    for f1, e in reversed(terms[:-1]):
        expr = f"if(lt(in,{f1}),{e},{expr})"
    return expr


def zoompan(expr, w, h, fps):
    return (f"zoompan=z='{expr}':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d=1:s={w}x{h}:fps={fps:.3f}")


def esc_ass(s):
    return s.replace("\\", "").replace("{", "(").replace("}", ")")


def ass_color(hexc, alpha=0):
    hexc = hexc.lstrip("#")
    r, g, b = hexc[0:2], hexc[2:4], hexc[4:6]
    return f"&H{alpha:02X}{b}{g}{r}".upper()


STYLES = {
    # name: font, size, outline, uppercase, highlight mode
    "pop":   {"font": "Montserrat Black", "size": 82, "outline": 7, "upper": True, "hl": "color"},
    "box":   {"font": "Montserrat Black", "size": 78, "outline": 0, "upper": True, "hl": "box"},
    "bold":  {"font": "Anton", "size": 104, "outline": 6, "upper": True, "hl": "color"},
    "clean": {"font": "Montserrat ExtraBold", "size": 66, "outline": 4, "upper": False, "hl": "none"},
}


def build_ass(words, segs, dur, clip, brief, layout, out, pack=None):
    st_name = clip.get("caption_style") or brief.get("caption_style", "pop")
    sty = dict(STYLES.get(st_name, STYLES["pop"]))
    accent = clip.get("accent") or brief.get("accent", "#FFE600")
    hl_words = {norm(k) for k in clip.get("keywords", [])}
    cap_y = clip.get("caption_y") or {"track": 0.70, "fit": 0.74, "vertical": 0.70,
                                      "screencam": 0.565, "split2": 0.5}.get(layout, 0.7)
    if pack:   # brand style pack overrides the caption look (brief/clip caption_style is ignored)
        sty = {"font": pack["caption_font"], "size": pack["caption_size"], "outline": pack["caption_outline"],
               "upper": pack["caption_upper"], "hl": pack["hl"]}
        accent = clip.get("accent") or pack["accent"]
        if not clip.get("caption_y") and layout in ("track", "fit", "vertical"):
            cap_y = pack["caption_y"]
    yy = round(H * cap_y)
    white, black = "&H00FFFFFF", "&H00000000"
    head = f"""[Script Info]
ScriptType: v4.00+
PlayResX: {W}
PlayResY: {H}
WrapStyle: 2
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Cap,{sty['font']},{sty['size']},{white},{white},{black},&H96000000,0,0,0,0,100,100,1,0,1,{sty['outline']},3,5,60,60,0,1
Style: Hook,Montserrat Black,64,&H00111111,&H00111111,{white},{white},0,0,0,0,100,100,0,0,3,22,0,8,90,90,0,1
Style: Brand,Montserrat ExtraBold,40,&H66FFFFFF,&H66FFFFFF,&H66000000,&H00000000,0,0,0,0,100,100,1,0,1,2,0,8,60,60,0,1
{stylefx.ass_styles(pack) if pack else ""}
[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
    ev = []
    # remapped words
    ws = []
    for w in words:
        s, e = remap(w["s"], segs), remap(w["e"], segs)
        if e - s < 0.04:
            e = s + 0.08
        txt = clip.get("fix", {}).get(w["w"], w["w"])
        if not txt:   # fix maps a word to "" -> drop it from the captions
            continue
        if txt.startswith("-") and ws and len(txt) > 1:   # whisper splits reduplication: "bersama -sama"
            ws[-1]["w"] += txt; ws[-1]["e"] = e
            continue
        ws.append({"w": txt, "s": s, "e": e})
    fx = None
    if pack:
        fx = stylefx.plan(ws, clip, pack, dur)
        if clip.get("flash"):   # explicit flashes in clips.json use SOURCE time -> clip time
            fx["flashes"] = [dict(f, t=remap(parse_t(f["t"]), segs)) for f in clip["flash"]]
        ev += stylefx.ass_events(fx, pack, W, H, dur)
        popped = {round(t, 3) for t, _ in fx["pops"]}
        ws = [w for w in ws if round(w["s"], 3) not in popped]   # the keyword pop shows it; don't repeat it
    # groups of <=3 words / <=16 chars, break on punctuation or pauses
    groups, cur = [], []
    for i, w in enumerate(ws):
        cur.append(w)
        nxt = ws[i + 1] if i + 1 < len(ws) else None
        chars = sum(len(x["w"]) + 1 for x in cur)
        if (nxt is None or len(cur) >= 3 or chars + len(nxt["w"]) > 18 or w["w"][-1:] in ".,?!;:"
                or nxt["s"] - w["e"] > 0.35):
            groups.append(cur); cur = []
    hl = ass_color(accent)
    for gi, g in enumerate(groups):
        g_end = groups[gi + 1][0]["s"] if gi + 1 < len(groups) else min(dur, g[-1]["e"] + 0.6)
        g_end = min(g_end, g[-1]["e"] + 0.7)
        clean = [re.sub(r"[.,;:]+$", "", x["w"]) for x in g]
        if sty["upper"]:
            clean = [c.upper() for c in clean]
        for wi, w in enumerate(g):
            s = w["s"] if wi else g[0]["s"]
            e = g[wi + 1]["s"] if wi + 1 < len(g) else g_end
            if e <= s:
                continue
            parts = []
            for k, c in enumerate(clean):
                c = esc_ass(c)
                is_kw = norm(g[k]["w"]) in hl_words
                if k == wi and sty["hl"] == "color":
                    parts.append(f"{{\\c{hl}\\fscx112\\fscy112\\t(0,90,\\fscx100\\fscy100)}}{c}{{\\c{white}\\fscx100\\fscy100}}")
                elif k == wi and sty["hl"] == "box":
                    parts.append(f"{{\\3c{hl}\\bord14\\c{black}}}{c}{{\\3c{black}\\bord0\\c{white}}}")
                elif is_kw and (k <= wi or sty["hl"] == "kw"):
                    parts.append(f"{{\\c{hl}}}{c}{{\\c{white}}}")
                else:
                    parts.append(c)
            pop = "\\fscx80\\fscy80\\t(0,70,\\fscx104\\fscy104)\\t(70,130,\\fscx100\\fscy100)" if wi == 0 else ""
            ev.append(f"Dialogue: 1,{ats(s)},{ats(e)},Cap,,0,0,0,,{{\\an5\\pos({W // 2},{yy}){pop}}}" + " ".join(parts))
    # hook title (first seconds)
    hook = clip.get("hook") if not (pack and pack["hook"] == "stack") else None
    if hook:
        hy = round(H * (clip.get("hook_y") or (0.07 if layout in ("screencam", "split2") else 0.13)))
        hd = float(clip.get("hook_sec", 3.2))
        lines = esc_ass(hook).replace("|", "\\N")
        ev.append(f"Dialogue: 2,{ats(0)},{ats(hd)},Hook,,0,0,0,,{{\\an8\\pos({W // 2},{hy})\\fad(120,200)"
                  f"\\fscx90\\fscy90\\t(0,140,\\fscx100\\fscy100)}}{lines}")
    if brief.get("watermark"):
        ev.append(f"Dialogue: 0,{ats(0)},{ats(dur)},Brand,,0,0,0,,{{\\an8\\pos({W // 2},{round(H * 0.035)})}}{esc_ass(brief['watermark'])}")
    Path(out).write_text(head + "\n".join(ev) + "\n", encoding="utf-8")
    return fx


def ats(t):
    t = max(0.0, t)
    cs = int(round(t * 100))
    return f"{cs // 360000}:{cs // 6000 % 60:02d}:{cs // 100 % 60:02d}.{cs % 100:02d}"


def ff_path(p):
    """Path escaped for use inside an ffmpeg filter argument (Windows drive colons too)."""
    return str(Path(p).resolve()).replace("\\", "/").replace(":", "\\:").replace("'", "\\'")


def add_outro(final, outro, dur, fps, W, H, q):
    """Append a CTA end card (portrait poster image) with a crossfade; returns the new duration.
    outro = {"image": path, "sec": 3.5, "fade": 0.4}  (make the poster with outro_poster.py)"""
    sec, fade = float(outro.get("sec", 3.5)), float(outro.get("fade", 0.4))
    tmp = final.with_name(final.stem + "_body.mp4")
    final.replace(tmp)
    n = int(round((sec + fade) * fps))
    zoom = f"zoompan=z='1+0.04*on/{n}':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d={n}:s={W}x{H}:fps={fps:.3f}"
    fc = (f"[1:v]scale={W * 2}:{H * 2},{zoom},format=yuv420p,setsar=1,settb=AVTB[o];"
          f"[0:v]format=yuv420p,setsar=1,fps={fps:.3f},settb=AVTB[b];[b][o]xfade=transition=fade:duration={fade}:offset={dur - fade:.3f}[v];"
          f"[2:a]atrim=0:{sec + fade:.3f}[s];[0:a][s]acrossfade=d={fade}:c1=tri:c2=tri[a]")
    run(["ffmpeg", "-v", "error", "-y", "-i", tmp, "-i", outro["image"],
         "-f", "lavfi", "-t", f"{sec + fade:.3f}", "-i", "anullsrc=r=48000:cl=stereo",
         "-filter_complex", fc, "-map", "[v]", "-map", "[a]", "-c:v", "libx264", *q, "-pix_fmt", "yuv420p",
         "-r", f"{fps:.3f}", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", final])
    tmp.unlink()
    return dur + sec


def render_clip(work, clip, words, brief, meta, still=False, preview=False):
    cid = clip["id"]
    d = work / "clips" / cid
    d.mkdir(parents=True, exist_ok=True)
    start, end = parse_t(clip["start"]), parse_t(clip["end"])
    fillers = set() if clip.get("keep_fillers") else {"um", "uh", "uhm", "erm", "emm", "umm", "hmm", "eh"}
    segs, cw_words = clip_segments(words, start, end, clip.get("cuts", []),
                                   float(clip.get("max_gap", brief.get("max_gap", 0.45))), fillers)
    if not segs:
        print(f"  {cid}: no speech in range, skipped"); return None
    if clip.get("no_jumpcuts"):
        segs = [[start, end]]
    if not clip.get("keep_black"):
        segs = trim_black(work / "source.mp4", segs)
    jsave(d / "segments.json", segs)
    base = d / "base.mp4"
    fps = min(30.0, meta["fps"] or 30)
    build_base(work / "source.mp4", segs, base, fps)
    info = probe(base)
    dur, sw, sh = info["duration"], info["width"], info["height"]
    samples = analyze_faces(base)
    jsave(d / "faces.json", samples)
    layout = clip.get("layout", "auto")
    extra = {}
    if layout == "auto":
        layout, extra = choose_layout(samples, sw, sh)
    if layout == "screencam" and "cam" not in extra and not clip.get("cam"):
        import statistics as st
        main = [s["faces"][0] for s in samples if s["faces"]]
        if not main:
            layout = "fit"
        else:
            extra["cam"] = [st.median(v) for v in zip(*main)][:4]
    print(f"  {cid}: {dur:.1f}s after jump cuts ({len(segs)} pieces), layout={layout}")
    subs = d / "subs.ass"
    pack = stylefx.settings(clip.get("style") or brief.get("style"), clip.get("style_off") or brief.get("style_off"))
    fx = build_ass(cw_words, segs, dur, clip, brief, layout, subs, pack)
    if fx:
        print(f"  {cid}: style {pack['name']}: {len(fx['hook_lines'])} hook lines, {len(fx['pops'])} keyword pops, "
              f"{len(fx['flashes'])} flashes, {len(fx['punches'])} punch-ins")

    # ---- video graph
    fc = []
    use_zoom = clip.get("zoom", brief.get("zoom", True)) and not clip.get("no_jumpcuts")
    cut_punch = float(clip.get("punch", brief.get("punch", pack["cut_punch"] if pack else 1.12)))
    zexpr = zoom_expr(segs, fps, cut_punch) if use_zoom else None
    if zexpr and fx and fx["punches"] and pack.get("punch"):
        for term in stylefx.spike_terms(fx["punches"], fps, float(pack["punch"].get("zoom", 1.25)),
                                        float(pack["punch"].get("in_s", 0.15))):
            zexpr = f"max({zexpr},{term})"
    if layout == "track":
        cw, xs = track_path(samples, sw, sh, dur, fps)
        cmds = d / "crop.cmd"
        last = None
        lines = []
        for fi, x in enumerate(xs):
            if x != last:
                lines.append(f"{fi / fps:.4f} crop@c x {x};")
                last = x
        cmds.write_text("\n".join(lines) + "\n", encoding="utf-8")
        fc.append(f"[0:v]sendcmd=f='{ff_path(cmds)}',crop@c=w={cw}:h={sh}:x={xs[0]}:y=0,"
                  f"scale={W}:{H}:flags=lanczos,setsar=1[bg]")
    elif layout == "split2":
        # two speakers: left face on top, right face on bottom; each half 1080x960 around the face
        lefts, rights = [], []
        for s in samples:
            big = sorted([f for f in s["faces"] if f[3] > 0.1], key=lambda f: f[0])
            if len(big) >= 2:
                lefts.append(big[0]); rights.append(big[-1])
        import statistics as st
        boxes = []
        for grp in (lefts, rights):
            fx = st.median(f[0] + f[2] / 2 for f in grp) * sw
            fy = st.median(f[1] + f[3] / 2 for f in grp) * sh
            fh = st.median(f[3] for f in grp) * sh
            ch = min(sh, fh * 2.6); cwid = ch * W / (H / 2)
            if cwid > sw:
                cwid = sw; ch = cwid * (H / 2) / W
            x = min(max(0, fx - cwid / 2), sw - cwid); y = min(max(0, fy - ch * 0.45), sh - ch)
            boxes.append((round(cwid), round(ch), round(x), round(y)))
        fc.append(f"[0:v]split[a][b];[a]crop={boxes[0][0]}:{boxes[0][1]}:{boxes[0][2]}:{boxes[0][3]},scale={W}:{H // 2}[t];"
                  f"[b]crop={boxes[1][0]}:{boxes[1][1]}:{boxes[1][2]}:{boxes[1][3]},scale={W}:{H // 2}[u];"
                  f"[t][u]vstack,setsar=1[bg]")
    elif layout == "screencam":
        if clip.get("cam"):
            bx, by, bw, bh = clip["cam"]            # explicit webcam rectangle from clips.json
        else:
            bx, by, bw, bh = detect_cam_rect(base, extra["cam"])
        print(f"  {cid}: webcam box {[round(v, 3) for v in (bx, by, bw, bh)]}")
        top_h = round(H * 0.56 / 2) * 2
        bot_h = H - top_h
        cam = [round(bw * sw), round(bh * sh), round(bx * sw), round(by * sh)]
        # crop the cam to the bottom panel's aspect
        want = W / bot_h
        if cam[0] / cam[1] > want:
            nw = round(cam[1] * want); cam[2] += (cam[0] - nw) // 2; cam[0] = nw
        else:
            nh = round(cam[0] / want); cam[3] += (cam[1] - nh) // 2; cam[1] = nh
        # screen: the frame minus the webcam columns (if the cam is a side strip), fitted into the top panel
        if bx + bw / 2 > 0.5 and bx > 0.4:
            scr = f"crop={round(bx * sw) // 2 * 2}:{sh}:0:0,"
        elif bx + bw / 2 <= 0.5 and bx + bw < 0.6:
            x0 = round((bx + bw) * sw) // 2 * 2
            scr = f"crop={sw - x0}:{sh}:{x0}:0,"
        else:
            scr = ""
        fc.append(f"[0:v]split=2[scr][camsrc];[scr]{scr}split=2[a][b];"
                  f"[a]scale={W}:{top_h}:force_original_aspect_ratio=increase,crop={W}:{top_h},boxblur=20:2,eq=brightness=-0.15[sb];"
                  f"[b]scale={W}:{top_h}:force_original_aspect_ratio=decrease[sf];"
                  f"[sb][sf]overlay=(W-w)/2:(H-h)/2[top];"
                  f"[camsrc]crop={cam[0]}:{cam[1]}:{cam[2]}:{cam[3]},scale={W}:{bot_h}:flags=lanczos"
                  + (f",{zoompan(zexpr, W, bot_h, fps)}" if zexpr else "") + "[bot];"
                  f"[top][bot]vstack,setsar=1[bg]")
    elif layout == "vertical":
        fc.append(f"[0:v]scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},setsar=1[bg]")
    else:  # fit: whole frame, blurred fill (good for slides, wide shots, B-roll)
        fc.append(f"[0:v]split[a][b];[a]scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},"
                  f"boxblur=30:3,eq=brightness=-0.2[bb];[b]scale={W}:-2[fg];[bb][fg]overlay=0:(H-h)/2-80,setsar=1[bg]")
    cur = "[bg]"
    if zexpr and layout in ("track", "vertical", "fit"):
        fc.append(f"[bg]{zoompan(zexpr, W, H, fps)}[bgz]"); cur = "[bgz]"
    if fx and fx["flashes"]:
        fc.append(f"{cur}{stylefx.flash_filters(fx, dur)}[bgf]"); cur = "[bgf]"
    fc.append(f"{cur}subtitles=f='{ff_path(subs)}':fontsdir='{ff_path(FONTS)}'[s]")
    last = "[s]"
    if brief.get("progress_bar", clip.get("progress_bar", True)):
        col = (clip.get("accent") or brief.get("accent", "#FFE600")).lstrip("#")
        fc.append(f"color=c=0x{col}:s={W}x12:r={fps:.3f}[bar];"
                  f"{last}[bar]overlay=x='-w+w*t/{dur:.3f}':y={H - 12}:shortest=1[pb]")
        last = "[pb]"
    vf = ";".join(fc)
    final = d / f"{cid}.mp4"
    if still:
        tt = float(clip.get("still_t", min(dur - 0.1, 1.5)))
        run(["ffmpeg", "-v", "error", "-y", "-i", base, "-filter_complex", vf, "-map", last,
             "-ss", f"{tt:.2f}", "-frames:v", "1", d / "still.jpg"])
        return {"id": cid, "still": str(d / "still.jpg"), "layout": layout}
    q = ["-crf", "26", "-preset", "veryfast"] if preview else ["-crf", "19", "-preset", "medium"]
    lufs = brief.get("lufs", -14)
    sfx = stylefx.sfx_events(fx) if (fx and pack.get("sfx")) else []
    ins, af = [], f"[0:a]loudnorm=I={lufs - (0.7 if sfx else 0)}:TP=-1.5:LRA=11,aresample=48000[vo]"
    if sfx:
        sdir = stylefx.make_sfx(work.parent / "_sfx_synth" if (work.parent / "_sfx_synth").exists() else work / "_sfx")
        mix = []
        for k, (name, t) in enumerate(sfx, 1):
            ins += ["-i", sdir / f"{name}.wav"]
            ms = int(t * 1000)
            af += f";[{k}:a]aresample=48000,adelay={ms}:all=1,volume={0.28 if name != 'thud' else 0.4}[x{k}]"
            mix.append(f"[x{k}]")
        af += f";[vo]{''.join(mix)}amix=inputs={len(mix) + 1}:normalize=0:duration=first,alimiter=limit=0.9[aout]"
    else:
        af += ";[vo]anull[aout]"
    run(["ffmpeg", "-v", "error", "-y", "-i", base, *ins, "-filter_complex", vf + ";" + af, "-map", last, "-map", "[aout]",
         "-c:v", "libx264", *q, "-pix_fmt", "yuv420p", "-r", f"{fps:.3f}",
         "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", final])
    run(["ffmpeg", "-v", "error", "-y", "-ss", f"{min(dur - 0.1, 1.2):.2f}", "-i", final, "-frames:v", "1",
         "-vf", "scale=540:-2", d / "thumb.jpg"])
    outro = clip.get("outro", brief.get("outro"))
    if outro and outro.get("image"):
        dur = add_outro(final, outro, dur, fps, W, H, q)
    text = " ".join(w["w"] for w in cw_words)
    return {"id": cid, "file": str(final), "thumb": str(d / "thumb.jpg"), "duration": round(dur, 2),
            "source_range": [start, end], "layout": layout, "title": clip.get("title"), "hook": clip.get("hook"),
            "score": clip.get("score"), "post_caption": clip.get("post_caption"), "transcript": text,
            "size_mb": round(final.stat().st_size / 1e6, 1)}


def cmd_render(a):
    work = Path(a.work)
    words = jload(work / "words.json")["words"]
    meta = jload(work / "meta.json")
    spec = jload(a.clips)
    brief = spec.get("brief") or (jload(a.brief) if a.brief else {})
    if not brief and (work / "brief.json").exists():
        brief = jload(work / "brief.json")
    only = set(a.only.split(",")) if a.only else None
    rep_path = work / "report.json"
    report = {r["id"]: r for r in (jload(rep_path) if rep_path.exists() else [])}
    for clip in spec["clips"]:
        if only and clip["id"] not in only:
            continue
        r = render_clip(work, clip, words, brief, meta, still=a.still, preview=a.preview)
        if r and not a.still:
            report[r["id"]] = r
            print(f"OK {r['file']}  {r['duration']}s  {r['size_mb']} MB")
        elif r:
            print(f"OK still {r['still']}  layout={r['layout']}")
    if not a.still:
        jsave(rep_path, sorted(report.values(), key=lambda r: r["id"]))


# ---------------------------------------------------------------- 5. check against the brief
def cmd_check(a):
    work = Path(a.work)
    spec = jload(a.clips)
    brief = spec.get("brief") or (jload(a.brief) if a.brief else jload(work / "brief.json"))
    report = {r["id"]: r for r in jload(work / "report.json")}
    lo, hi = float(brief.get("min_sec", 0)), float(brief.get("max_sec", 1e9))
    ok_all = True
    for clip in spec["clips"]:
        r = report.get(clip["id"])
        if not r:
            print(f"{clip['id']}: not rendered"); ok_all = False; continue
        issues = []
        if not lo <= r["duration"] <= hi:
            issues.append(f"duration {r['duration']}s outside {lo:.0f}-{hi:.0f}s")
        said = (r.get("transcript") or "").lower() + " " + (clip.get("hook") or "").lower()
        for m in brief.get("must_mention", []):
            if m.lower() not in said:
                issues.append(f"'{m}' not said/shown in clip")
        for bad in brief.get("avoid", []):
            if re.search(r"(?<!\w)" + re.escape(bad.lower()) + r"(?!\w)", said):   # whole word: 'sial' != 'controversial'
                issues.append(f"contains avoided term '{bad}'")
        cap = (clip.get("post_caption") or "").lower()
        for tag in brief.get("hashtags", []):
            if tag.lower() not in cap:
                issues.append(f"post caption missing {tag}")
        for tag in brief.get("mentions", []):
            if tag.lower() not in cap:
                issues.append(f"post caption missing {tag}")
        info = probe(r["file"])
        if (info["width"], info["height"]) != (W, H):
            issues.append(f"size {info['width']}x{info['height']}")
        if issues:
            ok_all = False
        print(f"{clip['id']}: " + ("OK" if not issues else "; ".join(issues)))
    print("ALL OK" if ok_all else "FIX THE ITEMS ABOVE")


# ---------------------------------------------------------------- 6. small copies (Drive upload limit 10 MB in cloud)
def cmd_small(a):
    work = Path(a.work)
    report = jload(work / "report.json")
    only = set(a.only.split(",")) if a.only else None
    for r in report:
        if only and r["id"] not in only:
            continue
        src = Path(r["file"])
        dst = src.with_name(f"{r['id']}_small.mp4")
        dur = probe(src)["duration"]
        kbps = int(a.max_mb * 8000 * 0.96 / dur) - 96          # total budget minus 96 kb/s audio, 4 % container margin
        if kbps < 300:
            print(f"{r['id']}: {dur:.0f}s is too long for {a.max_mb} MB at {a.height}p; try --height 960"); continue
        log = str(src.with_name("pass"))
        common = ["-vf", f"scale=-2:{a.height}:flags=lanczos", "-c:v", "libx264", "-preset", "medium",
                  "-b:v", f"{kbps}k", "-maxrate", f"{int(kbps * 1.5)}k", "-bufsize", f"{kbps * 2}k", "-passlogfile", log]
        run(["ffmpeg", "-v", "error", "-y", "-i", src, *common, "-pass", "1", "-an", "-f", "mp4", os.devnull])
        run(["ffmpeg", "-v", "error", "-y", "-i", src, *common, "-pass", "2", "-c:a", "aac", "-b:a", "96k",
             "-movflags", "+faststart", dst])
        for f in src.parent.glob("pass*"):
            f.unlink()
        r["small"] = str(dst)
        print(f"OK {dst}  {dst.stat().st_size / 1e6:.1f} MB")
    jsave(work / "report.json", report)


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sp = p.add_subparsers(dest="cmd", required=True)
    s = sp.add_parser("ingest"); s.add_argument("source"); s.add_argument("--work", required=True)
    s.add_argument("--cookies-from-browser"); s.add_argument("--cookies"); s.add_argument("--max-height", type=int, default=1080)
    s.add_argument("--force", action="store_true")
    s = sp.add_parser("transcribe"); s.add_argument("--work", required=True)
    s.add_argument("--model", default="small"); s.add_argument("--lang"); s.add_argument("--device", default="auto")
    s.add_argument("--compute", default="int8")
    s = sp.add_parser("candidates"); s.add_argument("--work", required=True); s.add_argument("--brief")
    s.add_argument("--top", type=int, default=25)
    s = sp.add_parser("render"); s.add_argument("--work", required=True); s.add_argument("--clips", required=True)
    s.add_argument("--brief"); s.add_argument("--only"); s.add_argument("--still", action="store_true")
    s.add_argument("--preview", action="store_true")
    s = sp.add_parser("check"); s.add_argument("--work", required=True); s.add_argument("--clips", required=True)
    s.add_argument("--brief")
    s = sp.add_parser("small"); s.add_argument("--work", required=True); s.add_argument("--only")
    s.add_argument("--max-mb", type=float, default=7.2); s.add_argument("--height", type=int, default=1280)
    a = p.parse_args()
    {"ingest": cmd_ingest, "transcribe": cmd_transcribe, "candidates": cmd_candidates,
     "render": cmd_render, "check": cmd_check, "small": cmd_small}[a.cmd](a)


if __name__ == "__main__":
    main()
