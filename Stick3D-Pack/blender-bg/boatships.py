# Ships for the Turbinia Short (Style V1.2, real shapes): 1890s battleships (grey, ram bow, barbette turrets, casemates, buff funnels, pole masts
# with fighting tops, bunting), the steam picket boats that chase Turbinia, and the all-big-gun HMS Dreadnought (1906). Parametric lofts + parts.
# Axes (metres): +x bow, +y port, +z up, z = 0 is the WATERLINE, origin at midship on the centreline. Parts parent to one root empty.
import math, random
import numpy as np
import bpy, bmesh
from mathutils import Vector, Matrix
from jet import mat, lin, box, tube, loft, revolve, finish, poly, V

def deg(a): return math.radians(a)
def empty(name, parent=None, loc=(0, 0, 0)):
    o = bpy.data.objects.new(name, None); bpy.context.scene.collection.objects.link(o); o.location = loc
    if parent: o.parent = parent
    return o
def par(o, root): o.parent = root; return o

# ---------- riveted plate material: plate seams as real bump, plate-to-plate colour drift, rust streaks under ports and rails ----------
_PM = {}
def plated(name, color, rough=0.5, plate=3.9, strake=1.25, rust=0.45, seam=0.55, tag="", dirt="#3a3c3e", joint=0.45, tint2=0.86):
    key = (name, tag)
    if key in _PM: return _PM[key]
    m = bpy.data.materials.new(name + tag); m.use_nodes = True; nt = m.node_tree; b = nt.nodes["Principled BSDF"]
    tc = nt.nodes.new("ShaderNodeTexCoord"); sx = nt.nodes.new("ShaderNodeSeparateXYZ"); nt.links.new(tc.outputs["Object"], sx.inputs[0])
    cb = nt.nodes.new("ShaderNodeCombineXYZ"); nt.links.new(sx.outputs["X"], cb.inputs["X"]); nt.links.new(sx.outputs["Z"], cb.inputs["Y"])
    mp = nt.nodes.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (0.5 / plate, 0.25 / strake, 1.0); nt.links.new(cb.outputs[0], mp.inputs["Vector"])
    br = nt.nodes.new("ShaderNodeTexBrick"); br.offset = 0.5; br.inputs["Scale"].default_value = 1.0; br.inputs["Mortar Size"].default_value = 0.006; br.inputs["Mortar Smooth"].default_value = 0.6
    c0 = lin(color); br.inputs["Color1"].default_value = c0; br.inputs["Color2"].default_value = tuple(v * tint2 for v in c0[:3]) + (1,); br.inputs["Mortar"].default_value = tuple(v * joint for v in c0[:3]) + (1,)
    nt.links.new(mp.outputs[0], br.inputs["Vector"])
    # rust streaks: noise squeezed along x, long in z
    sm = nt.nodes.new("ShaderNodeMapping"); sm.inputs["Scale"].default_value = (0.9, 0.9, 0.14); nt.links.new(tc.outputs["Object"], sm.inputs["Vector"])
    nz = nt.nodes.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 2.2; nz.inputs["Detail"].default_value = 6; nt.links.new(sm.outputs[0], nz.inputs["Vector"])
    rr = nt.nodes.new("ShaderNodeMapRange"); rr.inputs["From Min"].default_value = 0.56; rr.inputs["From Max"].default_value = 0.78; rr.inputs["To Max"].default_value = rust; nt.links.new(nz.outputs["Fac"], rr.inputs["Value"])
    nz2 = nt.nodes.new("ShaderNodeTexNoise"); nz2.inputs["Scale"].default_value = 0.35; nz2.inputs["Detail"].default_value = 4; nt.links.new(tc.outputs["Object"], nz2.inputs["Vector"])
    pt = nt.nodes.new("ShaderNodeMix"); pt.data_type = "RGBA"; nt.links.new(br.outputs["Color"], pt.inputs[6]); pt.inputs[7].default_value = tuple(v * 0.7 for v in c0[:3]) + (1,); nt.links.new(nz2.outputs["Fac"], pt.inputs[0])
    rc = nt.nodes.new("ShaderNodeMix"); rc.data_type = "RGBA"; nt.links.new(rr.outputs[0], rc.inputs[0]); nt.links.new(pt.outputs[2], rc.inputs[6]); rc.inputs[7].default_value = lin("#5a3a26")
    dc = nt.nodes.new("ShaderNodeMix"); dc.data_type = "RGBA"; dc.inputs[0].default_value = 0.0; nt.links.new(rc.outputs[2], dc.inputs[6]); dc.inputs[7].default_value = lin(dirt)
    nt.links.new(dc.outputs[2], b.inputs["Base Color"])
    bp = nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = seam; bp.inputs["Distance"].default_value = 0.03; nt.links.new(br.outputs["Fac"], bp.inputs["Height"]); nt.links.new(bp.outputs["Normal"], b.inputs["Normal"])
    b.inputs["Roughness"].default_value = rough; b.inputs["Coat Weight"].default_value = 0.12; b.inputs["Coat Roughness"].default_value = 0.25
    _PM[key] = m; return m

# ---------- hull ----------
def hull_rings(L, B, draft, free_bow, free_mid, free_stern, tumble=0.9, n=44, sections=48, ram=0.0, belt=1.6):
    """rings (stern -> bow) of the hull skin. each ring = [deck centre ... keel ... deck centre] (full circuit), plus a band id per point (0 deck, 1 topside, 2 belt, 3 boot red).
    plan form: round counter stern, long parallel body, fine raked bow whose forefoot rises"""
    rings, bands = [], []
    for i in range(sections + 1):
        u = i / sections; x = -L / 2 + u * L
        if u < 0.14: p = math.sqrt(max(u / 0.14, 0.0)) ** 0.9 * 0.97 + 0.03 * (u / 0.14)
        elif u < 0.52: p = 1.0
        else: p = max((1 - (u - 0.52) / 0.48), 0.0) ** 0.62
        p = min(1.0, p * (1.0 if u < 0.52 else 1.0)); hb = max(B / 2 * p, 0.0)
        d = draft * (1 - 0.92 * max((u - 0.86) / 0.14, 0.0) ** 2) * (1 - 0.35 * max((0.1 - u) / 0.1, 0.0) ** 2)
        sheer = free_mid + (free_bow - free_mid) * max((u - 0.55) / 0.45, 0.0) ** 2.1 + (free_stern - free_mid) * max((0.35 - u) / 0.35, 0.0) ** 2
        t = tumble * min(1.0, hb / (B / 2 + 1e-6)) * (1 if u < 0.9 else 0.4)
        half = [(0.0, sheer - 0.25), (max(hb - t, 0.0), sheer), (hb * 0.995, belt * 0.55), (hb, 0.0), (hb * 0.97, -d * 0.35), (hb * 0.74, -d * 0.82), (hb * 0.32, -d * 0.99), (0.0, -d)]
        sb = [0, 1, 2, 3, 3, 3]                      # band of each segment of the half profile (deck edge, topside, dark belt, red boot ...)
        ring = [V((x, y, z)) for (y, z) in half[:-1]] + [V((x, 0.0, -d))] + [V((x, -y, z)) for (y, z) in reversed(half[:-1])]
        rings.append(ring); bands.append(sb + [3, 3] + list(reversed(sb)) + [0])
    return rings, bands

