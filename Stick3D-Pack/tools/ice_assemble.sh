#!/usr/bin/env bash
# Put the frozen-lake Short together after the Blender frames and stills are in engine/public/icefx:
# Remotion render -> voice + sfx -> thumbnail as the first 0.5 s -> music under the voice -> master + fine film grain.
# usage: bash tools/ice_assemble.sh <outdir> <thumb.jpg>      (needs /tmp/ice/snd from tools/ice_sound.py)
set -e
HERE="$(cd "$(dirname "$0")/.." && pwd)"; OUT=$1; TH=$(realpath "$2"); SND=${SND:-/tmp/ice/snd}; mkdir -p "$OUT"
(cd "$HERE/engine" && npx remotion render src/indexIce.ts IceRoad "$OUT/raw.mp4" --scale=1.5 --concurrency=4 --crf=17 --log=error)
cd "$OUT"
ffmpeg -loglevel error -y -i raw.mp4 -i "$SND/voice_sfx.wav" -map 0:v -map 1:a -c:v copy -af apad -c:a aac -b:a 192k -shortest voiced.mp4
bash "$HERE/tools/thumb_first.sh" voiced.mp4 "$TH" th.mp4
bash "$HERE/tools/add_music.sh" th.mp4 "$SND/music.wav" mix.mp4 0.175
# film grain: faint, changing every frame, brightness only
ffmpeg -loglevel error -y -i mix.mp4 -vf "noise=c0s=5:c0f=t+u" -c:v libx264 -crf 17 -preset medium -pix_fmt yuv420p -af "volume=5dB,alimiter=limit=0.9" -c:a aac -b:a 192k -movflags +faststart final.mp4
ffprobe -v error -show_entries format=duration,size -of csv=p=0 final.mp4
echo ASSEMBLED
