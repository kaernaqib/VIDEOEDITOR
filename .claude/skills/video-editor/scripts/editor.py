#!/usr/bin/env python3
"""video-editor: rough cut -> storyboard -> render ikut beat -> cantum. Lihat ../SKILL.md."""
import argparse, base64, concurrent.futures as cf, difflib, hashlib, html, http.server, json
import os, re, shutil, subprocess, sys, tempfile, threading
from pathlib import Path

SKILL = Path(__file__).resolve().parent.parent
LAUNCHER = SKILL.parent / "hyperframes" / "scripts" / "plugin-cli.mjs"
FPS, W, H = 30, 1080, 1920
SPLIT_TOP = 900                       # split: grafik di atas garis ni, muka di bawah
FILLERS = {"um", "uh", "uhm", "erm", "emm", "umm", "hmm", "eh", "aaa", "err"}
ENV = {**os.environ, "DO_NOT_TRACK": "1", "HYPERFRAMES_NO_TELEMETRY": "1"}


def die(msg):
    sys.exit("GAGAL: " + msg)


def run(cmd, **kw):
    r = subprocess.run([str(c) for c in cmd], capture_output=True, text=True, encoding="utf-8", errors="replace", **kw)
    if r.returncode:
        die(f"{Path(str(cmd[0])).name}: {(r.stderr or r.stdout)[-1500:]}")
    return r.stdout


def ff(*args):
    return run(["ffmpeg", "-v", "error", "-y", *args])


def load(p, default=None):
    p = Path(p)
    if not p.exists():
        if default is not None:
            return default
        die(f"{p.name} belum ada. Jalankan langkah sebelum ni dulu.")
    return json.loads(p.read_text(encoding="utf-8"))


def save(p, obj):
    p = Path(p)
    tmp = p.with_name(p.name + ".tmp")
    tmp.write_text(json.dumps(obj, ensure_ascii=False, indent=1), encoding="utf-8")
    os.replace(tmp, p)


def probe(path):
    d = json.loads(run(["ffprobe", "-v", "error", "-show_streams", "-show_format", "-of", "json", path]))
    v = next((s for s in d["streams"] if s["codec_type"] == "video"), {})
    w, h = v.get("width", 0), v.get("height", 0)
    rot = next((abs(int(x["rotation"])) for x in v.get("side_data_list", []) if "rotation" in x), 0)
    if rot in (90, 270):
        w, h = h, w
    return {"w": w, "h": h, "dur": float(d["format"]["duration"]),
            "audio": any(s["codec_type"] == "audio" for s in d["streams"])}


def frames_of(path):
    return int(run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-count_packets",
                    "-show_entries", "stream=nb_read_packets", "-of", "csv=p=0", path]).strip().strip(","))


def norm(w):
    return re.sub(r"[^\w]", "", w.lower())


def fr(t):
    return int(round(t * FPS))


# ---------------------------------------------------------------- 1 setup
def cmd_init(a):
    p = Path(a.project)
    for d in ("raw", "references", "b-roll", "beats"):
        (p / d).mkdir(parents=True, exist_ok=True)
    if not (p / "style.css").exists():
        src = SKILL / "templates" / a.template / "style.css"
        if not src.exists():
            die(f"templat '{a.template}' tak ada")
        shutil.copy(src, p / "style.css")
    print(f"Projek: {p}  (raw, references, b-roll)")
    cmd_doctor(a)


def cmd_doctor(_):
    bad = 0
    def line(ok, name, hint=""):
        nonlocal bad
        bad += not ok
        print(("  ada   " if ok else "  TIADA ") + name + ("" if ok else f"  -> {hint}"))
    for t in ("ffmpeg", "ffprobe", "node"):
        line(bool(shutil.which(t)), t, "pasang dan masukkan dalam PATH")
    try:
        import faster_whisper  # noqa
        line(True, "faster-whisper")
    except ImportError:
        line(False, "faster-whisper", f"{sys.executable} -m pip install faster-whisper")
    line(LAUNCHER.exists(), "skill hyperframes", "mesti duduk sebelah folder video-editor")
    if bad:
        sys.exit(1)


# ---------------------------------------------------------------- 2 rough cut
def decode(path, sr):
    import numpy as np
    r = subprocess.run(["ffmpeg", "-v", "error", "-i", str(path), "-vn", "-ac", "1", "-ar", str(sr), "-f", "s16le", "-"],
                       capture_output=True)
    if r.returncode:
        die(r.stderr.decode(errors="replace")[-600:])
    return np.frombuffer(r.stdout, np.int16).astype("float32") / 32768


def cmd_transcribe(a):
    from faster_whisper import WhisperModel
    p, src = Path(a.project), Path(a.video).resolve()
    info = probe(src)
    if not info["audio"]:
        die("video ni tak ada audio")
    au = decode(src, 16000)
    segs, meta = WhisperModel(a.model, device="auto", compute_type="int8").transcribe(
        au, language=a.lang, word_timestamps=True, condition_on_previous_text=False)
    words = [{"w": w.word.strip(), "s": round(w.start, 3), "e": round(w.end, 3), "p": round(w.probability, 2)}
             for s in segs for w in s.words]
    joined = []
    for w in words:                     # whisper pecahkan "betul-betul" jadi "betul" + "-betul"
        if joined and w["w"].startswith("-") and len(w["w"]) > 1:
            joined[-1].update(w=joined[-1]["w"] + w["w"], e=w["e"], p=min(joined[-1]["p"], w["p"]))
        else:
            joined.append(w)
    words = joined
    save(p / "words.json", {"source": str(src), **info, "lang": meta.language, "words": words})
    print(f"{len(words)} perkataan, bahasa {meta.language}. Semak ejaan nama dalam words.json sebelum teruskan.")


