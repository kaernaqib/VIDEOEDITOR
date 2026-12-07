"""Reel cerita 9:16 dari footage menegak (gaya Utama, versi skrin penuh).

usage: PY story_reel.py data/edit_rNN.json --src FOLDER_FOOTAGE --work FOLDER_KERJA [--words data/words.json]

edit json: {id, out, headline:[baris putih, baris ungu], music: emotive|piano|none,
  shots:[{c: "3611" (nombor IMG), in, out, vol, subs: bool, look: film|bw, flash: film|bw,
          punch:[t dalam shot], kw:[{at, dur, text}], text:[{at, dur, small, big}]}]}

Susun atur (Utama, 20 Nov): hook 2 baris Anton putih + ungu #CA00FF di atas (y 375 / 482) dengan
gradien gelap; subtitle 1-3 perkataan putih + satu perkataan ungu #A773F8 bercahaya pada 76% tinggi
(paras dada, bawah muka); teks naratif di zon bawah bila tiada cakap; kata kunci kuning #F6D34A pop
dengan punch-in 1.25x; kilat hitam putih / sepia; SFX dijana (thud, pop, whoosh); muzik dijana,
direndahkan bila ada cakap; -14 LUFS.
"""
import argparse, glob, json, os, shutil, subprocess, sys
from pathlib import Path

import numpy as np
from PIL import Image

REPO = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO / "skills" / "clipper-agent" / "scripts"))
sys.path.insert(0, str(REPO / "skills" / "cinematic-quote" / "scripts"))
import stylefx  # noqa: E402

W, H, FPS = 1080, 1920, 30
PURPLE_HOOK, PURPLE_SUB, YELLOW = "#CA00FF", "#A773F8", "#F6D34A"
SUB_Y, KW_Y, NAR_Y = 1466, 1560, 1440


def run(cmd):
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode:
        sys.exit("ffmpeg gagal:\n" + " ".join(cmd) + "\n" + r.stderr[-3000:])
    return r.stdout


def has_audio(p):
    return bool(run(["ffprobe", "-v", "error", "-select_streams", "a", "-show_entries", "stream=index", "-of", "csv=p=0", p]).strip())


def find_src(src, c):
    m = sorted(glob.glob(os.path.join(src, f"*IMG_{c}.*")))
    m = [x for x in m if not x.upper().endswith(".JPG")]
    if not m:
        sys.exit(f"klip IMG_{c} tak jumpa dalam {src}")
    return m[0]


def find_img(dirs, c):
    for d in dirs:
        m = sorted(glob.glob(os.path.join(d, f"*IMG_{c}.JPG")) + glob.glob(os.path.join(d, f"*IMG_{c}.jpg")))
        if m:
            return m[0]
    sys.exit(f"gambar IMG_{c}.JPG tak jumpa dalam {dirs}")


def ass_col(hexc, a=0):
    h = hexc.lstrip("#")
    return f"&H{a:02X}{h[4:6]}{h[2:4]}{h[0:2]}".upper()


def ts(t):
    t = max(0, t)
    return f"{int(t // 3600)}:{int(t % 3600 // 60):02d}:{t % 60:05.2f}"


def wrap(s, n=22):
    """Pecah baris panjang (teks naratif 80 px muat ~24 aksara dalam 1080 px)."""
    out = []
    for line in s.split("\n"):
        cur = ""
        for w in line.split(" "):
            if cur and len(cur) + 1 + len(w) > n:
                out.append(cur); cur = w
            else:
                cur = f"{cur} {w}".strip()
        out.append(cur)
    return "\n".join(out)


def esc(s):
    return s.replace("{", "(").replace("}", ")").replace("\n", "\\N")


