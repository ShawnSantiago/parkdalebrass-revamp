"""Exposure / colour metrics for an editorial render (sRGB 8-bit).
usage: metrics.py image.png [name=x0,y0,x1,y1 ...]   (fractions from the top-left)"""
import sys, colorsys
import numpy as np
from PIL import Image


def hls(a):
    h, l, s = colorsys.rgb_to_hls(*(np.asarray(a) / 255.0))
    return h * 360, l, s


def report(path, regions=None, brass_box=None):
    im = np.asarray(Image.open(path).convert('RGB')).astype(float)
    H, W = im.shape[:2]
    luma = im @ np.array([0.2126, 0.7152, 0.0722])
    mx = im.max(2)
    out = dict(mean_luma=float(luma.mean()), pct_max_le20=float((mx <= 20).mean() * 100),
               pct_max_le10=float((mx <= 10).mean() * 100))
    thirds = [luma[:, int(W * i / 3):int(W * (i + 1) / 3)].mean() for i in range(3)]
    print('%s  %dx%d  mean luma %.1f   max<=20: %.1f%%   max<=10: %.1f%%   thirds L/C/R luma %.1f / %.1f / %.1f'
          % (path.split('/')[-1], W, H, out['mean_luma'], out['pct_max_le20'], out['pct_max_le10'], *thirds))
    for name, (x0, y0, x1, y1) in (regions or {}).items():
        a = im[int(y0 * H):int(y1 * H), int(x0 * W):int(x1 * W)].reshape(-1, 3)
        m = a.mean(0)
        h, l, s = hls(m)
        print('  %-12s rgb %5.1f %5.1f %5.1f   hue %3.0f  S %.2f  luma %.1f' % (name, *m, h, s, (a @ np.array([0.2126, 0.7152, 0.0722])).mean()))
    # brass: warm saturated bright pixels
    r, g, b = im[..., 0], im[..., 1], im[..., 2]
    warm = (r > 60) & (r > b * 1.35) & (r >= g)
    if warm.sum() > 50:
        px = im[warm]
        L = px.mean(1)
        hues = np.array([colorsys.rgb_to_hls(*(p / 255))[0] * 360 for p in px[::max(1, len(px) // 4000)]])
        top = px[L >= np.percentile(L, 99)]
        print('  brass px %d  median hue %.1f  mean rgb %s  top1%% rgb %s  max %s' % (
            warm.sum(), np.median(hues), px.mean(0).round(0), top.mean(0).round(0), px.max(0)))
    return out


if __name__ == '__main__':
    regs = {}
    for a in sys.argv[2:]:
        k, v = a.split('=')
        regs[k] = tuple(map(float, v.split(',')))
    report(sys.argv[1], regs)
