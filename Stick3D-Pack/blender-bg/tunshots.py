# Animated Blender shots of the night tunnel-signals Short (plan: 02-videos/tunnel/PLAN.md). Every frame is a pure function of voice time t.
# Layout (s = metres from the portal along the line): portal 0, junction crossover 16-52, semaphores at 62, signal cabin 68, curve 70-197 with a concrete wall on its inside, crews behind
# barriers at 12-60. Trains run INBOUND (decreasing s) into the tunnel.
# usage: python tunshots.py <ABS outdir> <shot> t | t0 t1 step     env PCT SMP
import os, sys, math, random, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
import bpy
from mathutils import Vector, Matrix
import jetscene as JS, jet as J, kfworld as KW, tunworld as W, tunprops as PR, tuntrain as TT, tunpeople as PP, kfvillage as KV
from jet import V, mat, box, tube
JS.PH = os.path.expanduser(os.environ.get("TUN_PH", "~/.cache/tun_ph"))
class C: pass
KV.CARDS = os.path.expanduser('~/.cache/tun_gen/trees'); KV.TREE_LIGHT = float(os.environ.get('TL', '0.05')); KV.HAZE = 0.18
smooth = lambda v: (lambda t: t * t * (3 - 2 * t))(min(1.0, max(0.0, v)))
def ease(t, a, b): return smooth((t - a) / (b - a))
def lerp(a, b, k): return a + (b - a) * k
HERO_RED, RIVAL_RED = "#1d56c4", "#c01f19"                 # our train blue, the rival's red
GROUND = BED = W.BED
def gp(s, off): p, a = PR.at(s, off); return V((p.x, p.y, GROUND))
def cam_at(loc, tgt, lens=35.0, fst=None, roll=0.0):
    """loc, tgt = (s, off, z): line coordinates"""
    l = PR.at(loc[0], loc[1], loc[2])[0]; g = PR.at(tgt[0], tgt[1], tgt[2])[0]; c = C.cam; c.location = l; c.rotation_euler = (g - l).to_track_quat("-Z", "Y").to_euler(); c.data.lens = lens
    if fst: c.data.dof.use_dof = True; c.data.dof.aperture_fstop = fst; c.data.dof.focus_distance = (g - l).length
    else: c.data.dof.use_dof = False
def start():
    C.sc = JS.setup(int(os.environ.get("PCT", "35")), int(os.environ.get("SMP", "14")), 1080, 1920); C.sc.render.use_persistent_data = True; C.sc.cycles.max_bounces = 8
    C.sc.view_settings.view_transform = "AgX"; C.sc.view_settings.look = "AgX - Medium High Contrast"; C.sc.view_settings.exposure = float(os.environ.get("EXPO", "0.7"))
    JS.world("moonless_golf", strength=float(os.environ.get("WS", "0.55")), rot=0.0)
    JS.sun_light(Vector((0.35, -0.45, 0.8)).normalized(), energy=float(os.environ.get("MOON", "2.4")), angle=0.6, color=(0.55, 0.68, 1.0))     # the moon, cold and low
    C.cam = JS.camera((0, 0, 3), (-10, 0, 3), lens=35)
def world(extra=True):
    W.terrain(); W.portal(); W.ballast_bed(0, 330); W.floor_strip(0, 330)
    for off in (W.HERO, W.RIVAL): W.track(lambda s, o=off: o, 0.0, 330.0, f"trk{off}")
    PR.crossover(); W.gantry(8.0); W.catenary(0, 330)
    C.sH = PR.semaphore(0, 0, "semaH", face=-1.0); C.sR = PR.semaphore(0, 0, "semaR", face=1.0)               # lamps face out along the line toward the oncoming trains (turn = pi); arms reach over the line
    PR.put(C.sH.root, 62.0, W.HERO + 3.35, GROUND, turn=math.pi); PR.put(C.sR.root, 62.0, W.RIVAL - 3.35, GROUND, turn=math.pi)
    PR.set_sema(C.sH, 0.0); PR.set_sema(C.sR, 0.0)
    C.cabin = PR.cabin(70.0, W.HERO + 9.5); PR.barrier(12, 62, W.HERO + 6.6, "barH"); PR.barrier(12, 62, W.RIVAL - 6.6, "barR")
    C.floods = [PR.floodlight(L(52.0, W.HERO + 10.8, W.BED), L(44.0, W.HERO + 8.2, 1.2), 800, "floodH"), PR.floodlight(L(52.0, W.RIVAL - 10.8, W.BED), L(42.0, W.RIVAL - 8.2, 1.2), 800, "floodR")]
    for nm, a, b in (("floodH", L(52.0, W.HERO + 10.8, W.BED), L(44.0, W.HERO + 8.2, 1.2)), ("floodR", L(52.0, W.RIVAL - 10.8, W.BED), L(42.0, W.RIVAL - 8.2, 1.2))):
        p0 = a + V((0, 0, 2.95)); d = b - p0; beam("beam" + nm, None, p0, d, d.length * 1.15, 2.2, gain=0.09, color=(1.0, 0.92, 0.78), r0=0.25)    # fake light beam out of each floodlight
def L(s, off, z=0.0): return PR.at(s, off, z)[0]
def person(i, s, off, h=1.75, glow=0.45, anim=False, sink=0.0, z=None):
    o = PP.card(i, h=h, glow=glow, anim=anim); p = L(s, off, (W.BED if z is None else z) - sink); o["loc"] = tuple(p); return o
def face_people():
    for o, im, i, anim in PP.CARDS:
        if not o.get("fixed"): PP.face(o, V(o["loc"]) if o.get("vis", 1) else V((0, 0, -999.0)), C.cam.location)
def fill(loc, tgt, energy, size=3.0, color=(1.0, 0.86, 0.68), name="fill"):
    ld = bpy.data.lights.new(name, "AREA"); ld.energy = energy; ld.size = size; ld.color = color; o = bpy.data.objects.new(name, ld); bpy.context.scene.collection.objects.link(o); o.location = loc
    o.rotation_euler = (V(tgt) - V(loc)).to_track_quat("-Z", "Y").to_euler(); o.visible_camera = False; return o
def smoothstep_keys(keys, t):
    """keys = [(t, value tuple), ...]; ease between neighbours"""
    if t <= keys[0][0]: return keys[0][1]
    for (ta, a), (tb, b) in zip(keys, keys[1:]):
        if t <= tb: k = smooth((t - ta) / (tb - ta)); return tuple(lerp(x, y, k) for x, y in zip(a, b))
    return keys[-1][1]

