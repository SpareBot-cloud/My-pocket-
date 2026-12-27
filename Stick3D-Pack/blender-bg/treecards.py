# Alpha-cut tree cards for the frozen-lake Short (film-effects list: leaf cards + translucency): photo-scanned Poly Haven
# firs (CC0, fir_tree_01 and fir_sapling) rendered once from the front into transparent linear EXRs, with snow on the
# needles and light passing through them. The scenes then stand flat cards of these along the shores (cheap to render).
# usage: python treecards.py          (needs tools/ice_fetch.py first) -> ~/.cache/ice_gen/trees/*.exr + trees.json
import os, sys, json, math
import bpy
from mathutils import Vector, Matrix
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import jetscene as JS
JS.PH = os.path.expanduser(os.environ.get("ICE_PH", "~/.cache/ice_ph"))
OUT = os.path.expanduser("~/.cache/ice_gen/trees"); SKY = "kloofendal_48d_partly_cloudy_puresky"
MODELS = {"fir_tree_01": (1200, 2), "fir_sapling": (360, 1)}   # card height in px, views per tree

def dress(mt):
    """snow caught on the upward faces + light passing through the needles"""
    nt = mt.node_tree; b = next((n for n in nt.nodes if n.type == "BSDF_PRINCIPLED"), None)
    if not b: return
    out = next(n for n in nt.nodes if n.type == "OUTPUT_MATERIAL"); leaf = "twig" in mt.name
    g = nt.nodes.new("ShaderNodeNewGeometry"); sp = nt.nodes.new("ShaderNodeSeparateXYZ"); nt.links.new(g.outputs["True Normal"], sp.inputs[0])
    az = nt.nodes.new("ShaderNodeMath"); az.operation = "ABSOLUTE"; nt.links.new(sp.outputs["Z"], az.inputs[0])
    nz = nt.nodes.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 1.3; nz.inputs["Detail"].default_value = 5; nt.links.new(g.outputs["Position"], nz.inputs["Vector"])
    ad = nt.nodes.new("ShaderNodeMath"); ad.operation = "MULTIPLY_ADD"; nt.links.new(nz.outputs["Fac"], ad.inputs[0]); ad.inputs[1].default_value = 2.4; nt.links.new(az.outputs[0], ad.inputs[2])
    mr = nt.nodes.new("ShaderNodeMapRange"); mr.inputs["From Min"].default_value = 1.95; mr.inputs["From Max"].default_value = 2.15; nt.links.new(ad.outputs[0], mr.inputs["Value"])
    base = b.inputs["Base Color"]; src = base.links[0].from_socket if base.links else None
    mx = nt.nodes.new("ShaderNodeMix"); mx.data_type = "RGBA"; nt.links.new(mr.outputs[0], mx.inputs[0])
    if src: nt.links.new(src, mx.inputs[6])
    else: mx.inputs[6].default_value = base.default_value
    mx.inputs[7].default_value = (0.78, 0.83, 0.9, 1); nt.links.new(mx.outputs[2], base); b.inputs["Roughness"].default_value = 0.7
    if not leaf: return
    tl = nt.nodes.new("ShaderNodeBsdfTranslucent"); nt.links.new(mx.outputs[2], tl.inputs["Color"])
    surf = out.inputs["Surface"].links[0].from_socket
    ms = nt.nodes.new("ShaderNodeMixShader"); ms.inputs[0].default_value = 0.4; nt.links.new(surf, ms.inputs[1]); nt.links.new(tl.outputs[0], ms.inputs[2])
    # keep the needle cut-out on the translucent half too
    al = b.inputs["Alpha"].links[0].from_socket if b.inputs["Alpha"].links else None
    if al:
        tr = nt.nodes.new("ShaderNodeBsdfTransparent"); m2 = nt.nodes.new("ShaderNodeMixShader"); nt.links.new(al, m2.inputs[0]); nt.links.new(tr.outputs[0], m2.inputs[1]); nt.links.new(ms.outputs[0], m2.inputs[2]); ms = m2
    nt.links.new(ms.outputs[0], out.inputs["Surface"])

def main():
    os.makedirs(OUT, exist_ok=True); meta = []
    for model, (px, views) in MODELS.items():
        sc = JS.setup(100, int(os.environ.get("SMP", "48"))); sc.cycles.transparent_max_bounces = 64; sc.cycles.max_bounces = 4
        d = JS.world(SKY, strength=1.15, sun_az=-55.0); JS.sun_light(d, energy=2.4, angle=0.02, color=(1.0, 0.92, 0.8))
        JS.sun_light(Vector((-0.4, 0.8, 0.45)).normalized(), energy=2.0, angle=0.05, color=(1.0, 0.86, 0.66))   # back light: the needle edges glow
        before = set(bpy.data.objects)
        bpy.ops.import_scene.gltf(filepath=os.path.join(JS.PH, model, model + ".gltf")); bpy.context.view_layer.update()
        trees = sorted((o for o in set(bpy.data.objects) - before if o.type == "MESH"), key=lambda o: o.name)
        for mt in {s.material for o in trees for s in o.material_slots}: dress(mt)
        sc.render.film_transparent = True
        r = sc.render; r.image_settings.file_format = "OPEN_EXR"; r.image_settings.color_mode = "RGBA"; r.image_settings.color_depth = "16"
        cd = bpy.data.cameras.new("c"); cd.type = "ORTHO"; cam = bpy.data.objects.new("c", cd); sc.collection.objects.link(cam); sc.camera = cam
        for o in trees:
            for t in trees: t.hide_render = t is not o
            for v in range(views):
                o.rotation_mode = "XYZ"; base_m = o.matrix_world.copy()
                c0 = sum((base_m @ Vector(c) for c in o.bound_box), Vector()) / 8
                o.matrix_world = Matrix.Translation((c0.x, c0.y, 0)) @ Matrix.Rotation(math.radians(95 * v), 4, "Z") @ Matrix.Translation((-c0.x, -c0.y, 0)) @ base_m
                bpy.context.view_layer.update()
                bb = [o.matrix_world @ Vector(c) for c in o.bound_box]
                x0, x1 = min(p.x for p in bb), max(p.x for p in bb); z1 = max(p.z for p in bb); z0 = 0.0
                w, h = (x1 - x0) * 1.02, (z1 - z0) * 1.01
                r.resolution_x, r.resolution_y = max(64, int(px * w / h)), px
                cd.ortho_scale = max(w, h); cam.location = ((x0 + x1) / 2, -60, z0 + h / 2); cam.rotation_euler = (math.radians(90), 0, 0)
                name = f"{model}_{trees.index(o)}_{v}"
                r.filepath = os.path.join(OUT, name + ".exr"); bpy.ops.render.render(write_still=True)
                meta.append({"name": name, "w": w, "h": h, "kind": model}); print("DONE", name, r.resolution_x, r.resolution_y, flush=True)
                o.matrix_world = base_m
    json.dump(meta, open(os.path.join(OUT, "trees.json"), "w"))

if __name__ == "__main__": main()
