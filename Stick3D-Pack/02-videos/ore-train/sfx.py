#!/usr/bin/env python3
"""Sound effects of the ore-train Short. usage (from Stick3D-Pack): python3 02-videos/ore-train/sfx.py <voice.wav> <out_mix.wav>
Synthesizes the train sounds into sfx/, places every event by spoken phrase from engine/public/words.json, then runs tools/mix_sfx.py."""
import json, os, re, subprocess, sys, wave
import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
SR = 48000
rng = np.random.default_rng(7)

def save(name, a):
    a = a / (np.abs(a).max() + 1e-9) * 0.7
    with wave.open(os.path.join(ROOT, "sfx", name + ".wav"), "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((a * 32767).astype(np.int16).tobytes())

def env(n, a=0.02, r=0.3):
    t = np.arange(n) / SR
    return np.minimum(1, t / a) * np.minimum(1, (n / SR - t) / r)

def lowpass(x, hz):
    k = max(1, int(SR / hz / 2))
    c = np.cumsum(np.insert(x, 0, 0.0))
    return np.pad((c[k:] - c[:-k]) / k, (0, len(x) - (len(c) - k)), mode="edge")

def synth():
    n = int(1.3 * SR); noise = rng.standard_normal(n)
    save("hiss", (noise - lowpass(noise, 2500)) * env(n, 0.03, 0.8))
    n = int(1.7 * SR); t = np.arange(n) / SR
    save("hum", (np.sin(2 * np.pi * 100 * t) + 0.6 * np.sin(2 * np.pi * 200 * t) + 0.3 * np.sin(2 * np.pi * 302 * t) + 0.25 * np.sin(2 * np.pi * (600 + 500 * t) * t)) * env(n, 0.5, 0.5))
    n = int(2.4 * SR); t = np.arange(n) / SR
    clack = sum(np.exp(-((t - c) % 0.55) * 40) for c in (0.0, 0.13))
    save("rumble", (lowpass(rng.standard_normal(n), 160) * 3 + lowpass(rng.standard_normal(n), 900) * clack * 1.5) * env(n, 0.25, 0.7))
    n = int(2.2 * SR); t = np.arange(n) / SR
    saw = 2 * ((t * 44) % 1) - 1
    save("diesel", (lowpass(saw, 500) + lowpass(rng.standard_normal(n), 300) * 1.6) * (0.65 + 0.35 * np.sin(2 * np.pi * 11 * t)) * env(n, 0.15, 0.7))
    n = int(0.9 * SR); t = np.arange(n) / SR
    save("screech", (np.sin(2 * np.pi * 2450 * t + 3 * np.sin(2 * np.pi * 31 * t)) + 0.6 * np.sin(2 * np.pi * 3120 * t) + 0.4 * rng.standard_normal(n)) * env(n, 0.03, 0.45))
    n = int(1.4 * SR); a = np.zeros(n)
    for i in range(16):
        s = int(rng.uniform(0, 1.05) * SR); m = int(0.22 * SR); t = np.arange(m) / SR; f = rng.uniform(2600, 4300)
        a[s:s + m] += (np.sin(2 * np.pi * f * t) + 0.5 * np.sin(2 * np.pi * f * 1.51 * t)) * np.exp(-t * 28)
    save("coins", a)

def main(voice, out):
    synth()
    W = json.load(open(os.path.join(ROOT, "engine", "public", "words.json")))
    norm = lambda s: re.sub(r"[^a-z0-9]", "", s.lower())
    def cue(phrase, after=0.0):
        q = [norm(p) for p in phrase.split()]
        for j, w in enumerate(W):
            if w["start"] >= after and all(j + m < len(W) and norm(W[j + m]["word"]) == x for m, x in enumerate(q)):
                return w["start"]
        raise SystemExit("phrase not found: " + phrase)
    E = []
    def add(t, sfx, db=-6): E.append({"t": round(max(0.0, t), 2), "sfx": sfx, "db": db})
    add(0.45, "whoosh", -5); add(cue("hauling"), "rumble", -4); add(cue("and instead") + 0.25, "coins", -6); add(cue("made") + 0.5, "coins", -8)
    add(cue("Everyone calls") + 0.3, "pop", -6); add(cue("Heavy trains"), "riser", -10); add(cue("Sixtyeight"), "rumble", -6)
    add(cue("Buy"), "diesel", -5); add(cue("Port and"), "draw", -4); add(cue("Cheapest"), "draw", -6); add(cue("trip"), "pop", -6)
    add(cue("Dawn"), "chime", -8); add(cue("Two giant"), "rumble", -3)
    for w in ("Twenty", "Forty", "Sixty"): add(cue(w, cue("Dawn")), "tick", 0)
    add(cue("All that"), "rumble", -1); add(cue("All that") + 0.2, "whoosh", -7)
    add(cue("slams") + 0.1, "impact", -3); add(cue("slams") + 0.2, "screech", -9)
    add(cue("Hiss"), "hiss", 2); add(cue("The whole"), "hiss", -8); add(cue("Gone"), "whoosh", -4)
    add(cue("His train"), "riser", -6); add(cue("Everyone waits"), "heart", -3); add(cue("flips") + 0.1, "click", 3)
    add(cue("Hum"), "hum", 3); add(cue("Ever ride") + 0.3, "ding", -6); add(cue("lights") - 0.05, "click", -4); add(cue("It drags"), "hum", -12)
    add(cue("His motors"), "whoosh", -6); add(cue("They slow"), "hum", -4)
    add(cue("Our man gets") + 0.1, "coins", -2); add(cue("paid"), "success", -9); add(cue("That part"), "draw", -6)
    add(cue("Swedens"), "rumble", -8); add(cue("Swedens") + 0.5, "sparkle", -8); add(W[-1]["end"] - 0.9, "success", -10)
    ev = os.path.join(ROOT, "02-videos", "ore-train", "sfx-events.json")
    json.dump(E, open(ev, "w"), indent=0)
    subprocess.run([sys.executable, os.path.join(ROOT, "tools", "mix_sfx.py"), voice, ev, out, os.path.join(ROOT, "sfx")], check=True)

if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