def phrases(words, gap):
    out, cur = [], []
    for i, w in enumerate(words):
        if cur and (w["s"] - words[i - 1]["e"] >= gap or re.search(r"[.!?]$", words[i - 1]["w"])):
            out.append(cur)
            cur = []
        cur.append(i)
    if cur:
        out.append(cur)
    return out


def find_repeats(words):
    """Frasa yang dimula semula tak lama lepas tu: buang yang awal, simpan take terakhir."""
    ph = [[i for i in p if norm(words[i]["w"])] for p in phrases(words, 0.35)]
    ph = [p for p in ph if p]
    txt = [[norm(words[i]["w"]) for i in p] for p in ph]
    drop = {}
    for x in range(len(ph)):
        for y in range(x + 1, min(x + 4, len(ph))):
            if words[ph[y][0]]["s"] - words[ph[x][-1]]["e"] > 20 or len(txt[x]) < 2:
                continue
            n = len(txt[x])
            head = difflib.SequenceMatcher(None, txt[x], txt[y][:n]).ratio()
            if head >= 0.75:
                # frasa pendek atau tak sama betul mungkin sengaja diulang: tanda tak pasti
                for i in ph[x]:
                    drop[i] = ("ulang", head < 0.95 or n < 4)
                break
    return drop


def cmd_roughcut(a):
    p = Path(a.project)
    if (p / "cuts.json").exists() and not a.force:
        die("cuts.json dah ada (mungkin dia dah ubah). Guna --force kalau memang nak buat semula.")
    d = load(p / "words.json")
    words, dur = d["words"], d["dur"]
    if not words:
        die("tiada perkataan dalam words.json")
    drop = find_repeats(words)
    for i, w in enumerate(words):
        if norm(w["w"]) in FILLERS:
            drop.setdefault(i, ("filler", False))
    segs, pos, prev = [], 0.0, None

    def add(s, e, keep, reason="", unsure=False):
        s, e = round(fr(s) / FPS, 4), round(min(fr(e) / FPS, dur), 4)
        if e - s < 1 / FPS:
            return
        if segs and segs[-1]["keep"] == keep and segs[-1]["reason"] == reason:
            segs[-1]["e"] = e
            segs[-1]["unsure"] |= unsure
        else:
            segs.append({"s": s, "e": e, "keep": keep, "reason": reason, "unsure": unsure})

    for i, w in enumerate(words):
        reason, unsure = drop.get(i, ("", False))
        gap = w["s"] - (words[i - 1]["e"] if i else 0)
        if gap > a.gap or i == 0:
            tail = min(pos + (a.post if prev is not None and not prev else 0), w["s"])
            head = max(w["s"] - a.pre, tail)
            if prev is not None and tail > pos:
                add(pos, tail, True)
            add(tail, head, False, "senyap", a.gap < gap < a.gap + 0.25 and i > 0)
            pos = head
        e = w["e"]
        nxt = words[i + 1]["s"] if i + 1 < len(words) else dur
        if nxt - e <= a.gap:
            e = nxt
        add(pos, e, not reason, reason, unsure)
        pos, prev = e, reason
    if dur - pos > a.post:
        add(pos, pos + a.post, True)
        pos += a.post
        add(pos, dur, False, "senyap")
    else:
        add(pos, dur, True)
    for i in range(len(segs) - 1):          # tiada lubang antara bahagian
        segs[i]["e"] = segs[i + 1]["s"]
    segs[0]["s"], segs[-1]["e"] = 0.0, dur
    save(p / "cuts.json", {"source": d["source"], "dur": dur, "approved": False, "segments": segs})
    kept = sum(s["e"] - s["s"] for s in segs if s["keep"])
    print(f"{dur:.1f}s -> {kept:.1f}s")
    for s in segs:
        if s["keep"] or s["reason"] == "senyap" and not s["unsure"]:
            continue
        t = " ".join(w["w"] for w in words if s["s"] <= (w["s"] + w["e"]) / 2 < s["e"])
        print(f"  {s['s']:7.2f}-{s['e']:7.2f} {s['reason']}{' (TAK PASTI)' if s['unsure'] else ''}: {t}")


def kept_frames(p):
    out = []
    for s in load(p / "cuts.json")["segments"]:
        if s["keep"]:
            f0, f1 = fr(s["s"]), fr(s["e"])
            if out and out[-1][1] >= f0:
                out[-1][1] = max(out[-1][1], f1)
            elif f1 > f0:
                out.append([f0, f1])
    if not out:
        die("semua bahagian dah dibuang")
    return out


