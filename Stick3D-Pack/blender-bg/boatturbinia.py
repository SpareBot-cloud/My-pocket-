# Turbinia (1894/1897) for the Turbinia Short. Built from the 1897 photograph "Turbinia At Speed": cream topside over a black bottom, flush deck with
# wire rails, windowed deckhouse, round conning tower with portholes + mast and pennant, dark boiler casing with a short funnel, white life rings,
# blue ensign. 32 m x 2.7 m. Axes: +x bow, +y port, +z up, z = 0 at the waterline when at rest; origin midship on the centreline.
import math, random
import numpy as np
import bpy, bmesh
from mathutils import Vector
from jet import mat, lin, box, tube, loft, revolve, finish, V
import boatships as SH
import boatprops as BP

L, B = 32.0, 2.7
FB, FM, FS = 1.55, 1.05, 0.82                     # freeboard at bow, midship, stern
def plank_mat(tag=""):
    """scrubbed teak planks laid along the boat, dark seams"""
    m = bpy.data.materials.new("t_planks" + tag); m.use_nodes = True; nt = m.node_tree; b = nt.nodes["Principled BSDF"]
    tc = nt.nodes.new("ShaderNodeTexCoord"); mp = nt.nodes.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (0.42, 5.2, 1.0); nt.links.new(tc.outputs["Object"], mp.inputs[0])
    br = nt.nodes.new("ShaderNodeTexBrick"); br.offset = 0.33; br.offset_frequency = 2; br.inputs["Scale"].default_value = 1.0; br.inputs["Mortar Size"].default_value = 0.035; br.inputs["Mortar Smooth"].default_value = 0.1; br.inputs["Bias"].default_value = 0.0
    br.inputs["Color1"].default_value = lin("#6d5a3f"); br.inputs["Color2"].default_value = lin("#58472f"); br.inputs["Mortar"].default_value = lin("#1d170f"); br.inputs["Brick Width"].default_value = 1.0; br.inputs["Row Height"].default_value = 0.8
    nt.links.new(mp.outputs[0], br.inputs["Vector"]); nt.links.new(br.outputs["Color"], b.inputs["Base Color"]); b.inputs["Roughness"].default_value = 0.72
    nz = nt.nodes.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 18.0; nz.inputs["Detail"].default_value = 6; nt.links.new(tc.outputs["Object"], nz.inputs["Vector"])
    bp = nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = 0.3; bp.inputs["Distance"].default_value = 0.01; nt.links.new(nz.outputs["Fac"], bp.inputs["Height"]); nt.links.new(bp.outputs["Normal"], b.inputs["Normal"])
    return m

def rudder_plate(loc, mat):
    """a flat steel rudder: straight leading edge, rounded trailing edge and foot, rounded edges (not a box)"""
    pts = [(0.42, 0.0), (-0.28, 0.0), (-0.40, -0.22), (-0.44, -0.5), (-0.36, -0.82), (-0.16, -1.02), (0.12, -1.06), (0.34, -0.92), (0.42, -0.6)]
    bm = bmesh.new(); t = 0.03; f = bm.faces.new([bm.verts.new((x, -t, z)) for x, z in pts])
    r = bmesh.ops.extrude_face_region(bm, geom=[f]); bmesh.ops.translate(bm, vec=(0, 2 * t, 0), verts=[v for v in r["geom"] if isinstance(v, bmesh.types.BMVert)])
    bmesh.ops.bevel(bm, geom=list(bm.edges), offset=0.012, segments=2, affect="EDGES")
    o = finish("rudder", bm, [mat], smooth=True); o.location = loc; return o

def deck_z(x): return SH.sheer_z((x + L / 2) / L, FM, FB, FS)

def lettering(text, w, h, fg=(244, 241, 230), bg=None, font_size=0.72, path="/tmp/boat_text.png", fishtail=False, bold=True):
    from PIL import Image, ImageDraw, ImageFont
    S = 512; im = Image.new("RGBA", (int(S * w / h), S), (0, 0, 0, 0) if bg is None else bg + (255,)); d = ImageDraw.Draw(im)
    if fishtail:
        W, H = im.size; d.polygon([(0, 0), (W * 0.06, H * 0.5), (0, H), (W, H), (W * 0.94, H * 0.5), (W, 0)], fill=bg + (255,) if bg else (20, 20, 20, 255))
    f = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf" if bold else "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf", int(S * font_size))
    tw = d.textlength(text, font=f); d.text(((im.size[0] - tw) / 2, S * (0.5 - font_size * 0.58)), text, fill=fg + (255,), font=f); im.save(path); return path

