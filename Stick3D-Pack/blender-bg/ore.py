# Ore-train Short (V1.1) backgrounds + train sprites in Blender (Cycles): arctic Sweden at dawn.
# usage: python ore.py <outdir> <samples> <job> ...   (env PCT=50 for a quick preview; default 150 = 1080x1920; NORENDER=1 = anchors only)
# Each job writes <job>.jpg|png and <job>.json (screen anchors in 720x1280 composition px) so the 2D animation lines up exactly.
# Train sprites are side-on orthographic alpha renders: rail top at z=0, so the TSX can slide them along any drawn rail line.
import sys, os, json, math, random
import bpy
from mathutils import Vector, noise
from bpy_extras.object_utils import world_to_camera_view

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bridge as B
from bridge import lin, flat, box, cyl, prism, obj, sun, _n, _mix, _math, _range, _noise, _new, _fog

SPRITE_PPM = 48  # sprite pixels per metre at 100%

# ---------- materials ----------
def snow(name="snow", rock=None, tint=(0.80, 0.84, 0.92), lo=0.60, hi=0.80, bump=0.25, scale=0.9):
    """snow, optionally bare rock where the slope is steep (rock = hex colour)"""
    key = f"sn{name}{rock}{tint}{lo}{hi}{bump}{scale}"
    if key in bpy.data.materials: return bpy.data.materials[key]
    m, nt, bs, out = _new(key)
    col = _mix(nt, tint + (1,), (tint[0] * 0.86, tint[1] * 0.9, tint[2] * 0.98, 1), _range(nt, _noise(nt, 0.12 * scale, 6.0), 0.4, 0.65))
    if rock:
        geo = nt.nodes.new("ShaderNodeNewGeometry"); sep = nt.nodes.new("ShaderNodeSeparateXYZ"); nt.links.new(geo.outputs["Normal"], sep.inputs[0])
        z = _math(nt, "ADD", sep.outputs["Z"], _math(nt, "MULTIPLY", _math(nt, "SUBTRACT", _noise(nt, 0.05 * scale, 9.0), 0.5), 0.9))
        rk = _mix(nt, lin(rock), tuple(v * 0.5 for v in lin(rock)[:3]) + (1,), _range(nt, _noise(nt, 0.3 * scale, 9.0), 0.4, 0.65))
        col = _mix(nt, rk, col, _range(nt, z, lo, hi))
    nt.links.new(col, bs.inputs["Base Color"]); bs.inputs["Roughness"].default_value = 0.62
    bp = nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = bump; bp.inputs["Distance"].default_value = 0.6
    nt.links.new(_noise(nt, 1.3 * scale, 8.0), bp.inputs["Height"]); nt.links.new(bp.outputs["Normal"], bs.inputs["Normal"])
    _fog(nt, out); return m

def gravel():
    if "gravel" in bpy.data.materials: return bpy.data.materials["gravel"]
    m, nt, bs, out = _new("gravel")
    col = _mix(nt, lin("#3b3533"), lin("#8d8580"), _range(nt, _noise(nt, 9.0, 3.0), 0.38, 0.62))
    col = _mix(nt, col, (0.78, 0.82, 0.9, 1), _range(nt, _noise(nt, 0.7, 7.0), 0.56, 0.68))  # snow caught in the ballast
    nt.links.new(col, bs.inputs["Base Color"]); bs.inputs["Roughness"].default_value = 0.9
    bp = nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = 1.0; bp.inputs["Distance"].default_value = 0.12
    nt.links.new(_noise(nt, 11.0, 2.0), bp.inputs["Height"]); nt.links.new(bp.outputs["Normal"], bs.inputs["Normal"])
    _fog(nt, out); return m

def paint(c, rough=0.45, metal=0.2, grime="#2a1a12", k=0.55, z=2.2):
    return flat(c, rough, metal, grime=(z, k, grime), vary=0.1)
def steel(c="#8b8e93", rough=0.35): return flat(c, rough, 0.9, vary=0.15)
def dark(c="#1d1f24", rough=0.55): return flat(c, rough, 0.4, vary=0.1)
def glass(): return flat("#14202e", 0.04, 0.8, vary=0)
def glow(c, s): return flat(c, 0.4, 0.0, emit=c, strength=s, vary=0)

# ---------- small helpers ----------
def rod(a, b, r, m, n=8):
    a, b = Vector(a), Vector(b); d = b - a
    o = cyl(tuple((a + b) / 2), r, d.length, m, n=n); o.rotation_euler = d.to_track_quat("Z", "Y").to_euler(); return o

def wheel(x, y, r, z=None):
    z = r if z is None else z
    for rr, depth, m, off in ((r, 0.14, dark("#3a3c42", 0.4), 0), (r * 0.86, 0.16, steel("#5d6066", 0.45), 0), (r * 0.72, 0.18, dark("#24262b"), 0), (r * 0.22, 0.26, steel(), 0)):
        o = cyl((x, y, z), rr, depth, m, n=36); o.rotation_euler.x = math.pi / 2
    for k in range(6):
        a = k * math.pi / 3; box((x + math.cos(a) * r * 0.46, y - (0.1 if y < 0 else -0.1), z + math.sin(a) * r * 0.46), (r * 0.16, 0.04, r * 0.16), steel("#73767c"), bevel=0.02)

def collect(name, fn):
    """build fn() into its own collection (not shown) so it can be instanced many times"""
    sc = bpy.context.scene.collection; before = set(sc.objects); fn()
    c = bpy.data.collections.new(name)
    for o in [o for o in sc.objects if o not in before]: sc.objects.unlink(o); c.objects.link(o)
    return c

def inst(c, p=(0, 0, 0), rot=(0, 0, 0), s=1.0):
    e = bpy.data.objects.new("i", None); e.instance_type = "COLLECTION"; e.instance_collection = c
    e.location = p; e.rotation_euler = rot; e.scale = (s, s, s); bpy.context.scene.collection.objects.link(e); return e

def grid(x0, x1, y0, y1, nx, ny, h, m, smooth=True):
    v = [(x0 + (x1 - x0) * i / nx, y, 0) for j in range(ny + 1) for y in [y0 + (y1 - y0) * j / ny] for i in range(nx + 1)]
    v = [(x, y, h(x, y)) for x, y, _ in v]
    f = [(j * (nx + 1) + i, j * (nx + 1) + i + 1, (j + 1) * (nx + 1) + i + 1, (j + 1) * (nx + 1) + i) for j in range(ny) for i in range(nx)]
    return obj(v, f, m, smooth=smooth)

def fbm(x, y, s, seed=0.0, octs=6): return noise.fractal(Vector((x * s + seed, y * s + seed * 1.7, seed)), 1.0, 2.0, octs)
def ridge(x, y, s, seed=0.0): return max(0.0, 1.0 - abs(noise.fractal(Vector((x * s + seed, y * s, seed)), 0.9, 2.0, 5)) * 0.9)

# ---------- pine ----------
def _pine_parts():
    cyl((0, 0, 0.5), 0.14, 1.0, flat("#3a271b", 0.9), n=8)
    g = flat("#1c3128", 0.85, vary=0.25); w = snow("cap", tint=(0.76, 0.8, 0.9), bump=0.6, scale=4)
    for i, (z, r, h) in enumerate(((1.2, 1.35, 1.6), (2.1, 1.1, 1.5), (3.0, 0.85, 1.35), (3.85, 0.55, 1.2))):
        cyl((0, 0, z), r, h, g, r2=0.05, n=11)
        cyl((0.03, 0, z + h * 0.24), r * 0.56, h * 0.56, w, r2=0.02, n=11)

def pines(spots):
    c = collect("pine", _pine_parts); r = random.Random(5)
    for p, s in spots: inst(c, p, (0, 0, r.uniform(0, 6.28)), s)

