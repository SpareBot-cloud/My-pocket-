# Two steam locomotives + tenders + mail vans for the blastpipe Short, after Arghya's reference photos (GWR "Castle" side view, Black Five on the mountain curve,
# NSW 38-class mail train; shapes only, no real names). Metres, +x = forward, +y left, rail top z = 0, origin under the middle driving axle. One root empty per vehicle.
#   green : 4-6-0, taper boiler, Belpaire firebox, splashers, brass safety-valve bonnet, tall SLIM copper-capped chimney.
#   silver: 4-6-2, big polished boiler, bullet nose, high running board, red wheels, WIDE flared open chimney.
# drive(v, dist) turns the wheels and moves the rods; v.anim = every object that moves inside the vehicle (for motion-blur keys). usage: python blsloco.py out.blend
import os, sys, math, random
import bpy, bmesh
import numpy as np
from mathutils import Vector, Matrix
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import jetscene as JS, jet as J, tuntrain as TT
from jet import mat, box, tube, loft, revolve, finish, V, lin
FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
class Veh: pass
def _veh(name):
    v = Veh(); v.root = bpy.data.objects.new(name, None); bpy.context.scene.collection.objects.link(v.root); v.parts = []; v.anim = []; v.tag = name; v.wheels = []; return v
def add(v, o, parent=None): o.parent = parent or v.root; o.matrix_parent_inverse = Matrix.Identity(4); v.parts.append(o); return o
def merge(name, objs):
    """many small meshes -> one object (keeps materials and shading), so a loco is ~40 objects and not 600"""
    bm = bmesh.new(); mats = []
    for o in objs:
        me = o.data; M = o.matrix_basis; n0 = len(bm.faces); idx = []
        for m in me.materials:
            if m not in mats: mats.append(m)
            idx.append(mats.index(m))
        tmp = me.copy(); tmp.transform(M); bm.from_mesh(tmp); bpy.data.meshes.remove(tmp); bm.faces.ensure_lookup_table()
        for f in bm.faces[n0:]: f.material_index = idx[min(f.material_index, len(idx) - 1)] if idx else 0
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    for m in mats: me.materials.append(m)
    for o in objs: d = o.data; bpy.data.objects.remove(o); bpy.data.meshes.remove(d)
    ob = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(ob); return ob
def text(s, size, loc, rot, m, extrude=0.004, font=FONT, align="CENTER", spacing=1.0):
    cu = bpy.data.curves.new("txt", "FONT"); cu.body = s; cu.size = size; cu.extrude = extrude; cu.align_x = align; cu.align_y = "CENTER"; cu.font = bpy.data.fonts.load(font, check_existing=True); cu.space_character = spacing
    o = bpy.data.objects.new("txt", cu); bpy.context.scene.collection.objects.link(o); bpy.context.view_layer.update(); me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); bpy.data.objects.remove(o)
    me.materials.clear(); me.materials.append(m); ob = bpy.data.objects.new("txt", me); bpy.context.scene.collection.objects.link(ob); ob.location = loc; ob.rotation_euler = rot; bpy.context.view_layer.update(); return ob
SIDE_L, SIDE_R = (math.radians(90), 0, math.pi), (math.radians(90), 0, 0)          # text on the left (+y) / right (-y) side of a vehicle
FRONT = (math.radians(90), 0, math.radians(90))                                      # text on a face that looks to +x

# ---------------------------------------------------------------- wheels
def wheel(name, r, nsp, paint, steel, crank=0.0, ty=0.13, flip=1):
    """spoked wheel turning about y, outside face toward flip*y; crank = crank-pin radius (0 = plain wheel). Tyre + flange, tapered spokes, hub, crank boss, balance weight"""
    o = []; w = ty
    o.append(revolve("tyre", [(-w / 2 * flip, r - 0.085), (-w / 2 * flip, r + 0.028), (-w / 2 * flip + 0.03 * flip, r + 0.028), (-w / 2 * flip + 0.042 * flip, r + 0.004), (w / 2 * flip, r - 0.004), (w / 2 * flip, r - 0.085)], steel, n=64, axis="y", crease=30))
    o.append(revolve("rim", [(-w * 0.4 * flip, r - 0.15), (-w * 0.4 * flip, r - 0.08), (w * 0.42 * flip, r - 0.08), (w * 0.42 * flip, r - 0.15), (-w * 0.4 * flip, r - 0.15)], paint, n=64, axis="y", crease=30))
    hub = 0.17 * r + 0.05
    o.append(revolve("hub", [(-w * 0.5 * flip, 0.0), (-w * 0.5 * flip, hub), (w * 0.62 * flip, hub), (w * 0.72 * flip, hub * 0.72), (w * 0.72 * flip, 0.0)], paint, n=28, axis="y", crease=30))
    for i in range(nsp):
        a = 2 * math.pi * i / nsp; d = V((math.cos(a), 0, math.sin(a))); t = tube("sp", d * hub * 0.9, d * (r - 0.12), 0.040 * (0.6 + 0.4 * r), paint, n=6, r2=0.028 * (0.6 + 0.4 * r)); o.append(t)
    if crank:
        o.append(tube("boss", V((crank, -w * 0.4 * flip, 0)), V((crank, w * 0.72 * flip, 0)), 0.15, paint, n=20)); o.append(tube("web", V((0, 0, 0)), V((crank, 0, 0)), 0.10, paint, n=10))
        a0, a1 = math.radians(128), math.radians(232); n = 14; ro, ri = r - 0.10, r - 0.42                            # balance weight opposite the crank
        ring = [V((math.cos(a0 + (a1 - a0) * k / n) * ro, 0, math.sin(a0 + (a1 - a0) * k / n) * ro)) for k in range(n + 1)] + [V((-ri, 0, math.sin(a1) * ro * 0.5)), V((-ri, 0, math.sin(a0) * ro * 0.5))]
        o.append(loft("bal", [[p + V((0, -w * 0.36 * flip, 0)) for p in ring], [p + V((0, w * 0.47 * flip, 0)) for p in ring]], [paint], crease=30))
    return merge(name, o)

# ---------------------------------------------------------------- shells
def boiler_ring(x, r, zc, n=48, a0=0.0, a1=2 * math.pi):
    return [V((x, math.sin(a0 + (a1 - a0) * j / n) * r, zc + math.cos(a0 + (a1 - a0) * j / n) * r)) for j in range(n if a1 - a0 >= 6.28 else n + 1)]
def belpaire_ring(x, w, ztop, zbot, r=0.2, wb=None, n=6):
    """firebox section: flat-ish top with round shoulders, sides leaning in toward the foundation ring"""
    wb = wb or w * 0.86; pts = [V((x, -wb, zbot)), V((x, -w, zbot + (ztop - zbot) * 0.55))]
    for k in range(n + 1): a = math.pi - (math.pi / 2) * k / n; pts.append(V((x, -w + r + r * math.cos(a), ztop - r + r * math.sin(a) + 0.0)))
    pts += [V((x, -w * 0.4, ztop + 0.03)), V((x, w * 0.4, ztop + 0.03))]
    for k in range(n + 1): a = math.pi / 2 - (math.pi / 2) * k / n; pts.append(V((x, w - r + r * math.cos(a), ztop - r + r * math.sin(a))))
    return pts + [V((x, w, zbot + (ztop - zbot) * 0.55)), V((x, wb, zbot))]
def band(x, r, zc, m, w=0.05, dr=0.012): return revolve("band", [(x - w / 2, r), (x - w / 2, r + dr), (x + w / 2, r + dr), (x + w / 2, r)], m, n=48, c=(0, 0, zc), crease=30)
def pipe(name, pts, r, m, n=8): return merge(name, [tube("p", a, b, r, m, n=n) for a, b in zip(pts, pts[1:])] + [_ball(p, r, m) for p in pts[1:-1]])
def _ball(p, r, m):
    bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=10, v_segments=6, radius=r); o = finish("ball", bm, [m]); o.location = V(p); bpy.context.view_layer.update(); return o
