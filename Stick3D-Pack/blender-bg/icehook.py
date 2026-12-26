# Exterior of the frozen-lake truck Short: the hook (low-angle tracking beside the front-left tyre, then a low front view) and the
# overhead loop shot. The truck moves over a static lake; the camera follows it. Motion blur = several sub-frames averaged.
# usage: python icehook.py <outdir> <shot> <t0> [t1 ...]  |  <t0> <t1> step      shots: hookA, hookB, hook (A until 2.9 s then B), over
#        env PCT, SMP (per sub-frame), MB (sub-frames, default 4), REDO
import sys, os, math, json, random
import numpy as np
import bpy, bmesh
from mathutils import Vector, Matrix
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import jetscene as JS
JS.PH = os.path.expanduser(os.environ.get("ICE_PH", "~/.cache/ice_ph"))
import truck as TR, ice_state as S
from jet import mat, lin, box, tube, loft, finish, V

class Ctx: pass
C = Ctx()
CUT = 2.9      # hook A -> B

def world(strength=1.0, rot=200.0, twilight=True):
    sc = C.sc; w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True; nt = w.node_tree
    for n in list(nt.nodes):
        if n.type != "OUTPUT_WORLD": nt.nodes.remove(n)
    out = nt.nodes["World Output"]; env = nt.nodes.new("ShaderNodeTexEnvironment"); env.image = bpy.data.images.load(os.path.join(JS.PH, "moonlit_golf.hdr"))
    tc = nt.nodes.new("ShaderNodeTexCoord"); mp = nt.nodes.new("ShaderNodeMapping"); mp.inputs["Rotation"].default_value = (0, 0, math.radians(rot))
    nt.links.new(tc.outputs["Generated"], mp.inputs["Vector"]); nt.links.new(mp.outputs["Vector"], env.inputs["Vector"])
    tint = nt.nodes.new("ShaderNodeMix"); tint.data_type = "RGBA"; tint.blend_type = "MULTIPLY"; tint.inputs[0].default_value = 1.0; tint.inputs[7].default_value = (0.55, 0.8, 1.0, 1)
    nt.links.new(env.outputs["Color"], tint.inputs[6])
    # twilight band: lift the horizon with a cold glow (#0E2A47 sky)
    sep = nt.nodes.new("ShaderNodeSeparateXYZ"); nt.links.new(tc.outputs["Object"], sep.inputs[0])
    mr = nt.nodes.new("ShaderNodeMapRange"); mr.inputs["From Min"].default_value = 0.0; mr.inputs["From Max"].default_value = 0.35; mr.inputs["To Min"].default_value = 1.0; mr.inputs["To Max"].default_value = 0.0; mr.clamp = True; nt.links.new(sep.outputs["Z"], mr.inputs["Value"])
    glow = nt.nodes.new("ShaderNodeMix"); glow.data_type = "RGBA"; glow.blend_type = "ADD"; nt.links.new(mr.outputs[0], glow.inputs[0]); nt.links.new(tint.outputs[2], glow.inputs[6]); glow.inputs[7].default_value = (0.012, 0.055, 0.13, 1)
    bg = nt.nodes.new("ShaderNodeBackground"); bg.inputs["Strength"].default_value = strength; nt.links.new(glow.outputs[2], bg.inputs["Color"]); nt.links.new(bg.outputs[0], out.inputs[0])

