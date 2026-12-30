import os, sys, math, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, numpy as np
from mathutils import Vector
import tunworld as T, jetscene as JS
from jet import V
t0 = time.time()
sc = JS.setup(int(os.environ.get("PCT", "35")), int(os.environ.get("SMP", "16")), 1080, 1920)
w = JS.world("moonless_golf", strength=float(os.environ.get("WS", "0.35")), rot=0)
T.terrain(); print("terrain", time.time() - t0)
T.portal(); T.ballast_bed(0, 440); T.floor_strip(0, 440)
for off in (T.HERO, T.RIVAL): T.track(lambda s, o=off: o, 0.0, 440.0, f"trk{off}")
T.gantry(8.0); T.catenary(0, 440)
print("built", time.time() - t0)
cam = JS.camera((-95.0, 10.0, 3.0), (-10.0, 0.0, 3.5), lens=28)
sd = Vector((0.4, -0.3, 0.8)).normalized(); JS.sun_light(sd, energy=float(os.environ.get("MOON", "0.6")), angle=0.5, color=(0.62, 0.74, 1.0))
sc.render.filepath = sys.argv[-1]; bpy.ops.render.render(write_still=True); print("done", time.time() - t0)
