# Suspension-bridge Short backgrounds in Blender (Cycles) for the V1.1 remake. A port of engine/src/videos/BridgeBg.tsx:
# same world coords, same cameras (bridge_cams.json, dumped from BridgeCams.ts), so the 2D bridges and stickmen line up.
# usage: python bridge.py <outdir> <samples> <shot:tod:layer:name> ...   (layer: all|bg|twH|twR|fg|launch|link|nolink)
# Film-effects page, baked here: soft shadows, AO + water reflections (path tracing), real depth of field, rim light, normal +
# roughness maps, clouds, haze, weathering, dock clutter, glass. bridge_fx: tools/still_fx.py adds bloom/halation/grade after.
import sys, os, json, math, random
import bpy
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
PH = os.path.abspath(os.path.join(HERE, "..", "engine", "public", "ph"))
C = json.load(open(os.path.join(HERE, "bridge_cams.json")))
SHOTS, TODS, TW, TH = C["SHOTS"], C["TODS"], C["TOWER_W"], C["TOWER_H"]
H1, H2, R1, R2, QZ, TD, BD = (C[k] for k in ("H1", "H2", "R1", "R2", "QUAY_Z", "TUG_DECK", "BARGE_DECK"))
ALPHA = ("twH", "twR", "fg", "launch", "link")
DOF = {"k1": ((0.4, -1.3, 2.7), 1.0), "k2": ((5.4, 4.45, 5.9), 1.4), "l1": ((-0.3, -1.5, 2.0), 1.4)}
ST = {"fog": None}  # per job: (colour, near, far)

def lin(h):
    def f(v): v /= 255; return v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4
    return (f(int(h[1:3], 16)), f(int(h[3:5], 16)), f(int(h[5:7], 16)), 1.0)

# ---------- materials ----------
def _new(name):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree
    return m, nt, nt.nodes["Principled BSDF"], nt.nodes["Material Output"]

def _n(nt, kind, **inp):
    n = nt.nodes.new(kind)
    for k, v in inp.items(): n.inputs[k.replace("_", " ")].default_value = v
    return n

def _mix(nt, a, b, fac, mode="MIX"):
    """colour mix node; a/b/fac = socket or value; returns output socket"""
    n = nt.nodes.new("ShaderNodeMix"); n.data_type = "RGBA"; n.blend_type = mode
    for sock, v in ((n.inputs[0], fac), (n.inputs[6], a), (n.inputs[7], b)):
        if isinstance(v, bpy.types.NodeSocket): nt.links.new(v, sock)
        else: sock.default_value = v
    return n.outputs[2]

def _math(nt, op, a, b=0.0):
    n = nt.nodes.new("ShaderNodeMath"); n.operation = op
    for i, v in enumerate((a, b)):
        if isinstance(v, bpy.types.NodeSocket): nt.links.new(v, n.inputs[i])
        else: n.inputs[i].default_value = v
    return n.outputs[0]

def _range(nt, val, lo, hi):
    n = nt.nodes.new("ShaderNodeMapRange"); nt.links.new(val, n.inputs["Value"])
    n.inputs["From Min"].default_value = lo; n.inputs["From Max"].default_value = hi; return n.outputs[0]

def _noise(nt, scale, detail=4.0, vec=None):
    geo = vec or nt.nodes.new("ShaderNodeNewGeometry").outputs["Position"]
    n = _n(nt, "ShaderNodeTexNoise", Scale=scale, Detail=detail); nt.links.new(geo, n.inputs["Vector"]); return n.outputs["Fac"]

def _weather(nt, color, grime):
    """darken/stain toward the waterline: grime = (z_top, strength, stain colour)"""
    z_top, k, stain = grime
    geo = nt.nodes.new("ShaderNodeNewGeometry"); sep = nt.nodes.new("ShaderNodeSeparateXYZ"); nt.links.new(geo.outputs["Position"], sep.inputs[0])
    low = _range(nt, sep.outputs["Z"], z_top, 0.0)
    patch = _range(nt, _noise(nt, 0.35, 8.0), 0.42, 0.68)
    streak = _range(nt, _noise(nt, 2.2, 6.0), 0.5, 0.75)
    fac = _math(nt, "MULTIPLY", _math(nt, "ADD", _math(nt, "MULTIPLY", low, patch), _math(nt, "MULTIPLY", streak, 0.25)), k)
    return _mix(nt, color, lin(stain), fac)

def _fog(nt, out):
    if not ST["fog"]: return
    col, near, far = ST["fog"]
    src = out.inputs["Surface"].links[0].from_socket
    cam = nt.nodes.new("ShaderNodeCameraData"); fac = _range(nt, cam.outputs["View Distance"], near, far)
    em = _n(nt, "ShaderNodeEmission", Color=lin(col)); mix = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(fac, mix.inputs[0]); nt.links.new(src, mix.inputs[1]); nt.links.new(em.outputs[0], mix.inputs[2]); nt.links.new(mix.outputs[0], out.inputs["Surface"])

