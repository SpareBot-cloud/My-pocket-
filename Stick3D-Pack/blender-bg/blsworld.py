# The mountain pass of the blastpipe Short (style V1.2). One double-track line, described by arc length s: flat valley (s < 230), a hard winding climb, the summit at s = 1300,
# then down the far side. Everything (terrain, rails, ballast, trees, trains, cameras) is placed by (s, d): d = metres to the LEFT of the middle of the two tracks.
# Green train = left track d = +GD, silver train = right track d = -GD. Heights are metres, rail top = Zl(s).
import os, sys, math, random, json
import numpy as np
import bpy, bmesh
from mathutils import Vector, Matrix
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import jetscene as JS, jet as J, kfworld as KW, grvworld as GW
from jet import mat, lin, tube, loft, finish, V
from kfworld import pbr_nodes, macro, TGAUGE
from scipy.spatial import cKDTree
JS.PH = os.path.expanduser(os.environ.get("TUN_PH", "~/.cache/tun_ph")); CARDS = os.path.expanduser("~/.cache/bls_gen/trees")
GD = 2.25; BAL, FORM = GW.BAL, GW.FORM; HB = 5.5                 # HB = half width of the track bed (sndworld.py: 2.75 for a single line)
sm = lambda v: (lambda t: t * t * (3 - 2 * t))(np.clip(v, 0.0, 1.0))
# ---------------------------------------------------------------- the line
DS = 1.0; SS = np.arange(-600.0, 2600.0 + 1e-6, DS)
def _kappa(s):
    k = np.zeros_like(s)
    for a, b, c in ((260, 600, 1 / 430.0), (640, 930, -1 / 360.0), (960, 1150, 1 / 420.0), (1500, 1860, -1 / 380.0), (1900, 2200, 1 / 420.0)): k += c * sm((s - a) / 40.0) * (1 - sm((s - b) / 40.0))
    return k
def _grade(s): return 0.072 * sm((s - 235) / 90.0) * (1 - sm((s - 1200) / 100.0)) - 0.060 * sm((s - 1300) / 110.0) * (1 - sm((s - 2300) / 100.0))
_A = np.cumsum(_kappa(SS)) * DS; _X = np.cumsum(np.cos(_A)) * DS; _Y = np.cumsum(np.sin(_A)) * DS; _Z = np.cumsum(_grade(SS)) * DS
_i0 = int(np.argmin(np.abs(SS))); _X -= _X[_i0]; _Y -= _Y[_i0]; _Z -= _Z[_i0]
_TREE = cKDTree(np.stack([_X, _Y], 1))
def at(s):
    """x, y, z(rail top), heading, grade at arc length s (arrays or numbers)"""
    s = np.asarray(s, float); return np.interp(s, SS, _X), np.interp(s, SS, _Y), np.interp(s, SS, _Z), np.interp(s, SS, _A), np.interp(s, SS, _grade(SS))
def P(s, d=0.0, h=0.0):
    x, y, z, a, g = at(s); return V((float(x - d * math.sin(a)), float(y + d * math.cos(a)), float(z + h)))
def sd(x, y):
    x = np.asarray(x, float); y = np.asarray(y, float); _, i = _TREE.query(np.stack([x.ravel(), y.ravel()], 1)); a = _A[i]; dx, dy = x.ravel() - _X[i], y.ravel() - _Y[i]
    return (SS[i] + dx * np.cos(a) + dy * np.sin(a)).reshape(x.shape), (np.hypot(dx, dy) * np.sign(-dx * np.sin(a) + dy * np.cos(a))).reshape(x.shape)
# ---------------------------------------------------------------- noise (numpy)
def _hash(ix, iy, seed): h = (ix.astype(np.int64) * 374761393 + iy.astype(np.int64) * 668265263 + seed * 2147483647) & 0xFFFFFFFF; h = ((h ^ (h >> 13)) * 1274126177) & 0xFFFFFFFF; return ((h ^ (h >> 16)) & 0xFFFFFF) / float(0xFFFFFF)
def vn(x, y, seed=0):
    ix, iy = np.floor(x), np.floor(y); fx, fy = x - ix, y - iy; fx = fx * fx * fx * (fx * (fx * 6 - 15) + 10); fy = fy * fy * fy * (fy * (fy * 6 - 15) + 10); a, b, c, d = _hash(ix, iy, seed), _hash(ix + 1, iy, seed), _hash(ix, iy + 1, seed), _hash(ix + 1, iy + 1, seed); return (a + (b - a) * fx) * (1 - fy) + (c + (d - c) * fx) * fy
