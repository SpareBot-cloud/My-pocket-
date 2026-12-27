# Exterior of the frozen-lake truck Short: the hook (low-angle tracking beside the front-left tyre, then a low front view) and the
# overhead loop shot. The truck moves over a static lake; the camera follows it. Motion blur = several sub-frames averaged.
# usage: python icehook.py <outdir> <shot> <t0> [t1 ...]  |  <t0> <t1> step      shots: hookA, hookB, hook (A until 2.9 s then B), over
#        env PCT, SMP (per sub-frame), MB (sub-frames, default 4), REDO
import sys, os, math, json, random
import numpy as np
import bpy, bmesh
from mathutils import Vector, Matrix
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import jetscene as JS
JS.PH = os.path.expanduser(os.environ.get("ICE_PH", "~/.cache/ice_ph"))
import truck as TR, ice_state as S, shores as SH, spray as SP
from jet import mat, lin, box, tube, loft, finish, V

class Ctx: pass
C = Ctx()
CUT = 2.9      # hook A -> B

SKY = "kloofendal_48d_partly_cloudy_puresky"

def world(strength=1.0, sun_az=55.0, sun=2.2):
    """sunny winter day (Arghya's reel): a real blue sky with clouds as the light, plus a warm sun lamp for crisp shadows"""
    d = JS.world(SKY, strength=strength, sun_az=sun_az)
    JS.sun_light(d, energy=sun, angle=0.02, color=(1.0, 0.92, 0.8))

def alt_node(nt):
    """0 near the ground (the opening shot and the loop's last frame), 1 high above: what only the overhead should change"""
    v = nt.nodes.new("ShaderNodeValue"); v.outputs[0].default_value = 0.0; C.alts.append(v); return v.outputs[0]

def mixf(nt, k, a, b):
    m = nt.nodes.new("ShaderNodeMix"); nt.links.new(k, m.inputs[0])
    for i, v in ((2, a), (3, b)):
        if isinstance(v, (int, float)): m.inputs[i].default_value = v
        else: nt.links.new(v, m.inputs[i])
    return m.outputs[0]

def noise_at(nt, vec, scale, detail=4, rot=0.0, stretch=(1, 1, 1)):
    mp = nt.nodes.new("ShaderNodeMapping"); mp.inputs["Rotation"].default_value = (0, 0, rot); mp.inputs["Scale"].default_value = stretch; nt.links.new(vec, mp.inputs["Vector"])
    n = nt.nodes.new("ShaderNodeTexNoise"); n.inputs["Scale"].default_value = scale; n.inputs["Detail"].default_value = detail; nt.links.new(mp.outputs[0], n.inputs["Vector"]); return n

def span(nt, src, lo, hi, a=0.0, b=1.0):
    r = nt.nodes.new("ShaderNodeMapRange"); r.inputs["From Min"].default_value = lo; r.inputs["From Max"].default_value = hi; r.inputs["To Min"].default_value = a; r.inputs["To Max"].default_value = b; nt.links.new(src, r.inputs["Value"]); return r.outputs[0]

