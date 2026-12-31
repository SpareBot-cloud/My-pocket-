#!/usr/bin/env bash
# Render every frame of the gravel-railroad Short with blender-bg/grvplate.py (resumable: existing frames are skipped).
# usage: bash tools/grv_seq.sh <ABS outdir>     env PSMP (plate samples, 40) MSMP (people patches, 16) FSMP (full frames, 12) FSCALE (0.8) SHOTS="S1 S2 ..."
set -e
HERE="$(cd "$(dirname "$0")/.." && pwd)"; OUT="$1"; mkdir -p "$OUT"; cd "$HERE/blender-bg"; PY=${PY:-/tmp/venv/bpy/bin/python}
export TUN_PH=${TUN_PH:-$HOME/.cache/tun_ph} GCARDS=${GCARDS:-/tmp/gcards}
for s in ${SHOTS:-S4 S13 S1 S2 S3 S5 S6 S7 S8 S9a S9b S10 S11a S11b S12 S14}; do
  case "$s" in S4|S13) PCT=67 SMP=${PSMP:-40} MSMP=${MSMP:-16} $PY grvplate.py "$OUT" $s;; *) PCT=67 SMP=${FSMP:-12} FSCALE=${FSCALE:-0.8} $PY grvplate.py "$OUT" $s;; esac
done
echo SEQ_DONE
