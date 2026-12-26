# Frozen-lake cutaway ("X-ray slice") for the ice-road truck Short: translucent ice slab that bends under the truck, deep water with the
# glowing pressure wave, fracture web, ice shards, bubbles, force arrows. Everything is a function of VIDEO time (ice_state.py).
# usage: python icecut.py <outdir> <shot> <t0> [t1 ...]       shots: mech (dive then side), split (close, stakes), wide (pull-back)
#        env PCT (resolution %, default 100), SMP (samples), FPS (with t0 t1 STEP: python icecut.py out mech 9.08 16.68 step)
# Scene frame: truck front axle at x=0 (the world scrolls past), +x forward, camera on the -y side looking +y, cut face at y=-1.6.
import sys, os, math, json, random
import numpy as np
import bpy, bmesh
from mathutils import Vector, Matrix
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import jetscene as JS
JS.PH = os.path.expanduser(os.environ.get("ICE_PH", "~/.cache/ice_ph"))
import truck as TR, ice_state as S, icefx as FX, icehook as H
from jet import mat, lin, box, tube, loft, finish, V

HALF_Y = 1.6; ICE_H = S.ICE_H; EXAG = S.EXAG
X0, X1, NX = -20.0, 18.0, 400            # slab mesh window (scene x)
GX0, GX1, GZ0, GZ1, GW, GH = -14.0, 14.0, -12.0, 1.5, 1792, 864    # water-glow picture window
CACHE = os.path.expanduser("~/.cache/ice_gen"); os.makedirs(CACHE, exist_ok=True)

def hexl(h): return lin(h)[:3]

class Ctx: pass
C = Ctx()

# ---------------------------------------------------------------- world: HDRI light, dark "diagram void" for the camera
def world():
    """sunny sky behind the truck; camera rays below the horizon see deep water (the dive shot looks down past the slab)"""
    d = JS.world(H.SKY, strength=1.0, sun_az=-55.0); JS.sun_light(d, energy=2.0, angle=0.02, color=(1.0, 0.92, 0.8))
    nt = C.sc.world.node_tree; bg = next(n for n in nt.nodes if n.type == "BACKGROUND"); env = next(n for n in nt.nodes if n.type == "TEX_ENVIRONMENT")
    tc = nt.nodes.new("ShaderNodeTexCoord"); sep = nt.nodes.new("ShaderNodeSeparateXYZ"); nt.links.new(tc.outputs["Generated"], sep.inputs[0])
    lp = nt.nodes.new("ShaderNodeLightPath"); lt = nt.nodes.new("ShaderNodeMath"); lt.operation = "LESS_THAN"; lt.inputs[1].default_value = 0.0; nt.links.new(sep.outputs["Z"], lt.inputs[0])
    both = nt.nodes.new("ShaderNodeMath"); both.operation = "MULTIPLY"; nt.links.new(lt.outputs[0], both.inputs[0]); nt.links.new(lp.outputs["Is Camera Ray"], both.inputs[1])
    mx = nt.nodes.new("ShaderNodeMix"); mx.data_type = "RGBA"; nt.links.new(both.outputs[0], mx.inputs[0]); nt.links.new(env.outputs["Color"], mx.inputs[6]); mx.inputs[7].default_value = lin("#05304a"); nt.links.new(mx.outputs[2], bg.inputs["Color"])

# ---------------------------------------------------------------- materials
def _nodes(m): m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); return nt
def val(nt, v, name):
    n = nt.nodes.new("ShaderNodeValue"); n.outputs[0].default_value = v; n.label = name; n.name = name; return n
def scroll_coords(nt):
    """world position, scrolled by the truck's travel (so textures stream past a camera that follows the truck)"""
    g = nt.nodes.new("ShaderNodeNewGeometry"); mp = nt.nodes.new("ShaderNodeMapping"); mp.vector_type = "POINT"
    mp.name = "scroll"; C.scrolls.append(mp)
    nt.links.new(g.outputs["Position"], mp.inputs["Vector"]); return mp.outputs["Vector"], g
def reveal_wrap(nt, shader, pos_socket_geo, out):
    """X-ray scan reveal: above the (animated) scan height the surface is transparent; a bright cyan line marks the scan front"""
    sep = nt.nodes.new("ShaderNodeSeparateXYZ"); nt.links.new(pos_socket_geo.outputs["Position"], sep.inputs[0])
    rv = val(nt, 5.0, "reveal"); C.reveals.append(rv)
    cmp_ = nt.nodes.new("ShaderNodeMath"); cmp_.operation = "GREATER_THAN"; nt.links.new(sep.outputs["Z"], cmp_.inputs[0]); nt.links.new(rv.outputs[0], cmp_.inputs[1])
    sub = nt.nodes.new("ShaderNodeMath"); sub.operation = "SUBTRACT"; nt.links.new(sep.outputs["Z"], sub.inputs[0]); nt.links.new(rv.outputs[0], sub.inputs[1])
    ab = nt.nodes.new("ShaderNodeMath"); ab.operation = "ABSOLUTE"; nt.links.new(sub.outputs[0], ab.inputs[0])
    ed = nt.nodes.new("ShaderNodeMath"); ed.operation = "LESS_THAN"; nt.links.new(ab.outputs[0], ed.inputs[0]); ed.inputs[1].default_value = 0.07
    tr = nt.nodes.new("ShaderNodeBsdfTransparent"); em = nt.nodes.new("ShaderNodeEmission"); em.inputs["Color"].default_value = (0.2, 0.95, 1.0, 1); em.inputs["Strength"].default_value = 14.0
    m1 = nt.nodes.new("ShaderNodeMixShader"); nt.links.new(cmp_.outputs[0], m1.inputs[0]); nt.links.new(shader, m1.inputs[1]); nt.links.new(tr.outputs[0], m1.inputs[2])
    m2 = nt.nodes.new("ShaderNodeMixShader"); nt.links.new(ed.outputs[0], m2.inputs[0]); nt.links.new(m1.outputs[0], m2.inputs[1]); nt.links.new(em.outputs[0], m2.inputs[2])
    nt.links.new(m2.outputs[0], out.inputs["Surface"])

