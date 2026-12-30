# The sheet characters as cut-out cards inside the 3D scenes (pictures from engine comp GravCards: N people x 12 looping frames). A card stands plumb on its
# feet point, takes the light of the scene, and windows, railings and shadows fall over it like over anything else.
import os, math
import bpy
from mathutils import Matrix
import jetscene as JS
from jet import V
DIR = os.environ.get("GCARDS", "/tmp/gcards"); H_PX, FOOT, HEAD = 1280.0, 1235.0, 1000.0
CARDS = []
def _link(me):
    o = bpy.data.objects.new("card", me); bpy.context.scene.collection.objects.link(o); return o
def card(i, h=1.72, glow=0.30, anim=False, cut=None):
    """picture i standing with its feet on the object's origin, facing -y (local), h metres tall"""
    k = h / HEAD; w, z0, z1 = 360 * k, (FOOT - H_PX) * k, FOOT * k; v0 = 0.0
    if cut is not None:                                   # show only the top part of the picture: head down to a fraction `cut` of the body height (a driver at a cab window)
        ycut = (FOOT - HEAD) + cut * HEAD; z0 = (FOOT - ycut) * k; v0 = 1.0 - ycut / H_PX
    me = bpy.data.meshes.new("card"); me.from_pydata([(-w, 0, z0), (w, 0, z0), (w, 0, z1), (-w, 0, z1)], [], [(0, 1, 2, 3)]); uv = me.uv_layers.new(name="UVMap"); uv.data.foreach_set("uv", [0, v0, 1, v0, 1, 1, 0, 1])
    m = bpy.data.materials.new("card"); m.use_nodes = True; nt = m.node_tree; b = nt.nodes["Principled BSDF"]; im = nt.nodes.new("ShaderNodeTexImage"); im.image = bpy.data.images.load(f"{DIR}/element-{i * 12:03d}.png", check_existing=False); im.extension = "CLIP"
    nt.links.new(im.outputs["Color"], b.inputs["Base Color"]); nt.links.new(im.outputs["Alpha"], b.inputs["Alpha"]); b.inputs["Roughness"].default_value = 0.95; b.inputs["Specular IOR Level"].default_value = 0.0; nt.links.new(im.outputs["Color"], b.inputs["Emission Color"]); b.inputs["Emission Strength"].default_value = glow
    me.materials.append(m); o = _link(me); o["i"] = i; CARDS.append((o, im, i, anim)); return o
def frame(t, hz=1.4):
    """advance the wavers; a card may switch to another picture by setting o["i"]"""
    for o, im, i, anim in CARDS:
        n = int(o["i"]) * 12 + (int((t * hz) % 1.0 * 12) if anim else 0); p = f"{DIR}/element-{n:03d}.png"
        if im.image is None or im.image.filepath != p: im.image = bpy.data.images.load(p, check_existing=True)
def face(o, loc, toward, turn=1.0, base=0.0):
    """stand at a WORLD point, turned about the plumb line toward the camera (turn 0..1 between compass angle base and the camera)"""
    d = V(toward) - V(loc); a = math.atan2(d.y, d.x) + math.pi / 2; o.matrix_world = Matrix.Translation(V(loc)) @ Matrix.Rotation(base + (a - base) * turn, 4, "Z")