def segment(sh, src, out, idx):
    """Satu shot -> 1080x1920 30fps, audio stereo 48k, dengan look / kilat / punch-in."""
    d = sh["out"] - sh["in"]
    nf = int(round(d * FPS))
    look = sh.get("look")
    v = ("fps=30,scale=2160:3840:force_original_aspect_ratio=increase,crop=2160:3840,setsar=1,"
         "eq=contrast=1.05:saturation=1.10")
    if look == "film":
        v += ",colorchannelmixer=.393:.769:.189:0:.349:.686:.168:0:.272:.534:.131,eq=contrast=1.12"
    elif look == "bw":
        v += ",hue=s=0,eq=contrast=1.2"
    # punch-in 1.25x: naik 0.15 s, tahan 1.1 s, turun 0.25 s (frame dalam shot)
    z = f"1+0.07*on/{nf}" if sh.get("kb") else "1"     # kb: zum masuk perlahan (gambar pegun)
    for p in sh.get("punch", []):
        a, b = int(p * FPS), int(p * FPS) + int(0.15 * FPS)
        c, e = int((p + 1.1) * FPS), int((p + 1.35) * FPS)
        z = (f"if(between(on,{a},{b}),1+0.25*(on-{a})/{b - a},if(between(on,{b},{c}),1.25,"
             f"if(between(on,{c},{e}),1.25-0.25*(on-{c})/{e - c},{z})))")
    v += f",zoompan=z='{z}':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d=1:s={W}x{H}:fps={FPS}"
    fl = sh.get("flash")
    if fl == "bw":      # kilat hitam putih 0.12 s di awal shot (kejutan)
        v += ",hue=s='if(lt(t,0.12),0,1)'"
    elif fl in ("film", "shutter"):  # kilat putih: imbas kembali / shutter kamera
        v += f",fade=t=in:st=0:d={0.25 if fl == 'film' else 0.18}:color=white"
    v += ",format=yuv420p"
    vol = sh.get("vol", 1.0)
    if sh.get("img"):
        inputs = ["-loop", "1", "-framerate", str(FPS), "-t", f"{d + 0.2:.3f}", "-i", src]
    else:
        inputs = ["-ss", str(sh["in"]), "-t", f"{d + 0.2:.3f}", "-i", src]
    if not sh.get("img") and has_audio(src):
        a = f"[0:a]volume={vol},aresample=48000,aformat=channel_layouts=stereo,apad[a]"
    else:
        inputs += ["-f", "lavfi", "-t", f"{d + 0.2:.3f}", "-i", "anullsrc=r=48000:cl=stereo"]
        a = "[1:a]anull[a]"
    run(["ffmpeg", "-v", "error", "-y", *inputs, "-filter_complex", f"[0:v]{v}[v];{a}",
         "-map", "[v]", "-map", "[a]", "-frames:v", str(nf), "-t", f"{nf / FPS:.4f}",
         "-c:v", "libx264", "-preset", "medium", "-crf", "17", "-c:a", "pcm_s16le", out])
    return nf / FPS


def chunks(words, t0, t1):
    """Perkataan dalam [t0,t1) -> kumpulan 1-3 perkataan (pecah pada jeda > 0.45 s)."""
    ws = [w for w in words if t0 <= w["s"] < t1 and w["w"].strip(".,!?")]
    out, cur = [], []
    for w in ws:
        if cur and (len(cur) == 3 or w["s"] - cur[-1]["e"] > 0.45):
            out.append(cur); cur = []
        cur.append(w)
    if cur:
        out.append(cur)
    return out


