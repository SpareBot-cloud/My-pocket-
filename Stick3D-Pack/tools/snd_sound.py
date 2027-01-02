#!/usr/bin/env python3
"""usage: snd_sound.py <outdir>   -- sound of the bucket-of-sand Short (times = seconds of the voice, 56.4 s)
 voice_sfx.wav (stereo) : voice + effects, effects stay well under the voice and duck when it speaks
 music.wav              : own music, no credit needed: worried low strings on the hill, silence at "Crunch", then guitar in a warm key
Effects: earshot (recorded things); the running sand is made of many tiny recorded grit steps + soft hiss. Music: own notes, FluidSynth + FluidR3 sound font (MIT). Notes: 02-videos/sand-bucket/SOUND.md"""
import sys, os, math, struct, subprocess, wave
import numpy as np
SR = 48000; out = os.path.abspath(sys.argv[1]); root = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); END = 56.4; N = int(END * SR); rg = np.random.default_rng(1927); VOICE = f"{root}/engine/public/sand/voice.wav"; esd = f"{out}/es"; os.makedirs(esd, exist_ok=True)
def save(p, x): x = np.atleast_2d(x.T).T; w = wave.open(p, "wb"); w.setnchannels(x.shape[1]); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(x, -1, 1) * 32767).astype("<i2").tobytes()); w.close()
def load(p, ch=1): return np.frombuffer(subprocess.check_output(["ffmpeg", "-loglevel", "error", "-i", p, "-f", "f32le", "-ac", str(ch), "-ar", str(SR), "-"]), "<f4").astype(np.float64).reshape(-1, ch).squeeze()
def lp(x, hz): X = np.fft.rfft(x); f = np.fft.rfftfreq(len(x), 1 / SR); return np.fft.irfft(X / (1 + (f / hz) ** 4), len(x))
hp = lambda x, hz: x - lp(x, hz); nrm = lambda x: x / max(1e-9, np.abs(x).max()); rms = lambda x: x / max(1e-9, np.sqrt((x ** 2).mean())); bp = lambda x, a, b: lp(hp(x, a), b)
def fade(x, a=.01, b=.05): x = x.copy(); na, nb = min(len(x), max(1, int(a * SR))), min(len(x), max(1, int(b * SR))); x[:na] *= np.linspace(0, 1, na); x[-nb:] *= np.linspace(1, 0, nb); return x
def pitch(x, k): n = int(len(x) / k); return np.interp(np.arange(n) * k, np.arange(len(x)), x)      # k > 1 higher and shorter
POOL = {"chuff": ("steam_engine/chuff", 0), "chuff2": ("steam_engine/chuff", 2), "wind": ("wind/trees", 0), "mount": ("wind/mountain", 0), "birds": ("forest/morning", 0), "fire": ("fire/camp", 0), "metal1": ("step/metal", 0), "metal2": ("step/metal", 3), "wood1": ("step/floorboard", 0), "grit1": ("step/gravel", 0), "grit2": ("step/gravel", 2), "grit3": ("step/gravel", 5), "peb": ("step/pebbles", 0),
        "leaf": ("step/leaves", 0), "lid": ("pot_lid/set", 0), "clang": ("pot/clang", 0), "drop": ("metal/drop", 0), "laugh": ("laugh/person", 0), "skate": ("ice_skate/glide", 0), "pass": ("train/pass", 0), "air": ("swell/air", 0), "bub": ("bubble/rise", 0), "bub2": ("bubble/rise", 2), "pop": ("pop/bubble", 0), "snow": ("step/snow", 0), "powder": ("step/powder", 0),
        "crack": ("ice/crack", 0), "crack2": ("ice/crack", 2), "cloth": ("cloth/rustle", 0), "chain": ("chain/rattle", 0), "gasp": ("gasp/breath", 0), "creak": ("bed/creak", 0), "patter": ("rain/street", 0), "hiss": ("hose/spray", 0), "idle": ("tractor/idle", 0), "stop": ("subway/arrive", 0), "snow2": ("step/snow", 2)}
