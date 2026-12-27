# Shot F of the Turbinia Short (Style V1.2): Charles Parsons' workshop. Brick walls, a tall window with a sun shaft, plank floor, a workbench with
# the bronze propeller, a blueprint of the turbine on the wall, shelves of instruments, a ceiling line shaft with belts. The character (2D sheet) is
# drawn over this still by Remotion using the camera JSON written next to each frame.
# usage: python boatwork.py <outdir> F <t0> [t1 ...] | <t0> <t1> step     env PCT SMP MB FPS REDO
import sys, os, math, time, random
import numpy as np
import bpy, bmesh
from mathutils import Vector
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import jetscene as JS
JS.PH = os.path.expanduser("~/.cache/boat_ph")
import boatprops as BP, boatturbinia as TU, boat_state as S, spray as SP
from jet import mat, lin, box, tube, revolve, finish

class Ctx: pass
C = Ctx()
PCT = int(os.environ.get("PCT", "75")); SMP = int(os.environ.get("SMP", "14")); K = int(os.environ.get("MB", "1"))
T0F, T1F = S.CUT["F"]

def blueprint_png(path="/tmp/boat_blueprint.png"):
    from PIL import Image, ImageDraw
    W, H = 1024, 1400; im = Image.new("RGB", (W, H), (22, 52, 96)); d = ImageDraw.Draw(im)
    for x in range(0, W, 32): d.line([(x, 0), (x, H)], fill=(30, 66, 118), width=1)
    for y in range(0, H, 32): d.line([(0, y), (W, y)], fill=(30, 66, 118), width=1)
    wl = (214, 232, 250)
    d.rectangle([60, 60, W - 60, H - 60], outline=wl, width=4)
    d.rectangle([120, 220, 900, 480], outline=wl, width=4); d.rectangle([160, 250, 860, 450], outline=wl, width=2)
    for i in range(14): d.line([(190 + i * 48, 255), (190 + i * 48, 445)], fill=wl, width=2)
    d.line([(60, 350), (120, 350)], fill=wl, width=4); d.line([(900, 350), (960, 350)], fill=wl, width=4)
    d.ellipse([260, 620, 760, 1120], outline=wl, width=4); d.ellipse([480, 840, 540, 900], outline=wl, width=3)
    for k in range(3):
        a = k * 2 * math.pi / 3 + 0.3; cx, cy = 510, 870
        pts = [(cx + math.cos(a + s) * r, cy + math.sin(a + s) * r) for (s, r) in ((-0.28, 60), (-0.22, 180), (0, 250), (0.22, 180), (0.28, 60))]; d.polygon(pts, outline=wl)
    for r in (100, 160): d.arc([510 - r, 870 - r, 510 + r, 870 + r], 20, 340, fill=wl, width=1)
    d.line([(100, 1240), (W - 100, 1240)], fill=wl, width=3)
    for q in range(8): d.line([(160 + q * 100, 1240), (160 + q * 100, 1270)], fill=wl, width=3)
    im.save(path); return path

