# Realistic backgrounds for the Tungsten gold bars Short. Characters are NOT here (flat 2D in Remotion).
# usage: python -I tungsten.py <outdir> <shot|all> [pct=150] [samples=64]
# Writes <shot>.png (1080x1920 at pct 150) + <shot>.json (camera matrix for 2D projection in Remotion).
import sys, os, json, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from oa import *  # noqa  (resets scene)
import bpy
from mathutils import Vector

OUT, SHOT = sys.argv[1], sys.argv[2]
PCT = int(sys.argv[3]) if len(sys.argv) > 3 else 150
SMP = int(sys.argv[4]) if len(sys.argv) > 4 else 64

GOLD = mat("goldbar", "#e8b04a", 0.22, 1.0)
GRAY = mat("tung", "#8c8f94", 0.32, 1.0)

def frustum(loc, L, W, H, m, k=0.82, rotz=0.0):
    """trapezoid gold bar: base L x W, top shrunk by k"""
    l, w, l2, w2 = L / 2, W / 2, L / 2 * k, W / 2 * k
    v = [(-l, -w, 0), (l, -w, 0), (l, w, 0), (-l, w, 0), (-l2, -w2, H), (l2, -w2, H), (l2, w2, H), (-l2, w2, H)]
    f = [(0, 1, 2, 3), (4, 7, 6, 5), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)]
    me = bpy.data.meshes.new("bar"); me.from_pydata(v, [], f); me.update()
    o = bpy.data.objects.new("bar", me); sc.collection.objects.link(o); o.location = loc; o.rotation_euler.z = rotz
    put(o, m, smooth=False, bevel=0.003); return o

def text(body, loc, size, m, rot=(0, 0, 0), extrude=0.0008, align="CENTER"):
    bpy.ops.object.text_add(location=loc, rotation=rot); t = bpy.context.object; t.data.body = body; t.data.size = size
    t.data.extrude = extrude; t.data.align_x = align; t.data.align_y = "CENTER"; t.data.materials.append(m); return t

STAMP = mat("stamp", "#a87420", 0.35, 1.0)
def goldbar(x, y, z, rotz=0.0, sn="482931"):
    L, W, H = 0.16, 0.075, 0.028
    frustum((x, y, z), L, W, H, GOLD, rotz=rotz)
    # stamped text on the top face (proofread: FINE GOLD / 999.9 / 10 OZ / serial)
    e = empty((x, y, z + H + 0.0004)); e.rotation_euler.z = rotz
    for s, dy, sz in (("FINE GOLD", 0.019, 0.011), ("999.9", 0.004, 0.010), ("10 OZ", -0.010, 0.009), ("SN " + sn, -0.022, 0.007)):
        t = text(s, (0, dy, 0), sz, STAMP); t.parent = e
    return (x, y, z + H)

def woodm(name, c1, c2, scale=1.0, rough=0.45):
    if name in bpy.data.materials: return bpy.data.materials[name]
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; bs = nt.nodes["Principled BSDF"]
    tc = nt.nodes.new("ShaderNodeTexCoord"); mp = nt.nodes.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (1 * scale, 1 * scale, 14 * scale)
    n = nt.nodes.new("ShaderNodeTexNoise"); n.inputs["Scale"].default_value = 3; n.inputs["Detail"].default_value = 12; n.inputs["Distortion"].default_value = 0.4
    nt.links.new(tc.outputs["Object"], mp.inputs[0]); nt.links.new(mp.outputs[0], n.inputs["Vector"])
    r = nt.nodes.new("ShaderNodeValToRGB"); r.color_ramp.elements[0].color = lin(c1); r.color_ramp.elements[1].color = lin(c2)
    nt.links.new(n.outputs["Fac"], r.inputs["Fac"]); nt.links.new(r.outputs["Color"], bs.inputs["Base Color"]); bs.inputs["Roughness"].default_value = rough
    bp = nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = 0.08; nt.links.new(n.outputs["Fac"], bp.inputs["Height"]); nt.links.new(bp.outputs["Normal"], bs.inputs["Normal"])
    return m

