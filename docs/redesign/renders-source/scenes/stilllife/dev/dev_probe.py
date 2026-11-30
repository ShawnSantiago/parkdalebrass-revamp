import sys, numpy as np
sys.argv = ['x']
sys.path.insert(0, '/tmp/claude-0/-home-user-parkdalebrass-revamp/e54d4393-a275-5163-bee1-b666adb65d3b/scratchpad/render/scenes/stilllife')
import stilllife as S
import pblib as pb
pb.setup_scene(64, 64, 1)
C = S.VARIANTS['care']['cloth']
ob, sdf = S.folded_cloth_mesh(W=C['W'], D=C['D'], layer_t=C['layer_t'], corner_r=C['corner_r'], puff=C['puff'],
    wobble=C['wobble'], seed=C['seed'], res=C['res'], dents=[], lumps=C['lumps'], spring=C['spring'],
    mirror=C['mirror'], stagger=C['stagger'], edge_wander=C['edge_wander'])
# vertical slices near the front-left corner (object coords: front = +X, roll = -Y)
for y in (-30.0, -28.0, -26.0, -24.0, -20.0):
    print('y=%.1f' % y)
    xs = np.arange(36.0, 43.01, 0.25)
    for z in np.arange(1.6, -0.01, -0.2):
        d = sdf(xs, np.full_like(xs, y), np.full_like(xs, z))
        print('  z=%.1f ' % z + ''.join('#' if v < 0 else '.' for v in d))
