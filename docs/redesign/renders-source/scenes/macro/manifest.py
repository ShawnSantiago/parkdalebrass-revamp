"""Write out/macro/manifest.json for the macro finals (file, width, height, bytes, slots, alt,
focal_point).  Focal points come from qc.json (luminance-weighted centroid of the metal)."""
import os, json
from PIL import Image

R = '/tmp/claude-0/-home-user-parkdalebrass-revamp/e54d4393-a275-5163-bee1-b666adb65d3b/scratchpad/render'
F = os.path.join(R, 'out', 'macro', 'final')
qc = json.load(open(os.path.join(F, 'qc', 'qc.json')))

ITEMS = [
    dict(name='pb-standin-material-macro',
         slots=['homepage "A material with character" (pb-split image; about square on desktop, '
                '39:28 crop on mobile; sits on the royal green panel)'],
         alt='Stand-in render: The Brockton signet ring in raw brass, an extreme close-up of the brushed '
             'satin shoulder meeting the polished face and its eased edge'),
    dict(name='pb-standin-finishes',
         slots=['Why Brass page "Raw, coated and plated" section image (about square, centre-weighted)'],
         alt='Stand-in render: The Brockton signet ring in raw brass beside the same ring in chrome plate, '
             'close and low on dark slate'),
]

out = []
for it in ITEMS:
    p = os.path.join(F, it['name'] + '.jpg')
    w, h = Image.open(p).size
    c = qc[it['name']]['subject']['centroid']
    out.append(dict(file=p, width=w, height=h, bytes=os.path.getsize(p), slots=it['slots'], alt=it['alt'],
                    focal_point='%.2f,%.2f' % (c[0], c[1])))
json.dump(out, open(os.path.join(R, 'out', 'macro', 'manifest.json'), 'w'), indent=1)
print(json.dumps(out, indent=1))
