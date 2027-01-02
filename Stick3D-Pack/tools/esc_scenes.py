"""What happens in every shot of the escape fire Short: who stands where, which pose, where the fire is, what the camera does. Times are seconds of the voiceover.
python esc_scenes.py cards <json> = list of all people pictures needed (for the Remotion comp EscCards)     drawing: esc_comp.py"""
import os, sys, math, json, hashlib
import numpy as np, cv2
import esc_comp as E
from esc_comp import H, fbm, vn, sm, A3, Fire, Card, SC
CARDS = os.environ.get("CARDS", os.path.expanduser("~/.cache/esc/cards")); INF = 1e9
SHOTS = [("S1", 0, 4.70), ("S2", 4.70, 10.98), ("S3", 10.98, 15.90), ("S4", 15.90, 17.70), ("S5", 17.70, 23.70), ("S6", 23.70, 25.42), ("S6b", 25.42, 30.10), ("S7", 30.10, 32.45), ("S8", 32.45, 37.80), ("S9", 37.80, 42.00), ("S10", 42.00, 47.95), ("S11", 47.95, 50.10), ("S12", 50.10, 54.20), ("S13", 54.20, 56.30), ("S14", 56.30, 63.70), ("S15", 63.70, 67.30)]
WORDS = json.load(open(os.environ.get("WORDS", os.path.join(E.HERE, "../02-videos/escape-fire/words.json"))))
e01 = lambda t, a, b: float(sm((t - a) / (b - a))); lerp = lambda a, b, k: a + (b - a) * k; h = lambda x, y: float(H(np.array(float(x)), np.array(float(y))))
q = lambda v, s=1.0: round(round(v / s) * s, 3) + 0.0
def talk(t): i = int(t * 15); return any(w["start"] - 0.02 < t < w["end"] for w in WORDS) and (i * 7919) % 5 > 1
blink = lambda t, o=0: int(t * 30 + o * 37) % 97 < 3
def key(s): return hashlib.md5(json.dumps(s, sort_keys=True).encode()).hexdigest()[:14]
NEED = {}
def st(o, **s): return dict(o=o, s=s)                                                                  # standing pose
def rn(o, dist, dir=1, **s): return dict(o=o, run=1, dir=dir, walk=q((dist / 0.0175) % 124.0, 6.2) % 124.0, s=s)   # run: distance in metres -> step
def wk(o, dist, dir=1, **s): return dict(o=o, dir=dir, walk=q((dist / 0.0175) % 61.4, 3.07) % 61.4, s=s)
def up(o, dist, **s):                                                                                # running away from the camera (back view): knees and feet come up in turn
    p = math.sin(2 * math.pi * round(dist / 1.9 * 12) / 12); return dict(o=o, s=dict(lift=[q(13 * max(0, p), .5), q(13 * max(0, -p), .5)], bob=q(-1.6 * abs(p), .2), lean=q(2.2 * p, .2), l=[q(-15 - 2 * p, .5), q(44 + 9 * p, .5)], r=[q(15 - 2 * p, .5), q(44 - 9 * p, .5)], lh="fist", rh="fist", **s))
KNEEL = dict(rigid=True, bob=20, rl=[80, 0], ll=[-4, 88])
def kneel(k, **s): z = lambda a, b: q(lerp(a, b, k), 0.5); return dict(rigid=True, bob=q(20 * k, .4), rl=[z(3, 80), z(0, 0)], ll=[z(3, -4), z(0, 88)], **s)
def hand(s, side="r", dx=0.0, dy=0.0):
    """wrist of a standing pose in body parts (across, up), 1 = body height"""
    s = s["s"]; a, b = s.get(side, [14, 40] if side == "r" else [-14, 40]); b -= s.get("bob", 0); a += dx; b += dy; w = math.radians(s.get("lean", 0)); return (a * math.cos(w) + b * math.sin(w)) / 100, (b * math.cos(w) - a * math.sin(w)) / 100
def front(y0, v, amp=3.0, sc=9.0, seed=2): return lambda x, y: (y - y0 + amp * 2 * (fbm(x / sc, y / sc, seed, 3) - 0.5)) / v
def plume(rg, xs, ys, n, hh, w, op, sp=(0.10, 0.2), lean=0.35, tall=0.0):
    """puffs along a line; tall = they are stacked up to that height (a smoke wall)"""
    o = []
    for _ in range(n): z = rg.uniform(0, 1) ** 1.2 * tall; o.append((rg.uniform(*xs), rg.uniform(*ys) + lean * z, z, hh * rg.uniform(.75, 1.3), w * rg.uniform(.8, 1.3), rg.random() * 9, rg.uniform(*sp), op * rg.uniform(.75, 1.1) * (1 - .35 * z / max(tall, 1)), lean * rg.uniform(.6, 1.4), rg.uniform(-.1, .1)))
    return o
class F:                                                                                             # everything one frame needs
    def __init__(s, **k): s.view = (1.0, .5, .5); s.people = []; s.fires = []; s.plumes = []; s.sun = 1.0; s.sky = 1.0; s.glow = 1.0; s.haze = {}; s.sparks = []; s.focus = None; s.blur = 0; s.exp = 0.38; s.roll = 0; s.shake = (0, 0); s.wind = 1.0; s.match = None; s.extra = []; s.heat = 2.6; s.clouds = 0.25; s.smcol = (0.62, 0.56, 0.50); s.__dict__.update(k)
    def man(s, spec, x, y, **k): k0 = key(spec); NEED[k0] = spec; s.people.append((k0, spec, x, y, k))
def shake(t, a): return (a * (vn(t * 7, 1.5, 3) - 0.5) * 2, a * (vn(t * 8, 7.5, 5) - 0.5) * 2)
CREW = ["c1", "c2", "c3", "c4", "c5"]
TOOL = lambda i, sd="r": [None, dict(kind="shovel", side=sd, a=32), dict(kind="pulaski", side=sd, a=28), None, dict(kind="shovel", side=sd, a=24)][i % 5]
# ================================================================ the shots
def S1(t):
    k = e01(t, 0.35, 1.75); z = lerp(2.35, 1.05, k) + 0.05 * e01(t, 1.8, 4.7); f = F(view=(z, lerp(0.60, 0.50, k), lerp(0.60, 0.50, k)), focus=2.95, blur=lerp(11, 3.0, k), shake=shake(t, 2.5)); low = e01(t, 3.05, 3.62); s = kneel(1, mood="flat", look=[q(lerp(.55, .5, low), .05), q(lerp(.15, .9, low), .05)], lean=q(5 + 7 * low, .5), r=[q(lerp(25, 31, low), .5), q(lerp(68, 44, low), .5)], er="down", rh="fist", l=[-10, 46], lh="relaxed", blink=blink(t, 2)); sp = st("dodge", **s); f.man(sp, 0, 0, fire=0.9 + 0.12 * math.sin(t * 19), firedir=(0.1, -1, 0.1)); f.match = (0, 0, sp, 1 - e01(t, 3.8, 3.95), e01(t, -0.3, 0.14))
    f.fires = [("main", 0.85), ("match", 1.0)]; f.plumes = PL["S1"]; f.sparks = [dict(n=150, seed=3, src=lambda g: np.stack([np.sin(g * 12.9) * 7, -7 - 5 * np.abs(np.sin(g * 7.3)), H(np.sin(g * 12.9) * 7, -9) + 3 * np.abs(np.sin(g * 3.7))], 1), rise=3.0, size=0.045, wind=(0.4, 2.2), life=3.0)]; f.glow = 1.1; f.sun = 0.92; return f
