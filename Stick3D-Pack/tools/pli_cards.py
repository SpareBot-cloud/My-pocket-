#!/usr/bin/env python3
"""Draws all people pictures the Plimsoll line Short still needs: pli_cards.py [shots ...]   (python of the mixer; runs Remotion comp PliCards)"""
import json, os, subprocess, sys, glob, shutil
HERE = os.path.dirname(os.path.abspath(__file__)); ENG = f"{HERE}/../engine"; OUT = os.path.expanduser("~/.cache/pli/cards"); os.makedirs(OUT, exist_ok=True); tmp = "/tmp/pli_need.json"
subprocess.run([sys.executable, f"{HERE}/pli_scenes.py", "cards", tmp, *sys.argv[1:]], check=True); need = {k: v for k, v in json.load(open(tmp)).items() if not os.path.exists(f"{OUT}/{k}.png")}
if need:
    json.dump(list(need.values()), open(f"{ENG}/public/plimsoll/cards.json", "w")); shutil.rmtree("/tmp/pli_seq", ignore_errors=True)
    subprocess.run(["npx", "remotion", "render", "src/indexPli.ts", "PliCards", "/tmp/pli_seq", "--sequence", "--image-format=png", "--gl=swangle", "--log=error", f"--concurrency={os.environ.get('CONC', 3)}"], cwd=ENG, check=True, stdout=subprocess.DEVNULL); fs = sorted(glob.glob("/tmp/pli_seq/*.png")); assert len(fs) == len(need), (len(fs), len(need))
    for k, f in zip(need, fs): shutil.move(f, f"{OUT}/{k}.png")
    open(f"{ENG}/public/plimsoll/cards.json", "w").write("[]")
print(len(need), "drawn")
