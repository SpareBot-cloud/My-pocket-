#!/usr/bin/env python3
"""usage: boat_sound.py <outdir>  -- sound of the Turbinia Short (run from Stick3D-Pack)
 music.wav     : an original score written here (no credit line needed), timed to the cuts, played with FluidR3 (MIT) and set to -20 LUFS; ends on the opening chord so the Short loops
 voice_sfx.wav : the voiceover + synthesised effects (sea bed, steam turbine, chugging, bubbles, nine clicks, the splash...) via mix_sfx.py, sparse and ducked under the voice
Needs: apt-get install fluidsynth fluid-soundfont-gm"""
import sys, os, json, struct, subprocess, wave
import numpy as np
SR = 48000; out = os.path.abspath(sys.argv[1]); os.makedirs(out, exist_ok=True)
here = os.path.dirname(os.path.abspath(__file__)); root = os.path.dirname(here); rng = np.random.default_rng(11)
END = 31.91
CUT = {"A": 0.0, "B": 3.13, "C": 8.10, "D": 12.45, "E": 15.25, "F": 18.80, "G1": 21.67, "G": 23.2, "H": 24.60, "I": 26.02, "J": 29.58}

def save(path, x, peak=0.708):
    x = x / max(1e-9, np.abs(x).max()) * peak
    with wave.open(path, "wb") as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((x * 32767).astype("<i2").tobytes())
def lowpass(x, hz): X = np.fft.rfft(x); f = np.fft.rfftfreq(len(x), 1 / SR); return np.fft.irfft(X / (1 + (f / hz) ** 4), len(x))
def highpass(x, hz): return x - lowpass(x, hz)
def band(x, lo, hi): return lowpass(highpass(x, lo), hi)
def env(t, pts): return np.interp(t, [p[0] for p in pts], [p[1] for p in pts])
T = np.arange(int(END * SR)) / SR
def noise(): return rng.standard_normal(len(T))

# ---------- effects ----------
def sea():                                    # wind + wave wash: slow swells, a little hiss
    sw = 0.55 + 0.45 * np.sin(2 * np.pi * T / 6.3 + 1) * np.sin(2 * np.pi * T / 9.7)
    return (lowpass(noise(), 700) * 1.6 + band(noise(), 1500, 5000) * 0.35) * sw
def fast_boat():                              # a thin steam-turbine whine + water hiss, strong when Turbinia speeds along
    sp = env(T, [(0, 0.0), (0.2, 1.0), (CUT["C"] - 0.4, 1.0), (CUT["C"], 0.0), (CUT["D"], 0.0), (CUT["G"] - 0.2, 0.0), (CUT["G"], 1.0), (CUT["H"] - 0.2, 0.9), (CUT["H"], 0.0), (CUT["J"] - 0.2, 0.0), (CUT["J"], 0.7), (END, 0.5)])
    f0 = 300 + 380 * sp; ph = 2 * np.pi * np.cumsum(f0) / SR
    return (np.sin(ph) * 0.35 + np.sin(2.01 * ph) * 0.18 + band(noise(), 1800, 6500) * 1.1 + lowpass(noise(), 220) * 1.2) * sp
def turbine():                                # C: spins up with a rising whine, steam hiss, then winds down as the boat becomes a flop
    sp = env(T, [(CUT["C"] + 0.5, 0), (CUT["C"] + 2.2, 1.0), (CUT["D"] - 1.0, 1.0), (CUT["D"] - 0.05, 0.12), (CUT["D"], 0)])
    f0 = 140 + 1150 * sp ** 1.3; ph = 2 * np.pi * np.cumsum(f0) / SR
    return (np.sin(ph) * 0.5 + np.sin(2 * ph) * 0.25 + np.sin(3 * ph) * 0.1 + band(noise(), 2500, 9000) * 0.5 * sp) * (sp > 0.001)
