"""cinematic-quote, mod MOOD: 1-3 shot panjang, quote kecil di atas, grade lembut, muzik ambient.

    python trail_mood.py plan.json

plan.json:
{
  "out": "D:/CLAUDE/kerja/<projek>/trail/mood_01.mp4",
  "footage": "D:/CLAUDE/kerja/<projek>/footage",
  "shots": [{"file": "IMG_1.MOV", "s": 0.0, "d": 12.0}, ...],      # dipotong keras (hard cut)
  "texts": [{"t0": 1.0, "t1": 11.5, "text": "kabus tebal..\\nbaris dua"}, ...],
  "y": 0.22,             # kedudukan teks (pecahan tinggi skrin, dari atas)
  "grade": "soft",       # soft (kabus, pudar) | bright (tepu, golden hour)
  "music": null,         # fail lagu sendiri; null = pad ambient dijana kod
  "orig_vol": 0.35,      # bunyi asal (angin)
  "music_vol": 0.8
}
Klip 16:9 diletak dalam bingkai lebar 2.0x kanvas dengan latar blur (pilihan orang tu: muka jangan besar).
"""
import json, os, subprocess, sys, tempfile, wave
import numpy as np

W, H, FPS = 1080, 1920, 30
FONTS = next(d for d in [os.environ.get("VE_FONTS", ""), "D:/CLAUDE/kerja/_fonts",
                          os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "assets", "fonts")] if d and os.path.isdir(d))
GRADES = {
    # kontras rendah, hitam diangkat, sedikit sejuk dan pudar
    "soft": "eq=contrast=0.93:saturation=0.82:gamma=1.04,curves=all='0/0.06 0.5/0.52 1/0.96',colorbalance=bs=0.04:bm=0.02",
    "bright": "eq=contrast=1.06:saturation=1.18,colorbalance=rh=0.03:mh=0.02",
}


def probe(p):
    r = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v", "-show_entries",
                        "stream=width,height:stream_side_data=rotation", "-of", "json", p],
                       capture_output=True, text=True)
    s = json.loads(r.stdout)["streams"][0]
    w, h = s["width"], s["height"]
    rot = 0
    for sd in s.get("side_data_list", []):
        rot = int(sd.get("rotation", 0))
    if abs(rot) == 90:
        w, h = h, w
    return w, h


def ambient_pad(path, dur, sr=44100):
    """Pad lembut: Am - F - C - G, 4 s satu kord, gelombang sinus + harmonik, fade masuk/keluar."""
    t = np.arange(int(dur * sr)) / sr
    chords = [[220.0, 261.63, 329.63], [174.61, 220.0, 261.63], [196.0, 261.63, 329.63], [196.0, 246.94, 293.66]]
    out = np.zeros_like(t)
    seg = 4.0
    for i in range(int(np.ceil(dur / seg)) + 1):
        f = chords[i % 4]
        a, b = i * seg - 1.0, (i + 1) * seg + 1.0
        m = (t >= a) & (t < b)
        if not m.any():
            continue
        tt = t[m] - a
        env = np.sin(np.pi * np.clip(tt / (b - a), 0, 1)) ** 2
        v = np.zeros_like(tt)
        for fr in f:
            for k, amp in ((1, 1.0), (2, 0.25), (0.5, 0.35)):
                v += amp * np.sin(2 * np.pi * fr * k * tt + 0.3 * np.sin(2 * np.pi * 0.2 * tt))
        out[m] += v * env
    # bunyi berkilau perlahan (nota tinggi pentatonik, jarang)
    rng = np.random.default_rng(7)
    for st in np.arange(1.5, dur - 1, 1.7):
        fr = rng.choice([659.25, 783.99, 880.0, 987.77, 1174.66])
        m = (t >= st) & (t < st + 2.5)
        tt = t[m] - st
        out[m] += 0.35 * np.sin(2 * np.pi * fr * tt) * np.exp(-tt * 1.6)
    fade = np.clip(t / 2.0, 0, 1) * np.clip((dur - t) / 2.5, 0, 1)
    out *= fade
    out /= np.abs(out).max() + 1e-9
    out *= 0.5
    st = np.stack([out, np.roll(out, int(0.013 * sr))], 1)  # lebar stereo ringkas
    with wave.open(path, "wb") as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(sr)
        w.writeframes((st * 32767).astype(np.int16).tobytes())