# ---------- rail vehicles (length along x, rail top z=0, camera side -y) ----------
def _bogie(cx, offs, r):
    box((cx, 0, r + 0.22), (max(offs) - min(offs) + 1.5, 2.1, 0.34), dark(), bevel=0.08)
    for o in offs:
        for y in (-0.76, 0.76): wheel(cx + o, y, r)  # on the rails (gauge 1.44 m)
    for o in ((-0.95, 0.95) if len(offs) == 3 else (0,)):  # springs between the axles
        cyl((cx + o, -1.14, r + 0.16), 0.17, 0.42, steel("#6a6d73"), n=10)
    box((cx, -1.12, r - 0.05), (0.55, 0.16, 0.34), dark("#2c2e33"), bevel=0.05)
    return [(cx + o, r, r) for o in offs]

def loco():
    red = paint("#96271f", 0.38, 0.25, z=2.0); yel = paint("#e9b23c", 0.45, 0.1, k=0.3)
    box((0, 0, 1.32), (21.6, 2.7, 0.3), dark())
    prism([(-11, 1.45), (11, 1.45), (11, 3.95), (-9.5, 3.95), (-11, 2.75)], 2.9, red, bevel=0.14)
    box((0.02, 0, 1.78), (22.02, 2.93, 0.2), yel, bevel=0.02)
    n = Vector((-1.2, 0, 1.5)).normalized() * 0.04
    prism([(-10.86 + n.x, 2.93 + n.z), (-9.72 + n.x, 3.84 + n.z), (-9.62, 3.77), (-10.76, 2.86)], 2.45, glass())
    box((-8.75, -1.46, 3.2), (1.15, 0.05, 0.75), glass(), bevel=0.02)
    for x in (-7.3, 9.9):  # cab / machine-room doors with hand rails
        box((x, -1.455, 2.55), (0.85, 0.04, 1.95), paint("#7c1f19"), bevel=0.02)
        for dx in (-0.55, 0.55): rod((x + dx, -1.55, 1.6), (x + dx, -1.55, 3.3), 0.03, steel("#d8d9dc"))
        box((x, -1.48, 3.1), (0.45, 0.03, 0.42), glass())
    for i in range(5):
        x = -5.0 + i * 3.05
        box((x, -1.455, 2.95), (2.3, 0.05, 1.2), dark("#3a3032"), bevel=0.02)
        for k in range(6): box((x, -1.5, 2.45 + k * 0.2), (2.2, 0.06, 0.06), steel("#8d5550", 0.5))
    box((0.6, 0, 4.06), (19.0, 2.45, 0.22), flat("#565a62", 0.5, 0.5), bevel=0.08)
    for x in (-1.5, 1.4, 4.3):  # braking resistors
        box((x, 0, 4.42), (2.4, 2.1, 0.5), dark("#34373d"), bevel=0.08)
        for k in range(8): box((x - 1.0 + k * 0.28, -1.07, 4.42), (0.08, 0.04, 0.34), steel())
    for x in (-6.6, 7.4):  # pantographs
        for y in (-0.7, 0.7): cyl((x, y, 4.3), 0.09, 0.26, flat("#c9b08c", 0.3), n=10)
        rod((x - 0.9, 0, 4.35), (x + 0.75, 0, 5.05), 0.06, steel("#b9bcc2")); rod((x + 0.75, 0, 5.05), (x - 0.45, 0, 5.78), 0.045, steel("#b9bcc2"))
        box((x - 0.45, 0, 5.82), (0.32, 2.0, 0.07), dark("#202226"), bevel=0.02)
    for x in (-11.35, 11.35): box((x, 0, 1.15), (0.75, 0.34, 0.3), dark("#141519"), bevel=0.05)
    prism([(-11.55, 0.16), (-10.55, 0.16), (-10.55, 1.2), (-11.05, 1.2)], 2.75, dark("#22242a"), bevel=0.04)
    for y in (-0.95, 0.95):
        o = cyl((-11.03, y, 2.25), 0.16, 0.1, glow("#fff2c4", 14), n=16); o.rotation_euler.y = math.pi / 2
    box((0, -0.2, 0.95), (5.4, 2.2, 0.62), dark("#2a2c32"), bevel=0.22)
    w = _bogie(-7.2, (-1.75, 0, 1.75), 0.62) + _bogie(7.2, (-1.75, 0, 1.75), 0.62)
    return {"wheels": w, "panto": (-7.05, 0, 5.85), "cab": (-8.75, -1.5, 3.2)}

def diesel():
    yel = paint("#d99a14", 0.42, 0.2, z=2.6, k=0.8); blk = dark("#17181c")
    box((0, 0, 1.38), (20.4, 2.95, 0.3), blk, bevel=0.03)
    box((2.6, 0, 2.55), (13.6, 2.15, 2.05), yel, bevel=0.14)
    prism([(-8.1, 1.52), (-4.2, 1.52), (-4.2, 4.15), (-4.7, 4.35), (-7.6, 4.35), (-8.1, 4.05)], 2.95, yel, bevel=0.08)
    box((-9.15, 0, 2.15), (2.1, 2.3, 1.3), yel, bevel=0.18)
    for x in (-7.15, -5.35): box((x, -1.5, 3.55), (1.35, 0.05, 0.85), glass(), bevel=0.02)
    box((-8.13, 0, 3.55), (0.05, 2.4, 0.8), glass())
    for k in range(4): prism([(-10.25 + k * 0.55, 1.55), (-9.97 + k * 0.55, 1.55), (-9.57 + k * 0.55, 2.0), (-9.85 + k * 0.55, 2.0)], 0.04, blk, p=(0, -1.18, 0))
    for i in range(7):
        x = -3.0 + i * 1.82
        box((x, -1.09, 2.6), (1.5, 0.05, 1.5), paint("#c2850d"), bevel=0.03)
        if i >= 3:
            for k in range(7): box((x, -1.14, 2.0 + k * 0.2), (1.3, 0.05, 0.07), blk)
    box((2.6, -1.1, 1.62), (13.6, 0.04, 0.16), blk)
    for x in (4.6, 6.9):
        cyl((x, 0, 3.68), 0.85, 0.22, flat("#55585e", 0.5, 0.6), n=28); cyl((x, 0, 3.8), 0.68, 0.06, blk, n=28)
    cyl((0.6, 0, 3.85), 0.32, 0.75, blk, n=18); cyl((0.6, 0, 4.25), 0.38, 0.14, flat("#3a302a", 0.6, 0.6), n=18)
    for k in range(10):
        x = -3.6 + k * 1.45; rod((x, -1.46, 1.5), (x, -1.46, 2.55), 0.028, steel("#e6e6e6"))
    rod((-3.6, -1.46, 2.55), (9.45, -1.46, 2.55), 0.035, steel("#e6e6e6"))
    box((0, 0, 0.82), (6.4, 2.55, 0.8), dark("#24262b"), bevel=0.32)
    for x in (-10.55, 10.55): box((x, 0, 1.2), (0.6, 0.34, 0.3), blk, bevel=0.05)
    # nose details: warning stripes, grille, hand rail, number board, horns, wipers
    box((-10.21, 0, 1.78), (0.03, 2.3, 0.34), flat("#e8e4d8", 0.5))
    for i in range(7): o = box((-10.235, -0.96 + i * 0.32, 1.78), (0.02, 0.13, 0.44), blk); o.rotation_euler.x = 0.7
    for k in range(5): box((-10.23, 0, 2.08 + k * 0.1), (0.03, 0.72, 0.035), blk)
    rail_m = steel("#e6e6e6")
    for y in (-1.12, -0.4, 0.4, 1.12): rod((-10.42, y, 1.55), (-10.42, y, 2.92), 0.028, rail_m)
    rod((-10.42, -1.14, 2.92), (-10.42, 1.14, 2.92), 0.032, rail_m)
    box((-10.23, 0, 2.66), (0.03, 0.62, 0.24), flat("#f2f0e8", 0.4)); box((-10.25, 0, 2.66), (0.01, 0.46, 0.1), blk)
    for y, L in ((-0.35, 0.55), (-0.15, 0.4)): rod((-7.2 - L, y, 4.5), (-7.2, y, 4.5), 0.05, steel("#8a6a2a", 0.3))
    for y in (-0.55, 0.55): rod((-8.17, y - 0.3, 3.2), (-8.17, y + 0.25, 3.75), 0.018, blk)
    for y in (-0.6, 0.6):
        o = cyl((-10.22, y, 2.45), 0.14, 0.1, glow("#fff2c4", 12), n=16); o.rotation_euler.y = math.pi / 2
    w = _bogie(-6.9, (-1.65, 0, 1.65), 0.55) + _bogie(6.9, (-1.65, 0, 1.65), 0.55)
    return {"wheels": w, "stack": (0.6, 0, 4.4), "cab": (-6.2, -1.5, 3.55)}

