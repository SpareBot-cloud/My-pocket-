# The hill with the Shinkansen tunnel for the kingfisher Short (style V1.2): terrain, two concrete portals, slab/ballast track,
# catenary, rice paddies, village houses, utility poles, stream. One world, many cameras. Axes (m): train runs +x on the track at y = +TRACK_Y
# (left-hand running), rail top z = 0, paddies about -1.4. The entrance portal is at x = X_IN (west), the exit portal at X_OUT (east),
# the village lies beyond the exit, the stream runs along y ~ -40 .. -60 below it.
import os, sys, math, random, json
import numpy as np
import bpy, bmesh
from mathutils import Vector, Matrix
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import jetscene as JS, jet as J
from jet import mat, lin, tube, loft, finish, V
import jet as _J
def box(name, c, s, m, rot=(0, 0, 0), bevel=0.0):
    """flat-shaded box (smooth shading on big bevelled slabs tilts their normals and renders them black)"""
    o = _J.box(name, c, s, m, rot, bevel)
    for p in o.data.polygons: p.use_smooth = False
    return o

X_IN, X_OUT, TRACK_Y, TGAUGE = -110.0, 110.0, 2.15, 1.435
FLOOR = -8.5          # paddy level: the line runs on viaducts over the valleys
BED = -0.5            # ballast / slab top where the line sits on the ground

def _h(ix, iy, seed):
    n = (ix * 374761393 + iy * 668265263 + seed * 1442695040888963407) & 0xFFFFFFFF; n = (n ^ (n >> 13)) * 1274126177 & 0xFFFFFFFF
    return ((n ^ (n >> 16)) & 0xFFFF) / 65535.0
def vnoise(x, y, seed=1):
    x0, y0 = math.floor(x), math.floor(y); fx, fy = x - x0, y - y0; fx, fy = fx * fx * (3 - 2 * fx), fy * fy * (3 - 2 * fy)
    a, b, c, d = _h(x0, y0, seed), _h(x0 + 1, y0, seed), _h(x0, y0 + 1, seed), _h(x0 + 1, y0 + 1, seed)
    return a + (b - a) * fx + (c - a) * fy + (a - b - c + d) * fx * fy
def fbm(x, y, seed=1, o=4):
    s, a, f = 0.0, 0.5, 1.0
    for i in range(o): s += a * vnoise(x * f, y * f, seed + i); a *= 0.5; f *= 2.03
    return s
smooth = lambda v: (lambda t: t * t * (3 - 2 * t))(min(1.0, max(0.0, v)))

def hill_h(x, y):
    """natural ground height: valley floor with a wooded ridge across the line"""
    ridge = 74.0 * smooth(1 - abs(x) / 205.0) ** 1.15 * (0.78 + 0.5 * smooth(abs(y) / 120.0)) * (0.82 + 0.36 * fbm(x * 0.012, y * 0.012, 5))
    far = 70.0 * smooth((abs(y) - 230.0) / 170.0) * (0.6 + 0.8 * fbm(x * 0.006, y * 0.006, 9))
    base = FLOOR + 0.5 * fbm(x * 0.05, y * 0.05, 2) - 0.2
    return base + ridge + far + 1.6 * (fbm(x * 0.04, y * 0.04, 11) - 0.5) * smooth(ridge / 15.0)

def corridor(x, y):
    """cutting in front of each portal: returns (limit height, weight)"""
    for xp, sgn in ((X_IN, -1), (X_OUT, 1)):
        s = (xp - x) * -sgn                         # distance outside the portal (positive = in the open)
        if s >= 0.0:
            w = 11.5 + 0.9 * max(s, 0.0); e = abs(y) - w
            if e < 6.0: return BED - 0.15 + max(0.0, e) * 0.65 + (0.0 if s >= 0 else 99.0), smooth(1.0 - e / 6.0)
    return 0.0, 0.0
def ground_h(x, y):
    h = hill_h(x, y); lim, wgt = corridor(x, y)
    if wgt > 0 and lim < 90 and h > lim: h = h + (lim - h) * wgt
    return h

