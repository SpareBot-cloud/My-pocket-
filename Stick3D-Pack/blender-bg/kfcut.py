# The cutaway of the hill (shots C1 C2 C3): a lengthwise slice through the tunnel, held level (never roll it: the phone stays upright).
# The train runs left to right (+x) inside; compression pulses (bright discs) race ahead of its nose, dust is pushed along; at the exit the air bursts out.
import sys, os, math, random
import numpy as np
import bpy, bmesh
from mathutils import Vector, Matrix
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import jetscene as JS, jet as J, spray as SP
from jet import mat, lin, V, loft, box
import kfworld as W, kffx as FX, kftrain as KT
from kfworld import X_IN, X_OUT, R_T, Z_C, TUN_FLOOR
import kfscene as S, kfvillage as VL

PCT = int(os.environ.get("PCT", "75")); SMP = int(os.environ.get("SMP", "12"))
class Ctx: pass
C = Ctx()
def ss(a, b, x): x = min(1.0, max(0.0, (x - a) / (b - a))); return x * x * (3 - 2 * x)

TRAIN_V = 18.0                                  # the train in the diagram crawls (a real one runs 80 m/s) so a pulse clearly outruns it
PULSE_V = 175.0
def nose_x(t): return -72.0 + TRAIN_V * (t - 10.16)

def section(x0=-150.0, x1=190.0):
    """the cut face of the hill at y = 0: soil above and below the tunnel box, grass on top; the open tunnel between X_IN and X_OUT"""
    soil = JS.tex_mat("soilcut", "brown_mud_02", 5.0, tint="#c9a173", box_map=True, normal=1.0); strata(soil)
    lin_m = W.concrete("#b9b6ae", 2.2)
    bm = bmesh.new(); xs = list(np.arange(x0, x1 + 0.01, 2.0))
    top = lambda x: float(W.ground_h(x, 0.0)) if not (X_IN < x < X_OUT) else float(W.ground_h(x, 0.0))
    lo, hi = TUN_FLOOR - 0.7, Z_C + R_T + 0.7
    for a, b in zip(xs[:-1], xs[1:]):
        ta, tb = top(a), top(b); inside = (X_IN + 0.5) < 0.5 * (a + b) < (X_OUT - 0.5)
        def q(pa, pb, pc, pd, m=0):
            try: f = bm.faces.new([bm.verts.new(p) for p in (pa, pb, pc, pd)]); f.material_index = m
            except ValueError: pass
        if inside:
            q((a, 0, -220), (b, 0, -220), (b, 0, lo), (a, 0, lo)); q((a, 0, hi), (b, 0, hi), (b, 0, max(tb, hi + 0.5)), (a, 0, max(ta, hi + 0.5)))
        else:
            q((a, 0, -220), (b, 0, -220), (b, 0, tb), (a, 0, ta))
    me = bpy.data.meshes.new("section"); bm.to_mesh(me); bm.free(); me.materials.append(soil)
    for p in me.polygons: p.use_smooth = False
    ob = bpy.data.objects.new("section", me); bpy.context.scene.collection.objects.link(ob)
    # grass lip along the ground line, concrete lining ribbons above and below the tunnel
    gm = JS.tex_mat("grasscut", "grass_path_2", 2.0, tint="#c4ec8c", box_map=True)
    bg = bmesh.new()
    for a, b in zip(xs[:-1], xs[1:]):
        ta, tb = top(a), top(b)
        try: bg.faces.new([bg.verts.new(p) for p in ((a, -0.05, ta - 1.5), (b, -0.05, tb - 1.5), (b, -0.05, tb + 0.25), (a, -0.05, ta + 0.25))])
        except ValueError: pass
    mg = bpy.data.meshes.new("grasslip"); bg.to_mesh(mg); bg.free(); mg.materials.append(gm); og = bpy.data.objects.new("grasslip", mg); bpy.context.scene.collection.objects.link(og)
    box("cut_lining_top", (0.5 * (X_IN + X_OUT), 0, hi - 0.35), (X_OUT - X_IN, 0.01, 0.7), lin_m); box("cut_lining_bot", (0.5 * (X_IN + X_OUT), 0, lo + 0.2), (X_OUT - X_IN, 0.01, 0.5), lin_m)
    return ob