def wagon(load=True, pellets=260, seed=1):
    body = paint("#4a2c22", 0.6, 0.45, grime="#7a3a1c", k=0.9, z=2.8); rib = paint("#35211b", 0.55, 0.5)
    prism([(-4.95, 3.3), (-4.78, 2.05), (-3.15, 1.2), (3.15, 1.2), (4.78, 2.05), (4.95, 3.3)], 3.05, body, bevel=0.06)
    for y in (-1.56, 1.56):
        for x in (-3.9, -2.0, 0.0, 2.0, 3.9):
            z0 = 2.05 if abs(x) > 3 else 1.3
            box((x, y, (z0 + 3.3) / 2), (0.16, 0.07, 3.3 - z0), rib, bevel=0.02)
        box((0, y, 3.32), (10.0, 0.12, 0.14), rib, bevel=0.02)
    box((0, 0, 1.1), (10.1, 1.9, 0.2), dark())
    r = random.Random(seed)
    ore = flat("#35231f", 0.42, 0.65, vary=0.45)
    if load:
        def h(x, y):
            a = max(0.0, 1 - (x / 4.8) ** 2) ** 0.6 * max(0.0, 1 - (y / 1.45) ** 2) ** 0.7
            return 3.28 + a * (0.72 + fbm(x, y, 1.6, seed) * 0.18)
        grid(-4.8, 4.8, -1.45, 1.45, 60, 20, h, ore, smooth=False)
        pm = [ore, flat("#6a3c2c", 0.4, 0.6, vary=0.3), flat("#1d1518", 0.35, 0.7)]
        for i in range(pellets):
            x, y = r.uniform(-4.6, 4.6), r.uniform(-1.4, 1.2)
            o = cyl((x, y, h(x, y) + 0.03), r.uniform(0.06, 0.13), r.uniform(0.08, 0.14), pm[i % 3], n=6)
            o.rotation_euler = (r.uniform(-1, 1), r.uniform(-1, 1), r.uniform(0, 3))
    else:
        box((0, 0, 3.31), (9.7, 2.8, 0.03), dark("#120c0b", 0.9))
    for x in (-5.25, 5.25): box((x, 0, 1.05), (0.65, 0.3, 0.26), dark("#141519"), bevel=0.04)
    w = _bogie(-3.55, (-0.75, 0.75), 0.46) + _bogie(3.55, (-0.75, 0.75), 0.46)
    return {"wheels": w}

# ---------- track, catenary ----------
def track(L, x0=None, rails=True, sleeper_gap=0.65, snowy=True):
    """straight track along x, rail top at z=0; ballast under it"""
    x0 = -L / 2 if x0 is None else x0
    wood = flat("#2e1f17", 0.9, vary=0.3); rm = flat("#7d6a5e", 0.3, 0.9, vary=0.2)
    n = int(L / sleeper_gap)
    s = box((x0 + 0.2, 0, -0.26), (0.26, 2.6, 0.18), wood, bevel=0.012)
    a = s.modifiers.new("arr", "ARRAY"); a.count = n; a.use_relative_offset = False; a.use_constant_offset = True; a.constant_offset_displace = (sleeper_gap, 0, 0)
    for y in (-0.72, 0.72):
        box((x0 + L / 2, y, -0.02), (L, 0.075, 0.04), flat("#c2b9ae", 0.18, 1.0, vary=0.1))
        box((x0 + L / 2, y, -0.09), (L, 0.02, 0.12), rm)
        box((x0 + L / 2, y, -0.16), (L, 0.15, 0.025), rm)
    o = obj([(x0, -2.1, -0.75), (x0 + L, -2.1, -0.75), (x0 + L, -1.45, -0.3), (x0, -1.45, -0.3), (x0, 1.45, -0.3), (x0 + L, 1.45, -0.3), (x0 + L, 2.1, -0.75), (x0, 2.1, -0.75)],
            [(0, 1, 2, 3), (3, 2, 5, 4), (4, 5, 6, 7)], gravel())

def catenary(x0, x1, gap=28.0, side=1, h=7.2, wire_z=5.9, m=None):
    m = m or flat("#34383e", 0.5, 0.7); x = x0
    while x <= x1 + 0.1:
        y = 3.1 * side
        box((x, y, h / 2 - 0.4), (0.26, 0.26, h + 0.8), m, bevel=0.02)
        rod((x, y, h - 0.3), (x, -0.2 * side, wire_z + 0.55), 0.05, m); rod((x, y, h - 1.6), (x, 0, wire_z + 0.12), 0.04, m)
        for yy in (y - 0.45 * side,): cyl((x, yy, h - 0.45), 0.08, 0.22, flat("#7a4a30", 0.25), n=10)
        x += gap
    wm = flat("#20232a", 0.35, 0.8)
    rod((x0 - gap, 0, wire_z), (x1 + gap, 0, wire_z), 0.035, wm, n=6)
    x = x0 - gap
    while x < x1 + gap:  # sagging messenger wire
        pts = [(x + gap * t / 8, 0, wire_z + 0.55 + 0.9 * (2 * t / 8 - 1) ** 2) for t in range(9)]
        for a, b in zip(pts, pts[1:]): rod(a, b, 0.022, wm, n=5)
        x += gap