def lake_mat():
    m = bpy.data.materials.new("lake"); m.use_nodes = True; nt = m.node_tree; b = nt.nodes["Principled BSDF"]
    g = nt.nodes.new("ShaderNodeNewGeometry")
    n1 = nt.nodes.new("ShaderNodeTexNoise"); n1.inputs["Scale"].default_value = 0.22; n1.inputs["Detail"].default_value = 7; nt.links.new(g.outputs["Position"], n1.inputs["Vector"])
    ramp = nt.nodes.new("ShaderNodeValToRGB"); ramp.color_ramp.elements[0].position = 0.38; ramp.color_ramp.elements[0].color = lin("#3f7ca4"); ramp.color_ramp.elements[1].position = 0.66; ramp.color_ramp.elements[1].color = lin("#b4d2e4"); nt.links.new(n1.outputs["Fac"], ramp.inputs["Fac"])
    vo = nt.nodes.new("ShaderNodeTexVoronoi"); vo.feature = "DISTANCE_TO_EDGE"; vo.inputs["Scale"].default_value = 0.7; nt.links.new(g.outputs["Position"], vo.inputs["Vector"])
    vo2 = nt.nodes.new("ShaderNodeTexVoronoi"); vo2.feature = "DISTANCE_TO_EDGE"; vo2.inputs["Scale"].default_value = 3.0; nt.links.new(g.outputs["Position"], vo2.inputs["Vector"])
    l1 = nt.nodes.new("ShaderNodeMath"); l1.operation = "LESS_THAN"; nt.links.new(vo.outputs["Distance"], l1.inputs[0]); l1.inputs[1].default_value = 0.0035
    l2 = nt.nodes.new("ShaderNodeMath"); l2.operation = "LESS_THAN"; nt.links.new(vo2.outputs["Distance"], l2.inputs[0]); l2.inputs[1].default_value = 0.0022
    ls = nt.nodes.new("ShaderNodeMath"); ls.operation = "ADD"; nt.links.new(l1.outputs[0], ls.inputs[0]); nt.links.new(l2.outputs[0], ls.inputs[1])
    cc = nt.nodes.new("ShaderNodeMix"); cc.data_type = "RGBA"; nt.links.new(ls.outputs[0], cc.inputs[0]); cc.inputs[0].default_value = 0.0; nt.links.new(ramp.outputs[0], cc.inputs[6]); cc.inputs[7].default_value = lin("#c4dfee")
    # snow dust
    n2 = nt.nodes.new("ShaderNodeTexNoise"); n2.inputs["Scale"].default_value = 0.5; n2.inputs["Detail"].default_value = 9; nt.links.new(g.outputs["Position"], n2.inputs["Vector"])
    sn = nt.nodes.new("ShaderNodeMapRange"); sn.inputs["From Min"].default_value = 0.56; sn.inputs["From Max"].default_value = 0.66; nt.links.new(n2.outputs["Fac"], sn.inputs["Value"])
    k = alt_node(nt); pos = g.outputs["Position"]
    drift = nt.nodes.new("ShaderNodeMath"); drift.operation = "MULTIPLY"
    nt.links.new(span(nt, noise_at(nt, pos, 1.0, 6, math.radians(-38), (0.018, 0.16, 1)).outputs["Fac"], 0.50, 0.72), drift.inputs[0]); nt.links.new(span(nt, noise_at(nt, pos, 0.022, 3).outputs["Fac"], 0.40, 0.62, 0.1, 1.0), drift.inputs[1])
    snow = mixf(nt, k, sn.outputs[0], drift.outputs[0])
    deep = nt.nodes.new("ShaderNodeValToRGB"); e = deep.color_ramp.elements; e[0].position = 0.40; e[0].color = lin("#2d628a"); e[1].position = 0.64; e[1].color = lin("#86b4d0"); nt.links.new(noise_at(nt, pos, 0.035, 8).outputs["Fac"], deep.inputs["Fac"])
    far = nt.nodes.new("ShaderNodeMix"); far.data_type = "RGBA"; nt.links.new(k, far.inputs[0]); nt.links.new(cc.outputs[2], far.inputs[6]); nt.links.new(deep.outputs[0], far.inputs[7])
    # long pressure cracks, seen only from high up
    wob = noise_at(nt, pos, 0.11, 5); wv = nt.nodes.new("ShaderNodeVectorMath"); wv.operation = "MULTIPLY_ADD"; nt.links.new(wob.outputs["Color"], wv.inputs[0]); wv.inputs[1].default_value = (9, 9, 0); nt.links.new(pos, wv.inputs[2])
    pc = nt.nodes.new("ShaderNodeTexVoronoi"); pc.feature = "DISTANCE_TO_EDGE"; pc.inputs["Scale"].default_value = 0.032; nt.links.new(wv.outputs[0], pc.inputs["Vector"])
    pl = nt.nodes.new("ShaderNodeMath"); pl.operation = "MULTIPLY"; nt.links.new(span(nt, pc.outputs["Distance"], 0.003, 0.008, 0.7, 0.0), pl.inputs[0]); nt.links.new(k, pl.inputs[1])
    cr = nt.nodes.new("ShaderNodeMix"); cr.data_type = "RGBA"; nt.links.new(pl.outputs[0], cr.inputs[0]); nt.links.new(far.outputs[2], cr.inputs[6]); cr.inputs[7].default_value = lin("#e4f4fc")
    mx = nt.nodes.new("ShaderNodeMix"); mx.data_type = "RGBA"; nt.links.new(snow, mx.inputs[0]); nt.links.new(cr.outputs[2], mx.inputs[6]); mx.inputs[7].default_value = lin("#f3f7fb"); nt.links.new(mx.outputs[2], b.inputs["Base Color"])
    rr = nt.nodes.new("ShaderNodeMath"); rr.operation = "MULTIPLY_ADD"; nt.links.new(snow, rr.inputs[0]); rr.inputs[1].default_value = 0.7; nt.links.new(mixf(nt, k, 0.10, 0.28), rr.inputs[2]); nt.links.new(rr.outputs[0], b.inputs["Roughness"])
    bn = nt.nodes.new("ShaderNodeTexNoise"); bn.inputs["Scale"].default_value = 55; bn.inputs["Detail"].default_value = 9; nt.links.new(g.outputs["Position"], bn.inputs["Vector"])
    ba = nt.nodes.new("ShaderNodeMath"); ba.operation = "ADD"; nt.links.new(bn.outputs["Fac"], ba.inputs[0]); nt.links.new(ls.outputs[0], ba.inputs[1]); ba.inputs[1].default_value = 0.0
    bp = nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = 0.35; bp.inputs["Distance"].default_value = 0.01; nt.links.new(bn.outputs["Fac"], bp.inputs["Height"]); nt.links.new(bp.outputs["Normal"], b.inputs["Normal"])
    b.inputs["Coat Weight"].default_value = 0.8; nt.links.new(mixf(nt, k, 0.04, 0.30), b.inputs["Coat Roughness"]); b.inputs["Subsurface Weight"].default_value = 0.2; b.inputs["Subsurface Radius"].default_value = (0.3, 0.7, 1.0)
    # thin film of melt water on the ice: a very faint ripple that moves (animated normals), only in wet patches
    rp = nt.nodes.new("ShaderNodeTexNoise"); rp.noise_dimensions = "4D"; rp.inputs["Scale"].default_value = 3.2; rp.inputs["Detail"].default_value = 2; nt.links.new(pos, rp.inputs["Vector"]); C.anim_w.append(rp.inputs["W"])
    wet = span(nt, noise_at(nt, pos, 0.12, 3).outputs["Fac"], 0.52, 0.62)
    rb = nt.nodes.new("ShaderNodeBump"); rb.inputs["Distance"].default_value = 0.02; nt.links.new(rp.outputs["Fac"], rb.inputs["Height"]); nt.links.new(bp.outputs["Normal"], rb.inputs["Normal"])
    rs = nt.nodes.new("ShaderNodeMath"); rs.operation = "MULTIPLY"; rs.inputs[1].default_value = 0.22; nt.links.new(wet, rs.inputs[0]); nt.links.new(rs.outputs[0], rb.inputs["Strength"]); nt.links.new(rb.outputs["Normal"], b.inputs["Normal"])
    return m

