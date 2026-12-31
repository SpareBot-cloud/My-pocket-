# Final frames of the blastpipe Short (raw picture + distance + camera; steam, mist, fire and the film look come afterwards from tools/bls_post.py).
#   full  true frames with motion blur, 15 a second (tools/bls_post.py makes the pictures in between from the distance and the camera)
#   held  the camera stands still: background once (the plate), every pose of a card once in its own small box
#   cab   camera fixed on the footplate: whole picture once, then only the windows and the people again and again, 15 a second
# usage: python blsplate.py <ABS outdir> <shot>     env PCT SMP (frames, plate) MSMP (small boxes) TIMES     resumable: <shot>_<t>.png/.npz, <shot>.json
import os, sys, json, time, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
import bpy
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view
from PIL import Image
import blsshots as X, blscore as K
from blscore import C
CH = ("location", "rotation_euler", "scale")
def snap(): return {o.name: tuple(tuple(getattr(o, c)) for c in CH) for o in bpy.data.objects if not o.hide_render or o.type == "EMPTY"}
def keyed(t, dt, shutter=0.55):
    """pose at t with motion blur: everything that moves gets keys at t - dt, t, t + dt; angles are unwound so that nothing spins the long way round"""
    sc = C.sc; sc.render.use_motion_blur = True; sc.render.motion_blur_shutter = shutter; sc.frame_start, sc.frame_end = 0, 2; st = []
    for a in [a for a in bpy.data.actions if a.name.startswith("mb_")]: bpy.data.actions.remove(a)
    for tt in (t - dt, t, t + dt): K.pose(tt); bpy.context.view_layer.update(); st.append(snap())
    for n in st[1]:
        if n not in st[0] or n not in st[2] or all(max(abs(p - q) for p, q in zip(st[0][n][c], st[2][n][c])) < 1e-6 and max(abs(p - q) for p, q in zip(st[0][n][c], st[1][n][c])) < 1e-6 for c in range(3)): continue
        o = bpy.data.objects[n]; mid = st[1][n]
        for f in (0, 1, 2):
            v = st[f][n]; o.location = v[0]; o.rotation_euler = [m + (q - m + math.pi) % (2 * math.pi) - math.pi for q, m in zip(v[1], mid[1])]; o.keyframe_insert("location", frame=f); o.keyframe_insert("rotation_euler", frame=f)
        o.animation_data.action.name = "mb_" + n
    sc.frame_set(1); bpy.context.view_layer.update()
def box_of(objs, pad=0.02):
    """picture box (x0, x1, y0, y1 from below, 0..1) round some objects"""
    xs, ys = [], []
    for o in objs:
        for c in o.bound_box:
            q = world_to_camera_view(C.sc, C.cam, o.matrix_world @ Vector(c))
            if q.z > 0: xs.append(q.x); ys.append(q.y)
    b = (max(0.0, min(xs) - pad), min(1.0, max(xs) + pad), max(0.0, min(ys) - pad), min(1.0, max(ys) + pad)); return b if b[1] > b[0] and b[3] > b[2] else None
def read(p): return np.asarray(Image.open(p + ".png").convert("RGB")), np.load(p + ".npz")["z"]
def region(b, tmp, smp):
    """render only the box; returns slices + picture + distance"""
    r = C.sc.render; s0 = C.sc.cycles.samples; C.sc.cycles.samples = smp; r.use_border, r.use_crop_to_border = True, False; r.border_min_x, r.border_max_x, r.border_min_y, r.border_max_y = b; X.grab(tmp); r.use_border = False; C.sc.cycles.samples = s0; a, z = read(tmp); H, W = a.shape[:2]
    e = 2; ys = slice(int((1 - b[3]) * H) + (e if b[3] < 1 else 0), int((1 - b[2]) * H) - (e if b[2] > 0 else 0)); xs = slice(int(b[0] * W) + (e if b[0] > 0 else 0), int(b[1] * W) - (e if b[1] < 1 else 0)); return ys, xs, a[ys, xs], z[ys, xs]
