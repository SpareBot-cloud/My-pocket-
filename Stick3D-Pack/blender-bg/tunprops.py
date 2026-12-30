# Props of the night cutting (tunnel-signals Short): semaphore signals, signal cabin, floodlights, jersey barrier, radar speed board, concrete slab wall, crossover.
import os, sys, math, random
import numpy as np
import bpy, bmesh
from mathutils import Vector, Matrix
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import jetscene as JS, jet as J, kfworld as KW, tunworld as W
from jet import mat, box, tube, loft, finish, V
from kfworld import TGAUGE
from tunworld import BED
from PIL import Image, ImageDraw, ImageFont

def at(s, off, z=0.0):
    x, y, a = W.cl(s, off); return V((float(x), float(y), z)), float(a)
def put(o, s, off, z=0.0, turn=0.0):
    """root empty of a prop at (s, off) with its local +x along the line toward the portal... local -x = direction of travel away from the portal"""
    p, a = at(s, off, z); o.matrix_world = Matrix.Translation(p) @ Matrix.Rotation(-a + turn, 4, "Z"); return o
def root(name): r = bpy.data.objects.new(name, None); bpy.context.scene.collection.objects.link(r); return r
def kid(r, o): o.parent = r; o.matrix_parent_inverse = Matrix.Identity(4); return o

# ---------------------------------------------------------------- semaphore signal (red/white mast, round-ended arm, lantern)
class Sema: pass
def semaphore(s, off, name="sema", face=1.0):
    """mast at (s, off); the arm points across the line toward +y local (to the line), faces the oncoming train (local +x). state via set_sema(o, clear)"""
    o = Sema(); o.face = face; o.root = root(name); redm = mat("semared", "#c4231c", 0.4, coat=0.4); whitem = mat("semawhite", "#e8e8e4", 0.45, coat=0.2); dark = mat("semadark", "#1b1c1f", 0.5, 0.4)
    for k in range(7): kid(o.root, tube("mast", V((0, 0, 0.0 + k * 1.0)), V((0, 0, 1.0 + k * 1.0)), 0.085, redm if k % 2 == 0 else whitem, n=10))
    kid(o.root, box("foot", (0, 0, 0.12), (0.5, 0.5, 0.24), KW.concrete("#8d8a84", 1.5), bevel=0.03))
    o.piv = root(name + "_piv"); o.piv.parent = o.root; o.piv.location = (0.09, 0.0, 6.0)
    kid(o.piv, box("arm", (0, 1.0 * face, 0), (0.05, 2.0, 0.34), redm, bevel=0.01)); kid(o.piv, box("armband", (0.027, 1.0 * face, 0), (0.005, 1.4, 0.08), whitem)); kid(o.piv, tube("armend", V((0.02, 2.0 * face, 0)), V((0.04, 2.0 * face, 0)), 0.17, whitem, n=18))
    kid(o.piv, box("armtail", (0.0, -0.22 * face, 0), (0.05, 0.46, 0.09), dark, bevel=0.01)); kid(o.piv, tube("armcounter", V((0.0, -0.46 * face, 0)), V((0.06, -0.46 * face, 0)), 0.1, dark, n=10))
    kid(o.root, box("lantern", (0.19, 0, 5.05), (0.34, 0.34, 0.6), dark, bevel=0.03)); kid(o.root, tube("hood", V((0.33, 0, 5.28)), V((0.37, 0, 5.28)), 0.15, dark, n=14)); kid(o.root, tube("hoodg", V((0.33, 0, 4.86)), V((0.37, 0, 4.86)), 0.15, dark, n=14))
    o.red = mat("semalamp_r" + name, "#ff2a1c", 0.2, emit="#ff2a1c", estr=0.0); o.green = mat("semalamp_g" + name, "#2bff7a", 0.2, emit="#2bff7a", estr=0.0)
    kid(o.root, tube("lensr", V((0.37, 0, 5.28)), V((0.40, 0, 5.28)), 0.1, o.red, n=16)); kid(o.root, tube("lensg", V((0.37, 0, 4.86)), V((0.40, 0, 4.86)), 0.1, o.green, n=16))
    o.ld = bpy.data.lights.new(name + "_light", "POINT"); o.ld.energy = 0; o.ld.shadow_soft_size = 0.05; o.lo = root(name + "_lo"); o.lo.parent = o.root; o.lo.location = (0.7, 0, 5.1); o.lo.name = name + "_lo"
    lt = bpy.data.objects.new(name + "_lt", o.ld); bpy.context.scene.collection.objects.link(lt); lt.parent = o.root; lt.location = (0.7, 0, 5.1); o.lt = lt
    return o
