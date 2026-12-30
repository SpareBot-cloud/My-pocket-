#!/usr/bin/env python3
"""usage: pil_sound.py <outdir>  -- sound of the mountain rack-railway Short (run from Stick3D-Pack)
 music.wav     : an original score written here (no credit line needed), played with FluidR3 (MIT), -20 LUFS
 voice_sfx.wav : the voiceover + synthesised effects (cog growl, steel clangs, gale, workshop clock, cowbells...) via mix_sfx.py, sparse and ducked under the voice
Needs: apt-get install fluidsynth fluid-soundfont-gm; python3 tools/voice/make_sfx.py sfx"""
import sys, os, json, struct, subprocess, wave
import numpy as np
SR = 48000; out = os.path.abspath(sys.argv[1]); os.makedirs(out, exist_ok=True)
here = os.path.dirname(os.path.abspath(__file__)); root = os.path.dirname(here); rng = np.random.default_rng(48)
END = 33.0
def save(path, x, peak=0.708):
    x = x / max(1e-9, np.abs(x).max()) * peak
    with wave.open(path, "wb") as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((x * 32767).astype("<i2").tobytes())
def lowpass(x, hz): X = np.fft.rfft(x); f = np.fft.rfftfreq(len(x), 1 / SR); return np.fft.irfft(X / (1 + (f / hz) ** 4), len(x))
def highpass(x, hz): return x - lowpass(x, hz)
def band(x, lo, hi): return lowpass(highpass(x, lo), hi)
def env(t, pts): return np.interp(t, [p[0] for p in pts], [p[1] for p in pts])
def nz(n): return rng.standard_normal(n)
T = np.arange(int(END * SR)) / SR; N = len(T)


# ---------- effects ----------
def ring(dur, parts, noise=0.4, hit=400):       # struck metal: a few inharmonic partials with their own decay + a short tick
    k = np.arange(int(dur * SR)) / SR; return sum(a * np.sin(2 * np.pi * f * k + i) * np.exp(-k * d) for i, (f, a, d) in enumerate(parts)) + noise * band(nz(len(k)), 900, 7000) * np.exp(-k * hit)
def clang(dur=1.3, f=1.0): return ring(dur, [(187 * f, 1.0, 7), (412 * f, .8, 6), (733 * f, .55, 7), (1190 * f, .4, 9), (1874 * f, .25, 12), (2710 * f, .15, 16)], 0.9, 90)
def clack(f=1.0): return ring(0.22, [(310 * f, .7, 38), (860 * f, .6, 45), (1710 * f, .35, 60)], 0.8, 160)
def lock():                                     # the disc slams up under the rail: deep thump + big ring
    k = np.arange(int(2.0 * SR)) / SR; x = np.sin(2 * np.pi * np.cumsum(38 + 70 * np.exp(-k * 16)) / SR) * np.exp(-k * 4.5) * 1.3; c = clang(1.9, 0.72); x[:len(c)] += c; return x
def creak(dur=0.7, f0=240, f1=420):             # steel under strain: stick-slip
    k = np.arange(int(dur * SR)) / SR; f = f0 + (f1 - f0) * (k / dur) ** 1.5; saw = 2 * ((np.cumsum(f) / SR) % 1) - 1; return band(saw, 500, 3400) * (0.5 + 0.5 * np.sin(2 * np.pi * 17 * k)) * np.sin(np.pi * k / dur) ** 0.6 + 0.15 * band(nz(len(k)), 1200, 5000) * np.sin(np.pi * k / dur)
def wood(): return ring(0.25, [(190, 1, 30), (420, .5, 40), (690, .25, 55)], 0.5, 220)
def cowbell(f=1.0): return ring(0.9, [(540 * f, 1, 7), (812 * f, .7, 9), (1480 * f, .25, 14)], 0.12, 200)
def bell(): return ring(2.4, [(660, .9, 2.0), (1320, .5, 2.6), (1745, .35, 3.4), (2640, .2, 5)], 0.1, 200)
def shutter(): k = np.arange(int(0.25 * SR)) / SR; x = band(nz(len(k)), 1500, 9000) * (np.exp(-k * 130) + 0.8 * np.exp(-np.maximum(0, k - 0.075) * 150) * (k > 0.075)); return x

