"""Render a Susun Klip timeline (the page's db doc timelines/<project>) to a 9:16 reel from the full-res originals.

usage: PY render_timeline.py timeline.json library.json out.mp4 [--draft] [--folder DIR]

timeline.json : the doc as ArtifactData returns it ({items:[{clip,in,out,fx,spd,tr}], texts:[{t,d,big,small,sty,anim,pos}]})
library.json  : the page's library doc (folder + clips[{id,name,w,h}])
--draft       : 720x1280, fast encode, for the page's Draf tab. Without it: 1080x1920 final.
--folder DIR  : where the originals are (cloud: the folder prep_footage.py fetch printed). Default: library folder.

Look matches the page preview: portrait fills the frame, landscape sits in the middle over a blurred copy;
fx zin/zout/punch/bw/sepia; photo clips (kind "photo") use the full-res still with a slow zoom-in by default; speed; transition into a clip (flash white / whip blur / fade from black);
text cards as PNG overlays (Montserrat, same sizes as the page: small 2.5% / big 5.4% of height).
"""
import json, os, subprocess, sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter

TL = json.load(open(sys.argv[1], encoding="utf-8"))
TL = TL.get("data", TL)
LIB = json.load(open(sys.argv[2], encoding="utf-8"))
LIB = LIB.get("data", LIB)
OUT = sys.argv[3]
DRAFT = "--draft" in sys.argv
W, H = (720, 1280) if DRAFT else (1080, 1920)
FPS = 30
FONTS = next(d for d in [os.environ.get("VE_FONTS", ""), "D:/CLAUDE/kerja/_fonts",
                          os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "assets", "fonts")] if d and os.path.isdir(d))
CLIPS = {c["id"]: c for c in LIB["clips"]}
FOLDER = sys.argv[sys.argv.index("--folder") + 1] if "--folder" in sys.argv else LIB["folder"]
work = os.path.splitext(OUT)[0] + "_work"
os.makedirs(work, exist_ok=True)
enc = ["-c:v", "libx264", "-preset", "veryfast" if DRAFT else "medium", "-crf", "26" if DRAFT else "18", "-pix_fmt", "yuv420p"]


def photo_still(path, k):
    """Upright full-res JPG of a photo clip (EXIF rotation, HEIC via pillow-heif), long side capped at 2x canvas."""
    from PIL import ImageOps
    out = f"{work}/photo{k:03d}.jpg"
    if os.path.splitext(path)[1].lower() in (".heic", ".heif"):
        import pillow_heif
        pillow_heif.register_heif_opener()
    im = ImageOps.exif_transpose(Image.open(path)).convert("RGB")
    cap = 2 * H
    if max(im.size) > cap:
        r = cap / max(im.size)
        im = im.resize((round(im.width * r), round(im.height * r)), Image.LANCZOS)
    im.save(out, quality=92)
    return out


def run(cmd):
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode:
        sys.exit("ffmpeg gagal:\n" + r.stderr[-2000:])


