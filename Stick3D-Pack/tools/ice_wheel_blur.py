#!/usr/bin/env python3
"""Spin blur on the turning wheels of the cutaway shots (mech, split, wide), which are rendered without Blender motion blur.
usage: <bpy python> tools/ice_wheel_blur.py   -- run ONCE after ice_seq_post.py (it rewrites engine/public/icefx/seq/*).
Wheel positions come from the same scene and camera code that rendered the frames; 180 degree shutter at 30 fps."""
import os, sys, glob, math
import numpy as np
from PIL import Image
here = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(here, "..", "blender-bg"))
import icecut as I
from icecut import bpy, Vector, Matrix, S, TR, JS
T0 = {"mech": 9.04, "split": 16.64, "wide": 27.7}

def project(inv, f, p):
    q = inv @ Vector(p); return 360 + f * q.x / -q.z, 640 - f * q.y / -q.z, -q.z

def wheels(shot, t):
    """[(u, v, radius px, ice edge columns, ice edge rows)] of the near-side rims in the 720x1280 frame"""
    st = I.state(t); I.C.st = st; I.pose_truck(st); bpy.context.view_layer.update()
    loc, tgt, lens = I.cam(shot, t)[:3]; loc = Vector(loc)
    inv = (Matrix.Translation(loc) @ (Vector(tgt) - loc).to_track_quat("-Z", "Y").to_matrix().to_4x4()).inverted(); f = lens / 36 * 720
    out = []
    for w in I.C.T.wheels:
        if w.matrix_world.translation.y > 0: continue
        dual = w.parent in I.C.T.drive
        hub = w.matrix_world @ Vector((0, -((0.17 if dual else 0.0) + 0.17), 0))
        u, v, d = project(inv, f, hub)
        xs = np.linspace(hub.x - 1.2, hub.x + 1.2, 25)
        edge = [project(inv, f, (x, -I.HALF_Y, z))[:2] for x, z in zip(xs, I.deflect(xs, -I.HALF_Y, st))]   # the cut ice stands in front of the wheels
        out.append((u, v, f * TR.R_TIRE * 0.60 / d, [e[0] for e in edge], [e[1] for e in edge]))
    return out

def blur(im, u, v, r, ex, ey, angle):
    m = int(r) + 3; x0, y0 = int(u) - m, int(v) - m; box = (x0, y0, x0 + 2 * m + 1, y0 + 2 * m + 1)
    crop = im.crop(box); c = (u - x0, v - y0); n = min(21, max(5, int(angle * r) + 2))
    acc = sum(np.asarray(crop.rotate(math.degrees(a), Image.BICUBIC, center=c), np.float32) for a in np.linspace(-angle / 2, angle / 2, n)) / n
    yy, xx = np.mgrid[0:crop.height, 0:crop.width]
    k = np.clip((r - np.hypot(xx - c[0], yy - c[1])) / 1.5 + 0.5, 0, 1) * np.clip(np.interp(xx + x0, ex, ey) - (yy + y0), 0, 1)
    base = np.asarray(crop, np.float32)
    im.paste(Image.fromarray(np.clip(base + (acc - base) * k[..., None] + 0.5, 0, 255).astype(np.uint8)), box[:2])

def main():
    I.C.sc = JS.setup(10, 1); I.build_all()
    pub = os.path.join(here, "..", "engine", "public", "icefx", "seq")
    for shot, t0 in T0.items():
        done = 0
        for f in sorted(glob.glob(f"{pub}/{shot}/f*.jpg")):
            t = t0 + int(os.path.basename(f)[1:-4]) / 30
            if 23.1 <= t <= 25.27: continue                                     # the burst is already blurred in Blender
            angle = abs(S.xt(t + 1 / 120) - S.xt(t - 1 / 120)) / TR.R_TIRE      # radians turned while the shutter is open
            if angle < 0.03: continue
            im = Image.open(f).convert("RGB")
            for w in wheels(shot, t): blur(im, *w, angle)
            im.save(f, quality=95); done += 1
        print(shot, done, "frames")

if __name__ == "__main__": main()
