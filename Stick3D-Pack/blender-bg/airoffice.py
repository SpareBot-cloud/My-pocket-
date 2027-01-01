# Rooms of the invisible airport Short: S3 (mirror, gold badge), S4 (Sao Paulo office, blueprints, gift box), S7 (boardroom), S8a (map on the boardroom screen), S11 (vault, the owners pay).
import math, random, json, os
import bpy
import numpy as np
from mathutils import Vector, Matrix, Quaternion
from PIL import Image, ImageDraw
import airkit as A, dolkit as K, jet as J
from airkit import V, box, tube, revolve, mat, lin, ease, paint, pbr, ph, quad, sheet, sign, lerp, Person, br, blink
FT = lambda n: n + "-Regular"
def skyline(seed, n, near, far, half, hmin, hmax, clear=None, tall=0.0):
    """random high-rise spots in front of a window: dense, turned a little, none in the way close up"""
    rs = random.Random(seed); out = []
    while len(out) < n:
        y = near + (far - near) * rs.random() ** 1.5; x = rs.uniform(-half, half) * (y + 30); w, d = rs.uniform(13, 24), rs.uniform(12, 20)
        if any(abs(x - q[0]) < (w + q[2]) / 2 + 4 and abs(y - q[1]) < (d + q[3]) / 2 + 4 for q in out) or (clear and clear(x, y)): continue
        out.append((x, y, w, d, rs.uniform(hmin, hmax) * (1 + tall * rs.random() ** 3), rs.choice((0, 0, 1, 1, 3, 3, 2)), rs.uniform(-.25, .25)))
    return out
# ---------------------------------------------------------------- S3 mirror
def s3():
    wl, trim = pbr("painted_plaster_wall", 2.4, tint="#e8d9b8", bright=1.25, grime=0.1), paint("#f6f0e2", 0.4, 0.2); wd = pbr("rosewood_veneer1", 1.2, coat=0.5, bright=1.4); MY, MX, MZ, MW, MH = 1.0, 0.25, 1.46, 0.94, 1.86
    K.ground("fl", -3.2, 2.6, -3.5, MY, pbr("herringbone_parquet", 1.6, coat=0.3, bright=1.3)); K.ground("cl", -3.2, 2.6, -3.5, MY, mat("ceil", "#f4f1ea", 0.9), z=2.95); K.wall("m", (-3.2, MY), (2.6, MY), 0, 2.95, wl, [], 0.2); K.wall("r", (2.6, MY), (2.6, -3.5), 0, 2.95, wl, [], -0.2); K.wall("l", (-3.2, -3.5), (-3.2, MY), 0, 2.95, wl, [(1.1, 2.9, 0.9, 2.5)], -0.25)
    K.wall("b", (2.6, -3.5), (-3.2, -3.5), 0, 2.95, wl, [(2.75, 5.25, 0.75, 2.62)], 0.25); K.sash((-1.4, -3.5, 1.685), 2.5, 1.87, trim, rot=math.pi, muntins=(2, 2), curtain="#f6ecd2", pane=False); K.sash((-3.2, -1.5, 1.7), 1.8, 1.6, trim, rot=math.radians(90), muntins=(1, 2), pane=False)
    mir = mat("mirror", "#f2f5f5", 0.0, metal=1.0); mir.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.0; quad("glass", (MX, MY - 0.02, MZ), MW, MH, mir); A.frame_rect(MW, MH, y=MY - 0.012, prof=0.12, c=(MX, 0, MZ)); box("dado", (-0.3, MY - 0.01, 0.42), (5.8, 0.03, 0.06), trim, bevel=0.01)
    [A.ph("fancy_picture_frame_01", (-1.55, MY - 0.03, 1.4), 0, size=0.7)]; A.ph("vintage_cabinet_01" if False else "modern_wooden_cabinet", (1.05, -3.2, 0), math.pi, size=0.95); A.ph("potted_plant_02", (-2.75, -3.0, 0), 0.4, size=1.5); A.ph("brass_vase_01", (1.0, -3.2, 0.96), 0, size=0.34); A.ph("desk_lamp_arm_01", (0.55, -3.15, 0.96), math.radians(20), size=0.55)
    de = pbr("rosewood_veneer1", 1.2, coat=0.6, bright=1.2); box("dt", (-1.35, -2.25, 0.75), (1.5, 0.72, 0.05), de, bevel=0.012); [box("dl", (-1.35 + s * 0.62, -2.25, 0.36), (0.22, 0.66, 0.72), de, bevel=0.01) for s in (-1, 1)]; A.ph("book_encyclopedia_set_01", (-1.0, -2.25, 0.775), 0, size=0.24)
    A.city([(-46 + 15.5 * i + 3 * math.sin(i * 7), -46 - 11 * (i % 3), 12, 11, 30 + 9 * ((i * 5) % 4), (0, 3, 2, 0, 5)[i % 5], 0.1 * math.sin(i * 3)) for i in range(7)], ground=-9, haze=(30, 260, 0.55, "#e6edf2"), seed=12); K.ground("lag", -160, 160, -200, -3.9, pbr("asphalt_02", 4.0, bright=1.7, tint="#dccfb6"), z=-9)
    import dolfilm as DF; [DF.palm(p, h, i) for i, (p, h) in enumerate((((-4.6, -17, -9), 9.5), ((1.0, -22, -9), 10.5), ((-10.5, -24, -9), 11.0)))]
    for x, y in ((-7, -13.5), (-1.5, -14.5), (4, -13.8)): box("taxi", (x, y, -8.45), (3.6, 1.5, 0.6), mat("taxi", "#f0b51e", 0.3, coat=0.6), bevel=0.14); box("taxt", (x - 0.1, y, -7.95), (1.9, 1.3, 0.5), mat("taxg", "#22303a", 0.1, coat=0.8), bevel=0.14)
    K.world("kloofendal_48d_partly_cloudy_puresky", 1.3, rot=40, cam_strength=2.0); K.sun(-122, 36, 9.0, 0.5, "#ffe7bd"); K.sc.view_settings.exposure = 1.22; K.area((0.25, 0.9, 2.75), (0, 0.2, 1.3), 1.1, 60, "#fff3de", 0.5); K.area((1.9, -0.9, 2.8), (0, 0.4, 1.2), 1.2, 120, "#fff5e6"); K.area((0.2, -1.2, 2.85), (0, -3.4, 1.0), 1.6, 130, "#fff5e6")
    H = 1.84; back, front = Person("conback", 0, 0.36, H, glow=0.12), Person("con", 0, 0.36, H, glow=0.26); front.o.visible_camera = False; front.o.visible_shadow = False; front.o.visible_diffuse = False; back.o.visible_glossy = False; back.o.visible_shadow = False; back.o.visible_diffuse = False; front.o.data.uv_layers[0].data.foreach_set("uv", [1, 0, 0, 0, 0, 1, 1, 1]); K.CSCALE = 3.0
    def pose(t):
        z = ease(5.9, 8.9, t); c = V((lerp(0.98, 0.86, z), lerp(-0.92, -0.74, z), lerp(1.50, 1.52, z))); vy = 2 * MY - 0.36; hit = lambda zz, dx=0.0: V((0 + dx, vy, zz)); K.camera(c, tuple(hit(lerp(1.33, 1.415, z), lerp(0.10, 0.02, z))), lerp(50, 58, z), 5.6, (hit(1.4) - c).length); vc = V((c.x, 2 * MY - c.y, 0)); d = vc - V((0, 0.36, 0)); front.yaw = math.atan2(d.y, d.x) + math.pi / 2
        k = ease(5.02, 5.58, t); press = math.exp(-abs(t - 5.64) * 20); bx, by, bt = lerp(17, 4.4, k), lerp(50, 60.6, k), lerp(-28, -3, k); tie = ease(6.05, 6.45, t) * (1 - ease(7.35, 7.75, t)); rest = ease(5.95, 6.15, t); wig = 0.7 * math.sin(t * 15) * tie
        r = [bx + 3.6 + 0.2 * press, by - 2.6] if t < 5.95 else [lerp(lerp(8.0, 14.5, ease(5.95, 6.2, t) * 0), 3.3, tie) if t < 6.9 else lerp(14.5, 3.3, tie), (lerp(58, 68.5 + wig, tie) if t < 6.9 else lerp(41, 68.5 + wig, tie))]; l = [lerp(-14, -3.0, tie), lerp(41, 67.0 - wig, tie)]
        md = "flat" if t < 5.75 else "smirk"; s = dict(mood=md, look=[0.15 if t < 5.9 else 0.0, 0.5 if t < 5.9 else (0.35 if tie > 0.5 else 0.02)], bob=br(t, 0.3), lean=-1.2 * tie + 1.0 * ease(7.8, 8.3, t), l=l, lh="fist" if tie > 0.3 else "relaxed", r=r, rh="fist" if (t < 5.95 or tie > 0.3) else "relaxed", blink=6.0 < t < 6.1 or 7.72 < t < 7.82)
        front.pose(badgeAt=[round(bx, 2), round(by, 2), round(bt, 1)], **s); back.pose(**s); K.sc["glow"] = [0, 0, 0, 1, 0]
    return pose
