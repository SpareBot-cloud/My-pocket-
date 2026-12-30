# Final frames of the gravel-railroad Short. Shots with a held camera: the background is rendered ONCE (the plate), only the moving pixels (people cards) are rendered per frame
# and laid over it (no flicker); push-ins are 2D zooms in the comp. Shots with a moving train or camera: true frames with motion blur, 30 a second.
# usage: python grvplate.py <ABS outdir> <shot>      env PCT SMP (plate / full frames) MSMP (box frames)   -- resumable, writes <shot>_<t>.jpg
import os, sys, json, time
import numpy as np
import bpy
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view
from PIL import Image, ImageFilter
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import grvshots2 as T, grvpeople as PP
sys.path.insert(1, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "tools")); from pil_warp import moved
C = T.C; EDGE = 36; FULL_SCALE = float(os.environ.get("FSCALE", "0.8"))

def state(): return {o.name: tuple(round(v, 4) for row in o.matrix_world for v in row) + (o.hide_render,) for o in bpy.data.objects if o.type == "MESH" and not o.name.startswith("tuft")}
def render(sc, path, k=1.0):
    p0 = sc.render.resolution_percentage; full = (round(sc.render.resolution_x * p0 / 100), round(sc.render.resolution_y * p0 / 100)); sc.render.resolution_percentage = round(p0 * k); sc.render.image_settings.file_format = "PNG"; sc.render.filepath = path
    bpy.ops.render.render(write_still=True); im = Image.open(path).convert("RGB"); im = im if im.size == full else im.resize(full, Image.LANCZOS); a = np.asarray(im, np.int16); os.remove(path); sc.render.resolution_percentage = p0; return a
def boxes(sc, cam, objs):
    xs, ys = [], []
    for o in objs:
        for c in o.bound_box:
            p = o.matrix_world @ Vector(c)
            for q in (world_to_camera_view(sc, cam, p), world_to_camera_view(sc, cam, p - Vector((0, 0, 0.6)))):
                if q.z > 0: xs.append(min(1.2, max(-0.2, q.x))); ys.append(min(1.2, max(-0.2, q.y)))
    if not xs: return None
    b = (max(0.0, min(xs) - 0.10), min(1.0, max(xs) + 0.10), max(0.0, min(ys) - 0.10), min(1.0, max(ys) + 0.06)); return b if b[1] > b[0] and b[3] > b[2] else None

def main():
    out, shot = sys.argv[1], sys.argv[2]; os.makedirs(out, exist_ok=True); T0 = time.time(); S = T.make(shot); t0, t1, fps = S["t0"], S["t1"], S["fps"]; sc, cam = C.sc, C.cam
    msmp, smp = int(os.environ.get("MSMP", "10")), sc.cycles.samples; print("BUILD", round(time.time() - T0, 1), "s", flush=True)
    name = lambda t: os.path.join(out, f"{shot}_{t:07.3f}.jpg")
    times = [round(t0 + i / fps, 4) for i in range(int((t1 - t0) * fps - 1e-6) + 1)]
    if os.environ.get("TIMES"): times = sorted(map(float, os.environ["TIMES"].split()))
    todo = [t for t in times if not os.path.exists(name(t))]
    def save(a, t): f = name(t); Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).save(f + ".part", "JPEG", quality=95); os.replace(f + ".part", f); print("DONE", os.path.basename(f), round(time.time() - T0, 1), "s", flush=True)
    if not todo: return
    if S["mode"] == "full":
        for t in todo: T.keyed(t); sc.cycles.samples = smp; bpy.context.view_layer.update(); a = render(sc, os.path.join(out, f"{shot}_tmp.png"), FULL_SCALE); save(a, t)
        return
    seen = set(); a = None
    for i in range(9):
        C.pose(t0 + (t1 - t0) * i / 8); bpy.context.view_layer.update(); b = state(); seen |= {k for k in b if a and a.get(k) != b[k]}; a = b
    cardobj = {o.name: (o, im, anim) for o, im, i, anim in PP.CARDS}; others = [k for k in seen if k not in cardobj]
    if others: print("WARNING: non-card movers (camera not held?)", len(others), others[:4], flush=True)
    moving = [o for o in dict.fromkeys([cardobj[k][0] for k in seen if k in cardobj] + [o for o, im, i, anim in PP.CARDS if anim])]; print("MOVING", len(moving), flush=True)
    C.pose(t0); bpy.context.view_layer.update(); pf = os.path.join(out, f"{shot}.plate.png")
    if os.path.exists(pf): plate = np.asarray(Image.open(pf).convert("RGB"), np.int16)
    else:
        for o in moving: o.hide_render = True
        sc.cycles.samples = smp; plate = render(sc, os.path.join(out, f"{shot}_tmp.png")); Image.fromarray(plate.astype(np.uint8)).save(pf)
    for o in moving: o.hide_render = False
    print("PLATE", round(time.time() - T0, 1), "s", flush=True); cache = {}; plate_f = plate.astype(np.float32)
    def mkpatch(o):
        """one person in one pose, rendered alone in a small box: (y0, y1, x0, x1, picture, mask) -- every pose is rendered once and reused all through the shot"""
        saved = [(m, m.hide_render) for m in moving]
        for m in moving: m.hide_render = m is not o
        bx = boxes(sc, cam, [o]); res = None
        if bx:
            r = sc.render; sc.cycles.samples = msmp; r.use_border, r.use_crop_to_border = True, False; r.border_min_x, r.border_max_x, r.border_min_y, r.border_max_y = bx
            a = render(sc, os.path.join(out, f"{shot}_tmp.png")); r.use_border = False; sc.cycles.samples = smp
            H, Wd = a.shape[:2]; e = round(EDGE * Wd / 1080); x0, x1 = int(bx[0] * Wd) + (e if bx[0] > 0 else 0), int(bx[1] * Wd) - (e if bx[1] < 1 else 0); y0, y1 = int((1 - bx[3]) * H) + (e if bx[3] < 1 else 0), int((1 - bx[2]) * H) - (e if bx[2] > 0 else 0)
            d = np.zeros((H, Wd), np.uint8); A, B = (q[y0:y1, x0:x1].astype(np.float32) / 255 for q in (a, plate)); g = (Wd / max(1, x1 - x0)) ** 2; d[y0:y1, x0:x1] = np.maximum(moved(A, B, 0.024, 250 * g), moved(A, B, 0.12, 8 * g))
            m = Image.fromarray(d).filter(ImageFilter.MaxFilter(5)).filter(ImageFilter.GaussianBlur(3)); w = np.asarray(m, np.float32)[..., None] / 255.0; res = (y0, y1, x0, x1, a[y0:y1, x0:x1].astype(np.float32), w[y0:y1, x0:x1])
        for m, h in saved: m.hide_render = h
        return res
    for t in todo:
        C.pose(t); bpy.context.view_layer.update(); comp = plate_f.copy(); cl = cam.matrix_world.translation
        for o in sorted([o for o in moving if not o.hide_render], key=lambda o: -(o.matrix_world.translation - cl).length):
            key = (o.name, cardobj[o.name][1].image.filepath, tuple(round(v, 3) for row in o.matrix_world for v in row))
            if key not in cache: cache[key] = mkpatch(o); print("PATCH", len(cache), round(time.time() - T0, 1), "s", flush=True)
            p = cache[key]
            if p: y0, y1, x0, x1, pa, pw = p; comp[y0:y1, x0:x1] = comp[y0:y1, x0:x1] * (1 - pw) + pa * pw
        save(comp.round(), t)
if __name__ == "__main__": main()
