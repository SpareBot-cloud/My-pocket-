#!/usr/bin/env python3
"""usage: esc_sound.py <outdir>   -- sound of the escape fire Short (times = seconds of the voice, 67.3 s)
 voice_sfx.wav (stereo) : voice + effects; effects stay under the voice and duck when it speaks. The big fire of shot 9 splits left and right, then goes quiet.
 music.wav              : own music, no credit needed: low drums that get faster up to shot 9, then soft strings; silent in shot 12 (quiet wind only)
Effects: earshot (recorded things), music: own notes played by FluidSynth with the FluidR3 sound font (MIT). Listening notes: 02-videos/escape-fire/SOUND.md"""
import sys, os, json, math, subprocess, struct
import numpy as np
SR = 48000; out = os.path.abspath(sys.argv[1]); here = os.path.dirname(os.path.abspath(__file__)); root = os.path.dirname(here); END = 67.3; N = int(END * SR); rg = np.random.default_rng(1949); ES = os.environ.get("ES", "earshot"); VOICE = f"{root}/engine/public/escape/voice.wav"; esd = f"{out}/es"; os.makedirs(esd, exist_ok=True)
def save(p, x):                                                                                      # float wav, mono or stereo
    import wave; x = np.atleast_2d(x.T).T; w = wave.open(p, "wb"); w.setnchannels(x.shape[1]); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(x, -1, 1) * 32767).astype("<i2").tobytes()); w.close()
def load(p, ch=1): return np.frombuffer(subprocess.check_output(["ffmpeg", "-loglevel", "error", "-i", p, "-f", "f32le", "-ac", str(ch), "-ar", str(SR), "-"]), "<f4").astype(np.float64).reshape(-1, ch).squeeze()
def lp(x, hz): X = np.fft.rfft(x); f = np.fft.rfftfreq(len(x), 1 / SR); return np.fft.irfft(X / (1 + (f / hz) ** 4), len(x))
hp = lambda x, hz: x - lp(x, hz); nrm = lambda x: x / max(1e-9, np.abs(x).max()); rms = lambda x: x / max(1e-9, np.sqrt((x ** 2).mean()))
def fade(x, a=.01, b=.05): x = x.copy(); na, nb = max(1, int(a * SR)), max(1, int(b * SR)); x[:na] *= np.linspace(0, 1, na); x[-nb:] *= np.linspace(1, 0, nb); return x
def pitch(x, k): n = int(len(x) / k); return np.interp(np.arange(n) * k, np.arange(len(x)), x)      # k > 1 higher and shorter
POOL = {"match": ("match/light", 0), "match2": ("match/light", 3), "whoosh": ("fire/whoosh", 0), "whoosh2": ("fire/whoosh", 2), "large": ("fire/large", 0), "large2": ("fire/large", 4), "small": ("fire/small", 0), "camp": ("fire/camp", 0), "pant": ("breath/pant", 0), "pant2": ("breath/pant", 2), "g1": ("step/grass", 0), "g2": ("step/grass", 2), "g3": ("step/lawn", 0), "mount": ("wind/mountain", 0), "clink": ("cutlery/plate", 0), "clink2": ("plate/ceramic", 0), "bite": ("apple/bite", 0), "stamp": ("stamp/press", 0), "page": ("page/turn", 0), "flick": ("next/page", 0), "flick2": ("next/page", 2), "open": ("wind/open", 0), "gale": ("wind/trees", 0), "cover": ("book/place", 0), "thump": ("bag/drop", 0), "fall": ("land/grass", 0), "rock": ("step/gravel", 0)}
S = {}
for n, (sid, sd) in POOL.items():
    p = f"{esd}/{n}.wav"
    if not os.path.exists(p): subprocess.run([ES, "make", sid.replace("/", " "), "--sound", sid, "-o", p] + (["--seed", str(sd)] if sd else []), check=True, capture_output=True)
    S[n] = nrm(load(p))
def peak(n, pre=.05): x = S[n]; j = max(0, int(np.abs(x).argmax()) - int(pre * SR)); return fade(x[j:], .008, .08)
def onset(n): x = S[n]; j = int(np.argmax(np.abs(x) > .12)); return fade(x[max(0, j - 480):], .004, .08)
def bed(names, a, b, env, lowk=None):                                                                # steady sound from a to b, env = [(t, loudness)]
    n = int((b - a) * SR); y = np.zeros(n)
    for q in names:
        x = rms(S[q]); L = len(x); xf = int(.8 * SR); k = 0; pos = -int(rg.uniform(0, 2) * SR)
        while pos < n: z = x.copy(); z[:xf] *= np.sin(np.linspace(0, math.pi / 2, xf)); z[-xf:] *= np.cos(np.linspace(0, math.pi / 2, xf)); i0, i1 = max(0, pos), min(n, pos + L); y[i0:i1] += z[i0 - pos:i1 - pos]; pos += L - xf
    y = rms(4.5 * np.tanh(rms(y) / 4.5)); y = lp(y, lowk) if lowk else y; t = a + np.arange(n) / SR; return y * np.interp(t, *zip(*env))
