# The shots of the bucket-of-sand Short (plan: 02-videos/sand-bucket/PLAN.md). usage: see sndstage.main
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sndstage import *
import sndstage as ST, sndprops as SP
MPH = 0.447; EY = -1.12                                                               # EY = where people stand on the running board (camera side)
BZ = SL.BOARD; HAND = 0.745                                                          # hand height above the feet when a full bucket hangs from it
def rail(s, x): return pt(C.engine, s, (x, -0.94, SL.ZB + 0.54))          # a point on the handrail along the boiler
def crew_kit():
    """driver and his bucket"""
    return person("driver", 1.74), SL.bucket()
def carry(b, where, sway=None, tilt=None):
    """hang the bucket from where(t) (world); sway = swing angle along the train, tilt(t) = pouring angle"""
    def go(t):
        a = sway(t) if sway else 0.06 * math.sin(t * 5.2); b.location = V(where(t)); b.rotation_euler = (0, a + (tilt(t) if tilt else 0.0), C.head)
    on(go); return b
# ---------------------------------------------------------------- S1a: the whole train slides back down the hill
@shot("S1a", 0.0, 2.6)
def s1a():
    start("wet"); s = lambda t: 690.0 - 1.9 * t
    with live(): cars = train(s, lambda t: 3.4 * t, power=1.3); SP.riders(cars)
    loc, tgt = cam_at(690.0, (11.0, -5.0, 1.75), (2.2, -0.25, 1.75)); camkeys([(0.0, loc, tgt, 30)], fst=9.0); C.focus = lambda t: lerp(7.5, 12, t / 2.6)
    world((0.0,), 420, 800, dens=3)
# ---------------------------------------------------------------- S1b: the old driver climbs out with the bucket
@shot("S1b", 2.6, 5.9)
def s1b():          # inside the cab he keeps clear of its side wall: neither boot nor bucket may pass through it
    start("wet"); s = lambda t: 690.0 - 0.75 * (t - 2.6); C.head = float(BW.at(688.5)[3]); x = lambda t: lerp(-4.35, -2.35, ease(t, 2.9, 5.0)) + 0.137 * ease(t, 4.7, 5.5)
    with live():
        cars = train(s, lambda t: 3.0 * t, ncar=2, power=1.0); p, b = crew_kit(); feet = lambda t: pt(C.engine, s(t), (x(t), lerp(-1.10, -1.17, ease(t, 4.0, 4.4)), lerp(SL.CABZ, BZ, ease(t, 3.3, 3.9)))); hand = lambda t: feet(t) + V((0.42, lerp(-0.10, -0.12, ease(t, 4.0, 4.4)), HAND + 0.03 * math.sin(6 * t)))
        actor(p, lambda t: (feet(t), dict(mood="worry" if t < 4.6 else "flat", look=(0.55, 0.15), walk=(x(t) + 4.35) * 1.0, dir=1, rw=hand(t), rh="fist", lw=rail(s(t), x(t) - 0.44), lh="fist"))); carry(b, hand)
    loc, tgt = cam_at(688.6, (1.2, -5.4, 2.55), (-2.75, -0.9, 2.30)); camkeys([(2.6, loc, tgt, 44)], fst=4.0); C.focus = lambda t: 5.6
    world((2.6,), 560, 760, dens=2)
# ---------------------------------------------------------------- S6a: he walks out along the engine
@shot("S6a", 22.05, 23.80)
def s6a():
    start("wet"); s = lambda t: 690.0 - 1.0 * (t - 22.05); C.head = float(BW.at(688.5)[3]); x = lambda t: -3.2 + 0.95 * (t - 22.05)
    with live():
        cars = train(s, lambda t: 3.0 * t, ncar=1, power=1.0); p, b = crew_kit(); feet = lambda t: pt(C.engine, s(t), (x(t), -1.18, BZ)); hand = lambda t: feet(t) + V((0.36, -0.14, HAND + 0.03 * math.sin(8 * t)))
        actor(p, lambda t: (feet(t), dict(mood="flat", look=(0.6, 0.35), walk=(x(t) + 4.0), dir=1, rw=hand(t), rh="fist", lw=rail(s(t), x(t) - 0.44), lh="fist"))); carry(b, hand, lambda t: 0.12 * math.sin(7.5 * t))
    loc, tgt = cam_at(688.6, (-0.6, -6.4, 2.25), (-1.9, -0.9, 2.25)); camkeys([(22.05, loc, tgt, 50)], fst=4.0); C.focus = lambda t: 5.5
    world((22.05,), 560, 760, dens=2)
