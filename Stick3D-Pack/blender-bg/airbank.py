# Bank places of the invisible airport Short: S2 (loading bay, money bags on a roller conveyor), S5 (giant money counter), S6 (front steps, three Spanish buyers).
import math, random
import bpy
import numpy as np
from mathutils import Vector, Matrix
from PIL import Image, ImageDraw
import airkit as A, dolkit as K, jet as J
from airkit import V, box, tube, revolve, mat, lin, ease, paint, pbr, ph, quad, sheet, sign, lerp, Person, br, blink
FT = lambda n: n + "-Regular"
# ---------------------------------------------------------------- S2
def conveyor(L=8.0, w=0.86, z=0.78, y0=0.0):
    """roller conveyor along y, rollers turn; returns the list of rollers"""
    bl = paint("#2f5f9e", 0.35, 0.5, coat=0.3); st = mat("roll", "#c3c8cd", 0.28, metal=1.0); dk = K.IRON(); rs = []
    K.group(lambda: [[box("rail", (s * (w / 2 + 0.045), y0 + L / 2, z - 0.05), (0.06, L, 0.15), bl, bevel=0.008) for s in (-1, 1)], [box("yl", (s * (w / 2 + 0.077), y0 + L / 2, z - 0.05), (0.004, L, 0.05), mat("haz", "#f2c230", 0.5)) for s in (-1, 1)], [[box("lg", (s * (w / 2 + 0.045), y0 + 0.35 + i * 1.55, (z - 0.12) / 2), (0.07, 0.07, z - 0.12), bl, bevel=0.006) for s in (-1, 1)] + [box("cr", (0, y0 + 0.35 + i * 1.55, 0.25), (w, 0.05, 0.05), bl), *[box("ft", (s * (w / 2 + 0.045), y0 + 0.35 + i * 1.55, 0.01), (0.14, 0.14, 0.02), dk) for s in (-1, 1)]] for i in range(int((L - 0.3) / 1.55) + 1)]])
    def rl(): revolve("r", [(-w / 2, 0.0), (-w / 2, 0.036), (w / 2, 0.036), (w / 2, 0.0)], st, n=20, axis="x"); box("mk", (0.18, 0, 0.0365), (0.10, 0.012, 0.0015), mat("rk", "#33363a", 0.6)); box("mk", (-0.22, 0, -0.0365), (0.07, 0.010, 0.0015), mat("rk", "#33363a", 0.6))
    o = K.group(rl, name="roller"); o.location = (0, y0 + 0.06, z); rs.append(o)
    for i in range(1, int(L / 0.105)): rs.append(K.copy(o, (0, y0 + 0.06 + i * 0.105, z), (i * 1.3, 0, 0)))
    return rs
def year_png(y):
    w, h = 900, 760; im = Image.new("RGB", (w, h), "#f8f5ec"); d = ImageDraw.Draw(im); d.rectangle([0, 0, w, 170], fill="#c8281f"); d.text((w / 2, 92), "CALENDAR", font=K.font(FT("BebasNeue"), 132), fill="#ffffff", anchor="mm"); d.text((w / 2, 430), str(y), font=K.ImageFont.truetype(A.INTER, 330), fill="#1b1c20", anchor="mm"); [d.rectangle([60 + q * 66, 650, 60 + q * 66 + 44, 690], fill="#d9d2c0") for q in range(12)]; d.rectangle([3, 3, w - 4, h - 4], outline="#cfc8b6", width=6); return K.save(im, f"year{y}.png")
