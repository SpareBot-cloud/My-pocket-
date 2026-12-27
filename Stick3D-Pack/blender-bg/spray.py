# Snow spray off the wheels, exhaust vapour from the stacks, and the water splash + mist when the truck breaks through
# (film-effects list: spray/mist/wake foam, falling debris). Soft puffs are camera-facing cards with a noisy round alpha;
# everything is a pure function of time, so sub-frame motion blur and resumed renders agree.
import os, math, random
import numpy as np
import bpy
from mathutils import Vector, Quaternion
from jet import lin

CACHE = os.path.expanduser("~/.cache/ice_gen")

def puff_images(n=4, px=192):
    from PIL import Image
    out = []
    for k in range(n):
        p = os.path.join(CACHE, f"puff{k}.png")
        if not os.path.exists(p):
            os.makedirs(CACHE, exist_ok=True); rng = np.random.default_rng(100 + k)
            yy, xx = (np.mgrid[0:px, 0:px] / (px - 1) - 0.5) * 2
            noise = np.zeros((px, px))
            for oct_, amp in ((6, 0.55), (13, 0.3), (29, 0.15)):
                noise += amp * np.asarray(Image.fromarray((rng.random((oct_, oct_)) * 255).astype(np.uint8)).resize((px, px), Image.BICUBIC), float) / 255
            r = np.sqrt(xx * xx + yy * yy)
            a = np.clip(1 - r, 0, 1) ** 1.3 * np.clip((noise - 0.18) * 1.7, 0, 1)
            rgba = np.full((px, px, 4), 255, np.uint8); rgba[..., 3] = np.clip(a * 255, 0, 255).astype(np.uint8)
            Image.fromarray(rgba).save(p)
        out.append(p)
    return out

class Puffs:
    """a pool of n soft cards; show([(pos, size, alpha, turn), ...], camera location)"""
    def __init__(self, name, n, color):
        mats = []
        for k, p in enumerate(puff_images()):
            m = bpy.data.materials.new(f"{name}{k}"); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear()
            out = nt.nodes.new("ShaderNodeOutputMaterial"); im = nt.nodes.new("ShaderNodeTexImage"); im.image = bpy.data.images.load(p, check_existing=True); im.extension = "CLIP"
            oi = nt.nodes.new("ShaderNodeObjectInfo"); sp = nt.nodes.new("ShaderNodeSeparateColor"); nt.links.new(oi.outputs["Color"], sp.inputs[0])
            mu = nt.nodes.new("ShaderNodeMath"); mu.operation = "MULTIPLY"; nt.links.new(im.outputs["Alpha"], mu.inputs[0]); nt.links.new(sp.outputs[0], mu.inputs[1])
            em = nt.nodes.new("ShaderNodeEmission"); em.inputs["Color"].default_value = lin(color)
            tr = nt.nodes.new("ShaderNodeBsdfTransparent"); ms = nt.nodes.new("ShaderNodeMixShader")
            nt.links.new(mu.outputs[0], ms.inputs[0]); nt.links.new(tr.outputs[0], ms.inputs[1]); nt.links.new(em.outputs[0], ms.inputs[2]); nt.links.new(ms.outputs[0], out.inputs["Surface"])
            mats.append(m)
        self.objs = []
        for i in range(n):
            me = bpy.data.meshes.new(f"{name}{i}"); me.from_pydata([(-0.5, -0.5, 0), (0.5, -0.5, 0), (0.5, 0.5, 0), (-0.5, 0.5, 0)], [], [(0, 1, 2, 3)])
            uv = me.uv_layers.new(name="UVMap"); uv.data.foreach_set("uv", np.array([0, 0, 1, 0, 1, 1, 0, 1], np.float32))
            me.materials.append(mats[i % len(mats)])
            o = bpy.data.objects.new(f"{name}{i}", me); bpy.context.scene.collection.objects.link(o)
            o.visible_shadow = False; o.visible_diffuse = False; o.visible_glossy = False; o.hide_render = True; o.rotation_mode = "QUATERNION"
            self.objs.append(o)

    def show(self, parts, cam_loc):
        for o, part in zip(self.objs, parts):
            pos, size, alpha, turn = part; pos = Vector(pos)
            o.hide_render = alpha <= 0.004
            if o.hide_render: continue
            o.location = pos; o.scale = (size, size, size); o.color = (alpha, alpha, alpha, 1)
            o.rotation_quaternion = (Vector(cam_loc) - pos).to_track_quat("Z", "Y") @ Quaternion((0, 0, 1), turn)
        for o in self.objs[len(parts):]: o.hide_render = True

def stream(t, rate, life, seed, make):
    """particles born every 1/rate s: make(birth_time, age 0..life, random.Random) -> (pos, size, alpha, turn)"""
    out = []
    for i in range(int(math.floor((t - life) * rate)) + 1, int(math.floor(t * rate)) + 1):
        tb = i / rate; age = t - tb
        out.append(make(tb, age, random.Random(seed * 100003 + i)))
    return out

