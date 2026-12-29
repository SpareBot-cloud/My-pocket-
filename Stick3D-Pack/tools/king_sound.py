#!/usr/bin/env python3
"""usage: king_sound.py <outdir>  -- sound of the kingfisher Short (run from Stick3D-Pack)
 music.wav     : an original score written here (no credit line needed), played with FluidR3 (MIT), -20 LUFS
 voice_sfx.wav : the voiceover + synthesised effects (the boom, train rush, cab whine, pressure thumps, bullets, water, kingfisher call...) via mix_sfx.py, sparse and ducked under the voice
Needs: apt-get install fluidsynth fluid-soundfont-gm; python3 tools/voice/make_sfx.py sfx"""
import sys, os, json, struct, subprocess, wave
import numpy as np
SR = 48000; out = os.path.abspath(sys.argv[1]); os.makedirs(out, exist_ok=True)
here = os.path.dirname(os.path.abspath(__file__)); root = os.path.dirname(here); rng = np.random.default_rng(23)
END = 47.0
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
def boom(dur=2.8, big=1.0):                    # a deep boom out of a tunnel: sub sweep, rattle of the air, a long low tail
    k = np.arange(int(dur * SR)) / SR; f = 26 + 70 * np.exp(-k * 5.5)
    return big * (np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-k * 1.6) * (1 - np.exp(-k * 120)) + 1.4 * lowpass(nz(len(k)), 260) * np.exp(-k * 3.2) + 0.35 * band(nz(len(k)), 400, 3000) * np.exp(-k * 9))
def thump(dur=0.5):                            # one soft pressure pulse
    k = np.arange(int(dur * SR)) / SR; return np.sin(2 * np.pi * 46 * k) * np.exp(-k * 9) + 0.5 * lowpass(nz(len(k)), 200) * np.exp(-k * 14)
def passby(dur=2.4, at=0.62):                  # a train going past: rising rush, peak at `at`, falling away; low rumble underneath
    k = np.arange(int(dur * SR)) / SR; e = np.exp(-((k / dur - at) / 0.2) ** 2)
    return (band(nz(len(k)), 500, 6000) * 1.0 + lowpass(nz(len(k)), 160) * 2.2) * (0.12 + e) * np.minimum(1, k * 6)
def rushin(dur=1.9):                           # a train racing toward the tunnel: grows, whine climbing
    k = np.arange(int(dur * SR)) / SR; g = (k / dur) ** 1.6; f = 380 + 520 * g
    return (band(nz(len(k)), 400, 5000) * 0.8 + lowpass(nz(len(k)), 150) * 1.8 + np.sin(2 * np.pi * np.cumsum(f) / SR) * 0.25) * g
def pneu(dur=0.5):                             # a pneumatic launch: short 'pfft' and a tick
    k = np.arange(int(dur * SR)) / SR; return band(nz(len(k)), 1500, 9000) * np.exp(-k * 16) * 0.9 + np.sin(2 * np.pi * 180 * k) * np.exp(-k * 40) * 0.6
def flap(dur=0.7):                             # the paper ribbon flapping in the puff
    k = np.arange(int(dur * SR)) / SR; return band(nz(len(k)), 700, 4500) * np.exp(-k * 5) * (0.5 + 0.5 * np.sin(2 * np.pi * 21 * k)) * (1 - np.exp(-k * 90))
def plink(dur=0.5, f=1100):                    # a water drop
    k = np.arange(int(dur * SR)) / SR; return np.sin(2 * np.pi * (f * np.exp(-k * 5) + 300) * k) * np.exp(-k * 14) * 0.8 + band(nz(len(k)), 2500, 8000) * np.exp(-k * 60) * 0.3
def chee(dur=0.55):                            # the high double whistle of a kingfisher
    k = np.arange(int(dur * SR)) / SR; x = np.zeros(len(k))
    for a in (0.04, 0.22):
        m = (k > a) & (k < a + 0.11); kk = k[m] - a; x[m] = np.sin(2 * np.pi * np.cumsum(6200 - 1500 * kk / 0.11) / SR + 0)[:m.sum()] * np.sin(np.pi * kk / 0.11) ** 1.5
    return x * 0.6
