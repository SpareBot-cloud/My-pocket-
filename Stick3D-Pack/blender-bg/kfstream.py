# The stream at dawn (S1 a dark shape dives, takes a fish and is gone; S2 the bank; S3 kingfisher on a branch; S4 the dive, the catch, the flight away).
import sys, os, math, random
import numpy as np
import bpy, bmesh
from mathutils import Vector, Matrix
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import jetscene as JS, jet as J
from jet import mat, lin, V, box, tube
import kfvillage as VL, kfbird as KB

PCT = int(os.environ.get("PCT", "75")); SMP = int(os.environ.get("SMP", "14"))
class Ctx: pass
C = Ctx()
def ss(a, b, x): x = min(1.0, max(0.0, (x - a) / (b - a))); return x * x * (3 - 2 * x)
SPLASH_T = 31.72                                   # the dive: one tiny splash and rings ("hitting water ... barely a splash")
BX, BYY, BZZ = 1.2, 2.6, 0.62                       # the branch (y direction) the kingfisher sits on, over the water

def rings_objs(n=5):
    m = bpy.data.materials.new("ripple"); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); out = nt.nodes.new("ShaderNodeOutputMaterial")
    oi = nt.nodes.new("ShaderNodeObjectInfo"); sp = nt.nodes.new("ShaderNodeSeparateColor"); nt.links.new(oi.outputs["Color"], sp.inputs[0])
    gl = nt.nodes.new("ShaderNodeEmission"); gl.inputs["Color"].default_value = (0.85, 0.95, 1.0, 1); gl.inputs["Strength"].default_value = 1.4
    tr = nt.nodes.new("ShaderNodeBsdfTransparent"); ms = nt.nodes.new("ShaderNodeMixShader"); nt.links.new(sp.outputs[0], ms.inputs[0]); nt.links.new(tr.outputs[0], ms.inputs[1]); nt.links.new(gl.outputs[0], ms.inputs[2]); nt.links.new(ms.outputs[0], out.inputs["Surface"])
    objs = []
    for i in range(n):
        bm = bmesh.new(); k = 64
        for a in range(k):
            a0, a1 = 2 * math.pi * a / k, 2 * math.pi * (a + 1) / k
            vs = [bm.verts.new((math.cos(an) * r, math.sin(an) * r, 0.004)) for an, r in ((a0, 1.0), (a1, 1.0), (a1, 0.93), (a0, 0.93))]; bm.faces.new(vs)
        me = bpy.data.meshes.new(f"rp{i}"); bm.to_mesh(me); bm.free(); me.materials.append(m)
        o = bpy.data.objects.new(f"rp{i}", me); bpy.context.scene.collection.objects.link(o); o.hide_render = True; o.visible_shadow = False; objs.append(o)
    return objs

def ripples(t, objs, t0, at, scale=1.0, period=0.35, life=2.2):
    for o in objs: o.hide_render = True
    for i, o in enumerate(objs):
        a = t - t0 - i * period
        if a <= 0 or a > life: continue
        r = scale * (0.03 + 0.42 * a ** 0.8); al = min(1.0, a * 12) * max(0.0, 1 - a / life) ** 1.3 * (0.9 - 0.12 * i)
        o.hide_render = False; o.location = (at[0], at[1], at[2]); o.scale = (r, r * 0.92, 1.0); o.color = (al, al, al, 1)

class Drops:
    def __init__(self, n=26, seed=3):
        rng = random.Random(seed); bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=1, radius=0.5); me = bpy.data.meshes.new("dr"); bm.to_mesh(me); bm.free()
        m = mat("droplet", "#e8f6ff", 0.03, 0.0, glass=True); me.materials.append(m); self.o = []
        for i in range(n):
            o = bpy.data.objects.new(f"d{i}", me); bpy.context.scene.collection.objects.link(o); o.hide_render = True
            ang = rng.uniform(0, 2 * math.pi); sp = rng.uniform(0.08, 0.5); self.o.append((o, ang, sp, rng.uniform(0.4, 1.35), rng.uniform(0.004, 0.011), rng.uniform(0, 0.05)))
    def update(self, t, t0, at):
        for o, ang, sp, vz, r, dl in self.o:
            a = t - t0 - dl
            if a <= 0: o.hide_render = True; continue
            z = vz * a - 4.9 * a * a
            o.hide_render = z < 0; o.location = (at[0] + math.cos(ang) * sp * a, at[1] + math.sin(ang) * sp * a, at[2] + z); o.scale = (r, r, r * 1.5)

