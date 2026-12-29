# The kingfisher (common kingfisher, Alcedo atthis) built from the reference photos: big head, dagger bill as long as the head (dark above, orange at the base below),
# teal cap, orange cheek, white neck patch, teal-blue back with a bright cyan rump, orange breast, short tail, tiny red feet.
# Local frame: +x = beak direction, z up, y across. ~16 cm bird. The head is on a pivot so it can look down at the water.
import math
import bpy, bmesh
from mathutils import Vector, Matrix
import jet as J
from jet import mat, V, loft, tube

def _blob(name, loc, sc, m, parent, rot=(0, 0, 0)):
    bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=16, v_segments=10, radius=1.0); me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); me.materials.append(m)
    for p in me.polygons: p.use_smooth = True
    o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o); o.location = loc; o.scale = sc; o.rotation_euler = rot; o.parent = parent
    return o


def rump_blend(m, hexc="#27c4de"):
    """blend the blue back into the bright cyan rump smoothly along the body (object x)"""
    nt = m.node_tree; pb = [n for n in nt.nodes if n.type == "BSDF_PRINCIPLED"][0]; inp = pb.inputs["Base Color"]
    tc = nt.nodes.new("ShaderNodeTexCoord"); sp = nt.nodes.new("ShaderNodeSeparateXYZ"); nt.links.new(tc.outputs["Object"], sp.inputs[0])
    a = nt.nodes.new("ShaderNodeMath"); a.operation = "SUBTRACT"; a.inputs[0].default_value = -0.03; nt.links.new(sp.outputs[0], a.inputs[1])
    b = nt.nodes.new("ShaderNodeMath"); b.operation = "DIVIDE"; b.use_clamp = True; b.inputs[1].default_value = 0.035; nt.links.new(a.outputs[0], b.inputs[0])
    mix = nt.nodes.new("ShaderNodeMix"); mix.data_type = "RGBA"
    old = [l for l in nt.links if l.to_socket == inp]
    if old: nt.links.new(old[0].from_socket, mix.inputs["A"]); nt.links.remove(old[0])
    else: mix.inputs["A"].default_value = inp.default_value
    h = hexc.lstrip("#"); mix.inputs["B"].default_value = [pow(int(h[i:i + 2], 16) / 255.0, 2.2) for i in (0, 2, 4)] + [1.0]
    nt.links.new(b.outputs[0], mix.inputs["Factor"]); nt.links.new(mix.outputs["Result"], inp)

def wing_mask(m, wing_hex="#0c4163"):
    """paint a smooth pointed closed wing (teardrop, tip to the rear) on the upper flank of a body material, in object coordinates"""
    nt = m.node_tree; pb = [n for n in nt.nodes if n.type == "BSDF_PRINCIPLED"][0]; inp = pb.inputs["Base Color"]
    def mth(op, a=None, b=None, c=None, clamp=False):
        nd = nt.nodes.new("ShaderNodeMath"); nd.operation = op; nd.use_clamp = clamp
        for k, v in enumerate((a, b, c)):
            if v is None: continue
            if isinstance(v, (int, float)): nd.inputs[k].default_value = v
            else: nt.links.new(v, nd.inputs[k])
        return nd.outputs[0]
    tc = nt.nodes.new("ShaderNodeTexCoord"); sp = nt.nodes.new("ShaderNodeSeparateXYZ"); nt.links.new(tc.outputs["Object"], sp.inputs[0])
    ay = mth("ABSOLUTE", sp.outputs[1]); w = mth("ARCTAN2", mth("SUBTRACT", sp.outputs[2], 0.002), ay)           # angle up from the flank (0 = side, 1.57 = top)
    sx = mth("DIVIDE", mth("ADD", sp.outputs[0], 0.075), 0.12, clamp=True)                                     # 0 at the tip, 1 at the shoulder
    hw = mth("MULTIPLY", mth("MULTIPLY", mth("POWER", sx, 0.55), mth("POWER", mth("SUBTRACT", 1.0, sx), 0.4)), 0.62)
    d = mth("SUBTRACT", hw, mth("ABSOLUTE", mth("SUBTRACT", w, 0.95)))
    mask = mth("MULTIPLY", d, 40.0, clamp=True)
    mix = nt.nodes.new("ShaderNodeMix"); mix.data_type = "RGBA"
    old = [l for l in nt.links if l.to_socket == inp]
    if old: nt.links.new(old[0].from_socket, mix.inputs["A"]); nt.links.remove(old[0])
    else: mix.inputs["A"].default_value = inp.default_value
    h = wing_hex.lstrip("#"); mix.inputs["B"].default_value = [pow(int(h[i:i + 2], 16) / 255.0, 2.2) for i in (0, 2, 4)] + [1.0]
    nt.links.new(mask, mix.inputs["Factor"]); nt.links.new(mix.outputs["Result"], inp)

