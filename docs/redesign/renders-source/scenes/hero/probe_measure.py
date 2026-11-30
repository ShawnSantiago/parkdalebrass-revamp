import sys
from PIL import Image; import numpy as np
a=np.asarray(Image.open(sys.argv[1]).convert('RGB')).astype(float)
H,W,_=a.shape
def m(x0,y0,x1,y1): r=a[int(y0*H):int(y1*H),int(x0*W):int(x1*W)].reshape(-1,3); return np.round(r.mean(0),1).tolist()
out={}
for nm,b in [('centre',(.4,.4,.6,.6)),('pend zone',(.28,.48,.5,.65)),('ring zone',(.5,.32,.68,.55)),('left edge',(0,.4,.05,.6)),('right edge',(.95,.4,1,.6)),('top edge',(.4,0,.6,.05)),('bottom',(.4,.95,.6,1)),('TL',(0,0,.08,.08)),('TR',(.92,0,1,.08)),('BL',(0,.92,.08,1)),('BR',(.92,.92,1,1)), ('left45',(0,.2,.45,.8))]: out[nm]=m(*b)
print(out)
L=a.mean(2); print('row50', np.round(L[int(.5*H)][::max(1,W//16)]).astype(int).tolist()); print('col50', np.round(L[:,int(.5*W)][::max(1,H//16)]).astype(int).tolist())
# grey card: pixels with L>60 and low chroma
g=(L>60)&((a.max(2)-a.min(2))<25)
if g.sum()>20: print('greycard', np.round(a[g].mean(0),1).tolist(), int(g.sum()))
