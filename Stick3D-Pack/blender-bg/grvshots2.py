# Shots S3 .. S14 of the gravel-vs-concrete Short (S1 and S2 are in grvshots.py). Same interface: make(name) -> {t0,t1,fps,mode}, C.pose(t), keyed(t).
# usage: python grvshots2.py <ABS outdir> <shot> t [t ...]      env PCT SMP
import os, sys, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
import bpy
from mathutils import Vector, Matrix
import grvshots as G
from grvshots import C, shot, site, camkeys, camfn, cam_pose, fill, mover, put_train, face_trees, keys, ease, lerp, smooth, hop_stones, hop_pose, make, keyed, YH, YR
import grvworld as GW, grvtrain as GT, grvpeople as PP, grvprops as PR, jetscene as JS
from jet import V, mat, box, tube
SHOTS, BAL, FORM = G.SHOTS, GW.BAL, GW.FORM
def gz(x, y): return float(GW.ground(x, y))
def place_card(o, loc, rot_z=0.0):
    o.location = loc; o.rotation_euler = (0, 0, rot_z)
def card_at(o, loc, cam=None, turn=1.0): PP.face(o, loc, (cam or C.cam.location), turn)
def road(x0, x1, y, w=3.0, z=None, color="#6b6458"):
    m = GW.pbr("road", "brown_mud_03", 3.0, tint=color); z = gz(0, y) + 0.03 if z is None else z
    return box("road", ((x0 + x1) / 2, y, z - 0.03), (x1 - x0, w, 0.06), m)
def put_card_on(parent, o, loc, rot_z=0.0): o.parent = getattr(parent, 'o', parent); o.matrix_parent_inverse = Matrix.Identity(4); o.location = loc; o.rotation_euler = (0, 0, rot_z)
def day_fill():
    fill((-6.0, -6.0, 9.0), (6.0, 3.0, 0.5), 300, 14.0, (0.92, 0.95, 1.0), "skyfill")

# ================================================================ S3: the engineer waves the mixer truck away and tips a barrow of granite between the ties
@shot("S3", 3.50, 9.60, "full", 15, "day")
def build_S3():
    camkeys([(3.5, (0.2, -1.1, 1.25), (5.5, 3.3, 1.0), 40), (9.6, (1.6, -1.1, 1.2), (5.9, 2.9, 0.95), 44)], fst=None)
    sm = site(-30.0, 90.0, [3.5, 5.0, 6.5, 8.0, 9.6]); day_fill()
    road(-30.0, 90.0, 9.4, 3.6)
    tr = PR.mixer_truck(); mover(tr); bpy.context.view_layer.update()
    drv = PP.card(14, h=1.55, glow=0.25, anim=True, cut=0.36); put_card_on(tr, drv, (3.55, -1.33, 1.45))
    meshes = C.stone_meshes; br = PR.wheelbarrow(); mover(br); stones = PR.load_stones(br, meshes, 70)
    for o in stones: mover(o)
    eng = PP.card(0, h=1.72, glow=0.3, anim=True); mover(eng)
    ya, xb, yb = -1.19, 6.0, 2.25                                   # barrow heading (front toward the camera and a little to +x), wheel contact
    c, s = math.cos(ya), math.sin(ya); R2 = lambda v: (v[0] * c - v[1] * s, v[0] * s + v[1] * c)
    zb = -0.17; rnd = random.Random(9)
    tilt = lambda t: 0.0 if t < 6.6 else (0.46 * smooth((t - 6.6) / 2.0) if t < 8.9 else 0.46 * (1 - smooth((t - 8.9) / 0.65)))
    thr = [rnd.uniform(0.05, 0.43) for _ in stones]
    def t_rel(th):
        t = 6.6
        while t < 8.9 and tilt(t) < th: t += 0.01
        return t
    rel = [t_rel(h) for h in thr]
    lipx, lipy = R2((0.5, 0.0)); lipx += xb; lipy += yb
    tgt = []
    for i in range(len(stones)):
        ox, oy = R2((rnd.uniform(0.15, 0.55), rnd.uniform(-0.28, 0.28))); x = lipx + ox; y = lipy + oy
        x = 6.0 + 0.6 * round((x - 6.0) / 0.6) + rnd.uniform(-0.09, 0.09); y = min(2.85, max(1.7, y)); tgt.append((x, y, BAL + rnd.uniform(0.0, 0.05)))
    Mh = br.matrix_world if False else None
    th_m = 0.30; Mm = Matrix.Translation((xb, yb, zb)) @ Matrix.Rotation(ya, 4, "Z") @ Matrix.Translation((0, 0, 0.2)) @ Matrix.Rotation(th_m, 4, "Y"); hm = Mm @ Vector((-1.5, 0, 0.26)); xe0 = hm.x; ye0 = hm.y + 0.12
    card_of = lambda t: 0 if t < 4.2 else 1 if t < 5.85 else 2 if t < 6.6 else 3 if t < 7.3 else 4 if t < 8.0 else 5 if t < 8.85 else 4 if t < 9.1 else 3 if t < 9.3 else 2
    def pose(t):
        cam_pose(t); PP.frame(t)
        th = tilt(t)
        br.location = (xb, yb, zb); br.rotation_euler = (0, 0, ya); br.tilt.rotation_euler = (0, th, 0); bpy.context.view_layer.update()
        Mt = br.matrix_world @ Matrix.Translation((0, 0, 0.2)) @ Matrix.Rotation(th, 4, "Y")
        for o, th_i, tr_i, tg in zip(stones, thr, rel, tgt):
            p0 = Vector(o["p0"])
            if t < tr_i: o.location = Mt @ p0; o.rotation_euler = (0, th, o["rz"] + ya)
            else:
                Mr = br.matrix_world @ Matrix.Translation((0, 0, 0.2)) @ Matrix.Rotation(tilt(tr_i), 4, "Y"); a = Mr @ p0; u = min(1.0, (t - tr_i) / 0.42)
                o.location = (lerp(a.x, tg[0], u), lerp(a.y, tg[1], u), lerp(a.z, tg[2], u * u)); o.rotation_euler = (u * 2.2, u * 1.6, o["rz"] + u * 3.0)
        eng["i"] = card_of(t); PP.frame(t); card_at(eng, (xe0, ye0, BAL))
        # truck: idles with the drum turning, drives off (toward +x) after the wave
        x0 = 9.0; dx = 0.0 if t < 5.4 else 0.9 * 1.8 * (t - 5.4) ** 2
        tr.location = (x0 + dx, 9.4, gz(x0, 9.4) + 0.0); tr.rotation_euler = (0, 0, 0); tr.drum.rotation_euler = (2.4 * t, 0, 0)
        face_trees()
    C.pose = pose