def chug():                                   # D: a slow, weak chugging steam engine, 2.6 beats a second
    pulse = np.maximum(0, np.sin(2 * np.pi * 2.6 * T)) ** 3; m = env(T, [(CUT["D"] - 0.05, 0), (CUT["D"] + 0.1, 1), (CUT["E"] - 0.2, 1), (CUT["E"], 0)])
    return (lowpass(noise(), 380) * 1.3 + np.sin(2 * np.pi * 58 * T) * 0.6) * pulse * m + band(noise(), 2000, 5000) * 0.1 * m
def bubbles():                                # E: popping and rushing, muffled
    m = env(T, [(CUT["E"], 0), (CUT["E"] + 0.8, 0.3), (CUT["E"] + 2.2, 1), (CUT["F"] - 0.1, 0.7), (CUT["F"], 0)]); x = lowpass(noise(), 900) * 0.8 * m
    for at in np.sort(rng.uniform(CUT["E"] + 0.4, CUT["F"], 140) ** 1.0):
        i = int(at * SR); n = int(0.045 * SR); k = np.arange(n) / SR; f = rng.uniform(400, 1500)
        x[i:i + n] += np.sin(2 * np.pi * (f + 3200 * k) * k) * np.exp(-k * 70) * rng.uniform(0.2, 0.9) * float(m[min(i, len(m) - 1)] + 0.15)
    return x
def under_cut(x): return x
def splash(dur=2.8):                          # I: the hull hits the sea
    k = np.arange(int(dur * SR)) / SR; return (band(rng.standard_normal(len(k)), 200, 5000) * np.exp(-k * 1.3) * (1 - np.exp(-k * 25)) * 1.4 + lowpass(rng.standard_normal(len(k)), 160) * np.exp(-k * 1.8) * 2.2)
def click(dur=0.12):
    k = np.arange(int(dur * SR)) / SR; return (np.sin(2 * np.pi * 1900 * k) * np.exp(-k * 90) + 0.6 * np.sin(2 * np.pi * 3100 * k) * np.exp(-k * 140) + rng.standard_normal(len(k)) * np.exp(-k * 200) * 0.3)
def boom(dur=1.6):
    k = np.arange(int(dur * SR)) / SR; f = 34 + 60 * np.exp(-k * 6); return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-k * 2.4) + 1.6 * lowpass(rng.standard_normal(len(k)), 220) * np.exp(-k * 4)

sfx = f"{root}/sfx"
bed = (sea() * 0.55 * env(T, [(0, 1), (CUT["E"] - 0.1, 1), (CUT["E"], 0.2), (CUT["F"] - 0.1, 0.2), (CUT["F"], 0.05), (CUT["G1"], 0.05), (CUT["G1"] + 0.1, 0.25), (CUT["G"], 1), (END, 1)])
       + fast_boat() * 0.5 + turbine() * 0.45 + chug() * 0.5 + bubbles() * 0.7)
save(f"{sfx}/boat_bed.wav", bed); save(f"{sfx}/boat_splash.wav", splash()); save(f"{sfx}/boat_click.wav", click()); save(f"{sfx}/boat_boom.wav", boom())
EV = [(0.0, "boat_bed", 0)]
EV += [(21.79 + 0.125 * i, "boat_click", -3) for i in range(9)]          # nine propellers click on
EV += [(CUT["B"], "whoosh", -4), (CUT["C"] - 0.05, "whoosh", -5), (12.06, "whoosh", -6), (CUT["E"], "whoosh", -6), (CUT["F"], "tick", -2), (21.15, "ding", -2), (CUT["G"] + 0.2, "whoosh", 0), (23.45, "boat_boom", 0),
       (24.55, "riser", -6), (25.25, "tick", -3), (26.9, "boat_splash", -2), (28.72, "glass", -4), (28.74, "riser", -6), (CUT["J"], "whoosh", -8)]
ev = f"{out}/events.json"; json.dump([{"t": t, "sfx": s, "db": d} for t, s, d in EV], open(ev, "w"))
subprocess.run([sys.executable, f"{here}/mix_sfx.py", f"{root}/engine/public/boat/voice.wav", ev, f"{out}/voice_sfx.wav", sfx], check=True)