def pbr_nodes(nt, folder, scale, rot=0.0, tint=None):
    """returns (colour socket, roughness socket, normal socket) for a Poly Haven texture box-mapped by object coordinates"""
    tc = nt.nodes.new("ShaderNodeTexCoord"); mp = nt.nodes.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (1 / scale,) * 3; mp.inputs["Rotation"].default_value = (0, 0, rot)
    nt.links.new(tc.outputs["Object"], mp.inputs["Vector"])
    def img(fn, cs):
        n = nt.nodes.new("ShaderNodeTexImage"); n.image = bpy.data.images.load(os.path.join(JS.PH, folder, fn), check_existing=True); n.image.colorspace_settings.name = cs
        n.projection = "BOX"; n.projection_blend = 0.25; nt.links.new(mp.outputs["Vector"], n.inputs["Vector"]); return n
    col = img("Diffuse.jpg", "sRGB").outputs["Color"]; r = img("Rough.jpg", "Non-Color").outputs["Color"]
    nm = nt.nodes.new("ShaderNodeNormalMap"); nm.inputs["Strength"].default_value = 1.0; nt.links.new(img("nor_gl.jpg", "Non-Color").outputs["Color"], nm.inputs["Color"])
    if tint:
        mx = nt.nodes.new("ShaderNodeMix"); mx.data_type = "RGBA"; mx.blend_type = "MULTIPLY"; mx.inputs[0].default_value = 1.0; mx.inputs[7].default_value = lin(tint); nt.links.new(col, mx.inputs[6]); col = mx.outputs[2]
    return col, r, nm.outputs["Normal"]

def haze_wrap(m, color=(0.62, 0.72, 0.86, 1.0), dist=2600.0):
    """aerial perspective: fade a material toward a sky colour with camera depth (the world volume renders black on this build)"""
    nt = m.node_tree; out = next(n for n in nt.nodes if n.type == "OUTPUT_MATERIAL"); srf = out.inputs["Surface"].links[0].from_socket
    cd = nt.nodes.new("ShaderNodeCameraData"); mr = nt.nodes.new("ShaderNodeMath"); mr.operation = "DIVIDE"; mr.inputs[1].default_value = dist; nt.links.new(cd.outputs["View Z Depth"], mr.inputs[0])
    ex = nt.nodes.new("ShaderNodeMath"); ex.operation = "MULTIPLY"; ex.inputs[1].default_value = -1.0; nt.links.new(mr.outputs[0], ex.inputs[0])
    ee = nt.nodes.new("ShaderNodeMath"); ee.operation = "EXPONENT"; nt.links.new(ex.outputs[0], ee.inputs[0])
    inv = nt.nodes.new("ShaderNodeMath"); inv.operation = "SUBTRACT"; inv.inputs[0].default_value = 1.0; nt.links.new(ee.outputs[0], inv.inputs[1])
    em = nt.nodes.new("ShaderNodeEmission"); em.inputs["Color"].default_value = color; em.inputs["Strength"].default_value = 1.0
    mx = nt.nodes.new("ShaderNodeMixShader"); nt.links.new(inv.outputs[0], mx.inputs[0]); nt.links.new(srf, mx.inputs[1]); nt.links.new(em.outputs[0], mx.inputs[2]); nt.links.new(mx.outputs[0], out.inputs["Surface"])

def macro(nt, col, scale, lo, hi, seed=0.0):
    """multiply a colour by a slow noise so big textured areas do not read as a repeating tile"""
    tc = nt.nodes.new("ShaderNodeTexCoord"); n = nt.nodes.new("ShaderNodeTexNoise"); n.noise_dimensions = "4D"; n.inputs["Scale"].default_value = scale; n.inputs["Detail"].default_value = 4; n.inputs["W"].default_value = seed
    nt.links.new(tc.outputs["Object"], n.inputs["Vector"])
    mr = nt.nodes.new("ShaderNodeMapRange"); mr.inputs["From Min"].default_value = 0.3; mr.inputs["From Max"].default_value = 0.7; mr.inputs["To Min"].default_value = lo; mr.inputs["To Max"].default_value = hi; nt.links.new(n.outputs["Fac"], mr.inputs["Value"])
    mx = nt.nodes.new("ShaderNodeMix"); mx.data_type = "RGBA"; mx.blend_type = "MULTIPLY"; mx.inputs[0].default_value = 1.0; nt.links.new(col, mx.inputs[6]); nt.links.new(mr.outputs[0], mx.inputs[7]); return mx.outputs[2]

