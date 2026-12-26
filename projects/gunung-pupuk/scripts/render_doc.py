"""Render satu part siri dokumentari TikTok Gunung Pupuk (disalin dari projects/gunung-baling-pulai).
python render_doc.py data/doc/part1.json <folder footage> <folder kerja> <out.mp4>

Spesifikasi part:
  {"part": 1, "of": 5, "hook": [3 baris], "hook_end": 4.2, "music": {"preset": "emotive", "gain": 0.09},
   "voice": "<voice_id ElevenLabs>", "model": "eleven_multilingual_v2", "voice_settings": {"speed": 1.15, "style": 0.5, ...},
   "beats": [ {"vo": "skrip", "clips": [...], "cards": [...]}, {"clips": [...]} (bunyi asal), ... ]}
Skrip VO: *kata* = kata kunci kuning dalam caption; {546 M|lima ratus empat puluh enam meter} = papar | sebut.
Klip: ["4589", in, out] (out null = ikut baki masa VO), ["4627", 9.2, "freeze"] = freeze frame,
      elemen ke-4 pilihan: {"kw": [[t_sumber, "TEKS"]], "sfx": [[t, "boing"]], "punch": [t], "eq": "...", "flash": [[t, "KATA", "film"]]}
Beat tanpa "vo" = bunyi asal penuh + subtitle ayat sebenar (dari spesifikasi reel/vlog).
Kad: {"rows": [...doc_cards...], "at": "kata" atau saat dari mula beat, "end": "kata"/saat/null, "y": 0.40}
VO dijana ElevenLabs (kunci disuntik proksi; tiada kunci dalam repo), cache ikut hash teks."""
import base64, hashlib, json, os, re, subprocess, sys, urllib.request, wave
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import render_reel as R  # noqa: E402
import doc_cards  # noqa: E402
import grade_lut  # noqa: E402
stylefx = R.stylefx
W, H, FPS, SR = R.W, R.H, R.FPS, 48000
D = os.path.join(HERE, "..")


def load_subs():
    S = {}
    for f in sorted(os.listdir(os.path.join(D, "data"))):
        if f.endswith(".json") and (f.startswith("reel") or f.startswith("vlog")):
            for s in json.load(open(os.path.join(D, "data", f), encoding="utf-8"))["segments"]:
                for sb in s.get("subs", []):
                    S.setdefault(s["src"], {})[(round(sb[0], 2), sb[1])] = sb
    return {k: sorted(v.values(), key=lambda z: z[0]) for k, v in S.items()}


def h(*a):
    return hashlib.sha1(json.dumps(a, sort_keys=True).encode()).hexdigest()[:12]


# ---------- VO ----------
def parse_units(script):
    units = []
    for m in re.finditer(r"(\*?)\{([^|}]+)\|([^}]+)\}(\*?)(\S*)|(\S+)", script):
        if m.group(2):
            disp = m.group(1) + m.group(2) + m.group(4) + m.group(5)
            spoken = m.group(3) + m.group(5).replace("*", "")
        else:
            disp = spoken = m.group(6)
        kw = "*" in disp
        disp = disp.replace("*", ""); spoken = spoken.replace("*", "")
        units.append({"disp": disp, "spoken": spoken, "n": len(spoken.split()), "kw": kw})
    return units


def tts(text, voice, model, work, prev="", nxt="", vs=None):
    os.makedirs(os.path.join(work, "vo"), exist_ok=True)
    key = h(text, voice, model, vs, prev, nxt) if vs else h(text, voice, model)
    mp3, js = os.path.join(work, "vo", key + ".mp3"), os.path.join(work, "vo", key + ".json")
    if not os.path.exists(js):
        body = {"text": text, "model_id": model}
        if vs:
            body["voice_settings"] = vs
            if model != "eleven_v3":
                if prev: body["previous_text"] = prev
                if nxt: body["next_text"] = nxt
        elif model == "eleven_v3":
            body["voice_settings"] = {"stability": 0.5}
        else:
            body["voice_settings"] = {"stability": 0.45, "similarity_boost": 0.8, "style": 0.25, "use_speaker_boost": True}
            if prev: body["previous_text"] = prev
            if nxt: body["next_text"] = nxt
        req = urllib.request.Request(
            f"https://api.elevenlabs.io/v1/text-to-speech/{voice}/with-timestamps?output_format=mp3_44100_128",
            data=json.dumps(body).encode(),
            headers={"xi-api-key": os.environ.get("ELEVENLABS_API_KEY", "proxy-injected"), "Content-Type": "application/json"})
        d = json.load(urllib.request.urlopen(req, timeout=180))
        open(mp3, "wb").write(base64.b64decode(d["audio_base64"]))
        json.dump(d["alignment"], open(js, "w"))
        print("  VO baru:", text[:60], flush=True)
    al = json.load(open(js))
    words, cur = [], None
    for c, s, e in zip(al["characters"], al["character_start_times_seconds"], al["character_end_times_seconds"]):
        if c.isspace():
            if cur: words.append(cur); cur = None
        else:
            cur = [s, e] if cur is None else [cur[0], e]
    if cur: words.append(cur)
    return mp3, words


