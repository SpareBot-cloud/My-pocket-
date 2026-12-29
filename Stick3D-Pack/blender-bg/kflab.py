# The wind-tunnel lab (shots LA LB LC): a bench with an air launcher, a blue test pipe (the pale bullets must stand out against it), four model bullets with different noses and a ribbon at the pipe's end.
# The camera is static in each shot; 2D engineers (King.tsx) stand in front of / beside the bench. Everything is a pure function of story time.
import sys, os, math, random
import numpy as np
import bpy, bmesh
from mathutils import Vector, Matrix
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import jetscene as JS, jet as J
from jet import mat, lin, V, loft, tube, revolve, box, finish
import kfworld as W

PCT = int(os.environ.get("PCT", "75")); SMP = int(os.environ.get("SMP", "14"))
class Ctx: pass
C = Ctx()
def ss(a, b, x): x = min(1.0, max(0.0, (x - a) / (b - a))); return x * x * (3 - 2 * x)

BY, BZ = 2.5, 0.92                       # bench centre line (y) and top height (z)
PIPE_Z = BZ + 0.3; PIPE_X0, PIPE_X1 = -1.55, 1.75; BORE = 0.09
# (name, nose kind, strength of the puff at the pipe end 0..1)
BULLETS = [("flat", 1.0), ("round", 0.78), ("cone", 0.55), ("flat2", 1.0), ("long", 0.04)]
SHOT_T = {"flat": 22.0, "round": 22.7, "cone": 23.35, "flat2": 24.4, "long": 25.0}     # story times when each bullet leaves the muzzle (see King.tsx cues)
FLY = 0.36                               # seconds from muzzle to pipe end (slowed down: the real ones fly much faster)

def bullet_mesh(kind, name):
    kind = kind.rstrip("2")
    """a model bullet on the x axis, tail at x=-0.1, nose at x=+0.1 (flat/round/cone) or x=+0.2 (long): radius 0.03"""
    S = 2.0; R = 0.03; body = [(-0.1, 0.0), (-0.1, R), (0.0, R)]
    if kind == "flat": prof = body + [(0.1, R), (0.1, 0.0)]
    elif kind == "round": prof = body + [(0.0 + R * math.sin(a), R * math.cos(a)) for a in np.linspace(0.0, math.pi / 2, 10)][1:] ; prof = [(-0.1, 0.0), (-0.1, R), (0.07, R)] + [(0.07 + R * math.sin(a), R * math.cos(a)) for a in np.linspace(0.12, math.pi / 2, 9)]
    elif kind == "cone": prof = [(-0.1, 0.0), (-0.1, R), (0.02, R), (0.11, 0.0)]
    else: prof = [(-0.1, 0.0), (-0.1, R), (0.02, R)] + [(0.02 + 0.2 * (1 - (1 - u) ** 1.6) * 0.9 + 0.0, R * (1 - u ** 1.7)) for u in np.linspace(0.08, 1.0, 14)]
    prof = [(x * S, r * S) for (x, r) in prof]
    m = mat("bullet_" + kind, "#c7ccd2", 0.25, 0.9, tag=name); band = mat("bullet_band", "#c9372b", 0.4, 0.2, tag=name)
    rings = []
    n = 40
    for (x, r) in prof: rings.append([V((x, r * math.cos(2 * math.pi * j / n), r * math.sin(2 * math.pi * j / n))) for j in range(n)])
    o = loft(name, rings, [m, band], closed=True, crease=40.0, caps=(True, True))
    return o

