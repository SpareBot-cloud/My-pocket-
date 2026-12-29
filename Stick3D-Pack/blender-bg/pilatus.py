# Pilatus rack railway models for the sideways-gripping mountain train Short (real-shaped models, never boxes).
#   track(x0, x1)     800 mm track on steel ties with Locher's flat double-sided toothed rail bolted on a centre beam
#   gearset(x)        two horizontal cogwheels, one each side of the toothed rail, with the smooth guide disc under each one
#   classic_car()     red 1937-style railcar (Arghya's photos of cars 26 and 28): leaning body, saw-tooth arched windows, grey roof, pantograph
#   modern_car()      2023 railcar (photos of car 41): red rounded frame round black glass doors, black windscreen, light bar, open coupler bay
# Axes (metres, TRACK frame): +x uphill along the rails, +y left, +z square to the track, rail top z = 0. Parent everything to an empty and
# pitch that empty by -atan(grade) about y to put it on the mountain; "upright" lines of the classic car lean by LEAN so they stand plumb there.
# Real figures: gauge 0.8 m, grade 48 %, modern car 12.344 x 2.13 x 3.353 m, wheels 0.4 m (Stadler data sheet); classic car ~10.4 m.
# The rack pitch 85.7 mm and the gear sizes are fitted to the photos.  python pilatus.py out.blend -> reusable model file
import math, os, sys
import bpy, bmesh
from mathutils import Vector, Matrix
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from jet import mat, lin, box, tube, revolve, loft, finish, V

GRADE = 0.48; SLOPE = math.atan(GRADE); LEAN = math.tan(math.radians(23.0))
FONT = "/usr/share/fonts/opentype/inter/InterDisplay-Bold.otf"
# ---- Locher rack numbers (one place, so gears and rail always mesh) ----
PITCH = 0.0857; MOD = PITCH / math.pi; NT = 15; R_P = NT * MOD / 2; HA, HD = 0.85 * MOD, 1.08 * MOD; PA = math.radians(20)
RACK_W = 0.085                      # centre line of the rail to the pitch line of its teeth
GEAR_Y = RACK_W + R_P               # cogwheel axis from the track centre
R_DISC = R_P + 0.027                # guide disc: reaches in UNDER the teeth of the rail
BEAM_W = GEAR_Y - R_DISC - 0.006    # half width of the beam that carries the toothed rail: the disc rolls along it
Z_RACK = (0.052, 0.098); Z_GEAR = (0.049, 0.101); Z_DISC = (0.014, 0.043); BACKLASH = 0.0016
WHEEL_R = 0.20; RAIL_Y = 0.425      # rail head centre (0.8 m between the inner faces)

# ---------- materials ----------
def _nodes(m): nt = m.node_tree; return nt, nt.nodes["Principled BSDF"], next(n for n in nt.nodes if n.type == "OUTPUT_MATERIAL")
def _n(nt, kind, **kw):
    n = nt.nodes.new(kind)
    for k, v in kw.items(): n.inputs[k].default_value = v
    return n
def _noise(nt, vec, scale, detail=5.0, rough=0.55):
    n = _n(nt, "ShaderNodeTexNoise", Scale=scale, Detail=detail, Roughness=rough); nt.links.new(vec, n.inputs["Vector"]); return n.outputs["Fac"]
def _rng(nt, v, a, b, c=0.0, d=1.0):
    n = _n(nt, "ShaderNodeMapRange"); n.interpolation_type = "SMOOTHSTEP"
    for k, x in (("From Min", a), ("From Max", b), ("To Min", c), ("To Max", d)): n.inputs[k].default_value = x
    nt.links.new(v, n.inputs["Value"]); return n.outputs[0]
def _mix(nt, f, a, b):
    n = nt.nodes.new("ShaderNodeMix"); n.data_type = "RGBA"
    for s, i in ((f, 0), (a, 6), (b, 7)):
        if isinstance(s, (tuple, list)): n.inputs[i].default_value = s
        elif isinstance(s, float): n.inputs[i].default_value = s
        else: nt.links.new(s, n.inputs[i])
    return n.outputs[2]
def _edge(nt, r=0.004):
    """1 on worn edges, 0 on flats (difference between the bevelled and the true normal)"""
    bv = _n(nt, "ShaderNodeBevel", Radius=r); bv.samples = 4; g = nt.nodes.new("ShaderNodeNewGeometry")
    d = nt.nodes.new("ShaderNodeVectorMath"); d.operation = "DOT_PRODUCT"; nt.links.new(bv.outputs[0], d.inputs[0]); nt.links.new(g.outputs["Normal"], d.inputs[1])
    return _rng(nt, d.outputs["Value"], 0.995, 0.90), bv.outputs[0]

def iron(name, base, worn, rough=(0.28, 0.62), metal=0.85, scale=22.0, edge=0.004, bump=0.35, rust=0.0):
    """oily, scuffed steel: blotchy roughness, bright worn edges, fine pitting, optional rust"""
    if name in bpy.data.materials: return bpy.data.materials[name]
    m = bpy.data.materials.new(name); m.use_nodes = True; nt, b, out = _nodes(m); tc = nt.nodes.new("ShaderNodeTexCoord").outputs["Object"]
    n1 = _noise(nt, tc, scale, 7); n2 = _noise(nt, tc, scale * 0.28, 5); e, nrm = _edge(nt, edge)
    col = _mix(nt, _rng(nt, n2, 0.35, 0.7), lin(base), tuple(c * 0.45 for c in lin(base)[:3]) + (1,))
    if rust: col = _mix(nt, _rng(nt, n1, 0.62 - 0.25 * rust, 0.80 - 0.2 * rust), col, lin("#5a3420"))
    em = nt.nodes.new("ShaderNodeMath"); em.operation = "MULTIPLY"; nt.links.new(e, em.inputs[0]); nt.links.new(_rng(nt, n1, 0.25, 0.6, 0.35, 1.0), em.inputs[1])
    nt.links.new(_mix(nt, em.outputs[0], col, lin(worn)), b.inputs["Base Color"])
    nt.links.new(_rng(nt, n1, 0.3, 0.7, *rough), b.inputs["Roughness"]); b.inputs["Metallic"].default_value = metal
    bp = _n(nt, "ShaderNodeBump", Strength=bump, Distance=0.002); nt.links.new(n1, bp.inputs["Height"]); nt.links.new(nrm, bp.inputs["Normal"]); nt.links.new(bp.outputs[0], b.inputs["Normal"])
    return m

def car_paint(name, color, dirt=0.35, rough=0.2):
    """glossy red railcar paint: clear coat, slightly uneven sheet metal, road dirt low down (object z), dust streaks"""
    if name in bpy.data.materials: return bpy.data.materials[name]
    m = bpy.data.materials.new(name); m.use_nodes = True; nt, b, out = _nodes(m); tc = nt.nodes.new("ShaderNodeTexCoord").outputs["Object"]
    sp = nt.nodes.new("ShaderNodeSeparateXYZ"); nt.links.new(tc, sp.inputs[0])
    low = _rng(nt, sp.outputs["Z"], 1.35, 0.5); n = _noise(nt, tc, 3.0, 8)
    f = nt.nodes.new("ShaderNodeMath"); f.operation = "MULTIPLY"; nt.links.new(low, f.inputs[0]); nt.links.new(_rng(nt, n, 0.38, 0.72, 0.0, dirt), f.inputs[1])
    nt.links.new(_mix(nt, f.outputs[0], lin(color), lin("#6b5a4a")), b.inputs["Base Color"])
    nt.links.new(_rng(nt, n, 0.3, 0.75, rough, rough + 0.14), b.inputs["Roughness"]); b.inputs["Coat Weight"].default_value = 0.9; b.inputs["Coat Roughness"].default_value = 0.035
    wv = _noise(nt, tc, 1.1, 1.0); bp = _n(nt, "ShaderNodeBump", Strength=0.16, Distance=0.03); nt.links.new(wv, bp.inputs["Height"]); nt.links.new(bp.outputs[0], b.inputs["Normal"]); nt.links.new(bp.outputs[0], b.inputs["Coat Normal"])
    return m

