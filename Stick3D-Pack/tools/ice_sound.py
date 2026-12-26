#!/usr/bin/env python3
"""usage: ice_sound.py <outdir>  -- sound of the frozen-lake truck Short (run from Stick3D-Pack)
 music.wav  : an original score written here (no credit line needed), timed to the story, played with FluidR3 (MIT) and set to -20 LUFS
 voice_sfx.wav : the voiceover + sparse synthesised effects (engine pitched by the speedometer, ice cracks, the burst) via mix_sfx.py
Needs: apt-get install fluidsynth fluid-soundfont-gm"""
import sys, os, json, struct, subprocess, wave
import numpy as np
SR = 48000; out = os.path.abspath(sys.argv[1]); os.makedirs(out, exist_ok=True)
here = os.path.dirname(os.path.abspath(__file__)); root = os.path.dirname(here); rng = np.random.default_rng(7)
TL = json.load(open(f"{root}/engine/src/videos/ice_timeline.json")); END = len(TL) / 30

def save(path, x, peak=0.708):   # -3 dBFS
    x = x / max(1e-9, np.abs(x).max()) * peak
    with wave.open(path, "wb") as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((x * 32767).astype("<i2").tobytes())

def lowpass(x, hz):  # brick-ish filter in the frequency domain
    X = np.fft.rfft(x); f = np.fft.rfftfreq(len(x), 1 / SR); return np.fft.irfft(X / (1 + (f / hz) ** 4), len(x))

# ---------- effects ----------
def engine():
    t = np.arange(int(END * SR)) / SR; tt = np.arange(len(TL)) / 30
    mph = np.interp(t, tt, [r["mph"] for r in TL]); ph = 2 * np.pi * np.cumsum(27 + 1.1 * mph) / SR
    x = sum(np.sin(h * ph + h) / h for h in range(1, 7)) * (1 + 0.45 * np.sin(ph / 2)) + 3.0 * lowpass(rng.standard_normal(len(t)), 160)
    cut = np.interp(t, [0, 9.0, 9.2, 25.2, 25.4, END], [1, 1, 0.45, 0.45, 1, 1])   # muffled while we are under the ice
    return lowpass(x, 420) * cut * np.interp(t, [0, 0.4, END - 0.4, END], [0, 1, 1, 0])

def crack(dur=0.9, n=26):
    x = np.zeros(int(dur * SR))
    for at in np.sort(rng.random(n) ** 1.7) * (dur - 0.08):
        i = int(at * SR); m = int(rng.uniform(0.008, 0.05) * SR); k = np.arange(m) / SR
        x[i:i + m] += (rng.standard_normal(m) + 0.8 * np.sin(2 * np.pi * rng.uniform(900, 3200) * k)) * np.exp(-k * rng.uniform(90, 260)) * rng.uniform(0.3, 1.0)
    return x - lowpass(x, 500)

def boom(dur=1.8):
    k = np.arange(int(dur * SR)) / SR; f = 32 + 70 * np.exp(-k * 5)
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-k * 2.2) + 2.2 * lowpass(rng.standard_normal(len(k)), 240) * np.exp(-k * 3.5)

sfx = f"{root}/sfx"
save(f"{sfx}/ice_engine.wav", engine()); save(f"{sfx}/ice_crack.wav", crack()); save(f"{sfx}/ice_boom.wav", boom())
EV = [(0.0, "ice_engine", -8), (2.82, "whoosh", -2), (5.6, "whoosh", -2), (6.5, "riser", -5), (8.55, "impact", -5), (9.0, "whoosh", 0),
      (16.62, "whoosh", -1), (19.4, "ice_crack", -5), (21.9, "ice_crack", -2), (22.5, "riser", -2), (23.72, "ice_boom", 7), (23.75, "ice_crack", 5),
      (23.9, "glass", -2), (25.25, "whoosh", -3), (26.45, "tick", 0), (26.9, "tick", -2), (27.66, "whoosh", -3), (34.3, "whoosh", -1)]
ev = f"{out}/events.json"; json.dump([{"t": t, "sfx": s, "db": d} for t, s, d in EV], open(ev, "w"))
subprocess.run([sys.executable, f"{here}/mix_sfx.py", f"{root}/engine/public/voice.wav", ev, f"{out}/voice_sfx.wav", sfx], check=True)

# ---------- the score (D minor tension -> calm F major -> back to the opening figure, so the loop is seamless) ----------
BPM = 96; TPB = 480
def tick(sec): return int(round(sec * BPM / 60 * TPB))
notes = []   # (time s, dur s, channel, pitch, velocity)
def n(t, d, ch, p, v): notes.append((t, d, ch, p, v))
def chord(t, d, ch, ps, v):
    for p in ps: n(t, d, ch, p, v)
