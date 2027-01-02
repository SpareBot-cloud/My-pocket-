# Indoor and cutaway sets of the escape fire Short: dinner plate full of grass on a table (S10), ranger's desk with the thick book (S14), floating 3D signs and clocks (T).
import os, sys, math, json
import bpy, numpy as np
from mathutils import Vector, Matrix
from PIL import Image, ImageDraw, ImageFilter
import dolkit as K, escplate as EP, escworld as W
from dolkit import V, lin, mat, box, pbr, pic, font, save
from escground import H, vn, fbm, sm
h = lambda x, y: float(H(np.array(float(x)), np.array(float(y))))
SLAB = "AlfaSlabOne-Regular"; TYPE = "SpecialElite-Regular"
def text3d(t, size, mfront, mside, extrude=0.10, bevel=0.012, fat=0.0, loc=(0, 0, 0), name="t", space=1.10, fn=SLAB):
    """real 3D letters standing up (face to -y), centred on loc"""
    c = bpy.data.curves.new(name, "FONT"); c.body = t; c.font = bpy.data.fonts.load(f"{K.FONTS}/{fn}.ttf", check_existing=True); c.size = size; c.extrude = extrude * size; c.bevel_depth = bevel * size; c.bevel_resolution = 3; c.offset = fat * size; c.align_x = "CENTER"; c.align_y = "CENTER"; c.space_character = space; c.resolution_u = 8; c.materials.append(mfront); c.materials.append(mside); o = bpy.data.objects.new(name, c); K.sc.collection.objects.link(o)
    bpy.context.view_layer.update(); me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); bpy.data.objects.remove(o); me.materials.clear(); me.materials.append(mfront); me.materials.append(mside)
    for p in me.polygons: p.material_index = 0 if p.normal.z > 0.6 else 1
    o = bpy.data.objects.new(name, me); K.sc.collection.objects.link(o); o.location = loc; o.rotation_euler = (math.pi / 2, 0, 0); return o
def glow(name, col, e): m = bpy.data.materials.new(name); m.use_nodes = True; b = m.node_tree.nodes["Principled BSDF"]; b.inputs["Base Color"].default_value = lin(col); b.inputs["Roughness"].default_value = 0.35; b.inputs["Emission Color"].default_value = lin(col); b.inputs["Emission Strength"].default_value = e; b.inputs["Coat Weight"].default_value = 0.4; return m
# ---------------------------------------------------------------- floating signs
CREAM, GOLD = "#fff0cc", "#ffc23a"
TITLES = {"another": [("HE LIT", 1.0, CREAM), ("ANOTHER FIRE", .78, GOLD)], "montana": [("MONTANA,", .92, CREAM), ("1949", 1.15, GOLD)], "yards": [("100", 1.45, GOLD), ("YARDS", 1.0, CREAM)], "hell": [("TO HELL", 1.0, GOLD), ("WITH THAT", .88, CREAM)], "twice": [("YOU CAN'T", .88, CREAM), ("BURN IT TWICE", .68, GOLD)], "thirteen": [("13 OF 16", 1.05, CREAM)], "food": [("HE TOOK AWAY", .70, CREAM), ("ITS FOOD", 1.08, GOLD)]}
CLOCKS = {"clock545": ("5:45", 172.5, 270.0), "clock555": ("5:55", 177.5, 330.0)}
def _title_light():
    K.world("kloofendal_48d_partly_cloudy_puresky", 0.75, rot=60); K.area((-3, -6, 5), (0, 0, 0), 4, 420, "#fff2dc"); K.area((4, -3, -4), (0, 0, 0), 4, 260, "#ff8a30"); K.sc.render.film_transparent = True
