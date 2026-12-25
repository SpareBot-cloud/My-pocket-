#!/bin/bash
# usage: ore3d_render.sh <outdir> a b c   -- background still, anchors and train frames for each 3D sequence
set -e
mkdir -p "$1"; out=$(cd "$1" && pwd); shift; cd "$(dirname "$0")"; py=${BPY:-/home/user/bpyenv/bin/python}
for s in "$@"; do
  [ -f "$out/$s.jpg" ] || PCT=150 SMP=32 "$py" ore3d.py "$out" "$s" bg | grep DONE
  PCT=112 SMP=10 "$py" ore3d.py "$out" "$s" fg | grep DONE
done
