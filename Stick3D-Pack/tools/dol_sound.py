#!/usr/bin/env python3
"""usage: dol_sound.py <outdir>   -- sound of the one dollar counterfeiter Short (story seconds, voice 40.93 s, video 42.5 s)
 voice_sfx.wav : trimmed voiceover + effects through mix_sfx.py (sparse, quiet, ducked under the voice)
Effects: earshot (ES=/tmp/venv/es/bin/earshot) and numpy for what it lacks (whistled tune, hand bell of the fire truck, press squeak, comedy sting).
Listening notes: 02-videos/dollar/SOUND.md. Music is added in dol_assemble.sh."""
import sys, os, json, math, subprocess, wave
import numpy as np
SR = 48000; out = os.path.abspath(sys.argv[1]); here = os.path.dirname(os.path.abspath(__file__)); root = os.path.dirname(here); rng = np.random.default_rng(880)
END = 42.5; ES = os.environ.get("ES", "/tmp/venv/es/bin/earshot"); VOICE = f"{root}/engine/public/dollar/voice.wav"; sfxd = f"{out}/sfx"; esd = f"{out}/es"; os.makedirs(sfxd, exist_ok=True); os.makedirs(esd, exist_ok=True)
def save(path, x, peak=0.708):
    x = x / max(1e-9, np.abs(x).max()) * peak
    with wave.open(path, "wb") as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((x * 32767).astype("<i2").tobytes())
def load(p): return np.frombuffer(subprocess.check_output(["ffmpeg", "-loglevel", "error", "-i", p, "-f", "f32le", "-ac", "1", "-ar", str(SR), "-"]), "<f4").astype(np.float64)
def lowpass(x, hz): X = np.fft.rfft(x); f = np.fft.rfftfreq(len(x), 1 / SR); return np.fft.irfft(X / (1 + (f / hz) ** 4), len(x))
def band(x, lo, hi): y = x - lowpass(x, lo); return lowpass(y, hi)
def K(d): return np.arange(int(d * SR)) / SR
def nz(n): return rng.standard_normal(n)
def nrm(x): return x / max(1e-9, np.abs(x).max())
def fade(x, a=0.01, b=0.05): x = x.copy(); na, nb = max(1, int(a * SR)), max(1, int(b * SR)); x[:na] *= np.linspace(0, 1, na); x[-nb:] *= np.linspace(1, 0, nb); return x
def seg(x, a, b): return x[int(a * SR):int(b * SR)]
def pitch(x, k): n = int(len(x) / k); return np.interp(np.arange(n) * k, np.arange(len(x)), x)             # k > 1: higher and shorter (children)
def lay(dur, items):                                                                                     # [(t, sound, gain)] on one strip
    y = np.zeros(int(dur * SR))
    for t, x, g in items: j = int(t * SR); m = min(len(x), len(y) - j); y[j:j + m] += x[:m] * g
    return y

POOL = {"whoosh": ("whoosh/airy", 0), "deny": ("buzzer/deny", 0), "clock": ("clock/mechanical", 0), "page1": ("page/turn", 0), "page2": ("page/turn", 3), "rip1": ("paper/rip", 0), "rip2": ("paper/rip", 4), "flag": ("cloth/flag", 0), "creak": ("door/creak", 0),
        "chain": ("chain/rattle", 0), "fcreak": ("floor/creak", 0), "till": ("cash_register/open", 0), "st1": ("step/concrete", 0), "st2": ("step/concrete", 2), "sn1": ("step/powder", 0), "sn2": ("step/powder", 2), "gav1": ("gavel/strike", 0), "gav2": ("gavel/strike", 2),
        "laugh1": ("laugh/crowd", 0), "laugh2": ("laugh/crowd", 2), "laughp": ("laugh/person", 0), "gasp1": ("gasp/breath", 0), "gasp2": ("gasp/breath", 5), "cam1": ("camera/shutter", 0), "cam2": ("camera/shutter", 2), "heavy": ("heavy_drop/floor", 0), "mdrop": ("metal/drop", 0),
        "clang": ("pot/clang", 0), "fwhoosh": ("fire/whoosh", 0), "dslam": ("door/slam", 0), "bag": ("bag/drop", 0), "fire": ("fire/large", 0), "camp": ("fire/camp", 0), "wind": ("wind/window", 0), "street": ("city/street", 0), "timp": ("timpani/hit", 0), "drop": ("hammer/drop", 0)}
