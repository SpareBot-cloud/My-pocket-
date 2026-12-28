# Shots of the kingfisher Short (Style V1.2, Cycles CPU). Shot X = the hook: the village hears the boom out of the empty far tunnel mouth.
# usage: python kfshots.py <outdir> <shot> <t0> [t1 ...]  |  <t0> <t1> step      env PCT (75), SMP (12), MB (2), FPS (15), REDO
import sys, os, math, json, time, random
import bpy
from mathutils import Vector
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import jetscene as JS, jet as J, spray as SP
import kfscene as S, kfworld as W, kffx as FX
from kfworld import X_OUT, FLOOR

PCT = int(os.environ.get("PCT", "75")); SMP = int(os.environ.get("SMP", "12")); K = int(os.environ.get("MB", "2"))
class Ctx: pass
C = Ctx()
def ss(a, b, x): x = min(1.0, max(0.0, (x - a) / (b - a))); return x * x * (3 - 2 * x)

# ---- shot X: hook (0 - 2.4 s, boom at 0.87 s). Camera in the village looking up at the hill; nothing at all comes out of the tunnel except air and dust.
X_MOUTH = (X_OUT + 1.0, 2.15, 3.0)
VILL = (421.8, -32.9)
GZ = -7.9
def cam_X(t):
    k = ss(0.0, 2.6, t)
    loc = (430.0 - 2.5 * k, -34.0, GZ + 1.75); tgt = (112.0, 1.0, 4.0 + 0.8 * k)
    return loc, tgt, 100.0
def anchors_X():
    z = GZ; return {"feet": [VILL[0], VILL[1], z], "up": [0, 0, 1]}

def build(shot):
    C.sc, C.sun = S.common(PCT, SMP, sun_az=float(os.environ.get("SUNAZ", "-40"))); S.core(entrance_side=False); loc, tgt, lens = cam_X(0.0); S.village(loc, tree_n=int(os.environ.get("TREES", "900")))
    JS.camera(loc, tgt, lens=lens); C.cam = C.sc.camera
    C.dust = SP.Puffs("dust", 150, "#cfc3ad"); C.puff2 = SP.Puffs("dst2", 100, "#e6e0d4")
    C.flock = FX.Flock(26, (X_OUT - 8.0, 6.0, 14.0), seed=5, spread=22.0, fly_to=(0.5, -0.8, 0.35), speed=(9.0, 15.0), t0=0.87)
    print("built", flush=True)

def camera(loc, tgt, lens, fstop=5.6):
    cam = C.cam; cam.location = Vector(loc); cam.rotation_euler = (Vector(tgt) - cam.location).to_track_quat("-Z", "Y").to_euler(); cam.data.lens = lens
    cam.data.dof.use_dof = True; cam.data.dof.aperture_fstop = fstop; cam.data.dof.focus_distance = (Vector(tgt) - cam.location).length

def pose_X(shot, t):
    loc, tgt, lens = cam_X(t); camera(loc, tgt, lens)
    t0 = 0.87
    parts = FX.burst_parts(t, t0, X_MOUTH, aim=(1.0, -0.07, 0.1), n=150, life=2.8, speed=62.0, size0=6.0, size1=34.0, seed=4, alpha=1.0, spread=0.45, lift=2.2)
    C.dust.show(parts, loc)
    parts2 = FX.burst_parts(t, t0 + 0.05, X_MOUTH, aim=(1.0, -0.04, 0.12), n=100, life=2.0, speed=48.0, size0=5.0, size1=22.0, seed=9, alpha=0.8, spread=0.3, lift=1.0)
    C.puff2.show(parts2, loc)
    C.flock.update(t)
    return loc

def main():
    T0 = time.time(); out, shot = sys.argv[1], sys.argv[2]; args = sys.argv[3:]
    build(shot)
    import kfrun
    kfrun.run(out, shot, args, pose_X, C.sc, K, T0, cam_json=True, extra=anchors_X)

if __name__ == "__main__": main()
