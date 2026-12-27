#!/usr/bin/env python3
"""usage: boat_seq_post.py <bseq dir> [shot ...] -- film grade + bloom on the rendered frames, then motion-interpolate up to 30 fps
-> engine/public/boatfx/seq/<shot>/fNNNN.jpg (NNNN = round((t - T0[shot]) * 30), the same mapping Boat.tsx uses). Camera JSONs of the overlay shots
are gathered into engine/src/videos/boat_cams.json  { shot: [ {t, ...camera, anchors} ] }."""
import sys, os, re, glob, shutil, subprocess, tempfile, json
from multiprocessing import Pool
import numpy as np
from PIL import Image
here = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, here)
import still_fx
T0 = {"A": 0.0, "B": 3.13, "C": 8.10, "D1": 12.45, "D2": 13.45, "E": 15.25, "F": 18.80, "G1": 21.67, "G": 23.2, "H": 24.60, "I": 26.02, "J": 29.58}
MOOD = {"C": "night", "F": "dawn", "E": "day"}
def fx(a):
    src, out, fs, mood = a; cfg = os.path.join(out, f"_{os.getpid()}_{fs[0]}.json")
    json.dump({"src": src, "out": out, "files": {f: {"mood": mood, "bloom": 0.35, "radial": 0.022} for f in fs}}, open(cfg, "w")); still_fx.main(cfg); os.remove(cfg)
T1 = {"A": 3.13, "B": 8.10, "C": 12.45, "D1": 13.45, "D2": 15.25, "E": 18.80, "F": 21.67, "G1": 23.2, "G": 24.6, "H": 26.02, "I": 29.58, "J": 31.91}
src = os.path.abspath(sys.argv[1]); pub = os.path.join(here, "..", "engine", "public", "boatfx", "seq"); cams = {}
camf = os.path.join(here, "..", "engine", "src", "videos", "boat_cams.json")
if os.path.exists(camf): cams = json.load(open(camf))
tm = lambda f: float(re.findall(r"_(\d+\.\d+)", os.path.basename(f))[0])
for n in sys.argv[2:] or sorted(T0):
    fs = sorted(glob.glob(f"{src}/{n}_*.jpg"))
    if not fs: continue
    o = os.path.join(pub, n); shutil.rmtree(o, ignore_errors=True); os.makedirs(o); ts = [tm(f) for f in fs]; fps = round((len(ts) - 1) / (ts[-1] - ts[0]))
    cl = []
    for f, t in zip(fs, ts):
        jp = f.replace(".jpg", ".json")
        if os.path.exists(jp): d = json.load(open(jp)); d["t"] = t; cl.append(d)
    if cl: cams[n] = cl
    with tempfile.TemporaryDirectory() as g, tempfile.TemporaryDirectory() as d, tempfile.TemporaryDirectory() as h:
        names = [f"i{k:04d}.jpg" for k in range(len(fs))]
        for nm, f in zip(names, fs): os.symlink(f, f"{g}/{nm}")
        with Pool(4) as p: p.map(fx, [(g, d, names[k::4], MOOD.get(n, "day")) for k in range(4) if names[k::4]])
        for k in (len(fs), len(fs) + 1, len(fs) + 2): os.symlink(f"{d}/{names[-1]}", f"{d}/i{k:04d}.jpg")
        # interpolate to 60 fps, then average pairs: 30 fps with a half-open shutter (motion blur)
        subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-framerate", str(fps), "-i", f"{d}/i%04d.jpg", "-vf", "minterpolate=fps=60:mi_mode=mci:mc_mode=aobmc:me_mode=bidir:vsbmc=1:scd=none", "-q:v", "2", f"{h}/o%05d.jpg"], check=True)
        hi = len(glob.glob(f"{h}/o*.jpg"))
        for j in range(round((T1[n] - T0[n]) * 30) + 1):
            k = max(0, min(hi - 2, round((T0[n] + j / 30 - ts[0]) * 60)))
            a, b = (np.asarray(Image.open(f"{h}/o{k + q + 1:05d}.jpg"), np.uint16) for q in (0, 1))
            Image.fromarray(((a + b) // 2).astype(np.uint8)).save(f"{o}/f{j:04d}.jpg", quality=93)
    fgs = sorted(glob.glob(f"{src}/{n}_*_fg.png"), key=tm)
    if fgs:
        for j in range(round((T1[n] - T0[n]) * 30) + 1):
            sf = min(fgs, key=lambda f: abs(tm(f) - (T0[n] + j / 30))); cfg = os.path.join(o, "_cfg.json")
            json.dump({"src": src, "out": o, "files": {f"fg{j:04d}.png": {"mood": "day", "in": os.path.basename(sf)}}}, open(cfg, "w")); still_fx.main(cfg); os.remove(cfg)
    print(n, len(glob.glob(o + "/f*.jpg")), "frames", flush=True)
json.dump(cams, open(camf, "w"))