DETILE = False                                                              # kfplate.py turns this on for the re-shot grass scenes only

def terrain(x0=-460, x1=460, y0=-330, y1=330, step=2.5):
    xs = sorted(set([float(v) for v in np.arange(x0, x1 + 1e-6, step)] + [X_IN - 0.01, X_IN, X_OUT - 0.01, X_OUT])); ys = np.arange(y0, y1 + 1e-6, step); nx, ny = len(xs), len(ys)
    Z = np.array([[ground_h(float(x), float(y)) for x in xs] for y in ys], np.float32)
    verts = [(float(xs[i]), float(ys[j]), float(Z[j, i])) for j in range(ny) for i in range(nx)]
    faces = []
    for j in range(ny - 1):
        for i in range(nx - 1):
            xm, ym = 0.5 * (xs[i] + xs[i + 1]), 0.5 * (ys[j] + ys[j + 1])
            if abs(ym) < 7.5 and (abs(xm - X_IN + 0.005) < 0.01 or abs(xm - X_OUT + 0.005) < 0.01): continue     # keep the tunnel mouth open
            faces.append((j * nx + i, j * nx + i + 1, (j + 1) * nx + i + 1, (j + 1) * nx + i))
    me = bpy.data.meshes.new("terrain"); me.from_pydata(verts, [], faces); me.update()
    for p in me.polygons: p.use_smooth = True
    ob = bpy.data.objects.new("terrain", me); bpy.context.scene.collection.objects.link(ob)
    m = bpy.data.materials.new("terrain"); m.use_nodes = True; nt = m.node_tree; b = nt.nodes["Principled BSDF"]
    gc, gr, gn = pbr_nodes(nt, "grass_path_2", 5.0, tint="#6d9444" if DETILE else "#92ad66")      # darker under the 3D grass so gaps read as shade; rc, rr, rn = pbr_nodes(nt, "brown_mud_02", 4.0, tint="#7a7566")
    if DETILE:                                                              # second rotated, larger lookup patched in by noise: no visible 5 m grid
        g2 = pbr_nodes(nt, "grass_path_2", 13.0, rot=0.7, tint="#6d9444")[0]; tc = nt.nodes.new("ShaderNodeTexCoord"); no = nt.nodes.new("ShaderNodeTexNoise"); no.inputs["Scale"].default_value = 0.09; nt.links.new(tc.outputs["Object"], no.inputs["Vector"])
        sh = nt.nodes.new("ShaderNodeMapRange"); sh.inputs["From Min"].default_value = 0.44; sh.inputs["From Max"].default_value = 0.56; nt.links.new(no.outputs["Fac"], sh.inputs["Value"])
        dm = nt.nodes.new("ShaderNodeMix"); dm.data_type = "RGBA"; nt.links.new(sh.outputs[0], dm.inputs[0]); nt.links.new(gc, dm.inputs[6]); nt.links.new(g2, dm.inputs[7]); gc = dm.outputs[2]
    gc = macro(nt, gc, 0.035, 0.72, 1.18, 1.0); gc = macro(nt, gc, 0.2, 0.88, 1.1, 3.0)
    geo = nt.nodes.new("ShaderNodeNewGeometry"); sp = nt.nodes.new("ShaderNodeSeparateXYZ"); nt.links.new(geo.outputs["Normal"], sp.inputs[0])
    mr = nt.nodes.new("ShaderNodeMapRange"); mr.inputs["From Min"].default_value = 0.66; mr.inputs["From Max"].default_value = 0.86; nt.links.new(sp.outputs["Z"], mr.inputs["Value"])   # steep -> bare soil
    if DETILE:                                                              # ragged, lighter earth edge instead of the mesh's saw teeth
        jt = nt.nodes.new("ShaderNodeTexNoise"); jt.inputs["Scale"].default_value = 0.55; jt.inputs["Detail"].default_value = 5; tc2 = nt.nodes.new("ShaderNodeTexCoord"); nt.links.new(tc2.outputs["Object"], jt.inputs["Vector"])
        ad = nt.nodes.new("ShaderNodeMath"); ad.operation = "MULTIPLY_ADD"; ad.inputs[1].default_value = 1.1; ad.inputs[2].default_value = -0.55; nt.links.new(jt.outputs["Fac"], ad.inputs[0])
        su = nt.nodes.new("ShaderNodeMath"); nt.links.new(sp.outputs["Z"], su.inputs[0]); nt.links.new(ad.outputs[0], su.inputs[1]); nt.links.new(su.outputs[0], mr.inputs["Value"]); mr.inputs["From Min"].default_value = 0.5
        rc = pbr_nodes(nt, "brown_mud_02", 4.0, tint="#a39a7e")[0]
    mxc = nt.nodes.new("ShaderNodeMix"); mxc.data_type = "RGBA"; nt.links.new(mr.outputs[0], mxc.inputs[0]); nt.links.new(rc, mxc.inputs[6]); nt.links.new(gc, mxc.inputs[7])
    nt.links.new(mxc.outputs[2], b.inputs["Base Color"]); nt.links.new(gr, b.inputs["Roughness"]); nt.links.new(gn, b.inputs["Normal"]); ob.data.materials.append(m)
    return ob