# ---------- the score: D minor (the chase) -> F major (parade) -> wonder under the sea -> a thoughtful workshop -> the leap -> hush -> triumph -> home to D minor, so it loops ----------
BPM = 108; TPB = 480
def tick(sec): return int(round(sec * BPM / 60 * TPB))
notes = []   # (time s, dur s, channel, pitch, velocity)
def n(t, d, ch, p, v): notes.append((t, d, ch, p, v))
def chord(t, d, ch, ps, v):
    for p in ps: n(t, d, ch, p, v)
BEAT = 60 / BPM
# ch0 strings, ch1 pizzicato, ch2 harp, ch3 celesta, ch4 timpani, ch5 brass, ch6 warm pad, ch7 bassoon, ch8 clarinet, ch9 drums, ch10 choir
chord(0, 3.1, 6, [38, 45, 53], 64); chord(0, 3.1, 0, [50, 57, 62], 50)
for i, p in enumerate([74, 77, 81, 77, 74, 77, 82, 81]): n(0.12 + i * BEAT * 0.5, 0.35, 3, p, 56)
for i in range(10): n(0.1 + i * BEAT / 2, 0.18, 1, [38, 38, 45, 38][i % 4], 58 + i * 3)                       # A: the chase pulse
chord(3.13, 2.4, 5, [53, 60, 65], 72); chord(5.5, 2.6, 5, [55, 62, 67], 64)                                   # B: the parade fanfare
for i, p in enumerate([65, 65, 69, 72, 72, 69, 72, 77]): n(3.2 + i * BEAT * 0.75, 0.5, 5, p, 76)
for i in range(18): n(3.13 + i * BEAT / 2, 0.12, 9, 38 if i % 2 else 42, 34 + (i % 4 == 0) * 14)
for i in range(9): n(3.13 + i * BEAT, 0.3, 4, 41, 56)
for i, p in enumerate([67, 64, 62, 60, 58]): n(6.6 + i * 0.28, 0.4, 7, p, 62)                                 # the patrol boats fall behind: a sagging bassoon
chord(8.10, 4.3, 6, [46, 53, 58], 56)                                                                           # C: the mystery of the engine
for i in range(16): n(8.15 + i * BEAT / 2, 0.45, 2, [46, 53, 58, 62, 65, 62, 58, 53][i % 8], 54 + (i % 4 == 0) * 6)
for i, p in enumerate([86, 89, 93]): n(9.3 + i * 0.16, 0.5, 3, p, 52)
for i, p in enumerate([62, 58, 55, 51]): n(11.6 + i * 0.28, 0.5, 7, p, 64)                                      # the flop
for i in range(8): n(12.45 + i * BEAT * 1.5 / 1.5, 0.22, 1, [41, 48][i % 2], 62)                                  # D: slow, a bit comic
for i, p in enumerate([65, 62, 60, 58]): n(13.45 + i * 0.4, 0.45, 7, p, 60)
n(14.65, 0.9, 7, 53, 66); n(14.65, 0.9, 7, 50, 60)
chord(15.25, 3.6, 6, [43, 50, 58], 58); chord(15.25, 3.6, 0, [55, 62, 70], 44)                                    # E: under the sea
for i in range(14): n(15.3 + i * BEAT / 2, 0.4, 2, [55, 62, 67, 70, 74, 70, 67, 62][i % 8], 54)
for i, p in enumerate([91, 86, 82, 86]): n(16.2 + i * 0.4, 0.5, 3, p, 46)
for k in range(14): n(17.6 + k * 0.09, 0.08, 4, 43, 30 + k * 4)
for i, p in enumerate([62, 65, 69, 67, 65, 62]): n(18.85 + i * 0.4, 0.5, 8, p, 58)                                # F: thinking
chord(18.8, 2.9, 6, [38, 45, 50], 50)
for i in range(6): n(18.9 + i * BEAT, 0.5, 2, [50, 57, 62, 57, 53, 57][i], 52)
n(21.15, 0.5, 3, 81, 70); n(21.3, 0.9, 3, 88, 78)                                                                 # the idea
t = 21.67; i = 0
while t < 23.2: n(t, 0.1, 9, 38, 34 + int((t - 21.67) * 40)); t += 0.125; i += 1                                  # G1: snare roll under the nine clicks
for k in range(12): n(21.8 + k * 0.12, 0.1, 4, 38, 40 + k * 6)
chord(22.0, 1.5, 0, [50, 57, 62, 65], 70)
chord(23.45, 1.8, 5, [38, 44, 50, 56], 110); n(23.45, 1.4, 4, 36, 127); n(23.45, 1.8, 9, 49, 112)                  # G: the leap
for i in range(10): n(23.5 + i * 0.07, 0.1, 0, 62 + i * 2, 80)
chord(24.6, 1.5, 6, [38, 45, 52], 46); n(25.3, 0.6, 1, 38, 70); n(25.34, 1.0, 4, 36, 70)                          # H: hush, a low thud as the telescopes drop
for j, ch_ in enumerate([[41, 48, 57, 60], [46, 53, 58, 62], [41, 48, 57, 65], [48, 55, 60, 64]]):                # I: triumphant
    a = 26.02 + j * 0.9; chord(a, 1.0, 5, ch_[:3], 88 + j * 5); chord(a, 1.0, 0, ch_[1:], 70); n(a, 0.6, 4, ch_[0] - 12, 90 + j * 6)
