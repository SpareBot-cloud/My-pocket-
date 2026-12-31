# Corner grocery (S4a) and the sunny shop street (S4b, S5) of the one dollar counterfeiter Short.
import math, random
import bpy
from mathutils import Vector as V
from PIL import Image, ImageDraw
import dolkit as K, dolprops as D
from dolkit import box, tube, revolve, mat, lin, ease, paint, pbr, ph, Person
from dolroom import br, blink, P, door, tiled
FD = {"alfa": "AlfaSlabOne-Regular", "lob": "Lobster-Regular", "bebas": "BebasNeue-Regular", "lime": "Limelight-Regular", "abril": "AbrilFatface-Regular", "rozha": "RozhaOne-Regular", "patua": "PatuaOne-Regular", "rye": "Rye-Regular", "type": "SpecialElite-Regular", "anton": "Anton-Regular"}

# ---------------------------------------------------------------- goods
LAB = [("PEAS", "#2f6b3a", "#f3e7c0"), ("TOMATOES", "#b32a1e", "#f6e6c4"), ("CORN", "#e0a526", "#5a2a14"), ("BEANS", "#6b3a22", "#f1dcae"), ("PEACHES", "#e58a4a", "#fff2d6"), ("SOUP", "#a3221d", "#ffffff"), ("SARDINES", "#24507c", "#f3d873")]
def _label(i):
    t, bg, fg = LAB[i]; im = Image.new("RGB", (720, 260), bg); d = ImageDraw.Draw(im); d.rectangle([0, 14, 720, 24], fill=fg); d.rectangle([0, 236, 720, 246], fill=fg)
    for k in range(3): cx = 120 + 240 * k; d.ellipse([cx - 104, 52, cx + 104, 208], fill=fg); d.text((cx, 128), t, font=K.fit(d, t, FD["alfa"], 176, 70), fill=bg, anchor="mm")
    return K.save(im, f"label{i}.png")
_CAN = {}
def can(i, loc, rot=0.0, s=1.0):
    """tin can with a paper label (shared mesh)"""
    i %= len(LAB)
    if i not in _CAN or _CAN[i].name not in bpy.data.meshes:
        n = 28; r, h = 0.043, 0.118; prof = [(0.0, 0.0), (0.0, r * 0.98), (0.004, r * 1.02), (0.008, r), (h - 0.008, r), (h - 0.004, r * 1.02), (h, r * 0.98), (h - 0.003, r * 0.92), (h - 0.003, 0)]; vs, fs, mi, uv = [], [], [], []
        for z, q in prof: vs += [(q * math.cos(2 * math.pi * j / n), q * math.sin(2 * math.pi * j / n), z) for j in range(n + 1)]
        for a in range(len(prof) - 1):
            for j in range(n): o = a * (n + 1) + j; fs.append((o, o + 1, o + n + 2, o + n + 1)); mi.append(1 if a == 3 else 0); uv += [j / n, 0, (j + 1) / n, 0, (j + 1) / n, 1, j / n, 1]
        me = bpy.data.meshes.new("can"); me.from_pydata(vs, [], fs); u = me.uv_layers.new(name="UVMap"); u.data.foreach_set("uv", uv); me.materials.append(K.STEEL()); me.materials.append(K.pic(_label(i), 0.4, coat=0.25)); me.polygons.foreach_set("material_index", mi); me.shade_smooth(); _CAN[i] = me
    o = bpy.data.objects.new("can", _CAN[i]); K.sc.collection.objects.link(o); o.location = loc; o.rotation_euler = (0, 0, rot); o.scale = (s,) * 3; return o
BOXES = [("OATS", "#c23b2c", "#fff1cf"), ("SOAP", "#2c6fa3", "#ffffff"), ("RICE", "#efe2bd", "#8a2a1e"), ("TEA", "#23523f", "#e8c867"), ("SALT", "#26365f", "#f4e9c8")]
def pack(i, loc, w=0.13, h=0.2, dp=0.06, yaw=0.0):
    i %= len(BOXES); t, bg, fg = BOXES[i]; p = P + f"pack{i}.png"; im = Image.new("RGB", (260, 400), bg); d = ImageDraw.Draw(im); d.rectangle([14, 14, 246, 386], outline=fg, width=8); d.ellipse([40, 200, 220, 350], fill=fg); d.text((130, 110), t, font=K.fit(d, t, FD["rozha"], 200, 110), fill=fg, anchor="mm"); d.text((130, 275), "No. 1", font=K.font(FD["lob"], 56), fill=bg, anchor="mm"); K.save(im, f"pack{i}.png")
    def mk(): box("pk", (0, dp / 2, h / 2), (w, dp, h), mat("pk" + bg, bg, 0.6), bevel=0.002); K.quad("pf", (0, -0.0012, h / 2), w * 0.98, h * 0.98, K.pic(p, 0.5))
    return K.group(mk, loc, yaw)
