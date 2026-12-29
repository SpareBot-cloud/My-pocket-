# The mountain for the Pilatus Short: a pale limestone face above the line, a rubble wall under it, a steep grass-and-scree slope below, masts and
# contact wire, and far off the valley with its lake and blue ranges (Arghya's photos 2, 3, 5 and 8).
# Axes (metres, WORLD frame): +X along the line on the map (uphill), +Y out over the valley (camera side), +Z up. Rail top runs at Z = GRADE * X.
# The rock face stands at Y < -2, the drop starts at Y > +0.8. place(obj) puts something built in the TRACK frame of pilatus.py on the line.
import os, sys, math, random
import numpy as np
import bpy, bmesh
from mathutils import Vector, Matrix, noise
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import jetscene as JS, pilatus as P
from jet import mat, box, tube, finish, V, lin

smooth = lambda v: (lambda t: t * t * (3 - 2 * t))(min(1.0, max(0.0, v)))
zt = lambda x: P.GRADE * x
M_TRACK = Matrix.Rotation(-P.SLOPE, 4, "Y")
T = lambda p: M_TRACK @ V(p)                      # track frame -> world
def fb(x, y, z, o=5): return noise.fractal(V((x, y, z)), 0.9, 2.1, o, noise_basis="PERLIN_ORIGINAL")
def rg(x, y, z, o=5): return noise.ridged_multi_fractal(V((x, y, z)), 0.9, 2.1, o, 1.0, 2.0, noise_basis="PERLIN_ORIGINAL")
def link(o): bpy.context.scene.collection.objects.link(o); return o
def grid(name, pts, nx, ny, m):
    me = bpy.data.meshes.new(name); idx = np.arange(nx * ny).reshape(ny, nx); f = np.stack([idx[:-1, :-1], idx[:-1, 1:], idx[1:, 1:], idx[1:, :-1]], -1).reshape(-1, 4)
    me.from_pydata(pts, [], f.tolist()); me.polygons.foreach_set("use_smooth", np.ones(len(me.polygons), bool)); me.materials.append(m); me.update(); return link(bpy.data.objects.new(name, me))

# ---------- materials ----------
def _img(nt, vec, folder, kind, cs):
    n = nt.nodes.new("ShaderNodeTexImage"); n.image = bpy.data.images.load(os.path.join(JS.PH, folder, kind + ".jpg"), check_existing=True); n.image.colorspace_settings.name = cs; n.projection = "BOX"; n.projection_blend = 0.35; nt.links.new(vec, n.inputs["Vector"]); return n.outputs["Color"]
def _scaled(nt, vec, s, rot=(0, 0, 0)):
    mp = nt.nodes.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (1 / s,) * 3; mp.inputs["Rotation"].default_value = rot; nt.links.new(vec, mp.inputs["Vector"]); return mp.outputs[0]
def _mul(nt, a, b):
    n = nt.nodes.new("ShaderNodeMix"); n.data_type = "RGBA"; n.blend_type = "MULTIPLY"; n.inputs[0].default_value = 1.0
    for s, i in ((a, 6), (b, 7)):
        if isinstance(s, tuple): n.inputs[i].default_value = s
        else: nt.links.new(s, n.inputs[i])
    return n.outputs[2]
def _grey(nt, c, sat, val): h = nt.nodes.new("ShaderNodeHueSaturation"); h.inputs["Saturation"].default_value = sat; h.inputs["Value"].default_value = val; nt.links.new(c, h.inputs["Color"]); return h.outputs[0]