# ---------------------------------------------------------------- trains: the classic electric loco + coaches, running on the line (inbound = toward the portal = s falling)
NOSE, GAP = 7.6, 0.6
def beam(name, parent, p0, d, length, r1, gain=0.22, color=(1.0, 0.9, 0.72), r0=0.12):
    """a fake light beam (no volumetric fog): an open cone of transparent emission from p0 along direction d (parent-local), bright at the lamp, fading to the far end and to the sides; invisible to shadows, bounces and reflections"""
    d = Vector(d).normalized(); me = bpy.data.meshes.new(name); n, m = 28, 10; vs, fs = [], []
    for j in range(m + 1):
        k = j / m; r = r0 + (r1 - r0) * k
        for i in range(n): a = 2 * math.pi * i / n; vs.append((k * length, r * math.cos(a), r * math.sin(a)))
    for j in range(m):
        for i in range(n): fs.append((j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i))
    me.from_pydata(vs, [], fs); me.update(); o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o)
    for a in ("visible_shadow", "visible_glossy", "visible_diffuse", "visible_transmission", "visible_volume_scatter"): setattr(o, a, False)
    mm = bpy.data.materials.new(name); mm.use_nodes = True; nt = mm.node_tree; nt.nodes.clear(); N = nt.nodes.new; Lk = nt.links.new
    tc = N("ShaderNodeTexCoord"); sp = N("ShaderNodeSeparateXYZ"); Lk(tc.outputs["Object"], sp.inputs[0])
    t = N("ShaderNodeMath"); t.operation = "DIVIDE"; t.use_clamp = True; Lk(sp.outputs["X"], t.inputs[0]); t.inputs[1].default_value = length
    inv = N("ShaderNodeMath"); inv.operation = "SUBTRACT"; inv.inputs[0].default_value = 1.0; Lk(t.outputs[0], inv.inputs[1])
    ax = N("ShaderNodeMath"); ax.operation = "POWER"; Lk(inv.outputs[0], ax.inputs[0]); ax.inputs[1].default_value = 1.8
    lw = N("ShaderNodeLayerWeight"); lw.inputs["Blend"].default_value = 0.5; fc = N("ShaderNodeMath"); fc.operation = "SUBTRACT"; fc.inputs[0].default_value = 1.0; Lk(lw.outputs["Facing"], fc.inputs[1])
    sd = N("ShaderNodeMath"); sd.operation = "POWER"; Lk(fc.outputs[0], sd.inputs[0]); sd.inputs[1].default_value = 1.4
    f = N("ShaderNodeMath"); f.operation = "MULTIPLY"; f.use_clamp = True; Lk(ax.outputs[0], f.inputs[0]); Lk(sd.outputs[0], f.inputs[1])
    g = N("ShaderNodeMath"); g.operation = "MULTIPLY"; g.use_clamp = True; Lk(f.outputs[0], g.inputs[0]); g.inputs[1].default_value = gain
    tr = N("ShaderNodeBsdfTransparent"); em = N("ShaderNodeEmission"); em.inputs["Color"].default_value = (*color, 1.0); em.inputs["Strength"].default_value = 1.0
    mx = N("ShaderNodeMixShader"); Lk(g.outputs[0], mx.inputs[0]); Lk(tr.outputs[0], mx.inputs[1]); Lk(em.outputs[0], mx.inputs[2]); out = N("ShaderNodeOutputMaterial"); Lk(mx.outputs[0], out.inputs[0]); me.materials.append(mm)
    q = Vector((1.0, 0.0, 0.0)).rotation_difference(d); o.parent = parent; o.matrix_parent_inverse = Matrix.Identity(4); o.location = Vector(p0); o.rotation_euler = q.to_euler(); return o
def train(color, kind, ncoach=2, tag="", lamps=True):
    v = TT.loco(color, tag + kind, raised=True); cars = [(v, NOSE)]; pos = NOSE + 7.6 + GAP
    for k in range(ncoach):
        c = TT.coach(color, tag + kind + str(k)); cars.append((c, pos + 10.7)); pos += 21.4 + GAP
    if lamps:
        sp = bpy.data.lights.new("head" + tag + kind, "SPOT"); sp.energy = 6000; sp.spot_size = math.radians(34); sp.spot_blend = 0.6; sp.color = (1.0, 0.92, 0.78); sp.shadow_soft_size = 0.25
        so = bpy.data.objects.new("head" + tag + kind, sp); bpy.context.scene.collection.objects.link(so); so.parent = v.root; so.location = (NOSE + 0.2, 0, 2.2); so.rotation_euler = (0, math.radians(-86), 0)
        TT.headlights(v, True, 40.0)
        rl = bpy.data.lights.new("rim" + tag + kind, "SPOT"); rl.energy = 2600; rl.spot_size = math.radians(52); rl.spot_blend = 0.8; rl.color = (0.66, 0.78, 1.0); rl.shadow_soft_size = 0.6
        ro = bpy.data.objects.new("rim" + tag + kind, rl); bpy.context.scene.collection.objects.link(ro); ro.parent = v.root; ro.location = (-5.0, 0.0, 7.5); ro.rotation_euler = (0, math.radians(-122), 0)      # cool rim light from behind and above: lights the roof and nose edges against the dark rock
        for (sx, sy), l in v.lamps.items():
            if sx > 0 and sy != 0: beam("beam" + tag + kind + str(sy), v.root, (7.2, sy * 0.95, 1.55), (1.0, -sy * 0.03, -0.02), 34.0, 2.1, gain=0.075)
    return cars
def train_at(cars, s_front, off, z=0.0, outbound=False):
    """loco nose at line distance s_front; the cars follow behind (larger s)"""
    for v, d in cars:
        s = s_front + d; x, y, a = W.cl(s, off); TT.place(v, float(x), float(y), z, -float(a))
def hide_train(cars, hide=True):
    for v, d in cars:
        for o in v.parts: o.hide_render = hide

