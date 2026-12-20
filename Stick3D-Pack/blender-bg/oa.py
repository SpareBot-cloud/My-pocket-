# Once Animated - realistic Blender library: materials, props, stickman, sky, render. Used by shots.py
import bpy, math, sys, os, random
from mathutils import Vector
FACES = os.path.join(os.path.dirname(os.path.abspath(__file__)), "faces")
random.seed(7)
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene; sc.render.fps = 30; sc.frame_start, sc.frame_end = 0, 299
def lin(h): return tuple((int(h[i:i + 2], 16) / 255) ** 2.2 for i in (1, 3, 5)) + (1,)
def mat(name, color, rough=0.8, metal=0.0, noise=0.0, nscale=30.0, bump=0.0, color2=None):
    if name in bpy.data.materials: return bpy.data.materials[name]
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; bs = nt.nodes["Principled BSDF"]
    bs.inputs["Base Color"].default_value = lin(color); bs.inputs["Roughness"].default_value = rough; bs.inputs["Metallic"].default_value = metal
    if noise > 0 or color2:
        tc = nt.nodes.new("ShaderNodeTexCoord"); n = nt.nodes.new("ShaderNodeTexNoise"); n.inputs["Scale"].default_value = nscale; n.inputs["Detail"].default_value = 10
        nt.links.new(tc.outputs["Object"], n.inputs["Vector"])
        r = nt.nodes.new("ShaderNodeValToRGB"); c2 = lin(color2) if color2 else tuple(min(1, v * (1 + noise)) for v in lin(color)[:3]) + (1,)
        r.color_ramp.elements[0].color = lin(color) if color2 else tuple(v * (1 - noise) for v in lin(color)[:3]) + (1,); r.color_ramp.elements[1].color = c2
        nt.links.new(n.outputs["Fac"], r.inputs["Fac"]); nt.links.new(r.outputs["Color"], bs.inputs["Base Color"])
        if bump > 0:
            bp = nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = bump; nt.links.new(n.outputs["Fac"], bp.inputs["Height"]); nt.links.new(bp.outputs["Normal"], bs.inputs["Normal"])
    return m
def ink_mat():
    if "ink" in bpy.data.materials: return bpy.data.materials["ink"]
    m = bpy.data.materials.new("ink"); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear()
    o = nt.nodes.new("ShaderNodeOutputMaterial"); em = nt.nodes.new("ShaderNodeEmission"); em.inputs["Color"].default_value = (0.006, 0.005, 0.004, 1)
    nt.links.new(em.outputs[0], o.inputs["Surface"]); return m
INKQ = []
def put(ob, m, smooth=True, bevel=0.0, ink=0.0, parent=None):
    ob.data.materials.append(m)
    if ink: INKQ.append((ob, ink))
    if smooth and hasattr(ob.data, "polygons"):
        for p in ob.data.polygons: p.use_smooth = True
    if bevel: b = ob.modifiers.new("bev", "BEVEL"); b.width = bevel; b.segments = 3; ob.modifiers.move(len(ob.modifiers) - 1, 0)
    if parent: ob.parent = parent
    return ob
def sphere(loc, r, m, **k): bpy.ops.mesh.primitive_uv_sphere_add(radius=r, location=loc, segments=48, ring_count=32); return put(bpy.context.object, m, **k)
def cyl(loc, r, h, m, rot=(0, 0, 0), r2=None, verts=24, **k):
    if r2 is None: bpy.ops.mesh.primitive_cylinder_add(radius=r, depth=h, location=loc, rotation=rot, vertices=verts)
    else: bpy.ops.mesh.primitive_cone_add(radius1=r2, radius2=r, depth=h, location=loc, rotation=rot, vertices=verts)
    return put(bpy.context.object, m, smooth=k.pop("smooth", False), **k)
def box(loc, s, m, rot=(0, 0, 0), **k):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc, rotation=rot); o = bpy.context.object; o.scale = s; bpy.ops.object.transform_apply(scale=True)
    return put(o, m, smooth=False, **k)
def empty(loc=(0, 0, 0), parent=None):
    o = bpy.data.objects.new("e", None); sc.collection.objects.link(o); o.location = loc
    if parent: o.parent = parent
    return o