def fbm(x, y, seed=0, o=5, g=0.5):
    x = np.asarray(x, float); y = np.asarray(y, float); r = 0.0; w = 1.0; t = 0.0; c, s_ = math.cos(0.6), math.sin(0.6)
    for k in range(o): r = r + w * vn(x, y, seed + k * 17); t += w; w *= g; x, y = 2.03 * (x * c - y * s_), 2.03 * (x * s_ + y * c)
    return r / t
def ridged(x, y, seed=0, o=5):
    x = np.asarray(x, float); y = np.asarray(y, float); r = 0.0; w = 1.0; t = 0.0; c, s_ = math.cos(0.7), math.sin(0.7)
    for k in range(o): r = r + w * (1 - np.abs(2 * vn(x, y, seed + k * 31) - 1)) ** 2; t += w; w *= 0.5; x, y = 2.05 * (x * c - y * s_), 2.05 * (x * s_ + y * c)
    return r / t
# ---------------------------------------------------------------- the ground
SIDING = None                                   # (s where the points start, length of the turnout, extra offset): third track on the right
def bed_half_right(s): return np.where((SIDING is not None) & True, HB + (sm((np.asarray(s, float) - SIDING[0]) / SIDING[1]) * SIDING[2] if SIDING else 0.0), HB)
def natural(s, d, x, y):
    """hillside height relative to rail top. Valley part: level meadows, hills far out. Climb: mountain on the left, a falling slope with a stream on the right. Summit: a notch between two shoulders"""
    a = np.abs(d); left = d > 0; pas = sm((s - 180) / 260.0) * (1 - 0.35 * sm((s - 1420) / 200.0)); summ = np.exp(-((s - 1300) / 130.0) ** 2); far = sm((s - 1380) / 160.0)
    start = 150.0 * (1 - pas) + 15.0 * pas; spur = 0.65 + 0.8 * fbm(s / 170.0 + 5.0, left * 7.0 + 0.0 * s, 41, 3)
    u = np.maximum(0.0, a - start); rise = (0.60 * u * spur + 0.0014 * u * u); rise = 250.0 * (1 - np.exp(-rise / 250.0)); big = (ridged(x / 330.0, y / 330.0, 5) - 0.45) * 95.0 * sm((u - 45) / 260.0); mid = (fbm(x / 52.0, y / 52.0, 12, 5) - 0.5) * (3.0 + 17.0 * sm(u / 90.0)); knob = np.maximum(0, ridged(x / 23.0, y / 23.0, 77, 4) - 0.62) * 13.0 * sm((u - 8) / 30.0)
    crag = lambda uu, sd_: (sm((ridged(x / 105.0, y / 105.0, sd_, 5) - 0.50) / 0.07) * 15.0 + sm((ridged(x / 44.0, y / 44.0, sd_ + 7, 5) - 0.56) / 0.06) * 6.0) * sm((uu - 22) / 45.0)
    up = rise + big + mid + knob + crag(u, 201)
    drop = -15.0 * pas * (1 - summ) * (1 - 0.0 * far) * sm((a - 9.0) / 42.0); drop = drop - 42.0 * far * sm((a - 14.0) / 120.0); u2 = np.maximum(0.0, a - (72.0 + 75.0 * (1 - pas) + 190.0 * far)); rise2 = 230.0 * (1 - np.exp(-(0.52 * u2 * spur + 0.0013 * u2 * u2) / 230.0))
    dn = drop + rise2 + (ridged(x / 330.0, y / 330.0, 9) - 0.45) * 95.0 * sm((u2 - 40) / 260.0) + (fbm(x / 52.0, y / 52.0, 13, 5) - 0.5) * (2.5 + 15.0 * sm(u2 / 90.0)) + np.maximum(0, ridged(x / 23.0, y / 23.0, 79, 4) - 0.62) * 11.0 * sm((u2 - 5) / 30.0) + crag(u2, 301)
    dn = dn * (1 - summ) + (up * 0.8) * summ
    roll = (fbm(x / 9.0, y / 9.0, 3, 4) - 0.5) * 1.1
    return np.where(left, up, dn) + roll - 0.75 + 1.5 * summ * sm((a - 8) / 12.0)
