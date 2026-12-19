# Once Animated - reel 3D look v3, built and rendered with Blender (bpy). Usage: python -I scene.py out_dir start end [res_pct] [samples]
import bpy, bmesh, math, sys, os, random
from mathutils import Vector
OUT, F0, F1 = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
PCT = int(sys.argv[4]) if len(sys.argv) > 4 else 100; SAMPLES = int(sys.argv[5]) if len(sys.argv) > 5 else 16
VT, LK, EXP = os.environ.get('VT', 'AgX'), os.environ.get('LK', 'AgX - Punchy'), float(os.environ.get('EXP', '0'))
FACES = os.path.join(os.path.dirname(os.path.abspath(__file__)), "faces")
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene; sc.render.fps = 30; sc.frame_start, sc.frame_end = 0, 299
def B(x, y, z): return (x, -z, y)  # three.js coords -> blender
# ---------- materials ----------
def mat(name, color, rough=0.8, metal=0.0, noise=0.0, nscale=30.0, bump=0.0, emit=None, emit_s=0.0):
    if name in bpy.data.materials: return bpy.data.materials[name]
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; bs = nt.nodes["Principled BSDF"]
    c = tuple(int(color[i:i + 2], 16) / 255 for i in (1, 3, 5)); lin = tuple(v ** 2.2 for v in c) + (1,)
    bs.inputs["Base Color"].default_value = lin; bs.inputs["Roughness"].default_value = rough; bs.inputs["Metallic"].default_value = metal
    if noise > 0:
        n = nt.nodes.new("ShaderNodeTexNoise"); n.inputs["Scale"].default_value = nscale; n.inputs["Detail"].default_value = 8
        r = nt.nodes.new("ShaderNodeValToRGB"); r.color_ramp.elements[0].color = tuple(v * (1 - noise) for v in lin[:3]) + (1,); r.color_ramp.elements[1].color = tuple(min(1, v * (1 + noise)) for v in lin[:3]) + (1,)
        nt.links.new(n.outputs["Fac"], r.inputs["Fac"]); nt.links.new(r.outputs["Color"], bs.inputs["Base Color"])
        if bump > 0:
            bp = nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = bump; nt.links.new(n.outputs["Fac"], bp.inputs["Height"]); nt.links.new(bp.outputs["Normal"], bs.inputs["Normal"])
    if emit: bs.inputs["Emission Color"].default_value = tuple(int(emit[i:i + 2], 16) / 255 for i in (1, 3, 5)) + (1,); bs.inputs["Emission Strength"].default_value = emit_s
    return m
def ink_mat():
    if "ink" in bpy.data.materials: return bpy.data.materials["ink"]
    m = bpy.data.materials.new("ink"); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear()
    o = nt.nodes.new("ShaderNodeOutputMaterial"); g = nt.nodes.new("ShaderNodeNewGeometry"); mx = nt.nodes.new("ShaderNodeMixShader")
    tr = nt.nodes.new("ShaderNodeBsdfTransparent"); em = nt.nodes.new("ShaderNodeEmission"); em.inputs["Color"].default_value = (0.006, 0.005, 0.004, 1)
    nt.links.new(g.outputs["Backfacing"], mx.inputs["Fac"]); nt.links.new(tr.outputs[0], mx.inputs[1]); nt.links.new(em.outputs[0], mx.inputs[2]); nt.links.new(mx.outputs[0], o.inputs["Surface"])
    return m
INKC = bpy.data.collections.new("ink"); sc.collection.children.link(INKC)
def outline(ob, th=0.025):
    INKC.objects.link(ob)
def put(ob, m, smooth=True, bevel=0.0, ink=0.0, parent=None):
    ob.data.materials.append(m)
    if smooth and hasattr(ob.data, "polygons"):
        for p in ob.data.polygons: p.use_smooth = True
    if bevel: b = ob.modifiers.new("bev", "BEVEL"); b.width = bevel; b.segments = 3
    if parent: ob.parent = parent
    if ink: outline(ob, ink)
    return ob