def cut_words(p):
    ks, out = kept_frames(p), []
    for w in load(p / "words.json")["words"]:
        mid, off = (w["s"] + w["e"]) / 2 * FPS, 0
        for f0, f1 in ks:
            if f0 <= mid < f1:
                s, e = max(w["s"] * FPS, f0), min(w["e"] * FPS, f1)
                out.append({"w": w["w"], "s": (off + s - f0) / FPS, "e": (off + e - f0) / FPS})
                break
            off += f1 - f0
    return out, sum(b - a for a, b in ks)


def make_cut(p):
    """cut.mp4: 30 fps, potongan tepat pada frame. Audio dari sini dipakai terus dalam final."""
    ks, src = kept_frames(p), load(p / "cuts.json")["source"]
    st = Path(src).stat()
    key = hashlib.sha1(json.dumps([ks, src, st.st_size, int(st.st_mtime)]).encode()).hexdigest()
    out, kf = p / "cut.mp4", p / "cut.key"
    if out.exists() and kf.exists() and kf.read_text() == key:
        return out
    g = [f"[0:v]fps={FPS},split={len(ks)}" + "".join(f"[i{n}]" for n in range(len(ks))),
         f"[0:a]aresample=48000,apad,asplit={len(ks)}" + "".join(f"[j{n}]" for n in range(len(ks)))]
    for n, (x, y) in enumerate(ks):
        d = (y - x) / FPS
        g.append(f"[i{n}]trim=start_frame={x}:end_frame={y},setpts=PTS-STARTPTS[v{n}]")
        g.append(f"[j{n}]atrim=start_sample={x * 1600}:end_sample={y * 1600},asetpts=PTS-STARTPTS,"
                 f"afade=t=in:d=0.008,afade=t=out:st={max(0, d - 0.008):.4f}:d=0.008[a{n}]")
    g.append("".join(f"[v{n}][a{n}]" for n in range(len(ks))) + f"concat=n={len(ks)}:v=1:a=1[v][a]")
    with tempfile.TemporaryDirectory() as t:
        s = Path(t) / "g.txt"
        s.write_text(";\n".join(g))
        ff("-i", src, "-filter_complex_script", s, "-map", "[v]", "-map", "[a]", "-r", FPS, "-c:v", "libx264",
           "-preset", "veryfast", "-crf", "16", "-pix_fmt", "yuv420p", "-c:a", "pcm_s16le", "-f", "mov", out)
    kf.write_text(key)
    return out


def cmd_cut(a):
    p = Path(a.project)
    out = make_cut(p)
    print(f"{out}: {frames_of(out)} frame, {probe(out)['dur']:.2f}s")


# ---------------------------------------------------------------- 3 storyboard
def synced(p):
    """Masa setiap beat dicari semula dari perkataan pertama, jadi beat ikut bila potongan berubah."""
    doc = load(p / "beats.json")
    words, total = cut_words(p)
    nw = [(norm(w["w"]), w) for w in words if norm(w["w"])]
    at, seen = 0, set()
    for b in doc["beats"]:
        if not re.fullmatch(r"[\w-]+", b["id"]) or b["id"] in seen:
            die(f"id beat tak sah atau berulang: {b['id']}")
        seen.add(b["id"])
        want = [norm(x) for x in b["first"].split() if norm(x)]
        hit = next((i for i in range(at, len(nw)) if want and [x for x, _ in nw[i:i + len(want)]] == want), None)
        if hit is None:
            die(f"beat {b['id']}: \"{b['first']}\" tak jumpa selepas beat sebelumnya. Baiki 'first' ikut transkrip.")
        b["f0"] = max(0, int(nw[hit][1]["s"] * FPS) - 2)
        at = hit + 1
    bs = doc["beats"]
    if not bs:
        die("beats.json kosong")
    bs[0]["f0"] = 0
    for i, b in enumerate(bs):
        b["f1"] = bs[i + 1]["f0"] if i + 1 < len(bs) else total
        if b["f1"] <= b["f0"]:
            die(f"beat {b['id']} tak ada panjang")
        t0, t1 = b["f0"] / FPS, b["f1"] / FPS
        b["words"] = [{"w": w["w"], "s": max(0, w["s"] - t0), "e": min(w["e"], t1) - t0}
                      for w in words if t0 <= (w["s"] + w["e"]) / 2 < t1]
        b["line"] = " ".join(w["w"] for w in b["words"])
    return doc


def src_ranges(p, f0, f1):
    out, off = [], 0
    for x, y in kept_frames(p):
        s, e = max(f0, off), min(f1, off + y - x)
        if e > s:
            out.append([x + s - off, x + e - off])
        off += y - x
    return out


