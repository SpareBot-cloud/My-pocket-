# Flame and smoke clips of the escape fire Short: small 3D gas solver (taichi on the CPU for the moving, FFT for the pressure), looked at from the side.
# usage: <python with taichi, scipy, opencv> esc_flame.py <wall|low|smoke> <out.npy> [seconds] [seed]      clip = float16 [frame, height, width, 4] = light r g b (HDR, linear) + cover, 30 a second, loops
#        smoke: channels = sun light, sky light, glow from below, cover
import sys, math, time
import numpy as np, taichi as ti
from scipy import fft as F
from scipy.ndimage import gaussian_filter
ti.init(arch=ti.cpu, cpu_max_num_threads=4, default_fp=ti.f32, log_level=ti.ERROR)
KIND = sys.argv[1]; OUT = sys.argv[2]; SEC = float(sys.argv[3]) if len(sys.argv) > 3 else 3.0; SEED = int(sys.argv[4]) if len(sys.argv) > 4 else 0
P = dict(wall=dict(n=(144, 56, 320), h=0.030, buoy=17.0, cool=1.05, conf=0.45, src=0.34, warm=1.6, sub=2, seed=3),
         low=dict(n=(192, 40, 144), h=0.016, buoy=9.0, cool=2.1, conf=0.35, src=0.30, warm=1.2, sub=2, seed=5),
         smoke=dict(n=(176, 112, 256), h=0.22, buoy=5.0, cool=0.10, conf=0.35, src=0.33, warm=7.0, sub=1, seed=9))[KIND]
n = P["n"]; h = P["h"]; dt = 1 / 30 / P["sub"]; SEED += P["seed"]
V = ti.Vector.field(3, ti.f32, n); V2 = ti.Vector.field(3, ti.f32, n); S = ti.Vector.field(2, ti.f32, n); S2 = ti.Vector.field(2, ti.f32, n)   # S = heat, soot
@ti.func
def lerp3(f, p):
    """trilinear, wraps round in x and y, stops at top and bottom"""
    p[2] = ti.math.clamp(p[2], 0.0, n[2] - 1.001); b = ti.floor(p, ti.i32); w = p - b; r = f[0, 0, 0] * 0.0
    for o in ti.static(ti.ndrange(2, 2, 2)):
        q = b + ti.Vector([o[0], o[1], o[2]]); k = (w[0] if o[0] else 1 - w[0]) * (w[1] if o[1] else 1 - w[1]) * (w[2] if o[2] else 1 - w[2]); r += f[q[0] % n[0], q[1] % n[1], ti.min(q[2], n[2] - 1)] * k
    return r
@ti.kernel
def advect(k: ti.f32):
    for I in ti.grouped(V):
        p = I.cast(ti.f32) - 0.5 * k * V[I]; p = I.cast(ti.f32) - k * lerp3(V, p); V2[I] = lerp3(V, p); S2[I] = lerp3(S, p)
@ti.kernel
def sharpen(k: ti.f32):
    """second half of MacCormack for heat and soot: keeps the thin flame sheets crisp"""
    for I in ti.grouped(V):
        p = I.cast(ti.f32) + k * V[I]; back = lerp3(S2, p); c = S2[I] + 0.5 * (S[I] - back); q = I.cast(ti.f32) - k * V[I]; q[2] = ti.math.clamp(q[2], 0.0, n[2] - 1.001); b = ti.floor(q, ti.i32); lo = ti.Vector([1e9, 1e9]); hi = -lo
        for o in ti.static(ti.ndrange(2, 2, 2)): v = S[(b[0] + o[0]) % n[0], (b[1] + o[1]) % n[1], ti.min(b[2] + o[2], n[2] - 1)]; lo = ti.min(lo, v); hi = ti.max(hi, v)
        SH[I] = ti.math.clamp(c, lo, hi)