# ---------- beds ----------
gust = lambda t: 0.35 + 0.65 * np.maximum(0.0, np.sin((t - 20.21) * 4.0)) ** 1.5 * np.clip((t - 18.45) / 0.75, 0, 1)      # same curve as the snow and the rocking car
def cog(v, on, f0=40.0): ph = 2 * np.pi * np.cumsum(v / 0.0857) / SR; return ((np.sin(ph) + .5 * np.sin(2 * ph + 1) + .3 * np.sin(3 * ph)) * 0.45 + lowpass(nz(N), 140) * 1.5 + band(nz(N), 300, 1500) * 0.22 * (0.6 + 0.4 * np.sin(ph))) * on      # cog growl: one push per tooth
old = cog(np.full(N, 3.4), env(T, [(0, .75), (.9, 1), (1.48, 1), (1.5, .55), (2.7, .55), (2.75, .18), (4.3, .22), (4.36, .8), (5.88, .5), (5.92, 0), (18.3, 0), (18.4, .55), (21.2, .55), (21.24, .35), (23.66, .3), (23.7, 0)]))
new = cog(3.0 * env(T, [(0, 1), (27.6, 1), (29.3, 0.05), (29.4, 1), (END, 1)]), env(T, [(23.6, 0), (23.75, .35), (26.3, .6), (27.6, .5), (29.2, .1), (29.42, .45), (29.88, .5), (29.92, 0)]) * 0.8) + 0.10 * np.sin(2 * np.pi * np.cumsum(330 * env(T, [(0, 1), (27.6, 1), (29.3, .3), (29.4, 1), (END, 1)])) / SR) * env(T, [(23.6, 0), (23.75, .5), (29.0, .3), (29.3, 0), (29.42, .5), (29.9, 0)])
wind = lowpass(nz(N), 800) * 0.9 + band(nz(N), 1500, 5000) * 0.08; out_ = env(T, [(0, .6), (5.9, .5), (11.0, .4), (11.06, 0), (15.2, 0), (15.3, .4), (18.3, .4), (18.4, 0), (23.68, 0), (23.8, .5), (29.8, .6), (END, .6)])
gale = (band(nz(N), 250, 1500) * 1.2 + band(nz(N), 600, 900) * 1.4 * (0.5 + 0.5 * np.sin(2 * np.pi * T * 0.9)) + lowpass(nz(N), 200)) * gust(T) * env(T, [(18.3, 0), (18.42, 1), (21.2, 1), (21.26, .45), (23.6, .4), (23.7, 0)])
steam = (lowpass(nz(N), 120) * 1.3 + band(nz(N), 500, 2500) * 0.35 * np.maximum(0, np.sin(2 * np.pi * 2.2 * T)) ** 3) * env(T, [(5.86, 0), (5.95, .7), (9.8, .7), (10.4, 1), (11.0, .8), (11.05, 0)])       # the old locomotive breathing
bed = old * 0.55 + new * 0.5 + wind * 0.4 * out_ + gale * 0.75 + steam * 0.5
sfx = f"{root}/sfx"; os.makedirs(sfx, exist_ok=True)
for nm, x in (("pil_bed", bed), ("pil_clang", clang()), ("pil_clang_h", clang(0.9, 1.5)), ("pil_clack", clack()), ("pil_clack_h", clack(1.5)), ("pil_lock", lock()), ("pil_creak", creak()), ("pil_creak_l", creak(0.9, 160, 330)), ("pil_wood", wood()), ("pil_cow", cowbell()), ("pil_cow2", cowbell(0.8)), ("pil_bell", bell()), ("pil_shut", shutter())): save(f"{sfx}/{nm}.wav", x)
EV = [(0.0, "pil_bed", 0), (1.44, "whoosh", -10), (1.85, "pil_creak", -6), (2.03, "pil_clang_h", -7), (2.20, "pil_clack", -6), (2.38, "pil_clang_h", -9), (2.68, "whoosh", -12), (4.42, "ding", -9)]
EV += [(5.93 + (k + 0.5) * 0.1 / 0.22, "pil_clack", -11) for k in range(8)] + [(9.85, "pil_creak_l", -4)]                                                       # one clack per rung
def drop(k): d = 0.1 * k - 0.05; return 10.45 + (-0.55 + np.sqrt(0.55 ** 2 + 4 * 0.9 * max(d, 0))) / 1.8                                                     # the gear skips back down, tooth over tooth
EV += [(10.45, "pil_clang", -4)] + [(round(float(drop(k)), 3), "pil_clang" if k % 2 else "pil_clang_h", -5) for k in range(1, 6) if drop(k) < 11.0]
EV += [(11.2 + 0.5 * k, "tick", -15) for k in range(8)] + [(12.78, "chime", -11), (13.95, "pil_wood", -8), (14.05, "whoosh", -13), (14.84, "pil_clack", -4), (14.90, "pil_wood", -6)]
EV += [(15.4, "whoosh", -10), (16.47, "pil_clang", -5)] + [(16.62 + float(t_), "pil_clack_h", -15) for t_ in (0.62, 0.95, 1.24, 1.50)]
EV += [(18.3, "whoosh", -8), (19.05, "pil_creak_l", -13), (20.6, "pil_creak_l", -12), (21.6, "pil_clack", -9), (22.08, "pil_lock", 0), (23.64, "whoosh", -11), (25.13, "pil_bell", -8)]
EV += [(t_, s_, -17) for t_, s_ in ((23.95, "pil_cow"), (24.35, "pil_cow2"), (24.62, "pil_cow"), (26.7, "pil_cow2"), (27.05, "pil_cow"), (27.6, "pil_cow2"), (28.9, "pil_cow"))] + [(29.89, "pil_shut", -3), (29.92, "whoosh", -12), (31.12, "chime", -7)]
ev = f"{out}/events.json"; json.dump([{"t": t, "sfx": s, "db": d} for t, s, d in EV], open(ev, "w"))
subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", f"{root}/engine/public/pilatus/voice.wav", "-af", f"apad=whole_dur={END}", f"{out}/voice_long.wav"], check=True)   # the video outlasts the voice
subprocess.run([sys.executable, f"{here}/mix_sfx.py", f"{out}/voice_long.wav", ev, f"{out}/voice_sfx.wav", sfx], check=True)

