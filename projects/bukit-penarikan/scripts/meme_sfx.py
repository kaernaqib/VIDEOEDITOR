"""Bunyi meme dijana kod (tiada isu hak cipta): boing, scratch, trombone (sad), ding, slide (whistle turun)."""
import wave
from pathlib import Path
import numpy as np
SR = 48000


def _w(p, x):
    x = np.clip(x / (np.abs(x).max() + 1e-9) * 0.9, -1, 1)
    with wave.open(str(p), "wb") as f:
        f.setnchannels(1); f.setsampwidth(2); f.setframerate(SR)
        f.writeframes((x * 32767).astype(np.int16).tobytes())


def _tone(freq, dur, kind="sin"):
    t = np.arange(int(dur * SR)) / SR
    ph = 2 * np.pi * np.cumsum(np.broadcast_to(freq, t.shape)) / SR
    if kind == "saw":
        return 2 * ((ph / (2 * np.pi)) % 1) - 1, t
    return np.sin(ph), t


def make(d):
    d = Path(d); d.mkdir(parents=True, exist_ok=True)
    rng = np.random.default_rng(3)
    t = np.arange(int(0.6 * SR)) / SR  # boing: spring, pitch bergoyang dan reput
    f = 180 + 260 * np.exp(-t * 4) * (1 + 0.5 * np.sin(2 * np.pi * 14 * t))
    x, _ = _tone(f, 0.6); _w(d / "boing.wav", x * np.exp(-t * 5))
    t = np.arange(int(0.35 * SR)) / SR  # scratch: piring hitam
    n = rng.standard_normal(len(t)); f = 600 + 1800 * np.abs(np.sin(2 * np.pi * 5.5 * t))
    x, _ = _tone(f, 0.35, "saw"); _w(d / "scratch.wav", (0.6 * n + 0.5 * x) * np.abs(np.sin(np.pi * t / t[-1])) ** 0.5)
    parts = []  # sad trombone: wah wah wah waaah
    for k, (fr, du) in enumerate([(293.7, 0.32), (277.2, 0.32), (261.6, 0.32), (246.9, 1.1)]):
        tt = np.arange(int(du * SR)) / SR
        vib = 1 + (0.012 * np.sin(2 * np.pi * 6 * tt) if k == 3 else 0)
        x, _ = _tone(fr * vib * (1 - 0.03 * (k == 3) * tt), du, "saw")
        env = np.minimum(1, tt / 0.03) * np.minimum(1, (du - tt) / 0.06)
        parts.append(x * env)
    x = np.concatenate(parts)
    y, a = np.zeros_like(x), 0.0  # low-pass ringkas supaya macam trombone
    for i in range(len(x)):
        a += 0.08 * (x[i] - a); y[i] = a
    _w(d / "trombone.wav", y)
    t = np.arange(int(1.2 * SR)) / SR  # ding: loceng
    x = sum(np.sin(2 * np.pi * fr * t) * g for fr, g in [(1318, 1), (2637, .4), (3950, .2)])
    _w(d / "ding.wav", x * np.exp(-t * 4))
    t = np.arange(int(0.7 * SR)) / SR  # slide whistle turun
    x, _ = _tone(1500 * np.exp(-t * 2.4), 0.7); _w(d / "slide.wav", x * np.minimum(1, t / 0.02) * np.minimum(1, (0.7 - t) / 0.1))
    return d