def counter(x, y, w=3.0, d=0.7, h=1.0):
    wood = woodm("cwood", "#4a2812", "#6e3c1c", 2)
    top = tex_mat("ctop", "marble", "#1c1a18", "#3a3632", 3)
    box((x, y, h / 2), (w, d, h), wood, bevel=0.01)
    box((x, y - 0.02, h + 0.02), (w + 0.06, d + 0.08, 0.04), top, bevel=0.008)
    for k in range(5): box((x - w / 2 + 0.3 + k * (w - 0.6) / 4, y - d / 2 - 0.005, h / 2), (0.04, 0.01, h - 0.15), mat("brass", "#b8903a", 0.3, 1.0))

def shelf_wall(y, w=8, h=3.2):
    box((0, y, h / 2), (w, 0.1, h), tex_mat("wallp", "plaster", "#5a4a3a", "#6e5c48", 2))
    box((0, y - 0.05, 0.5), (w, 0.04, 1.0), woodm("wains", "#3a2010", "#4e2c16", 2))

def scale(x, y, z):
    box((x, y, z + 0.02), (0.24, 0.24, 0.04), mat("scl", "#d8d8d8", 0.35, 0.6), bevel=0.006)
    box((x, y, z + 0.045), (0.2, 0.2, 0.008), mat("pan", "#c8ccd0", 0.15, 1.0), bevel=0.002)
    box((x, y - 0.155, z + 0.035), (0.2, 0.07, 0.07), mat("sclb", "#2a2a2e", 0.5), bevel=0.006, rot=(math.radians(-25), 0, 0))
    box((x, y - 0.17, z + 0.045), (0.15, 0.002, 0.03), mat("lcd", "#1c2a1c", 0.2), rot=(math.radians(-25), 0, 0))  # screen; digits drawn in 2D
    return (x, y - 0.172, z + 0.046)

def certificate(x, y, z, rotz=0.0):
    p = mat("paper", "#f2ecdc", 0.9); ink = mat("pink", "#2a2a3a", 0.6); red = mat("seal", "#a81c1c", 0.4)
    e = empty((x, y, z)); e.rotation_euler.z = rotz
    box((0, 0, 0.001), (0.21, 0.29, 0.002), p, parent=e)
    t = text("CERTIFICATE", (0, 0.11, 0.003), 0.018, ink); t.parent = e
    t = text("OF ASSAY", (0, 0.088, 0.003), 0.014, ink); t.parent = e
    for k in range(6): box((0, 0.05 - k * 0.022, 0.003), (0.15, 0.004, 0.0005), ink, parent=e)
    cyl((0.06, -0.1, 0.003), 0.025, 0.002, red, parent=e)

def lamp(x, y, z, on=True):
    cyl((x, y, z + 0.6), 0.01, 1.2, mat("cord", "#111111", 0.5))
    cyl((x, y, z - 0.05), 0.18, 0.18, mat("shade", "#1e3a2a", 0.4, 0.3), r2=0.05)
    if on: point((x, y, z - 0.12), 60, (1, 0.78, 0.5), 0.05)

