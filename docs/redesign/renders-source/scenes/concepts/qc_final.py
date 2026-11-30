"""QC for the concept finals: sizes, bytes, colour bands, edges, thread texture, crops, grids,
mobile tile mock, and manifest.json."""
import sys, os, json
import numpy as np
from PIL import Image
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import cmeasure

R = '/tmp/claude-0/-home-user-parkdalebrass-revamp/e54d4393-a275-5163-bee1-b666adb65d3b/scratchpad/render'
F = os.path.join(R, 'out', 'concepts', 'final')
Q = os.path.join(F, 'qc')
os.makedirs(Q, exist_ok=True)
NAMES = ['junction', 'bellwoods', 'brockton', 'lansdowne']
META = dict(
    junction=dict(slots=['homepage pb_featured concept block: The Junction',
                         'homepage pb_category_tiles: bracelets tile'],
                  alt='Stand-in render: The Junction open cuff in raw brass, standing on its curve at a three-quarter view on charcoal linen'),
    bellwoods=dict(slots=['homepage pb_featured concept block: The Bellwoods',
                          'homepage pb_category_tiles: necklaces tile'],
                   alt='Stand-in render: The Bellwoods round pendant in raw brass, lying on charcoal linen with its cable chain curving out of frame'),
    brockton=dict(slots=['homepage pb_featured concept block: The Brockton',
                         'homepage pb_category_tiles: rings tile'],
                  alt='Stand-in render: The Brockton signet ring in raw brass, upright at a three-quarter view with its plain oval face toward the camera'),
    lansdowne=dict(slots=['homepage pb_featured concept block: The Lansdowne'],
                   alt='Stand-in render: The Lansdowne hammered band ring in raw brass, upright at a three-quarter view on charcoal linen'),
)
which = sys.argv[1:] or NAMES
rows = []
for n in which:
    jp = os.path.join(F, 'pb-standin-concept-%s.jpg' % n)
    if not os.path.exists(jp):
        print('missing', jp)
        continue
    im = Image.open(jp)
    W, H = im.size
    info = dict(file=jp, width=W, height=H, bytes=os.path.getsize(jp), mode=im.mode,
                icc=bool(im.info.get('icc_profile')), exif=bool(im.info.get('exif')),
                subsampling=None)
    m = cmeasure.measure(jp, quiet=True)
    info['measure'] = m
    bb = m.get('bbox')
    # focal point = centre of the framed piece (camera framing bbox; v up -> y down), as x,y fractions
    fj = json.load(open(os.path.join(F, 'raw', 'pb-standin-concept-%s.json' % n)))['framing']
    bu = fj['bbox_uv']
    info['focal_point'] = '%.2f,%.2f' % ((bu[0] + bu[2]) / 2, 1.0 - (bu[1] + bu[3]) / 2)
    info['piece_bbox_xy'] = [round(bu[0], 3), round(1 - bu[3], 3), round(bu[2], 3), round(1 - bu[1], 3)]
    info['render_seconds'] = round(fj.get('seconds', 0), 1)
    small = os.path.join(Q, n + '_web480.png')
    im.convert('RGB').resize((480, 600), Image.LANCZOS).save(small)
    info['measure_web480'] = cmeasure.measure(small, quiet=True)
    a = np.asarray(im.convert('RGB')).astype(float)
    info['min_rgb'] = a.reshape(-1, 3).min(0).tolist()
    info['max_rgb'] = a.reshape(-1, 3).max(0).tolist()
    info['clipped_px'] = int((a.max(-1) >= 254).sum())
    rows.append(info)
    # 100 % crops: piece detail and ground
    cx, cy = int(((bb[0] + bb[2]) / 2) * W) if bb else W // 2, int(((bb[1] + bb[3]) / 2) * H) if bb else H // 2
    im.crop((cx - 400, cy - 450, cx + 400, cy + 50)).save(os.path.join(Q, n + '_crop100_piece.png'))
    im.crop((W // 2 - 400, H - 420, W // 2 + 400, H)).save(os.path.join(Q, n + '_crop100_ground.png'))
    print(n, json.dumps({k: v for k, v in info.items() if k not in ('measure', 'measure_web480')}))
    print('   web480', json.dumps(info['measure_web480']))
    print('   ', json.dumps(m))
# grids on #121211 at 311 px card width
cards = {n: Image.open(os.path.join(F, 'pb-standin-concept-%s.jpg' % n)).convert('RGB') for n in NAMES
         if os.path.exists(os.path.join(F, 'pb-standin-concept-%s.jpg' % n))}
if len(cards) == 4:
    cw, ch, gap = 311, int(311 * 1.25), 16
    g4 = Image.new('RGB', (4 * cw + 5 * gap, ch + 2 * gap), (0x12, 0x12, 0x11))
    for i, n in enumerate(NAMES):
        g4.paste(cards[n].resize((cw, ch), Image.LANCZOS), (gap + i * (cw + gap), gap))
    g4.save(os.path.join(Q, 'grid4_311.png'))
    g3 = Image.new('RGB', (3 * cw + 4 * gap, ch + 2 * gap), (0x12, 0x12, 0x11))
    for i, n in enumerate(['junction', 'bellwoods', 'brockton']):
        g3.paste(cards[n].resize((cw, ch), Image.LANCZOS), (gap + i * (cw + gap), gap))
    g3.save(os.path.join(Q, 'grid3_311.png'))
    # mobile category tile: 70 x 70 box, object-fit contain, on #1B1A18, shown at 4x
    mt = Image.new('RGB', (3 * 70 * 4 + 4 * 40, 70 * 4 + 80), (0x12, 0x12, 0x11))
    for i, n in enumerate(['junction', 'bellwoods', 'brockton']):
        box = Image.new('RGB', (70, 70), (0x1B, 0x1A, 0x18))
        t = cards[n].resize((56, 70), Image.LANCZOS)
        box.paste(t, (7, 0))
        mt.paste(box.resize((280, 280), Image.NEAREST), (40 + i * (280 + 40), 40))
    mt.save(os.path.join(Q, 'mobile_tiles_70px_x4.png'))
if len(rows) and len(which) == 4:
    man = [dict(file=r['file'], width=r['width'], height=r['height'], bytes=r['bytes'],
                slots=META[n]['slots'], alt=META[n]['alt'], focal_point=r.get('focal_point', '0.50,0.50'))
           for n, r in zip(which, rows)]
    with open(os.path.join(R, 'out', 'concepts', 'manifest.json'), 'w') as f:
        json.dump(man, f, indent=1)
    with open(os.path.join(Q, 'qc.json'), 'w') as f:
        json.dump(rows, f, indent=1)
    print('manifest written')
