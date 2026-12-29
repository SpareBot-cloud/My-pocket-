# Animated Blender shots of the mountain rack-railway Short (plan: 02-videos/pilatus/PLAN.md). Every frame is a pure function of voice time t.
# usage: python pilatusshots.py <ABS outdir> <shot> t0 t1 step | t t t      env PCT SMP MB FPS   (loop: kfrun.py)
import os, sys, math, random, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, bmesh
import numpy as np
from mathutils import Vector, Matrix
import jetscene as JS, jet as J, pilatus as P, pilatusworld as PW, pilatuspeople as PP, kfrun
from jet import V, mat, box, tube, lin
from pilatusworld import T as W, smooth
JS.PH = os.path.expanduser("~/.cache/pil_ph")

class C: pass                                            # what a shot's build() leaves for its pose()
def ease(t, a, b): return smooth((t - a) / (b - a))
def lerp(a, b, k): return V(a).lerp(V(b), k)
def look(loc, tgt, lens=None, fst=None, track=True):
    """move the one camera of the shot; numbers in the TRACK frame unless track=False"""
    l, g = (W(loc), W(tgt)) if track else (V(loc), V(tgt)); cam = C.cam; cam.location = l; cam.rotation_euler = (g - l).to_track_quat("-Z", "Y").to_euler()
    if lens: cam.data.lens = lens
    if fst: cam.data.dof.use_dof = True; cam.data.dof.aperture_fstop = fst; cam.data.dof.focus_distance = (g - l).length
def start(az=75, **kw):
    C.sc = JS.setup(int(os.environ.get("PCT", "35")), int(os.environ.get("SMP", "14")), 1080, 1920); C.sc.render.use_persistent_data = True; C.sun = PW.light(az, **kw); return C.sc
def set_at(root, s, lift=0.0, roll=0.0): root.matrix_world = PW.M_TRACK @ Matrix.Translation((s, 0, lift)) @ Matrix.Rotation(roll, 4, "X")
def lamp(loc, tgt, energy, size, color=(1, 0.95, 0.88), track=True, gloss=True):
    ld = bpy.data.lights.new("fill", "AREA"); ld.energy = energy; ld.size = size; ld.color = color; o = PW.link(bpy.data.objects.new("fill", ld)); l, g = (W(loc), W(tgt)) if track else (V(loc), V(tgt)); o.location = l; o.rotation_euler = (g - l).to_track_quat("-Z", "Y").to_euler(); o.visible_camera = False; o.visible_glossy = gloss; return o

# ---------- sparks: short glowing streaks on ballistic paths ----------
def sparks_build(n=46):
    m = mat("spark", "#ffd9a0", 0.3, 0.0, emit="#ffb24a", estr=40.0); C.sp = []
    for i in range(n): o = box("spark", (0, 0, 0), (1, 1, 1), m); C.sp.append(o)
def sparks_pose(t, bursts, seed=5):
    """bursts = [(time, origin in the track frame, strength)]"""
    for i, o in enumerate(C.sp):
        t0, org, k = bursts[i % len(bursts)]; r = random.Random(seed * 1000 + i); life = r.uniform(0.16, 0.42); a = t - t0 - r.uniform(0, 0.10)
        if not 0 < a < life: o.scale = (1e-5,) * 3; o.location = (0, 0, -999); continue
        v = V((r.uniform(-1.6, 0.2), r.uniform(-1.1, 1.1), r.uniform(0.3, 1.9))) * k; p = V(org) + v * a + V((0, 0, -4.9 * a * a)); d = v + V((0, 0, -9.8 * a)); L = 0.010 + 0.012 * d.length * (1 - a / life)
        o.matrix_world = PW.M_TRACK @ Matrix.LocRotScale(p, d.to_track_quat("X", "Z"), V((L, 0.0016, 0.0016)))

# ---------- people ----------
OLD_FLOOR, NEW_FLOOR = 0.70, 0.645
def crew(rows, **kw):
    """rows = [(picture, x, y, floor)] in the car's frame; crew_pose() keeps them standing in the moving car"""
    C.crew = [(PP.card(i, anim=i in (2, 5), **kw), (x, y, f)) for i, x, y, f in rows]
def crew_pose(t):
    for o, p in C.crew: PP.aboard(o, C.car, p, C.cam)
    PP.frame(t)
