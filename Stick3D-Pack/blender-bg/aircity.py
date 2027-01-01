# The busy commercial district around the airport plot (S1): blocks of buildings, avenues with moving traffic, zebra crossings, street trees and people on the pavements.
# Same unit coordinates as airnormal.py (x right, y away from the camera, 1 unit = R metres of a real city); city(...) hangs everything under one empty.
import math, random
import bpy
import numpy as np
import airkit as A, dolkit as K, jet as J
from airkit import V, box, tube, revolve, mat, pbr
R = 59.0                                                                                           # real metres per unit, for the floors and windows
LOT = (-2.45, 2.45, -2.12, 2.00)                                                                   # the airport plot (grass)
US = [-2.76, -1.38, 0.0, 1.38, 2.76]; US = [US[0] - 1.45 * k for k in range(24, 0, -1)] + US + [US[-1] + 1.45 * k for k in range(1, 25)]
VS = [-5.9, -4.35, -2.60, -1.25, 0.0, 1.10, 2.31] + [2.31 + 1.25 * k for k in range(1, 30)]
half = lambda v: 0.36 if abs(v + 2.60) < 0.01 else 0.19 if abs(v - 2.31) < 0.01 else 0.15         # half width of a street
halfu = lambda u: 0.19 if abs(abs(u) - 2.76) < 0.01 else 0.15
inlot = lambda u, v, g=0.13: LOT[0] - g < u < LOT[1] + g and LOT[2] - g < v < LOT[3] + g
def flat(name, rects, z, m):
    """many flat rectangles (x, y, w, d) in one mesh"""
    vs, fs = [], []
    for x, y, w, d in rects: i = len(vs); vs += [(x - w / 2, y - d / 2, z), (x + w / 2, y - d / 2, z), (x + w / 2, y + d / 2, z), (x - w / 2, y + d / 2, z)]; fs.append((i, i + 1, i + 2, i + 3))
    me = bpy.data.meshes.new(name); me.from_pydata(vs, [], fs); me.materials.append(m); o = bpy.data.objects.new(name, me); K.sc.collection.objects.link(o); return o