# ================================================================ S4: the rival leans out of the silver express cab window, laughing and pointing (held camera)
@shot("S4", 9.60, 13.90, "plate", 30, "day")
def build_S4():
    camkeys([(9.6, (19.8, -6.6, 2.3), (16.4, -3.7, 2.95), 34), (13.9, (19.8, -6.6, 2.3), (16.4, -3.7, 2.95), 34)], fst=2.8, focus_k=1.0)
    C.focus = lambda t: 4.4
    sm = site(-30.0, 90.0, [9.6]); day_fill()
    sil = GT.train("silver", 2, "r", False, False, 0.0); put_train(sil, 17.6, YR); hide_window_glass(sil[0][0], 6.0); hero = GT.train("green", 2, "h", False, False, 0.0); put_train(hero, 36.0, YH)
    riv = PP.card(8, h=1.5, glow=0.3, anim=True, cut=0.62); wx = 17.6 - 7.6 + 6.0; wy = YR - 1.456
    box("sill", (wx, wy - 0.12, 2.23), (1.15, 0.3, 0.1), mat("sillm", "#9ea3aa", 0.3, 0.9), bevel=0.02)
    def pose(t):
        cam_pose(t); PP.frame(t); riv.location = (wx, wy - 0.16, 3.22 - 1.5); riv.rotation_euler = (0, 0, 0); face_trees()
    C.pose = pose

# ================================================================ helpers for the storm shots
import spray as SP
def lightning(ts, amp=1.0):
    """flash strength at t (0 = none): short, hard pulses at the times in ts"""
    return lambda t: amp * sum(math.exp(-((t - a) / 0.045) ** 2) + 0.5 * math.exp(-((t - a - 0.13) / 0.05) ** 2) for a in ts)
def flash_apply(f, moon0=None, world0=None):
    moon0 = moon0 if moon0 is not None else float(os.environ.get("MOON", "1.2")); world0 = world0 if world0 is not None else float(os.environ.get("WS", "0.9"))
    C.moon.data.energy = moon0 * (1 + 5 * f); C.bg.inputs["Strength"].default_value = world0 * (1 + 2.2 * f)
def hide_window_glass(loco, x_loc, sy=-1):
    for o in loco.parts:
        if o.name.startswith("cabwg") and abs(o.location.x - x_loc) < 0.1 and o.location.y * sy > 0: o.hide_render = True
def cab_card(loco, i, x_loc, dx=0.0, sy=-1, h=1.5, cut=0.62, behind=0.0):
    o = PP.card(i, h=h, glow=0.3, anim=True, cut=cut); put_card_on(loco.root, o, (x_loc + dx, sy * (1.456 + 0.16 + behind), 3.22 - h), 0.0 if sy < 0 else math.pi); return o

# ================================================================ S5: night thunderstorm, drone view, both trains side by side, lightning
@shot("S5", 13.90, 17.40, "full", 15, "storm")
def build_S5():
    v = 29.0; xn = lambda t: 60.0 + v * (t - 13.9); ts = [13.9, 14.7, 15.5, 16.3, 17.4]
    off = lambda t: tuple(lerp(a, b, (t - 13.9) / 3.5) for a, b in zip((24.0, -11.5, 8.0), (12.0, -7.0, 4.0)))
    camfn(lambda t: ((xn(t) + off(t)[0], off(t)[1], off(t)[2]), (xn(t) - 6.0, 0.0, 1.4), lerp(30, 36, (t - 13.9) / 3.5)), fst=None)
    sm = site(40.0, 230.0, ts); fill((100.0, -20.0, 12.0), (100.0, 0.0, 0.5), 200, 10.0, (0.7, 0.8, 1.0))
    g = GT.train("green", 3, "h", True, True, 1.0); s_ = GT.train("silver", 3, "r", True, True, 1.0); [mover(c.root) for c, d in g + s_]
    fl = lightning([15.57, 16.25])
    def pose(t):
        cam_pose(t); put_train(g, xn(t), YH); put_train(s_, xn(t), YR); flash_apply(fl(t)); face_trees()
    C.pose = pose

