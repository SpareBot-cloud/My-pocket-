#!/usr/bin/env python3
"""usage: pli_sound.py <outdir>   -- sound of the Plimsoll line Short (times = seconds of the voice, 53.4 s)
 voice_sfx.wav (stereo) : voice + effects; effects stay under the voice and duck when it speaks
 music.wav              : own music, no credit needed: dark strings and harp in D minor, a stop before the foot stamp, then F major when the line is painted
Effects: earshot (learned from public-domain recordings), music: own notes played by FluidSynth with the FluidR3 sound font (MIT). Listening notes: 02-videos/plimsoll/SOUND.md"""
import sys, os, json, math, subprocess, struct
import numpy as np
SR = 48000; out = os.path.abspath(sys.argv[1]); here = os.path.dirname(os.path.abspath(__file__)); root = os.path.dirname(here); END = 53.4; N = int(END * SR); rg = np.random.default_rng(1876); ES = os.environ.get("ES", "earshot"); VOICE = f"{root}/engine/public/plimsoll/voice.wav"; esd = f"{out}/es"; os.makedirs(esd, exist_ok=True)
def save(p, x):                                                                                      # float wav, mono or stereo
    import wave; x = np.atleast_2d(x.T).T; w = wave.open(p, "wb"); w.setnchannels(x.shape[1]); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(x, -1, 1) * 32767).astype("<i2").tobytes()); w.close()
def load(p, ch=1): return np.frombuffer(subprocess.check_output(["ffmpeg", "-loglevel", "error", "-i", p, "-f", "f32le", "-ac", str(ch), "-ar", str(SR), "-"]), "<f4").astype(np.float64).reshape(-1, ch).squeeze()
def lp(x, hz): X = np.fft.rfft(x); f = np.fft.rfftfreq(len(x), 1 / SR); return np.fft.irfft(X / (1 + (f / hz) ** 4), len(x))
hp = lambda x, hz: x - lp(x, hz); nrm = lambda x: x / max(1e-9, np.abs(x).max()); rms = lambda x: x / max(1e-9, np.sqrt((x ** 2).mean()))
def fade(x, a=.01, b=.05): x = x.copy(); na, nb = max(1, int(a * SR)), max(1, int(b * SR)); x[:na] *= np.linspace(0, 1, na); x[-nb:] *= np.linspace(1, 0, nb); return x
def pitch(x, k): n = int(len(x) / k); return np.interp(np.arange(n) * k, np.arange(len(x)), x)      # k > 1 higher and shorter
POOL = {"rocks": ("waves/rocks", 0), "sand": ("waves/sand", 0), "gale": ("wind/gale", 0), "open": ("wind/open", 0), "murmur": ("cafe/busy", 0), "cheer": ("crowd/cheer", 0), "cheer2": ("crowd/cheer", 3), "boo": ("crowd/boo", 0), "st1": ("step/stone", 0), "st2": ("step/stone", 2), "st3": ("step/concrete", 1), "fb1": ("step/floorboard", 0), "fb2": ("step/floorboard", 2), "chain": ("chain/rattle", 0), "chain2": ("chain/rattle", 2), "slam": ("door/slam", 0), "boom": ("boom/door", 0), "creak": ("door/creak", 0), "floor": ("floor/creak", 0), "swing": ("swing/creak", 0), "pen": ("pen/ballpoint", 0), "pencil": ("pencil/write", 0), "broom": ("broom/sweep", 0), "pen2": ("pen/ballpoint", 2), "drop": ("water/drop", 0), "plunge": ("splash/plunge", 0), "big": ("splash/big", 0), "small": ("splash/small", 0), "small2": ("splash/small", 3), "pour": ("water/pour", 0), "bub": ("bubble/rise", 0), "coins": ("coins/floor", 0), "coins2": ("coins/handful", 0), "heavy": ("land/heavy", 0), "wood": ("land/wood", 0), "bag": ("bag/drop", 0), "stapler": ("stapler/press", 0), "drawer": ("drawer/wood", 0), "paper": ("paper/page", 0), "slidep": ("slide/paper", 0), "horn": ("ship_horn/blast", 0), "stamp": ("stamp/press", 0), "bell": ("bell/desk", 0), "saw": ("saw/wood", 0)}
COOK = {"gull": "seagull", "ship": "wooden ship creaking"}
S = {}
for n, (sid, sd) in POOL.items():
    p = f"{esd}/{n}.wav"
    if not os.path.exists(p): subprocess.run([ES, "make", sid.replace("/", " "), "--sound", sid, "-o", p] + (["--seed", str(sd)] if sd else []), check=True, capture_output=True)
    S[n] = nrm(load(p))