SH = ti.Vector.field(2, ti.f32, n)
@ti.kernel
def force(buoy: ti.f32, conf: ti.f32, d: ti.f32, hh: ti.f32):
    for i, j, k in V:
        a, b = (i + 1) % n[0], (i - 1) % n[0]; c, e = (j + 1) % n[1], (j - 1) % n[1]; u, l = ti.min(k + 1, n[2] - 1), ti.max(k - 1, 0)
        W[i, j, k] = 0.5 * ti.Vector([V2[i, c, k][2] - V2[i, e, k][2] - V2[i, j, u][1] + V2[i, j, l][1], V2[i, j, u][0] - V2[i, j, l][0] - V2[a, j, k][2] + V2[b, j, k][2], V2[a, j, k][1] - V2[b, j, k][1] - V2[i, c, k][0] + V2[i, e, k][0]])
    for i, j, k in V:
        a, b = (i + 1) % n[0], (i - 1) % n[0]; c, e = (j + 1) % n[1], (j - 1) % n[1]; u, l = ti.min(k + 1, n[2] - 1), ti.max(k - 1, 0)
        g = ti.Vector([W[a, j, k].norm() - W[b, j, k].norm(), W[i, c, k].norm() - W[i, e, k].norm(), W[i, j, u].norm() - W[i, j, l].norm()]); g /= g.norm() + 1e-5
        V2[i, j, k] += conf * g.cross(W[i, j, k]) * d * 30.0 * 0.5; V2[i, j, k][2] += d * buoy * ti.min(SH[i, j, k][0], 1.5)
W = ti.Vector.field(3, ti.f32, n)
kx, ky, kz = (2 * np.pi * F.fftfreq(n[0])).astype(np.float32), (2 * np.pi * F.fftfreq(n[1])).astype(np.float32), (2 * np.pi * F.rfftfreq(n[2])).astype(np.float32); KX, KY, KZ = np.meshgrid(kx, ky, kz, indexing="ij"); K2 = KX ** 2 + KY ** 2 + KZ ** 2; K2[0, 0, 0] = 1
def project(v, div=None):
    q = [F.rfftn(v[..., i], workers=4) for i in range(3)]; d = (KX * q[0] + KY * q[1] + KZ * q[2])
    if div is not None: d = d + 1j * F.rfftn(div, workers=4)        # hot gas swells
    d = d / K2
    for i, k in enumerate((KX, KY, KZ)): v[..., i] = F.irfftn(q[i] - k * d, s=n, workers=4)
    return v
