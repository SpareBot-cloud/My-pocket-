# Reusable model library: the future twin-unit electric heavy-haul locomotive and its ore wagon (Arghya's design).
# Length along x, rail top z=0, cab toward -x, built in metres. loco() is one 18 m half; loco(rear=True) is the other half
# (the caller turns it round). wagon() is 10.9 m. Parts with y < -1 are mirrored to the far side by ore3d.merged().
# usage: python oretrain.py <out.blend>   saves all four vehicles, with materials and textures packed, for later videos.
import sys, os, math, random
import bpy, bmesh
from mathutils import Vector

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from bridge import flat, box, cyl, obj
from orereal import paint

# ---------- shapes ----------
def rod(a, b, r, m, n=8):
    a, b = Vector(a), Vector(b); d = b - a
    o = cyl(tuple((a + b) / 2), r, d.length, m, n=n); o.rotation_euler = d.to_track_quat("Z", "Y").to_euler(); return o

def tube(pts, r, m, n=8):
    for a, b in zip(pts, pts[1:]): rod(a, b, r, m, n)

def disc(p, r, w, m, n=36, axis="y"):
    o = cyl(p, r, w, m, n=n)
    if axis == "y": o.rotation_euler.x = math.pi / 2
    if axis == "x": o.rotation_euler.y = math.pi / 2
    return o

def ring(p, R, r, m, axis="z", nu=20, nv=6):
    """torus: coil springs, fan guards, hand wheels"""
    v = []
    for i in range(nu):
        a = 2 * math.pi * i / nu
        for j in range(nv):
            b = 2 * math.pi * j / nv; q = (R + r * math.cos(b)) * math.cos(a), (R + r * math.cos(b)) * math.sin(a), r * math.sin(b)
            v.append(q if axis == "z" else (q[0], q[2], q[1]) if axis == "y" else (q[2], q[0], q[1]))
    f = [(i * nv + j, ((i + 1) % nu) * nv + j, ((i + 1) % nu) * nv + (j + 1) % nv, i * nv + (j + 1) % nv) for i in range(nu) for j in range(nv)]
    return obj(v, f, m, p=p, smooth=True)

def hull(pts, m, bevel=0.0):
    """faceted hard-surface solid: the convex hull of the points, with crisp bevels"""
    c = sum((Vector(q) for q in pts), Vector()) / len(pts)
    bm = bmesh.new()
    for q in pts: bm.verts.new(Vector(q) - c)
    r = bmesh.ops.convex_hull(bm, input=bm.verts)
    inner = list({g for g in r["geom_interior"] + r["geom_unused"] if isinstance(g, bmesh.types.BMVert)})
    if inner: bmesh.ops.delete(bm, geom=inner, context="VERTS")
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bmesh.ops.dissolve_limit(bm, angle_limit=0.02, verts=bm.verts, edges=bm.edges)
    me = bpy.data.meshes.new("h"); bm.to_mesh(me); bm.free(); me.materials.append(m)
    o = bpy.data.objects.new("h", me); o.location = c; bpy.context.scene.collection.objects.link(o)
    if bevel: md = o.modifiers.new("b", "BEVEL"); md.width = bevel; md.segments = 3; md.limit_method = "ANGLE"; md.angle_limit = 0.4
    return o

def sym(pts):
    """mirror a list of (x, half width, z) across the centre line"""
    return [(x, s * y, z) for x, y, z in pts for s in (-1, 1)]

def plate(x0, x1, z0, z1, y, t, m, bevel=0.0):
    """a flat panel on the -y side"""
    return box(((x0 + x1) / 2, y, (z0 + z1) / 2), (x1 - x0, t, z1 - z0), m, bevel=bevel)

