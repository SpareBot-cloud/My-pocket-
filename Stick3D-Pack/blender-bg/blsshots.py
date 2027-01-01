# Outdoor shots of the blastpipe Short (plan: 02-videos/blastpipe/PLAN.md). Interiors and see-through shots: blsinside.py.
# usage: python blsshots.py <ABS outdir> <shot> t [t ...]    env PCT (size %) SMP (samples)  -> <shot>_<t>.png + .npz (distance) + <shot>.json (camera, steam emitters)
import os, sys, math, json, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
import bpy
from mathutils import Vector, Matrix
from blscore import *
import blscore as K
HL = 6.75 + 0.55                                 # green: buffers ahead of its origin
HS = 7.15 + 0.55                                 # silver
hw = lambda s, d, h: (lambda p: V((p.x, p.y, max(p.z, BW.gz(p.x, p.y) + 0.25))))(BW.P(s, d, h))
def glow_cab(e, k=1.0, col="#ff6a12"):
    """firelight on the inside of the cab front and roof, seen through its windows"""
    S = e.S; cx0, cx1 = S["cab"]; m = bpy.data.materials.new("cabglow"); m.use_nodes = True; b = m.node_tree.nodes["Principled BSDF"]; b.inputs["Base Color"].default_value = lin("#1a0a04"); b.inputs["Emission Color"].default_value = lin(col); b.inputs["Emission Strength"].default_value = min(1.3, 2.6 * k)
    for sy in (-1, 1): BL.add(e, box("cabglow", (cx0 - 0.06, sy * 1.12, S["cabz"] + 1.38), (0.01, 0.26, 0.82), m))
    l = bpy.data.lights.new("cabin", "POINT"); l.energy = 90 * k; l.color = (1.0, 0.45, 0.14); l.shadow_soft_size = 0.3; o = bpy.data.objects.new("cabin", l); bpy.context.scene.collection.objects.link(o); o.parent = e.root; o.location = ((cx0 + cx1) / 2 - 0.3, 0, S["cabz"] + 1.2); return l
def blsin():
    import blsinside; return blsinside
def cabin_people(e, items, side=1):
    """people looking out of the engine's cab window; items = (card, x along the opening 0..1, out of the window m, flip, lean)"""
    wa, wb = e.cabwin
    for i, u, out, flip, lean in items: h = 1.72; person(i, (wa + (wb - wa) * u, side * (e.wy - 0.13 + out), e.S["cabz"] - 0.02), h, cut=(e.wz[0] - e.S["cabz"]) / h + 0.01, flip=flip, lean=lean, parent=e.root)
def engine_cam(s, off, loc, tgt):
    """camera tied to an engine: loc / tgt in its own metres"""
    X, Y, Z, a, g = BW._pts(np.array([s]), off); M = Matrix.Translation((float(X[0]), float(Y[0]), float(Z[0]))) @ Matrix.Rotation(float(a[0]), 4, "Z") @ Matrix.Rotation(-math.atan(float(g[0])), 4, "Y"); return M @ V(loc), M @ V(tgt)
# ---------------------------------------------------------------- S1: chimney height, rain, tight jet
@shot("S1", 0.0, 2.85)
def s1():
    start("rain"); s = lambda t: 560.0 + 3.2 * t; off = BW.off_main(GD); cars = run("green", lambda t: s(t) + HL, 3, fire=1.0, power=1.0); e = cars[0][0]; glow_cab(e, 1.3)
    camfn(lambda t: (lambda u: (*engine_cam(s(t), off, (9.5 - 0.45 * u, 1.9, 4.35 + 0.45 * u), (3.9, 0.14, 4.22 + 0.12 * u)), 47))(ease(t, 0, 2.85)), fst=5.6); C.focus = lambda t: 4.8
    world((0.0, 1.4, 2.85), 380, 760, poles=True)