for n, q in COOK.items():
    p = f"{esd}/{n}.wav"
    if not os.path.exists(p): subprocess.run([ES, "make", q, "-o", p], check=True, capture_output=True)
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
def bp(x, a, b): return hp(lp(x, b), a)
def far(x, k=.35, n=.9):                                                                             # a bare stone room
    t = np.arange(int(n * SR)) / SR; ir = rg.standard_normal(len(t)) * np.exp(-t * 5.5); ir = lp(ir, 2600); m = len(x) + len(ir); w = np.fft.irfft(np.fft.rfft(x, m) * np.fft.rfft(ir, m), m); return fade(np.r_[x, np.zeros(len(ir))] + k * nrm(w) * np.abs(x).max(), .002, .2)
def scrape(d, k, lo, hi, n="pen"): x = S[n]; r = pitch(x, k); z = np.tile(r, int(math.ceil(d * SR / len(r))) + 1)[:int(d * SR)]; return fade(nrm(bp(z, lo, hi)), .03, .08)
# ---------------------------------------------------------------- effects along the story
# sea and wind: harbour / storm / dock / cell (none) / fog / office (none) / cliff / Parliament (none) ...
H = lambda a, b, v=1.0: [(a, v), (b, v)]
def sea(a, b, n, v, lowk, pan=0.0): x = bed(n, a - .06, b + .06, [(a - .06, 0), (a, v), (b, v), (b + .06, 0)], lowk); put(a - .06, x, 0, pan); put(a - .06, np.roll(x, int(.31 * SR)) * .5, 0, -.8 if pan >= 0 else .8)
sea(0, 5.05, ["sand"], .030, 2200); sea(5.05, 9.32, ["rocks", "gale"], .085, 3600); sea(9.32, 11.62, ["sand"], .024, 1600); sea(14.86, 17.05, ["gale", "rocks"], .052, 1500); sea(21.70, 24.46, ["open", "sand"], .036, 2400)
sea(32.17, 42.34, ["sand"], .026, 2400); sea(42.34, 45.18, ["sand"], .022, 2000); sea(45.18, 49.06, ["rocks", "open"], .044, 2600); sea(49.06, END, ["sand"], .030, 2600)
# 1 quay: cuffs and steps on stone
for i in range(7): put(.10 + i * .46, pitch(peak(("st1", "st2", "st3")[i % 3]), .95 + .05 * (i % 2)), -19 - (i % 2) * 2, (-.4, .3, .1)[i % 3])
put(.20, hp(onset("chain"), 900), -20, -.2); put(1.75, hp(onset("chain2"), 900), -22, .2); put(3.50, fade(S["gull"][:int(1.5 * SR)], .02, .3), -21, .5)
# 2 storm: creaking hull, water thrown at the side, buckets
put(5.0, S["ship"], -17, 0); put(5.35, peak("big"), -12, .5); put(6.25, peak("plunge"), -14, -.5); put(7.05, peak("big"), -14, -.3)
for t in (7.72, 8.42, 9.02): put(t, pitch(peak("small"), .9), -14, -.3 if t != 8.42 else .4)
put(5.9, bp(S["pour"], 300, 4000)[:int(2.5 * SR)], -24, .1)
# 3 chalk on the planks, 4 cell door and scratches on the wall
for a, d in ((9.42, .50), (9.96, .42), (10.42, .26), (10.74, .28)): put(a, scrape(d, .85, 300, 9000, "pencil"), -10, .1); put(a, pitch(peak("stamp"), 1.5), -21, .1)
put(11.60, far(pitch(onset("slam"), .82), .5), -9, .4); put(11.63, far(pitch(onset("boom"), .9), .4), -10, .4); put(11.9, far(hp(onset("chain2"), 1200)[:int(.5 * SR)], .5), -24, .4)
for a in (12.10, 13.05, 13.65): put(a, far(scrape(.34, .7, 400, 9000, "pencil"), .25, .5), -13, -.3)
put(14.42, far(onset("drop"), .7), -17, .5)
# 5 fog: a bell on the buoy, ship's timbers far away
for t, g in ((15.05, 0), (16.05, -4)): put(t, far(lp(pitch(onset("bell"), .33), 1800), .4, 1.4), -19 + g, .3)
put(15.2, lp(S["ship"], 900)[:int(1.8 * SR)], -20, -.3)
# 6 owner: the toy ship goes down in the tank, gold on the desk
put(20.25, pitch(peak("small2"), 1.1), -15, -.4); put(20.42, onset("bub"), -14, -.4); put(20.86, pitch(onset("bub"), .85), -17, -.4)
put(21.02, onset("coins"), -11, .2); put(21.12, fade(S["coins2"][:int(1.0 * SR)], .01, .4), -13, .35)
put(22.3, fade(S["gull"][:int(1.4 * SR)], .02, .3), -25, -.6)
# 8 Parliament: low talk, steps, the stamp, then uproar
x = bed(["murmur"], 24.42, 28.55, [(24.42, 0), (24.5, 1), (25.85, .9), (26.2, .15), (27.2, .2), (27.9, 1.1), (28.5, 1.2), (28.55, 0)], 2400); put(24.42, x * .030, 0, -.4); put(24.42, np.roll(x, 9000) * .030, 0, .4)
for i, t in enumerate((24.62, 24.90, 25.17, 25.44, 25.70)): put(t, pitch(peak(("fb1", "fb2")[i % 2]), .92), -15, 0)
put(26.22, pitch(peak("heavy"), .85), -2, 0); put(26.24, pitch(peak("wood"), .8), -4, 0); put(26.27, far(lp(pitch(onset("boom"), .7), 900), .7), -6, 0)
put(27.86, fade(S["boo"], .12, .3)[:int(.75 * SR)], -17, 0)
# 9 printing press (one beat = one turn of the small wheel), paper, crowd
for i in range(8):
    t = 28.54 + i * .245; put(t, lp(pitch(peak("stapler"), .55), 2600), -14 - (i % 2) * 3, .4); put(t + .12, lp(pitch(peak("drawer"), 1.5)[:int(.14 * SR)], 1500), -17, .2)
