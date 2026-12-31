#!/usr/bin/env python3
"""usage: <python with numpy, scipy, opencv> bls_post.py <raw dir> <out dir> <shot> [t ...]
Everything soft in the blastpipe Short is laid over the Blender pictures here, from their distance picture and camera (blsshots.py): valley mist, chimney steam, flames, air arrows, sparks,
hose water, then the film look (tools/still_fx.py: bloom, halation, corner blur, grade). A pure function of time, so steam and mist can be retuned without rendering again."""
import sys, os, json, math, glob, re
import numpy as np, cv2
here = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, here); import still_fx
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
def puffs(n=14, N=88):
    f = f"{GEN}/puffs_v2.npz"
    if os.path.exists(f): d = np.load(f); return d["L"], d["A"]
    os.makedirs(GEN, exist_ok=True); g = np.linspace(-1, 1, N); X, Y, Z = np.meshgrid(g, g, g, indexing="ij"); R = np.sqrt(X * X + Y * Y + Z * Z); Ls, As = [], []
    for i in range(n):
        rg = np.random.default_rng(100 + i); n3 = 0
        for o, (c, w) in enumerate(((3, 1.0), (6, 0.62), (12, 0.36), (24, 0.2))): q = zoom(rg.random((c + 2,) * 3), N / (c + 1), order=1)[:N, :N, :N]; n3 = n3 + w * (1 - np.abs(2 * q - 1))                     # billows
        n3 = (n3 - n3.min()) / (n3.max() - n3.min()); rho = np.clip((1.0 - R * 1.22 + (n3 - 0.55) * 1.15) * 3.2, 0, 1) * np.clip((1 - R) * 6, 0, 1); T = np.exp(-np.cumsum(rho[:, :, ::-1], 2)[:, :, ::-1] * 0.085); tr = np.ones((N, N)); L = np.zeros((N, N))
        for y in range(N): a = 1 - np.exp(-rho[:, y] * 0.20); L += tr * a * (0.44 + 0.56 * T[:, y]); tr *= 1 - a
        A = 1 - tr; Ls.append(cv2.resize((L / np.maximum(A, 1e-3)).T[::-1].astype(np.float32), (256, 256), interpolation=cv2.INTER_CUBIC)); As.append(np.clip(cv2.resize(A.T[::-1].astype(np.float32), (256, 256), interpolation=cv2.INTER_CUBIC), 0, 1))
    np.savez_compressed(f, L=np.array(Ls, np.float16), A=np.array(As, np.float16)); return np.array(Ls), np.array(As)
