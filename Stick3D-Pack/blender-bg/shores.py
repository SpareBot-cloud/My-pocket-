# Lake shores for the frozen-lake Short (film-effects list): alpha-cut fir cards with light-through needles (treecards.py),
# saplings, dry grass tufts, rocks, a drifted snow bank with real bumps (displacement), all scattered at random sizes and
# angles (scattering) and fading into haze with distance. Instances share one mesh, so thousands cost little.
import os, json, math, random
import numpy as np
import bpy
from mathutils import Vector
from jet import mat, lin

CARDS = os.path.expanduser("~/.cache/ice_gen/trees")
HAZE = (0.50, 0.62, 0.80)          # linear sky-blue the far things melt into
_M = {}

def haze_mix(nt, color_socket, near=60.0, far=700.0, amount=0.75):
    """color -> color faded toward the sky with the distance from the camera"""
    cd = nt.nodes.new("ShaderNodeCameraData")
    r = nt.nodes.new("ShaderNodeMapRange"); r.inputs["From Min"].default_value = near; r.inputs["From Max"].default_value = far; r.inputs["To Max"].default_value = amount
    nt.links.new(cd.outputs["View Distance"], r.inputs["Value"])
    mx = nt.nodes.new("ShaderNodeMix"); mx.data_type = "RGBA"; nt.links.new(r.outputs[0], mx.inputs[0]); nt.links.new(color_socket, mx.inputs[6]); mx.inputs[7].default_value = (*HAZE, 1)
    return mx.outputs[2], r.outputs[0]

def hazed(m, near=60.0, far=700.0, amount=0.75):
    """add distance haze to an existing Principled material: mix its surface toward a flat haze glow"""
    nt = m.node_tree; out = next(n for n in nt.nodes if n.type == "OUTPUT_MATERIAL"); surf = out.inputs["Surface"].links[0].from_socket
    cd = nt.nodes.new("ShaderNodeCameraData"); r = nt.nodes.new("ShaderNodeMapRange"); r.inputs["From Min"].default_value = near; r.inputs["From Max"].default_value = far; r.inputs["To Max"].default_value = amount
    nt.links.new(cd.outputs["View Distance"], r.inputs["Value"])
    em = nt.nodes.new("ShaderNodeEmission"); em.inputs["Color"].default_value = (*HAZE, 1)
    ms = nt.nodes.new("ShaderNodeMixShader"); nt.links.new(r.outputs[0], ms.inputs[0]); nt.links.new(surf, ms.inputs[1]); nt.links.new(em.outputs[0], ms.inputs[2]); nt.links.new(ms.outputs[0], out.inputs["Surface"])
    return m

def card_library():
    """one quad mesh + material per rendered tree card"""
    meta = json.load(open(os.path.join(CARDS, "trees.json"))); lib = []
    for c in meta:
        m = bpy.data.materials.new("card_" + c["name"]); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear()
        out = nt.nodes.new("ShaderNodeOutputMaterial")
        im = bpy.data.images.load(os.path.join(CARDS, c["name"] + ".exr"), check_existing=True); im.alpha_mode = "PREMUL"
        t = nt.nodes.new("ShaderNodeTexImage"); t.image = im; t.extension = "CLIP"
        oi = nt.nodes.new("ShaderNodeAttribute"); oi.attribute_name = "rnd"
        vr = nt.nodes.new("ShaderNodeMapRange"); vr.inputs["To Min"].default_value = 0.7; vr.inputs["To Max"].default_value = 1.2; nt.links.new(oi.outputs["Fac"], vr.inputs["Value"])
        vm = nt.nodes.new("ShaderNodeVectorMath"); vm.operation = "SCALE"; nt.links.new(t.outputs["Color"], vm.inputs[0]); nt.links.new(vr.outputs[0], vm.inputs["Scale"])
        col, _ = haze_mix(nt, vm.outputs[0])
        em = nt.nodes.new("ShaderNodeEmission"); nt.links.new(col, em.inputs["Color"])
        tr = nt.nodes.new("ShaderNodeBsdfTransparent"); ms = nt.nodes.new("ShaderNodeMixShader")
        nt.links.new(t.outputs["Alpha"], ms.inputs[0]); nt.links.new(tr.outputs[0], ms.inputs[1]); nt.links.new(em.outputs[0], ms.inputs[2]); nt.links.new(ms.outputs[0], out.inputs["Surface"])
        lib.append(dict(mat=m, w=c["w"], h=c["h"], kind=c["kind"], name=c["name"]))
    return lib

