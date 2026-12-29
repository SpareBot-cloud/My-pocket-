# Download the Poly Haven (CC0) skies and textures used by blender-bg/boat*.py (Turbinia Short).
# usage: python3 -I tools/boat_fetch.py ~/.cache/boat_ph
import json, os, sys, urllib.request
o = urllib.request.build_opener(); o.addheaders = [("User-Agent", "oa-render/1.0")]; urllib.request.install_opener(o)
OUT = os.path.expanduser(sys.argv[1])
def get(u, p):
    os.makedirs(os.path.dirname(p), exist_ok=True)
    if not os.path.exists(p): urllib.request.urlretrieve(u, p)
def files(a): return json.load(urllib.request.urlopen("https://api.polyhaven.com/files/" + a))
for a in "metal_plate metal_plate_02 green_metal_rust wood_floor_deck concrete_floor_worn_001 rust_coarse_01 dark_wood weathered_planks wood_planks_grey brushed_concrete".split():
    d = files(a)
    for k in ("Diffuse", "nor_gl", "Rough"):
        if k in d: get(d[k]["2k"]["jpg"]["url"], f"{OUT}/{a}/{k}.jpg")
for a, r in (("kloofendal_48d_partly_cloudy_puresky", "2k"), ("qwantani_noon_puresky", "2k"), ("belfast_sunset_puresky", "2k")):
    try: get(files(a)["hdri"][r]["hdr"]["url"], f"{OUT}/{a}.hdr")
    except Exception as e: print("skip", a, e)
print("ok")