def build():
    sc = JS.setup(PCT, SMP, 1080, 1920); JS.PH = os.path.expanduser("~/.cache/king_ph"); C.sc = sc
    sc.view_settings.view_transform = "AgX"; sc.view_settings.look = "AgX - Medium High Contrast"; sc.cycles.transparent_max_bounces = 64
    d = JS.world("kloofendal_48d_partly_cloudy_puresky", strength=0.9, sun_az=-60.0); sun = JS.sun_light(d, energy=3.0, angle=0.05, color=(1.0, 0.94, 0.84)); sun.rotation_euler = Vector((-0.5, 0.45, 0.8)).to_track_quat("Z", "Y").to_euler()
    floor = JS.tex_mat("labfloor", "terrazzo_tiles", 1.4, tint="#9ea39e", box_map=True); wall = JS.tex_mat("labwall", "white_stucco", 2.0, tint="#cfd8d2", box_map=True); bm = JS.tex_mat("benchtop", "metal_plate", 1.0, tint="#6c7078", box_map=True)
    wood = JS.tex_mat("benchwood", "brown_planks_03", 1.2, tint="#b9a58a", box_map=True); steel = mat("labsteel", "#a9aeb5", 0.3, 0.9); dark = mat("labdark", "#1d2024", 0.5, 0.3)
    box("lab_floor", (0, 2.0, -0.05), (14, 12, 0.1), floor)
    # back wall with a window (daylight through it) at the left
    wx0, wx1, wz0, wz1 = -3.7, -2.3, 1.2, 2.7
    box("wall_l", ((-7.0 + wx0) / 2, 3.55, 1.6), (wx0 + 7.0, 0.1, 3.4), wall); box("wall_r", ((7.0 + wx1) / 2, 3.55, 1.6), (7.0 - wx1, 0.1, 3.4), wall)
    box("wall_b", ((wx0 + wx1) / 2, 3.55, wz0 / 2), (wx1 - wx0, 0.1, wz0), wall); box("wall_t", ((wx0 + wx1) / 2, 3.55, (wz1 + 3.3) / 2), (wx1 - wx0, 0.1, 3.3 - wz1), wall)
    fr = mat("winframe", "#e9e9e4", 0.5)
    for (cx, cz, sx, sz) in (((wx0 + wx1) / 2, wz0, wx1 - wx0 + 0.12, 0.07), ((wx0 + wx1) / 2, wz1, wx1 - wx0 + 0.12, 0.07), (wx0, (wz0 + wz1) / 2, 0.07, wz1 - wz0), (wx1, (wz0 + wz1) / 2, 0.07, wz1 - wz0), ((wx0 + wx1) / 2, (wz0 + wz1) / 2, 0.04, wz1 - wz0)):
        box("winf", (cx, 3.48, cz), (sx, 0.14, sz), fr)
    # a wall monitor with a pressure trace (in-world screen, no text) and a round clock
    import numpy as _np
    from PIL import Image as _Im, ImageDraw as _Dr
    im = _Im.new("RGB", (512, 320), (4, 20, 14)); dr = _Dr.Draw(im)
    for gx in range(0, 512, 32): dr.line([(gx, 0), (gx, 320)], fill=(10, 60, 40))
    for gy in range(0, 320, 32): dr.line([(0, gy), (512, gy)], fill=(10, 60, 40))
    pts = []
    for x in range(0, 512, 2): u = (x - 90) / 40.0; pts.append((x, 190 - (110 * _np.exp(-u * u) * _np.cos(u * 3.0) if x > 60 else 0) - 5 * _np.sin(x * 0.2)))
    dr.line(pts, fill=(90, 255, 170), width=4); im.save("/tmp/kf_scope.png")
    sm = bpy.data.materials.new("scope"); sm.use_nodes = True; nt = sm.node_tree; b = nt.nodes["Principled BSDF"]; t = nt.nodes.new("ShaderNodeTexImage"); t.image = bpy.data.images.load("/tmp/kf_scope.png"); nt.links.new(t.outputs["Color"], b.inputs["Emission Color"]); b.inputs["Emission Strength"].default_value = 1.6; b.inputs["Base Color"].default_value = (0, 0, 0, 1)
    sc_o = box("scope_screen", (1.35, 3.48, 1.75), (1.0, 0.03, 0.62), sm); box("scope_frame", (1.35, 3.5, 1.75), (1.12, 0.04, 0.74), mat("scopefr", "#202226", 0.4))
    box("clock", (-0.6, 3.49, 2.55), (0.34, 0.03, 0.34), mat("clockface", "#f2f0e8", 0.5), rot=(0, 0, 0))
    for (xx, zz, w, h) in ((-1.5, 1.74, 0.5, 0.3), (-0.8, 1.72, 0.4, 0.26), (0.0, 1.76, 0.45, 0.34), (0.6, 2.25, 0.5, 0.3), (-1.2, 2.22, 0.6, 0.34)): box("carton", (xx, 3.3, zz), (w, 0.26, h), mat("carton", "#b79a6e", 0.8), bevel=0.01)
    box("stool_seat", (-2.9, 1.2, 0.62), (0.4, 0.4, 0.06), mat("stool", "#444b55", 0.5)); tube("stool_leg", (-2.9, 1.2, 0.0), (-2.9, 1.2, 0.6), 0.035, mat("stoolleg", "#9aa0a8", 0.3, 0.8), n=10)
    # window in the back wall left of the bench: daylight + the sky; frame
    box("lab_wall_left", (-6.0, 0, 1.6), (0.1, 12, 3.4), wall); box("lab_wall_right", (5.5, 0, 1.6), (0.1, 12, 3.4), wall); box("lab_ceiling", (0, 2.0, 3.35), (14, 12, 0.1), mat("labceil", "#e8e6df", 0.9))
    # bench: top, front panel, legs, shelf with the bullet rack
    box("bench_top", (0, BY, BZ - 0.03), (4.6, 0.9, 0.06), bm, bevel=0.01); box("bench_body", (0, BY - 0.02, 0.45), (4.5, 0.82, 0.84), wood, bevel=0.01)
    for o in ("bench_top", "bench_body"): bpy.data.objects[o]["near"] = -1
    box("lab_shelf", (-0.1, 3.3, 1.55), (3.4, 0.3, 0.05), wood); box("lab_shelf2", (-0.1, 3.3, 2.05), (3.4, 0.3, 0.05), wood)
    # the launcher: a pressure tank and a barrel that feeds the pipe
    box("tank", (-2.05, BY, BZ + 0.2), (0.8, 0.34, 0.34), mat("tankred", "#a52f26", 0.4, 0.2), bevel=0.06); tube("barrel", (-1.75, BY, PIPE_Z), (-1.4, BY, PIPE_Z), 0.11, steel, n=24)
    tube("valve", (-1.95, BY, BZ + 0.3), (-1.95, BY, BZ + 0.45), 0.025, steel, n=10); box("valve_knob", (-1.95, BY, BZ + 0.47), (0.12, 0.04, 0.04), mat("valveknob", "#2b6fb4", 0.4))
    # the test pipe: glossy blue acrylic (white read as if the bullet in front of it went through it), on three cradles, 3.3 m long
    glass = mat("acrylic", "#1463b8", 0.12, 0.0)
    p = tube("pipe", (PIPE_X0, BY, PIPE_Z), (PIPE_X1, BY, PIPE_Z), 0.09, glass, n=36)
    for xx in (-1.2, 0.1, 1.4): box("cradle", (xx, BY, BZ + 0.12), (0.08, 0.3, 0.24), dark, bevel=0.01)
    # ribbon: a chain of eight small plane segments hinged at a rod just in front of the pipe's open end
    box("ribbon_post", (PIPE_X1 + 0.3, BY + 0.2, BZ + 0.35), (0.03, 0.03, 0.7), steel); rod = tube("ribbon_rod", (PIPE_X1 + 0.3, BY - 0.02, PIPE_Z + 0.35), (PIPE_X1 + 0.3, BY + 0.2, PIPE_Z + 0.35), 0.012, steel, n=8)
    rm = mat("ribbon", "#e8412f", 0.6, 0.0); C.rib = []
    parent = None; seg = 0.085
    for i in range(8):
        e = bpy.data.objects.new(f"rib{i}", None); bpy.context.scene.collection.objects.link(e)
        if parent: e.parent = parent; e.location = (0, 0, -seg)
        else: e.location = (PIPE_X1 + 0.3, BY, PIPE_Z + 0.35)
        bmq = bmesh.new(); vs = [bmq.verts.new(v) for v in ((-0.0, -0.05, 0.0), (0.0, 0.05, 0.0), (0.0, 0.05, -seg), (0.0, -0.05, -seg))]; bmq.faces.new(vs)
        for q in bmq.faces: q.normal_update()
        me = bpy.data.meshes.new(f"ribm{i}"); bmq.to_mesh(me); bmq.free(); me.materials.append(rm); mo = bpy.data.objects.new(f"ribo{i}", me); bpy.context.scene.collection.objects.link(mo); mo.parent = e
        mo.active_material.use_backface_culling = False if mo.active_material else None
        C.rib.append(e); parent = e
    box("catch", (PIPE_X1 + 1.0, BY, BZ + 0.1), (0.5, 0.4, 0.2), mat("catchfoam", "#2b3a55", 0.9), bevel=0.02)
    # the catch box sits on its own little steel table beyond the bench end (it must not float)
    cx_ = PIPE_X1 + 1.0
    for sx_ in (-1, 1):
        for sy_ in (-1, 1): box(f"cstand_leg{sx_}{sy_}", (cx_ + sx_ * 0.3, BY + sy_ * 0.21, BZ / 2 - 0.01), (0.04, 0.04, BZ - 0.02), steel)
    box("cstand_top", (cx_, BY, BZ - 0.02), (0.7, 0.5, 0.04), steel, bevel=0.005); box("cstand_shelf", (cx_, BY, 0.28), (0.62, 0.42, 0.03), steel)
    # the four bullets: on the rack (front of the bench) until one is loaded; the shot one flies
    C.rack = {}; C.fly = {}
    for i, (kind, _) in enumerate(BULLETS):
        o = bullet_mesh(kind, "bul_" + kind); C.rack[kind] = o
        if kind != "flat2": o.location = (-0.35 + i * 0.3, BY - 0.27, BZ + 0.1 + 0.2); o.rotation_euler = (0, -math.pi / 2, 0)
        else: o.hide_render = True
    C.hero = bullet_mesh("long", "hero"); C.hero.location = (0.1, BY - 0.27, BZ + 0.1 + 0.2); C.hero.rotation_euler = (0, -math.pi / 2, 0)
    box("rack", (-0.35 + 1.5 * 0.3 - 0.15 + 0.15 - 0.15, BY - 0.27, BZ + 0.04), (1.3, 0.3, 0.08), wood, bevel=0.01)
    # the long bullet for the close-up on a little stand, the same mesh as the fourth one, shown big in shot LC
    # ceiling strip lights (visible) and fills
    em = mat("labstrip", "#fff8ea", 0.4, emit="#fff4e0", estr=10.0)
    for xx in (-2.4, 0.0, 2.4): box("lab_strip", (xx, 1.2, 3.28), (1.6, 0.18, 0.05), em)
    for xx, yy, en in ((-1.0, 0.5, 700), (1.5, 0.5, 600)):
        bpy.ops.object.light_add(type="AREA"); l = bpy.context.object; l.location = (xx, yy, 3.1); l.data.energy = en; l.data.size = 2.4; l.data.color = (1.0, 0.95, 0.88); l.visible_camera = False
    cam = JS.camera((0, -1.7, 1.3), (0, 2.5, 1.0), lens=32); C.cam = cam