def vegetation(region, n, seed, scale=(0.7, 1.4), z0=0.0, model="grass_medium_01"):
    before = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=os.path.join(JS.PH, model, model + ".gltf")); bpy.context.view_layer.update()
    new = [o for o in set(bpy.data.objects) - before]; meshes = [o for o in new if o.type == "MESH"]
    rng = random.Random(seed); proto = meshes[0]
    for o in new: o.hide_render = True
    for i in range(n):
        x, y = region(rng)
        for m in meshes:
            d = m.copy(); d.data = m.data; bpy.context.scene.collection.objects.link(d); d.parent = None
            s = rng.uniform(*scale); d.matrix_world = Matrix.Translation((x, y, z0)) @ Matrix.Rotation(rng.uniform(0, 6.28), 4, "Z") @ Matrix.Scale(s, 4); d.hide_render = False

def noise_bank(name, m):
    from mathutils import noise
    bm = bmesh.new(); bmesh.ops.create_grid(bm, x_segments=70, y_segments=40, size=1.0)
    for v in bm.verts:
        x, y = v.co.x * 60, 14 + (v.co.y + 1) * 30                      # x -60..60, y 14..74
        h = 0.5 + (y - 14) * 0.018 + 0.55 * noise.noise(Vector((x * 0.05, y * 0.05, 1.0))) + 0.25 * noise.noise(Vector((x * 0.2, y * 0.2, 5.0)))
        v.co = Vector((x, y, h))
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); me.materials.append(m)
    for p in me.polygons: p.use_smooth = True
    o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o); return o