put(28.98, onset("paper"), -11, -.4); put(30.42, fade(S["cheer"][:int(1.85 * SR)], .05, .25), -17, -.4); put(30.47, fade(S["cheer2"][:int(1.8 * SR)], .08, .25), -18, .4)
# 10, 11 the brush: one long stroke, then round the ring
put(32.60, scrape(1.36, 1.0, 250, 7000, "broom"), -14, .1); put(34.40, scrape(.96, 1.15, 250, 7000, "broom"), -14, 0); put(33.9, fade(S["gull"][:int(1.3 * SR)], .02, .3), -27, .6)
for i in range(4): put(36.06 + i * .22, lp(pitch(peak("stamp"), .8 + .07 * i), 3000), -12 - i, -.3 + .25 * i)
# 12 loading: chain of the crane, the load lands, the hull goes down
put(37.80, lp(onset("chain"), 3500)[:int(.8 * SR)], -18, 0); put(38.58, pitch(peak("heavy"), .8), -9, 0); put(38.60, pitch(peak("bag"), .8), -9, 0); put(38.85, lp(S["ship"], 1500)[:int(2.6 * SR)], -18, 0); put(39.02, pitch(peak("plunge"), .85), -16, .2)
put(40.30, pitch(peak("small"), .85), -19, .2); put(41.48, pitch(onset("swing"), 1.1)[:int(.6 * SR)], -17, .2); put(41.55, lp(onset("chain2"), 4000)[:int(.35 * SR)], -19, .3)
put(43.1, fade(S["gull"][:int(1.5 * SR)], .02, .3), -25, .5)
# 14 today: a far horn, big water at the bow; 15 boxes
put(45.45, far(fade(lp(S["horn"], 5000)[:int(1.9 * SR)], .05, .6), .10), -15, .3); put(47.45, pitch(peak("big"), .8), -15, -.3); put(48.45, pitch(peak("plunge"), .8), -16, .3)
for i, t in enumerate((49.62, 50.28, 50.86, 51.34)): put(t - .04, pitch(peak("wood"), 1.12 - .05 * i), -9 - (i == 3) * 2, 0); put(t - .03, lp(pitch(peak("drawer"), .9), 2500), -13, 0); put(t + .03, pitch(peak(("small", "small2")[i % 2]), 1.1), -16, (-.3, .3)[i % 2])
put(52.35, pitch(onset("bub"), .9), -21, 0)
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
BAR = 2.16
def music():
    """25 bars of 6/8, 2.16 s each (bar 10 = Plimsoll, 15 = the line of paint, 21 = today)"""
    CH = [(38, 62, 65, 69), (38, 62, 65, 69), (34, 58, 62, 65), (43, 58, 62, 67), (38, 62, 65, 69), (45, 57, 61, 64), (34, 58, 62, 65), (43, 58, 62, 67), (43, 58, 62, 67), (45, 57, 61, 64),
          (38, 62, 65, 69), (41, 60, 65, 69), (45, 57, 61, 64), (34, 58, 62, 65), (36, 60, 64, 67), (41, 60, 65, 69), (36, 60, 64, 67), (38, 62, 65, 69), (34, 58, 62, 65), (41, 60, 65, 69), (36, 60, 64, 67), (41, 60, 65, 69), (34, 58, 62, 65), (43, 58, 62, 67), (36, 60, 65, 67)]
    C = []; D = []
    for b, (lo, *up) in enumerate(CH):
        t = b * BAR; hot = b >= 15; v = (40 if b < 2 else 46 if b < 10 else 50 if b < 15 else 48); C.append((t, BAR + .25, 0, lo, v + 6)); C += [(t + .03 * i, BAR + .2, 0, n - (0 if hot else 12 * (i == 2)), v - 4) for i, n in enumerate(up)]
        pat = (up[0], up[1], up[2], up[1] + (12 if hot else 0), up[2], up[1]) if b not in (8, 9) else (lo + 12, None, up[0], None, up[1], None)
        for i, n in enumerate(pat):
            if n: C.append((t + i * BAR / 6, .5, 1 if b not in (8, 9) else 2, n + (12 if hot else 0), (48 if i in (0, 3) else 38) + (4 if b in (8, 9) else 0)))      # harp; plucked strings for the smug owner
        if 2 <= b < 7 or 10 <= b < 15: D += [(t, 1, 3, 41, 62 if b < 10 else 70), (t + BAR / 2, .8, 3, 41, 44)]
    for t, d, n, v in ((1.1, 1.0, 69, 44), (2.16, 1.4, 65, 42), (3.6, .7, 67, 42), (4.32, 2.0, 65, 46), (6.5, 1.0, 62, 48), (7.5, 1.1, 67, 50), (8.64, 2.0, 65, 48), (10.8, 2.0, 64, 46), (12.96, 1.4, 62, 44), (14.4, .7, 65, 42), (15.12, 2.0, 62, 42)): C.append((t, d, 4, n - 12, v))                       # cello tune
    for t, d, n, v in ((21.6, 1.1, 62, 50), (22.7, 1.0, 65, 52), (23.76, 1.9, 69, 56), (27.9, 1.1, 74, 54), (29.0, 1.1, 70, 52), (30.24, 1.0, 72, 56), (31.3, 1.0, 76, 58), (32.4, 1.9, 77, 60), (34.56, 1.0, 76, 54), (35.6, 1.0, 72, 52), (36.72, 1.9, 74, 54), (38.9, 1.0, 70, 52), (39.9, 1.0, 74, 52), (41.04, 1.9, 72, 54), (43.2, 1.0, 72, 50), (44.2, 1.1, 76, 54), (45.36, 1.9, 77, 60), (47.52, 1.0, 74, 54), (48.6, .9, 77, 54), (49.68, 1.6, 74, 48), (51.84, 1.5, 72, 46)): C.append((t, d, 4 if t < 32 else 5, n, v))
    a = play("strings", C, {0: 48, 1: 46, 2: 45, 4: 42, 5: 73}); b = play("drums", D, {3: 116}); w = np.interp(np.arange(N) / SR, [0, 25.55, 25.75, 26.55, 27.0, 52.4, 53.4], [1, 1, 0, 0, 1, 1, 0]); return b * w[:, None], a * w[:, None]