def titles(out, only=()):
    for n, lines in TITLES.items():
        if only and n not in only: continue
        EP.setup(int(os.environ.get("SMP", 40)), 100); r = K.sc.render; r.resolution_x, r.resolution_y = 1080, 720; _title_light(); side = glow("tside", "#d6400c", .42); back = mat("tback", "#1d0f08", 0.6); z = 0; objs = []
        for i, (t, s, col) in enumerate(lines): z -= 0.0 if i == 0 else 0.5 * (lines[i - 1][1] + s) * 0.90; objs += [text3d(t, s, glow(col, col, .95), side, .17, .014, 0.0, (0, 0, z)), text3d(t, s, back, back, .07, .02, .028, (0, .30 * s, z))]
        bpy.context.view_layer.update(); xs = [(o.matrix_world @ Vector(c)) for o in objs for c in o.bound_box]; w = max(p.x for p in xs) - min(p.x for p in xs); zt, zb = max(p.z for p in xs), min(p.z for p in xs); K.camera((0, -12, (zt + zb) / 2 - 3.4), (0, 0, (zt + zb) / 2), 36 * 12.6 / (w / 0.90)); shot(f"{out}/{n}.png")
    for n, (dg, ha, ma) in CLOCKS.items():
        if only and n not in only: continue
        EP.setup(int(os.environ.get("SMP", 40)), 100); r = K.sc.render; r.resolution_x, r.resolution_y = 1080, 900; _title_light(); wood = pbr("wood_table_001", 1.1, local=True, tint="#d99a62"); brass = K.BRASS(); ink = mat("cink", "#17120e", 0.4); face = glow("cface", "#fff4dc", .35); red = mat("cred", "#c5321b", .4)
        def cyl(rad, d, y, m, seg=128): bpy.ops.mesh.primitive_cylinder_add(vertices=seg, radius=rad, depth=d, location=(0, y, 0), rotation=(math.pi / 2, 0, 0)); o = bpy.context.object; o.data.materials.append(m); o.data.shade_smooth(); mo = o.modifiers.new("b", "BEVEL"); mo.width = .02; mo.segments = 3; return o
        cyl(1.16, .34, .12, wood); cyl(1.0, .06, -.06, face); bpy.ops.mesh.primitive_torus_add(major_radius=1.03, minor_radius=.055, major_segments=128, location=(0, -.08, 0), rotation=(math.pi / 2, 0, 0)); bpy.context.object.data.materials.append(brass); bpy.context.object.data.shade_smooth()
        for i in range(60): a = math.radians(i * 6); big = i % 5 == 0; L = .11 if big else .05; o = box("tk", (math.sin(a) * (.93 - L / 2), -.10, math.cos(a) * (.93 - L / 2)), (.032 if big else .012, .02, L), ink); o.rotation_euler = (0, a, 0)
        for i in range(1, 13): a = math.radians(i * 30); text3d(str(i), .235, ink, ink, .05, .004, 0, (math.sin(a) * .69, -.10, math.cos(a) * .69), "num")
        for deg, L, wd, y, m in ((ha, .50, .075, -.15, ink), (ma, .76, .050, -.19, ink)): a = math.radians(deg); o = box("hand", (math.sin(a) * (L / 2 - .08), y, math.cos(a) * (L / 2 - .08)), (wd, .025, L + .16), m); o.rotation_euler = (0, a, 0)
        o = cyl(.075, .09, -.20, red, 48); text3d(dg, .82, glow("dg", GOLD, .95), glow("tside", "#d6400c", .42), .12, .016, 0, (0, -.42, -1.22)); text3d(dg, .82, mat("tback", "#1d0f08", .6), mat("tback", "#1d0f08", .6), .14, .03, .030, (0, -.33, -1.22)); K.camera((0, -12, -1.9), (0, 0, -.28), 36 * 12 / 3.35); shot(f"{out}/{n}.png")
def shot(path):
    s = K.sc.render; s.image_settings.media_type = "IMAGE"; s.image_settings.file_format = "PNG"; s.image_settings.color_mode = "RGBA"; s.image_settings.color_depth = "8"; s.filepath = path; bpy.ops.render.render(write_still=True); print("TITLE", path, flush=True)
# ---------------------------------------------------------------- S10: grass for dinner
C10 = (0.0, 104.0); ZT = 0.86                                                                       # table place on the flat ridge, height of its top
def lathe(name, prof, m, seg=96, loc=(0, 0, 0)):
    vs = [(r * math.cos(a), r * math.sin(a), z) for r, z in prof for a in [2 * math.pi * i / seg for i in range(seg)]]; n = len(prof); fs = [(i * seg + j, i * seg + (j + 1) % seg, (i + 1) * seg + (j + 1) % seg, (i + 1) * seg + j) for i in range(n - 1) for j in range(seg)]; me = bpy.data.meshes.new(name); me.from_pydata(vs, [], fs); me.shade_smooth(); me.materials.append(m); o = bpy.data.objects.new(name, me); K.sc.collection.objects.link(o); o.location = loc; o.modifiers.new("s", "SUBSURF").render_levels = 1; return o
