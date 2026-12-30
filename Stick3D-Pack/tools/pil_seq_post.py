#!/usr/bin/env python3
"""usage: <python with numpy, pillow, scipy, opencv> pil_seq_post.py <seq dir> [shot ...] -- the frames of blender-bg/pilplate.py brought to 30 fps (pil_warp.py: the train is carried along
its track, machinery by optical flow), then film grade + bloom
-> engine/public/pilfx/seq/<shot>/fNNNN.jpg (NNNN = round((t - t0) * 30), the mapping Pilatus.tsx uses); front layers -> fgNNNN.png; cameras -> src/videos/pil_cams.json"""
import sys, os, re, glob, shutil, subprocess, tempfile, json, ast
from multiprocessing import Pool
import numpy as np
from PIL import Image
here = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, here)
import still_fx, pil_warp
PLAN = ast.literal_eval(re.search(r"^PLAN = (\{.*?\n?.*?\})$", open(os.path.join(here, "../blender-bg/pilplate.py")).read(), re.M | re.S)[1])
MOOD = {"W": "gale"}
def fx(a):
    src, out, fs, mood = a; cfg = os.path.join(out, f"_{os.getpid()}_{fs[0]}.json")
    json.dump({"src": src, "out": out, "files": {f: ({"mood": mood} if f.endswith(".png") else {"mood": mood, "bloom": 0.08 if mood == "gale" else 0.35, "radial": 0.004}) for f in fs}}, open(cfg, "w")); still_fx.main(cfg); os.remove(cfg)
def between(a):
    """in-between pictures of one shot, for the given (time, file) pairs"""
    n, fs, ts, pf, cam, out = a; L = lambda f: np.asarray(Image.open(f).convert("RGB"), np.float32) / 255; cache = {}
    flags = [(float(re.findall(r"_(\d+\.\d+)", os.path.basename(f))[0]), f) for f in sorted(glob.glob(os.path.join(os.environ.get("FLAGS", "/tmp/pilflag"), f"{n}_*.png")))]      # pilplate.py ONLYFLAG=1
    if n in pil_warp.POSE:
        for t, f in out:                                              # only the two frames around t are needed
            i = max(0, min(len(ts) - 2, int(np.searchsorted(ts, t, "right")) - 1))
            if cache.get("i") != i: cache = {"i": i, "w": pil_warp.Warp(n, L(pf), ts[i:i + 2], [L(fs[i]), L(fs[i + 1])], cam)}
            Image.fromarray((np.clip(cache["w"].frame(t), 0, 1) * 255 + 0.5).astype(np.uint8)).save(f, quality=95)
    else:
        for t, f in out:
            i = max(0, min(len(ts) - 2, int(np.searchsorted(ts, t, "right")) - 1))
            if cache.get("i") != i: cache = {"i": i, "w": pil_warp.Flow(L(fs[i]), L(fs[i + 1]))}
            im = cache["w"].at((t - ts[i]) / (ts[i + 1] - ts[i]))
            for x, g in flags:
                if abs(x - t) < 0.004: q = np.asarray(Image.open(g), np.float32) / 255; im = im * (1 - q[..., 3:]) + q[..., :3] * q[..., 3:]      # the waving flag: a real picture of every frame
            Image.fromarray((np.clip(im, 0, 1) * 255 + 0.5).astype(np.uint8)).save(f, quality=95)
if __name__ == "__main__":
    src = os.path.abspath(sys.argv[1]); pub = os.path.join(here, "..", "engine/public/pilfx/seq"); camf = os.path.join(here, "..", "engine/src/videos/pil_cams.json"); cams = json.load(open(camf)) if os.path.exists(camf) else {}
    tm = lambda f: float(re.findall(r"_(\d+\.\d+)", os.path.basename(f))[0])
    for n in sys.argv[2:] or PLAN:
        fs = sorted(glob.glob(f"{src}/{n}_*.jpg"))
        if not fs: print(n, "-- no frames"); continue
        t0, t1 = PLAN[n][:2]; o = os.path.join(pub, n); shutil.rmtree(o, ignore_errors=True); os.makedirs(o); ts = [tm(f) for f in fs]; fps = round((len(ts) - 1) / (ts[-1] - ts[0])) if len(ts) > 1 else 0; nf = round((t1 - t0) * 30) + 1
        cams[n] = [{**json.load(open(f.replace(".jpg", ".json"))), "t": t} for f, t in zip(fs, ts)]
        with tempfile.TemporaryDirectory() as d:
            fg = os.path.exists(fs[0].replace(".jpg", "_fg.png")); T = [t0 + j / 30 for j in range(nf)]; near = lambda t: int(np.argmin([abs(t - x) for x in ts])); names = [f"f{j:04d}.jpg" for j in range(nf)]; pf = f"{src}/{n}.plate.png"
            if fg or fps == 0 or fps >= 29: [os.symlink(fs[near(t)], f"{d}/{m}") for t, m in zip(T, names)]
            else:
                with Pool(4) as p: p.map(between, [(n, fs, ts, pf if os.path.exists(pf) else None, cams[n][0], [(t, f"{d}/{m}") for t, m in list(zip(T, names))[k::4]]) for k in range(4)])
            uniq = sorted({os.path.realpath(f"{d}/{m}") for m in names}); one = {u: next(m for m in names if os.path.realpath(f"{d}/{m}") == u) for u in uniq}; todo = list(one.values())      # grade equal pictures once
            with Pool(4) as p: p.map(fx, [(d, o, todo[k::4], MOOD.get(n, "day")) for k in range(4) if todo[k::4]])
            for m in names:
                f = one[os.path.realpath(f"{d}/{m}")]
                if f != m: shutil.copy(f"{o}/{f}", f"{o}/{m}")
            if fg:                                                    # front layer = shape from the front pass, colours from the full picture (alone it is lit without the room)
                for t, m in zip(T, names): a = Image.open(f"{o}/{m}"); a.putalpha(Image.open(fs[near(t)].replace(".jpg", "_fg.png")).getchannel("A")); a.save(f"{o}/fg{m[1:5]}.png", compress_level=2)
        print(n, fps, "fps ->", len(glob.glob(o + "/f[0-9]*.jpg")), "frames", flush=True)
    json.dump(cams, open(camf, "w"))
