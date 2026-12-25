# Download the Poly Haven (CC0) sky, textures and tree used by blender-bg/ore3d.py.
# usage: python3 -I tools/ore_fetch.py ~/.cache/ore_ph
import json, os, sys, urllib.request
o = urllib.request.build_opener(); o.addheaders = [("User-Agent", "oa-render/1.0")]; urllib.request.install_opener(o)
OUT = os.path.expanduser(sys.argv[1])
def get(u, p):
    os.makedirs(os.path.dirname(p), exist_ok=True)
    if not os.path.exists(p): urllib.request.urlretrieve(u, p)
def files(a): return json.load(urllib.request.urlopen("https://api.polyhaven.com/files/" + a))
for a in "snow_02 snow_field_aerial gravel_stones rock_face rusty_metal_02".split():
    d = files(a)
    for k in ("Diffuse", "nor_gl", "Rough"): get(d[k]["2k"]["jpg"]["url"], f"{OUT}/{a}/{k}.jpg")
for a in ("passendorf_snow",): get(files(a)["hdri"]["4k"]["hdr"]["url"], f"{OUT}/{a}.hdr")
for a in ("fir_sapling_medium",):
    g = files(a)["gltf"]["1k"]["gltf"]; get(g["url"], f"{OUT}/{a}/{a}.gltf")
    for rel, v in g["include"].items():
        p = os.path.normpath(f"{OUT}/{a}/{rel}"); assert p.startswith(os.path.normpath(f"{OUT}/{a}") + os.sep), rel
        get(v["url"], p)
print("ok")