def s2():
    W, D, Z = 2.35, 4.2, 4.1; wl = pbr("white_plaster_02", 2.2, tint="#fff3df", bright=1.45, sat=0.7, grime=0.12); fl = pbr("concrete_floor_worn_001", 2.6, tint="#f4eee0", bright=2.3, grime=0.1, coat=0.5); K.ground("fl", -W, W, -3.5, D + 0.25, fl); y0 = -3.5
    K.wall("bk", (-W, D), (W, D), 0, Z, wl, [(W - 1.35, W + 1.35, 0.0, 2.72)], 0.28); K.wall("l", (-W, y0), (-W, D), 0, Z, wl, [(3.2, 4.9, 2.1, 3.5), (5.6, 7.1, 2.1, 3.5)], -0.25); K.wall("r", (W, D), (W, y0), 0, Z, wl, [], -0.25); K.ground("cl", -W, W, y0, D, pbr("painted_plaster_wall", 2.0, tint="#efece4"), z=Z); bpy.data.objects["cl"].hide_render = True; [K.ground("cl2", -W, W, a, b, pbr("painted_plaster_wall", 2.0, tint="#f4f1ea", bright=1.25), z=Z) for a, b in ((1.5, D), (y0, -0.1))]; [box("tr", (0, y, Z + 0.05), (2 * W, 0.16, 0.24), paint("#e9e6dd", 0.5, 0.3)) for y in (1.5, -0.1)]; [box("tr2", (x, 0.7, Z + 0.05), (0.07, 1.7, 0.10), paint("#e9e6dd", 0.5, 0.3)) for x in (-1.2, 0, 1.2)]
    [box("stripe", (s * (W - 0.006), 0.35, 0.55), (0.012, 7.7, 1.1), paint("#3d7a5a", 0.5, 0.4)) for s in (-1, 1)]; [box("sb", (s * (1.35 + (W - 1.35) / 2), D - 0.006, 0.55), (W - 1.35, 0.012, 1.1), paint("#3d7a5a", 0.5, 0.4)) for s in (-1, 1)]
    st = K.STEEL(); [box("jb", (s * 1.40, D - 0.05, 1.36), (0.12, 0.14, 2.72), paint("#e9b52f", 0.4, 0.5), bevel=0.01) for s in (-1, 1)]; box("jt", (0, D - 0.05, 2.78), (2.92, 0.14, 0.12), paint("#e9b52f", 0.4, 0.5), bevel=0.01); revolve("shut", [(-1.42, 0.0), (-1.42, 0.21), (1.42, 0.21), (1.42, 0.0)], pbr("corrugated_iron_02", 0.5, bright=1.5), n=40, axis="x", c=(0, D - 0.30, 3.04)); [box("sl", (0, D - 0.16, 2.84 - 0.09 * i), (2.7, 0.03, 0.082), st, bevel=0.012) for i in range(3)]
    wd = A.wad(); [A.stacks(wd, s * (W - 0.40) - 0.1, 1.15 + 0.1, 2, 11, 4, z=zz, s=1.35, seed=int(zz * 9) + s) for s in (-1, 1) for zz in ()]
    # cash on pallets on both sides of the belt, as in the counting-room photo
    pal = pbr("wood_planks_grey", 1.0, tint="#d8b98a")
    for s, yy, seed in ((-1, 0.2, 1), (1, 0.9, 2), (-1, 2.3, 3), (1, 2.9, 4)): x = s * 1.42; [box("pl", (x, yy + q, 0.07), (0.86, 0.13, 0.05), pal, bevel=0.006) for q in (-0.28, -0.09, 0.10, 0.29)]; [box("pb", (x + q, yy, 0.025), (0.09, 0.72, 0.05), pal) for q in (-0.36, 0, 0.36)]; A.stacks(wd, x - 0.30, yy - 0.28, 3, 6, 15, z=0.096, s=1.28, seed=seed, rough=0.45)
    rs = conveyor(L=8.6, y0=-2.3); R_ = [o.location.y for o in rs]; BZ = 0.78 + 0.037; bags = [A.money_bag(0.335, i) for i in range(4)]; bags += [K.copy(bags[i % 4], (0, 0, 0)) for i in range(6)]; G = 0.98; VEL = 0.95
    # flip calendar hanging above the belt
    CY, CZ, CW, CH = 1.75, 2.90, 1.62, 1.36; yrs = [K.pic(year_png(y), 0.7, sss=0.15) for y in (1995, 1996, 1997, 1998)]; [A.twoside(m) for m in yrs]; box("cb", (0, CY + 0.05, CZ), (CW + 0.10, 0.04, CH + 0.12), pbr("dark_wood", 1.0, bright=1.6, coat=0.4), bevel=0.012); [tube("ch", (s * 0.55, CY + 0.05, CZ + CH / 2 + 0.05), (s * 0.55, CY + 0.05, Z), 0.010, st, n=8) for s in (-1, 1)]; [revolve("rg", [(0.030 * math.cos(a), 0.0) for a in (0, 1)], st) for _ in ()]; [[tube("sp", (x + 0.0, CY + 0.045 * math.cos(a), CZ + CH / 2 + 0.01 + 0.045 * math.sin(a)), (x + 0.0, CY + 0.045 * math.cos(b), CZ + CH / 2 + 0.01 + 0.045 * math.sin(b)), 0.007, st, n=6) for a, b in zip(np.linspace(0, 6.28, 11), np.linspace(0, 6.28, 11)[1:])] for x in np.linspace(-0.62, 0.62, 14)]
    pg = [sheet("pg", 1, 1, m, lambda u, v: ((u - 0.5) * CW, 0, (v - 1) * CH), 6, 40) for m in yrs]; [setattr(o, "location", (0, CY - 0.003 - 0.004 * (3 - i), CZ + CH / 2)) for i, o in enumerate(pg)]; FL = (3.30, 3.86, 4.42); bc = [sheet("pb", 1, 1, mat("pgback", "#f4f1e6", 0.8), lambda u, v: ((u - 0.5) * CW, 0.002, (v - 1) * CH), 6, 40) for _ in pg]; [setattr(o, "location", p.location + V((0, 0.0015, 0))) for o, p in zip(bc, pg)]
    def bend(o, k):
        """page rolled up from its lower edge, then the roll tips over the rings and hangs behind the board (the ceiling is close): k 0 hanging .. 1 gone behind"""
        n, vs = 40, []; x = y = z = 0.0; seg = CH / n; col = []; p = min(1.0, k / 0.72); p = p * p * (3 - 2 * p); a = 1.30 * math.pi * min(1.0, max(0.0, (k - 0.60) / 0.40)) ** 1.3; s0 = (1 - p) * (CH + 0.05)
        for j in range(n + 1):
            q = j * seg; col.append((y, z)); y -= math.sin(a) * seg; z -= math.cos(a) * seg
            if q >= s0: a += seg / (0.19 - 0.055 * (q - s0))
        for j in range(n + 1): yy, zz = col[n - j]; vs += [((i / 6 - 0.5) * CW, yy, zz) for i in range(7)]
        o.data.vertices.foreach_set("co", np.array(vs).ravel()); o.data.update()
    K.world("kloofendal_48d_partly_cloudy_puresky", 1.3, rot=60, tint="#cbe4ff", cam_strength=3.6); K.sun(68, 40, 9.0, 0.5, "#ffe9c4"); K.sc.view_settings.exposure = 0.60; K.area((0, D + 0.1, 1.5), (0, 0, 0.9), 2.4, 200, "#fff2d8", 2.5); K.area((0.8, -3.4, 3.4), (0, 1.5, 1.6), 2.5, 520, "#fff8ee", 1.8); K.area((0, 0.7, 4.0), (0, 1.4, 0), 2.4, 150, "#fff6e6", 1.2)
    K.ground("yard", -30, 30, D + 0.28, 60, pbr("concrete_pavement_02", 3.0, bright=1.4, grime=0.2)); A.city([(-16, 34, 14, 12, 11, 0, 0.1), (3, 44, 16, 12, 13, 3, 0), (20, 36, 13, 12, 10, 2, -0.2), (-34, 50, 18, 14, 16, 1, 0.2)], ground=0, haze=(20, 160, 0.55, "#e6eef4"), seed=3); [A.ph("jacaranda_tree", p, r, size=6.5) for p, r in ()]
    [K.beam([(-1.3 + 0.9 * i, D, 0.2), (-0.75 + 0.9 * i, D, 0.2), (-0.75 + 0.9 * i, D, 2.6), (-1.3 + 0.9 * i, D, 2.6)], (-0.28, -0.72, -0.52), 4.2, "#ffe8be", 0.10, 1.4) for i in range(3)]; A.ph("security_camera_01", (-1.75, D - 0.05, 3.35), math.radians(200), size=0.24)
    def pose(t):
        u = (t - 2.75) / 2.25; K.camera((1.02 - 0.16 * u, -2.35 + 0.30 * u, 2.02), (-0.02, 1.7, 1.66), 31, 8.0, 3.4); d = VEL * (t - 2.75)
        for o, y in zip(rs, R_): o.rotation_euler = (-(d / 0.036) + y * 12, 0, 0)
        for i, o in enumerate(bags): y = -1.95 + (i * G + d) % (len(bags) * G); o.location = (0.02 * math.sin(i * 2.1), y, BZ + 0.004 * abs(math.sin(y * 29))); o.rotation_euler = (0.02 * math.sin(y * 29 + i), 0.015 * math.sin(y * 21), 0.16 * math.sin(i * 3.7)); o.hide_render = False; [setattr(c, "hide_render", y < -1.9) for c in o.children]
        for i, (o, b) in enumerate(zip(pg, bc)): k = ease(FL[i] - 0.05, FL[i] + 0.40, t) if i < 3 else 0.0; bend(o, k); bend(b, k); o.hide_render = b.hide_render = k >= 0.97 or i > 0 and t < FL[i - 1] - 0.08
        K.sc["glow"] = [0, 0, 0, 1, 0]
    pose.blur = 0.5; return pose
