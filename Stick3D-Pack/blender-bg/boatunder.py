# Shot E of the Turbinia Short (Style V1.2): UNDER the boat. The single propeller whips up, bubbles burst off the blades, the cloud swallows it
# and the hull barely moves. Water seen from below (Snell's window, foam patches, volume absorption), sand seabed with moving caustics,
# fast prop = ghost copies of the real blades (what a shutter records), bubbles = one merged mesh rebuilt per frame.
# usage: python boatunder.py <outdir> E <t0> [t1 ...] | <t0> <t1> step     env PCT SMP MB FPS REDO
import sys, os, math, time, random
import numpy as np
import bpy, bmesh
from mathutils import Vector
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import jetscene as JS
import boatshots as BSH
import boatsea as BS, boatships as SH, boatturbinia as TU, boatprops as BP, boat_state as S
from jet import mat, lin, box, tube
C = BSH.C
T_E0, T_E1 = S.CUT["E"]
NB = 4400                                      # bubble pool: enough for the whole shot (the first 2600 keep their old random values)
PROP_R = 0.40
STERN = -16.0
# stern gear: the shafts come out of the hull bottom and slope down aft; the propellers hang UNDER the hull, AHEAD of the rudder
XA, ZA, XB, ZB = -10.0, -0.75, -15.15, -1.42
TILT = -math.atan((ZB - ZA) / (XB - XA))
def zsh(x): return ZA + (x - XA) * (ZB - ZA) / (XB - XA)
def stern_gear(ys, brackets, r):
    """shafts from inside the hull to just ahead of the rudder, each held by V brackets; boat coordinates, move with .location"""
    iron = mat("strut", "#2b2e33", 0.5, metal=0.6, grime=0.6); out = []
    for y in ys:
        out.append(tube("shaft", (XA, y, ZA), (XB, y, ZB), r, BP.steel(), n=20))
        for bx in brackets:
            for s_ in (-1, 1): out.append(tube("bracket", (bx, y * 0.85 + s_ * 0.2, -0.72), (bx, y, zsh(bx)), 0.022, iron, n=8))
    return out

def smooth(a, b, t):
    k = np.clip((np.asarray(t, float) - a) / (b - a), 0.0, 1.0); k = k * k * (3 - 2 * k); return float(k) if k.ndim == 0 else k

def under_surface():
    """the sea fan seen from below: clear glass with foam patches, sun passes (no shadow from the surface)"""
    sea = C.sea; nt = sea.nt; b = nt.nodes["Principled BSDF"]; sea.ob.visible_shadow = False
    fm = sea.foam_socket
    inv = nt.nodes.new("ShaderNodeMath"); inv.operation = "SUBTRACT"; inv.inputs[0].default_value = 1.0; nt.links.new(fm, inv.inputs[1])
    nt.links.new(inv.outputs[0], b.inputs["Transmission Weight"])
    mx = nt.nodes.new("ShaderNodeMix"); mx.data_type = "RGBA"; nt.links.new(fm, mx.inputs[0]); mx.inputs[6].default_value = (0.82, 0.95, 0.97, 1); mx.inputs[7].default_value = lin("#f1f6f7"); nt.links.new(mx.outputs[2], b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = 0.04
    for n in list(nt.nodes):
        if n.type == "MAP_RANGE" and n.inputs["From Min"].default_value == 40: pass

def water_volume(absorb=(0.30, 0.78, 0.88), dens=0.22, scatter=0.010):
    """finite water body (a box, camera inside): an infinite world volume would also darken the sun on its way down"""
    me = bpy.data.meshes.new("waterbox"); X, Y, Z0, Z1 = 90.0, 70.0, -14.0, 0.9
    vs = [(-X, -Y, Z0), (X, -Y, Z0), (X, Y, Z0), (-X, Y, Z0), (-X, -Y, Z1), (X, -Y, Z1), (X, Y, Z1), (-X, Y, Z1)]
    me.from_pydata(vs, [], [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]); o = bpy.data.objects.new("waterbox", me); bpy.context.scene.collection.objects.link(o)
    m = bpy.data.materials.new("watervol"); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); out = nt.nodes.new("ShaderNodeOutputMaterial")
    ab = nt.nodes.new("ShaderNodeVolumeAbsorption"); ab.inputs["Color"].default_value = (*absorb, 1); ab.inputs["Density"].default_value = dens
    sc = nt.nodes.new("ShaderNodeVolumeScatter"); sc.inputs["Color"].default_value = (0.10, 0.45, 0.50, 1); sc.inputs["Density"].default_value = scatter; sc.inputs["Anisotropy"].default_value = 0.55
    ad = nt.nodes.new("ShaderNodeAddShader"); nt.links.new(ab.outputs[0], ad.inputs[0]); nt.links.new(sc.outputs[0], ad.inputs[1]); nt.links.new(ad.outputs[0], out.inputs["Volume"])
    o.data.materials.append(m); o.visible_shadow = True; C.sc.cycles.volume_bounces = 1; C.sc.cycles.volume_step_rate = 1.0; return o