def at_window(i, x, y, floor=OLD_FLOOR): return (i, x + LEANX(floor), y, floor)
LEANX = lambda h: h * P.LEAN                              # the old car's posts lean back up the hill: plumb in the real world

# ---------- A: the old red car climbs past ----------
A_V = 3.4
def build_A():
    start(80); PW.cliff(-34, 46, 48, 0.26); PW.below(-34, 46, 55, 0.3); PW.wall(-34, 46); PW.masts(-32, 46); PW.valley(); PW.place(P.track(-38, 50).root); C.car = P.classic_car(); C.cam = JS.camera((0, 0, 0), (1, 0, 0), lens=34, fstop=6.0); cam_A(0.7); PW.dress(C.sc, C.cam); old_crew()
def old_crew(worry=False):
    crew([at_window(1 if worry else 0, 9.70, 0.50), at_window(7 if worry else 3, 7.55, 0.84, 0.92), at_window(8 if worry else 4, 5.95, 0.84, 0.92), at_window(6, 4.35, 0.84, 0.92), at_window(7 if worry else 5, 2.75, 0.84, 0.92)], h=1.68, glow=1.5)
def cam_A(t): look((21.5 - 0.4 * t, 9.5, 0.6 + 0.1 * t), (8.2 + 1.6 * t, 0.0, 1.2), 44, 8.0)
def pose_A(shot, t): s = A_V * t; set_at(C.car.root, s, 0.003 * math.sin(t * 31)); P.drive(C.car, s); cam_A(t); crew_pose(t)

# ---------- G: under the nose, the gears strain ----------
def build_G():
    start(95, strength=1.2); PW.cliff(-8, 26, 20, 0.22); PW.below(-8, 26, 14, 0.24); PW.wall(-8, 26); PW.place(P.track(-9, 30).root); C.car = P.classic_car(); C.cam = JS.camera((0, 0, 0), (1, 0, 0), lens=34, fstop=6.0); cam_G(2.0); sparks_build(); PW.dress(C.sc, C.cam); lamp((-0.7, 1.1, 0.55), (1.1, 0.1, 0.06), 75, 0.7); lamp((-0.5, -1.1, 0.45), (1.1, 0, 0.1), 80, 0.7, (0.75, 0.86, 1.0)); lamp((1.9, 0.0, 0.32), (1.0, 0, 0.05), 14, 0.35, (1.0, 0.75, 0.45))
def cam_G(t): k = ease(t, 1.45, 2.75); look(lerp((-1.05, 0.52, 0.46), (0.12, 0.27, 0.27), k), lerp((1.12, 0.0, 0.27), (1.12, 0.02, 0.10), k), 36, 7.0)
def pose_G(shot, t):
    j = 0.006 * max(0.0, math.sin((t - 1.51) * 42)) * ease(t, 1.9, 2.1) * (1 - ease(t, 2.55, 2.75)); s = 0.16 * (t - 1.51) - 0.012 * ease(t, 2.02, 2.08) + 0.012 * ease(t, 2.3, 2.5); set_at(C.car.root, s, j); P.drive(C.car, s); cam_G(t)
    sparks_pose(t, [(2.03, (s + 1.05, 0.10, 0.08), 1.0), (2.20, (s + 1.05, -0.10, 0.08), 0.8), (2.38, (s + 1.05, 0.10, 0.08), 0.9)])

# ---------- C / D: the ordinary upright gear, first on an easy grade, then climbing out on the steep line ----------
_LIFT = None
def climb_lift(dx):
    """lowest height at which the upright gear, held from turning and pushed dx down the hill, just rests on the rungs (from a shapely contact sweep)"""
    global _LIFT
    if _LIFT is None:
        from shapely.geometry import Polygon, Point
        from shapely import affinity
        from shapely.ops import unary_union
        g = Polygon(P.upright_outline()); rungs = unary_union([Point(k * P.LAD_P, 0).buffer(0.0195, 32) for k in range(-7, 8)]); tab = []
        for i in range(41):
            x = -P.LAD_P * i / 40; lo, hi = 0.0, 0.06
            for _ in range(12):
                mid = 0.5 * (lo + hi)
                if affinity.translate(g, x, P.LAD_R + mid).intersection(rungs).area > 1e-7: lo = mid
                else: hi = mid
            tab.append(hi)
        _LIFT = tab
    f = (-dx / P.LAD_P) % 1.0 * 40; i = int(f); return _LIFT[i] + (_LIFT[min(40, i + 1)] - _LIFT[i]) * (f - i)
