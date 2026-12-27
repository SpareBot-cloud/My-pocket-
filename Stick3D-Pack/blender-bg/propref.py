# preview of the propellers in the layout of the owner's reference picture 5: python propref.py out.png [pct] [smp]
import sys, os, math
import numpy as np, bpy
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import jetscene as JS
JS.PH = os.path.expanduser("~/.cache/boat_ph")
import boatprops as BP
from jet import mat
out = sys.argv[1]; pct = int(sys.argv[2]) if len(sys.argv) > 2 else 40; smp = int(sys.argv[3]) if len(sys.argv) > 3 else 24
sc = JS.setup(pct, smp, 1080, 1920); sc.view_settings.view_transform = "ACES 1.3"; sc.view_settings.look = "None"
d = JS.world("kloofendal_48d_partly_cloudy_puresky", strength=0.7, sun_az=60.0); JS.sun_light(d, energy=3.0, angle=0.06)
JS.plane("slate", 40, 40, mat("slate", "#2a2d31", 0.8, grime=0.3), loc=(0, 0, 0))
big = BP.propeller(R=0.40, blades=3, name="big"); big.rotation_euler = (0, -math.pi / 2, 0); big.location = (-0.50, 0.0, 0.07)
for r in range(3):
    for c in range(3):
        p = BP.propeller(R=0.135, name=f"s{r}{c}", spin=1.0 * (r + c)); p.rotation_euler = (0, -math.pi / 2, 0); p.location = (0.24 + c * 0.30, 0.45 - r * 0.38, 0.07)
JS.camera((0.0, 0.0, 2.55), (0.0, 0.0, 0.0), lens=34, roll=0.0)
JS.render_still(out)
