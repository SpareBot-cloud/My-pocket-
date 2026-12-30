# Shots E and F of the mountain rack-railway Short: Eduard Locher's workshop, 1880s. A working bench model (toothed bar + brass cogwheel) stands with
# its teeth up like an ordinary mountain railway; in F the whole model is tipped on its side, so the teeth point sideways. Used by pilatusshots.py.
# x right, y away from the camera, z up, metres. The 2D engineer stands behind the bench: everything tagged near = -1 is rendered again as a front layer.
import os, math, random
import bpy, bmesh
import numpy as np
from mathutils import Matrix, Vector
import jetscene as JS, pilatus as P
from jet import V, mat, box, tube, revolve, lin, finish

BT = 0.92                                                  # bench top height
PIV = V((0.06, 0.74, BT + 0.285))                          # the bar of the model turns about this line (along x)
M_ = P.MOD; Y_GEAR = 0.030 + P.R_P                         # bar centre line -> gear axis: teeth pitch line 30 mm out

def near(*os_):
    for o in os_: o["near"] = -1
    return os_
def gltf(name, loc, rot=0.0, s=1.0, pick=None, fg=False, tilt=(0, 0)):
    b = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=os.path.join(JS.PH, name, name + ".gltf")); new = [o for o in bpy.data.objects if o not in b]; top = [o for o in new if o.parent is None]
    e = bpy.data.objects.new(name, None); bpy.context.scene.collection.objects.link(e)
    for o in top: o.parent = e
    e.location = loc; e.rotation_euler = (*tilt, rot); e.scale = (s,) * 3
    if pick is not None:
        for i, o in enumerate(sorted((o for o in new if o.type == "MESH"), key=lambda o: o.name)): o.hide_render = i not in pick
    if fg: near(*[o for o in new if o.type == "MESH"])
    return e

def drawing_png(path="/tmp/pil_drawing.png"):
    """ink on cream paper: the mountain line at 48 % and a cogwheel over a toothed bar"""
    from PIL import Image, ImageDraw, ImageFont, ImageFilter
    W, H = 1500, 1080; im = Image.new("RGB", (W, H), (232, 219, 188)); d = ImageDraw.Draw(im); ink = (30, 25, 24); red = (150, 52, 38); r = random.Random(3)
    for _ in range(900): x, y = r.randrange(W), r.randrange(H); q = r.uniform(3, 46); d.ellipse([x - q, y - q, x + q, y + q], fill=tuple(c + r.randint(-5, 5) for c in (230, 216, 184)))
    im = im.filter(ImageFilter.GaussianBlur(9)); d = ImageDraw.Draw(im); d.rectangle([40, 40, W - 40, H - 40], outline=ink, width=6); d.rectangle([52, 52, W - 52, H - 52], outline=ink, width=1)
    f = lambda s: ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf", s)
    x0, y0, L = 130, 900, 720; d.line([(x0, y0), (x0 + L, y0)], fill=ink, width=8); d.line([(x0 + L, y0), (x0 + L, y0 - .48 * L)], fill=ink, width=8); d.line([(x0, y0), (x0 + L, y0 - .48 * L)], fill=red, width=14)
    ridge = [(x0 + L * t, y0 - .48 * L * t - 40 - 130 * abs(math.sin(t * 7.0)) * (0.4 + t) - 30 * math.sin(t * 31)) for t in np.linspace(0, 1.0, 60)]; d.line(ridge, fill=ink, width=6)
    for i in range(3, 58, 2): d.line([ridge[i], (ridge[i][0] - 26, ridge[i][1] + 62)], fill=(110, 98, 84), width=2)
    d.text((x0 + 330, y0 - 112), "48 %", font=f(92), fill=red); d.text((100, 92), "PILATUS", font=f(84), fill=ink)
    cx, cy, R, n = 1160, 420, 215, 20; pts = []
    for k in range(n):
        for a, rr in ((-.30, .88), (-.16, 1.06), (.16, 1.06), (.30, .88)): t = 2 * math.pi * (k + a) / n; pts.append((cx + R * rr * math.cos(t), cy + R * rr * math.sin(t)))
    d.line(pts + [pts[0]], fill=ink, width=8)
    for q in (.72, .22, .10): d.ellipse([cx - R * q, cy - R * q, cx + R * q, cy + R * q], outline=ink, width=6)
    for k in range(6): t = math.pi * k / 3; d.ellipse([cx + R * .48 * math.cos(t) - 34, cy + R * .48 * math.sin(t) - 34, cx + R * .48 * math.cos(t) + 34, cy + R * .48 * math.sin(t) + 34], outline=ink, width=6)
    d.line([(cx - 270, cy), (cx + 270, cy)], fill=(120, 108, 92), width=1); d.line([(cx, cy - 270), (cx, cy + 270)], fill=(120, 108, 92), width=1); y = cy + R * 1.0; x = cx - 290
    while x < cx + 280: d.line([(x, y + 26), (x + 14, y), (x + 34, y), (x + 48, y + 26), (x + 68, y + 26)], fill=ink, width=8); x += 68
    d.line([(cx - 290, y + 66), (cx + 290, y + 66)], fill=ink, width=8); im.save(path); return path

