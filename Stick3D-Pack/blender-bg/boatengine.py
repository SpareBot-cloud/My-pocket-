# The engine-bay cutaway of the Turbinia Short (owner's reference picture 4): a slice of Turbinia's hull, plank deck with two hinged hatch leaves,
# riveted steel beams, and under it the Parsons turbine in a split cast-iron casing: radial-vane wheel, bladed drum with a glowing core,
# copper coils, brass bearings, flanged shafts, curved steam pipes. Axes: turbine shaft along +x, deck at z = +1.2, camera sits on the -y side.
import math, random
import numpy as np
import bpy, bmesh
from mathutils import Vector, Matrix
from jet import mat, lin, box, tube, loft, revolve, finish, V
import boatships as SH
import boatprops as BP
import boatturbinia as TU
import jetscene as JS

def merged(name, parts, m):
    """join (mesh-creating callable results) into one object; parts = list of objects"""
    for o in bpy.context.selected_objects: o.select_set(False)
    for o in parts: o.select_set(True)
    bpy.context.view_layer.objects.active = parts[0]; bpy.ops.object.join(); o = bpy.context.view_layer.objects.active; o.name = name; return o

def rivets(name, pts, r, m, axis=(0, 0, 1)):
    bm = bmesh.new(); ax = Vector(axis)
    for p in pts:
        g = bmesh.ops.create_icosphere(bm, subdivisions=1, radius=r); vs = g["verts"]
        bmesh.ops.translate(bm, verts=vs, vec=Vector(p))
        bmesh.ops.scale(bm, verts=vs, vec=Vector((1, 1, 1)) - 0.45 * ax, space=Matrix.Translation(-Vector(p)))
    return finish(name, bm, [m], smooth=True)

def pipe(name, pts, r, m, rj=None):
    """pipe through points with round joints"""
    parts = []
    for a, b in zip(pts[:-1], pts[1:]): parts.append(tube(name, V(a), V(b), r, m, n=16))
    for p in pts[1:-1]:
        s = revolve(name + "_j", [(-r * 1.0, 0.0), (-r * 0.7, r * 0.72), (0.0, r), (r * 0.7, r * 0.72), (r * 1.0, 0.0)], m, n=16, axis="z", c=p, close=True); parts.append(s)
    return parts

def flange(name, c, axis, r, thick, m, bolts=8, br=0.025, bm_=None):
    parts = [revolve(name, [(0.0, 0.0), (0.0, r), (thick, r), (thick, 0.0)], m, n=36, axis=axis, c=c, close=True)]
    return parts

def worn_planks(tag=""):
    """dark worn deck boards (reference picture 4); Poly Haven weathered_planks, boards along x. falls back to the procedural planks"""
    try: return JS.tex_mat("e_planks", "weathered_planks", scale=1.7, tint="#e2d2b2", normal=1.6, box_map=True, rot_z=0.0)
    except Exception: return TU.plank_mat(tag)

