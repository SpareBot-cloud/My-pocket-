#!/usr/bin/env python3
"""Soft things and film look of the bucket-of-sand Short, laid over the Blender pictures (blender-bg/sndsets.py). Same usage as bls_post.py, whose mist, steam and sprites it uses.
   wet = damp grey morning on the hill, top = sunny summit, morn = depot and doorstep in the morning sun"""
import bls_post as P
from bls_post import *
P.MISTS.update(wet=dict(base=1 / 2300, low=1 / 620, top=24, col=None), top=dict(base=1 / 5200, low=1 / 1900, top=26, col=(0.78, 0.83, 0.90), sky=0.97), morn=dict(base=1 / 2600, low=1 / 520, top=12, col=(0.93, 0.86, 0.74), sky=0.95)); P.LIGHT.update(wet=0.84, top=1.0, morn=1.0)
P.FILM.update(wet=("day", 0.34, 0.004, 0.94), top=("dawn", 0.34, 0.004, 0.98), morn=("dawn", 0.36, 0.004, 0.95))
_layers = P.layers
def layers(z, r=9):
    """the live part is drawn smaller, so its distances come in little steps: even them out on solid surfaces, or they show as a grid in the steam"""
    k = np.ones((5, 5), np.uint8); return _layers(np.where(cv2.dilate(z, k) - cv2.erode(z, k) < 0.03 * z, cv2.GaussianBlur(z, (0, 0), 1.6), z).astype(np.float32), r)
P.layers = layers
DRV = (-2.40, -0.80, 0.80, 2.40); WHITE = np.array([0.93, 0.95, 0.97]); SAND = np.array([0.86, 0.70, 0.44])
def puffrun(img, z, cam, t, src, rate, life, v, r0, r1, al, col, seed=0, gate=None, lum=(0.25, 0.75), stretch=1.0):
    """puffs born at src(tb) with speed v +- spread, slowing down and spreading"""
    todo = []
    for i in range(int((t - life) * rate), int(t * rate) + 1):
        tb = (i + rnd(i, seed)) / rate; a = t - tb
        if not 0 < a < life: continue
        g = gate(tb) if gate else 1.0
        if g <= 0.01: continue
        w = np.array(v) * np.array([0.6 + 0.8 * rnd(i, seed + 1), 2 * rnd(i, seed + 2) - 1, 0.5 + rnd(i, seed + 3)]); q = np.asarray(src(tb, i), float) + w * (1 - math.exp(-3 * a)) / 3 + np.array([0, 0, 0.10 * a]); u = a / life; todo.append((q, r0 + (r1 - r0) * u ** 0.7, al * g * float(sm(u * 9) * (1 - u) ** 1.3), i))
    for q, r, a, i in sorted(todo, key=lambda e: -np.linalg.norm(e[0] - cam.c)): stamp(img, z, cam, q, r, a, col, i % len(P.PA), rnd(i, seed + 5) * 360, stretch, None, 1.0, lum, 0.4 * r)