# ---------------------------------------------------------------- S4 Sao Paulo office
def blueprint_png():
    w, h = 2000, 1000; im = Image.new("RGB", (w, h), "#1f5fae"); d = ImageDraw.Draw(im); W_ = "#eaf4ff"
    for x in range(0, w, 50): d.line([x, 0, x, h], fill="#2c6dbd" if x % 250 else "#3f80cf", width=2)
    for y in range(0, h, 50): d.line([0, y, w, y], fill="#2c6dbd" if y % 250 else "#3f80cf", width=2)
    d.rectangle([30, 30, w - 30, h - 30], outline=W_, width=8); d.rectangle([180, 700, 1820, 830], outline=W_, width=8); [d.rectangle([330 + i * 130, 758, 400 + i * 130, 772], fill=W_) for i in range(11)]; [d.rectangle([200 + q, 715 + j * 20, 290 + q, 725 + j * 20], fill=W_) for q in (0, 1510) for j in range(6)]
    d.line([300, 700, 300, 600, 1700, 600, 1700, 700], fill=W_, width=8); d.line([1000, 700, 1000, 600], fill=W_, width=8); d.rounded_rectangle([760, 300, 1240, 470], 70, outline=W_, width=10)
    for s in (-1, 1): d.line([1000 + s * 240, 380, 1000 + s * 640, 500], fill=W_, width=44); d.line([1000 + s * 240, 380, 1000 + s * 634, 498], fill="#1f5fae", width=26); d.ellipse([1000 + s * 660 - 60, 450, 1000 + s * 660 + 60, 570], outline=W_, width=10)
    for x, y in ((520, 330), (430, 540), (1480, 330), (1570, 540), (640, 540), (1360, 540)): d.line([x, y - 40, x, y + 40], fill=W_, width=12); d.polygon([(x, y - 14), (x - 44, y + 18), (x + 44, y + 18)], fill=W_); d.polygon([(x, y + 26), (x - 18, y + 42), (x + 18, y + 42)], fill=W_)
    d.ellipse([1290, 130, 1370, 210], outline=W_, width=10); d.ellipse([1315, 155, 1345, 185], fill=W_); f = K.font(FT("BebasNeue"), 130); d.text((120, 74), "NEW AIRPORT", font=f, fill=W_); d.text((1560, 110), "PLAN 1", font=K.font(FT("BebasNeue"), 84), fill=W_); return K.save(im, "blueprint.png")
