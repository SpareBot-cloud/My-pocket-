# Props and places of the invisible airport Short (style V1.2), on top of dolkit.py: own cartoon $100 notes, money bags, briefcases, city views, real 3D grass that waves in the wind,
# tree cards, shiny tables, gold badge, windsock, falling things worked out by Blender's own physics. Metres, z up, cameras look roughly toward +y.
import os, sys, json, math, random, glob
import bpy, bmesh
import numpy as np
from mathutils import Vector, Matrix, Euler
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import dolkit as K, jet as J
from dolkit import V, box, tube, revolve, mat, lin, ease, paint, pbr, ph, Person, quad, sheet, sign, font, fit
from PIL import Image, ImageDraw, ImageFilter
K.COMP = ("src/indexAir.ts", "AirCards", "airport/cards.json"); K.GEN = os.path.expanduser("~/.cache/air"); K.CARDDIR = K.GEN + "/cards"; K.FONTS = os.path.expanduser("~/.cache/dol/fonts"); K.CSCALE = 1.5
P = K.GEN + "/pics/"; TREES = K.GEN + "/trees"; os.makedirs(P, exist_ok=True)
br = lambda t, a=0.45, hz=0.45, p=0.0: a * math.sin(t * 2 * math.pi * hz + p)
blink = lambda t, o=0.0: (t + o) % 2.7 < 0.1
lerp = lambda a, b, k: a + (b - a) * k
INTER = "/usr/share/fonts/opentype/inter/Inter-Black.otf"
def smoothnoise(shape, cells, seed=0):
    rs = np.random.RandomState(seed); h, w = shape; return np.asarray(Image.fromarray((rs.rand(*cells) * 255).astype(np.uint8)).resize((w, h), Image.BICUBIC), np.float32) / 255
# ---------------------------------------------------------------- money
def note_png():
    """own cartoon note: green frame, rosette and a big dollar sign, no portrait, no real bill copied"""
    f = P + "note100.png"
    if os.path.exists(f): return f
    w, h = 1120, 480; im = Image.new("RGB", (w, h), "#dfe6c8"); d = ImageDraw.Draw(im); g, g2 = "#2f6b3f", "#8fb187"
    for i in range(0, 46): a = i * math.pi / 23; d.ellipse([w / 2 + 62 * math.cos(a) - 118, h / 2 + 52 * math.sin(a) - 118, w / 2 + 62 * math.cos(a) + 118, h / 2 + 52 * math.sin(a) + 118], outline=g2, width=2)
    for y in range(40, h - 30, 11): d.line([(44 + q * 8, y + 5 * math.sin(q * 0.35 + y * 0.03)) for q in range(38)], fill="#b7cba6", width=2); d.line([(w - 348 + q * 8, y + 5 * math.sin(q * 0.35 + y * 0.03)) for q in range(38)], fill="#b7cba6", width=2)
    d.rectangle([14, 14, w - 15, h - 15], outline=g, width=14); d.rectangle([36, 36, w - 37, h - 37], outline=g, width=4); d.ellipse([w / 2 - 128, h / 2 - 150, w / 2 + 128, h / 2 + 150], fill="#eef2dc", outline=g, width=9); d.text((w / 2, h / 2), "$", font=font("AlfaSlabOne-Regular", 250), fill=g, anchor="mm")
    for x in (190, w - 190): d.text((x, h / 2), "100", font=font("AlfaSlabOne-Regular", 130), fill=g, anchor="mm")
    for x, y in ((92, 74), (w - 92, 74), (92, h - 74), (w - 92, h - 74)): d.rounded_rectangle([x - 50, y - 32, x + 50, y + 32], 10, fill="#dfe6c8"); d.text((x, y), "100", font=font("AlfaSlabOne-Regular", 48), fill=g, anchor="mm")
    im.save(f); return f
def edge_png():
    """cut edge of a wad: fine paper lines"""
    f = P + "wadedge.png"
    if not os.path.exists(f): rs = np.random.RandomState(2); a = np.repeat((rs.rand(96, 1) * 0.35 + 0.65), 256, 1) * (0.94 + 0.06 * rs.rand(96, 256)); Image.fromarray((a[..., None] * np.array([222, 228, 200])).clip(0, 255).astype(np.uint8)).save(f)
    return f
