# Stage of the bucket-of-sand Short: looks, the train on the line, people cards, and the two-step renderer.
#   plate  the place without train and people, once, in high quality (camera stands still)
#   live   only what moves, on a clear background, with the near track as shadow catcher: true shadows, 30 true pictures a second; laid over the plate in linear light
# Every frame is a pure function of voice time t. Output per frame: <shot>_<t>.png (picture) + .npz (distance), <shot>.json (camera, steam places) for tools/snd_post.py.
import os, sys, math, json, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
import bpy, cv2
from mathutils import Vector, Matrix
import jetscene as JS, jet as J, grvworld as GW, blsworld as BW, blsveg as VG, blscore as BC, blsplate as BP, dolkit as K, sndworld as SW, sndloco as SL
from jet import V, mat, box, tube, lin
from blscore import C, camfn, camkeys, keys, ease, lerp, smooth, on, emitter, LOOKS
GEN = os.path.expanduser("~/.cache/snd"); K.COMP = ("src/indexSnd.ts", "SandCards", "sand/cards.json"); K.GEN = GEN; K.CARDDIR = GEN + "/cards2"; K.CSCALE = 1.0; os.makedirs(K.CARDDIR, exist_ok=True); MIST = BC.MIST
LOOKS["wet"] = dict(wet=0.7, hdr="overcast_soil_puresky", ws=0.80, sun=2.0, dir=(0.30, -0.66, 0.69), ang=0.22, col=(1.0, 0.95, 0.85), exp=0.30, lit=0.62, sat=1.0)
LOOKS["top"] = dict(wet=0.15, hdr="kloofendal_48d_partly_cloudy_puresky", ws=0.75, sun=4.0, dir=(-0.50, -0.66, 0.50), ang=0.02, col=(1.0, 0.88, 0.70), exp=0.0, lit=0.95, sat=1.05)
LOOKS["morn"] = dict(wet=0.0, hdr="kloofendal_48d_partly_cloudy_puresky", ws=0.8, sun=4.0, dir=(-0.45, -0.60, 0.60), ang=0.02, col=(1.0, 0.92, 0.80), exp=0.38, lit=1.0, sat=1.05)
SHOTS = {}
def shot(name, t0, t1):
    def deco(fn): SHOTS[name] = (fn, t0, t1); return fn
    return deco
def start(look, cscale=1.0, **kw):
    K._PROTO.clear(); BC.start(look, **kw); SW.install(); K.sc = C.sc; K.cam = C.cam; K.PEOPLE.clear(); K.CSCALE = cscale; K.R.seed(7); C.live = set(); C.post = []; C.near = None; C.meta = {}; C.mode = None; C.cam.data.clip_start = 0.02
class live:
    """with live(): whatever is made inside moves (train, people, props); all the rest is the place"""
    def __enter__(s): s.b = set(bpy.data.objects)
    def __exit__(s, *a): bpy.context.view_layer.update(); C.live |= {o.name for o in bpy.data.objects if o not in s.b}
def hold(cars, but=()):
    """a train that stands still belongs to the place (drawn once, in high quality); call after the live block. but = names of empties whose children still move"""
    roots = {v.root for v, d in cars}
    def up(o):
        while o:
            if o.name.split(".")[0] in but: return False
            if o in roots: return True
            o = o.parent
        return False
    C.live -= {o.name for o in bpy.data.objects if up(o)}
# ---------------------------------------------------------------- the place
def world(times, s0, s1, *, trees=1.0, grass=True, stones=True, leaves=1.0, poles=False, curve=False, clear=11.5, dens=2, far=1500.0, gfar=420.0, mid=None, stone_scale=1.0, drop=None, keep=None, lfar=150.0, lrail=1.0, lbed=1.0, lkeep=None, lsize=0.060, under=True):
    S = BC.cam_samples(times); C.S = S; loc = np.mean([q[2] for q in S], 0) if mid is None else BW.P(mid); BW.terrain(s0, s1, loc[0], loc[1]); SW.track(s0, s1, wet=C.L["wet"])
    if curve: SW.retaining_wall()
    if poles: BW.poles(s0, s1, d=7.4)
    if trees: VG.SAT = C.L["sat"]; VG.woods(S, density=trees, clear=clear, far=far, lit=C.L["lit"], keep=keep, drop=drop)
    if trees and under: VG.undergrowth(S, lit=C.L["lit"], keep=keep)
    if grass: VG.grass(S, keep=keep, dens=dens, far=gfar); VG.boulders(S)
    if stones: VG.stones(S, scale=stone_scale)
    if leaves: SW.leaves(S, dens=leaves, far=lfar, rail=lrail, bed=lbed, keep=lkeep, size=lsize)
    return S
