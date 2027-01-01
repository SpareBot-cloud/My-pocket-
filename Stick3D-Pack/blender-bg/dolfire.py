# The tenement and the empty lot beside it: fire (S6), junk out of the window (S7), snowy morning (S8). The building wall is the plane y = 0 (lot at y < 0); the burnt window is the wide top one at x -0.95..0.95, z 9.95..11.70.
import math, random, os
import bpy
import numpy as np
from mathutils import Vector as V, Matrix, noise
import dolkit as K, dolprops as D, dolflame as F
from dolkit import box, tube, revolve, mat, lin, ease, paint, pbr, ph, Person
from dolroom import br, blink, P, soot_png
FLU = os.environ.get("DFLU", K.GEN + "/flame2"); WX, WZ0, WZ1 = 0.95, 9.95, 11.70

def bump(x, y, a=0.10): return a * (noise.noise(V((x * 0.55, y * 0.55, 3))) + 0.45 * noise.noise(V((x * 1.7, y * 1.7, 9))) + 0.2 * noise.noise(V((x * 5, y * 5, 1))))
def block(x0, x1, y, z1, brick, seed=0, snow=0.0, depth=8.0, gap=2.3):
    """plain neighbour house: brick wall with rows of windows, side walls, cornice"""
    rs = random.Random(seed); bk = pbr(brick, 1.8, grime=0.35); w = x1 - x0; n = max(1, int(w / gap)); wins = [(w * (i + 0.5) / n - 0.5, w * (i + 0.5) / n + 0.5, 1.0 + 3.0 * f, 2.75 + 3.0 * f) for f in range(int((z1 - 1.2) / 3.0)) for i in range(n)]; K.wall("nb", (x0, y), (x1, y), -0.3, z1, bk, wins, 0.25); K.wall("nbr", (x1, y), (x1, y + depth), -0.3, z1, bk, [], 0.25); K.wall("nbl", (x0, y + depth), (x0, y), -0.3, z1, bk, [], 0.25); [box("nbc", (x, y + 0.13, z1 / 2 - 0.2), (0.30, 0.30, z1 + 0.2), bk) for x in (x0 + 0.14, x1 - 0.14)]; K.quad("nbd", ((x0 + x1) / 2, y + 0.24, z1 / 2), w - 0.4, z1 - 0.4, mat("nbdk", "#39424a", 0.15))
    st = pbr("white_sandstone_blocks_02", 1.4, tint="#c9bda8", snow=snow); tr = paint(rs.choice(("#d9d2bf", "#4a2f24", "#37463d")), 0.5, 0.5)
    for a, b, q0, q1 in wins: c = x0 + (a + b) / 2; box("sl", (c, y - 0.04, q0 - 0.05), (1.2, 0.22, 0.09), st); box("ln", (c, y - 0.01, q1 + 0.1), (1.24, 0.08, 0.2), st); [box("fr", (c, y + 0.10, z), (1.0, 0.05, 0.06), tr) for z in (q0 + 0.03, (q0 + q1) / 2, q1 - 0.03)]; [box("fr", (c + sx * 0.47, y + 0.10, (q0 + q1) / 2), (0.06, 0.05, q1 - q0), tr) for sx in (-1, 0, 1)]
    box("cor", ((x0 + x1) / 2, y - 0.12, z1), (w + 0.1, 0.55, 0.28), paint("#4b4038", 0.5, 0.5), bevel=0.03); K.ground("roof", x0, x1, y, y + depth, st, z=z1 + 0.02)
    if snow: sn = snowm(); box("rs", ((x0 + x1) / 2, y - 0.12, z1 + 0.18), (w + 0.14, 0.60, 0.12), sn, bevel=0.05); [box("ss", (x0 + (a + b) / 2, y - 0.06, q0 + 0.03), (1.16, 0.2, 0.08), sn, bevel=0.035) for a, b, q0, q1 in wins]
def snowm():
    if "snowm" in K._M: return K._M["snowm"]
    m = pbr("snow_02", 1.6, nstr=0.9, bright=1.25, sat=0.6).copy(); b = m.node_tree.nodes["Principled BSDF"]; b.inputs["Subsurface Weight"].default_value = 0.35; b.inputs["Subsurface Radius"].default_value = (0.05, 0.07, 0.10); b.inputs["Subsurface Scale"].default_value = 0.4; b.inputs["Coat Weight"].default_value = 0.0; K._M["snowm"] = m; return m
def tank(loc, r=1.3, h=2.6):
    """wooden roof-top water tank on steel legs"""
    wd = pbr("dark_wooden_planks", 1.6, bright=1.2); x, y, z = loc; revolve("tk", [(z + 2.2, 0), (z + 2.2, r), (z + 2.2 + h, r * 0.96), (z + 2.2 + h, 0)], wd, n=36, axis="z", c=(x, y, 0)); revolve("cone", [(z + 2.2 + h, r * 1.08), (z + 3.3 + h, 0.02)], pbr("rusty_metal_02", 1.2), n=36, axis="z", c=(x, y, 0)); [revolve("hoop", [(z + 2.5 + 0.5 * i, r * 1.0), (z + 2.52 + 0.5 * i, r * 1.03), (z + 2.56 + 0.5 * i, r * 1.0)], K.IRON(), n=36, axis="z", c=(x, y, 0)) for i in range(5)]
    for sx in (-1, 1):
        for sy in (-1, 1): tube("lg", (x + sx * r * 0.7, y + sy * r * 0.7, z + 2.2), (x + sx * r * 0.85, y + sy * r * 0.85, z), 0.07, K.IRON()); tube("xb", (x + sx * r * 0.7, y - r * 0.8, z + 2.1), (x - sx * r * 0.85, y - r * 0.85, z + 0.1), 0.03, K.IRON())
