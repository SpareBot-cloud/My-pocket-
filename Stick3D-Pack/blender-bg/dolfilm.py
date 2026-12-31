# Film people of the one dollar counterfeiter Short: courthouse steps with movie cameras (S12) and the studio lot with the MISTER 880 poster (S13).
import math, random
import bpy
from mathutils import Vector as V
from PIL import Image, ImageDraw, ImageFilter
import dolkit as K, dolprops as D
from dolkit import box, tube, revolve, mat, ease, paint, pbr, ph, Person
from dolroom import br, blink, P
FT = lambda n: n + "-Regular"
CRK = lambda: mat("crackle", "#1c1d1f", 0.55, coat=0.25, grime=0.3)
def legs(top, r=0.55, n=3, a0=0.5, wood=True):
    """wooden film tripod under the point top"""
    w = pbr("oak_veneer_01", 0.7, local=False, tint="#c08a52", coat=0.3) if wood else K.STEEL(); x, y, z = top
    for i in range(n):
        a = a0 + 2 * math.pi * i / n; d = V((math.cos(a), math.sin(a), 0)); s = V((-d.y, d.x, 0)); f = V((x, y, 0)) + d * r; t = V((x, y, z)) + d * 0.05
        if wood: [tube("lg", t + s * 0.045 * q, f.lerp(t, 0.42) + s * 0.030 * q, 0.013, w, n=8) for q in (-1, 1)]; tube("lg2", t.lerp(f, 0.35), f, 0.014, w, n=8); box("cl", f.lerp(t, 0.46), (0.05, 0.05, 0.035), K.BRASS(), bevel=0.006); revolve("sp", [(0.0, 0.0), (0.05, 0.012)], K.STEEL(), n=8, axis="z", c=(f.x, f.y, 0))
        else: tube("lg", t, f, 0.016, w, n=8)
def movie_camera(h=1.42):
    """1940s studio film camera with a double film magazine, lens toward -y; origin on the ground. returns (root, head)"""
    b, st, br_ = CRK(), K.CHROME(), K.BRASS()
    def hd():
        box("body", (0, 0.02, 0.16), (0.20, 0.30, 0.26), b, bevel=0.022); box("door", (-0.103, 0.02, 0.16), (0.008, 0.24, 0.20), b, bevel=0.012); [tube("kn", (-0.108, 0.02 + dy, 0.16 + dz), (-0.125, 0.02 + dy, 0.16 + dz), 0.014, st, n=18) for dy, dz in ((-0.09, 0.07), (0.09, 0.07), (0.0, -0.06))]; box("plate", (0, 0.02, 0.015), (0.16, 0.30, 0.03), st, bevel=0.006)
        for y, r in ((-0.085, 0.142), (0.165, 0.142)): revolve("mag", [(-0.05, 0), (-0.05, r * 0.93), (-0.042, r), (0.042, r), (0.05, r * 0.93), (0.05, 0)], b, n=56, axis="x", c=(0, y, 0.425)); [revolve("rib", [(s * 0.050, r * 0.55), (s * 0.055, r * 0.60), (s * 0.050, r * 0.65)], b, n=48, axis="x", c=(0, y, 0.425)) for s in (-1, 1)]; [tube("hub", (s * 0.05, y, 0.425), (s * 0.066, y, 0.425), 0.022, st, n=20) for s in (-1, 1)]
        box("neck", (0, 0.04, 0.315), (0.085, 0.24, 0.07), b, bevel=0.01); revolve("tur", [(-0.165, 0), (-0.165, 0.085), (-0.135, 0.090), (-0.13, 0.0)], st, n=40, axis="y", c=(0, 0, 0.16))
        for a, L in ((-0.5, 0.09), (1.6, 0.06), (3.7, 0.05)): c = V((0.045 * math.sin(a), 0, 0.16 - 0.045 * math.cos(a))); tube("lens", c + V((0, -0.16, 0)), c + V((0, -0.16 - L, 0)), 0.030, b, n=28); tube("lr", c + V((0, -0.16 - L, 0)), c + V((0, -0.168 - L, 0)), 0.031, st, n=28); tube("lg", c + V((0, -0.169 - L, 0)), c + V((0, -0.1695 - L, 0)), 0.024, mat("lensgl", "#16233a", 0.03, coat=1.0), n=28)
        [box("mb", (sx * 0.105, -0.31, 0.165), (0.008, 0.10, 0.17), b, rot=(0, 0, sx * 0.25)) for sx in (-1, 1)]; [box("mb", (0, -0.31, 0.165 + sz * 0.088), (0.21, 0.10, 0.008), b, rot=(-sz * 0.25, 0, 0)) for sz in (-1, 1)]; [tube("rod", (sx * 0.06, -0.12, 0.045), (sx * 0.06, -0.34, 0.045), 0.006, st, n=8) for sx in (-1, 1)]
        tube("vf", (0.135, 0.20, 0.235), (0.135, -0.14, 0.235), 0.024, b, n=20); revolve("eye", [(0.20, 0.026), (0.23, 0.036), (0.235, 0.030), (0.235, 0.0)], K.RUBBER(), n=24, axis="y", c=(0.135, 0, 0.235)); tube("crank", (0.10, 0.10, 0.10), (0.14, 0.10, 0.10), 0.008, st, n=10); tube("crank", (0.14, 0.10, 0.10), (0.14, 0.14, 0.05), 0.007, st, n=10); tube("crg", (0.14, 0.14, 0.05), (0.19, 0.14, 0.05), 0.011, br_, n=12); tube("pan", (0.0, 0.14, -0.02), (0.05, 0.50, -0.13), 0.011, st, n=10); tube("pang", (0.05, 0.50, -0.13), (0.065, 0.61, -0.165), 0.017, K.RUBBER(), n=14)
    e = K.empty("moviecam"); hdg = K.group(hd, (0, 0, h), name="camhead"); hdg.parent = e; s = K.group(lambda: (legs((0, 0, h - 0.07)), revolve("fh", [(h - 0.10, 0.0), (h - 0.10, 0.075), (h - 0.05, 0.085), (h - 0.03, 0.05), (h, 0.05), (h, 0)], K.STEEL(), n=32, axis="z"))); s.parent = e; return e, hdg
