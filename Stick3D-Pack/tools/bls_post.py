#!/usr/bin/env python3
"""usage: <bpy python with numpy, scipy, opencv> bls_post.py <raw dir> <out dir> <shot> [t ...]     single pictures
       bls_post.py --seq <raw dir> <out dir> <shot> [part parts]     every frame of the shot, 30 a second (frames in between are made here: tween)
Everything soft in the blastpipe Short is laid over the Blender pictures here, from their distance picture and camera (blsshots.py): valley mist, chimney steam, flames, air arrows, sparks,
hose water, then the film look (tools/still_fx.py: bloom, halation, corner blur, grade). A pure function of time, so steam and mist can be retuned without rendering again."""
import sys, os, json, math, glob, re
import numpy as np, cv2
here = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, here); sys.path.insert(1, os.path.join(here, "../blender-bg")); import still_fx
from scipy.ndimage import zoom
W, H = 1080, 1920; GEN = os.path.expanduser("~/.cache/bls_gen"); GAM = 2.2
sm = lambda v: (lambda t: t * t * (3 - 2 * t))(np.clip(v, 0.0, 1.0))
def rnd(i, k): v = math.sin(i * 127.1 + k * 311.7) * 43758.5453; return v - math.floor(v)
# ---------------------------------------------------------------- noise
_R = np.random.default_rng(7).random((256, 256)).astype(np.float32)
def vn(x, y, s=0): return cv2.remap(_R, (np.mod(x + s * 37.3, 256)).astype(np.float32), (np.mod(y + s * 61.7, 256)).astype(np.float32), cv2.INTER_LINEAR, borderMode=cv2.BORDER_WRAP)
def _fbm(x, y, s, o):
    r, w, t = 0.0, 1.0, 0.0
    for k in range(o): r = r + w * vn(x, y, s + k); t += w; w *= 0.5; x, y = 2.03 * (0.8 * x - 0.6 * y), 2.03 * (0.6 * x + 0.8 * y)
    return r / t
# ---------------------------------------------------------------- steam puffs: ray-marched once from a billowy 3D noise, lit from above
def puffs(n=18, N=88):
    f = f"{GEN}/puffs_v4.npz"
    if os.path.exists(f): d = np.load(f); return d["L"], d["A"]
    os.makedirs(GEN, exist_ok=True); g = np.linspace(-1, 1, N); X, Y, Z = np.meshgrid(g, g, g, indexing="ij"); R = np.sqrt(X * X + Y * Y + Z * Z); Ls, As = [], []
    for i in range(n):
        rg = np.random.default_rng(100 + i); n3 = 0
        for o, (c, w) in enumerate(((3, 1.0), (6, 0.62), (12, 0.36), (24, 0.2))): q = zoom(rg.random((c + 2,) * 3), N / (c + 1), order=1)[:N, :N, :N]; n3 = n3 + w * (1 - np.abs(2 * q - 1))                     # billows
        n3 = (n3 - n3.min()) / (n3.max() - n3.min()); sq = rg.uniform(0.85, 1.25, 3); R2 = np.sqrt((X * sq[0]) ** 2 + (Y * sq[1]) ** 2 + (Z * sq[2]) ** 2); rho = np.clip((0.95 - R2 * 1.62 + (n3 - 0.55) * 1.7) * 2.2, 0, 1) * np.clip((1 - R) * 6, 0, 1); T = np.exp(-np.cumsum(rho[:, :, ::-1], 2)[:, :, ::-1] * 0.085); tr = np.ones((N, N)); L = np.zeros((N, N))
        for y in range(N): a = 1 - np.exp(-rho[:, y] * 0.13); L += tr * a * (0.44 + 0.56 * T[:, y]); tr *= 1 - a
        A = 1 - tr; Ls.append(cv2.resize((L / np.maximum(A, 1e-3)).T[::-1].astype(np.float32), (256, 256), interpolation=cv2.INTER_CUBIC)); As.append(np.clip(cv2.resize(A.T[::-1].astype(np.float32), (256, 256), interpolation=cv2.INTER_CUBIC), 0, 1))
    np.savez_compressed(f, L=np.array(Ls, np.float16), A=np.array(As, np.float16)); return np.array(Ls), np.array(As)