def decode(p, ch=2):
    b = subprocess.run(["ffmpeg", "-v", "error", "-i", p, "-ac", str(ch), "-ar", str(SR), "-f", "f32le", "-"],
                       capture_output=True, check=True).stdout
    return np.frombuffer(b, np.float32).reshape(-1, ch).copy()


def trim_silence(a, thr=0.004):
    """Potong senyap hujung VO (masa ikut susunan perkataan kekal sebab permulaan tak diubah)."""
    lv = np.abs(a).max(axis=1)
    idx = np.where(lv > thr)[0]
    return a[: idx[-1] + int(0.05 * SR)] if len(idx) else a


def chunks(units, words):
    i = 0
    for u in units:
        ws = words[i:i + u["n"]]
        u["s"], u["e"] = (ws[0][0], ws[-1][1]) if ws else (words[-1][1], words[-1][1])
        i += u["n"]
    out, cur = [], []
    for u in units:  # potong sebelum melebihi 18 aksara; selepas tanda baca
        if cur and (len(" ".join(x["disp"] for x in cur + [u])) > 18 or len(cur) >= 4):
            out.append(cur); cur = []
        cur.append(u)
        if re.search(r"[.,?!:;]$", u["disp"]):
            out.append(cur); cur = []
    if cur: out.append(cur)
    for k in range(len(out) - 1, 0, -1):  # sambung serpihan satu perkataan pendek ke chunk sebelum
        if len(out[k]) == 1 and len(out[k][0]["disp"]) <= 10 and not re.search(r"[.,?!:;]$", out[k - 1][-1]["disp"]) \
                and len(" ".join(x["disp"] for x in out[k - 1] + out[k])) <= 27:
            out[k - 1] += out.pop(k)
    res = []
    for c in out:
        t = " ".join(("*" + re.sub(r"[.,;:]+$", "", x["disp"]) + "*") if x["kw"] else re.sub(r"[.,;:]+$", "", x["disp"]) for x in c)
        res.append([c[0]["s"], c[-1]["e"], re.sub(r"\*\s\*", " ", t.upper())])
    for k in range(len(res) - 1):
        res[k][1] = min(max(res[k][1] + 0.25, res[k][1]), res[k + 1][0])
    res[-1][1] += 0.3
    return res


# ---------- segmen ----------
def freeze_vf(sg, d):
    if sg.get("fit"):
        base = (f"split[bg][fg];[bg]scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},boxblur=30:3,eq=brightness=-0.08[bgb];"
                f"[fg]scale={W}:-2[fgs];[bgb][fgs]overlay=(W-w)/2:(H-h)/2")
    else:
        base = f"scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H}"
    z = f"1+0.06*t/{d:.2f}"
    return ",".join([base, f"scale=w='trunc({W}*({z})/2)*2':h='trunc({H}*({z})/2)*2':eval=frame", f"crop={W}:{H}",
                     *(["eq=" + sg["eq"]] if sg.get("eq") else []), "eq=brightness=-0.07:saturation=0.92:contrast=1.03" if GRADE else "eq=brightness=-0.13:saturation=0.7:contrast=1.05",
                     "drawbox=c=white@0.9:t=fill:enable='lt(t,0.08)'", "setsar=1", f"fps={FPS}", "format=yuv420p"])


def seglen(sg):
    return (sg["out"] - sg["in"]) / sg.get("speed", 1.0)


def fx_vf(sg, d):
    """Kesan meme: laju/slow-mo, undur, zoom tetap, gegar (masa ikut output segmen)."""
    f = []
    if sg.get("reverse"): f.append("reverse")
    if sg.get("speed", 1.0) != 1.0: f.append(f"setpts=PTS/{sg['speed']}")
    z = sg.get("zoom", 1.0)
    if sg.get("shake"): z = max(z, 1.08)
    if z != 1.0:
        cy = sg.get("zoom_cy", 0.5)
        f.append(f"scale={int(W * z) // 2 * 2}:{int(H * z) // 2 * 2}")
        sh = "+".join(f"between(t\\,{a:.2f}\\,{b:.2f})" for a, b in sg.get("shake", [])) or "0"
        f.append(f"crop={W}:{H}:x='(iw-ow)/2+({sh})*26*sin(t*71)':y='(ih-oh)*{cy}+({sh})*20*cos(t*53)'")
    if f: f += ["setsar=1", f"fps={FPS}", "format=yuv420p"]
    return f


GRADE = None  # folder LUT (grade_lut.py) bila spesifikasi ada "grade"


