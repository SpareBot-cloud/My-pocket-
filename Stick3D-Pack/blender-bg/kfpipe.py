# Recolour one object in already rendered frames: render only the region it covers and lay the changed pixels over the old raw frame.
# usage: python kfpipe.py <old raw dir> <out dir> LA LB LN      env PCT SMP     (lab shots: static camera, only the test pipe changed)
import sys, os, re, glob, shutil, time
import numpy as np
import bpy
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view
from PIL import Image, ImageFilter
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kflab

def main():
    T0 = time.time(); old, out = sys.argv[1], sys.argv[2]; os.makedirs(out, exist_ok=True); kflab.build(); sc = kflab.C.sc; cam = kflab.C.cam
    for shot in sys.argv[3:]:
        for f in sorted(glob.glob(f"{old}/{shot}_*.jpg")):
            dst = os.path.join(out, os.path.basename(f))
            if os.path.exists(dst): continue
            t = float(re.findall(r"_(\d+\.\d+)", os.path.basename(f))[0]); kflab.pose(shot, t); bpy.context.view_layer.update()
            q = [world_to_camera_view(sc, cam, Vector((float(x), kflab.BY + dy, kflab.PIPE_Z + dz))) for x in np.linspace(kflab.PIPE_X0, kflab.PIPE_X1, 60) for dy in (-0.1, 0.1) for dz in (-0.1, 0.1)]
            q = [v for v in q if v.z > 0.05]                                                                 # parts behind the camera project nonsense
            sc.render.use_border = True; sc.render.use_crop_to_border = False
            bx = (max(0.0, min(v.x for v in q) - 0.05), min(1.0, max(v.x for v in q) + 0.05), max(0.0, min(v.y for v in q) - 0.04), min(1.0, max(v.y for v in q) + 0.04))
            sc.render.border_min_x, sc.render.border_max_x, sc.render.border_min_y, sc.render.border_max_y = bx
            tmp = os.path.join(out, f"{shot}_tmp.png"); sc.render.image_settings.file_format = "PNG"; sc.render.filepath = tmp; bpy.ops.render.render(write_still=True)
            a = np.asarray(Image.open(tmp).convert("RGB"), np.int16); os.remove(tmp); b = np.asarray(Image.open(f).convert("RGB"), np.int16)
            H, W = a.shape[:2]; x0, x1, y0, y1 = int(bx[0] * W) + 3, int(bx[1] * W) - 3, int((1 - bx[3]) * H) + 3, int((1 - bx[2]) * H) - 3
            d = np.zeros((H, W), np.uint8); d[y0:y1, x0:x1] = (np.abs(a - b)[y0:y1, x0:x1].max(2) > 14) * 255
            m = Image.fromarray(d).filter(ImageFilter.MedianFilter(3)).filter(ImageFilter.MaxFilter(5)).filter(ImageFilter.GaussianBlur(2))
            w = np.asarray(m, np.float32)[..., None] / 255.0; Image.fromarray((b + (a - b) * w).round().astype(np.uint8)).save(dst, quality=95)
            if os.path.exists(f.replace(".jpg", ".json")): shutil.copy(f.replace(".jpg", ".json"), dst.replace(".jpg", ".json"))
            print("DONE", dst, round(time.time() - T0, 1), "s", flush=True)

main()
