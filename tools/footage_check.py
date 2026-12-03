"""Semak fail footage sebelum edit dan asingkan ikut keadaan.

Kategori:
  ok         - boleh dibaca penuh (Windows cuma tiada thumbnail HEVC)
  livephoto  - .MOV pendek (<= 4 s) yang ada gambar IMG_xxxx sama nama (Live Photo)
  terpotong  - ada data tapi moov/index rosak atau decode gagal separuh jalan
  kosong     - saiz 0 / tiada stream video (perlu ambil semula dari iPhone)

Guna:
  python tools/footage_check.py FOOTAGE_DIR [--ref KLIP_OK.MOV] [--fix]
--fix cuba baiki fail terpotong dengan `untrunc REF RosaK` (perlu untrunc dalam PATH),
hasil disimpan sebelah fail asal sebagai *_fixed.mp4 dan disemak semula.
Output: FOOTAGE_DIR/_check.json + jadual ringkas, termasuk jumlah minit footage OK.
"""
import json, subprocess, sys
from pathlib import Path

VID = {".mov", ".mp4", ".m4v"}
IMG = {".heic", ".jpg", ".jpeg", ".png"}


def probe(p):
    r = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration:stream=codec_type,codec_name",
                        "-of", "json", str(p)], capture_output=True, text=True)
    if r.returncode != 0:
        return None, r.stderr.strip()[:200]
    try:
        return json.loads(r.stdout), ""
    except json.JSONDecodeError:
        return None, "ffprobe json rosak"


def decodes(p, dur):
    # decode 2 s terakhir: fail terpotong biasanya gagal di hujung
    ss = max(0.0, dur - 2.0)
    r = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{ss:.2f}", "-i", str(p), "-t", "2", "-f", "null", "-"],
                       capture_output=True, text=True)
    return r.returncode == 0 and "error" not in r.stderr.lower()


def classify(p, images):
    if p.stat().st_size == 0:
        return "kosong", 0.0, "0 bait"
    info, err = probe(p)
    if info is None:
        return "terpotong", 0.0, err or "ffprobe gagal"
    streams = [s.get("codec_type") for s in info.get("streams", [])]
    if "video" not in streams:
        return "kosong", 0.0, "tiada stream video"
    dur = float(info.get("format", {}).get("duration") or 0)
    if dur <= 0:
        return "terpotong", 0.0, "tempoh 0"
    if not decodes(p, dur):
        return "terpotong", dur, "decode gagal di hujung"
    if dur <= 4.0 and p.stem.upper() in images:
        return "livephoto", dur, "ada gambar sama nama"
    return "ok", dur, ""


def main():
    a = sys.argv[1:]
    if not a:
        sys.exit(__doc__)
    root = Path(a[0])
    ref = Path(a[a.index("--ref") + 1]) if "--ref" in a else None
    fix = "--fix" in a
    files = sorted(f for f in root.rglob("*") if f.is_file())
    images = {f.stem.upper() for f in files if f.suffix.lower() in IMG}
    rows = []
    for f in files:
        if f.suffix.lower() not in VID or f.stem.endswith("_fixed"):
            continue
        cat, dur, why = classify(f, images)
        row = {"file": str(f.relative_to(root)), "cat": cat, "dur": round(dur, 2), "size_mb": round(f.stat().st_size / 1e6, 1), "why": why}
        if cat == "terpotong" and fix and ref:
            out = f.with_name(f.stem + "_fixed.mp4")
            subprocess.run(["untrunc", "-dst", str(out), str(ref), str(f)], capture_output=True)
            if out.exists():
                c2, d2, _ = classify(out, set())
                row["fixed"] = {"file": out.name, "cat": c2, "dur": round(d2, 2)}
        rows.append(row)
        print(f"{row['cat']:10} {row['dur']:7.1f}s {row['size_mb']:8.1f}MB  {row['file']}  {why}")
    tot = {}
    for r in rows:
        tot.setdefault(r["cat"], [0, 0.0])
        tot[r["cat"]][0] += 1
        tot[r["cat"]][1] += r["dur"]
    print("\nRingkasan:")
    for k, (n, d) in sorted(tot.items()):
        print(f"  {k:10} {n:4} fail  {d / 60:6.1f} min")
    (root / "_check.json").write_text(json.dumps({"files": rows, "summary": tot}, indent=1, ensure_ascii=False), encoding="utf-8")


if __name__ == "__main__":
    main()