# ---------------------------------------------------------------- portals, tunnel, track, viaduct, catenary
R_T, Z_C, TUN_FLOOR = 5.0, 2.6, -0.3          # horseshoe tunnel: wall radius, spring height, slab top
_M = {}
def concrete(tint=None, scale=3.2):
    key = ("conc", tint, scale)
    if key not in _M: _M[key] = JS.tex_mat(f"conc{len(_M)}", "concrete_wall_007", scale, tint=tint, box_map=True, rough=None)
    return _M[key]
def gravel():
    if "grav" not in _M: _M["grav"] = JS.tex_mat("ballast", "rocky_gravel", 1.6, tint="#8f8f8c", box_map=True, normal=1.5)
    return _M["grav"]
def steel(color="#7c8186", rough=0.5):
    key = ("steel", color)
    if key not in _M: _M[key] = mat("steel" + color, color, rough, 0.85, grime=0.4)
    return _M[key]

def _quad(bm, a, b, c, d, mi=0):
    try: f = bm.faces.new((bm.verts.new(a), bm.verts.new(b), bm.verts.new(c), bm.verts.new(d))); f.material_index = mi; return f
    except ValueError: return None

def portal(xp, out, name="portal", T=1.8, Wp=15.0, dy=0.2, tun_len=90.0, lights=True):
    """concrete portal face with a horseshoe opening + wing walls + the first stretch of lined tunnel. out = -1 entrance (open side -x), +1 exit (+x)"""
    cm = concrete("#c9cccb"); inner = concrete("#b9b6ae", 2.6); bm = bmesh.new(); ni = int(2 * Wp / dy)
    def arch(y): return Z_C + math.sqrt(max(0.0, R_T * R_T - y * y)) if abs(y) < R_T else None
    xb = xp - out * T
    for i in range(ni):
        y0, y1 = -Wp + i * dy, -Wp + (i + 1) * dy; ym = 0.5 * (y0 + y1); a = arch(ym)
        top0, top1 = ground_h(xb, y0) + 0.55, ground_h(xb, y1) + 0.55; bot = a if a is not None else BED - 0.4
        if min(top0, top1) <= bot: continue
        _quad(bm, (xp, y0, bot), (xp, y1, bot), (xp, y1, top1), (xp, y0, top0))                         # front face
        _quad(bm, (xp, y0, top0), (xp, y1, top1), (xb, y1, top1), (xb, y0, top0))                      # top
        if a is not None: _quad(bm, (xp, y0, a), (xb, y0, a), (xb, y1, a), (xp, y1, a), 1) if False else _quad(bm, (xp, y1, arch(y1) or Z_C), (xb, y1, arch(y1) or Z_C), (xb, y0, arch(y0) or Z_C), (xp, y0, arch(y0) or Z_C), 1)
    for sy in (-1, 1):                                                                                     # reveal walls of the opening
        _quad(bm, (xp, sy * R_T, BED - 0.4), (xb, sy * R_T, BED - 0.4), (xb, sy * R_T, Z_C), (xp, sy * R_T, Z_C), 1)
    # wing walls: wedge from the slab end out along the cutting, height falling to the track bed
    for sy in (-1, 1):
        Lw = 26.0; k = 8
        for q in range(k):
            s0, s1 = Lw * q / k, Lw * (q + 1) / k; h0 = (ground_h(xb, sy * Wp) + 0.55) * (1 - q / k) + (BED + 0.9) * (q / k); h1 = (ground_h(xb, sy * Wp) + 0.55) * (1 - (q + 1) / k) + (BED + 0.9) * ((q + 1) / k)
            xa, xc = xp + out * s0, xp + out * s1
            _quad(bm, (xa, sy * Wp, BED - 0.4), (xc, sy * Wp, BED - 0.4), (xc, sy * Wp, h1), (xa, sy * Wp, h0))
            _quad(bm, (xa, sy * (Wp - 0.5), h0), (xc, sy * (Wp - 0.5), h1), (xc, sy * (Wp - 0.5), BED - 0.4), (xa, sy * (Wp - 0.5), BED - 0.4))
            _quad(bm, (xa, sy * Wp, h0), (xc, sy * Wp, h1), (xc, sy * (Wp - 0.5), h1), (xa, sy * (Wp - 0.5), h0))
    ob = finish(name, bm, [cm, inner], crease=50.0, smooth=False)
    # lined tunnel (inside surface): rings of the horseshoe along -out
    ring = []
    pts = [(-R_T, TUN_FLOOR)] + [(-R_T, Z_C * t / 4) for t in range(1, 5)] + [(-R_T * math.cos(math.pi * t / 24), Z_C + R_T * math.sin(math.pi * t / 24)) for t in range(0, 25)] + [(R_T, Z_C - Z_C * t / 4) for t in range(1, 4)] + [(R_T, TUN_FLOOR)]
    ring = [(y, z) for (y, z) in pts]
    xs = [xb - out * q for q in (0.0, 0.1, 6, 12, 18, 25, 33, 42, 52, 62, 72, tun_len)]
    rings = [[V((x, y, z)) for (y, z) in ring] for x in xs]
    tun = loft(name + "_tube", rings, [inner], closed=False, crease=50.0)
    # slab floor + dark end
    box(name + "_slab", (0.5 * (xb + xb - out * tun_len), 0, TUN_FLOOR - 0.2), (tun_len, 2 * R_T + 0.2, 0.4), concrete("#9d9a93", 2.0))
    em = mat("tunlamp" + name, "#ffd9a0", 1.0, emit="#ffc98a", estr=18.0)
    if lights:
        for sy in (-1, 1):
            xs2 = [xb - out * 6.0, xb - out * tun_len]
            tube(name + "_lamp", (xs2[0], sy * (R_T - 0.25), 5.2), (xs2[1], sy * (R_T - 0.25), 5.2), 0.07, em, n=8)
    return ob

