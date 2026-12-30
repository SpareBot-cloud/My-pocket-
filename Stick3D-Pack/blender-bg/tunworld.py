# The night rock cutting of the tunnel-signals Short (style V1.2): a double-track line leaves a stone-faced portal, runs straight 40 m, then bends left on a
# 170 m curve through a rock cutting, then straight to a crossover (the junction) with a signal cabin, semaphore signals, a steel gantry and overhead wire.
# Reused from the kingfisher world (kfworld.py): materials, noise, tunnel tube code. Axes (m): rail top z=0, ballast top BED, the line runs out of the portal toward -x
# (portal face at x=0, tunnel inside +x). s = distance along the line from the portal; hero line = left (offset +2.15 along the left normal), rival line = right.
import os, sys, math, random
import numpy as np
import bpy, bmesh
from mathutils import Vector, Matrix
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import jetscene as JS, jet as J, kfworld as KW
from jet import mat, lin, tube, loft, finish, V
from kfworld import smooth, fbm, pbr_nodes, macro, TGAUGE
BED = -0.30                                        # ballast top (the kingfisher line sat lower): sleepers half buried, rails 0.17 above the ballast shoulder
JS.PH = os.path.expanduser(os.environ.get("TUN_PH", "~/.cache/tun_ph"))
S0, RC, A1 = 40.0, 170.0, 0.75                    # straight, curve radius, curve angle (rad)
HERO, RIVAL = 2.15, -2.15                          # lateral offsets (left normal positive)
HALF = 15.0                                        # flat half width of the cutting floor
SS = np.arange(0.0, 520.0 + 1e-6, 2.0)

def cl(s, off=0.0):
    """point (x, y) and heading angle a of the line at distance s from the portal, shifted off to the left"""
    s = np.asarray(s, float); u = np.clip((s - S0) / RC, 0.0, A1); ext = np.maximum(0.0, s - S0 - RC * A1)
    x = np.where(s <= S0, -s, -S0 - RC * np.sin(u) - ext * np.cos(A1)); y = np.where(s <= S0, 0.0 * s, RC * (1 - np.cos(u)) + ext * np.sin(A1)); a = u
    return x + off * (-np.sin(a)), y + off * (-np.cos(a)), a
def P(s, off=0.0, z=0.0):
    x, y, a = cl(s, off); return V((float(x), float(y), z))
_CL = np.stack(cl(SS)[:2], 1)

def nearest(x, y):
    """distance to the centre line and the s of the nearest sample (arrays); beyond the portal (x>0) s = 0 and the distance is across the line"""
    pts = np.stack([np.ravel(x), np.ravel(y)], 1); out_d = np.empty(len(pts)); out_s = np.empty(len(pts))
    for i in range(0, len(pts), 4000):
        c = pts[i:i + 4000]; d = np.linalg.norm(c[:, None, :] - _CL[None], axis=2); j = d.argmin(1); out_d[i:i + 4000] = d[np.arange(len(c)), j]; out_s[i:i + 4000] = SS[j]
    return out_d.reshape(np.shape(x)), out_s.reshape(np.shape(x))
def ground(x, y):
    x = np.asarray(x, float); y = np.asarray(y, float); d, s = nearest(x, y); behind = x > 0.0; d = np.where(behind, np.abs(y), d)
    noise = np.vectorize(lambda a, b: fbm(a * 0.07, b * 0.07, 3))(x, y) - 0.5; nz2 = np.vectorize(lambda a, b: fbm(a * 0.3, b * 0.3, 7))(x, y) - 0.5
    Hn = 13.0 * (1 - np.vectorize(smooth)(s / 330.0)) + 1.0
    nat = np.where(behind, BED + 10.6 + 0.62 * x + 0.25 * np.maximum(0, np.abs(y) - 9.5), BED + Hn + 0.30 * np.maximum(0, d - HALF) + 9.0 * noise * np.minimum(1, d / 30))
    cut = BED + 1.15 * np.maximum(0, d - HALF) + 1.3 * nz2 * np.minimum(1, np.maximum(0, d - HALF) / 3.0)
    trench = (~behind) | ((x < 26.0) & (np.abs(y) > 9.5))
    return np.where(trench, np.minimum(nat, cut), nat)

# ---------------------------------------------------------------- materials
def moss(x, y):
    """patchy green cover on the cutting walls (same field drives the moss tint of the rock and the grass tufts)"""
    return np.vectorize(lambda a, b: fbm(a * 0.05 + 7.0, b * 0.05 - 3.0, 3))(x, y)
