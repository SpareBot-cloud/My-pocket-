# Poly Haven (CC0) extras for the blastpipe Short, on top of tools/grv_fetch.py: broadleaf trees, tools, garden hose, leaf litter, skies.
# usage: python3 -I tools/bls_fetch.py ~/.cache/tun_ph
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
T = "leaves_forest_ground forest_leaves_02 aerial_grass_rock rock_boulder_dry red_brick_03 wood_planks coal_stone burned_ground_01 metal_plate rusty_metal_grid".split()
H = "kloofendal_48d_partly_cloudy_puresky kloofendal_misty_morning_puresky autumn_field_puresky evening_road_01_puresky kloofendal_43d_clear_puresky overcast_soil_puresky".split()
M = "fern_02 tree_small_02 island_tree_01 island_tree_02 island_tree_03 jacaranda_tree combination_wrench pipe_wrench garden_hose_wall_mounted_01 wooden_picnic_table shrub_03 shrub_04 grass_medium_02 metal_toolbox mountainside".split()
def go(f, a):
    try: f(a)
    except Exception as e: print("skip", a, e)
with ThreadPoolExecutor(8) as ex:
    for r in [ex.submit(go, tex, a) for a in T] + [ex.submit(go, hdr, a) for a in H] + [ex.submit(go, model, a) for a in M]: r.result()
print("ok")