def bench_model():
    """returns the empty that carries bar + bracket + gear; rotation x = 0: teeth up, -90 deg: teeth sideways, gear lying flat behind the bar"""
    wood = JS.tex_mat("wk_oak", "dark_wood", scale=0.7, tint="#d9bd96", box_map=True); ir = P.UNDER(); e = bpy.data.objects.new("bm_piv", None); bpy.context.scene.collection.objects.link(e); e.location = PIV; parts = []
    n = 5; L = n * P.PITCH; HA, HD = P.HA, P.HD; t = math.tan(P.PA); q = P.PITCH / 4; pl = 0.030; top = []; x = -L
    # toothed bar: teeth up in the local frame (local y -> up); gear centre above a gap at x = 0
    k = -n
    while k < n:
        c = (k + 0.5) * P.PITCH; hw = q - P.BACKLASH / 2; top += [(c - hw - HD * t, pl - HD), (c - hw + HA * t, pl + HA), (c + hw - HA * t, pl + HA), (c + hw + HD * t, pl - HD)]; k += 1
    prof = [(-L, -0.034)] + [(L, -0.034), (L, pl - HD)] + top[::-1] + [(-L, pl - HD)]; F = P.frame3((0, 0, 0), (1, 0, 0), (0, 0, 1), (0, -1, 0))
    parts.append(P.panel("bm_bar", prof, [], P.RACKM(), 0.044, F, bevel=0.0018))
    g = bpy.data.objects.new("bm_gear", None); bpy.context.scene.collection.objects.link(g); g.parent = e; g.location = (0, 0, Y_GEAR); g["r"] = P.R_P
    holes = [[(0.118 * math.cos(2 * math.pi * k / 6) + 0.026 * math.cos(a * math.pi / 10), 0.118 * math.sin(2 * math.pi * k / 6) + 0.026 * math.sin(a * math.pi / 10)) for a in range(20)] for k in range(6)]
    rim = P.GEARM(); gp = [P.panel("bm_teeth", P.gear_outline(), holes, rim, 0.050, F, bevel=0.0018)]
    for nm, prof2 in (("bm_hub", [(-0.026, 0.0005), (-0.052, 0.020), (-0.056, 0.030), (-0.050, 0.060), (-0.024, 0.066)]), ("bm_rim", [(-0.024, 0.176), (-0.033, 0.172), (-0.033, 0.156), (-0.024, 0.152)])): gp.append(revolve(nm, prof2, rim, n=64, axis="y", close=False, crease=30.0))
    for o in gp: o.parent = g; parts.append(o)
    # iron bracket behind: joins bar and shaft, with a bearing boss
    h = Y_GEAR; br = [P.panel("bm_brk", P.fillet([(-0.11, -0.03), (0.11, -0.03), (0.055, h + 0.055), (-0.055, h + 0.055)], [.012, .012, .05, .05]), [], ir, 0.014, P.frame3((0, 0.052, 0), (1, 0, 0), (0, 0, 1), (0, -1, 0)), bevel=0.002), tube("bm_shaft", (0, 0.07, h), (0, -0.030, h), 0.022, P.DISCM(), n=20), revolve("bm_boss", [(0.045, 0.024), (0.045, 0.040), (0.088, 0.036), (0.088, 0.0005)], ir, n=32, axis="y", c=(0, 0, h), crease=30.0)]
    br.append(box("bm_foot", (0, 0.034, -0.012), (0.20, 0.026, 0.036), ir, bevel=0.003)); bm = bmesh.new(); [P.cyl(bm, (sx * 0.075, 0.062, -0.008), 0.010, 0.016, 6, "Y") for sx in (-1, 1)]; br.append(finish("bm_b", bm, [P.GREYF()], crease=30.0))
    pins = [tube("bm_pin", (sx * (L - 0.002), 0, 0), (sx * (L + 0.085), 0, 0), 0.013, P.DISCM(), n=18) for sx in (-1, 1)]
    for sx in (-1, 1): pins.append(revolve("bm_knob", [(0, 0.0005), (0, 0.022), (0.012, 0.030), (0.034, 0.030), (0.046, 0.022), (0.048, 0.0005)], P.GEARM(), n=28, axis="x", c=(sx * (L + 0.085) - (0.048 if sx < 0 else 0), 0, 0), crease=30.0))
    for o in br + pins: parts.append(o)
    for o in br + pins + parts[:1]: o.parent = e
    # oak stand: base board and two posts with half-round heads
    st = [box("bm_base", (PIV.x, PIV.y, BT + 0.021), (2 * L + 0.24, 0.30, 0.042), wood, bevel=0.007)]
    for sx in (-1, 1): st.append(P.panel("bm_post", P.fillet([(-0.055, 0.04), (0.055, 0.04), (0.042, 0.33), (-0.042, 0.33)], [.004, .004, .036, .036]), [], wood, 0.044, P.frame3((PIV.x + sx * (L + 0.036), PIV.y, BT), (0, 1, 0), (0, 0, 1), (sx, 0, 0)), bevel=0.004))
    near(*[o for o in parts if o.type == "MESH"], *st); e["gear"] = g.name; return e, g