def pbr(name, folder, scale, tint=None, rough=1.0, nstr=1.0, wet=0.0, rot=0.0):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; b = nt.nodes["Principled BSDF"]
    c, r, n = pbr_nodes(nt, folder, scale, rot=rot, tint=tint)
    if rough != 1.0 or wet:
        mm = nt.nodes.new("ShaderNodeMath"); mm.operation = "MULTIPLY"; mm.inputs[1].default_value = rough; nt.links.new(r, mm.inputs[0]); r = mm.outputs[0]
        if wet: mx = nt.nodes.new("ShaderNodeMath"); mx.operation = "MINIMUM"; mx.inputs[1].default_value = 0.5 - 0.35 * wet; nt.links.new(r, mx.inputs[0]); r = mx.outputs[0]
    nt.links.new(c, b.inputs["Base Color"]); nt.links.new(r, b.inputs["Roughness"]); nt.links.new(n, b.inputs["Normal"]); return m

def desat(m, sat=0.4, val=1.0):
    """the scanned gravel is reddish-brown: pull it toward grey so the ground reads as railway ballast"""
    nt = m.node_tree; b = nt.nodes["Principled BSDF"]; l = b.inputs["Base Color"].links[0]; hs = nt.nodes.new("ShaderNodeHueSaturation"); hs.inputs["Saturation"].default_value = sat; hs.inputs["Value"].default_value = val
    nt.links.new(l.from_socket, hs.inputs["Color"]); nt.links.new(hs.outputs["Color"], b.inputs["Base Color"]); return m
def _cap(ob):
    """the hill over the tunnel: a roof of ground above the hole in the terrain (heights follow the hill, stepped up from the portal top)"""
    xs = np.arange(3.0, 93.0, 3.0); ys = np.linspace(-5.8, 5.8, 5); X, Y = np.meshgrid(xs, ys); Zn = ground(X, Y); Z = np.minimum(Zn, 9.6 + 0.9 * (X - 3.0)); nx = len(xs)
    f = [(j * nx + i, j * nx + i + 1, (j + 1) * nx + i + 1, (j + 1) * nx + i) for j in range(len(ys) - 1) for i in range(nx - 1)]
    me = bpy.data.meshes.new("tuncap"); me.from_pydata(np.stack([X.ravel(), Y.ravel(), Z.ravel()], 1).tolist(), [], f); me.update(); o = bpy.data.objects.new("tuncap", me); bpy.context.scene.collection.objects.link(o); o.parent = ob; o.matrix_parent_inverse = Matrix.Identity(4); _CAP.append(o)