def hull(root, L, B, draft, free_bow, free_mid, free_stern, paint, boot, deck, belt_mat, tumble=0.9, name="hull", tag=""):
    rings, bands = hull_rings(L, B, draft, free_bow, free_mid, free_stern, tumble)
    mats = [deck, paint, belt_mat, boot]
    def mf(i, j): return {0: 1, 1: 1, 2: 2, 3: 3}[bands[i][j]]
    h = loft(name, rings, mats, mat_fn=mf, closed=True, caps=(True, True), crease=55.0); h.parent = root
    return h, rings

def deck_surface(root, L, B, free_mid, free_bow, free_stern, deckm, n=40, inset=0.55):
    """thin planked deck slab following the sheer line"""
    rings = []
    for i in range(n + 1):
        u = i / n; x = -L / 2 + u * L
        p = (math.sqrt(max(u / 0.14, 0)) if u < 0.14 else 1.0 if u < 0.52 else max(1 - (u - 0.52) / 0.48, 0) ** 0.62)
        hb = max(B / 2 * p - inset, 0.0)
        z = free_mid + (free_bow - free_mid) * max((u - 0.55) / 0.45, 0) ** 2.1 + (free_stern - free_mid) * max((0.35 - u) / 0.35, 0) ** 2 + 0.02
        rings.append([V((x, hb, z)), V((x, 0, z + 0.12)), V((x, -hb, z)), V((x, 0, z - 0.04))])
    return rings

def sheer_z(u, free_mid, free_bow, free_stern): return free_mid + (free_bow - free_mid) * max((u - 0.55) / 0.45, 0) ** 2.1 + (free_stern - free_mid) * max((0.35 - u) / 0.35, 0) ** 2

# ---------- parts ----------
def funnel(root, x, z0, h, rx, ry, paint, cap, name="funnel", tag=""):
    prof = [(z0, 1.0), (z0 + h * 0.96, 0.9), (z0 + h, 0.92)]
    rings = []
    for z, k in prof:
        rings.append([V((x + math.cos(2 * math.pi * j / 40) * rx * k, math.sin(2 * math.pi * j / 40) * ry * k, z)) for j in range(40)])
    f = loft(name, rings, [paint], caps=(False, False), crease=60.0); f.parent = root
    top = loft(name + "_top", [[V((x + math.cos(2 * math.pi * j / 40) * rx * 0.92, math.sin(2 * math.pi * j / 40) * ry * 0.92, z0 + h - 0.9 + dz)) for j in range(40)] for dz in (0.0, 0.9)], [cap], caps=(False, False), crease=60.0); top.parent = root
    # steam pipe + guy wires + ladder rungs
    sp = tube(name + "_pipe", (x - rx * 1.05, 0.0, z0 + 2), (x - rx * 1.05, 0.0, z0 + h * 0.97), 0.12, paint, n=10); sp.parent = root
    return f

def mast(root, x, z0, h, base_r, paint, lines_to, top=True, name="mast", tag=""):
    """pole mast with fighting top (round platform with rail), topmast, yard; rigging to deck points"""
    m = tube(name, (x, 0, z0), (x, 0, z0 + h * 0.72), base_r, paint, n=16, r2=base_r * 0.62); m.parent = root
    tm = tube(name + "_top", (x, 0, z0 + h * 0.70), (x, 0, z0 + h), base_r * 0.5, paint, n=12, r2=base_r * 0.17); tm.parent = root
    zt = z0 + h * 0.52
    plat = revolve(name + "_plat", [(zt, 0.0), (zt, 1.8), (zt + 0.18, 1.95), (zt + 0.18, 0.0)], paint, n=32, axis="z", c=(x, 0, 0), close=True); plat.parent = root
    rail = revolve(name + "_rail", [(zt + 0.18, 1.95), (zt + 1.0, 1.95), (zt + 1.0, 1.85), (zt + 0.18, 1.85)], paint, n=32, axis="z", c=(x, 0, 0), close=False); rail.parent = root
    yard = tube(name + "_yard", (x, -h * 0.17, z0 + h * 0.80), (x, h * 0.17, z0 + h * 0.80), base_r * 0.14, paint, n=8); yard.parent = root
    gaff = tube(name + "_flag", (x, 0, z0 + h), (x, 0, z0 + h + 2.2), 0.035, paint, n=6); gaff.parent = root
    for (px, py, pz) in lines_to:
        for sgn in ((1, -1) if py != 0 else (1,)):
            l = tube(name + "_stay", (x, 0, z0 + h * 0.62), (px, py * sgn, pz), 0.018, mat("rigging", "#1d1d1f", 0.7), n=5); l.parent = root
    return m

def turret(root, x, y, z, r, paint, barrel_m, nbar=2, yaw=0.0, name="turret", barrel_len=11.0, bore=0.30, elev=0.12):
    """barbette ring + armoured gun house + barrels (muzzles bright, bore dark)"""
    bb = revolve(name + "_barb", [(z - 0.4, r * 1.05), (z + 0.9, r * 1.0)], paint, n=48, axis="z", c=(x, y, 0), close=False); bb.parent = root
    gh = revolve(name + "_house", [(z + 0.9, r * 0.98), (z + 0.95, r * 1.08), (z + r * 1.0, r * 1.02), (z + r * 1.05, r * 0.78), (z + r * 1.1, 0.0)], paint, n=48, axis="z", close=True); gh.parent = root
    gh.location = (x, y, 0); gh.rotation_euler = (0, 0, yaw)         # turn about its own axis: turning about the ship's centre left aft guns with no turret
    for k in range(nbar):
        oy = (k - (nbar - 1) / 2) * r * 0.62
        c, s = math.cos(yaw), math.sin(yaw)
        a = V((x + c * r * 0.9 - s * oy, y + s * r * 0.9 + c * oy, z + r * 0.55)); b = V((a.x + c * barrel_len, a.y + s * barrel_len, a.z + barrel_len * elev))
        t = tube(name + "_gun", a, b, bore * 0.5, barrel_m, n=18, r2=bore * 0.42); t.parent = root
        mz = tube(name + "_muzzle", b - (b - a).normalized() * 0.5, b, bore * 0.5, barrel_m, n=18); mz.parent = root
        # sleeve at the mantlet
        sl = tube(name + "_sleeve", a - (b - a).normalized() * 0.2, a + (b - a).normalized() * 3.4, bore * 0.72, paint, n=18); sl.parent = root

