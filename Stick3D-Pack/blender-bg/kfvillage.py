# Village, paddies, stream, utility poles, tree cards for the kingfisher Short (style V1.2). Japan in the 1990s: grey-tile houses,
# white plaster, concrete block walls, wooden poles with transformers, flooded rice paddies, a clear stream with mossy stones.
import os, sys, math, json, random
import numpy as np
import bpy, bmesh
from mathutils import Vector, Matrix
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import jetscene as JS, jet as J, kfworld as W
from jet import mat, lin, tube, loft, finish, V
from kfworld import box, ground_h, FLOOR, steel, concrete, _quad

_C = {}
def tm(name, folder, scale, tint=None, normal=1.0):
    if name not in _C: _C[name] = JS.tex_mat(name, folder, scale, tint=tint, box_map=True, normal=normal)
    return _C[name]
def plaster(): return tm("plaster", "white_stucco", 2.5, "#efeae0")
def tiles(): return tm("kawara", "grey_roof_tiles_02", 2.6, "#7e8388")
def wood(): return tm("woodtrim", "dark_planks", 1.6, "#6b5238")
def block(): return tm("cblock", "concrete_wall_007", 2.0, "#c9c5bb")

def hip_roof(name, cx, cy, z0, w, d, o, h, m):
    """hipped roof (irimoya-ish): eaves rectangle (w+2o)x(d+2o) at z0, ridge along the long side"""
    a, b = w / 2 + o, d / 2 + o
    if w >= d: r = max(0.3, (w - d) / 2); R = [(-r, 0), (r, 0)]
    else: r = max(0.3, (d - w) / 2); R = [(0, -r), (0, r)]
    P = [(-a, -b, z0), (a, -b, z0), (a, b, z0), (-a, b, z0)]; Q = [(R[0][0], R[0][1], z0 + h), (R[1][0], R[1][1], z0 + h)]
    f = []
    if w >= d: f = [[P[0], P[1], Q[1], Q[0]], [P[1], P[2], Q[1]], [P[2], P[3], Q[0], Q[1]], [P[3], P[0], Q[0]]]
    else: f = [[P[0], P[1], Q[0]], [P[1], P[2], Q[1], Q[0]], [P[2], P[3], Q[1]], [P[3], P[0], Q[0], Q[1]]]
    bm = bmesh.new()
    for pts in f:
        try: bm.faces.new([bm.verts.new((x + cx, y + cy, z)) for x, y, z in pts])
        except ValueError: pass
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); me.materials.append(m)
    ob = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(ob); return ob

def house(x, y, rot=0.0, w=9.0, d=7.0, floors=2, name="house", glow=False):
    z0 = ground_h(x, y) + 0.3; root = bpy.data.objects.new(name, None); bpy.context.scene.collection.objects.link(root); root.location = (x, y, z0); root.rotation_euler = (0, 0, rot)
    def add(o): o.parent = root; return o
    gl = mat("hglass", "#27323d", 0.04, glass=True); fr = mat("hframe", "#e9e6df", 0.5); dk = mat("hdark", "#2b2622", 0.8)
    add(box(name + "_plinth", (0, 0, -0.6), (w + 0.3, d + 0.3, 1.5), block()))
    h1 = 2.9; add(box(name + "_w1", (0, 0, h1 / 2 + 0.2), (w, d, h1), plaster()))
    add(box(name + "_band", (0, 0, h1 + 0.25), (w + 0.12, d + 0.12, 0.12), wood()))
    top = h1 + 0.3
    if floors == 2:
        w2, d2 = w - 1.4, d - 0.6; add(box(name + "_w2", (-0.3, 0, top + 1.4), (w2, d2, 2.8), plaster()))
        add(hip_roof(name + "_pent", 0, 0, top - 0.05, w, d, 0.7, 0.45, tiles()))                       # the low roof round the ground floor
        top += 2.8; cx2 = -0.3; ww, dd = w2, d2
    else: cx2, ww, dd = 0.0, w, d
    add(hip_roof(name + "_roof", cx2, 0, top, ww, dd, 0.8, 1.7 if floors == 2 else 1.5, tiles()))
    add(box(name + "_ridge", (cx2, 0, top + (1.7 if floors == 2 else 1.5) + 0.05), (max(0.6, ww - dd) + 0.3, 0.28, 0.2), tiles()))
    # windows (front = -y face, back = +y face) and a sliding door
    for sy in (-1, 1):
        yf = sy * (d / 2 + 0.03)
        for wx in (-w * 0.3, w * 0.12):
            add(box(name + "_win", (wx, yf, 1.55), (1.6, 0.06, 1.2), gl)); add(box(name + "_winf", (wx, yf + sy * 0.01, 1.55), (1.75, 0.05, 1.35), fr))
        if sy == -1: add(box(name + "_door", (w * 0.33, yf, 1.2), (1.7, 0.07, 2.0), wood()))
        if floors == 2:
            for wx in (-w * 0.3 - 0.3, w * 0.12 - 0.3):
                yy = sy * (d / 2 - 0.3 + 0.03)
                add(box(name + "_win2", (wx, yy, top - 1.3), (1.5, 0.06, 1.15), gl)); add(box(name + "_win2f", (wx, yy + sy * 0.01, top - 1.3), (1.65, 0.05, 1.3), fr))
    return root