def img_node(nt, path, cs="Non-Color", ext="CLIP"):
    n = nt.nodes.new("ShaderNodeTexImage"); n.image = bpy.data.images.load(path, check_existing=True); n.image.colorspace_settings.name = cs; n.extension = ext; return n

def ice_face_mat():
    """cut face of the ice: milky columnar crystals, trapped bubbles, cool translucent glow, glowing fracture web (growth animated)"""
    m = bpy.data.materials.new("iceface"); nt = _nodes(m); out = nt.nodes.new("ShaderNodeOutputMaterial")
    pos, geo = scroll_coords(nt)
    # vertical crystal streaks + soft clouds
    sc_ = nt.nodes.new("ShaderNodeMapping"); sc_.inputs["Scale"].default_value = (9.0, 9.0, 1.1); nt.links.new(pos, sc_.inputs["Vector"])
    n1 = nt.nodes.new("ShaderNodeTexNoise"); n1.inputs["Scale"].default_value = 1.0; n1.inputs["Detail"].default_value = 8; n1.inputs["Roughness"].default_value = 0.62; nt.links.new(sc_.outputs[0], n1.inputs["Vector"])
    n2 = nt.nodes.new("ShaderNodeTexNoise"); n2.inputs["Scale"].default_value = 1.6; n2.inputs["Detail"].default_value = 5; nt.links.new(pos, n2.inputs["Vector"])
    ramp = nt.nodes.new("ShaderNodeValToRGB"); ramp.color_ramp.elements[0].position = 0.35; ramp.color_ramp.elements[0].color = lin("#7fc4e0"); ramp.color_ramp.elements[1].position = 0.75; ramp.color_ramp.elements[1].color = lin("#eaf8ff"); nt.links.new(n1.outputs["Fac"], ramp.inputs["Fac"])
    # bubbles
    vo = nt.nodes.new("ShaderNodeTexVoronoi"); vo.inputs["Scale"].default_value = 26.0; vo.feature = "F1"; nt.links.new(pos, vo.inputs["Vector"])
    bub = nt.nodes.new("ShaderNodeMath"); bub.operation = "LESS_THAN"; nt.links.new(vo.outputs["Distance"], bub.inputs[0]); bub.inputs[1].default_value = 0.075
    # depth gradient (v from the uv map: 0 bottom .. 1 top)
    uv = nt.nodes.new("ShaderNodeUVMap"); sp = nt.nodes.new("ShaderNodeSeparateXYZ"); nt.links.new(uv.outputs["UV"], sp.inputs[0])
    gr = nt.nodes.new("ShaderNodeValToRGB"); gr.color_ramp.elements[0].color = lin("#3f93bd"); gr.color_ramp.elements[1].color = lin("#f2fbff"); nt.links.new(sp.outputs["Y"], gr.inputs["Fac"])
    mixc = nt.nodes.new("ShaderNodeMix"); mixc.data_type = "RGBA"; mixc.blend_type = "MULTIPLY"; mixc.inputs[0].default_value = 1.0; nt.links.new(ramp.outputs[0], mixc.inputs[6]); nt.links.new(gr.outputs[0], mixc.inputs[7])
    mixb = nt.nodes.new("ShaderNodeMix"); mixb.data_type = "RGBA"; nt.links.new(bub.outputs[0], mixb.inputs[0]); nt.links.new(mixc.outputs[2], mixb.inputs[6]); mixb.inputs[7].default_value = (1, 1, 1, 1)
    bs = nt.nodes.new("ShaderNodeBsdfPrincipled"); nt.links.new(mixb.outputs[2], bs.inputs["Base Color"]); bs.inputs["Roughness"].default_value = 0.22; bs.inputs["Coat Weight"].default_value = 0.6; bs.inputs["Coat Roughness"].default_value = 0.05
    bs.inputs["Subsurface Weight"].default_value = 0.35; bs.inputs["Subsurface Radius"].default_value = (0.3, 0.7, 1.0)
    # cool inner glow (translucent look), stronger toward the bottom of the slab
    nt.links.new(mixc.outputs[2], bs.inputs["Emission Color"]); ge = nt.nodes.new("ShaderNodeMath"); ge.operation = "MULTIPLY"; nt.links.new(sp.outputs["Y"], ge.inputs[0]); ge.inputs[1].default_value = -1.1
    ga = nt.nodes.new("ShaderNodeMath"); ga.operation = "ADD"; nt.links.new(ge.outputs[0], ga.inputs[0]); ga.inputs[1].default_value = 1.35; nt.links.new(ga.outputs[0], bs.inputs["Emission Strength"])
    # fracture web: R mask, G birth time vs animated growth
    cr = img_node(nt, C.crack_face); nt.links.new(uv.outputs["UV"], cr.inputs["Vector"])
    sx = nt.nodes.new("ShaderNodeSeparateColor"); nt.links.new(cr.outputs["Color"], sx.inputs["Color"])
    gv = val(nt, 0.0, "growth"); C.growths.append(gv)
    st_ = nt.nodes.new("ShaderNodeMath"); st_.operation = "LESS_THAN"; nt.links.new(sx.outputs["Green"], st_.inputs[0]); nt.links.new(gv.outputs[0], st_.inputs[1])
    hd = nt.nodes.new("ShaderNodeMath"); hd.operation = "SUBTRACT"; nt.links.new(gv.outputs[0], hd.inputs[0]); nt.links.new(sx.outputs["Green"], hd.inputs[1])
    hd2 = nt.nodes.new("ShaderNodeMath"); hd2.operation = "LESS_THAN"; nt.links.new(hd.outputs[0], hd2.inputs[0]); hd2.inputs[1].default_value = 0.06
    cm = nt.nodes.new("ShaderNodeMath"); cm.operation = "MULTIPLY"; nt.links.new(sx.outputs["Red"], cm.inputs[0]); nt.links.new(st_.outputs[0], cm.inputs[1])
    ce = nt.nodes.new("ShaderNodeEmission"); ce.inputs["Color"].default_value = (1.0, 0.36, 0.07, 1); ce.inputs["Strength"].default_value = 3.2
    hot = nt.nodes.new("ShaderNodeEmission"); hot.inputs["Color"].default_value = (1.0, 0.85, 0.5, 1); hot.inputs["Strength"].default_value = 9.0
    hm = nt.nodes.new("ShaderNodeMath"); hm.operation = "MULTIPLY"; nt.links.new(cm.outputs[0], hm.inputs[0]); nt.links.new(hd2.outputs[0], hm.inputs[1])
    mc = nt.nodes.new("ShaderNodeMixShader"); nt.links.new(cm.outputs[0], mc.inputs[0]); nt.links.new(bs.outputs[0], mc.inputs[1]); nt.links.new(ce.outputs[0], mc.inputs[2])
    mh = nt.nodes.new("ShaderNodeMixShader"); nt.links.new(hm.outputs[0], mh.inputs[0]); nt.links.new(mc.outputs[0], mh.inputs[1]); nt.links.new(hot.outputs[0], mh.inputs[2])
    # cyan rim lines along the top and bottom edge (x-ray frame)
    rim = nt.nodes.new("ShaderNodeMath"); rim.operation = "GREATER_THAN"; nt.links.new(sp.outputs["Y"], rim.inputs[0]); rim.inputs[1].default_value = 0.987
    rim2 = nt.nodes.new("ShaderNodeMath"); rim2.operation = "LESS_THAN"; nt.links.new(sp.outputs["Y"], rim2.inputs[0]); rim2.inputs[1].default_value = 0.012
    ra = nt.nodes.new("ShaderNodeMath"); ra.operation = "ADD"; nt.links.new(rim.outputs[0], ra.inputs[0]); nt.links.new(rim2.outputs[0], ra.inputs[1])
    re = nt.nodes.new("ShaderNodeEmission"); re.inputs["Color"].default_value = (0.35, 0.95, 1.0, 1); re.inputs["Strength"].default_value = 7.0
    mr = nt.nodes.new("ShaderNodeMixShader"); nt.links.new(ra.outputs[0], mr.inputs[0]); nt.links.new(mh.outputs[0], mr.inputs[1]); nt.links.new(re.outputs[0], mr.inputs[2])
    reveal_wrap(nt, mr.outputs[0], geo, out); return m