def window_glass(name="pglass", tint="#0d1518", see=0.84, mirror=0.20):
    """thin real window: mirrors the sky at shallow angles, shows the cabin through it"""
    if name in bpy.data.materials: return bpy.data.materials[name]
    m = bpy.data.materials.new(name); m.use_nodes = True; nt, b, out = _nodes(m); nt.nodes.remove(b)
    gl = _n(nt, "ShaderNodeBsdfGlossy", Roughness=0.015); gl.inputs["Color"].default_value = (0.95, 0.98, 1, 1)
    tr = nt.nodes.new("ShaderNodeBsdfTransparent"); c = lin(tint); tr.inputs[0].default_value = tuple(c[i] * (1 - see) + see for i in range(3)) + (1,)
    fr = _n(nt, "ShaderNodeFresnel", IOR=1.55); mx = nt.nodes.new("ShaderNodeMixShader")
    ad = nt.nodes.new("ShaderNodeMath"); ad.operation = "MULTIPLY_ADD"; ad.use_clamp = True; ad.inputs[1].default_value = mirror; ad.inputs[2].default_value = 0.03; nt.links.new(fr.outputs[0], ad.inputs[0])
    nt.links.new(ad.outputs[0], mx.inputs[0]); nt.links.new(tr.outputs[0], mx.inputs[1]); nt.links.new(gl.outputs[0], mx.inputs[2]); nt.links.new(mx.outputs[0], out.inputs["Surface"]); return m

GREASE = lambda: iron("grease_iron", "#17130f", "#8d9096", (0.22, 0.6), 0.75, 26, 0.0035, 0.5)
RACKM = lambda: iron("rack_steel", "#2b231d", "#aab0b8", (0.25, 0.55), 0.9, 30, 0.0045, 0.45, rust=0.25)
RAILM = lambda: iron("rail_side", "#3a271d", "#7d6d60", (0.5, 0.8), 0.45, 24, 0.003, 0.5, rust=0.6)
RAILTOP = lambda: iron("rail_top", "#a9aeb4", "#e6eaee", (0.12, 0.3), 1.0, 60, 0.003, 0.08)
TIEM = lambda: iron("tie_iron", "#2a201a", "#6d625a", (0.55, 0.85), 0.4, 18, 0.004, 0.6, rust=0.5)
GEARM = lambda: iron("gear_steel", "#a98f5c", "#f1e2b4", (0.16, 0.36), 1.0, 40, 0.003, 0.15)
DISCM = lambda: iron("disc_steel", "#8f979f", "#eef2f6", (0.12, 0.3), 1.0, 55, 0.003, 0.08)
UNDER = lambda: iron("under_iron", "#1b1c1e", "#565a5e", (0.4, 0.75), 0.5, 14, 0.004, 0.4)
GREYF = lambda: iron("frame_grey", "#55595c", "#8b9094", (0.45, 0.7), 0.35, 12, 0.004, 0.3)

# ---------- shape helpers ----------
def fillet(pts, r, n=6):
    """round the corners of a closed 2D polygon; r = one radius or one per corner"""
    out = []; k = len(pts)
    for i, p in enumerate(pts):
        p = Vector(p); a = Vector(pts[i - 1]) - p; b = Vector(pts[(i + 1) % k]) - p; ri = r[i] if isinstance(r, (list, tuple)) else r
        if ri <= 1e-6: out.append(tuple(p)); continue
        a_, b_ = a.normalized(), b.normalized(); half = 0.5 * a_.angle(b_); t = min(ri / math.tan(half), 0.49 * a.length, 0.49 * b.length)
        p0, p2 = p + a_ * t, p + b_ * t
        for j in range(n + 1):
            u = j / n; out.append(tuple(p0 * (1 - u) ** 2 + p * (2 * u * (1 - u)) + p2 * u * u))
    return out

def panel(name, outer, holes, m, thick, M, bevel=0.0, res=2):
    """flat sheet with real cut-outs: 2D outline + hole outlines, extruded by `thick` (centred), edges rounded, then mapped by the matrix M"""
    cu = bpy.data.curves.new(name, "CURVE"); cu.dimensions = "2D"; cu.fill_mode = "BOTH"; cu.extrude = max(1e-4, thick / 2 - bevel); cu.bevel_depth = bevel; cu.bevel_resolution = res; cu.offset = -bevel
    for pts in [outer] + list(holes):
        s = cu.splines.new("POLY"); s.points.add(len(pts) - 1); s.use_cyclic_u = True
        for q, p in zip(s.points, pts): q.co = (p[0], p[1], 0, 1)
    tmp = bpy.data.objects.new(name, cu); bpy.context.scene.collection.objects.link(tmp); dg = bpy.context.evaluated_depsgraph_get()
    me = bpy.data.meshes.new_from_object(tmp.evaluated_get(dg)); bpy.data.objects.remove(tmp); bpy.data.curves.remove(cu)
    bm = bmesh.new(); bm.from_mesh(me); bpy.data.meshes.remove(me); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5)
    for v in bm.verts: v.co = M @ v.co
    return finish(name, bm, [m] if not isinstance(m, list) else m, crease=35.0)

def frame3(o, e1, e2, e3=None):
    e1, e2 = V(e1), V(e2); e3 = V(e3) if e3 else e1.cross(e2).normalized()
    return Matrix(((e1.x, e2.x, e3.x, o[0]), (e1.y, e2.y, e3.y, o[1]), (e1.z, e2.z, e3.z, o[2]), (0, 0, 0, 1)))

def text(name, s, size, m, M, align="CENTER", depth=0.0015, squeeze=1.0):
    cu = bpy.data.curves.new(name, "FONT"); cu.body = s; cu.size = size; cu.align_x = align; cu.align_y = "CENTER"; cu.extrude = depth
    if os.path.exists(FONT): cu.font = bpy.data.fonts.load(FONT, check_existing=True)
    tmp = bpy.data.objects.new(name, cu); bpy.context.scene.collection.objects.link(tmp); me = bpy.data.meshes.new_from_object(tmp.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    bpy.data.objects.remove(tmp); bm = bmesh.new(); bm.from_mesh(me); S = Matrix.Diagonal((squeeze, 1, 1, 1))
    for v in bm.verts: v.co = M @ (S @ v.co)
    return finish(name, bm, [m], smooth=False)

def prism(name, sec, x0, x1, m, mat_fn=None):
    """a (y, z) outline run along x: rails, beams, channels"""
    return loft(name, [[V((x, y, z)) for y, z in sec] for x in (x0, x1)], m if isinstance(m, list) else [m], mat_fn=mat_fn, crease=25.0)

def cyl(bm, c, r, h, n=6, axis="Z", r2=None):
    R = Matrix.Identity(4) if axis == "Z" else Matrix.Rotation(math.pi / 2, 4, "X" if axis == "Y" else "Y")
    bmesh.ops.create_cone(bm, cap_ends=True, segments=n, radius1=r, radius2=r if r2 is None else r2, depth=h, matrix=Matrix.Translation(c) @ R)
def cube(bm, c, s): bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Translation(c) @ Matrix.Diagonal((*s, 1)))

