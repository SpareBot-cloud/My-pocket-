# Autumn cover of the mountain pass (blastpipe Short): tree / bracken / shrub cards, real 3D grass tufts in mixed autumn colours, boulders, ballast stones. Everything is placed where
# the shot's cameras can see it, thick near and thinner (but bigger) far, so no slope is ever a bare lump of soil (Arghya 2026-12-31).
import os, sys, math, random, json, glob
import numpy as np
import bpy
from mathutils import Vector, Matrix
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import jetscene as JS, blsworld as BW, grvworld as GW, kfgrass as KG
from jet import lin
RNG = np.random.default_rng; SAT = 0.8; HUE = 0.5
def seen(Pw, samples, margin=1.12, near=0.0):
    """points (N,3) -> visible in any sample view, smallest distance to a sample camera"""
    vis = np.zeros(len(Pw), bool); dmin = np.full(len(Pw), 1e9); H = np.concatenate([Pw, np.ones((len(Pw), 1))], 1)
    for M, lens, loc in samples:
        q = H @ M.T; z = -q[:, 2]; ok = z > 0.05; zz = np.maximum(z, 0.05); xn = np.where(ok, q[:, 0] / zz * lens / 18.0, 9); yn = np.where(ok, q[:, 1] / zz * lens / 32.0, 9); dd = np.linalg.norm(Pw - loc, axis=1)
        vis |= ok & (np.abs(xn) < margin) & (np.abs(yn) < margin); dmin = np.minimum(dmin, dd)
        if near: vis |= dd < near
    return vis, dmin
def _instance(name, geo_obj, pts, rot, scl, extra=None, coll="veg"):
    """one point cloud, one geometry-nodes instancer (point attributes reach the material as INSTANCER attributes)"""
    if not len(pts): return
    me = bpy.data.meshes.new(name + "pts"); me.vertices.add(len(pts)); me.vertices.foreach_set("co", np.asarray(pts, np.float32).ravel()); me.attributes.new("rot", "FLOAT_VECTOR", "POINT").data.foreach_set("vector", np.asarray(rot, np.float32).ravel()); me.attributes.new("scl", "FLOAT_VECTOR", "POINT").data.foreach_set("vector", np.asarray(scl, np.float32).ravel())
    for k, v in (extra or {}).items(): me.attributes.new(k, "FLOAT", "POINT").data.foreach_set("value", np.asarray(v, np.float32))
    me.update(); ng = bpy.data.node_groups.new(name, "GeometryNodeTree"); ng.interface.new_socket("Geometry", in_out="INPUT", socket_type="NodeSocketGeometry"); ng.interface.new_socket("Geometry", in_out="OUTPUT", socket_type="NodeSocketGeometry"); N = ng.nodes.new
    gi, go, iop, oi, er = N("NodeGroupInput"), N("NodeGroupOutput"), N("GeometryNodeInstanceOnPoints"), N("GeometryNodeObjectInfo"), N("FunctionNodeEulerToRotation"); oi.inputs["Object"].default_value = geo_obj; at = []
    for n in ("rot", "scl"): a = N("GeometryNodeInputNamedAttribute"); a.data_type = "FLOAT_VECTOR"; a.inputs["Name"].default_value = n; at.append(a)
    for x, y in ((gi.outputs[0], iop.inputs["Points"]), (oi.outputs["Geometry"], iop.inputs["Instance"]), (at[0].outputs["Attribute"], er.inputs["Euler"]), (er.outputs["Rotation"], iop.inputs["Rotation"]), (at[1].outputs["Attribute"], iop.inputs["Scale"]), (iop.outputs["Instances"], go.inputs[0])): ng.links.new(x, y)
    ob = bpy.data.objects.new(name, me); c = bpy.data.collections.get(coll)
    if not c: c = bpy.data.collections.new(coll); bpy.context.scene.collection.children.link(c)
    c.objects.link(ob); ob.modifiers.new("g", "NODES").node_group = ng; return ob
# ---------------------------------------------------------------- cards
def library():
    lib = []
    for f in sorted(glob.glob(os.path.join(BW.CARDS, "*.json"))): lib += json.load(open(f))
    return lib
