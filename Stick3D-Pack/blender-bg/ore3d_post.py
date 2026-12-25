# usage: ore3d_post.py <rendered dir> <public dir> a b c  -- film grade + bloom on the 3D backgrounds,
# the same grade on every train frame, and faint shadow-catcher noise cleared from the alpha.
import os, sys, glob, json, shutil
import numpy as np
from PIL import Image, ImageFilter
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "tools"))
import still_fx

def clean(a):
    """drop catcher noise, and make the caught shadows blue like real shadows on snow (they come out plain black)"""
    shade = (a[..., 3] < .9) & (a[..., :3].max(axis=-1) < .12)
    soft = np.asarray(Image.fromarray((a[..., 3] * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(3)), np.float32) / 255
    a[shade, 3] = np.clip((soft[shade] - .22) / .78, 0, 1) * .9  # the sky photo leaves a faint grain round the train
    a[shade, :3] = (.13, .19, .36)
    return a

if __name__ != "__main__":
    src = None
else:
    src, out = os.path.abspath(sys.argv[1]), os.path.abspath(sys.argv[2])
for seq in sys.argv[3:] if src else []:
    cfg = os.path.join(src, seq + ".fx.json")
    json.dump({"src": src, "out": out, "files": {seq + ".jpg": {"mood": "dawn", "bloom": .55}}}, open(cfg, "w"))
    still_fx.main(cfg)
    os.makedirs(os.path.join(out, seq), exist_ok=True)
    frames = sorted(glob.glob(os.path.join(src, seq, "f*.png")))
    for f in frames:
        a = np.asarray(Image.open(f).convert("RGBA")).astype(np.float32) / 255
        a = clean(a)
        ys, xs = np.nonzero(a[..., 3])
        res = np.zeros(a.shape, np.float32)
        if len(ys):  # grade only the part that has pixels
            y0, y1, x0, x1 = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1
            res[y0:y1, x0:x1] = a[y0:y1, x0:x1]
            res[y0:y1, x0:x1, :3] = still_fx.grade(res[y0:y1, x0:x1, :3], "dawn")
            res[res[..., 3] == 0] = 0
        Image.fromarray((res * 255).astype(np.uint8)).save(os.path.join(out, seq, os.path.basename(f)), compress_level=3)
    print(seq, len(frames), "train frames graded")
