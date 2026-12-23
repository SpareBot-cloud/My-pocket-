# Download the Poly Haven (CC0) textures, models and HDRIs used by engine/src/videos/TungstenPH.tsx.
# usage: python3 -I tools/polyhaven_fetch.py engine/public/ph
import json, os, sys, urllib.request
o=urllib.request.build_opener(); o.addheaders=[("User-Agent","oa-render/1.0")]; urllib.request.install_opener(o)
OUT = sys.argv[1]
TEX = "wood_floor_worn dark_wood marble_01 painted_plaster_wall brick_wall_001 concrete_floor cobblestone_floor_01 fine_grained_wood rusty_metal_02 wood_table_001 old_wooden_floor_01 dark_paneled_wood japanese_wooden_wall concrete_panels concrete_slab_wall concrete_pavers wood_floor_deck brushed_concrete_03 metal_plate laminate_floor_02 ceiling_interior terrazzo_tiles asphalt_01 square_tiles grey_tiles".split()
MOD = "vintage_cabinet_01 CashRegister_01 hanging_industrial_lamp potted_plant_02 wall_clock magnifying_glass_01 bench_vice_01 metal_tool_chest steel_frame_shelves_01 street_lamp_01 metal_trash_can wooden_crate_01 cardboard_box_01 trashbag exterior_aircon_unit old_drill_press desk_lamp_arm_01 vintage_grandfather_clock_01 SchoolChair_01 SchoolDesk_01 clipboard potted_plant_01 medical_box standing_chalkboard_01 wooden_stool_01 outdoor_table_chair_set_01 round_wooden_table_01 planter_box_01 tea_set_01 metal_office_desk caged_hanging_light modern_ceiling_lamp_01 metal_jug office_notepads Megaphone_01 flood_lights".split()
HDR = ["decor_shop", "cobblestone_street_night", "studio_kominka_02", "school_hall", "rooftop_day", "hotel_rooftop_balcony", "kloofendal_43d_clear_puresky", "approaching_storm", "unfinished_office"]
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