def studio_lamp(h=1.75, on=4.0, r=0.21, tilt=0.12):
    """lens spotlight on a stand, light toward -y. returns (root, head)"""
    b = paint("#5e6a5c", 0.4, 0.5, coat=0.2); ir = K.IRON()
    def hd():
        revolve("hs", [(-0.20, r * 0.96), (-0.20, r * 1.06), (-0.16, r * 1.06), (-0.16, r), (0.16, r), (0.22, r * 0.86), (0.25, r * 0.5), (0.255, 0)], b, n=56, axis="y"); [revolve("vent", [(y, r * 1.0), (y + 0.012, r * 1.05), (y + 0.024, r * 1.0)], b, n=48, axis="y") for y in (-0.08, -0.03, 0.02, 0.07)]; box("chim", (0, 0.03, r * 1.05), (0.14, 0.18, 0.07), b, bevel=0.012); lg = mat("lamplens%.1f" % on, "#fff2d8", 0.15, emit="#ffe3ae", estr=on, coat=1.0)
        for i in range(7): q0, q1 = r * 0.95 * i / 7, r * 0.95 * (i + 1) / 7; revolve("fz", [(-0.185 - 0.010 * (1 - i / 9), q0), (-0.176, q1)], lg, n=48, axis="y")
        for sx in (-1, 1): box("bd", (sx * (r * 1.06 + 0.035), -0.30, 0), (0.007, 0.23, r * 1.7), b, rot=(0, 0, sx * -0.42)); box("bd", (0, -0.30, sx * (r * 1.06 + 0.035)), (r * 1.7, 0.23, 0.007), b, rot=(sx * 0.42, 0, 0))
        [tube("yk", (sx * (r + 0.05), 0, 0), (sx * (r + 0.05), 0, -r - 0.10), 0.011, ir, n=10) for sx in (-1, 1)]; tube("yk2", (-r - 0.05, 0, -r - 0.10), (r + 0.05, 0, -r - 0.10), 0.011, ir, n=10); [tube("kb", (sx * (r + 0.0), 0, 0), (sx * (r + 0.085), 0, 0), 0.026, K.RUBBER(), n=16) for sx in (-1, 1)]
    e = K.empty("lamp"); hg = K.group(hd, (0, 0, h), name="lamphead"); hg.parent = e; hg.rotation_euler = (tilt, 0, 0)
    def st(): tube("p1", (0, 0, 0.35), (0, 0, h - 0.5), 0.022, ir); tube("p2", (0, 0, h - 0.6), (0, 0, h - r - 0.10), 0.015, K.STEEL()); revolve("col", [(h - 0.62, 0.03), (h - 0.56, 0.03)], ir, n=20, axis="z"); legs((0, 0, 0.45), 0.42, 3, 0.2, wood=False); [revolve("cst", [(-0.015, 0), (-0.015, 0.035), (0.015, 0.035), (0.015, 0)], K.RUBBER(), n=20, axis="x", c=(0.42 * math.cos(0.2 + i * 2.094), 0.42 * math.sin(0.2 + i * 2.094), 0.035)) for i in range(3)]
    s = K.group(st); s.parent = e; return e, hg