def snow_mat():
    m = bpy.data.materials.new("snow"); m.use_nodes = True; nt = m.node_tree; b = nt.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = lin("#cbd8e4"); b.inputs["Roughness"].default_value = 0.85; b.inputs["Subsurface Weight"].default_value = 0.4; b.inputs["Subsurface Radius"].default_value = (0.5, 0.7, 1.0)
    g = nt.nodes.new("ShaderNodeNewGeometry"); n = nt.nodes.new("ShaderNodeTexNoise"); n.inputs["Scale"].default_value = 18; n.inputs["Detail"].default_value = 9; nt.links.new(g.outputs["Position"], n.inputs["Vector"])
    bp = nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = 0.3; bp.inputs["Distance"].default_value = 0.02; nt.links.new(n.outputs["Fac"], bp.inputs["Height"])
    k = alt_node(nt); pos = g.outputs["Position"]
    lump = nt.nodes.new("ShaderNodeBump"); lump.inputs["Distance"].default_value = 0.9; nt.links.new(noise_at(nt, pos, 0.55, 5).outputs["Fac"], lump.inputs["Height"]); nt.links.new(bp.outputs["Normal"], lump.inputs["Normal"]); nt.links.new(k, lump.inputs["Strength"]); nt.links.new(lump.outputs["Normal"], b.inputs["Normal"])
    tone = nt.nodes.new("ShaderNodeValToRGB"); e = tone.color_ramp.elements; e[0].position = 0.38; e[0].color = lin("#a9bfd4"); e[1].position = 0.62; e[1].color = lin("#dfe8f0"); nt.links.new(noise_at(nt, pos, 0.16, 7).outputs["Fac"], tone.inputs["Fac"])
    col = nt.nodes.new("ShaderNodeMix"); col.data_type = "RGBA"; nt.links.new(k, col.inputs[0]); col.inputs[6].default_value = lin("#cbd8e4"); nt.links.new(tone.outputs[0], col.inputs[7]); nt.links.new(col.outputs[2], b.inputs["Base Color"])
    # ragged edge: distance from the middle of either bank (y = +-11.5), jittered, fades the flat skirt away
    sp = nt.nodes.new("ShaderNodeSeparateXYZ"); nt.links.new(pos, sp.inputs[0])
    ay = nt.nodes.new("ShaderNodeMath"); ay.operation = "ABSOLUTE"; nt.links.new(sp.outputs["Y"], ay.inputs[0])
    dy = nt.nodes.new("ShaderNodeMath"); dy.operation = "SUBTRACT"; nt.links.new(ay.outputs[0], dy.inputs[0]); dy.inputs[1].default_value = 11.5
    ad = nt.nodes.new("ShaderNodeMath"); ad.operation = "ABSOLUTE"; nt.links.new(dy.outputs[0], ad.inputs[0])
    jd = nt.nodes.new("ShaderNodeMath"); jd.operation = "ADD"; nt.links.new(ad.outputs[0], jd.inputs[0]); nt.links.new(span(nt, noise_at(nt, pos, 0.42, 6).outputs["Fac"], 0.3, 0.7, -2.2, 2.2), jd.inputs[1])
    near = nt.nodes.new("ShaderNodeMath"); near.operation = "LESS_THAN"; nt.links.new(ay.outputs[0], near.inputs[0]); near.inputs[1].default_value = 16.0      # only the two road banks, not the shore hills
    cut = nt.nodes.new("ShaderNodeMath"); cut.operation = "MULTIPLY"; nt.links.new(span(nt, jd.outputs[0], 1.9, 3.3), cut.inputs[0]); nt.links.new(near.outputs[0], cut.inputs[1])
    cutk = nt.nodes.new("ShaderNodeMath"); cutk.operation = "MULTIPLY"; nt.links.new(cut.outputs[0], cutk.inputs[0]); nt.links.new(k, cutk.inputs[1])
    inv = nt.nodes.new("ShaderNodeMath"); inv.operation = "SUBTRACT"; inv.inputs[0].default_value = 1.0; nt.links.new(cutk.outputs[0], inv.inputs[1]); nt.links.new(inv.outputs[0], b.inputs["Alpha"])
    # weathering: grit the plough threw up along the two banks
    grit = nt.nodes.new("ShaderNodeMath"); grit.operation = "MULTIPLY"; nt.links.new(span(nt, ay.outputs[0], 8.6, 9.6), grit.inputs[0]); nt.links.new(span(nt, ay.outputs[0], 11.8, 10.2), grit.inputs[1])
    g2 = nt.nodes.new("ShaderNodeMath"); g2.operation = "MULTIPLY"; nt.links.new(grit.outputs[0], g2.inputs[0]); nt.links.new(span(nt, noise_at(nt, pos, 2.2, 8).outputs["Fac"], 0.45, 0.68, 0.0, 0.85), g2.inputs[1])
    dirt = nt.nodes.new("ShaderNodeMix"); dirt.data_type = "RGBA"; nt.links.new(g2.outputs[0], dirt.inputs[0]); nt.links.new(col.outputs[2], dirt.inputs[6]); dirt.inputs[7].default_value = lin("#8b8274"); nt.links.new(dirt.outputs[2], b.inputs["Base Color"])
    return m

