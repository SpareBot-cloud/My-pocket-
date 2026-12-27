# Shot C of the Turbinia Short (Style V1.2): the deck hatches swing open on the engine bay, the Parsons turbine spins up with a glowing core,
# steam leaks from the pipes, then it winds down ("at first, the boat was a flop"). Dark cutaway diorama like the owner's reference picture 4.
# usage: python boatbay.py <outdir> C <t0> [t1 ...] | <t0> <t1> step     env PCT SMP MB FPS REDO
import sys, os, math, time, random
import numpy as np
import bpy
from mathutils import Vector
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import jetscene as JS
JS.PH = os.path.expanduser("~/.cache/boat_ph")
import boatengine as BE, boat_state as S, spray as SP
from jet import mat

class Ctx: pass
C = Ctx()
PCT = int(os.environ.get("PCT", "75")); SMP = int(os.environ.get("SMP", "14")); K = int(os.environ.get("MB", "3"))
T0C, T1C = S.CUT["C"]
W_MAX = 26.0
GRID = np.linspace(0, 5.0, 2501)
def ss(a, b, t):
    k = np.clip((np.asarray(t, float) - a) / (b - a), 0.0, 1.0); k = k * k * (3 - 2 * k); return float(k) if k.ndim == 0 else k
def omega(e): return W_MAX * ss(0.35, 2.0, e) * (1.0 - 0.93 * ss(3.0, 4.35, e))
_TH = np.concatenate([[0.0], np.cumsum((omega(GRID)[1:] + omega(GRID)[:-1]) * 0.5 * np.diff(GRID))])
def theta(e): return float(np.interp(e, GRID, _TH))

def build():
    T0 = time.time(); sc = JS.setup(PCT, SMP, 1080, 1920); sc.view_settings.view_transform = "ACES 1.3"; sc.view_settings.look = "None"; C.sc = sc
    sc.cycles.transparent_max_bounces = 48; sc.cycles.volume_bounces = 1
    w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True; bg = w.node_tree.nodes["Background"]; bg.inputs["Color"].default_value = (0.015, 0.024, 0.04, 1); bg.inputs["Strength"].default_value = 1.0
    C.B = BE.engine_bay()
    def light(name, kind, loc, rot, energy, size=2.0, color=(1, 1, 1)):
        d = bpy.data.lights.new(name, kind); d.energy = energy; d.color = color
        if kind == "AREA": d.size = size
        if kind == "POINT": d.shadow_soft_size = size
        o = bpy.data.objects.new(name, d); bpy.context.scene.collection.objects.link(o); o.location = loc; o.rotation_euler = rot; return o, d
    light("key", "AREA", (-3.5, -3.5, 4.5), (math.radians(55), 0, math.radians(-40)), 1200, 4.0, (0.85, 0.92, 1.0))
    light("rim", "AREA", (3.0, 3.5, 3.5), (math.radians(-60), 0, math.radians(150)), 1200, 3.0, (0.7, 0.8, 1.0))
    C.glow, C.glow_d = light("glow", "POINT", (0.0, 0.0, 0.1), (0, 0, 0), 200, 0.15, (1.0, 0.5, 0.2))
    C.glow2, C.glow2_d = light("glow2", "POINT", (-0.9, -0.4, 0.2), (0, 0, 0), 60, 0.2, (1.0, 0.55, 0.25))
    C.beam, C.beam_d = light("beam", "SPOT", (-1.5, -3.5, 9.0), (0, 0, 0), 14000, 0.3, (1.0, 0.95, 0.85))
    C.beam_d.spot_size = math.radians(24); C.beam_d.spot_blend = 0.35; C.beam.rotation_euler = (Vector((0.2, 0.0, 0.6)) - C.beam.location).to_track_quat("-Z", "Y").to_euler()
    # a box of faint haze around the bay so the sun shaft and glow have something to light
    me = bpy.data.meshes.new("haze"); X0, X1, Y0, Y1, Z0, Z1 = -3.2, 3.7, -3.0, 2.2, -1.0, 8.0
    me.from_pydata([(X0, Y0, Z0), (X1, Y0, Z0), (X1, Y1, Z0), (X0, Y1, Z0), (X0, Y0, Z1), (X1, Y0, Z1), (X1, Y1, Z1), (X0, Y1, Z1)], [], [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)])
    ho = bpy.data.objects.new("haze", me); bpy.context.scene.collection.objects.link(ho); hm = bpy.data.materials.new("hazem"); hm.use_nodes = True; nt = hm.node_tree; nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial"); vs = nt.nodes.new("ShaderNodeVolumeScatter"); vs.inputs["Density"].default_value = 0.035; vs.inputs["Anisotropy"].default_value = 0.6; vs.inputs["Color"].default_value = (0.8, 0.88, 1.0, 1)
    nt.links.new(vs.outputs[0], out.inputs["Volume"]); me.materials.append(hm)
    C.steam = SP.Puffs("stm", 70, "#e6ecf2")
    print("BUILD", round(time.time() - T0, 1), "s", flush=True)