def ground(x, y, wantsd=False):
    x = np.asarray(x, float); y = np.asarray(y, float); s, d = sd(x, y); z = np.interp(s, SS, _Z); a = np.abs(d); hr = np.where(d < 0, bed_half_right(s), HB)
    form = np.where(a < hr + 0.7, FORM, FORM - 0.55 * sm((a - hr - 0.7) / 0.9) + 0.40 * sm((a - hr - 2.2) / 1.0)); w = sm((a - hr - 2.6) / 7.0); g = z + form * (1 - w) + natural(s, d, x, y) * w
    return (g, s, d) if wantsd else g
def hue(x, y): return np.clip(0.36 + (fbm(x / 58.0, y / 58.0, 301, 4) - 0.5) * 2.2 + (fbm(x / 9.0, y / 9.0, 311, 3) - 0.5) * 1.1, 0.0, 1.0)      # 0 olive grass .. 0.6 straw .. 1 russet bracken
HUES = ((0.0, "#4c6a2a"), (0.34, "#667a33"), (0.62, "#8f8a48"), (0.84, "#8f6c3a"), (1.0, "#70462a"))
def ramp(nt, fac, gain=1.0):
    cr = nt.nodes.new("ShaderNodeValToRGB"); e = cr.color_ramp.elements; e[0].position, e[1].position = 0.0, 1.0
    for i, (pos, hx) in enumerate(HUES): q = e[0] if i == 0 else e[len(e) - 1] if i == len(HUES) - 1 else e.new(pos); c = lin(hx); q.color = (c[0] * gain, c[1] * gain, c[2] * gain, 1)
    nt.links.new(fac, cr.inputs["Fac"]); return cr.outputs["Color"]
gz = lambda x, y: float(ground(np.array([x]), np.array([y]))[0])
def water_level(s): return np.interp(s, SS, _Z) - 14.2
# ---------------------------------------------------------------- terrain meshes
ROCK = "#8b99a8"                                                                        # tint of the bare rock
def _hill_mat(name="hill"):
    """autumn hillside: tawny grass, olive grass and russet bracken in patches, grey rock where it is steep, dark earth on the formation"""
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; b = nt.nodes["Principled BSDF"]; N = nt.nodes.new; Lk = nt.links.new
    gc, gr, gn = pbr_nodes(nt, "aerial_grass_rock", 14.0, tint="#c9b88a"); lc, lr, ln = pbr_nodes(nt, "forest_leaves_02", 3.0, tint="#8d7358"); rc, rr, rn = pbr_nodes(nt, "rock_face_03", 9.0, tint=ROCK); ec, er, en = pbr_nodes(nt, "brown_mud_leaves_01", 3.0, tint="#8d7a66")
    def noise(scale, lo, hi, w):
        tc = N("ShaderNodeTexCoord"); n = N("ShaderNodeTexNoise"); n.noise_dimensions = "4D"; n.inputs["Scale"].default_value = scale; n.inputs["Detail"].default_value = 6; n.inputs["W"].default_value = w; Lk(tc.outputs["Object"], n.inputs["Vector"]); r = N("ShaderNodeMapRange"); r.inputs["From Min"].default_value = lo; r.inputs["From Max"].default_value = hi; Lk(n.outputs["Fac"], r.inputs["Value"]); return r.outputs[0]
    def mix(f, a, b_, t="RGBA"):
        x = N("ShaderNodeMix"); x.data_type = t; i = {"RGBA": (6, 7, 2), "FLOAT": (2, 3, 0), "VECTOR": (4, 5, 1)}[t]; Lk(f, x.inputs[0]) if not isinstance(f, float) else setattr(x.inputs[0], "default_value", f); Lk(a, x.inputs[i[0]]) if not isinstance(a, tuple) else setattr(x.inputs[i[0]], "default_value", a); Lk(b_, x.inputs[i[1]]) if not isinstance(b_, tuple) else setattr(x.inputs[i[1]], "default_value", b_); return x.outputs[i[2]]
    def mul(a, c): x = N("ShaderNodeMix"); x.data_type = "RGBA"; x.blend_type = "MULTIPLY"; x.inputs[0].default_value = 1.0; Lk(a, x.inputs[6]); Lk(c, x.inputs[7]) if not isinstance(c, tuple) else setattr(x.inputs[7], "default_value", c); return x.outputs[2]
    ah = N("ShaderNodeAttribute"); ah.attribute_name = "hue"; c3 = ramp(nt, ah.outputs["Fac"], 0.80)
    bw = N("ShaderNodeRGBToBW"); Lk(gc, bw.inputs[0]); g = N("ShaderNodeMapRange"); g.inputs["From Max"].default_value = 0.30; g.inputs["To Min"].default_value = 0.45; g.inputs["To Max"].default_value = 1.5; Lk(bw.outputs[0], g.inputs["Value"]); hc = mul(c3, g.outputs[0]); spk = noise(0.34, 0.36, 0.64, 21.0); sg = N("ShaderNodeMapRange"); sg.inputs["To Min"].default_value = 0.55; sg.inputs["To Max"].default_value = 1.35; Lk(spk, sg.inputs["Value"]); hc = mul(hc, sg.outputs[0]); hc = mix(noise(0.05, 0.62, 0.74, 11.0), hc, lc)
    geo = N("ShaderNodeNewGeometry"); sp = N("ShaderNodeSeparateXYZ"); Lk(geo.outputs["Normal"], sp.inputs[0]); st = N("ShaderNodeMapRange"); st.inputs["From Min"].default_value = 0.84; st.inputs["From Max"].default_value = 0.70; Lk(sp.outputs["Z"], st.inputs["Value"]); rk = macro(nt, rc, 0.05, 0.75, 1.15, 2.0)
    at_ = N("ShaderNodeAttribute"); at_.attribute_name = "zone"; col = mix(st.outputs[0], hc, rk); col = mix(at_.outputs["Fac"], col, ec); Lk(col, b.inputs["Base Color"]); r = mix(st.outputs[0], gr, rr, "FLOAT"); r = mix(at_.outputs["Fac"], r, er, "FLOAT"); wet = N("ShaderNodeMath"); wet.operation = "MULTIPLY"; wet.inputs[1].default_value = 1.0 - 0.25 * GW.WET; Lk(r, wet.inputs[0]); Lk(wet.outputs[0], b.inputs["Roughness"]); n = mix(st.outputs[0], gn, rn, "VECTOR"); n = mix(at_.outputs["Fac"], n, en, "VECTOR"); Lk(n, b.inputs["Normal"]); b.inputs["Specular IOR Level"].default_value = 0.25; return m
