#!/usr/bin/env python3
"""usage: pil_seq_post.py <seq dir> [shot ...] -- film grade + bloom on the frames of blender-bg/pilplate.py, motion-interpolated up to 30 fps
-> engine/public/pilfx/seq/<shot>/fNNNN.jpg (NNNN = round((t - t0) * 30), the mapping Pilatus.tsx uses); front layers -> fgNNNN.png; cameras -> src/videos/pil_cams.json"""
import sys, os, re, glob, shutil, subprocess, tempfile, json, ast
from multiprocessing import Pool
import numpy as np
from PIL import Image
here = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, here)
import still_fx
PLAN = ast.literal_eval(re.search(r"^PLAN = (\{.*?\n?.*?\})$", open(os.path.join(here, "../blender-bg/pilplate.py")).read(), re.M | re.S)[1])
MOOD = {"W": "gale"}
def fx(a):
    src, out, fs, mood = a; cfg = os.path.join(out, f"_{os.getpid()}_{fs[0]}.json")
    json.dump({"src": src, "out": out, "files": {f: ({"mood": mood} if f.endswith(".png") else {"mood": mood, "bloom": 0.08 if mood == "gale" else 0.35, "radial": 0.004}) for f in fs}}, open(cfg, "w")); still_fx.main(cfg); os.remove(cfg)
if __name__ == "__main__":
    src = os.path.abspath(sys.argv[1]); pub = os.path.join(here, "..", "engine/public/pilfx/seq"); camf = os.path.join(here, "..", "engine/src/videos/pil_cams.json"); cams = json.load(open(camf)) if os.path.exists(camf) else {}
    tm = lambda f: float(re.findall(r"_(\d+\.\d+)", os.path.basename(f))[0])
    for n in sys.argv[2:] or PLAN:
        fs = sorted(glob.glob(f"{src}/{n}_*.jpg"))
        if not fs: print(n, "-- no frames"); continue
        t0, t1 = PLAN[n][:2]; o = os.path.join(pub, n); shutil.rmtree(o, ignore_errors=True); os.makedirs(o); ts = [tm(f) for f in fs]; fps = round((len(ts) - 1) / (ts[-1] - ts[0])) if len(ts) > 1 else 0; nf = round((t1 - t0) * 30) + 1
        cams[n] = [{**json.load(open(f.replace(".jpg", ".json"))), "t": t} for f, t in zip(fs, ts)]
        with tempfile.TemporaryDirectory() as g, tempfile.TemporaryDirectory() as d, tempfile.TemporaryDirectory() as h:
            names = [f"i{k:04d}.jpg" for k in range(len(fs))]; fg = os.path.exists(fs[0].replace(".jpg", "_fg.png")); pn = [x.replace(".jpg", ".png") for x in names] if fg else []
            for nm, f in zip(names, fs): os.symlink(f, f"{g}/{nm}")
            for nm, f in zip(pn, fs): os.symlink(f.replace(".jpg", "_fg.png"), f"{g}/{nm}")
            with Pool(4) as p: p.map(fx, [(g, d, names[k::4], MOOD.get(n, "day")) for k in range(4) if names[k::4]])
            near = lambda j: max(0, min(len(fs) - 1, int(np.argmin([abs(t - (t0 + j / 30)) for t in ts]))))
            if fg:                                                    # front layer = shape from the front pass, colours from the full picture (alone it is lit without the room); picture and layer always use the same frame
                for j in range(nf): q = near(j); a = Image.open(f"{d}/{names[q]}"); a.putalpha(Image.open(f"{g}/{pn[q]}").getchannel("A")); a.save(f"{o}/fg{j:04d}.png", compress_level=2); shutil.copy(f"{d}/{names[q]}", f"{o}/f{j:04d}.jpg")
            elif fps == 0 or fps >= 30:
                for j in range(nf): shutil.copy(f"{d}/{names[near(j)]}", f"{o}/f{j:04d}.jpg")
            else:                                                     # to 60 fps, then average pairs: 30 fps with a half-open shutter
                for q, i in enumerate(list(range(len(fs))) + [len(fs) - 1] * 3): os.symlink(f"{d}/{names[i]}", f"{h}/i{q:04d}.jpg")
                subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-framerate", str(fps), "-i", f"{h}/i%04d.jpg", "-vf", "minterpolate=fps=60:mi_mode=mci:mc_mode=aobmc:me_mode=bidir:vsbmc=1:scd=none", "-q:v", "2", f"{h}/o%05d.jpg"], check=True); hi = len(glob.glob(f"{h}/o*.jpg"))
                for j in range(nf):
                    k = max(0, min(hi - 2, round((t0 + j / 30 - ts[0]) * 60))); x, y = (np.asarray(Image.open(f"{h}/o{k + q + 1:05d}.jpg"), np.uint16) for q in (0, 1)); Image.fromarray(((x + y) // 2).astype(np.uint8)).save(f"{o}/f{j:04d}.jpg", quality=93)
        print(n, fps, "fps ->", len(glob.glob(o + "/f[0-9]*.jpg")), "frames", flush=True)
    json.dump(cams, open(camf, "w"))