def build_C():
    start(70); PW.cliff(-10, 30, 24, 0.22); PW.below(-10, 30, 16, 0.24); PW.wall(-10, 30); PW.place(P.ladder_track(-11, 33).root); C.car = P.upright_gear(0.0); C.carbody = cradle(); C.cam = JS.camera((0, 0, 0), (1, 0, 0), lens=40, fstop=6.0); sparks_build(60); cam_C(7.0, 0.3); PW.dress(C.sc, C.cam); lamp((-0.8, 1.6, 1.0), (0.4, 0, 0.3), 40, 0.7, gloss=False); lamp((0.2, 1.3, -0.05), (0.5, -0.1, 0.6), 22, 0.8, (0.85, 0.92, 1.0))
def cradle():
    """the lower edge of an old green mountain locomotive that carries the gear: one hanger arm on our side, a full frame plate behind, green tank above"""
    K = P.Kit("cradle"); U, G_ = P.UNDER(), P.GREYF(); GR = mat("loco_green", "#1c5a34", 0.55, 0.0, coat=0.15, coat_rough=0.4, grime=0.5); RD = mat("loco_line", "#b3201a", 0.35, 0.0, coat=0.5); zc = 0.012 + P.LAD_R
    K(P.panel("arm", P.fillet([(-0.10, zc - 0.13), (0.10, zc - 0.13), (0.15, 0.86), (-0.15, 0.86)], [.09, .09, .02, .02]), [], G_, 0.030, P.frame3((0, 0.20, 0), (1, 0, 0), (0, 0, 1), (0, 1, 0)), bevel=0.005))
    K(P.panel("plate", P.fillet([(-1.5, 0.46), (1.5, 0.46), (1.5, 0.90), (-1.5, 0.90)], .05), [], U, 0.022, P.frame3((0, -0.30, 0), (1, 0, 0), (0, 0, 1), (0, -1, 0)), bevel=0.004)); K(P.panel("arm2", P.fillet([(-0.12, zc - 0.13), (0.12, zc - 0.13), (0.22, 0.86), (-0.22, 0.86)], [.09, .09, .02, .02]), [], U, 0.03, P.frame3((0, -0.20, 0), (1, 0, 0), (0, 0, 1), (0, -1, 0)), bevel=0.005))
    for sy in (-1, 1): K(P.revolve("crb", [(sy * 0.21, 0.045), (sy * 0.21, 0.092), (sy * 0.25, 0.086), (sy * 0.26, 0.05)], U, n=36, axis="y", c=(0, 0, zc), close=True, crease=30.0))
    bm = bmesh.new(); [P.cyl(bm, (0.072 * math.cos(math.pi * k / 3), 0.256, zc + 0.072 * math.sin(math.pi * k / 3)), 0.009, 0.014, 6, "Y") for k in range(6)]; [P.cyl(bm, (-1.4 + 0.14 * k, 0.505, 0.90), 0.012, 0.016, 12, "Y") for k in range(21)]; K(P.finish("crn", bm, [G_], crease=30.0))
    K(box("sill", (0, 0, 0.90), (3.0, 1.0, 0.08), U, bevel=0.012)); K(box("tank", (0, 0, 1.50), (2.9, 0.94, 1.10), GR, bevel=0.03)); K(box("line", (0, 0.474, 0.99), (2.8, 0.006, 0.022), RD)); K(box("line2", (0, 0, 0.955), (2.94, 0.98, 0.03), RD, bevel=0.005))
    for x in (-1.25, 1.25): e = P.axle(K, x, "cwheel")
    return K
def gear_state(t):
    """(distance along the rail, turn of the gear in metres of rail, lift)"""
    v = 0.22; s1 = v * (9.80 - 5.93)
    if t < 9.80: s = v * (t - 5.93); return s, s, 0.0
    if t < 10.45: k = ease(t, 9.80, 10.45); dx = -0.050 * k; return s1 + dx, s1, climb_lift(dx)                  # held from turning, the rungs shove it up and out
    u = t - 10.45; dx = -0.050 - 0.55 * u - 0.9 * u * u; return s1 + dx, s1, climb_lift(dx)                       # then it skips back down, tooth over tooth
