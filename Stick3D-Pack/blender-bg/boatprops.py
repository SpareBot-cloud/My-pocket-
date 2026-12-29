# Props for the Turbinia Short (Style V1.2, real shapes, never boxes): bronze propellers, the Parsons turbine, shafts, stopwatch, telescope.
# All build into the current bpy scene from the shared mesh helpers in jet.py. Axes: shafts and turbine rotors lie along +x.
import math, random
import numpy as np
import bpy, bmesh
from mathutils import Vector, Matrix
from jet import mat, lin, box, tube, loft, revolve, finish, foil, Sec, surf, V

def bronze(tag=""): return mat("bronze", "#b9792f", 0.22, metal=1.0, coat=0.15, coat_rough=0.12, grime=0.55, tag=tag)
def iron(tag=""): return mat("castiron", "#3c4046", 0.45, metal=1.0, grime=0.6, tag=tag)
def steel(tag=""): return mat("steel", "#b9bec4", 0.2, metal=1.0, tag=tag)
def brass(tag=""): return mat("brass", "#d1a64a", 0.16, metal=1.0, coat=0.1, tag=tag)

def aged_bronze(R=0.23, tag=""):
    """dull bronze with green verdigris creeping out from the hub and settling in pits (owner's reference picture 5)"""
    m = bpy.data.materials.new("bronze_aged" + tag); m.use_nodes = True; nt = m.node_tree; b = nt.nodes["Principled BSDF"]
    tc = nt.nodes.new("ShaderNodeTexCoord"); sp = nt.nodes.new("ShaderNodeSeparateXYZ"); nt.links.new(tc.outputs["Object"], sp.inputs[0])
    yz = nt.nodes.new("ShaderNodeVectorMath"); yz.operation = "LENGTH"; cb = nt.nodes.new("ShaderNodeCombineXYZ"); nt.links.new(sp.outputs["Y"], cb.inputs["X"]); nt.links.new(sp.outputs["Z"], cb.inputs["Y"]); nt.links.new(cb.outputs[0], yz.inputs[0])
    rr = nt.nodes.new("ShaderNodeMapRange"); rr.inputs["From Min"].default_value = R * 0.25; rr.inputs["From Max"].default_value = R * 0.9; rr.inputs["To Min"].default_value = 1.0; rr.inputs["To Max"].default_value = 0.0; nt.links.new(yz.outputs["Value"], rr.inputs["Value"])
    nz = nt.nodes.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 9.0 / max(R, 0.05) * 0.23; nz.inputs["Detail"].default_value = 9; nt.links.new(tc.outputs["Object"], nz.inputs["Vector"])
    ad = nt.nodes.new("ShaderNodeMath"); ad.operation = "MULTIPLY_ADD"; nt.links.new(rr.outputs[0], ad.inputs[0]); ad.inputs[1].default_value = 0.5; nt.links.new(nz.outputs["Fac"], ad.inputs[2])
    mk = nt.nodes.new("ShaderNodeMapRange"); mk.inputs["From Min"].default_value = 0.86; mk.inputs["From Max"].default_value = 1.1; nt.links.new(ad.outputs[0], mk.inputs["Value"])
    bn = nt.nodes.new("ShaderNodeMix"); bn.data_type = "RGBA"; nt.links.new(nz.outputs["Fac"], bn.inputs[0]); bn.inputs[6].default_value = lin("#54432a"); bn.inputs[7].default_value = lin("#77663a")
    pt = nt.nodes.new("ShaderNodeMix"); pt.data_type = "RGBA"; nt.links.new(mk.outputs[0], pt.inputs[0]); nt.links.new(bn.outputs[2], pt.inputs[6]); pt.inputs[7].default_value = lin("#3f6e58"); nt.links.new(pt.outputs[2], b.inputs["Base Color"])
    me = nt.nodes.new("ShaderNodeMath"); me.operation = "SUBTRACT"; me.inputs[0].default_value = 1.0; nt.links.new(mk.outputs[0], me.inputs[1]); me.inputs[1].default_value = 0.0
    mt = nt.nodes.new("ShaderNodeMapRange"); mt.inputs["To Min"].default_value = 1.0; mt.inputs["To Max"].default_value = 0.25; nt.links.new(mk.outputs[0], mt.inputs["Value"]); nt.links.new(mt.outputs[0], b.inputs["Metallic"])
    rg = nt.nodes.new("ShaderNodeMapRange"); rg.inputs["To Min"].default_value = 0.5; rg.inputs["To Max"].default_value = 0.8; nt.links.new(mk.outputs[0], rg.inputs["Value"]); nt.links.new(rg.outputs[0], b.inputs["Roughness"])
    bp = nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = 0.25; bp.inputs["Distance"].default_value = 0.01; nt.links.new(nz.outputs["Fac"], bp.inputs["Height"]); nt.links.new(bp.outputs["Normal"], b.inputs["Normal"])
    return m