def S2(t):
    u = t - 4.70; f = F(view=(1.03 + 0.10 * u / 6.3, 0.53, 0.52), shake=shake(t, 1.2), haze=dict(base=1 / 1100)); rg = np.random.default_rng(8); i = 0
    for r in range(4):
        for c in range(4): x, y = -9 + c * 4.6 + rg.uniform(-1.5, 1.5), -9 + r * 5.5 + rg.uniform(-2.2, 2.2); v = rg.uniform(1.5, 2.1); w = "dodge" if i == 15 else "red" if i == 9 else CREW[i % 5]; f.man(rn(w, y + v * u + 40, 1, mood="worry", tool=TOOL(i)), x, y + v * u, h=2.7, soft=0.3); i += 1
    f.fires = [("main", 0.8)]; f.plumes = PL["S2"]; f.glow = 1.3; f.heat = 1.2; return f
def S3(t):
    f = F(view=(1.22 + 0.12 * e01(t, 11, 15.9), .5, .44), shake=shake(t, 5 + 5 * e01(t, 13, 15.9)), focus=7, blur=1.4); f.fires = [("main", 1.0)]; f.plumes = PL["S3"]; f.glow = 1.0; f.sun = 0.85; f.exp = -.25 * e01(t, 14.2, 15.4)
    f.sparks = [dict(n=220, seed=4, src=lambda g: np.stack([np.sin(g * 12.9) * 3.5, -2 + 5 * np.sin(g * 7.3), H(np.sin(g * 12.9) * 3.5, -2 + 5 * np.sin(g * 7.3)) + 0.4], 1), rise=2.6, size=0.022, wind=(0.3, 2.4), life=2.2)]; return f
LANE = [(-3.2, 2.6, "c1", 0), (-1.1, 1.7, "red", 0), (1.0, 0.9, "c2", 1), (-2.2, -0.6, "c3", 2), (0.3, -1.4, "c4", 4), (-4.6, 0.6, "c5", 1), (0.1, -3.6, "c1", 2), (-5.8, -2.0, "c3", 0), (-3.0, -3.8, "c2", 4), (1.4, -4.4, "c5", 0)]
def S4(t):
    u = t - 15.90; f = F(view=(1.06, .5, .5), shake=shake(t, 7), focus=5.5, blur=3.5)
    for x, y, w, n in LANE: y = y - 1.0 + 3.3 * u; f.man(rn(w, y + 30 + x, 1, mood="scared", look=[.6, 0], tool=TOOL(n), sweat=n % 2 == 0), x, y, fire=0.7, firedir=(0, -1, .1))
    f.fires = [("main", 0.9)]; f.plumes = PL["S4"]; f.glow = 1.2; f.sun = 0.95; f.sparks = [dict(n=130, seed=5, src=lambda g: np.stack([-3 + np.sin(g * 12.9) * 6, -9 + 2 * np.sin(g * 7.3), H(-3 + np.sin(g * 12.9) * 6, -9) + 2], 1), rise=2.4, size=0.03, wind=(0.3, 3.5), life=2.4)]; return f
def S5(t):
    f = F(view=(1.03 + 0.10 * e01(t, 19.3, 21.0), .5, .52), shake=shake(t, 2), focus=5.0, blur=3.5); y = -3.4 + 3.4 * (1 - (1 - min(1, max(0, (t - 17.3) / 2.2))) ** 1.7); k = e01(t, 19.55, 20.0); lo = e01(t, 20.75, 21.15); ba = e01(t, 21.9, 22.5)
    if t < 19.2: sp = rn("dodge", y + 20, 1, mood="flat", look=[.8, 0], sweat=True) if t < 18.9 else wk("dodge", y + 20, 1, mood="flat", look=[.8, 0], sweat=True)
    else:
        str_ = e01(t, 20.12, 20.26) * (1 - e01(t, 20.5, 20.8)); r = [lerp(lerp(14, 24, k), 33, lo), lerp(lerp(40, 60, k), 38, lo)]; r = [r[0] + 5 * str_ - 4 * ba, r[1] + 5 * str_ + 14 * ba]; sp = st("dodge", **kneel(k, mood="flat", look=[q(lerp(.8, .6, k), .1), q(lerp(.1, .8, k) - .3 * ba, .1)], lean=q(6 * k + 5 * lo - 6 * ba, .5), r=[q(r[0], .5), q(r[1], .5)], rh="fist", l=[q(lerp(-14, 12, k * (1 - lo)), .5), q(lerp(40, 58, k * (1 - lo)), .5)], lh="fist" if k > .5 and lo < .5 else "relaxed", blink=blink(t, 1)))
    f.man(sp, 0, y, fire=0.25 + 1.0 * e01(t, 21.3, 22.0), firedir=(0, 1, 0) if t > 21.2 else (0, -1, 0))
    for i, (x, y0, w) in enumerate(((-4.6, -6.2, "c2"), (-6.4, -5.0, "red"), (-8.2, -3.5, "c4"))): a = min(1, max(0, (t - 18.2 - i * .3) / 2.4)); yy = y0 + 5.6 * (1 - (1 - a) ** 1.5); f.man(rn(w, yy + 30, 1, mood="scared", look=[.7, 0]) if a < .9 else st(w, mood="shock", look=[.9, .1], r=[13, 42], blink=blink(t, i)), x, yy, fire=.3)
    if t > 20.05: f.match = (0, y, sp, 1 - e01(t, 21.3, 21.5), e01(t, 20.17, 20.34))
    f.fires = [("main", 0.9), ("small", 1.0)]; f.plumes = PL["S5"]; f.glow = 1.1; return f
