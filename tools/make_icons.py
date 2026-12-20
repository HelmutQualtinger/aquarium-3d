#!/usr/bin/env python3
"""Build PWA + macOS icons from a square-ish screenshot: python3 tools/make_icons.py screenshots/icon_src.png"""
import sys
from PIL import Image, ImageDraw, ImageFilter
src = Image.open(sys.argv[1]).convert('RGB')
sq = src.crop((60, 40, 880, 860)).resize((1024, 1024), Image.Resampling.LANCZOS)
# full-bleed (maskable / apple-touch)
for n in (192, 512):
    sq.resize((n, n), Image.Resampling.LANCZOS).save(f'icons/icon-maskable-{n}.png')
sq.resize((180, 180), Image.Resampling.LANCZOS).save('icons/apple-touch-icon.png')
# rounded "squircle-ish" tile with transparent margin (macOS style, also PWA "any")
def tile(size):
    big = 1024; m = int(big * 0.09); r = int(big * 0.2)
    canvas = Image.new('RGBA', (big, big), (0, 0, 0, 0))
    inner = sq.resize((big - 2 * m, big - 2 * m), Image.Resampling.LANCZOS)
    mask = Image.new('L', inner.size, 0); ImageDraw.Draw(mask).rounded_rectangle((0, 0, *inner.size), r, fill=255)
    canvas.paste(inner, (m, m), mask)
    # thin glass rim
    ImageDraw.Draw(canvas).rounded_rectangle((m, m, big - m - 1, big - m - 1), r, outline=(170, 215, 230, 150), width=6)
    return canvas.resize((size, size), Image.Resampling.LANCZOS)
for n in (192, 512, 1024):
    tile(n).save(f'icons/icon-{n}.png')
print('ok')