class Kit:
    """collects the parts of one model under a root empty"""
    def __init__(s, name): s.root = bpy.data.objects.new(name, None); bpy.context.scene.collection.objects.link(s.root); s.parts = []; s.wheels = []; s.gears = []
    def __call__(s, *obs):
        for o in obs:
            if o.parent is None: o.parent = s.root
            s.parts.append(o)
        return obs[0]

# ---------- Locher rack ----------
def rack_profile(x0, x1, shrink=0.0):
    """outline of the double-sided toothed bar seen from above; a tooth is centred on every multiple of PITCH"""
    ta = math.tan(PA); half = PITCH / 4 - BACKLASH / 2; tip, root = half - HA * ta, half + HD * ta
    k0, k1 = math.ceil(x0 / PITCH + 0.5), math.floor(x1 / PITCH - 0.5); side = [(x0, RACK_W - HD)]
    for k in range(k0, k1 + 1):
        c = k * PITCH; side += [(c - root, RACK_W - HD), (c - tip, RACK_W + HA), (c + tip, RACK_W + HA), (c + root, RACK_W - HD)]
    side.append((x1, RACK_W - HD)); return side + [(x, -y) for x, y in reversed(side)]

def gear_outline(z=NT):
    """true involute cogwheel (20 deg), first tooth GAP centre on angle 0"""
    rb, ra, rf = R_P * math.cos(PA), R_P + HA, R_P - HD; inv = lambda a: math.tan(a) - a
    half = (PITCH / 2 - BACKLASH) / (2 * R_P); pts = []
    for i in range(z):
        c = 2 * math.pi * (i + 0.5) / z; fl = []
        for j in range(8):
            r = max(rb, rf) + (ra - max(rb, rf)) * j / 7; a = math.acos(min(1, rb / r)); fl.append((r, half + inv(PA) - inv(a)))
        if rf < rb: fl.insert(0, (rf, fl[0][1] + 0.012))
        pts += [(r * math.cos(c - t), r * math.sin(c - t)) for r, t in fl] + [(ra * math.cos(c), ra * math.sin(c))] + [(r * math.cos(c + t), r * math.sin(c + t)) for r, t in reversed(fl)]
    return pts

def gear_angle(s, side):
    """rotation (about +z) of the cogwheel on side +1 (left) or -1 (right) when the car stands at x = s, so the teeth always fall in the gaps"""
    base = -math.pi / 2 if side > 0 else math.pi / 2       # direction from the cogwheel to the rail; its tooth gap must face a rail tooth when s = k * PITCH
    return base - side * s / R_P

def track(x0, x1, name="trk", tie=0.75, bed=True):
    K = Kit(name); G, RK, RS, RT, TI = GREASE(), RACKM(), RAILM(), RAILTOP(), TIEM()
    # toothed bar in ~2.4 m lengths with thin joints, bolt heads down the middle
    n = max(1, round((x1 - x0) / (28 * PITCH))); step = 28 * PITCH; a = math.floor(x0 / step) * step
    while a < x1:
        lo, hi = max(a, x0) + 0.0015, min(a + step, x1) - 0.0015
        if hi - lo > 2 * PITCH: K(panel(name + "_rack", rack_profile(lo, hi), [], RK, Z_RACK[1] - Z_RACK[0], Matrix.Translation((0, 0, sum(Z_RACK) / 2)), bevel=0.0022))
        a += step
    # centre beam under the bar (narrow, so the guide discs can reach in under the teeth) on a wide foot
    w = BEAM_W; K(prism(name + "_beam", [(-w, Z_RACK[0]), (-w, -0.085), (-0.11, -0.095), (-0.11, -0.115), (0.11, -0.115), (0.11, -0.095), (w, -0.085), (w, Z_RACK[0])], x0, x1, G))
    # flat-bottom rails
    sec = [(-0.026, -0.004), (-0.021, 0.0), (0.021, 0.0), (0.026, -0.004), (0.026, -0.024), (0.008, -0.034), (0.007, -0.088), (0.045, -0.100), (0.045, -0.108), (-0.045, -0.108), (-0.045, -0.100), (-0.007, -0.088), (-0.008, -0.034), (-0.026, -0.024)]
    for sy in (-1, 1): K(loft(name + "_rail", [[V((x, sy * RAIL_Y + y, z)) for y, z in sec] for x in (x0, x1)], [RS, RT], mat_fn=lambda i, j: 1 if j in (0, 1, 2) else 0, crease=25.0))
    # rolled steel ties with clamps and bolts; everything in two meshes
    bt, bb = bmesh.new(), bmesh.new(); x = math.ceil(x0 / tie) * tie
    while x < x1:
        for dx in (-0.055, 0.055): cube(bt, (x + dx, 0, -0.150), (0.012, 1.24, 0.085))
        cube(bt, (x, 0, -0.112), (0.122, 1.24, 0.010))
        for sy in (-1, 1):
            for d in (-1, 1):
                cube(bt, (x, sy * RAIL_Y + d * 0.052, -0.094), (0.075, 0.042, 0.022)); cyl(bb, (x, sy * RAIL_Y + d * 0.060, -0.072), 0.014, 0.024); cyl(bb, (x, sy * RAIL_Y + d * 0.060, -0.056), 0.008, 0.016, 10)
            cube(bt, (x, sy * 0.088, -0.080), (0.13, 0.05, 0.03)); cyl(bb, (x - 0.035, sy * 0.090, -0.056), 0.015, 0.022); cyl(bb, (x + 0.035, sy * 0.090, -0.056), 0.015, 0.022)
        x += tie
    x = math.ceil(x0 / (6 * PITCH)) * 6 * PITCH + PITCH
    while x < x1 - 0.05: cyl(bb, (x, 0, Z_RACK[1] + 0.001), 0.024, 0.005, 20); cyl(bb, (x, 0, Z_RACK[1] + 0.012), 0.0165, 0.018); x += 6 * PITCH
    K(finish(name + "_ties", bt, [TI], crease=30.0)); K(finish(name + "_bolts", bb, [RACKM()], crease=30.0)); return K

