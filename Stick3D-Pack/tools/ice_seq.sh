#!/bin/bash
# render the animated Blender sequences of the frozen-lake Short: tools/ice_seq.sh <outdir>   (env PCT, SMP, MB, SEQS="shot t0 t1 fps;...")
# Resumable (finished frames are skipped). Frames are named <shot>_<time>.jpg; tools/ice_seq_post.py grades them and fills the gaps up to 30 fps.
# Slow stretches are rendered at 10 fps, fast ones at 15 fps (the burst / slow-motion, hook, overhead).
cd "$(dirname "$0")/../blender-bg"; OUT=${1:-/tmp/iseq}; export PCT=${PCT:-75} SMP=${SMP:-14}; PY=${PY:-/home/user/bpyenv/bin/python}
IFS=';' read -ra L <<<"${SEQS:-over 34.34 37.67 15;wide 27.7 34.34 10;split 16.64 23.1 10;split 23.1 25.27 15;mech 9.04 16.64 10;hook 0 2.94 15}"
for sh in "${L[@]}"; do set -- $OUT $sh
  case $2 in hook|over) S=icehook.py;; *) S=icecut.py;; esac
  FPS=$5 $PY $S $1 $2 $3 $4 step 2>&1 | grep -E "Traceback|rror|DONE|BUILD" | grep -v CUEW | tail -2
done