def dinner(level):
    """table, cloth, plate; level 4..0 = how much grass is left"""
    cx, cy = C10; z0 = h(cx, cy); T = z0 + ZT; e = K.ph("dining_table", (cx, cy, z0 - .02), 0.0); e.scale = (e.scale[0] * .92, e.scale[1] * .86, ZT / .88); hw, hd = 1.09, .64; R = .09
    def cl(u, v):
        x, y = (u - .5) * 2 * (hw + .30), (v - .5) * 2 * (hd + .30); ox, oy = max(abs(x) - hw, 0), max(abs(y) - hd, 0); z = 0.0; f = .018 * math.sin(x * 19 + 2 * math.sin(y * 3)) * min(1, oy / .12) + .018 * math.sin(y * 17) * min(1, ox / .12); X = math.copysign(min(abs(x), hw + .012 * (ox > 0)), x) + math.copysign(.10 * ox, x) * (ox > 0); Y = math.copysign(min(abs(y), hd + .012 * (oy > 0)), y) + math.copysign(.10 * oy, y) * (oy > 0); d = max(ox, oy); z = -d; X += f * (ox > 0); Y += f * (oy > 0); return (cx + X, cy + Y, T + .006 + z)
    K.sheet("cloth", 1, 1, pbr("gingham_check", .42, sat=1.05, bright=1.15, local=True), cl, 150, 110)
    por = mat("porcelain", "#f4f1ea", .12); por.node_tree.nodes["Principled BSDF"].inputs["Coat Weight"].default_value = .5; px, py = cx, cy + .10; lathe("plate", [(.001, .012), (.22, .012), (.26, .016), (.30, .034), (.40, .052), (.425, .060), (.430, .057), (.405, .044), (.30, .020), (.25, .002), (.001, .002)], por, loc=(px, py, T + .008)); blue = mat("rimblue", "#274f9c", .15); lathe("rim", [(.405, .0545), (.418, .0590), (.4185, .0598), (.404, .0552)], blue, loc=(px, py, T + .008)); lathe("rim2", [(.318, .0385), (.323, .0395), (.3232, .0402), (.3178, .0392)], blue, loc=(px, py, T + .008))
    st = K.STEEL(); box("knife", (px + .53, py, T + .016), (.022, .34, .006), st); box("kh", (px + .53, py + .21, T + .018), (.028, .14, .014), mat("kn", "#3a2314", .5)); K.sheet("napkin", 1, 1, K.cloth("#f2efe6"), lambda u, v: (px - .64 + .20 * u, py - .18 + .34 * v, T + .012 + .010 * math.sin(u * 7 + v * 3)), 18, 18)
    for dx, t in ((-.86, "#e9e6df"), (-.78, "#3b3835")): lathe("shaker", [(.001, .001), (.030, .001), (.032, .03), (.024, .08), (.022, .095), (.001, .096)], mat("sh" + t, t, .25), 32, (cx + dx, cy - .34, T + .007)); lathe("cap", [(.023, .094), (.024, .105), (.014, .118), (.001, .120)], st, 32, (cx + dx, cy - .34, T + .007))
    import blsveg as VG; pr = W.protos("dry"); rg = np.random.default_rng(3); n = 420; r, a = .285 * np.sqrt(rg.random(n)), rg.uniform(0, 6.283, n); x, y = r * np.cos(a), r * np.sin(a); order = np.argsort(x * .6 + y * .35 + rg.normal(0, .03, n)); rank = np.empty(n); rank[order] = np.arange(n) / n; keep = rank < [0, .28, .55, .80, 1.01][level]; crumbs = (rg.random(n) < .03) & (level < 4) & ~keep; k = rg.integers(0, len(pr), n); sz = rg.uniform(.62, 1.05, n) * (1.15 - 1.2 * r); hue = np.clip(rg.normal(.55, .2, n), 0, .97); yaw = rg.uniform(0, 6.283, n); tilt = .9 * r
    for i, o in enumerate(pr): q = (k == i) & keep; VG._instance(f"din{i}", o, np.stack([px + x[q], py + y[q], np.full(q.sum(), T + .020)], 1), np.stack([-np.sin(a[q]) * tilt[q] + rg.normal(0, .12, q.sum()), np.cos(a[q]) * tilt[q], yaw[q]], 1), np.stack([sz[q], sz[q], sz[q] * 1.05], 1), {"hue": hue[q]}, coll="dinner")