# ---------- sky ----------
def sky(stops, strength=1.0, light=None, clouds=True, sunpos=None, stars=False):
    """vertical gradient sky, camera and light see the same colours (light = optional strength for lighting rays)"""
    w = bpy.data.worlds.new("w"); bpy.context.scene.world = w; w.use_nodes = True; nt = w.node_tree; nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputWorld"); tc = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ"); nt.links.new(tc.outputs["Generated"], sep.inputs[0])
    col = lin(stops[0][1])
    for (z0, _), (z1, c) in zip(stops, stops[1:]): col = _mix(nt, col, lin(c), _range(nt, sep.outputs["Z"], z0, z1))
    if clouds:
        sc = _n(nt, "ShaderNodeVectorMath"); sc.operation = "MULTIPLY"; nt.links.new(tc.outputs["Generated"], sc.inputs[0]); sc.inputs[1].default_value = (1.4, 1.4, 9.0)
        mask = _math(nt, "MULTIPLY", _range(nt, _noise(nt, 2.0, 9.0, sc.outputs[0]), 0.5, 0.74), _range(nt, sep.outputs["Z"], 0.02, 0.12))
        mask = _math(nt, "MULTIPLY", mask, _range(nt, sep.outputs["Z"], 0.55, 0.22))
        col = _mix(nt, col, lin(clouds if isinstance(clouds, str) else "#ffb9a0"), _math(nt, "MULTIPLY", mask, 0.8))
    if sunpos:  # soft sun glow
        dot = _n(nt, "ShaderNodeVectorMath"); dot.operation = "DOT_PRODUCT"; nt.links.new(tc.outputs["Generated"], dot.inputs[0]); dot.inputs[1].default_value = tuple(Vector(sunpos).normalized())
        halo = _math(nt, "POWER", _math(nt, "MAXIMUM", dot.outputs["Value"], 0.0), 260.0)
        col = _mix(nt, col, (3.2, 2.0, 1.1, 1), halo)
        col = _mix(nt, col, (14, 9, 4, 1), _range(nt, dot.outputs["Value"], 0.99984, 0.99992))
    if stars: col = _mix(nt, col, (1.6, 1.7, 2.0, 1), _range(nt, _noise(nt, 420.0, 0.0, tc.outputs["Generated"]), 0.84, 0.87))
    seen = _n(nt, "ShaderNodeBackground", Strength=strength); nt.links.new(col, seen.inputs["Color"])
    lit = _n(nt, "ShaderNodeBackground", Strength=strength if light is None else light); nt.links.new(col, lit.inputs["Color"])
    lp = nt.nodes.new("ShaderNodeLightPath"); mix = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(_math(nt, "MAXIMUM", lp.outputs["Is Camera Ray"], lp.outputs["Is Glossy Ray"]), mix.inputs[0])
    nt.links.new(lit.outputs[0], mix.inputs[1]); nt.links.new(seen.outputs[0], mix.inputs[2]); nt.links.new(mix.outputs[0], out.inputs["Surface"])

DAWN = [(0.0, "#ffc08a"), (0.06, "#f7aa9a"), (0.16, "#c6a9c8"), (0.34, "#7d93c6"), (0.7, "#2e4a80")]
def dawn(sunpos=None, light=0.95): sky(DAWN, 1.0, light, True, sunpos)
def keylight(strength=3.4, color="#ffc58e", d=(-0.55, -0.62, 0.42)): sun(d, color, strength, 2.5)

# ---------- mountains (aerial perspective through the fog setting) ----------
def mountains(y0=600, y1=1500, base=-70, peak=330, seed=3.0, span=1300, gap=None, snowline="#3b3f52"):
    m = snow("mtn", rock=snowline, lo=0.55, hi=0.78, bump=0.5, scale=0.12)
    def h(x, y):
        t = (y - y0) / (y1 - y0); env = math.sin(math.pi * min(1, max(0, t * 1.15))) ** 0.8
        r = ridge(x, y, 0.0036, seed) ** 2.2 * (0.55 + 0.45 * fbm(x, y, 0.0017, seed + 5)) + fbm(x, y, 0.014, seed) * 0.07
        dip = 1.0 if gap is None else 0.25 + 0.75 * min(1.0, abs(x - gap) / 320)
        return base + peak * env * max(0.0, r) * dip
    grid(-span, span, y0, y1, 420, 130, h, m)

# ---------- camera + render ----------
def cam(loc, tgt, lens, shift=(0.0, 0.0), dof=None, level=False):
    c = bpy.data.cameras.new("c"); c.lens = lens; c.sensor_fit = "HORIZONTAL"; c.sensor_width = 36; c.clip_start = 0.05; c.clip_end = 30000
    c.shift_x, c.shift_y = shift
    o = bpy.data.objects.new("c", c); bpy.context.scene.collection.objects.link(o); o.location = loc; bpy.context.scene.camera = o
    fwd = Vector(tgt) - Vector(loc)
    o.rotation_euler = fwd.to_track_quat("-Z", "Y").to_euler()
    if dof: c.dof.use_dof = True; c.dof.focus_distance = dof[0]; c.dof.aperture_fstop = dof[1]
    return o

def px(p):
    bpy.context.view_layer.update()
    v = world_to_camera_view(bpy.context.scene, bpy.context.scene.camera, Vector(p))
    return [round(v.x * 720, 1), round((1 - v.y) * 1280, 1)]

# ---------- scenes ----------
K = math.tan(math.radians(17))  # drawn line grade (exaggerated on purpose)
FOG = ("#a9a9cc", 260.0, 2600.0)

def _slope_terrain(levels):
    """hillside whose ledges carry the tracks; levels = [(y, dz)] front to back"""
    m = snow("hill", rock="#453c46", lo=0.5, hi=0.7, bump=0.6, scale=0.5)
    def prof(y):
        y0, z0 = levels[0]
        if y < y0 - 4.0: return z0 - 3.0 - (y0 - 4.0 - y) * 0.62
        if y < y0 - 3.2: return z0 - 3.0
        for (ya, za), (yb, zb) in zip(levels, levels[1:]):
            if y <= ya + 2.6: return za - 0.62
            if y < yb - 2.6: t = (y - ya - 2.6) / (yb - ya - 5.2); return za - 0.62 + (zb - za) * min(1, t * 1.15)
        ya, za = levels[-1]
        if y <= ya + 2.6: return za - 0.62
        return za - 0.62 - (y - ya - 2.6) * 0.9
    def h(x, y):
        flatness = min(1.0, max(0.0, min(abs(y - ly) for ly, _ in levels) - 4.5) / 5.0)  # no drifts over the rails
        z = K * x + prof(y) + flatness * (fbm(x, y, 0.055, 2) * 5.5 + (ridge(x, y, 0.07, 6) - 0.6) * 3.0 + fbm(x, y, 0.35, 4) * 0.5) - 0.12
        y0, z0 = levels[0]
        if y < y0 - 3.0: return min(z, K * x + z0 - 3.0 - (y0 - 3.0 - y) * 0.3)  # nothing in front may hide the track
        for (ya, _), (yb, zb) in zip(levels, levels[1:]):
            if ya + 2.6 < y < yb - 3.0: return min(z, K * x + zb - 6.5 - (yb - 3.0 - y) * 0.45)
        return z
    grid(-110, 110, -75, max(y for y, _ in levels) + 32, 300, 220, h, m)
    return h

def _bank(tall=False):
    """gravel shoulder + stone footing under the drawn line, so the track reads from far away"""
    obj([(-100, -3.3, -1.9), (100, -3.3, -1.9), (100, -1.5, -0.32), (-100, -1.5, -0.32)], [(0, 1, 2, 3)], gravel())
    w = flat("#4b4248", 0.9, vary=0.45); r = random.Random(77); x = -100.0
    while x < 100:
        L = r.uniform(0.9, 2.2); box((x + L / 2, -3.35, -2.45 + r.uniform(-0.1, 0.1)), (L - 0.08, 0.7, 1.15 + r.uniform(-0.15, 0.2)), w, bevel=0.14); x += L
    box((0, -3.7, -1.86), (200, 0.3, 0.14), snow("ledge", bump=0.8, scale=3))
    if tall:  # higher ledge: a viaduct-like stone wall so the track reads from below
        x = -101.0
        while x < 100:
            L = r.uniform(1.1, 2.6)
            for row in range(2): box((x + L / 2 + row * 0.7, -3.3, -3.75 - row * 1.25), (L - 0.1, 0.7, 1.15), flat("#3f383d", 0.9, vary=0.5), bevel=0.14)
            x += L

def _slope_track(y, dz, side=1):
    c = collect(f"trk{y}", lambda: (track(200), _bank(y > 0), catenary(-70, 70, 30, side)))
    inst(c, (0, y, dz), (0, -math.atan(K), 0))

def _scatter_pines(h, bands, seed=8, n=150):
    r = random.Random(seed); spots = []
    while len(spots) < n:
        x, y = r.uniform(-60, 60), r.uniform(-70, 44)
        if any(a <= y <= b for a, b in bands): spots.append(((x, y, h(x, y) - 0.25), r.uniform(0.55, 1.25)))
    pines(spots)