def slabs(name, rects, z0, z1, m):
    vs, fs = [], []
    for x, y, w, d in rects:
        i = len(vs); vs += [(x + a * w / 2, y + b * d / 2, z) for z in (z0, z1) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; fs += [(i + 4, i + 5, i + 6, i + 7)] + [(i + q, i + (q + 1) % 4, i + 4 + (q + 1) % 4, i + 4 + q) for q in range(4)]
    me = bpy.data.meshes.new(name); me.from_pydata(vs, [], fs); me.materials.append(m); o = bpy.data.objects.new(name, me); K.sc.collection.objects.link(o); return o
def jn(o, name): bpy.context.view_layer.update(); return K.join(o, name)
def car(c, taxi=False):
    m = mat("tcar" + c, c, 0.25, coat=1.0); gl = mat("tgl", "#1c2a36", 0.06, coat=1.0); tyre = mat("tty", "#17181a", 0.8); lt = mat("tlt", "#ffffff", 0.3, emit="#fff4d8", estr=1.0); rd = mat("trd", "#d02a20", 0.3)
    p = [box("c", (0, 0, 0.0125), (0.078, 0.034, 0.013), m, bevel=0.004), box("c", (-0.004, 0, 0.0235), (0.042, 0.029, 0.011), gl, bevel=0.004), box("c", (-0.004, 0, 0.0295), (0.034, 0.027, 0.002), m), box("c", (0.0385, 0, 0.013), (0.002, 0.028, 0.004), lt), box("c", (-0.0385, 0, 0.013), (0.002, 0.028, 0.004), rd)] + [box("w", (x, y, 0.0065), (0.015, 0.006, 0.013), tyre, bevel=0.003) for x in (-0.024, 0.025) for y in (-0.016, 0.016)]
    if taxi: p.append(box("t", (-0.004, 0, 0.033), (0.006, 0.014, 0.005), lt))
    return jn(p, "car")
def bus(c):
    m = mat("tcar" + c, c, 0.3, coat=0.8); gl = mat("tgl", "#1c2a36", 0.06, coat=1.0); tyre = mat("tty", "#17181a", 0.8); w = mat("tbw", "#f2f3f2", 0.35, coat=0.5)
    return jn([box("b", (0, 0, 0.022), (0.190, 0.044, 0.030), m, bevel=0.004), box("b", (0, 0, 0.043), (0.186, 0.0448, 0.014), gl, bevel=0.002), box("b", (0, 0, 0.0525), (0.188, 0.043, 0.006), w, bevel=0.002)] + [box("w", (x, y, 0.008), (0.018, 0.006, 0.016), tyre, bevel=0.003) for x in (-0.06, 0.06) for y in (-0.021, 0.021)], "bus")
def person(shirt, legs, skin, hair, H=0.052):
    s = mat("ps" + shirt, shirt, 0.8); l = mat("pl" + legs, legs, 0.8); k = mat("pk" + skin, skin, 0.6); h = mat("ph" + hair, hair, 0.8); u = H
    return jn([revolve("b", [(0.38 * u, 0.0), (0.38 * u, 0.13 * u), (0.60 * u, 0.12 * u), (0.68 * u, 0.06 * u), (0.68 * u, 0.0)], s, n=8, axis="z"), revolve("h", [(0.66 * u, 0.0), (0.69 * u, 0.08 * u), (0.80 * u, 0.135 * u), (0.86 * u, 0.13 * u)], k, n=10, axis="z"), revolve("h", [(0.855 * u, 0.137 * u), (0.94 * u, 0.10 * u), (0.985 * u, 0.0)], h, n=10, axis="z")] + [tube("l", (q * 0.055 * u, 0, 0), (q * 0.055 * u, 0, 0.40 * u), 0.030 * u, l, n=6) for q in (-1, 1)] + [tube("a", (q * 0.13 * u, 0, 0.60 * u), (q * 0.17 * u, 0.02 * u, 0.36 * u), 0.024 * u, k, n=6) for q in (-1, 1)], "person")
def stall(c):
    """market stall: coloured sunshade over a small table with goods"""
    m = mat("us" + c, c, 0.7); w = mat("usw", "#f4efe2", 0.7); q = []
    for k in range(8): a0, a1 = k * math.pi / 4, (k + 1) * math.pi / 4; me = bpy.data.meshes.new("us"); me.from_pydata([(0, 0, 0.098), (0.062 * math.cos(a0), 0.062 * math.sin(a0), 0.070), (0.062 * math.cos(a1), 0.062 * math.sin(a1), 0.070)], [], [(0, 1, 2)]); me.materials.append(m if k % 2 else w); o = bpy.data.objects.new("us", me); K.sc.collection.objects.link(o); q.append(o)
    return jn(q + [tube("up", (0, 0, 0), (0, 0, 0.1), 0.0025, mat("uspole", "#6b5138", 0.6), n=6), box("tb", (0, 0, 0.022), (0.070, 0.045, 0.004), mat("ustb", "#9a6b3f", 0.6))] + [box("g", (-0.024 + 0.016 * k, 0, 0.029), (0.012, 0.030, 0.010), mat("usg" + g, g, 0.5), bevel=0.002) for k, g in enumerate(("#e8762c", "#c8322b", "#6fa53a", "#f0c430"))], "stall")
def city(U, TURN, cam, seed=11):
    """U metres per unit, TURN of the plot, cam = camera place in unit coordinates (x, y, z). returns (root, street trees [(x, y, height)] in units, mover(t))"""
    rs = random.Random(seed); hz = (4.5 * U, 46 * U, 0.74, "#dbe7f2"); asph = A.hazemat(pbr("asphalt_02", 4.0, tint="#74767a", bright=1.02, grime=0.2), *hz); pave = A.hazemat(pbr("concrete_pavers", 1.1, tint="#e6e1d6", bright=1.9, grime=0.15), *hz); wht = mat("cwht", "#eceae2", 0.7); yel = mat("cyel", "#e9b62a", 0.7); med = pbr("leafy_grass", 1.2, tint="#7fae4c", bright=1.1); E = []; trees = []; cells = []
    fwd = (math.sin(TURN), math.cos(TURN))                                                       # camera looks along world +y
    def seen(u, v, pad=1.6): a, b = u - cam[0], v - cam[1]; f = a * fwd[0] + b * fwd[1]; s = a * fwd[1] - b * fwd[0]; return f > -1.5 and abs(s) < 0.70 * max(f, 0) + pad, math.hypot(a, b)
    for i in range(len(US) - 1):
        for j in range(len(VS) - 1):
            u0, u1, v0, v1 = US[i] + halfu(US[i]), US[i + 1] - halfu(US[i + 1]), VS[j] + half(VS[j]), VS[j + 1] - half(VS[j + 1]); cu, cv = (u0 + u1) / 2, (v0 + v1) / 2
            if inlot(cu, cv): continue
            ok, d = seen(cu, cv)
            if ok and d < 44: cells.append((cu, cv, u1 - u0, v1 - v0, d))
    spots, plaza = [], []
    for k, (cu, cv, w, h, d) in enumerate(cells):
        park = rs.random() < 0.07 and cv > 2.5 or (cu > 2.9 and abs(cv) < 0.7 and cu < 4.2)
        if park and d < 16: trees += [(cu + rs.uniform(-0.42, 0.42) * w, cv + rs.uniform(-0.42, 0.42) * h, rs.uniform(0.15, 0.24)) for _ in range(12)]; E.append((cu, cv, w - 0.16, h - 0.16)); continue
        if -4.4 < cv < -2.9: plaza.append((cu, cv, w, h)); continue
        nx, ny = (2, 2) if d < 14 else (1, 2) if d < 24 else (1, 1)
        for a in range(nx):
            for b in range(ny):
                if cv < -2.9: H = rs.uniform(0.16, 0.34)
                elif cv < 2.4: H = rs.uniform(0.28, 0.62) + 0.10 * max(0, abs(cu) - 3.5)
                elif cv < 3.4: H = rs.uniform(0.26, 0.52)
                else: q = min(1.0, (cv - 3.4) / 9); H = rs.uniform(0.45, 0.95) + q * rs.uniform(0.2, 2.6) * (1.0 if rs.random() < 0.55 else 0.45)
                W, D = (w - 0.14) / nx - 0.05, (h - 0.14) / ny - 0.05; W *= rs.uniform(0.80, 1.0); D *= rs.uniform(0.80, 1.0); spots.append(((cu + (a - (nx - 1) / 2) * (w - 0.14) / nx) * R, (cv + (b - (ny - 1) / 2) * (h - 0.14) / ny) * R, W * R, D * R, H * R, rs.randrange(6), 0.0))
    print("CITY", len(cells), "blocks", len(spots), "buildings", flush=True); cars = []; folk = []
    def build():
        b = set(bpy.data.objects); A.city(spots, ground=0.0, haze=hz, seed=seed); new = [o for o in bpy.data.objects if o not in b]; e = K.empty("towers"); e.scale = (1 / R,) * 3
        for o in new: o.parent = e
        flat("asph", [(cam[0], 26, 100, 70)], -0.008, asph); slabs("pave", [c[:4] for c in cells], -0.01, 0.002, pave); x0, x1, y0, y1 = LOT; g = 0.12; slabs("pave2", [((x0 + x1) / 2, y0 - g / 2, x1 - x0 + 2 * g, g), ((x0 + x1) / 2, y1 + g / 2, x1 - x0 + 2 * g, g), (x0 - g / 2, (y0 + y1) / 2, g, y1 - y0), (x1 + g / 2, (y0 + y1) / 2, g, y1 - y0)], -0.01, 0.002, pave)
        if E: flat("park", E, 0.0035, med)
        flat("median", [((US[i] + US[i + 1]) / 2, -2.60, US[i + 1] - US[i] - 0.52, 0.07) for i in range(20, 28)], 0.001, med)
        # lane dashes, stop lines, zebra crossings close to the camera
        w, z, y = [], [], []; near = lambda u, v, r=10: seen(u, v, 1.0)[0] and seen(u, v)[1] < r and not inlot(u, v)
        for v in VS:
            for q in ((-0.19, 0.19) if abs(v + 2.60) < 0.01 else (0.0,)):
                for i in range(-90, 90):
                    u = i * 0.13
                    if near(u, v + q) and min(abs(u - s) for s in US) > 0.24: w.append((u, v + q, 0.06, 0.007))
        for u in US:
            for i in range(-50, 90):
                v = i * 0.13
                if near(u, v) and min(abs(v - s) - half(s) for s in VS) > 0.10: w.append((u, v, 0.007, 0.06))
            for v in VS:
                if not near(u, v, 8): continue
                H_, hu = half(v), halfu(u)
                for s in (-1, 1):
                    if not inlot(u, v + s * (H_ + 0.05), 0.0): z += [(u + (k - 3) * hu * 0.27, v + s * (H_ + 0.045), hu * 0.15, 0.07) for k in range(7)]
                    if not inlot(u + s * (hu + 0.05), v, 0.0): n = int(H_ / 0.045); z += [(u + s * (hu + 0.045), v + (k - (n - 1) / 2) * 0.085, 0.07, 0.042) for k in range(n)]
        flat("dash", w, -0.0065, wht); flat("zebra", z, -0.006, wht)
        # traffic: cars on the streets along x drive, the ones on the cross streets wait
        kinds = [car(c) for c in ("#c8322b", "#f2f3f4", "#2b5d9c", "#2e3338", "#9aa3ab", "#2f7d54")] + [car("#f2c21b", True)] * 3; buses = [bus("#d8442e"), bus("#2f6fb3")]; P = []
        for v in VS:
            if v > 9: continue
            for off, dr in (((-0.27, 1), (-0.12, 1), (0.12, -1), (0.27, -1)) if abs(v + 2.60) < 0.01 else ((-0.07, 1), (0.07, -1))):
                u = -12 + rs.uniform(0, 0.4)
                while u < 12:
                    u += rs.uniform(0.16, 0.44) if abs(v + 2.60) < 0.01 else rs.uniform(0.25, 0.9)
                    if near(u, v + off, 11) and not inlot(u, v): P.append((u, v + off, 0.0 if dr > 0 else math.pi, dr * (0.34 if abs(v + 2.60) < 0.01 else 0.26)))
        for u in US:
            for off, dr in ((0.07, 1), (-0.07, -1)):
                for v in VS:
                    if v > 9 or not near(u, v): continue
                    for k in range(rs.randrange(0, 4)):
                        y_ = v - dr * (half(v) + 0.15 + 0.10 * k)
                        if not inlot(u, y_) and min(abs(y_ - s) - half(s) for s in VS) > 0.04: P.append((u + off, y_, dr * math.pi / 2, 0.0))
        for u, v, h, sp in P: big = sp and rs.random() < 0.06; src = rs.choice(buses) if big else rs.choice(kinds); o = A.copies(src, [((u, v, -0.006), h, 1.0)])[0]; cars.append((o, u, sp))
        # people on the pavements
        who = [person(*q) for q in (("#c8322b", "#27303c", "#a86f48", "#1c1512"), ("#f2f3f4", "#1f2a44", "#e3b48c", "#3a2616"), ("#2b6cb0", "#3a3a3e", "#7a4a2c", "#15100d"), ("#e9b62a", "#22303a", "#c98e62", "#22160f"), ("#3f8f5b", "#4a3a2c", "#f0cba6", "#5a3a1e"), ("#7c4d9e", "#1d1f24", "#8f5b38", "#15100d"), ("#1f2430", "#1f2430", "#e8bd98", "#b9b9b9"))]; Q = []
        for _ in range(150): Q.append((rs.uniform(-2.5, 2.5), LOT[2] - 0.06 + rs.uniform(-0.04, 0.04), 0))
        for _ in range(170): Q.append((rs.uniform(-2.6, 3.4), -2.96 - 0.035 + rs.uniform(-0.03, 0.03), 0))
        for s in (-1, 1): Q += [(s * 2.51 + rs.uniform(-0.04, 0.04), rs.uniform(-2.1, 2.0), 1) for _ in range(50)] + [(s * 2.985 + rs.uniform(-0.025, 0.025), rs.uniform(-2.2, 2.0), 1) for _ in range(45)]
        for _ in range(60): Q.append((rs.uniform(-2.5, 2.5), LOT[3] + 0.06 + rs.uniform(-0.03, 0.03), 0))
        stalls = [stall(c) for c in ("#c8322b", "#2b6cb0", "#e9a62a", "#2f8f5b")]; ps = []
        for cu, cv, w_, h_ in plaza:
            flat("bed", [(cu, cv - 0.16, w_ * 0.34, 0.20)], 0.0045, med); slabs("kerb", [(cu, cv - 0.16, w_ * 0.34 + 0.02, 0.22)], 0, 0.004, mat("ckerb", "#cfc8ba", 0.8)); P2 = [(cu + (k - 2) * w_ * 0.20 + rs.uniform(-0.02, 0.02), cv + h_ * 0.30 + rs.uniform(-0.02, 0.02)) for k in range(5)] + [(cu + q * w_ * 0.36, cv + y_) for q in (-1, 1) for y_ in (0.10, -0.12, -0.32)]
            for x_, y_ in P2: A.copies(rs.choice(stalls), [((x_, y_, 0.002), rs.uniform(0, 6.28), rs.uniform(0.95, 1.1))]); ps.append((x_, y_))
            n = 0
            while n < 62:
                x_, y_ = cu + rs.uniform(-0.48, 0.48) * w_, cv + rs.uniform(-0.48, 0.48) * h_
                if min(math.hypot(x_ - a, y_ - b) for a, b in ps) < 0.06 or (abs(x_ - cu) < w_ * 0.19 and abs(y_ - cv + 0.16) < 0.13): continue
                Q.append((x_, y_, 2)); n += 1
        for u, v, ax in Q:
            if ax == 0 and v < -2.9 and min(abs(u - s) for s in US) < 0.17: continue
            if ax == 1 and abs(u) > 2.9 and min(abs(v - s) for s in VS) < 0.17: continue
            dr = rs.choice((-1, 1)); o = A.copies(rs.choice(who), [((u, v, 0.002), rs.uniform(-0.3, 0.3), rs.uniform(0.88, 1.08))])[0]; folk.append((o, u, v, ax, dr * rs.uniform(0.0, 0.05)))
    root = K.group(build, name="city"); root.scale = (U,) * 3; root.rotation_euler = (0, 0, TURN)
    trees += [(x0_, LOT[2] - 0.10, rs.uniform(0.13, 0.18)) for x0_ in np.arange(-2.4, 2.41, 0.40)] + [(x0_, LOT[3] + 0.09, rs.uniform(0.15, 0.21)) for x0_ in np.arange(-2.4, 2.41, 0.28)] + [(s * 2.545, y_, rs.uniform(0.14, 0.2)) for s in (-1, 1) for y_ in np.arange(-1.9, 1.95, 0.36)] + [(x0_, -3.05, rs.uniform(0.12, 0.17)) for x0_ in np.arange(-2.3, 3.6, 0.36) if min(abs(x0_ - s) for s in US) > 0.22] + [(a + q * 0.12, b - 0.16, rs.uniform(0.14, 0.2)) for a, b, _, _ in plaza for q in (-1, 0, 1)]
    def mover(t):
        for o, u, sp in cars:
            if sp: o.location.x = u + sp * (t - 1.2)
        for o, u, v, ax, sp in folk:
            if ax < 2: o.location.x, o.location.y = (u + sp * (t - 1.2), v) if ax == 0 else (u, v + sp * (t - 1.2))
    return root, trees, mover