def brick_wall(name, w, h, loc, rot=(0, 0, 0)):
    me = bpy.data.meshes.new(name); me.from_pydata([(-w / 2, 0, 0), (w / 2, 0, 0), (w / 2, 0, h), (-w / 2, 0, h)], [], [(0, 1, 2, 3)]); uv = me.uv_layers.new(name="UVMap")
    uv.data.foreach_set("uv", np.array([0, 0, 1, 0, 1, 1, 0, 1], np.float32))
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; b = nt.nodes["Principled BSDF"]
    tc = nt.nodes.new("ShaderNodeTexCoord"); mp = nt.nodes.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (1.0 / 0.24, 1.0 / 0.07, 1.0); nt.links.new(tc.outputs["Object"], mp.inputs[0])
    sp = nt.nodes.new("ShaderNodeSeparateXYZ"); nt.links.new(mp.outputs[0], sp.inputs[0]); cm = nt.nodes.new("ShaderNodeCombineXYZ"); nt.links.new(sp.outputs["X"], cm.inputs["X"]); nt.links.new(sp.outputs["Z"], cm.inputs["Y"])
    br = nt.nodes.new("ShaderNodeTexBrick"); br.offset = 0.5; br.inputs["Scale"].default_value = 1.0; br.inputs["Mortar Size"].default_value = 0.03; br.inputs["Brick Width"].default_value = 1.0; br.inputs["Row Height"].default_value = 1.0
    br.inputs["Color1"].default_value = lin("#7a3b2a"); br.inputs["Color2"].default_value = lin("#5f2f24"); br.inputs["Mortar"].default_value = lin("#8c8578"); nt.links.new(cm.outputs[0], br.inputs["Vector"])
    nz = nt.nodes.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 3.0; nz.inputs["Detail"].default_value = 8; nt.links.new(tc.outputs["Object"], nz.inputs["Vector"])
    mx = nt.nodes.new("ShaderNodeMix"); mx.data_type = "RGBA"; mx.blend_type = "MULTIPLY"; mx.inputs[0].default_value = 0.65; nt.links.new(br.outputs["Color"], mx.inputs[6]); nt.links.new(nz.outputs["Color"], mx.inputs[7]); nt.links.new(mx.outputs[2], b.inputs["Base Color"])
    bp = nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = 0.9; bp.inputs["Distance"].default_value = 0.02; nt.links.new(br.outputs["Fac"], bp.inputs["Height"]); nt.links.new(bp.outputs["Normal"], b.inputs["Normal"]); b.inputs["Roughness"].default_value = 0.9
    me.materials.append(m); o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o); o.location = loc; o.rotation_euler = rot; return o

