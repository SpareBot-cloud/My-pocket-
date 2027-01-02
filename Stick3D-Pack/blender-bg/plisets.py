# Places of the Plimsoll line Short. Every function builds one place, sets the camera and returns ({moving layer: [root objects]}, has water).
# Water surface z = 0. Quay top z = QZ. Cameras look roughly toward +y.
import os, sys, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, bpy
import dolkit as K, pliship as S, escplate as EP
from dolkit import V, mat, lin, box, tube, revolve, wall, quad, pbr, ph
from pliship import wires, grid, crate, cask, sack, baulk
from plisky import SKYS
deg = math.radians; QZ = 1.15
def begin(name, over=1.08, smp=40, tall=1.0):
    """tall = extra picture above and below, for layers that move up and down"""
    EP.setup(int(os.environ.get("SMP", smp)), over=over); K.sc.render.resolution_y = int(round(1920 * over * tall / 2) * 2); K.sc.cycles.transparent_max_bounces = 24
    if name in SKYS:
        h, st, rot, az, el, en = SKYS[name]; K.world(h, st, rot)
        if en: K.sun(az, el, en, angle=2.0 if en > 2 else 12.0)
STONE = lambda s=2.4, t="#a8a294", g=.5: pbr("medieval_blocks_05", s, t, grime=g); COBBLE = lambda t="#b3aba0": pbr("cobblestone_floor_08", 2.2, t, grime=.45, coat=.25); COPING = lambda: pbr("large_sandstone_blocks_01", 3.0, "#9d978b", grime=.5); IRONB = lambda: mat("pbollard", "#1c1d20", .45, metal=.6, grime=.7, coat=.3); WOODD = lambda: pbr("dark_wood", 1.0, local=True); RED = lambda t="#ffffff": pbr("red_brick_03", 2.0, t, grime=.5); YEL = lambda t="#b59a78": pbr("brick_wall_09", 2.0, t, grime=.6); SLATE = lambda: pbr("roof_slates_02", 2.0, "#8d939b", local=True)
# ---------------------------------------------------------------- quay and harbour parts
def quay(x0, x1, y0, y1, z=QZ, face=(-1, 1), bollards=(), seed=1):
    """stone quay between y0 and y1; face = which long sides drop into the water"""
    rg = random.Random(seed); K.ground("quaytop", x0, x1, y0 + .55, y1 - .55, COBBLE(), z - .02)
    for y, sg in ((y0, -1), (y1, 1)):
        if sg not in face: K.ground("quaymore", x0, x1, min(y, y - sg * .6), max(y, y - sg * .6), COBBLE(), z - .02); continue
        box("quaywall", ((x0 + x1) / 2, y - sg * .35, z / 2 - 2.2), (x1 - x0, .6, z + 3.8), STONE()); n = int((x1 - x0) / 1.5); box("joint", ((x0 + x1) / 2, y - sg * .30, z - .09), (x1 - x0, .56, .26), mat("mortar", "#4a463e", .95))
        for i in range(n): w = (x1 - x0) / n; box("coping", (x0 + (i + .5) * w, y - sg * .28, z - .06 + rg.uniform(-.008, .008)), (w - .018, .62, .30), COPING(), bevel=.025)
    for x, y in bollards: bollard(x, y, z)
def bollard(x, y, z=QZ): revolve("bollard", [(z, .24), (z + .05, .24), (z + .08, .17), (z + .42, .15), (z + .50, .25), (z + .60, .25), (z + .66, .17), (z + .68, .01)], IRONB(), 26, "z", (x, y, 0))
def rope_coil(x, y, z=QZ, r=.32, n=4, m=None):
    m = m or mat("prope", "#a98d5b", .95, grime=.5); seg = []
    for k in range(n): pts = [(x + math.cos(a) * (r - .01 * k), y + math.sin(a) * (r - .01 * k), z + .035 + .055 * k) for a in np.linspace(0, 2 * math.pi, 26)]; seg += [(pts[i], pts[i + 1], .030) for i in range(25)]
    wires("coil", seg, m, 7)
def sagline(a, b, sag, r=.03, m=None, n=16):
    a, b = np.array(a, float), np.array(b, float); p = [a + (b - a) * t - np.array([0, 0, sag * 4 * t * (1 - t)]) for t in np.linspace(0, 1, n + 1)]; wires("line", [(p[i], p[i + 1], r) for i in range(n)], m or mat("prope", "#a98d5b", .95, grime=.5), 7)
