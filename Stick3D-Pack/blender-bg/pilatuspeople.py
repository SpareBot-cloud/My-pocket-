# The sheet characters as cut-out cards inside the 3D scenes (pictures from engine comp PilCards: 9 people x 12 looping frames). A card stands plumb on its
# feet point, takes the light of the scene, and windows, railings and shadows fall over it like over anything else.
import os, math
import bpy
from mathutils import Matrix
import pilatus as P, pilatusworld as PW, jetscene as JS
from jet import V
DIR = os.environ.get("PCARDS", "/tmp/pcards"); H_PX, FOOT, HEAD = 1280.0, 1235.0, 1000.0
CARDS = []
def card(i, h=1.72, glow=0.30, anim=False):
    """picture i standing with its feet on the object's origin, facing -y (local), h metres tall"""
    k = h / HEAD; w, z0, z1 = 360 * k, (FOOT - H_PX) * k, FOOT * k; me = bpy.data.meshes.new("card"); me.from_pydata([(-w, 0, z0), (w, 0, z0), (w, 0, z1), (-w, 0, z1)], [], [(0, 1, 2, 3)]); uv = me.uv_layers.new(name="UVMap"); uv.data.foreach_set("uv", [0, 0, 1, 0, 1, 1, 0, 1])
    m = bpy.data.materials.new("card"); m.use_nodes = True; nt = m.node_tree; b = nt.nodes["Principled BSDF"]; im = nt.nodes.new("ShaderNodeTexImage"); im.image = bpy.data.images.load(f"{DIR}/element-{i * 12:03d}.png", check_existing=False); im.extension = "CLIP"
    nt.links.new(im.outputs["Color"], b.inputs["Base Color"]); nt.links.new(im.outputs["Alpha"], b.inputs["Alpha"]); b.inputs["Roughness"].default_value = 0.95; b.inputs["Specular IOR Level"].default_value = 0.0; nt.links.new(im.outputs["Color"], b.inputs["Emission Color"]); b.inputs["Emission Strength"].default_value = glow
    me.materials.append(m); o = PW.link(bpy.data.objects.new("card", me)); o["i"] = i; CARDS.append((o, im, i, anim)); return o
def frame(t, hz=1.4):
    """advance the wavers"""
    for o, im, i, anim in CARDS:
        if anim:
            n = i * 12 + int((t * hz) % 1.0 * 12); p = f"{DIR}/element-{n:03d}.png"
            if im.image.filepath != p: im.image = bpy.data.images.load(p, check_existing=True)
def face(o, loc, toward, turn=1.0, base=0.0):
    """stand at a WORLD point, turned about the plumb line toward the camera (turn 0..1 between compass angle base and the camera)"""
    d = V(toward) - V(loc); a = math.atan2(d.y, d.x) + math.pi / 2; o.matrix_world = Matrix.Translation(V(loc)) @ Matrix.Rotation(base + (a - base) * turn, 4, "Z")
def aboard(o, K, p, cam):
    """stand at p of the car's own frame (x along, y across, z = floor height square to the track), plumb, facing the camera"""
    o.parent = None; face(o, K.root.matrix_world @ V(p), cam.location)