L, R = np.zeros(N), np.zeros(N)
def put(t, x, db=0.0, pan=0.0):
    """pan -1 left .. 1 right, or a curve"""
    i = int(t * SR); x = x[-i:] if i < 0 else x; i = max(0, i); m = min(len(x), N - i); g = 10 ** (db / 20); p = pan[:m] if isinstance(pan, np.ndarray) else pan; a = (np.asarray(p) + 1) * math.pi / 4; L[i:i + m] += x[:m] * g * np.cos(a) * 1.414; R[i:i + m] += x[:m] * g * np.sin(a) * 1.414
def rumble(a, b, env): n = int((b - a) * SR); y = rms(lp(rg.standard_normal(n), 75)) * (1 + .35 * np.interp(np.arange(n) / SR, np.arange(0, b - a + 1, .23), rg.standard_normal(len(np.arange(0, b - a + 1, .23))))); return y * np.interp(a + np.arange(n) / SR, *zip(*env))
def steps(a, b, rate, db, men=3, spread=.7):
    for m in range(men):
        t = a + rg.uniform(0, 1 / rate); pn = rg.uniform(-spread, spread)
        while t < b: put(t, pitch(peak(("g1", "g2", "g3")[rg.integers(3)]), rg.uniform(.85, 1.12)), db - rg.uniform(0, 5) - 2 * m, pn); t += 1 / rate * rg.uniform(.93, 1.07)