BW, BH, BT = 0.180, 0.077, 0.026
def wad(band="#d9a23c", thick=BT, name="wad"):
    """one thick bundle of $100 notes with a paper band, lies flat, origin at the bottom centre: one object, so copies are cheap"""
    top, side = K.pic(note_png(), 0.75), K.pic(edge_png(), 0.9); bm_ = []
    o = box("w", (0, 0, thick / 2), (BW, BH, thick), side); me = o.data; uv = me.uv_layers.get("UVMap") or me.uv_layers.new(name="UVMap")
    me.materials.append(top)
    for p in me.polygons:
        up = abs(p.normal.z) > 0.9; p.material_index = 1 if up else 0; ax = (0, 1) if up else ((0, 2) if abs(p.normal.y) > 0.9 else (1, 2)); S = {0: BW, 1: BH, 2: thick}
        for li in p.loop_indices: c = o.matrix_world @ me.vertices[me.loops[li].vertex_index].co; q = (c.x + BW / 2, c.y + BH / 2, c.z); uv.data[li].uv = (q[ax[0]] / S[ax[0]], q[ax[1]] / S[ax[1]])
    b = box("b", (0, 0, thick / 2), (0.034, BH + 0.0024, thick + 0.0024), mat("strap" + band, band, 0.7), bevel=0.0008); bm_ = [o, b]; j = K.join(bm_, name); return j
def copies(src, places, parent=None):
    """linked copies of one object: [(loc, rot z or euler, scale)]; the source itself is hidden away"""
    out = []
    for loc, rot, sc_ in places:
        q = src.copy(); K.sc.collection.objects.link(q); q.hide_render = False; q.location = loc; q.rotation_euler = rot if isinstance(rot, (tuple, list, Euler)) else (0, 0, rot); q.scale = (sc_,) * 3 if not isinstance(sc_, (tuple, list)) else sc_
        if parent: q.parent = parent
        out.append(q)
    src.hide_render = True; return out
def stacks(src, x0, y0, nx, ny, nz, z=0.0, s=1.0, seed=0, gap=1.05, yaw=0.0, rough=0.25, parent=None):
    """a block of neatly piled bundles, upper layers a bit uneven"""
    rs = random.Random(seed); pl = []; c, sn = math.cos(yaw), math.sin(yaw)
    for i in range(nx):
        for j in range(ny):
            top = nz - (rs.randint(0, max(1, int(nz * rough))) if rough else 0)
            for k in range(top): x, y = i * BW * gap * s + rs.uniform(-.004, .004) * s, j * BH * gap * s + rs.uniform(-.003, .003) * s; pl.append(((x0 + x * c - y * sn, y0 + x * sn + y * c, z + k * BT * 1.01 * s), yaw + rs.uniform(-.03, .03), s))
    return copies(src, pl, parent)
def money_bag(r=0.30, seed=0, name="bag"):
    """canvas money sack, tied at the neck, big black dollar sign on the front (-y)"""
    m = pbr("hessian_230", 0.35, tint="#ecdcb8", sat=0.55, local=True, bright=1.75, nstr=0.7); rs = np.random.RandomState(seed); ph_ = rs.rand(6) * 6.28; H = r * 1.72
    def R(a, t):                                                                                  # a = angle, t = 0 bottom .. 1 neck
        prof = np.interp(t, [0, 0.04, 0.14, 0.34, 0.56, 0.76, 0.90, 1.0], [0.0, 0.66, 0.90, 1.0, 0.94, 0.70, 0.40, 0.21]); return r * prof * (1 + 0.035 * math.sin(3 * a + ph_[0] + 2 * t) + 0.02 * math.sin(5 * a + ph_[1] - 3 * t) + 0.05 * max(0, t - 0.6) * math.sin(11 * a + ph_[2]) * 2.2)
    pt = lambda a, t: V((R(a, t) * math.cos(a), R(a, t) * 0.86 * math.sin(a), H * (t if t > 0.02 else 0.0)))
    n = 72; rings = [[pt(2 * math.pi * j / n, t) for j in range(n)] for t in [0.0, 0.01, 0.03, 0.06, 0.1, 0.15, 0.2, 0.28, 0.36, 0.44, 0.52, 0.6, 0.68, 0.75, 0.81, 0.86, 0.9, 0.94, 0.97, 1.0]]
    for t, k in ((0.03, 1.15), (0.07, 1.75), (0.12, 2.35), (0.15, 2.5)): rings.append([V((r * 0.21 * k * math.cos(2 * math.pi * j / n) * (1 + 0.10 * math.sin(9 * 2 * math.pi * j / n + seed)), r * 0.19 * k * math.sin(2 * math.pi * j / n) * (1 + 0.10 * math.sin(7 * 2 * math.pi * j / n)), H * (1 + t) + 0.01 * math.sin(5 * 2 * math.pi * j / n))) for j in range(n)])
    def mk():
        J.loft("sack", rings, [m], caps=(True, True), crease=70); rope = mat("rope", "#8a5a2c", 0.9)
        for k in (-0.012, 0.0, 0.012): revolve("tie", [(H * 0.995 + k * r * 3.4 - 0.006, r * 0.225), (H * 0.995 + k * r * 3.4, r * 0.250), (H * 0.995 + k * r * 3.4 + 0.006, r * 0.225)], rope, n=28, axis="z")
        f = P + "dollar.png"
        if not os.path.exists(f):
            im = Image.new("RGBA", (512, 512), (0, 0, 0, 0)); ImageDraw.Draw(im).text((256, 256), "$", font=font("AlfaSlabOne-Regular", 440), fill=(26, 22, 20, 255), anchor="mm"); a = np.asarray(im).copy(); n_ = smoothnoise((512, 512), (90, 90), 3); a[..., 3] = (a[..., 3] * np.clip(1.5 - 1.1 * n_, 0.55, 1)).astype(np.uint8); Image.fromarray(a).save(f)
        def dec(u, v): a = -math.pi / 2 + (u - 0.5) * 1.35; t = 0.12 + 0.58 * v; p = pt(a, t); return (p.x * 1.012, p.y * 1.012 - 0.002, p.z)
        sheet("dol", 1, 1, K.pic(f, 0.85, alpha=True), dec, 20, 16)
    return K.group(mk, name=name)