def seabed(z=-7.5):
    me = bpy.data.meshes.new("seabed"); n = 160.0
    me.from_pydata([(-n, -n, 0), (n, -n, 0), (n, n, 0), (-n, n, 0)], [], [(0, 1, 2, 3)]); o = bpy.data.objects.new("seabed", me); bpy.context.scene.collection.objects.link(o); o.location = (0, 0, z)
    m = bpy.data.materials.new("sand"); m.use_nodes = True; nt = m.node_tree; b = nt.nodes["Principled BSDF"]
    tc = nt.nodes.new("ShaderNodeTexCoord"); mp = nt.nodes.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (0.55, 0.55, 0.55); nt.links.new(tc.outputs["Object"], mp.inputs[0])
    wv = nt.nodes.new("ShaderNodeTexWave"); wv.wave_type = "BANDS"; wv.inputs["Scale"].default_value = 1.6; wv.inputs["Distortion"].default_value = 9.0; wv.inputs["Detail"].default_value = 3.0; nt.links.new(mp.outputs[0], wv.inputs["Vector"])
    nz = nt.nodes.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 1.7; nz.inputs["Detail"].default_value = 8; nt.links.new(mp.outputs[0], nz.inputs["Vector"])
    cr = nt.nodes.new("ShaderNodeMix"); cr.data_type = "RGBA"; nt.links.new(nz.outputs["Fac"], cr.inputs[0]); cr.inputs[6].default_value = lin("#8a7b5a"); cr.inputs[7].default_value = lin("#b6a47b"); nt.links.new(cr.outputs[2], b.inputs["Base Color"])
    bp = nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = 0.8; bp.inputs["Distance"].default_value = 0.08; nt.links.new(wv.outputs["Fac"], bp.inputs["Height"]); nt.links.new(bp.outputs["Normal"], b.inputs["Normal"])
    b.inputs["Roughness"].default_value = 0.95; o.data.materials.append(m); return o

