# Poly Haven (CC0) assets of the invisible airport Short, on top of tools/dol_fetch.py (fonts, props).
# usage: python3 -I tools/air_fetch.py ~/.cache/tun_ph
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
T = "hessian_230 marble_01 granite_tile dirty_carpet smooth_concrete_floor coast_sand_01 coast_sand_02 aerial_beach_01 aerial_grass_rock leafy_grass sparse_grass leather_white fabric_leather_02 concrete_pavement_02 large_sandstone_blocks_01 painted_plaster_wall concrete_block_wall wood_table_001 rosewood_veneer_02 concrete_floor_painted blue_metal_plate terrazzo_tiles concrete_tile_facade".split()
H = "qwantani_noon_puresky qwantani_mid_morning_puresky kloofendal_misty_morning_puresky sunflowers_puresky farm_field_puresky syferfontein_18d_clear_puresky table_mountain_2_puresky qwantani_puresky autumn_field_puresky".split()
M = "grass_medium_02 grass_bermuda_01 dandelion_01 celandine_01 flower_gazania tree_small_02 jacaranda_tree island_tree_01 island_tree_02 island_tree_03 shrub_01 shrub_02 shrub_03 shrub_04 metal_office_desk desk_lamp_arm_01 potted_plant_01 potted_plant_02 potted_plant_04 pachira_aquatica_01 Chandelier_01 Chandelier_03 modern_arm_chair_01 dining_chair_02 GreenChair_01 television_02 steel_frame_shelves_01 steel_frame_shelves_03 hand_truck industrial_storage_cart security_camera_01 rollershutter_door fancy_picture_frame_01 fancy_picture_frame_02 hanging_picture_frame_01 standing_picture_frame_01 coast_rocks_01 coast_land_rocks_01 mid_century_lounge_chair modern_wooden_cabinet wooden_bookshelf_worn decorative_book_set_01 planter_box_01 planter_box_02 exterior_aircon_unit alarm_clock_01 modern_ceiling_lamp_01 treasure_chest".split()
if __name__ == "__main__":
    def run(fa):
        try: fa[0](fa[1]); return None
        except Exception as e: return f"{fa[1]}: {e}"
    with ThreadPoolExecutor(8) as p: bad = [r for r in p.map(run, [(tex, a) for a in T] + [(hdr, a) for a in H] + [(model, a) for a in M]) if r]
    print("FAILED", bad) if bad else print("ok")