# ---------- materials ----------
def M():
    return dict(
        red=paint("#b51d16", rough=0.26, metal=0.2, coat=0.6, dirt=0.85),
        roof=paint("#33373e", rough=0.42, metal=0.45, coat=0.2, dirt=0.8, low=(3.9, 4.3)),
        chas=paint("#26272b", rough=0.55, metal=0.35, coat=0.0, dirt=1.0, low=(0.3, 1.6)),
        rust=paint("#6a3320", rough=0.6, metal=0.3, coat=0.0, dirt=0.9, low=(1.0, 2.2), tex="rusty_metal_02"),
        rustd=paint("#3b2219", rough=0.6, metal=0.3, coat=0.0, dirt=0.9, low=(1.0, 2.2), tex="rusty_metal_02"),
        steel=flat("#8b8d92", 0.32, 1.0, vary=0.18), tread=flat("#b9bcc2", 0.2, 1.0, vary=0.1),
        iron=flat("#2b2a2b", 0.5, 0.8, vary=0.25), black=flat("#111214", 0.45, 0.2, vary=0), rubber=flat("#0c0c0d", 0.75, vary=0),
        rail=flat("#c8a22a", 0.35, 0.6, vary=0.2), silver=flat("#b9bec6", 0.28, 0.9, vary=0.1), ceramic=flat("#c9c2b4", 0.22, 0.0, vary=0.1),
        glass=flat("#0b121a", 0.02, 0.9, vary=0), wire=flat("#1a1c20", 0.35, 0.8))

# ---------- bogie ----------
def _truck(cx, offs, r, m):
    """three- or two-axle bogie: flanged wheels, axle boxes, coil springs, dampers, brake blocks, sand pipes"""
    for o in offs:
        x = cx + o
        for y in (-0.72, 0.72):
            s = -1 if y < 0 else 1
            disc((x, y, r), r, 0.135, m["iron"]); disc((x, y - s * 0.075, r), r + 0.028, 0.03, m["tread"])
            disc((x, y + s * 0.07, r), r * 0.985, 0.008, m["tread"]); disc((x, y + s * 0.075, r), r * 0.9, 0.012, m["iron"])
            disc((x, y + s * 0.09, r), r * 0.36, 0.05, m["iron"], 20)
        disc((x, 0, r), 0.08, 1.5, m["iron"], 12)
    lo, hi = min(offs) - 0.75, max(offs) + 0.75
    top = r + 0.50
    hull([(cx + x, y, z) for y in (-1.16, -0.96) for x, z in ((lo, r + 0.27), (lo + 0.3, top), (hi - 0.3, top), (hi, r + 0.27), (hi - 0.55, r + 0.17), (lo + 0.55, r + 0.17))], m["chas"], bevel=0.035)
    for k, o in enumerate(offs):
        x = cx + o
        box((x, -1.14, r), (0.36, 0.2, 0.3), m["chas"], bevel=0.05); disc((x, -1.27, r), 0.13, 0.07, m["iron"], 20); disc((x, -1.31, r), 0.055, 0.03, m["steel"], 12)
        for dx in (-0.29, 0.29):  # primary coil springs on their seats
            box((x + dx, -1.13, r - 0.09), (0.17, 0.17, 0.035), m["iron"])
            for j in range(4): ring((x + dx, -1.13, r - 0.04 + j * 0.062), 0.072, 0.019, m["iron"], nu=14)
        for dx in (-r - 0.07, r + 0.07):  # brake blocks against the tread
            if abs(x + dx - cx) < (hi - lo) / 2:
                for y in (-0.72, 0.72): box((x + dx, y, r + 0.02), (0.09, 0.15, 0.34), m["iron"], bevel=0.02); rod((x + dx, y * 1.1, r + 0.15), (x + dx, y * 1.35, r + 0.3), 0.025, m["iron"])
    for x, s in ((cx + lo - cx + 0.3, 1), (cx + hi - cx - 0.3, -1)):
        rod((x, -1.2, top - 0.05), (x + s * 0.34, -1.2, r - 0.05), 0.045, m["iron"]); rod((x, -1.2, top - 0.05), (x + s * 0.17, -1.2, r + 0.2), 0.062, m["chas"])
    for x, s in ((cx + lo - 0.02, -1), (cx + hi + 0.02, 1)):  # sand pipes down to the rail
        for y in (-1, 1): tube([(x, y * 0.95, r + 0.3), (x + s * 0.1, y * 0.85, r - 0.1), (x + s * 0.02, y * 0.74, 0.08)], 0.022, m["iron"])
    for x in (cx - 0.5, cx + 0.5):
        for y in (-0.95, 0.95): disc((x, y, top + 0.13), 0.17, 0.26, m["rubber"], 20, axis="z")  # air springs under the body
    box((cx, 0, r + 0.34), (hi - lo - 0.9, 1.6, 0.22), m["chas"], bevel=0.06)
    return [(cx + o, r, r) for o in offs]