def set_shop():
    flat_world("#3a2e22", 0.6)
    floor(woodm("fl", "#3a2210", "#5a3418", 1))
    shelf_wall(2.0, h=3.4); box((0, 0.5, 3.45), (8, 4, 0.1), woodm("ceil", "#2a1a0c", "#3a2412", 1))
    # back shelves with gold coins/bars on display
    sh = woodm("shw", "#3a2010", "#5a3418", 2)
    for zz in (1.3, 1.75, 2.2):
        box((-1.0, 1.8, zz), (1.8, 0.35, 0.04), sh, bevel=0.005)
        for k in range(6): goldbar(-1.7 + k * 0.28, 1.82, zz + 0.02, sn=str(100200 + k))
    box((1.3, 1.93, 2.3), (1.4, 0.06, 0.9), mat("frame", "#2a1a0a", 0.5), bevel=0.01)
    text("GOLD & COIN", (1.3, 1.89, 2.45), 0.16, mat("gsign", "#e8b04a", 0.3, 1.0), rot=(math.radians(90), 0, 0), extrude=0.01)
    text("EST. 1978", (1.3, 1.89, 2.18), 0.09, mat("gsign", "#e8b04a", 0.3, 1.0), rot=(math.radians(90), 0, 0), extrude=0.01)
    box((2.4, 1.5, 1.25), (0.6, 1.0, 2.5), mat("safe", "#2c2e30", 0.35, 0.8), bevel=0.03)
    cyl((2.09, 1.5, 1.3), 0.12, 0.04, mat("dial", "#b8b8b8", 0.2, 1.0), rot=(0, math.radians(90), 0))
    counter(0, 0.6)
    for k in range(3):
        for j in range(3 - k): goldbar(-0.75 + j * 0.17 + k * 0.085, 0.55, 1.04 + k * 0.028, sn=str(482931 + k * 3 + j))
    certificate(-0.15, 0.5, 1.04, 0.15); sp = scale(0.55, 0.62, 1.04); goldbar(0.55, 0.62, 1.09, sn="482931")
    lamp(-0.6, 0.6, 2.75); lamp(0.9, 0.6, 2.75)
    area((0, -3, 3), (0, 1, 1), 500, 4, (1, 0.9, 0.75)); area((-3, 0, 2.6), (0, 1, 1), 250, 2, (1, 0.8, 0.6)); area((2.5, -1, 2.6), (0, 1, 1), 150, 2, (0.8, 0.85, 1))

