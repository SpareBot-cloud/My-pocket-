# The summit station of the mountain rack-railway Short (shots J, K): a stone gate-house over the line with its 1889 date stone, stepped platforms, railing,
# flagpole and buffer stop. WORLD frame of pilatusworld.py (x uphill on the map, y toward the valley, z up).
import math, random
import bpy, bmesh
import numpy as np
from mathutils import Matrix, Vector
import jetscene as JS, pilatus as P, pilatusworld as PW
from jet import V, mat, box, tube, revolve, lin, finish
zt = PW.zt
GX, GD = 18.0, 4.6                       # gate-house: uphill face, depth
HW, SPR = 1.90, 3.75                     # arch: half width, springing height above the rail at the uphill face
Y0, Y1 = -7.0, 3.5; EAVE = 8.3           # gate-house from the rock to the valley side
PX0, PX1 = 18.3, 45.0; PY = (1.42, 3.45); TR = 0.60   # platform: stepped treads
END = 43.0                               # buffer stop

def ashlar(name="ashlar", tint="#d6cfc0", s=1.9): return JS.tex_mat(name, "medieval_blocks_02", s, box_map=True, tint=tint, normal=1.3, sat=0.5)
def dressed(): return JS.tex_mat("dressed", "concrete_wall_007", 1.3, box_map=True, tint="#e6dfd0", normal=1.2)