def gobo_lamp():
    """spot lamp whose light is a moving net of bright lines (caustics): node tree reads the light-space direction"""
    d = bpy.data.lights.new("caus", "SPOT"); d.energy = 9000.0; d.spot_size = math.radians(80); d.spot_blend = 0.6; d.shadow_soft_size = 0.05; d.use_nodes = True
    nt = d.node_tree; nt.nodes.clear(); out = nt.nodes.new("ShaderNodeOutputLight"); em = nt.nodes.new("ShaderNodeEmission")
    tc = nt.nodes.new("ShaderNodeTexCoord"); sp = nt.nodes.new("ShaderNodeSeparateXYZ"); nt.links.new(tc.outputs["Normal"], sp.inputs[0])
    dx = nt.nodes.new("ShaderNodeMath"); dx.operation = "DIVIDE"; nt.links.new(sp.outputs["X"], dx.inputs[0]); nt.links.new(sp.outputs["Z"], dx.inputs[1])
    dy = nt.nodes.new("ShaderNodeMath"); dy.operation = "DIVIDE"; nt.links.new(sp.outputs["Y"], dy.inputs[0]); nt.links.new(sp.outputs["Z"], dy.inputs[1])
    cm = nt.nodes.new("ShaderNodeCombineXYZ"); nt.links.new(dx.outputs[0], cm.inputs["X"]); nt.links.new(dy.outputs[0], cm.inputs["Y"])
    nz = nt.nodes.new("ShaderNodeTexNoise"); nz.noise_dimensions = "4D"; nz.inputs["Scale"].default_value = 2.2; nt.links.new(cm.outputs[0], nz.inputs["Vector"])
    wv = nt.nodes.new("ShaderNodeVectorMath"); wv.operation = "MULTIPLY_ADD"; nt.links.new(nz.outputs["Color"], wv.inputs[0]); wv.inputs[1].default_value = (0.5, 0.5, 0.5); nt.links.new(cm.outputs[0], wv.inputs[2])
    vo = nt.nodes.new("ShaderNodeTexVoronoi"); vo.voronoi_dimensions = "4D"; vo.feature = "DISTANCE_TO_EDGE"; vo.inputs["Scale"].default_value = 9.0; nt.links.new(wv.outputs[0], vo.inputs["Vector"])
    ln = nt.nodes.new("ShaderNodeMapRange"); ln.interpolation_type = "SMOOTHSTEP"; ln.inputs["From Min"].default_value = 0.16; ln.inputs["From Max"].default_value = 0.0; ln.inputs["To Min"].default_value = 0.12; ln.inputs["To Max"].default_value = 1.0
    nt.links.new(vo.outputs["Distance"], ln.inputs["Value"]); nt.links.new(ln.outputs[0], em.inputs["Strength"]); em.inputs["Color"].default_value = (0.75, 0.95, 1.0, 1); nt.links.new(em.outputs[0], out.inputs[0])
    C.caus_w = [nz.inputs["W"], vo.inputs["W"]]
    o = bpy.data.objects.new("caus", d); bpy.context.scene.collection.objects.link(o); o.location = (-14, 0, 14); o.rotation_euler = (0, 0, 0); return o

def ghosted(src, a, name):
    """copy of a material that is only `a` opaque (transparent otherwise) - used to stack blurred copies of a spinning prop"""
    m = src.copy(); m.name = name; nt = m.node_tree; out = [n for n in nt.nodes if n.type == "OUTPUT_MATERIAL"][0]
    link = [l for l in nt.links if l.to_node == out and l.to_socket.name == "Surface"][0]; frm = link.from_socket; nt.links.remove(link)
    tr = nt.nodes.new("ShaderNodeBsdfTransparent"); mx = nt.nodes.new("ShaderNodeMixShader"); mx.inputs[0].default_value = a
    nt.links.new(tr.outputs[0], mx.inputs[1]); nt.links.new(frm, mx.inputs[2]); nt.links.new(mx.outputs[0], out.inputs["Surface"]); return m

class Prop: pass
def build_prop(N=7):
    root = BP.propeller(R=PROP_R, blades=3, name="prop1"); P = Prop(); P.root = root
    flat = SH.flatten(root, "propflat")       # one mesh: shaft + hub + blades (about the x axis through its origin)
    P.flat = flat; P.copies = []; mats = [s.material for s in flat.material_slots]
    for j in range(N):
        c = flat.copy(); c.data = flat.data.copy(); bpy.context.scene.collection.objects.link(c)
        for k, s in enumerate(c.material_slots): s.material = ghosted(mats[k], 1.0 / (N - j), f"ghost{j}_{k}")
        c.rotation_mode = "XYZ"; P.copies.append(c)
    flat.hide_render = True; P.R = PROP_R; return P

def place_prop(P, pos, theta, span):
    """copies spread over `span` radians centred on theta about the shaft axis (x)"""
    n = len(P.copies)
    for j, c in enumerate(P.copies):
        a = theta + (j / max(n - 1, 1) - 0.5) * span; c.location = pos; c.rotation_euler = (a, TILT, 0); c.hide_render = False

