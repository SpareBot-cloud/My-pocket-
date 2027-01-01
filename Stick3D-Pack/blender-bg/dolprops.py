# Models built for the one dollar counterfeiter Short: small roller press (after the reference photo), pushcart, printing plate, bundle of notes, 1940s sedan, movie camera, studio lamp.
import math, random
import bpy, bmesh
from mathutils import Vector as V, Matrix
import dolkit as K
from dolkit import box, tube, revolve, mat, lin, paint, pbr
P = K.GEN + "/pics/"
BW, BH = 0.1566, 0.0666

def gear(c, r, w, m, teeth=32, axis="x", spokes=0):
    """spur gear, axis along x through c"""
    bm = bmesh.new(); n = teeth * 4; pr = []
    for i in range(n): a = 2 * math.pi * i / n; q = r * (1.0 if i % 4 in (0, 1) else 0.88); pr.append((q * math.cos(a), q * math.sin(a)))
    A = [bm.verts.new((-w / 2, y, z)) for y, z in pr]; B = [bm.verts.new((w / 2, y, z)) for y, z in pr]; [bm.faces.new((A[i], A[(i + 1) % n], B[(i + 1) % n], B[i])) for i in range(n)]
    ri = r * 0.72; ring = lambda x, q: [bm.verts.new((x, q * math.cos(2 * math.pi * i / n), q * math.sin(2 * math.pi * i / n))) for i in range(n)]
    a1, b1 = ring(-w / 2, ri), ring(w / 2, ri); a2, b2 = ring(-w * 0.22, ri * 0.97), ring(w * 0.22, ri * 0.97)
    for i in range(n): j = (i + 1) % n; bm.faces.new((A[i], A[j], a1[j], a1[i])); bm.faces.new((B[i], B[j], b1[j], b1[i])); bm.faces.new((a1[i], a1[j], a2[j], a2[i])); bm.faces.new((b1[i], b1[j], b2[j], b2[i]))
    bm.faces.new(a2); bm.faces.new(b2); o = K.finish("gear", bm, [m], crease=30); o.location = c; h = tube("hub", (-w * 0.8, 0, 0), (w * 0.8, 0, 0), r * 0.2, m, n=20); h.parent = o; return o
def press():
    """table-top roller press ~0.42 m tall: two cast side frames with screw tops, two rollers, two gears and a crank on the left (-x) side, feed board toward -y.
    returns (root, parts) ; parts["turn"](angle) rolls everything, handle tip = parts["tip"](angle) in press space"""
    iron = K.IRON(); st = K.STEEL(); wood = pbr("dark_wood", 0.5, local=True, rough=0.8); g = {}
    def mk():
        box("base", (0, 0, 0.02), (0.44, 0.24, 0.04), wood, bevel=0.006)
        for x in (-0.145, 0.145):
            for y in (-0.045, 0.045): box("post", (x, y, 0.205), (0.034, 0.030, 0.33), iron, bevel=0.007)
            box("foot", (x, 0, 0.055), (0.05, 0.18, 0.03), iron, bevel=0.008); box("yoke", (x, 0, 0.372), (0.046, 0.135, 0.034), iron, bevel=0.009); box("bear", (x, 0, 0.268), (0.036, 0.058, 0.07), st, bevel=0.005); box("bear2", (x, 0, 0.158), (0.036, 0.058, 0.07), st, bevel=0.005)
            tube("scr", (x, 0, 0.30), (x, 0, 0.44), 0.009, st, n=16); revolve("knob", [(0.42, 0.0), (0.42, 0.017), (0.432, 0.021), (0.446, 0.017), (0.446, 0.0)], K.BRASS(), n=24, axis="z").location.x = x
        tube("tie", (-0.145, 0, 0.372), (0.145, 0, 0.372), 0.010, iron)
        r1 = revolve("roll1", [(-0.126, 0.0), (-0.126, 0.046), (0.126, 0.046), (0.126, 0.0)], mat("rollsteel", "#8f9499", 0.28, metal=1.0, grime=0.5), n=48, axis="x"); r1.location = (0, 0, 0.268); r2 = revolve("roll2", [(-0.126, 0.0), (-0.126, 0.050), (0.126, 0.050), (0.126, 0.0)], mat("rollink", "#1d4a30", 0.22, coat=0.8), n=48, axis="x"); r2.location = (0, 0, 0.168)
        tube("ax1", (-0.21, 0, 0.268), (0.16, 0, 0.268), 0.010, st); tube("ax2", (-0.21, 0, 0.168), (0.16, 0, 0.168), 0.010, st)
        g1, g2 = gear((-0.180, 0, 0.268), 0.050, 0.018, iron, 24), gear((-0.180, 0, 0.168), 0.054, 0.018, iron, 26)
        cr = K.empty("crank", (-0.215, 0, 0.268)); arm = box("arm", (0, 0, 0.055), (0.012, 0.020, 0.125), iron, bevel=0.004); tip = tube("grip", (0, 0, 0.11), (-0.085, 0, 0.11), 0.0115, pbr("rosewood_veneer1", 0.1, local=True, coat=0.4), n=18); hub = tube("hub", (-0.012, 0, 0), (0.012, 0, 0), 0.018, iron); [setattr(q, "parent", cr) for q in (arm, tip, hub)]
        fb = box("feed", (0, -0.155, 0.216), (0.24, 0.20, 0.008), wood, rot=(math.radians(16), 0, 0), bevel=0.002); [box("leg", (x, -0.225, 0.105), (0.014, 0.014, 0.17), wood) for x in (-0.105, 0.105)]
        g.update(r1=r1, r2=r2, g1=g1, g2=g2, cr=cr)
    root = K.group(mk, name="press")
    def turn(a): g["cr"].rotation_euler = (a, 0, 0); g["r1"].rotation_euler = (a, 0, 0); g["g1"].rotation_euler = (a, 0, 0); g["r2"].rotation_euler = (-a * 0.92, 0, 0); g["g2"].rotation_euler = (-a * 0.92 + 0.12, 0, 0)
    tip = lambda a: root.matrix_world @ (V((-0.215, 0, 0.268)) + Matrix.Rotation(a, 3, "X") @ V((-0.05, 0, 0.11)))
    return root, {"turn": turn, "tip": tip}
