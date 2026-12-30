#!/usr/bin/env python3
"""Bina data Growth Studio dari growth/<slug>/ -> growth/<slug>/data/gs/*.json

Guna:
  python studio.py growth/<slug>             # semua data feed, transkrip, analisis, hook, channel, cari channel
  python studio.py growth/<slug> --covers raw/tiktok-covers.json   # + sprite thumbnail (perlu Pillow)

Lepas tu tulis setiap fail ke db studio dengan db_write_files:
  v0..vN.json -> n/<slug>/p/v0..vN   feed.json -> n/<slug>/p/feed   tx.json -> p/tx   an.json -> p/an
  hk.json -> p/hk   chan.json -> p/chan   disc.json -> p/disc   covers-<slug>.jpg -> fail artifact di sebelah index.html
Niche dan bisnes berasingan: ni semua data NICHE. Dokumen n/<slug> (name, market, platform, count, updated, rel) dan
profil bisnes (biz/<id>) + strategi (st/<bizId>/p/*) ditulis berasingan, lihat growth-system/SKILL.md.
Had satu dokumen db ialah 256 KiB, jadi feed dipecah.
"""
import argparse
import glob
import io
import json
import os
import re
import statistics as st
from collections import Counter, defaultdict
from datetime import datetime

CHUNK = 420


def jl(p):
    return [json.loads(l) for l in open(p, encoding="utf-8") if l.strip()] if os.path.exists(p) else []