def mirrorback(m):
    """printed both sides: from behind the picture is turned round, so its words still read the right way"""
    nt = m.node_tree; uv = nt.nodes.new("ShaderNodeUVMap"); s = nt.nodes.new("ShaderNodeSeparateXYZ"); c = nt.nodes.new("ShaderNodeCombineXYZ"); g = nt.nodes.new("ShaderNodeNewGeometry"); a = nt.nodes.new("ShaderNodeMath"); a.operation = "SUBTRACT"; b = nt.nodes.new("ShaderNodeMath"); b.operation = "ABSOLUTE"; nt.links.new(uv.outputs[0], s.inputs[0]); nt.links.new(g.outputs["Backfacing"], a.inputs[0]); nt.links.new(s.outputs[0], a.inputs[1]); nt.links.new(a.outputs[0], b.inputs[0]); nt.links.new(b.outputs[0], c.inputs[0]); nt.links.new(s.outputs[1], c.inputs[1])
    for t in [q for q in nt.nodes if q.type == "TEX_IMAGE"]: nt.links.new(c.outputs[0], t.inputs[0])
    return m
def twoside(m, col="#f4f1e6"):
    """a printed page: the picture on the front, plain paper on the back"""
    nt = m.node_tree; b = nt.nodes["Principled BSDF"]; src = b.inputs["Base Color"].links[0].from_socket; g = nt.nodes.new("ShaderNodeNewGeometry"); x = nt.nodes.new("ShaderNodeMix"); x.data_type = "RGBA"; x.inputs[7].default_value = lin(col); nt.links.new(g.outputs["Backfacing"], x.inputs[0]); nt.links.new(src, x.inputs[6]); nt.links.new(x.outputs[2], b.inputs["Base Color"]); [nt.links.new(x.outputs[2], q.inputs[0]) for q in nt.nodes if q.type == "BSDF_TRANSLUCENT"]; return m
# ---------------------------------------------------------------- cases, boxes, badge
def briefcase(color="#101114", trim="#c9a24a", text=None, w=0.46, h=0.33, d=0.11, name="case"):
    """hard briefcase, origin at the handle (top middle), faces -y"""
    def mk():
        m = mat("case" + color, color, 0.16, coat=1.0, metal=0.9 if text else 0.0); t = mat("trim" + trim, trim, 0.22, metal=1.0); z = -h / 2 - 0.045; box("shell", (0, 0, z), (w, d, h), m, bevel=0.018); box("seam", (0, 0, z), (w + 0.004, 0.010, h + 0.004), t, bevel=0.003)
        for sx in (-1, 1): box("lock", (sx * w * 0.28, -d / 2 - 0.004, z + h * 0.40), (0.052, 0.012, 0.034), t, bevel=0.004); box("lug", (sx * 0.062, 0, -0.030), (0.016, 0.022, 0.034), t, bevel=0.003); [box("cor", (sx * (w / 2 - 0.016), 0, z + sz * (h / 2 - 0.016)), (0.040, d + 0.006, 0.040), t, bevel=0.010) for sz in (-1, 1)]
        pts = [V((-0.062, 0, -0.022)), V((-0.058, 0, 0.0)), V((-0.035, 0, 0.010)), V((0.035, 0, 0.010)), V((0.058, 0, 0.0)), V((0.062, 0, -0.022))]; [tube("hd", a, b, 0.0105, mat("caseh", "#17181b", 0.35, coat=0.5), n=12) for a, b in zip(pts, pts[1:])]
        if text:
            f = P + f"case_{text}.png"; im = Image.new("RGBA", (1000, 320), (0, 0, 0, 0)); dd = ImageDraw.Draw(im); dd.rounded_rectangle([6, 6, 993, 313], 40, fill=(20, 24, 34, 255)); dd.text((500, 166), text, font=K.ImageFont.truetype(INTER, 205), fill=(255, 255, 255, 255), anchor="mm"); im.save(f); quad("lab", (0, -d / 2 - 0.0035, z - 0.012), w * 0.84, w * 0.84 * 0.32, K.pic(f, 0.4, alpha=True))
    return K.group(mk, name=name)