def capsule(loc, r, h, m, **k):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=r, location=loc, segments=32, ring_count=20); o = bpy.context.object
    for v in o.data.vertices: v.co.z += h / 2 if v.co.z > 0 else -h / 2
    return put(o, m, **k)

# ---------- stickman (our channel's proportions: head ~1/3, torso ~head, thin legs) ----------
H = 1.95
def person(root_loc, scale=1.0, coatc="#1f8f8f", capc="#1c2a6a", mood="smile", cap=True, rotz=0.0):
    root = empty(root_loc); root.scale = (scale,) * 3
    hr = H * 0.15; legL = H * 0.33; torsoH = H * 0.30; tw = H * 0.085
    coat = mat("coat" + coatc, coatc, 0.85, noise=0.15, nscale=80, bump=0.1)
    for s in (-1, 1):
        hip = empty((s * tw * 0.45, 0, legL), root)
        cyl((0, 0, -legL / 2), H * 0.014, legL, mat("pants", "#26201a", 0.9), ink=0.012, parent=hip, smooth=True)
        box((0, -H * 0.025, -legL + H * 0.025), (H * 0.06, H * 0.10, H * 0.05), mat("boot", "#3a2616", 0.5), bevel=0.02, ink=0.01, parent=hip)
    box((0, 0, legL + torsoH * 0.5), (tw * 2.0, tw * 1.2, torsoH * 1.0), coat, bevel=tw * 0.45, ink=0.026, parent=root).modifiers["bev"].segments = 6
    for s in (-1, 1):
        sh = empty((s * tw * 1.3, 0, legL + torsoH * 0.9), root); sh.rotation_euler = (0, s * 0.12, 0)
        cyl((0, 0, -H * 0.13), H * 0.02, H * 0.26, coat, ink=0.012, parent=sh, smooth=True); sphere((0, 0, -H * 0.27), H * 0.035, mat("glove", "#f4f4f2", 0.6), ink=0.008, parent=sh)
    head = empty((0, 0, legL + torsoH + hr * 0.85), root)
    sphere((0, 0, 0), hr, mat("headw", "#f7f6f2", 0.5), ink=0.03, parent=head)
    img = bpy.data.images.load(os.path.join(FACES, mood + ".png"), check_existing=True)
    fm = bpy.data.materials.new("face" + mood); fm.use_nodes = True; n2 = fm.node_tree; b3 = n2.nodes["Principled BSDF"]; ti = n2.nodes.new("ShaderNodeTexImage"); ti.image = img; ti.extension = "CLIP"
    n2.links.new(ti.outputs["Color"], b3.inputs["Base Color"]); n2.links.new(ti.outputs["Alpha"], b3.inputs["Alpha"]); b3.inputs["Roughness"].default_value = 0.5
    bpy.ops.mesh.primitive_uv_sphere_add(radius=hr * 1.004, segments=48, ring_count=32); f = bpy.context.object; f.data.materials.append(fm); f.parent = head
    for p in f.data.polygons: p.use_smooth = True
    uv = f.data.uv_layers.active.data
    for loop in f.data.loops:
        co = f.data.vertices[loop.vertex_index].co; uv[loop.index].uv = (co.x / (hr * 1.6) + 0.5, co.z / (hr * 1.6) + 0.5) if co.y < 0 else (5, 5)
    cap_m = mat("cap" + capc, capc, 0.8, noise=0.2, nscale=70, bump=0.2)
    if cap: cyl((0, 0, hr * 0.78), hr * 1.02, hr * 0.55, cap_m, r2=hr * 0.9, ink=0.01, parent=head, smooth=True)
    if cap: cyl((0, -hr * 0.46, hr * 0.58), hr * 0.78, hr * 0.06, mat("visor", "#12121c", 0.3), rot=(0.25, 0, 0), ink=0.008, parent=head).scale.y = 0.6
    return root

def finish_person(root, rotz=0.0):
    root.rotation_euler.z = rotz
