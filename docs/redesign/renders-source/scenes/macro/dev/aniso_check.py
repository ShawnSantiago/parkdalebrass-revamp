# Which way does Cycles stretch an anisotropic highlight? Tangent = UV U = world X.
import sys; sys.path.insert(0, '/tmp/claude-0/-home-user-parkdalebrass-revamp/e54d4393-a275-5163-bee1-b666adb65d3b/scratchpad/render')
import bpy, pblib as pb, numpy as np, math
from PIL import Image
for rot in (0.0, 0.25):
    pb.setup_scene(200, 200, 16, view_transform='Standard', white_balance_k=None)
    mat, nt, bsdf, nb = pb._new_mat('m')
    bsdf.inputs['Metallic'].default_value = 1.0
    bsdf.inputs['Roughness'].default_value = 0.3
    tg = nb.node('ShaderNodeTangent', {'direction_type': 'UV_MAP', 'uv_map': 'UVMap'})
    nb.set(bsdf, 'Anisotropic', 0.9); nb.set(bsdf, 'Anisotropic Rotation', rot)
    nb.set(bsdf, 'Tangent', tg.outputs['Tangent'])
    pb.ground(mat, size=(400, 400))
    ld = bpy.data.lights.new('p', 'POINT'); ld.energy = 2e6; ld.shadow_soft_size = 1
    ob = bpy.data.objects.new('p', ld); ob.location = (0, 100, 100); bpy.context.scene.collection.objects.link(ob)
    pb.camera(look_at=(0, 0, 0), distance=150, elevation_deg=45, focal_mm=20, fstop=None)
    pb.render('/tmp/claude-0/-home-user-parkdalebrass-revamp/e54d4393-a275-5163-bee1-b666adb65d3b/scratchpad/render/out/macro/tests/aniso_rot%g.png' % rot)
