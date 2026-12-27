import sys, os, time
import bpy
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import jetscene as JS
JS.PH = os.path.expanduser("~/.cache/boat_ph")
import boatships as SH
sc = JS.setup(40, 8, 1080, 1920)
t = time.time(); s = SH.battleship(); n = len(bpy.data.objects); print("objects", n, "build", round(time.time() - t, 1))
t = time.time(); j = SH.flatten(s, "bb_flat"); print("flatten", round(time.time() - t, 1), "objects now", len(bpy.data.objects), "verts", len(j.data.vertices), "mats", len(j.data.materials))
t = time.time()
for i in range(12): SH.clone(j, f"bb{i}", (i * 170, 40, 0))
print("clones", round(time.time() - t, 2), len(bpy.data.objects))
