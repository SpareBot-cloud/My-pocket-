# World shots of the kingfisher Short (Style V1.2, Cycles CPU). t = story time (s, trimmed voice track); every frame is a pure function of t.
# X hook (blast from the empty exit portal) | A train into the entrance | E train rushes at the entrance | V village | P villagers at the wall | T train blasts past | D depot (beaked train, tape) | F finale
# usage: python kfshots.py <outdir> <shot> <t0> [t1 ...]  |  <t0> <t1> step      env PCT (75), SMP (12), MB (2), FPS (15), TREES, REDO
import sys, os, math, json, time, random
import bpy
from mathutils import Vector
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import jetscene as JS, jet as J, spray as SP
import kfscene as S, kfworld as W, kffx as FX, kftrain as KT
from kfworld import X_IN, X_OUT, TRACK_Y, FLOOR

PCT = int(os.environ.get("PCT", "75")); SMP = int(os.environ.get("SMP", "12")); K = int(os.environ.get("MB", "2")); TREES = int(os.environ.get("TREES", "900"))
class Ctx: pass
C = Ctx()
def ss(a, b, x): x = min(1.0, max(0.0, (x - a) / (b - a))); return x * x * (3 - 2 * x)
def gz(x, y): return float(W.ground_h(x, y))
SPEED = 78.0                                                           # m/s on the open line (about 280 km/h)

def camera(loc, tgt, lens, fstop=5.6, focus=None):
    cam = C.cam; cam.location = Vector(loc); cam.rotation_euler = (Vector(tgt) - cam.location).to_track_quat("-Z", "Y").to_euler(); cam.data.lens = lens
    cam.data.dof.use_dof = fstop is not None
    if fstop: cam.data.dof.aperture_fstop = fstop; cam.data.dof.focus_distance = max(0.5, focus if focus else (Vector(tgt) - Vector(loc)).length)

def base(sun_az, exit_side=True, entrance_side=True, cam0=None, lens=35.0, west=False, village=True, trees=TREES):
    C.sc, C.sun = S.common(PCT, SMP, sun_az=float(os.environ.get("SUNAZ", str(sun_az)))); S.core(exit_side=exit_side, entrance_side=entrance_side)
    loc, tgt = cam0; S.village(loc, tree_n=trees, with_houses=village, west=west)
    JS.camera(loc, tgt, lens=lens); C.cam = C.sc.camera

def dike(x, y, along=14.0, wdt=5.0):
    import kfvillage as VL
    VL.road(x - along / 2, y, x + along / 2, y, wdt, "dike_%d_%d" % (x, y), z=-7.95)

def village_trees(cam, n=160, seed=11, shrubs=False):
    import kfvillage as VL
    lib = VL.card_library()
    VL.scatter(lib, cam, n, lambda x, y: 150 < x < 420 and -170 < y < -64 and not (abs(y + 61) < 4), seed=seed, hmin=7, hmax=14, kinds=("pine_tree_01", "fir_tree_01"), slope_max=0.5, dist=(12.0, 400.0), minh=-9.0)
    if shrubs: VL.scatter(lib, cam, int(n * 1.5), lambda x, y: 140 < x < 440 and -170 < y < -64 and not (abs(y + 61) < 4), seed=seed + 1, hmin=2.0, hmax=4.5, kinds=("shrub_01", "shrub_02"), slope_max=0.5, dist=(8.0, 300.0), minh=-9.0)

def bridge(x):
    """a plain concrete road overbridge across the line: deck 9 m up, the camera stands at its west edge behind the parapet"""
    cm = W.concrete("#b4b1a9", 3.0)
    W.box("ob_deck", (x, 0, 9.4), (7.0, 24.0, 0.9), cm); W.box("ob_par", (x - 3.4, 0, 10.45), (0.3, 24.0, 1.1), cm); W.box("ob_par2", (x + 3.4, 0, 10.45), (0.3, 24.0, 1.1), cm)
    for sy in (-1, 1): W.box("ob_pier", (x, sy * 9.4, 0.5), (3.0, 1.8, 17.0), cm)

def put_train(kind, ncars, nose_x, y=TRACK_Y, z=0.0, name="tr", tail=False):
    if not hasattr(C, "tr"): C.tr = {}
    if name not in C.tr: C.tr[name] = KT.shinkansen(kind, ncars, tail=tail, name=name)
    KT.place(C.tr[name], nose_x, y, z, 0.0); return C.tr[name]

# ---------------------------------------------------------------- X: the hook / the boom (the camera sits on the farm dike 330 m from the tunnel mouth)
X_MOUTH = (X_OUT + 1.0, 2.15, 3.0); VILL = (421.8, -32.9); GZ_X = -7.9
def cam_X(t):
    k = ss(0.0, 2.6, t)
    return (430.0 - 2.5 * k, -34.0, GZ_X + 1.75), (112.0, 1.0, 4.0 + 0.8 * k), 100.0
