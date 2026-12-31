# Animated Blender shots of the gravel-vs-concrete railroad Short (plan: 02-videos/gravel/PLAN.md). Every frame is a pure function of voice time t.
# World: trains run +x, rail top z = 0, hero (gravel, wooden ties) line y = +2.25 on the LEFT, rival (concrete slab) line y = -2.25. Looks: "storm" (night thunderstorm), "day" (overcast), "dawn".
# usage: python grvshots.py <ABS outdir> <shot> t [t ...]       env PCT SMP (render size % / samples)
import os, sys, math, random, time, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
import bpy
from mathutils import Vector, Matrix
import jetscene as JS, jet as J, kfworld as KW, grvworld as GW, grvtrain as GT, grvpeople as PP, kfvillage as KV, kfgrass as KG
from jet import V, mat, box, tube, lin
JS.PH = os.path.expanduser(os.environ.get("TUN_PH", "~/.cache/tun_ph"))
class C: pass
KV.CARDS = os.path.expanduser("~/.cache/grv_gen/trees")
YH, YR = GW.YH, GW.YR
smooth = lambda v: (lambda t: t * t * (3 - 2 * t))(min(1.0, max(0.0, v)))
def ease(t, a, b): return smooth((t - a) / (b - a))
def lerp(a, b, k): return a + (b - a) * k
def keys(ks, t):
    """ks = [(t, value tuple), ...]; eased blend between neighbours"""
    if t <= ks[0][0]: return ks[0][1]
    for (ta, a), (tb, b) in zip(ks, ks[1:]):
        if t <= tb: k = smooth((t - ta) / (tb - ta)); return tuple(lerp(x, y, k) for x, y in zip(a, b))
    return ks[-1][1]

# ---------------------------------------------------------------- scene set-up: three looks
def storm_sky(strength=1.0, flash=0.0):
    sc = C.sc; w = bpy.data.worlds.new("storm"); sc.world = w; w.use_nodes = True; nt = w.node_tree
    for n in list(nt.nodes):
        if n.type != "OUTPUT_WORLD": nt.nodes.remove(n)
    out = nt.nodes["World Output"]; bg = nt.nodes.new("ShaderNodeBackground"); tc = nt.nodes.new("ShaderNodeTexCoord"); sp = nt.nodes.new("ShaderNodeSeparateXYZ"); ramp = nt.nodes.new("ShaderNodeValToRGB")
    nt.links.new(tc.outputs["Generated"], sp.inputs[0]); nt.links.new(sp.outputs["Z"], ramp.inputs["Fac"]); e = ramp.color_ramp.elements; e[0].position = 0.45; e[0].color = (0.050, 0.062, 0.085, 1); e[1].position = 0.9; e[1].color = (0.010, 0.014, 0.024, 1)
    nt.links.new(ramp.outputs["Color"], bg.inputs["Color"]); bg.inputs["Strength"].default_value = strength; nt.links.new(bg.outputs[0], out.inputs[0]); C.bg = bg
def start(look):
    C.look = look; GW.WET = {"storm": 0.9, "day": 0.0, "dawn": 0.15, "stage": 0.0}[look]
    C.sc = sc = JS.setup(int(os.environ.get("PCT", "35")), int(os.environ.get("SMP", "14")), 1080, 1920); sc.render.use_persistent_data = True; sc.cycles.max_bounces = 8
    sc.view_settings.view_transform = "AgX"; sc.view_settings.look = "AgX - Medium High Contrast"
    if look in ("storm", "stage"):
        sc.view_settings.exposure = float(os.environ.get("EXPO", "0.9")); storm_sky(float(os.environ.get("WS", "0.9")))
        C.moon = JS.sun_light(Vector((0.35, -0.4, 0.85)).normalized(), energy=float(os.environ.get("MOON", "1.2")), angle=0.6, color=(0.55, 0.68, 1.0))
    elif look == "day":
        sc.view_settings.exposure = float(os.environ.get("EXPO", "0.0")); JS.world("overcast_soil_puresky", strength=float(os.environ.get("WS", "1.0")))
        JS.sun_light(Vector((-0.35, 0.3, 0.88)).normalized(), energy=float(os.environ.get("SUN", "1.6")), angle=0.35, color=(1.0, 0.97, 0.92))
    else:
        sc.view_settings.exposure = float(os.environ.get("EXPO", "0.0")); JS.world("kiara_1_dawn", strength=float(os.environ.get("WS", "0.8")))
        C.sun = JS.sun_light(Vector((0.93, 0.2, 0.13)).normalized(), energy=float(os.environ.get("SUN", "4.5")), angle=0.03, color=(1.0, 0.72, 0.46))
    C.cam = JS.camera((0, 0, 3), (10, 0, 3), lens=28); C.cam.data.sensor_fit = "HORIZONTAL"; C.fst = None; C.focus = None; C.camkeys = None; C.camfn = None; C.movers = []; C.trees = []; C.lights = []
    KV.TREE_LIGHT = {"storm": 0.05, "day": 0.55, "dawn": 0.45, "stage": 0.0}[look]; KV.HAZE = 0.12
