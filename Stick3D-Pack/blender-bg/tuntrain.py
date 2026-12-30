# Classic electric loco (small cab windows, round headlights, pantograph, buffers) + passenger coaches for the tunnel-signals Short, after the red mainline electric in
# Arghya's reference photo (shape only: no logos). Metres, +x = forward, +y left, rail top z = 0, origin under the middle. One root empty per vehicle.
import os, sys, math
import bpy
from mathutils import Vector, Matrix
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import jetscene as JS, jet as J
from jet import mat, box, tube, loft, V
CREAM = "#e9dcb5"
class Veh: pass
def _mk(name):
    v = Veh(); v.root = bpy.data.objects.new(name, None); bpy.context.scene.collection.objects.link(v.root); v.wheels = []; v.lamps = {}; v.parts = []; return v
def add(v, o): o.parent = v.root; o.matrix_parent_inverse = Matrix.Identity(4); v.parts.append(o); return o
def B(v, name, c, s, m, rot=(0, 0, 0), bevel=0.0): return add(v, box(name, c, s, m, rot, bevel))
def T(v, name, a, b, r, m, n=14): return add(v, tube(name, a, b, r, m, n=n))
def glass(): return mat("trainglass", "#06090d", 0.05, 0.0, coat=1.0, coat_rough=0.01, glass=True)
def bogie(v, x, dark, steel, tread):
    for ax in (-1.4, 1.4):
        xx = x + ax; T(v, "axle", V((xx, -0.78, 0.625)), V((xx, 0.78, 0.625)), 0.07, steel)
        for sy in (-1, 1):
            w = T(v, "wheel", V((xx, sy * 0.72, 0.625)), V((xx, sy * 0.80, 0.625)), 0.625, tread, n=28); v.wheels.append((w, xx))
            T(v, "hub", V((xx, sy * 0.80, 0.625)), V((xx, sy * 0.84, 0.625)), 0.2, steel, n=14)
    for sy in (-1, 1):
        B(v, "bframe", (x, sy * 1.0, 0.72), (3.9, 0.14, 0.30), dark, bevel=0.03); B(v, "bbox", (x, sy * 1.0, 0.68), (0.5, 0.14, 0.5), dark, bevel=0.03)
        for ax in (-1.4, 1.4): B(v, "axlebox", (x + ax, sy * 0.93, 0.66), (0.3, 0.2, 0.32), steel, bevel=0.03)
    B(v, "bsole", (x, 0, 0.80), (1.2, 1.8, 0.25), dark, bevel=0.04)
def buffers(v, x, sgn, steel, dark):
    B(v, "buffbeam", (sgn * (x + 0.1), 0, 0.95), (0.28, 2.95, 0.42), dark, bevel=0.04)
    for sy in (-1, 1):
        T(v, "buffer", V((sgn * (x + 0.2), sy * 0.9, 1.0)), V((sgn * (x + 0.62), sy * 0.9, 1.0)), 0.09, steel, n=10); T(v, "bufplate", V((sgn * (x + 0.60), sy * 0.9, 1.0)), V((sgn * (x + 0.66), sy * 0.9, 1.0)), 0.17, steel, n=18)
    T(v, "hook", V((sgn * (x + 0.2), 0, 0.88)), V((sgn * (x + 0.6), 0, 0.88)), 0.05, steel, n=8)
def panto(v, x, dark, steel, raised=True):
    ins = mat("insul", "#c9a45a", 0.35, 0.0, coat=0.3)
    for sx in (-0.9, 0.9):
        for sy in (-0.5, 0.5): T(v, "ins", V((x + sx, sy, 3.7)), V((x + sx, sy, 4.05)), 0.07, ins, n=8)
    for sy in (-0.5, 0.5):
        B(v, "pbase", (x, sy, 4.07), (2.1, 0.06, 0.06), dark)
        if raised:
            T(v, "plow", V((x - 0.85, sy, 4.07)), V((x + 0.35, sy, 4.62)), 0.035, dark, n=6); T(v, "plow2", V((x + 0.85, sy, 4.07)), V((x + 0.35, sy, 4.62)), 0.03, dark, n=6)
            T(v, "pup", V((x + 0.35, sy, 4.62)), V((x - 0.05, sy, 5.04)), 0.03, dark, n=6)
    if raised:
        B(v, "pbar", (x - 0.05, 0, 5.04), (0.1, 1.9, 0.04), steel, bevel=0.01); B(v, "pbar2", (x - 0.12, 0, 5.04), (0.05, 2.0, 0.03), dark)
        for sy in (-1, 1): B(v, "phorn", (x - 0.05, sy * 0.95, 5.02), (0.1, 0.08, 0.1), steel, bevel=0.01)
    else:
        for sy in (-0.5, 0.5): T(v, "pfold", V((x - 0.85, sy, 4.1)), V((x + 0.55, sy, 4.25)), 0.03, dark, n=6)
        B(v, "pbar", (x + 0.55, 0, 4.27), (0.1, 1.9, 0.04), steel)