def strata(m):
    """horizontal, slightly wavy bands over the soil colour so the cut reads as layers of earth"""
    nt = m.node_tree; b = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED"); col = b.inputs["Base Color"].links[0].from_socket
    tc = nt.nodes.new("ShaderNodeTexCoord"); mp = nt.nodes.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (0.02, 0.02, 0.22); nt.links.new(tc.outputs["Object"], mp.inputs["Vector"])
    no = nt.nodes.new("ShaderNodeTexNoise"); no.inputs["Scale"].default_value = 1.0; no.inputs["Detail"].default_value = 3; nt.links.new(mp.outputs["Vector"], no.inputs["Vector"])
    rp = nt.nodes.new("ShaderNodeValToRGB"); el = rp.color_ramp.elements; el[0].position = 0.36; el[0].color = lin("#9a7a62"); el[1].position = 0.66; el[1].color = (2.6, 2.1, 1.6, 1)
    for pos, c in ((0.46, "#ffffff"), (0.54, "#b98a68")): e = el.new(pos); e.color = lin(c)
    nt.links.new(no.outputs["Fac"], rp.inputs["Fac"]); mx = nt.nodes.new("ShaderNodeMix"); mx.data_type = "RGBA"; mx.blend_type = "MULTIPLY"; mx.inputs[0].default_value = 1.0; nt.links.new(col, mx.inputs[6]); nt.links.new(rp.outputs["Color"], mx.inputs[7]); nt.links.new(mx.outputs[2], b.inputs["Base Color"])

def stones_and_trees(seed=8):
    r = random.Random(seed); rock = W.concrete("#8d8478", 1.4)
    bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=2, radius=1.0)
    for v in bm.verts: v.co *= 1.0 + r.uniform(-0.25, 0.25)
    me = bpy.data.meshes.new("stone"); bm.to_mesh(me); bm.free(); me.materials.append(rock)
    n = 0
    while n < 520:
        x, z = r.uniform(-150.0, 190.0), r.uniform(-70.0, 55.0)
        if z > float(W.ground_h(x, 0.0)) - 2.5 or (X_IN - 3 < x < X_OUT + 3 and TUN_FLOOR - 2.0 < z < Z_C + R_T + 2.0): continue
        o = bpy.data.objects.new("stone", me); bpy.context.scene.collection.objects.link(o); s = r.uniform(0.18, 0.75) ** 1.0; o.location = (x, 0.0, z); o.scale = (s * r.uniform(1.0, 1.8), 0.12, s * r.uniform(0.6, 1.0)); o.rotation_euler = (0, r.uniform(-0.5, 0.5), 0); n += 1
    lib = [c for c in VL.card_library() if c["kind"] in ("fir_tree_01", "pine_tree_01")]; x = -150.0
    while x < 190.0:                                                                    # trees along the top of the hill, just behind the cut
        x += r.uniform(1.4, 4.2)
        if X_IN - 2 < x < X_IN + 1 or X_OUT - 1 < x < X_OUT + 2 or x > X_OUT + 2 or x < X_IN - 2: continue
        y = r.uniform(0.5, 7.0); c = r.choice(lib); s = r.uniform(5.0, 10.0) / c["h"]
        o = bpy.data.objects.new("tc", c["mesh"]); bpy.context.scene.collection.objects.link(o); o.location = (x, y, float(W.ground_h(x, 0.0)) - 0.6); o.scale = (s, s, s); o.color = (r.uniform(0.8, 1.2), 0.08, 0, 1); o.visible_shadow = False

def shell():
    """the back half of the lined tube (y >= 0) seen from the open side, lamp strips along both haunches, the slab floor"""
    inner = W.concrete("#b9b6ae", 2.6)
    pts = [(0.0, TUN_FLOOR)] + [(R_T, TUN_FLOOR + (Z_C - TUN_FLOOR) * t / 4) for t in range(0, 5)] + [(R_T * math.cos(math.pi * t / 24), Z_C + R_T * math.sin(math.pi * t / 24)) for t in range(1, 13)]
    xs = np.arange(X_IN, X_OUT + 0.1, 10.0)
    rings = [[V((float(x), y, z)) for (y, z) in pts] for x in xs]
    loft("tube_back", rings, [inner], closed=False, crease=50.0, caps=(False, False))
    box("tube_floor", (0.5 * (X_IN + X_OUT), 2.6, TUN_FLOOR - 0.15), (X_OUT - X_IN, 5.2, 0.3), W.concrete("#9d9a93", 2.0))
    em = mat("tunlampc", "#ffd9a0", 1.0, emit="#ffc98a", estr=16.0)
    W.tube("lampL", (X_IN, R_T - 0.25, 5.2), (X_OUT, R_T - 0.25, 5.2), 0.09, em, n=8) if hasattr(W, "tube") else None

