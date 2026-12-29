# Real grass for the fields (Arghya 2026-12-29: the striped green looked like pixels): scanned Poly Haven tufts, instanced over every field the camera
# can see, plus a thinner cover on the plain ground near the camera. Blades are real geometry with their own alpha, so nothing is a flat green patch.
import os, math, random
import numpy as np
import bpy
from mathutils import Vector, Matrix
from bpy_extras.object_utils import world_to_camera_view
import jetscene as JS, kfworld as W, kfscene as S
from jet import lin

PATCHES = ((120, 330, -52, -26), (120, 330, 20, 110), (330, 470, -140, 60), (130, 160, -150, -66))
WEST = ((-470, -150, -140, 140),)

def grass_coll():
    """the tufts live in their own collection, so kfplate.state() never walks them"""
    c = bpy.data.collections.get("grass")
    if not c: c = bpy.data.collections.new("grass"); bpy.context.scene.collection.children.link(c)
    return c

def carriers(meshes, spots):
    """one point cloud per tuft shape, instanced by geometry nodes: 200k separate objects took many minutes to create and sync"""
    for k, items in enumerate(spots):
        if not items: continue
        a = np.asarray(items, np.float32); me = bpy.data.meshes.new(f"tuftpts{k}"); me.vertices.add(len(a)); me.vertices.foreach_set("co", a[:, :3].ravel())
        rot = np.zeros((len(a), 3), np.float32); rot[:, 2] = a[:, 3]
        me.attributes.new("rot", "FLOAT_VECTOR", "POINT").data.foreach_set("vector", rot.ravel()); me.attributes.new("scl", "FLOAT_VECTOR", "POINT").data.foreach_set("vector", a[:, 4:7].ravel()); me.update()
        ng = bpy.data.node_groups.new(f"tufts{k}", "GeometryNodeTree")
        ng.interface.new_socket("Geometry", in_out="INPUT", socket_type="NodeSocketGeometry"); ng.interface.new_socket("Geometry", in_out="OUTPUT", socket_type="NodeSocketGeometry")
        gi = ng.nodes.new("NodeGroupInput"); go = ng.nodes.new("NodeGroupOutput"); iop = ng.nodes.new("GeometryNodeInstanceOnPoints"); oi = ng.nodes.new("GeometryNodeObjectInfo")
        oi.inputs["Object"].default_value = bpy.data.objects.new(f"tuftshape{k}", meshes[k])
        na = ng.nodes.new("GeometryNodeInputNamedAttribute"); na.data_type = "FLOAT_VECTOR"; na.inputs["Name"].default_value = "rot"
        ns = ng.nodes.new("GeometryNodeInputNamedAttribute"); ns.data_type = "FLOAT_VECTOR"; ns.inputs["Name"].default_value = "scl"
        er = ng.nodes.new("FunctionNodeEulerToRotation")
        for x, y in ((gi.outputs[0], iop.inputs["Points"]), (oi.outputs["Geometry"], iop.inputs["Instance"]), (na.outputs["Attribute"], er.inputs["Euler"]), (er.outputs["Rotation"], iop.inputs["Rotation"]),
                     (ns.outputs["Attribute"], iop.inputs["Scale"]), (iop.outputs["Instances"], go.inputs[0])): ng.links.new(x, y)
        ob = bpy.data.objects.new(f"tuftfield{k}", me); grass_coll().objects.link(ob); ob.modifiers.new("g", "NODES").node_group = ng

def protos():
    out = []
    before = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=os.path.join(JS.PH, "grass_medium_01", "grass_medium_01.gltf")); bpy.context.view_layer.update()
    for o in set(bpy.data.objects) - before:
        o.hide_render = True; o.hide_viewport = True
        if o.type == "MESH" and any(k in o.name for k in ("large_", "mid_")): out.append(o.data)
    for m in {m for d in out for m in d.materials}:                       # lift the scanned blades to a fresh summer green
        nt = m.node_tree; pb = [n for n in nt.nodes if n.type == "BSDF_PRINCIPLED"]
        if not pb or not pb[0].inputs["Base Color"].links: continue
        src = pb[0].inputs["Base Color"].links[0].from_socket; hs = nt.nodes.new("ShaderNodeHueSaturation"); hs.inputs["Hue"].default_value = 0.485; hs.inputs["Saturation"].default_value = 1.1; hs.inputs["Value"].default_value = 3.0
        nt.links.new(src, hs.inputs["Color"])
        lf = nt.nodes.new("ShaderNodeMix"); lf.data_type = "RGBA"; lf.blend_type = "LIGHTEN"; lf.inputs[0].default_value = 1.0; lf.inputs[7].default_value = lin("#55702a"); nt.links.new(hs.outputs["Color"], lf.inputs[6])   # no black seed spikes
        nt.links.new(lf.outputs[2], pb[0].inputs["Base Color"])
    return sorted(out, key=lambda d: d.name)

def blocked(x, y, yard=False):
    """no tufts on the roads, in the house plots or in the depot yard"""
    def on(x0, y0, x1, y1, w):
        dx, dy = x1 - x0, y1 - y0; u = max(0.0, min(1.0, ((x - x0) * dx + (y - y0) * dy) / (dx * dx + dy * dy)))
        return math.hypot(x - x0 - u * dx, y - y0 - u * dy) < w / 2 + 0.5
    if on(150, -60, 330, -62, 4.2) or on(405, -34, 470, -34, 5.5) or on(180, -60, 182, -140, 3.4): return True
    if yard and 188 < x < 442 and -55 < y < -32: return True
    return any(abs(x - hx) < w / 2 + 3.3 and abs(y - hy) < d / 2 + 3.3 for hx, hy, _r, w, d, _f in S.HOUSES)

