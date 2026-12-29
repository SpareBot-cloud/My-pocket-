# Ground that cannot flicker: the camera of a world shot is held still, the background is rendered ONCE (the plate) with real grass, and only the
# pixels of the moving things (train, dust, birds) are rendered per frame and laid over it. The push-ins are done in the comp (2D zoom).
# usage: python kfplate.py <outdir> <shot> [fps]   env PCT SMP        (static shots write one frame + camera JSON)
import sys, os, json, math, time, random
import numpy as np
import bpy
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view
from PIL import Image, ImageFilter
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kfshots as K, kfworld as W, kfgrass, kfvillage as VL, jetscene as JS

T = {"A": (0.0, 0.87), "X": (0.87, 3.0), "V": (2.40, 3.70), "P": (3.73, 6.50), "E": (6.56, 8.43), "T": (18.30, 20.90), "D": (35.91, 37.95), "F": (43.98, 45.35), "S1": (30.08, 33.55), "S4": (45.35, 47.0)}
REF = {"A": 0.45, "X": 1.6, "V": 2.9, "P": 4.8, "E": 7.4, "T": 19.6, "D": 36.9, "F": 44.6, "S1": 31.5, "S4": 45.6}        # the camera pose that is held
FPS = {"A": 20, "X": 15, "E": 24, "T": 24, "F": 15, "S1": 30, "S4": 30}                                               # moving shots only

NEAR = {"V": 70.0, "P": 45.0, "D": 30.0}

def state():
    return {o.name: (tuple(round(v, 4) for row in o.matrix_world for v in row), o.hide_render) for o in bpy.context.scene.collection.objects if o.type not in ("CAMERA", "LIGHT")}

def render(sc, path):
    sc.render.image_settings.file_format = "PNG"; sc.render.filepath = path; bpy.ops.render.render(write_still=True)
    a = np.asarray(Image.open(path).convert("RGB"), np.int16); os.remove(path); return a

def boxes(sc, cam, objs, mirror=False):
    """border (0..1, y up) around the things that are visible now, with room for their shadows"""
    xs, ys = [], []
    for o in objs:
        if o.hide_render: continue
        obs = [o] if o.type == "MESH" else []
        obs += [c for c in o.children_recursive if c.type == "MESH" and not c.hide_render]
        if o.instance_type == "COLLECTION" and o.instance_collection:
            for m in o.instance_collection.all_objects:
                if m.type == "MESH": obs.append((o.matrix_world @ m.matrix_world, m))
        for m in obs:
            mw, ob = m if isinstance(m, tuple) else (m.matrix_world, m)
            for c in ob.bound_box:
                p = mw @ Vector(c)
                for pt in ((p, Vector((p.x, p.y, -p.z))) if mirror else (p,)):          # mirror: the reflection in the water
                    q = world_to_camera_view(sc, cam, pt)
                    if q.z > 0: xs.append(q.x); ys.append(q.y)
    if not xs: return None
    b = (max(0.0, min(xs) - 0.07), min(1.0, max(xs) + 0.07), max(0.0, min(ys) - 0.08), min(1.0, max(ys) + 0.05))
    return b if b[1] > b[0] and b[3] > b[2] else None

EDGE = 36
def inner(bx, Wd, H):
    """the part of the border that can be trusted (pixels), away from the denoiser's edge smudges; frame edges need no inset"""
    return (int(bx[0] * Wd) + (EDGE if bx[0] > 0 else 0), int(bx[1] * Wd) - (EDGE if bx[1] < 1 else 0), int((1 - bx[3]) * H) + (EDGE if bx[3] < 1 else 0), int((1 - bx[2]) * H) - (EDGE if bx[2] > 0 else 0))

def smear(sc, cam, a, plate, pose, shot, t):
    """motion blur for the dark diver in S1 (its shape must not be readable): average the changed pixels along its path on screen"""
    import kfstream
    def scr(tt):
        pose(shot, tt); bpy.context.view_layer.update(); p = kfstream.C.bird.matrix_world.translation.copy()
        vis = not kfstream.C.bird.children[0].hide_render; q = world_to_camera_view(sc, cam, p); H, Wd = a.shape[:2]
        return np.array([q.x * Wd, (1 - q.y) * H]), vis
    p0, v0 = scr(t - 1 / 60); p1, v1 = scr(t + 1 / 60); c, v = scr(t)
    if not (v0 and v1 and v): return a
    d = (p1 - p0) * 0.9; H, Wd = a.shape[:2]; R = 190
    x0, x1, y0, y1 = max(0, int(c[0]) - R), min(Wd, int(c[0]) + R), max(0, int(c[1]) - R), min(H, int(c[1]) + R)
    if x1 <= x0 or y1 <= y0: return a
    delta = (a - plate).astype(np.float32); acc = sum(np.roll(delta, (int(round(d[1] * s)), int(round(d[0] * s))), (0, 1)) for s in np.linspace(-0.5, 0.5, 11)) / 11.0
    out = a.astype(np.float32).copy(); out[y0:y1, x0:x1] = plate[y0:y1, x0:x1] + acc[y0:y1, x0:x1]
    return np.clip(out, 0, 255).round()

