# ship test: python shiptest.py out_prefix pct smp which
import sys, os, math, random
import numpy as np, bpy
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import jetscene as JS
JS.PH = os.path.expanduser("~/.cache/boat_ph")
import boatsea as BS, boatships as SHP
from jet import mat
pre = sys.argv[1]; pct = int(sys.argv[2]); smp = int(sys.argv[3]); which = sys.argv[4] if len(sys.argv) > 4 else "bb"
sc = JS.setup(pct, smp, 1080, 1920); sc.view_settings.view_transform = "ACES 1.3"; sc.view_settings.look = "None"
d = JS.world("kloofendal_48d_partly_cloudy_puresky", strength=1.0, sun_az=40.0); JS.sun_light(d, energy=3.0, angle=0.02)
W = BS.Waves(height=0.7); sea = BS.Sea(W); im = BS.new_image(1024); sea.material((im, (-150.0, -150.0, 300.0)))
BS.put_image(im, BS.wake_map(0, [], -150.0, -150.0, 300.0, 1024, ships=[(0, 0, 118, 22)]))
if which == "bb":
    s = SHP.battleship(); s.location = (0, 0, 0.0)
    views = [("side", (10, -34, 1.6), (-4, 0, 12), 30), ("q3", (75, -40, 12.0), (0, 0, 8), 40), ("bow", (95, -14, 2.5), (30, 0, 10), 30)]
elif which == "dn":
    s = SHP.dreadnought(); views = [("dn_q3", (95, -55, 14.0), (0, 0, 10), 40), ("dn_side", (10, -50, 2.0), (0, 0, 14), 30)]
else:
    s = SHP.pinnace(); s.location = (0, 0, 0.3); views = [("pin", (14, -12, 3.5), (0, 0, 1.5), 45)]
for name, loc, tgt, lens in views:
    for o in [o for o in bpy.data.objects if o.type == "CAMERA"]: bpy.data.objects.remove(o)
    JS.camera(loc, tgt, lens=lens); yaw = math.degrees(math.atan2(tgt[1] - loc[1], tgt[0] - loc[0])); sea.update(0, loc, yaw); sea.set_time(0)
    JS.render_still(f"{pre}_{name}.png")
print("DONE")