def room(sky_az=0.0, sky=1.5):
    """plastered room with oak panelling, a tall window onto the Alps, shelf, drawings, bench"""
    floor = JS.tex_mat("wk_floor", "old_wooden_floor_01", scale=2.0, tint="#c7b299"); wall = JS.tex_mat("wk_wall", "plastered_wall_04", scale=2.6, tint="#cdbd9c", box_map=True); oak = JS.tex_mat("wk_oak", "dark_wood", scale=0.7, tint="#d9bd96", box_map=True); dk = JS.tex_mat("wk_dark", "dark_wood", scale=0.9, tint="#8c745a", box_map=True); btop = JS.tex_mat("wk_top", "wood_table_worn", scale=1.5, tint="#d8c3a4", box_map=True); brass = P.GEARM()
    JS.world("alps_field", rot=sky_az, strength=sky); Y = 3.3; H = 3.3; wx, wz, ww, wh = -0.78, 1.86, 1.16, 1.62          # window centre and size
    box("fl", (0, 0.6, -0.05), (8, 8, 0.1), floor); box("ce", (0, 0.6, H + 0.05), (8, 8, 0.1), wall)
    for c, s in (((wx - ww / 2 - 1.8, Y + .12, H / 2), (3.6, .24, H)), ((wx + ww / 2 + 2.4, Y + .12, H / 2), (4.8, .24, H)), ((wx, Y + .12, (wz - wh / 2) / 2), (ww, .24, wz - wh / 2)), ((wx, Y + .12, (wz + wh / 2 + H) / 2), (ww, .24, H - wz - wh / 2))): box("bw", c, s, wall)
    for sx in (-1, 1): box("sw", (sx * 2.9, 0.6, H / 2), (0.2, 8, H), wall)
    box("back", (0, -3.4, H / 2), (8, 0.2, H), wall)
    for x in np.arange(-2.8, 2.9, 0.56):                                                              # panelling below the sill
        if abs(x - wx) < 9: box("pan", (x, Y - .012, 0.50), (0.50, 0.022, 0.80), oak, bevel=0.008); box("pst", (x + .28, Y - .02, 0.50), (0.07, 0.036, 0.98), oak, bevel=0.006)
    box("rail", (0, Y - .03, 1.0), (5.8, 0.06, 0.06), oak, bevel=0.012); box("skirt", (0, Y - .025, 0.07), (5.8, 0.05, 0.14), oak, bevel=0.01)
    for k in range(3): box("beam", (-1.8 + 1.8 * k, 0.6, H - .09), (0.18, 7.8, 0.2), dk, bevel=0.015)
    wf = lambda n, c, s: box(n, c, s, dk, bevel=0.008)
    for sx in (-1, 1): wf("wj", (wx + sx * (ww / 2 - .03), Y + .06, wz), (.07, .12, wh)); wf("wc", (wx + sx * (ww / 2 + .05), Y - .012, wz), (.11, .035, wh + .2))
    for sz in (-1, 1): wf("wr", (wx, Y + .06, wz + sz * (wh / 2 - .03)), (ww, .12, .07)); wf("wh", (wx, Y - .012, wz + sz * (wh / 2 + .05)), (ww + .24, .04, .11))
    wf("wm", (wx, Y + .07, wz), (.055, .07, wh)); [wf("wb", (wx, Y + .07, wz + z), (ww, .045, .032)) for z in (-.27, .27)]; box("sill", (wx, Y - .06, wz - wh / 2 - .02), (ww + .3, .2, .045), oak, bevel=0.01)
    # drawing pinned on the wall, shelf with books, clock
    m = bpy.data.materials.new("paper"); m.use_nodes = True; nt = m.node_tree; im = nt.nodes.new("ShaderNodeTexImage"); im.image = bpy.data.images.load(drawing_png()); b = nt.nodes["Principled BSDF"]; nt.links.new(im.outputs[0], b.inputs["Base Color"]); b.inputs["Roughness"].default_value = 0.8
    s = JS.sheet("plan", 1.25, 0.90, m, curl=0.010); s.location = (0.78, Y - .022, 1.98); s.rotation_euler = (math.radians(90), 0, math.radians(0)); [revolve("pin", [(0, .0005), (0, .009), (-.006, .011), (-.012, .008), (-.014, .0005)], brass, n=14, axis="y", c=(0.78 + sx * .59, Y - .034, 1.98 + sz * .42)) for sx in (-1, 1) for sz in (-1, 1)]
    box("shelf", (0.95, Y - .13, 2.68), (1.7, 0.24, 0.036), oak, bevel=0.006); [P.panel("brk", [(0, 0), (.2, 0), (0, -.2)], [], dk, .03, P.frame3((x, Y - .01, 2.66), (0, -1, 0), (0, 0, 1), (1, 0, 0)), bevel=.003) for x in (0.3, 1.6)]
    gltf("book_encyclopedia_set_01", (0.55, Y - .13, 2.70)); gltf("mantel_clock_01", (1.25, Y - .13, 2.70)); gltf("wooden_bookshelf_worn", (2.35, 2.95, 0), 0.0)
    # bench
    near(box("btop", (0.1, 0.92, BT - .04), (2.9, 0.86, 0.08), btop, bevel=0.010)); near(box("apron", (0.1, 0.55, BT - .15), (2.7, 0.04, 0.14), oak, bevel=0.005)); near(box("apron2", (0.1, 1.29, BT - .15), (2.7, 0.04, 0.14), oak))
    for sx in (-1, 1):
        for y in (0.60, 1.25): near(box("leg", (0.1 + sx * 1.32, y, (BT - .08) / 2), (0.11, 0.11, BT - .08), oak, bevel=0.008))
    near(box("lsh", (0.1, 0.92, 0.26), (2.6, 0.7, 0.035), oak, bevel=0.005))