# ---------- shells (ink outline) ----------
def make_shells():
    bpy.context.view_layer.update(); im = ink_mat()
    for ob, t in INKQ:
        d = ob.dimensions; c = ob.copy(); c.data = ob.data.copy(); c.data.materials.clear(); c.data.materials.append(im); c.name = "shell"
        for k in list(c.modifiers):
            if k.type not in ("BEVEL",): c.modifiers.remove(k)
        c.scale = tuple(ob.scale[i] * ((d[i] + 2 * t / max(ob.matrix_world.to_scale()[i], 1e-6)) / d[i] if d[i] > 1e-6 else 1) for i in range(3))
        (ob.users_collection[0] if ob.users_collection else sc.collection).objects.link(c); c.parent = ob.parent; c.matrix_parent_inverse = ob.matrix_parent_inverse.copy()
        c.location = ob.location + Vector((0, 2.6 * t, 0)); c.rotation_euler = ob.rotation_euler
    INKQ.clear()
# ---------- sky: blue top, warm horizon ----------
def sky(top=(0.22, 0.45, 1.0), warm=(2.0, 0.95, 0.3), elev=3, az=190, sun=4.0, suncol=(1.0, 0.72, 0.42), strength=1.0, band=0.55):
    w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True; nt = w.node_tree; bg = nt.nodes["Background"]
    sk = nt.nodes.new("ShaderNodeTexSky"); sk.sky_type = "MULTIPLE_SCATTERING"; sk.sun_elevation = math.radians(elev); sk.sun_rotation = math.radians(az)
    tcw = nt.nodes.new("ShaderNodeTexCoord"); sep = nt.nodes.new("ShaderNodeSeparateXYZ"); rmp = nt.nodes.new("ShaderNodeValToRGB"); mxw = nt.nodes.new("ShaderNodeMix"); mxw.data_type = "RGBA"
    nt.links.new(tcw.outputs["Object"], sep.inputs[0]); nt.links.new(sep.outputs["Z"], rmp.inputs["Fac"])
    rmp.color_ramp.elements[0].position = 0.02; rmp.color_ramp.elements[0].color = (1, 1, 1, 1); rmp.color_ramp.elements[1].position = band; rmp.color_ramp.elements[1].color = (0, 0, 0, 1)
    mxw.inputs[6].default_value = top + (1,); mxw.inputs[7].default_value = warm + (1,)
    nt.links.new(rmp.outputs[0], mxw.inputs[0]); nt.links.new(mxw.outputs[2], bg.inputs[0]); bg.inputs[1].default_value = strength
    bpy.ops.object.light_add(type="SUN"); s = bpy.context.object; s.rotation_euler = Vector(sk.sun_direction).to_track_quat("Z", "Y").to_euler()
    s.data.energy = sun; s.data.angle = math.radians(2.5); s.data.color = suncol
    return s
def flat_world(color, strength=0.4):
    w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True; w.node_tree.nodes["Background"].inputs[0].default_value = lin(color); w.node_tree.nodes["Background"].inputs[1].default_value = strength
def area(loc, tgt, energy, size=3.0, color=(1, 0.9, 0.8)):
    bpy.ops.object.light_add(type="AREA", location=loc); a = bpy.context.object; a.data.energy = energy; a.data.size = size; a.data.color = color
    a.rotation_euler = (Vector(tgt) - Vector(loc)).to_track_quat("-Z", "Y").to_euler(); return a
def point(loc, energy, color=(1, 0.8, 0.5), r=0.1):
    bpy.ops.object.light_add(type="POINT", location=loc); a = bpy.context.object; a.data.energy = energy; a.data.color = color; a.data.shadow_soft_size = r; return a
# ---------- camera + render ----------
def camera(loc, tgt, lens=24, fstop=3.2, focus=None):
    cd = bpy.data.cameras.new("cam"); cd.lens = lens; cd.sensor_fit = "HORIZONTAL"; cd.sensor_width = 36
    cam = bpy.data.objects.new("cam", cd); sc.collection.objects.link(cam); sc.camera = cam; cam.location = Vector(loc)
    cam.rotation_euler = (Vector(tgt) - cam.location).to_track_quat("-Z", "Y").to_euler()
    cd.dof.use_dof = True; cd.dof.focus_distance = focus or (Vector(tgt) - cam.location).length; cd.dof.aperture_fstop = fstop
def render(out, pct=100, samples=64, exposure=0.0):
    make_shells(); r = sc.render; r.engine = "CYCLES"; r.resolution_x = 720; r.resolution_y = 1280; r.resolution_percentage = pct; r.filepath = out; r.image_settings.file_format = "PNG"
    c = sc.cycles; c.device = "CPU"; c.samples = samples; c.use_denoising = True; c.denoiser = "OPENIMAGEDENOISE"; c.max_bounces = 5
    sc.view_settings.view_transform = "AgX"; sc.view_settings.look = "AgX - Punchy"; sc.view_settings.exposure = exposure
    bpy.ops.render.render(write_still=True); print("done", out)
