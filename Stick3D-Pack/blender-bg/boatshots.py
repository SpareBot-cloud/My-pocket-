# Open-sea shots of the Turbinia Short (Style V1.2, Cycles on CPU): A (chase between the grey warships), B (aerial: the grand parade, patrol boats
# fall behind), J (closing shot, one clock step behind A's first frame so the Short loops).
# usage: python boatshots.py <outdir> <shot> <t0> [t1 ...]  |  <t0> <t1> step      env PCT (default 75), SMP (14), MB (2), FPS (15), REDO
# t = story time (s, trimmed voice track). Every frame is a pure function of t; motion blur = MB sub-frames averaged.
import sys, os, math, json, time, random
import numpy as np
import bpy
from mathutils import Vector
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import jetscene as JS
JS.PH = os.path.expanduser(os.environ.get("BOAT_PH", "~/.cache/boat_ph"))
import boatsea as BS, boatships as SH, boatturbinia as TU, boat_state as S, spray as SP
from jet import lin

class Ctx: pass
C = Ctx()
PCT = int(os.environ.get("PCT", "75")); SMP = int(os.environ.get("SMP", "14")); K = int(os.environ.get("MB", "2"))
V = S.V_FAST
SKY = "kloofendal_48d_partly_cloudy_puresky"
LANE = 26.0                                   # warship lines sit this far either side of Turbinia's lane (squeezed a little for the picture)

def xt(t): return V * t                       # Turbinia's x at story time t (open-sea shots), valid for negative t too

def common(sun_az=25.0, wave_h=0.85, size=200.0):
    sc = JS.setup(PCT, SMP, 1080, 1920); sc.view_settings.view_transform = "ACES 1.3"; sc.view_settings.look = "None"; C.sc = sc
    d = JS.world(SKY, strength=1.0, sun_az=sun_az); JS.sun_light(d, energy=3.2, angle=0.04, color=(1.0, 0.95, 0.86))
    C.W = BS.Waves(height=wave_h); C.sea = BS.Sea(C.W); C.im = BS.new_image(2048); C.size = size
    C.sea.material((C.im, (0.0, 0.0, size)))
    C.sc.cycles.transparent_max_bounces = 256     # more than all the cards: a ray that runs out of bounces comes back black (a hard dark oval in the smoke seen end-on)
    C.smoke = SP.Puffs("smoke", 100, "#4a4a50"); C.spray = SP.Puffs("spr", 70, "#f6fafc"); C.steam = SP.Puffs("stm", 20, "#ffffff")

def fleet(n_per_line=12, x_first=-420.0, pitch=150.0):
    """three flattened ship designs, cloned along two lines either side of the lane"""
    vs = []
    for i, spec in enumerate((dict(), dict(funnels=3, L=124.0, B=22.5, hull="#868b90"), dict(L=111.0, B=21.0, hull="#767c83", fb=7.6))):
        s = SH.battleship(spec, name=f"bb{i}", seed=i + 1, tag=f"v{i}"); j = SH.flatten(s, f"bbflat{i}"); j.hide_render = True; vs.append(j)
    rng = random.Random(5); C.ships = []
    for side, y in ((1, LANE), (-1, -LANE)):
        for k in range(n_per_line):
            x = x_first + k * pitch + rng.uniform(-14, 14); v = vs[rng.randrange(3)]
            o = SH.clone(v, f"ship_{side}_{k}", (x, y, 0.0), yaw=0.0, scale=1.0); C.ships.append((o, x, y, v.dimensions.x, v.dimensions.y))

def turbinia():
    C.T = TU.turbinia(); C.pin = []
    p = SH.pinnace(None, 1.0); j = SH.flatten(p, "pinflat"); j.hide_render = True
    for i in range(3): C.pin.append(SH.clone(j, f"pin{i}"))

def ships_pose(t):
    for o, x, y, L, B in C.ships:
        h = float(C.W.height(x, y, t)); o.location = (x, y, h * 0.25 - 0.1)
        sx, sy = C.W.slope(x, y, t); o.rotation_euler = (float(sy) * 0.18, -float(sx) * 0.18, 0.0)

def turbinia_pose(t, speed, x, y=0.0, trim=0.045):
    h = float(C.W.height(x, y, t)); sx, sy = C.W.slope(x, y, t)
    bounce = 0.05 * math.sin(t * 7.3) * min(1.0, speed / 10)
    C.T.location = (x, y, h * 0.55 + 0.06 + bounce + 0.28 * min(1, speed / 14)); C.T.rotation_euler = (float(sy) * 0.25, -trim * min(1.0, speed / 12) - float(sx) * 0.25, 0.0)

