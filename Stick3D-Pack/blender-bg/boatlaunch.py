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

def xray_mats(hull):
    """give the hull its own material copies whose opacity follows the object colour (R = 1 solid .. 0 clear)"""
    for i, s in enumerate(hull.material_slots):
        m = s.material.copy(); m.name = f"xray{i}"; nt = m.node_tree; out = [n for n in nt.nodes if n.type == "OUTPUT_MATERIAL"][0]
        link = [l for l in nt.links if l.to_node == out and l.to_socket.name == "Surface"][0]; frm = link.from_socket; nt.links.remove(link)
        oi = nt.nodes.new("ShaderNodeObjectInfo"); sp = nt.nodes.new("ShaderNodeSeparateColor"); nt.links.new(oi.outputs["Color"], sp.inputs[0])
        tr = nt.nodes.new("ShaderNodeBsdfTransparent"); gl = nt.nodes.new("ShaderNodeBsdfGlossy"); gl.inputs["Roughness"].default_value = 0.05; gl.inputs["Color"].default_value = (0.75, 0.9, 1.0, 1)
        # cutaway window: only the engine-room stretch of the hull (ship x -35..-9) goes to glass, the rest stays painted steel
        tcn = nt.nodes.new("ShaderNodeTexCoord"); sx = nt.nodes.new("ShaderNodeSeparateXYZ"); nt.links.new(tcn.outputs["Object"], sx.inputs[0])
        def mth(op, a=None, b=None, clamp=False):
            n_ = nt.nodes.new("ShaderNodeMath"); n_.operation = op; n_.use_clamp = clamp
            for i_, v_ in enumerate((a, b)):
                if v_ is None: continue
                if isinstance(v_, (int, float)): n_.inputs[i_].default_value = v_
                else: nt.links.new(v_, n_.inputs[i_])
            return n_.outputs[0]
        up = mth("DIVIDE", mth("SUBTRACT", sx.outputs[0], -37.0), 4.0, True); dn = mth("SUBTRACT", 1.0, mth("DIVIDE", mth("SUBTRACT", sx.outputs[0], -12.0), 4.0, True))
        win = mth("MULTIPLY", up, dn); fac = mth("SUBTRACT", 1.0, mth("MULTIPLY", mth("SUBTRACT", 1.0, sp.outputs[0]), win))
        ed = nt.nodes.new("ShaderNodeMixShader"); nt.links.new(fac, ed.inputs[0]); mx = nt.nodes.new("ShaderNodeMixShader"); mx.inputs[0].default_value = 0.0
        nt.links.new(tr.outputs[0], ed.inputs[1]); nt.links.new(frm, ed.inputs[2]); nt.links.new(ed.outputs[0], out.inputs["Surface"]); s.material = m

def build():
    T0 = time.time(); BSH.common(sun_az=60.0, wave_h=0.7, size=260.0); sc = C.sc; sc.cycles.transparent_max_bounces = 64
    C.D = SH.dreadnought(); import boatcaus; boatcaus.apply(); C.hull = [o for o in C.D.children_recursive if o.name.startswith("hull")][0]; xray_mats(C.hull)
    C.deck = [o for o in C.D.children_recursive if o.name.endswith("_deck")]; [xray_mats(o) for o in C.deck]
    # engine room seen through the glass hull: two big turbines with glowing cores, shafts, boilers
    C.eng = bpy.data.objects.new("engineroom", None); sc.collection.objects.link(C.eng); C.eng.parent = C.D
    hot = mat("i_hot", "#ffb066", 0.3, emit="#ff8a2e", estr=110.0)
    for sy in (-3.4, 3.4):
        t, rot = BP.turbine(L=3.2, opened=False); t.parent = C.eng; t.location = (-22.0, sy, 3.4); t.scale = (4.6, 4.6, 4.6)
        core = revolve("core", [(-0.28, 0.4), (-0.28, 0.47), (0.2, 0.47), (0.2, 0.4)], hot, n=40, axis="x", c=(0, 0, 0), close=True); core.parent = t
        tube("shaft", (-60.0, sy, 3.2), (-36.0, sy, 3.2), 0.5, BP.steel(), n=18).parent = C.eng
    for k, x in enumerate((-4.0, 6.0, 16.0)):
        for sy in (-4.2, 4.2): revolve("boiler", [(-3.0, 3.0), (3.0, 3.0)], mat("i_boil", "#5e5a52", 0.6, metal=0.4, grime=0.6), n=28, axis="x", c=(x, sy, 3.4), close=True).parent = C.eng
    wall = box("furnace_wall", (-22.0, 8.0, 5.0), (30.0, 0.2, 8.0), mat("i_wall", "#ff9a4a", 0.6, emit="#ff7a2a", estr=7.0)); wall.parent = C.eng      # a glowing back wall: the turbines read as dark shapes against it
    C.glow = bpy.data.lights.new("eglow", "POINT"); C.glow.energy = 60000; C.glow.color = (1.0, 0.55, 0.2); C.glow.shadow_soft_size = 1.5
    C.glow_o = bpy.data.objects.new("eglow", C.glow); sc.collection.objects.link(C.glow_o); C.glow_o.parent = C.eng; C.glow_o.location = (-22.0, -2.0, 5.0)
    # slipway: planked ramp on concrete sides, a beach of worn concrete, two gantries
    tilt = -math.atan(SLOPE)
    ramp = box("ramp", (X_WATER + 60.0, 0.0, z_ramp(X_WATER + 60.0) - 0.4), (150.0, 30.0, 0.7), JS.tex_mat("i_ramp", "weathered_planks", scale=2.5, tint="#6d6254"), rot=(0, -tilt * -1, 0) if False else (0, math.atan(SLOPE) * -1, 0))
    ramp.rotation_euler = (0, -math.atan(SLOPE), 0)
    land = box("land", (X_WATER + 85.0, 0.0, z_ramp(X_WATER + 85.0) - 0.8), (190.0, 90.0, 0.5), JS.tex_mat("i_land", "concrete_floor_worn_001", scale=6.0, tint="#a39e94"), rot=(0, -math.atan(SLOPE), 0))
    for x in (40.0, 105.0):
        zr = z_ramp(x); steel = mat("i_gantry", "#4d5258", 0.6, metal=0.6, grime=0.6)
        for sy in (-14.0, 14.0):
            tube("gleg", (x, sy, zr), (x, sy, zr + 46.0), 0.9, steel, n=10); tube("gleg2", (x + 8.0, sy, zr + 0.6), (x + 8.0, sy, zr + 46.0), 0.9, steel, n=10)
        tube("gbeam", (x, -14.0, zr + 46.0), (x, 14.0, zr + 46.0), 0.8, steel, n=10); tube("gbeam2", (x + 8.0, -14.0, zr + 46.0), (x + 8.0, 14.0, zr + 46.0), 0.8, steel, n=10)
    C.splash = SP.Puffs("splash", 220, "#f1f7fa")
    print("BUILD", round(time.time() - T0, 1), "s", flush=True)

