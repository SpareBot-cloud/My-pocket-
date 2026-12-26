# Procedural jets for the jet-windmill Short (Style V1.2: real-shaped models, never boxes).
# build(spec) -> Jet: business jet (rear engines, T-tail) or airliner (under-wing engines), with control surfaces that
# move (flaps, ailerons, elevators, rudder), retractable gear, glowing engines and a belly bay holding a ram air turbine (RAT).
# Axes (metres): +x nose, +y port (left), +z up, origin on the fuselage axis at mid length. Parts hang under one root empty.
# Reference: Wikimedia Commons "Bizjet ram air turbine.jpg" and "757 ram air turbine.jpg" (2-blade prop on a generator pod
# on a strut that swings out of a belly bay).
import math, random
import bpy, bmesh
from mathutils import Vector, Matrix

V = Vector
sgn = lambda v: 1.0 if v >= 0 else -1.0

def lin(h):
    def f(v):
        v /= 255
        return v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4
    return (f(int(h[1:3], 16)), f(int(h[3:5], 16)), f(int(h[5:7], 16)), 1.0)

# ---------- materials ----------
_MATS = {}
def mat(name, color="#ffffff", rough=0.4, metal=0.0, coat=0.0, coat_rough=0.04, emit=None, estr=0.0, glass=False, alpha=1.0, grime=0.0, tag=""):
    key = (name, tag)
    if key in _MATS: return _MATS[key]
    m = bpy.data.materials.new(name + tag); m.use_nodes = True; nt = m.node_tree; b = nt.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = lin(color); b.inputs["Roughness"].default_value = rough; b.inputs["Metallic"].default_value = metal
    b.inputs["Coat Weight"].default_value = coat; b.inputs["Coat Roughness"].default_value = coat_rough
    if emit: b.inputs["Emission Color"].default_value = lin(emit); b.inputs["Emission Strength"].default_value = estr
    if glass: b.inputs["Transmission Weight"].default_value = 0.0; b.inputs["Roughness"].default_value = 0.03; b.inputs["Coat Weight"].default_value = 1.0; b.inputs["Coat Roughness"].default_value = 0.01
    if alpha < 1: b.inputs["Alpha"].default_value = alpha
    if grime > 0 and not emit:  # soft dirt that gathers in patches, so large panels are not perfectly flat colour
        geo = nt.nodes.new("ShaderNodeTexCoord"); n = nt.nodes.new("ShaderNodeTexNoise"); n.inputs["Scale"].default_value = 1.7; n.inputs["Detail"].default_value = 7
        mp = nt.nodes.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (0.35, 1.5, 1.5)  # streaks run along the airflow
        nt.links.new(geo.outputs["Object"], mp.inputs["Vector"]); nt.links.new(mp.outputs["Vector"], n.inputs["Vector"])
        mx = nt.nodes.new("ShaderNodeMix"); mx.data_type = "RGBA"; mx.inputs[6].default_value = lin(color)
        dark = [c * 0.55 for c in lin(color)[:3]] + [1.0]; mx.inputs[7].default_value = dark
        rg = nt.nodes.new("ShaderNodeMapRange"); rg.inputs["From Min"].default_value = 0.45; rg.inputs["From Max"].default_value = 0.8; rg.inputs["To Max"].default_value = grime
        nt.links.new(n.outputs["Fac"], rg.inputs["Value"]); nt.links.new(rg.outputs[0], mx.inputs[0]); nt.links.new(mx.outputs[2], b.inputs["Base Color"])
        rr = nt.nodes.new("ShaderNodeMath"); rr.operation = "MULTIPLY_ADD"; nt.links.new(n.outputs["Fac"], rr.inputs[0]); rr.inputs[1].default_value = 0.25; rr.inputs[2].default_value = rough - 0.1
        nt.links.new(rr.outputs[0], b.inputs["Roughness"])
    _MATS[key] = m; return m

# ---------- mesh helpers ----------
def finish(name, bm, mats, crease=38.0, smooth=True):
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    if smooth:
        for f in bm.faces: f.smooth = True
        lim = math.radians(crease)
        for e in bm.edges:
            if len(e.link_faces) == 2 and e.calc_face_angle(0.0) > lim: e.smooth = False
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    for m in mats: me.materials.append(m)
    o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o); return o

def loft(name, rings, mats, mat_fn=None, closed=True, caps=(True, True), crease=38.0, off=(0, 0, 0)):
    """skin through a list of rings (lists of Vector, equal length)"""
    bm = bmesh.new(); o = V(off)
    vs = [[bm.verts.new(p - o) for p in r] for r in rings]; k = len(rings[0])
    for i in range(len(rings) - 1):
        for j in range(k if closed else k - 1):
            f = bm.faces.new((vs[i][j], vs[i][(j + 1) % k], vs[i + 1][(j + 1) % k], vs[i + 1][j]))
            if mat_fn: f.material_index = mat_fn(i, j)
    if closed:
        for end, on in ((0, caps[0]), (-1, caps[1])):
            if on:
                try: bm.faces.new(list(reversed(vs[end])) if end == 0 else vs[end])
                except ValueError: pass
    ob = finish(name, bm, mats, crease); ob.location = o; return ob

def poly(name, pts_faces, mats, crease=60.0):
    bm = bmesh.new(); vs = {}
    for fc, mi in pts_faces:
        ids = []
        for p in fc:
            key = (round(p[0], 5), round(p[1], 5), round(p[2], 5))
            if key not in vs: vs[key] = bm.verts.new(p)
            ids.append(vs[key])
        try: bm.faces.new(ids).material_index = mi
        except ValueError: pass
    return finish(name, bm, mats, crease)

def box(name, c, s, m, rot=(0, 0, 0), bevel=0.0):
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1.0)
    for v in bm.verts: v.co = V((v.co.x * s[0], v.co.y * s[1], v.co.z * s[2]))
    if bevel: bmesh.ops.bevel(bm, geom=list(bm.edges), offset=bevel, segments=(4 if bevel >= 0.04 else 2), affect="EDGES")
    o = finish(name, bm, [m], crease=50.0); o.location = V(c); o.rotation_euler = rot; return o

