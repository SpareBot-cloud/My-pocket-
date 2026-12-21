#!/usr/bin/env bash
# Add quiet background music under the voice (ducks when the voice speaks, fades in/out).
# usage: bash tools/add_music.sh <in.mp4> <music.mp3> <out.mp4> [volume=0.3] [musicStartSec=0]
# Music must be free for YouTube/Facebook (e.g. Kevin MacLeod, incompetech.com, CC BY 4.0: put the credit in the description).
set -e; IN=$1; MU=$2; OUT=$3; VOL=${4:-0.3}; SS=${5:-0}
D=$(ffprobe -v error -show_entries format=duration -of csv=p=0 "$IN"); FO=$(echo "$D - 1.7" | bc)
ffmpeg -loglevel error -y -i "$IN" -ss "$SS" -i "$MU" -filter_complex "[1:a]atrim=0:$D,asetpts=N/SR/TB,volume=$VOL,afade=t=in:d=0.6,afade=t=out:st=$FO:d=1.7,aformat=sample_rates=48000:channel_layouts=stereo[m];[0:a]aformat=sample_rates=48000:channel_layouts=stereo,asplit[v1][v2];[m][v2]sidechaincompress=threshold=0.03:ratio=3:attack=20:release=400[md];[v1][md]amix=inputs=2:duration=first:normalize=0[a]" -map 0:v -map "[a]" -c:v copy -c:a aac -b:a 192k "$OUT"