def rock_grass(name, grass=(0.62, 0.80), rock_val=1.0, scree=0.0, tile=5.0):
    """pale weathered limestone (two photo rocks at two sizes, dark cracks, ochre stains) with alpine turf wherever the ground is flat enough to hold it"""
    if name in bpy.data.materials: return bpy.data.materials[name]
    m = bpy.data.materials.new(name); m.use_nodes = True; nt, b, out = P._nodes(m); g = nt.nodes.new("ShaderNodeNewGeometry"); pos = g.outputs["Position"]
    a = _img(nt, _scaled(nt, pos, tile, (0.3, 0.1, 0.2)), "rock_face_03", "Diffuse", "sRGB"); c = _img(nt, _scaled(nt, pos, tile * 2.7, (0.1, 0.5, 0.7)), "marble_cliff_01", "Diffuse", "sRGB")
    a, c = _grey(nt, a, 0.35, 1.75), _grey(nt, c, 0.35, 1.25); n1 = P._noise(nt, pos, 0.16, 6); n2 = P._noise(nt, pos, 0.75, 7)
    rock = P._mix(nt, P._rng(nt, n1, 0.42, 0.58), a, c); rock = _mul(nt, rock, (0.90 * rock_val, 0.89 * rock_val, 0.86 * rock_val, 1))
    crack = P._rng(nt, g.outputs["Pointiness"], 0.40, 0.50, 0.30, 1.0); rock = _mul(nt, rock, P._mix(nt, crack, (0.16, 0.15, 0.15, 1), (1, 1, 1, 1)))
    rock = P._mix(nt, P._rng(nt, n2, 0.60, 0.78, 0.0, 0.45), rock, lin("#8d7650"))
    if scree: rock = P._mix(nt, P._rng(nt, n1, 0.50, 0.62, 0.0, scree), rock, _grey(nt, _img(nt, _scaled(nt, pos, 2.2), "rocky_gravel", "Diffuse", "sRGB"), 0.3, 1.5))
    tf = _grey(nt, _img(nt, _scaled(nt, pos, 2.6, (0, 0, 0.5)), "sparse_grass", "Diffuse", "sRGB"), 0.8, 1.7); tf = _mul(nt, tf, P._mix(nt, n2, (0.50, 0.86, 0.26, 1), (0.92, 1.12, 0.42, 1)))
    sp = nt.nodes.new("ShaderNodeSeparateXYZ"); nt.links.new(g.outputs["Normal"], sp.inputs[0]); ad = nt.nodes.new("ShaderNodeMath"); ad.operation = "MULTIPLY_ADD"; ad.inputs[1].default_value = 0.55; nt.links.new(n2, ad.inputs[0]); nt.links.new(sp.outputs["Z"], ad.inputs[2])
    gm = P._rng(nt, ad.outputs[0], grass[0] + 0.27, grass[1] + 0.27); nt.links.new(P._mix(nt, gm, rock, tf), b.inputs["Base Color"]); b.inputs["Roughness"].default_value = 0.88; b.inputs["Specular IOR Level"].default_value = 0.25
    nm = P._n(nt, "ShaderNodeNormalMap", Strength=1.1); nt.links.new(_img(nt, _scaled(nt, pos, tile, (0.3, 0.1, 0.2)), "rock_face_03", "nor_gl", "Non-Color"), nm.inputs["Color"])
    bp = P._n(nt, "ShaderNodeBump", Strength=0.75, Distance=0.12); bw = nt.nodes.new("ShaderNodeRGBToBW"); nt.links.new(rock, bw.inputs[0]); nt.links.new(bw.outputs[0], bp.inputs["Height"]); nt.links.new(nm.outputs[0], bp.inputs["Normal"]); nt.links.new(bp.outputs[0], b.inputs["Normal"]); return m

def stone_wall():
    """the grey rubble wall that carries the line: photo stones, greyed, stained dark near the top"""
    if "pwall" in bpy.data.materials: return bpy.data.materials["pwall"]
    m = bpy.data.materials.new("pwall"); m.use_nodes = True; nt, b, out = P._nodes(m); pos = nt.nodes.new("ShaderNodeNewGeometry").outputs["Position"]; v = _scaled(nt, pos, 2.6)
    c = _grey(nt, _img(nt, v, "old_stone_wall", "Diffuse", "sRGB"), 0.45, 1.35); n = P._noise(nt, pos, 0.5, 6); c = _mul(nt, c, P._mix(nt, P._rng(nt, n, 0.35, 0.7), (0.55, 0.54, 0.50, 1), (1.05, 1.02, 0.96, 1)))
    nt.links.new(c, b.inputs["Base Color"]); b.inputs["Roughness"].default_value = 0.9; nm = P._n(nt, "ShaderNodeNormalMap", Strength=1.5); nt.links.new(_img(nt, v, "old_stone_wall", "nor_gl", "Non-Color"), nm.inputs["Color"]); nt.links.new(nm.outputs[0], b.inputs["Normal"]); return m

