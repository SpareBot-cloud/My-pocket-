#!/usr/bin/env python3
"""Cuts the 3D signs (escprops.py T) to their edges and lists their sizes for Escape.tsx: esc_signs.py <dir with png>"""
import sys, glob, os, json
from PIL import Image
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "../engine/public/escape"); os.makedirs(OUT + "/signs", exist_ok=True); S = {}
for f in sorted(glob.glob(sys.argv[1] + "/*.png")):
    a = Image.open(f).convert("RGBA"); b = a.getchannel("A").point(lambda v: 255 * (v > 6)).getbbox(); p = 14; b = (max(0, b[0] - p), max(0, b[1] - p), min(a.width, b[2] + p), min(a.height, b[3] + p)); a = a.crop(b); n = os.path.basename(f); a.save(f"{OUT}/signs/{n}", optimize=True); S[n[:-4]] = a.size
json.dump(S, open(OUT + "/signs.json", "w")); print(S)
