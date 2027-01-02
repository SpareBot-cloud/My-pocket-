# One picture of a place of the escape fire Short as light layers: sun, sky, own colour, surface direction, distance. People, fire, smoke and shadows are added by tools/esc_comp.py.
# usage: python escplate.py <ABS outdir> <shot> [variant ...]      env PCT (of 1080x1920) SMP
import os, sys, time, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, bpy, OpenEXR
import dolkit as K
def setup(smp=40, pct=None, over=1.0):
    K.cam = None; K._PROTO.clear(); sc = K.setup(smp, pct); r = sc.render; r.resolution_x, r.resolution_y = int(round(1080 * over / 2) * 2), int(round(1920 * over / 2) * 2); sc.cycles.transparent_max_bounces = 64; vl = sc.view_layers[0]; vl.use_pass_normal = vl.use_pass_diffuse_color = vl.use_pass_z = True; sc.cycles.adaptive_threshold = 0.02; sc.cycles.pixel_filter_type = "BLACKMAN_HARRIS"; return sc
def _render():
    sc = K.sc; r = sc.render; bpy.ops.render.render(write_still=False); im = bpy.data.images["Render Result"]; q = r.image_settings; q.media_type = "MULTI_LAYER_IMAGE"; q.file_format = "OPEN_EXR_MULTILAYER"; q.color_depth = "32"; f = f"/tmp/escp_{os.getpid()}.exr"; im.save_render(f, scene=sc); d = {}
    for p in OpenEXR.File(f).parts:
        for c, v in p.channels.items(): d[c] = v.pixels
    os.remove(f); return d
def _pick(d, key):
    k = next(k for k in d if key in k); return d[k]
def save(path, alpha=False):
    """two renders: with the sun and without it; their difference is the sunlight"""
    sc = K.sc; t = time.time(); bpy.context.view_layer.update(); suns = [o for o in sc.objects if o.type == "LIGHT" and o.data.type == "SUN"]
    a = _render(); full = _pick(a, "Combined")
    for o in suns: o.hide_render = True
    sm = sc.cycles.samples; sc.cycles.samples = max(8, int(sm * 0.6)); b = _render(); sky = _pick(b, "Combined"); sc.cycles.samples = sm
    for o in suns: o.hide_render = False
    if os.environ.get("KEYS"): print(list(a))
    z = _pick(a, "Depth"); z = z[..., 0] if z.ndim == 3 else z; z = np.where(np.isfinite(z), np.minimum(z, 6e4), 6e4); nr = np.stack([_pick(a, "Normal." + c) for c in "XYZ"], -1); al = _pick(a, "Diffuse Color")[..., :3]
    o = dict(sun=np.maximum(full[..., :3] - sky[..., :3], 0), sky=sky[..., :3], alb=al, nrm=nr); o = {k: np.clip(v, -60000, 60000).astype(np.float16) for k, v in o.items()}; o["z"] = z.astype(np.float32); o["M"] = np.array(K.cam.matrix_world); o["lens"] = K.cam.data.lens; o["over"] = sc.render.resolution_x / 1080
    if alpha: o["a"] = full[..., 3].astype(np.float16)
    np.savez(path, **o); print("PLATE", path, z.shape, round(time.time() - t, 1), "s", flush=True)
if __name__ == "__main__":
    import escshots as X
    out, name = sys.argv[1], sys.argv[2]; os.makedirs(out, exist_ok=True); X.plates(out, name, sys.argv[3:])
