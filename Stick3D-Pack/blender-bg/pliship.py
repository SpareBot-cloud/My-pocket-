# Ships of the Plimsoll line Short (Style V1.2, real shapes): an old 1870s three-masted wooden merchant barque and a modern container ship.
# Metres, +x bow, +y port, +z up, origin amidships on the centreline. z = 0 is the LOAD LINE (the Plimsoll mark): the ship goes up and down by moving its root.
# usage: python pliship.py out.blend   rebuilds the saved model file
import os, sys, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, bpy, bmesh
import dolkit as K
from dolkit import V, mat, lin, box, tube, revolve, loft, finish
deg = math.radians

# ---------------------------------------------------------------- many thin round lines in one mesh (rigging)
def wires(name, segs, m, n=5):
    """segs = [(a, b, radius)]"""
    vs, fs = [], []
    for a, b, r in segs:
        a, b = np.array(a, float), np.array(b, float); d = b - a; L = np.linalg.norm(d)
        if L < 1e-4: continue
        d /= L; x = np.cross(d, (0, 0, 1) if abs(d[2]) < .95 else (1, 0, 0)); x /= np.linalg.norm(x); y = np.cross(d, x); i0 = len(vs)
        for e in (a, b):
            for j in range(n): t = 2 * math.pi * j / n; vs.append(tuple(e + (x * math.cos(t) + y * math.sin(t)) * r))
        for j in range(n): k = (j + 1) % n; fs.append((i0 + j, i0 + k, i0 + n + k, i0 + n + j))
    me = bpy.data.meshes.new(name); me.from_pydata(vs, [], fs); me.materials.append(m); me.shade_smooth(); o = bpy.data.objects.new(name, me); K.sc.collection.objects.link(o); return o
def grid(name, P, m, closed=False, smooth=True, attr=None):
    """surface through an array of points (rows, cols, 3); attr = (name, rows x cols x 3 values for the shader)"""
    P = np.asarray(P, float); a, b = P.shape[:2]; idx = np.arange(a * b).reshape(a, b); q = []
    for i in range(a - 1):
        for j in range(b if closed else b - 1): k = (j + 1) % b; q.append((idx[i, j], idx[i, k], idx[i + 1, k], idx[i + 1, j]))
    me = bpy.data.meshes.new(name); me.from_pydata(P.reshape(-1, 3).tolist(), [], [tuple(int(v) for v in f) for f in q]); me.materials.append(m)
    if smooth: me.shade_smooth()
    if attr: at = me.attributes.new(attr[0], "FLOAT_VECTOR", "POINT"); at.data.foreach_set("vector", np.asarray(attr[1], np.float32).ravel())
    o = bpy.data.objects.new(name, me); K.sc.collection.objects.link(o); return o

# ---------------------------------------------------------------- hull shape
class Hull:
    """half breadth, sheer and stem line of a full-bodied Victorian merchantman"""
    def __init__(s, L=32.0, B=7.6, free=1.5, bow=1.25, stern=0.85, keel=-3.7, bul=0.95): s.L, s.B, s.free, s.bow, s.st, s.keel, s.bul = L, B, free, bow, stern, keel, bul
    def sheer(s, u): return s.free + s.bow * np.clip((u - .5) / .5, 0, 1) ** 2.0 + s.st * np.clip((.5 - u) / .5, 0, 1) ** 2.0
    def half(s, u, z):
        u = np.asarray(u, float); z = np.asarray(z, float); fw = np.clip((1 - u) / .36, 0, 1); af = np.clip(u / .30, 0, 1)
        wl = (1 - (1 - fw) ** 2.3) * (1 - (1 - af) ** 2.2); dk = (1 - (1 - fw) ** 3.0) * (0.70 + 0.30 * (1 - (1 - np.clip(u / .22, 0, 1)) ** 2.0)); k = np.clip((z + 0.9) / 2.9, 0, 1); k = k * k * (3 - 2 * k); p = wl * (1 - k) + dk * k
        d = np.clip((-0.9 - z) / (-0.9 - s.keel), 0, 1); p = p * (1 - d ** 2.6) ** 0.62; t = 1 - 0.035 * np.clip((z - 0.5) / 2.2, 0, 1) ** 1.5; return np.maximum(s.B / 2 * p * t, 0.07)
    def x(s, u, z):
        u = np.asarray(u, float); z = np.asarray(z, float); q = np.clip((u - .86) / .14, 0, 1) ** 1.6; r = np.clip((.16 - u) / .16, 0, 1) ** 1.3; zz = np.maximum(z, -0.2)
        return -s.L / 2 + u * s.L + q * (0.34 * (z + .2) + 0.10 * zz * np.abs(zz)) - r * (0.55 * np.clip(z - 0.2, 0, 9) ** 1.15)
    def pt(s, u, z, side=1, out=0.0): return np.array([float(s.x(u, z)), side * (float(s.half(u, z)) + out), float(z)])

