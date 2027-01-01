# Autumn trees, and shrubs as alpha-cut cards (film-effects list: alpha-cut foliage): photo-scanned Poly Haven trees (CC0) rendered once from the side under an overcast
# sky into transparent linear EXRs; the leaves keep their scanned light and dark but take autumn colours. blsveg.py stands them on the hills with geometry nodes.
# usage: python blstrees.py [model ...]     (needs tools/grv_fetch.py + bls_fetch.py)  -> ~/.cache/bls_gen/trees/*.exr + <model>.json
import os, sys, json, math
import bpy
from mathutils import Vector, Matrix
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import jetscene as JS
from jet import lin
JS.PH = os.path.expanduser(os.environ.get("TUN_PH", "~/.cache/tun_ph")); OUT = os.path.expanduser("~/.cache/bls_gen/trees")
GOLD, ORANGE, RUSSET, OLIVE, BROWN = ("#e0a028", "#d8a93c"), ("#cf6a1c", "#e08a2a"), ("#8a4a22", "#a8622e"), ("#8a8f34", "#b3a53c"), ("#8a5a2c", "#a8763c")
MODELS = {"tree_small_02": (900, [GOLD, ORANGE, OLIVE], 2), "island_tree_01": (950, [OLIVE, GOLD, RUSSET], 1), "island_tree_02": (950, [ORANGE, OLIVE, BROWN], 1), "island_tree_03": (950, [GOLD, RUSSET, ORANGE], 1), "jacaranda_tree": (950, [ORANGE, GOLD, OLIVE], 1),
          "fir_tree_01": (850, [None], 2), "pine_tree_01": (850, [None], 2), "shrub_03": (380, [RUSSET, OLIVE], 1), "shrub_04": (380, [ORANGE, BROWN], 1), "shrub_01": (380, [OLIVE, BROWN], 1), "shrub_02": (380, [BROWN, OLIVE], 1)}
