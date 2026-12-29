# Download the Poly Haven (CC0) skies and textures used by blender-bg/pilatus*.py (mountain rack-railway Short).
# usage: python3 -I tools/pilatus_fetch.py ~/.cache/pil_ph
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
T = "rock_face_03 cliff_side rocky_gravel aerial_grass_rock sparse_grass rustic_stone_wall_02 old_stone_wall rusty_metal_02 rusty_metal_05 gray_rocks concrete_wall_007 marble_cliff_01 rock_face old_stone_wall_02 medieval_blocks_02 castle_wall_slates rock_boulder_dry dark_wood wood_table_worn old_wooden_floor_01 plastered_wall_04 weathered_planks".split()
H = "kloofendal_overcast_puresky alps_field kloofendal_48d_partly_cloudy_puresky table_mountain_2_puresky aerodynamics_workshop".split()
M = "grass_medium_01 grass_medium_02 rock_moss_set_01 rock_moss_set_02 boulder_01 fir_sapling_medium shrub_02 bench_vice_01 vintage_oil_lamp cross_pein_hammer book_encyclopedia_set_01 wooden_stool_01 wooden_bookshelf_worn small_oil_can_01 hand_plane_no4 mantel_clock_01 wooden_crate_01 vintage_hand_drill magnifying_glass_01".split()
with ThreadPoolExecutor(6) as ex:
    for r in [ex.submit(tex, a) for a in T] + [ex.submit(hdr, a) for a in H] + [ex.submit(model, a) for a in M]:
        try: r.result()
        except Exception as e: print("skip", e)
print("ok")
