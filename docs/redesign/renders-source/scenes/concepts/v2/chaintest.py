import sys, json; sys.argv=['x']
sys.path.insert(0, '/tmp/claude-0/-home-user-parkdalebrass-revamp/e54d4393-a275-5163-bee1-b666adb65d3b/scratchpad/render/scenes/concepts')
import concepts as C, numpy as np
pb=C.pb
W,H=480,600
sc=pb.setup_scene(W,H,8)
b=C.build_bellwoods()
cam=pb.camera(look_at=(0,0,0),distance=100,elevation_deg=34,fstop=None,name='c')
st=C.frame_subject(cam,b['subject'],W,H,0.52,(0.5,0.45),34,0)
c,ax,ri,ro=pb.pendant_bail_frame(b['pendant'])
def resample(P,step=0.5):
    d=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))]
    s=np.arange(0,d[-1],step)
    return np.stack([np.interp(s,d,P[:,0]),np.interp(s,d,P[:,1])],1), s
def radii(P):
    Q,s=resample(P)
    Q2=Q[::4]  # 2 mm spacing
    a,b_,c_=Q2[:-2],Q2[1:-1],Q2[2:]
    ab=np.linalg.norm(b_-a,axis=1); bc=np.linalg.norm(c_-b_,axis=1); ca=np.linalg.norm(a-c_,axis=1)
    cr=np.abs((b_-a)[:,0]*(c_-a)[:,1]-(b_-a)[:,1]*(c_-a)[:,0])
    r=np.where(cr>1e-9, ab*bc*ca/(2*cr+1e-12), np.inf)
    i=int(np.argmin(r)); return round(float(r[i]),2), round(float(s[::4][i+1]),1)
variants=json.loads(sys.stdin.read())
for V in variants:
    C.CHAIN.update(V)
    L,Rr,ri_,li_=C.chain_paths(cam,W,H,c,np.array(ax))
    def ang(curve,k):
        d=(curve[k]-curve[0])*np.array([W,H]); return round(float(np.degrees(np.arctan2(d[1],abs(d[0])))),1)
    inb=int(((np.vstack([ri_,li_])[:,0]<0.37)&(np.vstack([ri_,li_])[:,1]>0.86)).sum())
    far_l=L[np.linalg.norm(L-L[0],axis=1)>8]; far_r=Rr[np.linalg.norm(Rr-Rr[0],axis=1)>8]
    sep=float(np.min(np.linalg.norm(far_l[:,None]-far_r[None],axis=2)))
    print(json.dumps(V), 'R', radii(Rr), 'L', radii(L), 'dep', ang(ri_,40), ang(li_,40), 'badge', inb, 'sep %.1f'%sep,
          'exitR v %.2f'%np.interp(1.0, ri_[:,0], ri_[:,1]), 'exitL u %.2f'%np.interp(1.0, li_[100:,1], li_[100:,0]))
