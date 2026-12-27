# Procedural ice-road dump truck for the frozen-lake Short (shape and paint follow Arghya's red-truck reference) (Style V1.2: real-shaped models, never boxes).
# build(tag) -> Truck: long-nose US conventional tractor (long hood, chrome grille, raked windshield, sleeper, stacks, fuel tanks,
# tandem drive axles, fifth wheel) + fuel tanker trailer. Axes (metres): +x forward, +y left (driver side), +z up,
# origin on the ground below the FRONT axle. Wheels spin about y; every axle is an empty so the cutaway can bend them with the ice.
# Reference: photos of Kenworth W900/T800 and Peterbilt 389 sleepers and North American fuel tankers (winter-road haulers).
import math, os, random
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
def frame_m():             return mat("framem", "#17191c", 0.55, 0.3, grime=0.7)
def amber(s=3.0):          return mat("amber", "#ff9b1a", 0.2, 0.0, emit="#ff8a10", estr=s)
def redlamp(s=3.0):        return mat("redlamp", "#d01010", 0.2, 0.0, emit="#ff1a10", estr=s)

def glass():
    """real-looking window glass: dark, mirrors the sky, with road dust and salt gathered low and at the sides"""
    if "glass_real" in bpy.data.materials: return bpy.data.materials["glass_real"]
    m = bpy.data.materials.new("glass_real"); m.use_nodes = True; nt = m.node_tree; b = nt.nodes["Principled BSDF"]
    tc = nt.nodes.new("ShaderNodeTexCoord"); sp = nt.nodes.new("ShaderNodeSeparateXYZ"); nt.links.new(tc.outputs["Generated"], sp.inputs[0])
    geo = nt.nodes.new("ShaderNodeNewGeometry")
    low = _step(nt, _m(nt, "SUBTRACT", 0.45, sp.outputs["Z"], clamp=False), 0.0, 0.45)      # road spray settles along the bottom
    grit = _step(nt, _noise(nt, geo.outputs["Position"], 5, 6), 0.35, 0.8)
    dust = _m(nt, "ADD", _m(nt, "MULTIPLY", _m(nt, "MULTIPLY", low, grit), 0.6), _m(nt, "MULTIPLY", _noise(nt, geo.outputs["Position"], 2.3, 4), 0.05))
    nt.links.new(_mix(nt, dust, "#0a1117", "#a9a69c"), b.inputs["Base Color"])
    ro = nt.nodes.new("ShaderNodeMapRange"); ro.inputs["To Min"].default_value = 0.015; ro.inputs["To Max"].default_value = 0.55; nt.links.new(dust, ro.inputs["Value"]); nt.links.new(ro.outputs[0], b.inputs["Roughness"])
    b.inputs["IOR"].default_value = 1.52; b.inputs["Specular IOR Level"].default_value = 1.0; b.inputs["Coat Weight"].default_value = 1.0; b.inputs["Coat Roughness"].default_value = 0.01; b.inputs["Coat IOR"].default_value = 1.6
    return m