parts = []
for k, it in enumerate(TL["items"]):
    c = CLIPS[it["clip"]]
    src = os.path.join(FOLDER, c["name"])
    spd = float(it.get("spd") or 1)
    dur = (it["out"] - it["in"]) / spd
    nf = max(1, round(dur * FPS))
    photo = c.get("kind") == "photo"
    fx, tr = it.get("fx", "zin" if photo else "none"), (it.get("tr", "cut") if k else "cut")  # photos: slow zoom by default
    S2 = (W * 2, H * 2)  # work at 2x so zoompan stays smooth
    if c["h"] >= c["w"]:
        base = f"scale={S2[0]}:{S2[1]}:force_original_aspect_ratio=increase,crop={S2[0]}:{S2[1]}"
    else:
        base = (f"split[a][b];[a]scale={S2[0]}:{S2[1]}:force_original_aspect_ratio=increase,crop={S2[0]}:{S2[1]},boxblur=40:4,eq=brightness=-0.12[bg];"
                f"[b]scale={S2[0]}:-2[fg];[bg][fg]overlay=0:(H-h)/2")
    z = "1.0"
    if fx == "zin":
        z = f"1+0.10*on/{nf}"
    elif fx == "zout":
        z = f"1.10-0.10*on/{nf}"
    elif fx == "punch":
        z = "if(lt(on,4),1.18-0.045*on,1.0)"
    vf = (f"setpts=(PTS-STARTPTS)/{spd},fps={FPS},{base},zoompan=z='{z}':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d=1:s={W}x{H}:fps={FPS},"
          f"setsar=1,tpad=stop_mode=clone:stop_duration=2")
    if fx == "bw":
        vf += ",hue=s=0,eq=contrast=1.08"
    elif fx == "sepia":
        vf += ",colorchannelmixer=.393:.769:.189:0:.349:.686:.168:0:.272:.534:.131,eq=contrast=1.05"
    if tr == "flash":
        vf += ",fade=t=in:st=0:d=0.18:color=white"
    elif tr == "fade":
        vf += ",fade=t=in:st=0:d=0.35:color=black"
    elif tr == "whip":
        vf += ",gblur=sigma=30:enable='lt(t,0.16)'"
    p = f"{work}/p{k:03d}.mp4"
    has_a = c.get("audio", True) and not photo
    a_in = (["-f", "lavfi", "-t", f"{dur + 0.5:.3f}", "-i", "anullsrc=r=48000:cl=stereo"])
    if has_a:
        tempo = []
        s = spd
        while s > 2.0:
            tempo.append("atempo=2.0"); s /= 2.0
        tempo.append(f"atempo={s}")
        afc = f"[0:a]asetpts=PTS-STARTPTS,{','.join(tempo)},aresample=48000,aformat=channel_layouts=stereo[a0];[a0][1:a]amix=inputs=2:duration=longest:normalize=0[a]"
    else:
        afc = "[1:a]anull[a]"
    v_in = (["-loop", "1", "-framerate", str(FPS), "-t", f"{(it['out'] - it['in']) + 0.3:.3f}", "-i", photo_still(src, k)] if photo else
            ["-ss", f"{it['in']:.3f}", "-t", f"{(it['out'] - it['in']) + 0.3:.3f}", "-i", src])
    run(["ffmpeg", "-v", "error", "-y"] + v_in + a_in +
        ["-filter_complex", f"[0:v]{vf}[v];{afc}", "-map", "[v]", "-map", "[a]", "-frames:v", str(nf), "-t", f"{nf / FPS:.4f}"] + enc +
        ["-c:a", "aac", "-b:a", "160k", p])
    parts.append(p)
    print(f"{k + 1}/{len(TL['items'])} {c['name']} {dur:.2f}s fx={fx} spd={spd} tr={tr}", flush=True)

lst = f"{work}/list.txt"
open(lst, "w").write("".join(f"file '{os.path.abspath(p)}'\n" for p in parts))
cut = f"{work}/cut.mp4"
run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", lst] + enc + ["-r", str(FPS), "-c:a", "aac", "-b:a", "160k", "-af", "aresample=async=1", cut])
total = sum(round(((it["out"] - it["in"]) / float(it.get("spd") or 1)) * FPS) for it in TL["items"]) / FPS


def font(size, wght):
    f = ImageFont.truetype(f"{FONTS}/Montserrat-VF.ttf", size)
    try:
        f.set_variation_by_axes([wght])
    except Exception:
        pass
    return f