def S6(t):
    f = F(view=(1.03, .5, .5), shake=shake(t, 2.5), focus=6.0, blur=3.0); w = math.sin((t - 23.75) * 2 * math.pi * 1.55); f.man(st("dodge", mood="flat", look=[-.8, 0], talk=int(t * 10) % 3 > 0, l=[q(-27 + 3 * w, .5), q(78 + 8 * w, .5)], el="down", lh="open", r=[q(30, .5), q(56 - 3 * w, .5)], rh="point", lean=q(1.5 * w, .5), bob=q(.5 * w, .2)), 0.0, 0.55, fire=.9, firedir=(0, 1, .1))
    for i, (x, y0, c) in enumerate(((0.5, -2.65, "red"), (-1.1, -2.6, "c1"), (-2.6, -2.7, "c3"))): a = min(1, max(0, (t - 23.5) / 1.3)); yy = y0 + 2.0 * a * (2 - a) / 1; f.man(rn(c, yy + 30, 1, mood="shock", look=[.8, 0], sweat=True) if a < .8 else st(c, mood="shock", look=[.9, 0], l=[-14, 42], r=[14, 44]), x, yy, fire=.4, firedir=(0, -1, 0))
    f.fires = [("small", 1.0), ("main", .8)]; f.plumes = PL["S6"]; f.glow = 1.1; return f
def S6b(t):
    k = e01(t, 26.9, 27.5); go = max(0.0, t - 29.16); f = F(view=(lerp(1.05, 1.24, k) - .1 * e01(t, 29.2, 29.8), lerp(.5, .53, k), lerp(.5, .5, k)), shake=shake(t, 2.5 + 2 * e01(t, 28.15, 28.3)), focus=-1, blur=5.5); sh = e01(t, 28.12, 28.24) * (1 - e01(t, 28.95, 29.15)); ta = 28.2 < t < 28.95 and talk(t)
    look = e01(t, 25.6, 25.9); a = 2.2 * go + 2.2 * go * go; turn = e01(t, 26.55, 26.95)
    f.man(rn("red", 2 + a, 1, mood="angry", look=[.7, 0], **({"fear": 1.7} if ta else {})) if go > 0 else st("red", mood="angry" if t > 27.2 else "shock", look=[q(lerp(.1, 0, k), .1), -.1], **({"fear": 1.8} if ta else {}), l=[q(lerp(-16, -25, sh), .5), q(lerp(46, 84, sh), .5)], el="up" if sh > .5 else "down", lh="open", r=[q(lerp(15, 30, sh), .5), q(lerp(45, 60, sh), .5)], er="down", rh="open", lean=q(4 * sh, .5), sweat=True, blink=blink(t, 3)), 0.05 - 0.9 * a * .55, 0.0 + a * .9, fire=.95, firedir=(0, -1, .1))
    g2, g3 = max(0, t - 29.45), max(0, t - 29.6); b2, b3 = 2 * g2 * g2 + 1.5 * g2, 2 * g3 * g3 + 1.5 * g3
    tp = e01(t, 25.85, 26.1) * (1 - e01(t, 27.0, 27.3)); f.man(rn("c1", 1 + b2, 1, mood="scared", look=[.6, 0]) if g2 > 0 else st("c1", mood="shock" if t < 27.9 else "worry", look=[q(lerp(0, -.9, look) + .9 * turn, .1), 0], l=[q(lerp(-14, -15, tp), .5), q(lerp(40, 84, tp) + 1.5 * tp * math.sin(t * 15), .5)], el="up" if tp > .4 else "down", lh="point" if tp > .4 else "relaxed", r=[14, 41], blink=blink(t, 5), sweat=True), 0.78 - .3 * b2, -0.75 + .8 * b2, fire=.9, firedir=(0, -1, .1))
    f.man(rn("c4", 1 + b3, 1, mood="scared", look=[.6, 0]) if g3 > 0 else st("c4", mood="worry", look=[q(.9 * look - .9 * turn, .1), 0], l=[-13, 43], r=[14, 42], rh="fist", tool=dict(kind="shovel", side="r", a=16), blink=blink(t, 7)), -1.0 - .3 * b3, -0.55 + .8 * b3, fire=.9, firedir=(0, -1, .1))
    f.man(st("c3", mood="scared", look=[0, .1], l=[-13, 44], r=[13, 44], blink=blink(t, 9), sweat=True), 0.3, -2.0, fire=.9, firedir=(0, -1, .1)); f.man(st("c5", mood="scared", look=[-.2, 0], l=[-13, 44], r=[13, 44], blink=blink(t, 11)), -0.42, -2.3, fire=.9, firedir=(0, -1, .1))
    f.fires = [("main", .72)]; f.plumes = PL["S6b"]; f.glow = 1.2; f.sun = .92; f.sparks = [dict(n=120, seed=6, src=lambda g: np.stack([np.sin(g * 12.9) * 6, -7 - 3 * np.abs(np.sin(g * 7.3)), H(np.sin(g * 12.9) * 6, -8) + 2.0], 1), rise=2.8, size=0.04, wind=(0.3, 2.6), life=2.6)]; return f
def S7(t):
    u = t - 30.10; f = F(view=(1.03 + .05 * u / 2.35, .5, .5), shake=shake(t, 3), focus=4.5, blur=2.2); rg = np.random.default_rng(21); f.man(st("dodge", mood="flat", look=[q(lerp(.7, 0, e01(t, 31.0, 31.5)), .1), 0], l=[-14, 41], r=[14, 41], bob=q(.4 * math.sin(t * 4), .2), blink=blink(t, 4)), -.28, 0, fire=.6, firedir=(0, -1, .05))
    for i in range(15): w = "redB" if i == 2 else CREW[i % 5] + "B"; x, y = -5.5 + (i * 2.63) % 12.5 + rg.uniform(-.6, .6), 2.6 + i * 1.25 + rg.uniform(-.4, .4); x = x - 1.6 if abs(x + .4) < 1.0 and y < 7 else x; v = rg.uniform(2.6, 3.4); y += v * u; f.man(up(w, y + i * .37, tool=TOOL(i, "l" if i % 2 else "r")), x, y)
    f.fires = []; f.plumes = PL["S7"]; f.glow = .6; f.sparks = [dict(n=60, seed=7, src=lambda g: np.stack([np.sin(g * 12.9) * 3, -3 + 2 * np.sin(g * 7.3), H(np.sin(g * 12.9) * 3, -3) + .6], 1), rise=1.6, size=.018, wind=(.3, 3.0), life=2.6)]; return f