X, Y = np.meshgrid((np.arange(n[0]) + 0.5) / n[0] - 0.5, (np.arange(n[1]) + 0.5) / n[1] - 0.5, indexing="ij"); Z = np.arange(n[2], dtype=np.float32)
NT = int((P["warm"] + SEC + 1.0) * 30 * P["sub"]) + 8
def tnoise(s, tl, seed): r = np.random.default_rng(seed); L = max(4, int(NT / tl)); a = gaussian_filter(r.standard_normal((L, n[0], n[1])).astype(np.float32), (0.8, s, s), mode="wrap"); return a / a.std()
N1, N2 = tnoise(n[0] / 22, 5 * P["sub"], 11 + SEED), tnoise(n[0] / 60, 2.5 * P["sub"], 112 + SEED)
def at(N, i, tl): u = i / tl; a = int(u) % len(N); w = u - int(u); return N[a] * (1 - w) + N[(a + 1) % len(N)] * w
foot = np.clip((P["src"] - np.hypot(X, Y * (n[1] / n[0]) * 1.5)) / 0.07, 0, 1) if KIND != "low" else np.clip((0.40 - np.abs(X)) / 0.08, 0, 1) * np.clip((0.26 - np.abs(Y)) / 0.1, 0, 1)
top = np.clip((n[2] - Z) / (0.10 * n[2]), 0, 1).astype(np.float32); edge = np.clip((0.5 - np.abs(X)) / 0.06, 0, 1)[..., None].astype(np.float32); clips = []; t0 = time.time(); nz0 = 6 if KIND != "smoke" else 10
E0 = None
for i in range(int((P["warm"] + SEC + 0.8) * 30 * P["sub"])):
    a = at(N1, i, 5 * P["sub"]); b = at(N2, i, 2.5 * P["sub"]); s = np.clip(0.75 + 0.45 * a + 0.28 * b, 0, 1.6) * foot
    advect(dt / h); sharpen(dt / h); s_ = SH.to_numpy(); s_[:, :, :nz0, 0] = np.maximum(s_[:, :, :nz0, 0], (s[..., None] * np.linspace(1, .7, nz0))); s_[:, :, :nz0, 1] = np.maximum(s_[:, :, :nz0, 1], s[..., None] * (1.0 if KIND == "smoke" else 0.25))
    T = s_[..., 0]; T2 = np.maximum(0, T - dt * P["cool"] * (0.35 + 0.9 * T ** 2 if KIND != "smoke" else T)); s_[..., 1] = s_[..., 1] * math.exp(-dt * (0.9 if KIND != "smoke" else 0.05)) + np.clip(T - T2, 0, 1) * (0.55 if KIND != "smoke" else 0); s_[..., 0] = T2 * top * edge; s_[..., 1] *= top * edge; SH.from_numpy(s_)
    force(P["buoy"], P["conf"], dt, h); v = V2.to_numpy(); v[:, :, :2] *= 0.3; v[:, :, -12:] *= np.linspace(1, 0.5, 12)[None, None, :, None]; v *= (1 - 0.15 * (1 - edge))[..., None]
    v = project(v, (0.10 if KIND != "smoke" else 0.02) * np.clip(T, 0, 1.2) * (T > 0.25)); np.clip(v, -14, 14, out=v); V.from_numpy(v.astype(np.float32)); S.from_numpy(s_)
    if i % P["sub"] == 0 and i / 30 / P["sub"] >= P["warm"]:
        T, D = s_[..., 0], s_[..., 1]
        if KIND == "smoke":
            # light from the sun (upper right, a little in front) and from the sky, marched through the cloud
            k = D * 0.34; sh = np.zeros_like(k); acc = np.zeros(n[:2] , np.float32)
            for z in range(n[2] - 1, -1, -1): acc = np.roll(acc, (-1, 0), (0, 1)) + k[:, :, z]; sh[:, :, z] = np.exp(-acc * 0.55)
            sky = np.exp(-np.cumsum(k[:, :, ::-1], 2)[:, :, ::-1] * 0.16); glow = np.exp(-np.cumsum(k, 2) * 0.10) * np.exp(-Z / (0.20 * n[2])); tr = np.exp(-np.cumsum(k, 1)); pre = np.concatenate([np.ones_like(tr[:, :1]), tr[:, :-1]], 1); al = pre * (1 - np.exp(-k)); im = np.stack([(al * sh).sum(1), (al * sky).sum(1), (al * glow).sum(1), 1 - tr[:, -1]], -1)
        else:
            q = np.clip(T, 0, 1.5); on = np.clip((q - 0.10) / 0.12, 0, 1); em = np.stack([q ** 1.0 * 5.2, q ** 2.0 * 2.55, q ** 4.0 * 0.85], -1) * on[..., None]; k = D * 0.10 + q * 0.16 * on; tr = np.exp(-np.cumsum(k, 1)); pre = np.concatenate([np.ones_like(tr[:, :1]), tr[:, :-1]], 1); im = np.concatenate([(em * pre[..., None]).sum(1) * 0.30, (1 - tr[:, -1])[..., None]], -1)
        clips.append(im.transpose(1, 0, 2)[::-1].astype(np.float32))
    if i % 60 == 0: print(i, round(time.time() - t0, 1), "T", round(float(T.max()), 2), "v", round(float(np.abs(v).max()), 2), flush=True)
c = np.stack(clips); N = int(SEC * 30); X_ = min(20, len(c) - N)
for j in range(X_): w = (j + 1) / (X_ + 1); c[j] = c[j] * w + c[N + j] * (1 - w)            # the end flows into the start
np.save(OUT, c[:N].astype(np.float16)); print("CLIP", c[:N].shape, "max", c[:N].max((0, 1, 2)))
