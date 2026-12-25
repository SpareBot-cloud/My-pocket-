# Ore-train Short: true-3D train shots. Static camera per sequence: one background still (with depth of field)
# plus one transparent train layer per frame (terrain and track as shadow catchers, so shadows and occlusion are real).
# usage: python ore3d.py <outdir> <seq> bg | anchors | fg [first last step]      (env PCT, default 150 = 1080x1920; SMP samples)
# Frames are 30 fps. Writes <seq>.jpg, <seq>/f0000.png ... and <seq>.json (per-frame screen anchors in 720x1280 px).
import sys, os, json, math, random, time
import bpy, bmesh
from mathutils import Vector, Matrix, kdtree, noise
from bpy_extras.object_utils import world_to_camera_view

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bridge as B
import ore as O
import orereal as R
from bridge import lin, flat, box, cyl, obj, sun, _new, _mix, _math, _range, _n, _fog

# ---------- paint that moves with the vehicle (object coordinates, not world) ----------
def _obj_co(nt):
    return nt.nodes.new("ShaderNodeTexCoord").outputs["Object"]

def _noise_obj(nt, scale, detail=4.0, vec=None):
    n = _n(nt, "ShaderNodeTexNoise", Scale=scale, Detail=detail); nt.links.new(vec or _obj_co(nt), n.inputs["Vector"]); return n.outputs["Fac"]

def _weather_obj(nt, color, grime):
    z_top, k, stain = grime
    sep = nt.nodes.new("ShaderNodeSeparateXYZ"); nt.links.new(_obj_co(nt), sep.inputs[0])
    low = _range(nt, sep.outputs["Z"], z_top, 0.0)
    patch = _range(nt, _noise_obj(nt, 0.9, 8.0), 0.42, 0.68); streak = _range(nt, _noise_obj(nt, 3.0, 6.0), 0.5, 0.72)
    fac = _math(nt, "MULTIPLY", _math(nt, "ADD", _math(nt, "MULTIPLY", low, patch), _math(nt, "MULTIPLY", streak, 0.3)), k)
    return _mix(nt, color, lin(stain), fac)

def _weathering(m):
    """settled snow on upward faces, uneven gloss everywhere (effects 5 and 'roughness maps')"""
    nt = m.node_tree; bs = nt.nodes.get("Principled BSDF")
    if not bs or bs.inputs["Emission Strength"].default_value > 0 and bs.inputs["Emission Color"].default_value[0] > 0.3: return
    base = bs.inputs["Base Color"]; src = base.links[0].from_socket if base.links else tuple(base.default_value)
    geo = nt.nodes.new("ShaderNodeNewGeometry"); sep = nt.nodes.new("ShaderNodeSeparateXYZ"); nt.links.new(geo.outputs["True Normal"], sep.inputs[0])
    snow = _math(nt, "MULTIPLY", _range(nt, sep.outputs["Z"], 0.8, 0.97), _range(nt, _noise_obj(nt, 0.7, 7.0), 0.52, 0.72))
    nt.links.new(_mix(nt, src, (0.82, 0.86, 0.93, 1), snow), base)
    gloss = bs.inputs["Roughness"]
    rough = gloss.links[0].from_socket if gloss.links else _math(nt, "ADD", gloss.default_value - 0.12, _math(nt, "MULTIPLY", _noise_obj(nt, 2.3, 6.0), 0.3))
    nt.links.new(_math(nt, "ADD", rough, _math(nt, "MULTIPLY", snow, 0.4)), bs.inputs["Roughness"])

def merged(name, fn):
    """one mesh from all the parts fn() builds; details on the -y side are mirrored so both sides have them"""
    sc = bpy.context.scene.collection; before = set(sc.objects); fn()
    new = [o for o in sc.objects if o not in before]; bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get(); bm = bmesh.new(); mats = []
    for o in new:
        me = bpy.data.meshes.new_from_object(o.evaluated_get(dg))
        for poly in me.polygons:
            mt = me.materials[poly.material_index]
            if mt not in mats: mats.append(mt)
        idx = [mats.index(mt) for mt in me.materials if mt in mats]
        for poly in me.polygons: poly.material_index = idx[min(poly.material_index, len(idx) - 1)]
        me.transform(o.matrix_world)
        bm.from_mesh(me)
        if o.matrix_world.translation.y < -1.0 and not o.get("solo"):  # doors, grilles, handrails, windows
            m2 = me.copy(); m2.transform(Matrix.Scale(-1, 4, (0, 1, 0))); m2.flip_normals(); bm.from_mesh(m2); bpy.data.meshes.remove(m2)
        bpy.data.meshes.remove(me)
    for o in new: bpy.data.objects.remove(o)
    out = bpy.data.meshes.new(name); bm.to_mesh(out); bm.free()
    for mt in mats: out.materials.append(mt)
    return out