def cam_C(t, s):
    if t < 8.85: k = ease(t, 5.9, 8.9); look(lerp((s - 1.45, 1.75, 0.66), (s - 1.05, 1.45, 0.44), k), (s + 0.04, 0.0, 0.42), 44, 6.0)
    else: k = ease(t, 8.85, 10.3); look(lerp((-0.55, 1.75, 0.60), (-0.05, 1.32, 0.74), k), lerp((0.80, 0.0, 0.34), (0.80, 0.0, 0.20), k), 44, 6.0)
def pose_C(shot, t):
    s, turn, lift = gear_state(t); set_at(C.car.root, s, lift); C.car.gears[0].rotation_euler = (0, turn / P.LAD_R, 0); set_at(C.carbody.root, s, lift); [setattr(w, 'rotation_euler', (0, s / P.WHEEL_R, 0)) for w in C.carbody.wheels]; cam_C(t, s)
    sparks_pose(t, [(9.95 + 0.0, (s, 0.04, 0.03), 0.8), (10.40, (s, -0.04, 0.03), 1.1), (10.62, (s, 0.04, 0.03), 1.2), (10.80, (s, 0.0, 0.03), 1.3)])

# ---------- H: two flat gears close in from the sides and roll uphill ----------
def build_H():
    start(95); PW.cliff(-8, 26, 20, 0.22); PW.below(-8, 26, 14, 0.24); PW.wall(-8, 26); PW.place(P.track(-9, 30).root); C.car = P.gearset(0.0, housing=False); C.cam = JS.camera((0, 0, 0), (1, 0, 0), lens=38, fstop=7.0); cam_H(16.5, 0.2); PW.dress(C.sc, C.cam); lamp((-1.3, 0.9, 1.3), (0.1, 0, 0.05), 55, 0.8); lamp((0.9, -1.2, 0.9), (0.1, 0, 0.05), 30, 0.6, (0.75, 0.86, 1.0))
def h_s(t): return 0.42 * max(0.0, t - 16.62) ** 2 / (0.5 + max(0.0, t - 16.62))
def cam_H(t, s): k = ease(t, 15.3, 18.4); look((s - 1.02 + 0.10 * k, 0.40 - 0.28 * k, 0.62 - 0.10 * k), (s + 0.05, 0.0, 0.08), 36, 8.0)
def pose_H(shot, t):
    s = h_s(t); gap = 0.20 * (1 - ease(t, 15.40, 16.50)); set_at(C.car.root, s); P.drive(C.car, s); cam_H(t, s)
    for e in C.car.gears: e.location.y = e["side"] * (P.GEAR_Y + gap)

# ---------- I: the guide disc catches under the toothed rail ----------
def build_I():
    start(120, strength=1.3); PW.cliff(-8, 26, 20, 0.22); PW.below(-8, 26, 14, 0.24); PW.wall(-8, 26); PW.place(P.track(-9, 30).root); C.car = P.classic_car(); C.cam = JS.camera((0, 0, 0), (1, 0, 0), lens=60, fstop=9.0); cam_I(22.5); sparks_build(30); PW.dress(C.sc, C.cam)
    lamp((-0.05, 0.62, 0.32), (1.0, 0.12, 0.05), 45, 0.35); lamp((-0.3, -0.5, 0.6), (1.1, 0.0, 0.06), 60, 0.5, (0.72, 0.85, 1.0)); lamp((1.75, 0.18, 0.20), (1.0, 0.12, 0.04), 8, 0.22, (1.0, 0.72, 0.42)); lamp((0.60, 0.24, 0.0), (1.05, 0.11, 0.045), 5.0, 0.12, (0.8, 0.9, 1.0))
def i_lift(t):
    """gusts try to lift the car; the disc allows only the 9 mm of play and then holds it"""
    top = P.Z_RACK[0] - P.Z_DISC[1] - 0.0004; return top * (0.55 * math.exp(-((t - 21.60) / 0.10) ** 2) + ease(t, 21.98, 22.10) * (1 - 0.18 * math.exp(-(t - 22.10) * 9) * abs(math.sin((t - 22.10) * 26)) if t > 22.10 else 1.0) * (1 - ease(t, 23.35, 23.6)))
def cam_I(t): k = ease(t, 21.25, 22.6); look(lerp((0.02, 0.44, 0.24), (0.69, 0.205, 0.037), k), lerp((1.05, 0.13, 0.09), (1.10, 0.122, 0.049), k), 40 + 5 * k, 11.0)
def pose_I(shot, t): s = 0.03 * (t - 21.28); set_at(C.car.root, s, i_lift(t)); P.drive(C.car, s); cam_I(t); sparks_pose(t, [(22.09, (s + 1.05, 0.09, 0.047), 0.5)])

