#!/usr/bin/env python3
"""Picture mixer of the escape fire Short: light layers from Blender (escplate.py) + people cards + simulated fire and smoke -> finished 1080x1920 pictures, everything at its own distance.
usage: <python with numpy, opencv, scipy, opencolorio> esc_comp.py <plates dir> <out dir> <shot> [t ...]      no times = every picture of the shot, 30 a second (fNNNN.jpg); env SCALE (0.5 = quick look), CLIPS = dir of esc_flame.py clips"""
import os, sys, math, json, hashlib
import numpy as np, cv2
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(HERE, "../blender-bg"))
from escground import H, fbm, vn, sm
SC = float(os.environ.get("SCALE", 1)); W, HH = int(1080 * SC), int(1920 * SC); CLIPS = os.environ.get("CLIPS", os.path.expanduser("~/.cache/esc/clips")); A3 = lambda *v: np.array(v, np.float32)
SUN = lambda az=18.0, el=40.0: np.array([math.cos(math.radians(az)) * math.cos(math.radians(el)), math.sin(math.radians(az)) * math.cos(math.radians(el)), math.sin(math.radians(el))], np.float32)
# ---------------------------------------------------------------- film look: ACES 2.0 from Blender's own colour files, baked once
_LUT = None
def tone(a, exposure=0.0):
    global _LUT; import PyOpenColorIO as O
    if _LUT is None:
        f = os.path.expanduser("~/.cache/esc/aces.npy"); n = 65
        if not os.path.exists(f):
            import glob; cf = glob.glob(os.path.join(os.path.dirname(O.__file__), "../bpy/*/datafiles/colormanagement/config.ocio"))[0]; C = O.Config.CreateFromFile(cf); v = 2.0 ** (np.linspace(0, 1, n) * 14 - 8) - 2.0 ** -8; r, g, b = np.meshgrid(v, v, v, indexing="ij"); x = np.stack([r, g, b], -1).astype(np.float32).reshape(-1, 3).copy(); C.getProcessor(O.DisplayViewTransform(src=O.ROLE_SCENE_LINEAR, display="sRGB", view="ACES 2.0")).getDefaultCPUProcessor().applyRGB(x); os.makedirs(os.path.dirname(f), exist_ok=True); np.save(f, x)
        x = np.load(f); L = O.Lut3DTransform(gridSize=n); L.setData(x.astype(np.float32).ravel()); L.setInterpolation(O.INTERP_TETRAHEDRAL); _LUT = O.Config.CreateRaw().getProcessor(L).getDefaultCPUProcessor()
    x = np.ascontiguousarray(((np.log2(np.maximum(a * 2.0 ** exposure, 0) + 2.0 ** -8) + 8) / 14).clip(0, 1).astype(np.float32)); _LUT.applyRGB(x); return x
