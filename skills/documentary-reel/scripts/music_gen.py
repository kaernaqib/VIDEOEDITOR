"""Jana muzik latar 120 BPM (bebas hak cipta) dengan drop pada masa tertentu.

usage: python music_gen.py <style> <dur_s> <out.wav> [--drop 9.0] [--seed 3]
style: folk | epic | tropical

Ketukan jatuh pada gandaan 0.5 s dari t=0 (sama dengan grid potongan render_reel.py).
Struktur: intro lembut (0..drop-4), build + riser (drop-4..drop), penuh selepas drop,
keluar perlahan 2.5 s terakhir.
"""
import argparse
import sys
import wave
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "skills/cinematic-quote/scripts"))
from cinematic_quote import SR, note, lowpass, bandpass, reverb, piano_note, pluck_note, pad  # noqa: E402

BEAT = 0.5
BAR = 2.0


def place(buf, sig, at, gain=1.0):
    i = int(round(at * SR))
    if i >= len(buf) or i < 0:
        return
    j = min(len(buf), i + len(sig))
    buf[i:j] += sig[: j - i] * gain


def env_t(n, tau):
    return np.exp(-np.arange(n) / (tau * SR))


def kick(punch=1.0):
    n = int(0.45 * SR)
    t = np.arange(n) / SR
    f = 48 + 110 * np.exp(-t * 28)
    ph = 2 * np.pi * np.cumsum(f) / SR
    return np.tanh(np.sin(ph) * env_t(n, 0.16) * 1.6 * punch)


def clap(rng):
    n = int(0.25 * SR)
    x = bandpass(rng.standard_normal(n), 900, 5000)
    e = np.zeros(n)
    for d in (0, 0.011, 0.022):
        k = int(d * SR)
        e[k:] += env_t(n - k, 0.012 if d < 0.02 else 0.07)
    return x * e / (np.abs(x * e).max() + 1e-9)


def shaker(rng, tau=0.025):
    n = int(0.09 * SR)
    x = bandpass(rng.standard_normal(n), 5000, 12000)
    return x * np.clip(np.arange(n) / (0.008 * SR), 0, 1) * env_t(n, tau)


def tom(f0=90, tau=0.35):
    n = int(1.0 * SR)
    t = np.arange(n) / SR
    f = f0 * (1 + 0.6 * np.exp(-t * 18))
    ph = 2 * np.pi * np.cumsum(f) / SR
    return np.tanh(1.8 * np.sin(ph) * env_t(n, tau))


def riser(rng, dur):
    n = int(dur * SR)
    t = np.arange(n) / n
    x = rng.standard_normal(n)
    out = np.zeros(n)
    # sapuan penapis naik: purata beberapa jalur
    for k, (lo, hi) in enumerate([(300, 1200), (1000, 3500), (3000, 9000)]):
        out += bandpass(x, lo, hi) * np.clip((t - k / 3) * 3, 0, 1)
    return out / (np.abs(out).max() + 1e-9) * t ** 2


def marimba(f, dur, vel=1.0):
    t = np.arange(int(dur * SR)) / SR
    v = np.sin(2 * np.pi * f * t) * np.exp(-t * 7) + 0.35 * np.sin(2 * np.pi * 4 * f * t) * np.exp(-t * 22)
    return v * np.clip(t / 0.002, 0, 1) * vel


def strings(chords, dur, amp, bright=1200):
    """Pad saw lembut (ensemble) satu kord satu bar."""
    t = np.arange(int(dur * SR)) / SR
    out = np.zeros_like(t)
    for i in range(int(np.ceil(dur / BAR)) + 1):
        m = (t >= i * BAR) & (t < (i + 1) * BAR + 0.3)
        if not m.any():
            continue
        tt = t[m] - i * BAR
        e = np.clip(tt / 0.25, 0, 1) * np.clip((BAR + 0.3 - tt) / 0.3, 0, 1)
        v = np.zeros_like(tt)
        for nn in chords[i % len(chords)]:
            for det in (-0.25, 0.0, 0.3):
                fr = note(nn) + det
                v += 2 * ((tt * fr) % 1.0) - 1
        out[m] += v * e
    out = lowpass(out, bright)
    return out / (np.abs(out).max() + 1e-9) * amp


