# Final frames of the mountain rack-railway Short without flicker: the camera of a shot is held, the background is rendered ONCE (the plate) and only the
# pixels of the moving things (train, gears, flag, wavers) are rendered per frame and laid over it; push-ins are 2D zooms in the comp. Shots G and I push
# through the machinery with real camera moves, so their moving part is rendered as full frames.
# usage: python pilplate.py <ABS outdir> <shot>      env PCT SMP (plate) MSMP (moving frames) FPSX (scale the frame rate)   -- resumable, writes <shot>_<t>.jpg/.json
import os, sys, json, math, time
import numpy as np
import bpy
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view
from PIL import Image, ImageFilter
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pilatusshots as S, pilatuspeople as PP, jetscene as JS, kfrun
sys.path.insert(1, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "tools")); from pil_warp import moved
#        t0     t1    fps  held camera time (None = true camera until HOLD_FROM)
PLAN = {"A": (0.0, 1.5, 20, 0.75), "G": (1.46, 2.76, 15, None), "B": (2.72, 4.36, 15, 3.6), "B2": (4.32, 5.92, 30, 5.2), "C": (5.88, 8.84, 10, 7.2), "D": (8.80, 11.06, 15, 10.3), "E": (11.02, 13.6, 0, 12.4), "F": (13.56, 15.24, 30, 14.9),
        "H": (15.20, 18.38, 12, 17.4), "W": (18.34, 21.24, 7.5, 20.0), "I": (21.20, 23.70, 15, None), "J": (23.66, 26.40, 15, 25.4), "K": (26.36, 29.42, 15, 28.4), "L": (29.38, 29.90, 15, 29.9)}
HOLD_FROM = {"G": 9e9, "I": 22.60}; FG = {"E", "F"}; EDGE = 36

def state(): return {o.name: tuple(round(v, 4) for row in o.matrix_world for v in row) for o in bpy.data.objects if o.type == "MESH" and not o.name.startswith("tuft")}
MSCALE = {"C": 0.75, "D": 0.75, "G": 0.75, "H": 0.75, "I": 0.85}      # machinery that fills the frame: moving parts at a lower size, scaled up (they are motion-blurred anyway); the still plate stays full size
def render(sc, path, k=1.0):
    p0 = sc.render.resolution_percentage; full = (round(sc.render.resolution_x * p0 / 100), round(sc.render.resolution_y * p0 / 100)); sc.render.resolution_percentage = round(p0 * k); sc.render.image_settings.file_format = "PNG"; sc.render.filepath = path; bpy.ops.render.render(write_still=True)
    im = Image.open(path).convert("RGB"); im = im if im.size == full else im.resize(full, Image.LANCZOS); a = np.asarray(im, np.int16); os.remove(path); sc.render.resolution_percentage = p0; return a
def boxes(sc, cam, objs, sun):
    """border (0..1, y up) around the moving things and the shadows they throw on the rock face behind them"""
    xs, ys = [], []
    for o in objs:
        for c in o.bound_box:
            p = o.matrix_world @ Vector(c); pts = [p]
            if sun.y > 0.05 and p.y > -1.9: pts.append(p - sun * ((p.y + 1.9) / sun.y))
            for q in (world_to_camera_view(sc, cam, x) for x in pts):
                if q.z > 0: xs.append(min(1.2, max(-0.2, q.x))); ys.append(min(1.2, max(-0.2, q.y)))
    if not xs: return None
    b = (max(0.0, min(xs) - 0.06), min(1.0, max(xs) + 0.06), max(0.0, min(ys) - 0.05), min(1.0, max(ys) + 0.04)); return b if b[1] > b[0] and b[3] > b[2] else None