def lin(c): c = c.astype(np.float32); return np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4).astype(np.float32)
# ---------------------------------------------------------------- the Blender layers
MARG = 1.03
class Plate:
    """the picture of a place; view() cuts out what the (moving, zooming) film camera sees, so people and fire are drawn sharp at the final size"""
    def __init__(s, path, other=None):
        d = np.load(path); s.lay = {k: np.maximum(d[k].astype(np.float32), 0 if k != "nrm" else -2) for k in ("sun", "sky", "alb", "nrm")}; s.zz = d["z"].astype(np.float32); s.lay["nrm"] = s.lay["nrm"] if s.lay["nrm"].ndim == 3 else np.broadcast_to(A3(0, -.48, .87), s.zz.shape + (3,)).copy(); s.H0, s.W0 = s.zz.shape; s.M = d["M"].astype(np.float64); s.c = s.M[:3, 3]; s.f0 = float(d["lens"]) / 36.0 * s.W0; s.maps = {}; s._v = None
        x, y = np.meshgrid(np.arange(s.W0) + 0.5, np.arange(s.H0) + 0.5); r = np.stack([(x - s.W0 / 2) / s.f0, -(y - s.H0 / 2) / s.f0, -np.ones_like(x)], -1) @ s.M[:3, :3].T; s.P0 = s.c + r * np.minimum(s.zz, 9000)[..., None]; s.sky0 = s.zz > 3e4; q = s.lay['sky']; bl = (np.clip((q[..., 2] - q[..., 0]) / (q[..., 2] + 1e-4) * 2.2, 0, 1) * s.sky0)[..., None]; s.lay['sky'] = (q * (1 - bl) + q * A3(.92, 1.40, 1.60) * bl).astype(np.float32); s.maps["ground"] = np.where(s.sky0, 0, s.P0[..., 2] - H(s.P0[..., 0], s.P0[..., 1])).astype(np.float32)
        gr = (s.maps["ground"] < 1.0) & ~s.sky0
        if path.endswith("A.npz") and "S10" not in path:
            for k in ("sun", "sky", "alb"): q = s.lay[k]; q[..., 1] = np.where(gr, np.minimum(q[..., 1], 0.68 * q[..., 0] + 0.10 * q[..., 2]), q[..., 1]); q[..., 2] = np.where(gr, np.minimum(q[..., 2], 0.74 * q[..., 1]), q[..., 2]); q *= np.where(gr, 1.22, 1.0)[..., None].astype(np.float32)   # dry straw, never olive
        if other and os.path.exists(other): e = np.load(other); s.lay.update({k + "B": np.maximum(e[k].astype(np.float32), 0) for k in ("sun", "sky", "alb")})
    def add(s, name, fn): s.maps[name] = np.where(s.sky0 | (s.P0[..., 1] < -112), 1e9, np.minimum(fn(s.P0[..., 0], s.P0[..., 1]), 1e9)).astype(np.float32)
    def view(s, zoom=1.0, cx=0.5, cy=0.5, pad=0):
        """pad = extra picture (pixels) on all sides, as far as the plate has it: for layers that are moved afterwards"""
        zoom = max(zoom, MARG); w, h = int(round(W * MARG / 2)) * 2, int(round(HH * MARG / 2)) * 2; k = W / s.W0 * zoom; vw, vh = w / k / s.W0, h / k / s.H0; cx, cy = min(max(cx, vw / 2), 1 - vw / 2), min(max(cy, vh / 2), 1 - vh / 2); key = (round(zoom, 5), round(cx, 5), round(cy, 5), pad)
        if s._v and s._v.key == key: return s._v
        v = View(); v.key = key; v.w, v.h, v.M, v.c, v.f = w, h, s.M, s.c, s.f0 * k; X0, Y0 = cx * s.W0 - w / k / 2, cy * s.H0 - h / k / 2; v.pad = tuple(int(max(0, min(pad, lo * k, (full - lo) * k - n)) // 4 * 4) for lo, full, n in ((X0, s.W0, w), (Y0, s.H0, h))); w, h = w + 2 * v.pad[0], h + 2 * v.pad[1]; X0, Y0 = X0 - v.pad[0] / k, Y0 - v.pad[1] / k; v.w, v.h = w, h; v.px, v.py = (s.W0 / 2 - X0) * k, (s.H0 / 2 - Y0) * k; A = np.array([[1 / k, 0, X0 + 0.5 / k - 0.5], [0, 1 / k, Y0 + 0.5 / k - 0.5]]); pre = max(1, int(1 / k + 0.35)); wp = lambda a, i: cv2.warpAffine(a, A, (w, h), flags=i | cv2.WARP_INVERSE_MAP, borderMode=cv2.BORDER_REPLICATE)
        for n, a in s.lay.items(): setattr(v, n, wp(a, cv2.INTER_LINEAR if k < 1.3 else cv2.INTER_CUBIC))
        v.z = wp(s.zz, cv2.INTER_NEAREST); v.m = {n: wp(a, cv2.INTER_NEAREST if n != "ground" else cv2.INTER_LINEAR) for n, a in s.maps.items()}; v.ground = v.m["ground"]; x, y = np.meshgrid(np.arange(w, dtype=np.float32) + 0.5, np.arange(h, dtype=np.float32) + 0.5); v.ray = np.stack([(x - v.px) / v.f, -(y - v.py) / v.f, -np.ones_like(x)], -1).astype(np.float32) @ s.M[:3, :3].T.astype(np.float32); v.P = (v.c + v.ray * v.z[..., None]).astype(np.float32); v.skym = v.z > 3e4; s._v = v; return v
class View:
    def proj(s, p):
        """world points -> picture x, y, distance along the view"""
        q = (np.asarray(p, np.float64) - s.c) @ s.M[:3, :3]; z = np.maximum(-q[..., 2], 1e-3); return s.px + q[..., 0] / z * s.f, s.py - q[..., 1] / z * s.f, -q[..., 2]
# ---------------------------------------------------------------- putting soft pictures into the scene
def blend(C, z, rgb, a, x0, y0, d, soft, gain=1.0, dz=None):
    """premultiplied patch over the picture, hidden where the scene is nearer than d"""
    h, w = a.shape; X0, Y0, X1, Y1 = max(0, x0), max(0, y0), min(C.shape[1], x0 + w), min(C.shape[0], y0 + h)
    if X1 <= X0 or Y1 <= Y0: return
    s = (slice(Y0, Y1), slice(X0, X1)); q = (slice(Y0 - y0, Y1 - y0), slice(X0 - x0, X1 - x0)); v = np.clip((z[s] - (d if dz is None else dz[q])) / soft + 0.5, 0, 1); al = a[q] * v; C[s] = C[s] * (1 - al[..., None]) + rgb[q] * (v * gain)[..., None]
def put_clip(P, C, img, base, top, width, d, soft, tint=None, gain=1.0, flip=False, fade=1.0):
    """one frame of a fire / smoke clip standing in the world: foot at base (x, y px), tip at top, width in px"""
    h, w = img.shape[:2]; bx, by = base; tx, ty = top; r = np.array([1.0, 0.0]) * width / w * (-1 if flip else 1); u = np.array([tx - bx, ty - by]) / h; A = np.array([[r[0], -u[0], bx - r[0] * w / 2 + u[0] * h], [r[1], -u[1], by - r[1] * w / 2 + u[1] * h]]); c = np.array([A @ [x, y, 1] for x, y in ((0, 0), (w, 0), (0, h), (w, h))]); x0, y0 = np.floor(c.min(0)).astype(int); x1, y1 = np.ceil(c.max(0)).astype(int); x0, y0, x1, y1 = max(x0, -2), max(y0, -2), min(x1, C.shape[1] + 2), min(y1, C.shape[0] + 2)
    if x1 - x0 < 2 or y1 - y0 < 2: return
    A[:, 2] -= (x0, y0); s = width / w
    if s < 0.5: k = int(round(1 / s)); k = min(k, 8); img = cv2.resize(img, (max(2, w // k), max(2, h // k)), interpolation=cv2.INTER_AREA); A[:, 0] *= w / img.shape[1]; A[:, 1] *= h / img.shape[0]
    p = cv2.warpAffine(img, A, (x1 - x0, y1 - y0), flags=cv2.INTER_CUBIC if s > 1.2 else cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT); p = np.maximum(p, 0); blend(C, P.z, p[..., :3] * fade if tint is None else tint(p) * fade, np.clip(p[..., 3], 0, 1) * fade, x0, y0, d, soft, gain)
_CL = {}
def clip(n):
    if n not in _CL:
        a = np.load(f"{CLIPS}/{n}.npy").astype(np.float32); w = a.shape[2]; e = np.clip(np.minimum(np.arange(w) + 0.5, w - np.arange(w) - 0.5) / (0.13 * w), 0, 1); e = e * e * (3 - 2 * e); a = a * e[None, None, :, None]; h = a.shape[1]; b = np.clip((h - np.arange(h) - 0.5) / (0.035 * h), 0, 1)[None, :, None, None]; a[..., :] *= b if "smoke" not in n else np.clip((h - np.arange(h) - 0.5) / (0.10 * h), 0, 1)[None, :, None, None]; a[..., 3] *= 1 if 'smoke' in n else np.clip(a[..., :3].max(-1) / .45, .30, 1)             # soot at the edges of a flame is only a thin veil
        _CL[n] = a
    return _CL[n]
# ---------------------------------------------------------------- fire
def footed(im, k):
    """soft foot for flames seen from above (their flat lower edge would show as boxes)"""
    if not k: return im
    h = im.shape[0]; r = np.clip((h - np.arange(h) - .5) / (k * h), 0, 1).astype(np.float32); return im * (r * r * (3 - 2 * r))[:, None, None]
class Fire:
    """a fire front that runs over the ground. arrive(x, y) = second at which each spot catches; burns for life seconds; everything (flames, black ground, glow, smoke, sparks) follows from it"""
    def __init__(s, arrive, box, step, size, life, clips=("wall0", "wall1"), seed=1, cap=420, lean=0.25, gain=1.0, t0=-1e9, t1=1e9, rate=1.0, low=None, foot=0.0):
        rg = np.random.default_rng(seed); nx, ny = int((box[1] - box[0]) / step) + 1, int((box[3] - box[2]) / step) + 1; x, y = np.meshgrid(box[0] + np.arange(nx) * step, box[2] + np.arange(ny) * step); x = (x + rg.uniform(-.5, .5, x.shape) * step).ravel(); y = (y + rg.uniform(-.5, .5, y.shape) * step).ravel(); T = arrive(x, y); k = np.isfinite(T) & (T < t1) & (T > t0 - life); s.x, s.y, s.T = x[k], y[k], T[k]; n = len(s.x); s.z = H(s.x, s.y); s.sz = size * rg.uniform(0.55, 1.35, n) * (0.6 + 0.8 * vn(s.x / (size * 1.4), s.y / (size * 1.4), 5)); s.ph = rg.integers(0, 9999, n); s.c = rg.integers(0, len(clips), n); s.fl = rg.random(n) < 0.5; s.life = life * rg.uniform(0.7, 1.3, n); s.clips = clips; s.cap = cap; s.lean = lean; s.gain = gain; s.arrive = arrive; s.foot = foot; s.rate = rate; s.size = size; s.rnd = rg.random(n)
    def live(s, t):
        a = (t - s.T) / s.life; k = (a > 0) & (a < 1); e = sm(a / 0.16) * (1 - sm((a - 0.45) / 0.55)); return np.nonzero(k)[0], e
    def items(s, P, t):
        k, e = s.live(t); out = []
        if not len(k): return out
        if len(k) > s.cap: k = k[np.argsort(s.rnd[k])[:s.cap]]
        hh = s.sz[k] * (0.35 + 0.65 * e[k]); b = np.stack([s.x[k], s.y[k], s.z[k] - 0.02 * hh], 1); tp = b + np.stack([0.10 * hh * np.sin(t * 1.7 + s.ph[k]), s.lean * hh, hh * 0.98], 1); bx, by, d = P.proj(b); tx, ty, d2 = P.proj(tp); pxm = P.f / np.maximum(d, 0.1)
        for i, j in enumerate(k):
            if d[i] < 0.4 or d2[i] < 0.2: continue
            c = s.clips[s.c[j]]; w = hh[i] * {"wall": 0.50, "low0": 1.25, "low1": 1.25}.get(c[:4], 0.6); out.append((d[i], lambda C, i=i, j=j, c=c, w=w: (lambda im: put_clip(P, C, im, (bx[i], by[i]), (tx[i], ty[i]), w * pxm[i], d[i], 0.25 + 0.06 * hh[i], gain=s.gain, flip=s.fl[j], fade=min(1.0, 2.2 * e[j])))(footed(clip(c)[int(t * 30 * s.rate + s.ph[j]) % len(clip(c))], s.foot))))
        return out
    def lights(s, t, n=9):
        """a few warm lamps that stand for all flames: place, strength"""
        k, e = s.live(t)
        if not len(k): return []
        w = e[k] * s.sz[k] ** 2; x, y = s.x[k], s.y[k]; ax = x if np.ptp(x) > np.ptp(y) else y; o = np.argsort(ax); out = []
        for q in np.array_split(o, min(n, len(o))):
            m = w[q].sum(); px, py = (x[q] * w[q]).sum() / m, (y[q] * w[q]).sum() / m; out.append((np.array([px, py, float(H(px, py)) + 0.42 * s.size]), m * (1 + 0.22 * math.sin(t * 17 + px * 3.1) * math.sin(t * 11.3 + py) + 0.12 * math.sin(t * 31 + px))))
        return out
def burnt(P, name, t, edge=0.5):
    """0..1 how much of the picture shows the ground after the fire"""
    return sm((t - P.m[name]) / edge).astype(np.float32)
def firelight(P, lamps, strength):
    """warm light of the flames on the ground, from place, direction and colour of every pixel"""
    if not lamps: return 0
    q = 3; Q, N = P.P[::q, ::q], P.nrm[::q, ::q]; L = np.zeros(Q.shape[:2], np.float32)
    for p, i in lamps: d = p.astype(np.float32) - Q; r2 = (d * d).sum(-1); L += i * (0.25 + 0.75 * np.clip((d * N).sum(-1) / np.sqrt(r2 + 1e-4), 0, 1)) / (r2 + 0.35 * i ** 0.5 + 0.05)
    L = cv2.resize(L * (~P.skym[::q, ::q]), (P.w, P.h), interpolation=cv2.INTER_LINEAR); return P.alb * L[..., None] * A3(1.0, 0.36, 0.07) * strength
# ---------------------------------------------------------------- smoke
SMOKE_SUN, SMOKE_SKY, SMOKE_GLOW = A3(1.0, 0.90, 0.76) * 1.55, A3(0.40, 0.46, 0.56) * 0.85, A3(1.0, 0.33, 0.06) * 1.6
def smoke_items(P, t, plumes, col=(0.62, 0.56, 0.50), glow=1.0):
    """plumes = [(x, y, z0, height m, width m, phase s, speed, opacity, lean y, lean x)]"""
    out = []; c_ = A3(*col)
    for x, y, z0, hh, w, ph, sp, op, ly, lx in plumes:
        b = np.array([x, y, float(H(x, y)) + z0]); tp = b + np.array([lx * hh, ly * hh, hh]); bx, by, d = P.proj(b); tx, ty, d2 = P.proj(tp)
        if d < 1: continue
        n = "smoke0" if int(ph * 7) % 2 == 0 or not os.path.exists(f"{CLIPS}/smoke1.npy") else "smoke1"; a = clip(n); u = (t * sp + ph) * 30; i = int(u) % len(a); f = u - int(u); im = a[i] * (1 - f) + a[(i + 1) % len(a)] * f
        out.append((float(d), lambda C, im=im, b_=(bx, by), t_=(tx, ty), w=w, d=d, op=op, gz=math.exp(-z0 / 9.0), fl=int(ph * 13) % 2 == 1: put_clip(P, C, im, b_, t_, w * P.f / d, d, 1.0 + 0.06 * d, tint=lambda p: c_ * (p[..., :1] * SMOKE_SUN + p[..., 1:2] * SMOKE_SKY) + p[..., 2:3] * SMOKE_GLOW * glow * gz, flip=fl, fade=op)))
    return out
def drift(P, C, t, D, col, base=1 / 1500, low=0.0, top=3.0, size=30.0, wind=(0.0, 2.0), far=900.0):
    """thin smoke and haze summed along every view line (lies behind near things and in front of far ones)"""
    sc, n, pw = 12, 14, 2.0; h, w = P.h // sc + 1, P.w // sc + 1; d = P.ray[np.minimum(np.arange(h) * sc + sc // 2, P.h - 1)][:, np.minimum(np.arange(w) * sc + sc // 2, P.w - 1)]; e = ((np.arange(n + 1) / n) ** pw) * far; tau = [np.zeros((h, w))]
    for i in range(n):
        p = P.c + d * (e[i] + e[i + 1]) / 2; g = np.maximum(p[..., 2] - H(p[..., 0], p[..., 1]), 0); q = sm((fbm(p[..., 0] / size - wind[0] * t / size, (p[..., 1] - wind[1] * t) / size + g / (size * 0.5), 3, 3) - 0.34) / 0.4) if low else 0; tau.append(tau[-1] + (base * np.exp(-g / 220.0) + low * np.exp(-g / top) * q) * (e[i + 1] - e[i]))
    T = np.stack([cv2.resize(np.exp(-q).astype(np.float32), (w * sc, h * sc), interpolation=cv2.INTER_LINEAR)[:P.h, :P.w] for q in tau]); u = np.clip((np.minimum(P.z if D is None else D, far - 1) / far) ** (1 / pw) * n, 0, n - 1e-3); k = u.astype(np.int32); f = u - k; T = np.take_along_axis(T, k[None], 0)[0] * (1 - f) + np.take_along_axis(T, k[None] + 1, 0)[0] * f; return C * T[..., None] + A3(*col) * (1 - T[..., None])
# ---------------------------------------------------------------- people (pictures from engine comp EscCards)
H_PX, FOOT, HEAD = 1280.0, 1235.0, 1000.0
_PNG = {}
def png(f):
    if f not in _PNG:
        a = cv2.cvtColor(cv2.imread(f, cv2.IMREAD_UNCHANGED), cv2.COLOR_BGRA2RGBA).astype(np.float32) / 255; a[..., :3] = lin(a[..., :3]) * a[..., 3:]
        if len(_PNG) > 60: _PNG.clear()
        _PNG[f] = a
    return _PNG[f]
class Card:
    """an upright (or tilted) cut-out standing at x, y; up = direction of the body, default straight up; face = it always turns to the camera"""
    def __init__(s, img, P, x, y, h=1.75, z=0.0, up=None, right=None, lit=1.0, dust=0.0, fire=0.0, firedir=(0, -1, 0), flip=False, soft=0.07, shade=1.0, fade=1.0, emit=0.0, front=0.0):
        s.front = front; s.emit = emit; s.im, s.P, s.h, s.lit, s.fire, s.fdir, s.flip, s.soft, s.dust, s.shade, s.fade = img, P, h, lit, fire, np.array(firedir, float), flip, soft, dust, shade, fade; s.o = np.array([x, y, float(H(x, y)) + z + 0.012 * h]); v = P.c - s.o; s.u = np.array(up if up is not None else (0, 0, 1), float); s.u /= np.linalg.norm(s.u); r = np.array(right, float) if right is not None else np.cross(s.u, v); r = r - s.u * (r @ s.u); s.r = r / np.linalg.norm(r); s.n = np.cross(s.r, s.u); s.d = float(P.proj(s.o + s.u * h * 0.5)[2])
    def corners(s): k = s.h / HEAD; return [s.o + s.r * a * k + s.u * b * k for a, b in ((-460, FOOT), (460, FOOT), (460, FOOT - H_PX), (-460, FOOT - H_PX))]
    def shadow(s, sun):
        """share of sunlight that is left on every pixel: the real shadow of the cut-out on grass and ground"""
        P = s.P; q = 2; Q = P.P[::q, ::q]; near = np.linalg.norm(Q - s.o, axis=-1) < 3.4 * s.h; near &= ~P.skym[::q, ::q]; out = np.ones(Q.shape[:2], np.float32)
        if not near.any(): return 1.0
        yy, xx = np.nonzero(near.any(1))[0], np.nonzero(near.any(0))[0]; bx = (slice(yy[0], yy[-1] + 1), slice(xx[0], xx[-1] + 1)); p = Q[bx] - s.o; dn = float(s.n @ sun)
        if abs(dn) < 0.12: dn = 0.12 if dn >= 0 else -0.12
        k = -(p @ s.n) / dn; hit = p + k[..., None] * sun; im = s.im[..., 3]; f = im.shape[0] / H_PX; u = (hit @ s.r) * HEAD / s.h * (-1 if s.flip else 1) + 460; v = FOOT - (hit @ s.u) * HEAD / s.h; a = cv2.remap(cv2.GaussianBlur(im, (0, 0), 7 * f), (u * f).clip(-9999, 9999).astype(np.float32), (v * f).clip(-9999, 9999).astype(np.float32), cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT); a = a * (k > -0.02 * s.h) * np.clip(1.2 - np.abs(k) / (2.6 * s.h), 0.3, 1); foot = np.exp(-((p @ s.r) ** 2 / (0.20 * s.h) ** 2 + ((p @ s.n) / (0.10 * s.h)) ** 2)) * (np.abs(p @ s.u) < 0.35 * s.h) * 0.45; out[bx] = 1 - np.maximum(0.9 * a, foot) * s.fade * near[bx]
        return cv2.resize(cv2.GaussianBlur(out, (0, 0), 1.0), (P.w, P.h), interpolation=cv2.INTER_LINEAR)
    def draw(s, C, D, sun=(1.9, 1.72, 1.42), amb=(0.62, 0.68, 0.78)):
        P = s.P; X, Y, Z = P.proj(np.array(s.corners()))
        if (Z < 0.15).any(): return
        im = s.im; ih, iw = im.shape[:2]; sc = math.hypot(X[1] - X[0], Y[1] - Y[0]) / iw; k = 1.0
        if sc < 0.6: k = max(sc * 1.25, 0.04); im = cv2.resize(im, (max(4, int(iw * k)), max(4, int(ih * k))), interpolation=cv2.INTER_AREA); ih, iw = im.shape[:2]
        a = im[..., 3]; r = max(1.0, 0.030 * ih); b = cv2.GaussianBlur(a, (0, 0), r); gx, gy = cv2.Sobel(b, cv2.CV_32F, 1, 0, ksize=3), cv2.Sobel(b, cv2.CV_32F, 0, 1, ksize=3); g = np.sqrt(gx * gx + gy * gy) + 1e-6; e = np.clip((1 - b) * 1.9, 0, 1); nx, ny = -gx / g * e, -gy / g * e; fl = -1 if s.flip else 1; side = lambda d: (lambda sx, sy: np.clip(nx * sx * fl - ny * sy, 0, 1))(*(np.array([d @ s.r, d @ s.u]) / (np.linalg.norm([d @ s.r, d @ s.u]) + 1e-6))); S_ = SUN(); L = A3(*amb) * (0.92 - 0.18 * np.linspace(0, 1, ih)[:, None, None]) + A3(*sun) * (0.50 + 0.38 * side(S_)[..., None] - 0.20 * (side(-S_))[..., None]) * s.lit * s.shade; L = L * 1.16; c = im[..., :3].copy()
        if s.dust: gr = A3(0.30, 0.285, 0.27) * (0.75 + 0.5 * cv2.resize(vn(*np.meshgrid(np.arange(48) / 2.3, np.arange(64) / 2.3), 7).astype(np.float32), (iw, ih)))[..., None]; lum = c.mean(-1, keepdims=True); c = c * (1 - s.dust) + (gr * (0.35 + 1.0 * np.clip(lum / np.maximum(a[..., None], 1e-3) * 1.6, 0, 1))) * a[..., None] * s.dust
        c = c * L
        if s.emit: c = c * (1 - .4 * s.emit) + im[..., :3] * s.emit * 1.9
        if s.fire: c = c + (im[..., :3] + 0.05 * a[..., None]) * A3(1.0, 0.42, 0.10) * (1.9 * side(s.fdir)[..., None] + 0.10) * s.fire
        src = np.array([[0, 0], [iw, 0], [iw, ih], [0, ih]], np.float32) if not s.flip else np.array([[iw, 0], [0, 0], [0, ih], [iw, ih]], np.float32); dst = np.stack([X, Y], 1).astype(np.float32); x0, y0 = np.floor(dst.min(0)).astype(int) - 2; x1, y1 = np.ceil(dst.max(0)).astype(int) + 2; x0, y0, x1, y1 = max(0, x0), max(0, y0), min(P.w, x1), min(P.h, y1)
        if x1 <= x0 or y1 <= y0: return
        T = cv2.getPerspectiveTransform(src, dst - np.array([x0, y0], np.float32)); q = np.maximum(cv2.warpPerspective(np.dstack([c, a]), T, (x1 - x0, y1 - y0), flags=cv2.INTER_LINEAR if sc < 1.5 else cv2.INTER_CUBIC), 0); sl = (slice(y0, y1), slice(x0, x1)); ray = P.ray[sl]; den = ray @ s.n; den = np.where(np.abs(den) < 1e-4, 1e-4, den); z = np.clip(float((s.o - P.c) @ s.n) / den, 0.1, 1e4).astype(np.float32); v = cv2.GaussianBlur(np.clip((P.z[sl] - z + s.front) / s.soft + 0.7, 0, 1).astype(np.float32), (0, 0), 0.7 * max(SC, 0.5)); al = np.clip(q[..., 3], 0, 1) * v * s.fade; C[sl] = C[sl] * (1 - al[..., None]) + q[..., :3] * (v * s.fade)[..., None]; D[sl] = np.where(al > 0.5, np.minimum(D[sl], z), D[sl])
# ---------------------------------------------------------------- sparks, ash, heat, lens
def sparks(P, C, t, src, n=120, seed=3, life=2.2, rise=3.2, size=0.02, col=(9.0, 3.2, 0.5), wind=(0.3, 1.2), z=None, spread=0.5):
    """glowing bits that fly up and swirl; src(k, rg) -> start places (n, 3)"""
    rg = np.random.default_rng(seed); ph, lf = rg.random(n) * life, life * rg.uniform(0.6, 1.2, n); a = np.mod(t + ph, lf); gen = np.floor((t + ph) / lf).astype(int); b = src((gen * 7919 + np.arange(n) * 104729) % 1000003); v = rise * (0.5 + rg.random(n)); m = np.zeros((P.h, P.w), np.uint8)
    def pos(a): w1 = spread * np.sin(a * 3.1 + ph * 9) + 0.4 * spread * np.sin(a * 7.7 + ph * 5); w2 = spread * np.cos(a * 2.7 + ph * 7); return b + np.stack([wind[0] * a + w1, wind[1] * a + w2, v * a * (1 - 0.14 * a)], 1)
    x, y, d = P.proj(pos(a)); x2, y2, _ = P.proj(pos(np.maximum(a - 0.022, 0))); f = np.clip(a / 0.1, 0, 1) * (1 - a / lf) ** 0.7
    for i in range(n):
        xi, yi = int(x[i]), int(y[i])
        if d[i] < 0.3 or not (0 <= xi < P.w and 0 <= yi < P.h) or P.z[yi, xi] < d[i] - 0.1: continue
        r = min(size * (0.5 + rg.random()) * P.f / d[i], 5.5 * SC); cv2.line(m, (int(x[i] * 8), int(y[i] * 8)), (int(x2[i] * 8), int(y2[i] * 8)), int(255 * f[i] * min(1.0, r / 0.7)), max(1, int(round(r))), cv2.LINE_AA, 3)
    m = m.astype(np.float32) / 255; return (C + m[..., None] * A3(*col)) if col[0] > 1 else C * (1 - 0.9 * m[..., None]) + m[..., None] * 0.9 * A3(*col)
def shimmer(C, hot, t, k=2.6):
    """air trembles over the flames"""
    h, w = hot.shape; q = 8; m = cv2.GaussianBlur(cv2.resize(hot, (w // q, h // q), interpolation=cv2.INTER_AREA), (0, 0), 90 * SC / q); m = np.maximum(m, np.roll(m, -int(110 * SC / q), 0)); m = np.clip(m / 0.25, 0, 1); y, x = np.mgrid[0:h // q, 0:w // q].astype(np.float32); s = 46.0 * SC / q; n1 = vn(x / s, (y + t * 300 * SC / q) / (s * 0.7), 3) - 0.5; n2 = vn(x / s, (y + t * 300 * SC / q) / (s * 0.7), 8) - 0.5; up = lambda a: cv2.resize(a.astype(np.float32), (w, h), interpolation=cv2.INTER_CUBIC); X, Y = np.meshgrid(np.arange(w, dtype=np.float32), np.arange(h, dtype=np.float32)); return cv2.remap(C, X + up(n1 * m) * 2 * k * SC, Y + up(n2 * m) * 2 * k * SC, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
def bloom(C, k=0.16, th=1.3):
    b = np.maximum(C - th, 0); b = b / (1 + 0.10 * b); h, w = b.shape[:2]; o = 0
    for q, s, g in ((2, 3, 0.9), (4, 6, 0.8), (8, 9, 0.7), (16, 11, 0.55)): x = cv2.GaussianBlur(cv2.resize(b, (w // q, h // q), interpolation=cv2.INTER_AREA), (0, 0), s * SC); o = o + g * cv2.resize(x, (w, h), interpolation=cv2.INTER_LINEAR)
    return C + o * k * A3(1.0, 0.82, 0.62)
def dof(C, D, focus, amount):
    """blur that grows away from the focus distance (amount = px at infinity)"""
    if amount * SC < 0.6: return C
    c = np.clip(np.abs(1 - focus / np.maximum(D, 0.2)), 0, 2.2) * amount * SC; c = cv2.GaussianBlur(c.astype(np.float32), (0, 0), 1.5 * SC + 0.3); lv = [0.0, 1.2, 3.0, 7.0, 16.0, 30.0]; out = C.copy(); prev = C
    for a, b in zip(lv, lv[1:]):
        if c.max() <= a: break
        q = 4 if b > 8 else 2 if b > 3 else 1; x = cv2.resize(C, (C.shape[1] // q, C.shape[0] // q), interpolation=cv2.INTER_AREA) if q > 1 else C; x = cv2.GaussianBlur(x, (0, 0), b / q); x = cv2.resize(x, (C.shape[1], C.shape[0]), interpolation=cv2.INTER_LINEAR) if q > 1 else x; w = np.clip((c - a) / (b - a), 0, 1)[..., None]; out = out * (1 - w) + x * w; prev = x
    return out
def wave(P, t, k=1.0, near=40.0):
    """wind in the grass: the blades of the finished picture sway, more at the tips, nothing at the roots"""
    if k <= 0: return None
    g = np.clip(P.ground, 0, 0.9) * (P.z < near) * ~P.skym; q = 2; gx, gy = P.P[::q, ::q, 0], P.P[::q, ::q, 1]; w = 0.6 * np.sin(0.9 * gx + 0.7 * gy - 3.1 * t) + 0.9 * (vn(gx / 2.4 - 0.9 * t + 40, gy / 2.4 - 0.5 * t, 7) - 0.5) + 0.25 * np.sin(5.3 * gx + 4.1 * gy + 8.0 * t); w = cv2.resize(w.astype(np.float32), (P.w, P.h), interpolation=cv2.INTER_LINEAR); d = cv2.GaussianBlur((g * w * P.f / np.maximum(P.z, 0.8) * 0.085 * k).astype(np.float32), (0, 0), 1.2 * SC + 0.3); return np.clip(d, -14 * SC, 14 * SC)
def sway(a, d, X, Y): return cv2.remap(a, X + d, Y, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
def finish(C, roll=0.0, shake=(0, 0), exposure=0.0, vig=0.26, sat=1.08, D=None):
    """last crop (shake, tilt), tone curve, light falloff to the corners"""
    h, w = C.shape[:2]; A = cv2.getRotationMatrix2D((w / 2, h / 2), roll, 1.0); A[0, 2] += (W - w) / 2 + shake[0] * SC; A[1, 2] += (HH - h) / 2 + shake[1] * SC; a = np.maximum(cv2.warpAffine(C, A, (W, HH), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE), 0) if roll or shake[0] or shake[1] else C[(h - HH) // 2:(h - HH) // 2 + HH, (w - W) // 2:(w - W) // 2 + W]
    y, x = np.mgrid[0:HH, 0:W].astype(np.float32); r2 = (x / W - 0.5) ** 2 * 1.1 + (y / HH - 0.5) ** 2 * 1.3; a = a * (1 - vig * np.clip(r2 / 0.5, 0, 1) ** 1.3)[..., None]; o = tone(a, exposure); g = o.mean(-1, keepdims=True); o = np.clip(g + (o - g) * sat, 0, 1); return np.clip(o * A3(1.01, 1.0, 0.985), 0, 1)
def save(path, a): cv2.imwrite(path, (a[..., ::-1] * 255 + 0.5).astype(np.uint8), [cv2.IMWRITE_JPEG_QUALITY, 95])
if __name__ == "__main__":
    import esc_scenes as S; S.main(sys.argv[1:])