# ---------------------------------------------------------------- the block-board room (signal cabin interior), built off to the side of the world
RC0 = Vector((420.0, 420.0, 5.0))
def blockboard_tex(path):
    from PIL import Image, ImageDraw, ImageFont
    im = Image.new("RGB", (2048, 1024), (118, 132, 120)); d = ImageDraw.Draw(im); fb = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 84); fs = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 50)
    d.rectangle([14, 14, 2033, 1009], outline=(40, 46, 42), width=14)
    for row, (name, state) in enumerate((("BLOCK 1", "CLEAR"), ("BLOCK 2", "OCCUPIED"))):
        y = 250 + row * 440; d.text((150, y - 150), name, font=fb, fill=(20, 24, 22), anchor="lm")
        for dy in (-7, 7): d.line([(150, y + dy), (1330, y + dy)], fill=(236, 238, 232), width=10)         # the two rails of the block as drawn on the diagram
        for k in range(1, 8): d.line([(150 + k * 150, y - 30), (150 + k * 150, y + 30)], fill=(60, 66, 62), width=6)
        occ = state == "OCCUPIED"; col = (255, 48, 36) if occ else (60, 255, 120); dim = (70, 90, 72)
        for k, (lbl, lit, c) in enumerate((("CLEAR", not occ, (60, 255, 120)), ("OCCUPIED", occ, (255, 48, 36)))):
            cx = 1480; cy = y - 62 + k * 124; d.ellipse([cx - 44, cy - 44, cx + 44, cy + 44], fill=c if lit else dim, outline=(30, 34, 30), width=8); d.text((cx + 78, cy), lbl, font=fs, fill=(20, 24, 22), anchor="lm")
        if occ: d.rectangle([600, y - 24, 900, y + 24], fill=(255, 48, 36))                                 # a train sitting in the block
    im.save(path)
def blockroom():
    from jet import box
    r = RC0; w = mat("rwall", "#4c5750", 0.8); floor = mat("rfloor", "#3a2f26", 0.7); desk = mat("rdesk", "#35291d", 0.5, 0.0, coat=0.3); dk = mat("rdark", "#17181a", 0.5)
    box("rfloor", (r.x, r.y, r.z - 0.05), (5.2, 3.6, 0.1), floor); box("rceil", (r.x, r.y, r.z + 3.0), (5.2, 3.6, 0.1), w)
    box("rback", (r.x, r.y + 1.8, r.z + 1.5), (5.2, 0.1, 3.0), w); box("rl", (r.x - 2.6, r.y, r.z + 1.5), (0.1, 3.6, 3.0), w); box("rr", (r.x + 2.6, r.y, r.z + 1.5), (0.1, 3.6, 3.0), w); box("rfront", (r.x, r.y - 1.8, r.z + 1.5), (5.2, 0.1, 3.0), w)
    p = "/tmp/_block_board.png"; blockboard_tex(p); m = bpy.data.materials.new("blockboard"); m.use_nodes = True; nt = m.node_tree; b = nt.nodes["Principled BSDF"]; im = nt.nodes.new("ShaderNodeTexImage"); im.image = bpy.data.images.load(p)
    nt.links.new(im.outputs["Color"], b.inputs["Base Color"]); nt.links.new(im.outputs["Color"], b.inputs["Emission Color"]); b.inputs["Emission Strength"].default_value = 0.9; b.inputs["Roughness"].default_value = 0.5
    me = bpy.data.meshes.new("boardmesh"); W2, H2 = 1.2, 0.6; zc = r.z + 2.05; yy = r.y + 1.70
    bx = r.x + 0.45; me.from_pydata([(bx - W2, yy, zc - H2), (bx + W2, yy, zc - H2), (bx + W2, yy, zc + H2), (bx - W2, yy, zc + H2)], [], [(0, 1, 2, 3)]); uv = me.uv_layers.new(name="UVMap"); uv.data.foreach_set("uv", [0, 0, 1, 0, 1, 1, 0, 1]); me.materials.append(m)
    ob = bpy.data.objects.new("board", me); bpy.context.scene.collection.objects.link(ob)
    box("boardframe", (r.x + 0.45, yy + 0.06, zc), (W2 * 2 + 0.16, 0.06, H2 * 2 + 0.16), dk)
    # the desk: carcass, overhanging top, kick board, drawer fronts with brass knobs (a real piece of furniture, not one block)
    brass = mat("brass", "#b08a3c", 0.3, 0.9); wood2 = mat("rdesk2", "#4a3623", 0.45, 0.0, coat=0.3); dyc = r.y + 1.3
    box("desk", (r.x, dyc, r.z + 0.47), (3.3, 0.62, 0.86), desk, bevel=0.03); box("desktop", (r.x, dyc - 0.02, r.z + 0.93), (3.5, 0.8, 0.07), wood2, bevel=0.025); box("deskkick", (r.x, dyc - 0.02, r.z + 0.04), (3.2, 0.56, 0.08), dk, bevel=0.01)
    for k in range(4):
        x = r.x - 1.2 + k * 0.8; box("drawer", (x, dyc - 0.325, r.z + 0.5), (0.7, 0.02, 0.5), wood2, bevel=0.01)
        bpy.ops.mesh.primitive_uv_sphere_add(radius=0.025, location=(x, dyc - 0.345, r.z + 0.6), segments=12, ring_count=8); kb = bpy.context.object; kb.data.materials.append(brass); bpy.ops.object.shade_smooth()
    # the lever frame: a steel rail with a row of levers (rod, ball handle, colour-coded), as in a real signal box
    steel = mat("levsteel", "#44474c", 0.35, 0.8); box("levframe", (r.x - 0.5, r.y + 0.98, r.z + 0.98), (3.2, 0.12, 0.06), steel, bevel=0.01)
    for k in range(9):
        x = r.x - 1.0 + k * 0.35; lm = mat("lev%d" % k, ["#b3231d", "#1d5fc4", "#d9d9d4"][k % 3], 0.4); lean = 0.05 if k % 3 == 0 else 0.0
        tube("levrod", V((x, r.y + 0.98, r.z + 0.99)), V((x, r.y + 0.98 - lean, r.z + 1.38)), 0.014, steel, n=8)
        bpy.ops.mesh.primitive_uv_sphere_add(radius=0.04, location=(x, r.y + 0.98 - lean, r.z + 1.41), segments=12, ring_count=8); bl = bpy.context.object; bl.data.materials.append(lm); bpy.ops.object.shade_smooth()
    # a round wall clock: white face, dark steel ring, two hands
    cx, cy, cz = r.x + 2.0, yy - 0.03, r.z + 2.3; fm = mat("clockface", "#f1efe6", 0.5, emit="#f1efe6", estr=0.4)
    bpy.ops.mesh.primitive_cylinder_add(radius=0.25, depth=0.04, location=(cx, cy, cz), rotation=(math.pi / 2, 0, 0), vertices=48); c = bpy.context.object; c.data.materials.append(fm)
    bpy.ops.mesh.primitive_torus_add(major_radius=0.26, minor_radius=0.025, location=(cx, cy, cz), rotation=(math.pi / 2, 0, 0), major_segments=48, minor_segments=12); t_ = bpy.context.object; t_.data.materials.append(dk); bpy.ops.object.shade_smooth()
    box("handH", (cx + 0.05, cy - 0.03, cz + 0.07), (0.035, 0.015, 0.17), dk, rot=(0, math.radians(-30), 0)); box("handM", (cx - 0.02, cy - 0.03, cz - 0.02), (0.025, 0.015, 0.22), dk, rot=(0, math.radians(110), 0))
    for lx, ly in ((-1.2, -0.6), (1.2, -0.6)): fill((r.x + lx, r.y + ly, r.z + 2.3), (r.x, r.y + 1.7, r.z + 1.3), 90, 0.8, (1.0, 0.82, 0.58), "roomlamp")
    return r