def scene_slope():
    B.ST["fog"] = FOG
    h = _slope_terrain([(0, 0)]); _slope_track(0, 0); _scatter_pines(h, [(-70, -15), (7, 30)], n=170)
    mountains(seed=3.0, gap=-260); dawn((-0.35, 1, 0.16), 0.7); keylight(3.6, "#ffb981", (-0.82, -0.42, 0.36))
    S = 12.0; f = 85 / 36 * 720; D = f / S
    cam((0, -D, 0), (0, 0, 0), 85, shift=(0, 0.04))
    return {"A": px((-30, 0, -30 * K)), "B": px((30, 0, 30 * K))}

def scene_twin(sunrise=False):
    B.ST["fog"] = FOG
    h = _slope_terrain([(0, 0), (40, 30)]); _slope_track(0, 0); _slope_track(40, 30); _scatter_pines(h, [(-70, -15), (7, 30)], n=190)
    mountains(seed=7.0, gap=-220, base=70, peak=400); dawn((-0.14, 1, 0.19)); keylight(3.0, "#ffb67a", (-0.6, -0.6, 0.3))
    S = 10.0; f = 85 / 36 * 720; D = f / S
    cam((0, -D, 6), (0, 0, 6), 85, shift=(0, 0.02))
    return {"A": px((-30, 0, -30 * K)), "B": px((30, 0, 30 * K)), "C": px((-30, 40, 30 - 30 * K)), "D": px((30, 40, 30 + 30 * K)), "sun": px((-0.14 * 2000, 2000 - D, 6 + 0.19 * 2000))}

def _ground_snow(x0=-60, x1=60, y0=-20, y1=420, z=-0.78, seed=11):
    m = snow("ground", bump=0.35, scale=1.0)
    def h(x, y): return z + fbm(x, y, 0.16, seed) * 0.16 + fbm(x, y, 0.02, seed + 3) * 0.8 * min(1, max(0, (abs(x) - 14) / 16))
    grid(x0, x1, y0, y1, 200, 330, h, m)

def _pebbles(x0, x1, y0, y1, n, seed=4):
    def one():
        cyl((0, 0, 0), 0.06, 0.07, flat("#6f6862", 0.9, vary=0.35), r2=0.035, n=6)
    c = collect("peb", one); r = random.Random(seed)
    for i in range(n):
        inst(c, (r.uniform(x0, x1), r.uniform(y0, y1), -0.3 + r.uniform(-0.02, 0.04)), (r.uniform(-1, 1), r.uniform(-1, 1), r.uniform(0, 6)), r.uniform(0.6, 1.6))

def _ytrack(x, y0=-25, L=300, mast=None):
    c = collect(f"ytr{x}{y0}", lambda: (track(L, 0), catenary(8, L - 20, 36, mast) if mast else None))
    inst(c, (x, y0, 0), (0, 0, math.pi / 2))

def _station(p):
    x, y = p; red = tex_red = flat("#8e3326", 0.85, vary=0.2); wht = flat("#e8e2d6", 0.7)
    box((x, y, 2.4), (6, 13, 4.8), red)
    for k in range(32): box((x + 3.02, y - 6.3 + k * 0.4, 2.4), (0.04, 0.06, 4.8), flat("#76291f", 0.85))
    prism([(-3.5, 0), (3.5, 0), (0, 2.6)], 13.6, flat("#3a2a28", 0.7), p=(x, y, 4.8))
    for s in (-1, 1): rod((x + s * 3.55, y - 6.85, 4.85), (x, y - 6.85, 7.5), 0.24, snow("roof", bump=0.8, scale=3))
    o = prism([(-3.6, 0.12), (-3.3, 0.0), (0, 2.45), (3.3, 0.0), (3.6, 0.12), (0, 2.85)], 13.4, snow("roof", bump=0.8, scale=3), p=(x, y, 4.85))
    for k in range(4):
        yy = y - 4.6 + k * 3.1
        box((x + 3.05, yy, 2.5), (0.08, 1.25, 1.7), wht); box((x + 3.1, yy, 2.5), (0.05, 1.0, 1.45), glow("#ffbe6a", 2.2)); box((x + 3.13, yy, 2.5), (0.03, 0.07, 1.45), wht); box((x + 3.13, yy, 2.55), (0.03, 1.0, 0.07), wht)

def _mine(y=700):
    rock = snow("mine", rock="#4b3a3a", lo=0.7, hi=0.92, bump=0.4, scale=0.15)
    def h(x, yy):
        d = math.hypot((x - 60) / 1.7, (yy - y - 170))
        t = max(0.0, 1 - d / 210); step = math.floor(t * 9) / 9 + min(1, (t * 9 % 1) * 3) / 9
        return -6 + 135 * min(step, 0.78) + fbm(x, yy, 0.03, 9) * 5
    grid(-300, 420, y, y + 340, 260, 130, h, rock, smooth=False)
    for i, (x, z) in enumerate(((10, 66), (80, 96), (-40, 34))):
        box((x, y + 60 + i * 30, z), (24, 10, 14), flat("#5a3a34", 0.8)); rod((x, y + 55 + i * 30, z + 7), (x + 2, y + 55 + i * 30, z + 34), 1.6, flat("#4a4c55", 0.6, 0.6))
        for k in range(6): box((x - 9 + k * 3.6, y + 54.8 + i * 30, z - 1), (1.2, 0.3, 2.4), glow("#ffc87a", 3))

def _yard_base(wag=True, station=True):
    B.ST["fog"] = ("#b4a8c4", 120.0, 1500.0)
    _ground_snow(); _ytrack(0, mast=None); _ytrack(4.6, mast=1); _ytrack(-4.6, mast=-1)
    for x in (0, 4.6, -4.6): _pebbles(x - 1.6, x + 1.6, -14, 24, 2400, int(x * 10) + 60)
    if wag:
        c = collect("wg", lambda: wagon(True, 220, 3))
        for i in range(34): inst(c, (4.6, 6.0 + i * 10.9, 0), (0, 0, math.pi / 2))
    if station: _station((-11.5, 22))
    pines([((s * (14 + (i * 7 % 11)), 14 + i * 9.0, -0.8), 1.0 + (i % 3) * 0.3) for i in range(20) for s in (-1, 1) if not (s < 0 and 12 < 14 + i * 9 < 34)])
    mountains(900, 1700, -20, 260, 11.0); _mine(520)
    dawn((-0.45, 1, 0.2)); keylight(3.0)

def scene_yard_a():
    """townsfolk: eye-level camera beside the tracks, station left, wagons right"""
    _yard_base()
    cam((-0.6, -7.5, 0.95), (0.1, 6, 0.95), 36, shift=(0, 0.047), dof=(14.0, 2.4))
    return {"horizon": px((0.1, 300, 0.95))}

def scene_yard_b():
    """the long line of loaded wagons running to the horizon"""
    _yard_base(station=False)
    for x in (-1.2, -3.3): box((x, 1.5, 0.6), (0.14, 0.14, 2.8), flat("#6a4a30", 0.8))
    box((-2.25, 1.45, 2.45), (2.6, 0.12, 1.25), flat("#6a4a30", 0.8), bevel=0.02)
    box((-2.25, 1.37, 2.45), (2.4, 0.04, 1.05), flat("#1f2f29", 0.9), bevel=0.01)
    cam((-1.4, -7.0, 4.6), (2.6, 24, 1.2), 34, shift=(0, 0.02), dof=(11.0, 3.2))
    return {"s0": px((-3.45, 1.34, 2.97)), "s1": px((-1.05, 1.34, 2.97)), "s2": px((-1.05, 1.34, 1.93)), "s3": px((-3.45, 1.34, 1.93)),
            "f1": px((-3.2, 3.0, -0.6))}

