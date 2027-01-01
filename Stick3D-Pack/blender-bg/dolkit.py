# Kit of the one dollar counterfeiter Short (Cycles, CPU, ACES 2.0): photo materials, Poly Haven models, signs, 1940s building parts, light beams and the people cards.
# Metres, z up. Cameras look roughly toward +y, so a wall "facing the camera" has its front at the smaller y.
import os, sys, json, math, random, hashlib, subprocess, glob
import bpy, bmesh
import numpy as np
from mathutils import Vector, Matrix
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import jet as J
from jet import mat, lin, box, tube, revolve, loft, finish, V
PH = os.path.expanduser(os.environ.get("TUN_PH", "~/.cache/tun_ph")); GEN = os.path.expanduser("~/.cache/dol"); FONTS = GEN + "/fonts"; CARDDIR = os.environ.get("DCARDS", GEN + "/cards921"); PUB = os.path.join(HERE, "../engine")
W, H = 1080, 1920
sc = cam = None; _M = {}; PEOPLE = []; R = random.Random(7)

# ---------------------------------------------------------------- scene, light, camera
def setup(smp=48, pct=None):
    global sc
    J._MATS.clear(); _M.clear(); PEOPLE.clear(); R.seed(7); bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; r = sc.render
    r.resolution_x, r.resolution_y, r.resolution_percentage = W, H, int(pct or os.environ.get("PCT", 50)); r.engine = "CYCLES"; c = sc.cycles; c.device = "CPU"; c.samples = int(os.environ.get("SMP", smp)); c.use_adaptive_sampling = True; c.adaptive_threshold = 0.03
    c.use_denoising = True; c.denoiser = "OPENIMAGEDENOISE"; c.max_bounces = int(os.environ.get("BNC", 7)); c.diffuse_bounces = min(4, c.max_bounces); c.transparent_max_bounces = 48; c.sample_clamp_indirect = 6.0; c.caustics_reflective = False; c.caustics_refractive = False; r.use_persistent_data = True
    sc.view_settings.view_transform = "ACES 2.0"; sc.view_settings.look = "None"; sc.view_settings.exposure = 0.0; r.fps = 30; return sc
def world(hdr, strength=1.0, rot=0.0, tint=None, cam_strength=None):
    """photo sky as light; cam_strength = how bright the camera sees it"""
    w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True; nt = w.node_tree; bg = nt.nodes["Background"]; env = nt.nodes.new("ShaderNodeTexEnvironment"); env.image = bpy.data.images.load(f"{PH}/{hdr}.hdr")
    tc, mp = nt.nodes.new("ShaderNodeTexCoord"), nt.nodes.new("ShaderNodeMapping"); mp.inputs["Rotation"].default_value = (0, 0, math.radians(rot)); nt.links.new(tc.outputs["Generated"], mp.inputs[0]); nt.links.new(mp.outputs[0], env.inputs[0]); col = env.outputs[0]
    if tint: col = _mul(nt, col, tint)
    nt.links.new(col, bg.inputs[0]); bg.inputs[1].default_value = strength
    if cam_strength is not None:
        lp = nt.nodes.new("ShaderNodeLightPath"); m = nt.nodes.new("ShaderNodeMix"); m.inputs[2].default_value = strength; m.inputs[3].default_value = cam_strength; nt.links.new(lp.outputs["Is Camera Ray"], m.inputs[0]); nt.links.new(m.outputs[0], bg.inputs[1])
def flat_world(color="#dfe8f2", strength=0.6):
    w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True; b = w.node_tree.nodes["Background"]; b.inputs[0].default_value = lin(color); b.inputs[1].default_value = strength
def sun(az, el, energy=4.0, angle=0.8, color="#fff1da"):
    """az = compass angle the light COMES FROM (0 = +x, 90 = +y), el = height above the horizon, degrees"""
    a, e = math.radians(az), math.radians(el); d = V((math.cos(a) * math.cos(e), math.sin(a) * math.cos(e), math.sin(e))); l = bpy.data.lights.new("sun", "SUN"); l.energy = energy; l.angle = math.radians(angle); l.color = lin(color)[:3]
    o = bpy.data.objects.new("sun", l); sc.collection.objects.link(o); o.rotation_euler = d.to_track_quat("Z", "Y").to_euler(); return o
def area(loc, tgt, size, energy, color="#ffffff", size_y=None, visible=False):
    l = bpy.data.lights.new("area", "AREA"); l.energy = energy; l.size = size; l.color = lin(color)[:3]
    if size_y: l.shape = "RECTANGLE"; l.size_y = size_y
    o = bpy.data.objects.new("area", l); sc.collection.objects.link(o); o.location = loc; o.rotation_euler = (V(loc) - V(tgt)).to_track_quat("Z", "Y").to_euler(); o.visible_camera = visible; o.visible_glossy = visible; return o
def lamp(loc, energy, color="#ffb060", r=0.1):
    l = bpy.data.lights.new("pt", "POINT"); l.energy = energy; l.shadow_soft_size = r; l.color = lin(color)[:3]; o = bpy.data.objects.new("pt", l); sc.collection.objects.link(o); o.location = loc; o.visible_camera = False; return o
