"""Save the Turbinia Short's reusable models into one .blend (packed textures, marked as assets): python boatmodels.py <out.blend>
Models: Turbinia (with its nine propellers), Victorian battleship, dreadnought (1906 style), grey patrol boat. +x bow, z = 0 waterline."""
import os, sys, bpy
import jetscene as JS
JS.PH = os.path.expanduser(os.environ.get("BOAT_PH", "~/.cache/boat_ph"))   # plank textures (tools/boat_fetch.py)
import boatturbinia as TU, boatships as SH

bpy.ops.wm.read_factory_settings(use_empty=True)
for i, (col, root) in enumerate([("Turbinia", TU.turbinia(with_props=True)), ("VictorianBattleship", SH.battleship()), ("Dreadnought1906", SH.dreadnought()), ("PatrolBoat", SH.patrol_boat())]):
    c = bpy.data.collections.new(col); bpy.context.scene.collection.children.link(c)
    for o in [root, *root.children_recursive]:
        for u in list(o.users_collection): u.objects.unlink(o)
        c.objects.link(o)
    root.location.y = i * 40.0   # side by side, not stacked
    c.asset_mark()
bpy.ops.file.pack_all()
bpy.ops.wm.save_as_mainfile(filepath=sys.argv[1], compress=True)
print("saved", sys.argv[1])
