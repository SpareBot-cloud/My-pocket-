# Download the Poly Haven (CC0) skies, textures and models used by blender-bg/dol*.py (one dollar counterfeiter Short).
# usage: python3 -I tools/dol_fetch.py ~/.cache/tun_ph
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
T = "asphalt_02 bark_willow beige_wall_001 brick_wall_02 brown_brick_02 brown_leather brown_mud_dry brown_planks_05 brown_planks_07 concrete_floor_worn_001 concrete_pavers concrete_wall_008 corrugated_iron_02 dark_wood dark_wooden_planks gravelly_sand herringbone_parquet kitchen_wood marble_tiles oak_veneer_01 plastered_wall red_brick red_brick_03 rosewood_veneer1 rusty_metal_02 snow_02 white_plaster_02 white_sandstone_blocks_02 wood_floor_worn wood_planks_grey wood_table_worn worn_brick_wall yellow_plaster".split()
H = "kloofendal_43d_clear_puresky kloofendal_48d_partly_cloudy_puresky overcast_soil_puresky".split()
M = "CashRegister_01 GothicCabinet_01 binder_notebook book_encyclopedia_set_01 brass_pan_01 brass_pot_01 brass_vase_01 cardboard_box_01 ceramic_vase_01 croissant dead_tree_trunk drawer_cabinet dry_branches_medium_01 fire_hydrant food_apple_01 grass_medium_01 hanging_industrial_lamp jug_01 lemon magnifying_glass_01 mantel_clock_01 metal_trash_can modular_fire_escape office_notepads old_tyre painted_wooden_cabinet pot_enamel_01 small_oil_can_01 stationery_supplies street_lamp_01 street_lamp_02 sweet_potato tea_set_01 vintage_oil_lamp vintage_suitcase vintage_telephone_wall_clock wall_clock wicker_basket_01 wine_bottles_01 wooden_broom wooden_bucket_01 wooden_crate_01 wooden_crate_02 yellow_onion".split()
with ThreadPoolExecutor(6) as ex:
    for r in [ex.submit(tex, a) for a in T] + [ex.submit(hdr, a) for a in H] + [ex.submit(model, a) for a in M]:
        try: r.result()
        except Exception as e: print("skip", e)

# sign and bill fonts (SIL Open Font License) -> ~/.cache/dol/fonts and ~/.fonts (Remotion reads them from there)
for n in "AbrilFatface AlfaSlabOne Anton BebasNeue Limelight Lobster PatuaOne RozhaOne Rye SpecialElite YesevaOne".split():
    d = "apache" if n == "SpecialElite" else "ofl"
    for q in ("~/.cache/dol/fonts", "~/.fonts"):
        try: get(f"https://raw.githubusercontent.com/google/fonts/main/{d}/{n.lower()}/{n}-Regular.ttf", os.path.expanduser(f"{q}/{n}-Regular.ttf"))
        except Exception as e: print("skip font", n, e)
print("ok")