class Bubbles: pass
def build_bubbles():
    B = Bubbles(); bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=2, radius=1.0)
    B.bv = np.array([v.co[:] for v in bm.verts], np.float32); B.bf = [[v.index for v in f.verts] for f in bm.faces]; bm.free(); nv = len(B.bv)
    faces = [[i * nv + k for k in f] for i in range(NB) for f in B.bf]
    me = bpy.data.meshes.new("bubbles"); me.from_pydata(np.zeros((NB * nv, 3)).tolist(), [], faces); me.update(); B.me = me
    B.ob = bpy.data.objects.new("bubbles", me); bpy.context.scene.collection.objects.link(B.ob); B.ob.visible_shadow = False
    for p in me.polygons: p.use_smooth = True
    m = bpy.data.materials.new("bubble"); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); out = nt.nodes.new("ShaderNodeOutputMaterial")
    lw = nt.nodes.new("ShaderNodeLayerWeight"); lw.inputs["Blend"].default_value = 0.3
    em = nt.nodes.new("ShaderNodeEmission"); em.inputs["Color"].default_value = (0.9, 0.98, 1.0, 1); em.inputs["Strength"].default_value = 1.7
    tr = nt.nodes.new("ShaderNodeBsdfTransparent"); ms = nt.nodes.new("ShaderNodeMixShader"); fa = nt.nodes.new("ShaderNodeMath"); fa.operation = "MULTIPLY_ADD"; nt.links.new(lw.outputs["Facing"], fa.inputs[0]); fa.inputs[1].default_value = 0.95; fa.inputs[2].default_value = 0.04; nt.links.new(fa.outputs[0], ms.inputs[0]); nt.links.new(tr.outputs[0], ms.inputs[1]); nt.links.new(em.outputs[0], ms.inputs[2]); nt.links.new(ms.outputs[0], out.inputs[0])
    me.materials.append(m)
    def draws(seed, n): r = np.random.RandomState(seed); return [r.rand(n) for _ in range(7)]
    phi, rad, size, sw, drift, rise, xo = (np.concatenate(p) for p in zip(draws(7, 2600), draws(8, NB - 2600)))
    B.phi = phi * 2 * math.pi; B.rad = 0.55 + 0.6 * rad; B.size = 0.008 + 0.028 * size ** 2.2
    B.sw = sw * 6.28; B.drift = 1.0 + 1.5 * drift; B.rise = 0.35 + 0.8 * rise; B.xo = (xo - 0.5) * 0.35
    return B

def rate(e): return 2200.0 * smooth(1.15, 2.1, e)                       # bubbles per second
GRID = np.linspace(0, 8.0, 4001); CUM = np.cumsum(rate(GRID)) * (GRID[1] - GRID[0])
def birth_time(k): return np.interp(k, CUM, GRID)

_V = 2.4 + (0.35 - 2.4) * smooth(1.2, 3.0, GRID); XG = np.concatenate([[0.0], np.cumsum((_V[1:] + _V[:-1]) * 0.5 * np.diff(GRID))])
def boat_x(e):  # boat creeps forward, slows to almost nothing as the prop lets go (vectorised)
    return np.interp(e, GRID, XG)

def update_bubbles(B, e, px_of, theta_fn):
    k = np.arange(NB); tb = birth_time(k + 0.5); age = e - tb
    alive = (tb < e) & (age < 2.6) & (age >= 0) & (rate(tb) > 0)
    a = np.clip(age, 0, None); phi = B.phi + theta_fn(tb)                      # carried round by the blade that threw them
    bx = px_of(tb)
    r = PROP_R * B.rad * (1 + 0.5 * (1 - np.exp(-a / 0.35)))
    x = bx + B.xo - B.drift * (1 - np.exp(-a / 0.55)) - 0.25 * a
    sw = B.sw + a * 2.2
    y = r * np.cos(phi + a * 3.0) + 0.12 * np.sin(sw) * a; z = zsh(-14.9) + r * np.sin(phi + a * 3.0) + B.rise * a ** 1.4 + 0.08 * np.cos(sw * 1.3) * a
    z = np.minimum(z, -0.03); sz = B.size * (1 + 0.9 * np.clip(a / 1.6, 0, 1)) * alive
    cen = np.stack([x, y, z], -1).astype(np.float32); co = cen[:, None, :] + B.bv[None] * sz[:, None, None].astype(np.float32)
    B.me.vertices.foreach_set("co", co.reshape(-1)); B.me.update()
    return int(alive.sum())