def build(style, dur, drop, seed):
    rng = np.random.default_rng(seed)
    n = int((dur + 1) * SR)
    mus = np.zeros(n)   # melodi / harmoni
    drm = np.zeros(n)   # dram
    nbars = int(dur / BAR) + 2
    b_start = max(0.0, drop - 4.0)   # mula build

    def lvl(t):  # 0 = intro, 1 = penuh
        return 0.0 if t < b_start else (min(1.0, (t - b_start) / (drop - b_start + 1e-9)) * 0.6 if t < drop else 1.0)

    if style == "folk":
        # G - D - Em - C, gitar akustik dipetik (strum) 8th, tepuk 2 & 4
        prog = [["G2", "B2", "D3", "G3", "B3", "G4"], ["D3", "A3", "D4", "F#4"],
                ["E2", "B2", "E3", "G3", "B3", "E4"], ["C3", "E3", "G3", "C4", "E4"]]
        strum = [1.0, 0.0, 0.55, 0.7, 0.0, 0.6, 0.75, 0.5]  # D - u D - u D u
        for b in range(nbars):
            ch = prog[b % 4]
            t0 = b * BAR
            full = t0 >= drop
            for i, s in enumerate(strum):
                at = t0 + i * BEAT / 2
                if s == 0 or (not full and at < b_start and i % 2):
                    continue
                down = i % 2 == 0
                notes = ch if down else ch[::-1][:4]
                for k, nn in enumerate(notes):
                    place(mus, pluck_note(note(nn), 0.9, (0.32 if full else 0.24) * s), at + k * 0.008)
            if full and rng.random() < 0.6:  # melodi petikan tinggi
                for s in (0.75, 1.25):
                    place(mus, pluck_note(note(rng.choice(["B4", "D5", "G5", "A5", "E5"])), 0.8, 0.22), t0 + s)
        mus += strings([["G2", "D3"], ["D2", "A2"], ["E2", "B2"], ["C2", "G2"]], len(mus) / SR, 0.10, 500)
        for k in range(int(dur / BEAT) + 2):
            t = k * BEAT
            if t >= drop:
                if k % 2 == 0:
                    place(drm, kick(0.8), t, 0.75)
                else:
                    place(drm, clap(rng), t, 0.45)
            for h in range(2):
                th = t + h * BEAT / 2
                if lvl(th) > 0:
                    place(drm, shaker(rng), th, 0.10 * lvl(th) * (1.3 if h else 0.8))
    elif style == "epic":
        # Dm - Bb - F - C (i VI III VII), ostinato piano 8th, tom sinematik
        prog = [["D3", "F3", "A3"], ["A#2", "D3", "F3"], ["F2", "A2", "C3"], ["C3", "E3", "G3"]]
        bass = ["D2", "A#1", "F1", "C2"]
        for b in range(nbars):
            ch = prog[b % 4]
            t0 = b * BAR
            full = t0 >= drop
            up = [c[:-1] + str(int(c[-1]) + 1) for c in ch]
            patt = [up[0], up[1], up[2], up[1]] * 2
            for i, nn in enumerate(patt):
                place(mus, piano_note(note(nn), 0.6, 0.22 if full else 0.18, 0.9), t0 + i * BEAT / 2)
                if full:  # oktaf atas
                    place(mus, piano_note(note(nn) * 2, 0.5, 0.10, 0.9), t0 + i * BEAT / 2)
            if t0 >= b_start:
                place(mus, piano_note(note(bass[b % 4]), BAR + 0.5, 0.45, 0.4), t0)
        sp = strings([["D3", "A3", "F4"], ["A#2", "F3", "D4"], ["F2", "C3", "A3"], ["C3", "G3", "E4"]],
                     len(mus) / SR, 0.22, 1800)
        tt = np.arange(len(mus)) / SR
        mus += sp * np.where(tt < b_start, 0.35, np.where(tt < drop, 0.35 + 0.65 * (tt - b_start) / 4, 1.0))
        for k in range(int(dur / BEAT) + 2):
            t = k * BEAT
            pos = k % 8
            if b_start <= t < drop:  # build: tom makin rapat
                place(drm, tom(85), t, 0.35 + 0.4 * lvl(t))
                if t >= drop - 1.0:
                    place(drm, tom(110, 0.2), t + BEAT / 2, 0.5)
            elif t >= drop:
                if pos in (0, 3, 6):
                    place(drm, kick(1.1), t, 0.9)
                if pos in (2, 6):
                    place(drm, clap(rng), t, 0.40)
                if pos in (0, 5):
                    place(drm, tom(80, 0.45), t, 0.45)
                place(drm, shaker(rng, 0.02), t + BEAT / 2, 0.07)
    elif style == "tropical":
        # F - C - Dm - Bb, marimba + kord pluck offbeat, kick four-on-the-floor lembut
        prog = [["F3", "A3", "C4"], ["C3", "E3", "G3"], ["D3", "F3", "A3"], ["A#2", "D3", "F3"]]
        riff = ["C5", "A4", "F4", "A4", "C5", "D5", "C5", "A4"]
        bass = ["F1", "C2", "D2", "A#1"]
        for b in range(nbars):
            ch = prog[b % 4]
            t0 = b * BAR
            full = t0 >= drop
            for i in range(4):  # kord offbeat
                if t0 >= b_start or i % 2:
                    for nn in ch:
                        place(mus, pluck_note(note(nn) * 2, 0.25, 0.20 if full else 0.13), t0 + i * BEAT + BEAT / 2)
            if full or t0 >= b_start:
                rf = riff if b % 2 == 0 else riff[::-1]
                for i, nn in enumerate(rf):
                    if i in (1, 5) and not full:
                        continue
                    place(mus, marimba(note(nn), 0.5, 0.42), t0 + i * BEAT / 2)
            if full:
                for i in (0, 1.5, 2.5):
                    place(mus, piano_note(note(bass[b % 4]), 0.6, 0.6, 0.3), t0 + i * BEAT)
        for k in range(int(dur / BEAT) + 2):
            t = k * BEAT
            if t >= drop:
                place(drm, kick(0.7), t, 0.7)
                place(drm, shaker(rng, 0.03), t + BEAT / 2, 0.16)
                if k % 2:
                    place(drm, clap(rng), t, 0.25)
            elif t >= b_start:
                place(drm, shaker(rng), t + BEAT / 2, 0.12 * lvl(t))
        # intro: tapis rendah, buka masa build
        tt = np.arange(len(mus)) / SR
        lo = lowpass(mus, 900)
        w = np.clip((tt - b_start) / max(drop - b_start, 0.1), 0, 1)
        mus = lo * (1 - w) + mus * w
    else:
        sys.exit(f"style tak dikenali: {style}")

    if drop > 4:
        place(drm, riser(rng, 4.0), drop - 4.0, 0.18)
        place(drm, kick(1.3), drop, 0.6)  # hentak masa drop
    mus = mus / (np.abs(mus).max() + 1e-9)
    st = reverb(mus)
    d = drm / (np.abs(drm).max() + 1e-9)
    st = st / (np.abs(st).max() + 1e-9) * 0.75 + d[:, None] * 0.55
    t = np.arange(len(st)) / SR
    st *= (np.clip(t / 0.4, 0, 1) * np.clip((dur - t) / 2.5, 0, 1))[:, None]
    st = st[: int(dur * SR)]
    return st / (np.abs(st).max() + 1e-9) * 0.8


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("style")
    ap.add_argument("dur", type=float)
    ap.add_argument("out")
    ap.add_argument("--drop", type=float, default=9.0)
    ap.add_argument("--seed", type=int, default=3)
    a = ap.parse_args()
    st = build(a.style, a.dur, a.drop, a.seed)
    with wave.open(a.out, "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes((np.clip(st, -1, 1) * 32767).astype(np.int16).tobytes())


if __name__ == "__main__":
    main()
