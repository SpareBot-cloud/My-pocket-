#!/bin/bash
# render the jet-windmill key stills: tools/jet_stills.sh <outdir>   (env PCT, SMP; default preview quality)

cd "$(dirname "$0")/../blender-bg"; OUT=${1:-/tmp/pv}; export PCT=${PCT:-100} SMP=${SMP:-20}; PY=${PY:-/home/user/bpyenv/bin/python}
for s in ${SHOTS:-hangar_c hangar_a hangar_b ramp ramp_air hill cock_pilot cock_panel cock_screens}; do $PY jetset.py $OUT $s 2>&1 | grep -E "DONE|Traceback|rror" | grep -v CUEW || true; done
ACC="#c8322a" $PY jetset.py $OUT cock_pilot 2>&1 | grep -E "Traceback|rror" | grep -v CUEW || true; mv $OUT/cock_pilot.jpg $OUT/cock_pilot_red.jpg; mv $OUT/cock_pilot.json $OUT/cock_pilot_red.json
ACC="#c8322a" $PY jetset.py $OUT cock_panel 2>&1 | grep -E "Traceback|rror" | grep -v CUEW || true; mv $OUT/cock_panel.jpg $OUT/cock_panel_red.jpg; mv $OUT/cock_panel.json $OUT/cock_panel_red.json
ACC="#c8322a" $PY jetset.py $OUT cock_screens 2>&1 | grep -E "Traceback|rror" | grep -v CUEW || true; mv $OUT/cock_screens.jpg $OUT/cock_screens_red.jpg; mv $OUT/cock_screens.json $OUT/cock_screens_red.json
ACC="#2f6fb3" $PY jetset.py $OUT cock_pilot 2>&1 | grep -E "Traceback|rror" | grep -v CUEW || true; ACC="#2f6fb3" $PY jetset.py $OUT cock_panel 2>&1 | grep -E "Traceback|rror" | grep -v CUEW || true
for sh in "belly 50" "glide 40" "climb 5" "rival_ext 30" "air_belly 40" "air_glide 20"; do set -- $sh; $PY jetsky.py $OUT $1 still $2 2>&1 | grep -E "DONE|Traceback|rror" | grep -v CUEW || true; done
