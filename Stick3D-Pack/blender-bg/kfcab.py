# The driver's cab (shots K1 K2 K3 come out of one sequence "K"): the camera rides the viaduct east of the tunnel at 80 m/s, the dash is built in the camera's own frame.
# The dials and the driver's gloved hand are drawn on top by King.tsx (dash position is fixed in the frame).
import sys, os, math
import numpy as np
import bpy
from mathutils import Vector, Matrix
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import jetscene as JS, jet as J
from jet import mat, lin, V
import kfworld as W, kfscene as S
from kfworld import X_OUT, TRACK_Y

PCT = int(os.environ.get("PCT", "75")); SMP = int(os.environ.get("SMP", "12"))
class Ctx: pass
C = Ctx()
SPEED = 80.0; X0 = 175.0                       # camera x at sequence time 0

def cab_x(t): return X0 + SPEED * t

def dash(rig):
    """boxes in the rig's own frame: +x forward, +y left, +z up; the eye is at the origin"""
    plastic = mat("cabplastic", "#262b33", 0.5); panel = mat("cabpanel", "#2f3640", 0.42); trim = mat("cabtrim", "#8b9099", 0.35, 0.8); rubber = mat("cabrubber", "#17181b", 0.7)
    lever = mat("cablever", "#b9bdc4", 0.3, 0.9); knob = mat("cabknob", "#c43b2e", 0.35); scr = mat("cabscreen", "#0b1a14", 0.3, emit="#4dffb0", estr=1.2); amber = mat("cabamber", "#201006", 0.3, emit="#ffb43a", estr=2.5)
    def B(name, c, s, m, rot=(0, 0, 0), bevel=0.0):
        o = W.box(name, c, s, m, rot, bevel); o.parent = rig; o.matrix_parent_inverse = Matrix.Identity(4); return o
    B("cab_console", (1.55, 0.0, -1.5), (1.1, 2.5, 1.8), plastic, bevel=0.03)                              # main desk
    B("cab_hood", (1.78, 0.0, -0.30), (0.5, 2.1, 0.5), panel, rot=(0, 0.0, 0), bevel=0.04)                  # instrument hood
    B("cab_face", (1.52, 0.0, -0.26), (0.06, 1.7, 0.42), panel, rot=(0, math.radians(-18), 0), bevel=0.02)  # sloped face the dials sit in
    for sy in (-1, 1): B("cab_pillar", (2.0, sy * 1.25, 0.45), (0.14, 0.16, 1.9), plastic, rot=(0, 0, 0), bevel=0.02)   # A pillars
    B("cab_header", (2.0, 0.0, 1.38), (0.2, 2.7, 0.2), plastic, bevel=0.02)
    B("cab_left", (0.9, 1.3, 0.1), (0.1, 0.1, 2.2), plastic)
    # bezels for the two dials (the dials themselves are SVG, drawn over)
    for (yy, zz, r) in ((0.28, -0.20, 0.17), (-0.43, -0.22, 0.12)):
        bm = bpy.data.meshes.new("bezel"); import bmesh; b = bmesh.new(); bmesh.ops.create_cone(b, cap_ends=True, segments=40, radius1=r * 1.12, radius2=r * 1.12, depth=0.04, matrix=Matrix.Translation((0, 0, 0)) @ Matrix.Rotation(math.pi / 2, 4, "Y")); b.to_mesh(bm); b.free(); bm.materials.append(trim)
        o = bpy.data.objects.new("bezel", bm); bpy.context.scene.collection.objects.link(o); o.parent = rig; o.location = (1.47, yy, zz); o.rotation_euler = (0, math.radians(-18), 0)
        bf = bpy.data.meshes.new("bface"); b2 = bmesh.new(); bmesh.ops.create_cone(b2, cap_ends=True, segments=40, radius1=r, radius2=r, depth=0.045, matrix=Matrix.Rotation(math.pi / 2, 4, "Y")); b2.to_mesh(bf); b2.free(); bf.materials.append(mat("dialface", "#e9e6dc", 0.6))
        of = bpy.data.objects.new("bface", bf); bpy.context.scene.collection.objects.link(of); of.parent = rig; of.location = (1.45, yy, zz); of.rotation_euler = (0, math.radians(-18), 0)
    # a screen and a row of lamps on the right, the master controller on the left
    B("cab_screen", (1.5, -0.88, -0.22), (0.03, 0.42, 0.3), scr, rot=(0, math.radians(-18), 0))
    for i in range(5): B("cab_lamp", (1.5, 0.78 - i * 0.07, -0.08), (0.02, 0.04, 0.03), amber, rot=(0, math.radians(-18), 0))
    B("cab_ctrl_base", (1.25, 0.62, -0.5), (0.34, 0.36, 0.14), trim, bevel=0.03)
    B("cab_lever", (1.26, 0.62, -0.36), (0.07, 0.07, 0.34), lever, rot=(0, math.radians(-14), 0), bevel=0.02); B("cab_knob", (1.31, 0.62, -0.17), (0.1, 0.1, 0.12), knob, bevel=0.04)
    B("cab_wipe", (1.9, -0.1, -0.06), (0.04, 0.8, 0.02), rubber)

def build():
    sc = JS.setup(PCT, SMP, 1080, 1920); JS.PH = os.path.expanduser("~/.cache/king_ph"); C.sc = sc
    sc.view_settings.view_transform = "AgX"; sc.view_settings.look = "AgX - Medium High Contrast"; sc.cycles.transparent_max_bounces = 64
    d = JS.world("kloofendal_48d_partly_cloudy_puresky", strength=1.0, sun_az=-40.0); JS.sun_light(d, energy=3.4, angle=0.04, color=(1.0, 0.93, 0.82))
    S.core(entrance_side=False)
    S.fields(); S.houses()
    S.forest((cab_x(0), TRACK_Y, 2.8), 900)
    rig = bpy.data.objects.new("rig", None); bpy.context.scene.collection.objects.link(rig); C.rig = rig
    dash(rig)
    cd = bpy.data.cameras.new("cam"); cd.lens = 25; cd.sensor_fit = "HORIZONTAL"; cd.sensor_width = 36; cd.clip_start = 0.1; cd.clip_end = 60000
    cam = bpy.data.objects.new("cam", cd); sc.collection.objects.link(cam); sc.camera = cam; cam.parent = rig
    cam.rotation_euler = (math.radians(90 + 2), 0, math.radians(-90)); C.cam = cam
    for o in bpy.data.objects: pass

def pose_K(shot, t):
    C.rig.location = (cab_x(t), TRACK_Y, 2.75); C.rig.rotation_euler = (0, 0, 0)
    C.rig.rotation_euler.y = 0.004 * math.sin(t * 13.0); C.rig.location.z += 0.012 * math.sin(t * 17.0)

SHOTS = {"K": (build, pose_K, None, False)}