def water_face_mat():
    """cut face of the water: near-black navy, animated ripples in the normal, the pressure wave glow picture as emission"""
    m = bpy.data.materials.new("waterface"); nt = _nodes(m); out = nt.nodes.new("ShaderNodeOutputMaterial")
    pos, geo = scroll_coords(nt)
    # animated normals: noise bumps whose W coordinate scrolls with physical time
    n = nt.nodes.new("ShaderNodeTexNoise"); n.noise_dimensions = "4D"; n.inputs["Scale"].default_value = 2.2; n.inputs["Detail"].default_value = 6; nt.links.new(pos, n.inputs["Vector"])
    C.noise_w.append(n.inputs["W"])
    bp = nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = 0.35; bp.inputs["Distance"].default_value = 0.05; nt.links.new(n.outputs["Fac"], bp.inputs["Height"])
    bs = nt.nodes.new("ShaderNodeBsdfPrincipled"); bs.inputs["Base Color"].default_value = lin("#031422"); bs.inputs["Roughness"].default_value = 0.18; bs.inputs["Coat Weight"].default_value = 0.5; nt.links.new(bp.outputs["Normal"], bs.inputs["Normal"])
    # glow picture: u,v from the plane's own coordinates
    g = nt.nodes.new("ShaderNodeNewGeometry"); ob = nt.nodes.new("ShaderNodeTexCoord"); sp = nt.nodes.new("ShaderNodeSeparateXYZ"); nt.links.new(ob.outputs["Object"], sp.inputs[0])
    ux = nt.nodes.new("ShaderNodeMath"); ux.operation = "MULTIPLY_ADD"; nt.links.new(sp.outputs["X"], ux.inputs[0]); ux.inputs[1].default_value = 1 / (GX1 - GX0); ux.inputs[2].default_value = -GX0 / (GX1 - GX0)
    vz = nt.nodes.new("ShaderNodeMath"); vz.operation = "MULTIPLY_ADD"; nt.links.new(sp.outputs["Z"], vz.inputs[0]); vz.inputs[1].default_value = 1 / (GZ1 - GZ0); vz.inputs[2].default_value = -GZ0 / (GZ1 - GZ0)
    cm = nt.nodes.new("ShaderNodeCombineXYZ"); nt.links.new(ux.outputs[0], cm.inputs["X"]); nt.links.new(vz.outputs[0], cm.inputs["Y"])
    im = nt.nodes.new("ShaderNodeTexImage"); im.image = C.glow_img; im.extension = "EXTEND"; nt.links.new(cm.outputs[0], im.inputs["Vector"])
    # daylight under the ice: bright blue just below the slab fading to the deep, with slanting light shafts
    dr = nt.nodes.new("ShaderNodeMapRange"); dr.inputs["From Min"].default_value = -10.0; dr.inputs["From Max"].default_value = -1.0; nt.links.new(sp.outputs["Z"], dr.inputs["Value"])
    day = nt.nodes.new("ShaderNodeValToRGB"); cr_ = day.color_ramp; cr_.elements[0].color = lin("#010d18"); cr_.elements[1].color = lin("#1c6f92"); cr_.elements.new(0.6).color = lin("#063049"); nt.links.new(dr.outputs[0], day.inputs["Fac"])
    sm_ = nt.nodes.new("ShaderNodeMapping"); sm_.inputs["Rotation"].default_value = (0, math.radians(24), 0); sm_.inputs["Scale"].default_value = (1.1, 1.0, 0.07); nt.links.new(pos, sm_.inputs["Vector"])
    sn_ = nt.nodes.new("ShaderNodeTexNoise"); sn_.inputs["Scale"].default_value = 0.8; sn_.inputs["Detail"].default_value = 3; nt.links.new(sm_.outputs[0], sn_.inputs["Vector"])
    sr = nt.nodes.new("ShaderNodeMapRange"); sr.inputs["From Min"].default_value = 0.48; sr.inputs["From Max"].default_value = 0.72; sr.inputs["To Min"].default_value = 0.8; sr.inputs["To Max"].default_value = 2.0; nt.links.new(sn_.outputs["Fac"], sr.inputs["Value"])
    sh = nt.nodes.new("ShaderNodeMix"); sh.data_type = "RGBA"; sh.blend_type = "MULTIPLY"; sh.inputs[0].default_value = 1.0; nt.links.new(day.outputs[0], sh.inputs[6]); nt.links.new(sr.outputs[0], sh.inputs[7])
    ad = nt.nodes.new("ShaderNodeMix"); ad.data_type = "RGBA"; ad.blend_type = "ADD"; ad.inputs[0].default_value = 1.0; nt.links.new(sh.outputs[2], ad.inputs[6]); nt.links.new(im.outputs["Color"], ad.inputs[7])
    nt.links.new(ad.outputs[2], bs.inputs["Emission Color"]); bs.inputs["Emission Strength"].default_value = 1.6
    reveal_wrap(nt, bs.outputs[0], geo, out); return m