def make_segment(p, b, out):
    info, lay = load(p / "words.json"), b.get("layout", "split")
    fx, fy = b.get("focus", [0.5, 0.4])
    h = H - SPLIT_TOP if lay == "split" else H
    st = Path(info["source"]).stat()
    key = hashlib.sha1(json.dumps([src_ranges(p, b["f0"], b["f1"]), lay, fx, fy, st.st_size, int(st.st_mtime)]).encode()).hexdigest()
    kf = out.with_suffix(".key")
    if out.exists() and kf.exists() and kf.read_text() == key:
        return key
    cover = f"scale={W}:{h}:force_original_aspect_ratio=increase,crop={W}:{h}:(iw-ow)*{fx}:(ih-oh)*{fy},setsar=1"
    if lay == "full" and info["w"] > info["h"]:      # landskap: muka jangan besar, latar blur
        vf = (f"split[x][y];[x]{cover},gblur=sigma=40,eq=brightness=-0.12[bg];"
              f"[y]scale={2 * W}:-2,crop={W}:ih:(iw-ow)*{fx}:0,setsar=1[fg];[bg][fg]overlay=0:(H-h)/2")
    else:
        vf = cover
    ff("-i", p / "cut.mp4", "-filter_complex",
       f"[0:v]trim=start_frame={b['f0']}:end_frame={b['f1']},setpts=PTS-STARTPTS,{vf}[v]", "-map", "[v]", "-an",
       "-r", FPS, "-c:v", "libx264", "-preset", "veryfast", "-crf", "15", "-g", "15", "-pix_fmt", "yuv420p", out)
    kf.write_text(key)
    return key


def captions(words, dur):
    groups, cur = [], []
    for i, w in enumerate(words):
        cur.append(w)
        nxt = words[i + 1] if i + 1 < len(words) else None
        if not nxt or len(cur) == 3 or re.search(r"[.,!?;:]$", w["w"]) or nxt["s"] - w["e"] > 0.4 \
                or len(" ".join(x["w"] for x in cur)) > 16:
            groups.append(cur)
            cur = []
    out = []
    for i, g in enumerate(groups):
        s = g[0]["s"]
        e = min(groups[i + 1][0]["s"] if i + 1 < len(groups) else dur, g[-1]["e"] + 0.5, dur)
        if e - s > 0.02:
            t = html.escape(re.sub(r"[.,;:]$", "", " ".join(x["w"] for x in g)))
            out.append(f'<div id="cap{i}" class="clip cap" data-start="{s:.3f}" data-duration="{e - s:.3f}" '
                       f'data-track-index="2" data-track-kind="captions"><span>{t}</span></div>')
    return "\n".join(out)


def build_beat(p, b):
    d = p / "beats" / b["id"]
    (d / "assets").mkdir(parents=True, exist_ok=True)
    g = d / "graphic.html"
    if not g.exists():
        g.write_text(f"<!-- {b.get('visual', '')} -->\n", encoding="utf-8")
    lay = b.get("layout", "split")
    dur = (b["f1"] - b["f0"] - 0.02) / FPS      # HyperFrames bundar ke atas: sipi sikit supaya tak terlebih satu frame
    if lay not in ("split", "full", "graphic"):
        die(f"layout beat {b['id']} mesti split, full atau graphic")
    face = ""
    if lay != "graphic":
        make_segment(p, b, d / "assets" / "seg.mp4")
        face = (f'<div id="face"><video id="seg" class="clip" muted playsinline src="assets/seg.mp4" data-start="0" '
                f'data-duration="{dur:.4f}" data-track-index="0"></video></div>')
    caps = captions(b["words"], dur) if b.get("captions", True) else ""
    data = json.dumps([[norm(w["w"]), round(w["s"], 3)] for w in b["words"]], ensure_ascii=False).replace("<", "\\u003c")
    page = f"""<!doctype html><html lang="ms"><head><meta charset="utf-8"><meta name="viewport" content="width={W}, height={H}">
<!-- dijana oleh editor.py: ubah graphic.html dan style.css, bukan fail ni -->
<script src="https://cdn.jsdelivr.net/npm/gsap@3.14.2/dist/gsap.min.js"></script>
<style>
html,body{{margin:0}}
#root{{position:relative;width:{W}px;height:{H}px;overflow:hidden}}
#g{{position:absolute;left:0;top:0;width:{W}px;height:{SPLIT_TOP if lay == 'split' else H}px}}
#face{{position:absolute;left:0;top:{SPLIT_TOP if lay == 'split' else 0}px;width:{W}px;height:{H - SPLIT_TOP if lay == 'split' else H}px;overflow:hidden}}
#face video{{width:100%;height:100%;object-fit:cover;display:block}}
.cap{{position:absolute;left:0;width:{W}px;text-align:center}}
{(p / 'style.css').read_text(encoding='utf-8')}
</style></head><body>
<div id="root" class="{lay}" data-composition-id="main" data-start="0" data-duration="{dur:.4f}" data-width="{W}" data-height="{H}" data-fps="{FPS}">
{face}
<script>
window.__timelines = window.__timelines || {{}};
const tl = gsap.timeline({{ paused: true }}), D = {dur:.4f}, WORDS = {data};
/* masa (saat) perkataan ke-n disebut dalam beat ni */
function at(word, n = 1) {{
  const hits = WORDS.filter(w => w[0] === word.toLowerCase().replace(/[^\\p{{L}}\\p{{N}}_]/gu, ""));
  if (!hits[n - 1]) throw new Error("perkataan tak disebut dalam beat ni: " + word);
  return hits[n - 1][1];
}}
window.__timelines["main"] = tl;
</script>
<div id="g">
{g.read_text(encoding='utf-8')}
</div>
{caps}
</div>
</body></html>"""
    (d / "index.html").write_text(page, encoding="utf-8")
    h = hashlib.sha1(page.encode())
    for f in sorted((d / "assets").rglob("*")):
        if f.is_file():
            h.update(str(f.relative_to(d)).encode())
            h.update((d / "assets" / "seg.key").read_bytes() if f.name == "seg.mp4" else f.read_bytes())
    return d, h.hexdigest()