def casemates(root, L, B, z_mid, paint, gunm, boxm, rng, sides=(1, -1), n=6, x0=-0.28, x1=0.28):
    """row of 6-inch guns poking out of square ports along each side + circular portholes"""
    for sg in sides:
        for i in range(n):
            x = L * (x0 + (x1 - x0) * i / (n - 1)); y = sg * (B / 2 - 0.55)
            port = box("port", (x, y + sg * 0.02, z_mid), (2.1, 0.22, 1.5), boxm); port.parent = root
            t = tube("gun6", (x, y, z_mid), (x, y + sg * 2.6, z_mid - 0.1), 0.16, gunm, n=12, r2=0.13); t.parent = root
            sh = box("shield", (x, y + sg * 0.12, z_mid), (1.6, 0.12, 1.25), paint); sh.parent = root
    # portholes on the topside, in groups
    bm = bmesh.new(); pm = mat("porthole", "#0f1214", 0.2)
    for sg in sides:
        for k in range(int(L / 3.2)):
            x = -L * 0.42 + k * 3.2
            if abs(x) < L * 0.30 and k % 2 == 0: continue
            yy = sg * (B / 2 - 0.14); z = z_mid - 1.55
            for j in range(10):
                a = 2 * math.pi * j / 10; b_ = 2 * math.pi * (j + 1) / 10
                bm.faces.new([bm.verts.new(V((x, yy, z))), bm.verts.new(V((x + math.cos(a) * 0.26, yy + sg * 0.02, z + math.sin(a) * 0.26))), bm.verts.new(V((x + math.cos(b_) * 0.26, yy + sg * 0.02, z + math.sin(b_) * 0.26)))])
    o = finish("portholes", bm, [pm], smooth=False); o.parent = root

def bunting(root, pts, rng, tag="", flags_per_m=1.2, drop=0.55, size=(0.55, 0.38)):
    """dressed-overall flags hanging from a catenary through pts (list of Vector). one mesh, 6 flag colours"""
    cols = ["#c8261f", "#1a3d8f", "#f2c230", "#f1f1ec", "#1b1b1b", "#2b7a3a"]; ms = [mat("flag" + str(i), c, 0.8, tag=tag) for i, c in enumerate(cols)]
    bm = bmesh.new(); layers = []
    L = sum((pts[i + 1] - pts[i]).length for i in range(len(pts) - 1)); n = int(L * flags_per_m)
    def at(s):
        acc = 0
        for i in range(len(pts) - 1):
            d = (pts[i + 1] - pts[i]).length
            if acc + d >= s or i == len(pts) - 2:
                k = (s - acc) / d; p = pts[i].lerp(pts[i + 1], k); sag = 4 * k * (1 - k) * d * 0.045
                return p - V((0, 0, sag)), (pts[i + 1] - pts[i]).normalized()
            acc += d
    mids = []
    for i in range(n):
        p, tg = at(L * (i + 0.5) / n); w, h = size[0] * rng.uniform(0.8, 1.2), size[1] * rng.uniform(0.9, 1.3)
        side = V((-tg.y, tg.x, 0)).normalized() * 0.5; mi = rng.randrange(len(ms)); sway = V((0, 0, 0))
        v = [bm.verts.new(p - tg * w / 2), bm.verts.new(p + tg * w / 2), bm.verts.new(p + tg * w / 2 - V((0, 0, h)) + side * 0.15), bm.verts.new(p - tg * w / 2 - V((0, 0, h)) + side * 0.1)]
        f = bm.faces.new(v); f.material_index = mi
    o = finish("bunting", bm, ms, smooth=False); o.parent = root
    # the line itself
    for i in range(len(pts) - 1):
        l = tube("halyard", pts[i], pts[i + 1], 0.012, mat("rigging", "#1d1d1f", 0.7), n=4); l.parent = root
    return o

