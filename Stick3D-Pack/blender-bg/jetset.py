# Ground sets of the jet-windmill Short: hangar and ramp stills (the 2D characters are drawn over these).
# usage: python jetset.py <out> <shot> [frame]   (env PCT, SMP)  -> <shot>.jpg + <shot>.json (camera for the 2D layer)
import sys, os, math, json, time, random
import bpy, bmesh
from mathutils import Vector, Matrix
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import jet as J
import jetscene as S
import jetsky as K
from jet import V, lin, mat, box, tube

BLUE = dict(stripe="#e8a22a", stripe2="#1f4f94", tail="#1c4a8c", belly="#1c4a8c", engine="#1c4a8c")
RED = dict(stripe="#2b2d33", stripe2="#c02a24", tail="#b32620", belly="#b32620", engine="#b32620")
def hero(tag="h", gear=True): return J.build(dict(), BLUE, tag=tag, gear=gear)
def rival(tag="r", gear=True): return J.build(dict(L=21.6, D=2.6, span=10.0), RED, tag=tag, gear=gear)

def place(j, x, y, yaw, z=None):
    j.root.location = V((x, y, -j.ground if z is None else z)); j.root.rotation_euler = (0, 0, math.radians(yaw))

def hangar_floor(rough=0.3):
    m = S.tex_mat("hfloor", "hangar_concrete_floor", scale=3.0, tint="#d8d8d8")
    m.node_tree.nodes["Principled BSDF"].inputs["Coat Weight"].default_value = 0.35; m.node_tree.nodes["Principled BSDF"].inputs["Coat Roughness"].default_value = 0.12
    return S.plane("floor", 90, 90, m)

def area(loc, tgt, e, size=3.0, col=(1, 1, 1)):
    bpy.ops.object.light_add(type="AREA", location=loc); a = bpy.context.object; a.data.energy = e; a.data.size = size; a.data.color = col; a.rotation_euler = (V(tgt) - V(loc)).to_track_quat("-Z", "Y").to_euler(); a.visible_camera = False; return a

DOOR_N = 8
def shot_hangar_a():
    """he slides something into the belly: low camera beside the jet, the near door hides the bay; frames d00..d08 = doors closing (windmill never seen)"""
    S.setup(int(os.environ.get("PCT", "150")), int(os.environ.get("SMP", "48")))
    d = S.world("hangar_interior", 200, 0.9); hangar_floor()
    j = hero(); bx = j.spec["bay_x"]; place(j, -bx, 0.0, 0); J.set_bay(j, 1); J.set_rat(j, 0.0, fold=0.0)
    S.battery_rack((4.6, 6.5, 0), math.radians(176), cols=2, shelves=3, tag="rackA"); S.step_ladder((-4.4, 4.5, 0), 2.6)
    area((-1.5, -4.5, 5.0), (0, 0, 1), 900, 3.0, (1.0, 0.92, 0.8)); area((3.5, -2.0, 0.6), (0, 0, 0.9), 60, 1.2, (0.7, 0.85, 1.0))
    S.camera((0.35, -4.7, 0.62), (0.1, 0.0, 1.12), 32, fstop=2.8, focus=3.6)
    def pose(f): k = f / DOOR_N; J.set_bay(j, 1 - k * k * (3 - 2 * k))
    return dict(n=DOOR_N + 1, pose=pose, tag="d")

def shot_hangar_b():
    S.setup(int(os.environ.get("PCT", "150")), int(os.environ.get("SMP", "48")))
    d = S.world("hangar_interior", 200, 1.1); hangar_floor()
    j = hero(); place(j, 3.0, 11.5, -8)
    S.battery_rack((-5.2, 5.5, 0), math.radians(100), cols=2, shelves=3, tag="rackC")
    S.battery_rack((-6.4, 2.6, 0), math.radians(95), cols=2, shelves=3, tag="rackD")
    tb, pap = S.drafting_table((-1.2, 0.6, 0), 0.0); S.step_ladder((6.0, 5.0, 0), 2.6)
    for loc, e in (((0, -2, 7), 1800), ((6, 3, 6), 800)):
        bpy.ops.object.light_add(type="AREA", location=loc); a = bpy.context.object; a.data.energy = e; a.data.size = 3.5; a.rotation_euler = (V((0, 2, 1)) - V(loc)).to_track_quat("-Z", "Y").to_euler()
    S.camera((0.4, -8.8, 1.45), (0.2, 0, 1.35), 36, fstop=5.0, focus=9.0)
    return dict(n=1)

