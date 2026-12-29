#!/usr/bin/env python3
"""usage: king_seq_post.py <kseq dir> [shot ...] -- film grade + bloom on the rendered frames, then motion-interpolate up to 30 fps
-> engine/public/kingfx/seq/<shot>/fNNNN.jpg (NNNN = round((t - T0[shot]) * 30), the mapping King.tsx uses). Camera JSONs of the overlay shots
are gathered into engine/src/videos/king_cams.json  { shot: [ {t, ...camera, anchors} ] }."""
import sys, os, re, glob, shutil, subprocess, tempfile, json
from multiprocessing import Pool
import numpy as np
from PIL import Image
here = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, here)
import still_fx
T0 = {"A": 0.0, "X": 0.87, "V": 2.40, "P": 3.73, "E": 6.56, "C1": 10.16, "C2": 13.04, "C3": 14.90, "K": 0.0, "T": 18.30, "LA": 20.89, "LB": 24.24, "LC": 25.75, "LN": 28.25, "S1": 30.08, "S2": 33.62, "S3": 34.53, "D": 35.91, "F": 43.98, "S4": 45.35}
T1 = {"A": 0.87, "X": 3.0, "V": 3.70, "P": 6.50, "E": 8.43, "C1": 13.04, "C2": 14.90, "C3": 16.53, "K": 4.7, "T": 20.90, "LA": 23.75, "LB": 25.75, "LC": 28.25, "LN": 29.95, "S1": 33.55, "S2": 34.45, "S3": 35.85, "D": 37.95, "F": 45.35, "S4": 47.0}
CUTS = {"C1": [11.0, 12.3]}                             # hard cuts inside a shot: never interpolate across them
MOOD = {"S1": "dawn", "S2": "dawn", "S3": "dawn", "S4": "dawn"}
def fx(a):
    src, out, fs, mood = a; cfg = os.path.join(out, f"_{os.getpid()}_{fs[0]}.json")
    json.dump({"src": src, "out": out, "files": {f: {"mood": mood, "bloom": 0.35, "radial": 0.005} for f in fs}}, open(cfg, "w")); still_fx.main(cfg); os.remove(cfg)
src = os.path.abspath(sys.argv[1]); pub = os.path.join(here, "..", "engine", "public", "kingfx", "seq"); cams = {}
camf = os.path.join(here, "..", "engine", "src", "videos", "king_cams.json")
if os.path.exists(camf): cams = json.load(open(camf))
tm = lambda f: float(re.findall(r"_(\d+\.\d+)", os.path.basename(f))[0])
for n in sys.argv[2:] or sorted(T0):
    fs = sorted(glob.glob(f"{src}/{n}_*.jpg"))
    if not fs: continue
    o = os.path.join(pub, n); shutil.rmtree(o, ignore_errors=True); os.makedirs(o); ts = [tm(f) for f in fs]; fps = round((len(ts) - 1) / (ts[-1] - ts[0])) if len(ts) > 1 else 15
    cl = []
    for f, t in zip(fs, ts):
        jp = f.replace(".jpg", ".json")
        if os.path.exists(jp): d = json.load(open(jp)); d["t"] = t; cl.append(d)
    if cl: cams[n] = cl
    with tempfile.TemporaryDirectory() as g, tempfile.TemporaryDirectory() as d, tempfile.TemporaryDirectory() as h:
        names = [f"i{k:04d}.jpg" for k in range(len(fs))]
        for nm, f in zip(names, fs): os.symlink(f, f"{g}/{nm}")
        with Pool(4) as p: p.map(fx, [(g, d, names[k::4], MOOD.get(n, "day")) for k in range(4) if names[k::4]])
        if len(fs) == 1:                                # held plate (kfplate.py): the same graded frame for the whole shot, so nothing can flicker
            for j in range(round((T1[n] - T0[n]) * 30) + 1): shutil.copy(f"{d}/{names[0]}", f"{o}/f{j:04d}.jpg")
            print(n, len(glob.glob(o + "/f*.jpg")), "frames (still)", flush=True); continue
        if fps >= 30:                                   # true 30 fps source (shots with hard cuts or whip moves): no interpolation
            for j in range(round((T1[n] - T0[n]) * 30) + 1):
                k = max(0, min(len(fs) - 1, round((T0[n] + j / 30 - ts[0]) * fps))); shutil.copy(f"{d}/{names[k]}", f"{o}/f{j:04d}.jpg")
            print(n, len(glob.glob(o + "/f*.jpg")), "frames (native)", flush=True); continue
        # interpolate to 60 fps, then average pairs: 30 fps with a half-open shutter (motion blur). A shot with cuts inside is done piece by piece.
        edges = [-1e9] + CUTS.get(n, []) + [1e9]
        for e, (lo, up) in enumerate(zip(edges[:-1], edges[1:])):
            ids = [i for i, t in enumerate(ts) if lo - 1e-3 <= t < up - 1e-3]
            seg, hd = f"{h}/s{e}", f"{h}/h{e}"; os.makedirs(seg); os.makedirs(hd)
            for q, i in enumerate(ids + [ids[-1]] * 3): os.symlink(f"{d}/{names[i]}", f"{seg}/i{q:04d}.jpg")
            sf = round((len(ids) - 1) / (ts[ids[-1]] - ts[ids[0]]))
            subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-framerate", str(sf), "-i", f"{seg}/i%04d.jpg", "-vf", "minterpolate=fps=60:mi_mode=mci:mc_mode=aobmc:me_mode=bidir:vsbmc=1:scd=none", "-q:v", "2", f"{hd}/o%05d.jpg"], check=True)
            hi = len(glob.glob(f"{hd}/o*.jpg"))
            for j in range(round((T1[n] - T0[n]) * 30) + 1):
                tj = T0[n] + j / 30
                if not lo - 1e-3 <= tj < up - 1e-3: continue
                k = max(0, min(hi - 2, round((tj - ts[ids[0]]) * 60)))
                x, y = (np.asarray(Image.open(f"{hd}/o{k + q + 1:05d}.jpg"), np.uint16) for q in (0, 1))
                Image.fromarray(((x + y) // 2).astype(np.uint8)).save(f"{o}/f{j:04d}.jpg", quality=93)
    print(n, len(glob.glob(o + "/f*.jpg")), "frames", flush=True)
json.dump(cams, open(camf, "w"))
