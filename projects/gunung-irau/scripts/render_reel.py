"""Render one Gunung Irau reel from plan.json (vertical footage, full 9:16).

usage: python render_reel.py plan.json <reel id> <src dir> <out.mp4> [--subs subs.json] [--beat-variant N]

- clips: [name, in, out, note, {speed, zoom, vol, flash, subs:[[in,out,text,hl]] in source time}] from plan.json, file found in <src dir> by IMG number
- footage is portrait (phone, rotated): scale+crop to 1080x1920, 30 fps
- headline: 2 lines Anton (purple #CA00FF / white), top of screen, first 3 s only (--headline-secs), pop in + fade out
- subtitles (optional subs.json: [[t_start, t_end, "text", "highlight word"], ...] on reel time):
  Montserrat ExtraBold, white + one purple #A773F8 word with purple glow, at ~76% height
- audio: ambient from clips + synthesised royalty-free beat (skills/beat-montage/scripts/beat.py), -14 LUFS
"""
import json, os, subprocess, sys, tempfile, argparse

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))
FONTS = os.path.join(ROOT, "skills", "clipper-agent", "fonts")
BEAT = os.path.join(ROOT, "skills", "beat-montage", "scripts", "beat.py")
W, H, FPS = 1080, 1920, 30


def run(cmd):
    subprocess.run(cmd, check=True, stdin=subprocess.DEVNULL)


def find(src, name):
    num = name.split("_")[-1]
    for f in sorted(os.listdir(src)):
        if num in f:
            return os.path.join(src, f)
    raise FileNotFoundError(name)


def ass_time(t):
    h, t = divmod(t, 3600); m, s = divmod(t, 60)
    return f"{int(h)}:{int(m):02d}:{s:05.2f}"