# ---------------------------------------------------------------- effects along the story
# big fire: after the match (1), behind everything in 2-8, the roar of 9 that parts round the patch
E1 = [(0, .0), (.35, .35), (1.3, 1.0), (4.5, .9), (4.9, .30), (10.8, .34), (11.2, .7), (15.7, 1.25), (16.0, .8), (17.6, .9), (17.9, .36), (19.8, .28), (21.2, .26), (23.6, .34), (25.3, .34), (25.6, .85), (30.0, .8), (30.3, .25), (32.4, .22), (32.7, .30), (37.6, .5), (38.2, .9), (39.5, 1.9), (40.4, 1.7), (41.4, .9), (41.95, .12), (42.05, 0)]
fire = bed(["large", "large2"], 0, 42.1, E1) * .050; pan9 = lambda s: np.interp(np.arange(len(fire)) / SR, [0, 39.5, 40.3, 41.5, 42.1], [0, 0, s * .55, s * .97, s]); put(0, fire, 0, pan9(-1)); put(0, np.roll(fire, int(.37 * SR)), 0, pan9(1))
put(0, rumble(0, 42.1, [(t, v ** 1.3) for t, v in E1]) * .050, 0, 0.0)
put(-.02, onset("match"), -6, .25); put(.10, fade(S["whoosh"], .05, .4), -11, -.1)
put(3.85, fade(S["whoosh2"][:int(1.0 * SR)], .05, .5), -17, -.3)
put(4.7, bed(["mount"], 4.7, 32.4, [(4.7, .7), (10.9, .7), (11.2, .45), (23.8, .45), (30.1, .8), (32.4, .8)]) * .026, 0, 0.0)
put(10.95, bed(["camp"], 10.95, 17.7, [(10.95, .7), (15.8, 1.3), (17.7, .8)]) * .050, 0, .2)          # grass crackles
steps(4.8, 10.9, 2.3, -25, 4); steps(15.9, 17.7, 3.2, -13, 5); put(15.85, fade(S["pant"][:int(1.9 * SR)], .1, .2), -14, -.2); put(12.0, fade(pitch(S["pant2"], .95)[:int(3.6 * SR)], .3, .4), -23, .1)
steps(17.7, 19.3, 2.8, -14, 1, .2); put(18.0, fade(pitch(S["pant"], 1.06)[int(.5 * SR):int(2.6 * SR)], .1, .3), -19, -.2); put(19.62, peak("fall"), -17, 0)
put(20.16, onset("match2"), 0, .15); put(21.24, fade(S["whoosh2"], .04, .5), -8, .3); put(21.3, bed(["small", "camp"], 21.3, 25.5, [(21.3, 0), (21.9, 1), (23.6, 1), (25.4, .7), (25.5, 0)]) * .050, 0, .4)
steps(23.7, 24.9, 2.6, -18, 2); put(29.16, lp(peak("g1"), 3000), -12, .1); steps(29.16, 32.3, 3.3, -11, 5)
for i in range(6): put(32.72 + i * .405, pitch(peak(("g1", "rock", "g2")[i % 3]), .85), -12, 0)
put(36.12, pitch(peak("thump"), .9), -7, 0); put(36.15, lp(pitch(S["whoosh"], 1.5)[:int(.9 * SR)], 1200), -20, 0); put(32.5, bed(["small"], 32.5, 37.9, [(32.5, .8), (37.9, .5)]) * .045, 0, 0)
# 10 comic: fork, bites, plate
for t in (42.62, 43.72, 44.36, 45.02): put(t - .30, pitch(peak("clink"), 1.15), -12, -.2); put(t + .03, pitch(onset("bite"), .95 + .05 * rg.random()), -9, -.2)
put(45.50, fade(pitch(S["whoosh2"], 1.1)[:int(.9 * SR)], .05, .4), -12, .4); put(47.16, pitch(peak("clink2"), 1.05), 0, .1); put(42.0, bed(["small"], 42.0, 48, [(42, .25), (45.4, .25), (46, .45), (46.8, .2), (48, .2)]) * .03, 0, 0)
put(47.95, bed(["small"], 47.95, 49.7, [(47.95, 1.0), (48.8, .9), (49.45, .05), (49.7, 0)]) * .060, 0, -.1); put(49.25, fade(lp(pitch(S["whoosh"], 2.2)[:int(.5 * SR)], 2500), .02, .3), -19, -.1)   # the little flame goes out
put(49.9, bed(["open", "open", "mount"], 49.9, 56.4, [(49.9, 0), (50.4, 1.25), (53.9, 1.25), (54.6, .8), (56.3, .35), (56.4, 0)]) * .034, 0, 0.0)                                                                       # 12 quiet wind only
put(52.3, pitch(peak("rock"), .9), -19, -.1); put(53.0, pitch(peak("rock"), 1.0), -21, .1); put(54.55, lp(peak("fall"), 2500), -15, 0)
put(58.30 - .05, peak("stamp"), -3, .1); put(60.05, peak("cover"), -12, -.2)
for i, (t, n) in enumerate(((60.55, "flick"), (60.88, "flick2"), (61.18, "flick"), (61.46, "flick2"), (61.72, "page"))): put(t, pitch(onset(n), 1 + .04 * (i % 3)), -7 + i * .5, -.3 + .1 * i)
put(63.7, bed(["mount"], 63.7, END, [(63.7, .5), (END, .5)]) * .026, 0, 0); put(63.7, bed(["large"], 63.7, END, [(63.7, .35), (END - .4, .12), (END, 0)]) * .035, 0, .3)
# ---------------------------------------------------------------- music: own notes -> FluidSynth
def midi(path, notes, progs, tpq=480, bpm=120):
    """notes = [(t s, length s, channel, key, velocity)]"""
    ev = []; k = tpq * bpm / 60
    for c, p in progs.items(): ev.append((0, 0, bytes([0xC0 | c, p])))
    for t, d, c, n, v in notes: ev += [(int(t * k), 2, bytes([0x90 | c, n, max(1, min(127, int(v)))])), (int((t + d) * k), 1, bytes([0x80 | c, n, 0]))]
    ev.sort(key=lambda e: (e[0], e[1])); vl = lambda n: bytes([(n >> s & 127) | (128 if s else 0) for s in (21, 14, 7, 0) if s == 0 or n >> s]); d = b"\x00\xff\x51\x03" + struct.pack(">I", int(6e7 / bpm))[1:]; last = 0
    for t, _, b in ev: d += vl(t - last) + b; last = t
    d += b"\x00\xff\x2f\x00"; open(path, "wb").write(b"MThd" + struct.pack(">IHHH", 6, 0, 1, tpq) + b"MTrk" + struct.pack(">I", len(d)) + d)
