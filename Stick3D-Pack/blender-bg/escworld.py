# The hill of the escape fire Short (Mann Gulch, Montana 1949): steep dry golden grass, scattered rocks and pines, the far side of the gulch, the same ground after the fire.
# Metres, z up. +y = uphill, the fire comes up from -y. Pictures are saved as separate light layers (escplate.py), so fire, smoke, people and their shadows can be added and retuned afterwards (tools/esc_comp.py).
import os, sys, math, glob, json
import bpy, numpy as np
from mathutils import Vector, Matrix
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import dolkit as K
from dolkit import V, lin, pbr, mat, box
import blsveg as VG
from escground import H, vn, fbm, sm
TREES = os.path.expanduser("~/.cache/esc/trees"); SUN = (18.0, 40.0)                                # az (0 = +x, 90 = +y), height: late afternoon light from the right
def cam_sample(): M = np.array(K.cam.matrix_world); return (np.linalg.inv(M), K.cam.data.lens, M[:3, 3].copy())
def sky(hdr="kloofendal_48d_partly_cloudy_puresky", rot=0.0, strength=0.9, top=6.0):
    """photo sky with its own sun cut off (the sun is a lamp, so its light can be switched off for the second layer)"""
    w = bpy.data.worlds.new("w"); K.sc.world = w; w.use_nodes = True; nt = w.node_tree; N = nt.nodes.new; L = nt.links.new; bg = nt.nodes["Background"]; e = N("ShaderNodeTexEnvironment"); e.image = bpy.data.images.load(f"{K.PH}/{hdr}.hdr"); tc, mp, c = N("ShaderNodeTexCoord"), N("ShaderNodeMapping"), N("ShaderNodeVectorMath"); mp.inputs["Rotation"].default_value = (0, 0, math.radians(rot)); c.operation = "MINIMUM"; c.inputs[1].default_value = (top,) * 3; L(tc.outputs["Generated"], mp.inputs[0]); L(mp.outputs[0], e.inputs[0]); L(e.outputs[0], c.inputs[0]); L(c.outputs[0], bg.inputs[0]); bg.inputs[1].default_value = strength
def sunlamp(energy=4.6, az=None, el=None): return K.sun(az if az is not None else SUN[0], el if el is not None else SUN[1], energy, 0.55, "#ffe6bf")
# ---------------------------------------------------------------- ground
def _polar(c, rmax=1600.0, na=900, r0=0.25):
    """round net about the camera: fine near it, coarse far away, no seams"""
    k = 2 * math.pi / na * 1.15; rr = [0.0]; r = r0
    while r < rmax: rr.append(r); r = max(r * (1 + k), r + 0.05)
    a = np.arange(na) * 2 * math.pi / na; R, A = np.meshgrid(rr[1:], a, indexing="ij"); return c[0] + R * np.cos(A), c[1] + R * np.sin(A), len(rr) - 1, na
def ground(m, name="hill", rmax=1600.0, center=None, lift=0.0):
    c = center if center is not None else K.cam.location; X, Y, nr, na = _polar(c, rmax); Z = H(X, Y) + lift; i = np.arange((nr - 1) * na).reshape(nr - 1, na); j = np.roll(i, -1, 1); f = np.stack([i, i + na, j + na, j], -1).reshape(-1, 4)
    o = len(X.ravel()); cap = np.stack([np.full(na, o), np.arange(na), np.roll(np.arange(na), -1)], 1); me = bpy.data.meshes.new(name); me.from_pydata(np.vstack([np.stack([X.ravel(), Y.ravel(), Z.ravel()], 1), [[c[0], c[1], float(H(np.array(c[0]), np.array(c[1]))) + lift]]]).tolist(), [], f.tolist() + cap.tolist()); me.shade_smooth(); me.materials.append(m); ob = bpy.data.objects.new(name, me); K.sc.collection.objects.link(ob); return ob