def lake_mat():
    m = bpy.data.materials.new("lake"); m.use_nodes = True; nt = m.node_tree; b = nt.nodes["Principled BSDF"]
    g = nt.nodes.new("ShaderNodeNewGeometry")
    n1 = nt.nodes.new("ShaderNodeTexNoise"); n1.inputs["Scale"].default_value = 0.22; n1.inputs["Detail"].default_value = 7; nt.links.new(g.outputs["Position"], n1.inputs["Vector"])
    ramp = nt.nodes.new("ShaderNodeValToRGB"); ramp.color_ramp.elements[0].position = 0.38; ramp.color_ramp.elements[0].color = lin("#26506f"); ramp.color_ramp.elements[1].position = 0.66; ramp.color_ramp.elements[1].color = lin("#7ea5c0"); nt.links.new(n1.outputs["Fac"], ramp.inputs["Fac"])
    vo = nt.nodes.new("ShaderNodeTexVoronoi"); vo.feature = "DISTANCE_TO_EDGE"; vo.inputs["Scale"].default_value = 0.7; nt.links.new(g.outputs["Position"], vo.inputs["Vector"])
    vo2 = nt.nodes.new("ShaderNodeTexVoronoi"); vo2.feature = "DISTANCE_TO_EDGE"; vo2.inputs["Scale"].default_value = 3.0; nt.links.new(g.outputs["Position"], vo2.inputs["Vector"])
    l1 = nt.nodes.new("ShaderNodeMath"); l1.operation = "LESS_THAN"; nt.links.new(vo.outputs["Distance"], l1.inputs[0]); l1.inputs[1].default_value = 0.0035
    l2 = nt.nodes.new("ShaderNodeMath"); l2.operation = "LESS_THAN"; nt.links.new(vo2.outputs["Distance"], l2.inputs[0]); l2.inputs[1].default_value = 0.005
    ls = nt.nodes.new("ShaderNodeMath"); ls.operation = "ADD"; nt.links.new(l1.outputs[0], ls.inputs[0]); nt.links.new(l2.outputs[0], ls.inputs[1])
    cc = nt.nodes.new("ShaderNodeMix"); cc.data_type = "RGBA"; nt.links.new(ls.outputs[0], cc.inputs[0]); cc.inputs[0].default_value = 0.0; nt.links.new(ramp.outputs[0], cc.inputs[6]); cc.inputs[7].default_value = lin("#8db3cc")
    # snow dust
    n2 = nt.nodes.new("ShaderNodeTexNoise"); n2.inputs["Scale"].default_value = 0.5; n2.inputs["Detail"].default_value = 9; nt.links.new(g.outputs["Position"], n2.inputs["Vector"])
    sn = nt.nodes.new("ShaderNodeMapRange"); sn.inputs["From Min"].default_value = 0.56; sn.inputs["From Max"].default_value = 0.66; nt.links.new(n2.outputs["Fac"], sn.inputs["Value"])
    mx = nt.nodes.new("ShaderNodeMix"); mx.data_type = "RGBA"; nt.links.new(sn.outputs[0], mx.inputs[0]); nt.links.new(cc.outputs[2], mx.inputs[6]); mx.inputs[7].default_value = lin("#a9c3d8"); nt.links.new(mx.outputs[2], b.inputs["Base Color"])
    rr = nt.nodes.new("ShaderNodeMath"); rr.operation = "MULTIPLY_ADD"; nt.links.new(sn.outputs[0], rr.inputs[0]); rr.inputs[1].default_value = 0.7; rr.inputs[2].default_value = 0.10; nt.links.new(rr.outputs[0], b.inputs["Roughness"])
    bn = nt.nodes.new("ShaderNodeTexNoise"); bn.inputs["Scale"].default_value = 55; bn.inputs["Detail"].default_value = 9; nt.links.new(g.outputs["Position"], bn.inputs["Vector"])
    ba = nt.nodes.new("ShaderNodeMath"); ba.operation = "ADD"; nt.links.new(bn.outputs["Fac"], ba.inputs[0]); nt.links.new(ls.outputs[0], ba.inputs[1]); ba.inputs[1].default_value = 0.0
    bp = nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = 0.35; bp.inputs["Distance"].default_value = 0.01; nt.links.new(bn.outputs["Fac"], bp.inputs["Height"]); nt.links.new(bp.outputs["Normal"], b.inputs["Normal"])
    b.inputs["Coat Weight"].default_value = 0.8; b.inputs["Coat Roughness"].default_value = 0.04; b.inputs["Subsurface Weight"].default_value = 0.2; b.inputs["Subsurface Radius"].default_value = (0.3, 0.7, 1.0)
    return m

def snow_mat():
    m = bpy.data.materials.new("snow"); m.use_nodes = True; nt = m.node_tree; b = nt.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = lin("#e9f0f6"); b.inputs["Roughness"].default_value = 0.85; b.inputs["Subsurface Weight"].default_value = 0.4; b.inputs["Subsurface Radius"].default_value = (0.5, 0.7, 1.0)
    g = nt.nodes.new("ShaderNodeNewGeometry"); n = nt.nodes.new("ShaderNodeTexNoise"); n.inputs["Scale"].default_value = 18; n.inputs["Detail"].default_value = 9; nt.links.new(g.outputs["Position"], n.inputs["Vector"])
    bp = nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = 0.3; bp.inputs["Distance"].default_value = 0.02; nt.links.new(n.outputs["Fac"], bp.inputs["Height"]); nt.links.new(bp.outputs["Normal"], b.inputs["Normal"])
    return m