def hf(d, *args):
    return run(["node", LAUNCHER, *args], cwd=d, env=ENV)


def pick(doc, ids):
    miss = set(ids) - {b["id"] for b in doc["beats"]}
    if miss:
        die("beat tak wujud: " + ", ".join(sorted(miss)))
    return [b for b in doc["beats"] if not ids or b["id"] in ids]


def cmd_stills(a):
    p = Path(a.project)
    make_cut(p)
    built = [(b, build_beat(p, b)[0]) for b in pick(synced(p), a.ids)]
    (p / "stills").mkdir(exist_ok=True)

    def one(x):
        b, d = x
        t = b.get("still_at", (b["f1"] - b["f0"]) / FPS * 0.75)
        out = d / "snap"
        hf(d, "snapshot", "--at", f"{t:.2f}", "--no-end", "-o", out)
        pics = [f for f in out.rglob("*.png") if "sheet" not in f.name]
        if not pics:
            die(f"tiada gambar untuk beat {b['id']}")
        ff("-i", pics[0], "-vf", "scale=540:-2", "-q:v", "4", p / "stills" / f"{b['id']}.jpg")
    with cf.ThreadPoolExecutor(2) as ex:
        list(ex.map(one, built))
    print(f"{len(built)} gambar dalam {p / 'stills'}")


# ---------------------------------------------------------------- 4 editor
def cmd_render(a):
    p = Path(a.project)
    doc = synced(p)
    if not a.force:
        if not load(p / "cuts.json").get("approved"):
            die("rough cut belum dia OK-kan")
        if not doc.get("approved"):
            die("storyboard belum dia OK-kan")
    make_cut(p)
    todo, state = [], load(p / "render.json", {})
    for b in pick(doc, a.ids):
        d, key = build_beat(p, b)
        key += a.quality
        out = p / "beats" / f"{b['id']}.mp4"
        if out.exists() and state.get(b["id"]) == key:
            print(f"  {b['id']}: tak berubah, guna yang ada")
        else:
            todo.append((b, d, key, out))
    lock = threading.Lock()

    def one(x):
        b, d, key, out = x
        n = b["f1"] - b["f0"]
        hf(d, "lint")
        tmp = d / "out.mp4"
        hf(d, "render", "--quality", a.quality, "--fps", FPS, "--workers", "2", "-o", tmp)
        got = frames_of(tmp)
        if got != n:
            die(f"beat {b['id']}: {got} frame, patut {n}")
        os.replace(tmp, out)
        with lock:
            state[b["id"]] = key
            save(p / "render.json", state)
        print(f"  {b['id']}: render semula ({n / FPS:.1f}s)", flush=True)
    with cf.ThreadPoolExecutor(2) as ex:
        list(ex.map(one, todo))
    if a.ids and not all((p / "beats" / f"{b['id']}.mp4").exists() for b in doc["beats"]):
        print("Belum dicantum: beat lain belum dirender.")
        return
    join(p, doc)


def loudness(src):
    r = subprocess.run(["ffmpeg", "-hide_banner", "-i", str(src), "-vn", "-af",
                        "loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json", "-f", "null", "-"], capture_output=True, text=True)
    if r.returncode:
        die(f"bunyi tak boleh dibaca: {src}")
    return json.loads(r.stderr[r.stderr.rindex("{"):r.stderr.rindex("}") + 1])