def effects(t, x_of, speed, cam_loc, y=0.0, trim_bow=0.0, smk_cap=99.0, thin=0.0):
    """bow spray, funnel smoke, rooster tail behind the stern. x_of(tb) = Turbinia's x at time tb.
    thin 0..1: see-through, ragged smoke for a camera that looks straight down the trail (puffs piled end-on read as a solid black rock)"""
    def sprayer(sd):
        def make(tb, a, r):
            xb = x_of(tb) + 13.2; vx = 0.35 * speed * (0.8 + 0.4 * r.random()); vy = sd * (3.2 + 4.0 * r.random()); vz = 3.4 + 3.2 * r.random()
            z = 0.15 + vz * a - 4.9 * a * a; al = 0.85 * max(0.0, 1 - a / 0.8) * min(1.0, a * 18) * min(1.0, speed / 8)
            return ((xb + vx * a, y + sd * 0.8 + vy * a, max(z, 0.05)), 0.5 + 1.5 * a, al if z > 0 else 0.0, r.uniform(0, 6.28))
        return make
    parts = SP.stream(t, 34 * min(1.0, speed / 6), 0.8, 21, sprayer(1)) + SP.stream(t, 34 * min(1.0, speed / 6), 0.8, 22, sprayer(-1))
    def tail(tb, a, r):
        xb = x_of(tb) - 16.0; z = 0.1 + (3.0 * a - 4.0 * a * a) * (0.8 + 0.4 * r.random()); vy = r.uniform(-1.2, 1.2)
        return ((xb - speed * 0.12 * a, y + vy * a, max(z, 0.05)), 0.9 + 1.8 * a, 0.7 * max(0.0, 1 - a / 0.9) * min(1.0, a * 14) * min(1.0, speed / 9) * (1 if z > 0.04 else 0), r.uniform(0, 6.28))
    parts += SP.stream(t, 22 * min(1.0, speed / 6), 0.9, 23, tail)
    C.spray.show(parts, cam_loc)
    zf = 8.0; sk = min(1.0, speed / 10.0)             # a slow chug makes a thin grey trail, not a balloon
    def smk(tb, a, r):
        xb = x_of(tb) + 1.6; w = 1.0 - math.exp(-a / 0.55)    # born at the funnel mouth (funnel is at local x = 1.6)
        return ((xb - 1.2 * w, y + r.uniform(-0.15, 0.15) + 0.5 * a * r.uniform(-1, 1) * 0.5, zf + 0.9 * a + 1.4 * w), min(smk_cap, 0.8 + (0.9 + 3.4 * a * r.uniform(0.8, 1.2)) * (0.6 + 0.4 * sk)), min(0.92, 0.6 * max(0.0, 1 - a / 4.6) ** 1.3 * min(1.0, a * 60) * (0.45 + 0.55 * sk) * (1 + 1.6 * math.exp(-a / 0.5))), r.uniform(0, 6.28))
    sm = SP.stream(t, 8 + 12 * sk, 4.6, 24, smk)
    if thin:   # a little smaller and fainter, and scattered more the further it is from the funnel, so sky and ships show through the plume
        def loose(q): g = thin * min(1.0, max(0.0, q[1] - 1.0) / 2.0); return ((q[0][0], q[0][1] + 1.6 * g * math.sin(q[3] * 7.1), q[0][2] + 1.1 * g * math.sin(q[3] * 3.7)), q[1] * (1 - 0.18 * thin), q[2] * (1 - 0.45 * thin), q[3])
        sm = [loose(q) for q in sm]
    if os.environ.get('DBG'): [print('PUFF', [round(v, 1) for v in q[0]], round(q[1], 1), round(q[2], 2), 'dist', round((Vector(q[0]) - Vector(cam_loc)).length, 1)) for q in sm]
    sm = [(q[0], q[1], q[2] * min(1.0, max(0.0, ((Vector(q[0]) - Vector(cam_loc)).length - 7.0) / 12.0)), q[3]) for q in sm]   # puffs close to the lens fade out (no dark blobs)
    C.smoke.show(sm, cam_loc)
    if os.environ.get('SMK'):
        a, b = map(int, os.environ['SMK'].split(':'))
        for i, o in enumerate(C.smoke.objs):
            if not (a <= i < b): o.hide_render = True

def camera(loc, tgt, lens, fstop=6.3, focus=None):
    cam = C.sc.camera
    if cam is None: cam = JS.camera(loc, tgt, lens=lens)
    cam.location = Vector(loc); cam.rotation_euler = (Vector(tgt) - cam.location).to_track_quat("-Z", "Y").to_euler(); cam.data.lens = lens
    cam.data.dof.use_dof = fstop is not None
    if fstop: cam.data.dof.aperture_fstop = fstop; cam.data.dof.focus_distance = max(0.5, focus if focus else (Vector(tgt) - Vector(loc)).length)
    return cam