# ---------------------------------------------------------------- old painted planks: long strakes, seams, salt, weed, worn paint
def planks(name, top="#15181b", boot="#5a3226", stripe="#d9d2bd", wear=0.55, wet=None, old=1.0):
    key = ("planks", name, top, boot, stripe, wear, old)
    if key in K._M: return K._M[key]
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; b = nt.nodes["Principled BSDF"]; N, L = nt.nodes.new, nt.links.new
    def M(op, a, c=None, d=None):
        n = N("ShaderNodeMath"); n.operation = op
        for i, v in enumerate((a, c, d)):
            if v is None: continue
            if isinstance(v, (int, float)): n.inputs[i].default_value = v
            else: L(v, n.inputs[i])
        return n.outputs[0]
    def ramp(v, a, b_, lo=0.0, hi=1.0): n = N("ShaderNodeMapRange"); n.interpolation_type = "SMOOTHSTEP"; n.inputs[1].default_value, n.inputs[2].default_value, n.inputs[3].default_value, n.inputs[4].default_value = a, b_, lo, hi; L(v, n.inputs[0]); return n.outputs[0]
    def mix(f, a, c, mode="MIX"):
        n = N("ShaderNodeMix"); n.data_type = "RGBA"; n.blend_type = mode
        for i, v in ((0, f), (6, a), (7, c)):
            if isinstance(v, (int, float)): n.inputs[i].default_value = v
            elif isinstance(v, str): n.inputs[i].default_value = lin(v)
            else: L(v, n.inputs[i])
        return n.outputs[2]
    at = N("ShaderNodeAttribute"); at.attribute_name = "hv"; sp = N("ShaderNodeSeparateXYZ"); L(at.outputs["Vector"], sp.inputs[0]); X, Z, S = sp.outputs     # metres along, height over the load line, height over the deck line
    cb = N("ShaderNodeCombineXYZ"); L(X, cb.inputs[0]); L(M("ADD", M("MULTIPLY", S, .7), M("MULTIPLY", Z, .3)), cb.inputs[1])
    br = N("ShaderNodeTexBrick"); br.offset = 0.37; br.offset_frequency = 2; br.inputs["Scale"].default_value = 1.0; br.inputs["Brick Width"].default_value = 5.2; br.inputs["Row Height"].default_value = 0.235; br.inputs["Mortar Size"].default_value = 0.009; br.inputs["Mortar Smooth"].default_value = 0.5; br.inputs["Color1"].default_value = (1, 1, 1, 1); br.inputs["Color2"].default_value = (.55, .55, .55, 1); br.inputs["Mortar"].default_value = (.12, .12, .12, 1); L(cb.outputs[0], br.inputs["Vector"])
    sc = N("ShaderNodeMapping"); sc.inputs["Scale"].default_value = (0.9, 9.0, 1); L(cb.outputs[0], sc.inputs[0]); g = N("ShaderNodeTexNoise"); g.inputs["Scale"].default_value = 2.4; g.inputs["Detail"].default_value = 9; g.inputs["Roughness"].default_value = .62; L(sc.outputs[0], g.inputs["Vector"])      # wood grain along the planks
    sm = N("ShaderNodeMapping"); sm.inputs["Scale"].default_value = (2.2, .28, 1); L(cb.outputs[0], sm.inputs[0]); st = N("ShaderNodeTexNoise"); st.inputs["Scale"].default_value = 1.6; st.inputs["Detail"].default_value = 7; L(sm.outputs[0], st.inputs["Vector"])                                       # streaks that ran down
    big = N("ShaderNodeTexNoise"); big.inputs["Scale"].default_value = .55; big.inputs["Detail"].default_value = 5; L(cb.outputs[0], big.inputs["Vector"])
    zn = M("ADD", Z, M("MULTIPLY", M("SUBTRACT", st.outputs[0], .5), .30)); c = mix(ramp(Z, -.02, .02), boot, top); c = mix(M("MULTIPLY", ramp(S, .42, .44), ramp(S, .86, .84)), c, stripe) if stripe else c; c = mix(0.55, c, br.outputs["Color"], "MULTIPLY")
    chip = M("MULTIPLY", ramp(M("ADD", g.outputs[0], M("MULTIPLY", M("SUBTRACT", big.outputs[0], .5), .5)), .60 - .10 * wear, .66 - .08 * wear), min(1.0, .35 + wear * .75)); c = mix(M("MULTIPLY", chip, .85), c, mix(g.outputs[0], "#3b2c20", "#8d7459"))
    c = mix(M("MULTIPLY", ramp(st.outputs[0], .56, .76), .55 * old), c, "#a9a695"); c = mix(M("MULTIPLY", M("MULTIPLY", ramp(zn, -.9, -.05), ramp(zn, .55, .08)), .55 * old), c, "#3d4a2c"); c = mix(M("MULTIPLY", ramp(zn, -.35, -1.6), .5), c, "#2b2c25"); c = mix(M("SUBTRACT", 1.0, br.outputs["Fac"]), "#070605", c)
    L(c, b.inputs["Base Color"]); L(M("ADD", M("MULTIPLY", g.outputs[0], .35), .38), b.inputs["Roughness"]); h = M("SUBTRACT", M("ADD", M("MULTIPLY", g.outputs[0], .25), M("MULTIPLY", chip, -.12)), M("MULTIPLY", br.outputs["Fac"], 1.0)); bp = N("ShaderNodeBump"); bp.inputs["Strength"].default_value = .55; bp.inputs["Distance"].default_value = .022; L(h, bp.inputs["Height"]); L(bp.outputs[0], b.inputs["Normal"]); K._M[key] = m; return m
CANVAS = lambda: K.cloth("#d6c8a6", .95, .28); ROPE = lambda: mat("srope", "#3a2f22", .9); TAR = lambda: mat("star", "#16130f", .7); SPAR = lambda: mat("sspar", "#8a5c33", .5, grime=.5); WHITEP = lambda: K.paint("#cfc8b4", .6, .9); DECKM = lambda: K.pbr("wood_floor_deck", 2.2, "#cbb694", local=True, rot=(0, 0, math.pi / 2), grime=.5); TEAK = lambda: K.pbr("weathered_brown_planks", 1.6, local=True)

def furled(name, c, w, r, m, yaw):
    """a square sail rolled up on its yard: a lumpy bundle with rope bands"""
    n, k = 46, 12; P = np.zeros((n, k, 3)); rg = np.random.default_rng(int(abs(c[2]) * 97 + w * 13)); bum = np.interp(np.linspace(0, 1, n), np.linspace(0, 1, 13), rg.uniform(.75, 1.15, 13))
    for i in range(n):
        u = i / (n - 1) * 2 - 1; rr = r * (1 - .55 * abs(u) ** 3) * bum[i] * (1 - .28 * (i % 5 == 0))
        for j in range(k): t = 2 * math.pi * j / k; P[i, j] = (math.cos(t) * rr * .85, u * w / 2, r * .62 + math.sin(t) * rr)
    o = grid(name, P, m, closed=True); o.location = c; o.rotation_euler = (0, 0, yaw); return o