_CAP = []
def terrain(x0=-440, x1=150, y0=-140, y1=300, step=2.0):
    xs = np.arange(x0, x1 + 1e-6, step); ys = np.arange(y0, y1 + 1e-6, step); X, Y = np.meshgrid(xs, ys); Z = ground(X, Y)
    nx, ny = len(xs), len(ys); verts = np.stack([X.ravel(), Y.ravel(), Z.ravel()], 1)
    f = np.array([(j * nx + i, j * nx + i + 1, (j + 1) * nx + i + 1, (j + 1) * nx + i) for j in range(ny - 1) for i in range(nx - 1)])
    cx = X.ravel()[f].mean(1); cy = Y.ravel()[f].mean(1); f = f[~((np.abs(cy) < 5.8) & (cx > 0.2) & (cx < 92.0))]                 # the tunnel's footprint is a hole in the hill, otherwise the slope plugs the arch
    me = bpy.data.meshes.new("terrain"); me.from_pydata(verts.tolist(), [], f.tolist()); me.update()
    ma = me.attributes.new("moss", "FLOAT", "POINT"); ma.data.foreach_set("value", moss(X, Y).ravel().astype(np.float32))
    for p in me.polygons: p.use_smooth = True
    ob = bpy.data.objects.new("terrain", me); bpy.context.scene.collection.objects.link(ob); _cap(ob)
    m = bpy.data.materials.new("terrain"); m.use_nodes = True; nt = m.node_tree; b = nt.nodes["Principled BSDF"]
    rc, rr, rn = pbr_nodes(nt, "rock_face_03", 5.5, tint="#8c8a86"); gc, gr, gn = pbr_nodes(nt, "forrest_ground_01", 4.0, tint="#6f6a58")
    rc = macro(nt, rc, 0.06, 0.6, 1.2, 1.0); gc = macro(nt, gc, 0.08, 0.6, 1.2, 4.0)
    at = nt.nodes.new("ShaderNodeAttribute"); at.attribute_name = "moss"; mrm = nt.nodes.new("ShaderNodeMapRange"); mrm.inputs["From Min"].default_value = 0.47; mrm.inputs["From Max"].default_value = 0.58; nt.links.new(at.outputs["Fac"], mrm.inputs["Value"])
    gm = nt.nodes.new("ShaderNodeMix"); gm.data_type = "RGBA"; gm.inputs[7].default_value = lin("#3f5a24"); nt.links.new(mrm.outputs[0], gm.inputs[0]); nt.links.new(rc, gm.inputs[6]); rc = gm.outputs[2]      # mossy green patches on the rock
    geo = nt.nodes.new("ShaderNodeNewGeometry"); sp = nt.nodes.new("ShaderNodeSeparateXYZ"); nt.links.new(geo.outputs["Normal"], sp.inputs[0])
    mr = nt.nodes.new("ShaderNodeMapRange"); mr.inputs["From Min"].default_value = 0.70; mr.inputs["From Max"].default_value = 0.90; nt.links.new(sp.outputs["Z"], mr.inputs["Value"])   # flat -> forest floor, steep -> rock
    for src, dst in ((rc, "c"), (gc, "c")): pass
    mxc = nt.nodes.new("ShaderNodeMix"); mxc.data_type = "RGBA"; nt.links.new(mr.outputs[0], mxc.inputs[0]); nt.links.new(rc, mxc.inputs[6]); nt.links.new(gc, mxc.inputs[7])
    mxr = nt.nodes.new("ShaderNodeMix"); mxr.data_type = "FLOAT"; nt.links.new(mr.outputs[0], mxr.inputs[0]); nt.links.new(rr, mxr.inputs[2]); nt.links.new(gr, mxr.inputs[3])
    mxn = nt.nodes.new("ShaderNodeMix"); mxn.data_type = "VECTOR"; nt.links.new(mr.outputs[0], mxn.inputs[0]); nt.links.new(rn, mxn.inputs[4]); nt.links.new(gn, mxn.inputs[5])
    nt.links.new(mxc.outputs[2], b.inputs["Base Color"]); nt.links.new(mxr.outputs[0], b.inputs["Roughness"]); nt.links.new(mxn.outputs[1], b.inputs["Normal"]); ob.data.materials.append(m)
    for o in _CAP: o.data.materials.append(m)
    return ob

# ---------------------------------------------------------------- track
def rails_mesh(name, path, m, step=1.0):
    """one rail swept along path = [(s, offset)] as a T/I profile"""
    prof = [(-0.035, 0.0), (0.035, 0.0), (0.035, -0.04), (0.012, -0.05), (0.012, -0.135), (0.075, -0.15), (0.075, -0.17), (-0.075, -0.17), (-0.075, -0.15), (-0.012, -0.135), (-0.012, -0.05), (-0.035, -0.04)]
    rings = []
    for s, off in path:
        x, y, a = cl(s, off); nx_, ny_ = -math.sin(a), -math.cos(a); rings.append([V((float(x) + nx_ * u, float(y) + ny_ * u, z)) for (u, z) in prof])
    return loft(name, rings, [m], closed=True, caps=(True, True), crease=30.0)
def track(off_fn, s0, s1, name, bed=True, sleepers=True, step=1.0):
    """a line whose lateral offset is off_fn(s). returns nothing; rails, sleepers + clips as one mesh each"""
    ss = np.arange(s0, s1 + 1e-6, step); rm = mat("rail" + name, "#8a8d92", 0.28, 0.9, grime=0.3)
    rails_mesh(name + "_rl", [(s, off_fn(s) + TGAUGE / 2) for s in ss], rm); rails_mesh(name + "_rr", [(s, off_fn(s) - TGAUGE / 2) for s in ss], rm)
    if sleepers:
        bms, bmc = bmesh.new(), bmesh.new()
        for s in np.arange(s0 + 0.3, s1, 0.6):
            o = off_fn(s); x, y, a = cl(s, o); x, y = float(x), float(y); R = Matrix.Translation((x, y, -0.27)) @ Matrix.Rotation(a, 4, "Z")
            bmesh.ops.create_cube(bms, size=1.0, matrix=R @ Matrix.Diagonal((0.26, 2.6, 0.2, 1)))
            for sy in (-1, 1):
                for dx in (-0.045, 0.045): bmesh.ops.create_cube(bmc, size=1.0, matrix=Matrix.Translation((x, y, 0.0)) @ Matrix.Rotation(a, 4, "Z") @ Matrix.Translation((dx, sy * 0.78, -0.13)) @ Matrix.Diagonal((0.05, 0.06, 0.08, 1)))
        for nm, bm_, mm in ((name + "_slp", bms, KW.concrete("#b7b3aa", 1.4)), (name + "_clip", bmc, mat("clip", "#6a3a22", 0.5, 0.6))):
            me = bpy.data.meshes.new(nm); bm_.to_mesh(me); bm_.free(); me.materials.append(mm); bpy.context.scene.collection.objects.link(bpy.data.objects.new(nm, me))
