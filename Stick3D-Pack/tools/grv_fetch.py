# Download the Poly Haven (CC0) skies, textures and models used by blender-bg/grv*.py (gravel railroad Short).
# usage: python3 -I tools/grv_fetch.py ~/.cache/tun_ph
import json, os, sys, urllib.request
from concurrent.futures import ThreadPoolExecutor
o = urllib.request.build_opener(); o.addheaders = [("User-Agent", "oa-render/1.0")]; urllib.request.install_opener(o)
OUT = os.path.expanduser(sys.argv[1])
def get(u, p):
    os.makedirs(os.path.dirname(p), exist_ok=True)
    if not os.path.exists(p): urllib.request.urlretrieve(u, p + ".part"); os.replace(p + ".part", p)
def files(a): return json.load(urllib.request.urlopen("https://api.polyhaven.com/files/" + a))
def tex(a):
    d = files(a)
    for k in ("Diffuse", "nor_gl", "Rough"): get(d[k]["2k"]["jpg"]["url"], f"{OUT}/{a}/{k}.jpg")
def model(a):
    g = files(a)["gltf"]["1k"]["gltf"]; get(g["url"], f"{OUT}/{a}/{a}.gltf")
    for rel, v in g["include"].items():
        p = os.path.normpath(f"{OUT}/{a}/{rel}"); assert p.startswith(os.path.normpath(f"{OUT}/{a}") + os.sep), rel
        get(v["url"], p)
def hdr(a): get(files(a)["hdri"]["2k"]["hdr"]["url"], f"{OUT}/{a}.hdr")
T = "grass_path_2 rocky_gravel concrete_wall_007 concrete_floor_02 concrete_slab_wall painted_concrete dark_planks weathered_planks brown_mud_leaves_01 brown_mud_03 mud_cracked_dry_03 forrest_ground_01 aerial_grass_rock rusty_metal_02 rusty_metal_05 asphalt_04 corrugated_iron_02 large_sandstone_blocks cliff_side rock_face_03 dark_rock cobblestone_floor_08".split()
H = "moonless_golf dikhololo_night satara_night_no_lamps kloppenheim_02_puresky overcast_soil_puresky kiara_1_dawn qwantani_dusk_2_puresky".split()
M = "shrub_01 shrub_02 fir_sapling fir_tree_01 pine_tree_01 boulder_01 stone_01 rock_07 grass_medium_01 traffic_cone_01 concrete_road_barrier barrel_01 modular_electricity_poles cement_bag modular_chainlink_fence".split()
with ThreadPoolExecutor(6) as ex:
    for r in [ex.submit(tex, a) for a in T] + [ex.submit(hdr, a) for a in H] + [ex.submit(model, a) for a in M]:
        try: r.result()
        except Exception as e: print("skip", e)
print("ok")
