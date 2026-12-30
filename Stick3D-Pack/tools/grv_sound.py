#!/usr/bin/env python3
"""usage: grv_sound.py <outdir>   -- sound of the gravel-vs-concrete railroad Short (run from Stick3D-Pack; story seconds, voice 55.98 s, video 57.5 s)
 voice_sfx.wav : the trimmed voiceover + effects through mix_sfx.py (sparse, quiet, ducked under the voice)
 music.wav     : own soft ambient bed (Am F C G, pad + felt pluck), no credit line needed
Effects: earshot (ES=/tmp/venv/es/bin/earshot; recorded-style rain, thunder, train pass + horn, tractor idle, jackhammer, gravel steps, metal drop) and numpy for the rest
(stones pouring, concrete crack, wheel hammer, steel squeal, radio squelch, trickle). Every sound is checked with earshot's listening tools before the final mix (see FX notes in 02-videos/gravel/SOUND.md)."""
import sys, os, json, subprocess, wave
import numpy as np
SR = 48000; out = os.path.abspath(sys.argv[1]); os.makedirs(out, exist_ok=True)
here = os.path.dirname(os.path.abspath(__file__)); root = os.path.dirname(here); rng = np.random.default_rng(57)
END = 57.5; ES = os.environ.get("ES", "/tmp/venv/es/bin/earshot"); VOICE = f"{root}/engine/public/gravel/voice.wav"
sfxd = f"{out}/sfx"; esd = f"{out}/es"; os.makedirs(sfxd, exist_ok=True); os.makedirs(esd, exist_ok=True)
def save(path, x, peak=0.708):
    x = x / max(1e-9, np.abs(x).max()) * peak
    with wave.open(path, "wb") as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((x * 32767).astype("<i2").tobytes())
def load(path):
    raw = subprocess.check_output(["ffmpeg", "-loglevel", "error", "-i", path, "-f", "f32le", "-ac", "1", "-ar", str(SR), "-"]); return np.frombuffer(raw, "<f4").astype(np.float64)
def lowpass(x, hz): X = np.fft.rfft(x); f = np.fft.rfftfreq(len(x), 1 / SR); return np.fft.irfft(X / (1 + (f / hz) ** 4), len(x))
def highpass(x, hz): return x - lowpass(x, hz)
def band(x, lo, hi): return lowpass(highpass(x, lo), hi)
def env(t, pts): return np.interp(t, [p[0] for p in pts], [p[1] for p in pts])
def nz(n): return rng.standard_normal(n)
def K(d): return np.arange(int(d * SR)) / SR
def fade(x, a=0.02, b=0.05): n = len(x); k = np.ones(n); na, nb = int(a * SR), int(b * SR); k[:na] = np.linspace(0, 1, na); k[n - nb:] = np.linspace(1, 0, nb); return x * k
T = K(END); N = len(T)

# ---------- earshot sounds (made once into <out>/es) ----------
POOL = {"rain_street": ("rain falling on a street, 30 seconds", "rain/street", 30), "rain_roof": ("rain on a tin roof, 30 seconds", "rain/tin_roof", 30), "th_crack": ("close thunder", "thunder/crack", 0),
        "th_roll": ("distant thunder", "thunder/roll", 0), "idle": ("diesel tractor chugging", "tractor/idle", 0), "tamper": ("jackhammer pounding", "jackhammer/burst", 0), "pebbles": ("footsteps on gravel", "step/pebbles", 0),
        "mdrop": ("a steel bar falling", "metal/drop", 0), "pass": ("train passing close by", "train/pass", 0), "horn": ("train horn", "train/horn", 0),
        "whip": ("a crack", "whip/crack", 0), "hdrop": ("a hammer falling on concrete", "hammer/drop", 0), "sub": ("metro train braking", "subway/arrive", 0), "gate": ("a metal gate slamming", "gate/metal", 0),
        "p1": ("train passing close by", "train/pass", 0, 1), "p2": ("train passing close by", "train/pass", 0, 2), "p3": ("train passing close by", "train/pass", 0, 3), "trick": ("water trickling", "stream/trickle", 4)}
