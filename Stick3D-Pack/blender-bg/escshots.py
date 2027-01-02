# Places and cameras of the escape fire Short. Every outdoor shot is one or two pictures of the same view: "A" = golden grass, "B" = after the fire (black stubble, ash).
# usage: python escplate.py <ABS outdir> <shot> [A] [B]
import os, sys, math, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, bpy
from mathutils import Vector, Matrix, Quaternion
import dolkit as K, escplate as EP, escworld as W
from escground import H, fbm, vn, sm
from dolkit import V
h = lambda x, y: float(H(np.array(float(x)), np.array(float(y))))
up = lambda x, y, z: (x, y, h(x, y) + z)                                                            # z metres above the ground
PINES = lambda: W.scatter_trees((-420, 420, -900, -165), 4200, 4, 0.34, 10, 20) + W.scatter_trees((-900, 900, -1550, -880), 3200, 9, 0.30, 13, 24)                      # the wooded far side of the gulch
SIDE = lambda: W.scatter_trees((-460, 460, -118, 104), 260, 8, 0.44, 7, 15, keep=lambda x, y: (np.abs(x - 2) > 17) | (y < -62)) + [(-13.5, 24, 9.5), (14.5, 31, 11), (-17, -24, 10), (19, -31, 12), (-11, 62, 9), (12.5, 70, 10), (-24, 8, 12), (26, 5, 11), (-10.5, 36, 8.5), (8.8, 41, 9), (-6.0, 50, 9.5), (13.0, 47, 10), (-14.5, 52, 11), (3.6, 59, 9), (-1.8, 70, 10), (17.0, 61, 12), (-10.0, 74, 11), (7.5, 77, 10.5)]   # pines on the grass hill itself (Arghya 2027-01-02: "the hill should also have trees"), never where people run
# name: camera place, look-at point, lens, people scale ...
CAMS = {
    "S1": dict(loc=up(0.3, 2.9, 0.80), tgt=up(0.0, 0.0, 0.98), lens=50, clear=0.6),
    "S2": dict(loc=(62, 34, 46), tgt=(-5, -5, 6), lens=58, clear=0),
    "S3": dict(loc=up(0.0, 7.0, 0.62), tgt=up(0.0, 0.0, 1.5), lens=26, clear=0.45),
    "S4": dict(loc=up(4.4, 4.6, 1.95), tgt=up(-0.6, -1.4, 1.25), lens=52),
    "S5": dict(loc=up(5.0, 1.6, 1.15), tgt=up(0.0, 0.85, 0.95), lens=54, clear=1.6),
    "S6": dict(loc=up(6.0, 1.0, 1.9), tgt=up(0.0, 0.75, 1.05), lens=56, clear=1.6),
    "S6b": dict(loc=up(0.6, 3.4, 1.45), tgt=up(0.0, 0.0, 1.25), lens=47, clear=0.7),
    "S7": dict(loc=up(0.6, -5.2, 3.1), tgt=up(0.1, 2.5, 1.0), lens=50, clear=1.0),
    "S8": dict(loc=up(0.5, -6.4, 4.6), tgt=up(0.0, 1.0, 0.45), lens=66),
    "S9": dict(loc=(0.0, -20.0, 50.0), tgt=(0.0, 9.5, h(0, 9.5)), lens=72, clear=0),
    "S11": dict(loc=up(1.0, -2.7, 1.0), tgt=up(-0.1, 0.5, 0.45), lens=36, clear=0.5),
    "S12": dict(loc=up(3.4, 98.2, 2.7), tgt=up(-0.3, 90.0, 2.05), lens=42, clear=0, rock=0.25),
    "S13": dict(loc=up(0.45, -3.3, 0.8), tgt=up(0.0, 0.0, 1.10), lens=54),
    "S15": dict(loc=up(0.9, -5.0, 1.5), tgt=up(0.1, 2.0, 2.3), lens=54),
}
OVER = {"S2": 1.14, "S4": 1.16, "S9": 1.14, "S12": 1.2, "S6": 1.14}
def lane(a, b, w, k=0.38):
    """short, trampled grass on the line from a to b, w metres wide"""
    a, b = np.array(a, float), np.array(b, float)
    def f(x, y): v = b - a; u = np.clip(((x - a[0]) * v[0] + (y - a[1]) * v[1]) / (v @ v), 0, 1); d = np.hypot(x - a[0] - u * v[0], y - a[1] - u * v[1]); return k + (1 - k) * sm((d - w) / (0.8 * w))
    return f
SHORT = {"S3": lane((0, 7.0), (0, 2.5), .8, .50), "S1": lane((0.3, 3.0), (0, -0.2), 0.75, .50), "S5": lane((5.0, 1.6), (0, 0.9), 1.25, .50), "S6": lane((6.0, 1.2), (-.5, 0.6), 1.5, .50), "S6b": lane((0.6, 3.4), (0, -1.0), 1.0, .50), "S4": lane((4.4, 4.6), (-.6, -1.6), 1.6, .50), "S7": lane((0.6, -5.2), (-.2, .8), 1.1, .50), "S8": lane((0.5, -6.4), (0, -2.0), 1.2, .50)}
def far_rings(k): return tuple((a * k, b) for a, b in W.RINGS)
def plates(out, name, variants=()):
    if name in ("S10", "S14", "T"): import escprops as P; return P.plates(out, name, variants)
    if name == "S12": import escrock as R
    c = CAMS[name]; variants = variants or (("B",) if name in ("S13", "S15") else ("A",) if name in ("S1", "S2", "S4", "S6b", "S7") else ("A", "B")); cl = c.get("clear", 0.75); lx, ly = c["loc"][:2]; clear = (lambda x, y: np.hypot(x - lx, y - ly) < cl) if cl else None
    for v in variants:
        EP.setup(int(os.environ.get("SMP", 36)), over=OVER.get(name, 1.08)); K.camera(c["loc"], c["tgt"], c["lens"]); bpy.context.view_layer.update(); S = [W.cam_sample()]
        W.sky(rot=c.get("rot", 0.0)); W.sunlamp(); dist = np.linalg.norm(np.array(c["loc"]) - np.array(c["tgt"]))
        W.ground(W.BURNT() if v == "B" else W.DRYG()); rings = W.RINGS
        if name in ("S2", "S9"): rings = ((0.30, 60.0), (0.42, 90.0), (0.9, 150.0), (1.8, 300.0), (3.6, 700.0))
        if v == "G": band = lambda x, y: (y > 0.05) & (y < 1.5); W.grass(S, "green", rings=rings, clear=lambda x, y: ~band(x, y), size=.8, cap=90000); c0 = clear; clear = lambda x, y: c0(x, y) | band(x, y)
        W.grass(S, "burnt" if v == "B" else "dry", rings=rings, clear=clear, size=c.get("gs", 0.86), short=SHORT.get(name), cap=420000 if name in ("S2", "S9") else 330000); W.rocks(S, clear=lambda x, y: (np.hypot(x - lx, y - ly) < 2.5) | (np.hypot(x, y) < 3.0), dens=c.get("rock", 1.0)); W.trees(S, [t for t in PINES() + SIDE()], burnt=False)
        if name == "S12": R.build(v)
        EP.save(f"{out}/{name}{v}.npz")