def prop_blade(R, hub, chord_max, pitch0=26.0, pitch1=15.0, thick=0.10, rake=0.04, mats=None, n=16):
    """one broad rounded (spoon-shaped) blade standing along +y (shaft = x), like the owner's reference: narrow neck, widest at 70 %, round tip"""
    def sec(eta):                                    # eta 0 (hub) .. 1 (tip)
        r = hub + (R - hub) * eta
        w = (0.34 + 0.66 * (lambda k: k * k * (3 - 2 * k))(min(eta / 0.7, 1.0))) if eta < 0.7 else math.sqrt(max(1 - ((eta - 0.7) / 0.3) ** 2, 0.0)) * 0.96 + 0.04
        ch = chord_max * w
        phi = math.radians(pitch0 + (pitch1 - pitch0) * eta)
        cd = V((math.sin(phi), 0, math.cos(phi))); up = V((math.cos(phi), 0, -math.sin(phi)))
        le = V((rake * eta * eta * R, r, 0)) - cd * (0.5 * ch)
        return Sec(le, cd, up, ch, thick * (1 - 0.35 * eta), 0.07 - 0.03 * eta)
    return surf("blade", sec, 0.0, 1.0, mats, steps=n, n=14)

def propeller(R=0.23, blades=3, hub_r=None, name="prop", loc=(0, 0, 0), spin=0.0, tag=""):
    """bronze propeller: flanged hub (ring of domed rivets, nut cap), `blades` broad spoon blades. origin at hub centre, shaft along +x (ship forward = +x)"""
    hub_r = hub_r or R * 0.22; m = aged_bronze(R, tag); parts = []
    parts.append(revolve(name + "_hub", [(-R * 0.25, hub_r * 0.55), (-R * 0.18, hub_r * 0.95), (0.0, hub_r * 1.05), (R * 0.10, hub_r * 1.0), (R * 0.12, hub_r * 0.7), (R * 0.2, hub_r * 0.6), (R * 0.26, 0.0)], m, n=36, close=True))
    parts.append(revolve(name + "_flange", [(R * 0.06, hub_r * 0.9), (R * 0.06, hub_r * 1.75), (R * 0.12, hub_r * 1.75), (R * 0.12, hub_r * 0.9)], m, n=40, close=True))
    parts.append(revolve(name + "_cap", [(R * 0.12, 0.0), (R * 0.12, hub_r * 0.62), (R * 0.19, hub_r * 0.62), (R * 0.27, hub_r * 0.4), (R * 0.29, 0.0)], m, n=24, close=True))
    for q in range(8):
        a = 2 * math.pi * q / 8; rv = revolve(name + "_rivet", [(0.0, 0.0), (0.0, hub_r * 0.17), (hub_r * 0.1, hub_r * 0.15), (hub_r * 0.17, 0.0)], m, n=10, close=True)
        rv.location = (R * 0.12, math.cos(a) * hub_r * 1.38, math.sin(a) * hub_r * 1.38); parts.append(rv)
    for i in range(blades):
        b = prop_blade(R, hub_r * 1.2, R * 1.02, mats=[m]); b.rotation_euler = (2 * math.pi * i / blades, 0, 0); parts.append(b)
    root = bpy.data.objects.new(name, None); bpy.context.scene.collection.objects.link(root); root.location = loc; root.rotation_euler = (spin, 0, 0)
    for p in parts: p.parent = root
    return root