def vehicles(kinds):
    keep = B._noise, B._weather
    B._noise, B._weather = _noise_obj, _weather_obj
    fns = {"loco": O.loco, "loco_b": lambda: O.loco(True), "diesel": O.diesel, "wagon": lambda: O.wagon(True, 2200, 3), "wagon_e": lambda: O.wagon(False)}
    meshes = {k: merged(k, fns[k]) for k in kinds}
    for m in {mt for me in meshes.values() for mt in me.materials}: _weathering(m)
    B._noise, B._weather = keep
    if "loco_b" in meshes:  # the rear half is the same unit turned round
        meshes["loco_b"].transform(Matrix.Scale(-1, 4, (1, 0, 0))); meshes["loco_b"].flip_normals()
    return meshes

LENGTH = {"loco": 18.0, "loco_b": 18.0, "diesel": 21.6, "wagon": 10.9, "wagon_e": 10.9}
BOGIE = {"loco": 5.2, "loco_b": 5.2, "diesel": 6.9, "wagon": 3.55, "wagon_e": 3.55}

# ---------- track path ----------
class Path:
    def __init__(self, pts, zf, dx=0.0):
        P = [Vector((x + dx, y, 0)) for x, y in pts]; P = [2 * P[0] - P[1]] + P + [2 * P[-1] - P[-2]]
        d = []
        for a, b, c, e in zip(P, P[1:], P[2:], P[3:]):
            for i in range(60):
                t = i / 60
                d.append(0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - e) * t * t + (3 * b - a - 3 * c + e) * t ** 3))
        d.append(P[-2]); s = [0.0]
        for a, b in zip(d, d[1:]): s.append(s[-1] + (b - a).length)
        self.d, self.s, self.zf, self.L = d, s, zf, s[-1]

    def xy(self, s):
        if s <= 0: return self.d[0] + (self.d[1] - self.d[0]).normalized() * s
        if s >= self.L: return self.d[-1] + (self.d[-1] - self.d[-2]).normalized() * (s - self.L)
        lo, hi = 0, len(self.s) - 1
        while hi - lo > 1:
            mid = (lo + hi) // 2
            lo, hi = (mid, hi) if self.s[mid] <= s else (lo, mid)
        return self.d[lo].lerp(self.d[hi], (s - self.s[lo]) / max(1e-6, self.s[hi] - self.s[lo]))

    def at(self, s):
        p = self.xy(s).copy(); p.z = self.zf(s); return p

    def frame(self, s):
        """position, forward (towards increasing s), side (left of forward)"""
        f = (self.at(s + 0.4) - self.at(s - 0.4)).normalized()
        return self.at(s), f, Vector((-f.y, f.x, 0)).normalized()

def sweep(path, s0, s1, profile, mat, step=0.6, closed=False):
    """extrude a cross-section [(side, up), ...] along the path"""
    n = int((s1 - s0) / step) + 1; k = len(profile); v = []
    for i in range(n):
        p, f, side = path.frame(s0 + i * step)
        v += [p + side * a + Vector((0, 0, b)) for a, b in profile]
    f = [(i * k + j, i * k + (j + 1) % k, (i + 1) * k + (j + 1) % k, (i + 1) * k + j) for i in range(n - 1) for j in range(k if closed else k - 1)]
    o = obj(v, f, mat); o["catch"] = True; return o

