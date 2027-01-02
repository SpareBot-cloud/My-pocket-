# The wet autumn mountain line of the bucket-of-sand Short (style V1.2): the blastpipe mountain (blsworld.py / blsveg.py) with a SINGLE track (d = 0), a sharp curve on a cliff at the
# bottom (s 30..170), a long 1-in-14 climb and the summit at s = 1300. d > 0 = mountain side, d < 0 = valley side (camera side). Uphill = +s = to the right in the pictures.
# Also here: real wet leaves (meshes, glossy) on rails, sleepers and stones, the stone wall under the curve, the speed board, loose sand on the rail.
import os, sys, math, random
import numpy as np
import bpy, bmesh
from mathutils import Vector, Matrix
from scipy.spatial import cKDTree
from PIL import Image, ImageDraw, ImageFilter
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import blsworld as BW, blsveg as VG, grvworld as GW, jet as J, kfworld as KW
from jet import V, mat, box, tube, lin
GEN = os.path.expanduser("~/.cache/snd"); os.makedirs(GEN + "/pics", exist_ok=True); RAIL = KW.TGAUGE / 2; TIE_TOP = GW.TIE_Z + 0.10; sm = BW.sm; FORM, BAL = BW.FORM, BW.BAL
R_CURVE = 78.0
def _kappa(s):
    k = np.zeros_like(s)
    for a, b, c, w in ((30, 168, 1 / R_CURVE, 26.0), (330, 500, 1 / 300.0, 50.0), (560, 810, -1 / 270.0, 55.0), (880, 1060, 1 / 330.0, 50.0), (1420, 1640, 1 / 320.0, 50.0)): k += c * sm((s - a) / w) * (1 - sm((s - b) / w))
    return k
def _grade(s): return 0.095 * sm((s - 40) / 90.0) * (1 - sm((s - 1190) / 100.0)) - 0.045 * sm((s - 1330) / 120.0)
CL = lambda s: sm((s + 60) / 60.0) * (1 - sm((s - 215) / 70.0))                       # where the line runs along the cliff
_nat0 = BW.natural
TOP = (1170.0, 110.0)          # where the climb opens into the summit, and over how many metres
def natural(s, d, x, y):
    g = _nat0(np.maximum(s, 640.0 + 0 * s) if np.ndim(s) else max(s, 640.0), d, x, y); a = np.abs(d); c = CL(s); rk = (BW.ridged(x / 17.0, y / 17.0, 61, 5) - 0.45) * 7.0 + (BW.ridged(x / 5.0, y / 5.0, 67, 4) - 0.45) * 1.8
    spur = 17.0 * sm((a - 4.2) / 11.0) + 16.0 * sm((a - 17) / 30.0) + rk * sm((a - 4.5) / 5.0); cliff = -46.0 * sm((a - 3.4) / 17.0) - 26.0 * sm((a - 20) / 60.0) + rk * 1.3 * sm((a - 4.0) / 6.0)
    T = sm((s - TOP[0]) / TOP[1]); dome = -1.2 * sm((a - 5) / 14.0) - 26.0 * sm((a - 18) / 150.0) - 60.0 * sm((a - 120) / 500.0) + 5.0 * (BW.fbm(x / 60.0, y / 60.0, 71, 4) - 0.5) * sm((a - 8) / 30.0)          # the top of the line: open ground that falls away on both sides
    return (g + c * np.where(d > 0, spur, cliff)) * (1 - T) + dome * T
_ground0 = BW.ground
def ground(x, y, wantsd=False):
    x = np.asarray(x, float); y = np.asarray(y, float); g, s, d = _ground0(x, y, True); c = CL(s); z = np.interp(s, BW.SS, BW._Z); a = np.abs(d); k = sm((a - BW.HB - 0.35) / 1.9); g2 = z + FORM * (1 - k) + natural(s, d, x, y) * k; g = g * (1 - c) + g2 * c
    return (g, s, d) if wantsd else g
def install():
    """point the blastpipe world at this line (single track)"""
    BW.HB = 2.75; BW._kappa, BW._grade, BW.natural, BW.ground = _kappa, _grade, natural, ground; S = BW.SS
    BW._A = np.cumsum(_kappa(S)) * BW.DS; BW._X = np.cumsum(np.cos(BW._A)) * BW.DS; BW._Y = np.cumsum(np.sin(BW._A)) * BW.DS; BW._Z = np.cumsum(_grade(S)) * BW.DS; i = BW._i0; A0 = BW._A[int(np.argmin(np.abs(S - 700)))]
    c, q = math.cos(-A0), math.sin(-A0); X, Y = BW._X - BW._X[i], BW._Y - BW._Y[i]; BW._X, BW._Y = X * c - Y * q, X * q + Y * c; BW._A = BW._A - A0; BW._Z = BW._Z - BW._Z[i]; BW._TREE = cKDTree(np.stack([BW._X, BW._Y], 1))       # the main scene (s = 700) runs along +x
