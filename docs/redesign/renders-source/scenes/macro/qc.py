"""QC for the macro finals: size, bytes, ICC/sRGB, tonal and colour stats, subject safe area,
100 % detail crops (written to out/macro/final/qc/ for viewing), and the 39:28 mobile crop of the
material macro.  Prints a summary and writes qc.json.  Dev aid only: nothing here is published."""
import os, sys, json, colorsys
import numpy as np
from PIL import Image

R = '/tmp/claude-0/-home-user-parkdalebrass-revamp/e54d4393-a275-5163-bee1-b666adb65d3b/scratchpad/render'
F = os.path.join(R, 'out', 'macro', 'final')
Q = os.path.join(F, 'qc')
os.makedirs(Q, exist_ok=True)


def hsv_stats(px):
    m = px.reshape(-1, 3).mean(0)
    h, s, v = colorsys.rgb_to_hsv(*(m / 255.0))
    return dict(rgb=[round(float(c), 1) for c in m], hue=round(h * 360, 1), sat=round(s, 3))


def brass_bands(im):
    f = im / 255.0
    mx, mn = f.max(2), f.min(2)
    sat = np.where(mx > 0, (mx - mn) / np.maximum(mx, 1e-6), 0)
    r, g, b = f[..., 0], f[..., 1], f[..., 2]
    d = np.maximum(mx - mn, 1e-6)
    hue = np.where(mx == r, 60 * ((g - b) / d % 6), np.where(mx == g, 60 * ((b - r) / d + 2), 60 * ((r - g) / d + 4)))
    out = {}
    for lo, hi, nm in ((0.08, 0.25, 'shadow'), (0.25, 0.55, 'mid'), (0.55, 0.85, 'lit'), (0.85, 1.01, 'high')):
        sel = (mx > lo) & (mx <= hi) & (sat > 0.15) & (hue > 20) & (hue < 70)
        if sel.sum() > 100:
            out[nm] = dict(n=int(sel.sum()), hue=round(float(np.median(hue[sel])), 1),
                           sat=round(float(np.median(sat[sel])), 3),
                           rgb=[int(x) for x in np.round(np.median(im[sel], 0))])
    return out


def subject_box(im, thr=60):
    """Bounding box and luminance-weighted centroid of pixels brighter than thr (the metal)."""
    lum = im @ np.array([0.2126, 0.7152, 0.0722])
    H, W = lum.shape
    m = lum > thr
    ys, xs = np.nonzero(m)
    wgt = lum[m]
    return dict(bbox=[round(xs.min() / W, 3), round(ys.min() / H, 3), round(xs.max() / W, 3), round(ys.max() / H, 3)],
                centroid=[round(float((xs * wgt).sum() / wgt.sum() / W), 3), round(float((ys * wgt).sum() / wgt.sum() / H), 3)],
                frac=round(float(m.mean()), 3))


def crop(im_pil, box, name):
    p = os.path.join(Q, name)
    im_pil.crop(box).save(p)
    return p


def qc(name, crops, boxes):
    jpg = os.path.join(F, name + '.jpg')
    im_pil = Image.open(jpg)
    info = dict(file=jpg, size=im_pil.size, mode=im_pil.mode, bytes=os.path.getsize(jpg),
                icc=bool(im_pil.info.get('icc_profile')))
    try:
        from PIL import ImageCms
        import io
        prof = ImageCms.ImageCmsProfile(io.BytesIO(im_pil.info['icc_profile']))
        info['icc_desc'] = ImageCms.getProfileDescription(prof).strip()
    except Exception as e:
        info['icc_desc'] = 'n/a (%s)' % e
    im = np.asarray(im_pil.convert('RGB')).astype(float)
    H, W = im.shape[:2]
    mx = im.max(2)
    info['pct_le3'] = round(100 * float((mx <= 3).mean()), 2)
    info['pct_clipped'] = round(100 * float((mx >= 254.5).mean()), 3)
    c = W // 20
    info['corners'] = {k: hsv_stats(v)['rgb'] for k, v in (('TL', im[:c, :c]), ('TR', im[:c, -c:]),
                                                            ('BL', im[-c:, :c]), ('BR', im[-c:, -c:]))}
    info['brass'] = brass_bands(im)
    info['subject'] = subject_box(im)
    info['boxes'] = {k: hsv_stats(im[int(b[1] * H):int(b[3] * H), int(b[0] * W):int(b[2] * W)]) for k, b in boxes.items()}
    info['crops'] = [crop(im_pil, cb, '%s-%s.png' % (name, cn)) for cn, cb in crops.items()]
    return info


