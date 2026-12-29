# The sea for the Turbinia Short (Style V1.2, Cycles on CPU).
# Real Gerstner waves (a sum of travelling trochoids, so crests sharpen), a camera-following fan mesh whose topology is fixed
# (only vertex positions move each frame), crest foam from the wave Jacobian, and a world-space "wake map" picture (white water behind
# every moving boat, lap foam around every ship) that the shader reads by world x/y. Everything is a pure function of time t.
# World: metres, +z up, sea level z = 0.  Waves travel toward WIND_DIR.
import os, sys, math
import numpy as np
import bpy
from mathutils import Vector
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from jet import lin
import shores as SH

G = 9.81
class Waves:
    def __init__(s, seed=4, wind_deg=75.0, height=1.0, n=14, lam=(2.2, 70.0), spread=38.0):
        rng = np.random.default_rng(seed); s.n = n
        s.lam = np.exp(rng.uniform(math.log(lam[0]), math.log(lam[1]), n)); s.k = 2 * math.pi / s.lam
        s.amp = height * 0.0062 * s.lam ** 0.88                      # gentle spectrum: long swell is taller, ripples stay small
        s.th = np.radians(wind_deg + rng.normal(0, spread, n)); s.dx, s.dy = np.cos(s.th), np.sin(s.th)
        s.w = np.sqrt(G * s.k); s.ph = rng.uniform(0, 2 * math.pi, n)
        s.Q = np.clip(0.55 / (n * s.amp * s.k), 0, 0.9)               # sharpness, total steepness < 1 so loops never form
    def _phase(s, x, y, t):
        return s.k * (s.dx * x[..., None] + s.dy * y[..., None]) - s.w * t + s.ph
    def height(s, x, y, t):
        """surface height at world (x, y), ignoring the small sideways shift of the Gerstner points"""
        x = np.asarray(x, float); y = np.asarray(y, float)
        return (s.amp * np.sin(s._phase(x, y, t))).sum(-1)
    def slope(s, x, y, t):
        """dz/dx, dz/dy for pitching ships"""
        x = np.asarray(x, float); y = np.asarray(y, float); c = np.cos(s._phase(x, y, t))
        return (s.amp * s.k * s.dx * c).sum(-1), (s.amp * s.k * s.dy * c).sum(-1)
    def displace(s, x, y, t):
        """positions of the water points that start at (x, y); returns X, Y, Z, foam (0..1), crest (0..1)"""
        ph = s._phase(x, y, t); c, sn = np.cos(ph), np.sin(ph)
        qa = s.Q * s.amp
        X = x + (qa * s.dx * c).sum(-1); Y = y + (qa * s.dy * c).sum(-1); Z = (s.amp * sn).sum(-1)
        jxx = 1 - (qa * s.k * s.dx * s.dx * sn).sum(-1); jyy = 1 - (qa * s.k * s.dy * s.dy * sn).sum(-1); jxy = -(qa * s.k * s.dx * s.dy * sn).sum(-1)
        J = jxx * jyy - jxy * jxy
        foam = np.clip((0.50 - J) * 3.2, 0, 1)
        top = s.amp.sum() * 0.55
        crest = np.clip(Z / top * 0.5 + 0.5, 0, 1)
        return X, Y, Z, foam, crest

