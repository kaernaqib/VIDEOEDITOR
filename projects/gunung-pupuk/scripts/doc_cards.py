"""Kad infografik (PNG RGBA 1080 lebar) untuk siri dokumentari Gunung Baling Pulai.
card = {"rows": [...], "w": 940}
Jenis row:
  ["pill", "TAHU TAK?"]                  label kuning, teks hitam
  ["title", "KENAPA NAMA DIA BALING?"]   Anton putih besar
  ["big", "546 M", "#f6d34a"]            nombor / perkataan gergasi
  ["text", "ayat biasa"]                 Inter Bold putih, dibalut
  ["eq", [["BAN", "kampung"], ["LING", "kera"]], "BALING"]   persamaan perkataan
  ["vs", ["MITOS", "Raja Bersiong", "Hikayat Merong Mahawangsa"], ["FAKTA", "Ban Ling (Siam)", "lebih diyakini ahli sejarah"]]
  ["bars", [["Gunung Baling", 546], ["Gunung Pulai", 620]], "m"]
  ["src", "Sumber: ..."]                 kecil, kelabu
"""
import os
from PIL import Image, ImageDraw, ImageFont, ImageFilter

ANTON = "/root/.fonts/Anton-Regular.ttf"
INTER_B = "/usr/share/fonts/opentype/inter/Inter-Bold.otf"
INTER_XB = "/usr/share/fonts/opentype/inter/Inter-ExtraBold.otf"
INTER_M = "/usr/share/fonts/opentype/inter/Inter-Medium.otf"
YEL = (246, 211, 74)
WHITE = (255, 255, 255)
GREY = (170, 170, 170)


def F(p, s):
    return ImageFont.truetype(p, s)


def wrap(d, text, font, maxw):
    out, line = [], ""
    for w in text.split():
        t = (line + " " + w).strip()
        if d.textlength(t, font=font) <= maxw:
            line = t
        else:
            out.append(line); line = w
    if line:
        out.append(line)
    return out


def hexrgb(h):
    h = h.lstrip("#"); return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


EMOJI = "/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf"


def emoji_img(ch, size):
    f = ImageFont.truetype(EMOJI, 109)
    im = Image.new("RGBA", (160, 160), (0, 0, 0, 0))
    ImageDraw.Draw(im).text((8, 8), ch, font=f, embedded_color=True)
    bb = im.getbbox() or (0, 0, 160, 160)
    im = im.crop(bb)
    return im.resize((size, int(size * im.height / im.width)), Image.LANCZOS)


def sticker(card, out):
    """Sticker meme: emoji besar + teks Anton bergaris hitam, tanpa panel, condong sikit."""
    W = 1000
    ems = [emoji_img(c, card.get("emoji_size", 190)) for c in card.get("emoji", "")]
    f = F(ANTON, card.get("size", 112)); d0 = ImageDraw.Draw(Image.new("RGBA", (1, 1)))
    lines = card.get("text", "").split("\n") if card.get("text") else []
    th = sum(int(f.size * 1.12) for _ in lines)
    eh = max([e.height for e in ems], default=0)
    H = eh + (24 if ems and lines else 0) + th + 60
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    if ems:
        tw = sum(e.width for e in ems) + 16 * (len(ems) - 1); x = (W - tw) // 2
        for e in ems:
            im.alpha_composite(e, (x, 20)); x += e.width + 16
    y = 20 + eh + (24 if ems and lines else 0)
    col = hexrgb(card.get("color", "#ffffff"))
    for ln in lines:
        tw = d.textlength(ln, font=f)
        d.text(((W - tw) / 2, y), ln, font=f, fill=col, stroke_width=9, stroke_fill=(0, 0, 0))
        y += int(f.size * 1.12)
    im = im.rotate(card.get("rot", -5), resample=Image.BICUBIC, expand=True)
    im.save(out)
    return im.size


