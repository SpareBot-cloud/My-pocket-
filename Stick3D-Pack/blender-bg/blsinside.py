# Interior and see-through shots of the blastpipe Short: cab backhead with gauges, cut-open smokebox, engines cut in half lengthways (flue tubes, firebox, grate), the garden hose.
import os, math, random
import numpy as np
import bpy, bmesh
from mathutils import Vector, Matrix
from PIL import Image, ImageDraw, ImageFont
from blscore import *
import blscore as K
import blsshots as X
from jet import loft, revolve, finish
from blsloco import merge, pipe, text
GEN = os.path.expanduser("~/.cache/bls_gen"); FB = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
CUTRED = lambda: mat("cutred", "#c2241c", 0.45, coat=0.4)
def img_mat(name, path, rough=0.35, emit=0.0):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; b = nt.nodes["Principled BSDF"]; im = nt.nodes.new("ShaderNodeTexImage"); im.image = bpy.data.images.load(path, check_existing=True); nt.links.new(im.outputs[0], b.inputs["Base Color"]); b.inputs["Roughness"].default_value = rough
    if emit: nt.links.new(im.outputs[0], b.inputs["Emission Color"]); b.inputs["Emission Strength"].default_value = emit
    return m
def quad(name, c, ex, ey, w, h, m):
    c, ex, ey = V(c), V(ex), V(ey); me = bpy.data.meshes.new(name); me.from_pydata([c - ex * w / 2 - ey * h / 2, c + ex * w / 2 - ey * h / 2, c + ex * w / 2 + ey * h / 2, c - ex * w / 2 + ey * h / 2], [], [(0, 1, 2, 3)]); me.uv_layers.new(name="UVMap").data.foreach_set("uv", [0, 0, 1, 0, 1, 1, 0, 1]); me.materials.append(m); o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o); return o
def disc(name, c, ex, ey, r_, m, n=48):
    """round picture"""
    c, ex, ey = V(c), V(ex), V(ey); an = [2 * math.pi * k / n for k in range(n)]; me = bpy.data.meshes.new(name); me.from_pydata([c + ex * r_ * math.cos(a) + ey * r_ * math.sin(a) for a in an], [], [tuple(range(n))]); me.uv_layers.new(name="UVMap").data.foreach_set("uv", [v for a in an for v in (0.5 + 0.5 * math.cos(a), 0.5 + 0.5 * math.sin(a))]); me.materials.append(m); o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o); return o
def fire_png(dull):
    """what you see through the fire hole: a bed of glowing coal with flames over it (or black clinker with dull red cracks)"""
    p = f"{GEN}/fire_{int(dull)}.png"; os.makedirs(GEN, exist_ok=True); y, x = np.mgrid[0:340, 0:500] / 100.0; n1 = BW.fbm(x * 2.6, y * 2.6, 5, 5); cr = BW.ridged(x * 2.6, y * 3.2, 8, 4); fl = BW.fbm(x * 3.0, y * 1.1 + 3, 12, 5); h = y / 3.4
    v = (0.08 + 0.85 * np.clip((cr - 0.5) / 0.4, 0, 1) ** 2 + 0.25 * (n1 - 0.4)) * (0.55 + 0.45 * h) if dull else np.clip(0.60 + 0.75 * (fl - 0.45) * (1 - 0.6 * h) + 0.45 * h * (cr ** 3) + 0.12 * (n1 - 0.5), 0, 1.0); e = np.clip(np.minimum(x, 5 - x) / 0.5, 0, 1) * np.clip(np.minimum(y, 3.4 - y) / 0.35, 0, 1); v = np.clip(v, 0, 1) * (0.35 + 0.65 * e)
    ks = [0, 0.25, 0.5, 0.75, 1.0]; cols = [(14, 3, 2), (105, 10, 3), (190, 24, 6), (225, 60, 16), (240, 90, 30)] if dull else [(40, 6, 0), (190, 44, 4), (255, 122, 14), (255, 196, 62), (255, 244, 190)]; Image.fromarray(np.stack([np.interp(v, ks, [c[k] for c in cols]) for k in range(3)], -1).astype(np.uint8)).save(p); return p
# ---------------------------------------------------------------- the cab
A0, A1 = 225.0, -45.0                                   # dial: zero lower left, full scale lower right (degrees, counter-clockwise from the right)
def dial_png(full=240, step=40, green=(150, 200), red=(0, 90), label="STEAM"):
    p = f"{GEN}/dial_{label}.png"; os.makedirs(GEN, exist_ok=True); S = 1024; im = Image.new("RGB", (S, S), "#f4f0e2"); d = ImageDraw.Draw(im); c = S / 2; an = lambda v: math.radians(A0 + (A1 - A0) * v / full); f = ImageFont.truetype(FB, 78); f2 = ImageFont.truetype(FB, 60)
    for (a, b), col in ((green, "#2f8f3f"), (red, "#c8261c")): d.arc((70, 70, S - 70, S - 70), -math.degrees(an(a)), -math.degrees(an(b)), fill=col, width=52)
    for v in range(0, full + 1, 10): a = an(v); r0 = 330 if v % step == 0 else 366; d.line((c + math.cos(a) * r0, c - math.sin(a) * r0, c + math.cos(a) * 395, c - math.sin(a) * 395), fill="#16161a", width=13 if v % step == 0 else 6)
    for v in range(0, full + 1, step): a = an(v); d.text((c + math.cos(a) * 268, c - math.sin(a) * 268), str(v), font=f, fill="#16161a", anchor="mm")
    d.text((c, c + 272), label, font=f2, fill="#16161a", anchor="mm"); im.save(p); return p
def gauge(e, y, z, r, val=None, label="STEAM", px=0.0, **kw):
    """brass gauge on the backhead that looks back into the cab; val(t) moves the needle"""
    x = e.bx - 0.05 - px; M = e.M; full = kw.get("full", 240); o = [revolve("grim", [(x + 0.05, r * 0.9), (x + 0.05, r * 1.08), (x - 0.03, r * 1.12), (x - 0.045, r * 1.06), (x - 0.04, r * 0.96), (x - 0.02, r * 0.95)], M["brass"], n=48, c=(0, y, z), crease=30)]
    f = disc("gdial", (x - 0.018, y, z), (0, -1, 0), (0, 0, 1), r * 0.97, img_mat("dial" + label, dial_png(label=label, **kw), 0.5, 0.12)); BL.add(e, f); k = mat("needle", "#101114", 0.4); n = J.loft("needle", [[V((0, -0.05 * r, 0.10 * r)), V((0, -0.03 * r, -0.10 * r)), V((0, 0.80 * r, -0.012 * r)), V((0, 0.80 * r, 0.012 * r))], [V((-0.006, -0.05 * r, 0.10 * r)), V((-0.006, -0.03 * r, -0.10 * r)), V((-0.006, 0.80 * r, -0.012 * r)), V((-0.006, 0.80 * r, 0.012 * r))]], [k], crease=10); n.parent = e.root; n.location = (x - 0.026, y, z); o.append(J.tube("nhub", V((x - 0.024, y, z)), V((x - 0.04, y, z)), 0.09 * r, M["brass"], n=20)); [BL.add(e, q) for q in o]; n["gauge"] = 1
    def go(t): a = math.radians(A0 + (A1 - A0) * (val(t) if val else 170) / full); n.rotation_euler = (math.pi - a, 0, 0)
    on(go); go(0); return n
