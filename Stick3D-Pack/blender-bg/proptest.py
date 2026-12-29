# prop test sheet: python proptest.py out_prefix [pct] [smp]
import sys, os, math
import numpy as np, bpy
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import jetscene as JS
JS.PH = os.path.expanduser("~/.cache/boat_ph")
import boatprops as BP
from jet import box, mat
pre = sys.argv[1]; pct = int(sys.argv[2]) if len(sys.argv) > 2 else 40; smp = int(sys.argv[3]) if len(sys.argv) > 3 else 24
what = sys.argv[4] if len(sys.argv) > 4 else "all"
sc = JS.setup(pct, smp, 1080, 1920); sc.view_settings.view_transform = "ACES 1.3"; sc.view_settings.look = "None"
d = JS.world("kloofendal_48d_partly_cloudy_puresky", strength=0.9, sun_az=40.0); JS.sun_light(d, energy=3.0, angle=0.05)
floor = JS.plane("floor", 20, 20, mat("floor", "#6b6e72", 0.7), loc=(0, 0, -0.9))
def shot(name, loc, tgt, lens=50):
    for o in [o for o in bpy.data.objects if o.type == "CAMERA"]: bpy.data.objects.remove(o)
    JS.camera(loc, tgt, lens=lens); JS.render_still(f"{pre}_{name}.png")
if what in ("all", "prop"):
    p, _ = BP.prop_set(nine=True, R=0.23); p.location = (0, 0, 0.0)
    shot("props9", (-3.6, -2.4, 1.2), (-1.3, 0, 0), 45)
if what in ("all", "turb"):
    t, rot = BP.turbine(); t.location = (8, 0, 0.7); rot.rotation_euler = (0.3, 0, 0)
    shot("turbine", (9.8, -4.8, 3.0), (8, 0, 0.6), 42)
if what in ("all", "small"):
    w, s, m = BP.stopwatch(); w.location = (16, 0, 0.5); w.rotation_euler = (math.radians(-35), 0, 0); s.rotation_euler = (0, math.radians(120), 0)
    shot("stopwatch", (16.05, 0.55, 0.78), (16, 0, 0.5), 60)
    te = BP.telescope(); te.location = (24, 0, 0.3); te.rotation_euler = (0, 0, math.radians(20))
    shot("telescope", (24.8, -1.1, 0.8), (24.5, 0, 0.3), 50)
print("DONE")
