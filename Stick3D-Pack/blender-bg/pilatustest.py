# Model pictures on the mountain: python pilatustest.py <out.jpg> <view> [pct] [smp]     (views below; camera numbers in the TRACK frame, x uphill)
import sys, os, math, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
from mathutils import Vector, Matrix
import jetscene as JS, pilatus as P, pilatusworld as PW
from jet import V
JS.PH = os.path.expanduser("~/.cache/pil_ph")
VIEWS = {  # model, camera, target, lens, f-stop, sun azimuth
    "classic":  ("classic", (-8.4, 6.4, 1.5), (3.0, 0.0, 1.5), 50, 5.6, 80),
    "classicB": ("classic", (20.0, 7.4, 6.4), (6.6, 0.0, 1.6), 52, 5.6, 60),
    "classicS": ("classic", (5.2, 16.0, 2.6), (5.4, 0.0, 2.2), 40, 8.0, 80),
    "modern":   ("modern", (-8.4, 6.4, 1.4), (3.2, 0.0, 1.5), 50, 5.6, 80),
    "modernB":  ("modern", (21.5, 7.4, 6.6), (7.8, 0.0, 1.6), 52, 5.6, 60),
    "modernS":  ("modern", (6.0, 16.0, 2.6), (6.2, 0.0, 2.2), 40, 8.0, 80),
    "rack":     ("track", (-1.10, 0.60, 0.70), (0.10, 0.0, 0.05), 42, 5.0, 95),
    "gears":    ("gears", (-1.02, 0.36, 0.50), (0.06, 0.0, 0.10), 38, 7.0, 95),
    "upright":  ("ladder", (-1.55, 1.25, 0.75), (0.02, 0.0, 0.26), 45, 5.0, 60),
}
def scene(view, pct=50, smp=32):
    model, loc, tgt, lens, fst, az = VIEWS[view]; sc = JS.setup(pct, smp, 1080, 1920); PW.light(az); big = model in ("classic", "modern"); t0 = time.time()
    x0, x1 = (-14, 40) if big else (-6, 14); PW.cliff(x0, x1, 46 if big else 16, 0.24 if big else 0.2); PW.below(x0, x1, 40 if big else 10, 0.26 if big else 0.2); PW.wall(x0, x1); PW.masts(x0, x1)
    roots = [(P.ladder_track if model == "ladder" else P.track)(x0 * 1.1, x1 * 1.1).root]
    if model == "classic": roots.append(P.classic_car().root)
    if model == "modern": roots.append(P.modern_car().root)
    if model == "gears": roots.append(P.gearset(0.0, housing=False).root)
    if model == "ladder": roots.append(P.upright_gear(0.0).root)
    for r in roots: PW.place(r)
    cam = JS.camera(PW.T(loc), PW.T(tgt), lens=lens, fstop=fst); n = PW.dress(sc, cam); print("BUILT", round(time.time() - t0, 1), "s; tufts", n, flush=True); return sc
if __name__ == "__main__":
    out, view = os.path.abspath(sys.argv[1]), sys.argv[2]; t = time.time(); scene(view, int(sys.argv[3]) if len(sys.argv) > 3 else 40, int(sys.argv[4]) if len(sys.argv) > 4 else 24); JS.render_still(out); print("DONE", out, round(time.time() - t, 1), "s")
