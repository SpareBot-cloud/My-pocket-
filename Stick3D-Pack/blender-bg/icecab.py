# Cab interior of the ice-road truck for the frozen-lake Short (the 2D driver is drawn over these stills by Remotion).
# usage: python icecab.py <outdir> <view> [bg|fg|both]      views: face (driver seen from the dash), gauge (macro of the speedometer), pedal (footwell)
#   writes <view>.jpg (everything except the foreground layer), <view>_fg.png (wheel etc. on transparent, drawn over the driver) and <view>.json (camera)
#   plus cab_dial.json: 3D position/axes of the speedometer dial, so the needle can be drawn in perspective.
# env PCT, SMP
import sys, os, math, json
import numpy as np
import bpy, bmesh
from PIL import Image, ImageDraw, ImageFont
from mathutils import Vector, Matrix
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import jetscene as JS
JS.PH = os.path.expanduser(os.environ.get("ICE_PH", "~/.cache/ice_ph"))
import truck as TR, ice_state as S, icehook as H
from jet import mat, lin, box, tube, revolve, loft, finish, V

CACHE = os.path.expanduser("~/.cache/ice_gen"); os.makedirs(CACHE, exist_ok=True)
FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
VIEW = sys.argv[2] if len(sys.argv) > 2 else ""
DX, DY = -1.97, 0.55        # cluster x, driver y
SPEEDO = V((DX, 0.66, 2.27)); TACH = V((DX, 0.44, 2.27))
NRM = V((-0.953, 0, 0.30)).normalized()                       # dial faces the driver, tilted up a little
UAX = V((0, -1, 0)); VAX = NRM.cross(UAX)                      # dial u (screen right when seen from the driver) and v (up in the dial plane)
if VAX.z < 0: VAX = -VAX

def soft(name, c, s, m, rot=(0, 0, 0), r=0.45):
    """upholstered part: a superellipsoid that fills its full size (r 0 = square corners, 0.5 = egg)"""
    e = 0.12 + r * 0.75; nu, nv = 40, 24; f = lambda t: math.copysign(abs(t) ** e, t); vs, fs = [], []
    for j in range(nv + 1):
        v = -math.pi / 2 + math.pi * j / nv
        for i in range(nu):
            u = 2 * math.pi * i / nu; vs.append((s[0] / 2 * f(math.cos(v)) * f(math.cos(u)), s[1] / 2 * f(math.cos(v)) * f(math.sin(u)), s[2] / 2 * f(math.sin(v))))
    for j in range(nv):
        for i in range(nu): k = (i + 1) % nu; fs.append((j * nu + i, j * nu + k, (j + 1) * nu + k, (j + 1) * nu + i))
    me = bpy.data.meshes.new(name); me.from_pydata(vs, [], fs); me.update(); o = bpy.data.objects.new(name, me); JS.sc.collection.objects.link(o)
    o.location = c; o.rotation_euler = rot; me.materials.append(m)
    for p_ in me.polygons: p_.use_smooth = True
    return o

def dial_png(path, kind="speed"):
    n = 1024; im = Image.new("RGBA", (n, n), (6, 8, 12, 255)); d = ImageDraw.Draw(im); c = n / 2
    F = lambda s: ImageFont.truetype(FONT, s)
    if kind == "speed":
        lo, hi, major, minor, lab = 0, 100, 10, 2, "MPH"
    else:
        lo, hi, major, minor, lab = 0, 30, 5, 1, "RPM x100"
    for v in range(lo, hi + 1, minor):
        th = math.radians(225 - 270 * (v - lo) / (hi - lo)); big = (v - lo) % major == 0
        r0 = c * (0.78 if big else 0.84); r1 = c * 0.93
        col = (255, 255, 255, 255) if not (kind == "tach" and v >= 24) else (255, 80, 60, 255)
        d.line([(c + r0 * math.cos(th), c - r0 * math.sin(th)), (c + r1 * math.cos(th), c - r1 * math.sin(th))], fill=col, width=(14 if big else 6))
        if big:
            t = str(v if kind == "speed" else v); f = F(78 if kind == "speed" else 84); rr = c * 0.62
            d.text((c + rr * math.cos(th), c - rr * math.sin(th)), t, font=f, fill=col, anchor="mm")
    if kind == "speed":   # amber band 25 to 40: the ice-road danger zone
        for v in range(25, 41):
            th = math.radians(225 - 270 * v / 100); d.line([(c + c * 0.955 * math.cos(th), c - c * 0.955 * math.sin(th)), (c + c * 0.985 * math.cos(th), c - c * 0.985 * math.sin(th))], fill=(255, 150, 30, 255), width=10)
    d.text((c, c + c * 0.34), lab, font=F(64), fill=(170, 200, 230, 255), anchor="mm")
    im.save(path); return path

