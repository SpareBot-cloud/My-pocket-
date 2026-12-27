#!/bin/bash
# contact sheet of the ice-road Short at given seconds: tools/ice_sheet.sh <out.jpg> <cols> <t1,t2,...> [seq]   (seq = use the rendered sequences)
cd "$(dirname "$0")/../engine"; O=$(realpath -m "$1"); C=$2; T=$3; N=$(tr ',' '\n' <<<"$T" | wc -l); D=$(mktemp -d /tmp/icepickXXXXXX); S=$([ "$4" = seq ] && echo true || echo false)
npx remotion render src/indexIce.ts IcePick $D --sequence --image-format=jpeg --frames=0-$((N-1)) --props="{\"times\":[$T],\"seq\":$S}" --concurrency=4 2>&1 | grep -iE "error|not found|404" | head
python3 -I - "$D" "$O" "$C" "$T" <<'PY'
import sys,glob
from PIL import Image,ImageDraw
d,o,c,t=sys.argv[1:]; c=int(c); fs=sorted(glob.glob(d+"/*.jpeg")); t=t.split(","); w,h=360,640; r=-(-len(fs)//c); s=Image.new("RGB",(c*w,r*h))
for i,f in enumerate(fs):
    im=Image.open(f).resize((w,h)); ImageDraw.Draw(im).text((8,8),t[i],fill=(255,255,0),stroke_width=2,stroke_fill=(0,0,0),font_size=22); s.paste(im,((i%c)*w,(i//c)*h))
s.save(o,quality=88)
PY
rm -r "$D"