# ---------- the score: a bouncy alpine climb (G) -> danger in E minor -> the workshop puzzle -> the answer clicks -> gale -> the lock -> a proud horn finish ----------
BPM = 104; TPB = 480
def tick_(sec): return int(round(sec * BPM / 60 * TPB))
notes = []
def n(t, d, ch, p, v): notes.append((t, d, ch, p, v))
def chord(t, d, ch, ps, v):
    for p in ps: n(t, d, ch, p, v)
BEAT = 60 / BPM; H = BEAT / 2
# ch0 strings, ch1 pizzicato, ch2 harp, ch3 celesta, ch4 timpani, ch5 horns, ch6 warm pad, ch7 bassoon, ch8 flute, ch9 drums, ch10 accordion, ch11 marimba
for i in range(5): n(i * H, .2, 1, [43, 50, 47, 50][i % 4], 74); n(i * H, .2, 11, [67, 71, 74, 79, 83][i], 58)               # A: up we go
chord(1.48, 1.2, 0, [52, 55, 58], 62); n(1.48, 1.2, 4, 28, 90)                                                               # G: uh-oh
for i in range(12): n(1.55 + i * .1, .1, 0, 64 + (i % 2), 40 + i * 4)
chord(2.74, 1.6, 6, [43, 50, 59], 58); chord(2.74, 1.6, 10, [55, 59, 62], 46)                                                # B: the mountain, horn call
for t, d, p in ((2.78, .4, 62), (3.18, .3, 67), (3.48, .9, 71)): n(t, d, 5, p, 82)
for i in range(5): n(4.36 + i * H, .2, 1, [43, 50, 47, 50, 43][i], 70)
n(4.42, .8, 4, 43, 92); chord(4.42, 1.3, 5, [55, 59, 62], 66)                                                                 # 48 percent
for i in range(10): n(5.93 + i * H, .22, 7, [40, 47, 43, 47, 40, 47, 42, 46, 40, 47][i], 66)                                  # C: the ordinary gear plods: bassoon in E minor
chord(5.93, 2.9, 6, [40, 47, 55], 48); chord(7.9, .9, 0, [57, 60, 63], 44)
for i in range(16): n(8.85 + i * .1, .1, 0, 52 + i, 44 + i * 3)                                                               # D: climbing out
chord(10.45, .7, 5, [40, 46, 52], 96); n(10.45, .8, 4, 28, 110)
for i in range(4): n(10.6 + i * .1, .12, 11, 76 - i * 4, 66)
for i, p in enumerate([64, 67, 71, 67, 62, 66, 69, 66]): n(11.1 + i * H, .4, 2, p, 52)                                       # E: thinking, harp
chord(11.1, 2.3, 6, [48, 55, 60], 40); n(12.78, 1.0, 3, 91, 66); n(12.9, 1.0, 3, 95, 66)
for i, p in enumerate([67, 69, 71, 74, 76, 79]): n(13.6 + i * .21, .25, 1, p, 60 + i * 4)                                    # F: the turn
chord(14.86, .5, 10, [67, 71, 74], 70); n(14.86, .6, 3, 98, 76)
for i in range(11): n(15.26 + i * H, .2, 1, [43, 50, 47, 50][i % 4], 72); n(15.26 + i * H + H / 2, .12, 10, [59, 62][i % 2], 44)   # H: the idea works, oom-pah
for i, p in enumerate([71, 74, 79, 78, 76, 74, 71, 74]): n(15.4 + i * H * 1.25, .3, 8, p, 62)
n(16.47, .6, 4, 43, 80)
chord(18.41, 2.8, 0, [40, 47, 52], 54); chord(18.41, 2.8, 6, [40, 46, 55], 52)                                              # W: the gale
for i in range(28): n(18.45 + i * .1, .1, 0, 59 + (i // 7) + (i % 2), 38 + i * 2)
for i in range(8): n(21.28 + i * .1, .1, 4, 40, 50 + i * 6)
n(22.08, 1.5, 4, 31, 124); chord(22.08, 1.5, 5, [43, 50, 55, 59], 104); chord(22.08, 1.5, 0, [55, 59, 62, 67], 78); n(22.08, .8, 9, 49, 84)       # LOCK
for i in range(18): n(23.72 + i * H, .2, 1, [43, 50, 47, 50, 48, 55, 52, 55][i % 8], 72); n(23.72 + i * H + H / 2, .12, 10, [59, 62, 60, 64][(i // 4) % 2 * 2 + i % 2], 48)      # J, K: proud and sunny
for t, d, p in ((23.8, .5, 62), (24.3, .3, 67), (24.6, .5, 71), (25.15, 1.1, 74), (26.45, .45, 76), (26.9, .3, 74), (27.2, .5, 71), (27.75, .3, 72), (28.05, .9, 74)): n(t, d, 5, p, 84)
chord(23.72, 5.6, 6, [43, 50, 59], 50)
chord(29.45, .42, 5, [50, 54, 57], 70)
for i, p in enumerate([62, 66, 69, 74]): n(30.0 + i * .28, .3, 1, p, 58)                                                      # frozen: a question left hanging on the dominant
chord(31.12, 1.8, 6, [50, 57, 62], 54); chord(31.12, 1.7, 0, [62, 66, 72], 50); n(31.14, 1.3, 3, 90, 70); n(31.28, 1.3, 3, 96, 66)
def var(v):
    b = [v & 0x7f]
    while v >> 7: v >>= 7; b.insert(0, (v & 0x7f) | 0x80)
    return bytes(b)
evs = [(0, bytes([0xff, 0x51, 0x03]) + int(60e6 / BPM).to_bytes(3, "big"))]
for ch, prog in enumerate([48, 45, 46, 8, 47, 60, 89, 70, 73, 0, 21, 12]): evs.append((0, bytes([0xc0 | ch, prog])))
for ch in range(12): evs.append((0, bytes([0xb0 | ch, 91, 60])))
for t, d, ch, p, v in notes:
    evs.append((tick_(t), bytes([0x90 | ch, p, max(1, min(127, v))]))); evs.append((tick_(t + d) - 1, bytes([0x80 | ch, p, 0])))
evs.sort(key=lambda e: (e[0], e[1][0] & 0xf0 == 0x90)); last = 0; trk = b""
for tk, data in evs: trk += var(tk - last) + data; last = tk
trk += b"\x00\xff\x2f\x00"
open(f"{out}/music.mid", "wb").write(b"MThd" + struct.pack(">IHHH", 6, 0, 1, TPB) + b"MTrk" + struct.pack(">I", len(trk)) + trk)
subprocess.run(["fluidsynth", "-ni", "-r", str(SR), "-F", f"{out}/music_raw.wav", "/usr/share/sounds/sf2/FluidR3_GM.sf2", f"{out}/music.mid"], check=True, capture_output=True)
subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", f"{out}/music_raw.wav", "-af", f"atrim=0:{END + 1.0},loudnorm=I=-20:TP=-2:LRA=14", "-ar", str(SR), f"{out}/music.wav"], check=True)
print("ok", out)