# ---------------------------------------------------------------- the shots
SHOTS = {}
def shot(name, t0, t1, mode, fps):
    def deco(f): SHOTS[name] = dict(t0=t0, t1=t1, mode=mode, fps=fps, build=f); return f
    return deco
def P3(p): return V(p[1:]) if p[0] == "w" else V(L(*p))
def cam_pose(t):
    loc, tgt, lens = C.camkeys(t); l = P3(loc); g = P3(tgt); c = C.cam; c.location = l; c.rotation_euler = (g - l).to_track_quat("-Z", "Y").to_euler(); c.data.lens = lens
    if C.fst: c.data.dof.use_dof = True; c.data.dof.aperture_fstop = C.fst; c.data.dof.focus_distance = max(1.0, (g - l).length * C.focus_k)
    else: c.data.dof.use_dof = False
def camkeys(keys, fst=None, focus_k=1.0):
    """keys = [(t, (s,off,z) loc, (s,off,z) target, lens)]"""
    C.fst, C.focus_k = fst, focus_k; W_ = lambda p: ("w",) + tuple(p[1:]) if p[0] == "w" else tuple(p)
    def f(t):
        a = [(k[0], tuple(x for x in k[1] if x != "w") + tuple(x for x in k[2] if x != "w") + (k[3],)) for k in keys]; r = smoothstep_keys(a, t); n = len(a[0][1]) // 2 - 0
        return (("w",) + r[:3] if keys[0][1][0] == "w" else r[:3]), (("w",) + r[3:6] if keys[0][2][0] == "w" else r[3:6]), r[6]
    C.camkeys = f
def default_pose(t):
    cam_pose(t); PP.frame(t); face_people(); face_trees()

def ppl(spec):
    """spec = [(card, s, off, h, anim)]"""
    return [person(i, s, off, h, anim=an) for (i, s, off, h, an) in spec]
HC, RK = W.HERO, W.RIVAL                         # hero line offset, rival line offset
HB, RB = HC + 6.6, RK - 6.6                      # the barriers; crews stand behind them
# ---------------------------------------------------------------- alpha-cut fir cards on the slopes (tuntrees.py renders them once); faced to the camera per shot
def forest(n=640, seed=5, hmin=6.0, hmax=15.0, near=9.0, far=230.0):
    lib = [c for c in KV.card_library() if c["kind"] == "fir_tree_01"]; rnd = random.Random(seed); C.trees = []
    xs = np.array([rnd.uniform(-430, 120) for _ in range(n * 12)]); ys = np.array([rnd.uniform(-130, 290) for _ in range(n * 12)])
    d, s = W.nearest(xs, ys); z = W.ground(xs, ys); e = 1.5
    sx = (W.ground(xs + e, ys) - W.ground(xs - e, ys)) / (2 * e); sy = (W.ground(xs, ys + e) - W.ground(xs, ys - e)) / (2 * e)
    ok = (d > near) & (d < far) & (z > W.BED + 2.5) & (np.hypot(sx, sy) < 1.2) & ~((xs > -12) & (xs < 30) & (np.abs(ys) < 24))
    for i in np.flatnonzero(ok)[:n]:
        c = rnd.choice(lib); sc = rnd.uniform(hmin, hmax) / c["h"]
        o = bpy.data.objects.new("tc", c["mesh"]); bpy.context.scene.collection.objects.link(o); o.location = (xs[i], ys[i], z[i] - 0.3); o.scale = (sc * (1 if rnd.random() < 0.5 else -1), sc, sc)
        o.visible_shadow = False; o["lit"] = rnd.uniform(0.75, 1.15); C.trees.append(o)
def face_trees():
    cam = C.cam.location
    for o in C.trees:
        o.rotation_euler = (0, 0, math.atan2(cam.y - o.location.y, cam.x - o.location.x) - math.pi / 2); d = math.hypot(cam.x - o.location.x, cam.y - o.location.y)
        o.color = (o["lit"] * KV.TREE_LIGHT, min(1.0, 1 - math.exp(-d / 500.0)) * KV.HAZE, 0, 1)

# ---------------------------------------------------------------- real grass (kfgrass.py tufts): floor and gentle slopes where any camera of the shot looks, thick near, bigger tufts far
import kfgrass as KG
def grass(times, max_n=110000, seed=21, step=4.0, far=420.0):
    sc, cam = C.sc, C.cam; meshes = KG.protos(); rnd = random.Random(seed)
    for m in {m for d in meshes for m in d.materials}:
        for n in m.node_tree.nodes:
            if n.type == 'HUE_SAT': n.inputs['Value'].default_value = float(os.environ.get('GV', '1.7')); spots = [[] for _ in meshes]
    xs = np.arange(-440, 150, step); ys = np.arange(-130, 290, step); X, Y = np.meshgrid(xs + step / 2, ys + step / 2); X, Y = X.ravel(), Y.ravel(); d_line, _s = W.nearest(X, Y); Z = W.ground(X, Y); e = 1.5
    gx = (W.ground(X + e, Y) - W.ground(X - e, Y)) / (2 * e); gy = (W.ground(X, Y + e) - W.ground(X, Y - e)) / (2 * e); slope = np.hypot(gx, gy)
    mo = W.moss(X, Y); patch = mo > 0.50; ok = (d_line > 6.3) & ((slope < 0.8) | (patch & (slope < 1.45))) & (Z > W.BED - 0.3) & ~((X > -12) & (X < 34) & (np.abs(Y) < 24))
    vis = np.zeros(len(X), bool); near = np.zeros(len(X), bool)
    for t in times:
        cam_pose(t); bpy.context.view_layer.update(); cp = cam.location
        near |= np.hypot(X - cp.x, Y - cp.y) < 14.0
        for i in np.flatnonzero(ok & ~vis & ~near):
            q = world_to_camera_view(sc, cam, Vector((X[i], Y[i], Z[i] + 0.5)))
            if q.z > 0 and -0.12 < q.x < 1.12 and -0.12 < q.y < 1.1: vis[i] = True
    cp = np.array([cam.location.x, cam.location.y]); idx = np.flatnonzero(ok & (vis | near)); idx = idx[np.argsort(np.hypot(X[idx] - cp[0], Y[idx] - cp[1]))]; n = 0
    for i in idx:
        d = float(np.hypot(X[i] - cp[0], Y[i] - cp[1]))
        if d > far: break
        dens = 18.0 if d < 25 else 8.0 if d < 50 else 3.0 if d < 100 else 1.4 if d < 180 else 1.1; size = 2.3 if d < 50 else 3.2 if d < 100 else 4.4 if d < 180 else 5.6
        if slope[i] >= 0.8: dens *= 0.8                                       # patches of grass on the cutting walls
        elif d_line[i] < 13.0: dens *= 0.45                                    # the floor of the cutting stays mostly gravel
        k = dens * step * step; k = int(k) + (1 if rnd.random() < k - int(k) else 0)
        for _ in range(k):
            px, py = X[i] - step / 2 + rnd.uniform(0, step), Y[i] - step / 2 + rnd.uniform(0, step)
            if (d_line[i] < 6.3): continue
            s_ = size * rnd.uniform(0.75, 1.25); spots[rnd.randrange(len(meshes))].append((px, py, float(W.ground(px, py)) - 0.02, rnd.uniform(0, 6.283), s_, s_, s_ * rnd.uniform(0.8, 1.3))); n += 1
        if n >= max_n: break
    KG.carriers(meshes, spots); return n
