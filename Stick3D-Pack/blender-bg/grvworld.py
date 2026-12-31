# The site of the gravel-vs-concrete railroad Short (style V1.2). Axes (m): trains run +x, rail top z = 0, +y is LEFT when looking along +x.
# HERO line (y = +2.25): wooden ties in sharp granite ballast, drainage ditch (concrete lined) on its outer side. RIVAL line (y = -2.25): smooth concrete slab with
# concrete sleepers cast in, earth ditch outside. Fields with real 3D grass tufts and alpha-cut tree cards all round. One world, many cameras.
import os, sys, math, random
import numpy as np
import bpy, bmesh
from mathutils import Vector, Matrix
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import jetscene as JS, jet as J, kfworld as KW
from jet import mat, lin, tube, loft, finish, V
from kfworld import smooth, fbm, pbr_nodes, macro, TGAUGE
JS.PH = os.path.expanduser(os.environ.get("TUN_PH", "~/.cache/tun_ph"))
YH, YR = 2.25, -2.25                      # line centres
TIE_L, TIE_W, TIE_H, TIE_STEP = 2.6, 0.26, 0.20, 0.6
TIE_Z = -0.27                             # tie centre height (top = -0.17 = rail foot)
BAL = -0.225                              # ballast top between the ties
FORM = -0.70                              # formation (earth under the ballast)

# ---------------------------------------------------------------- ground: formation, ditches, rolling fields, far hills
NEAR = [(-12, -0.95), (-9.5, -0.95), (-8.2, -0.95), (-7.3, -1.10), (-6.6, -1.30), (-5.8, -1.15), (-5.2, -0.80), (-4.6, -0.72), (-3.9, -0.66), (0.3, -0.66), (4.3, -0.70), (5.1, -0.72),
        (5.5, -0.86), (6.0, -1.28), (6.8, -1.30), (7.3, -1.00), (7.9, -0.95), (9.5, -0.95), (12, -0.95)]
_NY = np.array([p[0] for p in NEAR]); _NZ = np.array([p[1] for p in NEAR])
def field(x, y):
    a = abs(y); roll = (fbm(x * 0.012, y * 0.012, 4) - 0.5) * 2.4 * smooth((a - 10) / 30)
    hills = 40.0 * smooth((a - 150) / 230.0) * (0.45 + fbm(x * 0.006, y * 0.006, 9)) * (1.0 if y > 0 else 0.55)
    return -0.95 + roll + hills
VALLEY = None                             # (x centre, half width, depth): a river valley across the line (bridge shot)
def ground(x, y):
    x = np.asarray(x, float); y = np.asarray(y, float); near = np.interp(y, _NY, _NZ); f = np.vectorize(field)(x, y); w = np.vectorize(smooth)((np.abs(y) - 9.5) / 3.0)
    g = near * (1 - w) + f * w
    if VALLEY: xc, wv, dp = VALLEY; g = g - dp * np.exp(-np.abs((x - xc) / wv) ** 4.0)
    return g
def zone(y):
    """1 on the formation, ditches and verges, 0 on the open field"""
    return np.vectorize(lambda v: 1.0 - smooth((abs(v) - 8.5) / 4.0))(np.asarray(y, float))
def _ys():
    d = [round(v, 3) for v in np.arange(-9.6, 9.61, 0.2)]
    out = list(d); y = d[-1]; st = 0.5
    while y < 420: st = min(st * 1.18, 14.0); y += st; out.append(y)
    y = d[0]; st = 0.5
    while y > -420: st = min(st * 1.18, 14.0); y -= st; out.insert(0, y)
    return out