def valve(e, y, z, r=0.055, x=None, col="#b3151c", stem=0.10):
    """small hand wheel on a brass stem"""
    x0 = e.bx if x is None else x; M = e.M; m = mat("vw" + col, col, 0.4, coat=0.5); o = [tube("vs", V((x0, y, z)), V((x0 - stem, y, z)), 0.014, M["brass"], n=10), tube("vb", V((x0, y, z)), V((x0 - 0.05, y, z)), 0.032, M["brass"], n=6)]; n = 18; P_ = [V((x0 - stem, y + r * math.cos(2 * math.pi * k / n), z + r * math.sin(2 * math.pi * k / n))) for k in range(n + 1)]; o += [tube("vr", a, b, 0.010, m, n=6) for a, b in zip(P_, P_[1:])] + [tube("vsp", V((x0 - stem, y, z)), P_[k], 0.006, m, n=5) for k in (0, 6, 12)]; return BL.add(e, merge("valve", o))
def backhead(e, val=None, big=(-0.22, 0.60, 0.20), dull=False):
    """fills the back of the boiler with what a footplate has: gauges, water glasses, regulator, valve wheels, copper pipes, fire door on its slide; warm light from the fire"""
    S, M = e.S, e.M; bx, cz, zb, fz = e.bx, S["cabz"], S["zb"], e.fz; x = bx - 0.045; top = zb + S["r2"] - 0.1; st = []; A = st.append; red = mat("regred", "#b3151c", 0.35, coat=0.5); wood = mat("grip", "#2a1c12", 0.5, coat=0.4)
    gauge(e, big[0], zb + big[1], big[2], val, "STEAM"); gauge(e, 0.27, zb + 0.66, 0.105, None, "BRAKE", full=60, step=20, green=(40, 50), red=(0, 10)); gauge(e, 0.50, zb + 0.52, 0.085, None, "HEAT", full=60, step=20, green=(30, 50), red=(52, 60))
    # plate edge with rivets, washout plugs, manifold with valve wheels
    for k in range(26): a = math.pi * (k / 25); A(tube("rv", V((bx, 0.78 * math.cos(a), cz + 0.9 + (top - cz - 0.98) * math.sin(a) ** 0.7)), V((bx - 0.02, 0.78 * math.cos(a), cz + 0.9 + (top - cz - 0.98) * math.sin(a) ** 0.7)), 0.014, M["steel"], n=8))
    A(tube("manif", V((x - 0.02, -0.60, zb + 0.30)), V((x - 0.02, 0.62, zb + 0.30)), 0.042, M["brass"], n=16))
    for y in (-0.52, -0.02, 0.18, 0.38, 0.56): valve(e, y, zb + 0.30, 0.050, x - 0.05, "#b3151c" if y < 0.3 else "#2a2c30", 0.10); A(pipe("cp", [V((x - 0.02, y, zb + 0.27)), V((x - 0.02, y, zb + 0.10))] + ([V((x - 0.01, y * 1.12, zb - 0.08)), V((x - 0.01, math.copysign(max(abs(y) * 1.2, 0.60), y), zb - 0.30)), V((x - 0.01, math.copysign(max(abs(y) * 1.2, 0.60), y), cz + 0.12))] if abs(y) > 0.3 else [V((x + 0.03, y, zb + 0.08))]), 0.016, M["copper"], n=8))
    # water gauge glasses
    gl = mat("wglass", "#dff2f5", 0.05, coat=0.5); wa = mat("wwater", "#7fb7c9", 0.1)
    for y in (-0.36, 0.09): z0 = zb - 0.24; [A(tube("wgf", V((bx, y, z)), V((x - 0.075, y, z)), 0.026, M["brass"], n=12)) for z in (z0, z0 + 0.38)]; [A(box("wgn", (x - 0.075, y, z), (0.05, 0.05, 0.06), M["brass"], bevel=0.008)) for z in (z0, z0 + 0.38)]; A(tube("wg", V((x - 0.075, y, z0 + 0.03)), V((x - 0.075, y, z0 + 0.20)), 0.013, wa, n=12)); A(tube("wg2", V((x - 0.075, y, z0 + 0.20)), V((x - 0.075, y, z0 + 0.35)), 0.013, gl, n=12)); A(box("wgb", (x - 0.055, y, z0 + 0.19), (0.004, 0.07, 0.30), M["white"]))
    # regulator: quadrant, long red handle with a steel grip
    A(revolve("rgb", [(bx, 0.10), (bx - 0.03, 0.10), (bx - 0.05, 0.06), (bx - 0.10, 0.04)], M["brass"], n=28, c=(0, -0.12, zb + 0.05))); A(tube("rgh", V((bx - 0.10, -0.12, zb + 0.05)), V((bx - 0.12, 0.17, zb + 0.12)), 0.017, red, n=10)); A(tube("rgg", V((bx - 0.12, 0.17, zb + 0.12)), V((bx - 0.125, 0.29, zb + 0.15)), 0.024, M["steel"], n=12))
    # fire door: ring, slide rails, two half doors slid open, chain, shelf with an oil can
    for z in (fz + 0.215, fz - 0.215): A(box("fdr", (bx - 0.055, 0, z), (0.035, 1.16, 0.035), M["steel"], bevel=0.006))
    for sy in (-1, 1): A(box("fdoor", (bx - 0.055, sy * 0.40, fz), (0.022, 0.27, 0.38), M["matt"], bevel=0.012)); A(box("fdrib", (bx - 0.072, sy * 0.40, fz), (0.014, 0.03, 0.36), M["steel"], bevel=0.004)); A(tube("fdh", V((bx - 0.07, sy * 0.30, fz - 0.02)), V((bx - 0.13, sy * 0.30, fz - 0.02)), 0.012, M["steel"], n=8))
    A(box("shelf", (bx - 0.10, 0, fz + 0.29), (0.20, 0.74, 0.02), M["steel"], bevel=0.004)); A(revolve("oil", [(fz + 0.30, 0.0), (fz + 0.30, 0.055), (fz + 0.38, 0.055), (fz + 0.42, 0.02), (fz + 0.44, 0.012)], M["brass"], n=20, axis="z", c=(bx - 0.11, -0.2, 0))); A(tube("oils", V((bx - 0.11, -0.2, fz + 0.43)), V((bx - 0.18, -0.29, fz + 0.52)), 0.006, M["brass"], n=8))
    # reversing screw / brake pedestal on each side, handrail
    for sy in (-1, 1): A(box("ped", (bx - 0.20, sy * 0.98, cz + 0.42), (0.16, 0.18, 0.84), M["black"], bevel=0.015)); valve(e, sy * 0.98, cz + 0.98, 0.13, bx - 0.24, "#b9bdc2", 0.06); A(tube("lev", V((bx - 0.33, sy * 0.78, cz)), V((bx - 0.42, sy * 0.80, cz + 0.98)), 0.018, red if sy > 0 else M["steel"], n=8)); A(tube("levg", V((bx - 0.42, sy * 0.80, cz + 0.98)), V((bx - 0.435, sy * 0.803, cz + 1.12)), 0.026, M["steel"], n=10))
    BL.add(e, merge("backhead", st)); im = img_mat("firepic", fire_png(dull), 0.8, 1.5 if dull else 0.95); im.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0, 0, 0, 1); BL.add(e, quad("firepic", (bx - 0.032, 0, fz), (0, -1, 0), (0, 0, 1), 0.44, 0.30, im))
    # cream lining under the roof and behind the windows, board floor
    cx0, cx1 = S["cab"]; ct = 3.32 if e.kind == "green" else 3.42; cream = mat("cablining", "#b3a273" if e.kind == "green" else "#8894a0", 0.55, grime=0.35); n = 14; arc = [(-1.27 + 2.54 * k / n, ct - 0.05 + 0.345 * math.cos(math.pi * (k / n - 0.5)) ** 0.8) for k in range(n + 1)]; BL.add(e, loft("lining", [[V((xx, y, z - q)) for y, z in arc for q in (0.0,)] for xx in (cx0 - 0.03, cx1 - 0.33)], [cream], closed=False, crease=60))
    for sy in (-1, 1): [BL.add(e, box("lining2", (cx0 - 0.04, sy * (a + b) / 2, (c + d) / 2), (0.01, b - a, d - c), cream)) for a, b, c, d in ((0.80, 1.0, S["cabz"] + 0.2, ct), (1.24, 1.29, S["cabz"] + 0.2, ct), (1.0, 1.24, S["cabz"] + 0.2, S["cabz"] + 0.98), (1.0, 1.24, ct - 0.12, ct))]
    BL.add(e, loft("lining3", [[V((cx0 - 0.045, y, z)) for y, z in arc], [V((cx0 - 0.045, y, ct - 0.06)) for y, z in arc]], [cream], closed=False, crease=60))
    lx = cx0 - 0.62; ob = [tube("lchain", V((lx, -0.78, ct + 0.16)), V((lx, -0.78, ct + 0.02)), 0.007, M["steel"], n=6), revolve("lamp", [(ct + 0.03, 0.02), (ct + 0.01, 0.07), (ct - 0.02, 0.085), (ct - 0.03, 0.06)], M["brass"], n=24, axis="z", c=(lx, -0.78, 0)), revolve("lampg", [(ct - 0.03, 0.055), (ct - 0.09, 0.062), (ct - 0.15, 0.05)], mat("cablamp", "#ffe2a8", 0.2, emit="#ffd08a", estr=6.0), n=24, axis="z", c=(lx, -0.78, 0)), revolve("lampb", [(ct - 0.15, 0.06), (ct - 0.19, 0.065), (ct - 0.20, 0.0)], M["brass"], n=24, axis="z", c=(lx, -0.78, 0)), pipe("wcord", [V((cx0 - 0.2, 0.72, ct + 0.16)), V((cx0 - 0.8, 0.70, ct + 0.10)), V((cx1, 0.72, ct + 0.16))], 0.006, M["steel"], n=6), tube("wpull", V((cx0 - 0.8, 0.70, ct + 0.10)), V((cx0 - 0.8, 0.70, ct - 0.10)), 0.006, M["steel"], n=6), tube("wgrip", V((cx0 - 0.8, 0.70, ct - 0.10)), V((cx0 - 0.8, 0.70, ct - 0.17)), 0.018, wood, n=10)]; [BL.add(e, q) for q in ob]
    [BL.add(e, loft("cribs", [[V((x + a, y, z - b)) for a, b in ((-0.025, 0.0), (0.025, 0.0), (0.025, 0.035), (-0.025, 0.035))] for y, z in arc[1:-1]], [M["black"]], crease=40)) for x in ((cx0 + cx1) / 2 + dx for dx in (-0.6, 0.0, 0.6))]; pl = GW.pbr("cabplank", "weathered_planks", 0.8, tint="#8a7560"); BL.add(e, box("cplank", ((cx0 + cx1) / 2 - 0.06, 0, S["cabz"] - 0.004), (cx0 - cx1 + 0.28, 2.48, 0.012), pl))
