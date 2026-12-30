#!/usr/bin/env python3
"""Growth System: lapisan data (ganti Sandcastles) untuk skill growth-*.

Semua nombor dikira di sini, bukan diteka oleh Claude.

Subcommand:
  normalize  output mentah Apify IG / TikTok, YTPuller, Zernio -> videos.jsonl (skema sama)
  score      outlier score (views / purata channel 90 hari sebelum video), tapis engagement
  shortlist  senarai calon untuk Claude tapis relevan (jadual ringkas)
  stub       fail analysis.jsonl kosong (satu baris setiap video) untuk Claude isi
  report     agregat dari analysis.jsonl: bucket topik, hook, format, piramid, gelang
  matrix     matriks format (struktur x visual): bilangan, median outlier, ruang kosong
  powerwords frasa hook yang menang (lift ikut outlier), BM + English
  apify      jalankan actor Apify terus (REST) dan simpan dataset ke fail
  research   cari video pesaing yang sentuh topik sama, untuk substance sheet\n  coach      audit channel sendiri: N video terakhir vs sebelumnya, ikut bucket / hook / format

Fail kerja: growth/<slug>/ (lihat growth-system/SKILL.md).
"""
import argparse
import csv
import json
import math
import re
import statistics as st
import sys
from collections import Counter, defaultdict
from datetime import datetime, timedelta, timezone

# ---------- util ----------

def load(path):
    """Baca .jsonl, .json (list atau {items:[...]}) atau .csv."""
    if path.endswith(".jsonl"):
        with open(path, encoding="utf-8") as f:
            return [json.loads(l) for l in f if l.strip()]
    if path.endswith(".csv"):
        with open(path, encoding="utf-8-sig", newline="") as f:
            return list(csv.DictReader(f))
    with open(path, encoding="utf-8") as f:
        d = json.load(f)
    if isinstance(d, dict):
        for k in ("items", "data", "posts", "videos", "entries", "result"):
            if isinstance(d.get(k), list):
                return d[k]
        return [d]
    return d


def dump(rows, path):
    with open(path, "w", encoding="utf-8") as f:
        for r in rows:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")


def num(x):
    try:
        if x is None or x == "":
            return None
        return float(x)
    except (TypeError, ValueError):
        return None


def parse_time(x):
    if x is None or x == "":
        return None
    if isinstance(x, (int, float)):
        v = float(x)
        if v > 1e12:
            v /= 1000
        return datetime.fromtimestamp(v, tz=timezone.utc)
    s = str(x).strip()
    if re.fullmatch(r"\d{8}", s):  # YYYYMMDD (yt-dlp / YTPuller uploadDate)
        return datetime.strptime(s, "%Y%m%d").replace(tzinfo=timezone.utc)
    if re.fullmatch(r"\d{10,13}", s):
        return parse_time(int(s))
    s = s.replace("Z", "+00:00")
    try:
        d = datetime.fromisoformat(s)
    except ValueError:
        return None
    return d if d.tzinfo else d.replace(tzinfo=timezone.utc)


def first(d, *keys):
    for k in keys:
        cur = d
        ok = True
        for part in k.split("."):
            if isinstance(cur, dict) and part in cur and cur[part] not in (None, ""):
                cur = cur[part]
            else:
                ok = False
                break
        if ok:
            return cur
    return None


def med(xs):
    xs = [x for x in xs if x is not None]
    return st.median(xs) if xs else None


def fmt(x, nd=1):
    if x is None:
        return "-"
    if isinstance(x, float):
        return f"{x:.{nd}f}"
    return str(x)


def human(n):
    if n is None:
        return "-"
    n = float(n)
    for unit, div in (("M", 1e6), ("k", 1e3)):
        if n >= div:
            return f"{n/div:.1f}{unit}"
    return str(int(n))

# ---------- normalize ----------