def column(x, y, z0, h, r=0.42):
    """fluted stone column with base and capital"""
    m = pbr("white_sandstone_blocks_02", 3.0, tint="#e9e0cd", nstr=0.4, grime=0.2); n = 24; k = 8; rings = []
    for t in (0.0, 0.33, 0.66, 1.0): q = r * (1 - 0.14 * t * t); rings.append([V((x + q * (1 - 0.055 * max(0, math.sin(math.pi * (j % k) / k)) ** 0.7) * math.cos(2 * math.pi * j / (n * k)), y + q * (1 - 0.055 * max(0, math.sin(math.pi * (j % k) / k)) ** 0.7) * math.sin(2 * math.pi * j / (n * k)), z0 + 0.32 + (h - 0.75) * t)) for j in range(n * k)])
    import jet as J; J.loft("col", rings, [m], crease=60); revolve("base", [(z0 + 0.12, r * 1.30), (z0 + 0.20, r * 1.32), (z0 + 0.24, r * 1.12), (z0 + 0.30, r * 1.16), (z0 + 0.33, r * 1.0)], m, n=64, axis="z", c=(x, y, 0)); box("pl", (x, y, z0 + 0.06), (r * 2.75, r * 2.75, 0.12), m, bevel=0.015); revolve("cap", [(z0 + h - 0.45, r * 0.87), (z0 + h - 0.40, r * 0.95), (z0 + h - 0.36, r * 0.88), (z0 + h - 0.26, r * 0.90), (z0 + h - 0.16, r * 1.15)], m, n=64, axis="z", c=(x, y, 0)); box("ab", (x, y, z0 + h - 0.08), (r * 2.5, r * 2.5, 0.16), m, bevel=0.02)
def inscription(tx, w, h):
    im = Image.new("RGBA", (int(w * 260), int(h * 260)), (0, 0, 0, 0)); d = ImageDraw.Draw(im); f = K.fit(d, tx, "CinzelDecorative-Bold" if False else "YesevaOne-Regular", im.width * 0.96, im.height * 0.9); d.text((im.width / 2 + 3, im.height / 2 + 3), tx, font=f, fill=(255, 250, 235, 255), anchor="mm"); d.text((im.width / 2, im.height / 2), tx, font=f, fill=(52, 42, 32, 255), anchor="mm"); return K.save(im, "ins_" + tx.replace(" ", "_") + ".png")