def lay_track(path, s0=-10, s1=None):
    s1 = s1 or path.L + 10
    sweep(path, s0, s1, [(2.35, -0.86), (1.55, -0.3), (-1.55, -0.3), (-2.35, -0.86)], R.gravel_mat())
    steel = flat("#cfc9c0", 0.16, 1.0, vary=0.1); rust = flat("#5a3f30", 0.55, 0.7, vary=0.3)
    for y in (-0.72, 0.72):
        sweep(path, s0, s1, [(y - 0.04, -0.04), (y - 0.04, 0.0), (y + 0.04, 0.0), (y + 0.04, -0.04)], steel, closed=True)
        sweep(path, s0, s1, [(y - 0.012, -0.15), (y - 0.012, -0.04), (y + 0.012, -0.04), (y + 0.012, -0.15)], rust, closed=True)
    def sleeper():  # concrete sleeper with the rail clips bolted to it
        box((0, 0, 0), (0.28, 2.6, 0.17), flat("#8d877e", 0.8, vary=0.3), bevel=0.025)
        for y in (-0.84, -0.6, 0.6, 0.84): box((0, y, 0.1), (0.14, 0.07, 0.06), flat("#3b2b22", 0.5, 0.7, vary=0.3), bevel=0.012)
    mesh = merged("sleeper", sleeper)
    s = s0
    while s < s1:
        p, f, side = path.frame(s)
        o = bpy.data.objects.new("sl", mesh); o.location = p + Vector((0, 0, -0.23)); o.rotation_euler = (0, -math.asin(f.z), math.atan2(f.y, f.x)); o["catch"] = True
        bpy.context.scene.collection.objects.link(o); s += 0.62

def lay_catenary(path, side_sign, s0=0, s1=None, gap=26.0):
    s1 = s1 or path.L
    mast = flat("#30343b", 0.45, 0.7); wire = flat("#1d2026", 0.35, 0.8); pot = flat("#8a5236", 0.25)
    s, prev = s0, None
    while s <= s1:
        p, f, side = path.frame(s); side = side * side_sign
        base = p + side * 3.3; top = p + Vector((0, 0, 7.2))
        box((base.x, base.y, base.z + 3.0), (0.24, 0.24, 8.0), mast, bevel=0.02)
        O.rod(base + Vector((0, 0, 6.9)), p + Vector((0, 0, 6.5)) - side * 0.2, 0.05, mast)
        O.rod(base + Vector((0, 0, 5.6)), p + Vector((0, 0, 6.0)), 0.04, mast)
        q = base + Vector((0, 0, 6.75)) - side * 0.45; cyl((q.x, q.y, q.z), 0.09, 0.24, pot, n=10)
        if prev is not None:
            pts = [path.at(prev + (s - prev) * i / 8) for i in range(9)]
            for i, (a, b) in enumerate(zip(pts, pts[1:])):
                O.rod(a + Vector((0, 0, 5.92)), b + Vector((0, 0, 5.92)), 0.028, wire, n=5)
                sag = lambda j: 6.45 + 0.75 * (2 * j / 8 - 1) ** 2
                O.rod(a + Vector((0, 0, sag(i))), b + Vector((0, 0, sag(i + 1))), 0.02, wire, n=5)
        prev = s; s += gap

# ---------- landscape ----------
def ground(paths, x0, x1, y0, y1, nx, ny, seed=5.0):
    """snow hillside cut into a ledge under every track; higher on the left, falling away on the right"""
    main = paths[0]; samples = [(i * 0.7, main.at(i * 0.7)) for i in range(-30, int(main.L / 0.7) + 40)]
    kd = kdtree.KDTree(len(paths) * len(samples)); zs = []
    for pth in paths:
        for i in range(-30, int(pth.L / 0.7) + 40):
            p = pth.at(i * 0.7); kd.insert((p.x, p.y, 0), len(zs)); zs.append(p.z)
    kd.balance()
    ys = [p.y for _, p in samples]
    def along(y):  # rail height and x of the main line at this y
        lo, hi = 0, len(ys) - 1
        while hi - lo > 1:
            mid = (lo + hi) // 2
            lo, hi = (mid, hi) if ys[mid] <= y else (lo, mid)
        return samples[lo][1]
    def h(x, y):
        _, idx, d = kd.find((x, y, 0)); rail = zs[idx]; q = along(y)
        left = max(0.0, q.x - 7 - x); right = max(0.0, x - q.x - 12)
        hill = (O.fbm(x, y, 0.045, seed) * 4.0 + (O.ridge(x, y, 0.05, seed + 2) - 0.55) * 3.0 + O.fbm(x, y, 0.3, seed + 4) * 0.45)
        nat = q.z - 1.0 + min(15.0, left * 0.26) - min(30.0, right * 0.4) + hill * min(1.0, max(0.0, d - 4) / 9)
        ledge = rail - 0.82 + O.fbm(x, y, 0.9, seed + 7) * 0.09
        t = min(1.0, max(0.0, (d - 3.0) / 6.0)); t = t * t * (3 - 2 * t)
        return ledge * (1 - t) + nat * t
    o = O.grid(x0, x1, y0, y1, nx, ny, h, R.ground_mat()); o["catch"] = True
    return h, kd, o