def s10(out, variants):
    for v in variants or ("A", "L3", "L2", "L1", "L0"):
        cx, cy = C10; z0 = h(cx, cy); EP.setup(int(os.environ.get("SMP", 36)), over=1.08); K.camera((cx + .05, cy + 2.55, z0 + 1.72), (cx, cy - .05, z0 + 1.16), 38); bpy.context.view_layer.update(); S = [W.cam_sample()]; W.sky(rot=40); W.sunlamp(); W.ground(W.DRYG()); cl = lambda x, y: (np.abs(x - cx) < 1.25) & (np.abs(y - cy) < .85) | (np.hypot(x - cx, y - cy - 2.55) < .8); import escshots as X; W.grass(S, "dry", clear=cl, size=.7, cap=260000); W.trees(S, X.PINES() + X.SIDE()); dinner(4 if v == "A" else int(v[1])); EP.save(f"{out}/S10{v}.npz")
# ---------------------------------------------------------------- S14: the ranger's desk
BW, BH, BT = .25, .33, .080
def _paper(w, hh, seed=1):
    rs = np.random.RandomState(seed); n = np.asarray(Image.fromarray((rs.rand(40, 30) * 255).astype(np.uint8)).resize((w, hh), Image.BICUBIC), np.float32) / 255; g = rs.rand(hh, w); a = np.array([243, 232, 206], np.float32) * (1 - .05 * n[..., None] - .03 * g[..., None]); y, x = np.mgrid[0:hh, 0:w]; e = np.minimum(np.minimum(x, w - x) / w, np.minimum(y, hh - y) / hh); a *= (1 - .16 * np.exp(-e / .035))[..., None]; return Image.fromarray(a.clip(0, 255).astype(np.uint8))
def _ink(im, draw):
    """draws on its own layer and multiplies it in, so the letters look printed"""
    l = Image.new("L", im.size, 0); draw(ImageDraw.Draw(l)); a = np.asarray(im, np.float32); m = np.asarray(l.filter(ImageFilter.GaussianBlur(.8)), np.float32)[..., None] / 255; return Image.fromarray((a * (1 - m * .88) + np.array([34, 28, 26]) * m * .88).clip(0, 255).astype(np.uint8))
def page_title():
    Wp, Hp = 1100, 1452; im = _paper(Wp, Hp, 3); f = lambda n, s: font(n, s)
    def d1(d):
        for t, y, s in (("ESCAPE", 245, 205), ("FIRE", 455, 205)): d.text((Wp / 2, y), t, font=f(SLAB, s), fill=255, anchor="mm")
        d.line([(150, 590), (Wp - 150, 590)], fill=255, width=7); d.line([(150, 606), (Wp - 150, 606)], fill=255, width=3); y = 1120
        for t in ("Burn the grass in front of you.", "Step into the black patch.", "The big fire goes around it."): d.text((Wp / 2, y), t, font=f(TYPE, 52), fill=235, anchor="mm"); y += 92
    im = _ink(im, d1); d = ImageDraw.Draw(im, "RGBA"); cx, cy = Wp / 2, 850; rs = np.random.RandomState(4)
    for r, c in ((215, (196, 84, 30, 255)), (190, (224, 120, 44, 255))):                              # drawing: flames flow round the black circle
        for i in range(44): a = 2 * math.pi * i / 44; x, y = cx + r * 1.75 * math.cos(a), cy + r * .78 * math.sin(a); s = rs.uniform(26, 46); d.polygon([(x - s * .36, y + s * .3), (x + s * .36, y + s * .3), (x + s * .08, y - s * .9)], fill=c)
    d.ellipse([cx - 235, cy - 102, cx + 235, cy + 102], fill=(40, 34, 32, 255)); d.ellipse([cx - 14, cy - 62, cx + 14, cy - 34], fill=(238, 214, 180, 255)); d.line([(cx, cy - 34), (cx, cy + 20)], fill=(238, 214, 180, 255), width=7); d.line([(cx, cy + 20), (cx - 18, cy + 58)], fill=(238, 214, 180, 255), width=7); d.line([(cx, cy + 20), (cx + 18, cy + 58)], fill=(238, 214, 180, 255), width=7); d.line([(cx - 24, cy - 8), (cx + 24, cy - 8)], fill=(238, 214, 180, 255), width=7); return save(im, "esc_title.png")
