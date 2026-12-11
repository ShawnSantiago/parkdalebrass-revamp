"""Detail view: remove the stray sliver of the band's far side from the bottom-right corner by
cropping the graded master to its top-left 94% (same 4:5) and resampling to 1800x2250."""
import sys, os
R='/tmp/claude-0/-home-user-parkdalebrass-revamp/e54d4393-a275-5163-bee1-b666adb65d3b/scratchpad/render2'
sys.path.insert(0,R)
import numpy as np
from PIL import Image
import pblib as pb
src=os.path.join(R,'final','raw','pb-concept-lansdowne-detail.png')
tmp=os.path.join(R,'final','raw','pb-concept-lansdowne-detail.crop.png')
jpg=os.path.join(R,'final','pb-concept-lansdowne-detail.jpg')
im=Image.open(src).convert('RGB'); print(im.size)
W=1692; H=W*5//4
im.crop((0,0,W,H)).resize((1800,2250),Image.LANCZOS).save(tmp)
pb.post_process(tmp,jpg,size=(1800,2250),vignette=0.0,grain=0.004,quality=88,seed=11,png_master=False)
o=Image.open(jpg); b=np.asarray(o.convert('RGB')).astype(int)
print(o.size,bool(o.info.get('icc_profile')),os.path.getsize(jpg),'R>=254',int((b[...,0]>=254).sum()),'corner BR',b[-200:,-200:].mean().round(1),'BR max',b[-300:,-300:].max(),'bottom-left',b[-60:,:600].mean().round(1))
o.resize((600,750),Image.LANCZOS).save(os.path.join(os.path.dirname(__file__),'detail-600.png'))