def s12():
    st = pbr("white_sandstone_blocks_02", 2.4, tint="#e4dac6", grime=0.25); sm = pbr("concrete_wall_008", 1.6, tint="#e8dfcd", grime=0.2, bright=1.25); K.ground("pl", -20, 20, -12, 3.0, pbr("concrete_floor_worn_001", 2.6, grime=0.3)); N = 10; RUN, RISE = 0.36, 0.15
    for i in range(N): box("step", (0, 0.2 + RUN * i + (6.0 - RUN * i) / 2, RISE * (i + 0.5)), (13.0, 6.0 - RUN * i + 0.02, RISE - 0.004), sm, bevel=0.012)
    top = N * RISE; CH = 3.75; Y = 0.2 + N * RUN + 1.0; [column(x, Y, top, CH, 0.38) for x in (-5.4, -3.25, -1.25, 1.25, 3.25, 5.4)]; box("arch", (0, Y, top + CH + 0.45), (13.0, 1.3, 0.9), st, bevel=0.03); box("arch2", (0, Y - 0.12, top + CH + 1.0), (13.3, 1.7, 0.22), st, bevel=0.03); box("ped2", (0, Y + 1.5, top + CH + 1.6), (13.0, 3.5, 1.1), st); box("insb", (0, Y - 0.66, top + CH + 0.45), (5.2, 0.04, 0.74), paint("#d9cdb2", 0.8, 0.25), bevel=0.012); K.quad("ins", (0, Y - 0.684, top + CH + 0.45), 4.6, 0.62, K.pic(inscription("COURT HOUSE", 4.6, 0.62), 0.8, alpha=True)); [box("ped", (sx * 7.0, 2.0, 0.85), (1.0, 4.2, 1.7), st, bevel=0.03) for sx in (-1, 1)]
    K.wall("bk", (-7.5, Y + 2.6), (7.5, Y + 2.6), top, top + CH, st, [(6.35, 8.65, -0.0 + top, top + 3.4), (2.9, 4.3, top + 0.8, top + 3.2), (10.7, 12.1, top + 0.8, top + 3.2)], 0.35); dw = pbr("dark_wood", 1.0, coat=0.4, bright=1.6); box("dr", (0, Y + 2.85, top + 1.3), (2.3, 0.08, 2.6), dw); [box("dp", (sx * 0.56, Y + 2.79, top + z), (0.85, 0.05, hh), dw, bevel=0.03) for sx in (-1, 1) for z, hh in ((0.62, 0.85), (1.82, 1.25))]; box("dm", (0, Y + 2.78, top + 1.3), (0.05, 0.06, 2.6), dw); box("dt", (0, Y + 2.8, top + 2.66), (2.3, 0.12, 0.14), dw); K.quad("tr", (0, Y + 2.86, top + 3.05), 2.3, 0.7, mat("dkgl", "#2c3840", 0.08, coat=1.0)); [K.quad("wn", (x, Y + 2.85, top + 2.0), 1.4, 2.4, mat("dkgl", "#2c3840", 0.08, coat=1.0)) for x in (-3.9, 3.9)]; box("ceil", (0, Y + 1.9, top + CH + 0.08), (13, 2.4, 0.1), st); K.ground("terr", -7, 7, Y - 1.2, Y + 2.7, sm, z=top + 0.002)
    ml = [ph("street_lamp_02", (sx * 4.2, -0.9, 0), 0, size=3.4) for sx in (-1, 1)]; K.world("kloofendal_48d_partly_cloudy_puresky", 0.9, rot=70); K.sun(-125, 44, 7.5, 0.55, "#ffefd4"); K.sc.view_settings.exposure = 0.35
    c1, h1 = movie_camera(1.32); c1.location = (-0.74, -1.55, 0); c2, h2 = movie_camera(1.45); c2.location = (1.55, 0.02, 0); l1, g1 = studio_lamp(1.70, 5.0); l1.location = (1.05, -1.30, 0); l2, g2 = studio_lamp(2.05, 5.0); l2.location = (-1.52, 0.02, 0); old = Person("old", 0.02, 0.80, 1.55, z=0.30, glow=0.12); ca, cb, m2 = Person("crewA", -0.58, 0.08, 1.66, glow=0.12), Person("crewB", 0.68, 0.02, 1.70, glow=0.12), Person("man2", 1.98, 0.42, 1.74, z=0.15, glow=0.12)
    mg = K.group(lambda: [revolve("mg", [(0.0, 0.026), (0.03, 0.030), (0.26, 0.085), (0.30, 0.112), (0.297, 0.106), (0.03, 0.024), (0.0, 0.020)], paint("#a8322a", 0.4, 0.4, coat=0.3), n=40, axis="x"), tube("mh", (0.13, 0, -0.05), (0.13, 0, -0.12), 0.010, K.IRON())]); mg.location = (0.54, -0.08, 1.375); mg.rotation_euler = (0, 0.10, math.radians(172))
    sp = [K.area((0, 0, 0), (0, 0, 1), 0.35, 1, "#ffe0a8") for _ in range(2)]; tgt = V((0.02, 0.80, 1.45))
    def aim(root, head, k, side, tilt):
        bpy.context.view_layer.update(); d = tgt - root.location; a = math.atan2(d.y, d.x) + math.pi / 2; e = math.atan2(d.z - head.location.z, math.hypot(d.x, d.y)); head.rotation_euler = (-e * k * -1 if False else e * k * -1.0 + tilt * (1 - k), 0, a + side * (1 - k))
    def pose(t):
        z = ease(33.3, 35.0, t); K.camera((0.06 - 0.05 * z, -4.75 + 0.30 * z, 1.48), (0.02, 0.8, 1.66), 56, 5.0, 5.4 - 0.3 * z); sw = lambda a: (lambda q: q + 0.06 * math.sin(q * math.pi * 2.0) * (1 - q))(ease(a, a + 0.55, t))
        aim(c1, h1, sw(33.62), 1.5, 0); aim(c2, h2, sw(33.80), -1.4, 0); aim(l1, g1, sw(33.70), -1.35, 0.1); aim(l2, g2, sw(33.92), 1.2, 0.1); bpy.context.view_layer.update()
        for a, g, k in ((sp[0], g1, sw(33.70)), (sp[1], g2, sw(33.92))): M = g.matrix_world; a.location = M @ V((0, -0.40, 0)); a.rotation_euler = (M.to_3x3() @ V((0, 1, 0))).to_track_quat("Z", "Y").to_euler(); a.data.energy = 26 * k
        s = t > 34.05; old.pose(mood="shock" if s else "smile", look=[0, 0] if s else [0.5, 0.1], bob=br(t) + (1.8 * math.exp(-(t - 34.05) * 9) if s else 0), l=[-17, 74] if s else [-14, 41], r=[17, 74] if s else [14, 41], el="up" if s else "down", er="up" if s else "down", lh="open" if s else "relaxed", rh="open" if s else "relaxed", blink=False)
        ca.pose(mood="grin", look=[0.9, -0.2], bob=br(t * 2), l=[-13, 41], r=[15, 43], rh="relaxed", blink=blink(t)); cb.pose(mood="smile", look=[-0.9, -0.1], bob=br(t * 2, 0.5, 0.5), l=cb.hand(V((0.46, -0.06, 1.27))), lh="fist", r=[14, 41], blink=blink(t, 1.0)); m2.pose(mood="grin", look=[-0.9, 0], bob=br(t), l=[-14, 41], r=[14, 41], blink=blink(t, 0.4))
    return pose