def grass_mesh(seed=1):
    """a dry winter grass tuft: many thin bent blades (about 1 m tall before scaling)"""
    rng = np.random.default_rng(seed); vs, fs = [], []
    for _ in range(90):
        a, r = rng.uniform(0, 6.28), rng.uniform(0, 0.28); base = np.array([r * math.cos(a), r * math.sin(a), 0])
        h = rng.uniform(0.45, 1.0); lean = np.array([rng.uniform(-0.35, 0.35), rng.uniform(-0.35, 0.35), 0]); side = np.array([-math.sin(a), math.cos(a), 0]) * 0.012
        mid = base + lean * 0.4 + np.array([0, 0, h * 0.65]); tip = base + lean + np.array([0, 0, h]); k = len(vs)
        vs += [base - side, base + side, mid + side * 0.7, mid - side * 0.7, tip]; fs += [(k, k + 1, k + 2, k + 3), (k + 3, k + 2, k + 4)]
    me = bpy.data.meshes.new(f"grass{seed}"); me.from_pydata([tuple(v) for v in vs], [], fs)
    m = bpy.data.materials.new(f"grass{seed}"); m.use_nodes = True; nt = m.node_tree; b = nt.nodes["Principled BSDF"]; out = next(n for n in nt.nodes if n.type == "OUTPUT_MATERIAL")
    b.inputs["Base Color"].default_value = lin("#9a7a46"); b.inputs["Roughness"].default_value = 0.7
    tl = nt.nodes.new("ShaderNodeBsdfTranslucent"); tl.inputs["Color"].default_value = lin("#d8ae62")
    ms = nt.nodes.new("ShaderNodeMixShader"); ms.inputs[0].default_value = 0.5; nt.links.new(b.outputs[0], ms.inputs[1]); nt.links.new(tl.outputs[0], ms.inputs[2]); nt.links.new(ms.outputs[0], out.inputs["Surface"])
    me.materials.append(hazed(m)); return me

def lump_mesh(seed, m, squash=0.7, rough=0.35):
    """a lumpy stone or snow clod about 1 m across"""
    import bmesh
    from mathutils import noise
    bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=3, radius=0.5)
    off = Vector((seed * 7.1, seed * 3.3, seed * 1.7))
    for v in bm.verts:
        n = noise.fractal(v.co * 2.6 + off, 1.0, 2.0, 4); v.co *= 1 + rough * n * 1.6; v.co.z *= squash
    me = bpy.data.meshes.new(f"lump{seed}{m.name}"); bm.to_mesh(me); bm.free(); me.materials.append(m)
    for p in me.polygons: p.use_smooth = False
    return me

