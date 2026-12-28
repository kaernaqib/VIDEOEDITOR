#!/usr/bin/env python3
"""Ads Meta Ad Library (apify/facebook-ads-scraper) -> tab Ads Growth Studio.

  python ads.py pick  growth/<slug> --rel 'forex|trading' --drop 'Kedai A|Kedai B'   # raw/ads-*.json -> data/ads.json
  python ads.py media growth/<slug>            # muat turun video SD + gambar -> data/ads_media/, sprite gs/ads-<slug>.jpg
  python ads.py tx    growth/<slug> --part 0/2 # transkrip faster-whisper (jalankan dalam venv yang ada faster_whisper), boleh dipecah
  python ads.py build growth/<slug>            # + data/ads_an.json (analisis Claude) -> gs/ads.json -> db n/<slug>/p/ads

Link video Meta luput dalam beberapa hari: jalankan media sebaik lepas tarik. Tiada views / spend untuk Malaysia: susun ikut lama jalan.
"""
import argparse, glob, json, os, re, ssl, subprocess, unicodedata, urllib.request
from concurrent.futures import ThreadPoolExecutor

def J(p, d=None):
    return json.load(open(p, encoding="utf-8")) if os.path.exists(p) else d

def W(p, o):
    json.dump(o, open(p, "w", encoding="utf-8"), ensure_ascii=False)

def get(u):
    ca = "/root/.ccr/ca-bundle.crt"
    c = ssl.create_default_context(cafile=ca if os.path.exists(ca) else None)
    return urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "Mozilla/5.0"}), timeout=60, context=c).read()

def pick(a, D):
    G = {}
    for f in sorted(glob.glob(D + "raw/ads-*.json")):
        for x in J(f):
            s = x.get("snapshot") or {}
            vs = (s.get("videos") or []) + [c for c in s.get("cards") or [] if c.get("videoSdUrl") or c.get("videoHdUrl")]
            if not vs or not x.get("startDateFormatted"):
                continue
            t = unicodedata.normalize("NFKC", str((s.get("body") or {}).get("text") or "")).replace("\u200b", "").strip()
            if "{{" in t:      # iklan katalog: badan sebenar ada dalam kad
                t = str((vs[0].get("body") or {}).get("text") if isinstance(vs[0].get("body"), dict) else vs[0].get("body") or "")
            if a.rel and not re.search(a.rel, t + " " + x["pageName"], re.I) or a.drop and re.search(a.drop, x["pageName"], re.I):
                continue
            key = (vs[0].get("videoPreviewImageUrl") or "").split("?")[0].split("/")[-1] if a.by_video else ""
            G.setdefault((x["pageName"], key or re.sub(r"\W+", "", t)[:70]), {})[str(x["adArchiveID"])] = (x, s, vs[0], t)
    out = []
    for (h, _), m in G.items():       # copy sama = satu ads, simpan yang paling lama
        l = sorted(m.values(), key=lambda q: q[0]["startDateFormatted"]); x, s, v, t = l[0]
        i = str(x["adArchiveID"])
        out.append({"i": i, "h": h, "d": x["startDateFormatted"][:10], "e": (x.get("endDateFormatted") or "")[:10], "on": bool(x.get("isActive")), "n": len(l),
                    "t": t[:700], "c": s.get("ctaText") or "", "pl": [p.title().replace("_", " ") for p in x.get("publisherPlatform") or []],
                    "u": f"https://www.facebook.com/ads/library/?id={i}", "_v": v.get("videoSdUrl") or v.get("videoHdUrl"), "_p": v.get("videoPreviewImageUrl")})
    out.sort(key=lambda q: q["d"]); W(D + "ads.json", out); print(len(out), "ads unik")

