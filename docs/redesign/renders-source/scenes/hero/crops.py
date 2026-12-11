"""Simulate the hero's object-fit: cover crops (sections/pb-hero.liquid + section-pb-hero.css):
desktop image: 960 px viewport -> 480x760 (0.63:1); 1440 -> 720x760 (0.95:1); 1920 -> 960x760
(1.26:1); tablet 750-959 px -> full width x 560 (1.34-1.71:1).  mobile image (<=749 px):
width x 400 (0.9:1 at 360 px ... 1.87:1 at 749 px).  og: as delivered, plus a centre-square.
Usage: crops.py <out.png> <desktop.png> <mobile.png> <og.png>"""
import sys
from PIL import Image, ImageDraw


def cover(im, ar, h=300):
    w0, h0 = im.size
    if w0 / h0 > ar:
        cw, ch = h0 * ar, h0
    else:
        cw, ch = w0, w0 / ar
    x0, y0 = (w0 - cw) / 2, (h0 - ch) / 2
    return im.resize((round(h * ar), h), Image.LANCZOS, box=(x0, y0, x0 + cw, y0 + ch))


out, dsk, mob, og = sys.argv[1:5]
D, M, O = (Image.open(p).convert('RGB') for p in (dsk, mob, og))
rows = [[cover(D, a) for a in (480 / 760, 720 / 760, 960 / 760, 800 / 560, 959 / 560)],
        [cover(M, a) for a in (360 / 400, 390 / 400, 430 / 400, 600 / 400, 749 / 400)],
        [cover(O, 1200 / 630), cover(O, 1.0)]]
W = max(sum(i.width + 8 for i in r) for r in rows)
sheet = Image.new('RGB', (W, 3 * 308), (70, 70, 70))
for k, r in enumerate(rows):
    x = 0
    for i in r:
        sheet.paste(i, (x, k * 308)); x += i.width + 8
sheet.save(out)
