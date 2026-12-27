# Download the Poly Haven (CC0) skies and textures used by blender-bg/ice*.py (frozen-lake truck Short).
# usage: python3 -I tools/ice_fetch.py ~/.cache/ice_ph
import json, os, sys, urllib.request
o = urllib.request.build_opener(); o.addheaders = [("User-Agent", "oa-render/1.0")]; urllib.request.install_opener(o)
OUT = os.path.expanduser(sys.argv[1])
def get(u, p):
    os.makedirs(os.path.dirname(p), exist_ok=True)
    if not os.path.exists(p): urllib.request.urlretrieve(u, p)
def files(a): return json.load(urllib.request.urlopen("https://api.polyhaven.com/files/" + a))
for a in "snow_02 snow_field_aerial fabric_leather_01 polar_fleece rubberized_track asphalt_snow".split():
    d = files(a)
    for k in ("Diffuse", "nor_gl", "Rough"):
        if k in d: get(d[k]["2k"]["jpg"]["url"], f"{OUT}/{a}/{k}.jpg")
for a, r in (("winter_evening", "4k"), ("frozen_lake", "2k"), ("moonlit_golf", "2k"), ("snow_field_puresky", "2k"), ("kloofendal_48d_partly_cloudy_puresky", "2k")):
    get(files(a)["hdri"][r]["hdr"]["url"], f"{OUT}/{a}.hdr")
# photo-scanned mature firs (alpha-cut needle cards), turned into flat tree cards by blender-bg/treecards.py
for a in ("fir_tree_01", "fir_sapling"):
    g = files(a)["gltf"]["1k"]["gltf"]; get(g["url"], f"{OUT}/{a}/{a}.gltf")
    for rel, v in g["include"].items():
        p = os.path.normpath(f"{OUT}/{a}/{rel}"); assert p.startswith(os.path.normpath(f"{OUT}/{a}") + os.sep), rel
        get(v["url"], p)
print("ok")
