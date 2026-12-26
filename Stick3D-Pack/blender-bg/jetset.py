# Ground sets of the jet-windmill Short: hangar and ramp stills (the 2D characters are drawn over these).
# usage: python jetset.py <out> <shot> [frame]   (env PCT, SMP)  -> <shot>.jpg + <shot>.json (camera for the 2D layer)
import sys, os, math, json, time, random
import bpy, bmesh
from mathutils import Vector, Matrix
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import jet as J
import jetscene as S
import jetsky as K
from jet import V, lin, mat, box, tube

BLUE = dict(stripe="#1f5fae", stripe2="#8fc0f0", tail="#1f5fae")
RED = dict(stripe="#c8322a", stripe2="#f0a090", tail="#c8322a")
def hero(tag="h", gear=True): return J.build(dict(), BLUE, tag=tag, gear=gear)
def rival(tag="r", gear=True): return J.build(dict(L=21.6, D=2.6, span=10.0), RED, tag=tag, gear=gear)

def place(j, x, y, yaw, z=None):
    j.root.location = V((x, y, -j.ground if z is None else z)); j.root.rotation_euler = (0, 0, math.radians(yaw))

def hangar_floor(rough=0.3):
    m = S.tex_mat("hfloor", "hangar_concrete_floor", scale=3.0, tint="#d8d8d8")
    m.node_tree.nodes["Principled BSDF"].inputs["Coat Weight"].default_value = 0.35; m.node_tree.nodes["Principled BSDF"].inputs["Coat Roughness"].default_value = 0.12
    return S.plane("floor", 90, 90, m)

def shot_hangar_a():
    S.setup(int(os.environ.get("PCT", "150")), int(os.environ.get("SMP", "48")))
    d = S.world("hangar_interior", 20, 1.15); hangar_floor()
    j = hero(); bx = j.spec["bay_x"]; place(j, -bx, 0.0, 0); J.set_bay(j, 1); J.set_rat(j, 1.0, fold=1.0)  # belly bay now at world x = 0, windmill out
    # racks of batteries stacked off to the right of the frame, a cart with one pack
    S.battery_rack((-3.0, -4.6, 0), math.radians(-12), cols=2, shelves=3, tag="rackA")
    S.battery_rack((-5.7, -4.9, 0), math.radians(-6), cols=2, shelves=3, tag="rackB")
    S.chocks(-bx + 7.6, -0.0)
    for loc, e in (((1, -3, 7), 1800), ((-5, -2, 6), 900)):
        bpy.ops.object.light_add(type="AREA", location=loc); a = bpy.context.object; a.data.energy = e; a.data.size = 3.0; a.rotation_euler = (V((0, 0, 1)) - V(loc)).to_track_quat("-Z", "Y").to_euler()
    S.camera((2.5, -0.55, 0.16), (0.0, 0.0, 0.85), 24, fstop=4.0, focus=2.5)
    return dict(n=1)

def shot_hangar_b():
    S.setup(int(os.environ.get("PCT", "150")), int(os.environ.get("SMP", "48")))
    d = S.world("hangar_interior", 200, 1.1); hangar_floor()
    j = hero(); place(j, 3.0, 11.5, -8)
    S.battery_rack((-5.2, 5.5, 0), math.radians(100), cols=2, shelves=3, tag="rackC")
    S.battery_rack((-6.4, 2.6, 0), math.radians(95), cols=2, shelves=3, tag="rackD")
    tb, pap = S.drafting_table((-1.2, 0.6, 0), 0.0); S.step_ladder((6.0, 5.0, 0), 2.6)
    for loc, e in (((0, -2, 7), 1800), ((6, 3, 6), 800)):
        bpy.ops.object.light_add(type="AREA", location=loc); a = bpy.context.object; a.data.energy = e; a.data.size = 3.5; a.rotation_euler = (V((0, 2, 1)) - V(loc)).to_track_quat("-Z", "Y").to_euler()
    S.camera((0.4, -8.8, 1.45), (0.2, 0, 1.35), 36, fstop=5.0, focus=9.0)
    return dict(n=1)

def shot_ramp():
    S.setup(int(os.environ.get("PCT", "150")), int(os.environ.get("SMP", "40"))); S.sc.view_settings.exposure = 0.3
    d = S.world("syferfontein_18d_clear_puresky", sun_az=105, strength=1.0)
    S.sun_light(d, 4.2, 0.35, (1.0, 0.84, 0.68))
    m = S.tex_mat("asph", "clean_asphalt", scale=3.0, tint="#e8e8ee"); S.plane("ramp", 800, 800, m)
    h = hero(); r = rival(); place(h, -6.5, 6.0, 52); place(r, 10.0, 22.0, 128)
    S.camera((-1.5, -17, 1.15), (0.2, 6, 3.2), 34)
    return dict(n=1)


