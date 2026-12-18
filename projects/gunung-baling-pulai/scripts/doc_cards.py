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


def render(card, out):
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
            y += 14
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