def badge_png():
    f = P + "badge.png"; w, h = 1140, 540; im = Image.new("RGB", (w, h), "#f2c544"); d = ImageDraw.Draw(im); d.rectangle([40, 40, w - 40, h - 40], outline="#9a6a14", width=12)
    for s, y in (("GOVERNOR,", 185), ("CENTRAL BANK", 360)): d.text((w / 2, y), s, font=K.ImageFont.truetype(INTER, 138 if len(s) > 10 else 150), fill="#2a1a06", anchor="mm")
    im.save(f); return f
def badge3d(w=0.16):
    """the gold name badge as a real plate (falls to the ground in S9)"""
    def mk(): h = w * 0.474; box("pl", (0, 0, 0), (w, 0.008, h), mat("gold", "#e2ac34", 0.22, metal=1.0), bevel=0.003); quad("tx", (0, -0.0046, 0), w * 0.95, h * 0.9, K.pic(badge_png(), 0.3, coat=0.6))
    return K.group(mk, name="badge")
# ---------------------------------------------------------------- tables that mirror the windows
def glossy(folder="rosewood_veneer1", scale=1.6, tint=None, rough=0.05, bright=1.0):
    """lacquered wood: wood photo under a mirror-smooth coat (planar reflection of the plan)"""
    m = pbr(folder, scale, tint=tint, bright=bright, nstr=0.15, coat=1.0); b = m.node_tree.nodes["Principled BSDF"]; b.inputs["Coat Roughness"].default_value = rough; b.inputs["Coat IOR"].default_value = 2.1; return m
GOLD = lambda: mat("gold", "#e2ac34", 0.22, metal=1.0)
def frame_rect(w, h, y=0.0, prof=0.09, m=None, c=(0, 0, 0)):
    """carved-looking gold picture / mirror frame round a w x h opening, facing -y"""
    m = m or GOLD(); steps = [(0.0, 0.0), (0.010, 0.030), (0.030, 0.040), (0.045, 0.026), (0.062, 0.030), (0.080, 0.052), (0.096, 0.040), (0.10, 0.0)]; k = prof / 0.1; rings = []
    for off, out in steps: a, b = w / 2 + off * k, h / 2 + off * k; rings.append([V((c[0] + x, c[1] + y - out * k, c[2] + z)) for x, z in ((-a, -b), (a, -b), (a, b), (-a, b))])
    return J.loft("frame", rings, [m], caps=(False, False), crease=25)