ESW = {}
for n, (words, sid, dur, *sd) in POOL.items():
    p = f"{esd}/{n}.wav"
    if not os.path.exists(p): subprocess.run([ES, "make", words, "--sound", sid, "-o", p] + (["--dur", str(dur)] if dur else []) + (["--seed", str(sd[0])] if sd else []), check=True, capture_output=True)
    ESW[n] = load(p)

# ---------- numpy sounds ----------
def rumble(dur, tp=None, w=1.4):                               # steady heavy train: low roar + wheel rasp, swelling to tp
    k = K(dur); a = np.ones(len(k)) if tp is None else 1 / (1 + ((k - tp) / w) ** 2) ** 0.8
    return (lowpass(nz(len(k)), 140) * 1.8 + lowpass(nz(len(k)), 55) * 2.0 + band(nz(len(k)), 250, 1500) * 0.45) * a
def clacks(dur, rate, jit=0.3):                                # rail-joint clacks
    y = np.zeros(int(dur * SR))
    for i in range(int(dur * rate)):
        j = int((i / rate + jit * rng.random() / rate) * SR); c = band(nz(int(0.035 * SR)), 800, 5000) * np.exp(-np.arange(int(0.035 * SR)) / SR * 140) * (0.4 + 0.4 * rng.random())
        if j + len(c) < len(y): y[j:j + len(c)] += c
    return y
def pour(dur=2.4):                                             # stones pouring out of a barrow: dense clicks and rattle, swelling then thinning
    k = K(dur); y = np.zeros(len(k)); dens = env(k, [(0, 0), (0.25, 0.5), (0.8, 1.0), (1.5, 0.7), (2.1, 0.2), (dur, 0)])
    for i in range(int(dur * 520)):
        t0 = rng.random() * dur
        if rng.random() > dens[min(len(k) - 1, int(t0 * SR))]: continue
        f = rng.uniform(900, 4200); n = int(rng.uniform(0.004, 0.02) * SR); c = band(nz(n), f * 0.6, f * 1.5) * np.exp(-np.arange(n) / SR * rng.uniform(180, 500)) * rng.uniform(0.2, 1.0); j = int(t0 * SR)
        if j + n < len(y): y[j:j + n] += c
    return y + band(nz(len(k)), 120, 700) * 0.12 * dens + lowpass(nz(len(k)), 90) * 0.06 * dens
def crack(big=True):                                           # concrete sleeper splitting: sharp crack, body tock, running cracks, debris
    d = 1.6 if big else 0.5; k = K(d); y = band(nz(len(k)), 1200, 9000) * np.exp(-k * 70) * 1.2 + np.sin(2 * np.pi * np.cumsum(170 - 100 * np.minimum(k * 12, 1)) / SR) * np.exp(-k * 14) * 0.9
    y += lowpass(nz(len(k)), 120) * np.exp(-k * 7) * (1.4 if big else 0.5)
    for i in range(14 if big else 3):
        j = int(rng.uniform(0.02, 0.5 if big else 0.2) * SR); n = int(rng.uniform(0.004, 0.02) * SR); c = band(nz(n), 700, 4500) * np.exp(-np.arange(n) / SR * 160) * rng.uniform(0.15, 0.6) * (0.6 if big else 1)
        y[j:j + n] += c
    if big:
        for i in range(26):
            j = int(rng.uniform(0.25, 1.4) * SR); n = int(0.012 * SR); y[j:j + n] += band(nz(n), 1500, 6500) * np.exp(-np.arange(n) / SR * 220) * rng.uniform(0.05, 0.2)
    return y