def gearset(x, name="gs", s=0.0, housing=True, K=None):
    """the pair of sideways cogwheels at x; s = distance driven (turns them). Each gear = teeth + web holes + hub + shaft + guide disc on one empty"""
    K = K or Kit(name); GM, DM, U = GEARM(), DISCM(), UNDER(); ang = lambda k, r: (r * math.cos(k), r * math.sin(k))
    for sy in (-1, 1):
        e = bpy.data.objects.new(f"{name}_g{'L' if sy > 0 else 'R'}", None); bpy.context.scene.collection.objects.link(e); e.parent = K.root; e.location = (x, sy * GEAR_Y, 0); e.rotation_euler = (0, 0, gear_angle(s + x, sy)); e["side"] = sy; e["x"] = x; K.gears.append(e)
        holes = [[(0.118 * math.cos(2 * math.pi * k / 6) + 0.026 * math.cos(t * math.pi / 10), 0.118 * math.sin(2 * math.pi * k / 6) + 0.026 * math.sin(t * math.pi / 10)) for t in range(20)] for k in range(6)]
        zg = Z_GEAR; g = panel(f"{name}_teeth", gear_outline(), [], GM, zg[1] - zg[0], Matrix.Translation((0, 0, sum(zg) / 2)), bevel=0.0018); g.parent = e; K.parts.append(g)
        # raised rim, sunk web with lightening cups, hub, nut and shaft going up into the gearbox
        for nm, prof, m_ in ((f"{name}_rim", [(zg[1] - .001, 0.176), (zg[1] + .010, 0.172), (zg[1] + .010, 0.156), (zg[1] - .001, 0.152)], GM), (f"{name}_hub", [(zg[1] - .001, 0.082), (zg[1] + .034, 0.076), (zg[1] + .040, 0.070), (zg[1] + .040, 0.045)], GM), (f"{name}_shaft", [(zg[1], 0.043), (0.40, 0.043)], DM),
                             (f"{name}_disc", [(Z_DISC[0], 0.0005), (Z_DISC[0], R_DISC - 0.006), (Z_DISC[0] + 0.005, R_DISC), (Z_DISC[1] - 0.004, R_DISC), (Z_DISC[1], R_DISC - 0.004), (Z_DISC[1], 0.10), (zg[0] + .002, 0.10)], DM)):
            o = revolve(nm, prof, m_, n=72, axis="z", close=True, crease=30.0); o.parent = e; K.parts.append(o)
        bm = bmesh.new()
        for k in range(8): cyl(bm, (*ang(2 * math.pi * k / 8, 0.128), zg[1] + 0.007), 0.012, 0.016)
        o = finish(f"{name}_gb", bm, [UNDER()], crease=30.0); o.parent = e; K.parts.append(o)
        if housing:   # bearing block that holds the shaft, bolted to the cross beam
            K(revolve(f"{name}_brg", [(0.185, 0.050), (0.185, 0.105), (0.200, 0.112), (0.262, 0.112), (0.275, 0.098), (0.36, 0.090)], U, n=40, axis="z", c=(x, sy * GEAR_Y, 0), close=True, crease=30.0))
            bm = bmesh.new()
            for k in range(6): cyl(bm, (x + 0.095 * math.cos(math.pi * k / 3), sy * GEAR_Y + 0.095 * math.sin(math.pi * k / 3), 0.268), 0.011, 0.02)
            K(finish(f"{name}_bb", bm, [GREYF()], crease=30.0))
    if housing:
        K(box(f"{name}_cross", (x, 0, 0.325), (0.26, 0.86, 0.10), U, bevel=0.018)); K(box(f"{name}_box", (x, 0, 0.43), (0.34, 0.52, 0.16), U, bevel=0.03))
        K(revolve(f"{name}_mot", [(-0.34, 0.02), (-0.34, 0.13), (-0.32, 0.145), (-0.02, 0.145), (0.0, 0.10)], GREYF(), n=36, axis="x", c=(x - 0.15, 0, 0.47), close=True, crease=30.0))
    return K

def drive(K, s):
    """move a car by s: turn every wheel and cogwheel to match (the caller moves the root by the same s)"""
    for e in K.gears: e.rotation_euler = (0, 0, gear_angle(s + e["x"], e["side"]))
    for w in K.wheels: w.rotation_euler = (0, s / WHEEL_R, 0)

def axle(K, x, name="ax"):
    """a pair of flanged wheels on an axle (one empty, so it spins)"""
    e = bpy.data.objects.new(name, None); bpy.context.scene.collection.objects.link(e); e.parent = K.root; e.location = (x, 0, WHEEL_R); K.wheels.append(e); W, U = RAILTOP(), UNDER()
    for sy in (-1, 1):
        r = WHEEL_R; prof = [(0.468, 0.03), (0.468, 0.062), (0.462, 0.066), (0.452, 0.15), (0.466, 0.155), (0.468, r - 0.006), (0.462, r - 0.002), (0.400, r), (0.394, r + 0.010), (0.388, r + 0.021), (0.376, r + 0.022), (0.370, r + 0.012), (0.372, 0.155), (0.396, 0.145), (0.398, 0.07), (0.36, 0.066), (0.36, 0.03)]
        o = revolve(name + "_w", [(sy * a, q) for a, q in prof], W, n=56, axis="y", close=True, crease=30.0, mats=[W, U]); o.parent = e; K.parts.append(o)
        for p in o.data.polygons:
            c = p.center; rr = math.hypot(c.x, c.z)
            if rr < 0.156: p.material_index = 1
    o = tube(name + "_a", (0, -0.40, 0), (0, 0.40, 0), 0.036, U, n=20); o.parent = e; K.parts.append(o); return e