def flat(color, rough=0.6, metal=0.0, emit=None, strength=4.0, grime=None, vary=0.12):
    key = f"f{color}{rough}{metal}{emit}{strength}{grime}{vary}"
    if key in bpy.data.materials: return bpy.data.materials[key]
    m, nt, bs, out = _new(key)
    col = lin(color)
    if vary:  # paint is never perfectly even
        col = _mix(nt, lin(color), tuple(v * (1 - vary * 2.5) for v in lin(color)[:3]) + (1,), _range(nt, _noise(nt, 1.7, 8.0), 0.4, 0.7))
    if grime: col = _weather(nt, col, grime)
    if isinstance(col, tuple): bs.inputs["Base Color"].default_value = col
    else: nt.links.new(col, bs.inputs["Base Color"])
    bs.inputs["Roughness"].default_value = rough; bs.inputs["Metallic"].default_value = metal
    if emit: bs.inputs["Emission Color"].default_value = lin(emit); bs.inputs["Emission Strength"].default_value = strength
    _fog(nt, out); return m

def tex(name, tile=1.0, tint="#ffffff", grime=None, nstr=1.0):
    """Poly Haven diffuse + roughness + normal; mesh UVs are in metres, `tile` = metres per repeat"""
    key = f"t{name}{tile}{tint}{grime}"
    if key in bpy.data.materials: return bpy.data.materials[key]
    m, nt, bs, out = _new(key)
    uv = nt.nodes.new("ShaderNodeUVMap"); mp = _n(nt, "ShaderNodeMapping"); mp.inputs["Scale"].default_value = (1 / tile,) * 3; nt.links.new(uv.outputs[0], mp.inputs[0])
    def img(k, data):
        t = nt.nodes.new("ShaderNodeTexImage"); t.image = bpy.data.images.load(os.path.join(PH, "tex", name, k + ".jpg"), check_existing=True)
        if data: t.image.colorspace_settings.name = "Non-Color"
        nt.links.new(mp.outputs[0], t.inputs["Vector"]); return t.outputs["Color"]
    col = _mix(nt, img("Diffuse", False), lin(tint), 1.0, "MULTIPLY")
    if grime: col = _weather(nt, col, grime)
    nt.links.new(col, bs.inputs["Base Color"]); nt.links.new(img("Rough", True), bs.inputs["Roughness"])
    nm = _n(nt, "ShaderNodeNormalMap", Strength=nstr); nt.links.new(img("nor_gl", True), nm.inputs["Color"]); nt.links.new(nm.outputs[0], bs.inputs["Normal"])
    _fog(nt, out); return m

# ---------- meshes ----------
def obj(verts, faces, m, p=(0, 0, 0), smooth=False, name="o"):
    me = bpy.data.meshes.new(name); me.from_pydata([tuple(v) for v in verts], [], faces); me.update()
    uv = me.uv_layers.new(name="UVMap")
    for poly in me.polygons:  # box projection in metres
        n = poly.normal; a = max(range(3), key=lambda i: abs(n[i])); i, j = [(1, 2), (0, 2), (0, 1)][a]
        for li in poly.loop_indices:
            co = me.vertices[me.loops[li].vertex_index].co; uv.data[li].uv = (co[i] + p[i], co[j] + p[j])
        poly.use_smooth = smooth
    me.materials.append(m); o = bpy.data.objects.new(name, me); o.location = p; bpy.context.scene.collection.objects.link(o); return o

def box(p, s, m, rz=0.0, bevel=0.0):
    x, y, z = (v / 2 for v in s)
    v = [(-x, -y, -z), (x, -y, -z), (x, y, -z), (-x, y, -z), (-x, -y, z), (x, -y, z), (x, y, z), (-x, y, z)]
    o = obj(v, [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], m, p)
    o.rotation_euler.z = rz
    if bevel: md = o.modifiers.new("b", "BEVEL"); md.width = bevel; md.segments = 2
    return o

def cyl(p, r, h, m, r2=None, axis="z", n=32):
    r2 = r if r2 is None else r2
    v = [(rr * math.cos(2 * math.pi * i / n), rr * math.sin(2 * math.pi * i / n), zz) for rr, zz in ((r, -h / 2), (r2, h / 2)) for i in range(n)]
    f = [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)] + [tuple(range(n - 1, -1, -1)), tuple(range(n, 2 * n))]
    o = obj(v, f, m, p, smooth=n > 6)
    for poly in o.data.polygons: poly.use_smooth = n > 6 and len(poly.vertices) == 4
    if axis == "x": o.rotation_euler.y = math.pi / 2
    return o

def torus(p, R, r, m, scale=(1, 1, 1), rz=0.0, flat_=False, seg=40, sides=14):
    """ring standing in the XZ plane (flat_=True: lying on the floor)"""
    v = []
    for i in range(seg):
        a = 2 * math.pi * i / seg
        for j in range(sides):
            b = 2 * math.pi * j / sides; q = R + r * math.cos(b); c = (q * math.cos(a), r * math.sin(b), q * math.sin(a))
            if flat_: c = (c[0], c[2], c[1])
            v.append((c[0] * scale[0], c[1] * scale[1], c[2] * scale[2]))
    f = [(i * sides + j, ((i + 1) % seg) * sides + j, ((i + 1) % seg) * sides + (j + 1) % sides, i * sides + (j + 1) % sides) for i in range(seg) for j in range(sides)]
    o = obj(v, f, m, p, smooth=True); o.rotation_euler.z = rz; return o

def prism(pts, depth, m, p=(0, 0, 0), bevel=0.0):
    """outline pts in (x, z), extruded along y"""
    if sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(pts, pts[1:] + pts[:1])) < 0: pts = pts[::-1]  # normals outward (boolean needs it)
    n = len(pts); v = [(x, -depth / 2, z) for x, z in pts] + [(x, depth / 2, z) for x, z in pts]
    f = [tuple(range(n)), tuple(range(2 * n - 1, n - 1, -1))] + [(i, n + i, n + (i + 1) % n, (i + 1) % n) for i in range(n)]
    o = obj(v, f, m, p)
    if bevel: md = o.modifiers.new("b", "BEVEL"); md.width = bevel; md.segments = 3
    return o

