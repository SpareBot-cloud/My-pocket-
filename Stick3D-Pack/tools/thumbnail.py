"""usage: thumbnail.py <still.png> <out.jpg> <TOP1> <TOP2> <BOTTOM1> <BOTTOM2-in-red-pill> [arrowX arrowY]
Still: `npx remotion still <Comp> f.png --frame=N --scale=1.5 --props='{"noCaps":true}'` (no captions). 1080x1920 Shorts thumbnail."""
import sys, os
from PIL import Image, ImageDraw, ImageFont, ImageEnhance
src, out, T1, T2, B1, B2 = sys.argv[1:7]; ax, ay = (int(sys.argv[7]), int(sys.argv[8])) if len(sys.argv) > 8 else (300, 640)
im = Image.open(src).convert("RGB").resize((1080, 1920))
im = ImageEnhance.Color(im).enhance(1.25); im = ImageEnhance.Contrast(im).enhance(1.08)
# zoom toward box + buyer (upper-middle area)
W, H = im.size; z = float(os.environ.get('THUMB_ZOOM', 1.18)); fx, fy = float(os.environ.get('THUMB_CX', 0.45)), float(os.environ.get('THUMB_CY', 0.35)); cw, ch = int(W / z), int(H / z); x0, y0 = int((W - cw) * fx), int((H - ch) * fy)
im = im.crop((x0, y0, x0 + cw, y0 + ch)).resize((W, H))
d = ImageDraw.Draw(im)
F = "/usr/share/fonts/opentype/inter/Inter-Black.otf"
def text(y, s, size, fill, bg=None):
    f = ImageFont.truetype(F, size); w = d.textlength(s, font=f); x = (W - w) / 2
    if bg: d.rounded_rectangle((x - 30, y - 18, x + w + 30, y + size + 26), 28, fill=bg, outline="black", width=8)
    d.text((x, y), s, font=f, fill=fill, stroke_width=0 if bg else 14, stroke_fill="black")
# SAFE AREA: the YouTube channel grid crops ~8% off the top and bottom of a Short thumbnail and lays the view count
# over the bottom ~15%. Keep all text between y=240 and y=1500 (of 1920) or it gets cut / covered.
text(250, T1, 116, "white"); text(390, T2, 112, "#ffd23a")
text(1230, B1, 100, "white"); text(1360, B2, 90, "white", bg="#e0182d")
# red arrow at the box
d.line((ax, ay, ax, ay + 170), fill="black", width=46); d.polygon([(ax - 80, ay + 140), (ax + 80, ay + 140), (ax, ay + 260)], fill="black")
d.line((ax, ay + 6, ax, ay + 164), fill="#ff2a3d", width=30); d.polygon([(ax - 60, ay + 152), (ax + 60, ay + 152), (ax, ay + 236)], fill="#ff2a3d")
im.save(out, quality=92)