def terrain(x0=-320.0, x1=520.0, step=3.0):
    xs = np.arange(x0, x1 + 1e-6, step); ys = np.array(_ys()); nx, ny = len(xs), len(ys); X, Y = np.meshgrid(xs, ys); Z = ground(X, Y)
    verts = np.stack([X.ravel(), Y.ravel(), Z.ravel()], 1); faces = [(j * nx + i, j * nx + i + 1, (j + 1) * nx + i + 1, (j + 1) * nx + i) for j in range(ny - 1) for i in range(nx - 1)]
    me = bpy.data.meshes.new("terrain"); me.from_pydata(verts.tolist(), [], faces); me.update()
    for p in me.polygons: p.use_smooth = True
    ca = me.color_attributes.new("zone", "FLOAT_COLOR", "POINT"); zz = zone(verts[:, 1]); col = np.stack([zz, zz, zz, np.ones_like(zz)], 1).astype(np.float32); ca.data.foreach_set("color", col.ravel())
    ob = bpy.data.objects.new("terrain", me); bpy.context.scene.collection.objects.link(ob)
    m = bpy.data.materials.new("terrain"); m.use_nodes = True; nt = m.node_tree; b = nt.nodes["Principled BSDF"]
    gc, gr, gn = pbr_nodes(nt, "grass_path_2", 5.0, tint=os.environ.get("GRASS_TINT", "#6d9444")); gc = macro(nt, gc, 0.035, 0.7, 1.2, 1.0); gc = macro(nt, gc, 0.2, 0.88, 1.1, 3.0)
    sc_, sr, sn = pbr_nodes(nt, "brown_mud_03", 3.0, tint="#6b6458"); at = nt.nodes.new("ShaderNodeAttribute"); at.attribute_name = "zone"
    mx = nt.nodes.new("ShaderNodeMix"); mx.data_type = "RGBA"; nt.links.new(at.outputs["Color"], mx.inputs[0]); nt.links.new(gc, mx.inputs[6]); nt.links.new(sc_, mx.inputs[7])
    mr = nt.nodes.new("ShaderNodeMix"); mr.data_type = "FLOAT"; nt.links.new(at.outputs["Color"], mr.inputs[0]); nt.links.new(gr, mr.inputs[2]); nt.links.new(sr, mr.inputs[3])
    nt.links.new(mx.outputs[2], b.inputs["Base Color"]); nt.links.new(mr.outputs[0], b.inputs["Roughness"]); nt.links.new(gn, b.inputs["Normal"]); ob.data.materials.append(m)
    return ob

# ---------------------------------------------------------------- materials
def pbr(name, folder, scale, tint=None, rough=1.0, nstr=1.0, wet=0.0, rot=0.0):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; b = nt.nodes["Principled BSDF"]
    c, r, n = pbr_nodes(nt, folder, scale, rot=rot, tint=tint)
    if rough != 1.0 or wet:
        mm = nt.nodes.new("ShaderNodeMath"); mm.operation = "MULTIPLY"; mm.inputs[1].default_value = rough; nt.links.new(r, mm.inputs[0]); r = mm.outputs[0]
        if wet: mx = nt.nodes.new("ShaderNodeMath"); mx.operation = "MINIMUM"; mx.inputs[1].default_value = 0.5 - 0.35 * wet; nt.links.new(r, mx.inputs[0]); r = mx.outputs[0]
    nt.links.new(c, b.inputs["Base Color"]); nt.links.new(r, b.inputs["Roughness"]); nt.links.new(n, b.inputs["Normal"]); return m
WET = float(os.environ.get("WET", "0.0"))                        # 0 dry day .. 1 soaked night
def conc(tint="#a9a7a1", scale=2.2): return KW.concrete(tint, scale)

# ---------------------------------------------------------------- rails, ties, slab
def rail(name, y, x0, x1, m, step=2.0):
    prof = [(-0.035, 0.0), (0.035, 0.0), (0.035, -0.04), (0.012, -0.05), (0.012, -0.135), (0.075, -0.15), (0.075, -0.17), (-0.075, -0.17), (-0.075, -0.15), (-0.012, -0.135), (-0.012, -0.05), (-0.035, -0.04)]
    rings = [[V((x, y + u, z)) for (u, z) in prof] for x in np.arange(x0, x1 + 1e-6, step)]; return loft(name, rings, [m], closed=True, caps=(True, True), crease=30.0)
def rails(y, x0, x1, name, wet=0.0):
    rm = mat("rail" + name, "#8a8d92", 0.28 - 0.12 * wet, 0.9, grime=0.3)
    for sgn in (-1, 1): rail(f"{name}_r{sgn}", y + sgn * TGAUGE / 2, x0, x1, rm)
