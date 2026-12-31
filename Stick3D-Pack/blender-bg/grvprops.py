# Props of the gravel-vs-concrete Short: wheelbarrow (tips granite), concrete mixer truck, yellow tamping machine, ballasted plate-girder bridge + river,
# cab interiors, the see-through track section (stone bed with water drops and glowing force lines), sparks. Metres, +x forward, rail top z = 0.
import os, sys, math, random
import numpy as np
import bpy, bmesh
from mathutils import Vector, Matrix
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import jet as J, grvworld as GW, kfworld as KW, tuntrain as TT
from jet import mat, box, tube, revolve, loft, V, lin

class Rig:
    """an empty plus python attributes (bpy objects accept none): transform fields go to the object, everything else stays on the rig"""
    _F = ("location", "rotation_euler", "scale", "hide_render", "matrix_world", "parent", "matrix_parent_inverse")
    def __init__(self, o): object.__setattr__(self, "o", o)
    def __getattr__(self, k): return getattr(object.__getattribute__(self, "o"), k)
    def __setattr__(self, k, v):
        if k in Rig._F: setattr(self.o, k, v)
        else: object.__setattr__(self, k, v)
def root(name): r = bpy.data.objects.new(name, None); bpy.context.scene.collection.objects.link(r); return Rig(r)
def _ob(x): return x.o if isinstance(x, Rig) else x
def kid(r, o): _ob(o).parent = _ob(r); _ob(o).matrix_parent_inverse = Matrix.Identity(4); return o
def B(r, name, c, s, m, rot=(0, 0, 0), bevel=0.0): return kid(r, box(name, c, s, m, rot, bevel))
def T(r, name, a, b, rad, m, n=12): return kid(r, tube(name, a, b, rad, m, n=n))
RUBBER = lambda: mat("rubber", "#151618", 0.75)
STEEL = lambda: mat("pst", "#8d9096", 0.32, 0.85, grime=0.2)
DARK = lambda: mat("pdark", "#1d1e21", 0.55, 0.4, grime=0.3)

# ---------------------------------------------------------------- wheelbarrow with a heap of granite
def wheelbarrow(name="barrow", n_stones=70, seed=5, tray="#2f56a8"):
    """root at the wheel's ground contact, front toward +x. r.tilt = pivot empty at the axle (rotate about y, + = nose down); r.load = stones riding in the tray"""
    r = root(name); r.tilt = kid(r, root(name + "_tilt")); r.tilt.location = (0, 0, 0.2)
    wm = RUBBER(); st = STEEL(); paint = mat("barrowtray" + tray, tray, 0.42, 0.2, coat=0.3, grime=0.35)
    T(r, "tyre", (0, -0.035, 0.2), (0, 0.035, 0.2), 0.2, wm, n=24); T(r, "hub", (0, -0.05, 0.2), (0, 0.05, 0.2), 0.07, st, n=10)
    for sy in (-1, 1): T(r, "fork", (0, sy * 0.06, 0.2), (-0.42, sy * 0.25, 0.46), 0.018, st, n=8)
    rings = [[V((x, y, 0.0)) for (x, y) in [(-0.62, -0.30), (0.28, -0.26), (0.28, 0.26), (-0.62, 0.30)]], [V((x, y, 0.30)) for (x, y) in [(-0.78, -0.40), (0.55, -0.36), (0.55, 0.36), (-0.78, 0.40)]]]
    tr = loft("tray", rings, [paint], closed=True, caps=(True, False), crease=40.0, off=(0, 0, 0)); kid(r.tilt, tr); tr.location = (0.0, 0.0, 0.04)
    for sy in (-1, 1):
        T(r.tilt, "handle", (-0.55, sy * 0.30, 0.28), (-1.55, sy * 0.30, 0.46), 0.022, st, n=8); T(r.tilt, "grip", (-1.2, sy * 0.30, 0.40), (-1.55, sy * 0.30, 0.46), 0.032, RUBBER(), n=8)
        T(r.tilt, "leg", (-0.62, sy * 0.30, 0.26), (-0.78, sy * 0.30, -0.2), 0.018, st, n=8)
    T(r.tilt, "foot", (-0.78, -0.30, -0.2), (-0.78, 0.30, -0.2), 0.018, st, n=8)
    return r