def scene_diesel():
    B.ST["fog"] = ("#b4a8c4", 120.0, 1500.0)
    _ground_snow(y1=300); ang = math.radians(62)
    c = collect("dz", lambda: (diesel(), track(70)))
    O = Vector((4.2, 11.0, 0))
    inst(c, tuple(O), (0, 0, ang))
    _ytrack(-7.5, mast=-1)
    pines([((-16 - (i % 4) * 3, 10 + i * 8.0, -0.8), 1.1 + (i % 3) * 0.3) for i in range(14)] + [((16 + (i % 3) * 4, 6 + i * 8.0, -0.8), 1.2) for i in range(14)])
    mountains(700, 1500, -20, 250, 21.0); dawn((-0.5, 1, 0.14)); keylight(3.2)
    cam((-1.2, -6.5, 0.95), (0.3, 6, 0.95), 32, shift=(0, 0.047), dof=(10.0, 2.4))
    R = lambda p: tuple(O + Vector((p[0] * math.cos(ang) - p[1] * math.sin(ang), p[0] * math.sin(ang) + p[1] * math.cos(ang), p[2])))
    return {"stack": px(R((0.6, 0, 4.45))), "hit": px(R((-7.6, -1.5, 1.9))), "nose": px(R((-10.3, 0, 2.2)))}

def scene_board():
    _yard_base(station=True)
    wood = flat("#54361f", 0.6, vary=0.3)
    for x in (-1.5, 1.5): box((x, 2.62, 0.7), (0.14, 0.14, 3.0), wood, bevel=0.02)
    box((0, 2.6, 2.35), (3.2, 0.12, 2.1), wood, bevel=0.02)
    box((0, 2.52, 2.35), (2.94, 0.04, 1.84), flat("#1f2f29", 0.9, vary=0.3))
    rod((-1.3, 2.5, 1.4), (1.3, 2.5, 1.4), 0.035, wood)
    cam((0, -2.5, 0.95), (0, 2.6, 0.95), 40, shift=(0, 0.047), dof=(5.0, 2.4))
    return {"b0": px((-1.47, 2.5, 3.27)), "b1": px((1.47, 2.5, 3.27)), "b2": px((1.47, 2.5, 1.43)), "b3": px((-1.47, 2.5, 1.43)),
            "horizon": px((0, 300, 0.95))}

def _studio(k=1.0):
    B.ST["fog"] = None
    sky([(0.0, "#2a3348"), (0.5, "#6a7fa8"), (1.0, "#a9b8d8")], k, clouds=False)

def scene_speedo():
    _studio(0.5)
    box((0, 0.25, 0), (4.0, 0.2, 6.0), flat("#2c3440", 0.45, 0.6, vary=0.25))
    for x in (-0.86, 0.86):
        for z in (-1.3, 1.45): o = cyl((x, 0.13, z), 0.05, 0.06, steel(), n=16); o.rotation_euler.x = math.pi / 2
    B.torus((0, 0.02, 0.18), 0.82, 0.075, steel("#c9ccd2", 0.2))
    o = cyl((0, 0.12, 0.18), 0.82, 0.05, flat("#efe8d4", 0.55, vary=0.05), n=64); o.rotation_euler.x = math.pi / 2
    for i in range(41):
        a = math.radians(225 - i * 6.75); big = i % 5 == 0
        o = box((math.cos(a) * 0.7, 0.085, 0.18 + math.sin(a) * 0.7), (0.1 if big else 0.05, 0.02, 0.022 if big else 0.012), flat("#c0362c" if i > 30 else "#20242c", 0.6, vary=0))
        o.rotation_euler.y = -a
    for i, c in enumerate(("#3ad06a", "#f0b429", "#d9453a")):
        o = cyl((-0.42 + i * 0.42, 0.1, -1.0), 0.09, 0.08, glow(c, 1.6 if i == 0 else 0.5), n=24); o.rotation_euler.x = math.pi / 2
        B.torus((-0.42 + i * 0.42, 0.08, -1.0), 0.11, 0.022, steel())
    sun((-0.5, -0.8, 0.6), "#ffe0b4", 2.6, 8); sun((0.8, -0.3, -0.2), "#9ab8ff", 1.2, 8)
    cam((0, -4.2, 0), (0, 0, 0), 70, dof=(4.25, 1.4))
    return {"c": px((0, 0.07, 0.18)), "r": px((0.7, 0.07, 0.18))}

