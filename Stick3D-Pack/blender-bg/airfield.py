# The empty field of the invisible airport Short: S1 (golden airport model that flickers away), S10 (drone flight past a lonely windsock), S12 (blank airport sign).
import math, random
import bpy
import numpy as np
from mathutils import Vector, Matrix
from PIL import Image, ImageDraw
import airkit as A, dolkit as K, jet as J
from airkit import V, box, tube, revolve, mat, lin, ease, paint, pbr, ph, quad, sheet, lerp
POP = 2.05; OFF = ((1.48, 1.57), (1.76, 1.85))                                                     # two flickers, then gone on "exist"
# ---------------------------------------------------------------- golden airport
def glow_mat(name, col="#f0b02c", rough=0.28, metal=1.0, e=0.35, ecol="#ff9d1e"):
    m = mat(name, col, rough, metal=metal); b = m.node_tree.nodes["Principled BSDF"]; b.inputs["Emission Color"].default_value = lin(ecol); b.inputs["Emission Strength"].default_value = e; m["e"] = e; GLOW.append(m); return m
GLOW = []
def jet(m, L=0.42):
    """small airliner, nose toward +x, origin at the middle of the fuselage"""
    r = L * 0.060; prof = [(-0.5, 0.10), (-0.42, 0.42), (-0.30, 0.82), (-0.18, 1.0), (0.30, 1.0), (0.40, 0.86), (0.465, 0.55), (0.495, 0.22), (0.5, 0.0)]; o = [revolve("f", [(x * L, q * r) for x, q in prof], m, n=20)]
    def wing(pts, th): vs = [(x * L, y * L, z * L + s * th * L) for x, y, z in pts for s in (-1, 1)]; n = len(pts); fs = [tuple(range(0, 2 * n, 2)), tuple(range(2 * n - 1, 0, -2))] + [(2 * i, 2 * i + 1, (2 * i + 3) % (2 * n), (2 * i + 2) % (2 * n)) for i in range(n)]; me = bpy.data.meshes.new("w"); me.from_pydata(vs, [], fs); me.materials.append(m); q = bpy.data.objects.new("w", me); K.sc.collection.objects.link(q); return q
    for s in (-1, 1): o += [wing([(0.13, 0.0, -0.02), (-0.13, s * 0.49, 0.03), (-0.19, s * 0.49, 0.03), (-0.07, 0.0, -0.02)], 0.007), wing([(-0.38, 0, 0.02), (-0.46, s * 0.17, 0.035), (-0.50, s * 0.17, 0.035), (-0.47, 0, 0.02)], 0.005), revolve("e", [(-0.06 * L, 0.011 * L), (0.0, 0.021 * L), (0.045 * L, 0.023 * L), (0.05 * L, 0.0)], m, n=12, c=(0.045 * L, s * 0.17 * L, -0.045 * L))]
    vs = [(-0.34, 0.05), (-0.47, 0.215), (-0.515, 0.215), (-0.48, 0.04)]; o.append(wing([(x, 0, z) for x, z in vs], 0.0)); K.bpy.data.objects.remove(o.pop()); me = bpy.data.meshes.new("t"); me.from_pydata([(x * L, s * 0.005 * L, z * L) for x, z in vs for s in (-1, 1)], [], [(0, 2, 4, 6), (7, 5, 3, 1), (0, 1, 3, 2), (2, 3, 5, 4), (4, 5, 7, 6), (6, 7, 1, 0)]); me.materials.append(m); t = bpy.data.objects.new("t", me); K.sc.collection.objects.link(t); o.append(t)
    return K.join(o, "ajet")