def cab_light(e, warm=1.0, day=1.0, wcol=(1.0, 0.45, 0.14)):
    S = e.S; cx0, cx1 = S["cab"]; zt = S["cabz"]
    for nm, loc, tgt, en, size, col in (("cabday", (cx1 - 0.5, 0.0, zt + 1.7), (cx0, 0, zt + 1.4), 26 * day, 1.6, (0.86, 0.93, 1.0)), ("cabfirel", (e.bx - 0.35, 0.0, e.fz + 0.02), (cx1, 0.1, zt + 1.5), 30 * warm, 0.4, wcol)):
        o = fill(loc, tgt, en, size, col, nm); o.parent = e.root; o.location = loc; o.rotation_euler = (V(tgt) - V(loc)).to_track_quat("-Z", "Y").to_euler()
def in_cab(kind, s, card, at, cam, tgt, lens, *, val=None, dull=False, fire=1.0, flip=False, big=(-0.22, 0.60, 0.20), warm=1.0, day=1.0, wcol=(1.0, 0.45, 0.14)):
    """camera on the footplate of a running engine; the world goes by outside"""
    off = BW.off_main(GD if kind == "green" else -GD); e = BL.loco(kind, kind); BL.fire(e, fire, dull); backhead(e, val, big, dull); cab_light(e, warm, day, wcol); on(lambda t: BW.place(e.root, s(t), off)); on(lambda t: BL.drive(e, s(t)))
    cz = e.S["cabz"]; cx0 = e.S["cab"][0]; person(card, (cx0 + at[0], at[1], cz), 1.72, parent=e.root, flip=flip, glow=0.16); camfn(lambda t: (*X.engine_cam(s(t), off, (cx0 + cam[0], cam[1], cz + cam[2]), (cx0 + tgt[0], tgt[1], cz + tgt[2])), lens), fst=10.0); C.focus = lambda t: abs(cam[0] - at[0]) + 0.15; C.engine = e; C.pts["door"] = [e.bx - 0.032, 0.0, e.fz, 0.22, 0.15]; return e
@shot("S6b", 22.20, 24.00, "cab")
def s6b():
    start("rain"); s = lambda t: 300 + 5.0 * (t - 22.2); val = lambda t: lerp(172, 158, ease(t, 22.2, 23.3)) + lerp(0, -92, ease(t, 23.3, 23.95))
    e = in_cab("silver", s, 4, (-1.15, 0.50), (-2.95, -0.16, 1.70), (-0.30, 0.26, 1.16), 49, val=val, dull=True, fire=1.0, big=(-0.24, 0.50, 0.25), warm=0.5, day=1.5, wcol=(1.0, 0.25, 0.08)); C.windows = [(0.06, 0.20, 0.45, 0.56), (0.60, 0.93, 0.53, 0.72)]; world((22.2, 23.9), 180, 620, stones=False, dens=1, gfar=160, poles=True, far=900)
@shot("S13", 46.40, 51.85, "cab")
def s13():
    start("rain"); s = lambda t: 1130 + 8.0 * (t - 46.4); e = in_cab("green", s, 7, (-1.15, 0.36), (-2.90, -0.36, 1.68), (-0.30, 0.24, 1.14), 44, val=lambda t: 181 + 3 * math.sin(t * 5), fire=1.0, warm=1.0, day=1.25); C.windows = [(0.0, 0.26, 0.43, 0.67), (0.59, 0.84, 0.60, 0.74)]; world((46.4, 51.8), 960, 1420, stones=False, dens=1, gfar=160, poles=True, far=900)