def steel_hit(f=1.0):                                          # a heavy wheel set hitting the rail: thud + ring
    k = K(0.7); return (np.sin(2 * np.pi * np.cumsum(85 * f + 90 * np.exp(-k * 22)) / SR) * np.exp(-k * 7) + 0.5 * np.sin(2 * np.pi * 430 * f * k) * np.exp(-k * 16) + 0.35 * np.sin(2 * np.pi * 1130 * f * k) * np.exp(-k * 26)
                        + 0.5 * band(nz(len(k)), 500, 4000) * np.exp(-k * 90))
def steel_squeal(dur=2.6):                                     # steel brakes biting hard: squealing pitch falling as the train slows + grinding
    k = K(dur); f = 2700 * (1 - 0.5 * (k / dur) ** 0.8) + 200 * np.sin(2 * np.pi * 8 * k); ph = np.cumsum(f) / SR
    sq = (2 * (ph % 1) - 1) * 0.45 + np.sin(2 * np.pi * ph * 2) * 0.35; e = np.clip(k / 0.06, 0, 1) * np.clip((dur - k) / 0.9, 0, 1) ** 0.8 * (0.65 + 0.35 * np.sin(2 * np.pi * 11 * k + 1.0) ** 2)
    return band(sq, 900, 6000) * e + 0.7 * band(nz(len(k)), 300, 4000) * e + 0.8 * lowpass(nz(len(k)), 180) * e
def clunk(f=1.0): k = K(0.35); return np.sin(2 * np.pi * 120 * f * k) * np.exp(-k * 28) + 0.6 * np.sin(2 * np.pi * 340 * f * k) * np.exp(-k * 40) + 0.5 * band(nz(len(k)), 600, 3500) * np.exp(-k * 120)
def squelch(dur=0.3, tail=True): k = K(dur); return band(nz(len(k)), 700, 3800) * np.exp(-k * (14 if tail else 40)) * 0.9 + np.sin(2 * np.pi * 1000 * k) * np.exp(-k * 90) * 0.5
def radio_bed(dur):                                            # crackling static, gated at random
    k = K(dur); g = np.interp(k, np.arange(0, dur, 0.035), (rng.random(int(dur / 0.035) + 1) > 0.45).astype(float)); return band(nz(len(k)), 600, 3600) * (0.25 + 0.75 * g) * np.clip(np.minimum(k / 0.1, (dur - k) / 0.3), 0, 1)
def trickle(dur):                                              # water running off through gravel: tiny droplets and a soft hiss
    k = K(dur); y = band(nz(len(k)), 2500, 7000) * 0.08
    for i in range(int(dur * 60)):
        j = int(rng.random() * (len(k) - 2000)); f = rng.uniform(1800, 3600); n = int(0.03 * SR); kk = np.arange(n) / SR; y[j:j + n] += np.sin(2 * np.pi * (f + 900 * kk * 30) * kk) * np.exp(-kk * 90) * rng.uniform(0.1, 0.5)
    return y * np.clip(np.minimum(k / 0.4, (dur - k) / 0.6), 0, 1)
def engine_hum(dur): k = K(dur); return (np.sin(2 * np.pi * 52 * k) + 0.6 * np.sin(2 * np.pi * 104 * k + 1) + 0.25 * np.sin(2 * np.pi * 156 * k)) * (1 + 0.15 * np.sin(2 * np.pi * 6.2 * k)) + 0.5 * lowpass(nz(len(k)), 220)
def wind(dur): return lowpass(nz(int(dur * SR)), 420) * 0.8
def seg(x, a, b): return x[int(a * SR):int(b * SR)]

