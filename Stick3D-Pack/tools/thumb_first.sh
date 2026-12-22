#!/usr/bin/env bash
# Put the thumbnail on screen for the first 0.5 s of the video (owner rule: EVERY video).
# The voice is delayed by the same 0.5 s, so voice and picture stay in sync.
# usage: bash tools/thumb_first.sh <voiced.mp4> <thumbnail.jpg (1080x1920)> <out.mp4>
# Run BEFORE tools/add_music.sh, so the music also plays under the thumbnail.
set -e; IN=$1; TH=$2; OUT=$3
ffmpeg -loglevel error -y -loop 1 -framerate 30 -t 0.5 -i "$TH" -i "$IN" -filter_complex "[0:v]scale=1080:1920:in_range=full:out_range=tv,format=yuv420p,setsar=1[a];[1:v]format=yuv420p,setsar=1[b];[a][b]concat=n=2:v=1:a=0[v];[1:a]adelay=500:all=1[au]" -map "[v]" -map "[au]" -r 30 -c:v libx264 -crf 17 -preset medium -c:a aac -b:a 192k "$OUT"
