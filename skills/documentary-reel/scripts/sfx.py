"""Synthesised SFX (no licence issues) for Gunung Irau reels.
Each function returns a mono float32 array at SR. Names: whoosh, shutter, boom, scratch, ding, pop, click.
"""
import numpy as np

SR = 48000
_rng = np.random.default_rng(11)


def _env(n, a, k):
    t = np.arange(n) / SR
    return np.minimum(1, t / max(a, 1e-4)) * np.exp(-t * k)


def _lp(x, cut):
    out, y = np.zeros_like(x), 0.0
    for i in range(len(x)):
        y += cut[i] * (x[i] - y); out[i] = y
    return out


def whoosh():
    n = int(0.5 * SR); t = np.arange(n) / SR
    x = _lp(_rng.standard_normal(n), np.linspace(0.02, 0.4, n) ** 1.6)
    return (1.8 * x * np.sin(np.pi * t / t[-1]) ** 2).astype(np.float32)


def click():
    n = int(0.03 * SR)
    return (_rng.standard_normal(n) * _env(n, 0.0003, 260) * 0.7).astype(np.float32)


def shutter():
    a = click(); b = click() * 0.8
    n = int(0.16 * SR); x = np.zeros(n, np.float32)
    x[:len(a)] += a; x[int(0.07 * SR):int(0.07 * SR) + len(b)] += b
    hiss = _rng.standard_normal(n) * _env(n, 0.001, 40) * 0.08
    return (x + hiss).astype(np.float32)


def boom():
    n = int(1.2 * SR); t = np.arange(n) / SR
    f = 120 * np.exp(-t * 7) + 38
    body = np.sin(2 * np.pi * np.cumsum(f) / SR) * _env(n, 0.004, 2.6)
    body = np.tanh(body * 2.2) * 0.8
    hit = _rng.standard_normal(n) * _env(n, 0.0005, 90) * 0.25
    return (body + hit).astype(np.float32)


def scratch():
    n = int(0.45 * SR); t = np.arange(n) / SR
    x = _rng.standard_normal(n)
    sweep = 0.08 + 0.3 * np.abs(np.sin(2 * np.pi * 3.2 * t))
    y = _lp(x, sweep) - _lp(x, sweep * 0.25)
    return (2.2 * y * _env(n, 0.005, 3)).astype(np.float32)


def ding():
    n = int(0.9 * SR); t = np.arange(n) / SR
    x = sum(a * np.sin(2 * np.pi * f * t) for f, a in ((1568, .5), (3136, .2), (2349, .15)))
    return (x * _env(n, 0.002, 5) * 0.6).astype(np.float32)


def pop():
    n = int(0.12 * SR); t = np.arange(n) / SR
    f = 1100 * np.exp(-t * 18) + 350
    return (0.8 * np.sin(2 * np.pi * np.cumsum(f) / SR) * _env(n, 0.002, 38)).astype(np.float32)


BANK = {k: v for k, v in globals().items() if k in ("whoosh", "click", "shutter", "boom", "scratch", "ding", "pop")}


def track(events, total, path):
    """events: [(name, t_seconds, gain)] -> stereo 48 kHz wav at path"""
    import wave
    out = np.zeros(int(total * SR) + SR, np.float32)
    cache = {}
    for name, t, g in events:
        s = cache.setdefault(name, BANK[name]())
        i = max(0, int(t * SR)); j = min(len(out), i + len(s))
        out[i:j] += s[:j - i] * g
    out = np.clip(out[:int(total * SR)], -1, 1)
    st = np.repeat((out * 32767).astype(np.int16)[:, None], 2, axis=1)
    with wave.open(path, "wb") as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(st.tobytes())