# ---------------------------------------------------------------- S5
SEG = {"0": "abcdef", "1": "bc", "2": "abged", "3": "abgcd", "4": "fgbc", "5": "afgcd", "6": "afgedc", "7": "abc", "8": "abcdefg", "9": "abcdfg"}
def led_png(s, name):
    """green seven-segment display; s like $242,000,000 (always twelve places)"""
    cw, h = 138, 300; gap = 58; w = sum(gap if c == "," else cw for c in s) + 80; im = Image.new("RGB", (w, h), "#06110b"); d = ImageDraw.Draw(im); x = 40; on, off = "#54ff8e", "#0c2a18"
    for c in s:
        if c == ",": d.polygon([(x + 18, 236), (x + 40, 236), (x + 24, 278), (x + 8, 278)], fill=on); x += gap; continue
        if c == "$": d.text((x + cw / 2 - 6, h / 2 + 2), "$", font=K.ImageFont.truetype(A.INTER, 232), fill=on, anchor="mm"); x += cw; continue
        t, L, R_, T, M, B = 20, x + 14, x + cw - 20, 36, h / 2, h - 36; H_ = lambda y, l, r: [(l + 4, y), (l + 4 + t / 2, y - t / 2), (r - 4 - t / 2, y - t / 2), (r - 4, y), (r - 4 - t / 2, y + t / 2), (l + 4 + t / 2, y + t / 2)]; V_ = lambda xx, a, b: [(xx, a + 4), (xx + t / 2, a + 4 + t / 2), (xx + t / 2, b - 4 - t / 2), (xx, b - 4), (xx - t / 2, b - 4 - t / 2), (xx - t / 2, a + 4 + t / 2)]
        for k, p in {"a": H_(T, L, R_), "g": H_(M, L, R_), "d": H_(B, L, R_), "f": V_(L, T, M), "b": V_(R_, T, M), "e": V_(L, M, B), "c": V_(R_, M, B)}.items(): d.polygon(p, fill=on if c in SEG and k in SEG[c] else off)
        x += cw
    return K.save(im, name)