# ---------- beds: rain and wind follow the weather of the story (dry day shots 2-4, a stormy night, the cab, a clearing dawn) ----------
def loop(x, n): return np.tile(x, int(np.ceil(n / len(x))))[:n]
ext = loop(ESW["rain_street"], N); roof = loop(ESW["rain_roof"], N)
lvl_ext = env(T, [(0, 0), (0.3, 1.0), (1.9, 1.0), (2.05, 0), (13.5, 0), (14.4, 1.0), (28.5, 1.0), (30.0, 1.7), (32.0, 1.7), (32.1, 0.3), (33.4, 0.3), (33.6, 1.0), (38.0, 0.9), (41.0, 0.5), (44.0, 0.5), (44.3, 1.0), (47.9, 1.0), (48.2, 0.0), (END, 0)])
lvl_roof = env(T, [(0, 0), (32.0, 0), (32.1, 1.0), (33.4, 1.0), (33.6, 0), (48.0, 0), (48.2, 1.0), (52.5, 0.8), (54.3, 0.0), (END, 0)])
rain = ext * lvl_ext * 1.0 + lowpass(roof, 2500) * lvl_roof * 1.2
wnd = wind(END) * env(T, [(0, 0.3), (1.9, 0.3), (2.0, 0.0), (13.8, 0.0), (14.6, 0.6), (47.9, 0.6), (48.1, 0.0), (53.6, 0.0), (54.6, 0.4), (END, 0.25)]) * 0.5
bed = rain * 1.0 + wnd

def mixn(*xs):
    n = max(len(x) for x in xs); y = np.zeros(n)
    for x in xs: y[:len(x)] += x
    return y
def nrm(x): return x / max(1e-9, np.abs(x).max())
HIT = mixn(nrm(ESW["mdrop"][:int(0.9 * SR)]) * 0.9, nrm(steel_hit(1.0)) * 0.6); HIT_L = mixn(nrm(ESW["mdrop"][:int(0.9 * SR)]) * 0.9, nrm(steel_hit(0.8)) * 0.7)
CRACK = mixn(nrm(ESW["hdrop"]) * 0.9, nrm(ESW["whip"][:int(0.8 * SR)]) * 0.55, nrm(crack(True)) * 0.55); CRACK_S = mixn(nrm(ESW["hdrop"][:int(0.7 * SR)]) * 0.8, nrm(ESW["whip"][:int(0.5 * SR)]) * 0.3)
SQUEAL = fade(mixn(nrm(steel_squeal(2.8)) * 0.8, nrm(seg(ESW["sub"], 2.2, 5.6)) * 0.75), 0.02, 0.8); CLUNK = fade(nrm(ESW["gate"][:int(0.8 * SR)]), 0.002, 0.2)
PASS1, PASS2, PASS3 = ESW["p1"], ESW["p2"], ESW["p3"]
load_ = {"bed": bed, "horn": fade(ESW["horn"][:int(2.2 * SR)], 0.01, 0.5), "horn_s": fade(ESW["horn"][:int(1.0 * SR)], 0.01, 0.3), "th_crack": ESW["th_crack"], "th_roll": ESW["th_roll"], "pass": ESW["pass"],
         "pass_far": lowpass(ESW["pass"], 900), "idle": fade(seg(ESW["idle"], 0, 4.6), 0.4, 1.8), "tamper": fade(seg(ESW["tamper"], 0, 1.8), 0.02, 0.6), "pebbles": ESW["pebbles"], "mdrop": ESW["mdrop"],
         "rum_a": fade(rumble(2.2, 2.0, 0.9) + clacks(2.2, 9) * 0.5, 0.3, 0.05), "rum_b": fade(rumble(7.2, 1.6, 2.6), 0.6, 1.0), "rum_c": fade(rumble(5.0, 2.6, 1.6), 0.8, 1.0), "rum_d": fade(rumble(4.6, 1.4, 1.4), 0.6, 1.2),
         "rum_e": fade(rumble(3.9, 1.8, 1.5), 0.6, 0.8), "rum_f": fade(rumble(3.8, 1.2, 1.5), 0.8, 1.2), "ground": fade(np.sin(2 * np.pi * 36 * K(3.2)) * np.sin(np.pi * K(3.2) / 3.2) ** 2 + 0.3 * lowpass(nz(int(3.2 * SR)), 70), 0.2, 0.2),
         "pour": fade(pour(), 0.02, 0.3), "crack": CRACK, "crack_s": CRACK_S, "hit": HIT, "hit_l": HIT_L, "squeal": SQUEAL, "clunk": CLUNK, "pass1": PASS1, "pass2": PASS2, "pass3": PASS3, "pass3_far": lowpass(PASS3, 700), "sq": squelch(), "sq_s": squelch(0.2, False),
         "radio": radio_bed(3.2), "radio_l": radio_bed(3.4), "trickle": fade(ESW["trick"], 0.3, 0.5), "hum": fade(engine_hum(5.6), 0.6, 0.8)}
