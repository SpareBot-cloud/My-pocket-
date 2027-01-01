# Sunlit courtroom (S11) of the one dollar counterfeiter Short: panelled wall with a sunburst, high bench, flag, tall windows (after the reference photo).
import math, random
import bpy
from mathutils import Vector as V
from PIL import Image, ImageDraw
import dolkit as K, dolprops as D
from dolkit import box, tube, revolve, mat, ease, paint, pbr, ph, Person
from dolroom import br, blink, P
def flag_png():
    """48 stars, 13 stripes (1940s)"""
    w, h = 1140, 600; im = Image.new("RGB", (w, h), "#f3eee2"); d = ImageDraw.Draw(im); s = h / 13; [d.rectangle([0, i * s, w, (i + 1) * s], fill="#a8242c") for i in range(0, 13, 2)]; cw, ch = 0.4 * w, 7 * s; d.rectangle([0, 0, cw, ch], fill="#23305c")
    for i in range(8):
        for j in range(6):
            cx, cy = cw * (i + 0.5) / 8, ch * (j + 0.5) / 6; pts = [(cx + r * math.sin(a * math.pi / 5), cy - r * math.cos(a * math.pi / 5)) for a, r in ((a, 17 if a % 2 == 0 else 6.8) for a in range(10))]; d.polygon(pts, fill="#f6f2e8")
    return K.save(im, "flag48.png")
def flag(loc, h=2.6):
    """flag hanging down in folds from a slanted-top pole with a brass ball"""
    x, y, z = loc; tube("pole", (x, y, z), (x, y, z + h), 0.018, pbr("rosewood_veneer1", 0.4, coat=0.6)); bpy.ops.mesh.primitive_uv_sphere_add(radius=0.045, location=(x, y, z + h + 0.03)); bpy.context.object.data.materials.append(K.BRASS()); bpy.context.object.data.shade_smooth(); revolve("base", [(z, 0.0), (z, 0.17), (z + 0.03, 0.17), (z + 0.06, 0.05), (z + 0.12, 0.03)], K.BRASS(), n=32, axis="z", c=(x, y, 0))
    L, Hh = 1.35, 0.95; K.sheet("flag", 1, 1, K.pic(flag_png(), 0.8, sss=0.3), lambda u, v: (x + 0.02 + u * 0.44 * (1 + 0.10 * (1 - v)), y - 0.02 + 0.075 * math.sin(u * 15 + 0.6 * v) * min(1, u * 5), z + h - 0.08 - (1 - v) * Hh - 0.62 * u ** 0.9 * (0.75 + 0.25 * (1 - v))), 90, 24)
def panel(cx, cz, w, h, y, m, d=0.03): box("pn", (cx, y, cz), (w, d, h), m, bevel=0.014); box("pn2", (cx, y - d * 0.55, cz), (w - 0.16, d, h - 0.16), m, bevel=0.012)
def gavel():
    w = pbr("rosewood_veneer1", 0.18, local=True, coat=0.7); revolve("hd", [(-0.055, 0), (-0.055, 0.026), (-0.045, 0.031), (-0.03, 0.026), (0.03, 0.026), (0.045, 0.031), (0.055, 0.026), (0.055, 0)], w, n=28, axis="z").location = (0.16, 0, 0); [revolve("bd", [(z - 0.005, 0.0262), (z, 0.0278), (z + 0.005, 0.0262)], K.BRASS(), n=28, axis="z").__setattr__("location", (0.16, 0, 0)) for z in (-0.012, 0.012)]; tube("hn", (0.135, 0, 0), (-0.10, 0, 0), 0.009, w, r2=0.012)
