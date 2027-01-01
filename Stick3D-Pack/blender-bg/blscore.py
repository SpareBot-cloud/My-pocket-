# Shared stage of the blastpipe Short's shots: looks (rain / dry / sun), cameras, people cards, trains on the line, steam emitters. Every frame is a pure function of voice time t.
import os, sys, math, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
import bpy
from mathutils import Vector, Matrix
import jetscene as JS, jet as J, grvworld as GW, blsworld as BW, blsloco as BL, blsveg as VG
from jet import V, mat, box, tube, lin
from grvshots import C, camkeys, camfn, cam_pose, cam_samples, fill, keys, ease, lerp, smooth
JS.PH = os.path.expanduser(os.environ.get("TUN_PH", "~/.cache/tun_ph")); CARDDIR = os.environ.get("BCARDS", "/tmp/bcards"); GD = BW.GD; MIST = 2500.0
SHOTS = {}
def shot(name, t0, t1, mode="full", fps=15):
    def deco(fn): SHOTS[name] = (fn, t0, t1, mode, fps); return fn
    return deco
LOOKS = {"rain": dict(wet=0.75, hdr="overcast_soil_puresky", ws=0.62, sun=0.9, dir=(-0.35, -0.55, 0.76), ang=0.6, col=(0.95, 0.98, 1.0), exp=0.38, lit=0.50, sat=0.84),
         "dry": dict(wet=0.0, hdr="overcast_soil_puresky", ws=0.85, sun=1.6, dir=(-0.3, 0.45, 0.84), ang=0.35, col=(1.0, 0.97, 0.92), exp=0.35, lit=0.62, sat=0.8),
         "sun": dict(wet=0.35, hdr="kloofendal_48d_partly_cloudy_puresky", ws=0.75, sun=3.6, dir=(0.60, -0.62, 0.42), ang=0.02, col=(1.0, 0.86, 0.66), exp=0.0, lit=0.95, sat=0.95),
         "yard": dict(wet=0.0, hdr="kloofendal_48d_partly_cloudy_puresky", ws=0.8, sun=4.2, dir=(-0.45, -0.55, 0.62), ang=0.02, col=(1.0, 0.92, 0.80), exp=0.0, lit=1.0, sat=1.0),
         "stage": dict(wet=0.0, hdr="overcast_soil_puresky", ws=0.35, sun=0.0, dir=(0, 0, 1), ang=0.5, col=(1, 1, 1), exp=0.2, lit=0.5, sat=0.9)}
def start(look, **kw):
    L = C.L = dict(LOOKS[look], **kw); C.look = look; GW.WET = L["wet"]; C.sc = sc = JS.setup(int(os.environ.get("PCT", "100")), int(os.environ.get("SMP", "16")), 1080, 1920); sc.render.use_persistent_data = True; sc.cycles.max_bounces = 7; sc.cycles.transparent_max_bounces = int(os.environ.get("TB", "96")); sc.cycles.adaptive_threshold = 0.03
    sc.view_settings.view_transform = "AgX"; sc.view_settings.look = "AgX - Medium High Contrast"; sc.view_settings.exposure = float(os.environ.get("EXPO", L["exp"])); JS.world(L["hdr"], strength=L["ws"])
    if L["sun"]: JS.sun_light(V(L["dir"]).normalized(), L["sun"], L["ang"], L["col"])
    vl = sc.view_layers[0]; vl.use_pass_mist = True; ms = sc.world.mist_settings; ms.start, ms.depth, ms.falloff = 0.0, MIST, "LINEAR"
    C.cam = JS.camera((0, 0, 3), (10, 0, 3), lens=28); C.cam.data.clip_end = 60000; C.fst = C.focus = C.camfn = None; C.focus_k = 1.0; C.engine = None; C.anim = []; C.emit = []; C.people = []; C.lights = {}; C.pts = {}; C.extra = []; C.trains = []; C.windows = []; BW.SIDING = None; BW.TIES.clear()
def on(fn): C.anim.append(fn); return fn
def pose(t):
    for f in C.anim: f(t)
    cam_pose(t); _cards(t)