NEAR = ("near", "bed", "rail_", "ties", "chairs", "rwall", "cope", "catch")          # the part of the place that takes the shadow (loose stones, leaves and grass stay in the plate: the shadow on the bed below them is laid over them)
# ---------------------------------------------------------------- train on the line
def train(s, slip=None, ncar=6, *, steam=True, lights=True, power=1.0, tag=""):
    """s(t) = arc length of the engine's origin (sliding back = falling); slip(t) = metres of tread the drivers have turned (default: rolling with s)"""
    cars = SL.train(ncar, tag); e = cars[0][0]
    if lights: [SL.coach_lights(v) for v, d in cars[2:4]]
    def go(t):
        q = s(t)
        for v, d in cars: BW.place(v.root, q - d, SW.MAIN)
        for v, d in cars[1:]: SL.drive(v, q - d)
        SL.drive(e, slip(t) if slip else q); w = e.wheels[:2]; [setattr(a, "rotation_euler", (0, q / r, 0)) for a, r, _ in w]
    on(go); C.engine = e; C.cars = cars
    if steam: emitter("stack" + tag, lambda t: pt(e, s(t), (e.chx, 0, e.zm)), kind="jet", col=(0.95, 0.96, 0.98), power=power, speed=lambda t: 1.0, dr=SL.DR, dist=slip or s, r=0.20)
    return cars
def frame_at(s, off=None):
    X, Y, Z, a, g = BW._pts(np.array([s]), off or SW.MAIN); return Matrix.Translation((float(X[0]), float(Y[0]), float(Z[0]))) @ Matrix.Rotation(float(a[0]), 4, "Z") @ Matrix.Rotation(-math.atan(float(g[0])), 4, "Y")
def pt(e, s, p): return frame_at(s) @ V(p)
def cam_at(s, loc, tgt): M = frame_at(s); return M @ V(loc), M @ V(tgt)
# ---------------------------------------------------------------- people: posed cards (dolkit.Person), standing in the world or on the engine
def person(who, h=1.72, glow=0.20, **kw): return K.Person(who, 0, 0, h, 0, glow=glow, **kw)
def actor(p, fn):
    """fn(t) -> (world point of the feet, pose dict) or None (not in the picture); pose may hold lw / rw = world points for the hands"""
    def go(t):
        r = fn(t)
        if r is None: p.spec = None; return
        at, s = r[0], dict(r[1]); at = V(at); p.at(at.x, at.y, at.z); BC.cam_pose(t); bpy.context.view_layer.update()
        for a, b in (("lw", "l"), ("rw", "r")):
            if a in s: q = s.pop(a); s[b] = p.hand(q)
        p.pose(**s)
    on(go); return p
def draw_all(times):
    """have every card of these moments drawn in one go"""
    sp = []
    for t in times: pose(t); sp += [dict(p.spec) for p in K.PEOPLE if p.spec]
    K.draw_cards(sp)
def pose(t):
    BC.pose(t)
def show(t, pics=True):
    pose(t)
    for p in K.PEOPLE:
        p.o.hide_render = p.spec is None
        if p.spec:
            p.place()
            if pics: p.im.image = bpy.data.images.load(K._cpath(p.spec), check_existing=True)
    bpy.context.view_layer.update()