def build_lake(extent=2600):
    """ice plane, plowed-road snow berms, orange road flags, far shore with spruce and lights"""
    C.alts, C.anim_w = [], []; ice = SH.hazed(lake_mat())
    JS.plane("lake", extent, extent, ice, loc=(0, 0, 0))
    rng = random.Random(9); sn = SH.hazed(snow_mat())
    # snow berms either side of the plowed road: long ridges with real lumps where the camera passes, coarse beyond
    for side in (-1, 1):
        for x0, x1, nx, ny, amp in ((-120.0, 200.0, 800, 28, 1.0), (-420.0, -120.0, 60, 9, 0.0), (200.0, 620.0, 90, 9, 0.0)):
            def hfn(X, Y, side=side, amp=amp):
                v = (Y - side * 11.5) / 7.0
                ridge = np.exp(-(v * 7) ** 2) * (0.7 + 0.5 * np.sin((X + 80) * 0.081 + side) * np.sin((X + 80) * 0.0183 + 2 * side))
                lumps = (SH.vnoise(X / 2.3, Y / 2.3, 5 + side) - 0.5) * 0.55 + (SH.vnoise(X / 0.7, Y / 0.7, 8 + side) - 0.5) * 0.2
                return 0.55 * ridge + amp * lumps * np.clip(ridge * 2.5, 0, 1)
            SH.terrain("berm", x0, x1, side * 11.5 - 3.5, side * 11.5 + 3.5, nx, ny, hfn, sn)
    # road flags: leaning pole + faded orange reflective flag every 60 m on the left berm
    fm = mat("flag", "#e2621a", 0.6, 0.0, emit="#ff5a00", estr=0.45); pm = mat("pole", "#3a3028", 0.7)
    bm = bmesh.new(); bf = bmesh.new()
    for k in range(0, 13):
        x = -240 + k * 60.0
        T_ = Matrix.Translation((x, 9.2, 0)) @ Matrix.Rotation(rng.uniform(-0.07, 0.07), 4, "X") @ Matrix.Rotation(rng.uniform(-0.07, 0.07), 4, "Y")
        bmesh.ops.create_cone(bm, cap_ends=True, segments=6, radius1=0.025, radius2=0.025, depth=2.2, matrix=T_ @ Matrix.Translation((0, 0, 1.1)))
        bmesh.ops.create_cube(bf, size=1.0, matrix=T_ @ Matrix.Translation((0, 0.0, 1.9)) @ Matrix.Rotation(rng.uniform(-0.5, 0.5), 4, "Z") @ Matrix.Diagonal((0.02, 0.5 * rng.uniform(0.75, 1.0), 0.34, 1.0)))
    for bb, mm, nm in ((bm, pm, "poles"), (bf, fm, "flags")):
        me = bpy.data.meshes.new(nm); bb.to_mesh(me); bb.free(); me.materials.append(mm); bpy.context.scene.collection.objects.link(bpy.data.objects.new(nm, me))
    SH.drifts(-60.0, 150.0); SH.clods(-60.0, 150.0)
    # all four shores (the truck drives about 420 m along x): displaced banks, alpha-cut firs, grass and rocks, hills with forest behind
    lib = SH.card_library()
    firs = [c for c in lib if c["kind"] == "fir_tree_01"]
    ridge = lambda X: 26 * np.maximum(0.0, 0.62 + 0.3 * np.sin(X * 0.0211) + 0.15 * np.sin(X * 0.0557 + 2))
    for k, sd in enumerate((-1, 1)):
        SH.shore(lib, "x", -420.0, 620.0, sd * 92.0, sd, 11 + k, per_m=0.9, tall=(9.0, 21.0), near=(-120.0, 200.0), depth=70.0, height=3.0)
        hill = lambda X, Y, sd=sd: ridge(X) * np.maximum(0.0, 1 - np.abs(Y - sd * 260) / 90) - 0.2
        SH.terrain("hill", -520, 720, sd * 260 - 90, sd * 260 + 90, 200, 14, hill, sn)
        def on_hill(sd=sd, hill=hill):
            x, y = rng.uniform(-500, 700), sd * rng.uniform(180, 275)
            return (x, y), float(hill(x, y))
        SH.plant(lib, rng, 1300, firs, on_hill, (8.0, 18.0), 0.1, (1.0, 1.3), 0.0)
    for k, (x, sd) in enumerate(((520.0, 1), (-300.0, -1))):
        SH.shore(lib, "y", -200.0, 200.0, x, sd, 21 + k, per_m=1.1, tall=(10.0, 22.0), depth=80.0, height=11.0)