def lamp_lens(s=40.0):
    """a lit ribbed glass headlamp lens: glossy clear coat over rings and flutes of light"""
    name = f"lens{int(s)}"
    if name in bpy.data.materials: return bpy.data.materials[name]
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; b = nt.nodes["Principled BSDF"]
    tc = nt.nodes.new("ShaderNodeTexCoord")
    w = nt.nodes.new("ShaderNodeTexWave"); w.wave_type = "BANDS"; w.bands_direction = "Y"; w.inputs["Scale"].default_value = 14.0; nt.links.new(tc.outputs["Object"], w.inputs["Vector"])
    st = nt.nodes.new("ShaderNodeMapRange"); st.inputs["To Min"].default_value = s * 0.12; st.inputs["To Max"].default_value = s * 0.4; nt.links.new(w.outputs["Fac"], st.inputs["Value"])
    b.inputs["Base Color"].default_value = lin("#e8eef2"); b.inputs["Roughness"].default_value = 0.04; b.inputs["Coat Weight"].default_value = 1.0; b.inputs["Coat Roughness"].default_value = 0.01
    b.inputs["Emission Color"].default_value = lin("#fff0d0"); nt.links.new(st.outputs[0], b.inputs["Emission Strength"])
    return m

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
        rim = revolve("rim", [(-0.14 + off * 1.0, R_TIRE * 0.64), (-0.15 + off, R_TIRE * 0.60), (-0.06 + off, R_TIRE * 0.58), (0.10 + off, R_TIRE * 0.62), (0.15 + off, R_TIRE * 0.66)], mat("wheelred", "#a3160d", 0.22, 0.0, coat=1.0, grime=0.5), n=48, axis="y", close=True); put(rim, hub)
    # outer face plate, hub cap and nuts (face toward +y when side>0)
    s = side; yo = (0.17 if dual else 0.0) * s + 0.15 * s
    face = revolve("face", [(yo, R_TIRE * 0.60), (yo + 0.012 * s, R_TIRE * 0.58), (yo + 0.02 * s, R_TIRE * 0.40), (yo + 0.03 * s, R_TIRE * 0.30), (yo + 0.02 * s, R_TIRE * 0.0)], mat("wheelred", "#a3160d", 0.22, 0.0, coat=1.0, grime=0.5), n=48, axis="y", close=True); put(face, hub)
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

# ---------- worn glossy paint (look from Arghya's red-truck reference): coat on top, chips + rust on edges, road salt low down ----------
def _m(nt, op, a, b=None, clamp=True):
    n = nt.nodes.new("ShaderNodeMath"); n.operation = op; n.use_clamp = clamp
    for i, v in enumerate((a, b)):
        if v is None: continue
        if isinstance(v, (int, float)): n.inputs[i].default_value = v
        else: nt.links.new(v, n.inputs[i])
    return n.outputs[0]

def _step(nt, v, lo, hi):
    n = nt.nodes.new("ShaderNodeMapRange"); n.interpolation_type = "SMOOTHSTEP"; nt.links.new(v, n.inputs["Value"])
    n.inputs["From Min"].default_value = lo; n.inputs["From Max"].default_value = hi; return n.outputs[0]

def _noise(nt, vec, scale, detail=7.0):
    n = nt.nodes.new("ShaderNodeTexNoise"); n.inputs["Scale"].default_value = scale; n.inputs["Detail"].default_value = detail; nt.links.new(vec, n.inputs["Vector"]); return n.outputs["Fac"]

def _mix(nt, fac, a, b):
    n = nt.nodes.new("ShaderNodeMix"); n.data_type = "RGBA"
    for i, v in ((0, fac), (6, a), (7, b)):
        if isinstance(v, str): n.inputs[i].default_value = lin(v)
        elif isinstance(v, (int, float)): n.inputs[i].default_value = v
        else: nt.links.new(v, n.inputs[i])
    return n.outputs[2]