def _insulator(x, y, z, m, n=4):
    for i in range(n): cyl((x, y, z + i * 0.075), 0.095, 0.03, m["ceramic"], n=14)
    cyl((x, y, z + (n - 1) * 0.0375), 0.05, n * 0.075, m["ceramic"], n=10)

def _coupler(x, s, m):
    """centre coupler and brake hoses at the end x; s = which way it points"""
    box((x, 0, 1.06), (0.5, 0.3, 0.24), m["iron"], bevel=0.05)
    hull([(x + s * dx, y, z) for z in (0.93, 1.2) for dx, y in ((0.2, -0.22), (0.45, -0.2), (0.45, -0.07), (0.3, 0.02), (0.4, 0.2), (0.2, 0.18))], m["iron"], bevel=0.035)
    for y in (-0.5, 0.45): tube([(x - s * 0.1, y, 1.1), (x + s * 0.18, y, 0.92), (x + s * 0.22, y * 0.6, 0.72), (x + s * 0.1, y * 0.35, 0.66)], 0.035, m["rubber"])

# ---------- locomotive ----------
def loco(rear=False):
    """one half of the twin-unit electric locomotive, cab toward -x"""
    m = M(); red, roof, chas = m["red"], m["roof"], m["chas"]
    seam, groove = flat("#200807", 0.6, vary=0), flat("#2a0b09", 0.5, 0.2, vary=0)
    # body: faceted aerodynamic nose and long hood with chamfered roof edges
    hull(sym([(-6.9, 1.45, 1.5), (-6.9, 1.45, 3.72), (-6.9, 1.16, 4.0), (-8.35, 1.42, 1.5), (-8.3, 1.36, 2.5), (-8.95, 0.98, 1.5), (-8.92, 0.98, 2.34), (-7.55, 1.06, 3.86), (-7.3, 1.34, 3.72)]), red, bevel=0.09)
    hull(sym([(-6.93, 1.45, 1.5), (-6.93, 1.45, 3.72), (-6.93, 1.16, 4.0), (8.55, 1.45, 1.5), (8.55, 1.45, 3.72), (8.55, 1.16, 4.0), (8.8, 1.3, 1.5), (8.8, 1.3, 3.6)]), red, bevel=0.09)
    # windscreen: rubber seal, two panes, pillar, wipers
    nx, nz = -0.743, 0.669
    def face(t, y, off=0.0): return (-8.92 + 1.37 * t + nx * off, y, 2.34 + 1.52 * t + nz * off)
    hull([face(t, y, o) for t, y in ((0.15, -0.93), (0.15, 0.93), (0.96, -0.99), (0.96, 0.99)) for o in (0.01, 0.045)], m["rubber"], bevel=0.02)
    for s in (-1, 1): hull([face(t, s * y, o) for t, y in ((0.2, 0.05), (0.2, 0.86), (0.91, 0.05), (0.91, 0.92)) for o in (0.045, 0.065)], m["glass"])
    for y in (-0.62, 0.34): tube([face(0.19, y, 0.09), face(0.55, y + 0.22, 0.09)], 0.012, m["black"]); tube([face(0.42, y + 0.17, 0.1), face(0.7, y + 0.27, 0.1)], 0.022, m["rubber"])
    for y in (-0.55, 0.55): o = disc(face(1.03, y, 0.03), 0.055, 0.05, flat("#e9f2ff", 0.3, emit="#e9f2ff", strength=2.5, vary=0), 14, axis="x")
    # cab side window, mirror and door with hand rails and steps (mirrored to the other side)
    hull([(x, y, z) for y in (-1.475, -1.44) for x, z in ((-7.82, 2.66), (-6.7, 2.66), (-6.7, 3.52), (-7.48, 3.52))], m["rubber"], bevel=0.015)
    hull([(x, y, z) for y in (-1.49, -1.46) for x, z in ((-7.74, 2.72), (-6.77, 2.72), (-6.77, 3.45), (-7.46, 3.45))], m["glass"])
    plate(-7.2, -7.17, 2.72, 3.45, -1.5, 0.012, m["black"])
    tube([(-7.86, -1.44, 3.2), (-7.98, -1.66, 3.22)], 0.018, m["black"]); box((-8.0, -1.68, 3.14), (0.07, 0.1, 0.24), m["black"], bevel=0.02)
    for x in (-6.55, -5.75): plate(x, x + 0.022, 1.56, 3.6, -1.455, 0.012, seam)
    plate(-6.55, -5.73, 3.58, 3.6, -1.455, 0.012, seam); plate(-6.42, -5.88, 2.75, 3.38, -1.458, 0.012, m["rubber"], 0.01); plate(-6.37, -5.93, 2.8, 3.33, -1.466, 0.012, m["glass"])
    plate(-5.92, -5.82, 2.3, 2.36, -1.49, 0.05, m["steel"])
    for x in (-6.68, -5.62): tube([(x, -1.46, 1.65), (x, -1.56, 1.72), (x, -1.56, 3.0), (x, -1.46, 3.07)], 0.022, m["rail"])
    for k in range(3):
        box((-6.15, -1.46 - k * 0.03, 1.2 - k * 0.33), (0.62, 0.26, 0.035), m["iron"])
        for x in (-6.45, -5.85): rod((x, -1.34, 1.3 - k * 0.33), (x, -1.45 - k * 0.03, 1.2 - k * 0.33), 0.016, m["iron"])
    # side panels, seams, louvred cooling intakes
    for x in (-5.45, -2.6, 0.35, 3.3, 6.25, 7.6): plate(x, x + 0.024, 1.66, 3.68, -1.452, 0.01, seam)
    plate(-5.45, 8.5, 3.66, 3.68, -1.452, 0.01, seam)
    for x0 in (-4.08, -1.12, 1.83, 4.78):
        plate(x0 - 1.28, x0 + 1.28, 2.24, 3.48, -1.458, 0.022, m["iron"], 0.04)
        for k in range(10): o = box((x0, -1.482, 2.33 + k * 0.118), (2.42, 0.02, 0.075), red); o.rotation_euler.x = 0.55
        for x in (x0 - 0.62, x0, x0 + 0.62): plate(x - 0.016, x + 0.016, 2.27, 3.45, -1.5, 0.014, red)
        plate(x0 - 0.5, x0 + 0.5, 1.82, 2.1, -1.455, 0.012, groove, 0.02)
        for x in (x0 - 0.42, x0 + 0.42): disc((x, -1.47, 1.96), 0.035, 0.02, m["steel"], 10)
    plate(-8.3, 8.7, 1.74, 1.81, -1.462, 0.012, m["silver"])
    box((0.0, 0, 1.54), (17.3, 2.94, 0.26), chas, bevel=0.035)
    for x in (-5.2, -2.7, 2.7, 5.2): plate(x - 0.14, x + 0.14, 1.46, 1.62, -1.485, 0.02, m["rail"])  # jacking points
    # roof: fairings, fans, hatches, insulators, bus bar, horns
    hull(sym([(-6.8, 1.14, 3.96), (-6.4, 0.9, 4.26), (8.2, 0.9, 4.26), (8.55, 1.14, 3.96)]), roof, bevel=0.05)
    for x in (0.9, 5.0):
        hull(sym([(x - 1.75, 0.86, 4.24), (x - 1.5, 0.72, 4.56), (x + 1.5, 0.72, 4.56), (x + 1.75, 0.86, 4.24)]), roof, bevel=0.05)
        for dx in (-0.66, 0.66):
            disc((x + dx, 0, 4.56), 0.52, 0.02, m["black"], 28, axis="z")
            for R in (0.53, 0.34, 0.16): ring((x + dx, 0, 4.6), R, 0.018, m["iron"], nu=28)
            for k in range(4): a = k * math.pi / 4; rod((x + dx - 0.52 * math.cos(a), -0.52 * math.sin(a), 4.605), (x + dx + 0.52 * math.cos(a), 0.52 * math.sin(a), 4.605), 0.012, m["iron"])
        for k in range(12): box((x - 1.3 + k * 0.236, -0.8, 4.4), (0.07, 0.05, 0.2), m["black"]); box((x - 1.3 + k * 0.236, 0.8, 4.4), (0.07, 0.05, 0.2), m["black"])
    for x in (-1.9, 2.95, 7.4):
        _insulator(x, 0.45, 4.32, m); tube([(x, 0.45, 4.57), (x, 0.2, 4.7)], 0.022, m["silver"])
    tube([(-3.2, 0.45, 4.56), (-1.9, 0.45, 4.72), (2.95, 0.45, 4.72), (7.4, 0.45, 4.72)], 0.03, m["silver"])
    for x in (-6.0, -5.2, 7.9): box((x, -0.2, 4.29), (0.55, 0.8, 0.06), roof, bevel=0.02)
    for y, L in ((-0.3, 0.5), (-0.08, 0.36)): tube([(-6.75 + L, y, 4.36), (-6.75, y, 4.36)], 0.035, m["silver"]); disc((-6.77, y, 4.36), 0.075, 0.09, m["silver"], 14, axis="x")
    for y in (0.45, -0.55): tube([(-5.9, y, 4.3), (-5.9, y, 4.75)], 0.01, m["black"])
    # pantograph, raised to the wire
    px_ = -3.8
    for dx in (-0.55, 0.55):
        for y in (-0.5, 0.5): _insulator(px_ + dx, y, 4.3, m, 3)
    for y in (-0.5, 0.5): tube([(px_ - 0.62, y, 4.55), (px_ + 0.62, y, 4.55)], 0.035, m["iron"])
    for dx in (-0.55, 0.55): tube([(px_ + dx, -0.5, 4.55), (px_ + dx, 0.5, 4.55)], 0.035, m["iron"])
    for y in (-0.22, 0.22): tube([(px_ - 0.55, y, 4.58), (px_ + 0.88, y * 0.35, 5.18)], 0.045, m["silver"])
    disc((px_ + 0.88, 0, 5.18), 0.07, 0.24, m["iron"], 14)
    for y in (-0.08, 0.08): tube([(px_ + 0.88, y, 5.18), (px_ - 0.1, y * 2.2, 5.78)], 0.028, m["silver"])
    tube([(px_ - 0.15, 0, 4.58), (px_ + 0.45, 0, 5.02)], 0.022, m["iron"])
    for dx in (-0.17, 0.17):
        tube([(px_ - 0.1 + dx, -0.72, 5.86), (px_ - 0.1 + dx, 0.72, 5.86)], 0.022, m["iron"])
        for s in (-1, 1): tube([(px_ - 0.1 + dx, s * 0.72, 5.86), (px_ - 0.1 + dx, s * 0.92, 5.82), (px_ - 0.1 + dx, s * 1.06, 5.68)], 0.02, m["iron"])
    tube([(px_ - 0.27, 0, 5.79), (px_ + 0.07, 0, 5.79)], 0.02, m["iron"]); tube([(px_ - 0.1, -0.2, 5.78), (px_ - 0.1, 0.2, 5.78)], 0.02, m["iron"])
    # underframe: transformer with cooling fins, pipes, cables
    box((0, 0, 1.29), (17.0, 2.7, 0.28), chas, bevel=0.05)
    hull([(x, y, z) for y in (-1.3, 1.3) for x, z in ((-2.65, 1.14), (2.65, 1.14), (-2.3, 0.4), (2.3, 0.4))], chas, bevel=0.08)
    for k in range(22): plate(-1.9 + k * 0.175, -1.84 + k * 0.175, 0.56, 1.05, -1.33, 0.07, m["iron"])
    for z, rr in ((1.08, 0.04), (0.5, 0.03)): tube([(-2.6, -1.36, z), (2.6, -1.36, z)], rr, m["iron"])
    for x in (-8.0, -2.9, 2.9, 8.0): tube([(x, -1.3, 1.3), (x, -1.36, 0.95), (x + 0.25, -1.3, 0.85)], 0.025, m["rubber"])
    # nose end: plough, buffers, step board, hand rail, coupler
    hull([(-9.5, 0, 0.18), (-9.28, 0, 0.74), (-8.95, -1.36, 0.18), (-8.95, 1.36, 0.18), (-8.72, -1.36, 0.82), (-8.72, 1.36, 0.82), (-9.0, 0, 0.82), (-8.4, -1.36, 0.25), (-8.4, 1.36, 0.25)], chas, bevel=0.05)
    box((-8.8, 0, 0.92), (0.5, 2.85, 0.08), m["iron"], bevel=0.02); box((-8.9, 0, 1.28), (0.14, 2.7, 0.3), chas, bevel=0.04)
    for y in (-0.92, 0.92): disc((-9.1, y, 1.26), 0.1, 0.34, m["steel"], 16, axis="x"); disc((-9.3, y, 1.26), 0.22, 0.07, m["iron"], 24, axis="x")
    for y in (-0.86, -0.3, 0.3, 0.86): tube([(-8.96, y, 1.45), (-9.04, y, 1.5), (-9.04, y, 1.72)], 0.018, m["rail"])
    tube([(-9.04, -0.9, 1.72), (-9.04, 0.9, 1.72)], 0.022, m["rail"])
    _coupler(-9.12, -1, m); _coupler(8.75, 1, m)
    for y in (-0.6, 0.6): box((8.82, y, 2.5), (0.14, 0.62, 2.0), m["rubber"], bevel=0.04)  # gangway seal between the halves
    # headlights (red tail lamps on the rear half)
    lamp = flat("#ff2a1c", 0.3, emit="#ff2a1c", strength=6, vary=0) if rear else flat("#eaf3ff", 0.2, emit="#eaf3ff", strength=22, vary=0)
    for y in (-0.62, 0.62):
        box((-8.955, y, 1.98), (0.05, 0.56, 0.27), m["black"], bevel=0.05)
        for dy in (-0.13, 0.13): disc((-8.985, y + dy, 1.98), 0.085, 0.03, m["silver"], 20, axis="x"); disc((-9.0, y + dy, 1.98), 0.066, 0.02, lamp, 20, axis="x")
    box((-7.46, 0, 3.98), (0.1, 0.5, 0.11), m["black"], bevel=0.03); box((-7.52, 0, 3.98), (0.02, 0.4, 0.055), lamp)
    w = _truck(-5.2, (-1.7, 0, 1.7), 0.62, m) + _truck(5.2, (-1.7, 0, 1.7), 0.62, m)
    return {"wheels": w, "panto": (px_ - 0.1, 0, 5.86), "cab": (-7.3, -1.5, 3.1)}