# ---------------------------------------------------------------- the mountain line
def world(times, s0, s1, *, trees=1.0, grass=True, stones=True, poles=True, stream=False, fences=(), posts=(), ground0=None, keep=None, clear=11.5, dens=2, far=1500.0, gfar=420.0, mid=None, stone_scale=1.0, drop=None):
    """terrain, tracks, stones, grass, shrubs, trees for the cameras of this shot"""
    S = cam_samples(times); loc = np.mean([q[2] for q in S], 0) if mid is None else BW.P(mid); BW.terrain(s0, s1, loc[0], loc[1]); BW.track(s0, s1, wet=C.L["wet"])
    if stream: BW.stream(s0, s1)
    if poles: BW.poles(s0, s1)
    for f in fences: BW.fence(*f)
    for p in posts: BW.milepost(*p)
    if trees: VG.SAT = C.L["sat"]; VG.woods(S, density=trees, clear=clear, far=far, lit=C.L["lit"], keep=keep, drop=drop); VG.undergrowth(S, lit=C.L["lit"], keep=keep)
    if grass: VG.grass(S, keep=keep, dens=dens, far=gfar); VG.boulders(S)
    if stones: VG.stones(S, scale=stone_scale)
    return S
# ---------------------------------------------------------------- trains: front buffers at sfront(t), wheels and rods turning, steam from the chimney
SMOKE = {"green": dict(kind="jet", col=(0.97, 0.98, 1.0)), "silver": dict(kind="lazy", col=(0.70, 0.71, 0.73))}
def run(kind, sfront, nvan=4, *, off=None, tag="", fire=0.6, dull=False, power=1.0, steam=True, lit=True):
    """a whole train; sfront(t) = arc length of its buffers"""
    cars = BL.train(kind, nvan, tag or kind, lit); d = BW.GD if kind == "green" else -BW.GD; offf = off or BW.off_main(d); BL.fire(cars[0][0], fire, dull)
    def go(t):
        s = sfront(t)
        for v, o in cars: BW.place(v.root, s - o, offf)
        BL.drive(cars[0][0], s)
    on(go); e = cars[0][0]; C.trains.append(dict(d=d, siding=off is BW.off_siding, s=sfront, length=cars[-1][1] + 9.0))
    if steam: emitter(kind + tag, lambda t: chim(e, sfront(t) - cars[0][1], offf), power=power, speed=lambda t: (sfront(t + 0.05) - sfront(t - 0.05)) / 0.1, dr=e.S["dr"], dist=sfront, r=e.rm, **SMOKE[kind])
    return cars
def chim(e, s, off, x=None, h=0.0):
    """world point of the chimney mouth when the engine's origin is at arc length s"""
    X, Y, Z, a, g = BW._pts(np.array([s]), off); M = Matrix.Translation((float(X[0]), float(Y[0]), float(Z[0]))) @ Matrix.Rotation(float(a[0]), 4, "Z") @ Matrix.Rotation(-math.atan(float(g[0])), 4, "Y"); return M @ V((e.chx if x is None else x, 0, e.zm + h))
