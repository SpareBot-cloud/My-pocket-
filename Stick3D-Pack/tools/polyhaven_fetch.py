# Download the Poly Haven (CC0) textures, models and HDRIs used by engine/src/videos/TungstenPH.tsx.
# usage: python3 -I tools/polyhaven_fetch.py engine/public/ph
import json, os, sys, urllib.request
o=urllib.request.build_opener(); o.addheaders=[("User-Agent","oa-render/1.0")]; urllib.request.install_opener(o)
OUT = sys.argv[1]
TEX = "wood_floor_worn dark_wood marble_01 painted_plaster_wall brick_wall_001 concrete_floor cobblestone_floor_01 fine_grained_wood rusty_metal_02 wood_table_001 old_wooden_floor_01 dark_paneled_wood japanese_wooden_wall concrete_panels concrete_slab_wall concrete_pavers wood_floor_deck brushed_concrete_03 metal_plate laminate_floor_02 ceiling_interior terrazzo_tiles asphalt_01 square_tiles grey_tiles granite_wall large_sandstone_blocks_01 sandstone_blocks_05 weathered_planks wood_planks_dirt brown_planks_03 rusty_metal_04 corrugated_iron rust_coarse_01 seaworn_stone_tiles old_planks_02 black_painted_planks plywood rock_wall_08 worn_planks wood_table_worn raw_plank_wall".split()
MOD = "vintage_cabinet_01 CashRegister_01 hanging_industrial_lamp potted_plant_02 wall_clock magnifying_glass_01 bench_vice_01 metal_tool_chest steel_frame_shelves_01 street_lamp_01 metal_trash_can wooden_crate_01 cardboard_box_01 trashbag exterior_aircon_unit old_drill_press desk_lamp_arm_01 vintage_grandfather_clock_01 SchoolChair_01 SchoolDesk_01 clipboard potted_plant_01 medical_box standing_chalkboard_01 wooden_stool_01 outdoor_table_chair_set_01 round_wooden_table_01 planter_box_01 tea_set_01 metal_office_desk caged_hanging_light modern_ceiling_lamp_01 metal_jug office_notepads Megaphone_01 flood_lights ocean_buoy lifebuoy wooden_barrels_01 Barrel_01 barrel_03 wooden_crate_02 old_military_crate Lantern_01 wooden_bucket_01 spinning_wheel_01 wooden_broom ladder_sectioned_01 overhead_crane rusted_wheel_rim_01 wooden_stool_01 wooden_bookshelf_worn metal_toolbox portable_welding_cart wooden_hammer_01".split()
HDR = ["decor_shop", "cobblestone_street_night", "studio_kominka_02", "school_hall", "rooftop_day", "hotel_rooftop_balcony", "kloofendal_43d_clear_puresky", "approaching_storm", "unfinished_office", "small_harbour_morning", "small_harbour_sunset", "qwantani_sunrise_puresky", "qwantani_dawn_puresky", "qwantani_night_puresky", "kloofendal_overcast_puresky", "rogland_moonlit_night", "workshop"]
def get(u, p):
    os.makedirs(os.path.dirname(p), exist_ok=True)
    if not os.path.exists(p): urllib.request.urlretrieve(u, p)
def files(a): return json.load(urllib.request.urlopen("https://api.polyhaven.com/files/" + a))
for a in TEX:
    d = files(a)
    for k in ("Diffuse", "nor_gl", "Rough"): get(d[k]["1k"]["jpg"]["url"], f"{OUT}/tex/{a}/{k}.jpg")
for a in MOD:
    g = files(a)["gltf"]["1k"]["gltf"]; get(g["url"], f"{OUT}/mod/{a}/{a}.gltf")
    for rel, v in g["include"].items(): get(v["url"], f"{OUT}/mod/{a}/{rel}")
for a in HDR: get(files(a)["hdri"]["1k"]["hdr"]["url"], f"{OUT}/hdr/{a}.hdr")
print("ok")
