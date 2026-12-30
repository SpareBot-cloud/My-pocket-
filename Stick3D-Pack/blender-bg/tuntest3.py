import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, tunshots as T, tunworld as W
T.start(); T.world(); T.forest()
views = {
 "a": ((20, W.HERO+0.0, 2.0), (0, W.HERO, 2.4), 24),
 "b": ((92, W.HERO+6.0, 3.0), (62, W.HERO+1.0, 3.0), 30),
 "d": ((14, W.HERO+5.0, 1.7), (36, W.RIVAL, 1.4), 30),
}
out = sys.argv[sys.argv.index("--")+1]
for k in sys.argv[sys.argv.index("--")+2:]:
    loc, tgt, lens = views[k]; T.cam_at(loc, tgt, lens); T.face_trees()
    T.C.sc.render.filepath = f"{out}/u_{k}.png"; bpy.ops.render.render(write_still=True)