def main():
    out, shot = sys.argv[1], sys.argv[2]; os.makedirs(out, exist_ok=True); T0 = time.time(); t0, t1, fps, tref = PLAN[shot]; fps = fps * float(os.environ.get("FPSX", "1")); C = S.C; build, pose, _ = S.SHOTS[shot]; C.shot = shot; build(); sc, cam = C.sc, C.cam
    if shot == "W":                                       # the snow streaks are drawn in the comp
        for f in C.fl: f[0].hide_render = True
        C.fl = []
    if os.environ.get("ONLYFLAG"):                        # the waving flag alone (its fold shadows cannot be guessed between two frames), 30 a second with alpha -> pil_seq_post.py lays it over the pictures
        cam_t = float(os.environ.get("CAMT", tref or t0)); pose(shot, cam_t); S.look = lambda *a, **k: None; sc.render.film_transparent = True; sc.cycles.samples = 24; sc.render.image_settings.file_format = "PNG"; sc.render.image_settings.color_mode = "RGBA"
        for o in bpy.data.objects: o.hide_render = o.type != "LIGHT" and o is not C.flag
        bpy.context.view_layer.update(); b = boxes(sc, cam, [C.flag], Vector((0, 0, 1))); r = sc.render; r.use_border, r.use_crop_to_border = True, False; r.border_min_x, r.border_max_x, r.border_min_y, r.border_max_y = b
        for i in range(int((t1 - t0) * 30 + 1e-6) + 1): t = t0 + i / 30; C.TP.flag_pose(C.flag, t); bpy.context.view_layer.update(); sc.render.filepath = os.path.join(out, f"{shot}_{t:07.3f}.png"); bpy.ops.render.render(write_still=True)
        print("FLAG", round(time.time() - T0, 1), "s", flush=True); return
    smp, msmp = sc.cycles.samples, int(os.environ.get("MSMP", "10")); sun = (C.sun.matrix_world.to_3x3() @ Vector((0, 0, 1))).normalized() if hasattr(C, "sun") else Vector((0, 0, 1)); print("BUILD", round(time.time() - T0, 1), "s", flush=True)
    name = lambda t: os.path.join(out, f"{shot}_{t:07.3f}.jpg")
    times = [t0] if not fps else [round(t0 + i / fps, 4) for i in range(int((t1 - t0) * fps + 1e-6) + 1)] + ([t1] if shot == "L" else []); times = sorted(map(float, os.environ["TIMES"].split())) if os.environ.get("TIMES") else times; todo = [t for t in times if not os.path.exists(name(t)) or os.environ.get("REDO")]
    def save(a, t):
        f = name(t); JS.cam_json(f.replace(".jpg", ".json")); Image.fromarray(a.astype(np.uint8)).save(f + ".part", "JPEG", quality=95); os.replace(f + ".part", f); print("DONE", os.path.basename(f), round(time.time() - T0, 1), "s", flush=True)
    def fg(t):
        if shot in FG: kfrun.fg_pass(sc, name(t).replace(".jpg", "_fg.png"))
    hold = HOLD_FROM.get(shot, -1.0)
    for t in [t for t in todo if t < hold]: sc.cycles.samples = msmp; pose(shot, t); a = render(sc, os.path.join(out, f"{shot}_tmp.png"), MSCALE.get(shot, 1.0)); save(a, t)      # real camera move
    todo = [t for t in todo if t >= hold]
    if not todo: return
    tref = tref if tref is not None else hold; pose(shot, tref); bpy.context.view_layer.update(); S.look = lambda *a, **k: None          # from here on the camera stays
    seen = set()
    if fps:
        a = None
        for i in range(9):
            pose(shot, max(hold, t0) + (t1 - max(hold, t0)) * i / 8); bpy.context.view_layer.update(); b = state(); seen |= {k for k in b if a and a.get(k) != b[k]}; a = b
    moving = [bpy.data.objects[k] for k in seen] + ([C.flag] if hasattr(C, "flag") else []) + [o for o, im, i, anim in PP.CARDS if anim and o.name not in seen]; print("MOVING", len(moving), flush=True)
    pose(shot, tref); bpy.context.view_layer.update(); hid = [(o, o.hide_render) for o in moving]
    if fps:
        pf = os.path.join(out, f"{shot}.plate.png")
        if os.path.exists(pf): plate = np.asarray(Image.open(pf).convert("RGB"), np.int16)
        else:
            for o, _h in hid: o.hide_render = True
            sc.cycles.samples = smp; plate = render(sc, os.path.join(out, f"{shot}_tmp.png")); Image.fromarray(plate.astype(np.uint8)).save(pf)
            for o, h in hid: o.hide_render = h
        print("PLATE", round(time.time() - T0, 1), "s", flush=True)
    last = None
    for t in todo:
        pose(shot, t); bpy.context.view_layer.update()
        if not fps: a = render(sc, os.path.join(out, f"{shot}_tmp.png")); fg(t); save(a, t); continue
        st = state(); key = tuple(st[o.name] for o in moving)
        if last and last[0] == key and not hasattr(C, "flag"):                          # nothing moved since the last frame: same picture
            if shot in FG: import shutil; shutil.copy(last[2].replace(".jpg", "_fg.png"), name(t).replace(".jpg", "_fg.png"))
            save(last[1], t); continue
        bx = boxes(sc, cam, moving, sun)
        if not bx: save(plate, t); continue
        r = sc.render; sc.cycles.samples = msmp; r.use_border, r.use_crop_to_border = True, False; r.border_min_x, r.border_max_x, r.border_min_y, r.border_max_y = bx; a = render(sc, os.path.join(out, f"{shot}_tmp.png"), MSCALE.get(shot, 1.0)); r.use_border = False
        H, Wd = a.shape[:2]; e = round(EDGE * Wd / 1080); x0, x1 = int(bx[0] * Wd) + (e if bx[0] > 0 else 0), int(bx[1] * Wd) - (e if bx[1] < 1 else 0); y0, y1 = int((1 - bx[3]) * H) + (e if bx[3] < 1 else 0), int((1 - bx[2]) * H) - (e if bx[2] > 0 else 0)
        d = np.zeros((H, Wd), np.uint8); A, B = (q[y0:y1, x0:x1].astype(np.float32) / 255 for q in (a, plate)); g = (Wd / max(1, x1 - x0)) ** 2; d[y0:y1, x0:x1] = np.maximum(moved(A, B, 0.024, 250 * g), moved(A, B, 0.12, 8 * g)); m = Image.fromarray(d).filter(ImageFilter.MaxFilter(5)).filter(ImageFilter.GaussianBlur(3)); w = np.asarray(m, np.float32)[..., None] / 255.0
        comp = (plate + (a - plate) * w).round(); fg(t); save(comp, t); last = (key, comp, name(t)); print("  box", round((bx[1] - bx[0]) * (bx[3] - bx[2]), 2), flush=True)

if __name__ == "__main__": main()