# ---------- B: the whole mountain, then the slope board beside the rails ----------
def build_B():
    start(62); PW.cliff(-70, 60, 75, 0.36); PW.below(-70, 60, 90, 0.4); PW.wall(-70, 60); PW.masts(-68, 60); PW.valley(); PW.place(P.track(-80, 70).root); C.car = P.modern_car() if C.shot == "L" else P.classic_car(); C.cam = JS.camera((0, 0, 0), (1, 0, 0), lens=30, fstop=8.0); C.cam.data.dof.use_dof = False; (cam_L if C.shot == "L" else cam_B)(3.4); PW.dress(C.sc, C.cam, near=90, rocks=420); PW.firs(C.cam)
    if C.shot == "L": new_crew()
def cam_B(t): k = ease(t, 2.7, 4.6); look(lerp((36, 25, PW.zt(36) - 3.5), (32, 22, PW.zt(32) - 6.0), k), lerp((-6, 4.5, PW.zt(-6) + 1.0), (-3, 4.0, PW.zt(-3) + 1.5), k), 36, track=False)      # from under the plane of the line, or the far, lower end reads as the higher one
def pose_B(shot, t): s = -2 + 3.4 * (t - 2.76); set_at(C.car.root, s); P.drive(C.car, s); cam_B(t)
def cam_L(t): look((27.0, 15.5, PW.zt(27) - 4.6), (5.5, 1.0, PW.zt(5.5) + 3.6), 36, track=False)
def pose_L(shot, t): s = 4.0 + 3.0 * (min(t, 29.90) - 29.45); set_at(C.car.root, s); P.drive(C.car, s); cam_L(t); crew_pose(t)                       # frozen from 29.90 on: the engine holds that frame
def slope_board(s=3.0, y=1.02):
    """white enamel gradient board on an iron post, plumb beside the sloping rails; the arm under it lies along the real 48 % line"""
    K = P.Kit("board"); PO = mat("postiron", "#3b4044", 0.5, 0.6, grime=0.4); EN = mat("enamel", "#f3f1ea", 0.12, 0.0, coat=0.8, grime=0.18); BK = mat("enblack", "#111213", 0.25, 0.0, coat=0.5); b = W((s, y, -0.2)); o = lambda x, z, d=0.0: V((b.x + x, b.y + d, b.z + z))
    K(tube("post", o(0, -0.3), o(0, 1.62), 0.030, PO, n=16), tube("cap", o(0, 1.62), o(0, 1.66), 0.036, PO, n=16, r2=0.01)); F = P.frame3(o(0, 1.22, 0.045), (-1, 0, 0), (0, 0, 1), (0, 1, 0)); w, h = 0.36, 0.17
    K(P.panel("en", P.fillet([(-w, -h), (w, -h), (w, h), (-w, h)], .035), [], EN, 0.014, F, bevel=0.004)); K(P.panel("enb", P.fillet([(-w + .018, -h + .018), (w - .018, -h + .018), (w - .018, h - .018), (-w + .018, h - .018)], .025), [P.fillet([(-w + .032, -h + .032), (w - .032, -h + .032), (w - .032, h - .032), (-w + .032, h - .032)], .02)], BK, 0.002, F @ Matrix.Translation((0, 0, 0.008))))
    K(P.text("ent", "48%", 0.235, BK, F @ Matrix.Translation((0, -0.002, 0.008)))); L_ = 0.62; a = P.SLOPE
    K(P.panel("arm", P.fillet([(-L_, -.035), (L_ - .10, -.035), (L_, 0), (L_ - .10, .035), (-L_, .035)], .008), [], EN, 0.012, P.frame3(o(0, 0.86, 0.045), (math.cos(a), 0, math.sin(a)), (-math.sin(a), 0, math.cos(a)), (0, -1, 0)), bevel=0.003)); [K(tube("bolt", o(0, z, 0.03), o(0, z, 0.062), 0.010, PO, n=8)) for z in (0.86,)]; return K
def build_B2():
    start(80); PW.cliff(-12, 40, 40, 0.24); PW.below(-12, 40, 30, 0.26); PW.wall(-12, 40); PW.masts(-12, 40); PW.valley(); PW.place(P.track(-14, 44).root); C.car = P.classic_car(); slope_board(); C.cam = JS.camera((0, 0, 0), (1, 0, 0), lens=40, fstop=5.0); cam_B2(5.0); PW.dress(C.sc, C.cam); old_crew()