def first_line(c):
    s = re.split(r"\n|(?<=[.!?])\s", (c or "").strip(), maxsplit=1)[0]
    return re.sub(r"#\S+", "", s).strip()


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("root")
    ap.add_argument("--covers", help="output Apify yang masih segar (link gambar TikTok luput dalam beberapa hari)")
    ap.add_argument("--lang", default="ms", help="kod bahasa calon channel dari carian umum: ms, id, en, atau 'any'")
    a = ap.parse_args()
    root = a.root.rstrip("/")
    slug = os.path.basename(root)
    D = root + "/data/"
    O = D + "gs/"
    os.makedirs(O, exist_ok=True)

    wl = json.load(open(root + "/watchlist.json", encoding="utf-8"))
    tier = {x["handle"]: x["tier"] for x in wl["accounts"]}
    own = (wl.get("own") or {}).get("handle")
    if own:
        tier[own] = "own"
    fans = {x["handle"]: x.get("followers") for x in wl["accounts"]}
    if own:
        fans[own] = wl["own"].get("followers")

    scored = {r["id"]: r for r in jl(D + "scored.jsonl")}
    allv = {r["id"]: r for r in jl(D + "videos.jsonl")}
    rows = [r for r in scored.values() if r["handle"] in tier]
    # video sendiri yang ditapis (engagement rendah) tetap masuk feed
    rows += [r for i, r in allv.items() if r["handle"] == own and i not in scored]
    rows.sort(key=lambda r: -(r.get("outlier") or 0))

    # analisis + label
    an = {}
    for r in jl(D + "analysis.jsonl"):
        if r.get("relevant") and r.get("hook_type"):
            an[r["id"]] = {k: r.get(k) for k in ("bucket", "topic", "angle", "hook_spoken", "hook_text", "hook_type",
                                                 "structure", "visual", "pyramid", "ring", "proof", "cta", "power_phrases", "notes") if r.get(k) not in (None, "", [])}
    for r in jl(D + "own_analysis.jsonl"):
        if r.get("bucket") and r["id"] not in an:
            an[r["id"]] = {"bucket": r["bucket"]}
    tx = {}
    tp = D + "transcripts.json"
    if os.path.exists(tp):
        for k, v in json.load(open(tp, encoding="utf-8")).items():
            t = (v.get("transcript") or "").strip()
            if len(t) >= 60:      # yang lebih pendek biasanya lirik lagu / bunyi
                tx[k] = {"t": t[:6000], "l": "BM" if (v.get("lang") or "").startswith("msa") and v.get("src") != "MT" else "terjemahan mesin" if v.get("src") == "MT" else "auto"}

    cov = {}
    if a.covers:
        cov = covers(D + a.covers if not os.path.exists(a.covers) else a.covers, O + f"covers-{slug}.jpg")

    feed = []
    for r in rows:
        i = r["id"]
        x = {"i": i, "h": r["handle"], "d": r["posted_at"][:16], "v": int(r["views"] or 0), "k": int(r.get("likes") or 0),
             "c": int(r.get("comments") or 0), "s": int(r.get("shares") or 0), "l": int(r.get("duration") or 0),
             "t": (r.get("caption") or "").strip()[:300], "o": r.get("outlier"), "b": r.get("baseline")}
        if r.get("platform") != "tiktok":
            x["u"] = r.get("url")
        if i in cov:
            x["p"] = cov[i]
        feed.append({k: v for k, v in x.items() if v is not None})
    n = 0
    for old in glob.glob(O + "v[0-9]*.json"):
        os.remove(old)
    for k in range(0, len(feed), CHUNK):
        json.dump({"rows": feed[k:k + CHUNK]}, open(O + f"v{n}.json", "w", encoding="utf-8"), ensure_ascii=False)
        n += 1

    # channel stats (semua video dalam tempoh, bukan yang ditapis sahaja)
    by = defaultdict(list)
    for r in allv.values():
        if r["handle"] in tier:
            by[r["handle"]].append(r)
    chan = []
    for h, t in tier.items():
        vs = sorted(by.get(h, []), key=lambda r: r["posted_at"])
        views = [v["views"] for v in vs if v.get("views")]
        if not views:
            chan.append({"h": h, "t": t, "f": fans.get(h), "n": 0})
            continue
        d0, d1 = (datetime.fromisoformat(vs[j]["posted_at"].replace("Z", "+00:00")) for j in (0, -1))
        weeks = max(1, (d1 - d0).days / 7)
        outs = [scored[v["id"]]["outlier"] for v in vs if v["id"] in scored and scored[v["id"]].get("outlier")]
        chan.append({"h": h, "t": t, "f": fans.get(h), "n": len(vs), "m": int(st.median(views)), "w": round(len(vs) / weeks, 1),
                     "x": max(outs) if outs else None, "g": round(sum(o >= 2 for o in outs) / len(outs), 2) if outs else 0,
                     "e": round(st.median([(v.get("likes") or 0) / v["views"] for v in vs if v.get("views")]), 3),
                     "z": [int(v["views"] or 0) for v in vs[-30:]], "last": vs[-1]["posted_at"][:10]})
    json.dump({"rows": chan}, open(O + "chan.json", "w", encoding="utf-8"), ensure_ascii=False)

    # library hook: bercakap / teks (dianalisis) + baris pertama caption
    hk = []
    for i, x in an.items():
        r = scored.get(i)
        if not r:
            continue
        for src, kk in (("bercakap", "hook_spoken"), ("teks skrin", "hook_text")):
            if x.get(kk):
                hk.append({"x": x[kk], "s": src, "y": x.get("hook_type"), "h": r["handle"], "o": r["outlier"], "i": i})
    seen = {q["x"].lower()[:60] for q in hk}
    for r in rows:
        f = first_line(r.get("caption"))
        if 12 <= len(f) <= 160 and f.lower()[:60] not in seen and r.get("outlier"):
            seen.add(f.lower()[:60])
            hk.append({"x": f, "s": "caption", "h": r["handle"], "o": r["outlier"], "i": r["id"]})
    hk.sort(key=lambda q: -q["o"])
    json.dump({"rows": hk}, open(O + "hk.json", "w", encoding="utf-8"), ensure_ascii=False)

    # cari channel: akaun yang muncul dalam carian / hashtag tapi belum dipantau
    disc = {}
    for p in glob.glob(D + "raw/*hashtag*.json") + glob.glob(D + "raw/*search*.json"):
        for r in json.load(open(p, encoding="utf-8")):
            m = r.get("authorMeta") or {}
            h = m.get("name")
            if not h or h in tier or (m.get("fans") or 0) < 1000:
                continue
            q = disc.setdefault(h, {"h": h, "f": m.get("fans"), "b": (m.get("signature") or "").replace("\n", " ")[:140], "n": 0, "m": 0, "c": "", "l": set(), "ht": False})
            q["n"] += 1
            q["ht"] = q["ht"] or "hashtag" in os.path.basename(p)
            q["l"].add(r.get("textLanguage") or "")
            if (r.get("playCount") or 0) >= q["m"]:
                q["m"], q["c"] = r.get("playCount") or 0, (r.get("text") or "").replace("\n", " ")[:120]
    dropped = {x["handle"]: x["why"] for x in wl.get("dropped", [])}
    dl = []
    for q in disc.values():
        if not (q["ht"] or a.lang == "any" or a.lang in q["l"]):
            continue                    # carian umum banyak akaun luar; simpan yang ikut bahasa pasaran / hashtag niche sahaja
        q["l"] = ",".join(sorted(x for x in q["l"] if x))
        q.pop("ht")
        if q["h"] in dropped:
            q["w"] = dropped[q["h"]]
        dl.append(q)
    dl.sort(key=lambda q: -(q["f"] or 0))
    json.dump({"rows": dl}, open(O + "disc.json", "w", encoding="utf-8"), ensure_ascii=False)

    # had 256 KiB satu dokumen: video yang dianalisis dulu, kemudian ikut outlier, yang lain dipendekkan / ditinggalkan
    size = lambda m: len(json.dumps(m, ensure_ascii=False).encode())
    if size(tx) > 240_000:
        full, tx, used = tx, {}, 0
        for i in [i for i in an if i in full] + [r["id"] for r in rows if r["id"] in full and r["id"] not in an]:
            v = {**full[i], "t": full[i]["t"][:3500 if i in an else 1000]}
            z = size({i: v})
            if used + z > 240_000:
                break
            tx[i], used = v, used + z
        print(f"transkrip dipendekkan: {len(tx)}/{len(full)} disimpan")
    json.dump({"map": tx}, open(O + "tx.json", "w", encoding="utf-8"), ensure_ascii=False)
    json.dump({"map": an}, open(O + "an.json", "w", encoding="utf-8"), ensure_ascii=False)
    last = max(r["posted_at"] for r in rows)[:10]
    json.dump({"chunks": n, "count": len(feed), "asOf": last, "own": own, "covers": f"covers-{slug}.jpg" if cov else None,
               "cols": 20, "cw": 108, "ch": 144, "coverN": len(cov)}, open(O + "feed.json", "w", encoding="utf-8"), ensure_ascii=False)
    print(f"{len(feed)} video ({n} bahagian), {len(chan)} channel, {len(hk)} hook, {len(dl)} calon channel, {len(tx)} transkrip, {len(an)} analisis, {len(cov)} thumbnail")
    print("tier:", dict(Counter(tier.values())))
    big = [(f, os.path.getsize(f)) for f in glob.glob(O + "*.json") if os.path.getsize(f) > 250_000]
    if big:
        print("TERLALU BESAR untuk satu dokumen db:", big)