def setsail(name, m, top, bot, w0, w1, belly, yaw, twist=0.0):
    """a square sail filled by the wind (bulges to +x before the yaw)"""
    n, k = 18, 14; P = np.zeros((k, n, 3))
    for i in range(k):
        v = i / (k - 1); w = w0 + (w1 - w0) * v
        for j in range(n): u = j / (n - 1) * 2 - 1; q = (1 - abs(u) ** 2.2) * math.sin(math.pi * min(1, .10 + v * .86)); P[i, j] = (belly * q, u * w / 2 * (1 - .05 * math.sin(math.pi * v)), top[2] + (bot[2] - top[2]) * v + .28 * (1 - u * u) * v)
    o = grid(name, P, m); o.location = (top[0], top[1], 0); o.rotation_euler = (0, 0, yaw); return o

MASTS = ((.765, 21.5, .25), (.49, 23.5, .27), (.225, 19.0, .21)); DECKCARGO = (-9.5, 7.6)
def barque(sails="furled", brace=-38.0, load=None, colour="#15181b", boot="#5a3226", stripe="#d9d2bd", wear=.55, name="barque", mark=False, tall=1.0, funnel=False, seed=3, cheap=False, boats=True):
    """the whole ship under one empty. load = None | "deck" (deck cargo piled up) ; sails = furled | set | storm"""
    rg = random.Random(seed); H = Hull(); before = set(bpy.data.objects); hm = planks(name + "_h", colour, boot, stripe, wear); nu = 90 if not cheap else 44; us = np.linspace(0, 1, nu); tv = np.concatenate([np.linspace(0, .42, 9)[:-1], np.linspace(.42, 1, 15)])
    for side in (1, -1):
        P = np.zeros((len(tv), nu, 3)); A = np.zeros_like(P)
        for j, u in enumerate(us): sh = float(H.sheer(u)); z = H.keel + (sh + H.bul - H.keel) * tv; P[:, j] = np.stack([H.x(u, z), side * H.half(u, z), z], 1); A[:, j] = np.stack([H.x(u, z), z, z - sh], 1)
        grid("hull", P if side > 0 else P[::-1], hm, attr=("hv", A if side > 0 else A[::-1])); Q = np.zeros((3, nu, 3))
        for j, u in enumerate(us): sh = float(H.sheer(u)); z = np.array([sh - .1, sh + .5, sh + H.bul]); Q[:, j] = np.stack([H.x(u, z), side * np.maximum(H.half(u, z) - .16, .02), z], 1)
        grid("bulwark", Q, K.paint("#b9b39f", .7, .9)); R_ = np.stack([np.stack([H.x(us, H.sheer(us) + H.bul), side * (H.half(us, H.sheer(us) + H.bul) + dy), H.sheer(us) + H.bul + dz], 1) for dy, dz in ((.07, 0), (.07, .09), (-.22, .09), (-.22, 0))], 1); grid("rail", R_, TEAK(), closed=True, smooth=False)
        W_ = np.stack([np.stack([H.x(us, H.sheer(us) + z0), side * (H.half(us, H.sheer(us) + z0) + dy), H.sheer(us) + z0], 1) for z0, dy in ((.02, .0), (.0, .075), (-.20, .075), (-.22, 0))], 1); grid("wale", W_, K.paint(colour, .6, .7), smooth=False)
    zz = H.sheer(us); hd = H.half(us, zz) - .12; D = np.stack([np.stack([H.x(us, zz), k * hd, zz + .10 * (1 - k * k)], 1) for k in np.linspace(-1, 1, 7)], 0); grid("deck", D, DECKM())
    tr = np.linspace(-1, 1, 9); T = [[(float(H.x(0, z)) - .02, k * float(H.half(0, z)), z) for k in tr] for z in np.linspace(.25, float(H.sheer(0)) + H.bul, 7)]; grid("transom", T, hm, attr=("hv", [[(p[1], p[2], p[2] - float(H.sheer(0))) for p in r] for r in T]))
    stem = [np.array([float(H.x(1, z)) + .05, 0, z]) for z in np.linspace(H.keel, float(H.sheer(1)) + H.bul, 12)]; wires("stem", [(stem[i], stem[i + 1], .13) for i in range(11)], K.paint(colour, .6, .6), 8); box("keel", (-.6, 0, H.keel - .1), (H.L * .9, .25, .4), TAR()); box("rudder", (float(H.x(.0, -1)) + .35, 0, -1.7), (1.3, .16, 3.6), K.paint(boot, .7, .8))
    dz = lambda u: float(H.sheer(u)) + .1; ux = lambda x: (x + H.L / 2) / H.L
    # deck houses, hatches, wheel
    def house(x, w, l, h, nwin):
        z = dz(ux(x)); box("house", (x, 0, z + h / 2), (l, w, h), WHITEP(), bevel=.03); box("roof", (x, 0, z + h + .05), (l + .3, w + .3, .1), TEAK(), bevel=.02)
        for sd in (1, -1):
            for i in range(nwin): xx = x - l / 2 + l * (i + .5) / nwin; box("win", (xx, sd * (w / 2 + .01), z + h * .62), (.42, .03, .42), mat("swin", "#10161b", .08, coat=1.0)); box("wfr", (xx, sd * (w / 2), z + h * .62), (.54, .03, .54), TEAK())
    house(H.L * (.34 - .5), 2.8, 3.4, 1.65, 3); house(H.L * (.64 - .5), 2.3, 2.3, 1.7, 2); [(box("hatch", (x, 0, dz(ux(x)) + .28), (2.3, 2.4, .56), TEAK(), bevel=.02), box("tarp", (x, 0, dz(ux(x)) + .6), (2.5, 2.6, .1), mat("starp", "#33392f", .85), bevel=.03)) for x in (H.L * (.40 - .5) + .9, H.L * (.565 - .5))]
    revolve("galley", [(dz(.64) + 1.7, .1), (dz(.64) + 2.5, .1), (dz(.64) + 2.5, .16), (dz(.64) + 2.62, .16)], TAR(), 14, "z", (H.L * .14 + .6, .6, 0)); whx = H.L * (.07 - .5); wz = dz(.07); revolve("wheel", [(-.04, .52), (.04, .52), (.04, .60), (-.04, .60)], TEAK(), 24, "x", (whx, 0, wz + .85), close=False); wires("spokes", [((whx, math.cos(a) * .74, wz + .85 + math.sin(a) * .74), (whx, -math.cos(a) * .74, wz + .85 - math.sin(a) * .74), .025) for a in np.arange(4) * math.pi / 4], TEAK()); box("binn", (whx - .1, 0, wz + .4), (.3, .3, .8), TEAK(), bevel=.02); revolve("capstan", [(0, .34), (.15, .30), (.5, .20), (.8, .32), (.95, .32), (.95, .01)], TAR(), 18, "z", (H.L * .41, 0, dz(.91)))
    lines, rat = [], []
    yaw = deg(brace); bowtip = np.array([H.L / 2 + 7.6, 0, float(H.sheer(1)) + 3.9]); bs = np.array([H.L / 2 - .8, 0, float(H.sheer(1)) + .55]); tube("bowsprit", bs, bs + (bowtip - bs) * .58, .21, SPAR(), 12, .17); tube("jibboom", bs + (bowtip - bs) * .48, bowtip, .13, SPAR(), 10, .07); martin = bs + (bowtip - bs) * .55 + np.array([0, 0, -1.5]); tube("martingale", bs + (bowtip - bs) * .55, martin, .05, TAR(), 8); lines += [(bowtip, martin, .018), (martin, (float(H.x(1, .6)), 0, .6), .022)]
    prev = None
    for mi, (u, hh, r) in enumerate(MASTS):
        x = H.L * (u - .5); z0 = dz(u) - .3; hh *= tall; top = z0 + hh; rake = -.03 * hh * (.6 + .5 * mi); at = lambda q: np.array([x + rake * q * .3, 0, z0 + hh * q]); tube("lower", at(0), at(.46), r, mat("smast", "#c9b58d", .55, grime=.6), 14, r * .85); tube("topm", at(.40), at(.76), r * .62, SPAR(), 12, r * .5); tube("topg", at(.72), at(1.0), r * .40, SPAR(), 10, r * .18); tp = at(.43); box("top", (tp[0], 0, tp[2]), (1.5, 2.0, .09), TEAK(), bevel=.02); tc = at(.74); box("cross", (tc[0], 0, tc[2]), (.12, 1.4, .08), TAR()); box("cap", at(.46), (.55, .42, .22), TAR(), bevel=.02); K.ph  # noqa
        hb = float(H.half(u, H.sheer(u) + .4)); zr = float(H.sheer(u)) + H.bul * .55
        for sd in (1, -1):
            box("channel", (x - .9, sd * (hb + .13), zr), (3.2, .34, .07), TAR()); foot = [np.array([x + .25 - i * .52, sd * (hb + .24), zr]) for i in range(6)]; head = at(.43) + np.array([0, sd * .30, -.1])
            for f in foot: lines.append((f, head, .022)); lines.append((f, f + np.array([0, -sd * .18, -.95]), .020)); rat.append((f + np.array([0, 0, .0]), f + np.array([0, 0, .16]), .055))
            for q in np.arange(.05, .95, .036): a, c = foot[0] + (head - foot[0]) * q, foot[-1] + (head - foot[-1]) * q; lines.append((a, c, .0095))
            f2 = [at(.43) + np.array([dx, sd * .95, .1]) for dx in (.5, 0, -.5)]; h2 = at(.74) + np.array([0, sd * .1, -.05])
            for f in f2: lines.append((f, h2, .015))
            for q in np.arange(.08, .9, .07): lines.append((f2[0] + (h2 - f2[0]) * q, f2[-1] + (h2 - f2[-1]) * q, .008))
            lines += [(at(.74) + np.array([0, sd * .6, 0]), at(.98), .009), (np.array([x - 2.9, sd * hb, zr]), at(.76), .014), (np.array([x - 3.4, sd * hb, zr]), at(.97), .011)]
        fw = np.array([H.L / 2 - .4, 0, float(H.sheer(1)) + .8]) if mi == 0 else np.array([prev[0] - .3, 0, dz(MASTS[mi - 1][0]) + .8]); lines += [(at(.44), fw, .024)]
        if mi == 0: lines += [(at(.75), bs + (bowtip - bs) * .58, .018), (at(.90), bs + (bowtip - bs) * .8, .013), (at(.99), bowtip, .011)]
        else: lines += [(at(.75), prev_at(.45), .016), (at(.97), prev_at(.74), .011)]
        levels = ((.365, 11.6, .135), (.555, 9.6, .11), (.725, 7.2, .085), (.875, 5.2, .065)); sm = CANVAS()
        if mi < 2:
            for k, (q, w, yr) in enumerate(levels):
                p = at(q) + np.array([.24, 0, 0]); d = np.array([-math.sin(yaw), math.cos(yaw), 0]); a, c = p - d * w / 2, p + d * w / 2; rat += [(p - d * w * .02, a, yr * .8), (p + d * w * .02, c, yr * .8), (p - d * w * .22, p + d * w * .22, yr)]; lift = at(min(1.0, q + .10)); lines += [(a, lift, .009), (c, lift, .009), (a, at(max(.1, q - .13)) + np.array([-3.5 * (1 if mi else -1), 0, 0]), .008), (c, at(max(.1, q - .13)) + np.array([-3.5 * (1 if mi else -1), 0, 0]), .008), (a + np.array([0, 0, -.55]), c + np.array([0, 0, -.55]), .008)]
                up = sails == "set" or (sails == "storm" and k == 1)
                if up and k > 0: lo = at(levels[k - 1][0] + .02); setsail("sail", sm, p + np.array([.1, 0, -.12]), lo, w * .95, levels[k - 1][1] * .92, .16 * w, yaw)
                elif up and k == 0: setsail("sail", sm, p + np.array([.1, 0, -.12]), at(.13), w * .95, w * .95, .13 * w, yaw)
                if not (sails == "set" and True): furled("furl", p + np.array([.02, 0, .03]), w * .93, .17 + .016 * w, sm, yaw)
        else:
            bz = at(.10); ga = at(.42); bo = bz + np.array([-7.2, 0, .5]); gf = ga + np.array([-5.2, 0, 2.6]); rat += [(bz, bo, .12), (ga, gf, .09)]
            if sails == "set": grid("spanker", [[bz + (bo - bz) * t for t in np.linspace(0, 1, 8)], [bz * .5 + ga * .5 + (bo * .5 + gf * .5 - bz * .5 - ga * .5) * t + np.array([0, 1.0 * math.sin(math.pi * t), 0]) for t in np.linspace(0, 1, 8)], [ga + (gf - ga) * t for t in np.linspace(0, 1, 8)]], sm)
            else: o = furled("furl", bz + np.array([-3.4, 0, .28]), 6.4, .24, sm, math.pi / 2); o.rotation_euler[0] = 0
            lines += [(bo, at(.72), .012), (gf, at(.74), .012), (gf, (float(H.x(.02, 2)), 0, dz(.02) + 1), .010)]
        prev = at(0); prev_at = at
    wires("rig", lines, ROPE()); wires("spars", rat, SPAR(), 8)
    if sails != "furled": hd_ = [(at, 0)]; fa = lambda q: np.array([H.L * (MASTS[0][0] - .5), 0, dz(MASTS[0][0]) - .3 + MASTS[0][1] * tall * q]); [grid("jib", [[a + (b - a) * t for t in np.linspace(0, 1, 9)], [(a + (b - a) * t) * (1 - .5 * t) + np.array(c) * .5 * t + np.array([0, .5 * math.sin(math.pi * t), 0]) for t in np.linspace(0, 1, 9)], [(a + (b - a) * t) * (1 - t) + np.array(c) * t for t in np.linspace(0, 1, 9)]], CANVAS()) for a, b, c in ((fa(.68), bs + (bowtip - bs) * .60, (H.L / 2 - 3.2, .3, dz(.9) + 1.2)), (fa(.84), bs + (bowtip - bs) * .82, (H.L / 2 - .6, .3, dz(1) + 1.9)))]
    if boats:
        for sd in (1, -1):
            xb, yb, zb = H.L * (.335 - .5), sd * 1.55, dz(.33) + 2.05; n = 16; P = []
            for i in range(n): a = i / (n - 1); w = .78 * (1 - abs(2 * a - 1) ** 2.4) + .03; P.append([(xb - 2.3 + 4.6 * a, yb + math.cos(t) * w, zb + .42 + .22 * abs(2 * a - 1) ** 2 - math.sin(t) * .62 * (1 - .3 * abs(2 * a - 1) ** 2)) for t in np.linspace(0, math.pi, 11)])
            grid("boat", P, K.paint("#d8d2c2", .55, .7)); [box("chock", (xb + k, yb, zb - .25), (.14, 1.2, .3), TEAK()) for k in (-1.2, 1.2)]
    if funnel: x = H.L * .07; f = revolve("funnel", [(dz(.57), .62), (dz(.57) + 6.4, .55), (dz(.57) + 6.4, .44)], mat("sfun", "#1a1a1c", .5, grime=.6), 28, "z", (x, 0, 0)); revolve("funband", [(dz(.57) + 4.4, .60), (dz(.57) + 5.4, .59)], mat("sfunb", "#b2402c", .5, grime=.5), 28, "z", (x, 0, 0))
    if load == "deck": cargo(H, dz, rg)
    e = K.empty(name)
    for o in [o for o in bpy.data.objects if o not in before and o is not e]:
        if o.parent is None: o.parent = e
    e["rail"] = float(H.sheer(.5)) + H.bul; return e