def load_stones(parent, meshes, n, seed=5, region=((-0.6, 0.45), (-0.25, 0.25), (0.08, 0.42))):
    rnd = random.Random(seed); out = []
    for i in range(n):
        o = bpy.data.objects.new("bs", rnd.choice(meshes)); bpy.context.scene.collection.objects.link(o); s = rnd.uniform(0.028, 0.052); o.scale = (s * rnd.uniform(1, 1.3), s, s * rnd.uniform(0.7, 1.0))
        z = rnd.uniform(*region[2]); k = (z - region[2][0]) / (region[2][1] - region[2][0]); sh = 1.0 - 0.45 * k          # heap: narrower toward the top
        o["p0"] = (rnd.uniform(*region[0]) * sh, rnd.uniform(*region[1]) * sh, z); o["rz"] = rnd.uniform(0, 6.28); out.append(o)
    return out

# ---------------------------------------------------------------- concrete mixer truck (cab-over, drum tilted up toward the rear, spiral blades)
def mixer_truck(name="mixer"):
    """origin on the ground under the middle, front toward +x. r.drum = spin empty (rotate about x); r.cab_win = (x, y, z) centre of the near (-y) side window"""
    r = root(name); cab = mat("mixcab", "#e2a416", 0.35, 0.1, coat=0.6, grime=0.35); white = mat("mixdrum", "#d4d5cf", 0.42, 0.1, coat=0.3, grime=0.45); orange = mat("mixblade", "#e0561c", 0.4, 0.1, coat=0.3)
    gl = mat("mixglass", "#070a0e", 0.05, glass=True); dk = DARK(); st = STEEL(); wm = RUBBER()
    B(r, "chassis", (-0.2, 0, 1.0), (7.8, 1.05, 0.32), dk, bevel=0.03); B(r, "subframe", (-1.4, 0, 1.3), (4.4, 1.6, 0.3), dk, bevel=0.03)
    for x, d in ((2.7, 1), (-1.5, 2), (-2.9, 2)):
        for sy in (-1, 1):
            T(r, "tyre", (x, sy * 1.18, 0.52), (x, sy * 0.88, 0.52), 0.52, wm, n=26); T(r, "rim", (x, sy * 1.19, 0.52), (x, sy * 1.14, 0.52), 0.3, st, n=14)
            B(r, "guard", (x, sy * 1.0, 1.12), (1.3, 0.3, 0.07), dk, bevel=0.02)
        T(r, "axle", (x, -0.95, 0.52), (x, 0.95, 0.52), 0.07, st)
    B(r, "cabbody", (3.15, 0, 2.2), (2.1, 2.45, 2.1), cab, bevel=0.1); B(r, "cabroof", (3.05, 0, 3.4), (1.9, 2.3, 0.3), cab, bevel=0.08)
    B(r, "ws", (4.21, 0, 2.55), (0.04, 2.1, 0.95), dk, bevel=0.01); B(r, "wsg", (4.235, 0, 2.55), (0.03, 2.0, 0.85), gl)
    for sy in (-1, 1):
        B(r, "sw", (3.55, sy * 1.235, 2.62), (1.15, 0.04, 0.82), dk, bevel=0.01); B(r, "swg", (3.55, sy * 1.25, 2.62), (1.05, 0.03, 0.72), gl)
        B(r, "door", (3.0, sy * 1.235, 2.0), (0.02, 0.02, 1.7), dk); B(r, "step", (3.2, sy * 1.3, 1.2), (0.5, 0.2, 0.07), st); B(r, "mirror", (4.05, sy * 1.4, 2.9), (0.06, 0.1, 0.4), dk)
        lm = mat("mixlamp", "#fff2d0", 0.2, emit="#fff0cc", estr=6.0); B(r, "lamp", (4.2, sy * 0.85, 1.45), (0.04, 0.28, 0.2), lm)
    B(r, "bumper", (4.3, 0, 1.1), (0.3, 2.4, 0.34), dk, bevel=0.04); B(r, "grill", (4.22, 0, 1.75), (0.03, 1.5, 0.5), dk)
    r.cab_win = (3.55, -1.27, 2.55)
    # drum
    tilt = kid(r, root("drumtilt")); tilt.location = (-1.05, 0, 2.55); tilt.rotation_euler = (0, math.radians(13), 0); r.drum = kid(tilt, root("drumspin"))
    prof = [(-2.55, 0.5), (-2.2, 0.66), (-1.6, 0.98), (-0.8, 1.2), (0.0, 1.25), (0.9, 1.22), (1.6, 1.0), (2.0, 0.62), (2.15, 0.22), (2.18, 0.0)]
    d = revolve("drum", prof, white, n=40, axis="x", c=(0, 0, 0), mats=[white], close=False); kid(r.drum, d)
    xs = np.array([p[0] for p in prof]); rs = np.array([p[1] for p in prof])
    for ph in (0.0, math.pi):
        pts = []
        for s in np.linspace(0, 1, 40):
            x = -2.2 + s * 3.9; rad = float(np.interp(x, xs, rs)) + 0.025; a = ph + 2 * math.pi * 1.8 * s; pts.append(V((x, rad * math.cos(a), rad * math.sin(a))))
        for a, b in zip(pts, pts[1:]): T(r.drum, "blade", a, b, 0.05, orange, n=6)
    for x in (-1.9, 0.2, 1.4): T(r.drum, "ring", (x, 0, 0), (x + 0.02, 0, 0), float(np.interp(x, xs, rs)) + 0.05, st, n=40).hide_render = True   # (placeholder rings hidden: keeps the drum smooth)
    ch = B(r, "chute", (-3.85, 0, 2.0), (1.4, 0.6, 0.08), st, rot=(0, math.radians(-28), 0), bevel=0.02); B(r, "hopper", (-3.55, 0, 3.1), (0.8, 0.9, 0.55), st, rot=(0, math.radians(12), 0), bevel=0.04)
    for sy in (-1, 1): T(r, "rail", (-3.9, sy * 0.95, 1.0), (-3.9, sy * 0.95, 3.0), 0.03, st, n=6)
    for k in range(7): T(r, "rung", (-3.9, -0.95, 1.2 + k * 0.28), (-3.9, 0.95, 1.2 + k * 0.28), 0.02, st, n=6)
    for sy in (-1, 1): B(r, "tank", (0.9, sy * 1.2, 1.45), (1.5, 0.28, 0.3), st, bevel=0.06)
    return r

