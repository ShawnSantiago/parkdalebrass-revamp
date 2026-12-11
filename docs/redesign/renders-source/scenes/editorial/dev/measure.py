"""Measure mean colour (sRGB, HLS) of named regions (fractions of the frame) in a render."""
import sys, colorsys
import numpy as np
from PIL import Image
REG = {'wool_left': (0.02, 0.6, 0.15, 0.9), 'wool_right': (0.85, 0.12, 0.98, 0.4),
       'denim_ul': (0.2, 0.12, 0.3, 0.35), 'denim_mid': (0.66, 0.2, 0.74, 0.35)}
im = np.asarray(Image.open(sys.argv[1]).convert('RGB')).astype(float)
H, W = im.shape[:2]
for k, (x0, y0, x1, y1) in REG.items():
    a = im[int(y0 * H):int(y1 * H), int(x0 * W):int(x1 * W)].reshape(-1, 3).mean(0)
    h, l, s = colorsys.rgb_to_hls(*(a / 255))
    print('%-10s rgb %-22s hue %3.0f sat %.2f light %.3f' % (k, a.round(1), h * 360, s, l))
if len(sys.argv) > 2:
    # brass: brightest-ish pixels inside a box, hue of the top 20 % luminance
    x0, y0, x1, y1 = map(float, sys.argv[2].split(','))
    b = im[int(y0 * H):int(y1 * H), int(x0 * W):int(x1 * W)].reshape(-1, 3)
    L = b.mean(1)
    sel = b[L > np.percentile(L, 70)]
    a = sel.mean(0)
    h, l, s = colorsys.rgb_to_hls(*(a / 255))
    print('%-10s rgb %-22s hue %3.0f sat %.2f light %.3f' % ('brass', a.round(1), h * 360, s, l))