# ---------------------------------------------------------------- S13 studio lot
def movie_poster():
    """own design: the story's old man, a sunburst and flying notes. No real actors, not the original artwork"""
    w, h = 1200, 1680; im = Image.new("RGB", (w, h), "#e8b23a"); d = ImageDraw.Draw(im, "RGBA"); c = (w / 2, 900)
    for i in range(28):
        if i % 2: a0, a1 = 2 * math.pi * i / 28, 2 * math.pi * (i + 1) / 28; d.polygon([c, (c[0] + 2200 * math.cos(a0), c[1] + 2200 * math.sin(a0)), (c[0] + 2200 * math.cos(a1), c[1] + 2200 * math.sin(a1))], fill="#f3cf6e")
    b = Image.open(P + "bill_wrong.png").convert("RGBA"); bw = 330; b = b.resize((bw, int(bw * b.height / b.width)), Image.LANCZOS)
    for x, y, r in ((40, 620, 24), (840, 560, -20), (30, 1080, -14), (850, 1060, 18), (90, 850, 6), (820, 820, -6)): q = b.rotate(r, expand=True, resample=Image.BICUBIC); im.paste(q, (x, y), q)
    spec = {"o": "old", "s": {"mood": "grin", "look": [0.3, 0.1], "l": [-14, 47], "r": [16, 82], "er": "up", "rh": "point", "lh": "fist"}}; K.draw_cards([spec]); m = Image.open(K._cpath(spec)).convert("RGBA"); k = 1.62; m = m.resize((int(720 * k), int(1280 * k)), Image.LANCZOS); sh = Image.new("RGBA", m.size, (60, 20, 10, 0)); sh.putalpha(m.getchannel("A").point(lambda v: int(v * 0.35))); im.paste(sh, (int(w / 2 - 360 * k) + 22, 268), sh); im.paste(m, (int(w / 2 - 360 * k), 250), m)
    d = ImageDraw.Draw(im); d.rectangle([0, 0, w, 420], fill="#a51f1a"); d.rectangle([0, 418, w, 432], fill="#2a1a14"); f = K.fit(d, "MISTER 880", FT("AlfaSlabOne"), 1090, 300); d.text((w / 2 + 7, 237), "MISTER 880", font=f, fill="#2a1a14", anchor="mm"); d.text((w / 2, 230), "MISTER 880", font=f, fill="#fbe7b4", anchor="mm"); d.text((w / 2, 88), "THE TRUE STORY OF", font=K.fit(d, "THE TRUE STORY OF", FT("BebasNeue"), 700, 84), fill="#f3cf6e", anchor="mm"); d.text((w / 2, 366), "THE ONE DOLLAR MAN", font=K.fit(d, "THE ONE DOLLAR MAN", FT("BebasNeue"), 800, 84), fill="#f3cf6e", anchor="mm")
    d.rectangle([0, 1490, w, h], fill="#1f4a52"); d.rectangle([0, 1478, w, 1490], fill="#2a1a14"); d.text((w / 2, 1585), "COMING SOON", font=K.fit(d, "COMING SOON", FT("Limelight"), 900, 150), fill="#fbe7b4", anchor="mm"); d.rectangle([10, 10, w - 10, h - 10], outline="#2a1a14", width=10); return K.save(im, "mister880.png")