def cam_B2(t): k = ease(t, 4.35, 5.9); look(lerp((0.7, 4.7, 1.2), (1.0, 3.9, 1.0), k), lerp((3.5, 0.6, 1.35), (3.5, 0.7, 1.10), k), 40, 5.0)
def pose_B2(shot, t): s = -13.5 + 3.4 * (t - 4.42) + 9.0; set_at(C.car.root, s + 5.5); P.drive(C.car, s + 5.5); cam_B2(t); crew_pose(t)

# ---------- W: the gale on the exposed ridge ----------
def build_W():
    start(150, strength=0.95, energy=0.8, sky="kloofendal_overcast_puresky"); PW.below(-30, 60, 60, 0.3); PW.wall(-30, 60); PW.masts(-30, 60); PW.valley(); PW.place(P.track(-34, 66).root); C.car = P.classic_car(); o = bpy.data.objects["below"]; q = o.copy(); q.name = "back"; q.scale = (1, -1, 1); PW.link(q)
    w = bpy.data.objects["wallface"].copy(); w.scale = (1, -1, 1); PW.link(w); C.cam = JS.camera((0, 0, 0), (1, 0, 0), lens=34, fstop=8.0); cam_W(19.8); m = mat("snowstreak", "#ffffff", 0.9, 0.0, emit="#dfe8f2", estr=0.9, alpha=0.55); C.fl = []; rng = random.Random(9)
    me = box("flk", (0, 0, 0), (1, 1, 1), m).data
    for i in range(700): f = PW.link(bpy.data.objects.new("flk", me)); f.visible_shadow = False; C.fl.append((f, rng.uniform(-9, 26), rng.uniform(0, 34), rng.uniform(-3, 13), rng.uniform(15, 24), rng.uniform(.6, 1.6)))
    PW.dress(C.sc, C.cam, rocks=60); old_crew(True)
def cam_W(t): k = ease(t, 18.3, 21.3); look(lerp((22.5, 8.6, 0.2), (20.0, 7.4, 0.5), k), lerp((9.0, 0, 1.9), (9.4, 0, 1.8), k), 36, 9.0)
def gust(t): return 0.35 + 0.65 * max(0.0, math.sin((t - 18.5) * 2.6)) ** 1.5 * ease(t, 18.45, 19.2)
def pose_W(shot, t):
    s = 4.0 + 1.1 * (t - 18.41); g = gust(t); set_at(C.car.root, s, 0.004 * g, math.radians(-1.25 * g + 0.22 * g * math.sin(t * 19))); P.drive(C.car, s); cam_W(t); crew_pose(t)
    for f, x, y0, z, v, k in C.fl:                                                                                   # wind blows from the rock side out over the valley
        y = (y0 + v * (t - 18)) % 34 - 17; p = V((x, y, PW.zt(x) + z - 0.05 * y)); f.matrix_world = Matrix.LocRotScale(p, V((0.05, 1.0, -0.06)).to_track_quat("X", "Z"), V((0.30 * k, 0.010 * k, 0.010 * k)))

# ---------- E / F: Locher's workshop; the bench model tips over, teeth sideways ----------
def build_E():
    import pilatuswork as WK
    C.sc = JS.setup(int(os.environ.get("PCT", "35")), int(os.environ.get("SMP", "14")), 1080, 1920); C.sc.render.use_persistent_data = True; C.sc.cycles.max_bounces = 5; WK.room(float(os.environ.get("AZ", "0"))); WK.lights(); WK.bench_props(); C.piv, C.gr = WK.bench_model(); C.cam = JS.camera((0, 0, 0), (1, 0, 0), lens=32, fstop=5.0)
def tip(t): k = ease(t, 13.95, 14.85); return k + 0.035 * math.sin(max(0.0, t - 14.85) * 16) * math.exp(-max(0.0, t - 14.85) * 7) * (t > 14.85)
def pose_E(shot, t):
    C.piv.rotation_euler = (math.radians(-90) * tip(t), 0, 0); C.gr.rotation_euler = (0, math.pi / 2 - math.pi / 15, 0)               # tooth in a gap (shapely: 0 overlap, 1.3 mm gap); it cannot turn while the bar stands still
    if shot == "E": k = ease(t, 11.0, 13.6); look(lerp((0.44, -1.50, 1.70), (0.26, -1.15, 1.66), k), lerp((-0.18, 1.5, 1.24), (-0.22, 1.5, 1.32), k), 44, 5.6, track=False)
    else: k = ease(t, 13.6, 15.2); look(lerp((0.42, -0.55, 1.66), (0.26, 0.02, 2.02), k), lerp((0.06, 0.80, 1.30), (0.06, 0.90, 1.18), k), 36, 5.6, track=False)

