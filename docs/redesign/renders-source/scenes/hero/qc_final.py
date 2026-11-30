"""QC for the hero finals: pixel size, bytes, ICC, colour / level metrics (measure.py with the class
mask), 100 % detail crops, web-size views, theme crop simulation, side-by-side sheet, and
out/hero/manifest.json.  Usage: qc_final.py [desktop mobile og]"""
import sys, os, json
import numpy as np
from PIL import Image, ImageFilter

R = '/tmp/claude-0/-home-user-parkdalebrass-revamp/e54d4393-a275-5163-bee1-b666adb65d3b/scratchpad/render'
sys.path.insert(0, os.path.join(R, 'scenes', 'hero'))
import measure

OUT = os.path.join(R, 'out', 'hero')
F = os.path.join(OUT, 'final')
Q = os.path.join(F, 'qc')
os.makedirs(Q, exist_ok=True)
META = dict(
    desktop=dict(size=(2400, 2530),
                 slots=['homepage pb_hero: image (desktop, right half of the hero)'],
                 alt='Stand-in render: The Bellwoods pendant and The Brockton signet ring in raw brass, '
                     'a still life on dark slate with the pendant\'s cable chain running out of frame'),
    mobile=dict(size=(1600, 2000),
                slots=['homepage pb_hero: image_mobile'],
                alt='Stand-in render: The Bellwoods pendant and The Brockton signet ring in raw brass, '
                    'a still life on dark slate with the pendant\'s cable chain running out of frame'),
    og=dict(size=(1200, 630),
            slots=['social preview (Open Graph / share image), to be wired later'],
            alt='Stand-in render: The Bellwoods pendant and The Brockton signet ring in raw brass on dark '
                'slate, set in the right third with open dark space on the left'),
)
which = sys.argv[1:] or ['desktop', 'mobile', 'og']
rows = []
for v in which:
    jp = os.path.join(F, 'pb-standin-hero-%s.jpg' % v)
    raw = os.path.join(F, 'raw', 'pb-standin-hero-%s-final.png' % v)
    mk = raw[:-4] + '-mask.png'
    mt = json.load(open(raw[:-4] + '.json'))
    im = Image.open(jp)
    W, H = im.size
    info = dict(variant=v, file=jp, width=W, height=H, bytes=os.path.getsize(jp), mode=im.mode,
                icc=bool(im.info.get('icc_profile')), exact_size=(W, H) == META[v]['size'],
                render_seconds=round(mt.get('seconds', 0), 1), samples=mt['samples'], focus=mt['focus'])
    m = measure.measure(jp, mk if os.path.exists(mk) else None, mt, quiet=True)
    info['measure'] = {k: m[k] for k in m if k not in ('file', 'size')}
    a = np.asarray(im.convert('RGB')).astype(float)
    # ground colour check on a smoothed image (pixel grain excluded): blue within 5 levels of red
    sm = np.asarray(im.convert('RGB').filter(ImageFilter.BoxBlur(6))).astype(float)
    if os.path.exists(mk):
        mm = np.asarray(Image.open(mk).convert('RGB').resize((W, H), Image.NEAREST)).max(-1) > 60
        mm = np.asarray(Image.fromarray((mm * 255).astype(np.uint8)).filter(ImageFilter.MaxFilter(31))) > 127
        g = ~mm
        d = sm[..., 2] - sm[..., 0]
        info['ground_blue_minus_red_smoothed'] = dict(min=round(float(d[g].min()), 1), max=round(float(d[g].max()), 1),
                                                      mean=round(float(d[g].mean()), 1))
    lay = mt['layout']
    pb_ = lay['pieces_bbox']
    info['pieces_bbox'] = pb_
    info['focal_point'] = '%.2f,%.2f' % ((pb_[0] + pb_[2]) / 2, (pb_[1] + pb_[3]) / 2)
    info['chain_exits'] = lay['chain_exits']
    info['min_rgb'] = a.reshape(-1, 3).min(0).tolist()
    info['max_rgb'] = a.reshape(-1, 3).max(0).tolist()
    # 100 % crops: signet, pendant, chain near the top edge, open ground
    def crop_at(fx, fy, w, h, name):
        cx, cy = int(fx * W), int(fy * H)
        x0 = min(max(cx - w // 2, 0), W - w)
        y0 = min(max(cy - h // 2, 0), H - h)
        p = os.path.join(Q, '%s_%s.png' % (v, name))
        im.crop((x0, y0, x0 + w, y0 + h)).save(p)
        return p
    rb, pbx = lay['ring_bbox'], lay['pendant_bbox']
    cw = min(700, W // 2)
    info['crops'] = [crop_at((rb[0] + rb[2]) / 2, (rb[1] + rb[3]) / 2, cw, min(700, H // 2), 'crop100_ring'),
                     crop_at((pbx[0] + pbx[2]) / 2, (pbx[1] + pbx[3]) / 2, cw, min(600, H // 2), 'crop100_pendant'),
                     crop_at(lay['chain_exits'][0]['x'] if lay['chain_exits'] else 0.3, 0.08, min(600, W // 2), min(400, H // 3), 'crop100_chaintop'),
                     crop_at(0.8, 0.85, min(600, W // 2), min(400, H // 3), 'crop100_ground')]
    web_w = {'desktop': 720, 'mobile': 430, 'og': 600}[v]
    web = os.path.join(Q, '%s_web%d.png' % (v, web_w))
    im.convert('RGB').resize((web_w, round(H * web_w / W)), Image.LANCZOS).save(web)
    info['web_view'] = web
    rows.append(info)
    print(v, json.dumps({k: info[k] for k in ('width', 'height', 'bytes', 'icc', 'exact_size', 'focal_point',
                                                 'render_seconds', 'samples')}))
    print('   ', json.dumps(info['measure']))
    print('   ', json.dumps(info.get('ground_blue_minus_red_smoothed')), json.dumps(info['chain_exits']))

if len(which) == 3:
    man = [dict(file=r['file'], width=r['width'], height=r['height'], bytes=r['bytes'], slots=META[r['variant']]['slots'],
                alt=META[r['variant']]['alt'], focal_point=r['focal_point']) for r in rows]
    json.dump(man, open(os.path.join(OUT, 'manifest.json'), 'w'), indent=1)
    json.dump(rows, open(os.path.join(Q, 'qc.json'), 'w'), indent=1, default=str)
    print('manifest ->', os.path.join(OUT, 'manifest.json'))
