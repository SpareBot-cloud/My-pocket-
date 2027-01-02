# Poly Haven (CC0) assets of the Plimsoll line Short.
# usage: python3 -I tools/pli_fetch.py ~/.cache/tun_ph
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
T = "cobblestone_floor_04 cobblestone_floor_08 medieval_blocks_02 medieval_blocks_05 large_sandstone_blocks_01 castle_brick_07 weathered_planks weathered_brown_planks black_painted_planks brown_planks_03 wood_floor_deck wood_planks_grey dark_paneled_wood dark_wood rosewood_veneer1 oak_wood_planks wood_floor_worn red_brick_03 brick_wall_09 factory_brick dark_brick_wall roof_slates_02 rusty_metal_02 metal_plate green_metal_rust fabric_leather_01 velour_velvet painted_plaster_wall plastered_wall decrepit_wallpaper concrete_floor_painted wooden_planks rough_wood brown_leather".split()
H = "kloofendal_overcast_puresky overcast_soil_puresky kloofendal_48d_partly_cloudy_puresky kloofendal_misty_morning_puresky wasteland_clouds_puresky kloppenheim_06_puresky kloppenheim_02_puresky table_mountain_1_puresky qwantani_mid_morning_puresky kloofendal_28d_misty_puresky".split()
M = "wooden_barrels_01 wine_barrel_01 Barrel_01 wooden_crate_01 wooden_crate_02 lifebuoy wooden_bucket_01 wooden_bucket_02 wooden_lantern_01 Lantern_01 wicker_basket_01 treasure_chest GothicCabinet_01 GothicCommode_01 Chandelier_02 Chandelier_03 lantern_chandelier_01 ArmChair_01 WoodenChair_01 book_encyclopedia_set_01 mantel_clock_01 vintage_grandfather_clock_01 vintage_oil_lamp brass_candleholders hanging_picture_frame_01 fancy_picture_frame_01 fancy_picture_frame_02 seadogs_compass wooden_bookshelf_worn dutch_ship_medium hand_truck wooden_stool_01 old_bed_frame wooden_bowl_01 ornate_medieval_mace street_lamp_01 cement_bag marble_bust_01 wine_bottles_01 brass_goblets modular_wooden_pier".split()
if __name__ == "__main__":
    def run(fa):
        try: fa[0](fa[1]); return None
        except Exception as e: return f"{fa[1]}: {e}"
    with ThreadPoolExecutor(8) as p: bad = [r for r in p.map(run, [(tex, a) for a in T] + [(hdr, a) for a in H] + [(model, a) for a in M]) if r]
    print("FAILED", bad) if bad else print("ok")