def bullet_pos(kind, t):
    """position (or None when it rests on the rack / has landed) at story time t"""
    t0 = SHOT_T[kind]
    if t < t0: return None
    a = t - t0; x0 = PIPE_X0 + 0.15
    if a < FLY: return (x0 + (PIPE_X1 - x0 + 0.05) * (a / FLY), BY, PIPE_Z)
    b = a - FLY; vx = (PIPE_X1 - x0 + 0.05) / FLY
    x = PIPE_X1 + 0.05 + vx * 0.7 * b; z = PIPE_Z - 3.0 * b * b
    if z < BZ + 0.2: return None
    return (x, BY, z)

def ribbon_angle(t):
    """root angle (rad, positive = blown away from the pipe, +x): damped flutter after each bullet's puff"""
    tot = 0.0
    for kind, strength in BULLETS:
        a = t - SHOT_T[kind] - FLY
        if a > -0.04:
            a = max(a, 0.0); tot += strength * 1.35 * min(1.0, a / 0.05) * math.exp(-a / 0.22) * (0.7 + 0.3 * math.cos(a * 22.0))
    return min(tot, 1.45)

def pose(shot, t):
    C.hero.hide_render = shot != "LC"
    for kind, _ in BULLETS:
        p = bullet_pos(kind, t); o = C.rack[kind]
        if shot == "LC": o.hide_render = True; continue
        if p is None: o.hide_render = (t >= SHOT_T[kind]) or kind == "flat2"
        else: o.hide_render = False; o.location = p; o.rotation_euler = (0, 0, 0)
    th = ribbon_angle(t)
    for i, e in enumerate(C.rib): e.rotation_euler = (0, -th * (0.55 if i == 0 else 0.35) + 0.04 * math.sin(t * 9 + i), 0)
    cams = {"LA": ((0.0, -1.7, 1.3), (0.0, 2.5, 1.0), 26.0), "LB": ((1.0, 1.0, BZ + 0.55), (PIPE_X1 + 0.3, BY, PIPE_Z + 0.1), 42.0), "LC": ((0.55, 1.15, BZ + 0.5), (0.1, BY - 0.27, BZ + 0.42), 46.0), "LN": ((0.0, -0.8, 1.2), (0.0, 2.5, 1.2), 40.0)}[shot]
    c = C.cam; c.location = Vector(cams[0]); c.rotation_euler = (Vector(cams[1]) - c.location).to_track_quat("-Z", "Y").to_euler(); c.data.lens = cams[2]
    c.data.dof.use_dof = True; c.data.dof.aperture_fstop = 4.0; c.data.dof.focus_distance = (Vector(cams[1]) - c.location).length

def anchors_LA(): return {"feet": [[-1.55, 1.7, 0.0], [1.55, 1.7, 0.0]], "up": [0, 0, 1]}
def anchors_LN(): return {"feet": [[0.0, 0.7, 0.0]], "up": [0, 0, 1]}
SHOTS = {"LA": (build, pose, anchors_LA, True), "LB": (build, pose, None, False), "LC": (build, pose, None, False), "LN": (build, pose, anchors_LN, True)}