def shelves(L, zs, depth, m, seed=0, fill=0.96):
    """wall shelf full of cans and packets: runs along +x from 0 to L, open side toward -y, back at y = 0"""
    rs = random.Random(seed)
    def mk():
        box("bk", (L / 2, 0.01, (zs[0] + zs[-1]) / 2 + 0.1), (L, 0.02, zs[-1] - zs[0] + 0.35), m)
        for z in zs: box("sh", (L / 2, -depth / 2, z - 0.012), (L, depth, 0.024), m, bevel=0.003)
        for x in [i * L / max(1, round(L / 1.1)) for i in range(round(L / 1.1) + 1)]: box("up", (x, -depth / 2, (zs[0] + zs[-1]) / 2 + 0.1), (0.03, depth, zs[-1] - zs[0] + 0.35), m, bevel=0.003)
        for z in zs[:-1]:
            x = 0.09; k = rs.randrange(7); run = 0
            while x < L - 0.09:
                if run <= 0: run = rs.randint(3, 7); k = rs.randrange(12)
                run -= 1
                if rs.random() > fill: x += 0.1; continue
                if k < 7:
                    a = -math.pi / 2 + rs.uniform(-0.35, 0.35) + math.pi / 6; can(k, (x, -depth + 0.07, z), a, 1.15)
                    if k % 2: can(k, (x + rs.uniform(-0.004, 0.004), -depth + 0.07, z + 0.136), a + 0.2, 1.15)
                    x += 0.104
                else: pack(k - 7, (x + 0.02, -depth + 0.05, z), yaw=rs.uniform(-0.06, 0.06)); x += 0.145
    return K.group(mk, name="shelves")
def salami(r=0.045, L=0.42, color="#7a2f22"):
    m = mat("sal" + color, color, 0.6, grime=0.8); st = mat("string", "#e6dcc0", 0.9)
    def mk():
        pr = [(-L * 0.5 * math.cos(math.pi * i / 14) - L / 2 - 0.05, max(0.002, r * math.sin(math.pi * i / 14) ** 0.45)) for i in range(15)]; revolve("s", pr[::1], m, n=20, axis="z")
        for i in range(1, 6): z = -L * i / 6 - 0.05; revolve("tie", [(z - 0.003, r * 1.0), (z, r * 1.06), (z + 0.003, r * 1.0)], st, n=20, axis="z")
        tube("s", (0, 0, 0.0), (0, 0, -0.055), 0.003, st, n=6); [tube("v", (r * 1.02 * math.cos(a), r * 1.02 * math.sin(a), -0.05 - L * 0.14), (r * 1.02 * math.cos(a), r * 1.02 * math.sin(a), -0.05 - L * 0.86), 0.0028, st, n=6) for a in (0.7, 2.27, 3.84, 5.41)]
    return K.group(mk, name="salami")
def cheese(r=0.1, L=0.30, color="#d9a94e"):
    m = mat("chs" + color, color, 0.42, coat=0.25, grime=0.5); st = mat("string", "#e6dcc0", 0.9)
    def mk():
        pr = [(-0.05, 0.004), (-0.075, r * 0.30), (-0.095, r * 0.34), (-0.115, r * 0.26), (-0.15, r * 0.55), (-0.15 - L * 0.25, r * 0.88), (-0.15 - L * 0.55, r), (-0.15 - L * 0.82, r * 0.82), (-0.15 - L * 0.95, r * 0.45), (-0.15 - L, 0.004)]; o = revolve("c", pr, m, n=32, axis="z"); s = o.modifiers.new("s", "SUBSURF"); s.levels = s.render_levels = 1
        tube("s", (0, 0, 0.0), (0, 0, -0.09), 0.0035, st, n=6)
        for a in range(4): t = a * math.pi / 2 + 0.4; pts = [V((q * 1.03 * math.cos(t), q * 1.03 * math.sin(t), z)) for z, q in pr[3:9]]; [tube("n", pts[i], pts[i + 1], 0.003, st, n=6) for i in range(len(pts) - 1)]
    return K.group(mk, name="cheese")
def crate_of(what, loc, rot=0.0, n=16, size=0.075, seed=1, s=0.6):
    """slatted crate full of fruit"""
    rs = random.Random(seed); wd = pbr("brown_planks_07", 0.7, local=True)
    def mk():
        W, Dp, Hh = 0.52, 0.36, 0.16
        for sy in (-1, 1): [box("sl", (0, sy * Dp / 2, 0.045 + 0.075 * k), (W, 0.012, 0.062), wd, bevel=0.002) for k in range(2)]
        for sx in (-1, 1): box("en", (sx * W / 2, 0, Hh / 2), (0.018, Dp, Hh), wd, bevel=0.002)
        box("bt", (0, 0, 0.01), (W, Dp, 0.012), wd); box("fill", (0, 0, 0.07), (W - 0.03, Dp - 0.03, 0.08), mat("straw", "#8a6d35", 0.95))
        for i in range(6):
            for j in range(4): ph(what, (-0.205 + i * 0.082 + rs.uniform(-0.008, 0.008), -0.125 + j * 0.083 + rs.uniform(-0.008, 0.008), 0.108 + rs.uniform(0, 0.02)), (rs.uniform(-0.5, 0.5), rs.uniform(-0.5, 0.5), rs.uniform(0, 6)), size=size)
    return K.group(mk, loc, rot, name="crate")