def mats(kind):
    K = kind; m = {}
    if kind == "green": m["body"] = mat("gbody", "#174a2a", 0.3, 0.0, coat=0.9, coat_rough=0.06, grime=0.3); m["line"] = mat("gline", "#e6c878", 0.4, coat=0.4); m["wheel"] = mat("gwheel", "#1d4a2e", 0.45, 0.0, coat=0.5, grime=0.5); m["cap"] = mat("copper", "#c8713a", 0.22, 1.0, grime=0.2); m["cabin"] = mat("gcabin", "#d9cfae", 0.6)
    else: m["body"] = mat("sbody", "#ccd2d9", 0.27, 0.70, coat=0.6, coat_rough=0.05, grime=0.22); m["line"] = mat("sline", "#b3151c", 0.35, coat=0.6); m["wheel"] = mat("swheel", "#a3171c", 0.4, 0.0, coat=0.6, grime=0.45); m["cap"] = mat("chimblk", "#1a1b1d", 0.4, 0.4, grime=0.3); m["cabin"] = mat("scabin", "#8f959c", 0.5, 0.2)
    m["black"] = mat("locoblack", "#141517", 0.42, 0.2, coat=0.45, coat_rough=0.12, grime=0.4); m["matt"] = mat("smokeblack", "#18191b", 0.62, 0.2, coat=0.15, grime=0.5); m["steel"] = mat("rodsteel", "#b9bdc2", 0.24, 1.0, grime=0.25); m["tyre"] = mat("tyresteel", "#777b80", 0.3, 0.95, grime=0.4)
    m["brass"] = mat("brass", "#b48c46", 0.22, 1.0, grime=0.25); m["red"] = mat("bufred", "#b3151c", 0.35, coat=0.6, grime=0.3); m["hole"] = mat("chimhole", "#020202", 0.95); m["lamp"] = mat("lampglass" + K, "#fff4d8", 0.2, emit="#ffeac0", estr=5.0); m["white"] = mat("lampwhite", "#e9e6da", 0.4); m["coal"] = mat("coal", "#0d0d0f", 0.35, 0.0, coat=0.4)
    m["copper"] = mat("copperpipe", "#9a5a38", 0.32, 1.0, grime=0.4); m["glass"] = TT.glass(); return m

SPEC = {
    "green": dict(dr=1.0, dx=(2.2, 0.0, -2.35), bog=(3.8, 5.95), br=0.48, trail=None, zb=2.60, r1=0.80, r2=0.90, sbx=(3.95, 5.75), sbr=0.86, bf=-0.75, fbx=(-0.75, -3.35), cab=(-3.3, -5.15), run=1.42, chx=4.85, cyl=(4.35, 5.35), end=-5.35, front=6.75, cabz=1.42),
    "silver": dict(dr=0.98, dx=(2.4, 0.0, -2.4), bog=(4.0, 6.2), br=0.48, trail=(-4.9, 0.56), zb=2.72, r1=0.93, r2=1.0, sbx=(4.2, 6.1), sbr=0.97, bf=-1.4, fbx=(-1.4, -4.6), cab=(-4.6, -6.5), run=2.06, chx=5.05, cyl=(4.55, 5.6), end=-6.7, front=7.15, cabz=1.62),
}
def chimney(kind, S, M):
    """returns (objects, z of the mouth, radius of the mouth)"""
    zt = S["zb"] + S["sbr"]; x = S["chx"]; c = (x, 0, 0); o = []
    if kind == "green":
        zm = zt + 0.98; prof = [(zt - 0.12, 0.40), (zt - 0.02, 0.31), (zt + 0.06, 0.215), (zt + 0.16, 0.180), (zt + 0.70, 0.168)]
        o.append(revolve("chim", prof, M["matt"], n=40, axis="z", c=c, crease=40)); cap = [(zt + 0.69, 0.170), (zt + 0.71, 0.195), (zt + 0.74, 0.20), (zt + 0.78, 0.182), (zt + 0.86, 0.196), (zt + 0.93, 0.232), (zt + 0.97, 0.240), (zm, 0.225), (zm, 0.165), (zm - 0.05, 0.150)]
        o.append(revolve("chimcap", cap, M["cap"], n=40, axis="z", c=c, crease=25)); o.append(revolve("chimin", [(zm - 0.04, 0.152), (zm - 0.5, 0.14)], M["hole"], n=32, axis="z", c=c)); o.append(revolve("chimplug", [(zm - 0.5, 0.0), (zm - 0.5, 0.15)], M["hole"], n=32, axis="z", c=c)); return o, zm, 0.155
    zm = zt + 0.62; prof = [(zt - 0.22, 0.80), (zt - 0.02, 0.60), (zt + 0.08, 0.50), (zt + 0.18, 0.47), (zt + 0.34, 0.50), (zt + 0.50, 0.60), (zm - 0.03, 0.70), (zm, 0.72), (zm + 0.03, 0.70), (zm + 0.02, 0.65)]
    o.append(revolve("chim", prof, M["cap"], n=48, axis="z", c=c, crease=40)); o.append(revolve("chimring", [(zm - 0.09, 0.665), (zm - 0.07, 0.70), (zm - 0.03, 0.72), (zm - 0.02, 0.70)], M["line"], n=48, axis="z", c=c)); o.append(revolve("chimin", [(zm + 0.02, 0.655), (zm - 0.2, 0.56), (zm - 0.5, 0.44)], M["hole"], n=40, axis="z", c=c)); o.append(revolve("chimplug", [(zm - 0.5, 0.0), (zm - 0.5, 0.45)], M["hole"], n=32, axis="z", c=c)); return o, zm, 0.62