# ---------------------------------------------------------------- yellow tamping machine (photo 6): body on two bogies, cabs, tines that dive into the ballast beside each rail
def tamper(name="tamper"):
    v = TT._mk(name); yel = mat("tampyel", "#e8b21a", 0.38, 0.1, coat=0.5, grime=0.45); dk = DARK(); st = STEEL(); gl = TT.glass(); tr = mat("wheelsteel", "#4a4c50", 0.35, 0.9, grime=0.5); wh = mat("tampwhite", "#dfe0da", 0.5)
    TT.B(v, "frame", (0, 0, 1.1), (13.4, 2.6, 0.45), dk, bevel=0.05); TT.B(v, "body", (0.4, 0, 2.15), (11.2, 2.75, 1.7), yel, bevel=0.12); TT.B(v, "roof", (0.4, 0, 3.15), (10.6, 2.6, 0.3), wh, bevel=0.08)
    for sx in (-1, 1):
        TT.B(v, "cab", (sx * 5.6, 0, 2.55), (2.2, 2.7, 2.3), yel, bevel=0.1); TT.B(v, "cabroof", (sx * 5.6, 0, 3.8), (2.1, 2.6, 0.2), wh, bevel=0.06)
        TT.B(v, "wsf", (sx * 6.72, 0, 2.95), (0.04, 2.4, 1.1), dk, bevel=0.02); TT.B(v, "wsg", (sx * 6.74, 0, 2.95), (0.03, 2.3, 1.0), gl)
        for sy in (-1, 1): TT.B(v, "swf", (sx * 5.6, sy * 1.37, 2.95), (1.3, 0.04, 0.9), dk); TT.B(v, "swg", (sx * 5.6, sy * 1.385, 2.95), (1.2, 0.03, 0.8), gl)
        lm = mat("tamplamp", "#fff2d0", 0.2, emit="#fff0cc", estr=0.0)
        for sy in (-1, 1): TT.T(v, "lamp", V((sx * 6.74, sy * 0.9, 1.9)), V((sx * 6.78, sy * 0.9, 1.9)), 0.14, lm, n=18); v.lamps[(sx, sy)] = v.parts[-1]
        TT.B(v, "beacon", (sx * 5.0, 0.7, 4.05), (0.3, 0.3, 0.22), mat("beacon", "#ff9a1f", 0.3, emit="#ff8a10", estr=3.0))
    for x in (-4.6, 4.6): TT.bogie(v, x, dk, st, tr)
    v.tines = []
    for sy in (-1, 1):                              # tamping units: two tines either side of each rail, blades at the bottom
        for sx in (-0.34, 0.34):
            for sd in (-1, 1):
                yy = sy * 0.72 + sd * 0.22; top = V((sx, yy, 1.4)); bot = V((sx, yy, -0.1))
                t = TT.T(v, "tine", top, bot, 0.03, st, n=8); b = TT.B(v, "blade", (sx, yy, -0.2), (0.14, 0.04, 0.3), st, bevel=0.01); v.tines += [t, b]
    for sy in (-1, 1): TT.B(v, "tunit", (0, sy * 0.72, 1.55), (1.2, 0.8, 0.4), dk, bevel=0.04)
    return v

