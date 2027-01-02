#!/usr/bin/env bash
# Put the Plimsoll line Short together after tools/pli_scenes.py has filled engine/public/plifx/seq:
# thumbnail (a frame of the video itself + title) -> Remotion render -> voice + sfx -> thumbnail as the first 0.5 s -> own music -> master + fine grain.
# usage: bash tools/pli_assemble.sh <outdir>     (env SND=dir of tools/pli_sound.py, THUMB_F=number of the thumbnail frame)
set -e
HERE="$(cd "$(dirname "$0")/.." && pwd)"; mkdir -p "$1"; OUT="$(realpath "$1")"; SND=${SND:-$OUT/snd}
[ -f "$SND/voice_sfx.wav" ] || python3 "$HERE/tools/pli_sound.py" "$SND"
cd "$HERE/engine"; R="--gl=swangle --log=error"; cp "public/plifx/seq/f${THUMB_F:-0048}.jpg" public/plifx/thumb.jpg
npx remotion still src/indexPli.ts PliThumb "$OUT/thumbnail.jpg" --scale=1.5 --image-format=jpeg --jpeg-quality=94 $R
[ -n "$SKIP_RENDER" ] || npx remotion render src/indexPli.ts Plimsoll "$OUT/raw.mp4" --scale=1.5 --concurrency=4 --jpeg-quality=95 --crf=17 $R
cd "$OUT"
ffmpeg -loglevel error -y -i raw.mp4 -i "$SND/voice_sfx.wav" -map 0:v -map 1:a -c:v copy -af apad -c:a aac -b:a 192k -shortest voiced.mp4
bash "$HERE/tools/thumb_first.sh" voiced.mp4 thumbnail.jpg th.mp4
ffmpeg -loglevel error -y -i "$SND/music.wav" -af adelay=500:all=1 music05.wav
bash "$HERE/tools/add_music.sh" th.mp4 music05.wav mix.mp4 0.175 0   # shifted by the 0.5 s thumbnail; silent for the stamp
G=$(ffmpeg -hide_banner -nostats -i mix.mp4 -vn -af loudnorm=I=-15:print_format=json -f null - 2>&1 | python3 -c "import sys,json; t=sys.stdin.read(); d=json.loads(t[t.rindex('{'):t.rindex('}')+1]); print(round(-15.0-float(d['input_i']),2))")
ffmpeg -loglevel error -y -i mix.mp4 -vf "noise=c0s=4:c0f=t+u" -c:v libx264 -crf 17 -preset medium -pix_fmt yuv420p -af "volume=${G}dB,alimiter=limit=0.84:level=0" -ar 48000 -c:a aac -b:a 192k -movflags +faststart final.mp4
ffprobe -v error -show_entries format=duration,size -of csv=p=0 final.mp4; echo ASSEMBLED
