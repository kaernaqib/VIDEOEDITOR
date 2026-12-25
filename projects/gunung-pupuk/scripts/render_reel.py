"""(Disalin dari projects/bukit-penarikan; tambah medan "eq" per segmen untuk klip malam.)
Render satu reel vlog menegak (footage 9:16) dalam gaya Utama.
python render_reel.py reel.json <folder footage> <folder kerja> <out.mp4>
Gaya: hook FR-01 (kuning bertindan + thud), caption Anton putih y 76% dengan satu kata kuning (*kata*),
KW-01 kata kunci kuning bawah (pop), TR-02 punch-in 1.25x, TR-01/TR-03 kilat bw/filem (whoosh),
zoom potongan 1.08x, muzik dijana (cinematic-quote make_music), -14 LUFS.
Masa dalam reel.json ikut masa fail sumber."""
import json, os, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, "..", "..", "..")
sys.path.insert(0, os.path.join(ROOT, "skills", "clipper-agent", "scripts"))
sys.path.insert(0, os.path.join(ROOT, "skills", "cinematic-quote", "scripts"))
import stylefx  # noqa: E402
from cinematic_quote import make_music  # noqa: E402

W, H, FPS = 1080, 1920, 30
YEL = "#f6d34a"


def make_extra_sfx(d):
    """SFX kelakar dijana kod: shutter (kamera), boing, ding, scratch (record scratch)."""
    import wave, numpy as np
    SR = 48000; rng = np.random.default_rng(3)
    def w(name, x):
        p = os.path.join(str(d), name + ".wav")
        if os.path.exists(p): return
        x = np.clip(x, -1, 1)
        with wave.open(p, "wb") as f:
            f.setnchannels(1); f.setsampwidth(2); f.setframerate(SR); f.writeframes((x * 32767).astype(np.int16).tobytes())
    def env(n, a, k):
        t = np.arange(n) / SR; return np.minimum(1, t / a) * np.exp(-t * k)
    n = int(0.16 * SR); x = rng.standard_normal(n) * env(n, 0.0004, 70) * 0.6
    x[int(0.07 * SR):] += rng.standard_normal(n - int(0.07 * SR)) * env(n - int(0.07 * SR), 0.0004, 90) * 0.5
    w("shutter", x)
    n = int(0.5 * SR); t = np.arange(n) / SR
    f = 180 + 260 * np.sin(2 * np.pi * 9 * t) * np.exp(-t * 4) + 120 * t
    w("boing", 0.8 * np.sin(2 * np.pi * np.cumsum(f) / SR) * env(n, 0.003, 5))
    n = int(0.9 * SR); t = np.arange(n) / SR
    w("ding", 0.5 * (np.sin(2 * np.pi * 1568 * t) + 0.5 * np.sin(2 * np.pi * 2352 * t)) * env(n, 0.002, 5))
    n = int(0.35 * SR); t = np.arange(n) / SR
    f = 900 * (1 - t / t[-1]) ** 2 + 80
    w("scratch", 0.6 * np.sign(np.sin(2 * np.pi * np.cumsum(f) / SR)) * env(n, 0.005, 6) * 0.5 + rng.standard_normal(n) * env(n, 0.001, 12) * 0.15)


def run(c):
    subprocess.run(c, check=True)


def has_audio(p):
    r = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "a", "-show_entries", "stream=index", "-of", "csv=p=0", p], capture_output=True, text=True)
    return bool(r.stdout.strip())


def seg_filter(sg):
    d = sg["out"] - sg["in"]
    z = ["1" if sg.get("nopop") else "1+0.08*max(0\\,1-t/0.3)"]
    for p in sg.get("punch", []):
        lt = p - sg["in"]
        z.append(f"1+0.25*min(1\\,max(0\\,(t-{lt:.2f})/0.15))*lt(t\\,{lt + 1.25:.2f})")
    Z = z[0]
    for e in z[1:]:  # max() ffmpeg cuma 2 argumen: rantai
        Z = f"max({Z}\\,{e})"
    if sg.get("fit"):  # landskap: kecilkan penuh lebar, latar kabur atas & bawah (muka tak besar sangat)
        base = (f"split[bg][fg];[bg]scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},boxblur=30:3,eq=brightness=-0.08[bgb];"
                f"[fg]scale={W}:-2[fgs];[bgb][fgs]overlay=(W-w)/2:(H-h)/2")
    else:
        base = f"scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H}"
    f = [base,
         f"scale=w='trunc({W}*({Z})/2)*2':h='trunc({H}*({Z})/2)*2':eval=frame", f"crop={W}:{H}"]
    if sg.get("eq"):  # cerahkan klip gelap (malam)
        f.append("eq=" + sg["eq"])
    for t, _w, kind in sg.get("flash", []):
        lt = t - sg["in"]
        en = f"enable='between(t,{lt:.2f},{lt + 1.2:.2f})'"
        if kind == "film":
            f.append(f"colorchannelmixer=.393:.769:.189:0:.349:.686:.168:0:.272:.534:.131:{en}")
            f.append(f"eq=contrast=1.15:{en}")
        else:
            f.append(f"hue=s=0:{en}")
            f.append(f"eq=contrast=1.2:{en}")
        f.append(f"drawbox=c=white@0.85:t=fill:enable='between(t,{lt:.2f},{lt + 0.12:.2f})'")
    f += ["setsar=1", f"fps={FPS}", "format=yuv420p"]
    return ",".join(f), d


def esc(s):
    return s.replace("{", "(").replace("}", ")")