def slerp(a, b, k): a, b = np.array(a, float), np.array(b, float); a /= np.linalg.norm(a); b /= np.linalg.norm(b); w = math.acos(np.clip(a @ b, -1, 1)); return a if w < 1e-4 else (math.sin((1 - k) * w) * a + math.sin(k * w) * b) / math.sin(w)
SLOPE = lambda a: np.array([math.sin(a), math.cos(a) * .873, math.cos(a) * .488])
def S8(t):
    f = F(view=(1.03 + .17 * e01(t, 34.5, 37.8), .5, .52), shake=shake(t, 2), focus=8.0, blur=1.5); d = min(4.0, max(0, (t - 32.35) * 1.55)); y = -3.1 + d; k = e01(t, 35.15, 35.65); l = e01(t, 35.7, 36.25) ** 1.3
    if d < 4.0 - 1e-6: f.man(up("dodgeB", d * 1.35) if 0 else dict(o="dodgeB", s=dict(lift=[q(7 * max(0, math.sin(d * 5.2)), .5), q(7 * max(0, -math.sin(d * 5.2)), .5)], bob=q(-.8 * abs(math.sin(d * 5.2)), .2), lean=q(1.5 * math.sin(d * 5.2), .3), l=[q(-15, .5), q(41 + 4 * math.sin(d * 5.2), .5)], r=[15, q(41 - 4 * math.sin(d * 5.2), .5)])), 0, y, fire=.5, firedir=(0, .2, 0))
    elif l <= 0: f.man(st("dodgeB", bob=q(13 * k, .5), ll=[q(30 * k, 1), q(-38 * k, 1)], rl=[q(30 * k, 1), q(-38 * k, 1)], l=[q(lerp(-15, -20, k), .5), q(lerp(41, 50, k), .5)], r=[q(lerp(15, 20, k), .5), q(lerp(41, 50, k), .5)], lean=0), 0, y, fire=.4, firedir=(0, .2, 0))
    else: f.man(st("dodgeB", bob=q(13 * (1 - l), .5), ll=[q(30 * (1 - l) + 6 * l, 1), q(-38 * (1 - l) + 6 * l, 1)], rl=[q(30 * (1 - l) + 6 * l, 1), q(-38 * (1 - l) + 6 * l, 1)], l=[q(lerp(-20, -15, l), .5), q(lerp(50, 95, l), .5)], r=[q(lerp(20, 15, l), .5), q(lerp(50, 95, l), .5)], el="up", er="up", lh="flat", rh="flat"), 0, y - .15 * l, up=slerp((0, 0, 1), SLOPE(-.75), min(1, l)), z=.13 * l, soft=.25, dust=.15 * e01(t, 36.1, 36.8), front=1.2 * l, lit=1 + .35 * l, lie=l)
    f.fires = [("ring", 1.0)]; f.plumes = PL["S8"] + [(.1, .9, .05, 1.2 + 1.5 * e01(t, 36.2, 37.2), 1.6 + 1.6 * e01(t, 36.2, 37.2), 3.3, .5, .22 * e01(t, 36.18, 36.3) * (1 - e01(t, 36.6, 37.7)), .3, 0)] * (t > 36.15); f.sun = .95; f.sparks = [dict(n=90, seed=8, src=lambda g: np.stack([np.sin(g * 12.9) * 3.4, 2 + 3.5 * np.sin(g * 7.3), H(np.sin(g * 12.9) * 3.4, 2 + 3.5 * np.sin(g * 7.3)) + .1], 1), rise=1.3, size=.02, wind=(.2, .9), life=2.6)]; return f
def S9(t):
    f = F(view=(1.03 + .24 * e01(t, 38.3, 41.9), .5, lerp(.5, .5, 0)), shake=shake(t, 3 + 5 * e01(t, 39.4, 40.0)), haze=dict(base=1 / 2500, low=0)); f.man(st("dodgeB", ll=[6, 6], rl=[6, 6], l=[-15, 95], r=[15, 95], el="up", er="up", lh="flat", rh="flat"), .8, 8.3, h=3.0, up=SLOPE(-.5), z=.15, soft=.5, dust=.15, front=1.5, lit=1.4, lie=1); f.fires = [("main", 1.0)]; f.plumes = PL["S9"]; f.glow = 1.5; f.heat = 3
    f.sparks = [dict(n=240, seed=9, src=lambda g: np.stack([np.sin(g * 12.9) * 15, -14 + 6.5 * (t - 37.8) + 4 * np.sin(g * 7.3), H(0, -14 + 6.5 * (t - 37.8)) + 2 + 2 * np.abs(np.sin(g * 3.1))], 1), rise=5.0, size=.07, wind=(.5, 4.0), life=2.0, spread=1.3)]; return f
FOOD = [("A", 0), ("L3", 42.62), ("L2", 43.72), ("L1", 44.36), ("L0", 45.02)]                          # the plate gets emptier at these seconds
def S10(t):
    y0 = 104.0; f = F(view=(1.04 + .07 * e01(t, 42.0, 45.3) - .06 * e01(t, 45.4, 46.2), .5, .5), shake=(0, 0), haze=None, focus=3.0, blur=3.0, exp=.15); f.var = [v for v, a in FOOD if t >= a][-1]; ph = q((t * 1.25) % 1.0, 1 / 24)
    bite = max([1 - abs(t - a - .16) / .22 for _, a in FOOD[1:]] + [0]); bite = max(0, bite); load = any(a - .42 < t < a + .18 for _, a in FOOD[1:]) or t < 42.6; dip = max([e01(t, a - .60, a - .42) * (1 - e01(t, a - .30, a - .02)) for _, a in FOOD[1:]] + [0]); chew = 0 if t > 45.5 else (bite if bite > .05 else .28 * max(0, math.sin(t * 24)) * (t > 42.8)); full = e01(t, 45.25, 45.6)
    f.man(dict(o="flame", s=dict(t=ph, look=[q(lerp(.1, .55, e01(t, 45.6, 45.9)), .1), q(lerp(.75, -.05, full), .1)], chew=q(chew, .1), smile=1, lids=q(.6 * full * (1 - .6 * e01(t, 46.9, 47.2)), .1), puff=q(max(full, .6 * (t > 42.8)), .2), l=[q(lerp(-24, -12, full), .5), q(lerp(40, 32, full), .5)], r=[q(lerp(lerp(25 - 15 * bite, 22, dip), 14, full), .5), q(lerp(lerp(50 + 10 * bite, 32, dip), 32, full), .5)], rh="fist" if full < .5 else "open", lh="relaxed" if full < .5 else "open", squash=q(.6 * full, .1), **(dict(fork=q(-8 - 26 * bite + 60 * dip, 2), grass=bool(load and bite < .8)) if full < .5 else {}))), -.52 * 0 + .47, y0 - .98, h=1.42, z=.60, lit=1.0, fire=0, emit=.55)
    k = 1 - (1 - e01(t, 45.42, 46.1)) ** 2; sh = e01(t, 46.95, 47.2)
    if t > 45.35: f.man(dict(o="flame", s=dict(t=q((ph + .4) % 1, 1 / 24), fire2=True, look=[q(lerp(-.1, .2, sh), .1) if t > 46.4 else .5, q(lerp(-.1, .8, e01(t, 46.3, 46.5)) - .7 * sh, .1)], brow=q(lerp(0, 1, e01(t, 46.5, 46.8)), .2), smile=q(lerp(.9, -.6, e01(t, 46.5, 46.8)), .1), chew=q(.55 * (1 - abs(t - 46.72) / .18) if abs(t - 46.72) < .18 else 0, .1), l=[q(lerp(-20, -34, sh), .5), q(lerp(38, 54 + 2 * math.sin(t * 12) * 0, sh), .5)], r=[q(lerp(20, 34, sh), .5), q(lerp(38, 54, sh), .5)], lh="open", rh="open")), lerp(-2.6, -.62, k), y0 - 1.15, h=2.0, z=.42, lit=1.0, emit=.55)
    f.lamp = [(np.array([.4, y0 - .6, h(.4, y0) + 1.3]), 1.1)] + ([(np.array([lerp(-2.6, -.62, k), y0 - .7, h(0, y0) + 1.5]), 1.6)] if t > 45.35 else []); return f