def palm(loc, h=9.0, seed=1):
    x, y, z = loc; rs = random.Random(seed); m = pbr("bark_willow", 0.8, tint="#b49a78"); lean = V((rs.uniform(-0.5, 0.5), rs.uniform(-0.3, 0.3), 0)); pt = lambda t: V((x, y, z)) + lean * t * t * 1.6 + V((0, 0, h * t)); n = 34
    import jet as J; rg = []
    for i in range(n * 2): t = i / (n * 2 - 1); r = (0.20 - 0.07 * t) * (1.10 if i % 2 else 0.95); rg.append([pt(t) + V((r * math.cos(a * math.pi / 8), r * math.sin(a * math.pi / 8), 0)) for a in range(16)])
    J.loft("trunk", rg, [m], crease=20); c = pt(1.0); gm = mat("frond", "#6b7f45", 0.6, coat=0.1, grime=0.2); gd = mat("frondd", "#8d7a45", 0.8); vs, fs, mi = [], [], []
    for k in range(34):
        a = k * 2.399; up = 1.15 - 2.0 * (k / 34) ** 1.1; L = rs.uniform(1.9, 2.5); d = V((math.cos(a), math.sin(a), 0)); s = V((-d.y, d.x, 0)); P_ = lambda t: c + d * L * t * math.cos(up * (1 - t * 0.35)) + V((0, 0, L * (t * math.sin(up) - 1.05 * t ** 2.2 * 0.55)))
        for i in range(26):
            t = 0.10 + 0.9 * i / 26; p, q = P_(t), P_(t + 0.03); w = 0.55 * math.sin(math.pi * min(1, t * 0.9 + 0.12)) ** 0.7
            for sg in (-1, 1): o = len(vs); vs += [p, q, q + s * sg * w * 0.8 + (q - p) * 3.5 + V((0, 0, -0.28 * w)), p + s * sg * w * 0.82 + (q - p) * 3.5 + V((0, 0, -0.30 * w))]; fs.append((o, o + 1, o + 2, o + 3)); mi.append(1 if k > 28 else 0)
    me = bpy.data.meshes.new("fr"); me.from_pydata(vs, [], fs); me.materials.append(gm); me.materials.append(gd); me.polygons.foreach_set("material_index", mi); o = bpy.data.objects.new("fronds", me); K.sc.collection.objects.link(o)