def decal(name, path, w, h, loc, rot=(0, 0, 0), emit=0.0):
    bm = bmesh.new(); vs = [bm.verts.new((-w / 2, 0, -h / 2)), bm.verts.new((w / 2, 0, -h / 2)), bm.verts.new((w / 2, 0, h / 2)), bm.verts.new((-w / 2, 0, h / 2))]
    f = bm.faces.new(vs); uv = bm.loops.layers.uv.new("uv")
    for l, (u, v) in zip(f.loops, ((0, 0), (1, 0), (1, 1), (0, 1))): l[uv].uv = (u, v)
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; b = nt.nodes["Principled BSDF"]
    t = nt.nodes.new("ShaderNodeTexImage"); t.image = bpy.data.images.load(path, check_existing=False); t.image.alpha_mode = "STRAIGHT"; nt.links.new(t.outputs["Color"], b.inputs["Base Color"]); nt.links.new(t.outputs["Alpha"], b.inputs["Alpha"]); b.inputs["Roughness"].default_value = 0.45
    o = finish(name, bm, [m], smooth=False); o.location = loc; o.rotation_euler = rot; return o

def torus(name, R, r, m, loc, rot=(0, 0, 0), n=28):
    prof = [(r * math.sin(2 * math.pi * k / 14), R + r * math.cos(2 * math.pi * k / 14)) for k in range(15)]
    o = revolve(name, prof, m, n=n, axis="z", close=False); o.location = loc; o.rotation_euler = rot; return o