# ================================================================ S6: side tracking, the express pulls ahead, crew smirking behind the cab window ("65 MPH")
@shot("S6", 17.40, 21.00, "full", 15, "storm")
def build_S6():
    v = 29.0; xg = lambda t: 60.0 + v * (t - 17.4); gap = lambda t: 24.0 * smooth((t - 17.76) / 3.0); xe = lambda t: xg(t) + gap(t); ts = [17.4, 18.2, 19.0, 19.8, 20.6, 21.0]
    camfn(lambda t: ((xe(t) + 4.0, -7.0, 6.2), (xe(t) - 5.0, -0.8, 2.2), 30), fst=None)
    sm = site(40.0, 200.0, ts); fill((xg(19.0), -14.0, 9.0), (xg(19.0), -3.0, 1.0), 140, 8.0, (0.7, 0.8, 1.0))
    g = GT.train("green", 3, "h", True, True, 1.0); s_ = GT.train("silver", 3, "r", True, True, 1.0); [mover(c.root) for c, d in g + s_]
    hide_window_glass(s_[0][0], 6.0); c1 = cab_card(s_[0][0], 12, 6.0, -0.25, behind=0.0); c2 = cab_card(s_[0][0], 13, 6.0, 0.3, behind=0.0, h=1.45)
    fl = lightning([19.4])
    def pose(t):
        cam_pose(t); PP.frame(t); put_train(g, xg(t), YH); put_train(s_, xe(t), YR); flash_apply(fl(t)); face_trees()
    C.pose = pose

# ================================================================ S7: low close-up, wheels hammer the concrete line, the rail shakes ("85 MPH")
@shot("S7", 21.00, 24.20, "full", 20, "storm")
def build_S7():
    v = 38.0; xc = 100.0; xe = lambda t: xc - 52.0 + v * (t - 21.0); ts = [21.0, 21.8, 22.6, 23.4, 24.2]
    camfn(lambda t: ((xc, -5.3, 0.55), (xc + 0.6, -2.5, 0.35), 28), fst=2.8); C.focus = lambda t: 3.0
    sm = site(40.0, 200.0, ts); fill((xc - 4.0, -9.0, 4.0), (xc + 6.0, -2.5, 0.3), 60, 4.0, (0.7, 0.8, 1.0))
    s_ = GT.train("silver", 3, "r", True, True, 1.0); [mover(c.root) for c, d in s_]
    shak = [o for o in (bpy.data.objects.get("R_r-1"), bpy.data.objects.get("R_r1")) if o] + [o for o in bpy.data.objects if o.name.startswith(("slab_slp", "slab_clips"))]
    for o in shak: o["z0"] = o.location.z; mover(o)
    dust = SP.Puffs("dst", 36, "#8f9298"); rnd = random.Random(3); dseed = [(xc - 6 + 14 * rnd.random(), -4.0 + 2.0 * rnd.random(), rnd.random()) for _ in range(36)]
    fl = lightning([22.9])
    def pose(t):
        cam_pose(t); put_train(s_, xe(t), YR); k = math.exp(-abs(xe(t) - 12.0 - xc) / 32.0)
        for o in shak: o.location.z = o["z0"] + 0.012 * k * math.sin(2 * math.pi * 9.0 * t + o.location.x) * (1 if o.name.startswith("R_") else 0.5)
        parts = []
        for (x, y, r_) in dseed:
            age = (t * 0.9 + r_) % 1.0; parts.append(((x, y, -0.1 + 0.9 * age), 0.35 + 0.9 * age, 0.5 * k * (1 - age) ** 1.3, r_ * 6.28))
        dust.show(parts, C.cam.location); flash_apply(fl(t)); face_trees()
    C.pose = pose


# ================================================================ small builders used below
def tail_lights(car, hexcol="#ff2a1c"):
    m = mat("tail" + hexcol, hexcol, 0.3, emit=hexcol, estr=60.0)
    for sy in (-1, 1): o = tube("tail", V((-10.35, sy * 0.9, 1.6)), V((-10.45, sy * 0.9, 1.6)), 0.22, m, n=16); o.parent = car.root; o.matrix_parent_inverse = Matrix.Identity(4)
