"""Print mean ground colour (sRGB 0-255 and linear) in edge patches of rendered PNGs."""
import sys
import numpy as np
from PIL import Image
for p in sys.argv[1:]:
    a = np.asarray(Image.open(p).convert('RGB')).astype(float) / 255
    lin = np.where(a <= 0.04045, a / 12.92, ((a + 0.055) / 1.055) ** 2.4)
    h, w = lin.shape[:2]
    print(p.split('/')[-1])
    for nm, (y0, y1, x0, x1) in dict(top=(0, .08, .3, .7), left=(.45, .55, 0, .08), right=(.45, .55, .92, 1),
                                     bot=(.92, 1, .3, .7), mid_l=(.6, .7, .05, .2)).items():
        sl = (slice(int(y0 * h), int(y1 * h)), slice(int(x0 * w), int(x1 * w)))
        v = lin[sl].reshape(-1, 3).mean(0)
        s = (a[sl].reshape(-1, 3).mean(0) * 255).round(1)
        print('  %-6s srgb %-20s lin %-28s ratio %s' % (nm, tuple(s), tuple(v.round(4)), tuple((v / v[0]).round(3))))