_FIR = []
def tree(x, y, h, seed, slope):
    """Poly Haven photo-scanned fir (CC0), linked copies scaled to height h and stood on the sloped ground"""
    if not _FIR:
        before = set(bpy.data.objects)
        bpy.ops.import_scene.gltf(filepath=os.path.expanduser("~/.cache/ore_ph/fir_sapling_medium/fir_sapling_medium.gltf"))
        new = set(bpy.data.objects) - before
        for o in new:
            if o.type != "MESH": continue
            mw = o.matrix_world.copy(); o.parent = None; o.matrix_world = mw; _FIR.append(o)
        for o in new:
            if o.type != "MESH": bpy.data.objects.remove(o)
        zs = [(o.matrix_world @ V(c)).z for o in _FIR for c in o.bound_box]; _FIR.append(max(zs) - min(zs))
        for o in _FIR[:-1]: o.hide_render = True; o.hide_viewport = True
    rnd = random.Random(seed); z = -x * math.tan(slope); k = h / _FIR[-1]; rz = rnd.uniform(0, 6.28)
    for o in _FIR[:-1]:
        c = o.copy(); c.data = o.data; S.sc.collection.objects.link(c); c.hide_render = False; c.hide_viewport = False
        c.scale = (k, k, k * rnd.uniform(0.92, 1.1)); c.rotation_euler = (0, 0, rz); c.location = V((x, y, z))

def shot_hill():
    """S10: the road the boy freewheels down (bike and rider are drawn in 2D on top)"""
    S.setup(int(os.environ.get("PCT", "150")), int(os.environ.get("SMP", "40"))); S.sc.view_settings.exposure = 0.1
    d = S.world("syferfontein_6d_clear_puresky", sun_az=70, strength=1.0); S.sun_light(d, 4.0, 0.4, (1.0, 0.9, 0.78))
    sl = math.radians(7.0)
    g = S.plane("grass", 400, 400, S.tex_mat("grass", "aerial_grass_rock", scale=4.0, tint="#a8c878")); g.location = (0, 0, -0.05); g.rotation_euler = (0, sl, 0)
    r = S.plane("road", 400, 2.4, S.tex_mat("asphr", "clean_asphalt", scale=3.0, tint="#d8d8de")); r.rotation_euler = (0, sl, 0)
    ln = mat("line", "#e8e4d8", 0.6)
    for sd in (-1, 1):
        o = box("edge", (0, sd * 2.2, 0.012), (400, 0.12, 0.01), ln); o.rotation_euler = (0, sl, 0)
    for q in range(60):
        o = box("dash", (-95 + q * 3.2, 0, 0.0), (1.6, 0.14, 0.01), ln); o.location.z = -o.location.x * math.tan(sl) + 0.012; o.rotation_euler = (0, sl, 0)
    rnd = random.Random(7)
    for q in range(40):
        x = -70 + q * 4.2 + rnd.uniform(-1, 1); tree(x, rnd.uniform(6, 14), rnd.uniform(5, 9), q, sl)
    for q in range(10):
        x = -60 + q * 14.0 + rnd.uniform(-3, 3); tree(x, -rnd.uniform(9, 16), rnd.uniform(6, 9), q + 50, sl)
    S.camera((0.4, -3.6, 0.85), (0.4, 0, 0.8), 30, fstop=2.8, focus=3.6)
    return dict(n=1)

def shot_ramp_air():
    """outro finale: the airliner has landed, people wave"""
    S.setup(int(os.environ.get("PCT", "150")), int(os.environ.get("SMP", "40"))); S.sc.view_settings.exposure = 0.3
    d = S.world("syferfontein_18d_clear_puresky", sun_az=105, strength=1.0); S.sun_light(d, 4.2, 0.35, (1.0, 0.84, 0.68))
    m = S.tex_mat("asph", "clean_asphalt", scale=3.0, tint="#e8e8ee"); S.plane("ramp", 800, 800, m)
    a = J.build(J.SPEC_AIR, dict(stripe="#c0392b", stripe2="#e8e8e8", tail="#c0392b"), tag="a", gear=True); place(a, 0.0, 34.0, 205)
    S.camera((-2.5, -9.0, 1.1), (1.2, 12, 4.0), 30)
    return dict(n=1)

