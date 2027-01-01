#!/usr/bin/env python3
"""usage: <bpy python with numpy, pillow, opencv> air_post.py <seq dir> [shot ...]     frames of blender-bg/airshots.py -> engine/public/airfx/seq/<shot>/fNNNN.jpg (30 a second, 1080x1920)
       air_post.py --stills <png dir> <out dir>                                       same film look for single pictures
Laid over the Blender pictures from their distance picture (npz): drifting morning mist over the empty field (shots 1 and 10, as asked in the plan), a little distance haze outdoors,
the glow of the golden airport and of its pop (shot 1), then bloom, corner lens blur and the colour grade (still_fx.py). Shots rendered below 30 fps: frames in between are a time-weighted blend."""
import sys, os, re, glob, shutil, json, tempfile, math
import numpy as np, cv2
from PIL import Image
from multiprocessing import Pool
here = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, here)
import still_fx
W, H = 1080, 1920; FAR = 2900.0
PLAN = {m[1]: (float(m[2]), float(m[3])) for m in re.finditer(r'"(S\w+)": \(([\d.]+), ([\d.]+), "', open(os.path.join(here, "../blender-bg/airshots.py")).read())}
BLOOM = {"S1": 0.22, "S2": 0.20, "S5": 0.35, "S11": 0.20}; FX = lambda n: {"mood": "day", "bloom": BLOOM.get(n, 0.12), "radial": 0.004}
# mist: base = thin haze everywhere, low = density of the layer on the ground, top = its height (m), size = size of the drifting patches (m), sky = how much of it lies over the sky at the horizon
MIST = {"S1": dict(base=1 / 1500, low=1 / 110, top=1.6, size=42, col=(0.93, 0.94, 0.93)), "S10": dict(base=1 / 1500, low=1 / 38, top=2.2, size=24, col=(0.92, 0.94, 0.95)), "S12": dict(base=1 / 2600, low=1 / 420, top=2.0, size=30, col=(0.90, 0.93, 0.95)),
        "S6": dict(base=1 / 1600, low=0, top=3, size=30, col=(0.86, 0.91, 0.97)), "S8b": dict(base=1 / 2400, low=0, top=8, size=60, col=(0.84, 0.91, 0.98)), "S9": dict(base=1 / 900, low=0, top=3, size=30, col=(0.95, 0.92, 0.86))}
_R = np.random.default_rng(7).random((256, 256)).astype(np.float32); sm = lambda v: (lambda t: t * t * (3 - 2 * t))(np.clip(v, 0.0, 1.0))
def vn(x, y, s=0): return cv2.remap(_R, np.mod(x + s * 37.3, 256).astype(np.float32), np.mod(y + s * 61.7, 256).astype(np.float32), cv2.INTER_LINEAR, borderMode=cv2.BORDER_WRAP)
def fbm(x, y, s, o=4):
    r, w, t = 0.0, 1.0, 0.0
    for k in range(o): r = r + w * vn(x, y, s + k); t += w; w *= 0.5; x, y = 2.03 * (0.8 * x - 0.6 * y), 2.03 * (0.6 * x + 0.8 * y)
    return r / t