def build():
    T0 = time.time(); sc = JS.setup(PCT, SMP, 1080, 1920); sc.view_settings.view_transform = "ACES 1.3"; sc.view_settings.look = "None"; C.sc = sc
    sc.cycles.transparent_max_bounces = 32; sc.cycles.volume_bounces = 1
    w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True; bg = w.node_tree.nodes["Background"]; bg.inputs["Color"].default_value = (0.05, 0.055, 0.06, 1); bg.inputs["Strength"].default_value = 0.6
    wood = JS.tex_mat("wk_wood", "weathered_planks", scale=1.4, tint="#c9b9a0"); dark = JS.tex_mat("wk_dark", "dark_wood", scale=0.8, tint="#9b8a76")
    iron = mat("wk_iron", "#3b4046", 0.5, metal=0.8, grime=0.7); brass = BP.brass(); steel = BP.steel()
    # --- room: floor, back wall (brick, with window opening faked by a bright pane), left wall, ceiling
    fl = JS.plane("floor", 16, 14, wood, loc=(0, 3.0, 0.0))
    bw = brick_wall("backwall", 16, 5.2, (0.0, 4.6, 0.0)); lw = brick_wall("leftwall", 14, 5.2, (-6.2, 3.0, 0.0), rot=(0, 0, math.radians(90)))
    ceil = JS.plane("ceil", 16, 14, mat("wk_ceil", "#4a4038", 0.9, grime=0.5), loc=(0, 3.0, 4.6)); ceil.rotation_euler = (math.pi, 0, 0)
    # tall window in the back wall (left of centre): bright pane with dark muntins
    pane = box("pane", (-2.6, 4.43, 2.3), (1.7, 0.04, 2.6), mat("wk_pane", "#fff4dc", 0.5, emit="#fff1d0", estr=9.0), bevel=0.0)
    for k in range(-1, 2): box("mun_v", (-2.6 + k * 0.57, 4.41, 2.3), (0.06, 0.06, 2.7), iron, bevel=0.005)
    for k in range(-2, 3): box("mun_h", (-2.6, 4.41, 2.3 + k * 0.5), (1.8, 0.06, 0.06), iron, bevel=0.005)
    for (x, z, sx, sz) in ((-2.6, 3.65, 2.0, 0.18), (-2.6, 0.95, 2.0, 0.18), (-3.55, 2.3, 0.14, 2.7), (-1.65, 2.3, 0.14, 2.7)): box("winframe", (x, 4.39, z), (sx, 0.14, sz), dark, bevel=0.01)
    # --- workbench + propeller on a cradle
    bt = box("benchtop", (1.6, 2.7, 0.92), (2.8, 1.0, 0.12), dark, bevel=0.015)
    for sx in (-1, 1):
        for sy in (-1, 1): box("benchleg", (1.6 + sx * 1.3, 2.7 + sy * 0.4, 0.45), (0.12, 0.12, 0.9), dark, bevel=0.01)
    box("benchshelf", (1.6, 2.7, 0.35), (2.7, 0.9, 0.06), dark, bevel=0.01)
    for sx in (-1, 1): box("cradle", (1.4 + sx * 0.5, 2.7, 1.12), (0.1, 0.5, 0.34), dark, bevel=0.01)
    C.prop = BP.propeller(R=0.52, blades=3, name="benchprop"); C.prop.location = (1.4, 2.7, 1.62); C.prop.rotation_euler = (0.3, 0.0, math.pi / 2)    # shaft toward the camera (-y)
    # vice, tools and a small turbine blade ring on the bench
    box("vice", (0.55, 2.55, 1.05), (0.3, 0.22, 0.2), iron, bevel=0.02); tube("vicescrew", (0.55, 2.4, 1.1), (0.55, 2.15, 1.1), 0.02, steel, n=8)
    for k in range(3): tube("tool", (2.3 + k * 0.12, 2.55, 0.98), (2.3 + k * 0.12 + 0.05, 2.35, 0.98), 0.012, steel, n=6)
    ring = revolve("bladering", [(0.0, 0.17), (0.04, 0.17), (0.04, 0.2), (0.0, 0.2)], steel, n=40, axis="y", c=(2.25, 2.85, 1.0), close=True)
    # oil lamp on the bench
    lamp = revolve("lampbase", [(0.0, 0.0), (0.0, 0.07), (0.15, 0.06), (0.2, 0.1)], brass, n=20, axis="z", c=(0.15, 2.9, 0.98), close=True)
    gl = revolve("lampglass", [(0.2, 0.0), (0.22, 0.07), (0.34, 0.06), (0.45, 0.025)], mat("wk_lampglass", "#ffd9a0", 0.1, emit="#ffbb66", estr=5.0), n=20, axis="z", c=(0.15, 2.9, 0.98))
    ll = bpy.data.lights.new("lamp", "POINT"); ll.energy = 80; ll.color = (1.0, 0.7, 0.4); ll.shadow_soft_size = 0.08; lo = bpy.data.objects.new("lamp", ll); sc.collection.objects.link(lo); lo.location = (0.15, 2.9, 1.3)
    # --- blueprint on the wall, shelves with instruments, hanging gears, line shaft with belts
    bm = bpy.data.materials.new("wk_bp"); bm.use_nodes = True; nt = bm.node_tree; b = nt.nodes["Principled BSDF"]; im = nt.nodes.new("ShaderNodeTexImage"); im.image = bpy.data.images.load(blueprint_png()); nt.links.new(im.outputs["Color"], b.inputs["Base Color"]); b.inputs["Roughness"].default_value = 0.7
    pp = JS.sheet("blueprint", 1.4, 1.9, bm, curl=0.015); pp.location = (1.3, 4.43, 2.45); pp.rotation_euler = (math.radians(90), 0, 0)
    for k in range(4): tube("bpin", (0.7 + k * 0.0, 4.42, 3.3 - k * 0.0), (0.7, 4.4, 3.3), 0.01, brass, n=5)
    for (z, x0, x1) in ((1.7, 3.4, 6.8), (2.5, 3.4, 6.8)):
        box("shelf", ((x0 + x1) / 2, 4.2, z), (x1 - x0, 0.4, 0.06), dark, bevel=0.01)
        for k in range(6):
            r = random.Random(k + int(z * 10)); xx = x0 + 0.3 + k * 0.52
            if r.random() < 0.5: tube("jar", (xx, 4.2, z + 0.03), (xx, 4.2, z + 0.3 + r.random() * 0.15), 0.08, mat("wk_jar", "#6a8a7a", 0.2, glass=True), n=14)
            else: box("crate", (xx, 4.2, z + 0.15), (0.34, 0.26, 0.28), dark, bevel=0.01)
    ls = tube("lineshaft", (-6.0, 3.4, 4.0), (6.0, 3.4, 4.0), 0.07, steel, n=14)
    for x in (-3.0, 0.5, 3.5):
        pl = revolve("pulley", [(-0.1, 0.38), (0.1, 0.38)], iron, n=36, axis="y", c=(x, 3.4, 4.0)); pl2 = revolve("pulleyrim", [(-0.12, 0.0), (-0.12, 0.38), (0.12, 0.38), (0.12, 0.0)], iron, n=36, axis="y", c=(x, 3.4, 4.0), close=True)
        tube("belt", (x - 0.35, 3.4, 3.7), (x - 0.35, 3.4, 2.3), 0.055, mat("wk_belt", "#2a221c", 0.8), n=6); tube("belt2", (x + 0.35, 3.4, 3.7), (x + 0.35, 3.4, 2.3), 0.055, mat("wk_belt", "#2a221c", 0.8), n=6)
    # --- lights: sun shaft from the window + a cool fill, haze box so the shaft shows
    d = bpy.data.lights.new("sun", "SPOT"); d.energy = 22000; d.spot_size = math.radians(34); d.spot_blend = 0.4; d.shadow_soft_size = 0.2; d.color = (1.0, 0.92, 0.78)
    so = bpy.data.objects.new("sun", d); sc.collection.objects.link(so); so.location = (-4.4, 8.0, 5.8); so.rotation_euler = (Vector((0.6, 2.2, 0.5)) - so.location).to_track_quat("-Z", "Y").to_euler()
    f = bpy.data.lights.new("fill", "AREA"); f.energy = 260; f.size = 6; f.color = (0.75, 0.85, 1.0); fo = bpy.data.objects.new("fill", f); sc.collection.objects.link(fo); fo.location = (2.0, -5.0, 3.2); fo.rotation_euler = (math.radians(75), 0, 0)
    me = bpy.data.meshes.new("haze"); X0, X1, Y0, Y1, Z0, Z1 = -6.0, 6.5, -2.0, 4.4, 0.0, 4.5
    me.from_pydata([(X0, Y0, Z0), (X1, Y0, Z0), (X1, Y1, Z0), (X0, Y1, Z0), (X0, Y0, Z1), (X1, Y0, Z1), (X1, Y1, Z1), (X0, Y1, Z1)], [], [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)])
    ho = bpy.data.objects.new("haze", me); sc.collection.objects.link(ho); hm = bpy.data.materials.new("hazem"); hm.use_nodes = True; n2 = hm.node_tree; n2.nodes.clear(); out = n2.nodes.new("ShaderNodeOutputMaterial"); vs = n2.nodes.new("ShaderNodeVolumeScatter")
    vs.inputs["Density"].default_value = 0.05; vs.inputs["Anisotropy"].default_value = 0.65; n2.links.new(vs.outputs[0], out.inputs["Volume"]); me.materials.append(hm)
    C.dust = SP.Puffs("dust", 40, "#fff2d8")
    print("BUILD", round(time.time() - T0, 1), "s", flush=True)

