import sys, os
R='/tmp/claude-0/-home-user-parkdalebrass-revamp/e54d4393-a275-5163-bee1-b666adb65d3b/scratchpad/render2'
sys.path.insert(0,R); sys.path.insert(0,R+'/scenes/concepts')
import numpy as np
from PIL import Image
import pblib as pb, concepts as cc
src=R+'/final/raw/pb-concept-junction-detail.display.png'
out=R+'/final/raw/pb-concept-junction-detail.shoulder.png'
a=np.asarray(Image.open(src).convert('RGB')).astype(np.float64)/255.0
g=cc.level_edges(cc.grade(a), cc.GRADE['edge_lo'], cc.GRADE['edge_hi'])
m=g.max(axis=2); print('pre max',m.max(),'n>0.9',(m>0.9).sum(),'n>=1',(m>=1).sum())
t,c=0.90,0.975
m2=np.where(m>t, t+(c-t)*(1-np.exp(-(m-t)/(c-t))), m)
g=g*(m2/np.maximum(m,1e-6))[...,None]
print('post max',g.max())
rng=np.random.default_rng(11)
g=g*255.0+rng.uniform(-0.5,0.5,g.shape[:2])[...,None]
Image.fromarray(np.clip(np.round(g),0,255).astype(np.uint8),'RGB').save(out,compress_level=6)
pb.post_process(out, sys.argv[1], size=(1800,2250), vignette=0.0, grain=0.004, quality=88, seed=11, png_master=False)
