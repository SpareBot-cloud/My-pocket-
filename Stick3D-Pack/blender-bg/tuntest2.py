import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, tunshots as T, tunworld as W
T.start(); T.world()
views = {
 "a": ((26, W.HERO+0.0, 2.2), (0, W.HERO, 2.8), 28),
 "b": ((92, W.HERO+6.0, 3.0), (62, W.HERO+1.0, 3.0), 30),
 "c": ((20, W.RIVAL-9.0, 4.0), (60, 0, 2.5), 28),
}
out = sys.argv[sys.argv.index("--")+1]
for k in sys.argv[sys.argv.index("--")+2:]:
    loc, tgt, lens = views[k]; T.cam_at(loc, tgt, lens)
    T.C.sc.render.filepath = f"{out}/t_{k}.png"; bpy.ops.render.render(write_still=True)