def cutout(nt, sock):
    """alpha cut hard at one half: every sample is leaf or no leaf, so the distance picture is exact on foliage edges (a half-transparent leaf would count as endlessly far)"""
    m = nt.nodes.new("ShaderNodeMath"); m.operation = "GREATER_THAN"; m.inputs[1].default_value = 0.5; nt.links.new(sock, m.inputs[0]); return m.outputs[0]
def _card(c):
    """upright card with the pre-lit picture; instancer attribute lit = brightness"""
    m = bpy.data.materials.new("vc_" + c["name"]); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); N = nt.nodes.new; Lk = nt.links.new; im = bpy.data.images.load(os.path.join(BW.CARDS, c["name"] + ".exr"), check_existing=True); im.alpha_mode = "PREMUL"; t = N("ShaderNodeTexImage"); t.image = im; t.extension = "CLIP"
    a = N("ShaderNodeAttribute"); a.attribute_type = "INSTANCER"; a.attribute_name = "lit"; hs = N("ShaderNodeHueSaturation"); hs.inputs["Saturation"].default_value = SAT; hs.inputs["Hue"].default_value = HUE; Lk(t.outputs["Color"], hs.inputs["Color"]); dv = N("ShaderNodeVectorMath"); dv.operation = "SCALE"; Lk(hs.outputs[0], dv.inputs[0]); Lk(a.outputs["Fac"], dv.inputs["Scale"]); em = N("ShaderNodeEmission"); Lk(dv.outputs[0], em.inputs["Color"]); tr = N("ShaderNodeBsdfTransparent"); ms = N("ShaderNodeMixShader"); out = N("ShaderNodeOutputMaterial"); Lk(cutout(nt, t.outputs["Alpha"]), ms.inputs[0]); Lk(tr.outputs[0], ms.inputs[1]); Lk(em.outputs[0], ms.inputs[2]); Lk(ms.outputs[0], out.inputs["Surface"])
    me = bpy.data.meshes.new("vc_" + c["name"]); w, h = c["w"], c["h"]; me.from_pydata([(-w / 2, 0, 0), (w / 2, 0, 0), (w / 2, 0, h), (-w / 2, 0, h)], [], [(0, 1, 2, 3)]); me.uv_layers.new(name="UVMap").data.foreach_set("uv", np.array([0, 0, 1, 0, 1, 1, 0, 1], np.float32)); me.materials.append(m); o = bpy.data.objects.new("vc_" + c["name"], me); return o
def _cells(samples, rings, near=0.0, margin=1.1, zup=3.0, seed=5):
    """jittered cells the cameras can see: [(cell size, max distance), ...] -> x, y, z, s, d, camera distance, cell size"""
    loc = np.mean([s[2] for s in samples], 0); out = []; r0 = 0.0; rg = RNG(seed)
    for step, r1 in rings:
        n = int(r1 / step) + 1; g = np.arange(-n, n + 1) * step; X, Y = np.meshgrid(g + loc[0], g + loc[1]); X = X.ravel() + rg.uniform(-.5, .5, X.size) * step; Y = Y.ravel() + rg.uniform(-.5, .5, Y.size) * step; R = np.hypot(X - loc[0], Y - loc[1]); k = (R >= r0) & (R < r1); X, Y = X[k], Y[k]
        Z = np.zeros(len(X)); Z, S, D = BW.ground(X, Y, True); Z = BW.settled(X, Y, Z, D); vis, dm = seen(np.stack([X, Y, Z + zup], 1), samples, margin, near); out.append(np.stack([X[vis], Y[vis], Z[vis], S[vis], D[vis], dm[vis], np.full(vis.sum(), step)], 1)); r0 = r1
    return np.concatenate(out)
