#!/usr/bin/env python3
"""usage: king_stream_fix.py <rawdir>  -- once, after kfplate.py S1: softens the splash rings (they read as a white target) and gives the
diving bird a light motion blur (kfplate renders it sharp). Edits the S1 frames in place; needs numpy, scipy, pillow. The first frame is the empty plate."""
import glob, sys
import numpy as np
from PIL import Image
from scipy import ndimage
fs = sorted(glob.glob(sys.argv[1] + "/S1_*.jpg")); plate = np.asarray(Image.open(fs[0]).convert("RGB"), np.float32)
yy, xx = np.ogrid[-17:18, -17:18]; disk = (xx * xx + yy * yy) <= 17 * 17
for f in fs[1:]:
    t = float(f.rsplit("_", 1)[1][:-4]); a = np.asarray(Image.open(f).convert("RGB"), np.float32); out = a
    m = (a - plate).mean(2) > 12; m[:1000] = False; m[1270:] = False                       # the band of water where the rings are
    if m.sum() >= 500:
        lab, _ = ndimage.label(ndimage.binary_opening(m, disk)); keep = np.zeros_like(m)
        for i, sl in enumerate(ndimage.find_objects(lab), 1):                              # only tall blobs are the bird; ring tips are flat
            if sl[0].stop - sl[0].start >= 90: keep[sl] |= lab[sl] == i
        thick = ndimage.binary_dilation(keep, iterations=14) if keep.any() else keep
        ring = ndimage.binary_dilation(m & ~thick, iterations=2) & ~thick
        out = a - (a - plate) * np.clip(ndimage.gaussian_filter(ring.astype(np.float32), 2)[..., None] * 0.72, 0, 1)
    b = ndimage.binary_opening(np.abs(out - plate).max(2) > 14, iterations=3); b[1010:] = False      # the bird, above the water
    if 31.5 <= t <= 32.8 and b.sum() >= 800:
        w = ndimage.gaussian_filter(ndimage.binary_dilation(b, iterations=30).astype(np.float32), 9)[..., None]
        acc = sum(np.roll(out - plate, (round(s * 0.62), round(s * 0.78)), (0, 1)) for s in range(-8, 9)) / 17.0
        out = out * (1 - w) + (plate + acc) * w
    if out is not a: Image.fromarray(out.clip(0, 255).astype(np.uint8)).save(f, quality=95)
