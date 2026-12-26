import sys, os, math, time
import bpy
from mathutils import Vector
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import jet as J
PH = os.path.expanduser("~/.cache/jet_ph")
out, view, kind = sys.argv[1], sys.argv[2], (sys.argv[3] if len(sys.argv) > 3 else "biz")
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene; r = sc.render
r.resolution_x, r.resolution_y, r.resolution_percentage = 720, 1280, 75
r.engine = "CYCLES"; sc.cycles.device = "CPU"; sc.cycles.samples = int(os.environ.get("SMP", "16")); sc.cycles.use_denoising = True; sc.cycles.denoiser = "OPENIMAGEDENOISE"
sc.view_settings.view_transform = "AgX"; sc.view_settings.look = "AgX - Medium High Contrast"
w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True; nt = w.node_tree
env = nt.nodes.new("ShaderNodeTexEnvironment"); env.image = bpy.data.images.load(f"{PH}/kloofendal_43d_clear_puresky.hdr"); nt.links.new(env.outputs[0], nt.nodes["Background"].inputs[0])
t0 = time.time()
spec = {} if kind == "biz" else J.SPEC_AIR
import jetset as JS
j = J.build(spec, JS.BLUE if kind == "biz" else None)
if len(sys.argv) > 4 and sys.argv[4] == "rat":
    J.set_bay(j, 1); J.set_rat(j, 1)
cams = {"front34": ((24, -22, 5), (0, 0, 0), 30), "side": ((0, -40, 2), (0, 0, 0), 30), "belly": ((9, -9, -7), (4.9, 0, -1.8), 38), "top": ((-8, -22, 14), (0, 0, 0), 32), "ratclose": ((6.8, -3.2, -3.0), (4.9, 0, -2.3), 40)}
if view == "ratclose": pass
p, tg, lens = cams[view]
cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam")); bpy.context.scene.collection.objects.link(cam); sc.camera = cam
cam.location = p; cam.data.lens = lens
d = Vector(tg) - Vector(p); cam.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()
print("built", time.time() - t0)
bpy.ops.render.render(write_still=False)
r.image_settings.file_format = "JPEG"; r.filepath = os.path.join(out, f"{kind}_{view}.jpg")
bpy.ops.render.render(write_still=True)
print("DONE", time.time() - t0)