def ice_top_mat():
    """top surface of the slab (seen from above in the dive): wet glossy ice, micro-cracks, snow dust, glowing web when it breaks"""
    m = bpy.data.materials.new("icetop"); nt = _nodes(m); out = nt.nodes.new("ShaderNodeOutputMaterial")
    pos, geo = scroll_coords(nt)
    n1 = nt.nodes.new("ShaderNodeTexNoise"); n1.inputs["Scale"].default_value = 0.35; n1.inputs["Detail"].default_value = 6; nt.links.new(pos, n1.inputs["Vector"])
    ramp = nt.nodes.new("ShaderNodeValToRGB"); ramp.color_ramp.elements[0].position = 0.4; ramp.color_ramp.elements[0].color = lin("#6fa3bf"); ramp.color_ramp.elements[1].position = 0.65; ramp.color_ramp.elements[1].color = lin("#dcecf4"); nt.links.new(n1.outputs["Fac"], ramp.inputs["Fac"])
    vo = nt.nodes.new("ShaderNodeTexVoronoi"); vo.feature = "DISTANCE_TO_EDGE"; vo.inputs["Scale"].default_value = 1.6; nt.links.new(pos, vo.inputs["Vector"])
    ln = nt.nodes.new("ShaderNodeMath"); ln.operation = "LESS_THAN"; nt.links.new(vo.outputs["Distance"], ln.inputs[0]); ln.inputs[1].default_value = 0.012
    dk = nt.nodes.new("ShaderNodeMix"); dk.data_type = "RGBA"; nt.links.new(ln.outputs[0], dk.inputs[0]); nt.links.new(ramp.outputs[0], dk.inputs[6]); dk.inputs[7].default_value = lin("#d8f2ff")
    bn = nt.nodes.new("ShaderNodeTexNoise"); bn.inputs["Scale"].default_value = 28; bn.inputs["Detail"].default_value = 8; nt.links.new(pos, bn.inputs["Vector"])
    bp = nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = 0.12; bp.inputs["Distance"].default_value = 0.01; nt.links.new(bn.outputs["Fac"], bp.inputs["Height"])
    bs = nt.nodes.new("ShaderNodeBsdfPrincipled"); nt.links.new(dk.outputs[2], bs.inputs["Base Color"]); bs.inputs["Roughness"].default_value = 0.14; bs.inputs["Coat Weight"].default_value = 0.8; bs.inputs["Coat Roughness"].default_value = 0.03; nt.links.new(bp.outputs["Normal"], bs.inputs["Normal"])
    bs.inputs["Subsurface Weight"].default_value = 0.25; bs.inputs["Subsurface Radius"].default_value = (0.3, 0.7, 1.0)
    # top web
    uv = nt.nodes.new("ShaderNodeUVMap"); cr = img_node(nt, C.crack_top); nt.links.new(uv.outputs["UV"], cr.inputs["Vector"])
    sx = nt.nodes.new("ShaderNodeSeparateColor"); nt.links.new(cr.outputs["Color"], sx.inputs["Color"])
    gv = val(nt, 0.0, "growth"); C.growths.append(gv)
    st_ = nt.nodes.new("ShaderNodeMath"); st_.operation = "LESS_THAN"; nt.links.new(sx.outputs["Green"], st_.inputs[0]); nt.links.new(gv.outputs[0], st_.inputs[1])
    cm = nt.nodes.new("ShaderNodeMath"); cm.operation = "MULTIPLY"; nt.links.new(sx.outputs["Red"], cm.inputs[0]); nt.links.new(st_.outputs[0], cm.inputs[1])
    ce = nt.nodes.new("ShaderNodeEmission"); ce.inputs["Color"].default_value = (1.0, 0.4, 0.08, 1); ce.inputs["Strength"].default_value = 3.5
    mc = nt.nodes.new("ShaderNodeMixShader"); nt.links.new(cm.outputs[0], mc.inputs[0]); nt.links.new(bs.outputs[0], mc.inputs[1]); nt.links.new(ce.outputs[0], mc.inputs[2])
    # cyan edge glow along the cut (y near -1.6)
    sep = nt.nodes.new("ShaderNodeSeparateXYZ"); nt.links.new(geo.outputs["Position"], sep.inputs[0]); ed = nt.nodes.new("ShaderNodeMath"); ed.operation = "LESS_THAN"; nt.links.new(sep.outputs["Y"], ed.inputs[0]); ed.inputs[1].default_value = -HALF_Y + 0.03
    re = nt.nodes.new("ShaderNodeEmission"); re.inputs["Color"].default_value = (0.35, 0.95, 1.0, 1); re.inputs["Strength"].default_value = 7.0
    mr = nt.nodes.new("ShaderNodeMixShader"); nt.links.new(ed.outputs[0], mr.inputs[0]); nt.links.new(mc.outputs[0], mr.inputs[1]); nt.links.new(re.outputs[0], mr.inputs[2])
    reveal_wrap(nt, mr.outputs[0], geo, out); return m

