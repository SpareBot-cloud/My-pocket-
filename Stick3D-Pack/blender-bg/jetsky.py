# Sky shots of the jet-windmill Short: cloud deck far below, jets in flight. usage: python jetsky.py <out> <shot> still|seq [first last step]
import sys, os, math, json, time, random
import bpy, bmesh
from mathutils import Vector, Matrix, noise
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import jet as J
import jetscene as S
from jet import V, lin, mat

FPS = 30
BLUE = dict(stripe="#e8a22a", stripe2="#1f4f94", tail="#1c4a8c", belly="#1c4a8c", engine="#1c4a8c")
RED = dict(stripe="#2b2d33", stripe2="#c02a24", tail="#b32620", belly="#b32620", engine="#b32620")

def cloud_deck(z=-2200.0, size=100000.0, n=380, seed=3.0, bright=1.0):
    """sea of cumulus seen from above: displaced grid, white with blue-grey shade, hazing out to the horizon"""
    bm = bmesh.new(); bmesh.ops.create_grid(bm, x_segments=n, y_segments=n, size=1.0)
    for v in bm.verts:  # fine grid under the camera, coarse near the horizon
        v.co.x, v.co.y = (math.copysign(abs(c) ** 2.3, c) * size / 2 for c in (v.co.x, v.co.y)); x, y = v.co.x, v.co.y
        b = noise.fractal(Vector((x * 0.00045 + seed, y * 0.00045, 0.5)), 1.0, 2.0, 5)
        c = noise.fractal(Vector((x * 0.0022, y * 0.0022 + seed, 1.3)), 1.0, 2.0, 4)
        h = max(0.0, b * 1.4 + 0.4) ** 1.3 * 420.0 + c * 95.0
        v.co.z = z + h
    me = bpy.data.meshes.new("clouds"); bm.to_mesh(me); bm.free(); o = bpy.data.objects.new("clouds", me); S.sc.collection.objects.link(o)
    for p in me.polygons: p.use_smooth = True
    m = bpy.data.materials.new("cloud"); m.use_nodes = True; nt = m.node_tree; b = nt.nodes["Principled BSDF"]
    geo = nt.nodes.new("ShaderNodeNewGeometry"); sep = nt.nodes.new("ShaderNodeSeparateXYZ"); nt.links.new(geo.outputs["Position"], sep.inputs[0])
    rg = nt.nodes.new("ShaderNodeMapRange"); rg.inputs["From Min"].default_value = z + 20; rg.inputs["From Max"].default_value = z + 430; nt.links.new(sep.outputs["Z"], rg.inputs["Value"])
    ramp = nt.nodes.new("ShaderNodeValToRGB"); ramp.color_ramp.elements[0].color = lin("#7f95bb"); ramp.color_ramp.elements[1].color = lin("#ffffff")
    nt.links.new(rg.outputs[0], ramp.inputs["Fac"]); nt.links.new(ramp.outputs["Color"], b.inputs["Base Color"])
    ln = nt.nodes.new("ShaderNodeVectorMath"); ln.operation = "LENGTH"; xy = nt.nodes.new("ShaderNodeCombineXYZ")
    nt.links.new(sep.outputs["X"], xy.inputs["X"]); nt.links.new(sep.outputs["Y"], xy.inputs["Y"]); nt.links.new(xy.outputs[0], ln.inputs[0])
    fd = nt.nodes.new("ShaderNodeMapRange"); fd.inputs["From Min"].default_value = size * 0.26; fd.inputs["From Max"].default_value = size * 0.46; fd.inputs["To Min"].default_value = 1.0; fd.inputs["To Max"].default_value = 0.0
    nt.links.new(ln.outputs["Value"], fd.inputs["Value"]); nt.links.new(fd.outputs[0], b.inputs["Alpha"])
    b.inputs["Roughness"].default_value = 1.0; b.inputs["Subsurface Weight"].default_value = 0.35; b.inputs["Subsurface Radius"].default_value = (30, 30, 40); b.inputs["Subsurface Scale"].default_value = 1.0
    o.data.materials.append(m); m.surface_render_method = 'BLENDED' if hasattr(m, 'surface_render_method') else None
    return o