def s11():
    dk = pbr("dark_wood", 1.3, coat=0.35, rough=0.75, bright=1.7); md = pbr("oak_veneer_01", 1.4, coat=0.35, rough=0.8, tint="#c98d58"); pl = paint("#e9dfc6", 0.7, 0.3); X, Y1, HH = 3.0, 6.2, 5.2; WX = -X
    K.ground("fl", -X, X, -3, Y1, pbr("marble_tiles", 2.4, rough=0.8, tint="#d8cbb4")); K.ground("ce", -X, X, -3, Y1, pl, z=HH); wins = [(0.2, 1.3), (2.0, 3.1), (3.8, 4.9)]; K.wall("L", (WX, -3), (WX, Y1), 0, HH, pl, [(a + 3, b + 3, 1.25, 4.5) for a, b in wins], -0.35); K.wall("R", (X, Y1), (X, -3), 0, HH, pl, [], -0.2); BW = (1.27, 1.97, 1.98, 4.55); K.wall("B", (-X, Y1), (X, Y1), 0, HH, pl, [(X - BW[1], X - BW[0], BW[2], BW[3]), (X + BW[0], X + BW[1], BW[2], BW[3])], 0.30); f = K.wall("F", (-X, -3), (X, -3), 0, HH, pl); f.visible_camera = False
    for a, b in wins:
        K.sash((WX - 0.02, (a + b) / 2, 2.875), b - a, 3.25, md, rot=math.pi / 2, muntins=(1, 3)); [box("c", (WX + 0.03, y, 2.9), (0.07, 0.13, 3.5), md, bevel=0.01) for y in (a - 0.06, b + 0.06)]; box("c", (WX + 0.04, (a + b) / 2, 4.62), (0.10, b - a + 0.4, 0.2), md, bevel=0.015); box("c", (WX + 0.08, (a + b) / 2, 1.2), (0.22, b - a + 0.36, 0.06), md, bevel=0.01)
        d = V((0.80, 0.02, -0.60)); [K.beam([(WX + 0.03, y0, z0), (WX + 0.03, y1, z0), (WX + 0.03, y1, z1), (WX + 0.03, y0, z1)], d, 4.6, gain=0.016, fall=1.2) for y0, y1 in ((a + 0.08, (a + b) / 2 - 0.03), ((a + b) / 2 + 0.03, b - 0.08)) for z0, z1 in ((1.35, 2.8), (2.95, 4.4))]
    # back wall panelling with sunburst
    for sx in (-1, 1):                                                                                       # two tall windows beside the judge, panelling under and between them
        c0 = sx * (BW[0] + BW[1]) / 2; zc, zh = (BW[2] + BW[3]) / 2, BW[3] - BW[2]; K.sash((c0, Y1 + 0.06, zc), BW[1] - BW[0], zh, md, muntins=(1, 3)); [box("wc", (c0 + q * (BW[1] - BW[0] + 0.10) / 2, Y1 - 0.05, zc), (0.11, 0.12, zh + 0.1), dk, bevel=0.012) for q in (-1, 1)]; box("wh", (c0, Y1 - 0.08, BW[3] + 0.10), (BW[1] - BW[0] + 0.34, 0.20, 0.18), dk, bevel=0.02); box("ws", (c0, Y1 - 0.10, BW[2] - 0.05), (BW[1] - BW[0] + 0.30, 0.24, 0.07), dk, bevel=0.012)
        box("pwl", (sx * (1.24 + X) / 2, Y1 - 0.02, 0.95), (X - 1.24, 0.05, 1.9), md); box("pwo", (sx * (2.02 + X) / 2, Y1 - 0.02, 2.85), (X - 2.02, 0.05, 1.9), md); box("co", (sx * (2.08 + X) / 2, Y1 - 0.12, 3.86), (X - 2.08, 0.24, 0.16), dk, bevel=0.03)
        for i in range(2): panel(sx * (1.55 + 0.72 * i), 0.75, 0.62, 1.0, Y1 - 0.06, md); i and panel(sx * 2.4, 2.85, 0.62, 1.6, Y1 - 0.06, md)
    box("pw", (0, Y1 - 0.02, 1.9), (2.48, 0.05, 3.8), md); box("cor", (0, Y1 - 0.12, 3.86), (2.44, 0.24, 0.16), dk, bevel=0.03); box("cor2", (0, Y1 - 0.07, 3.68), (2.40, 0.14, 0.12), md, bevel=0.02)
    for sx in (-1, 1): box("pil", (sx * 1.06, Y1 - 0.12, 2.0), (0.26, 0.20, 4.0), dk, bevel=0.015); [tube("fl", (sx * 1.06 + dx, Y1 - 0.225, 0.8), (sx * 1.06 + dx, Y1 - 0.225, 3.6), 0.018, md, n=8) for dx in (-0.075, 0, 0.075)]
    c = V((0, Y1 - 0.10, 2.55)); box("sunbk", (0, Y1 - 0.06, 2.6), (1.84, 0.06, 2.6), dk)
    for i in range(33): a = math.pi * i / 32; o = box("ray", c + V((math.cos(a), 0, math.sin(a))) * 0.62 + V((0, -0.02, 0)), (0.80, 0.045, 0.060), md if i % 2 else dk, rot=(0, -a, 0), bevel=0.01)
    revolve("disc", [(-0.10, 0), (-0.09, 0.20), (-0.02, 0.25), (0.0, 0.25)], K.BRASS(), n=48, axis="y", c=c); box("head", (0, Y1 - 0.16, 4.15), (2.36, 0.30, 0.20), dk, bevel=0.03)
    # bench
    BZ, BY = 1.72, 4.55; box("bn", (0, BY + 0.05, BZ / 2 - 0.04), (2.9, 0.12, BZ - 0.08), md); box("bt", (0, BY + 0.14, BZ), (3.05, 0.46, 0.07), dk, bevel=0.018); box("bb", (0, BY + 0.0, 0.14), (3.0, 0.22, 0.28), dk, bevel=0.02); box("bm", (0, BY - 0.03, BZ - 0.13), (2.96, 0.10, 0.09), dk, bevel=0.015); [panel(-1.05 + 1.05 * i, 0.90, 0.88, 1.05, BY - 0.03, md) for i in range(3)]; [box("bs", (sx * 1.45, BY + 0.6, BZ / 2), (0.1, 1.1, BZ), md) for sx in (-1, 1)]; box("dais", (0, 5.35, 0.42), (2.8, 1.4, 0.84), dk)
    lt = pbr("brown_leather", 0.5, coat=0.3, bright=0.9); box("chb", (0.0, 5.72, 2.25), (0.98, 0.16, 1.25), lt, bevel=0.075); [box("chs", (sx * 0.52, 5.70, 2.25), (0.07, 0.18, 1.32), dk, bevel=0.02) for sx in (-1, 1)]; [revolve("btn", [(-0.02, 0), (-0.012, 0.018), (0, 0.022)], K.BRASS(), n=16, axis="y").__setattr__("location", (dx, 5.64, zz)) for dx in (-0.3, -0.1, 0.1, 0.3) for zz in (2.1, 2.4, 2.7)]
    flag((1.36, 5.45, 0.0), 3.35); ph("book_encyclopedia_set_01", (1.0, BY + 0.15, BZ + 0.035), 0.05, 0.8); blk = revolve("blk", [(0, 0), (0, 0.075), (0.02, 0.082), (0.028, 0.075), (0.028, 0)], pbr("rosewood_veneer1", 0.2, coat=0.6), n=36, axis="z"); blk.location = (-0.52, BY + 0.10, BZ + 0.035); gv = K.group(gavel, name="gavel")
    # rail in front of the public
    box("rt", (0, 2.2, 1.0), (2 * X, 0.12, 0.06), dk, bevel=0.015); [revolve("bal", [(0.10, 0.030), (0.2, 0.034), (0.3, 0.018), (0.55, 0.036), (0.8, 0.018), (0.9, 0.034), (0.97, 0.030)], md, n=14, axis="z", c=(-X + 0.1 + 0.2 * i, 2.2, 0)) for i in range(30)]; box("rb", (0, 2.2, 0.06), (2 * X, 0.12, 0.10), dk, bevel=0.012)
    K.world("kloofendal_48d_partly_cloudy_puresky", 1.0, rot=20); K.sun(181, 37, 13.0, 0.6, "#ffeccb"); K.area((WX - 0.5, 2.6, 2.9), (1, 3.0, 1.2), 3.0, 260, "#eaf2ff", 5.0); K.area((0.8, -2.4, 3.6), (0, 4.5, 1.6), 2.6, 230, "#fff1de"); K.area((0.3, 3.4, 4.9), (0, 5.2, 2.2), 1.4, 60, "#fff3e0"); K.sc.view_settings.exposure = 1.3; K.fog("air", (0, 1.6, HH / 2), (2 * X - 0.05, 9.1, HH - 0.04), 0.012)
    jd = Person("judge", 0.0, 5.12, 1.80, z=0.84, glow=0.16); old = Person("old", 0.06, 2.75, 1.55, glow=0.16); crowd = [Person(w, x, y, h, glow=0.16) for w, x, y, h in (("tall", 0.56, 3.42, 1.88), ("short", 1.04, 3.36, 1.60), ("lady", -0.42, 3.44, 1.58), ("man3", -1.12, 3.95, 1.70), ("man1", 0.02, 3.95, 1.68), ("man2", -0.88, 2.72, 1.60), ("crewB", 1.34, 3.95, 1.70))]; bill = D.note(s=1.0, curl=0.7); bill.scale = (3.4,) * 3
    def pose(t):
        z = ease(30.1, 33.3, t); K.camera((0.30 - 0.15 * z, -0.75 + 0.35 * z, 2.20), (0.0, 5.0, 1.86), 62 + 2 * z, 7.0, 5.0 - 0.3 * z); bpy.context.view_layer.update(); up = ease(31.35, 31.8, t); h = V((0.42, 5.02, 2.02 + 0.44 * up)); bill.location = h + V((0.10, -0.05, 0.15)); bill.rotation_euler = (math.radians(82), 0.10 * math.sin(t * 5) * (1 - 0.6 * up), 0.06)
        g = 1 - abs(math.sin(min(1, max(0, (t - 32.45) / 0.30)) * math.pi)) if t < 32.75 else 1 - 0.6 * abs(math.sin(min(1, (t - 32.75) / 0.25) * math.pi)); gz = BZ + 0.10 + 0.24 * (1 - g); gv.location = (-0.52 - 0.16, BY + 0.10, gz); gv.rotation_euler = (0, -0.9 * (1 - g), 0); lg = V((-0.52 - 0.24, BY + 0.10, gz + 0.0)); laugh = t > 31.75
        jd.pose(mood="laugh" if laugh else "smile", look=[0.5, -0.4] if up > 0.3 else [0, 0.3], bob=br(t * (3 if laugh else 1), 0.7), l=jd.hand(lg), r=jd.hand(h), er="up" if up > 0.3 else "down", lh="fist", rh="fist", talk=not laugh and False, blink=blink(t)); old.pose(mood="grin", look=[0.5, -0.8] if not laugh else [0.1, 0], bob=br(t * (3 if laugh else 1), 0.6), l=[-14, 41], r=[14, 41], blink=blink(t, 0.7))
        for i, p in enumerate(crowd): p.pose(mood="laugh" if laugh and p.who not in ("tall", "short") else ("smirk" if laugh else "smile"), look=[-0.2 if p.x > 0 else 0.2, -0.7] if not laugh else [0, 0], bob=br(t * 3.2 + i * 0.37, 0.9) if laugh else br(t, 0.4, 0.4), l=[-9, 52] if i % 2 else [-14, 41], r=[9, 52] if i % 2 and laugh else [14, 41], lh="fist" if i % 2 else "relaxed", rh="fist" if i % 2 else "relaxed", talk=False, blink=blink(t, i * 0.4))
    return pose