def shot_hangar_c():
    """S1: the batteries he refuses to add: three racks behind him, the jet beyond"""
    S.setup(int(os.environ.get("PCT", "150")), int(os.environ.get("SMP", "48")))
    d = S.world("hangar_interior", 200, 1.1); hangar_floor()
    j = hero(); place(j, 8.5, 15.0, -24)
    for q, (x, y, r) in enumerate(((-2.7, 6.2, 0.08), (0.2, 6.6, 0.0), (3.0, 6.2, -0.08))): S.battery_rack((x, y, 0), math.pi + r, cols=2, shelves=3, tag="rk%d" % q)
    for loc, e in (((0, -1, 7), 1800), ((4, 6, 6), 900)):
        bpy.ops.object.light_add(type="AREA", location=loc); a = bpy.context.object; a.data.energy = e; a.data.size = 3.5; a.rotation_euler = (V((0, 4, 1)) - V(loc)).to_track_quat("-Z", "Y").to_euler()
    S.camera((0.0, -3.4, 1.15), (0.1, 6.0, 1.45), 26, fstop=3.2, focus=7.0)
    return dict(n=1)

def shot_cock_screens():
    """straight at the instrument panel, three screens in frame (the readouts are drawn on them in 2D)"""
    S.setup(int(os.environ.get("PCT", "150")), int(os.environ.get("SMP", "48")))
    d = S.world("kloofendal_43d_clear_puresky", sun_az=70, strength=1.0); S.sun_light(d, 3.0, 0.5)
    cockpit(os.environ.get("ACC", "#2f6fb3")); K.cloud_deck(z=-2000.0); cock_lights()
    S.camera((0.42, 0.0, 0.9), (1.1, 0.0, 0.86), 30)
    return dict(n=1)

def shot_hangar_d():
    """S4: the drafting table where the loser tears up his design"""
    S.setup(int(os.environ.get("PCT", "150")), int(os.environ.get("SMP", "48")))
    d = S.world("hangar_interior", 200, 1.1); hangar_floor()
    j = hero(); place(j, 5.0, 13.0, -14)
    S.battery_rack((-4.2, 6.0, 0), math.radians(100), cols=2, shelves=3, tag="rackC")
    tb, pap = S.drafting_table((0.0, 2.2, 0), 0.0); S.step_ladder((4.6, 5.5, 0), 2.6)
    for loc, e in (((0, -1, 7), 1800), ((4, 4, 6), 900)):
        bpy.ops.object.light_add(type="AREA", location=loc); a = bpy.context.object; a.data.energy = e; a.data.size = 3.5; a.rotation_euler = (V((0, 3, 1)) - V(loc)).to_track_quat("-Z", "Y").to_euler()
    S.camera((0.2, -2.0, 1.25), (0.0, 2.2, 0.95), 26, fstop=3.2, focus=4.2)
    return dict(n=1)

def shot_ramp_b():
    """S16: the hero jet has landed softly; the two men stand by its nose"""
    S.setup(int(os.environ.get("PCT", "150")), int(os.environ.get("SMP", "40"))); S.sc.view_settings.exposure = 0.3
    d = S.world("syferfontein_18d_clear_puresky", sun_az=105, strength=1.0); S.sun_light(d, 4.2, 0.35, (1.0, 0.84, 0.68))
    m = S.tex_mat("asph", "clean_asphalt", scale=3.0, tint="#e8e8ee"); S.plane("ramp", 800, 800, m)
    h = hero(); place(h, -4.0, 14.0, 168); r = rival(); place(r, 16.0, 30.0, 140)
    S.camera((1.5, -1.5, 1.3), (-1.0, 12, 2.2), 28)
    return dict(n=1)