LOCK = 17.30
def count_at(t):
    """faster and faster, then locked on the word 'million dollars'"""
    if t >= LOCK: return 242000000
    u = max(0.0, (t - 15.0) / (LOCK - 15.0)); return int(242000000 * (0.012 + 0.985 * u ** 2.3)) // 7 * 7 % 242000000
def s5():
    gr, dk, acc = paint("#e7e3d8", 0.35, 0.35, coat=0.35), paint("#3a4048", 0.4, 0.4, coat=0.3), paint("#2f6f9e", 0.35, 0.3, coat=0.4); st = mat("roll", "#c3c8cd", 0.24, metal=1.0); rb = mat("rub", "#2a2b2e", 0.7); dw = A.glossy("rosewood_veneer1", 1.4, rough=0.10, bright=1.25); K.ground("desk", -3, 3, -4.5, 1.5, dw); wd = A.wad()
    def body():
        # feet, base, two side cheeks, hopper on top, sloping front with the display, open stacker below
        box("base", (0, 0.10, 0.06), (1.30, 0.86, 0.12), dk, bevel=0.03); [box("cheek", (s * 0.60, 0.10, 0.60), (0.13, 0.84, 1.02), gr, bevel=0.045) for s in (-1, 1)]; box("back", (0, 0.42, 0.60), (1.10, 0.18, 1.00), gr, bevel=0.03); box("mid", (0, 0.17, 0.86), (1.08, 0.52, 0.36), gr, bevel=0.03); [box("ln", (s * 0.60, -0.325, 0.60), (0.05, 0.006, 0.94), acc, bevel=0.002) for s in (-1, 1)]
        box("pan", (0, -0.14, 0.865), (1.10, 0.10, 0.36), dk, rot=(math.radians(-14), 0, 0), bevel=0.02); box("tray", (0, -0.07, 0.15), (1.02, 0.50, 0.03), st, bevel=0.008, rot=(math.radians(7), 0, 0))
        [box("hop", (s * 0.36, 0.14, 1.22), (0.025, 0.42, 0.30), st, bevel=0.006) for s in (-1, 1)]; box("hopb", (0, 0.34, 1.26), (0.74, 0.025, 0.40), st, bevel=0.006); box("hopf", (0, 0.12, 1.060), (0.72, 0.42, 0.03), dk, bevel=0.006); tube("rol", (-0.36, -0.06, 1.075), (0.36, -0.06, 1.075), 0.05, rb, n=28)
        for i, (c, x) in enumerate((("#3fbf5f", -0.42), ("#e0483a", -0.26), ("#e9b52f", -0.10))): revolve("btn", [(0.0, 0.046), (0.018, 0.046), (0.026, 0.036), (0.028, 0.0)], mat("btn" + c, c, 0.3, coat=0.6), n=28, axis="z", c=(x, -0.27, 0.0)) if False else None
    K.group(body); DT = math.radians(-14); disp = quad("disp", (0, -0.197, 0.868), 1.0, 0.22, mat("dispm", "#06110b", 0.2, coat=1.0), rot=(DT, 0, 0)); J.loft("dfr", [[V((x, 0, z)) for x, z in ((-a, -b), (a, -b), (a, b), (-a, b))] for a, b in ((0.505, 0.115), (0.535, 0.145))], [mat("dframe", "#15171a", 0.3, coat=0.5)], caps=(False, False)).location = (0, -0.199, 0.868); bpy.data.objects["dfr"].rotation_euler = (DT, 0, 0)
    def wheel():
        for k in (-0.19, 0.19):
            revolve("hub", [(k - 0.035, 0.0), (k - 0.035, 0.055), (k + 0.035, 0.055), (k + 0.035, 0.0)], st, n=24, axis="x")
            for i in range(12):
                a = i * math.pi / 6; pts = [V((k, (0.05 + 0.115 * q) * math.cos(a + 0.9 * q), (0.05 + 0.115 * q) * math.sin(a + 0.9 * q))) for q in np.linspace(0, 1, 7)]; J.loft("fin", [[p + V((-0.030, 0, 0)), p + V((0.030, 0, 0)), p + V((0.030, 0.003, 0.003)), p + V((-0.030, 0.003, 0.003))] for p in pts], [acc], crease=60)
        tube("ax", (-0.52, 0, 0), (0.52, 0, 0), 0.016, st, n=12)
    wh = K.group(wheel, (0, 0.05, 0.52), name="wheel"); nt = A.mirrorback(K.pic(A.note_png(), 0.72, sss=0.3)); NW, NH = 0.52, 0.222; hop = [sheet("hn", 1, 1, nt, lambda u, v, i=i: ((u - 0.5) * NW, (v - 0.5) * NH, 0.006 * math.sin(u * 4 + i)), 8, 3) for i in range(26)]; fall = [sheet("fn", 1, 1, nt, lambda u, v, i=i: ((u - 0.5) * NW, 0.03 * math.sin(u * math.pi) * (1 if i % 2 else -1), (v - 0.5) * NH), 10, 3) for i in range(8)]; stk = [sheet("sn", 1, 1, nt, lambda u, v, i=i: ((u - 0.5) * NW, (v - 0.5) * NH * 0.92, 0.007 * math.cos(u * 3 + i * 1.7)), 8, 3) for i in range(46)]; fly = [sheet("fl", 1, 1, nt, lambda u, v, i=i: ((u - 0.5) * 0.34, (v - 0.5) * 0.145, 0.03 * math.sin(u * 5 + i) + 0.012 * math.sin(v * 4)), 12, 4) for i in range(16)]; rr = random.Random(5); fp = [(rr.uniform(0, 1), rr.choice((-1, 1)) * rr.uniform(0.55, 1), rr.uniform(0.5, 1), rr.uniform(0, 6), rr.uniform(3, 6)) for _ in fly]
    for x, y, a, b, n, s, yw in ((-1.02, -0.30, 2, 3, 9, 1.15, 0.16), (0.82, -0.42, 2, 3, 5, 1.15, -0.2), (-1.35, 0.35, 3, 3, 16, 1.15, 0.05), (0.98, 0.30, 3, 3, 19, 1.15, 0.0), (-0.62, -0.70, 1, 2, 3, 1.15, 0.5), (0.45, -0.86, 1, 1, 2, 1.15, -0.5)): A.stacks(wd, x, y, a, b, n, s=s, seed=int(n + x * 5), yaw=yw, rough=0.4)
    # the sunny room behind: big window, blinds, plant, shelf
    wl = pbr("painted_plaster_wall", 2.4, tint="#ffdfae", bright=1.35); K.wall("bk", (-4, 3.4), (4, 3.4), -1.2, 6.5, wl, [(1.0, 3.55, 0.15, 3.3), (4.45, 7.0, 0.15, 3.3)], 0.3); [K.sash((x, 3.45, 1.725), 2.55, 3.15, paint("#f6f1e4", 0.4, 0.3), muntins=(1, 2), curtain="#f4e9d0") for x in (-1.725, 1.725)]; A.ph("potted_plant_01", (-0.16, 2.6, -0.75), 0.6, size=1.7); A.city([(-9 + 7.5 * i, 46 + 9 * (i % 3), 9, 9, 42 + 13 * ((i * 5) % 4), i % 6, 0.1 * i) for i in range(-4, 8)], ground=-22, haze=(20, 200, 0.6, "#dfeaf4"), seed=5); A.ph("desk_lamp_arm_01", (1.42, 0.95, 0.0), math.radians(215), size=0.95)
    K.world("kloofendal_48d_partly_cloudy_puresky", 1.2, rot=90, cam_strength=2.2); K.sun(60, 38, 8.5, 0.6, "#ffe6bc"); K.area((-1.9, -2.2, 2.9), (0, 0, 0.7), 2.0, 75, "#fff1da"); K.area((2.4, -1.4, 1.6), (0, 0, 0.7), 1.4, 22, "#dfeaff"); K.sc.view_settings.exposure = 0.45; gm = [None]; L_ = K.lamp((0, -0.50, 0.90), 0.0, "#60ff9a", 0.12); L_.visible_glossy = False
    def pose(t):
        z = ease(15.0, 18.45, t); sh = 0.004 * (1 - ease(LOCK, LOCK + 0.1, t)) * ease(15.6, 17.0, t); K.camera((0.30 - 0.20 * z + sh * math.sin(t * 71), -2.72 + 0.50 * z, 1.34 - 0.06 * z + sh * math.sin(t * 93)), (0.0, 0.0, 0.93), 32 + 2 * z, 5.6, 2.5 - 0.5 * z); u = min(1.0, (t - 15.0) / (LOCK - 15.0)); run = (t - 15.0) * 3 + 9 * u * u * 1.1 if t < LOCK else 12.9; on = t < LOCK
        txt = "$" + f"{count_at(t):09,d}".rjust(11, "0"); txt = "$" + "{:,}".format(count_at(t)).rjust(11); n_ = txt
        if not getattr(K, "DRY", False):
            d9 = f"{count_at(t):09d}"; s = f"${d9[:3]},{d9[3:6]},{d9[6:]}"; f = led_png(s, f"led_{s.replace(',', '').replace('$', '')}_{int(t >= LOCK)}.png"); im = bpy.data.images.load(f); m = K.pic(f, 0.15, emit=2.6 + (1.8 * math.exp(-(t - LOCK) * 5) if t >= LOCK else 0), coat=0.4); disp.data.materials[0] = m
        L_.data.energy = 3.0 + (9.0 * math.exp(-(t - LOCK) * 4) if t >= LOCK else 0); wh.rotation_euler = (-run * 2.4, 0, 0)
        for i, o in enumerate(hop): o.location = (0.008 * math.sin(i * 3), 0.13 + 0.006 * math.sin(i * 5), 1.085 + i * 0.0115 - (0.0115 * ((run * 7) % 1) if on else 0)); o.rotation_euler = (math.radians(4), 0, 0.012 * math.sin(i * 7))
        for i, o in enumerate(fall): k = ((run * 1.9 + i / len(fall)) % 1.0); o.hide_render = not on; o.location = (0.01 * math.sin(i * 9), -0.10 - 0.06 * math.sin(k * 3.1), 0.70 - 0.46 * k); o.rotation_euler = (math.radians(20 + 62 * k), 0, 0.03 * math.sin(i * 4))
        nn = int(lerp(5, len(stk), ease(15.0, LOCK, t)))
        for i, o in enumerate(stk): o.hide_render = i >= nn; o.location = (0.012 * math.sin(i * 2.7), -0.10 + 0.010 * math.sin(i * 4.3), 0.176 + i * 0.0042); o.rotation_euler = (math.radians(7), 0, 0.03 * math.sin(i * 3.1))
        for o, (p0, sx, v, a, w) in zip(fly, fp):
            k = t - 15.5 - p0 * 1.75; o.hide_render = k < 0
            if k >= 0: o.location = (sx * (0.20 + 0.85 * v * k), 0.05 - 0.75 * v * k * 0.8, 1.38 + 1.55 * v * k - 0.95 * k * k + 0.05 * math.sin(k * w)); o.rotation_euler = (0.9 * math.sin(k * w + a), 0.7 * math.sin(k * w * 0.8 + a), a + k * 1.5 * sx); o.hide_render = o.location.z < 0.05
        K.sc["glow"] = [0, -0.2, 0.868, 0.55, 0.22 + (0.8 * math.exp(-(t - LOCK) * 4) if t >= LOCK else 0)]
    pose.blur = 0.5; return pose