def loco(kind="green", tag="", shell=True, number=None):
    """shell=False leaves out boiler, smokebox, firebox and chimney (the see-through shots build their own); shell="cut" also leaves out everything on the near (+y) side"""
    CUT = shell == "cut"; shell = shell is True; NR = (-1,) if CUT else (-1, 1); S = SPEC[kind]; M = mats(kind); v = _veh("loco_" + kind + tag); v.S, v.M, v.kind = S, M, kind; st = []; A = st.append
    zb, r1, r2, sbr = S["zb"], S["r1"], S["r2"], S["sbr"]; sx0, sx1 = S["sbx"]; zr = S["run"]; F = S["front"]; cx0, cx1 = S["cab"]; cz = S["cabz"]; dr = S["dr"]; pop = 1 if kind == "green" else 0
    # frames, buffer beam, buffers, steps
    for sy in NR: A(box("frame", ((F + S["end"]) / 2, sy * 0.60, 0.98), (F - S["end"] - 0.1, 0.05, 0.62), M["black"], bevel=0.01))
    A(box("beam", (F, 0, 1.06), (0.10, 2.62, 0.46), M["red"], bevel=0.015))
    for sy in (-1, 1):
        A(tube("bufstock", V((F + 0.05, sy * 0.87, 1.06)), V((F + 0.33, sy * 0.87, 1.06)), 0.115, M["black"], n=18, r2=0.095)); A(tube("bufram", V((F + 0.33, sy * 0.87, 1.06)), V((F + 0.50, sy * 0.87, 1.06)), 0.055, M["steel"], n=14))
        A(revolve("bufhead", [(0.0, 0.0), (0.0, 0.225), (0.025, 0.225), (0.045, 0.18), (0.055, 0.0)], M["steel"], n=32, c=(F + 0.50, sy * 0.87, 1.06)))
        A(box("bufplate", (F + 0.055, sy * 0.87, 1.06), (0.02, 0.36, 0.36), M["black"], bevel=0.02))
    A(tube("hook", V((F + 0.05, 0, 1.06)), V((F + 0.30, 0, 1.06)), 0.045, M["steel"], n=10)); A(tube("hook2", V((F + 0.28, 0, 1.06)), V((F + 0.32, 0, 1.18)), 0.035, M["steel"], n=8))
    for k in range(3): A(tube("link", V((F + 0.27 + 0.02 * (k % 2), -0.04, 1.0 - 0.13 * k)), V((F + 0.27 + 0.02 * (k % 2), 0.04, 0.90 - 0.13 * k)), 0.022, M["steel"], n=6))
    A(pipe("vac", [V((F + 0.05, -0.33, 0.95)), V((F + 0.22, -0.33, 0.95)), V((F + 0.24, -0.33, 1.45)), V((F + 0.14, -0.33, 1.52))], 0.04, M["black"]))
    # running board: front platform over the cylinders, then the long board; valance below
    zf = 1.33; xs = [(F + 0.02, zf), (S["cyl"][1] + 0.25, zf), (S["cyl"][1] - 0.15, max(zr, 1.5) if kind == "silver" else 1.56), (S["cyl"][0] - 0.25, max(zr, 1.5) if kind == "silver" else 1.56), (S["cyl"][0] - 0.55, zr), (cx0 + 0.02, zr)]
    for (xa, za), (xb, zb_) in zip(xs, xs[1:]):
        y0, y1 = (-1.31, -0.62 if CUT and xb < S["cyl"][0] else 1.31); m_ = M["black"]
        A(loft("board", [[V((xa, y0, za)), V((xa, y1, za)), V((xa, y1, za + 0.035)), V((xa, y0, za + 0.035))], [V((xb, y0, zb_)), V((xb, y1, zb_)), V((xb, y1, zb_ + 0.035)), V((xb, y0, zb_ + 0.035))]], [m_], crease=20))
        for sy in NR:
            h = 0.13; A(loft("valance", [[V((xa, sy * 1.30, za - h)), V((xa, sy * 1.325, za - h)), V((xa, sy * 1.325, za + 0.04)), V((xa, sy * 1.30, za + 0.04))], [V((xb, sy * 1.30, zb_ - h)), V((xb, sy * 1.325, zb_ - h)), V((xb, sy * 1.325, zb_ + 0.04)), V((xb, sy * 1.30, zb_ + 0.04))]], [M["body"] if kind == "silver" else M["black"]], crease=20))
            A(loft("vline", [[V((xa, sy * 1.327, za - 0.03)), V((xa, sy * 1.329, za - 0.03)), V((xa, sy * 1.329, za - 0.005)), V((xa, sy * 1.327, za - 0.005))], [V((xb, sy * 1.327, zb_ - 0.03)), V((xb, sy * 1.329, zb_ - 0.03)), V((xb, sy * 1.329, zb_ - 0.005)), V((xb, sy * 1.327, zb_ - 0.005))]], [M["line"]], crease=20))
    for sy in NR:                                                   # front footsteps + cab steps
        for z in (0.55, 0.95): A(box("step", (F - 0.45, sy * 1.18, z), (0.34, 0.24, 0.03), M["black"]))
        A(box("stepside", (F - 0.45, sy * 1.10, 0.92), (0.03, 0.03, 0.85), M["black"]))
        for z in (0.42, 0.82, 1.15): A(box("step", (cx1 + 0.25, sy * 1.2, z), (0.40, 0.26, 0.03), M["black"]))
        for dx in (-0.2, 0.2): A(box("stepside", (cx1 + 0.25 + dx, sy * 1.12, 0.9), (0.03, 0.03, 1.0), M["black"]))
    # cylinders, valve chests, slide bars, outside steam pipes
    ca, cb = S["cyl"]; cyz = dr; v.cy = cyz; yc = 1.02; v.yrod = 1.045
    for sy in (-1, 1):
        A(tube("cyl", V((ca, sy * yc, cyz)), V((cb, sy * yc, cyz)), 0.33, M["body"], n=32)); A(tube("cylc", V((ca - 0.03, sy * yc, cyz)), V((ca, sy * yc, cyz)), 0.35, M["steel"], n=32)); A(tube("cylf", V((cb, sy * yc, cyz)), V((cb + 0.04, sy * yc, cyz)), 0.35, M["steel"], n=32)); A(tube("cyln", V((cb + 0.04, sy * yc, cyz)), V((cb + 0.09, sy * yc, cyz)), 0.12, M["steel"], n=20))
        A(tube("vch", V((ca + 0.02, sy * (yc - 0.10), cyz + 0.46)), V((cb - 0.02, sy * (yc - 0.10), cyz + 0.46)), 0.19, M["black"], n=24)); A(box("cylsad", ((ca + cb) / 2, sy * 0.80, cyz + 0.2), (cb - ca - 0.1, 0.42, 0.6), M["black"], bevel=0.04))
        for z in (0.22, -0.22): A(box("slidebar", (ca - 0.62, sy * v.yrod, cyz + z * 0.8), (1.2, 0.10, 0.055), M["steel"], bevel=0.008))
        A(box("motionplate", (ca - 1.18, sy * 0.92, cyz + 0.16), (0.05, 0.62, 0.62), M["black"], bevel=0.01))
        (CUT and sy > 0) or A(pipe("steampipe", [V((ca + 0.45, sy * 0.72, zb - 0.30 + 0.0)), V((ca + 0.45, sy * 0.98, zb - 0.72)), V((ca + 0.45, sy * 0.98, cyz + 0.5))], 0.12, M["black"], n=16)); A(pipe("drain", [V((cb - 0.05, sy * yc, cyz - 0.3)), V((cb - 0.0, sy * yc, 0.35)), V((cb + 0.5, sy * (yc - 0.05), 0.3))], 0.022, M["copper"], n=6))
    if shell:
        # boiler, smokebox, firebox
        A(revolve("boiler", [(S["bf"], r2), (S["bf"] + 1.6, r2 - 0.01), (sx0, r1)], M["body"], n=56, c=(0, 0, zb)))
        A(revolve("smokebox", [(sx0 - 0.02, r1), (sx0 - 0.02, sbr), (sx1, sbr), (sx1 + 0.03, sbr - 0.015)], M["matt"] if kind == "green" else M["body"], n=56, c=(0, 0, zb), crease=30))
        A(revolve("sbring", [(sx1 - 0.04, sbr), (sx1 - 0.04, sbr + 0.02), (sx1 + 0.02, sbr + 0.02), (sx1 + 0.035, sbr - 0.02)], M["matt"], n=56, c=(0, 0, zb), crease=30))
        if kind == "green":
            R = 0.70; A(revolve("sbface", [(sx1 + 0.03, sbr - 0.01), (sx1 + 0.035, R)], M["matt"], n=56, c=(0, 0, zb))); A(revolve("sbdoor", [(sx1 + 0.03, R + 0.01), (sx1 + 0.06, R)] + [(sx1 + 0.06 + 0.17 * (1 - (k / 8) ** 2), R * k / 8) for k in range(8, -1, -1)], M["matt"], n=56, c=(0, 0, zb), crease=60))
            A(revolve("sbrim", [(sx1 + 0.035, R + 0.035), (sx1 + 0.07, R + 0.02), (sx1 + 0.075, R - 0.02)], M["steel"], n=56, c=(0, 0, zb)))
            dcx = lambda q: sx1 + 0.06 + 0.17 * (1 - (q / R) ** 2)
            for z in (0.26, -0.26):
                n = 10; A(loft("strap", [[V((dcx(math.hypot(y, z)) + dx, y, zb + z + dz)) for dx, dz in ((0.0, -0.035), (0.028, -0.035), (0.028, 0.035), (0.0, 0.035))] for y in [-0.66 + 0.98 * i / n for i in range(n + 1)]], [M["steel"]], crease=30))
            A(tube("dart", V((sx1 + 0.2, 0, zb)), V((sx1 + 0.33, 0, zb)), 0.035, M["steel"], n=10)); A(tube("dart1", V((sx1 + 0.29, 0, zb)), V((sx1 + 0.31, 0.12, zb - 0.26)), 0.018, M["steel"], n=8)); A(tube("dart2", V((sx1 + 0.32, 0, zb)), V((sx1 + 0.34, -0.06, zb - 0.28)), 0.018, M["steel"], n=8))
            A(box("numplate", (sx1 + 0.16, 0, zb + 0.47), (0.03, 0.74, 0.22), M["black"], rot=(0, -0.22, 0), bevel=0.01)); A(text(number or "1829", 0.22, (sx1 + 0.185, 0, zb + 0.465), (math.radians(90), 0, math.radians(90)), M["brass"]))
            lx = F - 0.02; A(revolve("ch_hr", [(0, 0)] * 2, M["steel"], n=3, c=(0, 0, -5)))
        else:                                                              # bullet nose of polished metal with a red ring and a big headlamp
            n = 14; prof = [(sx1 + 0.02, sbr)] + [(sx1 + 0.02 + 0.62 * math.sin(math.pi / 2 * k / n), sbr * math.cos(math.pi / 2 * k / n) ** 0.75) for k in range(1, n + 1)]
            A(revolve("nose", prof, M["body"], n=56, c=(0, 0, zb), crease=60)); A(revolve("nosering", [(sx1 - 0.02, sbr + 0.004), (sx1 - 0.01, sbr + 0.028), (sx1 + 0.05, sbr + 0.028), (sx1 + 0.06, sbr - 0.002)], M["line"], n=56, c=(0, 0, zb)))
            A(tube("hlamp", V((sx1 + 0.50, 0, zb + 0.10)), V((sx1 + 0.74, 0, zb + 0.10)), 0.20, M["steel"], n=32)); A(tube("hglass", V((sx1 + 0.74, 0, zb + 0.10)), V((sx1 + 0.75, 0, zb + 0.10)), 0.17, M["lamp"], n=32))
            A(box("numplate", (F + 0.06, 0, 1.06), (0.02, 0.8, 0.26), M["black"], bevel=0.01)); A(text(number or "4000", 0.20, (F + 0.075, 0, 1.055), (math.radians(90), 0, math.radians(90)), M["brass"]))
        A(box("saddle", ((sx0 + sx1) / 2 + 0.05, 0, (zb - sbr + 1.2) / 2 + 0.12), (1.3, 1.1, zb - sbr - 1.0), M["matt"], bevel=0.05))
        fb0, fb1 = S["fbx"]; w = 0.98 if kind == "green" else 1.08; zt_ = zb + r2 + 0.05
        A(loft("firebox", [belpaire_ring(fb0 + 0.02, w * 0.94, zt_ - 0.02, 1.45, 0.30), belpaire_ring(fb0 - 0.08, w, zt_ + 0.02, 1.42, 0.24), belpaire_ring(fb1, w, zt_ - 0.06, 1.42, 0.24)], [M["body"]], crease=35))
        # bands and lining
        for k in range(4): x = sx0 - 0.06 + (S["bf"] + 0.08 - sx0 + 0.06) * k / 3; r = r1 + (r2 - r1) * min(1, (sx0 - x) / (sx0 - S["bf"] - 1.6)); A(band(x, r, zb, M["black"] if kind == "green" else M["steel"], 0.055, 0.014)); [A(band(x + d, r, zb, M["line"], 0.014, 0.012)) for d in (-0.045, 0.045)] if kind == "green" else None
        for x in (fb0 - 0.16, fb1 + 0.12):
            rr = belpaire_ring(x, w + 0.008, zt_ + (0.026 if x > fb1 + 0.5 else -0.05), 1.45, 0.24); A(loft("fbband", [[p for p in rr], [p + V((0.05, 0, 0)) for p in rr]], [M["line"]], closed=False, crease=30))
        # dome / safety valves / whistle / top feed
        if kind == "green": A(revolve("bonnet", [(zb + 0.80, 0.30), (zb + 0.92, 0.20), (zb + 1.02, 0.15), (zb + 1.22, 0.135), (zb + 1.30, 0.17), (zb + 1.34, 0.15), (zb + 1.34, 0.05)], M["brass"], n=32, axis="z", c=(1.35, 0, 0), crease=40)); domx = None
        else:
            A(revolve("dome", [(zb + 0.86, 0.42), (zb + 0.96, 0.33)] + [(zb + 0.96 + 0.24 * math.sin(math.pi / 2 * k / 8), 0.33 * math.cos(math.pi / 2 * k / 8)) for k in range(1, 9)], M["body"], n=36, axis="z", c=(1.7, 0, 0), crease=60))
        for sy in (-1, 1): A(tube("sv", V((S["fbx"][0] - 0.75, sy * 0.13, zt_)), V((S["fbx"][0] - 0.75, sy * 0.13, zt_ + 0.17)), 0.05, M["brass"], n=14)); A(tube("whis", V((fb1 + 0.35, sy * 0.16 + 0.1, zt_ - 0.02)), V((fb1 + 0.35, sy * 0.16 + 0.1, zt_ + 0.24)), 0.035, M["brass"], n=12))
        # handrails with knobs, ejector pipe, lubricator pipes, washout plugs
        for sy in (-1, 1):
            hy, hz = 0.80 * (r2 + 0.07), zb + 0.60 * (r2 + 0.07); pts = [V((sx1 - 0.1, sy * (0.8 * (sbr + 0.06)), zb + 0.6 * (sbr + 0.06))), V((sx0, sy * hy * 0.96, hz - 0.01)), V((S["bf"], sy * hy, hz)), V((fb1 + 0.1, sy * (w + 0.06), hz + 0.02))]
            A(pipe("handrail", pts, 0.017, M["steel"])); [A(tube("knob", V((x, sy * hy * 0.90, zb + 0.55 * r2)), V((x, sy * hy, hz)), 0.02, M["steel"], n=8)) for x in np.linspace(sx0 - 0.5, S["bf"] + 0.3, 4)]
            A(pipe("feed", [V((fb1 + 0.2, sy * (w + 0.035), 1.75)), V((S["bf"] + 0.1, sy * (r2 + 0.06), zb - 0.55)), V((sx0 + 0.1, sy * (r1 * 0.93 + 0.06), zb - 0.52)), V((sx0 + 0.35, sy * 0.8, zb - 0.6))], 0.033, M["copper"]))
            for x in np.linspace(fb0 - 0.5, fb1 + 0.4, 4): A(tube("plug", V((x, sy * (w - 0.02), zb + 0.42)), V((x, sy * (w + 0.03), zb + 0.42)), 0.045, M["brass"], n=12))
        if kind == "green": A(pipe("ejector", [V((fb1, -(w + 0.1), zb + 0.1)), V((S["bf"], -(r2 + 0.12), zb + 0.1)), V((sx0 + 0.5, -(sbr + 0.1), zb + 0.12)), V((sx0 + 0.9, -(sbr - 0.1), zb + 0.42))], 0.055, M["body"], n=12))
        co, v.zm, v.rm = chimney(kind, S, M); st += co; v.chx = S["chx"]
    # front lamps (two over the buffers = express headcode)
    for sy in (-1, 1):
        lx, lz = F - 0.12, 1.365 + 0.14; A(box("lampb", (lx, sy * 0.87, lz), (0.16, 0.17, 0.24), M["white"], bevel=0.02)); A(tube("lampl", V((lx + 0.08, sy * 0.87, lz)), V((lx + 0.115, sy * 0.87, lz)), 0.062, M["steel"], n=18)); A(tube("lampg", V((lx + 0.115, sy * 0.87, lz)), V((lx + 0.12, sy * 0.87, lz)), 0.052, M["lamp"], n=18)); A(tube("lamph", V((lx, sy * 0.87 - 0.05, lz + 0.16)), V((lx, sy * 0.87 + 0.05, lz + 0.16)), 0.01, M["steel"], n=6))
    # splashers with brass beading (green only: the silver engine's board clears its wheels)
    if kind == "green":
        for i, x in enumerate(S["dx"]):
            r = dr + 0.10; n = 18; h = zr + 0.03 - dr; a0 = math.asin(h / r); an = [a0 + (math.pi - 2 * a0) * k / n for k in range(n + 1)]
            for sy in NR:
                arc = [(x + r * math.cos(a), dr + r * math.sin(a)) for a in an]; A(loft("splash", [[V((px, sy * (0.86 if CUT else 0.70), pz)) for px, pz in arc], [V((px, sy * 1.14, pz)) for px, pz in arc]], [M["body"]], closed=False)); face = [V((px, sy * 1.14, pz)) for px, pz in arc]
                A(loft("splface", [face, [p + V((0, -sy * 0.012, 0)) for p in face]], [M["body"]], crease=20)); A(merge("bead", [tube("b", V((a[0], sy * 1.15, a[1])), V((b[0], sy * 1.15, b[1])), 0.016, M["brass"], n=6) for a, b in zip(arc, arc[1:])]))
        for sy in NR: r = dr + 0.24; A(loft("namepl", [[V((r * math.cos(a) * k, sy * (1.155 + 0.02 * q), dr + r * math.sin(a) * k)) for (k, q) in ((0.93, 0), (1.06, 0), (1.06, 1), (0.93, 1))] for a in [math.radians(58 + 64 * i / 14) for i in range(15)]], [M["brass"]], crease=30))
    # cab: side sheets with a window opening, spectacle plate, arched roof, floor, backhead with the fire hole
    ct = 3.32 if kind == "green" else 3.42; W = 1.30; t = 0.03; v.cabwin = ((cx0 - 0.42, cx0 - 1.22) if kind == "green" else (cx0 - 0.42, cx0 - 1.25)); wz0, wz1 = cz + 0.98, ct - 0.16; v.wz = (wz0, wz1); v.wy = W; zlo = min(zr, cz - 0.10)
    for sy in NR:
        wa, wb = v.cabwin; y = sy * W
        A(box("cabl", ((cx0 + cx1) / 2 + 0.12, y, (zlo + wz0) / 2), (cx0 - cx1 - 0.24, t, wz0 - zlo), M["body"])); A(box("cabf", ((cx0 + wa) / 2, y, (wz0 + ct) / 2), (cx0 - wa, t, ct - wz0), M["body"])); A(box("cabr", ((wb + cx1 + 0.24) / 2, y, (wz0 + ct) / 2), (wb - cx1 - 0.24, t, ct - wz0), M["body"])); A(box("cabt", ((wa + wb) / 2, y, (wz1 + ct) / 2), (wa - wb, t, ct - wz1), M["body"]))
        for a, b in (((wa, wz0), (wb, wz0)), ((wa, wz1), (wb, wz1)), ((wa, wz0), (wa, wz1)), ((wb, wz0), (wb, wz1))): A(tube("wbead", V((a[0], y + sy * 0.018, a[1])), V((b[0], y + sy * 0.018, b[1])), 0.014, M["brass"], n=6))
        lx0, lx1, lz0, lz1 = cx0 - 0.07, cx1 + 0.33, zr + 0.10, wz0 - 0.08
        for a, b in (((lx0, lz0), (lx1, lz0)), ((lx0, lz1), (lx1, lz1)), ((lx0, lz0), (lx0, lz1)), ((lx1, lz0), (lx1, lz1))): A(tube("lining", V((a[0], y + sy * 0.014, a[1])), V((b[0], y + sy * 0.014, b[1])), 0.008, M["line"], n=5))
        A(box("cabnum", ((lx0 + lx1) / 2, y + sy * 0.018, (lz0 + lz1) / 2 + 0.05), (0.72, 0.012, 0.26), M["black"] if kind == "green" else M["line"], bevel=0.004)); A(text(number or ("1829" if kind == "green" else "4000"), 0.21, ((lx0 + lx1) / 2, y + sy * 0.026, (lz0 + lz1) / 2 + 0.045), SIDE_L if sy > 0 else SIDE_R, M["brass"] if kind == "green" else M["white"]))
        A(tube("cabrail", V((cx1 + 0.2, sy * (W + 0.03), zr + 0.1)), V((cx1 + 0.2, sy * (W + 0.03), ct - 0.35)), 0.016, M["steel"], n=8)); A(box("armrest", ((wa + wb) / 2 + 0.07, y + sy * 0.12, wz0 - 0.02), (wa - wb + 0.20, 0.28, 0.04), mat("armwood", "#5d4128", 0.5), bevel=0.008))
    n = 14; roof = [(-1.40 + 2.80 * k / n, ct - 0.02 + 0.36 * math.cos(math.pi * (k / n - 0.5)) ** 0.8) for k in range(n + 1)]; rx0, rx1 = cx0 + 0.18, cx1 - 0.35
    A(loft("roof", [[V((x, y, z)) for y, z in roof] + [V((x, y, z - 0.03)) for y, z in reversed(roof)] for x in (rx0, rx1)], [M["matt"] if kind == "green" else M["body"]], crease=40)); A(box("roofvent", ((rx0 + rx1) / 2 + 0.2, 0, ct + 0.36), (0.7, 0.62, 0.05), M["black"], bevel=0.015))
    # spectacle plate (front wall) round the firebox, with two windows
    for sy in NR:                                                         # a tall narrow window each side of the firebox
        wy0, wy1, wz_0, wz_1 = 1.0, 1.24, cz + 0.98, ct - 0.12
        for a, b, c, d in ((wy1, 1.31, zr, ct), (0.86, wy0, zr, ct), (wy0, wy1, zr, wz_0), (wy0, wy1, wz_1, ct)): A(box("spec", (cx0 - 0.01, sy * (a + b) / 2, (c + d) / 2), (0.03, b - a, d - c), M["body"]))
        for a, b in (((wy0, wz_0), (wy1, wz_0)), ((wy0, wz_1), (wy1, wz_1)), ((wy0, wz_0), (wy0, wz_1)), ((wy1, wz_0), (wy1, wz_1))): A(tube("specf", V((cx0 - 0.03, sy * a[0], a[1])), V((cx0 - 0.03, sy * b[0], b[1])), 0.014, M["brass"], n=6))
    A(loft("spectop", [[V((cx0 - 0.01 + d, y, z)) for y, z in roof] + [V((cx0 - 0.01 + d, 1.3, ct - 0.10)), V((cx0 - 0.01 + d, -1.3, ct - 0.10))] for d in (0, -0.03)], [M["body"]], crease=20))
    A(box("cabfloor", ((cx0 + cx1) / 2 - 0.05, 0, cz - 0.03), (cx0 - cx1 + 0.3, 2.5, 0.06), mat("cabwood", "#5a4633", 0.8)))
    v.firem = mat("firehole" + v.tag, "#2a0a02", 0.6, emit="#ff7a1e", estr=0.0); fz = cz + 0.62; v.fz = fz; bx = cx0 - 0.30; v.bx = bx
    A(loft("backhead", [belpaire_ring(cx0, 0.86, zb + r2 - 0.08, cz, 0.22), belpaire_ring(bx, 0.84, zb + r2 - 0.10, cz, 0.22)], [M["black"]], crease=35)); A(box("firehole", (bx - 0.012, 0, fz), (0.03, 0.44, 0.30), v.firem, bevel=0.012))
    for (y, z, sy_, sz) in ((0, fz + 0.18, 0.62, 0.06), (0, fz - 0.18, 0.62, 0.06), (0.27, fz, 0.08, 0.38), (-0.27, fz, 0.08, 0.38)): A(box("fhframe", (bx - 0.03, y, z), (0.07, sy_, sz), M["matt"], bevel=0.012))
    # gauges, pipes and levers: blsinside.backhead() (close shots only)
    # ashpan + its glow strip
    v.ashm = mat("ashglow" + v.tag, "#2a0a02", 0.6, emit="#ff6a14", estr=0.0); fb0, fb1 = S["fbx"]
    A(box("ashpan", ((fb0 + fb1) / 2, 0, 1.12), (fb0 - fb1 - 0.2, 0.98, 0.42), M["matt"], bevel=0.03)); [A(box("ashgap", ((fb0 + fb1) / 2, sy * 0.5, 1.36), (fb0 - fb1 - 0.5, 0.02, 0.07), v.ashm)) for sy in (-1, 1)]
    # static: brake hangers, sand pipes, lubricator
    for x in S["dx"]:
        for sy in NR: A(tube("sand", V((x + dr * 0.72, sy * 0.75, 1.35)), V((x + dr * 0.86, sy * 0.75, 0.12)), 0.018, M["copper"], n=6)); A(box("brake", (x - dr - 0.06, sy * 0.72, 0.85), (0.06, 0.1, 0.5), M["black"], rot=(0, 0.12, 0)))
    A(box("lubric", (S["cyl"][0] - 1.0, -1.1, zr + 0.14), (0.36, 0.2, 0.2), M["black"], bevel=0.02)); add(v, merge("static", st)); v.static = v.parts[-1]
    # wheels
    for x in S["bog"]:
        for sy in (-1, 1): w = add(v, wheel("bogwheel", S["br"], 10, M["wheel"], M["tyre"], flip=sy)); w.location = (x, sy * 0.76, S["br"]); v.wheels.append((w, S["br"], 0.0))
    st2 = [box("bogframe", ((S["bog"][0] + S["bog"][1]) / 2, sy * 0.92, 0.55), (S["bog"][1] - S["bog"][0] + 0.7, 0.04, 0.24), M["black"], bevel=0.01) for sy in (-1, 1)] + [tube("ax", V((x, -0.95, S["br"])), V((x, 0.95, S["br"])), 0.07, M["steel"], n=12) for x in S["bog"]] + [tube("dax", V((x, -0.8, dr)), V((x, 0.8, dr)), 0.10, M["steel"], n=14) for x in S["dx"]]
    if S["trail"]:
        x, r = S["trail"]
        for sy in NR: w = add(v, wheel("trail", r, 10, M["wheel"], M["tyre"], flip=sy)); w.location = (x, sy * 0.76, r); v.wheels.append((w, r, 0.0)); st2.append(box("trframe", (x, sy * 0.95, 0.66), (1.5, 0.06, 0.28), M["black"], bevel=0.02)); st2.append(box("trbox", (x, sy * 0.98, 0.58), (0.28, 0.12, 0.30), M["black"], bevel=0.03))
    add(v, merge("under", st2)); v.rc = 0.34; v.drv = []
    for x in S["dx"]:
        for sy in NR: w = add(v, wheel("driver", dr, 18, M["wheel"], M["tyre"], crank=v.rc, flip=sy)); w.location = (x, sy * 0.76, dr); ph = 0.0 if sy > 0 else math.pi / 2; v.wheels.append((w, dr, ph))
    # rods: coupling rod, connecting rod, piston rod + crosshead, return crank + eccentric rod, expansion link, radius rod, combination lever
    v.rods = {}; mid = S["dx"][1]; front = S["dx"][0]; v.xc0 = ca - 0.62; v.Lc = (v.xc0 - mid); yo = 0.93
    for sy in NR:
        cr = [box("cr", ((a + b) / 2 - mid, sy * 0.0, 0), (abs(a - b) - 0.1, 0.05, 0.10), M["steel"], bevel=0.008) for a, b in zip(S["dx"], S["dx"][1:])] + [box("crf", ((a + b) / 2 - mid, sy * 0.027, 0), (abs(a - b) - 0.4, 0.008, 0.045), M["red"]) for a, b in zip(S["dx"], S["dx"][1:])] + [tube("crb", V((x - mid, -0.045, 0)), V((x - mid, 0.045, 0)), 0.105, M["steel"], n=24) for x in S["dx"]] + [tube("crn", V((x - mid, sy * 0.045, 0)), V((x - mid, sy * 0.075, 0)), 0.05, M["brass"], n=14) for x in S["dx"]]
        a_ = add(v, merge("couprod", cr)); a_["y"] = sy * (yo - 0.0)
        cn = [loft("cn", [[V((0.08, -0.03, -0.075)), V((0.08, 0.03, -0.075)), V((0.08, 0.03, 0.075)), V((0.08, -0.03, 0.075))], [V((v.Lc - 0.08, -0.03, -0.05)), V((v.Lc - 0.08, 0.03, -0.05)), V((v.Lc - 0.08, 0.03, 0.05)), V((v.Lc - 0.08, -0.03, 0.05))]], [M["steel"]], crease=20), box("cnf", (v.Lc / 2, sy * 0.032, 0), (v.Lc - 0.6, 0.008, 0.05), M["red"]), tube("cnb", V((0, -0.05, 0)), V((0, 0.05, 0)), 0.13, M["steel"], n=26), tube("cns", V((v.Lc, -0.045, 0)), V((v.Lc, 0.045, 0)), 0.085, M["steel"], n=20)]
        b_ = add(v, merge("connrod", cn)); b_["y"] = sy * (yo + 0.115)
        xh = [box("xh", (0, 0, 0), (0.34, 0.14, 0.33), M["steel"], bevel=0.02), tube("prod", V((0.1, -sy * 0.03, 0)), V((1.25, -sy * 0.03, 0)), 0.045, M["steel"], n=14), tube("xpin", V((0, 0, 0)), V((0, sy * 0.12, 0)), 0.05, M["steel"], n=14), box("drop", (0.02, sy * 0.10, -0.24), (0.06, 0.03, 0.36), M["steel"], bevel=0.006)]
        c_ = add(v, merge("crosshead", xh)); c_["y"] = sy * v.yrod
        rk = [box("rc", (0.0, 0, 0), (0.30, 0.05, 0.09), M["steel"], bevel=0.01), tube("rcb", V((0.13, -0.04, 0)), V((0.13, 0.05, 0)), 0.045, M["steel"], n=12)]; d_ = add(v, merge("retcrank", rk)); d_["y"] = sy * (yo + 0.20)
        lx, lz = ca - 1.30, dr + 0.62; v.link = (lx, lz); Le = math.hypot(lx - mid, lz - 0.30 - dr)
        ec = [tube("ec", V((0, 0, 0)), V((Le, 0, 0)), 0.032, M["steel"], n=10)] + [tube("ecb", V((x, -0.03, 0)), V((x, 0.03, 0)), 0.06, M["steel"], n=14) for x in (0, Le)]; e_ = add(v, merge("eccrod", ec)); e_["y"] = sy * (yo + 0.235); e_["L"] = Le
        lk = [box("lk", (0, 0, 0), (0.09, 0.07, 0.62), M["steel"], bevel=0.02), box("lkt", (0, 0, -0.33), (0.05, 0.05, 0.12), M["steel"], bevel=0.01), tube("lkp", V((0, -0.09, 0)), V((0, 0.09, 0)), 0.05, M["steel"], n=12)]; f_ = add(v, merge("explink", lk)); f_["y"] = sy * (yo + 0.14)
        rl = ca - 0.30 - lx; rd = [tube("rd", V((0, 0, 0)), V((rl, 0, 0)), 0.026, M["steel"], n=8), tube("rdb", V((rl, -0.03, 0)), V((rl, 0.03, 0)), 0.045, M["steel"], n=12)]; g_ = add(v, merge("radrod", rd)); g_["y"] = sy * (yo + 0.10)
        cl = [box("cl", (0, 0, -0.36), (0.045, 0.03, 0.78), M["steel"], bevel=0.008), tube("clb", V((0, -0.025, 0)), V((0, 0.025, 0)), 0.04, M["steel"], n=12)]; h_ = add(v, merge("comblever", cl)); h_["y"] = sy * (yo + 0.19); h_["x"] = ca - 0.30
        v.rods[sy] = (a_, b_, c_, d_, e_, f_, g_, h_)
        br_ = add(v, box("linkbr", (lx, sy * 0.86, lz), (0.16, 0.30, 0.16), M["black"], bevel=0.02))
    v.anim = [w for w, _, _ in v.wheels] + [o for r in v.rods.values() for o in r]
    # fire light in the cab
    fl = bpy.data.lights.new("cabfire" + v.tag, "AREA"); fl.energy = 0.0; fl.size = 0.5; fl.color = (1.0, 0.42, 0.12); fo = bpy.data.objects.new("cabfire" + v.tag, fl); bpy.context.scene.collection.objects.link(fo); fo.parent = v.root; fo.location = (bx - 0.12, 0, fz); fo.rotation_euler = (0, math.radians(-90) * -1, 0); fo.visible_camera = False; v.firelight = fl
    al = bpy.data.lights.new("ashfire" + v.tag, "AREA"); al.energy = 0.0; al.shape = "RECTANGLE"; al.size = 2.2; al.size_y = 0.8; al.color = (1.0, 0.36, 0.08); ao = bpy.data.objects.new("ashfire" + v.tag, al); bpy.context.scene.collection.objects.link(ao); ao.parent = v.root; ao.location = ((fb0 + fb1) / 2, 0, 0.86); ao.visible_camera = False; v.ashlight = al
    drive(v, 0.0); return v