if __name__ == '__main__':
    res = {}
    which = sys.argv[1:] or ['material', 'finishes']
    if 'material' in which:
        n = 'pb-standin-material-macro'
        res[n] = qc(n, {'crop100-shoulder': (900, 800, 1500, 1400), 'crop100-plate-edge': (550, 450, 1150, 1050),
                        'crop100-face-edge': (1700, 400, 2300, 1000), 'crop100-right-shoulder': (1400, 1000, 2000, 1600),
                        'crop100-corner': (0, 0, 600, 600)},
                    {'face': (0.6, 0.08, 0.9, 0.25), 'shoulder_lit': (0.3, 0.35, 0.5, 0.5),
                     'shoulder_shadow': (0.75, 0.35, 0.95, 0.5)})
        im = Image.open(os.path.join(F, n + '.jpg'))
        # mobile 39:28 crop of the square (rows 13.7 %..86.3 %), downsized for viewing
        y0, y1 = int(0.137 * 2400), int(0.863 * 2400)
        im.crop((0, y0, 2400, y1)).resize((780, 560), Image.LANCZOS).save(os.path.join(Q, n + '-mobile-39x28.png'))
    if 'finishes' in which:
        n = 'pb-standin-finishes'
        res[n] = qc(n, {'crop100-raw-face': (330, 520, 930, 1120), 'crop100-chrome-face': (1550, 780, 2150, 1380),
                        'crop100-raw-contact': (380, 1100, 980, 1700), 'crop100-chrome-shank': (1400, 1350, 2000, 1950),
                        'crop100-slate': (900, 1800, 1500, 2400)},
                    {'raw_face_top': (0.2, 0.245, 0.3, 0.265), 'raw_face_bottom': (0.18, 0.335, 0.26, 0.35),
                     'chrome_face_top': (0.7, 0.36, 0.8, 0.38), 'chrome_face_mid': (0.7, 0.40, 0.8, 0.42),
                     'chrome_face_bottom': (0.7, 0.43, 0.8, 0.45),
                     'slate_far': (0.3, 0.05, 0.7, 0.12), 'slate_near': (0.3, 0.85, 0.7, 0.95)})
        im = np.asarray(Image.open(os.path.join(F, n + '.jpg')).convert('RGB')).astype(float)
        H, W = im.shape[:2]
        lum = im @ np.array([0.2126, 0.7152, 0.0722])
        l = lum[int(0.3 * H):int(0.8 * H), int(0.6 * W):int(0.95 * W)]
        ring = l > 32
        res[n]['chrome_ring'] = dict(mean_lum=round(float(l[ring].mean()), 1), frac_gt110=round(float((l[ring] > 110).mean()), 3))
        # warm cast check on the chrome ring: any warm, saturated pixels inside the chrome region?
        sub = im[int(0.3 * H):int(0.8 * H), int(0.6 * W):int(0.95 * W)]
        mxs, mns = sub.max(2), sub.min(2)
        sat = (mxs - mns) / np.maximum(mxs, 1)
        warm = (sat > 0.25) & (mxs > 60) & (sub[..., 0] > sub[..., 2])
        res[n]['chrome_warm_pixels'] = int(warm.sum())
    out = os.path.join(Q, 'qc.json')
    old = json.load(open(out)) if os.path.exists(out) else {}
    old.update(res)
    json.dump(old, open(out, 'w'), indent=1)
    print(json.dumps(res, indent=1))