SHOTS = {"hangar_a": shot_hangar_a, "hangar_b": shot_hangar_b, "ramp": shot_ramp}
# ------------------------------------------------------------------ cockpit (interior of the hero / rival jet)
def cockpit(accent="#2f6fb3"):
    """x forward, y left, z up, floor at z = 0. Windows are open holes: the sky and the cloud deck show through."""
    P = lambda n, c, r=0.6, **k: mat("ck_" + n, c, r, **k)
    trim = P("trim", "#cfc7ba", 0.75); dark = P("dark", "#22252a", 0.65); panel = P("panel", "#2a2d33", 0.55); carpet = P("carpet", "#3c3a38", 0.95)
    leather = P("leather", "#4e3626", 0.5, coat=0.3, coat_rough=0.3); steel = P("steel", "#a3a9b0", 0.3, metal=1.0); acc = P("acc", accent, 0.4, coat=0.5)
    glass = P("scr", "#05070a", 0.04, coat=1.0, coat_rough=0.01); frame = P("frame", "#1c1f23", 0.5); red = P("red", "#c42a22", 0.4, coat=0.4); amber = P("amber", "#e0a020", 0.5)
    B = lambda n, c, s, m, **k: box(n, c, s, m, **k)
    B("floor", (0.6, 0, -0.02), (3.2, 2.4, 0.04), carpet)
    # side walls with a window each side
    for sd in (1, -1):
        y = sd * 1.07
        B("wl1", (0.6, y, 0.45), (3.0, 0.1, 0.9), trim); B("wl2", (0.6, y, 1.72), (3.0, 0.1, 0.5), P("trimE", "#cfc7ba", 0.8, emit="#cfc7ba", estr=0.45))      # below / above the window
        B("wl3", (-0.6, y, 1.3), (0.7, 0.1, 0.8), trim); B("wl4", (1.55, y, 1.3), (0.5, 0.1, 0.8), trim)        # pillars
        B("reveal", (0.6, y, 1.462), (3.0, 0.1, 0.012), P("rev", "#cfc7ba", 0.8, emit="#cfc7ba", estr=0.6))
        B("pane", (0.55, sd * 1.12, 1.18), (1.75, 0.01, 0.6), P("sky", "#bcd8f2", 1.0, emit="#a8cdf0", estr=1.3))
        B("sill", (0.7, y - sd * 0.06, 0.93), (2.2, 0.16, 0.05), trim, bevel=0.01)
        B("winframe", (0.5, y, 1.28), (1.55, 0.06, 0.04), frame); B("winframe", (0.5, y, 1.62), (1.55, 0.06, 0.04), frame)
    B("roof", (0.6, 0, 2.0), (3.2, 2.4, 0.12), trim); B("overhead", (0.5, 0, 1.92), (1.3, 0.7, 0.1), panel, bevel=0.02)
    for q in range(5):
        for r in range(7): B("sw", (0.0 + q * 0.2, -0.28 + r * 0.095, 1.86), (0.05, 0.03, 0.05), steel if (q + r) % 3 else amber, bevel=0.006)
    # windshield frame: slanted pillars and a centre post, panes are open
    for sd in (1, -1):
        B("wspill", (1.62, sd * 0.78, 1.45), (0.1, 0.1, 1.0), dark, rot=(0, math.radians(-24), 0), bevel=0.02)
    B("wspost", (1.62, 0, 1.45), (0.07, 0.07, 1.0), dark, rot=(0, math.radians(-24), 0), bevel=0.015)
    B("wstop", (1.34, 0, 1.97), (0.2, 1.7, 0.1), dark, bevel=0.02)
    # glareshield + instrument panel
    B("glare", (1.32, 0, 1.07), (0.34, 1.9, 0.06), dark, rot=(0, math.radians(7), 0), bevel=0.025)
    B("dash", (1.2, 0, 0.62), (0.2, 1.9, 0.78), panel, bevel=0.03); B("dashtop", (1.27, 0, 1.0), (0.32, 1.9, 0.06), dark, bevel=0.02)
    scr = [(-0.62, 0.0, 0.3), (-0.3, 0.0, 0.3), (0.0, 0.0, 0.34), (0.34, 0.0, 0.3), (0.64, 0.0, 0.3)]
    for q, (yy, _, w) in enumerate(scr):
        B("bez", (1.085, yy, 0.86), (0.04, w + 0.04, 0.3), frame, bevel=0.01); B("screen", (1.063, yy, 0.86), (0.012, w, 0.26), glass)
        for k in range(6): B("kn", (1.07, yy - w / 2 + 0.03 + k * (w - 0.06) / 5, 0.675), (0.03, 0.026, 0.026), steel if k % 2 else amber, bevel=0.004)
    B("stby", (1.075, 0.0, 0.56), (0.04, 0.17, 0.12), frame, bevel=0.01); B("stbyg", (1.055, 0.0, 0.56), (0.012, 0.14, 0.1), glass)
    for sd in (1, -1):  # side-stick/yoke columns + grips
        yc = sd * 0.55
        tube("col", (0.78, yc, 0.55), (0.98, yc, 0.9), 0.025, dark)
        B("yk", (0.76, yc, 0.9), (0.05, 0.42, 0.04), frame, bevel=0.015); B("yk", (0.76, yc - 0.2, 0.84), (0.05, 0.04, 0.16), frame, bevel=0.01); B("yk", (0.76, yc + 0.2, 0.84), (0.05, 0.04, 0.16), frame, bevel=0.01)
        B("yb", (0.74, yc, 0.9), (0.06, 0.1, 0.1), acc, bevel=0.02)
        for k in range(-1, 2): B("pedal", (0.9, yc + k * 0.12, 0.06), (0.1, 0.1, 0.02), steel)
    # centre pedestal: throttle levers, trim wheel, radio panels
    B("ped", (0.55, 0, 0.35), (1.1, 0.34, 0.7), panel, bevel=0.03); B("pedtop", (0.55, 0, 0.72), (1.0, 0.36, 0.04), dark, bevel=0.015)
    for sd in (-1, 1):
        tube("thr", (0.7, sd * 0.07, 0.72), (0.58, sd * 0.07, 1.02), 0.012, steel); B("thrk", (0.57, sd * 0.07, 1.04), (0.06, 0.045, 0.08), frame, bevel=0.015)
    for k in range(4): B("rad", (0.2 + k * 0.17, 0, 0.745), (0.14, 0.2, 0.01), glass)
    B("lever_socket", (0.94, 0.0, 1.17), (0.06, 0.16, 0.05), dark, bevel=0.01)
    # seats
    for sd in (1, -1):
        yc = sd * 0.55
        B("seat", (-0.1, yc, 0.42), (0.55, 0.52, 0.12), leather, bevel=0.055); B("back", (-0.4, yc, 0.95), (0.14, 0.52, 0.85), leather, rot=(0, math.radians(-8), 0), bevel=0.065)
        B("head", (-0.46, yc, 1.46), (0.12, 0.34, 0.24), leather, rot=(0, math.radians(-8), 0), bevel=0.055)
        B("arm", (-0.05, yc + sd * 0.3, 0.62), (0.4, 0.08, 0.07), leather, bevel=0.025); B("seatframe", (-0.1, yc, 0.18), (0.4, 0.4, 0.3), dark, bevel=0.02)
    B("jump", (-0.25, 0, 0.3), (0.35, 0.5, 0.5), trim)  # cabin door bulkhead behind the seats
    B("bulk", (-0.95, 0, 1.0), (0.1, 2.2, 2.0), trim)