def pulse_rings(n=10):
    m = bpy.data.materials.new("pulse"); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); out = nt.nodes.new("ShaderNodeOutputMaterial")
    oi = nt.nodes.new("ShaderNodeObjectInfo"); sp = nt.nodes.new("ShaderNodeSeparateColor"); nt.links.new(oi.outputs["Color"], sp.inputs[0])
    em = nt.nodes.new("ShaderNodeEmission"); em.inputs["Color"].default_value = lin("#dff1ff"); em.inputs["Strength"].default_value = 6.0
    tr = nt.nodes.new("ShaderNodeBsdfTransparent"); ms = nt.nodes.new("ShaderNodeMixShader"); nt.links.new(sp.outputs[0], ms.inputs[0]); nt.links.new(tr.outputs[0], ms.inputs[1]); nt.links.new(em.outputs[0], ms.inputs[2]); nt.links.new(ms.outputs[0], out.inputs["Surface"])
    objs = []
    for i in range(n):
        bm = bmesh.new()
        for a in range(48):                                    # a thin glowing hoop (the compression front), elliptic like the tunnel, in the y-z plane
            a0, a1 = 2 * math.pi * a / 48, 2 * math.pi * (a + 1) / 48; r0, r1 = 1.0, 0.94
            vs = [bm.verts.new((0.5 * dx, math.cos(an) * r * 1.0, math.sin(an) * r)) for (an, r) in ((a0, r0), (a1, r0), (a1, r1), (a0, r1)) for dx in (-1,)]
            bm.faces.new(vs); vs2 = [bm.verts.new((0.5, math.cos(an) * r, math.sin(an) * r)) for (an, r) in ((a0, r0), (a1, r0), (a1, r1), (a0, r1))]; bm.faces.new(vs2)
        # a half disc at the back (y >= 0) as a faint veil
        c = bm.verts.new((0, 0, 0)); ring = [bm.verts.new((0, math.cos(math.pi * q / 24) * 0.94, math.sin(math.pi * q / 24 + 0.0) * 0.94)) for q in range(-12, 13)]
        me = bpy.data.meshes.new(f"pr{i}"); bm.to_mesh(me); bm.free(); me.materials.append(m)
        o = bpy.data.objects.new(f"pr{i}", me); bpy.context.scene.collection.objects.link(o); o.visible_shadow = False; o.visible_diffuse = False; o.hide_render = True; objs.append(o)
    return objs

def ring(o, x, al):
    o.hide_render = al <= 0 or x > X_OUT + 2.0 or x < X_IN
    o.location = (x, 0.0, Z_C + 0.9); o.scale = (0.5, R_T * 0.96, (Z_C + R_T - TUN_FLOOR) / 2 * 0.96); o.color = (al, al, al, 1)

def pulses(t, objs, t0, period=0.38, stop=1e9):
    """a ring leaves the nose every `period` s from t0 and runs up the tube at PULSE_V until it leaves the exit"""
    k = 0
    for o in objs: o.hide_render = True
    i = 0
    while True:
        tb = t0 + i * period
        if tb > t: break
        i += 1
        if tb > stop: break
        age = t - tb; x0 = nose_x(tb) + 1.0; x = x0 + PULSE_V * age
        if x > X_OUT + 6.0 or age > 2.6: continue
        if k >= len(objs): break
        o = objs[k]; k += 1; o.hide_render = False
        al = min(1.0, age * 8) * max(0.0, 1 - age / 2.0) * (0.9 if age < 0.2 else 0.55)
        o.location = (x, 0.0, Z_C + 0.9); o.scale = (0.12, R_T * 0.96, (Z_C + R_T - TUN_FLOOR) / 2 * 0.96); o.color = (al, al, al, 1)

def build(PCT_=None):
    sc = JS.setup(PCT, SMP, 1080, 1920); JS.PH = os.path.expanduser("~/.cache/king_ph"); C.sc = sc
    sc.view_settings.view_transform = "AgX"; sc.view_settings.look = "AgX - Medium High Contrast"; sc.cycles.transparent_max_bounces = 64
    d = JS.world("kloofendal_48d_partly_cloudy_puresky", strength=0.9, sun_az=-40.0)
    sun = JS.sun_light(d, energy=3.0, angle=0.05, color=(1.0, 0.95, 0.88))
    # the key light comes through the open side (from -y, above) so the back wall of the tube is lit
    sun.rotation_euler = Vector((0.15, -0.55, 0.62)).to_track_quat("Z", "Y").to_euler(); sun.data.energy = 3.6
    section(); shell(); stones_and_trees()
    C.rings = pulse_rings(); C.dust = SP.Puffs("cdust", 160, "#a58e6a"); C.mist = SP.Puffs("cmist", 60, "#cfe4f5")
    C.train = KT.shinkansen("blunt", 3, name="trC"); KT.place(C.train, nose_x(10.16), 2.15, 0.0, 0.0)
    cam = JS.camera((0, -80, 4), (0, 0, 4), lens=28); C.cam = cam
    # a few soft fill lights inside the tube so the train and back wall read
    for xx in (-40.0, 20.0, 80.0):
        bpy.ops.object.light_add(type="AREA"); l = bpy.context.object; l.location = (xx, 0.4, 6.6); l.data.energy = 5000; l.data.size = 14; l.data.color = (1.0, 0.88, 0.7); l.visible_camera = False
        l.rotation_euler = Vector((0.0, 1.0, -0.35)).to_track_quat("-Z", "Y").to_euler()