S = {}
for n, (sid, sd) in POOL.items():
    p = f"{esd}/{n}.wav"
    if not os.path.exists(p): r = subprocess.run(["earshot", "make", sid.replace("/", " ").replace("_", " "), "--sound", sid, "-o", p] + (["--seed", str(sd)] if sd else []), capture_output=True, text=True); r.returncode and print("no sound", sid, r.stderr[-200:])
    if os.path.exists(p): S[n] = nrm(load(p))
def onset(n, pre=.01, dur=None): x = S[n]; j = int(np.argmax(np.abs(x) > .12)); x = x[max(0, j - int(pre * SR)):]; return fade(x[:int(dur * SR)] if dur else x, .004, .08)
L, R = np.zeros(N), np.zeros(N)
def put(t, x, db=0.0, pan=0.0): i = int(t * SR); x = x[-i:] if i < 0 else x; i = max(0, i); m = max(0, min(len(x), N - i)); g = 10 ** (db / 20); a = (pan + 1) * math.pi / 4; L[i:i + m] += x[:m] * g * math.cos(a) * 1.414; R[i:i + m] += x[:m] * g * math.sin(a) * 1.414
def bed(n, a, b, env, db, lo=None, pan=0.0, rate=1.0):
    """steady sound from a to b, env = [(t, loudness)]"""
    m = int((b - a) * SR); x = rms(pitch(S[n], rate)); k = len(x); xf = int(min(.8, k / SR / 4) * SR); y = np.zeros(m); pos = -int(rg.uniform(0, .5) * k)
    while pos < m: z = x.copy(); z[:xf] *= np.sin(np.linspace(0, math.pi / 2, xf)); z[-xf:] *= np.cos(np.linspace(0, math.pi / 2, xf)); i0, i1 = max(0, pos), min(m, pos + k); y[i0:i1] += z[i0 - pos:i1 - pos]; pos += k - xf
    y = lp(y, lo) if lo else y; y = 4 * np.tanh(rms(y) / 4) * .12; put(a, y * np.interp(a + np.arange(m) / SR, *zip(*env)), db, pan)
# ---------- chuffs: single beats cut out of the recorded engine, one every quarter turn of the wheels in the picture ----------
def beats(x):
    e = np.convolve(np.abs(x), np.ones(960) / 960, "same"); d = np.maximum(0, np.diff(e[::240])); on = []
    for i in np.argsort(-d):
        if d[i] < 0.12 * d.max() or len(on) >= 8: break
        if all(abs(i - j) > 0.16 * SR / 240 for j in on): on.append(i)
    return [fade(nrm(x[max(0, i * 240 - 700):i * 240 - 700 + int(0.42 * SR)]), 0.008, 0.2) for i in sorted(on) if i * 240 + 0.42 * SR < len(x)]
BE = beats(S["chuff"]) + beats(S["chuff2"])
def chuffs(a, b, tread, db, pan=0.0, soft=1.0):
    """tread(t) = metres turned by the 0.72 m wheels"""
    q = np.arange(a, b, .002); ph = np.floor(np.array([tread(v) for v in q]) / (2 * math.pi * .72) * 4); k = 0
    for i in np.nonzero(np.diff(ph) > 0)[0]: x = BE[(k * 5) % len(BE)]; m = len(x); u = np.arange(m) / SR; body = bp(rg.standard_normal(m), 160, 2400) * np.exp(-u * 11) * np.minimum(u / .012, 1); put(q[i], fade(x * .7 + nrm(body) * .55 * soft, .004, .08), db - (0 if k % 4 == 0 else 1.6), pan); k += 1