def spray(img, z, cam, t, k=1.0, until=99.0):
    """the spinning drivers throw a low wet mist back down the hill"""
    z = cv2.resize(cv2.morphologyEx(cv2.resize(z, (W // 4, H // 4), interpolation=cv2.INTER_NEAREST), cv2.MORPH_CLOSE, np.ones((15, 15), np.uint8)), (W, H), interpolation=cv2.INTER_LINEAR)          # thin and small things (spokes, flying leaves, sand) sit inside the mist, they do not cut holes in it
    keep = cam.zl; cam.zl = P.layers(z.astype(np.float32))
    for j, x in enumerate(DRV): puffrun(img, z, cam, t, lambda tb, i: cam.eng((x - 0.10, -0.78, 0.05)), 26, 0.75, (-2.4, 0.30, 0.75), 0.05, 0.34, 0.16 * k, WHITE * 0.86, seed=11 * j + 1, gate=lambda tb: float(tb < until))
    cam.zl = keep
def leak(img, z, cam, t, k=1.0):
    """steam from the cylinder cocks and the pop valve of a standing engine"""
    puffrun(img, z, cam, t, lambda tb, i: cam.eng((4.2, -1.25, 0.55)), 16, 1.5, (0.5, 0.9, 0.35), 0.06, 0.55, 0.20 * k, WHITE, seed=71)
def motes(img, cam, t, n=70, col=(1.0, 0.90, 0.68), k=0.5, seed=3):
    """dust and pollen floating in the sun, soft because they are close to the lens"""
    lay = np.zeros((H // 2, W // 2, 3), np.float32)
    for i in range(n): x = (rnd(i, seed) * 1.2 - 0.1 + 0.012 * t * (rnd(i, seed + 1) + 0.3) + 0.010 * math.sin(t * 0.9 + i)) % 1.1; y = (rnd(i, seed + 2) * 1.2 - 0.008 * t * (rnd(i, seed + 3) + 0.2) + 0.008 * math.sin(t * 0.7 + 2 * i)) % 1.1; r = 1.2 + 5.5 * rnd(i, seed + 4) ** 3; a = (0.35 + 0.65 * rnd(i, seed + 5)) * (0.55 + 0.45 * math.sin(t * 1.3 + i * 1.9)) / (1 + 0.35 * r); cv2.circle(lay, (int(x * W / 2 * 8), int(y * H / 2 * 8)), int(r * 8), tuple(float(c * a) for c in col), -1, cv2.LINE_AA, 3)
    img += cv2.resize(cv2.GaussianBlur(lay, (0, 0), 1.1), (W, H), interpolation=cv2.INTER_LINEAR) * k
def beams(img, z, ang=-32.0, k=0.10, seed=2, col=(1.0, 0.87, 0.62), t=0.0, top=0.9):
    """fake sun beams falling from the upper left: soft stripes, thinner toward the ground, only where there is air in front of something"""
    y, x = np.mgrid[0:H // 8, 0:W // 8].astype(np.float32); a = math.radians(ang); u = (x * math.cos(a) + y * math.sin(a)) / 17.0; s = sm((vn(u + 0.03 * t, u * 0 + 1.5, seed) - 0.45) / 0.35) * np.clip(1 - y / (H / 8) / top, 0, 1) ** 0.8; s = cv2.resize(cv2.GaussianBlur(s.astype(np.float32), (0, 0), 1.6), (W, H), interpolation=cv2.INTER_LINEAR); img += (s * np.clip(z / 30.0, 0.12, 1.0))[..., None] * np.array(col, np.float32) * k
LEAF = np.array([(0, -1), (0.42, -0.45), (0.50, 0.1), (0.25, 0.65), (0, 1), (-0.25, 0.65), (-0.50, 0.1), (-0.42, -0.45)], float)
LCOL = np.array([(0.52, 0.17, 0.02), (0.60, 0.33, 0.04), (0.40, 0.09, 0.02), (0.34, 0.19, 0.06)])
def drift(img, z, cam, t, n=46, lum=0.42, seed=5, near=2.2):
    """autumn leaves sailing down through the air, turning over as they fall; fixed in the world and hidden by what stands in front of them"""
    L = np.array([16.0, 16.0, 9.0])
    for i in range(n):
        r = [rnd(i, seed + k) for k in range(8)]; p = np.array(r[:3]) * L + np.array([0.5 + 0.7 * r[3], 0.5 * (r[4] - 0.5), -(0.55 + 0.4 * r[5])]) * t + np.array([0.28 * math.sin(2.1 * t + 9 * r[6]), 0.22 * math.cos(1.7 * t + 7 * r[7]), 0]); p = (p - cam.c + L / 2) % L - L / 2 + cam.c; u, v, d = cam.px(p); q0 = (p - cam.E[:3, 3]) @ cam.E[:3, :3] if cam.E is not None else (0, 9, 0)
        if abs(q0[1]) < 2.0 and q0[2] < 5 or d < near or not (-40 < u < W + 40 and -40 < v < H + 40): continue
        sz = 0.034 * (0.7 + 0.6 * r[3]) * cam.f / d; a = 2.3 * t * (0.6 + r[4]) + 6.3 * r[5]; f = math.cos(3.1 * t * (0.5 + r[6]) + 6.3 * r[7]); q = LEAF * sz * np.array([0.25 + 0.75 * abs(f), 1.0]); c, e = math.cos(a), math.sin(a); q = q @ np.array([[c, e], [-e, c]]); m = int(sz * 1.3) + 4; x0, y0 = int(u) - m, int(v) - m; k = np.zeros((2 * m, 2 * m), np.float32)
        for b in (-0.33, 0, 0.33): cv2.fillConvexPoly(k2 := np.zeros_like(k), np.round((q + [u - x0, v - y0 + b * 0.75 / 60 * cam.f / d]) * 16).astype(np.int32), 1.0, cv2.LINE_AA, 4); k += k2 / 3
        k = cv2.GaussianBlur(k, (0, 0), 0.6 + 0.9 * max(0.0, 5 / d - 1)); X0, Y0, X1, Y1 = max(x0, 0), max(y0, 0), min(x0 + 2 * m, W), min(y0 + 2 * m, H)
        if X1 <= X0 or Y1 <= Y0: continue
        k = k[Y0 - y0:Y1 - y0, X0 - x0:X1 - x0] * cv2.GaussianBlur((z[Y0:Y1, X0:X1] > d).astype(np.float32), (0, 0), 1.2); img[Y0:Y1, X0:X1] = img[Y0:Y1, X0:X1] * (1 - k[..., None]) + k[..., None] * LCOL[i % 4] * lum * (0.65 + 0.5 * abs(f))
def vn(x, y, s=0): return P.vn(np.asarray(x, np.float32), np.asarray(y, np.float32), s)
def s7x(t): return 688.0 + 0.95 * (1 - float(sm((t - 26.0) / 3.1))) + 0.10 * float(sm((t - 29.65) / 0.65))
def shot_fx(name, img, z, cam, meta, t):
    look = meta["look"]; M = P.MISTS[look]; zref = cam.c[2] - 3.0
    if name == "S5": zref = cam.c[2] - 30.0; M = dict(M, low=1 / 260, top=16)
    if name == "S4": M = dict(M, base=1 / 2600, low=1 / 900)
    if name == "S12": cam.zl = P.layers(np.where(z > 220, 2500.0, z).astype(np.float32))          # the far tree is out of focus: its soft edge (half tree, half sky) must not turn into haze
    if name == "S2a":                                                       # the train is out of focus here: the mist gets a soft rim too
        mist(img, cam.zl, cam, M, t, zref); c = cam.fog[1].astype(np.float32); m0 = cv2.GaussianBlur(mist(img * 0, cam.zl, cam, dict(M, col=tuple(c)), t, zref).astype(np.float32), (0, 0), 5.0); img = img * (1 - m0 / c) + m0
    elif name not in ("S9a", "S9b"): img = mist(img, cam.zl, cam, M, t, zref)
    if name in ("S3", "S9a"): img = img * (1.28 if name == "S3" else 0.64)
    em = meta["emit"]
    if em and name not in ("S4", "S9a", "S9b", "S7a"): steam(img, z, cam, em, t, look, {"S3": 0.8, "S10": 0.8, "S12": 0.7}.get(name, 1.0))
    if name in ("S1a", "S1b", "S2b", "S6a", "S6b"): spray(img, z, cam, t, 1.5 if name == "S2b" else 1.0)
    if name in ("S3", "S10", "S12", "S7b"): leak(img, z, cam, t)
    if name == "S7a":                                                       # crunch: a low puff of sand dust where the wheel bites
        for vx, n in ((-1.0, 40), (0.8, 24)): puffrun(img, z, cam, t, lambda tb, i: cam.eng((-2.40 - 0.10 + 0.20 * rnd(i, 3), -0.90, 0.03)), n, 0.95, (vx, 0.30, 0.16), 0.02, 0.17, 0.26, SAND, seed=n, gate=lambda tb: float(sm((tb - 27.22) / 0.05) * (1 - 0.85 * sm((tb - 27.5) / 0.9))) + 0.5 * float(29.70 < tb < 29.95))
        spray(img, z, cam, t, 0.7, 27.25)
    if name == "S8": puffrun(img, z, cam, t, lambda tb, i: cam.eng((-2.55, -0.80, 0.10)), 18, 0.8, (-0.7, 0.3, 0.3), 0.03, 0.16, 0.15, WHITE, seed=9)
    if name == "S4":                                                        # the fire door breathes
        u, v, d = cam.px(cam.eng((-4.08, 0.0, 2.14))); y, x = np.mgrid[0:H // 8, 0:W // 8].astype(np.float32); q = np.exp(-((x * 8 - u) ** 2 + (y * 8 - v) ** 2) / (2 * 260.0 ** 2)) * (0.055 + 0.022 * math.sin(t * 23) + 0.018 * math.sin(t * 37.3 + 1)); img += cv2.resize(q, (W, H), interpolation=cv2.INTER_LINEAR)[..., None] * np.array([1.0, 0.42, 0.12], np.float32)
    if name == "S4": beams(img, np.minimum(z, 3.0) * 4, -58, 0.05, 5, (0.95, 0.92, 0.85), t); puffrun(img, z, cam, t, lambda tb, i: cam.eng((-4.15, 0.35 - 0.7 * rnd(i, 9), 2.10)), 7, 2.2, (-0.25, 0.1, 0.35), 0.05, 0.42, 0.05, WHITE * 0.8, seed=31); motes(img, cam, t, 40, (1.0, 0.62, 0.30), 0.35)
    if name == "S9a": puffrun(img, z, cam, t, lambda tb, i: (-0.28 if tb < 38 else 0.41, -0.12, 1.50 + 0.17 * float(tb > 38)), 10, 1.0, (0.45, 0.06, 0.16), 0.03, 0.19, 0.22, np.array([1, 1, 1.0]), seed=8, gate=lambda tb: float(36.0 < tb < 36.75 or 38.32 < tb < 38.8))
    if name == "S9b": puffrun(img, z, cam, t, lambda tb, i: (float(np.interp(tb, [38.8, 39.3, 40.1, 41.4, 42.55, 42.8, 44], [-4.1, -3.9, -2.6, -0.6, 0.75, 0.82, 0.82])) + 2.3 - 1.6 * rnd(i, 4), -3.2 + 3.0 * rnd(i, 6), 0.25), 26, 1.1, (1.2, 0.8, 1.1), 0.25, 1.5, 0.15, SAND * 1.05, seed=2, gate=lambda tb: float(tb < 42.75)); motes(img, cam, t, 60, (1.0, 0.82, 0.45), 0.6)
    if name == "S11" and cam.E is None: pass
    if look == "morn": beams(img, z, -34, 0.085 if name == "S3" else 0.05, 2, t=t); motes(img, cam, t, 60 if name == "S3" else 24, k=0.45)
    if look == "top": beams(img, z, -30, 0.05, 7, t=t); motes(img, cam, t, *((12, (1.0, 0.90, 0.68), 0.2) if name == "S11" else (70, (1.0, 0.90, 0.68), 0.5)))
    if name not in ("S4", "S9a", "S9b", "S2a"): drift(img, z, cam, t, {"S8": 16, "S2b": 24, "S11": 24, "S7a": 20}.get(name, 46), 0.42 if look == "wet" else 0.85)
    return img
P.shot_fx = shot_fx
if __name__ == "__main__": P.main()
