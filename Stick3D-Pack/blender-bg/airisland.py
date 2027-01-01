# S8b of the invisible airport Short: a small Cayman-like island in bright blue sea, a huge pile of money alone on the sand.
import math, random
import bpy
import numpy as np
from mathutils import Vector, Euler
import airkit as A, dolkit as K
from airkit import V, box, mat, lin, ease, pbr, lerp
def _n(x, y, s=0): return A.vnoise(x, y, s)
def island_h(x, y):
    """height of sand over the water (metres); negative = depth"""
    x, y = np.asarray(x, float), np.asarray(y, float); a = np.arctan2(y / 0.62, x); r = np.hypot(x, y / 0.62); R = 33 + 4.5 * np.sin(2 * a + 0.6) + 2.6 * np.sin(3 * a + 2.0) + 1.3 * np.sin(5 * a); d = R - r; return np.where(d > 0, 1.9 * (1 - np.exp(-d / 9.0)) + 0.10 * np.sin(x * 0.7) * np.sin(y * 0.9) * np.clip(d / 6, 0, 1), np.where(d > -26, d * 0.055, -1.43 + (d + 26) * 0.16)) * 1.0
def grid(name, x0, x1, y0, y1, step, fz, m, attr=None):
    nx, ny = int((x1 - x0) / step) + 1, int((y1 - y0) / step) + 1; X, Y = np.meshgrid(np.linspace(x0, x1, nx), np.linspace(y0, y1, ny)); Z = fz(X, Y); me = bpy.data.meshes.new(name); co = np.stack([X, Y, Z], -1).reshape(-1, 3).astype(np.float32); i = np.arange(nx * ny).reshape(ny, nx); f = np.stack([i[:-1, :-1], i[:-1, 1:], i[1:, 1:], i[1:, :-1]], -1).reshape(-1, 4)
    me.vertices.add(len(co)); me.vertices.foreach_set("co", co.ravel()); me.loops.add(f.size); me.loops.foreach_set("vertex_index", f.ravel().astype(np.int32)); me.polygons.add(len(f)); me.polygons.foreach_set("loop_start", np.arange(0, f.size, 4, dtype=np.int32)); me.polygons.foreach_set("loop_total", np.full(len(f), 4, np.int32)); me.polygons.foreach_set("use_smooth", np.ones(len(f), bool)); me.update(calc_edges=True)
    if attr is not None: at = me.attributes.new("depth", "FLOAT", "POINT"); at.data.foreach_set("value", attr(X, Y).ravel().astype(np.float32))
    me.materials.append(m); o = bpy.data.objects.new(name, me); K.sc.collection.objects.link(o); return o
