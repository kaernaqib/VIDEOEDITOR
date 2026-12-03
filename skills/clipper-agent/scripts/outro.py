"""Outro for a rendered clip: thumbnail card (two faces + hook) that pops in over the blurred last frame, with CTA lines.

  python outro.py --clip clips/c01/c01.mp4 --hook "KES BULI DITUTUP?|TENGOK PANGKAT DULU" \
      --face-left frames/guest.png:640,540 --face-right frames/host.png:1010,540 \
      --tag "AIDIDITMYWAY x DR SHAMIR" --top "TONTON EPISOD PENUH" --sub "di YouTube Aididitmyway" \
      --pill "FOLLOW UNTUK KLIP SETERUSNYA" --line "Dibuli? Lapor tanpa nama: antibuli.my" --line "#hentibulimulapeduli" \
      --accent "#feb43f"

Writes next to the clip: <id>_card.png (thumbnail), <id>_outro_only.mp4 and <id>_outro.mp4 (clip + outro, -14 LUFS).
Face args: image path : centre x,y of a 560x1020 crop (source pixels). Needs Pillow + ffmpeg.
"""
import argparse, subprocess, sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance

HERE = Path(__file__).resolve().parent
FONTS = HERE.parent / "fonts"
W, H, FPS = 1080, 1920, 30
CW, CH = 900, 1180