def small_png(path, lab, red_low=False):
    n = 512; im = Image.new("RGBA", (n, n), (6, 8, 12, 255)); d = ImageDraw.Draw(im); c = n / 2
    for k in range(9):
        th = math.radians(225 - 270 * k / 8); col = (255, 90, 70, 255) if (red_low and k < 2) else (255, 255, 255, 255)
        d.line([(c + c * 0.72 * math.cos(th), c - c * 0.72 * math.sin(th)), (c + c * 0.92 * math.cos(th), c - c * 0.92 * math.sin(th))], fill=col, width=10)
    d.text((c, c + c * 0.38), lab, font=ImageFont.truetype(FONT, 60), fill=(170, 200, 230, 255), anchor="mm"); d.line([(c, c), (c + c * 0.55 * math.cos(math.radians(110)), c - c * 0.55 * math.sin(math.radians(110)))], fill=(255, 255, 255, 255), width=12)
    im.save(path); return path

def emit_tex(m, path, strength=1.4, cs="sRGB"):
    nt = m.node_tree; nt.nodes.clear(); o = nt.nodes.new("ShaderNodeOutputMaterial"); b = nt.nodes.new("ShaderNodeBsdfPrincipled")
    t = nt.nodes.new("ShaderNodeTexImage"); t.image = bpy.data.images.load(path, check_existing=True); t.extension = "CLIP"
    nt.links.new(t.outputs["Color"], b.inputs["Base Color"]); nt.links.new(t.outputs["Color"], b.inputs["Emission Color"]); b.inputs["Emission Strength"].default_value = strength; b.inputs["Roughness"].default_value = 0.35
    nt.links.new(b.outputs[0], o.inputs["Surface"])

def disc(name, c, nrm, r, tex, strength=1.4, tilt=0.0):
    """round dial face in a plane (normal nrm), uv 0..1, u along UAX"""
    n = 48; vs = [(0, 0)] + [(math.cos(2 * math.pi * i / n), math.sin(2 * math.pi * i / n)) for i in range(n)]
    ua = UAX.normalized(); va = nrm.cross(ua); va = va if va.z >= 0 else -va
    me = bpy.data.meshes.new(name); me.from_pydata([tuple(c + ua * r * x + va * r * y) for x, y in vs], [], [(0, 1 + i, 1 + (i + 1) % n) for i in range(n)])
    l = me.uv_layers.new(name="UVMap")
    for f in me.polygons:
        for li in f.loop_indices: x, y = vs[me.loops[li].vertex_index]; l.data[li].uv = (0.5 + 0.5 * x, 0.5 + 0.5 * y)
    m = bpy.data.materials.new(name); m.use_nodes = True; emit_tex(m, tex, strength); me.materials.append(m)
    o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o); return o

def ring3(name, c, nrm, R, r, m, n=40):
    """torus-like ring (bezel / wheel rim) around centre c with axis nrm"""
    nrm = V(nrm).normalized(); a = nrm.cross(V((0, 0, 1)) if abs(nrm.z) < 0.9 else V((1, 0, 0))).normalized(); b = nrm.cross(a)
    rings = []
    for i in range(n):
        th = 2 * math.pi * i / n; ctr = V(c) + (a * math.cos(th) + b * math.sin(th)) * R; rad = (a * math.cos(th) + b * math.sin(th))
        rings.append([ctr + (rad * math.cos(ph) + nrm * math.sin(ph)) * r for ph in [2 * math.pi * j / 12 for j in range(12)]])
    rings.append(rings[0]); return loft(name, rings, [m], caps=(False, False), crease=60.0)