# ---------- reusable props ----------
def tex_mat(name, kind, c1, c2, scale=1.0):
    """procedural floor/wall materials: wood, tile, marble, plaster, cobble"""
    if name in bpy.data.materials: return bpy.data.materials[name]
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; bs = nt.nodes["Principled BSDF"]; tc = nt.nodes.new("ShaderNodeTexCoord")
    if kind == "wood":
        wv = nt.nodes.new("ShaderNodeTexWave"); wv.wave_type = "BANDS"; wv.bands_direction = "X"; wv.inputs["Scale"].default_value = 6 * scale; wv.inputs["Distortion"].default_value = 6; wv.inputs["Detail"].default_value = 4
        nt.links.new(tc.outputs["Object"], wv.inputs["Vector"]); fac = wv.outputs["Fac"]; rough = 0.45; bump = 0.15
    elif kind == "tile":
        bt = nt.nodes.new("ShaderNodeTexChecker"); bt.inputs["Scale"].default_value = 3 * scale; nt.links.new(tc.outputs["Object"], bt.inputs["Vector"]); fac = bt.outputs["Fac"]; rough = 0.25; bump = 0.0
    elif kind == "cobble":
        vo = nt.nodes.new("ShaderNodeTexVoronoi"); vo.inputs["Scale"].default_value = 5 * scale; vo.feature = "F1"; nt.links.new(tc.outputs["Object"], vo.inputs["Vector"]); fac = vo.outputs["Distance"]; rough = 0.9; bump = 1.0
    else:
        n = nt.nodes.new("ShaderNodeTexNoise"); n.inputs["Scale"].default_value = 4 * scale; n.inputs["Detail"].default_value = 12; nt.links.new(tc.outputs["Object"], n.inputs["Vector"]); fac = n.outputs["Fac"]; rough = 0.6 if kind == "marble" else 0.95; bump = 0.05 if kind == "marble" else 0.25
    r = nt.nodes.new("ShaderNodeValToRGB"); r.color_ramp.elements[0].color = lin(c1); r.color_ramp.elements[1].color = lin(c2); nt.links.new(fac, r.inputs["Fac"]); nt.links.new(r.outputs["Color"], bs.inputs["Base Color"]); bs.inputs["Roughness"].default_value = rough
    if bump > 0:
        bp = nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = bump; nt.links.new(fac, bp.inputs["Height"]); nt.links.new(bp.outputs["Normal"], bs.inputs["Normal"])
    return m
def floor(m, w=40, d=40, loc=(0, 0, 0)):
    bpy.ops.mesh.primitive_plane_add(size=1, location=loc); o = bpy.context.object; o.scale = (w, d, 1); bpy.ops.object.transform_apply(scale=True); return put(o, m, smooth=False)
def chair(x, y, rotz=0.0, wood="#6a3f22", seat="#8a1c24", h=0.95):
    e = empty((x, y, 0)); e.rotation_euler.z = rotz; wm = mat("chw" + wood, wood, 0.45, noise=0.3, nscale=30, bump=0.3)
    for sx in (-1, 1):
        for sy in (-1, 1): box((sx * 0.2, sy * 0.2, 0.22), (0.05, 0.05, 0.44), wm, bevel=0.01, parent=e)
    box((0, 0, 0.46), (0.5, 0.5, 0.06), mat("chs" + seat, seat, 0.8, noise=0.2, nscale=80, bump=0.2), bevel=0.02, parent=e)
    for sx in (-1, 1): box((sx * 0.2, 0.22, 0.46 + (h - 0.46) / 2), (0.05, 0.05, h - 0.46), wm, bevel=0.01, parent=e)
    box((0, 0.22, h - 0.12), (0.45, 0.04, 0.22), wm, bevel=0.012, parent=e); box((0, 0.22, h - 0.4), (0.45, 0.04, 0.08), wm, bevel=0.012, parent=e); return e