W = {}
for n, (sid, sd) in POOL.items():
    p = f"{esd}/{n}.wav"
    if not os.path.exists(p): subprocess.run([ES, "make", sid.replace("/", " "), "--sound", sid, "-o", p] + (["--seed", str(sd)] if sd else []), check=True, capture_output=True)
    W[n] = nrm(load(p))
def at_peak(n):                                                                                         # the sound cut so that its loudest moment sits 0.05 s after the start
    x = W[n]; j = max(0, int(np.abs(x).argmax()) - int(0.05 * SR)); return fade(x[j:], 0.008, 0.08)

# ---------- numpy sounds ----------
def whistle(notes, vib=5.6):                                                                            # cheerful lip whistle: sine gliding between notes, breath, small vibrato. notes = [(start, length, midi)]
    dur = notes[-1][0] + notes[-1][1] + 0.12; k = K(dur); f = np.zeros(len(k)); a = np.zeros(len(k))
    for i, (s, d, m) in enumerate(notes):
        h = 440 * 2 ** ((m - 69) / 12); q = (k >= s) & (k < s + d); f[k >= s] = h; e = np.clip((k - s) / 0.035, 0, 1) * np.clip((s + d - k) / 0.05, 0, 1); a = np.maximum(a, np.where(q, e, 0))
    f = np.convolve(np.pad(f, 600, mode="edge"), np.ones(1201) / 1201, "valid")[:len(k)]; f = f * (1 + 0.007 * np.sin(2 * np.pi * vib * k)) * (1 + 0.0015 * lowpass(nz(len(k)), 8) * 30); ph = 2 * np.pi * np.cumsum(f) / SR
    tone = np.sin(ph) + 0.045 * np.sin(2 * ph) + 0.012 * np.sin(3 * ph); br = band(nz(len(k)), 1500, 5200) * 0.05 * (0.6 + 0.4 * np.sin(ph)); y = (tone + br) * a * (0.88 + 0.12 * np.sin(2 * np.pi * vib * k + 1))
    return room(y, 0.10, 0.16)
def room(y, wet=0.12, t60=0.25): n = int(t60 * 2 * SR); ir = nz(n) * np.exp(-np.arange(n) / SR * 6.9 / t60); ir = lowpass(ir, 5000); L = len(y) + n; w = np.fft.irfft(np.fft.rfft(y, L) * np.fft.rfft(ir, L), L); return np.concatenate([y, np.zeros(n)]) + nrm(w) * wet * np.abs(y).max()
def firebell(dur, rate=5.0):                                                                            # brass bell of a 1940s fire engine, rung by hand: bell partials, two clapper strokes per swing
    y = np.zeros(int((dur + 1.4) * SR)); P = [(0.5, 0.35, 2.2), (1.0, 1.0, 2.8), (1.19, 0.65, 3.4), (1.5, 0.35, 4.2), (2.0, 0.75, 4.5), (2.74, 0.4, 7), (3.76, 0.28, 10), (5.1, 0.16, 15)]
    for i in range(int(dur * rate)):
        t0 = i / rate + rng.uniform(-0.012, 0.012); g = (1.0 if i % 2 == 0 else 0.72) * rng.uniform(0.85, 1.0); k = K(1.4); s = sum(a * np.sin(2 * np.pi * 830 * r * k * (1 + 0.0006 * rng.standard_normal()) + rng.uniform(0, 6)) * np.exp(-k * d) for r, a, d in P) + band(nz(len(k)), 2500, 9000) * np.exp(-k * 220) * 1.2
        j = max(0, int(t0 * SR)); m = min(len(s), len(y) - j); y[j:j + m] += s[:m] * g
    return fade(y, 0.002, 0.6)