def flurries(n=110, seed=4):
    rng = random.Random(seed); m = mat("flake", "#ffffff", 0.9, 0.0, emit="#e8f4ff", estr=0.5); fl = []   # wind-blown snow near the ice
    for i in range(n):
        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2, radius=1.0); o = bpy.context.object; o.data.materials.append(m); s = rng.uniform(0.006, 0.018); o.scale = (s, s, s)
        fl.append(dict(o=o, p=(rng.uniform(-14, 10), rng.uniform(-6, 6), rng.uniform(0.0, 1.4)), ph=rng.random() * 6.28, fall=rng.uniform(0.3, 1.1)))
    return fl

def build():
    C.sc = sc = JS.setup(int(os.environ.get("PCT", "100")), int(os.environ.get("SMP", "10"))); sc.cycles.transparent_max_bounces = 24; sc.cycles.volume_max_steps = 64; sc.render.use_persistent_data = True
    world(1.0); C.T = TR.build("a"); build_lake()
    C.fl = flurries(); C.cam = JS.camera((0, 0, 1), (1, 0, 1), lens=30, fstop=2.8)
    C.spray = SP.Puffs("spray", 90, "#dfeaf6"); C.smoke = SP.Puffs("smoke", 40, "#8d949d")

STACKS = ((-3.36, 1.14, 3.9), (-3.36, -1.14, 3.9))
REAR = ((-6.3, 1.0), (-6.3, -1.0), (-5.0, 1.05), (-5.0, -1.05))