def tape(dur=1.0):                             # a tape measure ratcheting out
    k = np.arange(int(dur * SR)) / SR; x = np.zeros(len(k))
    for a in np.arange(0.02, 0.8, 0.045): i = int(a * SR); n = int(0.012 * SR); x[i:i + n] += np.sin(2 * np.pi * 2200 * np.arange(n) / SR) * np.exp(-np.arange(n) / SR * 300) * 0.7
    return x
def whine(speed, base=210.0, span=330.0):      # a traction-motor whine whose pitch follows the speedometer
    ph = 2 * np.pi * np.cumsum(base + span * speed) / SR; return np.sin(ph) * 0.4 + np.sin(2.01 * ph) * 0.2 + np.sin(3.02 * ph) * 0.07

# ---------- beds ----------
def sp_cab(t):                                  # same curve as the on-screen speedometer
    return np.where(t < 18.3, np.interp(t, [17.3, 18.2], [0.9, 0.58]), np.where(t < 37.97, 0.58, np.where(t < 39.5, np.interp(t, [38.05, 39.2], [0.58, 0.985]), 0.985)))
cab_on = env(T, [(17.0, 0), (17.12, 1), (18.2, 1), (18.3, 0), (37.9, 0), (38.0, 1), (41.45, 1), (41.55, 0)])
power = env(T, [(39.5, 1.0), (40.55, 1.0), (41.2, 0.25), (41.6, 0.25)])
cab = (whine(sp_cab(T)) * 0.5 * np.where(T < 39.5, 1.0, power) + lowpass(nz(N), 130) * 1.3 + band(nz(N), 900, 4000) * 0.25 * sp_cab(T)) * cab_on
wind = (lowpass(nz(N), 900) * 0.9 + band(nz(N), 1500, 5000) * 0.1) * (0.5 + 0.5 * np.sin(2 * np.pi * T / 7.3) ** 2)
outdoor = env(T, [(0, 1), (10.0, 1), (10.2, 0.05), (16.6, 0.05), (16.9, 1), (17.0, 0.2), (18.3, 1), (20.8, 1), (20.95, 0), (30.0, 0), (30.2, 0.8), (35.9, 1), (37.9, 1), (38.0, 0), (41.5, 0), (41.6, 1), (42.0, 1), (42.1, 0), (43.3, 0), (43.4, 1), (END, 1)])
room = lowpass(nz(N), 500) * 0.5 * env(T, [(20.8, 0), (20.95, 1), (28.2, 1), (30.0, 0), (41.9, 0), (42.05, 1), (43.3, 1), (43.4, 0)])   # lab hum
hum = (np.sin(2 * np.pi * 50 * T) * 0.3 + np.sin(2 * np.pi * 100 * T) * 0.12) * env(T, [(20.8, 0), (20.95, 0.5), (28.2, 0.5), (28.3, 0), (42.0, 0), (42.1, 0.5), (43.3, 0.5), (43.4, 0)])
water = (band(nz(N), 300, 3200) * 0.35 * (0.6 + 0.4 * np.sin(2 * np.pi * T / 3.1)) + lowpass(nz(N), 220) * 0.3) * env(T, [(29.9, 0), (30.3, 1), (35.9, 1), (36.0, 0), (45.0, 0), (45.3, 0.8), (END, 0.8)])
hush = band(nz(N), 2000, 7000) * 0.12 * env(T, [(43.96, 0), (44.1, 1), (45.3, 1), (45.5, 0)])                  # the beaked train slips out of the tunnel almost silently
pump = np.zeros(N)                                                                                                # C2: the piston, a pressure pulse every 0.34 s
for a in np.arange(12.9, 14.9, 0.34): i = int(a * SR); t_ = thump(0.45); pump[i:i + len(t_)] += t_ * 0.8
under = lowpass(nz(N), 90) * 0.9 * env(T, [(10.1, 0), (11.0, 0.7), (13.0, 1.0), (15.9, 1.2), (16.5, 0)]) + np.sin(2 * np.pi * (40 + 22 * env(T, [(10.1, 0), (16.5, 1)])) * T) * 0.35 * env(T, [(10.1, 0), (11.0, 0.6), (16.4, 1), (16.5, 0)])
bed = (wind * 0.4 * outdoor + cab * 0.6 + room * 0.5 + hum * 0.5 + water * 0.55 + hush * 0.6 + pump * 0.7 + under * 0.6)
sfx = f"{root}/sfx"; os.makedirs(sfx, exist_ok=True)
for nm, x in (("king_bed", bed), ("king_boom", boom()), ("king_boom_s", boom(2.0, 0.6)), ("king_thump", thump()), ("king_pass", passby()), ("king_rushin", rushin()), ("king_pneu", pneu()), ("king_flap", flap()), ("king_plink", plink()), ("king_plink_s", plink(0.4, 900) * 0.5), ("king_chee", chee()), ("king_tape", tape())): save(f"{sfx}/{nm}.wav", x)
EV = [(0.0, "king_bed", 0), (0.0, "king_rushin", -2), (0.84, "king_boom", 0), (2.45, "tick", -14)]
EV += [(6.2, "king_thump", -4), (6.56, "king_rushin", -3), (8.0, "king_thump", -6), (8.45, "king_boom_s", -5), (10.2, "riser", -8), (16.5, "king_boom", 0), (16.9, "king_pass", -12)]
EV += [(18.3, "king_pass", -3), (22.0, "king_pneu", -4), (22.36, "king_flap", -3), (22.7, "king_pneu", -5), (23.06, "king_flap", -6), (23.35, "king_pneu", -6), (23.71, "king_flap", -9), (24.4, "king_pneu", -4), (24.76, "king_flap", -3), (25.0, "king_pneu", -8), (25.38, "king_flap", -14)]
EV += [(29.55, "chime", -9), (31.72, "king_plink", -6), (31.45, "whoosh", -15), (32.02, "king_plink_s", -8), (35.2, "king_chee", -7), (36.0, "whoosh", -10), (37.4, "king_tape", -6), (37.97, "whoosh", -9), (39.2, "ding", -12), (41.7, "king_boom_s", -8), (43.4, "chime", -9), (43.96, "whoosh", -12), (44.9, "king_chee", -12), (45.79, "king_plink_s", -2), (45.99, "king_plink", -4), (46.04, "whoosh", -11)]
ev = f"{out}/events.json"; json.dump([{"t": t, "sfx": s, "db": d} for t, s, d in EV], open(ev, "w"))
subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", f"{root}/engine/public/king/voice.wav", "-af", f"apad=whole_dur={END}", f"{out}/voice_long.wav"], check=True)   # the video outlasts the voice
subprocess.run([sys.executable, f"{here}/mix_sfx.py", f"{out}/voice_long.wav", ev, f"{out}/voice_sfx.wav", sfx], check=True)