def sand(a, b, db, pan=0.0, dens=260, env=None):
    """running sand: the fine patter of thousands of small recorded taps (dry, its low end cut away) + grit grains"""
    m = int((b - a) * SR); y = np.zeros(m + SR); gr = [hp(onset(n, .0, .05), 900) for n in ("grit1", "grit2", "grit3")]
    for t in rg.uniform(0, b - a, int((b - a) * dens * 5)): x = pitch(gr[rg.integers(3)][rg.integers(0, 900):], rg.uniform(.8, 1.6)) * rg.uniform(.15, 1) ** 2; i = int(t * SR); y[i:i + len(x)] += fade(x, .003, .012)
    q = lambda n, lo: rms(np.resize(bp(S[n], lo, 14000)[SR // 2:], m)); y = fade(4 * np.tanh(rms(q("patter", 1200) * .8 + q("hiss", 1500) * .25 + rms(y[:m]) * .35) / 4) * .12, .12, .25)
    put(a, y * (np.interp(a + np.arange(m) / SR, *zip(*env)) if env else 1), db, pan)
def crunch(t, db, k=1.0, n=7, spread=.16, pan=0.0):
    for i in range(n): put(t + abs(rg.normal(0, spread)) * (i > 0), pitch(onset(("grit1", "snow", "grit3", "snow2", "crack")[rg.integers(5)], .002, .30), k * rg.uniform(.62, 1.0)), db - 4 * rg.random() - (i > 0) * 2, pan)
def thud(t, db, f=62, d=.35): u = np.arange(int(d * SR)) / SR; put(t, np.sin(2 * math.pi * f * u * (1 - .25 * u / d)) * np.exp(-u * 11) * .8, db)
# ---------------------------------------------------------------- along the story
bed("wind", 0, 11.4, [(0, 1), (11, .9), (11.4, 0)], -7); bed("wind", 19.9, 36.7, [(19.9, 0), (20.2, 1.3), (22.1, 1), (32, .8), (36.5, .5), (36.7, 0)], -7); bed("mount", 19.95, 22.2, [(19.95, 0), (20.3, 1), (22, .8), (22.2, 0)], -7)
chuffs(0.05, 5.8, lambda t: 3.4 * t, -9, 0, .15); chuffs(7.80, 9.05, lambda t: 3.6 * t, -6, 0, .9); bed("hiss", 7.80, 9.05, [(7.8, 0), (7.9, 1), (8.9, 1), (9.05, 0)], -13, 7000); chuffs(9.05, 11.2, lambda t: 3.4 * t, -19, .5); chuffs(22.05, 27.2, lambda t: 3.0 * t, -17)                                       # wheels spinning on the spot
bed("skate", 0.0, 2.6, [(0, .6), (2.6, .5)], -19, 5000); bed("skate", 7.8, 9.1, [(7.8, 0), (7.9, 1), (9.0, 1), (9.1, 0)], -13); bed("pass", 0, 2.7, [(0, .5), (2.7, .2)], -13, 500); bed("pass", 5.9, 7.9, [(5.9, .3), (7.9, .2)], -15, 500)
for t in (3.15, 3.62, 4.05): put(t, onset("metal1" if t != 3.62 else "metal2"), -15)
put(4.55, pitch(onset("lid", .01, .5), .9), -20); put(7.02, onset("leaf", .01, .4), -19); "gasp" in S and put(9.75, S["gasp"], -19, .2)
bed("birds", 11.3, 16.45, [(11.3, 0), (11.6, 1), (16.2, 1), (16.45, 0)], -13); put(12.35, S["laugh"][:int(1.9 * SR)] * np.interp(np.arange(len(S["laugh"][:int(1.9 * SR)])) / SR, [0, .1, 1.3, 1.9], [0, 1, .7, 0]), -15, .25); put(11.8, fade(lp(S["air"], 3000), .3, .6), -25)
bed("fire", 16.4, 20.05, [(16.4, 0), (16.6, 1), (19.9, 1), (20.05, 0)], -12, 6000); bed("pass", 16.4, 20.1, [(16.4, .15), (17.8, .35), (18.8, .7), (19.4, 1.2), (20.1, 1.4)], -11, 900); put(18.6, fade(S["creak"][:int(1.2 * SR)], .1, .3), -21)
bed("pass", 20.0, 22.1, [(20, .5), (22.1, .4)], -12, 1400, .3)
for i, t in enumerate((22.25, 22.68, 23.10, 23.50)): put(t, onset("metal1" if i % 2 else "metal2"), -12)
put(22.9, pitch(onset("lid", .01, .4), 1.1), -24); sand(24.0, 27.15, -8, -.1)
# crunch, bite, stop, creep
chuffs(27.15, 28.5, lambda t: 3.0 * t - 1.2 * max(0, t - 27.5) ** 2, -13); crunch(27.24, -3, .9, 9, .13); thud(27.26, -15); bed("skate", 27.15, 28.7, [(27.15, .7), (27.6, .6), (28.5, .15), (28.7, 0)], -12, 6000); crunch(28.0, -10, 1.0, 5, .2)
thud(29.74, -12, 55, .4); crunch(29.74, -11, .8, 5, .10); put(29.76, pitch(onset("clang", .005, 1.1), .62), -11); put(29.80, pitch(onset("chain", .005, .9), .8), -17); put(29.05, fade(pitch(S["stop"], .85)[int(5.2 * SR):int(7.4 * SR)], .25, .7), -9); put(29.85, fade(hp(pitch(S["air"], 1.3), 700), .15, .8), -15)
for i in range(6): put(30.62 + .075 * i, pitch(onset("drop", .003, .35), .6 + .03 * i), -13 - 1.5 * i, -.1 * i)                                                                                                     # the couplings run together when it stops ...
for i in range(6): put(31.42 + .10 * i, pitch(onset("drop", .003, .35), .7 - .02 * i), -15 - 1.3 * i, -.1 * i)                                                                                                     # ... and pull tight again
for t in (31.38, 31.95, 32.42): put(t, pitch(np.pad(BE[int(t * 7) % len(BE)], (0, 2000)), .72), -5)
# soap
bed("skate", 32.6, 36.6, [(32.6, .4), (34.1, .8), (36.4, .7), (36.6, 0)], -15, 5000)
for i, t in enumerate(np.linspace(34.0, 36.4, 9)): put(t + rg.uniform(-.1, .1), pitch(S[("bub", "bub2", "pop")[i % 3]], rg.uniform(.9, 1.4)), -17, rg.uniform(-.5, .5))
# icy step
bed("mount", 36.55, 39.2, [(36.55, 0), (36.75, .7), (39, .7), (39.2, 0)], -14, 3000); sand(36.65, 37.55, -11, .1, 200); put(37.95, onset("snow"), -10, .1); crunch(38.16, -7, 1.25, 5, .08); put(38.2, onset("powder"), -14)
# giant grains
for i, t in enumerate(np.linspace(39.35, 42.6, 15)): put(t + rg.uniform(-.06, .06), pitch(onset(("crack", "crack2", "grit1", "grit3")[i % 4], .004, .45), rg.uniform(.55, .95)), -9 - 3 * rg.random(), rg.uniform(-.3, .3))
u = np.arange(int(3.6 * SR)) / SR; put(39.15, fade(rms(lp(rg.standard_normal(len(u)), 90)) * .12, .4, .5), -4); thud(42.74, -2, 50, .6); crunch(42.74, -8, .7, 5, .05)
# the top
bed("birds", 43.65, 48.45, [(43.65, 0), (43.9, 1), (48.3, 1), (48.45, 0)], -12); put(43.9, fade(lp(S["air"], 3000), .3, .6), -23); put(45.35, onset("lid", .01, .8), -15, .1); put(46.3, pitch(onset("lid", .01, .4), 1.15), -23, .2)
# today
bed("idle", 48.4, 51.8, [(48.4, 0), (48.55, 1), (51.6, 1), (51.8, 0)], -7, 7000, 0, .92); sand(50.3, 51.8, -21, .15, 220)
bed("birds", 51.7, 56.4, [(51.7, 0), (51.95, 1), (55.6, 1), (56.4, 0)], -12); put(54.0, onset("cloth", .01), -12); sand(54.3, 56.25, -13, .1, 160, [(54.3, 1), (55.6, .7), (56.25, 0)])
# ---------------------------------------------------------------- music: own notes -> FluidSynth
def midi(path, notes, progs, tpq=480, bpm=120):
    ev = []; k = tpq * bpm / 60
    for c, p in progs.items(): ev.append((0, 0, bytes([0xC0 | c, p])))
    for t, d, c, n, v in notes: ev += [(int(t * k), 2, bytes([0x90 | c, n, max(1, min(127, int(v)))])), (int((t + d) * k), 1, bytes([0x80 | c, n, 0]))]
    ev.sort(key=lambda e: (e[0], e[1])); vl = lambda n: bytes([(n >> s & 127) | (128 if s else 0) for s in (21, 14, 7, 0) if s == 0 or n >> s]); d = b"\x00\xff\x51\x03" + struct.pack(">I", int(6e7 / bpm))[1:]; last = 0
    for t, _, b in ev: d += vl(t - last) + b; last = t
    d += b"\x00\xff\x2f\x00"; open(path, "wb").write(b"MThd" + struct.pack(">IHHH", 6, 0, 1, tpq) + b"MTrk" + struct.pack(">I", len(d)) + d)
def music():
    """channels: 0 low strings, 1 pizzicato, 2 nylon guitar, 3 warm strings, 4 clarinet"""
    M = []; add = lambda t, d, c, n, v: M.append((t, d, c, n, v))
    def worry(a, b, bt0, bt1, v0, v1, roots):                               # plucked heartbeat, faster and faster, over a held low chord
        t = a; i = 0
        while t < b - .05: k = (t - a) / (b - a); bt = bt0 + (bt1 - bt0) * k; r = roots[min(len(roots) - 1, int(k * len(roots)))]; v = v0 + (v1 - v0) * k; add(t, .22, 1, r + (0, 7, 12, 7, 3, 7, 12, 15)[i % 8], v if i % 2 == 0 else v * .74); i += 1; t += bt
        w = (b - a) / len(roots); [(add(a + j * w, w + .15, 0, r - 12, 46 + 16 * j / len(roots)), add(a + j * w, w + .15, 0, r - 5, 38 + 14 * j / len(roots))) for j, r in enumerate(roots)]
    worry(0.0, 11.25, .30, .27, 52, 66, (50, 50, 46, 48, 50)); worry(16.4, 22.0, .27, .19, 60, 84, (50, 51, 53, 55)); worry(22.05, 27.15, .24, .20, 62, 82, (50, 48, 46, 45)); add(16.4, 5.6, 0, 62, 30); add(20.0, 2.0, 0, 63, 44)
    def pick(a, bars, bt, v, lead=None):                                    # fingerpicked guitar, four to a bar
        for j, ch in enumerate(bars):
            for i, q in enumerate((0, 2, 1, 3)): add(a + (j * 4 + i) * bt, bt * 1.9, 2, ch[q], v + (6 if i == 0 else -2 * (i % 2)))
    F, C, Dm, Bb, G, Am = (41, 57, 60, 65), (48, 55, 60, 64), (50, 57, 62, 65), (46, 58, 62, 65), (43, 55, 59, 62), (45, 57, 60, 64)
    pick(11.45, (F, C, Dm, Bb, F), .245, 58); [add(t, d, 4, n, 46) for t, d, n in ((11.45, .4, 69), (11.95, .22, 72), (12.2, .6, 70), (13.9, .2, 72), (14.15, .2, 74), (14.4, .7, 69))]                                              # the joke in the morning
    for t, ch in ((29.78, (41, 48, 57, 60, 65)), (31.42, (46, 53, 58, 62, 65))): [add(t, 1.7, 3, n, 54) for n in ch]                                                                                                                # it bites: the key turns bright
    add(30.65, .5, 4, 69, 44); add(31.42, 1.1, 4, 70, 48); n = 0
    for t in np.arange(32.75, 43.3, .32): r = (53, 53, 50, 50, 46, 46, 48, 48)[int((t - 32.75) / 1.32) % 8]; add(t, .2, 1, r + (0, 7, 12, 4 if r not in (50,) else 3)[n % 4], 54 - 8 * (n % 2)); n += 1                                 # curious, light: how it works
    add(39.15, 3.5, 3, 53, 30); add(39.15, 3.5, 3, 60, 30); [add(42.74, 1.0, 3, x, 50) for x in (53, 57, 60, 65)]
    pick(43.9, (F, C, Dm, Bb, F, C, Bb, C, F, Dm, Bb), .272, 60); [(add(43.9 + j * 1.088, 1.25, 3, a, 36), add(43.9 + j * 1.088, 1.25, 3, b, 34)) for j, (a, b) in enumerate(((60, 65), (60, 64), (57, 65), (58, 65), (60, 69), (60, 67), (62, 70), (60, 67), (60, 69), (62, 69), (62, 70)))]
    [add(t, d, 4, n, 48) for t, d, n in ((44.0, .8, 72), (45.05, .5, 70), (45.6, .9, 69), (48.3, .7, 72), (49.1, .5, 74), (49.6, 1.1, 70), (51.9, .5, 69), (52.45, .5, 70), (53.0, .9, 72))]; [add(55.87, 1.2, 2, x, 58) for x in F]; [add(55.87, 1.2, 3, x, 40) for x in (53, 60, 65, 69)]
    midi(f"{out}/m.mid", M, {0: 48, 1: 45, 2: 24, 3: 49, 4: 71}); subprocess.run(["fluidsynth", "-ni", "-g", ".6", "-r", str(SR), "-o", "synth.reverb.active=1", "-o", "synth.reverb.room-size=0.7", "-o", "synth.reverb.level=0.6", "-F", f"{out}/m.wav", "/usr/share/sounds/sf2/FluidR3_GM.sf2", f"{out}/m.mid"], check=True, capture_output=True); a = load(f"{out}/m.wav", 2); y = np.zeros((N, 2)); y[:min(N, len(a))] = a[:N]
    return y * np.interp(np.arange(N) / SR, [0, 27.08, 27.20, 29.5, 29.7, 55.9, 56.4], [1, 1, 0, 0, 1, 1, 0])[:, None]                                                                                                              # nothing but the crunch at 27.2
def under(fx, v, ratio=.42, free=((27.15, 28.20),)):
    """while the voice speaks the effects stay about 10 dB below it (only the crunch may come close)"""
    def rms(x, w): c = np.concatenate([[0], np.cumsum(x ** 2)]); k = int(w * SR / 2); i = np.arange(0, len(x), 48); return np.sqrt((c[np.minimum(i + k, len(x))] - c[np.maximum(i - k, 0)]) / (2 * k))
    V, F = rms(v, .30), rms(fx.mean(1), .30); t = np.arange(len(V)) * 48 / SR; V = np.maximum.reduce([np.roll(V, j) for j in range(-150, 151, 25)])
    g = np.where(V > .012, np.minimum(1, ratio * V / np.maximum(F, 1e-6)), 1.0); g = np.minimum.reduce([np.roll(g, j) for j in range(-120, 121, 20)])
    for a, b in free: g[(t > a) & (t < b)] = .68
    k = np.hanning(261); k /= k.sum(); g = np.convolve(np.pad(g, 130, "edge"), k, "valid"); return fx * np.interp(np.arange(len(v)), np.arange(len(g)) * 48, g)[:, None]
if __name__ == "__main__":
    v = load(VOICE); v = np.concatenate([v, np.zeros(max(0, N - len(v)))])[:N]; fx = np.stack([L, R], 1); n = int(.02 * SR); lev = np.sqrt(np.convolve(v ** 2, np.ones(n) / n, "same")); tgt = np.where(lev > .02, .45, 1.0)[::48]; s = 1.0; G = np.empty(len(tgt)); a, rl = math.exp(-48 / (.03 * SR)), math.exp(-48 / (.28 * SR))
    for i, x in enumerate(tgt): c = a if x < s else rl; s = c * s + (1 - c) * x; G[i] = s
    fx *= np.interp(np.arange(N), np.arange(len(G)) * 48, G)[:, None]; fx = under(.5 * np.tanh(fx / .5), v); save(f"{out}/fx.wav", fx); mix = fx + v[:, None]; pk = np.abs(mix).max(); save(f"{out}/voice_sfx.wav", mix / max(1, pk / .95)); m = music(); m = m / np.sqrt((m[np.abs(m).sum(1) > 1e-4] ** 2).mean()) * .09; save(f"{out}/music.wav", m); db = lambda x: round(20 * math.log10(np.sqrt((x ** 2).mean()) + 1e-9), 1); print("voice", db(v), "fx", db(fx), "music", db(m), "peak", round(pk, 2))
