#!/bin/bash
# usage: grv_preview.sh <outdir> "S1 1.2" "S3 8.2" ...   one full-size 1080x1920 picture per shot (grade applied), in <outdir>/<shot>.jpg
# env: PY (bpy python), SMP (default 16), PCT (default 100)
OUT=$1; shift; HERE=$(cd "$(dirname "$0")/.." && pwd); PY=${PY:-/tmp/venv/bpy/bin/python}; mkdir -p "$OUT" /tmp/gprev
export TUN_PH=${TUN_PH:-$HOME/.cache/tun_ph} GCARDS=${GCARDS:-/tmp/gcards}
for a in "$@"; do set -- $a
  (cd $HERE/blender-bg && PCT=${PCT:-100} SMP=${SMP:-16} $PY grvshots2.py /tmp/gprev $1 $2 > /tmp/gprev/log_$1.txt 2>&1)
  f=$(ls /tmp/gprev/$1_*.jpg 2>/dev/null | tail -1)
  [ -n "$f" ] && python3 $HERE/tools/grv_preview.py "$f" "$OUT/$1.jpg" $1 && echo "$1 ok" >> /tmp/gprev/done.txt || echo "$1 FAILED" >> /tmp/gprev/done.txt
done
echo ALLDONE >> /tmp/gprev/done.txt