# ---------- the slope the line runs across ----------
wall_h = lambda x: 1.9 + 1.5 * smooth(0.5 + 0.9 * fb(x * 0.045, 3.1, 0.0, 2)) + 0.25 * fb(x * 0.5, 0.0, 4.0, 2)
def slope_z(x, y):
    """ground height on the valley side (y > 0.8)"""
    d = y - 0.8; return zt(x) - 0.36 - wall_h(x) - d * (0.62 + 0.10 * fb(x * 0.03, y * 0.03, 1.0, 2)) + 1.3 * fb(x * 0.09, y * 0.09, 7.0, 4) * smooth(d / 4) + 0.30 * abs(fb(x * 0.5, y * 0.5, 2.0, 4))

def cliff(x0=-28, x1=62, H=58, step=0.24, tunnel=None):
    xs = np.arange(x0, x1, step); hs = [-0.42]; ys = [-0.92]
    for y in (-1.2, -1.5, -1.8): ys.append(y); hs.append(-0.42)
    h = -0.42
    while h < H: h += step * (1.0 + 0.035 * max(0, h)); hs.append(h); ys.append(-1.95 - 0.40 * (h + 0.42))
    pts = []
    for y, h in zip(ys, hs):
        a = smooth((h + 0.3) / 3.0)
        for x in xs:
            x = float(x); z = zt(x) + h; q = (x + 0.9 * z * 0.55, y, z - 0.55 * x)                          # beds of rock run down across the face, as in the photos
            big = rg(q[0] * 0.055, q[1] * 0.10, q[2] * 0.13, 5) - 1.0; mid = rg(q[0] * 0.22, q[1] * 0.4, q[2] * 0.42 + 9, 4) - 1.0; fin = fb(q[0] * 1.1, q[1] * 1.5, q[2] * 1.7, 4)
            d = a * (2.3 * big + 0.85 * mid + 0.20 * fin) - 2.2 * a * smooth(fb(x * 0.05, 1.0, z * 0.05, 2) - 0.1); yy, zz = y + 0.92 * d, z + 0.39 * d
            if -0.41 < h < 6: yy = min(yy, -1.72 - 0.12 * max(0, h))                                                # keep the rock clear of the cars
            pts.append((x, yy, zz + (0.05 * fb(x * 2, y * 2, 0, 3) if h < 0 else 0)))
    return grid("cliff", pts, len(xs), len(ys), rock_grass("limestone"))

def below(x0=-28, x1=62, depth=60, step=0.26):
    xs = np.arange(x0, x1, step); ys = [0.80]
    while ys[-1] < depth: ys.append(ys[-1] + step * (1 + 0.05 * (ys[-1] - 0.8)))
    return grid("below", [(float(x), y, slope_z(float(x), y)) for y in ys for x in xs], len(xs), len(ys), rock_grass("turfslope", grass=(0.40, 0.62), scree=0.75, tile=3.4))

def wall(x0=-28, x1=62):
    """rubble face with real relief, topped by slightly uneven coping blocks; tarred bed between them"""
    xs = np.arange(x0, x1, 0.16); hs = np.linspace(-0.38, -4.4, 30); pts = [(float(x), 0.74 + 0.05 * (-h * 0.35) + 0.035 * fb(x * 2.4, h * 3.0, 0.0, 3), zt(float(x)) + float(h)) for h in hs for x in xs]; grid("wallface", pts, len(xs), len(hs), stone_wall())
    cp = JS.tex_mat("coping", "concrete_wall_007", 1.6, box_map=True, tint="#bdb8ad", normal=1.4); bed = JS.tex_mat("tarbed", "gray_rocks", 0.8, box_map=True, tint="#a8a6a0", normal=1.5, sat=0.3); rng = random.Random(4); out = []; c = 1 / math.cos(P.SLOPE); s = x0 * c
    out.append(box("bed", ((x0 + x1) / 2 * c, 0, -0.245), ((x1 - x0) * c, 1.26, 0.10), bed))
    while s < x1 * c:
        w = rng.uniform(0.85, 1.35)
        for sy in (-1, 1): out.append(box("cope", (s + w / 2, sy * (0.72 + rng.uniform(-.012, .012)), -0.27 + rng.uniform(-.012, .008)), (w - 0.022, 0.30, 0.22), cp, rot=(0, 0, rng.uniform(-.006, .006)), bevel=0.02))
        s += w
    for o in out: o.matrix_world = M_TRACK @ Matrix.LocRotScale(o.location, o.rotation_euler, o.scale)
    return out