# ---------------------------------------------------------------- S4a: the till
def s4a():
    fl = pbr("wood_floor_worn", 1.6, rough=0.9, grime=0.4); wl = paint("#e4d7ae", 0.6, 0.4); wd = pbr("brown_planks_05", 1.0, coat=0.15); grn = paint("#3f6650", 0.45, 0.5, coat=0.2); X0, X1, Y1, HH = -1.9, 1.75, 5.0, 3.1
    K.ground("floor", X0, X1, -1.5, Y1, fl); K.ground("ceil", X0, X1, -1.5, Y1, pbr("white_plaster_02", 2.0, tint="#efe3c4"), z=HH)
    K.wall("left", (X0, -1.5), (X0, Y1), 0, HH, wl, [], -0.2); K.wall("right", (X1, Y1), (X1, -1.5), 0, HH, wl, [], -0.2); K.wall("back", (X0, Y1), (X1, Y1), 0, HH, grn, [(0.25, 2.15, 0.75, 2.55), (2.35, 3.25, -0.01, 2.55)], 0.15)
    for x0, x1, z0 in ((-1.65, 0.25, 0.75), (0.45, 1.35, 0.9)):
        K.quad("gl", ((x0 + x1) / 2, Y1 + 0.05, (z0 + 2.55) / 2), x1 - x0, 2.55 - z0, K.glass()); [box("fr", (x, Y1 + 0.03, (z0 + 2.55) / 2), (0.05, 0.08, 2.55 - z0), grn) for x in (x0, x1)]; box("fr", ((x0 + x1) / 2, Y1 + 0.03, 2.1), (x1 - x0, 0.06, 0.05), grn)
    box("dp", (0.9, Y1 + 0.03, 0.45), (0.9, 0.06, 0.9), grn); box("dl", (0.9, Y1 + 0.01, 0.95), (0.9, 0.07, 0.10), grn)
    z = (0.45, 0.80, 1.15, 1.50, 1.85, 2.2, 2.55); a = shelves(4.6, z, 0.30, wd, 3); a.location = (X0, 0.35, 0); a.rotation_euler = (0, 0, math.pi / 2); a.location = (X0, 0.35, 0)
    b = shelves(4.6, z, 0.30, wd, 8); b.location = (X1, 4.95, 0); b.rotation_euler = (0, 0, -math.pi / 2)
    # street outside
    K.wall("opp", (-9, 13), (9, 13), -0.2, 7.0, pbr("red_brick_03", 2.0), [(1 + 2.2 * i, 2.1 + 2.2 * i, 3.6, 5.2) for i in range(8)] + [(0.6 + 3.0 * i, 2.9 + 3.0 * i, 0.4, 2.5) for i in range(6)], 0.2, ); K.quad("dk", (0, 13.4, 3), 18, 8, mat("dkin", "#3a4650", 0.4)); K.ground("road", -9, 9, 5.2, 13, pbr("concrete_pavers", 2.0), z=-0.05); [box("aw", (-7.2 + 3.0 * i + 0.0, 12.5, 2.75), (2.5, 1.1, 0.06), mat("aw%d" % (i % 2), ("#a8322a", "#2f6b55")[i % 2], 0.8), rot=(math.radians(22), 0, 0)) for i in range(6)]
    # counter, scales, jar, hanging goods
    T = 0.93; box("ctop", (-0.05, 1.98, T - 0.025), (3.2, 0.74, 0.05), pbr("wood_table_worn", 1.1, rough=0.7, coat=0.4), bevel=0.01); box("cfr", (-0.05, 1.67, 0.44), (3.1, 0.04, 0.86), grn); [box("cst", (-1.5 + 0.58 * i, 1.645, 0.44), (0.05, 0.02, 0.86), grn, bevel=0.004) for i in range(6)]
    ca = K.group(lambda: ph("CashRegister_01", (0, 0, 0), 0, 1.0, only="body"), (0.60, 1.98, T), 0.0); dr = ph("CashRegister_01", (0.60, 1.98, T), 0, 1.0, only="drawer")
    ph("brass_vase_01", (-1.2, 2.1, T), 0, size=0.22) if False else None; [can(0, (-1.42 + 0.11 * q, 2.22, T + 0.142 * j), -1.2, 1.2) for j in range(2) for q in range(4 - j)]
    tube("rail", (X0, 2.35, 2.62), (X1, 2.35, 2.62), 0.018, K.IRON()); tube("rail2", (X0, 3.2, 2.66), (X1, 3.2, 2.66), 0.018, K.IRON()); rs = random.Random(4); hang = []
    for i in range(12):
        x = -1.55 + i * 0.29; k = (0, 1, 0, 2, 1, 0, 1, 2, 0, 1, 0, 1)[i]; o = salami(0.042, rs.uniform(0.34, 0.46), "#7a2f22") if k == 0 else cheese(rs.uniform(0.085, 0.11), 0.26) if k == 1 else salami(0.075, 0.36, "#a5614a"); o.location = (x, 2.35, 2.61); o.rotation_euler = (0, 0, rs.uniform(0, 3)); hang.append(o)
        o = cheese(0.09, 0.24, "#e0bb6a") if k == 0 else salami(0.05, 0.4, "#5f241b"); o.location = (x + 0.12, 3.2, 2.65)
    K.quad("sg", (-0.7, 4.93, 2.80), 1.7, 0.36, K.pic(K.sign("grocint", 1.7, 0.36, "#8a2a20", [("FRESH DAILY", FD["lob"], 0.62, 0.5, "#f7e3b0")], "#f7e3b0"), 0.6)) if False else None
    K.world("kloofendal_48d_partly_cloudy_puresky", 1.0, rot=0); K.wall("cam", (X0, -1.5), (X1, -1.5), 0, HH, wl); K.sun(-72, 40, 9.0, 0.6, "#ffeccb"); K.area((0.2, -1.2, 2.6), (0, 2.0, 1.1), 1.6, 120, "#fff0dc"); K.area((-0.7, 4.8, 2.3), (0, 1.5, 1.0), 1.6, 130, "#eef4ff", 1.6); K.lamp((0.1, 3.0, 2.7), 24, "#ffd9a0", 0.12); K.sc.view_settings.exposure = 1.35; K.fog("air", (-0.08, 1.7, 1.55), (3.6, 6.3, 3.05), 0.012)
    sh, old = Person("shop", 0.02, 1.30, 1.72, glow=0.16), Person("old", -0.92, 2.72, 1.55, glow=0.16); bill = D.note(s=1.0, curl=1.4); bill.scale = (1.7,) * 3
    def pose(t):
        z = ease(7.95, 9.0, t); K.camera((0.34, -1.10 + 0.10 * z, 1.58), (-0.10, 2.0, 1.26), 50, 5.0, 2.6); k = min(1, max(0, (t - 8.25) / 0.45)); h0 = V((0.42, 1.36, 1.36)); h1 = V((0.52, 1.40, 1.24)); h = h0.lerp(h1, ease(7.95, 8.3, t))
        dr.location = (0.60, 1.98 - 0.26, T); land = V((0.60, 1.52, T + 0.115)); p = h + V((0.05, -0.02, -0.03)); q = p.lerp(land, k * k); bill.location = q; bill.rotation_euler = (0.9 * (1 - k) + 0.12, 0.35 * math.sin(k * 5) * (1 - k), -0.15)
        for i, o in enumerate(hang): o.rotation_euler = (0.012 * math.sin(t * 1.6 + i), 0.01 * math.sin(t * 1.3 + i * 2), o.rotation_euler[2])
        bpy.context.view_layer.update(); sh.pose(mood="smile", look=[-0.8, -0.1], bob=br(t), l=[-16, 47], r=sh.hand(h), lh="relaxed", rh="pinch" if False else "open", blink=blink(t), talk=False); old.pose(mood="grin", look=[0.6, 0.0], bob=br(t, 0.5), l=[-14, 40], r=[17, 66 + 1.5 * math.sin(t * 9)], er="down", rh="open", blink=blink(t, 1.2))
    return pose