# ---------- J / K: the 2023 train comes up through the 1889 gate-house into the summit station ----------
def build_J():
    import pilatustop as TP
    start(48); PW.cliff(-30, 58, 40, 0.30); PW.below(-30, 58, 60, 0.34); PW.wall(-30, 58); PW.masts(-32, 12); PW.valley(); PW.place(P.track(-34, 47.6).root); TP.gatehouse(); TP.platform(); C.flag = TP.flag(); C.car = P.modern_car(); C.cam = JS.camera((0, 0, 0), (1, 0, 0), lens=30, fstop=8.0); C.TP = TP
    (cam_J if C.shot == "J" else cam_K)(25.3 if C.shot == "J" else 28.0); PW.dress(C.sc, C.cam, rocks=80); new_crew()
    C.wait = [(PP.card(i, h, anim=i in (2, 5)), V((x, y, TP.tread(x)))) for i, h, x, y in (((3, 1.74, 21.9, 3.0), (5, 1.70, 22.8, 2.65)) if C.shot == "J" else ((2, 1.72, 34.3, 2.6), (4, 1.70, 33.0, 2.75), (5, 1.74, 24.9, 2.7), (3, 1.72, 23.7, 2.75)))]
def new_crew(): crew([(i, 1.05 + 1.88 * k + 0.6, 0.72, NEW_FLOOR) for k, i in enumerate((4, 3, 2, 6, 5, 3))], h=1.70, glow=2.6)
def s_top(t): return 4.2 + 3.0 * (t - 23.72) if t < 27.6 else 4.2 + 3.0 * 3.88 + 3.0 * 0.9 * (1 - math.exp(-(t - 27.6) / 0.9))      # rolls in, then eases to a stop
def cam_J(t): x = 29.5; k = ease(t, 24.9, 26.3); look(lerp((x, 2.9, PW.zt(x) + 2.3), (x + .8, 3.0, PW.zt(x) + 2.5), k), lerp((18.0, 0.2, PW.zt(18) + 6.4), (18.5, 0.4, PW.zt(18) + 2.9), k), 30, 8.0, track=False)
def cam_K(t): x = 41.0; k = ease(t, 26.3, 29.3); look(lerp((x - 3, 7.4, PW.zt(x - 3) + 1.3), (x - 2, 8.6, PW.zt(x - 2) + 1.7), k), lerp((25.5, 0.8, PW.zt(25.5) + 2.3), (26.0, 1.2, PW.zt(26) + 2.5), k), 32, 9.0, track=False)
def pose_J(shot, t): s = s_top(t); set_at(C.car.root, s); P.drive(C.car, s); C.TP.flag_pose(C.flag, t); (cam_J if shot == "J" else cam_K)(t); crew_pose(t); [PP.face(o, p, C.cam.location) for o, p in C.wait]

SHOTS = {"L": (build_B, pose_L, 29.9), "J": (build_J, pose_J, 25.4), "K": (build_J, pose_J, 28.2), "E": (build_E, pose_E, 12.0), "F": (build_E, pose_E, 14.4), "B": (build_B, pose_B, 3.4), "B2": (build_B2, pose_B2, 5.2), "W": (build_W, pose_W, 19.6), "A": (build_A, pose_A, 0.7), "G": (build_G, pose_G, 2.3), "C": (build_C, pose_C, 7.4), "D": (build_C, pose_C, 10.4), "H": (build_H, pose_H, 17.2), "I": (build_I, pose_I, 22.6)}
if __name__ == "__main__":
    out, shot = sys.argv[1], sys.argv[2]; T0 = time.time(); b, pose, ref = SHOTS[shot]; C.shot = shot; b(); print("BUILD", round(time.time() - T0, 1), "s", flush=True)
    kfrun.run(out, shot, sys.argv[3:] or [str(ref)], pose, C.sc, int(os.environ.get("MB", "1")), T0, cam_json=True, fg=shot in "EF" and bool(os.environ.get("FG")))
