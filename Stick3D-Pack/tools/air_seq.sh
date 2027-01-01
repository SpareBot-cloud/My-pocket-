#!/usr/bin/env bash
# All frames of the invisible airport Short, one shot after the other. Resumable: existing frames are skipped. Then: python tools/air_post.py <outdir>
# usage: bash tools/air_seq.sh <ABS outdir> [shot ...]      (env PY = python with bpy, PCT = percent of 1080x1920, BACKUP = dir that gets a copy of every finished shot)
# Shots with fast motion or a camera moving over fine ground run at true 30 pictures a second, the calm ones at 15 and are blended.
OUT=$1; shift; PY=${PY:-/tmp/venv/bpy/bin/python}; cd "$(dirname "$0")/../blender-bg"; mkdir -p "$OUT"
declare -A F=([S3]=15 [S7]=15) Q=([S1]=5 [S10]=5 [S12]=5 [S8b]=5 [S9]=5 [S6]=5)
for s in ${@:-S1 S2 S3 S4 S5 S6 S7 S8a S8b S9 S10 S11 S12}; do
  for try in 1 2 3; do FPS=${F[$s]:-30} PCT=${PCT:-80} SMP=${SMP:-${Q[$s]:-6}} "$PY" airshots.py "$OUT" $s 2>&1 | grep --line-buffered -E "DONE|Error|line [0-9]" | grep --line-buffered -v CUEW >> "$OUT/log.txt"; done
  echo "SHOT $s $(ls "$OUT"/${s}_*.png | wc -l)" >> "$OUT/log.txt"
  if [ -n "$BACKUP" ]; then mkdir -p "$BACKUP"; tar cf "$BACKUP/$s.tar" -C "$OUT" $(cd "$OUT"; ls ${s}_*.png ${s}_*.npz); fi
done; echo ALLDONE >> "$OUT/log.txt"
