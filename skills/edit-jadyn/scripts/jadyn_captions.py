"""Render tajuk berlapis + subtitle satu perkataan (skill edit-jadyn).

python jadyn_captions.py plan.json [--still SAAT]
Laluan dalam plan relatif kepada folder plan. Styles: caption, accent, title, number, quote, skit.
"""
import argparse, json, re, subprocess, sys
from functools import lru_cache
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter, ImageFont

W, H = 1080, 1920
FONTS = Path(__file__).resolve().parent.parent / "fonts"
STYLES = {  # fail, berat, outline
    "caption": ("Inter-VF.ttf", 650, 0), "skit": ("Inter-VF.ttf", 750, 5),
    "accent": ("Montserrat-Italic-VF.ttf", 500, 0), "number": ("Montserrat-VF.ttf", 800, 0),
    "title": ("Anton-Regular.ttf", None, 0), "quote": ("PlayfairDisplay-VF.ttf", 500, 0),
}


def font(style, size):
    name, weight, _ = STYLES[style]
    f = ImageFont.truetype(str(FONTS / name), size)
    if weight:
        f.set_variation_by_axes([weight if a["name"] in (b"Weight", "Weight") else a["default"]
                                 for a in f.get_variation_axes()])
    return f


@lru_cache(maxsize=4096)
def text_image(text, style, size, color):
    outline = STYLES[style][2]
    while True:  # kecilkan sampai muat dalam 92% lebar
        f = font(style, size)
        d = ImageDraw.Draw(Image.new("RGBA", (1, 1)))
        box = d.multiline_textbbox((0, 0), text, font=f, stroke_width=outline, align="center")
        if box[2] - box[0] <= W * 0.92 or size <= 24:
            break
        size -= 4
    pad = 24
    dim = (int(box[2] - box[0]) + pad * 2, int(box[3] - box[1]) + pad * 2)
    pos = (pad - box[0], pad - box[1])
    shadow = Image.new("RGBA", dim)
    ImageDraw.Draw(shadow).multiline_text((pos[0], pos[1] + 3), text, font=f, fill=(0, 0, 0, 130), align="center")
    img = shadow.filter(ImageFilter.GaussianBlur(7))
    ImageDraw.Draw(img).multiline_text(pos, text, font=f, fill=color, stroke_width=outline,
                                      stroke_fill="black", align="center")
    return img


def paste(frame, img, x, y, scale=1.0):
    if scale != 1:
        img = img.resize((max(1, round(img.width * scale)), max(1, round(img.height * scale))), Image.LANCZOS)
    left = min(max(round(x * W - img.width / 2), 0), max(0, W - img.width))
    frame.alpha_composite(img, (left, max(0, round(y * H - img.height / 2))))


def pop(age):
    """0.82 -> 1.05 -> 1 dalam ~0.13s."""
    if age < 0.07:
        return 0.82 + 0.23 * max(age, 0) / 0.07
    return 1.05 - 0.05 * min((age - 0.07) / 0.06, 1)


def clean(word):
    return re.sub(r"^[^\w'%+\-]+|[^\w'%+\-]+$", "", word)


def overlay(plan, words, t):
    frame = Image.new("RGBA", (W, H))
    for title in plan.get("titles", []):
        if title["start"] <= t < title["end"]:
            for i, ln in enumerate(title["lines"]):
                age = t - title["start"] - i * 0.12
                if age >= 0:
                    img = text_image(ln["text"], ln.get("style", "title"), ln.get("size", 120), ln.get("color", "#FFFFFF"))
                    paste(frame, img, ln.get("x", 0.5), ln["y"], pop(age))
    cap = plan.get("caption", {})
    emphasis = {e.lower() for e in plan.get("emphasis", [])}
    for w in words:
        if w["s"] <= t < w["until"]:
            hit = w["w"].lower() in emphasis
            img = text_image(w["w"], "accent" if hit else "caption", cap.get("size", 72), cap.get("color", "#FFFFFF"))
            paste(frame, img, 0.5, cap.get("y", 0.74), pop(t - w["s"]))
            break
    return frame


def load_words(path):
    raw = json.loads(path.read_text(encoding="utf-8"))
    words = [{"w": clean(w["w"]), "s": float(w["s"]), "e": float(w["e"])} for w in raw]
    words = sorted((w for w in words if w["w"]), key=lambda w: w["s"])
    for i, w in enumerate(words):  # tahan merentas celah kecil supaya tak berkelip
        nxt = words[i + 1]["s"] if i + 1 < len(words) else w["e"] + 0.2
        w["until"] = nxt if nxt - w["e"] < 0.35 else w["e"] + 0.1
    return words


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("plan", type=Path)
    ap.add_argument("--still", type=float)
    a = ap.parse_args()
    plan = json.loads(a.plan.read_text(encoding="utf-8"))
    base = a.plan.resolve().parent
    src, out = base / plan["video"], base / plan["out"]
    if src.resolve() == out.resolve():
        sys.exit("'out' tak boleh sama dengan 'video'")
    words = load_words(base / plan["words"]) if plan.get("words") else []
    fit = f"scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},setsar=1"
    if a.still is not None:
        png = out.with_suffix(".still.png")
        raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", str(a.still), "-i", str(src), "-vf", fit, "-frames:v", "1",
                              "-f", "rawvideo", "-pix_fmt", "rgba", "-"], capture_output=True, check=True).stdout
        if len(raw) != W * H * 4:
            sys.exit("tiada frame pada saat itu")
        frame = Image.frombytes("RGBA", (W, H), raw)
        frame.alpha_composite(overlay(plan, words, a.still))
        frame.convert("RGB").save(png)
        print(png)
        return
    dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(src)],
                               capture_output=True, text=True, check=True).stdout)
    fps = 30
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-i", str(src), "-f", "rawvideo", "-pix_fmt", "rgba",
                          "-s", f"{W}x{H}", "-r", str(fps), "-i", "-", "-filter_complex",
                          f"[0:v]{fit},fps={fps}[v];[v][1:v]overlay=eof_action=pass[o]", "-map", "[o]", "-map", "0:a?",
                          "-c:v", "libx264", "-crf", "18", "-preset", "medium", "-pix_fmt", "yuv420p",
                          "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", str(out)], stdin=subprocess.PIPE)
    try:
        for n in range(int(dur * fps)):
            p.stdin.write(overlay(plan, words, n / fps).tobytes())
        p.stdin.close()
    except (BrokenPipeError, OSError):
        pass  # ralat sebenar dilaporkan oleh ffmpeg di bawah
    if p.wait():
        sys.exit("ffmpeg gagal")
    print(out)


if __name__ == "__main__":
    main()