# ---------------------------------------------------------------- picture from linear light: Blender's own AgX, baked once
_LUT = {}
def tone(a, exposure, look="AgX - Medium High Contrast"):
    import PyOpenColorIO as O
    if "p" not in _LUT:
        f = f"{GEN}/agx65.npy"; n = 65
        if not os.path.exists(f):
            import glob; cf = glob.glob(os.path.join(os.path.dirname(O.__file__), "../bpy/*/datafiles/colormanagement/config.ocio"))[0]; c = O.Config.CreateFromFile(cf); v = 2.0 ** (np.linspace(0, 1, n) * 14 - 8) - 2.0 ** -8; r, g, b = np.meshgrid(v, v, v, indexing="ij"); x = np.stack([r, g, b], -1).astype(np.float32).reshape(-1, 3).copy(); g_ = O.GroupTransform(); g_.appendTransform(O.LookTransform(src=O.ROLE_SCENE_LINEAR, dst=O.ROLE_SCENE_LINEAR, looks=look, skipColorSpaceConversion=False)); g_.appendTransform(O.DisplayViewTransform(src=O.ROLE_SCENE_LINEAR, display="sRGB", view="AgX")); c.getProcessor(g_).getDefaultCPUProcessor().applyRGB(x); np.save(f, x)
        x = np.load(f); L = O.Lut3DTransform(gridSize=n); L.setData(x.astype(np.float32).ravel()); L.setInterpolation(O.INTERP_TETRAHEDRAL); _LUT["p"] = O.Config.CreateRaw().getProcessor(L).getDefaultCPUProcessor()
    x = np.ascontiguousarray(((np.log2(np.maximum(a[..., :3] * 2.0 ** exposure, 0) + 2.0 ** -8) + 8) / 14).clip(0, 1).astype(np.float32)); _LUT["p"].applyRGB(x); return x
def exr(path):
    """render the scene now -> (linear RGBA, distance)"""
    import OpenEXR
    sc = C.sc; q = sc.render.image_settings; t0 = time.process_time(); bpy.ops.render.render(write_still=False); C.rt = round(time.process_time() - t0, 1); im = bpy.data.images["Render Result"]; q.media_type = "MULTI_LAYER_IMAGE"; q.file_format = "OPEN_EXR_MULTILAYER"; q.color_depth = "32"; q.exr_codec = "NONE"; im.save_render(path, scene=sc); f = OpenEXR.File(path); a = z = ix = dp = None
    for p in f.parts:
        n = p.name()
        for k, c in p.channels.items():
            if "Combined" in n or "Combined" in k: a = c.pixels if c.pixels.ndim == 3 else a
            if "Mist" in n or "Mist" in k: z = c.pixels
            if "Index" in n or "Index" in k: ix = c.pixels
            if "Depth" in n or "Depth" in k: dp = c.pixels
    os.remove(path); q.media_type = "IMAGE"; z = z if z.ndim == 2 else z[..., 0]
    if a.shape[-1] == 3: a = np.concatenate([a, np.ones(a.shape[:2] + (1,), a.dtype)], -1)
    C.index = None if ix is None else (ix if ix.ndim == 2 else ix[..., 0]); C.depth = None if dp is None else (dp if dp.ndim == 2 else dp[..., 0]); return a.astype(np.float32), (z * MIST).astype(np.float32)
