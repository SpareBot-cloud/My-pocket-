# Shot H of the Turbinia Short (Style V1.2): the starboard bridge wing of a grey battleship, seen from outboard (a long lens at 10 m): canvas dodger and rail in front,
# chart house, compass platform with awning, fore mast and ratlines behind. Three officers (2D sheet characters) are drawn over it by Remotion; their feet points and the
# rail-top height come from the camera JSON anchors. Slow push-in; shallow depth of field only on the background.
# usage: python boatbridge.py <outdir> H <t0> [t1 ...] | <t0> <t1> step     env PCT SMP MB FPS REDO
import sys, os, math, time
import numpy as np
import bpy
from mathutils import Vector
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import jetscene as JS
JS.PH = os.path.expanduser("~/.cache/boat_ph")
import boatships as SH, boat_state as S

PCT = int(os.environ.get("PCT", "75")); SMP = int(os.environ.get("SMP", "14")); K = int(os.environ.get("MB", "2"))
T0H, T1H = S.CUT["H"]
L, B, ZD = 118.0, 22.0, 5.8                      # the default battleship(): length, beam, deck height
BX = L * 0.19                                    # bridge x
WING_Y = B * 0.35                                # dodger / rail line (starboard, +y)
FEET_Z = ZD + 5.0                                # wing deck top
RAIL_TOP = ZD + 6.1
OFF = ((-0.95, 6.95), (0.0, 6.95), (0.95, 6.95))  # officers: x offset from the bridge, y (inboard of the dodger)
class Ctx: pass
C = Ctx()

def build():
    T0 = time.time(); sc = JS.setup(PCT, SMP, 1080, 1920); sc.view_settings.view_transform = "ACES 1.3"; sc.view_settings.look = "None"; C.sc = sc
    sc.cycles.transparent_max_bounces = 32
    d = JS.world("kloofendal_48d_partly_cloudy_puresky", strength=1.0, sun_az=255.0); JS.sun_light(d, energy=3.6, angle=0.04, color=(1.0, 0.95, 0.86))
    C.ship = SH.battleship(None, "bridgeship", 1)
    print("BUILD", round(time.time() - T0, 1), "s", flush=True)

def cam_H(e):
    k = S.ss(0.0, T1H - T0H, e); dist = 10.8 - 2.4 * k
    return (BX + 0.3 - 0.2 * k, WING_Y + dist, FEET_Z + 1.3), (BX + 0.05, 6.9, FEET_Z + 1.45), 98.0 + 6.0 * k

def pose_frame(shot, t):
    e = t - T0H; loc, tgt, lens = cam_H(e)
    cam = C.sc.camera
    if cam is None: cam = JS.camera(loc, tgt, lens=lens)
    cam.location = Vector(loc); cam.rotation_euler = (Vector(tgt) - cam.location).to_track_quat("-Z", "Y").to_euler(); cam.data.lens = lens
    cam.data.dof.use_dof = True; cam.data.dof.aperture_fstop = 4.5; cam.data.dof.focus_distance = (Vector((BX, 7.0, FEET_Z + 1.2)) - Vector(loc)).length

def anchors():
    return {"feet": [[BX + dx, y, FEET_Z] for dx, y in OFF], "railtop": RAIL_TOP, "wing_y": WING_Y}

def main():
    out, shot = sys.argv[1], sys.argv[2]; args = sys.argv[3:]; build()
    import boatrun; boatrun.run(out, shot, args, pose_frame, C.sc, K, cam_json=True, extra=anchors)

if __name__ == "__main__": main()