def water_sheet(x0, x1, y0, y1, z, color="#4a3d2e", rough=0.05, alpha=0.8, name="water"):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); N = nt.nodes.new; out = N("ShaderNodeOutputMaterial"); b = N("ShaderNodeBsdfPrincipled"); tr = N("ShaderNodeBsdfTransparent"); mx = N("ShaderNodeMixShader")
    b.inputs["Base Color"].default_value = J_lin(color); b.inputs["Roughness"].default_value = rough; b.inputs["Specular IOR Level"].default_value = 1.0
    tc = N("ShaderNodeTexCoord"); nz = N("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 1.4; nz.inputs["Detail"].default_value = 5; bm = N("ShaderNodeBump"); bm.inputs["Strength"].default_value = 0.05
    nt.links.new(tc.outputs["Object"], nz.inputs["Vector"]); nt.links.new(nz.outputs["Fac"], bm.inputs["Height"]); nt.links.new(bm.outputs[0], b.inputs["Normal"])
    mx.inputs[0].default_value = alpha; nt.links.new(tr.outputs[0], mx.inputs[1]); nt.links.new(b.outputs[0], mx.inputs[2]); nt.links.new(mx.outputs[0], out.inputs["Surface"])
    me = bpy.data.meshes.new(name); me.from_pydata([(0, 0, 0), (1, 0, 0), (1, 1, 0), (0, 1, 0)], [], [(0, 1, 2, 3)]); me.materials.append(m); o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o)
    o.location = (x0, y0, z); o.scale = (x1 - x0, y1 - y0, 1.0); return o
from jet import lin as J_lin
def concrete_chips(n=14, seed=4):
    me = C.stone_meshes[0].copy(); me.materials.clear(); me.materials.append(GW.conc("#b2b3b2", 3.0)); rnd = random.Random(seed); out = []
    for i in range(n):
        o = bpy.data.objects.new("chip", me); bpy.context.scene.collection.objects.link(o); o.scale = [rnd.uniform(0.006, 0.014)] * 3; out.append(o)
    return out
def jagged(p0, p1, n, amp, seed):
    rnd = random.Random(seed); pts = []
    for i in range(n + 1):
        k = i / n; x = lerp(p0[0], p1[0], k); y = lerp(p0[1], p1[1], k) + (rnd.uniform(-amp, amp) if 0 < i < n else 0.0); pts.append((x, y))
    return pts

# ================================================================ S8: macro, the concrete sleeper takes the hammering and cracks (the crack lands at 27.99)
@shot("S8", 24.20, 28.80, "full", 15, "storm")
def build_S8():
    xm = 35.3; hits = [24.75, 25.35, 25.95, 26.55, 27.15, 27.75, 27.99, 28.3]
    camfn(lambda t: ((xm + 0.10, -3.95, 0.24), (xm, -3.0, -0.12), 38), fst=3.2); C.focus = lambda t: 1.05
    sm = site(-30.0, 90.0, [24.2]); fill((xm + 0.8, -4.6, 1.0), (xm, -3.0, -0.12), 25, 1.2, (0.7, 0.8, 1.0)); fill((xm - 1.2, -3.2, 0.9), (xm, -3.0, -0.14), 6, 0.6, (1.0, 0.75, 0.5), "warm")
    topz = lambda x: -0.158 if abs(x - xm) < 0.13 else -0.188; ym = -3.30; dk = mat("crack", "#050505", 0.8)
    segs = []
    for pts, r0, order0 in ((jagged((xm - 0.135, ym), (xm + 0.135, ym + 0.02), 12, 0.008, 3), 0.0048, 0.0), (jagged((xm - 0.02, ym), (xm - 0.10, ym + 0.22), 6, 0.007, 5), 0.003, 0.18), (jagged((xm + 0.04, ym), (xm + 0.11, ym - 0.16), 5, 0.006, 6), 0.003, 0.22), (jagged((xm - 0.1, ym + 0.003), (xm - 0.13, ym - 0.09), 4, 0.005, 8), 0.0025, 0.5)):
        for a, b in zip(pts, pts[1:]):
            o = tube("crackseg", V((a[0], a[1], topz(a[0]) + 0.0015)), V((b[0], b[1], topz(b[0]) + 0.0015)), r0, dk, n=5); o.hide_render = True
            mid = (a[0] + b[0]) / 2 - xm; segs.append((o, abs(mid) / 0.14 * 0.7 + order0 * 0.5 + (abs(a[1] - ym) * 0.8)))
    rail = bpy.data.objects.get("R_r-1"); clips = [o for o in bpy.data.objects if o.name.startswith("slab_clips")]; shak = [o for o in [rail] + clips if o]
    for o in shak: o["z0"] = o.location.z; mover(o)
    chips = concrete_chips(); [mover(o) for o in chips]; rnd = random.Random(2); cinfo = [(xm + rnd.uniform(-0.3, 0.3), ym + rnd.uniform(-0.04, 0.12), rnd.uniform(-0.5, 0.5), rnd.uniform(0.4, 0.9), rnd.uniform(0.6, 1.6), rnd.uniform(0, 0.25)) for _ in chips]
    dust = SP.Puffs("cdust", 30, "#9a9b9c"); sp = PR.Sparks(60); [mover(o) for o in sp.objs]; srn = random.Random(7)
    def pose(t):
        cam_pose(t); dip = sum(0.007 * math.exp(-((t - h) / 0.05) ** 2) for h in hits) + 0.0018 * math.sin(2 * math.pi * 13.0 * t)
        for o in shak: o.location.z = o["z0"] - dip
        p = smooth((t - 27.55) / 0.85) if t > 27.55 else 0.0
        if t >= 27.99: p = max(p, 0.55 + 0.45 * smooth((t - 27.99) / 0.5))
        for o, th in segs: o.hide_render = p < th
        for o, (cx, cy, vx, vz, vy, d) in zip(chips, cinfo):
            tau = t - 27.99 - d
            if tau < 0: o.hide_render = True; continue
            o.hide_render = False; zz = max(-0.188, -0.158 + vz * tau * 0.8 - 4.9 * tau * tau); o.location = (cx + vx * tau * 0.4, cy + 0.25 * vy * min(tau, 0.3), zz); o.rotation_euler = (tau * 7, tau * 5, tau * 3)
        parts = []
        for i in range(30):
            r_ = random.Random(100 + i); tau = t - 27.99 - r_.uniform(0, 0.4); age = tau / 1.6
            if tau < 0 or age > 1: parts.append(((0, 0, -9), 1, 0, 0)); continue
            parts.append(((xm + r_.uniform(-0.3, 0.3), ym + r_.uniform(-0.1, 0.15) - 0.05 * age, -0.15 + 0.25 * age * r_.uniform(0.5, 1.2)), 0.08 + 0.3 * age, 0.55 * (1 - age) ** 1.2, r_.random() * 6.28))
        dust.show(parts, C.cam.location); sps = []
        for h in hits:
            for i in range(9):
                r_ = random.Random(int(h * 100) * 31 + i); tau = t - h
                if 0 < tau < 0.28: v0 = V((r_.uniform(-1.2, 1.2), r_.uniform(-1.4, -0.3), r_.uniform(0.4, 1.4))); pos = V((xm + r_.uniform(-0.08, 0.08), -3.0, -0.1)) + v0 * tau + V((0, 0, -4.9 * tau * tau)); sps.append((pos, v0 + V((0, 0, -9.8 * tau)), 0.022, 1.0 - tau / 0.28))
        sp.show(sps); face_trees()
    C.pose = pose