def card(tx, path):
    """Full-frame transparent PNG with the text block centred on its pos line."""
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    sty = tx.get("sty", "hook")
    small, big = tx.get("small", ""), tx.get("big", "")
    s_px, b_px = round(H * 0.025), round(H * 0.054)
    lines = []
    if small:
        lines.append((small, font(s_px, 600), (255, 255, 255), False))
    for ln in big.split("\n") if big else []:
        size = b_px
        while font(size, 800).getlength(ln) > W * 0.88 and size > b_px * 0.45:
            size -= 2
        col = (255, 255, 255) if sty == "putih" else ((12, 12, 12) if sty == "kotak" else (255, 214, 0))
        lines.append((ln, font(size, 800), col, sty == "kotak"))
    gap = round(H * 0.006)
    heights = [sum(f.getmetrics()) for _, f, _, _ in lines]
    block = sum(heights) + gap * (len(lines) - 1)
    yc = H * {"atas": 0.22, "tengah": 0.46, "bawah": 0.72}.get(tx.get("pos", "atas"), 0.22)
    y = yc - block / 2
    shadow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ds = ImageDraw.Draw(shadow)
    for (txt, f, col, box), hgt in zip(lines, heights):
        w = f.getlength(txt)
        x = (W - w) / 2
        if box:
            pad = round(H * 0.016)
            d.rounded_rectangle([x - pad, y - pad * 0.25, x + w + pad, y + hgt + pad * 0.25], radius=round(H * 0.008), fill=(255, 214, 0, 255))
        else:
            ds.text((x, y + H * 0.0035), txt, font=f, fill=(0, 0, 0, 150))
        d.text((x, y), txt, font=f, fill=col + (255,))
        y += hgt + gap
    out = Image.alpha_composite(shadow.filter(ImageFilter.GaussianBlur(H * 0.002)), im)
    out.save(path)


texts = [t for t in TL.get("texts", []) if (t.get("big") or t.get("small")) and t["t"] < total]
inputs, fc, last = ["-i", cut], "", "[0:v]"
for i, tx in enumerate(texts):
    pth = f"{work}/text{i}.png"
    card(tx, pth)
    t0, t1 = float(tx["t"]), min(total, float(tx["t"]) + float(tx["d"]))
    inputs += ["-loop", "1", "-t", f"{total + 1:.2f}", "-i", pth]
    anim = tx.get("anim", "pop")
    chain = f"[{i + 1}:v]format=rgba"
    if anim == "pop":
        # scale 0.6 -> 1 over 0.3 s, around the text's own line
        yc = H * {"atas": 0.22, "tengah": 0.46, "bawah": 0.72}.get(tx.get("pos", "atas"), 0.22)
        chain += (f",scale=w='{W}*(0.6+0.4*min(1,max(0,(t-{t0})/0.3)))':h='{H}*(0.6+0.4*min(1,max(0,(t-{t0})/0.3)))':eval=frame")
        pos = f"x='({W}-w)/2':y='{yc:.0f}-{yc:.0f}*h/{H}'"
    elif anim == "naik":
        pos = f"x=0:y='{H * 0.04:.0f}*(1-min(1,max(0,(t-{t0})/0.3)))'"
    else:
        pos = "x=0:y=0"
    if anim == "taip" and tx.get("big"):
        pos = "x=0:y=0"  # typewriter is approximated with a quick fade in the render
    chain += f",fade=t=in:st={t0}:d={0.3 if anim != 'pop' else 0.15}:alpha=1,fade=t=out:st={max(t0, t1 - 0.15):.3f}:d=0.15:alpha=1[t{i}];"
    fc += chain + f"{last}[t{i}]overlay={pos}:enable='between(t,{t0:.3f},{t1:.3f})':eval=frame[v{i}];"
    last = f"[v{i}]"
if not texts:  # no text cards: pass the video through (a bare [0:v] map clashes with -filter_complex)
    fc += "[0:v]null[vout];"
    last = "[vout]"
fc += "[0:a]loudnorm=I=-14:TP=-1.5:LRA=11[a]"
run(["ffmpeg", "-v", "error", "-y"] + inputs + ["-filter_complex", fc, "-map", last, "-map", "[a]"] + enc +
    ["-c:a", "aac", "-b:a", "160k", "-t", f"{total:.3f}", "-movflags", "+faststart", OUT])
print("done", OUT, f"{total:.2f}s", f"{os.path.getsize(OUT) / 1e6:.1f} MB")