def scene_cab():
    B.ST["fog"] = None
    wall = flat("#394150", 0.55, 0.4, vary=0.25); trim = dark("#171a20"); desk = flat("#4a5260", 0.45, 0.5, vary=0.2)
    # front wall with the windscreen cut out (the outside is drawn behind in 2D)
    box((-2.0, 3.0, 2.0), (0.9, 0.12, 4.6), wall); box((2.0, 3.0, 2.0), (0.9, 0.12, 4.6), wall)
    box((0, 3.0, 3.75), (3.2, 0.12, 1.1), wall); box((0, 3.0, 0.65), (3.2, 0.12, 1.5), wall)
    for x in (-1.55, 1.55): box((x, 2.9, 2.3), (0.14, 0.14, 1.95), trim, bevel=0.04)
    for z in (1.42, 3.18): box((0, 2.9, z), (3.24, 0.14, 0.14), trim, bevel=0.04)
    rod((0.35, 2.84, 1.45), (0.95, 2.84, 2.5), 0.02, trim)  # wiper
    for x in (-2.5, 2.5): box((x, 1.0, 2.0), (0.12, 4.2, 4.6), wall)
    box((0, 1.0, -0.1), (5.2, 4.4, 0.12), flat("#2b2e34", 0.8)); box((0, 1.0, 4.3), (5.2, 4.4, 0.12), wall)
    box((0, 2.35, 0.95), (3.9, 0.9, 0.28), desk, bevel=0.1); box((0, 2.75, 0.4), (3.6, 0.3, 1.0), wall)
    for i, x in enumerate((-1.15, -0.55, 0.05)):
        o = cyl((x, 2.05, 1.14), 0.2, 0.05, flat("#e8e2cc", 0.5, vary=0), n=32); o.rotation_euler.x = math.radians(38)
        B.torus((x, 2.03, 1.165), 0.21, 0.028, steel(), flat_=True)
    for i in range(7): cyl((0.55 + (i % 4) * 0.17, 2.1 - (i // 4) * 0.2, 1.12), 0.045, 0.07, glow(("#3ad06a", "#f0b429", "#d9453a")[i % 3], 1.2), n=14)
    cyl((1.35, 2.15, 1.14), 0.17, 0.1, trim, n=28)  # brake lever base
    box((-1.45, 1.6, 0.55), (0.75, 0.7, 0.16), flat("#1f2630", 0.7), bevel=0.08); box((-1.5, 1.95, 1.15), (0.72, 0.16, 1.15), flat("#1f2630", 0.7), bevel=0.1)
    cyl((-1.45, 1.6, 0.2), 0.09, 0.6, steel(), n=14)
    sky([(0.0, "#c9b6c8"), (0.4, "#8b9cc8"), (1.0, "#44598a")], 0.9, clouds=False)
    B.point((0.0, -0.4, 3.6), 190, "#ffd9a8", 0.6); sun((0.25, 1.0, 0.45), "#ffc58e", 3.0, 4)
    B.point((-1.8, 1.6, 2.8), 45, "#9ec0ff", 0.3); B.point((1.9, -1.0, 1.8), 60, "#ffcf9a", 0.5)
    cam((0, -1.55, 2.05), (0, 2.6, 1.85), 30)
    return {"w0": px((-1.55, 2.95, 3.18)), "w1": px((1.55, 2.95, 1.42)), "lever": px((1.35, 2.15, 1.2)), "floor": px((0.0, 1.0, 0.0)),
            "seat": px((-1.45, 1.55, 0.63)), "desk": px((0, 1.9, 1.09))}

def scene_brake(hot):
    B.ST["fog"] = None
    _ground_snow(-30, 30, -10, 60, -0.78, 31); _pebbles(-3.0, 3.0, -3.4, 2.0, 3200, 9)
    track(40)
    R = 0.62
    tread = glow("#ff5a00", 1.7) if hot else flat("#aeb2b8", 0.25, 1.0, vary=0.1)
    for rr, depth, y, m in ((R, 0.16, -0.72, tread), (R * 0.9, 0.18, -0.72, steel("#8a6a5a" if hot else "#777b82", 0.4)), (R * 0.78, 0.2, -0.72, dark("#2b2d33", 0.45)), (R * 0.3, 0.3, -0.72, steel()), (R * 0.12, 0.38, -0.72, dark())):
        o = cyl((0, y, R), rr, depth, m, n=96); o.rotation_euler.x = math.pi / 2
    o = cyl((0, -0.72 + 0.1, R), R + 0.07, 0.04, dark("#43464c", 0.4), n=96); o.rotation_euler.x = math.pi / 2
    for k in range(8):
        a = k * math.pi / 4 + 0.2; o = cyl((math.cos(a) * R * 0.54, -0.85, R + math.sin(a) * R * 0.54), 0.065, 0.05, dark("#0e0f12"), n=20); o.rotation_euler.x = math.pi / 2
    # brake shoe hugging the right side of the tread, hanger above it
    ang = [math.radians(-42 + i * 7) for i in range(13)]
    pts = [(math.cos(a) * (R + 0.012), R + math.sin(a) * (R + 0.012)) for a in ang] + [(math.cos(a) * (R + 0.17), R + math.sin(a) * (R + 0.17)) for a in reversed(ang)]
    prism(pts, 0.17, glow("#ff7200", 2.8) if hot else flat("#5a4a44", 0.6, 0.7), p=(0, -0.74, 0), bevel=0.015)
    pts2 = [(math.cos(a) * (R + 0.17), R + math.sin(a) * (R + 0.17)) for a in ang] + [(math.cos(a) * (R + 0.25), R + math.sin(a) * (R + 0.25)) for a in reversed(ang)]
    prism(pts2, 0.2, dark("#33363d", 0.4), p=(0, -0.74, 0), bevel=0.02)
    rod((R + 0.24, -0.76, R), (R + 0.36, -0.76, R + 0.85), 0.055, dark("#2c2f36"))
    for p in ((R + 0.24, R), (R + 0.36, R + 0.85)):
        o = cyl((p[0], -0.84, p[1]), 0.07, 0.08, steel(), n=20); o.rotation_euler.x = math.pi / 2
    box((-0.2, -0.3, 1.55), (3.4, 0.45, 0.4), flat("#2a2c33", 0.5, 0.6), bevel=0.08); box((-1.25, -0.35, 1.05), (0.5, 0.4, 0.75), dark(), bevel=0.1)
    box((0.2, 0.25, 2.55), (4.6, 0.3, 1.5), paint("#d99a14", 0.45, 0.2, z=2.4), bevel=0.08)
    for i in range(6): box((-1.1 + i * 0.45, 0.07, 2.55), (0.3, 0.06, 1.0), dark("#17181c"))
    for i in range(3): cyl((-0.8, -0.95, 0.98 + i * 0.08), 0.13, 0.05, steel("#6a6d73"), n=20)
    cyl((-0.8, -0.95, 1.1), 0.08, 0.5, dark(), n=14)
    mountains(500, 1100, -30, 160, 31.0); pines([((-12 + i * 4.1, 16 + (i % 3) * 5, -0.8), 1.2) for i in range(8)])
    dawn((-0.4, 1, 0.1), 0.6); keylight(2.4 if not hot else 1.4)
    if hot: B.point((R + 0.05, -1.3, R - 0.1), 26, "#ff7a2a", 0.15)
    cam((0.15, -3.6, 1.1), (0.12, -0.72, 0.82), 52, dof=(2.9, 1.6))
    return {"c": px((0, -0.82, R)), "r": px((R, -0.82, R)), "shoe": px((R + 0.05, -0.83, R - 0.25)), "rail": px((0, -0.72, 0))}

def scene_switch():
    _studio(0.45)
    box((0, 0.3, 0), (4.0, 0.2, 6.0), flat("#3a434f", 0.45, 0.6, vary=0.25))
    box((0, 0.14, 0.1), (1.7, 0.12, 2.3), flat("#8b909a", 0.3, 0.85, vary=0.2), bevel=0.06)
    for x in (-0.72, 0.72):
        for z in (-0.9, 1.1): o = cyl((x, 0.05, z), 0.06, 0.06, steel("#c9ccd2"), n=18); o.rotation_euler.x = math.pi / 2
    box((0, 0.06, 0.82), (1.1, 0.04, 0.34), flat("#14161c", 0.5), bevel=0.02)
    B.torus((0, 0.05, -0.12), 0.27, 0.06, steel("#c9ccd2", 0.2))
    o = cyl((0, 0.06, -0.12), 0.25, 0.1, dark("#202228"), n=40); o.rotation_euler.x = math.pi / 2
    o = cyl((-0.5, 0.06, -0.75), 0.08, 0.08, glow("#3a4a3a", 0.3), n=24); o.rotation_euler.x = math.pi / 2
    sun((-0.6, -0.8, 0.5), "#ffe0b4", 2.8, 6); sun((0.8, -0.3, -0.3), "#8fb0ff", 1.4, 6)
    cam((0, -4.4, 0), (0, 0, 0), 62, dof=(4.45, 1.3))
    return {"base": px((0, 0.0, -0.12)), "label": px((0, 0.02, 0.82)), "labelR": px((0.55, 0.02, 0.82)), "lamp": px((-0.5, 0.0, -0.75))}

def scene_bike():
    B.ST["fog"] = ("#22304e", 25.0, 320.0)
    m = snow("night", bump=0.35, scale=1.0)
    grid(-40, 40, -14, 140, 200, 300, lambda x, y: fbm(x, y, 0.2, 41) * 0.12 + min(1, max(0, (abs(y - 2) - 5) / 14)) * fbm(x, y, 0.05, 43) * 2.0, m)
    box((0, 1.2, 0.015), (40, 2.6, 0.06), snow("path", tint=(0.55, 0.62, 0.76), bump=0.5, scale=3))
    r = random.Random(12)
    pines([((r.uniform(-22, 22), r.uniform(15, 60), -0.1), r.uniform(0.6, 1.5)) for i in range(90)])
    cyl((1.75, 2.9, 1.9), 0.07, 3.8, dark("#1a1c22"), n=12); rod((1.75, 2.9, 3.75), (1.2, 2.9, 3.85), 0.05, dark("#1a1c22"))
    o = cyl((1.2, 2.9, 3.74), 0.2, 0.16, glow("#ffcf7a", 22), r2=0.07, n=20)
    B.point((1.2, 2.7, 3.5), 190, "#ffc070", 0.2)
    mountains(450, 1000, -20, 140, 41.0)
    sky([(0.0, "#3a5080"), (0.2, "#1d2c55"), (0.7, "#070d24")], 1.0, 0.8, clouds=False, stars=True)
    sun((0.5, -0.6, 0.6), "#8fb4ff", 0.8, 3)
    cam((0, -6.2, 1.5), (0, 1.2, 1.55), 40, dof=(7.4, 2.0))
    return {"g0": px((-2.0, 1.2, 0.05)), "g1": px((2.0, 1.2, 0.05)), "lamp": px((1.2, 2.9, 3.7))}

def scene_map():
    B.ST["fog"] = None
    # top-down relief: coast and fjord on the left (Norway), high plateau and the mine on the right (Sweden)
    def coast(y): return -13 + 3.5 * fbm(0.0, y, 0.07, 51)
    route = [(16.5, -13.0), (12.0, -9.0), (9.5, -3.5), (4.0, -1.0), (0.5, 3.5), (-4.5, 5.0), (-8.0, 9.5), (-12.5, 10.5)]
    def dist_route(x, y):
        best = 99.0
        for (ax, ay), (bx, by) in zip(route, route[1:]):
            t = max(0.0, min(1.0, ((x - ax) * (bx - ax) + (y - ay) * (by - ay)) / ((bx - ax) ** 2 + (by - ay) ** 2)))
            best = min(best, math.hypot(x - ax - t * (bx - ax), y - ay - t * (by - ay)))
        return best
    def fjord(x, y): return math.hypot((x + 17) / 1.0, (y - 11.2 - 1.4 * math.sin(x * 0.5)) * 2.4) - 8.0
    def h(x, y):
        land = min(1.0, max(0.0, (x - coast(y)) / 5.0))
        z = land * (0.6 + 3.0 * ridge(x, y, 0.055, 53) ** 3.0 + fbm(x, y, 0.16, 55) * 0.3 + max(0, x) * 0.03) - 0.25
        d = dist_route(x, y); z = z if d > 2.2 else 0.35 + (z - 0.35) * (d / 2.2) ** 2
        if fjord(x, y) < 1.6: z = min(z, -0.3 + max(0.0, fjord(x, y)) * 0.5)
        return z
    grid(-30, 30, -42, 42, 300, 420, h, snow("map", rock="#4a4656", lo=0.6, hi=0.82, bump=0.3, scale=2.5))
    w = flat("#15466e", 0.12, 0.3, vary=0.3)
    obj([(-40, -50, 0.0), (40, -50, 0.0), (40, 50, 0.0), (-40, 50, 0.0)], [(0, 1, 2, 3)], w)
    pines([((x, y, h(x, y) - 0.1), 0.16) for i, (x, y) in enumerate([(random.Random(i).uniform(-10, 24), random.Random(i + 999).uniform(-26, 24)) for i in range(520)]) if h(x, y) < 1.3 and h(x, y) > 0.2 and dist_route(x, y) > 1.0])
    sky([(0.0, "#c9a8b8"), (1.0, "#7f94c4")], 0.55, clouds=False); sun((-0.7, 0.35, 0.45), "#ffc99a", 3.2, 2)
    cam((0, -21, 62), (0, -1.0, 0), 58)
    return {"route": [px((x, y, max(0.05, h(x, y)) + 0.12)) for x, y in route]}

# ---------- sprites ----------
def sprite(kind, ppm=SPRITE_PPM):
    B.ST["fog"] = None
    if kind == "loco": info = loco(); x0, x1, z1 = -12.0, 12.0, 6.4
    elif kind == "diesel": info = diesel(); x0, x1, z1 = -11.2, 11.2, 5.0
    else: info = wagon(load=(kind == "wagon")); x0, x1, z1 = -5.7, 5.7, 4.5
    z0 = -0.1; W, H = x1 - x0, z1 - z0
    sky(DAWN, 1.0, 0.9, False); keylight(3.6, "#ffc99a", (-0.45, -0.7, 0.45)); sun((0.7, 0.4, 0.5), "#9fc0ff", 2.0, 4)
    c = bpy.data.cameras.new("c"); c.type = "ORTHO"; c.sensor_fit = "HORIZONTAL"; c.ortho_scale = W
    o = bpy.data.objects.new("c", c); bpy.context.scene.collection.objects.link(o); o.location = ((x0 + x1) / 2, -60, (z0 + z1) / 2); o.rotation_euler = (math.pi / 2, 0, 0); bpy.context.scene.camera = o
    w, h = round(W * ppm), round(H * ppm)
    P = lambda p: [round((p[0] - x0) * ppm, 1), round((z1 - p[2]) * ppm, 1)]
    meta = {"w": w, "h": h, "ppm": ppm, "origin": P((0, 0, 0)), "wheels": [P((x, 0, z)) + [round(r * ppm, 1)] for x, z, r in info["wheels"]]}
    for k in ("panto", "stack", "cab"):
        if k in info: meta[k] = P(info[k])
    return meta, (w, h)

SCENES = {"slope": scene_slope, "twin": scene_twin, "yard_a": scene_yard_a, "yard_b": scene_yard_b, "diesel": scene_diesel, "board": scene_board,
          "speedo": scene_speedo, "cab": scene_cab, "brake_cold": lambda: scene_brake(False), "brake_hot": lambda: scene_brake(True),
          "switch": scene_switch, "bike": scene_bike, "map": scene_map}
SPRITES = {"s_loco_hi": "loco", "s_loco": "loco", "s_diesel": "diesel", "s_wagon": "wagon", "s_wagon_e": "wagon_e"}
ALPHA = {"cab"}
EXPOSURE = {"slope": -0.1, "twin": -0.1, "bike": 0.3, "speedo": 0.0, "switch": 0.45, "cab": 0.6, "brake_hot": -0.15, "map": -0.1}

def render(out, job, samples):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene; pct = int(os.environ.get("PCT", "150")); size = (720, 1280)
    sc.render.resolution_x, sc.render.resolution_y = size  # before the scene: anchor projection needs the real aspect
    if job in SPRITES: meta, size = sprite(SPRITES[job], 112 if job.endswith("_hi") else SPRITE_PPM); pct = round(pct / 1.5)
    else: meta = SCENES[job]()
    if job in ("yard_a", "yard_b", "diesel", "board"):  # same weathering, settled snow and rim light as the 3D trains
        import ore3d
        for m in list(bpy.data.materials):
            if m.name.startswith("f"): ore3d._weathering(m)
        sun((-0.75, 0.65, 0.3), "#ff9a50", 4.0, 1.0)
    r = sc.render; r.engine = "CYCLES"; sc.cycles.device = "CPU"; sc.cycles.samples = samples; sc.cycles.use_adaptive_sampling = True; sc.cycles.adaptive_threshold = 0.02
    sc.cycles.use_denoising = True; sc.cycles.denoiser = "OPENIMAGEDENOISE"; sc.cycles.max_bounces = 6; sc.cycles.transparent_max_bounces = 8
    r.resolution_x, r.resolution_y, r.resolution_percentage = size[0], size[1], pct
    alpha = job in ALPHA or job in SPRITES; r.film_transparent = alpha
    sc.view_settings.view_transform = "AgX"; sc.view_settings.look = "AgX - Medium High Contrast"
    sc.view_settings.exposure = EXPOSURE.get(job, 0.15)
    if alpha: r.image_settings.file_format = "PNG"; r.image_settings.color_mode = "RGBA"; r.filepath = os.path.join(out, job + ".png")
    else: r.image_settings.file_format = "JPEG"; r.image_settings.quality = 93; r.filepath = os.path.join(out, job + ".jpg")
    json.dump(meta, open(os.path.join(out, job + ".json"), "w"))
    if not os.environ.get("NORENDER"): bpy.ops.render.render(write_still=True)

if __name__ == "__main__":
    import time
    args = sys.argv[1:]; out, smp = os.path.abspath(args[0]), int(args[1]); os.makedirs(out, exist_ok=True)
    for job in args[2:]:
        t0 = time.time(); render(out, job, smp); print(f"DONE {job} {time.time() - t0:.0f}s", flush=True)