# ---------- the three open-sea shots ----------
def cam_A(t):
    k = S.ss(0.8, 3.13, t); bx = xt(t)
    loc = (bx - 26.0 - 8.0 * k, 1.8 - 5.0 * k, 2.1 + 6.5 * k); tgt = (bx + 4.0 + 2.0 * k, 0.0, 1.8 - 0.6 * k)
    return loc, tgt, 28.0 + 4.0 * k
def cam_J(ts):
    """last shot: pulled far back and high so the boat is tiny under the question, easing into shot A's first framing (the loop)"""
    m = S.ss(-(S.END - S.CUT['J'][0]), 0.0, ts); bx = xt(ts)
    a = (bx - 62.0, 5.0, 15.0); b = (bx - 26.0, 1.8, 2.1); ta = (bx + 2.0, 0.0, 1.0); tb = (bx + 4.0, 0.0, 1.8)
    return tuple(S.lerp(a[i], b[i], m) for i in range(3)), tuple(S.lerp(ta[i], tb[i], m) for i in range(3)), 28.0
def cam_B(t):
    u = S.ss(3.13, 8.10, t); bx = xt(t)
    loc = (bx + 34.0 - 8.0 * u, -7.0 + 5.0 * u, 8.0 + 20.0 * u); tgt = (bx - 20.0 + 4.0 * u, 0.0, 1.0)
    return loc, tgt, 30.0

def patrol_x(i, t):
    """steam picket boats start close behind Turbinia and are left far astern"""
    v = 7.4 + 0.5 * i; x0 = xt(3.13) - 21.0 - 7.0 * i - v * 3.13
    return x0 + v * t
PIN_Y = (4.5, -5.0, 0.5)

# ---- shot G2: after the nine propellers click on, the boat leaps away down the lane from a camera that stays put
G_T0 = 23.2
_GG = np.linspace(0.0, 2.0, 801)
def v_g(e): return 3.0 + 15.0 * S.ss(0.05, 1.0, e)
_GX = np.concatenate([[0.0], np.cumsum([(v_g(a) + v_g(b)) * 0.5 * (b - a) for a, b in zip(_GG[:-1], _GG[1:])])])
def xg(e): return float(np.interp(e, _GG, _GX)) - 16.0 + (0.0 if e >= 0 else 3.0 * e)
def cam_G(e): return (-42.0, -6.5 + 1.0 * S.ss(0, 1.4, e), 1.7), (10.0, 0.0, 2.2), 24.0   # starts far enough back that the whole boat is in frame

def pose_G(shot, t):
    e = t - G_T0; bx = xg(e); sp = v_g(max(e, 0.0)); loc, tgt, lens = cam_G(e); C.sea.set_time(e + 5.0)
    for p in C.pin: p.hide_render = True
    turbinia_pose(e, sp, bx, trim=0.07)
    ships_pose(e)
    camera(loc, tgt, lens, 5.6, (Vector(tgt) - Vector(loc)).length)
    yaw = math.degrees(math.atan2(tgt[1] - loc[1], tgt[0] - loc[0])); C.sea.update(e + 5.0, loc, yaw)
    x0 = -60.0; y0 = -C.size / 2
    C.sea.map_node.inputs["Location"].default_value = (-x0 / C.size, -y0 / C.size, 0); C.sea.map_node.inputs["Scale"].default_value = (1 / C.size, 1 / C.size, 1)
    boats = [BS.Boat(lambda tt: xg(tt), 0.0, max(sp, 4.0), 32.0, 2.7, 1.0)]
    ships = [(x, y, L, B) for (_, x, y, L, B) in C.ships if x0 - 80 < x < x0 + C.size + 80]
    BS.put_image(C.im, BS.wake_map(e, boats, x0, y0, C.size, 2048, ships=ships))
    effects(e, xg, sp, loc, smk_cap=3.2)   # the old puffs stay where the slow start left them: keep them small, not balloons
    return loc

# ---- shots D1 (wide: the boat chugs) and D2 (medium on deck for the stopwatch man; camera JSON for the 2D overlay): open water, fleet far off
D_T0 = 12.45
def xd(e): return 3.0 * e + 0.12 * math.sin(e * 2.2)
def cam_D(shot, e):
    bx = xd(e)
    if shot == "D1": return (bx * 0.55 - 8.0, -37.0, 3.4), (bx, 0.0, 2.6), 32.0
    k = S.ss(0.0, 1.8, e - 1.0)
    return (bx + 10.4 + 0.3 * k, -2.4 - 0.2 * k, 2.3), (bx + 8.2, 0.05, 1.95), 46.0

