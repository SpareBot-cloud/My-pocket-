# Realistic backgrounds for the sucralose "test vs taste" Short (Style V2). Characters are NOT here (flat 2D in Remotion).
# usage: python -I sucralose.py <outdir> <shot> [pct=150] [samples=48]
# Writes <shot>.png + <shot>.json (camera for 2D projection) and, for shots with people behind furniture,
# <shot>_fg.png: only the furniture in front of them (transparent elsewhere), drawn OVER the characters so nobody clips through.
# In-world text (proofread): DEPARTMENT OF CHEMISTRY, TELEPHONE, NO EATING / OR DRINKING / IN THE LAB, SUCRALOSE, TASTE PANEL, 1-8.
import sys, os, json, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from oa import *  # noqa  (resets scene)
import bpy
from mathutils import Vector

OUT, SHOT = sys.argv[1], sys.argv[2]
PCT = int(sys.argv[3]) if len(sys.argv) > 3 else 150
SMP = int(sys.argv[4]) if len(sys.argv) > 4 else 48
X90 = (math.radians(90), 0, 0)

def text(body, loc, size, m, rot=X90, extrude=0.002):
    bpy.ops.object.text_add(location=loc, rotation=rot); t = bpy.context.object; t.data.body = body; t.data.size = size
    t.data.extrude = extrude; t.data.align_x = "CENTER"; t.data.align_y = "CENTER"; t.data.materials.append(m); return t

def glassm(name, tint="#e8f0f4"):
    if name in bpy.data.materials: return bpy.data.materials[name]
    m = mat(name, tint, 0.03); b = m.node_tree.nodes["Principled BSDF"]; b.inputs["Transmission Weight"].default_value = 1.0; b.inputs["IOR"].default_value = 1.45; return m

def emit(name, color, s=4.0):
    m = mat(name, color, 1.0); b = m.node_tree.nodes["Principled BSDF"]; b.inputs["Emission Color"].default_value = lin(color); b.inputs["Emission Strength"].default_value = s; return m

INK2 = mat("labelink", "#1a1a22", 0.6); PAPER = mat("paper", "#f2eee2", 0.9); RED = mat("signred", "#b81c1c", 0.5)
WOOD = mat("benchwood", "#6a4426", 0.5, noise=0.3, nscale=25, bump=0.2); BRASS = mat("brass", "#b8903a", 0.3, 1.0)

# ---------- lab props ----------
def beaker(x, y, z, r=0.04, h=0.1, liquid=None, lv=0.5):
    cyl((x, y, z + h / 2), r, h, glassm("glass"))
    if liquid: cyl((x, y, z + h * lv / 2 + 0.003), r * 0.92, h * lv, mat("liq" + liquid, liquid, 0.1))

def flask(x, y, z, r=0.06, liquid="#3a9a5a"):
    sphere((x, y, z + r), r, glassm("glass")); cyl((x, y, z + 2 * r + 0.05), 0.014, 0.1, glassm("glass"))
    sphere((x, y, z + r * 0.75), r * 0.8, mat("liq" + liquid, liquid, 0.1))

def bottle(x, y, z, c="#5a3410", h=0.2, r=0.045, label=True):
    cyl((x, y, z + h * 0.4), r, h * 0.8, mat("btl" + c, c, 0.15)); cyl((x, y, z + h * 0.88), r * 0.4, h * 0.16, mat("btl" + c, c, 0.15))
    cyl((x, y, z + h * 0.98), r * 0.45, h * 0.05, mat("cap", "#1a1a1a", 0.5))
    if label: cyl((x, y, z + h * 0.42), r * 1.01, h * 0.3, PAPER)

def bunsen(x, y, z):
    cyl((x, y, z + 0.01), 0.05, 0.02, mat("bbase", "#2a2a2a", 0.4, 0.6)); cyl((x, y, z + 0.08), 0.011, 0.13, mat("steel", "#a8acb0", 0.25, 1.0))
    cyl((x - 0.06, y, z + 0.03), 0.006, 0.12, mat("hose", "#c86a2a", 0.6), rot=(0, math.radians(90), 0))