class Cam:
    def __init__(s, f):
        s.M = np.array(f["M"]); s.R = s.M[:3, :3]; s.c = s.M[:3, 3]; s.f = f["lens"] / 36.0 * W; s.pts = f.get("pts", {}); s.E = np.array(f["eng"]) if f.get("eng") else None
    def px(s, p): q = (np.asarray(p, float) - s.c) @ s.R; z = -q[..., 2]; zz = np.maximum(z, 1e-3); return W / 2 + q[..., 0] / zz * s.f, H / 2 - q[..., 1] / zz * s.f, z
    def ray(s, sc=1): x, y = np.meshgrid((np.arange(W // sc) + 0.5) * sc, (np.arange(H // sc) + 0.5) * sc); d = np.stack([(x - W / 2) / s.f, -(y - H / 2) / s.f, -np.ones_like(x)], -1); d /= np.linalg.norm(d, axis=-1, keepdims=True); return d @ s.R.T
    def eng(s, p): p = np.asarray(p, float); return p @ s.E[:3, :3].T + s.E[:3, 3]
# ---------------------------------------------------------------- mist lying in the valley + distance haze
MISTS = {"rain": dict(base=1 / 1500, low=1 / 420, top=26, col=None), "dry": dict(base=1 / 2600, low=1 / 1700, top=30, col=None), "sun": dict(base=1 / 3600, low=1 / 1100, top=22, col=(0.80, 0.82, 0.84), sky=0.93), "yard": None, "stage": None}
def layers(z, r=9):
    """leaves in front of far hills: one pixel holds both. returns near and far distance round each pixel and the share of the far one, so fog and steam are mixed by layer and no pale rim is left on foliage"""
    k = np.ones((r, r), np.uint8); mix = lambda n, f: np.clip((z - n) / np.maximum(f - n, 1e-3), 0, 1); zn, zf = cv2.erode(z, k), cv2.dilate(z, k); a = mix(zn, zf)
    far = cv2.erode(z, np.ones((5, 5), np.uint8)) > 28; n2 = cv2.erode(np.where(far, z, 1e6).astype(np.float32), k); g = lambda q: cv2.GaussianBlur(q.astype(np.float32), (0, 0), 2.2)     # distance is grainy where leaves are motion-blurred (the picture is not): even it out beyond the trains
    m = far & (zf - n2 > 0.01 * zf); return np.where(far, n2, zn), zf, np.where(m, g(mix(n2, zf) * m) / (g(m) + 1e-4), a)     # only where two layers really meet: an even spot has no share to pass on
def mist(img, zl, cam, P, t, zref):
    """P = dict(base, low = density in the mist layer, top = layer height above zref); the mist is summed once on a coarse grid of view rays and depth steps, then looked up per pixel"""
    sc, n, far, pw = 12, 28, 1800.0, 1.8; d = cam.ray(sc); e = ((np.arange(n + 1) / n) ** pw) * far; tau = [np.zeros(d.shape[:2], np.float32)]
    for i in range(n):
        m = (e[i] + e[i + 1]) / 2; p = cam.c + d * m; h = p[..., 2] - zref; lay = np.exp(-np.maximum(h, 0) / P["top"]) * sm((h + 60) / 40.0); q = _fbm(p[..., 0] / 95 + t * 0.012, p[..., 1] / 95 + h / 45, 3, 4); tau.append(tau[-1] + ((P["base"] + P["low"] * lay * np.clip((q - 0.36) * 4.2, 0, 2.2)) * (e[i + 1] - e[i])).astype(np.float32))
    T = np.exp(-np.stack(tau)).astype(np.float32); T = np.stack([cv2.resize(q, (W // 2, H // 2), interpolation=cv2.INTER_LINEAR) for q in T]); iy, ix = np.mgrid[0:H, 0:W]; iy //= 2; ix //= 2
    def look(z): u = np.clip((np.minimum(z, far - 1) / far) ** (1 / pw) * n, 0, n - 1e-3); k = u.astype(np.int32); f = u - k; return T[k, iy, ix] * (1 - f) + T[k + 1, iy, ix] * f
    zn, zf, a = zl; Tp = look(zn) * (1 - a) + look(zf) * a; colr = np.array(P["col"]) if P["col"] else None
    if colr is None: s = 8; g = img[::s, ::s]; sky = zn[::s, ::s] > 2300; colr = (np.median(g[sky], 0) * 0.94 + 0.02) if sky.sum() > 120 else np.array([0.46, 0.49, 0.53])
    if P.get("sky"): Tp = np.where(zf > 2300, look(zn) * (1 - a) + P["sky"] * a, Tp); Tp = np.where(zn > 2300, P["sky"], Tp)
    Tp = Tp[..., None].astype(np.float32); cam.fog = (P["base"] + 0.35 * P["low"], colr); return img * Tp + colr.astype(np.float32) * (1 - Tp)
# ---------------------------------------------------------------- sprites
def stamp(img, z, cam, P, r, alpha, col, var, rot, stretch=1.0, vdir=None, soft=1.0, lum=(0.0, 1.0), dz=0.0, ero=0.0, fogk=1.0):
    """one puff: centre P (world), radius r (m)"""
    u, v, d = cam.px(P)
    if d < 0.4: return
    R = 1.28 * r / d * cam.f
    if R < 0.8 or u < -R * 1.5 or u > W + R * 1.5 or v < -R * 1.5 or v > H + R * 1.5: return
    if d < 6 * r: alpha *= float(sm((d - 0.8 * r) / (2.5 * r)))                                      # thins out when the camera flies into it
    if alpha < 0.004: return
    ang = rot; sx = sy = R / 128.0
    if stretch > 1.02 and vdir is not None: a, b, _ = cam.px(P + vdir * r); ang = math.degrees(math.atan2(v - b, a - u)); sx *= stretch; sy /= math.sqrt(stretch)
    M = cv2.getRotationMatrix2D((128, 128), ang, 1.0); c, s = math.cos(math.radians(ang)), math.sin(math.radians(ang)); M = np.array([[c * sx, s * sy, 0], [-s * sx, c * sy, 0]], np.float64); q = M[:, :2] @ np.array([128, 128]); hw, hh = abs(M[0, 0]) * 128 + abs(M[0, 1]) * 128, abs(M[1, 0]) * 128 + abs(M[1, 1]) * 128
    x0, x1, y0, y1 = max(0, int(u - hw) - 1), min(W, int(u + hw) + 2), max(0, int(v - hh) - 1), min(H, int(v + hh) + 2)
    if x1 <= x0 or y1 <= y0: return
    M[:, 2] = np.array([u - x0, v - y0]) - q; sz = (x1 - x0, y1 - y0); A = cv2.warpAffine(PA[var], M, sz, flags=cv2.INTER_LINEAR); A = (np.clip((A - ero) / max(1e-3, 1 - ero), 0, 1) if ero else A) * alpha; L = cv2.warpAffine(PL[var], M, sz, flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE); zn, zf, fa = [q[y0:y1, x0:x1] for q in cam.zl]; dd = float(np.linalg.norm(np.asarray(P, float) - cam.c)); vis = lambda q: np.clip((q + dz - dd + 0.6 * r * soft) / (1.2 * r * soft + 1e-3), 0, 1); A = A * (vis(zn) * (1 - fa) + vis(zf) * fa); A = A[..., None]
    c = np.asarray(col, np.float32) * (lum[0] + lum[1] * L[..., None])
    if getattr(cam, "fog", None): k = math.exp(-cam.fog[0] * d * 0.8 * fogk); c = c * k + cam.fog[1] * (1 - k)
    img[y0:y1, x0:x1] = img[y0:y1, x0:x1] * (1 - A) + c * A
LIGHT = {"rain": 0.80, "dry": 0.86, "sun": 1.0, "yard": 1.0, "stage": 0.8}; WIND = np.array([-1.2, 1.9, 0.0])
def track(p, x): x = min(len(p) - 1.0, max(0.0, x)); i = min(len(p) - 2, int(x)); return p[i] + (p[i + 1] - p[i]) * (x - i)     # smooth place between two samples: rounding put the steam up to half a metre in front of a fast chimney
def steam(img, z, cam, em, t, look, boost=1.0):
    """steam from every chimney: sharp white chuffs that shoot up (jet) or a slow grey drift that lies back over the train (lazy)"""
    todo = []
    for e in em:
        p = np.array(e["p"]); t0, dt = e["t0"], e["dt"]; at = lambda q: track(p, (q - t0) / dt); val = lambda k, q: (e[k][min(len(e[k]) - 1, max(0, int(round((q - t0) / dt))))] if isinstance(e.get(k), list) else e.get(k, 0)); jet = e["kind"] == "jet"; far = np.linalg.norm(at(t) - cam.c); rate = (70 if jet else 17) * (1.5 if far < 12 else 1.0 if far < 90 else 0.62); life = (4.6 if jet else 6.0); i1 = int(t * rate); i0 = int((t - life) * rate) + 1; pw = val("power", t); lit = LIGHT[look]; seed = sum(map(ord, e["name"])) % 97
        for i in range(i0, i1 + 1):
            tb = i / rate + 0.6 / rate * rnd(i, seed); a = t - tb
            if a < 0 or a > life: continue
            p0 = at(tb); vt = (at(tb + 0.05) - at(tb - 0.05)) / 0.1; ph = (val("dist", tb) / (2 * math.pi * e.get("dr", 1.0)) * 4) % 1.0; beat = max(0.0, math.sin(math.pi * min(1.0, ph / 0.62))) ** 1.3; r4 = [rnd(i, seed + k) for k in range(1, 9)]; m = e.get("r", 0.2)
            if jet: v0 = (10.5 + 11.0 * beat) * (0.85 + 0.3 * pw ** 0.5) * (0.85 + 0.3 * r4[0]); k = 1.45; cone = 0.055; r = (m * 0.95 + 0.95 * a ** 0.85 * (0.75 + 0.5 * r4[1])) * (0.8 + 0.35 * pw); al = (0.42 + 0.58 * beat) * (0.97 * math.exp(-a / 1.5)) * float(sm((life - a) / 1.2)); col = np.array(e["col"]) * lit * 1.16
            else: v0 = 2.6 + 1.3 * r4[0]; k = 0.75; cone = 0.22; r = m * 0.75 + 0.62 * a ** 0.8 * (0.7 + 0.6 * r4[1]); al = 0.90 * math.exp(-a / 1.9) * float(sm((life - a) / 1.5)) * (0.55 + 0.45 * pw); col = np.array(e["col"]) * lit * 1.05
            dirv = np.array([(r4[2] - 0.5) * 2 * cone, (r4[3] - 0.5) * 2 * cone, 1.0]); D = (1 - math.exp(-k * a)) / k; kt = 0.9; Dt = (1 - math.exp(-kt * a)) / kt; tw = 0.55 * a ** 1.25; off = np.array([math.sin(i * 1.7 + a * 1.3), math.cos(i * 2.3 + a * 1.1), 0.6 * math.sin(i * 0.9 + a)]) * tw * (0.7 if jet else 0.55); q = p0 + dirv * v0 * D + vt * Dt + WIND * (0.6 if look != "sun" else 0.4) * (a - Dt) + off + np.array([0, 0, (0.55 if jet else 0.28) * a * a / (1 + 0.5 * a)])
            vel = dirv * v0 * math.exp(-k * a) + vt * math.exp(-kt * a); sp = np.linalg.norm(vel); st = 1 + min(1.3, sp * 0.030 / max(r, 0.12)) if a < 0.5 else 1.0; todo.append((np.linalg.norm(q - cam.c), q, r, min(0.97, al * boost * e.get("dens", 1.0)), col, i % len(PA), (r4[5] * 360 + (r4[6] - 0.5) * 60 * a), st, vel / max(sp, 1e-3), 0.75 * float(sm(a / life)) if jet else 0.45 * a / life, 0.35 if e.get("clear") else 1.0))
    for _, q, r, al, col, v, rot, st, vd, er, fk in sorted(todo, key=lambda x: -x[0]): stamp(img, z, cam, q, r, al, col, v, rot, st, vd, ero=er, fogk=fk)
# ---------------------------------------------------------------- light things: sparks, arrows, flames, water
def add_glow(img, lay, r, k): h = cv2.resize(lay, (W // 4, H // 4), interpolation=cv2.INTER_AREA); h = cv2.GaussianBlur(h, (0, 0), r / 4); img += cv2.resize(h, (W, H), interpolation=cv2.INTER_LINEAR) * k
def sparks(img, z, cam, em, t, n=60, k=1.0):
    e = [e for e in em if e["kind"] == "jet"][0]; p = np.array(e["p"]); at = lambda q: track(p, (q - e["t0"]) / e["dt"]); lay = np.zeros_like(img); rate = n / 1.1
    for i in range(int((t - 1.1) * rate), int(t * rate) + 1):
        a = t - i / rate
        if a < 0 or rnd(i, 9) < 0.25: continue
        q = lambda b: at(i / rate) + np.array([(rnd(i, 1) - .5) * 2.2, (rnd(i, 2) - .5) * 2.2, 9 + 8 * rnd(i, 3)]) * (1 - math.exp(-1.6 * b)) / 1.6 + np.array([math.sin(13 * b + i), math.cos(11 * b + i * 2), 0]) * 0.16 * b + (at(i / rate + .05) - at(i / rate - .05)) / .1 * (1 - math.exp(-1.1 * b)) / 1.1; x0, y0, d0 = cam.px(q(a)); x1, y1, _ = cam.px(q(max(0, a - 0.0038)))
        if d0 > 0.3: cv2.line(lay, (int(x0 * 8), int(y0 * 8)), (int(x1 * 8), int(y1 * 8)), tuple(np.array([1.0, 0.46, 0.10]) * 1.7 * math.exp(-a * 2.4) * (0.5 + rnd(i, 5))), max(2, int((0.0020 + 0.0040 * rnd(i, 6) ** 2) / d0 * cam.f)), cv2.LINE_AA, 3)
    g = cv2.GaussianBlur(lay, (0, 0), 1.3)[..., :1]; a = np.clip(g * 1.1 * k, 0, 0.95); hot = np.clip(g * 1.2 - 0.45, 0, 1); img[:] = img * (1 - a) + (np.array([1.0, 0.30, 0.04], np.float32) * (1 - hot) + np.array([1.0, 0.72, 0.28], np.float32) * hot) * a; add_glow(img, lay, 10, 0.5 * k)          # drawn over the white steam, so they stay orange
def arrow(lay, msk, cam, path, u0, ln, w, col, head=2.3, alpha=1.0):
    """a ribbon arrow lying along a path (engine metres) from arc length u0 - ln to u0"""
    P = np.array(path, float); s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]); hl = head * w * 1.25; us = np.linspace(max(0.0, u0 - ln), min(s[-1], u0), 26)
    if us[-1] - us[0] < 0.4 * w: return
    q = np.stack([np.interp(us, s, P[:, k]) for k in range(3)], 1); x, y, d = cam.px(cam.eng(q)); pw = w / d * cam.f; c = np.stack([x, y], 1); tn = np.gradient(c, axis=0); tn /= np.linalg.norm(tn, axis=1, keepdims=True) + 1e-6; nn = np.stack([-tn[:, 1], tn[:, 0]], 1); back = us[-1] - us; body = back > hl; wd = np.where(body, 0.5 * pw * np.clip(0.25 + 0.75 * (us - us[0]) / (0.55 * ln), 0, 1), head * 0.5 * pw * np.clip(back / hl, 0, 1)); j = int(np.argmin(np.abs(back - hl))); fade = np.clip((us - us[0]) / (0.5 * ln), 0, 1) ** 0.8
    L, R = c + nn * wd[:, None], c - nn * wd[:, None]; m = np.zeros((H, W), np.float32)
    for i in range(len(c) - 1): cv2.fillConvexPoly(m, np.round(np.array([L[i], L[i + 1], R[i + 1], R[i]]) * 16).astype(np.int32), float(fade[i + 1]), cv2.LINE_AA, 4)
    m *= alpha; shade = np.array(col, np.float32); lay[:] = np.where(m[..., None] > msk[..., None], shade, lay); np.maximum(msk, m, out=msk)
def lay_arrows(img, lay, msk, glow=0.55):
    e = cv2.GaussianBlur((msk > 0.25).astype(np.float32), (0, 0), 2.6); rim = np.clip(e * 1.6, 0, 1) * (1 - msk); img[:] = img * (1 - 0.55 * rim[..., None]); a = cv2.GaussianBlur(msk, (0, 0), 0.8)[..., None]; img[:] = img * (1 - 0.92 * a) + lay * 0.92 * a; add_glow(img, lay * msk[..., None], 22, glow)
FLK = [0, 0.18, 0.38, 0.60, 0.80, 1.0, 1.4]; FLC = {"hot": [(0, 0, 0), (0.42, 0.03, 0.0), (0.95, 0.20, 0.01), (1.2, 0.55, 0.05), (1.4, 0.95, 0.25), (1.6, 1.45, 0.85), (1.7, 1.65, 1.3)], "dull": [(0, 0, 0), (0.12, 0.008, 0.0), (0.42, 0.045, 0.004), (0.75, 0.14, 0.01), (0.9, 0.28, 0.03), (0.95, 0.4, 0.06), (1.0, 0.5, 0.1)]}
def flames(img, z, cam, t, fire, tint, lean):
    """flame tongues over the coal, three layers deep, seen through the cut side of the firebox"""
    x0, x1, z0, z1 = cam.pts["box"]; yb = cam.pts["ybk"][0]; gw, gh = 640, int(640 * (z1 - z0) / (x1 - x0)); U, V_ = np.meshgrid(np.linspace(0, 1, gw), np.linspace(1, 0, gh)); acc = np.zeros_like(img); sx = (x1 - x0)
    for k, f in enumerate((0.85, 0.5, 0.18)):
        y = yb * f; hh = V_ * (z1 - z0); uu = U * sx - lean * hh * (0.4 + 0.6 * V_); wob = (_fbm(uu * 2.3 + 11 * k, hh * 1.6 - t * (2.1 + 2.2 * fire), 5 + k, 3) - 0.5) * 0.35; n = _fbm((uu + wob) * 5.2 + 17 * k, hh * 1.9 - t * (3.0 + 4.0 * fire), 9 + k, 4); top = (0.16 + 0.98 * fire) * (0.55 + 0.9 * _fbm(uu * 2.6 + t * 0.7 + 5 * k, 0 * uu + t * 1.1, 21 + k, 3)); v = np.clip(1.10 - hh / np.maximum(top, 0.03) + (n - 0.5) * 2.1, 0, 1.4) * np.clip(np.minimum(U, 1 - U) * 14, 0, 1) * np.clip((1 - V_) * 8, 0, 1) * np.clip((hh - 0.10 * _fbm(uu * 9 + 3 * k, 0 * uu + t * 3, 31 + k, 2)) / 0.09, 0, 1)
        c = np.stack([np.interp(v, FLK, [q[j] for q in FLC[tint]]) for j in range(3)], -1).astype(np.float32); cor = cam.eng([(x0, y, z1), (x1, y, z1), (x1, y, z0), (x0, y, z0)]); a, b, d = cam.px(cor); M = cv2.getPerspectiveTransform(np.float32([[0, 0], [gw, 0], [gw, gh], [0, gh]]), np.float32(np.stack([a, b], 1))); w = cv2.warpPerspective(c, M, (W, H), flags=cv2.INTER_LINEAR); vis = np.clip((z - d.mean() + 0.10) / 0.12, 0, 1)[..., None]; acc = acc + w * vis * (1 - np.clip(acc.max(-1, keepdims=True), 0, 1) * 0.6)
    a = np.clip(acc.max(-1, keepdims=True) * 1.1, 0, 0.92); img[:] = img * (1 - a * 0.75) + acc * (0.88 if tint == "hot" else 0.85); add_glow(img, acc, 60, 0.20 if tint == "hot" else 0.18)
def firehole(img, z, cam, t, hot):
    """the open fire door seen from the footplate: flames that lick upwards (hot), or the last red cracks breathing (dying)"""
    bx, _, fz, hw, hh = cam.pts["door"]; gw, gh = 440, 300; U, V_ = np.meshgrid(np.linspace(0, 1.47, gw), np.linspace(1, 0, gh)); cor = cam.eng([(bx, hw, fz + hh), (bx, -hw, fz + hh), (bx, -hw, fz - hh), (bx, hw, fz - hh)]); a, b, d = cam.px(cor); M = cv2.getPerspectiveTransform(np.float32([[0, 0], [gw, 0], [gw, gh], [0, gh]]), np.float32(np.stack([a, b], 1)))
    vis = cv2.GaussianBlur((z > d.min() - 0.10).astype(np.float32), (0, 0), 0.8)[..., None]
    if not hot: k = cv2.warpPerspective((0.30 + 1.5 * _fbm(U * 3.0 + 4, V_ * 3.0 + t * 0.35, 6, 3)).astype(np.float32), M, (W, H))[..., None]; m = (k > 0) * vis; img[:] = img * (1 - m) + img * k * m; add_glow(img, img * m, 40, 0.25); return
    wob = (_fbm(U * 2.6, V_ * 2.0 - t * 2.4, 5, 3) - 0.5) * 0.45; n = _fbm((U + wob) * 5.5, V_ * 2.0 - t * 3.4, 9, 4); bed = np.clip(1 - V_ / 0.22, 0, 1) * _fbm(U * 9, V_ * 9, 13, 3); e = np.clip(np.minimum(U, 1.47 - U) / 0.10, 0, 1) * np.clip(np.minimum(V_, 1 - V_) / 0.10, 0, 1)
    v = np.clip((0.62 - 0.40 * V_ + (n - 0.5) * 2.4 + 0.7 * bed) * (0.35 + 0.65 * e), 0.05, 1.05); c = np.stack([np.interp(v, FLK, [q[j] for q in FLC["hot"]]) for j in range(3)], -1).astype(np.float32); w = cv2.warpPerspective(c, M, (W, H)); m = cv2.warpPerspective(np.ones((gh, gw), np.float32), M, (W, H))[..., None] * vis; img[:] = img * (1 - m) + w * m; add_glow(img, w * m, 46, 0.30)
def water(img, z, cam, t, k):
    """the hose stream: a lazy rope that falls at once, or a hard thin jet that flies across the yard and breaks into drops"""
    o, dr = np.array(cam.pts["hose"]), np.array(cam.pts["hdir"]); v0 = 1.75 + 10.5 * k ** 1.2; side = np.cross(dr, [0, 0, 1.0]); up = np.cross(side, dr); g = np.array([0, 0, -9.81]); pos = lambda a, j=(0, 0), s=1.0: o + dr * v0 * s * a + side * j[0] * a + up * j[1] * a + g * a * a / 2
    Tmax = min(1.6, 0.10 + (v0 * dr[2] + math.sqrt((v0 * dr[2]) ** 2 + 2 * 9.81 * o[2])) / 9.81); bg = cv2.GaussianBlur(img, (0, 0), 9); core = np.zeros((H, W), np.float32); hi = np.zeros((H, W), np.float32); r0 = 0.0165 * (1 - 0.52 * k); brk = 0.26 + 0.12 * k
    A = np.linspace(0, min(Tmax, brk * 1.8), 70); q = pos(A[:, None]); x, y, d = cam.px(q); wob = 1 + 0.16 * np.sin(A * (60 + 90 * k) - t * 26) + 0.10 * np.sin(A * 143 - t * 41)
    for i in range(len(A) - 1): f = float(np.clip(1.25 - A[i] / (brk * 1.8), 0, 1)); w = max(1, int(round(2 * r0 * wob[i] * (1 + 0.6 * A[i]) / d[i] * cam.f))); p, s = (int(x[i] * 8), int(y[i] * 8)), (int(x[i + 1] * 8), int(y[i + 1] * 8)); cv2.line(core, p, s, 0.80 * f, w, cv2.LINE_AA, 3); cv2.line(hi, (p[0], p[1] - int(w * 1.9)), (s[0], s[1] - int(w * 1.9)), 0.9 * f, max(1, w // 5), cv2.LINE_AA, 3); cv2.line(hi, (p[0], p[1] + int(w * 2.4)), (s[0], s[1] + int(w * 2.4)), 0.35 * f, max(1, w // 7), cv2.LINE_AA, 3)
    drop = np.zeros((H, W), np.float32); rate = 1500 + 9500 * k; spread = 0.08 + 0.34 * k
    for i in range(int((t - Tmax - 0.5) * rate), int(t * rate)):
        a = t - i / rate; r = [rnd(i, j) for j in range(6)]
        if a < 0 or a < brk * (0.25 + 0.8 * r[4]): continue
        rr = math.sqrt(r[0]); th = r[1] * 6.283; j = (rr * math.cos(th) * spread, rr * math.sin(th) * spread * 0.8); s = 0.86 + 0.20 * r[2]; p = pos(a, j, s); q = pos(max(0, a - 0.009), j, s)
        if p[2] < 0.03:                                                    # it has landed: a tiny splash hops off the grass
            vz = dr[2] * v0 * s + side[2] * j[0] + up[2] * j[1]; al = (vz + math.sqrt(vz * vz + 2 * 9.81 * o[2])) / 9.81; b = a - al; hop = 0.7 + 1.5 * r[5]
            if b > 2 * hop / 9.81 or r[4] > 0.6: continue
            f = pos(al, j, s); h = lambda c: np.array([f[0] + (r[0] - 0.5) * 1.6 * c, f[1] + (r[1] - 0.5) * 1.6 * c, 0.03 + hop * c - 4.905 * c * c]); p, q = h(b), h(max(0, b - 0.009))
        (x0, y0, d0), (x1, y1, _) = cam.px(p), cam.px(q)
        if d0 > 0.2: cv2.line(drop, (int(x0 * 8), int(y0 * 8)), (int(x1 * 8), int(y1 * 8)), float(0.16 + 0.50 * r[3] ** 1.5), max(1, int(round((0.0009 + 0.0034 * r[5] ** 4) / d0 * cam.f))), cv2.LINE_AA, 3)
    core = cv2.GaussianBlur(core, (0, 0), 0.9)[..., None]; img[:] = img * (1 - core) + (np.minimum(bg * 1.15 + 0.10, 1.1)) * core; img[:] = img + cv2.GaussianBlur(hi, (0, 0), 0.8)[..., None] * np.array([0.95, 1.0, 1.05], np.float32) * 0.8; dd = np.clip(cv2.GaussianBlur(drop, (0, 0), 0.7) + 0.55 * cv2.GaussianBlur(drop, (0, 0), 7), 0, 1)[..., None]; img[:] = img * (1 - 0.72 * dd) + np.array([0.92, 0.97, 1.02], np.float32) * 0.72 * dd; add_glow(img, np.repeat(dd, 3, 2) * 0.8, 12, 0.30)
    return Tmax
# ---------------------------------------------------------------- what each shot gets
PL = PA = None
def shot_fx(name, img, z, cam, meta, t):
    look = meta["look"]; em = meta["emit"]; P = MISTS[look]; zref = cam.c[2] - 2.0
    if name in ("S1", "S3", "S5", "S9a", "S9b", "S12"): zref = cam.c[2] - 3.2
    if name == "S4": zref = cam.c[2] - 26; P = dict(P, low=1 / 210, base=1 / 1100)
    if name == "S14": zref = cam.c[2] - 14
    if name == "S10": P = dict(P, low=1 / 260)
    if P and name not in ("S2", "S11", "S7"): img = mist(img, cam.zl, cam, P, t, zref)
    if name == "S12": em = [e for e in em if e["name"] != "pass"] + [dict(e, dens=2.6, clear=1) for e in em if e["name"] == "pass"]
    if name in ("S9a", "S9b"): nozzle_jet(img, z, cam, em, t)
    if em and name not in ("S7", "S6b", "S13"): steam(img, z, cam, em, t, look, 1.0)
    if name == "S1": sparks(img, z, cam, em, t, 130, 0.9)
    if name == "S10": sparks(img, z, cam, em, t, 110, 1.0)
    if name == "S7": flames(img, z, cam, t, 0.05, "dull", 0.1); smoke_in_box(img, z, cam, t); air(img, cam, t, 3, 0.34, 0.60)
    if name in ("S9a", "S9b"): flames(img, z, cam, t, float(0.45 + 0.55 * sm((t - 34.6) / 0.5)), "hot", -0.55); air(img, cam, t, 8, 2.0, 1.0); gas(img, cam, t)
    if name in ("S6b", "S13") and "door" in cam.pts: firehole(img, z, cam, t, name == "S13")
    if name == "S11": water(img, z, cam, t, float(sm((t - 38.45) / 0.55)))
    return img if look != "sun" else (lambda q: np.where(q < 0.6, q, 0.6 + 0.4 * (1 - np.exp(-(q - 0.6) / 0.4))))(img * 1.2)      # full sun: a brighter picture, clouds and steam still drawn
def nozzle_jet(img, z, cam, em, t):
    """X-ray only: the used steam leaves the cylinder, shoots out of the narrow nozzle and up through the chimney"""
    e = em[0]; x, y, zn = cam.pts["nozzle"]; todo = []
    for i in range(int((t - 0.24) * 230), int(t * 230) + 1):
        a = t - i / 230
        if a < 0: continue
        h = a * 9.0; r = 0.045 + 0.075 * h; r = min(r, 0.15 if h > 0.75 else 0.2); q = cam.eng((x + (rnd(i, 1) - .5) * 0.10 * h, y - 0.02, zn + h))
        if h < 1.75: todo.append((q, r, 0.62))
    for q, r, al in todo[::-1]: stamp(img, z, cam, q, r, al, np.array([1, 1, 1.02]) * 0.98, 3, 0, 1.5, cam.E[:3, 2], 1.0, (0.35, 0.72), 0.5)
    for i in range(int((t - 0.5) * 46), int(t * 46) + 1):                       # on its way from the cylinder up into the blastpipe
        a = t - i / 46; u = a / 0.5
        if 0 < u < 1: stamp(img, z, cam, cam.eng((x + (rnd(i, 1) - .5) * 0.07, 0.95 * (1 - u) ** 2, 1.44 + (zn - 0.10 - 1.44) * u)), 0.060 - 0.012 * u, 0.55 * float(sm(u * 5) * sm((1 - u) * 6)), np.array([1, 1, 1.02]) * 0.95, i % 18, rnd(i, 2) * 360, 1.0, None, 1.0, (0.30, 0.72), 1.6)
def smoke_in_box(img, z, cam, t):
    x0, x1, z0, z1 = cam.pts["box"]; yb = cam.pts["ybk"][0]; L = 2.6
    for i in range(int((t - L) * 9), int(t * 9) + 1):
        a = t - i / 9
        if 0 < a < L: u = 0.12 + 0.76 * rnd(i, 1); q = cam.eng((x0 + (x1 - x0) * u + 0.10 * math.sin(a * 1.5 + i) + 0.10 * a, yb * (0.25 + 0.5 * rnd(i, 2)), z0 + 0.10 + 0.30 * a)); stamp(img, z, cam, q, 0.13 + 0.10 * a, 0.42 * float(sm(a / 0.4) * sm((L - a) / 1.0)), np.array([0.21, 0.17, 0.15]), i % 14, rnd(i, 3) * 360, soft=0.6)
def air(img, cam, t, n, speed, strength):
    """blue arrows: fresh air comes in under the grate and is drawn up through the fire"""
    x0, x1, zg = cam.pts["grate"]; zb = cam.pts["ash"][2]; lay = np.zeros_like(img); msk = np.zeros((H, W), np.float32)
    for j in range(n):
        u = (j + 0.5) / n; xg = x0 + 0.18 + (x1 - x0 - 0.36) * u; rise = 0.34 if strength < 0.9 else 0.62; p0 = (xg + 0.55 * (1.0 if strength > 0.9 else 0.35), 0.06, zb + 0.10 - 0.42); path = [p0, (xg + 0.22 * strength, 0.06, zb + 0.02), (xg, 0.06, zg - 0.10), (xg - 0.02, 0.06, zg + 0.10), (xg - 0.05, 0.06, zg + rise)]; ln = 0.40 + 0.35 * strength; tot = 1.0 + rise + 0.45; q = ((t * speed / tot + (j * 0.382) % 1.0) % 1.0) * tot; arrow(lay, msk, cam, path, q, ln, 0.075 if strength < 0.9 else 0.105, (0.05, 0.42, 1.0), alpha=float(np.clip(min((q - 0.42) * 4, (tot - q) * 4), 0, 1)) * (0.80 if strength < 0.9 else 1.0))
    lay_arrows(img, lay, msk, 0.45)
def gas(img, cam, t):
    """hot gas racing forward through the split tubes to the smokebox"""
    x0, x1, _ = cam.pts["rows"]; lay = np.zeros_like(img)
    for j, zz in enumerate(cam.pts["rowz"]):
        for i in range(9):
            q = ((t * 5.5 + rnd(j * 17 + i, 2) * 7) % 5.6) / 5.6; xa = x0 + (x1 - x0) * q; a, b, d = cam.px(cam.eng((xa, 0.03, zz))); c, e, _ = cam.px(cam.eng((max(x0, xa - 0.45), 0.03, zz))); k = 1 - 0.65 * q; cv2.line(lay, (int(a * 8), int(b * 8)), (int(c * 8), int(e * 8)), (1.0 * k, 0.52 * k, 0.14 * k), max(1, int(0.026 / d * cam.f)), cv2.LINE_AA, 3)
    lay = cv2.GaussianBlur(lay, (0, 0), 2.0); img += lay * 0.55; add_glow(img, lay, 16, 0.25)
FILM = {"rain": ("gale", 0.35, 0.0045, 0.87), "dry": ("day", 0.25, 0.004, 0.90), "sun": ("dawn", 0.45, 0.005, 0.92), "yard": ("day", 0.35, 0.004, 1.0), "stage": ("day", 0.2, 0.0, 1.0)}          # grade, bloom, corner blur, lift of the middle tones
def film(a, look, r=None):
    mood, k, rad, gm = FILM[look]; a = np.clip(a, 0, 1) ** gm; a = still_fx.radial(a, rad) if rad else a; hi = a * np.clip((a @ still_fx.LUM - .80) / .20, 0, 1)[..., None]; bl = lambda q: cv2.resize(cv2.GaussianBlur(cv2.resize(hi, (W // 4, H // 4), interpolation=cv2.INTER_AREA), (0, 0), q / 4), (W, H), interpolation=cv2.INTER_LINEAR); a = 1 - (1 - a) * (1 - np.clip((bl(10) * .14 + bl(36) * .10 + bl(100) * .08) * k, 0, 1)); a = 1 - (1 - a) * (1 - bl(22) * np.array([.20, .06, .02], np.float32) * k); return still_fx.grade(a, mood)
# ---------------------------------------------------------------- the pictures between two rendered ones
def carry(z, a, b):
    """where every point of picture a (distance z, camera/trains a) lies in the camera of moment b: hills and track stand still, whatever is inside a train's outline has moved along the line with it"""
    import blsworld as BW
    ca, cb = Cam(a), Cam(b); X = ca.c + ca.ray(1) * np.minimum(z, 2400.0)[..., None]; near = z < 420
    if a.get("trains"):
        BW.SIDING = (770.0, 62.0, 4.7) if any(q["siding"] for q in a["trains"]) else None; p = X[near]; s, d = BW.sd(p[:, 0], p[:, 1]); h = p[:, 2] - BW.at(s)[2]
        def pos(s_, o): x, y, zt, hd, _ = BW.at(s_); return np.stack([x - o * np.sin(hd), y + o * np.cos(hd), zt], 1)
        for u, v in zip(a["trains"], b["trains"]):                                  # its rails too: they look the same all along, but the shine and shadow on them ride with the train. Camera riding along (ride): the ground below is only streaks, so its shadows stay with the train as well
            of = BW.off_siding if u["siding"] else BW.off_main(u["d"]); e = np.abs(d - of(s)); go = v["s"] - u["s"]; ride = abs(go) > 0.05 and abs(np.linalg.norm(cb.c - ca.c) - abs(go)) < 0.2 * abs(go); m = ((e < 1.95) & ((h > 0.02) | (np.abs(e - 0.755) < 0.085) & (h > -0.16)) & (s < u["s"] + 0.6) | ride & (e < 2.7) & (h > -0.7) & (s < u["s"] + 4.0)) & (h < 4.9) & (s > u["s"] - u["length"]); s0 = s[m]; s1 = s0 + v["s"] - u["s"]; r = d[m] - of(s0); p[m] += pos(s1, of(s1) + r) - pos(s0, of(s0) + r)
        X[near] = p
    x, y, dd = cb.px(X); return x.astype(np.float32), y.astype(np.float32), np.where(dd > 0.05, np.linalg.norm(X - cb.c, axis=-1), np.inf).astype(np.float32)
def splat(im, z, fa, fm):
    """picture a seen from the moment fm: every point is thrown to its new place, near things over far ones; returns picture, distance, and where nothing landed"""
    # edges travel with the thing in front; the distance handed on stays the true one, or haze and steam leave a rim round everything
    z0 = z; z = cv2.erode(z, np.ones((7, 7), np.uint8)); x, y, d = carry(z, fa, fm); o = np.argsort(-d, axis=None, kind="stable"); o = o[np.isfinite(d.ravel()[o])]; xf, yf = x.ravel()[o], y.ravel()[o]; x0, y0 = np.floor(xf - 0.5).astype(np.int64), np.floor(yf - 0.5).astype(np.int64)
    ok = (x0 >= -1) & (x0 < W) & (y0 >= -1) & (y0 < H); o, x0, y0 = o[ok], x0[ok], y0[ok]
    best = np.full((H + 2) * (W + 2), -1, np.int64); dist = np.full((H + 2) * (W + 2), np.inf, np.float32); dr = d.ravel()
    for k in range(4):
        q = (y0 + 1 + k // 2) * (W + 2) + x0 + 1 + k % 2; t = np.full((H + 2) * (W + 2), -1, np.int64); t[q] = o; dk = np.where(t >= 0, dr[np.maximum(t, 0)], np.inf); w = dk < dist; best = np.where(w, t, best); dist = np.where(w, dk, dist)
    best = best.reshape(H + 2, W + 2)[1:-1, 1:-1]; hole = best < 0; b = np.maximum(best, 0); gy, gx = np.mgrid[0:H, 0:W].astype(np.float32); sx = (b % W) + gx + 0.5 - x.ravel()[b]; sy = (b // W) + gy + 0.5 - y.ravel()[b]
    return cv2.remap(im, sx.astype(np.float32), sy.astype(np.float32), cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE), np.where(hole, 2500.0, dr[b]).astype(np.float32), hole, np.where(hole | (z0.ravel()[b] > 2350), 2500.0, z0.ravel()[b] * dr[b] / np.maximum(z.ravel()[b], 0.01)).astype(np.float32)
def tween(A, B, fa, fb, fm, u):
    """picture at the moment fm between A and B (u = 0..1): both are carried there along their true motion and mixed; where they disagree the nearer thing wins, where one saw nothing the other fills in"""
    (ia, da, ha, ta), (ib, db, hb, tb) = splat(*A, fa, fm), splat(*B, fb, fm); r = np.log(da / db); wa = np.where(np.abs(r) < 0.06, 1 - u, (r < 0).astype(np.float32)); wa = np.where(ha, 0.0, np.where(hb, 1.0, wa)).astype(np.float32); w = cv2.GaussianBlur(wa, (0, 0), 0.7); w = np.where(ha, 0.0, np.where(hb, 1.0, w))[..., None]; im = ia * w + ib * (1 - w); z = np.where(w[..., 0] > 0.5, ta, tb); no = (ha & hb).astype(np.uint8)
    if no.any():                                                           # a spot neither picture saw (ground sliding past under a train): colour from the edge inward, distance of the farthest neighbour
        im = cv2.inpaint((np.clip(im, 0, 1) * 255).astype(np.uint8), no, 3, cv2.INPAINT_TELEA).astype(np.float32) / 255 * no[..., None] + im * (1 - no[..., None]); z = np.where(no, 0, z).astype(np.float32)
        for _ in range(200):
            if (z > 0).all(): break
            z = np.where(z > 0, z, cv2.dilate(z, np.ones((3, 3), np.uint8)))
    return im, z
def load(base):
    im = cv2.imread(base + ".png", cv2.IMREAD_UNCHANGED); im = im[..., :3][..., ::-1].astype(np.float32) / (65535 if im.dtype == np.uint16 else 255); z = np.nan_to_num(np.load(base + ".npz")["z"].astype(np.float32), posinf=2500.0)
    if im.shape[0] != H: im = np.clip(cv2.resize(im, (W, H), interpolation=cv2.INTER_CUBIC), 0, 1); z = cv2.resize(z, (W, H), interpolation=cv2.INTER_LINEAR)
    return im, z
def finish(name, t, meta, im, z): cam = Cam(meta["frames"][f"{t:07.3f}"]); cam.zl = layers(z); return film(np.clip(shot_fx(name, np.clip(im, 0, 1) ** GAM, z, cam, meta, t), 0, None) ** (1 / GAM), meta["look"])
def seq(raw, out, name, part=0, parts=1):
    """all frames of a shot at 30 a second -> <out>/<shot>/fNNNN.jpg"""
    meta = json.load(open(f"{raw}/{name}.json")); t0, t1 = meta["t0"], meta["t1"]; have = sorted(float(re.findall(r"_(\d+\.\d+)\.npz", f)[0]) for f in glob.glob(f"{raw}/{name}_*.npz")); os.makedirs(f"{out}/{name}", exist_ok=True); n = int(round((t1 - t0) * 30)) + 2; mem = {}
    def get(t): mem.update({t: load(f"{raw}/{name}_{t:07.3f}")} if t not in mem else {}); [mem.pop(k) for k in list(mem) if k < t - 0.2]; return mem[t]
    for j in range(part * n // parts, (part + 1) * n // parts):
        f = f"{out}/{name}/f{j:04d}.jpg"
        if os.path.exists(f): continue
        t = round(t0 + j / 30, 3)
        if f"{t:07.3f}" not in meta["frames"]: continue          # past the end of the shot
        i = max(0, int(np.searchsorted(have, t + 0.002)) - 1); a = have[i]; b = have[min(i + 1, len(have) - 1)]
        if abs(a - t) < 0.004 or a == b or meta["mode"] != "full": im, z = get(a)
        else: fr = meta["frames"]; im, z = tween(get(a), get(b), fr[f"{a:07.3f}"], fr[f"{b:07.3f}"], fr[f"{t:07.3f}"], (t - a) / (b - a))
        cv2.imwrite(f, (finish(name, t, meta, im, z)[..., ::-1] * 255 + 0.5).astype(np.uint8), [cv2.IMWRITE_JPEG_QUALITY, 95])
    print("SEQ", name, part, flush=True)
def main():
    global PL, PA
    if sys.argv[1] == "--seq": PL, PA = (q.astype(np.float32) for q in puffs()); seq(*sys.argv[2:5], *(int(v) for v in sys.argv[5:7])); return
    raw, out, name = sys.argv[1:4]; os.makedirs(out, exist_ok=True); PL, PA = (q.astype(np.float32) for q in puffs()); meta = json.load(open(f"{raw}/{name}.json")); ts = [float(v) for v in sys.argv[4:]] or sorted(float(re.findall(r"_(\d+\.\d+)\.png", f)[0]) for f in glob.glob(f"{raw}/{name}_*.png"))
    for t in ts: a = finish(name, t, meta, *load(f"{raw}/{name}_{t:07.3f}")); cv2.imwrite(f"{out}/{name}_{t:07.3f}.jpg", (a[..., ::-1] * 255 + 0.5).astype(np.uint8), [cv2.IMWRITE_JPEG_QUALITY, 95]); print("POST", name, t, flush=True)
if __name__ == "__main__": main()