BEAT = 60 / BPM
# ch0 strings, ch1 pizzicato, ch2 harp, ch3 celesta, ch4 timpani, ch5 brass, ch6 warm pad, ch9 drums
chord(0, 5.7, 6, [38, 45, 53], 62); chord(0, 5.7, 0, [38, 50], 48)
for i, p in enumerate([74, 77, 81, 77, 74, 77, 82, 81]): n(0.15 + i * BEAT, 0.5, 3, p, 58)
t = 5.65; i = 0
while t < 9.0:                       # the driver speeds up: a pulse that gets louder
    n(t, 0.18, 1, [38, 38, 45, 38][i % 4], 62 + i * 3); n(t, 0.18, 1, [50, 50, 57, 50][i % 4], 50 + i * 3); t += BEAT / 2; i += 1
chord(5.65, 3.3, 0, [50, 53, 57], 54); n(8.55, 1.2, 4, 38, 100)
for j, ch_ in enumerate([[46, 53, 58, 62], [43, 50, 55, 58], [41, 48, 53, 57]]):   # under the ice: wonder
    a = 9.08 + j * 2.5; chord(a, 2.55, 6, ch_[:3], 56)
    for i in range(8): n(a + i * BEAT / 2, 0.4, 2, (ch_ + [p + 12 for p in ch_])[i], 58)
t = 16.68; i = 0
while t < 23.6:                      # the wave catches up: faster and louder
    u = (t - 16.68) / 7; root_ = [38, 38, 39, 41][min(3, int(u * 4))]
    n(t, 0.16, 0, root_ + 12, int(52 + 45 * u)); n(t, 0.16, 1, root_, int(55 + 45 * u))
    if i % 4 == 0: n(t, 0.3, 4, root_, int(40 + 55 * u))
    t += BEAT / (2 if u < 0.55 else 4); i += 1
chord(19.0, 4.6, 6, [50, 56, 62], 60)
for k in range(24): n(22.2 + k * 0.064, 0.07, 4, 38, 30 + 4 * k)     # timpani roll into the burst
chord(23.77, 1.4, 5, [38, 44, 50, 56], 112); n(23.77, 1.2, 4, 36, 127); n(23.77, 1.5, 9, 49, 115); n(23.77, 0.5, 9, 35, 120)
for j, ch_ in enumerate([[41, 48, 57, 60], [46, 53, 58, 62], [41, 48, 57, 65], [48, 55, 60, 64]]):   # slow and safe: warm
    a = 25.35 + j * 2.25; chord(a, 2.3, 0, ch_[:3], 52); chord(a, 2.3, 6, ch_[1:], 46)
    for i, p in enumerate([ch_[3] + 12, ch_[2] + 12, ch_[1] + 12]): n(a + i * BEAT, 0.6, 3, p, 56)
chord(34.35, END - 34.35, 6, [38, 45, 53], 62); chord(34.35, END - 34.35, 0, [38, 50], 46)
for i, p in enumerate([74, 77, 81, 77, 74]): n(34.45 + i * BEAT, 0.5, 3, p, 56)

def var(v):
    b = [v & 0x7f]
    while v >> 7: v >>= 7; b.insert(0, (v & 0x7f) | 0x80)
    return bytes(b)
evs = [(0, bytes([0xff, 0x51, 0x03]) + int(60e6 / BPM).to_bytes(3, "big"))]
for ch, prog in enumerate([48, 45, 46, 8, 47, 61, 89]): evs.append((0, bytes([0xc0 | ch, prog])))
for ch in range(10): evs.append((0, bytes([0xb0 | ch, 91, 55])))     # a little reverb
for t, d, ch, p, v in notes:
    evs.append((tick(t), bytes([0x90 | ch, p, max(1, min(127, v))]))); evs.append((tick(t + d) - 1, bytes([0x80 | ch, p, 0])))
evs.sort(key=lambda e: (e[0], e[1][0] & 0xf0 == 0x90)); last = 0; trk = b""
for tk, data in evs: trk += var(tk - last) + data; last = tk
trk += b"\x00\xff\x2f\x00"
open(f"{out}/music.mid", "wb").write(b"MThd" + struct.pack(">IHHH", 6, 0, 1, TPB) + b"MTrk" + struct.pack(">I", len(trk)) + trk)
subprocess.run(["fluidsynth", "-ni", "-r", str(SR), "-F", f"{out}/music_raw.wav", "/usr/share/sounds/sf2/FluidR3_GM.sf2", f"{out}/music.mid"], check=True, capture_output=True)
subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", f"{out}/music_raw.wav", "-af", "loudnorm=I=-20:TP=-2:LRA=14", "-ar", str(SR), f"{out}/music.wav"], check=True)
print("ok", out)