def anchors_X(): return {"feet": [VILL[0], VILL[1], GZ_X], "up": [0, 0, 1]}
def build_X():
    loc, tgt, lens = cam_X(0.0); base(-40.0, entrance_side=False, cam0=(loc, tgt), lens=lens)
    C.dust = SP.Puffs("dust", 150, "#cfc3ad"); C.puff2 = SP.Puffs("dst2", 100, "#e6e0d4")
    C.flock = FX.Flock(26, (X_OUT - 8.0, 6.0, 14.0), seed=5, spread=22.0, fly_to=(0.5, -0.8, 0.35), speed=(9.0, 15.0), t0=0.87)
def pose_X(shot, t):
    loc, tgt, lens = cam_X(t); camera(loc, tgt, lens); t0 = 0.87
    C.dust.show(FX.burst_parts(t, t0, X_MOUTH, aim=(1.0, -0.07, 0.1), n=150, life=2.8, speed=62.0, size0=6.0, size1=34.0, seed=4, alpha=1.0, spread=0.45, lift=2.2), loc)
    C.puff2.show(FX.burst_parts(t, t0 + 0.05, X_MOUTH, aim=(1.0, -0.04, 0.12), n=100, life=2.0, speed=48.0, size0=5.0, size1=22.0, seed=9, alpha=0.8, spread=0.3, lift=1.0), loc)
    C.flock.update(t)

# ---------------------------------------------------------------- A: the blunt-nosed train is swallowed by the entrance portal (the nose is in at 0.45 s)
def nose_A(t): return X_IN + SPEED * (t - 0.45)
def cam_A(t): return (-236.0, -78.0, -6.55), (-146.0 + 6.0 * ss(0, 0.9, t), 2.0, 1.5), 42.0
def build_A():
    loc, tgt, lens = cam_A(0.0); base(-40.0, exit_side=False, cam0=(loc, tgt), lens=lens, village=False, west=True)
    C.dust = SP.Puffs("dust", 40, "#cfc3ad"); put_train("blunt", 6, nose_A(0.0), name="trA")
def pose_A(shot, t):
    loc, tgt, lens = cam_A(t); camera(loc, tgt, lens, 4.5); put_train("blunt", 6, nose_A(t), name="trA")

# ---------------------------------------------------------------- E: from a road overbridge the train runs under us and away into the entrance portal (the nose is in at 8.0 s)
def nose_E(t): return X_IN + 70.0 * (t - 8.0)
E_X = -196.0
def cam_E(t): return (E_X + 2.5, 1.9, 11.55), (X_IN + 6.0, 2.15, 2.5), 34.0
def build_E():
    loc, tgt, lens = cam_E(6.56); base(-40.0, exit_side=False, cam0=(loc, tgt), lens=lens, village=False, west=True, trees=600)
    put_train("blunt", 8, nose_E(6.56), name="trE"); bridge(E_X)
def pose_E(shot, t):
    loc, tgt, lens = cam_E(t); camera(loc, tgt, lens, 7.0); put_train("blunt", 8, nose_E(t), name="trE")

# ---------------------------------------------------------------- V: Japan, 1990s: the village under the hill (slow push-in)
def cam_V(t):
    k = ss(2.4, 3.7, t); return (266.0 - 10.0 * k, -96.0 + 3.0 * k, -6.6), (150.0, -42.0, 6.0), 30.0
def build_V():
    loc, tgt, lens = cam_V(2.4); base(-30.0, entrance_side=False, cam0=(loc, tgt), lens=lens); village_trees(loc, shrubs=False)
def pose_V(shot, t):
    loc, tgt, lens = cam_V(t); camera(loc, tgt, lens, 8.0)

# ---------------------------------------------------------------- P: the villagers on the road below the hill (the portal far up the slope); also the calm village of the closing beats
P_FEET = [(198.0, -61.4), (200.5, -61.2), (203.0, -61.0)]
def cam_P(t): k = ss(3.7, 6.5, t); return (206.5 - 1.5 * k, -64.6 + 0.4 * k, gz(206.5, -64.6) + 1.5), (130.0, -10.0, 4.5 + 1.0 * k), 36.0
def anchors_P(): return {"feet": [[x, y, gz(x, y) + 0.04] for x, y in P_FEET], "up": [0, 0, 1]}
def build_P():
    loc, tgt, lens = cam_P(3.7); base(-30.0, entrance_side=False, cam0=(loc, tgt), lens=lens); village_trees(loc, 140)
def pose_P(shot, t):
    loc, tgt, lens = cam_P(t); camera(loc, tgt, lens, 6.3)