# ---------------------------------------------------------------- dynamic meshes
def mesh_obj(name, nv, faces, mats, uv=None):
    me = bpy.data.meshes.new(name); me.from_pydata([(0, 0, 0)] * nv, [], faces)
    for m in mats: me.materials.append(m)
    if uv is not None:
        l = me.uv_layers.new(name="UVMap")
        for f in me.polygons:
            for li in f.loop_indices: l.data[li].uv = uv[me.loops[li].vertex_index]
    for p in me.polygons: p.use_smooth = True
    o = bpy.data.objects.new(name, me); C.sc.collection.objects.link(o); return o

def setv(o, arr): o.data.vertices.foreach_set("co", np.asarray(arr, np.float32).reshape(-1)); o.data.update()

def build_slab():
    xs = np.linspace(X0, X1, NX); NY = 9; ys = np.linspace(-HALF_Y, HALF_Y, NY); C.xs_grid = xs; C.ys_grid = ys
    # top grid
    faces = [(j * NX + i, j * NX + i + 1, (j + 1) * NX + i + 1, (j + 1) * NX + i) for j in range(NY - 1) for i in range(NX - 1)]
    uvt = [(i / (NX - 1) * 1.0, j / (NY - 1)) for j in range(NY) for i in range(NX)]
    uvt = [((X - C.crack_x0) / 12.0 + 0.5, (j / (NY - 1))) for j in range(NY) for X in [xs[i] for i in range(NX)]] if False else uvt
    C.top = mesh_obj("top", NX * NY, faces, [ice_top_mat()], uv=[(0.0, 0.0)] * (NX * NY))
    # front face (y = -1.6): two verts per column, uv.y 0 bottom .. 1 top
    ff = [(2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1) for i in range(NX - 1)]
    C.front = mesh_obj("front", 2 * NX, ff, [ice_face_mat()], uv=[(0.0, 0.0)] * (2 * NX))
    # underside (visible from the water side)
    C.bottom = mesh_obj("bottom", NX * NY, faces, [mat("icebot", "#7fc0dc", 0.2, 0.0)])
    # water face grid: rows below the ice bottom
    NZ = 24; C.NZ = NZ
    wf = [(k * NX + i, k * NX + i + 1, (k + 1) * NX + i + 1, (k + 1) * NX + i) for k in range(NZ - 1) for i in range(NX - 1)]
    C.water = mesh_obj("water", NX * NZ, wf, [water_face_mat()])
    for o in (C.top, C.front, C.bottom, C.water): o.visible_shadow = True

def top_uv(xc_scene):
    """uv of the top web centred on the crack centre"""
    uv = []
    for j, y in enumerate(C.ys_grid):
        for x in C.xs_grid: uv.append(((x - xc_scene) / 9.0 + 0.5, y / 6.4 + 0.5))
    return uv