def build(shot):
    sc = JS.setup(PCT, SMP, 1080, 1920); JS.PH = os.path.expanduser("~/.cache/king_ph"); C.sc = sc
    sc.view_settings.view_transform = "AgX"; sc.view_settings.look = "None"; sc.view_settings.exposure = 0.6; sc.cycles.transparent_max_bounces = 64
    JS.world("kiara_1_dawn", strength=1.3, sun_az=90.0)
    def sdir(az, el): a, e = math.radians(az), math.radians(el); return Vector((math.cos(a) * math.cos(e), math.sin(a) * math.cos(e), math.sin(e)))
    JS.sun_light(sdir(-80, 16), energy=6.0, angle=0.04, color=(1.0, 0.84, 0.64))           # the low morning sun behind the camera: front light on the bird and the far bank
    JS.sun_light(sdir(95, 20), energy=1.2, angle=0.5, color=(1.0, 0.7, 0.5))               # warm rim from the sunrise side
    # water: a big mirror-like plane, slightly dark teal; the bank is a rising grass plane on the far side
    wm = VL.water_mat("streamwater", "#10241d", 0.03); water = JS.plane("water", 60, 60, wm); water.location = (0, 20, 0)
    gm = bpy.data.materials.new("bankgrass"); gm.use_nodes = True; nt = gm.node_tree; bs = nt.nodes["Principled BSDF"]; bs.inputs["Roughness"].default_value = 0.9
    nz = nt.nodes.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 0.7; nz.inputs["Detail"].default_value = 8; cr = nt.nodes.new("ShaderNodeValToRGB")
    cr.color_ramp.elements[0].color = (0.04, 0.12, 0.02, 1); cr.color_ramp.elements[1].color = (0.33, 0.42, 0.10, 1); tc = nt.nodes.new("ShaderNodeTexCoord")
    nt.links.new(tc.outputs["Object"], nz.inputs["Vector"]); nt.links.new(nz.outputs["Fac"], cr.inputs["Fac"]); nt.links.new(cr.outputs["Color"], bs.inputs["Base Color"])
    bank = JS.plane("bank", 60, 14, gm); bank.location = (0, 16.0, 0.35); bank.rotation_euler = (math.radians(-6), 0, 0)
    far = noise_bank("farbank", gm)
    # the low sun as a soft glowing disc over the far bank: bokeh behind the bird, a glitter column on the water
    bm = bmesh.new(); bmesh.ops.create_circle(bm, cap_ends=True, radius=5.5, segments=48); me = bpy.data.meshes.new("sundisc"); bm.to_mesh(me); bm.free()
    sm = bpy.data.materials.new("sundisc"); sm.use_nodes = True; nt = sm.node_tree; nt.nodes.clear(); em = nt.nodes.new("ShaderNodeEmission"); em.inputs["Color"].default_value = (1.0, 0.62, 0.34, 1); em.inputs["Strength"].default_value = 40.0
    ot = nt.nodes.new("ShaderNodeOutputMaterial"); nt.links.new(em.outputs[0], ot.inputs[0]); me.materials.append(sm)
    disc = bpy.data.objects.new("sundisc", me); bpy.context.scene.collection.objects.link(disc); disc.location = (-6.0, 70.0, 6.0); disc.rotation_euler = (math.radians(90), 0, 0); disc.visible_shadow = False
    rng = random.Random(4)
    vegetation(lambda r: (r.uniform(-8, 8), r.uniform(4.2, 9)), 140, 3, (0.8, 1.6), z0=0.35)
    vegetation(lambda r: (r.uniform(-5, 5), r.uniform(-2.2, -0.4)), 14, 4, (0.7, 1.1), z0=0.0)
    # a bare branch the bird perches on (shot S3), leaning out over the water
    if shot == "S3":
        wood = mat("branchwood", "#5b4733", 0.85, grime=0.5); tube("branch", (BX - 1.1, BYY, BZZ), (BX + 0.9, BYY, BZZ + 0.04), 0.012, wood, n=10)
        tube("branch2", (BX - 0.3, BYY, BZZ + 0.008), (BX - 0.55, BYY + 0.2, BZZ + 0.14), 0.006, wood, n=8)
    if shot == "S2":                                                    # a small grassy shelf at the water's edge for Nakatsu to stand on
        sh = JS.plane("shelf", 2.4, 1.0, gm); sh.location = (0.2, 2.6, 0.04)
    C.bird = KB.kingfisher("kf", head_pitch=0.0 if shot in ("S1", "S4") else 22.0); C.rings = rings_objs(); C.drops = Drops(); C.wings = []; C.fish = None
    if shot in ("S1", "S4"):
        C.wings = KB.wings(C.bird); C.fish = KB.fish(); C.fish.parent = C.bird; C.fish.location = (0.153, 0.0, 0.004); C.fish.scale = (1.15, 1.15, 1.15)
        C.rings2 = rings_objs(); C.drops2 = Drops(30, seed=9)
    if shot == "S1":                                                    # the species stays a secret until S3: the diver is a dark shape
        dk = mat("kfshadow", "#07131a", 0.6, 0.0)
        for o in all_children(C.bird):
            if o.type == "MESH" and not o.name.startswith("fish"): o.data.materials.clear(); o.data.materials.append(dk)
    cam = JS.camera((0, -1.4, 0.3), (0.1, 0, 0.1), lens=50); C.cam = cam

def camera(loc, tgt, lens, fstop=3.2, focus=None):
    c = C.cam; c.location = Vector(loc); c.rotation_euler = (Vector(tgt) - c.location).to_track_quat("-Z", "Y").to_euler(); c.data.lens = lens
    c.data.dof.use_dof = True; c.data.dof.aperture_fstop = fstop; c.data.dof.focus_distance = focus or (Vector(tgt) - c.location).length

SPL = (0.1, 0.0, 0.0)
def all_children(o):
    r = [o]
    for c in o.children: r += all_children(c)
    return r