def pose_frame(shot, t):
    e = t - T0F; k = S.ss(0.0, T1F - T0F, e)
    loc = (0.15 - 0.2 * k, -6.4 + 0.9 * k, 1.5); tgt = (0.15, 2.7, 1.25)
    cam = C.sc.camera
    if cam is None: cam = JS.camera(loc, tgt, lens=34)
    cam.location = Vector(loc); cam.rotation_euler = (Vector(tgt) - cam.location).to_track_quat("-Z", "Y").to_euler(); cam.data.lens = 34.0 + 3.0 * k
    cam.data.dof.use_dof = True; cam.data.dof.aperture_fstop = 3.6; cam.data.dof.focus_distance = (Vector((-0.6, 2.4, 1.2)) - Vector(loc)).length
    # drifting dust motes in the sun shaft
    def mote(tb, a, r): return ((-3.2 + 2.6 * r.random() + 0.2 * a, 1.6 + 2.5 * r.random() - 0.1 * a, 0.6 + 3.0 * r.random() - 0.08 * a), 0.012 + 0.02 * r.random(), 0.55 * min(1.0, a * 3) * max(0.0, 1 - a / 5.0), r.uniform(0, 6.28))
    C.dust.show(SP.stream(e, 8.0, 5.0, 61, mote), loc)

def main():
    out, shot = sys.argv[1], sys.argv[2]; args = sys.argv[3:]; build()
    import boatrun; boatrun.run(out, shot, args, pose_frame, C.sc, K, cam_json=True)

if __name__ == "__main__": main()
