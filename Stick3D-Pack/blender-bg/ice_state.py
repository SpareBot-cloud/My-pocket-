# Story timeline of the frozen-lake truck Short: everything that changes over VIDEO time (seconds from the first word).
# Pure python (no bpy) so Blender, the cab overlay (Remotion, via ice_timeline.json) and the checks all read the same numbers.
# Word times come from 02-videos/ice-road/words.json (see W below).
import math, json, os

W = dict(  # first-word starts (s) of every beat, from the forced alignment of the voiceover
    hook=0.07, breaks=5.24, cab=5.65, gas=7.30, sink=8.58, dive=9.08, floors=10.92, tramp=12.63, weight=13.53, push=14.15, wave=16.19,
    fast=16.68, catch=17.90, wave2=18.61, slams=19.50, mult=21.65, press=22.30, literally=23.43, explodes=23.77, you=24.94, cut=25.29,
    banned=26.74, crawl=27.82, wideback=27.72, roll=30.93, die=31.51, solid=32.64, tire=33.81, loop=34.38, end=37.25)
MPH = 0.44704
EXAG = 4.0          # ice bending is drawn 2.6x for the phone screen (storyboard: 2-3x)
ICE_H = 1.15        # slab thickness drawn (m)

def ss(a, b, t):    # smoothstep
    if t <= a: return 0.0
    if t >= b: return 1.0
    u = (t - a) / (b - a); return u * u * (3 - 2 * u)

def lerp_keys(keys, t):
    """piecewise smooth interpolation through [(t, v), ...]"""
    if t <= keys[0][0]: return keys[0][1]
    for (t0, v0), (t1, v1) in zip(keys, keys[1:]):
        if t <= t1: u = (t - t0) / (t1 - t0); u = u * u * (3 - 2 * u); return v0 + (v1 - v0) * u
    return keys[-1][1]

# truck speed (mph): speeds up in the hook, passes 25 in the cab, steady, pushes harder before the crack, lifts at the cut, settles at 15
SPEED = [(0.0, 21.0), (W["cab"], 24.0), (6.6, 25.4), (W["gas"], 27.0), (W["sink"], 31.0), (W["dive"], 32.0), (W["fast"], 32.0), (19.2, 37.0), (W["explodes"], 38.0),
         (W["cut"], 37.0), (25.6, 33.0), (26.6, 22.0), (27.3, 15.4), (27.7, 15.0), (W["end"], 15.0)]
def mph(t): return lerp_keys(SPEED, t)

# time scale of the physics: slow motion into the crack (storyboard: speed ramp into slow-mo at impact)
def tscale(t): return 1.0 - 0.82 * ss(23.15, 23.75, t) * (1 - ss(25.0, 25.3, t))

_X = {}
def xt(t, dt=1 / 60):
    """truck position (m) at video time t, integrated with the slow-motion scale"""
    if not _X:
        x, k = 0.0, 0; tt = 0.0
        while tt < 40:
            _X[k] = x; x += mph(tt) * MPH * tscale(tt) * dt; tt += dt; k += 1
    f = t / dt; k = int(f); a = _X[min(k, len(_X) - 1)]; b = _X[min(k + 1, len(_X) - 1)]; return a + (b - a) * (f - k)

def phys(t, dt=1 / 60):
    """physical time elapsed (s): video time with slow-mo removed, for shards, bubbles, ripples"""
    n = int(t / dt); s = sum(tscale(i * dt) for i in range(n)) * dt; return s + tscale(n * dt) * (t - n * dt)

# wave strength 0..1 (the pressure wave under the ice) and the gap between the bumper and the crest (m; negative = crest under the tyres)
def wave(t):
    A = lerp_keys([(14.9, 0.0), (W["wave"] + 0.7, 0.30), (W["fast"] + 1.0, 0.40), (W["catch"] + 1.2, 0.72), (W["slams"] + 0.5, 0.88), (W["mult"] + 0.5, 0.96), (W["literally"], 1.0)], t) if t < 25.5 else \
        lerp_keys([(W["wideback"], 0.62), (W["crawl"] + 1.5, 0.45), (W["roll"], 0.30), (W["die"] + 0.2, 0.10), (W["solid"], 0.0)], t)
    G = (lerp_keys([(14.9, 5.5), (W["wave"] + 0.5, 2.6), (W["fast"], 2.4), (W["catch"] + 1.3, -0.6), (W["slams"], -1.3), (W["literally"], -1.6)], t) if t < 25.5 else
         lerp_keys([(W["wideback"], 0.2), (W["crawl"] + 0.8, 1.6), (W["roll"], 6.0), (W["die"] + 0.3, 14.0), (W["solid"], 22.0)], t))
    return A, G

def heat(t):
    """colour of the wave 0 cyan, 0.5 amber, 1 orange-red"""
    if t < 25.5: return lerp_keys([(W["wave"], 0.0), (W["fast"] + 0.6, 0.12), (W["catch"] + 1.0, 0.55), (W["slams"] + 0.4, 0.8), (W["mult"], 1.0)], t)
    return lerp_keys([(W["wideback"], 0.35), (W["crawl"] + 1.2, 0.12), (W["roll"], 0.0)], t)

def crack(t):
    """glowing fracture web growth 0..1 (starts at 'multiplying', bursts at 'explodes')"""
    return ss(W["mult"], W["explodes"] - 0.15, t) * 0.35 + 0.65 * ss(W["explodes"] - 0.15, W["explodes"] + 0.5, t) if t < 25.5 else 0.0
def burst(t):
    """seconds of PHYSICAL time since the burst (shards fly), 0 before"""
    return max(0.0, phys(t) - phys(W["explodes"])) if t < 25.5 else 0.0

def arrows(t):
    """force arrows visibility 0..1: weight arrows at 'weight', water arrows at 'push', then fading as the wave takes over"""
    if t < 25.5: return ss(W["weight"] - 0.1, W["weight"] + 0.4, t) * (1 - 0.6 * ss(W["fast"] + 1.0, W["catch"] + 1.5, t))
    return 0.25 * (1 - ss(W["wideback"], W["roll"], t))

def tint(t):
    """warning tint of the cab 0 none .. 1 full red, and the calm teal 0..1"""
    red = ss(W["cab"] - 0.1, W["cab"] + 0.8, t) * (1 - ss(26.2, 27.4, t)) if t < 28 else 0.0
    teal = ss(26.6, 27.6, t) * (1 - ss(34.2, 34.9, t)) if t > 26 else 0.0
    return red, teal

def beat(t):
    for name, a, b in [("hook", 0, W["cab"]), ("cab", W["cab"], W["dive"]), ("mech", W["dive"], W["fast"]), ("stakes", W["fast"], W["cut"]), ("cab2", W["cut"], W["wideback"]), ("wide", W["wideback"], W["loop"]), ("loop", W["loop"], 99)]:
        if a <= t < b: return name
    return "loop"

def timeline(fps=30):
    out = []
    for i in range(int(W["end"] * fps) + 1):
        t = i / fps; A, G = wave(t); r, tl = tint(t)
        out.append(dict(t=round(t, 3), mph=round(mph(t), 2), A=round(A, 3), gap=round(G, 3), heat=round(heat(t), 3), crack=round(crack(t), 3), red=round(r, 3), teal=round(tl, 3)))
    return out

if __name__ == "__main__":
    import sys
    p = sys.argv[1] if len(sys.argv) > 1 else "ice_timeline.json"; json.dump(timeline(), open(p, "w")); print("wrote", p, len(timeline()), "rows; truck travels", round(xt(W["end"]), 1), "m")