for i, p in enumerate([77, 81, 84, 89]): n(28.65 + i * 0.12, 0.7, 3, p, 74)                                      # the glass-clear hull
chord(28.7, 1.3, 10, [53, 60, 65, 69], 62)
chord(29.58, END - 29.58, 6, [38, 45, 53], 62); chord(29.58, END - 29.58, 0, [50, 57, 62], 46)                      # J: home
for i, p in enumerate([74, 77, 81, 77, 74]): n(30.4 + i * BEAT, 0.5, 3, p, 56)

def var(v):
    b = [v & 0x7f]
    while v >> 7: v >>= 7; b.insert(0, (v & 0x7f) | 0x80)
    return bytes(b)
evs = [(0, bytes([0xff, 0x51, 0x03]) + int(60e6 / BPM).to_bytes(3, "big"))]
for ch, prog in enumerate([48, 45, 46, 8, 47, 61, 89, 70, 71]): evs.append((0, bytes([0xc0 | ch, prog])))
evs.append((0, bytes([0xca, 52])))
for ch in range(11): evs.append((0, bytes([0xb0 | ch, 91, 60])))     # a little reverb
for t, d, ch, p, v in notes:
    evs.append((tick(t), bytes([0x90 | ch, p, max(1, min(127, v))]))); evs.append((tick(t + d) - 1, bytes([0x80 | ch, p, 0])))
evs.sort(key=lambda e: (e[0], e[1][0] & 0xf0 == 0x90)); last = 0; trk = b""
for tk, data in evs: trk += var(tk - last) + data; last = tk
trk += b"\x00\xff\x2f\x00"
open(f"{out}/music.mid", "wb").write(b"MThd" + struct.pack(">IHHH", 6, 0, 1, TPB) + b"MTrk" + struct.pack(">I", len(trk)) + trk)
subprocess.run(["fluidsynth", "-ni", "-r", str(SR), "-F", f"{out}/music_raw.wav", "/usr/share/sounds/sf2/FluidR3_GM.sf2", f"{out}/music.mid"], check=True, capture_output=True)
subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", f"{out}/music_raw.wav", "-af", f"atrim=0:{END + 1.0},loudnorm=I=-20:TP=-2:LRA=14", "-ar", str(SR), f"{out}/music.wav"], check=True)
print("ok", out)
