#!/bin/bash
# usage: bash tools/bls_preview.sh <dir with finished scene jpgs <shot>_<t>.jpg> <outdir> [name ...]   -> full-size 1080x1920 pictures with rain, titles and captions, one file per scene
set -e; SRC=$(realpath "$1"); OUT=$2; shift 2; cd "$(dirname "$0")/../engine"; mkdir -p public/blsfx/pv "$OUT"; T=/tmp/blspv_$$; mkdir -p $T
python3 - "$SRC" "$T" "$@" <<'P'
import sys, os, re, glob, json, shutil
src, t, names = sys.argv[1], sys.argv[2], sys.argv[3:]; fs = sorted(glob.glob(src + "/S*_*.jpg"), key=lambda f: float(re.findall(r"_(\d+\.\d+)", f)[0])); items, out = [], []
for f in fs:
    n = os.path.basename(f)[:-4]
    if names and not any(n.startswith(q + "_") or n == q for q in names): continue
    shutil.copy(f, "public/blsfx/pv/" + n + ".jpg"); items.append({"at": float(n.split("_")[1]), "pic": "pv/" + n}); out.append(n)
json.dump({"items": items}, open(t + "/p.json", "w")); open(t + "/names", "w").write("\n".join(out))
P
N=$(wc -l < "$T/names"); npx remotion render src/indexBls.ts BlsPick "$T/f" --sequence --image-format=jpeg --jpeg-quality=95 --scale=1.5 --frames=0-$N --concurrency=2 --props="$T/p.json" --log=error
i=0; while read -r n || [ -n "$n" ]; do f=$(ls "$T"/f/*.jpeg "$T"/f/*.jpg 2>/dev/null | sort | sed -n "$((i+1))p"); cp "$f" "$OUT/$n.jpg"; i=$((i+1)); done < "$T/names"; echo "PREVIEWS $i -> $OUT"
