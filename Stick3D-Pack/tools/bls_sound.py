#!/usr/bin/env python3
"""usage: <python with numpy, scipy> bls_sound.py <outdir>   -- sound of the blastpipe Short (run from Stick3D-Pack; story seconds, voice 54.06 s, video 55.6 s)
 voice_sfx.wav : the trimmed voiceover + effects through mix_sfx.py (sparse, quiet, ducked under the voice)
 music.wav     : own soft bed (D minor, warming to F major in the sun), nothing to credit
Effects come from earshot (steam chuff, ratchet, rain, wind, fires, garden hose, ...); the steam whistle and the hand radio's crackle are made here.
Every chuff of the green engine is laid where the picture throws a steam puff: four beats to a turn of the driving wheels (same numbers as blender-bg/blsshots.py)."""
import sys, os, json, subprocess, wave, math
import numpy as np
SR = 48000; out = os.path.abspath(sys.argv[1]); os.makedirs(out, exist_ok=True)
here = os.path.dirname(os.path.abspath(__file__)); root = os.path.dirname(here); rng = np.random.default_rng(29)
END = 55.6; ES = os.environ.get("ES", "/tmp/venv/es/bin/earshot"); VOICE = f"{root}/engine/public/blastpipe/voice.wav"
sfxd, esd = f"{out}/sfx", f"{out}/es"; os.makedirs(sfxd, exist_ok=True); os.makedirs(esd, exist_ok=True)
def save(path, x, peak=0.708):
    x = x / max(1e-9, np.abs(x).max()) * peak
    with wave.open(path, "wb") as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((x * 32767).astype("<i2").tobytes())
def load(path): return np.frombuffer(subprocess.check_output(["ffmpeg", "-loglevel", "error", "-i", path, "-f", "f32le", "-ac", "1", "-ar", str(SR), "-"]), "<f4").astype(np.float64)
def lowpass(x, hz): X = np.fft.rfft(x); f = np.fft.rfftfreq(len(x), 1 / SR); return np.fft.irfft(X / (1 + (f / hz) ** 4), len(x))
def highpass(x, hz): return x - lowpass(x, hz)
def band(x, lo, hi): return lowpass(highpass(x, lo), hi)
def env(t, pts): return np.interp(t, [p[0] for p in pts], [p[1] for p in pts])
def nz(n): return rng.standard_normal(n)
def K(d): return np.arange(int(d * SR)) / SR
def fade(x, a=0.02, b=0.05): n = len(x); k = np.ones(n); na, nb = min(n, int(a * SR)), min(n, int(b * SR)); k[:na] = np.linspace(0, 1, na); k[n - nb:] *= np.linspace(1, 0, nb); return x * k
def nrm(x): return x / max(1e-9, np.abs(x).max())
def seg(x, a, b): return x[int(a * SR):int(b * SR)]
def loop(x, n): return np.tile(x, int(np.ceil(n / len(x))))[:n]
T = K(END); N = len(T)
# ---------- earshot sounds (made once into <out>/es) ----------
POOL = {"chuff": ("a steam locomotive chuffing", "steam_engine/chuff"), "chuff2": ("a steam locomotive chuffing", "steam_engine/chuff", 2), "ratchet": ("a socket wrench ratcheting a bolt tight", "ratchet/wrench"), "air": ("a rush of steam", "swell/air"),
        "rain": ("rain falling", "rain/street"), "roof": ("rain on a tin roof", "rain/tin_roof"), "wind": ("high wind on a mountain", "wind/mountain"), "small": ("a crackling campfire", "fire/camp"), "large": ("a large roaring fire", "fire/large"),
        "whoosh": ("a burst of flame whooshing up", "fire/whoosh"), "hose": ("a garden hose spraying", "hose/spray"), "trick": ("water trickling", "stream/trickle"), "clank": ("a steel bar falling", "metal/drop"), "birds": ("birds singing", "forest/morning")}