PADS = [(0, -1.42, 4.12, 0.50), (0, 0.28, 3.95, 1.42), (0, -0.81, 3.9, 0.16), (-1.45, -0.80, 0.17, 0.80), (0.0, -0.80, 0.17, 0.80), (1.45, -0.80, 0.17, 0.80), (0, 1.34, 3.9, 0.12), (0, 1.14, 1.30, 0.34), (1.42, 1.06, 0.42, 0.42), (-1.44, 1.05, 0.72, 0.42)]   # x, y, width, depth of everything paved when the airport stands in the field
def airport(tray=False):
    """architect's model of a big airport, all in glowing gold; x to the right, y away from the camera, z = 0 on the ground (tray = on top of a gold board). returns (root, tower cab, plane)"""
    g = glow_mat("ag", "#ffd35a", 0.24, e=0.34, ecol="#ffb62e"); g2 = glow_mat("ag2", "#ffe59a", 0.32, e=0.70, ecol="#ffd060"); dk = glow_mat("agd", "#8a5c14", 0.34, e=0.05, ecol="#ffb62e"); run = glow_mat("agr", "#4a3410", 0.5, e=0.03, ecol="#ffb62e"); ln = glow_mat("agl", "#fff3cf", 0.4, metal=0.2, e=1.5, ecol="#ffe9b0"); gl = glow_mat("agg", "#ffcf66", 0.08, e=0.9, ecol="#ffb83a"); out = {}
    def mk():
        ry, ty_, cy_, cl_ = (-1.16, -0.55, -0.74, 0.42) if tray else (-1.42, -0.81, -0.80, 0.80)
        if tray: box("board", (0, 0, -0.05), (4.3, 3.3, 0.10), g, bevel=0.035); box("apr", (0, 0.32, 0.004), (4.0, 2.25, 0.012), dk, bevel=0.004)
        else:
            for i, (x, y, w, d) in enumerate(PADS): box("kerb", (x, y, -0.010), (w + 0.05, d + 0.05, 0.030), g); box("pad", (x, y, -0.008), (w, d, 0.032 + 0.0004 * i), dk if i in (1, 7, 8, 9) else run)
        # runway along the front + taxiways
        box("rwy", (0, ry, 0.010), (4.12, 0.50, 0.014), run); [box("ed", (0, ry + s * 0.235, 0.019), (4.05, 0.014, 0.004), ln) for s in (-1, 1)]; [box("cl", (-1.55 + i * 0.31, ry, 0.019), (0.17, 0.020, 0.004), ln) for i in range(11)]; [box("th", (s * 1.93, ry + (j - 2.5) * 0.070, 0.019), (0.20, 0.032, 0.004), ln) for s in (-1, 1) for j in range(6)]
        [revolve("lt", [(0.0, 0.016), (0.022, 0.016), (0.034, 0.0)] if tray else [(0.0, 0.010), (0.010, 0.009), (0.015, 0.0)], ln, n=8, axis="z", c=(-2.0 + i * 0.25, ry + s * 0.30, 0.01)) for i in range(17) for s in (-1, 1)]
        for x in (-1.45, 0.0, 1.45): box("tx", (x, cy_, 0.011), (0.17, cl_, 0.012), run); box("txl", (x, cy_, 0.019), (0.012, cl_ - 0.02, 0.004), ln)
        box("txw", (0, ty_, 0.0115), (3.9, 0.16, 0.012), run); box("txl", (0, ty_, 0.019), (3.8, 0.012, 0.004), ln)
        # terminal: curved roof hall with a glass front
        n = 20; W, D, H = 1.30, 0.62, 0.30
        for k, (w, dy, zz, m) in enumerate(((W, D, H, g), (W - 0.06, D - 0.10, H - 0.03, gl))):
            rings = [[V((x, 0.62 - dy / 2 + dy * j / n, 0.10 * 0 + zz * (0.60 + 0.55 * math.sin(math.pi * (0.10 + 0.80 * j / n))) * (1 + 0.16 * math.cos(x / W * math.pi)))) for j in range(n + 1)] + [V((x, 0.62 + dy / 2, 0)), V((x, 0.62 - dy / 2, 0))] for x in np.linspace(-w / 2, w / 2, 17)]
            J.loft("hall", rings, [m], crease=40) if k else J.loft("roof", [[q + V((0, 0, 0.022)) for q in r[:n + 1]] + [q + V((0, 0, 0.0)) for q in r[:n + 1]][::-1] for r in rings], [m], crease=40)
        [box("mul", (-0.60 + 0.10 * i, 0.345, 0.13), (0.012, 0.014, 0.26 + 0.035 * math.cos((-0.60 + 0.10 * i) / W * math.pi)), g) for i in range(13)]; box("can", (0, 0.27, 0.10), (1.10, 0.16, 0.016), g, bevel=0.004)
        # two piers in a Y with round ends, jet bridges and parked jets
        jt = jet(g2, 0.40); jp = []
        for s in (-1, 1):
            a = math.radians(14) * s; d = V((s * math.cos(a), -math.sin(abs(a)) * 1.0, 0)); d.normalize(); c0 = V((s * 0.62, 0.52, 0)); L = 1.10; nn = V((-d.y, d.x, 0)); rot = math.atan2(d.y, d.x)
            rg = [[c0 + d * u + nn * (0.11 * math.cos(q)) + V((0, 0, 0.085 + 0.065 * max(0, math.sin(q)) if math.sin(q) >= -0.01 else 0)) for q in np.linspace(0, math.pi, 13)] + [c0 + d * u - nn * 0.11, c0 + d * u + nn * 0.11] for u in np.linspace(0, L, 9)]; J.loft("pier", rg, [g], crease=40); [box("pw", tuple(c0 + d * (0.12 + 0.11 * i) + nn * q * 0.108 + V((0, 0, 0.055))), (0.075, 0.016, 0.055), gl, rot=(0, 0, rot)) for i in range(9) for q in (-1, 1)]
            e = c0 + d * (L + 0.12); revolve("rot", [(0, 0.20), (0.11, 0.20), (0.125, 0.225), (0.14, 0.215), (0.185, 0.10), (0.20, 0.0)], g, n=32, axis="z", c=tuple(e)); revolve("rotg", [(0.03, 0.203), (0.095, 0.203)], gl, n=32, axis="z", c=tuple(e))
            for i, u in enumerate((0.26, 0.74)):
                for q in (-1, 1): p = c0 + d * u + nn * q * 0.11; b = p + nn * q * 0.10; tube("jb", p + V((0, 0, 0.07)), b + V((0, 0, 0.06)), 0.016, g, n=8); jp.append((tuple(c0 + d * u + nn * q * 0.43 + V((0, 0, 0.055))), math.atan2(-nn.y * q, -nn.x * q), 1.0))
            jp.append((tuple(e + d * 0.0 + V((0, -0.44, 0.055))), math.radians(90), 0.9))
        A.copies(jt, jp)
        # road loop, car park, hangars, trees
        box("rd", (0, 1.34, 0.0115), (3.9, 0.12, 0.012), run); [box("car", (-0.5 + 0.085 * i, 1.14 + 0.07 * (i % 2), 0.022), (0.030, 0.055, 0.024), g2, bevel=0.005) for i in range(13)]
        for x in (-1.62, -1.26): J.loft("hg", [[V((x - 0.15, y, 0)), *[V((x - 0.15 * math.cos(q), y, 0.06 + 0.11 * math.sin(q))) for q in np.linspace(0, math.pi, 11)], V((x + 0.15, y, 0))] for y in (0.92, 1.22)], [g], crease=40)
        tr = revolve("tree", [(0, 0.006), (0.03, 0.007), (0.032, 0.035), (0.06, 0.045), (0.09, 0.035), (0.11, 0.0)], g2, n=10, axis="z"); A.copies(tr, [((-1.9 + 0.2 * i + 0.03 * math.sin(i * 7), 1.50, 0.008), 0, 0.9 + 0.3 * math.sin(i * 3) ** 2) for i in range(20)])
        # control tower, tall on purpose so that it reads at once
        tx, ty = 1.42, 1.02; prof = [(0.0, 0.17), (0.05, 0.17), (0.07, 0.10), (0.5, 0.075), (0.9, 0.075), (1.02, 0.15), (1.06, 0.19)]; revolve("shaft", prof, g, n=28, axis="z", c=(tx, ty, 0)); [box("fin", (tx + 0.085 * math.cos(a), ty + 0.085 * math.sin(a), 0.5), (0.05, 0.012, 0.92), g2, rot=(0, 0, a)) for a in (0.4, 0.4 + 2.09, 0.4 + 4.19)]
    root = K.group(mk, name="airport")
    def cab():
        revolve("deck", [(0, 0.0), (0.0, 0.20), (0.03, 0.215), (0.035, 0.19)], g, n=32, axis="z"); rings = [[V((r * math.cos(2 * math.pi * j / 8 + 0.39), r * math.sin(2 * math.pi * j / 8 + 0.39), z)) for j in range(8)] for z, r in ((0.035, 0.165), (0.20, 0.215))]; J.loft("gls", rings, [gl], crease=10); [tube("mn", (0.166 * math.cos(a), 0.166 * math.sin(a), 0.035), (0.217 * math.cos(a), 0.217 * math.sin(a), 0.20), 0.008, g, n=6) for a in [2 * math.pi * j / 8 + 0.39 for j in range(8)]]
        revolve("top", [(0.20, 0.0), (0.20, 0.25), (0.225, 0.255), (0.245, 0.20), (0.27, 0.06), (0.30, 0.03), (0.44, 0.012), (0.46, 0.0)], g, n=32, axis="z"); box("rad", (0.0, 0.0, 0.345), (0.30, 0.02, 0.06), g2, bevel=0.008); revolve("bcn", [(0.45, 0.0), (0.455, 0.018), (0.475, 0.02), (0.49, 0.0)], ln, n=12, axis="z")
    cb = K.group(cab, (1.42, 1.02, 1.055), name="cab"); cb.parent = root; pl = jet(g2, 0.92); pl.parent = root; return root, cb, pl