def rock_mat():
    if "rock" in _M and _M["rock"].name in bpy.data.materials: return _M["rock"]
    m = bpy.data.materials.new("rock"); m.use_nodes = True; nt = m.node_tree; b = nt.nodes["Principled BSDF"]
    g = nt.nodes.new("ShaderNodeNewGeometry"); n = nt.nodes.new("ShaderNodeTexNoise"); n.inputs["Scale"].default_value = 3.0; n.inputs["Detail"].default_value = 9; nt.links.new(g.outputs["Position"], n.inputs["Vector"])
    rp = nt.nodes.new("ShaderNodeValToRGB"); rp.color_ramp.elements[0].position = 0.35; rp.color_ramp.elements[0].color = lin("#23211f"); rp.color_ramp.elements[1].position = 0.7; rp.color_ramp.elements[1].color = lin("#6d665e"); nt.links.new(n.outputs["Fac"], rp.inputs["Fac"])
    sp = nt.nodes.new("ShaderNodeSeparateXYZ"); nt.links.new(g.outputs["Normal"], sp.inputs[0])
    mr = nt.nodes.new("ShaderNodeMapRange"); mr.inputs["From Min"].default_value = 0.55; mr.inputs["From Max"].default_value = 0.75; nt.links.new(sp.outputs["Z"], mr.inputs["Value"])
    mx = nt.nodes.new("ShaderNodeMix"); mx.data_type = "RGBA"; nt.links.new(mr.outputs[0], mx.inputs[0]); nt.links.new(rp.outputs[0], mx.inputs[6]); mx.inputs[7].default_value = lin("#e4ecf4")
    nt.links.new(mx.outputs[2], b.inputs["Base Color"]); b.inputs["Roughness"].default_value = 0.75
    bp = nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = 0.7; bp.inputs["Distance"].default_value = 0.1; nt.links.new(n.outputs["Fac"], bp.inputs["Height"]); nt.links.new(bp.outputs["Normal"], b.inputs["Normal"])
    _M["rock"] = hazed(m); return _M["rock"]

def snow_bank_mat(name="bank", near=60.0, far=700.0):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; b = nt.nodes["Principled BSDF"]
    g = nt.nodes.new("ShaderNodeNewGeometry")
    n = nt.nodes.new("ShaderNodeTexNoise"); n.inputs["Scale"].default_value = 0.35; n.inputs["Detail"].default_value = 8; nt.links.new(g.outputs["Position"], n.inputs["Vector"])
    rp = nt.nodes.new("ShaderNodeValToRGB"); rp.color_ramp.elements[0].position = 0.38; rp.color_ramp.elements[0].color = lin("#aec2d8"); rp.color_ramp.elements[1].position = 0.64; rp.color_ramp.elements[1].color = lin("#e6eef6"); nt.links.new(n.outputs["Fac"], rp.inputs["Fac"])
    nt.links.new(rp.outputs[0], b.inputs["Base Color"]); b.inputs["Roughness"].default_value = 0.8; b.inputs["Subsurface Weight"].default_value = 0.35; b.inputs["Subsurface Radius"].default_value = (0.5, 0.7, 1.0)
    bn = nt.nodes.new("ShaderNodeTexNoise"); bn.inputs["Scale"].default_value = 2.5; bn.inputs["Detail"].default_value = 8; nt.links.new(g.outputs["Position"], bn.inputs["Vector"])
    bp = nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = 0.6; bp.inputs["Distance"].default_value = 0.15; nt.links.new(bn.outputs["Fac"], bp.inputs["Height"]); nt.links.new(bp.outputs["Normal"], b.inputs["Normal"])
    return hazed(m, near, far)

def terrain(name, x0, x1, y0, y1, nx, ny, hfn, m):
    """grid with heights hfn(x, y) (numpy arrays in, array out): real displaced geometry"""
    xs = np.linspace(x0, x1, nx); ys = np.linspace(y0, y1, ny); X, Y = np.meshgrid(xs, ys)
    Z = hfn(X, Y); vs = np.stack([X, Y, Z], -1).reshape(-1, 3)
    fs = [(j * nx + i, j * nx + i + 1, (j + 1) * nx + i + 1, (j + 1) * nx + i) for j in range(ny - 1) for i in range(nx - 1)]
    me = bpy.data.meshes.new(name); me.from_pydata(vs.tolist(), [], fs); me.materials.append(m)
    for p in me.polygons: p.use_smooth = True
    o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o); return o

def wob(x, seed):   # smooth 1-D noise in -1..1
    return 0.5 * np.sin(x * 0.071 + seed) + 0.3 * np.sin(x * 0.19 + 2.7 * seed) + 0.2 * np.sin(x * 0.53 + 4.1 * seed)

