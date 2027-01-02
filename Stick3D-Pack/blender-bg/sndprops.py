# Things that move in the bucket-of-sand Short: sand that runs out of the bucket and lies on the rail, leaves thrown by the wheels, the passengers, the cab inside with its round speed
# gauge, soap on the rail, the icy step, the giant close-up of the grains, the modern engine's sand box. Everything is a pure function of voice time.
import os, sys, math, random
import numpy as np
import bpy, bmesh
from mathutils import Vector, Matrix
from PIL import Image, ImageDraw, ImageFont
import sndstage as ST, sndworld as SW, sndloco as SL, blsworld as BW, blsveg as VG, blsloco as BL, dolkit as K, jet as J
from sndstage import C, on, V, mat, box, tube, lin, ease, lerp, keys
G = np.array([0, 0, -9.81]); GEN = ST.GEN
# ---------------------------------------------------------------- clouds of small things
def grain_proto(name="grain", seed=3, mats=("#e0b766", "#c99a4a", "#f0d59a", "#a8793a", "#d8c49a")):
    """one angular quartz grain, radius 1; every grain picks its own gold"""
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; b = nt.nodes["Principled BSDF"]; at = nt.nodes.new("ShaderNodeAttribute"); at.attribute_type = "INSTANCER"; at.attribute_name = "hue"; cr = nt.nodes.new("ShaderNodeValToRGB"); cr.color_ramp.interpolation = "CONSTANT"; e = cr.color_ramp.elements
    for i, hx in enumerate(mats): q = e[i] if i < 2 else e.new(0.5); q.position = i / len(mats); q.color = lin(hx)
    nt.links.new(at.outputs["Fac"], cr.inputs[0]); nt.links.new(cr.outputs[0], b.inputs["Base Color"]); b.inputs["Roughness"].default_value = 0.35; b.inputs["Subsurface Weight"].default_value = 0.0
    rnd = random.Random(seed); bm = bmesh.new()
    for _ in range(13): bm.verts.new(V((rnd.gauss(0, 1), rnd.gauss(0, 1), rnd.gauss(0, 1))).normalized() * rnd.uniform(0.8, 1.12))
    bmesh.ops.convex_hull(bm, input=bm.verts); o = J.finish(name, bm, [m], smooth=False); bpy.context.scene.collection.objects.unlink(o); return o
class Cloud:
    """n instances of proto; set(P, scale) puts them somewhere else"""
    def __init__(s, name, proto, n, rot=None, hue=None, seed=1):
        rg = np.random.default_rng(seed); s.n = n; s.o = VG._instance(name, proto, np.zeros((n, 3)), rg.uniform(0, 6.283, (n, 3)) if rot is None else rot, np.zeros((n, 3)), {"hue": rg.random(n) if hue is None else hue}, coll="props")
    def set(s, P, S, rot=None):
        me = s.o.data; me.vertices.foreach_set("co", np.asarray(P, np.float32).ravel()); S = np.asarray(S, np.float32); S = np.repeat(S[:, None], 3, 1) if S.ndim == 1 else S; me.attributes["scl"].data.foreach_set("vector", S.ravel())
        if rot is not None: me.attributes["rot"].data.foreach_set("vector", np.asarray(rot, np.float32).ravel())
        me.update()
def pour(lip, t0, t1, *, rate=900, r=0.0024, v0=(0, 0, -0.5), spread=0.10, floor=None, name="pour", seed=2, width=0.05):
    """sand running from lip(t) (world) between t0 and t1, falling freely to floor(x, y) -> z"""
    dur = 0.9; n = int((t1 - t0 + 0.01) * rate); rg = np.random.default_rng(seed); tb = np.sort(rg.uniform(t0, t1, n)); J1 = rg.normal(0, 1, (n, 3)); sz = r * rg.uniform(0.6, 1.3, n); L = None; c = Cloud(name, grain_proto("g" + name), n, seed=seed)
    L = np.array([list(lip(float(q))) for q in tb]); Lv = np.array([(np.array(list(lip(float(q) + 0.02))) - np.array(list(lip(float(q) - 0.02)))) / 0.04 for q in tb]); k = (1 + 0.35 * np.sin(tb * 31.0) + 0.25 * np.sin(tb * 73.0 + 1))[:, None]
    def go(t):
        a = (t - tb)[:, None]; P = L + J1 * np.array([width, 0.35 * width, 0.25 * width]) * k + (Lv + np.array(v0) + J1 * spread * np.array([1, 1, 0.6])) * a + 0.5 * G * a * a; on_ = (a[:, 0] >= 0) & (a[:, 0] < dur)
        if floor is not None: on_ &= P[:, 2] > floor(P)
        vz = np.abs(v0[2] - 9.81 * np.clip(a[:, 0], 0, 1)); S = np.where(on_, sz, 0.0); c.set(P, np.stack([S, S, S * (1 + vz * 0.9)], 1), rot=np.zeros((n, 3)))
    on(go); return c