def press(dur=2.7, turn=0.62):                                                                          # hand press: a wood-and-iron squeak every turn of the crank, gear ticks, a soft roller rumble
    y = np.zeros(int(dur * SR)); sq = seg(W["creak"], 0.35, 1.25); fc = seg(W["fcreak"], 0.3, 1.1)
    for i in range(int(dur * turn) + 1): t0 = i / turn + 0.12; y += lay(dur, [(t0, fade(pitch(sq, 1.25), 0.05, 0.2), 0.8), (t0 + 0.75, fade(pitch(fc, 1.1), 0.05, 0.2), 0.45)] if t0 + 0.8 < dur else [])
    for i in range(int(dur * 9)): t0 = i / 9 + rng.uniform(0, 0.012); n = int(0.02 * SR); c = band(nz(n), 1500, 5200) * np.exp(-np.arange(n) / SR * 260) * rng.uniform(0.25, 0.4); j = int(t0 * SR); m = min(n, len(y) - j); y[j:j + m] += c[:m]
    return fade(y + lowpass(nz(len(y)), 160) * 0.10, 0.05, 0.25)
def pluck(m, d=0.5, g=1.0):                                                                             # pizzicato string (Karplus-Strong)
    f = 440 * 2 ** ((m - 69) / 12); n = int(SR / f); buf = lowpass(nz(n * 4), 2600)[:n]; L = int(d * SR); y = np.zeros(L); y[:n] = buf
    for i in range(n, L, n - 1 if n > 2 else 1):
        m_ = min(n - 1, L - i); y[i:i + m_] = 0.985 * 0.5 * (y[i - n:i - n + m_] + y[i - n + 1:i - n + 1 + m_])
    return fade(nrm(y) * np.exp(-K(d)[:L] * 5), 0.001, 0.06) * g
def block(f=1.0, d=0.35):                                                                                # hard wood on a wooden sound block (gavel body)
    k = K(d); return nrm(sum(a * np.sin(2 * np.pi * q * f * k) * np.exp(-k * c) for q, a, c in ((410, 1, 38), (655, .7, 46), (1180, .5, 70), (190, .6, 30), (2300, .25, 110))) + band(nz(len(k)), 1500, 7000) * np.exp(-k * 300) * 1.5)
def muted_brass(ms, d=0.42):                                                                            # "wah wah" of a plunger-muted trumpet, two or three falling notes, own figure
    y = []
    for i, m in enumerate(ms):
        L = d * (1.0 if i < len(ms) - 1 else 2.0); k = K(L); f = 440 * 2 ** ((m - 69) / 12) * (1 + 0.012 * np.sin(2 * np.pi * 6 * k) * np.clip(k / 0.2, 0, 1)) * (1 - (0.03 * np.clip((k - L * 0.5) / (L * 0.5), 0, 1) if i == len(ms) - 1 else 0)); ph = 2 * np.pi * np.cumsum(f) / SR
        wah = 0.5 - 0.5 * np.cos(2 * np.pi * np.clip(k / (L * 0.95), 0, 1)); s = sum(np.sin(h * ph) / h ** 0.7 * np.exp(-((h * f - (500 + 1300 * wah)) / 700) ** 2) for h in range(1, 14)); y.append(fade(s * (0.35 + 0.65 * wah), 0.02, 0.06))
    return room(np.concatenate(y), 0.12, 0.3)