def track_geometry(x0, x1, kind="ballast", name="trk", dz=0.0, ys=(-TRACK_Y, TRACK_Y), bed_w=11.4):
    """tracks at y in ys: rails + (ballast bed with sleepers | concrete slab). x0 < x1. dz lifts everything (yard tracks at ground level use dz ~ -7.9)"""
    L = x1 - x0; cx = 0.5 * (x0 + x1); yc = 0.5 * (min(ys) + max(ys))
    if kind == "ballast":
        box(name + "_bed", (cx, yc, BED + dz - 0.25), (L, bed_w, 0.5), gravel(), bevel=0.15)
    else:
        box(name + "_slab", (cx, yc, BED + dz - 0.12), (L, 11.2, 0.25), concrete("#aaa79f", 2.0))
    rm = steel("#9b9fa4", 0.35); bmr = bmesh.new(); bms = bmesh.new()
    for ty in ys:
        for sg in (-1, 1):
            y = ty + sg * TGAUGE / 2
            bmesh.ops.create_cube(bmr, size=1.0, matrix=Matrix.Translation((cx, y, -0.085 + dz)) @ Matrix.Diagonal((L, 0.075, 0.17, 1)))
            bmesh.ops.create_cube(bmr, size=1.0, matrix=Matrix.Translation((cx, y, -0.15 + dz)) @ Matrix.Diagonal((L, 0.16, 0.06, 1)))
        if kind == "ballast":
            for xx in np.arange(x0 + 0.3, x1, 0.6): bmesh.ops.create_cube(bms, size=1.0, matrix=Matrix.Translation((float(xx), ty, BED + 0.02 + dz)) @ Matrix.Diagonal((0.24, 2.5, 0.2, 1)))
    me = bpy.data.meshes.new(name + "_rails"); bmr.to_mesh(me); bmr.free(); me.materials.append(rm); ro = bpy.data.objects.new(name + "_rails", me); bpy.context.scene.collection.objects.link(ro)
    if kind == "ballast":
        me2 = bpy.data.meshes.new(name + "_sleepers"); bms.to_mesh(me2); bms.free(); me2.materials.append(concrete("#a8a59e", 1.5)); so = bpy.data.objects.new(name + "_sleepers", me2); bpy.context.scene.collection.objects.link(so)