def deflect(x, y, st):
    A, gap = st["A"], st["gap"]
    D = (0.10 + 0.17 * A) * EXAG * (1 + st["bob"])
    bowl = -D * np.exp(-((x + 2.4) / 3.7) ** 2)
    xc = 1.22 + gap; sig = 2.1 + 0.8 * (1 - A)
    crest = 0.17 * A * EXAG * np.exp(-((x - xc) / sig) ** 2)
    trough = -0.06 * A * EXAG * np.exp(-((x - (xc - 4.5)) / 2.2) ** 2)
    f = 1 - 0.3 * (y / HALF_Y) ** 2
    return (bowl + crest + trough) * f

def update_slab(st):
    xs = C.xs_grid; ys = C.ys_grid; NY = len(ys)
    Z = np.array([deflect(xs, y, st) for y in ys])                        # [NY, NX]
    top = np.stack([np.broadcast_to(xs, (NY, len(xs))), np.broadcast_to(ys[:, None], (NY, len(xs))), Z], -1).reshape(-1, 3)
    setv(C.top, top); bot = top.copy(); bot[:, 2] -= ICE_H; setv(C.bottom, bot)
    z0 = Z[0]; fr = np.zeros((len(xs), 2, 3), np.float32); fr[:, 0] = np.stack([xs, np.full_like(xs, -HALF_Y), z0 - ICE_H], -1); fr[:, 1] = np.stack([xs, np.full_like(xs, -HALF_Y), z0], -1)
    setv(C.front, fr.reshape(-1, 3))
    # crack uv for the cut face: u spans 12 m around the crack centre, v 0..1 bottom..top
    xcr = st["crack_x"]
    uvf = []
    for x in xs: uvf += [((x - xcr) / 12.0 + 0.5, 0.0), ((x - xcr) / 12.0 + 0.5, 1.0)]
    l = C.front.data.uv_layers["UVMap"].data
    for f in C.front.data.polygons:
        for li in f.loop_indices: l[li].uv = uvf[C.front.data.loops[li].vertex_index]
    l2 = C.top.data.uv_layers["UVMap"].data; tu = top_uv(xcr)
    for f in C.top.data.polygons:
        for li in f.loop_indices: l2[li].uv = tu[C.top.data.loops[li].vertex_index]
    # water: rows from the ice bottom downward
    NZ = C.NZ; zb = z0 - ICE_H; depth = 12.5 * (np.arange(NZ) / (NZ - 1)) ** 1.8
    W = np.zeros((NZ, len(xs), 3), np.float32); W[:, :, 0] = xs[None, :]; W[:, :, 1] = -HALF_Y; W[:, :, 2] = zb[None, :] - depth[:, None]
    setv(C.water, W.reshape(-1, 3))

# ---------------------------------------------------------------- the truck on the ice, lights, arrows, shards, bubbles
def arrow(name, color, strength, r=0.12, L=1.0):
    m = bpy.data.materials.new(name + "m"); nt = _nodes(m); o = nt.nodes.new("ShaderNodeOutputMaterial"); e = nt.nodes.new("ShaderNodeEmission"); e.inputs["Color"].default_value = color; e.inputs["Strength"].default_value = strength; nt.links.new(e.outputs[0], o.inputs["Surface"])
    root = bpy.data.objects.new(name, None); C.sc.collection.objects.link(root)
    for ob in (tube("shaft", (0, 0, 0), (0, 0, 0.68 * L), r * 0.42, m, n=12), tube("head", (0, 0, 0.66 * L), (0, 0, L), r, m, n=14, r2=0.0)): ob.parent = root
    return root

def build_all():
    C.scrolls, C.reveals, C.growths, C.noise_w = [], [], [], []
    C.crack_face = FX.crack_web(os.path.join(CACHE, "crack_face.png")); C.crack_top = FX.crack_top(os.path.join(CACHE, "crack_top.png"))
    C.glow_img = bpy.data.images.new("glow", GW, GH, alpha=False); C.glow_img.colorspace_settings.name = "sRGB"
    world(); build_slab()
    T = TR.build("a"); C.T = T
    # the frozen lake behind the slice and a far treeline, then the wave lights
    JS.plane("farlake", 200, 100, mat("farice", "#a9cbe0", 0.25, 0.0, coat=0.8), loc=(-3, HALF_Y + 100, -0.01)).visible_shadow = False
    H.spruces("cuttrees", 340, (-90, 90), (50, 85), (7, 15), 4, "#3b5b5e")
    bpy.ops.object.light_add(type="AREA"); C.wave_light = bpy.context.object; C.wave_light.data.shape = "RECTANGLE"; C.wave_light.data.size = 5.0; C.wave_light.data.size_y = 1.2
    bpy.ops.object.light_add(type="AREA"); r = bpy.context.object; r.data.size = 10; r.data.energy = 1500; r.data.color = (0.3, 0.85, 1.0); r.location = (-3, 8, 5); r.rotation_euler = (math.radians(-110), 0, math.radians(8))   # cyan rim from behind (x-ray look)
    bpy.ops.object.light_add(type="POINT"); C.glow_up = bpy.context.object; C.glow_up.data.shadow_soft_size = 1.2; C.glow_up.data.use_shadow = False
    # arrows
    C.warrows = [arrow("w%d" % i, (1.0, 0.8, 0.45, 1), 4.2, 0.17, 1.4) for i in range(3)]
    C.farrows = [arrow("f%d" % i, (0.03, 0.7, 1.0, 1), 2.4, 0.13, 1.1) for i in range(7)]
    # shards + bubbles
    rng = random.Random(5); C.shards = []
    sm = mat("shard", "#bfe9fb", 0.15, 0.0, coat=0.8, emit="#6fd0ff", estr=0.6)
    for i in range(80):
        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1, radius=1.0); o = bpy.context.object; o.data.materials.append(sm)
        for v in o.data.vertices: v.co = Vector((v.co.x * rng.uniform(0.6, 1.4), v.co.y * rng.uniform(0.5, 1.2), v.co.z * rng.uniform(0.3, 0.9)))
        sz = rng.uniform(0.08, 0.34); o.scale = (sz, sz, sz)
        C.shards.append(dict(o=o, p0=(rng.uniform(-3.5, 2.5), rng.uniform(-1.4, 1.4)), v=(rng.uniform(-2.5, 4.5), rng.uniform(-1.8, 1.8), rng.uniform(4.0, 11.0)), w=(rng.uniform(-6, 6), rng.uniform(-6, 6), rng.uniform(-6, 6)), delay=rng.uniform(0, 0.06)))
        o.hide_render = True
    bm = mat("bubble", "#cfeeff", 0.05, 0.0, emit="#9fe6ff", estr=2.0); C.bubbles = []
    for i in range(170):
        bpy.ops.mesh.primitive_uv_sphere_add(segments=12, ring_count=8, radius=1.0); o = bpy.context.object; o.data.materials.append(bm)
        for p in o.data.polygons: p.use_smooth = True
        s_ = rng.uniform(0.018, 0.07); o.scale = (s_, s_, s_)
        C.bubbles.append(dict(o=o, x=rng.uniform(-16, 16), y=rng.uniform(-1.4, 1.4), z=rng.uniform(-9.5, -ICE_H), v=rng.uniform(0.15, 0.55), ph=rng.uniform(0, 6.28), burst=(i < 70)))