def kingfisher(name="kf", head_pitch=22.0):
    root = bpy.data.objects.new(name, None); bpy.context.scene.collection.objects.link(root)
    teal = mat("kfwing", "#0c4163", 0.5, 0.0, tag=name); blue = mat("kfblue", "#1d5fb4", 0.35, 0.0, coat=0.3, tag=name); orange = mat("kforange", "#c4520e", 0.55, 0.0, tag=name)
    cyan = mat("kfcyan", "#27c4de", 0.3, 0.0, coat=0.4, tag=name); white = mat("kfwhite", "#f1ede2", 0.6, 0.0, tag=name); dark = mat("kfbill", "#1b1b1c", 0.35, 0.1, tag=name); billo = mat("kfbillo", "#d4632a", 0.4, 0.0, tag=name)
    eye = mat("kfeye", "#050505", 0.08, 0.0, coat=1.0, tag=name); red = mat("kfred", "#c93a22", 0.5, 0.0, tag=name); cap = mat("kfcap", "#0f7f9c", 0.4, 0.0, coat=0.3, tag=name)
    rump_blend(blue); wing_mask(blue)
    n = 28
    def ring(x, ry, rz, zc=0.0): return [V((x, ry * math.cos(2 * math.pi * j / n), zc + rz * math.sin(2 * math.pi * j / n))) for j in range(n)]
    st = [(-0.08, 0.010, 0.010, 0.0), (-0.05, 0.022, 0.021, 0.002), (-0.015, 0.032, 0.031, 0.002), (0.02, 0.034, 0.032, 0.002), (0.05, 0.031, 0.029, 0.004), (0.068, 0.026, 0.024, 0.008)]
    rings = [ring(*r) for r in st]
    def mf(i, j):
        sn = math.sin(2 * math.pi * (j + 0.5) / n)
        if sn <= -0.2: return 2
        return 0
    loft(name + "_body", rings, [blue, cyan, orange], mat_fn=mf, closed=True, crease=60.0).parent = root
    # head on a pivot at the neck
    P = Vector((0.05, 0.0, 0.012)); piv = bpy.data.objects.new(name + "_headpivot", None); bpy.context.scene.collection.objects.link(piv); piv.parent = root; piv.location = P; piv.rotation_euler = (0, math.radians(head_pitch), 0)
    def head_child(o):
        o.parent = piv; o.matrix_parent_inverse = Matrix.Translation(-P); return o
    hs = [(0.045, 0.022, 0.022, 0.012), (0.062, 0.030, 0.031, 0.018), (0.082, 0.031, 0.031, 0.021), (0.1, 0.024, 0.024, 0.02), (0.112, 0.012, 0.012, 0.019)]
    hr = [ring(*r) for r in hs]
    head_child(loft(name + "_head", hr, [cap, orange], mat_fn=lambda i, j: 0 if math.sin(2 * math.pi * (j + 0.5) / n) > 0.15 else 1, closed=True, crease=60.0))
    head_child(J.revolve(name + "_billup", [(0.1, 0.0), (0.105, 0.0105), (0.13, 0.0075), (0.155, 0.0025), (0.172, 0.0)], dark, n=14)).location = (0, 0, 0.0078)
    head_child(J.revolve(name + "_billlo", [(0.1, 0.0), (0.105, 0.0085), (0.128, 0.0062), (0.15, 0.0022), (0.163, 0.0)], billo, n=14)).location = (0, 0, 0.0032)
    for sy in (-1, 1):
        head_child(_blob(name + "_neck", (0.052, sy * 0.0245, 0.014), (0.016, 0.0045, 0.013), white, None))
        head_child(_blob(name + "_cheek", (0.075, sy * 0.029, 0.008), (0.02, 0.005, 0.012), orange, None))
        head_child(_blob(name + "_eye", (0.091, sy * 0.0265, 0.028), (0.0045, 0.0045, 0.0045), eye, None))
        # long wing tips lying back over the rump (the closed wing itself is painted on the body flank)
        _blob(name + "_wing", (-0.072, sy * 0.010, 0.013), (0.034, 0.0045, 0.008), teal, root, (sy * math.radians(20), math.radians(-6), 0))
        tube(name + "_leg", (0.0, sy * 0.012, -0.026), (0.003, sy * 0.012, -0.05), 0.0032, red, n=8).parent = root
        tube(name + "_foot", (0.014, sy * 0.012, -0.052), (-0.004, sy * 0.012, -0.052), 0.0035, red, n=8).parent = root
    _blob(name + "_tail", (-0.098, 0.0, -0.004), (0.05, 0.018, 0.005), blue, root, (0, math.radians(8), 0))
    for o in list(root.children) + list(piv.children):
        if o.type == "MESH" and o.name.split("_")[-1].split(".")[0] in ("body", "head", "wing", "neck", "cheek", "tail"):
            md = o.modifiers.new("sub", "SUBSURF"); md.levels = 1; md.render_levels = 2
    return root