def fill(loc, tgt, energy, size=3.0, color=(1.0, 0.86, 0.68), name="fill"):
    ld = bpy.data.lights.new(name, "AREA"); ld.energy = energy; ld.size = size; ld.color = color; o = bpy.data.objects.new(name, ld); bpy.context.scene.collection.objects.link(o); o.location = loc
    o.rotation_euler = (V(tgt) - V(loc)).to_track_quat("-Z", "Y").to_euler(); o.visible_camera = False; o.visible_glossy = not name.startswith(("cab", "cool", "spark")); return o
def camkeys(ks, fst=None, focus_k=1.0):
    """ks = [(t, (x,y,z) loc, (x,y,z) target, lens)]"""
    C.fst, C.focus_k = fst, focus_k; C.ck = ks
def camfn(fn, fst=None):
    """camera as a function of time: fn(t) -> (loc, target, lens) (use for tracking cameras: no easing between keys)"""
    C.camfn = fn; C.fst = fst; C.focus_k = 1.0
def cam_pose(t):
    if C.camfn: loc, tgt, lens = C.camfn(t); r = tuple(loc) + tuple(tgt) + (lens,)
    else: a = [(k[0], tuple(k[1]) + tuple(k[2]) + (k[3],)) for k in C.ck]; r = keys(a, t)
    l = V(r[:3]); g = V(r[3:6]); c = C.cam; c.location = l; c.rotation_euler = (g - l).to_track_quat("-Z", "Y").to_euler(); c.data.lens = r[6]
    if C.fst: c.data.dof.use_dof = True; c.data.dof.aperture_fstop = C.fst; c.data.dof.focus_distance = max(0.8, (C.focus(t) if C.focus else (g - l).length * C.focus_k))
    else: c.data.dof.use_dof = False

# ---------------------------------------------------------------- what the camera sees: stones, grass, trees
def cam_samples(times):
    """camera matrices (inverse) and lens at the given times"""
    out = []
    for t in times: cam_pose(t); bpy.context.view_layer.update(); out.append((np.array(C.cam.matrix_world.inverted()), C.cam.data.lens, np.array(C.cam.location)))
    return out
def seen(P, samples, margin=1.15, near=0.0):
    """P (N,3) world points -> (visible in any sample, min distance to any sample camera)"""
    vis = np.zeros(len(P), bool); dmin = np.full(len(P), 1e9); H = np.concatenate([P, np.ones((len(P), 1))], 1)
    for M, lens, loc in samples:
        q = H @ M.T; z = -q[:, 2]; ok = z > 0.05; xn = np.where(ok, q[:, 0] / np.maximum(z, 0.05) * lens / 18.0, 9); yn = np.where(ok, q[:, 1] / np.maximum(z, 0.05) * lens / 32.0, 9)
        vis |= ok & (np.abs(xn) < margin) & (np.abs(yn) < margin); dmin = np.minimum(dmin, np.linalg.norm(P - loc, axis=1))
        if near: vis |= np.linalg.norm(P - loc, axis=1) < near
    return vis, dmin
