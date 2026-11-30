"""Write out/editorial/manifest.json for the editorial stand-in finals."""
import os, json
from PIL import Image

R = '/tmp/claude-0/-home-user-parkdalebrass-revamp/e54d4393-a275-5163-bee1-b666adb65d3b/scratchpad/render'
FIN = os.path.join(R, 'out', 'editorial', 'final')
ITEMS = [
    dict(name='pb-standin-editorial-desktop.jpg',
         slots=['homepage pb-editorial-banner image'],
         alt='Stand-in render: The Junction open cuff and The Bellwoods pendant on its cable chain '
             'in raw brass, a still life laid flat on cuffed raw denim and charcoal wool',
         focal_point='x=0.48 y=0.46 (fractions from top-left; cuff and pendant, inside the centre third)'),
    dict(name='pb-standin-editorial-mobile.jpg',
         slots=['homepage pb-editorial-banner image_mobile'],
         alt='Stand-in render: The Junction open cuff and The Bellwoods pendant on its cable chain '
             'in raw brass, a still life laid flat on raw denim above charcoal wool',
         focal_point='x=0.49 y=0.49 (fractions from top-left; cuff and pendant)'),
]
out = []
for it in ITEMS:
    p = os.path.join(FIN, it['name'])
    im = Image.open(p)
    out.append(dict(file=p, width=im.width, height=im.height, bytes=os.path.getsize(p),
                    slots=it['slots'], alt=it['alt'], focal_point=it['focal_point']))
mp = os.path.join(R, 'out', 'editorial', 'manifest.json')
with open(mp, 'w') as f:
    json.dump(out, f, indent=2)
print(json.dumps(out, indent=2))