def page_rows(seed, head="FIRE REPORTS"):
    Wp, Hp = 1100, 1452; im = _paper(Wp, Hp, 10 + seed); rs = np.random.RandomState(seed)
    def d1(d):
        d.text((Wp / 2, 140), head, font=font(SLAB, 78), fill=240, anchor="mm"); d.line([(110, 205), (Wp - 110, 205)], fill=240, width=5)
        for i in range(13): y = 290 + i * 86; d.text((120, y), f"No. {49970 + seed * 13 + i:,}", font=font(TYPE, 52), fill=255, anchor="lm", stroke_width=1); d.text((Wp - 120, y), ("lightning", "campfire", "dry grass", "pine forest")[rs.randint(4)], font=font(TYPE, 52), fill=255, anchor="rm", stroke_width=1); d.line([(110, y + 42), (Wp - 110, y + 42)], fill=90, width=2)
    return save(_ink(im, d1), f"esc_rows{seed}.png")
def cover_pic(stamped):
    Wp, Hp = 1100, 1452; rs = np.random.RandomState(2); n = rs.rand(Hp, Wp); a = np.ones((Hp, Wp, 3), np.float32) * np.array([46, 72, 52], np.float32) * (.88 + .20 * n[..., None]); im = Image.fromarray(a.clip(0, 255).astype(np.uint8)); d = ImageDraw.Draw(im); gold = (222, 184, 96); d.rectangle([44, 44, Wp - 44, Hp - 44], outline=gold, width=9); d.rectangle([64, 64, Wp - 64, Hp - 64], outline=gold, width=3); d.text((Wp / 2, 205), "FOREST SERVICE", font=font(SLAB, 92), fill=gold, anchor="mm"); d.line([(250, 290), (Wp - 250, 290)], fill=gold, width=5)
    lb = _paper(880, 620, 5); im.paste(lb, (110, 400)); d.rectangle([110, 400, 990, 1020], outline=(120, 92, 48), width=6); d.rectangle([132, 422, 968, 998], outline=(120, 92, 48), width=2); d.text((Wp / 2, 1210), "FIRE RECORDS", font=font(SLAB, 84), fill=gold, anchor="mm")
    if stamped:
        l = Image.new("L", (880, 620), 0); q = ImageDraw.Draw(l); q.rounded_rectangle([56, 60, 824, 560], 34, outline=255, width=17); q.text((440, 215), "50,000", font=font(SLAB, 178), fill=255, anchor="mm"); q.text((440, 420), "FIRES", font=font(SLAB, 190), fill=255, anchor="mm"); l = l.rotate(3.0, Image.BICUBIC); g = np.asarray(Image.fromarray((rs.rand(155, 220) * 255).astype(np.uint8)).resize((880, 620), Image.BICUBIC), np.float32) / 255; m = (np.asarray(l.filter(ImageFilter.GaussianBlur(1.2)), np.float32) / 255 * np.clip(1.25 - .55 * g, 0, 1))[..., None]; b = np.asarray(im, np.float32).copy(); b[400:1020, 110:990] = b[400:1020, 110:990] * (1 - .93 * m) + np.array([178, 24, 18]) * .93 * m; im = Image.fromarray(b.clip(0, 255).astype(np.uint8))
    return save(im, f"esc_cover{int(stamped)}.png")