# ---------- classic red railcar ----------
def classic_car(name="car", number="28", s=0.0, L=10.4):
    K = Kit(name); RED, GRY, U = car_paint("car_red", "#c80f12"), mat("roofgrey", "#5d666c", 0.45, 0.1, grime=0.6), UNDER()
    DG = mat("skirtgrey", "#3a3f43", 0.5, 0.15, grime=0.5); GL = window_glass(); WH = mat("letter", "#f4f4f0", 0.35); BLK = mat("blktrim", "#0c0d0e", 0.4, 0.0, coat=0.4); IN = mat("cream", "#d9cdb2", 0.6); WOOD = mat("benchwood", "#8a5a2c", 0.45, 0.0, coat=0.4)
    Hb, Ht, W, We, C = 0.62, 2.86, 1.09, 0.87, 1.22       # body bottom / roof line (square to the track), half width of sides / of the ends, length of the tapered cab
    up = V((LEAN, 0, 1)); P = lambda x, y, h: V((x + h * LEAN, y, h)); x0, x1 = 0.0, L
    # --- sides: five compartments, each a pair of arched windows whose sill climbs toward the valley (saw-tooth line in the photos)
    xs = x0 + C; Ls = L - 2 * C; cw = Ls / 5
    for sy in (-1, 1):
        M = frame3((xs, sy * W, 0), (1, 0, 0), up, (0, sy, 0)); holes = []; r_in = []
        for i in range(5):
            a, b = i * cw + 0.10, (i + 1) * cw - 0.10; mid = (a + b) / 2; sill = lambda q: 2.06 - 0.44 * (q - a); top = 2.60
            for (p, q, rr) in ((a, mid - 0.025, [0.04, 0.03, 0.04, 0.13]), (mid + 0.025, b, [0.03, 0.04, 0.26, 0.04])):
                w2 = [(p, sill(p)), (q, sill(q)), (q, top), (p, top)]; h = fillet(w2, rr); holes.append(h); r_in.append(h)
        K(panel(f"{name}_side", [(0, Hb), (Ls, Hb), (Ls, Ht), (0, Ht)], holes, RED, 0.035, M, bevel=0.006))
        for h in r_in:   # rubber seal ring and the pane
            cx, cy = sum(p[0] for p in h) / len(h), sum(p[1] for p in h) / len(h); sh = [(cx + (p[0] - cx) * 0.955, cy + (p[1] - cy) * 0.965) for p in h]
            K(panel(f"{name}_seal", h, [sh], BLK, 0.020, M, bevel=0.002)); K(panel(f"{name}_pane", h, [], GL, 0.004, M))
        for i in range(6): K(tube(f"{name}_seam", P(xs + i * cw, sy * (W + 0.0175), Hb), P(xs + i * cw, sy * (W + 0.0175), Ht), 0.0045, BLK, n=6))
        for i in range(5):   # door edge, handle and the stepped trim line under each compartment
            xa = xs + i * cw; K(tube(f"{name}_seam", P(xa + cw * .5, sy * (W + 0.0175), Hb), P(xa + cw * .5, sy * (W + 0.0175), 1.62), 0.0035, BLK, n=6))
            K(tube(f"{name}_trim", P(xa + 0.02, sy * (W + 0.02), Hb + 0.62), P(xa + cw - 0.02, sy * (W + 0.02), Hb + 0.10), 0.006, RED, n=6))
            K(tube(f"{name}_hnd", P(xa + cw * .5 + 0.07, sy * (W + 0.045), 1.50), P(xa + cw * .5 + 0.19, sy * (W + 0.045), 1.455), 0.011, mat("chromeh", "#d5d9dd", 0.15, 1.0), n=8))
        ln = "48%  STEEPEST COGWHEEL RAILWAY IN THE WORLD"; Mt = frame3((L / 2, sy * (W + 0.021), 0), (-sy, 0, 0), up, (0, sy, 0)) @ Matrix.Translation((0, 0.80, 0)); Mt = Mt if sy > 0 else frame3((L / 2, sy * (W + 0.021), 0), (1, 0, 0), up, (0, sy, 0)) @ Matrix.Translation((0, 0.80, 0))
        K(text(f"{name}_txt", ln, 0.21, WH, Mt, squeeze=0.95))
    # --- tapered cabs and ends
    for end, sx in ((x0, -1), (x1, 1)):
        for sy in (-1, 1):
            a, b = V((end - sx * C, sy * W, 0)), V((end, sy * We, 0)); d = b - a; ln = d.length; M = frame3(a, d.normalized(), up, V((0, 0, 1)).cross(d).normalized() * (sy * -sx) * -1)
            h = fillet([(0.20, 1.72), (ln - 0.16, 1.60), (ln - 0.16, 2.56), (0.20, 2.56)], [0.05, 0.05, 0.10, 0.22])
            K(panel(f"{name}_cheek", [(0, Hb), (ln, Hb), (ln, Ht), (0, Ht)], [h], RED, 0.035, M, bevel=0.006)); K(panel(f"{name}_pane", h, [], GL, 0.004, M)); hc = [(0.5 * ln + (p[0] - .5 * ln) * .93, 2.08 + (p[1] - 2.08) * .96) for p in h]; K(panel(f"{name}_seal", h, [hc], BLK, 0.02, M, bevel=0.002))
            K(tube(f"{name}_post", P(end, sy * We, Hb), P(end, sy * We, Ht), 0.032, RED, n=18)); K(tube(f"{name}_post2", P(end - sx * C, sy * (W - 0.006), Hb), P(end - sx * C, sy * (W - 0.006), Ht), 0.026, RED, n=14))
        M = frame3((end, 0, 0), (0, 1, 0), up, (sx, 0, 0)); hs = [fillet([(q * 0.045, 1.70), (q * 0.80, 1.70), (q * 0.80, 2.62), (q * 0.045, 2.62)], 0.055) for q in (-1, 1)]
        K(panel(f"{name}_front", [(-We, Hb), (We, Hb), (We, Ht), (-We, Ht)], hs, RED, 0.035, M, bevel=0.006))
        for h in hs:
            cx = sum(p[0] for p in h) / len(h); K(panel(f"{name}_pane", h, [], GL, 0.004, M)); K(panel(f"{name}_seal", h, [[(cx + (p[0] - cx) * .95, 2.16 + (p[1] - 2.16) * .96) for p in h]], BLK, 0.022, M, bevel=0.002))
        f = lambda y, h, off=0.0: P(end + sx * (0.0175 + off), y, h)
        K(tube(f"{name}_mid", f(0, Hb), f(0, 1.68), 0.004, BLK, n=6)); K(tube(f"{name}_wip", f(-0.42, 1.74, .02), f(-0.12, 2.36, .02), 0.008, BLK, n=6)); K(tube(f"{name}_wip", f(0.42, 1.74, .02), f(0.12, 2.36, .02), 0.008, BLK, n=6))
        for q in (-1, 1):   # black hand rails either side of the lamp
            K(tube(f"{name}_bar", f(q * 0.17, 1.17, .035), f(q * 0.76, 1.17, .035), 0.013, BLK, n=10)); [K(tube(f"{name}_brk", f(q * t, 1.17, 0), f(q * t, 1.17, .035), 0.010, BLK, n=8)) for t in (0.24, 0.72)]
        lamp = revolve(f"{name}_lampr", [(0, 0.125), (0.05, 0.125), (0.075, 0.112), (0.080, 0.100)], mat("chromeh", "#d5d9dd", 0.15, 1.0), n=40, axis="x", close=False); lens = revolve(f"{name}_lens", [(0.066, 0.100), (0.082, 0.07), (0.090, 0.03), (0.092, 0.001)], mat("lampglass", "#fff8e6", 0.06, 0.0, coat=1.0, emit="#fff3d6", estr=2.2), n=40, axis="x", close=True)
        for o in (lamp, lens): o.scale = (sx, 1, 1); o.location = f(0, 1.17); K(o)
        d1 = 1 if sx > 0 else -1; Mt = lambda y, h: frame3(f(y, h, .002), (0, d1, 0), up, (sx, 0, 0))
        K(text(f"{name}_no", number, 0.16, WH, Mt(d1 * -0.42, 0.88))); K(text(f"{name}_pil", "PILATUS", 0.155, WH, Mt(d1 * 0.42, 1.52))); K(text(f"{name}_luz", "LUZERN", 0.062, WH, Mt(d1 * 0.60, 1.405)))
    # --- grey skirt band and roof, both following the tapered plan
    plan = lambda k, dx=0.0: [(x0 - dx, -We * k), (x0 + C, -W * k), (x1 - C, -W * k), (x1 + dx, -We * k), (x1 + dx, We * k), (x1 - C, W * k), (x0 + C, W * k), (x0 - dx, We * k)]
    sk = [[P(x, y, h) for x, y in plan(k, dx)] for h, k, dx in ((0.645, 1.022, .03), (0.60, 1.03, .04), (0.50, 1.02, .035), (0.43, 0.95, -.06))]; K(loft(f"{name}_skirt", sk, [DG], crease=30.0))
    K(loft(f"{name}_roof", [[P(x, y, h) for x, y in plan(k, dx)] for h, k, dx in ((2.84, 1.03, .035), (2.875, 1.045, .05), (2.92, 1.035, .04), (2.965, 0.985, 0.0), (3.00, 0.86, -.10), (3.02, 0.55, -.35), (3.025, 0.05, -.9))], [GRY], crease=28.0))
    # --- roof gear: resistor box with vents, rails, diamond pantograph
    up3 = lambda x, y, z: P(x, y, z); PG, INS = mat("panto", "#33383c", 0.4, 0.8), mat("insul", "#7b3f2a", 0.25, 0.0, coat=1.0)
    for sy in (-1, 1): K(tube(f"{name}_rr", up3(0.9, sy * 0.62, 3.10), up3(L - 0.9, sy * 0.62, 3.10), 0.014, PG, n=8)); [K(tube(f"{name}_rs", up3(0.9 + j * 1.07, sy * 0.62, 2.96), up3(0.9 + j * 1.07, sy * 0.62, 3.10), 0.010, PG, n=6)) for j in range(9)]
    rb = K(loft(f"{name}_rbox", [[up3(x, y, z) for x, y in ((8.55, -.42), (9.35, -.42), (9.35, .42), (8.55, .42))] for z in (3.0, 3.06, 3.28, 3.31)], [GREYF()], crease=30.0))
    for j in range(7): K(tube(f"{name}_vent", up3(8.62 + j * 0.11, -0.425, 3.12), up3(8.62 + j * 0.11, -0.425, 3.25), 0.010, BLK, n=6)); K(tube(f"{name}_vent", up3(8.62 + j * 0.11, 0.425, 3.12), up3(8.62 + j * 0.11, 0.425, 3.25), 0.010, BLK, n=6))
    px, zt = 6.6, 4.05
    for sy in (-1, 1):
        for dx in (-0.55, 0.55):
            K(revolve(f"{name}_ins", [(0, .03), (.02, .055), (.04, .03), (.06, .055), (.08, .03), (.10, .05), (.12, .03)], INS, n=20, axis="z", c=up3(px + dx, sy * 0.42, 3.0), close=True)); K(tube(f"{name}_pl", up3(px + dx, sy * 0.40, 3.14), (px + 3.5 * LEAN + dx * 1.45, sy * 0.46, 3.62), 0.016, PG, n=8)); K(tube(f"{name}_pu", (px + 3.5 * LEAN + dx * 1.45, sy * 0.46, 3.62), (px + 3.6 * LEAN + dx * 0.16, sy * 0.36, zt), 0.013, PG, n=8))
        K(tube(f"{name}_pb", up3(px - 0.6, sy * 0.42, 3.14), up3(px + 0.6, sy * 0.42, 3.14), 0.02, PG, n=8))
    for dx in (-1, 1): K(tube(f"{name}_px", (px + 3.5 * LEAN + dx * 0.80, -0.46, 3.62), (px + 3.5 * LEAN + dx * 0.80, 0.46, 3.62), 0.012, PG, n=8)); K(tube(f"{name}_pc", (px + 3.6 * LEAN + dx * 0.10, -0.62, zt + 0.015), (px + 3.6 * LEAN + dx * 0.10, 0.62, zt + 0.015), 0.017, PG, n=8))
    # --- inside: floor, five stepped benches, cab desk
    K(loft(f"{name}_floor", [[P(x, y, h) for x, y in plan(0.965, -.03)] for h in (0.66, 0.70)], [IN], crease=30.0))
    for i in range(5):
        a = xs + i * cw; M = frame3((a + cw - 0.10, 0, 0), (0, 1, 0), up); K(panel(f"{name}_back", fillet([(-1.0, 0.75), (1.0, 0.75), (1.0, 1.78), (-1.0, 1.78)], .08), [], WOOD, 0.05, M, bevel=0.012))
        K(loft(f"{name}_seat", [[P(q, y, h - 0.30 * (q - a - cw)) for q, y in ((a + cw - .62, -1.0), (a + cw - .12, -1.0), (a + cw - .12, 1.0), (a + cw - .62, 1.0))] for h in (1.08, 1.15)], [WOOD], crease=30.0))
    for end, sx in ((x0, -1), (x1, 1)): K(loft(f"{name}_desk", [[P(q, y, h) for q, y in ((end - sx * 0.42, -.62), (end - sx * 0.06, -.62), (end - sx * 0.06, .62), (end - sx * 0.42, .62))] for h in (0.75, 1.42, 1.46)], [mat("deskgrey", "#4c5458", 0.5, 0.1)], crease=30.0))
    running_gear(K, name, L, (2.05, L - 2.05), (1.12, L - 1.12), s); return K