def weathered(name, color, faded, root, chips=1.0, dirt=1.0, rough=0.2):
    """glossy painted steel that has worked a few winters; coordinates follow the truck root so nothing swims when it drives"""
    if name in bpy.data.materials: return bpy.data.materials[name]
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; b = nt.nodes["Principled BSDF"]
    tc = nt.nodes.new("ShaderNodeTexCoord"); tc.object = root; P = tc.outputs["Object"]
    col = _mix(nt, _step(nt, _noise(nt, P, 0.9, 5), 0.44, 0.72), color, faded)
    bev = nt.nodes.new("ShaderNodeBevel"); bev.samples = 4; bev.inputs["Radius"].default_value = 0.035
    geo = nt.nodes.new("ShaderNodeNewGeometry"); dot = nt.nodes.new("ShaderNodeVectorMath"); dot.operation = "DOT_PRODUCT"
    nt.links.new(bev.outputs["Normal"], dot.inputs[0]); nt.links.new(geo.outputs["Normal"], dot.inputs[1])
    edge = _step(nt, _m(nt, "SUBTRACT", 1.0, dot.outputs["Value"]), 0.004, 0.06)
    fine = _noise(nt, P, 17, 8); patch = _noise(nt, P, 2.6, 5)
    speck = _m(nt, "MULTIPLY", _step(nt, patch, 0.60, 0.68), _step(nt, fine, 0.56, 0.62))
    chip = _m(nt, "MULTIPLY", _m(nt, "MAXIMUM", _m(nt, "MULTIPLY", edge, _step(nt, fine, 0.50, 0.58)), speck), chips)
    rust = _m(nt, "MULTIPLY", _m(nt, "MAXIMUM", _m(nt, "MULTIPLY", edge, _step(nt, fine, 0.40, 0.52)), _m(nt, "MULTIPLY", _step(nt, patch, 0.57, 0.66), _step(nt, fine, 0.49, 0.58))), chips)
    col = _mix(nt, rust, col, "#7c3512"); col = _mix(nt, chip, col, "#2b211c")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ"); nt.links.new(P, sep.inputs[0])
    low = _step(nt, _m(nt, "SUBTRACT", 1.75, sep.outputs["Z"], clamp=False), 0.0, 1.05)
    salt = _m(nt, "MULTIPLY", _m(nt, "MULTIPLY", low, _step(nt, _noise(nt, P, 5.5, 9), 0.40, 0.68)), 0.8 * dirt)
    col = _mix(nt, salt, col, "#b4ab9c"); nt.links.new(col, b.inputs["Base Color"])
    dull = _m(nt, "MAXIMUM", chip, salt)
    nt.links.new(_m(nt, "ADD", rough, _m(nt, "MULTIPLY", dull, 0.55)), b.inputs["Roughness"])
    nt.links.new(_m(nt, "SUBTRACT", 1.0, dull), b.inputs["Coat Weight"]); b.inputs["Coat Roughness"].default_value = 0.035
    nt.links.new(_m(nt, "MULTIPLY", chip, 0.6), b.inputs["Metallic"])
    return m