def ellipsoid(p, s, m):
    seg, ring = 32, 16
    v = [(s[0] * math.sin(math.pi * j / ring) * math.cos(2 * math.pi * i / seg), s[1] * math.sin(math.pi * j / ring) * math.sin(2 * math.pi * i / seg), s[2] * math.cos(math.pi * j / ring)) for j in range(ring + 1) for i in range(seg)]
    f = [(j * seg + i, (j + 1) * seg + i, (j + 1) * seg + (i + 1) % seg, j * seg + (i + 1) % seg) for j in range(ring) for i in range(seg)]
    return obj(v, f, m, p, smooth=True)

def model(mid, p, h=None, rz=0.0):
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=os.path.join(PH, "mod", mid, mid + ".gltf"))
    new = [o for o in bpy.data.objects if o not in before]
    bpy.context.view_layer.update()
    pts = [o.matrix_world @ Vector(c) for o in new if o.type == "MESH" for c in o.bound_box]
    lo = Vector([min(q[i] for q in pts) for i in range(3)]); hi = Vector([max(q[i] for q in pts) for i in range(3)])
    k = h / (hi.z - lo.z) if h else 1.0
    root = bpy.data.objects.new("m", None); bpy.context.scene.collection.objects.link(root)
    base = bpy.data.objects.new("mb", None); bpy.context.scene.collection.objects.link(base); base.parent = root
    base.location = (-(lo.x + hi.x) / 2, -(lo.y + hi.y) / 2, -lo.z)
    for o in new:
        if o.parent is None: o.parent = base
    root.scale = (k,) * 3; root.location = p; root.rotation_euler.z = math.radians(rz)

# ---------- bridge tower: stone outline with two pointed arches cut through ----------
def _quad(a, c, b, n=14): return [tuple((1 - t) ** 2 * a[i] + 2 * t * (1 - t) * c[i] + t ** 2 * b[i] for i in range(2)) for t in (j / n for j in range(n + 1))]

def tower(p, tint="#d8cdb8", cam_visible=True):
    W, H, D = TW, TH, 9
    stone = tex("sandstone_blocks_05", 5, tint, grime=(22.0, 0.95, "#2c3022"))
    body = prism([(-W / 2, 0), (W / 2, 0), (W / 2, H - 6), (W / 2 - 2, H - 6), (W / 2 - 2, H), (-W / 2 + 2, H), (-W / 2 + 2, H - 6), (-W / 2, H - 6)], D, stone, p)
    made = [body]
    for hw, z0, zs, zt in ((7.2, 2, H * 0.42, H * 0.57), (5.0, H * 0.66, H * 0.8, H * 0.9)):
        k = zs + (zt - zs) * 0.78
        pts = [(-hw, z0)] + _quad((-hw, zs), (-hw, k), (0, zt)) + _quad((0, zt), (hw, k), (hw, zs))[1:] + [(hw, z0)]
        cut = prism(pts, D + 3, stone, p); cut.hide_render = True
        md = body.modifiers.new("cut", "BOOLEAN"); md.operation = "DIFFERENCE"; md.object = cut; md.solver = "EXACT"
    made.append(box((p[0], p[1], p[2] + 2), (W + 5, D + 5, 10), tex("granite_wall", 4, "#c9c2b4" if tint == "#d8cdb8" else "#9a948a", grime=(7.0, 1.0, "#20261a")), bevel=0.25))
    made.append(box((p[0], p[1], p[2] + H + 0.5), (W - 3, D + 1, 1), flat("#8b8579", 0.9), bevel=0.15))
    for z in (H * 0.6, H - 6):  # string courses catch the light
        made.append(box((p[0], p[1], z), (W + 0.8, D + 0.8, 0.7), flat("#a39a8a", 0.85), bevel=0.1))
    for s in (-1, 1): made.append(cyl((p[0] + s * (W / 2 - 3), p[1], p[2] + H + 3.5), 1.6, 5, flat("#6f6a60", 0.9), r2=0.02, n=4))
    if not cam_visible:
        for o in made: o.visible_camera = False  # still casts shadows and shows in the water

# ---------- boats ----------
def hull(p, L, beam, deck=TD, keel=-1.0, c="#20262d", stripe="#b3372c"):
    pts = [(-L / 2, deck), (-L / 2 + 0.3, keel + 0.6)] + _quad((-L / 2 + 0.3, keel + 0.6), (-L / 2 + 1.2, keel), (-L / 2 + 2.6, keel))[1:] + [(L / 2 - 3.4, keel)] \
        + _quad((L / 2 - 3.4, keel), (L / 2 - 0.5, keel + 0.3), (L / 2 + 0.5, deck - 0.4))[1:] + [(L / 2 + 0.7, deck + 0.55), (L / 2 - 0.2, deck + 0.25), (-L / 2, deck + 0.25)]
    prism(pts, beam + 0.4, flat(c, 0.45, 0.35, grime=(1.4, 1.0, "#6a3418")), p, bevel=0.22)
    box((p[0], p[1], p[2] + deck - 0.1), (L - 0.4, beam + 0.52, 0.14), flat(stripe, 0.5))
    box((p[0], p[1], p[2] + deck + 0.03), (L - 0.9, beam - 0.4, 0.1), tex("old_planks_02", 2, "#a58a68"))