def fence(x0, x1, y, h=1.9, axis="x", snow=False, seed=2):
    rs = random.Random(seed); m = [pbr(q, 0.9, bright=b) for q, b in (("wood_planks_grey", 0.9), ("weathered" if False else "brown_planks_05", 0.75), ("dark_wooden_planks", 1.3))]; s = x0; sn = snowm() if snow else None
    while s < x1:
        w = rs.uniform(0.13, 0.19); hh = h + rs.uniform(-0.12, 0.10); c = (s + w / 2, y, hh / 2 - 0.05) if axis == "x" else (y, s + w / 2, hh / 2 - 0.05); d = (w - 0.012, 0.022, hh) if axis == "x" else (0.022, w - 0.012, hh)
        if rs.random() > 0.05: box("pk", c, d, rs.choice(m), rot=(0, rs.uniform(-0.02, 0.02), 0) if axis == "x" else (rs.uniform(-0.02, 0.02), 0, 0), bevel=0.003); sn and box("ps", (c[0], c[1], hh - 0.035), (d[0], d[1] + 0.03, 0.05), sn, bevel=0.02)
        s += w
    for z in (0.45, 1.45): box("rl", ((x0 + x1) / 2, y + 0.04, z) if axis == "x" else (y + 0.04, (x0 + x1) / 2, z), (x1 - x0, 0.05, 0.09) if axis == "x" else (0.05, x1 - x0, 0.09), m[0])