# ================================================================ S9a: heavy rain, the ground under the concrete line swells into mud and floods; the express thunders in (100 MPH)
@shot("S9a", 28.80, 32.00, "full", 15, "storm")
def build_S9a():
    xm = 80.0; xn = lambda t: xm - 170.0 + 48.0 * (t - 28.8)
    camfn(lambda t: ((xm + 14.0, -6.4, 0.55), (xm - 30.0, -3.0, 0.45), 26), fst=None)
    sm = site(0.0, 220.0, [28.8, 30.4, 32.0]); fill((xm + 8.0, -8.0, 3.0), (xm - 8.0, -3.0, 0.2), 90, 6.0, (0.7, 0.8, 1.0))
    s_ = GT.train("silver", 3, "r", True, True, 1.2); [mover(c.root) for c, d in s_]
    flood = water_sheet(xm - 45.0, xm + 25.0, -14.0, -3.95, -1.0, "#4b3d2b", 0.06, 0.88, "flood")
    film = water_sheet(xm - 30.0, xm + 25.0, -3.88, -0.62, -0.185, "#2a2e33", 0.04, 0.55, "film")
    rnd = random.Random(12); mounds = []
    for i in range(7):
        o = bpy.data.objects.new("mound", None); bm = bpy.data.meshes.new("mound"); import bmesh; b = bmesh.new(); bmesh.ops.create_uvsphere(b, u_segments=20, v_segments=12, radius=1.0); b.to_mesh(bm); b.free()
        for pl in bm.polygons: pl.use_smooth = True
        bm.materials.append(GW.pbr("mud", "brown_mud_03", 1.5, tint="#5b4b3a", rough=0.5, wet=1.0)); o = bpy.data.objects.new("mound", bm); bpy.context.scene.collection.objects.link(o)
        o["p"] = (xm + rnd.uniform(-14, 8), rnd.uniform(-5.3, -4.3), rnd.uniform(1.2, 2.2), rnd.uniform(0.45, 0.85), rnd.uniform(-0.3, 0.2)); mounds.append(o)
    def pose(t):
        cam_pose(t); put_train(s_, xn(t), YR)
        flood.location.z = lerp(-1.02, -0.66, smooth((t - 29.3) / 2.6)); k = smooth((t - 29.4) / 2.4)
        for o in mounds: x, y, rx, h, _ = o["p"]; o.location = (x, y, -0.98 + 0.0 * k); o.scale = (rx * 1.4, rx * 1.0, h * k + 0.001)
        face_trees()
    C.pose = pose