def clips(y, x, name):
    """rail fastening on each tie (elastic clip + steel plate)"""
    bm = bmesh.new()
    for xx in x:
        for sgn in (-1, 1):
            yy = y + sgn * TGAUGE / 2
            bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Translation((xx, yy, -0.178)) @ Matrix.Diagonal((0.2, 0.22, 0.012, 1)))
            for dy in (-0.07, 0.07): bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Translation((xx, yy + dy * 1.0 + sgn * 0.0, -0.14)) @ Matrix.Diagonal((0.05, 0.035, 0.06, 1)))
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); me.materials.append(mat("clip", "#5a3320", 0.5, 0.6, grime=0.5)); o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o); return o
def wood_ties(y, x0, x1, name="ties", jitter=0.02, seed=4):
    rnd = random.Random(seed); xs = np.arange(x0 + 0.3, x1, TIE_STEP); bm = bmesh.new()
    for xx in xs:
        bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Translation((xx + rnd.uniform(-jitter, jitter), y + rnd.uniform(-0.03, 0.03), TIE_Z)) @ Matrix.Rotation(rnd.uniform(-0.012, 0.012), 4, "Z") @ Matrix.Diagonal((TIE_W, TIE_L, TIE_H, 1)))
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    m = pbr("tiewood", "weathered_planks", 0.9, tint="#5f4e3d", rough=1.0, nstr=1.0, wet=WET); me.materials.append(m)
    o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o); clips(y, xs, name + "_clips"); return o, xs
def slab(y, x0, x1, name="slab"):
    """ballastless line: a smooth concrete slab with concrete sleepers cast in (tops 2 cm proud), joints every 6.5 m"""
    cm = conc("#92959a", 2.0); bm = bmesh.new(); W = 3.3; top = -0.19; panel = 6.5
    x = x0
    while x < x1:
        xe = min(x1, x + panel - 0.03)
        bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Translation(((x + xe) / 2, y, (top + FORM) / 2)) @ Matrix.Diagonal((xe - x, W, top - FORM, 1))); x += panel
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); me.materials.append(cm)
    for p in me.polygons: p.use_smooth = False
    ob = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(ob)
    bm2 = bmesh.new(); xs = np.arange(x0 + 0.3, x1, 0.65)
    for xx in xs: bmesh.ops.create_cube(bm2, size=1.0, matrix=Matrix.Translation((xx, y, -0.18)) @ Matrix.Diagonal((0.26, 2.6, 0.04, 1)))
    me2 = bpy.data.meshes.new(name + "_slp"); bm2.to_mesh(me2); bm2.free(); me2.materials.append(conc("#9fa2a6", 1.4))
    for p in me2.polygons: p.use_smooth = False
    o2 = bpy.data.objects.new(name + "_slp", me2); bpy.context.scene.collection.objects.link(o2); clips(y, xs, name + "_clips"); return ob, xs
def ballast_bed(x0, x1, name="bed"):
    """base mesh under the stones (cheap far field + the part that is never seen close): hero ballast trapezoid, a narrow gravel strip between the lines, shoulders"""
    m = pbr("ballastbase", "rocky_gravel", 0.5, tint="#585c63", rough=1.0, nstr=1.8, wet=WET)
    prof = [(YH - 2.95, FORM), (YH - 2.75, FORM + 0.01), (YH - 2.0, BAL - 0.03), (YH + 2.0, BAL - 0.03), (YH + 2.75, FORM + 0.01), (YH + 2.95, FORM)]
    xs = [x0, x1]; rings = [[V((x, y, z)) for (y, z) in prof] for x in xs]; a = loft(name, rings, [m], closed=False, crease=60.0)
    prof2 = [(-1.5, FORM + 0.02), (-0.7, FORM + 0.03), (0.3, FORM + 0.03), (0.4, FORM + 0.02)]
    rings = [[V((x, y, z)) for (y, z) in prof2] for x in xs]; loft(name + "2", rings, [m], closed=False, crease=60.0); return a
def ditch_lining(x0, x1):
    """concrete drainage channel on the hero side outer edge (photo 5): a trapezoid slab with rounded edges"""
    cm = conc("#b2b0a8", 1.6); pts = [(5.35, -0.80), (5.95, -1.24), (6.85, -1.26), (7.40, -0.96)]
    bm = bmesh.new()
    for x in (x0, x1):
        pass
    rings = [[V((x, y, z)) for (y, z) in pts] for x in (x0, x1)]; a = loft("lining", rings, [cm], closed=False, crease=60.0)
    return a

