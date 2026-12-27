#!/usr/bin/env python3
"""usage: ice_assets.py <rendered stills dir> -- film grade + bloom on the frozen-lake stills -> engine/public/icefx,
camera json of every shot -> engine/src/videos/ice_cams.json (key = file stem, plus "dial" = blender-bg/icecab.py's cab_dial.json)"""
import sys, os, json, glob
here = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, here)
import still_fx
src = os.path.abspath(sys.argv[1]); eng = os.path.join(here, "..", "engine")
out = os.path.join(eng, "public", "icefx"); os.makedirs(out, exist_ok=True)
files = {}
for f in sorted(glob.glob(os.path.join(src, "*.jpg"))):
    n = os.path.basename(f)
    if not n.startswith("_"): files[n] = {"mood": "day", "bloom": 0.35, "radial": 0 if n in ("face.jpg", "gauge.jpg") else 0.022}
for f in sorted(glob.glob(os.path.join(src, "*_fg.png"))): files[os.path.basename(f)] = {"mood": "day"}
cfg = os.path.join(src, "fx.json"); json.dump({"src": src, "out": out, "files": files}, open(cfg, "w")); still_fx.main(cfg)
cams = {}
for f in glob.glob(os.path.join(src, "*.json")):
    n = os.path.basename(f)[:-5]
    if n == "fx": continue
    cams["dial" if n == "cab_dial" else n] = json.load(open(f))
json.dump(cams, open(os.path.join(eng, "src", "videos", "ice_cams.json"), "w"))
print("ok", len(files), "images,", len(cams), "cameras")
