# Download the Poly Haven (CC0) skies, textures and models used by blender-bg/kf*.py (kingfisher bullet-train Short).
# usage: python3 -I tools/king_fetch.py ~/.cache/king_ph
import json, os, sys, urllib.request
o = urllib.request.build_opener(); o.addheaders = [("User-Agent", "oa-render/1.0")]; urllib.request.install_opener(o)
OUT = os.path.expanduser(sys.argv[1])
def get(u, p):
    os.makedirs(os.path.dirname(p), exist_ok=True)
    if not os.path.exists(p): urllib.request.urlretrieve(u, p)
def files(a): return json.load(urllib.request.urlopen("https://api.polyhaven.com/files/" + a))
for a in "concrete_wall_007 concrete_wall_003 brushed_concrete concrete_floor_worn_001 grass_path_2 leafy_grass sparse_grass aerial_grass_rock brown_mud_02 rock_pitted_mossy cliff_side rocky_gravel gravel_floor grey_roof_tiles_02 clay_roof_tiles_03 white_stucco dark_planks brown_planks_03 japanese_stone_wall stone_pathway dry_riverbed_rock mossy_cobblestone metal_plate blue_metal_plate painted_metal_shutter terrazzo_tiles dirty_tiles bamboo_wall_02 forest_floor".split():
    try: d = files(a)
    except Exception as e: print("skip", a, e); continue
    for k in ("Diffuse", "nor_gl", "Rough"):
        if k in d: get(d[k]["2k"]["jpg"]["url"], f"{OUT}/{a}/{k}.jpg")
for a, r in (("kloofendal_48d_partly_cloudy_puresky", "2k"), ("belfast_sunset_puresky", "2k"), ("qwantani_noon_puresky", "2k"), ("aerodynamics_workshop", "2k"), ("kiara_1_dawn", "2k")):
    try: get(files(a)["hdri"][r]["hdr"]["url"], f"{OUT}/{a}.hdr")
    except Exception as e: print("skip", a, e)
for a in ("fir_tree_01", "pine_tree_01", "shrub_01", "shrub_02", "grass_medium_01", "grass_medium_02", "fern_02", "boulder_01", "rock_moss_set_01", "modular_electricity_poles", "tea_set_01", "wooden_lantern_01", "tree_stump_01", "dead_tree_trunk", "weed_plant_02", "periwinkle_plant"):
    try:
        g = files(a)["gltf"]["1k"]["gltf"]; get(g["url"], f"{OUT}/{a}/{a}.gltf")
        for rel, v in g["include"].items():
            p = os.path.normpath(f"{OUT}/{a}/{rel}"); assert p.startswith(os.path.normpath(f"{OUT}/{a}") + os.sep), rel
            get(v["url"], p)
    except Exception as e: print("skip model", a, e)
print("ok")
