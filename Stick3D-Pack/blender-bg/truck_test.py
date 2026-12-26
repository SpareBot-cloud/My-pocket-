# quick look at the truck: python truck_test.py out.jpg [cam] [pct] [smp]
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
import jetscene as JS
JS.PH = os.path.expanduser("~/.cache/ice_ph")
import truck as TR
from jet import mat, box
out = sys.argv[1]; cam = sys.argv[2] if len(sys.argv) > 2 else "q"; pct = int(sys.argv[3]) if len(sys.argv) > 3 else 50; smp = int(sys.argv[4]) if len(sys.argv) > 4 else 16
LAND = cam.endswith("L"); cam = cam.rstrip("L")
sc = JS.setup(pct, smp, *( (1280, 720) if LAND else (720, 1280) ))
JS.world("moonlit_golf", rot=40, strength=2.0)
T = TR.build("a", load=("nt" not in os.environ.get("OPT","")))
# ground
JS.plane("ground", 200, 200, mat("gr", "#cfd8e2", 0.5))
CAMS = {"q": ((7.5, 6.5, 2.2), (-0.5, 0.0, 1.6), 30), "side": ((-3, 22, 2.0), (-3, 0, 1.6), 38), "front": ((8, 0.5, 1.2), (0, 0, 1.5), 32), "rear": ((-9, 7, 2.5), (-8, 0, 1.8), 30), "cab": ((-1, 6, 3), (-2.5, 0, 2.3), 28), "side2": ((-2.2, 14, 1.7), (-2.2, 0, 1.75), 42), "q3": ((6.5, 5.0, 1.5), (-1.0, 0.0, 1.7), 34), "q3b": ((-7, 7, 2.2), (-2.5, 0, 2.0), 36), "door": ((-1.2, 5.0, 1.9), (-2.3, 0.9, 1.95), 46), "near": ((5.2, 6.4, 2.3), (-1.6, 0.4, 1.9), 52)}
loc, tgt, lens = CAMS[cam]
JS.camera(loc, tgt, lens=lens)
JS.render_still(out)
print("DONE", out)