def covers(path, out, cw=108, ch=144, cols=20):
    """Muat turun thumbnail dan susun jadi satu sprite. Pulang {id: indeks}."""
    import ssl
    import urllib.request
    from concurrent.futures import ThreadPoolExecutor
    from PIL import Image, ImageOps
    ca = "/root/.ccr/ca-bundle.crt"
    ctx = ssl.create_default_context(cafile=ca if os.path.exists(ca) else None)

    def grab(r):
        u = (r.get("videoMeta") or {}).get("coverUrl") or ((r.get("slideshowImageLinks") or [{}])[0].get("tiktokLink"))
        rid = r.get("shortCode") or r.get("id") or r.get("postId")     # IG: shortCode + displayUrl, FB: postId + media.thumbnail
        if not u and isinstance(r.get("media"), list) and r["media"] and isinstance(r["media"][0], dict):
            u = r["media"][0].get("thumbnail")
        u = u or r.get("displayUrl")
        if not u or not rid:
            return None
        try:
            q = urllib.request.Request(u, headers={"User-Agent": "Mozilla/5.0"})
            b = urllib.request.urlopen(q, timeout=30, context=ctx).read()
            return str(rid), ImageOps.fit(Image.open(io.BytesIO(b)).convert("RGB"), (cw, ch))
        except Exception:
            return None
    with ThreadPoolExecutor(12) as ex:
        got = [g for g in ex.map(grab, json.load(open(path, encoding="utf-8"))) if g]
    if not got:
        return {}
    sheet = Image.new("RGB", (cw * cols, ch * -(-len(got) // cols)))
    m = {}
    for k, (i, im) in enumerate(got):
        sheet.paste(im, ((k % cols) * cw, (k // cols) * ch))
        m[i] = k
    sheet.save(out, quality=72, optimize=True)
    return m


if __name__ == "__main__":
    main()
