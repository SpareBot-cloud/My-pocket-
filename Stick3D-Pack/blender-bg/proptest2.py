import sys, os, math
import bpy
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import jetscene as JS
JS.PH = os.path.expanduser("~/.cache/boat_ph")
import boatprops as BP
from jet import mat
sc = JS.setup(50, 24, 1080, 1080); sc.view_settings.view_transform = "ACES 1.3"; sc.view_settings.look = "None"
d = JS.world("kloofendal_48d_partly_cloudy_puresky", strength=0.9, sun_az=40.0); JS.sun_light(d, energy=3.0, angle=0.05)
JS.plane("floor", 20, 20, mat("floor", "#6b6e72", 0.7), loc=(0, 0, -0.5))
p = BP.propeller(R=0.23); 
for i, (loc, name) in enumerate([((-0.9, -0.55, 0.35), "a"), ((-0.4, 0.8, 0.45), "b"), ((0.9, -0.1, 0.1), "c")]):
    for o in [o for o in bpy.data.objects if o.type == "CAMERA"]: bpy.data.objects.remove(o)
    JS.camera(loc, (0, 0, 0), lens=50); JS.render_still(f"/tmp/p2_{name}.png")
