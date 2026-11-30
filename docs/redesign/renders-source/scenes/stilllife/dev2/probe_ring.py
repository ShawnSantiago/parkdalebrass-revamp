import sys, math
R = '/tmp/claude-0/-home-user-parkdalebrass-revamp/e54d4393-a275-5163-bee1-b666adb65d3b/scratchpad/render'
sys.path.insert(0, R + '/scenes/stilllife')
V = sys.argv[1]
sys.argv = ['x', V, '--test', '--samples', '1', '--size', '64x80']
import bpy
from mathutils import Vector
import stilllife as S, pblib as pb
def fake_render(path, scene=None):
    sc = bpy.context.scene
    dg = bpy.context.evaluated_depsgraph_get()
    ring = bpy.data.objects.get('brockton_signet')
    top = S.face_top(ring)
    cam = sc.camera.matrix_world.translation
    for dx in (-5, 0, 5):
        p = top + Vector((0, dx, 0))
        v = (p - cam).normalized()
        r = Vector((v.x, v.y, -v.z))
        hit, loc, nrm, idx, ob, mat = sc.ray_cast(dg, p + r * 0.3, r)
        print('face pt', tuple(round(c, 1) for c in p), 'mirror el %.1f' % math.degrees(math.asin(r.z)), '->', ob.name if hit else None, tuple(round(c, 1) for c in loc) if hit else '')
    c = bpy.data.objects['pb_ring_card']
    print('card at', tuple(round(x, 1) for x in c.location), 'cam', tuple(round(x, 1) for x in cam))
    return 0.0
pb.render = fake_render
args = S.argparse.Namespace(names=[V], final=False, samples=1, size='64x80', seed=None, set=None, test=True, tag='_dbg', border=None, topdown=False, topdown_scale=200.0)
S.run(V, args)
