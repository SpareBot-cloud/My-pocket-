#!/usr/bin/env python3
"""usage: <python with numpy, pillow> dol_post.py <seq dir> [shot ...]            frames of blender-bg/dolshots.py -> engine/public/dolfx/seq/<shot>/fNNNN.jpg (30 a second)
       <python> dol_post.py --stills <png dir> <out dir>                           same film grade for single pictures
Shots rendered below 30 fps: frames in between are a time-weighted blend of the two neighbours. Grade + corner lens blur for all, bloom only for the fire (S6), as asked in the plan."""
import sys, os, re, glob, shutil, json, tempfile
import numpy as np
from PIL import Image
from multiprocessing import Pool
here = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, here)
import still_fx
PLAN = {m[1]: (float(m[2]), float(m[3])) for m in re.finditer(r'"(S\w+)": \(([\d.]+), ([\d.]+), "', open(os.path.join(here, "../blender-bg/dolshots.py")).read())}
FX = lambda n: {"mood": "day", "bloom": 0.55 if n == "S6" else 0.0, "radial": 0.004}
def fx(a):
    src, out, fs, names = a; cfg = os.path.join(out, f"_{os.getpid()}_{fs[0]}.json"); json.dump({"src": src, "out": out, "files": {o: {**FX(n), "in": f} for f, o, n in zip(fs, names[0], names[1])}}, open(cfg, "w")); still_fx.main(cfg); os.remove(cfg)
if __name__ == "__main__":
    if sys.argv[1] == "--stills":
        fs = sorted(os.path.basename(f) for f in glob.glob(sys.argv[2] + "/S*.png")); os.makedirs(sys.argv[3], exist_ok=True)
        with Pool(4) as p: p.map(fx, [(sys.argv[2], sys.argv[3], fs[k::4], ([f[:-4] + ".jpg" for f in fs[k::4]], [f.split("_")[0] for f in fs[k::4]])) for k in range(4) if fs[k::4]])
        sys.exit()
    src = os.path.abspath(sys.argv[1]); pub = os.path.join(here, "..", "engine/public/dolfx/seq"); tm = lambda f: float(re.findall(r"_(\d+\.\d+)\.png", os.path.basename(f))[0])
    for n in sys.argv[2:] or PLAN:
        fs = sorted(glob.glob(f"{src}/{n}_[0-9]*.png"), key=tm)
        if not fs: print(n, "-- no frames"); continue
        t0, t1 = PLAN[n]; o = os.path.join(pub, n); shutil.rmtree(o, ignore_errors=True); os.makedirs(o); ts = [tm(f) for f in fs]; nf = round((t1 - t0) * 30) + 3
        with tempfile.TemporaryDirectory() as g:
            nm = [f"p{j:04d}.jpg" for j in range(len(fs))]; b = [os.path.basename(f) for f in fs]
            with Pool(4) as p: p.map(fx, [(src, g, b[k::4], (nm[k::4], [n] * len(nm[k::4]))) for k in range(4) if b[k::4]])
            cache = {}
            def pic(j):
                if j not in cache: cache[j] = np.asarray(Image.open(f"{g}/p{j:04d}.jpg").convert("RGB"), np.float32)
                return cache[j]
            for j in range(nf):
                t = t0 + j / 30 + 1e-4; i = max([k for k, x in enumerate(ts) if x <= t] or [0])
                if i + 1 >= len(ts): a = pic(i)
                else: w = min(1.0, max(0.0, (t - ts[i]) / (ts[i + 1] - ts[i]))); a = pic(i) if w < 0.03 else pic(i + 1) if w > 0.97 else pic(i) * (1 - w) + pic(i + 1) * w
                Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).save(f"{o}/f{j:04d}.jpg", quality=93)
                if len(cache) > 6: cache.pop(min(cache))
        print(n, "->", len(glob.glob(o + "/f[0-9]*.jpg")), "frames", flush=True)