def fish(name="fish"):
    """a small silver stream fish, ~6.5 cm, long axis = x (the kingfisher holds it crosswise in the bill)"""
    root = bpy.data.objects.new(name, None); bpy.context.scene.collection.objects.link(root)
    silver = mat("kffishs", "#c7d2d8", 0.22, 0.75, tag=name); back = mat("kffishb", "#4d6a66", 0.35, 0.4, tag=name); eye = mat("kffishe", "#060606", 0.1, tag=name); n = 16
    st = [(-0.024, 0.0015, 0.0025), (-0.014, 0.003, 0.0055), (0.0, 0.0055, 0.0095), (0.014, 0.005, 0.0085), (0.024, 0.0028, 0.0048), (0.029, 0.0006, 0.001)]
    rings = [[V((x, ry * math.cos(2 * math.pi * j / n), rz * math.sin(2 * math.pi * j / n))) for j in range(n)] for x, ry, rz in st]
    loft(name + "_body", rings, [silver, back], mat_fn=lambda i, j: 1 if math.sin(2 * math.pi * (j + 0.5) / n) > 0.6 else 0, closed=True, crease=60.0).parent = root
    bm = bmesh.new(); vs = [bm.verts.new(p) for p in ((-0.022, 0, 0), (-0.038, 0, 0.011), (-0.033, 0, 0), (-0.038, 0, -0.011))]; bm.faces.new(vs)
    me = bpy.data.meshes.new(name + "_tailm"); bm.to_mesh(me); bm.free(); me.materials.append(silver); t = bpy.data.objects.new(name + "_tail", me); bpy.context.scene.collection.objects.link(t); t.parent = root
    for sy in (-1, 1): _blob(name + "_eye", (0.019, sy * 0.0043, 0.0025), (0.0018, 0.0018, 0.0018), eye, root)
    return root

def wings(bird, name="kfw"):
    """open flight wings hinged at the shoulders; set .rotation_euler.x = +-flap on the two returned pivots (left, right)"""
    teal = mat("kfwfly", "#0d5f8c", 0.45, 0.0, tag=name); cy = mat("kfwflyc", "#22b4d6", 0.35, 0.0, tag=name); dk = mat("kfwflyd", "#0a2c44", 0.55, 0.0, tag=name); out = []
    for sy in (1, -1):
        piv = bpy.data.objects.new(f"{name}_piv{sy}", None); bpy.context.scene.collection.objects.link(piv); piv.parent = bird; piv.location = (0.012, sy * 0.022, 0.016)
        lead = [(0.026, 0.0), (0.028, 0.04), (0.016, 0.078), (-0.006, 0.108), (-0.036, 0.128)]; trail = [(-0.034, 0.0), (-0.04, 0.035), (-0.042, 0.065), (-0.044, 0.095), (-0.036, 0.128)]
        lead = [(1.2 * x, 1.2 * y) for x, y in lead]; trail = [(1.2 * x, 1.2 * y) for x, y in trail]
        mid = [(0.5 * (a[0] + b[0]), 0.5 * (a[1] + b[1])) for a, b in zip(lead, trail)]
        bm = bmesh.new(); row = lambda pts, z: [bm.verts.new((x, sy * y, z)) for x, y in pts]
        L, M, T = row(lead, 0.0), row(mid, 0.0022), row(trail[:-1], 0.0) ; T.append(L[-1])
        for i in range(4):
            for a, b, mi in ((L, M, 0), (M, T, 2 if i >= 2 else 1)):
                vs = [a[i], a[i + 1], b[i + 1], b[i]]; vs = list(dict.fromkeys(vs))
                if len(vs) >= 3:
                    f = bm.faces.new(vs); f.material_index = mi
        me = bpy.data.meshes.new(f"{name}_m{sy}"); bm.to_mesh(me); bm.free()
        for m in (teal, cy, dk): me.materials.append(m)
        for p_ in me.polygons: p_.use_smooth = True
        w = bpy.data.objects.new(f"{name}_wg{sy}", me); bpy.context.scene.collection.objects.link(w); w.parent = piv; out.append(piv)
        md = w.modifiers.new("sub", "SUBSURF"); md.levels = 1; md.render_levels = 3
    return out
