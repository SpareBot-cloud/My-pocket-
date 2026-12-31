# Save the gravel Short's models into one .blend (usage: python grvmodels.py out.blend). Metres, +x forward, rail top z = 0, parts laid out along -y.
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
bpy.ops.wm.read_factory_settings(use_empty=True)
import grvtrain as GT, grvprops as PR
g = GT.train("green", 1, "g", False, False, 0.0); GT.train_at(g, 0.0, 0.0)
r = GT.train("silver", 1, "r", False, False, 0.0); GT.train_at(r, 0.0, -9.0)   # the rival express (now painted red)
rigs = [("MixerTruck", PR.mixer_truck(), -18.0), ("Tamper", PR.tamper(), -27.0), ("Wheelbarrow", PR.wheelbarrow(n_stones=0), -34.0)]
for nm, rg, y in rigs:
    o = rg.o if hasattr(rg, "o") else rg
    o.name = nm; o.location = (0.0, y, 0.0)
bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(sys.argv[-1]))
print("saved", sys.argv[-1])
