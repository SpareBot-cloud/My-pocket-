# model previews on the sea, in the framing of the owner's reference pictures: python shipref.py <what> out.jpg [pct] [smp]   what = war | patrol | tiny
import sys, os, math
import numpy as np, bpy
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import jetscene as JS
JS.PH = os.path.expanduser("~/.cache/boat_ph")
import boatsea as BS, boatships as SH, boatturbinia as TU
what, out = sys.argv[1], sys.argv[2]; pct = int(sys.argv[3]) if len(sys.argv) > 3 else 40; smp = int(sys.argv[4]) if len(sys.argv) > 4 else 24
sc = JS.setup(pct, smp, 1080, 1920); sc.view_settings.view_transform = "ACES 1.3"; sc.view_settings.look = "None"
d = JS.world("kloofendal_48d_partly_cloudy_puresky", strength=1.0, sun_az=40.0); JS.sun_light(d, energy=3.2, angle=0.04)
W = BS.Waves(height=0.9); sea = BS.Sea(W); im = BS.new_image(1024); sea.material((im, (-100.0, -100.0, 200.0)))
boats = []; ships = []
if what in ("war", "war2"):
    s = SH.battleship(None, "bb", 1); j = SH.flatten(s, "bbf"); j.location = (0, 0, 0.5); ships.append((0, 0, 118, 22))
    loc, tgt, lens = ((128, -66, 54), (-2, 0, 9), 36) if what == "war" else ((100, -58, 30), (-6, 0, 8), 34)
elif what == "patrol":
    a = SH.patrol_boat(); b = SH.patrol_boat(); a.location = (0, 0, 0.35); b.location = (-34, 26, 0.35); a.rotation_euler = (0, -0.03, -0.1); b.rotation_euler = (0, -0.03, 0.05)
    boats = [BS.Boat(lambda t: 0.0 + 12 * t, 0.0, 12.0, 18, 4.2, 0.8), BS.Boat(lambda t: -34 + 12 * t, 26.0, 12.0, 18, 4.2, 0.8)]
    loc, tgt, lens = (14, -26, 22), (-6, 8, 0.5), 40
else:
    t = TU.turbinia(); t.location = (0, 0, 0.3); t.rotation_euler = (0, -0.03, 0); boats = [BS.Boat(lambda t: 18 * t, 0.0, 18.0, 32, 2.7, 1.0)]
    loc, tgt, lens = (27, -13, 15), (-2, 0, 1.0), 30
BS.put_image(im, BS.wake_map(0.0, boats, -100.0, -100.0, 200.0, 1024, ships=ships))
JS.camera(loc, tgt, lens=lens); yaw = math.degrees(math.atan2(tgt[1] - loc[1], tgt[0] - loc[0])); sea.update(0, loc, yaw); sea.set_time(0)
JS.render_still(out)
