#!/usr/bin/env python3
"""usage: tun_sound.py <outdir>  -- sound of the night-tunnel "silence" Short (run from Stick3D-Pack)
 music.wav     : the saved no-credit tune (/mnt/project-files/music/deliberate-concealment-no-credit.mp3, own recording, no credit line) at -20 LUFS,
                 dipping to almost nothing while the whistle is muted (shot 7) and while the skid happens, so the silence is heard
 voice_sfx.wav : the trimmed voiceover + synthesised effects through mix_sfx.py (sparse, quiet, ducked under the voice)
Needs: python3 tools/voice/make_sfx.py sfx   (done here if sfx/ is missing).  Times are story seconds (voice 64.7 s, end 65.7 s)."""
import sys, os, json, subprocess, wave
import numpy as np
SR = 48000; out = os.path.abspath(sys.argv[1]); os.makedirs(out, exist_ok=True)
here = os.path.dirname(os.path.abspath(__file__)); root = os.path.dirname(here); rng = np.random.default_rng(65)
END = 65.7
VOICE = f"{root}/engine/public/tunnel/voice.wav"; TUNE = os.environ.get("TUNE", "/mnt/project-files/music/deliberate-concealment-no-credit.mp3")
if not os.path.exists(f"{root}/sfx/chime.wav"): subprocess.run([sys.executable, f"{here}/voice/make_sfx.py", f"{root}/sfx"], check=True)
def save(path, x, peak=0.708):
    x = x / max(1e-9, np.abs(x).max()) * peak
    with wave.open(path, "wb") as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((x * 32767).astype("<i2").tobytes())
def lowpass(x, hz): X = np.fft.rfft(x); f = np.fft.rfftfreq(len(x), 1 / SR); return np.fft.irfft(X / (1 + (f / hz) ** 4), len(x))
def highpass(x, hz): return x - lowpass(x, hz)
def band(x, lo, hi): return lowpass(highpass(x, lo), hi)
def env(t, pts): return np.interp(t, [p[0] for p in pts], [p[1] for p in pts])
def nz(n): return rng.standard_normal(n)
def K(d): return np.arange(int(d * SR)) / SR
T = K(END); N = len(T)

# ---------- effects ----------
def horn(dur, root=311.0, far=False):                         # two-tone electric loco horn (a major third apart), swelling in and out
    k = K(dur); x = np.zeros(len(k))
    for f in (root, root * 1.26):
        for h, a in ((1, 1.0), (2, .5), (3, .38), (4, .22), (5, .12)): x += a * np.sin(2 * np.pi * f * h * k + h)
    e = np.clip(k / 0.07, 0, 1) * np.clip((dur - k) / 0.18, 0, 1); x = (x + 0.2 * band(nz(len(k)), 300, 3000)) * e
    return lowpass(x, 650 if far else 3200) * (0.5 if far else 1.0)
def echo(x, d=0.23, g=0.35, n=3):
    y = np.zeros(len(x) + int(d * n * SR) + 1); y[:len(x)] += x
    for i in range(1, n + 1): j = int(i * d * SR); y[j:j + len(x)] += x * g ** i
    return y
def passby(dur=6.0, tp=3.2, fast=True):                       # a train arriving, passing the camera and leaving: low rumble + wheel rasp, loudest at tp, pitch falling after it
    k = K(dur); a = 1 / (1 + ((k - tp) / (0.9 if fast else 1.5)) ** 2) ** 1.2; low = lowpass(nz(len(k)), 150) * 1.6 + lowpass(nz(len(k)), 60) * 1.8
    mid = band(nz(len(k)), 250, 1800) * 0.7; hi = band(nz(len(k)), 1800, 6500) * 0.35 * np.exp(-np.abs(k - tp) * 1.1)
    clack = np.zeros(len(k)); rate = 5.0 if fast else 3.0
    for i in range(int((dur - 0.3) * rate)):
        j = int((0.15 + i / rate) * SR); c = band(nz(int(0.03 * SR)), 900, 5000) * np.exp(-np.arange(int(0.03 * SR)) / SR * 150); clack[j:j + len(c)] += c * (0.4 + 0.3 * rng.random())
    return (low + mid + clack * 0.8) * a + hi * a