def fire(v, k, dull=False):
    """0..1 how brightly the fire shines out of the fire hole and the ashpan; dull = the rival's dying red"""
    hx = "#d81c06" if dull else "#ff8a26"; c = lin(hx)
    for m in (v.firem, v.ashm): b = m.node_tree.nodes["Principled BSDF"]; b.inputs["Emission Color"].default_value = c; b.inputs["Emission Strength"].default_value = (1.5 if dull else 16.0) * k
    v.firelight.color = c[:3]; v.ashlight.color = c[:3]; v.firelight.energy = (6 if dull else 90) * k; v.ashlight.energy = (5 if dull else 60) * k
def drive(v, dist):
    """turn the wheels and place the rods for a run of `dist` metres"""
    S = v.S; dr = S["dr"]
    for w, r, ph in v.wheels: w.rotation_euler = (0, (dist / r + ph) % (2 * math.pi) if r != dr else dist / r + ph, 0)
    mid = S["dx"][1]
    for sy, (a, b, c, d, e, f, g, h) in v.rods.items():
        th = dist / dr + (0.0 if sy > 0 else math.pi / 2); px, pz = mid + v.rc * math.cos(th), dr - v.rc * math.sin(th)
        a.location = (px, a["y"], pz); dz = v.cy - pz; xc = px + math.sqrt(v.Lc ** 2 - dz ** 2); b.location = (px, b["y"], pz); b.rotation_euler = (0, -math.atan2(dz, xc - px), 0); c.location = (xc, c["y"], v.cy)
        d.location = (px - 0.5 * 0.26 * math.cos(th + 1.9), d["y"], pz + 0.5 * 0.26 * math.sin(th + 1.9)); d.rotation_euler = (0, th + 1.9 + math.pi, 0); ex, ez = px - 0.26 * math.cos(th + 1.9), pz + 0.26 * math.sin(th + 1.9)
        lx, lz = v.link; L = e["L"]; sw = 0.0
        # the eccentric rod's far end sits on the link tail (radius .33 under the link pivot): solve for the swing by a few Newton steps
        for _ in range(6):
            tx, tz = lx + 0.33 * math.sin(sw), lz - 0.33 * math.cos(sw); q = math.hypot(tx - ex, tz - ez) - L; dq = ((tx - ex) * 0.33 * math.cos(sw) + (tz - ez) * 0.33 * math.sin(sw)) / (q + L); sw = max(-0.6, min(0.6, sw - q / (dq if abs(dq) > 0.05 else 0.05)))
        tx, tz = lx + 0.33 * math.sin(sw), lz - 0.33 * math.cos(sw); e.location = (ex, e["y"], ez); e.rotation_euler = (0, -math.atan2(tz - ez, tx - ex), 0); f.location = (lx, f["y"], lz); f.rotation_euler = (0, -sw, 0)
        g.location = (lx - 0.12 * math.sin(sw), g["y"], lz + 0.12); u = (xc - v.xc0) * 0.12; h.location = (h["x"] - 0.12 * math.sin(sw), h["y"], lz + 0.12); h.rotation_euler = (0, -math.atan2(u, 0.7), 0)

