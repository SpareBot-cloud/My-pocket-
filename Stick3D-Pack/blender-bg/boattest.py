# quick sea test: python boattest.py out.png [pct] [smp] [t]
import sys, os, math, time
import numpy as np, bpy
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import jetscene as JS
JS.PH = os.path.expanduser("~/.cache/boat_ph")
import boatsea as BS
from jet import box, mat
out = sys.argv[1]; pct = int(sys.argv[2]) if len(sys.argv) > 2 else 35; smp = int(sys.argv[3]) if len(sys.argv) > 3 else 16; t = float(sys.argv[4]) if len(sys.argv) > 4 else 2.0
sc = JS.setup(pct, smp, 1080, 1920); sc.view_settings.view_transform = "ACES 1.3"; sc.view_settings.look = "None"
d = JS.world("kloofendal_48d_partly_cloudy_puresky", strength=1.0, sun_az=40.0); JS.sun_light(d, energy=3.0, angle=0.02)
W = BS.Waves(); sea = BS.Sea(W)
im = BS.new_image(2048); wake = (im, (-120.0, -120.0, 240.0)); sea.material(wake)
boat = BS.Boat(lambda tt: -30 + 17.0 * tt, 0.0, 17.0, 32.0, 2.7, 1.0)
BS.put_image(im, BS.wake_map(t, [boat], -120.0, -120.0, 240.0, 2048))
cam_loc = (4.0, -16.0, 1.5); cam = JS.camera(cam_loc, (6.0, 0, 1.6), lens=34, fstop=None)
yaw = math.degrees(math.atan2(0 - cam_loc[1], 6.0 - cam_loc[0]))
sea.update(t, cam_loc, yaw); sea.set_time(t)
bx = float(boat.xf(t))
hull = box("hull", (bx, 0, 0.5 + W.height(bx, 0, t)), (32, 2.7, 1.2), mat("hullm", "#e9e6dc", 0.4)); 
JS.render_still(out)
print("DONE")