# ---------------------------------------------------------------- engines cut open (museum style: cut edges in red)
def sweep(name, prof, axis, c, a0, a1, m, cut=None, n=40):
    """closed profile [(along, radius), ...] turned about the x or z axis from angle a0 to a1 (degrees; x axis: 0 = +y, 90 = up; z axis: 0 = +x, 90 = +y); the two cut faces get the red paint"""
    rings = []
    for k in range(n + 1):
        a = math.radians(a0 + (a1 - a0) * k / n); rings.append([V((c[0] + s, c[1] + r * math.cos(a), c[2] + r * math.sin(a))) if axis == "x" else V((c[0] + r * math.cos(a), c[1] + r * math.sin(a), c[2] + s)) for s, r in prof])
    bm = bmesh.new(); vs = [[bm.verts.new(p) for p in r] for r in rings]; q = len(prof)
    for A_, B_ in zip(vs, vs[1:]):
        for j in range(q): f = bm.faces.new((A_[j], A_[(j + 1) % q], B_[(j + 1) % q], B_[j])); f.smooth = True
    if abs(a1 - a0) < 359:
        for r in (vs[0], vs[-1]): f = bm.faces.new(r); f.material_index = 1
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces); return _fin(name, bm, [m, cut or CUTRED()])
def _fin(name, bm, ms):
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); [me.materials.append(m) for m in ms]; o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o); md = o.modifiers.new("es", "EDGE_SPLIT"); md.split_angle = math.radians(35); return o
def tubeplate(x, zc, R, face=1, y1=9.0, pitch=0.112, glow=None):
    """steel plate full of flue tubes; face = +1 looks to the front. y1 = leave out what lies nearer than y1 (cut models)"""
    pl = mat("tplate", "#6b5648", 0.7, 0.4, grime=0.6); rim = mat("trim", "#c98a55", 0.28, 1.0, grime=0.25); dk = mat("tdark", "#050403", 0.95) if not glow else mat("tglow", "#120501", 0.9, emit=glow, estr=1.2); obs = []; r0 = 0.040
    obs.append(sweep("tpl", [(0, 0.001), (0, R), (-0.03 * face, R), (-0.03 * face, 0.001)], "x", (x, 0, zc), 0 if y1 > 5 else 90, 360 if y1 > 5 else 270, pl)); tub = []; k = 0
    for i in range(-9, 10):
        z = i * pitch * 0.866
        for j in range(-9, 10):
            y = (j + (0.5 if i % 2 else 0)) * pitch; big = z > R * 0.32
            if math.hypot(y, z) > R - 0.075 or y > y1 or (big and (i + j) % 2): continue
            if z > R * 0.72: continue
            r = r0 * (1.32 if big else 1.0); tub += [revolve("tr", [(0.0, r * 0.98), (0.022 * face, r * 0.98), (0.026 * face, r * 0.80), (0.0, r * 0.78)], rim, n=18, c=(x, y, zc + z)), tube("th", V((x + 0.001 * face, y, zc + z)), V((x + 0.006 * face, y, zc + z)), r * 0.80, dk, n=18)]; k += 1
    return obs + [merge("tubes", tub)]
def blastpipe(x, zb, sbr, M, y_cut=False):
    """the hero part: the exhaust pipe stands on the smokebox floor, the narrow bright nozzle bolted on top. returns the height of the nozzle mouth"""
    zf = zb - sbr + 0.03; zt = zb - 0.26; ir = mat("bpiron", "#8b9096", 0.42, 0.7, grime=0.3); br = mat("nozzle", "#e3e6e9", 0.22, 0.85); c = (x, 0, 0); a = (90, 270) if y_cut else (0, 360); o = []
    o.append(sweep("bp", [(zf, 0.26), (zf + 0.05, 0.26), (zf + 0.06, 0.205), (zt - 0.10, 0.145), (zt - 0.09, 0.185), (zt - 0.05, 0.185), (zt - 0.05, 0.11), (zf, 0.16)], "z", c, a[0] + 90 * y_cut, a[1] + 90 * y_cut, ir, br if y_cut else None)); o.append(sweep("noz", [(zt - 0.05, 0.185), (zt - 0.01, 0.185), (zt, 0.135), (zt + 0.14, 0.092), (zt + 0.22, 0.086), (zt + 0.22, 0.062), (zt + 0.13, 0.068), (zt - 0.05, 0.11)], "z", c, a[0] + 90 * y_cut, a[1] + 90 * y_cut, br))
    if not y_cut:
        for k in range(8): q = math.radians(45 * k + 12); o.append(tube("nb", V((x + 0.16 * math.cos(q), 0.16 * math.sin(q), zt - 0.01)), V((x + 0.16 * math.cos(q), 0.16 * math.sin(q), zt + 0.025)), 0.020, M["steel"], n=6))
        o.append(tube("hex", V((x, 0, zt + 0.035)), V((x, 0, zt + 0.10)), 0.150, mat("brassnut", "#c79a4a", 0.22, 1.0), n=6)); o.append(tube("ndark", V((x, 0, zt + 0.20)), V((x, 0, zt + 0.212)), 0.063, M["hole"], n=24))
    return o, zt + 0.22
def petticoat(x, zb, sbr, M, a0, a1):
    st = mat("pettic", "#8c8076", 0.5, 0.6, grime=0.5); zt = zb + sbr; return sweep("pet", [(zb + 0.20, 0.36), (zb + 0.24, 0.30), (zb + 0.34, 0.235), (zb + 0.50, 0.19), (zt - 0.05, 0.165), (zt - 0.05, 0.145), (zb + 0.50, 0.170), (zb + 0.34, 0.215), (zb + 0.24, 0.28), (zb + 0.20, 0.345)], "z", (x, 0, 0), a0, a1, st)
def chimney_cut(e, a0, a1):
    """the green engine's slim chimney, cut in half"""
    S, M = e.S, e.M; zt = S["zb"] + S["sbr"]; zm = zt + 0.98; c = (S["chx"], 0, 0); body = [(zt - 0.02, 0.40), (zt + 0.02, 0.31), (zt + 0.08, 0.215), (zt + 0.18, 0.180), (zt + 0.70, 0.168), (zt + 0.70, 0.145), (zt - 0.06, 0.145), (zt - 0.05, 0.30)]
    cap = [(zt + 0.69, 0.170), (zt + 0.71, 0.195), (zt + 0.74, 0.20), (zt + 0.78, 0.182), (zt + 0.86, 0.196), (zt + 0.93, 0.232), (zt + 0.97, 0.240), (zm, 0.225), (zm, 0.165), (zm - 0.06, 0.146), (zt + 0.69, 0.146)]; e.zm, e.rm, e.chx = zm, 0.15, S["chx"]; return [sweep("chc", body, "z", c, a0, a1, M["matt"]), sweep("chcap", cap, "z", c, a0, a1, M["cap"])]