def state(t):
    A, gap = S.wave(t); ph = S.phys(t)
    bob = 0.30 * math.sin(2 * math.pi * 1.15 * t) * S.ss(10.6, 11.6, t) * (1 - S.ss(14.6, 15.8, t)) + 0.10 * math.sin(2 * math.pi * 1.9 * t) * S.ss(21, 22, t)
    xs = S.xt(t); cx_world = S.xt(S.W["explodes"]) - 0.8
    return dict(t=t, A=A, gap=gap, heat=S.heat(t), crack=S.crack(t), burst=S.burst(t), arrows=S.arrows(t), ph=ph, bob=bob, xs=xs, crack_x=cx_world - xs, mph=S.mph(t))

def pose_truck(st):
    T = C.T; w = lambda x: float(deflect(np.array([x]), 0.9 * 0.0, st)[0])
    wf = w(0.0); wr = 0.5 * (w(-5.0) + w(-6.3)); L = 5.65; slope = (wf - wr) / L
    T.root.location = (0, 0, wf + 0.0); T.root.rotation_euler = (0, -math.atan(slope), 0)
    for a in T.front + T.drive + T.trail:
        x = a.location.x; res = w(x) - (wf + slope * x); a.location.z = TR.R_TIRE + res
    TR.spin(T, st["xs"] / TR.R_TIRE)

def update(t):
    st = state(t); C.st = st
    update_slab(st); pose_truck(st)
    for rv in C.reveals: rv.outputs[0].default_value = st["reveal"] if "reveal" in st else 99.0
    for gv in C.growths: gv.outputs[0].default_value = st["crack"] * 1.02
    for mp in C.scrolls: mp.inputs["Location"].default_value = (st["xs"], 0, 0)
    for w_ in C.noise_w: w_.default_value = st["ph"] * 0.35
    # wave light under the ice at the crest, colour from the heat ramp
    col = FX.ramp(np.array([st["heat"]]))[0]; xc = 1.22 + st["gap"]
    C.wave_light.location = (xc, -1.2, -1.2); C.wave_light.rotation_euler = (math.radians(90), 0, 0)
    C.wave_light.data.color = tuple(float(c) for c in col); C.wave_light.data.energy = 30000 * st["A"] ** 1.3 + 1
    C.glow_up.location = (xc - 0.5, -1.0, 0.25); C.glow_up.data.color = tuple(float(c) for c in col); C.glow_up.data.energy = 1200 * st["A"] ** 1.5 + 1
    # force arrows: weight (white-hot, pointing down into the water), water pushed forward (cyan)
    a = st["arrows"]
    for i, x in enumerate((0.0, -5.0, -6.3)):
        zb = float(deflect(np.array([x]), 0.0, st)[0]) - ICE_H; o = C.warrows[i]; o.location = (x, -HALF_Y - 0.15, zb - 0.05); o.rotation_euler = (math.pi, 0, 0); o.scale = (1, 1, max(1e-3, a)); o.hide_render = a < 0.02
    for i, o in enumerate(C.farrows):
        xx = -2.2 + i * 1.15; zz = -ICE_H - 1.3 - 0.35 * math.sin(i * 0.9); o.location = (xx + 0.3 * math.sin(st["ph"] * 2 + i), -HALF_Y - 0.15, float(deflect(np.array([xx]), 0, st)[0]) - ICE_H - 1.3 - 0.32 * i * 0.2); o.rotation_euler = (0, math.radians(90 - 8 * i), 0); o.scale = (1, 1, max(1e-3, a * (0.55 + 0.1 * i))); o.hide_render = a < 0.02
    # shards
    tb = st["burst"]
    for s in C.shards:
        o = s["o"]; tt = tb - s["delay"]
        if tb <= 0 or tt <= 0: o.hide_render = True; continue
        o.hide_render = False; x0, y0 = s["p0"]; vx, vy, vz = s["v"]; z0 = float(deflect(np.array([x0]), y0, st)[0])
        o.location = (x0 + vx * tt, y0 + vy * tt, z0 + vz * tt - 4.9 * tt * tt); o.rotation_euler = (s["w"][0] * tt, s["w"][1] * tt, s["w"][2] * tt)
    # bubbles rise slowly; the first group is blown out at the burst
    for b in C.bubbles:
        o = b["o"]; ph = st["ph"]; x = ((b["x"] - st["xs"] + 16) % 32) - 16 + 0.15 * math.sin(ph * 1.1 + b["ph"]); h = 9.0 - ICE_H
        zz = -ICE_H - h + ((b["z"] + h + ICE_H + b["v"] * ph) % h)
        if b["burst"] and tb > 0: zz = float(deflect(np.array([x]), b["y"], st)[0]) - ICE_H + 0.3 + tb * (2.5 + b["v"] * 4); x += 0.5 * math.sin(b["ph"]) * tb * 3
        o.location = (x, b["y"], zz)