def valley(im, x0, y0, w, step):
    import math
    S, h = 2, 430  # lukis 2x, kecilkan supaya garisan licin
    a = Image.new("RGBA", (w * S, h * S), (0, 0, 0, 0)); d = ImageDraw.Draw(a)
    d.rectangle([0, 0, w * S, h * S], fill=(24, 34, 58))
    for sx, sy in [(60, 40), (170, 90), (300, 36), (430, 74), (560, 40), (690, 88), (790, 34)]:
        d.ellipse([sx * S, sy * S, (sx + 5) * S, (sy + 5) * S], fill=(255, 255, 255, 190))
    prof = lambda x: 395 - 265 * abs(math.cos(math.pi * x / w)) ** 1.6 + 7 * math.sin(x / 23)
    if step >= 3:
        fog = Image.new("RGBA", a.size, (0, 0, 0, 0)); fd = ImageDraw.Draw(fog)
        fd.rectangle([0, 262 * S, w * S, h * S], fill=(236, 240, 246, 235))
        for i in range(0, w, 62):
            fd.ellipse([(i - 20) * S, (238 + (i // 62 % 2) * 10) * S, (i + 80) * S, 300 * S], fill=(236, 240, 246, 235))
        a.alpha_composite(fog.filter(ImageFilter.GaussianBlur(6 * S))); d = ImageDraw.Draw(a)
    d.polygon([(0, h * S)] + [(x * S, prof(x) * S) for x in range(0, w + 1, 4)] + [(w * S, h * S)], fill=(44, 92, 66))

    def arrow(p, q, col, wd=9):
        an = math.atan2(q[1] - p[1], q[0] - p[0]); L = 26
        d.line([p[0] * S, p[1] * S, (q[0] - L * .7 * math.cos(an)) * S, (q[1] - L * .7 * math.sin(an)) * S], fill=col, width=wd * S)
        d.polygon([(q[0] * S, q[1] * S)] + [((q[0] - L * math.cos(an + o)) * S, (q[1] - L * math.sin(an + o)) * S) for o in (.5, -.5)], fill=col)
    if step == 1:
        for x in (70, 170, w - 170, w - 70):
            arrow((x, prof(x) - 14), (x, prof(x) - 92), (255, 140, 80, 255))
    if step == 2:
        for x, s in ((90, 1), (205, 1), (w - 90, -1), (w - 205, -1)):
            arrow((x, prof(x) - 26), (x + s * 88, prof(x + s * 88) - 26), (120, 200, 255, 255))
    a = a.resize((w, h), Image.LANCZOS); m = Image.new("L", (w, h), 0)
    ImageDraw.Draw(m).rounded_rectangle([0, 0, w, h], 22, fill=255)
    im.paste(a, (x0, y0), m)
    return h


def zones(im, x0, y0, w, step):
    """step 0 pamah, 1 bukit, 2 gunung: zon yang sedang diceritakan diterangkan; penanda gunung ikut step."""
    h, top = 600, 1600
    Y = lambda m: int(h - 14 - (h - 40) * m / top)
    a = Image.new("RGBA", (w, h), (24, 34, 58, 255)); d = ImageDraw.Draw(a)
    bands = [(0, 300, (64, 130, 74), "HUTAN PAMAH", "bawah 300 m"), (300, 750, (44, 104, 70), "HUTAN BUKIT", "300 - 750 m"),
             (750, 1200, (36, 82, 74), "BUKIT ATAS", "750 - 1,200 m"), (1200, 1500, (74, 92, 120), "HUTAN GUNUNG", "atas 1,200 m")]
    lit = {0: [0], 1: [1], 2: [3], 3: [0, 1, 2, 3]}[step]
    half = lambda m: (w * 0.5) * (1 - m / 1500) ** 0.75
    cx = w * 0.52
    fh, fs, fp = F(ANTON, 34), F(INTER_B, 25), F(INTER_XB, 26)
    for i, (m0, m1, col, n, t) in enumerate(bands):
        c = col if i in lit else tuple(int(v * .5) for v in col)
        ys = range(Y(m1), Y(m0) + 1); inv = lambda yy: min(1500, max(0, (h - 14 - yy) * top / (h - 40)))
        poly = [(cx - half(inv(yy)), yy) for yy in ys] + [(cx + half(inv(yy)), yy) for yy in reversed(ys)]
        d.polygon(poly, fill=c)
        if i: d.line([0, Y(m0), w, Y(m0)], fill=(255, 255, 255, 60), width=2)
        tc = WHITE if i in lit else (150, 156, 166)
        yy = (Y(m0) + Y(m1)) // 2
        d.text((18, yy - 22), n, font=fh, fill=YEL if (i in lit and step < 3) else tc, anchor="lm", stroke_width=3, stroke_fill=(12, 18, 32))
        d.text((18, yy + 16), t, font=fs, fill=tc, anchor="lm", stroke_width=2, stroke_fill=(12, 18, 32))
    pk = ([("Pupuk 400 m", 400), ("Bubu 619 m", 619)] if step >= 1 else []) + ([("Ulu Semangkok 1,394 m", 1394)] if step >= 2 else [])
    for n, m in pk:
        px = w - 26; tw = d.textlength(n, font=fp)
        d.rounded_rectangle([px - tw - 28, Y(m) - 23, px, Y(m) + 23], 14, fill=YEL)
        d.text((px - 14, Y(m)), n, font=fp, fill=(12, 12, 14), anchor="rm")
        d.ellipse([px - tw - 52, Y(m) - 8, px - tw - 36, Y(m) + 8], fill=YEL)
    m = Image.new("L", (w, h), 0); ImageDraw.Draw(m).rounded_rectangle([0, 0, w, h], 22, fill=255)
    im.paste(a, (x0, y0), m)
    return h


def render(card, out):
    if card.get("style") == "sticker":
        return sticker(card, out)
    W = card.get("w", 940); pad = 48; inner = W - 2 * pad
    tmp = Image.new("RGBA", (W, 3000), (0, 0, 0, 0)); d = ImageDraw.Draw(tmp)
    y = pad
    for r in card["rows"]:
        k = r[0]
        if k == "pill":
            f = F(ANTON, 46); tw = d.textlength(r[1], font=f)
            d.rounded_rectangle([pad, y, pad + tw + 44, y + 70], 35, fill=YEL)
            d.text((pad + 22, y + 6), r[1], font=f, fill=(0, 0, 0)); y += 70 + 26
        elif k == "title":
            f = F(ANTON, card.get("title_size", 84))
            for ln in wrap(d, r[1], f, inner):
                d.text((pad, y), ln, font=f, fill=WHITE); y += int(f.size * 1.12)
            y += 30
        elif k == "big":
            f = F(ANTON, r[3] if len(r) > 3 else 200); col = hexrgb(r[2]) if len(r) > 2 else YEL
            bb = d.textbbox((pad, y), r[1], font=f); d.text((pad, y - (bb[1] - y)), r[1], font=f, fill=col); y += (bb[3] - bb[1]) + 28
        elif k == "text":
            f = F(INTER_B, card.get("text_size", 40))
            for ln in wrap(d, r[1], f, inner):
                d.text((pad, y), ln, font=f, fill=WHITE); y += int(f.size * 1.32)
            y += 12
        elif k == "eq":
            parts, res = r[1], r[2]
            fa, fl = F(ANTON, 104), F(INTER_B, 34)
            x = pad
            for i, (word, lab) in enumerate(parts):
                tw = d.textlength(word, font=fa)
                d.text((x, y), word, font=fa, fill=YEL)
                lw = d.textlength(lab, font=fl)
                d.text((x + (tw - lw) / 2, y + 128), lab, font=fl, fill=WHITE)
                x += tw + 26
                if i < len(parts) - 1:
                    d.text((x, y), "+", font=fa, fill=WHITE); x += d.textlength("+", font=fa) + 26
            y += 190
            f2 = F(ANTON, 60)
            d.text((pad, y), "= " + res, font=f2, fill=WHITE); y += 90
        elif k == "vs":
            colw = (inner - 30) // 2
            fh, fb, fs = F(ANTON, 50), F(INTER_XB, 40), F(INTER_M, 30)
            ys = []
            for j, (head, body, small) in enumerate(r[1:3]):
                x = pad + j * (colw + 30); yy = y
                col = GREY if j == 0 else YEL
                d.rounded_rectangle([x, yy, x + colw, yy + 8], 4, fill=col); yy += 26
                d.text((x, yy), head, font=fh, fill=col); yy += 72
                for ln in wrap(d, body, fb, colw):
                    d.text((x, yy), ln, font=fb, fill=WHITE); yy += 52
                yy += 8
                for ln in wrap(d, small, fs, colw):
                    d.text((x, yy), ln, font=fs, fill=GREY); yy += 40
                ys.append(yy)
            y = max(ys) + 20
        elif k == "bars":
            items, unit = r[1], r[2]
            mx = max(v for _, v in items); fl, fv = F(INTER_B, 38), F(ANTON, 64)
            for name, v in items:
                d.text((pad, y), name, font=fl, fill=WHITE); y += 52
                bw = int((inner - 220) * v / mx)
                d.rounded_rectangle([pad, y, pad + bw, y + 56], 12, fill=YEL)
                d.text((pad + bw + 20, y - 10), f"{v} {unit}", font=fv, fill=WHITE); y += 84
        elif k == "src":
            f = F(INTER_M, 26)
            for ln in wrap(d, r[1], f, inner):
                d.text((pad, y), ln, font=f, fill=GREY); y += 36
        elif k == "check":  # senarai bernombor
            fn, ft = F(ANTON, 64), F(INTER_XB, 44)
            for i, t in enumerate(r[1]):
                d.rounded_rectangle([pad, y, pad + 78, y + 78], 18, fill=YEL)
                n = str(i + 1); d.text((pad + 39, y + 38), n, font=fn, fill=(12, 12, 14), anchor="mm")
                d.text((pad + 104, y + 39), t, font=ft, fill=WHITE, anchor="lm"); y += 100
            y += 6
        elif k == "valley":  # rajah lautan awan: langkah 1 haba lepas, 2 udara sejuk turun, 3 kabus di lembah
            y += valley(tmp, pad, y, inner, r[1]) + 18
        elif k == "zones":  # zon hutan ikut ketinggian + penanda gunung
            y += zones(tmp, pad, y, inner, r[1]) + 18
        elif k == "gap":
            y += r[1]
    h = y + pad
    content = tmp.crop((0, 0, W, h))
    # panel kaca gelap + bayang
    sh = Image.new("RGBA", (W + 80, h + 80), (0, 0, 0, 0))
    ImageDraw.Draw(sh).rounded_rectangle([40, 52, W + 40, h + 52], 36, fill=(0, 0, 0, 150))
    sh = sh.filter(ImageFilter.GaussianBlur(18))
    panel = Image.new("RGBA", (W + 80, h + 80), (0, 0, 0, 0))
    panel.alpha_composite(sh)
    pd = ImageDraw.Draw(panel)
    pd.rounded_rectangle([40, 40, W + 40, h + 40], 36, fill=(12, 12, 14, 218), outline=(255, 255, 255, 40), width=2)
    pd.rounded_rectangle([40, 40, 52, h + 40], 6, fill=YEL + (255,))
    panel.alpha_composite(content, (40, 40))
    panel.save(out)
    return panel.size