@shot("S2", 2.85, 7.60, "held")
def s2():
    """museum view from the front: everything ahead of the chimney's middle is off, the engineer turns the nozzle tight"""
    start("dry", exp=0.55); e = BL.loco("green", "g", "cut0"); S, M = e.S, e.M; zb, R, x = S["zb"], S["sbr"], S["chx"]; soot = mat("soot", "#4d4640", 0.85, 0.2, grime=0.5); sx0 = S["sbx"][0]
    obs = [sweep("ring", [(sx0, R), (x, R), (x, R - 0.035), (sx0, R - 0.035)], "x", (0, 0, zb), 0, 360, M["matt"]), sweep("ringface", [(x, R + 0.012), (x + 0.014, R + 0.012), (x + 0.014, R - 0.045), (x, R - 0.045)], "x", (0, 0, zb), 0, 360, CUTRED())] + [sweep("inside", [(sx0, R - 0.036), (x, R - 0.036), (x, R - 0.05), (sx0, R - 0.05)], "x", (0, 0, zb), 0, 360, soot)]
    obs += tubeplate(sx0 + 0.04, zb, R - 0.04) + chimney_cut(e, 90, 270) + [petticoat(x, zb, R, M, 90, 270)]; bp, zn = blastpipe(x, zb, R, M); obs += bp; ir = mat("castiron", "#4a4d52", 0.5, 0.7, grime=0.4)
    obs += [tube("hdr", V((sx0 + 0.22, -0.52, zb + 0.56)), V((sx0 + 0.22, 0.52, zb + 0.56)), 0.12, ir, n=24)] + [pipe("stp", [V((sx0 + 0.24, sy * 0.46, zb + 0.54)), V((sx0 + 0.32, sy * 0.62, zb + 0.30)), V((sx0 + 0.36, sy * 0.69, zb - 0.02)), V((sx0 + 0.38, sy * 0.66, zb - 0.32)), V((sx0 + 0.38, sy * 0.58, zb - 0.62))], 0.085, ir, n=16) for sy in (-1, 1)]; obs.append(box("sbfloor", ((sx0 + x) / 2, 0, zb - R + 0.09), (x - sx0, 0.86, 0.04), soot))
    [BL.add(e, o) for o in obs]; C.pts["nozzle"] = (x + 0.05, 0.10, zn - 0.10)
    # engineer on the front platform; workshop behind
    person(0, (x + 0.70, -0.872, 1.595), 1.783, glow=0.22); fill((x + 3.5, 2.6, 5.0), (x, 0, zb), 190, 2.2, (1.0, 0.95, 0.88)); fill((x + 1.2, -1.8, 3.6), (x, 0.1, zb + 0.1), 40, 0.8, (1.0, 0.90, 0.75)); ff = bpy.data.lights.new("inl", "POINT"); ff.energy = 26; ff.color = (1.0, 0.86, 0.66); ff.shadow_soft_size = 0.15; fo = bpy.data.objects.new("inl", ff); bpy.context.scene.collection.objects.link(fo); fo.location = (x - 0.25, 0.42, zb + 0.30); shedroom(e)
    camkeys([(2.85, (x + 6.6, 0.42, 3.10), (x, -0.10, 3.05), 82)], fst=4.0); C.focus = lambda t: 6.45
def shedroom(e):
    """engine shed interior: brick walls with tall windows, timber floor boards round the pit, benches, a lamp or two"""
    br = GW.pbr("shedbrick", "red_brick_03", 1.6, tint="#b59a8a"); fl = GW.pbr("shedfloor", "concrete_floor_02", 2.4, tint="#9a958c"); ir = mat("shediron", "#2f3438", 0.5, 0.6); wn = mat("shedwin", "#dfe8ee", 0.3, emit="#dbe7f2", estr=2.2); JS.plane("sf", 60, 60, fl, (0, 0, BW.FORM + 0.5)); BL_rails(-12, 14)
    for y, f in ((-6.2, 1), (6.2, -1)):
        box("wall", (-4, y, 4.0), (34, 0.4, 9.0), br)
        for x in range(-18, 13, 4): box("win", (x, y + 0.21 * f, 4.4), (1.7, 0.04, 4.0), wn); [box("wm", (x + u, y + 0.24 * f, 4.4), (0.06, 0.05, 4.0), ir) for u in (-0.85, -0.28, 0.28, 0.85)]; [box("wm", (x, y + 0.24 * f, z), (1.7, 0.05, 0.06), ir) for z in (2.4, 3.2, 4.0, 4.8, 5.6, 6.4)]; box("pil", (x + 2, y + 0.3 * f, 4.0), (0.6, 0.3, 9.0), br)
    box("back", (-21, 0, 4.0), (0.4, 12.4, 9.0), br); box("roofc", (-4, 0, 8.6), (34, 12.4, 0.2), mat("sroofin", "#5b5f63", 0.8))
    for x in range(-18, 13, 4): box("truss", (x, 0, 7.4), (0.16, 12.0, 0.22), ir); [tube("trd", V((x, s * 5.8, 7.4)), V((x, 0, 8.5)), 0.05, ir) for s in (-1, 1)]
    for x in (-14, -6, 2): fill((x, 0, 8.3), (x, 0, 0), 260, 5.0, (0.92, 0.96, 1.0), "roofl")
def BL_rails(x0, x1):
    m = mat("railtop", "#9a9da2", 0.22, 0.95, grime=0.2); [box("rl", ((x0 + x1) / 2, sy * BW.TGAUGE / 2, -0.08), (x1 - x0, 0.07, 0.16), m) for sy in (-1, 1)]