def S11(t):
    f = F(view=(1.03 + .08 * (t - 47.95) / 2.15, .5, .5), shake=shake(t, 1.2), focus=2.9, blur=2.5); f.var = os.environ.get("S11V", "A"); f.fires = [("dying", 1.0)]; f.plumes = PL["S11"]; f.sun = 1.0; f.glow = .9; return f
def S12(t):
    u = t - 50.10; f = F(view=(1.04 + .10 * u / 4.1, .5, .5), shake=shake(t, 1)); f.plumes = PL["S12"]; f.haze = dict(base=1 / 1600); f.wind = .5
    for w, a, x1, y1 in (("c1", 51.75, .55, 93.3), ("c4", 52.55, -1.15, 92.9)):
        k = min(1, max(0, (t - a) / 1.55)); k = k * (2 - k) if k < 1 else 1.0; y = lerp(87.9, y1, k); g = e01(y, 90.6, y1); sp = wk(w, y * 1.15, 1 if x1 > -.45 else -1, mood="worry", look=[.2, .2], sweat=True, lean=0) if k < .97 else st(w, mood="worry", look=[q(.5 * math.sin((t - a) * 1.5), .1), q(.2, .1)], l=[-13, 42], r=[13, 42], bob=q(.7 * math.sin(t * 7), .3), blink=blink(t, 3 + int(x1 * 9)), sweat=True); f.man(sp, lerp(-.45, x1, g), y, dust=.25)
    return f
def S13(t):
    k = 1 - e01(t, 54.45, 55.55); f = F(view=(1.03 + .07 * e01(t, 54.2, 56.3), .5, .5), shake=shake(t, 1.2), focus=3.6, blur=4); b = k * (1 - .0); f.man(st("bare", **kneel(b, mood="flat" if t < 55.3 else "flat", look=[0, q(lerp(-.3, .7, k), .1)], lean=q(10 * k, .5), r=[q(lerp(14, 26, k), .5), q(lerp(41, 44, k), .5)], rh="fist" if k > .5 else "relaxed", l=[q(lerp(-14, -16, k), .5), q(lerp(41, 38, k), .5)], blink=blink(t, 8) or t < 54.5)), 0, 0, dust=.5); f.plumes = PL["S13"]; f.sparks = [dict(n=150, seed=10, col=(.55, .54, .52), src=lambda g: np.stack([np.sin(g * 12.9) * .32, -.05 + .1 * np.sin(g * 7.3), H(np.sin(g * 12.9) * .32, 0) + .5 + 1.1 * np.abs(np.sin(g * 3.7))], 1), rise=-.35, size=.012, wind=(.25, .1), life=1.4, spread=.12)]; return f
def S15(t):
    f = F(view=(1.12 - .09 * e01(t, 63.7, 67.3), .5, .5), shake=shake(t, 1.0), focus=5.4, blur=1.5); f.man(st("bareB", l=[-14, 41], r=[14, 41], bob=q(.4 * math.sin(t * 3), .2)), 0, 0, dust=.45, fire=.25, firedir=(0, 1, .3)); f.fires = [("main", .9)]; f.plumes = PL["S15"]; f.glow = .8; return f