def vnoise(x, y, seed=0, wrap=0):
    """smooth 2-D value noise in 0..1 on numpy arrays (lattice step 1); wrap: the pattern repeats every `wrap` steps in x"""
    xi, yi = np.floor(x).astype(np.int64), np.floor(y).astype(np.int64); fx, fy = x - xi, y - yi
    fx, fy = fx * fx * (3 - 2 * fx), fy * fy * (3 - 2 * fy)
    def h(i, j):
        if wrap: i = i % wrap
        v = np.sin(i * 127.1 + j * 311.7 + seed * 74.7) * 43758.5453
        return v - np.floor(v)
    a = h(xi, yi) * (1 - fx) + h(xi + 1, yi) * fx; b = h(xi, yi + 1) * (1 - fx) + h(xi + 1, yi + 1) * fx
    return a * (1 - fy) + b * fy

def shore_height(edge, sgn, depth, height, seed, period=0):
    """z of a drifted shore as a function of (position along it, position across it); period: repeats along it"""
    def h(A, B):
        A, B = np.asarray(A, float), np.asarray(B, float)
        def n(scale_a, scale_b, sd):
            if not period: return vnoise(A / scale_a, B / scale_b if scale_b else B * 0, sd)
            k = max(1, round(period / scale_a)); return vnoise(A * k / period, B / scale_b if scale_b else B * 0, sd, k)
        d = (B - edge) * sgn                                    # 0 at the water's edge
        t = np.clip((d - 5.0 * (n(14, 0, seed) - 0.3)) / (depth * 0.45), 0, 1)
        lumps = (n(9, 9, seed + 1) - 0.5) * 0.9 + (n(2.6, 2.6, seed + 2) - 0.5) * 0.35
        return t * t * (3 - 2 * t) * height * (0.55 + 0.9 * n(23, 30, seed + 3)) + lumps * np.minimum(1.0, t * 4) - 0.04
    return h

def plant(lib, rng, n, kinds, sample, hr, sink, wide, face, offs=((0.0, 0.0),)):
    """n cards: sample() -> ((x, y), ground z); heights in hr, sunk by sink*height (the bare lower trunk hides in the snow).
    All the quads of one tree picture go into one mesh (thousands of separate objects take minutes to build).
    offs: shifted copies of the whole planting (a shore that repeats as the truck drives along it)."""
    got = {}
    for _ in range(n):
        c = rng.choice(kinds); h = rng.uniform(*hr); (x, y), z = sample(); k = h / c["h"]
        w = c["w"] * k * rng.uniform(*wide) * rng.choice((-1, 1)); rz = face + rng.uniform(-0.3, 0.3); r = rng.random()
        dx, dy, z0 = math.cos(rz) * w / 2, math.sin(rz) * w / 2, z - sink * h
        for ox, oy in offs:
            got.setdefault(c["name"], []).append((c, ((x + ox - dx, y + oy - dy, z0), (x + ox + dx, y + oy + dy, z0), (x + ox + dx, y + oy + dy, z0 + h), (x + ox - dx, y + oy - dy, z0 + h)), r))
    for name, cards in got.items():
        me = bpy.data.meshes.new("trees_" + name)
        me.from_pydata([v for _, q, _ in cards for v in q], [], [(4 * i, 4 * i + 1, 4 * i + 2, 4 * i + 3) for i in range(len(cards))])
        uv = me.uv_layers.new(name="UVMap"); uv.data.foreach_set("uv", np.tile(np.array([0, 0, 1, 0, 1, 1, 0, 1], np.float32), len(cards)))
        at = me.attributes.new("rnd", "FLOAT", "FACE"); at.data.foreach_set("value", np.array([r for _, _, r in cards], np.float32))
        me.materials.append(cards[0][0]["mat"]); o = bpy.data.objects.new(me.name, me); bpy.context.scene.collection.objects.link(o)

