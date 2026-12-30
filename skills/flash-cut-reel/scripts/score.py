#!/usr/bin/env python3
"""Muzik + sound design dijana kod untuk flash-cut reel (86 BPM, langkah = 1/16).

score.make(ev, steps, bpm) -> stereo float array 48k
ev: {"title": step, "impact": [step], "pop": [step], "cut": [step], "drop": [step, step], "roll": [a, b], "sil": step, "end": step}
"""
import numpy as np
from scipy.signal import butter, sosfilt, fftconvolve

SR = 48000
rng = np.random.default_rng(7)


def flt(x, f, kind="low", o=2):
    return sosfilt(butter(o, np.clip(np.array(f) / (SR / 2), 1e-4, .99), kind, output="sos"), x)


def env(n, a, d):
    t = np.arange(n) / SR
    return np.clip(t / max(a, 1e-4), 0, 1) * np.exp(-t / d)


def T(d): return np.arange(int(d * SR)) / SR


def kick():
    t = T(.38); f = 48 + 130 * np.exp(-t / .028)
    return np.tanh(2.2 * np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t / .13)) * .9 + flt(rng.normal(size=len(t)), 3000, "high") * np.exp(-t / .004) * .25


def snare():
    t = T(.32); n = rng.normal(size=len(t))
    return flt(n, [900, 9000], "band") * np.exp(-t / .075) * .75 + np.sin(2 * np.pi * 190 * t) * np.exp(-t / .05) * .6


def hat(d=.03):
    t = T(.2); return flt(rng.normal(size=len(t)), 7500, "high", 4) * np.exp(-t / d) * .5


def bass(f, d):
    t = T(d); g = f * (1 + .5 * np.exp(-t / .02))
    s = np.sin(2 * np.pi * np.cumsum(g) / SR); return np.tanh(1.8 * s) * np.clip((d - t) / .05, 0, 1) * np.exp(-t / .7)


def pluck(f, d=.9, bright=1.0):
    t = T(d)
    s = np.sin(2 * np.pi * f * t + 2.2 * bright * np.exp(-t / .09) * np.sin(2 * np.pi * f * 2 * t)) + .35 * np.sin(2 * np.pi * 2 * f * t) * np.exp(-t / .15)
    return s * np.clip(t / .002, 0, 1) * np.exp(-t / .26)


def shutter():
    t = T(.12); n = rng.normal(size=len(t))
    return flt(n, [1800, 8000], "band") * (np.exp(-t / .006) + .8 * np.exp(-np.abs(t - .045) / .006))


def pad(fs, d):
    t = T(d); s = np.zeros(len(t))
    for f in fs:
        for c in (-7, 0, 6):
            s += ((f * 2 ** (c / 1200) * t + rng.random()) % 1) * 2 - 1
    return flt(s / len(fs) / 3, 900) * np.clip(t / .25, 0, 1) * np.clip((d - t) / .3, 0, 1)


def whoosh(d, up=True):
    t = T(d); n = rng.normal(size=len(t)); a = (t / d) ** 2.2 if up else np.exp(-t / (d / 4))
    lo, hi = flt(n, [250, 1400], "band"), flt(n, [1500, 7000], "band"); k = t / d if up else 1 - t / d
    return (lo * (1 - k) + hi * k) * a


def boom():
    t = T(2.2); f = 34 + 60 * np.exp(-t / .07)
    return np.tanh(2.5 * np.sin(2 * np.pi * np.cumsum(f) / SR)) * np.exp(-t / .55) + flt(rng.normal(size=len(t)), 1200) * np.exp(-t / .12) * .7


def make(ev, steps, bpm=86.0):
    s = 60 / bpm / 4; N = int((steps * s + 1.2) * SR)
    dry, wet = np.zeros((N, 2)), np.zeros((N, 2))

    def put(x, st, g=1.0, pan=0.0, rv=0.0, off=0.0):
        i = int((st * s + off) * SR); j = max(0, -i); i = max(i, 0); x = x[j:][: N - i]
        p = np.stack([x * np.sqrt((1 - pan) / 2), x * np.sqrt((1 + pan) / 2)], 1) * g * 1.414
        dry[i:i + len(x)] += p; wet[i:i + len(x)] += p * rv

    D = [146.83, 174.61, 220.0, 261.63, 329.63]; Bb = [116.54, 174.61, 220.0, 293.66, 349.23]
    for b in range(0, steps, 16):
        L = min(16, steps - b); put(pad(D if (b // 16) % 2 == 0 else Bb, L * s + .3), b, .20, 0, .5)
    L = lambda v: v if isinstance(v[0], (list, tuple)) else [v]  # satu julat atau senarai julat
    drops, busy = L(ev["drop"]), set()
    for a, z in drops: busy |= set(range(a, z))
    for a, i in [(a, i) for a, z in drops for i in range(a, z)]:
        k = (i - a) % 16
        if k in (0, 7, 10): put(kick(), i, .85)
        if k in (4, 12): put(snare(), i, .60, 0, .12)
        put(hat(.05 if k % 4 == 2 else .022), i, .22 if k % 2 == 0 else .13, .25)
        if k in (0, 7, 10): put(bass(36.71 * 2 if (i - a) // 16 % 2 == 0 else 58.27, 3 * s), i, .42)
    for i in [i for i in range(0, drops[-1][0], 2) if i not in busy]:
        put(hat(.018), i, .10, -.3)
    sc = [293.66, 349.23, 440, 523.25, 587.33, 698.46, 880, 1046.5]
    for n, st in enumerate(ev["pop"]):
        put(pluck(sc[ev.get("note", list(range(99)))[n] % 8]), st, .34, (-.35, .35)[n % 2], .45); put(shutter(), st, .30, 0, .1)
    for st in ev["cut"]: put(shutter(), st, .42, 0, .1); put(kick(), st, .32)
    for r0, r1, n, i in [(*r, i) for r in L(ev["roll"]) for i in range(r[2])]:
        st = r0 + (r1 - r0) * i / n; put(snare(), st, .16 + .34 * i / n); put(shutter(), st, .30, (-.4, .4)[i % 2]); put(kick(), st, .35)
    for r0, r1, n in L(ev["roll"]): put(whoosh((r1 - r0) * s), r0, .30, 0, .2)
    for st in ev["impact"]:
        put(boom(), st, .75, 0, .35); put(whoosh(.55), st, .32, 0, .1, off=-.55)
    for st in ev["sil"] if isinstance(ev["sil"], list) else [ev["sil"]]:
        put(whoosh(.45), st, .22, 0, .2, off=-.40); put(pluck(146.83, 1.2, .5), st, .5, 0, .6)
    t = T(1.8); ir = np.stack([rng.normal(size=len(t)), rng.normal(size=len(t))], 1) * np.exp(-t / .38)[:, None]
    ir = np.stack([flt(ir[:, c], [250, 6000], "band") for c in (0, 1)], 1); ir /= np.sqrt((ir ** 2).sum(0))
    out = dry + .9 * np.stack([fftconvolve(wet[:, c], ir[:, c])[:N] for c in (0, 1)], 1)
    out = np.tanh(out * .9)
    return out[: int(steps * s * SR)]