def set_bench():
    flat_world("#2a2620", 0.5)
    floor(tex_mat("cfl", "plaster", "#3a3834", "#4a4640", 2))
    box((0, 2.2, 1.6), (8, 0.1, 3.2), tex_mat("brick", "cobble", "#5a3020", "#7a4430", 1.2))
    box((0, 2.12, 1.7), (2.4, 0.03, 1.0), mat("peg", "#9a7a50", 0.8, noise=0.2))
    tm = mat("tool", "#3a3c40", 0.4, 0.8); red = mat("toolr", "#a82a1a", 0.5)
    for k in range(7): box((-1.0 + k * 0.33, 2.08, 1.75 + (k % 2) * 0.15), (0.04, 0.02, 0.32), tm)
    box((0.8, 2.08, 1.45), (0.3, 0.05, 0.1), red)
    wood = woodm("bwood", "#5a3a20", "#7a5230", 2)
    box((0, 0.6, 0.92), (2.6, 0.9, 0.06), wood, bevel=0.01)
    for sx in (-1.2, 1.2):
        for sy in (0.25, 0.95): box((sx, sy, 0.45), (0.08, 0.08, 0.9), wood)
    box((0, 0.6, 0.25), (2.4, 0.8, 0.03), wood)
    vise = mat("vise", "#3a5a8a", 0.4, 0.5); box((-0.95, 0.55, 1.02), (0.2, 0.16, 0.14), vise, bevel=0.01)
    # 8 bars in a row on a cloth; holes/tungsten drawn in 2D over bars 1,3,4,6 (indices 0..7)
    box((0.1, 0.55, 0.955), (0.85, 0.42, 0.004), mat("cloth", "#1c3a2a", 0.95, noise=0.2, nscale=200))
    tops = [goldbar(-0.17 + (i % 4) * 0.18, 0.45 + (i // 4) * 0.17, 0.957, sn=str(482931 + i)) for i in range(8)]
    lamp(0.1, 0.5, 2.1)
    area((0, -2.5, 2.6), (0, 0.6, 1), 400, 3, (1, 0.88, 0.75)); area((2.5, 0, 2), (0, 0.6, 1), 150, 2, (0.7, 0.8, 1)); box((0, 1, 3.3), (8, 3, 0.1), mat("cl", "#2a2622", 0.9))
    return tops

def set_balance():
    set_bench()
    # pan balance on the bench, left: gold cube, right: tungsten cube, beam level
    x, y, z = 1.0, 0.45, 0.95
    brass = mat("brass", "#b8903a", 0.3, 1.0)
    box((x, y, z + 0.02), (0.36, 0.14, 0.04), mat("bbase", "#2a1a10", 0.5), bevel=0.01)
    cyl((x, y, z + 0.2), 0.012, 0.36, brass); box((x, y, z + 0.38), (0.5, 0.02, 0.02), brass)
    for s in (-1, 1):
        cyl((x + s * 0.24, y, z + 0.3), 0.003, 0.16, brass)
        cyl((x + s * 0.24, y, z + 0.215), 0.08, 0.01, brass)
    box((x - 0.24, y, z + 0.245), (0.05, 0.05, 0.05), GOLD, bevel=0.002)
    box((x + 0.24, y, z + 0.245), (0.05, 0.05, 0.05), GRAY, bevel=0.002)
    card = mat("card", "#f4efe2", 0.9); ink = mat("pink", "#2a2a3a", 0.6)
    for s, a, b in ((-1, "GOLD", "19.32 g/cm3"), (1, "TUNGSTEN", "19.25 g/cm3")):
        box((x + s * 0.24, y - 0.14, z + 0.04), (0.16, 0.005, 0.08), card, rot=(math.radians(-15), 0, 0))
        text(a, (x + s * 0.24, y - 0.145, z + 0.055), 0.024, ink, rot=(math.radians(75), 0, 0))
        text(b, (x + s * 0.24, y - 0.148, z + 0.025), 0.016, ink, rot=(math.radians(75), 0, 0))

def set_alley():
    flat_world("#16203a", 0.9)
    floor(tex_mat("wet", "cobble", "#1a1c22", "#2e3038", 1.5))
    br = tex_mat("brk", "cobble", "#3a2420", "#5a3428", 1.2)
    box((-2.2, 4, 3), (0.3, 14, 6), br); box((2.2, 4, 3), (0.3, 14, 6), br); box((0, 11, 3), (4.4, 0.3, 6), br)
    for k in range(3): window(-2.04, 2 + k * 3, 2.6, 0.9, 1.3, axis="x", glow="#ffb060" if k == 1 else None)
    box((1.6, 2.5, 0.5), (0.7, 1.2, 1.0), mat("bin", "#2a3a2a", 0.6, 0.3), bevel=0.02)
    cyl((-1.7, 6, 2.0), 0.04, 4.0, mat("pole", "#1a1a1a", 0.5, 0.6))
    point((-1.5, 6, 3.6), 900, (1, 0.7, 0.35), 0.1); sphere((-1.5, 6, 3.7), 0.12, mat("bulb", "#ffd090", 0.3))
    area((0, 9, 4), (0, 3, 0), 300, 4, (0.4, 0.55, 1.0)); area((0, -2, 4), (0, 3, 0), 120, 3, (0.5, 0.6, 1.0))

def cam_json(name):
    c = sc.camera; bpy.context.view_layer.update()
    M = c.matrix_world.inverted()
    json.dump({"M": [list(r) for r in M], "f": c.data.lens / 36 * 720, "w": 720, "h": 1280}, open(os.path.join(OUT, name + ".json"), "w"))

SHOTS = {
    # name: (set, cam loc, target, lens, fstop)
    "shop": (set_shop, (0.0, -3.0, 1.45), (0.0, 1.0, 1.35), 42, 5.6),
    "counter": (set_shop, (-0.3, -0.5, 1.5), (-0.35, 0.55, 1.1), 36, 3.2),
    "scale": (set_shop, (0.55, -0.05, 1.3), (0.55, 0.5, 1.09), 40, 2.4),
    "bench": (set_bench, (0.0, -2.6, 1.45), (0.0, 0.8, 1.3), 40, 5.6),
    "bars": (set_bench, (0.1, -0.12, 1.4), (0.1, 0.53, 0.96), 38, 3.2),
    "balance": (set_balance, (1.0, -0.5, 1.27), (1.0, 0.45, 1.12), 40, 3.2),
    "alley": (set_alley, (0.0, -1.0, 1.5), (0.0, 4.0, 1.5), 34, 4.0),
}
s, loc, tgt, lens, fs = SHOTS[SHOT]
s(); camera(loc, tgt, lens=lens, fstop=fs)
cam_json(SHOT)
render(os.path.join(OUT, SHOT + ".png"), pct=PCT, samples=SMP)