# ---------- the 1890s battleship ----------
class Spec: pass
def battleship(spec=None, name="bb", seed=1, dress=False, tag="", ensign=True):
    """grey Victorian battleship ~120 m: 2 twin 12-inch barbettes, 12 casemate guns a side, 2 buff funnels, 2 military masts. returns root"""
    sp = dict(L=118.0, B=22.0, draft=7.6, fb=8.2, fm=5.8, fs=6.0, funnels=2, hull="#686f76", seed=seed)
    if spec: sp.update(spec)
    rng = random.Random(sp["seed"]); L, B = sp["L"], sp["B"]; root = empty(name)
    paint = plated("shipgrey", sp["hull"], 0.5, tag=tag); boot = mat("antifoul", "#8a2e24", 0.8, grime=0.6, tag=tag)
    belt_m = mat("beltdark", "#3b4045", 0.7, grime=0.7, tag=tag); deckm = deck_wood(tag)
    sup = plated("supergrey", "#7d848a", 0.55, plate=2.6, strake=0.9, rust=0.3, seam=0.5, tag=tag); dark = mat("darkgrey", "#2f3338", 0.5, metal=0.6, tag=tag); buff = mat("funnelbuff", "#767d84", 0.6, grime=0.7, tag=tag); black = mat("funnelblack", "#18191b", 0.5, tag=tag)
    brassm = mat("brass_s", "#c2994a", 0.25, metal=1.0, tag=tag)
    h, rings = hull(root, L, B, sp["draft"], sp["fb"], sp["fm"], sp["fs"], paint, boot, deckm, belt_m, tag=tag)
    dk = loft(name + "_deck", deck_surface(root, L, B, sp["fm"], sp["fb"], sp["fs"], deckm), [deckm], closed=True, caps=(True, True), crease=60.0); dk.parent = root
    zd = sp["fm"]
    # central citadel: the long casemate block, bridge, chart house
    cit = box(name + "_cit", (0, 0, zd + 1.3), (L * 0.50, B * 0.62, 2.6), sup, bevel=0.15); cit.parent = root
    casemates(root, L, B * 0.64, zd + 1.3, sup, dark, belt_m, rng, n=7, x0=-0.22, x1=0.22)
    up = box(name + "_upper", (L * 0.02, 0, zd + 3.6), (L * 0.26, B * 0.40, 2.0), sup, bevel=0.12); up.parent = root
    bridge = box(name + "_bridge", (L * 0.19, 0, zd + 4.4), (7.0, B * 0.56, 1.8), sup, bevel=0.1); bridge.parent = root
    wing = box("wing", (L * 0.19, 0, zd + 4.9), (3.6, B * 0.70, 0.18), dark); wing.parent = root
    brass_e = mat("brass_eye", "#b08a3c", 0.35, metal=0.9, tag=tag); canvas_w = mat("canvas_s", "#cfcab8", 0.9, grime=0.45, tag=tag)                # canvas dodger along the bridge wing rail
    for s in (1, -1):
        rail = box("rail", (L * 0.19, s * B * 0.35, zd + 5.55), (4.0, 0.06, 1.1), canvas_w); rail.parent = root
        rt = box("rail_top", (L * 0.19, s * B * 0.35, zd + 6.12), (4.0, 0.1, 0.06), dark); rt.parent = root
        for q in range(-2, 3):          # canvas panel seams, lacing eyelets along the top, and a stencil band, so the dodger is not a blank slab
            sm = box("seam", (L * 0.19 + 0.9 * q, s * B * 0.35 + s * 0.035, zd + 5.55), (0.03, 0.02, 1.1), dark); sm.parent = root
            for ey in (0.0, 0.18, 0.36, 0.54, 0.72, 0.9):
                ey_ = box("eyelet", (L * 0.19 + 0.9 * q + 0.14, s * B * 0.35 + s * 0.04, zd + 5.07 + ey), (0.045, 0.02, 0.045), brass_e); ey_.parent = root
        bd = box("band", (L * 0.19, s * B * 0.35 + s * 0.035, zd + 5.2), (4.0, 0.02, 0.16), mat("navy_band", "#23314a", 0.8, tag=tag)); bd.parent = root
    for j in range(4):
        win = box("win", (L * 0.19 + 3.3, -1.6 + j * 1.05, zd + 4.55), (0.1, 0.7, 0.55), mat("glass_win", "#111a22", 0.05, glass=True, tag=tag)); win.parent = root
    # turrets
    fx, ax = L * 0.30, -L * 0.31
    turret(root, fx, 0, zd + 0.1, 3.7, paint, dark, nbar=2, yaw=0.0, name="tf", barrel_len=11.5)
    turret(root, ax, 0, zd + 0.1, 3.7, paint, dark, nbar=2, yaw=math.pi, name="ta", barrel_len=11.5)
    # funnels
    fxs = (-L * 0.10, L * 0.06) if sp["funnels"] == 2 else (-L * 0.15, -L * 0.02, L * 0.11)
    for i, fxv in enumerate(fxs): funnel(root, fxv, zd + 4.4, 14.5, 3.0, 3.5, buff, black, name=f"fun{i}", tag=tag)
    # masts with fighting tops
    for mxv in (L * 0.17, -L * 0.20):
        mast(root, mxv, zd + 4.3, 39.0, 0.52, sup, [(mxv + 14, 0.0, zd), (mxv - 14, 0, zd), (mxv + 6, B * 0.45, zd), (mxv - 6, B * 0.45, zd)], name="mast")
    # bow / stern
    ja = tube("jackstaff", (L / 2 - 4.0, 0, sp["fb"] - 0.3), (L / 2 - 4.0, 0, sp["fb"] + 4.5), 0.06, sup, n=6); ja.parent = root
    ens = tube("ensignstaff", (-L / 2 + 5.0, 0, sp["fs"] - 0.3), (-L / 2 + 5.0, 0, sp["fs"] + 7.0), 0.08, sup, n=6); ens.parent = root
    anc = tube("anchor", (L * 0.43, B * 0.24, sp["fb"] - 1.0), (L * 0.43 + 0.1, B * 0.24 + 0.1, sp["fb"] - 3.8), 0.14, dark, n=8); anc.parent = root
    anc2 = tube("anchor", (L * 0.43, -B * 0.24, sp["fb"] - 1.0), (L * 0.43 + 0.1, -B * 0.24 - 0.1, sp["fb"] - 3.8), 0.14, dark, n=8); anc2.parent = root
    # boat booms with launches on each side
    for s in (1, -1):
        for k in range(3):
            bx = -L * 0.06 + k * 8.0; bo = tube("boom", (bx, s * B * 0.42, zd + 0.5), (bx, s * (B * 0.5 + 3.0), zd + 1.6), 0.15, dark, n=8); bo.parent = root
            boat = pinnace(None, scale=0.62, tag=tag, root_name="launch"); boat.parent = root; boat.location = (bx - 3.0, s * (B * 0.5 + 3.5), -0.2); boat.rotation_euler = (0, 0, 0)
    rl = mat("rail_s", "#2b2f33", 0.5, metal=0.6, tag=tag)
    for s in (1, -1):
        xs_ = [(-L * 0.46 + k * 2.6) for k in range(int(L * 0.9 / 2.6))]
        def hbo(x): u = (x + L / 2) / L; pp = (math.sqrt(max(u / 0.14, 0)) if u < 0.14 else 1.0 if u < 0.52 else max(1 - (u - 0.52) / 0.48, 0) ** 0.62); return max(B / 2 * pp - 0.7, 0.2)
        for x in xs_: st = tube("stanch", (x, s * hbo(x), sheer_z((x + L / 2) / L, sp["fm"], sp["fb"], sp["fs"])), (x, s * hbo(x), sheer_z((x + L / 2) / L, sp["fm"], sp["fb"], sp["fs"]) + 1.0), 0.04, rl, n=5); st.parent = root
        for dzz in (0.5, 1.0):
            for a, b2 in zip(xs_[:-1], xs_[1:]):
                w = tube("rail", V((a, s * hbo(a), sheer_z((a + L / 2) / L, sp["fm"], sp["fb"], sp["fs"]) + dzz)), V((b2, s * hbo(b2), sheer_z((b2 + L / 2) / L, sp["fm"], sp["fb"], sp["fs"]) + dzz)), 0.02, rl, n=4); w.parent = root
    for fxv in fxs:
        for (dx, dy) in ((5.5, 3.6), (5.5, -3.6), (-5.5, 3.6), (-5.5, -3.6)):
            gw = tube("guy", V((fxv, 0, zd + 4.4 + 12.5)), V((fxv + dx, dy, zd + 1.0)), 0.035, rl, n=4); gw.parent = root
    # trumpet ventilator cowls with red mouths (owner's reference picture 2), gold scrollwork on the bow
    redm = mat("cowl_red", "#8a2a22", 0.6, tag=tag)
    for k, (vx, vy, yaw) in enumerate(((-L * 0.30, 3.2, 0.6), (-L * 0.30, -3.2, -0.6), (-L * 0.16, 3.6, 0.3), (-L * 0.16, -3.6, -0.3), (L * 0.18, 3.6, 2.8), (L * 0.18, -3.6, -2.8), (L * 0.36, 2.6, 3.2), (L * 0.36, -2.6, 3.0))):
        zv = sp["fm"] if abs(vx) < L * 0.25 else (sp["fb"] if vx > 0 else sp["fs"])
        cw = revolve("cowl", [(0.0, 0.0), (0.0, 0.45), (1.6, 0.45), (2.0, 0.6), (2.7, 1.2), (2.9, 1.25)], dark, n=20, axis="z"); cw.location = (vx, vy, zv); cw.rotation_euler = (0.0, 0.55, yaw); cw.parent = root
        cm = revolve("cowl_mouth", [(2.85, 0.0), (2.85, 1.18), (2.6, 0.0)], redm, n=20, axis="z"); cm.location = (vx, vy, zv); cm.rotation_euler = (0.0, 0.55, yaw); cm.parent = root
    for s in (1, -1):
        sc_ = box("scroll", (L / 2 - 1.4, s * B * 0.07, sp["fb"] - 1.7), (2.6, 0.06, 0.28), brassm); sc_.parent = root; sc_.rotation_euler = (0, -0.25, s * 0.18)
    # gangway
    for s in (1, -1):
        ld = box("ladder", (L * 0.05, s * (B / 2 + 0.25), zd - 1.9), (7.0, 0.06, 4.4), dark, rot=(0, 0, 0)); ld.parent = root
    if dress:
        fl = [V((L / 2 - 2, 0, sp["fb"] + 3.6)), V((L * 0.17, 0, zd + 4.3 + 39 * 0.9)), V((-L * 0.20, 0, zd + 4.3 + 39 * 0.9)), V((-L / 2 + 4, 0, sp["fs"] + 5.5))]
        bunting(root, fl, rng, tag=tag)
    battleship_detail(root, L, B, zd, sp, fxs, tag, dark, sup, belt_m, rng)
    return root

def deck_wood(tag=""):
    """worn grey-brown deck planks (Poly Haven weathered_planks, boards along the ship); plain colour if the textures are missing"""
    try:
        import jetscene as JS
        return JS.tex_mat("bb_deck", "weathered_planks", scale=3.0, tint="#cdbfa3", normal=1.0, box_map=True)
    except Exception: return mat("deckwood", "#8d7b5c", 0.8, grime=0.6, tag=tag)