def haze_below_horizon(top="#dfeafa", bot="#b9cdea", gain=1.5):
    nt = S.sc.world.node_tree; bg = nt.nodes["Background"]; src = bg.inputs[0].links[0].from_socket
    tc = nt.nodes.new("ShaderNodeTexCoord"); sep = nt.nodes.new("ShaderNodeSeparateXYZ"); nt.links.new(tc.outputs["Generated"], sep.inputs[0])
    up = nt.nodes.new("ShaderNodeMapRange"); up.inputs["From Min"].default_value = 0.0; up.inputs["From Max"].default_value = 0.16; up.interpolation_type = "SMOOTHSTEP"; nt.links.new(sep.outputs["Z"], up.inputs["Value"])
    dn = nt.nodes.new("ShaderNodeMapRange"); dn.inputs["From Min"].default_value = -0.35; dn.inputs["From Max"].default_value = 0.0; nt.links.new(sep.outputs["Z"], dn.inputs["Value"])
    hz = nt.nodes.new("ShaderNodeMix"); hz.data_type = "RGBA"; hz.inputs[6].default_value = [c * gain for c in lin(bot)[:3]] + [1]; hz.inputs[7].default_value = [c * gain for c in lin(top)[:3]] + [1]; nt.links.new(dn.outputs[0], hz.inputs[0])
    mx = nt.nodes.new("ShaderNodeMix"); mx.data_type = "RGBA"; nt.links.new(up.outputs[0], mx.inputs[0]); nt.links.new(hz.outputs[2], mx.inputs[6]); nt.links.new(src, mx.inputs[7]); nt.links.new(mx.outputs[2], bg.inputs[0])

def sky_scene(hdr="kloofendal_43d_clear_puresky", rot=0.0, strength=0.72, sun_e=4.6, deck=True, pct=100, smp=12):
    S.setup(pct, smp)
    d = S.world(hdr, rot, strength); haze_below_horizon()
    S.sun_light(d, sun_e, 0.5, (1.0, 0.93, 0.83))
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
        R = (0.62 * (j.F.R / 1.25) ** 0.8) * j.spec.get("rat_k", 1.0); bm = bmesh.new()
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
        tr = nt.nodes.new("ShaderNodeValToRGB"); tr.color_ramp.elements[0].position = 0.8; tr.color_ramp.elements[0].color = lin("#c9d0d6"); tr.color_ramp.elements[1].position = 0.84; tr.color_ramp.elements[1].color = lin("#ff7a12")
        dv = nt.nodes.new("ShaderNodeMath"); dv.operation = "DIVIDE"; dv.inputs[1].default_value = R; nt.links.new(ln.outputs["Value"], dv.inputs[0]); nt.links.new(dv.outputs[0], tr.inputs[0]); nt.links.new(tr.outputs[0], b.inputs["Base Color"])
        rg = nt.nodes.new("ShaderNodeMapRange"); rg.inputs["From Min"].default_value = 0.1; rg.inputs["From Max"].default_value = R; rg.inputs["To Min"].default_value = 1.0; rg.inputs["To Max"].default_value = 0.75
        nt.links.new(ln.outputs["Value"], rg.inputs["Value"])
        al = nt.nodes.new("ShaderNodeMath"); al.operation = "MULTIPLY"; nt.links.new(wedge.outputs[0], al.inputs[0]); nt.links.new(rg.outputs[0], al.inputs[1])
        k = nt.nodes.new("ShaderNodeMath"); k.operation = "MULTIPLY"; k.label = "gain"; k.inputs[1].default_value = 0.0; nt.links.new(al.outputs[0], k.inputs[0]); nt.links.new(k.outputs[0], b.inputs["Alpha"])
        d.data.materials.append(m); ds = [d]
    d = ds[0]; nt = d.data.materials[0].node_tree
    for n in nt.nodes:
        if n.label == "gain": n.inputs[1].default_value = 0.8 * min(1.0, max(0.0, (rpm01 - 0.25) / 0.6))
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
    j = J.build(dict(), BLUE, tag="h", gear=False); J.set_glow(j, 0.0)
    jet_at(j, (0, 0, 0), 0, 1.5, 0)
    S.camera((j.spec["bay_x"] + 1.9, -2.4, -3.2), (j.spec["bay_x"] - 0.15, 0, -2.15), 30)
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
    j = J.build(dict(), BLUE, tag="h", gear=False); J.set_glow(j, 0.0)
    J.set_bay(j, 1); J.set_rat(j, 1)
    S.camera((9.5, -15.0, -4.6), (0.9, 0, -0.3), 30, fstop=None)
    t0 = 34.3; n = 118
    def pose(f):
        t = f / FPS
        jet_at(j, (-2.5 + 0.9 * t, 0, 0.35 * math.sin(t * 0.8)), -2.0 + 2.5 * t / 4, -2.5, -4.0 + 8 * t / 4 * 0 + 1.2 * math.sin(t * 0.6))
        prop_disc(j, 1.0, 0.6 * t)
        for nm, a in (("flapL", 12), ("flapR", 12)): J.set_surface(j, nm, a)
        for e in j.engines: e.rotation_euler = (t * 0.9, 0, 0)
    return j, n, pose, dict(t0=t0)

RIVAL = dict(L=21.6, D=2.6, span=10.0)