def sphere(loc, r, m, **k): bpy.ops.mesh.primitive_uv_sphere_add(radius=r, location=loc, segments=32, ring_count=20); return put(bpy.context.object, m, **k)
def cyl(loc, r, h, m, rot=(0, 0, 0), r2=None, **k):
    if r2 is None: bpy.ops.mesh.primitive_cylinder_add(radius=r, depth=h, location=loc, rotation=rot, vertices=24)
    else: bpy.ops.mesh.primitive_cone_add(radius1=r2, radius2=r, depth=h, location=loc, rotation=rot, vertices=24)
    return put(bpy.context.object, m, smooth=k.pop("smooth", False), **k)
def box(loc, s, m, rot=(0, 0, 0), **k):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc, rotation=rot); o = bpy.context.object; o.scale = s; bpy.ops.object.transform_apply(scale=True)
    return put(o, m, smooth=False, **k)
def empty(loc=(0, 0, 0), parent=None):
    o = bpy.data.objects.new("e", None); sc.collection.objects.link(o); o.location = loc
    if parent: o.parent = parent
    return o
def capsule(loc, r, h, m, sy=1.0, **k):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=r, location=loc, segments=32, ring_count=20); o = bpy.context.object
    for v in o.data.vertices:
        if v.co.z > 0: v.co.z += h / 2
        else: v.co.z -= h / 2
        v.co.y *= sy
    return put(o, m, **k)
# ---------- world: Nishita sky, sun, ground ----------
w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True; nt = w.node_tree; bg = nt.nodes["Background"]
sky = nt.nodes.new("ShaderNodeTexSky"); sky.sky_type = "NISHITA" if "NISHITA" in [e.identifier for e in sky.bl_rna.properties["sky_type"].enum_items] else sky.bl_rna.properties["sky_type"].enum_items[0].identifier
sky.sun_elevation = math.radians(38); sky.sun_rotation = math.radians(150); nt.links.new(sky.outputs[0], bg.inputs[0]); bg.inputs[1].default_value = float(os.environ.get("SKY", "0.3"))
bpy.ops.object.light_add(type="SUN", rotation=(math.radians(52), 0, math.radians(-150 + 180))); sun = bpy.context.object; sun.data.energy = float(os.environ.get("SUN", "3.8")); sun.data.angle = math.radians(4); sun.data.color = (1, 0.95, 0.86)
grass = mat("grass", "#5c9a36", rough=0.95, noise=0.35, nscale=6, bump=0.3); road = mat("road", "#e2d6c0", rough=0.6, noise=0.18, nscale=8, bump=0.25)
bpy.ops.mesh.primitive_plane_add(size=200, location=(0, 0, 0)); put(bpy.context.object, grass, smooth=False)
box((0, 8, 0.01), (14, 26, 0.02), road)
for i in range(-7, 8):
    box((i * 1.0, 8, 0.021), (0.03, 26, 0.004), mat("joint", "#b8ab94", 0.9))
for j in range(-5, 21):
    box((0, j * 1.0, 0.021), (14, 0.03, 0.004), mat("joint", "#b8ab94", 0.9))
# grass tufts as instanced blades (particle system on a scatter plane each side of the road)
bl = mat("blade", "#4f9a2e", rough=0.9, noise=0.3, nscale=3)
bpy.ops.mesh.primitive_cone_add(radius1=0.04, depth=0.3, vertices=4, location=(0, -500, 0.15)); blade = put(bpy.context.object, bl, smooth=False)
for sx in (-1, 1):
    bpy.ops.mesh.primitive_plane_add(size=1, location=(sx * 13.5, 8, 0.0)); pl = bpy.context.object; pl.scale = (12, 40, 1); bpy.ops.object.transform_apply(scale=True); pl.hide_render = False
    pl.data.materials.append(grass); ps = pl.modifiers.new("ps", "PARTICLE_SYSTEM").particle_system.settings
    ps.type = "HAIR"; ps.count = 9000; ps.render_type = "OBJECT"; ps.instance_object = blade; ps.particle_size = 1; ps.size_random = 0.6; ps.use_rotations = True; ps.rotation_mode = "NOR"; ps.phase_factor_random = 2; ps.hair_length = 0.3
    pl.show_instancer_for_render = False
