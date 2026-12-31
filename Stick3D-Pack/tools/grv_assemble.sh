#!/usr/bin/env bash
# Put the gravel-vs-concrete railroad Short together after tools/grv_post.py has filled engine/public/grvfx/seq:
# thumbnail frame (a frame of the video itself) -> Remotion render -> voice + sfx -> thumbnail as the first 0.5 s -> music under the voice -> master + fine film grain.
# usage: bash tools/grv_assemble.sh <outdir>      (env SND=dir from tools/grv_sound.py, default <outdir>/snd; THUMB_T = story time of the thumbnail frame, default 1.75)
set -e
HERE="$(cd "$(dirname "$0")/.." && pwd)"; mkdir -p "$1"; OUT="$(realpath "$1")"; SND=${SND:-$OUT/snd}
[ -f "$SND/music.wav" ] || "${PY:-python3}" "$HERE/tools/grv_sound.py" "$SND"
cd "$HERE/engine"
npx remotion still src/indexGrv.ts GravPick "$HERE/engine/public/grvfx/thumb.jpg" --props="{\"times\":[${THUMB_T:-1.75}],\"noCaps\":true}" --scale=1.5 --gl=swangle --image-format=jpeg --jpeg-quality=94 --log=error
npx remotion still src/indexGrv.ts GravThumb "$OUT/thumbnail.jpg" --scale=1.5 --gl=swangle --image-format=jpeg --jpeg-quality=94 --log=error
npx remotion render src/indexGrv.ts Gravel "$OUT/raw.mp4" --scale=1.5 --concurrency=4 --crf=17 --log=error
cd "$OUT"
ffmpeg -loglevel error -y -i raw.mp4 -i "$SND/voice_sfx.wav" -map 0:v -map 1:a -c:v copy -af apad -c:a aac -b:a 192k -shortest voiced.mp4
bash "$HERE/tools/thumb_first.sh" voiced.mp4 thumbnail.jpg th.mp4
bash "$HERE/tools/add_music.sh" th.mp4 "$SND/music.wav" mix.mp4 0.22
# master: static gain to -15 LUFS integrated (measured with loudnorm) and a true-peak limiter at -1.5 dBFS (alimiter level=0: no auto-level), then faint film grain (brightness only)
G=$(ffmpeg -hide_banner -nostats -i mix.mp4 -vn -af loudnorm=I=-15:print_format=json -f null - 2>&1 | python3 -c "import sys,json; t=sys.stdin.read(); d=json.loads(t[t.rindex('{'):t.rindex('}')+1]); print(round(-15.0-float(d['input_i']),2))")
ffmpeg -loglevel error -y -i mix.mp4 -vf "noise=c0s=5:c0f=t+u" -c:v libx264 -crf 17 -preset medium -pix_fmt yuv420p -af "volume=${G}dB,alimiter=limit=0.84:level=0" -ar 48000 -c:a aac -b:a 192k -movflags +faststart final.mp4
ffprobe -v error -show_entries format=duration,size -of csv=p=0 final.mp4
echo ASSEMBLED