def ass_time(s):
    return f"{int(s // 3600)}:{int(s % 3600 // 60):02d}:{s % 60:05.2f}"


def write_ass(path, texts, y):
    head = f"""[Script Info]
ScriptType: v4.00+
PlayResX: {W}
PlayResY: {H}

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Q,Inter,44,&H00FFFFFF,&H00FFFFFF,&H00000000,&H64000000,0,0,0,0,100,100,0.5,0,1,0,2,8,90,90,0,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
    lines = []
    for x in texts:
        txt = x["text"].replace("\n", "\\N")
        lines.append(f"Dialogue: 0,{ass_time(x['t0'])},{ass_time(x['t1'])},Q,,0,0,0,,"
                     f"{{\\pos({W // 2},{int(H * y)})\\fad(700,600)\\blur0.6}}{txt}")
    open(path, "w", encoding="utf-8").write(head + "\n".join(lines) + "\n")


def main():
    P = json.load(open(sys.argv[1], encoding="utf-8"))
    tmp = tempfile.mkdtemp(prefix="trail_")
    grade = GRADES[P.get("grade", "soft")]
    parts = []
    for i, sh in enumerate(P["shots"]):
        src = os.path.join(P["footage"], sh["file"])
        w, h = probe(src)
        if w > h:  # landskap: bingkai 2.0x kanvas + latar blur
            vf = (f"split[a][b];[a]scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},boxblur=40:4,eq=brightness=-0.15[bg];"
                  f"[b]scale={2 * W}:-2,crop={W}:ih[fg];[bg][fg]overlay=0:(H-h)/2")
        else:
            vf = f"scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H}"
        p = os.path.join(tmp, f"s{i}.mp4")
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", str(sh["s"]), "-t", str(sh["d"]), "-i", src,
                        "-vf", f"{vf},fps={FPS},setsar=1,{grade}", "-af", "aresample=44100,aformat=channel_layouts=stereo",
                        "-c:v", "libx264", "-preset", "fast", "-crf", "16", "-pix_fmt", "yuv420p",
                        "-c:a", "aac", "-b:a", "192k", p], check=True)
        parts.append(p)
    lst = os.path.join(tmp, "l.txt")
    open(lst, "w").write("".join(f"file '{p}'\n" for p in parts))
    cat = os.path.join(tmp, "cat.mp4")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", lst, "-c", "copy", cat], check=True)
    dur = sum(s["d"] for s in P["shots"])

    music = P.get("music")
    if not music:
        music = os.path.join(tmp, "pad.wav")
        ambient_pad(music, dur)
    ass = os.path.join(tmp, "q.ass")
    write_ass(ass, P.get("texts", []), P.get("y", 0.22))
    ass_f = ass.replace("\\", "/").replace(":", "\\:")
    fonts_f = FONTS.replace(":", "\\:")
    os.makedirs(os.path.dirname(P["out"]), exist_ok=True)
    fc = (f"[0:v]subtitles='{ass_f}':fontsdir='{fonts_f}',fade=t=in:d=0.6,fade=t=out:st={dur - 1.2}:d=1.2[v];"
          f"[0:a]volume={P.get('orig_vol', 0.35)}[o];[1:a]volume={P.get('music_vol', 0.8)},atrim=0:{dur}[m];"
          f"[o][m]amix=inputs=2:duration=first:normalize=0,afade=t=out:st={dur - 1.5}:d=1.5,loudnorm=I=-14:TP=-1.5:LRA=11[a]")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", cat, "-i", music, "-filter_complex", fc,
                    "-map", "[v]", "-map", "[a]", "-c:v", "libx264", "-preset", "medium", "-crf", "18",
                    "-pix_fmt", "yuv420p", "-r", str(FPS), "-c:a", "aac", "-b:a", "192k", "-ar", "44100",
                    "-movflags", "+faststart", P["out"]], check=True)
    print(P["out"], round(dur, 2), "s")


if __name__ == "__main__":
    main()