# ---------------------------------------------------------------- stones: sharp granite, instanced by geometry nodes
def stone_protos(n=7, seed=3):
    """n angular, flat-faced stones (radius 1) built as convex hulls of random points; colour per instance (blue-grey, grey, pink granite, dark)"""
    m = bpy.data.materials.new("granite"); m.use_nodes = True; nt = m.node_tree; b = nt.nodes["Principled BSDF"]; b.inputs["Roughness"].default_value = max(0.35, 0.82 - 0.4 * WET)
    oi = nt.nodes.new("ShaderNodeObjectInfo"); cr = nt.nodes.new("ShaderNodeValToRGB"); el = cr.color_ramp.elements; el[0].position = 0.0; el[0].color = lin("#2c3036"); el[1].position = 1.0; el[1].color = lin("#6c605b")
    for pos, hx in ((0.25, "#4a515b"), (0.5, "#5d6168"), (0.72, "#6c7075")): e = el.new(pos); e.color = lin(hx)
    nt.links.new(oi.outputs["Random"], cr.inputs["Fac"])
    tc = nt.nodes.new("ShaderNodeTexCoord"); nz = nt.nodes.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 9.0; nz.inputs["Detail"].default_value = 5; nt.links.new(tc.outputs["Object"], nz.inputs["Vector"])
    mx = nt.nodes.new("ShaderNodeMix"); mx.data_type = "RGBA"; mx.blend_type = "MULTIPLY"; mx.inputs[0].default_value = 0.6; nt.links.new(cr.outputs["Color"], mx.inputs[6]); nt.links.new(nz.outputs["Color"], mx.inputs[7])
    nt.links.new(mx.outputs[2], b.inputs["Base Color"])
    rnd = random.Random(seed); out = []
    for k in range(n):
        bm = bmesh.new(); pts = []
        for _ in range(rnd.randint(9, 14)):
            v = Vector((rnd.gauss(0, 1), rnd.gauss(0, 1), rnd.gauss(0, 1))); v.normalize(); pts.append(Vector((v.x * rnd.uniform(0.9, 1.35), v.y * rnd.uniform(0.7, 1.05), v.z * rnd.uniform(0.5, 0.78))) * rnd.uniform(0.85, 1.12))
        for p in pts: bm.verts.new(p)
        bmesh.ops.convex_hull(bm, input=list(bm.verts), use_existing_faces=False)
        for f in bm.faces: f.smooth = False
        me = bpy.data.meshes.new(f"stone{k}"); bm.to_mesh(me); bm.free(); me.materials.append(m); out.append(me)
    return out
def _coll(name):
    c = bpy.data.collections.get(name)
    if not c: c = bpy.data.collections.new(name); bpy.context.scene.collection.children.link(c)
    return c
def carriers(meshes, spots, prefix="stone"):
    """spots[k] = array rows (x, y, z, rx, ry, rz, sx, sy, sz): one point cloud per shape, instanced by geometry nodes"""
    for k, items in enumerate(spots):
        if not len(items): continue
        a = np.asarray(items, np.float32); me = bpy.data.meshes.new(f"{prefix}pts{k}"); me.vertices.add(len(a)); me.vertices.foreach_set("co", a[:, :3].ravel())
        me.attributes.new("rot", "FLOAT_VECTOR", "POINT").data.foreach_set("vector", a[:, 3:6].ravel()); me.attributes.new("scl", "FLOAT_VECTOR", "POINT").data.foreach_set("vector", a[:, 6:9].ravel()); me.update()
        ng = bpy.data.node_groups.new(f"{prefix}{k}", "GeometryNodeTree")
        ng.interface.new_socket("Geometry", in_out="INPUT", socket_type="NodeSocketGeometry"); ng.interface.new_socket("Geometry", in_out="OUTPUT", socket_type="NodeSocketGeometry")
        gi = ng.nodes.new("NodeGroupInput"); go = ng.nodes.new("NodeGroupOutput"); iop = ng.nodes.new("GeometryNodeInstanceOnPoints"); oi = ng.nodes.new("GeometryNodeObjectInfo")
        oi.inputs["Object"].default_value = bpy.data.objects.new(f"{prefix}shape{k}", meshes[k])
        na = ng.nodes.new("GeometryNodeInputNamedAttribute"); na.data_type = "FLOAT_VECTOR"; na.inputs["Name"].default_value = "rot"
        ns = ng.nodes.new("GeometryNodeInputNamedAttribute"); ns.data_type = "FLOAT_VECTOR"; ns.inputs["Name"].default_value = "scl"; er = ng.nodes.new("FunctionNodeEulerToRotation")
        for x, y in ((gi.outputs[0], iop.inputs["Points"]), (oi.outputs["Geometry"], iop.inputs["Instance"]), (na.outputs["Attribute"], er.inputs["Euler"]), (er.outputs["Rotation"], iop.inputs["Rotation"]),
                     (ns.outputs["Attribute"], iop.inputs["Scale"]), (iop.outputs["Instances"], go.inputs[0])): ng.links.new(x, y)
        ob = bpy.data.objects.new(f"{prefix}field{k}", me); _coll(prefix).objects.link(ob); ob.modifiers.new("g", "NODES").node_group = ng