def plume(t, shot):
    """snow spray off the rear wheels + exhaust vapour; t is on the opening's clock (negative before the loop point)"""
    v_end = S.mph(S.W["end"]) * 0.447
    if shot == "window":
        C.smoke.show(SP.exhaust(t, STACKS, lambda tb: 0.0, wind=0.25), C.cam.location); return
    if shot == "over":
        lt = S.W["end"] + 0.4; at = lambda tb: S.xt(tb + lt) - S.xt(lt); v = S.mph(t + lt) * 0.447
    else:
        at = lambda tb: S.xt(tb) if tb >= 0 else tb * v_end; v = S.mph(t) * 0.447
    C.spray.show(SP.wheel_spray(t, at, v, REAR, lambda x: 0.0), C.cam.location); C.smoke.show(SP.exhaust(t, STACKS, at), C.cam.location)

def tpose(t, back=0.0):
    x = S.xt(t) - back; C.T.root.location = (x, 0, 0); C.T.root.rotation_euler = (0, 0, 0)
    for a in C.T.front + C.T.drive + C.T.trail: a.location.z = TR.R_TIRE + 0.004 * math.sin(t * 61 + a.location.x) + 0.003 * math.sin(t * 97)   # tyre buzz over rough ice
    TR.spin(C.T, x / TR.R_TIRE); return x