def sand_on_rail(where, n=9000, side=-1, r=0.0022, crushed=None, name="lay", seed=5, hump=0.016, wide=0.030, spill=0.35):
    """sand lying on the rail top: where(u) for u in 0..1 -> (arc length, time it lands); crushed(s, t) True once the wheel has gone over it"""
    rg = np.random.default_rng(seed); u = rg.random(n); q = np.array([where(float(v)) for v in np.linspace(0, 1, 200)]); S = np.interp(u, np.linspace(0, 1, 200), q[:, 0]); tb = np.interp(u, np.linspace(0, 1, 200), q[:, 1]) + rg.random(n) * 0.25; sp = rg.random(n) < spill; e = rg.normal(0, 1, n); D = side * SW.RAIL + np.where(sp, e * 0.075, np.clip(e * 0.55, -1, 1) * wide); onr = np.abs(D - side * SW.RAIL) < 0.036; h = np.where(onr, rg.random(n) * hump * np.clip(1 - ((D - side * SW.RAIL) / 0.040) ** 2, 0, 1), -0.168 + rg.random(n) * 0.012); far = np.abs(D - side * SW.RAIL) > 0.075; h = np.where(far, BW.BAL + 0.02, h); x, y, z, a, g = BW.at(S); P0 = np.stack([x - D * np.sin(a), y + D * np.cos(a), z + h + 0.001], 1); sz = r * rg.uniform(0.6, 1.3, n); c = Cloud(name, grain_proto("g" + name), n, seed=seed); zr = z
    def go(t):
        on_ = t >= tb; S_ = np.where(on_, sz, 0.0); P = P0.copy()
        if crushed is not None: k = crushed(S, t) & onr; P[:, 2] = np.where(k, zr + 0.0006, P[:, 2]); s3 = np.stack([np.where(k, S_ * 1.35, S_), np.where(k, S_ * 1.35, S_), np.where(k, S_ * 0.18, S_)], 1)
        else: s3 = np.repeat(S_[:, None], 3, 1)
        c.set(P, s3, rot=None)
    on(go); return c
def flung(src, t0, t1, n=26, seed=4, size=0.055, v=(-3.2, -0.9, 2.2), name="flung"):
    """wet leaves thrown up by a spinning wheel: src(t) = contact point, thrown back (downhill) and toward the camera"""
    rg = random.Random(seed); obs = []
    for i in range(n): o = SW.one_leaf(f"{name}{i}", rg.choice((1, 3, 5)), rg.uniform(0.2, 0.85), size * rg.uniform(0.7, 1.15)); obs.append((o, t0 + (t1 - t0) * (i + rg.random()) / n, [rg.uniform(0.45, 1.2) * v[0], rg.uniform(-1.6, 0.6) * abs(v[1]), rg.uniform(0.4, 1.2) * v[2]], [rg.uniform(-9, 9) for _ in range(3)]))
    def go(t):
        for o, tb, w, om in obs:
            a = t - tb
            if a < 0 or a > 1.4: o.location = (0, 0, -500); continue
            k = 1.5; d = (1 - math.exp(-k * a)) / k; p = V(src(tb)) + V((w[0] * d, w[1] * d, w[2] * d - 4.2 * a * a * 0.55)); o.location = p; o.rotation_euler = [q * a for q in om]
    on(go); return obs
def falling_leaf(path, t0, t1, kind=1, hue=0.62, size=0.07, name="fall", seed=1):
    """path = (start, end) world points: it swings down and comes to rest"""
    a0, b0 = V(path[0]), V(path[1]); o = SW.one_leaf(name, kind, hue, size); rg = random.Random(seed); yaw = rg.uniform(0, 6)
    def go(t):
        u = min(1.0, max(0.0, (t - t0) / (t1 - t0))); w = math.sin(u * 9.0) * (1 - u) ** 0.7; p = a0.lerp(b0, u) + V((w * 0.10, 0.05 * math.cos(u * 7) * (1 - u), 0)); o.location = p; o.rotation_euler = (0.9 * w, 0.8 * math.cos(u * 9.0) * (1 - u), yaw + 1.4 * u)
    on(go); return o