# ---------- composites ----------
C = K(END); beds = {}
tick = at_peak("clock")[:int(0.16 * SR)]; tock = pitch(tick, 0.86)
clockb = lay(3.0, [(0.02 + 0.5 * i, tick if i % 2 == 0 else tock, 1.0) for i in range(6)])
pages = lay(3.1, [(0.00, at_peak("rip1")[:int(0.5 * SR)], 0.5), (0.26, at_peak("page1"), 0.7), (0.78, at_peak("page2"), 0.8), (1.05, at_peak("rip2")[:int(0.4 * SR)], 0.4), (1.56, at_peak("page1"), 0.8), (1.82, W["flag"], 0.35), (2.34, at_peak("page2"), 0.7)])
steps = lambda d, dt=0.58: lay(d, [(i * dt, at_peak("st1" if i % 2 == 0 else "st2")[:int(0.3 * SR)], 1.0 if i % 2 == 0 else 0.8) for i in range(int(d / dt))])
rattle = lambda d: nrm(band(nz(int(d * SR)), 90, 700) * (0.6 + 0.4 * np.abs(np.sin(2 * np.pi * 3.1 * K(d)))) + lay(d, [(rng.uniform(0, d - 0.1), pitch(at_peak("drop")[:int(0.08 * SR)], 0.8), rng.uniform(0.5, 1.6)) for _ in range(int(d * 5))]) * 1.2)
crash_box = lay(1.6, [(0, at_peak("heavy"), 0.9), (0.02, at_peak("bag"), 0.7), (0.05, at_peak("drop"), 0.4)]); crash_press = lay(1.7, [(0, at_peak("heavy"), 0.8), (0.0, at_peak("mdrop"), 0.8), (0.16, pitch(at_peak("mdrop"), 1.2), 0.35)])
plate = lay(1.7, [(0, at_peak("clang"), 0.9), (0.0, pitch(at_peak("mdrop"), 1.3), 0.5), (0.21, pitch(at_peak("clang"), 1.12), 0.35)])
kids = lay(1.2, [(0.0, pitch(W["gasp1"], 1.42), 1.0), (0.13, pitch(W["gasp2"], 1.55), 0.8)])
burst = lay(1.6, [(0, at_peak("dslam"), 1.0), (0.0, at_peak("heavy"), 0.35), (0.24, at_peak("dslam")[:int(0.3 * SR)], 0.28), (0.42, seg(W["creak"], 0.9, 1.8), 0.12)])
sting = lay(2.2, [(0.0, pluck(67), 0.8), (0.16, pluck(63), 0.8), (0.32, pluck(60), 0.8), (0.52, nrm(muted_brass([58, 54])), 0.55), (0.52, W["timp"][:int(1.2 * SR)], 0.30)])
gav = room(lay(1.1, [(0, block(), .7), (0, at_peak("gav2"), .7), (.36, block(.97), .6), (.36, at_peak("gav1"), .6)]), .35, .6); laugh = fade(lay(3.1, [(0.0, W["laugh1"], 0.8), (0.12, W["laugh2"], 0.7), (0.5, W["laughp"], 0.35)]), 0.1, 0.9)
clicks = lay(1.6, [(0.0, at_peak("cam1"), 1.0), (0.30, at_peak("cam2"), 0.8), (0.52, at_peak("cam1"), 0.7), (0.95, at_peak("cam2"), 0.9), (1.15, at_peak("cam1"), 0.6)])
flutter = fade(lay(3.4, [(0.0, W["flag"], 0.6), (0.7, at_peak("page1"), 0.6), (1.2, W["flag"], 0.5), (1.9, at_peak("page2"), 0.6), (2.4, W["flag"], 0.4)]), 0.1, 0.5)
fire = fade(seg(W["fire"], 0, 5.6) * 0.6 + seg(W["camp"], 0, 5.6) * 0.8, 0.04, 1.2)
# own whistled tune, F major, bouncy: C D F A  G F D F | C ... walking pace
tune = whistle([(0.0, 0.16, 84), (0.19, 0.16, 86), (0.38, 0.30, 89), (0.76, 0.16, 93), (0.95, 0.30, 91), (1.33, 0.16, 89), (1.52, 0.16, 86), (1.71, 0.30, 89), (2.09, 0.60, 84)])
TILL = np.abs(W["till"]).argmax() / SR                                                                # the ding of the till
S = {"whoosh": fade(seg(W["whoosh"], 0.9, 2.3), 0.15, 0.3), "buzz": lay(0.75, [(0, at_peak("deny"), 1.0), (0.24, pitch(at_peak("deny"), 0.8), 1.0)]), "clock": clockb, "pages": pages, "press": press(), "till": fade(W["till"][int((TILL - 0.55) * SR):], 0.08, 0.3), "steps": steps(2.3), "steps5": steps(3.0, 0.62), "cart": fade(rattle(5.6), 0.2, 0.6),
     "tune": tune, "fwhoosh": W["fwhoosh"], "fire": fire, "bell": firebell(1.9), "box": crash_box, "presscrash": crash_press, "plate": plate, "snow": lay(1.6, [(0, at_peak("sn1"), 1.0), (0.55, at_peak("sn2"), 0.8), (1.0, at_peak("sn1"), 0.6)]), "kids": kids, "burst": burst, "sting": sting, "gavel": gav, "laugh": laugh,
     "clicks": clicks, "wind": fade(seg(W["wind"], 0, 4.4), 0.4, 0.9), "flutter": flutter, "street": fade(seg(W["street"], 2, 9.2), 0.3, 0.6), "page": at_peak("page1"), "wind8": fade(seg(W["wind"], 6, 10), 0.3, 0.5), "poof": fade(nrm(band(at_peak("sn1")[:int(0.28 * SR)], 90, 2600)), 0.004, 0.14)}