def rail(x0, x1, y, z, h=1.0, c="#d8d4c8", n=7):
    m = flat(c, 0.4, 0.2)
    for zz, t in ((z + h, 0.07), (z + h * 0.5, 0.05)): cyl(((x0 + x1) / 2, y, zz), t / 2, x1 - x0, m, axis="x", n=12)
    for i in range(n): cyl((x0 + (x1 - x0) * i / (n - 1), y, z + h / 2), 0.035, h, m, n=12)

def tug(p, layer="all"):
    x, y = p[0], p[1]; top = TD + 2.4 + 0.15
    roof = flat("#2b3138", 0.6)
    if layer == "fg":
        box((x + 1.4, y, top - 0.08), (4.7, 3.7, 0.16), roof, bevel=0.04); rail(x - 0.6, x + 3.4, y - 1.75, top, 1.0, n=5); return
    hull((x, y, 0), 15, 4.4)
    for fx in (-6, -3, 0, 3, 6): torus((x + fx, y - 2.45, 1.0), 0.34, 0.14, flat("#111111", 0.8))
    box((x + 1.4, y, TD + 1.2), (4.2, 3.2, 2.4), flat("#ece6d6", 0.55, grime=(5.0, 0.35, "#8a6a48")), bevel=0.06)
    box((x + 1.4, y, top - 0.08), (4.7, 3.7, 0.16), roof, bevel=0.04)
    glass = flat("#1c2a34", 0.04, 0.6, vary=0)
    box((x + 1.4, y - 1.62, TD + 1.45), (3.7, 0.06, 1.0), glass); box((x + 3.52, y, TD + 1.45), (0.06, 2.6, 1.0), glass)
    for wx in (-0.45, 0.45, 1.4, 2.35, 3.25): box((x + wx, y - 1.66, TD + 1.45), (0.07, 0.04, 1.06), flat("#8a6a3a", 0.5))  # window frames
    box((x + 1.4, y - 1.68, TD + 0.62), (0.9, 0.05, 1.2), flat("#8a3a26", 0.7), bevel=0.02)
    cyl((x - 2.1, y, TD + 2.4), 0.62, 3.6, flat("#b3372c", 0.4, grime=(8.0, 0.3, "#3a1a12")), r2=0.5)
    cyl((x - 2.1, y, TD + 4.0), 0.52, 0.6, flat("#161616", 0.6)); cyl((x - 2.1, y, TD + 3.3), 0.64, 0.22, flat("#ece6d6", 0.6))
    rail(x - 0.6, x + 3.4, y + 1.75, top, n=5)
    for sx in (-0.6, 3.4): box((x + sx, y, top + 0.5), (0.07, 3.5, 0.07), flat("#d8d4c8", 0.5))
    cyl((x + 2.2, y + 1.2, top + 1.3), 0.05, 2.6, flat("#d8d4c8", 0.5)); model("Lantern_01", (x + 2.2, y + 1.2, top + 2.5), 0.4)
    model("lifebuoy", (x - 0.15, y - 1.7, TD + 0.12), 0.75)
    for bx in (5.6, -5.4): cyl((x + bx, y, TD + 0.25), 0.2, 0.5, flat("#181818", 0.4, 0.6), r2=0.14)
    model("wooden_barrels_01", (x + 5.2, y + 1.0, TD), 0.9, 30)
    rail(x - 7, x - 3.2, y - 2.0, TD, 0.9, n=5); rail(x + 4.3, x + 6.6, y - 1.7, TD, 0.9, n=3)

# ---------- dock ----------
def quay(y0=-22, y1=2.2, cx=0):
    box((cx, (y0 + y1) / 2, QZ / 2), (60, y1 - y0, QZ), tex("weathered_planks", 2.2, "#e0cfb2", nstr=1.6))
    box((cx, y1 + 0.15, QZ + 0.08), (60, 0.4, 0.28), flat("#3a2d22", 0.9), bevel=0.05)
    for i in range(11): cyl((cx - 15 + i * 3, y1 + 0.55, QZ / 2 + 0.4), 0.24, QZ + 0.9, flat("#2b2218", 0.95, grime=(1.2, 1.0, "#1c2a14")))

def bollard(x, y):
    m = flat("#17181a", 0.45, 0.7, grime=(3.0, 0.6, "#5a2c14"))
    cyl((x, y, QZ + 0.32), 0.26, 0.64, m, r2=0.2); cyl((x, y, QZ + 0.68), 0.34, 0.14, m, r2=0.26)

def rope_coil(x, y, s=1.0):
    for i in range(3): torus((x, y, QZ + 0.06 + 0.05 + i * 0.1), (0.42 - i * 0.03) * s, 0.06 * s, flat("#b49662", 0.95, vary=0.2), flat_=True)

def clutter(x0, x1, y0, y1, z, n=170):
    """scattered grit, splinters and straw so the planks are not perfectly clean"""
    r = random.Random(7); mats = [flat("#6a6258", 0.9), flat("#3a2c1e", 0.9), flat("#8a7448", 0.9)]
    for i in range(n):
        x, y, k = r.uniform(x0, x1), r.uniform(y0, y1), r.randrange(3)
        if k == 0: ellipsoid((x, y, z + 0.008), (r.uniform(0.012, 0.035), r.uniform(0.012, 0.03), 0.012), mats[0])
        else: box((x, y, z + 0.006), (r.uniform(0.04, 0.16), 0.008 if k == 2 else 0.02, 0.008), mats[k], rz=r.uniform(0, 3.14))