def stage(x0, x1, y0, y1, h, num, col="#e3d2a8"):
    """sound stage: big plastered hall with a barrel roof, sliding door and a painted number"""
    m = pbr("beige_wall_001", 3.0, tint=col, grime=0.3); K.wall("st", (x0, y0), (x1, y0), 0, h, m); K.wall("st", (x1, y0), (x1, y1), 0, h, m); K.wall("st", (x0, y1), (x0, y0), 0, h, m); w = x1 - x0; rf = pbr("corrugated_iron_02", 2.0, bright=1.2); K.sheet("rf", 1, 1, rf, lambda u, v: (x0 - 0.3 + (w + 0.6) * u, y0 - 0.5 + (y1 - y0) * v, h + 1.9 * math.sin(math.pi * u)), 32, 1); K.sheet("gb", 1, 1, m, lambda u, v: (x0 + w * u, y0 + 0.02, h - 0.05 + v * 1.88 * math.sin(math.pi * u)), 32, 1)
    dg = paint("#4d6b5a", 0.5, 0.6); [box("dr", (x0 + w * 0.5 + sx * 1.35, y0 - 0.10, 2.1), (2.66, 0.12, 4.2), dg, bevel=0.01) for sx in (-1, 1)]; [box("rb", (x0 + w * 0.5 + sx * 1.35, y0 - 0.17, z), (2.6, 0.04, 0.12), dg) for sx in (-1, 1) for z in (0.3, 2.1, 3.9)]; K.quad("no", (x0 + w * 0.5, y0 - 0.03, h - 0.2), 4.2, 1.5, K.pic(K.sign("stage" + num, 4.2, 1.5, "#2a4a52", [("STAGE " + num, FT("AlfaSlabOne"), 0.62, 0.5, "#f3e3b8")], "#f3e3b8", px=200), 0.7))
def envelope():
    """fat brown envelope with a red string; lies along x, origin centre"""
    m = mat("kraft", "#c79a5b", 0.85, grime=0.3); box("env", (0, 0, 0), (0.30, 0.055, 0.19), m, bevel=0.020); K.sheet("flap", 1, 1, mat("kraft2", "#b98a4c", 0.85), lambda u, v: ((u - 0.5) * 0.29 * (0.25 + 0.75 * v), -0.0295, -0.005 + 0.095 * v), 8, 4); revolve("btn", [(-0.034, 0), (-0.034, 0.014), (-0.030, 0.014)], mat("redb", "#b3231b", 0.4), n=20, axis="y")
    [box("cash", (-0.05 + 0.05 * i, 0.006 * (i - 1), 0.105 + 0.008 * (i % 2)), (0.12, 0.012, 0.05), mat("cashp", "#b9c9a0", 0.85), rot=(0, 0.1 * (i - 1), 0)) for i in range(3)]