def media(a, D, slug):
    import io
    from PIL import Image, ImageOps
    R = J(D + "ads.json"); M = D + "ads_media/"; os.makedirs(M, exist_ok=True)
    def one(r):
        im = None; e = ""
        try:
            if r["_v"] and not os.path.exists(M + r["i"] + ".mp4"):
                b = get(r["_v"]); open(M + r["i"] + ".mp4", "wb").write(b)
        except Exception as x: e = str(x)[:60]
        try: im = ImageOps.fit(Image.open(io.BytesIO(get(r["_p"]))).convert("RGB"), (108, 144))
        except Exception as x: e += " cover " + str(x)[:40]
        return r, im, e
    with ThreadPoolExecutor(10) as ex: L = list(ex.map(one, R))
    ok = [(r, i) for r, i, _ in L if i]; sh = Image.new("RGB", (108 * 10, 144 * -(-len(ok) // 10)))
    for r in R: r.pop("p", None)
    for k, (r, i) in enumerate(ok): sh.paste(i, (k % 10 * 108, k // 10 * 144)); r["p"] = k
    os.makedirs(D + "gs", exist_ok=True); sh.save(D + f"gs/ads-{slug}.jpg", quality=74, optimize=True); W(D + "ads.json", R)
    print(len(glob.glob(M + "*.mp4")), "video,", len(ok), "cover", [e for *_, e in L if e][:3])

def tx(a, D):
    import numpy as np
    from faster_whisper import WhisperModel
    k, n = map(int, a.part.split("/")); T = D + "ads_media/"
    m = WhisperModel("small", device="cpu", compute_type="int8", cpu_threads=2)
    for f in sorted(glob.glob(T + "*.mp4"))[k::n]:
        o = f[:-4] + ".json"
        if os.path.exists(o): continue
        try:
            b = subprocess.run(["ffmpeg", "-v", "error", "-i", f, "-t", str(a.max), "-vn", "-ac", "1", "-ar", "16000", "-f", "s16le", "-"], capture_output=True).stdout
            if len(b) < 32000: W(o, {"t": "", "l": "", "s": 0}); continue      # tiada bunyi
            s, i = m.transcribe(np.frombuffer(b, np.int16).astype(np.float32) / 32768, vad_filter=True, beam_size=1, language=a.lang or None)
            W(o, {"t": " ".join(x.text.strip() for x in s), "l": i.language, "s": round(i.duration)}); print(os.path.basename(f), i.language, round(i.duration), flush=True)
        except Exception as e: print(f, "GAGAL", str(e)[:80], flush=True)

def lang(t, l):
    """Bahasa ads: transkrip dulu, kemudian ayat ads."""
    n = {"ms": "Melayu", "id": "Indonesia", "en": "English", "tl": "Tagalog", "zh": "Cina", "ko": "Korea"}
    if l: return n.get(l, "Lain")
    if re.search(r"[\u4e00-\u9fff]", t): return "Cina"
    return "Melayu" if len(re.findall(r"\b(yang|dan|untuk|dengan|nak|anda|kau|dari)\b", t, re.I)) >= 2 else "English" if t else "Lain"

def build(a, D, slug):
    A = J(D + "ads_an.json", {}); R = J(D + "ads.json"); out = []
    for r in R:
        q = {k: v for k, v in r.items() if k[0] != "_"}; t = J(D + "ads_media/" + r["i"] + ".json", {})
        if t.get("s"): q["l"] = t["s"]
        if len(t.get("t", "")) >= 60: q["x"] = t["t"][:3000]
        q["g"] = lang(r["t"], t.get("l") if "x" in q else "")
        if r["i"] in A: q["a"] = A[r["i"]]
        out.append(q)
    W(D + "gs/ads.json", {"asOf": a.date, "covers": f"ads-{slug}.jpg", "cols": 10, "coverN": sum("p" in r for r in out), "rows": out})
    print(len(out), "ads,", sum("x" in r for r in out), "transkrip,", sum("a" in r for r in out), "analisis,", os.path.getsize(D + "gs/ads.json"), "bait")

if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("cmd", choices=["pick", "media", "tx", "build"]); p.add_argument("root"); p.add_argument("--rel"); p.add_argument("--drop")
    p.add_argument("--lang", default="", help="paksa bahasa tx (en / ms) bila whisper salah teka, cth. English loghat Singapura / Malaysia")
    p.add_argument("--part", default="0/1"); p.add_argument("--max", type=float, default=180); p.add_argument("--date", default=""); p.add_argument("--by-video", action="store_true", help="satu page: copy sama tapi video lain dikira ads berasingan")
    a = p.parse_args(); r = os.path.abspath(a.root); D = r + "/data/"; g = os.path.basename(r)
    {"pick": lambda: pick(a, D), "media": lambda: media(a, D, g), "tx": lambda: tx(a, D), "build": lambda: build(a, D, g)}[a.cmd]()