# ---------------------------------------------------------------- bridge over a river (ballasted plate-girder deck; the hero line crosses)
def bridge(xa, xb, y=None, z_river=-10.5):
    y = GW.YH if y is None else y; st = mat("bridgest", "#4d5258", 0.45, 0.8, grime=0.5); conc = GW.conc("#9a9c9f", 2.0)
    L = xb - xa; xm = (xa + xb) / 2
    for sy in (-1, 1):
        box("girder", (xm, y + sy * 2.2, -1.0), (L, 0.14, 3.0), st, bevel=0.02); box("fl1", (xm, y + sy * 2.2, 0.55), (L, 0.5, 0.1), st, bevel=0.02); box("fl2", (xm, y + sy * 2.2, -2.45), (L, 0.5, 0.1), st, bevel=0.02)
        for x in np.arange(xa + 2, xb, 4.0): box("stiff", (x, y + sy * 2.12, -1.0), (0.12, 0.1, 2.9), st)
    box("deck", (xm, y, -0.82), (L, 4.3, 0.16), st, bevel=0.02)
    for x in (xa + L * 0.3333, xa + L * 0.6667):
        box("pier", (x, y, (z_river - 3.0) / 2 - 0.5 - 0.1), (2.2, 3.4, -z_river + 2.6 - 0.5 - 0.0), conc, bevel=0.05); box("pcap", (x, y, -2.75), (2.6, 4.2, 0.4), conc, bevel=0.04)
    for x in (xa, xb): box("abut", (x, y, -3.0), (2.0, 5.2, 5.6), conc, bevel=0.05)
def river(x0, x1, z=-10.5, width=160.0, sun=None):
    m = bpy.data.materials.new("river"); m.use_nodes = True; nt = m.node_tree; b = nt.nodes["Principled BSDF"]; b.inputs["Base Color"].default_value = lin("#243a40"); b.inputs["Roughness"].default_value = 0.06; b.inputs["Metallic"].default_value = 0.0
    b.inputs["Specular IOR Level"].default_value = 0.9; b.inputs["IOR"].default_value = 1.33
    tc = nt.nodes.new("ShaderNodeTexCoord"); nz = nt.nodes.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 0.6; nz.inputs["Detail"].default_value = 6; bm = nt.nodes.new("ShaderNodeBump"); bm.inputs["Strength"].default_value = 0.08
    mp = nt.nodes.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (1.0, 0.18, 1.0); nt.links.new(tc.outputs["Object"], mp.inputs[0]); nt.links.new(mp.outputs[0], nz.inputs["Vector"]); nt.links.new(nz.outputs["Fac"], bm.inputs["Height"]); nt.links.new(bm.outputs[0], b.inputs["Normal"])
    me = bpy.data.meshes.new("river"); me.from_pydata([(x0, -width, z), (x1, -width, z), (x1, width, z), (x0, width, z)], [], [(0, 1, 2, 3)]); me.materials.append(m)
    o = bpy.data.objects.new("river", me); bpy.context.scene.collection.objects.link(o); return o

