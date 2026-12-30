#!/usr/bin/env python3
"""Buat fail geo untuk peta 3D dari GPX (Strava / Wikiloc / jam) atau way OpenStreetMap.

geo_make.py out.json --origin LAT,LON [--line trail=jejak.gpx] [--line road=osm:123,456] [--pad 0.05]
Way OSM disambung ikut turutan diberi. "tinggi" (warna peta) diambil dari titik GPX; kalau tiada, bagi --tinggi 300,1500.
"""
import argparse, json, math, urllib.request
import xml.etree.ElementTree as ET


def gpx(path):
    P, E = [], []
    for el in ET.parse(path).iter():
        if el.tag.split("}")[-1] in ("trkpt", "rtept"):
            P.append([float(el.get("lat")), float(el.get("lon"))])
            E += [float(c.text) for c in el if c.tag.split("}")[-1] == "ele" and c.text]
    return P, E


def osm(ids):
    out = []
    for i in ids.split(","):
        r = urllib.request.Request(f"https://api.openstreetmap.org/api/0.6/way/{int(i)}/full.json", headers={"User-Agent": "doku-geo/1.0"})
        d = json.load(urllib.request.urlopen(r, timeout=60))["elements"]
        nd = {e["id"]: [e["lat"], e["lon"]] for e in d if e["type"] == "node"}
        seg = [nd[n] for n in next(e for e in d if e["type"] == "way")["nodes"]]
        if out and math.dist(out[-1], seg[-1]) < math.dist(out[-1], seg[0]):
            seg = seg[::-1]
        out += seg
    return out


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("out"); ap.add_argument("--origin", required=True)
    ap.add_argument("--line", action="append", default=[]); ap.add_argument("--pad", type=float, default=.05); ap.add_argument("--tinggi")
    a = ap.parse_args(); lines, ele = {}, []
    for x in a.line:
        k, v = x.split("=", 1)
        if v.startswith("osm:"): lines[k] = osm(v[4:])
        else: lines[k], e = gpx(v); ele += e
    o = [float(v) for v in a.origin.split(",")]; P = [o] + [p for l in lines.values() for p in l]
    if a.tinggi: h = [float(v) for v in a.tinggi.split(",")]
    elif ele: h = [min(ele) - 100, max(ele)]
    else: raise SystemExit("tiada data tinggi: bagi --tinggi rendah,tinggi (meter)")
    la, lo = [p[0] for p in P], [p[1] for p in P]
    box = [min(la) - a.pad, min(lo) - a.pad, max(la) + a.pad, max(lo) + a.pad]
    json.dump({"sumber": "GPX / OpenStreetMap contributors (ODbL)", "origin": o, "box": box, "tinggi": h, "lines": lines}, open(a.out, "w"))
    print({k: len(v) for k, v in lines.items()}, "kotak", [round(v, 3) for v in box], "tinggi", h)


main()