def note(kind="wrong", s=0.0, curl=1.0):
    o = K.sheet("note", BW, BH, K.pic(P + f"bill_{kind}.png", rough=0.72, sss=0.3), lambda u, v: ((u - 0.5) * BW, (v - 0.5) * BH, curl * (0.004 * math.sin(u * 5 + s) + 0.003 * math.sin(v * 4 + u * 3 + s * 2))), 20, 8); return o
def bundle(n=1):
    """thick wad of notes with a paper band; lies flat, origin at the bottom"""
    def mk():
        m = K.pic(P + "bill_wrong.png", rough=0.72); side = mat("papers", "#cfd3b4", 0.9); box("wad", (0, 0, 0.012), (BW, BH, 0.024), side, bevel=0.0015)
        for i in range(5): box("sl", (0.0006 * (-1) ** i, 0.0005 * (i % 3 - 1), 0.003 + i * 0.0045), (BW + 0.0012, BH + 0.0012, 0.0012), side)
        K.sheet("top", BW, BH, m, lambda u, v: ((u - 0.5) * BW, (v - 0.5) * BH, 0.0252), 1, 1); box("band", (0, 0, 0.0125), (0.028, BH + 0.003, 0.0275), mat("band", "#b9793a", 0.8), bevel=0.001)
    return K.group(mk, name="bundle")
def plate(kind="wrong"):
    """engraved metal printing plate, mirror-reversed picture; stands facing -y, origin at its centre"""
    def mk():
        m = bpy.data.materials.new("plate"); m.use_nodes = True; nt = m.node_tree; b = nt.nodes["Principled BSDF"]; t = nt.nodes.new("ShaderNodeTexImage"); t.image = bpy.data.images.load(P + f"bill_{kind}.png"); bw = nt.nodes.new("ShaderNodeRGBToBW"); nt.links.new(t.outputs[0], bw.inputs[0]); r = nt.nodes.new("ShaderNodeMapRange"); r.inputs[1].default_value = 0.1; r.inputs[2].default_value = 0.6; nt.links.new(bw.outputs[0], r.inputs[0])
        mx = nt.nodes.new("ShaderNodeMix"); mx.data_type = "RGBA"; mx.inputs[6].default_value = (0.07, 0.03, 0.018, 1); mx.inputs[7].default_value = (0.86, 0.40, 0.20, 1); nt.links.new(r.outputs[0], mx.inputs[0]); nt.links.new(mx.outputs[2], b.inputs["Base Color"]); b.inputs["Metallic"].default_value = 0.85; b.inputs["Roughness"].default_value = 0.34; bp = nt.nodes.new("ShaderNodeBump"); bp.inputs[0].default_value = 0.6; bp.inputs[1].default_value = 0.002; nt.links.new(r.outputs[0], bp.inputs["Height"]); nt.links.new(bp.outputs[0], b.inputs["Normal"])
        box("pl", (0, 0.006, 0), (BW * 1.75, 0.011, BH * 1.95), mat("plateedge", "#b0653c", 0.35, metal=0.9, grime=0.6), bevel=0.002); K.quad("face", (0, -0.0004, 0), BW * 1.7, BH * 1.85, m, uv=((1, 0), (0, 0), (0, 1), (1, 1)))
    return K.group(mk, name="plate")