def cam_C(e):
    """high over the closed deck, swoops to a 3/4 view through the open hatches, pushes in on the core, then eases back"""
    a = Vector((-0.2, -1.0, 7.6)); ta = Vector((0.1, 0.2, 1.2))
    b = Vector((-0.4, -2.9, 4.5)); tb = Vector((0.15, 0.15, 0.1))
    c = Vector((0.2, -1.5, 3.1)); tc = Vector((0.2, 0.0, 0.1))
    d = Vector((-0.9, -3.4, 4.9)); td = Vector((0.1, 0.1, 0.1))
    if e < 1.6: k = ss(0.9, 1.6, e); loc = a.lerp(b, k); tgt = ta.lerp(tb, k); lens = 32 + 2 * k
    elif e < 3.0: k = ss(1.6, 3.0, e); loc = b.lerp(c, k); tgt = tb.lerp(tc, k); lens = 34 + 4 * k
    else: k = ss(3.0, 4.35, e); loc = c.lerp(d, k); tgt = tc.lerp(td, k); lens = 38 - 4 * k
    return loc, tgt, lens

def pose_frame(shot, t):
    e = t - T0C; B = C.B
    BE.set_hatch(B, ss(0.15, 1.2, e))
    B.rotor.rotation_euler = (theta(e), 0, 0)
    w = omega(e) / W_MAX
    nt = B.hot.node_tree; b = nt.nodes["Principled BSDF"]; b.inputs["Emission Strength"].default_value = 0.3 + 7.0 * w ** 1.2
    C.glow_d.energy = 40 + 380 * w; C.glow2_d.energy = 10 + 110 * w
    # beam through the hatch grows as the leaves open
    C.beam_d.energy = 14000 * ss(0.15, 1.0, e)
    loc, tgt, lens = cam_C(e)
    cam = C.sc.camera
    if cam is None: cam = JS.camera(loc, tgt, lens=lens)
    cam.location = Vector(loc); cam.rotation_euler = (Vector(tgt) - cam.location).to_track_quat("-Z", "Y").to_euler(); cam.data.lens = lens
    cam.data.dof.use_dof = True; cam.data.dof.aperture_fstop = 4.5; cam.data.dof.focus_distance = max(0.5, (Vector(tgt) - Vector(loc)).length)
    # steam: a steady leak at the pipe flanges, harder while the machine runs and in the first hiss
    rate = 7.0 + 22.0 * w
    def leak(x0):
        def make(tb, a, r):
            sp = 0.5 + 0.5 * r.random(); pos = (x0 + 0.1 * r.uniform(-1, 1) + 0.18 * a * sp, 0.0 + 0.08 * r.uniform(-1, 1) - 0.1 * a, 0.78 + 0.55 * a * sp + 0.3 * a * a)
            al = 0.42 * max(0.0, 1 - a / 2.0) * min(1.0, a * 6) * (0.4 + 0.6 * min(1.0, 0.2 + 1.2 * omega(tb) / W_MAX))
            return (pos, 0.14 + 0.5 * a, al, r.uniform(0, 6.28))
        return make
    parts = SP.stream(e, rate, 2.0, 31, leak(-0.15)) + SP.stream(e, rate * 0.8, 2.0, 32, leak(1.1))
    C.steam.show(parts, loc)

def main():
    out, shot = sys.argv[1], sys.argv[2]; args = sys.argv[3:]; build()
    import boatrun; boatrun.run(out, shot, args, pose_frame, C.sc, K, cam_json=False)

if __name__ == "__main__": main()
