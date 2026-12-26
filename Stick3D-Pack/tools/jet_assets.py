#!/usr/bin/env python3
"""usage: jet_assets.py <rendered stills dir> -- film grade + bloom on the jet-windmill stills -> engine/public/jetfx,
camera json of every ground set -> engine/src/videos/jet_cams.json"""
import sys, os, json, glob
here = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, here)
import still_fx
src = os.path.abspath(sys.argv[1]); eng = os.path.join(here, "..", "engine")
out = os.path.join(eng, "public", "jetfx"); os.makedirs(out, exist_ok=True)
files = {}
for f in sorted(glob.glob(os.path.join(src, "*.jpg"))):
    n = os.path.basename(f)
    if n.startswith("_"): continue
    files[n] = {"mood": "day", "bloom": 0.55 if n.startswith(("hangar", "cock")) else 0.7}
cfg = os.path.join(src, "fx.json"); json.dump({"src": src, "out": out, "files": files}, open(cfg, "w")); still_fx.main(cfg)
cams = {os.path.basename(f)[:-5]: json.load(open(f)) for f in glob.glob(os.path.join(src, "*.json")) if not f.endswith("fx.json")}
json.dump(cams, open(os.path.join(eng, "src", "videos", "jet_cams.json"), "w"))
print("ok", len(files), "stills,", len(cams), "cameras")