def cutengine(kind, fire):
    """the engine cut in half lengthways, seen from its left side: smokebox, blastpipe and chimney, flue tubes, firebox with grate, coal and brick arch. fire 0 (dying) .. 1 (roaring)"""
    e = BL.loco(kind, kind + "c", "cut"); S, M = e.S, e.M; zb, R, r1, r2, bf = S["zb"], S["sbr"], S["r1"], S["r2"], S["bf"]; sx0, sx1 = S["sbx"]; chx = S["chx"]; fb0, fb1 = S["fbx"]; w = 0.98 if kind == "green" else 1.08; soot = mat("soot", "#4d4640", 0.85, 0.2, grime=0.5); ir = mat("castiron", "#4a4d52", 0.5, 0.7, grime=0.4); red = CUTRED(); c0 = (0, 0, zb); o = []; A = o.append
    A(sweep("sb", [(sx0, R), (sx1, R), (sx1, R - 0.035), (sx0, R - 0.035)], "x", c0, 90, 270, M["matt"] if kind == "green" else M["body"])); A(sweep("sbi", [(sx0, R - 0.036), (sx1, R - 0.036), (sx1, R - 0.045), (sx0, R - 0.045)], "x", c0, 90, 270, soot, soot)); A(sweep("sbd", [(sx1, R - 0.02), (sx1 + 0.05, R - 0.06), (sx1 + 0.16, 0.40), (sx1 + 0.21, 0.002), (sx1 + 0.17, 0.002), (sx1 + 0.12, 0.40), (sx1 + 0.015, R - 0.08)], "x", c0, 90, 270, M["matt"] if kind == "green" else M["body"]))
    if kind == "green": o += chimney_cut(e, 180, 360) + [petticoat(chx, zb, R, M, 180, 360)]; bp, zn = blastpipe(chx, zb, R, M, True); o += bp; C.pts["nozzle"] = (chx, 0.0, zn)
    A(tube("exh", V((chx, 0.86, 1.62)), V((chx, 0.40, 1.70)), 0.10, M["copper"], n=20)); A(tube("exh2", V((chx, 0.40, 1.70)), V((chx, 0.02, zb - R + 0.05)), 0.10, M["copper"], n=20, r2=0.13))
    prof = [(bf, r2), (bf + 1.6, r2 - 0.01), (sx0, r1), (sx0, r1 - 0.03), (bf + 1.6, r2 - 0.04), (bf, r2 - 0.03)]; A(sweep("barrel", prof, "x", c0, 90, 270, M["body"])); wat = mat("bwater", "#4f8796", 0.35, coat=0.3); stm = mat("bsteam", "#c4ced1", 0.6); inn = [(bf, r2 - 0.031), (bf + 1.6, r2 - 0.041), (sx0, r1 - 0.031), (sx0, r1 - 0.04), (bf, r2 - 0.04)]; A(sweep("bi1", inn, "x", c0, 90, 152, stm, stm)); A(sweep("bi2", inn, "x", c0, 152, 270, wat, wat))
    for x in (sx0, bf - 0.10): A(sweep("tpl", [(x - 0.018, 0.0), (x - 0.018, (r1 if x == sx0 else r2) - 0.03), (x + 0.018, (r1 if x == sx0 else r2) - 0.03), (x + 0.018, 0.0)], "x", c0, 90, 270, soot))
    # flue tubes, split open: hot gas glows at the firebox end and cools on its way forward
    tg = bpy.data.materials.new("tubehot"); tg.use_nodes = True; nt = tg.node_tree; b = nt.nodes["Principled BSDF"]; b.inputs["Base Color"].default_value = lin("#3a2a22"); b.inputs["Roughness"].default_value = 0.7; ge = nt.nodes.new("ShaderNodeTexCoord"); sp = nt.nodes.new("ShaderNodeSeparateXYZ"); nt.links.new(ge.outputs["Object"], sp.inputs[0]); mr = nt.nodes.new("ShaderNodeMapRange"); mr.inputs["From Min"].default_value = bf - 0.1; mr.inputs["From Max"].default_value = sx0; cr = nt.nodes.new("ShaderNodeValToRGB"); el = cr.color_ramp.elements; el[0].color = lin("#ff9a2a"); el[1].position = 1.0; el[1].color = lin("#3a1206"); q = el.new(0.45); q.color = lin("#c43c0a"); nt.links.new(sp.outputs["X"], mr.inputs["Value"]); nt.links.new(mr.outputs[0], cr.inputs["Fac"]); nt.links.new(cr.outputs[0], b.inputs["Emission Color"]); b.inputs["Emission Strength"].default_value = 0.20 + 0.75 * fire; tb = mat("tubesteel", "#a9b0b5", 0.3, 0.9)
    rows = [zb - 0.62 + 0.118 * k for k in range(8)]
    for z in rows: r = 0.040; A(sweep("tube", [(bf - 0.12, r), (sx0 + 0.02, r), (sx0 + 0.02, r - 0.008), (bf - 0.12, r - 0.008)], "x", (0, -0.01, z), 90, 270, tb, tb, 14)); A(sweep("tubei", [(bf - 0.12, r - 0.009), (sx0 + 0.02, r - 0.009), (sx0 + 0.02, r - 0.012), (bf - 0.12, r - 0.012)], "x", (0, -0.01, z), 90, 270, tg, tg, 14))
    o += [tube("tube2", V((bf - 0.1, -0.17, z + 0.059)), V((sx0, -0.17, z + 0.059)), 0.040, tb, n=14) for z in rows[:-1]]; A(tube("main", V((bf - 1.2, -0.05, zb + r2 * 0.70)), V((sx0 + 0.1, -0.05, zb + r1 * 0.66)), 0.075, M["copper"], n=20)); C.pts["rows"] = (bf - 0.1, sx0, rows[0]); C.pts["rowz"] = rows
    # firebox: outer wrapper (half), water leg, inner box with stays, crown, brick arch, grate, burning coal, ashpan
    zt_ = zb + r2 + 0.05; zg = S["cabz"] + 0.20; ring = lambda x, d: [p for p in BL.belpaire_ring(x, w - d, zt_ - d, 1.42, 0.24 - d * 0.5) if p.y <= 0.0]; ou0, ou1 = ring(fb0 - 0.02, 0.0), ring(fb1, 0.0); in0, in1 = ring(fb0 - 0.02, 0.035), ring(fb1, 0.035); top = [V((fb0 - 0.02, 0, zt_ + 0.03)), V((fb1, 0, zt_ + 0.03))]; toi = [V((fb0 - 0.02, 0, zt_ - 0.005)), V((fb1, 0, zt_ - 0.005))]
    A(loft("fbo", [ou0 + [top[0], toi[0]] + in0[::-1], ou1 + [top[1], toi[1]] + in1[::-1]], [M["body"]], crease=35)); A(loft("fbi", [[p + V((0, 0.004, -0.004)) for p in in0], [p + V((0, 0.004, -0.004)) for p in in1]], [wat], closed=False, crease=35)); A(box("fbcut", ((fb0 + fb1) / 2, -0.004, zt_ + 0.012), (fb0 - fb1, 0.012, 0.04), red))
    pl = mat("fbplate", "#6a4634", 0.75, 0.3, grime=0.7); xa, xb = fb0 - 0.14, fb1 + 0.14; zc = zb + 0.42; yb = -0.64; A(box("fback", ((xa + xb) / 2, yb, (zc + zg - 0.15) / 2), (xa - xb, 0.03, zc - zg + 0.15), pl)); A(box("fcrown", ((xa + xb) / 2, yb / 2, zc), (xa - xb, -yb, 0.035), pl)); A(box("fcrownc", ((xa + xb) / 2, 0.0, zc), (xa - xb, 0.012, 0.05), red))
    stay = [tube("stay", V((x, yb + 0.012, z)), V((x, yb + 0.035, z)), 0.017, M["steel"], n=8) for x in np.arange(xb + 0.12, xa - 0.05, 0.17) for z in np.arange(zg + 0.14, zc - 0.04, 0.17)] + [tube("cst", V((x, -0.10 - 0.0, zc)), V((x, -0.10, zt_ - 0.02)), 0.014, M["steel"], n=8) for x in np.arange(xb + 0.12, xa - 0.05, 0.17)]; A(merge("stays", stay))
    for x, h0 in ((xa, zb - r2 + 0.02), (xb, zg - 0.12)): A(box("fend", (x, yb / 2, (zc + h0) / 2), (0.035, -yb, zc - h0), pl)); A(box("fendc", (x, 0.0, (zc + h0) / 2), (0.05, 0.012, zc - h0), red))
    A(box("fthroat", (xa, 0.0, (zg - 0.1 + zb - r2 + 0.02) / 2), (0.05, 0.03, zb - r2 + 0.12 - zg), red)); fz = e.fz; A(box("fhole", (fb1 + 0.07, -0.18, fz), (0.18, 0.36, 0.30), mat("fholed", "#0b0706", 0.9)))
    bk = GW.pbr("firebrick", "red_brick_03", 0.8, tint="#c9a184"); ax0, az0, ax1, az1 = xa - 0.03, zb - 0.42, xa - 0.42 * (xa - xb), zb - 0.05; an = math.atan2(az1 - az0, ax0 - ax1); A(box("arch", ((ax0 + ax1) / 2, yb / 2 + 0.02, (az0 + az1) / 2), (math.hypot(ax1 - ax0, az1 - az0), -yb - 0.02, 0.11), bk, rot=(0, an, 0), bevel=0.01))
    nb = int((xa - xb) / 0.125); A(merge("grate", [box("gb", (xb + (k + 0.5) * (xa - xb) / nb, yb / 2, zg), (0.055, -yb, 0.075), ir, bevel=0.008) for k in range(nb)])); A(merge("gratec", [box("gbc", (xb + (k + 0.5) * (xa - xb) / nb, 0.004, zg), (0.055, 0.012, 0.075), CUTRED()) for k in range(nb)]))
    cm = coal_mat(fire); A(BL.coal_heap(xb + 0.03, xa - 0.03, -yb * 0.5 - 0.01, zg + 0.03, 0.20 if fire > 0.5 else 0.15, cm, seed=9, n=1500)); o[-1].location = (0, yb / 2, 0)
    A(box("ashb", ((xa + xb) / 2, yb * 0.42, 1.10), (xa - xb - 0.1, -yb * 0.82, 0.03), soot)); A(box("ashk", ((xa + xb) / 2, yb * 0.80, 1.33), (xa - xb - 0.1, 0.03, 0.46), soot)); A(box("ashr", (xb + 0.05, yb * 0.42, 1.33), (0.03, -yb * 0.82, 0.46), soot)); A(box("ashc", ((xa + xb) / 2, 0.0, 1.10), (xa - xb - 0.1, 0.012, 0.04), red)); A(box("damper", (xa + 0.10, yb * 0.42, 1.50), (0.32, -yb * 0.8, 0.02), ir, rot=(0, -0.5, 0)))
    [BL.add(e, q) for q in o]; C.pts.update(grate=(xb, xa, zg), box=(xb, xa, zg + 0.18, zc), arch=(ax1, az1), ash=(xb, xa, 1.12), ybk=yb)
    fl = bpy.data.lights.new("coalglow", "AREA"); fl.shape = "RECTANGLE"; fl.size = xa - xb - 0.2; fl.size_y = 0.6; fl.color = (1.0, 0.55, 0.20) if fire > 0.5 else (1.0, 0.22, 0.05); fl.energy = 5 + 13 * fire; fo = bpy.data.objects.new("coalglow", fl); bpy.context.scene.collection.objects.link(fo); fo.parent = e.root; fo.location = ((xa + xb) / 2, yb / 2, zg + 0.34); fo.rotation_euler = (math.pi, 0, 0); fo.visible_camera = False; C.lights["fire"] = fl; return e