def play(name, notes, progs, gain=.6): midi(f"{out}/{name}.mid", notes, progs); subprocess.run(["fluidsynth", "-ni", "-g", str(gain), "-r", str(SR), "-o", "synth.reverb.active=1", "-o", "synth.reverb.room-size=0.8", "-o", "synth.reverb.level=0.7", "-F", f"{out}/{name}.wav", "/usr/share/sounds/sf2/FluidR3_GM.sf2", f"{out}/{name}.mid"], check=True, capture_output=True); a = load(f"{out}/{name}.wav", 2); y = np.zeros((N, 2)); m = min(N, len(a)); y[:m] = a[:m]; return y
def music():
    D = []; t = .9; i = 0; END9 = 39.55
    while t < END9:                                                                                  # taiko heartbeat: 52 -> 150 beats a minute, more hits in between as it gets faster
        k = t / END9; bt = 60 / (52 + 98 * k ** 1.5); v = 62 + 50 * k; D.append((t, .5, 0, 41 if i % 4 == 0 else 43, v)); D.append((t + .30 * min(bt, .9), .4, 0, 41, v * .62))
        if k > .30: D.append((t + .5 * bt, .3, 0, 48, v * .50))
        if k > .62: D.append((t + .75 * bt, .3, 0, 50, v * .55)); D.append((t + .25 * bt, .3, 0, 48, v * .42))
        t += bt; i += 1
    D += [(39.55, 2.2, 0, 36, 120), (39.55, 2.0, 0, 41, 118), (39.55, 2.5, 2, 36, 110)]; D += [(4.7, 6, 1, 38, 36), (11.0, 6.5, 1, 38, 44), (17.7, 6, 1, 37, 42), (23.7, 6.3, 1, 38, 46), (30.1, 4.6, 1, 41, 50), (34.7, 4.8, 1, 40, 58)]   # low strings hold under the drums
    dr = play("drums", D, {0: 116, 1: 48, 2: 47}); cut = np.interp(np.arange(N) / SR, [0, 40.2, 41.9, N], [1, 1, 0, 0]); dr *= cut[:, None]
    C = []; ch = lambda t, d, ns, v=50: C.extend([(t + .03 * q, d + .25, 0, n, v - 3 * (q % 2)) for q, n in enumerate(ns)])
    ch(42.3, 2.9, (50, 57, 62, 66), 40); ch(45.3, 2.6, (48, 55, 64, 67), 42); ch(47.95, 2.0, (50, 57, 65, 69), 40)                                                              # 10, 11
    for a, d, ns, v in ((54.2, 2.1, (46, 53, 62, 65), 48), (56.3, 2.4, (43, 55, 58, 62), 46), (58.7, 2.5, (48, 55, 63, 67), 46), (61.2, 2.5, (41, 53, 60, 65), 50), (63.7, 1.9, (46, 58, 62, 65), 54), (65.6, 1.9, (50, 57, 62, 66), 56)): ch(a, d, ns, v)
    for a, d, n, v in ((54.7, 1.5, 74, 44), (56.5, 2.0, 70, 40), (59.0, 1.1, 72, 42), (60.1, 1.0, 74, 42), (61.3, 1.2, 77, 48), (62.5, 1.1, 76, 48), (63.8, 1.7, 77, 52), (65.6, 1.8, 78, 54)): C.append((a, d, 1, n, v))
    for j, n in enumerate((62, 66, 69, 66, 64, 67, 71, 67, 62)): C.append((42.35 + j * .58, .25, 2, n, 46))                                                                     # light plucked notes for the dinner joke
    st = play("strings", C, {0: 48, 1: 48, 2: 45}); w = np.interp(np.arange(N) / SR, [0, 49.5, 50.1, 54.1, 54.5, 66.7, 67.3], [1, 1, 0, 0, 1, 1, 0]); return dr, st * w[:, None]
if __name__ == "__main__":
    v = load(VOICE); v = np.concatenate([v, np.zeros(max(0, N - len(v)))])[:N]; fx = np.stack([L, R], 1); n = int(.02 * SR); lev = np.sqrt(np.convolve(v ** 2, np.ones(n) / n, "same")); g = np.ones(N); a = np.exp(-1 / (.03 * SR)); rl = np.exp(-1 / (.28 * SR)); tgt = np.where(lev > .02, .42, 1.0)[::48]; s = 1.0; G = np.empty(len(tgt)); a, rl = a ** 48, rl ** 48
    for i, x in enumerate(tgt): c = a if x < s else rl; s = c * s + (1 - c) * x; G[i] = s
    g = np.interp(np.arange(N), np.arange(len(G)) * 48, G); fx *= g[:, None]; fx = .5 * np.tanh(fx / .5); np.save(f"{out}/fx.npy", fx.astype(np.float32)); save(f"{out}/fx.wav", fx); mix = fx + v[:, None]; pk = np.abs(mix).max(); save(f"{out}/voice_sfx.wav", mix / max(1, pk / .95))
    dr, st = music(); q = lambda x: np.sqrt((x[np.abs(x).sum(1) > 1e-4] ** 2).mean() + 1e-12); m = dr / q(dr) * .10 * np.interp(np.arange(N) / SR, [0, 20, 39], [.65, .85, 1.15])[:, None] + st / q(st) * .085; save(f"{out}/music.wav", m); db = lambda x: round(20 * math.log10(np.sqrt((x ** 2).mean()) + 1e-9), 1); print("voice", db(v), "fx", db(fx), "music", db(m), "peak", round(pk, 2))