def setup(shot):
    """build the scene, scatter the grass, find what moves"""
    T0 = time.time()
    stream = shot.startswith("S")
    if stream: import kfstream; K.SHOTS.update(kfstream.SHOTS)
    W.DETILE = True; VL.HAZE, VL.TREE_LIGHT = 0.3, 0.42; build, pose, anch, cj = K.SHOTS[shot]; build(); ctx = kfstream.C if stream else K.C; sc = ctx.sc; cam = ctx.cam; tref = REF[shot]
    pose(shot, tref); bpy.context.view_layer.update()
    K.camera = lambda *a, **k: None                                                                  # the camera stays where the plate was taken
    if stream: kfstream.camera = lambda *a, **k: None
    west = shot in ("A", "E", "F", "T")
    n = 0 if stream else kfgrass.scatter(sc, cam, kfgrass.PATCHES, W.FLOOR + 0.25, west=west, ground_near=NEAR.get(shot, 0.0), yard=shot == "D")
    print("TUFTS", n, round(time.time() - T0, 1), "s", flush=True)
    t0, t1 = T[shot]; moving = []
    if stream: moving = kfstream.movers()
    elif shot in FPS:
        pose(shot, t0); bpy.context.view_layer.update(); a = state()
        seen = set()
        for tt in (t0 + (t1 - t0) * i / 6 for i in range(1, 7)):
            pose(shot, tt); bpy.context.view_layer.update(); b = state(); seen |= {k for k in b if a.get(k) != b[k]}
        moving = [bpy.data.objects[k] for k in sorted(seen) if not k.startswith("tuft")]
        moving = [o for o in moving if not (o.parent and o.parent.name in seen)]
    return pose, anch, cj, sc, cam, tref, stream, t0, t1, moving, T0

def main():
    out, shot = sys.argv[1], sys.argv[2]; os.makedirs(out, exist_ok=True)
    pose, anch, cj, sc, cam, tref, stream, t0, t1, moving, T0 = setup(shot)
    sc.render.use_persistent_data = True                                                             # keep the BVH of 100k+ tufts between frames
    pose(shot, tref); bpy.context.view_layer.update()
    hid = []
    for o in moving:
        for x in [o] + list(o.children_recursive): hid.append((x, x.hide_render)); x.hide_render = True
    plate = render(sc, os.path.join(out, f"{shot}_plate.png")); print("PLATE", round(time.time() - T0, 1), "s", flush=True)
    for x, h in hid: x.hide_render = h
    def save(a, t):
        f = os.path.join(out, f"{shot}_{t:07.3f}.jpg"); Image.fromarray(a.astype(np.uint8)).save(f, quality=95)
        if cj:
            jp = f.replace(".jpg", ".json"); JS.cam_json(jp)
            if anch: d = json.load(open(jp)); d.update(anch()); json.dump(d, open(jp, "w"))
        print("DONE", f, round(time.time() - T0, 1), "s", flush=True)
    if shot not in FPS:
        save(plate, t0); return
    fps = FPS[shot]
    for i in range(int((t1 - t0) * fps + 1e-6) + 1):
        t = round(t0 + i / fps, 4)
        if os.path.exists(os.path.join(out, f"{shot}_{t:07.3f}.jpg")) and not os.environ.get("REDO"): continue       # resumable
        pose(shot, t); bpy.context.view_layer.update(); bx = boxes(sc, cam, moving, stream)
        if not bx: save(plate, t); continue
        sc.render.use_border = True; sc.render.use_crop_to_border = False; sc.render.border_min_x, sc.render.border_max_x, sc.render.border_min_y, sc.render.border_max_y = bx
        a = render(sc, os.path.join(out, f"{shot}_tmp.png")); sc.render.use_border = False
        H, Wd = a.shape[:2]; x0, x1, y0, y1 = inner(bx, Wd, H)
        d = np.zeros((H, Wd), np.uint8); d[y0:y1, x0:x1] = (np.abs(a - plate)[y0:y1, x0:x1].max(2) > 7) * 255
        m = Image.fromarray(d).filter(ImageFilter.MedianFilter(3)).filter(ImageFilter.MaxFilter(9)).filter(ImageFilter.GaussianBlur(4))
        w = np.asarray(m, np.float32)[..., None] / 255.0; comp = (plate + (a - plate) * w).round()
        save(smear(sc, cam, comp, plate, pose, shot, t) if shot == "S1" else comp, t)

if __name__ == "__main__": main()