# ---------------------------------------------------------------- the two renders
LP = float(os.environ.get("LP", 0.67))                                                 # the moving part is drawn a little smaller and brought up to size: under motion blur nobody sees it, and it takes half the time
class Stage:
    def __init__(s, name):
        fn, s.t0, s.t1 = SHOTS[name]; s.name = name; T = time.time(); fn(); bpy.context.view_layer.update(); s.sc = C.sc; C.live |= {p.o.name for p in K.PEOPLE}; s.set = [o for o in bpy.data.objects if o.name not in C.live and o.type in ("MESH",) and not o.hide_render]; s.live = [o for o in bpy.data.objects if o.name in C.live and o.type in ("MESH", "LIGHT")]; s.hid = {o.name for o in s.live if o.hide_render}; print("BUILD", name, round(time.time() - T, 1), "s", len(s.set), len(s.live), flush=True)
    def plate(s, path, smp, clear=False):
        """clear: on an empty background, with its alpha (the cab)"""
        if os.path.exists(path): d = np.load(path); return d["a"].astype(np.float32), d["z"].astype(np.float32)
        show(s.t0, False); sc = s.sc; n0 = sc.cycles.samples; sc.cycles.samples = smp; sc.render.film_transparent = clear
        for o in s.live: o.hide_render = True
        T = time.time(); a, z = exr(path + ".exr"); sc.cycles.samples = n0; a = a if clear else a[..., :3]
        for o in s.live: o.hide_render = o.name in s.hid
        np.savez(path, a=a.astype(np.float16), z=z.astype(np.float16)); print("PLATE", s.name, round(time.time() - T, 1), "s", flush=True); return a, z
    def lively(s):
        """from now on only the moving things are drawn, the near track catches their shadow"""
        pre = C.near or NEAR
        for o in s.set:
            if o.name.startswith(pre):
                o.is_shadow_catcher = True; m = mat("catchplain", "#6b6153", 0.95)
                if o.data.materials and o.name.split(".")[0] not in C.meta.get("keepmat", ()):                  # a plain surface catches the same shadow in a third of the time
                    for i in range(len(o.data.materials)): o.data.materials[i] = m
            else: o.hide_render = True
        s.sc.render.film_transparent = True; vl = s.sc.view_layers[0]; vl.use_pass_object_index = vl.use_pass_z = True; vl.pass_alpha_threshold = 0.02          # the distance of window glass and of soft card edges themselves
        c = s.sc.cycles; c.transparent_max_bounces = 10; c.max_bounces = 5; c.diffuse_bounces = 2; c.denoising_prefilter = "FAST"; c.denoising_quality = os.environ.get("DQ", "BALANCED")          # the moving part is small and simple: light settings
        for o in s.live: o.pass_index = 1
    def box(s, pad=0.05):
        """the part of the picture where anything moves (with room for its shadow)"""
        from bpy_extras.object_utils import world_to_camera_view as w2c
        xs, ys = [], []
        for o in s.live:
            if o.type != "MESH" or o.hide_render: continue
            q = [w2c(s.sc, C.cam, o.matrix_world @ Vector(c)) for c in o.bound_box]; f = [p for p in q if p.z > 0.02]
            if not f: continue
            if len(f) < 8: xs += [0.0, 1.0]; ys += [0.0, 1.0]
            xs += [p.x for p in f]; ys += [p.y for p in f]
        c = lambda v: min(1.0, max(0.0, v))
        return (c(min(xs) - pad), c(max(xs) + pad), c(min(ys) - pad), c(max(ys) + pad)) if xs else (0.0, 0.01, 0.0, 0.01)
    def frame(s, t, P, Z, path, blur=True, shutter=0.5):
        T = time.time(); T1 = time.process_time()
        if blur: BP.K = _PoseProxy; BP.keyed(t, 1 / 30, shutter); show(t); s.sc.frame_set(1); bpy.context.view_layer.update()          # pictures, grains and heaps of this very moment; places come from the keys
        else: show(t)
        r = s.sc.render; b = s.box(); H, W = Z.shape; r.use_border, r.use_crop_to_border = True, False; r.border_min_x, r.border_max_x, r.border_min_y, r.border_max_y = b; fp = r.resolution_percentage; r.resolution_percentage = int(fp * LP); a, z = exr(path + ".exr"); r.use_border = False; r.resolution_percentage = fp;
        full = lambda m, q: cv2.resize(m.astype(np.float32), (W, H), interpolation=q) if m.shape[:2] != (H, W) else m.astype(np.float32)
        A = np.clip(full(a[..., 3], cv2.INTER_CUBIC), 0, 1); q = np.clip(full(a[..., :3] / (1 + np.maximum(a[..., :3], 0)), cv2.INTER_CUBIC), 0, 0.99); a = np.dstack([q / (1 - q), A]); al = a[..., 3:4]          # enlarged in a squeezed scale, else bright windows get a dark rim
        f = s.sc.camera.data.view_frame(scene=s.sc); d = -f[0].z; xs, ys = [v.x / d for v in f], [v.y / d for v in f]; X, Y = np.meshgrid(np.linspace(min(xs), max(xs), W), np.linspace(max(ys), min(ys), H)); ray = np.sqrt(1 + X ** 2 + Y ** 2)          # Blender's depth is measured along the view axis, the plate's along the ray
        zn = np.where(full(C.index, cv2.INTER_NEAREST) > 0.5, full(C.depth, cv2.INTER_NEAREST) * ray, 1e5).astype(np.float32); zn = cv2.erode(zn, np.ones((5, 5) if W > 700 else (3, 3), np.uint8))          # the rim of a thing takes the distance of the thing
        ker = np.ones((9, 9), np.uint8); flat = (cv2.dilate(zn, ker) - cv2.erode(zn, ker) < 0.05 * zn) & (zn < 9e4)          # inside one surface (a window pane) the see-through share is grainy: even it out, edges stay
        am = cv2.medianBlur((al[..., 0] * 255).astype(np.uint8), 11).astype(np.float32) / 255; am = np.where(am < 0.97, cv2.GaussianBlur(am, (0, 0), 1.5), am); al = np.where(flat & (am < 0.97), am, al[..., 0]).astype(np.float32)[..., None]
        vis = np.where(zn < 9e4, np.clip((Z * 1.004 + 0.05 - zn) / (0.003 * Z + 0.02), 0, 1), 1.0)[..., None]          # leaves and trees in front of the train hide it
        q = (zn < 9e4) & (Z < zn - 0.02) & (Z > zn - 1.2)          # leaves that stick up between the rails are not in front of a wheel: the train has swept them away
        if q.any(): Mc = np.array(s.sc.camera.matrix_world); pw = (np.stack([X[q], Y[q], -np.ones(q.sum())], -1) / ray[q][:, None] * Z[q][:, None]) @ Mc[:3, :3].T + Mc[:3, 3]; sq, dq = BW.sd(pw[:, 0], pw[:, 1]); m = (np.abs(dq) < 1.5) & (pw[:, 2] - BW.at(sq)[2] > 0.03); w = np.zeros((H, W), bool); w[q] = m; vis[cv2.dilate(w.astype(np.uint8), np.ones((3, 3), np.uint8)) > 0] = 1.0
        vis[:int(H * getattr(C, "over", 0.0))] = 1.0          # above this line nothing of the place stands in front of the people (else a stray leaf sticks to the trousers)
        if os.environ.get("DBG"): np.savez("/root/w/dbg.npz", a=a, ix=C.index, Z=Z, vis=vis, zn=zn)
        if P.shape != a[..., :3].shape: raise SystemExit("plate and frame differ in size")
        r = P * (1 - al * vis) + a[..., :3] * vis; zz = np.where(al[..., 0] * np.squeeze(vis) > 0.5, np.minimum(zn, Z), Z); px = tone(r, C.sc.view_settings.exposure); save(path, px, zz); print("FRAME", s.name, t, round(time.time() - T, 1), "s", "cpu", round(time.process_time() - T1, 1), "render", C.rt, flush=True)
