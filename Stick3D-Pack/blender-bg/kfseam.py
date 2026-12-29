# Remove border-edge smudges from frames made by an earlier kfplate.py: outside the trusted inner box every pixel goes back to the plate
# (= the per-pixel median of the shot's frames).   usage: python kfseam.py <frame dir> <shot> [...]
import sys, glob, re
import numpy as np
import bpy
from PIL import Image, ImageFilter
import os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kfplate as P

d, shot = sys.argv[1], sys.argv[2]
pose, anch, cj, sc, cam, tref, stream, t0, t1, moving, T0 = P.setup(shot)
fs = sorted(glob.glob(f"{d}/{shot}_[0-9]*.jpg")); st = np.stack([np.asarray(Image.open(f).convert("RGB"), np.uint8) for f in fs]); M = np.median(st[::max(1, len(fs) // 25)], 0).astype(np.float32); H, W = M.shape[:2]
for f, a in zip(fs, st):
    t = float(re.findall(r"_(\d+\.\d+)", os.path.basename(f))[0]); pose(shot, t); bpy.context.view_layer.update(); bx = P.boxes(sc, cam, moving, stream)
    keep = np.zeros((H, W), np.uint8)
    if bx: x0, x1, y0, y1 = P.inner(bx, W, H); keep[y0:y1, x0:x1] = 255
    w = np.asarray(Image.fromarray(keep).filter(ImageFilter.GaussianBlur(6)), np.float32)[..., None] / 255.0
    Image.fromarray((M + (a - M) * w).round().astype(np.uint8)).save(f, quality=95)
print("SEAMS", shot, len(fs), "frames cleaned", flush=True)