def pile(x, y, z=QZ, kind="mix", seed=0, rot=0.0):
    """goods waiting on the quay"""
    rg = random.Random(seed); T = ("#c9a673", "#b98f5c", "#d6b98a", "#a98455")
    def mk():
        if kind == "mix":
            crate((0, 0, 0), (1.1, 1.0, .95), .04, T[0]); crate((1.14, .05, 0), (1.0, 1.0, .85), -.05, T[1]); crate((.35, .02, .95), (.9, .85, .7), .12, T[2]); cask((-1.05, .1, 0), 1.0, 1.0); cask((-1.0, -.75, 0), .95, 2.2); [sack((1.35 + rg.uniform(-.05, .05), -.95 + (j % 2) * .5, (j // 2) * .25), 1.05, rg.uniform(-.2, .2), "#9c8457") for j in range(6)]
        elif kind == "casks": [cask((i * .82, 0, 0), .98, rg.random() * 6) for i in range(3)]; [cask((.41 + i * .82, .02, .98), .98, rg.random() * 6) for i in range(2)]; cask((-.5, -.8, 0), .95, 2)
        elif kind == "sacks": [sack((rg.uniform(-.06, .06) + (j % 3) * .9, rg.uniform(-.05, .05) + (j % 2) * .45, (j // 6) * .26), 1.1, rg.uniform(-.25, .25), rg.choice(("#9c8457", "#8f7a50", "#a89164"))) for j in range(18)]
        elif kind == "timber": [baulk((rg.uniform(-.2, .2), (j % 6) * .36, .17 + (j // 6) * .35), 5.0, 0, .33) for j in range(24)]
        elif kind == "crates": crate((0, 0, 0), (1.2, 1.1, 1.05), .03, T[1]); crate((0.05, 0, 1.05), (1.0, .95, .8), -.12, T[2]); crate((1.25, .1, 0), (1.0, 1.0, .8), .1, T[0])
    K.group(mk, (x, y, z), rot)
def lamp_post(x, y, z=QZ, h=3.4):
    m = mat("lampiron", "#15171a", .4, metal=.5, coat=.4, grime=.4); revolve("lamp", [(z, .17), (z + .12, .17), (z + .2, .10), (z + .8, .085), (z + .86, .11), (z + .92, .06), (z + h - .1, .045), (z + h, .09), (z + h + .05, .09)], m, 20, "z", (x, y, 0)); tube("bar", (x - .32, y, z + h - .35), (x + .32, y, z + h - .35), .018, m); gl = K.glass("#e9e4cf", .03, .2)
    for i in range(4): a = math.pi / 4 + i * math.pi / 2; b = a + math.pi / 2; r0, r1 = .14, .22; P = [(x + math.cos(q) * r, y + math.sin(q) * r, zz) for q, r, zz in ((a, r0, z + h + .05), (b, r0, z + h + .05), (b, r1, z + h + .48), (a, r1, z + h + .48))]; grid("pane", [[P[0], P[1]], [P[3], P[2]]], gl, smooth=False); wires("lf", [(P[0], P[3], .012), (P[3], P[2], .014), (P[0], P[1], .012)], m)
    revolve("lcap", [(z + h + .48, .25), (z + h + .70, .09), (z + h + .76, .10), (z + h + .86, .02)], m, 4, "z", (x, y, 0), crease=10.0)
def warehouse(x, y, w, h, m, floors=4, bays=5, sign_=None, rot=0.0, d=9.0, gable=True, hoist=True, seed=0):
    """brick dock warehouse whose front (toward -y) stands at y; x = middle"""
    rg = random.Random(seed)
    def mk():
        holes, fh = [], (h - .8) / floors; bw = w / bays
        for f in range(floors):
            for b in range(bays):
                mid = b == bays // 2; ww = (1.9 if mid else 1.15); s0 = (b + .5) * bw - ww / 2; z0 = f * fh + (.05 if mid else 1.0); holes.append((s0, s0 + ww, z0, min(z0 + (fh * .80 if mid else fh * .50), (f + 1) * fh - .2)))
        wall("front", (-w / 2, 0), (w / 2, 0), 0, h, m, holes, .45); dk = mat("pdark", "#0b0c0e", .25, coat=.8); dw = K.paint("#3d5a48", .6, .9); fr = K.paint("#cfc6b0", .6, .8)
        for i, (s0, s1, z0, z1) in enumerate(holes):
            mid = i % bays == bays // 2; cx = (s0 + s1) / 2 - w / 2; quad("in", (cx, .36, (z0 + z1) / 2), s1 - s0, z1 - z0, dw if mid else dk)
            if mid: [box("plk", (cx + k, .33, (z0 + z1) / 2), (.03, .03, z1 - z0), dk) for k in (-.5, 0, .5)]
            else: [box("mu", (cx + k, .30, (z0 + z1) / 2), (.05, .05, z1 - z0), fr) for k in (-.28, 0, .28)]; [box("mu", (cx, .30, z0 + (z1 - z0) * k), (s1 - s0, .05, .05), fr) for k in (.33, .66)]
            box("lintel", (cx, -.03, z1 + .12), (s1 - s0 + .4, .12, .26), pbr("large_sandstone_blocks_01", 2.0, "#b8b0a2")); box("sill", (cx, -.06, z0 - .06), (s1 - s0 + .25, .2, .12), pbr("large_sandstone_blocks_01", 2.0, "#b8b0a2"))
        for sx in (-1, 1): wall("side", *(((sx * w / 2, 0), (sx * w / 2, d)) if sx > 0 else ((sx * w / 2, d), (sx * w / 2, 0))), 0, h, m, (), .3)
        if gable:
            gh = w * .32; me = K.poly if hasattr(K, "poly") else None; grid("gab", [[(-w / 2, 0, h), (w / 2, 0, h)], [(0, 0, h + gh), (0, .001, h + gh)]], m, smooth=False); sl = math.hypot(w / 2, gh); a = math.atan2(gh, w / 2)
            for sx in (1, -1): box("roof", (sx * (w / 4 + .12), d / 2 - .15, h + gh / 2 + .02), (sl + .5, d + .7, .14), SLATE(), (0, sx * a, 0)); box("verge", (sx * (w / 4 + .06), -.22, h + gh / 2 + .02), (sl + .35, .2, .26), K.paint("#d1c8b2", .6, .8), (0, sx * a, 0))
        else: box("flat", (0, d / 2, h + .3), (w + .3, d + .3, .6), COPING())
        if hoist: z = h + (.5 if gable else -.4); box("beam", (0, -.9, z), (.22, 1.9, .28), WOODD()); tube("hr", (0, -1.7, z), (0, -1.7, z - h * .45), .025, mat("prope", "#a98d5b", .95, grime=.5)); K.revolve("pul", [(-.06, .16), (.06, .16)], IRONB(), 16, "x", (0, -1.7, z - .1), close=True)
        if sign_: f = K.sign("w_" + sign_[0].replace(" ", "_"), w * .82, .95, sign_[1], [(sign_[0], "AlfaSlabOne-Regular", .62, .52, sign_[2])], sign_[2], 130, .5); quad("sign", (0, -.08, fh * 1.0 + .18), w * .82, .95, K.pic(f, .8))
    return K.group(mk, (x, y, 0), rot)
def chimney(x, y, h, m=None): revolve("stack", [(0, 1.5), (h * .9, .95), (h * .9, 1.2), (h * .96, 1.25), (h, 1.0), (h, .6)], m or RED(), 24, "z", (x, y, 0))
def crane(x, y, z=QZ, yaw=0.0, reach=8.0, h=9.0):
    """wooden and iron wharf crane, hook at reach"""
    def mk():
        w, i = pbr("dark_wood", 1.0, "#c79c6a", local=True), IRONB(); revolve("base", [(0, 1.0), (.5, .95), (.5, .6), (.9, .45), (.9, .01)], i, 28, "z"); box("post", (0, 0, h * .36), (.5, .5, h * .7), w, bevel=.04); tip = V((reach, 0, h)); j0 = V((.3, 0, 1.3)); tube("jib", j0, tip, .22, w, 10, .15); [tube("tie", (-.1, s * .12, h * .70), tip + V((0, s * .08, .1)), .035, i, 8) for s in (1, -1)]; tube("back", (-1.9, 0, 1.0), (0, 0, h * .70), .05, i, 8); box("weight", (-1.9, 0, .9), (1.1, 1.2, 1.1), i, bevel=.05); K.revolve("drum", [(-.5, .01), (-.5, .42), (-.44, .42), (-.44, .28), (.44, .28), (.44, .42), (.5, .42), (.5, .01)], i, 22, "y", (.55, 0, 1.25)); K.revolve("gear", [(-.05, .62), (.05, .62), (.05, .5), (-.05, .5)], i, 30, "y", (.55, -.6, 1.25)); K.revolve("sheave", [(-.07, .01), (-.07, .26), (.07, .26), (.07, .01)], i, 20, "y", tuple(tip)); wires("rope", [((.55, 0, 1.5), tuple(tip + V((-.2, 0, .2))), .022)], mat("prope", "#a98d5b", .95, grime=.5))
    return K.group(mk, (x, y, z), yaw)
def far_harbour(y=95, seed=2, ships=True, x0=-120, x1=120):
    """the other side of the harbour: warehouses, stacks, masts"""
    rg = random.Random(seed); box("farquay", ((x0 + x1) / 2, y + 30, -.6), (x1 - x0, 60, 4.2), STONE(4.0)); x = x0
    while x < x1: w = rg.uniform(11, 20); warehouse(x + w / 2, y + rg.uniform(3, 9), w, rg.uniform(9, 17), rg.choice((RED("#d5b9a8"), RED("#b9a39a"), YEL(), RED("#c9a08a"))), rg.choice((3, 4, 5)), rg.choice((5, 7)), None, 0, 14, rg.random() < .75, False, rg.random()); x += w + rg.choice((.5, .5, 4.0))
    for _ in range(6): chimney(rg.uniform(x0, x1), y + rg.uniform(22, 50), rg.uniform(26, 42))
    if ships:
        a = S.barque(sails="furled", brace=-25, name="far1", cheap=True, boats=False); a.location = (x0 * .30, y - 6, .3); a.rotation_euler = (0, 0, deg(4)); b = S.barque(sails="furled", brace=-35, name="far2", colour="#3b2a20", stripe="#c9b88e", cheap=True, boats=False, funnel=True); b.location = (x1 * .28, y - 9, .1); b.rotation_euler = (0, 0, deg(176)); [K.copy(q, (px, py, .2), deg(r)) for q, px, py, r in ((b, x0 * .72, y - 5, 2), (a, x1 * .7, y - 6, 183))]
def ensign(name="ensign"):
    """red ensign of a British merchant ship"""
    from PIL import Image, ImageDraw
    W_, H_ = 1200, 600; im = Image.new("RGB", (W_, H_), "#a81f2b"); u = Image.new("RGB", (600, 300), "#1b2a5c"); d = ImageDraw.Draw(u)
    for w, c in ((60, "#f0ece0"), (20, "#a81f2b")): d.line([(0, 0), (600, 300)], fill=c, width=w); d.line([(600, 0), (0, 300)], fill=c, width=w)
    for w, c in ((100, "#f0ece0"), (60, "#a81f2b")): d.rectangle([300 - w / 2, 0, 300 + w / 2, 300], fill=c); d.rectangle([0, 150 - w / 2, 600, 150 + w / 2], fill=c)
    im.paste(u, (0, 0)); return K.pic(K.save(im, name + ".png"), .9, sss=.3)
def flag_on(root, s=1.0):
    H = S.Hull(); x, z = float(H.x(0, 3)) + .4, float(H.sheer(0)) + .9; p = tube("staff", (x, 0, z), (x - .5, 0, z + 3.2 * s), .035, S.SPAR(), 8); f = K.sheet("flag", 1, 1, ensign(), lambda u, v: (x - .45 - u * 2.3 * s, .16 * math.sin(u * 7) * u, z + 3.1 * s - (1 - v) * 1.15 * s - .28 * u * u), 26, 8); p.parent = root; f.parent = root
# ---------------------------------------------------------------- dock shots
def S1():
    begin("S1"); s = S.barque(load="deck", brace=-34, seed=8); s.location = (1.5, 4.5, -.25); flag_on(s); quay(-26, 26, -16, 0, face=(1,), bollards=((-2.9, -.75), (3.1, -.75), (8, -.75), (-8, -.75))); rope_coil(-2.0, -1.5); rope_coil(4.2, -1.2, r=.28); sagline((3.1, -.75, QZ + .45), (5.6, .9, 2.5), .25); sagline((-2.9, -.75, QZ + .45), (-5.5, .9, 2.2), .25); pile(-4.7, -2.2, seed=1); pile(5.3, -2.6, kind="casks", seed=2, rot=.3); pile(-7.5, -4, kind="sacks"); lamp_post(3.9, -3.6); far_harbour(70, ships=True)
    K.camera((.2, -9.2, 2.55), (.15, 0, 3.55), 31); return {"ship": [s]}, True
def S2a():
    begin("S2a"); s = S.barque(load="deck", brace=-40, seed=4); s.location = (-1.2, 29, -1.0); s.rotation_euler = (0, 0, deg(-8)); flag_on(s); quay(-30, 30, -14, 0, face=(1,)); pile(-3.4, -2.6, kind="timber", rot=.06, seed=1); pile(2.9, -2.9, kind="timber", rot=-.05, seed=2); pile(0.1, -1.5, kind="mix", seed=5); bollard(.9, -.55); rope_coil(1.9, -.95)
    b = S.barque(name="b2", brace=-25, colour="#4a3324", stripe="#d5c69e", cheap=True, funnel=True); b.location = (-26, 52, 0); b.rotation_euler = (0, 0, deg(12)); far_harbour(82, seed=5); K.camera((.3, -11.5, 6.0), (.3, 20, -.6), 33); return {"ship": [s], "ship2": [b]}, True
def S3():
    begin("S3", over=1.2); s = S.barque(brace=-34, seed=8); s.location = (1.5, 4.42, 1.35); quay(-26, 26, -16, 0, face=(1,), bollards=((-2.3, -.7), (3.4, -.7))); rope_coil(-1.75, -1.3, r=.26); pile(2.75, -1.6, kind="crates", seed=3, rot=-.1); cask((-2.5, -1.9, QZ), 1.0, 1.0); K.camera((.1, -5.6, 2.55), (.1, 0, 2.62), 37); return {"ship": [s]}, True
def S7():
    begin("S7", over=1.15); quay(-30, 30, -16, 0, face=(1,), bollards=((-2.6, -.7), (.35, -.7), (3.2, -.7))); m = IRONB(); [sagline((a, -.7, QZ + .45), (b, -.7, QZ + .45), .24, .028, m) for a, b in ((-2.6, .35), (.35, 3.2), (-6, -2.6), (3.2, 6))]; rope_coil(1.5, -1.25, r=.3); lamp_post(1.62, -1.05, h=3.5)
    w = S.barque(name="wreck", colour="#15181b", brace=-20, seed=4, cheap=True); w.location = (-5, 62, -11.5); w.rotation_euler = (deg(13), deg(5), deg(28)); K.camera((.05, -6.9, 2.35), (.0, 2, 2.62), 44); return {"ship": [w]}, True
def S10():
    begin("S10", over=1.6); s = S.barque(brace=-34, seed=8); s.location = (1.9, 0, 1.45)
    def stage():
        box("plank", (-.1, -4.28, .52), (2.5, .36, .07), pbr("rough_wood", .9, "#d2ab74", local=True), bevel=.01); rp = mat("prope", "#a98d5b", .95, grime=.5)
        for x in (-1.12, .98): box("yoke", (x, -4.25, .46), (.09, .62, .08), pbr("rough_wood", .9, "#b98f5c", local=True)); wires("sling", [((x, -4.5, .5), (x, -4.1, 3.2), .016), ((x, -4.0, .5), (x, -4.1, 3.2), .016), ((x, -4.1, 3.2), (x, -3.9, 5.4), .022)], rp)
        ph("wooden_bucket_01", (-.86, -4.3, .555), .5, size=.25); revolve("paintw", [(.74, .095), (.742, .001)], mat("wpaint", "#f4f0e4", .25, coat=.6), 20, "z", (-.86, -4.3, 0))
    st = K.group(stage, name="stage"); K.camera((.1, -7.75, 1.75), (.1, 0, 1.78), 43); return {"ship": [s], "stage": [st]}, True
def S11b():
    begin("S11b", over=1.4, tall=1.12); q = []
    for i, (c, st, f) in enumerate((("#15181b", "#d9d2bd", False), ("#4a2a1d", "#d8c79c", False), ("#1f2c3a", "#d9d2bd", True), ("#20281f", "#cfc39f", False))): s = S.barque(name=f"row{i}", colour=c, stripe=st, brace=-38, funnel=f, cheap=i > 1, seed=i); s.location = (i * 41.5 - 2, 0, .0); q.append(s); flag_on(s) if i < 2 else None
    quay(-30, 170, 4.6, 24, face=(-1,)); [warehouse(-12 + i * 21, 15, 18, 11 + (i % 3) * 2.5, (RED(), YEL(), RED("#c7a798"))[i % 3], 4, 5, None, 0, 12, i % 2 == 0, False, i) for i in range(8)]; K.camera((-16.5, -14.5, 3.4), (11.5, 0, 5.4), 33); return {"ship": [q[0]], "ships": q[1:]}, True
def _loaddock(): quay(-60, 60, 4.7, 30, face=(-1,)); warehouse(-16, 14, 17, 11, RED(), 4, 5, ("HARBOUR STORES", "#26331f", "#e5d6a8"), 0, 12, True, True, 1); warehouse(3.2, 15, 19, 13.5, YEL(), 4, 5, ("GRAIN & COAL", "#4a1e16", "#ecdcae"), 0, 12, True, True, 2); warehouse(22, 14.5, 16, 10, RED("#cbb0a2"), 3, 5, None, 0, 12, False, False, 3); chimney(-5, 40, 30); chimney(15, 46, 36); [pile(x, 7.5, kind=k, seed=i) for i, (x, k) in enumerate(((-13, "mix"), (-8, "sacks"), (9, "casks"), (13, "crates")))]
def S12a():
    begin("S12a", over=1.35); s = S.barque(brace=-36, seed=8); flag_on(s); s.location = (0, 0, 1.5); _loaddock(); crane(-1.1, 8.0, yaw=deg(-72), reach=9.0, h=11.5); c = K.group(lambda: ([crate(p_, (1.5, 1.4, 1.25), 0, t_) for p_, t_ in (((-.78, 0, .1), "#e2c594"), ((.78, 0, .1), "#cfae7c"), ((0, 0, 1.37), "#dcbb88"))], box("tray", (0, 0, .04), (3.3, 1.6, .09), pbr("rough_wood", .9, "#b98f5c", local=True)), wires("sling", [((sx * 1.6, sy * .78, .06), (0, 0, 4.1), .035) for sx in (1, -1) for sy in (1, -1)] + [((0, 0, 4.1), (0, 0, 14), .04)], mat("prope", "#a98d5b", .95, grime=.5))), (1.68, -.55, 6.9), name="load"); K.camera((3.0, -41, 6.6), (0.3, 0, 9.6), 33); return {"ship": [s], "load": [c]}, True
def S12b():
    begin("S12b", over=1.6, tall=1.28); s = S.barque(brace=-36, seed=8, load="deck"); s.location = (.0, 0, .62); quay(-60, 60, 4.7, 30, face=(-1,)); warehouse(3.2, 15, 19, 13.5, YEL(), 4, 5, None, 0, 12, True, True, 2); warehouse(-16, 14, 17, 11, RED(), 4, 5, None, 0, 12, True, True, 1)
    c = K.group(lambda: (crate((0, 0, 0), (1.15, 1.05, 1.0), 0, "#d6b98a"), wires("sling", [((sx * .57, sy * .52, 1.0), (0, 0, 1.9), .022) for sx in (1, -1) for sy in (1, -1)] + [((0, 0, 1.9), (0, 0, 12), .022)], mat("prope", "#a98d5b", .95, grime=.5))), (1.0, -3.0, 4.6), name="load"); K.camera((.1, -11.5, 2.3), (.05, 0, 2.35), 32); return {"ship": [s], "load": [c]}, True
def S13():
    begin("S13", over=1.35, tall=1.1); s = S.barque(brace=-36, seed=8, load="deck"); s.location = (1.0, 5.2, 0.0); flag_on(s); quay(-30, 30, -22, -7.4, face=(1,), bollards=((-2.7, -8.1), (3.0, -8.1))); K.group(lambda: quay(-60, 60, 9.9, 34, face=(-1,))); warehouse(-12, 20, 17, 11, RED(), 4, 5, None, 0, 12, True, True, 1); warehouse(7, 21, 19, 13, YEL(), 4, 5, None, 0, 12, True, True, 2); rope_coil(-1.9, -8.3); pile(3.2, -9.6, kind="casks", seed=4, rot=.1); K.camera((.1, -15.6, 2.95), (.1, 0, 2.72), 40); return {"ship": [s]}, True
# ---------------------------------------------------------------- open sea
def S2b():
    begin("S2b", over=1.3, tall=1.15); s = S.barque(sails="storm", brace=-42, load="deck", seed=3); s.location = (0, 0, -1.62); K.camera((7.6, -13.2, 3.1), (-.6, 0, 3.1), 31); return {"ship": [s]}, True
def S2c():
    begin("S2c", over=1.4, tall=1.25); s = S.barque(sails="storm", brace=-42, load="deck", seed=3); s.location = (0, 0, -1.62); K.camera((1.5, -9.7, 1.95), (-.05, -3.4, 1.28), 33); return {"ship": [s]}, True
def buoy(loc, text="HOPEWELL", r=.38):
    from PIL import Image, ImageDraw
    N = 1400; im = Image.new("RGB", (N, N), "#e6dcc2"); d = ImageDraw.Draw(im); f = K.font("AlfaSlabOne-Regular", 150); c = N / 2
    for q in range(4): a = 45 + 90 * q; d.pieslice([0, 0, N, N], a - 9, a + 9, fill="#a5281f")
    def arc(tx, mid, flip):
        R_ = c * .76; wd = [d.textlength(ch, font=f) for ch in tx]; tot = sum(wd) * 1.06 / R_; a = mid - tot / 2 * (1 if not flip else -1)
        for ch, w in zip(tx, wd): h = w * 1.06 / R_ / 2; a += h * (1 if not flip else -1); g = Image.new("L", (260, 260), 0); ImageDraw.Draw(g).text((130, 130), ch, font=f, fill=255, anchor="mm"); g = g.rotate(-math.degrees(a) - 90 + (180 if flip else 0), resample=Image.BICUBIC); im.paste((20, 28, 52), (int(c + math.cos(a) * R_ - 130), int(c + math.sin(a) * R_ - 130)), g); a += h * (1 if not flip else -1)
    arc(text, -math.pi / 2, False); arc("LONDON", math.pi / 2, True); m = K.pic(K.save(im, "buoy.png"), .7); P = []; nr, nt = 56, 18; R0, t0 = r * .76, r * .25
    for i in range(nr): a = 2 * math.pi * i / nr; P.append([((R0 + t0 * math.cos(b)) * math.cos(a), t0 * .8 * math.sin(b), (R0 + t0 * math.cos(b)) * math.sin(a)) for b in np.linspace(0, 2 * math.pi, nt, endpoint=False)])
    P.append(P[0]); o = grid("buoy", P, m, closed=True); uv = o.data.uv_layers.new(name="UVMap"); co = np.array([v.co for v in o.data.vertices]); li = np.array([l.vertex_index for l in o.data.loops]); uv.data.foreach_set("uv", np.stack([co[li, 0] / (2 * r) + .5, co[li, 2] / (2 * r) + .5], 1).ravel()); w = wires("grab", [((r * 1.03 * math.cos(a), -.02, r * 1.03 * math.sin(a)), (r * 1.10 * math.cos(a + .2), -.02, r * 1.10 * math.sin(a + .2)), .012) for a in np.arange(0, 6.28, .2)], mat("prope", "#a98d5b", .95, grime=.5)); w.parent = o; e = K.empty("buoy"); o.parent = e; e.location = loc; return e
def S5():
    begin("S5"); s = S.barque(sails="storm", brace=-35, load="deck", seed=5); s.location = (2.4, 28, -1.5); s.rotation_euler = (0, 0, deg(62)); b = buoy((.35, -6.3, .16)); b.rotation_euler = (deg(-38), deg(14), deg(8)); K.camera((0, -10.4, 1.9), (-.4, 20, 4.6), 36); return {"ship": [s], "buoy": [b]}, True
# ---------------------------------------------------------------- modern ships
def S14a():
    begin("S14a"); s = S.container(); far = [K.copy(s, p, deg(r), sc) for p, r, sc in (((-420, 620, 0), 20, 1.0), ((380, 900, 0), 160, 1.0), ((60, 1500, 0), 5, 1.0))]; K.camera((118, -92, 15), (16, 0, 14), 33); return {"ship": [s]}, True
def S14b():
    begin("S14b", over=1.2, tall=1.08); s = S.container(); s.location = (0, 0, .35); K.camera((3.0, -22.5, 4.2), (1.2, -11.5, 2.3), 36); return {"ship": [s]}, True
def _tower(c, k):
    """office tower wall: rows of windows (brick texture used as a grid)"""
    m = bpy.data.materials.new("tower"); m.use_nodes = True; nt = m.node_tree; b = nt.nodes["Principled BSDF"]; t = nt.nodes.new("ShaderNodeTexBrick"); t.offset = 0; t.inputs["Color1"].default_value = lin("#41566b"); t.inputs["Color2"].default_value = lin("#5c7288"); t.inputs["Mortar"].default_value = lin(c); t.inputs["Scale"].default_value = 1; t.inputs["Mortar Size"].default_value = (.9, .7, 1.1, .8)[k]; t.inputs["Brick Width"].default_value = (3.4, 4.2, 3.8, 5.0)[k]; t.inputs["Row Height"].default_value = 3.6; g = nt.nodes.new("ShaderNodeNewGeometry"); s = nt.nodes.new("ShaderNodeSeparateXYZ"); q = nt.nodes.new("ShaderNodeCombineXYZ"); nt.links.new(g.outputs["Position"], s.inputs[0]); nt.links.new(s.outputs[0], q.inputs[0]); nt.links.new(s.outputs[2], q.inputs[1]); nt.links.new(q.outputs[0], t.inputs["Vector"]); nt.links.new(t.outputs[0], b.inputs["Base Color"]); b.inputs["Roughness"].default_value = .4; return m
def S15():
    begin("S15"); rg = random.Random(3); m = [_tower(c, k) for k, c in enumerate(("#8f9fae", "#b3a999", "#7f93a6", "#a5adb2"))]
    for i in range(70): h = rg.uniform(18, 95) * math.exp(-abs(i - 38) / 26); w = rg.uniform(14, 26); box("bld", (-430 + i * 12.5, 620 + rg.uniform(0, 90), h / 2), (w, 18, h), m[i % 4]); (box("top", (-430 + i * 12.5, 628, h + 3), (w * .55, 12, 8), m[(i + 1) % 4]), tube("ant", (-430 + i * 12.5, 628, h + 6), (-430 + i * 12.5, 628, h + 22), .5, IRONB(), 6)) if h > 55 else None
    grid("shore", [[(x, 560 + 10 * math.sin(x / 60), 0) for x in range(-900, 901, 60)], [(x, 600, 5 + 3 * math.sin(x / 90)) for x in range(-900, 901, 60)], [(x, 900, 14 + 9 * math.sin(x / 130)) for x in range(-900, 901, 60)]], mat("shore", "#5d7350", .9, grime=.5))
    def carton(w, d, h, tx, c):
        def mk():
            m = K.paint("#c49a66", .85, .25); box("crt", (0, 0, h / 2), (w, d, h), m, bevel=.006); box("tape", (0, 0, h / 2), (.07, d + .004, h + .004), K.paint("#dcc08c", .4, .1)); f = K.sign("c_" + tx.replace("?", "q"), w * .9, h * .62, "#c49a66", [(tx, "AlfaSlabOne-Regular", .72, .52, c)], None, 500, .15); quad("lab", (0, -d / 2 - .004, h * .5), w * .9, h * .62, K.pic(f, .85))
        return K.group(mk, (0, 0, 0))
    B = {}; z = 1.52
    for i, (tx, w, h, c) in enumerate((("WORK", .74, .40, "#3a2312"), ("BILLS", .66, .36, "#7a1f1a"), ("PHONE", .60, .33, "#1d3a63"), ("?", .46, .34, "#3a2312"))): g = carton(w, .46, h, tx, c); g.location = ((0, .03, -.02, .02)[i], -.9, z); g.rotation_euler = (0, 0, (.04, -.07, .09, -.12)[i]); z += h + .004; B[f"box{i + 1}"] = [g]
    K.camera((0, -4.7, 1.22), (0, 0, 1.50), 36); return B, True
# ---------------------------------------------------------------- prison cell
def S4():
    begin("S4", over=1.35); K.flat_world("#b9c4d2", 2.6); st = pbr("medieval_blocks_05", 1.7, "#d9d9d6", grime=.45, bright=1.3, sat=.45); pl = pbr("medieval_blocks_05", 1.9, "#c6c8c8", grime=.5, bright=1.1, sat=.4); wall("back", (-1.9, .7), (1.9, .7), 0, 3.3, pbr("plastered_wall", 2.6, "#a9aba6", grime=.55, sat=.5), [(.55, 1.40, 2.02, 2.95)], .55); wall("left", (-1.9, -5), (-1.9, .7), 0, 3.3, pl, (), .3); wall("right", (1.9, .7), (1.9, -5), 0, 3.3, pl, [(1.1, 2.15, .0, 2.25)], .35); K.ground("floor", -2, 2, -5, .8, pbr("cobblestone_floor_04", 1.9, "#c6c6c2", grime=.4, coat=.25, bright=1.35, sat=.5)); box("ceil", (0, -2, 3.36), (4, 6.2, .12), pl)
    ir = mat("cbars", "#22262b", .42, metal=.7, grime=.7); cx = -1.9 + .975; [tube("bar", (cx + k, .95, 2.0), (cx + k, .95, 2.98), .022, ir, 10) for k in (-.27, -.09, .09, .27)]; box("hb", (cx, .95, 2.5), (.86, .03, .045), ir); box("sill", (cx, .62, 1.97), (1.05, .25, .1), COPING(), bevel=.02); sun = quad("glow", (cx, 1.35, 2.5), 1.6, 1.6, mat("csky", "#dfe9f5", .5, emit="#dceafa", estr=7.0)); l = K.area((cx - .5, 2.2, 3.5), (.45, -1.2, .6), .8, 9000, "#fff0d2"); l.data.spread = deg(30)
    d = pbr("dark_wood", .9, "#a9896a", local=True); box("door", (2.06, -.92, 1.12), (.09, 1.05, 2.25), d); [box("strap", (2.0, -.92, z), (.03, 1.05, .09), ir) for z in (.35, 1.15, 1.95)]; box("hatch", (2.0, -.92, 1.55), (.03, .34, .24), ir); ph("wooden_bucket_02", (1.35, .28, 0), .4, size=.36); wood = pbr("weathered_planks", 1.4, "#b09a7c", local=True); box("bed", (-1.32, -.95, .46), (.86, 2.5, .08), wood, bevel=.012); [box("leg", (-1.32 + sx * .36, -.95 + sy * 1.1, .22), (.08, .08, .44), wood) for sx in (1, -1) for sy in (1, -1)]; K.sheet("blanket", 1, 1, K.cloth("#6f6350", .95, .05), lambda u, v: (-1.78 + u * .95, -2.1 + v * 1.25, .56 + .014 * math.sin(u * 9 + v * 5) + .012 * math.sin(v * 17) - 2.0 * max(0, u - .93)), 30, 24); K.sheet("pillow", 1, 1, K.cloth("#a8a08c", .95, .05), lambda u, v: (-1.68 + u * .72, -.35 + v * .48, .52 + .10 * math.sin(math.pi * u) ** .5 * math.sin(math.pi * v) ** .5), 16, 12)
    [tube("chain", (1.15 + .0, .66, 2.35 - i * .09), (1.15, .66, 2.28 - i * .09), .018, ir, 8) for i in range(9)]; K.revolve("cuff", [(-.02, .085), (.02, .085), (.02, .07), (-.02, .07)], ir, 20, "y", (1.15, .64, 1.48)); ph("wooden_stool_01", (.95, -.25, 0), .3, size=.44); ph("brass_goblets", (.95, -.25, .44), 0, size=.14, only=None) if False else None; K.area((1.2, -4.6, 2.8), (0, 0, 1.3), 2.2, 700, "#cddbee"); K.camera((.25, -4.35, 1.62), (.05, .2, 1.50), 33); return {}, False
# ---------------------------------------------------------------- ship owner's office
def S6():
    begin("S6", over=1.25); K.world("kloofendal_48d_partly_cloudy_puresky", .9, 60); K.sun(70, 34, 3.2, 1.2); wp = pbr("decrepit_wallpaper", 1.6, "#a9c4ae", sat=.6, bright=1.5); pan = pbr("rosewood_veneer1", 1.3, "#e0b48a", coat=.3, sat=.85, bright=1.25); wall("back", (-3.2, 3.0), (3.2, 3.0), 0, 3.9, wp, [(3.55, 5.25, 1.15, 3.35)], .35); box("wains", (-.0, 2.96, .5), (6.4, .07, 1.0), pan); [box("pan", (x, 2.91, .5), (.72, .03, .66), pan, bevel=.02) for x in np.arange(-2.8, 3, .9)]; box("dado", (0, 2.92, 1.02), (6.4, .12, .09), pan, bevel=.02); box("corn", (0, 2.9, 3.82), (6.4, .25, .18), K.paint("#d9ccae", .6, .3), bevel=.04); wall("left", (-3.2, -4), (-3.2, 3.0), 0, 3.9, wp, (), .2); wall("right", (3.2, 3.0), (3.2, -4), 0, 3.9, wp, (), .2); K.ground("floor", -3.3, 3.3, -4, 3.1, pbr("oak_wood_planks", 1.6, "#b98b5e", coat=.3)); box("ceil", (0, -.5, 3.95), (6.6, 7.2, .1), K.paint("#cfc3a6", .8, .2)); K.sash((1.2, 3.0, 2.25), 1.7, 2.2, K.paint("#e6dec8", .5, .3), .3, muntins=(2, 2)); [K.sheet("curt", 1, 1, K.cloth("#7c1f24"), lambda u, v, sg=sg: (1.2 + sg * (1.0 - u * (.30 + .16 * v * v)), 2.90 + .022 * math.sin(u * 30 + v * 2), 1.12 + v * 2.36), 40, 8) for sg in (1, -1)]; tube("rod", (.05, 2.89, 3.49), (2.35, 2.89, 3.49), .022, K.BRASS(), 12)
    b = S.barque(name="outside", brace=-30, cheap=True, funnel=True); b.location = (9, 46, -6.5); b.rotation_euler = (0, 0, deg(12)); warehouse(-3, 84, 22, 13, RED(), 4, 5); warehouse(21, 86, 20, 11, YEL(), 4, 5); warehouse(42, 84, 20, 12, RED(), 4, 5); K.ground("harb", -60, 90, 12, 90, mat("harbw", "#4c6068", .12), -6.5)
    dk = pbr("rosewood_veneer1", 1.1, "#d69a68", local=True, coat=.5, sat=.9, bright=1.15); box("dtop", (0, .1, .80), (2.7, 1.25, .07), dk, bevel=.018); box("dleather", (0, .08, .838), (2.3, .92, .006), pbr("fabric_leather_01", .8, "#4f7a52", sat=.5)); [(box("ped", (sx * .95, .1, .39), (.68, 1.1, .76), dk, bevel=.012), [box("drw", (sx * .95, -.455, .17 + i * .235), (.56, .03, .2), dk, bevel=.012) for i in range(3)], [K.revolve("knob", [(-.49, .0), (-.49, .022), (-.47, .012), (-.45, .012)], K.BRASS(), 14, "y", (sx * .95, 0, .17 + i * .235)) for i in range(3)]) for sx in (1, -1)]; box("mod", (0, .45, .45), (1.3, .04, .62), dk)
    x0, y0, w, d_, h = -.56, .02, .98, .46, .50; z0 = .842; box("tbase", (x0, y0, z0 + .014), (w + .05, d_ + .05, .028), K.BRASS(), bevel=.006); [box("edge", (x0 + sx * w / 2, y0 + sy * d_ / 2, z0 + .028 + h / 2), (.018, .018, h), K.BRASS()) for sx in (1, -1) for sy in (1, -1)]; [box("edge", (x0, y0 + s * d_ / 2, z0 + .03 + h), (w + .018, .018, .016), K.BRASS()) for s in (1, -1)]
    fw = mat("toywood", "#8a4f28", .35, coat=.5); t = S.barque(name="toy", brace=-34, cheap=True, boats=False, colour="#7a2d1c", boot="#caa24a", stripe="#efe5c8", wear=.1, sails="set"); t.scale = (.0205,) * 3; t.location = (x0, y0, z0 + .028 + .37)
    paper = lambda n, L_: K.pic(K.sign(n, .62, .36, "#efe4c6", L_, "#7a5a2c", 1500, .18), .8)
    for nm, x, L_ in (("worth", -.55, [("SHIP WORTH", "AlfaSlabOne-Regular", .26, .28, "#3a2a18"), ("£2,000", "AlfaSlabOne-Regular", .44, .67, "#1d4f2a")]), ("insured", .60, [("INSURED FOR", "AlfaSlabOne-Regular", .26, .28, "#3a2a18"), ("£6,000", "AlfaSlabOne-Regular", .44, .67, "#a0201c")])): quad("card", (x, -.43, z0 + .135), .46, .267, paper(nm, L_), (deg(-14), 0, 0)); box("stand", (x, -.385, z0 + .07), (.16, .07, .13), K.BRASS(), (deg(-14), 0, 0), bevel=.01)
    tt = (-2.15, 2.72); box("shelf", (tt[0], tt[1], 1.45), (1.5, .42, 2.9), pan, bevel=.01); [box("gap", (tt[0], tt[1] - .2, .35 + i * .56), (1.34, .1, .47), mat("shelfin", "#241409", .9)) for i in range(5)]; rg = random.Random(4)
    for i in range(5):
        x = tt[0] - .62
        while x < tt[0] + .58: bw = rg.uniform(.035, .075); bh = rg.uniform(.30, .42); box("book", (x + bw / 2, tt[1] - .26, .12 + i * .56 + bh / 2), (bw - .004, .2, bh), mat(f"bk{rg.randint(0, 6)}", ("#6e1f1c", "#1f3b2c", "#23304f", "#7a5a24", "#402417", "#8a7a52", "#512a3d")[rg.randint(0, 6)], .6), bevel=.004); x += bw
    ph("vintage_grandfather_clock_01", (-.72, 2.74, 0), 0, size=2.45)
    cy = 2.53; K.revolve("dial", [(-.006, .01), (-.006, .185), (.006, .185)], mat("dialf", "#efe6cc", .5), 48, "y", (-.72, cy, 2.0)); K.revolve("dring", [(-.012, .20), (-.012, .178), (.01, .178), (.01, .20)], K.BRASS(), 48, "y", (-.72, cy, 2.0)); [box("tick", (-.72 + math.sin(q_) * .15, cy - .009, 2.0 + math.cos(q_) * .15), (.012, .004, .035), mat("dtick", "#17130f", .5), (0, q_, 0)) for q_ in [i * math.pi / 6 for i in range(12)]]; [box("hand", (-.72 + math.sin(q_) * l / 2, cy - .013, 2.0 + math.cos(q_) * l / 2), (.016, .004, l), mat("dhand", "#101014", .5), (0, q_, 0)) for q_, l in ((deg(312), .09), (deg(60), .135))]; ph("fancy_picture_frame_01", (2.83, 2.9, 2.3), 0, size=.9); ph("ArmChair_01", (0, 1.55, 0), math.pi, size=1.35); ph("vintage_oil_lamp", (1.18, .36, .842), 0, size=.44); ph("book_encyclopedia_set_01", (1.16, -.20, .842), .4, size=.16); ph("seadogs_compass", (.14, -.36, .842), .3, size=.07)
    K.area((-.8, -3.4, 3.2), (0, .8, 1.3), 2.6, 420, "#ffe6c4"); K.area((2.4, 2.2, 3.4), (-.4, .2, .9), 1.2, 160, "#f4f6ff"); K.lamp((1.18, .36, 1.18), 14, "#ffb765", .05); K.camera((.12, -3.05, 1.82), (.05, .7, 1.45), 34); return {"toy": [t]}, False
# ---------------------------------------------------------------- House of Commons, 1875
def S8():
    begin("S8", over=1.25); K.flat_world("#fff0dc", 1.1); ow = pbr("dark_paneled_wood", 2.0, "#ffdca8", coat=.2, sat=.75, bright=3.0); wd = pbr("oak_wood_planks", 1.6, "#a06a38", coat=.3); wdl = pbr("oak_wood_planks", 1.6, "#a06a38", local=True, coat=.3); lt = pbr("fabric_leather_01", .9, "#5fae74", sat=.0, local=True, coat=.15, bright=1.3); gold = mat("ggold", "#c99a3c", .32, metal=1.0); Wd, Ln = 6.6, 21.0; stn = pbr("large_sandstone_blocks_01", 2.2, "#cdb994")
    K.ground("floor", -7, 7, -5, Ln, pbr("velour_velvet", 1.2, "#4b7a50", sat=.3)); [K.ground("stripe", sx * 1.55 - .05, sx * 1.55 + .05, -5, 15.5, mat("redline", "#a3201f", .9), .006) for sx in (1, -1)]
    for sx in (1, -1):                                                                                                     # four rising rows of green benches on each side
        for r in range(4):
            x, z = sx * (2.25 + r * 1.05), r * .36; box("tier", (sx * (2.25 + r * 1.05 + 2.2), 6, z / 2 - .02), (5.2, 20, z + .01), wd) if r else None; box("seat", (x + sx * .12, 6, z + .40), (.55, 19, .16), lt, bevel=.05); box("sbase", (x + sx * .12, 6, z + .17), (.5, 19, .34), wd); box("back", (x + sx * .46, 6, z + .78), (.14, 19, .66), lt, (0, sx * deg(8), 0), bevel=.05); box("cap", (x + sx * .52, 6, z + 1.14), (.17, 19, .07), wd, bevel=.02); [box("end", (x + sx * .3, y, z + .62), (.72, .09, 1.18), wdl, bevel=.03) for y in (-3.4, 2.4, 8.4, 15.5)]
        w0 = sx * (Wd + .2); wall("side", *(((-Wd - .2, -5), (-Wd - .2, Ln)) if sx < 0 else ((Wd + .2, Ln), (Wd + .2, -5))), 0, 5.0, ow, (), .25); box("gal", (sx * (Wd - .85), 8, 4.5), (2.1, 26, .22), wd); box("galf", (sx * (Wd - 1.9), 8, 4.95), (.14, 26, .85), ow); box("galr", (sx * (Wd - 1.92), 8, 5.42), (.24, 26, .09), wd, bevel=.02); box("galm", (sx * (Wd - 1.94), 8, 4.5), (.2, 26, .12), gold)
        for y in np.arange(-2, 21, 2.9):
            tube("col", (sx * (Wd - 1.85), y, 1.2), (sx * (Wd - 1.85), y, 4.4), .085, wd, 12); [tube("br", (sx * (Wd - 1.85), y, 3.7), (sx * (Wd - 1.85), y + k, 4.38), .05, wd, 8) for k in (-.7, .7)]
            for k in range(4): a = y - 1.45 + .36 + k * .72; box("gp", (sx * (Wd - 1.99), a, 4.95), (.05, .5, .6), wdl, bevel=.03); K.revolve("qf", [(-.02, .17), (.02, .17), (.02, .11), (-.02, .11)], gold, 16, "x", (sx * (Wd - 2.02), a, 4.95))
        for y in np.arange(-.5, 21, 2.9): gothic(sx * (Wd + .25), y, 6.1, 1.5, 3.4, stn, sx)
        wall("upper", *(((-Wd - .6, -5), (-Wd - .6, Ln)) if sx < 0 else ((Wd + .6, Ln), (Wd + .6, -5))), 5.0, 11.2, stn, [(q - .75 if sx < 0 else q - .75, q + .75 if sx < 0 else q + .75, 6.1, 9.1) for q in [(y + 5 if sx < 0 else Ln - y) for y in np.arange(-.5, 21, 2.9)]], .3)
    wall("end", (-7.5, Ln), (7.5, Ln), 0, 11.2, stn, [(7.5 + c - .8, 7.5 + c + .8, 5.6, 9.6) for c in (-4.4, -2.2, 0, 2.2, 4.4)], .35); box("endp", (0, Ln - .1, 2.4), (13.4, .12, 4.8), ow); [gothic(c, Ln + .1, 5.6, 1.6, 4.4, stn, 0) for c in (-4.4, -2.2, 0, 2.2, 4.4)]
    for y in np.arange(-3.4, 21.5, 2.9): [tube("rib", (sx * 7.0, y, 9.6), (0, y, 11.6), .15, wd, 8) for sx in (1, -1)]; [tube("rib2", (sx * 7.0, y, 7.6), (sx * 3.6, y, 10.6), .11, wd, 8) for sx in (1, -1)]
    [box("ceil", (sx * 3.5, 8, 10.75), (7.4, 27, .15), pbr("dark_paneled_wood", 2.2, "#ffd9a6", sat=.8, bright=2.6), (0, sx * deg(16), 0)) for sx in (1, -1)]
    def chair(): box("dais", (0, 0, .25), (3.0, 1.8, .5), wd, bevel=.03); box("seat", (0, -.1, .95), (.95, .7, .2), lt, bevel=.05); box("bk", (0, .3, 1.9), (1.15, .18, 2.2), lt, bevel=.05); [box("arm", (sx * .55, -.1, 1.2), (.14, .75, .5), wd, bevel=.03) for sx in (1, -1)]; [tube("post", (sx * .75, .25, .5), (sx * .75, .25, 4.2), .09, wd, 10) for sx in (1, -1)]; box("can", (0, 0, 4.2), (2.0, 1.2, .25), wd, bevel=.04); [revolve("fin", [(4.3, .12), (4.9, .05), (5.3, .005)], gold, 8, "z", (x, -.4, 0)) for x in (-.85, 0, .85)]; grid("arms", [[(-.6, -.62, 4.32), (.6, -.62, 4.32)], [(0, -.6, 5.1), (.001, -.6, 5.1)]], gold, smooth=False)
    K.group(chair, (0, 17.6, 0)); box("table", (0, 12.2, .82), (1.55, 3.6, .1), wdl, bevel=.02); box("tb", (0, 12.2, .42), (1.25, 3.2, .8), wdl); [box("bk", (rx, ry, .93), (.34, .24, .12), mat(f"tb{i}", c, .6), (0, 0, rx), bevel=.01) for i, (rx, ry, c) in enumerate(((-.45, 10.9, "#6e1f1c"), (.4, 11.3, "#23304f"), (-.3, 12, "#1f3b2c"), (.45, 12.6, "#7a5a24"))) ]; [box("desp", (sx * .5, 10.7, 1.02), (.42, .5, .3), pbr("rosewood_veneer1", 1.0, "#8a5a34", local=True), bevel=.02) for sx in (1, -1)]; tube("mace", (-.1, 10.55, 1.02), (.75, 10.95, 1.02), .05, gold, 12)
    for y in (3.5, 10, 16): ring = [(math.cos(a) * .85, y + math.sin(a) * .85, 7.6) for a in np.linspace(0, 2 * math.pi, 25)]; wires("chan", [(ring[i], ring[i + 1], .035) for i in range(24)] + [((0, y, 11.3), (0, y, 8.6), .025)] + [((0, y, 8.6), ring[i], .015) for i in range(0, 24, 4)], gold, 6); [(revolve("cand", [(7.6, .05), (7.72, .05), (7.72, .03), (7.9, .03), (7.9, .001)], mat("wax", "#f3ead2", .5), 10, "z", ring[i][:2] + (0,)), revolve("flm", [(7.9, .012), (7.95, .028), (8.03, .002)], mat("gflame", "#ffd68a", .5, emit="#ffc468", estr=18), 8, "z", ring[i][:2] + (0,))) for i in range(0, 24, 3)]; K.lamp((0, y, 7.4), 650, "#ffd39a", .6)
    K.area((0, -4.5, 7.0), (0, 5, 1.6), 5, 2600, "#ffedd2"); K.area((-5.2, 5, 8.6), (1, 6, .5), 4.0, 2400, "#f2f4ff"); K.camera((.15, -4.6, 2.35), (.05, 8, 3.42), 29); return {}, False
def gothic(x, y, z, w, h, m, side):
    """pointed window with stone tracery and coloured glass; side 0 = faces -y, +-1 = on a side wall"""
    def mk():
        gl = mat("gglass", "#f4ead0", .2, emit="#f2ead6", estr=2.6); tint = [mat("gg1", "#b43a2e", .3, emit="#c6492f", estr=1.5), mat("gg2", "#2f5fa8", .3, emit="#3c6fc0", estr=1.5), mat("gg3", "#d9a531", .3, emit="#e0b03c", estr=1.6)]; quad("gl", (0, .12, h / 2), w, h, gl); [box("mul", (k * w / 6, .02, h * .40), (.07, .14, h * .80), m, bevel=.01) for k in (-1, 1)]; [box("trs", (0, .02, h * q), (w, .12, .07), m) for q in (.30, .62)]; seg = []
        for c in (-w / 3, 0, w / 3): [seg.append(((c + sg * w / 6 * math.cos(a), -.0, h * .74 + w / 4 * math.sin(a)), (c + sg * w / 6 * math.cos(a + .26), -.0, h * .74 + w / 4 * math.sin(a + .26)), .035)) for sg in (1, -1) for a in np.arange(0, 1.5, .26)]; quad("shield", (c, .09, h * .47), w / 5.5, w / 4.6, tint[int(round((c / w + .5) * 3)) % 3])
        wires("trac", seg, m, 6); box("arch", (0, -.02, h + .05), (w + .25, .2, .14), m, bevel=.02); [box("jam", (sx * (w / 2 + .04), -.02, h / 2), (.12, .2, h), m, bevel=.02) for sx in (1, -1)]
    K.group(mk, (x, y, z), 0 if side == 0 else (-math.pi / 2 if side > 0 else math.pi / 2))
# ---------------------------------------------------------------- newspaper press room
def S9a():
    begin("S9a"); K.flat_world("#d6dee8", 1.5); br = pbr("factory_brick", 2.0, "#f2d6c2", grime=.35, bright=1.5, sat=.8); wall("back", (-4, 3.2), (4, 3.2), 0, 5.6, br, [(1.0, 2.9, 2.4, 4.7), (5.1, 7.0, 2.4, 4.7)], .4); wall("left", (-4, -5), (-4, 3.2), 0, 5.6, br, (), .2); wall("right", (4, 3.2), (4, -5), 0, 5.6, br, (), .2); K.ground("floor", -4, 4, -5, 3.3, pbr("wood_floor_worn", 2.0, "#d8c2a2", coat=.1, sat=.8)); box("ceil", (0, -1, 5.65), (8, 8.6, .1), pbr("weathered_planks", 2.0, "#c9b79c")); [box("joist", (0, y, 5.45), (8, .2, .34), pbr("oak_wood_planks", 1.2, "#8f6a45")) for y in np.arange(-3.5, 3.2, 1.3)]
    fr = K.paint("#e0d6c0", .6, .5); [(quad("sky", (x, 3.9, 3.55), 2.4, 2.8, mat("psky", "#e6eef7", .5, emit="#e3eefb", estr=4.5)), [box("mu", (x + k * .475, 3.3, 3.55), (.05, .07, 2.3), fr) for k in (-2, -1, 0, 1, 2)], [box("mu", (x, 3.3, 2.4 + k * .575), (1.9, .07, .05), fr) for k in range(5)]) for x in (-2.05, 2.05)]
    gr = mat("pgreen", "#2f6450", .35, coat=.5, grime=.5); st = mat("psteel", "#a9adb0", .28, metal=.9, grime=.3); bk = mat("pblack", "#17191b", .4, coat=.3, grime=.4); br_ = K.BRASS(); paper = mat("newsweb", "#ece5d2", .85); y0, y1 = .15, 1.85
    for y in (y0 - .1, y1 + .1):                                                                                          # cast side frames with open arches
        for i_, (a, b_, r) in enumerate((((-1.95, 0), (-1.7, 2.05), .11), ((1.75, 0), (1.35, 2.55), .12), ((-1.7, 2.05), (-.4, 2.75), .10), ((-.4, 2.75), (1.35, 2.55), .10), ((-.55, 0), (-.4, 2.75), .09), ((.55, 0), (.45, 2.65), .09), ((-1.9, .75), (1.7, .75), .08), ((-1.8, 1.5), (1.5, 1.5), .07))): box("frame", ((a[0] + b_[0]) / 2, y, (a[1] + b_[1]) / 2), (r * 1.7, .12 + .008 * i_, math.hypot(b_[0] - a[0], b_[1] - a[1])), gr, (0, math.atan2(b_[0] - a[0], b_[1] - a[1]), 0), bevel=.03)
        box("foot", (0, y, .06), (4.3, .3, .12), gr, bevel=.03); [K.revolve("boss", [(-.05, .01), (-.05, .15), (.05, .15), (.05, .01)], br_, 20, "y", (cx, y + (-.1 if y < 1 else .1), cz)) for i, (cx, cz) in enumerate(CYL[:, :2]) if y > 1 or i not in (1, 2, 5)]
    for i, (cx, cz, r) in enumerate(CYL): K.revolve("cyl", [(y0, .01), (y0, r), (y1, r), (y1, .01)], (bk if i in (1, 3) else st) if i != 0 else paper, 48, "y", (cx, 0, cz), crease=30)
    rollers = ((-.9, 2.35, .07), (-.55, 2.5, .05), (.25, 2.42, .07), (.75, 2.28, .06), (-1.15, 1.0, .06), (.1, .55, .06)); [K.revolve("rol", [(y0, .01), (y0, r), (y1, r), (y1, .01)], st if i % 2 else bk, 20, "y", (cx, 0, cz)) for i, (cx, cz, r) in enumerate(rollers)]
    def fly(): K.revolve("fly", [(-.07, 1.02), (.07, 1.02), (.07, .88), (-.07, .88)], gr, 60, "y", (1.0, -.25, 1.15)); [tube("spoke", (1.0, -.25, 1.15), (1.0 + math.cos(a) * .92, -.25, 1.15 + math.sin(a) * .92), .04, gr, 8) for a in np.arange(6) * math.pi / 3 + .2]; K.revolve("hub", [(-.14, .01), (-.14, .13), (.14, .13), (.14, .01)], br_, 20, "y", (1.0, -.25, 1.15))
    L = {"fly": [K.group(fly)]}; L.update({f"gear{i}": [K.group(lambda: gear(cx, -.02, cz, r, gr, n))] for i, (cx, cz, r, n) in enumerate(GEARS)}); P = webpath(); W_ = [[(x, y, z) for y in (y0 + .12, y1 - .12)] for x, z in P]; L["web"] = [grid("web", W_, paper)]; box("tabl", (-2.55, 1.0, .74), (1.15, 1.7, .06), pbr("rough_wood", 1.0, "#c9a070", local=True), bevel=.01); [box("tl", (-2.55 + a, 1.0 + b_, .36), (.09, .09, .72), pbr("rough_wood", 1.0, "#a8834f", local=True)) for a in (-.48, .48) for b_ in (-.75, .75)]
    def stack(x, y, n, rot, z): [box("np", (x + math.sin(i * 7.1) * .012, y + math.cos(i * 5.3) * .012, z + .006 + i * .0125), (.62, .82, .011), paper, (0, 0, rot + math.sin(i * 3.7) * .03)) for i in range(n)]; quad("front", (x, y, z + n * .0125 + .007), .60, .80, K.pic(front_page(), .85), (-math.pi / 2, 0, rot))
    stack(-2.55, .95, 20, .05, .77); stack(1.9, -1.55, 34, .25, 0); stack(2.65, -1.25, 26, -.2, 0); stack(-3.1, -1.7, 30, .1, 0); K.revolve("roll", [(0, .01), (0, .42), (1.3, .42), (1.3, .01)], paper, 40, "y", (3.2, .5, .42)); [cask((x, y, 0), .8, 1) for x, y in ((3.3, 2.5), (-3.4, 2.6))]
    for x in (-1.1, 1.6):                                                                                                 # gas lights: pipe, arm, two open flames in glass chimneys (no light bulbs in 1875)
        wires("gas", [((x, 1, 5.3), (x, 1, 4.05), .022), ((x - .34, 1, 4.05), (x + .34, 1, 4.05), .018)], br_); K.lamp((x, .9, 4.3), 110, "#ffc06a", .12)
        for q_ in (-.34, .34): revolve("burn", [(4.03, .05), (4.09, .06), (4.12, .085), (4.13, .02)], br_, 16, "z", (x + q_, 1, 0)); revolve("flm", [(4.13, .012), (4.17, .034), (4.22, .026), (4.30, .001)], mat("pglow", "#ffcf7a", .5, emit="#ffb24a", estr=9), 12, "z", (x + q_, 1, 0)); revolve("chim", [(4.12, .08), (4.20, .105), (4.30, .085), (4.44, .07)], K.glass("#f4f6f2", .02, .06), 18, "z", (x + q_, 1, 0))
    K.area((-1.6, -4.4, 4.2), (0, .5, 1.3), 2.6, 900, "#ffeeda"); K.area((0, 2.9, 4.4), (0, -1, 1.0), 3.4, 500, "#eaf2ff"); K.camera((.1, -5.0, 1.95), (-.1, .6, 2.0), 31); return L, False
GEARS = ((-.35, 1.95, .40, 34), (-.35, 1.17, .38, 32), (-1.05, 1.5, .30, 26))
CYL = np.array([(2.25, .98, .52), (-.35, 1.95, .36), (-.35, 1.17, .36), (.55, 1.95, .34), (.55, 1.20, .34), (-1.05, 1.5, .20)])
def webpath():
    """the endless paper: from the big roll, round the printing cylinders, over the top and down to the table (x, z)"""
    P = [(2.25, 1.51), (1.5, 2.45)]; arc = lambda cx, cz, r, a0, a1, n=14: [(cx + r * math.cos(a), cz + r * math.sin(a)) for a in np.radians(np.linspace(a0, a1, n))]; P += arc(.75, 2.36, .075, 60, 120, 4) + arc(.55, 1.95, .352, 60, -95, 16)[::1] + arc(.55, 1.20, .352, 92, 265, 16) + arc(-.35, 1.17, .372, -80, -265, 16) + arc(-.35, 1.95, .372, -88, 85, 16) + arc(-.55, 2.5, .06, 60, 110, 4) + arc(-.9, 2.35, .08, 70, 170, 6) + [(-1.35, 1.95), (-1.8, 1.45), (-2.1, 1.0), (-2.2, .86)]; return P
def gear(cx, y, cz, r, m, n):
    pts = []
    for i in range(n): a = 2 * math.pi * i / n; s = math.pi / n; pts += [(a - s * .5, r * 1.0), (a - s * .28, r * 1.09), (a + s * .28, r * 1.09), (a + s * .5, r * 1.0)]
    K.loft("gear", [[V((cx + math.cos(a) * q, yy, cz + math.sin(a) * q)) for a, q in pts] for yy in (y - .05, y + .05)], [m], crease=20.0); K.revolve("gh", [(-.08, .01), (-.08, r * .25), (.08, r * .25), (.08, .01)], K.BRASS(), 16, "y", (cx, y, cz))
def front_page():
    """own invented front page; the loud word is from the script"""
    from PIL import Image, ImageDraw
    p = f"{K.GEN}/pics/frontpage.png"
    if os.path.exists(p): return p
    W_, H_ = 1500, 2000; im = Image.new("RGB", (W_, H_), "#efe7d2"); d = ImageDraw.Draw(im); ink = "#1b1714"; C = lambda tx, fn, y, s, w=1380: d.text((W_ / 2, y), tx, font=K.fit(d, tx, fn, w, s), fill=ink, anchor="mm"); C("THE DAILY HARBOUR", "OldStandardTT-Bold", 110, 150); d.line([(60, 205), (1440, 205)], fill=ink, width=8); C("LONDON, JULY 1875", "OldStandardTT-Bold", 245, 52); d.line([(60, 285), (1440, 285)], fill=ink, width=4); C("“VILLAINS!”", "AlfaSlabOne-Regular", 470, 330); C("MR. PLIMSOLL ACCUSES THE SHIP OWNERS", "AlfaSlabOne-Regular", 675, 92); d.line([(60, 750), (1440, 750)], fill=ink, width=4); rg = random.Random(5); shipdraw(d, 750, 1120, 1.0, ink)
    for c in range(4):
        for l in range(44):
            y = 790 + l * 27; x0 = 70 + c * 345
            if 400 < x0 + 160 < 1100 and y < 1330: continue
            d.rectangle([x0, y, x0 + (320 if rg.random() > .12 else rg.randint(120, 260)), y + 11], fill="#4a443c")
    a = np.asarray(im, np.float32) * (1 - .10 * np.asarray(Image.fromarray((np.random.RandomState(2).rand(60, 45) * 255).astype(np.uint8)).resize((W_, H_), Image.BICUBIC), np.float32)[..., None] / 255); im = Image.fromarray(a.astype(np.uint8)); os.makedirs(K.GEN + "/pics", exist_ok=True); im.save(p); return p
def shipdraw(d, x, y, s, ink):
    """small engraved ship, very low in the water"""
    d.polygon([(x - 260 * s, y + 90 * s), (x + 300 * s, y + 70 * s), (x + 250 * s, y + 165 * s), (x - 230 * s, y + 165 * s)], fill=ink)
    for mx, h in ((-140, 250), (20, 290), (170, 240)):
        d.line([(x + mx * s, y + 90 * s), (x + mx * s, y - h * s)], fill=ink, width=int(9 * s))
        for q, w in ((.35, 105), (.6, 84), (.82, 60)): yy = y + 90 * s - (h + 90) * q * s; d.line([(x + (mx - w) * s, yy), (x + (mx + w) * s, yy)], fill=ink, width=int(7 * s)); d.polygon([(x + (mx - w * .9) * s, yy), (x + (mx + w * .9) * s, yy), (x + (mx + w) * s, yy + 62 * s), (x + (mx - w) * s, yy + 62 * s)], outline=ink, width=int(4 * s))
    for i in range(7): d.arc([x + (-350 + i * 95) * s, y + 135 * s, x + (-240 + i * 95) * s, y + 195 * s], 180, 360, fill=ink, width=int(7 * s))
# ---------------------------------------------------------------- the street: a crowd under the clock tower
def S9b():
    begin("S9b"); K.ground("road", -4.2, 4.2, -14, 90, pbr("cobblestone_floor_04", 2.4, "#a8a096", grime=.4, coat=.25)); [K.ground("pave", a, b, -14, 90, pbr("large_sandstone_blocks_01", 2.4, "#b5ada0", grime=.4), .14) for a, b in ((-7.5, -4.2), (4.2, 7.5))]; [box("kerb", (sx * 4.2, 38, .07), (.28, 104, .18), COPING(), bevel=.02) for sx in (1, -1)]; rg = random.Random(6)
    for sx in (-1, 1):
        y = -10.0; i = 0
        while y < 70: w = rg.uniform(7, 10); house(sx * 7.5, y + w / 2, w, rg.uniform(8.5, 12.5), rg.choice((RED(), YEL("#c7b08f"), RED("#b99a8a"), YEL("#a99378"))), sx, i, rg); y += w + .02; i += 1
    clock_tower(-1.6, 92, 62); [lamp_post(x, y, .14, 3.6) for x, y in ((-4.75, 3.5), (4.75, 8.0), (-4.75, 15), (4.75, 21))]; bunt = ["#a81f2b", "#e9e2cf", "#24376b"]
    for y, z in ((5.0, 7.2), (14, 7.6), (25, 7.8)):
        a, b = np.array([-7.4, y, z]), np.array([7.4, y + 1, z]); p = [a + (b - a) * t - np.array([0, 0, 1.5 * 4 * t * (1 - t)]) for t in np.linspace(0, 1, 29)]; wires("bline", [(p[i], p[i + 1], .012) for i in range(28)], mat("prope", "#a98d5b", .95, grime=.5)); [grid("pen", [[p[i], p[i + 1]], [(p[i] + p[i + 1]) / 2 + np.array([0, .03, -.62])] * 2], K.cloth(bunt[i % 3], .9, .35), smooth=False) for i in range(28)]
    K.camera((.1, -7.2, 2.75), (-.1, 12, 4.1), 31); return {}, False
def house(x, y, w, h, m, sx, i, rg):
    """terraced brick house or shop, its front toward the street (sx = side of the street)"""
    def mk():
        fl = 3; fh = (h - 3.6) / (fl - 1) if fl > 1 else 3; n = 3; holes = [((b + .5) * w / n - .5, (b + .5) * w / n + .5, 3.6 + f * fh + .5, 3.6 + f * fh + .5 + min(1.75, fh - .9)) for f in range(fl - 1) for b in range(n)]; shop = i % 2 == 0; holes += [(.5, w - .5, .55, 2.75)] if shop else [(.5, 1.6, .9, 2.7), (w - 1.6, w - .5, .9, 2.7), (w / 2 - .55, w / 2 + .55, 0, 2.5)]; wall("front", (-w / 2, 0), (w / 2, 0), 0, h, m, holes, .35); dk = mat("hdark", "#12161a", .12, coat=1.0); fr = K.paint("#e8dfc9", .55, .5); tr = pbr("large_sandstone_blocks_01", 2.0, "#cbbfa8"); col = rg.choice(("#7a1f24", "#1f4a3a", "#22385f", "#6b4a1f"))
        for k, (s0, s1, z0, z1) in enumerate(holes):
            c = (s0 + s1) / 2 - w / 2; door = not shop and k == len(holes) - 1; quad("gl", (c, .24, (z0 + z1) / 2), s1 - s0, z1 - z0, K.paint(col, .4, .2, .5) if door else dk)
            if not door: nb_ = 5 if (shop and k == len(holes) - 1) else 1; [box("mu", (s0 - w / 2 + (s1 - s0) * (j + 1) / (nb_ + 1), .2, (z0 + z1) / 2), (.05, .06, z1 - z0), fr) for j in range(nb_)]; [box("mu", (c, .2, z), (s1 - s0, .06, .06), fr) for z in (z0 + .03, (z0 + z1) / 2, z1 - .03)]; box("sill", (c, -.06, z0 - .05), (s1 - s0 + .2, .22, .1), tr); box("lin", (c, -.02, z1 + .12), (s1 - s0 + .3, .1, .24), tr)
        if shop: nm = ("TEA & COFFEE", "BAKER", "SHIP CHANDLER", "TAILOR", "BOOKS", "ROPE & SAIL")[(i + (sx > 0) * 3) % 6]; f = K.sign("s_" + nm.replace(" ", "_").replace("&", "n"), w - .6, .62, col, [(nm, "AlfaSlabOne-Regular", .62, .52, "#f0dca0")], "#d9b45a", 170, .2); box("fascia", (0, -.1, 3.1), (w - .5, .24, .74), K.paint(col, .4, .3, .4), bevel=.02); quad("sg", (0, -.235, 3.1), w - .6, .62, K.pic(f, .5))
        box("corn", (0, -.12, h - .15), (w, .36, .3), tr, bevel=.04); box("roof", (0, 2.2, h + .9), (w, 5.2, .14), SLATE(), (deg(28), 0, 0)); box("chim", (w * .32, 2.6, h + 2.2), (.9, .7, 2.2), m); [revolve("pot", [(h + 3.3, .12), (h + 3.8, .10), (h + 3.8, .07)], mat("pot", "#b5623c", .8), 12, "z", (w * .32 + k, 2.6, 0)) for k in (-.25, .1, .35)]
    K.group(mk, (x, y, 0), -math.pi / 2 if sx < 0 else math.pi / 2) if False else K.group(mk, (x, y, 0), math.pi / 2 if sx < 0 else -math.pi / 2)
def clock_tower(x, y, h):
    """gothic clock tower of Parliament in the haze"""
    m = pbr("large_sandstone_blocks_01", 5.0, "#d9c08c"); rf = mat("ctroof", "#4f5a57", .6, grime=.4); g = mat("ctgold", "#d0a647", .35, metal=.9)
    def mk():
        a = 7.0; box("shaft", (0, 0, h * .36), (a, a, h * .72), m); [box("rib", (sx * a * q, sy * (a / 2 + .1), h * .36), (.5, .4, h * .72), m) for q in (-.48, -.24, 0, .24, .48) for sx in (1,) for sy in (-1,)]; [box("band", (0, 0, z), (a + .9, a + .9, .7), m, bevel=.1) for z in np.linspace(h * .12, h * .70, 6)]
        for q in (-.36, -.12, .12, .36): [box("win", (a * q, -a / 2 - .02, z + 3.2), (.75, .2, 4.2), mat("ctwin", "#2b3136", .4)) for z in np.linspace(h * .13, h * .58, 5)]
        box("clk", (0, 0, h * .79), (a + 1.6, a + 1.6, h * .15), m, bevel=.15); K.revolve("face", [(-.15, .01), (-.15, 3.6), (.1, 3.6)], mat("ctface", "#f2ecd8", .5), 48, "y", (0, -a / 2 - .85, h * .79)); K.revolve("ring", [(-.1, 3.95), (-.1, 3.45), (.1, 3.45), (.1, 3.95)], g, 48, "y", (0, -a / 2 - 1.0, h * .79)); [box("hand", (math.sin(t) * l / 2, -a / 2 - 1.15, h * .79 + math.cos(t) * l / 2), (.28, .1, l), mat("cthand", "#14161a", .5), (0, t, 0)) for t, l in ((deg(70), 2.1), (deg(150), 3.1))]; [revolve("pin", [(h * .865, .5), (h * .93, .05)], m, 8, "z", (sx * 3.9, sy * 3.9, 0)) for sx in (1, -1) for sy in (1, -1)]
        revolve("roof", [(h * .865, 5.6), (h * .93, 3.3), (h * .955, 3.3), (h * .955, 2.9), (h * 1.0, 2.7), (h * 1.0, 3.1), (h * 1.14, .2), (h * 1.17, .05)], rf, 4, "z", crease=10.0).rotation_euler = (0, 0, deg(45))
    K.group(mk, (x, y, 0), 0)
SHOTS = {k: v for k, v in globals().items() if k[0] == "S" and k[1:2].isdigit() and callable(v)}