for n, x in S.items(): save(f"{sfxd}/{n}.wav", x)

# ---------- cue list: story time (s), sound, extra dB (mix_sfx puts everything 14 dB under full scale, then ducks it under the voice) ----------
g_land = lambda t0, vz, z0, fl: t0 + (vz + math.sqrt(vz * vz + 18 * (z0 - fl))) / 9                           # same fall as fall() in dolfire.py
EV = [(0.12, "whoosh", 5), (1.68, "buzz", 3)]                                                              # S1 magnifier glides, stops; red letters on "wrong"
EV += [(2.32, "clock", 3), (2.36, "pages", 1)]                                                             # S2 clock + calendar pages
EV += [(5.27, "press", 7)]                                                                                  # S3 crank, one squeak per turn
EV += [(8.12, "till", 17)]                                                                                   # S4a the till (bell on the bill drop at 8.7)
EV += [(9.0, "street", -10), (9.1, "steps", 1), (9.0, "cart", -9)]                                         # S4b
EV += [(11.42, "tune", -1), (11.35, "steps5", -3)]                                                           # S5 whistling, walks past the posters
EV += [(15.40, "fwhoosh", 5), (15.46, "fire", 2), (16.55, "bell", 0)]                                     # S6 flames burst at 15.44; the engine arrives in the cut to S7
L = {"A": g_land(17.42, 1.3, 10.36, .20), "B": g_land(17.72, 1.2, 10.36, .19), "C": g_land(18.12, .8, 10.30, .05), "P1": g_land(18.08, 1.6, 10.36, .09), "P2": g_land(18.18, 1.3, 10.34, .09), "S": g_land(18.60, .6, 10.36, .12)}
EV += [(L["A"] - .05, "box", 4), (L["B"] - .05, "box", 1), (L["C"] - .05, "presscrash", 4), (L["P1"] - .05, "plate", 2), (L["S"] - .05, "box", -2)]    # S7 landings
EV += [(20.45, "wind8", -8), (21.0, "snow", 6), (22.62, "kids", 7), (21.03, "poof", 8), (21.45, "poof", 7)]                                       # S8 plates come out of the snow, eyes go wide at 22.6 / 22.9
EV += [(24.12, "burst", 17)]                                                                                 # S9 the door flies open (24.15 to 24.55)
EV += [(29.42, "sting", 0)]                                                                                 # S10 after "dollar", agents look at each other
EV += [(32.02, "laugh", 6), (31.36, "gavel", 10)]                                                           # S11
EV += [(33.42, "clicks", 5)]                                                                                # S12 cameras and lamps swing round
EV += [(35.0, "wind", 0), (35.2, "flutter", 3), (35.95, "page", 3)]                                      # S13 envelope at 35.9
if __name__ == "__main__":
    print({k: round(v, 2) for k, v in L.items()}); ev = f"{out}/events.json"; json.dump([{"t": round(t, 3), "sfx": s, "db": d} for t, s, d in EV], open(ev, "w"))
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", VOICE, "-af", f"apad=whole_dur={END}", "-ar", str(SR), "-ac", "1", f"{out}/voice_long.wav"], check=True)
    subprocess.run([sys.executable, f"{here}/mix_sfx.py", f"{out}/voice_long.wav", ev, f"{out}/voice_sfx.wav", sfxd], check=True)
