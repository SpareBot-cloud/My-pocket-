#!/usr/bin/env bash
# Put the one dollar counterfeiter Short together after tools/dol_post.py has filled engine/public/dolfx/seq:
# thumbnail (a frame of the video itself) -> Remotion render -> voice + sfx -> thumbnail as the first 0.5 s -> quiet no-credit music -> master + fine grain.
# usage: bash tools/dol_assemble.sh <outdir>     (env SND=dir of tools/dol_sound.py, MUSIC=mp3, MUSIC_SS=start second, THUMB_T=story time of the thumbnail frame)
set -e
HERE="$(cd "$(dirname "$0")/.." && pwd)"; mkdir -p "$1"; OUT="$(realpath "$1")"; SND=${SND:-$OUT/snd}; MUSIC=${MUSIC:-/mnt/project-files/music/deliberate-concealment-no-credit.mp3}
[ -f "$SND/voice_sfx.wav" ] || python3 "$HERE/tools/dol_sound.py" "$SND"
cd "$HERE/engine"; R="--gl=swangle --log=error"
npx remotion still src/indexDol.ts DolPick "$HERE/engine/public/dolfx/thumb.jpg" --props="{\"times\":[${THUMB_T:-2.0}],\"noCaps\":true,\"noTitles\":true}" --scale=1.5 --image-format=jpeg --jpeg-quality=94 $R
npx remotion still src/indexDol.ts DolThumb "$OUT/thumbnail.jpg" --scale=1.5 --image-format=jpeg --jpeg-quality=94 $R
npx remotion render src/indexDol.ts Dollar "$OUT/raw.mp4" --scale=1.5 --concurrency=4 --crf=17 $R
cd "$OUT"
ffmpeg -loglevel error -y -i raw.mp4 -i "$SND/voice_sfx.wav" -map 0:v -map 1:a -c:v copy -af apad -c:a aac -b:a 192k -shortest voiced.mp4
bash "$HERE/tools/thumb_first.sh" voiced.mp4 thumbnail.jpg th.mp4
bash "$HERE/tools/add_music.sh" th.mp4 "$MUSIC" mix.mp4 0.175 "${MUSIC_SS:-47}"
G=$(ffmpeg -hide_banner -nostats -i mix.mp4 -vn -af loudnorm=I=-15:print_format=json -f null - 2>&1 | python3 -c "import sys,json; t=sys.stdin.read(); d=json.loads(t[t.rindex('{'):t.rindex('}')+1]); print(round(-15.0-float(d['input_i']),2))")
ffmpeg -loglevel error -y -i mix.mp4 -vf "noise=c0s=4:c0f=t+u" -c:v libx264 -crf 17 -preset medium -pix_fmt yuv420p -af "volume=${G}dB,alimiter=limit=0.84:level=0" -ar 48000 -c:a aac -b:a 192k -movflags +faststart final.mp4
ffprobe -v error -show_entries format=duration,size -of csv=p=0 final.mp4; echo ASSEMBLED