def rack(x, y, z):
    box((x, y, z + 0.03), (0.26, 0.06, 0.006), WOOD); box((x, y, z + 0.07), (0.26, 0.06, 0.006), WOOD)
    for sx in (-1, 1): box((x + sx * 0.125, y, z + 0.04), (0.01, 0.06, 0.08), WOOD)
    for k in range(6):
        c = ("#d84a2a", "#e8c030", "#3a8ad8", "#f2f2f2", "#5ab85a", "#e8c030")[k]
        cyl((x - 0.1 + k * 0.04, y, z + 0.07), 0.009, 0.13, glassm("glass")); cyl((x - 0.1 + k * 0.04, y, z + 0.035), 0.008, 0.05, mat("liq" + c, c, 0.1))

def ring_stand(x, y, z):
    box((x, y, z + 0.006), (0.16, 0.1, 0.012), mat("bbase", "#2a2a2a", 0.4, 0.6)); cyl((x - 0.05, y, z + 0.25), 0.006, 0.5, mat("steel", "#a8acb0", 0.25, 1.0))
    cyl((x, y, z + 0.3), 0.045, 0.006, mat("steel", "#a8acb0", 0.25, 1.0)); flask(x, y, z + 0.303, 0.05, "#d8a03a")

def dish(x, y, z):
    """the sugar compound: white powder in a glass dish, spatula beside it"""
    cyl((x, y, z + 0.008), 0.06, 0.016, glassm("glass")); bpy.ops.mesh.primitive_uv_sphere_add(radius=1, location=(x, y, z + 0.012)); o = bpy.context.object
    o.scale = (0.045, 0.045, 0.014); put(o, mat("powder", "#f8f8f4", 0.9, noise=0.1, nscale=200, bump=0.3))
    box((x + 0.1, y - 0.01, z + 0.003), (0.14, 0.012, 0.003), mat("steel", "#a8acb0", 0.25, 1.0), rot=(0, 0, math.radians(20)))

def jar(x, y, z):
    cyl((x, y, z + 0.06), 0.055, 0.12, glassm("glass")); cyl((x, y, z + 0.035), 0.05, 0.06, mat("powder", "#f8f8f4", 0.9))
    cyl((x, y, z + 0.13), 0.058, 0.025, mat("lid", "#2a2a2a", 0.4))
    box((x, y - 0.056, z + 0.07), (0.085, 0.004, 0.045), PAPER); text("SUCRALOSE", (x, y - 0.059, z + 0.074), 0.0135, INK2, extrude=0.0003)
    box((x, y - 0.059, z + 0.058), (0.06, 0.0005, 0.0015), RED)

