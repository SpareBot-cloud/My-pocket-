# Put single full-size renders (<shot>_<time>.jpg/.json/_fg.png from blender-bg/pilatusshots.py) where the PilPick comp reads them. usage: python3 tools/pil_stills.py <dir>
import glob, json, os, re, shutil, sys
from PIL import Image
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import still_fx
done = set()
eng = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "engine"); st = os.path.join(eng, "public/pilfx/still"); os.makedirs(st, exist_ok=True); cp = os.path.join(eng, "src/videos/pil_cams.json"); cams = json.load(open(cp)) if os.path.exists(cp) else {}
for f in sorted(glob.glob(os.path.join(sys.argv[1], "*.jpg"))):
    m = re.fullmatch(r"([A-Z]\d?)_(\d+\.\d+)\.jpg", os.path.basename(f))
    if not m: continue
    n, t = m[1], float(m[2]); shutil.copy(f, f"{st}/{n}.jpg"); fg = f.replace(".jpg", "_fg.png"); cams[n] = [{**json.load(open(f.replace(".jpg", ".json"))), "t": t}]
    if os.path.exists(fg): shutil.copy(fg, f"{st}/{n}_fg.png")
    done.add(n); print(n, t)
names = sorted(f for f in os.listdir(st) if re.fullmatch(r"[A-Z]\d?\.jpg", f) and f[:-4] in done)
cfg = "/tmp/_pst.json"; json.dump({"src": st, "out": st, "files": {f: {"mood": "gale" if f == "W.jpg" else "day", "bloom": 0.08 if f == "W.jpg" else 0.35, "radial": 0.004} for f in names}}, open(cfg, "w")); still_fx.main(cfg)      # same grade as pil_seq_post.py
for f in names:
    fg = f"{st}/{f[:-4]}_fg.png"
    if os.path.exists(fg): a = Image.open(f"{st}/{f}").convert("RGB"); a.putalpha(Image.open(fg).getchannel("A")); a.save(fg)     # shape from the front pass, colours from the full picture (alone, the front pass is lit without the room)
json.dump(cams, open(cp, "w"))