def dock_props():
    quay()
    for x in (-9, -2.5, 6.5, 12): bollard(x, 1.35)
    model("Barrel_01", (-11.5, -1.2, QZ), 1.0, 10); model("Barrel_01", (-10.6, -0.5, QZ), 1.0, 70); model("wooden_crate_02", (-12.8, -2.4, QZ), 0.9, 20)
    model("old_military_crate", (-10.2, -2.6, QZ), 0.8, -10); model("wooden_crate_02", (-10.2, -2.6, QZ + 0.8), 0.7, 40)
    model("wooden_barrels_01", (10.5, -3.0, QZ), 1.1, 20); model("ocean_buoy", (13.5, -1.0, QZ), 1.4, 30); model("wooden_bucket_01", (-4.6, 0.4, QZ), 0.38)
    model("ladder_sectioned_01", (8.2, 1.9, QZ), 2.2, 90)
    rope_coil(-6.5, 0.5); rope_coil(9.4, -1.8, 1.2); clutter(-7, 8, -5.0, 1.6, QZ)
    cyl((-7.8, 1.6, QZ + 1.4), 0.09, 2.8, flat("#1e1e20", 0.5, 0.5)); model("Lantern_01", (-7.8, 1.2, QZ + 2.6), 0.55); box((-7.8, 1.4, QZ + 2.6), (0.07, 0.5, 0.07), flat("#1e1e20"))
    box((-20, -9, QZ + 3), (8, 10, 6), tex("wood_planks_dirt", 1.6, "#9c8a74")); box((-20, -9, QZ + 6.3), (8.6, 10.6, 0.6), tex("corrugated_iron", 1.5, "#8a7a6c"))

# ---------- sea + hills ----------
def sea(water, foam):
    m, nt, bs, out = _new("sea")
    col = lin(water)
    if foam:
        fleck = _math(nt, "MULTIPLY", _range(nt, _noise(nt, 0.9, 8.0), 0.58, 0.72), _range(nt, _noise(nt, 0.07, 2.0), 0.45, 0.62))
        col = _mix(nt, lin(water), lin("#cfdbe0"), fleck); nt.links.new(col, bs.inputs["Base Color"])
    else: bs.inputs["Base Color"].default_value = col
    bs.inputs["Roughness"].default_value = 0.14 if foam else 0.06; bs.inputs["IOR"].default_value = 1.33
    h = _math(nt, "ADD", _noise(nt, 0.11, 2.0), _math(nt, "MULTIPLY", _noise(nt, 0.6, 3.0), 0.32))
    bump = _n(nt, "ShaderNodeBump", Strength=1.0 if foam else 0.55, Distance=2.2 if foam else 1.1); nt.links.new(h, bump.inputs["Height"]); nt.links.new(bump.outputs[0], bs.inputs["Normal"])
    _fog(nt, out)
    obj([(-3000, -3000, 0), (3000, -3000, 0), (3000, 3000, 0), (-3000, 3000, 0)], [(0, 1, 2, 3)], m)

def hills(col):
    for i, (x, w, h) in enumerate(((-700, 160, 70), (-380, 190, 95), (-60, 150, 60), (260, 220, 110), (640, 170, 80), (980, 210, 100))):
        o = ellipsoid((x, 900 + (i % 2) * 90, 0), (w, 90, h), flat(col, 1.0, vary=0.3))
        tx = bpy.data.textures.get("rough") or bpy.data.textures.new("rough", "CLOUDS"); tx.noise_scale = 0.35
        md = o.modifiers.new("lumps", "DISPLACE"); md.texture = tx; md.strength = 16; md.mid_level = 0.5

def water_and_shore(T, tod):
    sea(T["water"], tod == "gale"); hills("#0d1620" if tod == "night" else "#425447")

# ---------- sets ----------
def set_w(T, tod, layer):
    if layer not in ALPHA:
        water_and_shore(T, tod); tower(H2, "#cfc4b0"); tower(R2, "#a99f92")
        if layer == "bg": tower(H1, cam_visible=False); tower(R1, "#a99f92", cam_visible=False)
    if layer in ("twH", "all"): tower(H1)
    if layer in ("twR", "all"): tower(R1, "#a99f92")

def set_k(T, tod, layer):
    if layer == "fg": return tug((4, 5.4), "fg")
    water_and_shore(T, tod); dock_props(); tug((4, 5.4)); tower(H1)

def link(p, s=1.0, rz=0.0, vert=False):
    torus(p, 0.8, 0.27, flat("#3a3c40", 0.38, 0.9, grime=(9.0, 0.35, "#4a2410")), scale=(s, s, 1.45 * s) if vert else (1.45 * s, s, s), rz=rz)

def big_links(x, y):
    for i in range(3): link((x - 1.2, y + 1.0, BD + 8.2 - i * 1.1 * 0.4 * 1.45 * 0.62), 0.4, math.radians(90 if i % 2 else 0), True)
    link((x - 1.2, y + 1.0, BD + 5.3), 0.9, math.radians(90), True); link((x - 1.2, y + 1.0, BD + 3.2), 0.9, 0.0, True)

def point(p, watts, color, size=0.25):
    l = bpy.data.lights.new("p", "POINT"); l.energy = watts; l.color = lin(color)[:3]; l.shadow_soft_size = size
    o = bpy.data.objects.new("p", l); o.location = p; bpy.context.scene.collection.objects.link(o)

