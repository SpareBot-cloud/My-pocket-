# Rooms of the one dollar counterfeiter Short: kitchen (S3, after the fire S9/S10), agents' office (S2), corner grocery (S4a).
import math, random
import bpy
import numpy as np
from mathutils import Vector as V, Matrix
from PIL import Image, ImageDraw, ImageFilter
import dolkit as K, dolprops as D
from dolkit import box, tube, revolve, mat, lin, ease, paint, pbr, ph, Person
P = K.GEN + "/pics/"
br = lambda t, a=0.45, hz=0.45: a * math.sin(t * 2 * math.pi * hz)
blink = lambda t, o=0.0: (t + o) % 2.7 < 0.1

# ---------------------------------------------------------------- pictures
def soot_png():
    n = P + "soot.png"; w, h = 512, 768; rs = np.random.RandomState(4); y, x = np.mgrid[0:1:h * 1j, 0:1:w * 1j]; f = sum(np.asarray(Image.fromarray((rs.rand(4 * 2 ** k, 3 * 2 ** k) * 255).astype(np.uint8)).resize((w, h), Image.BICUBIC), float) / 255 / 2 ** k for k in range(6)) / 1.97
    a = np.clip((1.0 - np.abs(x - 0.5) * 2.1) * 1.2 * np.clip(1.15 - y * 0.9, 0, 1) + (f - 0.5) * 1.3 - 0.12, 0, 1) ** 1.3 * np.clip((1 - y) * 6, 0, 1) * np.clip(np.minimum(x, 1 - x) * 7, 0, 1); im = np.zeros((h, w, 4), np.uint8); im[..., :3] = (22, 18, 16); im[..., 3] = (a * 235).astype(np.uint8); Image.fromarray(im).save(n); return n
def wallpaper_png():
    """faded 1930s wallpaper: small sprigs between thin stripes"""
    s = 1024; im = Image.new("RGB", (s, s), "#d9c89a"); d = ImageDraw.Draw(im)
    for x in range(0, s, 128): d.rectangle([x, 0, x + 5, s], fill="#c4a877"); d.rectangle([x + 12, 0, x + 14, s], fill="#c4a877")
    for i in range(8):
        for j in range(8):
            cx, cy = i * 128 + 70, j * 128 + (64 if i % 2 else 0) + 30; d.line([cx, cy + 34, cx + 2, cy], fill="#6f7f4d", width=3)
            for q in (-1, 1): d.ellipse([cx + q * 12 - 9, cy + 12, cx + q * 12 + 9, cy + 22], fill="#7f8f5c")
            for a in range(5): r = a * 2 * math.pi / 5; d.ellipse([cx + 11 * math.cos(r) - 7, cy - 6 + 11 * math.sin(r) - 7, cx + 11 * math.cos(r) + 7, cy - 6 + 11 * math.sin(r) + 7], fill="#b5563f")
            d.ellipse([cx - 5, cy - 11, cx + 5, cy - 1], fill="#e3c04e")
    p = P + "wallpaper.jpg"; im.filter(ImageFilter.GaussianBlur(0.8)).save(p, quality=92); return p