# ================================================================ S9b: inside the rival's cab, he slams the brake lever (32.38); sparks light the cab at the screech (33.04)
@shot("S9b", 32.00, 33.50, "full", 15, "storm")
def build_S9b():
    cab = PR.cab_room("#5e2327", "rcab"); cab.location = (0, 0, 0); camfn(lambda t: ((0.0, -2.45, 1.45), (0.0, 0.25, 1.3), 52), fst=3.5); C.focus = lambda t: 2.7
    riv = PP.card(10, h=1.72, glow=0.32, anim=True); riv.location = (0.0, 0.25, 0.0); mover(riv); mover(cab.lever)
    ob = bpy.data.objects
    warm = fill((0.0, -0.6, 2.2), (0.0, 0.2, 1.2), 70, 1.2, (1.0, 0.82, 0.55), "cablamp"); spark = fill((0.0, 0.9, 0.5), (0.0, 0.1, 1.2), 0, 1.0, (1.0, 0.6, 0.25), "sparklight")
    fill((-1.3, -1.8, 1.8), (0.0, 0.2, 1.3), 30, 1.5, (0.6, 0.75, 1.0), "coolkey")
    def pose(t):
        cam_pose(t); riv["i"] = 10 if t < 32.38 else 11; PP.frame(t); riv.location = (0.0, 0.25, 0.0); ang = -0.05 - 0.75 * smooth((t - 32.33) / 0.12)
        cab.lever.rotation_euler = (ang, 0, 0); cab.lever.location = (-0.3, -0.5, 1.26)
        fl = 0.0 if t < 33.0 else (0.6 + 0.4 * math.sin(t * 80.0)) * min(1.0, (t - 33.0) / 0.1)
        spark.data.energy = 350 * fl
    C.pose = pose

# ================================================================ the see-through track section (S10, S11a)
def xray_stage(train_kind="green", ncoach=3):
    """front face y = -1.3, rail top z = 0; stones in a jittered grid under the ties, soil with a drain pipe below, dark wall behind"""
    meshes = GW.stone_protos(); C.stone_meshes = meshes
    GW.rails(0.0, -3.4, 3.4, "X", 0.0); wt, xs = GW.wood_ties(0.0, -3.4, 3.4, name="xties")
    bed = PR.StoneBed(meshes, ((-3.3, 3.3), (-1.30, 0.20), (-1.05, -0.28)), step=0.075, seed=3, size=(0.03, 0.045)); C.bed = bed
    soil = GW.pbr("soilx", "brown_mud_03", 1.6, tint="#3d342b", rough=1.0)
    box("soil", (0, -0.55, -1.65), (6.8, 1.6, 1.15), soil); box("wall", (0, 0.40, -0.5), (7.0, 0.1, 3.2), mat("wallx", "#0b1014", 0.8))
    cm = GW.conc("#8a8d90", 1.2); tube("pipe", V((-3.4, -1.18, -1.7)), V((3.4, -1.18, -1.7)), 0.22, cm, n=24)
    for x in np.arange(-3.0, 3.1, 0.4): box("slit", (x, -1.4, -1.5), (0.12, 0.05, 0.05), mat("slit", "#050607", 0.9))
    return xs
def wheel_xs(cars): return [v.root.location.x + xx for v, d in cars for (w, xx) in v.wheels]

@shot("S10", 33.50, 38.80, "full", 15, "stage")
def build_S10():
    xs = xray_stage(); camfn(lambda t: ((0.0, -4.5, 0.0), (0.0, 0.0, 0.0), 40), fst=None)
    fill((-3.0, -6.0, 3.0), (0.0, -1.3, -0.6), 500, 4.0, (0.95, 0.97, 1.0), "key"); fill((3.5, -4.0, -2.0), (0.0, -1.3, -0.8), 180, 3.0, (0.55, 0.75, 1.0), "rimx"); fill((-1.5, -3.4, 0.5), (0.0, -0.7, 0.5), 260, 2.2, (0.92, 0.96, 1.0), "wheelfill")
    cars = GT.train("green", 3, "x", False, False, 0.0); [mover(c.root) for c, d in cars]; xn = lambda t: -4.0 + 6.0 * (t - 33.5)
    drops = PR.Sparks(110, "#8fd2ff", 7.0); [mover(o) for o in drops.objs]; jet = PR.Sparks(40, "#8fd2ff", 7.0); [mover(o) for o in jet.objs]
    bed = C.bed; bx = bed.base[:, 0]; N = len(bed.base); rr = np.random.default_rng(5); jit = rr.normal(0, 1, (N, 3)).astype(np.float32)
    rain_x = [(random.Random(i).uniform(-2.8, 2.8), random.Random(i + 400).uniform(-1.2, 0.1), random.Random(i + 800).random()) for i in range(110)]
    def pose(t):
        cam_pose(t); put_train(cars, xn(t), 0.0); wx = wheel_xs(cars); dpos = np.zeros((N, 3), np.float32); drot = np.zeros((N, 3), np.float32)
        for w in wx:
            g = np.exp(-(((bx - w) / 0.55) ** 2)).astype(np.float32); dpos[:, 2] -= 0.011 * g; dpos[:, 0] += 0.006 * g * jit[:, 0]; dpos[:, 1] += 0.004 * g * jit[:, 1]; drot += (0.08 * g)[:, None] * jit
            pass_ = 1.0 / (1.0 + np.exp(-(w - bx) * 3.0)); dpos[:, 0] += 0.004 * pass_ * jit[:, 2]
        bed.set(dpos, drot); ps = []
        for (x, y, ph) in rain_x:
            u = (t * 0.55 + ph) % 1.0; z = -0.28 - 1.15 * u
            if z > -1.0: ps.append((V((x, -1.31, z)), V((0, 0, -1)), 0.16, 1.0 - 0.3 * u))
        drops.show(ps); js = []
        for i in range(40):
            u = (t * 1.3 + i * 0.137) % 1.0; js.append((V((3.4 + 0.9 * u, -1.18, -1.7 - 1.3 * u * u)), V((1.0, 0, -2.6 * u)), 0.12, 1.0 - u))
        jet.show(js)
    C.pose = pose