# ---------- the score: D minor (the mystery, the boom) -> a driving pulse -> curious plucks in the lab -> a warm D major dawn -> a bright finish ----------
BPM = 84; TPB = 480
def tick_(sec): return int(round(sec * BPM / 60 * TPB))
notes = []
def n(t, d, ch, p, v): notes.append((t, d, ch, p, v))
def chord(t, d, ch, ps, v):
    for p in ps: n(t, d, ch, p, v)
BEAT = 60 / BPM
# ch0 strings, ch1 pizzicato, ch2 harp, ch3 celesta, ch4 timpani, ch5 brass, ch6 warm pad, ch7 bassoon, ch8 flute, ch9 drums, ch10 choir, ch11 marimba
chord(0, 1.0, 6, [38, 45, 50], 56); n(0.0, 0.9, 4, 38, 60)                                                          # A: low D under the train
n(0.87, 3.0, 4, 26, 118); chord(0.87, 3.4, 0, [38, 45, 50, 53], 62); chord(0.87, 3.4, 6, [26, 38, 45], 58)             # the boom
for i, p in enumerate([62, 65, 69, 65, 62, 57, 62, 65]): n(2.45 + i * BEAT * 0.75, 0.5, 11, p, 50)                       # V, P: a puzzled marimba
chord(3.73, 2.8, 6, [38, 45, 53], 50); chord(3.73, 2.8, 0, [57, 62, 65], 38)
for i, p in enumerate([69, 67, 65, 62]): n(5.0 + i * 0.4, 0.5, 7, p - 12, 56)
for i in range(18): n(6.56 + i * 0.1, 0.1, 0, 50 + (i % 3) * 2 + i // 6 * 2, 40 + i * 3)                                # E: strings tremolo as the train races in
n(8.0, 0.4, 4, 38, 100); n(8.43, 2.0, 4, 26, 84)
for i in range(32): n(8.43 + i * BEAT / 2, 0.2, 1, [38, 38, 45, 41][i % 4], 52 + (i % 8 == 0) * 10)                    # the cutaway: pressure ostinato
chord(10.16, 2.8, 6, [38, 45, 50], 46)
for i, p in enumerate([74, 77, 81, 86]): n(11.0 + i * 0.35, 0.6, 3, p, 52)
for i in range(24): n(13.04 + i * 0.34, 0.2, 4, 38, 52 + i * 2)                                                     # C2: the piston, one thump per pulse
chord(14.9, 1.6, 5, [38, 45, 50], 80); chord(14.9, 1.6, 0, [50, 57, 62], 74)
n(16.5, 2.5, 4, 26, 127); chord(16.5, 2.5, 5, [38, 45, 53], 105); n(16.5, 1.0, 9, 49, 100)                           # BOOM
for i in range(14): n(17.09 + i * BEAT * 0.5, 0.25, 0, [38, 45, 50, 57][i % 4] + 12, 58)                                # K1 / T: a determined drive
chord(18.3, 2.5, 6, [38, 45, 53], 60)
for i, p in enumerate([57, 62, 65, 69, 65, 62]): n(20.89 + i * 0.4, 0.45, 2, p, 54)                                      # the lab: harp, curious
for i, p in enumerate([86, 89, 93, 89]): n(22.4 + i * 0.5, 0.4, 3, p, 44)
for i, p in enumerate([62, 65, 69, 72, 74, 77]): n(25.75 + i * 0.4, 0.5, 8, p, 58)                                      # a flute rising toward the shape
chord(28.25, 1.8, 6, [43, 50, 55], 52); n(29.55, 1.2, 3, 93, 70); n(29.7, 1.2, 3, 98, 70)                              # Nakatsu realises
chord(30.08, 5.4, 6, [38, 45, 54], 48)                                                                                 # the stream at dawn: D major
for i in range(16): n(30.1 + i * 0.34, 0.5, 2, [50, 57, 62, 66, 69, 66, 62, 57][i % 8], 50)
for i, p in enumerate([74, 78, 81, 78, 74, 69]): n(31.0 + i * 0.7, 0.8, 8, p, 56)
chord(35.1, 1.8, 10, [57, 62, 66, 69], 72); n(35.2, 1.0, 3, 98, 78); n(35.35, 1.0, 3, 102, 76)                          # the kingfisher
for i in range(10): n(35.91 + i * BEAT * 0.5, 0.25, 11, [62, 66, 69, 66][i % 4], 58)                                    # the depot: hopeful marimba
for i in range(14): n(37.97 + i * BEAT * 0.5, 0.25, 0, [50, 57, 62, 66][i % 4] + 12, 52 + i * 2)                        # the climbing needle
chord(39.47, 2.0, 5, [50, 57, 62], 72)
for i, p in enumerate([66, 62, 59, 57]): n(41.5 + i * 0.4, 0.5, 7, p - 12, 58)                                         # the team that could not silence it: a sagging bassoon
chord(43.4, 0.6, 6, [38, 45, 50], 40)
chord(43.98, END - 43.98, 6, [38, 45, 54], 70); chord(43.98, END - 43.98, 0, [50, 57, 62, 66], 58); chord(44.1, 2.4, 5, [50, 57, 66], 70)   # the answer: warm strings and horns
n(45.79, 1.4, 3, 98, 76); n(45.95, 1.4, 3, 102, 72); n(46.1, 1.4, 3, 105, 70)
def var(v):
    b = [v & 0x7f]
    while v >> 7: v >>= 7; b.insert(0, (v & 0x7f) | 0x80)
    return bytes(b)
evs = [(0, bytes([0xff, 0x51, 0x03]) + int(60e6 / BPM).to_bytes(3, "big"))]
for ch, prog in enumerate([48, 45, 46, 8, 47, 61, 89, 70, 73, 0, 52, 12]): evs.append((0, bytes([0xc0 | ch, prog])))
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
