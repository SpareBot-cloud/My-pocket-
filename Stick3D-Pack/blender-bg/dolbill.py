# Shots 1 and 14: the cartoon note on a sunlit wooden table, magnifying glass (real lens), window light.
import math, bpy
from PIL import Image, ImageDraw
from mathutils import Vector as V, Matrix
import dolkit as K
from dolkit import box, tube, revolve, mat, lin, ease
P = K.GEN + "/pics/"
BW, BH = 0.1566, 0.0666                                          # note size in metres (2000 x 850)
def note(kind="wrong", curl=1.0, seed=0, thick=True):
    """one crisp-but-used paper note lying on z=0, centred, readable from -y"""
    s = seed * 1.7
    def f(u, v):
        x, y = (u - 0.5) * BW, (v - 0.5) * BH; z = 0.0012 + curl * (0.0030 * max(0, (abs(u - 0.5) - 0.32) / 0.18) ** 2 * (1.4 if u < 0.5 else 1) + 0.0007 * (1 + math.sin(u * 9 + s) * math.cos(v * 4 + s * 2)) + 0.0009 * math.exp(-((u - 0.76 + 0.05 * (v - 0.5)) / 0.012) ** 2)); return (x, y, z)
    o = K.sheet("note", BW, BH, K.pic(P + f"bill_{kind}.png", rough=0.72, sss=0.25), f, 90, 24); return o, f
def coin(x, y, r=0.012, m=None, rot=0.0):
    h = 0.0018; prof = [(0, 0.0), (0, r * 0.97), (h * 0.2, r), (h * 0.8, r), (h, r * 0.96), (h * 0.86, r * 0.86), (h * 0.8, r * 0.3), (h * 0.95, 0.0)]; o = revolve("coin", prof, m or K.BRASS(), n=48, axis="z"); o.location = (x, y, 0)
    q = K.quad("cface", (0, 0, 0), 1, 1, K.pic(coin_png(), 0.35, alpha=True), rot=(-math.pi / 2, 0, 0)); q.scale = (r * 1.72,) * 3; q.location = (0, 0, h * 0.99); q.parent = o; o.rotation_euler = (0, 0, rot); return o
def coin_png():
    """engraved lines of an invented coin: smiling sun, dots, ONE FUNNY CENT"""
    s = 512; im = Image.new("RGBA", (s, s), (60, 38, 14, 0)); d = ImageDraw.Draw(im); k = (52, 32, 12, 215); d.ellipse([10, 10, s - 10, s - 10], outline=k, width=7)
    for i in range(44): a = i * 2 * math.pi / 44; x, y = s / 2 + 226 * math.cos(a), s / 2 + 226 * math.sin(a); d.ellipse([x - 6, y - 6, x + 6, y + 6], fill=k)
    d.ellipse([176, 96, 336, 256], outline=k, width=9); d.ellipse([218, 150, 238, 172], fill=k); d.ellipse([274, 150, 294, 172], fill=k); d.arc([212, 140, 300, 226], 25, 155, fill=k, width=9)
    for i in range(16): a = i * math.pi / 8; d.line([256 + 90 * math.cos(a), 176 + 90 * math.sin(a), 256 + 112 * math.cos(a), 176 + 112 * math.sin(a)], fill=k, width=8)
    d.text((256, 345), "ONE", font=K.font("AlfaSlabOne-Regular", 74), fill=k, anchor="mm"); d.text((256, 412), "FUNNY CENT", font=K.font("AlfaSlabOne-Regular", 38), fill=k, anchor="mm"); return K.save(im, "coin.png")
def loupe(r=0.037, ior=1.5):
    """magnifying glass: real convex lens in a brass ring, turned wooden handle; origin = lens centre, handle toward -y/+x"""
    def mk():
        gl = bpy.data.materials.new("lens"); gl.use_nodes = True; nt = gl.node_tree; b = nt.nodes["Principled BSDF"]; b.inputs["Transmission Weight"].default_value = 1.0; b.inputs["Roughness"].default_value = 0.0; b.inputs["IOR"].default_value = ior; b.inputs["Base Color"].default_value = (0.97, 1, 0.99, 1)
        lp = nt.nodes.new("ShaderNodeLightPath"); tr = nt.nodes.new("ShaderNodeBsdfTransparent"); tr.inputs[0].default_value = (0.93, 0.96, 0.95, 1); mx = nt.nodes.new("ShaderNodeMixShader"); nt.links.new(lp.outputs["Is Shadow Ray"], mx.inputs[0]); nt.links.new(b.outputs[0], mx.inputs[1]); nt.links.new(tr.outputs[0], mx.inputs[2]); nt.links.new(mx.outputs[0], nt.nodes["Material Output"].inputs[0])
        t = 0.0040; prof = [(-t * (1 - (i / 24) ** 2), r * i / 24) for i in range(25)] + [(t * (1 - (i / 24) ** 2), r * i / 24) for i in range(23, -1, -1)]; revolve("lens", prof, gl, n=96, axis="z", crease=80)
        ring = K.BRASS(); prof = [(-0.0042, r * 0.985), (-0.005, r * 1.03), (-0.0036, r * 1.085), (0, r * 1.10), (0.0036, r * 1.085), (0.005, r * 1.03), (0.0042, r * 0.985), (-0.0042, r * 0.985)]; revolve("ring", prof, ring, n=96, axis="z")
        a = r * 1.08; prof = [(a, 0.0035), (a + 0.012, 0.0042), (a + 0.014, 0.0062), (a + 0.018, 0.0062), (a + 0.020, 0.0048)]; revolve("ferrule", prof, ring, n=32, axis="y").scale = (1, -1, 1)
        w = K.pbr("rosewood_veneer1", 0.08, local=True, coat=0.7, rough=0.6); prof = [(a + 0.020, 0.0055), (a + 0.026, 0.0078), (a + 0.05, 0.0070), (a + 0.085, 0.0088), (a + 0.112, 0.0098), (a + 0.122, 0.0080), (a + 0.126, 0.0)]; revolve("handle", prof, w, n=36, axis="y").scale = (1, -1, 1)
    return K.group(mk, name="loupe")