E_ = {}
for n, (words, sid, *sd) in POOL.items():
    p = f"{esd}/{n}.wav"
    if not os.path.exists(p): subprocess.run([ES, "make", words, "-o", p] + (["--sound", sid] if sid else []) + (["--seed", str(sd[0])] if sd else []), check=True, capture_output=True)
    E_[n] = load(p)
# ---------- chuffs: single beats cut out of the recorded-style engine, laid on the wheel turns of the picture ----------
def beats(x):
    """the strongest single chuffs of a loop, each cut from its onset"""
    e = np.convolve(np.abs(x), np.ones(960) / 960, "same"); d = np.maximum(0, np.diff(e[::240])); on = []
    for i in np.argsort(-d):
        if d[i] < 0.12 * d.max() or len(on) >= 8: break
        if all(abs(i - j) > 0.16 * SR / 240 for j in on): on.append(i)
    return [fade(x[max(0, i * 240 - 700):i * 240 - 700 + int(0.42 * SR)], 0.008, 0.2) for i in sorted(on) if i * 240 + 0.42 * SR < len(x)]
BEATS = [nrm(b) for b in beats(E_["chuff"]) + beats(E_["chuff2"])]
def chuffs(t0, t1, s, r=1.0, bright=1.0, soft=0.0, dur=0.34, tail=0.25):
    """engine passing s(t) metres: one beat every quarter turn of a wheel of radius r"""
    y = np.zeros(int((t1 - t0 + tail) * SR) + SR); ts = np.arange(t0 - 0.3, t1, 0.002); ph = np.floor(np.array([s(t) for t in ts]) / (2 * math.pi * r) * 4); k = 0
    for i in np.nonzero(np.diff(ph) > 0)[0]:
        t = ts[i]
        if t < t0: continue
        gap = 1 / max(1.0, abs((s(t + .02) - s(t - .02)) / .04) / (2 * math.pi * r) * 4); b = BEATS[(k * 5) % len(BEATS)][:int(min(0.42, max(dur * 0.55, gap * 1.6)) * SR)]; n = len(b); q = np.arange(n) / SR; noise = band(nz(n), 180, 2600 * bright) * np.exp(-q * (9 if gap > 0.2 else 16)) * np.minimum(q / 0.012, 1); x = fade(nrm(b) * 0.75 + nrm(noise) * 0.65 + lowpass(nz(n), 120) * np.exp(-q * 14) * 3.0, 0.004, 0.06) * (1.0 if k % 4 == 0 else 0.82) * (1 - soft * 0.5); k += 1
        j = int((t - t0) * SR); y[j:j + n] += x[:len(y) - j]
    return fade(y[:int((t1 - t0 + tail) * SR)], 0.01, tail)
# ---------- made here ----------
def whistle(dur=1.35, f0=(494, 622, 740)):
    """a three-note steam whistle: slightly rough tones in a rush of steam, opening and closing softly"""
    k = K(dur); e = np.clip(k / 0.09, 0, 1) ** 1.5 * np.clip((dur - k) / 0.35, 0, 1); y = np.zeros(len(k)); wob = np.interp(k, np.arange(0, dur + 0.05, 0.03), rng.standard_normal(int(dur / 0.03) + 3)[:len(np.arange(0, dur + 0.05, 0.03))])
    for i, f in enumerate(f0): ph = 2 * np.pi * np.cumsum(f * (0.985 + 0.015 * np.clip(k / 0.16, 0, 1)) * (1 + 0.0016 * wob)) / SR; y += (np.sin(ph) + 0.32 * np.sin(2 * ph + i) + 0.12 * np.sin(3 * ph)) * (1.0, 0.8, 0.65)[i]
    return y * e * (1 + 0.10 * wob) + band(nz(len(k)), 900, 6500) * 0.55 * e