def build_ass(E, segs, words, total, path):
    st = [
        "Style: Head,Anton,118,&H00FFFFFF,&H00FFFFFF,&H00000000,&H00000000,0,0,0,0,100,100,1,0,1,7,0,5,40,40,0,1",
        "Style: Sub,Montserrat Black,80,&H00FFFFFF,&H00FFFFFF,&H00000000,&H00000000,0,0,0,0,100,100,0,0,1,6,0,5,60,60,0,1",
        f"Style: Glow,Montserrat Black,80,{ass_col(PURPLE_SUB, 0x60)},&H00FFFFFF,{ass_col(PURPLE_SUB, 0x60)},&H00000000,0,0,0,0,100,100,0,0,1,14,0,5,60,60,0,1",
        "Style: NarBig,Montserrat Black,80,&H00FFFFFF,&H00FFFFFF,&H00000000,&H64000000,0,0,0,0,100,100,0,0,1,5,2,5,70,70,0,1",
        f"Style: NarSmall,Montserrat Black,56,{ass_col(YELLOW)},&H00FFFFFF,&H00000000,&H64000000,0,0,0,0,100,100,2,0,1,4,2,5,70,70,0,1",
        f"Style: Kw,Anton,170,{ass_col(YELLOW)},&H00FFFFFF,&H00000000,&H00000000,0,0,0,0,100,100,1,0,1,8,0,5,40,40,0,1",
        f"Style: KwGlow,Anton,170,{ass_col(YELLOW, 0x70)},&H00FFFFFF,{ass_col(YELLOW, 0x70)},&H00000000,0,0,0,0,100,100,1,0,1,18,0,5,40,40,0,1",
    ]
    ev = []
    h1, h2 = ((E.get("headline") or []) + ["", ""])[:2]
    end = min(total - 0.05, E.get("hook_s", 3.0))   # 7 Dis: hook atas kekal 3 s sahaja
    tail_end = total - 0.05
    if h1: ev.append(f"Dialogue: 5,{ts(0)},{ts(end)},Head,,0,0,0,,{{\\pos(540,375)\\fad(120,250)\\fscx130\\fscy130\\t(0,220,\\fscx100\\fscy100)}}{esc(h1)}")
    if h2: ev.append(f"Dialogue: 5,{ts(0.4)},{ts(end)},Head,,0,0,0,,{{\\pos(540,482)\\c{ass_col(PURPLE_HOOK)}\\fad(120,250)\\fscx130\\fscy130\\t(0,220,\\fscx100\\fscy100)}}{esc(h2)}")
    sfx = [("thud", 0.0)] * bool(h1) + [("thud", 0.4)] * bool(h2)
    speech = []
    for sh, (t0, dur) in zip(E["shots"], segs):
        kws = [(t0 + k["at"], t0 + k["at"] + k["dur"]) for k in sh.get("kw", [])]
        for k in sh.get("kw", []):
            a, b = t0 + k["at"], t0 + k["at"] + k["dur"]
            fs = 170 if len(k["text"]) <= 11 else int(170 * 11 / len(k["text"]))   # muat dalam 1080 px
            pop = f"\\fs{fs}\\fscx220\\fscy220\\t(0,160,\\fscx100\\fscy100)\\t(160,260,\\frz-3)\\t(260,360,\\frz2)\\t(360,440,\\frz0)"
            ev.append(f"Dialogue: 6,{ts(a)},{ts(b)},KwGlow,,0,0,0,,{{\\pos(540,{KW_Y})\\blur12{pop}\\fad(0,150)}}{esc(k['text'])}")
            ev.append(f"Dialogue: 7,{ts(a)},{ts(b)},Kw,,0,0,0,,{{\\pos(540,{KW_Y}){pop}\\fad(0,150)}}{esc(k['text'])}")
            sfx.append(("pop", a))
        for p in sh.get("punch", []):
            sfx.append(("thud", t0 + p))
        if sh.get("flash") == "shutter":
            sfx.append(("click", t0))
        elif sh.get("flash"):
            sfx.append(("whoosh", max(0, t0 - 0.08)))
        for x in sh.get("text", []):
            a, b = t0 + x["at"], min(t0 + x["at"] + x["dur"], tail_end)
            yb = NAR_Y + (30 if x.get("small") else 0)
            big = wrap(x.get("big", ""))
            nl = big.count("\n")                       # baris tambahan: tolak label kecil ke atas
            if x.get("small"):
                ev.append(f"Dialogue: 4,{ts(a)},{ts(b)},NarSmall,,0,0,0,,{{\\pos(540,{yb - 88 - 48 * nl})\\fad(200,200)}}{esc(x['small'])}")
            if big:
                ev.append(f"Dialogue: 4,{ts(a)},{ts(b)},NarBig,,0,0,0,,{{\\pos(540,{yb})\\fad(200,200)}}{esc(big)}")
        if sh.get("subs") and sh["c"] in words:
            for grp in chunks(words[sh["c"]], sh["in"], sh["out"]):
                a = t0 + grp[0]["s"] - sh["in"]
                b = t0 + max(grp[-1]["e"] - sh["in"], grp[0]["s"] - sh["in"] + 0.5) + 0.15
                b = min(b, t0 + dur)
                speech.append((a, b))
                if any(a < kb and b > ka for ka, kb in kws):
                    continue                      # kata kunci ganti subtitle pada saat yang sama
                toks = [w["w"].strip(".,!?").upper() for w in grp]
                hi = max(range(len(toks)), key=lambda i: len(toks[i]))
                plain = " ".join(toks)
                rich = " ".join(f"{{\\c{ass_col(PURPLE_SUB)}}}{t}{{\\c&H00FFFFFF&}}" if i == hi else t for i, t in enumerate(toks))
                anim = "\\fscx115\\fscy115\\t(0,120,\\fscx100\\fscy100)"
                ev.append(f"Dialogue: 2,{ts(a)},{ts(b)},Glow,,0,0,0,,{{\\pos(540,{SUB_Y})\\blur10{anim}}}{esc(plain)}")
                ev.append(f"Dialogue: 3,{ts(a)},{ts(b)},Sub,,0,0,0,,{{\\pos(540,{SUB_Y}){anim}}}{rich}")
    head = ("[Script Info]\nScriptType: v4.00+\nPlayResX: 1080\nPlayResY: 1920\nWrapStyle: 2\nScaledBorderAndShadow: yes\n\n"
            "[V4+ Styles]\nFormat: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, "
            "Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding\n"
            + "\n".join(st) + "\n\n[Events]\nFormat: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text\n")
    Path(path).write_text(head + "\n".join(ev) + "\n", encoding="utf-8")
    return sfx, speech