# ---------------------------------------------------------------- see-through section of a track: stone bed that can shift / lock, water drops, glowing force lines
class StoneBed:
    """jittered-grid stones filling a block: x0..x1, y0..y1 (depth into the picture), z0..z1; instanced by geometry nodes; set(t) updates positions/rotations in place"""
    def __init__(self, meshes, box_, step=0.075, seed=3, size=(0.034, 0.05), holes=None):
        rnd = random.Random(seed); (x0, x1), (y0, y1), (z0, z1) = box_; pts = []
        for x in np.arange(x0, x1, step):
            for y in np.arange(y0, y1, step):
                for z in np.arange(z0, z1, step * 0.9):
                    p = (x + rnd.uniform(-0.3, 0.3) * step, y + rnd.uniform(-0.3, 0.3) * step, z + rnd.uniform(-0.3, 0.3) * step)
                    if holes and holes(*p): continue
                    s = rnd.uniform(*size); pts.append((*p, rnd.uniform(-0.6, 0.6), rnd.uniform(-0.6, 0.6), rnd.uniform(0, 6.28), s * rnd.uniform(0.9, 1.25), s * rnd.uniform(0.85, 1.15), s * rnd.uniform(0.7, 1.0), rnd.randrange(len(meshes))))
        a = np.array(pts, np.float32); self.base = a; self.meshes = meshes; self.objs = []
        self.rnd = np.random.default_rng(seed); self.jit = self.rnd.normal(0, 1, (len(a), 6)).astype(np.float32)
        spots = [[] for _ in meshes]
        for row in a: spots[int(row[9])].append(row[:9])
        self.index = [np.where(a[:, 9] == k)[0] for k in range(len(meshes))]
        GW.carriers(meshes, spots, "bed"); self.objs = [bpy.data.objects[f"bedfield{k}"] for k in range(len(meshes)) if len(spots[k])]; self.keys = [k for k in range(len(meshes)) if len(spots[k])]
    def set(self, dpos=None, drot=None):
        """dpos (N,3) offsets in m, drot (N,3) added rotations"""
        a = self.base
        for o, k in zip(self.objs, self.keys):
            idx = self.index[k]; me = o.data; co = a[idx, :3].copy(); rot = a[idx, 3:6].copy()
            if dpos is not None: co += dpos[idx]
            if drot is not None: rot += drot[idx]
            me.vertices.foreach_set("co", co.ravel()); me.attributes["rot"].data.foreach_set("vector", rot.ravel()); me.update()

def glow_lines(paths, color="#ffb02e", strength=6.0, r=0.007):
    """emissive thin tubes (list of point lists); returns (root, material) -- animate material emission strength"""
    m = mat("force" + color, color, 0.3, emit=color, estr=strength); rt = root("force")
    for pts in paths:
        for a, b in zip(pts, pts[1:]): T(rt, "fl", a, b, r, m, n=6)
    return rt, m

class Sparks:
    """a pool of tiny hot streaks; show([(pos, dir, length, alpha), ...])"""
    def __init__(self, n=120, color="#ffb347", strength=30.0):
        self.m = mat("spark" + color, color, 0.3, emit=color, estr=strength); self.objs = []
        for i in range(n):
            me = bpy.data.meshes.new("sp"); me.from_pydata([(-0.5, 0, 0), (0.5, 0, 0), (0.0, 0.3, 0.0)], [], [(0, 1, 2)])  # tiny pointed streak, stretched along local x
            me.materials.append(self.m); o = bpy.data.objects.new("sp", me); bpy.context.scene.collection.objects.link(o); o.hide_render = True; o.visible_shadow = False; self.objs.append(o)
    def show(self, parts):
        for o, p in zip(self.objs, parts):
            pos, d, ln, al = p
            if al <= 0.01: o.hide_render = True; continue
            o.hide_render = False; o.location = pos; o.scale = (ln, ln * 0.3, ln * 0.3); dv = Vector(d); o.rotation_euler = dv.to_track_quat("X", "Y" if abs(dv.normalized().z) > 0.9 else "Z").to_euler()
        for o in self.objs[len(parts):]: o.hide_render = True