class Cam:
    def __init__(s, f):
        s.M = np.array(f["M"]); s.R = s.M[:3, :3]; s.c = s.M[:3, 3]; s.f = f["lens"] / 36.0 * W; s.pts = f.get("pts", {}); s.E = np.array(f["eng"]) if f.get("eng") else None
    def px(s, p): q = (np.asarray(p, float) - s.c) @ s.R; z = -q[..., 2]; zz = np.maximum(z, 1e-3); return W / 2 + q[..., 0] / zz * s.f, H / 2 - q[..., 1] / zz * s.f, z
    def ray(s, sc=1): x, y = np.meshgrid((np.arange(W // sc) + 0.5) * sc, (np.arange(H // sc) + 0.5) * sc); d = np.stack([(x - W / 2) / s.f, -(y - H / 2) / s.f, -np.ones_like(x)], -1); d /= np.linalg.norm(d, axis=-1, keepdims=True); return d @ s.R.T
    def eng(s, p): p = np.asarray(p, float); return p @ s.E[:3, :3].T + s.E[:3, 3]
# ---------------------------------------------------------------- mist lying in the valley + distance haze
MISTS = {"rain": dict(base=1 / 1500, low=1 / 420, top=26, col=None), "dry": dict(base=1 / 2600, low=1 / 1700, top=30, col=None), "sun": dict(base=1 / 3600, low=1 / 1100, top=22, col=(0.80, 0.80, 0.78)), "yard": None, "stage": None}
def mist(img, z, cam, P, t, zref):
    """P = dict(base, low = density in the mist layer, top = layer height above zref)"""
    sc = 4; d = cam.ray(sc); zz = cv2.resize(z, (W // sc, H // sc), interpolation=cv2.INTER_AREA).astype(np.float32); L = np.minimum(zz, 1700.0); tau = np.zeros_like(L); n = 9; pw = 1.7
    for i in range(n):
        a, b = (i / n) ** pw, ((i + 1) / n) ** pw; m = L * (a + b) / 2; p = cam.c + d * m[..., None]; h = p[..., 2] - zref; lay = np.exp(-np.maximum(h, 0) / P["top"]) * sm((h + 60) / 40.0); q = _fbm(p[..., 0] / 95 + t * 0.012, p[..., 1] / 95 + h / 45, 3, 4); tau += (P["base"] + P["low"] * lay * np.clip((q - 0.36) * 4.2, 0, 2.2)) * L * (b - a)
    T = np.exp(-tau); sky = zz > 2300; colr = np.array(P["col"]) if P["col"] else None
    if colr is None: g = cv2.resize(img, (W // sc, H // sc), interpolation=cv2.INTER_AREA); colr = (np.median(g[sky], 0) * 0.94 + 0.02) if sky.sum() > 400 else np.array([0.46, 0.49, 0.53])
    T = cv2.resize(T.astype(np.float32), (W, H), interpolation=cv2.INTER_LINEAR)[..., None]; cam.fog = (P["base"] + 0.35 * P["low"], colr); return img * T + colr.astype(np.float32) * (1 - T)
# ---------------------------------------------------------------- sprites
def stamp(img, z, cam, P, r, alpha, col, var, rot, stretch=1.0, vdir=None, soft=1.0, lum=(0.0, 1.0)):
    """one puff: centre P (world), radius r (m)"""
    u, v, d = cam.px(P)
    if d < 0.4: return
    R = r / d * cam.f
    if R < 0.8 or u < -R * 1.5 or u > W + R * 1.5 or v < -R * 1.5 or v > H + R * 1.5: return
    if d < 6 * r: alpha *= float(sm((d - 0.8 * r) / (2.5 * r)))                                      # thins out when the camera flies into it
    if alpha < 0.004: return
    ang = rot; sx = sy = R / 128.0
    if stretch > 1.02 and vdir is not None: a, b, _ = cam.px(P + vdir * r); ang = math.degrees(math.atan2(v - b, a - u)); sx *= stretch; sy /= math.sqrt(stretch)
    M = cv2.getRotationMatrix2D((128, 128), ang, 1.0); c, s = math.cos(math.radians(ang)), math.sin(math.radians(ang)); M = np.array([[c * sx, s * sy, 0], [-s * sx, c * sy, 0]], np.float64); q = M[:, :2] @ np.array([128, 128]); hw, hh = abs(M[0, 0]) * 128 + abs(M[0, 1]) * 128, abs(M[1, 0]) * 128 + abs(M[1, 1]) * 128
    x0, x1, y0, y1 = max(0, int(u - hw) - 1), min(W, int(u + hw) + 2), max(0, int(v - hh) - 1), min(H, int(v + hh) + 2)
    if x1 <= x0 or y1 <= y0: return
    M[:, 2] = np.array([u - x0, v - y0]) - q; sz = (x1 - x0, y1 - y0); A = cv2.warpAffine(PA[var], M, sz, flags=cv2.INTER_LINEAR) * alpha; L = cv2.warpAffine(PL[var], M, sz, flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE); zz = z[y0:y1, x0:x1]; A = A * np.clip((zz - d + 0.6 * r * soft) / (1.2 * r * soft + 1e-3), 0, 1); A = A[..., None]
    c = np.asarray(col, np.float32) * (lum[0] + lum[1] * L[..., None])
    if getattr(cam, "fog", None): k = math.exp(-cam.fog[0] * d * 0.8); c = c * k + cam.fog[1] * (1 - k)
    img[y0:y1, x0:x1] = img[y0:y1, x0:x1] * (1 - A) + c * A
LIGHT = {"rain": 0.80, "dry": 0.86, "sun": 1.0, "yard": 1.0, "stage": 0.8}; WIND = np.array([-1.2, 1.9, 0.0])
def steam(img, z, cam, em, t, look, boost=1.0):
    """steam from every chimney: sharp white chuffs that shoot up (jet) or a slow grey drift that lies back over the train (lazy)"""
    todo = []
    for e in em:
        p = np.array(e["p"]); t0, dt = e["t0"], e["dt"]; at = lambda q: p[min(len(p) - 1, max(0, int(round((q - t0) / dt))))]; val = lambda k, q: (e[k][min(len(e[k]) - 1, max(0, int(round((q - t0) / dt))))] if isinstance(e.get(k), list) else e.get(k, 0)); jet = e["kind"] == "jet"; far = np.linalg.norm(at(t) - cam.c); rate = (70 if jet else 34) * (1.0 if far < 90 else 0.62); life = (4.6 if jet else 6.0); i1 = int(t * rate); i0 = int((t - life) * rate) + 1; pw = val("power", t); lit = LIGHT[look]; seed = sum(map(ord, e["name"])) % 97
        for i in range(i0, i1 + 1):
            tb = i / rate + 0.6 / rate * rnd(i, seed); a = t - tb
            if a < 0 or a > life: continue
            p0 = at(tb); vt = (at(tb + 0.05) - at(tb - 0.05)) / 0.1; ph = (val("dist", tb) / (2 * math.pi * e.get("dr", 1.0)) * 4) % 1.0; beat = max(0.0, math.sin(math.pi * min(1.0, ph / 0.62))) ** 1.3; r4 = [rnd(i, seed + k) for k in range(1, 9)]; m = e.get("r", 0.2)
            if jet: v0 = (10.5 + 11.0 * beat) * (0.85 + 0.3 * pw ** 0.5) * (0.85 + 0.3 * r4[0]); k = 1.45; cone = 0.055; r = (m * 0.95 + 0.95 * a ** 0.85 * (0.75 + 0.5 * r4[1])) * (0.8 + 0.35 * pw); al = (0.35 + 0.65 * beat) * (0.96 * math.exp(-a / 1.25)) * float(sm((life - a) / 1.2)); col = np.array(e["col"]) * lit
            else: v0 = 2.6 + 1.3 * r4[0]; k = 0.75; cone = 0.22; r = m * 0.75 + 0.85 * a ** 0.8 * (0.75 + 0.5 * r4[1]); al = 0.62 * math.exp(-a / 2.1) * float(sm((life - a) / 1.5)) * (0.55 + 0.45 * pw); col = np.array(e["col"]) * lit * 0.86
            dirv = np.array([(r4[2] - 0.5) * 2 * cone, (r4[3] - 0.5) * 2 * cone, 1.0]); D = (1 - math.exp(-k * a)) / k; kt = 0.9; Dt = (1 - math.exp(-kt * a)) / kt; tw = 0.55 * a ** 1.25; off = np.array([math.sin(i * 1.7 + a * 1.3), math.cos(i * 2.3 + a * 1.1), 0.6 * math.sin(i * 0.9 + a)]) * tw * (0.7 if jet else 0.55); q = p0 + dirv * v0 * D + vt * Dt + WIND * (0.6 if look != "sun" else 0.4) * (a - Dt) + off + np.array([0, 0, (0.55 if jet else 0.28) * a * a / (1 + 0.5 * a)])
            vel = dirv * v0 * math.exp(-k * a) + vt * math.exp(-kt * a); sp = np.linalg.norm(vel); st = 1 + min(1.3, sp * 0.030 / max(r, 0.12)) if a < 0.5 else 1.0; todo.append((np.linalg.norm(q - cam.c), q, r, min(0.97, al * boost * e.get("dens", 1.0)), col, i % len(PA), (r4[5] * 360 + (r4[6] - 0.5) * 60 * a), st, vel / max(sp, 1e-3)))
    for _, q, r, al, col, v, rot, st, vd in sorted(todo, key=lambda x: -x[0]): stamp(img, z, cam, q, r, al, col, v, rot, st, vd)
# ---------------------------------------------------------------- light things: sparks, arrows, flames, water
def add_glow(img, lay, r, k): h = cv2.resize(lay, (W // 4, H // 4), interpolation=cv2.INTER_AREA); h = cv2.GaussianBlur(h, (0, 0), r / 4); img += cv2.resize(h, (W, H), interpolation=cv2.INTER_LINEAR) * k
def sparks(img, z, cam, em, t, n=60, k=1.0):
    e = [e for e in em if e["kind"] == "jet"][0]; p = np.array(e["p"]); at = lambda q: p[min(len(p) - 1, max(0, int(round((q - e["t0"]) / e["dt"]))))]; lay = np.zeros_like(img); rate = n / 1.1
    for i in range(int((t - 1.1) * rate), int(t * rate) + 1):
        a = t - i / rate
        if a < 0 or rnd(i, 9) < 0.25: continue
        q = lambda b: at(i / rate) + np.array([(rnd(i, 1) - .5) * 2.2, (rnd(i, 2) - .5) * 2.2, 9 + 8 * rnd(i, 3)]) * (1 - math.exp(-1.6 * b)) / 1.6 + np.array([math.sin(9 * b + i), math.cos(8 * b + i), 0]) * 0.10 * b + (at(i / rate + .05) - at(i / rate - .05)) / .1 * (1 - math.exp(-1.1 * b)) / 1.1; x0, y0, d0 = cam.px(q(a)); x1, y1, _ = cam.px(q(max(0, a - 0.022)))
        if d0 > 0.3: cv2.line(lay, (int(x0 * 8), int(y0 * 8)), (int(x1 * 8), int(y1 * 8)), tuple(np.array([1.0, 0.50, 0.12]) * 2.0 * math.exp(-a * 1.6) * (0.5 + rnd(i, 5))), max(1, int(0.020 / d0 * cam.f)), cv2.LINE_AA, 3)
    img += lay * k; add_glow(img, lay, 14, 1.6 * k)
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
        y = yb * f; hh = V_ * (z1 - z0); uu = U * sx - lean * hh * (0.4 + 0.6 * V_); wob = (_fbm(uu * 2.3 + 11 * k, hh * 1.6 - t * (2.1 + 2.2 * fire), 5 + k, 3) - 0.5) * 0.35; n = _fbm((uu + wob) * 5.2 + 17 * k, hh * 1.9 - t * (3.0 + 4.0 * fire), 9 + k, 4); top = (0.16 + 0.98 * fire) * (0.55 + 0.9 * _fbm(uu * 2.6 + t * 0.7 + 5 * k, 0 * uu + t * 1.1, 21 + k, 3)); v = np.clip(1.10 - hh / np.maximum(top, 0.03) + (n - 0.5) * 2.1, 0, 1.4) * np.clip(np.minimum(U, 1 - U) * 14, 0, 1) * np.clip((1 - V_) * 8, 0, 1)
        c = np.stack([np.interp(v, FLK, [q[j] for q in FLC[tint]]) for j in range(3)], -1).astype(np.float32); cor = cam.eng([(x0, y, z1), (x1, y, z1), (x1, y, z0), (x0, y, z0)]); a, b, d = cam.px(cor); M = cv2.getPerspectiveTransform(np.float32([[0, 0], [gw, 0], [gw, gh], [0, gh]]), np.float32(np.stack([a, b], 1))); w = cv2.warpPerspective(c, M, (W, H), flags=cv2.INTER_LINEAR); vis = np.clip((z - d.mean() + 0.10) / 0.12, 0, 1)[..., None]; acc = acc + w * vis * (1 - np.clip(acc.max(-1, keepdims=True), 0, 1) * 0.6)
    a = np.clip(acc.max(-1, keepdims=True) * 1.1, 0, 0.92); img[:] = img * (1 - a * 0.75) + acc * (0.95 if tint == "hot" else 0.85); add_glow(img, acc, 60, 0.30 if tint == "hot" else 0.18)
def water(img, z, cam, t, k):
    """the hose stream: a lazy rope that falls at once, or a hard thin jet that flies across the yard and breaks into drops"""
    o, dr = np.array(cam.pts["hose"]), np.array(cam.pts["hdir"]); v0 = 1.75 + 10.5 * k ** 1.2; side = np.cross(dr, [0, 0, 1.0]); up = np.cross(side, dr); g = np.array([0, 0, -9.81]); pos = lambda a, j=(0, 0), s=1.0: o + dr * v0 * s * a + side * j[0] * a + up * j[1] * a + g * a * a / 2
    Tmax = min(1.6, 0.10 + (v0 * dr[2] + math.sqrt((v0 * dr[2]) ** 2 + 2 * 9.81 * o[2])) / 9.81); bg = cv2.GaussianBlur(img, (0, 0), 9); core = np.zeros((H, W), np.float32); hi = np.zeros((H, W), np.float32); r0 = 0.0165 * (1 - 0.52 * k); brk = 0.26 if k < 0.5 else 0.22
    A = np.linspace(0, min(Tmax, brk * 1.8), 70); q = pos(A[:, None]); x, y, d = cam.px(q); wob = 1 + 0.16 * np.sin(A * (60 + 90 * k) - t * 26) + 0.10 * np.sin(A * 143 - t * 41)
    for i in range(len(A) - 1): f = float(np.clip(1.25 - A[i] / (brk * 1.8), 0, 1)); w = max(1, int(round(2 * r0 * wob[i] * (1 + 0.6 * A[i]) / d[i] * cam.f))); p, s = (int(x[i] * 8), int(y[i] * 8)), (int(x[i + 1] * 8), int(y[i + 1] * 8)); cv2.line(core, p, s, 0.80 * f, w, cv2.LINE_AA, 3); cv2.line(hi, (p[0], p[1] - int(w * 1.9)), (s[0], s[1] - int(w * 1.9)), 0.9 * f, max(1, w // 5), cv2.LINE_AA, 3); cv2.line(hi, (p[0], p[1] + int(w * 2.4)), (s[0], s[1] + int(w * 2.4)), 0.35 * f, max(1, w // 7), cv2.LINE_AA, 3)
    drop = np.zeros((H, W), np.float32); rate = 900 + 2600 * k; spread = 0.10 + 0.50 * k
    for i in range(int((t - Tmax) * rate), int(t * rate)):
        a = t - i / rate; r = [rnd(i, j) for j in range(6)]
        if a < 0 or a < brk * (0.25 + 0.8 * r[4]): continue
        rr = math.sqrt(r[0]); th = r[1] * 6.283; j = (rr * math.cos(th) * spread, rr * math.sin(th) * spread * 0.8); s = 0.90 + 0.16 * r[2]; p = pos(a, j, s); q = pos(max(0, a - 0.013), j, s)
        if p[2] < 0.03: continue
        (x0, y0, d0), (x1, y1, _) = cam.px(p), cam.px(q)
        if d0 > 0.2: cv2.line(drop, (int(x0 * 8), int(y0 * 8)), (int(x1 * 8), int(y1 * 8)), float(0.30 + 0.60 * r[3]), max(1, int(round((0.0022 + 0.0042 * r[5] ** 2) / d0 * cam.f))), cv2.LINE_AA, 3)
    core = cv2.GaussianBlur(core, (0, 0), 0.9)[..., None]; img[:] = img * (1 - core) + (np.minimum(bg * 1.15 + 0.10, 1.1)) * core; img[:] = img + cv2.GaussianBlur(hi, (0, 0), 0.8)[..., None] * np.array([0.95, 1.0, 1.05], np.float32) * 0.8; dd = np.clip(cv2.GaussianBlur(drop, (0, 0), 0.6), 0, 1)[..., None]; img[:] = img * (1 - 0.72 * dd) + np.array([0.92, 0.97, 1.02], np.float32) * 0.72 * dd; add_glow(img, np.repeat(dd, 3, 2) * 0.8, 12, 0.30)
    return Tmax
# ---------------------------------------------------------------- what each shot gets
PL = PA = None
def shot_fx(name, img, z, cam, meta, t):
    look = meta["look"]; em = meta["emit"]; P = MISTS[look]; zref = cam.c[2] - 2.0
    if name in ("S1", "S3", "S5", "S9a", "S9b", "S12"): zref = cam.c[2] - 3.2
    if name == "S4": zref = cam.c[2] - 26; P = dict(P, low=1 / 210, base=1 / 1100)
    if name == "S14": zref = cam.c[2] - 14
    if name == "S10": P = dict(P, low=1 / 260)
    if P and name not in ("S2", "S11", "S7"): img = mist(img, z, cam, P, t, zref)
    if name == "S12": em = [e for e in em if e["name"] != "pass"] + [dict(e, dens=1.6) for e in em if e["name"] == "pass"]
    if name in ("S9a", "S9b"): nozzle_jet(img, z, cam, em, t)
    if em and name not in ("S7", "S6b", "S13"): steam(img, z, cam, em, t, look, 1.0)
    if name == "S1": sparks(img, z, cam, em, t, 70, 0.9)
    if name == "S10": sparks(img, z, cam, em, t, 40, 0.6)
    if name == "S7": flames(img, z, cam, t, 0.05, "dull", 0.1); smoke_in_box(img, z, cam, t); air(img, cam, t, 3, 0.34, 0.60)
    if name in ("S9a", "S9b"): flames(img, z, cam, t, float(0.45 + 0.55 * sm((t - 34.6) / 0.5)), "hot", -0.55); air(img, cam, t, 8, 2.0, 1.0); gas(img, cam, t)
    if name == "S11": water(img, z, cam, t, float(sm((t - 38.45) / 0.55)))
    return img
def nozzle_jet(img, z, cam, em, t):
    """X-ray only: the used steam leaves the cylinder, shoots out of the narrow nozzle and up through the chimney"""
    e = em[0]; x, y, zn = cam.pts["nozzle"]; todo = []
    for i in range(int((t - 0.24) * 230), int(t * 230) + 1):
        a = t - i / 230
        if a < 0: continue
        h = a * 9.0; r = 0.045 + 0.075 * h; r = min(r, 0.15 if h > 0.75 else 0.2); q = cam.eng((x + (rnd(i, 1) - .5) * 0.10 * h, y - 0.02, zn + h))
        if h < 1.75: todo.append((q, r, 0.62))
    for q, r, al in todo[::-1]: stamp(img, z + 0.5, cam, q, r, al, np.array([1, 1, 1.02]) * 0.98, 3, 0, 1.5, cam.E[:3, 2], 1.0, (0.35, 0.72))
    lay = np.zeros_like(img); msk = np.zeros((H, W), np.float32); path = [(x + 0.02, 1.05, 1.36), (x + 0.02, 0.92, 1.60), (x + 0.0, 0.62, 1.70), (x, 0.30, 1.78), (x, 0.06, 1.95), (x, 0.05, zn - 0.02)]
    for j in range(3): u = ((t * 1.5 + j / 3) % 1.0) * 1.35 + 0.1; arrow(lay, msk, cam, path, u, 0.42, 0.085, (0.95, 0.97, 1.0), alpha=float(np.clip(min(u, 1.55 - u) * 5, 0, 1)))
    lay_arrows(img, lay, msk, 0.35)
def smoke_in_box(img, z, cam, t):
    x0, x1, z0, z1 = cam.pts["box"]; yb = cam.pts["ybk"][0]; L = 2.6
    for i in range(int((t - L) * 9), int(t * 9) + 1):
        a = t - i / 9
        if 0 < a < L: u = 0.12 + 0.76 * rnd(i, 1); q = cam.eng((x0 + (x1 - x0) * u + 0.10 * math.sin(a * 1.5 + i) + 0.10 * a, yb * (0.25 + 0.5 * rnd(i, 2)), z0 + 0.10 + 0.30 * a)); stamp(img, z, cam, q, 0.13 + 0.10 * a, 0.42 * float(sm(a / 0.4) * sm((L - a) / 1.0)), np.array([0.21, 0.17, 0.15]), i % 14, rnd(i, 3) * 360, soft=0.6)
def air(img, cam, t, n, speed, strength):
    """blue arrows: fresh air comes in under the grate and is drawn up through the fire"""
    x0, x1, zg = cam.pts["grate"]; zb = cam.pts["ash"][2]; lay = np.zeros_like(img); msk = np.zeros((H, W), np.float32)
    for j in range(n):
        u = (j + 0.5) / n; xg = x0 + 0.18 + (x1 - x0 - 0.36) * u; rise = 0.34 if strength < 0.9 else 0.62; p0 = (xg + 0.55 * (1.0 if strength > 0.9 else 0.35), 0.06, zb + 0.10 - 0.42); path = [p0, (xg + 0.22 * strength, 0.06, zb + 0.02), (xg, 0.06, zg - 0.10), (xg - 0.02, 0.06, zg + 0.10), (xg - 0.05, 0.06, zg + rise)]; ln = 0.40 + 0.35 * strength; tot = 1.0 + rise + 0.45; q = ((t * speed / tot + rnd(j, 4)) % 1.0) * tot; arrow(lay, msk, cam, path, q, ln, 0.075 if strength < 0.9 else 0.105, (0.05, 0.42, 1.0), alpha=float(np.clip(min(q * 3, (tot - q) * 4), 0, 1)) * (0.80 if strength < 0.9 else 1.0))
    lay_arrows(img, lay, msk, 0.45)
def gas(img, cam, t):
    """hot gas racing forward through the split tubes to the smokebox"""
    x0, x1, _ = cam.pts["rows"]; lay = np.zeros_like(img)
    for j, zz in enumerate(cam.pts["rowz"]):
        for i in range(9):
            q = ((t * 5.5 + rnd(j * 17 + i, 2) * 7) % 5.6) / 5.6; xa = x0 + (x1 - x0) * q; a, b, d = cam.px(cam.eng((xa, 0.03, zz))); c, e, _ = cam.px(cam.eng((max(x0, xa - 0.45), 0.03, zz))); k = 1 - 0.65 * q; cv2.line(lay, (int(a * 8), int(b * 8)), (int(c * 8), int(e * 8)), (1.0 * k, 0.52 * k, 0.14 * k), max(1, int(0.026 / d * cam.f)), cv2.LINE_AA, 3)
    lay = cv2.GaussianBlur(lay, (0, 0), 2.0); img += lay * 0.55; add_glow(img, lay, 16, 0.25)
FILM = {"rain": ("gale", 0.35, 0.0045), "dry": ("day", 0.25, 0.004), "sun": ("dawn", 0.45, 0.005), "yard": ("day", 0.35, 0.004), "stage": ("day", 0.2, 0.0)}
def film(a, look, r=None):
    mood, k, rad = FILM[look]; a = np.clip(a, 0, 1); a = still_fx.radial(a, rad) if rad else a; hi = a * np.clip((a @ still_fx.LUM - .80) / .20, 0, 1)[..., None]; bl = lambda q: cv2.resize(cv2.GaussianBlur(cv2.resize(hi, (W // 4, H // 4), interpolation=cv2.INTER_AREA), (0, 0), q / 4), (W, H), interpolation=cv2.INTER_LINEAR); a = 1 - (1 - a) * (1 - np.clip((bl(10) * .14 + bl(36) * .10 + bl(100) * .08) * k, 0, 1)); a = 1 - (1 - a) * (1 - bl(22) * np.array([.20, .06, .02], np.float32) * k); return still_fx.grade(a, mood)
def one(raw, name, t, meta):
    base = f"{raw}/{name}_{t:07.3f}"; im = cv2.imread(base + ".png", cv2.IMREAD_UNCHANGED)[..., :3][..., ::-1].astype(np.float32) / 255; z = np.load(base + ".npz")["z"].astype(np.float32); z = np.nan_to_num(z, posinf=2500.0)
    if im.shape[0] != H: im = cv2.resize(im, (W, H), interpolation=cv2.INTER_CUBIC); z = cv2.resize(z, (W, H), interpolation=cv2.INTER_LINEAR)
    cam = Cam(meta["frames"][f"{t:07.3f}"]); img = np.clip(im, 0, 1) ** GAM; img = shot_fx(name, img, z, cam, meta, t); return film(np.clip(img, 0, None) ** (1 / GAM), meta["look"])
def main():
    global PL, PA
    raw, out, name = sys.argv[1:4]; os.makedirs(out, exist_ok=True); PL, PA = (q.astype(np.float32) for q in puffs()); meta = json.load(open(f"{raw}/{name}.json")); ts = [float(v) for v in sys.argv[4:]] or sorted(float(re.findall(r"_(\d+\.\d+)\.png", f)[0]) for f in glob.glob(f"{raw}/{name}_*.png"))
    for t in ts: a = one(raw, name, t, meta); cv2.imwrite(f"{out}/{name}_{t:07.3f}.jpg", (a[..., ::-1] * 255 + 0.5).astype(np.uint8), [cv2.IMWRITE_JPEG_QUALITY, 95]); print("POST", name, t, flush=True)
if __name__ == "__main__": main()
