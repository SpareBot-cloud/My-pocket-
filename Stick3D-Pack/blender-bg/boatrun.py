# Shared render loop for the Turbinia Short shot scripts: every frame is a pure function of story time t; motion blur = K sub-frames
# averaged in linear light (/255 first, then ^2.2). Camera JSON for the 2D overlays is written next to each frame when cam_json is on.
import boatcaus
import os, sys, time, json
import numpy as np
import bpy
from PIL import Image

def fg_pass(sc, path):
    """only the near-side rails on a clear background (object property near == -1): the 2D character is drawn between the frame and this layer"""
    prev = {o: o.hide_render for o in sc.objects}
    for o in sc.objects:
        if o.type not in ("LIGHT", "CAMERA"): o.hide_render = o.get("near") != -1
    sc.render.film_transparent = True; st = sc.render.image_settings; st.file_format = "PNG"; st.color_mode = "RGBA"; sc.render.filepath = path
    bpy.ops.render.render(write_still=True)
    sc.render.film_transparent = False; st.color_mode = "RGB"
    for o, h in prev.items(): o.hide_render = h

def run(out, shot, args, pose, sc, K, T0=None, cam_json=False, extra=None, fg=False):
    """args: times, or [t0, t1, 'step'] (FPS env, default 15). pose(shot, t) places everything for time t."""
    T0 = T0 or time.time(); os.makedirs(out, exist_ok=True); fps = float(os.environ.get("FPS", "15"))
    if args and args[-1] == "step":
        t0, t1 = float(args[0]), float(args[1]); ts = [round(t0 + i / fps, 4) for i in range(int((t1 - t0) * fps + 1e-6) + 1)]
    else: ts = [float(a) for a in args]
    for t in ts:
        f = os.path.join(out, f"{shot}_{t:07.3f}.jpg")
        if os.path.exists(f) and not os.environ.get("REDO"): continue
        acc = None
        for k in range(K):
            tt = t + ((k + 0.5) / K - 0.5) * (0.5 / fps)
            pose(shot, tt); boatcaus.set_time(tt)
            tmp = f + f".{k}.png"; sc.render.image_settings.file_format = "PNG"; sc.render.filepath = tmp; bpy.ops.render.render(write_still=True)
            a = (np.asarray(Image.open(tmp).convert("RGB"), np.float32) / 255.0) ** 2.2; acc = a if acc is None else acc + a; os.remove(tmp)
            if cam_json and k == K // 2:
                import jetscene as JS
                jp = f.replace(".jpg", ".json"); JS.cam_json(jp)
                if extra: d = json.load(open(jp)); d.update(extra()); json.dump(d, open(jp, "w"))
        if fg: pose(shot, t); fg_pass(sc, f.replace(".jpg", "_fg.png"))
        Image.fromarray((np.clip(acc / K, 0, 1) ** (1 / 2.2) * 255).astype(np.uint8)).save(f, quality=93); print("DONE", f, round(time.time() - T0, 1), "s", flush=True)