def ramp_sky(rot):
    """a real airfield (photo sky, trees, hangar) around the concrete; rot turns it so each shot gets its own backdrop"""
    S.sc.view_settings.exposure = 0.15; d = S.world("derelict_airfield_02", rot, 1.0); S.sun_light(d, 4.0, 0.35, (1.0, 0.86, 0.7)); return d

def shot_ramp():
    S.setup(int(os.environ.get("PCT", "150")), int(os.environ.get("SMP", "40"))); ramp_sky(180)
    m = S.tex_mat("asph", "clean_asphalt", scale=3.0, tint="#e8e8ee"); S.plane("ramp", 800, 800, m)
    h = hero(); r = rival(); place(h, -6.5, 6.0, 52); place(r, 10.0, 22.0, 128)
    S.camera((-1.5, -17, 1.15), (0.2, 6, 3.2), 34)
    return dict(n=1)


_FIR = []
def tree(x, y, h, seed, slope):
    """Poly Haven photo-scanned fir (CC0), linked copies scaled to height h and stood on the sloped ground"""
    if not _FIR:
        before = set(bpy.data.objects)
        bpy.ops.import_scene.gltf(filepath=os.path.expanduser("~/.cache/ore_ph/fir_sapling_medium/fir_sapling_medium.gltf"))
        new = set(bpy.data.objects) - before
        for o in new:
            if o.type != "MESH": continue
            mw = o.matrix_world.copy(); o.parent = None; o.matrix_world = mw; _FIR.append(o)
        for o in new:
            if o.type != "MESH": bpy.data.objects.remove(o)
        zs = [(o.matrix_world @ V(c)).z for o in _FIR for c in o.bound_box]; _FIR.append(max(zs) - min(zs))
        for o in _FIR[:-1]: o.hide_render = True; o.hide_viewport = True
    rnd = random.Random(seed); z = -x * math.tan(slope); k = h / _FIR[-1]; rz = rnd.uniform(0, 6.28)
    for o in _FIR[:-1]:
        c = o.copy(); c.data = o.data; S.sc.collection.objects.link(c); c.hide_render = False; c.hide_viewport = False
        c.scale = (k, k, k * rnd.uniform(0.92, 1.1)); c.rotation_euler = (0, 0, rz); c.location = V((x, y, z))

def shot_hill():
    """S10: the road the boy freewheels down (bike and rider are drawn in 2D on top)"""
    S.setup(int(os.environ.get("PCT", "150")), int(os.environ.get("SMP", "40"))); S.sc.view_settings.exposure = 0.1
    d = S.world("syferfontein_6d_clear_puresky", sun_az=70, strength=1.0); S.sun_light(d, 4.0, 0.4, (1.0, 0.9, 0.78))
    sl = math.radians(7.0)
    g = S.plane("grass", 400, 400, S.tex_mat("grass", "aerial_grass_rock", scale=4.0, tint="#a8c878")); g.location = (0, 0, -0.05); g.rotation_euler = (0, sl, 0)
    r = S.plane("road", 400, 2.4, S.tex_mat("asphr", "clean_asphalt", scale=3.0, tint="#d8d8de")); r.rotation_euler = (0, sl, 0)
    ln = mat("line", "#e8e4d8", 0.6)
    for sd in (-1, 1):
        o = box("edge", (0, sd * 2.2, 0.012), (400, 0.12, 0.01), ln); o.rotation_euler = (0, sl, 0)
    for q in range(60):
        o = box("dash", (-95 + q * 3.2, 0, 0.0), (1.6, 0.14, 0.01), ln); o.location.z = -o.location.x * math.tan(sl) + 0.012; o.rotation_euler = (0, sl, 0)
    rnd = random.Random(7)
    for q in range(40):
        x = -70 + q * 4.2 + rnd.uniform(-1, 1); tree(x, rnd.uniform(6, 14), rnd.uniform(5, 9), q, sl)
    for q in range(10):
        x = -60 + q * 14.0 + rnd.uniform(-3, 3); tree(x, -rnd.uniform(9, 16), rnd.uniform(6, 9), q + 50, sl)
    S.camera((0.4, -3.6, 0.85), (0.4, 0, 0.8), 30, fstop=2.8, focus=3.6)
    return dict(n=1)