def pane(name, corners, m):
    me = bpy.data.meshes.new(name); me.from_pydata(corners, [], [(0, 1, 2, 3)]); uv = me.uv_layers.new(name="UVMap")
    for i, q in enumerate(((0, 0), (1, 0), (1, 1), (0, 1))): uv.data[i].uv = q
    me.materials.append(m); o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o); o.visible_shadow = False; return o

def cab_glass(name, arcs=()):
    """clear pane you look through: a faint reflection, dust heaviest along the bottom and in the corners, wiped where the blades sweep"""
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); out = nt.nodes.new("ShaderNodeOutputMaterial")
    uv = nt.nodes.new("ShaderNodeUVMap"); sp = nt.nodes.new("ShaderNodeSeparateXYZ"); nt.links.new(uv.outputs["UV"], sp.inputs[0])
    u, v = sp.outputs["X"], sp.outputs["Y"]; m_ = TR._m; st = TR._step
    low = st(nt, m_(nt, "SUBTRACT", 0.4, v, clamp=False), 0.0, 0.4)
    corner = m_(nt, "MULTIPLY", st(nt, m_(nt, "ABSOLUTE", m_(nt, "SUBTRACT", u, 0.5, clamp=False), clamp=False), 0.30, 0.5), st(nt, m_(nt, "ABSOLUTE", m_(nt, "SUBTRACT", v, 0.5, clamp=False), clamp=False), 0.15, 0.5))
    geo = nt.nodes.new("ShaderNodeNewGeometry"); grit = st(nt, TR._noise(nt, geo.outputs["Position"], 22, 9), 0.42, 0.78); cloud = TR._noise(nt, geo.outputs["Position"], 3.5, 6)
    dust = m_(nt, "ADD", m_(nt, "MULTIPLY", m_(nt, "MAXIMUM", low, corner), m_(nt, "ADD", m_(nt, "MULTIPLY", grit, 0.45), m_(nt, "MULTIPLY", cloud, 0.2))), m_(nt, "MULTIPLY", cloud, 0.06))
    for cu, cv in arcs:   # inside a wiper's sweep the glass is nearly clean, with a dusty rim where the blade turns
        du = m_(nt, "MULTIPLY", m_(nt, "SUBTRACT", u, cu, clamp=False), 2.4, clamp=False); dv = m_(nt, "SUBTRACT", v, cv, clamp=False)
        r = m_(nt, "SQRT", m_(nt, "ADD", m_(nt, "MULTIPLY", du, du, clamp=False), m_(nt, "MULTIPLY", dv, dv, clamp=False), clamp=False), clamp=False)
        inside = m_(nt, "SUBTRACT", 1.0, st(nt, r, 0.62, 0.66)); rim = m_(nt, "MULTIPLY", st(nt, r, 0.60, 0.65), m_(nt, "SUBTRACT", 1.0, st(nt, r, 0.66, 0.72)))
        dust = m_(nt, "ADD", m_(nt, "MULTIPLY", dust, m_(nt, "SUBTRACT", 1.0, m_(nt, "MULTIPLY", inside, 0.8))), m_(nt, "MULTIPLY", rim, m_(nt, "MULTIPLY", grit, 0.5)))
    tr = nt.nodes.new("ShaderNodeBsdfTransparent"); em = nt.nodes.new("ShaderNodeEmission"); em.inputs["Color"].default_value = lin("#c9cfd4"); em.inputs["Strength"].default_value = 0.8
    gl = nt.nodes.new("ShaderNodeBsdfGlossy"); gl.inputs["Roughness"].default_value = 0.02
    fr = nt.nodes.new("ShaderNodeFresnel"); fr.inputs["IOR"].default_value = 1.45
    m1 = nt.nodes.new("ShaderNodeMixShader"); nt.links.new(fr.outputs[0], m1.inputs[0]); nt.links.new(tr.outputs[0], m1.inputs[1]); nt.links.new(gl.outputs[0], m1.inputs[2])
    m2 = nt.nodes.new("ShaderNodeMixShader"); nt.links.new(dust, m2.inputs[0]); nt.links.new(m1.outputs[0], m2.inputs[1]); nt.links.new(em.outputs[0], m2.inputs[2])
    nt.links.new(m2.outputs[0], out.inputs["Surface"]); return m

