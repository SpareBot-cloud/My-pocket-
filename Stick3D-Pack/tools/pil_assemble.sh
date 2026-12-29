#!/usr/bin/env bash
# Put the mountain rack-railway Short together after tools/pil_seq_post.py has filled engine/public/pilfx/seq:
# thumbnail frame (a frame of the video itself) -> Remotion render -> voice + sfx -> thumbnail as the first 0.5 s -> music under the voice -> master + fine film grain.
# usage: bash tools/pil_assemble.sh <outdir>      (env SND=dir from tools/pil_sound.py, default <outdir>/snd; THUMB_T = story time of the thumbnail frame, default 0.9)
set -e
HERE="$(cd "$(dirname "$0")/.." && pwd)"; mkdir -p "$1"; OUT="$(realpath "$1")"; SND=${SND:-$OUT/snd}
[ -f "$SND/music.wav" ] || "${PY:-python3}" "$HERE/tools/pil_sound.py" "$SND"
cd "$HERE/engine"
npx remotion still src/indexPil.ts PilPick "$HERE/engine/public/pilfx/thumb.jpg" --props="{\"times\":[${THUMB_T:-0.9}],\"seq\":true,\"noCaps\":true}" --scale=1.5 --gl=swangle --image-format=jpeg --jpeg-quality=94 --log=error
npx remotion still src/indexPil.ts PilThumb "$OUT/thumbnail.jpg" --scale=1.5 --gl=swangle --image-format=jpeg --jpeg-quality=94 --log=error
npx remotion render src/indexPil.ts Pilatus "$OUT/raw.mp4" --scale=1.5 --concurrency=4 --crf=17 --log=error
cd "$OUT"
ffmpeg -loglevel error -y -i raw.mp4 -i "$SND/voice_sfx.wav" -map 0:v -map 1:a -c:v copy -af apad -c:a aac -b:a 192k -shortest voiced.mp4
bash "$HERE/tools/thumb_first.sh" voiced.mp4 thumbnail.jpg th.mp4
bash "$HERE/tools/add_music.sh" th.mp4 "$SND/music.wav" mix.mp4 0.175
# film grain: faint, changing every frame, brightness only
ffmpeg -loglevel error -y -i mix.mp4 -vf "noise=c0s=5:c0f=t+u" -c:v libx264 -crf 17 -preset medium -pix_fmt yuv420p -af "volume=5dB,alimiter=limit=0.9" -c:a aac -b:a 192k -movflags +faststart final.mp4
ffprobe -v error -show_entries format=duration,size -of csv=p=0 final.mp4
echo ASSEMBLED