def render_seg(sg, src, work):
    d = seglen(sg)
    gm = grade_lut.meta(os.path.join(src, sg["src"])) if GRADE else None
    if sg.get("freeze") is not None:
        vf = freeze_vf(sg, d)
    else:
        vf, _ = R.seg_filter(sg)
    extra = fx_vf(sg, d)
    if extra: vf = vf + "," + ",".join(extra)
    if GRADE:
        vf = (grade_lut.TO709 if sg.get("freeze") is not None else
              grade_lut.vf(GRADE, gm, "" if sg.get("fit") else f"{W}:{H}:force_original_aspect_ratio=increase", sg.get("lumut", 0))) + "," + vf
    p = os.path.join(work, "seg", h(sg["src"], sg["in"], sg["out"], sg.get("freeze"), vf, sg.get("vol", 1), sg.get("mute"), *([sg["lumut"]] if sg.get("lumut") else [])) + ".mp4")
    if os.path.exists(p):
        return p
    os.makedirs(os.path.dirname(p), exist_ok=True)
    inp = os.path.join(src, sg["src"])
    if sg.get("freeze") is not None:
        png = p[:-4] + ".png"
        R.run(["ffmpeg", "-v", "error", "-y", "-ss", str(sg["freeze"]), "-i", inp, *(["-vf", grade_lut.rgb(GRADE, gm, "", sg.get("lumut", 0)) + ",format=rgb24"] if GRADE else []), "-frames:v", "1", png])
        cmd = ["ffmpeg", "-v", "error", "-y", "-loop", "1", "-t", f"{d:.3f}", "-i", png,
               "-f", "lavfi", "-t", f"{d:.3f}", "-i", "anullsrc=r=48000:cl=stereo", "-map", "0:v", "-map", "1:a",
               "-vf", vf, "-c:v", "libx264", "-preset", "fast", "-crf", "18", "-c:a", "aac", "-b:a", "192k", "-t", f"{d:.3f}", p]
    else:
        cmd = ["ffmpeg", "-v", "error", "-y", "-ss", str(sg["in"]), "-to", str(sg["out"]), "-i", inp]
        if not R.has_audio(inp):
            cmd += ["-f", "lavfi", "-t", str(d), "-i", "anullsrc=r=48000:cl=stereo", "-map", "0:v", "-map", "1:a"]
        af = "aresample=48000,aformat=channel_layouts=stereo"
        if sg.get("reverse"): af += ",areverse"
        sp = sg.get("speed", 1.0)
        while sp < 0.5: af += ",atempo=0.5"; sp /= 0.5
        while sp > 2.0: af += ",atempo=2.0"; sp /= 2.0
        if sp != 1.0: af += f",atempo={sp:.4f}"
        af += f",volume={0 if sg.get('mute') else sg.get('vol', 1)},afade=t=in:d=0.08"
        cmd += ["-vf", vf, "-af", af,
                "-c:v", "libx264", "-preset", "fast", "-crf", "18", "-c:a", "aac", "-b:a", "192k", "-t", f"{d:.3f}", p]
    cmd[-1] = p[:-4] + ".tmp.mp4"  # siap penuh baru namakan, supaya render terhenti tak tinggal segmen rosak
    R.run(cmd); os.replace(cmd[-1], p)
    return p


def join_tr(prev, sg, f_prev, f, src, work):
    """Transition masuk ke sg (ex "tr": [jenis xfade, saat]). Klip sebelum terus bergerak (sambungan footage selepas out)
    sepanjang transition, dan panjang segmen tak berubah, jadi masa VO / caption / lagu kekal."""
    kind, D = sg["tr"]; D = min(D, seglen(sg) * 0.6)
    p = os.path.join(work, "seg", h("tr1", f_prev, f, kind, D) + ".mp4")
    if os.path.exists(p): return p
    left = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", os.path.join(src, prev["src"])], capture_output=True, text=True).stdout) - prev["out"] - 0.05 if prev.get("freeze") is None and prev.get("speed", 1.0) == 1.0 else 0
    if left > 0.15:
        tail = {k: v for k, v in prev.items() if k not in ("punch", "flash", "tr")}
        tail.update({"in": prev["out"], "out": round(prev["out"] + min(D + 0.1, left), 2), "nopop": True, "mute": True})
        a = ["-i", render_seg(tail, src, work)]
    else:  # tiada sambungan: tahan bingkai akhir
        a = ["-sseof", "-0.12", "-i", f_prev]
    tmp = p[:-4] + ".tmp.mp4"
    R.run(["ffmpeg", "-v", "error", "-y", *a, "-i", f, "-filter_complex",
           f"[0:v]setpts=PTS-STARTPTS,tpad=stop_mode=clone:stop_duration=2,fps={FPS},trim=0:{D:.3f},settb=AVTB,format=yuv420p[a];"
           f"[1:v]fps={FPS},settb=AVTB,format=yuv420p[b];[a][b]xfade=transition={kind}:duration={D:.3f}:offset=0,setparams=range=tv:color_primaries=bt709:color_trc=bt709:colorspace=bt709[v]",
           "-map", "[v]", "-map", "1:a", "-c:v", "libx264", "-preset", "fast", "-crf", "18", "-c:a", "copy", tmp])
    os.replace(tmp, p)
    return p