def camera(loc, tgt, lens=35, fstop=None, focus=None):
    global cam
    if cam is None or cam.name not in bpy.data.objects:
        cd = bpy.data.cameras.new("cam"); cam = bpy.data.objects.new("cam", cd); sc.collection.objects.link(cam); sc.camera = cam; cd.sensor_fit = "HORIZONTAL"; cd.sensor_width = 36; cd.clip_start = 0.01; cd.clip_end = 5000
    cam.data.lens = lens; cam.location = loc; cam.rotation_euler = (V(tgt) - V(loc)).to_track_quat("-Z", "Y").to_euler()
    cam.data.dof.use_dof = bool(fstop)
    if fstop: cam.data.dof.aperture_fstop = fstop; cam.data.dof.focus_distance = focus if focus else (V(tgt) - V(loc)).length
    return cam
def ease(a, b, t): x = min(1.0, max(0.0, (t - a) / (b - a))); return x * x * (3 - 2 * x)
def mix(a, b, k): return [p + (q - p) * k for p, q in zip(a, b)]

# ---------------------------------------------------------------- materials
def _mul(nt, col, tint, fac=1.0):
    m = nt.nodes.new("ShaderNodeMix"); m.data_type = "RGBA"; m.blend_type = "MULTIPLY"; m.inputs[0].default_value = fac; m.inputs[7].default_value = lin(tint) if isinstance(tint, str) else tint; nt.links.new(col, m.inputs[6]); return m.outputs[2]