@shot("S11a", 38.80, 42.50, "full", 15, "stage")
def build_S11a():
    xs = xray_stage(); camfn(lambda t: ((0.05, -3.4, -0.3), (0.05, 0.0, -0.3), 34), fst=None)
    fill((-2.0, -4.0, 2.5), (0.0, -1.3, -0.5), 420, 3.0, (0.95, 0.97, 1.0), "key"); fill((2.5, -3.0, -1.0), (0.0, -1.3, -0.8), 150, 2.0, (0.55, 0.75, 1.0), "rimx")
    cars = GT.train("green", 3, "x", False, False, 0.0); GT.train_at(cars, 3.2 + 7.6, 0.0)
    keep = ("wheel", "hub", "axle", "bframe", "bsole", "axlebox", "bbox"); loco = cars[0][0]
    for v, d in cars:
        for o in v.parts:
            if not o.name.startswith(keep): o.hide_render = True
    for v, d in cars[1:]: v.root.location.x -= 200.0
    mover(loco.root); bed = C.bed; N = len(bed.base); rr = np.random.default_rng(9); jit = rr.normal(0, 1, (N, 3)).astype(np.float32); bx = bed.base[:, 0]
    paths = []
    for k in (-0.9, -0.55, -0.25, 0.0, 0.25, 0.55, 0.9):
        paths.append([V((0.0, -1.33, -0.02)), V((0.12 * k, -1.33, -0.36)), V((0.34 * k, -1.33, -0.62)), V((0.58 * k, -1.33, -0.86)), V((0.82 * k, -1.33, -1.06))])
    fl, fm = PR.glow_lines(paths, "#ffb02e", 0.0, 0.008)
    def pose(t):
        cam_pose(t); dip = 0.006 * (0.5 + 0.5 * math.sin(2 * math.pi * 0.9 * t)); loco.root.location = (loco.root.location.x, 0.0, -dip)
        p = smooth((t - 39.5) / 2.3); loose = (1 - p); near = np.exp(-((bx / 0.9) ** 2)).astype(np.float32)
        dpos = (jit * np.array([0.018, 0.010, 0.012], np.float32)) * (loose * (0.3 + near))[:, None]; drot = jit * 0.35 * loose
        dpos[:, 2] -= 0.008 * near * (0.5 + 0.5 * math.sin(2 * math.pi * 0.9 * t)) * p
        bed.set(dpos, drot); fm.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = 9.0 * smooth((t - 40.2) / 1.0) * (0.75 + 0.25 * math.sin(7 * t))
    C.pose = pose

# ================================================================ S11b: the crew with the yellow tamping machine lifts the rail back level (dawn)
@shot("S11b", 42.50, 44.20, "full", 15, "dawn")
def build_S11b():
    xt = 30.0
    camfn(lambda t: ((xt - 5.6, -3.6, 1.35), (xt - 0.3, 1.2, 0.7), 28), fst=None)
    sm = site(-30.0, 100.0, [42.5, 44.2]); fill((xt - 8, -6, 6), (xt, 2.3, 0.5), 150, 8.0, (1.0, 0.85, 0.7), "sunfill")
    tp = PR.tamper(); tp.root.location = (xt, YH, 0.0); mover(tp.root); wk = PP.card(15, h=1.72, glow=0.25, anim=True); mover(wk)
    wkx, wky = xt - 2.0, 0.05
    dust = SP.Puffs("tdust", 40, "#b9ad98"); rnd = random.Random(8); tines = tp.tines
    for o in tines: o["z0"] = o.location.z
    def pose(t):
        cam_pose(t); PP.frame(t); lowm = 0.5 + 0.5 * math.sin(2 * math.pi * 1.6 * t); dz = -0.30 * lowm
        for o in tines: o.location.z = o["z0"] + dz
        card_at(wk, (wkx, wky, BAL)); parts = []
        for i in range(40):
            r_ = random.Random(i); age = ((t * 0.8) + r_.random()) % 1.0; sx = (-1 if i % 2 else 1) * 0.34; sy = (1 if i % 4 < 2 else -1) * 0.72
            parts.append(((xt + sx * r_.uniform(0.6, 1.4) + r_.uniform(-0.3, 0.3), YH + sy + r_.uniform(-0.3, 0.3), -0.2 + 1.6 * age), 0.25 + 0.9 * age, 0.35 * (1 - age) ** 1.4, r_.random() * 6.28))
        dust.show(parts, C.cam.location); face_trees()
    C.pose = pose