def squelch(dur=0.42, amp=1.0): k = K(dur); g = np.interp(k, np.arange(0, dur + 0.02, 0.012), 0.6 + 0.4 * rng.random(len(np.arange(0, dur + 0.02, 0.012)))); return fade(band(nz(len(k)), 500, 4200) * g * amp, 0.02, 0.03)      # the burst of static when a hand radio opens or closes
def radio_bed(dur): k = K(dur); g = np.interp(k, np.arange(0, dur, 0.035), (rng.random(len(np.arange(0, dur, 0.035))) > 0.45).astype(float)); return band(nz(len(k)), 600, 3600) * (0.25 + 0.75 * g) * np.clip(np.minimum(k / 0.1, (dur - k) / 0.3), 0, 1)
def far(x):
    """the same sound across a valley: softer top, a few echoes from the hills"""
    y = np.zeros(len(x) + int(1.6 * SR)); x = lowpass(x, 3600)
    for d, g in ((0, 1.0), (0.23, 0.35), (0.41, 0.26), (0.72, 0.18), (1.15, 0.10)): j = int(d * SR); y[j:j + len(x)] += x * g
    return y
def rumble(dur): return lowpass(nz(int(dur * SR)), 130) * 1.8 + lowpass(nz(int(dur * SR)), 50) * 2.0 + band(nz(int(dur * SR)), 250, 1400) * 0.3
# ---------- weather of the story: rain and wind from 11.85 to 51.85 except in the sunny yard; under the cab roof the rain drums ----------
rain = loop(E_["rain"], N) * env(T, [(0, .9), (2.75, .9), (2.95, 0), (11.7, 0), (12.3, 1), (22.1, 1), (22.3, .25), (24.0, .25), (24.1, .5), (26.2, .5), (26.4, 1), (30.7, 1), (30.9, .7), (38.05, 1), (38.25, 0), (41.65, 0), (41.85, 1), (46.3, 1), (46.5, .2), (51.7, .15), (52.0, 0), (END, 0)])
roof = lowpass(loop(E_["roof"], N), 2600) * env(T, [(0, 0), (22.1, 0), (22.3, .8), (23.95, .8), (24.1, 0), (46.3, 0), (46.5, .8), (51.6, .7), (51.95, 0), (END, 0)])
wind = loop(E_["wind"], N) * env(T, [(0, .3), (2.8, .3), (3.0, 0), (11.7, 0), (12.6, .8), (22.1, .7), (22.3, 0), (26.2, 0), (26.5, .6), (30.7, .6), (30.9, .2), (36.0, .3), (36.2, .9), (38.05, .9), (38.25, 0), (41.7, 0), (42, .7), (46.3, .7), (46.5, 0), (51.8, 0), (52.2, .25), (END, .2)])
bed = nrm(rain) * 1.0 + nrm(roof) * 0.7 * (np.abs(roof).max() > 0) + nrm(wind) * 0.55
gs = {"S1": lambda t: 560 + 3.2 * t, "S5": lambda t: 60 + 15.0 * (t - 17.15) - 21 - 2.6 * (t - 17.15), "S6": lambda t: 254 + 8.0 * (t - 19.9), "S9": lambda t: 1010 + 7.0 * (t - 30.75), "S10": lambda t: 1289 + 13.0 * (t - 36.05), "S14": lambda t: 1688 + 10.0 * (t - 51.85), "S4": lambda t: 330 + 9.0 * (t - 11.85), "S13": lambda t: 1130 + 8.0 * (t - 46.4), "S8": lambda t: 838 + 26.0 * (t - 26.25) / 4.5 * 0.42}
load_ = {"bed": bed, "ch1": chuffs(0.0, 2.85, gs["S1"], bright=1.2), "whistle": whistle(), "whistle_far": far(whistle(1.6)), "ratchet": E_["ratchet"], "clank": fade(E_["clank"][:int(0.9 * SR)], 0.002, 0.3), "idle_ch": chuffs(7.6, 11.85, lambda t: 1.7 * t, soft=0.6),
         "ch4": lowpass(fade(seg(E_["chuff"], 0, 5.3), 0.3, 0.5), 6000), "ch5": chuffs(17.15, 19.9, gs["S5"], soft=0.2), "ch6": chuffs(19.9, 22.2, gs["S6"], bright=0.9), "ch8": lowpass(fade(seg(E_["chuff2"], 0, 4.5), 0.2, 0.8), 6000), "ch9": chuffs(30.75, 36.05, gs["S9"], bright=1.1), "ch10": chuffs(36.05, 38.15, gs["S10"], bright=1.2),
         "ch13": lowpass(chuffs(46.4, 51.85, gs["S13"], soft=0.4), 900), "ch14": chuffs(51.85, 55.6, gs["S14"], soft=0.3), "rum": fade(rumble(10.4), 0.8, 0.8), "rum2": fade(rumble(5.4), 0.3, 0.4), "sigh": E_["air"], "small": fade(seg(E_["small"], 0, 6.8), 0.2, 0.6), "large": fade(seg(E_["large"], 0, 4.2), 0.5, 0.5), "large_in": lowpass(fade(seg(E_["large"], 3, 8.6), 0.3, 0.5), 1800), "whoosh": E_["whoosh"],
         "trick": fade(loop(E_["trick"], int(1.0 * SR)), 0.05, 0.3), "hose": fade(seg(E_["hose"], 0.3, 3.4), 0.12, 0.25), "birds": fade(seg(E_["birds"], 6, 9.7), 0.2, 0.4), "sq": squelch(), "sq_s": squelch(0.24), "radio": radio_bed(3.6), "radio_l": radio_bed(4.2)}
