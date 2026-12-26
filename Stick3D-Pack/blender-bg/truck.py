# Procedural ice-road semi truck for the frozen-lake Short (Style V1.2: real-shaped models, never boxes).
# build(tag) -> Truck: long-nose US conventional tractor (long hood, chrome grille, raked windshield, sleeper, stacks, fuel tanks,
# tandem drive axles, fifth wheel) + fuel tanker trailer. Axes (metres): +x forward, +y left (driver side), +z up,
# origin on the ground below the FRONT axle. Wheels spin about y; every axle is an empty so the cutaway can bend them with the ice.
# Reference: photos of Kenworth W900/T800 and Peterbilt 389 sleepers and North American fuel tankers (winter-road haulers).
import math, random
import bpy, bmesh
from mathutils import Vector, Matrix
from jet import mat as _mat, lin, box, tube, revolve, loft, finish, poly, V

R_TIRE = 0.53; W_TIRE = 0.30

def mat(name, color="#ffffff", rough=0.4, metal=0.0, **k):
    return _mat(name, color, rough, metal, **k)

# ---------- materials (the colour story: white tractor, red stripe, silver tank, black plastics, chrome) ----------
def paint(c="#eef1f4"):    return mat("paint" + c, c, 0.22, 0.0, coat=1.0, coat_rough=0.03, grime=0.55)
def stripe():              return mat("stripe", "#c8321e", 0.25, 0.0, coat=1.0, coat_rough=0.04, grime=0.4)
def chrome():              return mat("chrome", "#e6e9ee", 0.07, 1.0)
def steel():               return mat("steel", "#8c939b", 0.32, 1.0, grime=0.4)
def alum():                return mat("alum", "#c9cfd6", 0.24, 1.0, grime=0.5)
def blackp():              return mat("blackp", "#0d0e10", 0.38, 0.0, coat=0.6, coat_rough=0.1, grime=0.3)
def rubber():              return mat("rubber", "#0b0b0c", 0.82, 0.0)
def glass():               return mat("glass", "#0c1218", 0.02, 0.0, glass=True)
def frame_m():             return mat("framem", "#17191c", 0.55, 0.3, grime=0.7)
def amber(s=3.0):          return mat("amber", "#ff9b1a", 0.2, 0.0, emit="#ff8a10", estr=s)
def redlamp(s=3.0):        return mat("redlamp", "#d01010", 0.2, 0.0, emit="#ff1a10", estr=s)
def lamp_lens(s=40.0):     return mat("headlens", "#fff6e0", 0.05, 0.0, emit="#fff0d0", estr=s)

# ---------- shape helpers ----------
def sq(a, e):  # signed power for squircles
    return math.copysign(abs(a) ** e, a)

def ring_yz(x, cy, cz, hw, hh, e=4.0, n=40):
    """closed ring in the plane x: a rounded rectangle (squircle, exponent e), counter-clockwise seen from +x"""
    return [V((x, cy + hw * sq(math.cos(2 * math.pi * i / n), 2 / e), cz + hh * sq(math.sin(2 * math.pi * i / n), 2 / e))) for i in range(n)]

def ring_xy(z, cx, cy, hl, hw, e=4.0, n=40):
    return [V((cx + hl * sq(math.cos(2 * math.pi * i / n), 2 / e), cy + hw * sq(math.sin(2 * math.pi * i / n), 2 / e), z)) for i in range(n)]

def put(o, parent): o.parent = parent; return o