from bpy_extras.object_utils import world_to_camera_view

import tunstones as TS
def pebbles(times, max_n=200000, seed=8):
    """railway pebbles on the ballast shoulders, between the lines and on the gravel floor, wherever the camera can see them (and always close to it)"""
    sc, cam = C.sc, C.cam; meshes = TS.protos(); rnd = random.Random(seed); spots = [[] for _ in meshes]
    st = 1.0; xs = np.arange(-190, 1.0, st); ys = np.arange(-40, 40, st); X, Y = np.meshgrid(xs + st / 2, ys + st / 2); X, Y = X.ravel(), Y.ravel(); d, s_ = W.nearest(X, Y)
    xo = (s_ > 10) & (s_ < 58); zone = (((d < 0.84) & ~xo) | ((d > 3.6) & (d < 14.8)))
    ok = zone; X, Y, d = X[ok], Y[ok], d[ok]; Z = np.where(d < 5.3, W.BED + 0.04, W.BED + 0.02); zs = np.zeros(len(X), bool)
    seen = np.zeros(len(X), bool); dm = np.full(len(X), 1e9)
    for t in times:
        cam_pose(t); bpy.context.view_layer.update(); cp = cam.location; dd = np.hypot(X - cp.x, Y - cp.y); dm = np.minimum(dm, dd)
        for i in np.flatnonzero(~seen & (dd < 32.0)):
            q = world_to_camera_view(sc, cam, Vector((X[i], Y[i], Z[i] + 0.05)))
            if (q.z > 0 and -0.15 < q.x < 1.15 and -0.15 < q.y < 1.15) or dd[i] < 5.0: seen[i] = True
    n = 0
    for i in np.flatnonzero(seen)[np.argsort(dm[seen])]:
        dd = dm[i]; dens, size = (930.0, 0.022) if dd < 5 else (440.0, 0.032) if dd < 10 else (180.0, 0.05) if dd < 18 else (80.0, 0.075)
        if zs[i]: dens *= 0.35
        k = dens * st * st; k = int(k) + (1 if rnd.random() < k - int(k) else 0)
        for _ in range(k):
            px, py = X[i] - st / 2 + rnd.uniform(0, st), Y[i] - st / 2 + rnd.uniform(0, st); r_ = size * rnd.uniform(0.7, 1.35); zz = Z[i] if not zs[i] else float(W.ground(px, py)); h = r_ * rnd.uniform(0.55, 0.9)
            spots[rnd.randrange(len(meshes))].append((px, py, zz + 0.25 * h, rnd.uniform(0, 6.283), r_ * rnd.uniform(0.9, 1.3), r_, h)); n += 1
        if n >= max_n: break
    KG.carriers(meshes, spots); return n

# ---------------------------------------------------------------- shot builders. Times = voice time (trimmed voice, 64.7 s). Each leaves camkeys, people, trains and C.pose(t)
HERO_C, RIVAL_C = HERO_RED, RIVAL_RED
def mover(o): C.movers.append(o); return o
def sema(h=None, r=None, t=None):
    if h is not None: PR.set_sema(C.sH, h)
    if r is not None: PR.set_sema(C.sR, r)
def show(o, on): o["vis"] = 1 if on else 0; o.hide_render = not on
def pose_with(extra):
    def pose(t): default_pose(t); extra(t); face_people()          # again after extra(): show() flips o['vis'] and the card must move at once, not one frame late
    return pose

@shot("S1", 0.00, 3.54, "plate", 15)
def build_S1():
    camkeys([(0.0, (11.5, 1.2, 1.55), (4.0, HC + 1.3, 2.2), 30), (3.54, (11.5, 1.2, 1.55), (4.0, HC + 1.3, 2.2), 30)], fst=3.5)
    a = person(2, 5.2, HC + 1.9, 1.8, anim=True); b = person(0, 5.2, HC + 1.9, 1.8, anim=True); person(3, 8.4, HC + 3.8, 1.75, anim=True); person(4, 7.0, HC + 4.6, 1.72, anim=True)
    fill(L(14.0, 0.6, 3.8), L(6.0, HC + 2.5, 1.3), 700, 4.0, (0.8, 0.88, 1.0))
    sema(0.0, 0.0)
    def ex(t): show(a, t < 1.7); show(b, t >= 1.7)
    C.pose = pose_with(ex)

@shot("S2", 3.54, 7.38, "plate", 15)
def build_S2():
    camkeys([(3.54, (50.0, HC + 10.4, 1.25), (62.0, HC + 3.35, 3.4), 30), (7.38, (50.0, HC + 10.4, 1.25), (62.0, HC + 3.35, 3.4), 30)], fst=3.2, focus_k=0.45)
    person(0, 55.6, HC + 7.2, 1.78, anim=True); person(5, 57.3, HC + 7.0, 1.74, anim=True); person(3, 54.0, HC + 7.5, 1.74, anim=True); person(4, 58.9, HC + 6.9, 1.72, anim=True)
    fill(L(47.0, HC + 11.0, 3.0), L(56.0, HC + 7.2, 1.3), 650, 3.0, (0.8, 0.88, 1.0)); sema(0.0, 0.0); C.pose = pose_with(lambda t: None)