def norm_row(r, platform, handle_override=None):
    if platform == "ig":
        views = first(r, "videoPlayCount", "igPlayCount", "videoViewCount", "playCount")
        return {
            "id": str(first(r, "shortCode", "id", "pk")),
            "platform": "ig",
            "handle": handle_override or first(r, "ownerUsername", "metaData.username"),
            "url": first(r, "url", "inputUrl"),
            "posted_at": first(r, "timestamp"),
            "views": num(views),
            "likes": num(first(r, "likesCount")),
            "comments": num(first(r, "commentsCount")),
            "shares": num(first(r, "sharesCount", "reshareCount")),
            "duration": num(first(r, "videoDuration")),
            "caption": first(r, "caption") or "",
            "transcript": first(r, "transcript") or "",
            "pinned": bool(first(r, "isPinned")),
            "paid": bool(first(r, "paidPartnership")),
            "is_video": (first(r, "type") in (None, "Video")) and views is not None,
        }
    if platform == "tiktok":
        return {
            "id": str(first(r, "id", "postId", "aweme_id")),
            "platform": "tiktok",
            "handle": handle_override or first(r, "authorMeta.name", "author.uniqueId", "channel.username", "authorUsername"),
            "url": first(r, "webVideoUrl", "url", "postPage"),
            "posted_at": first(r, "createTimeISO", "createTime", "uploadedAtFormatted", "uploadedAt"),
            "views": num(first(r, "playCount", "views", "stats.playCount")),
            "likes": num(first(r, "diggCount", "likes", "stats.diggCount")),
            "comments": num(first(r, "commentCount", "comments", "stats.commentCount")),
            "shares": num(first(r, "shareCount", "shares", "stats.shareCount")),
            "duration": num(first(r, "videoMeta.duration", "video.duration", "duration")),
            "caption": first(r, "text", "title", "desc") or "",
            "transcript": first(r, "transcript", "subtitles") or "",
            "pinned": bool(first(r, "isPinned")),
            "paid": bool(first(r, "isAd", "isSponsored")),
            "sponsored": bool(r.get("isSponsored")),
            "is_video": True,
        }
    if platform == "yt":
        vid = first(r, "videoId", "id")
        return {
            "id": str(vid),
            "platform": "yt",
            "handle": handle_override or first(r, "channel", "uploader", "channelHandle"),
            "url": first(r, "url") or (f"https://www.youtube.com/watch?v={vid}" if vid else None),
            "posted_at": first(r, "uploadDate", "publishedAt", "timestamp"),
            "views": num(first(r, "viewCount", "views")),
            "likes": num(first(r, "likeCount", "likes")),
            "comments": num(first(r, "commentCount", "comments")),
            "shares": None,
            "duration": num(first(r, "duration")),
            "caption": first(r, "title") or "",
            "transcript": first(r, "transcript.text", "transcriptText") or "",
            "pinned": False,
            "paid": False,
            "is_video": True,
        }
    if platform == "fb":      # apify/facebook-posts-scraper
        m = first(r, "media") or [{}]
        m = m[0] if isinstance(m, list) and m and isinstance(m[0], dict) else {}
        ms = first(m, "playable_duration_in_ms", "length_in_second")
        return {
            "id": str(first(r, "postId", "post_id")),
            "platform": "fb",
            "handle": handle_override or first(r, "pageName", "user.name"),
            "url": first(r, "url", "topLevelUrl"),
            "posted_at": first(r, "time", "timestamp"),
            "views": num(first(r, "viewsCount", "videoPostViewCount")),
            "likes": num(first(r, "likes")),
            "comments": num(first(r, "comments")),
            "shares": num(first(r, "shares")),
            "duration": (num(ms) / 1000 if "playable_duration_in_ms" in m else num(ms)) if ms else None,
            "caption": first(r, "text") or "",
            "transcript": first(r, "captionText", "transcript") or "",
            "pinned": False,
            "paid": bool(first(r, "paidPartnership")),
            "sponsored": bool(first(r, "paidPartnership")),
            "is_video": bool(r.get("isVideo")),
        }
    if platform == "zernio":
        a = r.get("analytics") or r.get("metrics") or {}
        g = lambda *k: first(r, *k) if first(r, *k) is not None else first(a, *k)
        return {
            "id": str(g("_id", "id", "postId", "platformPostId")),
            "platform": g("platform") or "zernio",
            "handle": handle_override or g("accountUsername", "username", "account.username"),
            "url": g("platformPostUrl", "url", "permalink"),
            "posted_at": g("publishedAt", "scheduledFor", "createdAt"),
            "views": num(g("views", "plays", "videoViews", "impressions")),
            "likes": num(g("likes")),
            "comments": num(g("comments")),
            "shares": num(g("shares")),
            "duration": None,
            "caption": g("content", "caption", "text") or "",
            "transcript": "",
            "pinned": False,
            "paid": False,
            "is_video": True,
        }
    raise SystemExit(f"platform tak dikenali: {platform}")


