#!/usr/bin/env python3
"""What happens in every shot of the Plimsoll line Short: who stands where, how the ship and the water move, what gets painted, what the camera does. Times are seconds of the voiceover.
python pli_scenes.py cards <json> [S5@19,20.5 ...]  = list of the people pictures needed (tools/pli_cards.py draws them)
python pli_scenes.py <plates dir> <out dir> <shot> [t ...]   no times = every picture of the shot, 30 a second (fNNNN.jpg); env SCALE (0.5 = quick look) PART PARTS"""
import os, sys, math, json, hashlib, time
import numpy as np, cv2
import pli_comp as P, esc_comp as E
from pli_comp import A3, SC
from escground import vn, sm
CARDS = os.environ.get("CARDS", os.path.expanduser("~/.cache/pli/cards")); HERE = os.path.dirname(os.path.abspath(__file__)); QZ = 1.15
SHOTS = [("S1", 0, 3.34), ("S2a", 3.34, 5.05), ("S2b", 5.05, 6.95), ("S2c", 6.95, 9.32), ("S3", 9.32, 11.62), ("S4", 11.62, 14.86), ("S5", 14.86, 17.05), ("S6", 17.05, 21.70), ("S7", 21.70, 24.46), ("S8", 24.46, 28.52), ("S9a", 28.52, 30.45), ("S9b", 30.45, 32.17), ("S10", 32.17, 34.40), ("S11", 34.40, 36.0), ("S11b", 36.0, 37.76), ("S12a", 37.76, 39.88), ("S12b", 39.88, 42.34), ("S13", 42.34, 45.18), ("S14a", 45.18, 47.20), ("S14b", 47.20, 49.06), ("S15", 49.06, 53.40)]
e01 = lambda t, a, b: float(sm((t - a) / (b - a))); lerp = lambda a, b, k: a + (b - a) * k; q = lambda v, s=.5: round(round(v / s) * s, 3) + 0.0
def outback(t, a, b): k = min(1, max(0, (t - a) / (b - a))) - 1; return 1 + 2.7 * k ** 3 + 1.7 * k ** 2
blink = lambda t, o=0: int(t * 30 + o * 37) % 97 < 3
def key(s): return hashlib.md5(json.dumps(s, sort_keys=True).encode()).hexdigest()[:14]
NEED = {}; DRY = [False]; PL = [""]; _IM = {}
def st(o, hold=None, **s): return dict(o=o, s=s, **({"hold": hold} if hold else {}))
def wk(o, dist, dir=1, hold=None, h=1.75, **s): return dict(o=o, dir=dir, walk=q((dist / h * 100) % 61.44, 1.024), s=s, **({"hold": hold} if hold else {}))
def to(x, z, p, h=1.75, back=.07):
    """hand target in body parts for a world point p = (x, z); the tool in the hand sticks out by `back` metres"""
    dx, dz = p[0] - x, p[1] - z; sx, sz = dx, dz - .66 * h; l = math.hypot(sx, sz) + 1e-6; k = max(0, l - back) / l; return [q((sx * k) / h * 100, .25), q((sz * k + .66 * h) / h * 100, .25)]
def img(spec):
    k = key(spec); NEED[k] = spec
    if DRY[0]: return None
    if k not in _IM: _IM[k] = E.png(f"{CARDS}/{k}.png"); len(_IM) > 400 and _IM.pop(next(iter(_IM)))
    return _IM[k]