def S14f(t, pdir):
    """ranger's desk: finished Blender pictures (closed book, stamp, turning pages, title page) with a 2D camera on top"""
    import OpenEXR
    def rd(n): c = OpenEXR.File(f"{pdir}/S14/{n}.exr").parts[0].channels; a = (c.get("RGB") or c.get("RGBA")).pixels.astype(np.float32); return a
    st = 58.30; i = int(round(t * 30)); a = rd("C0") if t < st + .04 else rd("C1") if t < FLIP[0] else rd("END") if i > int(FLIP[1] * 30) else rd(f"f{i:04d}"); H0, W0 = a.shape[:2]
    if st < t >= FLIP[0] and i <= int(FLIP[1] * 30):                      # page-turn frames hold only the book: the rest is the END picture
        m = np.zeros((H0, W0), np.float32); m[int(.23 * H0):int(.69 * H0), :int(.87 * W0)] = 1; m = cv2.GaussianBlur(m, (0, 0), .004 * H0)[..., None]; a = a[..., :3] * m + cv2.resize(rd("END")[..., :3], (W0, H0), interpolation=cv2.INTER_AREA) * (1 - m)
    k1, k2 = e01(t, 56.3, 58.1), e01(t, 59.6, 60.7); z = lerp(lerp(1.16, 1.52, k1), 1.05, k2); z = lerp(z, 1.80, e01(t, 62.2, 63.3)) + .03 * e01(t, 63.2, 63.8); cx = lerp(lerp(.53, .600, k1), .46, k2); cx = lerp(cx, .73, e01(t, 62.2, 63.3)); cy = lerp(lerp(.50, .52, k1), .52, k2); cy = lerp(cy, .52, e01(t, 62.2, 63.3)); sk = math.exp(-max(0, t - st) * 9) * (t > st) * 7
    def cut(a, dy=0.0, sc=1.0):
        z = globals()["_z"] * sc; k = E.W / W0 * z; A = np.array([[1 / k, 0, _c[0] * W0 - E.W / 2 / k], [0, 1 / k, _c[1] * H0 - E.HH / 2 / k - dy * H0]]); A[0, 2] = min(max(A[0, 2], 0), W0 - E.W / k) if sc == 1 else A[0, 2]; A[1, 2] = min(max(A[1, 2], 0), H0 - E.HH / k) if dy == 0 and sc == 1 else A[1, 2]; return cv2.warpAffine(a, A, (E.W, E.HH), flags=(cv2.INTER_AREA if k < .7 else cv2.INTER_LINEAR) | cv2.WARP_INVERSE_MAP, borderMode=cv2.BORDER_REPLICATE if a.shape[2] == 3 else cv2.BORDER_CONSTANT)
    globals()["_z"], globals()["_c"] = z, (cx, cy); C = cut(a[..., :3])
    d = -.55 * (1 - e01(t, 57.85, st) ** 1.6) if t < st + .10 else -.60 * e01(t, st + .10, st + .62)
    if 57.8 < t < st + .65:
        s = cut(rd("ST"), d); al = np.clip(s[..., 3:], 0, 1); g = cut(np.pad(np.zeros((H0, W0, 3), np.float32), ((0, 0), (0, 0), (0, 1)))) if 0 else None; shd = cv2.GaussianBlur(cut(rd("ST")[..., 3:].repeat(4, 2))[..., 0], (0, 0), (4 + 60 * abs(d)) * SC); C = C * (1 - .55 * shd * math.exp(-abs(d) * 5))[..., None]; C = C * (1 - al) + s[..., :3]
    rg = np.random.default_rng(4); m = np.zeros((E.HH, E.W), np.float32)                          # dust in the window light
    for i in range(46): x = (rg.random() + .012 * t * (rg.random() - .3) * 4) % 1; y = (rg.random() - .010 * t * rg.random() * 3) % 1; cv2.circle(m, (int(x * E.W * 8), int(y * E.HH * .75 * 8)), int((.8 + 2.2 * rg.random() ** 3) * SC * 8), float(.25 + .5 * rg.random()), -1, cv2.LINE_AA, 3)
    C = C + cv2.GaussianBlur(m, (0, 0), 1.4 * SC)[..., None] * A3(1.0, .88, .66) * .34; return E.finish(E.bloom(C, .10, 1.1), 0, (0, sk), .80)
FLIP = (59.95, 62.35)
# ================================================================ fire and smoke of every place
def circ(x, y, yc, R, seed=4): return np.hypot(x, y - yc) - R * (1 + .16 * (fbm(np.arctan2(y - yc, x) * 1.5 + 9, 3.0 + 0 * x, seed, 3) - .5) * 2)
def places(n):
    """fires of a place: name -> (ground arrival function or None, Fire)"""
    r = np.random.default_rng(5); o = {}; T = {}
    if n == "S1":
        a = T["main"] = front(-15.5, 1.6, 2.2); o["main"] = Fire(a, (-20, 20, -30, -6), 1.25, 8.5, 4.5, seed=1, t0=0, t1=5, cap=330)
        b = T["small"] = lambda x, y: np.where((y > .22) & (y < .75) & (x < -.52) & (x > -2.4), 3.72 + np.hypot(x + .72, y - .45) / .95 + .3 * vn(x * 4, y * 4, 3), INF); o["match"] = Fire(b, (-2.4, -.5, .25, .75), .13, .50, 3, clips=("low0", "low1"), seed=2, t1=5, cap=70)
    if n == "S2": a = T["main"] = front(-38, 1.6, 5, 14); o["main"] = Fire(a, (-75, 30, -62, -18), 2.3, 7.0, 7, seed=3, t0=0, t1=12, cap=420)
    if n == "S3": a = T["main"] = lambda x, y: 10.6 + front(-10, 3.0, 1.6, 4)(x, y); o["main"] = Fire(a, (-9, 9, -18, 3.2), .55, 2.9, 1.7, seed=4, t0=10.9, t1=16, cap=420, lean=.35)
    if n == "S4": a = T["main"] = lambda x, y: 15.5 + front(-11.5, 2.6, 2, 6)(x, y); o["main"] = Fire(a, (-26, 12, -26, -3), 1.15, 6.0, 3.5, seed=5, t0=15.8, t1=17.8, cap=330, lean=.35)
    if n in ("S5", "S6"):
        a = T["main"] = lambda x, y: 17 + front(-26, .9, 3, 9)(x, y); o["main"] = Fire(a, (-60, 2, -48, -14), 2.0, 8.0, 9, seed=6, t0=17, t1=26, cap=260)
        b = T["small"] = lambda x, y: np.where((y < .95 + .75 * (vn(x * 1.1, 0 * y, 5) - .5) + .3 * (vn(x * 4.5, 0 * y, 11) - .5)) | (x > 1.0 + .5 * vn(y * 2.5, 0 * x, 9)), INF, 21.24 + np.hypot((x - .1) * .8, y - 1.02) / .72 + .9 * (vn(x * 2.2, y * 2.2, 6) - .5)); o["small"] = Fire(b, (-6, 1.5, .95, 6), .2, .85, 1.9, clips=("low0", "low1", "wall0"), seed=7, t1=26, cap=330, lean=.35)
    if n == "S6b": a = T["main"] = lambda x, y: 25 + front(-11, .85, 1.8, 6)(x, y); o["main"] = Fire(a, (-16, 16, -24, -4), 1.0, 7.0, 6, seed=8, t0=25, t1=30.2, cap=330)
    if n == "S8": b = T["ring"] = lambda x, y: np.where(y < -1.55 + .7 * vn(x * 1.1, 0 * y, 8), INF, 29.2 + np.hypot(x * 1.15, (y + .6) * .62) / .95 + .9 * (vn(x * 1.3, y * 1.3, 6) - .5)); o["ring"] = Fire(b, (-9, 9, -1.6, 15), .36, 1.15, 1.3, clips=("low0", "low1", "wall1"), seed=9, t0=32, t1=38, cap=420, lean=.4)
    if n == "S9":
        C = lambda x, y: circ(x, y, 9.5, 7.2)
        def a(x, y): d = C(x, y); b = front(-11, 6.4, 3.0, 7)(x, y) + 37.5; lag = np.where(y > 9.5, np.clip(7.5 - np.abs(x), 0, 9) * .16, 0); return np.where(d < 0, -50.0, b + lag + .25 * np.exp(-d / 1.5))
        T["main"] = a; o["main"] = Fire(lambda x, y: np.where(C(x, y) < .25, INF, a(x, y)), (-19, 19, -26, 36), .95, 4.6, 1.25, seed=10, t0=37.8, t1=42.1, cap=520, lean=.75, foot=.35)
    if n == "S11": b = T["dying"] = lambda x, y: np.where(y < .12 + .22 * (fbm(x * 2, y * 2, 6, 3) - .5), 0.0, INF); o["dying"] = Fire(lambda x, y: 47.2 + .35 * vn(x * 3, y * 3, 2), (-1.0, .9, -.95, .0), .17, .50, 3.1, clips=("low0", "low1"), seed=11, cap=60)
    if n == "S15": a = T["main"] = lambda x, y: np.where(y > 52, 63 + front(74, 2.4, 6, 12)(x, y), 0.0); o["main"] = Fire(a, (-60, 60, 52, 97), 2.1, 11.0, 5, seed=12, t0=63.5, t1=67.5, cap=300, lean=.2)
    if n == "S12": T["all"] = lambda x, y: np.where(y < 95.0 + 5 * (fbm(x / 2.6, y / 2.6, 8, 4) - .5), 0.0, INF)
    if n == "S13": T["all"] = lambda x, y: 0.0 * x
    return T, o