def forest(h, kd, n, x0, x1, y0, y1, clear=7.5, keep=lambda x, y: True, seed=8, clump=-0.05):
    """scanned firs in loose clumps, the way a real treeline grows"""
    r = random.Random(seed); kinds = R.trees(); spots = 0; tries = 0
    while spots < n and tries < n * 40:
        tries += 1
        x, y = r.uniform(x0, x1), r.uniform(y0, y1)
        if noise.noise(Vector((x * 0.05, y * 0.05, seed))) < clump or kd.find((x, y, 0))[2] <= clear or not keep(x, y): continue
        O.inst(r.choice(kinds), (x, y, h(x, y) - 0.25), (0, 0, r.uniform(0, 6.28)), r.uniform(0.42, 1.0)); spots += 1

def _stones(path, s0, s1, n, seed=3):
    """real loose ballast near the camera: thousands of angular stones in four shades"""
    r = random.Random(seed); meshes = []
    shades = [R.gravel_mat(), flat("#8d8177", 0.85, vary=0.3), flat("#5d514a", 0.85, vary=0.3), flat("#a39b92", 0.8, vary=0.3)]
    for k in range(8):
        bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=1, radius=0.062)
        for v in bm.verts: v.co *= r.uniform(0.55, 1.5)
        me = bpy.data.meshes.new("bs"); bm.to_mesh(me); bm.free(); me.materials.append(shades[k % 4]); meshes.append(me)
    for i in range(int(n * 3.5)):
        p, f, side = path.frame(r.uniform(s0, s1)); a = r.uniform(-2.3, 2.3)
        if 0.64 < abs(a) < 0.8: continue  # the rails
        o = bpy.data.objects.new("st", meshes[i % 8]); o.location = p + side * a + Vector((0, 0, -0.29 - max(0.0, abs(a) - 1.5) * 0.7))
        o.rotation_euler = (r.uniform(-1, 1), r.uniform(-1, 1), r.uniform(0, 6)); o.scale = (r.uniform(0.6, 1.25),) * 2 + (r.uniform(0.4, 0.8),)
        o["catch"] = True; bpy.context.scene.collection.objects.link(o)

def scatter(h, kd, x0, x1, y0, y1, rocks=60, tufts=520, seed=21):
    """boulders and dry grass poking through the snow, so the foreground has depth (effect 2)"""
    r = random.Random(seed); rock = R.rock_mat()
    def spot(clear):
        while True:
            x, y = r.uniform(x0, x1), r.uniform(y0, y1)
            if kd.find((x, y, 0))[2] > clear: return x, y
    for _ in range(rocks):
        x, y = spot(2.9); a = 0.08 + 0.36 * r.random() ** 2
        bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=4, radius=1.0); k = r.uniform(0, 50)
        for v in bm.verts: v.co *= 1.0 + 0.45 * noise.fractal(v.co * 1.3 + Vector((k, k, k)), 1.0, 2.0, 4)
        for f in bm.faces: f.smooth = False
        me = bpy.data.meshes.new("rk"); bm.to_mesh(me); bm.free(); me.materials.append(rock)
        o = bpy.data.objects.new("rk", me); o.location = (x, y, h(x, y) - a * 0.08); o.scale = (a, a * r.uniform(0.7, 1.3), a * r.uniform(0.45, 0.8))
        o.rotation_euler.z = r.uniform(0, 6); bpy.context.scene.collection.objects.link(o)
    straw = flat("#b59564", 0.8, vary=0.35)
    def tuft():
        q = random.Random(2)
        for _ in range(34):  # thin blades that bend over at the tip
            a, b, z = q.uniform(0, 6.28), q.uniform(0.02, 0.15), q.uniform(0.09, 0.3)
            mid = (math.cos(a) * b, math.sin(a) * b, z)
            O.rod((math.cos(a) * b * 0.3, math.sin(a) * b * 0.3, 0), mid, 0.0035, straw, n=3)
            O.rod(mid, (math.cos(a) * b * 1.9, math.sin(a) * b * 1.9, z * q.uniform(0.75, 1.15)), 0.0022, straw, n=3)
    c = O.collect("tuft", tuft)
    for _ in range(tufts):
        x, y = spot(2.4); O.inst(c, (x, y, h(x, y) - 0.03), (0, 0, r.uniform(0, 6)), r.uniform(0.7, 1.7))