def slope(X, Y, e=1.5): return np.hypot(BW.ground(X + e, Y) - BW.ground(X - e, Y), BW.ground(X, Y + e) - BW.ground(X, Y - e)) / (2 * e)
STEEPU = 1.3                                                                            # the same for shrubs
STEEP = 1.15                                                                            # no trees on ground steeper than this
def woods(samples, density=1.0, clear=11.5, far=1500.0, seed=3, lit=1.0, keep=None, near_trees=True, drop=None, cells=5):
    """broadleaf woods in gold / orange / russet / olive with dark firs among them, thinning out up the mountain; bracken and shrubs along the line"""
    lib = library(); loc = np.mean([s[2] for s in samples], 0); rg = RNG(seed); T = _cells(samples, ((5.0, 90.0), (6.2, 220.0), (8.0, 480.0), (11.5, 950.0), (18.0, far)), near=0.0, zup=6.0, margin=1.18, seed=cells)
    x, y, z, s, d, cd, st = T.T; zl = np.interp(s, BW.SS, BW._Z); hgt = z - zl; mask = BW.fbm(x / 70.0, y / 70.0, 91, 4); hr = np.where(d < 0, BW.bed_half_right(s), BW.HB); lim = clear + (hr - 5.5)
    fk = BW.sm((cd - 180) / 250.0); p = 0.95 * BW.sm((mask - 0.40 + 0.06 * fk) / 0.10) * (1 - (0.75 - 0.35 * fk) * BW.sm((hgt - 55) / 90.0)) + 0.07 + 0.16 * fk; p *= (np.abs(d) > lim); p *= np.where((np.abs(d) < lim + 12) & (d < 0), 0.35, 1.0); sl = slope(x, y); p *= (sl < STEEP); ok = rg.random(len(x)) < p * density
    if keep is not None: ok &= keep(x, y, s, d)
    if not near_trees: ok &= cd > 25
    x, y, z, s, d, cd, st, hgt = [q[ok] for q in (x, y, z, s, d, cd, st, hgt)]; fir = rg.random(len(x)) < 0.10 + 0.25 * BW.sm((BW.fbm(x / 120.0, y / 120.0, 55, 3) - 0.5) / 0.1); broad = [i for i, c in enumerate(lib) if c["kind"] in ("tree_small_02", "island_tree_01", "jacaranda_tree")]; con = [i for i, c in enumerate(lib) if c["kind"].startswith(("fir", "pine"))]
    # neighbouring trees share a colour: pick the card by a slow noise, so the wood is patched in gold and russet and not confetti
    pn = BW.fbm(x / 34.0, y / 34.0, 23, 3) * 2.2 + rg.random(len(x)) * 0.55; pick = np.where(fir, np.array(con)[rg.integers(0, len(con), len(x))], np.array(broad)[(pn * len(broad)).astype(int) % len(broad)]); H = np.where(fir, rg.uniform(9, 17, len(x)), rg.uniform(6.5, 12.5, len(x))) * np.where(np.abs(d) < 24, 0.75, 1.0) * np.where(st > 11, 1.2, 1.0) * np.where(st > 17, 1.3, 1.0)
    if drop is not None: k = ~drop(x, y, s, d, H); pick, x, y, z, H = [q[k] for q in (pick, x, y, z, H)]     # single trees in the camera's way, taken out after all the dice: the rest of the wood stays as it was
    n = _stand(lib, pick, x, y, z, H, loc, rg, lit, "wood"); print("TREES", n, flush=True); return n
def _stand(lib, pick, x, y, z, H, loc, rg, lit, name):
    n = 0; yaw = np.arctan2(loc[1] - y, loc[0] - x) - math.pi / 2 + math.pi + rg.uniform(-.25, .25, len(x))
    for i in np.unique(pick):
        k = pick == i; c = lib[i]; sc = H[k] / c["h"]; fl = np.where(rg.random(k.sum()) < 0.5, -1, 1); o = _card(c)
        ob = _instance(f"{name}_{c['name']}", o, np.stack([x[k], y[k], z[k] - 0.02 * H[k]], 1), np.stack([0 * yaw[k], 0 * yaw[k], yaw[k]], 1), np.stack([sc * fl, sc, sc], 1), {"lit": lit * rg.uniform(0.72, 1.15, k.sum())}); ob.visible_shadow = False; ob.visible_diffuse = False; n += int(k.sum())
    return n