def pbr(folder, scale=1.0, tint=None, rough=1.0, nstr=1.0, sat=1.0, local=False, grime=0.0, rot=(0, 0, 0), bright=1.0, coat=0.0, snow=0.0):
    """photo texture, box-projected in metres (scale = metres per tile). local=True: sticks to moving objects. grime 0..1 = dirt in big soft patches; snow = white on faces that look up"""
    key = (folder, scale, tint, rough, nstr, sat, local, grime, rot, bright, coat, snow)
    if key in _M: return _M[key]
    m = bpy.data.materials.new(folder); m.use_nodes = True; nt = m.node_tree; b = nt.nodes["Principled BSDF"]; N = nt.nodes.new; L = nt.links.new
    if local: co = N("ShaderNodeTexCoord").outputs["Object"]
    else: co = N("ShaderNodeNewGeometry").outputs["Position"]
    mp = N("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (1 / scale,) * 3; mp.inputs["Rotation"].default_value = rot; L(co, mp.inputs[0])
    def img(fn, cs):
        n = N("ShaderNodeTexImage"); n.image = bpy.data.images.load(f"{PH}/{folder}/{fn}.jpg", check_existing=True); n.image.colorspace_settings.name = cs; n.projection = "BOX"; n.projection_blend = 0.15; L(mp.outputs[0], n.inputs[0]); return n.outputs[0]
    c = img("Diffuse", "sRGB")
    if sat != 1.0 or bright != 1.0: h = N("ShaderNodeHueSaturation"); h.inputs["Saturation"].default_value = sat; h.inputs["Value"].default_value = bright; L(c, h.inputs["Color"]); c = h.outputs[0]
    if tint: c = _mul(nt, c, tint)
    if grime:
        n = N("ShaderNodeTexNoise"); n.inputs["Scale"].default_value = 0.7; n.inputs["Detail"].default_value = 8; L(co, n.inputs["Vector"]); r = N("ShaderNodeMapRange"); r.inputs[1].default_value = 0.42; r.inputs[2].default_value = 0.75; r.inputs[4].default_value = grime; L(n.outputs[0], r.inputs[0])
        x = N("ShaderNodeMix"); x.data_type = "RGBA"; x.blend_type = "MULTIPLY"; x.inputs[7].default_value = (0.30, 0.25, 0.21, 1); L(r.outputs[0], x.inputs[0]); L(c, x.inputs[6]); c = x.outputs[2]
    rg = N("ShaderNodeMath"); rg.operation = "MULTIPLY"; rg.inputs[1].default_value = rough; L(img("Rough", "Non-Color"), rg.inputs[0]); ro = rg.outputs[0]
    nm = N("ShaderNodeNormalMap"); nm.inputs[0].default_value = nstr; L(img("nor_gl", "Non-Color"), nm.inputs[1])
    if snow:
        g = N("ShaderNodeNewGeometry"); s = N("ShaderNodeSeparateXYZ"); L(g.outputs["Normal"], s.inputs[0]); n = N("ShaderNodeTexNoise"); n.inputs["Scale"].default_value = 9.0; L(co, n.inputs["Vector"]); a = N("ShaderNodeMath"); a.operation = "MULTIPLY_ADD"; a.inputs[1].default_value = 0.5; a.inputs[2].default_value = -0.25; L(n.outputs[0], a.inputs[0])
        q = N("ShaderNodeMath"); q.operation = "ADD"; L(s.outputs[2], q.inputs[0]); L(a.outputs[0], q.inputs[1]); r = N("ShaderNodeMapRange"); r.inputs[1].default_value = 0.45; r.inputs[2].default_value = 0.7; r.inputs[4].default_value = snow; L(q.outputs[0], r.inputs[0])
        x = N("ShaderNodeMix"); x.data_type = "RGBA"; x.inputs[7].default_value = (0.82, 0.87, 0.95, 1); L(r.outputs[0], x.inputs[0]); L(c, x.inputs[6]); c = x.outputs[2]
    L(c, b.inputs["Base Color"]); L(ro, b.inputs["Roughness"]); L(nm.outputs[0], b.inputs["Normal"]); b.inputs["Coat Weight"].default_value = coat; b.inputs["Coat Roughness"].default_value = 0.12; _M[key] = m; return m
def paint(color, rough=0.5, wear=0.5, coat=0.0, metal=0.0):
    """old painted wood/metal: brush noise, scuffs and chips showing darker stuff underneath"""
    key = ("paint", color, rough, wear, coat, metal)
    if key in _M: return _M[key]
    m = bpy.data.materials.new("paint"); m.use_nodes = True; nt = m.node_tree; b = nt.nodes["Principled BSDF"]; N = nt.nodes.new; L = nt.links.new; co = N("ShaderNodeTexCoord").outputs["Object"]
    n = N("ShaderNodeTexNoise"); n.inputs["Scale"].default_value = 3.0; n.inputs["Detail"].default_value = 10; n.inputs["Roughness"].default_value = 0.65; L(co, n.inputs["Vector"]); r = N("ShaderNodeMapRange"); r.inputs[1].default_value = 0.35; r.inputs[2].default_value = 0.75; r.inputs[4].default_value = 0.45 * wear; L(n.outputs[0], r.inputs[0])
    c0 = lin(color); x = N("ShaderNodeMix"); x.data_type = "RGBA"; x.inputs[6].default_value = c0; x.inputs[7].default_value = [q * 0.5 for q in c0[:3]] + [1]; L(r.outputs[0], x.inputs[0]); c = x.outputs[2]
    n2 = N("ShaderNodeTexNoise"); n2.inputs["Scale"].default_value = 24.0; n2.inputs["Detail"].default_value = 6; L(co, n2.inputs["Vector"]); r2 = N("ShaderNodeMapRange"); r2.inputs[1].default_value = 0.70 - 0.05 * wear; r2.inputs[2].default_value = 0.73; r2.inputs[4].default_value = min(1.0, wear); L(n2.outputs[0], r2.inputs[0])
    y = N("ShaderNodeMix"); y.data_type = "RGBA"; y.inputs[7].default_value = (0.09, 0.065, 0.045, 1); L(r2.outputs[0], y.inputs[0]); L(c, y.inputs[6]); L(y.outputs[2], b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = rough; b.inputs["Coat Weight"].default_value = coat; b.inputs["Coat Roughness"].default_value = 0.06; b.inputs["Metallic"].default_value = metal; bp = N("ShaderNodeBump"); bp.inputs[0].default_value = 0.12; bp.inputs[1].default_value = 0.01; L(n2.outputs[0], bp.inputs["Height"]); L(bp.outputs[0], b.inputs["Normal"]); _M[key] = m; return m
def pic(path, rough=0.7, alpha=False, emit=0.0, both=True, coat=0.0, sss=0.0):
    """a drawn picture on a surface (uses the UV map)"""
    key = ("pic", path, rough, alpha, emit, coat, sss)
    if key in _M: return _M[key]
    m = bpy.data.materials.new("pic"); m.use_nodes = True; nt = m.node_tree; b = nt.nodes["Principled BSDF"]; t = nt.nodes.new("ShaderNodeTexImage"); t.image = bpy.data.images.load(path, check_existing=False); t.extension = "EXTEND"; nt.links.new(t.outputs[0], b.inputs["Base Color"]); b.inputs["Roughness"].default_value = rough; b.inputs["Coat Weight"].default_value = coat; b.inputs["Specular IOR Level"].default_value = 0.3
    if alpha: am = nt.nodes.new("ShaderNodeMath"); am.name = "amul"; am.operation = "MULTIPLY"; am.inputs[1].default_value = 1.0; nt.links.new(t.outputs[1], am.inputs[0]); nt.links.new(am.outputs[0], b.inputs["Alpha"])
    if emit: nt.links.new(t.outputs[0], b.inputs["Emission Color"]); b.inputs["Emission Strength"].default_value = emit
    if sss:
        tr = nt.nodes.new("ShaderNodeBsdfTranslucent"); nt.links.new(t.outputs[0], tr.inputs[0]); mx = nt.nodes.new("ShaderNodeMixShader"); mx.inputs[0].default_value = sss; nt.links.new(b.outputs[0], mx.inputs[1]); nt.links.new(tr.outputs[0], mx.inputs[2]); nt.links.new(mx.outputs[0], nt.nodes["Material Output"].inputs[0])
    _M[key] = m; return m
def glass(tint="#dfe9ea", rough=0.02, refl=0.12):
    """window pane: see-through with a sky reflection that grows at flat angles; lets light in without noise"""
    key = ("glass", tint, rough, refl)
    if key in _M: return _M[key]
    m = bpy.data.materials.new("pane"); m.use_nodes = True; nt = m.node_tree; o = nt.nodes["Material Output"]; nt.nodes.remove(nt.nodes["Principled BSDF"]); t, g, f, mx, ad = (nt.nodes.new(k) for k in ("ShaderNodeBsdfTransparent", "ShaderNodeBsdfGlossy", "ShaderNodeFresnel", "ShaderNodeMixShader", "ShaderNodeMath"))
    t.inputs[0].default_value = lin(tint); g.inputs["Roughness"].default_value = rough; f.inputs[0].default_value = 1.5; ad.operation = "MULTIPLY_ADD"; ad.inputs[1].default_value = 1.0; ad.inputs[2].default_value = refl - 0.04; nt.links.new(f.outputs[0], ad.inputs[0]); lp = nt.nodes.new("ShaderNodeLightPath"); q = nt.nodes.new("ShaderNodeMath"); q.operation = "MULTIPLY"; nt.links.new(ad.outputs[0], q.inputs[0])
    s = nt.nodes.new("ShaderNodeMath"); s.operation = "SUBTRACT"; s.inputs[0].default_value = 1.0; nt.links.new(lp.outputs["Is Shadow Ray"], s.inputs[1]); nt.links.new(s.outputs[0], q.inputs[1]); nt.links.new(q.outputs[0], mx.inputs[0]); nt.links.new(t.outputs[0], mx.inputs[1]); nt.links.new(g.outputs[0], mx.inputs[2]); nt.links.new(mx.outputs[0], o.inputs[0]); _M[key] = m; return m
STEEL = lambda: mat("dsteel", "#a9adb2", 0.32, metal=1.0); IRON = lambda: mat("diron", "#2a2b2e", 0.5, metal=0.8, grime=0.6); BRASS = lambda: mat("dbrass", "#c39a4b", 0.28, metal=1.0); CHROME = lambda: mat("dchrome", "#dfe3e8", 0.08, metal=1.0); RUBBER = lambda: mat("drubber", "#17181a", 0.75); BLACK = lambda: mat("dblack", "#0b0b0d", 0.9)

# ---------------------------------------------------------------- shapes
def quad(name, c, w, h, m, rot=(0, 0, 0), uv=((0, 0), (1, 0), (1, 1), (0, 1))):
    """picture plane standing up, facing -y before rotation, centred on c"""
    me = bpy.data.meshes.new(name); me.from_pydata([(-w / 2, 0, -h / 2), (w / 2, 0, -h / 2), (w / 2, 0, h / 2), (-w / 2, 0, h / 2)], [], [(0, 1, 2, 3)]); u = me.uv_layers.new(name="UVMap"); u.data.foreach_set("uv", [q for p in uv for q in p]); me.materials.append(m); o = bpy.data.objects.new(name, me); sc.collection.objects.link(o); o.location = c; o.rotation_euler = rot; return o
def sheet(name, w, h, m, fn, nx=24, ny=12):
    """curved paper/cloth: fn(u, v) -> (x, y, z) local, u v in 0..1"""
    vs = [fn(i / nx, j / ny) for j in range(ny + 1) for i in range(nx + 1)]; fs = [(j * (nx + 1) + i, j * (nx + 1) + i + 1, (j + 1) * (nx + 1) + i + 1, (j + 1) * (nx + 1) + i) for j in range(ny) for i in range(nx)]
    me = bpy.data.meshes.new(name); me.from_pydata(vs, [], fs); u = me.uv_layers.new(name="UVMap"); idx = [q for f in fs for q in f]; u.data.foreach_set("uv", [c for q in idx for c in ((q % (nx + 1)) / nx, (q // (nx + 1)) / ny)]); me.shade_smooth(); me.materials.append(m); o = bpy.data.objects.new(name, me); sc.collection.objects.link(o); return o
def ground(name, x0, x1, y0, y1, m, z=0.0, fn=None, step=None):
    if fn is None: return sheet(name, 1, 1, m, lambda u, v: (x0 + (x1 - x0) * u, y0 + (y1 - y0) * v, z), 1, 1)
    return sheet(name, 1, 1, m, lambda u, v: (x0 + (x1 - x0) * u, y0 + (y1 - y0) * v, z + fn(x0 + (x1 - x0) * u, y0 + (y1 - y0) * v)), int((x1 - x0) / step), int((y1 - y0) / step))
def empty(name="grp", loc=(0, 0, 0)): e = bpy.data.objects.new(name, None); sc.collection.objects.link(e); e.location = loc; return e
def group(fn, loc=(0, 0, 0), rot=0.0, scale=1.0, name="grp"):
    """run fn() and hang everything it makes under one movable empty"""
    b = set(bpy.data.objects); fn(); new = [o for o in bpy.data.objects if o not in b]; e = empty(name)
    for o in new:
        if o.parent is None: o.parent = e
    e.location = loc; e.rotation_euler = (0, 0, rot) if not isinstance(rot, (tuple, list)) else rot; e.scale = (scale,) * 3; return e
def copy(e, loc, rot=0.0, scale=None):
    """linked copy of a group"""
    n = empty(e.name, loc); n.rotation_euler = (0, 0, rot) if not isinstance(rot, (tuple, list)) else rot; n.scale = (scale,) * 3 if scale else e.scale
    def rec(src, dst):
        for c in src.children: k = c.copy(); sc.collection.objects.link(k); k.parent = dst; k.matrix_parent_inverse = c.matrix_parent_inverse; rec(c, k)
    rec(e, n); return n
_PROTO = {}
def ph(name, loc=(0, 0, 0), rot=0.0, scale=1.0, size=None, only=None, center=True):
    """Poly Haven model standing on loc. size = wanted height in metres (else natural size); only = keep the parts whose name has this text"""
    key = (name, only)
    if key not in _PROTO or _PROTO[key].name not in bpy.data.objects:
        b = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=f"{PH}/{name}/{name}.gltf"); new = [o for o in bpy.data.objects if o not in b]
        for o in new:
            if o.type != "MESH" or (only and only not in o.name): bpy.data.objects.remove(o)
        ms = [o for o in new if o.name in bpy.data.objects] if False else [o for o in bpy.data.objects if o not in b]; bpy.context.view_layer.update(); pts = [o.matrix_world @ V(c) for o in ms for c in o.bound_box]; lo = V([min(p[i] for p in pts) for i in range(3)]); hi = V([max(p[i] for p in pts) for i in range(3)])
        e = empty("ph_" + name)
        for o in ms: M = o.matrix_world.copy(); o.parent = e; o.matrix_parent_inverse = Matrix.Identity(4); o.matrix_basis = Matrix.Translation(-V(((lo.x + hi.x) / 2 if center else 0, (lo.y + hi.y) / 2 if center else 0, lo.z))) @ M
        e["dim"] = list(hi - lo); e.location = (0, 0, -1000); _PROTO[key] = e
    e = _PROTO[key]; s = size / e["dim"][2] if size else scale; return copy(e, loc, rot, s)
def dim(name, only=None): ph(name, (0, 0, -900), only=only); return list(_PROTO[(name, only)]["dim"])
def join(objs, name="joined"):
    bm = bmesh.new(); mats = []
    for o in objs:
        me = o.data.copy(); me.transform(o.matrix_world); off = len(mats); mats += list(me.materials)
        for p in me.polygons: p.material_index += off
        bm.from_mesh(me)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); [me.materials.append(m) for m in mats]; o = bpy.data.objects.new(name, me); sc.collection.objects.link(o)
    for q in objs: bpy.data.objects.remove(q)
    return o

# ---------------------------------------------------------------- walls with openings, windows
def wall(name, a, b, z0, z1, m, holes=(), thick=0.3, m_in=None, uv=None):
    """upright wall from a=(x,y) to b=(x,y); its front looks to the right-hand side of a->b turned... front normal = (dy, -dx). holes = [(s0, s1, z0, z1)] along the wall. Returns the object"""
    a, b = V((a[0], a[1], 0)), V((b[0], b[1], 0)); L = (b - a).length; d = (b - a) / L; n = V((d.y, -d.x, 0)); S = sorted({0.0, L, *[h[0] for h in holes], *[h[1] for h in holes]}); Z = sorted({z0, z1, *[h[2] for h in holes], *[h[3] for h in holes]})
    inh = lambda s, z: any(h[0] < s < h[1] and h[2] < z < h[3] for h in holes); vs, fs, mi = [], [], []
    def q(p, k=0): i = len(vs); vs.extend(p); fs.append((i, i + 1, i + 2, i + 3)); mi.append(k)
    P = lambda s, z, t: a + d * s + V((0, 0, z)) - n * t
    for i in range(len(S) - 1):
        for j in range(len(Z) - 1):
            if inh((S[i] + S[i + 1]) / 2, (Z[j] + Z[j + 1]) / 2): continue
            s0, s1, q0, q1 = S[i], S[i + 1], Z[j], Z[j + 1]; q([P(s0, q0, 0), P(s1, q0, 0), P(s1, q1, 0), P(s0, q1, 0)]); q([P(s1, q0, thick), P(s0, q0, thick), P(s0, q1, thick), P(s1, q1, thick)], 1)
    for s0, s1, q0, q1 in holes: q([P(s0, q0, 0), P(s0, q0, thick), P(s0, q1, thick), P(s0, q1, 0)][::-1]); q([P(s1, q0, 0), P(s1, q0, thick), P(s1, q1, thick), P(s1, q1, 0)]); q([P(s0, q1, 0), P(s1, q1, 0), P(s1, q1, thick), P(s0, q1, thick)]); q([P(s0, q0, 0), P(s1, q0, 0), P(s1, q0, thick), P(s0, q0, thick)][::-1])
    q([P(0, z1, 0), P(L, z1, 0), P(L, z1, thick), P(0, z1, thick)]); q([P(0, z0, 0), P(0, z0, thick), P(0, z1, thick), P(0, z1, 0)][::-1]); q([P(L, z0, 0), P(L, z0, thick), P(L, z1, thick), P(L, z1, 0)])
    me = bpy.data.meshes.new(name); me.from_pydata(vs, [], fs); me.materials.append(m); me.materials.append(m_in or m); me.polygons.foreach_set("material_index", mi); o = bpy.data.objects.new(name, me); sc.collection.objects.link(o); return o
def sash(c, w, h, frame, deep=0.12, open_=0.0, pane=True, rot=0.0, inside=None, muntins=(1, 1), curtain=None, blind=0.0):
    """double-hung sash window filling a w x h opening centred on c (its front plane), facing -y before rot. inside = material seen behind the glass; curtain colour; blind 0..1 drawn down"""
    def mk():
        t = 0.055
        for x in (-w / 2 + t / 2, w / 2 - t / 2): box("jamb", (x, deep / 2, 0), (t, deep, h), frame, bevel=0.006)
        for z in (-h / 2 + t / 2, h / 2 - t / 2): box("rail", (0, deep / 2, z), (w - 2 * t + 0.002, deep - 0.002, t), frame, bevel=0.006)
        for k, (z0, z1, y) in enumerate(((0.0, h / 2 - t, 0.045), (-h / 2 + t, 0.02, 0.085))):
            if k == 1 and open_: z0 += open_; z1 += open_
            iw = w - 2 * t
            for x in (-iw / 2 + 0.022, iw / 2 - 0.022): box("st", (x, y, (z0 + z1) / 2), (0.044, 0.035, z1 - z0), frame, bevel=0.004)
            for z in (z0 + 0.025, z1 - 0.02): box("st", (0, y, z), (iw - 0.086, 0.034, 0.05), frame, bevel=0.004)
            for i in range(1, muntins[0] + 1): box("mu", (-iw / 2 + iw * i / (muntins[0] + 1), y, (z0 + z1) / 2), (0.02, 0.025, z1 - z0), frame)
            for i in range(1, muntins[1]): box("mu", (0, y, z0 + (z1 - z0) * i / muntins[1]), (iw, 0.022, 0.02), frame)
            if pane: quad("pane", (0, y + 0.004, (z0 + z1) / 2), iw - 0.06, z1 - z0 - 0.06, glass())
        if curtain:
            cm = cloth(curtain)
            for sg in (-1, 1): sheet("curt", 1, 1, cm, lambda u, v, sg=sg: (sg * (w / 2 - 0.02 - u * w * (0.24 + 0.10 * v)), deep + 0.06 + 0.02 * math.sin(u * 26 + v * 2), -h / 2 + 0.02 + v * (h - 0.05)), 30, 6)
        if blind: quad("blind", (0, deep + 0.03, h / 2 - h * blind / 2), w - 0.1, h * blind, mat("blindm", "#cdbf98", 0.8))
        if inside: quad("dark", (0, deep + 0.35, 0), w * 1.6, h * 1.4, inside)
    return group(mk, c, rot)
def cloth(color, rough=0.9, trans=0.35):
    key = ("cloth", color, trans)
    if key in _M: return _M[key]
    m = bpy.data.materials.new("cloth"); m.use_nodes = True; nt = m.node_tree; b = nt.nodes["Principled BSDF"]; b.inputs["Base Color"].default_value = lin(color); b.inputs["Roughness"].default_value = rough; b.inputs["Sheen Weight"].default_value = 0.3; tr = nt.nodes.new("ShaderNodeBsdfTranslucent"); tr.inputs[0].default_value = lin(color); mx = nt.nodes.new("ShaderNodeMixShader"); mx.inputs[0].default_value = trans; nt.links.new(b.outputs[0], mx.inputs[1]); nt.links.new(tr.outputs[0], mx.inputs[2]); nt.links.new(mx.outputs[0], nt.nodes["Material Output"].inputs[0]); _M[key] = m; return m
def fog(name, c, s, density=0.03, color="#fff0d6", aniso=0.45):
    """a box of real dusty air: sunbeams show in it"""
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; nt.nodes.remove(nt.nodes["Principled BSDF"]); v = nt.nodes.new("ShaderNodeVolumeScatter"); v.inputs["Color"].default_value = lin(color); v.inputs["Density"].default_value = density; v.inputs["Anisotropy"].default_value = aniso; nt.links.new(v.outputs[0], nt.nodes["Material Output"].inputs["Volume"]); sc.cycles.volume_bounces = 0; return box(name, c, s, m)
def beam(pts, d, length, color="#ffe2b0", gain=0.5, fall=1.0):
    """fake light shaft: the outline pts (world) swept along d; brightest at the start, fades out; adds light only"""
    m = bpy.data.materials.new("beam"); m.use_nodes = True; nt = m.node_tree; nt.nodes.remove(nt.nodes["Principled BSDF"]); t, e, a = (nt.nodes.new(k) for k in ("ShaderNodeBsdfTransparent", "ShaderNodeEmission", "ShaderNodeAddShader")); uv = nt.nodes.new("ShaderNodeUVMap"); s = nt.nodes.new("ShaderNodeSeparateXYZ"); nt.links.new(uv.outputs[0], s.inputs[0])
    p = nt.nodes.new("ShaderNodeMath"); p.operation = "POWER"; q = nt.nodes.new("ShaderNodeMath"); q.operation = "SUBTRACT"; q.inputs[0].default_value = 1.0; nt.links.new(s.outputs[1], q.inputs[1]); nt.links.new(q.outputs[0], p.inputs[0]); p.inputs[1].default_value = fall; lw = nt.nodes.new("ShaderNodeLayerWeight"); lw.inputs[0].default_value = 0.35; f = nt.nodes.new("ShaderNodeMath"); f.operation = "SUBTRACT"; f.inputs[0].default_value = 1.0; nt.links.new(lw.outputs["Facing"], f.inputs[1])
    g = nt.nodes.new("ShaderNodeMath"); g.operation = "MULTIPLY"; nt.links.new(p.outputs[0], g.inputs[0]); nt.links.new(f.outputs[0], g.inputs[1]); g2 = nt.nodes.new("ShaderNodeMath"); g2.operation = "MULTIPLY"; g2.inputs[1].default_value = gain; nt.links.new(g.outputs[0], g2.inputs[0]); e.inputs[0].default_value = lin(color); nt.links.new(g2.outputs[0], e.inputs[1]); nt.links.new(t.outputs[0], a.inputs[0]); nt.links.new(e.outputs[0], a.inputs[1]); nt.links.new(a.outputs[0], nt.nodes["Material Output"].inputs[0])
    n = len(pts); d = V(d).normalized() * length; vs = [V(q) for q in pts] + [V(q) + d for q in pts]; fs = [(i, (i + 1) % n, (i + 1) % n + n, i + n) for i in range(n)]; me = bpy.data.meshes.new("beam"); me.from_pydata(vs, [], fs); u = me.uv_layers.new(name="UVMap"); u.data.foreach_set("uv", [c for _ in fs for c in (0, 0, 1, 0, 1, 1, 0, 1)]); me.materials.append(m); o = bpy.data.objects.new("beam", me); sc.collection.objects.link(o)
    o.visible_shadow = o.visible_diffuse = o.visible_glossy = False; return o

# ---------------------------------------------------------------- people: pictures from engine comp DolCards on upright cards
H_PX, FOOT, HEAD = 1280.0, 1235.0, 1000.0; COMP = ("src/indexDol.ts", "DolCards", "dollar/cards.json"); CSCALE = 1.0     # airkit.py points COMP at its own cast; CSCALE = sharper cards for close-ups
class Person:
    def __init__(self, who, x, y, h=1.7, z=0.0, glow=0.22, yaw=None):
        """yaw None = always turned to the camera"""
        self.who, self.h, self.yaw, self.spec = who, h, yaw, None; k = h / HEAD; w, z0, z1 = 460 * k, (FOOT - H_PX) * k, FOOT * k; me = bpy.data.meshes.new("card"); me.from_pydata([(-w, 0, z0), (w, 0, z0), (w, 0, z1), (-w, 0, z1)], [], [(0, 1, 2, 3)]); uv = me.uv_layers.new(name="UVMap"); uv.data.foreach_set("uv", [0, 0, 1, 0, 1, 1, 0, 1])
        m = bpy.data.materials.new("card"); m.use_nodes = True; nt = m.node_tree; b = nt.nodes["Principled BSDF"]; self.im = nt.nodes.new("ShaderNodeTexImage"); self.im.extension = "CLIP"; self.im.interpolation = "Cubic"; nt.links.new(self.im.outputs[0], b.inputs["Base Color"]); nt.links.new(self.im.outputs[1], b.inputs["Alpha"]); nt.links.new(self.im.outputs[0], b.inputs["Emission Color"]); b.inputs["Emission Strength"].default_value = glow; b.inputs["Roughness"].default_value = 0.95; b.inputs["Specular IOR Level"].default_value = 0.0
        me.materials.append(m); self.o = bpy.data.objects.new("person_" + who, me); sc.collection.objects.link(self.o); self.at(x, y, z); PEOPLE.append(self)
    def at(self, x, y, z=None): self.x, self.y = x, y; self.z = z if z is not None else self.z; return self
    def place(self):
        d = cam.location - V((self.x, self.y, 0)); a = math.atan2(d.y, d.x) + math.pi / 2 if self.yaw is None else self.yaw; self.o.matrix_world = Matrix.Translation((self.x, self.y, self.z + 0.018 * self.h)) @ Matrix.Rotation(a, 4, "Z")
    def hand(self, p):
        """where a hand must be drawn (in % of body height: right of the middle, up from the feet) so that the camera sees it at world point p"""
        self.place(); M = self.o.matrix_world; n = M.to_3x3() @ V((0, 1, 0)); o = M.translation; c = cam.location; d = V(p) - c; k = (o - c).dot(n) / d.dot(n); q = M.inverted() @ (c + d * k); return [round(q.x / self.h * 100, 2), round(q.z / self.h * 100, 2)]
    def pose(self, **s):
        """s: mood look l r el er lh rh ll rl lean bob talk blink sweat (engine TunCast.mk), walk= distance in metres, dir="""
        f = lambda v: [round(q, 2) for q in v] if isinstance(v, (list, tuple)) else round(v, 2) if isinstance(v, float) else v; w, dr, rn = s.pop("walk", None), s.pop("dir", 1), s.pop("run", None); sp = {"o": self.who, "s": {k: f(v) for k, v in s.items()}}
        if w is not None: sp["walk"] = round(w / self.h * 100, 1); sp["dir"] = dr
        if rn: sp["run"] = 1
        self.spec = sp; return self
def _cpath(sp): return f"{CARDDIR}/{hashlib.md5(json.dumps(sp, sort_keys=True).encode()).hexdigest()[:16]}{'' if CSCALE == 1 else '_%g' % CSCALE}.png"
def draw_cards(specs):
    """have Remotion draw every pose that has no picture yet (one program at a time: the list file is shared)"""
    import fcntl
    with open("/tmp/dolkit_cards.lock", "w") as lk: fcntl.flock(lk, fcntl.LOCK_EX); _draw_cards(specs)
def _draw_cards(specs):
    os.makedirs(CARDDIR, exist_ok=True); todo = list({_cpath(s): s for s in specs if s and not os.path.exists(_cpath(s))}.values())
    if not todo: return
    import tempfile; json.dump(todo, open(f"{PUB}/public/{COMP[2]}", "w"))
    with tempfile.TemporaryDirectory() as d:
        os.makedirs(d + "/pub"); os.makedirs(d + "/o"); r = subprocess.run(["npx", "remotion", "render", COMP[0], COMP[1], d + "/o", "--sequence", "--scale=%g" % CSCALE, "--image-format=png", "--gl=swangle", "--log=error", "--concurrency=4", "--public-dir=" + d + "/pub"], cwd=PUB, capture_output=True, text=True)
        fs = sorted(glob.glob(d + "/o/*.png")); assert len(fs) == len(todo), (r.stdout + r.stderr)[-1500:]
        for f, s in zip(fs, todo): subprocess.run(["cp", f, _cpath(s)], check=True)
    print("CARDS", len(todo), flush=True)
def show_cards():
    for p in PEOPLE:
        p.o.hide_render = p.spec is None
        if p.spec: f = _cpath(p.spec); p.im.image = bpy.data.images.load(f, check_existing=True); p.place()

# ---------------------------------------------------------------- drawing pictures (signs, bills, posters)
from PIL import Image, ImageDraw, ImageFont, ImageFilter
def font(n, s): return ImageFont.truetype(f"{FONTS}/{n}.ttf", int(s))
def fit(d, text, fn, w, size):
    f = font(fn, size)
    while d.textlength(text, font=f) > w and size > 8: size *= 0.95; f = font(fn, size)
    return f
def save(im, name): os.makedirs(GEN + "/pics", exist_ok=True); p = f"{GEN}/pics/{name}"; im.save(p); return p
def sign(name, w, h, bg, lines, border=None, px=420, wear=0.25):
    """painted sign board w x h metres; lines = [(text, font, height fraction, y fraction, colour)]"""
    Wp, Hp = int(w * px), int(h * px); im = Image.new("RGB", (Wp, Hp), bg); d = ImageDraw.Draw(im)
    if border: t = max(3, int(0.05 * Hp)); d.rectangle([t, t, Wp - t, Hp - t], outline=border, width=max(2, t // 2))
    for tx, fn, hf, yf, col in lines:
        f = fit(d, tx, fn, Wp * 0.88, Hp * hf); x0, y0, x1, y1 = d.textbbox((0, 0), tx, font=f); x, y = Wp / 2 - (x0 + x1) / 2, Hp * yf - (y0 + y1) / 2; s = max(2, Hp // 60); d.text((x + s, y + s), tx, font=f, fill=(0, 0, 0)); d.text((x, y), tx, font=f, fill=col)
    a = np.asarray(im, np.float32); rs = np.random.RandomState(len(name) + Wp); n = np.asarray(Image.fromarray((rs.rand(max(4, Hp // 24), max(4, Wp // 24)) * 255).astype(np.uint8)).resize((Wp, Hp), Image.BICUBIC), np.float32) / 255; a *= (1 - wear * np.clip(n - 0.35, 0, 1))[..., None]
    return save(Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)), f"sign_{name}.png")

# ---------------------------------------------------------------- render
def frame(path, exr=False):
    s = sc.render; s.image_settings.file_format = "PNG"; s.image_settings.color_depth = "8"; s.image_settings.color_mode = "RGB"; s.filepath = path; bpy.context.view_layer.update(); bpy.ops.render.render(write_still=True)
