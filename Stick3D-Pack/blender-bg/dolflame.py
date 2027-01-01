# Fire and smoke out of the tenement window (S6): own small 3D gas solver in numpy (advection, pressure by FFT, vorticity, buoyancy) + ray-marched picture of it seen from the scene camera.
# usage: python dolflame.py ~/.cache/dol/flame2 0.045  (~15 min)     makes one npz per 1/30 s; frame i = time T0 + i / 30. Window opening x -0.95..0.95, z 9.95..11.70 in the wall y = 0; the lot is at y < 0.
import sys, os, math
import numpy as np
from scipy import fft
from scipy.ndimage import map_coordinates, gaussian_filter
LO, HI = np.array([-3.4, -3.6, 9.0], np.float32), np.array([5.0, 0.0, 20.5], np.float32); T0, T1, BURST = 11.0, 17.0, 15.50; DT = 1 / 30
def sim(out, h=0.05):
    os.makedirs(out, exist_ok=True); n = np.round((HI - LO) / h).astype(int); X, Y, Z = (np.arange(k, dtype=np.float32) for k in n); xs, zs = LO[0] + (X + 0.5) * h, LO[2] + (Z + 0.5) * h; idx = np.stack(np.meshgrid(X, Y, Z, indexing="ij")).astype(np.float32)
    vel = np.zeros((3, *n), np.float32); T = np.zeros(tuple(n), np.float32); D = np.zeros(tuple(n), np.float32); rs = np.random.RandomState(3)
    ev = lambda k, N, s: 2 - 2 * np.cos(np.pi * (k + s) / N); L = (ev(X, n[0], 1.0)[:, None, None] + ev(Y, n[1], 0.5)[None, :, None] + ev(Z, n[2], 1.0)[None, None, :]).astype(np.float32)
    f1 = lambda a: fft.dst(fft.dct(fft.dst(a, 2, axis=0, workers=4), 4, axis=1, workers=4), 2, axis=2, workers=4); f2 = lambda a: fft.idst(fft.idct(fft.idst(a, 2, axis=2, workers=4), 4, axis=1, workers=4), 2, axis=0, workers=4)
    grad = lambda a, ax: np.gradient(a, axis=ax).astype(np.float32)
    win = (np.clip((0.93 - np.abs(xs)) / 0.12, 0, 1)[:, None] * np.clip((zs - 9.95) / 0.08, 0, 1)[None, :] * np.clip((11.70 - zs) / 0.12, 0, 1)[None, :]).astype(np.float32); hi = np.clip((zs - 10.7) / 0.5, 0, 1)[None, :]
    nz = np.stack([gaussian_filter(rs.rand(64, len(X), len(Z)).astype(np.float32), (2.2, s, s), mode="wrap") for s in (2.2, 5.0)]); nz = (nz - nz.mean((1, 2, 3), keepdims=True)) / nz.std((1, 2, 3), keepdims=True)
    for i in range(int(round((T1 - T0) / DT))):
        t = T0 + i * DT; q = i % 64; a = 0.55 * nz[0, q] + 0.75 * nz[1, q]; b = max(0.0, min(1.0, (t - BURST) / 0.07)); surge = 1 + 1.3 * math.exp(-max(0, t - BURST) / 0.22) if b else 0
        vy = -(1.9 * hi * (1 - b) + b * 2.6 * surge * (1 + 0.35 * a)) * win; heat = b * np.clip(0.95 + 0.55 * a, 0, 1.6) * win; smk = np.clip(0.55 + 0.5 * a, 0, 1.5) * win * (hi * (1 - b) * 4.0 + 1.0 * b + 1.8 * b * hi)
        for j in range(1, 4): vel[1, :, -j] = np.where(win > 0.05, vy, vel[1, :, -j]); vel[2, :, -j] += win * b * 0.6; T[:, -j] = np.maximum(T[:, -j], heat); D[:, -j] = np.maximum(D[:, -j], smk)
        vel[1, :, -1] = np.where(win > 0.05, vel[1, :, -1], 0); vel[2] += DT * (11.0 * T + 3.6 * np.minimum(D, 1.3)); vel[0] += DT * 0.16 * np.clip((zs - 11.5) / 4, 0, 1)[None, None, :]
        w = np.stack([grad(vel[2], 1) - grad(vel[1], 2), grad(vel[0], 2) - grad(vel[2], 0), grad(vel[1], 0) - grad(vel[0], 1)]); m = np.sqrt((w ** 2).sum(0)) + 1e-5; g = np.stack([grad(m, k) for k in range(3)]); g /= np.sqrt((g ** 2).sum(0)) + 1e-5; vel += 0.28 * np.stack([g[1] * w[2] - g[2] * w[1], g[2] * w[0] - g[0] * w[2], g[0] * w[1] - g[1] * w[0]])   # vorticity confinement: keeps the curls
        div = grad(vel[0], 0) + grad(vel[1], 1) + grad(vel[2], 2) - 0.10 * np.minimum(T, 1.2); p = f2(f1(-div) / L); vel -= np.stack([grad(p, k) for k in range(3)]); vel[1, :, -1] = np.where(win > 0.05, vy, 0); np.clip(vel, -9, 9, out=vel)
        back = idx - vel * (DT / h); mc = lambda a, o=1: map_coordinates(a, back, order=o, mode="constant" if o == 1 else "nearest", prefilter=False); vel = np.stack([map_coordinates(vel[k], back, order=1, mode="nearest") for k in range(3)]); T2, D = mc(T), mc(D); T = np.maximum(0, T2 * math.exp(-DT * 1.0) - DT * 1.25); D += np.clip(T2 - T, 0, 1) * 0.9 * (T < 0.6); D *= math.exp(-DT * 0.10)
        np.savez(f"{out}/f{i:03d}.npz", T=T.astype(np.float16), D=D.astype(np.float16)); print(i, round(t, 2), "T", round(float(T.max()), 2), "D", round(float(D.max()), 2), "v", round(float(np.abs(vel).max()), 1), flush=True) if i % 10 == 0 else None