def shot_ramp_air():
    """outro finale: the airliner has landed, people wave"""
    S.setup(int(os.environ.get("PCT", "150")), int(os.environ.get("SMP", "40"))); ramp_sky(270)
    m = S.tex_mat("asph", "clean_asphalt", scale=3.0, tint="#e8e8ee"); S.plane("ramp", 800, 800, m)
    a = J.build(J.SPEC_AIR, dict(stripe="#c0392b", stripe2="#e8e8e8", tail="#c0392b"), tag="a", gear=True); place(a, 0.0, 34.0, 205)
    S.camera((-2.5, -9.0, 2.05), (1.2, 12, 4.3), 30)
    return dict(n=1)

def _hangar_c(board):
    S.setup(int(os.environ.get("PCT", "150")), int(os.environ.get("SMP", "48")))
    d = S.world("hangar_interior", 200, 1.0); hangar_floor()
    j = hero(); place(j, 9.5, 16.0, -24)
    rk = ((-1.75, 2.6, 0.12), (1.9, 3.0, -0.1), (0.1, 4.6, 0.0)) if not board else ((2.3, 5.2, -0.1), (0.2, 6.4, 0.0))
    for q, (x, y, r) in enumerate(rk): S.battery_rack((x, y, 0), math.pi + r, cols=2, shelves=3, tag="rk%d" % q)
    if board: S.easel((-0.78, 0.55, 0), 0.1, w=1.95, z=1.62)
    area((0, -1, 7), (0, 4, 1), 1500, 3.5, (1.0, 0.93, 0.82)); area((4, 6, 6), (0, 4, 1), 900, 3.5)
    S.camera((0.0, -3.4, 1.2), (0.0, 6.0, 1.05), 31, fstop=3.2, focus=2.9 if not board else 3.4)
    return dict(n=1)
def shot_hangar_c():
    """S1: the batteries he refuses to add, racked right behind him, the jet beyond"""
    return _hangar_c(False)
def shot_hangar_e():
    """S3: the rival laughs at the blueprint with the '?' hole"""
    return _hangar_c(True)

def shot_desk():
    """the blueprint lying on the bench, seen from straight above (the lines and the missing piece are drawn on top, live)"""
    S.setup(int(os.environ.get("PCT", "150")), int(os.environ.get("SMP", "48"))); S.sc.view_settings.exposure = 0.1
    S.world("hangar_interior", 200, 0.55); m = S.tex_mat("bench", "wood_table_001", scale=1.1) if os.path.isdir(os.path.join(S.PH, "wood_table_001")) else mat("bench", "#6d4a2c", 0.5, grime=0.4)
    S.plane("bench", 3, 3, m); blue = mat("bluep", "#1d4f96", 0.7); pp = S.sheet("paper", 1.6, 1.0, blue, curl=0.03); pp.location = (0, 0, 0.004)
    yel = mat("pencil", "#e8b030", 0.4, coat=0.4); steel = mat("st", "#b8bec6", 0.25, metal=1.0); dk = mat("dk", "#22252a", 0.4); red = mat("rd", "#b8322a", 0.45)
    tube("pencil", (-0.36, -0.68, 0.016), (-0.08, -0.6, 0.016), 0.012, yel); tube("tip", (-0.08, -0.6, 0.016), (-0.05, -0.591, 0.016), 0.006, dk)
    box("rule", (0.0, 0.66, 0.008), (0.8, 0.07, 0.006), steel, rot=(0, 0, 0.12), bevel=0.002)
    tube("mug", (0.3, -0.78, 0.0), (0.3, -0.78, 0.12), 0.055, red); tube("coffee", (0.3, -0.78, 0.118), (0.3, -0.78, 0.1215), 0.047, mat("cof", "#2a1508", 0.1, coat=1.0))
    for x, y, r in ((-0.3, 0.76, 0.3), (-0.22, 0.84, 1.1)): tube("bolt", (x, y, 0.012), (x + 0.07 * math.cos(r), y + 0.07 * math.sin(r), 0.012), 0.009, steel); tube("bhead", (x, y, 0.012), (x - 0.014 * math.cos(r), y - 0.014 * math.sin(r), 0.012), 0.017, steel, n=6)
    area((-1.2, 1.0, 1.4), (0, 0, 0), 26, 0.5, (1.0, 0.86, 0.66)); area((1.4, -0.6, 1.2), (0, 0, 0), 7, 0.8, (0.7, 0.85, 1.0))
    S.camera((0, 0, 1.72), (0, 0.0001, 0), 36, fstop=None, focus=1.72)
    return dict(n=1)