# ---------- wheels ----------
def wheel(name, side, dual=False, front=False):
    """tyre (tread bump from the material), polished steel rim with hub and lug nuts; spins about y. returns the hub empty (at origin)"""
    hub = bpy.data.objects.new(name, None); bpy.context.scene.collection.objects.link(hub)
    tw = W_TIRE
    # tyre profile: along y (axle), radius
    prof = [(-tw / 2, R_TIRE * 0.66), (-tw / 2 * 1.0, R_TIRE * 0.80), (-tw / 2 * 0.95, R_TIRE * 0.93), (-tw / 2 * 0.72, R_TIRE * 0.995), (-tw / 2 * 0.3, R_TIRE), (tw / 2 * 0.3, R_TIRE), (tw / 2 * 0.72, R_TIRE * 0.995), (tw / 2 * 0.95, R_TIRE * 0.93), (tw / 2, R_TIRE * 0.80), (tw / 2, R_TIRE * 0.66)]
    for off in ((0.0,) if not dual else (-0.17, 0.17)):
        t = revolve("tyre", [(a + off, r) for a, r in prof], tread_mat(), n=64, axis="y", close=True, crease=70.0); put(t, hub)
        rim = revolve("rim", [(-0.14 + off * 1.0, R_TIRE * 0.64), (-0.15 + off, R_TIRE * 0.60), (-0.06 + off, R_TIRE * 0.58), (0.10 + off, R_TIRE * 0.62), (0.15 + off, R_TIRE * 0.66)], steel(), n=48, axis="y", close=True); put(rim, hub)
    # outer face plate, hub cap and nuts (face toward +y when side>0)
    s = side; yo = (0.17 if dual else 0.0) * s + 0.15 * s
    face = revolve("face", [(yo, R_TIRE * 0.60), (yo + 0.012 * s, R_TIRE * 0.58), (yo + 0.02 * s, R_TIRE * 0.40), (yo + 0.03 * s, R_TIRE * 0.30), (yo + 0.02 * s, R_TIRE * 0.0)], chrome() if front else steel(), n=48, axis="y", close=True); put(face, hub)
    cap = revolve("cap", [(yo + 0.03 * s, R_TIRE * 0.22), (yo + 0.07 * s, R_TIRE * 0.19), (yo + 0.095 * s, R_TIRE * 0.10), (yo + 0.1 * s, 0.0)], chrome(), n=32, axis="y", close=True); put(cap, hub)
    for i in range(10):
        a = 2 * math.pi * i / 10; r = R_TIRE * 0.29
        put(tube("nut", (math.cos(a) * r, yo + 0.025 * s, math.sin(a) * r), (math.cos(a) * r, yo + 0.07 * s, math.sin(a) * r), 0.016, chrome(), n=6), hub)
    return hub

def tread_mat():
    if "tread" in bpy.data.materials: return bpy.data.materials["tread"]
    m = bpy.data.materials.new("tread"); m.use_nodes = True; nt = m.node_tree; b = nt.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = lin("#101011"); b.inputs["Roughness"].default_value = 0.85
    tc = nt.nodes.new("ShaderNodeTexCoord"); mp = nt.nodes.new("ShaderNodeMapping")
    # circumferential grooves (bands along the axle) + angled lugs, made of waves; bump only
    w1 = nt.nodes.new("ShaderNodeTexWave"); w1.wave_type = "BANDS"; w1.bands_direction = "Y"; w1.inputs["Scale"].default_value = 11; w1.inputs["Distortion"].default_value = 0.0
    nt.links.new(tc.outputs["Object"], w1.inputs["Vector"])
    n = nt.nodes.new("ShaderNodeTexNoise"); n.inputs["Scale"].default_value = 90; n.inputs["Detail"].default_value = 8; nt.links.new(tc.outputs["Object"], n.inputs["Vector"])
    mix = nt.nodes.new("ShaderNodeMath"); mix.operation = "MULTIPLY_ADD"; mix.inputs[1].default_value = 0.35; mix.inputs[2].default_value = 0.0
    nt.links.new(w1.outputs["Fac"], mix.inputs[0])
    add = nt.nodes.new("ShaderNodeMath"); add.operation = "ADD"; nt.links.new(mix.outputs[0], add.inputs[0]); nt.links.new(n.outputs["Fac"], add.inputs[1])
    bp = nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = 0.55; bp.inputs["Distance"].default_value = 0.01; nt.links.new(add.outputs[0], bp.inputs["Height"]); nt.links.new(bp.outputs["Normal"], b.inputs["Normal"])
    return m

# ---------- the tractor ----------
class Truck: pass