def screech(dur=2.3):                                         # steel brakes biting at speed: squealing pitch falling as the train slows, with grinding
    k = K(dur); f = 2900 * (1 - 0.55 * (k / dur) ** 0.8) + 180 * np.sin(2 * np.pi * 9 * k); ph = np.cumsum(f) / SR
    sq = (2 * (ph % 1) - 1) * 0.45 + np.sin(2 * np.pi * ph * 2) * 0.35; e = np.clip(k / 0.08, 0, 1) * np.clip((dur - k) / 0.7, 0, 1) ** 0.8 * (0.65 + 0.35 * np.sin(2 * np.pi * 13 * k + 1.0) ** 2)
    return band(sq, 900, 6000) * e + 0.7 * band(nz(len(k)), 300, 4000) * e + 0.8 * lowpass(nz(len(k)), 180) * e
def thud(f0=70, dur=0.9): k = K(dur); return np.sin(2 * np.pi * np.cumsum(f0 + 70 * np.exp(-k * 18)) / SR) * np.exp(-k * 5) + 0.4 * band(nz(len(k)), 100, 900) * np.exp(-k * 30)
def clunk(f=1.0):                                             # a relay or a lever dropping home
    k = K(0.35); return (np.sin(2 * np.pi * 120 * f * k) * np.exp(-k * 28) + 0.6 * np.sin(2 * np.pi * 340 * f * k) * np.exp(-k * 40) + 0.5 * band(nz(len(k)), 600, 3500) * np.exp(-k * 120))
def points(n=6, gap=0.11):                                    # wheels running over the switch blades: quick pairs of clacks
    y = np.zeros(int((n * gap + 0.4) * SR))
    for i in range(n):
        for dj, g in ((0.0, 1.0), (0.045, 0.7)):
            c = clunk(1.7 + 0.1 * (i % 2)) * g; j = int((i * gap + dj) * SR); y[j:j + len(c)] += c[:len(y) - j]
    return y
def squelch(dur=0.35, tail=True):                             # radio key click + a breath of static
    k = K(dur); return band(nz(len(k)), 700, 3800) * (np.exp(-k * (14 if tail else 40)) * 0.9) + np.sin(2 * np.pi * 1000 * k) * np.exp(-k * 90) * 0.5
def radio_bed(dur):                                           # crackling static: noise gated on and off at random
    k = K(dur); g = np.interp(k, np.arange(0, dur, 0.035), (rng.random(int(dur / 0.035) + 1) > 0.45).astype(float)); n_ = band(nz(len(k)), 600, 3600)
    return n_ * (0.25 + 0.75 * g) * np.clip(np.minimum(k / 0.1, (dur - k) / 0.3), 0, 1)
def ping(f=700.0, dur=1.3): k = K(dur); return (np.sin(2 * np.pi * f * k) + 0.3 * np.sin(2 * np.pi * f * 2 * k)) * np.exp(-k * 3.2)
def railhum(dur): k = K(dur); return (np.sin(2 * np.pi * 1180 * k) + 0.6 * np.sin(2 * np.pi * 1770 * k) * (1 + 0.3 * np.sin(2 * np.pi * 7 * k))) * np.clip(k / dur, 0, 1) ** 2 * np.exp(-np.clip(k - dur + 0.4, 0, 1) * 6)
def steam(dur=1.8): k = K(dur); return band(nz(len(k)), 1500, 7500) * np.exp(-k * 1.7) * np.clip(k / 0.05, 0, 1)

# ---------- the night bed: wind, crickets, a sleeping railway; it sinks to almost nothing while the whistle is muted ----------
wind = lowpass(nz(N), 500) * 0.8 + band(nz(N), 900, 3000) * 0.05
cr = band(nz(N), 3900, 4700) * (0.5 + 0.5 * np.sign(np.sin(2 * np.pi * 5.5 * T))) * (0.6 + 0.4 * np.sin(2 * np.pi * 0.3 * T)) * 0.5
level = env(T, [(0, 1), (26.4, 1), (27.0, .12), (29.7, .12), (30.1, .5), (30.4, .22), (33.7, .22), (33.8, .9), (36.4, .5), (37.0, 1), (END, 1)])
bed = (wind * 0.45 + cr * 0.12) * level
# the cold silence in shot 7 and 8a is deliberately thin: a high thin tone only your ears invent
hum = np.sin(2 * np.pi * 220 * T) * 0.02 * env(T, [(26.5, 0), (27.5, 1), (29.6, 1), (29.8, 0), (END, 0)]) + np.sin(2 * np.pi * 55 * T) * 0.05 * env(T, [(31.0, 0), (33.6, 1), (33.85, 0), (END, 0)])
bed = bed + hum
sfx = f"{root}/sfx"
load = {"tun_bed": bed, "tun_horn": horn(1.6), "tun_horn_s": horn(0.7), "tun_horn_far": echo(horn(1.3, far=True)), "tun_horn_long": horn(2.2, 330.0), "tun_pass": passby(6.4, 3.3, True), "tun_approach": passby(4.0, 3.6, True),
        "tun_screech": screech(2.4), "tun_thud": thud(), "tun_clunk": clunk(), "tun_clunk_l": clunk(0.7), "tun_points": points(), "tun_sq": squelch(), "tun_sq_s": squelch(0.2, False), "tun_radio": radio_bed(3.4),
        "tun_ping": ping(), "tun_ping_l": ping(520.0), "tun_hum": railhum(2.6), "tun_steam": steam(), "tun_pass_h": passby(5.0, 2.2, False), "tun_ping_h": ping(990.0, 1.0)}