@shot("S3", 7.38, 13.47, "plate", 15)
def build_S3():
    camkeys([(7.38, (37.0, HC + 1.4, 1.5), (43.0, RK - 3.2, 1.55), 70), (13.47, (37.0, HC + 1.4, 1.5), (43.0, RK - 3.2, 1.55), 70)], fst=2.4)
    person(6, 43.0, RK - 3.2, 1.82, anim=True); person(8, 47.0, RK - 8.0, 1.76, anim=True); person(9, 39.0, RK - 8.6, 1.74, anim=True)
    fill(L(38.0, HC + 3.0, 3.0), L(43.0, RK - 3.2, 1.5), 700, 2.5, (1.0, 0.88, 0.72))
    sema(0.0, 0.0); C.pose = pose_with(lambda t: None)

@shot("S4", 13.47, 16.05, "plate", 15)
def build_S4():
    r = blockroom(); camkeys([(13.47, ("w", r.x - 0.05, r.y - 1.7, r.z + 1.5), ("w", r.x - 0.25, r.y + 1.7, r.z + 1.6), 28), (16.05, ("w", r.x - 0.05, r.y - 1.7, r.z + 1.5), ("w", r.x - 0.25, r.y + 1.7, r.z + 1.6), 28)], fst=4.0)
    o = person(0, 0, 0, 1.78, anim=True); o["loc"] = (r.x - 1.45, r.y + 1.0, r.z); C.pose = pose_with(lambda t: None)

@shot("S5", 16.05, 19.12, "plate", 15)
def build_S5():
    camkeys([(16.05, (17.0, 0.0, 8.6), (44.0, 0.0, 0.4), 34), (19.12, (17.0, 0.0, 8.6), (44.0, 0.0, 0.4), 34)], fst=None)
    for (i, s, off, h) in ((0, 42.0, HC + 8.3, 1.78), (5, 45.0, HC + 8.7, 1.74), (3, 39.5, HC + 8.5, 1.74), (6, 41.0, RK - 8.3, 1.82), (8, 44.5, RK - 8.0, 1.76), (9, 37.5, RK - 8.6, 1.74)): person(i, s, off, h, anim=True)
    sema(0.0, 0.0); C.pose = pose_with(lambda t: None)

def board(txt, s=40.0, off=None, toward=None):
    """speed board; default faces across the line (readable from the far side, as in shot 6). toward=(s, off) turns its face to a camera at that line-space point"""
    off = RK - 3.4 if off is None else off; b = PR.speedboard(s, off, txt, "board" + txt); PR.put(b.root, s, off, W.BED, turn=math.pi / 2); PR.set_speed(b, txt)
    if toward is not None:
        p, q = L(s, off, W.BED), L(toward[0], toward[1], W.BED); b.root.matrix_world = Matrix.Translation(p) @ Matrix.Rotation(math.atan2(q[1] - p[1], q[0] - p[0]), 4, "Z")
    return b

@shot("S6", 19.12, 23.88, "full", 30)
def build_S6():
    camkeys([(19.12, (50.0, RK - 13.5, 1.6), (40.0, RK + 1.0, 2.0), 30), (23.88, (50.0, RK - 13.5, 1.6), (40.0, RK + 1.0, 2.0), 30)], fst=None)
    person(15, 45.5, RK - 8.4, 1.8, anim=True); person(8, 42.4, RK - 8.9, 1.76, anim=True); person(9, 48.6, RK - 8.5, 1.74, anim=True)
    board("50"); cars = train(RIVAL_C, "R"); C.movers = [v.root for v, d in cars]; v50 = 22.4; sema(0.0, 0.0)
    def ex(t): train_at(cars, 128.0 - v50 * (t - 19.4), RK)
    C.pose = pose_with(ex)

@shot("S7", 27.30, 30.15, "full", 30)
def build_S7():
    camkeys([(27.30, (38.0, RK - 5.8, 1.7), (110.0, HC + 6.0, 3.5), 32), (30.15, (38.0, RK - 5.8, 1.7), (110.0, HC + 6.0, 3.5), 32)], fst=None)
    person(10, 46.0, RK - 8.2, 1.76, anim=True); person(8, 50.0, RK - 8.8, 1.76, anim=True); board("70", 47.0, toward=(38.0, RK - 5.8))
    cars = train(RIVAL_C, "R"); C.movers = [v.root for v, d in cars]; sema(0.0, 0.0)
    def ex(t): train_at(cars, 150.0 - 31.3 * (t - 27.3), RK)
    C.pose = pose_with(ex)

def sparks_build(n=70):
    m = mat("spark", "#ffd9a0", 0.3, 0.0, emit="#ffb24a", estr=60.0); C.sp = [box("spark", (0, 0, -999), (1, 1, 1), m) for _ in range(n)]
def sparks_pose(t, tb0, tb1, s_of_t, off, vtr):
    """sparks thrown from the rail under the braking loco between tb0 and tb1"""
    for i, o in enumerate(C.sp):
        r = random.Random(900 + i); tb = tb0 + (tb1 - tb0) * (i / len(C.sp)) + r.uniform(-0.04, 0.04); life = r.uniform(0.18, 0.4); a = t - tb
        if not 0 < a < life: o.scale = (1e-5,) * 3; o.location = (0, 0, -999); continue
        s = s_of_t(tb) + r.choice((2.0, 3.2, 11.0, 12.2)); x, y, ang = W.cl(s, off + r.choice((-0.72, 0.72))); fwd = V((math.cos(-float(ang)), math.sin(-float(ang)), 0)); sd = V((-fwd.y, fwd.x, 0))
        v = fwd * (vtr(tb) * r.uniform(0.15, 0.5)) + sd * r.uniform(-1.5, 1.5) + V((0, 0, r.uniform(1.0, 3.5))); p = V((float(x), float(y), 0.08)) + v * a + V((0, 0, -4.9 * a * a)); d = v + V((0, 0, -9.8 * a)); Ln = 0.08 + 0.02 * d.length * (1 - a / life)
        o.matrix_world = Matrix.LocRotScale(p, d.to_track_quat("X", "Z"), V((Ln, 0.012, 0.012)))