def masts(x0=-20, x1=60, gap=14.0, off=3.0, zw=4.095):
    """galvanised masts on the rock side with an arm, insulator, contact wire and catenary"""
    ST = mat("galv", "#8a9196", 0.45, 0.7, grime=0.4); INS = mat("insul", "#7b3f2a", 0.25, 0.0, coat=1.0); WI = mat("wire", "#1d1f21", 0.4, 0.8); prev = None; x = x0 + off
    while x < x1:
        b = V((x, -1.52, zt(x) - 0.5)); top = b + V((0, 0, 6.3)); tube("mast", b, top, 0.075, ST, n=14, r2=0.055); h = T((x / math.cos(P.SLOPE), 0, zw)); h = V((h.x, 0, h.z)); a = V((h.x, -0.1, h.z + 0.55))
        bx = V((x, -1.52, 0)); at = V((x, -1.52, a.z)); tube("arm", at, a, 0.024, ST, n=10); tube("stay", V((x, -1.52, min(top.z, a.z + 0.75))), V((h.x, -0.35, a.z + 0.03)), 0.012, ST, n=8); tube("ins", a, V((a.x, 0, h.z + 0.30)), 0.034, INS, n=12); tube("drop", V((a.x, 0, h.z + 0.30)), h, 0.010, ST, n=8)
        if prev is not None: tube("wire", prev, h, 0.0075, WI, n=6)
        prev = h; x += gap

# ---------- far valley with the lake ----------
def valley_z(x, y, floor=-950.0, seed=0.0):
    d = math.hypot(x, y - 64); u = smooth((d - 30) / 1900.0) ** 0.8; near = zt(max(-34, min(62, x))) * (1 - smooth(d / 300)) - 46
    z = near + (floor - near) * u + 150 * (fb(x * 0.0022, y * 0.0022, 2.0, 5)) * smooth((d - 250) / 700) * (1 - 0.75 * smooth((d - 1900) / 900))
    return z + 520 * smooth((d - 2600) / 1500) * max(0.0, rg(x * 0.00042, y * 0.00042, 11.0 + seed, 6) - 1.05) + 2300 * smooth((d - 6500) / 5000) * max(0.0, rg(x * 0.00019, y * 0.00019, 5.0 + seed, 7) - 0.75)
def firs(cam, n=260, n_far=2600, y0=9.0, seed=6, x=(-60, 50)):
    """real fir trees in clumps on the slope below the line and thick on the shoulder under it; dark, so they stand out from the turf"""
    import kfgrass as KG
    rng = random.Random(seed); before = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=os.path.join(JS.PH, "fir_sapling_medium", "fir_sapling_medium.gltf")); me = []
    for o in set(bpy.data.objects) - before:
        o.hide_render = True
        if o.type == "MESH": me.append(o.data)
    for m in {m for d in me for m in d.materials if m and m.use_nodes}:
        nt = m.node_tree; pb = [q for q in nt.nodes if q.type == "BSDF_PRINCIPLED"]
        if pb and pb[0].inputs["Base Color"].links: k = pb[0].inputs["Base Color"].links[0].from_socket; g = nt.nodes.new("ShaderNodeGamma"); g.inputs[1].default_value = 1.35; nt.links.new(k, g.inputs[0]); nt.links.new(g.outputs[0], pb[0].inputs["Base Color"])
    spots = [[] for _ in me]; c = V(cam.location); f = (cam.matrix_world.to_quaternion() @ V((0, 0, -1))); k = tries = 0
    while k < n and tries < n * 60:
        tries += 1; px, py = rng.uniform(*x), rng.uniform(y0, 62)
        if fb(px * 0.07, py * 0.07, 21.0, 3) < 0.05 - 0.012 * (py - 30): continue
        p = V((px, py, slope_z(px, py)))
        if (p - c).length < 15 or (p - c).normalized().dot(f) < 0.5: continue
        q = rng.uniform(0.35, 0.95); spots[rng.randrange(len(me))].append((*p, rng.uniform(0, 6.28), q, q, q * rng.uniform(0.9, 1.15))); k += 1
    k = tries = 0
    while k < n_far and tries < n_far * 40:
        tries += 1; a = rng.uniform(-math.pi, math.pi); d = 40 + 900 * rng.random() ** 1.4; px, py = d * math.cos(a), 64 + d * math.sin(a)
        if py < 66 and -60 < px < 60: continue
        p = V((px, py, valley_z(px, py) - 0.5))
        if (p - c).normalized().dot(f) < 0.6: continue
        q = rng.uniform(0.9, 1.9); spots[rng.randrange(len(me))].append((*p, rng.uniform(0, 6.28), q, q, q * 1.2)); k += 1
    KG.carriers(me, spots); return sum(map(len, spots))
