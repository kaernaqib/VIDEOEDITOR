"""Ringkaskan analytics Zernio (output analytics_get_analytics) untuk skill story-sell.

Guna: python3 -I analyze.py <fail.json> [<fail2.json> ...]
Fail boleh jadi {"result": "<json string>"} (dari tool-results) atau JSON terus.
Cetak jadual per post (metrik per 1k view) dan ringkasan median.
"""
import json
import statistics
import sys


def load(path):
    d = json.load(open(path, encoding="utf-8"))
    if isinstance(d, dict) and isinstance(d.get("result"), str):
        d = json.loads(d["result"])
    return d.get("posts", [])


def main(paths):
    posts, seen = [], set()
    for p in paths:
        for x in load(p):
            if x["_id"] not in seen:
                seen.add(x["_id"])
                posts.append(x)
    rows = []
    for p in posts:
        a = p.get("analytics") or {}
        v = a.get("views") or 0
        if not v:
            continue
        k = 1000.0 / v
        rows.append({
            "date": p.get("publishedAt", "")[:10],
            "views": v,
            "f1k": a.get("follows", 0) * k,
            "sh1k": a.get("shares", 0) * k,
            "sv1k": a.get("saves", 0) * k,
            "cm": a.get("comments", 0),
            "watch": (a.get("igReelsAvgWatchTime") or 0) / 1000.0,
            "dur": a.get("videoDurationSeconds") or 0,
            "text": (p.get("content") or "").replace("\n", " ")[:110],
        })
    rows.sort(key=lambda r: r["views"], reverse=True)
    print("tarikh       view   fol/1k sh/1k sv/1k  kom  tonton/durasi | caption")
    for r in rows:
        print("%s %7d %6.1f %5.1f %5.1f %4d %5.1fs/%5.1fs | %s" % (
            r["date"], r["views"], r["f1k"], r["sh1k"], r["sv1k"], r["cm"], r["watch"], r["dur"], r["text"]))
    if rows:
        med = lambda key: statistics.median(r[key] for r in rows)
        print("\nPost: %d | median view %.0f | fol/1k %.1f | sh/1k %.1f | sv/1k %.1f | tonton %.1fs" % (
            len(rows), med("views"), med("f1k"), med("sh1k"), med("sv1k"), med("watch")))
        top = sorted(rows, key=lambda r: r["f1k"] * min(r["views"], 20000), reverse=True)[:5]
        print("\nTop 5 ikut follow (diberat view):")
        for r in top:
            print("  %s %6d view %4.1f fol/1k | %s" % (r["date"], r["views"], r["f1k"], r["text"]))


if __name__ == "__main__":
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    main(sys.argv[1:])