def running_gear(K, name, L, ax, gs, s, low=0.40):
    """under the floor: two frame plates with round holes, finned brake resistors, axles, cogwheel sets, guard plates"""
    GRF, U = GREYF(), UNDER(); a, b = 0.55, L - 0.55; n = int((b - a) / 0.34)
    for sy in (-1, 1):
        hs = [[(a + 0.24 + i * (b - a - .4) / (n - 1) + 0.062 * math.cos(t * math.pi / 8), 0.335 + 0.062 * math.sin(t * math.pi / 8)) for t in range(16)] for i in range(n) if min(abs(a + 0.24 + i * (b - a - .4) / (n - 1) - q) for q in ax) > 0.24]
        K(panel(f"{name}_plate", fillet([(a, 0.23), (b, 0.23), (b + .12, 0.46), (a - .12, 0.46)], .04), hs, GRF, 0.022, frame3((0, sy * 0.63, 0), (1, 0, 0), (0, 0, 1), (0, sy, 0)), bevel=0.004))
        bm = bmesh.new()
        for q0 in (L / 2 - 1.3, L / 2 + 0.2):
            for j in range(16): cube(bm, (q0 + j * 0.07, sy * 0.80, 0.33), (0.016, 0.24, 0.17))
            cube(bm, (q0 + 0.52, sy * 0.80, 0.425), (1.14, 0.26, 0.02))
        K(finish(f"{name}_fins", bm, [GRF], crease=30.0))
        for q in ax: K(revolve(f"{name}_abox", [(0.52, 0.02), (0.52, 0.085), (0.60, 0.085), (0.655, 0.075), (0.665, 0.05)], U, n=28, axis="y", c=(q, 0, WHEEL_R), close=True) if sy > 0 else revolve(f"{name}_abox", [(-0.52, 0.02), (-0.52, 0.085), (-0.60, 0.085), (-0.655, 0.075), (-0.665, 0.05)], U, n=28, axis="y", c=(q, 0, WHEEL_R), close=True))
    for q in ax: axle(K, q, f"{name}_ax")
    for i, q in enumerate(gs): gearset(q, f"{name}_gs{i}", s=s, K=K)

