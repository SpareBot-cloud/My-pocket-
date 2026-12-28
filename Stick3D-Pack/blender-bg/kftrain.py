# Shinkansen models for the kingfisher Short (style V1.2): real-shaped lofted bodies, never boxes.
#   shinkansen("long", ncars)  JR West 500 Series (photos: Wikimedia Commons "JRW 500 series shinkansen set W1", "Shinkansen Series 500 (8062065107)"):
#                              ~15 m nearly round pointed nose (the "beak"), periwinkle nose panel, bubble windscreen, lamps under it, dark-blue window band
#   shinkansen("blunt", ncars) the 1990s test train before the redesign: short rounded wedge nose (300-Series-like), same silver-white body with a blue belt
# Axes (metres): +x nose, y left, z up, rail top z = 0, the nose tip sits at the root origin. Parts hang under one root empty.
import math
import bpy, bmesh
from mathutils import Vector, Matrix
import jet as J
from jet import mat, loft, box, tube, finish, V, lin

W_HALF, H_ROOF, CAR = 1.69, 3.69, 25.0
KIND = {   # nose length, tip centre height, shape exponents, roundness of the section, windscreen span (fraction of the nose from the tip), panels
    "long":  dict(Ln=15.0, tip=1.30, p=1.55, q=0.88, qb=0.75, n_nose=2.15, ws=(0.52, 0.80), ws_phi=46, blue=(0.05, 0.56, 44), lamp=(0.60, 0.70, 56, 76)),
    "blunt": dict(Ln=6.4, tip=1.05, p=2.0, q=0.46, qb=0.5, n_nose=2.4, ws=(0.42, 0.84), ws_phi=52, blue=None, lamp=(0.38, 0.47, 62, 82)),
}
def smooth(x): x = min(1.0, max(0.0, x)); return x * x * (3 - 2 * x)

def profile(kind, d, L_nose):
    """section at distance d from the nose tip: (centre z, half height, half width, superellipse n)"""
    k = KIND[kind]
    if d >= L_nose: return 0.5 * (H_ROOF + 0.32), 0.5 * (H_ROOF - 0.32), W_HALF, 2.55 if kind == "blunt" else 2.4
    u = max(1e-4, d / L_nose)
    wf = (1 - (1 - u) ** k["p"]) ** k["q"]
    top = k["tip"] + (H_ROOF - k["tip"]) * (1 - (1 - u) ** (1.9 if kind == "long" else 2.2)) ** (1.0 if kind == "long" else 0.85)
    bot = k["tip"] - (k["tip"] - 0.32) * (1 - (1 - u) ** 1.7) ** k["qb"] * (1.0 if kind == "long" else 0.9)
    n = k["n_nose"] + (2.5 - k["n_nose"]) * smooth(u)
    return 0.5 * (top + bot), max(0.03, 0.5 * (top - bot)), max(0.03, W_HALF * wf), n