# ---------------------------------------------------------------- S3: depot, the rival laughs at the slim chimney
def shed(s0, s1, d0, d1, side=1):
    """brick engine shed beside the line with arched windows, slate roof and smoke vents"""
    br = GW.pbr("shedbrick", "red_brick_03", 1.6, tint="#a88a7c"); sl = GW.pbr("shedslate", "corrugated_iron_02", 1.4, tint="#6d7278"); st = mat("shedstone", "#a59f92", 0.85, grime=0.4); gl = mat("shedglass", "#26333c", 0.12, coat=0.5); ir = mat("shediron", "#2f3438", 0.5, 0.6); a = float(BW.at((s0 + s1) / 2)[3]); L = s1 - s0; W = d1 - d0; c = BW.P((s0 + s1) / 2, (d0 + d1) / 2); z = c.z - 0.9; R = Matrix.Translation((c.x, c.y, z)) @ Matrix.Rotation(a, 4, "Z"); obs = [box("shed", (0, 0, 3.1), (L, W, 6.2), br)]; n = int(L // 5)
    for i in range(n):
        x = -L / 2 + (i + 0.5) * L / n
        for sy in (-1, 1): obs += [box("swin", (x, sy * (W / 2 + 0.01), 3.0), (1.9, 0.08, 3.0), gl), box("ssill", (x, sy * (W / 2 + 0.06), 1.42), (2.3, 0.2, 0.18), st), box("slint", (x, sy * (W / 2 + 0.06), 4.62), (2.3, 0.18, 0.34), st)] + [box("smul", (x + u, sy * (W / 2 + 0.06), 3.0), (0.06, 0.06, 3.0), ir) for u in (-0.62, 0.0, 0.62)] + [box("smul", (x, sy * (W / 2 + 0.06), v), (1.9, 0.06, 0.06), ir) for v in (2.2, 3.0, 3.8)] + [box("spier", (x + L / n / 2, sy * (W / 2 + 0.08), 3.1), (0.5, 0.18, 6.2), br)]
    obs.append(J.loft("sroof", [[V((x, -W / 2 - 0.4, 6.1)), V((x, 0, 8.9)), V((x, W / 2 + 0.4, 6.1))] for x in (-L / 2 - 0.4, L / 2 + 0.4)], [sl], closed=False, crease=10)); obs += [box("svent", (0, 0, 9.0), (L * 0.8, 1.3, 0.9), ir)] + [J.loft("sgab", [[V((x, -W / 2, 6.2)), V((x, 0, 8.8)), V((x, W / 2, 6.2))], [V((x + 0.05, -W / 2, 6.2)), V((x + 0.05, 0, 8.8)), V((x + 0.05, W / 2, 6.2))]], [br], crease=10) for x in (-L / 2, L / 2)]
    for o in obs: o.matrix_world = R @ o.matrix_world
def water_crane(s, d):
    m = mat("wcrane", "#2f5a3a", 0.4, coat=0.4, grime=0.4); p = BW.P(s, d); p.z += BW.FORM; a = float(BW.at(s)[3]); u = V((-math.sin(a), math.cos(a), 0)) * (-1 if d > 0 else 1); tube("wc", p, p + V((0, 0, 3.7)), 0.14, m, n=20); tube("wc2", p + V((0, 0, 3.55)), p + u * 1.9 + V((0, 0, 3.75)), 0.10, m, n=16); tube("wc3", p + u * 1.9 + V((0, 0, 3.75)), p + u * 1.9 + V((0, 0, 2.9)), 0.09, mat("wleather", "#2a2320", 0.8), n=14); J.revolve("wcb", [(0.0, 0.30), (0.10, 0.30), (0.16, 0.2), (0.5, 0.15)], m, n=24, axis="z", c=tuple(p)); J.revolve("wct", [(3.7, 0.16), (3.85, 0.10), (4.0, 0.03)], m, n=20, axis="z", c=tuple(p))
@shot("S3", 7.60, 11.85, "held")
def s3():
    start("dry"); sv, gr = 40.0, 40.0 - 4.4; A = run("silver", lambda t: sv + HS, 1, fire=0.5, power=0.55); B = run("green", lambda t: gr + HL, 1, fire=0.7, power=0.25); offs = BW.off_main(-GD); loc, tgt = engine_cam(sv, offs, (-8.35, 2.45, 3.08), (0.0, 2.05, 3.30)); camkeys([(7.6, loc, tgt, 37)], fst=8.0); C.focus = lambda t: 3.0
    cabin_people(A[0][0], [(1, 0.42, 0.13, True, -22)]); shed(150, 196, -27, -12); water_crane(sv + 40, -6.4)
    world((7.6,), -40, 330, trees=0.8, poles=False, clear=14, keep=lambda x, y, s, d: ~(((s > 140) & (s < 205) & (d < -7) & (d > -31)) | ((np.abs(d) < 11) & (s < 200))))
# ---------------------------------------------------------------- S4: drone, both mail trains wind toward the misty pass
@shot("S4", 11.85, 17.15)
def s4():
    start("rain"); run("green", lambda t: 330 + 9.0 * (t - 11.85), 8, power=1.0); run("silver", lambda t: 362 + 9.0 * (t - 11.85), 8, power=1.0)
    camfn(lambda t: (lambda q: (BW.P(258 + 7.6 * q, 27 - 0.4 * q, 21 + 0.7 * q), BW.P(385 + 8.0 * q, -2.5, 5), 36))(t - 11.85)); world((11.85, 14.5, 17.1), 90, 1250, poles=True, stream=True, stone_scale=0.6, mid=500, far=2400, gfar=520)
# ---------------------------------------------------------------- S5: the silver express pulls ahead on the flat
@shot("S5", 17.15, 19.90)
def s5():
    start("rain"); s = lambda t: 60 + 15.0 * (t - 17.15); A = run("silver", lambda t: s(t) + HS, 6, fire=0.6, power=0.8); run("green", lambda t: s(t) + HL - 21 - 2.6 * (t - 17.15), 5, fire=0.8, power=1.0); offs = BW.off_main(-GD); e = A[0][0]
    cabin_people(e, [(2, 0.95, 0.20, False, 22), (3, 0.34, -0.03, False, 0)]); glow_cab(e, 0.12); camfn(lambda t: (lambda q: (*engine_cam(s(t), offs, (-2.2 + 0.2 * q, 3.30, 3.28), (-9.5, 1.95, 2.80)), 39))(t - 17.15), fst=7.0); C.focus = lambda t: 4.0
    world(np.arange(17.15, 19.95, 0.35), -170, 260, clear=13, trees=0.9, posts=((63, 5.9, 10),))
# ---------------------------------------------------------------- S6a: the climb steepens
@shot("S6a", 19.90, 22.20)
def s6a():
    start("rain"); run("silver", lambda t: 262 + 7.5 * (t - 19.9) - 0.55 * (t - 19.9) ** 2, 7, power=0.9); run("green", lambda t: 254 + 8.0 * (t - 19.9), 7, fire=1.0, power=1.2); camkeys([(19.9, hw(304, 5.9, 0.95), BW.P(262, 0.35, 4.6), 58)], fst=9.0); C.focus = lambda t: lerp(42, 22, (t - 19.9) / 2.3)
    world((19.9,), 60, 420, posts=((291, 6.6, 25),), dens=3)
# ---------------------------------------------------------------- S8 + S12: the siding
SID = (770.0, 62.0, 4.7)
@shot("S8", 26.25, 30.75)
def s8():
    start("rain"); BW.SIDING = SID; q = lambda t: 26.0 * (t - 26.25) / 4.5 * 0.42; s = lambda t: 838 + q(t); A = run("silver", lambda t: s(t) + HS, 6, off=BW.off_siding, dull=True, fire=1.0, power=0.30); e = A[0][0]; blsin().backhead(e, lambda t: 58 + 2 * math.sin(3 * t), dull=True); x = lambda t, l, g: engine_cam(s(t), BW.off_siding, l, g)
    person(5, (e.S["cab"][0] - 0.95, -0.55, e.S["cabz"] - 0.02), 1.72, parent=e.root, glow=0.42); l0, l1 = V((-7.75, 2.62, 3.0)), V((-24.0, 13.0, 9.5)); g0, g1 = V((-4.9, -0.12, 2.50)), V((-3.0, 1.5, 2.0))
    camfn(lambda t: (lambda u: (*x(t, l0.lerp(l1, u), g0.lerp(g1, u)), lerp(44, 30, u)))(ease(t, 28.45, 30.2)), fst=6.0); C.focus = lambda t: lerp(4.4, 26, ease(t, 28.45, 30.2)); world((26.3, 29.2, 30.7), 600, 1150, clear=13, posts=((846, 5.9, 40),))
@shot("S12", 41.75, 46.40, "held")
def s12():
    start("rain"); BW.SIDING = SID; sv = 862.0; A = run("silver", lambda t: sv + HS, 4, off=BW.off_siding, dull=True, fire=0.4, power=0.12); e = A[0][0]; loc, tgt = engine_cam(sv, BW.off_siding, (-8.35, 2.62, 3.10), (0.0, 2.22, 3.55)); camkeys([(41.75, loc, tgt, 37)], fst=9.0); C.focus = lambda t: 3.2
    cabin_people(e, [(6, 0.54, 0.13, True, -20)]); emitter("pass", lambda t: BW.P(1180 + 9 * (t - 41.75), GD, 15.0), kind="jet", power=6.0, r=0.8, dr=1.0, dist=lambda t: 9 * t, speed=lambda t: 9.0, col=(0.98, 0.99, 1.0)); world((41.75,), 640, 1420, clear=13)
# ---------------------------------------------------------------- S10: over the top
@shot("S10", 36.05, 38.15)
def s10():
    start("rain"); run("green", lambda t: 1289 + 13.0 * (t - 36.05), 7, fire=1.0, power=1.4); camkeys([(36.05, hw(1339, 5.7, 0.6), BW.P(1303, 1.7, 5.6), 74)], fst=9.0); C.focus = lambda t: lerp(50, 24, (t - 36.05) / 2.1); world((36.05,), 1120, 1420, dens=3)
# ---------------------------------------------------------------- S14: the sun comes out
@shot("S14", 51.85, 55.60)
def s14():
    start("sun"); run("green", lambda t: 1688 + 10.0 * (t - 51.85), 8, fire=0.6, power=0.9); camfn(lambda t: (lambda q: (BW.P(1766 + 4 * q, 15 + 0.6 * q, 5.6 + 1.5 * q), BW.P(1690 + 9 * q, 1.5, 7.5), 37))(t - 51.85)); world((51.9, 53.7, 55.5), 1360, 1960, stream=True, poles=False, stone_scale=0.6, mid=1650, far=2600, gfar=520, drop=lambda x, y, s, d, H: (s > 1752) & (s < 1800) & (d > 6) & (d < 26))   # no tree in the way of the rising camera

# ----------------------------------------------------------------
def make(name):
    import blsinside                                      # registers the interior shots
    K.C.t0 = time.time(); fn, t0, t1, mode, fps = SHOTS[name]; fn(); return dict(t0=t0, t1=t1, mode=mode, fps=fps)
def grab(path, png=True):
    """render the current scene: picture (view transform applied) + distance (m, float16) to <path>.png/.npz"""
    import OpenEXR
    sc = C.sc; r = sc.render; bpy.ops.render.render(write_still=False); im = bpy.data.images["Render Result"]; q = r.image_settings; q.media_type = "IMAGE"; q.file_format = "PNG"; q.color_depth = "8"; q.color_mode = "RGBA" if r.film_transparent else "RGB"; q.compression = 15; im.save_render(path + ".png", scene=sc); q.media_type = "MULTI_LAYER_IMAGE"; q.file_format = "OPEN_EXR_MULTILAYER"; q.color_depth = "32"; im.save_render(path + ".exr", scene=sc)
    f = OpenEXR.File(path + ".exr"); p = [p for p in f.parts if "Mist" in p.name()][0]; a = list(p.channels.values())[0].pixels * K.MIST; np.savez_compressed(path + ".npz", z=np.asarray(a, np.float16)); os.remove(path + ".exr"); q.media_type = "IMAGE"
def main():
    out, name, times = sys.argv[1], sys.argv[2], [float(v) for v in sys.argv[3:]]; os.makedirs(out, exist_ok=True); T = time.time(); S = make(name); times = times or [(S["t0"] + S["t1"]) / 2]; print("BUILD", round(time.time() - T, 1), "s", flush=True)
    json.dump(dict(name=name, emit=K.meta(S["t0"], S["t1"]), look=C.look, frames={f"{t:07.3f}": camjson(t) for t in times}), open(f"{out}/{name}.json", "w"))
    for t in times: pose(t); bpy.context.view_layer.update(); grab(f"{out}/{name}_{t:07.3f}"); print("DONE", name, t, round(time.time() - T, 1), "s", flush=True)
if __name__ == "__main__": main()