MAN_X, MAN_Y = 8.0, -0.30                             # where the stopwatch man stands (Turbinia's own coordinates): clear of the skylight box (nearer the camera), roof lamp fully behind his hat
def anchors_D():
    import boatturbinia as TUR
    z = TUR.deck_z(MAN_X); bpy.context.view_layer.update(); w = C.T.matrix_world @ Vector((MAN_X, MAN_Y, z))
    up = C.T.matrix_world.to_3x3() @ Vector((0, 0, 1)); return {"feet": [w.x, w.y, w.z], "up": [up.x, up.y, up.z]}

def pose_D(shot, t):
    e = t - D_T0; bx = xd(e); sp = 3.2 + 0.4 * math.sin(e * 2.2); loc, tgt, lens = cam_D(shot, e); C.sea.set_time(e + 9.0)
    for p in C.pin: p.hide_render = True
    for o, x, y, L, B in C.ships:
        far = y > 0
        o.hide_render = not far; o.location = (x * 0.9 + 80.0, 330.0, -0.3) if far else o.location
    turbinia_pose(e, sp, bx, trim=0.012)
    camera(loc, tgt, lens, 5.6, (Vector(tgt) - Vector(loc)).length)
    yaw = math.degrees(math.atan2(tgt[1] - loc[1], tgt[0] - loc[0])); C.sea.update(e + 9.0, loc, yaw)
    x0 = bx - C.size / 2; y0 = -C.size / 2
    C.sea.map_node.inputs["Location"].default_value = (-x0 / C.size, -y0 / C.size, 0); C.sea.map_node.inputs["Scale"].default_value = (1 / C.size, 1 / C.size, 1)
    boats = [BS.Boat(lambda tt: xd(tt), 0.0, 3.2, 32.0, 2.7, 0.55)]
    BS.put_image(C.im, BS.wake_map(e, boats, x0, y0, C.size, 2048))
    effects(e, xd, sp, loc)
    return loc

def pose_frame(shot, t):
    if shot in ("D1", "D2"): return pose_D(shot, t)
    if shot == "G": return pose_G(shot, t)
    """put everything where it is at story time t; returns (camera location, wake boats)"""
    ts = t - S.END if shot == "J" else t
    camf = cam_A if shot in ("A", "J") else cam_B
    loc, tgt, lens = cam_J(ts) if shot == "J" else camf(ts)
    bx = xt(ts); C.sea.set_time(ts)
    turbinia_pose(ts, V, bx)
    boats = [BS.Boat(lambda tt: xt(tt), 0.0, V, 32.0, 2.7, 1.0)]
    for i, p in enumerate(C.pin):
        px = patrol_x(i, ts); sp = 7.4 + 0.5 * i; h = float(C.W.height(px, PIN_Y[i], ts))
        vis = shot == "B" or (shot == "A" and False)
        p.hide_render = not vis; p.location = (px, PIN_Y[i], h * 0.5 + 0.08); p.rotation_euler = (0, -0.03, 0.0)
        if vis: boats.append(BS.Boat((lambda tt, i=i: patrol_x(i, tt)), PIN_Y[i], sp, 16.0, 3.3, 0.8))
    ships_pose(ts)
    camera(loc, tgt, lens, 5.6, (Vector(tgt) - Vector(loc)).length)
    yaw = math.degrees(math.atan2(tgt[1] - loc[1], tgt[0] - loc[0])); C.sea.update(ts, loc, yaw)
    x0 = bx - C.size / 2 + (20 if shot == "B" else 0); y0 = -C.size / 2
    C.sea.map_node.inputs["Location"].default_value = (-x0 / C.size, -y0 / C.size, 0); C.sea.map_node.inputs["Scale"].default_value = (1 / C.size, 1 / C.size, 1)
    ships = [(x, y, L, B) for (_, x, y, L, B) in C.ships if x0 - 80 < x < x0 + C.size + 80]
    BS.put_image(C.im, BS.wake_map(ts, boats, x0, y0, C.size, 2048, ships=ships))
    effects(ts, xt, V, loc, thin=1.0 - S.ss(4.2, 5.4, ts) if shot == "B" else 0.0)
    return loc

def main():
    T0 = time.time(); out, shot = sys.argv[1], sys.argv[2]; args = sys.argv[3:]; os.makedirs(out, exist_ok=True)
    common(sun_az=25.0); fleet(); turbinia(); import boatcaus; boatcaus.apply(); print("BUILD", round(time.time() - T0, 1), "s", flush=True)
    import boatrun; boatrun.run(out, shot, args, pose_frame, C.sc, K, T0, cam_json=(shot in ('D1', 'D2')), extra=anchors_D if shot in ('D1', 'D2') else None, fg=shot in ('D1', 'D2'))

if __name__ == "__main__": main()