def room14():
    K.flat_world("#e6ebf0", .85); wood = pbr("wood_table_001", 1.5, tint="#ffd9ae", rough=1.0, sat=.62, bright=3.0, rot=(0, 0, math.radians(90))); box("desk", (0, .22, -.03), (2.6, 1.9, .06), wood); wl = pbr("painted_plaster_wall", 2.2, tint="#e9dfc4"); box("wall", (0, 1.62, .6), (5, .1, 3.4), wl)
    K.ph("wooden_bookshelf_worn", (.95, 1.34, -.78), 0.0); K.ph("vintage_radio_transceiver", (-.52, .93, 0), math.radians(14), size=.30); K.ph("desk_lamp_arm_01", (.60, .78, 0), math.radians(215), size=.70); K.ph("hanging_picture_frame_01", (-.42, 1.55, .55), 0.0, size=.52); K.ph("seadogs_compass", (-.40, .34, 0), math.radians(25), scale=1.15); K.ph("book_encyclopedia_set_01", (.18, 1.05, 0), math.radians(4), size=.25)
    felt = pbr("hessian_230", .18, tint="#a98a5c", sat=.7, bright=1.5, local=True) if os.path.exists(f"{K.PH}/hessian_230") else mat("felt", "#a48556", .95)                                      # campaign hat: wide flat brim, tall crown pinched on four sides
    def hat(u, v): a = u * 2 * math.pi; s = v * 3; pts = [(.215, .012), (.110, .008), (.094, .085), (.0, .135)]; i = min(2, int(s)); f = s - i; r, z = [pts[i][q] + (pts[i + 1][q] - pts[i][q]) * f for q in (0, 1)]; cr = max(0, min(1, (v - .34) / .4)) * (1 - max(0, (v - .8) / .2)); r *= 1 - .17 * cr * (max(0, math.cos(4 * a)) ** 2); z += .010 * (v < .33) * math.cos(2 * a) * (1 - v * 3); return (r * math.cos(a), r * math.sin(a) * 1.10, z)
    e = K.group(lambda: (K.sheet("hat", 1, 1, felt, hat, 96, 40), K.sheet("band", 1, 1, mat("hband", "#3b2413", .5), lambda u, v: (.1125 * math.cos(u * 6.2832), .1125 * 1.10 * math.sin(u * 6.2832), .012 + .020 * v), 64, 1)), (.43, .33, .004), math.radians(20)); pen = K.group(lambda: (box("p1", (0, 0, .004), (.008, .17, .008), mat("pen", "#d9a21f", .4)), box("p2", (0, .092, .004), (.0078, .016, .0078), mat("pink", "#d98a86", .8))), (-.335, .085, 0), math.radians(-28))
    s = K.sun(152, 38, 5.2, .9, "#ffe2b4"); g = mat("gobo", "#555555", .9)                          # window bars throw their shadow over the desk
    d = V((math.cos(math.radians(152)) * math.cos(math.radians(38)), math.sin(math.radians(152)) * math.cos(math.radians(38)), math.sin(math.radians(38)))); c = V((0, .25, 0)) + d * 1.55; q = d.to_track_quat("Z", "Y").to_euler()
    gb = K.group(lambda: [box("g", p, sz, g) for p, sz in (((0, 0, 0), (.035, 1.5, .02)), ((0, .28, 0), (1.1, .035, .02)), ((0, -.20, 0), (1.1, .035, .02)), ((-.95, 0, 0), (.95, 2.4, .02)), ((.98, 0, 0), (.95, 2.4, .02)), ((0, 1.10, 0), (3, .9, .02)), ((0, -1.05, 0), (3, .9, .02)))], c, tuple(q)); K.area((-1.6, -.3, 1.5), (0, .2, 0), 1.2, 16, "#eaf1ff"); K.area((1.3, -1.0, 1.3), (0, .2, 0), 1.2, 9, "#ffe9cc")
    for o in gb.children: o.visible_camera = False
