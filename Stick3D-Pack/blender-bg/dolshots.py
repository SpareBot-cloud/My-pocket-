# Shot list of the one dollar counterfeiter Short + preview / frame loop.
# usage: python dolshots.py <ABS outdir> <shot> [t ...]        env PCT SMP FPS   (no times = the whole shot at FPS frames a second; existing frames are skipped)
import os, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import dolkit as K
SHOTS = {"S1": (0.0, 2.30, "dolbill", "s1"), "S2": (2.30, 5.25, "dolroom", "s2"), "S3": (5.25, 7.95, "dolroom", "s3"), "S4a": (7.95, 9.0, "dolshop", "s4a"), "S4b": (9.0, 11.3, "dolshop", "s4b"), "S5": (11.3, 14.6, "dolshop", "s5"), "S6": (14.6, 16.75, "dolfire", "s6"), "S7": (16.75, 20.4, "dolfire", "s7"), "S8": (20.4, 23.95, "dolfire", "s8"), "S9": (23.95, 27.05, "dolroom", "s9"), "S10": (27.05, 30.1, "dolroom", "s10"), "S11": (30.1, 33.3, "dolcourt", "s11"), "S12": (33.3, 35.0, "dolfilm", "s12"), "S13": (35.0, 38.8, "dolfilm", "s13"), "S14": (38.80, 42.55, "dolbill", "s14")}
def main():
    out, shot = sys.argv[1], sys.argv[2]; t0, t1, mod, fn = SHOTS[shot]; os.makedirs(out, exist_ok=True); T0 = time.time(); fps = float(os.environ.get("FPS", 15)); times = [float(x) for x in sys.argv[3:]] or [round(t0 + i / fps, 4) for i in range(int((t1 - t0) * fps + 0.999))]
    todo = [(t, f"{out}/{shot}_{t:07.3f}.png") for t in times]; todo = [q for q in todo if not os.path.exists(q[1])]
    if not todo: return
    K.setup(); K.cam = None; pose = getattr(__import__(mod), fn)(); specs = []
    K.DRY = True                                                                                             # first pass only collects the character cards: no fire pictures
    for t, _ in todo: pose(t); specs += [p.spec for p in K.PEOPLE if p.spec]
    K.DRY = False; K.draw_cards(specs); print("BUILD", round(time.time() - T0, 1), flush=True)
    for t, f in todo: pose(t); K.show_cards(); K.frame(f); print("DONE", os.path.basename(f), round(time.time() - T0, 1), "s", flush=True)
if __name__ == "__main__": main()