def sky_outside(az=60):
    K.cloud_deck(z=-2000.0)

def cock_lights():
    for loc, e, sz in (((0.5, 0.0, 1.85), 260, 1.2), ((2.2, 0.0, 1.5), 140, 1.6)):
        bpy.ops.object.light_add(type="AREA", location=loc); a = bpy.context.object; a.data.energy = e; a.data.size = sz
        a.rotation_euler = (V((0.2, 0, 0.9)) - V(loc)).to_track_quat("-Z", "Y").to_euler()

def shot_cock_pilot():
    """camera on the dash looking back at the two pilots' seats"""
    S.setup(int(os.environ.get("PCT", "150")), int(os.environ.get("SMP", "48"))); S.sc.view_settings.exposure = 0.0
    d = S.world("kloofendal_43d_clear_puresky", sun_az=70, strength=1.0); S.sun_light(d, 3.0, 0.5)
    cockpit(os.environ.get("ACC", "#2f6fb3")); K.cloud_deck(z=-2000.0); cock_lights()
    S.camera((1.25, 0.0, 1.3), (-0.3, 0.05, 1.12), 22)
    return dict(n=1)

def shot_cock_panel():
    """pilot's-eye view of the instrument panel with the sky ahead (screens are drawn on top in 2D)"""
    S.setup(int(os.environ.get("PCT", "150")), int(os.environ.get("SMP", "48"))); S.sc.view_settings.exposure = 0.0
    d = S.world("kloofendal_43d_clear_puresky", sun_az=70, strength=1.0); S.sun_light(d, 3.0, 0.5)
    cockpit(os.environ.get("ACC", "#2f6fb3")); K.cloud_deck(z=-2000.0); cock_lights()
    S.camera((-0.12, 0.42, 1.36), (1.1, 0.12, 0.88), 22)
    return dict(n=1)
SHOTS.update({"cock_pilot": shot_cock_pilot, "cock_panel": shot_cock_panel, "hill": shot_hill, "hangar_c": shot_hangar_c, "hangar_d": shot_hangar_d, "ramp_b": shot_ramp_b, "cock_screens": shot_cock_screens, "ramp_air": shot_ramp_air})
if __name__ == "__main__":
    out, name = os.path.abspath(sys.argv[1]), sys.argv[2]; os.makedirs(out, exist_ok=True); t0 = time.time()
    meta = SHOTS[name]()
    S.cam_json(os.path.join(out, name + ".json")); S.sc.render.filepath = os.path.join(out, name + ".jpg"); bpy.ops.render.render(write_still=True); print("DONE", name, f"{time.time() - t0:.0f}s")