def set_lab(with_jar=False):
    flat_world("#8a9098", 0.7)
    floor(tex_mat("lino", "tile", "#5e5a4e", "#7a7464", 3))
    wall = mat("labwall", "#8fa08a", 0.9, noise=0.08, nscale=6)
    box((0, 2.45, 1.6), (8, 0.1, 3.2), wall); box((0, 2.39, 0.5), (8, 0.02, 1.0), mat("walltile", "#c8ccc0", 0.3, noise=0.05, nscale=40))
    box((0, 0.5, 3.25), (8, 5, 0.1), mat("ceil", "#d8d8d0", 0.9))
    for xx in (-1.2, 1.4): box((xx, 0.8, 3.18), (1.2, 0.12, 0.04), emit("tube", "#f4f8ff", 6))
    window(0.3, 2.38, 1.9, 1.2, 1.3, glow="#a8b4bc")
    # blackboard (left), chalk drawn later in 2D
    box((-1.7, 2.37, 1.8), (1.6, 0.04, 1.95), mat("bframe", "#5a3a1e", 0.5)); box((-1.7, 2.345, 1.8), (1.5, 0.02, 1.85), mat("board", "#1e3328", 0.95, noise=0.15, nscale=8))
    box((-1.7, 2.31, 0.86), (1.5, 0.08, 0.025), mat("bframe", "#5a3a1e", 0.5)); box((-1.5, 2.3, 0.88), (0.08, 0.02, 0.015), mat("chalk", "#f4f4ee", 0.9))
    # safety sign (right)
    box((1.95, 2.385, 1.6), (0.62, 0.02, 0.44), RED); box((1.95, 2.375, 1.6), (0.58, 0.02, 0.4), mat("signw", "#f4f2ea", 0.6))
    for s, dz in (("NO EATING", 0.1), ("OR DRINKING", 0.0), ("IN THE LAB", -0.1)): text(s, (1.95, 2.36, 1.6 + dz), 0.068, RED)
    # shelves with reagent bottles above the sign, tall cabinet far right
    for zz in (2.15, 2.55):
        box((1.95, 2.28, zz), (1.0, 0.25, 0.03), WOOD)
        for k in range(6): bottle(1.55 + k * 0.16, 2.28, zz + 0.015, ("#5a3410", "#e0e4e8", "#5a3410", "#3a5a2a", "#e0e4e8", "#5a3410")[k], 0.2 if k % 2 else 0.24)
    box((3.0, 2.1, 1.1), (0.9, 0.5, 2.2), mat("cab", "#c8c8bc", 0.5), bevel=0.01); box((3.0, 1.84, 1.5), (0.8, 0.01, 1.0), glassm("glass"))
    # lab bench (solid): wooden cabinets, black top; props on top
    box((0.3, 0.6, 0.45), (2.6, 0.8, 0.9), WOOD, bevel=0.01); box((0.3, 0.6, 0.92), (2.66, 0.86, 0.04), mat("resin", "#1c1e1e", 0.35), bevel=0.006)
    for k in range(4): box((-0.65 + k * 0.64, 0.195, 0.75), (0.56, 0.01, 0.2), mat("drawer", "#7a5230", 0.45), bevel=0.005); sphere((-0.65 + k * 0.64, 0.185, 0.75), 0.018, BRASS)
    T = 0.94
    bunsen(-0.75, 0.6, T); ring_stand(-0.95, 0.75, T); rack(-0.25, 0.7, T); beaker(0.05, 0.5, T, liquid="#e8e0c0"); beaker(0.15, 0.72, T, 0.05, 0.13, "#7ac0e8", 0.6)
    flask(1.0, 0.65, T); bottle(1.25, 0.75, T); bottle(1.38, 0.6, T, "#e0e4e8"); dish(0.45, 0.5, T)
    box((0.85, 0.42, T + 0.004), (0.2, 0.28, 0.008), PAPER, rot=(0, 0, math.radians(-8)))  # notebook
    if with_jar: jar(-0.55, 0.42, T)
    area((0, -3, 3), (0, 1, 1), 450, 4, (1, 0.95, 0.88)); area((0.3, 3.2, 2.2), (0, 0, 1), 120, 1.5, (0.75, 0.82, 1.0)); area((-3, 0.5, 2.4), (0, 1, 1), 150, 2, (1, 0.9, 0.8))

