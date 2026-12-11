"""measure.py img [x0,y0,x1,y1 as fractions]...  -> mean RGB, HSV hue/sat, luminance mean/std per box;
plus global: % pixels <= 3, corner means, brass-pixel stats (pixels with hue 25-65, sat>0.2, V>0.25)."""
import sys, colorsys
import numpy as np
from PIL import Image

def stats(a):
    m = a.reshape(-1, 3).mean(0)
    h, s, v = colorsys.rgb_to_hsv(*(m / 255.0))
    lum = (a[..., 0] * 0.2126 + a[..., 1] * 0.7152 + a[..., 2] * 0.0722)
    return 'rgb %5.1f %5.1f %5.1f  hue %5.1f sat %.2f  lum %5.1f std %5.1f' % (m[0], m[1], m[2], h * 360, s, lum.mean(), lum.std())

im = np.asarray(Image.open(sys.argv[1]).convert('RGB')).astype(float)
H, W = im.shape[:2]
print('%s %dx%d' % (sys.argv[1].split('/')[-1], W, H))
mx = im.max(2)
print('pixels max<=3: %.1f%%   max<=10: %.1f%%   clipped(any=255): %.2f%%' % (100 * (mx <= 3).mean(), 100 * (mx <= 10).mean(), 100 * (im.max(2) >= 254.5).mean()))
c = max(4, W // 20)
for nm, sl in (('TL', im[:c, :c]), ('TR', im[:c, -c:]), ('BL', im[-c:, :c]), ('BR', im[-c:, -c:])):
    print('corner %s %s' % (nm, stats(sl)))
for spec in sys.argv[2:]:
    x0, y0, x1, y1 = [float(t) for t in spec.split(',')]
    sl = im[int(y0 * H):int(y1 * H), int(x0 * W):int(x1 * W)]
    print('box %s: %s' % (spec, stats(sl)))
# brass pixels
f = im / 255.0
mxf, mnf = f.max(2), f.min(2)
sat = np.where(mxf > 0, (mxf - mnf) / np.maximum(mxf, 1e-6), 0)
hue = np.zeros_like(mxf)
r, g, b = f[..., 0], f[..., 1], f[..., 2]
d = np.maximum(mxf - mnf, 1e-6)
hue = np.where(mxf == r, 60 * ((g - b) / d % 6), np.where(mxf == g, 60 * ((b - r) / d + 2), 60 * ((r - g) / d + 4)))
for lo, hi, nm in ((0.25, 0.55, 'mid'), (0.55, 0.85, 'lit'), (0.85, 1.01, 'high'), (0.08, 0.25, 'shadow')):
    sel = (mxf > lo) & (mxf <= hi) & (sat > 0.15) & (hue > 20) & (hue < 70)
    if sel.sum() > 50:
        print('brass %-6s V %.2f-%.2f: n %6d  hue %5.1f  sat %.2f  rgb %s' % (nm, lo, hi, sel.sum(), np.median(hue[sel]), np.median(sat[sel]),
              np.round(np.median(im[sel], 0)).astype(int)))