def hull(v, name, xe, W, z0, zs, zt, R, mats, n=8):
    """rounded vehicle body: flat sides up to zs, an elliptic roof arc up to zt, ends rounded in plan and roof (radius R) round a flat end face; mats = [side paint, roof]"""
    def ring(c):
        w = (W - R) + R * c; top = (zt - R) + R * c; H = top - zs; pts = [(-w, z0 + 0.1), (-w + 0.1, z0)]; pts += [(w - 0.1, z0), (w, z0 + 0.1), (w, zs)]
        for k in range(1, n): a = math.pi * k / n; pts.append((w * math.cos(a), zs + H * math.sin(a)))
        pts.append((-w, zs)); return [Vector((0, y, z)) for y, z in pts]
    ph = [0.0, 0.3, 0.6, 0.9, 1.15, 1.35, math.pi / 2]; ring_at = lambda x, c: [q + Vector((x, 0, 0)) for q in ring(c)]
    rings = [ring_at(-(xe - R + R * math.sin(f)), math.cos(f)) for f in reversed(ph)] + [ring_at(xe - R + R * math.sin(f), math.cos(f)) for f in ph]
    arc0 = 4; roof = lambda i, j: 1 if arc0 <= j <= arc0 + n - 1 else 0
    return add(v, loft(name, rings, mats, mat_fn=roof, crease=50.0))
def loco(color="#b3231d", tag="", lamp_front=True, raised=True, number="1042"):
    v = _mk("loco" + tag); K = tag
    paint = mat("paint" + color + K, color, 0.26, 0.0, coat=0.7, coat_rough=0.05, grime=0.35); cream = mat("cream", CREAM, 0.4, coat=0.3); dark = mat("trdark", "#1a1b1e", 0.55, 0.5, grime=0.3)
    steel = mat("trsteel", "#9a9da3", 0.3, 0.9, grime=0.15); roofm = mat("roofgrey", "#767a80", 0.55, 0.3, grime=0.5); gl = glass(); tread = mat("wheelsteel", "#4a4c50", 0.35, 0.9, grime=0.5)
    hull(v, "body", 7.0, 1.45, 1.03, 3.35, 3.98, 0.3, [paint, roofm])
    for x in (-3.2, 0.0, 3.2): B(v, "roofbox", (x, 0, 4.05), (1.6, 1.2, 0.16), dark, bevel=0.03)
    for sy in (-1, 1):                                                    # sides: cream stripe, machine room windows, grilles, cab windows
        yy = sy * 1.456
        B(v, "stripe", (0, yy, 1.42), (13.9, 0.012, 0.2), cream); B(v, "stripe2", (0, yy, 3.12), (13.9, 0.012, 0.06), cream)
        for x in (-4.4, -2.6, -0.8, 0.8, 2.6, 4.4): B(v, "mwf", (x, yy, 2.62), (0.58, 0.02, 0.5), dark); B(v, "mwg", (x, yy + sy * 0.006, 2.62), (0.5, 0.02, 0.42), gl)
        for x in (-3.5, 0.0, 3.5):
            B(v, "grill", (x, yy, 2.08), (2.0, 0.02, 0.62), dark)
            for k in range(6): B(v, "slat", (x, yy + sy * 0.012, 1.88 + k * 0.1), (1.9, 0.012, 0.035), roofm)
        for sx in (-1, 1): B(v, "cabwf", (sx * 6.0, yy, 2.66), (0.98, 0.02, 0.8), dark); B(v, "cabwg", (sx * 6.0, yy + sy * 0.006, 2.66), (0.88, 0.02, 0.7), gl)
        B(v, "handrail", (0, yy + sy * 0.05, 3.05), (0.01, 0.01, 0.01), steel)
    for sx in (-1, 1):                                                    # cab ends: two small sloped windscreens, round lamps
        x = sx * 7.0
        for sy in (-1, 1):
            B(v, "wsf", (x + sx * 0.004, sy * 0.58, 2.78), (0.05, 1.06, 0.78), dark, bevel=0.015); B(v, "wsg", (x + sx * 0.03, sy * 0.58, 2.78), (0.03, 0.94, 0.66), gl, bevel=0.01)
            T(v, "wiper", V((x + sx * 0.04, sy * 0.58, 2.5)), V((x + sx * 0.04, sy * 0.58 + 0.4, 2.85)), 0.012, dark, n=4)
        B(v, "headframe", (x + sx * 0.003, 0, 1.38), (0.04, 2.3, 0.3), dark); B(v, "numplate", (x + sx * 0.02, 0, 3.22), (0.03, 0.62, 0.2), mat("numplate", "#101012", 0.5)); buffers(v, 7.0, sx, steel, dark)
    for sx in (-1, 1):
        for sy in (-1, 1):
            m = mat("lampw" + K, "#fff6df", 0.2, emit="#fff1cf", estr=0.0) if sx > 0 else mat("lampr" + K, "#ff2a1c", 0.2, emit="#ff2a1c", estr=0.0)
            T(v, "lampring", V((sx * 7.0, sy * 0.95, 1.55)), V((sx * 7.06, sy * 0.95, 1.55)), 0.2, steel, n=24); l = T(v, "lamp", V((sx * 7.06, sy * 0.95, 1.55)), V((sx * 7.10, sy * 0.95, 1.55)), 0.15, m, n=24); v.lamps[(sx, sy)] = l
        m = mat("lampw" + K, "#fff6df", 0.2, emit="#fff1cf", estr=0.0) if sx > 0 else mat("lampr" + K, "#ff2a1c", 0.2, emit="#ff2a1c", estr=0.0)
        T(v, "toplamp", V((sx * 7.0, 0, 3.4)), V((sx * 7.08, 0, 3.4)), 0.13, m, n=20); v.lamps[(sx, 0)] = v.parts[-1]
    B(v, "frame", (0, 0, 0.88), (13.4, 2.5, 0.35), dark, bevel=0.05); B(v, "tank", (0, 0, 0.62), (4.0, 1.7, 0.36), dark, bevel=0.05)
    for x in (-4.6, 4.6): bogie(v, x, dark, steel, tread)
    panto(v, 2.4, dark, steel, raised); panto(v, -2.4, dark, steel, False)
    v.headmat = (bpy.data.materials["lampw" + K] if "lampw" + K in bpy.data.materials else None)
    return v