def s4():
    wl = pbr("painted_plaster_wall", 2.4, tint="#f2ead9", bright=1.2); al = mat("alu", "#dfe3e6", 0.3, metal=0.7); K.ground("fl", -4, 4, -3.5, 2.7, pbr("herringbone_parquet", 1.6, coat=0.4, bright=1.45, tint="#fff0dc")); WY = 2.7; box("sill", (0, WY + 0.05, 0.22), (8, 0.3, 0.44), wl); box("sil2", (0, WY - 0.06, 0.46), (8, 0.42, 0.05), paint("#f4f1e8", 0.3, 0.2, coat=0.4), bevel=0.01); box("lint", (0, WY + 0.05, 4.3), (8, 0.3, 1.86), wl)
    for i in range(-3, 5): box("mul", (i * 1.02 - 0.46, WY + 0.06, 1.95), (0.07, 0.12, 2.95), al, bevel=0.008)
    box("tr", (0, WY + 0.06, 2.72), (8, 0.10, 0.06), al, bevel=0.006); quad("pane", (0, WY + 0.08, 1.9), 8, 2.9, K.glass(refl=0.05)); [box("bl", (0, WY - 0.06, 3.34 - 0.035 * i), (7.8, 0.045, 0.004), mat("blnd", "#f4efe2", 0.6), rot=(0.5, 0, 0)) for i in range(9)]
    G = -52; A.city(skyline(int(os.environ.get("SEED", 5)), 190, 125, 1100, 0.62, 34, 88, lambda x, y: abs(x - 6) < 22 and y < 260, tall=0.45), ground=G, haze=(90, 950, 0.70, "#d6e4f0"), seed=8); K.ground("gr", -900, 900, 20, 1200, mat("cityfloor", "#747d84", 0.95), z=G)
    de = A.glossy("rosewood_veneer1", 1.3, rough=0.12, bright=1.35, tint="#f0dccb"); TZ = 0.78; box("top", (0, 0.40, TZ - 0.03), (2.9, 0.95, 0.06), de, bevel=0.014); box("mod", (0, 0.16, 0.36), (2.5, 0.04, 0.70), de, bevel=0.01); [box("ped", (s * 1.12, 0.42, 0.36), (0.42, 0.80, 0.72), de, bevel=0.012) for s in (-1, 1)]; [box("pn", (x, 0.135, 0.38), (0.72, 0.02, 0.50), de, bevel=0.012) for x in (-0.82, 0.0, 0.82)]
    A.ph("vintage_telephone_wall_clock" if False else "standing_picture_frame_01", (1.18, 0.62, TZ), math.radians(-160), size=0.20); A.ph("potted_plant_02", (1.55, 2.30, 0), 2.5, size=1.35)
    bp = A.twoside(K.pic(blueprint_png(), 0.7), "#3b6fb0"); BL, BD, BX = 1.36, 0.62, -1.20; NS = 150; pap = sheet("bp", 1, 1, bp, lambda u, v: (u, v, 0), NS, 2); r0 = 0.030
    def unroll(k):
        s0 = 0.06 + (BL - 0.06) * k; vs = np.zeros(((NS + 1) * 3, 3)); s = np.linspace(0, BL, NS + 1); a = np.maximum(0, s - s0); tot = max(1e-6, BL - s0); wr = r0 + 0.0011 * tot / (2 * math.pi * r0); th = a / wr; rr = wr - 0.0011 * th / (2 * math.pi) * 0.8; x = np.where(a > 0, s0 + rr * np.sin(th), s); z = np.where(a > 0, wr - rr * np.cos(th), 0.0) + 0.0015 + 0.004 * np.exp(-(s / 0.05) ** 2) + 0.03 * np.maximum(0, (s - BL + 0.12) / 0.12) ** 2 * (k > 0.999)
        for j in range(3): q = j * (NS + 1); vs[q:q + NS + 1, 0] = BX + x; vs[q:q + NS + 1, 1] = 0.06 + BD * j / 2; vs[q:q + NS + 1, 2] = TZ + z
        pap.data.vertices.foreach_set("co", vs.ravel()); pap.data.update(); return BX + s0
    BS, BHt = 0.46, 0.20; red = mat("gift", "#c8202c", 0.35, coat=0.5); rib = mat("rib", "#f0c040", 0.3, metal=0.5, coat=0.5)
    def gbox():
        t = 0.012; [box("s", (s * (BS / 2 - t / 2), 0, BHt / 2), (t, BS * 0.66, BHt), red, bevel=0.002) for s in (-1, 1)]; [box("s", (0, s * (BS * 0.33 - t / 2), BHt / 2), (BS, t, BHt), red, bevel=0.002) for s in (-1, 1)]; box("b", (0, 0, t / 2), (BS, BS * 0.66, t), red); box("rv", (0, -BS * 0.33 - 0.001, BHt / 2), (0.05, 0.004, BHt), rib)
    def lid():
        box("l", (0, 0, 0.022), (BS + 0.022, BS * 0.66 + 0.022, 0.044), red, bevel=0.005); box("r1", (0, 0, 0.0455), (0.05, BS * 0.66 + 0.026, 0.004), rib); box("r2", (0, 0, 0.0455), (BS + 0.026, 0.05, 0.004), rib); box("r3", (0, -BS * 0.33 - 0.0125, 0.022), (0.05, 0.004, 0.046), rib)
        for s in (-1, 1): pts = [V((s * (0.015 + 0.085 * math.sin(a)), 0.0, 0.05 + 0.055 * (1 - math.cos(2 * a)) * 0.9 * math.sin(a * 0.9 + 0.3))) for a in np.linspace(0, math.pi, 14)]; [box("bw", tuple((p + q) / 2), ((q - p).length + 0.006, 0.045, 0.005), rib, rot=(0, -math.atan2((q - p).z, (q - p).x), 0)) for p, q in zip(pts, pts[1:])]
        revolve("kn", [(-0.028, 0.0), (-0.024, 0.018), (0.024, 0.018), (0.028, 0.0)], rib, n=16, axis="x", c=(0, 0, 0.065))
    gb, gl = K.group(gbox, name="gift"), K.group(lid, name="lid"); cash = A.stacks(A.wad(), -0.135, -0.085, 2, 3, 6, z=0.014, s=0.86, seed=3, rough=0, parent=gb); im = Image.new("RGBA", (1600, 430), (0, 0, 0, 0)); d = ImageDraw.Draw(im); d.rounded_rectangle([8, 8, 1591, 421], 70, fill="#fff8e2", outline="#17130f", width=18); d.rounded_rectangle([40, 40, 1559, 389], 48, outline="#d9a323", width=12); d.text((800, 222), "$10,000,000", font=K.ImageFont.truetype(A.INTER, 206), fill="#14803c", anchor="mm"); tag = quad("tag", (0, 0, 0), 0.94, 0.2526, K.pic(K.save(im, "ten_million.png"), 0.5, alpha=True, emit=0.12)); spr = K.group(lambda: [tube("sp", (s * 0.10, 0.0, -0.02), (s * 0.10, 0.0, 1.0), 0.006, K.STEEL(), n=8) for s in (-1, 1)], name="spr")
    K.world("kloofendal_48d_partly_cloudy_puresky", 1.25, rot=210, cam_strength=2.0); K.sun(128, 40, 8.0, 0.5, "#ffe9c4"); K.sc.view_settings.exposure = 0.62; K.area((-1.4, -3.6, 3.1), (0, 0.9, 1.0), 2.4, 420, "#fff3e0"); K.area((2.3, -1.6, 2.6), (0.4, 0.8, 1.1), 1.6, 120, "#fff6ea")
    con, dr = Person("con", -0.56, 1.14, 1.84, glow=0.13), Person("dir", 0.60, 1.12, 1.52, glow=0.13); POPT = 12.20; cz = K.group(lambda: None, name="none"); bc = A.briefcase(); bc.location = (-1.20, 0.50, TZ + 0.38); bc.rotation_euler = (0, 0, math.radians(12))
    def pose(t):
        z1, z2 = ease(9.23, 11.6, t), ease(11.9, 13.3, t); K.camera((lerp(-0.25, -0.04, z1) + 0.14 * z2, lerp(-3.10, -2.95, z1) + 0.42 * z2, lerp(2.02, 1.94, z1) - 0.16 * z2), (lerp(-0.14, -0.06, z1) + 0.20 * z2, 0.9, lerp(1.17, 1.14, z1) + 0.02 * z2), lerp(55, 56, z1) + 4 * z2, 6.3, lerp(4.2, 4.0, z1) - 0.4 * z2)
        k = ease(9.34, 10.55, t); xr = unroll(k); sl = ease(10.75, 11.85, t); bx = lerp(-0.62, 0.46, sl); by = lerp(0.24, 0.22, sl); appear = ease(10.45, 10.75, t); gb.location = (bx, by, TZ + 0.006); gb.rotation_euler = (0, 0, 0.10 * (1 - sl)); vis = t > 10.38; up = lerp(0.0, 0.0, appear); a = t - POPT
        if not vis: gb.location.z = -5
        elif appear < 1: gb.location = (bx - 0.35 * (1 - appear), by + 0.30 * (1 - appear), TZ + 0.006 + 0.34 * math.sin(math.pi * 0.5 * (1 - appear)) * (1 - appear) + 0.22 * (1 - appear))
        if a < 0: gl.location = gb.location + V((0, 0, BHt - 0.030)); gl.rotation_euler = gb.rotation_euler
        else: u = min(a, 0.86); gl.location = V((0.46 + 0.75 * u, 0.22 + 0.55 * u, TZ + BHt + 3.1 * u - 4.9 * u * u)); gl.rotation_euler = (1.2 * u, 5.5 * u, 0.8 * u)
        if a >= 0.86: gl.location.z = -3
        q = 0.0 if a < 0 else 1 - math.exp(-a * 9) * math.cos(a * 17); tz = TZ + 0.05 + 0.36 * q; tag.location = (0.46, 0.20, tz); tag.scale = (0.45 + 0.55 * min(1.15, q),) * 3; tag.hide_render = a < 0.02; tag.rotation_euler = (math.radians(-8), 0, 0.03 * math.sin(t * 5) * math.exp(-max(0, a) * 1.0)); spr.location = (0.46, 0.215, TZ + 0.02); spr.scale = (1, 1, max(0.02, tz - TZ - 0.06)); [setattr(c, "hide_render", a < 0.02) for c in spr.children]
        if t < 10.38: lc = con.hand(V((BX + 0.10, 0.30, TZ + 0.03))); rc = con.hand(V((min(xr, 0.14), 0.32, TZ + 0.07)))
        elif t < 11.95: q = ease(10.72, 11.0, t); e = ease(10.35, 10.48, t); up = [con.hand(gb.location + V((s * (BS / 2 + 0.01), 0, 0.10))) for s in (-1, 1)] if vis else [[-14, 42], [14, 42]]; lc = [lerp(up[0][i], (-14, 42)[i], q) for i in (0, 1)]; rc = [lerp(up[1][i], up[0][i] , q) for i in (0, 1)]
        else: w = ease(11.95, 12.35, t); rc = [lerp(26, 24, w), lerp(50, 58, w)]; lc = [-14, 42]
        con.pose(mood="grin" if t < 11.0 or t > 12.3 else "smirk", look=[0.6, 0.35] if t < 11.9 else [0.9, 0.1], bob=br(t), l=lc, lh="flat" if t < 10.6 else "relaxed", r=rc, rh="flat" if t < 11.95 else "open", blink=blink(t, 0.3))
        sh = a >= 0; fg = ease(13.05, 14.05, t); dr.who = "dir"; hit = math.exp(-a * 7) if sh else 0; dr.pose(mood=("smile" if t < 9.8 else "flat" if not sh else "shock" if t < 13.25 else "o" if t < 14.15 else "grin"), look=[-0.6, 0.3] if t < 11.6 else [-0.25, 0.75] if t < 13.2 else [0, 0.35], bob=br(t, 0.4, 0.5, 1.0) + 2.4 * hit, l=[-13, 43] if not sh or t > 14.2 else [-17, 56 + 4 * hit], lh="relaxed" if not sh or t > 14.2 else "open", r=[12.5, 55], rh="fist", fog=round(fg, 2), sweat=t > 13.4, blink=blink(t, 1.1) and not sh); K.sc["glow"] = [0, 0, 0, 1, 0]
    return pose
