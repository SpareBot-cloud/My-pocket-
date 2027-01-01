#!/usr/bin/env python3
"""usage: air_sound.py <outdir>   -- sound of the invisible airport Short (story seconds, voice 42.01 s, video 43.6 s)
 voice_sfx.wav : trimmed voiceover + effects through mix_sfx.py (sparse, quiet, ducked under the voice)
 music.wav     : the quiet music bed, cut silent for shot 7 ("total silence" in the visual plan)
Effects: earshot (ES=/tmp/venv/es/bin/earshot) and numpy for what it lacks (money counter, roller belt, sad trombone).
Listening notes: 02-videos/airport/SOUND.md."""
import sys, os, json, math, subprocess, wave
import numpy as np
SR = 48000; out = os.path.abspath(sys.argv[1]); here = os.path.dirname(os.path.abspath(__file__)); root = os.path.dirname(here); rng = np.random.default_rng(242)
END = 43.6; ES = os.environ.get("ES", "/tmp/venv/es/bin/earshot"); VOICE = f"{root}/engine/public/airport/voice.wav"; sfxd = f"{out}/sfx"; esd = f"{out}/es"; os.makedirs(sfxd, exist_ok=True); os.makedirs(esd, exist_ok=True)
def save(path, x, peak=0.708):
    x = x / max(1e-9, np.abs(x).max()) * peak
    with wave.open(path, "wb") as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((x * 32767).astype("<i2").tobytes())
def load(p): return np.frombuffer(subprocess.check_output(["ffmpeg", "-loglevel", "error", "-i", p, "-f", "f32le", "-ac", "1", "-ar", str(SR), "-"]), "<f4").astype(np.float64)
def lowpass(x, hz): X = np.fft.rfft(x); f = np.fft.rfftfreq(len(x), 1 / SR); return np.fft.irfft(X / (1 + (f / hz) ** 4), len(x))
def band(x, lo, hi): y = x - lowpass(x, lo); return lowpass(y, hi)
def K_(d): return np.arange(int(d * SR)) / SR
def nz(n): return rng.standard_normal(n)
def nrm(x): return x / max(1e-9, np.abs(x).max())
def fade(x, a=0.01, b=0.05): x = x.copy(); na, nb = max(1, int(a * SR)), max(1, int(b * SR)); x[:na] *= np.linspace(0, 1, na); x[-nb:] *= np.linspace(1, 0, nb); return x
def seg(x, a, b): return x[int(a * SR):int(b * SR)]
def pitch(x, k): n = int(len(x) / k); return np.interp(np.arange(n) * k, np.arange(len(x)), x)             # k > 1: higher and shorter (children)
def lay(dur, items):                                                                                     # [(t, sound, gain)] on one strip
    y = np.zeros(int(dur * SR))
    for t, x, g in items: j = int(t * SR); m = min(len(x), len(y) - j); y[j:j + m] += x[:m] * g
    return y

POOL = {"spark": ("sparkle/magic", 0), "burst": ("sparkle/burst", 0), "cast": ("magic/cast", 0), "pop": ("pop/mouth", 0), "cork": ("cork/pop", 0), "soft": ("pop/soft", 0), "ball": ("balloon/burst", 0), "odraw": ("open/drawer", 0), "fb": ("step/floorboard", 0), "sw": ("step/wood", 0), "close": ("book/close", 0), "place": ("book/place", 0), "pcar": ("pass/car", 0), "pcar2": ("pass/car", 2), "honk": ("car_horn/honk", 0), "windo": ("wind/open", 0), "windt": ("wind/trees", 0), "bag": ("bag/drop", 0), "bag2": ("bag/drop", 2), "page1": ("page/turn", 0), "page2": ("page/turn", 3), "chair": ("office_chair/roll", 0),
        "latch": ("lock/latch", 0), "badge": ("tick/metal", 0), "pball": ("paper/ball", 0), "drawer": ("drawer/slide", 0), "toast": ("toaster/pop", 0), "shuf": ("cards/shuffle", 0), "ding": ("elevator/ding", 0), "st1": ("step/concrete", 0), "st2": ("step/concrete", 2), "drum": ("timpani/hit", 0), "bdrum": ("bass_drum/orchestral", 0),
        "creak": ("floor/creak", 0), "bed": ("door/creak", 0), "whoosh": ("whoosh/long", 0), "waves": ("waves/sand", 0), "run1": ("step/stone", 0), "run2": ("step/stone", 3), "gate": ("gate/metal", 0), "mdrop": ("metal/drop", 0), "coin": ("coin/drop", 0), "flag": ("cloth/flag", 0), "flag2": ("cloth/flag", 2), "book": ("book/place", 0), "book2": ("book/place", 2), "book3": ("book/shut", 0)}