def hexrgb(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def face(spec):
    path, xy = spec.rsplit(":", 1)
    cx, cy = (int(v) for v in xy.split(","))
    im = Image.open(path).convert("RGB")
    im = im.crop((cx - 280, cy - 510, cx + 280, cy + 510)).resize((450, 820), Image.LANCZOS)
    return ImageEnhance.Color(im).enhance(1.15)


def make_card(a, acc):
    card = Image.new("RGB", (CW, CH), (12, 12, 14))
    card.paste(face(a.face_left), (0, 0))
    card.paste(face(a.face_right), (450, 0))
    d = ImageDraw.Draw(card)
    d.rectangle([447, 0, 452, 820], fill=acc)
    grad = Image.new("L", (CW, 300))
    for y in range(300):
        ImageDraw.Draw(grad).line([(0, y), (CW, y)], fill=int(255 * (y / 300) ** 1.4))
    card.paste((12, 12, 14), (0, 540, CW, 840), grad)
    parts = [p.strip() for p in a.hook.split("|") if p.strip()][:2]
    y = 790 if len(parts) > 1 else 860
    for k, txt in enumerate(parts):
        size = 150
        while True:
            f = ImageFont.truetype(str(FONTS / "Anton-Regular.ttf"), size)
            if d.textlength(txt, font=f) <= CW - 70 or size < 50:
                break
            size -= 4
        w = d.textlength(txt, font=f)
        d.text(((CW - w) / 2, y), txt, font=f, fill=acc if k % 2 else (255, 255, 255), stroke_width=8, stroke_fill=(0, 0, 0))
        y += f.size + 18
    if a.tag:
        tag = ImageFont.truetype(str(FONTS / "Montserrat-Black.ttf"), 34)
        w = d.textlength(a.tag, font=tag)
        d.rounded_rectangle([28, 28, 28 + w + 36, 86], radius=29, fill=acc)
        d.text((46, 37), a.tag, font=tag, fill=(17, 17, 17))
    return card


def frames(a, acc, last, card):
    bg = ImageEnhance.Brightness(last.resize((W, H)).filter(ImageFilter.GaussianBlur(28))).enhance(0.35)
    cw, ch = card.size
    mask = Image.new("L", card.size, 0)
    ImageDraw.Draw(mask).rounded_rectangle([0, 0, cw, ch], 34, fill=255)
    frame = Image.new("RGBA", (cw + 16, ch + 16), (0, 0, 0, 0))
    ImageDraw.Draw(frame).rounded_rectangle([0, 0, cw + 15, ch + 15], 40, fill=(255, 255, 255, 255))
    frame.paste(card, (8, 8), mask)
    shadow = Image.new("RGBA", (cw + 80, ch + 80), (0, 0, 0, 0))
    ImageDraw.Draw(shadow).rounded_rectangle([40, 50, cw + 56, ch + 66], 44, fill=(0, 0, 0, 170))
    shadow = shadow.filter(ImageFilter.GaussianBlur(22))
    fb = ImageFont.truetype(str(FONTS / "Montserrat-Black.ttf"), 66)
    fs = ImageFont.truetype(str(FONTS / "Montserrat-ExtraBold.ttf"), 40)
    fp = ImageFont.truetype(str(FONTS / "Montserrat-Black.ttf"), 40)
    cy = 330 + (ch + 16) // 2

    def ease_back(t):
        return 1 + 2.70158 * (t - 1) ** 3 + 1.70158 * (t - 1) ** 2

    def text_c(d, y, txt, f, fill, alpha):
        w = d.textlength(txt, font=f)
        d.text(((W - w) / 2, y), txt, font=f, fill=fill + (alpha,), stroke_width=4, stroke_fill=(0, 0, 0, alpha))

    def fade(t, t0):
        return int(255 * min(1, max(0, (t - t0) / 0.25)))

    for i in range(int(a.dur * FPS)):
        t = i / FPS
        im = bg.copy().convert("RGBA")
        p = min(1, max(0, (t - 0.05) / 0.4))
        s = (0.6 + 0.4 * ease_back(p)) if p < 1 else 1 + 0.03 * (t - 0.45) / (a.dur - 0.45)
        if p > 0:
            fr = frame.resize((int(frame.width * s), int(frame.height * s)), Image.LANCZOS)
            sh = shadow.resize((int(shadow.width * s), int(shadow.height * s)), Image.LANCZOS)
            al = int(255 * min(1, p * 2.5))
            if al < 255:
                fr.putalpha(fr.getchannel("A").point(lambda v: v * al // 255))
            im.alpha_composite(sh, ((W - sh.width) // 2, cy - sh.height // 2))
            im.alpha_composite(fr, ((W - fr.width) // 2, cy - fr.height // 2))
        lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        d = ImageDraw.Draw(lay)
        a1 = fade(t, 0.25)
        if a1 and a.top:
            text_c(d, 150 - int(20 * (1 - a1 / 255)), a.top, fb, (255, 255, 255), a1)
            if a.sub:
                text_c(d, 232, a.sub, fs, acc, a1)
        a2 = fade(t, 0.6)
        if a2 and a.pill:
            w = d.textlength(a.pill, font=fp)
            y = 1560 + int(30 * (1 - a2 / 255))
            d.rounded_rectangle([(W - w) / 2 - 36, y, (W + w) / 2 + 36, y + 76], 38, fill=acc + (a2,))
            d.text(((W - w) / 2, y + 14), a.pill, font=fp, fill=(17, 17, 17, a2))
        a3 = fade(t, 0.9)
        for k, line in enumerate(a.line or []):
            if a3:
                text_c(d, 1680 + 65 * k, line, fs, acc if line.startswith("#") else (255, 255, 255), a3)
        im.alpha_composite(lay)
        yield im.convert("RGB").tobytes()


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--clip", required=True); ap.add_argument("--hook", required=True)
    ap.add_argument("--face-left", required=True); ap.add_argument("--face-right", required=True)
    ap.add_argument("--tag"); ap.add_argument("--top"); ap.add_argument("--sub"); ap.add_argument("--pill")
    ap.add_argument("--line", action="append"); ap.add_argument("--accent", default="#FFE600")
    ap.add_argument("--dur", type=float, default=3.5); ap.add_argument("--xfade", type=float, default=0.3)
    ap.add_argument("--lufs", type=float, default=-14)
    a = ap.parse_args()
    acc = hexrgb(a.accent)
    clip = Path(a.clip); cid = clip.stem
    sys.path.insert(0, str(HERE)); import stylefx
    sfx = stylefx.make_sfx(clip.parent.parent / "_sfx_outro")
    card = make_card(a, acc)
    card.save(clip.with_name(f"{cid}_card.png"))
    dur = float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(clip)]))
    last_png = clip.with_name("_last.png")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{dur - 0.1:.2f}", "-i", str(clip), "-frames:v", "1", str(last_png)], check=True)
    only = clip.with_name(f"{cid}_outro_only.mp4")
    ff = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                           "-i", str(sfx / "whoosh.wav"), "-i", str(sfx / "pop.wav"), "-filter_complex",
                           f"[1:a]volume=0.5[w];[2:a]adelay=330|330,volume=0.6[p];[w][p]amix=2:normalize=0,apad,atrim=0:{a.dur},"
                           "aformat=sample_rates=48000:channel_layouts=stereo[a]",
                           "-map", "0:v", "-map", "[a]", "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p",
                           "-c:a", "aac", "-b:a", "192k", "-ar", "48000", str(only)], stdin=subprocess.PIPE)
    for buf in frames(a, acc, Image.open(last_png).convert("RGB"), card):
        ff.stdin.write(buf)
    ff.stdin.close()
    if ff.wait():
        sys.exit("outro render failed")
    out = clip.with_name(f"{cid}_outro.mp4")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(clip), "-i", str(only), "-filter_complex",
                    f"[0:v][1:v]xfade=transition=fade:duration={a.xfade}:offset={dur - a.xfade:.3f}[v];"
                    f"[0:a][1:a]acrossfade=d={a.xfade}[a];[a]loudnorm=I={a.lufs}:TP=-1.5:LRA=11[an]",
                    "-map", "[v]", "-map", "[an]", "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p",
                    "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-movflags", "+faststart", str(out)], check=True)
    last_png.unlink()
    print(f"OK {out}  {dur + a.dur - a.xfade:.1f}s")


if __name__ == "__main__":
    main()