for nm, x in load_.items(): save(f"{sfxd}/{nm}.wav", x)

# ---------- cue list: story time (s) of the sound's own start, extra dB (mix_sfx puts everything 14 dB under the voice, then ducks it) ----------
EV = [(0.0, "bed", -2)]
EV += [(0.0, "rum_a", -2), (0.3, "horn", -3)]                                              # S1: the dark green train charges at the camera (cut at 1.95), horn
EV += [(3.3, "idle", -3)]                                                                  # S3: the mixer truck idles, then drives away when waved off
EV += [(6.9, "pour", 0)]                                                                   # S3: granite stones pour from the barrow between the ties
EV += [(13.2, "pass1", -2), (13.9, "rum_b", -9), (14.6, "horn_s", -9), (15.55, "th_crack", -6), (16.2, "th_roll", -8)]    # S5: two trains side by side in a storm, lightning at 15.57, 16.25
EV += [(18.4, "pass2", -4), (19.55, "th_roll", -9)]                                                             # S6: lightning at 19.4, the express pulls ahead
EV += [(20.5, "pass", -1), (22.6, "rum_e", -10)]                                            # S7: the express thunders by the low camera (peak 22.6)
EV += [(23.1, "th_crack", -7)]                                                             # lightning at 22.9
EV += [(24.75 - 0.05, "hit", -4), (25.35 - 0.05, "hit_l", -5), (25.95 - 0.05, "hit", -5), (26.55 - 0.05, "hit_l", -5), (27.15 - 0.05, "hit", -4), (27.75 - 0.05, "hit_l", -3)]   # S8: wheels hammer the concrete line
EV += [(27.52, "crack_s", -2), (27.96, "crack", 0)]                                        # S8: the sleeper cracks (main landing 27.99)
EV += [(28.8, "ground", -8), (29.4, "rum_d", -11), (30.3, "pass3_far", -5)]                                          # S9a: ground shakes, mud, the express approaches in the rain
EV += [(32.33, "clunk", 0), (32.38, "mdrop", -9), (32.96, "squeal", 0), (33.04, "rum_f", -8)]   # S9b: he slams the brake lever, steel squeals
EV += [(34.9, "trickle", -1), (34.0, "pass_far", -5), (36.8, "trickle", -3)]               # S10: our train rolls over, water drains away through the stones
EV += [(39.9, "pebbles", -10), (40.3, "hit_l", -10)]                                       # S11a: the stones lock under the wheel
EV += [(42.55, "tamper", -9)]                                                              # S11b: the crew jacks the rail level
EV += [(45.9, "th_roll", -9), (46.05, "sq", -2), (46.15, "radio", -8), (47.45, "sq_s", -5), (47.25, "th_crack", -9)]   # S12: the rival barks into his radio, lightning at 45.6, 47.0
EV += [(48.1, "hum", -5), (49.6, "sq", -3), (49.7, "radio_l", -10), (52.85, "sq_s", -6)]  # S13: inside the green cab, the engineer grins into the radio
EV += [(54.1, "horn", -8), (53.4, "pass1", -9), (54.0, "rum_c", -12)]                                            # S14: sunrise, the train crosses the bridge
ev = f"{out}/events.json"; json.dump([{"t": t, "sfx": s, "db": d} for t, s, d in EV], open(ev, "w"))
subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", VOICE, "-af", f"apad=whole_dur={END}", "-ar", str(SR), "-ac", "1", f"{out}/voice_long.wav"], check=True)
subprocess.run([sys.executable, f"{here}/mix_sfx.py", f"{out}/voice_long.wav", ev, f"{out}/voice_sfx.wav", sfxd], check=True)