def terrain(name, w, d, nx, ny, hfn, m, loc=(0, 0, 0)):
    bm = bmesh.new()
    vs = [[bm.verts.new((loc[0] + (i / (nx - 1) - 0.5) * w, loc[1] + (j / (ny - 1) - 0.5) * d, hfn(i / (nx - 1), j / (ny - 1)))) for i in range(nx)] for j in range(ny)]
    for j in range(ny - 1):
        for i in range(nx - 1): bm.faces.new((vs[j][i], vs[j][i + 1], vs[j + 1][i + 1], vs[j + 1][i]))
    return finish(name, bm, [m], crease=80.0)

def build_lake(extent=2600):
    """ice plane, plowed-road snow berms, orange road flags, far shore with spruce and lights"""
    ice = lake_mat()
    p = JS.plane("lake", extent, extent, ice, loc=(0, 0, 0))
    rng = random.Random(9); sn = snow_mat()
    # snow berms either side of the plowed road (long ridges), x from -50 to 4000
    for side in (-1, 1):
        L = 4200; nx = 900
        hfn = lambda u, v, side=side: 0.55 * math.exp(-((v - 0.5) * 7) ** 2) * (0.7 + 0.5 * math.sin(u * 340 + side) * math.sin(u * 77 + 2 * side))
        o = terrain("berm", L, 7.0, nx, 9, hfn, sn, loc=(L / 2 - 80, side * 11.5, 0.0))
    # road flags: pole + orange reflective flag every 60 m on the left berm
    fm = mat("flag", "#ff6a10", 0.5, 0.0, emit="#ff5a00", estr=0.6); pm = mat("pole", "#3a3028", 0.7)
    bm = bmesh.new(); bf = bmesh.new()
    for k in range(0, 70):
        x = -60 + k * 60.0
        bmesh.ops.create_cone(bm, cap_ends=True, segments=6, radius1=0.025, radius2=0.025, depth=2.2, matrix=Matrix.Translation((x, 9.2, 1.1)))
        bmesh.ops.create_cube(bf, size=1.0, matrix=Matrix.Translation((x, 9.2, 1.9)) @ Matrix.Diagonal((0.02, 0.5, 0.34, 1.0)))
    for bb, mm, nm in ((bm, pm, "poles"), (bf, fm, "flags")):
        me = bpy.data.meshes.new(nm); bb.to_mesh(me); bb.free(); me.materials.append(mm); bpy.context.scene.collection.objects.link(bpy.data.objects.new(nm, me))
    # far shore
    sh = mat("shore", "#050a0f", 0.9)
    hf = lambda u, v: 22 * (math.sin(u * 17) * 0.3 + 0.6) * max(0.0, 1 - abs(v - 0.5) * 2) + 6
    terrain("shore", 3600, 260, 260, 6, hf, sh, loc=(2300, 0, 0)).rotation_euler = (0, 0, math.radians(90))
    tm = mat("spruce", "#030609", 0.9); bm = bmesh.new()
    for i in range(380):
        yy = rng.uniform(-1500, 1500); xx = 2200 + rng.uniform(0, 100); h = rng.uniform(14, 28)
        bmesh.ops.create_cone(bm, cap_ends=False, segments=7, radius1=h * 0.16, radius2=0.2, depth=h, matrix=Matrix.Translation((xx, yy, h / 2 + 4)))
    me = bpy.data.meshes.new("spruce"); bm.to_mesh(me); bm.free(); me.materials.append(tm); bpy.context.scene.collection.objects.link(bpy.data.objects.new("spruce", me))
    lm = mat("lodge", "#ffcf80", 0.5, 0.0, emit="#ffb860", estr=40.0)
    for yy in (-120, -95, -60, 150): box("lodge", (2195, yy, 7), (3, 5, 3), lm)

def beam(parent, loc):
    """volumetric headlight cone (real scattering in a closed cone mesh, lit by the lamp's spot)"""
    bpy.ops.mesh.primitive_cone_add(vertices=32, radius1=0.05, radius2=7.0, depth=45.0, location=(0, 0, 0), rotation=(0, math.radians(90), 0)); o = bpy.context.object
    o.parent = parent; o.location = (loc[0] + 22.5, loc[1], loc[2] - 0.4)
    m = bpy.data.materials.new("beam"); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); out = nt.nodes.new("ShaderNodeOutputMaterial")
    vs = nt.nodes.new("ShaderNodeVolumeScatter"); vs.inputs["Density"].default_value = 0.05; vs.inputs["Anisotropy"].default_value = 0.55; vs.inputs["Color"].default_value = (0.85, 0.92, 1.0, 1)
    nt.links.new(vs.outputs[0], out.inputs["Volume"]); o.data.materials.append(m); o.visible_shadow = False; return o

