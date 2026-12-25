#!/usr/bin/env bash
# All backgrounds and train sprites of the ore-train Short. usage: ore_render.sh [outdir] [samples]   (BPY = python with bpy)
out="${1:-$(dirname "$0")/../engine/public/ore}"; out=$(mkdir -p "$out" && cd "$out" && pwd); cd "$(dirname "$0")"
exec "${BPY:-python3}" ore.py "$out" "${2:-24}" s_loco s_loco_hi s_diesel s_wagon s_wagon_e \
  slope twin yard_a yard_b diesel board speedo cab brake_cold brake_hot switch bike map