def set_sema(o, clear):
    """clear = 0 (arm up, red lamp) .. 1 (arm 45 degrees down, green lamp); fractional values are a moving arm"""
    o.piv.rotation_euler = (math.radians(45) * clear * o.face, 0, 0)
    cl = clear > 0.5
    for lens, on, lit, dark in ((o.red, not cl, (1.0, 0.16, 0.11, 1), (0.07, 0.012, 0.01, 1)), (o.green, cl, (0.17, 1.0, 0.48, 1), (0.01, 0.05, 0.025, 1))):      # a lamp that is off is a dark lens, not a pale one
        b = lens.node_tree.nodes["Principled BSDF"]; b.inputs["Emission Strength"].default_value = 14.0 if on else 0.0; b.inputs["Base Color"].default_value = lit if on else dark
    o.ld.color = (0.2, 1.0, 0.45) if cl else (1.0, 0.15, 0.1); o.ld.energy = 25.0

# ---------------------------------------------------------------- signal cabin (outside)
def cabin(s, off, name="cabin", lit=True):
    r = root(name); brick = KW.concrete("#8e8a80", 2.0); roofm = mat("cabroof", "#34383d", 0.6, 0.2, grime=0.4); frame = mat("cabframe", "#7a1f1a", 0.45, coat=0.2); dark = mat("cabdark", "#17181a", 0.5)
    warm = mat("cabwin", "#ffd7a0", 0.5, emit="#ffc070", estr=5.0 if lit else 0.0); gl = mat("cabglass", "#0a0d10", 0.08, coat=1.0, glass=True)
    kid(r, box("walls", (0, 0, 1.5), (4.6, 3.2, 3.0), brick, bevel=0.03)); kid(r, box("base", (0, 0, 0.12), (4.8, 3.4, 0.24), KW.concrete("#6f6c66", 1.5)))
    for sx in (-1, 1): kid(r, box("rf", (0, sx * 0.85, 3.4), (5.0, 1.9, 0.12), roofm, rot=(math.radians(-sx * 20), 0, 0)))
    for k in range(3):
        for sy in (-1, 1):
            x = -1.4 + k * 1.4; kid(r, box("win_f", (x, sy * 1.612, 1.9), (0.95, 0.03, 1.1), frame)); kid(r, box("win_i", (x, sy * 1.614, 1.9), (0.8, 0.03, 0.95), warm)); kid(r, box("win_g", (x, sy * 1.62, 1.9), (0.8, 0.02, 0.95), gl))
    kid(r, box("door", (2.31, 0.0, 1.05), (0.03, 0.95, 2.1), frame)); kid(r, tube("pipe", V((-1.2, 1.0, 3.5)), V((-1.2, 1.0, 4.4)), 0.13, dark, n=10))
    for k in range(5): kid(r, box("step", (2.4 + k * 0.0, -0.0, 0.0), (0.001, 0.001, 0.001), dark))
    kid(r, box("steps", (2.7, 0, 0.18), (0.7, 1.4, 0.2), KW.concrete("#8d8a84", 1.5)))
    if lit:
        ld = bpy.data.lights.new(name + "_in", "POINT"); ld.energy = 600; ld.color = (1.0, 0.8, 0.55); ld.shadow_soft_size = 0.4; lo = bpy.data.objects.new(name + "_in", ld); bpy.context.scene.collection.objects.link(lo); lo.parent = r; lo.location = (2.6, 1.0, 1.5)
        l2 = bpy.data.lights.new(name + "_lamp", "SPOT"); l2.energy = 400; l2.spot_size = math.radians(110); l2.color = (1.0, 0.85, 0.6); l2.shadow_soft_size = 0.1; lq = bpy.data.objects.new(name + "_lamp", l2); bpy.context.scene.collection.objects.link(lq); lq.parent = r; lq.location = (2.5, 0, 2.7); lq.rotation_euler = (0, math.radians(60), 0)
    put(r, s, off); return r

