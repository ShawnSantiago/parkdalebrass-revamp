import sys, math
sys.path.insert(0, '/tmp/claude-0/-home-user-parkdalebrass-revamp/e54d4393-a275-5163-bee1-b666adb65d3b/scratchpad/render')
import bpy, numpy as np
import pblib as pb
from mathutils import Vector
from PIL import Image
out = '/tmp/claude-0/-home-user-parkdalebrass-revamp/e54d4393-a275-5163-bee1-b666adb65d3b/scratchpad/render/out/hero/tests/spot_%s.png'
for tag, radius, soft, sq, cone in [('r10', 10, False, False, 22), ('r150', 150, False, False, 22), ('r150soft', 150, True, False, 22), ('r150sq', 150, False, True, 22), ('r150c60', 150, False, False, 60)]:
    pb.setup_scene(120, 120, 8, exposure=-1.0, white_balance_k=5000)
    mat, nt, bsdf, nb = pb._new_mat('g'); nb.set(bsdf, 'Base Color', (0.18, 0.18, 0.18)); nb.set(bsdf, 'Roughness', 1.0)
    pb.ground(mat, size=(600, 600))
    ld = bpy.data.lights.new('k', 'SPOT'); ld.shadow_soft_size = radius; ld.spot_size = math.radians(cone); ld.spot_blend = 1.0
    ld.energy = 4 * math.pi ** 2 * 420 ** 2; ld.use_soft_falloff = soft
    ob = bpy.data.objects.new('k', ld); tgt = Vector((0, 0, 0)); ob.location = tgt + pb._sph(-62, 32, 420); pb._aim(ob, tgt)
    if sq: ob.scale = (1, math.sin(math.radians(32)), 1)
    pb._link(ob)
    pb.camera(look_at=(0, 0, 0), distance=900, elevation_deg=89, focal_mm=50, fstop=None)
    p = out % tag
    pb.render(p)
    a = np.asarray(Image.open(p).convert('L')).astype(float)
    print(tag, 'centre', a[55:65, 55:65].mean(), 'row', np.round(a[60, ::8]), 'col', np.round(a[::8, 60]))
