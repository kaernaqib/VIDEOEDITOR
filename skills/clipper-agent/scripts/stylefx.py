"""Brand style packs for the clipper: read a locked style.json (brand-style / reel-editor) and turn it into
caption settings, extra ASS events (phrase-stack hook, keyword pops, flash words), zoom punches,
flash filters and synthesised SFX.

Packs: "utama" (skills/brand-style/brand/utama), "authority", "omgadrian" (skills/reel-editor/styles/...).
A brief / clip picks one with "style": "<name>"; anything the brief forbids is switched off with
"style_off": ["kw_pop", "flash", "punch", "sfx", "stack_hook"].
"""
import json, math, re, wave
from pathlib import Path

import numpy as np

SKILLS = Path(__file__).resolve().parents[2]
SR = 48000
BUT_WORDS = {"but", "however", "tapi", "tetapi", "namun", "sebenarnya", "actually", "except"}


def find_pack(name):
    for p in (SKILLS / "brand-style" / "brand" / name / "style.json",
              SKILLS / "reel-editor" / "styles" / name / "style.json"):
        if p.exists():
            return json.loads(p.read_text(encoding="utf-8"))
    raise SystemExit(f"style pack '{name}' not found (looked in brand-style/brand and reel-editor/styles)")


def settings(name, off=()):
    """Normalised render settings for a pack."""
    if not name or name == "default":
        return None
    pk = find_pack(name)
    off = set(off or ())
    s = {"name": name, "caption_font": "Montserrat Black", "caption_size": 80, "caption_outline": 6,
         "caption_upper": True, "hl": "kw", "accent": "#FFD21F", "caption_y": 0.76, "hook": "box",
         "kw_pop": False, "flash": False, "punch": None, "sfx": False, "cut_punch": 1.12}
    if name == "utama":
        col = pk["colors"]["yellow"]
        el, tr = pk["elements"], pk["transitions"]
        s.update(caption_font="Anton", caption_size=92, caption_outline=6, accent=col, hook="stack",
                 stack=el["phrase_stack"], kw=el["keyword_bottom"], kw_pop=True,
                 flash=True, flash_cfg=tr, punch=tr["punch_in"], sfx=True, cut_punch=1.08,
                 kw_range=pk.get("per_reel", {}).get("keyword_bottom", [2, 4]),
                 flash_max=max(pk.get("per_reel", {}).get("flash", [1, 2])))
    elif name == "authority":
        s.update(accent=pk["colors"]["keyword"], cut_punch=1.12)
    elif name == "omgadrian":
        s.update(caption_font="Instrument Serif", caption_size=70, caption_outline=3, caption_upper=False,
                 accent="#FFD21F", hook="stack", stack={"step_s": 0.4, "scale_in": [1.35, 1.0], "y_frac": 0.06},
                 cut_punch=1.06)
    for k in off:
        if k == "stack_hook":
            s["hook"] = "box"
        elif k in ("kw_pop", "flash", "sfx", "punch"):
            s[k] = None
    return s


# ------------------------------------------------------------------ planning
def norm(w):
    return re.sub(r"[^\w']", "", w.lower())


def plan(ws, clip, st, dur):
    """ws: words already remapped to clip time [{w,s,e}]. Returns pops, flashes, punches, hook_lines."""
    out = {"pops": [], "flashes": [], "punches": [], "hook_lines": [], "hook_end": float(clip.get("hook_sec", 3.2))}
    hook = clip.get("hook")
    if hook and st["hook"] == "stack":
        lines = [l.strip() for l in hook.split("|") if l.strip()]
        step = st["stack"]["step_s"]
        out["hook_lines"] = [(i * step, l) for i, l in enumerate(lines)]
        out["hook_end"] = max(out["hook_end"], len(lines) * step + 2.2)
    start_after = out["hook_end"] + 0.3
    if st.get("kw_pop"):
        kws = {norm(k): k for k in clip.get("keywords", [])}
        lo, hi = st.get("kw_range", [2, 4])
        last = -9
        for w in ws:
            k = norm(w["w"])
            if k in kws and w["s"] > start_after and w["s"] - last >= 4.0 and w["s"] < dur - 1.0:
                out["pops"].append((w["s"], kws.pop(k).upper()))
                last = w["s"]
                if len(out["pops"]) >= hi:
                    break
    if st.get("flash"):
        given = clip.get("flash")
        if given is not None:   # explicit list from clips.json (clip time is computed by the caller)
            out["flashes"] = given
        else:
            last = -99
            for w in ws:
                if norm(w["w"]) in BUT_WORDS and w["s"] > start_after and w["s"] - last > 12 and w["s"] < dur - 2.5:
                    if all(abs(w["s"] - p[0]) > 1.5 for p in out["pops"]):
                        out["flashes"].append({"t": w["s"], "word": norm(w["w"]).upper(), "kind": "bw"})
                        last = w["s"]
                if len(out["flashes"]) >= st.get("flash_max", 2):
                    break
    if st.get("punch"):
        out["punches"] = [p[0] for p in out["pops"]][: st["punch"].get("max_per_reel", 3)]
    return out