def scatter(mesh, places, tag="sc"):
    """instances of one mesh at (location, turn about z, size): a single instancer object with one small square per copy"""
    if not places: return
    vs, fs = [], []
    for i, ((x, y, z), rz, sc) in enumerate(places):
        c, sn_ = math.cos(rz) * sc / 2, math.sin(rz) * sc / 2
        vs += [(x - c + sn_, y - sn_ - c, z), (x + c + sn_, y + sn_ - c, z), (x + c - sn_, y + sn_ + c, z), (x - c - sn_, y - sn_ + c, z)]
        fs.append((4 * i, 4 * i + 1, 4 * i + 2, 4 * i + 3))
    me = bpy.data.meshes.new(tag + "_at"); me.from_pydata(vs, [], fs)
    p = bpy.data.objects.new(tag + "_at", me); bpy.context.scene.collection.objects.link(p)
    p.instance_type = "FACES"; p.use_instance_faces_scale = True; p.show_instancer_for_render = False
    o = bpy.data.objects.new(tag, mesh); bpy.context.scene.collection.objects.link(o); o.parent = p

def shore(lib, axis, a0, a1, edge, sgn, seed, per_m=1.0, tall=(9.0, 17.0), near=None, depth=45.0, height=1.6, far_near=(60.0, 700.0), period=0):
    """a whole shore facing the lake: displaced snow bank, firs behind, young firs in front, and (within near=(a0, a1))
    dry grass and rocks along the water's edge. period: everything repeats every `period` metres, so it can scroll for ever."""
    rng = random.Random(seed); face = 0.0 if axis == "x" else math.pi / 2
    hf = shore_height(edge, sgn, depth, height, seed, period)
    xy = lambda a, b: (a, b) if axis == "x" else (b, a)
    step = 1.6 if near else 4.0
    na = int((a1 - a0) / step) + 2; nb = max(6, int((depth + 3) / 1.6) + 2); b0, b1 = sorted((edge - 3 * sgn, edge + depth * sgn))
    m = snow_bank_mat(f"bank{seed}", *far_near)
    if axis == "x": terrain(f"bank{seed}", a0, a1, b0, b1, na, nb, lambda X, Y: hf(X, Y), m)
    else: terrain(f"bank{seed}", b0, b1, a0, a1, nb, na, lambda X, Y: hf(Y, X), m)
    L = period or (a1 - a0); base = 0.0 if period else a0
    offs = [xy(o, 0.0) for o in np.arange(math.floor(a0 / period) * period, a1, period)] if period else [(0.0, 0.0)]
    def spot(d0, d1, lo=base, hi=base + L):
        def f():
            a = rng.uniform(lo, hi); b = edge + sgn * rng.uniform(d0, d1)
            return xy(a, b), float(hf(a, b))
        return f
    firs = [c for c in lib if c["kind"] == "fir_tree_01"]; saps = [c for c in lib if c["kind"] == "fir_sapling"]
    dense = [c for c in firs if int(c["name"].split("_")[-2]) < 2]      # trees 0 and 1 are full; 2 is thin
    plant(lib, rng, int(L * per_m * 0.82), dense, spot(depth * 0.3, depth), tall, 0.14, (1.0, 1.3), face, offs)
    plant(lib, rng, int(L * per_m * 0.18), firs, spot(depth * 0.3, depth), tall, 0.14, (0.9, 1.2), face, offs)
    plant(lib, rng, int(L * per_m * (1.6 if near else 0.6)), saps, spot(depth * 0.15, depth * 0.55), (1.8, 5.5), 0.06, (1.1, 1.6), face, offs)
    if not near: return
    grass = [grass_mesh(seed * 3 + i) for i in range(3)]; rocks = [lump_mesh(seed + i, rock_mat(), 0.65, 0.4) for i in range(4)]
    lo, hi = (base, base + L) if period else near; gp, rp = [[] for _ in grass], [[] for _ in rocks]
    keep = offs if period else [(0.0, 0.0)]
    def put(lists, x, y, z, turn, size):
        k = rng.randrange(len(lists))
        for ox, oy in keep:
            a = (x + ox) if axis == "x" else (y + oy)
            if not period or near[0] <= a <= near[1]: lists[k].append(((x + ox, y + oy, z), turn, size))
    for _ in range(int((hi - lo) * 2.2)):
        (x, y), z = spot(0.2, depth * 0.22, lo, hi)()
        put(gp, x, y, z - 0.08, rng.uniform(0, 6.28), rng.uniform(0.4, 1.3))
    for _ in range(int((hi - lo) * 0.45)):
        (x, y), z = spot(-1.5, depth * 0.16, lo, hi)(); r = rng.uniform(0.25, 1.1) * (1.9 if rng.random() < 0.06 else 1.0)
        put(rp, x, y, max(z, 0.0) + r * 0.1, rng.uniform(0, 6.28), r)
    for i, (me, pl) in enumerate(zip(grass, gp)): scatter(me, pl, f"grass{seed}_{i}")
    for i, (me, pl) in enumerate(zip(rocks, rp)): scatter(me, pl, f"rock{seed}_{i}")