def mist(a, z, M, lens, P, t):
    """fog summed along coarse view rays, looked up at every pixel's own distance, so it lies behind near grass and in front of far trees"""
    sc, n, far, pw = 12, 30, 900.0, 2.0; f = lens / 36.0 * W; x, y = np.meshgrid((np.arange(W // sc) + 0.5) * sc, (np.arange(H // sc) + 0.5) * sc); d = np.stack([(x - W / 2) / f, -(y - H / 2) / f, -np.ones_like(x)], -1); d = d @ M[:3, :3].T; c = M[:3, 3]; e = ((np.arange(n + 1) / n) ** pw) * far; tau = [np.zeros(d.shape[:2])]
    for i in range(n):
        p = c + d * (e[i] + e[i + 1]) / 2; h = np.maximum(p[..., 2], 0); S = P["size"]; q = sm((fbm(p[..., 0] / S + t * 0.10, p[..., 1] / S + h / (S * 0.3), 3) - 0.30) / 0.42) if P["low"] else 0; tau.append(tau[-1] + (P["base"] * np.exp(-h / 90.0) + P["low"] * np.exp(-h / P["top"]) * q) * (e[i + 1] - e[i]))
    T = np.stack([cv2.resize(np.exp(-q).astype(np.float32), (W, H), interpolation=cv2.INTER_LINEAR) for q in tau]); u = np.clip((np.minimum(z, far - 1) / far) ** (1 / pw) * n, 0, n - 1e-3); k = u.astype(np.int32); w = (u - k)[None]; T = np.take_along_axis(T, k[None], 0)[0] * (1 - w[0]) + np.take_along_axis(T, k[None] + 1, 0)[0] * w[0]
    return a * T[..., None] + np.array(P["col"], np.float32) * (1 - T[..., None])
def glow(a, z, M, lens, g):
    x, y, zz, r, k = g
    if k <= 0.01: return a
    q = (np.array([x, y, zz]) - M[:3, 3]) @ M[:3, :3]; f = lens / 36.0 * W; u, v, R = W / 2 + q[0] / -q[2] * f, H / 2 - q[1] / -q[2] * f, r / -q[2] * f; Y, X = np.mgrid[0:H, 0:W]; d2 = ((X - u) ** 2 + ((Y - v) * 1.15) ** 2) / (R * R); L = (np.exp(-d2 * 1.6) * 0.55 + np.exp(-d2 * 0.35) * 0.20) * min(k, 2.6); return 1 - (1 - np.clip(a, 0, 1)) * np.exp(-L[..., None] * np.array([1.0, 0.96, 0.86], np.float32))
def soft(src, name, dst):
    """Blender picture + its distance -> 1080x1920 with mist and glow"""
    n = name.split("_")[0]; t = float(re.findall(r"_(\d+\.\d+)", name)[0]); a = np.asarray(Image.open(f"{src}/{name}").convert("RGB"), np.float32) / 255
    if a.shape[0] != H: a = np.clip(cv2.resize(a, (W, H), interpolation=cv2.INTER_LANCZOS4), 0, 1)
    f = f"{src}/{name[:-4]}.npz"
    if os.path.exists(f) and (n in MIST or n == "S1"):
        d = np.load(f); z = d["z"].astype(np.float32); z = z[..., 0] if z.ndim == 3 else z; z = np.nan_to_num(z, posinf=FAR, nan=FAR); z = cv2.resize(z, (W, H), interpolation=cv2.INTER_LINEAR); M, lens = d["M"], float(d["lens"])
        if n in MIST: a = mist(a, z, M, lens, MIST[n], t)
        if "glow" in d.files: a = glow(a, z, M, lens, d["glow"])
    Image.fromarray((np.clip(a, 0, 1) * 255 + 0.5).astype(np.uint8)).save(dst, compress_level=1)
def fx(job):
    src, out, fs, names = job; cv2.setNumThreads(1)
    with tempfile.TemporaryDirectory() as g:
        for f in fs: soft(src, f, f"{g}/{f}")
        cfg = g + "/c.json"; json.dump({"src": g, "out": out, "files": {o: {**FX(f.split("_")[0]), "in": f} for f, o in zip(fs, names)}}, open(cfg, "w")); still_fx.main(cfg)
if __name__ == "__main__":
    if sys.argv[1] == "--stills":
        fs = sorted(os.path.basename(f) for f in glob.glob(sys.argv[2] + "/S*.png")); os.makedirs(sys.argv[3], exist_ok=True)
        with Pool(4) as p: p.map(fx, [(sys.argv[2], sys.argv[3], fs[k::4], [f[:-4] + ".jpg" for f in fs[k::4]]) for k in range(4) if fs[k::4]])
        sys.exit()
    src = os.path.abspath(sys.argv[1]); pub = os.path.join(here, "..", "engine/public/airfx/seq"); tm = lambda f: float(re.findall(r"_(\d+\.\d+)\.png", os.path.basename(f))[0])
    for n in sys.argv[2:] or PLAN:
        fs = sorted(glob.glob(f"{src}/{n}_[0-9]*.png"), key=tm)
        if not fs: print(n, "-- no frames"); continue
        t0, t1 = PLAN[n]; o = os.path.join(pub, n); shutil.rmtree(o, ignore_errors=True); os.makedirs(o); ts = [tm(f) for f in fs]; nf = round((t1 - t0) * 30) + 3
        with tempfile.TemporaryDirectory() as g:
            nm = [f"p{j:04d}.jpg" for j in range(len(fs))]; b = [os.path.basename(f) for f in fs]; job = [(src, g, b[k::16], nm[k::16]) for k in range(16) if b[k::16]]
            with Pool(4) as p: p.map(fx, job, chunksize=1)
            cache = {}
            def pic(j):
                if j not in cache: cache[j] = np.asarray(Image.open(f"{g}/p{j:04d}.jpg").convert("RGB"), np.float32)
                return cache[j]
            for j in range(nf):
                t = t0 + j / 30 + 1e-4; i = max([k for k, x in enumerate(ts) if x <= t + 1e-3] or [0])
                if i + 1 >= len(ts): a = pic(i)
                else: w = min(1.0, max(0.0, (t - ts[i]) / (ts[i + 1] - ts[i]))); a = pic(i) if w < 0.06 else pic(i + 1) if w > 0.94 else pic(i) * (1 - w) + pic(i + 1) * w
                Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).save(f"{o}/f{j:04d}.jpg", quality=93)
                if len(cache) > 6: cache.pop(min(cache))
        print(n, "->", len(glob.glob(o + "/f[0-9]*.jpg")), "frames", flush=True)