# ---------- 2023 railcar ----------
def modern_car(name="mod", number="41", s=0.0, L=12.05):
    K = Kit(name); RED = car_paint("mod_red", "#c4101c", 0.2, 0.16); GL = window_glass("modglass", "#10161a", 0.76, 0.13); BLK = mat("modblack", "#08090b", 0.22, 0.0, coat=0.8); U = UNDER(); GRYI = mat("modin", "#8d9296", 0.5); SEAT = mat("modseat", "#7e1218", 0.7); WH = mat("letter", "#f4f4f0", 0.35); RUB = mat("rubberk", "#0b0b0c", 0.75)
    B, T, W = 0.30, 3.02, 1.065; k = math.tan(math.radians(9)); up = V((k, 0, 1))        # the ends lean only a little
    q = lambda i, e: fillet([(i + (B + e) * k, B + e), (L - i + (B + e) * k, B + e), (L - i + (T - e) * k, T - e), (i + (T - e) * k, T - e)], 0.42 - i * 0.8, 12)
    side = frame3((0, 0, 0), (1, 0, 0), (0, 0, 1), (0, -1, 0))
    # red shell: a hollow rounded frame (floor, ends, roof in one sweep) with soft shoulders
    shell = K(panel(f"{name}_shell", q(0, 0), [q(0.20, 0.17)], RED, 2 * W, side, bevel=0.10, res=5))
    # coupler bay cut out of the lower nose at both ends
    for end, sx in ((0.0, -1), (L, 1)):
        x_ = end + (0.6) * k; bay = panel("cut", fillet([(-0.50, 0.05), (0.50, 0.05), (0.36, 0.74), (-0.36, 0.74)], [0, 0, .12, .12]), [], BLK, 0.9, frame3((x_, 0, 0), (0, 1, 0), (0, 0, 1), (1, 0, 0)))
        md = shell.modifiers.new("bay", "BOOLEAN"); md.operation = "DIFFERENCE"; md.object = bay; md.solver = "EXACT"; bpy.context.view_layer.objects.active = shell; bpy.ops.object.modifier_apply(modifier="bay"); bpy.data.objects.remove(bay)
        # coupler: drawbar, round buffer head, hoses
        K(tube(f"{name}_draw", (end - sx * 0.35, 0, 0.47), (end + sx * 0.02, 0, 0.47), 0.05, U, n=18)); K(revolve(f"{name}_buf", [(0, 0.045), (sx * 0.02, 0.10), (sx * 0.10, 0.105), (sx * 0.13, 0.09), (sx * 0.13, 0.055), (sx * 0.09, 0.05)], U, n=32, axis="x", c=(end + sx * 0.0, 0, 0.47), close=True, crease=30.0))
        for y in (-0.2, 0.2): K(tube(f"{name}_hose", (end - sx * 0.25, y, 0.62), (end - sx * 0.02, y * 0.6, 0.50), 0.018, RUB, n=8)); K(box(f"{name}_cb", (end - sx * 0.22, y * 1.2, 0.56), (0.16, 0.12, 0.12), U, bevel=0.015))
        K(box(f"{name}_bayback", (end - sx * 0.40, 0, 0.56), (0.03, 0.96, 0.44), U, bevel=0.0))
        # windscreen: one black pane, slightly proud, wiper, light bar under it, number and name
        f = lambda y, h, o=0.0: V((end + h * k + sx * o, y, h)); d1 = 1 if sx > 0 else -1; M = frame3((end + sx * 0.004, 0, 0), (0, 1, 0), up, (sx, 0, 0))
        ws = fillet([(-0.80, 1.10), (0.80, 1.10), (0.86, 2.66), (-0.86, 2.66)], .11, 8); K(panel(f"{name}_ws", ws, [], mat("modscreen", "#05070a", 0.05, 0.0, coat=1.0, coat_rough=0.01), 0.016, M, bevel=0.004))
        K(panel(f"{name}_led", fillet([(-0.70, 1.155), (0.70, 1.155), (0.70, 1.215), (-0.70, 1.215)], .025), [], mat("ledwhite" if sx > 0 else "ledred", "#fff4e4" if sx > 0 else "#ff5a4a", 0.2, 0.0, emit="#fff0dc" if sx > 0 else "#ff3a28", estr=5.0), 0.006, frame3((end + sx * 0.014, 0, 0), (0, 1, 0), up, (sx, 0, 0))))
        for y in (-0.035, 0.035): K(tube(f"{name}_wip", f(y, 1.12, .03), f(y * 0.6, 2.35, .025), 0.010, BLK, n=6))
        Mt = lambda y, h: frame3(f(y, h, .006), (0, d1, 0), up, (sx, 0, 0)); K(text(f"{name}_no", number, 0.145, WH, Mt(d1 * -0.66, 0.90))); K(text(f"{name}_pil", "PILATUS", 0.125, WH, Mt(d1 * 0.56, 0.93))); K(text(f"{name}_luz", "LUZERN", 0.05, WH, Mt(d1 * 0.70, 0.845)))
    # black side band: six double glass doors a side, frames, handles, sills
    for sy in (-1, 1):
        S = frame3((0, sy * (W - 0.055), 0), (1, 0, 0), (0, 0, 1), (0, sy, 0)); inner = q(0.17, 0.14); lo, hi = B + 0.30, T - 0.30; cell = (L - 0.75) / 6; hs = []
        for i in range(6):
            c0 = 0.42 + i * cell + 0.05
            for a, b in ((c0 + 0.03, c0 + cell / 2 - 0.03), (c0 + cell / 2 + 0.03, c0 + cell - 0.03)): hs.append(fillet([(a + lo * k, lo), (b + lo * k, lo), (b + hi * k, hi), (a + hi * k, hi)], .05))
        K(panel(f"{name}_band", inner, hs, BLK, 0.05, S, bevel=0.005))
        for h in hs: K(panel(f"{name}_pane", h, [], GL, 0.006, S))
        for i in range(6):
            c = 0.47 + (i + .5) * cell
            for d in (-0.05, 0.05): K(tube(f"{name}_dh", (c + d + 1.35 * k, sy * (W - 0.012), 1.35), (c + d + 1.95 * k, sy * (W - 0.012), 1.95), 0.011, mat("chromeh", "#d5d9dd", 0.15, 1.0), n=8))
            K(tube(f"{name}_gap", (c + lo * k, sy * (W - 0.028), B + 0.16), (c + (T - .16) * k, sy * (W - 0.028), T - 0.16), 0.006, RUB, n=6))
    for sy in (-1, 1): K(panel(f"{name}_val", fillet([(0.95, 0.13), (L - 0.95, 0.13), (L - 0.70, 0.46), (0.70, 0.46)], .06), [], BLK, 0.03, frame3((0, sy * 0.93, 0), (1, 0, 0), (0, 0, 1), (0, sy, 0)), bevel=0.008))   # low side skirts
    # inside: stepped floor, seats, warm ceiling strip
    for i in range(6):
        c = 0.47 + i * cell; K(box(f"{name}_fl", (c + cell / 2 + .1, 0, 0.62), (cell, 1.9, 0.05), GRYI)); K(box(f"{name}_seat", (c + cell - 0.32, 0, 1.0), (0.44, 1.75, 0.12), SEAT, bevel=0.04)); K(box(f"{name}_sb", (c + cell - 0.05 + .1, 0, 1.35), (0.10, 1.75, 0.80), SEAT, rot=(0, math.radians(8), 0), bevel=0.04))
        K(box(f"{name}_lite", (c + cell / 2 + .4, 0, T - 0.20), (cell * 0.7, 0.10, 0.02), mat("modlite", "#fff2dc", 0.3, 0.0, emit="#fff0d8", estr=6.0)))
    # roof: equipment pods with vents and a single-arm pantograph
    PG = mat("panto", "#33383c", 0.4, 0.8); RG = mat("podgrey", "#3b4146", 0.5, 0.2, grime=0.4)
    for (a, b, h) in ((1.6, 3.6, .22), (4.1, 5.6, .16), (8.6, 10.6, .20)):
        K(loft(f"{name}_pod", [[V((x + T * k, y, T + z)) for x, y in ((a + e, -.62 + e * .5), (b - e, -.62 + e * .5), (b - e, .62 - e * .5), (a + e, .62 - e * .5))] for z, e in ((-0.02, 0), (h - .05, 0.02), (h, 0.10))], [RG], crease=30.0))
        bm = bmesh.new(); [cube(bm, (a + .2 + j * .09 + T * k, sy * 0.615, T + h * .45), (0.05, 0.02, h * .5)) for j in range(int((b - a - .4) / .09)) for sy in (-1, 1)]; K(finish(f"{name}_pv", bm, [BLK], crease=30.0))
    px = 7.0 + T * k
    for sy in (-1, 1): K(box(f"{name}_pf", (px, sy * 0.35, T + 0.13), (1.0, 0.05, 0.05), PG, bevel=0.01)); [K(revolve(f"{name}_ins", [(0, .03), (.02, .05), (.04, .03), (.06, .05), (.08, .03), (.10, .045)], mat("insul", "#7b3f2a", 0.25, 0.0, coat=1.0), n=20, axis="z", c=(px + d, sy * 0.35, T), close=True)) for d in (-.42, .42)]
    K(tube(f"{name}_pl", (px - 0.4, 0, T + 0.16), (px + 0.65, 0, T + 0.62), 0.030, PG, n=10)); K(tube(f"{name}_pu", (px + 0.65, 0, T + 0.62), (px - 0.10, 0, T + 1.02), 0.022, PG, n=10)); K(tube(f"{name}_pb", (px - 0.4, -.35, T + .16), (px - 0.4, .35, T + .16), 0.025, PG, n=10))
    for d in (-0.13, 0.13): K(tube(f"{name}_pc", (px - 0.10 + d, -0.60, T + 1.035), (px - 0.10 + d, 0.60, T + 1.035), 0.016, PG, n=8))
    K(tube(f"{name}_pa", (px - 0.25, 0, T + 1.02), (px + 0.05, 0, T + 1.02), 0.014, PG, n=8))
    running_gear(K, name, L, (3.0, L - 3.0), (2.0, L - 2.0), s); return K