W = {}
for n, (sid, sd) in POOL.items():
    p = f"{esd}/{n}.wav"
    if not os.path.exists(p): subprocess.run([ES, "make", sid.replace("/", " "), "--sound", sid, "-o", p] + (["--seed", str(sd)] if sd else []), check=True, capture_output=True)
    W[n] = nrm(load(p))
def at_peak(n):                                                                                         # the sound cut so that its loudest moment sits 0.05 s after the start
    x = W[n]; j = max(0, int(np.abs(x).argmax()) - int(0.05 * SR)); return fade(x[j:], 0.008, 0.08)

def room(y, wet=0.12, t60=0.25): n = int(t60 * 2 * SR); ir = nz(n) * np.exp(-np.arange(n) / SR * 6.9 / t60); ir = lowpass(ir, 5000); L = len(y) + n; w = np.fft.irfft(np.fft.rfft(y, L) * np.fft.rfft(ir, L), L); return np.concatenate([y, np.zeros(n)]) + nrm(w) * wet * np.abs(y).max()
def trombone(ms=(58, 57, 56, 55), d=0.30):
    """sad trombone: four sinking notes, the last one long with a wide shake (own synthesis)"""
    y = []
    for i, m in enumerate(ms):
        last = i == len(ms) - 1; L = d * (3.0 if last else 1.0); k = K_(L); f = 440 * 2 ** ((m - 12 - 69) / 12) * (1 + (0.022 if last else 0.004) * np.sin(2 * np.pi * 5.2 * k) * np.clip(k / 0.15, 0, 1)) * (1 - 0.035 * np.clip((0.06 - k) / 0.06, 0, 1)); ph = 2 * np.pi * np.cumsum(f) / SR
        wah = (0.5 - 0.5 * np.cos(2 * np.pi * np.clip(k / (L * 0.98), 0, 1))) if not last else 0.55 + 0.45 * np.sin(2 * np.pi * 5.2 * k - 1) * np.clip(k / 0.2, 0, 1); s = sum(np.sin(h * ph) / h ** 0.55 * np.exp(-h * (0.10 + 0.22 * (1 - wah))) for h in range(1, 20)); y.append(fade(s * (0.45 + 0.55 * wah), 0.025, 0.05 if not last else 0.35))
    return room(np.concatenate(y), 0.14, 0.4)
def counter(d=2.28, tail=0.25):
    """bank note counter: notes riffled faster and faster over a small motor, then it stops"""
    n = int(d * SR); y = np.zeros(n + SR); g = [pitch(at_peak(q)[int(0.045 * SR):int(0.085 * SR)], 1.3) for q in ("page1", "page2", "shuf")]; t = 0.02; i = 0
    while t < d: r = 11 + 34 * (t / d) ** 1.4; s = fade(g[i % 3], 0.001, 0.015) * rng.uniform(0.7, 1.0); j = int(t * SR); y[j:j + len(s)] += s; t += 1 / r; i += 1
    k = K_(d); f = 88 + 120 * (k / d) ** 1.2; ph = 2 * np.pi * np.cumsum(f) / SR; m = sum(np.sin(h * ph) / h for h in range(1, 7)) * 0.10 * np.clip(k / 0.15, 0, 1) + band(nz(n), 600, 3500) * 0.05 * (0.4 + 0.6 * k / d); y[:n] += m[:n]; return fade(y[:n + int(tail * SR)], 0.03, tail)