# ---------------------------------------------------------------- S6b: pours the sand on the rail, where the last wheel rolls to next
@shot("S6b", 23.80, 27.15)
def s6b():
    start("wet"); v0 = 0.62; s = lambda t: 690.0 - v0 * (t - 23.8); C.head = float(BW.at(688.5)[3]); fx = -2.72; px = -3.67; ta = 23.95
    with live():
        cars = train(s, lambda t: 3.0 * t, ncar=1, power=1.0); p, b = crew_kit(); feet = lambda t: pt(C.engine, s(t), (fx, -1.22, BZ)); tl = lambda t: lerp(0.15, 1.95, ease(t, ta, ta + 0.75)) + 0.06 * math.sin(9 * t); hand = lambda t: feet(t) + V((-0.69, -0.34, lerp(0.74, 0.62, ease(t, ta, ta + 0.6)) + 0.02 * math.sin(7 * t)))
        end = lambda t: V(hand(t)) + Matrix.Rotation(C.head, 3, "Z") @ (Matrix.Rotation(-tl(t), 3, "Y") @ V((0.02, 0, -0.25 - SL.BH)))          # one hand on the handle, the other lifts the bottom
        actor(p, lambda t: (feet(t), dict(mood="worry" if t < 25.4 else "flat", look=(-0.75, 0.8), rigid=True, bob=0.7, ll=(15, 0), rl=(14, 2), lean=-4, lw=hand(t), lh="fist", rw=(feet(t) + V((0.34, 0.25, 1.12))).lerp(end(t), ease(t, ta + 0.1, ta + 0.6)), rh="fist")))
        def go(t): b.location = hand(t); b.rotation_euler = (0, -tl(t), C.head)
        on(go); lip = lambda t: V(hand(t)) + Matrix.Rotation(C.head, 3, "Z") @ (Matrix.Rotation(-tl(t), 3, "Y") @ V((-SL.BT, 0, -0.25))); zr = lambda P: BW.at(BW.sd(P[:, 0], P[:, 1])[0])[2] + 0.004
        SP.pour(lip, ta + 0.45, 27.3, rate=1900, r=0.0034, v0=(-0.12, 1.28, -0.5), spread=0.05, width=0.035, floor=zr); SP.sand_on_rail(lambda u: (lerp(s(ta + 0.5), s(27.3), u) + px, lerp(ta + 0.5, 27.3, u) + 0.55), n=14000, r=0.0034, hump=0.022)
    loc, tgt = cam_at(689.0, (-4.6, -5.6, 1.75), (-3.05, -0.95, 1.62)); camkeys([(23.8, loc, tgt, 47)], fst=4.0); C.focus = lambda t: 4.6
    world((23.8,), 560, 760, dens=2)
# ---------------------------------------------------------------- S2a: wet leaves on the rail, the last coach creeps down behind them
@shot("S2a", 5.90, 7.85)
def s2a():
    start("wet"); s = lambda t: 770.0 - 1.9 * (t - 5.9)
    with live(): cars = train(s, ncar=6, steam=False); SP.falling_leaf((BW.P(641.55, -0.60, 0.75), BW.P(641.42, -0.715, 0.012)), 6.0, 7.05, kind=1, hue=0.72, size=0.062)
    camkeys([(5.9, BW.P(640.0, -1.16, 0.27), BW.P(642.1, -0.60, 0.06), 40)], fst=3.2); C.focus = lambda t: 1.45
    world((5.9,), 560, 860, dens=2, leaves=1.3, lrail=1.5)
# ---------------------------------------------------------------- S2b: the big wheels spin on the leaves
@shot("S2b", 7.85, 9.05)
def s2b():
    start("wet"); s = lambda t: 690.0 - 0.7 * (t - 7.85)
    with live(): cars = train(s, lambda t: 3.6 * t, ncar=0, power=1.2); SP.flung(lambda t: pt(C.engine, s(t), (-2.6, -0.95, 0.05)), 7.5, 9.1, n=22); SP.flung(lambda t: pt(C.engine, s(t), (-1.0, -0.95, 0.05)), 7.5, 9.1, n=16, seed=9, name="flungb")
    loc, tgt = cam_at(689.6, (-3.9, -3.5, 0.62), (-1.75, -0.7, 0.86)); camkeys([(7.85, loc, tgt, 38)], fst=4.0); C.focus = lambda t: 3.3
    world((7.85,), 600, 760, dens=2, lrail=1.2)
# ---------------------------------------------------------------- S2c: three hundred people
@shot("S2c", 9.05, 11.30)
def s2c():
    start("wet"); s = lambda t: 760.0 - 1.3 * (t - 9.05); near = [(3, k) for k in range(4, 9)]
    with live():
        cars = train(s, lambda t: 3.4 * t, ncar=6, power=1.2); SP.riders(cars, skip=set(near), glow=0.5); v, d = cars[2 + 3]; SL.coach_lights(v, 130)
        for i, (c, k) in enumerate(near):
            o, m, lk = SP.RIDE[[1, 0, 3, 4, 5][i]]; p = person(o, 1.5, glow=0.55)
            def fn(t, k=k, i=i, m=m, lk=lk, p=p): M = frame_at(s(t) - d); p.yaw = float(BW.at(s(t) - d)[3]); return M @ V((SL.winx(k) - 0.03, -1.17, 1.20)), dict(mood=m if t < 10.2 + 0.2 * i else "scared", fear=1 if m == "scared" or t >= 10.2 + 0.2 * i else 0, look=(lk[0] + 0.25 * math.sin(t * 2 + i), lk[1]), bob=0.5 * math.sin(t * 4 + i), l=(-13, 60), r=(13, 60) if i % 2 else (12, 47), lh="open", rh="open", blink=(t + 0.4 * i) % 2.3 < 0.1)
            actor(p, fn)
    M = frame_at(s(10.1) - d); camkeys([(9.05, M @ V((-2.0, -4.5, 2.72)), M @ V((1.5, -1.2, 2.30)), 46)], fst=4.5); C.focus = lambda t: 4.4
    world((9.05,), 560, 860, dens=2)