def table():
    K.ground("table", -0.9, 0.9, -0.6, 1.1, K.pbr("wood_table_worn", 0.55, rough=0.75, coat=0.15, nstr=0.8))
def light(gobo=True):
    K.world("kloofendal_48d_partly_cloudy_puresky", 0.55, rot=40); K.sun(128, 38, 8.0, 0.7, "#fff0d2"); K.sc.view_settings.exposure = 0.35; K.area((-0.7, -0.5, 0.8), (0, 0, 0), 0.6, 1.2, "#dfeaff")
    if gobo:                                                                                      # window bars between the sun and the table: real window light on the wood
        d = V((math.cos(math.radians(128)) * math.cos(math.radians(38)), math.sin(math.radians(128)) * math.cos(math.radians(38)), math.sin(math.radians(38)))); c = V((0.0, 0.02, 0)) + d * 1.6; q = d.to_track_quat("Z", "Y").to_matrix().to_4x4(); m = K.BLACK()
        for x in (-0.16, 0.17): o = box("bar", (0, 0, 0), (0.022, 0.9, 0.02), m); o.matrix_world = Matrix.Translation(c) @ q @ Matrix.Translation((x, 0, 0)); o.visible_camera = False
        for y in (0.17,): o = box("bar", (0, 0, 0), (0.9, 0.022, 0.02), m); o.matrix_world = Matrix.Translation(c) @ q @ Matrix.Translation((0, y, 0)); o.visible_camera = False
def dress(kind):
    for i, (x, y, r) in enumerate(((-0.085, 0.105, 0.35), (0.055, 0.125, -0.22), (0.0, 0.165, 0.08), (0.15, 0.06, 0.9))): o, _ = note(kind, 1.2, i + 2); o.location = (x, y, 0.0038 * i); o.rotation_euler = (0, 0, r)
    for x, y, a in ((0.058, -0.060, 0.5), (0.080, -0.046, -0.4), (-0.066, -0.066, 0.2)): coin(x, y, 0.0115 if x > 0 else 0.0095, K.BRASS() if x > 0 else K.STEEL(), a)
    o = coin(0.068, -0.056, rot=-0.15); o.location.z = 0.0019
def s1():
    table(); light(); dress("wrong"); n, f = note("wrong"); g = bpy.data.materials.new("glow"); g.use_nodes = True; nt = g.node_tree; b = nt.nodes["Principled BSDF"]; t = nt.nodes.new("ShaderNodeTexImage"); t.image = bpy.data.images.load(P + "bill_glow.png"); nt.links.new(t.outputs[1], b.inputs["Alpha"]); b.inputs["Base Color"].default_value = (0.5, 0.0, 0.0, 1); b.inputs["Specular IOR Level"].default_value = 0; b.inputs["Emission Color"].default_value = (1, 0.0, 0.0, 1)
    gl = K.sheet("glow", BW, BH, g, lambda u, v: (lambda p: (p[0], p[1], p[2] + 0.0002))(f(u, v)), 90, 24); L = loupe(); red = K.lamp((-0.012, -0.030, 0.006), 0.0, "#ff2010", 0.004); red.visible_transmission = red.visible_glossy = False
    K.ph("small_oil_can_01", (-0.16, 0.30, 0), 0.4, size=0.16); K.ph("wooden_bucket_01", (0.2, 0.42, 0), 0, size=0.2)
    def pose(t):
        k = ease(0.0, 1.25, t); x = -0.004 + 0.085 * (1 - k); y = -0.0350 + 0.016 * math.sin(k * math.pi); L.location = (x + 0.004, y, 0.025 + 0.004 * math.sin(t * 2.2)); L.rotation_euler = (math.radians(4), math.radians(-3), math.radians(38 + 10 * (1 - k)))
        e = ease(1.55, 1.75, t); b.inputs["Emission Strength"].default_value = 1.5 * e * (0.85 + 0.15 * math.sin(t * 16)); gl.hide_render = e < 0.01; red.data.energy = 0.0018 * e; z = ease(0, 2.3, t); K.camera((0.0, -0.100 + 0.010 * z, 0.116 - 0.014 * z), (0.0, -0.016 - 0.005 * z, 0.0), 42, 6.5, None)
    return pose
def s14():
    table(); light(); dress("blank"); note("blank"); L = loupe(ior=1.16); L.location = (0.085, 0.085, 0.0125); L.rotation_euler = (0, math.radians(2), math.radians(75)); tube("pen", (0.02, -0.10, 0.0036), (0.095, -0.066, 0.0036), 0.0036, mat("pencil", "#c8932c", 0.4, coat=0.5), n=6); tube("lead", (0.02, -0.10, 0.0036), (0.0135, -0.1029, 0.0036), 0.0036, mat("pwood", "#d9b78a", 0.7), n=12, r2=0.0004); tube("lead", (0.0160, -0.1018, 0.0036), (0.0124, -0.1034, 0.0036), 0.0018, mat("graphite", "#26262a", 0.35), n=12, r2=0.0002)
    def pose(t): z = ease(38.8, 42.5, t); K.camera((0.0, -0.118 + 0.016 * z, 0.190 - 0.028 * z), (0.0, 0.002, 0.0), 38, 9.0)
    return pose