def stone_spots(cells, rnd, nshape, per_m2=420.0, size=(0.022, 0.042), cell=0.5, hmax=0.05, zfun=None, skip=None):
    """cells = list of (x0, x1, y0, y1) boxes; returns spots per shape. z = ballast surface + a little heap; sizes in m (radius)"""
    spots = [[] for _ in range(nshape)]
    for (x0, x1, y0, y1) in cells:
        nx, ny = max(1, int(round((x1 - x0) / cell))), max(1, int(round((y1 - y0) / cell))); dx, dy = (x1 - x0) / nx, (y1 - y0) / ny; k = per_m2 * dx * dy
        for i in range(nx):
            for j in range(ny):
                n = int(k) + (1 if rnd.random() < k - int(k) else 0)
                for _ in range(n):
                    x = x0 + (i + rnd.random()) * dx; y = y0 + (j + rnd.random()) * dy
                    if skip and skip(x, y): continue
                    s = rnd.uniform(*size); z = (zfun(x, y) if zfun else BAL) + rnd.uniform(-0.012, hmax) * 0.5 - s * 0.25
                    spots[rnd.randrange(nshape)].append((x, y, z, rnd.uniform(-0.5, 0.5), rnd.uniform(-0.5, 0.5), rnd.uniform(0, 6.283), s * rnd.uniform(0.85, 1.25), s * rnd.uniform(0.8, 1.15), s * rnd.uniform(0.7, 1.0)))
    return spots
def hero_surface(x, y):
    """top of the hero ballast: flat within +-2.0 of the line, then a 1:1.7 shoulder down to the formation; crib ballast sits a little under the tie tops"""
    d = abs(y - YH)
    return BAL if d <= 2.0 else max(FORM + 0.04, BAL - (d - 2.0) * 0.58)
def ballast_stones(x0, x1, rnd=None, per_m2=420.0, near_x=None, far_per_m2=None, cell=0.5):
    """stones on the hero ballast and the strip between the lines; `near_x`=(a, b) gets the full density, the rest a thinner cover"""
    rnd = rnd or random.Random(11); meshes = stone_protos(); cells = []
    ycuts = [(YH - 2.9, YH + 2.9)]
    for (ya, yb) in ycuts:
        cells.append((x0, x1, ya, yb))
    sp = stone_spots(cells, rnd, len(meshes), per_m2=per_m2, zfun=hero_surface, cell=cell)
    mid = stone_spots([(x0, x1, -0.7, 0.35)], rnd, len(meshes), per_m2=per_m2 * 0.7, zfun=lambda x, y: FORM + 0.05, cell=cell)
    for k in range(len(meshes)): sp[k] += mid[k]
    carriers(meshes, sp, "stone"); return meshes

# ---------------------------------------------------------------- catenary, poles
def catenary(x0, x1, spacing=48.0, rival=True):
    steel = KW.steel("#6d7378", 0.55); wire = KW.steel("#2d3033", 0.5)
    for x in np.arange(math.ceil(x0 / spacing) * spacing, x1, spacing):
        for y, sg in ((8.6, 1), (-5.8, -1)) if rival else ((8.6, 1),):
            zb = float(ground(x, y)); tube("mast", V((x, y, zb)), V((x, y, 8.2)), 0.15, steel, n=6); tube("arm", V((x, y, 7.4)), V((x, YH if sg > 0 else YR, 7.4)), 0.06, steel, n=6)
    for yy in ((YH, YR) if rival else (YH,)):
        prev = None
        for x in np.arange(x0, x1 + 1e-6, 6.0):
            p = V((x, yy, 5.0))
            if prev is not None:
                tube("cw", prev, p, 0.014, wire, n=4); tube("mw", V((prev.x, yy, 6.35)), V((p.x, yy, 6.35)), 0.011, wire, n=4)
                if int(round(x)) % 48 < 6: tube("dr", p, V((p.x, yy, 6.35)), 0.025, wire, n=4)
            prev = p
def lineside(x0, x1):
    """small lineside kit so the verge is not empty: concrete cable trough on the rival side, marker posts, a few weeds/stones"""
    cm = conc("#a4a29a", 1.6)
    for x in np.arange(math.ceil(x0 / 100) * 100, x1, 100.0):
        J.box("post", (x, -4.9, -0.25), (0.14, 0.14, 1.1), cm, bevel=0.01)
    return None