def table(x, y, w=1.6, d=0.9, h=0.75, wood="#7a4a28", rotz=0.0):
    e = empty((x, y, 0)); e.rotation_euler.z = rotz; wm = mat("tbw" + wood, wood, 0.4, noise=0.35, nscale=25, bump=0.35)
    box((0, 0, h), (w, d, 0.06), wm, bevel=0.015, parent=e)
    for sx in (-1, 1):
        for sy in (-1, 1): box((sx * (w / 2 - 0.07), sy * (d / 2 - 0.07), h / 2), (0.07, 0.07, h), wm, bevel=0.01, parent=e)
    return e
def crown(loc, s=1.0):
    e = empty(loc); e.scale = (s,) * 3; g = mat("gold", "#d9a62a", 0.22, 1.0)
    cyl((0, 0, 0.07), 0.17, 0.14, g, r2=0.15, parent=e, smooth=True)
    for k in range(8):
        a = k * math.pi / 4; cyl((math.cos(a) * 0.15, math.sin(a) * 0.15, 0.2), 0.0, 0.14, g, r2=0.03, parent=e); sphere((math.cos(a) * 0.15, math.sin(a) * 0.15, 0.28), 0.022, mat("pearl", "#f6f2ea", 0.2, 0.1), parent=e)
    for k, c in enumerate(("#c01830", "#1840c0", "#18a050")):
        a = k * 2.1; sphere((math.cos(a) * 0.17, math.sin(a) * 0.17, 0.08), 0.03, mat("gem" + c, c, 0.05, 0.0), parent=e)
    return e
def column(x, y, h=4.5, r=0.3, m=None):
    m = m or tex_mat("marble", "marble", "#d8d0c0", "#f2ece0", 2)
    cyl((x, y, h / 2), r, h, m, r2=r * 1.06, smooth=True); box((x, y, 0.12), (r * 2.8, r * 2.8, 0.24), m, bevel=0.03); box((x, y, h + 0.12), (r * 2.8, r * 2.8, 0.24), m, bevel=0.03)
def tree(x, y, s=1.0, leaf="#3f7a2a"):
    e = empty((x, y, 0)); e.scale = (s,) * 3; cyl((0, 0, 1.2), 0.18, 2.4, mat("bark", "#5a4028", 0.95, noise=0.4, nscale=30, bump=0.8), r2=0.28, parent=e, smooth=True)
    for (dx, dy, dz, r) in [(0, 0, 3.4, 1.5), (0.9, -0.3, 2.8, 1.0), (-0.9, 0.2, 2.9, 1.1), (0.2, 0.3, 4.2, 1.0)]:
        bpy.ops.mesh.primitive_ico_sphere_add(radius=r, subdivisions=4, location=(dx, dy, dz)); o = bpy.context.object
        d = o.modifiers.new("d", "DISPLACE"); t = bpy.data.textures.new("tn", "CLOUDS"); t.noise_scale = 0.5; d.texture = t; d.strength = 0.35
        put(o, mat("leaf" + leaf, leaf, 0.85, noise=0.5, nscale=10, bump=0.5), parent=e)
def hill(x, y, sx, sy, sz, c="#9a8a64"):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=1, location=(x, y, 0), segments=48, ring_count=24); h = bpy.context.object; h.scale = (sx, sy, sz)
    put(h, mat("hill" + c, c, 1.0, noise=0.3, nscale=3, color2="#b8a878"))
def window(x, y, z, w=1.2, h=1.8, axis="y", glow=None):
    gl = mat("glass" + str(glow), "#2c3a4a", 0.05, 0.0) if not glow else mat("glow" + glow, glow, 1.0)
    if glow:
        gl.node_tree.nodes["Principled BSDF"].inputs["Emission Color"].default_value = lin(glow); gl.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = 6.0
    fr = mat("wframe", "#e8e2d4", 0.6)
    s = (w, 0.05, h) if axis == "y" else (0.05, w, h)
    box((x, y, z), s, gl); k = 0.07
    for dx, dz, sx2, sz2 in [(0, h / 2, w + k, k), (0, -h / 2, w + k, k), (-w / 2, 0, k, h), (w / 2, 0, k, h), (0, 0, k * 0.6, h)]:
        box((x + (dx if axis == "y" else 0), y + (dx if axis != "y" else 0), z + dz), (sx2, 0.08, sz2) if axis == "y" else (0.08, sx2, sz2), fr)