def gatehouse():
    z0 = zt(GX); W, D = PW.stone_wall(), dressed(); dk = mat("slate", "#3a3f46", 0.6, 0.0, grime=0.5); arc = lambda r, n=24: [(r * math.cos(math.pi * k / n), SPR + r * math.sin(math.pi * k / n)) for k in range(n + 1)]
    F = P.frame3((GX - GD / 2, 0, z0), (0, 1, 0), (0, 0, 1), (1, 0, 0))
    P.panel("gh", [(Y0, -7), (-HW, -7)] + [(-HW, SPR)] + arc(HW)[::-1][1:-1] + [(HW, SPR), (HW, -7), (Y1, -7), (Y1, EAVE), (Y0, EAVE)], [], W, GD, F)
    # dressed arch stones, keystone and date stone, on both faces; a string course under the windows
    for x, sx in ((GX, 1), (GX - GD, -1)):
        dz = 0; Q = P.frame3((x + sx * 0.03, 0, z0 + dz), (0, 1, 0), (0, 0, 1), (1, 0, 0)); n = 13
        for k in range(n):
            a0, a1 = math.pi * k / n + 0.006, math.pi * (k + 1) / n - 0.006; r1 = HW + (0.46 if k % 2 else 0.38)
            if k == n // 2: continue
            pts = [((HW - .01) * math.cos(a), SPR + (HW - .01) * math.sin(a)) for a in np.linspace(a0, a1, 5)] + [(r1 * math.cos(a), SPR + r1 * math.sin(a)) for a in np.linspace(a1, a0, 5)]; P.panel("vou", pts, [], D, 0.16, Q, bevel=0.014)
        P.panel("key", [(-.21, SPR + HW - .03), (.21, SPR + HW - .03), (.29, SPR + HW + .58), (-.29, SPR + HW + .58)], [], D, 0.26, Q, bevel=0.016)
        for sy in (-1, 1):
            z = -1.2 if sx > 0 else -3.4; i = 0
            while z < SPR - .05: h = 0.42; w = 0.50 if i % 2 else 0.34; P.panel("quo", [(sy * (HW - .01), z + .006), (sy * (HW + w), z + .006), (sy * (HW + w), min(z + h, SPR) - .006), (sy * (HW - .01), min(z + h, SPR) - .006)][::sy], [], D, 0.16, Q, bevel=0.012); z += h; i += 1
        P.panel("string", [(Y0, 6.86), (Y1 + .06, 6.86), (Y1 + .06, 7.02), (Y0, 7.02)], [], D, 0.18, Q, bevel=0.016)
    Q = P.frame3((GX + 0.035, 0, z0), (0, 1, 0), (0, 0, 1), (1, 0, 0)); st = P.panel("date", P.fillet([(-1.02, 6.30), (1.02, 6.30), (1.02, 7.36), (-1.02, 7.36)], .05), [], D, 0.24, Q, bevel=0.03); P.panel("date2", P.fillet([(-.90, 6.41), (.90, 6.41), (.90, 7.25), (-.90, 7.25)], .03), [P.fillet([(-.85, 6.46), (.85, 6.46), (.85, 7.20), (-.85, 7.20)], .02)], D, 0.05, Q @ Matrix.Translation((0, 0, .125)), bevel=0.008)
    P.text("yr", "1889", 0.66, mat("cutletters", "#2b2622", 0.7, 0.0, grime=0.3), Q @ Matrix.Translation((0, 6.83, 0.124)), depth=0.006)
    # two small windows with shutters either side of the stone
    gl, fr, sh = P.window_glass("ghglass", "#1a2730", 0.25), mat("winwhite", "#e9e6dc", 0.5, 0.0, grime=0.3), mat("shutter", "#a3241c", 0.5, 0.0, grime=0.35)
    for y in (-3.6, 2.35):
        c = V((GX + .02, y, z0 + 5.1)); box("wg", c, (.05, .72, 1.05), gl); [box("wf", c + V((.03, a, b)), (.07, sa, sb), fr, bevel=.006) for a, b, sa, sb in ((-.38, 0, .07, 1.16), (.38, 0, .07, 1.16), (0, .55, .83, .07), (0, -.55, .83, .07), (0, 0, .04, 1.05), (0, .12, .72, .035))]; box("wsill", c + V((.08, 0, -.64)), (.24, 1.0, .10), D, bevel=.012)
        for s in (-1, 1): box("wsh", c + V((.05, s * .66, 0)), (.045, .44, 1.14), sh, bevel=.006); [box("wsl", c + V((.078, s * .66, -.44 + .11 * k)), (.02, .36, .05), sh, rot=(0, .5, 0)) for k in range(9)]
    # slate roof, ridge across the line, with eaves boards
    xm, r = GX - GD / 2, GD / 2 + .55; zr = z0 + EAVE + 1.75
    for s in (-1, 1):
        a = V((xm, 0, zr)); b = V((xm + s * r, 0, z0 + EAVE - .12)); L = (b - a).length; ang = math.atan2(a.z - b.z, r); box("roof", ((a.x + b.x) / 2, (Y0 + Y1) / 2, (a.z + b.z) / 2), (L, Y1 - Y0 + .9, .10), dk, rot=(0, s * ang, 0), bevel=.01)
        for k in range(int(L / .26)): q = a.lerp(b, (k + .7) * .26 / L); box("sl", (q.x, (Y0 + Y1) / 2, q.z + .058 / math.cos(ang) + .004), (.265, Y1 - Y0 + .92, .018), dk, rot=(0, s * (ang - .05), 0), bevel=.003)
        box("eave", (b.x, (Y0 + Y1) / 2, b.z - .02), (.05, Y1 - Y0 + .92, .20), mat("eaveb", "#5b4433", 0.7, 0, grime=.4), bevel=.008)
    for y in (Y0, Y1 - .02): P.panel("gable", [(-GD / 2, EAVE - .01), (GD / 2, EAVE - .01), (0, EAVE + 1.62)], [], W, .3, P.frame3((xm, y - .13, z0), (1, 0, 0), (0, 0, 1), (0, -1, 0)))
    revolve("ridge", [(Y0 - .46, .0005), (Y0 - .46, .09), (Y1 + .46, .09), (Y1 + .46, .0005)], dk, n=14, axis="y", c=(xm, 0, zr + .05))

def platform():
    D, W = JS.tex_mat("ptread", "concrete_wall_007", 1.7, box_map=True, tint="#c3bdb0", normal=1.2), PW.stone_wall(); edge = mat("pedge", "#d9d4c6", 0.7, 0.0, grime=.45); ST = mat("prail", "#5a6066", 0.4, 0.7, grime=.3); y0, y1 = PY; ym, w = (y0 + y1) / 2, y1 - y0; x = PX0
    P.panel("pbody", [(PX0, zt(PX0) - 6.5), (PX1, zt(PX1) - 6.5), (PX1, zt(PX1) - .20), (PX0, zt(PX0) - .20)], [], W, w - .06, P.frame3((0, ym, 0), (1, 0, 0), (0, 0, 1), (0, -1, 0)))
    while x < PX1 - .1: box("tr", (x + TR / 2, ym, tread(x) - .30), (TR - .004, w, .60), D, bevel=.010); box("te", (x + TR - .03, ym, tread(x) + .003), (.05, w - .1, .006), edge); x += TR
    x = PX0 + .3; pv = None
    while x < PX1:
        b = V((x, y1 - .07, tread(x))); tube("rp", b, b + V((0, 0, 1.08)), .021, ST, n=12); revolve("rf", [(0, .0005), (0, .05), (.012, .05), (.02, .022)], ST, n=16, axis="z", c=b)
        if pv is not None: [tube("rr", pv + V((0, 0, h)), b + V((0, 0, h)), r, ST, n=10) for h, r in ((1.08, .024), (.72, .012), (.40, .012))]
        pv = b; x += TR * 3
    c = P.SLOPE; W_ = PW.T; RD = mat("bufred", "#b5231b", 0.4, 0, coat=.3, grime=.3); s = END / math.cos(c)                    # buffer stop
    for sy in (-1, 1): a = W_((s, sy * P.RAIL_Y, 0)); b = W_((s, sy * P.RAIL_Y, .95)); q = W_((s + .9, sy * P.RAIL_Y, 0)); tube("bs", a, b, .05, ST, n=12); tube("bs2", q, b, .04, ST, n=12)
    o = box("bb", (0, 0, 0), (.14, 1.9, .30), RD, bevel=.02); o.matrix_world = PW.M_TRACK @ Matrix.Translation((s - .08, 0, .82))