def flurries(n=420, seed=4):
    rng = random.Random(seed); m = mat("flake", "#ffffff", 0.9, 0.0, emit="#e8f4ff", estr=1.2); fl = []
    for i in range(n):
        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1, radius=1.0); o = bpy.context.object; o.data.materials.append(m); s = rng.uniform(0.008, 0.028); o.scale = (s, s, s)
        fl.append(dict(o=o, p=(rng.uniform(-14, 10), rng.uniform(-6, 6), rng.uniform(0.0, 4.5)), ph=rng.random() * 6.28, fall=rng.uniform(0.3, 1.1)))
    return fl

def build():
    C.sc = sc = JS.setup(int(os.environ.get("PCT", "100")), int(os.environ.get("SMP", "10"))); sc.cycles.transparent_max_bounces = 16; sc.cycles.volume_max_steps = 64
    world(1.3); C.T = T = TR.build("a"); build_lake()
    C.lamps = []
    for sgn_ in (-1, 1):
        bpy.ops.object.light_add(type="SPOT"); s = bpy.context.object; s.data.spot_size = math.radians(46); s.data.spot_blend = 0.75; s.data.energy = 26000; s.data.shadow_soft_size = 0.15; s.data.color = (1.0, 0.94, 0.82)
        s.parent = T.root; s.location = (1.12, sgn_ * 0.8, 1.33); s.rotation_euler = (0, math.radians(90 + 4), 0); C.lamps.append(s); beam(T.root, (1.1, sgn_ * 0.8, 1.33))
    bpy.ops.object.light_add(type="AREA"); k = bpy.context.object; k.data.size = 40; k.data.energy = 14000; k.data.color = (0.5, 0.72, 1.0); k.location = (0, -30, 30); k.rotation_euler = (math.radians(30), 0, 0); k.data.use_shadow = True; C.key = k
    C.fl = flurries(); C.cam = JS.camera((0, 0, 1), (1, 0, 1), lens=30, fstop=2.8)

def tpose(t):
    x = S.xt(t); C.T.root.location = (x, 0, 0); C.T.root.rotation_euler = (0, 0, 0)
    for a in C.T.front + C.T.drive + C.T.trail: a.location.z = TR.R_TIRE + 0.004 * math.sin(t * 61 + a.location.x) + 0.003 * math.sin(t * 97)   # tyre buzz over rough ice
    TR.spin(C.T, x / TR.R_TIRE); return x

WIN = ((-1.70, -2.86), (2.08, 2.74), 1.25)     # driver's window: x front/back, z sill/top, y of the glass

def open_window():
    """driver's glass rolled down for the window shot: dim cab behind the opening, chrome frame; Remotion draws the driver inside"""
    m = bpy.data.materials.new("cabinside"); m.use_nodes = True; nt = m.node_tree; b = nt.nodes["Principled BSDF"]
    tc = nt.nodes.new("ShaderNodeTexCoord"); sep = nt.nodes.new("ShaderNodeSeparateXYZ"); nt.links.new(tc.outputs["Generated"], sep.inputs[0])
    ramp = nt.nodes.new("ShaderNodeValToRGB"); ramp.color_ramp.elements[0].color = lin("#3a2414"); ramp.color_ramp.elements[1].color = lin("#0c0a0a"); nt.links.new(sep.outputs["Z"], ramp.inputs["Fac"])
    b.inputs["Base Color"].default_value = (0, 0, 0, 1); b.inputs["Roughness"].default_value = 1.0; nt.links.new(ramp.outputs[0], b.inputs["Emission Color"]); b.inputs["Emission Strength"].default_value = 1.0
    for o in C.T.parts:
        if o.location.y > 0 and o.name.startswith("dglass"): o.data.materials[0] = m
        if o.location.y > 0 and o.name.startswith("pillar"): o.hide_render = True
    (xf, xb), (za, zb), y = WIN; ch = TR.chrome()
    for a, c in (((xf, za), (xb, za)), ((xb, za), (xb, zb)), ((xb, zb), (xf, zb)), ((xf, zb), (xf, za))): tube("wframe", (a[0], y + 0.015, a[1]), (c[0], y + 0.015, c[1]), 0.022, ch, n=10).parent = C.T.root