# ---------------------------------------------------------------- S5: the sharp curve at the bottom
@shot("S5", 20.00, 22.05)
def s5():
    start("wet"); BW.ROCK = "#aebfd6"; VG.STEEP = 3.4; VG.STEEPU = 9.0; tail = lambda t: 113.0 - 4.4 * (t - 20.0); L6 = 110.5
    with live(): cars = train(lambda t: tail(t) + cars_len(), ncar=6, steam=False); SP.riders(cars)
    camkeys([(20.0, BW.P(64.0, -21.0, 8.5), BW.P(101.0, -1.0, -0.6), 40)], fst=11.0); C.focus = lambda t: 42
    SW.speed_board(86.0, 3.15, face=-1, size=1.5); S = world((20.0,), -120, 330, curve=True, dens=2, trees=4.6, keep=lambda x, y, s, d: ~((s > 20) & (s < 190) & (d > -60) & (d < 5)), mid=120)
    [VG.woods(S, density=4.6, cells=q, seed=q, lit=C.L["lit"], clear=14, near_trees=False, keep=lambda x, y, s, d: ~((s > -60) & (s < 230) & (np.abs(d) < 60))) for q in (6, 7, 8, 9, 10)]          # the slopes across the valley are wooded
    VG.cliff(S, 40, 190, -24.0, -6.6, 3400, lit=C.L["lit"], H=(0.6, 1.9)); VG.cliff(S, 10, 240, -62.0, -22.0, 9000, seed=47, lit=C.L["lit"], H=(1.2, 4.0)); VG.cliff(S, 30, 190, 6.5, 20.0, 1500, seed=43, lit=C.L["lit"])          # bushes in the cracks of the cliff below and above the line
def cars_len(): return -SL.REAR + 0.15 + SL.TEND + 0.35 + 6 * (SL.COACH + 0.25)
# ---------------------------------------------------------------- S7a: crunch. The wheel rolls on the sand, stops spinning and bites
@shot("S7a", 27.15, 30.15)
def s7a():
    start("wet"); g = 688.0; cx = lambda t: g + 0.95 * (1 - ease(t, 26.0, 29.1)) + 0.10 * ease(t, 29.65, 30.3); s = lambda t: cx(t) + 2.40
    sl = lambda t: 3.0 * min(t, 27.5) + 3.0 * (lambda q: q - q * q / 2 / 1.2 if q < 1.2 else 0.6)(max(0.0, t - 27.5)) + 0.10 * ease(t, 29.65, 30.3)
    with live(): cars = train(s, sl, ncar=0, power=0.7); SP.sand_on_rail(lambda u: (g - 1.3 + 2.4 * u, 0.0), n=30000, r=0.0024, hump=0.012, crushed=lambda S, t: S > cx(t) - 0.02)
    camkeys([(27.15, BW.P(g - 0.95, -1.95, 0.34), BW.P(g + 0.10, -0.72, 0.27), 46)], fst=4.0); C.focus = lambda t: 1.6
    world((27.15,), 600, 760, dens=2, lrail=0.5)
# ---------------------------------------------------------------- S7b: the train stops, then creeps forward
@shot("S7b", 30.15, 32.60)
def s7b():
    start("wet"); s = lambda t: 690.0 - 0.45 * (1 - (1 - min(1.0, (t - 30.15) / 0.55)) ** 2) * 0.5 + 0.62 * max(0.0, t - 31.3) ** 2 / (0.6 + max(0.0, t - 31.3)); C.head = float(BW.at(688)[3])
    with live():
        cars = train(s, ncar=6, power=1.4); SP.riders(cars); p, b = crew_kit(); feet = lambda t: pt(C.engine, s(t), (-1.3, -1.20, BZ)); up = lambda t: ease(t, 31.5, 31.9); hand = lambda t: feet(t) + V((-0.22, -0.36, lerp(HAND, 1.72, up(t))))
        actor(p, lambda t: (feet(t), dict(mood="flat" if t < 31.45 else "grin", look=(-0.2, 0.7 - 0.7 * up(t)), lw=hand(t), lh="fist", el="up" if up(t) > 0.5 else "down", rw=rail(s(t), -1.15), rh="fist"))); carry(b, hand, lambda t: 0.10 * math.sin(7 * t))
    loc, tgt = cam_at(690.0, (12.6, -6.2, 1.45), (2.9, -0.35, 1.85)); camkeys([(30.15, loc, tgt, 36)], fst=7.0); C.focus = lambda t: 9.0
    world((30.15,), 420, 800, dens=3)
if __name__ == "__main__": main()