def mix_audio(p, doc, tmp):
    """audio.json (pilihan): lagu bawah suara + SFX yang puncaknya jatuh tepat pada perkataan. Pulang fail bunyi untuk final."""
    import numpy as np
    cfg, src = load(p / "audio.json", {}), p / "cut.mp4"
    if not cfg.get("music") and not cfg.get("sfx"):
        return src
    sr = 48000

    def read(f):
        f = f if Path(f).is_absolute() else p / f
        if not Path(f).exists():
            die(f"bunyi tak jumpa: {f}")
        r = subprocess.run(["ffmpeg", "-v", "error", "-i", str(f), "-vn", "-ac", "2", "-ar", str(sr), "-f", "f32le", "-"], capture_output=True)
        if r.returncode or not r.stdout:
            die(f"bunyi rosak: {f}")
        return np.frombuffer(r.stdout, np.float32).reshape(-1, 2).copy()
    db = lambda v: 10 ** (v / 20)
    n = doc["beats"][-1]["f1"] * sr // FPS
    voice = read("cut.mp4")[:n]
    voice = np.pad(voice, ((0, n - len(voice)), (0, 0)))
    lv = loudness(src)["input_i"]
    if "inf" not in lv:
        voice *= db(-14 - float(lv))
    bed = np.zeros_like(voice)
    m = cfg.get("music")
    if m:
        a = read(m["file"])[int(m.get("start", 0) * sr):]
        if not len(a):
            die("lagu: 'start' melepasi hujung fail")
        li = loudness(p / m["file"])["input_i"]
        a = np.tile(a, (n // len(a) + 1, 1))[:n] * (db(-14 - m.get("under", 16) - float(li)) if "inf" not in li else 0)
        # lagu turun masa orang bercakap, naik balik masa dia diam
        w = sr // 50
        e = np.sqrt(np.add.reduceat((voice ** 2).mean(1), np.arange(0, n, w)) / w)
        talk, g, cur = e > db(-32), [], 0.0
        for x in talk:
            cur += (float(x) - cur) * (0.35 if x else 0.05)
            g.append(cur)
        g = np.interp(np.arange(n), np.arange(len(g)) * w, g)
        a *= db(-m.get("duck", 5) * g)[:, None]
        fo = min(n, int(m.get("fade_out", 0.8) * sr))
        if fo:
            a[-fo:] *= np.linspace(1, 0, fo)[:, None]
        bed += a
    beats = {b["id"]: b for b in doc["beats"]}
    for x in cfg.get("sfx", []):
        b = beats.get(x["beat"]) or die(f"sfx: beat {x['beat']} tak wujud")
        t = 0.0
        if x.get("word"):
            hit = [w["s"] for w in b["words"] if norm(w["w"]) == norm(x["word"])]
            if len(hit) < x.get("n", 1):
                die(f"sfx: \"{x['word']}\" ke-{x.get('n', 1)} tak disebut dalam beat {x['beat']}")
            t = hit[x.get("n", 1) - 1]
        a = read(x["file"])
        if x.get("dur"):
            a = a[:int(x["dur"] * sr)]
            k = min(len(a), sr // 20)
            a[-k:] *= np.linspace(1, 0, k)[:, None]
        pk = np.abs(a).max(1)
        a *= db(x.get("db", -14)) / max(float(pk.max()), 1e-6)
        i = int((b["f0"] / FPS + t + x.get("offset", 0)) * sr) - (int(pk.argmax()) if x.get("align", "peak") == "peak" else 0)
        a, i = a[max(0, -i):], max(0, i)
        a = a[:max(0, n - i)]
        bed[i:i + len(a)] += a
    out = Path(tmp) / "mix.wav"
    r = subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(sr), "-ac", "2", "-i", "-", "-c:a", "pcm_f32le", str(out)],
                       input=(voice + bed).astype(np.float32).tobytes(), capture_output=True, text=False)
    if r.returncode:
        die("campuran bunyi gagal")
    return out


def join(p, doc):
    import numpy as np
    out = p / "final.mp4"
    with tempfile.TemporaryDirectory() as t:
        lst = Path(t) / "l.txt"
        rows = []
        for b in doc["beats"]:
            f = (p / "beats" / f"{b['id']}.mp4").resolve()
            if frames_of(f) != b["f1"] - b["f0"]:
                die(f"beat {b['id']} dah lapuk (potongan berubah). Jalankan render tanpa id.")
            rows.append("file '" + f.as_posix().replace("'", "'\\''") + "'")
        lst.write_text("\n".join(rows), encoding="utf-8")
        snd = mix_audio(p, doc, t)
        m = loudness(snd)
        ln = "anull" if "inf" in m["input_i"] else (
            f"loudnorm=I=-14:TP=-1.5:LRA=11:linear=true:measured_I={m['input_i']}:measured_TP={m['input_tp']}:"
            f"measured_LRA={m['input_lra']}:measured_thresh={m['input_thresh']}:offset={m['target_offset']}")
        ff("-f", "concat", "-safe", "0", "-i", lst, "-i", snd, "-map", "0:v", "-map", "1:a", "-c:v", "copy",
           "-af", ln + ",aresample=192000,alimiter=limit=0.8:level=0:attack=2:release=60:latency=1,aresample=48000", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", out)
    total = doc["beats"][-1]["f1"]
    if frames_of(out) != total:
        die(f"final {frames_of(out)} frame, patut {total}")
    # bunyi final lawan bunyi potongan asal pada setiap sambungan
    sr, x, y = 8000, decode(p / "cut.mp4", 8000), decode(out, 8000)
    worst = 0
    for b in doc["beats"][1:]:
        c = int(b["f0"] / FPS * sr)
        u, v = x[max(0, c - 6000):c + 6000], y[max(0, c - 6000):c + 6000]
        n = min(len(u), len(v))
        if n < 4000 or float(np.abs(u[:n]).max()) < 0.01:
            continue
        q = np.fft.irfft(np.fft.rfft(v[:n], 2 * n) * np.conj(np.fft.rfft(u[:n], 2 * n)))
        k = int(np.argmax(q))
        lag = (k if k < n else k - 2 * n) / sr
        worst = max(worst, abs(lag))
        if abs(lag) > 1 / FPS:
            die(f"bunyi lari {lag * 1000:.0f} ms pada sambungan {b['id']}")
    print(f"SIAP {out}: {total / FPS:.1f}s, {len(doc['beats'])} beat, bunyi lari paling banyak {worst * 1000:.0f} ms")


# ---------------------------------------------------------------- halaman semakan
def page_data(p, mode):
    if mode == "cut":
        import numpy as np
        d, c = load(p / "words.json"), load(p / "cuts.json")
        au = np.abs(decode(d["source"], 8000))
        n = len(au) // 200
        pk = au[:n * 200].reshape(n, 200).max(1) if n else au[:0]
        pk = pk / max(float(pk.max()) if n else 1, 1e-6)
        return {"mode": mode, "name": p.resolve().name, "cuts": c, "words": d["words"], "peaks": [round(float(v), 2) for v in pk], "pps": 40}
    doc = synced(p)
    beats = [{k: b.get(k, "") for k in ("id", "line", "visual", "motion", "needs", "note")} |
             {"s": b["f0"] / FPS, "e": b["f1"] / FPS} for b in doc["beats"]]
    if mode == "board":
        for b in beats:
            f = p / "stills" / f"{b['id']}.jpg"
            b["img"] = "data:image/jpeg;base64," + base64.b64encode(f.read_bytes()).decode() if f.exists() else ""
    return {"mode": mode, "name": p.resolve().name, "beats": beats, "notes": load(p / "notes.json", {"notes": []})["notes"]}


def video_for(p, mode):
    return Path(load(p / "cuts.json")["source"]) if mode == "cut" else p / "final.mp4"


def make_page(p, mode, standalone):
    d = page_data(p, mode)
    d["standalone"] = standalone
    if mode != "board":
        d["video"] = "/video/" + mode
        v = video_for(p, mode)
        if not v.exists():
            die(f"{v} tak ada")
        if standalone:
            kbps = min(900, int(9.5 * 8 * 1024 / max(probe(v)["dur"], 1)) - 48)
            if kbps < 120:
                die("video terlalu panjang untuk satu halaman. Buka di PC dengan 'serve'.")
            with tempfile.TemporaryDirectory() as t:
                o = Path(t) / "v.mp4"
                ff("-i", v, "-vf", "scale='if(gt(iw,ih),-2,480)':'if(gt(iw,ih),480,-2)'", "-c:v", "libx264", "-preset", "veryfast",
                   "-b:v", f"{kbps}k", "-maxrate", f"{kbps}k", "-bufsize", f"{2 * kbps}k", "-g", "30", "-pix_fmt", "yuv420p",
                   "-c:a", "aac", "-b:a", "48k", "-movflags", "+faststart", o)
                d["video"] = "data:video/mp4;base64," + base64.b64encode(o.read_bytes()).decode()
    t = (SKILL / "assets" / "page.html").read_text(encoding="utf-8")
    js = json.dumps(d, ensure_ascii=False).replace("<", "\\u003c")
    return t.replace("/*DATA*/null", js).replace("{{NAME}}", html.escape(d["name"]))


def apply(p, m):
    """Terima hasil halaman: hanya medan yang halaman boleh ubah, semuanya disemak."""
    kind = m.get("kind")
    if kind == "cut":
        c = load(p / "cuts.json")
        segs = [{"s": float(s["s"]), "e": float(s["e"]), "keep": bool(s["keep"]), "reason": str(s.get("reason", ""))[:40],
                 "unsure": bool(s.get("unsure"))} for s in m["segments"]]
        ok = segs and abs(segs[0]["s"]) < .01 and abs(segs[-1]["e"] - c["dur"]) < .05 and \
            all(s["e"] > s["s"] for s in segs) and all(abs(x["e"] - y["s"]) < .002 for x, y in zip(segs, segs[1:]))
        if not ok:
            raise ValueError("senarai potongan tak lengkap")
        c["segments"], c["approved"] = segs, bool(m.get("approved"))
        save(p / "cuts.json", c)
    elif kind == "board":
        doc = load(p / "beats.json")
        for b in doc["beats"]:
            if b["id"] in m["notes"]:
                b["note"] = str(m["notes"][b["id"]])[:2000]
        doc["approved"] = bool(m.get("approved"))
        save(p / "beats.json", doc)
    elif kind == "edit":
        ids = {b["id"] for b in load(p / "beats.json")["beats"]}
        save(p / "notes.json", {"approved": bool(m.get("approved")), "notes": [
            {"beat": n["beat"], "t": round(float(n["t"]), 2), "text": str(n["text"])[:2000], "done": bool(n.get("done"))}
            for n in m["notes"] if n["beat"] in ids]})
    else:
        raise ValueError("jenis tak dikenali")
    return kind


def cmd_page(a):
    p = Path(a.project)
    out = p / f"{a.mode}.html"
    out.write_text(make_page(p, a.mode, True), encoding="utf-8")
    print(f"{out} ({out.stat().st_size / 1e6:.1f} MB). Terbitkan sebagai Artifact; dia salin hasil dan tampal dalam chat, kemudian 'apply'.")


def cmd_apply(a):
    m = json.loads(Path(a.file).read_text(encoding="utf-8-sig"))
    print("Disimpan:", apply(Path(a.project), m), "| lulus" if m.get("approved") else "| belum lulus")


def cmd_serve(a):
    p = Path(a.project)
    hosts = {f"localhost:{a.port}", f"127.0.0.1:{a.port}"}

    class Hd(http.server.BaseHTTPRequestHandler):
        protocol_version = "HTTP/1.1"

        def log_message(self, *_):
            pass

        def out(self, code, body, ct="text/plain; charset=utf-8"):
            body = body.encode() if isinstance(body, str) else body
            self.send_response(code)
            self.send_header("Content-Type", ct)
            self.send_header("Content-Length", str(len(body)))
            self.send_header("Cache-Control", "no-store")
            self.end_headers()
            self.wfile.write(body)

        def do_GET(self):
            if self.headers.get("Host") not in hosts:
                return self.out(403, "host")
            path = self.path.split("?")[0].strip("/")
            try:
                if path in ("", "cut", "board", "edit"):
                    return self.out(200, make_page(p, path or "cut", False), "text/html; charset=utf-8")
                if path in ("video/cut", "video/edit"):
                    return self.video(video_for(p, path[6:]))
            except SystemExit as e:
                return self.out(409, str(e))
            except (ConnectionError, BrokenPipeError):
                return
            self.out(404, "tiada")

        def video(self, f):
            size = f.stat().st_size
            m = re.match(r"bytes=(\d*)-(\d*)$", self.headers.get("Range", ""))
            s, e = 0, size - 1
            if m and (m[1] or m[2]):
                s = int(m[1]) if m[1] else max(0, size - int(m[2]))
                e = min(int(m[2]), size - 1) if m[1] and m[2] else size - 1
            if s > e:
                return self.out(416, "")
            self.send_response(206 if m else 200)
            self.send_header("Content-Type", "video/mp4")
            self.send_header("Accept-Ranges", "bytes")
            self.send_header("Content-Length", str(e - s + 1))
            if m:
                self.send_header("Content-Range", f"bytes {s}-{e}/{size}")
            self.end_headers()
            with open(f, "rb") as h:
                h.seek(s)
                left = e - s + 1
                while left:
                    c = h.read(min(1 << 18, left))
                    if not c:
                        break
                    self.wfile.write(c)
                    left -= len(c)

        def do_POST(self):
            n = int(self.headers.get("Content-Length") or 0)
            if self.headers.get("Host") not in hosts or self.headers.get("Content-Type") != "application/json" or n > 5_000_000:
                self.close_connection = True
                return self.out(403, "ditolak")
            try:
                self.out(200, apply(p, json.loads(self.rfile.read(n))))
            except (ValueError, KeyError, TypeError, SystemExit) as e:
                self.out(400, str(e))

    s = http.server.ThreadingHTTPServer(("127.0.0.1", a.port), Hd)
    print(f"http://localhost:{a.port}/cut  /board  /edit", flush=True)
    s.serve_forever()


# ---------------------------------------------------------------- 5 templat
def cmd_template(a):
    if not re.fullmatch(r"[\w-]+", a.name):
        die("nama templat: huruf, nombor, - sahaja")
    p, t = Path(a.project), SKILL / "templates" / a.name
    if t.exists() and not a.force:
        die(f"templat {a.name} dah ada. --force untuk ganti.")
    (t / "graphics").mkdir(parents=True, exist_ok=True)
    shutil.copy(p / "style.css", t / "style.css")
    for i in a.ids:
        shutil.copy(p / "beats" / i / "graphic.html", t / "graphics" / f"{i}.html")
    print(f"Disimpan: {t}. Guna: init <projek> --template {a.name}")


def main():
    for s in (sys.stdout, sys.stderr):
        s.reconfigure(encoding="utf-8", errors="replace")
    ap = argparse.ArgumentParser(description=__doc__)
    sub = ap.add_subparsers(dest="cmd", required=True)

    def c(name, fn, project=True):
        x = sub.add_parser(name)
        x.set_defaults(fn=fn)
        if project:
            x.add_argument("project")
        return x
    c("doctor", cmd_doctor, False)
    c("init", cmd_init).add_argument("--template", default="asas")
    x = c("transcribe", cmd_transcribe)
    x.add_argument("video")
    x.add_argument("--lang", help="ms, en, ... (kosong = teka)")
    x.add_argument("--model", default="small")
    x = c("roughcut", cmd_roughcut)
    x.add_argument("--gap", type=float, default=0.45, help="senyap lebih lama dari ni dibuang (saat)")
    x.add_argument("--pre", type=float, default=0.08)
    x.add_argument("--post", type=float, default=0.14)
    x.add_argument("--force", action="store_true")
    c("cut", cmd_cut)
    c("stills", cmd_stills).add_argument("ids", nargs="*")
    x = c("render", cmd_render)
    x.add_argument("ids", nargs="*")
    x.add_argument("--quality", default="looks", choices=["draft", "looks", "delivery"])
    x.add_argument("--force", action="store_true", help="langkau semakan lulus (ujian sahaja)")
    c("page", cmd_page).add_argument("mode", choices=["cut", "board", "edit"])
    c("apply", cmd_apply).add_argument("file")
    c("serve", cmd_serve).add_argument("--port", type=int, default=5188)
    x = c("template", cmd_template)
    x.add_argument("name")
    x.add_argument("ids", nargs="*", help="beat yang grafiknya nak disimpan")
    x.add_argument("--force", action="store_true")
    a = ap.parse_args()
    if getattr(a, "project", None):
        a.project = str(Path(a.project).resolve())
    a.fn(a)


if __name__ == "__main__":
    main()
