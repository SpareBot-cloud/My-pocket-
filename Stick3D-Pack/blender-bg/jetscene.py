# Shared scene helpers for the jet-windmill Short (Cycles, CPU): skies from Poly Haven HDRIs, floors from photo textures,
# camera + 2D-overlay camera json, and the props the hangar/ramp sets need.
import sys, os, json, math, random
import bpy, bmesh
import numpy as np
from mathutils import Vector, Matrix

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import jet as J
from jet import mat, lin, box, tube, revolve, loft, finish, V

PH = os.path.expanduser(os.environ.get("JET_PH", "~/.cache/jet_ph"))
sc = None

def setup(pct=100, smp=16, w=720, h=1280):
    global sc
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene; r = sc.render
    r.resolution_x, r.resolution_y, r.resolution_percentage = w, h, pct
    r.engine = "CYCLES"; sc.cycles.device = "CPU"; sc.cycles.samples = smp; sc.cycles.use_adaptive_sampling = True; sc.cycles.adaptive_threshold = 0.02
    sc.cycles.use_denoising = True; sc.cycles.denoiser = "OPENIMAGEDENOISE"; sc.cycles.max_bounces = 6; sc.cycles.transparent_max_bounces = 12
    sc.view_settings.view_transform = "AgX"; sc.view_settings.look = "AgX - Medium High Contrast"; sc.view_settings.exposure = 0.0
    r.image_settings.file_format = "JPEG"; r.image_settings.quality = 93
    return sc

