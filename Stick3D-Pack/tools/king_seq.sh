#!/bin/bash
# render the animated Blender sequences of the kingfisher Short: tools/king_seq.sh <outdir>   (env PCT, SMP, MB, SEQS="shot t0 t1 fps mb;...", SEQ_ONLY="A X")
# Resumable (finished frames are skipped). Frames are named <shot>_<time>.jpg; tools/king_seq_post.py grades them, interpolates to 30 fps and adds motion blur.
# PCT 100 = 1080x1920 (the final size; the comp is 720x1280 and renders at 1.5x). Fast trains: 20-24 fps keyframes (the post step interpolates to 60 fps and averages pairs = motion blur, so MB stays 1); slow stretches 8-10 fps.
cd "$(dirname "$0")/../blender-bg"; OUT=${1:-/tmp/kseq}; export PCT=${PCT:-100} SMP=${SMP:-12}; PY=${PY:-/tmp/venv/bpy/bin/python}
IFS=';' read -ra L <<<"${SEQS:-X 0.87 3.0 15 1;P 3.73 6.50 8 1;LN 28.25 29.95 8 1;LA 20.89 23.75 15 1;D 35.91 37.95 8 1;A 0 0.87 20 1;E 6.56 8.43 24 1;T 18.30 20.90 24 1;C1 10.16 13.04 10 1;C2 13.04 14.90 15 1;C3 14.90 16.53 15 1;LB 24.24 25.75 15 1;LC 25.75 28.25 10 1;K 0 4.7 15 1;S1 30.08 33.55 10 1;S2 33.62 34.45 8 1;S3 34.53 35.85 8 1;F 43.98 45.35 15 1;S4 45.35 46.34 15 1;V 2.40 3.70 8 1}"
for sh in "${L[@]}"; do set -- $OUT $sh
  if [ -n "$SEQ_ONLY" ] && [[ " $SEQ_ONLY " != *" $2 "* ]]; then continue; fi
  echo "== $2"; MB=${MB:-$6} FPS=$5 $PY kfshots.py $1 $2 $3 $4 step 2>&1 | grep --line-buffered -E "Traceback|rror|DONE|BUILD" | grep --line-buffered -v CUEW
done
echo ALLDONE