def cam(shot, t):
    """returns (loc, target, lens, fstop, focus) for the shot at video time t"""
    if shot == "mech":
        k = S.ss(S.W["dive"], 12.4, t); k2 = S.ss(12.4, 16.68, t)
        cx = -2.7 + 1.0 * k2   # whole truck (about 9 m) + the wave ahead of it stay in the 9:16 frame
        loc = (cx, -26 + 5.6 * k + 1.0 * k2, 10.5 * (1 - k) - 0.6 * k - 0.4 * k2)
        tgt = (cx, 0.0, 3.0 * (1 - k) - 0.8 * k)
        return loc, tgt, 46, 5.6, abs(loc[1])
    if shot == "split":
        p = S.ss(S.W["fast"], S.W["cut"], t); sh = 0.0
        loc = (-3.15 + 0.25 * p, -12.6 + 1.5 * p, -1.35 + 0.1 * p); tgt = (-3.15 + 0.25 * p, 0.0, -1.35 + 0.1 * p)   # whole truck in frame for the whole shot
        return loc, tgt, 40, 5.6, abs(loc[1])
    if shot == "wide":
        p = S.ss(S.W["wideback"], S.W["loop"], t)
        loc = (-1.4 - 1.6 * p, -13.0 - 3.6 * p, -1.0 - 0.4 * p); tgt = (-1.4 - 1.6 * p, 0.0, -1.0 - 0.4 * p)
        return loc, tgt, 38, 5.6, abs(loc[1])
    raise SystemExit("unknown shot " + shot)

def set_camera(shot, t):
    loc, tgt, lens, fs, foc = cam(shot, t); c = C.cam
    c.location = Vector(loc); c.rotation_euler = (Vector(tgt) - c.location).to_track_quat("-Z", "Y").to_euler(); c.data.lens = lens
    c.data.dof.use_dof = True; c.data.dof.aperture_fstop = fs; c.data.dof.focus_distance = foc
    json.dump({"M": [list(r) for r in c.matrix_world.inverted()], "f": lens / 36 * 720, "w": 720, "h": 1280}, open(os.path.join(C.out, f"{shot}_{t:07.3f}.json"), "w"))

def main():
    out, shot = sys.argv[1], sys.argv[2]; args = sys.argv[3:]; os.makedirs(out, exist_ok=True); C.out = out
    pct = int(os.environ.get("PCT", "100")); smp = int(os.environ.get("SMP", "24"))
    C.sc = JS.setup(pct, smp); sc = C.sc; sc.cycles.use_adaptive_sampling = True
    sc.render.use_motion_blur = False
    build_all(); C.cam = JS.camera((0, -12, 0), (0, 0, 0), lens=40, fstop=5.6)
    if args and args[-1] == "step":
        t0, t1 = float(args[0]), float(args[1]); fps = float(os.environ.get("FPS", "15")); ts = [t0 + i / fps for i in range(int((t1 - t0) * fps) + 1)]
    else: ts = [float(a) for a in args]
    for t in ts:
        f = os.path.join(out, f"{shot}_{t:07.3f}.jpg")
        if os.path.exists(f) and not os.environ.get("REDO"): continue
        st = state(t); st["reveal"] = 99.0
        if shot == "mech": st["reveal"] = 1.3 - 12.0 * S.ss(S.W["dive"] + 0.2, 11.4, t) + 99.0 * (t > 11.4)
        C.st = st; update(t)
        for rv in C.reveals: rv.outputs[0].default_value = st["reveal"]
        # water glow picture for this time
        wfn = lambda x: deflect(np.asarray(x, np.float64), 0.0, st)
        gi = FX.water_glow(GX0, GX1, GZ0, GZ1, GW, GH, wfn, ICE_H, st["A"], 1.22 + st["gap"], st["heat"], st["ph"], weight=min(1.0, st["arrows"] * 1.3))
        C.glow_img.pixels.foreach_set(np.concatenate([gi[::-1] / 255.0, np.ones((GH, GW, 1))], -1).astype(np.float32).reshape(-1)); C.glow_img.update()
        set_camera(shot, t); sc.render.filepath = f; bpy.ops.render.render(write_still=True); print("DONE", f, flush=True)

main()