# ---------------------------------------------------------------- T: one of the fastest trains in the world races out of the tunnel and under the camera (a road overbridge over the viaduct)
def nose_T(t): return X_OUT + 85.0 * (t - 18.3)
T_X = 296.0
def cam_T(t): return (T_X - 2.5, 1.9, 11.55), (T_X - 70.0, 2.4 + 0.3 * ss(18.3, 20.85, t), 4.0 - 1.4 * ss(19.3, 20.4, t)), 34.0
def build_T():
    loc, tgt, lens = cam_T(18.3); base(-35.0, entrance_side=False, cam0=(loc, tgt), lens=lens, trees=600); put_train("blunt", 8, nose_T(18.3), name="trT")
    bridge(T_X)
def pose_T(shot, t):
    loc, tgt, lens = cam_T(t); camera(loc, tgt, lens, 7.0); put_train("blunt", 8, nose_T(t), name="trT")

# ---------------------------------------------------------------- D: the beaked train stands in the depot yard, engineers measure the nose with a long tape
D_NOSE = 330.0; D_Y = -41.0; D_Z = -7.9; D_FEET = [(D_NOSE + 3.2, D_Y - 4.4), (D_NOSE - 11.6, D_Y - 4.4)]
def cam_D(t): k = ss(35.9, 37.95, t); return (D_NOSE + 25.0 - 4.0 * k, D_Y - 24.0 + 2.0 * k, D_Z + 1.5), (D_NOSE - 5.0, D_Y - 3.0, D_Z + 2.2), 34.0
def anchors_D(): return {"feet": [[x, y, D_Z] for x, y in D_FEET], "up": [0, 0, 1], "nose": [D_NOSE, D_Y, D_Z + 1.9], "tapeend": [D_NOSE - 14.0, D_Y - 1.75, D_Z + 1.15]}
def build_D():
    loc, tgt, lens = cam_D(35.9); base(-30.0, entrance_side=False, cam0=(loc, tgt), lens=lens, trees=500); S.yard(200.0, 430.0, y_tracks=(D_Y, D_Y - 5.5), dz=D_Z)
    put_train("long", 4, D_NOSE, y=D_Y, z=D_Z, name="trD")
def pose_D(shot, t):
    loc, tgt, lens = cam_D(t); camera(loc, tgt, lens, 6.3)

# ---------------------------------------------------------------- F: finale, the beaked train slides out of the same mouth, silent (43.98-45.35 s), then S4 (the bird dives)
def nose_F(t): return X_OUT - 10.0 + 85.0 * (t - 43.98)
def cam_F(t): return (T_X - 2.5, 1.9, 11.55), (T_X - 70.0, 2.4, 4.0 - 0.8 * ss(43.98, 45.35, t)), 34.0
def build_F():
    loc, tgt, lens = cam_F(43.98); base(-35.0, entrance_side=False, cam0=(loc, tgt), lens=lens, trees=600); put_train("long", 6, nose_F(43.98), name="trF"); bridge(T_X)
def pose_F(shot, t):
    loc, tgt, lens = cam_F(t); camera(loc, tgt, lens, 7.0); put_train("long", 6, nose_F(t), name="trF")

SHOTS = {"F": (build_F, pose_F, None, False), "X": (build_X, pose_X, anchors_X, True), "A": (build_A, pose_A, None, False), "E": (build_E, pose_E, None, False), "V": (build_V, pose_V, None, False),
         "P": (build_P, pose_P, anchors_P, True), "T": (build_T, pose_T, None, False), "D": (build_D, pose_D, anchors_D, True)}

def main():
    T0 = time.time(); out, shot = sys.argv[1], sys.argv[2]; args = sys.argv[3:]
    if shot.startswith("C"):
        import kfcut; SHOTS.update(kfcut.SHOTS); C.sc = None
    if shot == "K":
        import kfcab; SHOTS.update(kfcab.SHOTS); C.sc = None
    if shot.startswith("L"):
        import kflab; SHOTS.update(kflab.SHOTS); C.sc = None
    if shot.startswith("S"):
        import kfstream; SHOTS.update(kfstream.SHOTS); C.sc = None
    b, pose, anch, cj = SHOTS[shot]; b(); print("BUILD", round(time.time() - T0, 1), "s", flush=True)
    if shot.startswith("C"): C.sc = kfcut.C.sc
    if shot == "K": C.sc = kfcab.C.sc
    if shot.startswith("L"): C.sc = kflab.C.sc
    if shot.startswith("S"): C.sc = kfstream.C.sc
    import kfrun
    kfrun.run(out, shot, args, pose, C.sc, K, T0, cam_json=cj, extra=anch)

if __name__ == "__main__": main()
