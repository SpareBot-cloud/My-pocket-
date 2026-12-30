#!/usr/bin/env python3
"""usage: <python with numpy, pillow> grv_post.py <seq dir> [shot ...]
Frames of blender-bg/grvplate.py (<shot>_<t>.jpg, 15 / 20 / 30 a second) -> engine/public/grvfx/seq/<shot>/fNNNN.jpg, one picture per output frame at 30 fps
(NNNN = round((t - t0) * 30)). Shots below 30 fps: the frames in between are a time-weighted blend of the two neighbouring pictures (every picture is already motion-blurred).
Film grade + bloom + a little lens blur at the corners (tools/still_fx.py). Shot times/looks come from the @shot lines in blender-bg/grvshots.py and grvshots2.py."""
import sys, os, re, glob, shutil, json, tempfile
import numpy as np
from PIL import Image
from multiprocessing import Pool
here = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, here)
import still_fx
PLAN = {}
for f in ("grvshots.py", "grvshots2.py"):
    for m in re.finditer(r'^@shot\("(\w+)", ([\d.]+), ([\d.]+), "(\w+)", (\d+), "(\w+)"\)', open(os.path.join(here, "../blender-bg", f)).read(), re.M): PLAN[m[1]] = (float(m[2]), float(m[3]), int(m[5]), m[6])
MOOD = {"storm": "night", "stage": "night", "day": "day", "dawn": "dawn"}
BLOOM = {"storm": 0.5, "stage": 0.35, "day": 0.2, "dawn": 0.45}; HAZE = {"storm": 0.08, "stage": 0.0, "day": 0.06, "dawn": 0.1}
def fx(a):
    src, out, fs, look = a; cfg = os.path.join(out, f"_{os.getpid()}_{fs[0]}.json")
    json.dump({"src": src, "out": out, "files": {f: {"mood": MOOD[look], "bloom": BLOOM[look], "radial": 0.004, "haze": HAZE[look]} for f in fs}}, open(cfg, "w")); still_fx.main(cfg); os.remove(cfg)
if __name__ == "__main__":
    src = os.path.abspath(sys.argv[1]); pub = os.path.join(here, "..", "engine/public/grvfx/seq"); tm = lambda f: float(re.findall(r"_(\d+\.\d+)\.jpg", os.path.basename(f))[0])
    for n in sys.argv[2:] or PLAN:
        fs = sorted(glob.glob(f"{src}/{n}_[0-9]*.jpg"))
        if not fs: print(n, "-- no frames"); continue
        t0, t1, fps, look = PLAN[n]; o = os.path.join(pub, n); shutil.rmtree(o, ignore_errors=True); os.makedirs(o); ts = [tm(f) for f in fs]; nf = round((t1 - t0) * 30) + 3
        with tempfile.TemporaryDirectory() as d, tempfile.TemporaryDirectory() as g:
            for j, f in enumerate(fs): os.symlink(f, f"{d}/p{j:04d}.jpg")
            names = [f"p{j:04d}.jpg" for j in range(len(fs))]
            with Pool(4) as p: p.map(fx, [(d, g, names[k::4], look) for k in range(4) if names[k::4]])
            cache = {}
            def pic(j):
                if j not in cache: cache = None if False else cache; cache[j] = np.asarray(Image.open(f"{g}/p{j:04d}.jpg").convert("RGB"), np.float32)
                return cache[j]
            for j in range(nf):
                t = t0 + j / 30 + 1e-4; i = max(k for k, x in enumerate(ts) if x <= t) if ts[0] <= t else 0
                if fps >= 30 or i + 1 >= len(ts): a = pic(i)
                else: w = min(1.0, max(0.0, (t - ts[i]) / (ts[i + 1] - ts[i]))); a = pic(i) * (1 - w) + pic(i + 1) * w if w > 0.02 else pic(i)
                Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).save(f"{o}/f{j:04d}.jpg", quality=93)
                if len(cache) > 6: cache.pop(min(cache))
        print(n, fps, "fps ->", len(glob.glob(o + "/f[0-9]*.jpg")), "frames", flush=True)