# ---------------------------------------------------------------- floodlight on a tripod (area light aimed at a target point)
def floodlight(pos, target, energy=2500.0, name="flood", size=0.5, color=(1.0, 0.9, 0.76)):
    r = root(name); r.location = pos; steel = mat("tripod", "#53575c", 0.4, 0.8); body = mat("floodbody", "#2a2c2f", 0.5, 0.5); lens = mat("floodlens", "#fff0d0", 0.2, emit="#fff0d0", estr=5.0)
    for k in range(3):
        a = k * 2.094; kid(r, tube("leg", V((0, 0, 2.3)), V((math.cos(a) * 0.85, math.sin(a) * 0.85, 0.0)), 0.025, steel, n=6))
    kid(r, tube("mast", V((0, 0, 2.3)), V((0, 0, 3.0)), 0.035, steel, n=8)); head = root(name + "_head"); head.parent = r; head.location = (0, 0, 3.1)
    tgt = V(target); d = (tgt - V(pos) - V((0, 0, 3.1))); head.rotation_euler = (-d).to_track_quat("Z", "Y").to_euler() if False else d.to_track_quat("-Z", "Y").to_euler()
    kid(head, tube("hbody", V((0, 0, -0.08)), V((0, 0, 0.28)), 0.27, body, n=28, r2=0.19)); kid(head, tube("hrim", V((0, 0, -0.14)), V((0, 0, -0.07)), 0.295, steel, n=28)); kid(head, tube("hlens", V((0, 0, -0.145)), V((0, 0, -0.135)), 0.245, lens, n=28))
    for sx in (-1, 1): kid(r, tube("yoke", V((sx * 0.33, 0, 3.1)), V((sx * 0.33, 0, 3.02)), 0.02, steel, n=6))
    kid(r, tube("yokebar", V((-0.33, 0, 3.02)), V((0.33, 0, 3.02)), 0.02, steel, n=6))
    ld = bpy.data.lights.new(name + "_a", "AREA"); ld.energy = energy; ld.size = size; ld.size_y = size * 0.7; ld.color = color; ld.spread = math.radians(110); lo = bpy.data.objects.new(name + "_a", ld); bpy.context.scene.collection.objects.link(lo)
    lo.parent = head; lo.location = (0, 0, -0.16); lo.visible_camera = False
    return r

# ---------------------------------------------------------------- jersey barrier row (concrete, orange lamps on top)
def barrier(s0, s1, off, name="barrier"):
    prof = [(-0.30, 0.0), (0.30, 0.0), (0.30, 0.08), (0.16, 0.42), (0.10, 0.80), (-0.10, 0.80), (-0.16, 0.42), (-0.30, 0.08)]
    m = KW.concrete("#a9a59d", 1.2); gap = 3.0; s = s0
    while s + gap <= s1:
        rings = []
        for q in (s + 0.04, s + gap - 0.04):
            x, y, a = W.cl(q, off); nx_, ny_ = -math.sin(a), -math.cos(a); rings.append([V((float(x) + nx_ * u, float(y) + ny_ * u, BED + 0.02 + z)) for (u, z) in prof])
        loft(name, rings, [m], closed=True, crease=40.0); s += gap
    lamp = mat("warnlamp", "#ff9a1c", 0.3, emit="#ff8a10", estr=0.0)
    for q in np.arange(s0 + 6, s1, 18.0):
        p, a = at(q, off, BED + 0.88); tube("warn", p, p + V((0, 0, 0.14)), 0.07, lamp, n=10)
    return lamp