WIN = ((-1.70, -2.86), (2.08, 2.74), 1.25)     # driver's window: x front/back, z sill/top, y of the glass

def open_window():
    """driver's glass rolled down for the window shot: dim cab behind the opening, chrome frame; Remotion draws the driver inside"""
    m = bpy.data.materials.new("cabinside"); m.use_nodes = True; nt = m.node_tree; b = nt.nodes["Principled BSDF"]
    tc = nt.nodes.new("ShaderNodeTexCoord"); sep = nt.nodes.new("ShaderNodeSeparateXYZ"); nt.links.new(tc.outputs["Generated"], sep.inputs[0])
    ramp = nt.nodes.new("ShaderNodeValToRGB"); ramp.color_ramp.elements[0].color = lin("#3a2414"); ramp.color_ramp.elements[1].color = lin("#0c0a0a"); nt.links.new(sep.outputs["Z"], ramp.inputs["Fac"])
    b.inputs["Base Color"].default_value = (0, 0, 0, 1); b.inputs["Roughness"].default_value = 1.0; nt.links.new(ramp.outputs[0], b.inputs["Emission Color"]); b.inputs["Emission Strength"].default_value = 1.0
    for o in C.T.parts:
        if o.location.y > 0 and o.name.startswith("dglass"): o.data.materials[0] = m
        if o.location.y > 0 and o.name.startswith("pillar"): o.hide_render = True
    (xf, xb), (za, zb), y = WIN; ch = TR.chrome()
    for a, c in (((xf, za), (xb, za)), ((xb, za), (xb, zb)), ((xb, zb), (xf, zb)), ((xf, zb), (xf, za))): tube("wframe", (a[0], y + 0.015, a[1]), (c[0], y + 0.015, c[1]), 0.022, ch, n=10).parent = C.T.root

def cam_pose(shot, t, x):
    if shot in ("hookA",) or (shot == "hook" and t < CUT):
        u = S.ss(0, CUT, t); loc = (x + 2.4 - 0.5 * u, 1.9 + 0.1 * u, 0.30 + 0.05 * u + 0.02 * math.sin(t * 7)); tgt = (x + 0.25, 0.9, 0.72 + 0.05 * u); lens = 30; fs = 3.2; foc = (Vector(tgt) - Vector(loc)).length * 0.95
    elif shot in ("hookB",) or shot == "hook":
        u = S.ss(CUT, 5.65, t); loc = (x + 6.0 - 1.0 * u, 2.0 - 1.7 * u, 0.50 + 0.30 * u); tgt = (x + 0.9, 0.0, 1.45); lens = 32; fs = 3.5; foc = (Vector(tgt) - Vector(loc)).length * 0.9
    elif shot == "window":
        loc = (x - 1.05, 5.05, 2.05); tgt = (x - 2.22, 1.24, 1.86); lens = 70; fs = 1.4; foc = (Vector(tgt) - Vector(loc)).length
    elif shot == "over":
        k = S.ss(S.W["loop"], S.W["end"] + 0.4, t); h = 95 * (1 - k) ** 1.6 + 0.30
        loc = (x - 4.0 * (1 - k) + 22 * (1 - k) ** 2 + 2.4 * k * k, 4.0 * (1 - k) + 1.9 * k + 6 * (1 - k) ** 2, h)   # ends on the opening frame (loop)
        tgt = (x + 12 * (1 - k) + 0.25 * k - 14 * k * (1 - k), 0.5 * (1 - k) + 0.9 * k, 0.72 * k); lens = 30 + 14 * (1 - k); fs = 4.0; foc = (Vector(tgt) - Vector(loc)).length
    else: raise SystemExit("shot?")
    for v in C.alts: v.outputs[0].default_value = min(1.0, max(0.0, (loc[2] - 1.0) / 22.0)) if shot == "over" else 0.0
    C.sc.view_settings.exposure = -0.8 * min(1.0, loc[2] / 12.0) if shot == "over" else 0.0   # looking down on bright ice clips; ease back for the loop
    c = C.cam; c.location = Vector(loc); c.rotation_euler = (Vector(tgt) - c.location).to_track_quat("-Z", "Y").to_euler(); c.data.lens = lens
    c.data.dof.use_dof = True; c.data.dof.aperture_fstop = fs; c.data.dof.focus_distance = max(0.3, foc)