def coal_mat(fire):
    """coal bed: black lumps with a red rim when the fire dies, white-hot orange when it roars"""
    m = bpy.data.materials.new("coalbed"); m.use_nodes = True; nt = m.node_tree; b = nt.nodes["Principled BSDF"]; b.inputs["Base Color"].default_value = lin("#17110e"); b.inputs["Roughness"].default_value = 0.7; tc = nt.nodes.new("ShaderNodeTexCoord"); nz = nt.nodes.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 7.0; nz.inputs["Detail"].default_value = 5; nt.links.new(tc.outputs["Object"], nz.inputs["Vector"]); cr = nt.nodes.new("ShaderNodeValToRGB"); el = cr.color_ramp.elements
    el[0].position = 0.47 if fire < 0.5 else 0.40; el[0].color = (0, 0, 0, 1); el[1].position = 0.78 if fire < 0.5 else 0.82; el[1].color = lin("#ff5a14") if fire < 0.5 else lin("#ffa234"); q = el.new(0.60 if fire < 0.5 else 0.54); q.color = lin("#8a1204") if fire < 0.5 else lin("#d8380a"); nt.links.new(nz.outputs["Fac"], cr.inputs["Fac"]); nt.links.new(cr.outputs[0], b.inputs["Emission Color"]); b.inputs["Emission Strength"].default_value = 0.9 if fire < 0.5 else 1.25; return m
def cut_run(kind, fire, sfn, cam, t0, t1, **kw):
    off = BW.off_main(GD if kind == "green" else -GD); e = cutengine(kind, fire); on(lambda t: BW.place(e.root, sfn(t), off)); on(lambda t: BL.drive(e, sfn(t))); C.engine = e; C.trains.append(dict(d=GD if kind == "green" else -GD, siding=False, s=lambda t: sfn(t) + 7.4, length=23.0))
    if kind == "green": tn = BL.tender("green", "gc"); on(lambda t: BW.place(tn.root, sfn(t) + e.S["end"] - 0.25 - 3.3, off))
    camfn(lambda t: (lambda a: (*X.engine_cam(sfn(t), off, a[0], a[1]), a[2]))(cam(t)), fst=kw.get("fst", 2.8)); C.focus = kw.get("focus"); return e
@shot("S7", 24.00, 26.25, "held")
def s7():
    start("rain", ws=0.5, exp=0.55); e = cut_run("silver", 0.0, lambda t: 420.0, lambda t: ((-3.0, 5.6, 2.55), (-3.02, 0, 2.32), 64), 24, 26.25, focus=lambda t: 5.6); inside_fill(e, -3.0, 0.55); world((24.1,), 330, 520, stone_scale=0.7, dens=1)
def inside_fill(e, x, k=1.0):
    """soft light from the camera side so that the cut faces read"""
    f = fill((x + 1.5, 6.0, 5.5), (x, 0, 2.4), 420 * k, 3.0, (1.0, 0.97, 0.92), "sect"); f.parent = e.root; f.location = (x + 1.5, 6.0, 5.5); f.rotation_euler = (V((x, 0, 2.4)) - V((x + 1.5, 6.0, 5.5))).to_track_quat("-Z", "Y").to_euler(); return f
@shot("S9a", 30.75, 33.50)
def s9a(): s9(True)
@shot("S9b", 33.50, 36.05)
def s9b(): s9(False)
def s9(first):
    start("rain", exp=0.35); s = lambda t: 1010 + 7.0 * (t - 30.75); a0, b0 = V((5.9, 7.4, 3.35)), V((4.72, 0, 3.05)); a1, b1 = V((-1.75, 6.0, 2.62)), V((-2.02, 0, 2.36))
    def cam(t): u = ease(t, 33.35, 34.75); p = 0.12 * (t - 30.75); return a0.lerp(a1, u) - V((0.0, 0.10 * p, 0)), b0.lerp(b1, u), lerp(56, 62, u)
    e = cut_run("green", 1.0, s, cam, 30.75, 36.05, focus=lambda t: lerp(7.4, 6.0, ease(t, 33.35, 34.75))); inside_fill(e, 4.0, 0.8); inside_fill(e, -1.8, 0.5); C.emit.append(dict(name="green", pos=lambda t: X.chim(e, s(t), BW.off_main(GD)), kind="jet", power=1.2, r=0.15, dr=1.0, dist=s, speed=lambda t: 7.0, col=(0.98, 0.99, 1.0))); ts = np.arange(30.75, 33.55, 0.35) if first else np.arange(33.45, 36.1, 0.33); world(ts, 860, 1180, stone_scale=0.7)

# ---------------------------------------------------------------- S11: a hand pinches the garden hose
HOSE_DIR = V((0.46, 0.86, 0.22)).normalized(); HR = 0.0225
def pinch(t): return ease(t, 38.45, 39.0)                             # 0 open .. 1 squeezed
def hose_tip(k, m):
    """the last 20 cm of the hose: round, or squeezed flat at the lips"""
    z = HOSE_DIR; y = z.cross(V((0, 0, 1))).normalized(); u = y.cross(z).normalized() * 1.0; rings = []
    for i in range(15): a = i / 14; q = k * smooth((a - 0.35) / 0.5); rh, rv = HR * (1 + 0.42 * q), HR * (1 - 0.56 * q); rings.append([z * (-0.20 + 0.20 * a) + y * rh * math.cos(w) + u * rv * math.sin(w) for w in [2 * math.pi * j / 28 for j in range(28)]])
    inner = [z * 0.0 + (p - z * 0.0) * 0.72 for p in rings[-1]]; back = [p - z * 0.06 for p in inner]; me = loft("tip", rings + [inner, back], [m, mat("hosein", "#0c1a10", 0.6)], mat_fn=lambda i, j: 0 if i < 15 else 1, crease=40); return me
