import sys
sys.path.insert(0, '/tmp/claude-0/-home-user-parkdalebrass-revamp/e54d4393-a275-5163-bee1-b666adb65d3b/scratchpad/render/scenes/editorial')
import numpy as np, bpy
import tonemap as tm
p = sys.argv[1]
img = bpy.data.images.load(p); img.colorspace_settings.name = 'Non-Color'
w, h = img.size
a = np.empty(w * h * 4, np.float32); img.pixels.foreach_get(a)
a = a.reshape(h, w, 4)[::-1, :, :3].astype(np.float64)
lin = tm.srgb_decode(a) * 2.0 ** tm.HEADROOM_STOPS
for arg in sys.argv[2:]:
    k, v = arg.split('=')
    x0, y0, x1, y1 = map(float, v.split(','))
    r = lin[int(y0*h):int(y1*h), int(x0*w):int(x1*w)].reshape(-1, 3)
    print('%-8s lin mean %s  min %s  p10 %s' % (k, r.mean(0).round(4), r.min(0).round(4), np.percentile(r, 10, axis=0).round(4)))