def battleship_detail(root, L, B, zd, sp, fxs, tag, dark, sup, belt_m, rng):
    """what picture 2 has and the first pass lacked: boat deck with ship's boats on chocks, bridge with wings, canvas dodgers and compass platform, searchlights,
    12-pounders on the casemate roof, funnel hoops, whistles, capstans, windlass, skylights, hatches, bollards, ratlines, turret hoods"""
    canvas = mat("canvas_s", "#c9c5b4", 0.9, grime=0.5, tag=tag); glassw = mat("glass_win", "#111a22", 0.05, glass=True, tag=tag); brassm = mat("brass_s", "#c2994a", 0.25, metal=1.0, tag=tag)
    black = mat("funnelblack", "#18191b", 0.5, tag=tag); white = mat("launch_white", "#d9d6c8", 0.6, grime=0.5, tag=tag); wood = mat("deckfit_wood", "#6b5a42", 0.7, grime=0.6, tag=tag)
    def P(o): o.parent = root; return o
    ztop = zd + 4.6                                    # roof of the upper citadel = the boat deck
    # --- boat deck: two ship's boats a side on chocks between the funnels, rails round the edge
    for sy in (-1, 1):
        for k, bx in enumerate((-6.0, 1.0)):
            b = pinnace(None, scale=0.42, tag=tag, root_name="shipsboat"); b.parent = root; b.location = (bx, sy * 2.7, ztop + 0.25)
            for dx in (-1.6, 1.6): P(box("chock", (bx + dx, sy * 2.7, ztop + 0.12), (0.18, 1.3, 0.24), wood))
    rl = mat("rail_s", "#2b2f33", 0.5, metal=0.6, tag=tag)
    for sy in (-1, 1):
        xs_ = [L * 0.02 - 15.0 + k * 2.5 for k in range(13)]
        for x in xs_: P(tube("bd_stanch", (x, sy * 4.3, ztop), (x, sy * 4.3, ztop + 1.0), 0.035, rl, n=5))
        for dz in (0.5, 1.0): P(tube("bd_rail", (xs_[0], sy * 4.3, ztop + dz), (xs_[-1], sy * 4.3, ztop + dz), 0.02, rl, n=4))
    # --- 12-pounders with shields on the casemate roof (six a side)
    for sy in (-1, 1):
        for k in range(6):
            x = -L * 0.20 + k * L * 0.07 + (L * 0.07 if x_gap(k, L) else 0); y = sy * (B * 0.31 - 0.6)
            P(tube("qf_gun", (x, y, zd + 3.0), (x, y + sy * 2.2, zd + 3.05), 0.07, dark, n=8)); P(box("qf_shield", (x, y + sy * 0.35, zd + 3.1), (0.8, 0.05, 0.75), sup)); P(tube("qf_pedestal", (x, y, zd + 2.6), (x, y, zd + 3.0), 0.1, dark, n=8))
    # --- bridge: more windows, wings with canvas dodgers, compass platform with binnacle, awning stanchions, chart house roof, signal yard
    bx = L * 0.19
    for j in range(8): P(box("bwin", (bx + 3.52, -5.4 + j * 1.55, zd + 4.55), (0.06, 0.8, 0.55), glassw))
    for sy in (-1, 1):
        for j in range(3): P(box("bwin_s", (bx - 1.6 + j * 1.6, sy * (B * 0.28 + 0.02), zd + 4.55), (0.8, 0.06, 0.55), glassw))
        P(box("wing_search", (bx + 0.6, sy * (B * 0.35 - 0.6), zd + 5.2), (0.2, 0.2, 0.3), dark))
        sl = tube("wing_light", (bx + 0.6, sy * (B * 0.35 - 0.6), zd + 5.5), (bx + 1.9, sy * (B * 0.35 - 0.6), zd + 5.6), 0.36, dark, n=14); P(sl); P(tube("wing_light_rim", (bx + 1.85, sy * (B * 0.35 - 0.6), zd + 5.59), (bx + 1.98, sy * (B * 0.35 - 0.6), zd + 5.6), 0.38, brassm, n=14))
    P(box("chart_roof", (bx, 0, zd + 5.43), (7.6, B * 0.60, 0.16), dark))
    P(box("compass_plat", (bx + 0.4, 0, zd + 5.65), (3.4, 4.4, 0.14), dark))
    P(tube("binnacle", (bx + 1.4, 0, zd + 5.7), (bx + 1.4, 0, zd + 6.4), 0.2, brassm, n=14)); P(revolve("binnacle_top", [(zd + 6.4, 0.0), (zd + 6.4, 0.28), (zd + 6.62, 0.2), (zd + 6.66, 0.0)], dark, n=16, axis="z", c=(bx + 1.4, 0, 0), close=True))
    for sx_, sy_ in ((-1.2, -2.0), (-1.2, 2.0), (2.0, -2.0), (2.0, 2.0)): P(tube("awn_post", (bx + 0.4 + sx_, sy_, zd + 5.7), (bx + 0.4 + sx_, sy_, zd + 7.0), 0.04, rl, n=5))
    P(box("awning", (bx + 0.4, 0, zd + 7.05), (3.6, 4.6, 0.06), canvas))
    for sy in (-1, 1):
        for dz in (0.5, 1.0): P(tube("compass_rail", (bx - 1.2, sy * 2.2, zd + 5.7 + dz * 0.5), (bx + 2.0, sy * 2.2, zd + 5.7 + dz * 0.5), 0.02, rl, n=4))
    P(tube("signal_yard", (bx - 2.6, -3.4, zd + 8.0), (bx - 2.6, 3.4, zd + 8.0), 0.05, rl, n=6))
    # --- funnels: hoops, whistles
    for i, fxv in enumerate(fxs):
        for fz in (0.30, 0.62):
            hp = revolve("hoop", [(zd + 4.4 + 14.5 * fz, 3.05), (zd + 4.4 + 14.5 * fz + 0.22, 3.05), (zd + 4.4 + 14.5 * fz + 0.22, 3.0), (zd + 4.4 + 14.5 * fz, 3.0)], black, n=40, axis="z", c=(fxv, 0, 0)); hp.scale = (1.0, 3.5 / 3.0, 1.0); P(hp)
        wh = tube("whistle", (fxv + 3.0, 0.0, zd + 4.4 + 9.0), (fxv + 3.0, 0.0, zd + 4.4 + 10.4), 0.09, brassm, n=8, r2=0.14); P(wh)
    # --- searchlights on the fighting tops
    for mxv in (L * 0.17, -L * 0.20):
        zt = zd + 4.3 + 39.0 * 0.52
        for sy in (-1, 1):
            P(tube("top_light", (mxv + 0.3, sy * 1.0, zt + 0.5), (mxv + 1.6, sy * 1.2, zt + 0.55), 0.3, dark, n=12)); P(tube("top_light_rim", (mxv + 1.55, sy * 1.19, zt + 0.55), (mxv + 1.68, sy * 1.2, zt + 0.55), 0.32, brassm, n=12))
        P(tube("top_gun", (mxv - 0.5, 0.0, zt + 0.5), (mxv - 2.0, 0.0, zt + 0.7), 0.06, dark, n=6))
        # ratlines: two shrouds a side with rungs
        zb = zd + 4.3 + 39.0 * 0.1; ze = zt
        for sy in (-1, 1):
            a0 = V((mxv - 0.5, sy * B * 0.44, zd + 1.0)); a1 = V((mxv + 0.5, sy * B * 0.44, zd + 1.0)); t0 = V((mxv - 0.5, sy * 1.5, zt)); t1 = V((mxv + 0.5, sy * 1.5, zt))
            for u in np.linspace(0.12, 0.92, 15):
                P(tube("rung", a0.lerp(t0, u), a1.lerp(t1, u), 0.012, mat("rigging", "#1d1d1f", 0.7), n=3))
    # --- fore deck: windlass + capstans + bollards + skylights + hatches; anchor crane
    P(box("windlass", (L * 0.40, 0, zd + 0.25), (2.4, 1.6, 0.5), dark)); P(tube("wl_drum1", (L * 0.40, -1.1, zd + 0.6), (L * 0.40, -0.45, zd + 0.6), 0.32, dark, n=14)); P(tube("wl_drum2", (L * 0.40, 0.45, zd + 0.6), (L * 0.40, 1.1, zd + 0.6), 0.32, dark, n=14))
    for cx in (L * 0.34, -L * 0.40): P(tube("capstan", (cx, 0, zd + 0.0), (cx, 0, zd + 0.9), 0.35, brassm, n=14)); P(revolve("capstan_cap", [(zd + 0.9, 0.0), (zd + 0.9, 0.42), (zd + 1.05, 0.42), (zd + 1.05, 0.0)], dark, n=14, axis="z", c=(cx, 0, 0), close=True))
    for k, x in enumerate(np.linspace(-L * 0.40, L * 0.42, 14)):
        for sy in (-1, 1):
            if abs(x) < L * 0.2: continue
            P(tube("bollard", (x, sy * (B * 0.30 - 0.5 * (abs(x) > L * 0.3)), zd), (x, sy * (B * 0.30 - 0.5 * (abs(x) > L * 0.3)), zd + 0.5), 0.1, dark, n=8))
    for sx_ in (-0.36, -0.34): P(box("skylight", (L * sx_, 2.0, zd + 0.3), (1.6, 1.0, 0.6), dark)); P(box("skylight_g", (L * sx_, 2.0, zd + 0.62), (1.4, 0.8, 0.06), glassw))
    for k in range(3): P(box("hatch", (L * (0.12 + 0.025 * k) + 8.0, -2.2 if k % 2 else 2.2, zd + 0.1), (1.2, 1.2, 0.2), wood))
    for sy in (-1, 1): P(tube("anchor_crane", (L / 2 - 6.0, sy * B * 0.22, sp["fb"] - 0.2), (L / 2 - 6.0, sy * (B * 0.22 + 1.6), sp["fb"] + 1.4), 0.1, dark, n=8))
    # --- turret hoods + rivet seam rings
    for (tx, yaw) in ((L * 0.30, 0.0), (-L * 0.31, math.pi)):
        c = 1.0 if yaw == 0.0 else -1.0
        for hy in (-1.1, 1.1): P(box("tur_hood", (tx - c * 0.5, hy, zd + 0.1 + 3.9), (1.1, 0.9, 0.6), dark, bevel=0.05))
        P(box("tur_hatch", (tx - c * 1.6, 0.0, zd + 0.1 + 3.95), (0.9, 0.9, 0.12), dark))