@shot("S11", 38.15, 41.75, "held")
def s11():
    start("yard"); GW.WET = 0.0; g = GW.pbr("lawnsoil", "forrest_ground_01", 1.6, tint="#6f9a45"); JS.plane("lawn", 30, 30, g); hz = 1.18; hose = mat("hose", "#2f8a3c", 0.32, coat=0.6, coat_rough=0.12); base = V((0, 0, hz)); tips = []
    for i in range(12): o = hose_tip(i / 11, hose); o.location = base; o["k"] = i; tips.append(o)
    C.extra = tips; on(lambda t: [setattr(o, "hide_render", o["k"] != int(round(pinch(t) * 11))) for o in tips]); z = HOSE_DIR; path = [base - z * 0.19, base - z * 0.32 + V((0, 0, -0.01)), base + V((-0.36, -0.44, -0.16)), base + V((-0.60, -0.46, -0.40)), base + V((-0.80, -0.20, -0.75)), base + V((-0.95, 0.35, -1.10)), V((-1.5, 1.4, 0.03)), V((-2.6, 2.2, 0.03)), V((-3.4, 3.6, 0.03))]; cu = bpy.data.curves.new("hosec", "CURVE"); cu.dimensions = "3D"; cu.bevel_depth = HR; cu.bevel_resolution = 8; cu.resolution_u = 24; sp = cu.splines.new("NURBS"); sp.points.add(len(path) - 1); [setattr(p, "co", (*q, 1)) for p, q in zip(sp.points, path)]; sp.use_endpoint_u = True; sp.order_u = 4; co = bpy.data.objects.new("hosec", cu); bpy.context.scene.collection.objects.link(co); cu.materials.append(hose)
    # the yard: brick house wall on the left, board fence, vegetable bed, tree and hills of green behind
    fe = GW.pbr("fence", "wood_planks", 1.5, tint="#b98f62"); po = mat("fpost2", "#7a5a3a", 0.8); rnd = random.Random(3)
    for i in range(70): x = -9 + i * 0.29; box("board", (x, 11.0 + rnd.uniform(-.01, .01), 0.95), (0.27, 0.03, 1.7 + rnd.uniform(-0.03, 0.05)), fe, rot=(0, rnd.uniform(-.008, .008), 0))
    for z_ in (0.45, 1.45): box("frail", (1, 10.95, z_), (21, 0.05, 0.10), po)
    br = GW.pbr("housebrick", "red_brick_03", 1.5, tint="#c9a08a"); box("house", (-7.4, 7.0, 2.6), (4.0, 9.0, 5.2), br); wh = mat("whitew", "#efeee8", 0.5); box("hwin", (-5.38, 6.2, 2.1), (0.05, 1.4, 1.3), wh); [box("hgl", (-5.35, 6.2 + dy, 2.1), (0.04, 0.6, 1.14), mat("hglass", "#5f7f96", 0.05, coat=0.6)) for dy in (-0.33, 0.33)]
    soil = GW.pbr("bedsoil", "brown_mud_03", 1.0, tint="#6a4a34"); box("bed", (4.0, 8.7, 0.10), (5.4, 1.7, 0.22), soil); [box("bede", (4.0, 8.7 + sy * 0.88, 0.13), (5.5, 0.06, 0.28), po) for sy in (-1, 1)]
    camkeys([(38.15, (-0.10, -1.42, hz + 0.20), (0.238, 0.35, hz + 0.03), 60)], fst=3.2); C.focus = lambda t: 1.46; S = cam_samples((38.2,)); yard_green(S)
    k = 0.70 / 1280; px = lambda x, y: ((x - 360) * k, (1235 - y) * k); dx, dz = px(470, 640); at = lambda t: tuple(base + V((-dx, 0, -dz)))
    for q, i, dy in ((0, 11, 0.034), (1, 12, -0.036)): o = person(i, (0, 0, 0), 1000 * k, glow=0.12, piv=(dx, dz), lean=TILT); C.people[-1].update(at=(lambda dy: lambda t: hand_at(base, dx, dz, dy))(dy), frame=lambda t: int(round(pinch(t) * 11)))
    c = C.cam.location; f = V((base.x - c.x, base.y - c.y, 0)).normalized(); rt = V((f.y, -f.x, 0)); cs, sn = math.cos(math.radians(TILT)), math.sin(math.radians(TILT)); rot = lambda x, y: (x * cs + y * sn, -x * sn + y * cs); w = lambda x, y: base + f * 0.034 + (lambda q: rt * q[0] + V((0, 0, q[1])))(rot(px(x, y)[0] - dx, px(x, y)[1] - dz)); cam_pose(38.2); a, b = w(ARM[0], ARM[1]), w(ARM[2], ARM[3]); tube("forearm", a.lerp(b, 0.25), a + (b - a) * 6, 0.0122, mat("sleeveblk", "#17151a", 0.9), n=16)
    C.pts["hose"] = tuple(base); C.pts["hdir"] = tuple(HOSE_DIR)
TILT = -27.0                                                       # the hand turns with the hose
ARM = (421 - 180, 949, 357 - 180, 1280)                             # the drawn arm in card pixels: wrist, lower end
def hand_at(base, dx, dz, dy):
    """hang the hand card so that its drawn hose mouth sits on the real one; dy = behind (+) or in front (-) of the hose, seen from the camera"""
    c = C.cam.location; f = V((base.x - c.x, base.y - c.y, 0)).normalized(); rt = V((f.y, -f.x, 0)); return base + f * dy - rt * dx - V((0, 0, dz))
def yard_green(S):
    """real lawn (3D tufts), flowers in the bed, shrubs by the fence, trees behind it"""
    BW.HUES = ((0.0, "#4b8a2b"), (0.5, "#6fa23a"), (1.0, "#9aa850")); protos = VG.tuft_protos(); rg = np.random.default_rng(4); n = 110000; x, y = rg.uniform(-9, 11, n), rg.uniform(-0.2, 11, n); keep = ~((x > 1.2) & (x < 6.8) & (y > 7.75) & (y < 9.65)) & ~((x < -5.3)); x, y = x[keep], y[keep]; vis, dm = VG.seen(np.stack([x, y, 0 * x + 0.05], 1), S, 1.1); x, y, dm = x[vis], y[vis], dm[vis]; k = rg.integers(0, len(protos), len(x)); r = rg.uniform(0, 6.283, len(x)); s = rg.uniform(0.35, 0.65, len(x)) * np.interp(dm, [1, 6, 12], [0.9, 1.2, 1.7])
    for i, o in enumerate(protos): q = k == i; VG._instance(f"lawn{i}", o, np.stack([x[q], y[q], 0 * x[q] - 0.01], 1), np.stack([0 * r[q], 0 * r[q], r[q]], 1), np.stack([s[q]] * 3, 1), {"hue": np.clip(rg.normal(0.3, 0.2, q.sum()), 0, 1)})
    lib = VG.library(); loc = S[0][2]; T = [("tree_small_02", 14, (-8, 14), (13, 22), (5, 8)), ("fir_tree_01", 5, (-8, 14), (16, 24), (8, 12)), ("shrub_01", 26, (-5, 11), (9.9, 10.7), (0.8, 1.6)), ("shrub_01", 30, (1.5, 6.5), (8.0, 9.4), (0.35, 0.7))]; VG.HUE = 0.575
    for kind, n, xr, yr, hr in T:
        ids = np.array([i for i, c in enumerate(lib) if c["kind"] == kind and (c["tint"] in ((2,) if kind == "tree_small_02" else (0,)))]); x, y, h = rg.uniform(*xr, n), rg.uniform(*yr, n), rg.uniform(*hr, n); VG.SAT = 0.95; VG._stand(lib, ids[rg.integers(0, len(ids), n)], x, y, 0 * x + (0.18 if hr[1] < 0.75 else 0), h, loc, rg, 0.95, "yard" + kind + str(hr[1]))
