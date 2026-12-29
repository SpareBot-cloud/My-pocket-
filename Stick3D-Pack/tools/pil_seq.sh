#!/bin/bash
# all final frames of the mountain rack-railway Short, shot after shot: tools/pil_seq.sh <ABS outdir>   (env PCT SMP MSMP SEQ="A G ..."); resumable, finished frames are skipped
cd "$(dirname "$0")/../blender-bg"; OUT=${1:-/tmp/pilseq}; export PCT=${PCT:-100} SMP=${SMP:-20} MSMP=${MSMP:-10}; PY=${PY:-/tmp/venv/bpy/bin/python}
for s in ${SEQ:-A H D C F E I G W B2 B J K L}; do echo "== $s"; $PY pilplate.py $OUT $s 2>&1 | grep --line-buffered -E "Traceback|rror|DONE|BUILD|PLATE" | grep --line-buffered -v CUEW; done
echo ALLDONE