def snow_clod_mat():
    if "clod" in _M and _M["clod"].name in bpy.data.materials: return _M["clod"]
    m = bpy.data.materials.new("clod"); m.use_nodes = True; b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = lin("#d6e2ee"); b.inputs["Roughness"].default_value = 0.7; b.inputs["Subsurface Weight"].default_value = 0.4; b.inputs["Subsurface Radius"].default_value = (0.5, 0.7, 1.0)
    _M["clod"] = m; return m

def drifts(x0, x1, seed=23):
    """low wind-packed snow ridges lying across the ice beside the wheel paths, all leaning the same way"""
    rng = random.Random(seed); m = snow_clod_mat(); ds = []
    for i in range(4):
        me = lump_mesh(80 + i, m, 0.09, 0.45); k = rng.uniform(0.18, 0.34)
        for v in me.vertices: v.co.y *= k
        for p in me.polygons: p.use_smooth = True
        ds.append(me)
    pl = [[] for _ in ds]
    for _ in range(int((x1 - x0) * 0.35)):
        y = rng.choice((-1, 1)) * rng.uniform(2.9, 8.0)
        pl[rng.randrange(4)].append(((rng.uniform(x0, x1), y, 0.0), math.radians(-38) + rng.uniform(-0.2, 0.2), rng.uniform(0.7, 2.8)))
    for i, (me, p) in enumerate(zip(ds, pl)): scatter(me, p, f"drift{i}")

def clods(x0, x1, seed=17):
    """snow clods and ice chips thrown off the plough, scattered along the road (never in the wheel tracks)"""
    rng = random.Random(seed); sm = snow_clod_mat()
    im = bpy.data.materials.new("chip"); im.use_nodes = True; b = im.node_tree.nodes["Principled BSDF"]; b.inputs["Base Color"].default_value = lin("#b9dcef"); b.inputs["Roughness"].default_value = 0.08; b.inputs["Coat Weight"].default_value = 1.0; b.inputs["Transmission Weight"].default_value = 0.5; b.inputs["IOR"].default_value = 1.31
    snow = [lump_mesh(40 + i, sm, 0.7, 0.4) for i in range(4)]; ice = [lump_mesh(60 + i, im, 0.35, 0.7) for i in range(3)]
    ps, pi = [[] for _ in snow], [[] for _ in ice]
    for _ in range(int((x1 - x0) * 3.0)):       # clods hugging the two banks (|y| 7.6..10)
        r = rng.uniform(0.04, 0.22) * (2.2 if rng.random() < 0.05 else 1.0); y = rng.choice((-1, 1)) * (8.3 + abs(rng.gauss(0, 0.8)))
        ps[rng.randrange(4)].append(((rng.uniform(x0, x1), y, r * 0.22), rng.uniform(0, 6.28), r))
    for _ in range(int((x1 - x0) * 1.2)):       # thin ice chips on the clear road, outside the wheel paths
        r = rng.uniform(0.03, 0.12); y = rng.choice((-1, 1)) * rng.uniform(1.9, 7.5)
        pi[rng.randrange(3)].append(((rng.uniform(x0, x1), y, r * 0.1), rng.uniform(0, 6.28), r))
    for i, (me, p) in enumerate(zip(snow, ps)): scatter(me, p, f"clod{i}")
    for i, (me, p) in enumerate(zip(ice, pi)): scatter(me, p, f"chip{i}")
