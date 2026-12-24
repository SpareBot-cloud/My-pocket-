#!/usr/bin/env bash
# All backgrounds of the bridge V1.1 video. usage: bridge_render.sh [outdir] [samples]   (BPY = python with bpy)
cd "$(dirname "$0")"
exec "${BPY:-python3}" bridge.py "${1:-../engine/public/br_bl}" "${2:-24}" k1:day:all:k1_day \
  w1:day:bg:w1_day_bg w1:day:twH:w1_day_twH w2:day:bg:w2_day_bg w2:day:twH:w2_day_twH w2:day:twR:w2_day_twR \
  k2:day:all:k2_day k2:day:fg:k2_day_fg m:day:all:m_day b1:day:all:b1_day \
  w1:gale:bg:w1_gale_bg w1:gale:twH:w1_gale_twH w2:gale:bg:w2_gale_bg w2:gale:twH:w2_gale_twH w2:gale:twR:w2_gale_twR \
  w3:gale:bg:w3_gale_bg w3:gale:twH:w3_gale_twH b1:gale:all:b1_gale b1:night:all:b1_night \
  b2:gale:all:b2_gale b2:gale:link:b2_gale_link b2:gale:nolink:b2_gale_nolink cb:day:all:cb_day \
  w4:dawn:bg:w4_dawn_bg w4:dawn:twH:w4_dawn_twH l1:dawn:all:l1_dawn l1:dawn:launch:l1_dawn_launch
