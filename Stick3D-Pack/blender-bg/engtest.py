import sys, os, math
import numpy as np, bpy
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import jetscene as JS
JS.PH = os.path.expanduser("~/.cache/boat_ph")
import boatengine as BE
from jet import mat
out = sys.argv[1]; pct = int(sys.argv[2]); smp = int(sys.argv[3]); k = float(sys.argv[4]) if len(sys.argv) > 4 else 1.0
sc = JS.setup(pct, smp, 1080, 1920); sc.view_settings.view_transform = "ACES 1.3"; sc.view_settings.look = "None"
w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True; bg = w.node_tree.nodes["Background"]; bg.inputs["Color"].default_value = (0.02, 0.03, 0.045, 1); bg.inputs["Strength"].default_value = 1.0
B = BE.engine_bay(); BE.set_hatch(B, k)
for h, sg in B.leaves:
    if sg < 0: [setattr(c, 'hide_render', True) for c in h.children_recursive]
B.rotor.rotation_euler = (0.4, 0, 0)
la = bpy.data.lights.new("key", "AREA"); la.energy = 1500; la.size = 4; lo = bpy.data.objects.new("key", la); bpy.context.scene.collection.objects.link(lo); lo.location = (-3.5, -3.5, 4.5); lo.rotation_euler = (math.radians(55), 0, math.radians(-40))
lp = bpy.data.lights.new("glow", "POINT"); lp.energy = 260; lp.color = (1.0, 0.5, 0.2); lp.shadow_soft_size = 0.15; lq = bpy.data.objects.new("glow", lp); bpy.context.scene.collection.objects.link(lq); lq.location = (0.0, 0.0, 0.1)
lr = bpy.data.lights.new('rim', 'AREA'); lr.energy = 1200; lr.size = 3; ro = bpy.data.objects.new('rim', lr); bpy.context.scene.collection.objects.link(ro); ro.location = (3.0, 3.5, 3.5); ro.rotation_euler = (math.radians(-60), 0, math.radians(150))
JS.camera((-0.4, -4.6, 3.6), (0.1, 0.1, -0.1), lens=30, fstop=None)
JS.render_still(out); print("DONE")
