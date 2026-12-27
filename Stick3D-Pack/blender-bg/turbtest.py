import sys, os, math
import numpy as np, bpy
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import jetscene as JS
JS.PH = os.path.expanduser("~/.cache/boat_ph")
import boatsea as BS, boatturbinia as TU
from jet import mat
pre = sys.argv[1]; pct = int(sys.argv[2]); smp = int(sys.argv[3])
sc = JS.setup(pct, smp, 1080, 1920); sc.view_settings.view_transform = "ACES 1.3"; sc.view_settings.look = "None"
d = JS.world("kloofendal_48d_partly_cloudy_puresky", strength=1.0, sun_az=40.0); JS.sun_light(d, energy=3.0, angle=0.02)
W = BS.Waves(height=0.8); sea = BS.Sea(W); im = BS.new_image(1024); sea.material((im, (-60.0, -60.0, 120.0)))
tb = TU.turbinia(); tb.location = (0, 0, 0.02)
boat = BS.Boat(lambda t: 0.0 + 18 * t, 0.0, 18.0, 32, 2.7, 1.0)
BS.put_image(im, BS.wake_map(0.0, [boat], -60.0, -60.0, 120.0, 1024))
for name, loc, tgt, lens in [("q3", (16, -17, 3.0), (0, 0, 2.0), 42), ("bowq", (30, -9, 1.8), (6, 0, 1.5), 36), ("close", (6, -9.5, 3.0), (2, 0, 2.2), 38)]:
    for o in [o for o in bpy.data.objects if o.type == "CAMERA"]: bpy.data.objects.remove(o)
    JS.camera(loc, tgt, lens=lens); yaw = math.degrees(math.atan2(tgt[1] - loc[1], tgt[0] - loc[0])); sea.update(0, loc, yaw); sea.set_time(0)
    JS.render_still(f"{pre}_{name}.png")
print("DONE")
