#!/usr/bin/env python3
"""usage: tun_music.py out.wav  -- an own, tense and quiet 70 s bed for the night-tunnel Short (no one else's recording, so no credit line):
a sub drone on A1, slow minor pads (Am9, Fmaj7, Dm9, Esus4 -> E) that swell and fade, a faint air texture, and a few cold single notes far apart."""
import sys, wave
import numpy as np
SR = 48000; DUR = 70.0; rng = np.random.default_rng(14)
t = np.arange(int(DUR * SR)) / SR; N = len(t)
def hz(n): return 440.0 * 2 ** ((n - 69) / 12)
def env(k, a, r, d): return np.clip(k / a, 0, 1) * np.clip((d - k) / r, 0, 1)
def lowpass(x, f): X = np.fft.rfft(x); fr = np.fft.rfftfreq(len(x), 1 / SR); return np.fft.irfft(X / (1 + (fr / f) ** 4), len(x))
L = np.zeros(N); R = np.zeros(N)
# sub drone: A1 with a faint fifth, breathing slowly
d = np.sin(2 * np.pi * 55 * t) + 0.35 * np.sin(2 * np.pi * 110 * t + 0.5) + 0.12 * np.sin(2 * np.pi * 82.4 * t)
d *= 0.30 * (0.75 + 0.25 * np.sin(2 * np.pi * 0.06 * t)); L += d; R += d
# pads: 8 s chords, each swelling in over 3 s and fading over 3.5 s, three detuned voices per note, panned a little apart
chords = [(45, 52, 57, 60, 64), (41, 48, 57, 60, 64), (38, 50, 57, 60, 65), (40, 52, 59, 62, 67), (45, 52, 57, 60, 64), (41, 48, 55, 60, 64), (38, 50, 57, 65, 69), (40, 52, 56, 59, 64)]
for i, ch in enumerate(chords):
    t0 = i * 8.0; n = int(11.5 * SR); k = np.arange(n) / SR; e = env(k, 3.0, 3.5, 11.5) ** 1.5
    for j, m in enumerate(ch):
        pan = (j - 2) * 0.12
        for dt in (-0.9, 0.0, 1.1):                               # detune in cents/10 for a slow beating
            f = hz(m) * 2 ** (dt * 6 / 1200); w = np.sin(2 * np.pi * f * k) + 0.5 * np.sin(2 * np.pi * 2 * f * k + 1) + 0.25 * np.sin(2 * np.pi * 3 * f * k + 2) * (m < 60)
            v = w * e * 0.045 * (1 - 0.06 * j); a = int(t0 * SR); b = min(N, a + n)
            if a >= N: continue
            L[a:b] += v[:b - a] * (1 - pan); R[a:b] += v[:b - a] * (1 + pan)
# air: very slow filtered noise swell
air = lowpass(rng.standard_normal(N), 900) * 0.05 * (0.5 + 0.5 * np.sin(2 * np.pi * t / 17.0)); L += air; R += air[::-1] * 0.9
# a few cold single notes, far apart, long tail with two echoes
for tt, m in ((6.5, 76), (19.0, 72), (31.5, 79), (44.0, 76), (55.5, 72), (63.0, 69)):
    n = int(5.0 * SR); k = np.arange(n) / SR; v = (np.sin(2 * np.pi * hz(m) * k) + 0.2 * np.sin(2 * np.pi * 2.76 * hz(m) * k)) * np.exp(-k * 1.1) * np.clip(k / 0.01, 0, 1) * 0.07
    for rep, g in ((0, 1.0), (1, 0.4), (2, 0.16)):
        a = int((tt + rep * 0.45) * SR); b = min(N, a + n)
        if a < N: L[a:b] += v[:b - a] * g * (1 if rep % 2 == 0 else 0.5); R[a:b] += v[:b - a] * g * (0.5 if rep % 2 == 0 else 1)
x = np.stack([L, R], 1); x *= np.clip(t / 3.0, 0, 1)[:, None] * np.clip((DUR - t) / 3.0, 0, 1)[:, None]
x = x / np.abs(x).max() * 0.7
with wave.open(sys.argv[1], "wb") as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((x * 32767).astype("<i2").tobytes())
print("ok", sys.argv[1])