def _mesh(name, X, Y, Z, zone, m, keep=None):
    ny, nx = X.shape; verts = np.stack([X.ravel(), Y.ravel(), Z.ravel()], 1).astype(np.float32); i = np.arange((ny - 1) * nx).reshape(ny - 1, nx)[:, :-1].ravel(); f = np.stack([i, i + 1, i + nx + 1, i + nx], 1)
    if keep is not None: k = keep.ravel(); f = f[k[f].any(1)]
    me = bpy.data.meshes.new(name); me.vertices.add(len(verts)); me.vertices.foreach_set("co", verts.ravel()); me.loops.add(f.size); me.loops.foreach_set("vertex_index", f.ravel().astype(np.int32)); me.polygons.add(len(f)); me.polygons.foreach_set("loop_start", (np.arange(len(f)) * 4).astype(np.int32)); me.polygons.foreach_set("use_smooth", np.ones(len(f), bool)); me.update(); me.validate()
    at_ = me.attributes.new("zone", "FLOAT", "POINT"); at_.data.foreach_set("value", zone.ravel().astype(np.float32)); me.attributes.new("hue", "FLOAT", "POINT").data.foreach_set("value", hue(X.ravel(), Y.ravel()).astype(np.float32)); me.materials.append(m); o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o); return o
CUTS = {}
def settled(X, Y, Z, D, fine=60.0):
    """height of the hill as it is drawn (coarse cells, needle points taken off), so no tree or bush floats over it; the strip beside the line keeps its exact height"""
    from scipy.ndimage import map_coordinates
    out = np.array(Z, float)
    for nm in ("far", "mid"):
        if nm in CUTS: gx, gy, st, g = CUTS[nm]; i, j = (Y - gy) / st, (X - gx) / st; ins = (i >= 0) & (j >= 0) & (i <= g.shape[0] - 1) & (j <= g.shape[1] - 1); out = np.where(ins, map_coordinates(g, [i, j], order=1, mode="nearest"), out)
    return np.where(np.abs(D) < fine, Z, out)