def cmd_normalize(a):
    out, seen = [], set()
    for path in a.inputs:
        for r in load(path):
            if not isinstance(r, dict) or r.get("error"):
                continue
            n = norm_row(r, a.platform, a.handle)
            key = (n["platform"], n["id"])
            if n["id"] in ("None", "") or key in seen:
                continue
            seen.add(key)
            if not n["is_video"]:
                continue
            out.append(n)
    if a.append:
        try:
            old = load(a.out)
        except FileNotFoundError:
            old = []
        keys = {(o["platform"], o["id"]) for o in out}
        out = [o for o in old if (o["platform"], o["id"]) not in keys] + out
    # nama sama di dua platform = dua channel berbeza (purata views lain): "nama (IG)", "nama (YT)"
    pf = defaultdict(set)
    for o in out:
        pf[re.sub(r" \((IG|YT|FB)\)$", "", o["handle"] or "")].add(o["platform"])
    for o in out:
        tag = {"ig": " (IG)", "yt": " (YT)", "fb": " (FB)"}.get(o["platform"])
        if tag and o["handle"] and not o["handle"].endswith(tag) and len(pf[o["handle"]]) > 1:
            o["handle"] += tag
    dump(out, a.out)
    by = Counter(o["handle"] for o in out)
    print(f"{len(out)} video -> {a.out}")
    for h, c in by.most_common():
        print(f"  {h}: {c}")

# ---------- score ----------

def cmd_score(a):
    rows = load(a.videos)
    now = datetime.now(timezone.utc)
    cutoff = now - timedelta(days=a.days)
    dropped = Counter()
    by_ch = defaultdict(list)
    for r in rows:
        t = parse_time(r.get("posted_at"))
        r["_t"] = t
        if r.get("views") is not None and t is not None:
            by_ch[r["handle"]].append(r)
    out = []
    for h, vids in by_ch.items():
        vids.sort(key=lambda r: r["_t"])
        allv = [v["views"] for v in vids if v["views"]]
        ch_avg = st.mean(allv) if allv else None
        for i, r in enumerate(vids):
            prior = [v["views"] for v in vids[:i]
                     if v["views"] and (r["_t"] - v["_t"]).days <= a.baseline_days]
            base_src = "rolling"
            if len(prior) >= a.min_prior:
                base = st.mean(prior)
            else:
                others = [v["views"] for v in vids if v is not r and v["views"]]
                base = st.mean(others) if others else ch_avg
                base_src = "channel"
            r["baseline"] = round(base, 1) if base else None
            r["baseline_src"] = base_src
            r["outlier"] = round(r["views"] / base, 2) if base else None
            r["capped"] = False
            if r["outlier"] is not None and r["outlier"] > a.cap:
                r["capped"] = True
            eng_n = (r.get("likes") or 0) + (r.get("comments") or 0)
            r["engagement"] = round(eng_n / r["views"], 4) if r["views"] else None
            r["channel_videos"] = len(vids)
            if r["_t"] < cutoff:
                dropped["lebih lama dari %d hari" % a.days] += 1
                continue
            if r.get("pinned"):
                dropped["pinned"] += 1
                continue
            if r.get("sponsored") if a.keep_promo else r.get("paid"):
                dropped["paid partnership"] += 1
                continue
            if r["engagement"] is not None and r["engagement"] < a.min_eng and (r.get("likes") is not None):
                dropped["engagement < %.0f%%" % (a.min_eng * 100)] += 1
                continue
            out.append(r)
    for r in rows:
        if r.get("views") is None or r.get("_t") is None:
            dropped["tiada views / tarikh"] += 1
    out.sort(key=lambda r: (r["capped"], -(r["outlier"] or 0)))
    for r in out:
        r["posted_at"] = r["_t"].isoformat()
        r.pop("_t", None)
        r["rank"] = None
    for i, r in enumerate(out, 1):
        r["rank"] = i
    dump(out, a.out)
    print(f"{len(rows)} masuk, {len(out)} lulus -> {a.out}")
    for k, v in dropped.most_common():
        print(f"  dibuang {v}: {k}")
    capped = sum(r["capped"] for r in out)
    if capped:
        print(f"  {capped} video outlier > {a.cap}x (ditanda 'capped', diletak di hujung; semak manual)")

