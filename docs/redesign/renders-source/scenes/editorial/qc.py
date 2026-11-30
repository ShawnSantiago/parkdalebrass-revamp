"""QC for the editorial finals.
usage: qc.py desktop|mobile
Writes to out/editorial/final/qc/: downscale moire sheet (Lanczos to each listed width; a denim
patch from each shown at 2x nearest so aliasing is visible), 100% detail crops, and prints size,
bytes, exposure/colour metrics."""
import sys, os, colorsys
import numpy as np
from PIL import Image

R = '/tmp/claude-0/-home-user-parkdalebrass-revamp/e54d4393-a275-5163-bee1-b666adb65d3b/scratchpad/render'
sys.path.insert(0, os.path.join(R, 'scenes', 'editorial'))
import metrics

FIN = os.path.join(R, 'out', 'editorial', 'final')
QC = os.path.join(FIN, 'qc')
os.makedirs(QC, exist_ok=True)
v = sys.argv[1]
jpg = os.path.join(FIN, 'pb-standin-editorial-%s.jpg' % v)
im = Image.open(jpg)
print('%s  %dx%d  %s  %d bytes  mode %s  icc %s' % (os.path.basename(jpg), im.width, im.height, im.format,
                                                   os.path.getsize(jpg), im.mode, 'yes' if im.info.get('icc_profile') else 'no'))
im = im.convert('RGB')
metrics.report(jpg)

if v == 'desktop':
    widths = (750, 1100, 1500, 2000, 3360)
    # denim patches (fractions): upper-left leg, right of the pendant, turn-up
    patches = [(0.06, 0.08, 0.20, 0.40), (0.63, 0.10, 0.74, 0.45), (0.80, 0.25, 0.88, 0.60)]
    details = {'pendant': (0.535, 0.46, 0.645, 0.66), 'cuff_front': (0.36, 0.48, 0.53, 0.68),
               'clasp': (0.33, 0.58, 0.42, 0.70), 'hem': (0.70, 0.10, 0.82, 0.45),
               'wool_left': (0.0, 0.62, 0.14, 0.98), 'bail_chain': (0.50, 0.30, 0.60, 0.55)}
else:
    widths = (328, 375, 430, 701, 750, 1100, 1600)
    patches = [(0.05, 0.03, 0.40, 0.22), (0.70, 0.62, 0.95, 0.75), (0.05, 0.86, 0.45, 0.98)]
    details = {'pendant': (0.62, 0.47, 0.85, 0.65), 'cuff': (0.17, 0.32, 0.60, 0.65),
               'clasp': (0.20, 0.55, 0.36, 0.68), 'wool_bottom': (0.0, 0.80, 0.4, 1.0)}

rows = []
for w in widths:
    h = round(im.height * w / im.width)
    sm = im.resize((w, h), Image.LANCZOS)
    tiles = []
    for (x0, y0, x1, y1) in patches:
        c = sm.crop((int(x0 * w), int(y0 * h), int(x1 * w), int(y1 * h)))
        # normalise the patch to ~150 px tall, nearest-neighbour so pixel patterns stay visible
        k = max(1, round(150 / max(1, c.height)))
        tiles.append(c.resize((c.width * k, c.height * k), Image.NEAREST))
    rows.append((w, tiles))
sheet_w = max(sum(t.width for t in tl) + 20 * (len(tl) + 1) for _, tl in rows) + 80
sheet_h = sum(max(t.height for t in tl) + 20 for _, tl in rows) + 20
sheet = Image.new('RGB', (min(sheet_w, 2400), min(sheet_h, 4000)), (10, 10, 10))
from PIL import ImageDraw
dr = ImageDraw.Draw(sheet)
y = 10
for w, tl in rows:
    x = 80
    dr.text((8, y + 4), '%d px' % w, fill=(220, 210, 190))
    for t in tl:
        sheet.paste(t, (x, y))
        x += t.width + 20
    y += max(t.height for t in tl) + 20
p = os.path.join(QC, '%s_moire.png' % v)
sheet.save(p)
print('moire sheet', p)
for k, (x0, y0, x1, y1) in details.items():
    c = im.crop((int(x0 * im.width), int(y0 * im.height), int(x1 * im.width), int(y1 * im.height)))
    p = os.path.join(QC, '%s_100pct_%s.png' % (v, k))
    c.save(p)
    print('100%% crop %-12s %s  %s' % (k, c.size, p))
# web-size view (what a visitor sees)
ww = 1500 if v == 'desktop' else 430
sm = im.resize((ww, round(im.height * ww / im.width)), Image.LANCZOS)
p = os.path.join(QC, '%s_web%d.png' % (v, ww))
sm.save(p)
print('web view', p)