def shot_cock_screens():
    """straight at the instrument panel, three screens in frame (the readouts are drawn on them in 2D)"""
    S.setup(int(os.environ.get("PCT", "150")), int(os.environ.get("SMP", "48")))
    d = S.world("kloofendal_43d_clear_puresky", sun_az=70, strength=0.35)
    cockpit(os.environ.get("ACC", "#2f6fb3")); K.cloud_deck(z=-2000.0); cock_lights()
    S.camera((0.42, 0.0, 0.9), (1.1, 0.0, 0.86), 30)
    return dict(n=1)

def shot_hangar_d():
    """S4: the drafting table where the loser tears up his design"""
    S.setup(int(os.environ.get("PCT", "150")), int(os.environ.get("SMP", "48")))
    d = S.world("hangar_interior", 200, 1.1); hangar_floor()
    j = hero(); place(j, 5.0, 13.0, -14)
    S.battery_rack((-4.2, 6.0, 0), math.radians(100), cols=2, shelves=3, tag="rackC")
    tb, pap = S.drafting_table((0.0, 2.2, 0), 0.0); S.step_ladder((4.6, 5.5, 0), 2.6)
    for loc, e in (((0, -1, 7), 1800), ((4, 4, 6), 900)):
        bpy.ops.object.light_add(type="AREA", location=loc); a = bpy.context.object; a.data.energy = e; a.data.size = 3.5; a.rotation_euler = (V((0, 3, 1)) - V(loc)).to_track_quat("-Z", "Y").to_euler()
    S.camera((0.2, -2.0, 1.25), (0.0, 2.2, 0.95), 26, fstop=3.2, focus=4.2)
    return dict(n=1)

def shot_ramp_b():
    """S16: the hero jet has landed softly; the two men stand by its nose"""
    S.setup(int(os.environ.get("PCT", "150")), int(os.environ.get("SMP", "40"))); ramp_sky(0)
    m = S.tex_mat("asph", "clean_asphalt", scale=3.0, tint="#e8e8ee"); S.plane("ramp", 800, 800, m)
    h = hero(); place(h, -4.0, 14.0, 168); r = rival(); place(r, 16.0, 30.0, 140)
    S.camera((1.5, -1.5, 1.3), (-1.0, 12, 2.2), 28)
    return dict(n=1)

SHOTS = {"hangar_a": shot_hangar_a, "hangar_b": shot_hangar_b, "ramp": shot_ramp}
# ------------------------------------------------------------------ cockpit (interior of the hero / rival jet)
def soft(name, c, s, m, rot=(0, 0, 0), r=0.45):
    """upholstered / moulded part: a superellipsoid that fills its full size (r 0 = square corners, 0.5 = egg)"""
    e = 0.12 + r * 0.75; nu, nv = 40, 24; f = lambda t: math.copysign(abs(t) ** e, t); vs, fs = [], []
    for j in range(nv + 1):
        v = -math.pi / 2 + math.pi * j / nv
        for i in range(nu):
            u = 2 * math.pi * i / nu; vs.append((s[0] / 2 * f(math.cos(v)) * f(math.cos(u)), s[1] / 2 * f(math.cos(v)) * f(math.sin(u)), s[2] / 2 * f(math.sin(v))))
    for j in range(nv):
        for i in range(nu): k = (i + 1) % nu; fs.append((j * nu + i, j * nu + k, (j + 1) * nu + k, (j + 1) * nu + i))
    me = bpy.data.meshes.new(name); me.from_pydata(vs, [], fs); me.update(); o = bpy.data.objects.new(name, me); S.sc.collection.objects.link(o)
    o.location = c; o.rotation_euler = rot; me.materials.append(m)
    for p in me.polygons: p.use_smooth = True
    return o
def capsule(name, a, b, r, m):
    o = tube(name, a, b, r, m, n=20)
    for p in (a, b):
        bpy.ops.mesh.primitive_uv_sphere_add(segments=20, ring_count=12, radius=r, location=p); q = bpy.context.object; q.name = name; q.data.materials.append(m); bpy.ops.object.shade_smooth()
    return o