_sun_cache = {}
def sun_dir(path):
    """direction (Blender world, identity mapping) of the brightest spot in an equirectangular HDRI"""
    if path in _sun_cache: return _sun_cache[path]
    img = bpy.data.images.load(path); w, h = img.size
    px = np.array(img.pixels[:], dtype=np.float32).reshape(h, w, 4)[..., :3]; lum = px @ np.array([.2126, .7152, .0722], np.float32)
    # blur by block-averaging so a hot pixel is not mistaken for the sun
    k = 8; hh, ww = (h // k) * k, (w // k) * k; blk = lum[:hh, :ww].reshape(hh // k, k, ww // k, k).mean((1, 3))
    iy, ix = np.unravel_index(blk.argmax(), blk.shape); v = (iy + .5) / blk.shape[0]; u = (ix + .5) / blk.shape[1]
    # image rows are bottom-up in bpy, so v is already elevation fraction
    el = (v - .5) * math.pi; ph = (u - .5) * 2 * math.pi
    d = Vector((-math.cos(ph) * math.cos(el), math.sin(ph) * math.cos(el), math.sin(el))); _sun_cache[path] = (d, float(lum.max())); bpy.data.images.remove(img)
    return _sun_cache[path]

def world(hdr, rot=0.0, strength=1.0, tint=None, sun_az=None):
    """HDRI sky/room as the world; rot = degrees about Z (swings the sun round the scene). returns the sun direction after rotation"""
    if sun_az is not None:  # put the sun at this compass angle (deg from +x towards +y)
        d0, _ = sun_dir(os.path.join(PH, hdr + ".hdr")); rot = sun_az - math.degrees(math.atan2(d0.y, d0.x)) * -1 if False else (math.degrees(math.atan2(d0.y, d0.x)) - sun_az)
    w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True; nt = w.node_tree
    for n in list(nt.nodes):
        if n.type != "OUTPUT_WORLD": nt.nodes.remove(n)
    out = nt.nodes["World Output"]; bg = nt.nodes.new("ShaderNodeBackground"); env = nt.nodes.new("ShaderNodeTexEnvironment")
    path = os.path.join(PH, hdr + ".hdr"); env.image = bpy.data.images.load(path)
    tc = nt.nodes.new("ShaderNodeTexCoord"); mp = nt.nodes.new("ShaderNodeMapping"); mp.inputs["Rotation"].default_value = (0, 0, math.radians(rot))
    nt.links.new(tc.outputs["Generated"], mp.inputs["Vector"]); nt.links.new(mp.outputs["Vector"], env.inputs["Vector"])
    col = env.outputs["Color"]
    if tint:
        mx = nt.nodes.new("ShaderNodeMix"); mx.data_type = "RGBA"; mx.blend_type = "MULTIPLY"; mx.inputs[0].default_value = 1.0; mx.inputs[7].default_value = lin(tint)
        nt.links.new(col, mx.inputs[6]); col = mx.outputs[2]
    nt.links.new(col, bg.inputs["Color"]); bg.inputs["Strength"].default_value = strength; nt.links.new(bg.outputs[0], out.inputs[0])
    d, _ = sun_dir(path)
    return Matrix.Rotation(-math.radians(rot), 3, "Z") @ d

def sun_light(d, energy=4.0, angle=0.6, color=(1.0, 0.96, 0.9)):
    """a real sun lamp along d (direction TO the sun) so shadows are crisp; the HDRI adds the sky fill"""
    bpy.ops.object.light_add(type="SUN"); s = bpy.context.object; s.rotation_euler = d.to_track_quat("Z", "Y").to_euler()
    s.data.energy = energy; s.data.angle = angle; s.data.color = color; return s

def camera(loc, tgt, lens=35, fstop=None, focus=None, roll=0.0, shift=(0, 0)):
    cd = bpy.data.cameras.new("cam"); cd.lens = lens; cd.sensor_fit = "HORIZONTAL"; cd.sensor_width = 36; cd.clip_start = 0.1; cd.clip_end = 60000; cd.shift_x, cd.shift_y = shift
    cam = bpy.data.objects.new("cam", cd); sc.collection.objects.link(cam); sc.camera = cam; cam.location = Vector(loc)
    q = (Vector(tgt) - cam.location).to_track_quat("-Z", "Y"); cam.rotation_euler = q.to_euler()
    if roll: cam.rotation_euler = (q @ Matrix.Rotation(math.radians(roll), 3, "Z").to_quaternion()).to_euler()
    if fstop: cd.dof.use_dof = True; cd.dof.focus_distance = focus or (Vector(tgt) - cam.location).length; cd.dof.aperture_fstop = fstop
    return cam

def cam_json(path):
    c = sc.camera; bpy.context.view_layer.update(); M = c.matrix_world.inverted()
    json.dump({"M": [list(r) for r in M], "f": c.data.lens / 36 * 720, "w": 720, "h": 1280}, open(path, "w"))

def tex_mat(name, folder, scale=1.0, rough=None, tint=None, normal=1.0):
    """Poly Haven PBR texture (diffuse, normal gl, roughness) tiled by object coordinates (metres / scale)"""
    if name in bpy.data.materials: return bpy.data.materials[name]
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; b = nt.nodes["Principled BSDF"]
    tc = nt.nodes.new("ShaderNodeTexCoord"); mp = nt.nodes.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (1 / scale,) * 3
    nt.links.new(tc.outputs["Object"], mp.inputs["Vector"])
    def img(fn, cs):
        n = nt.nodes.new("ShaderNodeTexImage"); n.image = bpy.data.images.load(os.path.join(PH, folder, fn)); n.image.colorspace_settings.name = cs; n.interpolation = "Linear"
        nt.links.new(mp.outputs["Vector"], n.inputs["Vector"]); return n
    d = img("Diffuse.jpg", "sRGB"); col = d.outputs["Color"]
    if tint:
        mx = nt.nodes.new("ShaderNodeMix"); mx.data_type = "RGBA"; mx.blend_type = "MULTIPLY"; mx.inputs[0].default_value = 1.0; mx.inputs[7].default_value = lin(tint)
        nt.links.new(col, mx.inputs[6]); col = mx.outputs[2]
    nt.links.new(col, b.inputs["Base Color"])
    r_ = img("Rough.jpg", "Non-Color"); nt.links.new(r_.outputs["Color"], b.inputs["Roughness"])
    n_ = img("nor_gl.jpg", "Non-Color"); nm = nt.nodes.new("ShaderNodeNormalMap"); nm.inputs["Strength"].default_value = normal
    nt.links.new(n_.outputs["Color"], nm.inputs["Color"]); nt.links.new(nm.outputs["Normal"], b.inputs["Normal"])
    return m

def plane(name, w, d, m, loc=(0, 0, 0), catch=False):
    bm = bmesh.new(); bmesh.ops.create_grid(bm, x_segments=1, y_segments=1, size=0.5)
    for v in bm.verts: v.co = Vector((v.co.x * w * 2, v.co.y * d * 2, 0))
    o = finish(name, bm, [m], smooth=False); o.location = loc
    if catch: o.is_shadow_catcher = True
    return o

def render_still(path, bg_only=True):
    sc.render.filepath = path; bpy.ops.render.render(write_still=True)

# ---------- hangar / ramp props ----------
def battery_module(name, c, rot=0.0, scale=1.0):
    """one big traction-battery pack: rounded steel case, yellow label strip, two terminals and orange cables"""
    case = mat("batcase", "#2b3138", 0.45, metal=0.5); lab = mat("batlab", "#e8b824", 0.5); term = mat("batterm", "#b02c20", 0.4, metal=0.3); cab = mat("batcable", "#d85a14", 0.6)
    e = bpy.data.objects.new(name, None); sc.collection.objects.link(e); e.location = V(c); e.rotation_euler = (0, 0, rot); e.scale = (scale,) * 3
    parts = [box("case", (0, 0, 0.2), (1.0, 0.55, 0.4), case, bevel=0.03), box("lab", (0, -0.2765, 0.2), (0.7, 0.004, 0.16), lab), box("lid", (0, 0, 0.405), (0.96, 0.5, 0.02), mat("batlid", "#3a424b", 0.4, metal=0.6), bevel=0.01),
             tube("t1", (0.32, 0.15, 0.41), (0.32, 0.15, 0.47), 0.035, term), tube("t2", (-0.32, 0.15, 0.41), (-0.32, 0.15, 0.47), 0.035, mat("batterm2", "#22262b", 0.4, metal=0.3)),
             tube("c1", (0.32, 0.15, 0.47), (0.55, 0.3, 0.3), 0.022, cab), tube("c2", (-0.32, 0.15, 0.47), (-0.55, 0.3, 0.3), 0.022, cab),
             box("h1", (-0.2, 0, 0.425), (0.14, 0.05, 0.04), mat("steel", "#9aa0a8", 0.3, metal=1.0)), box("h2", (0.2, 0, 0.425), (0.14, 0.05, 0.04), mat("steel", "#9aa0a8", 0.3, metal=1.0))]
    for p in parts: p.parent = e
    return e

def battery_rack(c, rot=0.0, cols=2, shelves=3, tag="rack"):
    frame = mat("rackframe", "#3d5a80", 0.45, metal=0.7); e = bpy.data.objects.new(tag, None); sc.collection.objects.link(e); e.location = V(c); e.rotation_euler = (0, 0, rot)
    w, d, hh = cols * 1.1 + 0.1, 0.7, shelves * 0.62 + 0.3
    ps = []
    for sx in (-1, 1):
        for sy in (-1, 1): ps.append(box("post", (sx * w / 2, sy * d / 2, hh / 2), (0.06, 0.06, hh), frame, bevel=0.01))
    for k in range(shelves + 1):
        z = 0.1 + k * 0.62; ps.append(box("shelf", (0, 0, z), (w, d, 0.04), frame, bevel=0.008))
        if k < shelves:
            for q in range(cols):
                m = battery_module("bm", (-w / 2 + 0.6 + q * 1.1, 0, z + 0.02), 0.0, 1.0); m.parent = e
    for p in ps: p.parent = e
    return e

def drafting_table(c, rot=0.0):
    wood = mat("dtwood", "#8a6a44", 0.55, grime=0.3); steel = mat("dtsteel", "#6c737b", 0.4, metal=1.0)
    paper = bpy.data.materials.new("blueprint"); paper.use_nodes = True; nt = paper.node_tree; b = nt.nodes["Principled BSDF"]
    tc = nt.nodes.new("ShaderNodeTexCoord"); br = nt.nodes.new("ShaderNodeTexBrick"); br.inputs["Scale"].default_value = 28; br.inputs["Mortar Size"].default_value = 0.012; br.inputs["Color1"].default_value = lin("#1f5fae"); br.inputs["Color2"].default_value = lin("#1f5fae"); br.inputs["Mortar"].default_value = lin("#8fc0f0")
    br.offset = 0.0; br.inputs["Brick Width"].default_value = 1.0; br.inputs["Row Height"].default_value = 1.0
    nt.links.new(tc.outputs["UV"], br.inputs["Vector"]); nt.links.new(br.outputs["Color"], b.inputs["Base Color"]); b.inputs["Roughness"].default_value = 0.7
    e = bpy.data.objects.new("dtable", None); sc.collection.objects.link(e); e.location = V(c); e.rotation_euler = (0, 0, rot)
    parts = []
    for sx in (-1, 1):
        parts.append(box("leg", (sx * 0.75, 0.0, 0.5), (0.07, 0.6, 1.0), steel, bevel=0.01)); parts.append(box("foot", (sx * 0.75, 0.0, 0.03), (0.09, 0.9, 0.06), steel, bevel=0.01))
    top = box("board", (0, 0.0, 1.0), (1.7, 0.95, 0.05), wood, rot=(math.radians(-14), 0, 0), bevel=0.01)
    pap = box("paper", (0, -0.015, 1.03), (1.55, 0.85, 0.004), paper, rot=(math.radians(-14), 0, 0))
    ps = parts + [top, pap]
    for p in ps: p.parent = e
    return e, pap

def step_ladder(c, rot=0.0):
    m = mat("ladder", "#e0a020", 0.5, metal=0.4); e = bpy.data.objects.new("ladder", None); sc.collection.objects.link(e); e.location = V(c); e.rotation_euler = (0, 0, rot)
    for sx in (-1, 1):
        t = tube("rail", (sx * 0.25, 0.3, 0.0), (sx * 0.25, -0.05, 1.8), 0.025, m); t.parent = e
        t = tube("rail2", (sx * 0.25, -0.6, 0.0), (sx * 0.25, -0.05, 1.8), 0.02, m); t.parent = e
    for k in range(5):
        z = 0.35 + k * 0.33; s = box("step", (0, 0.3 - (z / 1.8) * 0.35, z), (0.55, 0.12, 0.03), m, bevel=0.005); s.parent = e
    return e

def chocks(x, y):
    m = mat("chock", "#e8b21c", 0.6)
    for dx in (-0.45, 0.45): box("chock", (x + dx, y, 0.1), (0.3, 0.2, 0.2), m, bevel=0.03)