def barge(p, night, links=True):
    x, y = p[0], p[1]
    box((x, y, 0), (18, 9, 3), tex("rusty_metal_04", 2.5, "#8a766a", grime=(1.6, 1.0, "#141a10")), bevel=0.12)
    box((x, y, BD - 0.02), (17.6, 8.6, 0.08), flat("#5a4a3a", 0.95))
    box((x, y, BD + 0.03), (17.2, 8.2, 0.06), tex("old_planks_02", 2, "#b59c80", nstr=1.6))
    rusty = flat("#4a3f38", 0.75, 0.2, grime=(3.0, 0.7, "#6a3418"))
    for sx in (-1, 1): box((x + sx * 8.8, y, BD + 0.3), (0.4, 9, 0.6), rusty, bevel=0.05)
    for sy in (-4.3, 4.3): box((x, y + sy, BD + 0.3), (18, 0.4, 0.6), rusty, bevel=0.05)
    red = flat("#7a2e22", 0.45, 0.5, grime=(10.0, 0.4, "#2a1008"))
    for sx in (-3.2, 3.2): box((x + sx - 1.2, y + 1.2, BD + 4.2), (0.35, 0.35, 8.4), red, bevel=0.05)
    box((x - 1.2, y + 1.2, BD + 8.5), (7.0, 0.4, 0.4), red, bevel=0.05)
    if links: big_links(x, y)
    cyl((x + 4.6, y - 1.2, BD + 0.5), 0.7, 1.0, flat("#3a2a20", 0.9))
    cyl((x + 4.6, y - 1.2, BD + 1.25), 0.85, 0.9, flat("#2a2b2e", 0.5, 0.8), r2=0.65)
    cyl((x + 4.6, y - 1.2, BD + 1.69), 0.8, 0.02, flat("#ff8a2a", 0.6, emit="#ff5a08", strength=2.6, vary=0.3))
    point((x + 4.6, y - 1.6, BD + 2.2), 260 if night else 110, "#ff8a3a")
    box((x + 2.4, y - 2.2, BD + 0.2), (3.4, 1.8, 0.4), flat("#6a4a2a", 1.0), bevel=0.04)
    box((x + 2.4, y - 2.2, BD + 0.45), (2.6, 0.9, 0.12), flat("#b86a08", 0.6, emit="#ffa000", strength=1.15, vary=0.35))
    model("Barrel_01", (x + 7.2, y + 2.4, BD), 1.0, 10); model("Barrel_01", (x + 6.4, y + 3.1, BD), 1.0, 60); model("old_military_crate", (x + 7.0, y - 2.8, BD), 0.8)
    model("wooden_crate_02", (x - 7.0, y - 2.6, BD), 0.9, 25); model("metal_toolbox", (x - 6.2, y - 1.4, BD), 0.4, 80)
    for sx in (-7.6, -1.8, 2.2, 7.6): cyl((x + sx, y - 3.6, BD + 0.45), 0.22, 0.9, flat("#17181a", 0.45, 0.6), r2=0.16)
    model("Lantern_01", (x - 7.4, y + 3.4, BD + 0.02), 0.5)
    if night: point((x - 7.4, y + 3.4, BD + 0.8), 200, "#ffc27a")

def set_b(T, tod, layer):
    if layer == "link": return big_links(-30, -2)
    water_and_shore(T, tod); quay(-30, -9.5, -30)
    for x in (-42, -35, -27, -21): bollard(x, -9.9)
    barge((-30, -2), tod == "night", links=layer != "nolink"); clutter(-35, -25, -5.5, 0.5, BD + 0.06, 130)
    tower(R1, "#a99f92"); tower(H1)

def set_m(T, tod):
    box((0, 0, -0.05), (1.6, 2.2, 0.1), tex("wood_table_worn", 0.7, "#e6cfae"))
    box((-0.42, 0.55, 0.004), (0.05, 0.6, 0.008), flat("#c8ccd0", 0.25, 0.9)); cyl((0.40, -0.52, 0.01), 0.0045, 0.17, flat("#e8b020", 0.4), axis="x")
    cyl((0.45, 0.62, 0.03), 0.07, 0.07, flat("#6a4a2a", 0.7)); cyl((0.45, 0.62, 0.075), 0.052, 0.03, flat("#c9ccd2", 0.25, 0.9))
    r = random.Random(3)
    for i in range(140): box((r.uniform(-0.6, 0.6), r.uniform(-0.9, 0.9), 0.0006), (r.uniform(0.003, 0.02), 0.0012, 0.0008), flat("#c9b08a", 0.8), rz=r.uniform(0, 3.14))  # wood shavings
    sun((-0.35, -0.45, 0.8), "#fff1da", 3.2, 8)