def curve_tube(name, pts, r, m):
    cu = bpy.data.curves.new(name, "CURVE"); cu.dimensions = "3D"; cu.bevel_depth = r; cu.bevel_resolution = 5; sp = cu.splines.new("NURBS"); sp.points.add(len(pts) - 1)
    for q, p in zip(sp.points, pts): q.co = (*p, 1.0)
    sp.use_endpoint_u = True; sp.order_u = 3; o = bpy.data.objects.new(name, cu); S.sc.collection.objects.link(o); cu.materials.append(m); return o

SEAT_X, SEAT_Y = -0.12, 0.56
def cockpit(accent="#2f6fb3"):
    """x forward, y left, z up, floor at z = 0: curved cabin shell with round-cornered windows, padded seats, yokes, pedestal, overhead panel"""
    P = lambda n, c, r=0.6, **k: mat("ck_" + n, c, r, **k)
    trim = P("trim", "#8d8f90", 0.8); trim2 = P("trim2", "#5d6168", 0.7); dark = P("dark", "#1d2024", 0.55); panel = P("panel", "#33373d", 0.5); carpet = P("carpet", "#2b2a2c", 0.95)
    leather = P("leather", "#5a3a26", 0.42, coat=0.25, coat_rough=0.35); seam = P("seam", "#c9a06a", 0.7); steel = P("steel", "#a3a9b0", 0.28, metal=1.0); acc = P("acc", accent, 0.4, coat=0.5)
    belt = P("belt", accent, 0.75); black = P("black", "#0c0d0f", 0.35, coat=0.4); amber = P("amber", "#ffb030", 0.4, emit="#ff9a20", estr=2.2); green = P("green", "#58e078", 0.4, emit="#40e070", estr=1.6); white = P("white", "#dfe6ee", 0.4, emit="#cfe0ff", estr=1.2)
    # shell: superellipse section swept along x (seen from inside), with ribs that catch the light
    n = 56; e = 2 / 3.0
    def ring(x, k=1.0):
        out = []
        for q in range(n):
            a = 2 * math.pi * q / n; c, s_ = math.cos(a), math.sin(a); out.append(V((x, 1.12 * k * math.copysign(abs(c) ** e, c), 1.02 + 1.02 * k * math.copysign(abs(s_) ** e, s_))))
        return out
    J.loft("shell", [ring(x) for x in (-1.0, -0.4, 0.2, 0.8, 1.7)], [trim], closed=True, caps=(True, False), crease=60.0)
    for x in (-0.98, -0.52, 0.98):
        r_ = [[p + (V((0, 0, 1.02)) - V((0, p.y, p.z))).normalized() * d for p in ring(x + dx)] for dx, d in ((-0.035, 0.0), (-0.025, 0.035), (0.025, 0.035), (0.035, 0.0))]
        J.loft("rib", r_, [trim2], closed=True, caps=(False, False), crease=60.0)
    box("floor", (0.35, 0, 0.09), (2.8, 1.9, 0.03), carpet)
    # rear bulkhead: door with rounded edge and window, breaker panels either side
    soft("doorframe", (-0.955, 0, 1.02), (0.06, 0.74, 1.8), trim2, r=0.4); soft("door", (-0.93, 0, 1.0), (0.05, 0.62, 1.66), panel, r=0.4); capsule("handle", (-0.89, -0.2, 0.98), (-0.89, -0.2, 1.1), 0.014, steel)
    for sd in (1, -1):
        box("breakers", (-0.95, sd * 0.68, 1.25), (0.04, 0.42, 0.86), dark, bevel=0.015)
        for q in range(7):
            for r in range(5):
                y, z = sd * 0.68 - 0.15 + r * 0.075, 0.92 + q * 0.11; tube("brk", (-0.93, y, z), (-0.905, y, z), 0.013, black if (q * 5 + r) % 7 else white, n=10)
    # side windows: glowing sky behind a round-cornered dark frame
    sky = P("pane", "#9cc6ee", 1.0, emit="#8fc0f0", estr=2.6)
    for sd in (1, -1):
        for x, w in ((0.42, 0.78), (-0.24, 0.34)):
            soft("winrim", (x, sd * 1.105, 1.32), (w + 0.1, 0.09, 0.56), black, r=0.42); soft("pane", (x, sd * 1.085, 1.32), (w, 0.09, 0.46), sky, r=0.42)
        soft("ledge", (0.25, sd * 1.0, 0.94), (1.9, 0.18, 0.07), trim2, r=0.4)
        capsule("grab", (-0.3, sd * 1.0, 1.68), (0.05, sd * 1.0, 1.68), 0.018, black)
    # overhead panel: small, with toggles and lit push-buttons
    box("overhead", (0.15, 0, 1.955), (0.95, 0.56, 0.07), dark, bevel=0.03)
    for q in range(8):
        for r in range(6):
            x, y = -0.24 + q * 0.112, -0.21 + r * 0.084
            if (q + r) % 4 == 1: box("lamp", (x, y, 1.916), (0.05, 0.042, 0.014), (amber, green, white)[(q * r) % 3], bevel=0.005)
            elif r % 2: tube("tog", (x, y, 1.92), (x + 0.012, y, 1.885), 0.006, steel, n=8)
            else: tube("knob", (x, y, 1.92), (x, y, 1.895), 0.016, black, n=16)
    # centre pedestal with throttles
    soft("ped", (0.42, 0, 0.36), (1.15, 0.36, 0.62), panel, r=0.2); box("pedtop", (0.42, 0, 0.672), (1.05, 0.31, 0.02), dark, bevel=0.006)
    for q in range(5):
        for r in range(4):
            x, y = -0.02 + q * 0.075, -0.11 + r * 0.073; (box("btn", (x, y, 0.69), (0.045, 0.045, 0.014), (green, black, amber, black)[(q + 2 * r) % 4], bevel=0.005) if q % 2 == 0 else tube("knob2", (x, y, 0.68), (x, y, 0.705), 0.02, black, n=16))
    for sd in (-1, 1): capsule("thr", (0.6, sd * 0.055, 0.68), (0.5, sd * 0.055, 0.85), 0.011, steel); capsule("thrk", (0.5, sd * 0.055 - 0.028, 0.86), (0.5, sd * 0.055 + 0.028, 0.86), 0.022, black)
    # yokes: column from the floor, ram-horn wheel
    for sd in (1, -1):
        yc = sd * SEAT_Y; curve_tube("col", [(0.95, yc, 0.1), (0.84, yc, 0.45), (0.74, yc, 0.8)], 0.026, black)
        curve_tube("horn", [(0.68, yc - 0.19, 1.0), (0.70, yc - 0.2, 0.86), (0.73, yc - 0.1, 0.79), (0.735, yc, 0.8), (0.73, yc + 0.1, 0.79), (0.70, yc + 0.2, 0.86), (0.68, yc + 0.19, 1.0)], 0.021, black)
        soft("boss", (0.72, yc, 0.8), (0.05, 0.13, 0.09), acc, r=0.4)
        for k in (-1, 1): box("pedal", (1.0, yc + k * 0.09, 0.22), (0.03, 0.1, 0.13), steel, bevel=0.01)
    # seats: puffed cushions with side bolsters, stitched seams, headrest on two posts, harness
    for sd in (1, -1):
        yc = sd * SEAT_Y; t = math.radians(-10)
        soft("seatbase", (SEAT_X, yc, 0.22), (0.5, 0.42, 0.3), dark, r=0.2)
        soft("cush", (SEAT_X + 0.04, yc, 0.45), (0.58, 0.44, 0.17), leather, r=0.3)
        soft("backshell", (SEAT_X - 0.34, yc, 0.93), (0.1, 0.52, 0.86), dark, rot=(0, t, 0), r=0.3)
        for q in range(3): soft("back", (SEAT_X - 0.235 - q * 0.043, yc, 0.67 + q * 0.245), (0.15, 0.4, 0.252), leather, rot=(0, t, 0), r=0.3)
        for k in (-1, 1):
            soft("bolst", (SEAT_X + 0.03, yc + k * 0.215, 0.48), (0.56, 0.12, 0.2), leather, r=0.4); soft("backbol", (SEAT_X - 0.27, yc + k * 0.215, 0.92), (0.2, 0.12, 0.8), leather, rot=(0, t, 0), r=0.4)
            capsule("post", (SEAT_X - 0.38, yc + k * 0.07, 1.25), (SEAT_X - 0.41, yc + k * 0.07, 1.42), 0.011, steel)
            soft("armrest", (SEAT_X - 0.02, yc + k * 0.33, 0.71), (0.44, 0.075, 0.07), dark, r=0.4)
            a_ = [(SEAT_X - 0.27, yc + k * 0.07, 1.3), (SEAT_X - 0.2, yc + k * 0.075, 1.18), (SEAT_X - 0.15, yc + k * 0.06, 0.9), (SEAT_X - 0.09, yc + k * 0.03, 0.62), (SEAT_X - 0.05, yc, 0.55)]; curve_tube("belt", a_, 0.016, belt)
        soft("buckle", (SEAT_X - 0.05, yc, 0.57), (0.04, 0.07, 0.07), steel, r=0.3)
        soft("head", (SEAT_X - 0.4, yc, 1.5), (0.13, 0.32, 0.22), leather, rot=(0, t, 0), r=0.35)

