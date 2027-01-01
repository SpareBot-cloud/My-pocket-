# The airport of the invisible airport Short as a normal, real-looking airport (S1): asphalt runway, concrete apron, glass terminal with two piers, control tower, white airliners, car park, trees.
# Everything is drawn in units of U (x to the right, y away from the camera, z up, ground = 0); airport() returns (root, turning radar, plane that takes off). One unit is about 97 m of a real airport.
import math, random
import bpy
import numpy as np
import airkit as A, dolkit as K, jet as J
from airkit import V, box, tube, revolve, mat, pbr
# x, y, width, depth of everything paved (the grass stays off it)
RWY, TAXI, APRON, ROAD, PARK, TOWER = (0, -1.46, 4.16, 0.50), (0, -0.84, 3.9, 0.15), (0, 0.235, 4.02, 1.51), (0, 1.50, 4.0, 0.12), (0, 1.25, 1.50, 0.40), (1.06, 1.13, 0.40, 0.34)
LINKS = [(x, -0.86, 0.16, 0.74) for x in (-1.45, 0.0, 1.45)]; HANGAR = (-1.39, 1.12, 1.14, 0.34)
PADS = [RWY, TAXI, APRON, ROAD, PARK, TOWER, HANGAR] + LINKS
JL = 0.50                                                                                          # length of a parked airliner
def airliner(tag, top, stripe, stripe2, tail, L=JL):
    """a real-shaped airliner (jet.py) as one mesh, nose toward +x, wheels on z = 0"""
    b = set(bpy.data.objects); j = J.build(J.SPEC_AIR, dict(top=top, stripe=stripe, stripe2=stripe2, tail=tail, belly="#d4d8dc", wing="#c9ced4"), tag=tag); J.set_rat(j, 0); J.set_bay(j, 0); bpy.context.view_layer.update()
    new = [o for o in bpy.data.objects if o not in b]; o = K.join([q for q in new if q.type == "MESH" and not q.hide_render], "liner" + tag); [bpy.data.objects.remove(q) for q in list(bpy.data.objects) if q not in b and q != o]
    c = np.array([v.co for v in o.data.vertices]); k = L / (c[:, 0].max() - c[:, 0].min()); o.data.transform(A.Matrix.Translation((-(c[:, 0].max() + c[:, 0].min()) / 2, 0, -c[:, 2].min()))); o.data.transform(A.Matrix.Scale(k, 4)); return o