def cliff(samples, s0, s1, d0, d1, n, seed=41, lit=1.0, H=(0.5, 1.7)):
    """bushes holding on to a rock face: thrown evenly over the face (the usual scatter looks down from above and misses steep ground), in loose groups"""
    lib = library(); loc = np.mean([q[2] for q in samples], 0); rg = RNG(seed); s, d = rg.uniform(s0, s1, n), rg.uniform(d0, d1, n); ok = rg.random(n) < BW.sm((BW.fbm(s / 7.0, d / 2.2, 77, 3) - 0.44) / 0.12); s, d = s[ok], d[ok]; x, y, z0, a, g = BW.at(s); z = BW.ground(x - d * np.sin(a), y + d * np.cos(a)); d = d - 0.55; x, y = x - d * np.sin(a), y + d * np.cos(a)          # stands out from the face (which falls toward -d), not inside it
    sh = [i for i, c in enumerate(lib) if c["kind"].startswith("shrub")]; pick = np.array(sh)[rg.integers(0, len(sh), len(x))]; h = rg.uniform(*H, len(x)); k = _stand(lib, pick, x, y, z - 0.12 * h, h, loc, rg, lit * 1.15, "cliffbush"); print("CLIFF", k, flush=True); return k
def undergrowth(samples, n_max=14000, clear=8.4, far=190.0, seed=8, lit=1.0, keep=None):
    """small shrubs in brown and olive: thick on the banks beside the line, as on the reference photo"""
    lib = library(); loc = np.mean([s[2] for s in samples], 0); rg = RNG(seed); T = _cells(samples, ((1.7, 40.0), (2.6, 90.0), (4.2, far)), zup=0.6, margin=1.12); x, y, z, s, d, cd, st = T.T; hr = np.where(d < 0, BW.bed_half_right(s), BW.HB); m = BW.hue(x, y); p = BW.sm((m - 0.50) / 0.30) * (np.abs(d) > clear + hr - 5.5) * (slope(x, y) < STEEPU) * (cd > 4.0); ok = rg.random(len(x)) < 0.62 * p
    if keep is not None: ok &= keep(x, y, s, d)
    x, y, z, cd, st = [q[ok][:n_max] for q in (x, y, z, cd, st)]; grp = [[i for i, c in enumerate(lib) if (c["kind"], c["tint"]) in g] for g in ((("shrub_01", 0),), (("shrub_02", 1),), (("shrub_01", 1), ("shrub_04", 0)))]; pick = np.array([grp[g][int(q * len(grp[g]))] for g, q in zip(np.searchsorted((0.45, 0.80), rg.random(len(x))), rg.random(len(x)))], int); H = rg.uniform(0.45, 1.5, len(x)) * np.where(st > 4, 1.5, 1.0); n = _stand(lib, pick, x, y, z, H, loc, rg, lit * 1.2, "under"); print("UNDER", n, flush=True); return n
# ---------------------------------------------------------------- grass tufts (real blades)
def tuft_protos():
    """scanned tufts; every tuft picks its own autumn colour (olive green, straw, tawny, russet) from its instance number"""
    out = []; before = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=os.path.join(JS.PH, "grass_medium_01", "grass_medium_01.gltf")); bpy.context.view_layer.update()
    for o in set(bpy.data.objects) - before:
        o.hide_render = True; o.hide_viewport = True
        if o.type == "MESH" and any(k in o.name for k in ("large_", "mid_")): out.append(o)
    for m in {m for o in out for m in o.data.materials}:
        nt = m.node_tree; b = [n for n in nt.nodes if n.type == "BSDF_PRINCIPLED"][0]; src = b.inputs["Base Color"].links[0].from_socket; N = nt.nodes.new; Lk = nt.links.new; bw = N("ShaderNodeRGBToBW"); Lk(src, bw.inputs[0]); mr = N("ShaderNodeMapRange"); mr.inputs["From Min"].default_value = 0.0; mr.inputs["From Max"].default_value = 0.12; mr.inputs["To Min"].default_value = 0.45; mr.inputs["To Max"].default_value = 1.15; Lk(bw.outputs[0], mr.inputs["Value"])
        ia = N("ShaderNodeAttribute"); ia.attribute_type = "INSTANCER"; ia.attribute_name = "hue"; col = BW.ramp(nt, ia.outputs["Fac"], 1.15); mu = N("ShaderNodeMix"); mu.data_type = "RGBA"; mu.blend_type = "MULTIPLY"; mu.inputs[0].default_value = 1.0; Lk(col, mu.inputs[6]); Lk(mr.outputs[0], mu.inputs[7]); Lk(mu.outputs[2], b.inputs["Base Color"]); b.inputs["Roughness"].default_value = 0.55
        if b.inputs["Alpha"].links: Lk(cutout(nt, b.inputs["Alpha"].links[0].from_socket), b.inputs["Alpha"])
    return sorted(out, key=lambda o: o.name)
