# Save the one dollar counterfeiter Short's props into one .blend (usage: python dolmodels.py out.blend). Metres, laid out along +x; needs tools/dol_fetch.py first.
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
import dolkit as K
K.setup()
import dolprops as D, dolbill as B, dolroom as R

def empty_of(v): return v[0] if isinstance(v, tuple) else v
items = [("HandPress", D.press), ("PushCart", lambda: D.pushcart()), ("PrintingPlate", D.plate), ("DollarNote", D.note), ("DollarBundle", lambda: D.bundle(3)), ("MagnifyingGlass", B.loupe), ("TeaCup", lambda: K.group(R.teacup, name="cup"))]
for i, (name, make) in enumerate(items):
    o = empty_of(make()); o.name = name; o.location = (i * 1.6, 0, 0); o.asset_mark()
bpy.ops.file.pack_all()
bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(sys.argv[-1]), compress=True)
print("saved", sys.argv[-1], len(items))