def viaduct(x0, x1, name="via", pier_gap=30.0):
    """concrete box-girder viaduct for the double track with noise barriers and piers down to the paddies. x0 < x1"""
    L = x1 - x0; cx = 0.5 * (x0 + x1); cm = concrete("#bdb9b0", 3.0)
    prof = [(-5.7, BED), (5.7, BED), (5.7, BED - 0.5), (4.2, BED - 2.6), (-4.2, BED - 2.6), (-5.7, BED - 0.5)]
    rings = [[V((x, y, z)) for (y, z) in prof] for x in (x0, x1)]
    loft(name + "_girder", rings, [cm], crease=50.0)
    for sy in (-1, 1):                                                       # parapet / noise barrier
        box(name + "_par", (cx, sy * 5.55, BED + 0.8), (L, 0.3, 1.6), cm)
    xs = np.arange(x0 + pier_gap / 2, x1, pier_gap)
    for x in xs:
        base = min(ground_h(float(x), 0.0), BED - 3.0) - 0.6
        box(name + "_cap", (float(x), 0, BED - 3.0), (2.8, 9.0, 0.7), cm)
        for sy in (-1, 1): box(name + "_pier", (float(x), sy * 2.4, 0.5 * (base + BED - 3.3)), (2.0, 2.2, BED - 3.3 - base), cm, bevel=0.1)

def catenary(x0, x1, name="cat", spacing=50.0, tunnel=False):
    """masts with cantilever arms, messenger + contact wires (contact wire 5.0 m above each rail)"""
    mm = steel("#767b80", 0.6); wm = steel("#3a3d40", 0.5); xs = [float(x) for x in np.arange(x0, x1 + 0.1, spacing)]
    for x in xs:
        for sy in (-1, 1):
            tube(name + "_mast", (x, sy * 6.0, BED), (x, sy * 6.0, 8.0), 0.16, mm, n=6)
            tube(name + "_arm", (x, sy * 6.0, 7.4), (x, sy * 0.4, 7.4), 0.07, mm, n=6)
        for ty in (-TRACK_Y, TRACK_Y): tube(name + "_dr", (x, ty, 5.0), (x, ty, 6.3), 0.03, wm, n=5)
    for ty in (-TRACK_Y, TRACK_Y):
        for a, b in zip(xs[:-1], xs[1:]):
            tube(name + "_cw", (a, ty, 5.0), (b, ty, 5.0), 0.014, wm, n=5)
            mid = 0.5 * (a + b); tube(name + "_mw1", (a, ty, 6.3), (mid, ty, 6.0), 0.012, wm, n=5); tube(name + "_mw2", (mid, ty, 6.0), (b, ty, 6.3), 0.012, wm, n=5)