for nm, x in load_.items(): save(f"{sfxd}/{nm}.wav", x)
# ---------- cue list: story time (s), extra dB (mix_sfx puts everything 14 dB under the voice, then ducks it) ----------
EV = [(0.0, "bed", -3), (0.0, "ch1", 0), (0.25, "whistle", -4)]                                                     # S1 rain, tight chuffs, whistle
EV += [(3.3, "clank", -5), (3.95, "ratchet", -3), (6.35, "clank", -7)]                                              # S2 the nozzle is bolted tight
EV += [(7.6, "idle_ch", -8)]                                                                                        # S3 both engines simmer
EV += [(11.9, "ch4", -9), (12.2, "whistle_far", -10), (11.9, "rum", -11)]                                           # S4 the race from above
EV += [(17.15, "ch5", -5), (19.9, "ch6", -2)]                                                                       # S5, S6a hard work on the climb
EV += [(22.45, "sigh", -5), (22.3, "small", -9)]                                                                    # S6b the pressure falls
EV += [(24.0, "small", -3), (26.25, "ch8", -9), (28.2, "sigh", -9)]                                                 # S7, S8 a weak sputtering fire, he crawls aside
EV += [(30.75, "ch9", -1), (33.95, "whoosh", -3), (33.6, "large", -2)]                                              # S9 the blast, the fire roars
EV += [(36.05, "ch10", 0), (36.3, "whistle", -7), (35.6, "rum2", -9)]                                               # S10 over the top
EV += [(38.15, "birds", -10), (38.15, "trick", -5), (38.6, "hose", -2)]                                             # S11 a trickle, then a hard jet
EV += [(41.85, "sq", -3), (41.95, "radio", -9), (45.75, "sq_s", -6)]                                                # S12 the rival barks into the radio
EV += [(46.4, "ch13", -8), (46.5, "large_in", -9), (46.75, "sq", -5), (46.9, "radio_l", -13), (51.3, "sq_s", -8)]   # S13 inside the green cab
EV += [(51.85, "ch14", -7), (52.0, "birds", -12), (54.15, "whistle_far", -6)]                                       # S14 sun, whistle down the valley
if __name__ == "__main__":
    ev = f"{out}/events.json"; json.dump([{"t": t, "sfx": s, "db": d} for t, s, d in EV], open(ev, "w"))
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", VOICE, "-af", f"apad=whole_dur={END}", "-ar", str(SR), "-ac", "1", f"{out}/voice_long.wav"], check=True)
    subprocess.run([sys.executable, f"{here}/mix_sfx.py", f"{out}/voice_long.wav", ev, f"{out}/voice_sfx.wav", sfxd], check=True)
    # ---------- music: a soft, slightly curious bed. Dm Bb F C, pad + felt pluck + a low pulse that follows the climb; the last eight seconds rest on F major ----------
    BPM = 72; beat = 60 / BPM; bar = 4 * beat; MT = K(END + 1); nf = lambda m: 440.0 * 2 ** ((m - 69) / 12); pad, pl, lo = (np.zeros(len(MT)) for _ in range(3)); CHD = [(50, (0, 3, 7, 10)), (46, (0, 4, 7, 11)), (53, (0, 4, 7)), (48, (0, 4, 7))]
    def put(dst, y, t0):
        j = int(t0 * SR); y = y[-j:] if j < 0 else y; j = max(0, j); n = min(len(y), len(dst) - j)
        if n > 0: dst[j:j + n] += y[:n]
    def pad_note(f, d, amp): k = np.arange(int(d * SR)) / SR; e = np.clip(k / 1.2, 0, 1) * np.clip((d - k) / 1.4, 0, 1); return (sum(np.sin(2 * np.pi * f * (1 + dt) * k + ph) * a for dt, ph, a in ((0, 0, 1.0), (0.0035, 1.3, 0.6), (-0.003, 2.4, 0.6))) + 0.35 * np.sin(4 * np.pi * f * k)) * e * amp
    def pluck(f, amp): k = np.arange(int(2.0 * SR)) / SR; return (np.sin(2 * np.pi * f * k) + 0.45 * np.sin(4 * np.pi * f * k) * np.exp(-k * 3) + 0.2 * np.sin(6 * np.pi * f * k) * np.exp(-k * 6)) * np.exp(-k * 2.6) * np.minimum(k / 0.004, 1) * amp
    for b in range(int((END + 1) / bar) + 2):
        t0 = b * bar; rt, iv = CHD[b % 4] if t0 < 47.5 else (53, (0, 4, 7))
        for i in iv: put(pad, pad_note(nf(rt + i), bar + 0.8, 0.2), t0 - 0.2)
        put(pad, pad_note(nf(rt - 12), bar + 0.8, 0.28), t0 - 0.2)
        for j, i in enumerate((0, 7, 12, 7, 15 if iv[1] == 3 else 16, 12, 7, 12)):
            if (b * 3 + j) % 4 != 1 or j == 0: put(pl, pluck(nf(rt + 12 + i), 0.15 * (1.0 if j % 2 == 0 else 0.7)), t0 + j * beat / 2)
        for j in range(8): k = np.arange(int(0.3 * SR)) / SR; put(lo, np.sin(2 * np.pi * nf(rt - 12) * k) * np.exp(-k * 12) * np.minimum(k / 0.006, 1) * 0.5, t0 + j * beat / 2)
    m = lowpass(pad, 1700) * 0.7 + pl * 0.9 + lo * env(MT, [(0, 0), (11.8, 0), (13, .5), (20, .8), (24, .5), (31, .9), (38, 1), (38.3, 0), (END + 1, 0)]); m = m * env(MT, [(0, .6), (3, .9), (22, 1), (26, .7), (31, 1), (38.1, 1), (38.4, .6), (46, .7), (52, 1), (END - 1.2, 1), (END, 0), (END + 1, 0)]); m = m / np.abs(m).max() * 0.5; st = np.stack([m, np.concatenate([np.zeros(576), m[:-576]])], 1)
    with wave.open(f"{out}/music_raw.wav", "wb") as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((st * 32767).astype("<i2").tobytes())
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", f"{out}/music_raw.wav", "-af", "loudnorm=I=-20:TP=-2:LRA=14,aformat=sample_rates=48000:channel_layouts=stereo", f"{out}/music.wav"], check=True); print("ok", out)
