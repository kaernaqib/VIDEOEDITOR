"""Render satu reel vlog menegak (footage 9:16) dalam gaya Utama.
python render_reel.py reel.json <folder footage> <folder kerja> <out.mp4>
Gaya: hook FR-01 (kuning bertindan + thud), caption Anton putih y 76% dengan satu kata kuning (*kata*),
KW-01 kata kunci kuning bawah (pop), TR-02 punch-in 1.25x, TR-01/TR-03 kilat bw/filem (whoosh),
zoom potongan 1.08x, muzik dijana (cinematic-quote make_music), -14 LUFS.
Masa dalam reel.json ikut masa fail sumber."""
import json, math, os, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, "..", "..", "..")
sys.path.insert(0, os.path.join(ROOT, "skills", "clipper-agent", "scripts"))
sys.path.insert(0, os.path.join(ROOT, "skills", "cinematic-quote", "scripts"))
import stylefx  # noqa: E402
import meme_sfx  # noqa: E402
from cinematic_quote import make_music  # noqa: E402

W, H, FPS = 1080, 1920, 30
YEL = "#f6d34a"


def run(c):
    subprocess.run(c, check=True)


def has_audio(p):
    r = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "a", "-show_entries", "stream=index", "-of", "csv=p=0", p], capture_output=True, text=True)
    return bool(r.stdout.strip())


def seg_filter(sg):
    sp = sg.get("speed", 1.0)
    d = sg["dur"] if ("freeze" in sg or "img" in sg) else (sg["out"] - sg["in"]) / sp
    z0 = sg.get("zoom", 1.0)
    z = [f"{z0}+0.08*max(0\\,1-t/0.3)"] if "img" not in sg else [f"{z0}+0.07*t/{d:.2f}"]
    for p in sg.get("punch", []):
        lt = p - sg["in"]
        z.append(f"1+0.25*min(1\\,max(0\\,(t-{lt:.2f})/0.15))*lt(t\\,{lt + 1.25:.2f})")
    Z = z[0]
    for e in z[1:]:  # max() ffmpeg cuma 2 argumen: rantai
        Z = f"max({Z}\\,{e})"
    f = []
    if "face" in sg:  # crop ketat ikut muka pada resolusi asal (keyframe [t_sumber, cx, cy] pecahan frame)
        fz, ks = sg["face"]["zoom"], [(k[0] - sg["in"], k[1], k[2]) for k in sg["face"]["keys"]]
        def lerp(i):
            e = f"{ks[-1][i]}"
            for (t0, *a), (t1, *b) in reversed(list(zip(ks, ks[1:]))):
                e = f"if(lt(t\\,{t1:.2f})\\,{a[i-1]}+({b[i-1]}-{a[i-1]})*max(0\\,(t-{t0:.2f}))/{t1 - t0:.2f}\\,{e})"
            return e
        cw, ch = f"iw/{fz}", f"iw/{fz}*16/9"
        f.append(f"crop=w='{cw}':h='{ch}':x='max(0\\,min(iw-{cw}\\,iw*({lerp(1)})-{cw}/2))'"
                 f":y='max(0\\,min(ih-{ch}\\,ih*({lerp(2)})-{ch}/2))'")
    f += [f"scale={W}:{H}:force_original_aspect_ratio=increase", f"crop={W}:{H}",
         f"scale=w='trunc({W}*({Z})/2)*2':h='trunc({H}*({Z})/2)*2':eval=frame", f"crop={W}:{H}"]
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
    if sp != 1.0:
        f.insert(0, f"setpts=PTS/{sp}")
        f.insert(1, f"framerate=fps={FPS}")
    if sg.get("shutter"):
        f.append("drawbox=c=white@0.9:t=fill:enable='lt(t,0.07)'")
    f += ["setsar=1", f"fps={FPS}", "format=yuv420p"]
    return ",".join(f), d