def bird_at(t, inn, out, air=0.2, vin=(0.0, 0.0), vout=(0.75, -0.14, 0.85), speed=4.9):
    """dive in (hits the water at `inn`), stay under, burst out at `out` with the fish and fly off. vin = slant of the dive (m/s in x, y)"""
    under = inn < t < out; fly = t >= out
    for o in all_children(C.bird): o.hide_render = under
    if C.fish:
        for o in all_children(C.fish): o.hide_render = not fly
    for w in C.wings:
        for o in all_children(w): o.hide_render = not fly
    if under: return
    if not fly:
        u = t - inn; vz = -2 * speed * u + 0.9; z = speed * u * u - 0.9 * u                        # u < 0: still falling, already fast
        C.bird.location = (SPL[0] + vin[0] * u, SPL[1] + vin[1] * u, z + 0.15)
        C.bird.rotation_euler = (0, math.atan2(-vz, math.hypot(*vin)), math.atan2(vin[1], vin[0]) if any(vin) else math.radians(180))
        return
    u = t - out; k = u + 0.3 * u * u
    C.bird.location = (SPL[0] + vout[0] * k, SPL[1] + vout[1] * k, 0.05 + vout[2] * k)
    C.bird.rotation_euler = (0, -math.atan2(vout[2], math.hypot(vout[0], vout[1])) * 0.85, math.atan2(vout[1], vout[0]))
    flap = math.sin(u * 2 * math.pi * 7.5 + 1.2) * 0.95 + 0.12
    C.wings[0].rotation_euler = (flap, 0, 0); C.wings[1].rotation_euler = (-flap, 0, 0)
    C.fish.rotation_euler = (0.0, math.radians(90) + 0.45 * math.sin(u * 23.0), 0.0)                  # it wriggles

def pose_S1(shot, t):
    k = ss(30.08, 33.55, t); camera((-0.15 + 0.2 * k, -1.35 + 0.25 * k, 0.17), (0.1, 0.0, 0.1), 50, 3.6)
    bird_at(t, SPLASH_T, SPLASH_T + 0.3, vin=(-1.3, 0.0), vout=(-0.8, -0.1, 0.75), speed=4.5)
    ripples(t, C.rings, SPLASH_T, SPL, 1.0, 0.33); C.drops.update(t, SPLASH_T, SPL)
    ripples(t, C.rings2, SPLASH_T + 0.3, SPL, 0.7, 0.28); C.drops2.update(t, SPLASH_T + 0.3, SPL)
def pose_S4(shot, t):
    camera((-0.02, -1.35, 0.3), (0.14, 0.0, 0.32), 60, 3.6)
    bird_at(t, 45.79, 45.99, vout=(0.5, -0.2, 0.58))
    ripples(t, C.rings, 45.79, SPL, 0.8, 0.3); C.drops.update(t, 45.79, SPL)
    ripples(t, C.rings2, 45.99, SPL, 0.9, 0.26); C.drops2.update(t, 45.99, SPL)

def movers():
    """everything that changes during S1 / S4 (the rest of the picture is one still plate)"""
    return [C.bird] + C.rings + C.rings2 + [d[0] for d in C.drops.o + C.drops2.o]
def pose_S2(shot, t):
    for ch in all_children(C.bird): ch.hide_render = True
    camera((0.2, -0.3, 0.95), (0.3, 6.0, 1.3), 42, 5.6, 5.5)
    for o in C.rings: o.hide_render = True
def pose_S3(shot, t):
    for ch in all_children(C.bird): ch.hide_render = False
    k = ss(34.53, 35.85, t)
    C.bird.location = (BX, BYY, BZZ + 0.062); C.bird.rotation_euler = (0, math.radians(-30), math.radians(180 - 8 * k))   # faces -x, beak a little down; a little turn of the head
    camera((BX + 0.02, BYY - 0.72 + 0.08 * k, BZZ + 0.12), (BX - 0.06, BYY, BZZ + 0.1), 70, 2.8)
    for o in C.rings: o.hide_render = True

SHOTS = {"S1": (lambda: build("S1"), pose_S1, None, False), "S2": (lambda: build("S2"), pose_S2, lambda: {"feet": [[0.2, 2.6, 0.05]], "up": [0, 0, 1]}, True), "S3": (lambda: build("S3"), pose_S3, None, False), "S4": (lambda: build("S4"), pose_S4, None, False)}