def belt(d):
    """roller conveyor: low rumble, small ball-bearing rattles"""
    c = np.resize(seg(W["chair"], 1.0, 5.0), int(d * SR)); return fade(nrm(lowpass(c, 2600)) * 0.9 + lowpass(nz(len(c)), 120) * 1.3 + lay(d, [(rng.uniform(0, d - 0.15), pitch(at_peak("latch")[:int(0.07 * SR)], 0.8), rng.uniform(0.03, 0.10)) for _ in range(int(d * 9))]), 0.12, 0.35)
V4 = lambda x, n: fade(np.resize(x, int(n * SR)), 0.3, 0.5)
shim = fade(seg(W["spark"], 0.3, 2.5), 0.05, 0.05); k = K_(2.0); shim = shim[:len(k)] * np.where(((k > 1.38) & (k < 1.47)) | ((k > 1.66) & (k < 1.75)), 0.04, 1.0); shim = fade(shim[:int(1.95 * SR)], 0.05, 0.02)
pop = lay(1.2, [(0.0, at_peak("cork"), 1.0), (0.0, at_peak("soft"), 0.7), (0.06, W["burst"], 0.18)])
unroll = fade(pitch(seg(W["pball"], 0.1, 1.6), 1.12), 0.1, 0.35); slide = fade(W["odraw"], 0.02, 0.1); boxpop = lay(1.2, [(0.0, at_peak("ball"), 0.6), (0.0, at_peak("cork"), 0.9)])
run = lambda d, r: lay(d, sorted((0.03 + o + i / r + rng.uniform(-.01, .01), pitch(at_peak(("fb", "sw")[(i + q) % 2])[:int(0.3 * SR)], 1 + 0.06 * (q - 1)), rng.uniform(0.5, 0.9) * (1, 0.6)[q]) for q, o in ((0, 0), (1, 0.11)) for i in range(int((d - 0.5) * r))))
clang = lay(2.4, [(0, at_peak("gate"), 1.0), (0.0, at_peak("mdrop"), 0.8), (0.16, pitch(at_peak("mdrop"), 0.85), 0.3)]); badge = lay(1.3, [(0, pitch(at_peak("coin"), 1.1)[:int(0.16 * SR)], 1.0), (0.14, pitch(at_peak("coin"), 1.18)[:int(0.10 * SR)], 0.5), (0.21, pitch(at_peak("coin"), 1.22)[:int(0.3 * SR)], 0.3)])
sock = fade(lay(2.5, [(0.0, W["flag"], 0.6), (0.62, W["flag2"], 0.8), (1.35, W["flag"], 0.7), (1.8, W["flag2"], 0.5)]), 0.1, 0.4)
thuds = lowpass(lay(2.9, [(t, pitch(at_peak(("close", "place")[i % 2])[:int(0.3 * SR)], rng.uniform(0.8, 1.05)), rng.uniform(0.45, 0.9)) for i, t in enumerate(np.sort(rng.uniform(0.25, 2.5, 10)))]), 6000)
honk = at_peak("honk"); street = fade(lowpass(lay(2.85, [(0, W["pcar"][int(0.5 * SR):], 0.6), (0, W["pcar2"][int(2.2 * SR):], 0.5), (0.5, honk, 0.35), (1.0, pitch(honk, 0.82), 0.25), (1.3, pitch(honk, 0.82), 0.25), (2.2, pitch(honk, 0.9), 0.25)]), 9000), 0.08, 0.3)   # city traffic around the airport
S = {"street": street, "shimmer": shim, "pop": pop, "wind": V4(seg(W["windo"], 1, 6), 4.6), "belt": belt(2.45), "thud": lay(0.5, [(0, at_peak("bag"), 1.0)]), "thud2": lay(0.5, [(0, pitch(at_peak("bag2"), 0.92), 1.0)]), "page1": at_peak("page1")[:int(0.6 * SR)], "page2": at_peak("page2")[:int(0.6 * SR)],
     "click": lay(0.5, [(0, at_peak("latch"), 1.0), (0.01, at_peak("badge"), 0.5)]), "unroll": unroll, "slide": slide, "boxpop": boxpop, "counter": counter(), "ding": fade(at_peak("ding")[:int(1.5 * SR)], 0.002, 0.5), "step1": at_peak("st1")[:int(0.28 * SR)], "step2": at_peak("st2")[:int(0.28 * SR)], "drum": lay(2.4, [(0, at_peak("drum"), 1.0), (0, at_peak("bdrum")[:int(2.2 * SR)], 0.7)]),
     "creak": fade(seg(W["bed"], 0.1, 1.1), 0.03, 0.25), "zoom": fade(W["whoosh"], 0.1, 0.3), "waves": V4(seg(W["waves"], 2, 6), 2.7), "run": run(2.3, 3.2), "clang": clang, "badge": badge, "windsock": sock, "cash": thuds, "sad": trombone()}