# ---------------------------------------------------------------- tender and mail vans
def coal_heap(x0, x1, w, z0, h, m, seed=3, n=1100):
    rnd = random.Random(seed); bm = bmesh.new()
    for _ in range(n):
        u, y = rnd.random(), rnd.uniform(-w, w); top = z0 + h * (1 - (abs(y) / w) ** 2.4) * (0.55 + 0.45 * math.sin(math.pi * min(1, u * 1.1))); s = rnd.uniform(0.035, 0.085); pts = []
        for _ in range(9): q = V((rnd.gauss(0, 1), rnd.gauss(0, 1), rnd.gauss(0, 1))).normalized() * s * rnd.uniform(0.8, 1.2); pts.append(bm.verts.new(V((x0 + (x1 - x0) * u, y, top + rnd.uniform(-0.05, 0.03))) + q))
        r = bmesh.ops.convex_hull(bm, input=pts, use_existing_faces=False); bmesh.ops.delete(bm, geom=[e for e in r["geom_interior"] if isinstance(e, bmesh.types.BMVert)], context="VERTS")
    base = [bm.verts.new(V(p)) for p in ((x0, -w, z0), (x1, -w, z0), (x1, w, z0), (x0, w, z0))]; bm.faces.new(base); o = finish("coal", bm, [m], smooth=False); return o