def shot_climb():
    """S6: both jets climb into the sun, then cut their engines (glow off at t=16.07)"""
    d = sky_scene(rot=40, pct=int(os.environ.get("PCT", "100")), smp=int(os.environ.get("SMP", "14")))
    h = J.build(dict(), BLUE, tag="h", gear=False); r = J.build(RIVAL, RED, tag="r", gear=False)
    S.camera((-27, -17, -5.5), (4, 0, 2.6), 30)
    n = 106; t0 = 13.8
    def pose(f):
        t = t0 + f / FPS; u = f / FPS; cut = 1.0 if t < 16.07 else max(0.0, 1 - (t - 16.07) / 0.35) * (0.4 + 0.6 * (math.sin(t * 70) > 0))
        for j in (h, r): J.set_glow(j, cut)
        nose = 13 - 11 * min(1.0, max(0.0, (t - 16.07) / 1.1)) ** 1.5
        jet_at(h, (-1 + 2.6 * u, -3.0, -3.6 + 0.5 * u), 8, nose, -6 + 1.5 * math.sin(t))
        jet_at(r, (3 + 2.2 * u, 5.0, 6.6 + 0.4 * u), 8, nose, 4 - 1.0 * math.sin(t * 0.8))
    return h, n, pose, dict(t0=t0)

def shot_rival_ext():
    """S9: rival's jet, moving surfaces drink battery power: ailerons, flaps, elevators, rudder work"""
    d = sky_scene(rot=120, pct=int(os.environ.get("PCT", "100")), smp=int(os.environ.get("SMP", "14")))
    r = J.build(RIVAL, RED, tag="r", gear=False); J.set_glow(r, 0.0)
    S.camera((-19.0, -9.5, 7.0), (0.2, -0.6, 0.3), 34)
    n = 78; t0 = 20.28
    def pose(f):
        t = f / FPS; w = math.sin(t * 5.0)
        J.set_surface(r, "aileronL", 16 * w); J.set_surface(r, "aileronR", -16 * w); J.set_surface(r, "elevL", 14 * math.sin(t * 4.1)); J.set_surface(r, "elevR", 14 * math.sin(t * 4.1))
        J.set_surface(r, "rudder", 18 * math.sin(t * 3.3)); J.set_surface(r, "flapL", 10 + 6 * w); J.set_surface(r, "flapR", 10 + 6 * w)
        jet_at(r, (0, 0, 0), 12, -2, -8 * w * 0.3)
    return r, n, pose, dict(t0=t0)

def shot_air_belly():
    """outro: the same windmill drops from an airliner's belly, 69 people aboard"""
    d = sky_scene(rot=300, pct=int(os.environ.get("PCT", "100")), smp=int(os.environ.get("SMP", "14")))
    a = J.build(J.SPEC_AIR, dict(stripe="#c0392b", stripe2="#e8e8e8", tail="#c0392b"), tag="a", gear=False); J.set_glow(a, 0.0)
    J.set_bay(a, 1); J.set_rat(a, 1)
    bx = a.spec["bay_x"]
    S.camera((bx + 4.6, -7.0, -5.6), (bx - 0.3, 0.0, -2.75), 34)
    n = 90; t0 = 43.0
    def pose(f):
        t = f / FPS; prop_disc(a, 1.0, 0.7 * t); jet_at(a, (0, 0, 0), 0, 1.2, 1.0 * math.sin(t * 0.5))
    return a, n, pose, dict(t0=t0)

def shot_air_glide():
    """outro: dead-stick glide of the airliner, engines windmilling, over the cloud deck"""
    d = sky_scene(rot=250, pct=int(os.environ.get("PCT", "100")), smp=int(os.environ.get("SMP", "14")))
    a = J.build(J.SPEC_AIR, dict(stripe="#c0392b", stripe2="#e8e8e8", tail="#c0392b"), tag="a", gear=False); J.set_glow(a, 0.0)
    J.set_bay(a, 1); J.set_rat(a, 1)
    S.camera((-16, -48, -4.5), (0, 0, -0.8), 32)
    n = 150; t0 = 50.33
    def pose(f):
        t = f / FPS; prop_disc(a, 1.0, 0.7 * t); jet_at(a, (-3 + 2.0 * t, 0, 0.5 * math.sin(t * 0.6)), -3 + 1.5 * t / 3.9, -3.0, 1.5 * math.sin(t * 0.5))
        for e in a.engines: e.rotation_euler = (t * 0.7, 0, 0)
    return a, n, pose, dict(t0=t0)

SHOTS = {"belly": shot_belly, "glide": shot_glide, "climb": shot_climb, "rival_ext": shot_rival_ext, "air_belly": shot_air_belly, "air_glide": shot_air_glide}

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