if __name__ == "__main__":
    v = load(VOICE); v = np.concatenate([v, np.zeros(max(0, N - len(v)))])[:N]; fx = np.stack([L, R], 1); n = int(.02 * SR); lev = np.sqrt(np.convolve(v ** 2, np.ones(n) / n, "same")); g = np.ones(N); a = np.exp(-1 / (.03 * SR)); rl = np.exp(-1 / (.28 * SR)); tgt = np.where(lev > .02, .42, 1.0)[::48]; s = 1.0; G = np.empty(len(tgt)); a, rl = a ** 48, rl ** 48
    for i, x in enumerate(tgt): c = a if x < s else rl; s = c * s + (1 - c) * x; G[i] = s
    g = np.interp(np.arange(N), np.arange(len(G)) * 48, G); fx *= g[:, None]; fx = .5 * np.tanh(fx / .5); np.save(f"{out}/fx.npy", fx.astype(np.float32)); save(f"{out}/fx.wav", fx); mix = fx + v[:, None]; pk = np.abs(mix).max(); save(f"{out}/voice_sfx.wav", mix / max(1, pk / .95))
    dr, st = music(); q = lambda x: np.sqrt((x[np.abs(x).sum(1) > 1e-4] ** 2).mean() + 1e-12); m = dr / q(dr) * .05 + st / q(st) * .085; save(f"{out}/music.wav", m); db = lambda x: round(20 * math.log10(np.sqrt((x ** 2).mean()) + 1e-9), 1); print("voice", db(v), "fx", db(fx), "music", db(m), "peak", round(pk, 2))