# ---------------------------------------------------------------- boardroom (S7, S8a)
def boardroom(front=False):
    ww = pbr("rosewood_veneer_02", 1.4, coat=0.45, bright=1.15, tint="#f3dcc0", sat=0.8); wl = pbr("painted_plaster_wall", 2.4, tint="#e9c79a", bright=1.15); tr = paint("#f5eee0", 0.35, 0.2); K.ground("fl", -4, 4, -6, 5.2, pbr("dirty_carpet", 1.4, tint="#8c5a44", bright=1.5)); return ww, wl, tr
def mic(loc, yaw=0.0):
    def mk(): b = mat("micb", "#1a1b1e", 0.4, coat=0.3); revolve("b", [(0, 0.0), (0, 0.045), (0.018, 0.040), (0.022, 0.0)], b, n=24, axis="z"); pts = [V((0, -0.10 * q * q, 0.02 + 0.20 * q)) for q in np.linspace(0, 1, 6)]; [tube("n", p, q, 0.0045, b, n=8) for p, q in zip(pts, pts[1:])]; tube("h", pts[-1], pts[-1] + V((0, -0.045, 0.012)), 0.011, mat("micf", "#2e3034", 0.9), n=12)
    return K.group(mk, loc, yaw, name="mic")
def rounded_top(x0, x1, y0, y1, z, r, m, th=0.055):
    pts = []
    for cx, cy, a0 in ((x1 - r, y0 + r, -90), (x1 - r, y1 - r, 0), (x0 + r, y1 - r, 90), (x0 + r, y0 + r, 180)): pts += [(cx + r * math.cos(math.radians(a0 + q * 9)), cy + r * math.sin(math.radians(a0 + q * 9))) for q in range(11)]
    c = V(((x0 + x1) / 2, (y0 + y1) / 2, 0)); ring = lambda k, zz: [V((c.x + (x - c.x) * (1 - k / (x1 - x0) * 2), c.y + (y - c.y) * (1 - k / (y1 - y0) * 2), zz)) for x, y in pts]; return J.loft("table", [ring(0.03, z - th), ring(0.0, z - th + 0.01), ring(0.0, z - 0.006), ring(0.006, z)], [m], crease=30)
