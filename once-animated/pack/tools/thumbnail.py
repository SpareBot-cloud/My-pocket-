#!/usr/bin/env python3
"""thumbnail.py <frame.png> <out.jpg> "TOP LINE" ["BOTTOM LINE"] [--accent #ffd23a]
Makes a 1080x1920 (9:16) thumbnail from a caption-free still (render it with --props '{"nocap":true}' --scale=1.5):
punchy grade + vignette, big Inter Black text with thick black stroke (top line in accent colour, bottom in white)."""
import sys, textwrap
from PIL import Image, ImageDraw, ImageFont, ImageEnhance, ImageFilter
a = [x for x in sys.argv[1:] if not x.startswith('--')]; accent = '#ffd23a'
if '--accent' in sys.argv: accent = sys.argv[sys.argv.index('--accent') + 1]; a.remove(accent)
src, out, top = a[0], a[1], a[2]; bot = a[3] if len(a) > 3 else ''
im = Image.open(src).convert('RGB').resize((1080, 1920), Image.LANCZOS)
im = ImageEnhance.Color(im).enhance(1.3); im = ImageEnhance.Contrast(im).enhance(1.1)
W, H = im.size
v = Image.new('L', (W, H), 0); dv = ImageDraw.Draw(v); dv.ellipse((-W * 0.35, -H * 0.15, W * 1.35, H * 1.15), fill=255); v = v.filter(ImageFilter.GaussianBlur(160))
im = Image.composite(im, Image.new('RGB', (W, H), (8, 6, 20)), v)
d = ImageDraw.Draw(im); F = '/usr/share/fonts/opentype/inter/Inter-Black.otf'
def block(txt, y0, color, size, anchor_bottom=False):
    lines = textwrap.wrap(txt.upper(), 13)
    while size > 40 and max(d.textlength(l, font=ImageFont.truetype(F, size)) for l in lines) > W - 90: size -= 4  # fit width
    f = ImageFont.truetype(F, size); lh = int(size * 1.05); hgt = lh * len(lines)
    y = y0 - hgt if anchor_bottom else y0
    for l in lines:
        w = d.textlength(l, font=f); x = (W - w) / 2
        d.text((x + 8, y + 12), l, font=f, fill=(0, 0, 0), stroke_width=22, stroke_fill=(0, 0, 0))
        d.text((x, y), l, font=f, fill=color, stroke_width=18, stroke_fill=(0, 0, 0)); y += lh
block(top, 110, accent, 150)
if bot: block(bot, H - 120, 'white', 120, anchor_bottom=True)
im.save(out, quality=92); print('thumbnail', out, im.size)