def terrain(s0, s1, cx, cy, fine=60.0):
    """near strip (s, d) mesh round the line + a mid grid round (cx, cy) + a coarse far grid of mountains"""
    m = _hill_mat(); d = [0.0]; st = 0.35
    while d[-1] < fine: st = min(st * 1.05, 1.3); d.append(d[-1] + st)
    d = np.array([-v for v in d[:0:-1]] + d); s = np.arange(s0, s1 + 1e-6, 1.6); S, D = np.meshgrid(s, d); x, y, z, a, g = at(S); X, Y = x - D * np.sin(a), y + D * np.cos(a); Z = ground(X, Y); hr = np.where(D < 0, bed_half_right(S), HB); _mesh("near", X, Y, Z, 1 - sm((np.abs(D) - hr - 0.7) / 1.3), m)
    for nm, R, step, drop in (("mid", 640.0, 4.0, 0.25), ("far", 3400.0, 17.0, 5.0)):
        gx = np.arange(cx - R, cx + R + 1e-6, step); gy = np.arange(cy - R, cy + R + 1e-6, step); X, Y = np.meshgrid(gx, gy); Z, S_, D_ = ground(X, Y, True); inn = (np.abs(D_) < fine - 6) & (S_ > s0 + 3) & (S_ < s1 - 3)
        if nm == "far": q = np.maximum(np.abs(X - cx), np.abs(Y - cy)); Z = Z - 6.0 * (q < 620); k = ~((q < 590))
        else: k = ~inn
        for _ in range(3): q = np.pad(Z, 1, mode="edge"); Z = np.minimum(Z, (q[:-2, 1:-1] + q[2:, 1:-1] + q[1:-1, :-2] + q[1:-1, 2:]) / 4 + 0.3 * step)          # no single needle points on the crags
        Z = Z - np.where(inn, 4.0, 0.0) - drop * (nm == "far"); CUTS[nm] = (gx[0], gy[0], step, Z); hr = np.where(D_ < 0, bed_half_right(S_), HB); _mesh(nm, X, Y, Z, 1 - sm((np.abs(D_) - hr - 0.7) / 1.3), m, k)
def stream(s0, s1):
    """the burn at the foot of the right-hand slope: a rough dark ribbon with bright riffles"""
    m = bpy.data.materials.new("burn"); m.use_nodes = True; nt = m.node_tree; b = nt.nodes["Principled BSDF"]; b.inputs["Base Color"].default_value = lin("#26312f"); b.inputs["Roughness"].default_value = 0.12; tc = nt.nodes.new("ShaderNodeTexCoord"); nz = nt.nodes.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 1.1; nz.inputs["Detail"].default_value = 8; nt.links.new(tc.outputs["Object"], nz.inputs["Vector"]); bp = nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = 0.5; nt.links.new(nz.outputs["Fac"], bp.inputs["Height"]); nt.links.new(bp.outputs[0], b.inputs["Normal"])
    s = np.arange(s0, s1, 3.0); rows = []
    for d_ in (0.0, 1.0):
        c = -62.0 + 9.0 * (fbm(s / 60.0, 0 * s, 5) - 0.5) * 2; w = 5.0 + 3.0 * fbm(s / 25.0, 0 * s + 3, 6); rows.append(c + (d_ - 0.5) * 2 * w)
    D = np.stack(rows); S = np.stack([s, s]); x, y, z, a, g = at(S); X, Y = x - D * np.sin(a), y + D * np.cos(a); cx_, cy_ = X.mean(0), Y.mean(0); zz = ground(cx_, cy_) + 0.35; k = np.ones(9) / 9; zz = np.convolve(np.pad(zz, 4, mode="edge"), k, "valid"); _mesh("burn", X, Y, np.stack([zz, zz]), np.zeros_like(X), m)
# ---------------------------------------------------------------- track
def off_main(d): return lambda s: np.full_like(np.asarray(s, float), d)
def off_siding(s): return -GD - SIDING[2] * sm((np.asarray(s, float) - SIDING[0]) / SIDING[1])
def _pts(s, off, h=0.0, lat=0.0):
    s = np.asarray(s, float); d = off(s); x, y, z, a, g = at(s); dd = (off(s + 0.5) - off(s - 0.5)); a2 = a + np.arctan(dd); return x - d * np.sin(a) - lat * np.sin(a2), y + d * np.cos(a) + lat * np.cos(a2), z + h, a2, g