def jn(o, name): bpy.context.view_layer.update(); return K.join(o, name)
def airport(U):
    """root scale U = metres per unit"""
    asph = pbr("asphalt_02", 5.0, tint="#6a6c70", bright=0.95, grime=0.25); taxi = pbr("asphalt_02", 5.0, tint="#7c7e81", bright=1.1, grime=0.2); conc = pbr("concrete_floor_worn_001", 7.0, tint="#e6e2d8", bright=2.3, grime=0.2); shd = pbr("asphalt_02", 5.0, tint="#a19c90", bright=1.35)
    wht = mat("mkw", "#f4f4f0", 0.6); yel = mat("mky", "#f0b81e", 0.6); wall = mat("apwall", "#eceeee", 0.45, grime=0.15); roof = mat("aproof", "#dfe4e8", 0.30, metal=0.35, grime=0.2); rib = mat("aprib", "#b9c2ca", 0.35, metal=0.3); gls = mat("apgls", "#2f6484", 0.05, metal=0.35, coat=1.0); dk = mat("apdk", "#3a4046", 0.5); cc = mat("apcc", "#f3f1ea", 0.6, grime=0.12); tg = mat("aptg", "#1f5560", 0.05, metal=0.3, coat=1.0); red = mat("apred", "#c8322b", 0.45); lamp = mat("aplamp", "#ffffff", 0.3, emit="#fff6dc", estr=2.0); out = {}
    def flat(n, x, y, w, d, z, m): box(n, (x, y, z - 0.01), (w, d, 0.02), m)
    def mk():
        # ---- paved ground
        for i, (x, y, w, d) in enumerate([RWY, TAXI] + LINKS): flat("sh", x, y, w + 0.05, d + 0.05, 0.0040 + 0.0001 * i, shd)
        flat("rw", *RWY, 0.0062, asph); flat("tx", *TAXI, 0.0055, taxi); [flat("lk", *q, 0.0051 + 0.0001 * i, taxi) for i, q in enumerate(LINKS)]; flat("ap", *APRON, 0.0058, conc); flat("rd", *ROAD, 0.0055, taxi); flat("pk", *PARK, 0.0058, taxi); flat("tp", *TOWER, 0.0052, conc); flat("hp", *HANGAR, 0.0053, conc)
        for i in range(1, 9): flat("jn", -2.0 + i * 0.444, 0.235, 0.004, 1.50, 0.0062, shd)
        for i in range(1, 4): flat("jn", 0, -0.52 + i * 0.38, 4.0, 0.004, 0.0062, shd)
        # ---- runway paint: edges, threshold bars, centre line, touchdown and aiming marks
        ry = RWY[1]; z = 0.0072; m = wht; [flat("ed", 0, ry + s * 0.222, 4.05, 0.012, z, m) for s in (-1, 1)]; [flat("th", s * 1.93, ry + (j - 3.5) * 0.050, 0.17, 0.024, z, m) for s in (-1, 1) for j in range(8)]; [flat("cl", -1.28 + i * 0.285, ry, 0.15, 0.014, z, m) for i in range(10)]
        [flat("am", s * 1.14, ry + q * 0.105, 0.17, 0.036, z, m) for s in (-1, 1) for q in (-1, 1)]; [flat("td", s * 0.80, ry + q * (0.085 + 0.03 * j), 0.11, 0.013, z, m) for s in (-1, 1) for q in (-1, 1) for j in range(3)]
        [revolve("el", [(0.0, 0.010), (0.006, 0.010), (0.008, 0.0)], lamp, n=8, axis="z", c=(-2.05 + i * 0.205, ry + s * 0.262, 0.003)) for i in range(21) for s in (-1, 1)]
        # ---- yellow taxi lines and a lead-in line for every stand
        flat("yl", 0, TAXI[1], 3.84, 0.010, z, yel); [flat("yl", x, -0.86, 0.010, 0.72, z, yel) for x in (-1.45, 0.0, 1.45)]; flat("yl", 0, -0.40, 3.9, 0.008, z, yel)
        # ---- terminal: wide glass hall under a light curved roof
        W, D, n = 1.30, 0.50, 18; hh = lambda u: 0.165 + 0.085 * math.sin(math.pi * (0.10 + 0.80 * u)); cy = 0.66
        J.loft("hall", [[V((x, cy - D / 2 + D * j / n, hh(j / n) - 0.012)) for j in range(n + 1)] + [V((x, cy + D / 2, 0)), V((x, cy - D / 2, 0))] for x in np.linspace(-W / 2, W / 2, 9)], [gls], crease=30)
        J.loft("roof", [[V((x, cy - D / 2 - 0.05 + (D + 0.10) * j / n, hh(j / n) + 0.012)) for j in range(n + 1)] + [V((x, cy - D / 2 - 0.05 + (D + 0.10) * j / n, hh(j / n) - 0.006)) for j in range(n, -1, -1)] for x in np.linspace(-W / 2 - 0.04, W / 2 + 0.04, 9)], [roof], crease=40)
        [J.loft("rb", [[V((x + q, cy - D / 2 - 0.05 + (D + 0.10) * j / n, hh(j / n) + e)) for q, e in ((-0.004, 0.011), (0.004, 0.011), (0.004, 0.019), (-0.004, 0.019))] for j in range(n + 1)], [rib]) for x in np.linspace(-W / 2, W / 2, 14)]
        for s in (-1, 1): box("sw", (s * (W / 2 + 0.006), cy, 0.085), (0.020, D, 0.17), wall)
        fy = cy - D / 2 - 0.004; h0 = hh(0) - 0.012; [box("mu", (x, fy, h0 / 2), (0.006, 0.010, h0), wall) for x in np.linspace(-W / 2, W / 2, 27)]; [box("tr", (0, fy, q), (W, 0.012, e), wall) for q, e in ((0.006, 0.012), (0.062, 0.016), (0.110, 0.006), (h0, 0.012))]; [tube("co", (x, cy - D / 2 - 0.045, 0), (x, cy - D / 2 - 0.045, hh(0) - 0.004), 0.006, wall, n=10) for x in np.linspace(-W / 2, W / 2, 8)]
        # ---- two piers with a round end, window bands, jet bridges
        liners = [airliner("a", "#f6f7f8", "#1f5fb0", "#7fb2e6", "#1f5fb0"), airliner("b", "#f6f7f8", "#c8322b", "#f0a59c", "#c8322b"), airliner("c", "#f6f7f8", "#1d7a4c", "#98d0a8", "#1d7a4c")]; pos = []
        for s in (-1, 1):
            a = math.radians(14); d = V((s * math.cos(a), -math.sin(a), 0)); c0 = V((s * 0.62, 0.56, 0)); L = 1.10; nn = V((-d.y, d.x, 0)) * s; rot = math.atan2(d.y, d.x); w = 0.075; hp = 0.105
            sec = lambda u, g=0.0: [c0 + d * u + nn * (-w - g), c0 + d * u + nn * (w + g)]
            p0, p1 = sec(0), sec(L); J.loft("pr", [[p[0], p[1], p[1] + V((0, 0, hp)), p[0] + V((0, 0, hp))] for p in (p0, p1)], [wall], crease=10)
            [box("pg", tuple(c0 + d * (L / 2) + nn * (q * (w + 0.0012)) + V((0, 0, 0.066))), (L, 0.004, 0.040), gls, rot=(0, 0, rot)) for q in (-1, 1)]; [box("pm", tuple(c0 + d * (0.05 + 0.1 * i) + nn * (q * (w + 0.0026)) + V((0, 0, 0.066))), (0.007, 0.005, 0.042), wall, rot=(0, 0, rot)) for i in range(11) for q in (-1, 1)]
            J.loft("pt", [[c0 + d * u + nn * (x * (w + 0.018)) + V((0, 0, zz)) for x, zz in ((-1, hp), (1, hp), (1, hp + 0.012), (0, hp + 0.030), (-1, hp + 0.012))] for u in (0, L)], [roof], crease=10); [box("ac", tuple(c0 + d * (0.22 + 0.25 * i) + V((0, 0, hp + 0.032))), (0.05, 0.035, 0.020), rib, rot=(0, 0, rot)) for i in range(4)]
            e = c0 + d * (L + 0.06)
            revolve("rw", [(0.0, 0.140), (0.040, 0.140)], wall, n=40, axis="z", c=tuple(e)); revolve("rg", [(0.040, 0.138), (0.095, 0.138)], gls, n=40, axis="z", c=tuple(e)); revolve("rr", [(0.095, 0.140), (0.095, 0.168), (0.107, 0.168), (0.150, 0.070), (0.160, 0.0)], roof, n=40, axis="z", c=tuple(e)); [box("rm", tuple(e + V((0.140 * math.cos(q), 0.140 * math.sin(q), 0.068))), (0.006, 0.006, 0.056), wall, rot=(0, 0, q)) for q in np.linspace(0, 2 * math.pi, 19)[:-1]]
            spots = [(0.22, -1), (0.74, -1)] + ([(0.74, 1)] if s > 0 else [(0.22, 1)])
            for u, q in spots:
                p = c0 + d * u + nn * (q * 0.41); hd = math.atan2(-nn.y * q, -nn.x * q); pos.append((tuple(p + V((0, 0, 0.006))), hd)); b0 = c0 + d * (u - 0.10) + nn * (q * w) + V((0, 0, 0.070)); dr = nn * q; b1 = c0 + d * (u - 0.045) + nn * (q * 0.215) + V((0, 0, 0.060)); tube("jb", b0, b1, 0.014, wall, n=4); box("jh", tuple(b1), (0.030, 0.030, 0.034), dk, rot=(0, 0, hd)); tube("jl", b1, (b1.x, b1.y, 0.004), 0.004, rib, n=8)
                ln = c0 + d * u + nn * (q * 0.47); box("ld", (ln.x, ln.y, 0.0062), (0.60, 0.008, 0.002), yel, rot=(0, 0, hd))
            pos.append(((e.x, e.y - 0.43, 0.006), math.pi / 2)); tube("jb", (e.x - s * 0.08, e.y - 0.12, 0.07), (e.x - s * 0.045, e.y - 0.22, 0.06), 0.014, wall, n=4); box("jh", (e.x - s * 0.045, e.y - 0.22, 0.06), (0.030, 0.030, 0.034), dk)
        for i, o in enumerate(liners): A.copies(o, [(p, h, 1.0) for k, (p, h) in enumerate(pos) if (k * 2 + k // 3) % 3 == i])
        # ---- hangars, road, cars, service vehicles, light masts
        for x in (-1.78, -1.42): J.loft("hg", [[V((x - 0.16, y, 0)), *[V((x - 0.16 * math.cos(q), y, 0.07 + 0.08 * math.sin(q))) for q in np.linspace(0, math.pi, 13)], V((x + 0.16, y, 0))] for y in (1.00, 1.26)], [roof], crease=40); box("hd", (x, 0.998, 0.045), (0.24, 0.004, 0.085), dk)
        flat("rl", 0, ROAD[1], 3.9, 0.006, z, wht); [flat("pl", -0.70 + 0.056 * i, 1.25 + q * 0.10, 0.004, 0.10, z, wht) for i in range(26) for q in (-1, 1)]; rs = random.Random(4); cars = []
        for c in ("#c8322b", "#f2f3f4", "#2b5d9c", "#2e3338", "#e9b62a", "#9aa3ab"): m = mat("car" + c, c, 0.25, coat=1.0); cars.append(jn([box("c", (0, 0, 0.0085), (0.022, 0.050, 0.011), m, bevel=0.003), box("c", (0, -0.002, 0.0175), (0.019, 0.028, 0.009), dk, bevel=0.003)], "car"))
        sp = [((-0.672 + 0.056 * i, 1.25 + q * 0.10, 0.006), 0.0 if q > 0 else math.pi) for i in range(25) for q in (-1, 1) if rs.random() < 0.8] + [((x, ROAD[1] + (0.03 if k % 2 else -0.03), 0.006), math.pi / 2 if k % 2 else -math.pi / 2) for k, x in enumerate((-1.7, -1.1, -0.35, 0.3, 0.95, 1.6))]; [A.copies(c, [(p, h, 1.0) for k, (p, h) in enumerate(sp) if k * 7 % 6 == i or (k * 5 + k // 6) % 6 == i and k % 2]) for i, c in enumerate(cars)]
        for x, y, h, c in ((0.20, 0.10, 0.3, "#e9b62a"), (-0.28, 0.02, 2.8, "#f2f3f4"), (-0.02, 0.22, 1.2, "#f2f3f4"), (1.02, -0.36, 0.1, "#e9b62a"), (-1.04, -0.37, 3.0, "#e9b62a")): m = mat("sv" + c, c, 0.35, coat=0.6); o = jn([box("s", (-0.012, 0, 0.024), (0.060, 0.026, 0.030), m, bevel=0.005), box("s", (0.032, 0, 0.019), (0.022, 0.025, 0.022), red if c != "#e9b62a" else dk, bevel=0.004)], "svc"); o.location = (x, y, 0.006); o.rotation_euler = (0, 0, h)
        for x in (-1.05, -0.35, 0.35, 1.05): tube("ms", (x, -0.47, 0), (x, -0.47, 0.30), 0.0045, rib, n=8); box("ml", (x, -0.475, 0.30), (0.06, 0.012, 0.012), lamp)
        # ---- control tower: slim concrete shaft, wide glass cab
        tx, ty = TOWER[0], TOWER[1]; box("tb", (tx, ty, 0.045), (0.26, 0.20, 0.09), wall, bevel=0.004); box("tb", (tx, ty - 0.101, 0.05), (0.22, 0.004, 0.035), gls); revolve("sf", [(0.0, 0.062), (0.75, 0.050), (0.84, 0.085), (0.87, 0.105), (0.89, 0.105)], cc, n=32, axis="z", c=(tx, ty, 0)); [box("sw", (tx + 0.053 * math.cos(q), ty + 0.053 * math.sin(q), 0.42), (0.010, 0.012, 0.62), gls, rot=(0, 0, q)) for q in (-1.9, -0.4)]
        ring = lambda zz, r: [V((tx + r * math.cos(2 * math.pi * j / 10 + 0.3), ty + r * math.sin(2 * math.pi * j / 10 + 0.3), zz)) for j in range(10)]; J.loft("ck", [ring(0.89, 0.115), ring(0.915, 0.125)], [wall], crease=10); J.loft("cg", [ring(0.915, 0.108), ring(1.01, 0.135)], [tg], crease=10); [tube("cm", p, q, 0.0045, wall, n=6) for p, q in zip(ring(0.915, 0.110), ring(1.01, 0.137))]; J.loft("cr", [ring(1.01, 0.155), ring(1.028, 0.158), ring(1.045, 0.10)], [wall], crease=10)
        revolve("rl", [(0.91, 0.150), (0.913, 0.150)], rib, n=32, axis="z", c=(tx, ty, 0)); tube("an", (tx + 0.06, ty, 1.04), (tx + 0.06, ty, 1.20), 0.0035, red, n=6); tube("an", (tx - 0.05, ty + 0.03, 1.04), (tx - 0.05, ty + 0.03, 1.13), 0.003, rib, n=6); tube("rp", (tx, ty, 1.04), (tx, ty, 1.085), 0.010, dk, n=10)
    root = K.group(mk, name="airport")
    rad = K.group(lambda: (box("dish", (0, 0, 0.018), (0.150, 0.014, 0.036), red, bevel=0.004), box("dish", (0, 0.012, 0.012), (0.05, 0.016, 0.014), dk)), (TOWER[0], TOWER[1], 1.085), name="radar"); rad.parent = root
    pl = airliner("t", "#f6f7f8", "#1f5fb0", "#7fb2e6", "#1f5fb0", 0.66); pl.parent = root; root.scale = (U,) * 3; return root, rad, pl
def trees(loc, U, seed=6):
    """spots (x, y, height in metres) of the real trees behind the car park; loc = unit coordinates -> world"""
    rs = random.Random(seed); out = []
    for i in range(34): x = -1.95 + 3.9 * i / 33 + rs.uniform(-0.03, 0.03); y = 1.66 + rs.uniform(-0.035, 0.05); w = loc(x, y); out.append((w[0], w[1], rs.uniform(0.20, 0.29) * U))
    return out
