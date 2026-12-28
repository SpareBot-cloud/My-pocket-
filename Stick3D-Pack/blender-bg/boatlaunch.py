# Shot I of the Turbinia Short (Style V1.2): HMS Dreadnought (1906) slides stern-first down the slipway into the sea, big splash, and for a beat the hull
# turns glass-clear to show the Parsons turbines glowing inside. Camera on the water, ship fills the frame.
# usage: python boatlaunch.py <outdir> I <t0> [t1 ...] | <t0> <t1> step     env PCT SMP MB FPS REDO
import sys, os, math, time, random
import numpy as np
import bpy, bmesh
from mathutils import Vector
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import jetscene as JS
import boatshots as BSH
import boatsea as BS, boatships as SH, boatprops as BP, boat_state as S, spray as SP
from jet import mat, lin, box, tube, revolve, finish
C = BSH.C
T0I, T1I = S.CUT["I"]
SLOPE = 0.0933                                  # slipway gradient (1 : 10.7)
X_WATER = -12.9                                 # where the ramp meets the sea
def z_ramp(x): return (x - X_WATER) * SLOPE
DRAFT = 8.1
def ss(a, b, t):
    k = np.clip((np.asarray(t, float) - a) / (b - a), 0.0, 1.0); k = k * k * (3 - 2 * k); return float(k) if k.ndim == 0 else k

def ship_x(e):
    """midship x along the ramp: lets go slowly, then runs away; ends floating well clear"""
    return 74.0 - 3.2 * e - 6.5 * e * e * (1.0 if e < 2.6 else 1.0) + (0.0 if e < 2.6 else 0.0)

WIN_X, WIN_HW, WIN_Z0, WIN_Z1 = -23.0, 7.5, 0.35, 6.75       # the cutaway window in the near side of the hull (ship coords), under the deck

def xray_mats(hull):
    """give the hull its own material copies with a cutaway window: a clean rectangle with a lit cut edge, only in the near side (y < 0), that
    opens from its middle (object colour R = 0 shut .. 1 fully open). The deck and the rest of the hull stay solid, so the engine reads as inside"""
    for i, s in enumerate(hull.material_slots):
        m = s.material.copy(); m.name = f"xray{i}"; nt = m.node_tree; out = [n for n in nt.nodes if n.type == "OUTPUT_MATERIAL"][0]
        link = [l for l in nt.links if l.to_node == out and l.to_socket.name == "Surface"][0]; frm = link.from_socket; nt.links.remove(link)
        oi = nt.nodes.new("ShaderNodeObjectInfo"); sp = nt.nodes.new("ShaderNodeSeparateColor"); nt.links.new(oi.outputs["Color"], sp.inputs[0])
        tcn = nt.nodes.new("ShaderNodeTexCoord"); sx = nt.nodes.new("ShaderNodeSeparateXYZ"); nt.links.new(tcn.outputs["Object"], sx.inputs[0])
        def mth(op, a=None, b=None):
            n_ = nt.nodes.new("ShaderNodeMath"); n_.operation = op
            for i_, v_ in enumerate((a, b)):
                if v_ is None: continue
                if isinstance(v_, (int, float)): n_.inputs[i_].default_value = v_
                else: nt.links.new(v_, n_.inputs[i_])
            return n_.outputs[0]
        dx = mth("ABSOLUTE", mth("SUBTRACT", sx.outputs[0], WIN_X)); dz = mth("ABSOLUTE", mth("SUBTRACT", sx.outputs[2], (WIN_Z0 + WIN_Z1) / 2)); hw = mth("MULTIPLY", sp.outputs[0], WIN_HW)
        near = mth("MULTIPLY", mth("LESS_THAN", sx.outputs[1], 0.0), mth("GREATER_THAN", sp.outputs[0], 0.01))
        win = mth("MULTIPLY", near, mth("MULTIPLY", mth("LESS_THAN", dx, hw), mth("LESS_THAN", dz, (WIN_Z1 - WIN_Z0) / 2)))
        rim = mth("MULTIPLY", near, mth("MULTIPLY", mth("LESS_THAN", dx, mth("ADD", hw, 0.28)), mth("LESS_THAN", dz, (WIN_Z1 - WIN_Z0) / 2 + 0.28)))
        em = nt.nodes.new("ShaderNodeEmission"); em.inputs["Color"].default_value = (1.0, 0.82, 0.55, 1); em.inputs["Strength"].default_value = 1.6
        e_ = nt.nodes.new("ShaderNodeMixShader"); nt.links.new(rim, e_.inputs[0]); nt.links.new(frm, e_.inputs[1]); nt.links.new(em.outputs[0], e_.inputs[2])
        tr = nt.nodes.new("ShaderNodeBsdfTransparent"); ed = nt.nodes.new("ShaderNodeMixShader"); nt.links.new(win, ed.inputs[0])
        nt.links.new(e_.outputs[0], ed.inputs[1]); nt.links.new(tr.outputs[0], ed.inputs[2]); nt.links.new(ed.outputs[0], out.inputs["Surface"]); s.material = m