def garden_wall(x0, y0, x1, y1, h=1.25, name="gw"):
    L = math.hypot(x1 - x0, y1 - y0); ang = math.atan2(y1 - y0, x1 - x0); zc = ground_h(0.5 * (x0 + x1), 0.5 * (y0 + y1))
    o = box(name, (0.5 * (x0 + x1), 0.5 * (y0 + y1), zc + h / 2 - 0.15), (L, 0.2, h), block(), rot=(0, 0, ang)); return o

def poles(pts, name="pole", h=9.0, wires=3, sag=0.5):
    """wooden utility poles with cross-arms, insulators, a pole transformer on every third, and sagging wires between them"""
    wd = mat("polewood", "#5b4a39", 0.85, grime=0.5); ins = mat("pins", "#c9c2b4", 0.3); wm = steel("#2d2f31", 0.5); tf = mat("ptrans", "#6e7378", 0.5, 0.4, grime=0.4)
    tops = []
    for i, (x, y) in enumerate(pts):
        z0 = ground_h(x, y)
        tube(name, (x, y, z0 - 0.3), (x, y, z0 + h), 0.14, wd, n=8, r2=0.11)
        box(name + "_arm", (x, y, z0 + h - 0.5), (0.1, 2.0, 0.12), wd); box(name + "_arm2", (x, y, z0 + h - 1.6), (0.1, 1.6, 0.12), wd)
        tops.append([(x, y + dy, z0 + h - 0.35) for dy in (-0.85, 0.0, 0.85)] + [(x, y + dy, z0 + h - 1.45) for dy in (-0.65, 0.65)])
        for p in tops[-1]: tube(name + "_ins", (p[0], p[1], p[2] - 0.05), (p[0], p[1], p[2] + 0.14), 0.045, ins, n=6)
        if i % 3 == 1: tube(name + "_tf", (x + 0.35, y, z0 + h - 2.3), (x + 0.35, y, z0 + h - 1.3), 0.26, tf, n=10)
    for a, b in zip(tops[:-1], tops[1:]):
        for pa, pb in zip(a, b):
            ms = [(pa[0] + (pb[0] - pa[0]) * t, pa[1] + (pb[1] - pa[1]) * t, pa[2] + (pb[2] - pa[2]) * t - sag * 4 * t * (1 - t)) for t in (0, 0.25, 0.5, 0.75, 1.0)]
            for u, v in zip(ms[:-1], ms[1:]): tube(name + "_w", u, v, 0.011, wm, n=4)

def water_mat(name="water", color="#27403f", rough=0.04):
    if name in bpy.data.materials: return bpy.data.materials[name]
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; b = nt.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = lin(color); b.inputs["Roughness"].default_value = rough; b.inputs["IOR"].default_value = 1.33; b.inputs["Transmission Weight"].default_value = 0.0
    b.inputs["Specular IOR Level"].default_value = 0.8
    tc = nt.nodes.new("ShaderNodeTexCoord"); n = nt.nodes.new("ShaderNodeTexNoise"); n.noise_dimensions = "4D"; n.inputs["Scale"].default_value = 2.2; n.inputs["Detail"].default_value = 5
    nt.links.new(tc.outputs["Object"], n.inputs["Vector"]); bp = nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = 0.08; bp.inputs["Distance"].default_value = 0.05
    nt.links.new(n.outputs["Fac"], bp.inputs["Height"]); nt.links.new(bp.outputs["Normal"], b.inputs["Normal"]); m["noise_w"] = n.inputs["W"].name
    return m