def tiled(path, w, scale, grime=0.6):
    m = bpy.data.materials.new("tiled"); m.use_nodes = True; nt = m.node_tree; b = nt.nodes["Principled BSDF"]; N = nt.nodes.new; L = nt.links.new; g = N("ShaderNodeNewGeometry"); mp = N("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (1 / scale,) * 3; L(g.outputs["Position"], mp.inputs[0]); t = N("ShaderNodeTexImage"); t.image = bpy.data.images.load(path); t.projection = "BOX"; t.projection_blend = 0.05; L(mp.outputs[0], t.inputs[0])
    n = N("ShaderNodeTexNoise"); n.inputs["Scale"].default_value = 1.1; n.inputs["Detail"].default_value = 8; L(g.outputs["Position"], n.inputs["Vector"]); r = N("ShaderNodeMapRange"); r.inputs[1].default_value = 0.42; r.inputs[2].default_value = 0.72; r.inputs[4].default_value = grime; L(n.outputs[0], r.inputs[0]); x = N("ShaderNodeMix"); x.data_type = "RGBA"; x.blend_type = "MULTIPLY"; x.inputs[7].default_value = (0.42, 0.33, 0.22, 1); L(r.outputs[0], x.inputs[0]); L(t.outputs[0], x.inputs[6]); L(x.outputs[2], b.inputs["Base Color"]); b.inputs["Roughness"].default_value = 0.9
    bp = N("ShaderNodeBump"); bp.inputs[0].default_value = 0.25; bp.inputs[1].default_value = 0.004; n3 = N("ShaderNodeTexNoise"); n3.inputs["Scale"].default_value = 60; L(g.outputs["Position"], n3.inputs["Vector"]); L(n3.outputs[0], bp.inputs["Height"]); L(bp.outputs[0], b.inputs["Normal"]); return m

# ---------------------------------------------------------------- kitchen
def stove():
    """1930s enamel gas range on legs"""
    en = mat("enamel", "#e9e4d2", 0.18, coat=0.8, grime=0.35); gr = mat("enamelg", "#4f7a5e", 0.2, coat=0.8); ir = K.IRON()
    box("oven", (0, 0, 0.55), (0.78, 0.52, 0.56), en, bevel=0.02); box("door", (0.0, -0.268, 0.53), (0.60, 0.018, 0.40), en, bevel=0.012); tube("bar", (-0.2, -0.30, 0.70), (0.2, -0.30, 0.70), 0.009, K.CHROME()); box("top", (0, 0, 0.845), (0.82, 0.56, 0.03), gr, bevel=0.008); box("back", (0, 0.26, 1.02), (0.82, 0.03, 0.34), en, bevel=0.01); box("shelf", (0, 0.20, 1.19), (0.82, 0.16, 0.022), gr, bevel=0.006); box("strip", (0, -0.275, 0.775), (0.78, 0.02, 0.07), gr, bevel=0.006)
    for x in (-0.36, 0.36):
        for y in (-0.22, 0.22): tube("leg", (x, y, 0.28), (x * 1.04, y * 1.05, 0.0), 0.022, gr, r2=0.013)
    for i in range(4): revolve("knob", [(-0.31, 0), (-0.31, 0.018), (-0.285, 0.020), (-0.285, 0)], mat("bake", "#1a1614", 0.3), n=20, axis="y").location = (-0.27 + 0.18 * i, 0, 0.775)
    for x in (-0.2, 0.2):
        for y in (-0.12, 0.13):
            revolve("burn", [(0.86, 0.0), (0.86, 0.05), (0.875, 0.045), (0.875, 0.0)], ir, n=24, axis="z").location = (x, y, 0); [tube("gr", (x + 0.11 * math.cos(a), y + 0.11 * math.sin(a), 0.885), (x + 0.02 * math.cos(a), y + 0.02 * math.sin(a), 0.885), 0.006, ir, n=8) for a in (0.785, 2.356, 3.927, 5.498)]
def door(w=0.86, h=2.05, color="#7b8a6a", num=None):
    """old 4-panel door hinged at the origin (opens round z), extends to +x, faces -y"""
    m = paint(color, 0.45, 0.55, coat=0.15); box("slab", (w / 2, 0.02, h / 2), (w, 0.03, h), m)
    for x0, x1 in ((0.10, w / 2 - 0.05), (w / 2 + 0.05, w - 0.10)):
        for z0, z1 in ((0.18, 0.90), (1.06, h - 0.13)):
            for s in (-1, 1): box("pan", ((x0 + x1) / 2, 0.02 + s * 0.016, (z0 + z1) / 2), (x1 - x0, 0.012, z1 - z0), m, bevel=0.004); box("pan2", ((x0 + x1) / 2, 0.02 + s * 0.020, (z0 + z1) / 2), (x1 - x0 - 0.10, 0.016, z1 - z0 - 0.10), m, bevel=0.006)
    for s in (-1, 1): revolve("kn", [(s * 0.02, 0.0), (s * 0.02, 0.022), (s * 0.05, 0.012), (s * 0.06, 0.026), (s * 0.085, 0.024), (s * 0.092, 0.0)], K.BRASS(), n=24, axis="y").location = (w - 0.07, 0.02, 1.0)
    if num:
        p = K.save(num_png(num), f"num{num}.png"); K.quad("num", (w / 2, -0.002, 1.62), 0.16, 0.10, K.pic(p, 0.3))
def num_png(s): im = Image.new("RGB", (320, 200), "#e8e2cc"); d = ImageDraw.Draw(im); d.rectangle([8, 8, 311, 191], outline="#2a3a55", width=8); d.text((160, 100), s, font=K.font("AlfaSlabOne-Regular", 130), fill="#2a3a55", anchor="mm"); return im
def kitchen(after=False, opened=0.0, shafts=None):
    """x -1.35..1.75, y 0..3.4 (back wall), sun through the left window; door in the back wall at x 0.55..1.43"""
    wp = tiled(wallpaper_png(), 1, 1.0, 0.75); wains = paint("#6f8468", 0.5, 0.6); trim = paint("#efe6cf", 0.45, 0.55); fl = pbr("wood_floor_worn", 1.6, rough=0.9, grime=0.5); ceil = pbr("beige_wall_001", 2.0, grime=0.5)
    K.ground("floor", -1.35, 1.75, -2.2, 6.0, fl); K.ground("ceil", -1.35, 1.75, -2.2, 3.4, ceil, z=2.7); WX, WY0, WY1, WZ0, WZ1 = -1.35, 1.15, 2.35, 0.95, 2.25
    K.wall("left", (WX, -2.2), (WX, 3.4), 0, 2.7, wp, [(WY0 + 2.2, WY1 + 2.2, WZ0, WZ1)], 0.25) if False else K.wall("left", (WX, -2.2), (WX, 3.4), 0.0, 2.7, wp, [(WY0 + 2.2, WY1 + 2.2, WZ0, WZ1)], -0.25)
    K.wall("right", (1.75, 3.4), (1.75, -2.2), 0, 2.7, wp, [], -0.2); K.wall("back", (-1.35, 3.4), (1.75, 3.4), 0, 2.7, wp, [(1.90, 2.78, -0.01, 2.07)], 0.18); f = K.wall("front", (-1.35, -2.2), (1.75, -2.2), 0, 2.7, wp, [], 0.1); f.visible_camera = False
    for x0, x1 in ((-1.35, 0.47), (1.51, 1.75)): box("wains", ((x0 + x1) / 2, 3.385, 0.45), (x1 - x0, 0.03, 0.9), wains); box("rail", ((x0 + x1) / 2, 3.37, 0.92), (x1 - x0, 0.06, 0.05), wains, bevel=0.008); box("skirt", ((x0 + x1) / 2, 3.37, 0.07), (x1 - x0, 0.05, 0.14), wains, bevel=0.01)
    for i in range(10): box("bead", (-1.35 + 0.18 * i + 0.1, 3.367, 0.52), (0.012, 0.014, 0.76), wains)
    for y0, y1 in ((-2.2, 1.07), (2.43, 3.4)): box("wl", (-1.335, (y0 + y1) / 2, 0.45), (0.03, y1 - y0, 0.9), wains)
    box("wl", (-1.335, 1.75, 0.42), (0.03, 1.4, 0.84), wains); box("wr", (1.735, 0.6, 0.45), (0.03, 5.6, 0.9), wains); box("railL", (-1.32, 0.6, 0.92), (0.05, 5.6, 0.05), wains, bevel=0.008); box("railR", (1.72, 0.6, 0.92), (0.05, 5.6, 0.05), wains, bevel=0.008)
    s = K.sash((WX - 0.02, (WY0 + WY1) / 2, (WZ0 + WZ1) / 2), WY1 - WY0, WZ1 - WZ0, trim, rot=math.pi / 2 * 1, muntins=(1, 1))                     # window looks to -x... frame faces the room
    for z, hh in ((WZ1 + 0.06, 0.12), (WZ0 - 0.05, 0.06)): box("case", (WX + 0.03, (WY0 + WY1) / 2, z), (0.07 if hh > 0.1 else 0.18, WY1 - WY0 + 0.26, hh), trim, bevel=0.01)
    for y in (WY0 - 0.06, WY1 + 0.06): box("case", (WX + 0.025, y, (WZ0 + WZ1) / 2), (0.05, 0.12, WZ1 - WZ0), trim, bevel=0.01)
    for x in (0.55 - 0.05, 1.43 + 0.05): box("dcase", (x, 3.375, 1.06), (0.11, 0.06, 2.12), trim, bevel=0.01)
    box("dhead", (0.99, 3.37, 2.13), (1.12, 0.07, 0.13), trim, bevel=0.012); dr = K.group(lambda: door(0.88, 2.06, "#8a9a78"), (0.55, 3.42, 0), -opened, name="door")
    # hallway behind the door
    hw = pbr("yellow_plaster", 1.6, grime=0.7, sat=0.7); K.wall("hall", (-1.0, 5.2), (3.0, 5.2), 0, 2.7, hw); K.wall("hallL", (-1.0, 3.6), (-1.0, 5.2), 0, 2.7, hw, [], -0.1); K.wall("hallR", (3.0, 5.2), (3.0, 3.6), 0, 2.7, hw, [], -0.1); K.ground("hc", -1, 3, 3.6, 5.2, ceil, z=2.7)
    if after: K.area((1.0, 4.4, 2.6), (1.0, 4.2, 0), 0.8, 28, "#ffe2b0")
    # light: sunny afternoon from the left window
    K.world("kloofendal_48d_partly_cloudy_puresky", 1.0, rot=20); K.sun(166, 31, 12.5, 0.6, "#ffe9c2"); K.area((WX - 0.35, 1.75, 1.65), (0.4, 1.7, 1.0), 1.2, 110, "#e8f1ff", 1.3); K.area((0.5, -1.9, 2.2), (-0.1, 2.2, 1.0), 1.8, 90, "#fff0dc"); K.sc.view_settings.exposure = 1.65
    d = V((0.832, -0.207, -0.515))
    for y0, y1 in ((2.13, WY1 - 0.03),) if shafts else ():                                               # shafts that pass BEHIND the man (in front of him they make him look see-through)
        for z0, z1 in ((1.12, 1.34), (1.52, 1.76), (1.95, 2.17)): K.beam([(WX + 0.02, y0, z0), (WX + 0.02, y1, z0), (WX + 0.02, y1, z1), (WX + 0.02, y0, z1)], (0.832, 0.03, -0.515), 2.7, gain=shafts, fall=1.2)
    for y0, y1 in () if shafts else ((WY0 + 0.08, 1.71), (1.79, WY1 - 0.08)):
        for z0, z1 in ((WZ0 + 0.10, 1.56), (1.66, WZ1 - 0.08)): K.beam([(WX + 0.02, y0, z0), (WX + 0.02, y1, z0), (WX + 0.02, y1, z1), (WX + 0.02, y0, z1)], d, 2.6, gain=0.018 if after else 0.035, fall=2.0)
    # neighbours seen through the window: brick wall across the airshaft, only a strip so that sky still shows
    K.wall("across", (-7.5, -2.0), (-7.5, 7.0), -4, 1.35, pbr("red_brick_03", 1.5)); return dr
def fixtures(after=False):
    st = K.group(stove, (1.42, 2.10, 0), -math.pi / 2, name="stove"); ph("pot_enamel_01", (1.30, 1.90, 0.885), 0.6, size=0.20); ph("jug_01", (1.62, 2.3, 1.20), 0.4, size=0.17)
    box("shelf", (-0.62, 3.27, 1.62), (1.15, 0.22, 0.03), paint("#efe6cf", 0.45, 0.5), bevel=0.004); [box("brk", (x, 3.30, 1.55), (0.03, 0.16, 0.12), K.IRON()) for x in (-1.05, -0.2)]
    cols = ("#b3392c", "#d79a2b", "#3f6e8a", "#6b7f45", "#e6dcc2")
    for i, x in enumerate((-1.10, -0.98, -0.87)): revolve("tin", [(0, 0), (0, 0.045), (0.13, 0.045), (0.135, 0.04), (0.135, 0)], paint(cols[i], 0.35, 0.4, coat=0.4), n=28, axis="z").location = (x, 3.26, 1.635)
    ph("brass_pot_01", (-0.62, 3.26, 1.635), 0.4, size=0.16); ph("tea_set_01", (-0.24, 3.26, 1.635), 0.0, 0.42)
    ph("vintage_oil_lamp", (-0.42, 3.24, 1.635), 0.0, size=0.24); ph("wall_clock", (-0.62, 3.36, 2.22), 0, size=0.26); ph("hanging_industrial_lamp", (0.15, 2.2, 2.05), 0, size=0.64)
def bills_on_line(t, y=2.75, z=1.98):
    pass
def s3():
    kitchen(shafts=0.10); fixtures(); K.fog("air", (0.2, 1.2, 1.35), (3.08, 4.3, 2.68), 0.012)
    ph("painted_wooden_cabinet", (-0.72, 3.12, 0), 0.0, size=0.98)
    tw = pbr("wood_table_worn", 0.9, rough=0.8); T = 0.74                                                                                     # the work table
    box("ttop", (0.05, 1.45, T - 0.02), (1.55, 0.72, 0.04), tw, bevel=0.006); [box("tleg", (0.05 + sx * 0.69, 1.45 + sy * 0.28, (T - 0.04) / 2), (0.065, 0.065, T - 0.04), tw, bevel=0.006) for sx in (-1, 1) for sy in (-1, 1)]; box("apron", (0.05, 1.13, T - 0.09), (1.4, 0.025, 0.10), tw)
    pr, g = D.press(); pr.location = (0.22, 1.50, T); pr.scale = (1.25,) * 3; bpy.context.view_layer.update()
    ph("wine_bottles_01", (-0.52, 1.34, T), 0.3, size=0.24, only="01") if False else None
    ink = revolve("inkjar", [(0, 0), (0, 0.035), (0.05, 0.035), (0.058, 0.026), (0.072, 0.026), (0.072, 0.0)], mat("inkglass", "#16382a", 0.08, coat=1.0), n=32, axis="z"); ink.location = (0.62, 1.30, T); pl = D.plate(); pl.location = (0.60, 1.56, T + 0.07); pl.rotation_euler = (math.radians(-14), 0, math.radians(-14))
    st = D.bundle(); st.location = (-0.33, 1.27, T); st.rotation_euler = (0, 0, 0.25); st2 = D.bundle(); st2.location = (-0.36, 1.28, T + 0.026); st2.rotation_euler = (0, 0, -0.1); st3 = D.bundle(); st3.location = (-0.56, 1.33, T); st3.rotation_euler = (0, 0, 1.2)
    for i in range(4): n = D.note(s=i * 1.3); n.location = (-0.12 + 0.05 * i, 1.19 + 0.012 * (i % 2), T + 0.004 + 0.003 * i); n.rotation_euler = (0, 0, 0.35 - 0.33 * i)
    # string of drying notes
    S = lambda u: V((-1.33 + 3.06 * u, 2.45, 1.99 - 0.13 * math.sin(u * math.pi))); pts = [S(i / 24) for i in range(25)]; [tube("str", pts[i], pts[i + 1], 0.0022, mat("string", "#cdbb92", 0.9), n=6) for i in range(24)]; hung = []
    for i in range(9):
        u = 0.07 + i * 0.099; p = S(u); n = D.note(s=i * 0.9, curl=1.6); n.scale = (1.25,) * 3; h = K.empty("hang", p); n.parent = h; n.location = (0, 0, -0.050); n.rotation_euler = (math.radians(90), 0, 0); hung.append((h, i)); q = box("peg", (0, 0, 0.0), (0.012, 0.02, 0.05), pbr("kitchen_wood", 0.2, local=True)); q.parent = h
    out = D.note(s=2.0, curl=0.4); out.scale = (1.25,) * 3; old = Person("old", -0.42, 2.02, 1.55, glow=0.16)
    def pose(t):
        a = -(t - 5.25) * 2 * math.pi * 0.62; g["turn"](a); bpy.context.view_layer.update(); z = ease(5.25, 7.95, t)
        for h, i in hung: h.rotation_euler = (0.05 * math.sin(t * 2.1 + i * 1.1), 0, 0.10 * math.sin(i * 2.3) + 0.03 * math.sin(t * 1.7 + i))
        k = min(1.0, max(0.0, (t - 5.35) / 1.9)); s = math.radians(16); y = -0.03 - 0.16 * k; out.location = pr.matrix_world @ V((0, y, 0.216 + (y + 0.155) * math.tan(s) + 0.011)); out.rotation_euler = (s, 0, 0)
        K.camera((0.44 - 0.14 * z, -0.34 + 0.10 * z, 1.72), (-0.06, 1.75, 1.10), 43, 5.6, 2.25)
        r = old.hand(g["tip"](a) + V((0.02, 0, -0.035))); l = old.hand(V((-0.02, 1.52, T + 0.52))) ; old.pose(mood="grin", look=[0.55, 0.5], bob=br(t), lean=1.5 * math.sin(a), l=[-13, 47], lh="relaxed", r=r, rh="fist", er="down", blink=blink(t, 0.4))
    return pose

# ---------------------------------------------------------------- office
def map_png():
    """invented wall map: long island between two rivers, street grid, park, bridges"""
    w, h = 1500, 1680; im = Image.new("RGB", (w, h), "#a9c4c9"); d = ImageDraw.Draw(im); rs = random.Random(3)
    L = [(0, 0), (330, 0), (300, 260), (250, 560), (285, 900), (210, 1180), (240, 1420), (120, 1680), (0, 1680)]; Rr = [(1500, 0), (1080, 0), (1010, 210), (1060, 520), (1000, 800), (1100, 1010), (1040, 1240), (1150, 1460), (1120, 1680), (1500, 1680)]; M = [(620, 40), (800, 20), (850, 260), (900, 540), (860, 800), (905, 1000), (840, 1230), (700, 1500), (610, 1590), (520, 1480), (460, 1220), (430, 900), (455, 600), (520, 300)]
    def land(p, col, ang, sx, sy):
        mk = Image.new("L", (w, h), 0); ImageDraw.Draw(mk).polygon(p, fill=255); g = Image.new("RGB", (w, h), col); e = ImageDraw.Draw(g); ca, sa = math.cos(ang), math.sin(ang)
        for i in range(-60, 90): x = i * sx; e.line([(x * ca, x * sa * 0), (x * ca + 2400 * -sa, 2400 * ca)], fill="#f7f1dc" if i % 4 else "#e6b55e", width=5 if i % 4 else 9); y = i * sy; e.line([(-600, y - 600 * sa), (2200, y + 2200 * sa)], fill="#f7f1dc" if i % 5 else "#e6b55e", width=4 if i % 5 else 8)
        im.paste(g, (0, 0), mk); d.line(p + [p[0]], fill="#5d7f8a", width=7)
    land(L, "#d8c99c", 0.05, 74, 62); land(Rr, "#d6c08f", -0.20, 70, 66); land(M, "#e6d7a6", 0.12, 58, 40); d.polygon([(610, 330), (735, 345), (720, 640), (600, 622)], fill="#8fae6c", outline="#5f7f4a", width=5); d.ellipse([640, 430, 690, 490], fill="#a9c4c9")
    for a, b in (((850, 700), (1010, 760)), ((880, 1010), (1090, 1030)), ((780, 1390), (1110, 1370)), ((470, 520), (262, 540))): d.line([a, b], fill="#7a5a3a", width=15); d.line([a, b], fill="#e9dcb4", width=6)
    f = K.font("LimeLight".replace("LimeLight", "Limelight-Regular"), 92); d.rectangle([60, 60, 760, 210], fill="#efe5c4", outline="#5b4630", width=8); d.text((410, 135), "NEW YORK CITY", font=K.fit(d, "NEW YORK CITY", "Limelight-Regular", 640, 100), fill="#3b2c1c", anchor="mm")
    a = np.asarray(im, np.float32); n = np.asarray(Image.fromarray((np.random.RandomState(1).rand(24, 22) * 255).astype(np.uint8)).resize((w, h), Image.BICUBIC), np.float32)[..., None] / 255; a = a * (0.86 + 0.18 * n) * np.array([1.0, 0.97, 0.88]); g = np.asarray(im.convert("L"), np.float32)
    for x in (w // 3, 2 * w // 3): a[:, x - 2:x + 2] *= 0.86
    for y in (h // 4, h // 2, 3 * h // 4): a[y - 2:y + 2] *= 0.86
    lands = Image.new("L", (w, h), 0); e = ImageDraw.Draw(lands); [e.polygon(p, fill=255) for p in (L, Rr, M)]; return K.save(Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)), "map.jpg"), np.asarray(lands) > 0
def year_png(y):
    im = Image.new("RGB", (560, 680), "#f6f1e2"); d = ImageDraw.Draw(im); d.rectangle([0, 0, 560, 130], fill="#b5281f"); d.ellipse([130, 40, 170, 80], fill="#3a1410"); d.ellipse([390, 40, 430, 80], fill="#3a1410"); d.text((280, 270), str(y), font=K.font("AlfaSlabOne-Regular", 200), fill="#1c1a18", anchor="mm")
    for r in range(5):
        for c in range(7): d.rectangle([50 + c * 67, 420 + r * 48, 98 + c * 67, 456 + r * 48], outline="#8f8a7c", width=3)
    d.rectangle([0, 0, 559, 679], outline="#cfc6ac", width=6); return K.save(im, f"year{y}.jpg")
def s2():
    pl = pbr("plastered_wall", 2.2, tint="#d9d2b4", grime=0.3); wn = pbr("dark_wood", 1.1, rough=0.7, coat=0.3); trim = paint("#5a3d26", 0.35, 0.3, coat=0.4); X0, X1, Y1, HH = -1.75, 2.35, 4.6, 4.0
    K.ground("floor", X0, X1, -3.0, Y1, pbr("herringbone_parquet", 1.8, rough=0.7, coat=0.25)); K.ground("ceil", X0, X1, -3.0, Y1, pbr("beige_wall_001", 2.0), z=HH); wins = [(0.0, 1.25), (1.65, 2.9), (3.15, 4.3)]
    K.wall("left", (X0, -3.0), (X0, Y1), 0, HH, pl, [(a + 3.0, b + 3.0, 0.85, 3.05) for a, b in wins], -0.3); K.wall("right", (X1, Y1), (X1, -3.0), 0, HH, pl, [], -0.2); K.wall("back", (X0, Y1), (X1, Y1), 0, HH, pl); f = K.wall("front", (X0, -3.0), (X1, -3.0), 0, HH, pl); f.visible_camera = False
    for a, b in wins:
        K.sash((X0 - 0.02, (a + b) / 2, 1.95), b - a, 2.2, trim, rot=math.pi / 2, muntins=(1, 2)); [box("case", (X0 + 0.02, y, 1.95), (0.05, 0.10, 2.4), trim, bevel=0.008) for y in (a - 0.05, b + 0.05)]; box("sill", (X0 + 0.06, (a + b) / 2, 0.83), (0.18, b - a + 0.24, 0.05), trim, bevel=0.01); box("head", (X0 + 0.02, (a + b) / 2, 3.10), (0.06, b - a + 0.22, 0.12), trim, bevel=0.01)
        n = 15; [box("slat", (X0 + 0.10, (a + b) / 2, 3.0 - i * 0.045), (0.045, b - a - 0.06, 0.004), mat("slat", "#e9dfc3", 0.6), rot=(0, math.radians(38), 0)) for i in range(n)]
    box("wains", (0, Y1 - 0.015, 0.5), (X1 - X0, 0.03, 1.0), wn); box("wrail", (0, Y1 - 0.03, 1.02), (X1 - X0, 0.06, 0.06), trim, bevel=0.01); [box("wst", (X0 + 0.1 + i * 0.62, Y1 - 0.035, 0.5), (0.07, 0.03, 0.96), trim, bevel=0.006) for i in range(9)]; box("wr", (X1 - 0.015, 0.8, 0.5), (0.03, 7.6, 1.0), wn); box("crown", (0, Y1 - 0.05, HH - 0.08), (X1 - X0, 0.10, 0.16), trim, bevel=0.02)
    mp, land = map_png(); MW, MH, MZ, MX = 2.5, 2.8, 2.38, -0.22; K.quad("map", (MX, Y1 - 0.035, MZ), MW, MH, K.pic(mp, 0.75)); fr = pbr("dark_wood", 0.6, coat=0.4); [box("mf", (MX, Y1 - 0.03, MZ + s * (MH / 2 + 0.03)), (MW + 0.14, 0.05, 0.07), fr, bevel=0.01) for s in (-1, 1)]; [box("mf", (MX + s * (MW / 2 + 0.03), Y1 - 0.03, MZ), (0.07, 0.05, MH + 0.1), fr, bevel=0.01) for s in (-1, 1)]
    pin = mat("pin", "#d3150f", 0.15, coat=1.0, emit="#d3150f", estr=0.12); rs = random.Random(11); me = None; pins = []
    while len(pins) < 170:
        u, v = rs.random(), rs.random(); u = 0.3 + 0.35 * rs.random() if rs.random() < 0.72 else u
        if v > 0.86 and u < 0.54: continue
        if not land[min(1679, int((1 - v) * 1680)), min(1499, int(u * 1500))] or any((u - a) ** 2 + (v - b) ** 2 < 0.0006 for a, b in pins): continue
        pins.append((u, v)); c = V((MX + (u - 0.5) * MW, Y1 - 0.075 + rs.uniform(-0.008, 0.006), MZ + (v - 0.5) * MH)); o = None
        if me is None: bpy.ops.mesh.primitive_uv_sphere_add(radius=0.021, segments=20, ring_count=12); o = bpy.context.object; me = o.data; me.materials.append(pin); me.shade_smooth(); o.location = c
        else: o = bpy.data.objects.new("pin", me); K.sc.collection.objects.link(o); o.location = c
        tube("ndl", c, c + V((0.004, 0.04, -0.006)), 0.0028, K.STEEL(), n=6)
    # furniture: desk in the foreground, cabinet, coat stand, clock
    dw = pbr("dark_wood", 1.3, rough=0.8, coat=0.3, bright=1.25, tint="#c9b79a"); box("desk", (0.1, 1.40, 0.75), (2.5, 0.85, 0.05), dw, bevel=0.008); [box("ped", (x, 1.40, 0.365), (0.52, 0.76, 0.72), dw, bevel=0.01) for x in (-0.85, 1.05)]; box("mod", (0.1, 1.73, 0.45), (1.6, 0.03, 0.55), dw)
    ph("vintage_telephone_wall_clock", (2.27, 3.2, 1.35), -math.pi / 2, 1.0); ph("drawer_cabinet", (2.2, 3.9, 0), -math.pi / 2, 1.0) if False else None; ph("GothicCabinet_01", (2.0, 2.6, 0), -math.pi / 2, 0.95); ph("mantel_clock_01", (2.0, 2.6, 1.70), -math.pi / 2, 1.3)
    ph("vintage_stapler", (0.9, 0.8, 0.775), 0.6, 1.0) if False else None; ph("binder_notebook", (-0.45, 1.37, 0.775), 0.35, 1.0); ph("book_encyclopedia_set_01", (0.92, 1.60, 0.775), 0.15, 0.8); g = ph("magnifying_glass_01", (0.28, 1.16, 0.804), 0, 1.0); g.rotation_euler = (math.pi / 2, 0, -0.9)
    ph("office_notepads", (0.02, 1.52, 0.775), -0.25, 1.0, only="yellow_pad"); ph("office_notepads", (-0.78, 1.55, 0.775), 0.2, 1.0, only="a4_stack"); ph("office_notepads", (0.72, 1.18, 0.775), 0.35, 1.0, only="sticky_stack"); ph("stationery_supplies", (0.62, 1.52, 0.775), 0, 1.0, only="pencilcup")
    [ph("stationery_supplies", (x, y, 0.775 + dz), r, 1.0, only=o) for o, x, y, dz, r in (("pencil_new_a", 0.04, 1.50, 0.010, 0.7), ("pen_fancy", 0.48, 1.36, 0.0, -0.35), ("pencil_used", 0.60, 1.32, 0.0, 0.25))]
    for i in range(5): n = D.note(s=i); n.scale = (1.1,) * 3; n.location = (0.22 + 0.07 * i, 1.20 + 0.05 * (i % 2), 0.785 + 0.002 * i); n.rotation_euler = (0, 0, -0.5 + 0.4 * i)
    K.world("kloofendal_48d_partly_cloudy_puresky", 1.0, rot=20); K.sun(164, 33, 10.0, 0.6, "#ffeccb"); K.area((X0 - 0.4, 2.2, 2.0), (0.4, 3.0, 1.2), 2.2, 260, "#eaf2ff", 4.2); K.area((0.6, -2.6, 2.9), (0, 4, 1.6), 2.4, 260, "#fff1de"); K.sc.view_settings.exposure = 1.7; K.fog("air", (0, 0.8, HH / 2), (X1 - X0 - 0.03, 7.4, HH - 0.02), 0.028)
    # wall calendar + flying year sheets
    cal = V((1.42, Y1 - 0.05, 2.35)); box("calb", cal + V((0, 0.02, 0)), (0.52, 0.02, 0.62), fr, bevel=0.004); ys = list(range(1938, 1949)); sheets = []
    for i, y in enumerate(ys): o = K.sheet("yr", 0.46, 0.56, K.pic(year_png(y), 0.8, sss=0.25), lambda u, v, i=i: ((u - 0.5) * 0.46, 0.035 * math.sin(u * 3.4 + i) * (1 - v) * 1.6 + 0.03 * (1 - v) ** 2, (v - 0.5) * 0.56), 12, 12); o.visible_shadow = False; sheets.append(o)
    tall, short = Person("tall", -0.70, 3.45, 1.88, glow=0.16), Person("short", 0.55, 3.25, 1.60, glow=0.16); T0, T1 = 2.35, 4.95; rr = random.Random(5); dest = [(rr.uniform(-0.8, 0.9), rr.uniform(0.6, 2.0), rr.uniform(2.1, 3.0), rr.uniform(-2, 2), rr.uniform(-1.4, 1.4), rr.uniform(-1.6, 1.6)) for _ in ys]
    def pose(t):
        z = ease(2.3, 5.25, t)
        for i, o in enumerate(sheets):
            st = T0 + (T1 - T0) * i / (len(ys) - 1); k = max(0.0, (t - st) / 1.35); x, y, zz, a, b, c = dest[i]
            if i == len(ys) - 1: k = 0.0
            e = k * k * 0.4 + k * 0.6; o.location = V((cal.x + (x - cal.x) * e, cal.y - 0.012 * (len(ys) - i) * 0.12 + (y - cal.y) * e, cal.z + (zz - cal.z) * e + 0.55 * math.sin(min(1, k) * math.pi) + 0.06 * math.sin(k * 9 + i))); o.rotation_euler = (a * k * 0.55, b * k * 0.5, c * k * 0.45); o.hide_render = k > 1.25
        K.camera((0.45, -0.95 + 0.25 * z, 1.75), (0.08, 4.0, 1.42), 60, 5.6, 4.35 - 0.25 * z)
        tall.pose(mood="worry", look=[0.7, -0.5], bob=br(t), l=[-15, 41], r=[27 + 1.2 * math.sin(t * 5), 78 + 1.5 * math.sin(t * 4)], er="up", rh="point", blink=blink(t)); short.pose(mood="scared", look=[-0.5, -0.6], bob=br(t, 0.4, 0.6), l=[-19, 74], r=[19, 74], el="up", er="up", lh="open", rh="open", sweat=True, blink=False)
    return pose

# ---------------------------------------------------------------- kitchen after the fire: agents burst in (S9), "nobody ever lost more than a dollar" (S10)
def teacup():
    """cup of tea on a saucer; origin under the saucer"""
    ch = mat("china", "#f3efe4", 0.15, coat=0.8); bl = mat("chinab", "#2f5f8f", 0.2, coat=0.8); revolve("sauc", [(0, 0), (0, 0.035), (0.006, 0.06), (0.012, 0.072), (0.010, 0.072), (0.005, 0.04), (0.004, 0)], ch, n=40, axis="z"); revolve("cup", [(0.008, 0), (0.008, 0.022), (0.014, 0.028), (0.035, 0.040), (0.066, 0.046), (0.066, 0.0435), (0.036, 0.037), (0.016, 0.02), (0.014, 0)], ch, n=40, axis="z"); revolve("rim", [(0.060, 0.0455), (0.062, 0.0465), (0.066, 0.0468), (0.066, 0.0455)], bl, n=40, axis="z"); revolve("tea", [(0.056, 0), (0.056, 0.0425)], mat("tea", "#6b2f10", 0.05, coat=1.0), n=32, axis="z")
    pts = [V((0.043 + 0.026 * math.sin(a), 0, 0.040 + 0.018 * math.cos(a))) for a in [math.pi * i / 8 for i in range(9)]]; [tube("hd", pts[i], pts[i + 1], 0.0035, ch, n=8) for i in range(8)]
def after_room():
    dr = kitchen(after=True); fixtures(after=True); so = K.pic(soot_png(), 0.95, alpha=True); q = K.quad("soot", (-1.342, 1.75, 2.35), 1.9, 1.0, so, rot=(0, 0, math.pi / 2)); K.quad("soot", (-1.30, 2.55, 1.55), 1.0, 1.9, so, rot=(0, 0, math.pi / 2)); K.quad("sootb", (-0.95, 3.385, 1.75), 1.1, 2.0, so); K.quad("sootc", (-0.75, 1.9, 2.69), 1.7, 1.9, so, rot=(math.pi / 2, 0, 0.4)); K.quad("sootf", (-0.55, 1.6, 0.004), 1.5, 1.3, so, rot=(-math.pi / 2, 0, 0.3))
    ct, wh = D.pushcart(); ct.scale = (0.80,) * 3; ct.location = (-0.80, 1.78, 0); ct.rotation_euler = (0, 0, math.radians(-80)); ph("wooden_bucket_01", (1.32, 1.35, 0), 0.4, size=0.3)
    K.fog("air", (0.2, 1.2, 1.35), (3.08, 4.3, 2.68), 0.008); cp = K.group(teacup, name="cup"); cp.scale = (1.35,) * 3
    return dr, cp, Person("old", -0.10, 1.80, 1.55, glow=0.16), Person("tall", 0.80, 3.06, 1.88, glow=0.16), Person("short", 1.17, 2.74, 1.60, glow=0.16)
def _old_tea(old, cp, t, **s):
    h = V((-0.42, 1.70, 0.98 + 0.01 * math.sin(t * 2.2))); cp.location = h + V((0.0, -0.03, 0.02)); cp.rotation_euler = (0, 0, 2.6); old.pose(bob=br(t), l=old.hand(h + V((0.05, 0, 0.0))), lh="open", blink=blink(t, 0.5), **s)
def s9():
    dr, cp, old, tall, short = after_room()
    def pose(t):
        z = ease(23.95, 27.05, t); K.camera((0.40 - 0.10 * z, -0.72 + 0.30 * z, 1.55), (0.10, 2.2, 1.10), 37, 5.6, 2.7 - 0.3 * z); k = t - 24.12; a = 0 if k < 0 else 1.86 * (1 - math.exp(-k * 11)) + 0.12 * math.sin(k * 16) * math.exp(-k * 5); dr.rotation_euler = (0, 0, -min(1.95, a)); bpy.context.view_layer.update(); q = 1 - ease(24.15, 24.55, t); see = t > 25.0
        tall.at(0.80, 3.06 + 1.1 * q).pose(mood="angry" if not see else "o", look=[-0.6, 0.45], bob=br(t * 3, 0.6), l=[-15, 58 if see else 72], r=[15, 58 if see else 72], el="down" if see else "up", er="down" if see else "up", lh="open", rh="open", blink=blink(t))
        short.at(1.17, 2.74 + 1.2 * q).pose(mood="angry" if not see else "worry", look=[-0.8, 0.2], bob=br(t * 3, 0.6, 0.6), l=[-16, 62], r=[16, 62], lh="fist", rh="fist", blink=blink(t, 0.9)); _old_tea(old, cp, t, mood="smile" if t < 24.6 else "grin", look=[0.55 if t < 25.4 else 0.1, -0.1], r=[17, 70 + 2.0 * math.sin(t * 9)] if see else [14, 42], er="down", rh="open" if see else "relaxed")
    return pose
def s10():
    dr, cp, old, tall, short = after_room(); dr.rotation_euler = (0, 0, -1.88)
    def pose(t):
        z = ease(27.05, 30.1, t); K.camera((0.30 - 0.08 * z, -0.12 + 0.10 * z, 1.42), (0.26, 2.2, 1.10), 41, 5.6, 2.0); bpy.context.view_layer.update(); k = ease(27.5, 27.8, t) * (1 - ease(28.7, 28.95, t)); f = ease(28.95, 29.25, t)
        _old_tea(old, cp, t, mood="smile" if f < 0.5 else "grin", look=[0.1, 0], talk=False, lean=-2 * k, r=[15 + 7 * k + 4 * f, 42 + 20 * k + 38 * f], er="down" if f < 0.3 else "up", rh="open" if f < 0.4 else "point")
        g = t > 28.3; tall.pose(mood="worry" if g else "flat", look=[0.9, 0.65] if g else [-0.5, 0.5], bob=br(t, 0.4), l=[-13, 41], r=[13, 41], blink=blink(t)); short.pose(mood="worry" if g else "flat", look=[-0.9, -0.75] if g else [-0.8, 0.2], bob=br(t, 0.4, 0.6), l=[-13, 41], r=[13, 41], blink=blink(t, 0.9))
    return pose
