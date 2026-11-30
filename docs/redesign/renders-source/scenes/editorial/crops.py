"""Simulate how the theme shows the editorial stand-ins (pb-editorial-banner):
desktop: aspect-ratio 21/9, uncropped.  mobile (< 750 px): 440 px tall, object-fit: cover, so the
4:5 image is cropped to the frame's aspect, from ~0.78:1 (390 px phone) to ~1.6:1 (749 px).
Usage: crops.py [drafts|final]  ->  out/editorial/tests/crops.png"""
import sys, os
from PIL import Image, ImageDraw
R = '/tmp/claude-0/-home-user-parkdalebrass-revamp/e54d4393-a275-5163-bee1-b666adb65d3b/scratchpad/render'
OUT = os.path.join(R, 'out', 'editorial')
which = sys.argv[1] if len(sys.argv) > 1 else 'drafts'
if which == 'final':
    d = os.path.join(OUT, 'pb-standin-editorial-desktop.jpg')
    m = os.path.join(OUT, 'pb-standin-editorial-mobile.jpg')
else:
    d = os.path.join(OUT, 'drafts', 'pb-standin-editorial-desktop-draft.png')
    m = os.path.join(OUT, 'drafts', 'pb-standin-editorial-mobile-draft.png')


def cover(im, w, h):
    sw, sh = im.size
    s = max(w / sw, h / sh)
    cw, ch = w / s, h / s
    x0, y0 = (sw - cw) / 2, (sh - ch) / 2
    return im.resize((w, h), Image.LANCZOS, box=(x0, y0, x0 + cw, y0 + ch))


D = Image.open(d).convert('RGB')
M = Image.open(m).convert('RGB')
H = 300
tiles = [('desktop 21:9 (1306 px wide)', cover(D, 700, 300)),
         ('mobile 360 px (328x440)', cover(M, int(H * 328 / 440), H)),
         ('mobile 430 px (398x440)', cover(M, int(H * 398 / 440), H)),
         ('mobile 749 px (701x440)', cover(M, int(H * 701 / 440), H))]
W = sum(t.width for _, t in tiles) + 20 * (len(tiles) + 1)
sheet = Image.new('RGB', (W, H + 50), (18, 18, 17))
dr = ImageDraw.Draw(sheet)
x = 20
for name, t in tiles:
    sheet.paste(t, (x, 30))
    # centre-third guides on the desktop tile
    if name.startswith('desktop'):
        for f in (1 / 3, 2 / 3):
            dr.line([(x + t.width * f, 30), (x + t.width * f, 30 + t.height)], fill=(90, 90, 90))
    dr.text((x, 8), name, fill=(200, 190, 170))
    x += t.width + 20
p = os.path.join(OUT, 'tests', 'crops.png')
sheet.save(p)
print(p)