# ---------------------------------------------------------------- cab interior: a box room with console, windows, dials, brake lever (+ optional radio)
def cab_room(body="#1d4a36", name="cab", lamp_hex="#ffcf8a", lever=True):
    """a tall box room seen from the front (camera at the windscreen looking back at the driver, who stands at the origin behind the console, facing -y): console with a rack of switches
    and lamps in front, a big night window in the back wall, side windows, ceiling lamp. z from -0.3 to 3.3"""
    r = root(name); pl = mat("cabpl" + body, "#2b2f36", 0.5); pn = mat("cabpn", "#343b45", 0.4); wall = mat("cabwall" + body, body, 0.45, 0.1, coat=0.3, grime=0.3); dk = DARK(); st = STEEL()
    nite = mat("cabnight", "#0a0f16", 0.05, glass=True, emit="#2a3d55", estr=0.7)
    B(r, "floor", (0, 0.2, -0.35), (2.6, 2.8, 0.1), mat("cabfloor", "#25272b", 0.7)); B(r, "back", (0, 1.45, 1.5), (2.6, 0.1, 3.6), wall, bevel=0.02)
    for sx in (-1, 1): B(r, "side", (sx * 1.3, 0.2, 1.5), (0.1, 2.8, 3.6), wall, bevel=0.02); B(r, "swin", (sx * 1.24, 0.35, 1.9), (0.03, 1.4, 1.0), nite)
    B(r, "bwf", (0.0, 1.39, 2.0), (1.7, 0.03, 1.3), dk); B(r, "bwin", (0.0, 1.375, 2.0), (1.6, 0.03, 1.2), nite)
    B(r, "roof", (0, 0.2, 3.3), (2.6, 2.8, 0.1), wall); B(r, "lampfix", (0, 0.2, 3.22), (0.5, 0.3, 0.08), mat("lampfix", "#fff0cc", 0.3, emit="#ffe9b8", estr=6.0))
    B(r, "console", (0, -0.55, 0.45), (2.2, 0.8, 1.5), pl, bevel=0.04); B(r, "deck", (0, -0.62, 1.2), (2.2, 0.9, 0.1), pn, bevel=0.03)
    rk = mat("rackbtn", "#161a20", 0.5)
    for row in range(4):
        for c in range(9):
            x = -0.95 + 0.2375 * c; z = -0.1 + 0.3 * row; B(r, "btn", (x, -0.96, z + 0.12), (0.17, 0.03, 0.11), rk, bevel=0.008)
            if (row * 3 + c) % 2 == 0: B(r, "led", (x, -0.985, z + 0.12), (0.035, 0.02, 0.035), mat("led%d" % ((row + c) % 3), "#101010", 0.3, emit=("#ffb43a", "#7dffb0", "#ff4a3a")[(row + c) % 3], estr=6.0))
    for i, x in enumerate((-0.7, -0.35, 0.0, 0.35, 0.7)):
        rr = 0.12 if i in (1, 3) else 0.09; face = mat("dialglow%d" % (i % 2), "#0e1a14", 0.3, emit="#7dffb0" if i % 2 else "#ffb43a", estr=3.5)
        T(r, "dial", (x, -0.62, 1.255), (x, -0.62, 1.265), rr, face, n=24)
    if lever:
        r.lever = kid(r, root(name + "_lever")); r.lever.location = (-0.3, -0.5, 1.26); T(r.lever, "lev", (0, 0, 0), (0, 0, 0.3), 0.022, st, n=8); T(r.lever, "knob", (0, 0, 0.3), (0, 0, 0.39), 0.045, mat("knobred", "#c43b2e", 0.35), n=10)
    return r