# ---------- the music: soft ambient bed in A minor (Am F C G), warming into C major for the sunrise; felt-piano pluck over a slow pad. Own work, nothing to credit. ----------
BPM = 66; beat = 60 / BPM; bar = 4 * beat; MT = K(END + 1)
def nf(m): return 440.0 * 2 ** ((m - 69) / 12)
CH = [(57, (0, 3, 7)), (53, (0, 4, 7)), (48, (0, 4, 7)), (55, (0, 4, 7))]            # Am F C G (root midi, intervals)
pad = np.zeros(len(MT)); pl = np.zeros(len(MT))
def pad_note(f, t0, d, amp):
    k = np.arange(int(d * SR)) / SR; e = np.clip(k / 1.4, 0, 1) * np.clip((d - k) / 1.6, 0, 1); y = sum(np.sin(2 * np.pi * f * (1 + dt) * k + ph) * a for dt, ph, a in ((0, 0, 1.0), (0.0035, 1.3, 0.6), (-0.003, 2.4, 0.6)))
    y = (y + 0.4 * np.sin(2 * np.pi * f * 2 * k)) * e * amp; j = int(t0 * SR)
    if j < 0: y = y[-j:]; j = 0
    n = min(len(y), len(pad) - j)
    if n > 0: pad[j:j + n] += y[:n]
def pluck(f, t0, amp):
    k = np.arange(int(2.2 * SR)) / SR; y = (np.sin(2 * np.pi * f * k) + 0.45 * np.sin(2 * np.pi * f * 2 * k) * np.exp(-k * 3) + 0.2 * np.sin(2 * np.pi * f * 3 * k) * np.exp(-k * 6)) * np.exp(-k * 2.4) * np.minimum(k / 0.004, 1) * amp
    j = int(t0 * SR); n = min(len(y), len(pl) - j)
    if n > 0: pl[j:j + n] += y[:n]
nbar = int((END + 1) / bar) + 2
for b in range(nbar):
    t0 = b * bar; root, iv = CH[b % 4]
    if t0 >= 53.0: root, iv = 48, (0, 4, 7)                                                   # the finale settles on C major
    for i in iv: pad_note(nf(root + i), t0 - 0.2, bar + 0.8, 0.22)
    pad_note(nf(root - 12), t0 - 0.2, bar + 0.8, 0.3)
    for j, i in enumerate((0, 7, 12, 7, 16, 12, 7, 12)):                                      # a plain figure, eighth notes, very light
        if (b + j) % 3 != 2 or j in (0, 4): pluck(nf(root + 12 + i), t0 + j * beat / 2, 0.16 * (1.0 if j % 2 == 0 else 0.7))
mus = lowpass(pad, 1800) * 0.7 + pl * 0.9
swell = env(MT, [(0, 0.5), (3, 0.9), (13.5, 0.9), (14.5, 1.0), (28.8, 1.1), (32.0, 0.6), (37.0, 0.9), (44.0, 0.8), (48.0, 0.6), (53.2, 1.0), (56.0, 1.0), (END + 1, 0.0)])
mus = mus * swell; mus = mus / np.abs(mus).max() * 0.5
st = np.stack([mus, np.concatenate([np.zeros(int(0.012 * SR)), mus[:-int(0.012 * SR)]])], 1)
with wave.open(f"{out}/music_raw.wav", "wb") as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((st * 32767).astype("<i2").tobytes())
subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", f"{out}/music_raw.wav", "-af", "loudnorm=I=-20:TP=-2:LRA=14,aformat=sample_rates=48000:channel_layouts=stereo", f"{out}/music.wav"], check=True)
print("ok", out)