def site(snow=False, burnt=False, fireglow=False):
    """building, lot, neighbours"""
    s = 0.95 if snow else 0.0; bk = pbr("red_brick_03", 1.9, grime=0.45); st = pbr("white_sandstone_blocks_02", 1.4, tint="#cfc2ab", grime=0.3); tr = paint("#4b2f25", 0.5, 0.6); X0, X1, TOP = -9.0, 3.1, 13.0; wins = []; rs = random.Random(6)
    for f in range(4):
        for c in (-7.6, -5.6, -3.4, 0.0): 
            z0 = 1.05 + 2.97 * f; wins.append((c, 0.55, z0, z0 + 1.75) if not (c == 0.0) else ((0.0, WX, WZ0, WZ1) if f == 3 else (0.0, 0.55, z0, z0 + 1.75)))
    K.wall("wall", (X0, 0), (X1, 0), -0.4, TOP, bk, [(c - h - X0, c + h - X0, a, b) for c, h, a, b in wins], 0.32); K.wall("wallR", (X1, 0.32), (X1, 9), -0.4, TOP, bk, [], 0.3)
    for c, h, a, b in wins:
        big = h == WX; box("sill", (c, -0.05, a - 0.06), (2 * h + 0.26, 0.26, 0.12), st, bevel=0.012); box("lint", (c, -0.01, b + 0.14), (2 * h + 0.36, 0.08, 0.28), st, bevel=0.012)
        if snow: box("sns", (c, -0.08, a + 0.03), (2 * h + 0.20, 0.20, 0.09), snowm(), bevel=0.04)
        if big: [box("bf", (c + sx * (h - 0.04), 0.14, (a + b) / 2), (0.08, 0.10, b - a), mat("char", "#17120f", 0.95)) for sx in (-1, 1)]; box("bft", (c, 0.14, b - 0.04), (2 * h, 0.10, 0.08), mat("char", "#17120f", 0.95)); continue
        K.sash((c, 0.12, (a + b) / 2), 2 * h, b - a, tr, inside=mat("roomdk2", "#23211f", 0.9), curtain=rs.choice(("#d9cfb8", "#b9a48c", None)), blind=rs.choice((0, 0.35)), muntins=(0, 1))
    box("corn", ((X0 + X1) / 2, -0.20, TOP + 0.05), (X1 - X0 + 0.4, 0.75, 0.22), paint("#5b4a38", 0.5, 0.6), bevel=0.03); box("corn2", ((X0 + X1) / 2, -0.06, TOP - 0.28), (X1 - X0 + 0.1, 0.42, 0.45), paint("#5b4a38", 0.5, 0.6), bevel=0.02); [box("cb", (X0 + 0.25 + 0.62 * i, -0.22, TOP - 0.22), (0.14, 0.42, 0.30), paint("#5b4a38", 0.5, 0.6), bevel=0.015) for i in range(int((X1 - X0) / 0.62))]
    if snow: box("cs", ((X0 + X1) / 2, -0.20, TOP + 0.21), (X1 - X0 + 0.4, 0.78, 0.16), snowm(), bevel=0.06)
    ch = pbr("brick_wall_02", 1.0); [(box("chm", (x, 2.2, TOP + 0.8), (0.8, 0.6, 1.9), ch), box("cht", (x, 2.2, TOP + 1.78), (0.94, 0.74, 0.14), st), [tube("pot", (x + dx, 2.2, TOP + 1.8), (x + dx, 2.2, TOP + 2.15), 0.10, mat("clay", "#a4573a", 0.8)) for dx in (-0.2, 0.2)]) for x in (-6.5, 1.9)]
    for f in (1, 2, 3):                                                                                      # iron fire escape in front of two window rows
        z = 0.93 + 2.97 * f; k = 0.74; ph("modular_fire_escape", (-4.5, -0.52, z - 0.57), 0, k, only="platform_middle"); ph("modular_fire_escape", (-4.5, -0.52, z), 0, k, only="railing_middle"); f < 3 and ph("modular_fire_escape", (-4.5, -0.55, z), 0, k, only="stairs")
    ph("modular_fire_escape", (-2.95, -0.98, 1.4), 0, 0.5, only="ladder_bottom")
    # the burnt room behind the window
    dk = mat("sootroom", "#1b1715", 0.95) if burnt or fireglow else mat("roomwarm", "#6a5a42", 0.9); K.wall("rb", (-2.2, 3.2), (2.2, 3.2), 9.2, 12.2, dk); K.ground("rf", -2.2, 2.2, 0.3, 3.2, dk, z=9.35); K.ground("rc", -2.2, 2.2, 0.3, 3.2, dk, z=12.1); [K.quad("rs", (x, 1.75, 10.7), 2.9, 3.0, dk, rot=(0, 0, math.pi / 2)) for x in (-2.2, 2.2)]
    sm = K.pic(soot_png(), 0.95, alpha=True); [K.quad("soot", (dx, -0.012 - 0.002 * i, WZ1 + 1.05 + 0.2 * i), 2.7 - 0.6 * i, 2.7, sm) for i, dx in enumerate((0.0, 0.3))]; [K.quad("soot2", (sx * 1.1, -0.010, 11.3), 0.9, 2.3, sm) for sx in (-1, 1)]
    # lot
    gm = snowm() if snow else pbr("brown_mud_dry", 2.4, grime=0.5, sat=0.35, tint="#9d978d"); K.ground("lot", -14, 14, -16, 0.02, gm, fn=lambda x, y: bump(x, y, 0.13 if snow else 0.10) * min(1, max(0.12, -y / 1.2)), step=0.14)
    if not snow:
        bm = pbr("gravelly_sand", 0.35, tint="#8f4a38", local=True); rr = random.Random(9)
        for i in range(90): x, y = rr.uniform(-6, 6), rr.uniform(-7.5, -0.5); (abs(x) < 1.7 and y < -3.9) or box("brk", (x, y, bump(x, y) + 0.02), (0.21, 0.10, 0.065), bm, rot=(rr.uniform(-0.4, 0.4), rr.uniform(-0.4, 0.4), rr.uniform(0, 6)), bevel=0.006)
        for i in range(300): x, y = rr.uniform(-7, 7), rr.uniform(-9, -0.4); (-1.5 < x < 1.8 and -4.9 < y < -2.0) or ph("grass_medium_01", (x, y, bump(x, y) - 0.02), rr.uniform(0, 6), rr.uniform(1.3, 2.4), only="_large_") if i % 2 == 0 else ph("dry_branches_medium_01", (x, y, bump(x, y)), (rr.uniform(-0.2, 0.2), rr.uniform(-0.2, 0.2), rr.uniform(0, 6)), rr.uniform(0.35, 0.7)) if i % 9 == 0 else None
    fence(3.4, 12.0, 0.35, snow=snow); block(4.4, 12.6, 9.0, 9.4, "brown_brick_02", 3, s); block(-20, -9.3, 1.0, 11.0, "brick_wall_02", 5, s); block(12.8, 24, 13.0, 15.5, "red_brick", 8, s); tank((7.6, 12.5, 9.4)); tank((17.5, 16.5, 15.5), 1.5, 3.0)
def gasplate():
    """picture plane that always fills the camera view at the fire's distance: shows the simulated fire/smoke with its own light. A NEW image every frame: with persistent data Cycles keeps showing the first one"""
    m = bpy.data.materials.new("gas"); m.use_nodes = True; nt = m.node_tree; nt.nodes.remove(nt.nodes["Principled BSDF"]); t, e, tr, ad = (nt.nodes.new(k) for k in ("ShaderNodeTexImage", "ShaderNodeEmission", "ShaderNodeBsdfTransparent", "ShaderNodeAddShader")); w, h = K.sc.render.resolution_x * K.sc.render.resolution_percentage // 100, K.sc.render.resolution_y * K.sc.render.resolution_percentage // 100; im = bpy.data.images.new("gas", w, h, alpha=True, float_buffer=True); im.colorspace_settings.name = "Non-Color"; im.alpha_mode = "CHANNEL_PACKED"; t.image = im; t.extension = "CLIP"; t_ = t
    inv = nt.nodes.new("ShaderNodeMath"); inv.operation = "SUBTRACT"; inv.inputs[0].default_value = 1.0; nt.links.new(t.outputs[1], inv.inputs[1]); nt.links.new(t.outputs[0], e.inputs[0]); nt.links.new(inv.outputs[0], tr.inputs[0]); nt.links.new(e.outputs[0], ad.inputs[0]); nt.links.new(tr.outputs[0], ad.inputs[1]); nt.links.new(ad.outputs[0], nt.nodes["Material Output"].inputs[0]); o = K.quad("gas", (0, 0, 0), 1, 1, m); o.visible_shadow = o.visible_diffuse = o.visible_glossy = o.visible_transmission = False
    def show(t, dist, gain=1.0):
        if getattr(K, "DRY", False): return None
        c = K.cam; bpy.context.view_layer.update(); M = c.matrix_world; tx = 18 / c.data.lens; px = F.view(FLU, t, M, tx, w, h, 130) * gain; im = bpy.data.images.new("gas", w, h, alpha=True, float_buffer=True); im.colorspace_settings.name = "Non-Color"; im.alpha_mode = "CHANNEL_PACKED"; im.pixels.foreach_set(px.ravel()); im.update(); old_ = t_.image; t_.image = im; bpy.data.images.remove(old_); o.matrix_world = M @ Matrix.Translation((0, 0, -dist)) @ Matrix.Rotation(-math.pi / 2, 4, "X") @ Matrix.Diagonal((2 * dist * tx, 1, 2 * dist * tx * h / w, 1)); return px
    return show