def scatter(sc, cam, patches, z, west=False, ground_near=0.0, seed=21, max_n=140000, far=700.0, yard=False):
    """tufts where the camera can see them: density falls and size grows with distance, so the field looks covered at every range"""
    rng = random.Random(seed); meshes = protos(); cpos = cam.location.copy(); bpy.context.view_layer.update(); n = 0
    def visible(p):
        q = world_to_camera_view(sc, cam, p); return q.z > 0 and -0.12 < q.x < 1.12 and -0.12 < q.y < 1.1
    spots = [[] for _ in meshes]
    def put(x, y, zz, sc_, dark):
        spots[rng.randrange(len(meshes))].append((x, y, zz, rng.uniform(0, 6.283), sc_, sc_, sc_ * rng.uniform(0.8, 1.3)))
    cells = []
    for (x0, x1, y0, y1) in list(patches) + (list(WEST) if west else []):
        step = 4.0; y = y0
        while y < y1:
            x = x0
            while x < x1:
                c = Vector((x + step / 2, y + step / 2, z)); d = (c - cpos).length
                if d < far and (d < 14.0 or visible(c)): cells.append((d, x, y, min(step, x1 - x), min(step, y1 - y), z, None))
                x += step
            y += step
    if ground_near:                                                     # thinner cover on the plain ground close to the camera
        step = 3.0; r = ground_near
        for ix in range(int(-r / step), int(r / step)):
            for iy in range(int(-r / step), int(r / step)):
                x, y = cpos.x + ix * step, cpos.y + iy * step; h = float(W.ground_h(x + 1.5, y + 1.5)); c = Vector((x + 1.5, y + 1.5, h)); d = (c - cpos).length
                if d < r and (d < 14.0 or visible(c)) and not any(a <= x + 1.5 <= b and c_ <= y + 1.5 <= e for (a, b, c_, e) in patches): cells.append((d, x, y, step, step, None, "g"))
    cells.sort(key=lambda c: c[0])
    for d, x, y, w, h, zz, kind in cells:
        dens = 18.0 if d < 25 else 8.0 if d < 50 else 3.0 if d < 100 else 1.4 if d < 180 else 1.1
        size = 2.3 if d < 50 else 3.2 if d < 100 else 4.4 if d < 180 else 5.6
        if kind: dens *= 1.7 if d < 25 else 0.8; size *= 0.75      # close up the gaps read as flat green, so more tufts there (not bigger)
        k = dens * w * h; k = int(k) + (1 if rng.random() < k - int(k) else 0)
        for _ in range(k):
            px, py = x + rng.uniform(0, w), y + rng.uniform(0, h)
            if (Vector((px, py, cpos.z)) - cpos).length < 2.2 or blocked(px, py, yard): continue
            put(px, py, max(zz if zz is not None else -1e9, float(W.ground_h(px, py)) - 0.02), size * rng.uniform(0.75, 1.25), 1.0); n += 1
        if n >= max_n: break
    n += slopes(sc, cam, patches, west, yard, spots, rng); carriers(meshes, spots); return n

def slopes(sc, cam, patches, west, yard, spots, rng, max_n=140000):
    """the far hills where the trees stand get grass too (same tuft sizes as the far fields, not bigger)"""
    cpos = cam.location.copy(); flat = list(patches) + (list(WEST) if west else []); n = 0; cells = []; step = 5.0
    def visible(p):
        q = world_to_camera_view(sc, cam, p); return q.z > 0 and -0.08 < q.x < 1.08 and -0.08 < q.y < 1.06
    y = -330.0
    while y < 330.0:
        x = -460.0
        while x < 460.0:
            cx, cy = x + step / 2, y + step / 2; h = float(W.ground_h(cx, cy)); c = Vector((cx, cy, h + 0.5)); d = (c - cpos).length
            if 45.0 < d < 700.0 and visible(c) and not any(a <= cx <= b and e <= cy <= f for a, b, e, f in flat):
                gx = (float(W.ground_h(cx + 1.5, cy)) - float(W.ground_h(cx - 1.5, cy))) / 3.0; gy = (float(W.ground_h(cx, cy + 1.5)) - float(W.ground_h(cx, cy - 1.5))) / 3.0
                if math.hypot(gx, gy) < 2.0 and Vector((-gx, -gy, 1.0)).normalized().dot(cpos - c) > -0.05 * d: cells.append((d, x, y, math.sqrt(1 + gx * gx + gy * gy)))
            x += step
        y += step
    cells.sort()
    for d, x, y, stretch in cells:
        size = 3.2 if d < 100 else 4.4 if d < 180 else 5.6
        k = 34.0 / (size * size) * step * step * min(stretch, 1.4); k = int(k) + (1 if rng.random() < k - int(k) else 0)
        for _ in range(k):
            px, py = x + rng.uniform(0, step), y + rng.uniform(0, step)
            if (abs(py) < 7.0 and 106.0 < abs(px) < 158.0) or (abs(py) < 9.5 and 106.0 < abs(px) < 113.0) or blocked(px, py, yard): continue
            s_ = size * rng.uniform(0.75, 1.25)
            spots[rng.randrange(len(spots))].append((px, py, float(W.ground_h(px, py)) - 0.03, rng.uniform(0, 6.283), s_, s_, s_ * rng.uniform(0.8, 1.2))); n += 1
        if n >= max_n: break
    return n