def grass(samples, n_max=260000, clear=5.85, far=420.0, seed=21, keep=None, dens=2):
    protos = tuft_protos(); rg = RNG(seed); T = np.concatenate([_cells(samples, ((0.20, 13.0), (0.29, 28.0), (0.46, 55.0), (0.80, 110.0), (1.4, 210.0), (2.4, far)), zup=0.2, margin=1.08, seed=5 + q) for q in range(dens)]); x, y, z, s, d, cd, st = T.T; hr = np.where(d < 0, BW.bed_half_right(s), BW.HB); a = np.abs(d); sl = slope(x, y, 0.7); p = BW.sm((a - (clear + hr - 5.5)) / 0.9) ** 0.6 * (1 - BW.sm((sl - 0.95) / 0.35)); ok = rg.random(len(x)) < p * 0.96
    if keep is not None: ok &= keep(x, y, s, d)
    x, y, z, cd, st = [q[ok] for q in (x, y, z, cd, st)]; o = np.argsort(cd)[:n_max]; x, y, z, cd, st = [q[o] for q in (x, y, z, cd, st)]
    size = np.interp(cd, [0, 13, 28, 55, 110, 210, 420], [1.35, 1.6, 2.0, 2.6, 3.7, 5.6, 8.0]) * rg.uniform(0.7, 1.3, len(x)); k = rg.integers(0, len(protos), len(x)); r = rg.uniform(0, 6.283, len(x))
    for i, o_ in enumerate(protos): q = k == i; ob = _instance(f"tuft{i}", o_, np.stack([x[q], y[q], z[q] - 0.02], 1), np.stack([0 * r[q], 0 * r[q], r[q]], 1), np.stack([size[q], size[q], size[q] * rg.uniform(0.75, 1.2, q.sum())], 1), {"hue": np.clip(BW.hue(x[q], y[q]) + rg.normal(0, 0.11, q.sum()), 0, 1)})
    print("GRASS", len(x), round(float(cd.max()) if len(cd) else 0), "m", flush=True); return len(x)
# ---------------------------------------------------------------- boulders and ballast
def boulders(samples, seed=17, far=320.0, dens=1.0):
    obs = []
    for a in ("boulder_01", "rock_07", "stone_01"):
        before = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=os.path.join(JS.PH, a, a + ".gltf")); bpy.context.view_layer.update()
        for o in set(bpy.data.objects) - before:
            o.hide_render = True
            if o.type != "MESH": continue
            s = max(o.dimensions); obs.append((o, 1.0 / max(s, 0.01)))
            for m in o.data.materials:                                    # the scans are pinkish: plain grey rock looks right in a meadow
                t = m.node_tree; q = next(n for n in t.nodes if n.type == "BSDF_PRINCIPLED").inputs["Base Color"]
                if q.is_linked and q.links[0].from_node.type != "HUE_SAT": h = t.nodes.new("ShaderNodeHueSaturation"); h.inputs["Saturation"].default_value, h.inputs["Value"].default_value = 0.22, 0.62; t.links.new(q.links[0].from_socket, h.inputs["Color"]); t.links.new(h.outputs[0], q)
    rg = RNG(seed); T = _cells(samples, ((3.2, 60.0), (6.0, 150.0), (11.0, far)), zup=0.5); x, y, z, s, d, cd, st = T.T; m = BW.ridged(x / 23.0, y / 23.0, 77, 4); p = 0.5 * BW.sm((m - 0.55) / 0.12) * (np.abs(d) > 9.5) + 0.02 * (np.abs(d) > 8.5); ok = rg.random(len(x)) < p * dens; x, y, z, st = [q[ok] for q in (x, y, z, st)]; size = rg.uniform(0.5, 1.7, len(x)) ** 1.6 * np.where(st > 5, 1.8, 1.0); k = rg.integers(0, len(obs), len(x)); r = rg.uniform(0, 6.283, len(x))
    for i, (o, u) in enumerate(obs): q = k == i; _instance(f"boulder{i}", o, np.stack([x[q], y[q], z[q] - 0.18 * size[q]], 1), np.stack([rg.uniform(-.3, .3, q.sum()), rg.uniform(-.3, .3, q.sum()), r[q]], 1), np.stack([size[q] * u] * 3, 1))
    print("ROCKS", len(x), flush=True)
