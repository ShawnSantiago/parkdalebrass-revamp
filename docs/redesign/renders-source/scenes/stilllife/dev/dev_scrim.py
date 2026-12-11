import sys, math, numpy as np
sys.argv = ['x', sys.argv[1] if len(sys.argv) > 1 else 'story', '--test', '--tag', '_dbg', '--samples', '1', '--size', '64x80']
sys.path.insert(0, '/tmp/claude-0/-home-user-parkdalebrass-revamp/e54d4393-a275-5163-bee1-b666adb65d3b/scratchpad/render/scenes/stilllife')
V = sys.argv[1]
import bpy
from mathutils import Vector
import stilllife as S, pblib as pb
orig_render = pb.render
def fake_render(path, scene=None):
    sc = bpy.context.scene
    dg = bpy.context.evaluated_depsgraph_get()
    scr = bpy.data.objects.get('pb_face_scrim')
    print('scrim loc', tuple(round(v, 1) for v in scr.location), 'vis glossy', scr.visible_glossy)
    ring = bpy.data.objects.get('brockton_signet')
    W = pb.world_vertices(ring)
    top = Vector(W[W[:, 2] > W[:, 2].max() - 0.05].mean(0))
    cam = sc.camera.matrix_world.translation
    v = cam - top
    r = Vector((-v.x, -v.y, v.z)).normalized()
    hit, loc, nrm, idx, ob, mat = sc.ray_cast(dg, top + r * 0.5, r)
    print('cam', tuple(round(c, 1) for c in cam), 'face top', tuple(round(c, 1) for c in top))
    print('mirror ray hits', hit, ob.name if ob else None, tuple(round(c, 1) for c in loc) if hit else None)
    for o in bpy.data.objects:
        if o.name.startswith('pb_card') or o.name.startswith('pb_face'):
            print('  ', o.name, tuple(round(c, 1) for c in o.location))
    return 0.0
pb.render = fake_render
args = S.argparse.Namespace(names=[V], final=False, samples=1, size='64x80', seed=None, set=None,
                            test=True, tag='_dbg', border=None, topdown=False, topdown_scale=200.0)
S.run(V, args)