# ---------------------------------------------------------------- shop fronts
def poster_png(v=0):
    """own warning poster of the story"""
    bg, fg, ac = (("#f2e6c4", "#1d1a17", "#b3231b"), ("#f0c63c", "#1d1a17", "#8f1a14"))[v]; w, h = 700, 980; im = Image.new("RGB", (w, h), bg); d = ImageDraw.Draw(im); d.rectangle([18, 18, w - 18, h - 18], outline=ac, width=12); d.rectangle([18, 18, w - 18, 250], fill=ac); d.text((w / 2, 136), "WARNING", font=K.fit(d, "WARNING", FD["anton"], 600, 210), fill=bg, anchor="mm")
    d.text((w / 2, 350), "FAKE $1 BILLS!", font=K.fit(d, "FAKE $1 BILLS!", FD["alfa"], 600, 120), fill=fg, anchor="mm"); b = Image.open(P + "bill_wrong.png").convert("RGB"); b = b.resize((580, int(580 * b.height / b.width)), Image.LANCZOS); im.paste(b, (60, 440)); d.rectangle([58, 438, 642, 440 + b.height + 2], outline=fg, width=5)
    d.text((w / 2, 770), "CHECK EVERY DOLLAR", font=K.fit(d, "CHECK EVERY DOLLAR", FD["bebas"], 600, 110), fill=ac, anchor="mm"); d.text((w / 2, 885), "U.S. SECRET SERVICE", font=K.fit(d, "U.S. SECRET SERVICE", FD["type"], 560, 60), fill=fg, anchor="mm"); return K.save(im, f"poster{v}.png")
def poster(loc, h=0.62, yaw=0.0, tilt=0.0, v=0, curl=0.012, seed=0):
    w = h * 700 / 980; o = K.sheet("poster", w, h, K.pic(P + f"poster{v}.png", 0.8, sss=0.1), lambda a, b: ((a - 0.5) * w, -curl * (abs(a - 0.5) * 2) ** 3 * (1 + math.sin(seed + a * 5) * 0.5) - 0.004, (b - 0.5) * h), 10, 4); o.location = loc; o.rotation_euler = (0, tilt, yaw); return o
def awning(x0, x1, z, colors, out=1.05, drop=0.52):
    """striped canvas awning over a shop front at y = 0, sloping out toward -y"""
    w = x1 - x0; n = max(6, round(w / 0.24)); im = Image.new("RGB", (n * 64, 64)); d = ImageDraw.Draw(im); [d.rectangle([i * 64, 0, i * 64 + 63, 63], fill=colors[i % 2]) for i in range(n)]; p = K.save(im, "awn%s%d.png" % (colors[0][1:], n)); m = K.pic(p, 0.9, sss=0.35)
    K.sheet("aw", w, out, m, lambda u, v: (x0 + u * w, -0.02 - out * (1 - v), z - drop * (1 - v) + 0.03 * math.sin(math.pi * (1 - v))), n * 2, 8); K.sheet("val", w, 0.2, m, lambda u, v: (x0 + u * w, -0.02 - out + 0.012 * math.sin(u * n * math.pi), z - drop - 0.17 * (1 - v) * (0.72 + 0.28 * abs(math.sin(u * n * math.pi)))), n * 8, 3)
    for x in (x0 + 0.03, x1 - 0.03): tube("arm", (x, 0, z - drop - 0.25), (x, -out, z - drop), 0.012, K.IRON()); tube("arm2", (x, -0.02, z), (x, -out, z - drop), 0.010, K.IRON())
