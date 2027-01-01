#!/usr/bin/env bash
# All frames of the one dollar counterfeiter Short, one shot after the other. Resumable: existing frames are skipped. Then: python tools/dol_post.py <outdir>
# usage: bash tools/dol_seq.sh <ABS outdir> [shot ...]      (env PY = python with bpy, PCT = percent of 1080x1920)
# Fast shots (fire, falling junk, swinging cameras) run at true 30 pictures a second, the calm ones at 15 and are blended.
OUT=$1; shift; PY=${PY:-/tmp/venv/bpy/bin/python}; cd "$(dirname "$0")/../blender-bg"; mkdir -p "$OUT"
declare -A F=([S6]=30 [S7]=30 [S12]=30)
for s in ${@:-S1 S2 S3 S4a S4b S5 S6 S7 S8 S9 S10 S11 S12 S13 S14}; do
  for try in 1 2 3; do FPS=${F[$s]:-15} PCT=${PCT:-80} SMP=${SMP:-8} "$PY" dolshots.py "$OUT" $s 2>&1 | grep -E "DONE|Error|line [0-9]" | grep -v CUEW >> "$OUT/log.txt"; done
  echo "SHOT $s $(ls "$OUT"/${s}_*.png | wc -l)" >> "$OUT/log.txt"
done; echo ALLDONE >> "$OUT/log.txt"
