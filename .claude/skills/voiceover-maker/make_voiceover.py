#!/usr/bin/env python3
"""Usage: make_voiceover.py script.txt out.wav [--onyx]
Rotates Fenrir -> Michael -> Onyx -> Fenrir... ; --onyx forces Onyx without changing the rotation."""
import sys, pathlib
import numpy as np, soundfile as sf
from kokoro import KPipeline

state = pathlib.Path(__file__).with_name("last_voice.txt")
args = [a for a in sys.argv[1:] if a != "--onyx"]
if len(args) != 2: sys.exit(__doc__)
text = pathlib.Path(args[0]).read_text(encoding="utf-8").strip()
if not text: sys.exit("Script is empty")
ORDER = ["am_fenrir", "am_michael", "am_onyx"]
forced = "--onyx" in sys.argv
if forced:
    voice = "am_onyx"
else:
    last = state.read_text().strip() if state.exists() else ""
    voice = ORDER[(ORDER.index(last) + 1) % 3] if last in ORDER else ORDER[0]
pipe = KPipeline(lang_code="a", repo_id="hexgrad/Kokoro-82M")
audio = np.concatenate([np.asarray(r.audio) for r in pipe(text, voice=voice, speed=0.95)])
sf.write(args[1], audio, 24000)
if not forced: state.write_text(voice + "\n")
print(voice, round(len(audio) / 24000, 1), "seconds")
