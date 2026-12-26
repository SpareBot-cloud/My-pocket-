# Sky shots of the jet-windmill Short: cloud deck far below, jets in flight. usage: python jetsky.py <out> <shot> still|seq [first last step]
import sys, os, math, json, time, random
import bpy, bmesh
from mathutils import Vector, Matrix, noise
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import jet as J
import jetscene as S
from jet import V, lin, mat

FPS = 30

def cloud_deck(z=-2200.0, size=14000.0, n=260, seed=3.0, bright=1.0):
    """sea of cumulus seen from above: displaced grid, white with blue-grey shade, hazing out to the horizon"""
    bm = bmesh.new(); bmesh.ops.create_grid(bm, x_segments=n, y_segments=n, size=size / 2)
    for v in bm.verts:
        x, y = v.co.x, v.co.y
        b = noise.fractal(Vector((x * 0.00045 + seed, y * 0.00045, 0.5)), 1.0, 2.0, 5)
        c = noise.fractal(Vector((x * 0.0022, y * 0.0022 + seed, 1.3)), 1.0, 2.0, 4)
        h = max(0.0, b * 1.4 + 0.4) ** 1.3 * 170.0 + c * 55.0
        v.co.z = z + h
    me = bpy.data.meshes.new("clouds"); bm.to_mesh(me); bm.free(); o = bpy.data.objects.new("clouds", me); S.sc.collection.objects.link(o)
    for p in me.polygons: p.use_smooth = True
    m = bpy.data.materials.new("cloud"); m.use_nodes = True; nt = m.node_tree; b = nt.nodes["Principled BSDF"]
    geo = nt.nodes.new("ShaderNodeNewGeometry"); sep = nt.nodes.new("ShaderNodeSeparateXYZ"); nt.links.new(geo.outputs["Position"], sep.inputs[0])
    rg = nt.nodes.new("ShaderNodeMapRange"); rg.inputs["From Min"].default_value = z + 20; rg.inputs["From Max"].default_value = z + 200; nt.links.new(sep.outputs["Z"], rg.inputs["Value"])
    ramp = nt.nodes.new("ShaderNodeValToRGB"); ramp.color_ramp.elements[0].color = lin("#9fb0cc"); ramp.color_ramp.elements[1].color = lin("#ffffff")
    nt.links.new(rg.outputs[0], ramp.inputs["Fac"]); nt.links.new(ramp.outputs["Color"], b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = 1.0; b.inputs["Subsurface Weight"].default_value = 0.35; b.inputs["Subsurface Radius"].default_value = (30, 30, 40); b.inputs["Subsurface Scale"].default_value = 1.0
    o.data.materials.append(m); return o

def sky_scene(hdr="kloofendal_43d_clear_puresky", rot=0.0, strength=1.0, sun_e=3.2, deck=True, pct=100, smp=12):
    S.setup(pct, smp)
    d = S.world(hdr, rot, strength)
    S.sun_light(d, sun_e, 0.5)
    if deck: cloud_deck()
    return d

def jet_at(j, loc, yaw=0.0, pitch=0.0, roll=0.0):
    """aircraft pose: yaw about +z (0 = flying along +x), pitch nose up, roll right wing down"""
    j.root.location = V(loc); j.root.rotation_euler = (math.radians(roll), -math.radians(pitch), math.radians(yaw))

def keyframes_linear():
    bpy.context.preferences.edit.keyframe_new_interpolation_type = "LINEAR"

def prop_disc(j, rpm01, theta):
    """spun RAT prop: real blades at low speed, a see-through disc with soft wedges at full speed (what a camera records)"""
    sp = j.rat_spin; ds = [o for o in sp.children if o.name.startswith("rat_disc")]
    if not ds:
        R = 0.5 * (j.F.R / 1.25) ** 0.8 + 0.12; bm = bmesh.new()
        ring = [[V((0.0, math.cos(2 * math.pi * q / 48) * r, math.sin(2 * math.pi * q / 48) * r)) for q in range(48)] for r in (0.1, R * 0.5, R)]
        vs = [[bm.verts.new(p) for p in rr] for rr in ring]
        for i in range(2):
            for q in range(48): bm.faces.new((vs[i][q], vs[i][(q + 1) % 48], vs[i + 1][(q + 1) % 48], vs[i + 1][q]))
        d = J.finish("rat_disc", bm, [], smooth=False); d.parent = sp; d.location = V((0.04, 0, 0))
        m = bpy.data.materials.new("discm"); m.use_nodes = True; nt = m.node_tree; b = nt.nodes["Principled BSDF"]; b.inputs["Base Color"].default_value = lin("#aeb4ba"); b.inputs["Roughness"].default_value = 0.5
        tc = nt.nodes.new("ShaderNodeTexCoord"); sepx = nt.nodes.new("ShaderNodeSeparateXYZ"); nt.links.new(tc.outputs["Object"], sepx.inputs[0])
        at = nt.nodes.new("ShaderNodeMath"); at.operation = "ARCTAN2"; nt.links.new(sepx.outputs["Z"], at.inputs[0]); nt.links.new(sepx.outputs["Y"], at.inputs[1])
        ph = nt.nodes.new("ShaderNodeMath"); ph.operation = "ADD"; nt.links.new(at.outputs[0], ph.inputs[0]); ph.inputs[1].default_value = 0.0; ph.label = "phase"
        w = nt.nodes.new("ShaderNodeMath"); w.operation = "MULTIPLY"; w.inputs[1].default_value = 2.0; nt.links.new(ph.outputs[0], w.inputs[0])
        co = nt.nodes.new("ShaderNodeMath"); co.operation = "COSINE"; nt.links.new(w.outputs[0], co.inputs[0])
        wedge = nt.nodes.new("ShaderNodeMath"); wedge.operation = "MULTIPLY_ADD"; wedge.inputs[1].default_value = 0.35; wedge.inputs[2].default_value = 0.65; nt.links.new(co.outputs[0], wedge.inputs[0])
        ln = nt.nodes.new("ShaderNodeVectorMath"); ln.operation = "LENGTH"; nt.links.new(tc.outputs["Object"], ln.inputs[0])
        rg = nt.nodes.new("ShaderNodeMapRange"); rg.inputs["From Min"].default_value = 0.1; rg.inputs["From Max"].default_value = R; rg.inputs["To Min"].default_value = 1.0; rg.inputs["To Max"].default_value = 0.35
        nt.links.new(ln.outputs["Value"], rg.inputs["Value"])
        al = nt.nodes.new("ShaderNodeMath"); al.operation = "MULTIPLY"; nt.links.new(wedge.outputs[0], al.inputs[0]); nt.links.new(rg.outputs[0], al.inputs[1])
        k = nt.nodes.new("ShaderNodeMath"); k.operation = "MULTIPLY"; k.label = "gain"; k.inputs[1].default_value = 0.0; nt.links.new(al.outputs[0], k.inputs[0]); nt.links.new(k.outputs[0], b.inputs["Alpha"])
        d.data.materials.append(m); ds = [d]
    d = ds[0]; nt = d.data.materials[0].node_tree
    for n in nt.nodes:
        if n.label == "gain": n.inputs[1].default_value = 0.42 * min(1.0, max(0.0, (rpm01 - 0.25) / 0.6))
        if n.label == "phase": n.inputs[1].default_value = theta
    d.hide_render = rpm01 < 0.28
    for piv, sd in j.rat_blades:
        for ch in piv.children: ch.hide_render = rpm01 > 0.9

def cam_track(loc, tgt, lens, roll=0.0):
    c = S.sc.camera; c.location = V(loc); q = (V(tgt) - c.location).to_track_quat("-Z", "Y"); c.rotation_euler = q.to_euler()
    c.data.lens = lens

# ------------------------------------------------------------------ shots
def shot_belly():
    """S13/14: belly of the hero jet in flight, bay doors open, the windmill swings out and spins up"""
    d = sky_scene(rot=200, pct=int(os.environ.get("PCT", "100")), smp=int(os.environ.get("SMP", "14")))
    j = J.build(dict(), dict(), tag="h", gear=False); J.set_glow(j, 0.0)
    jet_at(j, (0, 0, 0), 0, 1.5, 0)
    S.camera((j.spec["bay_x"] + 2.2, -3.0, -3.7), (j.spec["bay_x"] - 0.2, 0, -2.2), 28)
    t0 = 26.1; n = 78
    def pose(f):
        t = t0 + f / FPS
        door = min(1.0, max(0.0, (t - 26.38) / 0.28)); J.set_bay(j, door * door * (3 - 2 * door))
        k = min(1.0, max(0.0, (t - 26.62) / 0.42)); ease = 1 - (1 - k) ** 3 + 0.05 * math.sin(k * math.pi) * (1 - k) * 4
        J.set_rat(j, ease, fold=min(1.0, max(0.0, (t - 26.82) / 0.30)))
        rp = min(1.0, max(0.0, (t - 26.95) / 0.9)); theta = 0.0 if rp == 0 else 40 * (t - 26.95) * rp
        J.spin_rat(j, 0.0); prop_disc(j, rp, theta)
        # whole aircraft: tiny sway so the shot is alive, no shake
        jet_at(j, (0, 0, 0), 0.5 * math.sin(t * 0.7), 1.5 + 0.4 * math.sin(t * 0.9), 1.0 * math.sin(t * 0.55))
    return j, n, pose, dict(t0=t0)

def shot_glide():
    """S17: dead-stick glide over the cloud deck with the windmill whirring under the belly (camera runs alongside)"""
    d = sky_scene(rot=130, pct=int(os.environ.get("PCT", "100")), smp=int(os.environ.get("SMP", "14")))
    j = J.build(dict(), dict(), tag="h", gear=False); J.set_glow(j, 0.0)
    J.set_bay(j, 1); J.set_rat(j, 1)
    S.camera((-9, -33, -3.5), (0, 0, 0.3), 34, fstop=None)
    t0 = 34.3; n = 118
    def pose(f):
        t = f / FPS
        jet_at(j, (-2.5 + 0.9 * t, 0, 0.35 * math.sin(t * 0.8)), -2.0 + 2.5 * t / 4, -2.5, -4.0 + 8 * t / 4 * 0 + 1.2 * math.sin(t * 0.6))
        prop_disc(j, 1.0, 0.6 * t)
        for nm, a in (("flapL", 12), ("flapR", 12)): J.set_surface(j, nm, a)
        for e in j.engines: e.rotation_euler = (t * 0.9, 0, 0)
    return j, n, pose, dict(t0=t0)

SHOTS = {"belly": shot_belly, "glide": shot_glide}

if __name__ == "__main__":
    out, name, mode = os.path.abspath(sys.argv[1]), sys.argv[2], sys.argv[3]; os.makedirs(out, exist_ok=True); t00 = time.time()
    j, n, pose, meta = SHOTS[name]()
    sc = S.sc; r = sc.render
    if mode == "still":
        f = int(sys.argv[4]) if len(sys.argv) > 4 else 0
        pose(f); r.filepath = os.path.join(out, f"{name}_{f:03d}.jpg"); bpy.ops.render.render(write_still=True); print("DONE", name, f, f"{time.time() - t00:.0f}s")
    else:
        first, last, step = (int(a) for a in sys.argv[4:7]) if len(sys.argv) > 6 else (0, n, 1)
        os.makedirs(os.path.join(out, name), exist_ok=True)
        for f in range(first, min(last, n), step):
            p = os.path.join(out, name, f"f{f:04d}.jpg")
            if os.path.exists(p): continue
            pose(f); r.filepath = p; t1 = time.time(); bpy.ops.render.render(write_still=True); print("DONE", name, f, f"{time.time() - t1:.1f}s", flush=True)