def set_street():
    flat_world("#9aa2aa", 1.1)
    floor(tex_mat("road", "plaster", "#2e3034", "#3c3e42", 3))
    box((0, 2.4, 0.06), (14, 3.2, 0.12), tex_mat("pave", "tile", "#6a6a66", "#7a7a74", 2))  # pavement
    brick = tex_mat("brick", "cobble", "#6a3424", "#8a4a32", 1.6)
    box((0, 4.2, 4), (14, 0.4, 8), brick)
    for ix in range(-3, 4):
        for iz in (1, 2):
            if ix == 0 and iz == 1: continue
            window(ix * 1.5, 3.98, iz * 2.4 - 0.4, 0.8, 1.3, glow="#ffcf88" if (ix * 3 + iz) % 4 == 0 else None)
    stone = mat("stone", "#c8c0aa", 0.85, noise=0.15, nscale=20, bump=0.2)
    box((0, 3.95, 1.25), (1.8, 0.2, 2.5), stone); box((0, 3.86, 1.1), (1.0, 0.05, 2.0), mat("door", "#2a3a2e", 0.4), bevel=0.01)
    box((0, 3.83, 2.75), (3.2, 0.12, 0.42), stone); text("DEPARTMENT OF CHEMISTRY", (0, 3.76, 2.75), 0.17, mat("engr", "#3a3428", 0.7), extrude=0.006)
    for k in range(3): box((0, 3.7 - k * 0.22, 0.13 + k * 0.08), (2.2 - k * 0.2, 0.3, 0.08), stone)
    # red telephone box (left) and lamp post (right)
    red = mat("kred", "#b0161a", 0.35)
    box((-2.0, 1.6, 1.25), (0.95, 0.95, 2.5), red, bevel=0.02); box((-2.0, 1.6, 2.58), (1.05, 1.05, 0.16), red, bevel=0.03)
    box((-2.0, 1.12, 2.36), (0.7, 0.02, 0.14), mat("tblk", "#141414", 0.5)); text("TELEPHONE", (-2.0, 1.105, 2.36), 0.075, mat("twht", "#f4f4ee", 0.5), extrude=0.001)
    pane = emit("pane", "#b8b4a0", 0.35)
    for r in range(6):
        for c in range(3): box((-2.27 + c * 0.27, 1.12, 0.65 + r * 0.24), (0.22, 0.02, 0.19), pane)
    cyl((2.2, 1.5, 1.8), 0.06, 3.6, mat("post", "#1a1c1a", 0.5, 0.5)); box((2.2, 1.5, 3.7), (0.3, 0.3, 0.4), emit("lampg", "#ffe0a0", 3)); point((2.2, 1.3, 3.5), 400, (1, 0.8, 0.5), 0.1)
    box((1.3, 2.7, 0.5), (0.5, 0.5, 0.8), mat("bin", "#2a3a2a", 0.6, 0.3), bevel=0.02)
    for k in range(9): box((-4.5 + k * 0.15, 3.6, 0.6), (0.02, 0.02, 1.0), mat("rail", "#141414", 0.5, 0.6))
    box((-3.9, 3.6, 1.1), (1.3, 0.03, 0.03), mat("rail", "#141414", 0.5, 0.6))
    area((0, -4, 6), (0, 4, 1), 900, 8, (0.85, 0.9, 1.0)); area((4, 0, 4), (0, 3, 1), 300, 4, (0.8, 0.85, 0.95))