for n, x in S.items(): save(f"{sfxd}/{n}.wav", x)

# buyers' feet: same walk as in airbank.py s6 (a foot lands every 0.307 body heights)
SP = 0.50; STEPS = [18.45 + (q + 0.5) * 0.307 * 1.80 / SP for q in range(12) if 18.5 < 18.45 + (q + 0.5) * 0.307 * 1.80 / SP < 22.0]
# ---------- cue list: story time (s), sound, extra dB (mix_sfx puts everything 14 dB under full scale, then ducks it under the voice) ----------
EV = [(0.0, "street", -5), (0.10, "shimmer", -4), (2.00, "pop", 9)]                                      # S1
EV += [(2.72, "belt", -3), (3.05, "thud", 3), (3.80, "thud2", 2), (4.55, "thud", 1), (3.25, "page1", 2), (3.81, "page2", 3), (4.37, "page1", 2)]    # S2
EV += [(5.55, "click", 8)]                                                                                # S3 badge snaps on
EV += [(9.33, "unroll", 2), (10.80, "slide", -4), (12.15, "boxpop", 9)]                                   # S4
EV += [(15.00, "counter", 2), (17.26, "ding", 7)]                                                         # S5
EV += [(18.62 + 0.0, "drum", 4)] + [(t - 0.05, "step1" if i % 2 else "step2", 4 if t > 19.5 else 2) for i, t in enumerate(STEPS)]   # S6
EV += [(22.60, "creak", 6)]                                                                               # S7 silence, then one chair
EV += [(24.05, "zoom", 3), (25.20, "waves", 1)]                                                           # S8
EV += [(27.62, "run", 2), (30.65, "clang", 11), (30.99, "badge", 6)]                                      # S9
EV += [(31.50, "wind", 1), (31.60, "windsock", 3)]                                                        # S10
EV += [(34.20, "cash", 4), (37.50, "sad", -2)]                                                            # S11
EV += [(39.00, "wind", -3)]                                                                               # S12
if __name__ == "__main__":
    ev = f"{out}/events.json"; json.dump([{"t": round(t, 3), "sfx": s, "db": d} for t, s, d in EV], open(ev, "w"))
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", VOICE, "-af", f"apad=whole_dur={END}", "-ar", str(SR), "-ac", "1", f"{out}/voice_long.wav"], check=True)
    subprocess.run([sys.executable, f"{here}/mix_sfx.py", f"{out}/voice_long.wav", ev, f"{out}/voice_sfx.wav", sfxd], check=True)
    mu, ss = os.environ.get("MUSIC", "/mnt/project-files/music/deliberate-concealment-no-credit.mp3"), float(os.environ.get("MUSIC_SS", 47)); off = 0.5          # the thumbnail shifts the story by half a second
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-ss", str(ss), "-i", mu, "-t", str(END + 1), "-af", f"volume='1-min(1,max(0,(t-{22.0 + off})/0.18))*min(1,max(0,({24.35 + off}-t)/0.25))':eval=frame", f"{out}/music.wav"], check=True)