def build():
    T0 = time.time(); BSH.common(sun_az=25.0, wave_h=0.45); sc = C.sc
    sc.cycles.use_adaptive_sampling = True; under_surface(); water_volume(); seabed(); C.gobo = gobo_lamp(); C.seabed = None
    C.T = TU.turbinia(); C.P = build_prop(); C.B = build_bubbles()
    C.gear = stern_gear((0.0,), (-14.4,), 0.055)
    print("BUILD", round(time.time() - T0, 1), "s", flush=True)

def theta_of(e):
    """propeller angle (rad): spins up from 9 rad/s, omega = 9 + 76 e"""
    ee = max(e, 0.0); return 9.0 * ee + 38.0 * ee * ee
def omega_of(e): return 9.0 + 76.0 * max(e, 0.0)

def pose_frame(shot, t):
    e = t - T_E0; bx = float(boat_x(e)); loc, tgt, lens = cam_E(e, bx)
    BSH.C.sea.set_time(e)
    h = float(C.W.height(bx, 0.0, e)) if False else 0.0
    C.T.location = (bx, 0.0, 0.02); C.T.rotation_euler = (0.0, -0.015, 0.0)
    for o in C.gear: o.location.x = bx
    place_prop(C.P, Vector((-14.9 + bx, 0.0, zsh(-14.9))), theta_of(e), min(omega_of(e) / 24.0, 2.1))
    n = update_bubbles(C.B, e, lambda tb: -14.9 + boat_x(tb), lambda tb: np.zeros_like(tb))
    fill_at(loc, tgt); BSH.camera(loc, tgt, lens, 4.5, (Vector(tgt) - Vector(loc)).length)
    surface(e, loc, tgt)
    x0 = bx - C.size / 2; y0 = -C.size / 2
    C.sea.map_node.inputs["Location"].default_value = (-x0 / C.size, -y0 / C.size, 0); C.sea.map_node.inputs["Scale"].default_value = (1 / C.size, 1 / C.size, 1)
    boats = [BS.Boat(lambda tt: boat_x(tt - T_E0), 0.0, max(2.4 - 2.0 * smooth(1.2, 3.0, e), 0.4), 32.0, 2.7, 0.6)]
    BS.put_image(C.im, BS.wake_map(e, boats, x0, y0, C.size, 2048)); C.gobo.location = (bx - 14.0, 0.0, 14.0)
    for w in C.caus_w: w.default_value = e * 0.55

def surface(e, loc, tgt):
    """the sea fan starts a few metres behind the camera, so no sky shows through when looking up"""
    yaw = math.atan2(tgt[1] - loc[1], tgt[0] - loc[0]); BSH.C.sea.update(e, (loc[0] - 6 * math.cos(yaw), loc[1] - 6 * math.sin(yaw), loc[2]), math.degrees(yaw))

def fill_at(loc, tgt):
    """a soft lamp beside the camera so the bronze propellers read against the dark water"""
    o = bpy.data.objects.get("fill")
    if o is None:
        d = bpy.data.lights.new("fill", "AREA"); d.size = 0.9; d.energy = 420.0; d.color = (0.85, 0.97, 1.0); o = bpy.data.objects.new("fill", d); bpy.context.scene.collection.objects.link(o); o.visible_camera = False
    o.location = Vector(loc) + Vector((0.3, -0.4, -0.3)); o.rotation_euler = (Vector(tgt) - o.location).to_track_quat("-Z", "Y").to_euler()

def cam_E(e, bx):
    k = smooth(0.0, 3.55, e)
    loc = (0.95 * bx - 17.2 + 0.15 * k, -2.9 + 0.3 * k, -2.9 + 0.1 * k); tgt = (0.95 * bx - 15.15 + 0.1 * k, 0.0, -1.35)
    return loc, tgt, 41.0 + 2.0 * k

