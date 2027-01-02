# Light-layer pictures of the places of the Plimsoll line Short: "bg" (the place), one see-through layer per moving thing (ship, crate ...), and both again as seen in a flat water mirror.
# The mixer (tools/pli_comp.py) adds moving water, people, fog, spray and light. usage: python pliplate.py <ABS outdir> <shot> [layer ...]      env PCT SMP
import os, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, bpy
from mathutils import Matrix, Vector
import dolkit as K, escplate as EP
ALLV = ("visible_camera",)
def family(roots):
    out = set()
    def rec(o): out.add(o.name); [rec(c) for c in o.children]
    for r in roots: rec(r)
    return out
def show(names, every):
    """only these objects are seen by the camera; all the others still throw shadows and bounce light"""
    for o in every: o.visible_camera = o.name in names
def mirror(path, transparent=True):
    """the scene upside down in a still water surface at z = 0 (picture is stored the right way for a lookup at the same pixel)"""
    sc = K.sc; M = K.cam.matrix_world.copy(); S = Matrix.Diagonal((1, 1, -1, 1)); m = S @ M; m.col[1] = -m.col[1]; old = (sc.render.resolution_percentage, sc.cycles.samples, sc.render.film_transparent); K.cam.matrix_world = m; sc.render.resolution_percentage = int(old[0] * .5); sc.cycles.samples = max(8, old[1] // 2); sc.render.film_transparent = transparent
    d = EP._render(); c = EP._pick(d, "Combined")[::-1]; z = EP._pick(d, "Depth"); z = (z[..., 0] if z.ndim == 3 else z)[::-1]; np.savez(path, rgba=np.clip(c, -60000, 60000).astype(np.float16), z=np.where(np.isfinite(z), np.minimum(z, 6e4), 6e4).astype(np.float32)); K.cam.matrix_world = M; sc.render.resolution_percentage, sc.cycles.samples, sc.render.film_transparent = old; print("MIRROR", path, flush=True)
def layers(out, name, groups, water=True, want=()):
    """groups = {layer name: [root objects]}; everything else is bg"""
    sc = K.sc; bpy.context.view_layer.update(); every = [o for o in sc.objects if o.type == "MESH"]; fam = {k: family(v) for k, v in groups.items()}; taken = set().union(*fam.values()) if fam else set(); base = {o.name for o in every if o.visible_camera}; bg = base - taken
    for k, names in {"bg": bg, **{k: v & base for k, v in fam.items()}}.items():
        if want and k not in want: continue
        show(names, every); sc.render.film_transparent = k != "bg"; EP.save(f"{out}/{name}_{k}.npz", alpha=k != "bg")
        if water: mirror(f"{out}/{name}_{k}_m.npz")
if __name__ == "__main__":
    import plisets as S
    out, name = sys.argv[1], sys.argv[2]; os.makedirs(out, exist_ok=True); t = time.time(); g, water = S.SHOTS[name](); print("BUILT", name, round(time.time() - t, 1), "s", flush=True); layers(out, name, g, water, sys.argv[3:]); print("DONE", name, round(time.time() - t, 1), "s", flush=True)
