# Animated Blender shots of the night tunnel-signals Short (plan: 02-videos/tunnel/PLAN.md). Every frame is a pure function of voice time t.
# Layout (s = metres from the portal along the line): portal 0, junction crossover 16-52, semaphores at 62, signal cabin 68, curve 70-197 with a concrete wall on its inside, crews behind
# barriers at 12-60. Trains run INBOUND (decreasing s) into the tunnel.
# usage: python tunshots.py <ABS outdir> <shot> t | t0 t1 step     env PCT SMP
import os, sys, math, random, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
import bpy
from mathutils import Vector, Matrix
import jetscene as JS, jet as J, kfworld as KW, tunworld as W, tunprops as PR, tuntrain as TT, tunpeople as PP, kfvillage as KV
from jet import V, mat, box, tube
JS.PH = os.path.expanduser(os.environ.get("TUN_PH", "~/.cache/tun_ph"))
class C: pass
KV.CARDS = os.path.expanduser('~/.cache/tun_gen/trees'); KV.TREE_LIGHT = float(os.environ.get('TL', '0.11')); KV.HAZE = 0.45
smooth = lambda v: (lambda t: t * t * (3 - 2 * t))(min(1.0, max(0.0, v)))
def ease(t, a, b): return smooth((t - a) / (b - a))
def lerp(a, b, k): return a + (b - a) * k
HERO_RED, RIVAL_RED = "#1d56c4", "#c01f19"                 # our train blue, the rival's red
GROUND = BED = W.BED
def gp(s, off): p, a = PR.at(s, off); return V((p.x, p.y, GROUND))
def cam_at(loc, tgt, lens=35.0, fst=None, roll=0.0):
    """loc, tgt = (s, off, z): line coordinates"""
    l = PR.at(loc[0], loc[1], loc[2])[0]; g = PR.at(tgt[0], tgt[1], tgt[2])[0]; c = C.cam; c.location = l; c.rotation_euler = (g - l).to_track_quat("-Z", "Y").to_euler(); c.data.lens = lens
    if fst: c.data.dof.use_dof = True; c.data.dof.aperture_fstop = fst; c.data.dof.focus_distance = (g - l).length
    else: c.data.dof.use_dof = False
def start():
    C.sc = JS.setup(int(os.environ.get("PCT", "35")), int(os.environ.get("SMP", "14")), 1080, 1920); C.sc.render.use_persistent_data = True; C.sc.cycles.max_bounces = 8
    C.sc.view_settings.view_transform = "AgX"; C.sc.view_settings.look = "AgX - Medium High Contrast"; C.sc.view_settings.exposure = float(os.environ.get("EXPO", "0.9"))
    JS.world("moonless_golf", strength=float(os.environ.get("WS", "0.9")), rot=0.0)
    JS.sun_light(Vector((0.35, -0.45, 0.8)).normalized(), energy=float(os.environ.get("MOON", "3.0")), angle=0.6, color=(0.55, 0.68, 1.0))     # the moon, cold and low
    C.cam = JS.camera((0, 0, 3), (-10, 0, 3), lens=35)
def world(extra=True):
    W.terrain(); W.portal(); W.ballast_bed(0, 330); W.floor_strip(0, 330)
    for off in (W.HERO, W.RIVAL): W.track(lambda s, o=off: o, 0.0, 330.0, f"trk{off}")
    PR.crossover(); W.gantry(8.0); W.catenary(0, 330)
    C.sH = PR.semaphore(0, 0, "semaH", face=-1.0); C.sR = PR.semaphore(0, 0, "semaR", face=1.0)               # lamps face out along the line toward the oncoming trains (turn = pi); arms reach over the line
    PR.put(C.sH.root, 62.0, W.HERO + 3.35, GROUND, turn=math.pi); PR.put(C.sR.root, 62.0, W.RIVAL - 3.35, GROUND, turn=math.pi)
    PR.set_sema(C.sH, 0.0); PR.set_sema(C.sR, 0.0)
    C.cabin = PR.cabin(70.0, W.HERO + 11.0); PR.barrier(12, 62, W.HERO + 6.6, "barH"); PR.barrier(12, 62, W.RIVAL - 6.6, "barR")
    C.floods = [PR.floodlight(PR.at(26.0, W.HERO + 9.5, GROUND)[0], PR.at(34.0, W.HERO + 3.0, 0.8)[0], 2600, "floodH"), PR.floodlight(PR.at(46.0, W.RIVAL - 9.5, GROUND)[0], PR.at(38.0, W.RIVAL - 3.0, 0.8)[0], 2600, "floodR")]
    PR.slab_wall(33.0, W.HERO + 9.0, "slab", turn=math.pi / 2)
def person(i, s, off, h=1.75, glow=0.4, anim=False, toward=None, sink=0.0):
    o = PP.card(i, h=h, glow=glow, anim=anim); p = gp(s, off); p.z += -sink; PP.face(o, p, toward if toward is not None else C.cam.location); return o

# ---------------------------------------------------------------- alpha-cut fir cards on the slopes (tuntrees.py renders them once); faced to the camera per shot
def forest(n=330, seed=5, hmin=7.0, hmax=15.0, near=15.0, far=230.0):
    lib = [c for c in KV.card_library() if c["kind"] == "fir_tree_01"]; rnd = random.Random(seed); C.trees = []
    xs = np.array([rnd.uniform(-430, 120) for _ in range(n * 12)]); ys = np.array([rnd.uniform(-130, 290) for _ in range(n * 12)])
    d, s = W.nearest(xs, ys); z = W.ground(xs, ys); e = 1.5
    sx = (W.ground(xs + e, ys) - W.ground(xs - e, ys)) / (2 * e); sy = (W.ground(xs, ys + e) - W.ground(xs, ys - e)) / (2 * e)
    ok = (d > near) & (d < far) & (z > W.BED + 2.5) & (np.hypot(sx, sy) < 1.2) & ~((xs > -12) & (xs < 30) & (np.abs(ys) < 24))
    for i in np.flatnonzero(ok)[:n]:
        c = rnd.choice(lib); sc = rnd.uniform(hmin, hmax) / c["h"]
        o = bpy.data.objects.new("tc", c["mesh"]); bpy.context.scene.collection.objects.link(o); o.location = (xs[i], ys[i], z[i] - 0.3); o.scale = (sc * (1 if rnd.random() < 0.5 else -1), sc, sc)
        o.visible_shadow = False; o["lit"] = rnd.uniform(0.75, 1.15); C.trees.append(o)
def face_trees():
    cam = C.cam.location
    for o in C.trees:
        o.rotation_euler = (0, 0, math.atan2(cam.y - o.location.y, cam.x - o.location.x) - math.pi / 2); d = math.hypot(cam.x - o.location.x, cam.y - o.location.y)
        o.color = (o["lit"] * KV.TREE_LIGHT, min(1.0, 1 - math.exp(-d / 500.0)) * KV.HAZE, 0, 1)