def prism(name, pts, y0, y1, m):
    """solid block: the (x, z) outline pushed from y0 to y1"""
    bm = bmesh.new(); f = bm.faces.new([bm.verts.new((x, y0, z)) for x, z in pts])
    r = bmesh.ops.extrude_face_region(bm, geom=[f]); bmesh.ops.translate(bm, vec=(0, y1 - y0, 0), verts=[v for v in r["geom"] if isinstance(v, bmesh.types.BMVert)])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:]); return finish(name, bm, [m], smooth=False)

def dockyard():
    """the shipyard: a solid stone slipway running down into the sea, a quay on the far side with brick sheds, chimneys and lattice cranes"""
    stone = mat("i_stone", "#b9b2a2", 0.9, grime=0.5); nt = stone.node_tree; b = nt.nodes["Principled BSDF"]   # big dressed blocks with mortar joints
    geo = nt.nodes.new("ShaderNodeNewGeometry"); sp = nt.nodes.new("ShaderNodeSeparateXYZ"); nt.links.new(geo.outputs["Position"], sp.inputs[0])
    ad = nt.nodes.new("ShaderNodeMath"); ad.operation = "ADD"; nt.links.new(sp.outputs["X"], ad.inputs[0]); nt.links.new(sp.outputs["Y"], ad.inputs[1])
    cm = nt.nodes.new("ShaderNodeCombineXYZ"); nt.links.new(ad.outputs[0], cm.inputs["X"]); nt.links.new(sp.outputs["Z"], cm.inputs["Y"])
    br = nt.nodes.new("ShaderNodeTexBrick"); br.inputs["Scale"].default_value = 1.0; br.inputs["Brick Width"].default_value = 3.0; br.inputs["Row Height"].default_value = 1.1; br.inputs["Mortar Size"].default_value = 0.07
    br.inputs["Color1"].default_value = lin("#b7b0a0"); br.inputs["Color2"].default_value = lin("#938d80"); br.inputs["Mortar"].default_value = lin("#4d4a43"); nt.links.new(cm.outputs[0], br.inputs["Vector"]); nt.links.new(br.outputs["Color"], b.inputs["Base Color"])
    ld = bpy.data.lights.new("dockfill", "SUN"); ld.energy = 1.2; ld.color = (0.85, 0.9, 1.0); lo = bpy.data.objects.new("dockfill", ld); bpy.context.scene.collection.objects.link(lo); lo.rotation_euler = (math.radians(70), 0.0, 0.0)
    x0, x1 = X_WATER - 15.0, X_WATER + 135.0
    prism("slip", [(x0, -7.0), (x1, -7.0), (x1, z_ramp(x1) - 0.6), (x0, z_ramp(x0) - 0.6)], -17.0, 17.0, stone)
    prism("quay", [(X_WATER + 8.0, -7.0), (X_WATER + 220.0, -7.0), (X_WATER + 220.0, 5.0), (X_WATER + 8.0, 5.0)], 17.05, 110.0, stone)
    for sy in (1,):                                       # stone kerb wall down the far side of the slip (a near one reads as a plank floating by the hull)
        prism("kerb", [(x0, z_ramp(x0) - 0.6), (x1, z_ramp(x1) - 0.6), (x1, z_ramp(x1) + 0.9), (x0, z_ramp(x0) + 0.9)], sy * 17.0 - 1.0, sy * 17.0 + 1.0, stone)
    prism("headland", [(x1, -7.0), (x1 + 85.0, -7.0), (x1 + 85.0, z_ramp(x1) - 0.6), (x1, z_ramp(x1) - 0.6)], -30.0, 17.0, stone)
    brick = mat("i_brick", "#7d4434", 0.85, grime=0.8); slate = mat("i_slate", "#3a3f47", 0.7, grime=0.6); pane = mat("i_pane", "#1c2630", 0.15, metal=0.4)
    iron = mat("i_crane", "#3d4247", 0.6, metal=0.6, grime=0.6)
    for x, y, w, h in ((4.0, 46.0, 30.0, 11.0), (40.0, 52.0, 34.0, 15.0), (80.0, 44.0, 28.0, 12.0), (114.0, 55.0, 32.0, 17.0), (152.0, 46.0, 30.0, 13.0)):
        box("shed", (x, y, 5.0 + h / 2), (w, 14.0, h), brick)
        bm = bmesh.new(); zt = 5.0 + h; vs = [bm.verts.new(v) for v in ((x - w / 2 - 0.4, y - 7.4, zt), (x + w / 2 + 0.4, y - 7.4, zt), (x + w / 2 + 0.4, y + 7.4, zt), (x - w / 2 - 0.4, y + 7.4, zt), (x - w / 2 - 0.4, y, zt + 5.0), (x + w / 2 + 0.4, y, zt + 5.0))]
        for f in ((0, 1, 5, 4), (2, 3, 4, 5), (1, 2, 5), (3, 0, 4)): bm.faces.new([vs[i] for i in f])
        finish("roof", bm, [slate], smooth=False)
        for i in range(int(w // 4)):
            for j in range(int(h // 4)): box("swin", (x - w / 2 + 2.6 + i * 4.0, y - 7.05, 7.4 + j * 4.0), (1.6, 0.1, 2.2), pane)
    for x, y, h in ((22.0, 66.0, 34.0), (98.0, 70.0, 40.0)): revolve("chimney", [(5.0, 2.2), (5.0 + h, 1.5), (5.0 + h + 0.8, 1.8)], brick, n=24, axis="z", c=(x, y, 0))
    for x, y, h, d in ((14.0, 27.0, 30.0, -1), (66.0, 27.0, 38.0, 1), (132.0, 27.0, 33.0, -1)):
        cs = [(x - 2.0, y - 2.0), (x + 2.0, y - 2.0), (x + 2.0, y + 2.0), (x - 2.0, y + 2.0)]
        for i, (cx, cy) in enumerate(cs):
            nx, ny = cs[(i + 1) % 4]; tube("cleg", (cx, cy, 5.0), (cx, cy, 5.0 + h), 0.28, iron, n=6)
            for k in range(int(h // 4)):
                tube("cbrace", (cx, cy, 5.0 + k * 4.0), (nx, ny, 5.0 + (k + 1) * 4.0), 0.14, iron, n=5); tube("crung", (cx, cy, 5.0 + (k + 1) * 4.0), (nx, ny, 5.0 + (k + 1) * 4.0), 0.12, iron, n=5)
        top = 5.0 + h; box("cab", (x, y, top + 1.2), (4.6, 4.6, 2.4), iron)
        tube("jib", (x - d * 6.0, y, top + 2.6), (x + d * 19.0, y, top + 2.6), 0.4, iron, n=8); tube("jibstay", (x, y, top + 7.0), (x + d * 17.0, y, top + 2.8), 0.12, iron, n=5)
        tube("kingpost", (x, y, top + 2.4), (x, y, top + 7.0), 0.25, iron, n=6); box("counter", (x - d * 6.0, y, top + 1.8), (2.6, 2.2, 1.4), iron)
        tube("cable", (x + d * 17.0, y, top + 2.6), (x + d * 17.0, y, top - 8.0), 0.07, iron, n=4)

def build():
    T0 = time.time(); BSH.common(sun_az=60.0, wave_h=0.7, size=260.0); sc = C.sc; sc.cycles.transparent_max_bounces = 64
    C.D = SH.dreadnought(); import boatcaus; boatcaus.apply(); C.hull = [o for o in C.D.children_recursive if o.name.startswith("hull")][0]; xray_mats(C.hull)
    for o in C.D.children_recursive:
        if o.name.startswith("portholes"): o.hide_render = True          # they sit inside the hull: they would float in the cutaway
    # the compartment seen through the window: one big Parsons turbine with its casing lid off and the blade drum glowing, a lit back wall with ribs
    C.eng = bpy.data.objects.new("engineroom", None); sc.collection.objects.link(C.eng); C.eng.parent = C.D
    hot = mat("i_hot", "#ffb066", 0.3, emit="#ff8a2e", estr=14.0)
    t, rot = BP.turbine(L=3.2, opened=False); t.parent = C.eng; t.location = (WIN_X + 1.4, -7.5, 3.25); t.scale = (2.5, 2.5, 2.5)
    for o in list(t.children):
        if o.name.startswith(("casing1", "steam", "clamp")): bpy.data.objects.remove(o)          # the unit's own steam pipe would poke out of the deck
    tube("steam_down", (WIN_X - 1.0, -7.5, 4.0), (WIN_X - 1.0, -7.5, 7.0), 0.24, BP.iron(), n=20).parent = C.eng
    core = revolve("core", [(-0.28, 0.4), (-0.28, 0.47), (0.2, 0.47), (0.2, 0.4)], hot, n=40, axis="x", c=(0, 0, 0), close=True); core.parent = t
    steelw = mat("i_bulk", "#4a4e52", 0.6, metal=0.4, grime=0.7); wallm = mat("i_wall", "#5a4538", 0.8, emit="#ff7a2a", estr=0.12)
    for o in (box("furnace_wall", (WIN_X, 5.0, 3.55), (26.0, 0.2, 6.5), wallm), box("eng_floor", (-22.0, 0.0, 0.1), (34.0, 24.6, 0.35), steelw),
              box("bulk_aft", (-38.0, 0.0, 3.6), (0.5, 21.0, 6.8), steelw), box("bulk_fwd", (-6.0, 0.0, 3.6), (0.5, 23.0, 6.8), steelw),
              box("bed", (WIN_X + 0.5, -7.5, 0.95), (14.0, 3.4, 1.4), steelw)):
        o.parent = C.eng
    for k in range(-4, 5): box("rib", (WIN_X + k * 3.0, 4.8, 3.55), (0.35, 0.3, 6.5), steelw).parent = C.eng
    C.glow = bpy.data.lights.new("eglow", "AREA"); C.glow.shape = "RECTANGLE"; C.glow.size = 12.0; C.glow.size_y = 2.4; C.glow.color = (1.0, 0.72, 0.45)
    C.glow_o = bpy.data.objects.new("eglow", C.glow); sc.collection.objects.link(C.glow_o); C.glow_o.parent = C.eng; C.glow_o.location = (WIN_X, -9.5, 6.0)
    C.glow_o.rotation_euler = (math.radians(35), 0.0, 0.0)
    # slipway: planked ramp on concrete sides, a beach of worn concrete, two gantries
    tilt = -math.atan(SLOPE)
    ramp = box("ramp", (X_WATER + 60.0, 0.0, z_ramp(X_WATER + 60.0) - 0.4), (150.0, 30.0, 0.7), JS.tex_mat("i_ramp", "weathered_planks", scale=2.5, tint="#6d6254"), rot=(0, -tilt * -1, 0) if False else (0, math.atan(SLOPE) * -1, 0))
    ramp.rotation_euler = (0, -math.atan(SLOPE), 0)
    dockyard()
    # inside the hull: an engine-room floor at the waterline (no sea inside the ship), end bulkheads, the uptake up into the aft funnel and the
    # barbette under the after turret, so nothing hangs in the air when the hull turns to glass
    steelw = mat("i_bulk", "#33363a", 0.7, metal=0.3, grime=0.7)
    for o in (box("eng_floor", (-22.0, 0.0, 0.1), (34.0, 22.0, 0.35), steelw), box("bulk_aft", (-38.0, 0.0, 3.6), (0.5, 21.0, 7.0), steelw), box("bulk_fwd", (-6.0, 0.0, 3.6), (0.5, 23.0, 7.0), steelw),
              tube("uptake", (-7.0, 0.0, 4.0), (-14.4, 0.0, 9.7), 2.6, steelw, n=24), tube("barbette", (-35.2, 0.0, 0.2), (-35.2, 0.0, 7.4), 3.6, steelw, n=32)):
        o.parent = C.eng
    C.splash = SP.Puffs("splash", 220, "#f1f7fa")
    print("BUILD", round(time.time() - T0, 1), "s", flush=True)

def pose_ship(e):
    """(midship x, height, pitch) of the ship at shot time e: on the ramp, then floating"""
    xs = ship_x(e); zs = max(z_ramp(xs) + DRAFT, DRAFT * 0.0)       # keel on the ramp
    afloat = ss(1.9, 3.2, e)
    pitch = -math.atan(SLOPE) * (1.0 - afloat) + 0.012 * math.sin(e * 3.1) * afloat * (1 - ss(3.2, 3.6, e))
    z = zs * (1.0 - afloat) + (0.35 * math.sin(e * 3.1 + 0.5) * (1 - 0.6 * afloat) + 0.0) * afloat + 0.25 * afloat
    return xs, z, pitch

def cam_I(e):
    """the approved move (whole slipway from the sea side, pushing in on the stern), easing at the end to look straight into the cutaway window"""
    xs, z, pitch = pose_ship(e); k = ss(0.0, 3.56, e); tx = (xs * 0.9 - 2.0) * (1 - ss(0.1, 2.0, e)) + (xs - 24.0) * ss(0.1, 2.0, e); dist = 98.0 - 42.0 * k - 24.0 * ss(2.0, 3.2, e)
    wide_c = Vector((tx - 14.0 - 6.0 * k + 6.0 * ss(2.0, 3.2, e), -dist, 24.0 + 3.0 * k - 6.0 * ss(2.0, 3.2, e))); wide_t = Vector((tx, 0.0, 8.5 + 1.0 * k - 1.5 * ss(2.0, 3.2, e)))
    zm = (WIN_Z0 + WIN_Z1) / 2; win = Vector((xs + WIN_X * math.cos(pitch) - zm * math.sin(pitch), -12.3, z + WIN_X * math.sin(pitch) + zm * math.cos(pitch)))
    near_c = win + Vector((-13.0 + 2.0 * ss(2.6, 3.6, e), -33.0, 9.0)) * (1.0 - 0.1 * ss(2.6, 3.6, e))
    m = ss(1.55, 2.75, e)
    return wide_c.lerp(near_c, m), wide_t.lerp(win + Vector((0.0, 0.0, 0.9)), m), 26.0 + 38.0 * m

def pose_frame(shot, t):
    e = t - T0I; xs, z, pitch = pose_ship(e); loc, tgt, lens = cam_I(e); C.sea.set_time(e + 2.0)
    C.D.location = (xs, 0.0, z); C.D.rotation_euler = (0.0, pitch, 0.0)
    # cutaway beat: a window opens in the hull and stays open to the cut, so the turbine is on screen when the voice says "his engine"
    on = ss(2.3, 2.65, e); C.hull.color = (on, on, on, 1)
    C.glow.energy = 200 + 4500 * on
    C.eng.hide_render = on < 0.01
    for o in C.eng.children_recursive: o.hide_render = on < 0.01
    BSH.camera(loc, tgt, lens, 6.0, (Vector(tgt) - Vector(loc)).length)
    yaw = math.degrees(math.atan2(tgt[1] - loc[1], tgt[0] - loc[0])); C.sea.update(e + 2.0, loc, yaw)
    x0 = -150.0; y0 = -C.size / 2
    C.sea.map_node.inputs["Location"].default_value = (-x0 / C.size, -y0 / C.size, 0); C.sea.map_node.inputs["Scale"].default_value = (1 / C.size, 1 / C.size, 1)
    # foam: the hull ploughing in (ship-sized core) + a ring pushed out from where the stern goes under
    xe = X_WATER - 6.0
    xs_ = x0 + (np.arange(2048) + 0.5) * C.size / 2048; ys_ = y0 + (np.arange(2048) + 0.5) * C.size / 2048; X, Y = np.meshgrid(xs_, ys_)
    ship_back = xs - 80.0; wet = np.clip((X - ship_back) / 6.0, 0, 1) * np.clip((X_WATER + 4.0 - X) / 14.0, 0, 1) * (X > ship_back)
    wet *= 0.65 + 0.35 * np.sin(X * 0.9 + 1.7 * np.sin(Y * 0.7)) * np.sin(Y * 1.3 - X * 0.4)   # lumpy, with a soft end: a clean cut-off reads as a painted stripe
    F = np.exp(-(np.clip(np.abs(Y) - 12.5, 0, None) / 4.5) ** 2) * wet * (0.65 + 0.35 * np.sin(X * 0.3 + e * 5.0)) * (X < xs + 80.0)
    q = ss(0.3, 3.6, e) * 60.0 + 4.0; ring = np.exp(-((np.hypot(X - (ship_back + 12.0), Y * 1.0) - q) / 6.0) ** 2) * np.clip((X_WATER + 8.0 - X) / 10.0, 0, 1) * (1.0 - ss(1.5, 4.4, e)) * 0.9 * ss(0.1, 0.6, e)
    arr = np.zeros((2048, 2048, 3), np.float32); arr[..., 0] = np.clip(np.maximum(F, ring), 0, 1.3); BS.put_image(C.im, arr)
    # spray: a wall of white thrown up and outward where the stern enters the sea, strongest after it goes under
    sx0 = ship_back + 6.0
    def burst(tb, a, r):
        k = ss(0.15, 1.0, tb) * (1.0 - 0.75 * ss(2.8, 3.6, tb)); ang = r.uniform(-1.3, 1.3); sp = 6 + 22 * r.random(); xb = max(sx0 - 5.0, -75.0) + r.uniform(-10, 10)
        yb = -13.0 + r.uniform(-6, 3) if r.random() < 0.5 else 13.0 + r.uniform(-3, 6); vy = sp * math.sin(ang) * (-1 if yb < 0 else 1) * 0.0 + (-1 if yb < 0 else 1) * sp * 0.5
        zb = 0.5 + (14 + 16 * r.random()) * a - 9.0 * a * a
        return ((xb + 3.0 * a * r.uniform(-1, 1), yb + vy * a, max(zb, 0.2)), 4.0 + 14.0 * a ** 0.8, 0.72 * k * max(0.0, 1 - a / 1.7) * min(1.0, a * 9) * (1 if zb > 0.25 else 0), r.uniform(0, 6.28))
    C.splash.show(SP.stream(e, 90.0, 1.7, 41, burst), loc)
    C.dummy = None

def main():
    out, shot = sys.argv[1], sys.argv[2]; args = sys.argv[3:]; build()
    import boatrun; boatrun.run(out, shot, args, pose_frame, C.sc, BSH.K)

if __name__ == "__main__": main()
