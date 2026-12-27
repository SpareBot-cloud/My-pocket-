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
    root = SH.empty(name); cream = mat("t_cream", "#dad5c3", 0.45, coat=0.15, coat_rough=0.2, grime=0.55, tag=tag); black = mat("t_black", "#16171a", 0.45, coat=0.1, grime=0.4, tag=tag)
    deckm = mat("t_deck", "#8c7a58", 0.8, grime=0.5, tag=tag); dark = mat("t_dark", "#26292c", 0.5, metal=0.5, grime=0.4, tag=tag); white = mat("t_white", "#ecebe3", 0.5, tag=tag)
    brass = BP.brass(tag); iron = mat("t_iron", "#43474c", 0.5, metal=0.6, grime=0.5, tag=tag); glass = mat("t_glass", "#0f161c", 0.05, glass=True, tag=tag); rope = mat("t_rope", "#1c1b1a", 0.7, tag=tag)
    rings, bands = SH.hull_rings(L, B, 0.95, FB, FM, FS, tumble=0.12, sections=44, belt=0.62)
    # band map: topside cream, belt cream (waterline boot stripe is black), bottom black
    def mf(i, j): return {0: 0, 1: 0, 2: 1, 3: 1}[bands[i][j]]
    h = loft(name + "_hull", rings, [cream, black], mat_fn=mf, closed=True, caps=(True, True), crease=55.0); h.parent = root
    dk = loft(name + "_deck", SH.deck_surface(root, L, B, FM, FB, FS, deckm, inset=0.12), [deckm], closed=True, caps=(True, True), crease=60.0); dk.parent = root
    # ----- deckhouse with windows, conning tower, boiler casing, funnel
    xdh, ldh = 3.8, 5.4; zd = deck_z(xdh)
    dh = box("deckhouse", (xdh, 0, zd + 0.55), (ldh, 1.5, 1.1), cream, bevel=0.05); dh.parent = root
    roof = box("dh_roof", (xdh, 0, zd + 1.12), (ldh + 0.1, 1.62, 0.08), white); roof.parent = root
    for s in (1, -1):
        for k in range(8):
            wx = xdh - ldh / 2 + 0.45 + k * (ldh - 0.9) / 7
            w = box("win", (wx, s * 0.755, zd + 0.62), (0.40, 0.03, 0.42), glass); w.parent = root
            fr = box("winfr", (wx, s * 0.752, zd + 0.62), (0.50, 0.02, 0.52), white); fr.parent = root
    ct_x = 1.3; zc = deck_z(ct_x)
    drum = revolve("conn", [(zc, 1.02), (zc + 1.5, 1.0), (zc + 2.0, 0.86), (zc + 2.25, 0.5), (zc + 2.3, 0.0)], cream, n=36, axis="z", c=(ct_x, 0, 0), close=True); drum.parent = root
    for k in range(4):
        a = math.radians(-50 + k * 33); px = ct_x + math.cos(a) * 0.98; py = math.sin(a) * 0.98
        po = revolve("port", [(0.0, 0.16), (0.05, 0.17), (0.09, 0.14)], brass, n=18, axis="y"); po.location = (px, py, zc + 1.15); po.rotation_euler = (0, 0, a - math.pi / 2); po.parent = root
        gl = revolve("portglass", [(0.0, 0.12), (0.04, 0.12)], glass, n=18, axis="y"); gl.location = (px, py, zc + 1.15); gl.rotation_euler = (0, 0, a - math.pi / 2); gl.parent = root
    plat = revolve("bridge_plat", [(zc + 2.3, 0.0), (zc + 2.3, 0.95), (zc + 2.38, 0.95), (zc + 2.38, 0.0)], cream, n=36, axis="z", c=(ct_x, 0, 0), close=True); plat.parent = root
    for k in range(14):
        a = 2 * math.pi * k / 14; st = tube("stanch", (ct_x + math.cos(a) * 0.92, math.sin(a) * 0.92, zc + 2.38), (ct_x + math.cos(a) * 0.92, math.sin(a) * 0.92, zc + 3.1), 0.014, brass, n=5); st.parent = root
    rr = revolve("bridge_rail", [(zc + 3.1, 0.92), (zc + 3.11, 0.93)], brass, n=36, axis="z", c=(ct_x, 0, 0)); rr.parent = root
    mast = tube("mast", (ct_x + 0.5, 0, zc + 2.3), (ct_x + 0.5, 0, zc + 12.5), 0.09, white, n=10, r2=0.04); mast.parent = root
    for sy in (1, -1):
        for (px, ps) in ((ct_x + 0.5, 6.5), (ct_x + 0.5, -6.0)):
            st = tube("stay", (ct_x + 0.5, 0, zc + 11.0), (px + ps, sy * (B / 2 - 0.1), deck_z(px + ps)), 0.014, rope, n=4); st.parent = root
    # pennant with the name, swallow-tailed
    pen = lettering("TURBINIA", 2.6, 0.9, fg=(240, 240, 235), bg=(16, 16, 18), font_size=0.62, path="/tmp/boat_pennant.png", fishtail=True)
    pn = decal("pennant", pen, 2.8, 0.7, (ct_x + 0.5 - 1.5, 0, zc + 12.1), rot=(0, 0, 0)); pn.parent = root; pn.rotation_euler = (0, 0, 0)
    # boiler casing + funnel + cowl
    cx = -5.6; zb = deck_z(cx)
    cas = box("casing", (cx, 0, zb + 1.1), (6.8, 2.1, 2.2), dark, bevel=0.08); cas.parent = root
    for k in range(6):
        gr = box("louver", (cx - 2.6 + k * 1.0, 0, zb + 2.24), (0.55, 1.5, 0.04), iron); gr.parent = root
    fun = tube("funnel", (cx + 0.9, 0, zb + 2.2), (cx + 0.9, 0, zb + 6.4), 0.52, black, n=28, r2=0.44); fun.parent = root
    band = tube("fun_band", (cx + 0.9, 0, zb + 5.3), (cx + 0.9, 0, zb + 5.55), 0.50, mat("t_funband", "#9da1a5", 0.5, tag=tag), n=28); band.parent = root
    cowl = revolve("cowl", [(zb + 2.2, 0.16), (zb + 2.9, 0.16), (zb + 3.4, 0.42)], dark, n=20, axis="z", c=(cx - 1.8, 0.5, 0)); cowl.parent = root
    # life rings (white) on the casing side and stern rail
    for (rx, ry, rz) in ((cx + 1.2, 1.07, zb + 1.1), (cx - 0.3, 1.07, zb + 1.1), (cx + 1.2, -1.07, zb + 1.1), (cx - 0.3, -1.07, zb + 1.1), (-13.4, 0.0, deck_z(-13.4) + 0.85)):
        torus("lifering", 0.30, 0.055, white, (rx, ry, rz), rot=((math.pi / 2, 0, 0) if abs(ry) > 0.5 else (0, 0, 0))).parent = root
    # rails: stanchions + two wires along both edges (bow deck and stern deck), gap by the deckhouse
    spans = ((-15.4, -8.9), (-2.0 + 0.0, 0.0 - 0.0)) if False else ((5.6, 15.4), (-15.4, -9.4))
    for (xa, xb_) in spans:
        n = max(2, int((xb_ - xa) / 1.6)) + 1
        for sy in (1, -1):
            pts = [(xa + (xb_ - xa) * k / (n - 1), deck_z(xa + (xb_ - xa) * k / (n - 1))) for k in range(n)]
            hb = lambda x: B / 2 * (0.97 if x < 11 else max(0.1, 0.97 - (x - 11) * 0.17))
            for (x, z) in pts: st = tube("stanch", (x, sy * (hb(x) - 0.12), z), (x, sy * (hb(x) - 0.12), z + 0.85), 0.016, iron, n=5); st.parent = root
            for dz in (0.42, 0.84):
                for k in range(n - 1):
                    a = V((pts[k][0], sy * (hb(pts[k][0]) - 0.12), pts[k][1] + dz)); b2 = V((pts[k + 1][0], sy * (hb(pts[k + 1][0]) - 0.12), pts[k + 1][1] + dz))
                    w = tube("wire", a, b2, 0.007, rope, n=4); w.parent = root
    # ensign staff + blue ensign on the stern
    stf = tube("ensign_staff", (-L / 2 + 1.0, 0, deck_z(-L / 2 + 1.0)), (-L / 2 + 0.6, 0, deck_z(-L / 2 + 1.0) + 3.2), 0.025, white, n=6); stf.parent = root
    fl = box("ensign", (-L / 2 + 0.7, 0, deck_z(-L / 2 + 1.0) + 2.85), (0.02, 0.7, 0.4), mat("ensign", "#1b2d6b", 0.8, tag=tag)); fl.parent = root; fl.location.x -= 0.42; fl.location.y = 0.55
    # bow: stem post + small deck winch, anchor
    wn = revolve("winch", [(deck_z(10.5), 0.0), (deck_z(10.5), 0.22), (deck_z(10.5) + 0.28, 0.2), (deck_z(10.5) + 0.3, 0.0)], iron, n=16, axis="z", c=(10.5, 0, 0), close=True); wn.parent = root
    # name on both sides
    tp = lettering("TURBINIA", 4.0, 0.8, fg=(238, 236, 226), bg=(18, 18, 20), font_size=0.58, path="/tmp/boat_name.png", fishtail=True)
    for sy in (1, -1):
        nm = decal("name", tp, 4.2, 0.8, (7.8, sy * (B / 2 * 0.985 - 0.02), 0.56), rot=(0, 0, (0 if sy < 0 else math.pi))); nm.parent = root
        if sy > 0: nm.rotation_euler = (0, 0, math.pi)
    # stern gear below the waterline: three rudders and skegs (props added by the caller when needed)
    for sy in (-0.7, 0.0, 0.7):
        rd = box("rudder", (-L / 2 + 0.2, sy, -0.55), (0.9, 0.05, 1.0), black); rd.parent = root
    root["funnel_top"] = (cx + 0.9, 0.0, zb + 6.4); root["bow_x"] = L / 2; root["stern_x"] = -L / 2
    return root
