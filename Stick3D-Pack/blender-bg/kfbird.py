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

def kingfisher(name="kf", head_pitch=22.0):
    root = bpy.data.objects.new(name, None); bpy.context.scene.collection.objects.link(root)
    teal = mat("kfwing", "#14598a", 0.45, 0.0, tag=name); blue = mat("kfblue", "#1d5fb4", 0.35, 0.0, coat=0.3, tag=name); orange = mat("kforange", "#c4520e", 0.55, 0.0, tag=name)
    cyan = mat("kfcyan", "#27c4de", 0.3, 0.0, coat=0.4, tag=name); white = mat("kfwhite", "#f1ede2", 0.6, 0.0, tag=name); dark = mat("kfbill", "#1b1b1c", 0.35, 0.1, tag=name); billo = mat("kfbillo", "#d4632a", 0.4, 0.0, tag=name)
    eye = mat("kfeye", "#050505", 0.08, 0.0, coat=1.0, tag=name); red = mat("kfred", "#c93a22", 0.5, 0.0, tag=name); cap = mat("kfcap", "#0f7f9c", 0.4, 0.0, coat=0.3, tag=name)
    n = 28
    def ring(x, ry, rz, zc=0.0): return [V((x, ry * math.cos(2 * math.pi * j / n), zc + rz * math.sin(2 * math.pi * j / n))) for j in range(n)]
    st = [(-0.08, 0.010, 0.010, 0.0), (-0.05, 0.022, 0.021, 0.002), (-0.015, 0.032, 0.031, 0.002), (0.02, 0.034, 0.032, 0.002), (0.05, 0.031, 0.029, 0.004), (0.068, 0.026, 0.024, 0.008)]
    rings = [ring(*r) for r in st]
    def mf(i, j): return 2 if math.sin(2 * math.pi * (j + 0.5) / n) <= -0.2 else (1 if i < 2 else 0)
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
        head_child(_blob(name + "_neck", (0.052, sy * 0.029, 0.014), (0.016, 0.006, 0.014), white, None))
        head_child(_blob(name + "_cheek", (0.075, sy * 0.029, 0.008), (0.02, 0.005, 0.012), orange, None))
        head_child(_blob(name + "_eye", (0.091, sy * 0.0265, 0.028), (0.0045, 0.0045, 0.0045), eye, None))
        _blob(name + "_wing", (-0.012, sy * 0.030, 0.008), (0.05, 0.0075, 0.017), teal, root, (0, math.radians(-6), 0))
        tube(name + "_leg", (0.0, sy * 0.012, -0.026), (0.003, sy * 0.012, -0.05), 0.0032, red, n=8).parent = root
        tube(name + "_foot", (0.014, sy * 0.012, -0.052), (-0.004, sy * 0.012, -0.052), 0.0035, red, n=8).parent = root
    _blob(name + "_tail", (-0.095, 0.0, -0.004), (0.04, 0.014, 0.0045), blue, root, (0, math.radians(8), 0))
    for o in list(root.children) + list(piv.children):
        if o.type == "MESH" and o.name.split("_")[-1].split(".")[0] in ("body", "head", "wing", "neck", "cheek", "tail"):
            md = o.modifiers.new("sub", "SUBSURF"); md.levels = 1; md.render_levels = 2
    return root
