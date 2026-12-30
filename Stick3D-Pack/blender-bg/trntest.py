import os, sys, math, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
from mathutils import Vector
import tuntrain as TT, jetscene as JS; JS.PH = os.path.expanduser("~/.cache/tun_ph")
from jet import V, box
sc = JS.setup(int(os.environ.get("PCT", "50")), int(os.environ.get("SMP", "24")), 1080, 1920)
w = JS.world("kloppenheim_02_puresky", strength=1.0) if False else JS.world("moonless_golf", strength=1.0)
sd = Vector((0.5, -0.6, 0.7)).normalized(); JS.sun_light(sd, energy=3.0, angle=1.0, color=(1, 0.95, 0.9))
box("ground", (0, 0, -0.5), (80, 30, 1), JS.mat("g", "#3a3a38", 0.9))
v = TT.loco("#b3231d", "a"); TT.place(v, 0, 0, 0, math.radians(float(os.environ.get("HD", "0")))); TT.headlights(v, True)
c = TT.coach("#2b4f9c", "a"); TT.place(c, -18, 0, 0, 0)
cam = JS.camera(V((float(os.environ.get("CX", "17")), float(os.environ.get("CY", "-12")), float(os.environ.get("CZ", "3.2")))), V((float(os.environ.get("TX", "0")), 0, 2.2)), lens=float(os.environ.get("LENS", "32")))
sc.render.filepath = sys.argv[-1]; bpy.ops.render.render(write_still=True)