def stones(x0, x1, samples, seed=11, scale=1.0, ties=None, cap=330000, xskip=None):
    """real stones on the hero ballast and the strip between the lines, thick where the camera is close and sees them"""
    rnd = random.Random(seed); meshes = GW.stone_protos(); C.stone_meshes = meshes; spots = [[] for _ in meshes]; xs = np.arange(x0, x1, 1.0); band = [(YH - 2.9 + 0.5 * k, YH - 2.4 + 0.5 * k) for k in range(11)]
    cells = [(x, x + 1.0, ya, yb) for x in xs for (ya, yb) in band]; P = np.array([[(c[0] + c[1]) / 2, (c[2] + c[3]) / 2, GW.BAL] for c in cells]); vis, dm = seen(P, samples, 1.25, near=6.0); n = 0
    def skip(x, y):
        if xskip and xskip[0] < x < xskip[1] and abs(y - YH) > 2.05: return True
        if ties is None or abs(y - YH) > 1.35: return False
        k = round((x - ties[0]) / GW.TIE_STEP); return abs(x - (ties[0] + k * GW.TIE_STEP)) < 0.15
    for i in np.argsort(dm):
        if not vis[i]: continue
        d = dm[i]; dens, sz = (950.0, (0.013, 0.022)) if d < 4 else (520.0, (0.022, 0.034)) if d < 9 else (240.0, (0.032, 0.05)) if d < 18 else (110.0, (0.05, 0.072)) if d < 36 else (50.0, (0.075, 0.1))
        sp = GW.stone_spots([cells[i]], rnd, len(meshes), per_m2=dens * scale, size=sz, cell=0.5, zfun=GW.hero_surface, skip=skip)
        for k in range(len(meshes)): spots[k] += sp[k]; n += len(sp[k])
        if n > cap: break
    GW.carriers(meshes, spots, "stone"); return n
def grass(samples, max_n=110000, seed=21, step=4.0, far=420.0, xr=(-300.0, 500.0)):
    rnd = random.Random(seed); meshes = KG.protos()
    for m in {m for d in meshes for m in d.materials}:
        for n in m.node_tree.nodes:
            if n.type == "HUE_SAT": n.inputs["Value"].default_value = float(os.environ.get("GV", {"storm": "1.5", "day": "2.4", "dawn": "2.2"}[C.look]))
    spots = [[] for _ in meshes]; xs = np.arange(xr[0], xr[1], step); ys = np.array([v for v in np.arange(-300, 300, step) if (v > 7.6 or v < -5.0)]); X, Y = np.meshgrid(xs + step / 2, ys + step / 2); X, Y = X.ravel(), Y.ravel(); Z = GW.ground(X, Y)
    vis, dm = seen(np.stack([X, Y, Z + 0.5], 1), samples, 1.12, near=14.0); e = 1.5; gx = (GW.ground(X + e, Y) - GW.ground(X - e, Y)) / (2 * e); gy = (GW.ground(X, Y + e) - GW.ground(X, Y - e)) / (2 * e); slope = np.hypot(gx, gy); n = 0
    for i in np.argsort(dm):
        if not vis[i]: continue
        d = dm[i]
        if d > far: break
        dens = 18.0 if d < 25 else 8.0 if d < 50 else 3.0 if d < 100 else 1.4 if d < 180 else 1.1; size = 2.3 if d < 50 else 3.2 if d < 100 else 4.4 if d < 180 else 5.6
        if slope[i] > 0.9: dens *= 0.6
        if -7.4 < Y[i] < -5.0 or 7.6 < Y[i] < 9.0: dens *= 0.5                           # verge of the ditches
        k = dens * step * step; k = int(k) + (1 if rnd.random() < k - int(k) else 0)
        for _ in range(k):
            px, py = X[i] - step / 2 + rnd.uniform(0, step), Y[i] - step / 2 + rnd.uniform(0, step); s_ = size * rnd.uniform(0.75, 1.25)
            spots[rnd.randrange(len(meshes))].append((px, py, float(GW.ground(px, py)) - 0.02, rnd.uniform(0, 6.283), s_, s_, s_ * rnd.uniform(0.8, 1.3))); n += 1
        if n >= max_n: break
    KG.carriers(meshes, spots); return n
def forest(n=700, seed=5, hmin=6.0, hmax=15.0, near=14.0, far=300.0, xr=(-300.0, 500.0), shrubs=60):
    """alpha-cut photo-scanned conifers (and shrubs) standing in clumps on the field and the far slopes; faced to the camera by face_trees()"""
    lib = [c for c in KV.card_library()]; firs = [c for c in lib if c["kind"] in ("fir_tree_01", "pine_tree_01")]; shr = [c for c in lib if c["kind"].startswith("shrub")]; rnd = random.Random(seed); C.trees = []
    tries = 0
    while len(C.trees) < n and tries < n * 30:
        tries += 1; x, y = rnd.uniform(*xr), rnd.uniform(-260, 280)
        if not near < abs(y) < far or KW.fbm(x * 0.02 + 3, y * 0.02, 7) < 0.52: continue
        z = float(GW.ground(x, y)); c = rnd.choice(firs); sc = rnd.uniform(hmin, hmax) * (0.8 if abs(y) < 40 else 1.0) / c["h"]
        o = bpy.data.objects.new("tc", c["mesh"]); bpy.context.scene.collection.objects.link(o); o.location = (x, y, z - 0.3); o.scale = (sc * (1 if rnd.random() < 0.5 else -1), sc, sc); o.visible_shadow = False; o["lit"] = rnd.uniform(0.75, 1.15); C.trees.append(o)
    k = 0; tries = 0
    while k < shrubs and tries < shrubs * 30 and shr:
        tries += 1; x, y = rnd.uniform(*xr), rnd.uniform(-60, 60)
        if not (9.0 < abs(y) < 55) or (y > 0 and 5.0 < y < 9.0): continue
        z = float(GW.ground(x, y)); c = rnd.choice(shr); sc = rnd.uniform(1.0, 2.2) / c["h"]
        o = bpy.data.objects.new("tc", c["mesh"]); bpy.context.scene.collection.objects.link(o); o.location = (x, y, z - 0.05); o.scale = (sc, sc, sc); o.visible_shadow = False; o["lit"] = rnd.uniform(0.8, 1.1); C.trees.append(o); k += 1