def valley(lake=True, seed=0.0, floor=-950.0):
    """forested shoulders falling to a green valley with a long blue lake, farmland patches, then range behind range fading into blue haze (photo 5)"""
    import kfworld as KW
    n = 330; r = np.linspace(0, 1, n) ** 2.1 * 21000; az = np.linspace(-0.75 * math.pi, 1.75 * math.pi, 560); pts = []
    for rr in r:
        for a in az:
            x, y = float(rr * math.cos(a)), float(64 + rr * math.sin(a)); z = valley_z(x, y, floor, seed)
            pts.append((x, y, z))
    m = bpy.data.materials.new("valley"); m.use_nodes = True; nt, b, out = P._nodes(m); g = nt.nodes.new("ShaderNodeNewGeometry"); pos = g.outputs["Position"]; n1 = P._noise(nt, pos, 0.0040, 12, 0.62); n2 = P._noise(nt, pos, 0.03, 9, 0.7); n3 = P._noise(nt, pos, 0.16, 5, 0.7); sp = nt.nodes.new("ShaderNodeSeparateXYZ"); nt.links.new(g.outputs["Normal"], sp.inputs[0]); pz = nt.nodes.new("ShaderNodeSeparateXYZ"); nt.links.new(pos, pz.inputs[0])
    vo = nt.nodes.new("ShaderNodeTexVoronoi"); vo.inputs["Scale"].default_value = 0.0065; nt.links.new(pos, vo.inputs["Vector"]); fld = nt.nodes.new("ShaderNodeRGBToBW"); nt.links.new(vo.outputs["Color"], fld.inputs[0])       # fields of slightly different green
    pas = P._mix(nt, fld.outputs[0], lin("#6f8f3a"), lin("#a9b765")); wood = P._mix(nt, P._rng(nt, n3, 0.35, 0.65), lin("#0f2010"), lin("#36522a")); wood = P._mix(nt, P._rng(nt, n2, 0.4, 0.65), wood, lin("#22391c")); c = P._mix(nt, P._rng(nt, n1, 0.485, 0.505), pas, wood); c = P._mix(nt, P._rng(nt, sp.outputs["Z"], 0.90, 0.84), c, wood)
    c = P._mix(nt, P._rng(nt, sp.outputs["Z"], 0.70, 0.55), c, lin("#77756f")); hi = P._rng(nt, pz.outputs["Z"], 180, 520); c = P._mix(nt, hi, c, P._mix(nt, P._rng(nt, n2, 0.4, 0.6), lin("#6f6e6c"), lin("#8f9092"))); c = P._mix(nt, P._rng(nt, pz.outputs["Z"], 700, 1000), c, lin("#e9edf2"))
    nt.links.new(c, b.inputs["Base Color"]); b.inputs["Roughness"].default_value = 0.95; b.inputs["Specular IOR Level"].default_value = 0.1; bp = P._n(nt, "ShaderNodeBump", Strength=0.9, Distance=9.0); nt.links.new(n3, bp.inputs["Height"]); nt.links.new(bp.outputs[0], b.inputs["Normal"]); grid("valleyland", pts, len(az), len(r), m); KW.haze_wrap(m, (0.42, 0.58, 0.86, 1), 11000.0)
    if lake:
        w = bpy.data.materials.new("lakewater"); w.use_nodes = True; nt, b, out = P._nodes(w); b.inputs["Base Color"].default_value = lin("#1b5a86"); b.inputs["Roughness"].default_value = 0.12; bp = P._n(nt, "ShaderNodeBump", Strength=0.10, Distance=2.0); nt.links.new(P._noise(nt, nt.nodes.new("ShaderNodeNewGeometry").outputs["Position"], 0.05, 5), bp.inputs["Height"]); nt.links.new(bp.outputs[0], b.inputs["Normal"]); KW.haze_wrap(w, (0.42, 0.58, 0.86, 1), 11000.0)
        JS.plane("lake", 22000, 22000, w, loc=(0, 0, floor + 6.0))

