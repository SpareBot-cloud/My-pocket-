#!/bin/bash
# render the animated sky sequences of the jet-windmill Short: tools/jet_seq.sh <outdir>  (env PCT, SMP, SEQS="name first last step;...")
# Resumable (finished frames are skipped), so run it again after an interruption. Step 2 = 15 fps, tools/jet_seq_post.sh fills the gaps.
cd "$(dirname "$0")/../blender-bg"; OUT=${1:-/tmp/jseq}; export PCT=${PCT:-100} SMP=${SMP:-12}; PY=${PY:-/home/user/bpyenv/bin/python}
IFS=';' read -ra L <<<"${SEQS:-belly 4 44 1;climb 0 106 2;rival_ext 0 78 2;glide 0 68 2;air_belly 0 78 2;air_glide 0 68 2;air_glide 100 140 2}"
for sh in "${L[@]}"; do set -- $OUT $sh; $PY jetsky.py $1 $2 seq $3 $4 $5 2>&1 | grep -E "Traceback|rror" | grep -v CUEW || true; done