def face_trees():
    cam = C.cam.location
    for o in C.trees:
        o.rotation_euler = (0, 0, math.atan2(cam.y - o.location.y, cam.x - o.location.x) - math.pi / 2); d = math.hypot(cam.x - o.location.x, cam.y - o.location.y)
        o.color = (o["lit"] * KV.TREE_LIGHT, min(1.0, 1 - math.exp(-d / 500.0)) * KV.HAZE, 0, 1)

# ---------------------------------------------------------------- the site
def site(x0, x1, times, ties_hero=True, trees=True, grass_n=110000, stone_scale=1.0, tx=(-320.0, 520.0), rival=True, valley=None, xskip=None):
    """terrain, ditches, both lines, catenary, stones, grass and trees for the cameras of this shot"""
    C.x0, C.x1 = x0, x1; GW.VALLEY = valley; GW.terrain(tx[0], tx[1]); GW.ballast_bed(x0, x1); GW.ditch_lining(x0, x1)
    wet = GW.WET; GW.rails(YH, x0, x1, "H", wet)
    if rival: GW.rails(YR, x0, x1, "R", wet)
    _, C.ties = GW.wood_ties(YH, x0, x1) if ties_hero else (None, None)
    if rival: GW.slab(YR, x0, x1)
    GW.catenary(x0, x1, rival=rival)
    sm = cam_samples(times); t0 = time.time(); ns = stones(x0, x1, sm, ties=(C.ties[0], ) if C.ties is not None else None, scale=stone_scale, xskip=xskip)
    ng = grass(sm, max_n=grass_n, xr=(x0 - 120.0, x1 + 150.0)); print("STONES", ns, "GRASS", ng, round(time.time() - t0, 1), "s", flush=True)
    if trees: forest(xr=(x0 - 150.0, x1 + 200.0))
    return sm

# ---------------------------------------------------------------- trains with lights
def rain_fill(): pass
def put_train(cars, x_front, y, z=0.0, rev=False): GT.train_at(cars, x_front, y, z, rev)
def mover(o): C.movers.append(o); return o
def hop_stones(n, xa, xb, seed=2, y0=YH):
    """loose stones that shake and hop between and beside the rails when a train comes: they sit on the ballast (not part of the instanced field)"""
    rnd = random.Random(seed); objs = []
    for i in range(n):
        o = bpy.data.objects.new("hop", rnd.choice(C.stone_meshes)); bpy.context.scene.collection.objects.link(o); s = rnd.uniform(0.022, 0.04)
        o.scale = (s * rnd.uniform(1, 1.4), s, s * rnd.uniform(0.8, 1.1)); x = rnd.uniform(xa, xb); y = y0 + rnd.choice((-1, 1)) * rnd.uniform(0.2, 1.25) if rnd.random() < 0.75 else y0 + rnd.uniform(-0.6, 0.6)
        if rnd.random() < 0.35: y = y0 + rnd.choice((-1, 1)) * rnd.uniform(0.8, 1.9)
        o["b"] = (x, y, GW.BAL + 0.01, rnd.uniform(0, 6.28)); o["ph"] = rnd.uniform(0, 6.28); o["amp"] = rnd.uniform(0.4, 1.0); o.location = o["b"][:3]; objs.append(o)
    return objs