# ---------- ore wagon ----------
def _fbm(x, y, s, seed):
    from mathutils import noise
    return noise.fractal(Vector((x * s + seed, y * s + seed * 1.7, seed)), 1.0, 2.0, 5)

def wagon(load=True, pellets=2200, seed=1):
    """modern high-capacity ore hopper: ribbed rust-brown steel, ladders, brake wheel, a heap of ore"""
    m = M(); body, trim = m["rust"], m["rustd"]
    hull(sym([(-4.98, 1.54, 3.34), (4.98, 1.54, 3.34), (-4.98, 1.5, 2.55), (4.98, 1.5, 2.55), (-3.55, 1.28, 1.3), (3.55, 1.28, 1.3)]), body, bevel=0.06)
    box((0, -1.55, 3.35), (10.06, 0.13, 0.13), trim, bevel=0.045)
    for x in (-4.98, 4.98): box((x, 0, 3.35), (0.13, 3.2, 0.13), trim, bevel=0.045)
    for k in range(9):  # ribs that follow the side down into the hopper
        x = -4.6 + k * 1.15; zb = 1.34 if abs(x) <= 3.55 else 1.34 + (abs(x) - 3.55) / 1.43 * 1.25
        pts = [(1.3, max(zb, 1.34)), (1.53, max(zb, 2.55)), (1.57, 3.3)]
        for (y0, z0), (y1, z1) in zip(pts, pts[1:]):
            if z1 > z0 + 0.05: hull([(x + dx, -(yy + d), zz) for dx in (-0.055, 0.055) for yy, zz in ((y0, z0), (y1, z1)) for d in (-0.02, 0.075)], trim, bevel=0.012)
    plate(-4.95, 4.95, 2.5, 2.58, -1.54, 0.05, trim, 0.012)
    plate(-0.45, 0.15, 2.72, 3.02, -1.53, 0.03, m["black"]); plate(-0.4, 0.1, 2.76, 2.98, -1.548, 0.012, m["iron"])
    for k in range(34): disc((-4.85 + k * 0.294, -1.625, 3.35), 0.024, 0.02, trim, 8)
    box((0, 0, 1.12), (10.3, 0.7, 0.26), m["chas"], bevel=0.05)
    box((0, -1.2, 1.3), (7.3, 0.14, 0.2), m["chas"], bevel=0.03)
    disc((0.4, -0.75, 0.86), 0.24, 1.7, m["chas"], 20, axis="x")
    for x in (-0.2, 1.0): ring((x, -0.75, 0.86), 0.245, 0.022, m["iron"], axis="x")
    tube([(-5.1, -0.95, 1.02), (-2.0, -0.95, 0.8), (2.0, -0.95, 0.8), (5.1, -0.95, 1.02)], 0.035, m["iron"])
    for s in (-1, 1):  # end frames, buffers-free centre couplers
        x = s * 5.12
        box((x, 0, 1.2), (0.16, 2.9, 0.22), m["chas"], bevel=0.04)
        for y in (-1.35, -0.55, 0.55): rod((x, y, 1.25), (s * 4.5 if abs(y) < 1 else s * 4.75, y, 2.45), 0.05, trim)
        _coupler(s * 5.22, s, m)
    for z in range(6): tube([(5.14, -1.3, 1.45 + z * 0.34), (5.14, -0.82, 1.45 + z * 0.34)], 0.018, m["rail"])  # end ladder
    for y in (-1.3, -0.82): tube([(5.14, y, 1.3), (5.14, y, 3.35), (4.99, y, 3.45)], 0.022, m["rail"])
    ring((-5.24, 0.75, 2.35), 0.27, 0.024, m["iron"], axis="x", nu=28)
    for k in range(3): a = k * math.pi / 3; rod((-5.24, 0.75 - 0.27 * math.cos(a), 2.35 - 0.27 * math.sin(a)), (-5.24, 0.75 + 0.27 * math.cos(a), 2.35 + 0.27 * math.sin(a)), 0.012, m["iron"])
    rod((-5.24, 0.75, 2.35), (-4.95, 0.75, 2.35), 0.025, m["iron"])
    r = random.Random(seed)
    ore = [flat("#33221d", 0.55, 0.4, vary=0.45), flat("#5c3324", 0.6, 0.3, vary=0.3), flat("#221b1d", 0.4, 0.65, vary=0.2), flat("#453530", 0.5, 0.5, vary=0.3)]
    if load:
        def h(x, y):
            a = max(0.0, 1 - (x / 4.85) ** 2) ** 0.55 * max(0.0, 1 - (y / 1.47) ** 2) ** 0.65
            return 3.27 + a * (0.72 + _fbm(x, y, 1.4, seed) * 0.22 + 0.16 * math.sin(x * 2.4 + seed))
        nx_, ny = 80, 26
        v = [(x, y, h(x, y)) for j in range(ny + 1) for y in [-1.47 + 2.94 * j / ny] for i in range(nx_ + 1) for x in [-4.85 + 9.7 * i / nx_]]
        f = [(j * (nx_ + 1) + i, j * (nx_ + 1) + i + 1, (j + 1) * (nx_ + 1) + i + 1, (j + 1) * (nx_ + 1) + i) for j in range(ny) for i in range(nx_)]
        obj(v, f, ore[0])
        bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=1, radius=1.0)
        stones = []
        for k in range(8):
            me = bpy.data.meshes.new("st"); b2 = bm.copy()
            for vv in b2.verts: vv.co *= r.uniform(0.65, 1.35)
            b2.to_mesh(me); b2.free(); me.materials.append(ore[k % 4]); stones.append(me)
        bm.free()
        for i in range(pellets):
            x, y = r.uniform(-4.75, 4.75), r.uniform(-1.4, 1.4)
            o = bpy.data.objects.new("s", stones[i % 8]); o.location = (x, y, h(x, y) + 0.02); s = r.uniform(0.035, 0.105) * (1.6 if i % 61 == 0 else 1)
            o.scale = (s, s * r.uniform(0.7, 1.2), s * r.uniform(0.6, 1.0)); o.rotation_euler = (r.uniform(-1, 1), r.uniform(-1, 1), r.uniform(0, 6))
            bpy.context.scene.collection.objects.link(o); o["solo"] = True
    else:
        box((0, 0, 3.3), (9.8, 2.9, 0.04), flat("#140d0b", 0.9, vary=0.3))
    for x in (-3.55, 3.55): _truck(x, (-0.8, 0.8), 0.46, m)
    return {"wheels": [(x + o, 0.46, 0.46) for x in (-3.55, 3.55) for o in (-0.8, 0.8)]}