def interior():
    P = {}
    # worn surfaces: photographed leather grain (normal + roughness maps) on the dash and seats, grime on the trim
    BK = JS.tex_mat("dashbk", "fabric_leather_01", 0.45, tint="#4c525a", normal=1.2, box_map=True, sat=0.1); BK2 = mat("dashbk2", "#1a1d21", 0.7, grime=0.6)
    TAN = mat("cloth", "#3c3f44", 0.95, grime=0.7); SEATM = JS.tex_mat("seat", "fabric_leather_01", 0.5, tint="#6f7884", normal=1.4, box_map=True, sat=0.1)
    RUB = mat("floormat", "#0b0c0d", 0.9, grime=0.8); CH = TR.chrome(); NAVY = mat("curtain", "#16202c", 0.95); WOOD = mat("wheel", "#b89460", 0.45, 0.0, coat=0.5, coat_rough=0.12)
    fg = []
    # shell
    box("floor", (-2.5, 0, 1.18), (1.8, 2.5, 0.08), RUB); box("roof", (-2.5, 0, 3.12), (1.7, 2.5, 0.08), TAN, bevel=0.01)
    for sy in (-1, 1):
        box("doorp", (-2.35, sy * 1.2, 1.7), (1.7, 0.07, 1.0), BK2, bevel=0.015); box("sill", (-2.3, sy * 1.17, 2.22), (1.6, 0.14, 0.07), BK, bevel=0.02)
        box("hdr", (-2.35, sy * 1.2, 3.0), (1.7, 0.07, 0.2), BK2); box("rpil", (-3.0, sy * 1.2, 2.6), (0.12, 0.07, 0.8), BK2)
        tube("apil", (-1.64, sy * 1.15, 2.14), (-1.9, sy * 1.15, 3.06), 0.04, BK)
        box("armrest", (-2.5, sy * 1.12, 2.0), (0.7, 0.16, 0.06), SEATM, bevel=0.03); box("handle", (-2.1, sy * 1.15, 2.06), (0.16, 0.03, 0.03), CH, bevel=0.01)
    box("hdr_f", (-1.82, 0, 3.07), (0.12, 2.4, 0.12), BK2, rot=(0, math.radians(-17), 0))
    box("curtain", (-3.12, 0, 2.15), (0.06, 2.4, 1.95), NAVY, bevel=0.02); box("bunk", (-3.5, 0, 1.78), (0.8, 2.3, 0.12), TAN)
    # dash: panel from the windshield base back to the driver, hump over the cluster
    rings = []
    for x, z in [(-1.64, 2.12), (-1.8, 2.15), (-2.02, 2.13), (-2.12, 2.07), (-2.1, 1.92), (-1.98, 1.78)]:
        rings.append([V((x, -1.19, z)), V((x, -0.6, z + 0.015)), V((x, 0.0, z + 0.02)), V((x, 0.6, z + 0.015)), V((x, 1.19, z))])
    loft("dash", rings, [BK], closed=False, crease=60.0)
    box("dashfront", (-1.72, 0, 1.7), (0.1, 2.38, 0.9), BK2)
    box("pod", (-1.835, 0.55, 2.25), (0.2, 0.66, 0.34), BK, bevel=0.04); box("visor", (-1.9, 0.55, 2.45), (0.3, 0.7, 0.025), BK, rot=(0, math.radians(-12), 0), bevel=0.01)
    for i in range(4): box("vent", (-1.82, -0.75 + i * 0.38, 2.14), (0.06, 0.2, 0.025), BK2) if i != 2 else None
    box("radio", (-2.0, -0.15, 2.0), (0.2, 0.4, 0.2), mat("radio", "#14181d", 0.4, 0.5), bevel=0.02); box("radiolcd", (-2.105, -0.15, 2.04), (0.01, 0.28, 0.06), mat("lcd", "#7fe0ff", 0.2, 0.0, emit="#5fd0ff", estr=2.0))
    # dials
    sp = dial_png(os.path.join(CACHE, "speedo.png"), "speed"); tc = dial_png(os.path.join(CACHE, "tach.png"), "tach")
    disc("speedo", SPEEDO, NRM, 0.083, sp, 1.5); disc("tach", TACH, NRM, 0.068, tc, 1.3)
    ring3("speedo_bz", SPEEDO + NRM * 0.004, NRM, 0.088, 0.007, CH); ring3("tach_bz", TACH + NRM * 0.004, NRM, 0.073, 0.006, CH)
    for k, (lab, du, dv, red) in enumerate([("FUEL", -0.075, -0.115, True), ("TEMP", 0.0, -0.115, False), ("OIL", 0.075, -0.115, True)]):
        c_ = V((DX, 0.55 - du, 2.27)) + VAX * dv; disc("g%d" % k, c_ + NRM * 0.001, NRM, 0.032, small_png(os.path.join(CACHE, "g%d.png" % k), lab, red), 1.2)
    for k in range(5):  # warning lamps row
        c_ = V((DX, 0.30 + k * 0.032, 2.265)) + VAX * 0.105; box("lamp%d" % k, c_ + NRM * 0.002, (0.004, 0.012, 0.012), mat("wl%d" % (k % 3), ["#ff3a2a", "#ffb020", "#40d8ff"][k % 3], 0.3, 0.0, emit=["#ff3a2a", "#ffb020", "#40d8ff"][k % 3], estr=3.0))
    # steering wheel (foreground layer): rim ring, hub, spokes, column
    wn = V((-0.906, 0, 0.423)); wc = V((-2.2, DY, 2.22))
    rim = ring3("rim", wc, wn, 0.215, 0.019, WOOD, 48); fg.append(rim)
    hub = revolve("hub", [(-0.02, 0.0), (-0.02, 0.05), (0.02, 0.06), (0.04, 0.03), (0.045, 0.0)], BK, n=24, axis="z", c=(0, 0, 0)); hub.location = wc; hub.rotation_euler = (0, math.atan2(wn.x, wn.z) * 1.0, 0); fg.append(hub)
    ua = wn.cross(V((0, 1, 0))).normalized()
    for a_ in (0, 120, 240):
        d_ = (ua * math.cos(math.radians(a_ + 90)) + V((0, 1, 0)) * math.sin(math.radians(a_ + 90))); fg.append(tube("spoke", wc, wc + d_ * 0.2, 0.014, BK))
    fg.append(tube("column", wc, wc + V((0.28, 0, -0.2)), 0.04, BK2))
    box("boot", (-1.9, 0.55, 2.06), (0.1, 0.34, 0.08), BK2)
    # seats (driver + passenger): rounded cushions, bolsters, back, headrest
    VIN = JS.tex_mat("vinyl", "fabric_leather_01", 0.55, tint="#6f7884", normal=1.5, box_map=True, sat=0.1)
    for y_, tg in ((DY, "d"),) + (() if VIEW == "face" else ((-0.55, "p"),)):
        soft("cush" + tg, (-2.52, y_, 1.78), (0.62, 0.56, 0.2), VIN, r=0.3); soft("back" + tg, (-2.82, y_, 2.34), (0.2, 0.56, 1.05), VIN, rot=(0, math.radians(-9), 0), r=0.32)
        soft("head" + tg, (-2.88, y_, 2.98), (0.14, 0.3, 0.22), VIN, r=0.4)
        for sd in (-1, 1): soft("bol" + tg, (-2.76, y_ + sd * 0.27, 2.2), (0.24, 0.1, 0.8), VIN, rot=(0, math.radians(-9), 0), r=0.4); soft("cb" + tg, (-2.48, y_ + sd * 0.29, 1.84), (0.5, 0.08, 0.14), VIN, r=0.4)
        box("ped" + tg, (-2.52, y_, 1.5), (0.4, 0.3, 0.55), BK2)
    # pedals: automatic truck, so brake only here (hanging pad, higher and wider); the accelerator is drawn in 2D by the video so it can move with the boot
    tube("brake_arm", (-1.8, 0.50, 1.95), (-1.92, 0.50, 1.62), 0.014, mat("pedarm", "#202328", 0.4, 0.7))
    box("brake_p", (-1.93, 0.50, 1.58), (0.05, 0.19, 0.12), mat("pedr", "#0c0d0f", 0.95), rot=(0, math.radians(-25), 0), bevel=0.012)
    # the cab's glass: windscreen with dust and two clean wiper arcs, side windows with road film in the corners
    wm = cab_glass("cabwind", arcs=((0.27, 0.0), (0.73, 0.0))); sm = cab_glass("cabside", arcs=())
    pane("windscreen", [(-1.60, -1.14, 2.14), (-1.60, 1.14, 2.14), (-1.87, 1.14, 3.05), (-1.87, -1.14, 3.05)], wm)
    for sy in (-1, 1): pane("sideglass", [(-1.74, sy * 1.215, 2.25), (-2.94, sy * 1.215, 2.25), (-2.94, sy * 1.215, 2.92), (-1.93, sy * 1.215, 2.92)], sm)
    P["fg"] = fg; return P