def front(x0, w, col, name, font, bg, fg, door_side=1, aw=None, brick="red_brick_03", goods="cans", posters=0, sub=None, floors=3, seed=0, hang=None, door_col=None):
    """one shop with flats above; its front is the plane y = 0 facing -y. returns the middle of its door"""
    rs = random.Random(seed); m = paint(col, 0.4, 0.45, coat=0.25); bk = pbr(brick, 1.7, grime=0.25); st = pbr("white_sandstone_blocks_02", 1.4, tint="#d9cdb8", grime=0.3); x1 = x0 + w; DW = 0.98; dx = (x1 - 0.22 - DW / 2) if door_side > 0 else (x0 + 0.22 + DW / 2); wx0, wx1 = (x0 + 0.2, dx - DW / 2 - 0.12) if door_side > 0 else (dx + DW / 2 + 0.12, x1 - 0.2); H = 3.3
    # upper floors
    n = max(2, round(w / 1.55)); wins = []
    for f in range(floors):
        for i in range(n): c = w * (i + 0.5) / n; wins.append((c - 0.45, c + 0.45, H + 0.75 + 2.9 * f, H + 2.45 + 2.9 * f))
    K.wall("up", (x0, 0), (x1, 0), H + 0.05, H + 2.9 * floors + 0.5, bk, wins, 0.3); trimc = rs.choice(("#efe6d0", "#5b2e22", "#2e4a3d", "#d9cfae"))
    for a, b, z0, z1 in wins: K.sash((x0 + (a + b) / 2, 0.10, (z0 + z1) / 2), b - a, z1 - z0, paint(trimc, 0.5, 0.5), inside=mat("roomdk", "#2b2622", 0.9), curtain=rs.choice(("#e9dfc8", "#d9b8a0", "#cfd8c8", None)), blind=rs.choice((0, 0.3, 0.45)), open_=rs.choice((0, 0, 0.25))); box("sill", (x0 + (a + b) / 2, -0.03, z0 - 0.05), (b - a + 0.22, 0.2, 0.10), st, bevel=0.01); box("lint", (x0 + (a + b) / 2, 0.005, z1 + 0.12), (b - a + 0.3, 0.05, 0.24), st, bevel=0.01)
    zt = H + 2.9 * floors + 0.5; box("corn", ((x0 + x1) / 2, -0.12, zt), (w, 0.5, 0.18), paint(trimc, 0.5, 0.5), bevel=0.02); box("corn2", ((x0 + x1) / 2, -0.03, zt - 0.25), (w, 0.3, 0.35), paint(trimc, 0.5, 0.5), bevel=0.02); [box("cb", (x0 + 0.2 + i * 0.45, -0.12, zt - 0.2), (0.10, 0.36, 0.26), paint(trimc, 0.5, 0.5), bevel=0.01) for i in range(int((w - 0.2) / 0.45))]
    # timber front
    for x in (x0 + 0.1, x1 - 0.1): box("pil", (x, -0.05, H / 2 - 0.1), (0.2, 0.18, H - 0.2), m, bevel=0.012); box("pilb", (x, -0.07, 0.14), (0.24, 0.24, 0.28), m, bevel=0.015); box("pilc", (x, -0.07, H - 0.62), (0.25, 0.24, 0.12), m, bevel=0.015); box("pin", (x, -0.145, 1.45), (0.10, 0.012, 1.9), m, bevel=0.005)
    pdx = dx - door_side * (DW / 2 + 0.06); box("pil3", (pdx, 0.0, 1.3), (0.12, 0.14, 2.6), m, bevel=0.01); box("bulk", ((wx0 + wx1) / 2, 0.0, 0.28), (wx1 - wx0, 0.10, 0.56), m, bevel=0.008); np_ = max(2, round((wx1 - wx0) / 0.62)); [box("bpan", (wx0 + (wx1 - wx0) * (i + 0.5) / np_, -0.055, 0.28), ((wx1 - wx0) / np_ - 0.14, 0.02, 0.34), m, bevel=0.012) for i in range(np_)]
    box("sill", ((wx0 + wx1) / 2, -0.03, 0.585), (wx1 - wx0, 0.18, 0.05), m, bevel=0.01); box("tran", ((x0 + x1) / 2, 0.0, 2.18), (w - 0.35, 0.09, 0.07), m, bevel=0.008); box("top", ((x0 + x1) / 2, 0.0, 2.66), (w - 0.3, 0.12, 0.10), m, bevel=0.008)
    for i in range(1, np_ * 2): box("tm", (wx0 + (wx1 - wx0) * i / (np_ * 2), 0.0, 2.41), (0.025, 0.05, 0.44), m)
    box("mull", ((wx0 + wx1) / 2, 0.0, 1.38), (0.045, 0.06, 1.56), m, bevel=0.006); K.quad("glass", ((wx0 + wx1) / 2, 0.02, 1.62), wx1 - wx0, 2.02, K.glass(refl=0.09)); K.quad("glass2", (dx, 0.30, 2.41), DW, 0.44, K.glass(refl=0.09))
    fas = K.sign("fas_" + name.replace(" ", "_").replace("'", "").replace("&", "n"), w - 0.1, 0.56, bg, [(name, FD[font], 0.62 if not sub else 0.5, 0.5 if not sub else 0.40, fg)] + ([(sub, FD["bebas"], 0.24, 0.80, fg)] if sub else []), fg); box("fasb", ((x0 + x1) / 2, -0.10, H - 0.30), (w - 0.02, 0.16, 0.62), m, bevel=0.015); K.quad("fas", ((x0 + x1) / 2, -0.186, H - 0.30), w - 0.1, 0.56, K.pic(fas, 0.55, coat=0.2)); box("cap", ((x0 + x1) / 2, -0.16, H + 0.05), (w + 0.02, 0.34, 0.09), m, bevel=0.02)
    # recessed door
    dm = paint(door_col or col, 0.4, 0.5, coat=0.25); y = 0.32; box("dl", (dx, y + 0.02, 0.45), (DW - 0.06, 0.045, 0.86), dm, bevel=0.008); box("dlp", (dx, y - 0.01, 0.45), (DW - 0.34, 0.03, 0.52), dm, bevel=0.014); [box("ds", (dx + s * (DW / 2 - 0.09), y + 0.02, 1.5), (0.12, 0.045, 1.3), dm, bevel=0.006) for s in (-1, 1)]; box("dt", (dx, y + 0.02, 2.09), (DW - 0.06, 0.045, 0.13), dm, bevel=0.006); K.quad("dg", (dx, y + 0.03, 1.46), DW - 0.3, 1.16, K.glass(refl=0.10)); tube("dh", (dx - door_side * 0.36, y - 0.05, 0.98), (dx - door_side * 0.36, y - 0.05, 1.22), 0.012, K.BRASS()); [box("dst", (dx + s * DW / 2, 0.17, 1.3), (0.04, 0.34, 2.62), m) for s in (-1, 1)]; box("step", (dx, 0.10, 0.05), (DW, 0.55, 0.10), st, bevel=0.012); box("dkd", (dx, 1.2, 1.3), (DW, 0.02, 2.6), mat("roomdk", "#2b2622", 0.9)); posters or K.quad("opn", (dx, y - 0.0, 1.62), 0.34, 0.17, K.pic(K.sign("open", 0.34, 0.17, "#f3ead0", [("OPEN", FD["alfa"], 0.62, 0.5, "#b3231b")], "#b3231b", px=900), 0.6))
    # display
    im = mat("shopwall", "#a58a62", 0.9, grime=0.4); box("dfl", ((wx0 + wx1) / 2, 0.55, 0.60), (wx1 - wx0, 0.95, 0.04), pbr("brown_planks_07", 0.9)); K.quad("dbk", ((wx0 + wx1) / 2, 1.05, 1.6), wx1 - wx0 + 0.6, 2.2, im); [K.quad("dsd", (x, 0.55, 1.6), 1.0, 2.2, im, rot=(0, 0, math.pi / 2)) for x in (wx0 - 0.01, wx1 + 0.01)]; K.quad("dcl", ((wx0 + wx1) / 2, 0.55, 2.66), wx1 - wx0, 1.0, im, rot=(math.pi / 2, 0, 0)); K.area(((wx0 + wx1) / 2, 0.55, 2.55), ((wx0 + wx1) / 2, 0.6, 0), 0.5, 48, "#ffe6bd", wx1 - wx0)
    W = wx1 - wx0
    if goods == "cans":
        for z, y in ((0.62, 0.62), (0.98, 0.85)):
            box("rs", (wx0 + W / 2, y + 0.1, z - 0.02 + 0.0), (W - 0.1, 0.3, 0.02), im) if z > 0.7 else None
            for i in range(int(W / 0.17)): k = (i // 3 + int(z * 10)) % 7; [can(k, (wx0 + 0.12 + i * 0.17, y, z + 0.166 * j), -1.05 + 0.2 * (i % 2), 1.4) for j in range(2)]
    elif goods == "fruit": [crate_of(q, (wx0 + 0.35 + i * 0.62, 0.52, 0.64), 0, seed=i) for i, q in enumerate(("food_apple_01", "lemon", "yellow_onion", "sweet_potato")[:int(W / 0.62)])]
    elif goods == "bread": [ph("croissant", (wx0 + 0.2 + 0.24 * i, 0.30 + 0.24 * j, 0.63 + 0.12 * j), i * 0.7 + j, 2.0) for i in range(int(W / 0.24) - 1) for j in range(3)]; [ph("wicker_basket_01", (wx0 + 0.4 + 0.8 * i, 0.85, 0.63), 0, size=0.28) for i in range(int(W / 0.8))]
    elif goods == "antiques": ph("brass_vase_01", (wx0 + 0.35, 0.5, 0.63), 0, size=0.4); ph("mantel_clock_01", (wx0 + 0.85, 0.5, 0.63), 0, size=0.32); ph("ceramic_vase_01", (wx0 + 1.3, 0.55, 0.63), 0, size=0.42); ph("vintage_suitcase", (wx0 + W - 0.4, 0.6, 0.63), 0, 0.8) if W > 1.9 else None
    if posters:                                                                                             # fill the panes (stuck on the outside, clear of the frames)
        cols = max(2, int((W - 0.1) / 0.50)); hp = 0.66
        for i in range(cols):
            for j in range(2):
                c = wx0 + W * (i + 0.5) / cols; c += (0.06 if c > (wx0 + wx1) / 2 else -0.06) if abs(c - (wx0 + wx1) / 2) < 0.27 else 0; poster((c + rs.uniform(-0.015, 0.015), 0.012, 1.0 + j * 0.73), hp, tilt=rs.uniform(-0.05, 0.05), v=(i + j + seed) % 2, curl=0.006, seed=i + j)
        poster((dx, y + 0.018, 1.46), 0.62, tilt=0.02, v=seed % 2)
    if aw: awning(x0 + 0.1, x1 - 0.1, H - 0.66, aw)
    if hang:
        t, f_, b_, g_ = hang; hx = x0 + 0.25; tube("hb", (hx, -0.05, 4.15), (hx, -1.15, 4.15), 0.016, K.IRON()); s = K.pic(K.sign("hang_" + t.split()[0], 0.9, 0.62, b_, [(q, FD[f_], 0.8 / len(t.split()), (i + 0.5) / len(t.split()) * 0.86 + 0.07, g_) for i, q in enumerate(t.split())], g_), 0.5, coat=0.2); box("hbd", (hx, -0.64, 3.76), (0.05, 0.94, 0.66), paint(b_, 0.5, 0.4), bevel=0.008); [K.quad("hs", (hx + k * 0.028, -0.64, 3.76), 0.9, 0.62, s, rot=(0, 0, k * math.pi / 2)) for k in (-1, 1)]; [tube("hc", (hx, y, 4.15), (hx, y, 4.08), 0.006, K.IRON(), n=6) for y in (-0.3, -0.98)]
    return V((dx, y - 0.01, 1.35))
def barber_pole(loc, h=0.95):
    im = Image.new("RGB", (300, 600), "#f4efe2"); d = ImageDraw.Draw(im)
    for k in range(-4, 9): c = ("#b3231b", "#f4efe2", "#26508c", "#f4efe2")[k % 4]; d.polygon([(0, k * 75), (0, k * 75 + 75), (300, k * 75 + 375), (300, k * 75 + 300)], fill=c)
    p = K.save(im, "barber.png"); n = 32; r = 0.075; vs = [(r * math.cos(2 * math.pi * j / n), r * math.sin(2 * math.pi * j / n), z) for z in (0, h * 0.72) for j in range(n + 1)]; me = bpy.data.meshes.new("pole"); me.from_pydata(vs, [], [(j, j + 1, j + n + 2, j + n + 1) for j in range(n)]); u = me.uv_layers.new(name="UVMap"); u.data.foreach_set("uv", [q for j in range(n) for q in (j / n, 0, (j + 1) / n, 0, (j + 1) / n, 1, j / n, 1)]); me.materials.append(K.pic(p, 0.3, coat=0.8)); me.shade_smooth(); o = bpy.data.objects.new("pole", me); K.sc.collection.objects.link(o); o.location = loc
    for z, s in ((0, -1), (h * 0.72, 1)): revolve("cap", [(z, r * 1.25), (z + s * 0.04, r * 1.25), (z + s * 0.08, r * 0.9), (z + s * 0.13, r * 0.7), (z + s * 0.16, 0.0)], K.CHROME(), n=28, axis="z").location = loc
    tube("arm", V(loc) + V((0, 0, 0.1)), V(loc) + V((0, 0.2, 0.1)), 0.02, K.IRON()); tube("arm", V(loc) + V((0, 0, h * 0.62)), V(loc) + V((0, 0.2, h * 0.62)), 0.02, K.IRON())
def street(posters=0):
    """row of shops along x, sidewalk y -3.4..0, road beyond. returns door middles"""
    for v in (0, 1): poster_png(v)
    dv = []
    A = [(3.4, 3.7, "#7d2f2a", "ROSE'S GROCERY", "lob", "#7d2f2a", "#f7e3b0", -1, ("#b23a2c", "#f3e8cf"), "red_brick_03", "fruit", None, None, "#2f6b55"),
         (-0.6, 4.0, "#2e5a4a", "TIP TOP BAKERY", "abril", "#2e5a4a", "#f6e7bd", 1, ("#2f7a5a", "#f4ecd6"), "brown_brick_02", "bread", "FRESH BREAD EVERY DAY", None, "#efe4c6"),
         (-4.3, 3.7, "#26466b", "STAR CLOCK SHOP", "rye", "#f1e4c2", "#26466b", 1, None, "brick_wall_02", "antiques", None, ("REPAIRS 50¢", "alfa", "#b3231b", "#fff3d6"), None),
         (-8.6, 4.3, "#8a5a24", "DELANEY & SON", "rozha", "#1f2a2a", "#e8c15a", 1, ("#c98a2b", "#f6ecd2"), "red_brick", "antiques", "HATS  SHOES  REPAIRS", ("HATS", "lob", "#1f2a2a", "#e8c15a"), None),
         (-12.6, 4.0, "#4b2f3f", "CORNER DRUGS", "lime", "#f3ead0", "#8f1f2a", 1, None, "worn_brick_wall", "cans", None, ("DRUGS", "alfa", "#2c6fa3", "#ffffff"), None),
         (-17.0, 4.4, "#2e5a4a", "LUCKY FIVE & DIME", "alfa", "#b3231b", "#ffe9b0", 1, ("#b23a2c", "#f3e8cf"), "brown_brick_02", "cans", None, None, None)]
    for i, (x, w, col, nm, f, bg, fg, ds, aw, brk, gd, sub, hg, dc) in enumerate(A): dv.append(front(x, w, col, nm, f, bg, fg, ds, None if posters and i in (1, 3) else aw, brk, gd, posters, sub, 3, i, hg, dc))
    K.ground("walk", -30, 14, -3.4, 0.4, pbr("concrete_floor_worn_001", 2.6, grime=0.3, bright=1.1)); jt = mat("joint", "#3d3a35", 0.95); [box("jn", (-30 + 1.7 * i, -1.7, 0.0005), (0.016, 3.4, 0.004), jt) for i in range(26)]; [box("jn", (-8, y, 0.0005), (44, 0.016, 0.004), jt) for y in (-1.15, -2.3)]; box("curb", (-8, -3.48, -0.07), (44, 0.18, 0.18), pbr("concrete_wall_008", 1.2), bevel=0.02); K.ground("road", -30, 14, -14, -3.55, pbr("asphalt_02", 3.0, grime=0.3), z=-0.15)
    fe = ph("modular_fire_escape", (-10.6, -0.55, 3.9), 0.0, 0.62); barber_pole((-4.12, -0.24, 1.25)); ph("fire_hydrant", (-3.4, -3.0, 0), 0.4, size=0.72); ph("street_lamp_01", (-6.8, -3.1, 0), math.pi / 2, 1.0); ph("metal_trash_can", (-7.6, -2.95, 0), 0.4, 0.9)
    K.world("kloofendal_48d_partly_cloudy_puresky", 0.9, rot=60); return dv
def xmark(c, s=0.62):
    """two brush strokes of a drawn red X, faces -y; returns set(k) with k 0..1"""
    m = mat("xred", "#e0140c", 0.45, emit="#e0140c", estr=0.55); parts = []
    for a in (math.radians(45), math.radians(-45)):
        o = K.sheet("st", 1, 1, m, lambda u, v: (u * s * 1.36, 0, (v - 0.5) * 0.105 * (0.75 + 0.45 * math.sin(math.pi * u) + 0.10 * math.sin(u * 23))), 30, 1); d = V((math.cos(a), 0, -math.sin(a))) * s * 0.68; o.location = V(c) - d + V((0, -0.05 - 0.004 * (a > 0), 0)); o.rotation_euler = (0, a, 0); parts.append(o)
    def st(k): [(setattr(o, "scale", (max(1e-3, min(1.0, k * 2 - i)), 1, 1)), setattr(o, "hide_render", k * 2 - i <= 0)) for i, o in enumerate(parts)]
    return st
def cart_man(t, t0, x0, v, y, ground=0.0):
    pass
def s4b():
    dv = street(); K.sun(-52, 47, 8.0, 0.6, "#ffeed0"); K.sc.view_settings.exposure = 0.55; X = xmark(dv[1], 0.66)
    crate_of("food_apple_01", (5.2, -0.42, 0.42), 0, seed=3); crate_of("lemon", (5.8, -0.42, 0.42), 0, seed=4); box("std", (5.5, -0.42, 0.21), (1.3, 0.42, 0.42), pbr("brown_planks_05", 1.0), bevel=0.005)
    ct, wh = D.pushcart(); old = Person("old", 0, -2.0, 1.55, glow=0.12); lady = Person("lady", -7.2, -1.2, 1.62, glow=0.12); m2 = Person("man2", -9.0, -2.0, 1.75, glow=0.12)
    def pose(t):
        s = (t - 9.0) * 0.78; x = 4.15 - s; ct.location = (x - 1.23, -1.95, 0); [setattr(w, "rotation_euler", (0, -s / 0.335, 0)) for w in wh]; old.at(x, -2.02)
        cx = 6.35 - 0.60 * s; K.camera((cx, -4.2, 1.40), (cx - 2.72, -1.35, 1.17), 44, 4.5, 3.4); X(ease(10.52, 10.95, t)); bpy.context.view_layer.update()
        h = sorted(old.hand(ct.matrix_world @ V((0.93, yy, 0.67))) for yy in (-0.27, -0.12)); old.pose(mood="smile", look=[-0.7, 0.1], walk=s, dir=-1, l=h[0], r=h[1], lh="fist", rh="fist", el="down", er="down", blink=blink(t, 0.6)); lady.at(-7.2 + 0.5 * s, -1.2).pose(mood="smile", walk=s * 0.9, dir=1, look=[0.6, 0]); m2.at(-9.0 - 0.6 * s, -2.0).pose(mood="smile", walk=s, dir=-1, look=[-0.6, 0])
    return pose
def s5():
    dv = street(1); K.sun(-118, 47, 8.0, 0.6, "#ffeed0"); K.sc.view_settings.exposure = 0.55; ct, wh = D.pushcart(); old = Person("old", 0, -2.0, 1.55, glow=0.12); lady = Person("lady", 3.2, -1.0, 1.62, glow=0.12)
    def pose(t):
        s = (t - 11.3) * 0.72; x = 0.45 - s; ct.location = (x - 1.23, -1.95, 0); [setattr(w, "rotation_euler", (0, -s / 0.335, 0)) for w in wh]; old.at(x, -2.02); cx = -2.35 - 0.62 * s
        K.camera((cx, -4.25, 1.40), (cx + 2.35, -1.30, 1.24), 46, 4.5, 3.5); bpy.context.view_layer.update(); h = sorted(old.hand(ct.matrix_world @ V((0.93, yy, 0.67))) for yy in (-0.27, -0.12))
        old.pose(mood="smile", look=[-0.5, -0.6], walk=s, dir=-1, l=h[0], r=h[1], lh="fist", rh="fist", el="down", er="down", talk=False, blink=blink(t, 0.6)); lady.at(3.2 + 0.0 * s, -1.0).pose(mood="worry", look=[0.5, -0.3], l=[-13, 40], r=[13, 40])
    return pose
