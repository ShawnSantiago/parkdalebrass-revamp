"""Diagnostic: colour of neutral cards under the editorial key, to calibrate cloth colours."""
import sys, colorsys
R = '/tmp/claude-0/-home-user-parkdalebrass-revamp/e54d4393-a275-5163-bee1-b666adb65d3b/scratchpad/render'
sys.path.insert(0, R)
import numpy as np, bpy
import pblib as pb
from PIL import Image
out = R + '/out/editorial/tests/greycard.png'
pb.setup_scene(240, 80, 16, exposure=-1.0, white_balance_k=float(sys.argv[1]) if len(sys.argv) > 1 else 5400.0)
for i, a in enumerate((0.03, 0.09, 0.18)):
    m, nt, bsdf, nb = pb._new_mat('g%d' % i)
    nb.set(bsdf, 'Base Color', (a, a, a)); nb.set(bsdf, 'Roughness', 0.9); nb.set(bsdf, 'Specular IOR Level', 0.0)
    g = pb.ground(m, size=(60, 60), location=((i - 1) * 60, 0), name='g%d' % i)
temp = float(sys.argv[2]) if len(sys.argv) > 2 else 4900.0
pb.key_light(target=(0, 0, 0), azimuth_deg=-78, elevation_deg=17, distance=800, size=(380, 560), temperature=temp,
             spread_deg=50, fill=0.035, cards=False, env=0)
cam = pb.camera(look_at=(0, 0, 0), distance=1000, elevation_deg=89, focal_mm=100, fstop=None)
cam.data.sensor_fit = 'HORIZONTAL'; cam.data.lens = 100 * 36 / 36 * (1000 / 180)
pb.render(out)
im = np.asarray(Image.open(out).convert('RGB')).astype(float)
for i in range(3):
    a = im[30:50, 20 + 80 * i:60 + 80 * i].reshape(-1, 3).mean(0)
    h, l, s = colorsys.rgb_to_hls(*(a / 255))
    print('card %d rgb %s hue %.0f sat %.2f' % (i, a.round(1), h * 360, s))