# ---------- the fan mesh ----------
class Sea:
    def __init__(s, waves, span_deg=62.0, na=260, r0=0.45, rmax=9000.0, ratio=1.021):
        s.W = waves; s.na = na; s.span = math.radians(span_deg)
        s.r = r0 * ratio ** np.arange(int(math.log(rmax / r0) / math.log(ratio)) + 1); s.nr = len(s.r)
        nv = s.na * s.nr; faces = []
        for j in range(s.nr - 1):
            for i in range(s.na - 1):
                a = j * s.na + i; faces.append((a, a + 1, a + 1 + s.na, a + s.na))
        me = bpy.data.meshes.new("sea"); me.from_pydata(np.zeros((nv, 3)).tolist(), [], faces); me.update()
        me.attributes.new("sea", "FLOAT_COLOR", "POINT")
        s.me = me; s.ob = bpy.data.objects.new("sea", me); bpy.context.scene.collection.objects.link(s.ob)
        for p in me.polygons: p.use_smooth = True
        s.cam_dir = None
    def update(s, t, cam_loc, yaw_deg):
        """yaw_deg = camera heading (deg from +x toward +y). rebuild positions for time t"""
        ang = math.radians(yaw_deg) + np.linspace(-s.span, s.span, s.na)
        R, A = np.meshgrid(s.r, ang, indexing="ij")                       # (nr, na)
        x0 = cam_loc[0] + R * np.cos(A); y0 = cam_loc[1] + R * np.sin(A)
        X, Y, Z, foam, crest = s.W.displace(x0, y0, t)
        far = np.clip(1 - (R - 1500) / 5000, 0.0, 1)                       # flatten the far swell so the horizon is a clean line
        co = np.stack([X, Y, Z * far], -1).astype(np.float32).reshape(-1, 3)
        s.me.vertices.foreach_set("co", co.ravel()); s.me.update()
        col = np.stack([foam * far, crest, np.zeros_like(foam), np.ones_like(foam)], -1).astype(np.float32).reshape(-1)
        s.me.attributes["sea"].data.foreach_set("color", col)
    def material(s, wake, deep="#1b2d30", crest="#4a6264", haze=True):
        """wake = (image, (x0, y0, size)) world patch the foam picture covers"""
        m = bpy.data.materials.new("sea"); m.use_nodes = True; nt = m.node_tree; b = nt.nodes["Principled BSDF"]
        s.mat = m; s.nt = nt; s.ob.data.materials.append(m)
        at = nt.nodes.new("ShaderNodeAttribute"); at.attribute_name = "sea"; at.attribute_type = "GEOMETRY"
        sp = nt.nodes.new("ShaderNodeSeparateColor"); nt.links.new(at.outputs["Color"], sp.inputs[0])
        geo = nt.nodes.new("ShaderNodeNewGeometry"); pos = geo.outputs["Position"]
        cd = nt.nodes.new("ShaderNodeCameraData")
        # --- wake picture sampled by world x/y
        img, (x0, y0, size) = wake
        mp = nt.nodes.new("ShaderNodeMapping"); mp.vector_type = "POINT"
        mp.inputs["Location"].default_value = (-x0 / size, -y0 / size, 0); mp.inputs["Scale"].default_value = (1 / size, 1 / size, 1); s.map_node = mp
        nt.links.new(pos, mp.inputs["Vector"])
        tx = nt.nodes.new("ShaderNodeTexImage"); tx.image = img; tx.extension = "CLIP"; tx.interpolation = "Linear"; nt.links.new(mp.outputs[0], tx.inputs["Vector"]); s.tex_node = tx
        wsp = nt.nodes.new("ShaderNodeSeparateColor"); nt.links.new(tx.outputs["Color"], wsp.inputs[0])
        # --- foam: crest foam + wake foam, eaten away by noise so edges look like bubbles, not paint
        nz = nt.nodes.new("ShaderNodeTexNoise"); nz.noise_dimensions = "4D"; nz.inputs["Scale"].default_value = 3.1; nz.inputs["Detail"].default_value = 8; nt.links.new(pos, nz.inputs["Vector"]); s.w_inputs = [nz.inputs["W"]]
        nz2 = nt.nodes.new("ShaderNodeTexVoronoi"); nz2.voronoi_dimensions = "4D"; nz2.feature = "F1"; nz2.inputs["Scale"].default_value = 7.0; nt.links.new(pos, nz2.inputs["Vector"]); s.w_inputs.append(nz2.inputs["W"])
        mix1 = nt.nodes.new("ShaderNodeMath"); mix1.operation = "ADD"; nt.links.new(sp.outputs["Red"], mix1.inputs[0]); nt.links.new(wsp.outputs["Red"], mix1.inputs[1])
        lace = nt.nodes.new("ShaderNodeMath"); lace.operation = "MULTIPLY_ADD"; nt.links.new(nz.outputs["Fac"], lace.inputs[0]); lace.inputs[1].default_value = 0.9; nt.links.new(nz2.outputs["Distance"], lace.inputs[2])
        k1 = nt.nodes.new("ShaderNodeMath"); k1.operation = "MULTIPLY"; nt.links.new(mix1.outputs[0], k1.inputs[0]); k1.inputs[1].default_value = 1.35
        k2 = nt.nodes.new("ShaderNodeMath"); k2.operation = "MULTIPLY"; nt.links.new(lace.outputs[0], k2.inputs[0]); k2.inputs[1].default_value = 0.62
        k3 = nt.nodes.new("ShaderNodeMath"); k3.operation = "SUBTRACT"; nt.links.new(k1.outputs[0], k3.inputs[0]); nt.links.new(k2.outputs[0], k3.inputs[1])
        fm = nt.nodes.new("ShaderNodeMapRange"); fm.inputs["From Min"].default_value = 0.08; fm.inputs["From Max"].default_value = 0.42; fm.clamp = True; nt.links.new(k3.outputs[0], fm.inputs["Value"]); foam = fm.outputs[0]; s.foam_socket = foam
        # --- water colour: deep green-grey, brighter and greener where the crest thins (subsurface look)
        cr = nt.nodes.new("ShaderNodeMix"); cr.data_type = "RGBA"; nt.links.new(sp.outputs["Green"], cr.inputs[0])
        cr.inputs[6].default_value = lin(deep); cr.inputs[7].default_value = lin(crest)
        sh = nt.nodes.new("ShaderNodeMath"); sh.operation = "POWER"; nt.links.new(sp.outputs["Green"], sh.inputs[0]); sh.inputs[1].default_value = 2.6
        nt.links.new(sh.outputs[0], cr.inputs[0])
        fc = nt.nodes.new("ShaderNodeMix"); fc.data_type = "RGBA"; nt.links.new(foam, fc.inputs[0]); nt.links.new(cr.outputs[2], fc.inputs[6]); fc.inputs[7].default_value = lin("#f1f6f7"); nt.links.new(fc.outputs[2], b.inputs["Base Color"])
        # --- roughness: glassy, rougher with foam and with distance (anti-glitter)
        far = nt.nodes.new("ShaderNodeMapRange"); far.inputs["From Min"].default_value = 40; far.inputs["From Max"].default_value = 1400; far.inputs["To Min"].default_value = 0.05; far.inputs["To Max"].default_value = 0.30; nt.links.new(cd.outputs["View Distance"], far.inputs["Value"])
        ro = nt.nodes.new("ShaderNodeMix"); ro.data_type = "FLOAT"; nt.links.new(foam, ro.inputs[0]); nt.links.new(far.outputs[0], ro.inputs[2]); ro.inputs[3].default_value = 0.65; nt.links.new(ro.outputs[0], b.inputs["Roughness"])
        b.inputs["IOR"].default_value = 1.333; b.inputs["Subsurface Weight"].default_value = 0.0
        # --- animated normals: two noise layers whose 4th dimension (W) moves with time, strength fades with distance
        n1 = nt.nodes.new("ShaderNodeTexNoise"); n1.noise_dimensions = "4D"; n1.inputs["Scale"].default_value = 0.9; n1.inputs["Detail"].default_value = 6; n1.inputs["Roughness"].default_value = 0.55; nt.links.new(pos, n1.inputs["Vector"]); s.w_inputs.append(n1.inputs["W"])
        n2 = nt.nodes.new("ShaderNodeTexNoise"); n2.noise_dimensions = "4D"; n2.inputs["Scale"].default_value = 7.5; n2.inputs["Detail"].default_value = 4; nt.links.new(pos, n2.inputs["Vector"]); s.w_inputs.append(n2.inputs["W"])
        ad = nt.nodes.new("ShaderNodeMath"); ad.operation = "MULTIPLY_ADD"; nt.links.new(n2.outputs["Fac"], ad.inputs[0]); ad.inputs[1].default_value = 0.35; nt.links.new(n1.outputs["Fac"], ad.inputs[2])
        bp = nt.nodes.new("ShaderNodeBump"); bp.inputs["Distance"].default_value = 0.12; nt.links.new(ad.outputs[0], bp.inputs["Height"])
        fs = nt.nodes.new("ShaderNodeMapRange"); fs.inputs["From Min"].default_value = 30; fs.inputs["From Max"].default_value = 900; fs.inputs["To Min"].default_value = 0.55; fs.inputs["To Max"].default_value = 0.0; nt.links.new(cd.outputs["View Distance"], fs.inputs["Value"])
        nt.links.new(fs.outputs[0], bp.inputs["Strength"]); nt.links.new(bp.outputs["Normal"], b.inputs["Normal"])
        if haze: SH.hazed(m, near=120.0, far=3200.0, amount=0.70)
        return m
    def set_time(s, t):
        for sock in s.w_inputs: sock.default_value = t * 0.35