def s13():
    K.ground("lot", -40, 40, -10, 60, pbr("asphalt_02", 3.0, grime=0.2, bright=1.5)); stage(-13.5, -2.4, 13, 34, 7.0, "8"); stage(1.2, 13.0, 16, 38, 7.4, "9", "#dcc7a0"); [palm(p, h, i) for i, (p, h) in enumerate((((-3.6, 9.5, 0), 8.2), ((3.9, 8.0, 0), 7.4), ((5.8, 12.0, 0), 9.6), ((-6.4, 11.5, 0), 9.8), ((2.3, 14.5, 0), 9.0)))]; [box("pb", (x, y, 0.12), (1.1, 1.1, 0.24), pbr("concrete_wall_008", 1.0), bevel=0.03) for x, y in ((-3.6, 9.5), (3.9, 8.0))]
    PW, PH_, PZ, PY = 2.55, 3.57, 3.72, 3.3; mp = movie_poster(); K.quad("poster", (0.02, PY, PZ), PW, PH_, K.pic(mp, 0.55, coat=0.1)); wd = pbr("dark_wood", 1.0, bright=1.5); box("bk", (0.02, PY + 0.06, PZ), (PW + 0.22, 0.08, PH_ + 0.22), wd, bevel=0.01); [box("fr", (0.02 + sx * (PW / 2 + 0.05), PY - 0.01, PZ), (0.10, 0.08, PH_ + 0.22), wd, bevel=0.01) for sx in (-1, 1)]; [box("fr", (0.02, PY - 0.017, PZ + sz * (PH_ / 2 + 0.05)), (PW + 0.2, 0.08, 0.10), wd, bevel=0.01) for sz in (-1, 1)]; [box("leg", (0.02 + sx * 1.15, PY + 0.16, 2.7), (0.12, 0.12, 5.4), wd) for sx in (-1, 1)]; [tube("br", (0.02 + sx * 1.15, PY + 0.2, 3.2), (0.02 + sx * 1.15, PY + 1.6, 0), 0.05, wd) for sx in (-1, 1)]
    c1, h1 = movie_camera(1.42); c1.location = (1.62, 2.35, 0); h1.rotation_euler = (0, 0, -0.75); l1, g1 = studio_lamp(2.15, 0.0); l1.location = (-1.72, 2.75, 0); g1.rotation_euler = (0.15, 0, 0.6); ct, wh = D.pushcart(); ct.location = (-1.25, 1.75, 0); ct.rotation_euler = (0, 0, math.radians(200)); ct.scale = (0.9,) * 3
    K.world("kloofendal_48d_partly_cloudy_puresky", 0.9, rot=200, cam_strength=1.9); K.sun(-55, 47, 7.5, 0.55, "#ffeecb"); K.sc.view_settings.exposure = 0.3; old, boss = Person("old", -0.52, 0.95, 1.55, glow=0.12), Person("boss", 0.60, 1.00, 1.78, glow=0.12); en = K.group(envelope, name="env"); en.scale = (1.25,) * 3
    rr = random.Random(12); fly = []
    for i in range(20): n = D.note(s=i * 1.3, curl=3.2); n.scale = (1.7,) * 3; fly.append((n, rr.uniform(34.6, 38.2), rr.uniform(-0.1, 0.35), rr.uniform(-1.0, 0.7), rr.uniform(0.75, 1.5), rr.uniform(0, 6), rr.uniform(3, 6)))
    top = [D.note(s=i, curl=2.0) for i in range(6)]
    for i, n in enumerate(top): n.scale = (1.7,) * 3; n.location = (-1.02 + 0.07 * math.cos(i * 2), 1.60 + 0.06 * math.sin(i * 2), 0.86 + 0.006 * i); n.rotation_euler = (0.1, 0.1, i * 1.1)
    def pose(t):
        z = ease(35.0, 38.8, t); K.camera((0.30 - 0.38 * z, -2.45 + 0.12 * z, 1.42), (0.03, 1.2, 1.80), 43, 6.3, 3.5); bpy.context.view_layer.update(); g = ease(35.9, 36.6, t); ep = V((0.24, 0.86, 1.02)).lerp(V((0.05, 0.86, 1.02)), g) + V((0, 0, 0.012 * math.sin(t * 5))); en.location = ep; en.rotation_euler = (0.12, -0.10, 0.05)
        for n, t0, vy, dz, vx, ph_, w in fly:
            k = (t - t0) % 3.6 if t >= t0 else (t - t0 + 3.6 if t - t0 > -3.6 and t0 - 3.6 > 33.2 else -1); n.hide_render = k < 0
            if k >= 0: n.location = (-1.02 + vx * k * 0.95, 1.55 - vy * k * 1.2, 0.95 + 0.95 * k ** 0.75 + dz * 0.25 * k + 0.13 * math.sin(k * w + ph_)); n.rotation_euler = (0.9 + 0.9 * math.sin(k * w * 0.8 + ph_), 0.6 * math.sin(k * w * 0.6), ph_ + k * 1.3 * (1 if vy > 0.12 else -1))
        boss.pose(mood="grin", look=[-0.7, 0.2], bob=br(t), l=boss.hand(ep + V((0.17, 0, -0.03))), lh="fist", r=[15, 43] if t < 37 else [17, 66 + 1.5 * math.sin(t * 6)], er="down", rh="relaxed" if t < 37 else "open", talk=False, blink=blink(t)); old.pose(mood="shock" if 35.6 < t < 36.5 else "grin", look=[0.6, 0.3], bob=br(t, 0.5, 0.6), r=old.hand(ep + V((-0.17, 0, -0.03))) if g > 0.6 else [15, 45 + 8 * g], rh="fist" if g > 0.6 else "open", l=[-14, 42] if t < 37.6 else [-17, 70], lh="relaxed" if t < 37.6 else "open", blink=blink(t, 0.8))
    return pose