# ---------------------------------------------------------------- city views
def facade_png(i):
    """one tile of a 1970s facade, 4 bays x 4 floors, windows glassy (see mask)"""
    f = P + f"fac{i}.png"
    if os.path.exists(f): return f
    S = 512; B = S // 4; rs = random.Random(40 + i); wall = ("#d9cfba", "#cfd3d4", "#b9a58c", "#e6e0d0", "#9fb0b6", "#c98f6b")[i % 6]; im = Image.new("RGB", (S, S), wall); d = ImageDraw.Draw(im); gl = lambda: rs.choice(("#5f7f96", "#4b6a82", "#7394a8", "#86a4b4", "#3f5a70", "#c9d6d8"))
    for a in range(4):
        for b in range(4):
            x, y = a * B, b * B
            if i % 6 == 0: d.rectangle([x, y + 14, x + B, y + 84], fill=gl()); [d.line([x + q, y + 14, x + q, y + 84], fill="#efe9da", width=5) for q in (0, B // 2)]; d.rectangle([x, y + 84, x + B, y + 92], fill="#8f8570")
            elif i % 6 == 1: d.rectangle([x + 10, y + 8, x + B - 10, y + B - 10], fill=gl()); d.line([x + B / 2, y + 8, x + B / 2, y + B - 10], fill="#e4e8ea", width=4)
            elif i % 6 == 2: d.rectangle([x + 26, y + 20, x + B - 26, y + 96], fill="#f2ecdf"); d.rectangle([x + 32, y + 26, x + B - 32, y + 90], fill=gl()); d.line([x + B / 2, y + 26, x + B / 2, y + 90], fill="#f2ecdf", width=5)
            elif i % 6 == 3: d.rectangle([x, y, x + B, y + 26], fill="#c9c0ab"); d.rectangle([x + 8, y + 30, x + B - 8, y + 104], fill=gl()); d.rectangle([x, y + 104, x + B, y + 112], fill="#a59c88"); d.rectangle([x + 6, y + 78, x + 46, y + 104], fill="#8f9a86") if rs.random() < 0.4 else None
            elif i % 6 == 4: d.rectangle([x + 2, y + 2, x + B - 3, y + B - 3], fill=gl()); d.rectangle([x, y + 92, x + B, y + B], fill="#5d6f78")
            else: [d.rectangle([x + q, y + 18, x + q + 34, y + 92], fill=gl()) for q in (18, 72)]; d.rectangle([x + 12, y + 94, x + B - 12, y + 102], fill="#e9dccb")
    a = np.asarray(im, np.float32) * (0.86 + 0.28 * smoothnoise((S, S), (9, 9), i))[..., None]; Image.fromarray(a.clip(0, 255).astype(np.uint8)).save(f); return f
def hazemat(m, near, far, amount, col):
    """mix a material toward the sky colour with distance from the camera"""
    nt = m.node_tree; out = nt.nodes["Material Output"]; src = out.inputs[0].links[0].from_socket; cd = nt.nodes.new("ShaderNodeCameraData"); mr = nt.nodes.new("ShaderNodeMapRange"); mr.inputs[1].default_value = near; mr.inputs[2].default_value = far; mr.inputs[4].default_value = amount; nt.links.new(cd.outputs["View Distance"], mr.inputs[0]); e = nt.nodes.new("ShaderNodeEmission"); e.inputs[0].default_value = lin(col); mx = nt.nodes.new("ShaderNodeMixShader"); nt.links.new(mr.outputs[0], mx.inputs[0]); nt.links.new(src, mx.inputs[1]); nt.links.new(e.outputs[0], mx.inputs[2]); nt.links.new(mx.outputs[0], out.inputs[0]); return m
def city(spots, ground=-45.0, haze=(120, 1100, 0.72, "#cfe0ee"), seed=1, roofs=True):
    """towers with windowed facades, balconies, roof tanks and aerials. spots = [(x, y, w, d, height, facade, turn)]; one mesh per facade"""
    rs = random.Random(seed); T = 13.0; groups = {}
    def quadr(k, p, uv): g = groups.setdefault(k, ([], [], [])); o = len(g[0]); g[0].extend(p); g[1].append((o, o + 1, o + 2, o + 3)); g[2].extend(uv)
    def boxq(k, c, s, tr, uvm=False):
        x, y, z = s[0] / 2, s[1] / 2, s[2] / 2; q = [tr @ V((c[0] + a * x, c[1] + b * y, c[2] + e * z)) for a, b, e in ((-1, -1, -1), (1, -1, -1), (1, 1, -1), (-1, 1, -1), (-1, -1, 1), (1, -1, 1), (1, 1, 1), (-1, 1, 1))]
        for f, l in (((0, 1, 5, 4), s[0]), ((1, 2, 6, 5), s[1]), ((2, 3, 7, 6), s[0]), ((3, 0, 4, 7), s[1])): u, v = max(1, round(l / 3.25)) / 4.0, max(1, round(s[2] / 3.25)) / 4.0; quadr(k, [q[i] for i in f], [(0, 0), (u, 0), (u, v), (0, v)])
        quadr("roof", [q[4], q[5], q[6], q[7]], [(0, 0), (1, 0), (1, 1), (0, 1)])
    for x, y, w, d, h, fk, turn in spots:
        tr = Matrix.Translation((x, y, ground)) @ Matrix.Rotation(turn, 4, "Z"); boxq(fk, (0, 0, h / 2), (w, d, h), tr); near = math.hypot(x, y) < 420
        if near and fk % 6 in (0, 3):                                                             # real slabs round every floor
            for i in range(1, int(h / 3.25)): boxq("slab", (0, 0, i * 3.25), (w + 0.9, d + 0.9, 0.28), tr)
        if near and fk % 6 in (1, 2): [boxq("slab", (q * w / 2, 0, h / 2), (0.5, d + 0.7, h + 0.8), tr) for q in (-1, 1)]
        if roofs: boxq("slab", (0, 0, h + 0.4), (w + 0.4, d + 0.4, 0.8), tr); boxq("slab", (rs.uniform(-.2, .2) * w, rs.uniform(-.2, .2) * d, h + 2.6), (w * 0.38, d * 0.4, 4.0), tr)
        if roofs and rs.random() < 0.45: boxq("dark", (rs.uniform(-.3, .3) * w, 0, h + 8), (0.35, 0.35, 12), tr)
    for k, (vs, fs, uv) in groups.items():
        me = bpy.data.meshes.new(f"city{k}"); me.from_pydata(vs, [], fs); me.uv_layers.new(name="UVMap").data.foreach_set("uv", [c for p in uv for c in p])
        if isinstance(k, int): m = K.pic(facade_png(k), 0.35); m.node_tree.nodes["Image Texture"].extension = "REPEAT"
        else: m = mat("city" + k, {"roof": "#8d8a84", "slab": "#d8d2c4", "dark": "#4a4a4c"}[k], 0.8)
        if not m.get("hz"): hazemat(m, *haze); m["hz"] = 1
        me.materials.append(m); o = bpy.data.objects.new(f"city{k}", me); K.sc.collection.objects.link(o)
# ---------------------------------------------------------------- the empty field: real grass tufts that lean in the wind, tree cards far away
FLAT = []                                                                                          # [(x, y, r0, r1)]: level building ground inside r0, back to the meadow at r1
def ground_h(x, y):
    h = 0.16 * np.sin(x * 0.11 + 1.0) * np.cos(y * 0.09) + 0.9 * np.sin(x * 0.013 + 2.0) * np.sin(y * 0.011 + 0.6) * np.clip((np.hypot(x, y) - 14) / 60, 0, 1) + 7.0 * np.clip((y - 230) / 420, 0, 1) ** 2 * (0.55 + 0.45 * np.sin(x * 0.006 + 1.2))
    for a, b, r0, r1 in FLAT: h = h * np.clip((np.hypot(x - a, y - b) - r0) / (r1 - r0), 0, 1)
    return h
def vnoise(x, y, s=0): import blsworld as BW; return BW.vn(x, y, s)
WIND = []                                                                                          # [(object, x, y, yaw)] of every tuft cloud
def _greens(nt, src, near="#8fba48", dry="#d6cf7c"):
    """fresh green with a few yellowing blades, per tuft (instancer attribute hue)"""
    N = nt.nodes.new; L = nt.links.new; bw = N("ShaderNodeRGBToBW"); L(src, bw.inputs[0]); mr = N("ShaderNodeMapRange"); mr.inputs[1].default_value = 0.0; mr.inputs[2].default_value = 0.12; mr.inputs[3].default_value = 0.42; mr.inputs[4].default_value = 1.35; L(bw.outputs[0], mr.inputs[0]); ia = N("ShaderNodeAttribute"); ia.attribute_type = "INSTANCER"; ia.attribute_name = "hue"; cr = N("ShaderNodeValToRGB"); e = cr.color_ramp.elements
    for i, (p, c) in enumerate(((0.0, "#6f9f38"), (0.45, near), (0.8, "#b4c455"), (1.0, dry))): q = e[0] if i == 0 else e[len(e) - 1] if i == 3 else e.new(p); q.position = p; q.color = lin(c)
    L(ia.outputs["Fac"], cr.inputs[0]); mu = N("ShaderNodeMix"); mu.data_type = "RGBA"; mu.blend_type = "MULTIPLY"; mu.inputs[0].default_value = 1.0; L(cr.outputs[0], mu.inputs[6]); L(mr.outputs[0], mu.inputs[7]); return mu.outputs[2]
def tufts():
    import blsveg as VG; out = []
    for a, keep in (("grass_medium_01", ("large_", "mid_")), ("grass_medium_02", None)):
        b = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=f"{K.PH}/{a}/{a}.gltf"); bpy.context.view_layer.update()
        for o in set(bpy.data.objects) - b:
            o.hide_render = True
            if o.type == "MESH" and (keep is None or any(k in o.name for k in keep)): out.append(o)
    for m in {m for o in out for m in o.data.materials}:
        nt = m.node_tree; b = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED"); nt.links.new(_greens(nt, b.inputs["Base Color"].links[0].from_socket), b.inputs["Base Color"]); b.inputs["Roughness"].default_value = 0.5; b.inputs["Specular IOR Level"].default_value = 0.35
        if b.inputs["Alpha"].links: nt.links.new(VG.cutout(nt, b.inputs["Alpha"].links[0].from_socket), b.inputs["Alpha"])
    return sorted(out, key=lambda o: o.name)
def cam_samples(campos):
    """views of a camera function t -> (loc, tgt, lens) at the given times, for 'what can the shot see'"""
    out = []
    for loc, tgt, lens in campos: R_ = (V(tgt) - V(loc)).to_track_quat("-Z", "Y").to_matrix().to_4x4(); out.append((np.array((Matrix.Translation(loc) @ R_).inverted()), lens, np.array(loc, float)))
    return out
def grass(views, rings=((0.085, 7.0), (0.12, 14.0), (0.20, 28.0), (0.36, 55.0), (0.70, 110.0), (1.4, 230.0), (2.8, 520.0)), cap=300000, size=1.0, clear=None, seed=5):
    """tufts on every piece of ground the shot can see, thick near, thinner and bigger far; clear = fn(x, y) -> True where nothing grows"""
    import blsveg as VG; WIND.clear(); S = cam_samples(views); loc = np.mean([s[2] for s in S], 0); rg = np.random.default_rng(seed); pts = []; r0 = 0.0
    for st, r1 in rings:
        n = int(r1 / st) + 1; g = np.arange(-n, n + 1) * st; X, Y = np.meshgrid(g + loc[0], g + loc[1]); X = X.ravel() + rg.uniform(-.5, .5, X.size) * st; Y = Y.ravel() + rg.uniform(-.5, .5, Y.size) * st; r = np.hypot(X - loc[0], Y - loc[1]); k = (r >= r0) & (r < r1); X, Y, r = X[k], Y[k], r[k]; Z = ground_h(X, Y); vis, d = VG.seen(np.stack([X, Y, Z + 0.15], 1), S, 1.12); pts.append(np.stack([X[vis], Y[vis], Z[vis], d[vis]], 1)); r0 = r1
    T = np.concatenate(pts)
    if clear is not None: T = T[~clear(T[:, 0], T[:, 1])]
    T = T[np.argsort(T[:, 3])][:cap]; x, y, z, d = T.T; pr = tufts(); k = rg.integers(0, len(pr), len(x)); yaw = rg.uniform(0, 6.283, len(x)); hue = np.clip(0.30 + (vnoise(x / 9.0, y / 9.0, 3) - 0.5) * 0.9 + (vnoise(x / 60.0, y / 60.0, 9) - 0.5) * 0.7 + rg.normal(0, 0.12, len(x)), 0, 1)
    sz = np.interp(d, [0, 7, 14, 28, 55, 110, 230, 520], [1.5, 1.6, 1.8, 2.2, 3.0, 4.2, 6.2, 9.0]) * rg.uniform(0.7, 1.3, len(x)) * size * (0.75 + 0.5 * vnoise(x / 5.0, y / 5.0, 31))
    for i, o in enumerate(pr): q = k == i; ob = VG._instance(f"tuft{i}", o, np.stack([x[q], y[q], z[q] - 0.015], 1), np.stack([0 * yaw[q], 0 * yaw[q], yaw[q]], 1), np.stack([sz[q], sz[q], sz[q] * rg.uniform(0.8, 1.2, q.sum())], 1), {"hue": hue[q]}); WIND.append((ob, x[q], y[q], yaw[q])) if ob else None
    print("GRASS", len(x), flush=True)
def wind(t, k=1.0, gust=None):
    """lean every tuft: slow waves that run over the field plus a quick flutter"""
    for ob, x, y, yaw in WIND:
        w = 0.5 * np.sin(0.55 * x + 0.30 * y - 2.6 * t) + 0.5 * vnoise(x / 3.2 - 1.3 * t + 50, y / 3.2 - 0.5 * t, 7) * 2 - 0.5; f = 0.25 * np.sin(x * 7.1 + y * 5.3 + 9.0 * t); a = k * (0.13 + 0.17 * w + 0.05 * f)
        if gust: a = a + gust(x, y, t)
        R_ = np.zeros((len(x), 3), np.float32); R_[:, 2] = yaw; R_[:, 1] = a; ob.data.attributes["rot"].data.foreach_set("vector", _lean(yaw, a).ravel()); ob.data.update()
def _lean(yaw, a):
    """euler XYZ of: turn by yaw, then lean by a toward +x"""
    cy, sy, ca, sa = np.cos(yaw), np.sin(yaw), np.cos(a), np.sin(a); r00, r10, r20, r21, r22 = ca * cy, sy, -sa * cy, sa * sy, ca; return np.stack([np.arctan2(r21, r22), np.arcsin(np.clip(-r20, -1, 1)), np.arctan2(r10, r00)], 1).astype(np.float32)
def field_ground(x0=-420, x1=420, y0=-30, y1=900):
    """one undulating meadow floor under the tufts: fine near the camera, coarse far away"""
    gx = np.concatenate([np.linspace(x0, -40, 40), np.linspace(-38, 38, 120), np.linspace(40, x1, 40)]); gy = np.concatenate([np.linspace(y0, 60, 130), np.linspace(62, y1, 120)]); X, Y = np.meshgrid(gx, gy); Z = ground_h(X, Y); nx, ny = len(gx), len(gy); i = (np.arange(ny - 1)[:, None] * nx + np.arange(nx - 1)).ravel()
    me = bpy.data.meshes.new("meadow"); me.from_pydata(np.stack([X.ravel(), Y.ravel(), Z.ravel()], 1).tolist(), [], np.stack([i, i + 1, i + nx + 1, i + nx], 1).tolist()); me.shade_smooth(); me.materials.append(pbr("leafy_grass", 1.6, tint="#6fae3c", sat=1.25, bright=1.2, grime=0.12)); o = bpy.data.objects.new("meadow", me); K.sc.collection.objects.link(o); return o
def tree_line(views, spots, lit=1.0, seed=3, tall=2.6):
    """spots = [(x, y, height)]; alpha-cut cards of scanned broadleaf trees, darker than the slope behind them"""
    import blsveg as VG, blsworld as BW; BW.CARDS = TREES; VG.SAT, VG.HUE = 1.0, 0.5; lib = [c for c in VG.library()]; A = np.array(spots, float); rg = np.random.default_rng(seed); loc = np.mean([v[0] for v in views], 0); big = [i for i, c in enumerate(lib) if not c["kind"].startswith("shrub")]; sh = [i for i, c in enumerate(lib) if c["kind"].startswith("shrub")]; pick = np.where(A[:, 2] > tall, np.array(big)[rg.integers(0, len(big), len(A))], np.array(sh)[rg.integers(0, len(sh), len(A))]); return VG._stand(lib, pick, A[:, 0], A[:, 1], ground_h(A[:, 0], A[:, 1]), A[:, 2], loc, rg, lit, "tr")
def far_trees(y0=150, y1=420, n=420, half=0.62, seed=4, gap=None):
    """a loose belt of trees at the end of the field, thicker on both sides"""
    rs = np.random.RandomState(seed); out = []
    while len(out) < n:
        y = rs.uniform(y0, y1); x = rs.uniform(-half, half) * y * 1.15; c = vnoise(np.array([x / 26.0 + 9]), np.array([y / 30.0]), 5)[0]
        if rs.rand() > (c - 0.34) * 3.0 or (gap and gap(x, y)): continue
        out.append((x, y, rs.uniform(6.5, 12.5) if rs.rand() < 0.72 else rs.uniform(1.2, 2.5)))
    return out
# ---------------------------------------------------------------- physics: let Blender drop things once, keep the result
def drop(items, solids, frames, fps=60, substeps=20, key=None):
    """items = [(object, start frame, loc, rot, velocity)]; solids = passive objects. returns {object: [(loc, quat)] per frame}"""
    sc = K.sc; f0, f1 = sc.frame_start, sc.frame_end; r0 = sc.render.fps; sc.render.fps = fps; bpy.ops.rigidbody.world_add(); w = sc.rigidbody_world; w.collection = bpy.data.collections.new("rb"); w.constraints = bpy.data.collections.new("rbc"); w.substeps_per_frame = substeps; w.solver_iterations = 20; w.point_cache.frame_start, w.point_cache.frame_end = 1, frames + 2; sc.frame_start, sc.frame_end = 1, frames + 2
    def add(o, kind, shape="BOX", m=0.2):
        w.collection.objects.link(o); rb = o.rigid_body; rb.type = kind; rb.collision_shape = shape; rb.friction = 0.7; rb.restitution = 0.12; rb.mass = m; rb.use_margin = True; rb.collision_margin = 0.001; return rb
    for o, sh in solids: add(o, "PASSIVE", sh)
    for o, s, loc, rot, vel in items:
        rb = add(o, "ACTIVE"); o.rotation_mode = "XYZ"; rb.kinematic = True; rb.linear_damping = 0.05; rb.angular_damping = 0.25; s = max(3, int(s)); d = 1.0 / fps
        for f, kin in ((1, True), (s, True), (s + 1, False)): rb.kinematic = kin; rb.keyframe_insert("kinematic", frame=f)
        for f in (s - 2, s - 1, s, s + 1): k = (f - s) * d; o.location = V(loc) + V(vel) * k; o.rotation_euler = rot; o.keyframe_insert("location", frame=f); o.keyframe_insert("rotation_euler", frame=f)
        for fc in _curves(o): fc.extrapolation = "CONSTANT"; [setattr(q, "interpolation", "LINEAR") for q in fc.keyframe_points]
    res = {o: [] for o, *_ in items}
    for f in range(1, frames + 3):
        sc.frame_set(f); dg = bpy.context.evaluated_depsgraph_get()
        for o in res: M = o.evaluated_get(dg).matrix_world; res[o].append((M.translation.copy(), M.to_quaternion()))
    bpy.ops.rigidbody.world_remove(); sc.frame_set(0)
    for o in res: o.animation_data_clear(); o.rotation_mode = "QUATERNION"
    sc.frame_start, sc.frame_end, sc.render.fps = f0, f1, r0; return res
def _curves(o):
    a = o.animation_data.action
    try: return list(a.fcurves)
    except AttributeError: return [fc for l in a.layers for s in l.strips for b in s.channelbags for fc in b.fcurves]
def play(res, t, t0, fps=60):
    for o, tr in res.items():
        u = min(len(tr) - 1.001, max(0.0, (t - t0) * fps)); i = int(u); k = u - i; (a, q), (b, p) = tr[i], tr[i + 1]; o.location = a.lerp(b, k); o.rotation_quaternion = q.slerp(p, k)