# ------------------------------------------------------------------ ASS
def ass_color(hexc):
    h = hexc.lstrip("#")
    return f"&H00{h[4:6]}{h[2:4]}{h[0:2]}".upper()


def ats(t):
    cs = int(round(max(0.0, t) * 100))
    return f"{cs // 360000}:{cs // 6000 % 60:02d}:{cs // 100 % 60:02d}.{cs % 100:02d}"


def ass_styles(st):
    y = ass_color(st["accent"])
    return (f"Style: Stack,Anton,140,{y},{y},&H00000000,&H64000000,0,0,0,0,100,100,0,0,1,6,4,8,40,40,0,1\n"
            f"Style: Kw,Anton,118,{y},{y},{y},&H00000000,0,0,0,0,100,100,1,0,1,0,0,5,40,40,0,1\n"
            f"Style: FlashW,Anton,150,&H00FFFFFF,&H00FFFFFF,&H00000000,&H64000000,0,0,0,0,100,100,1,0,1,5,3,5,40,40,0,1\n"
            f"Style: FlashS,Instrument Serif,150,&H00FFFFFF,&H00FFFFFF,&H00000000,&H64000000,0,1,0,0,100,100,0,0,1,3,3,5,40,40,0,1\n")


def ass_events(fx, st, W, H, dur):
    ev = []
    y = ass_color(st["accent"])
    if fx["hook_lines"]:
        sc = st["stack"].get("scale_in", [1.35, 1.0])
        top = H * st["stack"].get("y_frac", 0.06)
        sizes = [min(150, int(0.9 * W / (0.46 * max(4, len(l))))) for _, l in fx["hook_lines"]]
        yy = top
        for (t0, line), sz in zip(fx["hook_lines"], sizes):
            ev.append(f"Dialogue: 3,{ats(t0)},{ats(fx['hook_end'])},Stack,,0,0,0,,"
                      f"{{\\an8\\pos({W // 2},{int(yy)})\\fs{sz}\\fscx{int(sc[0] * 100)}\\fscy{int(sc[0] * 100)}"
                      f"\\t(0,170,\\fscx100\\fscy100)\\fad(0,180)}}{line.upper()}")
            yy += sz * 1.02
    for i, (t0, word) in enumerate(fx["pops"]):
        nxt = fx["pops"][i + 1][0] if i + 1 < len(fx["pops"]) else dur
        t1 = min(t0 + float(st["kw"].get("hold_s", 2.0)), nxt - 0.05, dur)
        sc = int(st["kw"].get("scale_in", [2.2, 1.0])[0] * 100)
        ky = int(H * 0.885)
        anim = (f"\\fscx{sc}\\fscy{sc}\\t(0,160,\\fscx100\\fscy100)"
                f"\\t(160,200,\\frz3)\\t(200,240,\\frz-3)\\t(240,280,\\frz0)\\fad(0,150)")
        ev.append(f"Dialogue: 3,{ats(t0)},{ats(t1)},Kw,,0,0,0,,{{\\an5\\pos({W // 2},{ky}){anim}\\bord12\\3c{y}\\blur14\\alpha&H80&}}{word}")
        ev.append(f"Dialogue: 4,{ats(t0)},{ats(t1)},Kw,,0,0,0,,{{\\an5\\pos({W // 2},{ky}){anim}\\bord3\\3c&H00000000&}}{word}")
    for f in fx["flashes"]:
        t0 = f["t"]
        style = "FlashS" if f.get("kind") == "film" else "FlashW"
        ev.append(f"Dialogue: 4,{ats(t0)},{ats(min(dur, t0 + 1.2))},{style},,0,0,0,,"
                  f"{{\\an5\\pos({W // 2},{int(H * 0.24)})\\fscx120\\fscy120\\t(0,120,\\fscx100\\fscy100)\\fad(0,150)}}{f['word']}")
    return ev


