#!/usr/bin/env python3
"""usage: <python with numpy, pillow> tun_post.py <seq dir> [shot ...]
The frames of blender-bg/tunplate.py (<shot>_<t>.jpg, 15 or 30 a second) -> engine/public/tunfx/seq/<shot>/fNNNN.jpg, one picture per output frame at 30 fps
(NNNN = round((t - t0) * 30); a 15 fps shot shows each picture on twos), film grade "night" + bloom + a little lens blur at the corners (tools/still_fx.py).
Shot times come from blender-bg/tunshots.py (the @shot lines)."""
import sys, os, re, glob, shutil, json, tempfile
from multiprocessing import Pool
here = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, here)
import still_fx
PLAN = {m[1]: (float(m[2]), float(m[3]), int(m[5])) for m in re.finditer(r'^@shot\("(\w+)", ([\d.]+), ([\d.]+), "(\w+)", (\d+)\)', open(os.path.join(here, "../blender-bg/tunshots.py")).read(), re.M)}
def fx(a):
    src, out, fs = a; cfg = os.path.join(out, f"_{os.getpid()}_{fs[0]}.json")
    json.dump({"src": src, "out": out, "files": {f: {"mood": "night", "bloom": 0.4, "radial": 0.004, "haze": 0.09} for f in fs}}, open(cfg, "w")); still_fx.main(cfg); os.remove(cfg)
if __name__ == "__main__":
    src = os.path.abspath(sys.argv[1]); pub = os.path.join(here, "..", "engine/public/tunfx/seq"); tm = lambda f: float(re.findall(r"_(\d+\.\d+)\.jpg", os.path.basename(f))[0])
    for n in sys.argv[2:] or PLAN:
        fs = sorted(glob.glob(f"{src}/{n}_[0-9]*.jpg"))
        if not fs: print(n, "-- no frames"); continue
        t0, t1, fps = PLAN[n]; o = os.path.join(pub, n); shutil.rmtree(o, ignore_errors=True); os.makedirs(o); ts = [tm(f) for f in fs]; nf = round((t1 - t0) * 30) + 3
        with tempfile.TemporaryDirectory() as d:
            names = [f"f{j:04d}.jpg" for j in range(nf)]
            for j, m in enumerate(names):
                t = t0 + j / 30 + 1e-4; i = max(k for k, x in enumerate(ts) if x <= t) if ts[0] <= t else 0; os.symlink(fs[i], f"{d}/{m}")      # the latest picture at or before t
            uniq = {}
            for m in names: uniq.setdefault(os.path.realpath(f"{d}/{m}"), m)
            todo = list(uniq.values())
            with Pool(4) as p: p.map(fx, [(d, o, todo[k::4]) for k in range(4) if todo[k::4]])
            for m in names:
                f = uniq[os.path.realpath(f"{d}/{m}")]
                if f != m: shutil.copy(f"{o}/{f}", f"{o}/{m}")
        print(n, fps, "fps ->", len(glob.glob(o + "/f[0-9]*.jpg")), "frames", flush=True)
