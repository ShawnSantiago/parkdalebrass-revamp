import sys, math, time
R = '/tmp/claude-0/-home-user-parkdalebrass-revamp/e54d4393-a275-5163-bee1-b666adb65d3b/scratchpad/render'
sys.path.insert(0, R); sys.path.insert(0, R + '/scenes/stilllife')
import numpy as np, bpy
import pblib as pb, slx
which = sys.argv[1]
out = R + '/out/stilllife/tests/v2_' + which + '.png'
if which == 'clasp':
    sc = pb.setup_scene(560, 700, 24, seed=1)
    pb.ground(slx.walnut2(seed=1), size=(300, 300))
    m = slx.metal2('c', pb.BRASS_RAW, 0.21)
    c1 = slx.lobster_clasp2(material=m, location=(-4, 0, 0))
    pb.rest_on_ground(c1)
    c2 = slx.lobster_clasp2(material=m, location=(5, -1, 0), rotation_deg=(0, 25, 0))
    pb.rest_on_ground(c2)
    pb.key_light(target=(0, 4, 0), azimuth_deg=-90, elevation_deg=30, distance=400, size=(200, 200), env=1.0)
    pb.camera(look_at=(0.5, 4.5, 0), distance=pb.frame_distance(24, 1.0), elevation_deg=70, focal_mm=100, fstop=None)
elif which == 'cloth':
    sc = pb.setup_scene(640, 800, 20, seed=1)
    pb.ground(slx.slate2(seed=2), size=(400, 400))
    ob, info = slx.polishing_cloth(creases=[(-6, -21, 80, 16, 0.7, 1.3), (6, -21, 95, 12, 0.5, 1.1)],
                                   dents=[(4, -2, 1.0, 5.5, 5.5)], material=None)
    ob.data.materials.append(slx.microfibre2(sheet_rect=info['sheet_rect']))
    ob.rotation_euler = (0, 0, math.radians(30))
    print('cloth verts', len(ob.data.vertices), 'bbox z', pb.world_vertices(ob)[:, 2].min(), pb.world_vertices(ob)[:, 2].max())
    pb.key_light(target=(0, 0, 3), azimuth_deg=-90, elevation_deg=20, distance=600, size=(300, 200), env=1.0)
    pb.camera(look_at=(0, 2, 2), distance=pb.frame_distance(90, 1.0), elevation_deg=34, focal_mm=100, fstop=None)
elif which == 'strip':
    sc = pb.setup_scene(640, 800, 20, seed=1)
    pb.ground(slx.walnut2(seed=3), size=(600, 600))
    m = slx.linen2(seed=5, tone=1.9, hem=dict(w=38.0, stitch_e=2.2, pitch=2.4))
    ob = slx.linen_strip2(m, (20, -60), 86.0, ridges=[(40, 4, 2.2, 7, 0.4), (100, -6, 1.6, 9, 0.5)], flat=[(20, 12, 9)])
    print('strip verts', len(ob.data.vertices))
    pb.key_light(target=(0, 0, 3), azimuth_deg=-90, elevation_deg=18, distance=600, size=(300, 200), env=1.0)
    pb.camera(look_at=(10, 10, 0), distance=pb.frame_distance(115, 1.0), elevation_deg=52, focal_mm=100, fstop=None)
t = time.time()
pb.render(out)