def star():
    m = mat("spark", "#fff2c8", 0.4, emit="#ffc24a", estr=7.0); vs, n = [], 4
    for i in range(8): a = i * math.pi / 4; r = 1.0 if i % 2 == 0 else 0.26; vs.append((r * math.cos(a), 0, r * math.sin(a)))
    me = bpy.data.meshes.new("star"); me.from_pydata([(0, -0.1, 0)] + vs, [], [(0, i + 1, (i + 1) % 8 + 1) for i in range(8)]); me.materials.append(m); o = bpy.data.objects.new("star", me); K.sc.collection.objects.link(o); return o
def sky(hdr="kloofendal_48d_partly_cloudy_puresky", strength=0.95, rot=0.0, az=-140, el=36, sun=7.5, exp=0.35, col="#ffedd0", cam=1.9):
    K.world(hdr, strength, rot=rot, cam_strength=cam, tint="#b8dfff"); K.sun(az, el, sun, 0.6, col); K.sc.view_settings.exposure = exp
def s1():
    """a normal airport on its plot in the middle of a busy city (F metres per unit), flickers twice and is gone; an empty grass plot is left between the streets"""
    import airnormal as N, aircity as C
    F, TURN = 6.5, math.radians(-20); sky(rot=200, az=-125, el=40, col="#ffeccb"); A.FLAT[:] = [(0, 0, 1e6, 2e6)]; el, pitch, ds = math.radians(24.0), math.radians(13.5), 5.08 * F
    def CAM(t): u = ease(0, 2.9, t); a = math.radians(-2.5 + 3.5 * u); d = ds * (1.0 - 0.04 * u); c = V((-0.11 * F + math.sin(a) * d * math.cos(el), -math.cos(a) * d * math.cos(el), d * math.sin(el))); return tuple(c), tuple(c + V((-math.sin(a) * math.cos(pitch), math.cos(a) * math.cos(pitch), -math.sin(pitch))) * d), 28
    vw = [CAM(0), CAM(1.4), CAM(2.75)]; ct, st_ = math.cos(TURN), math.sin(TURN)
    def loc(x, y): return (x * ct + y * st_) / F, (y * ct - x * st_) / F
    def world(u, v): return (u * ct - v * st_) * F, (u * st_ + v * ct) * F
    def lawn(x, y): u, v = loc(x, y); return (u > C.LOT[0] + 0.01) & (u < C.LOT[1] - 0.01) & (v > C.LOT[2] + 0.01) & (v < C.LOT[3] - 0.01)
    def paved(x, y): u, v = loc(x, y); return np.any([(np.abs(u - a) < w / 2 + 0.03) & (np.abs(v - b) < d / 2 + 0.03) for a, b, w, d in N.PADS], 0)
    cw = loc(CAM(1.4)[0][0], CAM(1.4)[0][1]); town, street, move = C.city(F, TURN, (cw[0], cw[1], CAM(1.4)[0][2] / F)); gr = C.flat("plot", [(0, (C.LOT[2] + C.LOT[3]) / 2, C.LOT[1] - C.LOT[0], C.LOT[3] - C.LOT[2])], 0.0, pbr("leafy_grass", 1.6, tint="#6fae3c", sat=1.25, bright=1.2, grime=0.12)); gr.scale = (F,) * 3; gr.rotation_euler = (0, 0, TURN)
    A.grass(vw, rings=((0.11, 60.0),), size=0.20, clear=lambda x, y: ~lawn(x, y) | paved(x, y), seed=8); mown = list(A.WIND); A.grass(vw, rings=((0.095, 60.0),), size=0.95, clear=lambda x, y: ~lawn(x, y)); wild = list(A.WIND); A.WIND[:] = mown + wild
    A.tree_line(vw, [(*world(x, y), h * F) for x, y, h in street], 1.0, 5, 0.1); b = set(bpy.data.objects); A.tree_line(vw, N.trees(world, F), 1.0, 8, 0.1); rows = [o for o in bpy.data.objects if o not in b and not o.hide_render]; root, rad, pl = N.airport(F); rs = random.Random(9); st = A.copies(star(), [((0, 0, 0), 0, 1.0)] * 150); D = []
    for _ in st: a, e = rs.uniform(0, 6.283), rs.uniform(-0.35, 1.15); D.append((V((math.cos(a) * math.cos(e), math.sin(a) * math.cos(e) * 0.8, math.sin(e))) * F, rs.uniform(1.4, 4.4), V((rs.uniform(-1.9, 1.9), rs.uniform(-1.3, 1.3), rs.uniform(0, 0.5))), rs.uniform(0.016, 0.045) * F, rs.uniform(0.35, 0.68), rs.uniform(0, 3)))
    meshes = [o for o in [root] + list(root.children_recursive) if not o.hide_render] + rows + [w[0] for w in mown]
    root.location = (0.0, 0.0, 0.03); root.rotation_euler = (0, 0, TURN)
    def pose(t):
        K.camera(*CAM(t)[:2], CAM(t)[2], 8.0, ds); A.wind(t, 1.0, (lambda x, y, q: 0.5 * np.exp(-(np.hypot(x, y) - 7.5 * F / 2 * (q - POP)) ** 2 / (0.5 * F)) * np.exp(-(q - POP) * 3.0) * np.sign(x)) if t > POP else None)
        on = t < POP and not any(a <= t < b for a, b in OFF)
        for o in meshes: o.hide_render = not on
        for w in wild: w[0].hide_render = on
        rad.rotation_euler = (0, 0, t * 5.2); move(t)
        u = t / 2.05; s_ = -1.55 + 1.0 * u + 2.2 * u * u; z = 0.007 + 0.80 * max(0.0, u - 0.10) ** 1.25; pl.location = (s_, N.RWY[1], z); pl.rotation_euler = (0, -math.radians(14) * ease(0.1, 0.55, t), 0)
        for o, (d, v, p, s, life, sp) in zip(st, D):
            a = t - POP; o.hide_render = not (0 <= a < life)
            if 0 <= a < life: w = root.matrix_basis @ p; o.location = w + d * v * (1 - math.exp(-4.2 * a)) / 4.2 * 1.3 + V((0, 0, -1.3 * F * a * a)); c = s * (1 - (a / life) ** 2) * (1.25 - 0.35 * math.sin(sp + a * 30)); o.scale = (c,) * 3; o.rotation_euler = (0, sp + a * 3, 0)
        f = math.exp(-abs(t - POP) * 9) if t > POP - 0.06 else 0.0; A.K.sc["glow"] = [0.0, 0.0, 0.5 * F, 2.3 * F, 1.7 * f]
    return pose