def ballast_bed(s0, s1, half=5.9, name="bed", step=2.0):
    ss = np.arange(s0, s1 + 1e-6, step); m = desat(pbr("ballast", "rocky_gravel", 0.42, tint="#8a97aa", rough=1.0, nstr=1.8), 0.45)
    prof = [(-half - 0.9, BED - 0.8), (-half, BED - 0.02), (-half + 0.6, BED + 0.04), (half - 0.6, BED + 0.04), (half, BED - 0.02), (half + 0.9, BED - 0.8)]
    rings = []
    for s in ss:
        x, y, a = cl(s, 0.0); nx_, ny_ = -math.sin(a), -math.cos(a); rings.append([V((float(x) + nx_ * u, float(y) + ny_ * u, z)) for (u, z) in prof])
    return loft(name, rings, [m], closed=False, crease=60.0)
def floor_strip(s0, s1, half=HALF - 0.1, name="floor", step=2.0, z=BED + 0.02):
    """the flat gravel floor of the cutting beside the ballast"""
    ss = np.arange(s0, s1 + 1e-6, step); m = desat(pbr("floorgrav", "rocky_gravel", 0.8, tint="#8c97a8", rough=0.95, nstr=2.0), 0.35)
    rings = []
    for s in ss:
        x, y, a = cl(s, 0.0); nx_, ny_ = -math.sin(a), -math.cos(a); rings.append([V((float(x) + nx_ * u, float(y) + ny_ * u, z)) for u in (-half, half)])
    return loft(name, rings, [m], closed=False, crease=60.0)

# ---------------------------------------------------------------- portal (stone face, horseshoe opening, brick lined tunnel)
R_T, Z_C, TUN_FLOOR = 5.0, 2.6, -0.3
def _black():
    m = bpy.data.materials.new("tunblack"); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); out = nt.nodes.new("ShaderNodeOutputMaterial"); em = nt.nodes.new("ShaderNodeEmission"); em.inputs["Strength"].default_value = 0.0; nt.links.new(em.outputs[0], out.inputs[0]); return m