# ---------- the whole mountain for the wide shot ----------
def massif(x0=-230, x1=420, step=1.5, peak=(170, 235)):
    """the big face seen from out over the valley: buttresses, gullies and a ragged crest; the line runs across it"""
    xs = np.arange(x0, x1, step); vs = np.linspace(0, 1, 175); pts = []
    crest = [peak[1] * math.exp(-((float(x) - peak[0]) / 190.0) ** 2) + 46 * (rg(float(x) * 0.012, 2.0, 1.0, 5) - 0.9) + 40 for x in xs]
    for v in vs:
        for x, H in zip(xs, crest):
            x = float(x); h = -0.42 + max(18.0, H) * v ** 1.15; z = zt(x) + h; a = smooth((h + 0.3) / 7.0); q = (x + 0.5 * z, z - 0.55 * x); y = -1.95 - 0.52 * (h + 0.42)
            d = a * (15.0 * (rg(q[0] * 0.013, y * 0.012, q[1] * 0.020, 6) - 1.0) + 5.0 * (rg(q[0] * 0.05, y * 0.05, q[1] * 0.09 + 9, 5) - 1.0) + 1.0 * fb(q[0] * 0.3, y * 0.3, q[1] * 0.45, 4)) - 7.0 * a; yy, zz = y + 0.88 * d, z + 0.47 * d
            if h < 9: yy = min(yy, -1.75 - 0.10 * max(0, h))
            pts.append((x, yy, zz))
    grid("massif", pts, len(xs), len(vs), rock_grass("limestone_far", grass=(0.52, 0.70), tile=13.0))
    ys = [0.80]
    while ys[-1] < 330: ys.append(ys[-1] + 1.2 + 0.03 * ys[-1])
    grid("apron", [(float(x), y, slope_z(float(x), y) + 14 * smooth((y - 10) / 60) * (rg(float(x) * 0.012, y * 0.012, 3.0, 5) - 1.0)) for y in ys for x in xs], len(xs), len(ys), rock_grass("apronmat", grass=(0.44, 0.62), scree=0.8, tile=9.0))