def s7():
    ww, wl, tr = boardroom(); BY = 5.2; HC = 3.6; wins = [(1.05, 2.45), (3.3, 4.7), (5.55, 6.95)]; K.wall("bk", (-4, BY), (4, BY), 0, HC + 2, wl, [(a, b, 0.85, 3.05) for a, b in wins], 0.3); [K.sash(((a + b) / 2 - 4, BY + 0.02, 1.95), b - a, 2.2, tr, muntins=(1, 2), curtain="#b9483a") for a, b in wins]; [K.wall("sd", (s * 4, BY) if s > 0 else (s * 4, -6), (s * 4, -6) if s > 0 else (s * 4, BY), 0, HC, wl, [], -0.2) for s in (-1, 1)]; box("wains", (0, BY - 0.02, 0.42), (8, 0.05, 0.84), ww, bevel=0.01); box("rail", (0, BY - 0.05, 0.86), (8, 0.09, 0.05), ww, bevel=0.01); box("corn", (0, BY - 0.06, HC - 0.08), (8, 0.14, 0.16), tr, bevel=0.03)
    [A.ph("fancy_picture_frame_02" if s > 0 else "fancy_picture_frame_01", (s * 1.12, BY - 0.04, 1.55), 0, size=0.72) for s in (-1, 1)]; TZ = 0.77; top = A.glossy("rosewood_veneer1", 1.5, rough=0.03, bright=1.1); rounded_top(-1.95, 1.95, -0.15, 2.45, TZ, 0.35, top); box("apr", (0, 1.15, TZ - 0.12), (3.3, 2.0, 0.14), ww); box("frp", (0, -0.03, 0.36), (3.3, 0.05, 0.70), ww, bevel=0.01); [box("frm", (x, -0.06, 0.36), (0.9, 0.02, 0.46), ww, bevel=0.012) for x in (-1.0, 0, 1.0)]; [box("lg", (x, 1.15, 0.33), (0.35, 1.5, 0.66), ww, bevel=0.02) for x in (-1.1, 1.1)]
    xs = (-1.02, -0.34, 0.36, 1.04); [A.ph("dining_chair_02", (x, 3.06, 0), 0.0, size=1.06) for x in xs]; [mic((x + 0.22, 2.02, TZ), 0.0) for x in xs]; [box("pap", (x - 0.04, 1.98, TZ + 0.003), (0.21, 0.297, 0.004), mat("paper", "#f8f6ef", 0.8), rot=(0, 0, 0.06 * math.sin(x * 9))) for x in xs]; [A.ph("jug_01", (x, 1.35, TZ), 1.0, size=0.24) for x in (0.0,)]
    gls = mat("wglass", "#eef6f8", 0.03, glass=True); [revolve("gl", [(0.0, 0.0), (0.0, 0.028), (0.11, 0.034), (0.11, 0.031), (0.006, 0.025), (0.006, 0.0)], K.glass("#f2f8fa", refl=0.2), n=24, axis="z", c=(x - 0.24, 2.12, TZ)) for x in xs]; A.ph("Chandelier_01", (0.0, 2.3, 2.45), 0, size=1.15); [tube("chn", (0.0, 2.3, 3.5), (0.0, 2.3, HC + 2), 0.012, K.BRASS(), n=8)]
    A.city([(-22 + 9 * i, 50 + 8 * (i % 3), 9, 9, 24 + 9 * ((i * 5) % 4), i % 6, 0.1 * i) for i in range(6)], ground=-12, haze=(30, 220, 0.6, "#e2ecf4"), seed=5); K.world("kloofendal_48d_partly_cloudy_puresky", 1.5, rot=100, cam_strength=2.8); K.sun(70, 36, 8.0, 0.6, "#ffe9c6"); K.sc.view_settings.exposure = 0.45; K.area((0.5, -3.8, 3.3), (0, 2.5, 1.0), 2.4, 260, "#fff2df"); K.area((-3.6, 1.0, 2.8), (0, 2.5, 0.9), 1.6, 70, "#fff2df"); K.area((0.0, -4.2, 1.6), (0, -0.3, 0.9), 2.0, 55, "#fff2df")
    P = {n: Person(n, x, 2.86, h, z=-0.42, glow=0.12) for n, x, h in (("lead", xs[0], 1.78), ("quest", xs[1], 1.74), ("buyer", xs[2], 1.71), ("dirx", xs[3], 1.60))}; ow, la = Person("ownerback", 0.50, -0.42, 1.70, z=-0.30, glow=0.14), Person("ladyback", -0.50, -0.44, 1.62, z=-0.28, glow=0.14); [A.ph("dining_chair_02", (x, -0.66, 0), math.pi, size=0.94) for x in (-0.50, 0.50)]
    def pose(t):
        z = ease(22.15, 24.1, t); K.camera((0.06 - 0.03 * z, -5.75 + 0.25 * z, 3.02), (0.01 + 0.03 * z, 2.86, 1.13), 111 + 1.5 * z, 8.0, 8.7 - 0.25 * z); k = ease(22.62, 23.35, t); tn = ease(23.15, 23.45, t); look = lambda x0: [round(tn * (0.95 if x0 < xs[1] else -0.95), 2), round(0.15 * (1 - tn), 2)]; turn = lambda x0: round(tn * (0.24 if x0 < xs[1] else -0.24), 2)
        P["quest"].pose(mood="flat", look=[0, 0.1] if t < 22.7 else [0, 0], bob=br(t, 0.3), l=[-12, 46], r=[lerp(12, 19, k), lerp(46, 99, k)], er="up" if k > 0.35 else "down", rh="relaxed" if k < 0.4 else "flat", talk=False, blink=False); P["lead"].pose(mood="flat", turn=turn(xs[0]), look=look(xs[0]), bob=br(t, 0.3, 0.4, 1), lean=1.5 * tn, l=[-12, 46], r=[12, 46]); P["buyer"].pose(mood="flat", turn=turn(xs[2]), look=look(xs[2]), bob=br(t, 0.3, 0.45, 2), lean=-1.5 * tn, l=[-12, 46], r=[12, 46]); P["dirx"].pose(mood="worry", talk=False, turn=turn(xs[3]), look=look(xs[3]), bob=br(t, 0.35, 0.7, 2), lean=-1.0 * tn, l=[-11, 46], r=[11, 46], sweat=True)
        ow.pose(bob=br(t, 0.25, 0.4, 2), lean=-2.5 * tn, l=[-14, 46], r=[14, 46]); la.pose(bob=br(t, 0.25, 0.42, 1), lean=1.0 * tn, l=[-14, 46], r=[14, 46]); K.sc["glow"] = [0, 0, 0, 1, 0]
    return pose
# ---------------------------------------------------------------- S8a: the map on the boardroom screen
ATLAS = os.environ.get("ATLAS", "/tmp/air/atlas/package")
def _countries(res):
    """Natural Earth country shapes (public domain, npm world-atlas): [(name, [[(lon, lat), ...] rings])]"""
    j = json.load(open(f"{ATLAS}/countries-{res}.json")); (kx, ky), (tx, ty) = j["transform"]["scale"], j["transform"]["translate"]; arcs = []
    for a in j["arcs"]:
        x = y = 0; o = []
        for dx, dy in a: x += dx; y += dy; o.append((x * kx + tx, y * ky + ty))
        arcs.append(o)
    def ring(ix):
        o = []
        for i in ix: a = arcs[i] if i >= 0 else arcs[~i][::-1]; o += a[1:] if o else a
        return o
    return [(g["properties"]["name"], [ring(r) for poly in (g["arcs"] if g["type"] == "MultiPolygon" else [g["arcs"]]) for r in poly[:1]]) for g in j["objects"]["countries"]["geometries"] if g.get("arcs")]