def flat_patch(name, x0, x1, y0, y1, z, m):
    bm = bmesh.new(); _quad(bm, (x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)); me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); me.materials.append(m)
    for p in me.polygons: p.use_smooth = False
    ob = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(ob); return ob

def paddy_mat():
    if "paddy" in bpy.data.materials: return bpy.data.materials["paddy"]
    m = bpy.data.materials.new("paddy"); m.use_nodes = True; nt = m.node_tree; b = nt.nodes["Principled BSDF"]
    tc = nt.nodes.new("ShaderNodeTexCoord"); wv = nt.nodes.new("ShaderNodeTexWave"); wv.wave_type = "BANDS"; wv.bands_direction = "Y"; wv.inputs["Scale"].default_value = 2.6; wv.inputs["Distortion"].default_value = 1.2; wv.inputs["Detail"].default_value = 3
    nt.links.new(tc.outputs["Object"], wv.inputs["Vector"]); rp = nt.nodes.new("ShaderNodeValToRGB")
    rp.color_ramp.elements[0].position = 0.55; rp.color_ramp.elements[0].color = lin("#425a38"); rp.color_ramp.elements[1].position = 0.7; rp.color_ramp.elements[1].color = lin("#56773a"); nt.links.new(wv.outputs["Fac"], rp.inputs["Fac"])
    nt.links.new(rp.outputs["Color"], b.inputs["Base Color"])
    rr = nt.nodes.new("ShaderNodeMapRange"); rr.inputs["From Min"].default_value = 0.55; rr.inputs["From Max"].default_value = 0.7; rr.inputs["To Min"].default_value = 0.55; rr.inputs["To Max"].default_value = 0.88; nt.links.new(wv.outputs["Fac"], rr.inputs["Value"]); nt.links.new(rr.outputs[0], b.inputs["Roughness"])   # water between the rows mirrors the sky
    return m

def road(x0, y0, x1, y1, wdt=4.0, name="road", z=None, lift=0.07):
    """a strip that follows the ground (every 2 m) so no bump of the terrain buries a piece of it; z = a fixed height (a dike top)"""
    L = math.hypot(x1 - x0, y1 - y0); n = max(1, int(L / 2.0)); dx, dy = (x1 - x0) / L, (y1 - y0) / L; nx, ny = -dy, dx
    bm = bmesh.new(); rows = []
    for i in range(n + 1):
        cx, cy = x0 + dx * L * i / n, y0 + dy * L * i / n; zc = (ground_h(cx, cy) + lift) if z is None else z
        zc = max(zc, ground_h(cx + nx * wdt / 2, cy + ny * wdt / 2) + 0.03, ground_h(cx - nx * wdt / 2, cy - ny * wdt / 2) + 0.03) if z is None else zc
        rows.append((bm.verts.new((cx + nx * wdt / 2, cy + ny * wdt / 2, zc)), bm.verts.new((cx - nx * wdt / 2, cy - ny * wdt / 2, zc)), cx, cy))
    for a, b in zip(rows[:-1], rows[1:]): bm.faces.new((a[0], a[1], b[1], b[0]))
    uv = bm.loops.layers.uv.new("UVMap")
    for f in bm.faces:
        for l in f.loops: l[uv].uv = (l.vert.co.x / 3.0, l.vert.co.y / 3.0)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); me.materials.append(tm("asphalt", "concrete_floor_worn_001", 3.0, "#6f6f6c"))
    for p in me.polygons: p.use_smooth = False
    o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o); return o