def main():
    out, name = sys.argv[1], sys.argv[2]; os.makedirs(out, exist_ok=True); T = time.time(); S = X.make(name); t0, t1, fps, mode = S["t0"], S["t1"], S["fps"], S["mode"]; sc = C.sc; msmp = int(os.environ.get("MSMP", "20")); tmp = f"{out}/.{name}_tmp"; print("BUILD", round(time.time() - T, 1), flush=True)
    times = [round(t0 + i / fps, 3) for i in range(int(math.ceil((t1 - t0) * fps)) + 1)]; tj = sorted(set(times) | {round(t0 + i / 30, 3) for i in range(int((t1 - t0) * 30) + 3)}); path = lambda t: f"{out}/{name}_{t:07.3f}"
    if not os.path.exists(f"{out}/{name}.json"): json.dump(dict(name=name, mode=mode, fps=fps, t0=t0, t1=t1, emit=K.meta(t0, t1), look=C.look, frames={f"{t:07.3f}": K.camjson(t) for t in tj}), open(f"{out}/{name}.json", "w"))
    if os.environ.get("FPS"): f_ = float(os.environ["FPS"]); times = sorted({round(t0 + i / f_, 3) for i in range(int((t1 - t0) * f_) + 1)} | {times[-1]})     # calm wide shots need fewer true pictures: bls_post.py --seq fills in between
    if os.environ.get("TIMES"): times = [float(v) for v in os.environ["TIMES"].split()]
    todo = [t for t in times if not os.path.exists(path(t) + ".npz")]; keep = lambda t: (os.replace(tmp + ".png", path(t) + ".png"), os.replace(tmp + ".npz", path(t) + ".npz"), print("DONE", name, t, round(time.time() - T, 1), flush=True))
    def put(t, a, z): Image.fromarray(a).save(tmp + ".png"); np.savez_compressed(tmp + ".npz", z=z); keep(t)
    if mode == "full":
        for t in todo: keyed(t, 1 / fps); X.grab(tmp); keep(t)
        return
    K.pose(t0); bpy.context.view_layer.update(); pf = f"{out}/{name}.plate"
    if not os.path.exists(pf + ".npz"):
        s0 = sc.cycles.samples; sc.cycles.samples = int(os.environ.get("PSMP", "40"))
        if mode == "held": [setattr(q["o"], "hide_render", True) for q in C.people]
        X.grab(pf); sc.cycles.samples = s0; [setattr(q["o"], "hide_render", False) for q in C.people]
    def lay(a, z, r):
        """put a box into the picture with soft edges, so no box line shows"""
        ys, xs, ra, rz = r; h, w = rz.shape; y, x = np.minimum(np.arange(h), np.arange(h)[::-1]), np.minimum(np.arange(w), np.arange(w)[::-1]); m = np.clip((np.minimum(y[:, None], x[None]) + 1) / 9.0, 0, 1)[..., None]; a[ys, xs] = (a[ys, xs] * (1 - m) + ra * m + 0.5).astype(np.uint8); z[ys, xs] = rz
    P, Z = read(pf); print("PLATE", round(time.time() - T, 1), flush=True); cache = {}
    for t in todo:
        if mode == "cab": keyed(t, 1 / fps)                                                             # the world outside streaks by, the cab moves with the camera and stays sharp
        else: K.pose(t); bpy.context.view_layer.update()
        a, z = P.copy(), Z.copy()
        if mode == "held":
            movers = [q["o"] for q in C.people] + [o for o in getattr(C, "extra", []) if not o.hide_render]; key = tuple(q["im"].image.filepath for q in C.people) + tuple(o.name for o in movers)
            if key not in cache: b = box_of(movers, 0.03) if movers else None; cache[key] = region(b, tmp, msmp) if b else None; print("POSE", len(cache), round(time.time() - T, 1), flush=True)
            if cache[key]: lay(a, z, cache[key])
        else:
            key = tuple(q["im"].image.filepath for q in C.people)                                        # twelve looping poses: each is rendered once; windows and gauges every time, on top
            if key not in cache: cache[key] = region(box_of([q["o"] for q in C.people], 0.02), tmp, msmp)
            lay(a, z, cache[key])
            for b in C.windows: lay(a, z, region(b, tmp, msmp))
        put(t, a, z)
if __name__ == "__main__": main()