# ---------- shortlist / stub ----------

def cmd_shortlist(a):
    rows = load(a.scored)[: a.n]
    print(f"| # | akaun | outlier | views | eng | tarikh | caption / hook | url |")
    print("|---|---|---|---|---|---|---|---|")
    for r in rows:
        cap = (r.get("caption") or "").replace("\n", " ").replace("|", "/")[:90]
        print(f"| {r['rank']} | {r['handle']} | {fmt(r['outlier'])}x | {human(r['views'])} | "
              f"{fmt((r.get('engagement') or 0)*100)}% | {str(r['posted_at'])[:10]} | {cap} | {r.get('url') or ''} |")


ANALYSIS_FIELDS = [
    "relevant", "exclude_reason", "bucket", "topic", "angle", "hook_spoken", "hook_text",
    "hook_type", "structure", "visual", "pyramid", "ring", "proof", "cta", "power_phrases", "notes",
]


def cmd_stub(a):
    rows = load(a.scored)[: a.n]
    out = []
    for r in rows:
        rec = {k: r.get(k) for k in ("id", "platform", "handle", "url", "rank", "outlier", "views", "posted_at")}
        rec["caption"] = (r.get("caption") or "")[:400]
        rec["has_transcript"] = bool(r.get("transcript"))
        for k in ANALYSIS_FIELDS:
            rec[k] = None
        out.append(rec)
    dump(out, a.out)
    print(f"{len(out)} rekod kosong -> {a.out}. Isi medan: {', '.join(ANALYSIS_FIELDS)}")

# ---------- report ----------

def group_stats(rows, key, hit=2.0):
    g = defaultdict(list)
    for r in rows:
        k = r.get(key)
        ks = k if isinstance(k, list) else [k]
        for kk in ks:
            if kk not in (None, ""):
                g[kk].append(r.get("outlier") or 0)
    res = []
    for k, xs in g.items():
        res.append({
            key: k, "n": len(xs), "median_outlier": round(med(xs), 2),
            "hit_rate": round(sum(x >= hit for x in xs) / len(xs), 2),
        })
    res.sort(key=lambda d: (-d["median_outlier"], -d["n"]))
    return res


def md_table(rows, cols):
    if not rows:
        return "_(tiada data)_\n"
    s = "| " + " | ".join(cols) + " |\n|" + "---|" * len(cols) + "\n"
    for r in rows:
        s += "| " + " | ".join(fmt(r.get(c), 2) for c in cols) + " |\n"
    return s


def relevant(rows):
    return [r for r in rows if r.get("relevant") in (True, "true", "ya", 1)]