def sea_mat():
    """colour by depth (pale over sand, turquoise lagoon, white line on the reef, deep blue), moving ripples and foam at the shore"""
    m = bpy.data.materials.new("sea"); m.use_nodes = True; nt = m.node_tree; N = nt.nodes.new; L = nt.links.new; b = nt.nodes["Principled BSDF"]; at = N("ShaderNodeAttribute"); at.attribute_name = "depth"; g = N("ShaderNodeNewGeometry")
    def noise(scale, det, w): n = N("ShaderNodeTexNoise"); n.noise_dimensions = "4D"; n.inputs["Scale"].default_value = scale; n.inputs["Detail"].default_value = det; n.inputs["W"].default_value = w; L(g.outputs["Position"], n.inputs["Vector"]); return n
    def mth(op, a, c): q = N("ShaderNodeMath"); q.operation = op; [L(v, q.inputs[i]) if hasattr(v, "links") else setattr(q.inputs[i], "default_value", v) for i, v in enumerate((a, c))]; return q.outputs[0]
    big = noise(0.06, 4, 0); d = mth("ADD", at.outputs["Fac"], mth("MULTIPLY", mth("SUBTRACT", big.outputs["Fac"], 0.5), 2.2)); mr = N("ShaderNodeMapRange"); mr.inputs["From Min"].default_value = 0.0; mr.inputs["From Max"].default_value = 9.0; L(mth("MAXIMUM", d, mth("MULTIPLY", at.outputs["Fac"], 0.6)), mr.inputs["Value"]); cr = N("ShaderNodeValToRGB"); L(mr.outputs[0], cr.inputs[0]); e = cr.color_ramp.elements; e[0].position = 0.0; e[0].color = lin("#8cefe2"); e[1].position = 1.0; e[1].color = lin("#0b63b8")
    for p, c in ((0.035, "#4fe0da"), (0.13, "#22c8d2"), (0.34, "#1bb3d6"), (0.62, "#118cd0")): q = e.new(p); q.color = lin(c)
    fn = noise(1.3, 5, 0); foam = N("ShaderNodeMapRange"); foam.interpolation_type = "SMOOTHSTEP"; foam.inputs["From Min"].default_value = 0.10; foam.inputs["From Max"].default_value = 0.0; L(mth("ADD", at.outputs["Fac"], mth("MULTIPLY", mth("SUBTRACT", fn.outputs["Fac"], 0.5), 0.34)), foam.inputs["Value"]); mx = N("ShaderNodeMix"); mx.data_type = "RGBA"; L(foam.outputs[0], mx.inputs[0]); L(cr.outputs[0], mx.inputs[6]); mx.inputs[7].default_value = (0.95, 0.98, 0.98, 1); L(mx.outputs[2], b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = 0.12; b.inputs["IOR"].default_value = 1.33; b.inputs["Specular IOR Level"].default_value = 0.35; r1, r2 = noise(0.55, 5, 0), noise(3.2, 4, 0); bp = N("ShaderNodeBump"); bp.inputs["Strength"].default_value = 0.30; bp.inputs["Distance"].default_value = 0.5; L(mth("ADD", r1.outputs["Fac"], mth("MULTIPLY", r2.outputs["Fac"], 0.22)), bp.inputs["Height"]); L(bp.outputs[0], b.inputs["Normal"])
    return m, [(r1, 0.55), (r2, 0.9), (fn, 0.30)], foam
def s8b():
    import dolfilm as DF
    PX, PY = 0.0, -11.5; pz = float(island_h(PX, PY)); sand = pbr("coast_sand_02", 3.2, tint="#fff3dc", bright=2.9, sat=0.55); grid("sand", -46, 46, -32, 32, 0.25, lambda x, y: island_h(x, y) + 0.02 * _n(x * 1.7, y * 1.7, 2) + 0.05 * _n(x * 0.5, y * 0.5, 4), sand); sm, waves, foam = sea_mat(); dep = lambda x, y: np.maximum(0, -island_h(x, y)); grid("sea", -240, 240, -240, 240, 0.8, lambda x, y: 0 * x, sm, dep); K.ground("far", -5000, 5000, -2000, 6000, sm, z=-0.05); fo = bpy.data.objects["far"]; a = fo.data.attributes.new("depth", "FLOAT", "POINT"); a.data.foreach_set("value", [30.0] * len(fo.data.vertices))
    rs = random.Random(12); base = [K.group(lambda i=i, h=h: DF.palm((0, 0, -0.15), h, 30 + i), name="palm") for i, h in enumerate((8.5, 7.2, 9.6, 6.4))]; spots = []
    while len(spots) < 30:
        x, y = rs.uniform(-29, 29), rs.uniform(-9, 16)
        if float(island_h(x, y)) < 1.0 or (abs(x - PX) < 6.5 and y < 0.5) or abs(x - PX) < 2.6 or any(math.hypot(x - p, y - q) < 2.6 for p, q in spots): continue
        spots.append((x, y))
    for i, (x, y) in enumerate(spots): o = base[i] if i < 4 else K.copy(base[i % 4], (0, 0, 0)); o.location = (x, y, float(island_h(x, y))); o.rotation_euler = (0, 0, rs.uniform(0, 6.28)); o.scale = (rs.uniform(0.85, 1.15),) * 3
    for m in ("frond", "frondd"): mm = mat(m, {"frond": "#6b7f45", "frondd": "#8d7a45"}[m], 0.6); mm.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = lin({"frond": "#4f8f36", "frondd": "#9a8a45"}[m])
    bs = [K.group(lambda i=i: DF.palm((0, 0, -0.5), 0.55, 50 + i), name="bush") for i in range(2)]; ok = lambda x, y: float(island_h(x, y)) > 1.0 and not (abs(x - PX) < 5.8 and y < -1.5)
    for i in range(70):
        x, y = rs.uniform(-29, 29), rs.uniform(-8, 15)
        while not ok(x, y): x, y = rs.uniform(-29, 29), rs.uniform(-8, 15)
        o = bs[i] if i < 2 else K.copy(bs[i % 2], (0, 0, 0)); o.location = (x, y, float(island_h(x, y))); o.rotation_euler = (0, 0, rs.uniform(0, 6.28)); o.scale = (rs.uniform(0.4, 0.75),) * 3
    # the money: a big heap of bundles, a few sacks at its foot, loose notes on the sand
    wd = A.wad(); R, H, SC = 4.5, 4.4, 4.2; prof = lambda r: H * (0.55 * max(0.0, 1 - r / R) + 0.45 * max(0.0, 1 - (r / R) ** 2)) ; hz = lambda x, y: float(island_h(x, y)); pl = []; rs = random.Random(3)
    for k in range(2100): u = rs.random(); r = R * math.sqrt(u) * 1.02; a = rs.uniform(0, 6.283); e = 0.12; sl = (prof(max(0, r - e)) - prof(r + e)) / (2 * e); n = V((math.cos(a) * sl, math.sin(a) * sl, 1)).normalized(); q = n.to_track_quat("Z", "Y") @ Euler((rs.uniform(-.30, .30), rs.uniform(-.30, .30), rs.uniform(0, 6.283))).to_quaternion(); pl.append(((PX + r * math.cos(a), PY + r * math.sin(a), hz(PX + r * math.cos(a), PY + r * math.sin(a)) + prof(r) + rs.uniform(-0.05, 0.06)), tuple(q.to_euler()), SC))
    for k in range(46): a = rs.uniform(0, 6.283); r = R * rs.uniform(1.0, 1.38); x, y = PX + r * math.cos(a), PY + r * math.sin(a); pl.append(((x, y, float(island_h(x, y)) + 0.02), (rs.uniform(-.1, .1), rs.uniform(-.1, .1), rs.uniform(0, 6.283)), SC))
    A.copies(wd, pl); K.sheet("core", 1, 1, mat("core", "#c9cdb4", 0.9), lambda u, v: (PX + R * v * math.cos(6.2832 * u), PY + R * v * math.sin(6.2832 * u), hz(PX + R * v * math.cos(6.2832 * u), PY + R * v * math.sin(6.2832 * u)) + prof(R * v) * 0.96 - 0.16), 64, 16)
    bg = [A.money_bag(0.62, i) for i in range(3)]; [(setattr(o, "location", (x, y, float(island_h(x, y)) - 0.03)), setattr(o, "rotation_euler", (0, 0, r))) for o, (x, y, r) in zip(bg, ((-3.6, PY - 3.5, 0.3), (3.5, PY - 3.7, -0.25), (-4.9, PY - 2.0, 0.5)))]
    K.world("kloofendal_48d_partly_cloudy_puresky", 1.1, rot=210, tint="#c6e4ff", cam_strength=1.7); K.sun(-58, 48, 7.5, 0.5, "#fff0d0"); K.sc.view_settings.exposure = 0.10
    def pose(t):
        k = ease(25.1, 27.5, t); k = 1 - (1 - (t - 25.3) / 2.35) ** 2.6 if t < 27.65 else 1.0; d = lerp(96, 14.0, k); el = math.radians(lerp(47, 9.0, k)); az = math.radians(lerp(-112, -87, k)); tg = V((PX, lerp(-2, PY, k), lerp(0, 3.3, k))); c = tg + V((d * math.cos(el) * math.cos(az), d * math.cos(el) * math.sin(az), d * math.sin(el))); K.camera(c, tuple(tg), lerp(30, 31, k), 11.0, d)
        for n, sp in waves: n.inputs["W"].default_value = (t - 25.3) * sp
        foam.inputs["From Min"].default_value = 0.10 + 0.05 * math.sin(t * 2.2); K.sc["glow"] = [0, 0, 0, 1, 0]
    pose.blur = 0.5; return pose