def cam_I(e):
    """starts on the whole slipway from the sea side, low, then pushes in on the stern where the ship meets the sea (lens 26, 98 m -> 56 m)"""
    xs = ship_x(e); k = ss(0.0, 3.56, e); tx = (xs * 0.9 - 2.0) * (1 - ss(0.1, 2.0, e)) + (xs - 24.0) * ss(0.1, 2.0, e); dist = 98.0 - 42.0 * k - 24.0 * ss(2.0, 3.2, e)
    return (tx - 14.0 - 6.0 * k + 6.0 * ss(2.0, 3.2, e), -dist, 11.0 + 3.0 * k - 3.0 * ss(2.0, 3.2, e)), (tx, 0.0, 8.5 + 1.0 * k - 1.5 * ss(2.0, 3.2, e)), 26.0

def pose_frame(shot, t):
    e = t - T0I; xs = ship_x(e); loc, tgt, lens = cam_I(e); C.sea.set_time(e + 2.0)
    zs = max(z_ramp(xs) + DRAFT, DRAFT * 0.0)       # keel on the ramp
    stern_bottom = z_ramp(xs - 78.0)
    afloat = ss(1.9, 3.2, e)
    pitch = -math.atan(SLOPE) * (1.0 - afloat) + 0.012 * math.sin(e * 3.1) * afloat * (1 - ss(3.2, 3.6, e))
    z = zs * (1.0 - afloat) + (0.35 * math.sin(e * 3.1 + 0.5) * (1 - 0.6 * afloat) + 0.0) * afloat + 0.25 * afloat
    C.D.location = (xs, 0.0, z); C.D.rotation_euler = (0.0, pitch, 0.0)
    # x-ray beat: hull fades to glass for a moment
    on = ss(2.0, 2.35, e) - ss(3.3, 3.55, e); x = 1.0 - 0.93 * on; C.hull.color = (x, x, x, 1); [setattr(o, 'color', (x, x, x, 1)) for o in C.deck]
    C.glow.energy = 3000 + 260000 * on
    C.eng.hide_render = on < 0.02
    BSH.camera(loc, tgt, lens, 6.0, (Vector(tgt) - Vector(loc)).length)
    yaw = math.degrees(math.atan2(tgt[1] - loc[1], tgt[0] - loc[0])); C.sea.update(e + 2.0, loc, yaw)
    x0 = -150.0; y0 = -C.size / 2
    C.sea.map_node.inputs["Location"].default_value = (-x0 / C.size, -y0 / C.size, 0); C.sea.map_node.inputs["Scale"].default_value = (1 / C.size, 1 / C.size, 1)
    # foam: the hull ploughing in (ship-sized core) + a ring pushed out from where the stern goes under
    xe = X_WATER - 6.0
    xs_ = x0 + (np.arange(2048) + 0.5) * C.size / 2048; ys_ = y0 + (np.arange(2048) + 0.5) * C.size / 2048; X, Y = np.meshgrid(xs_, ys_)
    ship_back = xs - 80.0; wet = np.clip((X - ship_back) / 6.0, 0, 1) * (X < X_WATER + 4.0) * (X > ship_back)
    F = np.exp(-(np.clip(np.abs(Y) - 12.5, 0, None) / 4.5) ** 2) * wet * (0.65 + 0.35 * np.sin(X * 0.3 + e * 5.0)) * (X < xs + 80.0)
    q = ss(0.3, 3.6, e) * 60.0 + 4.0; ring = np.exp(-((np.hypot(X - (ship_back + 12.0), Y * 1.0) - q) / 6.0) ** 2) * (X < X_WATER + 8.0) * (1.0 - ss(1.5, 4.4, e)) * 0.9 * ss(0.1, 0.6, e)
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