def cmd_report(a):
    rows = load(a.analysis)
    rel = relevant(rows)
    exc = Counter(r.get("exclude_reason") or "tiada sebab" for r in rows if r not in rel)
    out = [f"# Laporan niche ({len(rel)} relevan dari {len(rows)} dianalisis)\n"]
    if exc:
        out.append("Dibuang: " + ", ".join(f"{v} {k}" for k, v in exc.most_common()) + "\n")
    for key, title in (("bucket", "Bucket topik"), ("hook_type", "Jenis hook"), ("structure", "Struktur cerita"),
                       ("visual", "Layout visual"), ("pyramid", "Tahap piramid (1 fakta, 2 penerangan, 3 aplikasi, 4 cerita)"),
                       ("ring", "Gelang bullseye (1 ICP tepat .. 5 terlalu luas)")):
        out.append(f"\n## {title}\n")
        out.append(md_table(group_stats(rel, key, a.hit), [key, "n", "median_outlier", "hit_rate"]))
    out.append(f"\nhit_rate = bahagian video dengan outlier >= {a.hit}x. Sampel kecil (n < 3) = hipotesis sahaja.\n")
    text = "".join(out)
    if a.out:
        open(a.out, "w", encoding="utf-8").write(text)
        print(f"-> {a.out}")
    else:
        print(text)

# ---------- matrix ----------