def cap_text(s):
    out, on = "", False
    for part in s.split("*"):
        if on:
            out += "{\\c" + stylefx.ass_color(YEL) + "&}" + part + "{\\c&H00FFFFFF&}"
        else:
            out += part
        on = not on
    return out


def main(spec_p, src, work, out):
    S = json.load(open(spec_p, encoding="utf-8"))
    work = os.path.abspath(work)
    os.makedirs(work, exist_ok=True)
    segs, off = [], 0.0
    hook_lines, pops, flashes, subs, sfx = [], [], [], [], []
    for t, line in zip([0.1, 0.5, 0.9], S["hook"]):
        hook_lines.append((t, line)); sfx.append(("thud", t))
    for i, sg in enumerate(S["segments"]):
        vf, d = seg_filter(sg)
        p = os.path.join(work, f"s{i:02d}.mp4")
        inp = os.path.join(src, sg["src"])
        cmd = ["ffmpeg", "-v", "error", "-y", "-ss", str(sg["in"]), "-to", str(sg["out"]), "-i", inp]
        if not has_audio(inp):
            cmd += ["-f", "lavfi", "-t", str(d), "-i", "anullsrc=r=48000:cl=stereo", "-map", "0:v", "-map", "1:a"]
        cmd += ["-vf", vf, "-af", "aresample=48000,aformat=channel_layouts=stereo,afade=t=in:d=0.08",
                "-c:v", "libx264", "-preset", "fast", "-crf", "18", "-c:a", "aac", "-b:a", "192k", "-t", f"{d:.3f}", p]
        if os.environ.get("REUSE") != "1" or not os.path.exists(p):
            run(cmd)
        segs.append(p)
        g = lambda t: off + t - sg["in"]
        for t, w in sg.get("kw", []):
            pops.append((g(t), w)); sfx.append(("pop", g(t)))
        for t in sg.get("punch", []):
            sfx.append(("thud", g(t)))
        for t, name in sg.get("sfx", []):
            sfx.append((name, g(t)))
        for t, w, kind in sg.get("flash", []):
            flashes.append({"t": g(t), "word": w, "kind": kind}); sfx.append(("whoosh", max(0, g(t) - 0.08)))
        ss = sg.get("subs", [])
        for k, s in enumerate(ss):
            t0 = s[0]
            t1 = s[2] if len(s) > 2 else (ss[k + 1][0] if k + 1 < len(ss) else sg["out"])
            subs.append((g(max(t0, sg["in"])), g(min(t1, sg["out"])) - 0.02, s[1]))
        off += d
    dur = off
    lst = os.path.join(work, "list.txt")
    open(lst, "w").write("".join(f"file '{p}'\n" for p in segs))
    body = os.path.join(work, "body.mp4")
    run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", lst, "-c", "copy", body])

    st = {"accent": YEL, "stack": {"y_frac": 0.06, "scale_in": [1.35, 1.0]}, "kw": {"hold_s": 2.0, "scale_in": [2.2, 1.0]}}
    fx = {"hook_lines": hook_lines, "hook_end": S.get("hook_end", 4.0), "pops": pops, "flashes": flashes}
    ev = stylefx.ass_events(fx, st, W, H, dur)
    for t0, t1, s in subs:
        ev.append(f"Dialogue: 2,{stylefx.ats(t0)},{stylefx.ats(t1)},Cap,,0,0,0,,"
                  f"{{\\an5\\pos({W // 2},{int(H * 0.76)})\\fscx110\\fscy110\\t(0,90,\\fscx100\\fscy100)}}{cap_text(esc(s))}")
    ass = os.path.join(work, "fx.ass")
    with open(ass, "w", encoding="utf-8") as f:
        f.write(f"[Script Info]\nScriptType: v4.00+\nPlayResX: {W}\nPlayResY: {H}\nWrapStyle: 2\n\n[V4+ Styles]\n"
                "Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding\n"
                + stylefx.ass_styles(st)
                + "Style: Cap,Anton,92,&H00FFFFFF,&H00FFFFFF,&H00000000,&H78000000,0,0,0,0,100,100,1,0,1,6,3,5,60,60,0,1\n"
                "\n[Events]\nFormat: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text\n" + "\n".join(ev) + "\n")

    sd = stylefx.make_sfx(os.path.join(work, "sfx"))
    make_extra_sfx(sd)
    mus = os.path.join(work, "music.wav")
    make_music(S["music"]["preset"], dur, mus)
    ins = ["-i", body, "-i", mus]
    fc = [f"[1:a]volume={S['music']['gain']}[m]"]
    mix = ["[0:a]", "[m]"]
    for j, (name, t) in enumerate(sfx):
        ins += ["-i", os.path.join(str(sd), f"{name}.wav")]
        ms = int(t * 1000)
        fc.append(f"[{j + 2}:a]volume=0.35,adelay={ms}|{ms},aformat=channel_layouts=stereo[x{j}]")
        mix.append(f"[x{j}]")
    fc.append("".join(mix) + f"amix=inputs={len(mix)}:normalize=0:duration=first,loudnorm=I=-14:TP=-1.5:LRA=11[a]")
    fc.append(f"[0:v]ass='{ass}'[v]")
    run(["ffmpeg", "-v", "error", "-y", *ins, "-filter_complex", ";".join(fc), "-map", "[v]", "-map", "[a]",
         "-c:v", "libx264", "-preset", "medium", "-crf", "19", "-c:a", "aac", "-b:a", "192k", "-ar", "48000",
         "-movflags", "+faststart", out])
    print(f"siap: {out} ({dur:.1f} s)")


if __name__ == "__main__":
    main(*sys.argv[1:5])