for nm, x in load.items(): save(f"{sfx}/{nm}.wav", x)
EV = [(0.0, "tun_bed", -4), (1.05, "tun_horn_far", -7), (4.15, "tun_horn", 0), (4.9, "tun_horn_s", -2)]                  # S1: a faint horn from inside the mountain; S2: a parked loco sounds, nobody looks up
EV += [(15.35, "tun_clunk", 0), (15.62, "tun_clunk_l", -3), (15.92, "tun_clunk", -2)]                                  # S4: he checks the block board, relays throw over
EV += [(19.6, "tun_approach", 3), (20.55, "tun_horn_long", 2), (22.1, "tun_pass", 5), (22.45, "tun_horn_s", -3)]       # S6: the rival train blasts in and goes by (50 mph)
EV += [(24.35, "tun_ping", -6), (25.2, "tun_ping", -9), (26.0, "tun_ping_l", -13)]                                      # D7: the whistle's pings bend off the wall and fade
EV += [(29.72, "tun_horn", 3), (29.78, "tun_approach", 5), (30.15, "tun_pass_h", 0)]                                    # S7: ...until the headlight hits the rock: the horn and rumble arrive all at once
EV += [(33.82, "tun_screech", 6), (33.9, "tun_thud", 3), (36.1, "tun_thud", -3), (36.2, "tun_steam", -4)]               # S8b: brakes slammed too late, the skid, the stop
EV += [(37.25, "tun_clunk", 2), (37.3, "chime", -6), (38.4, "tun_hum", -9), (39.95, "tun_points", 0)]                  # S9: the signal clears, our train hums away over the switch
EV += [(46.5, "tun_ping_h", -8), (47.1, "tun_ping_h", -11), (47.8, "tun_ping_l", -14)]                                  # D11: sound drops into the shadow zone
EV += [(50.4, "tun_clunk_l", -6), (50.9, "chime", -9)]                                                                   # S11: the signal stays red-green, quiet
EV += [(53.55, "tun_sq", -1), (53.6, "tun_radio", -11), (57.0, "tun_sq_s", -5)]                                          # S12: the radio crackles to life under the rival's bark
EV += [(57.3, "chime", -11), (62.1, "tun_hum", -14), (64.75, "ding", -10)]                                               # S13, S14: a rail hum, then the tiny ding on the joke
ev = f"{out}/events.json"; json.dump([{"t": t, "sfx": s, "db": d} for t, s, d in EV], open(ev, "w"))
subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", VOICE, "-af", f"apad=whole_dur={END}", "-ar", str(SR), "-ac", "1", f"{out}/voice_long.wav"], check=True)
subprocess.run([sys.executable, f"{here}/mix_sfx.py", f"{out}/voice_long.wav", ev, f"{out}/voice_sfx.wav", sfx], check=True)

# ---------- the music: saved no-credit tune from the start, level -20 LUFS, then the story's silences cut into it ----------
subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", TUNE, "-t", str(END + 1), "-af", "loudnorm=I=-20:TP=-2:LRA=14,aformat=sample_rates=48000:channel_layouts=stereo", f"{out}/music_raw.wav"], check=True)
with wave.open(f"{out}/music_raw.wav") as w: n_ = w.getnframes(); a = np.frombuffer(w.readframes(n_), "<i2").astype(np.float64).reshape(-1, 2) / 32768
tm = np.arange(len(a)) / SR
gain = env(tm, [(0, 1), (26.2, 1), (27.1, .04), (29.6, .04), (30.2, .5), (31.0, .22), (33.7, .22), (33.9, .06), (36.2, .06), (37.0, .7), (37.8, 1), (END + 1, 1)])
x = (a * gain[:, None]).astype("<f8")
with wave.open(f"{out}/music.wav", "wb") as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(x, -1, 1) * 32767).astype("<i2").tobytes())
print("ok", out)
