"""Detail view only: regrade from the display master without re-rendering.
cc.level_edges() pulls the ground level at the frame edge into the set's range; its gain is applied
to every pixel in the outer band, which is harmless when the piece sits inside the margins but in
this close view the band crosses the top, right and bottom edges, so the brass there was brightened
(red channel at 254+ on 2.7 % of the frame). Here the edge gain is kept off the brass (soft
saturation mask); grade(), the edge levels on the ground, dither and pb.post_process are unchanged.
Optional: SHOULDER=1 adds a soft highlight shoulder on V before the grade."""
import sys, os
R = '/tmp/claude-0/-home-user-parkdalebrass-revamp/e54d4393-a275-5163-bee1-b666adb65d3b/scratchpad/render2'
sys.path.insert(0, R); sys.path.insert(0, os.path.join(R, 'scenes', 'concepts'))
import numpy as np
from PIL import Image, ImageFilter
import pblib as pb
import concepts as cc
raw = os.path.join(R, 'final', 'raw', 'pb-concept-lansdowne-detail.display.png')
png = os.path.join(R, 'final', 'raw', 'pb-concept-lansdowne-detail.png')
jpg = os.path.join(R, 'final', 'pb-concept-lansdowne-detail.jpg')
a = np.asarray(Image.open(raw).convert('RGB')).astype(np.float64) / 255.0
if os.environ.get('SHOULDER'):
    K, PEAK = 0.85, 0.975
    v = a.max(-1)
    t = np.clip((v - K) / (1.0 - K), 0, 1)
    v2 = np.minimum(np.where(v > K, K + (PEAK - K) * (1 - (1 - t) ** 1.6), v), v)
    a = a * (v2 / np.maximum(v, 1e-6))[..., None]
g = cc.grade(a)
le = cc.level_edges(g, cc.GRADE['edge_lo'], cc.GRADE['edge_hi'])
_, s, v = cc._rgb_to_hsv(g)
m = cc._sst(s, 0.28, 0.42)
mi = Image.fromarray((m * 255).astype(np.uint8)).filter(ImageFilter.MaxFilter(9)).filter(ImageFilter.GaussianBlur(3))
m = (np.asarray(mi).astype(np.float64) / 255.0)[..., None]
out = le * (1 - m) + g * m
rng = np.random.default_rng(11)
out = out * 255.0 + rng.uniform(-0.5, 0.5, out.shape[:2])[..., None]
Image.fromarray(np.clip(np.round(out), 0, 255).astype(np.uint8), 'RGB').save(png, compress_level=6)
pb.post_process(png, jpg, size=(1800, 2250), vignette=0.0, grain=0.004, quality=88, seed=11, png_master=False)
b = np.asarray(Image.open(jpg).convert('RGB')).astype(int)
mx = b.max(-1); sat = (mx - b.min(-1)) / np.maximum(mx, 1); br = (sat > 0.35) & (mx > 60)
print('bytes', os.path.getsize(jpg), 'R>=254', int((b[..., 0] >= 254).sum()), 'R>=250', int((b[..., 0] >= 250).sum()),
      'G>=250', int((b[..., 1] >= 250).sum()), 'max', b.reshape(-1, 3).max(0), 'brass mean', b[br].mean(0).round(1),
      'edges T/L/B-left', b[:60, :600].mean((0, 1)).round(1), b[:, :60].mean((0, 1)).round(1), b[-60:, :600].mean((0, 1)).round(1))
im = Image.open(jpg); print(im.size, im.mode, bool(im.info.get('icc_profile')))
im.resize((600, 750), Image.LANCZOS).save(os.path.join(R, 'lansdowne', 'drafts', 'final-detail-600.png'))
im.crop((600, 300, 1800, 1300)).save(os.path.join(R, 'lansdowne', 'drafts', 'final-detail-crop.png'))
