#!/usr/bin/env python3
"""usage: boat_seq_post.py <bseq dir> [shot ...] -- film grade + bloom on the rendered frames, then motion-interpolate up to 30 fps
-> engine/public/boatfx/seq/<shot>/fNNNN.jpg (NNNN = round((t - T0[shot]) * 30), the same mapping Boat.tsx uses). Camera JSONs of the overlay shots
are gathered into engine/src/videos/boat_cams.json  { shot: [ {t, ...camera, anchors} ] }."""
import sys, os, re, glob, shutil, subprocess, tempfile, json
from multiprocessing import Pool
here = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, here)
import still_fx
T0 = {"A": 0.0, "B": 3.13, "C": 8.10, "D1": 12.45, "D2": 13.45, "E": 15.25, "F": 18.80, "G1": 21.67, "G": 23.2, "H": 24.60, "I": 26.02, "J": 29.58}
MOOD = {"C": "night", "F": "dawn", "E": "day"}
def fx(a):
    src, out, fs, mood = a; cfg = os.path.join(out, f"_{os.getpid()}_{fs[0]}.json")
    json.dump({"src": src, "out": out, "files": {f: {"mood": mood, "bloom": 0.35, "radial": 0.022} for f in fs}}, open(cfg, "w")); still_fx.main(cfg); os.remove(cfg)
def runs_of(ids):
    runs, cur = [], [ids[0]]
    for b in ids[1:]:
        if len(cur) > 1 and b - cur[-1] != cur[-1] - cur[-2]: runs.append(cur); cur = [cur[-1]]
        cur.append(b)
    return runs + [cur]
src = os.path.abspath(sys.argv[1]); pub = os.path.join(here, "..", "engine", "public", "boatfx", "seq"); cams = {}
camf = os.path.join(here, "..", "engine", "src", "videos", "boat_cams.json")
if os.path.exists(camf): cams = json.load(open(camf))
for n in sys.argv[2:] or sorted(T0):
    fs = sorted(glob.glob(f"{src}/{n}_*.jpg"))
    if not fs: continue
    o = os.path.join(pub, n); shutil.rmtree(o, ignore_errors=True); os.makedirs(o); tmp = tempfile.mkdtemp(); ids = []; cl = []
    for f in fs:
        t = float(re.findall(r"_(\d+\.\d+)\.jpg", f)[0]); i = round((t - T0[n]) * 30); ids.append(i); os.symlink(f, f"{tmp}/f{i:04d}.jpg")
        jp = f.replace(".jpg", ".json")
        if os.path.exists(jp): d = json.load(open(jp)); d["t"] = t; cl.append(d)
    if cl: cams[n] = cl
    with Pool(4) as p: p.map(fx, [(tmp, o, [f"f{i:04d}.jpg" for i in ids[k::4]], MOOD.get(n, "day")) for k in range(4) if ids[k::4]])
    have = set(ids)
    for r in runs_of(ids):
        st = r[1] - r[0] if len(r) > 1 else 1
        if st < 2: continue
        with tempfile.TemporaryDirectory() as d:
            for j, f in enumerate(r + [r[-1]] * 2): os.symlink(os.path.abspath(f"{o}/f{f:04d}.jpg"), f"{d}/i{j:04d}.jpg")
            subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-framerate", str(30 // st), "-i", f"{d}/i%04d.jpg", "-vf", "minterpolate=fps=30:mi_mode=mci:mc_mode=aobmc:me_mode=bidir:vsbmc=1:scd=none", "-q:v", "2", f"{d}/o%04d.jpg"], check=True)
            for m in range(0, (len(r) - 1) * st + 1):
                if r[0] + m not in have: shutil.copy(f"{d}/o{m + 1:04d}.jpg", f"{o}/f{r[0] + m:04d}.jpg")
    fgs = {round((float(re.findall(r"_(\d+\.\d+)_fg", f)[0]) - T0[n]) * 30): f for f in glob.glob(f"{src}/{n}_*_fg.png")}
    if fgs:
        for i in sorted(int(os.path.basename(f)[1:-4]) for f in glob.glob(o + "/f*.jpg")):
            sf = fgs[min(fgs, key=lambda k: abs(k - i))]; nm = os.path.basename(sf); cfg = os.path.join(o, "_cfg.json")
            json.dump({"src": src, "out": o, "files": {f"fg{i:04d}.png": {"mood": "day", "in": nm}}}, open(cfg, "w")); still_fx.main(cfg); os.remove(cfg)
    print(n, len(glob.glob(o + "/f*.jpg")), "frames")
json.dump(cams, open(camf, "w"))