def _mixtex(name, a, b, sa, sb, scale, tint=None, bright=1.0, sat=1.0, rough=0.95, lo=0.42, hi=0.58, bump=0.6, far=None):
    """two photo grounds mixed by slow noise, in world metres; far = plain colour that takes over with distance (no tile pattern on far hills)"""
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; N = nt.nodes.new; L = nt.links.new; bs = nt.nodes["Principled BSDF"]; co = N("ShaderNodeNewGeometry").outputs["Position"]
    def tex(fo, s, fn, cs):
        mp = N("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (1 / s,) * 3; L(co, mp.inputs[0]); t = N("ShaderNodeTexImage"); t.image = bpy.data.images.load(f"{K.PH}/{fo}/{fn}.jpg", check_existing=True); t.image.colorspace_settings.name = cs; t.projection = "BOX"; t.projection_blend = 0.2; L(mp.outputs[0], t.inputs[0]); return t.outputs[0]
    nz = N("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 1 / scale; nz.inputs["Detail"].default_value = 7; nz.inputs["Roughness"].default_value = 0.62; L(co, nz.inputs["Vector"]); mr = N("ShaderNodeMapRange"); mr.inputs[1].default_value = lo; mr.inputs[2].default_value = hi; L(nz.outputs[0], mr.inputs[0])
    def mx(x, y, f, dt="RGBA", bl="MIX"):
        q = N("ShaderNodeMix"); q.data_type = dt; q.blend_type = bl; (L(f, q.inputs[0]) if hasattr(f, "links") or not isinstance(f, (int, float)) else setattr(q.inputs[0], "default_value", f))
        for v, s in ((x, 6), (y, 7)):
            if isinstance(v, (tuple, list)): q.inputs[s].default_value = v
            else: L(v, q.inputs[s])
        return q.outputs[2]
    c = mx(tex(a, sa, "Diffuse", "sRGB"), tex(b, sb, "Diffuse", "sRGB"), mr.outputs[0]); h = N("ShaderNodeHueSaturation"); h.inputs["Saturation"].default_value = sat; h.inputs["Value"].default_value = bright; L(c, h.inputs["Color"]); c = h.outputs[0]
    if tint: c = mx(c, lin(tint), 1.0, bl="MULTIPLY")
    if far:
        cd = N("ShaderNodeCameraData"); fr = N("ShaderNodeMapRange"); fr.inputs[1].default_value = 30; fr.inputs[2].default_value = 160; fr.inputs[4].default_value = 0.85; L(cd.outputs["View Distance"], fr.inputs[0]); n2 = N("ShaderNodeTexNoise"); n2.inputs["Scale"].default_value = 0.045; n2.inputs["Detail"].default_value = 9; n2.inputs["Roughness"].default_value = 0.7; L(co, n2.inputs["Vector"]); r2 = N("ShaderNodeMapRange"); r2.inputs[1].default_value = 0.33; r2.inputs[2].default_value = 0.67; L(n2.outputs[0], r2.inputs[0]); c = mx(c, mx(lin(far[0]), lin(far[1]), r2.outputs[0]), fr.outputs[0])
    L(c, bs.inputs["Base Color"]); bs.inputs["Roughness"].default_value = rough; bs.inputs["Specular IOR Level"].default_value = 0.15; nm = N("ShaderNodeNormalMap"); nm.inputs[0].default_value = bump; L(mx(tex(a, sa, "nor_gl", "Non-Color"), tex(b, sb, "nor_gl", "Non-Color"), mr.outputs[0]), nm.inputs[1]); L(nm.outputs[0], bs.inputs["Normal"]); return m
DRYG = lambda: _mixtex("dryhill", "withered_grass", "dry_ground_rocks", 2.2, 2.6, 6.0, tint="#fff0d2", bright=1.35, sat=0.62, lo=0.5, hi=0.68, far=("#85733f", "#c2a566"))
BURNT = lambda: _mixtex("burnt", "burned_ground_01", "burned_ground_01", 2.4, 3.7, 1.7, tint="#d6d3cf", bright=1.15, sat=0.30, lo=0.4, hi=0.6, bump=1.0, far=("#2a2725", "#55514d"))
# ---------------------------------------------------------------- grass
def protos(kind):
    """scanned tufts in straw colours ("dry"), or the black stubble that is left ("burnt")"""
    out = []; b = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=f"{K.PH}/grass_medium_01/grass_medium_01.gltf"); bpy.context.view_layer.update()
    for o in set(bpy.data.objects) - b:
        o.hide_render = True
        if o.type == "MESH" and any(k in o.name for k in ("tall_", "large_", "mid_")): out.append(o)
    for m in {m for o in out for m in o.data.materials}:
        nt = m.node_tree; N = nt.nodes.new; L = nt.links.new; b = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED"); src = b.inputs["Base Color"].links[0].from_socket; bw = N("ShaderNodeRGBToBW"); L(src, bw.inputs[0]); mr = N("ShaderNodeMapRange"); mr.inputs[2].default_value = 0.12; mr.inputs[3].default_value = 0.62 if kind != "burnt" else 0.42; mr.inputs[4].default_value = 1.3; L(bw.outputs[0], mr.inputs[0]); ia = N("ShaderNodeAttribute"); ia.attribute_type = "INSTANCER"; ia.attribute_name = "hue"; cr = N("ShaderNodeValToRGB"); e = cr.color_ramp.elements
        cols = ((0.0, "#b07c38"), (0.3, "#d8a450"), (0.62, "#edc878"), (0.86, "#f7e0a6"), (1.0, "#dcbc70")) if kind == "dry" else ((0.0, "#100f0e"), (0.5, "#211e1c"), (0.8, "#3d3936"), (0.93, "#6b6560"), (1.0, "#8a8279")) if kind == "burnt" else ((0.0, "#4f7f2c"), (0.4, "#6fa03a"), (0.75, "#93b94c"), (0.95, "#c3c463"), (1.0, "#d8c878"))
        for i, (p, c) in enumerate(cols): q = e[0] if i == 0 else e[len(e) - 1] if i == len(cols) - 1 else e.new(p); q.position = p; q.color = lin(c)
        L(ia.outputs["Fac"], cr.inputs[0]); mu = N("ShaderNodeMix"); mu.data_type = "RGBA"; mu.blend_type = "MULTIPLY"; mu.inputs[0].default_value = 1.0; L(cr.outputs[0], mu.inputs[6]); L(mr.outputs[0], mu.inputs[7]); L(mu.outputs[2], b.inputs["Base Color"]); b.inputs["Roughness"].default_value = 0.6; b.inputs["Specular IOR Level"].default_value = 0.25
        if b.inputs["Alpha"].links: L(VG.cutout(nt, b.inputs["Alpha"].links[0].from_socket), b.inputs["Alpha"])
        if kind != "burnt":                                                                       # light comes through dry blades
            out_ = next(n for n in nt.nodes if n.type == "OUTPUT_MATERIAL"); s = out_.inputs["Surface"].links[0].from_socket; 
            if s.node == b: tr = N("ShaderNodeBsdfTranslucent"); L(mu.outputs[2], tr.inputs[0]); a = N("ShaderNodeMixShader"); tp = N("ShaderNodeBsdfTransparent"); ms = N("ShaderNodeMixShader"); al = b.inputs["Alpha"].links[0].from_socket if b.inputs["Alpha"].links else None; a.inputs[0].default_value = 0.45; L(b.outputs[0], a.inputs[1]); (L(al, ms.inputs[0]) if al else setattr(ms.inputs[0], "default_value", 1.0)); L(tp.outputs[0], ms.inputs[1]); L(tr.outputs[0], ms.inputs[2]); L(ms.outputs[0], a.inputs[2]); L(a.outputs[0], out_.inputs["Surface"])
    return sorted(out, key=lambda o: o.name)
def points(views, rings, cap, clear=None, seed=5, zup=0.25, margin=1.15):
    loc = np.mean([s[2] for s in views], 0); rg = np.random.default_rng(seed); pts = []; r0 = 0.0
    for st, r1 in rings:
        n = int(r1 / st) + 1; g = np.arange(-n, n + 1) * st; X, Y = np.meshgrid(g + loc[0], g + loc[1]); X = X.ravel(); Y = Y.ravel(); r = np.hypot(X - loc[0], Y - loc[1]); k = (r >= r0) & (r < r1); X = X[k] + rg.uniform(-.5, .5, k.sum()) * st; Y = Y[k] + rg.uniform(-.5, .5, k.sum()) * st; Z = H(X, Y); vis, d = VG.seen(np.stack([X, Y, Z + zup], 1), views, margin); pts.append(np.stack([X[vis], Y[vis], Z[vis], d[vis]], 1)); r0 = r1
    T = np.concatenate(pts)
    if clear is not None: T = T[~clear(T[:, 0], T[:, 1])]
    return T[np.argsort(T[:, 3])][:cap].T
RINGS = ((0.10, 7.0), (0.14, 14.0), (0.22, 28.0), (0.38, 55.0), (0.72, 110.0), (1.5, 230.0), (3.2, 620.0))
def grass(views, kind="dry", size=1.0, rings=RINGS, cap=330000, clear=None, seed=5, flat=1.0, short=None):
    """tufts everywhere the shot can see; "burnt" uses the same places, so black stubble stands exactly where the grass stood"""
    x, y, z, d = points(views, rings, cap, clear, seed); rg = np.random.default_rng(seed + 1); pr = protos(kind); k = rg.integers(0, len(pr), len(x)); yaw = rg.uniform(0, 6.283, len(x)); hue = np.clip(0.48 + (vn(x / 7.0, y / 7.0, 3) - 0.5) * 0.9 + (vn(x / 45.0, y / 45.0, 9) - 0.5) * 0.8 + rg.normal(0, 0.16, len(x)), 0, 0.97 + 0.03 * (rg.random(len(x)) < 0.3)); lean = rg.normal(0, 0.13, len(x)); up = rg.uniform(0.7, 1.35, len(x))
    sz = np.interp(d, [0, 7, 14, 28, 55, 110, 230, 620], [1.9, 2.0, 2.1, 2.5, 3.2, 4.4, 6.6, 11.0]) * rg.uniform(0.7, 1.3, len(x)) * size * (0.70 + 0.6 * vn(x / 4.0, y / 4.0, 31))
    if short is not None: sz = sz * short(x, y)                                                     # trampled where people stand, so the tall blades don't hide them
    if kind == "burnt": keep = rg.random(len(x)) < 0.55; sz = sz * 0.8; up = up * np.interp(d, [0, 30, 200], [0.30, 0.22, 0.10]); hue = np.clip(rg.beta(1.2, 2.2, len(x)), 0, 1)
    else: keep = np.ones(len(x), bool)
    for i, o in enumerate(pr): q = (k == i) & keep; VG._instance(f"{kind}{i}", o, np.stack([x[q], y[q], z[q] - 0.02], 1), np.stack([lean[q], lean[q] * 0.6, yaw[q]], 1), np.stack([sz[q], sz[q], sz[q] * up[q] * flat], 1), {"hue": hue[q]}, coll="veg_" + kind)
    print("GRASS", kind, int(keep.sum()), flush=True)
# ---------------------------------------------------------------- rocks, trees
def rocks(views, n_far=260.0, dens=1.0, seed=17, clear=None, smax=1.0):
    """grey boulders half sunk in the slope"""
    obs = []
    for a in ("namaqualand_boulder_02", "namaqualand_boulder_03", "namaqualand_boulder_05", "namaqualand_boulder_04", "boulder_01"):
        b = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=f"{K.PH}/{a}/{a}.gltf"); bpy.context.view_layer.update()
        for o in set(bpy.data.objects) - b:
            o.hide_render = True
            if o.type != "MESH": continue
            obs.append((o, 1.0 / max(max(o.dimensions), 0.01))); [greyrock(m) for m in o.data.materials]
    x, y, z, d = points(views, ((2.6, 50.0), (5.0, 130.0), (11.0, n_far)), 9000, clear, seed, zup=0.4); rg = np.random.default_rng(seed); m = fbm(x / 19.0, y / 19.0, 77, 3); ok = rg.random(len(x)) < dens * (0.55 * sm((m - 0.52) / 0.12) + 0.02); x, y, z, d = [q[ok] for q in (x, y, z, d)]; size = np.minimum(rg.uniform(0.35, 1.5, len(x)) ** 1.7 * np.interp(d, [0, 50, 130, 300], [0.8, 1.2, 2.2, 3.5]), np.interp(d, [0, 6, 20], [0.35, 0.8, 9]) * smax); k = rg.integers(0, len(obs), len(x)); r = rg.uniform(0, 6.283, len(x))
    for i, (o, u) in enumerate(obs): q = k == i; VG._instance(f"rk{i}", o, np.stack([x[q], y[q], z[q] - 0.12 * size[q]], 1), np.stack([rg.uniform(-.3, .3, q.sum()), rg.uniform(-.3, .3, q.sum()), r[q]], 1), np.stack([size[q] * u] * 3, 1), coll="rocks")
    print("ROCKS", len(x), flush=True)
