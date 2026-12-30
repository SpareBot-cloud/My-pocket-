#!/usr/bin/env bash
# Render every frame of the tunnel-signals Short with blender-bg/tunplate.py (resumable: existing frames are skipped).
# usage: bash tools/tun_seq.sh <ABS outdir>     env PSMP (plate samples, 40) MSMP (people patches, 16) FSMP (train frames, 10) FSCALE (0.7) SHOTS="S1 S2 ..."
set -e
HERE="$(cd "$(dirname "$0")/.." && pwd)"; OUT="$1"; mkdir -p "$OUT"; cd "$HERE/blender-bg"; PY=${PY:-/tmp/venv/bpy/bin/python}
for s in ${SHOTS:-S1 S2 S3 S4 S5 S10 S11 S12 S13 S14 S6 S9 S7 S8a S8b}; do
  case "$s" in S6|S7|S8a|S8b|S9) PCT=100 SMP=${FSMP:-10} FSCALE=${FSCALE:-0.7} $PY tunplate.py "$OUT" $s;; *) PCT=100 SMP=${PSMP:-40} MSMP=${MSMP:-16} $PY tunplate.py "$OUT" $s;; esac
done
echo SEQ_DONE