_BK = []
def book(cover=0.0, flips=(), stamped=True, title=True, done=0.0):
    """cover 0..1 = closed..open; flips = turning angles 0..1 of loose sheets; done = share of pages already on the left"""
    for o in _BK: bpy.data.objects.remove(o, do_unlink=True)
    _BK.clear(); b0 = set(bpy.data.objects); edge = mat("pedge", "#e9dcbc", .9, scuff=0) if False else mat("pedge", "#e6d8b6", .9); cloth = mat("bcloth", "#2e4834", .8); tr, tl = (BT - .012) * (1 - .45 * done), (BT - .012) * .45 * done; w, hh = BW - .008, BH - .012; pr = lambda s, t: .004 + t * (1 - math.exp(-s * (9 + 25 * (1 - cover)))) 
    box("bot", (BW / 2, BH / 2, .002), (BW, BH, .004), cloth)
    def block(t, sg, top):
        if t < .002: return
        K.sheet("top", 1, 1, top, lambda u, v: (sg * (w * u if sg > 0 else w * (1 - u)), .006 + hh * v, pr(u if sg > 0 else 1 - u, t)), 40, 2)
        K.sheet("ef", 1, 1, edge, lambda u, v: (sg * w * u, .006, .004 + (pr(u, t) - .004) * v), 40, 1); K.sheet("eb", 1, 1, edge, lambda u, v: (sg * w * u, .006 + hh, .004 + (pr(u, t) - .004) * v), 40, 1); K.sheet("es", 1, 1, edge, lambda u, v: (sg * w, .006 + hh * u, .004 + (pr(1, t) - .004) * v), 2, 1)
    block(tr, 1, pic(page_title() if title else page_rows(1), .85)); block(tl, -1, pic(page_rows(3), .85))
    a = math.pi * cover; hz = (BT - .002) * (1 - cover) + .002 * cover; hx = -.002; cv = K.sheet("cv", 1, 1, pic(cover_pic(stamped), .55), lambda u, v: (hx + math.cos(a) * BW * u - math.sin(a) * .0022, BH * v, hz + math.sin(a) * BW * u + math.cos(a) * .0022), 2, 2); ci = K.sheet("ci", 1, 1, mat("endp", "#d8c9a2", .9), lambda u, v: (hx + math.cos(a) * BW * u + math.sin(a) * .0022, BH * v, hz + math.sin(a) * BW * u - math.cos(a) * .0022), 2, 2)
    for v0 in (0, 1): K.sheet("ce", 1, 1, cloth, lambda u, v, v0=v0: (hx + math.cos(a) * BW * u - math.sin(a) * .0022 * (2 * v - 1), BH * v0, hz + math.sin(a) * BW * u + math.cos(a) * .0022 * (2 * v - 1)), 2, 1)
    K.sheet("ce2", 1, 1, cloth, lambda u, v: (hx + math.cos(a) * BW - math.sin(a) * .0022 * (2 * v - 1), BH * u, hz + math.sin(a) * BW + math.cos(a) * .0022 * (2 * v - 1)), 2, 1)
    K.sheet("spine", 1, 1, cloth, lambda u, v: (hx - .016 * math.sin(math.pi * v) * (1 - cover) - .001, BH * u, .0 + hz * v), 2, 12)
    for i, f in enumerate(flips):
        if not 0 < f < 1: continue
        th = math.pi * f; n = 30; xs, zs, phs = [0.0], [.010 + .5 * (tr + tl) * .25], []
        for j in range(n): s = (j + .5) / n; ph = min(math.pi, max(0.0, th + .95 * math.sin(th) * (.35 - s) * (1 if f < .5 else 1))); xs.append(xs[-1] + w / n * math.cos(ph)); zs.append(max(zs[-1] + w / n * math.sin(ph), pr((j + 1) / n, tr if xs[-1] > 0 else tl) + .001)); phs.append(ph)
        nm = [(-math.sin(p), math.cos(p)) for p in phs[:1] + phs]        # the two faces sit along the page's own normal, and the back runs outer edge to spine, so it never reads mirrored
        for side, off in ((0, .0004), (1, -.0004)): K.sheet("fl", 1, 1, pic(page_rows(2 + (i + side) % 3), .85, sss=.25), lambda u, v, off=off, side=side: (lambda k: (xs[k] + nm[k][0] * off, .006 + hh * v, zs[k] + nm[k][1] * off))(int(round((1 - u if side else u) * n))), n, 2)
    new = [o for o in bpy.data.objects if o not in b0]; e = K.empty("bk", (-.005, .02, .0)); e.rotation_euler = (math.radians(13), 0, 0); _BK.extend(new + [e])
    for o in new: o.parent = e