def rail(off, s0, s1, name):
    m = mat("railtop", "#9a9da2", 0.22, 0.95, grime=0.2); m2 = mat("railside", "#5a4032", 0.6, 0.5, grime=0.5)
    prof = [(-0.035, 0.0), (0.035, 0.0), (0.035, -0.04), (0.012, -0.05), (0.012, -0.135), (0.075, -0.15), (0.075, -0.17), (-0.075, -0.17), (-0.075, -0.15), (-0.012, -0.135), (-0.012, -0.05), (-0.035, -0.04)]
    s = np.arange(s0, s1 + 1e-6, 1.5)
    for sg in (-1, 1):
        rings = [_pts(s, off, h, sg * TGAUGE / 2 + u) for u, h in prof]; R = [[V((float(r[0][i]), float(r[1][i]), float(r[2][i]))) for r in rings] for i in range(len(s))]; loft(f"rail_{name}{sg}", R, [m, m2], mat_fn=lambda i, j: 0 if j == 0 else 1, crease=30.0)
def ties(off, s0, s1, name, wet=0.7, skip=None):
    TIES.append((off, s0 + 0.3, s1)); m = GW.pbr("tiewood", "weathered_planks", 0.9, tint="#5b4c3e", wet=wet) if "tiewood" not in bpy.data.materials else bpy.data.materials["tiewood"]; ch = mat("chair", "#4a3328", 0.55, 0.6, grime=0.5); S = np.arange(s0 + 0.3, s1, 0.62); S = np.array([q for q in S if not (skip and skip(q))]); x, y, z, a, g = _pts(S, off); n = len(S); rg = np.random.default_rng(4); a = a + rg.uniform(-0.012, 0.012, n); ex = np.stack([np.cos(a), np.sin(a), g], 1); ex /= np.linalg.norm(ex, axis=1)[:, None]; ey = np.stack([-np.sin(a), np.cos(a), 0 * a], 1); ez = np.cross(ex, ey); c = np.stack([x, y, z], 1); lo, la = rg.uniform(-.02, .02, n)[:, None], rg.uniform(-.03, .03, n)[:, None]
    boxes("ties" + name, c + ex * lo + ey * la + ez * GW.TIE_Z, ex, ey, ez, (0.26, 2.6, 0.20), m); [boxes("chairs" + name, c + ey * (sg * TGAUGE / 2) + ez * -0.15, ex, ey, ez, (0.17, 0.36, 0.05), ch) for sg in (-1, 1)]
def boxes(name, c, ex, ey, ez, size, m):
    """many boxes in one mesh (centre + axes per box)"""
    k = np.array([[-1, -1, -1], [1, -1, -1], [1, 1, -1], [-1, 1, -1], [-1, -1, 1], [1, -1, 1], [1, 1, 1], [-1, 1, 1]]) * 0.5 * np.array(size); v = c[:, None] + k[None, :, 0:1] * ex[:, None] + k[None, :, 1:2] * ey[:, None] + k[None, :, 2:3] * ez[:, None]; q = np.array([[0, 3, 2, 1], [4, 5, 6, 7], [0, 1, 5, 4], [1, 2, 6, 5], [2, 3, 7, 6], [3, 0, 4, 7]]); f = (q[None] + 8 * np.arange(len(c))[:, None, None]).reshape(-1, 4)
    me = bpy.data.meshes.new(name); me.from_pydata(v.reshape(-1, 3).tolist(), [], f.tolist()); me.materials.append(m); o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o); return o
def surf(s, d):
    """top of the ballast relative to rail top"""
    hr = np.where(np.asarray(d) < 0, bed_half_right(s), HB); a = np.abs(d); e = hr - 1.25; return np.where(a <= e, BAL, np.maximum(FORM + 0.04, BAL - (a - e) * 0.42))
TIES = []                                        # (track offset function, first sleeper, end) of every laid track: stones keep off the sleepers
def ballast_bed(s0, s1):
    m = GW.pbr("ballastbase", "rocky_gravel", 0.9, tint="#97938e", nstr=1.8, wet=GW.WET); s = np.arange(s0, s1 + 1e-6, 3.0); rings = []
    for q in s:
        hr = float(bed_half_right(q)); rings.append([P(q, d, h) for d, h in ((-hr, FORM - 0.05), (-hr + 1.25, BAL - 0.035), (HB - 1.25, BAL - 0.035), (HB, FORM - 0.05))])
    loft("bed", rings, [m], closed=False, crease=60.0)