def burlap(col):
    key = ("burlap", col)
    if key in K._M: return K._M[key]
    m = bpy.data.materials.new("burlap"); m.use_nodes = True; nt = m.node_tree; b = nt.nodes["Principled BSDF"]; N, L = nt.nodes.new, nt.links.new; co = N("ShaderNodeTexCoord").outputs["Object"]; n = N("ShaderNodeTexNoise"); n.inputs["Scale"].default_value = 5; n.inputs["Detail"].default_value = 9; L(co, n.inputs["Vector"]); x = N("ShaderNodeMix"); x.data_type = "RGBA"; x.inputs[6].default_value = lin(col); x.inputs[7].default_value = tuple(v * .35 for v in lin(col)[:3]) + (1,); L(n.outputs[0], x.inputs[0]); L(x.outputs[2], b.inputs["Base Color"]); b.inputs["Roughness"].default_value = .95
    w = N("ShaderNodeTexNoise"); w.inputs["Scale"].default_value = 60; L(co, w.inputs["Vector"]); a = N("ShaderNodeMath"); a.operation = "MULTIPLY_ADD"; a.inputs[1].default_value = 4.0; L(n.outputs[0], a.inputs[0]); L(w.outputs[0], a.inputs[2]); bp = N("ShaderNodeBump"); bp.inputs["Strength"].default_value = .7; bp.inputs["Distance"].default_value = .02; L(a.outputs[0], bp.inputs["Height"]); L(bp.outputs[0], b.inputs["Normal"]); K._M[key] = m; return m
