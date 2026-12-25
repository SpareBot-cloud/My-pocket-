# Photo-real sky, ground, trees and paints for the ore-train 3D shots (CC0 Poly Haven assets: tools/ore_fetch.py).
import os, math, random
import bpy
import numpy as np
from mathutils import Vector
from bridge import lin, _n, _mix, _math, _range, _new, _fog

PH = os.path.expanduser(os.environ.get("ORE_PH", "~/.cache/ore_ph"))
SKY = "passendorf_snow"
FOG = "#b4bfd3"  # the colour of the sky photo at its horizon

# ---------- texture helpers ----------
def _tex(nt, name, vec, kind="Diffuse"):
    im = bpy.data.images.load(f"{PH}/{name}/{kind}.jpg", check_existing=True)
    if kind != "Diffuse": im.colorspace_settings.name = "Non-Color"
    t = nt.nodes.new("ShaderNodeTexImage"); t.image = im; t.projection = "BOX"; t.projection_blend = 0.3
    nt.links.new(vec, t.inputs["Vector"]); return t.outputs["Color"]

def _co(nt, space):
    if space == "world": return nt.nodes.new("ShaderNodeNewGeometry").outputs["Position"]
    return nt.nodes.new("ShaderNodeTexCoord").outputs["Object"]

def _mul(nt, v, k):
    m = _n(nt, "ShaderNodeVectorMath"); m.operation = "MULTIPLY"; nt.links.new(v, m.inputs[0])
    m.inputs[1].default_value = (k, k, k) if isinstance(k, (int, float)) else k; return m.outputs[0]

def _noise(nt, vec, scale, detail=4.0):
    n = _n(nt, "ShaderNodeTexNoise", Scale=scale, Detail=detail); nt.links.new(vec, n.inputs["Vector"]); return n.outputs["Fac"]

def _bump(nt, bs, height, strength, dist, normal=None):
    b = nt.nodes.new("ShaderNodeBump"); b.inputs["Strength"].default_value = strength; b.inputs["Distance"].default_value = dist
    nt.links.new(height, b.inputs["Height"])
    if normal: nt.links.new(normal, b.inputs["Normal"])
    nt.links.new(b.outputs["Normal"], bs.inputs["Normal"]); return b.outputs["Normal"]

def _up(nt, kind="Normal"):
    sep = nt.nodes.new("ShaderNodeSeparateXYZ"); nt.links.new(nt.nodes.new("ShaderNodeNewGeometry").outputs[kind], sep.inputs[0]); return sep.outputs["Z"]

# ---------- landscape ----------
def ground_mat(key="rground", rock_lo=0.60, rock_hi=0.80, scale=1.0, rock_break=0.55, relief=0.0):
    """photo snow in two sizes, photo rock showing through where the slope is steep"""
    if key in bpy.data.materials: return bpy.data.materials[key]
    m, nt, bs, out = _new(key); v = _co(nt, "world")
    near = _tex(nt, "snow_02", _mul(nt, v, 0.33 / scale)); far = _tex(nt, "snow_field_aerial", _mul(nt, v, 0.045 / scale))
    sn = _mix(nt, near, far, 0.3)
    sn = _mix(nt, sn, (2.05, 2.07, 2.12, 1), 1.0, "MULTIPLY")  # fresh snow is nearly white
    rk = _tex(nt, "rock_face", _mul(nt, v, 0.09 / scale))
    bw = nt.nodes.new("ShaderNodeRGBToBW"); nt.links.new(rk, bw.inputs[0])
    rk = _mix(nt, rk, bw.outputs[0], 0.75)  # northern granite is grey, not sandy
    rk = _mix(nt, rk, (0.50, 0.55, 0.68, 1), 1.0, "MULTIPLY")
    z = _math(nt, "ADD", _up(nt), _math(nt, "MULTIPLY", _math(nt, "SUBTRACT", _noise(nt, v, 0.11 / scale, 9.0), 0.5), rock_break))
    nt.links.new(_mix(nt, rk, sn, _range(nt, z, rock_lo, rock_hi)), bs.inputs["Base Color"])
    bs.inputs["Roughness"].default_value = 0.55
    n1 = _bump(nt, bs, _noise(nt, v, 0.9 / scale, 6.0), 0.25, 0.35)
    n2 = _bump(nt, bs, near, 0.16, 0.1, n1)
    if relief:  # gullies and ledges too small to model
        _bump(nt, bs, _noise(nt, v, 0.035, 9.0), relief, 14.0, n2)
    _fog(nt, out); return m

