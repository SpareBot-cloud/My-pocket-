#!/bin/bash
# render the animated Blender sequences of the Turbinia Short: tools/boat_seq.sh <outdir>   (env PCT, SMP, MB, SEQS="shot t0 t1 fps;...", SEQ_ONLY="A B")
# Resumable (finished frames are skipped). Frames are named <shot>_<time>.jpg; tools/boat_seq_post.py grades them, interpolates to 30 fps and adds motion blur.
# PCT 100 = 1080x1920 (the final size; the comp is 720x1280 and renders at 1.5x). Slow stretches 8-10 fps, fast ones 12-15 fps; G (the boat leaps) keeps 2 motion-blur sub-frames in the render.
cd "$(dirname "$0")/../blender-bg"; OUT=${1:-/tmp/bseq}; export PCT=${PCT:-100} SMP=${SMP:-12}; PY=${PY:-/tmp/venv/bpy/bin/python}
IFS=';' read -ra L <<<"${SEQS:-A 0 3.13 12;B 3.13 8.10 10;C 8.10 12.45 10;D1 12.45 13.45 10;D2 13.45 15.25 10;E 15.25 18.80 12;F 18.80 21.67 10;G1 21.67 23.2 12;G 23.2 24.6 15;H 24.60 26.02 10;I 26.02 29.58 12;J 29.58 31.91 12}"
for sh in "${L[@]}"; do set -- $OUT $sh
  if [ -n "$SEQ_ONLY" ] && [[ " $SEQ_ONLY " != *" $2 "* ]]; then continue; fi
  case $2 in C) S=boatbay.py;; E|G1) S=boatunder.py;; F) S=boatwork.py;; H) S=boatbridge.py;; I) S=boatlaunch.py;; *) S=boatshots.py;; esac
  case $2 in G) MBX=${MB:-2};; *) MBX=${MB:-1};; esac
  echo "== $2"; MB=$MBX FPS=$5 $PY $S $1 $2 $3 $4 step 2>&1 | grep --line-buffered -E "Traceback|rror|DONE|BUILD" | grep --line-buffered -v CUEW
done
echo ALLDONE