def turbinia(tag="", with_props=False, name="Turbinia"):
    root = SH.empty(name); cream = mat("t_green", "#41584a", 0.45, coat=0.2, coat_rough=0.18, grime=0.5, tag=tag); black = mat("t_hull", "#171d23", 0.42, coat=0.2, coat_rough=0.15, grime=0.6, tag=tag); red = mat("t_red", "#8a2a21", 0.5, coat=0.1, grime=0.5, tag=tag); gun = mat("t_gun", "#383e45", 0.4, metal=0.5, coat=0.1, grime=0.55, tag=tag)
    deckm = plank_mat(tag); dark = mat("t_dark", "#26292c", 0.5, metal=0.5, grime=0.4, tag=tag); white = mat("t_white", "#ecebe3", 0.5, tag=tag)
    brass = BP.brass(tag); iron = mat("t_iron", "#43474c", 0.5, metal=0.6, grime=0.5, tag=tag); glass = mat("t_glass", "#0f161c", 0.05, glass=True, tag=tag); rope = mat("t_rope", "#1c1b1a", 0.7, tag=tag)
    rings, bands = SH.hull_rings(L, B, 0.95, FB, FM, FS, tumble=0.12, sections=44, belt=0.62)
    # band map: topside cream, belt cream (waterline boot stripe is black), bottom black
    def mf(i, j): return {0: 0, 1: 0, 2: 1, 3: 1}[bands[i][j]]
    h = loft(name + "_hull", rings, [black, red], mat_fn=mf, closed=True, caps=(True, True), crease=55.0); h.parent = root
    dk = loft(name + "_deck", SH.deck_surface(root, L, B, FM, FB, FS, deckm, inset=0.12), [deckm], closed=True, caps=(True, True), crease=60.0); dk.parent = root
    # ----- long green deckhouse with brass-framed windows, conning cabin forward, skylight, tall banded funnel with stays, brass trumpet cowls
    xdh, ldh = -1.2, 6.6; zd = deck_z(xdh)
    dh = box("deckhouse", (xdh, 0, zd + 0.5), (ldh, 1.9, 1.0), cream, bevel=0.05); dh.parent = root
    roof = box("dh_roof", (xdh, 0, zd + 1.04), (ldh + 0.14, 2.0, 0.08), gun); roof.parent = root
    for s in (1, -1):
        for k in range(7):
            wx = xdh - ldh / 2 + 0.55 + k * (ldh - 1.1) / 6
            w = box("win", (wx, s * 0.955, zd + 0.58), (0.40, 0.03, 0.38), glass); w.parent = root
            fr = box("winfr", (wx, s * 0.952, zd + 0.58), (0.50, 0.02, 0.48), brass); fr.parent = root
    ccx = 5.6; zc = deck_z(ccx)
    cab = box("conning", (ccx, 0, zc + 0.95), (2.7, 1.95, 1.9), cream, bevel=0.06); cab.parent = root
    croof = box("conning_roof", (ccx, 0, zc + 1.94), (3.0, 2.2, 0.1), gun); croof.parent = root
    for k in (-1, 0, 1):
        w = box("cwin", (ccx + 1.36, k * 0.62, zc + 1.15), (0.03, 0.46, 0.5), glass); w.parent = root
        fr = box("cwinfr", (ccx + 1.355, k * 0.62, zc + 1.15), (0.02, 0.56, 0.6), brass); fr.parent = root
    for s in (1, -1):
        for k in (-0.55, 0.55):
            w = box("cwin", (ccx + k, s * 0.985, zc + 1.15), (0.5, 0.03, 0.5), glass); w.parent = root
            fr = box("cwinfr", (ccx + k, s * 0.982, zc + 1.15), (0.6, 0.02, 0.6), brass); fr.parent = root
        for k in range(3):
            po = revolve("port", [(0.0, 0.1), (0.04, 0.11), (0.07, 0.09)], brass, n=14, axis="y"); po.location = (ccx - 0.9 + k * 0.5, s * 0.99, zc + 0.35); po.rotation_euler = (0, 0, -math.pi / 2 * s); po.parent = root
    for s in (1, -1):                                   # brass lamps on the roof corners
        lm = revolve("lamp", [(-0.12, 0.0), (-0.12, 0.13), (0.1, 0.13), (0.16, 0.1), (0.18, 0.0)], brass, n=16, axis="x"); lm.location = (ccx + 1.2, s * 0.8, zc + 2.12); lm.parent = root
        ln = revolve("lens", [(0.15, 0.0), (0.15, 0.1), (0.2, 0.0)], glass, n=16, axis="x"); ln.location = (ccx + 1.2, s * 0.8, zc + 2.12); ln.parent = root
    sk = box("skylight", (9.5, 0, deck_z(9.5) + 0.25), (1.5, 1.1, 0.5), cream, bevel=0.04); sk.parent = root
    for k in range(4):
        sl = box("slit", (9.5 + 0.76, -0.38 + k * 0.25, deck_z(9.5) + 0.3), (0.02, 0.14, 0.2), glass); sl.parent = root
    cx = 1.6; zb = deck_z(cx) + 1.05
    fun = tube("funnel", (cx, 0, zb), (cx, 0, zb + 5.6), 0.56, gun, n=32, r2=0.48); fun.parent = root
    for hz in (1.4, 3.1, 4.9):
        bd = tube("fun_band", (cx, 0, zb + hz), (cx, 0, zb + hz + 0.14), 0.58 - 0.014 * hz, brass, n=32); bd.parent = root
    cp = tube("fun_cap", (cx, 0, zb + 5.6), (cx, 0, zb + 5.74), 0.54, black, n=32); cp.parent = root
    for (sx, sy, tx, ty) in ((1, 1, 2.6, 1.1), (1, -1, 2.6, -1.1), (-1, 1, -2.4, 1.1), (-1, -1, -2.4, -1.1)):
        st = tube("fstay", (cx, 0, zb + 4.4), (cx + tx, ty, deck_z(cx + tx) + 0.02), 0.012, rope, n=4); st.parent = root
    for k, (vx, vy, yaw) in enumerate(((cx + 1.1, 0.62, 1.0), (cx + 1.1, -0.62, -1.0), (cx - 1.9, 0.55, 2.4), (cx - 1.9, -0.55, -2.4), (cx - 3.4, 0.0, 3.14))):
        zv = deck_z(vx) + (1.05 if abs(vx - xdh) < ldh / 2 else 0.0)
        cw = revolve("cowl", [(0.0, 0.0), (0.0, 0.11), (0.5, 0.11), (0.62, 0.15), (0.86, 0.33), (0.92, 0.34)], brass, n=22, axis="z"); cw.location = (vx, vy, zv); cw.rotation_euler = (0, 0, yaw); cw.parent = root
        cw2 = revolve("cowl_in", [(0.9, 0.0), (0.9, 0.3), (0.7, 0.0)], black, n=22, axis="z"); cw2.location = (vx, vy, zv); cw2.rotation_euler = (0, 0, yaw); cw2.parent = root
        cw.rotation_euler = (0.0, 0.5, yaw); cw2.rotation_euler = (0.0, 0.5, yaw)
    # life rings (white) on the casing side and stern rail
    for (rx, ry, rz) in ((xdh + 1.3, 0.97, deck_z(xdh) + 0.55), (xdh - 1.3, 0.97, deck_z(xdh) + 0.55), (xdh + 1.3, -0.97, deck_z(xdh) + 0.55), (xdh - 1.3, -0.97, deck_z(xdh) + 0.55), (-13.4, 0.0, deck_z(-13.4) + 0.85)):
        torus("lifering", 0.30, 0.055, white, (rx, ry, rz), rot=((math.pi / 2, 0, 0) if abs(ry) > 0.5 else (0, 0, 0))).parent = root
    # rails: stanchions + two wires along both edges (bow deck and stern deck), gap by the deckhouse
    spans = ((-15.4, 15.0),)
    for (xa, xb_) in spans:
        n = max(2, int((xb_ - xa) / 1.6)) + 1
        for sy in (1, -1):
            pts = [(xa + (xb_ - xa) * k / (n - 1), deck_z(xa + (xb_ - xa) * k / (n - 1))) for k in range(n)]
            hb = lambda x: B / 2 * (0.97 if x < 11 else max(0.1, 0.97 - (x - 11) * 0.17))
            for (x, z) in pts: st = tube("stanch", (x, sy * (hb(x) - 0.12), z), (x, sy * (hb(x) - 0.12), z + 0.85), 0.016, iron, n=5); st.parent = root; st["near"] = sy
            for dz in (0.42, 0.84):
                for k in range(n - 1):
                    a = V((pts[k][0], sy * (hb(pts[k][0]) - 0.12), pts[k][1] + dz)); b2 = V((pts[k + 1][0], sy * (hb(pts[k + 1][0]) - 0.12), pts[k + 1][1] + dz))
                    w = tube("wire", a, b2, 0.007, rope, n=4); w.parent = root; w["near"] = sy
    # ensign staff + blue ensign on the stern
    stf = tube("ensign_staff", (-L / 2 + 1.0, 0, deck_z(-L / 2 + 1.0)), (-L / 2 + 0.6, 0, deck_z(-L / 2 + 1.0) + 3.2), 0.025, white, n=6); stf.parent = root
    # bow: stem post + small deck winch, anchor
    wn = revolve("winch", [(deck_z(10.5), 0.0), (deck_z(10.5), 0.22), (deck_z(10.5) + 0.28, 0.2), (deck_z(10.5) + 0.3, 0.0)], iron, n=16, axis="z", c=(10.5, 0, 0), close=True); wn.parent = root
    # name on both sides
    tp = lettering("TURBINIA", 4.0, 0.8, fg=(238, 236, 226), bg=(18, 18, 20), font_size=0.58, path="/tmp/boat_name.png", fishtail=True)
    for sy in (1, -1):
        nm = decal("name", tp, 4.2, 0.8, (7.8, sy * (B / 2 * 0.985 - 0.02), 0.56), rot=(0, 0, (0 if sy < 0 else math.pi))); nm.parent = root
        if sy > 0: nm.rotation_euler = (0, 0, math.pi)
    # stern gear below the waterline: three rudders and skegs (props added by the caller when needed)
    for sy in (-0.7, 0.0, 0.7):
        rd = rudder_plate((-L / 2 + 0.2, sy, -0.05), red); rd.parent = root
    root["funnel_top"] = (cx, 0.0, zb + 5.7); root["bow_x"] = L / 2; root["stern_x"] = -L / 2
    return root