def x_gap(k, L): return k >= 3                        # leave a gap in the gun row for the bridge structure

# ---------- steam picket boat / pinnace ----------
def pinnace(spec=None, scale=1.0, tag="", root_name="pinnace"):
    """navy steam picket boat ~16 m: planked open hull, white canopy aft, tall thin funnel, stem post, ensign"""
    L, B = 16.0, 3.3; root = empty(root_name)
    hullm = mat("picket_hull", "#2a2d31", 0.5, coat=0.1, grime=0.7, tag=tag); wood = mat("picket_wood", "#9a7a4c", 0.55, grime=0.6, tag=tag); white = mat("picket_white", "#e5e2d8", 0.55, grime=0.6, tag=tag); boot = mat("picket_boot", "#6a2b22", 0.7, tag=tag)
    rings = []; bands = []
    for i in range(30):
        u = i / 29; x = -L / 2 + u * L
        p = (math.sqrt(u / 0.12) if u < 0.12 else 1.0 if u < 0.55 else max(1 - (u - 0.55) / 0.45, 0) ** 0.7); hb = B / 2 * p; free = 0.95 + 0.7 * max((u - 0.6) / 0.4, 0) ** 2
        d = 0.55 * (1 - 0.8 * max((u - 0.8) / 0.2, 0) ** 2)
        half = [(hb * 0.7, free), (hb, free - 0.1), (hb, 0.0), (hb * 0.8, -d * 0.7), (hb * 0.35, -d * 0.98)]
        ring = [V((x, y, z)) for y, z in half] + [V((x, 0, -d))] + [V((x, -y, z)) for y, z in reversed(half)]
        rings.append(ring)
    def mf(i, j): return 3 if j in (3, 4, 5, 6, 7) else 0 if j in (0, 1, 10, 11) else 1
    h = loft(root_name + "_hull", rings, [hullm, wood, white, boot], mat_fn=lambda i, j: (2 if j in (0, 9) else 0 if j in (1, 8) else 1 if j == 10 else 3), crease=55.0); h.parent = root
    # interior floor + thwarts
    fl = box("sole", (0, 0, 0.1), (L * 0.78, B * 0.70, 0.08), wood); fl.parent = root
    for xx in (-3.0, -0.5, 2.0): th = box("thwart", (xx, 0, 0.55), (0.28, B * 0.56, 0.06), wood); th.parent = root
    # engine casing + funnel
    cs = box("casing", (0.8, 0, 0.62), (3.4, B * 0.5, 1.1), hullm, bevel=0.08); cs.parent = root
    fn = tube("pfunnel", (0.9, 0, 1.1), (0.9, 0, 4.9), 0.24, mat("picket_funnel", "#202225", 0.5, tag=tag), n=18, r2=0.2); fn.parent = root
    # canopy aft: four posts and a curved awning
    for sx in (-6.4, -2.6):
        for sy in (-B * 0.42, B * 0.42): po = tube("post", (sx, sy, 0.9), (sx, sy, 2.1), 0.03, wood, n=6); po.parent = root
    aw = loft("awning", [[V((x, math.cos(math.pi * j / 10) * B * 0.5, 2.1 + math.sin(math.pi * j / 10) * 0.38)) for j in range(11)] for x in (-6.6, -2.4)], [white], closed=False, caps=(False, False)); aw.parent = root
    ens = tube("ensign", (-L / 2 + 0.2, 0, 0.95), (-L / 2 + 0.2, 0, 2.5), 0.02, wood, n=5); ens.parent = root
    stem = tube("stempost", (L / 2 - 0.1, 0, 1.9), (L / 2 - 0.1, 0, 2.6), 0.03, wood, n=5); stem.parent = root
    root.scale = (scale,) * 3
    return root