def tender(kind="green", tag=""):
    """origin under its middle; length 6.6 over the body"""
    M = mats(kind); v = _veh("tender_" + kind + tag); v.S = dict(dr=-1); v.M = M; st = []; A = st.append; L = 3.3; W = 1.28; z0, z1 = 1.36, 2.62; v.kind = kind
    A(box("tframe", (0, 0, 1.12), (2 * L, 2.3, 0.30), M["black"], bevel=0.02)); A(box("tbeam", (-L - 0.02, 0, 1.06), (0.1, 2.5, 0.42), M["red"] if kind == "green" else M["black"], bevel=0.015)); ring = lambda x: [V((x, -W, z0)), V((x, W, z0)), V((x, W, z1)), V((x, W + 0.10, z1 + 0.14)), V((x, W + 0.10, z1 + 0.17)), V((x, W - 0.02, z1 + 0.02)), V((x, W - 0.02, z1 - 0.12)), V((x, -W + 0.02, z1 - 0.12)), V((x, -W + 0.02, z1 + 0.02)), V((x, -W - 0.10, z1 + 0.17)), V((x, -W - 0.10, z1 + 0.14)), V((x, -W, z1))]
    A(loft("ttank", [ring(-L + 0.05), ring(L - 0.05)], [M["body"]], crease=30)); A(coal_heap(-1.0, L - 0.5, W - 0.12, z1 - 0.12, 0.62, M["coal"])); A(box("tdeck", (-2.2, 0, z1 - 0.08), (2.2, 2.4, 0.06), M["black"])); A(tube("filler", V((-2.5, 0, z1 - 0.1)), V((-2.5, 0, z1 + 0.12)), 0.28, M["black"], n=24)); A(box("tfront", (L - 0.05, 0, 2.0), (0.06, 2.5, 1.3), M["black"]))
    for sy in (-1, 1):
        y = sy * W; a0, a1, b0, b1 = -L + 0.25, L - 0.25, z0 + 0.14, z1 - 0.14
        for a, b in (((a0, b0), (a1, b0)), ((a0, b1), (a1, b1)), ((a0, b0), (a0, b1)), ((a1, b0), (a1, b1))): A(tube("tline", V((a[0], y + sy * 0.004, a[1])), V((b[0], y + sy * 0.004, b[1])), 0.011, M["line"], n=5))
        A(text("ROYAL MAIL" if False else "MAIL", 0.52, (0, y + sy * 0.006, (z0 + z1) / 2 - 0.02), SIDE_L if sy > 0 else SIDE_R, mat("tletter" + kind, "#e9c76a" if kind == "green" else "#b3151c", 0.35, 0.3), spacing=1.5)); A(box("tframeo", (0, sy * 1.08, 0.86), (2 * L - 0.5, 0.05, 0.42), M["black"], bevel=0.02))
        for x in (-2.0, 0.0, 2.0): A(box("tbox", (x, sy * 1.12, 0.62), (0.26, 0.12, 0.30), M["black"], bevel=0.03)); A(box("tspr", (x, sy * 1.13, 0.92), (0.95, 0.09, 0.07), M["steel"], bevel=0.02)); A(box("tspr", (x, sy * 1.13, 0.99), (0.6, 0.09, 0.06), M["steel"], bevel=0.02))
        A(tube("thand", V((L - 0.02, sy * 1.31, 1.4)), V((L - 0.02, sy * 1.31, 2.7)), 0.016, M["steel"], n=8)); A(tube("tbuf", V((-L - 0.05, sy * 0.87, 1.06)), V((-L - 0.45, sy * 0.87, 1.06)), 0.09, M["black"], n=14)); A(tube("tbufh", V((-L - 0.45, sy * 0.87, 1.06)), V((-L - 0.50, sy * 0.87, 1.06)), 0.2, M["steel"], n=24))
    for x in (-2.0, 0.0, 2.0): A(tube("tax", V((x, -0.9, 0.62)), V((x, 0.9, 0.62)), 0.07, M["steel"], n=12))
    add(v, merge("tstatic", st))
    for x in (-2.0, 0.0, 2.0):
        for sy in (-1, 1): w = add(v, wheel("twheel", 0.62, 12, M["wheel"], M["tyre"], flip=sy)); w.location = (x, sy * 0.76, 0.62); v.wheels.append((w, 0.62, 0.0))
    v.anim = [w for w, _, _ in v.wheels]; v.rods = {}; return v
