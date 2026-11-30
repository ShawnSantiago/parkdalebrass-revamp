import sys
sys.path.insert(0, '/tmp/claude-0/-home-user-parkdalebrass-revamp/e54d4393-a275-5163-bee1-b666adb65d3b/scratchpad/render/scenes/editorial')
import numpy as np, bpy
from PIL import Image
import tonemap as tm
T = '/tmp/claude-0/-home-user-parkdalebrass-revamp/e54d4393-a275-5163-bee1-b666adb65d3b/scratchpad/render/out/editorial/tests/'
ref = np.asarray(Image.open(T + 'tm_khronos.png').convert('RGB')).astype(float)
img = bpy.data.images.load(T + 'tm_std16.png')
print([c for c in dir(img.colorspace_settings) if not c.startswith('_')][:10])
img.colorspace_settings.name = 'Non-Color'
w, h = img.size
a = np.empty(w * h * 4, np.float32); img.pixels.foreach_get(a)
a = a.reshape(h, w, 4)[::-1, :, :3].astype(np.float64)
print('is_float', img.is_float, 'depth', img.depth, 'unique-ish', len(np.unique(a[..., 0])))
lin = tm.srgb_decode(a) * 2.0 ** tm.HEADROOM_STOPS
mine = tm.srgb_encode(tm.khronos(lin)) * 255
d = mine - ref
print('diff mean %.2f abs mean %.2f p99 %.2f max %.2f' % (d.mean(), np.abs(d).mean(), np.percentile(np.abs(d), 99), np.abs(d).max()))
for q in (10, 50, 90, 99):
    print(q, np.percentile(ref, q, axis=(0,1)).round(1), np.percentile(mine, q, axis=(0,1)).round(1))