def camera(cx, span_x, lens=28):
    """level camera looking into the cut; span_x metres of tunnel fill the frame WIDTH, the tube sits a little above the middle (captions go under it)"""
    D = span_x / (36.0 / lens); zc = 3.65 - 0.07 * span_x * 1920 / 1080
    loc = Vector((cx, -D, zc)); tgt = Vector((cx, 0.0, zc)); C.cam.location = loc; C.cam.rotation_euler = (tgt - loc).to_track_quat("-Z", "Y").to_euler(); C.cam.data.lens = lens
    C.cam.data.dof.use_dof = False; return loc

# ---------- shots
BURST_T = {"C1": 11.34, "C3": 15.93}
def pose_C1(shot, t):
    # three beats: the train's nose and the pulse leaving it (10.16-11.0), the far exit as the pulse arrives and the air bursts out (11.0-12.3),
    # then a pull-back to the whole tube: the burst is out at the far end and the train is still far down the tube (12.3-13.04)
    if t < 11.0: loc = camera(nose_x(t) + 3.0, 30.0)
    elif t < 12.3: loc = camera(X_OUT - 3.0, 36.0)
    else:
        k = ss(12.3, 13.0, t); loc = camera(L(X_OUT - 3.0, X_OUT - 24.0, k), L(36.0, 80.0, k))
    KT.place(C.train, nose_x(t), 2.15, 0.0, 0.0)
    for o in C.rings: o.hide_render = True
    if t < 11.0:
        for i, tb in enumerate((10.3, 10.55, 10.8)): ring(C.rings[i], nose_x(t) + 1.0 + 30.0 * (t - tb), 0.9 if t >= tb else 0.0)
    else: ring(C.rings[0], X_OUT - 50.0 * (BURST_T["C1"] - t), 0.9 if t < BURST_T["C1"] + 0.1 else 0.0)
    tb = BURST_T["C1"]; C.dust.show(FX.burst_parts(t, tb, (X_OUT + 1.0, 0.0, 3.6), aim=(1.0, 0.0, 0.2), n=150, life=2.4, speed=55.0, size0=3.0, size1=17.0, seed=3, alpha=1.0, spread=0.5, lift=1.0), loc); C.mist.show([], loc)
    return loc
def pose_C2(shot, t):
    nx = nose_x(t) + 0.0; loc = camera(nx + 6.0, 28.0)
    KT.place(C.train, nx, 2.15, 0.0, 0.0); pulses(t, C.rings, 12.9, 0.34)
    # dust shoved ahead of the nose: born around the nose, carried forward faster than the train
    def make(tb, a, r):
        x = nose_x(tb) + 1.0 + r.uniform(0.0, 3.0) + (TRAIN_V * 2.4) * a; y = r.uniform(-3.8, 3.8); z = Z_C + 0.8 + r.uniform(-3.3, 3.5)
        return ((x, y, z), 1.2 + 1.6 * a + r.random(), 0.5 * min(1.0, a * 8) * max(0.0, 1 - a / 0.9), r.uniform(0, 6.28))
    C.dust.show(SP.stream(t, 70, 0.9, 7, make), loc); C.mist.show([], loc)
    return loc
def pose_C3(shot, t):
    loc = camera(X_OUT - 3.0, 36.0)
    KT.place(C.train, nose_x(t), 2.15, 0.0, 0.0)           # still far down the tube
    pulses(t, C.rings, 15.4, 1.0, stop=15.41)
    tb = BURST_T["C3"]; C.dust.show(FX.burst_parts(t, tb, (X_OUT + 1.0, 0.0, 3.6), aim=(1.0, 0.0, 0.18), n=150, life=2.2, speed=60.0, size0=3.0, size1=19.0, seed=5, alpha=1.0, spread=0.5, lift=1.0), loc)
    return loc
def L(a, b, k): return a + (b - a) * k

SHOTS = {"C1": (build, pose_C1, None, False), "C2": (build, pose_C2, None, False), "C3": (build, pose_C3, None, False)}