# ---------------------------------------------------------------- windsock
def windsock(h=6.3):
    """orange and white sock on a red pole, as on small airfields; returns (root, flap(t))"""
    red = paint("#c8321f", 0.4, 0.4, coat=0.3); st = K.STEEL(); o = K.group(lambda: [tube("pole", (0, 0, -0.1), (0, 0, h), 0.062, red, n=20, r2=0.045), box("foot", (0, 0, 0.06), (0.55, 0.55, 0.12), pbr("concrete_wall_008", 1.0), bevel=0.02), revolve("cap", [(h, 0.045), (h + 0.03, 0.055), (h + 0.07, 0.0)], red, n=16, axis="z")], name="sockpole")
    L, R0, R1, NU, NV = 2.55, 0.34, 0.17, 30, 36; f = A.P + "sock.png"; im = Image.new("RGB", (64, 500), "#ff6a1c"); d = ImageDraw.Draw(im); [d.rectangle([0, 100 * i, 64, 100 * i + 99], fill="#f6f2ea") for i in (1, 3)]; im.save(f); m = K.pic(f, 0.8, sss=0.35); ob = sheet("sock", 1, 1, m, lambda u, v: (v * L, 0, u), NU, NV); ring = K.group(lambda: [revolve("rg", [(-0.02, R0), (0.0, R0 + 0.014), (0.02, R0), (0.0, R0 - 0.012)], st, n=36, axis="x", close=True), tube("arm", (0, 0, -R0), (0, 0, R0), 0.012, st, n=8), tube("arm", (0, 0, 0), (-0.22, 0, 0), 0.014, st, n=8)], name="ring")
    uv = ob.data.uv_layers[0]; idx = [q for p in ob.data.polygons for q in p.vertices]; uv.data.foreach_set("uv", [c for q in idx for c in ((q % (NU + 1)) / NU, 1 - (q // (NU + 1)) / NV)])
    def flap(t, yaw=0.0):
        vs = np.zeros(((NU + 1) * (NV + 1), 3)); z, x, sl = 0.0, 0.0, 0.0
        for j in range(NV + 1):
            v = j / NV; lift = 0.10 + 0.06 * math.sin(t * 1.3); ang = lift - 0.62 * v ** 1.4 + 0.34 * v * math.sin(5.2 * v - 7.4 * t) + 0.10 * v * math.sin(11 * v - 13 * t); side = 0.30 * v * math.sin(4.2 * v - 5.3 * t + 1.0); dl = L / NV
            if j: x += math.cos(ang) * dl; z += math.sin(ang) * dl; sl += side * dl
            r = (R0 + (R1 - R0) * v) * (1 + 0.05 * math.sin(9 * v - 10 * t)); a = np.arange(NU + 1) * 2 * math.pi / NU; sq = 1 - 0.20 * v * (0.5 + 0.5 * math.sin(6 * v - 8 * t)); k = j * (NU + 1); vs[k:k + NU + 1, 0] = x - np.sin(a) * r * sq * math.sin(ang); vs[k:k + NU + 1, 1] = sl + np.cos(a) * r; vs[k:k + NU + 1, 2] = z + np.sin(a) * r * sq * math.cos(ang)
        ob.data.vertices.foreach_set("co", vs.ravel()); ob.data.update()
        for q in (ob, ring): q.parent = o; q.location = (0.20 * math.cos(yaw), 0.20 * math.sin(yaw), h - 0.36); q.rotation_euler = (0, 0, yaw)
    return o, flap
def town(vw, y0=128, seed=7, half=0.66, n=150, hmin=20, hmax=52, glass=None, clear=None):
    """the city of S1 seen from inside the empty plot: a belt of street trees, then blocks of buildings. glass(x, y) = blue glass towers there (so that the windsock stands out), clear(x, y) = none there"""
    from airoffice import skyline
    rs = random.Random(seed); sp = [(*q[:5], 4 if glass and glass(q[0], q[1]) else rs.randrange(6), q[6]) for q in skyline(seed, n, y0, 620, half, hmin, hmax, clear, tall=1.1)]
    A.city(sp, ground=-0.5, haze=(90, 760, 0.66, "#dbe7f2"), seed=4)
    A.tree_line(vw, [(rs.uniform(-half, half) * (y + 20), y, rs.uniform(6.5, 11.0)) for y in [rs.uniform(y0 - 26, y0 - 9) for _ in range(95)]], 0.95)
def s10():
    sky(rot=170, az=-130, el=42); E = lambda t: (t - 31.55) / 2.55
    def CAM(t): u = E(t); return (-2.6 + 2.0 * u, -19.0 + 5.2 * u, 7.4 - 1.2 * u), (1.15 + 0.1 * u, 3.0 + 2.0 * u, 3.9 + 0.35 * u), 34
    vw = [CAM(31.55), CAM(32.8), CAM(34.1)]; A.field_ground(); A.grass(vw, rings=((0.18, 26.0), (0.32, 48.0), (0.70, 95.0), (1.5, 200.0), (3.0, 460.0))); town(vw, glass=lambda x, y: -0.02 * y < x < 0.42 * y); ws, flap = windsock(); ws.scale = (1.55,) * 3; ws.location = (1.0, 2.5, float(A.ground_h(1.0, 2.5)))
    def pose(t): c = CAM(t); K.camera(*c); A.wind(t, 1.0); flap(t, 0.18 + 0.10 * math.sin(t * 1.1)); K.sc["glow"] = [0, 0, 0, 1, 0]
    return pose
# ---------------------------------------------------------------- blank sign
def sign_png():
    """blue airport board: white aeroplane, and a name field with nothing in it"""
    w, h = 1700, 1000; im = Image.new("RGB", (w, h), "#1557a8"); d = ImageDraw.Draw(im); d.rounded_rectangle([26, 26, w - 27, h - 27], 60, outline="#ffffff", width=20); ic = Image.new("L", (1200, 1200), 0); q = ImageDraw.Draw(ic); c = 600
    q.ellipse([c - 62, 90, c + 62, 330], fill=255); q.rectangle([c - 62, 210, c + 62, 900], fill=255); q.polygon([(c - 62, 900), (c + 62, 900), (c + 22, 1090), (c - 22, 1090)], fill=255)
    for s in (-1, 1): q.polygon([(c + s * 40, 430), (c + s * 520, 740), (c + s * 520, 830), (c + s * 40, 690)], fill=255); q.polygon([(c + s * 20, 910), (c + s * 210, 1040), (c + s * 210, 1100), (c + s * 10, 1030)], fill=255); q.rounded_rectangle([c + s * 250 - 26, 500, c + s * 250 + 26, 640], 24, fill=255)
    ic = ic.rotate(-45, resample=Image.BICUBIC).resize((430, 430), Image.LANCZOS); im.paste((255, 255, 255), (w // 2 - 215, 62), ic); d.rounded_rectangle([130, 520, w - 130, 880], 34, fill="#f7f8f6"); a = np.asarray(im, np.float32) * (0.985 + 0.03 * A.smoothnoise((h, w), (14, 22), 4))[..., None]; f = A.P + "airsign.png"; Image.fromarray(a.clip(0, 255).astype(np.uint8)).save(f); return f
def s12():
    sky("kloofendal_43d_clear_puresky", 0.95, 150, -118, 46, col="#fff3dc"); CAM = lambda t: ((-0.50 + 0.25 * (t - 39.05) / 4.6, -5.6 + 0.75 * ease(39.05, 43.65, t), 1.45), (0.0, 0.0, 2.50), 33); vw = [CAM(39.05), CAM(43.65)]; A.field_ground(); A.grass(vw); town(vw, clear=lambda x, y: abs(x) < 0.25 * y); W, H, Z = 3.5, 2.06, 2.42; g0 = float(A.ground_h(0, 0)); st = mat("galv", "#b9bec3", 0.35, metal=0.9, grime=0.3)
    def mk():
        box("bd", (0, 0.02, Z), (W, 0.05, H), st, bevel=0.012); quad("face", (0, -0.0065, Z), W - 0.03, H - 0.03, K.pic(sign_png(), 0.35, coat=0.35)); [tube("post", (sx * 1.15, 0.11, -0.3), (sx * 1.15, 0.11, Z + H / 2 + 0.10), 0.055, st, n=20) for sx in (-1, 1)]; [revolve("cp", [(Z + H / 2 + 0.10, 0.058), (Z + H / 2 + 0.13, 0.0)], st, n=20, axis="z", c=(sx * 1.15, 0.11, 0)) for sx in (-1, 1)]; [box("cl", (0, 0.065, Z + q), (W * 0.94, 0.05, 0.07), st, bevel=0.006) for q in (-0.68, 0.68)]; [revolve("bt", [(-0.008, 0.0), (-0.008, 0.020), (0.0, 0.022)], st, n=12, axis="y", c=(sx * 1.15, -0.006, Z + q)) for sx in (-1, 1) for q in (-0.90, 0.90)]
    K.group(mk, (0, 0, g0), math.radians(-4), name="airsign")
    def pose(t): c = CAM(t); K.camera(*c, 8.0, 7.0); A.wind(t, 0.8); K.sc["glow"] = [0, 0, 0, 1, 0]
    return pose
