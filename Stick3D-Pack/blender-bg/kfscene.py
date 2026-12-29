# Assembles the hill-and-village world for a shot. build(side="exit"|"entrance", ...) -> dict of handles.
import os, sys, math, random
import numpy as np
import bpy
from mathutils import Vector
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import jetscene as JS, jet as J, kfworld as W, kfvillage as VL, kftrain as KT
from kfworld import X_IN, X_OUT, TRACK_Y, BED, FLOOR

SKY = "kloofendal_48d_partly_cloudy_puresky"
HOUSES = [  # x, y, rot, w, d, floors   (the village below the exit portal, south of the line)
    (190, -78, 0.0, 9.5, 7.0, 2), (222, -84, 0.1, 8.0, 6.5, 1), (255, -76, -0.05, 10.0, 7.5, 2), (205, -112, 0.0, 9.0, 7.0, 2), (240, -118, 0.08, 8.5, 6.5, 2),
    (278, -108, 0.0, 9.0, 7.0, 1), (170, -120, -0.1, 8.0, 6.5, 2), (300, -80, 0.05, 9.5, 7.0, 2)]

def common(pct, smp, sun_az=40.0, sun_e=3.0, w=1080, h=1920, strength=1.0):
    sc = JS.setup(pct, smp, w, h); JS.PH = os.path.expanduser("~/.cache/king_ph")
    sc.view_settings.view_transform = "AgX"; sc.view_settings.look = "AgX - Medium High Contrast"
    sc.cycles.transparent_max_bounces = 64
    d = JS.world(SKY, strength=strength, sun_az=sun_az); sun = JS.sun_light(d, energy=3.4, angle=0.04, color=(1.0, 0.93, 0.82)); return sc, sun

def core(exit_side=True, entrance_side=True):
    W.terrain()
    if exit_side: W.portal(X_OUT, 1)
    if entrance_side: W.portal(X_IN, -1)
    W.track_geometry(X_IN, X_OUT, "slab", "trs")
    if exit_side:
        W.track_geometry(X_OUT, X_OUT + 45, "ballast", "tr1"); W.viaduct(X_OUT + 45, X_OUT + 430, "via1"); W.catenary(X_OUT, X_OUT + 430, "cat1")
    if entrance_side:
        W.track_geometry(X_IN - 45, X_IN, "ballast", "tr0"); W.viaduct(X_IN - 430, X_IN - 45, "via0"); W.catenary(X_IN - 430, X_IN, "cat0")

def houses():
    for i, (x, y, rot, w, d, fl) in enumerate(HOUSES): VL.house(x, y, rot, w, d, fl, name=f"h{i}")
    for i, (x, y, rot, w, d, fl) in enumerate(HOUSES[:5]):
        hw, hd = w / 2 + 3.0, d / 2 + 3.0
        VL.garden_wall(x - hw, y - hd, x + hw, y - hd, name=f"gw{i}a"); VL.garden_wall(x - hw, y - hd, x - hw, y + hd, name=f"gw{i}b"); VL.garden_wall(x + hw, y - hd, x + hw, y + hd, name=f"gw{i}c")
    VL.road(150, -60, 330, -62, 4.2, "road1"); VL.road(405, -34, 470, -34, 5.5, "dike1", z=-7.95); VL.road(180, -60, 182, -140, 3.4, "road2")
    VL.poles([(150 + 30 * i, -57) for i in range(7)], "pole")

def fields(west=False):
    mp = VL.paddy_mat()
    for (x0, x1, y0, y1) in ((120, 330, -52, -26), (120, 330, 20, 110), (330, 470, -140, 60), (130, 160, -150, -66)): VL.flat_patch("paddy", x0, x1, y0, y1, FLOOR + 0.25, mp)
    if west:
        for (x0, x1, y0, y1) in ((-470, -150, -140, 140),): VL.flat_patch("paddyw", x0, x1, y0, y1, FLOOR + 0.25, mp)

def forest(cam_loc, tree_n=900, west=False, seed=5):
    lib = VL.card_library()
    VL.scatter(lib, cam_loc, tree_n, lambda x, y: (x < 150 or abs(y) > 160) and not (abs(y) < 18 and 100 < x < 160), seed=seed, hmin=15, hmax=26, minh=2.0)

def village(cam_loc, trees=True, tree_n=900, with_houses=True, west=False):
    if with_houses: houses()
    fields(west)
    if trees: forest(cam_loc, tree_n)

def yard(x0, x1, y_tracks=(-41.0, -46.5), dz=-7.9):
    """a flat gravel yard at ground level on the paddy side, two ballast tracks (the depot where the beaked train is measured)"""
    W.track_geometry(x0, x1, "ballast", "yard", dz=dz, ys=y_tracks, bed_w=14.0)
    VL.flat_patch("yardground", x0 - 10, x1 + 10, min(y_tracks) - 8, max(y_tracks) + 8, dz - 0.2, W.gravel())