def gravel_mat():
    """track ballast: photo crushed stone with snow lying in the hollows"""
    if "rgravel" in bpy.data.materials: return bpy.data.materials["rgravel"]
    m, nt, bs, out = _new("rgravel"); v = _co(nt, "world")
    g = _tex(nt, "gravel_stones", _mul(nt, v, 0.55))
    col = _mix(nt, g, (1.9, 1.6, 1.35, 1), 1.0, "MULTIPLY")
    col = _mix(nt, col, (0.80, 0.83, 0.90, 1), _range(nt, _noise(nt, v, 0.8, 8.0), 0.57, 0.66))
    nt.links.new(col, bs.inputs["Base Color"]); bs.inputs["Roughness"].default_value = 0.85
    _bump(nt, bs, g, 1.0, 0.22)
    _fog(nt, out); return m

def rock_mat(key="rrock", snow=0.38):
    """loose boulders: photo rock with snow settled on top"""
    if key in bpy.data.materials: return bpy.data.materials[key]
    m, nt, bs, out = _new(key); v = _co(nt, "world")
    rk = _tex(nt, "rock_face", _mul(nt, v, 0.8)); rk = _mix(nt, rk, (0.85, 0.88, 0.98, 1), 1.0, "MULTIPLY")
    z = _math(nt, "ADD", _up(nt), _math(nt, "MULTIPLY", _math(nt, "SUBTRACT", _noise(nt, v, 3.0, 5.0), 0.5), 0.6))
    nt.links.new(_mix(nt, rk, (0.82, 0.85, 0.92, 1), _range(nt, z, snow, snow + 0.18)), bs.inputs["Base Color"])
    bs.inputs["Roughness"].default_value = 0.7; _bump(nt, bs, rk, 0.8, 0.12)
    _fog(nt, out); return m

def trees(snowy=0.5):
    """three photo-scanned firs (6 to 9 m) as collections, with snow caught on the needles"""
    sc = bpy.context.scene.collection; before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=f"{PH}/fir_sapling_medium/fir_sapling_medium.gltf")
    new = sorted((o for o in set(bpy.data.objects) - before), key=lambda o: o.name)
    for mt in {s.material for o in new if o.type == "MESH" for s in o.material_slots}:
        nt = mt.node_tree; bs = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED"); base = bs.inputs["Base Color"]
        if not base.links: continue
        src = base.links[0].from_socket
        geo = nt.nodes.new("ShaderNodeNewGeometry")
        patch = _range(nt, _noise(nt, geo.outputs["Position"], 1.6, 5.0), 0.56 - 0.12 * snowy, 0.66 - 0.12 * snowy)
        dark = _mix(nt, src, (0.62, 0.72, 0.62, 1), 1.0, "MULTIPLY")
        nt.links.new(_mix(nt, dark, (0.80, 0.84, 0.92, 1), patch), base)
    out = []
    for o in new:
        if o.type != "MESH": bpy.data.objects.remove(o); continue
        c = bpy.data.collections.new(o.name)
        for cc in list(o.users_collection): cc.objects.unlink(o)
        o.parent = None; o.location = (0, 0, 0); c.objects.link(o); out.append(c)
    return out

# ---------- sky ----------
def _sun_in_photo(im):
    w, h = im.size; a = np.empty(w * h * 4, np.float32); im.pixels.foreach_get(a)
    lum = a.reshape(h, w, 4)[..., :3] @ np.array([.21, .72, .07], np.float32)
    j, i = np.unravel_index(np.argmax(lum), lum.shape)
    return (0.5 - (i + .5) / w) * 2 * math.pi, ((j + .5) / h - .5) * math.pi  # azimuth, elevation

