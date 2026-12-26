#!/usr/bin/env python3
"""usage: jet_seq_post.py <jseq dir> [name ...] -- film grade + bloom on the rendered sky frames, then motion-interpolate 15 -> 30 fps
-> engine/public/jetseq/<name>/fNNNN.jpg. Runs of frames with a gap (air_glide 0-68, 100-140) are handled one by one."""
import sys, os, re, glob, shutil, subprocess, tempfile
from multiprocessing import Pool
here = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, here)
import still_fx
def fx(a):
    src, out, fs = a; cfg = os.path.join(out, f"_{os.getpid()}_{fs[0]}.json")
    import json; json.dump({"src": src, "out": out, "files": {f: {"mood": "day", "bloom": 0.6} for f in fs}}, open(cfg, "w")); still_fx.main(cfg); os.remove(cfg)
src = os.path.abspath(sys.argv[1]); pub = os.path.join(here, "..", "engine", "public", "jetseq")
for n in sys.argv[2:] or sorted(os.listdir(src)):
    fs = sorted(os.path.basename(p) for p in glob.glob(f"{src}/{n}/f[0-9]*.jpg")); o = os.path.join(pub, n); shutil.rmtree(o, ignore_errors=True); os.makedirs(o)
    with Pool(4) as p: p.map(fx, [(f"{src}/{n}", o, fs[i::4]) for i in range(4) if fs[i::4]])
    ids = [int(re.findall(r"\d+", f)[0]) for f in fs]; step = ids[1] - ids[0]
    if step == 1: print(n, len(fs), "frames"); continue
    runs = [[ids[0]]]
    for a, b in zip(ids, ids[1:]): (runs[-1].append(b) if b - a == step else runs.append([b]))
    for r in runs:
        with tempfile.TemporaryDirectory() as d:
            for i, f in enumerate(r + [r[-1]] * 3): os.symlink(os.path.abspath(f"{o}/f{f:04d}.jpg"), f"{d}/i{i:04d}.jpg")
            subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-framerate", "15", "-i", f"{d}/i%04d.jpg", "-vf", "minterpolate=fps=30:mi_mode=mci:mc_mode=aobmc:me_mode=bidir:vsbmc=1:scd=none", "-q:v", "2", f"{d}/o%04d.jpg"], check=True)
            for k in range(1, 2 * len(r) - 1, 2): shutil.copy(f"{d}/o{k + 1:04d}.jpg", f"{o}/f{r[0] + k:04d}.jpg")
    print(n, len(glob.glob(o + "/f*.jpg")), "frames")