# ---------- sequences ----------
# train: cars, path index, front position s(t) at the lead car's nose, way = -1 comes down towards s=0, +1 climbs
def backdrop(y0, y1, peak, seed, gap=None, floor=-34.0, base=-30):
    """snowy valley floor and a mountain range in the same photo snow and rock"""
    O.grid(-900, 900, -200, y0 + 80, 150, 110, lambda x, y: floor + O.fbm(x, y, 0.02, 4.0) * 5.0, R.ground_mat("rvalley", scale=4.0))
    m = R.ground_mat("rmtn", rock_lo=0.56, rock_hi=0.82, scale=11.0, rock_break=0.85, relief=0.8)
    def h(x, y):
        t = (y - y0) / (y1 - y0); env = math.sin(math.pi * min(1, max(0, t * 1.15))) ** 0.8
        x2, y2 = x + O.fbm(x, y, 0.006, seed + 9) * 70, y + O.fbm(x, y, 0.006, seed + 11) * 70  # bent ridge lines
        k = max(0.0, 1.0 - abs(noise.fractal(Vector((x2 * 0.0034 + seed, y2 * 0.0034, seed)), 1.0, 2.0, 4)) * 0.9) ** 1.7 * (0.55 + 0.45 * O.fbm(x, y, 0.0017, seed + 5)) + O.fbm(x2, y2, 0.012, seed) * 0.05 + O.fbm(x, y, 0.05, seed + 2) * 0.008
        dip = 1.0 if gap is None else 0.25 + 0.75 * min(1.0, abs(x - gap) / 320)
        return base + peak * env * max(0.0, k) * dip
    O.grid(-1300, 1300, y0, y1, 620, 220, h, m)
    r = random.Random(int(seed * 7)); kinds = [o.instance_collection for o in bpy.data.objects if o.instance_type == "COLLECTION"]
    kinds = list(dict.fromkeys(kinds)); spots = 0; tries = 0
    while kinds and spots < 1400 and tries < 30000:  # forest in the valley far below
        tries += 1; x, y = r.uniform(70, 420) * r.choice((1, 1, 1, -1)), r.uniform(-20, y0)
        if noise.noise(Vector((x * 0.018, y * 0.018, seed))) < 0.08: continue
        O.inst(r.choice(kinds), (x, y, floor + O.fbm(x, y, 0.02, 4.0) * 5.0 - 0.3), (0, 0, r.uniform(0, 6.28)), r.uniform(0.6, 1.1)); spots += 1

def seq_a():
    """hook: one loaded train snakes down the mountain and past the camera"""
    B.ST["fog"] = (R.FOG, 150.0, 2600.0)
    zf = lambda s: 0.085 * (s - 34)
    p = Path([(9, -24), (5.6, -4), (4.6, 12), (3.0, 28), (-2.0, 46), (-5.0, 68), (0.0, 92), (15, 112), (38, 126), (66, 138)], zf)
    B.ST["sun"] = R.sky((-0.72, -0.60))  # low sun over the left shoulder of the camera
    meshes = vehicles(["loco", "loco_b", "wagon"])
    h, kd, gr = ground([p], -75, 85, -30, 190, 300, 380)
    lay_track(p); lay_catenary(p, -1 if p.frame(40)[2].x > 0 else 1, s0=20); _stones(p, 10, 70, 2600)
    forest(h, kd, 420, -60, 70, -10, 170, keep=lambda x, y: not (abs(x + 1) < 9 and y < 26))
    scatter(h, kd, -12, 16, 2, 45)
    backdrop(520, 1400, 420, 3.0)
    eye = p.at(22).z + 3.1
    O.cam((-1.9, -1.5, eye), (4.4, 40, eye + 0.4), 38, dof=(24.0, 2.2))
    trains = [dict(path=p, cars=["loco", "loco_b"] + ["wagon"] * 8, s=lambda t: 68.0 - 7.0 * t, way=-1)]
    return meshes, trains, 140