def build_ass(path, headline, subs, total, hsecs=3.0):
    head = f"""[Script Info]
ScriptType: v4.00+
PlayResX: {W}
PlayResY: {H}
WrapStyle: 2

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: H1,Anton,165,&H00FF00CA,&H00FFFFFF,&H00000000,&H96000000,0,0,0,0,100,100,1,0,1,7,4,8,40,40,0,1
Style: H2,Anton,165,&H00FFFFFF,&H00FFFFFF,&H00000000,&H96000000,0,0,0,0,100,100,1,0,1,7,4,8,40,40,0,1
Style: Sub,Montserrat ExtraBold,92,&H00FFFFFF,&H00FFFFFF,&H00F873A7,&H00000000,0,0,0,0,100,100,0,0,1,3,0,5,60,60,0,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
    ev = []
    end = ass_time(min(hsecs, total) if hsecs > 0 else total)
    pop = "\\fscx60\\fscy60\\t(0,180,\\fscx108\\fscy108)\\t(180,300,\\fscx100\\fscy100)\\fad(120,350)"
    ev.append(f"Dialogue: 2,0:00:00.00,{end},H1,,0,0,0,,{{\\pos({W//2},230){pop}}}{headline[0]}")
    ev.append(f"Dialogue: 2,0:00:00.12,{end},H2,,0,0,0,,{{\\pos({W//2},390){pop}}}{headline[1]}")
    for s in subs or []:
        t0, t1, text = s[0], s[1], s[2]
        hl = s[3] if len(s) > 3 else ""
        words = []
        for w in text.split():
            if hl and w.strip(",.!?").lower() == hl.lower():
                words.append(f"{{\\c&HF873A7&}}{w}{{\\c&HFFFFFF&}}")
            else:
                words.append(w)
        body = " ".join(words)
        pos = f"\\pos({W//2},{int(H*0.76)})"
        # glow layer + sharp layer
        ev.append(f"Dialogue: 0,{ass_time(t0)},{ass_time(t1)},Sub,,0,0,0,,{{{pos}\\bord14\\blur12\\3c&HF873A7&\\1a&HFF&\\3a&H70&}}{text}")
        ev.append(f"Dialogue: 1,{ass_time(t0)},{ass_time(t1)},Sub,,0,0,0,,{{{pos}\\bord3\\3c&H000000&}}{body}")
    open(path, "w", encoding="utf-8").write(head + "\n".join(ev) + "\n")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("plan"); ap.add_argument("reel"); ap.add_argument("src"); ap.add_argument("out")
    ap.add_argument("--subs"); ap.add_argument("--beat-variant", type=int, default=3)
    ap.add_argument("--headline-secs", type=float, default=3.0, help="0 = whole reel")
    ap.add_argument("--music-gain", type=float, default=0.32)
    ap.add_argument("--music-offset", type=float, default=0.0, help="start beat.py track at this second (8 = build, drop 8 s later)")
    ap.add_argument("--sfx-gain", type=float, default=1.0)
    ap.add_argument("--bpm", type=float, default=0, help="snap every cut to the beat grid (beat.py is 120)")
    ap.add_argument("--half-beat", action="store_true", help="snap to half beats")
    a = ap.parse_args()
    plan = json.load(open(a.plan, encoding="utf-8"))
    reel = next(r for r in plan["reels"] if r["id"] == a.reel)
    work = tempfile.mkdtemp(prefix=f"irau{a.reel}_")
    parts, clip_subs, sfx_ev, t_cursor = [], [], [], 0.0
    grid = 60.0 / a.bpm / (2 if a.half_beat else 1) if a.bpm else 0
    for i, clip in enumerate(reel["clips"]):
        name, t0, t1 = clip[0], clip[1], clip[2]
        o = clip[4] if len(clip) > 4 and isinstance(clip[4], dict) else {}
        sp, z, vol = float(o.get("speed", 1)), float(o.get("zoom", 1)), float(o.get("vol", 1))
        if grid and o.get("snap", True):   # move the out point so this cut lands on the beat grid
            import math
            src_len = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of",
                                            "csv=p=0", find(a.src, name)], capture_output=True, text=True).stdout)
            end = t_cursor + (t1 - t0) / sp
            tgt = (math.ceil(end / grid - 1e-6) if o.get("subs") else round(end / grid)) * grid
            if tgt <= t_cursor:
                tgt += grid
            nt1 = t0 + (tgt - t_cursor) * sp
            if nt1 > src_len - 0.05:
                tgt = math.floor(end / grid) * grid; nt1 = t0 + (tgt - t_cursor) * sp
            t1 = nt1
        p = os.path.join(work, f"p{i:03d}.mkv")
        nf = max(1, round((t1 - t0) / sp * FPS))          # exact frame count for this part
        dur = nf / FPS
        ns = round(dur * 48000)                           # exact audio samples, same length as the video
        zw, zh = int(W * z) // 2 * 2, int(H * z) // 2 * 2
        vf = (f"scale={zw}:{zh}:force_original_aspect_ratio=increase,crop={W}:{H},"
              f"setpts=PTS/{sp},fps={FPS},setsar=1,format=yuv420p")
        if o.get("flash"):
            vf += ",fade=t=in:st=0:d=0.15:color=white"
        at, r = [], sp
        while r > 2.0:
            at.append("atempo=2.0"); r /= 2.0
        at.append(f"atempo={r:.4f}")
        vf += ",tpad=stop_mode=clone:stop_duration=1"
        af = ("aresample=48000:async=1:first_pts=0,aformat=sample_fmts=s16:channel_layouts=stereo," + ",".join(at)
              + f",volume={vol},apad,atrim=end_sample={ns},asetpts=N/SR/TB")
        # PCM audio in the intermediate parts: no AAC priming delay, so 30 joins cannot drift
        run(["ffmpeg", "-v", "error", "-y", "-ss", f"{t0}", "-t", f"{t1 - t0 + 0.5}", "-i", find(a.src, name),
             "-vf", vf, "-af", af, "-frames:v", str(nf),
             "-c:v", "libx264", "-preset", "fast", "-crf", "18", "-c:a", "pcm_s16le", p])
        parts.append(p)
        if o.get("whoosh"):
            sfx_ev.append(("whoosh", max(0, t_cursor - 0.22), 0.5))
        if o.get("flash") and o.get("shutter", True) and not o.get("whoosh"):
            sfx_ev.append(("shutter", t_cursor, 0.55))
        for nm, st, *g in o.get("sfx", []):   # source-clip seconds
            sfx_ev.append((nm, t_cursor + (st - t0) / sp, g[0] if g else 0.6))
        for sb in o.get("subs", []):   # times in source-clip seconds
            a0, a1 = (sb[0] - t0) / sp + t_cursor, (sb[1] - t0) / sp + t_cursor
            clip_subs.append([max(t_cursor, a0), min(t_cursor + dur, a1)] + list(sb[2:]))
        t_cursor += dur
    lst = os.path.join(work, "list.txt")
    open(lst, "w").write("".join(f"file '{p}'\n" for p in parts))
    base = os.path.join(work, "base.mkv")
    run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", lst, "-c", "copy", base])
    total = round(t_cursor, 3)
    # music: two 60 s beats crossfaded, trimmed to reel length
    b1, b2 = os.path.join(work, "b1.wav"), os.path.join(work, "b2.wav")
    run([sys.executable, BEAT, b1, str(a.beat_variant)])
    run([sys.executable, BEAT, b2, str(a.beat_variant + 1)])
    music = os.path.join(work, "music.wav")
    run(["ffmpeg", "-v", "error", "-y", "-i", b1, "-i", b2, "-filter_complex",
         f"[0]atrim={a.music_offset}:60,asetpts=PTS-STARTPTS[m0];[m0][1]acrossfade=d=4,atrim=0:{total},afade=t=in:d=0.5,afade=t=out:st={max(0, total - 2.5)}:d=2.5",
         music])
    ass = os.path.join(work, "text.ass")
    subs = (json.load(open(a.subs, encoding="utf-8")) if a.subs else []) + clip_subs
    build_ass(ass, reel["headline"], subs, total, a.headline_secs)
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    import sfx as SFX
    sfxw = os.path.join(work, "sfx.wav")
    SFX.track(sfx_ev, total, sfxw)
    # audio and video are rendered separately and muxed at the end: one combined ffmpeg pass dropped
    # ~17 s of audio samples (timestamps stretched), which pushed the sound out of sync with the picture
    mixw = os.path.join(work, "mix.wav")
    run(["ffmpeg", "-v", "error", "-y", "-i", base, "-i", music, "-i", sfxw, "-filter_complex",
         f"[0:a]volume=0.9[amb];[1:a]volume={a.music_gain}[mus];[2:a]volume={a.sfx_gain}[fx];"
         f"[amb][mus][fx]amix=inputs=3:duration=first:normalize=0,loudnorm=I=-14:TP=-1.5:LRA=11,"
         f"aresample=48000,atrim=end_sample={round(total * 48000)}[a]",
         "-map", "[a]", "-c:a", "pcm_s16le", mixw])
    vid = os.path.join(work, "video.mp4")
    run(["ffmpeg", "-v", "error", "-y", "-i", base, "-vf", f"ass={ass}:fontsdir={FONTS}", "-an",
         "-c:v", "libx264", "-preset", "medium", "-crf", "19", vid])
    run(["ffmpeg", "-v", "error", "-y", "-i", vid, "-i", mixw, "-map", "0:v", "-map", "1:a",
         "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", a.out])
    # sanity check: audio samples must cover the whole video
    n = int(subprocess.run(["ffprobe", "-v", "error", "-select_streams", "a:0", "-show_entries", "stream=nb_frames",
                            "-of", "csv=p=0", a.out], capture_output=True, text=True).stdout.strip().strip(","))
    if abs(n * 1024 / 48000 - total) > 0.1:
        raise SystemExit(f"audio length {n * 1024 / 48000:.2f}s != video {total:.2f}s")
    print(a.out, round(total, 1), "s")


if __name__ == "__main__":
    main()
