#!/usr/bin/env bash
# Put the bucket-of-sand Short together after `tools/snd_post.py --seq <raw> <post> <shot>` has run for every shot:
# shots -> one row of pictures -> thumbnail (a frame of the video itself) -> Remotion (captions) -> voice + sfx -> thumbnail as the first 0.5 s -> quiet own music -> master + fine grain.
# usage: bash tools/snd_assemble.sh <post dir> <outdir>     (env SND=dir of tools/snd_sound.py, THUMB_T=voice time of the thumbnail frame, ZOOM X Y = its framing on 720x1280)
set -e
HERE="$(cd "$(dirname "$0")/.." && pwd)"; POST="$(realpath "$1")"; mkdir -p "$2"; OUT="$(realpath "$2")"; SND=${SND:-$OUT/snd}; FX="$HERE/engine/public/sndfx"; mkdir -p "$FX/seq"
[ -f "$SND/voice_sfx.wav" ] || python3 "$HERE/tools/snd_sound.py" "$SND"
python3 - "$POST" "$FX" "${THUMB_T:-25.2}" <<'P'
import os, sys, glob, shutil
post, fx, tt = sys.argv[1:4]; SHOTS = [("S1a", 0), ("S1b", 2.6), ("S2a", 5.9), ("S2b", 7.85), ("S2c", 9.05), ("S3", 11.3), ("S4", 16.4), ("S5", 20.0), ("S6a", 22.05), ("S6b", 23.8), ("S7a", 27.15), ("S7b", 30.15), ("S8", 32.6), ("S9a", 36.6), ("S9b", 39.15), ("S10", 43.7), ("S11", 48.4), ("S12", 51.75)]
[os.remove(f) for f in glob.glob(f"{fx}/seq/f*.jpg")]; held = 0
for n in range(1692):
    t = n / 30; name, t0 = [q for q in SHOTS if q[1] <= t + 1e-6][-1]; fs = f"{post}/{name}/f%04d.jpg"; j = round((t - t0) * 30)
    while not os.path.exists(fs % j) and j > 0: j -= 1; held += 1
    os.link(fs % j, f"{fx}/seq/f{n:04d}.jpg")
    if n == round(float(tt) * 30): shutil.copy(fs % j, f"{fx}/thumb.jpg")
print("pictures 1692, held", held)
P
cd "$HERE/engine"; R="--gl=swangle --log=error"
npx remotion still src/indexSnd.ts SandThumb "$OUT/thumbnail.jpg" --props="{\"zoom\":${ZOOM:-1},\"x\":${X:-0},\"y\":${Y:-0}}" --scale=1.5 --image-format=jpeg --jpeg-quality=94 $R
npx remotion render src/indexSnd.ts Sand "$OUT/raw.mp4" --scale=1.5 --concurrency=4 --crf=17 $R
cd "$OUT"
ffmpeg -loglevel error -y -i raw.mp4 -i "$SND/voice_sfx.wav" -map 0:v -map 1:a -c:v copy -af apad -c:a aac -b:a 192k -shortest voiced.mp4
bash "$HERE/tools/thumb_first.sh" voiced.mp4 thumbnail.jpg th.mp4
ffmpeg -loglevel error -y -i "$SND/music.wav" -af adelay=500:all=1 music05.wav
bash "$HERE/tools/add_music.sh" th.mp4 music05.wav mix.mp4 0.175 0
G=$(ffmpeg -hide_banner -nostats -i mix.mp4 -vn -af loudnorm=I=-15:print_format=json -f null - 2>&1 | python3 -c "import sys,json; t=sys.stdin.read(); d=json.loads(t[t.rindex('{'):t.rindex('}')+1]); print(round(-15.0-float(d['input_i']),2))")
ffmpeg -loglevel error -y -i mix.mp4 -vf "noise=c0s=4:c0f=t+u" -c:v libx264 -crf 17 -preset medium -pix_fmt yuv420p -af "volume=${G}dB,alimiter=limit=0.84:level=0" -ar 48000 -c:a aac -b:a 192k -movflags +faststart final.mp4
ffprobe -v error -show_entries format=duration,size -of csv=p=0 final.mp4; echo ASSEMBLED
