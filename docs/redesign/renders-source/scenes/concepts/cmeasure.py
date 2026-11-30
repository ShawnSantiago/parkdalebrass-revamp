"""Measurements used by the concepts review (sRGB 8-bit PNG/JPEG in).
brass bands, edge levels, bottom-20% thread contrast, badge zone."""
import sys, json
import numpy as np
from PIL import Image


def hsv(a):
    r, g, b = a[..., 0], a[..., 1], a[..., 2]
    mx = a.max(-1); mn = a.min(-1); d = mx - mn
    s = np.where(mx > 0, d / np.maximum(mx, 1e-9), 0)
    h = np.zeros_like(mx)
    dd = np.maximum(d, 1e-9)
    h = np.where(mx == r, ((g - b) / dd) % 6, h)
    h = np.where(mx == g, (b - r) / dd + 2, h)
    h = np.where(mx == b, (r - g) / dd + 4, h)
    h = np.where(d > 0, h * 60.0, 0)
    return h, s, mx


def measure(path, quiet=False):
    a = np.asarray(Image.open(path).convert('RGB')).astype(np.float64) / 255.0
    H, W = a.shape[:2]
    h, s, v = hsv(a)
    out = {}
    brass = (s > 0.3) & (h > 20) & (h < 62) & (v > 0.12)
    for nm, lo, hi in (('dark', 0.15, 0.35), ('mid', 0.35, 0.7), ('high', 0.7, 1.01)):
        m = brass & (v >= lo) & (v < hi)
        if m.sum() < 50:
            out[nm] = None
            continue
        med = np.median(a[m], 0) * 255
        out[nm] = dict(n=int(m.sum()), hue=round(float(np.median(h[m])), 1),
                       sat=round(float(np.median(s[m])), 3), rgb=[int(round(x)) for x in med])
    e = max(1, int(0.04 * W)), max(1, int(0.04 * H))
    edges = dict(left=a[:, :e[0]], right=a[:, W - e[0]:], top=a[:e[1]], bottom=a[H - e[1]:])
    out['edges'] = {k: [round(float(x), 1) for x in (v_.reshape(-1, 3).mean(0) * 255)] for k, v_ in edges.items()}
    out['edge_min_col'] = round(float(min(a[:, :e[0]].mean((0, 2)).min(), a[:, W - e[0]:].mean((0, 2)).min()) * 255), 1)
    # right / left edge profiles in 5 vertical bands
    out['right_profile'] = [round(float(a[int(H * k / 5):int(H * (k + 1) / 5), W - e[0]:].mean() * 255), 1) for k in range(5)]
    out['left_profile'] = [round(float(a[int(H * k / 5):int(H * (k + 1) / 5), :e[0]].mean() * 255), 1) for k in range(5)]
    bot = a[int(0.8 * H):, int(0.2 * W):int(0.8 * W)].mean(-1) * 255
    out['thread_p95_p5'] = round(float(np.percentile(bot, 95) - np.percentile(bot, 5)), 1)
    # high-pass version (thread texture only, illumination gradient removed: 9 px box blur)
    from PIL import Image as _I, ImageFilter as _F
    bl = np.asarray(_I.fromarray(np.clip(bot, 0, 255).astype(np.uint8)).filter(_F.BoxBlur(4)), float)
    hp = bot - bl
    out['thread_hp_p95_p5'] = round(float(np.percentile(hp, 95) - np.percentile(hp, 5)), 1)
    bz = a[:int(0.12 * H), :int(0.35 * W)].max(-1) * 255
    out['badge_max'] = round(float(bz.max()), 1)
    out['badge_p99'] = round(float(np.percentile(bz, 99)), 1)
    # subject bbox (anything clearly brighter / more saturated than ground)
    m = (v > 0.2) & (s > 0.3)
    ys, xs = np.nonzero(m)
    if len(xs):
        out['bbox'] = [round(xs.min() / W, 3), round(ys.min() / H, 3), round(xs.max() / W, 3), round(ys.max() / H, 3)]
    if not quiet:
        print(path.split('/')[-1], json.dumps(out))
    return out


if __name__ == '__main__':
    for p in sys.argv[1:]:
        measure(p)