def stones(samples, seed=11, cap=520000, scale=1.0, s0=None, s1=None):
    """real angular ballast stones over the tracks where the cameras are close"""
    meshes = GW.stone_protos(); [setattr(e, "color", lin(c)) for e, c in zip([n for n in meshes[0].materials[0].node_tree.nodes if n.type == "VALTORGB"][0].color_ramp.elements, ("#2f2c2a", "#524e49", "#66615a", "#777168", "#6d5b4f"))]; rg = RNG(seed); sc = BW.sd(np.array([q[2][0] for q in samples]), np.array([q[2][1] for q in samples]))[0]; a, b = (s0 if s0 is not None else float(sc.min()) - 190, s1 if s1 is not None else float(sc.max()) + 190); hrm = float(np.max(BW.bed_half_right(np.arange(a, b, 5.0)))); C = 0.5; S, D = np.meshgrid(np.arange(a, b, C) + C / 2, np.arange(-hrm - 2.0, 7.5, C) + C / 2); S, D = S.ravel(), D.ravel()
    x, y, z, h, g = BW.at(S); vis, dm = seen(np.stack([x - D * np.sin(h), y + D * np.cos(h), z + BAL], 1), samples, 1.2, 3.5); k = vis & (dm < 185); S, D, dm = S[k], D[k], dm[k]; o = np.argsort(dm); S, D, dm = S[o], D[o], dm[o]
    dens = np.interp(dm, [3, 6, 12, 25, 50, 75, 110, 150, 185], [1000, 620, 300, 130, 55, 35, 20, 12, 5]) * scale; sz = np.interp(dm, [3, 6, 12, 25, 50, 75, 110, 150, 185], [0.019, 0.027, 0.04, 0.062, 0.092, 0.115, 0.15, 0.19, 0.22]); out = np.abs(D) - np.where(D < 0, BW.bed_half_right(S), BW.HB); dens = np.where(out > 0, dens * 0.12 * np.exp(-out / 0.32), dens); ex = dens * C * C; far_ = dm > 30; f_ = min(1.0, max(0.25, (cap - ex[far_].sum()) / max(1.0, ex[~far_].sum()))); n = rg.poisson(np.where(far_, ex, ex * f_)); sz = np.where(far_, sz, sz * f_ ** -0.4); print('STONE SHARE', round(float(f_), 2), int(ex.sum())); S, D, sz = np.repeat(S, n) + rg.uniform(-C / 2, C / 2, n.sum()), np.repeat(D, n) + rg.uniform(-C / 2, C / 2, n.sum()), np.repeat(sz, n)
    ok = np.abs(D) <= np.where(D < 0, BW.bed_half_right(S), BW.HB) + 2.0
    for off, t0, t1 in BW.TIES: q = (S - t0) / 0.62; ok &= ~((np.abs(D - off(S)) < 1.36) & (np.abs(q - np.round(q)) * 0.62 < 0.15) & (S > t0 - 0.2) & (S < t1 + 0.2))
    S, D, sz = S[ok], D[ok], sz[ok]; m = len(S); r = sz * rg.uniform(0.72, 1.3, m); x, y, z, h, g = BW.at(S); X, Y = x - D * np.sin(h), y + D * np.cos(h); Z = np.maximum(z + BW.surf(S, D), BW.ground(X, Y)) + rg.uniform(-0.006, 0.026, m) - r * 0.25; A = np.stack([X, Y, Z, rg.uniform(-.5, .5, m), rg.uniform(-.5, .5, m), rg.uniform(0, 6.283, m), r * rg.uniform(.85, 1.25, m), r * rg.uniform(.8, 1.15, m), r * rg.uniform(.7, 1.0, m)], 1); w = rg.integers(0, len(meshes), m)
    GW.carriers(meshes, [A[w == i] for i in range(len(meshes))], "stone"); print("STONES", m, flush=True); return meshes
BAL = GW.BAL
