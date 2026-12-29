# Put single full-size renders (<shot>_<time>.jpg/.json/_fg.png from blender-bg/pilatusshots.py) where the PilPick comp reads them. usage: python3 tools/pil_stills.py <dir>
import glob, json, os, re, shutil, sys
eng = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "engine"); st = os.path.join(eng, "public/pilfx/still"); os.makedirs(st, exist_ok=True); cp = os.path.join(eng, "src/videos/pil_cams.json"); cams = json.load(open(cp)) if os.path.exists(cp) else {}
for f in sorted(glob.glob(os.path.join(sys.argv[1], "*.jpg"))):
    m = re.fullmatch(r"([A-Z]\d?)_(\d+\.\d+)\.jpg", os.path.basename(f))
    if not m: continue
    n, t = m[1], float(m[2]); shutil.copy(f, f"{st}/{n}.jpg"); fg = f.replace(".jpg", "_fg.png"); cams[n] = [{**json.load(open(f.replace(".jpg", ".json"))), "t": t}]
    if os.path.exists(fg): shutil.copy(fg, f"{st}/{n}_fg.png")
    print(n, t)
json.dump(cams, open(cp, "w"))