VAN_L = 17.4
def van(kind="green", tag="", lit=True):
    """bogie mail van: maroon (green engine's train) or silver-blue (rival's); sliding doors, a few small lit windows, roof vents, painted MAIL lettering"""
    v = _veh("van_" + kind + tag); K = kind; L = VAN_L / 2; col, stripe, let = ("#4f1017", "#d9b566", "#e9c76a") if kind == "green" else ("#2b4a78", "#dfe3e8", "#f2f2ee")
    paint = mat("van" + K, col, 0.3, 0.0, coat=0.8, coat_rough=0.07, grime=0.35); line = mat("vanline" + K, stripe, 0.4, coat=0.3); dark = mat("trdark", "#1a1b1e", 0.55, 0.5, grime=0.3); steel = mat("trsteel", "#9a9da3", 0.3, 0.9, grime=0.15); roofm = mat("vanroof", "#55585c", 0.5, 0.2, coat=0.3, grime=0.5); gl = TT.glass(); lm = mat("vanlet" + K, let, 0.4)
    warm = mat("vanwin", "#ffd9a0", 0.6, emit="#ffc06a", estr=1.6 if lit else 0.0); st = []; A = st.append; tv = Veh(); tv.root, tv.parts, tv.wheels = v.root, [], []
    TT.hull(tv, "vbody", L, 1.38, 0.98, 3.12, 3.80, 0.12, [paint, roofm])
    for sy in (-1, 1):
        y = sy * 1.386
        for z, h in ((1.28, 0.05), (2.98, 0.04)): A(box("vline", (0, y, z), (VAN_L - 0.2, 0.012, h), line))
        for x in (-5.6, 5.6):
            A(box("door", (x, y + sy * 0.022, 2.05), (1.9, 0.05, 1.95), paint, bevel=0.012)); [A(box("rib", (x + d, y + sy * 0.05, 2.05), (0.05, 0.02, 1.85), paint)) for d in (-0.92, -0.31, 0.31, 0.92)]; A(box("rail", (x, y + sy * 0.05, 3.06), (3.6, 0.05, 0.05), dark)); A(box("handle", (x + 0.75, y + sy * 0.07, 2.0), (0.05, 0.03, 0.3), steel))
        for x in (-3.4, -2.2, 2.2, 3.4): A(box("wf", (x, y + sy * 0.004, 2.55), (0.78, 0.02, 0.5), dark)); A(box("wi", (x, y + sy * 0.010, 2.55), (0.68, 0.02, 0.4), warm)); A(box("wg", (x, y + sy * 0.022, 2.55), (0.68, 0.01, 0.4), gl))
        A(text("MAIL", 0.72, (0, y + sy * 0.008, 2.05), SIDE_L if sy > 0 else SIDE_R, lm, spacing=1.35))
        for x in np.linspace(-L + 0.4, L - 0.4, 14): A(box("seam", (x, y + sy * 0.002, 2.1), (0.012, 0.012, 2.1), dark))
    for x in np.linspace(-6.4, 6.4, 6): A(tube("vent", V((x, 0, 3.76)), V((x, 0, 3.95)), 0.13, roofm, n=14)); A(tube("vent2", V((x, 0, 3.95)), V((x, 0, 3.98)), 0.18, dark, n=14))
    for sx in (-1, 1): A(box("gang", (sx * (L + 0.05), 0, 2.15), (0.22, 1.1, 2.2), dark, bevel=0.03)); TT.buffers(tv, L, sx, steel, dark)
    A(box("vframe", (0, 0, 0.92), (VAN_L - 0.6, 2.4, 0.22), dark, bevel=0.03)); [A(box("truss", (0, sy * 1.0, 0.66), (7.5, 0.05, 0.08), dark)) for sy in (-1, 1)]; [A(box("vbox", (x, 0.6, 0.62), (1.4, 0.9, 0.42), dark, bevel=0.03)) for x in (-1.4, 1.2)]
    for x in (-L + 2.6, L - 2.6): TT.bogie(tv, x, dark, steel, mat("wheelsteel", "#4a4c50", 0.35, 0.9, grime=0.5))
    st += tv.parts
    for o in st: o.parent = None
    add(v, merge("vstatic", st)); v.rods = {}; v.S = dict(dr=-1); v.kind = kind; return v