def coach(color="#2b4f9c", tag="", length=20.4):
    v = _mk("coach" + tag); K = tag; L = length / 2
    paint = mat("cpaint" + color + K, color, 0.32, 0.0, coat=0.5, coat_rough=0.07, grime=0.35); cream = mat("cream", CREAM, 0.4, coat=0.3); dark = mat("trdark", "#1a1b1e", 0.55, 0.5, grime=0.3)
    steel = mat("trsteel", "#9a9da3", 0.3, 0.9, grime=0.15); roofm = mat("roofgrey", "#767a80", 0.55, 0.3, grime=0.5); gl = glass(); tread = mat("wheelsteel", "#4a4c50", 0.35, 0.9, grime=0.5)
    warm = mat("cwin", "#ffd9a0", 0.6, emit="#ffc06a", estr=3.0)
    hull(v, "cbody", L, 1.41, 0.85, 3.25, 3.88, 0.2, [paint, roofm])
    for sy in (-1, 1):
        yy = sy * 1.416; B(v, "cstripe", (0, yy, 1.35), (length - 0.1, 0.012, 0.16), cream); B(v, "cstripe2", (0, yy, 3.08), (length - 0.1, 0.012, 0.06), cream)
        for k in range(10):
            x = -L + 2.6 + k * 1.72 if True else 0
            if abs(x) > L - 1.8: continue
            B(v, "cwf", (x, yy, 2.45), (1.1, 0.02, 0.9), dark); B(v, "cwi", (x, yy - sy * 0.012, 2.45), (1.0, 0.02, 0.8), warm); B(v, "cwg", (x, yy + sy * 0.006, 2.45), (1.0, 0.02, 0.8), gl)
        for sx in (-1, 1): B(v, "cdoor", (sx * (L - 1.0), yy, 2.1), (1.0, 0.02, 2.1), dark)
    for sx in (-1, 1):
        B(v, "gang", (sx * (L + 0.02), 0, 2.2), (0.12, 2.3, 2.5), dark, bevel=0.03); buffers(v, L, sx, steel, dark)
    B(v, "cframe", (0, 0, 0.9), (length - 1.0, 2.5, 0.3), dark, bevel=0.04)
    for x in (-L + 3.0, L - 3.0): bogie(v, x, dark, steel, tread)
    return v
def spin(v, dist):
    for w, xx in v.wheels: w.rotation_euler = (0, 0, 0)         # discs are round; spokes are not modelled, spin only matters for the hubs (kept symmetric)
def headlights(v, on=True, e=24.0):
    for (sx, sy), l in v.lamps.items():
        mm = l.data.materials[0]; b = mm.node_tree.nodes["Principled BSDF"]
        b.inputs["Emission Strength"].default_value = (e if sx > 0 else e * 0.25) if on else 0.0
def place(v, x, y, z, heading):
    """heading = rotation about z (rad) taking +x to the travel direction"""
    v.root.matrix_world = Matrix.Translation((x, y, z)) @ Matrix.Rotation(heading, 4, "Z")
