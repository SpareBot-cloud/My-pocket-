# Story clock of the Turbinia Short (seconds on the trimmed voice track; words.json). Cuts sit just before the first word of each beat.
import math
CUT = {"A": (0.00, 3.13), "B": (3.13, 8.10), "C": (8.10, 12.45), "D": (12.45, 15.25), "E": (15.25, 18.80), "F": (18.80, 21.67),
       "G": (21.67, 24.60), "H": (24.60, 26.02), "I": (26.02, 29.58), "J": (29.58, 31.91)}
END = 31.91
V_FAST = 18.0                 # m/s, 35 knots: Turbinia at Spithead
def ss(a, b, t):              # smoothstep
    k = min(1.0, max(0.0, (t - a) / (b - a))); return k * k * (3 - 2 * k)
def lerp(a, b, k): return a + (b - a) * k
def local(shot, t): a, b = CUT[shot]; return t - a