# ---------------------------------------------------------------- S6
def s6():
    import dolfilm as DF
    st = pbr("large_sandstone_blocks_01", 2.4, tint="#fbf1de", bright=1.55, sat=0.75, grime=0.08); sm = pbr("granite_tile", 1.6, tint="#efe8da", bright=1.3, grime=0.1); K.ground("pl", -30, 30, -14, 3.2, pbr("concrete_pavement_02", 2.2, tint="#efe6d6", bright=1.25, grime=0.15)); N, RUN, RISE = 7, 0.38, 0.15
    for i in range(N): box("step", (0, 0.9 + RUN * i + (6.0 - RUN * i) / 2, RISE * (i + 0.5)), (14.0, 6.0 - RUN * i + 0.02, RISE - 0.004), sm, bevel=0.014)
    top = N * RISE; CH = 4.3; Y = 0.9 + N * RUN + 0.9; [DF.column(x, Y, top, CH, 0.40) for x in (-5.5, -3.3, -1.35, 1.35, 3.3, 5.5)]; box("arch", (0, Y, top + CH + 0.45), (14.0, 1.3, 0.9), st, bevel=0.03); box("arch2", (0, Y - 0.12, top + CH + 1.0), (14.4, 1.8, 0.22), st, bevel=0.03)
    me = bpy.data.meshes.new("ped"); me.from_pydata([(-7.1, 0, 0), (7.1, 0, 0), (0, 0, 2.0), (-7.1, 1.2, 0), (7.1, 1.2, 0), (0, 1.2, 2.0)], [], [(0, 1, 2), (1, 4, 5, 2), (4, 3, 5), (3, 0, 2, 5)]); me.materials.append(st); o = bpy.data.objects.new("ped", me); K.sc.collection.objects.link(o); o.location = (0, Y - 0.5, top + CH + 1.1)
    im = Image.new("RGBA", (1400, 220), (0, 0, 0, 0)); d = ImageDraw.Draw(im); f = K.font(FT("YesevaOne"), 190); d.text((705, 116), "B A N K", font=f, fill=(255, 246, 220, 255), anchor="mm"); d.text((700, 110), "B A N K", font=f, fill=(78, 50, 12, 255), anchor="mm"); quad("ins", (0, Y - 0.66, top + CH + 0.45), 4.4, 0.69, K.pic(K.save(im, "ins_bank.png"), 0.6, alpha=True))
    K.wall("bk", (-8, Y + 2.4), (8, Y + 2.4), top, top + CH, st, [(6.7, 9.3, top, top + 3.5), (3.0, 4.6, top + 0.7, top + 3.3), (11.4, 13.0, top + 0.7, top + 3.3)], 0.35); gl = mat("dkgl", "#31454f", 0.05, coat=1.0); dw = pbr("dark_wood", 1.0, coat=0.5, bright=1.9); [box("dr", (s * 0.66, Y + 2.62, top + 1.35), (1.30, 0.08, 2.7), dw, bevel=0.01) for s in (-1, 1)]; [box("dp", (s * 0.66, Y + 2.56, top + z), (0.92, 0.05, hh), dw, bevel=0.03) for s in (-1, 1) for z, hh in ((0.62, 0.85), (1.90, 1.30))]; [revolve("kn", [(-0.05, 0.0), (-0.045, 0.035), (0.0, 0.035), (0.02, 0.015), (0.05, 0.015)], K.BRASS(), n=20, axis="y", c=(s * 0.10, Y + 2.50, top + 1.2)) for s in (-1, 1)]; quad("tr", (0, Y + 2.64, top + 3.1), 2.6, 0.8, gl); [quad("wn", (x, Y + 2.62, top + 2.0), 1.6, 2.6, gl) for x in (-4.2, 4.2)]; box("ceil", (0, Y + 1.5, top + CH + 0.08), (14, 2.6, 0.1), st)
    for s in (-1, 1): box("pd", (s * 3.95, 1.35, 0.55), (0.9, 1.5, 1.1), st, bevel=0.03); A.ph("planter_box_01", (s * 3.95, 1.35, 1.1), 0, size=0.5) if False else A.ph("potted_plant_04", (s * 3.95, 1.2, 1.1), s, size=1.15)
    K.world("kloofendal_48d_partly_cloudy_puresky", 1.0, rot=70, tint="#c4e2ff", cam_strength=3.2); K.sun(-128, 42, 8.2, 0.5, "#ffe6bd"); K.sc.view_settings.exposure = 0.42
    P3 = [Person("lead", 0, -0.55, 1.78, glow=0.10), Person("quest", 0, 0.05, 1.74, glow=0.10), Person("buyer", 0, 0.42, 1.71, glow=0.10)]; case = A.briefcase("#c3c9d0", "#8d949c", "BUYING", 0.50, 0.35, 0.10); X0 = (-0.30, -1.06, 0.42 - 2.25); SP = 0.50
    def pose(t):
        u = t - 18.45; z = ease(18.45, 22.15, t); dx = SP * u; K.camera((-0.42 + 1.50 * z, -4.15 + 0.25 * z, 0.98), (-0.52 + 1.72 * z, 0.3, 1.66), 44, 5.6, 3.6)
        for i, (p, x0) in enumerate(zip(P3, (0.02, -0.66, -1.20))):
            x = x0 + dx - 0.10; p.at(x, p.y, 0.0); w = 1.3 * i + dx; lk = [0.55, 0.0] if i == 0 else [0.6, 0.05]; md = "smirk" if i != 1 else "flat"
            if i == 0: p.pose(mood="smirk", look=lk, walk=w, dir=1, r=[14.5, 41], rh="fist", blink=blink(t, 0.2))
            else: p.pose(mood=md, look=lk, walk=w, dir=1, blink=blink(t, 0.9 * i))
        p = P3[0]; p.place(); import mathutils; h = p.h; lean = 3.0; bob = 41 * (1 - math.cos(math.radians(22 * math.sin((w0 := (1.3 * 0 + dx)) * 100 / h * 10 / (2 * 41 * math.sin(math.radians(22)) * 10) * math.pi)))); a = math.radians(lean); hx, hz = 14.5, 41 - bob - 4.4; lx, lz = hx * math.cos(a) + hz * math.sin(a), hz * math.cos(a) - hx * math.sin(a); c = p.o.matrix_world @ V((lx / 100 * h, -0.045, lz / 100 * h)); case.location = c; case.rotation_euler = (0, 0.04 * math.sin(dx * 7.5), 0.10); K.sc["glow"] = [0, 0, 0, 1, 0]
    pose.blur = 0.35; return pose