def lights():
    for loc, e, col in (((-2.4, 0.0, 2.7), 30, (0.7, 0.8, 1.0)), ((-2.3, 0.55, 2.55), 12, (0.55, 0.85, 1.0)), ((-2.5, -0.6, 2.6), 14, (0.7, 0.8, 1.0)), ((-2.3, 0.1, 1.9), 22, (1.0, 0.72, 0.45))):
        bpy.ops.object.light_add(type="POINT", location=loc); l = bpy.context.object; l.visible_glossy = False; l.data.energy = e * 3.2; l.data.color = (1.0, 0.9, 0.78); l.data.shadow_soft_size = 0.2   # warm daylight bounce

VIEWS = {   # camera location, target, lens
    "face": ((-2.4, -0.42, 2.38), (-2.4, 0.55, 2.30), 25, (0, -0.2)),
    "gauge": ((-2.52, 0.60, 2.40), (DX, 0.62, 2.27), 52),
    "pedal": ((-2.4, -0.35, 1.62), (-1.95, 0.70, 1.42), 38),
}

def main():
    out, view = sys.argv[1], sys.argv[2]; what = sys.argv[3] if len(sys.argv) > 3 else "both"; os.makedirs(out, exist_ok=True)
    sc = JS.setup(int(os.environ.get("PCT", "100")), int(os.environ.get("SMP", "32"))); sc.cycles.transparent_max_bounces = 64
    H.C.sc = sc; H.world(1.0, sun_az=-50.0, sun=2.0); T = TR.build("a", cab=False, load=False); H.build_lake(extent=1200); lights()
    P = interior(); loc, tgt, lens, *shf = VIEWS[view]
    cam = JS.camera(loc, tgt, lens=lens, fstop=4.0 if view != "gauge" else 2.0, shift=(shf[0] if shf else (0, 0))); cam.data.dof.focus_distance = (Vector(tgt) - Vector(loc)).length
    JS.cam_json(os.path.join(out, view + ".json"))
    json.dump({"c": list(SPEEDO), "u": list(UAX.normalized()), "v": list(VAX.normalized()), "n": list(NRM), "r": 0.083, "tach": list(TACH), "wheel": {"c": [-2.2, DY, 2.22], "R": 0.215, "n": [-0.906, 0, 0.423]}}, open(os.path.join(out, "cab_dial.json"), "w"))
    fgset = set(P["fg"])
    if what in ("bg", "both"):
        for o in fgset: o.hide_render = True
        sc.render.image_settings.file_format = "JPEG"; sc.render.film_transparent = False; sc.render.filepath = os.path.join(out, view + ".jpg"); bpy.ops.render.render(write_still=True); print("DONE", view, "bg", flush=True)
        for o in fgset: o.hide_render = False
    if what in ("fg", "both"):
        for o in bpy.data.objects:
            if o.type in ("MESH", "CURVE") and o not in fgset: o.hide_render = True
        sc.render.film_transparent = True; sc.render.image_settings.file_format = "PNG"; sc.render.image_settings.color_mode = "RGBA"; sc.render.filepath = os.path.join(out, view + "_fg.png"); bpy.ops.render.render(write_still=True); print("DONE", view, "fg", flush=True)

main()
