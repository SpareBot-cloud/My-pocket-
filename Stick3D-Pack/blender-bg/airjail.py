# S9 of the invisible airport Short: sunny prison courtyard, five detectives rush in, the cage drops, the gold badge falls.
import math, random
import bpy
import numpy as np
import airkit as A, dolkit as K
from airkit import V, box, tube, revolve, mat, ease, paint, pbr, lerp, Person, br, blink
CLANG, BADGE0, LAND = 30.70, 30.70, 31.04
def s9():
    wl = pbr("beige_wall_001", 2.6, tint="#ffeccb", bright=1.35, sat=0.9, grime=0.12); stn = pbr("white_sandstone_blocks_02", 2.0, tint="#fff4e0", bright=1.35); K.ground("fl", -14, 14, -9, 7, pbr("concrete_pavement_02", 2.2, tint="#fff0d8", bright=1.45, grime=0.1)); BY, HW, HH = 6.0, 5.2, 5.6; holes = [(HW - 0.95, HW + 0.95, 0.0, 2.9), (1.1, 2.3, 3.5, 4.7), (HW - 0.6, HW + 0.6, 3.6, 4.8), (2 * HW - 2.3, 2 * HW - 1.1, 3.5, 4.7), (1.1, 2.3, 1.1, 2.4), (2 * HW - 2.3, 2 * HW - 1.1, 1.1, 2.4)]
    K.wall("bk", (-HW, BY), (HW, BY), 0, HH, wl, holes, 0.45); ir = mat("iron", "#3a3d42", 0.4, metal=0.8); [[tube("wb", (a - HW + (b - a) * i / 6, BY + 0.12, z0), (a - HW + (b - a) * i / 6, BY + 0.12, z1), 0.022, ir, n=10) for i in range(1, 6)] for a, b, z0, z1 in holes[1:]]; [box("dk", ((a + b) / 2 - HW, BY + 0.5, (z0 + z1) / 2), (b - a + 0.2, 0.03, z1 - z0 + 0.2), mat("dark", "#2b2f36", 0.6)) for a, b, z0, z1 in holes[1:]]
    for a, b, z0, z1 in holes: w = b - a; c = (a + b) / 2 - HW; box("lin", (c, BY - 0.04, z1 + 0.11), (w + 0.36, 0.14, 0.22), stn, bevel=0.015); [box("jm", (c + s * (w / 2 + 0.09), BY - 0.04, (z0 + z1) / 2), (0.18, 0.12, z1 - z0), stn, bevel=0.012) for s in (-1, 1)]; z0 and box("sil", (c, BY - 0.06, z0 - 0.06), (w + 0.4, 0.2, 0.12), stn, bevel=0.012)
    box("bas", (0, BY - 0.05, 0.25), (0.01, 0.01, 0.01), stn); [box("bs", (s * (HW + 0.95) / 2, BY - 0.05, 0.28), (HW - 0.95 - 0.36, 0.12, 0.56), stn, bevel=0.02) for s in (-1, 1)]; box("cap", (0, BY + 0.1, HH + 0.1), (2 * HW + 1, 0.95, 0.42), stn, bevel=0.03); tl = pbr("red_brick_03", 0.8, tint="#e8a27c", bright=1.5); K.sheet("roof", 1, 1, tl, lambda u, v: (-HW - 0.5 + (2 * HW + 1) * u, BY - 0.35 + 2.6 * v, HH + 0.22 + 1.2 * v + 0.045 * abs(math.sin(u * 2 * HW * 7))), 300, 4)
    for s in (-1, 1): K.wall("sd", (s * HW, BY) if s > 0 else (s * HW, -9), (s * HW, -9) if s > 0 else (s * HW, BY), 0, HH, wl, [(3.0, 5.0, 0, 2.9)] if s > 0 else [(10.0, 12.0, 0, 2.9)], 0.45); box("sc", (s * (HW + 0.1), -1.5, HH + 0.1), (0.8, 15, 0.22), stn, bevel=0.03)
    K.ground("beyond", -12, 12, BY + 0.46, 30, pbr("concrete_pavers", 2.2, tint="#fbeed8", bright=1.7), z=-0.004); A.ph("jacaranda_tree", (0.5, 15, 0), 0, size=7.5); [A.ph("planter_box_02", (s * 3.9, 5.3, 0), 0, size=0.9) for s in (-1, 1)]; [A.ph("shrub_02", (s * 3.9, 5.3, 0.42), s, size=1.1) for s in (-1, 1)]
    K.world("kloofendal_43d_clear_puresky", 1.25, rot=160, tint="#d2e6ff", cam_strength=1.5); K.sun(-72, 52, 9.0, 0.5, "#ffeac4"); K.sc.view_settings.exposure = 0.28; K.area((0, -6.5, 4.5), (0, 0, 1), 3.0, 170, "#fff3e0")
    # the cage: pinkish-tan bars like the reference photo
    pk = paint("#c99c7e", 0.42, 0.35, coat=0.25); CW, CH = 1.72, 2.55; n = 7
    def cage():
        for i in range(n): x = -CW / 2 + CW * i / (n - 1); [tube("b", (x, s * CW / 2, 0.0), (x, s * CW / 2, CH), 0.030, pk, n=18) for s in (-1, 1)]; 0 < i < n - 1 and [tube("b", (s * CW / 2, x, 0.0), (s * CW / 2, x, CH), 0.030, pk, n=18) for s in (-1, 1)]
        for z in (0.05, 1.02, CH - 0.03): [box("h", (0, s * CW / 2, z), (CW + 0.10, 0.075, 0.07), pk, bevel=0.01) for s in (-1, 1)]; [box("h", (s * CW / 2, 0, z), (0.075, CW + 0.10, 0.07), pk, bevel=0.01) for s in (-1, 1)]
        [tube("t", (-CW / 2, -CW / 2 + CW * i / 6, CH - 0.03), (CW / 2, -CW / 2 + CW * i / 6, CH - 0.03), 0.022, pk, n=12) for i in range(1, 6)]
    cg = K.group(cage, name="cage"); bd = A.badge3d(0.42); con = Person("con", 0, 0, 1.84, glow=0.14); cs = A.briefcase(); D = []
    for nm, x0, y0, x1, y1, t0, t1, hh in (("dBR", -5.0, 0.35, -2.26, 0.45, 27.55, 29.15, 1.70), ("dGB", 4.9, 0.45, 2.26, 0.45, 27.70, 29.32, 1.76), ("dNG", -2.5, -6.3, -1.14, -1.36, 27.80, 29.45, 1.72), ("dCH", 2.9, -6.4, 1.14, -1.36, 27.95, 29.62, 1.68), ("dUS", 0.35, 7.4, 1.86, 2.05, 27.60, 29.50, 1.78)): D.append((Person(nm, x0, y0, hh, glow=0.13), V((x0, y0, 0)), V((x1, y1, 0)), t0, t1))
    dust = []; dm = mat("dust", "#e9dcc4", 1.0, alpha=0.28); rs = random.Random(2)
    def pose(t):
        z = ease(27.65, 30.3, t); hit = t - CLANG; sh = 0.022 * math.exp(-hit * 9) * math.sin(hit * 70) if hit > 0 else 0.0; lo = ease(30.72, 31.3, t); K.camera((0.25 - 0.25 * z, lerp(-8.0, -6.9, z) + 0.9 * lo, 3.20 - 0.10 * lo + sh), (0.0, 0.3, lerp(1.12, 1.10, z) - 0.12 * lo), lerp(40, 43, z), 6.3, lerp(8.0, 6.9, z) - 0.9 * lo)
        d0 = CLANG - t; zc = 0.0 if d0 <= 0 else min(9.0, 0.5 * 26 * d0 * d0 + 1.5 * d0); b = 0.045 * abs(math.sin(hit * 15)) * math.exp(-hit * 9) if hit > 0 else 0.0; cg.location = (0, 0, zc + b); cg.rotation_euler = (0.004 * math.sin(hit * 40) * math.exp(-hit * 7) if hit > 0 else 0, 0, 0)
        arr = ease(28.5, 29.3, t); lk = [0.9 * math.sin((t - 27.6) * 4.2), 0.05] if t < 30.2 else ([0, -0.9] if t < CLANG else [0, 0.1] if t < 30.95 else [0.1, 0.75]); u = ease(29.35, 29.75, t); con.pose(mood="smirk" if t < 28.25 else "worry" if t < 29.4 else "shock" if t < 31.1 else "sad", look=lk, bob=br(t, 0.4) + (2.2 * math.exp(-hit * 8) if hit > 0 else 0), lean=0.0, l=[lerp(-14.5, -17, u), lerp(41, 84, u)], el="up" if u > 0.35 else "down", lh="open" if u > 0.2 else "relaxed", r=[lerp(14.5, 17, u), lerp(41, 84, u)], er="up" if u > 0.35 else "down", rh="open" if u > 0.2 else "fist", sweat=t > 28.6, badgeAt=[4.4, 60.6, -3], noBadge=t > BADGE0)
        con.place(); hd = con.o.matrix_world @ V((0.145 * 1.84, -0.03, (0.41 - 0.044) * 1.84)); gr = V((0.50, -0.12, 0.375)); fall = ease(29.33, 29.58, t) ** 1.5; cs.location = V(hd).lerp(gr, fall); cs.rotation_euler = (0, 0.0, 0.10 + 0.25 * fall)
        for i, (p, a, c, t0, t1) in enumerate(D):
            x = (t - t0) / (t1 - t0); dr = c - a; L_ = dr.length; s = L_ * (min(1, max(0, x)) if x < 0.82 else 0.82 + 0.18 * (1 - (1 - min(1, (x - 0.82) / 0.36)) ** 2)); s = min(L_, s); q = a + dr * (s / L_); p.at(q.x, q.y, 0); sg = 1 if c.x < 0 else -1; tx = (0.9 if c.x < 0 else -0.9)
            if s < L_ - 0.01: p.pose(mood="angry" if i % 2 else "flat", look=[tx, 0.0], walk=s + 0.4 * i, run=1, dir=sg, blink=False)
            else:
                k = ease(0, 0.28, t - (t0 + (t1 - t0) * 1.18)); tg = p.hand(V((0.42 * (1 if c.x > 0 else -1), c.y * 0.55, 1.28))); nm = "r" if c.x < 0 else "l"; rest = 14 if nm == "r" else -14; pt = [lerp(rest, max(-30, min(30, tg[0])), k), lerp(42, max(56, min(76, tg[1])), k)]; kw = {nm: pt, nm + "h": "point", "e" + nm: "down"}; p.pose(mood="angry" if t < CLANG else "smirk" if i % 2 else "grin", look=[tx, 0.1], bob=br(t, 0.5, 0.9, i), lean=sg * 2.0 * k, blink=blink(t, i * 0.7), **kw)
        h = t - BADGE0; bd.scale = (1, 1, 1)
        if h < 0: bd.location = (0, 0, -3)
        else:
            T1 = LAND - BADGE0; T2, T3 = 0.14, 0.07; z1 = 1.14; y = lerp(-0.10, -1.95, min(1, h / (T1 + T2 + T3)) ** 0.9); x = 0.10 + 0.10 * min(1, h / 0.55)
            if h < T1: zz = z1 - (z1 - 0.03) * (0.25 * h / T1 + 0.75 * (h / T1) ** 2); rot = (-3.1 * h / T1 * 1.5, 0.6 * h, 1.4 * h)
            elif h < T1 + T2: q = (h - T1) / T2; zz = 0.03 + 0.22 * 4 * q * (1 - q); rot = (-4.65 - 1.63 * 1.0 * q * 1.0, 0.25 * (1 - q), 0.6 + 0.2 * q)
            elif h < T1 + T2 + T3: q = (h - T1 - T2) / T3; zz = 0.012 + 0.05 * 4 * q * (1 - q); rot = (-math.pi * 2 + 0.0 + 0.0, 0.05 * (1 - q), 0.8); rot = (-1.45 - 4.83 * 0 - 0.12 * (1 - q), 0.05 * (1 - q), 0.10)
            else: zz = 0.012; rot = (-1.45, 0, 0.10)
            if h < T1 + T2: kq = h / (T1 + T2); rot = (-1.45 - 6.283 * (1 - kq) * -1 - 6.283, 0.35 * math.sin(kq * 6.28), 0.10 + 1.47 * ease(0.0, 0.11, h) * (1 - ease(0.30, 0.48, h)))   # edge-on while it slips between two bars
            bd.location = (x, y, zz); bd.rotation_euler = rot
        K.sc["glow"] = [0, 0, 0, 1, 0]
    pose.blur = 0.4; return pose
