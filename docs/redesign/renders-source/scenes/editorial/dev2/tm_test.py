"""Check: (1) Standard view, 16-bit PNG at exposure -5 + numpy Khronos == Blender Khronos at -1.
(2) anisotropy direction convention in Blender 5.3 Principled."""
import sys, os, math
R = '/tmp/claude-0/-home-user-parkdalebrass-revamp/e54d4393-a275-5163-bee1-b666adb65d3b/scratchpad/render'
sys.path.insert(0, R)
import numpy as np, bpy
import pblib as pb
from PIL import Image
OUT = R + '/out/editorial/tests'

def scene():
    sc = pb.setup_scene(320, 240, 32, seed=1, white_balance_k=5400)
    pb.ground(pb.raw_denim(rotation_deg=8), size=(300, 300))
    c = pb.open_cuff(material=pb.raw_brass(0.6))
    pb.set_pose(c, (0, 0, 0), (0, 0, -30)); pb.rest_on_ground(c, sink=0.1)
    pb.key_light(target=(0, 0, 3), azimuth_deg=-78, elevation_deg=19, distance=800, size=(380, 560), intensity=1.25, temperature=4900, spread_deg=50)
    pb.camera(look_at=(0, 0, 3), distance=pb.frame_distance(110, 1.0, aspect=320/240), elevation_deg=62, fstop=None)
    return sc

which = sys.argv[1]
if which == 'tm':
    sc = scene()
    pb.render(OUT + '/tm_khronos.png')
    sc.view_settings.view_transform = 'Standard'; sc.view_settings.look = 'None'
    sc.view_settings.exposure = -5.0
    sc.render.image_settings.color_depth = '16'
    sc.render.dither_intensity = 0.0
    pb.render(OUT + '/tm_std16.png')
elif which == 'aniso':
    # flat plane brushed along U = X, small light: which way does the highlight stretch?
    sc = pb.setup_scene(300, 300, 32, seed=1, white_balance_k=0)
    V = np.array([[-150,-150,0],[150,-150,0],[150,150,0],[-150,150,0]], float)
    mat, nt, bsdf, nb = pb._new_mat('an')
    bsdf.inputs['Metallic'].default_value = 1.0
    nb.set(bsdf, 'Base Color', (0.8, 0.8, 0.8))
    nb.set(bsdf, 'Roughness', 0.3)
    tg = nb.node('ShaderNodeTangent', {'direction_type': 'UV_MAP', 'uv_map': 'UVMap'})
    nb.set(bsdf, 'Anisotropic', 0.8)
    nb.set(bsdf, 'Tangent', tg.outputs['Tangent'])
    pb._mesh_from_arrays('pl', V, np.array([[0,1,2,3]]), None, V[:, :2].copy(), materials=[mat])
    L = pb.area_light('k', (0,0,0), 180, 60, 200, (4, 4), 3.0, 5500, 180)
    pb.camera(look_at=(0,0,0), distance=400, elevation_deg=60, fstop=None, focal_mm=50)
    s = bsdf.inputs['Anisotropic']
    print('aniso range', s.bl_rna.properties['default_value'].soft_min, s.bl_rna.properties['default_value'].hard_min)
    pb.render(OUT + '/aniso_u.png')