def prep_image(path, out, fit):
    from PIL import Image, ImageFilter, ImageOps
    im = ImageOps.exif_transpose(Image.open(path)).convert("RGB")
    cw, ch = 2160, 3840
    if not fit:
        im = ImageOps.fit(im, (cw, ch), Image.LANCZOS)
    else:  # gambar landskap: muat penuh di tengah, latar blur dari gambar sama
        bg = ImageOps.fit(im, (cw, ch), Image.LANCZOS).filter(ImageFilter.GaussianBlur(60))
        fg = im.copy(); fg.thumbnail((cw, ch), Image.LANCZOS)
        bg.paste(fg, ((cw - fg.width) // 2, (ch - fg.height) // 2)); im = bg
    im.save(out)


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
    hook_lines, pops, flashes, subs, sfx, titles = [], [], [], [], [], []
    for t, line in zip([0.1, 0.5, 0.9], S["hook"]):
        hook_lines.append((t, line)); sfx.append(("thud", t))
    for i, sg in enumerate(S["segments"]):
        vf, d = seg_filter(sg)
        p = os.path.join(work, f"s{i:02d}.mp4")
        inp = os.path.join(src, sg.get("img") or sg["src"])
        sp = sg.get("speed", 1.0)
        if "img" in sg:
            sg["in"] = 0.0
            still = os.path.join(work, f"s{i:02d}_still.png")
            prep_image(inp, still, sg.get("fit", False))
            cmd = ["ffmpeg", "-v", "error", "-y", "-loop", "1", "-t", str(d), "-i", still,
                   "-f", "lavfi", "-t", str(d), "-i", "anullsrc=r=48000:cl=stereo", "-map", "0:v", "-map", "1:a"]
        elif "freeze" in sg:
            sg["in"] = 0.0
            cmd = ["ffmpeg", "-v", "error", "-y", "-loop", "1", "-t", str(d), "-i", os.path.join(work, f"s{i:02d}_still.png"),
                   "-f", "lavfi", "-t", str(d), "-i", "anullsrc=r=48000:cl=stereo", "-map", "0:v", "-map", "1:a"]
            run(["ffmpeg", "-v", "error", "-y", "-ss", str(sg["freeze"]), "-i", inp, "-frames:v", "1", os.path.join(work, f"s{i:02d}_still.png")])
        else:
            cmd = ["ffmpeg", "-v", "error", "-y", "-ss", str(sg["in"]), "-to", str(sg["out"]), "-i", inp]
        if "freeze" not in sg and "img" not in sg and (sg.get("mute") or not has_audio(inp)):
            cmd += ["-f", "lavfi", "-t", str(d), "-i", "anullsrc=r=48000:cl=stereo", "-map", "0:v", "-map", "1:a"]
        cmd += ["-vf", vf, "-af", (f"atempo={sp}," if sp != 1.0 else "") + "aresample=48000,aformat=channel_layouts=stereo,afade=t=in:d=0.08",
                "-c:v", "libx264", "-preset", "fast", "-crf", "18", "-c:a", "aac", "-b:a", "192k", "-t", f"{d:.3f}", p]
        if os.environ.get("REUSE") != "1" or not os.path.exists(p):
            run(cmd)
        segs.append(p)
        g = lambda t: off + (t - sg["in"]) / sp
        for t, name in sg.get("sfx", []):
            sfx.append((name, g(t)))
        for t, w in sg.get("title", []):
            titles.append((g(t), w))
        if sg.get("chapter"):
            titles.append((off + 0.15, "CHP:" + sg["chapter"], off + min(d, 2.6)))
        if sg.get("clock"):
            titles.append((off + 0.05, "CLK:" + sg["clock"], off + min(d, 2.8)))
        if sg.get("tag"):
            titles.append((off + 0.05, "TAG:" + sg["tag"], off + d - 0.05))
        for t, w in sg.get("kw", []):
            pops.append((g(t), w)); sfx.append(("pop", g(t)))
        for t in sg.get("punch", []):
            sfx.append(("thud", g(t)))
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
    for tt in titles:
        if tt[1].startswith("CHP:"):
            bab, _, nama = tt[1][4:].partition("|")
            ev.append(f"Dialogue: 4,{stylefx.ats(tt[0])},{stylefx.ats(tt[2])},Tag,,0,0,0,,{{\\an5\\pos({W // 2},{int(H * 0.17)})\\fs66\\fad(200,350)}}{bab}")
            ev.append(f"Dialogue: 4,{stylefx.ats(tt[0])},{stylefx.ats(tt[2])},FlashS,,0,0,0,,{{\\an5\\pos({W // 2},{int(H * 0.235)})\\fs170\\fad(200,350)\\fscx115\\fscy115\\t(0,250,\\fscx100\\fscy100)}}{nama}")
        elif tt[1].startswith("CLK:"):
            ev.append(f"Dialogue: 4,{stylefx.ats(tt[0])},{stylefx.ats(tt[2])},Tag,,0,0,0,,{{\\an7\\pos(60,{int(H * 0.05)})\\fs88\\bord4\\fad(150,300)}}{tt[1][4:]}")
        elif tt[1].startswith("TAG:"):
            ev.append(f"Dialogue: 4,{stylefx.ats(tt[0])},{stylefx.ats(tt[2])},Tag,,0,0,0,,{{\\an7\\pos(60,{int(H * 0.33)})}}{tt[1][4:]}")
        else:
            ev.append(f"Dialogue: 4,{stylefx.ats(tt[0])},{stylefx.ats(min(dur, tt[0] + 1.3))},FlashW,,0,0,0,,"
                      f"{{\\an5\\pos({W // 2},{int(H * 0.24)})\\c{stylefx.ass_color(YEL)}&\\fscx130\\fscy130\\t(0,120,\\fscx100\\fscy100)}}{esc(tt[1])}")
    ass = os.path.join(work, "fx.ass")
    with open(ass, "w", encoding="utf-8") as f:
        f.write(f"[Script Info]\nScriptType: v4.00+\nPlayResX: {W}\nPlayResY: {H}\nWrapStyle: 2\n\n[V4+ Styles]\n"
                "Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding\n"
                + stylefx.ass_styles(st)
                + "Style: Tag,Space Mono,54,&H00FFFFFF,&H00FFFFFF,&H00000000,&H78000000,1,0,0,0,100,100,2,0,1,3,2,7,60,60,0,1\n"
                + "Style: Cap,Anton,92,&H00FFFFFF,&H00FFFFFF,&H00000000,&H78000000,0,0,0,0,100,100,1,0,1,6,3,5,60,60,0,1\n"
                "\n[Events]\nFormat: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text\n" + "\n".join(ev) + "\n")

    sd = stylefx.make_sfx(os.path.join(work, "sfx"))
    meme_sfx.make(sd)
    loud = {"trombone": 0.45, "boing": 0.4, "scratch": 0.5, "ding": 0.35, "slide": 0.4}
    mus = os.path.join(work, "music.wav")
    make_music(S["music"]["preset"], float(math.ceil(dur)), mus)  # tempoh pecahan boleh pecahkan make_music
    ins = ["-i", body, "-i", mus]
    fc = [f"[1:a]volume={S['music']['gain']}[m]"]
    mix = ["[0:a]", "[m]"]
    for j, (name, t) in enumerate(sfx):
        ins += ["-i", os.path.join(str(sd), f"{name}.wav")]
        ms = int(t * 1000)
        fc.append(f"[{j + 2}:a]volume={loud.get(name, 0.35)},adelay={ms}|{ms},aformat=channel_layouts=stereo[x{j}]")
        mix.append(f"[x{j}]")
    fc.append("".join(mix) + f"amix=inputs={len(mix)}:normalize=0:duration=first,loudnorm=I=-14:TP=-1.5:LRA=11[a]")
    fc.append(f"[0:v]ass='{ass}'[v]")
    run(["ffmpeg", "-v", "error", "-y", *ins, "-filter_complex", ";".join(fc), "-map", "[v]", "-map", "[a]",
         "-c:v", "libx264", "-preset", "medium", "-crf", "19", "-c:a", "aac", "-b:a", "192k", "-ar", "48000",
         "-movflags", "+faststart", out])
    print(f"siap: {out} ({dur:.1f} s)")


if __name__ == "__main__":
    main(*sys.argv[1:5])