def wheel_spray(t, at, speed, groups, ground, amount=1.0):
    """snow dust thrown back by each (x, y) rear wheel position; at(t_birth) = truck x then, ground(x) = ice height"""
    parts = []
    for g, (wx, wy) in enumerate(groups):
        def make(tb, a, r, wx=wx, wy=wy):
            life = 1.0; u = a / life; sd = 1 if wy > 0 else -1
            x = at(tb) + wx - 0.55 - a * (0.6 + 1.4 * r.random()); y = wy + sd * a * r.uniform(0.0, 0.9) + r.uniform(-0.15, 0.15)
            z = ground(x) + 0.12 + a * r.uniform(0.3, 1.1) - 0.45 * a * a
            al = 0.9 * amount * min(1.0, speed / 7.0) * max(0.0, 1 - u) ** 1.3 * min(1.0, a * 14)
            return ((x, y, max(0.05, z)), 0.7 + 2.0 * u * r.uniform(0.6, 1.2), al, r.uniform(0, 6.28))
        parts += stream(t, 16, 1.0, 11 + g, make)
    return parts

def exhaust(t, stacks, at, wind=0.7):
    """vapour puffs out of each stack tip; at(t_birth) = truck x then; stacks = [(x, y, z)] relative to the truck"""
    parts = []
    for g, (sx, sy, sz) in enumerate(stacks):
        def make(tb, a, r, sx=sx, sy=sy, sz=sz):
            life = 1.5; u = a / life
            x = at(tb) + sx - a * (wind + r.random() * 0.6); y = sy + r.uniform(-0.2, 0.2) * a; z = sz + a * r.uniform(1.0, 1.6) - 0.25 * a * a
            al = 0.6 * max(0.0, 1 - u) ** 1.2 * min(1.0, a * 10)
            return ((x, y, z), 0.45 + 1.8 * u * r.uniform(0.7, 1.2), al, r.uniform(0, 6.28))
        parts += stream(t, 11, 1.5, 31 + g, make)
    return parts

class Splash:
    """the truck goes through: sheets of droplets thrown up, then rolling mist"""
    def __init__(self, drops=420, seed=8):
        rng = random.Random(seed)
        m = bpy.data.materials.new("drop"); m.use_nodes = True; b = m.node_tree.nodes["Principled BSDF"]
        b.inputs["Base Color"].default_value = lin("#cfefff"); b.inputs["Roughness"].default_value = 0.03; b.inputs["Coat Weight"].default_value = 1.0; b.inputs["Emission Color"].default_value = lin("#9fdcff"); b.inputs["Emission Strength"].default_value = 0.5
        import bmesh
        bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=2, radius=0.5); me = bpy.data.meshes.new("drop"); bm.to_mesh(me); bm.free(); me.materials.append(m)
        for p in me.polygons: p.use_smooth = True
        self.drops = []
        for i in range(drops):
            o = bpy.data.objects.new(f"drop{i}", me); bpy.context.scene.collection.objects.link(o); o.hide_render = True; o.rotation_mode = "QUATERNION"
            x0 = rng.gauss(-0.6, 1.9); y0 = rng.uniform(-1.6, 1.5)
            v = Vector((rng.gauss(0.6, 2.2), rng.gauss(0, 1.2), rng.uniform(2.5, 10.5) * (1 - min(0.7, abs(x0 + 0.6) / 6))))
            self.drops.append((o, x0, y0, v, rng.uniform(0.02, 0.09), rng.uniform(0, 0.18)))
        self.mist = Puffs("mist", 46, "#d5ecf8")
        self.mp = [(rng.uniform(-4.2, 3.0), rng.uniform(-1.6, 1.0), rng.uniform(-1.4, 1.8), rng.uniform(0.4, 2.0), rng.uniform(0.7, 2.0), rng.uniform(0, 0.25), rng.uniform(0, 6.28)) for _ in range(46)]

    def update(self, tb, surface, cam_loc):
        """tb = seconds since the burst (<=0: nothing); surface(x, y) = height of the ice there"""
        for o, x0, y0, v, s, delay in self.drops:
            a = tb - delay
            if tb <= 0 or a <= 0: o.hide_render = True; continue
            z0 = surface(x0, y0); z = z0 + v.z * a - 4.9 * a * a
            o.hide_render = z < z0 - 0.3
            vel = Vector((v.x, v.y, v.z - 9.8 * a)); o.location = (x0 + v.x * a, y0 + v.y * a, z)
            o.rotation_quaternion = vel.to_track_quat("Z", "Y"); st = 1 + min(4.0, vel.length * 0.22); o.scale = (s, s, s * st)   # stretched along the motion
        parts = []
        for x0, y0, vx, vz, size, delay, turn in self.mp:
            a = tb - delay
            if tb <= 0 or a <= 0: parts.append(((0, 0, 0), 1, 0, 0)); continue
            parts.append(((x0 + vx * a * 0.6, y0, surface(x0, y0) + 0.2 + vz * a), size * (0.5 + 1.2 * min(a, 1.6)), 0.55 * min(1.0, a * 6) * max(0.0, 1 - a / 2.6), turn + a * 0.4))
        self.mist.show(parts, cam_loc)