# ------------------------------------------------------------------ video filters
def flash_filters(fx, dur):
    parts = []
    for f in fx["flashes"]:
        t0, t1 = f["t"], min(dur, f["t"] + float(f.get("len", 1.6)))
        en = f"enable='between(t,{t0:.3f},{t1:.3f})'"
        if f.get("kind") == "film":
            parts.append(f"colorchannelmixer=.393:.769:.189:0:.349:.686:.168:0:.272:.534:.131:{en}")
            parts.append(f"eq=contrast=1.15:{en}")
        else:
            parts.append(f"hue=s=0:{en}")
            parts.append(f"eq=contrast=1.2:{en}")
        parts.append(f"drawbox=x=0:y=0:w=iw:h=ih:color=white@0.85:t=fill:enable='between(t,{t0:.3f},{t0 + 0.06:.3f})'")
        parts.append(f"drawbox=x=0:y=0:w=iw:h=ih:color=white@0.4:t=fill:enable='between(t,{t0 + 0.06:.3f},{t0 + 0.12:.3f})'")
    return ",".join(parts)


def spike_terms(punches, fps, zoom=1.25, ramp_s=0.15, hold_s=1.1):
    """zoompan sub-expressions (by input frame `in`) for quick punch-ins; combine with max()."""
    terms = []
    for t in punches:
        f0, fr, fh = round(t * fps), max(1, round(ramp_s * fps)), round(hold_s * fps)
        terms.append(f"if(between(in,{f0},{f0 + fr}),1+{zoom - 1:.3f}*(in-{f0})/{fr},"
                     f"if(between(in,{f0 + fr},{f0 + fr + fh}),{zoom:.3f},1))")
    return terms


# ------------------------------------------------------------------ SFX (synthesised, no licence issues)
def _write(path, x):
    x = np.clip(x, -1, 1)
    with wave.open(str(path), "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes((x * 32767).astype(np.int16).tobytes())


def make_sfx(d):
    d = Path(d); d.mkdir(parents=True, exist_ok=True)
    rng = np.random.default_rng(7)
    def env(n, a, k):
        t = np.arange(n) / SR
        return np.minimum(1, t / a) * np.exp(-t * k)
    if not (d / "pop.wav").exists():
        n = int(0.12 * SR); t = np.arange(n) / SR
        f = 1100 * np.exp(-t * 18) + 350
        _write(d / "pop.wav", 0.8 * np.sin(2 * np.pi * np.cumsum(f) / SR) * env(n, 0.002, 38))
    if not (d / "thud.wav").exists():
        n = int(0.45 * SR); t = np.arange(n) / SR
        f = 95 * np.exp(-t * 6) + 42
        body = np.sin(2 * np.pi * np.cumsum(f) / SR) * env(n, 0.003, 9)
        click = rng.standard_normal(n) * env(n, 0.0005, 160) * 0.35
        _write(d / "thud.wav", 0.95 * body + click)
    if not (d / "whoosh.wav").exists():
        n = int(0.55 * SR); t = np.arange(n) / SR
        noise = rng.standard_normal(n)
        out, y, cut = np.zeros(n), 0.0, np.linspace(0.02, 0.35, n) ** 1.5   # sweeping one-pole low-pass
        for i in range(n):
            y += cut[i] * (noise[i] - y); out[i] = y
        _write(d / "whoosh.wav", 1.6 * out * np.sin(np.pi * t / t[-1]) ** 2)
    if not (d / "click.wav").exists():
        n = int(0.03 * SR)
        _write(d / "click.wav", rng.standard_normal(n) * env(n, 0.0003, 260) * 0.7)
    return d


def sfx_events(fx):
    ev = [("thud", t) for t, _ in fx["hook_lines"]]
    ev += [("pop", t) for t, _ in fx["pops"]]
    ev += [("whoosh", max(0, f["t"] - 0.08)) for f in fx["flashes"]]
    return sorted(ev, key=lambda e: e[1])