def v_skid(t, v0=38.0, dec=12.0, tb=33.3): return max(0.0, v0 - dec * (t - tb))
def s_skid(t, s0=72.0, v0=38.0, dec=12.0, tb=33.3): a = min(t - tb, v0 / dec); return s0 - (v0 * a - 0.5 * dec * a * a)
def s_cab(t, v0=40.2, s0=210.0, t0=30.15): return s0 - v0 * (t - t0)

@shot("S8a", 30.15, 33.30, "full", 30)
def build_S8a():
    cars = train(RIVAL_C, "R"); C.movers = [v.root for v, d in cars]; sp = cab_card(cars[0][0], 10, 1); sp2 = cab_card(cars[0][0], 11, 1); cab_card(cars[0][0], 9, -1)
    sparks_build(); C.movers += C.sp
    C.fst, C.focus_k = 2.2, 0.78; C.camkeys = lambda t: ((s_cab(t) - 4.3, RK + 0.15, 2.15), (s_cab(t) + 7.0, RK - 0.1, 2.7), 28); C.movers.append(C.cam)
    def ex(t):
        train_at(cars, s_cab(t), RK)
        show(sp, t < 32.0); show(sp2, t >= 32.0)
    C.pose = pose_with(ex)

@shot("S8b", 33.30, 36.35, "full", 30)
def build_S8b():
    camkeys([(33.30, (44.0, HC + 4.6, 1.4), (28.0, RK - 0.5, 1.6), 24), (36.35, (44.0, HC + 4.6, 1.4), (28.0, RK - 0.5, 1.6), 24)], fst=None)
    cars = train(RIVAL_C, "R"); C.movers = [v.root for v, d in cars]; sparks_build(); C.movers += C.sp; board("90", 36.0, HC + 3.2, toward=(44.0, HC + 4.6)); sema(0.0, 0.0)
    person(10, 40.0, RK - 8.3, 1.76, anim=True); person(8, 36.0, RK - 8.8, 1.76, anim=True)
    def ex(t): train_at(cars, s_skid(t), RK); sparks_pose(t, 33.5, 36.2, s_skid, RK, v_skid)
    C.pose = pose_with(ex)

@shot("S9", 36.35, 42.62, "full", 30)
def build_S9():
    camkeys([(36.35, (50.0, HC + 8.6, 1.6), (62.0, HC + 0.5, 2.2), 30), (42.62, (50.0, HC + 8.6, 1.6), (62.0, HC + 0.5, 2.2), 30)], fst=None)
    cars = train(HERO_C, "H"); C.movers = [v.root for v, d in cars]; cab_card(cars[0][0], 0, 1); cab_card(cars[0][0], 3, -1)
    def s_h(t): a = max(0.0, t - 38.0); return 66.0 - 0.5 * 2.0 * a * a
    def ex(t):
        train_at(cars, s_h(t), HC); k = min(1.0, max(0.0, (t - 37.3) / 1.0)); sema(k, 0.0)
    C.pose = pose_with(ex)

@shot("S10", 42.62, 46.02, "plate", 15)
def build_S10():
    """a chest-high concrete wall seen across the view: the listener cups his ear on the camera side, the caller shouts behind it (head and shoulders show above)"""
    PR.slab_wall(33.0, HC + 11.5, "slab", length=9.0, height=1.25, turn=0.0); camkeys([(t, (36.6, HC + 11.5, 1.3), (32.0, HC + 11.5, 1.15), 32) for t in (42.62, 46.02)], fst=3.0)
    person(13, 34.3, HC + 11.0, 1.76, anim=True); person(14, 32.1, HC + 12.3, 1.76, anim=True)
    fill(L(36.0, HC + 10.0, 3.0), L(33.5, HC + 11.5, 1.2), 600, 3.0, (0.85, 0.9, 1.0)); sema(0.0, 0.0); C.pose = pose_with(lambda t: None)

@shot("S11", 49.40, 52.00, "plate", 15)
def build_S11():
    camkeys([(49.40, (72.0, HC + 3.9, 1.6), (62.0, HC + 3.35, 3.6), 34), (52.00, (72.0, HC + 3.9, 1.6), (62.0, HC + 3.35, 3.6), 34)], fst=2.4, focus_k=0.6)
    person(2, 67.0, HC + 4.6, 1.8, anim=True); fill(L(74.0, HC + 2.0, 3.2), L(67.0, HC + 4.6, 1.2), 600, 2.5, (0.8, 0.88, 1.0)); sema(0.0, 0.0); C.pose = pose_with(lambda t: None)

def cab_card(v, i, side, glow=0.9):
    """a head-and-shoulders crop of a card standing behind one of the loco's front windscreens (the body is solid, so the card is a window-sized picture just behind the glass)"""
    o = PP.card(i, h=1.75, glow=glow, anim=True); m0 = o.data.materials[0]; y0 = side * 0.58; X = 7.037; hw, zlo, zhi = 0.47, 2.45, 3.11
    cw = 560.0; ch = cw * (zhi - zlo) / (2 * hw); u0, u1 = (360 - cw / 2) / 720, (360 + cw / 2) / 720; v1 = 1 - 215.0 / 1280; v0 = 1 - (215.0 + ch) / 1280
    me = bpy.data.meshes.new("cabcard"); me.from_pydata([(X, y0 - hw, zlo), (X, y0 + hw, zlo), (X, y0 + hw, zhi), (X, y0 - hw, zhi)], [], [(0, 1, 2, 3)]); uv = me.uv_layers.new(name="UVMap"); uv.data.foreach_set("uv", [u0, v0, u1, v0, u1, v1, u0, v1]); me.materials.append(m0)
    for g in v.parts:                                                                  # the glass of that windscreen would hide the face: take it out (the dark frame stays)
        if g.name.startswith("wsg") and g.location.x > 0 and (g.location.y > 0) == (side > 0): g.hide_render = True
    o.data = me; o["fixed"] = 1; o.parent = v.root; o.matrix_parent_inverse = Matrix.Identity(4); o.location = (0, 0, 0); o.rotation_euler = (0, 0, 0); return o
def stopped_rival():
    cars = train(RIVAL_C, "R"); train_at(cars, 14.0, RK); return cars