_C = {}
def _load(d, i):
    if i not in _C:
        z = np.load(f"{d}/f{i:03d}.npz"); T, D = z["T"].astype(np.float32), z["D"].astype(np.float32); h = (HI[2] - LO[2]) / T.shape[2]; ramp = lambda n, a, b: np.clip(np.minimum((np.arange(n) + 0.5) * h / a if a else 1e9, (n - np.arange(n) - 0.5) * h / b if b else 1e9), 0, 1).astype(np.float32); D = D * ramp(D.shape[0], 1.2, 1.4)[:, None, None] * ramp(D.shape[1], 0.7, 0)[None, :, None] * ramp(D.shape[2], 0, 2.5)[None, None, :]; up = np.exp(-np.cumsum((D * 2.6 * h)[:, :, ::-1], axis=2)[:, :, ::-1]); fr = np.exp(-np.cumsum(D * 2.6 * h, axis=1)); glow = gaussian_filter(T, 0.32 / h); _C.clear(); _C[i] = (T, D, gaussian_filter(0.62 * up + 0.38 * fr, 1.0), glow, h)
    return _C[i]
def view(d, t, M, tanx, w, hpx, steps=110):
    """premultiplied linear RGBA picture (rows from the bottom) of the gas at time t for a camera with 4x4 matrix M, half-width tangent tanx"""
    T, D, lit, glow, h = _load(d, max(0, min(int(round((T1 - T0) / DT)) - 1, int(round((t - T0) / DT))))); M = np.array(M, np.float32); x = (np.arange(w, dtype=np.float32) + 0.5) / w * 2 - 1; y = ((np.arange(hpx, dtype=np.float32) + 0.5) / hpx * 2 - 1) * hpx / w; gx, gy = np.meshgrid(x * tanx, y * tanx); dr = np.stack([gx, gy, -np.ones_like(gx)], -1) @ M[:3, :3].T; o = M[:3, 3]
    with np.errstate(divide="ignore", invalid="ignore"): a, b = (LO - o) / dr, (HI - o) / dr
    n, f = np.nanmax(np.minimum(a, b), -1), np.nanmin(np.maximum(a, b), -1); hit = np.argwhere(f > np.maximum(n, 0)); out = np.zeros((hpx, w, 4), np.float32)
    if not len(hit): return out
    iy, ix = hit.T; r, n, f = dr[iy, ix], n[iy, ix], f[iy, ix]; ln = np.linalg.norm(r, axis=-1); ds = (f - n) * ln / steps; tr = np.ones(len(hit), np.float32); col = np.zeros((len(hit), 3), np.float32); rs = np.random.RandomState(1).rand(len(hit)).astype(np.float32)
    for k in range(steps):
        p = (o + r * (n + (f - n) * (k + rs) / steps)[:, None] - LO) / h - 0.5; s = lambda g: map_coordinates(g, p.T, order=1, mode="constant"); dd, tt = s(D), s(T); on = (dd > 0.004) | (tt > 0.01)
        if not on.any(): continue
        ll, gl = s(lit), s(glow); sig = dd * 5.5 * (1 - 0.65 * np.clip(tt * 1.4, 0, 1)); al = 1 - np.exp(-sig * ds); c = (np.array([0.115, 0.118, 0.125], np.float32) * (0.16 + 1.15 * ll)[:, None]) + np.array([1.0, 0.30, 0.055], np.float32) * (gl * 0.85)[:, None]; q = np.clip(tt, 0, 1.6); em = np.stack([4.6 * q ** 1.25, 1.75 * q ** 2.1, 0.42 * q ** 3.8], -1) * 2.6
        col += tr[:, None] * (c * al[:, None] + em * ds[:, None]); tr *= 1 - al
    out[iy, ix, :3] = col; out[iy, ix, 3] = 1 - tr; return out
if __name__ == "__main__": sim(sys.argv[1], float(sys.argv[2]) if len(sys.argv) > 2 else 0.05)