def prop_set(nine=True, R=0.23, spacing=0.9, shaft_gap=0.62, tag=""):
    """Turbinia's nine propellers: three shafts, three propellers in a row on each (1 shaft with one propeller if nine=False).
    returns (root, props list). Shafts point along +x, ends at x = 0 (propellers sit behind, at negative x)."""
    root = bpy.data.objects.new("props", None); bpy.context.scene.collection.objects.link(root); props = []
    shafts = (-shaft_gap, 0.0, shaft_gap) if nine else (0.0,)
    for k, y in enumerate(shafts):
        L = 3 * spacing + 1.2 if nine else 2.2
        sh = tube("shaft", (-L, y, 0), (0.3, y, 0), 0.045, steel(tag), n=20); sh.parent = root
        for j in range(3 if nine else 1):
            x = -0.5 - j * spacing - (0.18 if k == 1 else 0.0) * (1 if nine else 0)
            p = propeller(R=R, name=f"prop{k}{j}", loc=(x, y, 0), spin=random.Random(k * 7 + j).random() * 2, tag=tag); p.parent = root; props.append(p)
    return root, props

# ---------- Parsons steam turbine (axial flow, bladed drum in a split casing) ----------
def turbine(L=3.2, opened=True, tag=""):
    """rotor drum in three growing steps carrying rows of tiny blades; the top half of the casing is lifted away when `opened`.
    returns (root, rotor) - spin `rotor` about x. origin on the axis, centre of the drum. shaft ends + bearings + steam pipes included."""
    root = bpy.data.objects.new("turbine", None); bpy.context.scene.collection.objects.link(root)
    mi, ms, mb = iron(tag), steel(tag), brass(tag); red = mat("turb_paint", "#5d2a22", 0.5, metal=0.3, grime=0.5, tag=tag)
    rot = bpy.data.objects.new("rotor", None); bpy.context.scene.collection.objects.link(rot); rot.parent = root
    # drum: three steps (small->large radius along the steam path), each ringed with rows of blades
    steps = [(-L * 0.46, -L * 0.18, 0.26), (-L * 0.18, L * 0.10, 0.34), (L * 0.10, L * 0.40, 0.44)]
    shaft = revolve("shaft", [(-L * 0.62, 0.07), (-L * 0.5, 0.07), (-L * 0.46, 0.12), (L * 0.40, 0.12), (L * 0.44, 0.07), (L * 0.66, 0.07)], ms, n=36); shaft.parent = rot
    rng = random.Random(5); rows_total = 0
    for (x0, x1, r) in steps:
        drum = revolve("drum", [(x0, 0.1), (x0 + 0.01, r), (x1 - 0.01, r), (x1, 0.1)], ms, n=64, close=True); drum.parent = rot
        nrow = int((x1 - x0) / 0.085); nb = int(r * 330)
        bm = bmesh.new()
        for row in range(nrow):
            x = x0 + 0.05 + row * (x1 - x0 - 0.07) / max(nrow - 1, 1); h = 0.06 + 0.0035 * rows_total + 0.012 * (row / max(nrow - 1, 1)); rows_total += 1
            tw = math.radians(rng.choice([34, 38]))
            for i in range(nb):
                a = 2 * math.pi * i / nb; ca, sa = math.cos(a), math.sin(a)
                ax = V((0, ca, sa)); tg = V((0, -sa, ca)); w = 2 * math.pi * r / nb * 0.62
                p0 = V((x, 0, 0)) + ax * r; p1 = p0 + ax * h
                dx = V((math.sin(tw), 0, 0)) * 0.017
                pts = [p0 - tg * w / 2 - dx, p0 + tg * w / 2 + dx, p1 + tg * w / 2 + dx, p1 - tg * w / 2 - dx]
                bm.faces.new([bm.verts.new(q) for q in pts])
        o = finish("blades", bm, [ms], smooth=False); o.parent = rot
    # casing: lower half always; upper half hovering above when opened
    def cas(sign, lift):
        rr = 0.56; rings = []
        for x, r in ((-L * 0.5, 0.50), (-L * 0.47, rr), (L * 0.47, rr), (L * 0.5, 0.50)):
            rings.append([V((x, r * math.cos(math.pi * j / 24), sign * r * math.sin(math.pi * j / 24) + lift)) for j in range(25)])
        o = loft(f"casing{sign}", rings, [mi], closed=False, crease=60.0); return o
    low = cas(-1, 0.0); low.parent = root
    # flanges + bolts along the split
    for sx in (-1, 1):
        fl = box("flange", (0, sx * 0.575, 0.0), (L * 0.98, 0.07, 0.04), mi); fl.parent = root
        for i in range(30):
            b = tube("bolt", (-L * 0.46 + i * L * 0.92 / 29, sx * 0.575, 0.02), (-L * 0.46 + i * L * 0.92 / 29, sx * 0.575, 0.075), 0.018, ms, n=6); b.parent = root
    if opened:
        up = cas(1, 0.9); up.parent = root; up.rotation_euler = (math.radians(0), 0, 0)
    else:
        up = cas(1, 0.0); up.parent = root
    # bearings, steam pipes, exhaust trunk
    for sx in (-1, 1):
        br = box("bearing", (sx * L * 0.56, 0, -0.18), (0.30, 0.32, 0.42), red, bevel=0.03); br.parent = root
        cap = tube("brg_cap", (sx * L * 0.56, 0, 0.03), (sx * L * 0.56, 0, 0.1), 0.15, mb, n=24); cap.parent = root
    pipe = tube("steam_in", (-L * 0.30, 0, 0.5), (-L * 0.30, 0, 1.9), 0.10, mi, n=24); pipe.parent = root
    pipe2 = tube("steam_h", (-L * 0.30, 0, 1.9), (-L * 0.9, 0, 1.9), 0.10, mi, n=24); pipe2.parent = root
    for z in (0.7, 1.1, 1.5):
        cl = tube("clamp", (-L * 0.30, 0, z), (-L * 0.30, 0, z + 0.05), 0.135, mb, n=24); cl.parent = root
    ex = tube("exhaust", (L * 0.4, 0, -0.2), (L * 0.4, 0, -1.2), 0.30, mi, n=28); ex.parent = root
    base = box("bed", (0, 0, -0.62), (L * 0.95, 1.5, 0.12), mi, bevel=0.02); base.parent = root
    return root, rot