# ---------- HMS Dreadnought (1906): the first all-big-gun battleship, turbine powered ----------
def dreadnought(name="dread", seed=3, tag="", dress=False):
    """160 m, five twin 12-inch turrets (one forward, a pair on the wings, two aft), two big funnels, tripod foremast behind the fore funnel, flush grey hull"""
    L, B, draft = 160.0, 25.0, 8.1; fb, fm, fs = 9.4, 7.2, 6.8
    rng = random.Random(seed); root = empty(name)
    paint = plated("dread_grey", "#757b82", 0.5, plate=4.2, strake=1.35, rust=0.35, seam=0.12, tag=tag, joint=0.82, tint2=0.95); boot = mat("antifoul", "#8a2e24", 0.8, grime=0.6, tag=tag)
    belt = mat("dread_belt", "#35393d", 0.65, grime=0.7, tag=tag); deckm = mat("dread_deck", "#9b8662", 0.8, grime=0.5, tag=tag)
    sup = plated("dread_sup", "#8a9097", 0.55, plate=2.8, strake=0.95, rust=0.2, seam=0.1, tag=tag, joint=0.82, tint2=0.95); dark = mat("dread_dark", "#2b2f33", 0.5, metal=0.6, tag=tag)
    black = mat("dread_funblack", "#16171a", 0.5, tag=tag); funm = plated("dread_fun", "#9ba0a4", 0.6, plate=3.0, strake=1.0, rust=0.25, seam=0.08, tag=tag, joint=0.86, tint2=0.97)
    h, rings = hull(root, L, B, draft, fb, fm, fs, paint, boot, deckm, belt, tumble=0.5, tag=tag)
    dk = loft(name + "_deck", deck_surface(root, L, B, fm, fb, fs, deckm, inset=0.5), [deckm], closed=True, caps=(True, True), crease=60.0); dk.parent = root
    zd = fm
    # forecastle bulwark + citadel + bridge structure under the tripod
    cit = box(name + "_cit", (L * 0.06, 0, zd + 1.2), (L * 0.20, B * 0.40, 2.4), sup, bevel=0.15); cit.parent = root
    br = box(name + "_bridge", (L * 0.185, 0, zd + 3.4), (9.0, B * 0.42, 2.2), sup, bevel=0.12); br.parent = root
    ct = revolve(name + "_conn", [(zd, 3.0), (zd + 3.2, 2.7)], sup, n=28, axis="z", c=(L * 0.235, 0, 0), close=True); ct.parent = root
    casemates(root, L * 0.35, B * 0.46, zd + 1.2, sup, dark, belt, rng, n=4, x0=-0.18, x1=0.18, sides=(1, -1))
    # turrets: A forward on the centreline, wing turrets P/Q, two aft (X, Y)
    barrel = 13.5
    turret(root, L * 0.34, 0, fb + 0.1, 4.2, paint, dark, nbar=2, yaw=0.0, name="A", barrel_len=barrel)
    turret(root, L * 0.02, B * 0.27, fm + 0.1, 4.2, paint, dark, nbar=2, yaw=deg(40), name="P", barrel_len=barrel)
    turret(root, L * 0.02, -B * 0.27, fm + 0.1, 4.2, paint, dark, nbar=2, yaw=deg(-40), name="Q", barrel_len=barrel)
    turret(root, -L * 0.22, 0, fm + 0.1, 4.2, paint, dark, nbar=2, yaw=math.pi, name="X", barrel_len=barrel)
    turret(root, -L * 0.34, 0, fs + 0.1, 4.2, paint, dark, nbar=2, yaw=math.pi, name="Y", barrel_len=barrel)
    # funnels: fore funnel BEFORE the tripod, aft funnel amidships-aft on its own casing
    funnel(root, L * 0.115, zd + 2.4, 21.0, 4.2, 5.0, funm, black, name="fun0", tag=tag)
    cas = box(name + "_casing", (-L * 0.09, 0, zd + 1.2), (11.0, 11.0, 2.4), sup, bevel=0.15); cas.parent = root      # without it the aft funnel hangs 2 m above the deck
    funnel(root, -L * 0.09, zd + 2.2, 21.0, 4.2, 5.0, funm, black, name="fun1", tag=tag)
    # tripod foremast just behind the fore funnel, pole mainmast aft
    tx = L * 0.155; base = V((tx, 0, zd + 1.0)); top = V((tx - 1.5, 0, zd + 44.0))
    for (py, px) in ((6.5, -3.0), (-6.5, -3.0), (0.0, 5.0)):
        leg = tube("tripod", V((tx + px, py, zd + 0.6)), top, 0.4, sup, n=12, r2=0.16); leg.parent = root
    plat = revolve("spot_top", [(zd + 31.0, 0.0), (zd + 31.0, 2.4), (zd + 32.0, 2.4), (zd + 32.0, 0.0)], sup, n=28, axis="z", c=(tx - 1.2, 0, 0), close=True); plat.parent = root
    mast(root, -L * 0.30, fs + 0.2, 36.0, 0.5, sup, [(-L * 0.30 + 12, 0, fs), (-L * 0.30 - 12, 0, fs), (-L * 0.30 + 5, B * 0.4, fs)], name="main")
    # derrick + boats + ventilators
    for s in (1, -1):
        for k in range(3):
            vx = L * 0.0 + k * 9.0 - 8.0; v = revolve("vent", [(zd, 0.55), (zd + 1.6, 0.5), (zd + 2.1, 0.95)], dark, n=18, axis="z", c=(vx - 14.0, s * B * 0.33, 0), close=False); v.parent = root
    ens = tube("ensignstaff", (-L / 2 + 5.0, 0, fs - 0.3), (-L / 2 + 5.0, 0, fs + 7.0), 0.08, sup, n=6); ens.parent = root
    ja = tube("jackstaff", (L / 2 - 4.0, 0, fb - 0.3), (L / 2 - 4.0, 0, fb + 4.5), 0.06, sup, n=6); ja.parent = root
    for s in (1, -1):
        anc = tube("anchor", (L * 0.43, s * B * 0.24, fb - 1.0), (L * 0.43 + 0.1, s * B * 0.24 + 0.1 * s, fb - 3.8), 0.15, dark, n=8); anc.parent = root
    return root

# ---------- many identical ships: flatten one into a single mesh, then clone it (shared mesh data, one object each) ----------
def flatten(root, name="flat"):
    """join every mesh under root into ONE object (world space of root), delete the empties. returns the object"""
    kids = [o for o in root.children_recursive if o.type == "MESH"]; empties = [o for o in root.children_recursive if o.type == "EMPTY"] + [root]
    for o in bpy.context.view_layer.objects: o.select_set(False)
    bpy.context.view_layer.update()
    for o in kids:
        mw = o.matrix_world.copy(); o.parent = None; o.matrix_world = mw; o.select_set(True)
    bpy.context.view_layer.objects.active = kids[0]; bpy.ops.object.join()
    j = bpy.context.view_layer.objects.active; j.name = name
    for o in empties: bpy.data.objects.remove(o)
    return j

def clone(obj, name, loc=(0, 0, 0), yaw=0.0, scale=1.0):
    c = obj.copy(); c.name = name; c.hide_render = False; bpy.context.scene.collection.objects.link(c); c.location = loc; c.rotation_euler = (0, 0, yaw); c.scale = (scale,) * 3; return c