MAIN = BW.off_main(0.0)
def track(s0, s1, wet=0.7, hide=None):
    BW.ballast_bed(s0, s1); BW.rail(MAIN, s0, s1, "M"); m = mat("sndtop", "#d4d8dc", 0.30, 0.62, coat=0.3)
    for o in bpy.data.objects:
        if o.name.startswith("rail_M"):                                    # the head is worn bright by the wheels, top and both upper edges
            o.data.materials[0] = m; n = 12
            for i, p in enumerate(o.data.polygons):
                if p.material_index == 1 and i % n in (1, 11) and len(p.vertices) == 4: p.material_index = 0
    BW.ties(MAIN, s0, s1, "M", wet, hide)
# ---------------------------------------------------------------- wet leaves
def _leaf_shape(kind):
    """outline r(angle) of a leaf, stem toward -y; angle 0 = +y (tip)"""
    def spikes(t, lobes): return max(r * max(0.0, 1 - abs((t - a + math.pi) % (2 * math.pi) - math.pi) / w) ** p for a, r, w, p in lobes)
    if kind == "maple": L = [(0, 1.0, 0.44, 0.85), (0.92, 0.94, 0.42, 0.85), (-0.92, 0.94, 0.42, 0.85), (1.95, 0.62, 0.46, 0.9), (-1.95, 0.62, 0.46, 0.9), (0.30, 0.66, 0.20, 1.0), (-0.30, 0.66, 0.20, 1.0), (0.64, 0.62, 0.20, 1.0), (-0.64, 0.62, 0.20, 1.0), (1.22, 0.60, 0.20, 1.0), (-1.22, 0.60, 0.20, 1.0)]; return lambda t: max(0.30, spikes(t, L))
    if kind == "oak":
        def r(t): y = math.cos(t); u = abs(math.sin(t)); e = 1 / math.sqrt((u / 0.42) ** 2 + (y / 1.0) ** 2); return e * (1 - 0.20 * (0.5 + 0.5 * math.cos(9.0 * e * y * 1.15 + 0.6)) * min(1, u * 2.4))
        return r
    def r(t): y = math.cos(t); u = abs(math.sin(t)); return 1 / math.sqrt((u / (0.56 if y < 0.3 else 0.50)) ** 2 + y * y) * (1 + 0.14 * max(0, y) ** 9) * (1 + 0.018 * math.cos(46 * t))
    return r