def emitter(name, pos, **kw): C.emit.append(dict(name=name, pos=pos, **kw))
# ---------------------------------------------------------------- people: sheet characters as cut-out cards (engine comp BlsCards, 12 looping frames each)
H_PX, FOOT, HEAD, W2 = 1280.0, 1235.0, 1000.0, 540.0
def person(i, at, h=1.72, *, piv=None, cut=None, flip=False, glow=0.25, hz=1.3, toward=None, lean=0.0, parent=None, loop=True, frame=None):
    """card i with its feet at `at` (world, or local to parent), turned about the plumb line to look at `toward` (default the camera). cut = show only what is above this fraction of the body height; lean = degrees to its own right"""
    k = h / HEAD; w, z0, z1 = W2 * k, (FOOT - H_PX) * k, FOOT * k; v0 = 0.0
    if cut is not None: yc = (FOOT - HEAD) + (1 - cut) * HEAD; z0 = (FOOT - yc) * k; v0 = 1.0 - yc / H_PX
    dz = w * math.tan(math.radians(lean)) if cut is not None else 0.0; dv = dz / k / H_PX                                      # the cut stays level when the body leans: it rests on the window sill
    me = bpy.data.meshes.new("card"); me.from_pydata([(-w, 0, z0 - dz), (w, 0, z0 + dz), (w, 0, z1), (-w, 0, z1)], [], [(0, 1, 2, 3)]); a, b = (1, 0) if flip else (0, 1); me.uv_layers.new(name="UVMap").data.foreach_set("uv", [a, v0 - dv, b, v0 + dv, b, 1, a, 1])
    m = bpy.data.materials.new("card"); m.use_nodes = True; nt = m.node_tree; bs = nt.nodes["Principled BSDF"]; im = nt.nodes.new("ShaderNodeTexImage"); im.image = bpy.data.images.load(f"{CARDDIR}/element-{i * 12:03d}.png", check_existing=True); im.extension = "CLIP"
    nt.links.new(im.outputs["Color"], bs.inputs["Base Color"]); nt.links.new(VG.cutout(nt, im.outputs["Alpha"]), bs.inputs["Alpha"]); bs.inputs["Roughness"].default_value = 0.95; bs.inputs["Specular IOR Level"].default_value = 0.0; nt.links.new(im.outputs["Color"], bs.inputs["Emission Color"]); bs.inputs["Emission Strength"].default_value = glow
    me.materials.append(m); o = bpy.data.objects.new("card", me); bpy.context.scene.collection.objects.link(o); C.people.append(dict(o=o, im=im, i=i, at=at, hz=hz, toward=toward, lean=lean, parent=parent, z0=z0 if piv is None else piv[1], px=0.0 if piv is None else piv[0], frame=frame)); return o
def _cards(t):
    for q in C.people:
        n = q["frame"](t) if q["frame"] else int((t * q["hz"]) % 1.0 * 12); p = f"{CARDDIR}/element-{q['i'] * 12 + n:03d}.png"
        if q["im"].image.filepath != p: q["im"].image = bpy.data.images.load(p, check_existing=True)
        at = q["at"](t) if callable(q["at"]) else V(q["at"]); at = q["parent"].matrix_world @ V(at) if q["parent"] else V(at); to = C.cam.location if q["toward"] is None else V(q["toward"]); d = to - at; a = math.atan2(d.y, d.x) + math.pi / 2
        piv = Matrix.Translation((q["px"], 0, q["z0"])); q["o"].matrix_world = Matrix.Translation(at) @ Matrix.Rotation(a, 4, "Z") @ piv @ Matrix.Rotation(math.radians(q["lean"]), 4, "Y") @ piv.inverted()
# ---------------------------------------------------------------- what the 2D pass needs: camera, emitter tracks, named points
def meta(t0, t1, pre=7.0, dt=1 / 30):
    ts = np.arange(t0 - pre, t1 + 0.2, dt); em = []
    for e in C.emit:
        p = [list(e["pos"](float(t))) for t in ts]; r = {k: v for k, v in e.items() if not callable(v)}; r["t0"], r["dt"], r["p"] = float(ts[0]), dt, [[round(v, 3) for v in q] for q in p]
        for k in ("power", "speed", "dist", "dir"):
            if callable(e.get(k)): r[k] = [(round(float(v), 3) if not hasattr(v, "__len__") else [round(float(w), 3) for w in v]) for v in (e[k](float(t)) for t in ts)]
        em.append(r)
    return em
def trainjson(t): return [dict(d=q["d"], siding=q["siding"], s=round(float(q["s"](t)), 4), length=round(q["length"], 1)) for q in C.trains]
def camjson(t):
    pose(t); bpy.context.view_layer.update(); M = C.cam.matrix_world; return dict(t=t, trains=trainjson(t), M=[[round(v, 6) for v in r] for r in M], lens=C.cam.data.lens, pts={k: [round(float(v), 4) for v in np.atleast_1d(f(t) if callable(f) else f)] for k, f in C.pts.items()}, eng=[[round(v, 6) for v in r] for r in C.engine.root.matrix_world] if getattr(C, "engine", None) else None)