LEAF = ("leaf", "leaves", "twig", "foliage", "branch", "shrub", "fern", "needle", "flower", "plant", "frond")
def dress(mt, tint, always):
    """autumn colour from the scanned leaf brightness + light passing through the leaves"""
    nt = mt.node_tree; b = next((n for n in nt.nodes if n.type == "BSDF_PRINCIPLED"), None)
    if not b or not b.inputs["Base Color"].links: return
    out = next(n for n in nt.nodes if n.type == "OUTPUT_MATERIAL"); has_a = bool(b.inputs["Alpha"].links); leaf = always or has_a or any(k in mt.name.lower() for k in LEAF)
    if not leaf: return
    src = b.inputs["Base Color"].links[0].from_socket
    if tint:
        bw = nt.nodes.new("ShaderNodeRGBToBW"); nt.links.new(src, bw.inputs[0]); mr = nt.nodes.new("ShaderNodeMapRange"); mr.inputs["From Min"].default_value = 0.01; mr.inputs["From Max"].default_value = 0.16; mr.inputs["To Min"].default_value = 0.22; mr.inputs["To Max"].default_value = 1.05; nt.links.new(bw.outputs[0], mr.inputs["Value"])
        tc = nt.nodes.new("ShaderNodeTexCoord"); nz = nt.nodes.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 1.3; nz.inputs["Detail"].default_value = 5; nt.links.new(tc.outputs["Object"], nz.inputs["Vector"]); m2 = nt.nodes.new("ShaderNodeMapRange"); m2.inputs["From Min"].default_value = 0.38; m2.inputs["From Max"].default_value = 0.62; nt.links.new(nz.outputs["Fac"], m2.inputs["Value"])
        cm = nt.nodes.new("ShaderNodeMix"); cm.data_type = "RGBA"; cm.inputs[6].default_value = lin(tint[0]); cm.inputs[7].default_value = lin(tint[1]); nt.links.new(m2.outputs[0], cm.inputs[0]); mu = nt.nodes.new("ShaderNodeMix"); mu.data_type = "RGBA"; mu.blend_type = "MULTIPLY"; mu.inputs[0].default_value = 1.0; nt.links.new(cm.outputs[2], mu.inputs[6]); nt.links.new(mr.outputs[0], mu.inputs[7]); src = mu.outputs[2]; nt.links.new(src, b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = 0.6
    tl = nt.nodes.new("ShaderNodeBsdfTranslucent"); nt.links.new(src, tl.inputs["Color"]); surf = out.inputs["Surface"].links[0].from_socket; ms = nt.nodes.new("ShaderNodeMixShader"); ms.inputs[0].default_value = 0.4; nt.links.new(surf, ms.inputs[1]); nt.links.new(tl.outputs[0], ms.inputs[2])
    if has_a: al = b.inputs["Alpha"].links[0].from_socket; tr = nt.nodes.new("ShaderNodeBsdfTransparent"); m3 = nt.nodes.new("ShaderNodeMixShader"); nt.links.new(al, m3.inputs[0]); nt.links.new(tr.outputs[0], m3.inputs[1]); nt.links.new(ms.outputs[0], m3.inputs[2]); ms = m3
    nt.links.new(ms.outputs[0], out.inputs["Surface"])
def main(models):
    os.makedirs(OUT, exist_ok=True)
    for model in models:
        px, tints, views = MODELS[model]; meta = []
        for ti, tint in enumerate(tints):
            sc = JS.setup(100, int(os.environ.get("SMP", "20"))); sc.cycles.transparent_max_bounces = 32; sc.cycles.max_bounces = 4; JS.world("overcast_soil_puresky", strength=1.0); JS.sun_light(Vector((-0.45, -0.5, 0.74)).normalized(), energy=1.6, angle=0.5, color=(1.0, 0.96, 0.9)); JS.sun_light(Vector((0.4, 0.8, 0.5)).normalized(), energy=0.8, angle=0.4)
            before = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=os.path.join(JS.PH, model, model + ".gltf")); bpy.context.view_layer.update(); obs = sorted((o for o in set(bpy.data.objects) - before if o.type == "MESH"), key=lambda o: o.name)
            for mt in {s.material for o in obs for s in o.material_slots if s.material}: dress(mt, tint, model.startswith(("shrub", "fern")))
            r = sc.render; r.film_transparent = True; r.image_settings.file_format = "OPEN_EXR"; r.image_settings.color_mode = "RGBA"; r.image_settings.color_depth = "16"; cd = bpy.data.cameras.new("c"); cd.type = "ORTHO"; cd.clip_end = 500; cam = bpy.data.objects.new("c", cd); sc.collection.objects.link(cam); sc.camera = cam
            pick = obs if len(obs) <= 3 else obs[:: max(1, len(obs) // 3)][:3]
            for k, o in enumerate(pick):
                for t in obs: t.hide_render = t is not o
                for vv in range(views):
                    o.rotation_mode = "XYZ"; M0 = o.matrix_world.copy(); c0 = sum((M0 @ Vector(c) for c in o.bound_box), Vector()) / 8; o.matrix_world = Matrix.Translation((c0.x, c0.y, 0)) @ Matrix.Rotation(math.radians(95 * vv + 40 * ti), 4, "Z") @ Matrix.Translation((-c0.x, -c0.y, 0)) @ M0; bpy.context.view_layer.update(); bb = [o.matrix_world @ Vector(c) for c in o.bound_box]
                    x0, x1, z1 = min(p.x for p in bb), max(p.x for p in bb), max(p.z for p in bb); z0 = max(0.0, min(p.z for p in bb)); w, h = (x1 - x0) * 1.02, (z1 - z0) * 1.01; r.resolution_x, r.resolution_y = max(64, int(px * w / h)), px; cd.ortho_scale = max(w, h); cam.location = ((x0 + x1) / 2, -80, z0 + h / 2); cam.rotation_euler = (math.radians(90), 0, 0)
                    name = f"{model}_{ti}_{k}_{vv}"; r.filepath = os.path.join(OUT, name + ".exr"); bpy.ops.render.render(write_still=True); meta.append({"name": name, "w": w, "h": h, "kind": model, "tint": ti}); print("DONE", name, r.resolution_x, r.resolution_y, round(w, 1), round(h, 1), flush=True); o.matrix_world = M0
        json.dump(meta, open(os.path.join(OUT, model + ".json"), "w"))
if __name__ == "__main__": main(sys.argv[1:] or list(MODELS))