# ---------- stopwatch + telescope ----------
def dial_image(path, size=1024, secs=60):
    from PIL import Image, ImageDraw, ImageFont
    im = Image.new("RGB", (size, size), (246, 242, 230)); d = ImageDraw.Draw(im); c = size // 2
    for i in range(secs * 2):
        a = 2 * math.pi * i / (secs * 2) - math.pi / 2; major = i % 10 == 0; mid = i % 2 == 0
        r0 = c * (0.80 if major else 0.86 if mid else 0.90); r1 = c * 0.94
        d.line([(c + math.cos(a) * r0, c + math.sin(a) * r0), (c + math.cos(a) * r1, c + math.sin(a) * r1)], fill=(20, 20, 20), width=(10 if major else 5 if mid else 3))
    try: f = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf", size // 11)
    except Exception: f = ImageFont.load_default()
    for k in range(0, secs, 5):
        a = 2 * math.pi * k / secs - math.pi / 2; r = c * 0.66; t = str(k if k else secs)
        tw = d.textlength(t, font=f); d.text((c + math.cos(a) * r - tw / 2, c + math.sin(a) * r - size / 22), t, fill=(20, 20, 20), font=f)
    d.ellipse([c - size * 0.11, c * 1.38 - size * 0.11, c + size * 0.11, c * 1.38 + size * 0.11], outline=(60, 60, 60), width=4)
    im.save(path); return path