def _leaf_pic(kind, seed):
    f = f"{GEN}/pics/leaf_{kind}{seed}.png"
    if os.path.exists(f): return f
    rnd = random.Random(seed); n = 512; rs = np.random.RandomState(seed); im = Image.new("L", (n, n), 150); d = ImageDraw.Draw(im); P = lambda x, y: (n / 2 + x * n / 2.1, n / 2 - y * n / 2.1)
    def vein(a, b, w, c): d.line([P(*a), P(*b)], fill=c, width=w)
    def branch(a, b, w, k):
        vein(a, b, w, 214); m = k
        for i in range(1, m):
            u = i / m; px, py = a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u; an = math.atan2(b[1] - a[1], b[0] - a[0]); L = math.hypot(b[0] - a[0], b[1] - a[1]) * 0.45 * (1 - 0.55 * u)
            for s in (-1, 1): q = an + s * 0.80; vein((px, py), (px + math.cos(q) * L, py + math.sin(q) * L), max(2, w // 3), 196)
    if kind == "maple": [branch((0, -0.30), (math.sin(a) * r, -0.05 + math.cos(a) * r), 9, 6) for a, r in ((0, 0.98), (0.92, 0.9), (-0.92, 0.9), (1.95, 0.58), (-1.95, 0.58))]
    else: branch((0, -1.0), (0, 0.98), 10, 9)
    a = np.asarray(im.filter(ImageFilter.GaussianBlur(1.1)), np.float32) / 255
    def blot(c): return np.asarray(Image.fromarray((rs.rand(c, c) * 255).astype(np.uint8)).resize((n, n), Image.BICUBIC), np.float32) / 255
    a = a * (0.62 + 0.75 * (0.6 * blot(7) + 0.4 * blot(26))); sp = blot(60); a = np.where(sp > 0.80, a * 0.55, a); Image.fromarray(np.clip(a * 255, 0, 255).astype(np.uint8)).save(f); return f
LEAFCOL = ((0.0, "#1e0f08"), (0.25, "#3a1a0a"), (0.48, "#5e2c0d"), (0.66, "#86460f"), (0.80, "#a8701a"), (0.90, "#6e2210"), (1.0, "#75642a"))
def leaf_protos(wet=1.0, curl=(0.10, 0.34), tag=""):
    """six real leaf meshes, unit size (stem to tip = 2): some pressed flat, some curled; colour by instance"""
    out = []; rnd = random.Random(5)
    for k, (kind, sd_, cu) in enumerate((("maple", 1, 0), ("maple", 2, 1), ("oak", 3, 0), ("oak", 4, 1), ("beech", 5, 0), ("beech", 6, 1))):
        fn = _leaf_shape(kind); nt_, nr = 96, 7; c0 = curl[cu]; bm = bmesh.new(); uvl = bm.loops.layers.uv.new("UVMap"); ph = rnd.uniform(0, 6); rings = []
        z = lambda x, y: c0 * (0.55 * x * x - 0.30 * y * y) + 0.05 * c0 / 0.1 * 0.3 * math.sin(3.1 * x + ph) * math.cos(2.7 * y + ph) + (0.10 * cu) * math.sin(5 * y + ph) * abs(x)
        ctr = bm.verts.new((0, 0, z(0, 0)))
        for i in range(1, nr + 1):
            ring = []
            for j in range(nt_): t = 2 * math.pi * j / nt_; q = fn(t if t <= math.pi else t - 2 * math.pi) * (i / nr) ** 0.85; x, y = math.sin(t) * q, math.cos(t) * q; ring.append(bm.verts.new((x, y, z(x, y))))
            rings.append(ring)
        for j in range(nt_): bm.faces.new((ctr, rings[0][(j + 1) % nt_], rings[0][j]))
        for a, b in zip(rings, rings[1:]):
            for j in range(nt_): bm.faces.new((a[j], a[(j + 1) % nt_], b[(j + 1) % nt_], b[j]))
        # stem
        sy = -fn(math.pi) * 0.96; sx = rnd.uniform(-0.1, 0.1); st = [bm.verts.new(p) for p in ((-0.022, sy, 0.01), (0.022, sy, 0.01), (sx + 0.018, sy - 0.62, 0.05 + 0.15 * cu), (sx - 0.018, sy - 0.62, 0.05 + 0.15 * cu))]; bm.faces.new(st)
        for f in bm.faces:
            f.smooth = True
            for l in f.loops: l[uvl].uv = (0.5 + l.vert.co.x / 2.1, 0.5 + l.vert.co.y / 2.1)
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces); me = bpy.data.meshes.new(f"leaf{k}{tag}"); bm.to_mesh(me); bm.free()
        m = bpy.data.materials.new(f"leaf{k}{tag}"); m.use_nodes = True; nt = m.node_tree; b = nt.nodes["Principled BSDF"]; N = nt.nodes.new; L = nt.links.new; im = N("ShaderNodeTexImage"); im.image = bpy.data.images.load(_leaf_pic(kind, sd_), check_existing=True); im.image.colorspace_settings.name = "Non-Color"
        at = N("ShaderNodeAttribute"); at.attribute_type = "INSTANCER"; at.attribute_name = "hue"; cr = N("ShaderNodeValToRGB"); e = cr.color_ramp.elements
        for i, (pos, hx) in enumerate(LEAFCOL): q = e[0] if i == 0 else e[len(e) - 1] if i == len(LEAFCOL) - 1 else e.new(pos); q.position = pos; q.color = lin(hx)
        L(at.outputs["Fac"], cr.inputs[0]); mr = N("ShaderNodeMapRange"); mr.inputs["From Min"].default_value = 0.1; mr.inputs["From Max"].default_value = 0.85; mr.inputs["To Min"].default_value = 0.35; mr.inputs["To Max"].default_value = 1.7; L(im.outputs[0], mr.inputs[0]); mu = N("ShaderNodeMix"); mu.data_type = "RGBA"; mu.blend_type = "MULTIPLY"; mu.inputs[0].default_value = 1.0; L(cr.outputs[0], mu.inputs[6]); L(mr.outputs[0], mu.inputs[7]); L(mu.outputs[2], b.inputs["Base Color"])
        b.inputs["Roughness"].default_value = 0.55 - 0.2 * wet; b.inputs["Specular IOR Level"].default_value = 0.35; b.inputs["Coat Weight"].default_value = 0.55 * wet; b.inputs["Coat Roughness"].default_value = 0.16; bp = N("ShaderNodeBump"); bp.inputs["Strength"].default_value = 0.35; bp.inputs["Distance"].default_value = 0.05; L(im.outputs[0], bp.inputs["Height"]); L(bp.outputs[0], b.inputs["Normal"]); tr = N("ShaderNodeBsdfTranslucent"); L(mu.outputs[2], tr.inputs[0]); ms = N("ShaderNodeMixShader"); ms.inputs[0].default_value = 0.18; L(b.outputs[0], ms.inputs[1]); L(tr.outputs[0], ms.inputs[2]); L(ms.outputs[0], nt.nodes["Material Output"].inputs[0]); me.materials.append(m); out.append(bpy.data.objects.new(f"leaf{k}{tag}", me))
    return out
def leaves(samples, dens=1.0, far=150.0, seed=31, cap=160000, keep=None, size=0.060, rail=1.0, bed=1.0):
    """wet fallen leaves over the bed, thick on the rail tops. size = half length of a leaf (m); far leaves are drawn bigger and fewer"""
    pro = leaf_protos(); rg = np.random.default_rng(seed); loc = np.mean([q[2] for q in samples], 0); s0 = float(BW.sd(np.array([loc[0]]), np.array([loc[1]]))[0][0]); C = 0.5; S, D = np.meshgrid(np.arange(s0 - far, s0 + far, C), np.arange(-BW.HB - 2.6, BW.HB + 2.7, C)); S, D = S.ravel(), D.ravel(); x, y, z, h, g = BW.at(S); vis, dm = VG.seen(np.stack([x - D * np.sin(h), y + D * np.cos(h), z], 1), samples, 1.15, 2.0); k = vis & (dm < far); S, D, dm = S[k], D[k], dm[k]
    n_ = np.interp(dm, [3, 8, 16, 32, 70, 150], [150, 120, 70, 30, 11, 4]) * dens * bed * C * C * (0.35 + 1.3 * BW.fbm(S / 3.1, D / 1.7, 9, 3)) * np.where(np.abs(D) > BW.HB, 0.22, 1.0); n = rg.poisson(n_); sz = np.interp(dm, [3, 8, 16, 32, 70, 150], [1, 1.0, 1.15, 1.6, 2.5, 3.9]); S1, D1, z1 = np.repeat(S, n) + rg.uniform(-C / 2, C / 2, n.sum()), np.repeat(D, n) + rg.uniform(-C / 2, C / 2, n.sum()), np.repeat(sz, n)
    sr = np.arange(s0 - far, s0 + far, 0.055); x, y, z, h, g = BW.at(sr); R = []
    for sg in (-1, 1):
        dd = np.linalg.norm(np.stack([x - sg * RAIL * np.sin(h), y + sg * RAIL * np.cos(h), z], 1) - loc, axis=1); sc = np.interp(dd, [3, 8, 16, 32, 70, 150], [1, 1.0, 1.15, 1.6, 2.5, 3.9]); ok = (rg.random(len(sr)) < 0.95 * rail / sc) & (dd < far); R.append((sr[ok] + rg.uniform(-.05, .05, ok.sum()), sg * RAIL + rg.normal(0, 0.022, ok.sum()), sc[ok]))
    S2, D2, z2 = [np.concatenate([r[i] for r in R]) for i in range(3)]; on = np.concatenate([np.zeros(len(S1), bool), np.ones(len(S2), bool)]); S, D, sc = np.concatenate([S1, S2]), np.concatenate([D1, D2]), np.concatenate([z1, z2])
    if keep is not None: q = keep(S, D); S, D, sc, on = S[q], D[q], sc[q], on[q]
    if len(S) > cap: q = rg.permutation(len(S))[:cap]; S, D, sc, on = S[q], D[q], sc[q], on[q]
    return lay_leaves(pro, S, D, sc, on, rg, size)
def lay_leaves(pro, S, D, sc, on, rg, size=0.060, name="leaves"):
    m = len(S); x, y, z, h, g = BW.at(S); X, Y = x - D * np.sin(h), y + D * np.cos(h); tq = (S - BW.TIES[0][1]) / 0.62 if BW.TIES else S; tie = (np.abs(D) < 1.3) & (np.abs(tq - np.round(tq)) * 0.62 < 0.13); nr = np.abs(np.abs(D) - RAIL) < 0.05; zz = np.where(on | nr, 0.004, np.where(tie, TIE_TOP + 0.006, BW.surf(S, D) + 0.030)); a = np.abs(D); off = a > BW.HB - 1.0; zg = ground(X, Y); Z = np.where(off, np.maximum(z + zz, zg + 0.03), z + zz) + rg.random(m) ** 2 * 0.018
    flat = on | nr | tie; tl = np.where(flat, 0.10, 0.42); r = size * rg.uniform(0.68, 1.25, m) * sc * np.where(on, 0.92, 1.0); rot = np.stack([rg.normal(0, 1, m) * tl, rg.normal(0, 1, m) * tl - np.arctan(g) * np.cos(h), rg.uniform(0, 6.283, m)], 1); kd = np.where(flat, rg.integers(0, 3, m) * 2, rg.integers(0, 6, m)); hue = np.clip(rg.beta(1.5, 1.7, m) * np.where(rg.random(m) < 0.12, 1.6, 0.95), 0, 1); obs = []
    for i, o in enumerate(pro):
        q = kd == i
        if q.any(): obs.append(VG._instance(f"{name}{i}", o, np.stack([X[q], Y[q], Z[q]], 1), rot[q], np.stack([r[q], r[q], r[q] * np.where(flat[q], 0.55, 1.0)], 1), {"hue": hue[q]}))
    print("LEAVES", m, flush=True); return obs
def one_leaf(name="leaf1", kind=1, hue=0.6, size=0.065):
    """a single leaf that can move (falling, flung by a wheel)"""
    o = leaf_protos(tag=name)[kind]; o.scale = (size,) * 3; cr = [n for n in o.data.materials[0].node_tree.nodes if n.type == "VALTORGB"][0]; L = cr.inputs[0].links[0]; o.data.materials[0].node_tree.links.remove(L); cr.inputs[0].default_value = hue; bpy.context.scene.collection.objects.link(o); return o
# ---------------------------------------------------------------- the cliff curve
def retaining_wall(s0=-45, s1=215):
    """old stone wall that carries the track round the cliff, with coping stones"""
    m = GW.pbr("wallstone", "large_sandstone_blocks", 2.6, tint="#8f8b85", wet=0.5); c = GW.pbr("copestone", "concrete_slab_wall", 2.0, tint="#8d877c", wet=0.5); s = np.arange(s0, s1, 1.5); rows = []; dp = lambda q: 11.0 * float(sm((q - s0) / 40.0) * sm((s1 - q) / 40.0)) + 0.5
    J.loft("rwall", [[BW.P(q, -BW.HB - 0.30, FORM + 0.02), BW.P(q, -BW.HB - 0.36, FORM - 0.3), BW.P(q, -BW.HB - 0.55 - 0.10 * dp(q), FORM - dp(q)), BW.P(q, -BW.HB + 0.8, FORM - dp(q)), BW.P(q, -BW.HB + 0.8, FORM - 0.05)] for q in s], [m], closed=False, crease=40)
    J.loft("cope", [[BW.P(q, -BW.HB - 0.42, FORM - 0.02), BW.P(q, -BW.HB - 0.42, FORM + 0.20), BW.P(q, -BW.HB + 0.02, FORM + 0.20), BW.P(q, -BW.HB + 0.02, FORM - 0.02)] for q in s], [c], crease=20)
def speed_board(s, d, text="5", sub="MPH", size=1.0, face=1):
    """white round-cornered board on a post; face 1 = read by trains coming DOWN the hill"""
    import blsloco as BL
    p = BW.P(s, d); p.z = max(BW.gz(p.x, p.y), p.z + FORM); a = float(BW.at(s)[3]); w = mat("sbwhite", "#ece9df", 0.45, coat=0.3, grime=0.35); k = mat("sbblack", "#131416", 0.4); r = mat("sbred", "#b3201c", 0.4, coat=0.4, grime=0.3); t = V((math.cos(a), math.sin(a), 0)); tube("sbpost", p - V((0, 0, 0.5)), p + V((0, 0, 2.1)), 0.055, k, n=12); c = p + V((0, 0, 2.55)); J.box("sbr", c, (0.05, 1.10 * size, 1.20 * size), r, rot=(0, 0, a), bevel=0.02); J.box("sb", c + t * 0.016 * face, (0.05, 0.96 * size, 1.06 * size), w, rot=(0, 0, a), bevel=0.02)
    rot = (math.radians(90), 0, a + math.radians(90) * face); BL.text(text, 0.74 * size, c + t * 0.046 * face + V((0, 0, 0.15)), rot, k); BL.text(sub, 0.27 * size, c + t * 0.046 * face - V((0, 0, 0.33)), rot, k)