def map_png(name, res, lon0, lon1, lat0, lat1, ppd, halo, mark=False):
    p = f"{K.GEN}/pics/{name}"
    if os.path.exists(p): return p
    from PIL import ImageFilter
    S = lambda q: ((q[0] - lon0) * ppd, (lat1 - q[1]) * ppd); W, H = int((lon1 - lon0) * ppd), int((lat1 - lat0) * ppd); mask = Image.new("L", (W, H), 0); dm = ImageDraw.Draw(mask); C = [(n, [[S(q) for q in r] for r in rs if len(r) > 2]) for n, rs in _countries(res)]
    for n, rs in C: [dm.polygon(r, fill=255) for r in rs if max(q[0] for q in r) > 0 and min(q[0] for q in r) < W]
    k = 8 if W > 3000 else 4; sm = mask.resize((W // k, H // k)); near = np.asarray(sm.filter(ImageFilter.GaussianBlur(halo / k)).resize((W, H)), np.float32) / 255; wide = np.asarray(sm.filter(ImageFilter.GaussianBlur(halo * 3 / k)).resize((W, H)), np.float32) / 255
    deep, mid, sh = (np.array(c, np.float32) for c in ((18, 120, 214), (36, 164, 232), (126, 226, 240))); a = np.clip(wide * 2.2, 0, 1)[..., None]; b = np.clip(near * 2.0, 0, 1)[..., None]; im = Image.fromarray(np.uint8(np.clip((deep * (1 - a) + mid * a) * (1 - b) + sh * b, 0, 255))); d = ImageDraw.Draw(im)
    for v in range(-180, 181, 10): d.line([S((v, lat0)), S((v, lat1))], fill=(96, 190, 240), width=max(1, int(ppd / 30)))
    for v in range(-90, 91, 10): d.line([S((lon0, v)), S((lon1, v))], fill=(96, 190, 240), width=max(1, int(ppd / 30)))
    cols = ["#f2dfa0", "#cfe08e", "#f0c98c", "#e6e59c", "#bfd78a"]; lw = 6 if mark else max(2, int(ppd / 14))
    for i, (n, rs) in enumerate(C):
        for r in rs:
            if max(q[0] for q in r) < 0 or min(q[0] for q in r) > W or max(q[1] for q in r) < 0 or min(q[1] for q in r) > H: continue
            d.polygon(r, fill="#2fa84f" if n == "Brazil" else "#f7e3a4" if mark and "Cayman" in n else cols[sum(map(ord, n)) % 5]); d.line(r + [r[0]], fill="#fffbe9" if n != "Brazil" else "#ffe14a", width=lw if n != "Brazil" else lw * 2, joint="curve")
    if not mark: f = K.ImageFont.truetype(A.INTER, int(ppd * 5.4)); x, y = S((-52.5, -9.5)); d.text((x, y), "BRAZIL", font=f, fill="#ffffff", stroke_width=int(ppd * 0.35), stroke_fill="#14532a", anchor="mm")
    if mark:
        c = S((-80.45, 19.52)); R = ppd * 1.05
        for w_, col in ((ppd * 0.17, "#ffffff"), (ppd * 0.10, "#e0241b")): d.ellipse([c[0] - R * 1.12, c[1] - R * 0.72, c[0] + R * 1.12, c[1] + R * 0.72], outline=col, width=int(w_)) if w_ < ppd * 0.15 else d.ellipse([c[0] - R * 1.12 - ppd * 0.035, c[1] - R * 0.72 - ppd * 0.035, c[0] + R * 1.12 + ppd * 0.035, c[1] + R * 0.72 + ppd * 0.035], outline=col, width=int(w_))
    os.makedirs(os.path.dirname(p), exist_ok=True); im.save(p); return p
def s8a():
    Image.MAX_IMAGE_PIXELS = None; ww, wl, tr = boardroom(); BY = 2.6; SW, SH, SZ = 3.0, 2.62, 1.98; K.wall("bk", (-4, BY), (4, BY), 0, 3.9, wl, [], 0.2); K.ground("cl", -4, 4, 0.2, BY, mat("ceil", "#f6f2ea", 0.9), z=3.86); [box("pan", (x, BY - 0.02, 1.9), (1.06, 0.045, 3.8), ww, bevel=0.015) for x in (-3.3, -2.2, -1.1, 0, 1.1, 2.2, 3.3)]; box("corn", (0, BY - 0.07, 3.72), (8, 0.16, 0.18), tr, bevel=0.03); wa = (-112.0, 8.0, -58.0, 46.0); ca = (-91.0, -69.0, 10.0, 29.0)
    m1, m2 = K.pic(map_png("map_world.png", "50m", *wa, 54, 46), 0.45, emit=0.36), K.pic(map_png("map_carib.png", "10m", *ca, 250, 60, True), 0.45, emit=0.36); scr = quad("scr", (0, BY - 0.075, SZ), SW, SH, m1); scr.data.materials.append(m2); uv = scr.data.uv_layers[0]; fr = mat("frame", "#1d1e22", 0.35, coat=0.5)
    for s in (-1, 1): box("fr", (s * (SW / 2 + 0.05), BY - 0.085, SZ), (0.10, 0.07, SH + 0.2), fr, bevel=0.012); box("fr", (0, BY - 0.085, SZ + s * (SH / 2 + 0.05)), (SW, 0.07, 0.10), fr, bevel=0.012)
    TZ = 0.77; rounded_top(-1.5, 1.5, -2.6, 1.6, TZ, 0.35, A.glossy("rosewood_veneer1", 1.5, rough=0.03, bright=1.1)); [mic((s * 0.95, y, TZ), s * 1.57) for s in (-1, 1) for y in (-0.6, 0.5)]; [box("pap", (s * 0.95, y, TZ + 0.003), (0.297, 0.21, 0.004), mat("paper", "#f8f6ef", 0.8), rot=(0, 0, 0.05 * y)) for s in (-1, 1) for y in (-0.1, 1.0)]; [A.ph("dining_chair_02", (s * 1.85, y, 0), -s * math.pi / 2, size=1.06) for s in (-1, 1) for y in (-0.1, 0.9)]
    K.world("kloofendal_48d_partly_cloudy_puresky", 1.3, rot=100, cam_strength=2.4); K.sun(-130, 42, 2.0, 0.6, "#ffe9c6"); K.sc.view_settings.exposure = 0.48; K.area((-3.4, -1.5, 3.0), (0, 2.5, 1.2), 2.0, 130, "#fff2df"); K.area((3.4, -2.0, 3.0), (0, 2.5, 1.2), 2.0, 110, "#fff2df"); q = Person("quest", -1.02, 1.86, 1.74, glow=0.16)
    def pose(t):
        u = ease(24.1, 25.22, t); z = ease(24.22, 25.28, t); span = math.exp(lerp(math.log(70), math.log(4.6), z)); mv = ease(24.15, 24.95, t); lon, lat = lerp(-57, -80.5, mv), lerp(-10, 19.5, mv); h = span * SH / SW; det = span < 20 and ca[0] + span / 2 < lon < ca[1] - span / 2 and ca[2] + h / 2 < lat < ca[3] - h / 2; b = ca if det else wa; scr.data.polygons[0].material_index = int(det)
        f = lambda sx, sy: [(lon + sx * span / 2 - b[0]) / (b[1] - b[0]), (lat + sy * h / 2 - b[2]) / (b[3] - b[2])]; uv.data.foreach_set("uv", f(-1, -1) + f(1, -1) + f(1, 1) + f(-1, 1)); scr.data.update()
        K.camera((0.0, lerp(-3.1, 0.62, u), lerp(2.02, SZ, u)), (0.0, BY, lerp(1.66, SZ, u)), lerp(50, 41, u), 8.0, BY - lerp(-3.1, 0.62, u)); q.pose(mood="flat", look=[0.7, 0.2], bob=br(t, 0.3), l=[-13, 42], r=q.hand(V((-0.42, 1.95, 1.50))), rh="point", er="up", talk=int(t * 9) % 2 == 0); K.sc["glow"] = [0, 0, 0, 1, 0]
    return pose
# ---------------------------------------------------------------- S11 vault: the owners pay
def vault_door(loc, R=1.15):
    """round bank vault door seen from the front (faces -y): stepped steel plug, bolts, spoked wheel, hinge"""
    st, dk, gd = mat("vst", "#dfe4e9", 0.28, metal=0.9), mat("vdk", "#7f8890", 0.3, metal=0.95), A.GOLD()
    def mk():
        revolve("ring", [(0.30, R * 1.30), (-0.02, R * 1.30), (-0.10, R * 1.24), (-0.10, R * 1.08), (0.0, R * 1.03), (0.30, R * 1.03)], st, n=96, axis="y"); revolve("plug", [(0.25, R), (-0.05, R), (-0.11, R * 0.96), (-0.11, R * 0.80), (-0.16, R * 0.77), (-0.16, R * 0.50), (-0.13, R * 0.47), (-0.13, 0.0)], st, n=96, axis="y"); revolve("gold", [(-0.112, R * 0.885), (-0.125, R * 0.88), (-0.125, R * 0.865), (-0.112, R * 0.86)], gd, n=96, axis="y")
        for i in range(24): a = i * math.pi / 12; revolve("bolt", [(-0.125, 0.0), (-0.125, 0.026), (-0.10, 0.032)], dk, n=16, axis="y", c=(R * 1.16 * math.cos(a), 0, R * 1.16 * math.sin(a)))
        for i in range(12): a = (i + 0.5) * math.pi / 6; revolve("bolt2", [(-0.20, 0.0), (-0.20, 0.034), (-0.15, 0.040)], gd, n=20, axis="y", c=(R * 0.635 * math.cos(a), 0, R * 0.635 * math.sin(a)))
        revolve("hub", [(-0.34, 0.0), (-0.34, 0.07), (-0.13, 0.10)], gd, n=32, axis="y")
        for i in range(5): a = math.pi / 2 + i * 2 * math.pi / 5; c, s = math.cos(a), math.sin(a); tube("sp", (0, -0.30, 0), (c * R * 0.36, -0.30, s * R * 0.36), 0.020, st, n=14); revolve("kn", [(-0.345, 0.0), (-0.335, 0.030), (-0.265, 0.030), (-0.255, 0.0)], st, n=18, axis="y", c=(c * R * 0.38, 0, s * R * 0.38))
        bpy.ops.mesh.primitive_torus_add(major_radius=R * 0.29, minor_radius=0.018, major_segments=72, minor_segments=12, rotation=(math.pi / 2, 0, 0), location=(0, -0.30, 0)); o = bpy.context.object; o.data.materials.append(st); [setattr(p, "use_smooth", True) for p in o.data.polygons]
        [box("hg", (-R * 1.30, -0.08, s * R * 0.45), (0.30, 0.22, 0.30), dk, bevel=0.03) for s in (-1, 1)]; tube("pin", (-R * 1.42, -0.12, -R * 0.72), (-R * 1.42, -0.12, R * 0.72), 0.055, st, n=24)
    return K.group(mk, loc, name="vdoor")
def safe_box(color, side=-1, w=0.44, h=0.40, d=0.34):
    """small home safe, origin at its centre, open mouth faces -y, door swung open on its outer side (side -1 left, 1 right)"""
    m, ins, st = mat("safe" + color, color, 0.35, coat=0.6), mat("safein", "#5b6168", 0.6), mat("sst", "#cfd4d9", 0.2, metal=0.95); t = 0.032
    def mk():
        for s in (-1, 1): box("s", (s * (w / 2 - t / 2), 0, 0), (t, d, h), m, bevel=0.008); box("s", (0, 0, s * (h / 2 - t / 2)), (w, d, t), m, bevel=0.008)
        box("bk", (0, d / 2 - t / 2, 0), (w - 0.01, t, h - 0.01), ins); box("rim", (0, d / 2 - t, 0), (w - 2 * t, 0.004, h - 2 * t), ins)
        def door(): box("dr", (-w / 2 + 0.02, 0, 0), (w - 0.02, 0.045, h - 0.02), m, bevel=0.008); revolve("dial", [(-0.050, 0.0), (-0.050, 0.040), (-0.022, 0.046)], st, n=32, axis="y", c=(-w * 0.45, 0, 0.03)); revolve("dial2", [(-0.062, 0.0), (-0.062, 0.016), (-0.05, 0.018)], mat("dk", "#22252a", 0.4), n=20, axis="y", c=(-w * 0.45, 0, 0.03)); tube("hn", (-w * 0.68, -0.045, 0.03), (-w * 0.68, -0.045, -0.07), 0.010, st, n=12)
        g = K.group(door, (side * w / 2, -d / 2, 0), name="sd"); g.scale = (-side, 1, 1); return g
    return K.group(mk, name="safe")
def s11():
    st = pbr("marble_01", 2.2, tint="#fbf4ea", bright=1.3, sat=0.65); pan = mat("vpan", "#cfd3d6", 0.35, metal=0.55, grime=0.15); BY, HC = 4.3, 4.3; K.ground("fl", -4, 4, -6, BY, pbr("marble_01", 3.0, tint="#f2e8da", bright=1.05, sat=0.7, coat=0.8)); K.wall("bk", (-4, BY), (4, BY), 0, HC, st, [], 0.3); [K.wall("sd", (s * 2.6, BY) if s > 0 else (s * 2.6, -6), (s * 2.6, -6) if s > 0 else (s * 2.6, BY), 0, HC, st, [(1.6, 3.4, 2.5, 3.9), (4.0, 5.6, 2.5, 3.9)] if s > 0 else [], -0.25) for s in (-1, 1)]; K.ground("cl", -2.6, 2.6, -1.2, BY, mat("ceil", "#f6f2ea", 0.9), z=HC); vault_door((0, BY - 0.02, 2.05), 1.12)
    [box("rb", (s * 1.72, BY - 0.03, 2.1), (0.10, 0.08, 4.2), pan, bevel=0.02) for s in (-1, 1)]; wd = A.wad()
    for s in (-1, 1): sh = A.ph("steel_frame_shelves_03", (s * 2.08, 3.72, 0), 0, size=2.3)
    for s in (-1, 1):
        for zz in (0.62, 1.20, 1.78): A.stacks(wd, s * 2.08 - 0.28, 3.55, 3, 3, 7, z=zz - 0.02, s=1.2, seed=int(zz * 10) + s, rough=0.4)
    box("dais", (0, 2.95, 0.15), (3.4, 2.1, 0.30), st, bevel=0.02); TZ = 0.77; tb = rounded_top(-1.34, 1.34, -0.62, 0.72, TZ, 0.22, A.glossy("rosewood_veneer1", 1.5, rough=0.03, bright=1.15)); ww = pbr("rosewood_veneer_02", 1.4, coat=0.45, bright=0.9, tint="#d9b690", sat=0.8); box("apr", (0, 0.05, TZ - 0.11), (2.3, 1.0, 0.12), ww, bevel=0.01); [box("lg", (x, 0.05, 0.33), (0.30, 0.8, 0.66), ww, bevel=0.02) for x in (-0.85, 0.85)]
    sA, sB = safe_box("#2f6b4f", -1), safe_box("#7d2f3a", 1); S = {-1: sA, 1: sB}; T0, SCL, FPSB = 34.1, 1.40, 60; PX, PY, PZ = 0.60, 0.24, 1.14; rs = random.Random(4); items = []; wads = []
    for s in (-1, 1):
        for i in range(38): o = wd.copy(); K.sc.collection.objects.link(o); o.scale = (SCL,) * 3; o.hide_render = False; f = int((34.42 - T0) * FPSB + i * 3.5 + (s > 0) * 5); items.append((o, f, V((s * (PX - 0.10) + rs.uniform(-.09, .09), PY - 0.20 + rs.uniform(-.03, .03), PZ - 0.14 + rs.uniform(-.05, .05))), (rs.uniform(-.5, .5), rs.uniform(-.5, .5), rs.uniform(-1.2, 1.2)), (-s * rs.uniform(0.15, 0.75), -rs.uniform(0.05, 0.65), -rs.uniform(1.7, 2.3)))); wads.append((o, T0 + f / FPSB))
    col = box("col", (0, 0.05, TZ - 0.05), (2.68, 1.34, 0.10), pan); col.hide_render = True; flo = box("flo", (0, -1, -0.1), (8, 8, 0.2), pan); flo.hide_render = True; bar = [box("rimc", p, q, pan) for p, q in (((0, 0.76, TZ + 0.25), (2.7, 0.04, 0.5)), ((0, -0.66, TZ + 0.04), (2.7, 0.04, 0.09)), ((-1.37, 0, TZ + 0.3), (0.04, 1.4, 0.6)), ((1.37, 0, TZ + 0.3), (0.04, 1.4, 0.6)), ((-1.08, 0.50, TZ + 0.3), (0.50, 0.44, 0.6)), ((1.08, 0.50, TZ + 0.3), (0.50, 0.44, 0.6)))]; [setattr(b, "hide_render", True) for b in bar]; res = A.drop(items, [(col, "BOX"), (flo, "BOX")] + [(b, "BOX") for b in bar], 300, FPSB)
    bad = [o for o, tr in res.items() if tr[-1][0].z < TZ or abs((tr[-1][1] @ V((0, 0, 1))).z) < 0.6]; [(res.pop(o), setattr(o, "hide_render", True)) for o in bad]; wads = [q for q in wads if q[0] not in bad]; print("bundles taken out (fell off or stood on end):", len(bad))
    K.world("kloofendal_48d_partly_cloudy_puresky", 1.3, rot=150, cam_strength=2.5); K.sun(12, 44, 9.0, 0.5, "#ffe3ae"); K.sc.view_settings.exposure = 0.72; K.area((-0.6, -3.6, 3.4), (0, 0.8, 1.1), 2.2, 300, "#fff8ee"); K.area((0, 1.6, 4.1), (0, 2.6, 1.3), 1.8, 110, "#fffaf2"); K.area((0, 1.0, 2.6), (0, 1.6, 5), 2.4, 60, "#fffaf2"); [K.beam([(2.55, y0, 2.6), (2.55, y0 + 1.0, 2.6), (2.55, y0 + 1.0, 3.8), (2.55, y0, 3.8)], (-0.72, -0.15, -0.68), 3.6, "#ffe2ae", 0.10, 1.3) for y0 in (1.1, 2.9)]
    ow, la = Person("owner", -0.80, 1.02, 1.68, glow=0.13), Person("lady", 0.80, 1.02, 1.60, glow=0.13); B3 = [Person(n, x, 2.55, h, z=0.30, glow=0.12) for n, x, h in (("buyer", -0.66, 1.66), ("lead", 0.0, 1.74), ("quest", 0.66, 1.68))]; GR = {-1: 36.92, 1: 37.04}
    def pose(t):
        z = ease(34.1, 39.05, t); K.camera((0.0, lerp(-4.10, -3.62, z), lerp(2.12, 2.02, z)), (0.0, 1.0, lerp(1.36, 1.40, z)), 60, 7.1, 4.9 - 0.4 * z); A.play(res, t, T0, FPSB)
        for o, tt in wads: o.hide_render = t < tt - 0.02
        for s, p in ((-1, ow), (1, la)):
            g0 = GR[s]; up = ease(34.1, 34.42, t); dn = ease(g0 - 0.45, g0, t); sk = math.sin(t * 21 + s) * 0.05 * up * (1 - dn); a = lerp(0.35, 1.05, up) * (1 - dn) + sk; b = S[s]; c = V((s * lerp(PX, 1.06, dn), lerp(PY, 0.50, dn), lerp(lerp(1.08, PZ, up), TZ + 0.202, dn) + 0.02 * sk)); b.location = c; b.rotation_euler = (a, 0, -s * 0.22 * (1 - dn) * up + s * 0.10 * dn); side = lambda q, dz=0.0: p.hand(c + V((q * 0.245, 0.02, dz)))
            wp = ease(g0 + 0.08, g0 + 0.42, t) * (1 - ease(38.62, 38.95, t)); rel = ease(g0, g0 + 0.25, t); w = 5.2 * math.sin((t - g0) * 8.5) if t > g0 + 0.4 else 0
            hd = [side(-1), side(1)]; inner = 1 if s < 0 else 0; rest = [[-13, 43], [13, 43]]; l, r = hd
            if t > g0 - 0.02: free = [lerp(hd[inner][0], rest[inner][0], rel), lerp(hd[inner][1], rest[inner][1], rel)]; tgt = [w * 0.9 + (3.0 if inner else -3.0), 88.0]; fr = [lerp(free[0], tgt[0], wp), lerp(free[1], tgt[1], wp)]; (l, r) = (l, fr) if inner else (fr, r)
            kw = dict(el="up", lh="flat") if (not inner and wp > 0.4) else {}; kw.update(dict(er="up", rh="flat") if (inner and wp > 0.4) else {}); kw.setdefault("lh", "fist" if t < g0 or inner else "relaxed"); kw.setdefault("rh", "fist" if t < g0 or not inner else "relaxed")
            p.pose(mood="worry" if t < g0 else "o" if t < 38.3 else "smile", look=[-s * 0.3, 0.6] if t < g0 else [0, 0.1], bob=br(t, 0.4, 0.6, s) + 0.9 * abs(sk) * 10, lean=-s * 2.0 * up * (1 - dn), l=l, r=r, sweat=t < 38.3, blink=wp > 0.9 and math.sin(t * 2) > 0.2, **kw)
        for i, p in enumerate(B3): n = max(0.0, math.sin((t - 34.9 - 0.22 * i) * 5.4)) * ease(34.8, 35.2, t); p.pose(mood="smirk" if i != 2 else "smile", look=[(0.35, 0, -0.35)[i], 0.30 + 0.65 * n], bob=br(t, 0.2, 0.4, i) + 2.6 * n, l=[-12.5, 42], r=[12.5, 42], blink=n > 0.75)
        K.sc["glow"] = [0, 0, 0, 1, 0]
    return pose