def gradient_png(path):
    a = np.zeros((H, W, 4), np.uint8)
    y = np.arange(H)[:, None]
    bot = np.clip((y - 1300) / 300, 0, 1) * 0.45            # gelap lembut di zon subtitle sahaja
    a[..., 3] = (bot * 255).astype(np.uint8)                # 7 Dis: dia minta buang gelap di atas
    Image.fromarray(a, "RGBA").save(path)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("edit"); ap.add_argument("--src", required=True); ap.add_argument("--work", required=True)
    ap.add_argument("--img", help="folder gambar JPG (Live Photo); lalai = --src")
    ap.add_argument("--words", default=str(Path(__file__).resolve().parents[1] / "data" / "words.json"))
    A = ap.parse_args()
    E = json.load(open(A.edit, encoding="utf-8"))
    words = json.load(open(A.words, encoding="utf-8"))
    work = Path(A.work) / f"r{E['id']}"
    work.mkdir(parents=True, exist_ok=True)
    fonts = work / "fonts"; fonts.mkdir(exist_ok=True)
    for f in ("Anton-Regular.ttf", "Montserrat-Black.ttf"):
        shutil.copy(REPO / "skills" / "clipper-agent" / "fonts" / f, fonts / f)

    segs, t, lst = [], 0.0, []
    for i, sh in enumerate(E["shots"]):
        p = work / f"s{i:02d}.mov"
        key = json.dumps(sh, sort_keys=True)
        kf = work / f"s{i:02d}.json"
        if p.exists() and kf.exists() and kf.read_text() == key:   # shot sama: guna semula
            d = float(run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(p)]))
            d = round(d * FPS) / FPS
        else:
            srcf = find_img([A.img or A.src, A.src], sh["c"]) if sh.get("img") else find_src(A.src, sh["c"])
            d = segment(sh, srcf, str(p), i)
            kf.write_text(key)
        segs.append((t, d)); t += d
        lst.append(f"file '{p.name}'")
        print(f"  shot {i + 1:02d} IMG_{sh['c']} {d:.1f}s", flush=True)
    total = t
    (work / "list.txt").write_text("\n".join(lst) + "\n")
    run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", str(work / "list.txt"), "-c", "copy", str(work / "joined.mov")])

    sfx, speech = build_ass(E, segs, words, total, work / "text.ass")
    gradient_png(work / "grad.png")

    # muzik dijana + ducking bila ada cakap
    inputs = ["-i", str(work / "joined.mov"), "-i", str(work / "grad.png")]
    filt = [f"[0:v][1:v]overlay=0:0,ass={work / 'text.ass'}:fontsdir={fonts}[v]"]
    mix = ["[0:a]"]
    n = 2
    if E.get("music", "emotive") != "none":
        from cinematic_quote import make_music
        mpath = work / "music.wav"
        if not mpath.exists():
            make_music(E.get("music", "emotive"), total, str(mpath))
        duck = "+".join(f"between(t,{a - 0.3:.2f},{b + 0.3:.2f})" for a, b in speech) or "0"
        inputs += ["-i", str(mpath)]
        filt.append(f"[{n}:a]atrim=0:{total:.3f},volume='if({duck},0.10,0.32)':eval=frame,"
                    f"afade=t=in:d=1.5,afade=t=out:st={total - 2:.2f}:d=2[m]")
        mix.append("[m]"); n += 1
    sd = stylefx.make_sfx(work / "sfx")
    gain = {"thud": 0.45, "pop": 0.35, "whoosh": 0.4, "click": 0.6}
    for k, (name, at) in enumerate(sfx):
        inputs += ["-i", str(sd / f"{name}.wav")]
        ms = int(at * 1000)
        filt.append(f"[{n}:a]aresample=48000,aformat=channel_layouts=stereo,volume={gain[name]},adelay={ms}|{ms}[x{k}]")
        mix.append(f"[x{k}]"); n += 1
    filt.append(f"{''.join(mix)}amix=inputs={len(mix)}:duration=first:normalize=0,loudnorm=I=-14:TP=-1.5:LRA=11,aresample=48000[a]")
    out = Path(A.work) / E["out"]
    out.parent.mkdir(parents=True, exist_ok=True)
    run(["ffmpeg", "-v", "error", "-y", *inputs, "-filter_complex", ";".join(filt), "-map", "[v]", "-map", "[a]",
         "-t", f"{total:.3f}", "-c:v", "libx264", "-preset", "slow", "-crf", "18", "-pix_fmt", "yuv420p",
         "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", str(out)])
    # loudnorm satu laluan selalu rendah ~1 dB: ukur, kemudian betulkan gain ke -14 LUFS
    r = subprocess.run(["ffmpeg", "-hide_banner", "-i", str(out), "-af", "ebur128", "-f", "null", "-"], capture_output=True, text=True).stderr
    I = float(r.rsplit("I:", 1)[1].split("LUFS")[0])
    if abs(I + 14) > 0.4:
        tmp = out.with_suffix(".tmp.mp4")
        run(["ffmpeg", "-v", "error", "-y", "-i", str(out), "-c:v", "copy", "-af", f"volume={-14 - I:.2f}dB,alimiter=limit=0.89",
             "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", str(tmp)])
        tmp.replace(out)
    print(out, f"{total:.1f}s", f"(loudness asal {I} LUFS)")


if __name__ == "__main__":
    main()