def train(kind, nvan=4, tag="", lit=True):
    """[(vehicle, distance of its origin behind the front buffers)]"""
    e = loco(kind, tag); S = e.S; f = S["front"] + 0.55; cars = [(e, f)]; back = f - S["end"] + 0.25; t = tender(kind, tag); cars.append((t, back + 3.3)); p = back + 6.6 + 0.55
    v0 = van(kind, tag, lit)
    for k in range(nvan):
        if k == 0: v = v0
        else:                                                              # the same mesh again: cheap long trains
            v = _veh(f"van_{kind}{tag}{k}"); o = v0.parts[0].copy(); bpy.context.scene.collection.objects.link(o); add(v, o); v.rods = {}; v.S = dict(dr=-1); v.kind = kind
        cars.append((v, p + VAN_L / 2 + 0.35)); p += VAN_L + 0.75
    return cars

if __name__ == "__main__":
    JS.setup(100, 32, 1080, 1920); a = train("green", 1); b = train("silver", 1, "b")
    for v, d in a: v.root.location = (-d, 2.25, 0)
    for v, d in b: v.root.location = (-d, -2.25, 0)
    for c in bpy.data.collections: pass
    bpy.ops.file.pack_all(); bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(sys.argv[1])); print("saved", sys.argv[1])
