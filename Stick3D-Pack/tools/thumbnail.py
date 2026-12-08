"""usage: thumbnail.py <still.png> <out.jpg> <TOP1> <TOP2> <BOTTOM1> <BOTTOM2-in-red-pill> [arrowX arrowY]
Still: `npx remotion still <Comp> f.png --frame=N --scale=1.5 --props='{"noCaps":true}'` (no captions). 1080x1920 Shorts thumbnail."""
import sys
from PIL import Image, ImageDraw, ImageFont, ImageEnhance
src, out, T1, T2, B1, B2 = sys.argv[1:7]; ax, ay = (int(sys.argv[7]), int(sys.argv[8])) if len(sys.argv) > 8 else (300, 560)
im = Image.open(src).convert("RGB").resize((1080, 1920))
im = ImageEnhance.Color(im).enhance(1.25); im = ImageEnhance.Contrast(im).enhance(1.08)
# zoom toward box + buyer (upper-middle area)
W, H = im.size; z = 1.18; cw, ch = int(W / z), int(H / z); x0, y0 = int((W - cw) * 0.45), int((H - ch) * 0.35)
im = im.crop((x0, y0, x0 + cw, y0 + ch)).resize((W, H))
d = ImageDraw.Draw(im)
F = "/usr/share/fonts/opentype/inter/Inter-Black.otf"
def text(y, s, size, fill, bg=None):
    f = ImageFont.truetype(F, size); w = d.textlength(s, font=f); x = (W - w) / 2
    if bg: d.rounded_rectangle((x - 30, y - 18, x + w + 30, y + size + 26), 28, fill=bg, outline="black", width=8)
    d.text((x, y), s, font=f, fill=fill, stroke_width=0 if bg else 14, stroke_fill="black")
text(90, T1, 120, "white"); text(235, T2, 116, "#ffd23a")
text(1480, B1, 104, "white"); text(1610, B2, 92, "white", bg="#e0182d")
# red arrow at the box
d.line((ax, ay, ax, ay + 170), fill="black", width=46); d.polygon([(ax - 80, ay + 140), (ax + 80, ay + 140), (ax, ay + 260)], fill="black")
d.line((ax, ay + 6, ax, ay + 164), fill="#ff2a3d", width=30); d.polygon([(ax - 60, ay + 152), (ax + 60, ay + 152), (ax, ay + 236)], fill="#ff2a3d")
im.save(out, quality=92)
