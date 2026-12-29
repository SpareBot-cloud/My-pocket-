# Effects for the kingfisher Short: dust/air bursts out of a portal, crows, small helpers. Every frame is a pure function of story time.
import math, random
import numpy as np
import bpy, bmesh
from mathutils import Vector, Matrix
import jet as J
from jet import mat, lin
import spray as SP

def burst_parts(t, t0, origin, aim=(1.0, 0.0, 0.0), n=70, life=2.4, speed=46.0, size0=2.0, size1=15.0, seed=4, alpha=0.62, spread=0.55, lift=1.8):
    """a blast of dust and air thrown out of an opening at t0 along `aim`: a front that races out and slows, a cloud that billows and thins"""
    a = Vector(aim).normalized(); parts = []
    side = a.cross(Vector((0, 0, 1))).normalized(); up = side.cross(a)
    for i in range(n):
        r = random.Random(seed * 1009 + i); delay = r.uniform(0.0, 0.22); age = t - t0 - delay
        if age <= 0 or age > life: parts.append(((0, 0, -50), 1, 0, 0)); continue
        v = speed * r.uniform(0.35, 1.0); sx, sz = r.gauss(0, spread), r.gauss(0.0, spread * 0.7)
        d = (a + side * sx + up * sz).normalized(); dist = v * (1 - math.exp(-age * 1.35)) / 1.35
        p = Vector(origin) + d * dist + Vector((0, 0, lift * age * r.uniform(0.2, 1.0)))
        u = age / life
        parts.append(((p.x, p.y, max(p.z, -7.5)), size0 + (size1 - size0) * min(1.0, age / 1.1) * r.uniform(0.7, 1.15), alpha * min(1.0, age * 9) * max(0.0, 1 - u) ** 1.4, r.uniform(0, 6.28) + age * r.uniform(-0.4, 0.4)))
    return parts

def crow(name="crow"):
    """a crow seen from a distance: body, head, beak, tail and two wings that can flap (wing hinge empties: o.wl, o.wr)"""
    root = bpy.data.objects.new(name, None); bpy.context.scene.collection.objects.link(root)
    bm = mat("crowfeather", "#141416", 0.45, 0.0, coat=0.2)
    def blob(sc, loc):
        b = bmesh.new(); bmesh.ops.create_uvsphere(b, u_segments=12, v_segments=8, radius=0.5); me = bpy.data.meshes.new(name + "b"); b.to_mesh(me); b.free(); me.materials.append(bm)
        for p in me.polygons: p.use_smooth = True
        o = bpy.data.objects.new(name + "b", me); bpy.context.scene.collection.objects.link(o); o.scale = sc; o.location = loc; o.parent = root; return o
    blob((0.44, 0.16, 0.15), (0, 0, 0)); blob((0.15, 0.1, 0.1), (0.27, 0, 0.04)); blob((0.12, 0.04, 0.04), (0.38, 0, 0.03)); blob((0.26, 0.12, 0.03), (-0.34, 0, -0.01))
    def wing(sy):
        hinge = bpy.data.objects.new(name + "h", None); bpy.context.scene.collection.objects.link(hinge); hinge.parent = root; hinge.location = (0.05, sy * 0.07, 0.04)
        b = bmesh.new()
        pts = [(0.12, 0, 0), (-0.14, 0, 0), (-0.22, sy * 0.45, -0.02), (-0.1, sy * 0.62, -0.03), (0.06, sy * 0.45, 0.0)]
        f = b.faces.new([b.verts.new(p) for p in (pts if sy > 0 else list(reversed(pts)))]); me = bpy.data.meshes.new(name + "w"); b.to_mesh(me); b.free(); me.materials.append(bm)
        o = bpy.data.objects.new(name + "w", me); bpy.context.scene.collection.objects.link(o); o.parent = hinge; return hinge
    wl, wr = wing(1), wing(-1)
    return root, wl, wr

class Flock:
    def __init__(self, n, origin, seed=5, spread=14.0, fly_to=(1.0, -0.3, 0.45), speed=(7.0, 12.0), t0=0.0):
        self.n = []; rng = random.Random(seed); self.t0 = t0; self.aim = Vector(fly_to).normalized()
        for i in range(n):
            root, wl, wr = crow(f"crow{i}")
            self.n.append(dict(root=root, wl=wl, wr=wr, p0=Vector(origin) + Vector((rng.uniform(-spread, spread), rng.uniform(-spread, spread), rng.uniform(0, 4))), v=rng.uniform(*speed), ph=rng.uniform(0, 6.28), delay=rng.uniform(0, 0.5), hz=rng.uniform(5.5, 7.5), dev=Vector((rng.uniform(-0.35, 0.35), rng.uniform(-0.35, 0.35), rng.uniform(-0.1, 0.25)))))
    def update(self, t):
        for b in self.n:
            a = t - self.t0 - b["delay"]
            if a <= 0: b["root"].hide_render = True; continue
            b["root"].hide_render = False; d = (self.aim + b["dev"]).normalized(); g = min(1.0, a * 3)
            pos = b["p0"] + d * (b["v"] * a) + Vector((0, 0, 0.4 * math.sin(a * 2.0 + b["ph"]) + 0.8 * a * g))
            b["root"].location = pos; b["root"].rotation_euler = (0, -math.asin(max(-1, min(1, d.z))) * 0.8, math.atan2(d.y, d.x))
            fl = 0.7 * math.sin(a * b["hz"] * 2 * math.pi + b["ph"]); b["wl"].rotation_euler = (fl, 0, 0); b["wr"].rotation_euler = (-fl, 0, 0)
