#!/bin/bash
# render the jet-windmill ground sets + one key still of every sky shot: tools/jet_stills.sh <outdir>   (env PCT, SMP, SHOTS; skips files that exist)
cd "$(dirname "$0")/../blender-bg"; OUT=${1:-/tmp/pv}; export PCT=${PCT:-100} SMP=${SMP:-20}; PY=${PY:-/home/user/bpyenv/bin/python}; mkdir -p $OUT
run() { "$@" 2>&1 | grep -E "DONE|Traceback|rror" | grep -v CUEW || true; }
for s in ${SHOTS:-hangar_c hangar_a hangar_e hangar_d ramp ramp_b ramp_air hill desk cock_pilot cock_panel cock_pilot_red cock_panel_red belly:50 glide:40 climb:20 rival_ext:36 air_belly:40 air_glide:20}; do
  case $s in
    *:*) f=$(printf "%s_%03d.jpg" ${s%%:*} ${s##*:}); [ -e $OUT/$f ] || run $PY jetsky.py $OUT ${s%%:*} still ${s##*:};;
    *_red) [ -e $OUT/$s.jpg ] && continue; b=${s%_red}; mkdir -p $OUT/red; ACC="#c8322a" run $PY jetset.py $OUT/red $b; mv $OUT/red/$b.jpg $OUT/$s.jpg; mv $OUT/red/$b.json $OUT/$s.json;;
    hangar_a) run $PY jetset.py $OUT $s seq;;
    *) [ -e $OUT/$s.jpg ] || TAPE=1 run $PY jetset.py $OUT $s;;
  esac
done
