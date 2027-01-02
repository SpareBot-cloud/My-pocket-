#!/usr/bin/env python3
"""Picture mixer of the Plimsoll line Short: light layers from Blender (blender-bg/pliplate.py), a real moving sea worked out per pixel (waves, mirror picture, foam, see-through shallows),
ships that ride on it, people cards with real shadows, spray, fog, lens. Builds on tools/esc_comp.py.
Used by tools/pli_scenes.py. env SCALE (0.5 = quick look)"""
import os, sys, math
import numpy as np, cv2, numba as nb
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(HERE, "../blender-bg"))
import esc_comp as E
from escground import fbm, vn, sm
from plisky import SKYS
E.H = lambda x, y: np.zeros(np.broadcast(x, y).shape)                    # flat world here
A3, SC = E.A3, E.SC; PH = os.path.expanduser("~/.cache/tun_ph")
nb.set_num_threads(int(os.environ.get("THREADS", nb.get_num_threads())))
def tint_blue(q):
    """Blender's blue skies come out too dark and violet through ACES: a little greener and lighter"""
    bl = np.clip((q[..., 2] - q[..., 0]) / (q[..., 2] + 1e-4) * 2.2, 0, 1)[..., None]; return q * (1 - bl) + q * A3(.92, 1.40, 1.60) * bl
