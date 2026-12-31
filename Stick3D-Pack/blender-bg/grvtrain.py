# Trains of the gravel-vs-concrete Short: dark green classic loco + coaches (hero), shiny silver loco + coaches (rival), built from the tunnel Short's loco/coach (tuntrain.py).
# Metres, trains run +x. cars = [(vehicle, offset behind the nose)]. Headlights = spot + fake light beam (no volumetric fog) + cool rim light.
import os, sys, math
import bpy
from mathutils import Vector, Matrix
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import tuntrain as TT
from jet import mat, V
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

GREEN, SILVER = "#2d8f56", "#b8202a"  # hero = clear green, rival = red (kind name "silver" kept in the shots); Arghya 2026-12-31: the two must read as different colours at night
def _recolour(v, stripe_hex):
    """give a loco/coach its own stripe colour (tuntrain shares one cream material)"""
    sm = mat("stripe" + stripe_hex, stripe_hex, 0.4, coat=0.3)
    for o in v.parts:
        if o.name.startswith(("stripe", "cstripe")): o.data.materials.clear(); o.data.materials.append(sm)
def _metal(color, tag, met=0.88):
    for nm in ("paint" + color + tag, "cpaint" + color + tag):
        m = bpy.data.materials.get(nm)
        if m:
            b = m.node_tree.nodes["Principled BSDF"]; b.inputs["Metallic"].default_value = met; b.inputs["Roughness"].default_value = 0.2; b.inputs["Coat Weight"].default_value = 0.5
def train(kind, ncoach=3, tag="", lamps=True, rim=True, glow=1.0):
    """kind 'green' or 'silver'. returns cars"""
    col = GREEN if kind == "green" else SILVER; K = tag + kind
    v = TT.loco(col, K, raised=True); cars = [(v, NOSE)]; pos = NOSE + 7.6 + GAP
    for k in range(ncoach): c = TT.coach(col, K + str(k)); cars.append((c, pos + 10.7)); pos += 21.4 + GAP
    if kind == "silver":
        _metal(col, K, 0.3)
        for k, (veh, d) in enumerate(cars): _metal(col, K + (str(k - 1) if k else ""), 0.3); _recolour(veh, "#e8e2d0")
    else:
        for veh, d in cars: _recolour(veh, "#d8cfa4")
    if lamps:
        sp = bpy.data.lights.new("head" + K, "SPOT"); sp.energy = 6000 * glow; sp.spot_size = math.radians(34); sp.spot_blend = 0.6; sp.color = (1.0, 0.92, 0.78); sp.shadow_soft_size = 0.25
        so = bpy.data.objects.new("head" + K, sp); bpy.context.scene.collection.objects.link(so); so.parent = v.root; so.location = (NOSE + 0.2, 0, 2.2); so.rotation_euler = (0, math.radians(-86), 0)
        TT.headlights(v, True, 40.0 * glow)
        if rim:
            rl = bpy.data.lights.new("rim" + K, "SPOT"); rl.energy = 2600; rl.spot_size = math.radians(52); rl.spot_blend = 0.8; rl.color = (0.66, 0.78, 1.0); rl.shadow_soft_size = 0.6
            ro = bpy.data.objects.new("rim" + K, rl); bpy.context.scene.collection.objects.link(ro); ro.parent = v.root; ro.location = (-5.0, 0.0, 7.5); ro.rotation_euler = (0, math.radians(-122), 0)
        for (sx, sy), l in v.lamps.items():
            if sx > 0 and sy != 0: beam("beam" + K + str(sy), v.root, (7.2, sy * 0.95, 1.55), (1.0, -sy * 0.03, -0.02), 26.0, 1.35, gain=0.055 * glow)
    else: TT.headlights(v, False)
    return cars
def train_at(cars, x_front, y, z=0.0, rev=False):
    """loco nose at x_front; the cars follow behind (smaller x). rev=True: the train runs toward -x (charging at a camera that looks +x), cars behind at larger x"""
    for v, d in cars: TT.place(v, x_front + d if rev else x_front - d, y, z, math.pi if rev else 0.0)
def hide_train(cars, hide=True):
    for v, d in cars:
        for o in v.parts: o.hide_render = hide
