# Railway pebbles (ballast stones, scree) for the tunnel Short: a few lumpy stone shapes, instanced by geometry nodes over the ground the camera sees (kfgrass.carriers does the instancing).
import math, random
import bpy, bmesh
from mathutils import Vector
from jet import lin

def protos(n=4, seed=3):
    """n lumpy, flattened stones (radius 1); the colour of each instance comes from its random value, grey to sand"""
    m = bpy.data.materials.new("pebble"); m.use_nodes = True; nt = m.node_tree; b = nt.nodes["Principled BSDF"]; b.inputs["Roughness"].default_value = 0.88
    oi = nt.nodes.new("ShaderNodeObjectInfo"); cr = nt.nodes.new("ShaderNodeValToRGB"); cr.color_ramp.elements[0].position = 0.0; cr.color_ramp.elements[0].color = lin("#2f2d2b")
    cr.color_ramp.elements[1].position = 1.0; cr.color_ramp.elements[1].color = lin("#7d7766"); mid = cr.color_ramp.elements.new(0.5); mid.color = lin("#58554f")
    nt.links.new(oi.outputs["Random"], cr.inputs["Fac"]); nt.links.new(cr.outputs["Color"], b.inputs["Base Color"])
    rnd = random.Random(seed); out = []
    for k in range(n):
        bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=1, radius=1.0)
        fx, fy, fz = rnd.uniform(0.85, 1.3), rnd.uniform(0.75, 1.0), rnd.uniform(0.55, 0.8)
        for v in bm.verts: v.co = Vector((v.co.x * fx, v.co.y * fy, v.co.z * fz)) * rnd.uniform(0.8, 1.15)
        for f in bm.faces: f.smooth = False
        me = bpy.data.meshes.new(f"pebble{k}"); bm.to_mesh(me); bm.free(); me.materials.append(m); out.append(me)
    return out