# ---------------- shot G1: the nine propellers click onto the three shafts, one after another ----------------
G1_T0, G1_T1 = 21.67, 23.2
def build_nine():
    T0 = time.time(); BSH.common(sun_az=25.0, wave_h=0.45); sc = C.sc; under_surface(); water_volume(); seabed(); C.gobo = gobo_lamp()
    C.T = TU.turbinia(); root, props = BP.prop_set(nine=True, R=0.23); C.nine = (root, props)
    for o in [o for o in root.children if o.name.startswith("shaft")]: bpy.data.objects.remove(o)
    stern_gear((-0.62, 0.0, 0.62), (-14.38, -12.55), 0.045)
    brass = mat("flash", "#ffd98a", 0.3, emit="#ffc860", estr=3.2)
    C.flash = []
    for k in range(9):
        bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=3, radius=0.12); from jet import finish
        o = finish("flash", bm, [brass], smooth=True); o.hide_render = True; C.flash.append(o)
    print("BUILD", round(time.time() - T0, 1), "s", flush=True)

def pose_G1(shot, t):
    e = t - G1_T0; BSH.C.sea.set_time(e + 3.0); bx = 0.0
    C.T.location = (0.0, 0.0, 0.02); C.T.rotation_euler = (0.0, -0.01, 0.0)
    root, props = C.nine; root.location = (0.0, 0.0, 0.0)
    spin0 = smooth(1.25, 1.53, e)
    for idx, p in enumerate(props):                     # props list is shaft-major: shaft k, position j
        k, j = divmod(idx, 3); order = 3 * j + k           # clicks sweep across the three shafts, then along them
        tc = 0.12 + order * 0.125; a = smooth(tc - 0.16, tc, e)
        x = -14.8 + j * 0.85 - (0.18 if k == 1 else 0.0); z = zsh(x)
        p.location = (x, p.location.y, z - 0.45 * (1 - a) ** 2)      # rises from below and clicks onto its shaft
        p.rotation_euler = (0.9 * (1 - a) + 14.0 * e * spin0 * (1 + 0.1 * k) + 1.0 * k, TILT, 0)
        for c in (p, *p.children_recursive): c.hide_render = e < tc - 0.16
        fl = C.flash[idx]; q = e - tc; fl.hide_render = not (0.0 <= q < 0.16)
        if not fl.hide_render:
            fl.location = (x + 0.05, p.location.y, z); s_ = math.sin(math.pi * q / 0.16) * 1.0; fl.scale = (s_, s_, s_)
    ke = smooth(0.0, 1.53, e)
    loc = (-16.9 + 0.3 * ke, -2.5 + 0.25 * ke, -3.0 + 0.1 * ke); tgt = (-14.05, 0.0, -1.25)
    fill_at(loc, tgt); BSH.camera(loc, tgt, 44.0, 4.0, (Vector(tgt) - Vector(loc)).length)
    surface(e, loc, tgt)
    x0m = -C.size / 2; y0m = -C.size / 2
    C.sea.map_node.inputs["Location"].default_value = (-x0m / C.size, -y0m / C.size, 0); C.sea.map_node.inputs["Scale"].default_value = (1 / C.size, 1 / C.size, 1)
    boats = [BS.Boat(lambda tt: 2.0 * tt, 0.0, 2.0, 32.0, 2.7, 0.5)]
    BS.put_image(C.im, BS.wake_map(e, boats, x0m, y0m, C.size, 2048)); C.gobo.location = (-14.0, 0.0, 14.0)
    for w in C.caus_w: w.default_value = e * 0.55

def main():
    out, shot = sys.argv[1], sys.argv[2]; args = sys.argv[3:]
    if shot == "G1": build_nine(); fn = pose_G1
    else: build(); fn = pose_frame
    import boatrun; boatrun.run(out, shot, args, fn, C.sc, BSH.K)

if __name__ == "__main__": main()