def style_paint(m, Ln, blue_hex="#10285c"):
    """belt stripe, window band and windows as crisp shader masks on object coordinates (x = -distance from the nose tip, z = height over the rail)"""
    nt = m.node_tree; b = nt.nodes["Principled BSDF"]; tc = nt.nodes.new("ShaderNodeTexCoord"); sp = nt.nodes.new("ShaderNodeSeparateXYZ"); nt.links.new(tc.outputs["Object"], sp.inputs[0])
    def mr(val, a0, a1, o0=0.0, o1=1.0):
        n = nt.nodes.new("ShaderNodeMapRange"); n.interpolation_type = "SMOOTHSTEP"; n.inputs["From Min"].default_value = a0; n.inputs["From Max"].default_value = a1; n.inputs["To Min"].default_value = o0; n.inputs["To Max"].default_value = o1
        nt.links.new(val, n.inputs["Value"]); return n.outputs[0]
    def mth(op, a, bb=None, c=None):
        n = nt.nodes.new("ShaderNodeMath"); n.operation = op
        for i, v in enumerate((a, bb, c)):
            if v is None: continue
            if isinstance(v, (int, float)): n.inputs[i].default_value = v
            else: nt.links.new(v, n.inputs[i])
        return n.outputs[0]
    z, x, y = sp.outputs["Z"], sp.outputs["X"], sp.outputs["Y"]
    belt = mth("MULTIPLY", mr(z, 1.12, 1.17), mr(z, 1.44, 1.39))
    band = mth("MULTIPLY", mth("MULTIPLY", mr(z, 1.92, 1.97), mr(z, 2.61, 2.56)), mr(mth("ABSOLUTE", y), 0.9, 1.1))
    cx = mth("SUBTRACT", mth("MULTIPLY", x, -1.0), Ln); body = mr(cx, 0.0, 1.0)
    c = mth("MODULO", mth("ADD", cx, 1000.0), CAR)                       # position inside the car
    ph = mth("MODULO", mth("SUBTRACT", c, 3.0), 1.8)                       # window pitch 1.8 m, glass 1.15 m
    win = mth("MULTIPLY", mth("MULTIPLY", mr(ph, 1.15, 1.07, 1.0, 0.0) if False else mr(ph, 1.20, 1.10), mth("MULTIPLY", mr(c, 2.9, 3.0), mr(c, CAR - 2.9, CAR - 3.0))), mth("MULTIPLY", band, body))
    bandb = mth("MULTIPLY", band, body)
    def mixc(col_a, col_b, fac):
        n = nt.nodes.new("ShaderNodeMix"); n.data_type = "RGBA"; nt.links.new(fac, n.inputs[0]); n.inputs[6].default_value = col_a if isinstance(col_a, tuple) else (0, 0, 0, 1)
        if not isinstance(col_a, tuple): nt.links.new(col_a, n.inputs[6])
        n.inputs[7].default_value = col_b; return n.outputs[2]
    base = b.inputs["Base Color"]; src = base.links[0].from_socket if base.links else None
    c0 = src if src else tuple(base.default_value)
    c1 = mixc(c0, lin(blue_hex), belt); c2 = mixc(c1, lin(blue_hex), bandb); c3 = mixc(c2, lin("#05080c"), win)
    nt.links.new(c3, base)
    rr = nt.nodes.new("ShaderNodeMix"); rr.data_type = "FLOAT"; nt.links.new(win, rr.inputs[0]); rr.inputs[2].default_value = 0.3; rr.inputs[3].default_value = 0.04
    if b.inputs["Roughness"].links: pass
    nt.links.new(rr.outputs[0], b.inputs["Roughness"])

def paint_mats(tag, glow=0.0, Ln=15.0):
    white = mat("kpaint", "#d8dce1", 0.26, 0.2, coat=0.6, coat_rough=0.03, grime=0.22, tag=tag); style_paint(white, Ln)   # silver-white pearl, as in the photos
    blue = mat("kblue", "#10285c", 0.25, 0.0, coat=1.0, coat_rough=0.04, tag=tag)
    glass = mat("kglass", "#0b1118", 0.05, 0.0, glass=True, tag=tag)
    skirt = mat("kskirt", "#6d7378", 0.55, 0.3, grime=0.5, tag=tag)
    roof = mat("kroof", "#8a8f94", 0.6, 0.0, grime=0.6, tag=tag)
    joint = mat("kjoint", "#25282b", 0.8, 0.0, tag=tag)
    lamp = mat("klamp", "#fff6dc", 0.1, 0.0, emit="#fff1c8", estr=glow, tag=tag)
    lav = mat("klav", "#5d78cc", 0.32, 0.1, coat=0.3, coat_rough=0.05, tag=tag)                      # the periwinkle nose panel of the 500 Series
    return [white, blue, glass, skirt, roof, joint, lamp, lav]