# ---------------------------------------------------------------- passengers
RIDE = [("p1", "scared", (0.4, 0.3)), ("p2", "worry", (-0.5, 0.2)), ("p3", "worry", (0.3, 0.4)), ("p4", "scared", (0.5, 0.1)), ("p5", "o", (-0.4, 0.3)), ("p6", "worry", (0.2, 0.5)), ("p2", "scared", (0.5, 0.4)), ("p4", "worry", (-0.3, 0.4)), ("p1", "worry", (-0.5, 0.3)), ("p6", "scared", (0.5, 0.2))]
def ride_spec(i, **kw): o, m, lk = RIDE[i % len(RIDE)]; return {"o": o, "s": dict({"mood": m, "look": list(lk), "l": [-11, 46], "r": [11, 46]}, **({"fear": 1} if m == "scared" else {}), **kw)}
def riders(cars, skip=(), side=-1, seed=6, glow=0.30, calm=False):
    """a passenger behind every window of every coach (still pictures; the near ones of a close shot are live actors: skip = {(coach, window)})"""
    specs = [ride_spec(i) if not calm else {"o": RIDE[i][0], "s": {"mood": "smile", "look": [0.2, 0], "l": [-11, 46], "r": [11, 46]}} for i in range(len(RIDE))]; K.draw_cards(specs); rg = random.Random(seed); ms = []
    for sp in specs: p = K.Person("rider", 0, 0, 1.5, 0, glow=glow); K.PEOPLE.remove(p); p.im.image = bpy.data.images.load(K._cpath(sp), check_existing=True); me = p.o.data; bpy.data.objects.remove(p.o); ms.append(me)
    for c, (v, d) in enumerate(cars[2:]):
        for k in range(SL.NWIN):
            if (c, k) in skip or rg.random() < 0.06: continue
            o = bpy.data.objects.new("rider", rg.choice(ms)); bpy.context.scene.collection.objects.link(o); SL.add(v, o); o.location = (SL.winx(k) + rg.uniform(-.10, .06), side * 1.16, 1.20 + rg.uniform(-.06, .05)); o.rotation_euler = (0, 0, 0 if side < 0 else math.pi)
# ---------------------------------------------------------------- pictures on signs and gauges
def fnt(size, f="/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"): return ImageFont.truetype(f, size)
def gauge_face():
    """cream dial 0 .. 30, MILES PER HOUR"""
    f = GEN + "/pics/gauge.png"; n = 1024; c = n / 2; im = Image.new("RGB", (n, n), "#efe6cd"); d = ImageDraw.Draw(im); d.ellipse([10, 10, n - 10, n - 10], outline="#2a2016", width=10)
    for i in range(31):
        a = math.radians(-135 + 270 * i / 30); s, k = math.sin(a), -math.cos(a); r0 = 0.80 if i % 5 == 0 else 0.86; d.line([(c + s * r0 * c, c + k * r0 * c), (c + s * 0.93 * c, c + k * 0.93 * c)], fill="#17120d", width=16 if i % 5 == 0 else 7)
        if i % 5 == 0: d.text((c + s * 0.66 * c, c + k * 0.66 * c), str(i), font=fnt(112), fill="#17120d", anchor="mm")
    d.text((c, c + 0.27 * c), "MILES", font=fnt(62), fill="#8c1d16", anchor="mm"); d.text((c, c + 0.42 * c), "PER HOUR", font=fnt(62), fill="#8c1d16", anchor="mm"); im.save(f); return f
def disc(name, x, r, m, n=72):
    """round picture facing -x"""
    me = bpy.data.meshes.new(name); q = [(-math.sin(2 * math.pi * i / n), math.cos(2 * math.pi * i / n)) for i in range(n)]; me.from_pydata([(x, a * r, b * r) for a, b in q], [], [list(range(n))]); uv = me.uv_layers.new(); [setattr(uv.data[i], "uv", (0.5 - a / 2, 0.5 + b / 2)) for i, (a, b) in enumerate(q)]; me.materials.append(m); o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o)
    if me.polygons[0].normal.x > 0: me.flip_normals()
    return o
def gauge(loc, r, needle, tilt=0.0, yaw=0.0, parent=None):
    """round brass gauge facing -x (toward the back of the cab); needle(t) = miles an hour"""
    e = bpy.data.objects.new("gauge", None); bpy.context.scene.collection.objects.link(e); br = mat("gbrass", "#c1943f", 0.20, 1.0, grime=0.15); J_ = [J.revolve("gcase", [(0.10, 0.0), (0.10, r * 1.02), (-0.015, r * 1.10), (-0.045, r * 1.10), (-0.050, r * 1.03), (-0.022, r * 0.99), (-0.020, r * 0.97)], br, n=72, c=(0, 0, 0), crease=35)]; J_.append(disc("gface", -0.018, r, K.pic(gauge_face(), rough=0.55)))
    nd = bpy.data.objects.new("needle", None); bpy.context.scene.collection.objects.link(nd); nm = mat("gneedle", "#12100e", 0.35); n1 = J.loft("nd", [[V((-0.030, -0.022 * r / 0.2, -0.20 * r)), V((-0.030, 0.022 * r / 0.2, -0.20 * r)), V((-0.026, 0.022 * r / 0.2, -0.20 * r)), V((-0.026, -0.022 * r / 0.2, -0.20 * r))], [V((-0.030, -0.0065, 0.80 * r)), V((-0.030, 0.0065, 0.80 * r)), V((-0.026, 0.0065, 0.80 * r)), V((-0.026, -0.0065, 0.80 * r))]], [mat("gneedr", "#8e0c08", 0.45)], crease=20); n2 = J.revolve("ndc", [(-0.040, 0.0), (-0.038, 0.07 * r), (-0.024, 0.09 * r)], br, n=28)
    for o in (n1, n2): o.parent = nd
    for o in J_ + [nd]: o.parent = e
    e.location = loc; e.rotation_euler = (0, tilt, yaw); e.parent = parent; on(lambda t: setattr(nd, "rotation_euler", (math.radians(-135 + 270 * needle(t) / 30) * 1.0, 0, 0))); return e