def cmd_matrix(a):
    rows = relevant(load(a.analysis))
    structs = [s for s, _ in Counter(r["structure"] for r in rows if r.get("structure")).most_common()]
    visuals = [v for v, _ in Counter(r["visual"] for r in rows if r.get("visual")).most_common()]
    for extra in (a.add_visual or []):
        if extra not in visuals:
            visuals.append(extra)
    for extra in (a.add_structure or []):
        if extra not in structs:
            structs.append(extra)
    cell = defaultdict(list)
    for r in rows:
        cell[(r.get("structure"), r.get("visual"))].append(r.get("outlier") or 0)
    data = {"structures": structs, "visuals": visuals, "cells": []}
    lines = ["| struktur \\ visual | " + " | ".join(visuals) + " |", "|---|" + "---|" * len(visuals)]
    for s in structs:
        cells = []
        for v in visuals:
            xs = cell.get((s, v), [])
            m = med(xs)
            data["cells"].append({"structure": s, "visual": v, "n": len(xs), "median_outlier": m})
            cells.append("· kosong" if not xs else f"{len(xs)} / {fmt(m)}x")
        lines.append(f"| {s} | " + " | ".join(cells) + " |")
    print("Sel = bilangan video / median outlier. '· kosong' = ruang kosong (tiada pesaing buat).\n")
    print("\n".join(lines))
    if a.json:
        json.dump(data, open(a.json, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        print(f"\n-> {a.json}")

# ---------- powerwords ----------

STOP = set("""
a an the and or but if of to in on at for with from by is are was were be been being it its this that these those
he she we they me our their him her them as so do does did not no yes just can will would should
have has had what how why when who which there here than then too very also about into out up down over more most
dia kita kami mereka ni tu ini itu yang dan atau tapi kalau jika untuk dengan dari ke di pada
dalam ada tak tidak bukan nak mahu boleh akan dah sudah lagi je jer pun lah kah ke la nya macam mana apa kenapa bila
siapa sini situ satu sangat paling lebih semua orang buat jadi kena guna
""".split())


def tokens(s):
    s = (s or "").lower()
    s = re.sub(r"[^\w\s']", " ", s)
    return [w for w in s.split() if w]


def ngrams(ws, n):
    return [" ".join(ws[i:i + n]) for i in range(len(ws) - n + 1)]


def cmd_powerwords(a):
    rows = relevant(load(a.analysis))
    field = a.field
    texts = [((r.get(field) or "") if field != "both" else f"{r.get('hook_spoken') or ''} {r.get('hook_text') or ''}",
              r.get("outlier") or 0, r) for r in rows]
    texts = [t for t in texts if t[0].strip()]
    if not texts:
        raise SystemExit("tiada hook dalam analysis (isi hook_spoken / hook_text dulu)")
    all_med = med([o for _, o, _ in texts]) or 1
    stats = defaultdict(dict)  # frasa -> {indeks video: outlier}
    for idx, (text, o, r) in enumerate(texts):
        ws = tokens(text)
        for n in range(1, 6):
            for g in ngrams(ws, n):
                parts = g.split()
                if parts[0] in STOP or parts[-1] in STOP and n > 1 and parts[-1] not in ("ni", "tu"):
                    continue
                stats[g][idx] = o
        for p in (r.get("power_phrases") or []):
            p = " ".join(tokens(p))
            if p:
                stats[p][idx] = o
    # frasa dengan set video yang sama = frasa yang sama; simpan yang paling panjang
    best_by_set = {}
    for g, d in stats.items():
        if len(d) < a.min_n:
            continue
        key = frozenset(d)
        cur = best_by_set.get(key)
        if cur is None or len(g.split()) > len(cur.split()):
            best_by_set[key] = g
    res = []
    for key, g in best_by_set.items():
        xs = list(stats[g].values())
        lift = (med(xs) or 0) / all_med
        res.append({"phrase": g, "n": len(xs), "median_outlier": round(med(xs), 2), "lift": round(lift, 2),
                    "score": round(lift * math.log1p(len(xs)), 2)})
    res.sort(key=lambda d: -d["score"])
    res = res[: a.top]
    print(f"{len(texts)} hook, median outlier semua = {fmt(all_med)}x. lift = median frasa / median semua.\n")
    print(md_table(res, ["phrase", "n", "median_outlier", "lift"]))
    if a.json:
        json.dump(res, open(a.json, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        print(f"-> {a.json}")

# ---------- coach ----------

def cmd_coach(a):
    rows = load(a.analysis)
    rows = [r for r in rows if r.get("outlier") is not None]
    rows.sort(key=lambda r: str(r.get("posted_at")))
    recent, before = rows[-a.last:], rows[:-a.last]
    print(f"# Coach: {len(recent)} video terakhir vs {len(before)} sebelumnya\n")
    print(f"median outlier: terkini {fmt(med([r['outlier'] for r in recent]), 2)}x, sebelum {fmt(med([r['outlier'] for r in before]), 2)}x\n")
    for key in ("bucket", "hook_type", "structure", "visual"):
        if not any(r.get(key) for r in rows):
            continue
        g_new = {d[key]: d for d in group_stats(recent, key, a.hit)}
        g_old = {d[key]: d for d in group_stats(before, key, a.hit)}
        tab = []
        for k in set(g_new) | set(g_old):
            n, o = g_new.get(k, {}), g_old.get(k, {})
            tab.append({key: k, "n_terkini": n.get("n", 0), "outlier_terkini": n.get("median_outlier"),
                        "n_sebelum": o.get("n", 0), "outlier_sebelum": o.get("median_outlier")})
        tab.sort(key=lambda d: -(d["outlier_terkini"] or 0))
        print(f"## {key}\n")
        print(md_table(tab, [key, "n_terkini", "outlier_terkini", "n_sebelum", "outlier_sebelum"]))
    best = sorted(recent, key=lambda r: -r["outlier"])[:3]
    worst = sorted(recent, key=lambda r: r["outlier"])[:3]
    print("## Terbaik\n" + "".join(f"- {fmt(r['outlier'])}x {r.get('bucket')} / {r.get('hook_type')}: {(r.get('hook_spoken') or r.get('caption') or '')[:80]}\n" for r in best))
    print("\n## Terlemah\n" + "".join(f"- {fmt(r['outlier'])}x {r.get('bucket')} / {r.get('hook_type')}: {(r.get('hook_spoken') or r.get('caption') or '')[:80]}\n" for r in worst))


# ---------- apify (REST terus; token disuntik oleh proxy / env APIFY_TOKEN) ----------

def apify_req(method, path, body=None, timeout=120):
    import os, ssl, urllib.request
    url = "https://api.apify.com/v2" + path
    data = json.dumps(body).encode() if body is not None else None
    req = urllib.request.Request(url, data=data, method=method)
    req.add_header("Content-Type", "application/json")
    tok = os.environ.get("APIFY_TOKEN")
    if tok and tok != "proxy-injected":
        req.add_header("Authorization", "Bearer " + tok)
    ctx = None
    for ca in (os.environ.get("SSL_CERT_FILE"), "/root/.ccr/ca-bundle.crt"):
        if ca and os.path.exists(ca):
            ctx = ssl.create_default_context(cafile=ca)
            break
    with urllib.request.urlopen(req, timeout=timeout, context=ctx) as r:
        return json.loads(r.read().decode())


def cmd_apify(a):
    import time
    actor = a.actor.replace("/", "~")
    body = json.load(open(a.input, encoding="utf-8")) if a.input.endswith(".json") else json.loads(a.input)
    q = f"?maxTotalChargeUsd={a.max_usd}" if a.max_usd else ""
    run = apify_req("POST", f"/acts/{actor}/runs{q}", body)["data"]
    rid, ds = run["id"], run["defaultDatasetId"]
    print(f"run {rid} dimulakan ({a.actor})", flush=True)
    t0 = time.time()
    while True:
        st_ = apify_req("GET", f"/actor-runs/{rid}")["data"]
        if st_["status"] in ("SUCCEEDED", "FAILED", "ABORTED", "TIMED-OUT"):
            break
        if time.time() - t0 > a.wait:
            print(f"masih {st_['status']} selepas {a.wait}s; sambung kemudian: GET /actor-runs/{rid}")
            return
        time.sleep(10)
    items, off = [], 0
    while True:
        page = apify_req("GET", f"/datasets/{ds}/items?clean=true&format=json&offset={off}&limit=1000")
        items += page
        if len(page) < 1000:
            break
        off += 1000
    json.dump(items, open(a.out, "w", encoding="utf-8"), ensure_ascii=False)
    cost = st_.get("usageTotalUsd")
    print(f"{st_['status']}: {len(items)} item -> {a.out}" + (f", kos ${cost:.3f}" if cost is not None else ""))


# ---------- research (fasa 2: satu video) ----------

def cmd_research(a):
    """Cari video pesaing yang sentuh topik sama: transkrip + caption, susun ikut outlier."""
    import os
    d=a.data
    rows={}
    for fn in ("analysis.jsonl","scoredA.jsonl","scored.jsonl"):
        p=os.path.join(d,fn)
        if os.path.exists(p):
            for r in load(p):
                rows.setdefault(str(r["id"]),r)
    T={}
    tp=os.path.join(d,"transcripts.json")
    if os.path.exists(tp):
        T=json.load(open(tp,encoding="utf-8"))
    kws=[k.lower() for k in a.keywords]
    hits=[]
    for vid,r in rows.items():
        cap=(r.get("caption") or "")
        tx=(T.get(vid) or {}).get("transcript") or ""
        hay=(cap+" \n "+tx).lower()
        found=[k for k in kws if k in hay]
        if len(found)<a.min_match: continue
        hits.append((len(found),r.get("outlier") or 0,vid,r,cap,tx,found))
    hits.sort(key=lambda h:(-h[0],-h[1]))
    print(f"{len(hits)} video sentuh topik ({', '.join(kws)}), {sum(1 for h in hits if h[5])} ada transkrip\n")
    for n,o,vid,r,cap,tx,found in hits[:a.n]:
        print(f"## {r.get('handle')} · {fmt(o)}x · padan: {', '.join(found)} · {r.get('url','')}")
        print("CAP: "+cap.replace("\n"," ")[:200])
        if tx:
            low=tx.lower(); i=min([low.find(k) for k in found if low.find(k)>=0] or [0])
            print("TX: ..."+tx[max(0,i-150):i+450].replace("\n"," ")+"...")
        if r.get("angle"): print("SUDUT: "+str(r["angle"]))
        print()

# ---------- main ----------

def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sp = p.add_subparsers(dest="cmd", required=True)

    s = sp.add_parser("normalize")
    s.add_argument("--platform", required=True, choices=["ig", "tiktok", "yt", "fb", "zernio"])
    s.add_argument("--handle", help="paksa nama akaun (cth. YTPuller tanpa channel)")
    s.add_argument("--append", action="store_true", help="gabung dengan fail --out sedia ada")
    s.add_argument("-o", "--out", required=True)
    s.add_argument("inputs", nargs="+")
    s.set_defaults(f=cmd_normalize)

    s = sp.add_parser("score")
    s.add_argument("videos")
    s.add_argument("-o", "--out", required=True)
    s.add_argument("--days", type=int, default=180, help="hanya video dalam N hari terakhir")
    s.add_argument("--baseline-days", type=int, default=90, help="tetingkap purata bergerak sebelum video")
    s.add_argument("--min-prior", type=int, default=3, help="minimum video sebelumnya untuk purata bergerak")
    s.add_argument("--min-eng", type=float, default=0.02, help="(likes+comments)/views minimum")
    s.add_argument("--cap", type=float, default=200)
    s.add_argument("--keep-promo", action="store_true", help="TikTok: kekalkan video bertanda promosi (isAd), buang yang isSponsored sahaja. Untuk niche produk / brand")
    s.set_defaults(f=cmd_score)

    s = sp.add_parser("shortlist")
    s.add_argument("scored")
    s.add_argument("-n", type=int, default=130)
    s.set_defaults(f=cmd_shortlist)

    s = sp.add_parser("stub")
    s.add_argument("scored")
    s.add_argument("-o", "--out", required=True)
    s.add_argument("-n", type=int, default=130)
    s.set_defaults(f=cmd_stub)

    s = sp.add_parser("report")
    s.add_argument("analysis")
    s.add_argument("-o", "--out")
    s.add_argument("--hit", type=float, default=2.0)
    s.set_defaults(f=cmd_report)

    s = sp.add_parser("matrix")
    s.add_argument("analysis")
    s.add_argument("--json")
    s.add_argument("--add-visual", nargs="*", help="layout yang kau boleh buat tapi belum ada dalam data")
    s.add_argument("--add-structure", nargs="*")
    s.set_defaults(f=cmd_matrix)

    s = sp.add_parser("powerwords")
    s.add_argument("analysis")
    s.add_argument("--field", default="both", choices=["hook_spoken", "hook_text", "both"])
    s.add_argument("--min-n", type=int, default=2)
    s.add_argument("--top", type=int, default=40)
    s.add_argument("--json")
    s.set_defaults(f=cmd_powerwords)

    s = sp.add_parser("coach")
    s.add_argument("analysis", help="analysis.jsonl channel sendiri (dengan outlier)")
    s.add_argument("--last", type=int, default=7)
    s.add_argument("--hit", type=float, default=2.0)
    s.set_defaults(f=cmd_coach)

    s = sp.add_parser("research", help="cari video pesaing yang sentuh topik sama (fasa 2)")
    s.add_argument("data", help="folder growth/<slug>/data")
    s.add_argument("keywords", nargs="+")
    s.add_argument("--min-match", type=int, default=1)
    s.add_argument("-n", type=int, default=12)
    s.set_defaults(f=cmd_research)

    s = sp.add_parser("apify", help="jalankan actor Apify dan simpan dataset")
    s.add_argument("actor", help="cth. apify/instagram-reel-scraper")
    s.add_argument("input", help="fail .json atau JSON terus")
    s.add_argument("-o", "--out", required=True)
    s.add_argument("--max-usd", type=float, help="had caj satu run (actor pay-per-event)")
    s.add_argument("--wait", type=int, default=1500, help="saat maksimum menunggu")
    s.set_defaults(f=cmd_apify)

    a = p.parse_args()
    a.f(a)


if __name__ == "__main__":
    main()