# ---------- turf, rocks ----------
def dress(sc, cam, near=55.0, max_tufts=110000, seed=3, rocks=140):
    """scanned grass tufts on every ledge the camera sees, loose photo-scanned rocks on the slope"""
    import kfgrass as KG
    rng = np.random.default_rng(seed); meshes = KG.protos(); spots = [[] for _ in meshes]; cp = np.array(cam.location); bpy.context.view_layer.update(); mv = np.array(cam.matrix_world.inverted()); f = cam.data.lens / 36 * 2; asp = sc.render.resolution_y / sc.render.resolution_x; total = 0; rk = []
    for nm, lo in (("cliff", 0.60), ("below", 0.46)):
        o = bpy.data.objects.get(nm)
        if not o: continue
        me = o.data; k = len(me.polygons); c = np.empty(k * 3); me.polygons.foreach_get("center", c); c = c.reshape(-1, 3); nn = np.empty(k * 3); me.polygons.foreach_get("normal", nn); nn = nn.reshape(-1, 3); ar = np.empty(k); me.polygons.foreach_get("area", ar)
        q = c @ mv[:3, :3].T + mv[:3, 3]; dist = np.linalg.norm(c - cp, axis=1); zc = np.maximum(-q[:, 2], 0.01); vis = (q[:, 2] < -0.3) & (np.abs(q[:, 0] / zc * f) < 1.15) & (np.abs(q[:, 1] / zc * f) < 1.15 * asp) & (dist < near) & (dist > 1.6)
        patch = np.array([noise.noise(V((*p,)) * 0.35) for p in c]) if k < 400000 else 0; ok = vis & (np.abs(nn[:, 2]) + (0.30 if nm == "cliff" else 0.06) * patch > lo) & ((c[:, 1] > 0.86) | (c[:, 1] < -1.45)); dens = np.where(dist < 12, 95.0, np.where(dist < 28, 48.0, 15.0)); num = rng.poisson(ar * dens * ok); ids = np.repeat(np.arange(k), num)
        if len(ids) > max_tufts: ids = rng.choice(ids, max_tufts, replace=False)
        vi = np.empty(k * 4, np.int64); me.polygons.foreach_get("vertices", vi); vi = vi.reshape(-1, 4); co = np.empty(len(me.vertices) * 3); me.vertices.foreach_get("co", co); co = co.reshape(-1, 3); a, b_ = rng.random((len(ids), 1)), rng.random((len(ids), 1)); v4 = co[vi[ids]]; p = (v4[:, 0] * (1 - a) + v4[:, 1] * a) * (1 - b_) + (v4[:, 3] * (1 - a) + v4[:, 2] * a) * b_
        sz = np.where(dist[ids] < 28, 1.25, 1.9) * rng.uniform(0.6, 1.3, len(ids)); w = rng.integers(0, len(meshes), len(ids)); rot = rng.uniform(0, 6.283, len(ids)); total += len(ids)
        for j in range(len(ids)): spots[w[j]].append((p[j, 0], p[j, 1], p[j, 2] - 0.02, rot[j], sz[j], sz[j], sz[j] * 0.9))
        if nm == "below": good = np.where(vis & (c[:, 1] > 2.2) & (dist > 4))[0]; rk = rng.choice(good, min(rocks, len(good)), replace=False) if len(good) else []; rc = c
    KG.carriers(meshes, spots)
    if len(rk):
        lib = []
        for nm in ("rock_moss_set_01", "boulder_01"):
            before = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=os.path.join(JS.PH, nm, nm + ".gltf"))
            for o in set(bpy.data.objects) - before:
                o.hide_render = True
                if o.type == "MESH": lib.append(o.data)
        for m_ in {m_ for d in lib for m_ in d.materials if m_ and m_.use_nodes}:      # limestone grey, not brown
            nt = m_.node_tree; pb = [n for n in nt.nodes if n.type == "BSDF_PRINCIPLED"]
            if pb and pb[0].inputs["Base Color"].links: s = pb[0].inputs["Base Color"].links[0].from_socket; nt.links.new(_grey(nt, s, 0.4, 1.7), pb[0].inputs["Base Color"])
        for i in rk:
            d = lib[int(rng.integers(len(lib)))]; size = max(d.vertices[0].co.length, 0.2); o = link(bpy.data.objects.new("rk", d)); dim = max((max(v.co[a] for v in d.vertices) - min(v.co[a] for v in d.vertices)) for a in range(3)) if len(d.vertices) < 60000 else 1.0
            s = float(rng.uniform(0.18, 0.75) ** 1.0) / dim; o.scale = (s, s, s); o.location = (rc[i][0], rc[i][1], rc[i][2] + 0.02); o.rotation_euler = (float(rng.uniform(-.3, .3)), float(rng.uniform(-.3, .3)), float(rng.uniform(0, 6.28)))
    return total

def place(root, s=0.0):
    """put a track-frame model on the line, s metres up the rails"""
    root.matrix_world = M_TRACK @ Matrix.Translation((s, 0, 0)); return root

def light(sun_az=75.0, strength=0.85, energy=3.8, sky="kloofendal_48d_partly_cloudy_puresky"):
    d = JS.world(sky, strength=strength, sun_az=sun_az); return JS.sun_light(d, energy=energy, angle=0.02, color=(1.0, 0.94, 0.85))
