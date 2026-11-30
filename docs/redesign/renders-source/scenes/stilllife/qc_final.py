"""QC for the stilllife finals: size, bytes, metrics on the delivered JPEG, 100% crops, manifest."""
import sys, os, json
R = '/tmp/claude-0/-home-user-parkdalebrass-revamp/e54d4393-a275-5163-bee1-b666adb65d3b/scratchpad/render'
sys.path.insert(0, R + '/scenes/stilllife')
import numpy as np
from PIL import Image

OUT = R + '/out/stilllife'
FIN = OUT + '/final'
QC = FIN + '/qc'
os.makedirs(QC, exist_ok=True)

ITEMS = {
    'story': dict(
        jpg=FIN + '/pb-standin-story.jpg', raw=OUT + '/raw/pb-standin-story.png',
        slots=['homepage "Rooted in Parkdale" pb-split image (gold double frame, 4:5)',
               'Our Story page image block (4:5)'],
        alt=('Stand-in render: The Brockton signet ring and The Bellwoods pendant in raw brass, a still '
             'life on oiled walnut and a strip of charcoal linen, the pendant\'s cable chain loosely coiled '
             'around its lobster clasp')),
    'care': dict(
        jpg=FIN + '/pb-standin-care.jpg', raw=OUT + '/raw/pb-standin-care.png',
        slots=['Why Brass page "How brass wears, and how to care for it" pb-split image (framed, 4:5)'],
        alt=('Stand-in render: The Brockton signet ring in raw brass, standing on a folded charcoal '
             'polishing cloth on dark slate')),
}


def crops(name, im, lay):
    W, H = im.size
    boxes = []
    if name == 'story':
        for key in ('ring_box', 'pend_box', 'clasp_box'):
            x0, y0, x1, y1 = lay[key]
            boxes.append((key, x0 - 40, y0 - 40, x1 + 40, y1 + 40))
        boxes.append(('linen_fold', 0.6 * W, 0.05 * H, 0.98 * W, 0.32 * H))
        boxes.append(('walnut_top_left', 0.02 * W, 0.02 * H, 0.42 * W, 0.25 * H))
    else:
        x0, y0, x1, y1 = lay['ring_box']
        boxes.append(('ring_box', x0 - 40, y0 - 40, x1 + 40, y1 + 60))
        boxes.append(('cloth_edges', 0.0, 0.5 * H, 0.45 * W, 0.92 * H))
        boxes.append(('slate_far', 0.3 * W, 0.0, 0.9 * W, 0.22 * H))
    out = []
    for nm, x0, y0, x1, y1 in boxes:
        b = (int(max(0, x0)), int(max(0, y0)), int(min(W, x1)), int(min(H, y1)))
        p = '%s/%s_%s_100pct.png' % (QC, name, nm)
        im.crop(b).save(p)
        out.append(p)
    return out


def main():
    import stilllife as S
    man = []
    for name, it in ITEMS.items():
        if not os.path.exists(it['jpg']):
            print('missing', it['jpg'])
            continue
        im = Image.open(it['jpg'])
        lay = json.load(open(it['raw'] + '.layout.json'))
        nbytes = os.path.getsize(it['jpg'])
        print('== %s  %dx%d  %d bytes  mode %s  icc %s' % (os.path.basename(it['jpg']), im.size[0], im.size[1],
                                                         nbytes, im.mode, 'yes' if im.info.get('icc_profile') else 'no'))
        S.metrics(it['jpg'], lay)
        cp = crops(name, im.convert('RGB'), lay)
        print('  crops:', ', '.join(os.path.basename(c) for c in cp))
        # focal point: centre of the pieces' union box
        if name == 'story':
            bx = [lay['ring_box'], lay['pend_box']]
        else:
            bx = [lay['ring_box']]
        x0 = min(b[0] for b in bx); y0 = min(b[1] for b in bx)
        x1 = max(b[2] for b in bx); y1 = max(b[3] for b in bx)
        Wl, Hl = lay['size']
        fx, fy = (x0 + x1) / 2 / Wl, (y0 + y1) / 2 / Hl
        man.append(dict(file=it['jpg'], width=im.size[0], height=im.size[1], bytes=nbytes, slots=it['slots'],
                        alt=it['alt'], focal_point='%.2f,%.2f' % (fx, fy)))
    with open(OUT + '/manifest.json', 'w') as fh:
        json.dump(man, fh, indent=1)
    print(json.dumps(man, indent=1))


if __name__ == '__main__':
    main()