# ---------------------------------------------------------------- tree cards (alpha-cut photo-scanned conifers, rendered once by kftrees.py)
CARDS = os.path.expanduser("~/.cache/king_gen/trees")
def card_library():
    meta = json.load(open(os.path.join(CARDS, "trees.json"))); lib = []
    for c in meta:
        m = bpy.data.materials.new("card_" + c["name"]); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); out = nt.nodes.new("ShaderNodeOutputMaterial")
        im = bpy.data.images.load(os.path.join(CARDS, c["name"] + ".exr"), check_existing=True); im.alpha_mode = "PREMUL"
        t = nt.nodes.new("ShaderNodeTexImage"); t.image = im; t.extension = "CLIP"
        oi = nt.nodes.new("ShaderNodeObjectInfo"); sp = nt.nodes.new("ShaderNodeSeparateColor"); nt.links.new(oi.outputs["Color"], sp.inputs[0])       # object colour red = brightness variation, green = haze amount
        vm = nt.nodes.new("ShaderNodeVectorMath"); vm.operation = "SCALE"; nt.links.new(t.outputs["Color"], vm.inputs[0]); k5 = nt.nodes.new("ShaderNodeMath"); k5.operation = "MULTIPLY"; k5.inputs[1].default_value = 4.8; nt.links.new(sp.outputs[0], k5.inputs[0]); nt.links.new(k5.outputs[0], vm.inputs["Scale"])   # the cards were lit once at render time: bring them up to sunlit level
        hz = nt.nodes.new("ShaderNodeMix"); hz.data_type = "RGBA"; nt.links.new(sp.outputs[1], hz.inputs[0]); nt.links.new(vm.outputs[0], hz.inputs[6]); hz.inputs[7].default_value = (0.34, 0.45, 0.6, 1)
        em = nt.nodes.new("ShaderNodeEmission"); nt.links.new(hz.outputs[2], em.inputs["Color"]); tr = nt.nodes.new("ShaderNodeBsdfTransparent"); ms = nt.nodes.new("ShaderNodeMixShader")
        nt.links.new(t.outputs["Alpha"], ms.inputs[0]); nt.links.new(tr.outputs[0], ms.inputs[1]); nt.links.new(em.outputs[0], ms.inputs[2]); nt.links.new(ms.outputs[0], out.inputs["Surface"])
        me = bpy.data.meshes.new("card_" + c["name"]); w, h = c["w"], c["h"]
        me.from_pydata([(-w / 2, 0, 0), (w / 2, 0, 0), (w / 2, 0, h), (-w / 2, 0, h)], [], [(0, 1, 2, 3)])
        uv = me.uv_layers.new(name="UVMap"); uv.data.foreach_set("uv", np.array([0, 0, 1, 0, 1, 1, 0, 1], np.float32)); me.materials.append(m)
        lib.append(dict(mesh=me, kind=c["kind"], w=w, h=h))
    return lib

def scatter(lib, cam_loc, n, region, seed=3, hmin=14.0, hmax=24.0, kinds=("fir_tree_01", "pine_tree_01"), slope_max=1.3, dist=(30.0, 420.0), haze_d=500.0, minh=-3.0):
    """stand n cards (yaw-only billboards, facing the camera) where region(x, y) is true and the ground is high enough; scale to a tree of hmin..hmax metres"""
    rng = random.Random(seed); cam = Vector(cam_loc); placed = 0; tries = 0; out = []
    pool = [c for c in lib if c["kind"] in kinds]
    while placed < n and tries < n * 40:
        tries += 1; x, y = rng.uniform(-420, 420), rng.uniform(-300, 300)
        if not region(x, y): continue
        z = ground_h(x, y)
        if z < minh: continue
        d = math.hypot(x - cam.x, y - cam.y)
        if not dist[0] < d < dist[1]: continue
        e = 1.0; sx = (ground_h(x + e, y) - ground_h(x - e, y)) / (2 * e); sy = (ground_h(x, y + e) - ground_h(x, y - e)) / (2 * e)
        if math.hypot(sx, sy) > slope_max: continue
        c = rng.choice(pool); s = rng.uniform(hmin, hmax) / c["h"]
        o = bpy.data.objects.new("tc", c["mesh"]); bpy.context.scene.collection.objects.link(o); o.location = (x, y, z - 0.3)
        o.rotation_euler = (0, 0, math.atan2(cam.y - y, cam.x - x) - math.pi / 2); o.scale = (s * (1 if rng.random() < 0.5 else -1), s, s)
        o.color = (rng.uniform(0.75, 1.15), min(1.0, 1 - math.exp(-d / haze_d)) * 0.62, 0, 1); o.visible_shadow = False
        placed += 1; out.append(o)
    return out