def make_meme_sfx(d):
    """SFX meme dijana kod: vine_boom (dentum dalam), trombone (wah-wah gagal), rewind (pita diundur), splash."""
    rng = np.random.default_rng(7)
    def w(name, x):
        p = os.path.join(str(d), name + ".wav")
        if os.path.exists(p): return
        x = np.clip(x / max(1e-6, np.abs(x).max()) * 0.9, -1, 1)
        with wave.open(p, "wb") as f:
            f.setnchannels(1); f.setsampwidth(2); f.setframerate(SR); f.writeframes((x * 32767).astype(np.int16).tobytes())
    t = np.arange(int(1.6 * SR)) / SR  # vine boom: sinus 55 Hz jatuh, sedikit herot
    f = 58 * np.exp(-t * 0.6) + 32
    x = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 2.2) * np.minimum(1, t / 0.004)
    x += 0.35 * np.sin(2 * np.pi * np.cumsum(f * 2) / SR) * np.exp(-t * 4)
    w("vine_boom", np.tanh(x * 2.5))
    notes = [(311, 0.32), (294, 0.32), (277, 0.32), (262, 1.0)]  # trombone "wah wah wah waaah"
    out = []
    for i, (fr, du) in enumerate(notes):
        tt = np.arange(int(du * SR)) / SR
        vib = 1 + (0.02 * np.sin(2 * np.pi * 6 * tt) * (tt > 0.3) if i == 3 else 0)
        ph = 2 * np.pi * np.cumsum(fr * vib * (1 - 0.04 * (tt / du) if i == 3 else 1)) / SR
        saw = sum(np.sin(k * ph) / k for k in range(1, 9))
        wah = 0.55 + 0.45 * np.sin(np.pi * np.minimum(1, tt / (0.25 if i < 3 else 0.6)))
        env = np.minimum(1, tt / 0.03) * np.minimum(1, (du - tt) / 0.06)
        out.append(saw * wah * env)
    w("trombone", np.concatenate(out) * 0.6)
    t = np.arange(int(0.75 * SR)) / SR  # rewind: siulan pita naik + kersik
    f = 300 + 2600 * (t / t[-1]) ** 1.5
    x = 0.5 * np.sign(np.sin(2 * np.pi * np.cumsum(f) / SR)) * 0.3 + rng.standard_normal(len(t)) * 0.25
    w("rewind", x * np.minimum(1, t / 0.02) * np.minimum(1, (t[-1] - t) / 0.05))
    t = np.arange(int(0.9 * SR)) / SR  # splash: hingar ditapis, cepat pudar
    n = rng.standard_normal(len(t))
    k = 40; n = np.convolve(n, np.ones(k) / k, mode="same") * 4 + rng.standard_normal(len(t)) * 0.3
    w("splash", n * np.minimum(1, t / 0.008) * np.exp(-t * 5))