CAM14 = ((.045, -.50, .56), (.045, .150, .060), 44)
def beauty(path, alpha=False):
    r = K.sc.render; r.film_transparent = alpha; q = r.image_settings; q.media_type = "IMAGE"; q.file_format = "OPEN_EXR"; q.color_depth = "16"; q.exr_codec = "DWAA"; q.color_mode = "RGBA" if alpha else "RGB"; r.filepath = path; bpy.ops.render.render(write_still=True); print("BEAUTY", path, flush=True)
BOOK = (0.0, .88, .22, .70)                                                                         # x0, x1, y0, y1 (from the top) of the page-turn frames that are rendered
FLIP = (59.95, 62.35)                                                                               # cover opens and pages turn between these seconds of the voice
def flip_state(t):
    k = (t - FLIP[0]) / (FLIP[1] - FLIP[0]); e = lambda a, b: float(sm(np.array((k - a) / (b - a)))); n = 9; fl = [e(.22 + .060 * i, .22 + .060 * i + .30) for i in range(n)]; return e(0, .36), fl, sum(fl) / n
def s14(out, variants):
    todo = variants or ["C0", "C1", "ST", "END", "F"]; os.makedirs(f"{out}/S14", exist_ok=True)
    for v in todo:
        _BK.clear(); big = v != "F"; EP.setup(int(os.environ.get("SMP", 40)), over=1.5 if big else 1.2); K.camera(*CAM14, fstop=5.0, focus=.72)
        if v == "ST":                                                                                # rubber stamp on its own clear layer, standing on the label
            K.flat_world("#dfe6ee", .6); K.sun(152, 38, 5.2, .9, "#ffe2b4"); K.area((1.3, -1.0, 1.3), (0, .2, 0), 1.2, 12, "#ffe9cc"); wd = mat("stw", "#7c3f1c", .3); e = K.group(lambda: (box("bl", (0, 0, .016), (.205, .145, .032), mat("stb", "#8a5a30", .5)), box("ru", (0, 0, -.003), (.20, .14, .008), mat("rub", "#8f1712", .8)), lathe("hd", [(.001, .15), (.022, .148), (.032, .130), (.030, .112), (.017, .092), (.015, .060), (.026, .036), (.030, .030)], wd, 48), lathe("fe", [(.0155, .078), (.0185, .076), (.0185, .068), (.0155, .066)], K.BRASS(), 48)), (0, 0, 0)); r = math.radians(13); e.rotation_euler = (r, 0, math.radians(3)); y, z = BH * .512, BT + .012; e.location = (-.005 + BW / 2, .02 + y * math.cos(r) - z * math.sin(r), y * math.sin(r) + z * math.cos(r)); beauty(f"{out}/S14/ST.exr", True); continue
        room14()
        if v in ("C0", "C1"): book(0.0, stamped=v == "C1"); beauty(f"{out}/S14/{v}.exr")
        elif v == "END": book(1.0, done=1.0); beauty(f"{out}/S14/END.exr")
        else:
            r = K.sc.render; r.use_border, r.use_crop_to_border = True, False; r.border_min_x, r.border_max_x, r.border_min_y, r.border_max_y = 0.0, BOOK[1], 1 - BOOK[3], 1 - BOOK[2]      # only the book changes, the rest comes from END
            ts = [i for i in range(int(math.ceil(FLIP[0] * 30)), int(FLIP[1] * 30) + 1)]; st = int(os.environ.get("STEP", 1))
            for i in ts[::st]:
                p = f"{out}/S14/f{i:04d}.exr"
                if os.path.exists(p): continue
                c, fl, dn = flip_state(i / 30); book(c, fl, done=dn, title=fl[-1] > .002); beauty(p)
def plates(out, name, variants=()):
    if name == "T": os.makedirs(f"{out}/T", exist_ok=True); return titles(f"{out}/T", variants)
    return s10(out, variants) if name == "S10" else s14(out, variants)