def track(s0, s1, skip=None, wet=0.7):
    ballast_bed(s0, s1); rail(off_main(GD), s0, s1, "G"); rail(off_main(-GD), s0, s1, "S"); ties(off_main(GD), s0, s1, "G", wet); ties(off_main(-GD), s0, s1, "S", wet)
    if SIDING: a = SIDING[0]; rail(off_siding, a, s1, "X"); ties(off_siding, a + SIDING[1] * 0.45, s1, "X", wet)
def place(root, s, off=None, d=0.0):
    """stand a vehicle on the line: origin at arc length s"""
    off = off or off_main(d); x, y, z, a, g = _pts(np.array([s]), off); root.matrix_world = Matrix.Translation((float(x[0]), float(y[0]), float(z[0]))) @ Matrix.Rotation(float(a[0]), 4, "Z") @ Matrix.Rotation(-math.atan(float(g[0])), 4, "Y")
# ---------------------------------------------------------------- lineside
def poles(s0, s1, d=9.6, gap=46.0):
    w = mat("polewood", "#4c4136", 0.8, grime=0.5); ins = mat("insul2", "#e4e4de", 0.3, coat=0.4); wr = mat("wire", "#24262a", 0.5, 0.6); prev = None
    for s in np.arange(math.ceil(s0 / gap) * gap, s1, gap):
        p = P(s, d); p.z = gz(p.x, p.y); a = float(at(s)[3]); u = V((-math.sin(a), math.cos(a), 0)); tube("pole", p - V((0, 0, 0.5)), p + V((0, 0, 7.4)), 0.13, w, n=9, r2=0.095); tops = []
        for h in (6.4, 7.0):
            c = p + V((0, 0, h)); tube("xarm", c - u * 1.0, c + u * 1.0, 0.055, w, n=4)
            for k in (-0.9, -0.45, 0.45, 0.9): q = c + u * k; tube("ins", q, q + V((0, 0, 0.17)), 0.035, ins, n=8); tops.append(q + V((0, 0, 0.16)))
        if prev:
            for a_, b_ in zip(prev, tops):
                pts = [a_.lerp(b_, k / 8) - V((0, 0, 0.55 * 4 * (k / 8) * (1 - k / 8))) for k in range(9)]; [tube("tw", q0, q1, 0.008, wr, n=3) for q0, q1 in zip(pts, pts[1:])]
        prev = tops
def fence(s0, s1, d, gap=2.6):
    """lineside post-and-wire fence, following the ground"""
    w = mat("postwood", "#6b5d4c", 0.85, grime=0.5); wr = mat("fwire", "#7b7d7f", 0.4, 0.8); prev = None; rnd = random.Random(int(s0 + d))
    for s in np.arange(s0, s1, gap):
        p = P(s, d); p.z = gz(p.x, p.y); h = 1.15 * rnd.uniform(0.92, 1.05); t = p + V((rnd.uniform(-.05, .05), rnd.uniform(-.05, .05), h)); tube("fpost", p - V((0, 0, 0.2)), t, 0.05, w, n=6)
        if prev: [tube("fw", prev[0] + (prev[1] - prev[0]) * k, p + (t - p) * k, 0.005, wr, n=3) for k in (0.35, 0.65, 0.92)]
        prev = (p, t)
def milepost(s, d, n, h=2.0):
    """white iron post with the number of miles (faces oncoming trains)"""
    import blsloco as BL
    p = P(s, d); p.z = gz(p.x, p.y); a = float(at(s)[3]); m = mat("mpwhite", "#e8e6de", 0.4, coat=0.3, grime=0.3); k = mat("mpblack", "#121316", 0.4); J.box("mp", p + V((0, 0, h / 2 - 0.13)), (0.09, 0.09, h - 0.26), k); J.box("mpb", p + V((0, 0, h)), (0.06, 0.8, 0.55), m, rot=(0, 0, a), bevel=0.02); t = V((math.cos(a), math.sin(a), 0)); [BL.text(str(n), 0.42, p + V((0, 0, h)) - t * 0.034 * q, (math.radians(90), 0, a - q * math.radians(90)), k) for q in (1, -1)]