def _pl():
    g = np.random.default_rng
    wall = lambda sd, xs, ys, n, tall, size=12, op=.8, lean=.3: plume(g(sd), xs, ys, n, size, size * .85, op, (.06, .13), lean, tall)
    return dict(S1=plume(g(1), (-17, 17), (-22, -14), 14, 12, 9, .8) + wall(2, (-32, 32), (-50, -24), 34, 30, 13), S2=plume(g(3), (-75, 25), (-56, -36), 30, 20, 15, .62, (.06, .12), .5) + wall(4, (-90, 20), (-110, -55), 34, 40, 24, .6), S3=plume(g(5), (-9, 9), (-16, -9), 10, 9, 7, .75) + wall(6, (-25, 25), (-40, -20), 30, 30, 13), S4=plume(g(7), (-22, 8), (-20, -13), 12, 12, 9, .8) + wall(8, (-40, 15), (-45, -22), 32, 34, 13),
        S5=wall(9, (-60, -6), (-46, -26), 40, 30, 13), S6=wall(9, (-60, -6), (-46, -26), 40, 30, 13) + plume(g(31), (-3, 1.0), (1.2, 2.4), 6, 2.4, 1.2, .2, (.3, .5)), S6b=plume(g(10), (-14, 14), (-18, -11), 12, 12, 9, .85) + wall(11, (-28, 28), (-42, -20), 34, 32, 13), S7=wall(13, (-50, 50), (96, 130), 10, 30, 20, .22),
        S8=plume(g(14), (-4.5, -1.6), (-.6, 6), 9, 2.2, 1.5, .15, (.22, .4)) + plume(g(24), (1.6, 4.5), (-.6, 6), 9, 2.2, 1.5, .15, (.22, .4)) + plume(g(15), (-6, 6), (7, 13), 12, 6, 4.5, .55, (.15, .25)), S9=plume(g(16), (-17, 17), (-26, -12), 10, 8, 8, .5, (.2, .3), .9), S11=plume(g(17), (-.6, .8), (-.8, -.05), 9, 2.2, .16, .07, (.3, .5), .85) + plume(g(18), (-14, -5), (-9, 2), 7, 6, 5, .3, (.1, .2)), S12=plume(g(19), (-20, 14), (60, 84), 12, 8, 7, .3, (.05, .1)), S13=plume(g(20), (-9, 9), (2, 13), 12, 3.2, 3.0, .35, (.1, .2)) + wall(23, (-40, 40), (40, 80), 10, 20, 16, .22),
        S15=wall(21, (-60, 60), (86, 100), 44, 42, 16, .8, .12) + plume(g(22), (-12, 10), (2, 22), 16, 3.0, 2.6, .3, (.12, .2)))
PL = _pl()
_ST = {}
def setup(n, pdir, var=None):
    if (n, var) not in _ST:
        b = f"{pdir}/{n}B.npz"; a = f"{pdir}/{n}{var or 'A'}.npz"
        if var and not os.path.exists(a): a = f"{pdir}/{n}A.npz"
        p = E.Plate(a if os.path.exists(a) else b, b if os.path.exists(a) else None); p.only_b = not os.path.exists(a); T, o = places(n)
        for k, fn in T.items(): p.add(k, fn)
        _ST.clear(); _ST[(n, var)] = (p, T, o)
    return _ST[(n, var)]
def match(P, C, m):
    """wooden match with a small flame, held in the right hand: (x, y, pose, size, flare)"""
    x, y, sp, k, fl = m
    if k <= 0: return C
    o = np.array([x, y, h(x, y) + .02]); v = P.c - o; r = np.cross((0, 0, 1), v); r /= np.linalg.norm(r); a, b = hand(sp, "r", 1.5, 2.5); H_ = 1.75; wp = lambda a, b: o + r * a * H_ + np.array([0, 0, b * H_]); p0, p1 = P.proj(wp(a, b)), P.proj(wp(a + .030, b + .070)); ln = math.hypot(p1[0] - p0[0], p1[1] - p0[1]); w = max(1.2, ln * .085); q_ = lambda p: (int(p[0] * 16), int(p[1] * 16)); M = np.zeros(C.shape[:2], np.uint8)
    for c, ww in ((A3(.012, .01, .01), w * 1.75), (A3(.95, .66, .36), w)): M[:] = 0; cv2.line(M, q_(p0), q_(p1), 255, max(1, int(round(ww))), cv2.LINE_AA, 4); u = (M / 255.0)[..., None].astype(np.float32); C = C * (1 - u) + c * u
    M[:] = 0; cv2.circle(M, q_(p1), int(w * 1.05 * 16), 255, -1, cv2.LINE_AA, 4); u = (M / 255.0)[..., None].astype(np.float32); C = C * (1 - u) + A3(.25, .03, .02) * u
    if fl <= 0: return C
    im = E.clip("low0")[m_i(x, y) % 90] if 0 else None; hh = ln * (1.5 + 1.5 * max(0, 1 - abs(fl - .55) * 2.2)) * k; X, Y = np.meshgrid(np.arange(C.shape[1], dtype=np.float32), np.arange(C.shape[0], dtype=np.float32)); cx, cy = p1[0], p1[1] + w; v = (cy - Y) / hh; ti = m_t; sw = .10 * math.sin(ti * 9) + .05 * math.sin(ti * 23); u = (X - cx) / hh - sw * np.clip(v, 0, 1.2) ** 2; half = .20 * np.sqrt(np.clip(v, 0, 1)) * (1 - np.clip(v, 0, 1)) ** .75 * 1.9 + 1e-4; b1 = np.clip(1.25 - np.abs(u) / half, 0, 1) * (v > 0) * (v < 1); b1 = b1 * b1 * (3 - 2 * b1); core = np.clip(1.0 - np.abs(u) / (half * .6), 0, 1) * np.clip(1.1 - np.abs(v - .30) * 2.4, 0, 1); C = C * (1 - .55 * b1[..., None]) + b1[..., None] * A3(6.5, 2.3, .28) + core[..., None] * A3(6, 4.6, 2.2)
    r2 = (X - cx) ** 2 + (Y - cy + hh * .4) ** 2; return C + np.exp(-r2 / (2 * (hh * 1.1) ** 2))[..., None] * A3(1.0, .42, .09) * .55 * (1 + .12 * math.sin(ti * 31))
