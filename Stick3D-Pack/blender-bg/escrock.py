# The grey rimrock at the top of the gulch with its narrow crack (shot 12 of the escape fire Short).
import math, bpy, numpy as np
import dolkit as K, escworld as W
from escground import H
GAP = (-0.45, 90.0)                                                                                 # middle of the crack
def build(v="A"):
    h = lambda x, y: float(H(np.array(float(x)), np.array(float(y))))
    def put(n, x, y, size, rot, sink=0.5, flat=1.0): e = K.ph(n, (x, y, h(x, y) - sink), math.radians(rot), size=size); e.scale = (e.scale[0], e.scale[1], e.scale[2] * flat); return e
    L = [("namaqualand_boulder_04", -2.95, 90.0, 3.7, 15), ("boulder_01", 3.15, 90.1, 3.5, 96), ("namaqualand_boulder_03", -7.6, 89.6, 3.9, 100), ("namaqualand_boulder_04", -12.6, 89.2, 4.4, 200), ("boulder_01", -18, 89.5, 4.2, 80), ("namaqualand_boulder_03", -25, 89.5, 5.0, 80), ("namaqualand_boulder_04", 9.0, 88.9, 2.6, 130), ("boulder_01", 14.5, 88.4, 3.0, 10), ("namaqualand_boulder_04", -2.1, 87.2, 2.3, 250), ("namaqualand_boulder_04", 1.9, 87.0, 2.0, 60),
         ("namaqualand_boulder_04", -3.9, 93.3, .9, 40), ("namaqualand_boulder_03", 2.9, 93.4, .7, 110), ("boulder_01", 4.4, 94.0, .45, 20), ("boulder_01", -7.2, 93.9, .8, 130), ("namaqualand_boulder_04", 1.9, 84.4, .9, 80), ("boulder_01", -3.6, 84.2, .7, 10)]
    b = set(bpy.data.materials)
    for n, x, y, s, r in L: put(n, x, y, s, r, 0.16 * s)
    for m in bpy.data.materials:
        if m.use_nodes and any(k in m.name for k in ("rock", "cliff", "boulder")) and any(q.type == "BSDF_PRINCIPLED" for q in m.node_tree.nodes): W.greyrock(m, 0.28, 1.0)