def sack(c, s=1.0, rot=0.0, col="#b39a6c"):
    P = []; n = 12
    for i in range(n): a = i / (n - 1) * 2 - 1; w = (1 - abs(a) ** 3.2) ** .5; P.append([(a * .46 * s, math.cos(t) * .27 * s * w, .15 * s + math.sin(t) * .155 * s * w) for t in np.linspace(0, 2 * math.pi, 13)[:-1]])
    o = grid("sack", P, burlap(col), closed=True); o.location = c; o.rotation_euler = (0, 0, rot); return o
def baulk(c, l, rot=0.0, w=.3, tint=None): o = box("baulk", c, (l, w, w), K.pbr("rough_wood", 1.2, tint or "#d9b98a", local=True), (0, 0, rot), bevel=.012); return o
def crate(c, s=(1.0, .9, .8), rot=0.0, tint="#c9a673", stamp=None):
    """packing case: upright boards, edge battens, a cross batten"""
    a, b, h = s; m = K.pbr("wooden_planks", 1.1, tint, local=True, grime=.35); d = K.pbr("rough_wood", .9, "#a8834f", local=True)
    def mk():
        box("case", (0, 0, h / 2), (a - .05, b - .05, h - .04), m, bevel=.01); t, w = .035, .09
        for sy in (1, -1):
            for z in (w / 2, h - w / 2): box("bat", (0, sy * (b / 2 - t / 2), z), (a, t, w), d, bevel=.006)
            for sx in (1, -1): box("bat", (sx * (a / 2 - w / 2), sy * (b / 2 - t / 2 + .004), h / 2), (w, t, h - .01), d, bevel=.006)
            q = math.atan2(h - 2 * w, a - 2 * w); box("bat", (0, sy * (b / 2 - t / 2 - .006), h / 2), (math.hypot(a - 2 * w, h - 2 * w), t * .8, w * .9), d, (0, -q * sy, 0), bevel=.005)
        for sx in (1, -1):
            for z in (w / 2, h - w / 2): box("bat", (sx * (a / 2 - t / 2), 0, z), (t, b, w), d, bevel=.006)
            for sy in (1, -1): box("bat", (sx * (a / 2 - t / 2 + .003), sy * (b / 2 - w / 2), h / 2), (t, w, h - .01), d, bevel=.006)
    return K.group(mk, c, rot, name="crate")