def sky(sun_toward, strength=1.05, warm=(1.0, 0.60, 0.30)):
    """the sky photo as the world, turned so that its sun stands in the direction `sun_toward`; returns that unit vector"""
    im = bpy.data.images.load(f"{PH}/{SKY}.hdr", check_existing=True)
    az, el = _sun_in_photo(im); want = math.atan2(sun_toward[1], sun_toward[0])
    w = bpy.data.worlds.new("w"); bpy.context.scene.world = w; w.use_nodes = True; nt = w.node_tree; nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputWorld"); tc = nt.nodes.new("ShaderNodeTexCoord"); mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Rotation"].default_value = (0, 0, az - want); nt.links.new(tc.outputs["Generated"], mp.inputs["Vector"])
    env = nt.nodes.new("ShaderNodeTexEnvironment"); env.image = im; nt.links.new(mp.outputs[0], env.inputs["Vector"])
    bw = nt.nodes.new("ShaderNodeRGBToBW"); nt.links.new(env.outputs["Color"], bw.inputs[0])
    sunny = _range(nt, bw.outputs[0], 1.6, 12.0)  # only the sun and its halo turn golden
    col = _mix(nt, env.outputs["Color"], (*warm, 1), sunny, "MULTIPLY")
    bg = _n(nt, "ShaderNodeBackground", Strength=strength); nt.links.new(col, bg.inputs["Color"]); nt.links.new(bg.outputs[0], out.inputs["Surface"])
    return Vector((math.cos(el) * math.cos(want), math.cos(el) * math.sin(want), math.sin(el)))

# ---------- paints (object coordinates, so the dirt rides with the vehicle) ----------
def paint(color, rough=0.3, metal=0.15, coat=0.5, dirt=1.0, dirt_color=(0.075, 0.052, 0.040, 1), low=(1.0, 2.7), tex=None):
    """glossy sheet steel: uneven tone, road grime low down, rain streaks, muck in the corners"""
    key = f"p{color}{rough}{metal}{coat}{dirt}{low}{tex}"
    if key in bpy.data.materials: return bpy.data.materials[key]
    m, nt, bs, out = _new(key); v = _co(nt, "object")
    c = lin(color)
    col = _mix(nt, c, tuple(x * 0.72 for x in c[:3]) + (1,), _range(nt, _noise(nt, v, 0.45, 7.0), 0.42, 0.66))
    if tex:  # photo of worn steel, tinted to the paint colour
        t = _tex(nt, tex, _mul(nt, v, 0.45))
        col = _mix(nt, col, _mix(nt, t, tuple(min(1.0, x * 2.6) for x in c[:3]) + (1,), 1.0, "MULTIPLY"), 0.55)
    sep = nt.nodes.new("ShaderNodeSeparateXYZ"); nt.links.new(v, sep.inputs[0])
    lowf = _math(nt, "MULTIPLY", _range(nt, sep.outputs["Z"], low[1], low[0]), _range(nt, _noise(nt, v, 2.2, 8.0), 0.34, 0.66))
    streak = _range(nt, _noise(nt, _mul(nt, v, (5.0, 5.0, 0.35)), 1.0, 5.0), 0.56, 0.74)
    ao = _n(nt, "ShaderNodeAmbientOcclusion", Distance=0.22); ao.samples = 4
    corner = _range(nt, ao.outputs["AO"], 0.95, 0.55)
    fac = _math(nt, "ADD", _math(nt, "ADD", _math(nt, "MULTIPLY", lowf, 0.95), _math(nt, "MULTIPLY", streak, 0.22)), _math(nt, "MULTIPLY", corner, 0.55))
    fac = _math(nt, "MINIMUM", _math(nt, "MULTIPLY", fac, dirt), 0.92)
    nt.links.new(_mix(nt, col, dirt_color, fac), bs.inputs["Base Color"])
    r = _math(nt, "ADD", rough - 0.07, _math(nt, "MULTIPLY", _noise(nt, v, 3.0, 6.0), 0.14))
    nt.links.new(_math(nt, "ADD", r, _math(nt, "MULTIPLY", fac, 0.5)), bs.inputs["Roughness"])
    bs.inputs["Metallic"].default_value = metal; bs.inputs["Coat Roughness"].default_value = 0.08
    nt.links.new(_math(nt, "MULTIPLY", _math(nt, "SUBTRACT", 1.0, fac), coat), bs.inputs["Coat Weight"])
    _bump(nt, bs, _noise(nt, v, 1.4, 2.0), 0.25, 0.04)  # sheet metal is never dead flat
    _fog(nt, out); return m