def stopwatch(r=0.04, tag="", tex="/tmp/dial.png"):
    """Victorian pocket stopwatch, axis +z up = face direction +y. origin at the centre of the case; hands = (sec, min) empties to rotate about y"""
    root = bpy.data.objects.new("stopwatch", None); bpy.context.scene.collection.objects.link(root)
    mb_ = mat("watchcase", "#d8d3c4", 0.18, metal=1.0, coat=0.2, tag=tag); dial = bpy.data.materials.new("dial" + tag); dial.use_nodes = True
    nt = dial.node_tree; b = nt.nodes["Principled BSDF"]; t = nt.nodes.new("ShaderNodeTexImage"); t.image = bpy.data.images.load(dial_image(tex)); nt.links.new(t.outputs["Color"], b.inputs["Base Color"]); b.inputs["Roughness"].default_value = 0.5
    # case: a rounded disc along y
    case = revolve("case", [(-r * 0.40, 0.0), (-r * 0.38, r * 0.80), (-r * 0.30, r * 1.0), (r * 0.26, r * 1.0), (r * 0.36, r * 0.95), (r * 0.36, r * 0.86)], mb_, axis="y", n=64); case.parent = root
    face = revolve("face", [(r * 0.27, 0.0), (r * 0.27, r * 0.86)], dial, axis="y", n=64); face.parent = root
    # uv for the dial: planar projection in x/z
    for o in (face,):
        me = o.data; uv = me.uv_layers.new(name="uv")
        for loop in me.loops: v = me.vertices[loop.vertex_index].co; uv.data[loop.index].uv = (0.5 + v.x / (2 * r * 0.86), 0.5 + v.z / (2 * r * 0.86))
    glass = revolve("glass", [(r * 0.30, 0.0), (r * 0.36, r * 0.55), (r * 0.40, r * 0.88)], mat("watchglass", "#ffffff", 0.02, glass=True, alpha=0.10, tag=tag), axis="y", n=64); glass.parent = root
    bezel = revolve("bezel", [(r * 0.24, r * 0.84), (r * 0.36, r * 0.86), (r * 0.40, r * 0.97), (r * 0.30, r * 1.02)], mb_, axis="y", n=64); bezel.parent = root
    stem = tube("crown_stem", (0, 0, r * 1.0), (0, 0, r * 1.32), r * 0.14, mb_, n=24); stem.parent = root
    crown = revolve("crown", [(r * 1.28, 0.0), (r * 1.30, r * 0.26), (r * 1.56, r * 0.26), (r * 1.58, 0.0)], mb_, axis="z", n=28, close=True); crown.parent = root
    ring = revolve("ring", [(r * 0.0, r * 0.34), (r * 0.0, r * 0.36)], mb_, axis="y", n=3); ring.parent = root
    hm = mat("hand", "#101010", 0.4, tag=tag); hr = mat("handred", "#b3201c", 0.4, tag=tag)
    s = bpy.data.objects.new("sechand", None); bpy.context.scene.collection.objects.link(s); s.parent = root; s.location = (0, r * 0.36, 0)
    sec = box("sec", (0, 0, r * 0.38), (r * 0.014, r * 0.01, r * 0.86), hr); sec.parent = s
    m_ = bpy.data.objects.new("minhand", None); bpy.context.scene.collection.objects.link(m_); m_.parent = root; m_.location = (0, r * 0.33, r * 1.38 * 0.0)
    mh = box("min", (0, 0, r * 0.2), (r * 0.03, r * 0.01, r * 0.5), hm); mh.parent = m_
    return root, s, m_

def telescope(L_closed=0.38, ext=1.0, tag=""):
    """brass naval telescope with leather grip, drawn out by `ext` (0 closed .. 1 fully drawn). axis +x, eyepiece at x=0 end, objective forward"""
    root = bpy.data.objects.new("telescope", None); bpy.context.scene.collection.objects.link(root)
    mbr = brass(tag); lth = mat("leather", "#3a2417", 0.55, tag=tag); lens = mat("lens", "#9fb6c8", 0.02, glass=True, tag=tag)
    segs = [(0.0, 0.17, 0.014), (0.17, 0.17, 0.018), (0.17, 0.17, 0.022)]
    x = 0.0; xs = []
    eye = revolve("eyepiece", [(-0.03, 0.010), (-0.02, 0.016), (0.0, 0.016), (0.0, 0.012), (0.05, 0.012), (0.06, 0.016), (0.12, 0.016)], mbr, n=32, close=False); eye.parent = root
    cur = 0.10
    for i, r in enumerate((0.019, 0.024, 0.029)):
        off = 0.20 * ext * (i + 1) ** 0.0 if False else 0.0
        L = 0.20; s = tube(f"seg{i}", (cur, 0, 0), (cur + L, 0, 0), r, mbr, n=32); s.parent = root
        band = tube(f"band{i}", (cur + L - 0.01, 0, 0), (cur + L + 0.005, 0, 0), r * 1.08, mbr, n=32); band.parent = root
        cur += L * (0.5 + 0.5 * ext) if i < 2 else L * 0.0
    L = 0.26; barrel = tube("barrel", (cur, 0, 0), (cur + L, 0, 0), 0.034, lth, n=40, r2=0.040); barrel.parent = root
    hood = revolve("hood", [(cur + L, 0.040), (cur + L + 0.05, 0.046), (cur + L + 0.06, 0.046)], mbr, n=40); hood.parent = root
    lens_ = revolve("objective", [(cur + L + 0.005, 0.0), (cur + L + 0.02, 0.038)], lens, n=40); lens_.parent = root
    for k in range(3):
        rb = tube("ring", (cur + 0.04 + k * 0.08, 0, 0), (cur + 0.055 + k * 0.08, 0, 0), 0.0385 + 0.0013 * k, mbr, n=40); rb.parent = root
    return root