def spoked_wheel(r=0.33, n=12, w=0.045):
    """wooden cart wheel with an iron tyre, axis along y"""
    wd = pbr("wood_planks_grey", 0.6, local=True, tint="#b98a5c"); ir = K.IRON()
    def mk():
        revolve("tyre", [(-w / 2, r * 0.97), (-w / 2, r), (w / 2, r), (w / 2, r * 0.97), (-w / 2, r * 0.97)], ir, n=64, axis="y"); revolve("felly", [(-w * 0.42, r * 0.84), (-w * 0.42, r * 0.97), (w * 0.42, r * 0.97), (w * 0.42, r * 0.84), (-w * 0.42, r * 0.84)], wd, n=64, axis="y"); revolve("hub", [(-w * 1.3, 0.0), (-w * 1.3, r * 0.10), (-w * 0.6, r * 0.17), (w * 0.6, r * 0.17), (w * 1.3, r * 0.10), (w * 1.3, 0.0)], wd, n=24, axis="y")
        for i in range(n): a = 2 * math.pi * i / n; d = V((math.cos(a), 0, math.sin(a))); tube("sp", d * r * 0.13, d * r * 0.88, 0.0125, wd, n=10, r2=0.010)
    return K.group(mk, name="wheel")
def pushcart(load=True, small=False):
    """junk collector's two-wheel handcart, travels along -x (handles toward +x). returns (root, wheels)"""
    wd = pbr("weathered_planks", 0.8, local=True, tint="#d2ab7c") if False else pbr("brown_planks_05", 1.0, local=True); dk = pbr("dark_wooden_planks", 0.9, local=True, bright=1.25); wh = []
    def mk():
        for i in range(6): box("plank", (0, -0.25 + 0.1 * i, 0.46), (1.02, 0.094, 0.024), wd, bevel=0.003)
        for y in (-0.31, 0.31):
            tube("shaft", (-0.52, y * 0.86, 0.425), (0.95, y * 0.80, 0.66), 0.019, dk, n=12); box("side", (0, y, 0.58), (1.04, 0.022, 0.10), wd, bevel=0.003); box("side2", (0, y, 0.70), (1.04, 0.022, 0.08), wd, bevel=0.003)
            for x in (-0.48, 0, 0.48): box("stake", (x, y * 1.04, 0.59), (0.04, 0.024, 0.32), dk, bevel=0.003)
        for x in (-0.51, 0.51): box("end", (x, 0, 0.60), (0.022, 0.62, 0.18), wd, bevel=0.003)
        tube("bar", (0.93, -0.25, 0.655), (0.93, 0.25, 0.655), 0.016, dk); tube("axle", (-0.05, -0.40, 0.34), (-0.05, 0.40, 0.34), 0.016, K.IRON()); box("bolster", (-0.05, 0, 0.40), (0.07, 0.58, 0.07), dk, bevel=0.004); [tube("leg", (0.42, y, 0.45), (0.46, y, 0.02), 0.014, dk) for y in (-0.24, 0.24)]
        for y in (-0.375, 0.375): w = spoked_wheel(0.335); w.location = (-0.05, y, 0.34); wh.append(w)
        if load:
            K.ph("wooden_crate_02", (-0.24, 0.05, 0.475), 0.15, 0.62); K.ph("brass_pot_01", (0.12, -0.12, 0.475), 0.3, size=0.21); K.ph("vintage_suitcase", (0.22, 0.13, 0.475), 0.1, 0.55, only="suitcase_01"); K.ph("mantel_clock_01", (-0.24, -0.02, 0.76), -0.1, size=0.15); K.ph("brass_pan_01", (0.38, -0.16, 0.50), (0, math.radians(-64), 0.2), 0.8); K.ph("wooden_broom", (0.02, 0.24, 0.52), (0, math.radians(62), 0.0), 0.85)
            K.ph("old_tyre", (0.18, 0.22, 0.60), (math.radians(78), 0, 0), size=0.13)
    return K.group(mk, name="cart"), wh