# ---------- save the models for later videos ----------
if __name__ == "__main__":
    import ore3d
    bpy.ops.wm.read_factory_settings(use_empty=True)
    meshes = ore3d.vehicles(["loco", "loco_b", "wagon", "wagon_e"])
    names = {"loco": "Electric loco, front half", "loco_b": "Electric loco, rear half", "wagon": "Ore wagon, loaded", "wagon_e": "Ore wagon, empty"}
    for i, (k, me) in enumerate(meshes.items()):
        me.name = names[k]; o = bpy.data.objects.new(names[k], me); o.location = (0, i * 7.0, 0); bpy.context.scene.collection.objects.link(o)
        o.asset_mark()
    for mt in bpy.data.materials:  # drop the scene fog so the models drop into any scene
        nt = mt.node_tree
        if not nt: continue
        out = next((n for n in nt.nodes if n.type == "OUTPUT_MATERIAL"), None)
        if out and out.inputs["Surface"].links and out.inputs["Surface"].links[0].from_node.type == "MIX_SHADER":
            mix = out.inputs["Surface"].links[0].from_node; nt.links.new(mix.inputs[1].links[0].from_socket, out.inputs["Surface"])
    bpy.ops.file.pack_all()
    path = os.path.abspath(sys.argv[1]); os.makedirs(os.path.dirname(path), exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=path, compress=True)
    print("SAVED", path, os.path.getsize(path) // 1000000, "MB")
