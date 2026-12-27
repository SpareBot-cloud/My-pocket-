#!/bin/bash
# render the animated Blender sequences of the Turbinia Short: tools/boat_seq.sh <outdir>   (env PCT, SMP, MB, SEQS="shot t0 t1 fps;...", SEQ_ONLY="A B")
# Resumable (finished frames are skipped). Frames are named <shot>_<time>.jpg; tools/boat_seq_post.py grades them and fills the gaps up to 30 fps.
# Slow stretches 10 fps, fast ones 15 fps. Each shot has its own script (the sea shots share boatshots.py).
cd "$(dirname "$0")/../blender-bg"; OUT=${1:-/tmp/bseq}; export PCT=${PCT:-75} SMP=${SMP:-14}; PY=${PY:-/tmp/venv/bpy/bin/python}
IFS=';' read -ra L <<<"${SEQS:-A 0 3.13 15;B 3.13 8.10 10;C 8.10 12.45 10;D1 12.45 13.45 10;D2 13.45 15.25 10;E 15.25 18.80 12;F 18.80 21.67 10;G1 21.67 23.2 12;G 23.2 24.6 15;H 24.60 26.02 10;I 26.02 29.58 15;J 29.58 31.91 15}"
for sh in "${L[@]}"; do set -- $OUT $sh
  if [ -n "$SEQ_ONLY" ] && [[ " $SEQ_ONLY " != *" $2 "* ]]; then continue; fi
  case $2 in C) S=boatbay.py;; E|G1) S=boatunder.py;; F) S=boatwork.py;; H) S=boatbridge.py;; I) S=boatlaunch.py;; *) S=boatshots.py;; esac
  case $2 in A|J|G|D1|D2|B) MBX=${MB:-2};; C) MBX=${MB:-3};; *) MBX=${MB:-2};; esac
  MB=$MBX FPS=$5 $PY $S $1 $2 $3 $4 step 2>&1 | grep -E "Traceback|rror|DONE|BUILD" | grep -v CUEW | tail -2
done