# ================================================================ S12: night rain, the silver express stands stopped; the rival shouts into the radio; red tail lights shrink ahead
@shot("S12", 44.20, 48.10, "full", 15, "storm")
def build_S12():
    xs_ = 40.0; xw = xs_ + 6.0; xg = lambda t: 150.0 + 32.0 * (t - 44.2)
    def cam12(t):
        u = smooth((t - 47.2) / 0.8); a = (V((xw - 3.0, -8.2, 2.7)), V((xw, -3.87, 2.75)), 52.0); b = (V((xw - 7.0, -7.5, 2.4)), V((xw + 30.0, -1.0, 2.2)), 30.0)
        return tuple(a[i].lerp(b[i], u) for i in (0, 1)) + (lerp(a[2], b[2], u),)
    camfn(cam12, fst=2.8); C.focus = lambda t: lerp(5.2, 14.0, smooth((t - 47.2) / 0.8))
    sm = site(0.0, 260.0, [44.2, 46.0, 48.1]); fill((xw - 3.0, -8.0, 5.0), (xw, -3.7, 2.8), 220, 3.0, (1.0, 0.82, 0.6), "cabglow")
    s_ = GT.train("silver", 2, "r", True, True, 1.0); put_train(s_, xs_ + 7.6 - 0.0, YR); hide_window_glass(s_[0][0], 6.0)
    riv = cab_card(s_[0][0], 9, 6.0, 0.0, h=1.5); g = GT.train("green", 3, "h", True, True, 1.0); [mover(c.root) for c, d in g]; tail_lights(g[-1][0]); fl = lightning([45.6, 47.0])
    def pose(t):
        cam_pose(t); PP.frame(t); put_train(g, xg(t), YH); flash_apply(fl(t)); face_trees()
    C.pose = pose

# ================================================================ S13: inside the green cab, rain on the window, the engineer grins into the radio (held camera)
@shot("S13", 48.10, 53.70, "plate", 30, "storm")
def build_S13():
    cab = PR.cab_room("#1d4a36", "gcab", lever=False); camfn(lambda t: ((0.0, -2.45, 1.45), (0.0, 0.25, 1.3), 52), fst=3.5); C.focus = lambda t: 2.7
    eng = PP.card(6, h=1.72, glow=0.32, anim=True); eng.location = (0.0, 0.25, 0.0)
    fill((0.0, -0.6, 2.2), (0.0, 0.2, 1.2), 75, 1.2, (1.0, 0.82, 0.55), "cablamp"); fill((-1.3, -1.8, 1.8), (0.0, 0.2, 1.3), 30, 1.5, (0.6, 0.75, 1.0), "coolkey")
    hs = box("handset", (0.0, -0.62, 1.31), (0.16, 0.05, 0.05), mat("hsblack", "#0d0e10", 0.5), bevel=0.01); T_ = tube("hscord", V((0.0, -0.62, 1.3)), V((0.6, -0.62, 1.27)), 0.008, mat("hsblack", "#0d0e10", 0.5), n=6)
    def pose(t):
        cam_pose(t); eng["i"] = 6 if t < 49.73 else 7; PP.frame(t); eng.location = (0.0, 0.25, 0.0)
    C.pose = pose

# ================================================================ S14: the green train crosses a bridge toward the sunrise (WHAT WOULD YOU BUILD IT ON?)
@shot("S14", 53.70, 57.50, "full", 15, "dawn")
def build_S14():
    xc = 120.0; xa, xb = xc - 42.0, xc + 42.0; xn = lambda t: xc - 38.0 + 18.0 * (t - 53.7)
    camfn(lambda t: ((xn(t) - 36.0, -30.0 + 1.0 * (t - 53.7), 7.5 - 0.4 * (t - 53.7)), (xn(t) - 12.0, YH, 0.8), 34), fst=None)
    sm = site(xc - 150.0, xc + 150.0, [53.7, 55.0, 57.5], rival=False, valley=(xc, 34.0, 11.8), xskip=(xa, xb), tx=(xc - 330.0, xc + 330.0), trees=True, grass_n=130000)
    PR.bridge(xa, xb, GW.YH, -11.0); PR.river(xc - 330.0, xc + 330.0, -11.0); fill((xc - 40.0, -40.0, 25.0), (xc, YH, -2.0), 600, 20.0, (1.0, 0.85, 0.7), "warmfill")
    cars = GT.train("green", 3, "h", True, True, 0.9); [mover(c.root) for c, d in cars]
    def pose(t): cam_pose(t); put_train(cars, xn(t), YH); face_trees()
    C.pose = pose

if __name__ == "__main__":
    out, name = sys.argv[1], sys.argv[2]; S = make(name); os.makedirs(out, exist_ok=True)
    for t in [float(a) for a in sys.argv[3:]] or [S["t0"]]:
        (keyed if S["mode"] == "full" else (lambda tt: C.pose(tt)))(t); bpy.context.view_layer.update(); C.sc.render.filepath = os.path.join(out, f"{name}_{t:07.3f}.png"); bpy.ops.render.render(write_still=True)