def tread(x): k = math.floor((x - PX0) / TR + 1e-6); return zt(PX0 + (k + .5) * TR) + .30

def flag(x=20.2, y=3.05, h=7.4):
    """Swiss flag on a white pole at the platform edge; returns the cloth (posed by flag_pose)"""
    b = V((x, y, tread(x))); W = mat("pole", "#eceae4", 0.35, 0.0, coat=.4); tube("pole", b, b + V((0, 0, h)), .045, W, n=16, r2=.028); revolve("ball", [(-.06, .0005), (-.04, .045), (0, .06), (.04, .045), (.06, .0005)], P.GEARM(), n=20, axis="z", c=b + V((0, 0, h + .05)))
    m = bpy.data.materials.new("swiss"); m.use_nodes = True; nt, bs, out = P._nodes(m); uv = nt.nodes.new("ShaderNodeUVMap"); uv.uv_map = "UVMap"; sp = nt.nodes.new("ShaderNodeSeparateXYZ"); nt.links.new(uv.outputs[0], sp.inputs[0])
    def band(ax, w):
        a = nt.nodes.new("ShaderNodeMath"); a.operation = "SUBTRACT"; a.inputs[1].default_value = .5; nt.links.new(sp.outputs[ax], a.inputs[0]); q = nt.nodes.new("ShaderNodeMath"); q.operation = "ABSOLUTE"; nt.links.new(a.outputs[0], q.inputs[0]); l = nt.nodes.new("ShaderNodeMath"); l.operation = "LESS_THAN"; l.inputs[1].default_value = w; nt.links.new(q.outputs[0], l.inputs[0]); return l.outputs[0]
    def op(o, a, b_): n = nt.nodes.new("ShaderNodeMath"); n.operation = o; nt.links.new(a, n.inputs[0]); nt.links.new(b_, n.inputs[1]); return n.outputs[0]
    cr = op("MAXIMUM", op("MULTIPLY", band("X", 3 / 32), band("Y", 10 / 32)), op("MULTIPLY", band("X", 10 / 32), band("Y", 3 / 32))); nt.links.new(P._mix(nt, cr, lin("#d3151b"), lin("#f6f4ee")), bs.inputs["Base Color"]); bs.inputs["Roughness"].default_value = .75
    n = 28; S = 1.7; me = bpy.data.meshes.new("flag"); me.from_pydata([(0, 0, 0)] * (n * n), [], [(j * n + i, j * n + i + 1, j * n + n + i + 1, j * n + n + i) for j in range(n - 1) for i in range(n - 1)]); u = me.uv_layers.new(name="UVMap")
    for l in me.loops: k = l.vertex_index; u.data[l.index].uv = (k % n / (n - 1), k // n / (n - 1))
    me.materials.append(m); me.polygons.foreach_set("use_smooth", [True] * len(me.polygons)); o = PW.link(bpy.data.objects.new("flag", me)); o["n"] = n; o["S"] = S; o.location = b + V((0, 0, h - S - .1)); return o
def flag_pose(o, t, d=(0.55, 0.83)):
    n, S = o["n"], o["S"]; co = []
    for j in range(n):
        for i in range(n): u = i / (n - 1); a = .16 * u ** .7 * math.sin(u * 7.5 - t * 7.0 + j / n * .8); co += [d[0] * u * S * .96 - d[1] * a, d[1] * u * S * .96 + d[0] * a, j / (n - 1) * S - .10 * u * u]
    o.data.vertices.foreach_set("co", co); o.data.update()