def shinkansen(kind="long", ncars=6, tail=False, name="tr", glow=0.0, n_phi=72):
    k = KIND[kind]; Ln = k["Ln"]; mats = paint_mats(name, glow, Ln); body_len = ncars * CAR
    Ltot = Ln + body_len + (Ln if tail else 0.0)
    ds = [Ln * (i / 28) ** 1.8 for i in range(29)] + [Ln + i * 0.5 for i in range(int(body_len / 0.5) + 1)]
    joints = [Ln + i * CAR for i in range(1, ncars)]
    for jt in joints: ds += [jt - 0.35, jt + 0.35]
    if tail: ds += [Ln + body_len + Ln * (1 - (1 - i / 28) ** 1.8) for i in range(1, 29)]
    ds = sorted(set(round(x, 4) for x in ds if x <= Ltot + 1e-6))
    def prof(d): return profile(kind, Ltot - d, Ln) if tail and d > Ln + body_len else profile(kind, d, Ln)
    phis = [360.0 * j / n_phi for j in range(n_phi)]     # 0 = top, increasing towards +y (left side)
    rings = []
    for d in ds:
        zc, h, w, n = prof(d); e = 2.0 / n; ring = []
        for ph in phis:
            p = math.radians(ph); sy, cy = math.sin(p), math.cos(p)
            ring.append(V((-d, w * math.copysign(abs(sy) ** e, sy), zc + h * math.copysign(abs(cy) ** e, cy))))
        rings.append(ring)
    def car_pos(d):                      # position inside its car (0..CAR) or None on the noses
        if d < Ln or (tail and d > Ln + body_len): return None
        return (d - Ln) % CAR
    def in_win(d):
        c = car_pos(d)
        if c is None or 3.0 > c or c > CAR - 3.0: return False
        return ((c - 3.0) % 1.8) < 1.15
    def nose_rules(u, side, z):
        lp = k["lamp"]
        if lp[0] < u < lp[1] and lp[2] < side < lp[3]: return 6
        if k["ws"][0] < u < k["ws"][1] and side < k["ws_phi"] * (0.7 + 0.3 * (u - k["ws"][0]) / (k["ws"][1] - k["ws"][0])): return 2
        if k["blue"] and k["blue"][0] < u < k["blue"][1] and side < k["blue"][2]: return 7
        if z < 0.78: return 3
        return 0
    def mat_fn(i, j):
        d = 0.5 * (ds[i] + ds[i + 1]); ph = 0.5 * (phis[j] + (phis[j + 1] if j + 1 < n_phi else 360.0))
        side = min(ph, 360 - ph)                                        # degrees from the top (0..180)
        zc, h, w, nn = prof(d); c = math.cos(math.radians(side)); z = zc + h * math.copysign(abs(c) ** (2.0 / nn), c)
        if any(abs(d - jt) < 0.36 for jt in joints): return 5
        if d < Ln: return nose_rules(d / Ln, side, z)
        if tail and d > Ln + body_len: return nose_rules((Ltot - d) / Ln, side, z)
        if z < 0.78: return 3
        if side < 26: return 4                                           # roof gets grey
        return 0
    body = loft(name + "_body", rings, mats, mat_fn=mat_fn, crease=60.0, off=(0, 0, 0))
    root = bpy.data.objects.new(name, None); bpy.context.scene.collection.objects.link(root); body.parent = root
    # bogies + wheels under every car end
    wheel = mat("kwheel", "#9aa0a6", 0.35, 0.9, tag=name); bmw = bmesh.new()
    for ax in (-1.25, 1.25):
        for sy in (-1, 1):
            bmesh.ops.create_cone(bmw, cap_ends=True, segments=20, radius1=0.43, radius2=0.43, depth=0.16, matrix=Matrix.Translation((ax, sy * 0.72, 0.43)) @ Matrix.Rotation(math.pi / 2, 4, "X"))
    for sy in (-1, 1): bmesh.ops.create_cube(bmw, size=1.0, matrix=Matrix.Translation((0, sy * 0.78, 0.62)) @ Matrix.Diagonal((3.0, 0.28, 0.3, 1)))
    bog = bpy.data.meshes.new(name + "_bog"); bmw.to_mesh(bog); bmw.free(); bog.materials.append(wheel)
    for poly in bog.polygons: poly.use_smooth = True
    for c in range(ncars + (2 if tail else 1)):
        for off in (3.2, CAR - 3.2):
            d = Ln + (c - 1) * CAR + off
            if d < Ln * 0.7 or d > Ltot - (Ln * 0.7 if tail else 1.0): continue
            o = bpy.data.objects.new(f"{name}_bog", bog); bpy.context.scene.collection.objects.link(o); o.location = (-d, 0, 0); o.parent = root
    # pantographs (500 Series: low wing-profile single arm) on two cars
    pg = mat("kpan", "#2e3236", 0.45, 0.8, tag=name); strip = mat("kstrip", "#c8c8c8", 0.3, 1.0, tag=name); ins = mat("kins", "#d9d2c0", 0.4, tag=name)
    for c in ([2, 5] if ncars >= 6 else [min(1, ncars)] if ncars else []):
        dx = -(Ln + c * CAR + CAR * 0.5); z0 = H_ROOF - 0.05
        for sy in (-1, 1): box(f"{name}_ins", (dx, sy * 0.55, z0 + 0.1), (0.5, 0.12, 0.2), ins).parent = root
        tube(f"{name}_arm1", (dx - 0.4, 0, z0 + 0.2), (dx + 1.1, 0, z0 + 1.15), 0.05, pg, n=8).parent = root
        tube(f"{name}_arm2", (dx + 1.1, 0, z0 + 1.15), (dx - 0.1, 0, z0 + 1.34), 0.045, pg, n=8).parent = root
        box(f"{name}_strip", (dx - 0.1, 0, z0 + 1.36), (0.28, 1.5, 0.05), strip, bevel=0.01).parent = root
    root["length"] = Ltot; root["Ln"] = Ln; return root

def place(root, x, y=0.0, z=0.0, yaw=0.0):
    root.location = (x, y, z); root.rotation_euler = (0, 0, yaw)
