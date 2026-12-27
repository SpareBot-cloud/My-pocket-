#!/usr/bin/env python3
"""usage: boat_keys_post.py <dir of key stills from boat_keys.sh> -- film grade + bloom into engine/public/boatfx/<name>.jpg, camera JSONs into engine/src/videos/boat_cams.json"""
import sys, os, re, glob, json, shutil
here = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, here)
import still_fx
MOOD = {"C": "night", "F": "dawn"}
src = os.path.abspath(sys.argv[1]); pub = os.path.join(here, "..", "engine", "public", "boatfx"); camf = os.path.join(here, "..", "engine", "src", "videos", "boat_cams.json")
fs = sorted(glob.glob(f"{src}/*.jpg")); cams = json.load(open(camf)) if os.path.exists(camf) else {}
for f in fs:
    nm = os.path.basename(f); shot = nm.split("_")[0]
    cfg = os.path.join(src, "_cfg.json"); json.dump({"src": src, "out": pub, "files": {nm: {"mood": MOOD.get(shot, "day"), "bloom": 0.35, "radial": 0.022}}}, open(cfg, "w")); still_fx.main(cfg)
    jp = f.replace(".jpg", ".json")
    if os.path.exists(jp):
        d = json.load(open(jp)); d["t"] = float(re.findall(r"_(\d+\.\d+)\.jpg", nm)[0])
        cams[shot] = [c for c in cams.get(shot, []) if abs(c["t"] - d["t"]) > 0.05] + [d]; cams[shot].sort(key=lambda c: c["t"])
for f in sorted(glob.glob(f"{src}/*_fg.png")):
    nm = os.path.basename(f); cfg = os.path.join(src, "_cfg.json"); json.dump({"src": src, "out": pub, "files": {nm: {"mood": "day"}}}, open(cfg, "w")); still_fx.main(cfg)
json.dump(cams, open(camf, "w")); print("graded", len(fs))