def cam_pose(shot, t, x):
    if shot in ("hookA",) or (shot == "hook" and t < CUT):
        u = S.ss(0, CUT, t); loc = (x + 2.4 - 0.5 * u, 1.9 + 0.1 * u, 0.30 + 0.05 * u + 0.02 * math.sin(t * 7)); tgt = (x + 0.25, 0.9, 0.72 + 0.05 * u); lens = 30; fs = 3.2; foc = (Vector(tgt) - Vector(loc)).length * 0.95
    elif shot in ("hookB",) or shot == "hook":
        u = S.ss(CUT, 5.65, t); loc = (x + 6.0 - 1.0 * u, 2.0 - 1.7 * u, 0.50 + 0.30 * u); tgt = (x + 0.9, 0.0, 1.45); lens = 32; fs = 3.5; foc = (Vector(tgt) - Vector(loc)).length * 0.9
    elif shot == "window":
        loc = (x - 1.05, 5.05, 2.05); tgt = (x - 2.22, 1.24, 1.86); lens = 70; fs = 1.4; foc = (Vector(tgt) - Vector(loc)).length
    elif shot == "over":
        k = S.ss(S.W["loop"], S.W["end"] + 0.4, t); h = 150 * (1 - k) ** 1.6 + 0.30
        loc = (x - 4.0 * (1 - k) + 22 * (1 - k) ** 2 + 2.4 * k * k, 4.0 * (1 - k) + 1.9 * k + 6 * (1 - k) ** 2, h)   # ends on the opening frame (loop)
        tgt = (x + 12 * (1 - k) + 0.25 * k - 14 * k * (1 - k), 0.5 * (1 - k) + 0.9 * k, 0.72 * k); lens = 30 + 14 * (1 - k); fs = 4.0; foc = (Vector(tgt) - Vector(loc)).length
    else: raise SystemExit("shot?")
    c = C.cam; c.location = Vector(loc); c.rotation_euler = (Vector(tgt) - c.location).to_track_quat("-Z", "Y").to_euler(); c.data.lens = lens
    c.data.dof.use_dof = True; c.data.dof.aperture_fstop = fs; c.data.dof.focus_distance = max(0.3, foc)

def flakes(t, x, shot):
    for f in C.fl:
        px, py, pz = f["p"]; z = (pz - (t * f["fall"])) % 4.5; xx = x + px + 1.5 * math.sin(t * 0.8 + f["ph"]) - (t * 0.0); f["o"].location = (xx - 4.0 * 0, py + 0.4 * math.sin(t * 1.3 + f["ph"]), z)

import time
def main():
    T0 = time.time(); out, shot = sys.argv[1], sys.argv[2]; args = sys.argv[3:]; os.makedirs(out, exist_ok=True); build(); print("BUILD", round(time.time() - T0, 1), "s", flush=True)
    if args and args[-1] == "step":
        t0, t1 = float(args[0]), float(args[1]); fps = float(os.environ.get("FPS", "15")); ts = [t0 + i / fps for i in range(int((t1 - t0) * fps) + 1)]
    else: ts = [float(a) for a in args]
    K = int(os.environ.get("MB", "4")); sc = C.sc; fps = 15.0
    if shot == "window":
        open_window(); C.T.root.location = (0, 0, 0)
        for t in ts:
            cam_pose(shot, t, 0.0); flakes(t, 0.0, shot)
            for fl_ in C.fl: fl_["o"].hide_render = (fl_["o"].location - C.cam.location).length < 3.0
            f = os.path.join(out, "window.jpg")   # one still; Remotion animates the push-in and the driver; sc.render.filepath = f; bpy.ops.render.render(write_still=True)
            c = C.cam; bpy.context.view_layer.update(); json.dump({"M": [list(r) for r in c.matrix_world.inverted()], "f": c.data.lens / 36 * 720, "w": 720, "h": 1280}, open(f[:-4] + ".json", "w")); print("DONE", f, round(time.time() - T0, 1), "s", flush=True)
        return
    for t in ts:
        f = os.path.join(out, f"{shot}_{t:07.3f}.jpg")
        if os.path.exists(f) and not os.environ.get("REDO"): continue
        acc = None
        for k in range(K):
            tt = t + ((k + 0.5) / K - 0.5) * (0.5 / fps)      # 180 degree shutter
            x = tpose(tt); cam_pose(shot, tt, x); flakes(tt, x, shot)
            tmp = f + f".{k}.png"; sc.render.image_settings.file_format = "PNG"; sc.render.filepath = tmp; bpy.ops.render.render(write_still=True)
            from PIL import Image
            a = (np.asarray(Image.open(tmp).convert("RGB"), np.float32) / 255.0) ** 2.2; acc = a if acc is None else acc + a; os.remove(tmp)
        Image.fromarray((np.clip(acc / K, 0, 1) ** (1 / 2.2) * 255).astype(np.uint8)).save(f, quality=93)
        x = S.xt(t); json.dump({"x": x}, open(f[:-4] + ".json", "w")); print("DONE", f, round(time.time() - T0, 1), "s", flush=True)

if __name__ == "__main__": main()