def _two(upper_up):
    B.ST["fog"] = (R.FOG, 150.0, 2000.0)
    B.ST["sun"] = R.sky((0.25, -0.9))
    def zf(s):  # a crest at s = 92: the trains tip over it
        k = 0.095
        if s < 80: return k * (s - 30)
        if s < 104: return k * 50 + k * (s - 80) - k * (s - 80) ** 2 / 36
        return k * 50 + k * 24 - k * 16 - k * (s - 104) * 0.35
    pts = [(1.0, -30), (1.0, 0), (1.6, 25), (3.0, 50), (2.0, 75), (-2.0, 100), (-10, 125), (-22, 150), (-38, 175)]
    low, up = Path(pts, zf, 3.0), Path(pts, zf, -5.2)
    meshes = vehicles(["loco", "loco_b", "wagon", "diesel", "wagon_e"])
    h, kd, gr = ground([low, up], -75, 85, -30, 200, 300, 380, seed=15.0)
    for p, sgn in ((low, 12), (up, 25)):  # masts on the far (+x) side of each track
        lay_track(p); lay_catenary(p, -1 if p.frame(40)[2].x < 0 else 1, s0=sgn); _stones(p, 14, 60, 1400)
    forest(h, kd, 650, -65, 75, -10, 185, keep=lambda x, y: not (-22 < x < 14 and y < 30), clump=-0.3)
    scatter(h, kd, -18, 18, 5, 55)
    backdrop(560, 1500, 330, 7.0, gap=-120, floor=-44.0, base=-40)
    eye = low.at(30).z + 9.0
    lift = 0.6 if upper_up else -3.6
    O.cam((-12.0, -2.0, eye + lift), (5.5, 55, eye + lift * 0.45 - 2.0), 40, dof=(38.0, 2.0))
    return meshes, low, up

def seq_b():
    """two giant trains tip over the crest side by side"""
    meshes, low, up = _two(False)
    trains = [dict(path=low, cars=["loco", "loco_b"] + ["wagon"] * 8, s=lambda t: 98.0 - 9.4 * t - 0.4 * t * t, way=-1),
              dict(path=up, cars=["diesel"] + ["wagon"] * 10, s=lambda t: 101.0 - 9.1 * t - 0.4 * t * t, way=-1)]
    return meshes, trains, 156

def seq_c():
    """payoff: the loaded train rolls down while the empty one climbs home"""
    meshes, low, up = _two(True)
    trains = [dict(path=up, cars=["loco", "loco_b"] + ["wagon"] * 7, s=lambda t: 68.0 - 6.0 * t, way=-1),
              dict(path=low, cars=["loco", "loco_b"] + ["wagon_e"] * 7, s=lambda t: 40.0 + 6.5 * t, way=1)]
    return meshes, trains, 140

def seq_d():
    """the view along the track (Arghya's reference shot): just behind and above the engine, the line running off to the mountains"""
    B.ST["fog"] = (R.FOG, 150.0, 2600.0)
    zf = lambda s: -0.05 * (s - 60)
    p = Path([(0, -60), (0, -20), (0, 20), (0.3, 60), (1.5, 100), (5, 140), (12, 180), (24, 215)], zf)
    B.ST["sun"] = R.sky((-0.85, -0.35))
    meshes = vehicles(["loco", "loco_b", "wagon"])
    h, kd, gr = ground([p], -75, 85, -40, 220, 300, 400, seed=9.0)
    lay_track(p, s0=20); lay_catenary(p, 1, s0=58); _stones(p, 50, 130, 2600)
    forest(h, kd, 440, -65, 75, -10, 200, keep=lambda x, y: not (abs(x) < 12 and y < 50))
    scatter(h, kd, -16, 16, 6, 60, seed=33)
    backdrop(520, 1400, 400, 5.0)
    eye = p.at(60).z
    O.cam((-4.4, 0.0, eye + 7.6), (1.0, 40, eye + 1.6), 35, dof=(32.0, 2.8))
    trains = [dict(path=p, cars=["loco", "loco_b"] + ["wagon"] * 3, s=lambda t: 80.0 + 4.0 * t, way=1)]
    return meshes, trains, 90

