"""Quick geometry previews of the v2 concept models. usage: preview.py name [view]"""
import sys, os, math
R = '/tmp/claude-0/-home-user-parkdalebrass-revamp/e54d4393-a275-5163-bee1-b666adb65d3b/scratchpad/render'
sys.path.insert(0, R); sys.path.insert(0, R + '/scenes/concepts')
import numpy as np
import pblib as pb
import cmodels as cm
name = sys.argv[1]
el = float(sys.argv[2]) if len(sys.argv) > 2 else 30
az = float(sys.argv[3]) if len(sys.argv) > 3 else 0
size = int(sys.argv[4]) if len(sys.argv) > 4 else 420
sc = pb.setup_scene(size, size, 16, seed=1)
if name == 'cuff':
    o = cm.junction_cuff(cm.raw_brass_cuff()); pb.set_pose(o, (0, 0, 0), (0, 0, 0)); d = 110
elif name == 'signet':
    o = cm.brockton_signet(cm.raw_brass_body(), cm.polished_face()); pb.set_pose(o, (0, 0, 0), (0, 0, 0)); d = 32
elif name == 'band':
    o = cm.lansdowne_band(cm.hammered_brass()); pb.set_pose(o, (0, 0, 0), (0, 0, 0)); d = 30
elif name == 'pendant':
    o = cm.bellwoods_pendant(cm.polished_face()); pb.set_pose(o, (0, 0, 0), (0, 0, 0)); d = 30
W = pb.world_vertices(o)
lo, hi = W.min(0), W.max(0)
print('BBOX', name, (hi - lo).round(2), lo.round(2), hi.round(2))
c = tuple((lo + hi) / 2)
pb.ground(pb.matte_black_card(), size=(600, 600), z=lo[2] - 0.01)
pb.key_light(target=c, back_elevation_deg=20)
pb.camera(look_at=c, distance=pb.frame_distance(d, 0.8, aspect=1.0), elevation_deg=el, azimuth_deg=az, fstop=None)
out = R + '/out/concepts/work/prev_%s_%d_%d.png' % (name, el, az)
pb.render(out)