def lights(sun=(-0.35, 1.0, 0.62), e_sun=3.4):
    d = V(sun).normalized(); JS.sun_light(d, energy=e_sun, angle=0.02, color=(1.0, 0.90, 0.74)); sc = bpy.context.scene
    def area(nm, loc, tgt, e, size, col, gl=False): l = bpy.data.lights.new(nm, "AREA"); l.energy = e; l.size = size; l.color = col; o = bpy.data.objects.new(nm, l); sc.collection.objects.link(o); o.location = loc; o.rotation_euler = (V(tgt) - V(loc)).to_track_quat("-Z", "Y").to_euler(); o.visible_camera = False; o.visible_glossy = gl
    area("win", (-0.78, 3.15, 1.95), (-0.2, 0.9, 1.0), 130, 1.1, (0.80, 0.89, 1.0)); area("key", (-1.7, -1.4, 2.6), (0.1, 0.9, 1.2), 185, 1.2, (1.0, 0.90, 0.76), True); area("rim", (1.9, 2.2, 2.4), (0.1, 0.9, 1.25), 60, 0.6, (1.0, 0.72, 0.42), True); area("fill", (1.6, -2.4, 1.8), (0.2, 1.4, 1.2), 60, 2.2, (0.86, 0.90, 1.0))

def bench_props():
    V_ = gltf("bench_vice_01", (-1.02, 0.80, BT), math.radians(20), 1.0, fg=True); L_ = gltf("vintage_oil_lamp", (1.12, 1.12, BT), 0.4, 1.0, fg=True); gltf("cross_pein_hammer", (0.92, 0.70, BT + .004), math.radians(35), 1.0, fg=True); gltf("small_oil_can_01", (-0.72, 1.12, BT), 1.0, 1.0, fg=True); gltf("magnifying_glass_01", (0.72, 1.16, BT + .004), 0.6, 1.0, fg=True); gltf("wooden_crate_01", (-0.7, 0.92, 0.28), 0.1, 0.8, fg=True)
    p = bpy.data.lights.new("flame", "POINT"); p.energy = 5; p.color = (1.0, 0.62, 0.28); p.shadow_soft_size = .02; o = bpy.data.objects.new("flame", p); bpy.context.scene.collection.objects.link(o); o.location = (1.12, 1.12, BT + .30)