def portal(width=9.5, top=9.4, tun_len=90.0):
    stone = pbr("portalstone", "large_sandstone_blocks", 3.0, tint="#b9b2a2", rough=0.95); brick = pbr("tunbrick", "large_red_bricks", 2.4, tint="#6a463c", rough=0.9, wet=0.3)
    dy = 0.04; bm = bmesh.new()
    def arch(y): return Z_C + math.sqrt(max(0.0, R_T * R_T - y * y)) if abs(y) < R_T else None
    for i in range(int(2 * width / dy)):
        y0 = -width + i * dy; y1 = y0 + dy; a = arch(0.5 * (y0 + y1)); bot = a if a is not None else BED - 0.4
        KW._quad(bm, (0, y0, bot), (0, y1, bot), (0, y1, top), (0, y0, top)); KW._quad(bm, (0, y0, top), (0, y1, top), (3.0, y1, top), (3.0, y0, top))
        if a is not None: KW._quad(bm, (0, y1, arch(y1) or Z_C), (3.0, y1, arch(y1) or Z_C), (3.0, y0, arch(y0) or Z_C), (0, y0, arch(y0) or Z_C), 1)
    for sy in (-1, 1): KW._quad(bm, (0, sy * R_T, BED - 0.4), (3.0, sy * R_T, BED - 0.4), (3.0, sy * R_T, Z_C), (0, sy * R_T, Z_C), 1)
    ob = finish("portal", bm, [stone, brick], crease=50.0, smooth=False)
    for k, (h, w, d) in enumerate(((0.35, 2 * width + 0.8, 0.55), (0.35, 2 * width - 0.6, 0.45))):          # stepped stone coping
        J.box("coping", (-d / 2 + 0.05, 0, top + 0.18 + k * 0.34), (d, w, h), stone, bevel=0.03)
    pts = [(-R_T, TUN_FLOOR)] + [(-R_T, Z_C * t / 4) for t in range(1, 5)] + [(-R_T * math.cos(math.pi * t / 24), Z_C + R_T * math.sin(math.pi * t / 24)) for t in range(0, 25)] + [(R_T, Z_C - Z_C * t / 4) for t in range(1, 4)] + [(R_T, TUN_FLOOR)]
    xs = [0.0, 0.1, 6, 14, 24, 36, 50, 64, tun_len]; rings = [[V((x, y, z)) for (y, z) in pts] for x in xs]; loft("tun_tube", rings, [brick], closed=False, crease=50.0)
    J.box("tundark", (3.4, 0, 3.0), (0.3, 12.0, 11.0), _black())                             # the tunnel is black beyond the stone face
    J.box("tun_slab", (tun_len / 2, 0, TUN_FLOOR - 0.2), (tun_len, 2 * R_T + 0.2, 0.4), KW.concrete("#8f8c86", 2.0))
    ballast_in = pbr("ballastin", "rocky_gravel", 1.4, tint="#7d8998"); J.box("tun_bed", (tun_len / 2, 0, BED - 0.15), (tun_len, 6.0, 0.3), ballast_in)
    return ob
def gantry(s, name="gantry"):
    """steel lattice portal frame over both lines (as in the photo): two posts and a truss beam, the wires hang from it"""
    steel = KW.steel("#6d7378", 0.55); x, y, a = cl(s, 0.0); x, y = float(x), float(y); R = Matrix.Translation((x, y, 0)) @ Matrix.Rotation(a, 4, "Z"); parts = []
    for sy in (-1, 1):
        for dx in (-0.25, 0.25): parts.append(tube(name + "_post", V((dx, sy * 7.2, BED)), V((dx, sy * 7.2, 8.4)), 0.07, steel, n=6))
        parts.append(tube(name + "_postx", V((-0.25, sy * 7.2, BED)), V((0.25, sy * 7.2, 4.2)), 0.03, steel, n=5)); parts.append(tube(name + "_postx", V((0.25, sy * 7.2, 4.2)), V((-0.25, sy * 7.2, 8.4)), 0.03, steel, n=5))
    for zz in (8.0, 8.8): parts.append(tube(name + "_chord", V((0, -7.3, zz)), V((0, 7.3, zz)), 0.06, steel, n=6))
    for k in range(-14, 14): parts.append(tube(name + "_web", V((0, k * 0.52, 8.0 if k % 2 == 0 else 8.8)), V((0, (k + 1) * 0.52, 8.8 if k % 2 == 0 else 8.0)), 0.025, steel, n=4))
    for p in parts: p.matrix_world = R @ p.matrix_world
def catenary(s0, s1, spacing=48.0):
    steel = KW.steel("#6d7378", 0.55); wire = KW.steel("#2d3033", 0.5)
    for s in np.arange(s0 + spacing, s1, spacing):
        for sg, off in ((1, 6.6), (-1, -6.6)):
            a = P(s, off); b = P(s, off * 0.62); tube("mast", V((a.x, a.y, BED)), V((a.x, a.y, 7.9)), 0.15, steel, n=6); tube("arm", V((a.x, a.y, 7.3)), V((b.x, b.y, 7.3)), 0.06, steel, n=6)
    for off in (HERO, RIVAL):
        prev = None
        q = P(s0 + 8, off, 5.0); tube("anchor", q, V((q.x, q.y, 8.0)), 0.025, wire, n=4)             # the wires end on the portal gantry (bottom chord at 8 m), not in mid-air
        for s in np.arange(s0 + 8, s1, 6.0):
            p = P(s, off, 5.0)
            if prev is not None: tube("cw", prev, p, 0.014, wire, n=4)
            if prev is not None: tube("mw", V((prev.x, prev.y, 6.35)), V((p.x, p.y, 6.35)), 0.011, wire, n=4)
            if int(s) % 48 < 6: tube("dr", p, V((p.x, p.y, 6.35)), 0.025, wire, n=4)
            prev = p
