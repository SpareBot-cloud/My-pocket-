#!/usr/bin/env python3
"""usage: still_fx.py config.json  -- camera effects baked into background stills (free at render time).
config = {"src": dir, "out": dir, "files": {"name.jpg": {"mood": day|gale|night|dawn, "bloom": 0-1, "dof": [radius, y1, y2], "in": other source file}}}
dof: blur radius (px of the still), fully blurred above y1, sharp below y2 (y as a 0-1 fraction of height) so feet stay sharp.
PNG alpha layers get the grade only (same colour as their background)."""
import sys, json, os
import numpy as np
from PIL import Image, ImageFilter
GRADE = {"day": (.040, .016, 1.0), "gale": (.012, .024, .8), "night": (.018, .030, .9), "dawn": (.055, .012, 1.0)}  # warm highlights, cool shadows, contrast
LUM = np.array([.299, .587, .114], np.float32)
def grade(a, mood):
    warm, cool, con = GRADE[mood]
    out = a + (a * a * (3 - 2 * a) - a) * .18 * con
    l = (out @ LUM)[..., None]
    return np.clip(out + l ** 2 * np.array([warm, warm * .35, -warm * .75], np.float32) + (1 - l) ** 2 * np.array([-cool * .8, 0, cool], np.float32), 0, 1)
def blur(a, r):  # done at quarter size
    h, w = a.shape[:2]
    im = Image.fromarray((a * 255).astype(np.uint8)).resize((w // 4, h // 4)).filter(ImageFilter.GaussianBlur(r / 4)).resize((w, h), Image.BILINEAR)
    return np.asarray(im).astype(np.float32) / 255
def main(cfg):
    c = json.load(open(cfg)); os.makedirs(c["out"], exist_ok=True)
    for name, o in c["files"].items():
        src = Image.open(os.path.join(c["src"], o.get("in", name))); mood = o.get("mood", "day"); out_p = os.path.join(c["out"], name)
        if name.endswith(".png"):
            rgba = np.asarray(src.convert("RGBA")).astype(np.float32) / 255
            rgba[..., :3] = grade(rgba[..., :3], mood)
            Image.fromarray((rgba * 255).astype(np.uint8)).save(out_p); continue
        a = np.asarray(src.convert("RGB")).astype(np.float32) / 255
        if o.get("dof"):
            r, y1, y2 = o["dof"]; h = a.shape[0]
            b = np.asarray(Image.fromarray((a * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(r))).astype(np.float32) / 255
            m = np.clip((y2 - np.arange(h) / h) / (y2 - y1), 0, 1).astype(np.float32)[:, None, None]
            a = a * (1 - m) + b * m
        k = o.get("bloom", .6)
        if k:
            hi = a * np.clip((a @ LUM - .80) / .20, 0, 1)[..., None]
            glow = blur(hi, 10) * .14 + blur(hi, 36) * .10 + blur(hi, 100) * .08
            a = 1 - (1 - a) * (1 - np.clip(glow * k, 0, 1))
            a = 1 - (1 - a) * (1 - blur(hi, 22) * np.array([.20, .06, .02], np.float32) * k)  # halation
        Image.fromarray((grade(a, mood) * 255).astype(np.uint8)).save(out_p, quality=92)
    print("still_fx:", len(c["files"]), "stills ->", c["out"])
if __name__ == "__main__": main(sys.argv[1])