# ---------- wake picture (world patch, straight-line boats) ----------
def new_image(res):
    im = bpy.data.images.new("wake", res, res, alpha=False, float_buffer=True); im.colorspace_settings.name = "Non-Color"; im.alpha_mode = "NONE"; return im
def put_image(im, arr):
    """arr (res,res,3) float32 0..1, row 0 = bottom (+y small)"""
    res = im.size[0]; rgba = np.ones((res, res, 4), np.float32); rgba[..., :3] = arr; im.pixels.foreach_set(rgba.ravel()); im.update()

class Boat:
    """a hull moving along a straight line: pos(t) -> x along +dirx, with a fixed y. width = beam (m), length (m)"""
    def __init__(s, xf, y, speed, length, beam, power=1.0, dirx=1.0, name="boat"):
        s.xf, s.y, s.speed, s.length, s.beam, s.power, s.dirx, s.name = xf, y, speed, length, beam, power, dirx, name

def wake_map(t, boats, x0, y0, size, res, ships=(), seed=3):
    """foam picture for world patch [x0, x0+size] x [y0, y0+size]. R = foam, G = swell damping (unused), B = 0.
    boats: moving hulls. ships: (cx, cy, length, beam) anchored hulls with lap foam round the waterline."""
    xs = x0 + (np.arange(res) + 0.5) * size / res; ys = y0 + (np.arange(res) + 0.5) * size / res
    X, Y = np.meshgrid(xs, ys)                      # rows follow y
    F = np.zeros_like(X, np.float32)
    rng = np.random.default_rng(seed)
    for b in boats:
        cur = float(b.xf(t))
        d = (cur - X) * b.dirx                     # metres astern of the hull centre (negative = ahead)
        dy = Y - b.y
        spd = max(abs(b.speed), 0.1)
        # turbulent wake straight behind the hull, widening and fading with age
        wd = b.beam * 0.55 + 0.045 * np.clip(d, 0, None)
        core = np.exp(-(dy / wd) ** 2) * np.exp(-np.clip(d, 0, None) / (12.0 * b.power * (1 + spd / 10) + 3.0)) * (d > -b.length * 0.45)
        core *= np.clip((d + b.length * 0.45) / 3.0, 0, 1)
        # Kelvin arms
        arm_y = np.clip(d, 0, None) * math.tan(math.radians(19.5)) + b.beam * 0.6
        arms = np.exp(-((np.abs(dy) - arm_y) / (0.45 + 0.022 * np.clip(d, 0, None))) ** 2) * np.exp(-np.clip(d, 0, None) / (13 * b.power)) * (d > 0) * 0.5
        # bow wave: bright wedge right at the stem
        bow = np.exp(-(((X - cur) * b.dirx - b.length * 0.5 + 2.5) / 3.2) ** 2) * np.exp(-((np.abs(dy) - b.beam * 0.75) / 1.2) ** 2) * 1.1
        # transverse waves: faint cusped stripes that move with the boat
        trans = 0.18 * np.clip(np.cos(np.clip(d, 0, None) * 2 * math.pi / (0.64 * spd * spd / G * 6.0 + 2.0)), 0, 1) * np.exp(-(dy / (wd * 1.6)) ** 2) * np.exp(-np.clip(d, 0, None) / 18) * (d > 0)
        F = np.maximum(F, np.clip(((core + arms + bow * min(1.0, spd / 6) + trans) * min(1.0, 0.25 + spd / 9) * b.power), 0, 1.4).astype(np.float32))
    for (cx, cy, L, B) in ships:
        ex = np.abs(X - cx) / (L / 2); ey = np.abs(Y - cy) / (B / 2)
        sd = (np.power(ex ** 4 + ey ** 2.4, 1 / 2.4) - 1) * (B / 2)             # ~ signed distance (m) from the waterline outline, negative inside
        brk = 0.55 + 0.45 * np.sin(X * 0.9 + 1.7 * np.sin(Y * 0.7 + 3 * cx)) * np.sin(Y * 1.3 - X * 0.4 + cy)
        lap = np.exp(-(np.clip(sd, 0, None) / 0.45) ** 2) * (sd > -0.4) * 0.6 * np.clip(brk, 0.15, 1)
        F = np.maximum(F, lap.astype(np.float32))
    out = np.zeros((res, res, 3), np.float32); out[..., 0] = np.clip(F, 0, 1.2); return out