def hop_pose(objs, t, xn_fn, reach=30.0, a0=0.09):
    """amplitude grows as the train nose comes closer (xn = nose x): shake ahead of it, hop under it"""
    xn = xn_fn(t)
    for o in objs:
        bx, by, bz, rz = o["b"]; d = xn - bx
        a = a0 * o["amp"] * math.exp(-max(0.0, d) / reach) if d > -3 else 0.0
        ph = 26.0 * t + o["ph"]; up = abs(math.sin(ph)) ** 1.5; o.location = (bx, by, bz + a * up); o.rotation_euler = (0.9 * a * math.sin(ph * 1.3) * 5, 0.9 * a * math.cos(ph) * 5, rz + a * 6 * math.sin(ph * 0.7))

# ---------------------------------------------------------------- shots
SHOTS = {}
def shot(name, t0, t1, mode, fps, look):
    def deco(f): SHOTS[name] = dict(t0=t0, t1=t1, mode=mode, fps=fps, look=look, build=f); return f
    return deco
def cars_lit(kind, ncoach=3, tag="", glow=1.0): return GT.train(kind, ncoach, tag, True, True, glow)

@shot("S1", 0.00, 1.95, "full", 30, "storm")
def build_S1():
    """rail level between the rails, rain: the dark green train charges at the camera over grey granite that shakes and hops"""
    camkeys([(0.0, (0.0, YH, 0.16), (40.0, YH, 1.1), 28), (1.95, (0.0, YH, 0.16), (40.0, YH, 1.1), 28)], fst=2.2); xn = lambda t: 125.0 - 62.0 * t; C.shutter = 0.35; C.focus = lambda t: max(2.0, xn(t) * 0.97)
    site(-30.0, 130.0, [0.0, 0.5, 1.0, 1.5, 1.95]); cars = cars_lit("green", 3, "", 1.2); [mover(v.root) for v, d in cars]; C.hops = hop_stones(700, 0.0, 70.0); [mover(o) for o in C.hops]
    fill((-3.0, YH + 3.0, 5.0), (8.0, YH, 0.5), 160, 5.0, (0.7, 0.8, 1.0))
    def pose(t): cam_pose(t); put_train(cars, xn(t), YH, rev=True); hop_pose(C.hops, t, xn); face_trees()
    C.pose = pose

@shot("S2", 1.95, 3.50, "full", 30, "day")
def build_S2():
    """day: the camera rises from rail level to a high view over the two lines: loose granite on the left, smooth concrete on the right"""
    camkeys([(1.95, (-8.0, 0.0, 0.8), (40.0, 0.0, 0.3), 26), (3.50, (-5.0, 0.0, 11.0), (32.0, 0.0, -0.5), 28)], fst=None)
    site(-30.0, 120.0, [1.95, 2.35, 2.75, 3.15, 3.5]); C.pose = lambda t: (cam_pose(t), face_trees())

# ---------------------------------------------------------------- driver
def make(name):
    S = SHOTS[name]; C.shot = name; C.fps = S["fps"]; start(S["look"]); S["build"](); C.cam.data.sensor_fit = "HORIZONTAL"; C.sc.camera = C.cam; C.pose(S["t0"]); return S
def keyed(t, dt=None):
    """pose at t with motion blur: movers keyframed at t-dt, t, t+dt (dt = one frame of this shot), shutter 0.5 (0.75 when the shot runs below 30 fps)"""
    dt = dt or 1.0 / C.fps; sc = C.sc; sc.render.use_motion_blur = True; sc.render.motion_blur_shutter = float(os.environ.get("SHUTTER", getattr(C, "shutter", None) or ("0.5" if C.fps >= 30 else "0.75"))); sc.frame_start, sc.frame_end = 0, 2
    for f, tt in enumerate((t - dt, t, t + dt)):
        C.pose(tt); bpy.context.view_layer.update()
        for o in C.movers:
            if o.parent is None: o.keyframe_insert("location", frame=f); o.keyframe_insert("rotation_euler", frame=f)
        C.cam.keyframe_insert("location", frame=f); C.cam.keyframe_insert("rotation_euler", frame=f)
    C.pose(t); sc.frame_set(1)
if __name__ == "__main__":
    out, name = sys.argv[1], sys.argv[2]; S = make(name); os.makedirs(out, exist_ok=True)
    for t in [float(a) for a in sys.argv[3:]] or [S["t0"]]:
        (keyed if S["mode"] == "full" else (lambda tt: C.pose(tt)))(t); bpy.context.view_layer.update(); C.sc.render.filepath = os.path.join(out, f"{name}_{t:07.3f}.png"); bpy.ops.render.render(write_still=True)