def greyrock(m, sat=0.35, val=0.85):
    t = m.node_tree; q = next(n for n in t.nodes if n.type == "BSDF_PRINCIPLED").inputs["Base Color"]
    if q.is_linked and q.links[0].from_node.type != "HUE_SAT": h = t.nodes.new("ShaderNodeHueSaturation"); h.inputs["Saturation"].default_value, h.inputs["Value"].default_value = sat, val; t.links.new(q.links[0].from_socket, h.inputs["Color"]); t.links.new(h.outputs[0], q)
def trees(views, spots, lit=1.0, burnt=False, seed=3):
    """spots = [(x, y, height)]: photo-scanned pines and firs as alpha-cut cards"""
    if not len(spots) or not glob.glob(TREES + '/*.json'): return
    import blsworld as BW; BW.CARDS = TREES; VG.SAT, VG.HUE = (0.15, 0.5) if burnt else (0.95, 0.5); lib = VG.library(); A = np.array(spots, float); rg = np.random.default_rng(seed); loc = np.mean([v[2] for v in views], 0); n = VG._stand(lib, rg.integers(0, len(lib), len(A)), A[:, 0], A[:, 1], H(A[:, 0], A[:, 1]), A[:, 2], loc, rg, lit * (0.25 if burnt else 1.0), "tr"); print("TREES", n, flush=True)
def scatter_trees(box_, n, seed=4, thick=0.45, hmin=9, hmax=17, keep=None):
    """loose groups of trees inside x0, x1, y0, y1"""
    rs = np.random.default_rng(seed); x = rs.uniform(box_[0], box_[1], n * 12); y = rs.uniform(box_[2], box_[3], n * 12); c = fbm(x / 60.0, y / 60.0, 5 + seed, 3); ok = rs.random(len(x)) < np.clip((c - thick) * 5, 0, 1)
    if keep is not None: ok &= keep(x, y)
    x, y = x[ok][:n], y[ok][:n]; return list(zip(x, y, rs.uniform(hmin, hmax, len(x))))
