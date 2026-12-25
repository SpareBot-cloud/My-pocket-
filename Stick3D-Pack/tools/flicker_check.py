#!/usr/bin/env python3
"""usage: flicker_check.py video.mp4 [out_dir]  -- finds spots that flip back and forth (A-B-A-B) on the FINISHED video:
blinking faces, popping layers, jitter. Prints time + box per suspect and saves strips of consecutive frames to look at.
Talking mouths and fast particles can show up too: LOOK at every strip before delivering."""
import sys, os, subprocess
import numpy as np
from PIL import Image, ImageDraw
W, H, FPS, B = 360, 640, 30, 8
CAP = (425, 525)  # caption band (changes on purpose)
def main(path, out="/tmp/flicker"):
    os.makedirs(out, exist_ok=True)
    p = subprocess.Popen(["ffmpeg", "-loglevel", "error", "-i", path, "-vf", f"fps={FPS},scale={W}:{H}", "-f", "rawvideo", "-pix_fmt", "gray", "-"], stdout=subprocess.PIPE)
    frames = []
    while True:
        b = p.stdout.read(W * H)
        if len(b) < W * H: break
        frames.append(np.frombuffer(b, np.uint8).reshape(H, W))
    n, gh, gw = len(frames), H // B, W // B
    small = np.stack(frames).astype(np.int16)
    def diff(i, j): return np.abs(small[i] - small[j]).reshape(gh, B, gw, B).mean((1, 3))
    back = np.zeros((n, gh, gw), bool)  # block returned to an earlier look after being clearly different
    d1 = [None] + [diff(i, i - 1) for i in range(1, n)]
    for i in range(2, n):
        jump = d1[i] > 14
        if not jump.any(): continue
        for m in range(max(0, i - 10), i - 1):
            back[i] |= jump & (diff(i, m) < 5) & (diff(i - 1, m) > 14)
    back[:, CAP[0] // B:CAP[1] // B + 1] = False
    hot = np.zeros_like(back)
    for i in range(n):
        hot[i] = back[max(0, i - 30):i + 1].sum(0) >= 3
    spans = []
    for i in range(n):
        if hot[i].sum() < 2: continue  # ignore a lone block
        ys, xs = np.nonzero(hot[i]); box = [xs.min() * B, ys.min() * B, (xs.max() + 1) * B, (ys.max() + 1) * B]
        if spans and i - spans[-1][1] <= 15:
            s = spans[-1]; s[1] = i; s[2] = [min(s[2][0], box[0]), min(s[2][1], box[1]), max(s[2][2], box[2]), max(s[2][3], box[3])]; s[3] = max(s[3], int(hot[i].sum()))
        else: spans.append([i, i, box, int(hot[i].sum())])
    print(f"{n} frames, {len(spans)} suspect spots")
    for k, (a, b, box, blocks) in enumerate(spans):
        print(f"{k:02d}  {a / FPS:6.2f}-{b / FPS:6.2f}s  x{box[0] * 3}-{box[2] * 3} y{box[1] * 3}-{box[3] * 3} (1080x1920)  blocks={blocks}")
        x0, y0, x1, y1 = max(0, box[0] - 16), max(0, box[1] - 16), min(W, box[2] + 16), min(H, box[3] + 16)
        start = max(0, a - 20); pick = range(start, min(n, start + 24), 2)
        cw, ch = x1 - x0, y1 - y0; z = 160 / max(cw, ch)
        strip = Image.new("L", (int(cw * z) * 12, int(ch * z)), 255)
        for j, f in enumerate(pick):
            strip.paste(Image.fromarray(frames[f][y0:y1, x0:x1]).resize((int(cw * z), int(ch * z))), (j * int(cw * z), 0))
        ImageDraw.Draw(strip).text((3, 2), f"{k:02d} {a / FPS:.2f}s", fill=255)
        strip.save(os.path.join(out, f"{k:02d}.png"))
    return len(spans)
if __name__ == "__main__": main(*sys.argv[1:3])