def cask(c, s=.98, rot=0.0, lie=False): return K.ph("wine_barrel_01", c, rot if not lie else (math.pi / 2, 0, rot), size=s)
def cargo(H, dz, rg):
    """far too much deck cargo: timber, cases, casks and sacks piled up to and over the rail"""
    tints = ("#c9a673", "#b98f5c", "#d6b98a", "#a98455")
    for sd in (1, -1):
        for x0, x1 in ((-9.4, -3.7), (-1.5, 3.4), (5.7, 8.8)):
            n = int((x1 - x0) / 1.12)
            for i in range(n):
                x = x0 + (i + .5) * (x1 - x0) / n; u = (x + H.L / 2) / H.L; z = dz(u) - .05; hb = float(H.half(u, z)); y = sd * (hb - .82); k = (i * 3 + (sd > 0) * 2) % 5
                if k in (0, 3): h = rg.uniform(.85, 1.05); crate((x, y, z), (1.02, 1.0, h), rg.uniform(-.05, .05), rg.choice(tints)); h2 = rg.uniform(.55, .85); crate((x + rg.uniform(-.06, .06), y, z + h), (rg.uniform(.75, .95), .8, h2), rg.uniform(-.2, .2), rg.choice(tints)); (crate((x, y, z + h + h2), (.6, .55, .5), rg.uniform(-.4, .4), rg.choice(tints)) if rg.random() < .5 else None)
                elif k == 1: [cask((x + e, y, z), .95, rg.random() * 6) for e in (-.0,)]; cask((x, y, z + .95), .95, rg.random() * 6)
                elif k == 2: [sack((x + rg.uniform(-.06, .06), y + (j % 2 - .5) * .52, z + (j // 2) * .25), 1.05, rg.uniform(-.2, .2), rg.choice(("#9c8457", "#8f7a50", "#a89164"))) for j in range(14)]
                else: crate((x, y, z), (1.05, 1.0, 1.0), rg.uniform(-.05, .05), rg.choice(tints)); cask((x, y, z + 1.0), .9, rg.random() * 6)
    for x in (-5.9, .7): z = dz((x + H.L / 2) / H.L) + .66; [baulk((x + rg.uniform(-.15, .15), -.85 + (j % 6) * .34, z + .16 + (j // 6) * .33), 4.1, 0, .31) for j in range(18)]

# ---------------------------------------------------------------- the painted load mark (flat picture on the hull side)
def mark_png(path, modern=False, px=1400):
    from PIL import Image, ImageDraw
    im = Image.new("RGBA", (px, px), (0, 0, 0, 0)); d = ImageDraw.Draw(im); c = px / 2; k = px / 2.0 / 1.0; col = (244, 240, 228, 255); t = .085 * k
    d.ellipse([c - .5 * k - t / 2, c - .5 * k - t / 2, c + .5 * k + t / 2, c + .5 * k + t / 2], outline=col, width=int(t)); d.rectangle([c - .78 * k, c - t / 2, c + .78 * k, c + t / 2], fill=col); im.save(path); return path

def container(modern_seed=4, L=150.0, B=23.0, name="cargo"):
    """modern container ship; z = 0 is the load line, deck about 6 m above it. Hull black above, orange below (as in Arghya's reference picture)"""
    rg = random.Random(modern_seed); before = set(bpy.data.objects); nu = 110; us = np.linspace(0, 1, nu); keel, deck = -9.0, 6.2
    sheer = lambda u: deck + 4.2 * np.clip((u - .86) / .14, 0, 1) ** 1.2
    def half(u, z): f = np.clip((1 - u) / .24, 0, 1); a = np.clip(u / .20, 0, 1); wl = (1 - (1 - f) ** 1.9) * (1 - (1 - a) ** 2.4); dk = (1 - (1 - f) ** 3.6) * (.86 + .14 * np.clip(u / .1, 0, 1)); k = np.clip((z + 1.0) / 7.0, 0, 1); p = wl * (1 - k) + dk * k; d = np.clip((-5.5 - z) / 3.5, 0, 1); return np.maximum(B / 2 * p * (1 - d ** 2.5) ** .5, .25)
    def X(u, z): q = np.clip((u - .88) / .12, 0, 1) ** 1.4; return -L / 2 + u * L + q * .55 * z
    m = steel("chull", "#15181c", "#d8571a"); tv = np.linspace(0, 1, 26)
    for sd in (1, -1):
        P = np.zeros((26, nu, 3)); A = np.zeros_like(P)
        for j, u in enumerate(us): z = keel + (float(sheer(u)) - keel) * tv; P[:, j] = np.stack([X(u, z), sd * half(u, z), z], 1); A[:, j] = np.stack([X(u, z), z, z * 0 + sd], 1)
        grid("hull", P if sd > 0 else P[::-1], m, attr=("hv", A if sd > 0 else A[::-1])); wires("rail", [((X(u, sheer(u)), sd * (half(u, sheer(u)) - .2), sheer(u) + h), (X(v, sheer(v)), sd * (half(v, sheer(v)) - .2), sheer(v) + h), .05) for u, v in zip(us[:-1:2], us[2::2]) for h in (.55, 1.1)], mat("crail", "#d9dcdd", .5))
    grid("deck", [[(X(u, sheer(u)), k * half(u, sheer(u)) * .995, sheer(u)) for u in us] for k in (-1, 0, 1)], mat("cdeck", "#5a2f27", .8, grime=.4)); T = [[(float(X(0, z)), k * float(half(0, z)), z) for k in np.linspace(-1, 1, 5)] for z in np.linspace(-3, deck, 5)]; grid("transom", T, m, attr=("hv", [[(p[1], p[2], 1) for p in r] for r in T])); revolve("bulb", [(-9, .2), (-4, 2.0), (1, 2.3), (4, 1.6), (5.4, .1)], m, 24, "x", (L / 2 - 2, 0, -5.4))
    wm = mat("cwhite", "#e9ecec", .45, grime=.25); hx = -L * .36; bw = B * .86
    for i, (w, l, h) in enumerate(((bw, 12, 3), (bw, 12, 3), (bw * .96, 11, 3), (bw * .96, 11, 3), (bw * .96, 11, 3), (bw * .96, 10.5, 3), (B * 1.06, 9, 3.2))):
        z = deck + i * 3 + h / 2; box("super", (hx, 0, z), (l, w, h - .12), wm, bevel=.05)
        gm = mat("cglass", "#0c1a24", .06, coat=1.0)
        for j in range(int(w / 1.9)):
            y = -w / 2 + (j + .7) * 1.9
            if i < 6: box("port", (hx + l / 2 + .02, y, z + .3), (.06, .8, .7), gm)
        if i == 6: box("bridge", (hx + l / 2 + .03, 0, z + .5), (.06, w - .5, 1.15), gm); [box("bridges", (hx, k * (w / 2 + .02), z + .5), (l - .8, .06, 1.15), gm) for k in (1, -1)]
    box("funnel", (hx - 9, 0, deck + 11), (6, 6, 15), mat("cfun", "#1c4f86", .4, grime=.3), bevel=.3); box("funtop", (hx - 9, 0, deck + 19), (5.4, 5.4, 1.2), mat("cft", "#101113", .6), bevel=.2); tube("mast", (hx, 0, deck + 21), (hx, 0, deck + 29), .25, wm, 10, .1); box("radar", (hx, 0, deck + 26), (.3, 3.4, .3), wm)
    cols = ["#b5342a", "#1f5f9e", "#2c7a4b", "#d88a1e", "#8a8f94", "#e4e2da", "#7a2f4a", "#12707a", "#c9b23a"]; boxes = []
    for bay in range(17):
        x = L * .37 - bay * 6.55 - (0 if bay < 1 else 0)
        if abs(x - hx) < 14 or abs(x - (hx - 9)) < 9 or x < -L / 2 + 6: continue
        hb = float(half((x + L / 2) / L, deck)) - .6; n = int(2 * hb / 2.5); top = rg.choice((4, 5, 5, 4)) if x < L * .3 else 3
        for j in range(n):
            for k in range(top - (rg.random() < .25)): boxes.append((x, (j - (n - 1) / 2) * 2.5, deck + 1.6 + k * 2.62 + 1.3, rg.choice(cols)))
    for c in cols:
        mm = corr(c); bm = bmesh.new()
        for x, y, z, q in boxes:
            if q != c: continue
            r = bmesh.ops.create_cube(bm, size=1.0); [setattr(v, "co", V((v.co.x * 6.1 + x, v.co.y * 2.44 + y, v.co.z * 2.58 + z))) for v in r["verts"]]
        finish("cont", bm, [mm], smooth=False)
    e = K.empty(name)
    for o in [o for o in bpy.data.objects if o not in before and o is not e]:
        if o.parent is None: o.parent = e
    return e
def corr(c):
    """corrugated container steel"""
    key = ("corr", c)
    if key in K._M: return K._M[key]
    m = bpy.data.materials.new("corr"); m.use_nodes = True; nt = m.node_tree; b = nt.nodes["Principled BSDF"]; N, L = nt.nodes.new, nt.links.new; co = N("ShaderNodeTexCoord").outputs["Object"]; w = N("ShaderNodeTexWave"); w.wave_profile = "SIN"; w.bands_direction = "DIAGONAL"; w.inputs["Scale"].default_value = 3.6; mp = N("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (1, 1, 0); L(co, mp.inputs[0]); L(mp.outputs[0], w.inputs["Vector"]); bp = N("ShaderNodeBump"); bp.inputs["Strength"].default_value = .8; bp.inputs["Distance"].default_value = .06; L(w.outputs[0], bp.inputs["Height"]); L(bp.outputs[0], b.inputs["Normal"])
    n = N("ShaderNodeTexNoise"); n.inputs["Scale"].default_value = .5; n.inputs["Detail"].default_value = 8; L(co, n.inputs["Vector"]); x = N("ShaderNodeMix"); x.data_type = "RGBA"; x.inputs[6].default_value = lin(c); x.inputs[7].default_value = tuple(v * .5 for v in lin(c)[:3]) + (1,); L(n.outputs[0], x.inputs[0]); L(x.outputs[2], b.inputs["Base Color"]); b.inputs["Roughness"].default_value = .55; K._M[key] = m; return m
def steel(name, top, boot, plate=(7.0, 2.2), rivets=True, line=0.0):
    """steel hull plates with seams, rivets along the seams, rust, salt; colour changes at the load line"""
    key = ("steel", name)
    if key in K._M: return K._M[key]
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; b = nt.nodes["Principled BSDF"]; N, L = nt.nodes.new, nt.links.new
    def M(op, a, c=None):
        n = N("ShaderNodeMath"); n.operation = op
        for i, v in enumerate((a, c)):
            if v is None: continue
            if isinstance(v, (int, float)): n.inputs[i].default_value = v
            else: L(v, n.inputs[i])
        return n.outputs[0]
    def ramp(v, a, b_, hi=1.0): n = N("ShaderNodeMapRange"); n.interpolation_type = "SMOOTHSTEP"; n.inputs[1].default_value, n.inputs[2].default_value, n.inputs[4].default_value = a, b_, hi; L(v, n.inputs[0]); return n.outputs[0]
    def mix(f, a, c, mode="MIX"):
        n = N("ShaderNodeMix"); n.data_type = "RGBA"; n.blend_type = mode
        for i, v in ((0, f), (6, a), (7, c)):
            if isinstance(v, (int, float)): n.inputs[i].default_value = v
            elif isinstance(v, str): n.inputs[i].default_value = lin(v)
            else: L(v, n.inputs[i])
        return n.outputs[2]
    at = N("ShaderNodeAttribute"); at.attribute_name = "hv"; sp = N("ShaderNodeSeparateXYZ"); L(at.outputs["Vector"], sp.inputs[0]); X, Z, _ = sp.outputs; cb = N("ShaderNodeCombineXYZ"); L(X, cb.inputs[0]); L(Z, cb.inputs[1]); br = N("ShaderNodeTexBrick"); br.inputs["Scale"].default_value = 1.0; br.inputs["Brick Width"].default_value = plate[0]; br.inputs["Row Height"].default_value = plate[1]; br.inputs["Mortar Size"].default_value = .018; br.inputs["Mortar Smooth"].default_value = .6; br.inputs["Color1"].default_value = (1, 1, 1, 1); br.inputs["Color2"].default_value = (.82, .82, .82, 1); br.inputs["Mortar"].default_value = (.6, .6, .6, 1); L(cb.outputs[0], br.inputs["Vector"])
    sm = N("ShaderNodeMapping"); sm.inputs["Scale"].default_value = (1.4, .16, 1); L(cb.outputs[0], sm.inputs[0]); st = N("ShaderNodeTexNoise"); st.inputs["Scale"].default_value = 1.1; st.inputs["Detail"].default_value = 8; L(sm.outputs[0], st.inputs["Vector"]); big = N("ShaderNodeTexNoise"); big.inputs["Scale"].default_value = .4; big.inputs["Detail"].default_value = 9; L(cb.outputs[0], big.inputs["Vector"]); fin = N("ShaderNodeTexNoise"); fin.inputs["Scale"].default_value = 9; fin.inputs["Detail"].default_value = 6; L(cb.outputs[0], fin.inputs["Vector"])
    c = mix(ramp(Z, line - .012, line + .012), boot, top); c = mix(.9, c, br.outputs["Color"], "MULTIPLY"); c = mix(M("MULTIPLY", ramp(st.outputs[0], .55, .75), .45), c, "#7a4326"); c = mix(M("MULTIPLY", ramp(big.outputs[0], .56, .8), .35), c, "#8b8f8f"); c = mix(ramp(fin.outputs[0], .68, .74, .6), c, "#5c2f1b"); L(c, b.inputs["Base Color"]); b.inputs["Roughness"].default_value = .42; h = M("MULTIPLY", br.outputs["Fac"], -1.0)
    if rivets:                                                                                        # two rows of round heads along every seam
        fr = lambda v, p: M("SUBTRACT", M("FRACT", M("DIVIDE", v, p)), .5); rows = None
        for off in (-.11, .11):
            zc = M("MULTIPLY", fr(M("ADD", Z, plate[1] / 2 + off), plate[1]), plate[1]); xc = M("MULTIPLY", fr(X, .19), .19); r2 = M("SQRT", M("ADD", M("MULTIPLY", zc, zc), M("MULTIPLY", xc, xc))); q = ramp(r2, .045, .02); rows = q if rows is None else M("MAXIMUM", rows, q)
        h = M("ADD", h, M("MULTIPLY", rows, 1.1))
    bp = N("ShaderNodeBump"); bp.inputs["Strength"].default_value = .6; bp.inputs["Distance"].default_value = .03; L(M("ADD", h, M("MULTIPLY", fin.outputs[0], .12)), bp.inputs["Height"]); L(bp.outputs[0], b.inputs["Normal"]); K._M[key] = m; return m
if __name__ == "__main__":
    K.setup(8, 25); e = barque(load="deck"); s = barque(sails="set", brace=35, name="barque_sailing"); s.location = (0, 60, 0); c = container(); c.location = (0, 150, 0)
    for o in (e, s, c): o.asset_mark()
    bpy.ops.file.pack_all(); bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(sys.argv[1]), compress=True); print("SAVED", sys.argv[1])