SEQS = {"a": seq_a, "b": seq_b, "c": seq_c, "d": seq_d}

# ---------- placing and projecting ----------
def cars_of(tr, meshes):
    out = []; off = 0.0
    for kind in tr["cars"]:
        o = bpy.data.objects.new(kind, meshes[kind]); bpy.context.scene.collection.objects.link(o)
        out.append((o, kind, off + LENGTH[kind] / 2)); off += LENGTH[kind]
    return out

def place(tr, cars, t):
    p, way, front = tr["path"], tr["way"], tr["s"](t)
    for o, kind, off in cars:
        s = front - way * off; b = BOGIE[kind]
        a, c = p.at(s - b), p.at(s + b); d = (c - a).normalized()
        if way > 0: d = -d  # nose (local -x) points the way it travels
        o.location = (a + c) / 2; o.rotation_euler = (0, -math.asin(d.z), math.atan2(d.y, d.x))

def px(p):
    v = world_to_camera_view(bpy.context.scene, bpy.context.scene.camera, Vector(p))
    return [round(v.x * 720, 1), round((1 - v.y) * 1280, 1), round(v.z, 2)]

def anchors(trains, cars, t):
    bpy.context.view_layer.update(); out = []
    for tr, cs in zip(trains, cars):
        o, kind, _ = cs[0]; M = o.matrix_world
        nose = -8.98 if kind == "loco" else -10.25; hz = 1.98 if kind == "loco" else 2.45; hy = 0.62 if kind == "loco" else 0.95
        lamps = [M @ Vector((nose, y, hz)) for y in (-hy, hy)]
        ahead = M.to_3x3() @ Vector((-1, 0, 0)); seen = ahead.dot(bpy.context.scene.camera.location - lamps[0]) > 0
        a = {"lamps": [px(q) if seen else [0, 0, 0] for q in lamps], "panto": px(M @ Vector((-3.9, 0, 5.85))),  # no glare from a lamp facing away
             "nose": px(M @ Vector((nose - 0.6, 0, 0.1))), "wheels": [], "wire": []}
        for o, kind, _ in cs[:5]:
            for x in (-BOGIE[kind] - 0.8, BOGIE[kind] - 0.8):
                q = px(o.matrix_world @ Vector((x, 0, 0.05)))
                if q[2] > 1: a["wheels"].append(q)
        a["wire"] = [px(tr["path"].at(s) + Vector((0, 0, 5.92))) for s in range(8, 120, 8)]
        out.append(a)
    return out

def setup(seq, pct):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene; r = sc.render
    r.resolution_x, r.resolution_y, r.resolution_percentage = 720, 1280, pct
    meshes, trains, n = SEQS[seq]()
    cars = [cars_of(tr, meshes) for tr in trains]
    r.engine = "CYCLES"; sc.cycles.device = "CPU"; sc.cycles.use_adaptive_sampling = True; sc.cycles.use_denoising = True; sc.cycles.denoiser = "OPENIMAGEDENOISE"
    sc.cycles.max_bounces = 5; sc.cycles.transparent_max_bounces = 24
    sc.view_settings.view_transform = "AgX"; sc.view_settings.look = "AgX - Medium High Contrast"; sc.view_settings.exposure = 0.25
    return sc, trains, cars, n

def train_box(cars):
    """screen rectangle (0..1) that holds every visible car and its shadow"""
    xs, ys = [], []
    for cs in cars:
        for o, kind, _ in cs:
            half = LENGTH[kind] / 2
            for x in (-half, 0, half):
                for y in (-3.5, 3.5):
                    for z in (-0.8, 6.3):
                        w = o.matrix_world @ Vector((x, y, z))
                        for q in (w, w - B.ST["sun"] * (max(0.0, z + 0.8) / B.ST["sun"].z)):  # the car and its shadow
                            v = world_to_camera_view(bpy.context.scene, bpy.context.scene.camera, q)
                            if v.z > 0.5: xs.append(v.x); ys.append(v.y)
    cl = lambda v: min(1.0, max(0.0, v))
    return (cl(min(xs) - 0.02), cl(max(xs) + 0.02), cl(min(ys) - 0.02), cl(max(ys) + 0.02)) if xs else (0, 0.01, 0, 0.01)