def set_cb(T, tod):
    from PIL import Image, ImageDraw, ImageFilter
    r = random.Random(9); w, h = 768, 1008
    base = Image.new("RGB", (w, h), "#24322c"); dust = Image.new("L", (w, h), 0); d = ImageDraw.Draw(dust)
    for i in range(110): x, y, rr = r.random() * w, r.random() * h, 30 + r.random() * 90; d.ellipse([x - rr, y - rr, x + rr, y + rr], fill=int(22 + r.random() * 34))
    base.paste(Image.new("RGB", (w, h), "#dce6e1"), (0, 0), dust.filter(ImageFilter.GaussianBlur(34))); base.save("/tmp/chalk.png")
    m, nt, bs, out = _new("chalk"); t = nt.nodes.new("ShaderNodeTexImage"); t.image = bpy.data.images.load("/tmp/chalk.png"); nt.links.new(t.outputs["Color"], bs.inputs["Base Color"]); bs.inputs["Roughness"].default_value = 0.85
    box((0, 1.2, 2.0), (9, 0.3, 5.2), tex("brick_wall_001", 1.6, "#b08c74", nstr=1.5))
    box((0, -1.5, -0.05), (9, 6, 0.1), tex("old_wooden_floor_01", 1.2, "#b89b78"))
    wood = flat("#5a3a20", 0.55, vary=0.25)
    box((0, 0.4, 1.9), (2.28, 0.1, 2.88), wood, bevel=0.015)
    o = obj([(-1.05, 0, -1.35), (1.05, 0, -1.35), (1.05, 0, 1.35), (-1.05, 0, 1.35)], [(0, 1, 2, 3)], m, (0, 0.34, 1.9))
    for li, uv in zip(o.data.polygons[0].loop_indices, ((0, 0), (1, 0), (1, 1), (0, 1))): o.data.uv_layers[0].data[li].uv = uv
    box((0, 0.2, 0.46), (2.28, 0.22, 0.07), wood, bevel=0.01)
    box((-0.8, 0.17, 0.52), (0.12, 0.014, 0.014), flat("#f2f2ec", 0.9)); box((-0.6, 0.17, 0.52), (0.08, 0.014, 0.014), flat("#f4d86a", 0.9))
    for sx in (-1.0, 1.0): box((sx, 0.45, 0.5), (0.1, 0.1, 1.0), flat("#4a3018", 0.7))
    model("spinning_wheel_01", (-2.6, 0.2, 0), 1.3, 40); model("wooden_barrels_01", (2.7, 0.0, 0), 1.0); model("metal_tool_chest", (2.6, -0.8, 0), 0.8, -30)
    model("wooden_bookshelf_worn", (-3.4, 0.9, 0), 2.4, 90)
    point((-1.0, -2.2, 3.4), 340, "#ffe2b8", 0.5)

def launch(p):
    x, y = p[0], p[1]
    hull((x, y, 0), 9, 2.6, 1.1, -0.7, "#1d4a52", "#d8c9a0")
    box((x - 0.4, y, 1.9), (2.6, 2.0, 1.6), flat("#e8e0cc", 0.5), bevel=0.06); box((x - 0.4, y, 2.75), (3.0, 2.4, 0.12), flat("#d8c9a0", 0.7), bevel=0.03)
    for sx in (-1.3, 1.3): box((x - 0.4 + sx, y - 1.06, 2.05), (0.9, 0.04, 0.7), flat("#1c2a34", 0.05, 0.6, vary=0))
    for x0, x1, yy, n in ((x + 1.4, x + 4.0, y - 1.0, 4), (x - 4.0, x - 1.8, y - 1.0, 3), (x + 1.4, x + 4.0, y + 1.0, 4)): rail(x0, x1, yy, 1.1, 0.95, "#b98a3a", n)
    cyl((x - 1.7, y + 0.3, 3.4), 0.22, 1.4, flat("#b98a3a", 0.3, 0.8))

def set_l(T, tod, layer):
    if layer == "launch": return launch((2.6, -1.7))
    water_and_shore(T, tod); tug((0, 3.2)); tower(H1)

# ---------- sky, sun, camera, render ----------
def sun(direction, color, strength, angle=1.2):
    l = bpy.data.lights.new("sun", "SUN"); l.energy = strength; l.color = lin(color)[:3]; l.angle = math.radians(angle)
    o = bpy.data.objects.new("sun", l); bpy.context.scene.collection.objects.link(o)
    o.rotation_euler = Vector(direction).normalized().to_track_quat("Z", "Y").to_euler()

def world(hdr, i, bg_i, rot, clouds=False, night=False):
    w = bpy.data.worlds.new("w"); bpy.context.scene.world = w; w.use_nodes = True; nt = w.node_tree; nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputWorld"); tc = nt.nodes.new("ShaderNodeTexCoord"); mp = _n(nt, "ShaderNodeMapping")
    mp.inputs["Rotation"].default_value = (0, 0, -rot); nt.links.new(tc.outputs["Generated"], mp.inputs[0])
    env = nt.nodes.new("ShaderNodeTexEnvironment"); env.image = bpy.data.images.load(os.path.join(PH, "hdr", hdr + ".hdr")); nt.links.new(mp.outputs[0], env.inputs[0])
    lit = _n(nt, "ShaderNodeBackground", Strength=i); nt.links.new(env.outputs[0], lit.inputs["Color"])
    col = env.outputs[0]
    if clouds:  # soft cloud banks low in the sky
        sc = _n(nt, "ShaderNodeVectorMath"); sc.operation = "MULTIPLY"; nt.links.new(tc.outputs["Generated"], sc.inputs[0]); sc.inputs[1].default_value = (1, 1, 4.5)
        sep = nt.nodes.new("ShaderNodeSeparateXYZ"); nt.links.new(tc.outputs["Generated"], sep.inputs[0])
        mask = _math(nt, "MULTIPLY", _range(nt, _noise(nt, 2.1, 9.0, sc.outputs[0]), 0.5, 0.72), _range(nt, sep.outputs["Z"], 0.01, 0.12))
        mask = _math(nt, "MULTIPLY", mask, _range(nt, sep.outputs["Z"], 0.7, 0.3))
        col = _mix(nt, col, (1.25, 1.18, 1.12, 1), _math(nt, "MULTIPLY", mask, 0.85))
    if night:  # the night HDRI reads as a white sky after exposure: paint a navy gradient with stars instead
        sep = nt.nodes.new("ShaderNodeSeparateXYZ"); nt.links.new(tc.outputs["Generated"], sep.inputs[0])
        col = _mix(nt, lin("#2a4068"), lin("#060c1c"), _range(nt, sep.outputs["Z"], 0.0, 0.45))
        col = _mix(nt, col, (0.9, 0.95, 1.0, 1), _range(nt, _noise(nt, 520.0, 0.0, tc.outputs["Generated"]), 0.78, 0.83))
    cam = _n(nt, "ShaderNodeBackground", Strength=bg_i)
    nt.links.new(col, cam.inputs["Color"])
    lp = nt.nodes.new("ShaderNodeLightPath"); mix = nt.nodes.new("ShaderNodeMixShader")
    seen = _math(nt, "MAXIMUM", lp.outputs["Is Camera Ray"], lp.outputs["Is Glossy Ray"])
    nt.links.new(seen, mix.inputs[0]); nt.links.new(lit.outputs[0], mix.inputs[1]); nt.links.new(cam.outputs[0], mix.inputs[2]); nt.links.new(mix.outputs[0], out.inputs["Surface"])