m_t = 0.0
def frame(n, t, pdir):
    """one finished picture"""
    global m_t; m_t = t
    if n == "S14": return S14f(t, pdir)
    f = globals()[n](t); p, T, fires = setup(n, pdir, getattr(f, "var", None)); P = p.view(*f.view); sun = E.SUN(); Su, Sk, al = P.sun, P.sky, P.alb; X, Y = np.meshgrid(np.arange(P.w, dtype=np.float32), np.arange(P.h, dtype=np.float32)); d = E.wave(P, t, f.wind); pb = 0.0
    for k in T: pb = np.maximum(pb, E.burnt(P, k, t, {"S3": .5, "S9": .5}.get(n, 1.0)))
    if not p.only_b and np.max(pb) > 0:
        w = pb[..., None]
        if hasattr(P, "sunB"): Su, Sk, P.alb_ = Su * (1 - w) + P.sunB * w, Sk * (1 - w) + P.skyB * w, al * (1 - w) + P.albB * w; al = P.alb_
        else: g = Su.mean(-1, keepdims=True), Sk.mean(-1, keepdims=True); Su, Sk, al = Su * (1 - w) + g[0] * .13 * w, Sk * (1 - w) + g[1] * .16 * w, al * (1 - .85 * w)
    if d is not None: Su, Sk, al = (E.sway(a, d, X, Y) for a in (Su, Sk, al))
    cards = []
    for k0, sp, x, y, kw in f.people:
        fl = f"{CARDS}/{k0}.png"
        if not os.path.exists(fl): continue
        kw = dict(kw); lie = kw.pop("lie", 0); cards.append(Card(E.png(fl), P, x, y, **kw)); cards[-1].lie = lie
    k = np.ones((P.h, P.w), np.float32) * f.sun
    if f.clouds: q_ = 8; c = fbm(P.P[::q_, ::q_, 0] / 34 + 5, P.P[::q_, ::q_, 1] / 34 - t * .05, 12, 3); k *= 1 - f.clouds * cv2.resize(sm((c - .45) / .2).astype(np.float32), (P.w, P.h))
    for c in cards:
        if c.h * P.f / max(c.d, .5) > 18 * SC: k = k * c.shadow(sun)
    lamps = [x for nm, g in f.fires for x in [(a, b * g) for a, b in fires[nm].lights(t)]]; Pl = P; P.alb0, P.alb = P.alb, al; C = Su * k[..., None] + Sk * f.sky
    lamps = lamps + [(p_, v * 60) for p_, v in getattr(f, 'lamp', [])]
    if lamps: C = C + E.firelight(P, lamps, .05 * f.glow)
    P.alb = P.alb0
    if n in ("S8", "S9", "S11", "S15", "S13", "S3", "S5", "S6", "S1"): g = np.clip(pb, 0, 1) * (P.ground < .4) * ~P.skym; em = vn(P.P[..., 0] * 13, P.P[..., 1] * 13, 4) if g.max() > 0 else 0; C = C + (g * np.clip(em - .87 - .07 * np.sin(t * 5 + em * 60), 0, 1) * np.exp(-np.clip(t - np.where(P.m[list(T)[0]] > 1e8, t, P.m[list(T)[0]]), 0, 30) / 2.5))[..., None] * A3(22, 5, .6) if not isinstance(em, int) else C   # glowing embers in fresh ash
    if f.haze is not None: C = E.drift(P, C, t, None, (.56, .66, .79), **{**dict(base=1 / 2000, low=.006, top=2.2), **f.haze})
    items = [(c.d, lambda C, c=c: c.draw(C, D, amb=(.92 * f.sky, .88 * f.sky, .84 * f.sky))) for c in cards] + E.smoke_items(P, t, f.plumes, glow=f.glow, col=f.smcol); D = np.minimum(P.z, 5e3).copy()
    for nm, g in f.fires: fires[nm].gain = g; items += fires[nm].items(P, t)
    for d_, fn in sorted(items, key=lambda v: -v[0]): fn(C)
    if f.match: C = match(P, C, f.match)
    for s in f.sparks: C = E.sparks(P, C, t, **s)
    lum = C.max(-1); C = E.shimmer(C, np.clip(lum - 1.6, 0, 1), t, f.heat) if f.fires else C
    if f.focus == -1: f.focus = cards[0].d                                                                # sharp on the first person
    if f.focus and f.blur: C = E.dof(C, D, f.focus, f.blur)
    C = E.bloom(C); return E.finish(C, f.roll, f.shake, f.exp)
def main(a):
    if a[0] == "cards":
        NEED.clear()
        for n, t0, t1 in SHOTS:
            for q_ in a[2:] or [n]:                                                                # "S5" = the whole shot, "S5@19,20.5" = these seconds
                if q_.split("@")[0] == n and n in globals():
                    for x in ([float(v) for v in q_.split("@")[1].split(",")] if "@" in q_ else [i / 30 for i in range(int(round(t0 * 30)), int(round(t1 * 30)))]): globals()[n](x)
        json.dump(NEED, open(a[1], "w")); print(len(NEED), "people pictures"); return
    pdir, out, n = a[:3]; os.makedirs(out, exist_ok=True); import time; t0, t1 = next(s[1:] for s in SHOTS if s[0] == n); ts = [float(x) for x in a[3:]] or [i / 30 for i in range(int(round(t0 * 30)), int(round(t1 * 30)))]; wi, wn = int(os.environ.get("PART", 0)), int(os.environ.get("PARTS", 1))
    for j, t in enumerate(ts):
        fn = f"{out}/f{int(round(t * 30)):04d}.jpg"
        if j % wn != wi or (len(a) < 4 and os.path.exists(fn)): continue
        z = time.time(); E.save(fn, frame(n, t, pdir)); print(n, round(t, 2), round(time.time() - z, 1), "s", flush=True)
if __name__ == "__main__": main(sys.argv[1:])
