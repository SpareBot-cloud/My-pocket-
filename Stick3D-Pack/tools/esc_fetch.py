# Poly Haven (CC0) assets of the escape fire Short.
# usage: python3 -I tools/esc_fetch.py ~/.cache/tun_ph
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
def hdr(a): get(files(a)["hdri"]["4k"]["hdr"]["url"], f"{OUT}/{a}.hdr")
T = "burned_ground_01 withered_grass dry_ground_rocks rocky_terrain_02 aerial_grass_rock rock_face_03 cliff_side gingham_check wood_table_001 brown_leather painted_plaster_wall wood_planks_dirt leather_red_02 rosewood_veneer1 wood_floor_deck".split()
H = "qwantani_late_afternoon_puresky qwantani_afternoon_puresky kloofendal_48d_partly_cloudy_puresky kloofendal_38d_partly_cloudy_puresky lonely_road_afternoon_puresky overcast_soil_puresky".split()
M = "grass_medium_01 grass_medium_02 grass_bermuda_01 pine_tree_01 fir_tree_01 pine_sapling_medium dead_tree_trunk dead_tree_trunk_02 dry_branches_medium_01 namaqualand_cliff_01 namaqualand_cliff_02 namaqualand_boulder_02 namaqualand_boulder_03 namaqualand_boulder_04 namaqualand_boulder_05 namaqualand_boulders_01 namaqualand_rocks_01 rock_face_01 rock_face_02 rock_07 rock_09 boulder_01 coast_land_rocks_02 coast_land_rocks_03 shrub_01 shrub_03 book_encyclopedia_set_01 desk_lamp_arm_01 vintage_radio_transceiver mantel_clock_01 wooden_table_02 dining_table painted_wooden_chair_01 wall_clock fishermans_hat seadogs_compass wooden_bookshelf_worn binder_notebook hanging_picture_frame_01".split()
if __name__ == "__main__":
    def run(fa):
        try: fa[0](fa[1]); return None
        except Exception as e: return f"{fa[1]}: {e}"
    with ThreadPoolExecutor(8) as p: bad = [r for r in p.map(run, [(tex, a) for a in T] + [(hdr, a) for a in H] + [(model, a) for a in M]) if r]
    print("FAILED", bad) if bad else print("ok")