def set_panel():
    flat_world("#7a6a58", 0.6)
    floor(tex_mat("parq", "wood", "#4a2e18", "#6a4426", 1))
    box((0, 2.45, 1.6), (8, 0.1, 3.2), mat("pwall", "#d8ccb0", 0.9, noise=0.06, nscale=6))
    box((0, 2.39, 0.55), (8, 0.03, 1.1), tex_mat("panelw", "wood", "#5a3a1e", "#7a5230", 2)); box((0, 0.5, 3.25), (8, 5, 0.1), mat("ceil", "#e0dcd0", 0.9))
    box((0, 2.38, 2.25), (1.5, 0.03, 0.36), mat("plaque", "#2a3a5a", 0.5)); text("TASTE PANEL", (0, 2.36, 2.25), 0.17, mat("gold", "#e8c060", 0.3, 0.8), extrude=0.004)
    window(-2.2, 2.38, 1.8, 1.0, 1.3, glow="#a8b4bc"); window(2.2, 2.38, 1.8, 1.0, 1.3, glow="#a8b4bc")
    cyl((1.15, 2.38, 2.3), 0.16, 0.03, mat("clock", "#f4f2ea", 0.5), rot=X90); box((1.15, 2.36, 2.36), (0.01, 0.005, 0.11), INK2); box((1.19, 2.36, 2.3), (0.08, 0.005, 0.01), INK2)
    # long table with white cloth (solid), paper cups + number cards, water glasses, jug
    tb = mat("tblw", "#4a2e18", 0.45)
    for sx in (-1.3, 1.3):
        for sy in (0.35, 0.85): box((sx, sy, 0.37), (0.06, 0.06, 0.74), tb)
    box((0, 0.6, 0.76), (2.9, 0.75, 0.04), tb); box((0, 0.6, 0.785), (2.96, 0.8, 0.012), mat("cloth", "#f2f0ea", 0.95, noise=0.05, nscale=40))
    box((0, 0.2, 0.62), (2.96, 0.01, 0.34), mat("cloth", "#f2f0ea", 0.95, noise=0.05, nscale=40))
    cup = mat("cup", "#fbfbf8", 0.6)
    for k in range(8):
        x = -1.15 + k * 0.33; cyl((x, 0.5, 0.83), 0.032, 0.07, cup, r2=0.038); cyl((x, 0.5, 0.86), 0.03, 0.005, mat("powder", "#f8f8f4", 0.9))
        box((x, 0.38, 0.81), (0.08, 0.01, 0.05), PAPER, rot=(math.radians(-20), 0, 0)); text(str(k + 1), (x, 0.373, 0.812), 0.035, INK2, rot=(math.radians(70), 0, 0), extrude=0.0005)
    for x in (-0.95, 0.0, 0.95): beaker(x + 0.12, 0.75, 0.79, 0.032, 0.1, "#d8ecf4", 0.75)
    cyl((-1.3, 0.75, 0.9), 0.06, 0.2, glassm("glass")); cyl((-1.3, 0.75, 0.86), 0.055, 0.12, mat("water", "#cfe6f0", 0.05))
    area((0, -3, 3), (0, 1, 1), 450, 4, (1, 0.93, 0.85)); area((-3, 0.5, 2.4), (0, 1, 1), 150, 2, (1, 0.9, 0.8)); area((2.5, 3, 2.5), (0, 0, 1), 100, 2, (0.75, 0.82, 1))

def cam_json(name):
    c = sc.camera; bpy.context.view_layer.update(); M = c.matrix_world.inverted()
    json.dump({"M": [list(r) for r in M], "f": c.data.lens / 36 * 720, "w": 720, "h": 1280}, open(os.path.join(OUT, name + ".json"), "w"))

FG_Y = 1.05  # objects nearer the camera than this (bench / table and what stands on them) go in the _fg layer
SHOTS = {  # name: (set, cam loc, target, lens, fstop, fg layer?)
    "street": (set_street, (0.2, -3.2, 1.4), (0.0, 4.0, 2.3), 30, 6.0, False),
    "lab": (set_lab, (0.2, -3.0, 1.6), (0.1, 1.5, 1.35), 36, 5.6, True),
    "bench": (set_lab, (0.45, -0.45, 1.42), (0.45, 1.2, 1.25), 40, 3.2, True),
    "sign": (set_lab, (1.45, -0.7, 1.55), (1.65, 2.4, 1.55), 40, 4.0, True),
    "board": (set_lab, (-1.7, 0.25, 1.8), (-1.7, 2.4, 1.8), 40, 8.0, False),
    "jar": (lambda: set_lab(True), (-0.55, -0.12, 1.1), (-0.55, 0.42, 1.0), 45, 2.0, False),
    "panel": (set_panel, (0.0, -2.7, 1.5), (0.0, 1.2, 1.15), 36, 5.6, True),
}
s, loc, tgt, lens, fs, fg = SHOTS[SHOT]
s(); camera(loc, tgt, lens=lens, fstop=fs); cam_json(SHOT)
render(os.path.join(OUT, SHOT + ".png"), pct=PCT, samples=SMP)
if fg:
    for o in sc.objects:
        if o.type not in ("MESH", "FONT"): continue
        cw = o.matrix_world @ (sum((Vector(b) for b in o.bound_box), Vector()) / 8)
        if cw.y > FG_Y or cw.z > 2.6 or o.dimensions.x > 6: o.visible_camera = False
    sc.render.film_transparent = True
    render(os.path.join(OUT, SHOT + "_fg.png"), pct=PCT, samples=SMP)