class Bay: pass
def engine_bay(tag=""):
    B = Bay(); root = bpy.data.objects.new("enginebay", None); bpy.context.scene.collection.objects.link(root); B.root = root
    cast = mat("e_cast", "#52657c", 0.42, metal=0.85, coat=0.1, grime=0.6, tag=tag); inner = mat("e_inner", "#6f2c1c", 0.55, metal=0.4, emit="#ff6a22", estr=0.5, grime=0.5, tag=tag)
    steel = mat("e_steel", "#a9b1b8", 0.28, metal=1.0, grime=0.5, tag=tag); iron = mat("e_iron", "#3a3f45", 0.5, metal=0.7, grime=0.7, tag=tag); rust = mat("e_rust", "#5c3e2c", 0.7, metal=0.4, grime=0.9, tag=tag)
    brass = BP.brass(tag); copper = mat("e_copper", "#c06a3a", 0.26, metal=1.0, coat=0.2, grime=0.4, tag=tag); hot = mat("e_hot", "#ffb066", 0.3, emit="#ff8a2e", estr=7.0, tag=tag)
    plank = worn_planks(tag); wallm = SH.plated("e_wall", "#4a4034", 0.65, plate=1.4, strake=0.7, rust=0.7, seam=0.8, tag=tag)
    stage = []
    def add(o, par=root): o.parent = par; return o
    # ---- bed + beams
    add(box("bedplate", (0, 0, -0.74), (5.2, 1.9, 0.14), iron, bevel=0.02))
    for sy in (-0.78, 0.78):
        add(box("beam", (0, sy, -0.58), (5.2, 0.22, 0.2), iron, bevel=0.015)); add(box("beamweb", (0, sy, -0.66), (5.2, 0.05, 0.38), iron))
    for x in np.linspace(-2.4, 2.4, 7): add(box("xbeam", (x, 0, -0.86), (0.16, 2.0, 0.14), iron, bevel=0.012))
    pts = [(x, sy, -0.47) for x in np.linspace(-2.45, 2.45, 22) for sy in (-0.89, 0.89)] + [(x, 0.0, -0.66) for x in np.linspace(-2.45, 2.45, 11)]
    add(rivets("bed_rivets", pts, 0.028, iron, axis=(0, 0, 1)))
    # ---- casing: back half shell (y >= 0) of cast iron with flanges on the cut plane, three radii along its length
    prof = [(-1.1, 0.0), (-1.1, 0.80), (-0.42, 0.80), (-0.40, 0.66), (0.9, 0.66), (0.95, 0.56), (1.45, 0.56), (1.5, 0.0)]
    def shell(R0, x0, x1, thick, m, name):
        rings = []
        for i in range(25):
            x = x0 + (x1 - x0) * i / 24
            rings.append([V((x, math.cos(a) * R0, math.sin(a) * R0)) for a in np.linspace(-math.pi / 2, math.pi / 2, 17)])
        return rings
    segs = [(0.8, -1.1, -0.4), (0.66, -0.4, 0.92), (0.56, 0.92, 1.5)]
    for (R0, x0, x1) in segs:
        outer = loft("casing", shell(R0, x0, x1, 0.05, cast, "c"), [cast], closed=False, caps=(False, False), crease=60.0); add(outer)
        innr = loft("casing_in", shell(R0 - 0.07, x0, x1, 0.05, inner, "ci")[::-1], [inner], closed=False, caps=(False, False), crease=60.0); add(innr)
        for sz in (1, -1):
            add(box("lip", ((x0 + x1) / 2, 0.04, sz * (R0 - 0.035)), (x1 - x0, 0.12, 0.09), cast, bevel=0.012))
    for x in (-0.4, 0.92):                                          # step rings + end plates
        for R0 in ((0.8, 0.66) if x < 0 else (0.66, 0.56)): pass
    # bolts along the flange lips
    bp = [(x, 0.04, s * (R0 - 0.035) + 0.0) for (R0, x0, x1) in segs for x in np.linspace(x0 + 0.1, x1 - 0.1, max(3, int((x1 - x0) / 0.22))) for s in (1, -1)]
    add(rivets("lip_bolts", [(x, y - 0.0, z + (0.05 if z > 0 else -0.05)) for (x, y, z) in bp], 0.026, steel, axis=(0, 0, 1)))
    # ---- rotor
    rot = bpy.data.objects.new("rotor", None); bpy.context.scene.collection.objects.link(rot); rot.parent = root; B.rotor = rot
    add(tube("shaft", V((-2.6, 0, 0)), V((2.8, 0, 0)), 0.13, steel, n=36), rot)
    # radial-vane wheel at the steam inlet (left)
    add(revolve("wheel_disc", [(-0.95, 0.13), (-0.95, 0.58), (-0.9, 0.6), (-0.84, 0.6), (-0.8, 0.13)], steel, n=64, axis="x", close=True), rot)
    vs = []
    for k in range(40):
        a = 2 * math.pi * k / 40; r = 0.68
        vs.append(box("vane", (-0.88, math.cos(a) * r, math.sin(a) * r), (0.17, 0.02, 0.16), steel, rot=(a, 0, 0)))
    for k in range(40):
        a = 2 * math.pi * k / 40; r = 0.58
        vs.append(box("vane2", (-0.88, math.cos(a) * r, math.sin(a) * r), (0.17, 0.02, 0.14), steel, rot=(a - 0.2, 0, 0)))
    add(merged("vanes", vs, steel), rot)
    # drum with blade rows + glowing core section
    for (x0, x1, r, mm) in ((-0.78, -0.34, 0.2, steel), (-0.3, 0.3, 0.34, hot), (0.34, 0.88, 0.3, steel)):
        add(revolve("drum", [(x0, 0.12), (x0, r), (x1, r), (x1, 0.12)], mm, n=48, axis="x", close=True), rot)
        rows = []
        for q in range(int((x1 - x0) / 0.05)):
            x = x0 + 0.04 + q * 0.05; rows.append(revolve("brow", [(0.0, r - 0.002), (0.012, r + 0.045 + 0.01 * q), (0.024, r)], steel, n=56, axis="x", c=(x, 0, 0), close=True))
        if rows: add(merged("blade_rows", rows, steel), rot)
    # copper coil bands + a vertical-turned coil at the right end
    coils = []
    for (xc, rc, nn) in ((-0.62, 0.25, 5), (0.62, 0.40, 9), (0.98, 0.38, 6)):
        for q in range(nn): coils.append(TU.torus("coil", rc, 0.035, copper, (xc + (q - nn / 2) * 0.062, 0, 0), rot=(0, math.pi / 2, 0), n=48))
    add(merged("coils", coils, copper), rot)
    # flanged couplings + pedestal bearings (brass) + shaft ends
    for x in (-2.0, 2.15):
        add(revolve("coupling", [(x, 0.13), (x, 0.3), (x + 0.1, 0.3), (x + 0.1, 0.13)], steel, n=40, axis="x", close=True), rot)
        add(rivets("coupling_bolts", [(x + 0.1, math.cos(a) * 0.24, math.sin(a) * 0.24) for a in np.linspace(0, 2 * math.pi, 9)[:-1]], 0.026, brass, axis=(1, 0, 0)), rot)
    for x in (-1.45, 1.75):
        add(box("pedestal", (x, 0, -0.45), (0.5, 0.6, 0.5), cast, bevel=0.02)); add(box("brass_bearing", (x, 0, -0.1), (0.42, 0.42, 0.26), brass, bevel=0.03))
        add(revolve("brass_sleeve", [(x - 0.21, 0.16), (x - 0.21, 0.21), (x + 0.21, 0.21), (x + 0.21, 0.16)], brass, n=32, axis="x", close=True))
    # ---- steam pipes: curved, flanged
    for (x, rr) in ((-0.15, 0.1), (1.1, 0.09)):
        pp = pipe("steampipe", [(x, 0.0, 0.7), (x, 0.0, 1.05), (x - 0.35, 0.0, 1.3), (x - 0.95, 0.4, 1.35)], rr, iron)
        for o in pp: add(o)
        add(flange("pflange", (x, 0, 0.72), "z", rr * 1.9, 0.045, steel)[0])
        add(revolve("valve_wheel", [(0.0, 0.0), (0.0, 0.14), (0.02, 0.14), (0.02, 0.0)], brass, n=24, axis="y", c=(x + 0.0, 0.0, 1.12), close=True))
    for (x, y) in ((-0.9, 0.0), (1.2, 0.35)):
        for o in pipe("steampipe2", [(x, y, -0.55), (x, y, -0.2), (x + 0.2, y + 0.3, 0.25)], 0.07, iron): add(o)
    # ---- back wall of the hull + frames
    add(box("hullwall", (0.3, 2.05, 0.35), (6.2, 0.1, 2.6), wallm, bevel=0.02))
    for x in np.linspace(-2.6, 3.0, 8): add(box("frame", (x, 1.97, 0.3), (0.12, 0.1, 2.6), iron, bevel=0.01))
    add(rivets("wall_rivets", [(x, 1.99, z) for x in np.linspace(-2.9, 3.4, 26) for z in (-0.85, -0.2, 0.5, 1.2)], 0.03, rust, axis=(0, 1, 0)))
    # ---- plank deck with opening above the turbine; steel edge beams, rails, bollards, winch
    zdk = 1.22
    def slab(name, x0, x1, y0, y1): return box(name, ((x0 + x1) / 2, (y0 + y1) / 2, zdk), (x1 - x0, y1 - y0, 0.1), plank, bevel=0.008)
    add(slab("deck_back", -2.9, 3.4, 1.25, 2.05)); add(slab("deck_left", -2.9, -2.1, -1.9, 1.25)); add(slab("deck_right", 2.1, 3.4, -1.9, 1.25))
    add(slab("deck_front", -2.9, 3.4, -1.9, -1.2))
    for (x0, x1, y0, y1) in ((-2.9, 3.4, 1.25, 2.05), (-2.9, -2.1, -1.9, 1.25), (2.1, 3.4, -1.9, 1.25), (-2.9, 3.4, -1.9, -1.2)):
        add(box("deckbeam", ((x0 + x1) / 2, (y0 + y1) / 2, zdk - 0.14), (x1 - x0, y1 - y0 - 0.06, 0.16), iron, bevel=0.01))
    for sy in (-1.9, 1.95):
        add(box("edge", (0.25, sy, zdk - 0.02), (6.4, 0.12, 0.2), iron, bevel=0.012))
    add(rivets("edge_rivets", [(x, sy, zdk + 0.08) for x in np.linspace(-2.9, 3.4, 30) for sy in (-1.9, 1.95)], 0.03, steel, axis=(0, 0, 1)))
    for sy in (1.95,):                                                    # rails (front side cut away like the reference)
        xs = np.linspace(-2.8, 3.3, 9)
        for x in xs: add(tube("stanchion", V((x, sy, zdk)), V((x, sy, zdk + 0.95)), 0.022, steel, n=6))
        for dz in (0.4, 0.95): add(tube("rail", V((-2.8, sy, zdk + dz)), V((3.3, sy, zdk + dz)), 0.017, steel, n=6))
    for (x, y) in ((1.7, 1.7), (2.1, 1.7)): add(revolve("bollard", [(0.0, 0.1), (0.2, 0.08), (0.34, 0.12), (0.4, 0.0)], iron, n=16, axis="z", c=(x, y, zdk + 0.05), close=True))
    add(box("winch_base", (3.0, 1.75, zdk + 0.1), (0.7, 0.5, 0.2), iron)); add(tube("winch_drum", V((2.8, 1.75, zdk + 0.36)), V((3.2, 1.75, zdk + 0.36)), 0.19, iron, n=24))
    for k in range(10): add(tube("rope", V((2.8 + k * 0.04, 1.75, zdk + 0.36)), V((2.8 + k * 0.04, 1.75, zdk + 0.37)), 0.2, mat("e_rope", "#8a7a5a", 0.9, tag=tag), n=18))
    # ---- hatch leaves: hinge empties on the opening edges (front leaf opens outward to lie flat on the front deck, back leaf the other way)
    B.leaves = []
    for (name, yh, sgn) in (("hatch_front", -1.2, -1), ("hatch_back", 1.25, 1)):
        h = bpy.data.objects.new(name + "_hinge", None); bpy.context.scene.collection.objects.link(h); h.parent = root; h.location = (-0.0, yh, zdk)
        w = 1.2 if sgn < 0 else 0.0
        lf = box(name, (0.0, -sgn * 0.0, 0.0), (4.2, 1.2, 0.1), plank, bevel=0.008); lf.parent = h; lf.location = (0.0, -sgn * 0.6, 0.0)
        bm_ = box(name + "_frame", (0, 0, -0.07), (4.2, 1.2, 0.04), plank, bevel=0.004); bm_.parent = lf
        for xb in np.linspace(-1.9, 1.9, 5): bt = box(name + "_batten", (xb, 0, -0.1), (0.1, 1.2, 0.05), iron, bevel=0.005); bt.parent = lf
        hs = tube("hinge_pin", V((-2.1, 0, 0.02)), V((2.1, 0, 0.02)), 0.04, steel, n=8); hs.parent = h
        B.leaves.append((h, sgn))
    B.zdk = zdk; B.hot = hot; return B

def set_hatch(B, k):
    """k 0 closed .. 1 open: front leaf swings out and lies on the front deck, back leaf stands up against the hull wall"""
    for (h, sgn) in B.leaves: h.rotation_euler = (math.radians((168.0 if sgn < 0 else 104.0) * k) * (-sgn), 0, 0)