def cock_lights():
    """daylight falls in through the windshield (behind the camera); a small warm lamp and the panel glow fill the cabin"""
    for loc, tgt, e, sz, col in (((2.1, 0.5, 1.75), (-0.3, -0.1, 0.9), 62, 1.1, (1.0, 0.94, 0.86)), ((0.1, 0.0, 1.86), (0.0, 0, 0), 7, 0.5, (1.0, 0.8, 0.55)), ((1.25, 0.0, 0.8), (-0.2, 0, 0.9), 9, 0.9, (0.55, 0.75, 1.0))):
        bpy.ops.object.light_add(type="AREA", location=loc); a = bpy.context.object; a.data.energy = e; a.data.size = sz; a.data.color = col; a.visible_camera = False
        a.rotation_euler = (V(tgt) - V(loc)).to_track_quat("-Z", "Y").to_euler()

def shot_cock_pilot():
    """camera on the dash looking back at the two pilots' seats"""
    S.setup(int(os.environ.get("PCT", "150")), int(os.environ.get("SMP", "48"))); S.sc.view_settings.exposure = 0.0
    d = S.world("kloofendal_43d_clear_puresky", sun_az=70, strength=0.35)
    cockpit(os.environ.get("ACC", "#2f6fb3")); K.cloud_deck(z=-2000.0); cock_lights()
    if os.environ.get("TAPE", "0") == "1":  # the torn blueprint, taped back together, stuck on the cabin door
        o = S.sheet("tp", 0.58, 0.3625, S.blueprint_mat(), curl=0.008); o.rotation_euler = (math.radians(90), math.radians(3), math.radians(90)); o.location = (-0.895, 0, 1.34)
        tp = mat("tape", "#e6dcb0", 0.5)
        for y, z, r in ((0.27, 1.52, 40), (-0.27, 1.5, -40), (0.27, 1.17, -40), (-0.27, 1.16, 40), (-0.035, 1.485, 5), (-0.045, 1.37, -6), (-0.045, 1.21, 4)): box("tape", (-0.887, y, z), (0.002, 0.11, 0.032), tp, rot=(math.radians(r), 0, 0))
    S.camera((1.45, 0.0, 1.3), (-0.4, 0.0, 1.02), 25, fstop=4.0, focus=1.6)
    return dict(n=1)

