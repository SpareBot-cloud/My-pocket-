#!/bin/bash
# one good Blender still per shot of the Turbinia Short (the key frames): tools/boat_keys.sh <outdir>   (env PCT SMP MB, KEYS="shot time;...")
# then tools/boat_keys_post.py <outdir> grades them into engine/public/boatfx/<name>.jpg (what the BoatPick stills use) and gathers the camera JSONs
cd "$(dirname "$0")/../blender-bg"; OUT=${1:-/tmp/bkeys}; export PCT=${PCT:-75} SMP=${SMP:-14} MB=${MB:-2}; PY=${PY:-/tmp/venv/bin/bpy/bin/python}
[ -x "$PY" ] || PY=/tmp/venv/bpy/bin/python
IFS=';' read -ra L <<<"${KEYS:-A 1.6;B 5.0;C 9.5;D1 13.0;D2 13.7;E 17.6;F 20.5;G1 22.5;G 23.8;H 25.2;I 27.2;I 29.0;J 30.5}"
for k in "${L[@]}"; do set -- $OUT $k
  case $2 in C) S=boatbay.py;; E|G1) S=boatunder.py;; F) S=boatwork.py;; H) S=boatbridge.py;; I) S=boatlaunch.py;; *) S=boatshots.py;; esac
  $PY $S $1 $2 $3 2>&1 | grep -E "Traceback|rror|DONE" | grep -v CUEW | tail -2
done