if __name__ == "__main__":
    args = sys.argv[1:]; out, seq, mode = os.path.abspath(args[0]), args[1], args[2]; os.makedirs(out, exist_ok=True)
    pct = int(os.environ.get("PCT", "150")); t0 = time.time()
    sc, trains, cars, n = setup(seq, pct); r = sc.render
    if mode in ("anchors", "fg"):
        data = []
        for f in range(n):
            for tr, cs in zip(trains, cars): place(tr, cs, f / 30)
            data.append(anchors(trains, cars, f / 30))
        json.dump({"frames": data}, open(os.path.join(out, seq + ".json"), "w"), separators=(",", ":"))
    if mode == "bg":
        for cs in cars:
            for o, _, _ in cs: o.hide_render = True
        sc.cycles.samples = int(os.environ.get("SMP", "32")); sc.cycles.adaptive_threshold = 0.015
        r.image_settings.file_format = "JPEG"; r.image_settings.quality = 93; r.filepath = os.path.join(out, seq + ".jpg")
        bpy.ops.render.render(write_still=True)
        print(f"DONE bg {seq} {time.time() - t0:.0f}s", flush=True)
    elif mode == "still":  # everything in one picture, to judge a design
        f = int(args[3]) if len(args) > 3 else 0
        for tr, cs in zip(trains, cars): place(tr, cs, f / 30)
        sc.cycles.samples = int(os.environ.get("SMP", "16")); sc.cycles.adaptive_threshold = 0.03
        r.image_settings.file_format = "JPEG"; r.image_settings.quality = 92; r.filepath = os.path.join(out, f"{seq}_still{f}.jpg")
        bpy.ops.render.render(write_still=True)
        print(f"DONE still {seq} {f} {time.time() - t0:.0f}s", flush=True)
    elif mode == "fg":
        first, last, step = (int(a) for a in args[3:6]) if len(args) > 5 else (0, n, 1)
        train = {o for cs in cars for o, _, _ in cs}
        eye = sc.camera.location
        for o in bpy.data.objects:  # trees beyond the track cannot hide the train: leave them out of the train frames
            if o.instance_type != "COLLECTION": continue
            q = min((tr["path"].at(k * 2.0) for tr in trains for k in range(int(tr["path"].L / 2))), key=lambda q: (q.xy - o.location.xy).length)
            if (o.location.xy - q.xy).dot(eye.xy - q.xy) < 0 or (o.location.xy - eye.xy).length > 130: o.hide_render = True
            o.is_holdout = True; o.visible_shadow = o.visible_diffuse = o.visible_glossy = False
        for o in bpy.data.objects:
            if o in train or o.type != "MESH": continue
            if o.get("catch"): o.is_shadow_catcher = True
            elif max(o.dimensions) > 900: o.visible_camera = False  # the far mountains
            else: o.is_holdout = True; o.visible_shadow = o.visible_diffuse = o.visible_glossy = False  # their shadows are already in the background
        sc.cycles.samples = int(os.environ.get("SMP", "16")); sc.cycles.adaptive_threshold = 0.03
        sc.camera.data.dof.use_dof = False  # trains stay crisp; the depth of field is baked into the background
        r.film_transparent = True; r.use_persistent_data = True
        r.image_settings.file_format = "PNG"; r.image_settings.color_mode = "RGBA"; r.image_settings.compression = 30
        r.use_border = True; r.use_crop_to_border = False
        os.makedirs(os.path.join(out, seq), exist_ok=True)
        for f in range(-1, n + 1):  # keyframed, so that the passing train blurs the way a film camera sees it
            for tr, cs in zip(trains, cars):
                place(tr, cs, f / 30)
                for o, _, _ in cs: o.keyframe_insert("location", frame=f); o.keyframe_insert("rotation_euler", frame=f)
        r.use_motion_blur = True; r.motion_blur_shutter = 0.5
        for f in range(first, min(last, n), step):
            sc.frame_set(f); bpy.context.view_layer.update()
            r.border_min_x, r.border_max_x, r.border_min_y, r.border_max_y = train_box(cars)
            r.filepath = os.path.join(out, seq, f"f{f:04d}.png"); t1 = time.time()
            if os.path.exists(r.filepath): continue  # an interrupted run carries on where it stopped
            bpy.ops.render.render(write_still=True)
            print(f"DONE {seq} {f} {time.time() - t1:.1f}s", flush=True)
