"""Portrait 1080x1920 outro poster for a clipping campaign (CTA end card).

    python outro_poster.py config.json out.png

config.json:
{
 "source": "<work>/src_1/source.mp4",
 "people": [{"t": "02:55", "name": "AKIF"}, ...],     # 1-6 frames, faces found with YuNet
 "logo": {"image": "yt_thumb.jpg", "box": [410, 330, 640, 392], "key": 215},   # optional white logo on light bg
 "kicker": "EPISODE 0", "title": "THE BEGINNING",
 "cta": "TONTON EPISOD PENUH", "cta_sub": "di YouTube OPAI MOVEMENT",
 "button": "SUBSCRIBE", "footer": "Episode 1 akan datang", "accent": "#FFE600"
}
Paths in config are relative to the config file.
"""
import json
import subprocess
import sys
import tempfile
from pathlib import Path

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageOps

SKILL = Path(__file__).resolve().parent.parent
FONTS = SKILL / "fonts"
W, H = 1080, 1920


def ts(v):
    if isinstance(v, (int, float)):
        return float(v)
    p = [float(x) for x in str(v).split(":")]
    return p[0] * 60 + p[1] if len(p) == 2 else p[0] * 3600 + p[1] * 60 + p[2]


def grab(src, t):
    with tempfile.TemporaryDirectory() as d:
        out = Path(d) / "f.png"
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{ts(t):.2f}", "-i", str(src), "-frames:v", "1", str(out)],
                       check=True)
        return Image.open(out).convert("RGB")


def face_center(img):
    arr = cv2.cvtColor(np.array(img), cv2.COLOR_RGB2BGR)
    h, w = arr.shape[:2]
    det = cv2.FaceDetectorYN.create(str(SKILL / "models" / "face_detection_yunet_2023mar.onnx"), "", (w, h), 0.6)
    _, faces = det.detect(arr)
    if faces is None or not len(faces):
        return w / 2, h * 0.35, h * 0.2
    f = max(faces, key=lambda r: r[2] * r[3])
    return f[0] + f[2] / 2, f[1] + f[3] / 2, f[3]


def tile(img, tw, th):
    """Crop around the face so it sits in the upper third, head-and-shoulders."""
    cx, cy, fh = face_center(img)
    ch = min(img.height, fh * 4.2)
    cw = ch * tw / th
    if cw > img.width:
        cw, ch = img.width, img.width * th / tw
    x0 = min(max(cx - cw / 2, 0), img.width - cw)
    y0 = min(max(cy - ch * 0.36, 0), img.height - ch)
    t = img.crop((int(x0), int(y0), int(x0 + cw), int(y0 + ch))).resize((tw, th), Image.LANCZOS)
    t = ImageOps.autocontrast(t, cutoff=1)
    grey = ImageOps.grayscale(t).convert("RGB")
    return Image.blend(t, grey, 0.35)


def font(name, size):
    return ImageFont.truetype(str(FONTS / name), size)


def center_text(dr, y, text, f, fill, stroke=0, sfill=None):
    w = dr.textlength(text, font=f)
    dr.text(((W - w) / 2, y), text, font=f, fill=fill, stroke_width=stroke, stroke_fill=sfill)


def logo_from(cfg, base):
    lg = cfg.get("logo")
    if not lg:
        return None
    im = Image.open(base / lg["image"]).convert("L").crop(tuple(lg["box"]))
    im = im.resize((im.width * 4, im.height * 4), Image.LANCZOS)
    a = np.clip((np.array(im, dtype=np.float32) - lg.get("key", 215)) * 9, 0, 255).astype(np.uint8)
    out = Image.new("RGBA", im.size, (255, 255, 255, 0))
    out.putalpha(Image.fromarray(a).filter(ImageFilter.GaussianBlur(0.6)))
    bb = out.getbbox()
    return out.crop(bb) if bb else None


def main(cfg_path, out):
    cfg_path = Path(cfg_path)
    base = cfg_path.parent
    cfg = json.loads(cfg_path.read_text(encoding="utf-8"))
    acc = cfg.get("accent", "#FFE600")
    src = base / cfg["source"]
    canvas = Image.new("RGB", (W, H), (10, 10, 10))

    # collage: up to 3 on the first row, the rest on the second
    people = cfg["people"]
    row1, row2 = people[:3], people[3:]
    gap = 6
    y = 0
    labels = []
    for row, th in ((row1, 640), (row2, 520)):
        if not row:
            continue
        tw = (W - gap * (len(row) - 1)) // len(row)
        for i, p in enumerate(row):
            x = i * (tw + gap)
            canvas.paste(tile(grab(src, p["t"]), tw, th), (x, y))
            if p.get("name"):
                labels.append((x + 22, y + 22, p["name"]))
        y += th + gap
    collage_h = y - gap

    # fade collage into black
    fade = Image.new("L", (1, H), 0)
    for yy in range(H):
        a = 0 if yy < collage_h - 420 else min(255, int((yy - (collage_h - 420)) / 420 * 255))
        fade.putpixel((0, yy), a)
    canvas.paste(Image.new("RGB", (W, H), (10, 10, 10)), (0, 0), fade.resize((W, H)))

    dr = ImageDraw.Draw(canvas)
    fl = font("Montserrat-Black.ttf", 30)
    for x, yy, name in labels:  # name pill in each tile's top-left corner
        tw_ = dr.textlength(name, font=fl)
        dr.rounded_rectangle((x, yy, x + tw_ + 32, yy + 48), radius=24, fill=acc)
        dr.text((x + 16, yy + 7), name, font=fl, fill=(10, 10, 10))

    y = collage_h - 170
    logo = logo_from(cfg, base)
    if logo:
        lw = 420
        logo = logo.resize((lw, int(logo.height * lw / logo.width)), Image.LANCZOS)
        canvas.paste(logo, ((W - lw) // 2, y), logo)
        y += logo.height + 40
    center_text(dr, y, cfg.get("kicker", ""), font("Montserrat-Black.ttf", 54), (255, 255, 255))
    y += 70
    center_text(dr, y, cfg.get("title", ""), font("Anton-Regular.ttf", 150), acc)
    y += 230

    center_text(dr, y, cfg.get("cta", ""), font("Montserrat-Black.ttf", 62), (255, 255, 255))
    y += 82
    center_text(dr, y, cfg.get("cta_sub", ""), font("Montserrat-ExtraBold.ttf", 40), (220, 220, 220))
    y += 100

    # button with a drawn play triangle
    fb = font("Montserrat-Black.ttf", 50)
    label = cfg.get("button", "SUBSCRIBE")
    tw = dr.textlength(label, font=fb)
    bw, bh = int(tw + 170), 104
    bx, by = (W - bw) // 2, y
    dr.rounded_rectangle((bx, by, bx + bw, by + bh), radius=bh // 2, fill=acc)
    tx = bx + 62
    dr.polygon([(tx, by + 30), (tx, by + bh - 30), (tx + 38, by + bh / 2)], fill=(10, 10, 10))
    dr.text((tx + 66, by + 22), label, font=fb, fill=(10, 10, 10))
    y += bh + 50
    if cfg.get("footer"):
        center_text(dr, y, cfg["footer"], font("Montserrat-ExtraBold.ttf", 36), (200, 200, 200))
    canvas.save(out, quality=95)
    print(f"OK poster {out}")


if __name__ == "__main__":
    main(*sys.argv[1:3])
