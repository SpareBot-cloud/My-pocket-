#!/usr/bin/env bash
# Every frame of the blastpipe Short: blender-bg/blsplate.py (raw picture + distance; resumable) -> tools/bls_post.py --seq (steam, mist, fire, film look, in-between frames).
# usage: bash tools/bls_seq.sh <ABS raw dir> [shot ...]      env PCT (moving shots 80, held and cab shots 100) SMP (14) MSMP (20) PSMP (40) BCARDS TUN_PH; finished frames go to engine/public/blsfx/seq
set -eo pipefail
HERE="$(cd "$(dirname "$0")/.." && pwd)"; RAW="$1"; shift; mkdir -p "$RAW"; PY=${PY:-/tmp/venv/bpy/bin/python}; OUT="$HERE/engine/public/blsfx/seq"; export SMP=${SMP:-14}; P=$PCT
for s in ${@:-S2 S3 S7 S11 S12 S1 S6a S10 S9a S9b S6b S13 S8 S5 S14 S4}; do
  case $s in S2|S3|S7|S11|S12|S6b|S13) q=100;; *) q=80;; esac; export PCT=${P:-$q}
  (cd "$HERE/blender-bg" && $PY blsplate.py "$RAW" $s 2>&1 | grep --line-buffered -E "DONE|BUILD|PLATE|Error|error|Trace" || true)
  $PY "$HERE/tools/bls_post.py" --seq "$RAW" "$OUT" $s 0 2 & $PY "$HERE/tools/bls_post.py" --seq "$RAW" "$OUT" $s 1 2; wait
  [ -z "$BACKUP" ] || { mkdir -p "$BACKUP"; tar cf "$BACKUP/$s.tar" -C "$OUT" $s; }   # finished frames of the shot, kept outside this machine
done
echo SEQ_DONE