class Stop(Exception): pass
class Set:
    """one frame: the place, the people on it, ships, water"""
    def __init__(s, n, t, zoom=1.03, cx=.5, cy=.5, lit=((1.5, 1.4, 1.25), (.75, .80, .88)), plate=None):
        s.n, s.t, s.lit, s.men, s.z = plate or n, t, lit, [], (zoom, cx, cy); s.v = None if DRY[0] else P.place(f"{PL[0]}/{s.n}_bg.npz").view(zoom, cx, cy); s.ships = []; s.mir = None
    def man(s, spec, x, y, z=QZ, h=1.75, cast=True, **k):
        im = img(spec)
        if not DRY[0]: c = P.Person(im, s.v, x, y, h=h, z=z, **k); c.cast = cast; s.men.append(c)
    def go(s, sun=1.0, sky=1.0):
        """the place with the people's shadows"""
        if DRY[0]: raise Stop
        v = s.v; sh = np.ones(v.z.shape, np.float32); az = P.SKYS[s.n][3:5]; d = E.SUN(*az)
        for c in s.men:
            if c.cast: sh = np.minimum(sh, c.shadow(d))
        s.C = (v.sun * sh[..., None] * sun + v.sky * (1 - .42 * (1 - sh))[..., None] * sky).astype(np.float32); s.D = v.z.copy(); v._D = s.D; return s
    def people(s, only=None):
        z = s.v.z; s.v.z = s.D                                                                         # ships and waves in front hide them too
        for c in sorted(s.men, key=lambda c: -c.d): c.draw(s.C, s.D, *s.lit)
        s.v.z = z; s.men = []
    def ship(s, layer="ship", c=(0, 0, 1), up=0.0, turn=0.0, side=0.0, scale=1.0, decals=(), deck=(), fogcol=None, fogk=0.0, mirror=True):
        """a moving layer; decals = functions(view, picture), deck = [(spec, x, y, z, more)] people who ride on it"""
        ms = [(img(d[0]), d) for d in deck]
        k_ = s.v.f / s.v.proj(np.array(c, float))[2]; need = (abs(up) + abs(side)) * k_ + (abs(math.sin(math.radians(turn))) + abs(1 - scale)) * 1100 * SC; sh = P.Ship(f"{PL[0]}/{s.n}_{layer}.npz").start(*s.z, pad=int(need // 40 + 1) * 40 if need > 1 else 0)
        for f in decals: f(sh.v, sh.C)
        for im, d in sorted(ms, key=lambda m: -m[1][2]): P.Person(im, sh.v, *d[1:3], z=d[3], **(d[4] if len(d) > 4 else {})).put(sh.C, sh.D, sh.a, *s.lit)
        if fogk: sh.C[:] = sh.C * (1 - fogk) + A3(*fogcol) * sh.a[..., None] * fogk
        A, Am = P.ride(s.v, c, up, turn, side, scale); sh.draw(s.C, s.D, A)
        if mirror and s.v.mir is not None and sh.v.mir is not None: s.mir = P.mirror_mix(s.v, sh, Am) if s.mir is None else _mm(s.mir, sh, Am)
        return A
    def sea(s, W, **k): P.Sea(s.n, W, **k).draw(s.v, s.C, s.D, s.t, s.v.mir if s.mir is None else s.mir)
    def end(s, exposure=0.0, shake=(0, 0), roll=0.0, focus=None, blur=0, bloom=.16, th=1.3, vig=.26, sat=1.08, haze=None):
        C = s.C
        if haze: C = P.fog(s.v, C, s.D, *haze)
        if focus and blur: C = E.dof(C, s.D, focus, blur)
        return E.finish(E.bloom(C, bloom, th), roll=roll, shake=shake, exposure=exposure, vig=vig, sat=sat)
def _mm(m, sh, Am): B = type("B", (), {"mir": m}); return P.mirror_mix(B, sh, Am)
def shake(t, a): return (a * (vn(t * 7, 1.5, 3) - 0.5) * 2, a * (vn(t * 8, 7.5, 5) - 0.5) * 2)
# ---------------------------------------------------------------- paint and chalk on surfaces that face the camera
def light_on(v): k = 7 * max(SC, .5); g = lambda a: cv2.GaussianBlur(a, (0, 0), k); return g(v.sun + v.sky) / np.maximum(g(v.alb), .012)
def decal(v, C, tex, x0, z1, w, h, col=(.54, .53, .50), y=None, k=1.0, tol=.9):
    """tex = alpha 0..1 (or colour + alpha), stuck on the world rectangle x0..x0+w, z1 down to z1-h"""
    H, W = tex.shape[:2]; X, Y, Z = v.P[..., 0], v.P[..., 1], v.P[..., 2]; m = (X > x0) & (X < x0 + w) & (Z < z1) & (Z > z1 - h) & (v.nrm[..., 1] < -.25) & ~v.skym
    if y is not None: m &= np.abs(Y - y) < tol
    if hasattr(v, "alpha"): m &= v.alpha > .5
    if not m.any(): return
    yy, xx = np.nonzero(m.any(1))[0], np.nonzero(m.any(0))[0]; b = (slice(yy[0], yy[-1] + 1), slice(xx[0], xx[-1] + 1)); px = float(np.median(v.z[b][m[b]])) / v.f; s = px / (w / W); T = cv2.GaussianBlur(tex, (0, 0), max(.3, s * .42)) if s > 1 else tex; q_ = cv2.remap(T, ((X[b] - x0) / w * W - .5).astype(np.float32), ((z1 - Z[b]) / h * H - .5).astype(np.float32), cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT); a = (q_[..., 3] if q_.ndim == 3 else q_) * m[b] * k; rgb = q_[..., :3] if q_.ndim == 3 else A3(*col); C[b] = C[b] * (1 - a[..., None]) + light_on(v)[b] * rgb * a[..., None]
_N = {}
def grain(h, w, s=3, seed=1):
    if (h, w, s, seed) not in _N: r = np.random.default_rng(seed); _N[(h, w, s, seed)] = cv2.GaussianBlur(cv2.resize(r.random((h // s + 2, w // s + 2)).astype(np.float32), (w, h), interpolation=cv2.INTER_CUBIC), (0, 0), .8)
    return _N[(h, w, s, seed)]
def mark_tex(ring=1.0, bar=1.0, a0=-90, n=520, R=.62, w=.125, L=.94, left=False):
    """circle with a bar, painted by hand; ring / bar = how much is painted already. Picture is 2 x 2 in units of the half width"""
    a = np.zeros((n, n), np.float32); c = n / 2; u = n / 2 * .97
    if ring > 0: cv2.ellipse(a, (int(c * 16), int(c * 16)), (int(u * R * 16), int(u * R * 16)), 0, a0, a0 + 360 * ring, 1.0, int(u * w), cv2.LINE_AA, 4)
    if bar > 0: x0, x1 = (c + u * L - 2 * u * L * bar, c + u * L) if left else (c - u * L, c - u * L + 2 * u * L * bar); cv2.rectangle(a, (int(x0), int(c - u * w * .5)), (int(x1), int(c + u * w * .5)), 1.0, -1, cv2.LINE_AA)
    a = cv2.GaussianBlur(a, (0, 0), 1.6); g = grain(n, n, 4); g2 = grain(n, n, 11, 4); return np.clip((a - .5 + (g - .5) * .35) * 3 + .5, 0, 1) * (1 - .22 * np.clip((g2 - .55) * 4, 0, 1))
def mark(x, z, r, ring=1.0, bar=1.0, y=None, k=1.0, lum=1.0, **o): return lambda v, C: decal(v, C, mark_tex(ring, bar, **o), x - r, z + r, 2 * r, 2 * r, tuple(c * lum for c in (.54, .53, .50)), y=y, k=k, tol=1.6)
def chalk_tex(lines, k, w, h, px=420, th=.028, seed=3):
    """chalk strokes; lines = [[(x, z) ...] ...] in metres from the lower left corner, k = share drawn"""
    W, H = int(w * px), int(h * px); a = np.zeros((H, W), np.float32); ln = [sum(math.dist(p, r) for p, r in zip(l, l[1:])) for l in lines]; todo = k * sum(ln); tip = lines[0][0]
    for l in lines:
        for p, r in zip(l, l[1:]):
            d = math.dist(p, r)
            if todo <= 0: break
            f = min(1, todo / d); e = (p[0] + (r[0] - p[0]) * f, p[1] + (r[1] - p[1]) * f); cv2.line(a, (int(p[0] * px * 16), int((h - p[1]) * px * 16)), (int(e[0] * px * 16), int((h - e[1]) * px * 16)), 1.0, max(1, int(th * px)), cv2.LINE_AA, 4); todo -= d; tip = e
    a = cv2.GaussianBlur(a, (0, 0), 1.0); return np.clip(a * (1.25 - 1.0 * np.clip((grain(H, W, 3, seed) - .42) * 3, 0, 1)), 0, 1), tip
# ---------------------------------------------------------------- small living things
def gulls(s, t, n=5, seed=1, box=((-9, 9), (8, 26), (7, 15)), size=.55, col=(.95, .96, 1.0)):
    r = np.random.default_rng(seed); v = s.v
    for i in range(n):
        x0, y, z0 = r.uniform(*box[0]), r.uniform(*box[1]), r.uniform(*box[2]); sp, ph, dr = r.uniform(2.0, 3.4), r.uniform(0, 6.28), r.choice((-1, 1)); x = x0 + dr * sp * t; z = z0 + .5 * math.sin(t * .9 + ph); px, py, d = v.proj(np.array([x, y, z])); u = size * v.f / d; f = math.sin(t * 7.5 + ph) * (.35 + .65 * (math.sin(t * .8 + ph * 2) > -.2))
        if d < 1 or not (-u < px < v.w + u and -u < py < v.h + u): continue
        m = np.zeros((int(u * 2.4) + 8, int(u * 2.8) + 8), np.float32); cx, cy = m.shape[1] / 2, m.shape[0] / 2; L = [(cx - u, cy - u * (.10 + .34 * f)), (cx - u * .45, cy - u * (.20 + .12 * f)), (cx, cy), (cx + u * .45, cy - u * (.20 + .12 * f)), (cx + u, cy - u * (.10 + .34 * f))]; pt = lambda p: (int(p[0] * 8), int(p[1] * 8)); up = [L[0], L[1], (cx, cy - u * .07), L[3], L[4], (cx + u * .42, cy - u * (.08 + .12 * f)), (cx, cy + u * .10), (cx - u * .42, cy - u * (.08 + .12 * f))]; cv2.fillPoly(m, [np.array([pt(p) for p in up], np.int32)], 1.0, cv2.LINE_AA, 3); cv2.ellipse(m, pt((cx + dr * u * .05, cy + u * .02)), (int(u * .24 * 8), int(u * .085 * 8)), dr * 6, 0, 360, 1.0, -1, cv2.LINE_AA, 3)
        tipm = np.abs(np.arange(m.shape[1]) - cx) > u * .8; rgb = np.repeat(m[..., None], 3, 2) * A3(*col) * s.lum; rgb[:, tipm] *= .25; E.blend(s.C, s.D, rgb, m, int(px - cx), int(py - cy), float(d), .5)
Set.lum = .9
def smoke(s, t, base, n=10, life=5.0, size=1.6, rise=1.6, wind=(1.1, 0, 0), col=(.20, .20, .21), op=.34, seed=0):
    for i in range(n): a = ((t + i * life / n + seed) % life); p = (base[0] + wind[0] * a + .2 * math.sin(i * 7 + a), base[1] + wind[1] * a, base[2] + rise * a * (1 - .08 * a)); P.puff(s.v, s.C, p, size * (.35 + .45 * a), col, op * min(1, a * 2.5) * (1 - a / life) ** 1.2, i, turn=i * 47 + a * 14)
def spray(s, t, t0, p, v0=(0, -1.0, 3.0), n=70, spread=(1.2, .5, 1.3), size=.03, seed=1, col=(.78, .84, .88), op=.9, life=1.3):
    """a handful of water thrown at time t0"""
    a = t - t0
    if not 0 <= a <= life: return
    r = np.random.default_rng(seed); v = np.array(v0) + r.normal(0, 1, (n, 3)) * np.array(spread); pts = np.array(p) + v * a + np.array([0, 0, -4.9]) * a * a; P.drops(s.v, s.C, pts, v + np.array([0, 0, -9.8]) * a, size * r.uniform(.5, 1.4, n), A3(*col) * s.lum, op * (1 - a / life) * np.ones(n), s.D)
    if a < .7: P.puff(s.v, s.C, np.array(p) + np.array(v0) * a * .7 + np.array([0, 0, -3.0]) * a * a, .5 + 1.6 * a, A3(*col) * s.lum, .28 * op * (1 - a / .7), seed)
def stream(s, t, p, v0, n=46, life=.8, size=.028, seed=1, col=(.74, .80, .84), op=.85, jit=.10):
    """a steady jet of water"""
    r = np.random.default_rng(seed); ph = r.random(n) * life; a = (t + ph) % life; v = np.array(v0) + r.normal(0, jit, (n, 3)); pts = np.array(p) + v * a[:, None] + np.array([0, 0, -4.9]) * (a * a)[:, None]; P.drops(s.v, s.C, pts, v + np.array([0, 0, -9.8]) * a[:, None], size * r.uniform(.7, 1.3, n), A3(*col) * s.lum, op * np.ones(n), s.D)
def poly(s, pts, col, al, d=None, grad=None):
    """flat see-through shape in the world (glass tank water, light beams)"""
    v = s.v; x, y, z = v.proj(np.array(pts, float)); m = np.zeros(s.D.shape, np.float32); cv2.fillPoly(m, [np.stack([x * 8, y * 8], 1).astype(np.int32)], 1.0, cv2.LINE_AA, 3); dd = (float(z.mean()) if d is None else d); m *= np.clip((s.D - dd) / .04 + .5, 0, 1) * al; s.C[:] = s.C * (1 - m[..., None]) + A3(*col) * m[..., None]
def coin(s, p, r, a, seed=0, lum=1.0):
    """one gold coin; a = spin angle"""
    v = s.v; x, y, d = v.proj(np.array(p, float)); R = r * v.f / d
    if R < 1.5: return
    w = int(R * 2.6) + 4; m = np.zeros((w, w, 4), np.float32); c = w / 2; k = max(.16, abs(math.cos(a))); f = lambda u: (max(1, int(R * u * 16)), max(1, int(R * u * k * 16))); C0 = (int(c * 16), int(c * 16)); g = .62 + .65 * abs(math.cos(a + .6)) ** 6
    for col, u, o in (((.10, .05, .01), 1.12, 0), ((.62 * g, .33 * g, .05 * g), 1.0, .10), ((1.25 * g, .78 * g, .16 * g), .96, 0), ((.80 * g, .46 * g, .08 * g), .74, 0), ((1.15 * g, .70 * g, .14 * g), .66, 0)): q_ = (C0[0], C0[1] + int(R * o * 16)); cv2.ellipse(m, q_, f(u), 0, 0, 360, (*[float(c_) * lum for c_ in col], 1.0), -1, cv2.LINE_AA, 4)
    E.blend(s.C, s.D, m[..., :3] * m[..., 3:], m[..., 3], int(x - c), int(y - c), float(d), .03)
# ================================================================ the shots
OV = ((.75, .72, .66), (.66, .70, .76)); SU = ((1.55, 1.44, 1.24), (.62, .68, .78)); IN = ((.55, .50, .42), (.60, .58, .54))
CALM = P.Waves(seed=7, wind=100, height=.16, n=10, lam=(1.0, 7.0)); HARB = P.Waves(seed=5, wind=75, height=.10, n=10, lam=(.9, 6.0)); ROUGH = P.Waves(seed=3, wind=110, height=1.0, lam=(1.6, 24)); OPEN = P.Waves(seed=9, wind=60, height=.75, lam=(2.0, 30))
GREY = dict(deep=(.016, .024, .027), shallow=(.055, .075, .074)); BLUE = dict(deep=(.010, .030, .042), shallow=(.05, .11, .11))
def S1(t):
    k = t / 3.34; s = Set("S1", t, 1.08, lerp(.47, .53, e01(t, 0, 3.3)), .5, OV); x = .27 * t - .12; w = lambda o, dx, y, hold=None, **m: s.man(wk(o, x + dx + 5, 1, hold, **m), x + dx, y)
    w("bob2", -1.42, -5.55, mood="flat", look=[.8, 0], r=[17, 56], rh="open"); w("sam", -.72, -5.95, [dict(k="cuffs", h="l")], mood="sad", look=[-.3, .5], l=[-3.5, 41], r=[3.5, 41], blink=blink(t, 1)); w("ned", .12, -5.85, [dict(k="cuffs", h="l")], mood="worry", look=[-.8, -.2], l=[-3.5, 41], r=[3.5, 41], blink=blink(t, 2)); w("bob", .92, -6.0, mood="frown", look=[.8, 0], l=[-17, 55], lh="open")
    s.man(st("owner", [dict(k="cane", h="r")], mood="angry", look=[-.3, .2], l=[q(-27 - 2 * math.sin(t * 5)), 72], lh="point", r=[17, 40]), 1.70, -2.0); s.go(); s.ship(c=(1.5, 4.5, 0), up=.04 * math.sin(t * 1.3), turn=.25 * math.sin(t * .9)); s.sea(HARB, **GREY, detail=.6, mirk=.6, soft=3); gulls(s, t, 6, 3, ((-12, 12), (10, 30), (9, 17))); s.people(); return s.end(.80, sat=1.14, focus=3.3, blur=5, haze=((.52, .56, .60), 25, 240))
def S2a(t):
    u = t - 3.34; s = Set("S2a", t, 1.03 + .03 * u, .5, .5, ((1.3, 1.18, 1.0), (.62, .68, .76))); s.lum = 1.1
    s.man(st("jimB", look=[0, 0], r=[q(24 + 1.5 * math.sin(t * 4)), 78], rh="point"), -.62, -5.6); s.man(st("oldB"), .30, -5.3); s.man(wk("m3", u * .8 + 3, -1, [dict(k="bucket", h="l")], mood="flat", l=[-14, 40], lh="fist"), 2.5 - u * .8, -4.2); s.go(); s.ship("ship2", (-26, 52, 0), side=.5 * u); s.ship(c=(-1.2, 29, 0), up=.05 * math.sin(t * 1.1), turn=.3 * math.sin(t * .8)); smoke(s, t, (-24.5, 52, 10), size=3.2, col=(.25, .25, .27)); s.sea(CALM, **GREY, mirk=.75, soft=2, glitter=.6, ships=[(-1.2, 29, -8, 32, .12)], hulls=[P.hullmap(z=1.0)]); gulls(s, t, 7, 5, ((-14, 14), (8, 34), (8, 20))); s.people(); return s.end(.35, haze=((.66, .70, .72), 30, 260))
def rough(s, t, hv, rl, deck, ps, ss, rk, jets=((-5.2, 1), (-1.6, 2), (1.2, 3), (4.6, 4))):
    """the overloaded ship in heavy grey water: rolls, leaks, waves slap up to the rail"""
    s.go(); s.ship(c=(0, -3.8, 0), up=hv, turn=rl, deck=deck); s.sea(ROUGH, **GREY, mirror_far=5, mirk=.30, soft=5, foam=(.44, 2.3, .6), fleck=.9, clear=3.0, ships=[(0, 0, 0, 32, .5)], hulls=[P.hullmap(z=1.5)])
    for x, sd in jets: stream(s, t, (x, -3.85, .36 + hv), (0, -1.1, .3), 90, .55, .010, sd)
    for i, x in enumerate(ps): spray(s, t, 4.9 + i * .47, (x, -4.1, .15), (.2, -.55, ss), 620, (1.1, .45, 1.0), .0065, i + 3, op=.62)
    s.C = P.rain(s.v, s.C, t, 420, .24)
def S2b(t):
    u = t - 5.05; k = e01(t, 5.05, 7.0); hv = .34 * math.sin(u * 1.55 + .4); rl = 1.5 * math.sin(u * 1.2); s = Set("S2b", t, lerp(1.12, 1.28, k), .5, lerp(.5, .52, k), OV); s.lum = .62; D_ = -.12; deck = [(st("old", mood="worry", look=[.5, .3]), -3.1, -3.3, D_, dict(h=2.0)), (st("tom", mood="scared", r=[17, 78], er="up", rh="open"), 3.6, -3.3, D_, dict(h=2.0))]
    if DRY[0]: [img(d[0]) for d in deck]
    rough(s, t, hv, rl, deck, (-4.5, 5.5, .5, -7.5, 8.5, -2, 3), 3.3, k); return s.end(.45, shake=shake(t, 5), roll=.9 * math.sin(u * 1.1), haze=((.50, .54, .58), 16, 120), vig=.34)
def S2c(t):
    u = t - 5.05; hv = .30 * math.sin(u * 1.55 + .4) - .10 * e01(t, 7.3, 8.4); rl = 1.3 * math.sin(u * 1.2); s = Set("S2c", t, 1.20 + .12 * e01(t, 6.9, 9.2), .5, .5, OV); s.lum = .62; D_ = -.12; cyc = lambda o: ((t + o) / 1.5) % 1
    def bail(o, who, mood, sd):
        c = cyc(o); a = e01(c, .0, .35); b = e01(c, .42, .56); r_ = 1 - e01(c, .68, 1); y = lerp(50, 70, a * r_); x = (lerp(4, 9, a) + 12 * b * r_) * sd; A_, B_ = [q(x - 7), q(y + (2 if sd > 0 else 0))], [q(x + 7), q(y + (0 if sd > 0 else 2))]; return st(who, [dict(k="bucket", h="r" if sd > 0 else "l", a=q(-62 * b * r_ * sd, 2))], mood=mood, lean=q((7 * b * r_ - 3 * a * (1 - b)) * sd), l=A_, r=B_, lh="fist", rh="fist", look=[.5 * sd, .5])
    pump = math.sin(t * 7.5); deck = [(bail(0, "sam", "worry", -1), -1.35, -3.35, D_, {}), (bail(.8, "tom", "scared", 1), 1.15, -3.35, D_, {}), (st("old", mood="frown", lean=q(4 + 4 * pump), l=[-4, q(60 + 7 * pump)], r=[9, q(60 + 7 * pump)], lh="fist", rh="fist", look=[.2, .6]), -.28, -3.52, D_ + .1, {})]
    if DRY[0]: [img(d[0]) for d in deck]
    rough(s, t, hv, rl, deck, (-1.5, 1.8, .2, -2.4, 1.1, -.8, 2.2, -1.9, .6, 1.5), 3.6, 0, ((-2.2, 1), (-.5, 2), (1.5, 3)))
    for i in range(8):
        for o, x, sd in ((0, -1.35, -1), (.8, 1.15, 1)): spray(s, t, i * 1.5 - o + .74, (x + .45 * sd, -3.95, 1.15 + hv), (.6 * sd, -2.0, 1.0), 220, (.35, .5, .5), .008, i * 2 + 40, life=.8, op=.7)
    return s.end(.45, shake=shake(t, 6), roll=1.0 * math.sin(u * 1.1), haze=((.50, .54, .58), 16, 120), vig=.34)
COF = [[(.31, 1.25), (.05, .93), (.17, .05), (.45, .05), (.57, .93), (.31, 1.25)], [(.31, 1.02), (.31, .42)], [(.17, .82), (.45, .82)]]
COF[0] = [(.20, 1.25), (.42, 1.25), (.57, .93), (.45, .05), (.17, .05), (.05, .93), (.20, 1.25)]
def S3(t):
    k = e01(t, 9.30, 11.05); tex, tip = chalk_tex(COF, k, .62, 1.3, th=.027); cx, z0 = -.36, 1.42; s = Set("S3", t, 1.05 + .10 * e01(t, 9.5, 11.6), .49, .5, OV); p = (cx + tip[0], z0 + tip[1]); jx = .62; hd = to(jx, QZ, p, back=.13) if k < 1 else [q(lerp(-20, -14, e01(t, 11.05, 11.35))), q(lerp(66, 42, e01(t, 11.05, 11.35)))]
    s.man(st("jim", [dict(k="chalk", h="l", a=-50)], mood="frown", l=hd, el="down", look=[-.9, .1] if t < 11.15 else [-.3, .5]), jx, -.28, cast=True); s.man(st("tomB", l=[-13, 40]), -1.02, -2.35); s.man(st("oldB"), 1.16, -2.5); s.go(); s.ship(c=(0, .6, 2), up=.02 * math.sin(t * 1.4), decals=[lambda v, C: decal(v, C, tex, cx, z0 + 1.3, .62, 1.3, (.62, .62, .60), k=.94)]); s.sea(HARB, **GREY, detail=.6, mirk=.5, soft=3); s.people(); return s.end(.62, focus=5.3, blur=4.5)
TAL = lambda x: [[(x, .05), (x + .008, .27)]]
def S4(t):
    L = sum([TAL(.04 + .075 * i) for i in range(4)], []) + [[(.0, .10), (.30, .22)]] + sum([TAL(.40 + .075 * i) for i in range(4)], []) + [[(.36, .10), (.66, .22)]] + TAL(.76) + TAL(.835); tm = [(12.10, 12.45), (13.05, 13.4), (13.65, 14.0)]; n = 9; cut = [l for l in L[:9]]; tip = (.68, .24); dn = 0
    tex, _ = chalk_tex(cut, 1, .9, .32, th=.016, seed=6)
    for i, (a, b) in enumerate(tm):
        k = e01(t, a, b)
        if k > 0: x, p = chalk_tex([L[9 + i]], k, .9, .32, th=.016, seed=6); tex = np.maximum(tex, x); tip = p
        nx = L[9 + i + 1][0] if i < 2 else None
        if k >= 1 and nx: m = e01(t, b, tm[i + 1][0]); tip = (lerp(p[0], nx[0], m), lerp(p[1], nx[1], m))
        elif k <= 0 and i == 0: tip = L[9][0]
    s = Set("S4", t, 1.16 + .12 * e01(t, 11.7, 14.8), .47, .55, ((.9, .82, .66), (.50, .54, .60))); ox, oz = -.72, 1.10; z0 = 0.0; mx = .47; rest = e01(t, 14.05, 14.4); g = to(mx, z0, (ox + tip[0], oz + tip[1]), back=.14); g = [q(lerp(g[0], -13, rest), .25), q(lerp(g[1], 41, rest), .25)]
    s.man(st("sam", [dict(k="nail", h="l", a=-58 if rest < .5 else 0)], mood="sad", l=g, look=[-.8, 0] if t < 14.2 else [0, .3], lean=q(-3 * (1 - rest)), bob=q(.5 * math.sin(t * 2), .25), blink=blink(t, 1)), mx, -.05, z=z0); s.go(1.0, 1.0); decal(s.v, s.C, tex, ox, oz + .32, .9, .32, (.95, .95, .92), k=.95)
    w = lambda x, z_: (x, .55, z_); sh = (1.55, -2.5, -2.55); fl = lambda x, z_: (x + sh[0] * .98, .55 + sh[1] * .98, z_ + sh[2] * .98)                       # daylight falls through the bars as a beam with dust in it
    B = np.zeros(s.D.shape, np.float32)
    for a, b in ((-1.30, -1.24), (-1.14, -1.06), (-.97, -.88), (-.79, -.72), (-.64, -.56)):
        x, y, _ = s.v.proj(np.array([w(a, 2.95), w(b, 2.95), fl(b, 2.95), fl(b, 2.05), fl(a, 2.05), w(a, 2.05)])); m = np.zeros_like(B); cv2.fillPoly(m, [cv2.convexHull(np.stack([x * 8, y * 8], 1).astype(np.int32))], 1.0, cv2.LINE_AA, 3); B = np.maximum(B, m)
    yy = np.linspace(1, .25, B.shape[0])[:, None]; B = cv2.GaussianBlur(B, (0, 0), 9 * SC) * yy; b_ = (.15 + .03 * math.sin(t * 2)); s.C += (B * b_ * .75)[..., None] * A3(1.0, .92, .76); s.people(); s.C += (B * b_ * .25)[..., None] * A3(1.0, .92, .76); r = np.random.default_rng(4)
    for i in range(60): a = r.random(); px = np.array([-.92 + sh[0] * a + r.normal(0, .18) + .05 * math.sin(t * .7 + i), .5 + sh[1] * a, 2.5 + sh[2] * a + r.normal(0, .25) + .04 * math.sin(t + i * 2)]); x, y, d = s.v.proj(px); cv2.circle(s.C, (int(x * 8), int(y * 8)), int(max(.7, .004 * s.v.f / d) * 8), (.85, .78, .62), -1, cv2.LINE_AA, 3) if 0 < x < s.v.w and 0 < y < s.v.h else None
    return s.end(.35, focus=4.3, blur=2.5, vig=.36)
def S5(t):
    u = t - 14.86; s = Set("S5", t, 1.05, .5, .5, OV); s.lum = .6; s.go(); k = e01(t, 15.3, 17.0); fc = (.50, .54, .575); s.C[:] = np.where((s.v.z > 3e4)[..., None], s.C * (1 - .5 * k) + A3(*fc) * .5 * k, s.C); s.ship(c=(2.4, 28, 0), up=.12 * math.sin(u * 1.4) - .5 * k, turn=1.2 * math.sin(u * 1.1), scale=1 - .10 * k, fogcol=fc, fogk=.25 + .75 * k); hb = ROUGH.h(.35, -6.3, t) * .5; s.ship("buoy", (.35, -6.3, .1), up=float(hb), turn=7 * math.sin(u * 1.7), side=lerp(1.1, -.25, e01(t, 14.7, 17.2)))
    s.sea(ROUGH, **GREY, mirror_far=5, mirk=.35 * (1 - k * .8), soft=5, foam=(.40, 1.8, .5)); s.C = P.fog(s.v, s.C, s.D, fc, lerp(18, 7, k), lerp(60, 14, k), 1.0)
    for i in range(9): P.puff(s.v, s.C, (-9 + i * 2.6 + .5 * u, 9 + (i % 3) * 4, 1.2 + (i % 2)), 7.5, fc, .30 * (.3 + .7 * k), i, soft=2.5)
    return s.end(.45, shake=shake(t, 3), roll=.7 * math.sin(u * 1.2), vig=.34)
def S6(t):
    kz = e01(t, 17.2, 19.0) * (1 - .0); s = Set("S6", t, 1.12 + .14 * kz + .05 * e01(t, 20.2, 21.5), lerp(.5, .47, kz), lerp(.50, .49, kz), ((.95, .84, .66), (.60, .58, .52))); pi, pw = e01(t, 18.45, 18.75) * (1 - e01(t, 19.35, 19.6)), e01(t, 19.5, 19.8) * (1 - e01(t, 20.1, 20.3)); gr = e01(t, 20.75, 21.05); r = [14 + 11 * pi, 46 + 10 * pi]; l = [-14 - 9 * pw, 46 + 10 * pw]; l, r = [lerp(l[0], -19, gr), lerp(l[1], 66, gr)], [lerp(r[0], 19, gr), lerp(r[1], 66, gr)]
    look = [.8, .7] if pi > .4 else [-.8, .6] if pw > .4 or 20.15 < t < 20.8 else [0, .1]; s.man(st("owner", mood="grin" if t > 20.85 else "smirk", look=look, l=[q(l[0]), q(l[1])], r=[q(r[0]), q(r[1])], lh="open" if gr > .3 else "point" if pw > .4 else "relaxed", rh="open" if gr > .3 else "point" if pi > .4 else "relaxed", el="down", er="down", bob=q(.5 * math.sin(t * 2.3), .25), blink=blink(t, 3)), .07, 1.02, z=0, cast=False); s.go(); s.people()
    x0, y0, w, d, z0, zt = -.56, .02, .98, .46, .872, 1.255; f = e01(t, 20.22, 20.95); s.ship("toy", (x0 - .1, y0, 1.24), up=.006 * math.sin(t * 2.2) * (1 - f) - .265 * f, turn=1.5 * math.sin(t * 1.7) * (1 - f) + 24 * f, mirror=False); a, b = x0 - w / 2 + .01, x0 + w / 2 - .01; rp = [(a + (b - a) * i / 14, .006 * math.sin(i * 1.3 + t * 4) * (1 + 2 * f * (1 - f) * 4)) for i in range(15)]
    poly(s, [(x, y0 - d / 2 + .012, zt + o) for x, o in rp] + [(b, y0 - d / 2 + .012, z0), (a, y0 - d / 2 + .012, z0)], (.09, .30, .36), .46); poly(s, [(x, y0 - d / 2 + .012, zt + o) for x, o in rp] + [(b, y0 + d / 2, zt), (a, y0 + d / 2, zt)], (.32, .62, .68), .42)
    for u0, u1, k_ in ((.08, .13, .16), (.15, .17, .10), (.80, .83, .08)): poly(s, [(a + w * u0 + .06, y0 - d / 2, zt + .08), (a + w * u1 + .06, y0 - d / 2, zt + .08), (a + w * u1, y0 - d / 2, z0), (a + w * u0, y0 - d / 2, z0)], (.9, .95, 1.0), k_)   # window light on the glass
    rg = np.random.default_rng(2)
    for i in range(34):
        q_ = ((t - 20.3) * .55 + rg.random()) % 1; bx = x0 + rg.normal(0, .16)
        if f > .05 and t > 20.3 + .4 * rg.random(): x, y, dd = s.v.proj(np.array([bx + .01 * math.sin(t * 9 + i), y0 - .1, .93 + (zt - .95) * q_])); cv2.circle(s.C, (int(x * 8), int(y * 8)), int(max(.8, .006 * s.v.f / dd) * 8), (.75, .95, 1.0), max(1, int(1.2 * SC)), cv2.LINE_AA, 3)
    rg = np.random.default_rng(7); N = 54; it = []
    for i in range(N):
        t0 = 20.72 + i * .0155 + rg.random() * .05; cx, cy = .36 + rg.normal(0, .13) + .1, -.02 + rg.uniform(-.17, .17); lay = i // 12; zl = .846 + .010 * lay; a = t - t0
        if a <= 0: rg.random(3); continue
        tf = math.sqrt(2 * (2.35 - zl) / 9.8); sp, ph, vx = rg.uniform(9, 16), rg.random() * 6, rg.normal(0, .10)
        if a < tf: p, an = (cx, cy, 2.35 - 4.9 * a * a), sp * a + ph
        else: b_ = a - tf; tb = .30; z_ = zl + (1.5 * b_ - 4.9 * b_ * b_ if b_ < tb else 0); p, an = (cx + vx * min(b_, tb) * 2, cy, max(zl, z_)), (sp * .7 * (tb - b_) if b_ < tb else 0) + 1.16
        it.append((p, an, i))
    for p, an, i in sorted(it, key=lambda m: (-m[0][1], m[0][2])): coin(s, p, .034, an, i, .9)
    return s.end(.30, focus=3.3, blur=1.5, vig=.32)
def S7(t):
    k = e01(t, 21.7, 24.4); s = Set("S7", t, 1.06 + .13 * k, lerp(.5, .53, k), lerp(.5, .52, k), OV); s.lum = .8; m = e01(t, 23.45, 23.75); s.man(st("widowB", bob=q(.5 * math.sin(t * 2.2), .25), r=[11, 42]), -.84, -2.95, h=1.66); s.man(st("childB", l=[q(-15), 62], lh="fist", bob=q(.4 * math.sin(t * 2.2 + 1), .25)), -.40, -2.85, h=1.12); s.man(st("plim", mood="sad" if t < 23.3 else "angry", look=[q(lerp(-.9, 0, m), .1), q(lerp(.25, 0, m), .1)], r=[q(lerp(14, 15, m)), q(lerp(40, 43, m))], l=[-14, 41], lh="relaxed" if m < .5 else "fist", rh="relaxed" if m < .5 else "fist", bob=q(.5 * math.sin(t * 2), .25), blink=blink(t, 4)), .62, -3.25)
    s.go(); s.ship(c=(-5, 62, 0), up=.10 * math.sin(t * .9), turn=.25 * math.sin(t * .7), side=.5, scale=.88); s.sea(OPEN, **GREY, mirk=.35, soft=3, foam=(.36, 1.5, .4)); gulls(s, t, 4, 8, ((-8, 8), (12, 26), (5, 10))); s.people(); return s.end(.66, focus=4.2, blur=2.4, haze=((.56, .60, .64), 60, 420), vig=.28)
_r = np.random.default_rng(11); MPS = []
for sd in (-1, 1):
    for r_ in range(4):
        for i in range(13):
            if _r.random() < .90: MPS.append((sd * (2.37 + r_ * 1.05), -2.3 + i * 1.28 + _r.uniform(-.22, .22) + (r_ % 2) * .5, r_ * .36, ("mp1", "mp2", "mp3", "mp4", "mp5", "m1", "mp3", "mp1")[int(_r.integers(8))], _r.random(), sd))
def S8(t):
    st_ = 26.27; hit = t - st_; amp = 15 * math.exp(-hit * 7) if hit > 0 else 0; z = 1.05 + .10 * e01(t, 24.5, 26) + .16 * e01(t, 27.5, 27.9); s = Set("S8", t, z, .5, lerp(.5, .55, e01(t, 27.4, 27.9)), ((.95, .85, .68), (.66, .62, .55))); y = lerp(.9, -1.0, e01(t, 24.46, 25.75)); up = e01(t, 25.80, 26.12) * (1 - e01(t, 26.18, 26.28)); v = e01(t, 27.62, 27.84); sh = any(a < t < b for a, b in ((27.0, 27.4), (27.8, 28.5)))
    if t < 25.7: m = wk("plim", (.9 - y) * 1.4, 1, mood="angry", look=[0, 0]); m["s"]["turn"] = 0.0
    else: m = st("plim", mood="angry", lift=[0, q(13 * up, .5)], bob=q(-1.5 * up + (2.5 * math.exp(-hit * 9) if hit > 0 else 0), .25), l=[q(lerp(-16, -17, v)), q(lerp(40, 44, v) + 6 * up)], r=[q(lerp(16, 38, v)), q(lerp(40, 70, v) + 6 * up)], lh="fist", rh="point" if v > .5 else "fist", fear=(1.5 if int(t * 12) % 3 else 1.15) if sh else None, look=[q(.7 * v, .1), 0], lean=q(-2 * v))
    s.man(m, 0, y, z=0.0)
    for x, yy, zz, o, h, sd in MPS:
        j = max(0.0, hit - .03 * h); hop = .10 * math.exp(-j * 6) * abs(math.sin(j * 14)) if hit > 0 else 0; d2 = t - 27.85 - .25 * h; up2 = e01(d2, 0, .25) if h > .62 else 0; c = q(.4 * math.sin(t * 1.6 + h * 9), .4)
        if d2 > 0: p = st(o, mood="shock" if h < .55 else "angry", look=[-.7 * sd, .1], **(dict(l=[-16, 70], r=[16, 70], lh="open", rh="open") if h < .25 else dict(r=[20, 84], rh="fist", er="up") if h > .8 else {}))
        elif hit > 0: p = st(o, mood="o", look=[-.7 * sd, .1])
        else: p = st(o, mood=("flat", "frown", "flat")[int(h * 3)], look=[-.7 * sd, .1], bob=c)
        s.man(p, x, yy, z=zz - .24 + hop + .42 * up2, cast=False)
    s.man(st("speaker", mood="o" if hit > 0 else "flat"), 0, 17.35, z=.43, cast=False); s.go(); s.people()
    if 0 < hit < 1.0:
        for i in range(10): a = i * .628; P.puff(s.v, s.C, (.16 + math.cos(a) * (.1 + .9 * hit ** .6), y - .05 + math.sin(a) * .25, .05 + .22 * hit), .25 + .5 * hit, (.50, .44, .34), .5 * (1 - hit), i, soft=.15)
    return s.end(.10, shake=(amp * math.sin(hit * 70), amp * math.cos(hit * 61)), focus=3.6, blur=2.6, vig=.30)
GE = (("gear0", -.35, 1.95, -1, 34), ("gear1", -.35, 1.17, 1, 32), ("gear2", -1.05, 1.5, 1, 26), ("fly", 1.0, 1.15, 1, 40))
def webs(t):
    """printed columns that run along the paper"""
    sys.path.insert(0, os.path.join(HERE, "../blender-bg")); w = np.array(WEB, float); L = np.r_[0, np.cumsum(np.hypot(*np.diff(w, axis=0).T))]
    def f(v, C):
        m = v.alpha > .4; X, Y, Z = v.P[..., 0][m], v.P[..., 1][m], v.P[..., 2][m]; best = np.full(X.shape, 9e9); arc = np.zeros(X.shape)
        for i in range(len(w) - 1): a, b = w[i], w[i + 1]; d = b - a; n = d @ d; k = np.clip(((X - a[0]) * d[0] + (Z - a[1]) * d[1]) / n, 0, 1); e = (X - a[0] - d[0] * k) ** 2 + (Z - a[1] - d[1] * k) ** 2; c = e < best; best[c] = e[c]; arc[c] = (L[i] + math.sqrt(n) * k)[c]
        u = (arc - t * 1.9) % .78; col = (Y - .2) % .255; ink = ((u > .05) & (u < .14) & (Y > .3) & (Y < 1.65)) * .85 + ((u > .2) & (u < .74) & (col > .03) & (col < .235) & ((u % .036) < .018)) * .42; C[m] *= (1 - ink * (arc > 1.1))[:, None]
    return f
WEB = []
def S9a(t):
    global WEB
    if not WEB: import ast, re; src = open(os.path.join(HERE, "../blender-bg/plisets.py")).read(); i = src.index("def webpath"); g = {"np": np, "math": math}; exec(src[i:src.index("def gear(")], g); WEB = g["webpath"]()
    k = e01(t, 28.5, 30.4); s = Set("S9a", t, 1.04 + .12 * k, lerp(.5, .46, k), lerp(.5, .53, k), ((.95, .88, .76), (.62, .62, .62))); up = outback(t, 28.95, 29.35); s.man(st("print", [dict(k="news", h="l", a=q(3 * math.sin(t * 5), .5))], mood="grin" if t > 29.2 else "flat", l=[-15, q(lerp(44, 57, up))], r=[15, q(lerp(44, 57, up))], look=[0, .5] if t < 29.1 else [0, 0], blink=blink(t, 2)), -.98, -1.75, z=0); s.go(); w = 2.6 * (t - 28)
    for n, x, z, d, c in GE: ang = math.degrees(w) * d * 34 / c; s.ship(n, (x, -.1, z), turn=ang % 360, mirror=False)
    s.ship("web", (0, 1, 1), mirror=False, decals=[webs(t)]); s.people(); return s.end(.0, shake=shake(t, 1.6), focus=3.4, blur=2.8, vig=.30)
CROWD = [("w1", -.92, -3.75, 1.62, "news"), ("m1", .30, -3.95, 1.75, "news"), ("boy", 1.12, -3.35, 1.35, "fold"), ("m3", -1.75, -2.5, 1.75, "fist"), ("w2", -.28, -2.3, 1.62, "up"), ("m2", 1.55, -2.0, 1.78, "fist"), ("jim", .62, -1.7, 1.75, "fold"), ("w3", -2.5, -.8, 1.62, "up"), ("tom", -1.25, -.6, 1.75, "fist"), ("mp2", 2.6, -.2, 1.78, "up"), ("ned", .15, .2, 1.75, "fist"), ("w1", 1.5, .8, 1.62, "up"), ("m1", -2.2, 1.6, 1.75, "fold"), ("old", -.6, 2.2, 1.75, "fist"), ("w2", 2.9, 2.4, 1.62, "up"), ("m3", .9, 3.2, 1.75, "up"), ("sam", -3.1, 3.6, 1.75, "fist"), ("m2", -1.5, 4.6, 1.78, "up"), ("w3", 2.0, 5.2, 1.62, "fist"), ("boy", .2, 5.6, 1.4, "fold")]
def S9b(t):
    u = t - 30.45; s = Set("S9b", t, 1.03 + .05 * u / 1.7, .5, .5, SU)
    for i, (o, x, y, h, w) in enumerate((a_, b_, c_ + .65, d_, e_) for a_, b_, c_, d_, e_ in CROWD):
        a = math.sin(t * 8 + i * 1.9); z = .05 * abs(math.sin(t * 6.2 + i * 1.3)); mood = ("grin", "laugh", "angry")[i % 3] if w != "news" else "angry"; p = st(o, [dict(k="news", h="l", a=q(2.5 * a, .5))], mood=mood, l=[-14, 57], r=[14, 57], look=[0, .1]) if w == "news" else st(o, [dict(k="fold", h="r", a=q(8 + 6 * a, 1))], mood=mood, r=[17, q(89 + 2 * a)], er="up") if w == "fold" else st(o, mood=mood, r=[18, q(88 + 4 * a)], rh="fist", er="up") if w == "fist" else st(o, mood=mood, l=[-19, q(86 + 3 * a)], r=[19, q(86 - 3 * a)], lh="open", rh="open", el="up", er="up"); s.man(p, x, y, z=(.14 if abs(x) > 4.2 else 0) + z, h=h, cast=y < 2)
    s.go(1.1, 1.0); gulls(s, t, 4, 6, ((-8, 8), (20, 40), (14, 26))); s.people(); return s.end(.52, focus=3.8, blur=2.4, haze=((.72, .79, .86), 22, 150))
MX, MZ, MR = .42, 1.97, .46
def painter(s, t, tip, mood="flat", look=(.8, .1), x0=-.47, **k):
    """he takes small steps along the plank so that the arm with the brush (.26 m) always reaches the wet end of the line"""
    x = min(.20, max(x0, tip[0] - .64)); h = to(x, .555, tip, back=.27); dx, dz = tip[0] - x - .15, tip[1] - .555 - 1.155; s.man(wk("plim", x - x0, 1, [dict(k="brush", h="r", a=q(math.degrees(math.atan2(dx, dz)), 2))], mood=mood, r=h, l=[-15, 42], lh="relaxed", look=[q(look[0], .1), q(look[1], .1)], **k), x, -4.27, z=.555, cast=False)
def S10(t):
    b = e01(t, 32.62, 33.95); L = MR * .94 * .97; tip = (MX + L - 2 * L * b, MZ); ap = e01(t, 32.17, 32.6); s = Set("S10", t, 1.06 + .22 * e01(t, 32.4, 34.3), lerp(.5, .51, b), .5, SU); painter(s, t, (lerp(tip[0] - .05, tip[0], ap), lerp(MZ - .5, tip[1], ap)), "flat", (.7, .1)); s.go(); paint_ship(s, t, 0, b); s.people(); return s.end(.22, focus=3.5, blur=1.0)
def paint_ship(s, t, ring, bar, a0=-90): up = .012 * math.sin(t * 1.5); s.ship(c=(0, -3.8, 1.5), up=up, decals=[mark(MX, MZ, MR, ring, bar, lum=.62, left=True, a0=a0)]); s.ship("stage", (0, -4.3, .5), up=up); s.sea(HARB, **BLUE, detail=.5, mirk=.8, soft=2, glitter=.4)
def S11(t):
    r = e01(t, 34.42, 35.35); a = math.radians(-180 + 360 * r); R = MR * .62 * .97; tip = (MX + R * math.cos(a), MZ - R * math.sin(a)); d = e01(t, 35.4, 35.7); tip = (lerp(tip[0], .03, d), lerp(tip[1], 1.22, d)); s = Set("S11", t, 1.34 + .16 * e01(t, 34.4, 36), .50, .492, SU, plate="S10"); painter(s, t, tip, "smile" if d > .5 else "flat", (.8, .1) if d < .6 else (0, 0)); s.go(); paint_ship(s, t, r, 1, -180); s.people(); return s.end(.22, focus=3.5, blur=1.0)
def S11b(t):
    u = t - 36.0; s = Set("S11b", t, 1.05 + .30 * e01(t, 36.0, 37.7), lerp(.47, .5, u / 1.7), lerp(.5, .56, e01(t, 36, 37.7)), SU); s.go(); pop = lambda i: outback(t, 36.02 + .22 * i, 36.25 + .22 * i); m = [mark(i * 41.5 - 1 , .32, max(.01, (1.35, 2.0, 2.6, 3.0)[i] * pop(i))) for i in range(4)]; s.ship("ships", (41, 0, 0), up=.85 + .03 * math.sin(t * 1.2), decals=m[1:]); s.ship("ship", (0, 0, 0), up=.85 + .03 * math.sin(t * 1.4), decals=m[:1]); s.sea(CALM, **BLUE, detail=.6, mirk=.85, soft=2, glitter=.5); gulls(s, t, 6, 4, ((-10, 25), (-4, 20), (8, 16))); return s.end(.25, haze=((.66, .74, .82), 40, 420))
def S12a(t):
    u = t - 37.76; s = Set("S12a", t, 1.05 + .06 * e01(t, 37.8, 39.8), .5, lerp(.5, .52, u / 2), SU); dn = e01(t, 37.80, 38.62); sk = .55 * e01(t, 38.66, 39.05) + .50 * e01(t, 39.22, 39.62); bob = .06 * math.sin((t - 38.7) * 7) * math.exp(-max(0, t - 38.7) * 2) if t > 38.7 else 0; deck = [(st("jim", mood="flat", r=[q(18 + 2 * math.sin(t * 6)), 86], rh="open", er="up", look=[.4, -.6] if dn < .9 else [0, .4]), 4.4, -2.9, 3.35, dict(h=2.1)), (st("m3", mood="flat", look=[-.6, -.5]), -2.4, -2.9, 3.35, dict(h=2.1))]
    if DRY[0]: [img(d[0]) for d in deck]
    s.go(); up = -sk + bob; s.ship("load", (1.68, -.55, 7), up=-3.75 * dn + (up if dn >= 1 else 0), turn=3 * math.sin(t * 3) * (1 - dn)); s.ship(c=(0, -3.8, 0), up=up, turn=.5 * math.sin(t * 2) * (1 - e01(t, 39.4, 39.8)), decals=[mark(.3, 1.73, 1.35)], deck=deck); s.sea(HARB, **BLUE, detail=.5, mirk=.85, soft=2, glitter=.4, ships=[(0, 0, 0, 32, .18)], hulls=[P.hullmap(z=-.5)]); smoke(s, t, (-5, 40, 30.5), size=2.6, col=(.55, .56, .58)); gulls(s, t, 5, 9, ((-12, 12), (4, 20), (14, 22)))
    s.people(); return s.end(.25, haze=((.66, .74, .82), 60, 600))
def S12b(t):
    sk = .80 * (1 - (1 - min(1, max(0, (t - 39.88) / 1.25))) ** 1.6); stop = e01(t, 41.45, 41.62); s = Set("S12b", t, 1.25 + .40 * e01(t, 39.9, 41.3), .5, lerp(.5, .545, e01(t, 39.9, 41.3)), SU); cr = -.9 * e01(t, 39.9, 41.5); dz = .62 + 1.5; deck = [(st("jim", mood="angry" if stop > .5 else "flat", look=[.1, .8] if stop < .5 else [0, 0], r=[q(lerp(14, 20, stop)), q(lerp(42, 88, stop))], rh="open", er="up", l=[-14, 42]), -.95, -3.35, dz + .42, dict(h=2.0)), (st("old", mood="flat", look=[.5, .6]), -2.1, -3.3, dz + .30, dict(h=1.8))]
    if DRY[0]: [img(d[0]) for d in deck]
    s.go(); up = -sk + .02 * math.sin(t * 2); s.ship(c=(0, -3.8, 0), up=up, decals=[mark(.35, .85, 1.0, lum=.82)], deck=deck); s.ship("load", (1.0, -3.0, 10), up=cr, turn=2.5 * math.sin((t - 41.5) * 4) * (math.exp(-(t - 41.5) * 1.2) if t > 41.5 else .3)); s.sea(HARB, **BLUE, detail=.5, mirk=.85, soft=2, glitter=.4, ships=[(0, 0, 0, 32, .10)], hulls=[P.hullmap(z=-.4)]); g = e01(t, 41.0, 41.15) * (1 - e01(t, 41.5, 42.1))
    return s.end(.25, focus=7.7, blur=1.0)
def S13(t):
    k = e01(t, 43.2, 44.6); s = Set("S13", t, 1.05 + .06 * k, .5, lerp(.5, .525, k), SU); q0 = t < 43.15; a = math.sin(t * 9); s.man(st("owner", mood="angry" if q0 else "frown" if t < 44.2 else "worry", fear=(1.3 if int(t * 12) % 3 else .95) if 42.4 < t < 43.1 else None, l=[q(lerp(-20 - a, -14, e01(t, 43.1, 43.4))), q(lerp(74 + 3 * a, 41, e01(t, 43.1, 43.4)))], r=[q(lerp(20 - a, 14, e01(t, 43.1, 43.4))), q(lerp(74 - 3 * a, 41, e01(t, 43.1, 43.4)))], lh="open", rh="open", look=[-.8, 0] if q0 else [-.7, .5], blink=blink(t, 12)), .98, -12.0)
    pt = e01(t, 42.5, 42.8); s.man(st("jim", mood="flat" if t < 43.3 else "smile", r=[q(lerp(14, 27, pt)), q(lerp(41, 68, pt))], rh="point", look=[.8, 0], blink=blink(t, 7)), -1.0, -12.05); cp = e01(t, 43.25, 43.5); s.man(st("childB", r=[q(lerp(13, 24, cp)), q(lerp(40, 82, cp))], rh="point", er="down"), -.38, -11.2, h=1.14); s.go(); s.ship(c=(0, 1.4, 0), up=.5 + .03 * math.sin(t * 1.3), decals=[mark(.22, .23, 1.25)]); s.sea(HARB, **BLUE, detail=.5, mirk=.85, soft=2, glitter=.4, ships=[(1, 5.2, 0, 32, .2)], hulls=[P.hullmap(z=0)]); gulls(s, t, 4, 2, ((-10, 10), (2, 20), (9, 15))); s.people(); return s.end(.25, focus=lerp(3.7, 6.5, k), blur=1.5)
def S14a(t):
    u = t - 45.18; s = Set("S14a", t, 1.04 + .12 * e01(t, 45.2, 47.2), lerp(.5, .51, u / 2), lerp(.5, .505, u / 2), SU); s.go(); s.ship(c=(0, 0, 0), up=.25 * math.sin(t * .9), side=3.0 * u - 12, turn=.15 * math.sin(t * .7)); s.sea(OPEN, **BLUE, mirk=.8, soft=1.5, mirror_far=30, glitter=.8, far_h=260, foam=(.36, 1.6, .45)); gulls(s, t, 5, 3, ((60, 110), (-70, -40), (16, 26)), size=.7); return s.end(.28, haze=((.66, .75, .84), 260, 2600))
_LM = {}
def loadmark():
    """modern load line mark: circle and bar, L and R, and the ladder of lines for each water"""
    if "t" not in _LM:
        from PIL import Image, ImageDraw, ImageFont
        n = 360; im = Image.new("L", (int(n * 4.4), int(n * 2.4)), 0); d = ImageDraw.Draw(im); c = (n * 1.2, n * 1.2); w = int(n * .125); R = n * .62; d.ellipse([c[0] - R - w / 2, c[1] - R - w / 2, c[0] + R + w / 2, c[1] + R + w / 2], outline=255, width=w); d.rectangle([c[0] - n * .98, c[1], c[0] + n * .98, c[1] + w], fill=255); f = ImageFont.truetype(os.path.expanduser("~/.cache/dol/fonts/AlfaSlabOne-Regular.ttf"), int(n * .26)); [d.text((c[0] + sx * n * .84, c[1] - n * .05), ch, font=f, fill=255, anchor="mb") for sx, ch in ((-1, "L"), (1, "R"))]
        x = n * 3.25; lw = int(n * .07); d.rectangle([x - lw / 2, n * .42, x + lw / 2, n * 2.02], fill=255); fs = ImageFont.truetype(os.path.expanduser("~/.cache/dol/fonts/AlfaSlabOne-Regular.ttf"), int(n * .19))
        for yy, sd, tx in ((.42, -1, "TF"), (.72, -1, "F"), (.92, 1, "T"), (1.20, 1, "S"), (1.56, 1, "W"), (1.95, 1, "WNA")): d.rectangle(sorted([x, x + sd * n * .5])[:1] + [n * yy] + sorted([x, x + sd * n * .5])[1:] + [n * yy + lw], fill=255); d.text((x + sd * n * .56, n * yy + lw / 2), tx, font=fs, fill=255, anchor="lm" if sd > 0 else "rm")
        a = np.asarray(im, np.float32) / 255; g = grain(*a.shape, 9, 2); _LM["t"] = a * (1 - .35 * np.clip((g - .6) * 4, 0, 1))
    return _LM["t"]
def S14b(t):
    u = t - 47.2; s = Set("S14b", t, 1.10 + .12 * e01(t, 47.2, 49), .5, .5, SU); s.go(); up = .22 * math.sin(t * 1.25); s.ship(c=(1, -11.5, 2), up=up, decals=[lambda v, C: decal(v, C, loadmark(), -1.7, 3.25, 6.0, 3.27, (.66, .66, .64), k=.97)]); s.sea(OPEN, **BLUE, mirk=.7, soft=2, mirror_far=8, glitter=.8, foam=(.34, 1.6, .45), ships=[(0, 0, 0, 148, .7)], hulls=[np.full(40, 11.6)]); [spray(s, t, 47.0 + i * .5, (-2.5 + (i * 2.3) % 6, -11.9, .1), (.3, -.8, 2.0), 110, (.9, .4, .6), .02, i + 5) for i in range(5)]; return s.end(.25, shake=shake(t, 2))
BX = [(1, "box1", 49.62), (2, "box2", 50.28), (3, "box3", 50.86), (4, "box4", 51.34)]
def S15(t):
    s = Set("S15", t, 1.04 + .10 * e01(t, 51.2, 53.2), .5, lerp(.5, .53, e01(t, 51.2, 53.2)), SU); zf = -.25; w = 0
    for i, n, t0 in BX: a = t - t0; zf -= (.17, .17, .17, .22)[i - 1] * (outback(t, t0, t0 + .30) if a > 0 else 0); w += math.exp(-a * 7) * math.sin(a * 22) * .6 if a > 0 else 0
    zf += .012 * math.sin(t * 1.8); sq = max(0, sum(1.8 * math.exp(-(t - t0) * 9) for _, _, t0 in BX if t > t0)); n = sum(t > t0 for _, _, t0 in BX); mood = ("smile", "flat", "worry", "worry", "scared")[n] if t < 52.0 else "worry"; look = [0, -.9] if t < 51.75 else [0, .9] if t < 52.35 else [0, 0]
    man = st("now", mood=mood, l=[-15, 95], r=[15, 95], lh="open", rh="open", el="up", er="up", bob=q(sq, .25), look=look, blink=blink(t, 9), sweat=n >= 3); im = img(man); s.go(); P.Person(im, s.v, 0, -.9, h=1.75, z=zf).draw(s.C, s.D, *s.lit)
    for i, n_, t0 in BX:
        a = t0 - t; k = zf + .25; drop = 4.9 * a * a * 1.3 if a > 0 else 0
        if a < .62: s.ship(n_, (0, -.9, 1.5), up=k + drop - .0175 * sq, turn=w * i * .5 + .5 * math.sin(t * 1.6) * i * .4, side=.01 * i * math.sin(t * 1.6))
    s.sea(CALM, **BLUE, detail=.6, mirk=.8, soft=2, glitter=.5, clear=1.6, ships=[(0, -.9, 0, .5, .30)], hulls=[np.full(40, .16)]); [spray(s, t, t0 + .05, (dx, -1.0, .05), (dx * 2, -.5, 1.6), 70, (.55, .3, .55), .008, i + int(dx * 9) + 9, life=.7) for i, _, t0 in BX for dx in (-.25, .25)]; return s.end(.25, focus=3.8, blur=1.6, haze=((.68, .76, .84), 300, 2600))
# ================================================================
_G = {}
def grade(n, c):
    """last brightness step: faces in daylight end near #ECDCCC; fog keeps half of it (S5)"""
    if n not in _G: from scipy.interpolate import PchipInterpolator as Pc; x = np.linspace(0, 1, 1024); g = Pc((0, .10, .40, .72, .82, 1), (0, .105, .465, .83, .915, 1))(x); _G[n] = (x + (g - x) * (.45 if n == "S5" else 1)).astype(np.float32)
    c = np.interp(np.clip(c, 0, 1), np.linspace(0, 1, 1024), _G[n]).astype(np.float32); m = c.mean(-1, keepdims=True); return np.clip(m + (c - m) * 1.05, 0, 1)
def frame(n, t, pdir): PL[0] = pdir; cv2.setNumThreads(int(os.environ.get("THREADS", 4))); return globals()[n](t)
def times(n): t0, t1 = next(s[1:] for s in SHOTS if s[0] == n); return [i / 30 for i in range(int(round(t0 * 30)), int(round(t1 * 30)))]
def main(a):
    if a[0] == "cards":
        DRY[0] = True
        for n, *_ in SHOTS:
            for q_ in a[2:] or [n]:                                                                    # "S5" = the whole shot, "S5@19,20.5" = these seconds
                if q_.split("@")[0] != n: continue
                for x in ([round(float(v) * 30) / 30 for v in q_.split("@")[1].split(",")] if "@" in q_ else times(n)):
                    try: globals()[n](x)
                    except Stop: pass
        json.dump(NEED, open(a[1], "w")); print(len(NEED), "people pictures"); return
    pdir, out, n = a[:3]; os.makedirs(out, exist_ok=True); ts = [round(float(x) * 30) / 30 for x in a[3:]] or times(n); wi, wn = int(os.environ.get("PART", 0)), int(os.environ.get("PARTS", 1))
    for j, t in enumerate(ts):
        fn = f"{out}/f{int(round(t * 30)):04d}.jpg"
        if j % wn != wi or (len(a) < 4 and os.path.exists(fn)): continue
        z = time.time(); E.save(fn + ".part.jpg", grade(n, frame(n, t, pdir))); os.replace(fn + ".part.jpg", fn); print(n, round(t, 2), round(time.time() - z, 1), "s", flush=True)
if __name__ == "__main__": main(sys.argv[1:])