PK = 0.00125  # metres per 720p pixel on the instrument panel (the camera looks straight at it, so screens stay true rectangles)
def shot_cock_panel():
    """the instrument panel seen head-on with the clouds ahead; four black glass screens, their readouts are drawn on top in 2D"""
    S.setup(int(os.environ.get("PCT", "150")), int(os.environ.get("SMP", "48"))); S.sc.view_settings.exposure = 0.0
    S.world("kloofendal_43d_clear_puresky", sun_az=70, strength=0.6); K.haze_below_horizon(); K.cloud_deck(z=-1500.0)
    P = lambda n, c, r=0.6, **k: mat("cp_" + n, c, r, **k); acc = P("acc", os.environ.get("ACC", "#2f6fb3"), 0.4, coat=0.5)
    pan = P("pan", "#4a5058", 0.55); dk = P("dk", "#17191d", 0.6); lea = P("lea", "#22201f", 0.75); steel = P("steel", "#a9afb6", 0.25, metal=1.0); glass = P("glass", "#020304", 0.06, coat=1.0); black = P("blk", "#0b0c0e", 0.35, coat=0.4); trim = P("trim", "#6d7278", 0.7)
    lamps = [P("la", "#ffb030", 0.4, emit="#ff9a20", estr=2.0), P("lg", "#58e078", 0.4, emit="#40e070", estr=1.4), P("lw", "#dfe6ee", 0.4, emit="#cfe0ff", estr=1.0)]
    X = 0.8; W = lambda px, py: (-(px - 360) * PK, 0.8 - (py - 640) * PK)  # pixel -> (y, z) on the panel face
    box("panel", (X + 0.05, 0, 0.72), (0.1, 1.5, 1.0), pan, bevel=0.01)
    soft("shield", (X - 0.01, 0, 1.268), (0.22, 1.7, 0.07), lea, r=0.3)
    for q in range(26): y = -0.62 + q * 0.05; capsule("st", (X - 0.1215, y, 1.27), (X - 0.1215, y + 0.022, 1.27), 0.0018, acc)
    for px, py in ((197, 455), (523, 455), (197, 725), (523, 725)):
        y, z = W(px, py); soft("bezel", (X - 0.004, y, z), (0.03, 316 * PK, 264 * PK), dk, r=0.06); soft("glass", (X - 0.014, y, z), (0.02, 290 * PK, 238 * PK), glass, r=0.05)
        for q in range(7): soft("key", (X - 0.02, y + (q - 3) * 0.05, z - 125.5 * PK), (0.012, 0.026, 0.008), lamps[2] if q == 3 else trim, r=0.2)
    for sx in (30, 690):  # screws and a brushed side strip in the jet's colour
        y, _ = W(sx, 0); box("strip", (X - 0.003, y, W(0, 590)[1]), (0.008, 0.018, 0.66), acc, bevel=0.003)
    # lower console with throttles and lit buttons (sits behind the captions)
    box("cons", (X - 0.14, 0, W(0, 1010)[1]), (0.34, 0.74, 0.22), pan, rot=(0, math.radians(-24), 0), bevel=0.025)
    for q in range(9):
        for r in range(3): y = -0.3 + q * 0.075; soft("bt", (X - 0.2 - r * 0.055, y, W(0, 935 + r * 30)[1] + 0.028), (0.04, 0.05, 0.016), (lamps[(q + r) % 3] if (q * 2 + r) % 5 == 0 else black), rot=(0, math.radians(-24), 0), r=0.15)
    for y in (-0.05, 0.05): capsule("thr", (X - 0.08, y, 0.38), (X - 0.15, y, 0.5), 0.009, steel); capsule("thk", (X - 0.15, y - 0.022, 0.505), (X - 0.15, y + 0.022, 0.505), 0.015, acc)
    # windshield: posts and header, rounded
    for y0, y1 in ((0.0, 0.0), (0.62, 0.5), (-0.62, -0.5)): capsule("post", (X + 0.25, y0, 1.15), (X - 0.05, y1, 2.0), 0.03 if y0 else 0.022, dk)
    for sd in (1, -1): box("wall", (X - 0.2, sd * 0.78, 1.2), (1.4, 0.2, 1.6), trim, bevel=0.05)
    area((-0.5, 0.35, 1.75), (X, 0, 0.8), 13, 0.7, (1.0, 0.93, 0.84)); area((-0.4, -0.5, 0.9), (X, 0, 0.6), 3.5, 0.5, (0.6, 0.78, 1.0))
    S.camera((0.0, 0.0, 1.35), (1.0, 0.0, 1.35), 32, shift=(0, (0.8 - 1.35) / 0.9))
    return dict(n=1)
SHOTS.update({"hangar_e": shot_hangar_e, "desk": shot_desk, "cock_pilot": shot_cock_pilot, "cock_panel": shot_cock_panel, "hill": shot_hill, "hangar_c": shot_hangar_c, "hangar_d": shot_hangar_d, "ramp_b": shot_ramp_b, "cock_screens": shot_cock_screens, "ramp_air": shot_ramp_air})
if __name__ == "__main__":
    out, name = os.path.abspath(sys.argv[1]), sys.argv[2]; os.makedirs(out, exist_ok=True); t0 = time.time()
    meta = SHOTS[name](); S.cam_json(os.path.join(out, name + ".json")); r = S.sc.render; r.filepath = os.path.join(out, name + ".jpg")
    if meta.get("pose") and len(sys.argv) > 3:  # moving set: <shot>_<tag>NN.jpg for every frame
        for f in range(meta["n"]):
            p = os.path.join(out, f"{name}_{meta['tag']}{f:02d}.jpg")
            if not os.path.exists(p): meta["pose"](f); r.filepath = p; bpy.ops.render.render(write_still=True)
    else: bpy.ops.render.render(write_still=True)
    print("DONE", name, f"{time.time() - t0:.0f}s")