def lettering_png(path):
    """the door sign: a made-up company (never a real brand)"""
    from PIL import Image, ImageDraw, ImageFont
    W, H = 1200, 860; im = Image.new("RGBA", (W, H), (0, 0, 0, 0)); cream, line = (244, 222, 168, 255), (52, 18, 8, 255)
    F = lambda n: ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf", n)
    def arch(text, cy, R, size):
        f = F(size); widths = [f.getlength(c) + size * 0.08 for c in text]; a = -sum(widths) / 2 / R
        for c, w in zip(text, widths):
            a += w / 2 / R; g = Image.new("RGBA", (size * 2, size * 2), (0, 0, 0, 0))
            ImageDraw.Draw(g).text((size, size), c, font=f, fill=cream, anchor="mm", stroke_width=size // 14, stroke_fill=line)
            g = g.rotate(-math.degrees(a), resample=Image.BICUBIC)
            im.alpha_composite(g, (int(W / 2 + R * math.sin(a) - size), int(cy + R * (1 - math.cos(a)) - size))); a += w / 2 / R
    arch("FROSTLINE", 150, 1150, 138)
    d = ImageDraw.Draw(im)
    for k, y in enumerate((382, 440, 498)):
        for x0, x1 in ((40 + k * 60, 420), (780, 1160 - k * 60)):
            d.rounded_rectangle((x0, y, x1, y + 30), 15, fill=cream, outline=line, width=6)
    d.ellipse((430, 270, 770, 610), fill=(128, 22, 14, 255), outline=cream, width=22); d.text((600, 440), "40", font=F(170), fill=cream, anchor="mm", stroke_width=8, stroke_fill=line)
    d.text((600, 720), "ICE HAULING", font=F(104), fill=cream, anchor="mm", stroke_width=8, stroke_fill=line)
    im.save(path); return path

def badge_png(path):
    """the maker's badge on the hood"""
    from PIL import Image, ImageDraw, ImageFont
    im = Image.new("RGBA", (900, 140), (0, 0, 0, 0)); ImageDraw.Draw(im).text((450, 70), "Frostline", font=ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf", 118), fill=(236, 240, 244, 255), anchor="mm", stroke_width=6, stroke_fill=(40, 12, 6, 255))
    im = im.transform(im.size, Image.AFFINE, (1, 0.25, -17, 0, 1, 0), resample=Image.BICUBIC)   # slant it like a script badge
    im.save(path)

def sign_mat(root, name, make):
    if name in bpy.data.materials: return bpy.data.materials[name]
    path = os.path.expanduser(f"~/.cache/ice_gen/{name}.png"); os.makedirs(os.path.dirname(path), exist_ok=True); make(path)
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; b = nt.nodes["Principled BSDF"]
    t = nt.nodes.new("ShaderNodeTexImage"); t.image = bpy.data.images.load(path, check_existing=True); t.extension = "CLIP"
    tc = nt.nodes.new("ShaderNodeTexCoord"); tc.object = root
    wear = _m(nt, "SUBTRACT", 1.0, _m(nt, "MULTIPLY", _step(nt, _noise(nt, tc.outputs["Object"], 2.6, 5), 0.58, 0.68), _step(nt, _noise(nt, tc.outputs["Object"], 17, 8), 0.50, 0.60)))
    nt.links.new(_m(nt, "MULTIPLY", t.outputs["Alpha"], wear), b.inputs["Alpha"])
    nt.links.new(t.outputs["Color"], b.inputs["Base Color"]); nt.links.new(t.outputs["Color"], b.inputs["Emission Color"])
    b.inputs["Emission Strength"].default_value = 0.22; b.inputs["Roughness"].default_value = 0.3; b.inputs["Coat Weight"].default_value = 0.6
    return m

def sign(root, name, make, sy, xs, zs, ay):
    """painted lettering on a side panel, reading the right way round from outside (sy = +1 driver's side, -1 other side)"""
    y = sy * ay; xa, xb = xs if sy > 0 else xs[::-1]; za, zb = zs
    me = bpy.data.meshes.new(name); me.from_pydata([(xa, y, za), (xb, y, za), (xb, y, zb), (xa, y, zb)], [], [(0, 1, 2, 3)])
    l = me.uv_layers.new(name="UVMap")
    for i, uv in enumerate(((0, 0), (1, 0), (1, 1), (0, 1))): l.data[i].uv = uv
    me.materials.append(sign_mat(root, name, make)); o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o); return o

def dump_body(tag, root, add, CH, BK):
    """steel tipper body: flared ribbed sides, headboard with cab protector, tailgate, heaped gravel"""
    OR = weathered("orange" + tag, "#b85404", "#d07808", root, chips=1.0, dirt=0.55, rough=0.3)
    X0, X1 = -3.45, -7.55; L = X0 - X1; xm = (X0 + X1) / 2
    add(box("dfloor", (xm, 0, 1.46), (L, 2.36, 0.12), OR, bevel=0.02))
    add(box("dsub", (xm, 0, 1.27), (L - 0.2, 1.1, 0.26), frame_m(), bevel=0.02))
    for sy in (-1, 1):
        rx = (-sy * 0.092, 0, 0)
        add(box("dside", (xm, sy * 1.23, 2.12), (L, 0.08, 1.34), OR, rot=rx, bevel=0.015))
        add(box("dtop", (xm, sy * 1.31, 2.80), (L + 0.1, 0.16, 0.13), OR, bevel=0.035))
        add(box("dlow", (xm, sy * 1.20, 1.50), (L, 0.14, 0.14), OR, bevel=0.03))
        for i in range(8): add(box("drib", (X0 - 0.2 - i * (L - 0.4) / 7, sy * 1.29, 2.13), (0.11, 0.09, 1.24), OR, rot=rx, bevel=0.02))
        for i in range(30): add(tube("drivet", (X0 - 0.1 - i * (L - 0.2) / 29, sy * 1.385, 2.80), (X0 - 0.1 - i * (L - 0.2) / 29, sy * 1.40, 2.80), 0.018, steel(), n=8))
        add(tube("ram", (-3.34, sy * 0.95, 1.15), (-3.36, sy * 0.95, 2.45), 0.07, CH, n=14)); add(tube("ramb", (-3.34, sy * 0.95, 1.1), (-3.35, sy * 0.95, 1.8), 0.095, steel(), n=14))
        add(box("tail", (X1 - 0.12, sy * 0.95, 1.15), (0.06, 0.34, 0.16), redlamp(5.0), bevel=0.02))
        add(box("mflap", (X1 + 0.3, sy * 1.0, 0.55), (0.03, 0.55, 0.60), mat("flap", "#0a0a0b", 0.8)))
    add(box("dhead", (X0 + 0.02, 0, 2.45), (0.10, 2.52, 2.05), OR, bevel=0.025))
    add(box("canopy", (-3.0, 0, 3.52), (1.05, 2.58, 0.09), OR, rot=(0, -0.05, 0), bevel=0.02))
    for sy in (-1, 1): add(box("canlip", (-3.0, sy * 1.27, 3.46), (1.05, 0.07, 0.15), OR, rot=(0, -0.05, 0), bevel=0.02))
    add(box("tgate", (X1, 0, 2.14), (0.12, 2.66, 1.42), OR, bevel=0.03))
    add(box("rbump", (X1 - 0.05, 0, 0.90), (0.14, 2.3, 0.18), frame_m(), bevel=0.02))
    # gravel: a heaped surface plus loose stones on it
    g = mat("gravel", "#4a423a", 0.92, 0.0, grime=0.8); rng = random.Random(3); nx, ny = 34, 18
    def hz(u, v): return 2.62 + 0.52 * math.sin(math.pi * min(1, max(0, u))) ** 0.6 * (1 - (2 * v - 1) ** 2) + 0.05 * math.sin(u * 41 + v * 7) * math.sin(v * 29 - u * 11)
    rows = [[V((X0 - 0.1 - (L - 0.2) * i / (nx - 1), -1.2 + 2.4 * j / (ny - 1), hz(i / (nx - 1), j / (ny - 1)) + rng.uniform(-0.035, 0.035))) for j in range(ny)] for i in range(nx)]
    add(loft("heap", rows, [g], closed=False, crease=30.0))
    bm = bmesh.new()
    for i in range(420):
        u, v = rng.random(), rng.random(); r = rng.uniform(0.035, 0.11)
        ret = bmesh.ops.create_icosphere(bm, subdivisions=1, radius=r, matrix=Matrix.Translation((X0 - 0.1 - (L - 0.2) * u, -1.18 + 2.36 * v, hz(u, v) + r * 0.3)) @ Matrix.Rotation(rng.uniform(0, 6.3), 4, (rng.random(), rng.random(), rng.random() + 0.1)))
        for q in ret["verts"]: q.co += Vector((rng.uniform(-r, r), rng.uniform(-r, r), rng.uniform(-r, r))) * 0.3
    me = bpy.data.meshes.new("stones"); bm.to_mesh(me); bm.free(); me.materials.append(g); o = bpy.data.objects.new("stones", me); bpy.context.scene.collection.objects.link(o); add(o)

# ---------- the tractor ----------
class Truck: pass

def build(tag="t", body="#a81a10", cab=True, load=True):
    sc = bpy.context.scene; T = Truck(); T.tag = tag
    root = bpy.data.objects.new("truck" + tag, None); sc.collection.objects.link(root); T.root = root
    P = weathered("red" + tag, body, "#c4361c", root, dirt=0.4); ST = weathered("cream" + tag, "#e6d3a0", "#d8c48c", root, chips=0.8); CH = chrome(); BK = blackp(); ST_ = steel(); GL = glass(); FR = frame_m()
    ps = []
    def add(o): put(o, root); ps.append(o); return o

    # --- frame rails, cross members, fifth wheel, air tanks, driveline, fuel tanks
    for sy in (-1, 1):
        add(box("rail", (-3.15, sy * 0.46, 0.98), (8.3, 0.1, 0.30), FR, bevel=0.012))
        add(box("railin", (-3.15, sy * 0.40, 0.98), (8.3, 0.02, 0.22), mat("railin", "#2a2d31", 0.6)))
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
    add(box("bumper", (1.22, 0, 0.62), (0.22, 2.40, 0.34), weathered("bump" + tag, "#9aa0a8", "#868c94", root, chips=0.6, dirt=0.7, rough=0.18), bevel=0.05))
    add(box("bumperl", (1.16, 0, 0.45), (0.12, 2.3, 0.1), BK, bevel=0.02))
    for sy in (-1, 1): add(box("bumpend", (1.12, sy * 1.2, 0.62), (0.3, 0.16, 0.34), P, bevel=0.06))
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
    for sy in (-1, 1):  # louvred side vents, chrome trim line and the maker's badge
        hw = lambda x: 0.72 - 0.0615 * x
        add(box("vent", (-0.68, sy * (hw(-0.68) - 0.001), 1.62), (1.12, 0.012, 0.50), BK, rot=(0, 0, -sy * 0.0615), bevel=0.004))
        for i in range(13):
            x = -0.17 - i * 0.085; add(box("louvre", (x, sy * (hw(x) + 0.014), 1.62), (0.042, 0.022, 0.46), P, rot=(0, 0, -sy * 0.0615), bevel=0.008))
        add(box("trim", (-0.3, sy * (hw(-0.3) + 0.012), 1.93), (2.3, 0.016, 0.035), CH, rot=(0, 0, -sy * 0.0615), bevel=0.005))
        add(sign(root, "badge", badge_png, sy, (0.12, -0.92), (1.96, 2.12), hw(-0.4) + 0.012))
    # hood ornament + air horn
    add(tube("orn", (0.98, 0, 2.00), (1.02, 0, 2.09), 0.02, CH, n=8))
    # fenders over the front wheels: half-pipe arch (black glossy) with a chrome trim lip, mud flaps
    for sy in (-1, 1):
        arch = []
        for k in range(15):
            th = math.radians(-14 + 208 * k / 14); rr_ = R_TIRE + 0.10
            arch.append([V((-(rr_ + d) * math.cos(th), sy * y, R_TIRE + (rr_ + d) * math.sin(th) * 0.95)) for y, d in ((0.64, 0.0), (0.76, 0.07), (0.96, 0.12), (1.13, 0.09), (1.21, -0.01), (1.20, -0.06))])
        add(loft("fender", arch, [P], closed=False, crease=60.0))
        add(box("flap", (-0.78, sy * 1.0, 0.42), (0.02, 0.5, 0.45), mat("flap", "#0a0a0b", 0.8)))
    # round headlights in chrome pods beside the grille, amber marker on top
    for sy in (-1, 1):
        c = (0.84, sy * 0.90, 1.42)
        add(tube("hstalk", (0.84, sy * 0.58, 1.34), (0.84, sy * 0.82, 1.40), 0.035, CH, n=10)); add(tube("hfoot", (0.84, sy * 0.90, 1.10), (0.84, sy * 0.90, 1.34), 0.04, P, n=10))
        add(revolve("hpod", [(-0.24, 0.0), (-0.21, 0.07), (-0.10, 0.14), (0.04, 0.17), (0.11, 0.17), (0.13, 0.145)], CH, n=32, axis="x", c=c, close=True))
        add(revolve("hlens", [(0.12, 0.145), (0.15, 0.11), (0.165, 0.06), (0.17, 0.0)], lamp_lens(28.0), n=32, axis="x", c=c, close=True))
        add(box("turn", (0.86, sy * 0.90, 1.62), (0.12, 0.09, 0.07), amber(5.0), bevel=0.03))
        add(box("fog", (1.34, sy * 0.62, 0.62), (0.04, 0.20, 0.10), lamp_lens(30.0), bevel=0.02))
    T.head = [V((1.0, 0.90, 1.42)), V((1.0, -0.90, 1.42))]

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
        XB = -3.0
        zs = [(1.10, -1.43, 1.23), (1.55, -1.45, 1.24), (1.90, -1.55, 1.24), (3.00, -1.55 - 0.352, 1.24), (3.14, -1.98, 1.16), (3.24, -2.06, 1.0), (3.285, -2.12, 0.8)]
        rings = [rr_ring(z, xf, XB, hw, r=(RC if z < 3.1 else 0.22 + (z - 3.1) * 0.5)) for z, xf, hw in zs]
        co = add(loft("cab", rings, [P], crease=50.0)) or ps[-1]; co.data.materials.append(ST)
        for pl in co.data.polygons:
            if pl.center.z > 2.97: pl.material_index = 1
        rake = math.atan(0.32)
        for sy in (-1, 1):
            # windshield panes (rubber frame + glass), centre pillar between them
            add(box("windsurr", (-1.745 + 0.004, sy * 0.54, 2.485), (0.02, 1.08, 0.94), BK, rot=(0, rake, 0), bevel=0.01))
            add(box("wind", (-1.745 + 0.010, sy * 0.54, 2.485), (0.02, 1.0, 0.86), GL, rot=(0, rake, 0), bevel=0.01))
            foot = V((-1.745 + 0.030 + 0.14, sy * 0.30, 2.08)); tip = V((-1.745 + 0.030 - 0.02, sy * 0.78, 2.50))   # wiper arm and blade lying on the glass
            add(tube("wiperarm", foot, tip, 0.012, BK, n=6)); add(tube("wiper", tip + V((0.05, -sy * 0.20, -0.14)), tip + V((-0.05, sy * 0.10, 0.14)), 0.014, BK, n=6))
            # door: seams, window (rubber + glass), vent window, handle
            add(box("dsurr", (-2.28, sy * (1.24 + 0.004), 2.41), (1.25, 0.012, 0.74), BK, bevel=0.01))
            add(box("dglass", (-2.28, sy * (1.24 + 0.010), 2.41), (1.17, 0.012, 0.66), GL, bevel=0.01))
            add(box("pillar", (-2.0, sy * (1.24 + 0.012), 2.41), (0.05, 0.014, 0.66), BK))
            for xs in (-1.63, -2.95): add(box("seam", (xs, sy * (1.24 + 0.008), 1.95), (0.018, 0.012, 1.7), BK))
            add(box("seamb", (-2.3, sy * (1.24 + 0.004), 1.12), (1.32, 0.012, 0.012), BK))
            add(box("handle", (-2.75, sy * (1.24 + 0.03), 2.02), (0.17, 0.03, 0.035), CH, bevel=0.01)); add(box("lock", (-2.62, sy * (1.24 + 0.012), 2.02), (0.04, 0.02, 0.04), BK))
            for zz, hh, xf in ((2.01, 0.07, -1.74), (1.12, 0.09, -1.66), (2.90, 0.07, -2.08)): add(box("cstripe", ((xf - 2.82) / 2, sy * (1.24 + 0.006), zz), (xf + 2.82, 0.014, hh), ST, bevel=0.004))
            add(sign(root, "door", lettering_png, sy, (-1.69, -2.89), (1.13, 1.99), 1.24 + 0.022))
            for i in range(8): add(tube("rivet", (-2.1 - i * 0.104, sy * 1.245, 2.97), (-2.1 - i * 0.104, sy * 1.262, 2.97), 0.014, CH, n=8))
        add(box("sun", (-1.60 - 0.34, 0, 3.06), (0.42, 2.38, 0.07), BK, rot=(0, rake, 0), bevel=0.02))      # sun visor above the windshield
        # flat cream roof with a row of amber marker lamps
        for i in range(5): add(box("marker", (-1.86, (i - 2) * 0.26, 3.12), (0.06, 0.12, 0.06), amber(5.0), bevel=0.012))
        # mirrors (west-coast stainless on arms), steps, extenders
        for sy in (-1, 1):
            add(tube("marm", (-1.72, sy * 1.27, 2.7), (-1.62, sy * 1.55, 2.7), 0.02, CH, n=8)); add(tube("marm2", (-1.72, sy * 1.27, 2.05), (-1.62, sy * 1.55, 2.25), 0.02, CH, n=8))
            add(box("mirb", (-1.66, sy * 1.57, 2.45), (0.06, 0.20, 0.66), BK, bevel=0.025)); add(box("mir", (-1.628, sy * 1.57, 2.45), (0.03, 0.17, 0.62), mat("mirror", "#aeb8c2", 0.04, 1.0), bevel=0.012))
            for i, z in enumerate((0.58, 0.98)): add(box("step", (-2.05, sy * 1.22, z), (0.62, 0.26, 0.04), mat("stepm", "#9aa1a8", 0.4, 1.0, grime=0.5), bevel=0.01)); add(box("stepb", (-2.05, sy * 1.12, z - 0.14), (0.05, 0.05, 0.28), BK))
            add(tube("grab", (-1.68, sy * 1.28, 1.7), (-1.68, sy * 1.28, 2.55), 0.018, CH, n=8))
        # exhaust stacks behind the cab: chrome, heat shields, tips bent back
        for sy in (-1, 1):
            add(tube("stack", (-3.18, sy * 1.14, 1.1), (-3.18, sy * 1.14, 3.62), 0.085, CH, n=16))
            add(tube("stackcap", (-3.18, sy * 1.14, 3.60), (-3.36, sy * 1.14, 3.86), 0.085, CH, n=16, r2=0.085))
            add(box("shield", (-3.18, sy * 1.23, 2.1), (0.19, 0.04, 1.5), mat("shield", "#a9b0b8", 0.2, 1.0, grime=0.3), bevel=0.012))
            add(box("brk", (-3.1, sy * 1.14, 1.9), (0.14, 0.10, 0.04), BK))

    # --- loaded dump body
    T.trail = []; T.length = 9.0
    if load: dump_body(tag, root, add, CH, BK)

    # --- spin helper + bookkeeping
    T.parts = ps; T.wheels = [c for a in T.axles for c in a.children if c.name.startswith("w")]
    return T

def spin(T, angle):
    """roll every wheel (radians; positive = rolling forward, +x)"""
    for w in T.wheels: w.rotation_euler = (0, -angle, 0)

if __name__ == "__main__":   # python truck.py out.blend  -> reusable file: collection "IceRoadDumpTruck" (marked as asset), textures packed
    import sys
    bpy.ops.wm.read_factory_settings(use_empty=True)
    T = build("a"); T.root.name = "IceRoadDumpTruck"
    col = bpy.data.collections.new("IceRoadDumpTruck"); bpy.context.scene.collection.children.link(col)
    for o in list(bpy.data.objects):
        for c in list(o.users_collection): c.objects.unlink(o)
        col.objects.link(o)
    col.asset_mark(); bpy.ops.file.pack_all()
    bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(sys.argv[1]), compress=True)
    print("SAVED", sys.argv[1], len(col.objects), "objects")