# ---------------------------------------------------------------- places
class Place(E.Plate):
    """a light-layer picture; sun/sky parts stay apart so that people can throw shadows. A moving layer has a see-through alpha"""
    def __init__(s, path):
        super().__init__(path); d = np.load(path); s.a = d["a"].astype(np.float32) if "a" in d else None; s.maps["px"], s.maps["py"] = s.P0[..., 0].astype(np.float32), s.P0[..., 1].astype(np.float32)
        if s.a is not None: s.lay["alpha"] = np.clip(s.a, 0, 1)
        m = path.replace(".npz", "_m.npz"); s.mir = np.load(m)["rgba"].astype(np.float32) if os.path.exists(m) else None
        if s.mir is not None and s.a is None: s.mir[..., :3] = np.maximum(s.mir[..., :3], 0)
    def view(s, zoom=1.0, cx=0.5, cy=0.5, pad=0):
        v = super().view(zoom, cx, cy, pad)
        if s.mir is not None and not hasattr(v, "mir"):
            q = s.mir.shape[1] / s.W0; k = v.f / s.f0; X0, Y0 = s.W0 / 2 - v.px / k, s.H0 / 2 - v.py / k; A = np.array([[q / k * 2, 0, X0 * q], [0, q / k * 2, Y0 * q]]); v.mir = np.maximum(cv2.warpAffine(s.mir, A, (v.w // 2, v.h // 2), flags=cv2.INTER_LINEAR | cv2.WARP_INVERSE_MAP, borderMode=cv2.BORDER_REPLICATE), 0)
        return v
_PL = {}
def place(path):
    if path not in _PL: _PL[path] = Place(path)
    return _PL[path]
def move(img, A, size, border=cv2.BORDER_CONSTANT, near=False): return cv2.warpAffine(img, A, size, flags=cv2.INTER_NEAREST if near else cv2.INTER_LINEAR, borderMode=border)
def ride(v, c, up=0.0, turn=0.0, side=0.0, scale=1.0):
    """2D move of a layer: the thing around world point c goes up (m), sideways in the picture (m), leans (degrees), for the picture and for its mirror picture"""
    x, y, d = v.proj(np.array(c, float)); k = v.f / d; a = math.radians(turn); cs, sn = math.cos(a) * scale, math.sin(a) * scale; A = np.array([[cs, sn, x + side * k - cs * x - sn * y], [-sn, cs, y - up * k + sn * x - cs * y]]); cm = np.array([c[0], c[1], -c[2]], float); xm, ym, dm = v.proj(cm); km = v.f / dm; Am = np.array([[cs, -sn, xm + side * km - cs * xm + sn * ym], [sn, cs, ym + up * km - sn * xm - cs * ym]]); return A, Am
# ---------------------------------------------------------------- the sea
class Waves:
    def __init__(s, seed=4, wind=75.0, height=1.0, n=12, lam=(2.5, 30.0), spread=32.0, sharp=.62, power=.95):
        r = np.random.default_rng(seed); l = np.exp(np.linspace(math.log(lam[0]), math.log(lam[1]), n) + r.uniform(-.1, .1, n)); k = 2 * np.pi / l; a = height * .020 * l ** power; th = np.radians(wind + r.normal(0, spread, n)); Q = np.clip(sharp / (n * a * k), 0, .95); s.t = np.stack([k * np.cos(th), k * np.sin(th), np.sqrt(9.81 * k), r.uniform(0, 6.28, n), a, Q * a, np.cos(th), np.sin(th)], 1).astype(np.float64)
    def h(s, x, y, t):
        x, y = np.broadcast_arrays(np.asarray(x, float), np.asarray(y, float)); k = s.t; p = k[:, 0] * x[..., None] + k[:, 1] * y[..., None] - k[:, 2] * t + k[:, 3]; X = x - (k[:, 5] * k[:, 6] * np.cos(p)).sum(-1); Y = y - (k[:, 5] * k[:, 7] * np.cos(p)).sum(-1); p = k[:, 0] * X[..., None] + k[:, 1] * Y[..., None] - k[:, 2] * t + k[:, 3]; return (k[:, 4] * np.sin(p)).sum(-1)
def _tile(seed, n=512, lo=4, hi=90, p=1.5):
    """seamless rough water pattern, as slopes"""
    r = np.random.default_rng(seed); f = np.fft.fftfreq(n) * n; fx, fy = np.meshgrid(f, f); q = np.hypot(fx, fy); w = np.where((q >= lo) & (q <= hi), 1 / np.maximum(q, 1) ** p, 0); h = np.fft.ifft2(w * np.exp(2j * np.pi * r.random((n, n)))).real; h /= h.std(); gx = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) / 2; gy = (np.roll(h, -1, 0) - np.roll(h, 1, 0)) / 2; s = math.sqrt((gx ** 2 + gy ** 2).mean()); return np.stack([gx / s, gy / s, h], -1).astype(np.float32)
TILE = [_tile(1), _tile(2), _tile(5, lo=6, hi=40, p=1.0)]
_ENV = {}
def env(name):
    if name not in _ENV:
        h, st, rot, az, el, en = SKYS[name]; a = cv2.cvtColor(cv2.imread(f"{PH}/{h}.hdr", cv2.IMREAD_UNCHANGED), cv2.COLOR_BGR2RGB); a = cv2.resize(a, (1024, 512), interpolation=cv2.INTER_AREA); a = np.minimum(a, 18.0) * st; low = a[250:262].mean((0, 1)); a[258:] = low; a = tint_blue(cv2.GaussianBlur(a, (0, 0), dict(S14a=8, S14b=6, S15=6).get(name, 4.5))).astype(np.float32); _ENV[name] = (a, math.radians(rot), a[:250].mean((0, 1)))
    return _ENV[name]
@nb.njit(fastmath=True, cache=True)
def _env(e, rot, x, y, z):
    h, w = e.shape[:2]; u = (-(math.atan2(y, x) + rot) / (2 * math.pi) + 0.5) % 1.0 * w - .5; v = math.acos(min(1.0, max(-1.0, z))) / math.pi * h - .5; i = int(math.floor(u)); j = min(max(int(v), 0), h - 2); f = u - i; g = min(max(v - j, 0.0), 1.0); i0 = i % w; i1 = (i + 1) % w; a = (1 - f) * (1 - g); b = f * (1 - g); c = (1 - f) * g; d = f * g
    return (e[j, i0, 0] * a + e[j, i1, 0] * b + e[j + 1, i0, 0] * c + e[j + 1, i1, 0] * d, e[j, i0, 1] * a + e[j, i1, 1] * b + e[j + 1, i0, 1] * c + e[j + 1, i1, 1] * d, e[j, i0, 2] * a + e[j, i1, 2] * b + e[j + 1, i0, 2] * c + e[j + 1, i1, 2] * d)
@nb.njit(fastmath=True, cache=True)
def _tx(T, x, y):
    n = T.shape[0]; fx = math.floor(x); fy = math.floor(y); u = x - fx; v = y - fy; i = int(fx) % n; j = int(fy) % n; i1 = (i + 1) % n; j1 = (j + 1) % n; a = (1 - u) * (1 - v); b = u * (1 - v); c = (1 - u) * v; d = u * v; return T[j, i, 0] * a + T[j, i1, 0] * b + T[j1, i, 0] * c + T[j1, i1, 0] * d, T[j, i, 1] * a + T[j, i1, 1] * b + T[j1, i, 1] * c + T[j1, i1, 1] * d, T[j, i, 2] * a + T[j, i1, 2] * b + T[j1, i, 2] * c + T[j1, i1, 2] * d
@nb.njit(fastmath=True, cache=True)
def _hull(hb, L, x, y):
    """rough distance to the side of a ship whose half breadths are in hb (stern to bow); below 0 = inside"""
    n = hb.shape[0]; u = (x / L + .5) * (n - 1)
    if u <= 0: return math.hypot(-u / (n - 1) * L, max(0.0, abs(y) - hb[0]))
    if u >= n - 1: return math.hypot((u - n + 1) / (n - 1) * L, abs(y) - hb[n - 1])
    i = int(u); f = u - i; return (abs(y) - (hb[i] * (1 - f) + hb[i + 1] * f)) * .93
@nb.njit(parallel=True, fastmath=True, cache=True)
def _sea(C, D, ray, cam, W, t, T0, T1, T2, e, rot, M, f, px, py, mir, mq, par, sun, suncol, skyavg, deep, shal, ships, hbs, foamk):
    """C picture (changed in place), D distance of what is already there; returns distance of the water"""
    h, w = D.shape; OUT = np.full((h, w), 6e4, np.float32); det, L0, rough, clear, chop, far_h, fleck, glit, mirk = par; nw = W.shape[0]; mh, mw = mir.shape[:2]
    for r in nb.prange(h):
        for c in range(w):
            dx, dy, dz = ray[r, c, 0], ray[r, c, 1], ray[r, c, 2]                  # ray with depth 1 along the view axis
            if dz > -1e-5: continue
            s = (0.0 - cam[2]) / dz; X = Y = Z = 0.0; d0 = D[r, c]
            if s * .55 > d0: continue
            damp = 1.0 / (1.0 + (s / far_h) ** 2)
            for it in range(3):
                X = cam[0] + dx * s; Y = cam[1] + dy * s; ox = oy = 0.0
                for i in range(nw): q = W[i, 0] * X + W[i, 1] * Y - W[i, 2] * t + W[i, 3]; cs = math.cos(q); ox += W[i, 5] * W[i, 6] * cs; oy += W[i, 5] * W[i, 7] * cs
                X0 = X - ox * damp; Y0 = Y - oy * damp; Z = 0.0
                for i in range(nw): Z += W[i, 4] * math.sin(W[i, 0] * X0 + W[i, 1] * Y0 - W[i, 2] * t + W[i, 3])
                Z *= damp; sn = (Z - cam[2]) / dz; s = s + (sn - s) * (.85 if it < 2 else 1.0)
            if s < .05 or s > d0: 
                continue
            X = cam[0] + dx * s; Y = cam[1] + dy * s; gx = gy = 0.0; jac = 1.0
            for i in range(nw):
                q = W[i, 0] * X0 + W[i, 1] * Y0 - W[i, 2] * t + W[i, 3]; cs = math.cos(q); gx += W[i, 4] * W[i, 0] * cs; gy += W[i, 4] * W[i, 1] * cs; jac -= W[i, 5] * (W[i, 0] * W[i, 6] + W[i, 1] * W[i, 7]) * math.sin(q)
            gx *= damp; gy *= damp; ln = math.sqrt(dx * dx + dy * dy + dz * dz); dist = s * ln; fade = 1.0 / (1.0 + (dist / 45.0) ** 1.5); f2 = 1.0 / (1.0 + (dist / 14.0) ** 2); fp = s / f / math.sqrt(max(.02, -dz / ln)); fade /= 1 + (fp * 62.0 * .55) ** 2; f2 /= 1 + (fp * 190.0 * .55) ** 2; f3 = 1 / (1 + (fp * 21.0 * .55) ** 2)   # ripples smaller than a pixel would only sparkle
            a0, a1, a2 = _tx(T0, (X + .55 * t) * 62.0, (Y + .30 * t) * 62.0); b0, b1, b2 = _tx(T1, (X * .83 - Y * .55 - .42 * t) * 190.0, (X * .55 + Y * .83 + .35 * t) * 190.0); c0, c1, c2 = _tx(T0, (Y * .9 + .2 * t) * 21.0, (X * .9 - .35 * t) * 21.0)
            gx += det * (fade * .085 * a0 + f2 * .060 * b0 + .060 * c0 * f3 / (1 + dist / 260.0)); gy += det * (fade * .085 * a1 + f2 * .060 * b1 + .060 * c1 * f3 / (1 + dist / 260.0))
            nl = 1 / math.sqrt(gx * gx + gy * gy + 1); nx, ny, nz = -gx * nl, -gy * nl, nl; vx, vy, vz = dx / ln, dy / ln, dz / ln; cosv = -(vx * nx + vy * ny + vz * nz)
            
            if cosv < .14: k = .14 - cosv * .72 - .04; k = max(k, 0.0); nx -= vx * k; ny -= vy * k; nz -= vz * k; nl = 1 / math.sqrt(nx * nx + ny * ny + nz * nz); nx *= nl; ny *= nl; nz *= nl; cosv = max(.06, -(vx * nx + vy * ny + vz * nz))
            F = .02 + .98 * (1 - cosv) ** 5 * (1 - .35 * min(1.0, dist / 400.0)); rx, ry, rz = vx + 2 * cosv * nx, vy + 2 * cosv * ny, vz + 2 * cosv * nz; hid = min(1.0, max(0.0, (.05 - rz) / .22)); hid = hid * hid * (3 - 2 * hid) * .8; rz = .5 * (rz + math.sqrt(rz * rz + .008)) + .01; rl = 1 / math.sqrt(rx * rx + ry * ry + rz * rz); rx *= rl; ry *= rl; rz *= rl
            s0, s1, s2 = _env(e, rot, rx, ry, rz); far = min(L0, 2.0 + s * .6) if L0 > 0 else 9.0
            qx, qy, qz = X + rx * far - cam[0], Y + ry * far - cam[1], -(Z + rz * far) + 2 * Z - cam[2]; zc = -(qx * M[0, 2] + qy * M[1, 2] + qz * M[2, 2])
            if zc > .2:
                u = (px + (qx * M[0, 0] + qy * M[1, 0] + qz * M[2, 0]) / zc * f) * mq; v = (py - (qx * M[0, 1] + qy * M[1, 1] + qz * M[2, 1]) / zc * f) * mq; ui = int(u); vi = int(v)
                if 0 <= ui < mw - 1 and 0 <= vi < mh - 1:
                    fu, fv = u - ui, v - vi; w0, w1, w2, w3 = (1 - fu) * (1 - fv), fu * (1 - fv), (1 - fu) * fv, fu * fv; al = mir[vi, ui, 3] * w0 + mir[vi, ui + 1, 3] * w1 + mir[vi + 1, ui, 3] * w2 + mir[vi + 1, ui + 1, 3] * w3; al = min(al, 1.0) * mirk; w0 *= mirk; w1 *= mirk; w2 *= mirk; w3 *= mirk
                    s0 = s0 * (1 - al) + mir[vi, ui, 0] * w0 + mir[vi, ui + 1, 0] * w1 + mir[vi + 1, ui, 0] * w2 + mir[vi + 1, ui + 1, 0] * w3; s1 = s1 * (1 - al) + mir[vi, ui, 1] * w0 + mir[vi, ui + 1, 1] * w1 + mir[vi + 1, ui, 1] * w2 + mir[vi + 1, ui + 1, 1] * w3; s2 = s2 * (1 - al) + mir[vi, ui, 2] * w0 + mir[vi, ui + 1, 2] * w1 + mir[vi + 1, ui, 2] * w2 + mir[vi + 1, ui + 1, 2] * w3
            sh = max(0.0, nx * sun[0] + ny * sun[1] + nz * sun[2]); lit = .55 + .45 * nz
            # the body of the water: deep colour, lighter and greener where light shines through a thin crest
            cr = min(1.0, max(0.0, Z * chop + .35 + .6 * (1 - nz))); cr = cr * cr; B = [0.0, 0.0, 0.0]
            for i in range(3): B[i] = (deep[i] * (1 - cr) + shal[i] * cr) * (skyavg[i] * lit + suncol[i] * (.25 + .5 * sh))
            s0 = s0 * (1 - hid) + (B[0] * 1.6 + .10 * skyavg[0]) * hid; s1 = s1 * (1 - hid) + (B[1] * 1.6 + .10 * skyavg[1]) * hid; s2 = s2 * (1 - hid) + (B[2] * 1.6 + .10 * skyavg[2]) * hid   # a ray that leaves downwards meets the next wave, not the sky
            if d0 < 3e4 and clear > 0:
                tr = math.exp(-(d0 - s) * ln * clear); B[0] = B[0] * (1 - tr * .72) + C[r, c, 0] * tr * .72; B[1] = B[1] * (1 - tr * .9) + C[r, c, 1] * tr * .9; B[2] = B[2] * (1 - tr * .9) + C[r, c, 2] * tr * .9
            sp = max(0.0, rx * sun[0] + ry * sun[1] + rz * sun[2]); pw = 900.0 / (1 + dist * rough); g = sp ** pw * glit * (1 + pw * .02)
            o0 = B[0] * (1 - F) + s0 * F + suncol[0] * g; o1 = B[1] * (1 - F) + s1 * F + suncol[1] * g; o2 = B[2] * (1 - F) + s2 * F + suncol[2] * g
            # foam: breaking crests, and the white edge that laps along every hull
            m0, m1, m2 = _tx(T2, (X0 + .10 * t) * 88.0, (Y0 - .06 * t) * 88.0); n0, n1, n2 = _tx(T2, (X0 * .8 + Y0 * .6) * 27.0, (Y0 * .8 - X0 * .6) * 27.0); lace = .5 + .22 * m2 + .18 * n2; fo = max(0.0, (foamk[0] - jac) * foamk[1] + (Z * chop - .5) * foamk[2]) * damp; ao = 1.0
            for q in range(ships.shape[0]):
                cx_, cy_, ca, sa, LL, pwr = ships[q]; lx = (X - cx_) * ca + (Y - cy_) * sa; ly = -(X - cx_) * sa + (Y - cy_) * ca; hd = _hull(hbs[q], LL, lx, ly)
                if hd < 5: lap = .75 + .5 * math.sin(X * 1.3 + t * 2.1 + 1.7 * math.sin(Y * .9 - t * 1.3)); fo += pwr * math.exp(-max(hd, 0.0) / (.28 + .25 * lap)) * lap * max(0.0, 1 - max(hd, 0.0) / (1.5 if LL > 3 else .45)) ** 2; ao *= 1 - .45 * math.exp(-max(hd, 0.0) / .8)
            fo = min(1.0, fo); k = min(1.0, max(0.0, (fo * 1.7 - lace) * 2.6)) * min(1.0, fo * 3); veil = min(.55, fo * .35); k = max(k, veil * .6) * fleck
            fl = .80 * (.9 + .1 * m2); C[r, c, 0] = (o0 * (1 - k) + fl * (skyavg[0] * .95 + suncol[0] * (.3 + .55 * sh)) * k) * ao; C[r, c, 1] = (o1 * (1 - k) + fl * (skyavg[1] * .95 + suncol[1] * (.3 + .55 * sh)) * k) * ao; C[r, c, 2] = (o2 * (1 - k) + fl * (skyavg[2] * .95 + suncol[2] * (.3 + .55 * sh)) * k) * ao; OUT[r, c] = s
    return OUT
def hullmap(n=40, z=0.0):
    sys.modules.setdefault("bpy", None); u = np.linspace(0, 1, n); fw = np.clip((1 - u) / .36, 0, 1); af = np.clip(u / .30, 0, 1); wl = (1 - (1 - fw) ** 2.3) * (1 - (1 - af) ** 2.2); dk = (1 - (1 - fw) ** 3.0) * (0.70 + 0.30 * (1 - (1 - np.clip(u / .22, 0, 1)) ** 2.0)); k = np.clip((z + 0.9) / 2.9, 0, 1); k = k * k * (3 - 2 * k); return 3.8 * (wl * (1 - k) + dk * k)
class Sea:
    def __init__(s, shot, waves, detail=1.0, mirror_far=12.0, rough=.02, clear=.9, chop=1.0, far_h=90.0, fleck=1.0, glitter=0.0, mirk=1.0, soft=0.0, deep=(.010, .024, .030), shallow=(.050, .092, .088), ships=(), hulls=(), foam=(.38, 2.2, .55)):
        s.W = waves; s.env, s.rot, avg = env(shot); h, st, rot, az, el, en = SKYS[shot]; a, e = math.radians(az), math.radians(el); s.sun = np.array([math.cos(a) * math.cos(e), math.sin(a) * math.cos(e), math.sin(e)]); s.suncol = np.array([1.0, .93, .82]) * en / math.pi * 1.25; s.avg = np.array(avg, float); s.par = np.array([detail, mirror_far, rough, clear, chop, far_h, fleck, glitter, mirk]); s.soft = soft; s.deep, s.shal = np.array(deep), np.array(shallow); s.ships = np.array([[x, y, math.cos(math.radians(yw)), math.sin(math.radians(yw)), L, p] for x, y, yw, L, p in ships] or np.zeros((0, 6)), float).reshape(-1, 6); s.h = np.array(list(hulls) or np.zeros((0, 40)), float).reshape(-1, 40); s.foam = np.array(foam, float)
    def draw(s, v, C, D, t, mir):
        mir = np.ascontiguousarray((cv2.GaussianBlur(mir, (0, 0), s.soft * SC) if s.soft else mir).astype(np.float32)); z = _sea(C, D, v.ray, v.c.astype(np.float64), s.W.t, float(t), *TILE, s.env, s.rot, v.M.astype(np.float64), float(v.f), float(v.px), float(v.py), mir, mir.shape[1] / v.w, s.par, s.sun, s.suncol, s.avg, s.deep, s.shal, s.ships, s.h, s.foam); k = z < 5e4; defringe(C, ~k & (D < 5e4), k); D[k] = z[k]; return k
# ---------------------------------------------------------------- putting layers together
def defringe(C, front, new):
    """things in front were cut out against the sky, so their rim is pale: give the rim the colour of the thing itself, softened into what is now behind it"""
    K3 = np.ones((3, 3), np.uint8); n = new.astype(np.uint8); rim = front & (cv2.dilate(n, K3) > 0)
    if not rim.any(): return
    ys, xs = np.nonzero(rim); y0, y1, x0, x1 = max(0, ys.min() - 4), ys.max() + 5, max(0, xs.min() - 4), xs.max() + 5; q = (slice(y0, y1), slice(x0, x1)); c = C[q]; r = rim[q]; g = lambda m: (cv2.blur(c * m[..., None], (5, 5)), cv2.blur(m, (5, 5))[..., None]); fi, wi = g((front[q] & ~r).astype(np.float32)); fn, wn = g(new[q].astype(np.float32)); ok = r & (wi[..., 0] > .1) & (wn[..., 0] > .03)
    c[ok] = (.68 * fi / np.maximum(wi, 1e-4) + .32 * fn / np.maximum(wn, 1e-4))[ok]
def over(C, D, rgb, a, z, soft=None):
    """premultiplied layer with its own distance over the picture"""
    vis = (z < D) | (D > 5e4); al = a * vis; front = (D < 5e4) & ~vis & (a > .5); C *= (1 - al[..., None]); C += rgb * vis[..., None]; D[:] = np.where(al > .5, z, D); defringe(C, front, al > .5)
class Ship:
    """a moving see-through layer: people can stand on it; draw() warps everything at once"""
    def __init__(s, path): s.p = place(path)
    def start(s, zoom=1.0, cx=.5, cy=.5, pad=0): v = s.v = s.p.view(zoom, cx, cy, pad); s.C = (v.sun + v.sky).astype(np.float32).copy(); s.a = np.clip(v.alpha, 0, 1).copy(); s.D = np.where(s.a > .4, v.z, 6e4).astype(np.float32); return s
    def shift(s, A): A = A.copy(); A[:, 2] -= A[:, :2] @ np.array(s.v.pad, float); return A
    def draw(s, C, D, A):
        v = s.v; sz = C.shape[1::-1]; A = s.shift(A); rgba = move(np.dstack([s.C, s.a]), A, sz); z = move(np.where(s.D > 5e4, 6e4, s.D), A, sz, cv2.BORDER_REPLICATE, True); over(C, D, np.maximum(rgba[..., :3], 0), np.clip(rgba[..., 3], 0, 1), z)
def mirror_mix(bg, ship=None, Am=None):
    """the picture in still water: place plus moved ship, half size, with alpha for 'sky here'"""
    m = bg.mir.copy()
    if ship is not None:
        B = ship.shift(Am); B[:, 2] /= 2; q = np.maximum(cv2.warpAffine(ship.v.mir, B, (m.shape[1], m.shape[0]), flags=cv2.INTER_LINEAR), 0); a = np.clip(q[..., 3:], 0, 1); m[..., :3] = m[..., :3] * (1 - a) + q[..., :3]; m[..., 3:] = m[..., 3:] * (1 - a) + a
    return m
# ---------------------------------------------------------------- people on a see-through layer or on the picture
class Person(E.Card):
    def put(s, C, D, a=None, sun=(1.5, 1.4, 1.25), amb=(.75, .80, .88)):
        """like Card.draw, and keeps the alpha of a moving layer up to date"""
        if a is None: return s.draw(C, D, sun, amb)
        one = np.zeros(C.shape, np.float32); d2 = D.copy(); im = s.im; s.im = np.dstack([np.repeat(im[..., 3:], 3, 2), im[..., 3]]); k = (s.fire, s.dust, s.emit); s.fire = s.dust = 0; s.emit = 0; s.draw(one, d2, (0, 0, 0), (1, 1, 1)); m = np.clip(one.max(-1) / .62, 0, 1); s.im = im; s.fire, s.dust, s.emit = k; s.draw(C, D, sun, amb); a[:] = np.maximum(a, m)
# ---------------------------------------------------------------- soft things: spray, mist, smoke puffs
_PUF = None
def puffs():
    global _PUF
    if _PUF is None:
        _PUF = []; r = np.linspace(-1, 1, 128); x, y = np.meshgrid(r, r); R = np.hypot(x, y)
        for i in range(8): n = fbm(x * 2.1 + i * 9.7, y * 2.1 + i * 3.3, 5, 11 + i); q = fbm(x * 1.3 + 40 + i * 5, y * 1.3, 4, 30 + i); _PUF.append((np.clip((1 - R) * 1.5 + (n - .5) * 1.8 - .25, 0, 1) ** 1.3 * np.clip((1 - R) * 4, 0, 1), .72 + .5 * q - .22 * y))
    return _PUF
def puff(v, C, p, size, col, op, i=0, soft=.6, turn=0.0):
    """one soft cloud at world point p, size in metres"""
    x, y, d = v.proj(np.array(p, float))
    if d < .4: return
    w = int(size * v.f / d) + 2
    if w < 3 or x < -w or y < -w or x > v.w + w or y > v.h + w: return
    w = min(w, 2600); a, l = puffs()[i % 8]; A = cv2.getRotationMatrix2D((64, 64), turn, w / 128); A[:, 2] += (w / 2 - 64,) * 2; a = cv2.warpAffine(a.astype(np.float32), A, (w, w)) * op; l = cv2.warpAffine(l.astype(np.float32), A, (w, w)); E.blend(C, v._D, np.dstack([a * l * c for c in col]), a, int(x - w / 2), int(y - w / 2), float(d), soft)
def drops(v, C, pts, vel, size, col, op, D):
    """small bright water drops with a short motion tail; pts, vel (n, 3)"""
    x, y, d = v.proj(pts); x2, y2, _ = v.proj(pts - vel * .018); m = np.zeros((v.h, v.w), np.uint8)
    for i in range(len(pts)):
        xi, yi = int(x[i]), int(y[i])
        if d[i] < .3 or not (0 <= xi < v.w and 0 <= yi < v.h) or D[yi, xi] < d[i] - .2: continue
        r = size[i] * v.f / d[i]; cv2.line(m, (int(x[i] * 8), int(y[i] * 8)), (int(x2[i] * 8), int(y2[i] * 8)), int(255 * op[i] * min(1.0, r)), max(1, int(round(r))), cv2.LINE_AA, 3)
    m = m.astype(np.float32)[..., None] / 255; C *= (1 - m); C += m * A3(*col)
def rain(v, C, t, n=700, k=.30, lean=.16, col=(.62, .68, .74), seed=5):
    """thin slanting rain in three depths"""
    r = np.random.default_rng(seed); m = np.zeros((v.h, v.w), np.uint8)
    for i in range(n): z = 1 + 2 * r.random(); ln = 62 * SC / z; sp = 2600 * SC / z; x = r.random() * v.w * 1.3; y = (r.random() * v.h * 1.2 + sp * t) % (v.h * 1.2) - .1 * v.h; x = (x - lean * y) % (v.w * 1.2) - .1 * v.w; cv2.line(m, (int(x * 8), int(y * 8)), (int((x + lean * ln) * 8), int((y - ln) * 8)), int(200 / z), 1, cv2.LINE_AA, 3)
    m = cv2.GaussianBlur(m, (0, 0), .6).astype(np.float32)[..., None] / 255 * k; return C * (1 - m) + A3(*col) * m
def fog(v, C, D, col, near, far, amount=1.0, low=None):
    """haze by distance; low = (height m, strength): thicker near the water"""
    k = 1 - np.exp(-np.clip(D - near, 0, None) / far)
    if low: z = v.c[2] + v.ray[..., 2] * np.minimum(D, 4000); k = np.maximum(k, low[1] * np.exp(-np.clip(z, 0, None) / low[0]) * (1 - np.exp(-np.clip(D - near, 0, None) / (far * .35))))
    e = np.clip(v.ray[..., 2] / np.hypot(v.ray[..., 0], v.ray[..., 1]), 0, None); k = np.where(D > 3e4, k * np.exp(-e * 7.0), k)                     # the sky only mists over near the horizon
    k = (k * amount)[..., None].astype(np.float32); return C * (1 - k) + A3(*col) * k
