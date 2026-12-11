"""Measure a hero render against the art-director targets.
Usage: measure.py <beauty.png|jpg> [<mask.png>] [<meta.json>]
mask classes: ring satin=red, signet polished face=green, pendant=blue, chain=yellow, grey card=magenta.
Prints JSON: metal hue / saturation (midtones), signet face luminance range, chain brightness at
the top edge vs near the bail, ground next to the pieces and at the frame edges / corners,
grey card, clipped pixels."""
import sys, json, colorsys
import numpy as np
from PIL import Image, ImageFilter


def hsv(rgb):
    r, g, b = [rgb[..., i] for i in range(3)]
    mx = rgb.max(-1)
    mn = rgb.min(-1)
    d = mx - mn + 1e-9
    h = np.where(mx == r, (g - b) / d % 6, np.where(mx == g, (b - r) / d + 2, (r - g) / d + 4)) * 60
    s = np.where(mx > 0, (mx - mn) / np.maximum(mx, 1e-9), 0)
    return h, s, mx


def luma(a):
    return 0.2126 * a[..., 0] + 0.7152 * a[..., 1] + 0.0722 * a[..., 2]


def measure(beauty, mask=None, meta=None, quiet=False):
    im = Image.open(beauty).convert('RGB')
    full = im.size
    if im.size[0] > 900:
        # levels / colour stats do not need full resolution; morphology on 6 MP is slow in PIL
        im = im.resize((800, round(im.size[1] * 800 / im.size[0])), Image.LANCZOS)
    a = np.asarray(im).astype(float)
    H, W, _ = a.shape
    out = dict(file=beauty, size=list(full), measured_at=[W, H])
    L = luma(a)
    out['clipped_px'] = int((a.max(-1) >= 254).sum())
    if mask:
        m = np.asarray(Image.open(mask).convert('RGB').resize((W, H), Image.NEAREST)).astype(float) / 255
        R_, G_, B_ = m[..., 0], m[..., 1], m[..., 2]
        cls = {
            'ring': (R_ > .6) & (G_ < .4) & (B_ < .4),
            'face': (G_ > .6) & (R_ < .4) & (B_ < .4),
            'pendant': (B_ > .6) & (R_ < .4) & (G_ < .4),
            'chain': (R_ > .6) & (G_ > .6) & (B_ < .4),
            'card': (R_ > .6) & (B_ > .6) & (G_ < .4),
        }
        metal = cls['ring'] | cls['face'] | cls['pendant'] | cls['chain']
        anything = metal | cls['card']
        # erode masks a little so DOF / AA edges do not pollute the stats
        def erode(b, r=2):
            img = Image.fromarray((b * 255).astype(np.uint8)).filter(ImageFilter.MinFilter(2 * r + 1))
            return np.asarray(img) > 127

        def dilate(b, r):
            img = Image.fromarray((b * 255).astype(np.uint8)).filter(ImageFilter.MaxFilter(2 * r + 1))
            return np.asarray(img) > 127
        h, s, v = hsv(a / 255)
        me = erode(metal, 1)
        mid = me & (v > 0.30) & (v < 0.85)
        out['metal_midtones'] = dict(n=int(mid.sum()), hue_median=round(float(np.median(h[mid])), 1),
                                     sat_median=round(float(np.median(s[mid])), 3),
                                     sat_p90=round(float(np.percentile(s[mid], 90)), 3),
                                     rgb_median=np.round(np.median(a[mid], 0)).tolist())
        for k in ('ring', 'face', 'pendant', 'chain'):
            mk = erode(cls[k], 1) & (v > 0.30) & (v < 0.85)
            if mk.sum() > 30:
                out['%s_midtones' % k] = dict(n=int(mk.sum()), hue=round(float(np.median(h[mk])), 1),
                                             sat=round(float(np.median(s[mk])), 3),
                                             sat_p90=round(float(np.percentile(s[mk], 90)), 3))
        bright = me & (v >= 0.85)
        out['metal_bright_px_frac'] = round(float(bright.sum() / max(me.sum(), 1)), 3)
        fe = erode(cls['face'], 2)
        if fe.sum() > 20:
            lf = L[fe]
            out['signet_face'] = dict(n=int(fe.sum()), L_p95=round(float(np.percentile(lf, 95)), 1),
                                      L_p5=round(float(np.percentile(lf, 5)), 1),
                                      range=round(float(np.percentile(lf, 95) - np.percentile(lf, 5)), 1),
                                      L_sd=round(float(lf.std()), 1),
                                      rgb_mean=np.round(a[fe].mean(0)).tolist())
        ch = cls['chain']
        yy, xx = np.mgrid[0:H, 0:W]
        if meta and ch.sum() > 50:
            bx, by = meta['layout']['bail']
            near = ch & (np.hypot(xx / W - bx, (yy / H - by) * H / W) < 0.10)
            top = ch & (yy < 0.12 * H)
            if near.sum() > 10 and top.sum() > 10:
                out['chain_brightness'] = dict(near_bail_median=round(float(np.median(L[near])), 1),
                                               top_band_median=round(float(np.median(L[top])), 1),
                                               ratio=round(float(np.median(L[top]) / max(np.median(L[near]), 1e-3)), 2))
        # ground
        gnd = ~dilate(anything, 3)
        rpx = max(4, int(0.035 * W))
        band = dilate(cls['ring'] | cls['face'] | cls['pendant'], rpx) & gnd & ~dilate(cls['chain'], 3)
        out['ground_next_to_pieces'] = np.round(a[band].mean(0), 1).tolist()
        e = max(3, int(0.04 * W))
        for nm, sl in (('left', (slice(None), slice(0, e))), ('right', (slice(None), slice(W - e, W))),
                       ('top', (slice(0, e), slice(None))), ('bottom', (slice(H - e, H), slice(None)))):
            g = gnd[sl]
            out['edge_' + nm] = np.round(a[sl][g].mean(0), 1).tolist() if g.sum() else None
        c = max(4, int(80 * W / 2400))
        for nm, (ys, xs) in (('TL', (slice(0, c), slice(0, c))), ('TR', (slice(0, c), slice(W - c, W))),
                             ('BL', (slice(H - c, H), slice(0, c))), ('BR', (slice(H - c, H), slice(W - c, W)))):
            blk = a[ys, xs].reshape(-1, 3)
            out['corner_' + nm] = dict(mean=np.round(blk.mean(0), 1).tolist(),
                                       frac_below_L12=round(float((luma(blk) < 12).mean()), 3))
        gg = gnd & (luma(a) > 0)
        out['ground_blue_minus_red'] = dict(mean=round(float((a[gg][:, 2] - a[gg][:, 0]).mean()), 1),
                                            min=round(float((a[gg][:, 2] - a[gg][:, 0]).min()), 1))
        if cls['card'].sum() > 50:
            out['grey_card'] = np.round(a[erode(cls['card'], 3)].mean(0), 1).tolist()
        left45 = gnd & (xx < 0.45 * W)
        out['ground_left45'] = np.round(a[left45].mean(0), 1).tolist()
    if not quiet:
        print(json.dumps(out, indent=1))
    return out


if __name__ == '__main__':
    b = sys.argv[1]
    mk = sys.argv[2] if len(sys.argv) > 2 else None
    mt = json.load(open(sys.argv[3])) if len(sys.argv) > 3 else None
    measure(b, mk, mt)