# ---------------------------------------------------------------- radar speed board: mast + panel with digits (PIL texture, emissive)
def digits_tex(txt, path, color=(255, 200, 40)):
    im = Image.new("RGB", (512, 384), (6, 6, 8)); d = ImageDraw.Draw(im)
    f = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 230); fs = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 58)
    d.text((256, 168), txt, font=f, fill=color, anchor="mm"); d.text((256, 322), "MPH", font=fs, fill=color, anchor="mm"); d.rectangle([6, 6, 505, 377], outline=(60, 60, 64), width=6); im.save(path)
class Board: pass
def speedboard(s, off, txt="50", name="speedboard"):
    b = Board(); b.root = root(name); b.m = mat(name + "m", "#101012", 0.5); steel = mat("sbsteel", "#5b5f64", 0.4, 0.8)
    kid(b.root, tube("post", V((0, 0, 0)), V((0, 0, 2.9)), 0.06, steel, n=8)); kid(b.root, box("panelback", (0, 0, 2.75), (0.14, 1.5, 1.2), mat("sbback", "#202225", 0.5, 0.3), bevel=0.03))
    b.face = box("panel", (0.075, 0, 2.75), (0.01, 1.36, 1.02), b.m); kid(b.root, b.face); b.path = f"/tmp/_sb_{name}.png"; b.set(txt) if False else None
    put(b.root, s, off); return b
def set_speed(b, txt):
    digits_tex(txt, b.path); m = b.m; nt = m.node_tree; bs = nt.nodes["Principled BSDF"]
    for n in [n for n in nt.nodes if n.type == "TEX_IMAGE"]: nt.nodes.remove(n)
    im = nt.nodes.new("ShaderNodeTexImage"); im.image = bpy.data.images.load(b.path, check_existing=False); tc = nt.nodes.new("ShaderNodeTexCoord"); nt.links.new(tc.outputs["UV"], im.inputs["Vector"])
    nt.links.new(im.outputs["Color"], bs.inputs["Base Color"]); nt.links.new(im.outputs["Color"], bs.inputs["Emission Color"]); bs.inputs["Emission Strength"].default_value = 3.0
    if not b.face.data.uv_layers: uv = b.face.data.uv_layers.new(name="UVMap")
    # simple front-face UVs
    me = b.face.data; uv = me.uv_layers[0]
    for poly in me.polygons:
        for li in poly.loop_indices:
            v = me.vertices[me.loops[li].vertex_index].co; uv.data[li].uv = (0.5 + v.y / 1.36, 0.5 + (v.z - 2.75) / 1.02)
    b.face.data.materials.clear(); b.face.data.materials.append(m)

# ---------------------------------------------------------------- concrete slab wall (the "concrete wall" demo)
def slab_wall(s, off, name="slab", length=7.0, height=3.2, turn=math.pi / 2):
    r = root(name); m = KW.concrete("#b4b0a8", 1.6)
    kid(r, box("slab", (0, 0, height / 2), (0.45, length, height), m, bevel=0.03))
    put(r, s, off, turn=turn); return r

# ---------------------------------------------------------------- crossover between the two lines (the junction): diagonal track + switch blades + point lever
S_X0, S_X1 = 16.0, 52.0
def cross_off(s):
    k = min(1.0, max(0.0, (s - S_X0) / (S_X1 - S_X0))); k = k * k * (3 - 2 * k); return W.HERO + (W.RIVAL - W.HERO) * k
def crossover():
    W.track(cross_off, S_X0, S_X1, "xover", sleepers=True, step=0.6)
    for off in (W.HERO, W.RIVAL):                                                       # a lighter polished tongue rail at each switch
        pass
    return None