def light(T, tod, sset):
    if sset == "m": return world("studio_kominka_02", 0.55, 0.55, 0.0)
    if sset == "cb": return world("studio_kominka_02", 0.85, 0.85, 1.0)
    world(T["hdr"], {"day": 0.85, "gale": 0.9, "night": 0.9, "dawn": 0.9}[tod], {"day": 0.9, "gale": T["bgI"], "night": 1.0, "dawn": T["bgI"]}[tod], T["rot"], clouds=tod in ("day", "dawn"), night=tod == "night")
    v, a = T["sunV"], T["rot"]
    s = (v[0] * math.cos(a) + v[2] * math.sin(a), v[1], -v[0] * math.sin(a) + v[2] * math.cos(a))
    d = (s[0], -s[2], s[1])  # three.js (y up) -> Blender
    sun((d[0], d[1], abs(d[2]) + (0.1 if tod == "dawn" else 0.0)), T["sun"], {"day": 1.6, "gale": 0.6, "night": 0.7, "dawn": 2.6}[tod], 2.0)

def rim(shot):
    loc, tgt = SHOTS[shot]["loc"], SHOTS[shot]["tgt"]
    sun(((tgt[0] - loc[0]) * 3 - 6, (tgt[1] - loc[1]) * 3, 9), "#bcd6ff", 6.0, 3)

def camera(shot):
    s = SHOTS[shot]; loc, tgt = Vector(s["loc"]), Vector(s["tgt"])
    c = bpy.data.cameras.new("c"); c.lens = s["lens"]; c.sensor_fit = "HORIZONTAL"; c.sensor_width = 36; c.clip_start = 0.05; c.clip_end = 20000
    o = bpy.data.objects.new("c", c); bpy.context.scene.collection.objects.link(o); o.location = loc; bpy.context.scene.camera = o
    fwd = (tgt - loc).normalized()
    if abs(fwd.z) < 0.999: o.rotation_euler = fwd.to_track_quat("-Z", "Y").to_euler()
    if shot in DOF:
        focus, fstop = DOF[shot]; c.dof.use_dof = True; c.dof.focus_distance = (Vector(focus) - loc).dot(fwd); c.dof.aperture_fstop = fstop

def render(out, shot, tod, layer, name, samples):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene; T = TODS[tod]; sset = SHOTS[shot]["set"]
    ST["fog"] = (T["fog"], T["fogN"], T["fogF"]) if sset in ("w", "k", "b", "l") and layer != "link" else None
    {"w": set_w, "k": set_k, "b": set_b, "l": set_l}.get(sset, lambda *a: (set_m if sset == "m" else set_cb)(T, tod))(T, tod, layer)
    light(T, tod, sset); camera(shot)
    if layer == "link": rim(shot)
    r = sc.render; r.engine = "CYCLES"; sc.cycles.device = "CPU"; sc.cycles.samples = samples; sc.cycles.use_adaptive_sampling = True; sc.cycles.adaptive_threshold = 0.02
    sc.cycles.use_denoising = True; sc.cycles.denoiser = "OPENIMAGEDENOISE"; sc.cycles.max_bounces = 6; sc.cycles.transparent_max_bounces = 8
    r.resolution_x, r.resolution_y, r.resolution_percentage = 720, 1280, int(os.environ.get("PCT", "150")); r.film_transparent = layer in ALPHA
    sc.view_settings.view_transform = "AgX"; sc.view_settings.look = "AgX - Medium High Contrast"
    sc.view_settings.exposure = math.log2(T["exp"]) + {"day": 0.25, "gale": 0.2, "night": 0.25, "dawn": 0.1}[tod]
    if layer in ALPHA: r.image_settings.file_format = "PNG"; r.image_settings.color_mode = "RGBA"; r.filepath = os.path.join(out, name + ".png")
    else: r.image_settings.file_format = "JPEG"; r.image_settings.quality = 93; r.filepath = os.path.join(out, name + ".jpg")
    bpy.ops.render.render(write_still=True)

if __name__ == "__main__":
    args = sys.argv[1:]; out, smp = os.path.abspath(args[0]), int(args[1]); os.makedirs(out, exist_ok=True)
    import time
    for job in args[2:]:
        shot, tod, layer, name = job.split(":"); t0 = time.time()
        render(out, shot, tod, layer, name, smp); print(f"DONE {name} {time.time() - t0:.0f}s", flush=True)