class _PoseProxy:
    C = C
    @staticmethod
    def pose(t): show(t, False)
def save(path, px, z):
    from PIL import Image
    Image.fromarray((np.clip(px, 0, 1) * 255 + 0.5).astype(np.uint8)).save(path + ".png", compress_level=2); np.savez_compressed(path + ".npz", z=z.astype(np.float16))
def times_of(t0, t1, fps=30): return [round(t0 + i / fps, 3) for i in range(int(round((t1 - t0) * fps)) + 1)]
def main():
    """usage: python sndshots.py <ABS outdir> <shot> [t ...]      env PCT SMP (moving part) PSMP (place) PART=i/n FPS"""
    out, name = sys.argv[1], sys.argv[2]; ts = [float(v) for v in sys.argv[3:]]; os.makedirs(out, exist_ok=True); S = Stage(name); allt = times_of(S.t0, S.t1, float(os.environ.get("FPS", 30))); i, n = (int(v) for v in os.environ.get("PART", "0/1").split("/")); every = not ts; ts = ts or allt[i::n]; path = lambda t: f"{out}/{name}_{t:07.3f}"; todo = [t for t in ts if not os.path.exists(path(t) + ".npz")]
    if not todo: return
    draw_all(todo); js = f"{out}/{name}.json"; json.dump(dict(name=name, mode="full", fps=30, t0=S.t0, t1=S.t1, emit=BC.meta(S.t0, S.t1), look=C.look, **C.meta, frames={f"{t:07.3f}": BC.camjson(t) for t in sorted(set(ts) | (set(allt) if every else set()))}), open(js + f".{i}", "w")); os.replace(js + f".{i}", js)
    if C.mode == "out":                                                    # only the place, seen by a moving camera (what runs past the cab windows): linear light, one file per moment
        for t in todo:
            T = time.time(); BP.K = _PoseProxy; BP.keyed(t, 1 / 30, 0.5); r = S.sc.render; r.use_border, r.use_crop_to_border = True, False; r.border_min_x, r.border_max_x, r.border_min_y, r.border_max_y = C.win; a, z = exr(path(t) + ".exr"); np.savez(path(t) + ".lin.npz", a=a[..., :3].astype(np.float16), z=z.astype(np.float16)); open(path(t) + ".npz", "w").close(); print("FRAME", name, t, round(time.time() - T, 1), "s", flush=True)
        return
    if C.mode == "cab":                                                    # the cab stands still for the camera: drawn once on a clear background; behind it the hill of that moment, in front of it the man and the needle
        I, ZI = S.plate(f"{out}/{name}.plate{C.sc.render.resolution_percentage}.npz", int(os.environ.get("PSMP", 48)), True); al = np.clip(I[..., 3:4], 0, 1); hit = (al[..., 0] > 0.5) & (ZI > 0.01); C.near = ("-",); S.lively()
        from bpy_extras.object_utils import world_to_camera_view as w2c
        for t in todo:
            d = np.load(path(t).replace(name, name + "o") + ".lin.npz"); sz = ZI.shape[::-1]; P, Z = (cv2.resize(d[k].astype(np.float32), sz, interpolation=cv2.INTER_CUBIC if k == "a" else cv2.INTER_NEAREST) for k in "az"); show(t, False); fl = np.maximum(P, 0) * (1 - al) + I[..., :3]; yy, xx = np.mgrid[0:sz[1], 0:sz[0]].astype(np.float32)
            for p in K.PEOPLE:          # soft contact shadow under the boots
                if p.spec: q = w2c(S.sc, C.cam, p.o.matrix_world.translation); u, v, rx = q.x * sz[0], (1 - q.y) * sz[1], 0.30 / q.z * C.cam.data.lens / 36 * sz[0] * (16 / 9 if C.cam.data.sensor_fit == "AUTO" else 1); fl = fl * (1 - 0.62 * np.exp(-(((xx - u) / rx) ** 2 + ((yy - v) / (rx * 0.30)) ** 2) * 1.3))[..., None]
            S.frame(t, fl, np.where(hit, ZI, np.where(Z > 0.01, Z, 2400.0)).astype(np.float32), path(t), blur=not os.environ.get("NOBLUR"))
        return
    P, Z = S.plate(f"{out}/{name}.plate{C.sc.render.resolution_percentage}.npz", int(os.environ.get("PSMP", 48)))
    if os.environ.get("PLATE"): save(path(todo[0]), tone(P, C.sc.view_settings.exposure), Z); return
    if not S.live: [save(path(t), tone(P, C.sc.view_settings.exposure), Z) for t in todo]; return
    if os.environ.get("SMPS"):                                             # timing test: one moment with different numbers of samples
        S.lively()
        for q in os.environ["SMPS"].split(","): C.sc.cycles.samples = int(q); print("SAMPLES", q); S.frame(todo[0], P, Z, path(todo[0]) + "_" + q)
        return
    S.lively(); [S.frame(t, P, Z, path(t), blur=not os.environ.get("NOBLUR")) for t in todo]
