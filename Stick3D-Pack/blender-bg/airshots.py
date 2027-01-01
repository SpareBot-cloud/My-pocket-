# Shot list of the invisible airport Short + preview / frame loop.
# usage: python airshots.py <ABS outdir> <shot> [t ...]        env PCT SMP FPS   (no times = the whole shot at FPS frames a second; existing frames are skipped)
# Every frame: <shot>_<t>.png + .npz (distance, camera) for tools/air_post.py (mist, haze, glow).
import os, sys, time, math, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, bpy
import airkit as A, dolkit as K
SHOTS = {"S1": (0.0, 2.75, "airfield", "s1"), "S2": (2.75, 5.0, "airbank", "s2"), "S3": (5.0, 9.23, "airoffice", "s3"), "S4": (9.23, 15.0, "airoffice", "s4"), "S5": (15.0, 18.45, "airbank", "s5"), "S6": (18.45, 22.15, "airbank", "s6"), "S7": (22.15, 24.1, "airoffice", "s7"), "S8a": (24.1, 25.3, "airoffice", "s8a"), "S8b": (25.3, 27.65, "airisland", "s8b"), "S9": (27.65, 31.55, "airjail", "s9"), "S10": (31.55, 34.1, "airfield", "s10"), "S11": (34.1, 39.05, "airoffice", "s11"), "S12": (39.05, 43.65, "airfield", "s12")}
MIST = 3000.0; CH = ("location", "rotation_euler", "scale")
def grab(path):
    import OpenEXR
    sc, r = K.sc, K.sc.render; bpy.ops.render.render(write_still=False); im = bpy.data.images["Render Result"]; q = r.image_settings; q.media_type = "IMAGE"; q.file_format = "PNG"; q.color_depth = "8"; q.color_mode = "RGB"; q.compression = 15; im.save_render(path + ".tmp.png", scene=sc); q.media_type = "MULTI_LAYER_IMAGE"; q.file_format = "OPEN_EXR_MULTILAYER"; q.color_depth = "32"; im.save_render(path + ".exr", scene=sc)
    f = OpenEXR.File(path + ".exr"); p = [p for p in f.parts if "Mist" in p.name()][0]; a = list(p.channels.values())[0].pixels * MIST; np.savez_compressed(path + ".npz", z=np.asarray(a, np.float16), M=np.array(K.cam.matrix_world), lens=K.cam.data.lens, glow=np.array(list(K.sc["glow"]) if "glow" in K.sc else [0, 0, 0, 1, 0], float)); os.remove(path + ".exr"); q.media_type = "IMAGE"; os.replace(path + ".tmp.png", path + ".png")
def snap(): return {o.name: tuple(tuple(getattr(o, c)) for c in CH) for o in bpy.data.objects if (not o.hide_render or o.type == "EMPTY") and o.rotation_mode == "XYZ"}
def keyed(pose, t, dt, shutter=0.5):
    """pose at t with motion blur: what moves gets keys at t - dt, t, t + dt; angles are unwound"""
    sc = K.sc; sc.render.use_motion_blur = True; sc.render.motion_blur_shutter = shutter; sc.frame_start, sc.frame_end = 0, 2; st = []
    for a in [a for a in bpy.data.actions if a.name.startswith("mb_")]: bpy.data.actions.remove(a)
    for tt in (t - dt, t + dt, t): pose(tt); K.show_cards(); bpy.context.view_layer.update(); st.append(snap())
    st = [st[0], st[2], st[1]]
    for n in st[1]:
        if n not in st[0] or n not in st[2] or all(max(abs(p - q) for p, q in zip(st[i][n][c], st[1][n][c])) < 1e-6 for c in range(3) for i in (0, 2)): continue
        o = bpy.data.objects[n]; mid = st[1][n]
        for f in (0, 1, 2):
            v = st[f][n]; o.location = v[0]; o.rotation_euler = [m + (q - m + math.pi) % (2 * math.pi) - math.pi for q, m in zip(v[1], mid[1])]; o.scale = v[2]
            for c in CH: o.keyframe_insert(c, frame=f)
        o.animation_data.action.name = "mb_" + n
    sc.frame_set(1); bpy.context.view_layer.update()
def main():
    out, shot = sys.argv[1], sys.argv[2]; t0, t1, mod, fn = SHOTS[shot]; os.makedirs(out, exist_ok=True); T0 = time.time(); fps = float(os.environ.get("FPS", 15)); times = [float(x) for x in sys.argv[3:]] or [round(t0 + i / fps, 4) for i in range(int((t1 - t0) * fps + 0.999))]
    if os.environ.get("PART"): i, n = map(int, os.environ["PART"].split("/")); times = times[i::n]
    todo = [(t, f"{out}/{shot}_{t:07.3f}") for t in times]; todo = [q for q in todo if not os.path.exists(q[1] + ".png")]
    if not todo: return
    K.setup(); K.cam = None; sc = K.sc; sc.view_layers[0].use_pass_mist = True; pose = getattr(__import__(mod), fn)(); w = sc.world.mist_settings; w.start, w.depth, w.falloff = 0.0, MIST, "LINEAR"; specs = []; blur = getattr(pose, "blur", 0.0); K.DRY = True
    for t, _ in todo:
        for tt in ((t, t - 1 / 30, t + 1 / 30) if blur else (t,)): pose(tt); specs += [p.spec for p in K.PEOPLE if p.spec]
    K.DRY = False; K.draw_cards(specs); print("BUILD", round(time.time() - T0, 1), flush=True)
    for t, f in todo:
        if os.path.exists(f + ".png"): continue   # a second program working from the other end got there first
        if blur: keyed(pose, t, 1 / 30, blur)
        else: pose(t); K.show_cards(); bpy.context.view_layer.update()
        grab(f); print("DONE", os.path.basename(f), round(time.time() - T0, 1), "s", flush=True)
if __name__ == "__main__": main()