def tube(name, a, b, r, m, n=14, r2=None):
    a, b = V(a), V(b); d = b - a; L = d.length; z = d.normalized()
    x = z.cross(V((0, 0, 1)) if abs(z.z) < 0.95 else V((1, 0, 0))).normalized(); y = z.cross(x)
    rings = [[a + z * (L * t) + (x * math.cos(2 * math.pi * j / n) + y * math.sin(2 * math.pi * j / n)) * (r + ((r2 if r2 is not None else r) - r) * t) for j in range(n)] for t in (0.0, 1.0)]
    return loft(name, rings, [m], crease=50.0)

def revolve(name, prof, m, n=40, axis="x", c=(0, 0, 0), mats=None, close=False, crease=50.0):
    """surface of revolution about an axis through c; prof = [(along, radius), ...]"""
    rings = []
    for a, r in prof:
        ring = []
        for j in range(n):
            t = 2 * math.pi * j / n; cs, sn = math.cos(t) * r, math.sin(t) * r
            ring.append(V(c) + (V((a, cs, sn)) if axis == "x" else V((cs, sn, a)) if axis == "z" else V((cs, a, sn))))
        rings.append(ring)
    return loft(name, rings, mats or [m], caps=(close, close), crease=crease)

# ---------- airfoil surfaces (wings, tails, blades) ----------
def foil(t, camber, c0=0.0, c1=1.0, n=14):
    """closed airfoil outline in chord units for the chord range [c0, c1]: upper TE->LE then lower LE->TE"""
    def th(x): return 5 * t * (0.2969 * math.sqrt(max(x, 0)) - 0.126 * x - 0.3516 * x * x + 0.2843 * x ** 3 - 0.1036 * x ** 4)
    def cm(x): return camber * (2 * x - x * x) * 0.5
    xs = [c0 + (c1 - c0) * (1 - math.cos(math.pi * i / n)) / 2 for i in range(n + 1)]
    up = [(x, cm(x) + th(x)) for x in xs]; lo = [(x, cm(x) - th(x)) for x in xs]
    pts = list(reversed(up)) + (lo[1:] if c0 == 0.0 else lo)
    return pts

class Sec:
    """one wing/tail section: leading edge point, chord direction, thickness direction, chord length"""
    def __init__(s, le, cd, up, chord, t=0.10, camber=0.02): s.le, s.cd, s.up, s.chord, s.t, s.camber = V(le), V(cd).normalized(), V(up).normalized(), chord, t, camber
    def lerp(a, b, k): return Sec(a.le.lerp(b.le, k), a.cd.lerp(b.cd, k), a.up.lerp(b.up, k), a.chord + (b.chord - a.chord) * k, a.t + (b.t - a.t) * k, a.camber + (b.camber - a.camber) * k)
    def at(s, xc, zc): return s.le + s.cd * (xc * s.chord) + s.up * (zc * s.chord)

def surf(name, fn, e0, e1, mats, c0=0.0, c1=1.0, steps=4, off=None, n=14):
    """loft of fn(eta)->Sec for eta in [e0,e1], chord range [c0,c1]; origin moved to `off` (hinge point) if given"""
    rings = []
    for i in range(steps + 1):
        s = fn(e0 + (e1 - e0) * i / steps); rings.append([s.at(x, z) for x, z in foil(s.t, s.camber, c0, c1, n)])
    return loft(name, rings, mats, off=off or (0, 0, 0), crease=45.0)

# ---------- fuselage ----------
class Fuselage:
    def __init__(s, L, D, cz0=0.0, nose=0.125, tail0=0.58, rt=0.11, up=0.2, n=2.3, nose_drop=0.1):
        s.L, s.R, s.cz0, s.sn, s.st, s.rt, s.up, s.n, s.nd = L, D / 2, cz0, nose, tail0, rt, up, n, nose_drop
    def rs(s, t):  # radius scale at s in [0,1] from the nose
        if t < s.sn: u = t / s.sn; return max(0.02, max(0.0, 1 - (1 - u) ** 1.9) ** 0.68)
        if t <= s.st: return 1.0
        u = (t - s.st) / (1 - s.st); return 1 - (1 - s.rt) * u ** 1.7
    def cz(s, t):
        z = s.cz0
        if t < s.sn: z -= s.nd * s.R * (1 - t / s.sn) ** 2
        if t > s.st: u = (t - s.st) / (1 - s.st); z += s.up * s.R * 2 * u ** 2
        return z
    def tx(s, t): return s.L / 2 - t * s.L
    def sx(s, x): return (s.L / 2 - x) / s.L
    def pt(s, x, phi, off=0.0, rscale=1.0):
        """surface point at x for angle phi (deg from the top, positive towards port/+y); off = metres outward"""
        t = min(1.0, max(0.0, s.sx(x))); r = s.R * s.rs(t) * rscale; p = math.radians(phi); e = 2.0 / s.n
        sy, cy = math.sin(p), math.cos(p)
        y = r * sgn(sy) * abs(sy) ** e; z = s.cz(t) + r * 1.0 * sgn(cy) * abs(cy) ** e
        nrm = V((0, y, z - s.cz(t))).normalized() if (y or z - s.cz(t)) else V((0, 0, 1))
        return V((x, y, z)) + nrm * off
    def stations(s):
        a = [0, .003, .009, .018, .03, .045, .062, .08, .1, .118, .135, .16]
        b = [.16 + i * (s.st - .16) / 9 for i in range(1, 10)]
        c = [s.st + (1 - s.st) * (i / 16) for i in range(0, 17)]
        return sorted(set(round(v, 5) for v in a + b + c))