plaster = lambda c: mat("pl" + c, c, rough=0.95, noise=0.15, nscale=25, bump=0.2)
def cottage(x, y, rot, wall="#efe4cc", roof="#9a4a2e", w=4.0):
    e = empty((x, y, 0)); e.rotation_euler.z = rot
    box((0, 0, 1.4), (w, 3, 2.8), plaster(wall), bevel=0.04, parent=e)
    bpy.ops.mesh.primitive_cone_add(vertices=3, radius1=1, depth=1, location=(0, 0, 0)); r = bpy.context.object
    r.rotation_euler = (math.radians(90), 0, 0); r.scale = (w * 0.62, 1.6, 3.4); r.location = (0, 0, 2.8 + 0.78); put(r, mat("roof" + roof, roof, 0.7, noise=0.25, nscale=12, bump=0.5), smooth=False, bevel=0.03, parent=e)
    for sx in (-1, 1):
        box((sx * w * 0.27, -1.52, 1.6), (0.8, 0.06, 0.9), mat("glass", "#2c3a4a", 0.08, 0.3), parent=e); box((sx * w * 0.27, -1.55, 1.6), (0.95, 0.04, 0.08), mat("wf", "#f4f0e6"), parent=e); box((sx * w * 0.27, -1.55, 1.6), (0.08, 0.04, 1.0), mat("wf", "#f4f0e6"), parent=e)
        box((sx * (w / 2 - 0.1), -1.52, 1.4), (0.18, 0.06, 2.8), mat("beam", "#5a3a22", 0.8, noise=0.3, nscale=20), parent=e)
    box((0, -1.52, 0.85), (0.9, 0.06, 1.7), mat("door", "#6a4426", 0.7, noise=0.3, nscale=15, bump=0.3), parent=e)
def tree(x, y, s):
    e = empty((x, y, 0)); e.scale = (s, s, s); cyl((0, 0, 1), 0.14, 2, mat("bark", "#6a4a2e", 0.95, noise=0.3, nscale=20, bump=0.6), r2=0.2, parent=e)
    for (dx, dy, dz, r, c) in [(0, 0, 2.4, 1, "#3f8a2e"), (0.6, -0.3, 2.0, 0.7, "#4e9e38"), (-0.6, -0.2, 2.1, 0.75, "#36782a"), (0.1, 0.1, 2.9, 0.7, "#58a840")]:
        bpy.ops.mesh.primitive_ico_sphere_add(radius=r, subdivisions=3, location=(dx, dy, dz)); o = bpy.context.object
        d = o.modifiers.new("d", "DISPLACE"); t = bpy.data.textures.new("tn", "CLOUDS"); t.noise_scale = 0.35; d.texture = t; d.strength = 0.25
        put(o, mat("leaf" + c, c, 0.85, noise=0.3, nscale=15, bump=0.4), parent=e)
def cloud(x, y, z, s):
    e = empty((x, y, z)); e.scale = (s, s, s)
    for (dx, dz, r) in [(-1.8, 0, 1.1), (-0.7, 0.6, 1.4), (0.6, 0.8, 1.5), (1.8, 0.2, 1.1), (0, -0.1, 1.2)]:
        sphere((dx, 0, dz), r, mat("cloud", "#ffffff", 1.0, emit="#c8d8ee", emit_s=0.4), parent=e)
    return e
def smoke(x, y, s, fire, t0):
    e = empty((x, y, 0)); e.scale = (s, s, s); puffs = []
    for i in range(8):
        o = sphere((0, 0, 0), 0.7, mat("fire" if (fire and i < 3) else "smoke%d" % (i % 2), "#ff8a1a" if (fire and i < 3) else ("#8a8070" if i % 2 else "#a09684"), 1, emit="#ff6a00" if (fire and i < 3) else None, emit_s=6 if (fire and i < 3) else 0), parent=e); puffs.append((o, i))
    return puffs, t0

# ---------- Rome: temple, columns, cypresses, banners ----------
marble = mat("marble", "#efe8dc", 0.45, noise=0.12, nscale=5, bump=0.1)
def column(x, y, h=6.0, r=0.38):
    cyl((x, y, h / 2), r, h, marble, r2=r * 1.08, bevel=0.0, smooth=True); box((x, y, 0.15), (r * 2.8, r * 2.8, 0.3), marble, bevel=0.04); box((x, y, h + 0.15), (r * 2.8, r * 2.8, 0.3), marble, bevel=0.04)
