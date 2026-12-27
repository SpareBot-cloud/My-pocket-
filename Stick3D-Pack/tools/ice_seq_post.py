#!/usr/bin/env python3
"""usage: ice_seq_post.py <iseq dir> [shot ...] -- film grade + bloom on the rendered frames, then motion-interpolate up to 30 fps
-> engine/public/icefx/seq/<shot>/fNNNN.jpg (NNNN = round((t - T0[shot]) * 30), the same mapping IceRoad.tsx uses).
Then run ice_wheel_blur.py once (spin blur on the cutaway shots' wheels)."""
import sys, os, re, glob, shutil, subprocess, tempfile, json
from multiprocessing import Pool
here = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, here)
import still_fx
T0 = {"hook": 0.0, "mech": 9.04, "split": 16.64, "wide": 27.7, "over": 34.34}
def fx(a):
    src, out, fs = a; cfg = os.path.join(out, f"_{os.getpid()}_{fs[0]}.json")
    json.dump({"src": src, "out": out, "files": {f: {"mood": "day", "bloom": 0.35, "radial": 0.022} for f in fs}}, open(cfg, "w")); still_fx.main(cfg); os.remove(cfg)
def runs_of(ids):
    """runs of frame ids with a constant step; a run starts on the last frame of the previous one"""
    runs, cur = [], [ids[0]]
    for b in ids[1:]:
        if len(cur) > 1 and b - cur[-1] != cur[-1] - cur[-2]: runs.append(cur); cur = [cur[-1]]
        cur.append(b)
    return runs + [cur]
src = os.path.abspath(sys.argv[1]); pub = os.path.join(here, "..", "engine", "public", "icefx", "seq")
for n in sys.argv[2:] or sorted(T0):
    fs = sorted(glob.glob(f"{src}/{n}_*.jpg"))
    if not fs: continue
    o = os.path.join(pub, n); shutil.rmtree(o, ignore_errors=True); os.makedirs(o); tmp = tempfile.mkdtemp(); ids = []
    for f in fs:
        i = round((float(re.findall(r"_(\d+\.\d+)\.jpg", f)[0]) - T0[n]) * 30); ids.append(i); os.symlink(f, f"{tmp}/f{i:04d}.jpg")
    with Pool(4) as p: p.map(fx, [(tmp, o, [f"f{i:04d}.jpg" for i in ids[k::4]]) for k in range(4) if ids[k::4]])
    have = set(ids)
    for r in runs_of(ids):
        st = r[1] - r[0] if len(r) > 1 else 1
        if st < 2: continue
        with tempfile.TemporaryDirectory() as d:
            for j, f in enumerate(r + [r[-1]] * 2): os.symlink(os.path.abspath(f"{o}/f{f:04d}.jpg"), f"{d}/i{j:04d}.jpg")
            subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-framerate", str(30 // st), "-i", f"{d}/i%04d.jpg", "-vf", "minterpolate=fps=30:mi_mode=mci:mc_mode=aobmc:me_mode=bidir:vsbmc=1:scd=none", "-q:v", "2", f"{d}/o%04d.jpg"], check=True)
            for m in range(0, (len(r) - 1) * st + 1):
                if r[0] + m not in have: shutil.copy(f"{d}/o{m + 1:04d}.jpg", f"{o}/f{r[0] + m:04d}.jpg")
    print(n, len(glob.glob(o + "/f*.jpg")), "frames")