def _decal(name, fus, pts, m, off):
    """a flat patch on the fuselage: list of (x, phi_deg) corners of a grid [rows][cols]"""
    rings = [[fus.pt(x, ph, off) for x, ph in row] for row in pts]
    return loft(name, rings, [m], closed=False, crease=80.0)

def ellipse_patch(name, fus, x, phi, hx, hs, m, off, k=3, seg=20):
    """oval window: centre (x, phi), half-length hx along the fuselage, half-height hs in metres across the curve"""
    t = min(1.0, max(0.0, fus.sx(x))); r = fus.R * fus.rs(t); dphi = math.degrees(hs / max(0.2, r))
    rings = []
    for q in range(k, 0, -1):
        f = q / k
        rings.append([fus.pt(x + hx * f * math.cos(2 * math.pi * j / seg), phi + dphi * f * math.sin(2 * math.pi * j / seg), off) for j in range(seg)])
    bm = bmesh.new(); vs = [[bm.verts.new(p) for p in r] for r in rings]; c = bm.verts.new(fus.pt(x, phi, off))
    for i in range(len(rings) - 1):
        for j in range(seg): bm.faces.new((vs[i][j], vs[i][(j + 1) % seg], vs[i + 1][(j + 1) % seg], vs[i + 1][j]))
    for j in range(seg): bm.faces.new((vs[-1][j], vs[-1][(j + 1) % seg], c))
    return finish(name, bm, [m], crease=80.0)

# ---------- the aircraft ----------
class Jet: pass

SPEC_BIZ = dict(kind="biz", L=20.7, D=2.5, span=9.6, root_chord=4.5, tip_chord=1.5, root_x=1.5, sweep=27, dihedral=3.2, wing_z=-0.62,
                fin_h=3.4, windows=[5.2, 3.9, 2.6, 1.3, 0.0, -1.3, -2.6, -3.9, -5.2], bay_x=4.9, bay_len=2.35, rat_k=1.55)
SPEC_AIR = dict(kind="air", L=48.5, D=5.0, span=23.0, root_chord=9.0, tip_chord=2.6, root_x=2.5, sweep=31, dihedral=5.0, wing_z=-1.25,
                fin_h=7.8, windows=[16.0 - 1.45 * i for i in range(20)], bay_x=7.5, bay_len=3.6, rat_k=1.35)