def temple(x, y, w=12.0, h=6.0, n=6):
    box((x, y, 0.3), (w + 1.5, 5, 0.6), marble, bevel=0.05); box((x, y + 1.5, 0.9 + h / 2), (w, 2, h), mat("cella", "#d8ccb4", 0.8, noise=0.15, nscale=10))
    for i in range(n): column(x - w / 2 + 0.6 + i * (w - 1.2) / (n - 1), y - 1.6, h)
    box((x, y - 0.2, 0.6 + h + 0.55), (w + 1, 4.4, 0.8), marble, bevel=0.05)
    bpy.ops.mesh.primitive_cone_add(vertices=3, radius1=1, depth=1); r = bpy.context.object; r.rotation_euler = (math.radians(90), 0, 0); r.scale = (w * 0.58, 1.6, 4.6); r.location = (x, y - 0.2, 0.6 + h + 0.95 + 0.78); put(r, mat("roofT", "#b8603a", 0.7, noise=0.25, nscale=12, bump=0.4), smooth=False, bevel=0.03)
    for k, bx in enumerate((x - w * 0.33, x + w * 0.33)):
        box((bx, y - 2.75, 0.6 + h * 0.55), (1.2, 0.04, h * 0.7), mat("banner", "#a3192a", 0.9, noise=0.3, nscale=40, bump=0.3)); box((bx, y - 2.78, 0.6 + h * 0.6), (0.6, 0.02, 0.6), mat("gold", "#e0b040", 0.3, 0.8))
def cypress(x, y, s=1.0):
    cyl((x, y, 0.4 * s), 0.1 * s, 0.8 * s, mat("bark", "#6a4a2e", 0.95), smooth=True)
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.7 * s, location=(x, y, 2.4 * s)); o = bpy.context.object; o.scale = (1, 1, 2.6); d = o.modifiers.new("d", "DISPLACE"); t = bpy.data.textures.new("tc", "CLOUDS"); t.noise_scale = 0.25; d.texture = t; d.strength = 0.15 * s
    put(o, mat("cyp", "#2f6a2a", 0.85, noise=0.3, nscale=15, bump=0.4))