def flakes(t, x, shot):
    for f in C.fl:
        px, py, pz = f["p"]; z = (pz - (t * f["fall"])) % 1.4; xx = x + px + 1.5 * math.sin(t * 0.8 + f["ph"]) - (t * 0.0); f["o"].location = (xx - 4.0 * 0, py + 0.4 * math.sin(t * 1.3 + f["ph"]), z)

import time
def main():
    T0 = time.time(); out, shot = sys.argv[1], sys.argv[2]; args = sys.argv[3:]; os.makedirs(out, exist_ok=True); build(); print("BUILD", round(time.time() - T0, 1), "s", flush=True)
    if args and args[-1] == "step":
        t0, t1 = float(args[0]), float(args[1]); fps = float(os.environ.get("FPS", "15")); ts = [t0 + i / fps for i in range(int((t1 - t0) * fps) + 1)]
    else: ts = [float(a) for a in args]
    K = int(os.environ.get("MB", "4")); sc = C.sc; fps = 15.0
    if shot == "window":
        open_window(); C.T.root.location = (0, 0, 0)
        for t in ts:
            cam_pose(shot, t, 0.0); flakes(t, 0.0, shot); plume(t + 2.0, shot)
            for fl_ in C.fl: fl_["o"].hide_render = (fl_["o"].location - C.cam.location).length < 3.0
            f = os.path.join(out, "window.jpg"); sc.render.filepath = f; bpy.ops.render.render(write_still=True)   # one still; Remotion animates the push-in and the driver
            c = C.cam; bpy.context.view_layer.update(); json.dump({"M": [list(r) for r in c.matrix_world.inverted()], "f": c.data.lens / 36 * 720, "w": 720, "h": 1280}, open(f[:-4] + ".json", "w")); print("DONE", f, round(time.time() - T0, 1), "s", flush=True)
        return
    for t in ts:
        f = os.path.join(out, f"{shot}_{t:07.3f}.jpg")
        if os.path.exists(f) and not os.environ.get("REDO"): continue
        acc = None
        for k in range(K):
            tt = t + ((k + 0.5) / K - 0.5) * (0.5 / fps)      # 180 degree shutter
            # the overhead loop shot is rendered one truck-travel back (and on the opening's clock), so it lands exactly on frame one
            lt = S.W["end"] + 0.4 if shot == "over" else 0.0; back = S.xt(lt)
            x = tpose(tt, back); cam_pose(shot, tt, x); flakes(tt - lt, x, shot); plume(tt - lt, shot)
            for f_ in C.fl: f_["o"].hide_render = (f_["o"].location - C.cam.location).length < 1.6     # a flake against the lens reads as a smudge
            for w in C.anim_w: w.default_value = (tt - lt) * 0.8
            tmp = f + f".{k}.png"; sc.render.image_settings.file_format = "PNG"; sc.render.filepath = tmp; bpy.ops.render.render(write_still=True)
            from PIL import Image
            a = (np.asarray(Image.open(tmp).convert("RGB"), np.float32) / 255.0) ** 2.2; acc = a if acc is None else acc + a; os.remove(tmp)
        Image.fromarray((np.clip(acc / K, 0, 1) ** (1 / 2.2) * 255).astype(np.uint8)).save(f, quality=93)
        x = C.T.root.location.x; json.dump({"x": x}, open(f[:-4] + ".json", "w")); print("DONE", f, round(time.time() - T0, 1), "s", flush=True)

if __name__ == "__main__": main()