def s6():
    site(fireglow=True); K.world("overcast_soil_puresky", 1.0, rot=140, cam_strength=1.1); K.sun(-70, 35, 1.6, 6.0, "#eef1f6"); K.sc.view_settings.exposure = 0.55; show = gasplate(); L1 = K.area((0, -1.0, 11.0), (0, 0, 10.8), 1.4, 0.1, "#ff7a2a", 1.2); L2 = K.area((0, 1.8, 10.6), (0, 0, 10.8), 1.5, 0.1, "#ff8a35", 1.4); inr = mat("innerfire", "#000000", 1.0, emit="#ff6a1c", estr=1.0); q = K.quad("inn", (0, 2.2, 10.8), 3.6, 2.6, inr); es = inr.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"]
    nt = inr.node_tree; N = nt.nodes.new; gm_ = N("ShaderNodeNewGeometry"); mp = N("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (1.5, 1.0, 0.7); ns = N("ShaderNodeTexNoise"); ns.noise_dimensions = "4D"; ns.inputs["Scale"].default_value = 1.6; ns.inputs["Detail"].default_value = 4; ns.inputs["Distortion"].default_value = 0.8; rp = N("ShaderNodeValToRGB"); rp.color_ramp.elements[0].position = 0.36; rp.color_ramp.elements[0].color = (0.004, 0.001, 0.0005, 1); rp.color_ramp.elements[1].position = 0.70; rp.color_ramp.elements[1].color = (1.0, 0.50, 0.10, 1); md = rp.color_ramp.elements.new(0.52); md.color = (0.75, 0.13, 0.015, 1)     # flickering flames deep in the room, not a flat orange panel
    nt.links.new(gm_.outputs["Position"], mp.inputs[0]); nt.links.new(mp.outputs[0], ns.inputs["Vector"]); sx = N("ShaderNodeSeparateXYZ"); nt.links.new(gm_.outputs["Position"], sx.inputs[0]); mr = N("ShaderNodeMapRange"); mr.inputs[1].default_value = 11.45; mr.inputs[2].default_value = 12.25; mr.inputs[3].default_value = -0.10; mr.inputs[4].default_value = 0.32; sb = N("ShaderNodeMath"); sb.operation = "SUBTRACT"; nt.links.new(sx.outputs[2], mr.inputs[0]); nt.links.new(ns.outputs[0], sb.inputs[0]); nt.links.new(mr.outputs[0], sb.inputs[1]); nt.links.new(sb.outputs[0], rp.inputs[0]); nt.links.new(rp.outputs[0], nt.nodes["Principled BSDF"].inputs["Emission Color"])
    def pose(t):
        mp.inputs["Location"].default_value = (0, 0, -1.9 * t); ns.inputs["W"].default_value = 1.3 * t
        z = ease(14.4, 16.9, t); K.camera((3.4 - 0.5 * z, -12.4 + 1.6 * z, 1.7), (0.55, 0, 11.35 + 0.2 * z), 58 + 3 * z, 8.0, 15.0); b = ease(15.44, 15.6, t); fl = 1 + 0.18 * math.sin(t * 31) + 0.14 * math.sin(t * 47 + 1) + 0.1 * math.sin(t * 73 + 2); L1.data.energy = 620 * b * fl; L2.data.energy = (60 + 260 * b) * fl; es.default_value = (1.2 + 5.0 * b) * fl; show(t, 11.0)
    return pose

def fall(t, t0, p, v, w, floor, g=9.0):
    """thrown thing: place and turn at time t; lies still after it hits the ground"""
    k = max(0.0, t - t0); z = p[2] + v[2] * k - g * k * k / 2; th = (v[2] + math.sqrt(v[2] ** 2 + 2 * g * (p[2] - floor))) / g; k = min(k, th); z = max(floor, p[2] + v[2] * k - g * k * k / 2); return V((p[0] + v[0] * k, p[1] + v[1] * k, z)), [q * k for q in w], t - t0 - th
def s7():
    site(burnt=True); K.world("overcast_soil_puresky", 1.0, rot=140, cam_strength=1.1); K.sun(-62, 38, 2.2, 5.0, "#f1f2f4"); K.sc.view_settings.exposure = 0.6; K.area((0.2, -2.4, 11.4), (0, 0.5, 10.8), 1.6, 130, "#f3f5ff"); show = gasplate(); K.area((0, 2.6, 11.7), (0, 0.6, 10.5), 1.6, 70, "#cfd6e0")
    f1, f2 = Person("fire1", -0.44, 0.52, 1.78, z=9.50, glow=0.22), Person("fire2", 0.46, 0.60, 1.74, z=9.50, glow=0.22); pr = []
    def thing(fn): e = K.group(fn); pr.append(e); return e
    bk = pbr("gravelly_sand", 0.35, tint="#8f4a38", local=True); [box("prop", (x, y, bump(x, y) + 0.043), (0.21, 0.10, 0.09), bk, rot=(0.05, 0.04, r), bevel=0.006) for x, y, r in ((0.60, -4.00, -0.25), (-0.38, -4.10, 0.2))]   # the plates come to rest leaning on a brick
    A = thing(lambda: ph("cardboard_box_01", (0, 0, -0.17), 0, size=0.36)); B = thing(lambda: ph("wooden_crate_01", (0, 0, -0.17), 0, size=0.34)); C, g = D.press(); C.scale = (1.15,) * 3; P1, P2 = D.plate(), D.plate(); P1.scale = P2.scale = (1.35,) * 3; E = thing(lambda: ph("cardboard_box_01", (0, 0, -0.17), 0.5, size=0.30)); Bd = D.bundle(3); Bd.scale = (1.4,) * 3; S = thing(lambda: ph("vintage_suitcase", (0, 0, -0.1), 0, 0.7, only="suitcase_01"))
    #      thing thrower throw-time hold-place            velocity          spin              rest height rest turn
    TB = []
    for o, who, t0, x0, z0, vz, (lx, ly), w, fl in ((A, 0, 17.42, -0.42, 10.36, 1.3, (-0.80, -2.75), (3.0, 1.0, 0.6), 0.20), (B, 1, 17.72, 0.44, 10.36, 1.2, (0.85, -2.70), (-2.6, 0.8, 0.5), 0.19), (C, 0, 18.12, -0.40, 10.30, 0.8, (0.08, -3.45), (1.7, 0.3, 0.45), 0.028), (P1, 1, 18.08, 0.52, 10.36, 1.6, (0.60, -4.10), (6.0, 2.0, 1.0), 0.064), (P2, 1, 18.18, 0.36, 10.34, 1.3, (-0.38, -4.20), (5.0, -2.0, -0.3), 0.064), (E, 0, 18.62, -0.42, 10.36, 1.1, (-0.30, -2.35), (2.0, 1.0, 1.0), 0.17), (S, 1, 18.60, 0.42, 10.36, 0.6, (1.25, -3.45), (3.0, 1.0, 0.5), 0.12), (Bd, 0, 18.36, -0.40, 10.36, 0.5, (0.12, -4.45), (3.0, 1.0, 0.5), 0.008)):
        th = (vz + math.sqrt(vz * vz + 18.0 * (z0 - fl))) / 9.0; TB.append((o, who, t0, (x0, 0.0, z0), ((lx - x0) / th, ly / th, vz), w, fl))
    for q in TB:                                                                                             # no dark ghost of falling junk in the window glass
        for c in q[0].children_recursive: c.visible_glossy = False
    loose = [(D.note(s=i * 1.7, curl=2.2), 18.3 + 0.13 * i, -1.1 + 0.26 * i + 0.1 * (i % 3), -2.5 - 0.42 * (i % 5)) for i in range(10)]; [setattr(n, "scale", (1.5,) * 3) for n, *_ in loose]
    sm = K.pic(puff_png(), 1.0, alpha=True); dust = [(K.quad("dust", (0, 0, -50), 1.0, 1.0, sm.copy()), i, j) for i in range(len(TB)) for j in range(3)]
    for d, i, j in dust: d.data.materials[0].node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = 0
    def pose(t):
        K.sc.view_settings.exposure = 0.6 + 0.45 * ease(18.7, 19.6, t); z = ease(18.55, 19.70, t); q = ease(16.75, 18.6, t); K.camera(V((0.85 - 0.2 * q, -3.35 + 0.12 * q, 10.55)).lerp(V((0.80, -6.35, 1.30)), z), V((0.0, 0.0, 10.62)).lerp(V((0.10, -3.4, 0.40)), z), 44, 5.0, 3.6 - 1.1 * z); hold = [None, None]; info = []
        for o, who, t0, p, v, w, fl in TB:
            pos, a, dt = fall(t, t0, p, v, w, fl)
            if t < t0: up = ease(t0 - 0.46, t0 - 0.06, t); pos = V(p) + V((0, 0.06 + 0.32 * (1 - ease(0.62, 1.0, up)), -0.95 * (1 - ease(0.0, 0.68, up)))); hold[who] = hold[who] or (pos, up, t0, (0.21, 0.07) if o is C else (0.16, 0.08) if o in (P1, P2) else (0.13, 0.04) if o is Bd else (0.17, -0.05)); o.location = pos if up > 0.02 else (0, 5, 0); a = [0, 0, 0]
            else: o.location = pos + V((0, 0, 0.10 * abs(math.sin(min(1, max(0, dt) / 0.28) * math.pi)) if dt > 0 else 0)); 
            if dt > 0: a = [round(a[0] / math.pi) * math.pi * 0 + 0.08 * who, 0.06, a[2]] if o not in (P1, P2) else [math.radians(-52), 0.10, (0.25, -0.3)[o is P1]]
            o.rotation_euler = a; info.append((pos, dt))
        for d, i, j in dust:
            pos, dt = info[i]; k = dt / 0.7
            if 0 < k < 1: d.location = pos + V(((j - 1) * 0.45 * k, -0.25 + 0.1 * j, 0.12 + 0.35 * k)); s = 0.5 + 1.0 * k; c = K.cam.location - d.location; d.rotation_euler = (0, 0, math.atan2(c.y, c.x) + math.pi / 2); d.scale = (s, 1, s * 0.75); d.data.materials[0].node_tree.nodes["amul"].inputs[1].default_value = 0.55 * (1 - k) ** 1.4; d.hide_render = False
            else: d.hide_render = True
        for i, (n, t0, lx, ly) in enumerate(loose):                                                          # loose fake notes flutter down after the junk
            k = t - t0; n.hide_render = k < 0; zz = max(0.13, 10.5 - 5.6 * k); g_ = zz > 0.14; n.location = (lx * min(1, k / 1.8) + (0.22 * math.sin(k * 5 + i) if g_ else 0), ly * min(1, k / 1.8), zz); n.rotation_euler = (0.9 * math.sin(k * 6 + i), 0.7 * math.sin(k * 5 + 2 * i), i + k * 1.5) if g_ else (0.12, 0.08, i * 1.0)
        bpy.context.view_layer.update()
        for i, f in enumerate((f1, f2)):
            h = hold[i]; near = [(o, t0) for o, who, t0, *_ in TB if who == i and 0 <= t - t0 < 0.28]
            if near and not (h and h[1] > 0.4): l, r, e = [-17, 74], [17, 74], "up"
            elif h and h[1] > 0.02: l, r = f.hand(h[0] + V((-h[3][0], 0, h[3][1]))), f.hand(h[0] + V((h[3][0], 0, h[3][1]))); e = "down"
            else: l, r, e = [-13, 45], [13, 45], "down"
            f.pose(mood="grin" if i else "flat", look=[(0.4, -0.4)[i], 0.6], bob=br(t * 2, 0.6, 0.6), lean=(2, -2)[i] * (1 if near else 0), l=l, r=r, el=e, er=e, lh="open", rh="open", blink=blink(t, i))
        show(12.6 + (t - 16.75) * 0.75, 2.2, 0.55)
    return pose
def puff_png():
    n = P + "puff.png"; s = 384; rs = np.random.RandomState(8); y, x = np.mgrid[-1:1:s * 1j, -1:1:s * 1j]; f = sum(np.asarray(K.Image.fromarray((rs.rand(4 * 2 ** k, 4 * 2 ** k) * 255).astype(np.uint8)).resize((s, s), K.Image.BICUBIC), float) / 255 / 2 ** k for k in range(5)) / 1.94; a = np.clip(1.15 - np.sqrt(x * x + y * y) * 1.25 + (f - 0.5) * 1.6, 0, 1) ** 1.5 * np.clip((1 - np.maximum(abs(x), abs(y))) * 6, 0, 1); im = np.zeros((s, s, 4), np.uint8); im[..., :3] = (188, 176, 158); im[..., 3] = a * 255; K.Image.fromarray(im).save(n); return n
def mound(x, y, r, h, z=-0.05, seed=0):
    m = snowm(); return K.sheet("mound", 1, 1, m, lambda u, v: (x + r * 1.5 * (u - 0.5) * 2, y + r * 1.5 * (v - 0.5) * 2, z + h * math.exp(-(((u - 0.5) * 3) ** 2 + ((v - 0.5) * 3) ** 2) * 1.6) * (1 + 0.5 * noise.noise(V((u * 4 + seed, v * 4, 2)))) - 0.06 * max(abs(u - 0.5), abs(v - 0.5)) * 2 + 0.02 * noise.noise(V((u * 14, v * 14, seed)))), 40, 40)
def cap(loc, sx, sy, h=0.07, rot=0.0):
    """soft pillow of fallen snow lying on top of a thing"""
    c, k = math.cos(rot), math.sin(rot); q = lambda u: 1 - abs(u) ** 5
    def f(u, v):
        a, b = (u - 0.5) * 2, (v - 0.5) * 2; x, y = a * math.sqrt(1 - b * b * 0.28) * sx * 0.56, b * math.sqrt(1 - a * a * 0.28) * sy * 0.56; n = noise.noise(V((x * 9 + loc[0], y * 9, loc[1]))); x, y = x * (1 + 0.10 * n), y * (1 + 0.10 * n)
        return (loc[0] + x * c - y * k, loc[1] + x * k + y * c, loc[2] - 0.05 + h * 1.5 * math.sqrt(max(0, q(a) * q(b))) * (1 + 0.35 * n))
    return K.sheet("cap", 1, 1, snowm(), f, 24, 24)
BALL = [(-1, 0), (-0.87, 0.5), (-0.5, 0.87), (0, 1), (0.5, 0.87), (0.87, 0.5), (1, 0)]
def s8():
    site(snow=True, burnt=True); K.world("kloofendal_43d_clear_puresky", 0.85, rot=-30); K.sun(-28, 32, 6.5, 0.55, "#fff0d8"); K.sc.view_settings.exposure = 0.55
    G = lambda x, y: bump(x, y, 0.13) * min(1, max(0.12, -y / 1.2)); q = lambda x, y, d=0.0: (x, y, G(x, y) - d)
    ph("cardboard_box_01", q(1.95, -2.55, 0.10), (0.18, 0.1, 0.6), size=0.40); cap((1.95, -2.55, G(1.95, -2.55) + 0.31), 0.44, 0.42, 0.08, 0.6); ph("wooden_crate_01", q(-0.75, -2.2, 0.12), (0.1, -0.2, 0.9), size=0.42); cap((-0.74, -2.2, G(-0.75, -2.2) + 0.32), 0.50, 0.44, 0.10, 0.9); C, g = D.press(); C.scale = (1.15,) * 3; C.location = q(0.92, -4.12, 0.05); C.rotation_euler = (0.15, -0.35, 0.9); cap((0.97, -4.09, G(0.92, -4.12) + 0.43), 0.22, 0.12, 0.05, 0.9); ph("old_tyre", q(3.0, -2.6, 0.15), (0.5, 0.2, 0), 0.9); ph("wooden_bucket_01", q(-0.30, -4.35, 0.06), (0.5, 0.6, 0.5), size=0.26)
    mound(1.9, -2.9, 0.5, 0.26, seed=1); mound(-0.8, -2.6, 0.5, 0.24, seed=2); mound(1.12, -4.38, 0.40, 0.20, seed=3); mound(0.45, -3.75, 0.55, 0.30, seed=4); mound(3.1, -2.9, 0.5, 0.25, seed=5); mound(-0.3, -4.5, 0.4, 0.16, seed=6)
    ph("dead_tree_trunk", (5.3, -1.6, -0.1), 0.5, 1.0) if False else None; tree((5.6, 1.6, -0.1), 4.6)
    rr = random.Random(3); fl = mat("flake", "#ffffff", 0.8, emit="#ffffff", estr=0.25); fk = []
    for i in range(150): o = revolve("fl", BALL, fl, n=10, axis="z"); r = rr.uniform(0.004, 0.009); o.scale = (r,) * 3; fk.append((o, rr.uniform(-1.6, 3.4), rr.uniform(-5.0, -0.8), rr.uniform(0, 3.2), rr.uniform(0.25, 0.5), rr.uniform(0, 6)))
    crumbs = [(revolve("cr", BALL, snowm(), n=10, axis="z"), rr.uniform(-0.15, 0.15), rr.uniform(0, 0.8), rr.uniform(0.006, 0.016), i % 2) for i in range(60)]
    balls = [revolve("ball", BALL, snowm(), n=16, axis="z") for _ in range(2)]; splat = [(revolve("sp", BALL, snowm(), n=10, axis="z"), i % 2, rr.uniform(-0.9, 0.9), rr.uniform(-0.7, 0.1), rr.uniform(-0.2, 1.3), rr.uniform(0.008, 0.024)) for i in range(44)]
    for o in balls: o.scale = (0.055,) * 3
    b1, b2 = Person("boy1", 0.10, -3.28, 1.26, z=-0.14, glow=0.16), Person("boy2", 1.02, -2.98, 1.18, z=-0.14, glow=0.16); P1, P2 = D.plate(), D.plate(); P1.scale = P2.scale = (1.5,) * 3; Bd = D.bundle(4); Bd.scale = (1.7,) * 3; loose = [D.note(s=i * 1.7, curl=1.8) for i in range(7)]
    for i, n in enumerate(loose): x, y = 0.45 + 0.42 * math.cos(i * 2.4) * (0.6 + 0.1 * i), -3.75 + 0.30 * math.sin(i * 2.4); n.scale = (1.5,) * 3; n.location = (x, y, 0.27 - 0.42 * ((x - 0.45) ** 2 + (y + 3.75) ** 2) ** 0.5 + 0.02); n.rotation_euler = (0.35 + 0.1 * i, 0.12 * math.sin(i), i * 0.9 - 1.0)
    def pose(t):
        z = ease(20.4, 23.95, t); K.camera((-0.75 + 0.18 * z, -6.35 + 0.35 * z, 0.92), (0.62, -3.2, 0.74), 50, 5.6, 3.3 - 0.3 * z); a, b = ease(21.9, 23.1, t), ease(22.3, 23.3, t); cz = K.cam.location; bpy.context.view_layer.update()
        def held(p0, p1, k): return V(p0).lerp(V(p1), k)
        p1 = held((0.18, -3.52, 0.12), (0.12, -3.44, 0.54), a); p2 = held((0.98, -3.25, 0.10), (0.88, -3.16, 0.49), b); yw = lambda p: math.atan2(cz.y - p.y, cz.x - p.x) + math.pi / 2; P1.location = p1; P1.rotation_euler = (math.radians(-6), 0.10 * math.sin(t * 5) * (1 - a) + 0.05, yw(p1)); P2.location = p2; P2.rotation_euler = (math.radians(-6), -0.06, yw(p2)); p3 = held((1.32, -3.2, 0.05), (1.33, -3.2, 0.86), b); Bd.location = p3; Bd.rotation_euler = (math.radians(72), 0.12, yw(p3))
        for o, x, y, zz, v, ph_ in fk: o.location = (x + 0.10 * math.sin(t * 0.9 + ph_), y, (zz - v * (t - 20)) % 3.2)
        for o, dx, dt, r, w in crumbs:
            p = (p1, p2)[w]; k = t - (22.2 + 0.3 * w) - dt
            if 0 < k < 0.5: o.location = p + V((dx, -0.03, -0.08 - 4.5 * k * k)); o.scale = (r,) * 3; o.hide_render = False
            else: o.hide_render = True
        # 20.4 to 21.6 s: a quick snowball each way, then both look down and grab the plates
        mix = lambda u, v, k: [u[0] + (v[0] - u[0]) * k, u[1] + (v[1] - u[1]) * k]; g1, g2 = ease(21.45, 21.85, t), ease(21.60, 21.98, t); B1, B2 = (V((0.47, -3.34, 1.08)), V((0.93, -3.06, 0.66))), (V((0.66, -3.04, 1.02)), V((0.22, -3.34, 0.62)))
        for o, (s0, s1), th, hit in ((balls[0], B1, 20.78, 21.04), (balls[1], B2, 21.20, 21.46)):
            k = (t - th) / (hit - th); o.hide_render = not (-3.0 < k < 1.0) or (o is balls[1] and t < 21.12); kk = min(1, max(0, k)); o.location = s0.lerp(s1, kk) + V((0, 0, 0.14 * 4 * kk * (1 - kk)))
        for o, w, vx, vy, vz, r in splat:
            k = t - (21.04, 21.46)[w]; o.hide_render = not 0 < k < 0.45; o.location = (B1, B2)[w][1] + V((vx * k, -0.10 + vy * k, vz * k - 4.5 * k * k)) if 0 < k < 0.45 else V((0, 0, -50)); o.scale = (r,) * 3
        wide = t > 22.6; w1, w2 = ease(20.74, 20.84, t), ease(21.16, 21.26, t); h1, h2 = ease(21.04, 21.10, t) * (1 - ease(21.35, 21.6, t)), ease(21.46, 21.52, t) * (1 - ease(21.6, 21.8, t))
        r1 = mix(b1.hand(B1[0]), b1.hand(V((0.52, -3.32, 0.80))), w1); l2 = mix(mix([-17, 40], b2.hand(B2[0]), ease(21.02, 21.14, t)), b2.hand(V((0.62, -3.02, 0.76))), w2)
        b1.pose(mood="shock" if wide else "laugh" if t < 21.7 else "smile", look=[0.5 * (1 - g1) + 0.15 * g1, 0.1 * (1 - g1) + 0.55 * g1 if a < 0.9 else 0.35], bob=br(t * 2) + 1.2 * abs(math.sin(t * 9)) * (1 - g1), lean=3 * (1 - a) * g1 + 3 * w1 * (1 - g1) - 5 * h2, l=mix([-19, 42], b1.hand(p1 + V((-0.20, 0.02, -0.03))), g1), r=mix(r1, b1.hand(p1 + V((0.20, 0.02, -0.03))), g1), er="up" if g1 < 0.5 else "down", lh="fist", rh="fist" if w1 < 0.5 or g1 > 0.5 else "open", blink=False)
        b2.pose(mood="shock" if t > 22.9 else "laugh" if t < 21.8 else "smile", look=[-0.5, 0.45 * g2], bob=br(t * 2, 0.5, 0.4) + 1.2 * abs(math.sin(t * 9 + 1)) * (1 - g2), lean=-3 * (1 - b) * g2 + 5 * h1 * (1 - g2) - 3 * w2 * (1 - g2), l=mix(l2, b2.hand(p2 + V((-0.02, 0.02, -0.08))), g2), r=mix([19, 42 + 26 * h1], b2.hand(p3 + V((0.0, 0.03, -0.05))), g2), el="up" if t > 21.02 and g2 < 0.5 else "down", lh="fist", rh="fist", blink=False)
    return pose
def tree(loc, h=5.0, seed=4):
    """bare winter tree: branching tapered tubes with snow on the thicker limbs"""
    m = pbr("bark_willow", 0.6); rs = random.Random(seed); sn = snowm()
    def grow(p, d, L, r, k):
        q = p + d * L; tube("br", p, q, r, m, n=8 if k > 1 else 5, r2=r * 0.72)
        if k > 2 and abs(d.z) < 0.85: tube("bs", p + V((0, 0, r * 0.75)), q + V((0, 0, r * 0.6)), r * 0.6, sn, n=6, r2=r * 0.42)
        if k == 0: return
        for _ in range(3 if k > 1 else 2): a = V((rs.uniform(-1, 1), rs.uniform(-1, 1), rs.uniform(-0.35, 0.8))); e = (d * 1.1 + a * 0.75).normalized(); grow(q, e, L * rs.uniform(0.66, 0.85), r * 0.66, k - 1)
    grow(V(loc), V((0.05, 0, 1)).normalized(), h * 0.30, h * 0.028, 5)
