"""Water caustics on hull sides (and soft light through the ensigns): a faint moving net of sunlight bounced off the sea, added as emission to the hull materials."""
import bpy
HULLS = {"t_hull": (1.2, 0.10), "t_red": (0.9, 0.10), "shipgrey": (2.6, 0.09), "antifoul": (2.0, 0.07), "picket_hull": (1.2, 0.10), "i_ramp": (2.5, 0.08)}   # name prefix: (height above water m, strength)

def _net(m, zmax, strength):
    nt = m.node_tree; b = next((n for n in nt.nodes if n.type == "BSDF_PRINCIPLED"), None)
    if b is None or "caus_w" in nt.nodes: return
    new = nt.nodes.new
    def rng(src, f0, f1, t0, t1):
        n = new("ShaderNodeMapRange"); n.interpolation_type = "SMOOTHSTEP"
        for k, v in (("From Min", f0), ("From Max", f1), ("To Min", t0), ("To Max", t1)): n.inputs[k].default_value = v
        nt.links.new(src, n.inputs["Value"]); return n.outputs[0]
    def mth(op, a, c=None):
        n = new("ShaderNodeMath"); n.operation = op; nt.links.new(a, n.inputs[0])
        if isinstance(c, float): n.inputs[1].default_value = c
        elif c is not None: nt.links.new(c, n.inputs[1])
        return n.outputs[0]
    geo = new("ShaderNodeNewGeometry"); pos = new("ShaderNodeSeparateXYZ"); nt.links.new(geo.outputs["Position"], pos.inputs[0])
    nrm = new("ShaderNodeSeparateXYZ"); nt.links.new(geo.outputs["Normal"], nrm.inputs[0])
    w = new("ShaderNodeValue"); w.name = "caus_w"
    nz = new("ShaderNodeTexNoise"); nz.noise_dimensions = "4D"; nz.inputs["Scale"].default_value = 0.6; nt.links.new(geo.outputs["Position"], nz.inputs["Vector"]); nt.links.new(w.outputs[0], nz.inputs["W"])
    wp = new("ShaderNodeVectorMath"); wp.operation = "MULTIPLY_ADD"; nt.links.new(nz.outputs["Color"], wp.inputs[0]); wp.inputs[1].default_value = (1.4, 1.4, 1.4); nt.links.new(geo.outputs["Position"], wp.inputs[2])
    vo = new("ShaderNodeTexVoronoi"); vo.voronoi_dimensions = "4D"; vo.feature = "DISTANCE_TO_EDGE"; vo.inputs["Scale"].default_value = 1.6; nt.links.new(wp.outputs[0], vo.inputs["Vector"]); nt.links.new(w.outputs[0], vo.inputs["W"])
    line = rng(vo.outputs["Distance"], 0.0, 0.30, 1.0, 0.0)
    height = mth("MULTIPLY", rng(pos.outputs["Z"], 0.02, 0.3, 0.0, 1.0), rng(pos.outputs["Z"], zmax * 0.4, zmax, 1.0, 0.0))
    side = rng(mth("ABSOLUTE", nrm.outputs["Z"]), 0.5, 0.85, 1.0, 0.0)           # only surfaces facing the water, not decks
    e = mth("MULTIPLY", mth("MULTIPLY", mth("MULTIPLY", line, height), side), float(strength))
    b.inputs["Emission Color"].default_value = (0.62, 0.85, 1.0, 1); nt.links.new(e, b.inputs["Emission Strength"])

def apply():
    for m in list(bpy.data.materials):
        if not m.use_nodes: continue
        for p, (z, s) in HULLS.items():
            if m.name.startswith(p): _net(m, z, s)
        if "ensign" in m.name.lower():                       # cloth lit from behind: a little light passes through
            for n in m.node_tree.nodes:
                if n.type == "BSDF_PRINCIPLED": n.inputs["Subsurface Weight"].default_value = 0.4; n.inputs["Subsurface Scale"].default_value = 0.05

def set_time(t):
    for m in bpy.data.materials:
        n = m.node_tree.nodes.get("caus_w") if m.use_nodes else None
        if n: n.outputs[0].default_value = t * 0.55
