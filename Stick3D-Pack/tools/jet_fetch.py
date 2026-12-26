# Download the Poly Haven (CC0) skies and floor textures used by blender-bg/jetshots.py.
# usage: python3 -I tools/jet_fetch.py ~/.cache/jet_ph
import json, os, sys, urllib.request
o = urllib.request.build_opener(); o.addheaders = [("User-Agent", "oa-render/1.0")]; urllib.request.install_opener(o)
OUT = os.path.expanduser(sys.argv[1])
def get(u, p):
    os.makedirs(os.path.dirname(p), exist_ok=True)
    if not os.path.exists(p): urllib.request.urlretrieve(u, p)
def files(a): return json.load(urllib.request.urlopen("https://api.polyhaven.com/files/" + a))
for a in "hangar_concrete_floor clean_asphalt worn_asphalt metal_plate aerial_grass_rock wood_table_001".split():
    d = files(a)
    for k in ("Diffuse", "nor_gl", "Rough"): get(d[k]["2k"]["jpg"]["url"], f"{OUT}/{a}/{k}.jpg")
for a in "hangar_interior derelict_airfield_02 kloofendal_43d_clear_puresky syferfontein_6d_clear_puresky syferfontein_18d_clear_puresky".split():
    get(files(a)["hdri"]["4k"]["hdr"]["url"], f"{OUT}/{a}.hdr")
print("ok")