def eleven_music(cfg, bstarts, dur, work):
    """Lagu dijana ElevenLabs Music ikut bahagian; setiap bahagian tamat pada mula beat "to_beat" (null = hujung).
    Lagu dinormalkan ke -14 LUFS supaya "gain" dalam spesifikasi konsisten."""
    secs, t0 = [], 0.0
    for i, sc in enumerate(cfg["sections"]):
        t1 = bstarts[sc["to_beat"]] if sc.get("to_beat") is not None else dur + 2.0
        secs.append({"section_name": sc["name"], "positive_local_styles": sc["styles"],
                     "negative_local_styles": sc.get("avoid", []), "duration_ms": int(max(3.0, t1 - t0) * 1000), "lines": []})
        t0 = t1
    plan = {"positive_global_styles": cfg.get("global", ["cinematic", "instrumental"]),
            "negative_global_styles": cfg.get("avoid", ["vocals", "singing", "lyrics"]), "sections": secs}
    os.makedirs(os.path.join(work, "music"), exist_ok=True)
    mp3 = os.path.join(work, "music", h(plan) + ".mp3")
    if not os.path.exists(mp3):
        req = urllib.request.Request("https://api.elevenlabs.io/v1/music?output_format=mp3_44100_192",
            data=json.dumps({"model_id": "music_v1", "composition_plan": plan}).encode(),
            headers={"xi-api-key": os.environ.get("ELEVENLABS_API_KEY", "proxy-injected"), "Content-Type": "application/json"})
        open(mp3, "wb").write(urllib.request.urlopen(req, timeout=600).read())
        print("  lagu baru:", " > ".join(f'{x["section_name"]} {x["duration_ms"] / 1000:.1f}s' for x in secs), flush=True)
    wav = mp3[:-4] + "_n.wav"
    if not os.path.exists(wav):
        R.run(["ffmpeg", "-v", "error", "-y", "-i", mp3, "-af", "loudnorm=I=-14:TP=-1.5:LRA=11", "-ar", str(SR), "-ac", "2", wav])
    m = decode(wav)
    g = np.ones(len(m), np.float32); t0 = 0.0  # gain ikut bahagian, peralihan 1.5 s
    for sc, x in zip(cfg["sections"], secs):
        t1 = t0 + x["duration_ms"] / 1000
        g[int(t0 * SR):int(t1 * SR)] = sc.get("gain", 1.0); t0 = t1
    k = int(1.5 * SR); g = np.convolve(np.pad(g, (k // 2, k - k // 2 - 1), mode="edge"), np.ones(k) / k, mode="valid").astype(np.float32)
    return m * g[:len(m), None]


def auto_cues(cfg, bstarts, dur):
    """cfg["drops"] = beat yang kena drop. Selepas setiap drop (paling lama 44 s) lagu balik ke bahagian tenang
    yang dikira supaya drop seterusnya jatuh tepat; selepas drop akhir, balik ke bahagian tenang kalau perlu."""
    at = cfg["drop_at"]; full = cfg.get("full", 44.0); out = []
    dr = cfg["drops"]
    for i, b in enumerate(dr):
        out.append([b, at, 1.0]); T = bstarts[b]
        if i + 1 < len(dr):
            Tn = bstarts[dr[i + 1]]
            ks = [j for j in range(b + 1, dr[i + 1]) if bstarts[j] - T <= full and Tn - bstarts[j] <= at - 0.4]
            if not ks: raise SystemExit(f"tiada tempat tukar lagu antara drop beat {b} ({T:.0f}s) dan {dr[i + 1]} ({Tn:.0f}s): tambah drop")
            out.append([ks[0], at - (Tn - bstarts[ks[0]]), 1.0])
        elif dur - T > full:
            j = [j for j in range(b + 1, len(bstarts)) if bstarts[j] - T <= full][-1]
            out.append([j, 8.0, 1.0])
    print("  lagu:", [(round(bstarts[b], 1), round(a, 1)) for b, a, _ in out])
    return out


def cue_music(cfg, bstarts, dur):
    """Lagu sedia ada ikut cue: [[beat, saat dalam lagu, gain], ...]. "drop" = {"beat": b, "at": saat}:
    cue yang masa lagunya null dikira supaya drop lagu jatuh tepat pada mula beat tu."""
    src = decode(os.path.expandvars(cfg["file"])); out = np.zeros((int((dur + 1) * SR), 2), np.float32)
    k = int(0.35 * SR); cues = auto_cues(cfg, bstarts, dur) if cfg["cues"] == "auto" else cfg["cues"]
    for i, (b, at, g) in enumerate(cues):
        t0 = bstarts[b]; t1 = bstarts[cues[i + 1][0]] if i + 1 < len(cues) else dur + 0.6
        if at is None:
            at = cfg["drop"]["at"] - (bstarts[cfg["drop"]["beat"]] - t0)
        pre = 0.35 if i and at >= 0.35 else 0.0  # crossfade pendek
        if at < 0: raise SystemExit(f"cue {i}: lagu tak cukup panjang sebelum drop ({at:.1f} s)")
        a = src[int((at - pre) * SR):int((at + t1 - t0) * SR)].copy() * g
        if len(a) < (t1 - t0) * SR - SR: print(f"  AMARAN: cue {i} lagu habis {(t1 - t0) - len(a) / SR:.1f} s awal")
        r = np.linspace(0, 1, k)[:, None]
        if i: a[:k] *= r
        a[-k:] *= r[::-1]
        i0 = int((t0 - pre) * SR); a = a[:len(out) - i0]; out[i0:i0 + len(a)] += a
    return out


def main(spec_p, src, work, out):
    S = json.load(open(spec_p, encoding="utf-8"))
    global GRADE
    if S.get("grade"):  # nama folder ikut isi skrip + kekuatan, jadi segmen lama tak terpakai bila grade berubah
        GRADE = os.path.join(work, "lut_" + h(open(grade_lut.__file__).read(), S["grade"]))
        if not os.path.exists(os.path.join(GRADE, "hlg.cube")): grade_lut.build(GRADE, float(S["grade"]))
    work = os.path.abspath(work); os.makedirs(work, exist_ok=True)
    clips_js = json.load(open(os.path.join(D, "data", "clips.json"), encoding="utf-8"))
    probe = {c["path"]: c for c in clips_js}
    idx = {c["id"]: c["path"] for c in clips_js}  # id klip (P001, G001) -> laluan fail
    SUBS = {idx[k]: v for k, v in json.load(open(os.path.join(D, "data", "doc", "subs.json"), encoding="utf-8")).items()}
    voice, model = S.get("voice", "A25nd4FfvMM8RUpuDPmV"), S.get("model", "eleven_v3")

    segs, vo_place, caps, cards, pops, flashes, sfx, duck = [], [], [], [], [], [], [], []
    bstarts = []
    hook_lines = [(t, l) for t, l in zip([0.1, 0.5, 0.9], S["hook"])]
    sfx += [("thud", t) for t, _ in hook_lines]
    t = 0.0
    vos = [b.get("vo", "") for b in S["beats"]]
    for bi, b in enumerate(S["beats"]):
        units, words, vo_d, lead = None, None, 0.0, b.get("lead", 0.12)
        if b.get("vo"):
            units = parse_units(b["vo"])
            spoken = " ".join(u["spoken"] for u in units)
            sp = lambda v: " ".join(x["spoken"] for x in parse_units(v)) if v else ""
            mp3, words = tts(spoken, voice, model, work, sp(vos[bi - 1] if bi else ""),
                             sp(vos[bi + 1] if bi + 1 < len(vos) else ""), S.get("voice_settings"))
            a = trim_silence(decode(mp3))
            vo_d = len(a) / SR
            if sum(u["n"] for u in units) != len(words):
                print("  AMARAN: bilangan perkataan VO tak sepadan", bi, sum(u["n"] for u in units), len(words))
        # peruntukan masa klip
        clips = []
        for c in b["clips"]:
            c = list(c) + [None] * (4 - len(c))
            cc = {"img": c[0], "in": float(c[1]), "out": c[2], "ex": c[3] or {}}
            if c[2] == "freeze" and "dur" in cc["ex"]:  # freeze tetap (meme) dalam beat bunyi asal
                cc["freeze"] = cc["in"]; cc["out"] = cc["in"] + cc["ex"]["dur"]
            clips.append(cc)
        L = lambda c: (c["out"] - c["in"]) / c["ex"].get("speed", 1.0)
        fixed = sum(L(c) for c in clips if isinstance(c["out"], (int, float)))
        free = [c for c in clips if not isinstance(c["out"], (int, float))]
        bd = max(fixed, lead + vo_d + b.get("pad", 0.35)) if b.get("vo") else fixed
        if free:
            share = max(0.8, (bd - fixed) / len(free))
            for c in free:
                n = idx[c["img"]]
                if c["out"] == "freeze":
                    c["freeze"] = c["in"]; c["out"] = c["in"] + share
                else:
                    c["out"] = min(c["in"] + share, probe[n]["dur"] - 0.05)
            bd = sum(L(c) for c in clips)
            if b.get("vo"):
                bd = max(bd, lead + vo_d + 0.2)
                last = clips[-1]  # pastikan klip cukup panjang untuk VO
                extra = (lead + vo_d + 0.2) - sum(c["out"] - c["in"] for c in clips)
                if extra > 0:
                    if last.get("freeze") is not None:
                        last["out"] += extra
                    else:
                        last["out"] = min(last["out"] + extra, probe[idx[last["img"]]]["dur"] - 0.05)
                bd = sum(c["out"] - c["in"] for c in clips)
        bstart = t; bstarts.append(t)
        for c in clips:
            n = idx[c["img"]]; p = probe[n]
            sg = {"src": n, "in": round(c["in"], 2), "out": round(c["out"], 2), "vol": b.get("nat_vol", 0.22) if b.get("vo") else c["ex"].get("vol", 1.0)}
            if c.get("freeze") is not None:
                sg["freeze"] = c["freeze"]; sg["in"], sg["out"] = 0.0, round(c["out"] - c["in"], 2)
                if not c["ex"].get("no_shutter"): sfx.append(("shutter", t + 0.02))
            if p["w"] > p["h"] and c["ex"].get("fit", True): sg["fit"] = True  # {"fit": false} = potong penuh
            for k in ("eq", "punch", "flash", "speed", "reverse", "mute", "shake", "zoom", "zoom_cy", "lumut"):
                if k in c["ex"]: sg[k] = c["ex"][k]
            if c["ex"].get("tr") and segs:
                sg["tr"] = c["ex"]["tr"]; sg["nopop"] = True
                if sg["tr"][0] not in ("fade", "fadeblack", "fadewhite"): sfx.append(("whoosh", max(0, t - 0.08)))
            segs.append(sg)
            g = (lambda tt, _t=t, _i=sg["in"]: _t + tt - _i) if sg.get("freeze") is None and not c["ex"].get("rel") else (lambda tt, _t=t: _t + tt)
            if c["ex"].get("music_cut"): duck.append((t + 0.2, t + seglen(sg) - 0.2, 0.05))
            for tt, w in c["ex"].get("kw", []):
                pops.append((g(tt), w)); sfx.append(("pop", g(tt)))
            for tt in c["ex"].get("punch", []):
                sfx.append(("thud", g(tt)))
            for tt, nm in c["ex"].get("sfx", []):
                sfx.append((nm, g(tt)))
            for tt, w, kind in c["ex"].get("flash", []):
                flashes.append({"t": g(tt), "word": w, "kind": kind}); sfx.append(("whoosh", max(0, g(tt) - 0.08)))
            if not b.get("vo") and sg.get("freeze") is None and b.get("subs", True) and not c["ex"].get("rel"):
                for sb in SUBS.get(n, []):
                    if sg["in"] - 0.05 <= sb[0] < sg["out"] - 0.3:
                        t1 = sb[2] if len(sb) > 2 else sg["out"]
                        caps.append((g(max(sb[0], sg["in"])), g(min(t1, sg["out"])) - 0.02, sb[1]))
                        duck.append((g(max(sb[0], sg["in"])), g(min(t1, sg["out"])), S["music"].get("speech_duck", 0.4)))
            t += seglen(sg)
        if b.get("vo"):
            vo_place.append((bstart + lead, a))
            duck.append((bstart + lead, bstart + lead + vo_d, S["music"].get("vo_duck", 0.42)))
            for s0, s1, txt in chunks(units, words):
                caps.append((bstart + lead + s0, bstart + lead + s1, txt))
            def wt(key):  # masa perkataan dalam beat
                if isinstance(key, (int, float)): return bstart + key
                for u in units:
                    if u["disp"].lower().strip(".,?!").startswith(key.lower()): return bstart + lead + u["s"]
                raise SystemExit(f"kata '{key}' tiada dalam VO beat {bi}")
        else:
            def wt(key):
                return bstart + key
        for cd in b.get("cards", []):
            t0 = wt(cd.get("at", 0.0)); t1 = wt(cd["end"]) if cd.get("end") is not None else t
            png = os.path.join(work, "cards", h({k: v for k, v in cd.items() if k not in ("at", "end")}) + ".png"); os.makedirs(os.path.dirname(png), exist_ok=True)
            doc_cards.render(cd, png)
            cards.append({"png": png, "t0": t0, "t1": t1, "y": cd.get("y", 0.40)})
            sfx.append(("whoosh", max(0, t0 - 0.1)))
    dur = t
    print("  mula beat:", [round(x, 1) for x in bstarts])
    print(f"panjang: {dur:.1f} s, {len(segs)} segmen, {len(vo_place)} VO, {len(cards)} kad", flush=True)

    if os.environ.get("KIRA"):  # kira masa sahaja, tiada render: amaran bila klip tak cukup panjang untuk VO
        ends = bstarts[1:] + [dur]
        json.dump({"segs": segs, "mula": bstarts}, open(os.path.join(work, "kira.json"), "w"))
        for at, f in vo_place:
            i = max(k for k, x in enumerate(bstarts) if x <= at); e = at + len(f) / SR
            if e > ends[i] + 0.05: print(f"  AMARAN beat {i}: VO lebih {e - ends[i]:.2f} s dari klip")
        tt = 0
        for sg in segs:
            if seglen(sg) < 1.0: print(f"  AMARAN {tt:.1f}s: {sg['src'][-24:]} cuma {seglen(sg):.2f} s")
            tt += seglen(sg)
        return

    # video asas
    from concurrent.futures import ThreadPoolExecutor
    with ThreadPoolExecutor(2) as ex:
        files = list(ex.map(lambda sg: render_seg(sg, src, work), segs))
        files = list(ex.map(lambda i: join_tr(segs[i - 1], segs[i], files[i - 1], files[i], src, work) if segs[i].get("tr") else files[i], range(len(segs))))
    lst = os.path.join(work, "list.txt"); open(lst, "w").write("".join(f"file '{p}'\n" for p in files))
    body = os.path.join(work, "body.mp4")
    R.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", lst, "-c", "copy", body])

    # audio: campur dalam numpy
    n = int(dur * SR) + SR
    mix = np.zeros((n, 2), np.float32)
    ba = decode(body); mix[:len(ba)] += ba[:n]
    env = np.ones(n, np.float32)
    duck.sort(); md = []  # sambung jurang pendek supaya lagu tak naik turun antara ayat
    for s0, s1, dep in duck:
        if md and s0 - md[-1][1] < 1.6: md[-1] = (md[-1][0], max(md[-1][1], s1), min(md[-1][2], dep))
        else: md.append((s0, s1, dep))
    for s0, s1, dep in md:  # lagu turun bila narator ATAU orang dalam video bercakap
        a0, a1 = int((s0 - 0.25) * SR), int((s1 + 0.35) * SR)
        env[max(0, a0):a1] = np.minimum(env[max(0, a0):a1], dep)
    k = int(0.25 * SR); env = np.convolve(env, np.ones(k) / k, mode="same").astype(np.float32)
    if S["music"].get("cues"):
        m = cue_music(S["music"], bstarts, dur)
    elif S["music"].get("eleven"):
        m = eleven_music(S["music"]["eleven"], bstarts, dur, work)
    else:
        mus = os.path.join(work, "music.wav"); R.make_music(S["music"]["preset"], dur + 1, mus); m = decode(mus)
    m = m[:n]
    if len(m) < n:  # pudar keluar di hujung kalau lagu pendek sikit
        m = np.concatenate([m, np.zeros((n - len(m), 2), np.float32)])
    fo = int(1.5 * SR); m[int(dur * SR) - fo:int(dur * SR)] *= np.linspace(1, 0, fo)[:, None]
    mix += m * S["music"]["gain"] * env[:, None]
    for s0, a in vo_place:
        i0 = int(s0 * SR); a = a[: n - i0]; mix[i0:i0 + len(a)] += a * S.get("vo_gain", 1.0)
    sd = stylefx.make_sfx(os.path.join(work, "sfx")); R.make_extra_sfx(sd); make_meme_sfx(sd)
    for nm, tt in sfx:
        a = decode(os.path.join(str(sd), nm + ".wav")); i0 = int(max(0, tt) * SR); a = a[: n - i0]
        mix[i0:i0 + len(a)] += a * 0.35
    mix = mix[: int(dur * SR)]
    mix /= max(1.0, float(np.abs(mix).max()) / 0.97)
    raw = os.path.join(work, "mix.wav")
    with wave.open(raw, "wb") as f:
        f.setnchannels(2); f.setsampwidth(2); f.setframerate(SR); f.writeframes((mix * 32767).astype(np.int16).tobytes())
    J = subprocess.run(["ffmpeg", "-i", raw, "-af", "loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json", "-f", "null", "-"],
                       capture_output=True, text=True).stderr
    j = json.loads(J[J.rindex("{"):J.rindex("}") + 1])
    norm = os.path.join(work, "mix_norm.wav")
    R.run(["ffmpeg", "-v", "error", "-y", "-i", raw, "-af",
           f"loudnorm=I=-14:TP=-1.5:LRA=11:measured_I={j['input_i']}:measured_TP={j['input_tp']}:measured_LRA={j['input_lra']}:"
           f"measured_thresh={j['input_thresh']}:offset={j['target_offset']}:linear=true", "-ar", str(SR), norm])

    db = lambda x: 20 * np.log10(np.sqrt(np.mean(x ** 2)) + 1e-9)
    mm = m[:n] * S["music"]["gain"] * env[:, None]; fg = np.zeros((n, 2), np.float32); fg[:len(ba)] += ba[:n]
    for s0, a in vo_place: i0 = int(s0 * SR); fg[i0:i0 + len(a[:n - i0])] += a[:n - i0]
    for s0, s1, dep in md:
        q = slice(int(s0 * SR), int(s1 * SR)); print(f"  cakap {s0:6.1f}-{s1:6.1f}: suara {db(fg[q]):.1f} dB, lagu {db(mm[q]):.1f} dB, beza {db(fg[q]) - db(mm[q]):.1f}")
    if os.environ.get("REMIX"):  # tukar audio sahaja: guna video siap yang sama panjang
        if os.environ["REMIX"] != "ukur":
            R.run(["ffmpeg", "-v", "error", "-y", "-i", os.environ["REMIX"], "-i", norm, "-map", "0:v", "-map", "1:a", "-c:v", "copy",
                   "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-movflags", "+faststart", out])
        print("audio siap"); return

    # ASS: hook, kata kunci, caption, lencana part
    st = {"accent": R.YEL, "stack": {"y_frac": 0.06, "scale_in": [1.35, 1.0]}, "kw": {"hold_s": 2.0, "scale_in": [2.2, 1.0]}}
    fx = {"hook_lines": hook_lines, "hook_end": S.get("hook_end", 4.2), "pops": pops, "flashes": flashes}
    ev = stylefx.ass_events(fx, st, W, H, dur)
    caps.sort()
    for i, (t0, t1, s) in enumerate(caps):
        t1 = min(t1, caps[i + 1][0] - 0.01) if i + 1 < len(caps) else t1
        ev.append(f"Dialogue: 2,{stylefx.ats(t0)},{stylefx.ats(t1)},Cap,,0,0,0,,"
                  f"{{\\an5\\pos({W // 2},{int(H * 0.76)})\\fscx110\\fscy110\\t(0,90,\\fscx100\\fscy100)}}{R.cap_text(R.esc(s))}")
    badge = f"PART {S['part']}/{S.get('of', 5)}  ·  {S.get('series', 'BALING & PULAI')}"
    ev.append(f"Dialogue: 1,{stylefx.ats(S.get('hook_end', 4.2))},{stylefx.ats(dur)},Badge,,0,0,0,,{{\\an8\\pos({W // 2},{int(H * 0.035)})\\fad(300,0)}}{badge}")
    ass = os.path.join(work, "fx.ass")
    y = stylefx.ass_color(R.YEL)
    with open(ass, "w", encoding="utf-8") as f:
        f.write(f"[Script Info]\nScriptType: v4.00+\nPlayResX: {W}\nPlayResY: {H}\nWrapStyle: 2\n\n[V4+ Styles]\n"
                "Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding\n"
                + stylefx.ass_styles(st)
                + "Style: Cap,Anton,92,&H00FFFFFF,&H00FFFFFF,&H00000000,&H78000000,0,0,0,0,100,100,1,0,1,6,3,5,60,60,0,1\n"
                + f"Style: Badge,Inter,36,&H00FFFFFF,&H00FFFFFF,&H00000000,&H64000000,1,0,0,0,100,100,2,0,3,10,0,8,40,40,0,1\n"
                "\n[Events]\nFormat: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text\n" + "\n".join(ev) + "\n")

    # gabung: kad infografik (slide + fade) bawah caption
    ins = ["-i", body, "-i", norm]
    fc, last = [], "[0:v]"
    for i, c in enumerate(cards):
        ins += ["-loop", "1", "-t", f"{dur:.3f}", "-i", c["png"]]
        j = i + 2; t0, t1 = c["t0"], c["t1"]
        fc.append(f"[{j}:v]format=rgba,fade=t=in:st={t0:.2f}:d=0.25:alpha=1,fade=t=out:st={max(t0, t1 - 0.25):.2f}:d=0.25:alpha=1[c{i}]")
        fc.append(f"{last}[c{i}]overlay=x=(W-w)/2:y='{int(H * c['y'])}-h/2+50*max(0\\,1-(t-{t0:.2f})/0.3)':enable='between(t,{t0:.2f},{t1:.2f})'[v{i}]")
        last = f"[v{i}]"
    fc.append(f"{last}ass='{ass}'[v]")
    R.run(["ffmpeg", "-v", "error", "-y", *ins, "-filter_complex", ";".join(fc), "-map", "[v]", "-map", "1:a",
           "-c:v", "libx264", "-preset", os.environ.get("PRESET", "medium"), "-crf", "19", "-c:a", "aac", "-b:a", "192k", "-ar", "48000",
           "-t", f"{dur:.3f}", "-movflags", "+faststart", out])
    json.dump({"dur": dur, "caps": caps, "cards": [{k: c[k] for k in ("t0", "t1")} for c in cards]},
              open(os.path.join(work, "timeline.json"), "w"), ensure_ascii=False, indent=1)
    print(f"siap: {out} ({dur:.1f} s)")


if __name__ == "__main__":
    main(*sys.argv[1:5])