# ---------- the ordinary mountain-railway rack the script warns about: a ladder lying flat, an upright cogwheel biting DOWN into it ----------
LAD_P = 0.100; LAD_N = 20; LAD_R = LAD_N * LAD_P / (2 * math.pi)       # rung pitch 100 mm, cogwheel of 20 teeth
def ladder_track(x0, x1, name="lad", tie=0.75):
    K = Kit(name); G, RK, RS, RT, TI = GREASE(), RACKM(), RAILM(), RAILTOP(), TIEM()
    ch = [(0.060, -0.060), (0.060, 0.062), (0.092, 0.062), (0.092, 0.050), (0.072, 0.050), (0.072, -0.048), (0.092, -0.048), (0.092, -0.060)]
    for sy in (-1, 1): K(prism(name + "_chan", [(sy * y, z) for y, z in ch], x0, x1, G))
    bm = bmesh.new(); k = math.ceil(x0 / LAD_P)
    while k * LAD_P < x1: cyl(bm, (k * LAD_P, 0, 0.012), 0.0195, 0.150, 20, "Y"); [cyl(bm, (k * LAD_P, sy * 0.079, 0.012), 0.013, 0.014, 16, "Y") for sy in (-1, 1)]; k += 1
    K(finish(name + "_rungs", bm, [RACKM()], crease=30.0))
    sec = [(-0.026, -0.004), (-0.021, 0.0), (0.021, 0.0), (0.026, -0.004), (0.026, -0.024), (0.008, -0.034), (0.007, -0.088), (0.045, -0.100), (0.045, -0.108), (-0.045, -0.108), (-0.045, -0.100), (-0.007, -0.088), (-0.008, -0.034), (-0.026, -0.024)]
    for sy in (-1, 1): K(loft(name + "_rail", [[V((x, sy * RAIL_Y + y, z)) for y, z in sec] for x in (x0, x1)], [RS, RT], mat_fn=lambda i, j: 1 if j in (0, 1, 2) else 0, crease=25.0))
    bt, bb = bmesh.new(), bmesh.new(); x = math.ceil(x0 / tie) * tie
    while x < x1:
        cube(bt, (x, 0, -0.150), (0.13, 1.24, 0.084))
        for sy in (-1, 1):
            for d in (-1, 1): cube(bt, (x, sy * RAIL_Y + d * 0.052, -0.094), (0.075, 0.042, 0.022)); cyl(bb, (x, sy * RAIL_Y + d * 0.060, -0.072), 0.014, 0.024)
            cube(bt, (x, sy * 0.100, -0.084), (0.10, 0.07, 0.048)); cyl(bb, (x, sy * 0.118, -0.052), 0.014, 0.020)
        x += tie
    K(finish(name + "_ties", bt, [TI], crease=30.0)); K(finish(name + "_bolts", bb, [RACKM()], crease=30.0)); return K

def upright_outline(n=7):
    """cogwheel for round rungs: hollows that take the rungs, pointed-round teeth between them; a hollow is centred straight down at angle 0"""
    pts = []; rr = 0.0225; ra = LAD_R + 0.026
    for i in range(LAD_N):
        c = 2 * math.pi * i / LAD_N; hw = math.pi / LAD_N; a0 = rr / LAD_R
        seat = [(LAD_R - rr * math.cos(t), rr * math.sin(t) / LAD_R) for t in [(-0.5 + j / n) * math.pi * 1.0 for j in range(n + 1)]]
        flank = [(LAD_R + 0.026 * u, a0 + (hw - 0.05 - a0) * u ** 1.8) for u in (0.35, 0.7, 1.0)]
        pts += [(r, c - a) for r, a in reversed(flank)] + [(r, c + a) for r, a in seat] + [(r, c + a) for r, a in flank]
    return [(r * math.sin(a), -r * math.cos(a)) for r, a in pts]

def upright_gear(x, name="up", s=0.0, lift=0.0, K=None):
    """ordinary cogwheel on a cross axle at x; lift raises it out of the ladder"""
    K = K or Kit(name); e = bpy.data.objects.new(name + "_e", None); bpy.context.scene.collection.objects.link(e); e.parent = K.root; e.location = (x, 0, 0.012 + LAD_R + lift); e.rotation_euler = (0, (s + x) / LAD_R, 0); K.gears.append(e)
    holes = [[(0.185 * math.cos(2 * math.pi * k / 6) + 0.048 * math.cos(t * math.pi / 12), 0.185 * math.sin(2 * math.pi * k / 6) + 0.048 * math.sin(t * math.pi / 12)) for t in range(24)] for k in range(6)]
    o = panel(name + "_teeth", upright_outline(), holes, GEARM(), 0.090, frame3((0, 0, 0), (1, 0, 0), (0, 0, 1)), bevel=0.002); o.parent = e; K.parts.append(o)
    for prof, m_ in (([(-0.075, 0.04), (-0.075, 0.085), (0.075, 0.085), (0.075, 0.04)], GEARM()), ([(-0.42, 0.001), (-0.42, 0.042), (0.42, 0.042), (0.42, 0.001)], DISCM())):
        q = revolve(name + "_hub", prof, m_, n=48, axis="y", close=True, crease=30.0); q.parent = e; K.parts.append(q)
    return K

if __name__ == "__main__":   # python pilatus.py out.blend -> one collection per model, marked as assets
    bpy.ops.wm.read_factory_settings(use_empty=True)
    for nm, fn in (("PilatusClassicRedCar", classic_car), ("PilatusModernCar2023", modern_car), ("LocherTrack6m", lambda: track(0, 6)), ("LocherGearset", lambda: gearset(0, "gs")), ("OrdinaryLadderTrack6m", lambda: ladder_track(0, 6)), ("OrdinaryUprightCog", lambda: upright_gear(0))):
        before = set(bpy.data.objects); fn(); c = bpy.data.collections.new(nm); bpy.context.scene.collection.children.link(c)
        for o in set(bpy.data.objects) - before: bpy.context.scene.collection.objects.unlink(o); c.objects.link(o)
        c.asset_mark()
    bpy.ops.file.pack_all(); bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(sys.argv[1]), compress=True); print("SAVED", sys.argv[1])