def build(tag="t", body="#eef1f4", cab=True, tanker=True, tank_len=5.8):
    sc = bpy.context.scene; T = Truck(); T.tag = tag
    root = bpy.data.objects.new("truck" + tag, None); sc.collection.objects.link(root); T.root = root
    P = paint(body); ST = stripe(); CH = chrome(); BK = blackp(); ST_ = steel(); GL = glass(); FR = frame_m()
    ps = []
    def add(o): put(o, root); ps.append(o); return o

    # --- frame rails, cross members, fifth wheel, air tanks, driveline, fuel tanks
    for sy in (-1, 1):
        add(box("rail", (-3.0, sy * 0.46, 0.98), (8.0, 0.1, 0.30), FR, bevel=0.012))
        add(box("railin", (-3.0, sy * 0.40, 0.98), (8.0, 0.02, 0.22), mat("railin", "#2a2d31", 0.6)))
    for x in (1.0, 0.2, -1.2, -2.6, -4.0, -4.6, -6.8): add(box("xm", (x, 0, 0.96), (0.1, 0.9, 0.18), FR, bevel=0.01))
    add(box("engine", (-0.15, 0, 1.02), (1.3, 0.7, 0.7), mat("engine", "#2e3136", 0.5, 0.5, grime=0.7), bevel=0.05))   # block under the hood (seen from below)
    add(tube("shaft", (-1.0, 0, 0.78), (-5.0, 0, 0.82), 0.045, mat("shaft", "#1b1c1e", 0.5, 0.6)))
    for sy in (-1, 1):  # fuel tanks (polished aluminium, strapped), battery box
        add(revolve("fuel", [(-0.7, 0.0), (-0.66, 0.30), (-0.6, 0.355), (0.6, 0.355), (0.66, 0.30), (0.7, 0.0)], alum(), n=36, axis="x", c=(-2.6, sy * 1.12, 0.80), close=True))
        for dx in (-0.35, 0.35): add(revolve("strap", [(-0.025, 0.357), (0.025, 0.357)], ST_, n=36, axis="x", c=(-2.6 + dx, sy * 1.12, 0.80)))
        add(box("tankbrk", (-2.6, sy * 0.84, 0.74), (1.1, 0.22, 0.07), ST_, bevel=0.01))
        add(tube("cap", (-2.3, sy * 1.12, 0.82), (-2.3, sy * 1.12, 1.19), 0.03, CH, n=10)); 
    for sy in (-1, 1):
        add(revolve("airtank", [(-0.45, 0.0), (-0.43, 0.14), (-0.38, 0.17), (0.38, 0.17), (0.43, 0.14), (0.45, 0.0)], mat("airtank", "#8b9096", 0.35, 1.0, grime=0.6), n=24, axis="y", c=(-4.1, sy * 0.60, 0.74), close=True))
    add(box("batbox", (-1.45, 1.1, 0.95), (0.9, 0.4, 0.35), mat("batbox", "#2a2c2e", 0.5, 0.3), bevel=0.03))
    # fifth wheel + deck plate
    add(box("fifth", (-5.4, 0, 1.17), (1.0, 1.1, 0.10), ST_, bevel=0.025))
    add(box("fifthb", (-5.4, 0, 1.08), (0.7, 0.8, 0.12), FR, bevel=0.02))

    # --- axles: every axle an empty so the cutaway can ride the ice
    T.axles = []
    def axle(x, dual, front=False, trailer=False, par=root):
        e = bpy.data.objects.new("axle", None); sc.collection.objects.link(e); e.location = (x, 0, R_TIRE); e.parent = par; T.axles.append(e)
        put(tube("beam", (0, -0.95, 0), (0, 0.95, 0), 0.055, mat("axle", "#16171a", 0.5, 0.5, grime=0.5)), e)
        if not front and not trailer: put(revolve("diff", [(-0.17, 0.0), (-0.15, 0.2), (0.0, 0.26), (0.15, 0.2), (0.17, 0.0)], mat("diff", "#26282b", 0.5, 0.5, grime=0.7), n=24, axis="x", close=True), e)
        for sy in (-1, 1):
            w = wheel("w", sy, dual, front); w.parent = e; w.location = (0, sy * (0.92 if not dual else 0.86), 0)
        return e
    ax_f = axle(0.0, False, front=True); ax_d1 = axle(-5.0, True); ax_d2 = axle(-6.3, True)
    T.front, T.drive = [ax_f], [ax_d1, ax_d2]
    # leaf-spring packs
    for x in (0.0,):
        for sy in (-1, 1): add(box("leaf", (x, sy * 0.50, 0.82), (1.1, 0.08, 0.10), mat("leaf", "#1e2023", 0.5, 0.6, grime=0.6), bevel=0.01))
    for sy in (-1, 1): add(box("rleaf", (-5.65, sy * 0.52, 0.78), (2.0, 0.09, 0.12), mat("leaf", "#1e2023", 0.5, 0.6, grime=0.6), bevel=0.01))

    # --- front bumper + grille + hood
    add(box("bumper", (1.22, 0, 0.62), (0.22, 2.40, 0.34), CH, bevel=0.05))
    add(box("bumperl", (1.16, 0, 0.45), (0.12, 2.3, 0.1), BK, bevel=0.02))
    for sy in (-1, 1): add(box("bumpend", (1.12, sy * 1.2, 0.62), (0.3, 0.16, 0.34), CH, bevel=0.06))
    for sy in (-1, 1): add(box("tow", (1.31, sy * 0.45, 0.46), (0.05, 0.12, 0.07), mat("towhook", "#b02a1c", 0.4)))
    # grille: chrome surround, dark core and vertical chrome bars
    add(box("gsur", (1.02, 0, 1.52), (0.10, 1.16, 1.02), CH, bevel=0.04))
    add(box("gcore", (1.075, 0, 1.52), (0.03, 1.0, 0.86), mat("gcore", "#0a0b0d", 0.6, 0.2)))
    for i in range(-6, 7): add(box("gbar", (1.10, i * 0.078, 1.52), (0.03, 0.026, 0.88), CH, bevel=0.008))
    add(box("gbadge", (1.12, 0, 1.78), (0.03, 0.26, 0.07), ST, bevel=0.012))
    # hood: loft along x, squircle rings (wider at the cowl, lower at the nose)
    rings = []
    for x, hw, top, bot in [(0.98, 0.58, 1.98, 1.04), (0.90, 0.62, 2.04, 1.04), (0.6, 0.67, 2.10, 1.04), (0.0, 0.72, 2.15, 1.04), (-0.7, 0.76, 2.19, 1.04), (-1.3, 0.80, 2.22, 1.04), (-1.5, 0.82, 2.22, 1.04)]:
        rings.append(ring_yz(x, 0.0, (top + bot) / 2, hw, (top - bot) / 2, e=6.5))
    add(loft("hood", rings, [P], crease=60.0))
    for sy in (-1, 1):  # hood louvre / side panel line + stripe
        add(box("hstripe", (-0.2, sy * 0.765, 1.60), (2.3, 0.012, 0.12), ST, bevel=0.004))
    # hood ornament + air horn
    add(tube("orn", (0.98, 0, 2.00), (1.02, 0, 2.09), 0.02, CH, n=8))
    # fenders over the front wheels: half-pipe arch (black glossy) with a chrome trim lip, mud flaps
    for sy in (-1, 1):
        arch = []
        for k in range(15):
            th = math.radians(-14 + 208 * k / 14); rr_ = R_TIRE + 0.10
            arch.append([V((rr_ * math.cos(th) * -1.0, sy * y, R_TIRE + rr_ * math.sin(th) * 0.95)) for y in (0.64, 0.78, 0.95, 1.12, 1.18)])
        add(loft("fender", arch, [BK], closed=False, crease=60.0))
        add(loft("flip", [[V((-(R_TIRE + 0.10) * math.cos(math.radians(a_)), sy * 1.19, R_TIRE + (R_TIRE + 0.10) * math.sin(math.radians(a_)) * 0.95)), V((-(R_TIRE + 0.12) * math.cos(math.radians(a_)), sy * 1.21, R_TIRE + (R_TIRE + 0.12) * math.sin(math.radians(a_)) * 0.95))] for a_ in range(-14, 195, 14)], [CH], closed=False, crease=60.0))
        add(box("flap", (-0.78, sy * 1.0, 0.42), (0.02, 0.5, 0.45), mat("flap", "#0a0a0b", 0.8)))
    # headlights + marker, turn signals
    for sy in (-1, 1):
        add(box("hlbezel", (0.99, sy * 0.80, 1.33), (0.12, 0.46, 0.30), CH, bevel=0.04))
        add(box("hl", (1.06, sy * 0.80, 1.33), (0.04, 0.38, 0.22), lamp_lens(60.0), bevel=0.02)); add(box("hlin", (1.085, sy * 0.80, 1.33), (0.01, 0.30, 0.15), mat("hlin", "#ffffff", 0.2, 0.0, emit="#ffffff", estr=160.0)))
        add(box("turn", (1.04, sy * 0.80, 1.60), (0.05, 0.28, 0.07), amber(6.0), bevel=0.015))
        add(box("fog", (1.18, sy * 0.62, 0.72), (0.04, 0.20, 0.10), lamp_lens(30.0), bevel=0.02))
    T.head = [V((1.1, 0.8, 1.33)), V((1.1, -0.8, 1.33))]

    # --- cab (exterior shell): flat raked windshield plane, flat doors, rounded corners and roof. glass panes lie ON the flat faces
    if cab:
        RC = 0.22
        def rr_ring(z, xf, xb, hw, r=RC, nc=6):
            pts = []
            def arc(cx, cy, a0, a1): return [V((cx + r * math.cos(math.radians(a)), cy + r * math.sin(math.radians(a)), z)) for a in [a0 + (a1 - a0) * k / nc for k in range(nc + 1)]]
            pts += arc(xf - r, -(hw - r), -90, 0)[::-1][::-1] if False else []
            # counter-clockwise from the front-right (y<0): front-right corner, front-left corner, back-left, back-right
            pts += arc(xf - r, -(hw - r), -90, 0)      # front right corner: goes from side (y=-hw) to front (x=xf)
            pts += arc(xf - r, (hw - r), 0, 90)        # front left
            pts += arc(xb + r, (hw - r), 90, 180)      # back left
            pts += arc(xb + r, -(hw - r), 180, 270)    # back right
            return pts
        XB = -4.35
        zs = [(1.10, -1.43, 1.23), (1.55, -1.45, 1.24), (1.90, -1.55, 1.24), (3.00, -1.55 - 0.352, 1.24), (3.14, -1.98, 1.16), (3.24, -2.06, 1.0), (3.285, -2.12, 0.8)]
        rings = [rr_ring(z, xf, XB, hw, r=(RC if z < 3.1 else 0.22 + (z - 3.1) * 0.5)) for z, xf, hw in zs]
        add(loft("cab", rings, [P], crease=50.0))
        rake = math.atan(0.32)
        for sy in (-1, 1):
            # windshield panes (rubber frame + glass), centre pillar between them
            add(box("windsurr", (-1.745 + 0.004, sy * 0.54, 2.485), (0.02, 1.08, 0.94), BK, rot=(0, rake, 0), bevel=0.01))
            add(box("wind", (-1.745 + 0.010, sy * 0.54, 2.485), (0.02, 1.0, 0.86), GL, rot=(0, rake, 0), bevel=0.01))
            # door: seams, window (rubber + glass), vent window, handle
            add(box("dsurr", (-2.28, sy * (1.24 + 0.004), 2.41), (1.25, 0.012, 0.74), BK, bevel=0.01))
            add(box("dglass", (-2.28, sy * (1.24 + 0.010), 2.41), (1.17, 0.012, 0.66), GL, bevel=0.01))
            add(box("pillar", (-2.0, sy * (1.24 + 0.012), 2.41), (0.05, 0.014, 0.66), BK))
            for xs in (-1.63, -2.95): add(box("seam", (xs, sy * (1.24 + 0.004), 1.95), (0.012, 0.012, 1.7), BK))
            add(box("seamb", (-2.3, sy * (1.24 + 0.004), 1.12), (1.32, 0.012, 0.012), BK))
            add(box("handle", (-2.75, sy * (1.24 + 0.03), 2.02), (0.17, 0.03, 0.035), CH, bevel=0.01)); add(box("lock", (-2.62, sy * (1.24 + 0.012), 2.02), (0.04, 0.02, 0.04), BK))
            # sleeper: side window, locker door lines, stripe
            add(box("ssurr", (-3.62, sy * (1.24 + 0.004), 2.55), (0.62, 0.012, 0.44), BK, bevel=0.01)); add(box("sglass", (-3.62, sy * (1.24 + 0.010), 2.55), (0.56, 0.012, 0.38), GL, bevel=0.008))
            add(box("cstripe", (-2.8, sy * (1.24 + 0.004), 1.62), (3.1, 0.012, 0.13), ST, bevel=0.004))
        add(box("sun", (-1.60 - 0.34, 0, 3.06), (0.42, 2.38, 0.07), BK, rot=(0, rake, 0), bevel=0.02))      # sun visor above the windshield
        # roof fairing (wind deflector) + marker lights
        add(box("fair", (-2.8, 0, 3.30), (1.7, 1.9, 0.22), P, bevel=0.1)); add(box("fairl", (-1.95, 0, 3.22), (0.35, 1.8, 0.09), P, rot=(0, -rake * 0.7, 0), bevel=0.04))
        for i in range(5): add(box("marker", (-1.86, (i - 2) * 0.26, 3.12), (0.06, 0.12, 0.06), amber(5.0), bevel=0.012))
        # mirrors (west-coast stainless on arms), steps, extenders
        for sy in (-1, 1):
            add(tube("marm", (-1.72, sy * 1.27, 2.7), (-1.62, sy * 1.55, 2.7), 0.02, CH, n=8)); add(tube("marm2", (-1.72, sy * 1.27, 2.05), (-1.62, sy * 1.55, 2.25), 0.02, CH, n=8))
            add(box("mirb", (-1.66, sy * 1.57, 2.45), (0.06, 0.20, 0.66), BK, bevel=0.025)); add(box("mir", (-1.628, sy * 1.57, 2.45), (0.03, 0.17, 0.62), mat("mirror", "#aeb8c2", 0.04, 1.0), bevel=0.012))
            for i, z in enumerate((0.58, 0.98)): add(box("step", (-2.05, sy * 1.22, z), (0.62, 0.26, 0.04), mat("stepm", "#9aa1a8", 0.4, 1.0, grime=0.5), bevel=0.01)); add(box("stepb", (-2.05, sy * 1.12, z - 0.14), (0.05, 0.05, 0.28), BK))
            add(tube("grab", (-1.68, sy * 1.28, 1.7), (-1.68, sy * 1.28, 2.55), 0.018, CH, n=8))
        # exhaust stacks behind the cab, chrome with brackets and angled caps
        for sy in (-1, 1):
            add(tube("stack", (-3.0, sy * 1.32, 1.1), (-3.0, sy * 1.32, 3.65), 0.075, CH, n=16))
            add(tube("stackcap", (-3.0, sy * 1.32, 3.62), (-3.03, sy * 1.32, 3.78), 0.075, CH, n=16, r2=0.03))
            add(box("shield", (-3.03, sy * 1.37, 2.0), (0.04, 0.22, 1.7), mat("shield", "#a9b0b8", 0.2, 1.0, grime=0.3), bevel=0.012))
            add(box("brk", (-3.0, sy * 1.28, 1.9), (0.12, 0.10, 0.04), BK))

    # --- fifth wheel -> trailer (fuel tanker)
    if tanker:
        TK = alum(); L = tank_len; x0 = -5.05; zc = 2.12
        hd = lambda t: math.sqrt(max(0.0, 1 - t * t))
        rings = []; N = 26
        for i in range(N + 1):
            u = i / N; xl = x0 - u * L
            end = min(u, 1 - u) * L   # distance from the nearest end: elliptical heads
            k = hd(max(0.0, 1 - end / 0.55)) if end < 0.55 else 1.0
            rings.append(ring_yz(xl, 0.0, zc, 1.20 * max(k, 0.05), 1.04 * max(k, 0.05), e=2.5, n=48))
        add(loft("tank", rings, [TK], crease=60.0))
        for i in range(1, 8):  # stiffener rings
            xr = x0 - 0.7 - i * (L - 1.4) / 8
            add(loft("band", [ring_yz(xr - 0.025, 0, zc, 1.215, 1.055, e=2.5, n=48), ring_yz(xr + 0.025, 0, zc, 1.215, 1.055, e=2.5, n=48)], [steel()], crease=60.0))
        for xm in (-6.4, -10.0, -13.6):  # manways and hatch rails
            add(revolve("manway", [(0.0, 0.38), (0.09, 0.36), (0.12, 0.30), (0.12, 0.0)], steel(), n=24, axis="z", c=(xm, 0, zc + 1.0), close=True))
            add(revolve("hatch", [(0.12, 0.28), (0.18, 0.24), (0.2, 0.0)], mat("hatch", "#dfe4ea", 0.2, 1.0), n=24, axis="z", c=(xm, 0, zc + 1.0), close=True))
        for sy in (-1, 1): add(tube("walkrail", (x0 - 0.6, sy * 0.42, zc + 1.16), (x0 - L + 0.6, sy * 0.42, zc + 1.16), 0.02, steel(), n=8))
        add(box("walk", (x0 - L / 2, 0, zc + 1.02), (L - 1.2, 0.5, 0.03), steel(), bevel=0.004))
        add(box("tdeck", (x0 + 0.1, 0, 1.30), (1.6, 1.8, 0.10), ST_, bevel=0.02))
        add(box("tbulk", (x0 - 0.15, 0, zc - 0.2), (0.12, 2.4, 2.1), mat("tbulk", "#1d1f22", 0.5, 0.6), bevel=0.06)) if False else None
        add(box("tbump", (x0 - L - 0.12, 0, 0.78), (0.12, 2.4, 0.28), mat("tbump", "#d9dde2", 0.25, 1.0), bevel=0.03))
        for sy in (-1, 1):   # red tail lamps, amber side markers, red marker strip along the lower edge, mud flaps
            add(box("tail", (x0 - L - 0.2, sy * 1.0, 1.05), (0.06, 0.34, 0.16), redlamp(5.0), bevel=0.02))
            for x in [x0 - 0.5 - i * 1.5 for i in range(8)]: add(box("sm", (x, sy * 1.21, 1.12), (0.12, 0.02, 0.05), amber(3.0) if x > x0 - 3 else redlamp(3.0)))
            add(box("tflap", (x0 - L + 0.9 - 1.3, sy * 1.0, 0.45), (0.02, 0.5, 0.5), mat("flap", "#0a0a0b", 0.8)))
        # trailer frame, landing gear (legs down), tandem axles
        add(box("tbeam", (x0 - L / 2 + 0.2, 0, 1.12), (L - 0.6, 0.55, 0.22), FR, bevel=0.01)); add(box("tbeam2", (x0 - L / 2 + 0.2, 0, 1.25), (L - 1.0, 1.6, 0.08), FR))
        for sy in (-1, 1): add(box("leg", (x0 - 1.2, sy * 0.95, 0.65), (0.14, 0.14, 1.2), mat("leg", "#c9462a", 0.5, 0.2, grime=0.5), bevel=0.01))
        t1 = axle(x0 - L + 1.35, True, trailer=True); t2 = axle(x0 - L + 2.65, True, trailer=True); T.trail = [t1, t2]
        add(box("tleaf", (x0 - L + 2.0, 0.55, 0.76), (1.9, 0.09, 0.12), mat("leaf", "#1e2023", 0.5, 0.6), bevel=0.01)); add(box("tleaf2", (x0 - L + 2.0, -0.55, 0.76), (1.9, 0.09, 0.12), mat("leaf", "#1e2023", 0.5, 0.6), bevel=0.01))
        T.length = L + 5.05 + 1.2

    # --- spin helper + bookkeeping
    T.parts = ps; T.wheels = [c for a in T.axles for c in a.children if c.name.startswith("w")]
    return T

def spin(T, angle):
    """roll every wheel (radians; positive = rolling forward, +x)"""
    for w in T.wheels: w.rotation_euler = (0, -angle, 0)