def house(x, y, w, h, c):
    box((x, y, h / 2), (w, 3, h), mat("hs" + c, c, 0.95, noise=0.2, nscale=12, bump=0.2), bevel=0.05)
    bpy.ops.mesh.primitive_cone_add(vertices=4, radius1=1, depth=1, location=(x, y, h + 0.4)); r = bpy.context.object; r.rotation_euler.z = math.pi / 4; r.scale = (w * 0.75, 2.2, 0.8); put(r, mat("roofT", "#b8603a"), smooth=False)
    for k in range(int(w // 1.6)): box((x - w / 2 + 0.9 + k * 1.6, y - 1.52, h * 0.6), (0.5, 0.05, 0.8), mat("win", "#3a2a20", 0.9))
temple(0, 16); house(-11, 13, 4, 4.5, "#e8b878"); house(11.5, 12, 5, 5, "#e8c89a"); house(-15, 22, 5, 6, "#d89a68"); house(16, 23, 4, 5.5, "#f0d0a0")
for (x, y) in [(-6.5, 10), (-8, 13), (7.5, 10.5), (9, 14), (-3.5, 24), (4, 25)]: cypress(x, y, 1.3)
for (x, y) in [(-5.5, 5), (5.5, 5)]: column(x, y, 4.5, 0.3)
podium = box((0, 2.4, 0.45), (2.4, 1.6, 0.9), marble, bevel=0.06); box((0, 1.58, 0.55), (1.6, 0.04, 0.5), mat("banner", "#a3192a"))
coins = []
clouds = [cloud(-14, 60, 17, 3), cloud(8, 70, 21, 3.6), cloud(22, 58, 15, 2.6), cloud(-26, 75, 22, 3.4)]

# ---------- characters ----------
def person(look, h=2.5):
    root = empty(); hr, legL, torsoH, tw = h * 0.15, h * 0.33, h * 0.37, h * 0.095
    coat = mat("coat" + look["coat"], look["coat"], 0.9, noise=0.2, nscale=60, bump=0.15)
    legs = []
    for s in (-1, 1):
        hip = empty((s * tw * 0.5, 0, legL), parent=root); legs.append(hip)
        cyl((0, 0, -legL / 2), h * 0.017, legL, mat("pants" + look.get("pants", "#1c1a18"), look.get("pants", "#1c1a18"), 0.9), ink=0.012, parent=hip, smooth=True)
        box((0, -h * 0.02, -legL + h * 0.035), (h * 0.07, h * 0.11, h * 0.08), mat("boot" + look.get("boots", "#5a3a20"), look.get("boots", "#5a3a20"), 0.45, noise=0.2, nscale=40), bevel=0.03, ink=0.012, parent=hip)
    body = empty((0, 0, 0), parent=root)
    box((0, 0, legL + torsoH * 0.47), (tw * 2.1, tw * 1.25, torsoH * 1.02), coat, bevel=tw * 0.45, ink=0.02, parent=body).modifiers['bev'].segments = 6
    if "trim" in look: box((tw * 0.55, -tw * 0.64, legL + torsoH * 0.5), (tw * 0.35, 0.02, torsoH * 1.0), mat("trim" + look["trim"], look["trim"], 0.8, noise=0.2, nscale=60), rot=(0, 0.35, 0), parent=body)
    if "belt" in look: cyl((0, 0, legL + torsoH * 0.32), tw * 1.1, h * 0.035, mat("belt", look["belt"], 0.4), parent=body).scale.y = 0.74
    if "scarf" in look:
        sm = mat("scarf", look["scarf"], 0.95, noise=0.3, nscale=80, bump=0.4)
        bpy.ops.mesh.primitive_torus_add(major_radius=tw * 0.75, minor_radius=h * 0.035, location=(0, 0, legL + torsoH - h * 0.02)); t = bpy.context.object; t.scale.y = 0.8; put(t, sm, ink=0.012, parent=body)
        box((tw * 0.35, -tw * 0.7, legL + torsoH * 0.55), (h * 0.075, h * 0.03, torsoH * 0.75), sm, rot=(0.08, 0, 0.06), bevel=0.01, ink=0.01, parent=body)
    arms = []
    for s in (-1, 1):
        sh = empty((s * tw * 1.08, 0, legL + torsoH * 0.88), parent=body); arms.append(sh)
        capsule((0, 0, -h * 0.13), h * 0.022, h * 0.22, coat, ink=0.012, parent=sh)
        gl = look.get("glove", "#f4f4f2"); sphere((0, 0, -h * 0.25), h * 0.05, mat("glove" + gl, gl, 0.6), ink=0.012, parent=sh)
    head = empty((0, 0, legL + torsoH + hr * 0.82), parent=body)
    sphere((0, 0, 0), hr, mat("headw", "#f7f6f2", 0.5), ink=0.025, parent=head)
    faces = {}
    for mood in ("smile", "laugh", "shock", "grit"):
        img = bpy.data.images.load(os.path.join(FACES, mood + ".png"), check_existing=True)
        fm = bpy.data.materials.get("face_" + mood)
        if not fm:
            fm = bpy.data.materials.new("face_" + mood); fm.use_nodes = True; nt = fm.node_tree; bs = nt.nodes["Principled BSDF"]; ti = nt.nodes.new("ShaderNodeTexImage"); ti.image = img; ti.extension = "CLIP"
            nt.links.new(ti.outputs["Color"], bs.inputs["Base Color"]); nt.links.new(ti.outputs["Alpha"], bs.inputs["Alpha"]); bs.inputs["Roughness"].default_value = 0.5
        bpy.ops.mesh.primitive_uv_sphere_add(radius=hr * 1.004, segments=48, ring_count=32); f = bpy.context.object; f.data.materials.append(fm); f.parent = head
        for p in f.data.polygons: p.use_smooth = True
        # project UVs from the front (-Y): face image covers x,z in [-hr, hr]
        uv = f.data.uv_layers.active.data
        for loop in f.data.loops:
            co = f.data.vertices[loop.vertex_index].co; uv[loop.index].uv = (co.x / (hr * 1.6) + 0.5, co.z / (hr * 1.6) + 0.5) if co.y < 0 else (5, 5)
        faces[mood] = f
    if "aviator" in look:
        av = mat("av" + look["aviator"], look["aviator"], 0.5, noise=0.25, nscale=30, bump=0.3)
        bpy.ops.mesh.primitive_uv_sphere_add(radius=hr * 1.06, segments=32, ring_count=20); c = bpy.context.object
        bpy.ops.object.mode_set(mode="EDIT"); bpy.ops.mesh.select_all(action="DESELECT"); bpy.ops.object.mode_set(mode="OBJECT")
        for v in c.data.vertices: v.select = v.co.z < hr * 0.15 - v.co.y * 0.25
        bpy.ops.object.mode_set(mode="EDIT"); bpy.ops.mesh.delete(type="VERT"); bpy.ops.object.mode_set(mode="OBJECT")
        put(c, av, ink=0.015, parent=head); sol = c.modifiers.new("th", "SOLIDIFY"); sol.thickness = 0.03; c.modifiers.move(len(c.modifiers) - 1, 0)
        for s in (-1, 1):
            box((s * hr * 0.98, 0.05, -hr * 0.05), (hr * 0.16, hr * 0.42, hr * 0.7), av, bevel=0.03, ink=0.01, parent=head)
            bpy.ops.mesh.primitive_torus_add(major_radius=hr * 0.2, minor_radius=hr * 0.06, location=(s * hr * 0.33, -hr * 0.82, hr * 0.62), rotation=(math.radians(90 - 35), 0, s * 0.25)); put(bpy.context.object, mat("brass", "#c8913a", 0.25, 0.9), ink=0.008, parent=head)
            cyl((s * hr * 0.33, -hr * 0.82, hr * 0.62), hr * 0.18, 0.01, mat("lens", "#7fc8b8", 0.03, 0.2), rot=(math.radians(90 - 35), 0, s * 0.25), parent=head)
    if "peak" in look:
        cyl((0, 0, hr * 0.85), hr * 1.05, hr * 0.5, mat("peak", look["peak"], 0.85, noise=0.2, nscale=60), r2=hr * 0.9, bevel=0.02, ink=0.012, parent=head)
        cyl((0, -hr * 0.42, hr * 0.6), hr * 0.75, hr * 0.06, mat("visor", "#20160e", 0.25), rot=(0.25, 0, 0), ink=0.01, parent=head).scale.y = 0.6
    if "helmet" in look:
        bpy.ops.mesh.primitive_uv_sphere_add(radius=hr * 1.12, segments=32, ring_count=20, location=(0, 0, hr * 0.05)); c = bpy.context.object
        bpy.ops.object.mode_set(mode="EDIT"); bpy.ops.mesh.select_all(action="DESELECT"); bpy.ops.object.mode_set(mode="OBJECT")
        for v in c.data.vertices: v.select = v.co.z < hr * 0.1
        bpy.ops.object.mode_set(mode="EDIT"); bpy.ops.mesh.delete(type="VERT"); bpy.ops.object.mode_set(mode="OBJECT"); put(c, mat("helm" + look["helmet"], look["helmet"], 0.65, noise=0.2, nscale=20, bump=0.2), ink=0.015, parent=head)
    if "crest" in look:
        box((0, 0.02, hr * 1.25), (hr * 0.22, hr * 1.5, hr * 0.5), mat("crest", look["crest"], 0.95, noise=0.35, nscale=90, bump=0.5), bevel=0.05, ink=0.01, parent=head)
    if look.get("laurel"):
        for k in range(14):
            a = math.pi * (0.15 + k * 0.05) if k < 7 else math.pi * (0.85 - (k - 7) * 0.05); bpy.ops.mesh.primitive_uv_sphere_add(radius=hr * 0.14, location=(math.cos(a) * hr * 0.98 * (1 if k < 7 else 1), math.sin(a) * hr * 0.98 * 0 + hr * 0.15 * math.sin(k), hr * 0.45))
            o = bpy.context.object; o.scale = (1, 0.5, 0.45); put(o, mat("leafL", "#3f9a3a", 0.6), parent=head)
    prop = empty((0, -0.05, -h * 0.25), parent=arms[1])
    if look.get("spear"):
        cyl((0, 0, h * 0.25), 0.025, h * 1.1, mat("shaft", "#7a5634", 0.8), parent=prop); cyl((0, 0, h * 0.86), 0.0, 0.25, mat("steelS", "#c8ccd0", 0.25, 0.9), r2=0.06, parent=prop)
    if look.get("gavel"):
        cyl((0, 0, h * 0.1), 0.02, h * 0.22, mat("shaft", "#7a5634", 0.8), parent=prop); cyl((0, 0, h * 0.22), 0.07, 0.24, mat("gav", "#5a3418", 0.5), rot=(0, math.pi / 2, 0), bevel=0.01, ink=0.008, parent=prop)
    if look.get("bag"):
        sphere((0, 0, -0.05), h * 0.07, mat("bag", "#8a5a2a", 0.95, noise=0.3, nscale=40, bump=0.5), ink=0.01, parent=prop)
    return dict(root=root, body=body, legs=legs, arms=arms, head=head, faces=faces, h=h)

guard = dict(coat="#b02a30", belt="#5a3a1a", pants="#3a2a1a", boots="#6a4626", helmet="#d0a848", crest="#c41e2a", gavel=True)
guard2 = dict(guard, gavel=False, spear=True)
julian = dict(coat="#f2ede0", trim="#5a2a7a", pants="#d8d0c0", boots="#8a5a2a", bag=True)
senator = dict(coat="#e8e2d2", trim="#5a2a7a", pants="#d8d0c0", boots="#6a4626")
auct = person(guard, 2.4); g1 = person(guard2, 2.4); g2 = person(guard2, 2.4); jul = person(julian, 2.4); sen = person(senator, 2.3)
def seg(t, a, b): x = min(1, max(0, (t - a) / (b - a))); return 1 - (1 - x) ** 3
def lerp(a, b, k): return a + (b - a) * k
def pose(P, f, p, yaw=0, armL=0.15, armR=0.15, fwdR=0, hop=0, lean=0, mood="smile"):
    r = P["root"]; r.location = (p[0], p[1], p[2] + hop); r.rotation_euler = (0, -lean, yaw); r.keyframe_insert("location", frame=f); r.keyframe_insert("rotation_euler", frame=f)
    P["arms"][1].rotation_euler = (-fwdR, -(0.12 + armR), 0); P["arms"][0].rotation_euler = (0, 0.12 + armL, 0)
    for a in P["arms"]: a.keyframe_insert("rotation_euler", frame=f)
    for m, o in P["faces"].items(): o.hide_render = (m != mood); o.keyframe_insert("hide_render", frame=f)
def anim(f):
    t = f / 30.0
    bang = abs(math.sin(max(0, t - 0.6) * 6)) if t < 3.3 else 0
    if t < 3.3:   # A: guard auctions Rome from the podium, senators bid
        pose(auct, f, (0, 2.4, 0.9), armR=lerp(1.2, 2.5, bang), fwdR=0.3, mood="laugh", lean=math.sin(t * 6) * 0.03)
        pose(g1, f, (-2.6, 3.0, 0), yaw=-0.2, armR=0.25, mood="grit"); pose(g2, f, (2.6, 3.0, 0), yaw=0.2, armR=0.25, mood="grit")
        pose(jul, f, (-1.2, -1.0, 0), yaw=math.pi + 0.2, armR=lerp(0.15, 2.7, seg(t, 1.3, 1.6)), hop=abs(math.sin(t * 8)) * 0.1 * seg(t, 1.3, 1.6), mood="smile")
        pose(sen, f, (1.4, -0.6, 0), yaw=math.pi - 0.2, armL=lerp(0.15, 2.5, seg(t, 0.9, 1.2)), mood="smile")
    elif t < 6.4: # B: close on Julianus, he wins, lifts his coin bag, laughs
        k = seg(t, 3.5, 3.9)
        pose(jul, f, (-0.9, -0.4, 0), yaw=0.2, armR=lerp(0.15, 2.6, k), hop=abs(math.sin(t * 7)) * 0.12 * k, lean=math.sin(t * 7) * 0.03 * k, mood="laugh" if t > 3.6 else "smile")
        pose(sen, f, (1.6, 1.6, 0), yaw=-0.3, mood="shock"); pose(auct, f, (0, 2.4, 0.9), armR=0.2, mood="smile"); pose(g1, f, (-2.6, 3.0, 0), armR=0.25, mood="grit"); pose(g2, f, (2.6, 3.0, 0), armR=0.25, mood="grit")
    else:         # C: guards raise spears and cheer, Julianus waves, senator shocked
        cheer = abs(math.sin(t * 6))
        pose(g1, f, (-1.6, 0.6, 0), yaw=0.35, armR=lerp(1.6, 2.6, cheer), mood="laugh", hop=cheer * 0.1); pose(g2, f, (1.8, 0.8, 0), yaw=-0.35, armR=lerp(1.6, 2.6, 1 - cheer), mood="laugh", hop=(1 - cheer) * 0.1)
        pose(jul, f, (0, -0.6, 0), armL=lerp(2.0, 2.6, cheer), armR=2.4, mood="laugh"); pose(auct, f, (0, 2.4, 0.9), armR=2.2, mood="laugh"); pose(sen, f, (3.6, -1.2, 0), yaw=-0.6, armL=2.0, armR=2.0, mood="shock")
    for c in clouds: c.location.x = c.location.x; c.keyframe_insert("location", frame=f)
def camkeys(name, keys, focus, fstop):
    cd = bpy.data.cameras.new(name); cam = bpy.data.objects.new(name, cd); sc.collection.objects.link(cam)
    cd.dof.use_dof = True; cd.dof.aperture_fstop = fstop; cd.sensor_fit = "VERTICAL"; cd.dof.focus_object = focus; tg = empty()
    for (t, pos, look, fov) in keys:
        f = round(t * 30); cam.location = pos; tg.location = look; d = Vector(tg.location) - Vector(cam.location)
        cam.rotation_euler = d.to_track_quat("-Z", "Y").to_euler(); cam.keyframe_insert("location", frame=f); cam.keyframe_insert("rotation_euler", frame=f)
        cd.angle_y = math.radians(fov); cd.keyframe_insert("lens", frame=f)
    return cam
# blender coords: x right, y away from camera, z up. Shot A from behind the bidders toward the podium.
camA = camkeys("A", [(0, (0.6, -6.8, 1.9), (0, 3, 2.0), 48), (3.4, (0.3, -5.2, 1.7), (0, 3, 2.2), 45)], auct["head"], 2.4)
camB = camkeys("B", [(3.3, (-0.2, -4.6, 1.5), (-0.9, -0.4, 1.9), 40), (6.5, (-0.4, -3.8, 1.6), (-0.9, -0.4, 1.95), 38)], jul["head"], 1.6)
camC = camkeys("C", [(6.3, (4.2, -6.5, 1.0), (0, 1, 2.2), 52), (10.1, (3.2, -5.6, 1.2), (0, 1, 2.3), 48)], jul["head"], 2.6)
for (f, c) in [(0, camA), (99, camB), (192, camC)]: m = sc.timeline_markers.new("c%d" % f, frame=f); m.camera = c
sc.camera = camA
for f in range(0, 300): anim(f)
for ob in bpy.data.objects:
    if ob.animation_data and ob.animation_data.action:
        for fc in getattr(ob.animation_data.action, "fcurves", []):
            for kp in fc.keyframe_points: kp.interpolation = "CONSTANT" if fc.data_path == "hide_render" else "LINEAR"

# ---------- render ----------
r = sc.render; r.engine = "CYCLES"; sc.cycles.device = "CPU"; sc.cycles.samples = SAMPLES; sc.cycles.use_denoising = True; sc.cycles.max_bounces = 4
r.resolution_x, r.resolution_y, r.resolution_percentage = 1080, 1920, PCT
try: sc.view_settings.view_transform = VT; sc.view_settings.look = LK; sc.view_settings.exposure = EXP
except Exception: pass
r.use_freestyle = True; r.line_thickness_mode = "ABSOLUTE"; r.line_thickness = 2.2 * PCT / 100
vl = sc.view_layers[0]; vl.use_freestyle = True; fs = vl.freestyle_settings; ls = fs.linesets[0] if len(fs.linesets) else fs.linesets.new("ink")
ls.select_by_collection = True; ls.collection = INKC; ls.select_silhouette = True; ls.select_border = True; ls.select_crease = False; ls.linestyle = ls.linestyle or bpy.data.linestyles.new("ink"); ls.linestyle.color = (0.02, 0.016, 0.012); ls.linestyle.thickness = 4.5
r.image_settings.file_format = "PNG"; r.filepath = os.path.join(OUT, "f")
sc.frame_start, sc.frame_end = F0, F1; r.use_overwrite = False
bpy.ops.render.render(animation=True)

