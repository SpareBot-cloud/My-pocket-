#!/bin/bash
# render the animated sky sequences of the jet-windmill Short (resumable, skips finished frames): tools/jet_seq.sh <outdir>  (env PCT, SMP)
cd "$(dirname "$0")/../blender-bg"; OUT=${1:-/tmp/jseq}; export PCT=${PCT:-100} SMP=${SMP:-12}; PY=${PY:-/home/user/bpyenv/bin/python}
for sh in "belly 12 46 1" "climb 0 106 2" "rival_ext 0 78 2" "glide 0 122 2" "air_belly 0 90 2" "air_glide 0 150 2"; do set -- $sh
  $PY jetsky.py $OUT $1 seq $2 $3 $4 2>&1 | grep -E "Traceback|rror" | grep -v CUEW || true
done