# ---------- grey patrol boat (owner's reference picture 3: flared bow, pilothouse with windows, rails all round, life rings, searchlight, light mast) ----------
def patrol_boat(scale=1.0, tag="", root_name="patrol"):
    """~18 m grey patrol boat. no radar (period). +x bow, z = 0 waterline"""
    L, B = 18.0, 4.2; root = empty(root_name)
    grey = plated("patrolgrey", "#5f666d", 0.5, plate=1.8, strake=0.7, rust=0.35, seam=0.35, tag=tag); boot = mat("patrol_boot", "#7d2c23", 0.7, grime=0.5, tag=tag)
    deckm = mat("patrol_deck", "#4c5258", 0.85, grime=0.5, tag=tag); dark = mat("patrol_dark", "#2d3136", 0.5, metal=0.5, grime=0.5, tag=tag); white = mat("patrol_white", "#d8d9d6", 0.5, tag=tag)
    glass = mat("patrol_glass", "#101a21", 0.05, glass=True, tag=tag); orange = mat("patrol_ring", "#d4571f", 0.55, tag=tag); rope = mat("patrol_rope", "#1d1c1b", 0.7, tag=tag); brass = mat("patrol_brass", "#b98f45", 0.3, metal=1.0, tag=tag)
    fb, fm, fs = 2.0, 1.25, 1.0
    h, rings = hull(root, L, B, 0.9, fb, fm, fs, grey, boot, deckm, grey, tumble=0.22, name=root_name + "_hull", tag=tag)
    dk = loft(root_name + "_deck", deck_surface(root, L, B, fm, fb, fs, deckm, inset=0.18), [deckm], closed=True, caps=(True, True), crease=60.0); dk.parent = root
    def dz(x): return sheer_z((x + L / 2) / L, fm, fb, fs)
    px = 1.6; zp = dz(px)
    ph = box("pilothouse", (px, 0, zp + 0.8), (3.6, 2.7, 1.6), grey, bevel=0.1); ph.parent = root
    roof = box("ph_roof", (px, 0, zp + 1.66), (3.9, 3.0, 0.1), dark, bevel=0.03); roof.parent = root
    for k in (-1, 0, 1):
        w = box("pwin", (px + 1.81, k * 0.82, zp + 1.0), (0.03, 0.62, 0.55), glass); w.parent = root
        fr = box("pwinfr", (px + 1.805, k * 0.82, zp + 1.0), (0.02, 0.7, 0.63), dark); fr.parent = root
    for s in (1, -1):
        for k in (-0.9, 0.2, 1.1):
            w = box("pwin", (px + k, s * 1.36, zp + 1.0), (0.55, 0.03, 0.5), glass); w.parent = root
            fr = box("pwinfr", (px + k, s * 1.355, zp + 1.0), (0.63, 0.02, 0.58), dark); fr.parent = root
        for k in range(4):
            po = revolve("port", [(0.0, 0.1), (0.03, 0.11), (0.05, 0.09)], dark, n=12, axis="y"); po.location = (-3.4 + k * 1.3, s * (B / 2 * 0.99), 0.55); po.rotation_euler = (0, 0, -math.pi / 2 * s); po.parent = root
    lamp = revolve("searchlight", [(-0.2, 0.0), (-0.2, 0.22), (0.2, 0.26), (0.32, 0.3), (0.34, 0.0)], dark, n=20, axis="x"); lamp.location = (px + 1.3, 0.0, zp + 2.05); lamp.parent = root
    ln = revolve("slens", [(0.33, 0.0), (0.33, 0.26), (0.36, 0.0)], glass, n=20, axis="x"); ln.location = (px + 1.3, 0.0, zp + 2.05); ln.parent = root
    mast = tube("pmast", (px - 1.2, 0, zp + 1.7), (px - 1.2, 0, zp + 5.2), 0.07, dark, n=8, r2=0.04); mast.parent = root
    ya = tube("pyard", (px - 1.2, -0.9, zp + 4.3), (px - 1.2, 0.9, zp + 4.3), 0.03, dark, n=6); ya.parent = root
    # rails: stanchions + two rails along both edges, continuing round the stern
    hb = lambda x: B / 2 * (0.93 if x < 3 else max(0.2, 0.93 - (x - 3) * 0.1)) - 0.18
    xs = [-L / 2 + 0.9 + k * 1.2 for k in range(int((L * 0.78) / 1.2))]
    for s in (1, -1):
        for x in xs:
            st = tube("stanch", (x, s * hb(x), dz(x)), (x, s * hb(x), dz(x) + 0.9), 0.02, dark, n=5); st.parent = root
        for dzz in (0.45, 0.9):
            for a, b2 in zip(xs[:-1], xs[1:]):
                w = tube("rail", V((a, s * hb(a), dz(a) + dzz)), V((b2, s * hb(b2), dz(b2) + dzz)), 0.011, rope, n=4); w.parent = root
    for k in range(4):
        x = -L / 2 + 0.9 + k * 0.0; st = tube("sstanch", (-L / 2 + 0.9, -1.4 + k * 0.93, dz(-L / 2 + 0.9)), (-L / 2 + 0.9, -1.4 + k * 0.93, dz(-L / 2 + 0.9) + 0.9), 0.02, dark, n=5); st.parent = root
    for dzz in (0.45, 0.9):
        w = tube("srail", (-L / 2 + 0.9, -1.4, dz(-L / 2 + 0.9) + dzz), (-L / 2 + 0.9, 1.4, dz(-L / 2 + 0.9) + dzz), 0.011, rope, n=4); w.parent = root
    for (rx, ry) in ((px - 0.4, 1.4), (px + 0.4, -1.4)):
        r = torus_ring("lifering", 0.3, 0.06, orange, (rx, ry, zp + 1.05), rot=(math.pi / 2, 0, 0)); r.parent = root
    for xx in (-5.2, -3.2):                                  # hatch + bollards aft
        hc = box("hatch", (xx, 0, dz(xx) + 0.12), (1.3, 1.1, 0.24), dark, bevel=0.03); hc.parent = root
    for (bx, by) in ((7.2, 0.0), (-8.0, 0.9), (-8.0, -0.9)):
        bo = tube("bollard", (bx, by, dz(bx)), (bx, by, dz(bx) + 0.28), 0.07, dark, n=8); bo.parent = root
    root.scale = (scale, scale, scale); return root

def torus_ring(name, R, r, m, loc, rot=(0, 0, 0), n=28):
    bm = bmesh.new(); vs = []
    for i in range(n):
        a = 2 * math.pi * i / n; ring = []
        for j in range(10):
            b = 2 * math.pi * j / 10; ring.append(bm.verts.new(V(((R + r * math.cos(b)) * math.cos(a), (R + r * math.cos(b)) * math.sin(a), r * math.sin(b)))))
        vs.append(ring)
    for i in range(n):
        for j in range(10): bm.faces.new((vs[i][j], vs[i][(j + 1) % 10], vs[(i + 1) % n][(j + 1) % 10], vs[(i + 1) % n][j]))
    o = finish(name, bm, [m], smooth=True); o.location = loc; o.rotation_euler = rot; return o