def radio_post(s, off):
    """a lineside radio post: steel post, grey-green cabinet with a horn speaker, a lit lamp, a handset in its cradle, a whip antenna (the rival's voice comes out of it)"""
    r = PR.root("radio"); body = mat("radbody", "#4f5f56", 0.5, 0.15, coat=0.2); dark = mat("raddark", "#15171a", 0.5); steel = mat("radsteel", "#8a9096", 0.35, 0.6); lamp = mat("radlamp", "#ffb040", 0.4, emit="#ff9a20", estr=9.0)
    PR.kid(r, tube("post", V((0, 0, 0)), V((0, 0, 1.2)), 0.045, steel, n=10)); PR.kid(r, box("foot", (0, 0, 0.03), (0.3, 0.3, 0.06), steel, bevel=0.01))
    PR.kid(r, box("cab", (0, 0, 1.5), (0.36, 0.48, 0.62), body, bevel=0.025)); PR.kid(r, box("hood", (0, 0, 1.83), (0.42, 0.54, 0.05), dark, bevel=0.01))
    PR.kid(r, tube("horn", V((0.17, 0, 1.62)), V((0.30, 0, 1.62)), 0.075, dark, n=20, r2=0.17)); PR.kid(r, tube("hornin", V((0.299, 0, 1.62)), V((0.31, 0, 1.62)), 0.1, mat("radcone", "#2e3338", 0.6), n=20))
    lp = tube("lamp", V((0.17, 0.13, 1.36)), V((0.2, 0.13, 1.36)), 0.035, lamp, n=12); PR.kid(r, lp)
    PR.kid(r, box("cradle", (0.2, -0.1, 1.33), (0.05, 0.12, 0.16), dark, bevel=0.01)); PR.kid(r, tube("handset", V((0.235, -0.1, 1.27)), V((0.235, -0.1, 1.4)), 0.022, dark, n=10)); PR.kid(r, tube("cable", V((0.235, -0.1, 1.27)), V((0.12, -0.12, 1.05)), 0.008, dark, n=6))
    PR.kid(r, tube("whip", V((-0.1, 0.1, 1.85)), V((-0.1, 0.1, 3.0)), 0.008, steel, n=6))
    ld = bpy.data.lights.new("radio_lamp", "POINT"); ld.energy = 30; ld.color = (1.0, 0.7, 0.35); ld.shadow_soft_size = 0.05; lo = bpy.data.objects.new("radio_lamp", ld); bpy.context.scene.collection.objects.link(lo); lo.parent = r; lo.location = (0.4, 0.13, 1.36)
    PR.put(r, s, off); return r

@shot("S12", 52.00, 57.22, "plate", 15)
def build_S12():
    """our engineer beside his own blue train, which stopped after clearing the switch; the rival's voice comes out of the lineside radio post behind him"""
    camkeys([(52.00, (3.0, HC + 3.4, 1.55), (11.5, HC + 0.6, 2.0), 42), (57.22, (3.0, HC + 3.4, 1.55), (11.5, HC + 0.6, 2.0), 42)], fst=3.0, focus_k=0.8)
    cars = train(HERO_C, "H"); train_at(cars, 12.0, HC); cab_card(cars[0][0], 0, 1); cab_card(cars[0][0], 3, -1); person(2, 8.0, HC + 2.7, 1.8, anim=True); radio_post(9.6, HC + 3.2)
    fill(L(1.0, HC + 5.0, 3.0), L(8.0, HC + 2.7, 1.3), 500, 2.5, (0.8, 0.88, 1.0)); sema(1.0, 0.0); C.pose = pose_with(lambda t: None)

@shot("S13", 57.22, 61.27, "plate", 15)
def build_S13():
    camkeys([(57.22, (50.5, HC + 5.2, 1.62), (53.5, HC + 4.0, 1.6), 55), (61.27, (50.5, HC + 5.2, 1.62), (53.5, HC + 4.0, 1.6), 55)], fst=1.8)
    person(1, 53.5, HC + 4.0, 1.8, anim=True); fill(L(49.0, HC + 7.0, 2.8), L(53.5, HC + 4.0, 1.5), 500, 2.5, (1.0, 0.9, 0.78)); sema(1.0, 0.0); C.pose = pose_with(lambda t: None)

@shot("S14", 61.27, 65.70, "plate", 15)
def build_S14():
    """a rival crewman lies between the rails on the sleepers with his ear on the near rail (the joke: 'lick the rails to hear a train'); camera low and square to the line so he lies parallel to the rail, the near rail in front of his chin"""
    stopped_rival(); k = (RK - 3.3, 0.24), (RK - 0.35, 0.62); camkeys([(t, (92.0, k[0][0], k[0][1]), (92.0, k[1][0], k[1][1]), 40) for t in (61.27, 65.70)], fst=2.4)
    person(12, 92.0, RK - 0.35, 2.73, anim=True, z=-0.17)
    fill(L(90.0, RK - 3.0, 1.6), L(92.0, RK - 0.35, 0.2), 220, 2.0, (1.0, 0.88, 0.7)); sema(1.0, 0.0); C.pose = pose_with(lambda t: None)

def make(name):
    S = SHOTS[name]; C.shot = name; C.movers = []; start(); world(); forest(); S["build"](); C.cam.data.sensor_fit = "HORIZONTAL"; C.sc.camera = C.cam
    ts = [S["t0"] + (S["t1"] - S["t0"]) * k / 4 for k in range(5)]; print("GRASS", grass(ts), "PEBBLES", pebbles(ts), flush=True); C.pose(S["t0"]); return S
def keyed(t, dt=1.0 / 30):
    """pose at t with motion blur: movers keyframed at t-dt, t, t+dt (one Blender frame = 1/30 s), shutter 0.5"""
    sc = C.sc; sc.render.use_motion_blur = True; sc.render.motion_blur_shutter = 0.5; sc.frame_start, sc.frame_end = 0, 2
    for f, tt in enumerate((t - dt, t, t + dt)):
        C.pose(tt); bpy.context.view_layer.update()
        for o in C.movers:
            if o.parent is None: o.location = o.matrix_world.translation; o.rotation_euler = o.matrix_world.to_euler() if o.type != "CAMERA" else o.rotation_euler
            o.keyframe_insert("location", frame=f); o.keyframe_insert("rotation_euler", frame=f)
        for sparkobj in getattr(C, "sp", []): pass
    sc.frame_set(1)
if __name__ == "__main__":
    out, name = sys.argv[1], sys.argv[2]; S = make(name); os.makedirs(out, exist_ok=True)
    for t in [float(a) for a in sys.argv[3:]] or [S["t0"]]:
        (keyed if S["mode"] == "full" else (lambda tt: C.pose(tt)))(t); bpy.context.view_layer.update(); C.sc.render.filepath = os.path.join(out, f"{name}_{t:07.3f}.png"); bpy.ops.render.render(write_still=True)