def build(spec=None, livery=None, tag="", gear=True):
    sp = dict(SPEC_BIZ); sp.update(spec or {})
    lv = dict(top="#e4e6e8", belly="#aeb4bb", wing="#b9c0c8", stripe="#2f6fb3", stripe2="#9fc3e6", tail="#2f6fb3", engine="#c9ced4", dark="#14181c", nose="#cfd3d6"); lv.update(livery or {})
    M = lambda n, *a, **k: mat(n, *a, tag=tag, **k)
    paint = M("paint", lv["top"], 0.3, coat=1.0, grime=0.75); wingm = M("wingm", lv["wing"], 0.32, metal=0.25, coat=0.6, grime=0.8); belly = M("belly", lv["belly"], 0.36, coat=1.0, grime=0.9)
    stripe = M("stripe", lv["stripe"], 0.3, coat=1.0); stripe2 = M("stripe2", lv["stripe2"], 0.3, coat=1.0); tailm = M("tailp", lv["tail"], 0.3, coat=1.0)
    alu = M("alu", "#c4c9cf", 0.32, metal=1.0, grime=0.6); dark = M("dark", lv["dark"], 0.5); glass = M("glass", "#0a1016", 0.04, coat=1.0, coat_rough=0.01, glass=True)
    frame = M("frame", "#22262b", 0.45); rubber = M("rubber", "#18181a", 0.85); engm = M("engine", lv["engine"], 0.3, metal=0.55, coat=0.5, grime=0.5)
    dmetal = M("dmetal", "#4a4f55", 0.35, metal=1.0); prim = M("primer", "#b9bf8a", 0.7, grime=0.8); noseM = M("nose", lv["nose"], 0.35, coat=0.6)
    j = Jet(); j.spec = sp; j.parts = []; j.gear = []; j.surf = {}; j.glow = []; j.lights = []; j.tag = tag
    root = bpy.data.objects.new("jet" + tag, None); bpy.context.scene.collection.objects.link(root); j.root = root
    def keep(o, *, g=False):
        o.parent = root; j.parts.append(o)
        if g: j.gear.append(o)
        return o
    L, D = sp["L"], sp["D"]; R = D / 2; air = sp["kind"] == "air"
    F = Fuselage(L, D, nose=0.2 if not air else 0.12, tail0=0.58 if not air else 0.7, rt=0.1, up=0.2 if not air else 0.12, nose_drop=0.1 if not air else 0.06); j.F = F

    # fuselage skin with a belly colour change
    S = F.stations(); phis = sorted(set([i * 8.0 for i in range(46)] + [126.0, 234.0]))
    phis = [p for p in phis if p < 360]
    def fm(i, jj):
        a = phis[jj]; b = phis[(jj + 1) % len(phis)] if jj + 1 < len(phis) else 360.0
        mid = (a + b) / 2; t = S[i]
        if t < 0.035: return 3  # radome
        return 1 if 126.0 <= mid <= 234.0 else 0
    rings = [[F.pt(F.tx(t), p) for p in phis] for t in S]
    fus = keep(loft("fuselage", rings, [paint, belly, stripe, noseM], mat_fn=fm, crease=50.0)); j.fuselage = fus

    # cut the belly bay for the ram air turbine (boolean), before the doors go in
    bx, bl, bw = sp["bay_x"], sp["bay_len"], 0.78 * (R / 1.25) ** 0.7
    bay_floor = F.pt(bx, 180.0).z
    cutter = box("cut", (bx, 0, bay_floor + 0.35), (bl, bw, 1.4), dark); cutter.parent = None
    md = fus.modifiers.new("bay", "BOOLEAN"); md.object = cutter; md.operation = "DIFFERENCE"; md.solver = "EXACT"
    bpy.context.view_layer.objects.active = fus
    bpy.context.view_layer.update(); bpy.ops.object.modifier_apply(modifier="bay")
    bpy.data.objects.remove(cutter)
    # bay liner: primer-green walls, ribs, hydraulic lines
    wl = []
    hz = 0.95
    wl.append(box("bayw1", (bx, bw / 2 + 0.01, bay_floor + hz / 2 - 0.05), (bl, 0.04, hz), prim)); wl.append(box("bayw2", (bx, -bw / 2 - 0.01, bay_floor + hz / 2 - 0.05), (bl, 0.04, hz), prim))
    wl.append(box("bayw3", (bx + bl / 2 + 0.01, 0, bay_floor + hz / 2 - 0.05), (0.04, bw, hz), prim)); wl.append(box("bayw4", (bx - bl / 2 - 0.01, 0, bay_floor + hz / 2 - 0.05), (0.04, bw, hz), prim))
    wl.append(box("bayroof", (bx, 0, bay_floor + hz - 0.05), (bl, bw, 0.04), prim))
    for q in range(4): wl.append(box("rib%d" % q, (bx - bl / 2 + (q + 0.6) * bl / 4.4, 0, bay_floor + hz - 0.12), (0.05, bw, 0.12), prim))
    for sd in (-1, 1):
        wl.append(tube("hyd", (bx - bl / 2 + 0.1, sd * (bw / 2 - 0.1), bay_floor + hz - 0.22), (bx + bl / 2 - 0.1, sd * (bw / 2 - 0.1), bay_floor + hz - 0.22), 0.022, dmetal))
        wl.append(tube("hyd2", (bx - 0.3, sd * (bw / 2 - 0.06), bay_floor + hz - 0.3), (bx - 0.3, sd * (bw / 2 - 0.06), bay_floor + 0.25), 0.016, dark))
    wl.append(box("latch", (bx + bl / 2 - 0.12, 0, bay_floor + hz - 0.3), (0.18, 0.22, 0.16), dmetal, bevel=0.02))
    for w in wl: keep(w)

    # windows, windshield, stripes (decals on the skin)
    def ring_decal(name, xs, phi0, phi1, m, off=0.004, n=2):
        return keep(_decal(name, F, [[(x, phi0 + (phi1 - phi0) * k / n) for x in xs] for k in range(n + 1)], m, off))
    xs_all = [F.tx(t) for t in [i / 60 for i in range(0, 61)]]
    st = [x for x in xs_all if F.sx(x) > 0.1]
    for sd in (1, -1):  # cheat line along both sides
        ring_decal("stripe", st, sd * 99, sd * 108, stripe, 0.003)
        ring_decal("stripe2", st, sd * 108, sd * 112, stripe2, 0.003)
    hxw, hsw = (0.17, 0.2) if not air else (0.3, 0.33)
    for x in sp["windows"]:
        for sd in (1, -1):
            keep(ellipse_patch("winframe", F, x, sd * 78, hxw * 1.18, hsw * 1.14, frame, 0.003)); keep(ellipse_patch("window", F, x, sd * 78, hxw, hsw, glass, 0.006))
    # cockpit windows
    nx = F.tx(0.075 if not air else 0.045); cw = lambda xs, ps, m, o=0.005: keep(_decal("cockpit", F, [[(x, p) for x, p in zip(xs, row)] for row in ps], m, o))
    for sd in (1, -1):
        s0, s1 = (0.088, 0.135) if not air else (0.05, 0.08)
        xa, xb = F.tx(s0), F.tx(s1)
        rows = [[(xa + (xb - xa) * i / 5, sd * (12 + 36 * v / 3 + 5 * (i / 5))) for i in range(6)] for v in range(4)]
        cw(None or [], [], frame) if False else None
        keep(_decal("windshield", F, [[(xa + (xb - xa) * i / 5, sd * (8 + 5.5 * (i / 5) + 34 * v / 3)) for i in range(6)] for v in range(4)], glass, 0.006))
        keep(_decal("sidewin", F, [[(xb + (F.tx(s1 + 0.045) - xb) * i / 4, sd * (46 + 24 * v / 2)) for i in range(5)] for v in range(3)], glass, 0.006))
    # door outline and panel lines
    dx0, dx1 = F.tx(0.2 if not air else 0.12), F.tx(0.255 if not air else 0.17)
    for sd in (1, -1):
        keep(_decal("door", F, [[(dx0, sd * 40), (dx0, sd * 95)], [(dx0 - 0.02, sd * 40), (dx0 - 0.02, sd * 95)]], dark, 0.004))
        keep(_decal("door", F, [[(dx1, sd * 40), (dx1, sd * 95)], [(dx1 - 0.02, sd * 40), (dx1 - 0.02, sd * 95)]], dark, 0.004))
        keep(_decal("door", F, [[(dx0, sd * 40), (dx1, sd * 40)], [(dx0, sd * 40 + 0.5), (dx1, sd * 40 + 0.5)]], dark, 0.004))
    for q in range(1, 15):  # circumferential skin joints
        x = F.tx(0.06 + q * 0.058)
        if F.sx(x) > 0.96: break
        keep(_decal("joint", F, [[(x, p) for p in range(2, 359, 9)], [(x - 0.012, p) for p in range(2, 359, 9)]], dark, 0.002))

    # belly bay doors (two clamshells hinged on the outer edges) + the ram air turbine inside
    nd = 6
    def door(sd):
        phi_in, phi_out = 180.0 - sd * 0.0, 180.0
        yo = bw / 2 + 0.01; r0 = F.R * F.rs(F.sx(bx))
        def py(x, f):  # f = 0 on the centre line, 1 at the hinge edge; returns point under the skin
            y = sd * yo * f; zz = F.pt(x, 180.0).z
            # find the surface height at that y by solving the superellipse for z
            t = F.sx(x); r = F.R * F.rs(t); e = F.n; yy = min(abs(y) / r, 0.999)
            z = F.cz(t) - r * (1 - yy ** e) ** (1 / e)
            return V((x, y, z))
        hinge = py(bx, 1.0)
        rings = []
        for kx in range(nd + 1):
            x = bx - bl / 2 + 0.01 + (bl - 0.02) * kx / nd
            rings.append([py(x, f) + V((0, 0, -0.004)) for f in (0.0, 0.35, 0.7, 1.0)])
        out = loft("door", [[p - V((0, 0, 0)) for p in r] for r in rings], [belly], closed=False, crease=60.0)
        # thickness: duplicate shifted inwards, joined by edge strips
        bm = bmesh.new(); vo = [[bm.verts.new(p - hinge) for p in r] for r in rings]; vi = [[bm.verts.new(p - hinge + V((0, 0, 0.035))) for p in r] for r in rings]
        for i in range(nd):
            for k in range(3):
                bm.faces.new((vo[i][k], vo[i][k + 1], vo[i + 1][k + 1], vo[i + 1][k])); bm.faces.new((vi[i][k], vi[i + 1][k], vi[i + 1][k + 1], vi[i][k + 1]))
            bm.faces.new((vo[i][3], vi[i][3], vi[i + 1][3], vo[i + 1][3])); bm.faces.new((vo[i][0], vo[i + 1][0], vi[i + 1][0], vi[i][0]))
        for k in range(3):
            bm.faces.new((vo[0][k], vi[0][k], vi[0][k + 1], vo[0][k + 1])); bm.faces.new((vo[nd][k], vo[nd][k + 1], vi[nd][k + 1], vi[nd][k]))
        bpy.data.objects.remove(out)
        d = finish("bay_door", bm, [belly], crease=50.0); d.location = hinge; keep(d); d.rotation_mode = "XYZ"
        return d
    j.bay_doors = [door(1), door(-1)]
    j.bay_hinges = [d.location.copy() for d in j.bay_doors]

    # RAT: hinge inside the bay, strut + generator pod + 2-blade prop that folds back
    rk = sp.get("rat_k", 1.0); H = V((bx - bl / 2 + 0.2, 0, bay_floor + 0.72)); hub = bpy.data.objects.new("rat_pivot", None); bpy.context.scene.collection.objects.link(hub); hub.location = H; hub.parent = root
    j.rat = hub; arm_len = 0.72 * (R / 1.25) ** 0.8 * (1.95 if rk > 1 else 1.0); sc = (R / 1.25) ** 0.8 * rk  # arm: long enough for both blades to clear the doors
    ratm = M("ratbody", "#7e848b", 0.38, metal=1.0, grime=0.7); ratblade = M("ratblade", "#cfd3d6", 0.3, metal=1.0); ratdark = M("ratdark", "#2a2e33", 0.5, metal=0.8); rathot = M("rathot", "#f07a1a", 0.35, coat=0.8)
    strut = tube("rat_strut", (0, 0, 0), (0, 0, -arm_len), 0.05 * sc, ratdark, n=12, r2=0.07 * sc); strut.parent = hub
    # airfoil section strut fairing
    fair = box("rat_fair", (0.04 * sc, 0, -arm_len * 0.5), (0.3 * sc, 0.045 * sc, arm_len * 0.9), ratm, bevel=0.012); fair.parent = hub
    pod_c = V((0.0, 0, -arm_len - 0.1 * sc)); pod = revolve("rat_pod", [(-0.32 * sc, 0.02), (-0.30 * sc, 0.08 * sc), (-0.18 * sc, 0.13 * sc), (0.16 * sc, 0.135 * sc), (0.26 * sc, 0.11 * sc), (0.31 * sc, 0.03)], ratm, n=28, c=pod_c, close=True); pod.parent = hub
    for jx in (-0.02, 0.1):
        ring_o = revolve("rat_band", [(jx * sc, 0.1352 * sc), (jx * sc + 0.012, 0.1352 * sc)], ratdark, n=28, c=pod_c); ring_o.parent = hub
    gen = revolve("rat_gen", [(-0.2 * sc, 0.145 * sc), (-0.08 * sc, 0.145 * sc)], ratdark, n=24, c=pod_c, close=True); gen.parent = hub
    spin = bpy.data.objects.new("rat_spin", None); bpy.context.scene.collection.objects.link(spin); spin.location = pod_c + V((0.31 * sc, 0, 0)); spin.parent = hub; j.rat_spin = spin
    sp_nose = revolve("rat_spinner", [(0.0, 0.135 * sc), (0.06 * sc, 0.12 * sc), (0.17 * sc, 0.07 * sc), (0.23 * sc, 0.02)], rathot, n=28, close=True); sp_nose.parent = spin
    j.rat_blades = []
    blade_len = 0.5 * sc
    for sd in (1, -1):
        piv = bpy.data.objects.new("blade_pivot", None); bpy.context.scene.collection.objects.link(piv); piv.parent = spin; piv.location = V((0.02 * sc, 0, sd * 0.12 * sc)); piv.rotation_mode = "XYZ"
        def bl(eta, sd=sd):
            ch = (0.2 - 0.07 * eta) * sc; tw = math.radians(32 - 24 * eta)
            return Sec((-0.04 * sc * 0 - 0.5 * ch * math.cos(tw), 0, sd * blade_len * eta), V((math.cos(tw), -sd * 0.0 + math.sin(tw), 0)), V((-math.sin(tw), math.cos(tw), 0)), ch, 0.07 - 0.02 * eta, 0.05)
        b = surf("rat_blade", bl, 0.0, 0.8, [ratblade], steps=5, off=(0, 0, 0)); b.parent = piv; b2 = surf("rat_tip", bl, 0.8, 1.0, [rathot], steps=2, off=(0, 0, 0)); b2.parent = piv; j.rat_blades.append((piv, sd))
    # keep RAT parts in the parts list
    for o in bpy.data.objects:
        if o.parent in (hub, spin) or o.parent in [p for p, _ in j.rat_blades]: j.parts.append(o)
    j.parts += [hub, spin] + [p for p, _ in j.rat_blades]

    # wings with moving flaps and ailerons
    half = sp["span"]; rc, tc = sp["root_chord"], sp["tip_chord"]; sw = math.tan(math.radians(sp["sweep"])); dh = math.tan(math.radians(sp["dihedral"]))
    y0 = 0.45 * R
    def wing_sec(sd):
        def f(eta):
            y = y0 + (half - y0) * eta
            tw = math.radians(-3.2 * eta)
            le = V((sp["root_x"] - sw * (y - y0), sd * y, sp["wing_z"] + dh * (y - y0)))
            cd = V((-math.cos(tw), 0, -math.sin(tw)))  # TE tips down with the twist (nose down at the tip)
            return Sec(le, cd, V((-cd.z * 0 + math.sin(tw) * 0.0, 0, 1)).normalized(), rc + (tc - rc) * eta, 0.125 - 0.036 * eta, 0.025)
        return f
    ctrl = {"flap": (0.2, 0.55, 0.70), "aileron": (0.64, 0.93, 0.74)}
    j.surfaces = {}
    for sd, side in ((1, "L"), (-1, "R")):
        w = wing_sec(sd); parts = []
        edges = [0.0, ctrl["flap"][0], ctrl["flap"][1], ctrl["aileron"][0], ctrl["aileron"][1], 1.0]
        for i in range(5):
            a, b = edges[i], edges[i + 1]
            if i in (1, 3):
                name, (e0, e1, hc) = ("flap", ctrl["flap"]) if i == 1 else ("aileron", ctrl["aileron"])
                keep(surf("wing_" + name + side, w, a, b, [wingm], c0=0.0, c1=hc - 0.004, steps=3))
                s0, s1 = w(a), w(b); h0 = s0.at(hc, 0); h1 = s1.at(hc, 0); axis = (h1 - h0).normalized()
                o = surf(name + side, w, a, b, [wingm, tailm], c0=hc + 0.004, c1=1.0, steps=3, off=h0, n=8); keep(o)
                o.rotation_mode = "AXIS_ANGLE"; o.rotation_axis_angle = (0.0, axis.x, axis.y, axis.z); j.surfaces[name + side] = (o, axis, sd)
            else: keep(surf("wing" + side + str(i), w, a, b, [wingm], steps=3))
        # winglet
        tip = w(1.0); cant = math.radians(14)
        def wlt(eta, sd=sd, tip=tip, cant=cant):
            h = 1.5 * (R / 1.25) ** 0.9
            le = tip.le + V((-sw * 0.8 * h * eta - 0.15 * eta, sd * math.sin(cant) * h * eta, math.cos(cant) * h * eta)) + tip.cd * (tc * 0.35 * eta)
            return Sec(le, V((-1, 0, 0)), V((0, sd * math.cos(cant), -math.sin(cant))), tc * (0.8 - 0.55 * eta), 0.09, 0.0)
        if not air: keep(surf("winglet" + side, wlt, 0.0, 1.0, [tailm, tailm], steps=5))
        # wing tip nav light
        lgt = bpy.data.objects.new("nav", None)
    # tail: fin + rudder, T-tail stabiliser + elevators
    tx0 = F.tx(0.76 if not air else 0.84); tz0 = F.cz(0.76 if not air else 0.84) + F.R * 0.45
    fh = sp["fin_h"]; fc0, fc1 = (3.9, 1.8) if not air else (9.2, 3.8); fsw = math.tan(math.radians(40 if not air else 38))
    def fin(eta):
        return Sec(V((tx0 - fsw * fh * eta + 0.2 * (1 - eta) * 0, 0, tz0 + fh * eta)), V((-1, 0, 0)), V((0, 1, 0)), fc0 + (fc1 - fc0) * eta, 0.105, 0.0)
    keep(surf("fin", fin, 0.0, 1.0, [tailm], c0=0.0, c1=0.67, steps=5))
    h0 = fin(0.04).at(0.69, 0); h1 = fin(0.97).at(0.69, 0); ax = (h1 - h0).normalized()
    rud = surf("rudder", lambda e: fin(0.04 + 0.93 * e), 0.0, 1.0, [tailm], c0=0.69 + 0.004, c1=1.0, steps=5, off=h0, n=8); keep(rud)
    rud.rotation_mode = "AXIS_ANGLE"; rud.rotation_axis_angle = (0.0, ax.x, ax.y, ax.z); j.surfaces["rudder"] = (rud, ax, 1)
    keep(box("fin_cap", fin(1.0).at(0.5, 0) + V((0, 0, 0.04)), (fc1 * 0.9, 0.12, 0.08), tailm, bevel=0.02))
    # horizontal stabiliser
    hs_span = 3.3 if not air else 8.6; hc0, hc1 = (2.0, 1.05) if not air else (5.2, 1.9); hsw = math.tan(math.radians(30))
    if not air: hx, hz = tx0 - fsw * fh - 0.15, tz0 + fh + 0.04
    else: hx, hz = F.tx(0.88) - 0.5, F.cz(0.88) + 0.25 * F.R
    for sd, side in ((1, "L"), (-1, "R")):
        def stab(eta, sd=sd):
            return Sec(V((hx + 0.55 * (1 - eta) * 0 - hsw * hs_span * eta, sd * (0.2 + hs_span * eta), hz + 0.12 * eta * (1 if not air else 0.4))), V((-1, 0, 0)), V((0, 0, 1)), hc0 + (hc1 - hc0) * eta, 0.09, 0.0)
        keep(surf("stab" + side, stab, 0.0, 1.0, [paint], c0=0.0, c1=0.69, steps=4))
        a0 = stab(0.06).at(0.7, 0); a1 = stab(0.97).at(0.7, 0); axs = (a1 - a0).normalized()
        el = surf("elevator" + side, lambda e, st=stab: st(0.06 + 0.91 * e), 0.0, 1.0, [paint], c0=0.704, c1=1.0, steps=4, off=a0, n=8); keep(el)
        el.rotation_mode = "AXIS_ANGLE"; el.rotation_axis_angle = (0.0, axs.x, axs.y, axs.z); j.surfaces["elev" + side] = (el, axs, sd)

    # engines
    j.engines = []
    def engine(c, scale, side):
        outer = 0.68 * scale; pr = [(-0.2 * scale, 0.5 * scale * 0 + 0.26 * scale), (0.0, 0.34 * scale), (0.1 * scale, 0.45 * scale), (0.26 * scale, 0.56 * scale), (0.3 * scale, outer * 0.97)]
        prof = [(0.00, 0.52 * scale), (0.35 * scale, 0.5 * scale), (0.9 * scale, 0.5 * scale)]
        # one closed profile: inside of the intake (fan face to lip), out round the lip, rear along the outside, nozzle lip, inside of the nozzle
        pts = [(0.45 * scale, 0.46 * scale), (0.9 * scale, 0.49 * scale), (1.45 * scale, 0.545 * scale), (1.52 * scale, 0.6 * scale), (1.5 * scale, 0.655 * scale), (1.3 * scale, 0.7 * scale), (0.6 * scale, 0.72 * scale), (-0.4 * scale, 0.7 * scale), (-1.2 * scale, 0.64 * scale), (-1.9 * scale, 0.56 * scale), (-2.15 * scale, 0.5 * scale), (-2.2 * scale, 0.47 * scale), (-2.0 * scale, 0.4 * scale), (-1.2 * scale, 0.32 * scale)]
        o = revolve("nacelle", pts, engm, n=44, c=c, close=False, crease=60.0); keep(o)
        # fan + spinner + blades
        fan = revolve("fan", [(0.0, 0.0), (0.0, 0.455 * scale)], dmetal, n=32, c=c + V((0.45 * scale, 0, 0))); keep(fan)
        spin = revolve("spinner", [(0.0, 0.0), (0.05 * scale, 0.09 * scale), (0.14 * scale, 0.15 * scale), (0.34 * scale, 0.16 * scale)], ratblade, n=28, c=c + V((0.5 * scale, 0, 0)), close=True); keep(spin)
        sp_o = bpy.data.objects.new("fanspin", None); bpy.context.scene.collection.objects.link(sp_o); sp_o.location = c + V((0.5 * scale, 0, 0)); sp_o.parent = root; j.parts.append(sp_o)
        bm = bmesh.new()
        for q in range(18):
            a = 2 * math.pi * q / 18
            def bsec(e, a=a):
                return Sec(V((0.02 * (1 - e) + 0.03 * e, 0, 0)) + V((0, math.cos(a), math.sin(a))) * (0.15 * scale + 0.3 * scale * e), V((0.35, -math.sin(a), math.cos(a))).normalized() * 0 + V((math.cos(math.radians(30 + 20 * e)) * 0.0 + 0.0, -math.sin(a), math.cos(a))) * (-1 if False else 1), V((1, 0, 0)), 0.16 * scale, 0.05, 0.0)
            pass
        blades = []
        for q in range(18):
            a = 2 * math.pi * q / 18; rad = V((0, math.cos(a), math.sin(a))); tan = V((0, -math.sin(a), math.cos(a)))
            pr = []
            for e in (0.0, 0.5, 1.0):
                rr = 0.14 * scale + 0.31 * scale * e; ch = 0.15 * scale; tw = math.radians(55 - 30 * e)
                c0 = rad * rr; d1 = V((0, 0, 0)) + tan * math.cos(tw) * ch + V((1, 0, 0)) * math.sin(tw) * ch
                pr.append([c0 + V((0.0, 0, 0)) + (V((0, 0, 0)) + tan * math.cos(tw) * ch * s_ + V((1, 0, 0)) * math.sin(tw) * ch * s_ + V((1, 0, 0)) * (0.012 * scale * z_)) for s_, z_ in ((-0.5, 0), (0, 1), (0.5, 0), (0, -1))])
            blades.append(pr)
        for pr in blades:
            vs = [[bm.verts.new(p + V((0.03 * scale, 0, 0))) for p in r] for r in pr]
            for i in range(2):
                for k in range(4): bm.faces.new((vs[i][k], vs[i][(k + 1) % 4], vs[i + 1][(k + 1) % 4], vs[i + 1][k]))
        fb = finish("fanblades", bm, [dmetal], crease=50.0); fb.parent = sp_o; fb.location = V((0, 0, 0)); fb.matrix_parent_inverse = Matrix.Translation(-sp_o.location); j.parts.append(fb)
        # hot core: plug cone in the nozzle with a glow ring
        plug = revolve("plug", [(-1.1 * scale, 0.0), (-1.2 * scale, 0.1 * scale), (-1.7 * scale, 0.19 * scale), (-2.05 * scale, 0.2 * scale), (-2.28 * scale, 0.1 * scale), (-2.33 * scale, 0.0)], dmetal, n=28, c=c, close=True); keep(plug)
        gl = revolve("glow", [(-2.17 * scale, 0.205 * scale), (-2.17 * scale, 0.395 * scale)], M("glowm", "#1c1411", 0.7, emit="#ff7a22", estr=0.0), n=40, c=c, crease=80.0); keep(gl); j.glow.append(gl)
        j.engines.append(sp_o); return o
    if not air:
        es = 1.0
        for sd in (1, -1):
            ex = F.tx(0.72); ey = sd * (F.R * F.rs(0.72) + 0.72); ez = F.cz(0.72) + 0.42
            engine(V((ex, ey, ez)), es, sd)
            pyl = loft("pylon", [[V((ex - 1.4 * k, sd * (F.R * F.rs(0.72 + 0.03 * k) * 0.82 + (0.68 * (1 - k) if True else 0) + 0.05), ez - 0.1 * k)) for k in (0.0, 0.5, 1.0)] for _ in (0,)] * 2, [paint], closed=False) if False else None
            keep(box("pylon", (ex - 0.7, sd * (F.R * F.rs(0.72) + 0.2), ez - 0.18), (2.2, 0.55, 0.4), paint, bevel=0.1))
    else:
        for sd in (1, -1):
            ey = sd * 8.4; ex = sp["root_x"] - sw * (ey if sd > 0 else -ey) + 1.1 - 0.0; ez = sp["wing_z"] + dh * (abs(ey) - y0) - 1.5
            engine(V((ex + 1.0, ey, ez)), 1.55, sd)
            keep(box("pylon", (ex + 0.6, ey, ez + 0.95), (2.6, 0.35, 1.4), paint, bevel=0.1))

    # landing gear (hidden in flight)
    if gear:
        gz = -(R + 0.95 if not air else R + 1.3) + F.cz0
        def wheel(c, dia, w, axis_y=True):
            tire = revolve("tire", [(-w / 2, dia / 2 - 0.05), (-w / 2 + 0.02, dia / 2 - 0.01), (-w * 0.35, dia / 2 + 0.0), (w * 0.35, dia / 2 + 0.0), (w / 2 - 0.02, dia / 2 - 0.01), (w / 2, dia / 2 - 0.05), (w / 2 - 0.01, dia * 0.32), (-w / 2 + 0.01, dia * 0.32)], rubber, n=36, axis="y", c=c, close=True, crease=40.0); keep(tire, g=True)
            hubm = revolve("hub", [(-w / 2 + 0.01, dia * 0.31), (-w * 0.1, dia * 0.27), (w * 0.12, dia * 0.27), (w / 2 - 0.01, dia * 0.31)], alu, n=28, axis="y", c=c, close=True); keep(hubm, g=True)
        # nose gear
        nx_ = F.tx(0.15 if not air else 0.1); nz = F.pt(nx_, 180.0).z
        keep(tube("nstrut", (nx_, 0, nz + 0.2), (nx_, 0, gz + 0.3), 0.06 if not air else 0.12, alu), g=True)
        keep(box("nlink", (nx_ - 0.2, 0, (nz + gz) / 2 + 0.3), (0.05, 0.08, 0.7), alu), g=True)
        for sd in (-1, 1): wheel(V((nx_, sd * (0.2 if not air else 0.3), gz + (0.25 if not air else 0.55))), 0.55 if not air else 1.1, 0.2 if not air else 0.38)
        # main gear under the wings
        for sd in (1, -1):
            my = sd * (2.2 if not air else 4.2); mx = sp["root_x"] - sw * (abs(my) - y0) - 1.6 - 0.0; mz = sp["wing_z"] - 0.3 + dh * (abs(my) - y0)
            keep(tube("mstrut", (mx, my, mz), (mx - 0.1, my, gz + 0.5), 0.08 if not air else 0.18, alu), g=True)
            keep(tube("mbrace", (mx - 0.6, my - sd * 0.25, mz + 0.1), (mx - 0.1, my, gz + 1.2), 0.04, alu), g=True)
            for ox in ((-0.0,) if not air else (-0.9, 0.9)):
                for dy in (-1, 1): wheel(V((mx - 0.1 + ox, my + dy * (0.22 if not air else 0.35), gz + (0.43 if not air else 0.55))), 0.88 if not air else 1.15, 0.3 if not air else 0.42)
            keep(box("mdoor", (mx - 0.1, my - sd * 0.5, mz - 0.1), (1.2, 0.04, 1.0), belly), g=True)
        j.ground = gz
    # small details: pitot probes, antennas, beacons, nav lights
    keep(tube("pitot", F.pt(F.tx(0.075), 62, 0.0), F.pt(F.tx(0.075), 62, 0.28) + V((0.35, 0, 0)), 0.012, alu)); keep(tube("pitot", F.pt(F.tx(0.075), -62, 0.0), F.pt(F.tx(0.075), -62, 0.28) + V((0.35, 0, 0)), 0.012, alu))
    keep(box("ant1", F.pt(F.tx(0.3), 0, 0.12) + V((0, 0, 0.05)), (0.28, 0.025, 0.2), dark, bevel=0.01)); keep(box("ant2", F.pt(F.tx(0.62), 180, 0.1) + V((0, 0, -0.04)), (0.5, 0.03, 0.12), dark, bevel=0.01))
    keep(box("beacon", F.pt(F.tx(0.5), 180, 0.03), (0.2, 0.1, 0.05), M("beacon", "#ff2a22", 0.2, emit="#ff1a10", estr=0.0)))
    set_bay(j, 0); set_rat(j, 0.0, 0.0)  # windmill stowed, doors shut until a shot says otherwise
    return j

# ---------- poses ----------
def deg(v): return math.radians(v)
def set_surface(j, name, d):
    o, ax, sd = j.surfaces[name]; o.rotation_axis_angle = (deg(d), ax.x, ax.y, ax.z)
def set_gear(j, down):
    for o in j.gear: o.hide_render = not down; o.hide_viewport = not down
def set_glow(j, k):
    for g in j.glow: g.data.materials[0].node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = k * 14.0
def set_bay(j, k):
    """0 = doors shut, 1 = open"""
    for d, sd in zip(j.bay_doors, (1, -1)): d.rotation_euler = (deg(sd * 96) * k, 0, 0)
def set_rat(j, k, fold=None):
    """k: strut deployment 0 stowed .. 1 out; fold: blades 0 folded back .. 1 open (default follows k)"""
    j.rat.rotation_euler = (0, deg(-90) * (1 - k), 0)
    f = k if fold is None else fold
    for piv, sd in j.rat_blades: piv.rotation_euler = (0, deg(-90 * sd) * (1 - f), 0)
def spin_rat(j, ang): j.rat_spin.rotation_euler = (ang, 0, 0)
def spin_fans(j, ang):
    for e in j.engines: e.rotation_euler = (ang, 0, 0)
