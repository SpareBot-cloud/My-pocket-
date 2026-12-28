#!/usr/bin/env bash
# Put the kingfisher Short together after tools/king_seq_post.py has filled engine/public/kingfx/seq:
# thumbnail frame (a frame of the video itself) -> Remotion render -> voice + sfx -> thumbnail as the first 0.5 s -> music under the voice -> master + fine film grain.
# usage: bash tools/king_assemble.sh <outdir>      (env SND=dir from tools/king_sound.py, default <outdir>/snd; THUMB_T = story time of the thumbnail frame, default 1.4)
set -e
HERE="$(cd "$(dirname "$0")/.." && pwd)"; mkdir -p "$1"; OUT="$(realpath "$1")"; SND=${SND:-$OUT/snd}
[ -f "$SND/music.wav" ] || "${PY:-python3}" "$HERE/tools/king_sound.py" "$SND"
cd "$HERE/engine"
npx remotion still src/indexKing.ts KingPick "$HERE/engine/public/kingfx/thumb.jpg" --props="{\"times\":[${THUMB_T:-1.4}],\"seq\":true,\"noCaps\":true}" --scale=1.5 --gl=swangle --image-format=jpeg --jpeg-quality=94 --log=error
npx remotion still src/indexKing.ts KingThumb "$OUT/thumbnail.jpg" --scale=1.5 --gl=swangle --image-format=jpeg --jpeg-quality=94 --log=error
npx remotion render src/indexKing.ts King "$OUT/raw.mp4" --scale=1.5 --concurrency=4 --crf=17 --log=error
cd "$OUT"
ffmpeg -loglevel error -y -i raw.mp4 -i "$SND/voice_sfx.wav" -map 0:v -map 1:a -c:v copy -af apad -c:a aac -b:a 192k -shortest voiced.mp4
bash "$HERE/tools/thumb_first.sh" voiced.mp4 thumbnail.jpg th.mp4
bash "$HERE/tools/add_music.sh" th.mp4 "$SND/music.wav" mix.mp4 0.175
# film grain: faint, changing every frame, brightness only
ffmpeg -loglevel error -y -i mix.mp4 -vf "noise=c0s=5:c0f=t+u" -c:v libx264 -crf 17 -preset medium -pix_fmt yuv420p -af "volume=5dB,alimiter=limit=0.9" -c:a aac -b:a 192k -movflags +faststart final.mp4
ffprobe -v error -show_entries format=duration,size -of csv=p=0 final.mp4
echo ASSEMBLED
