# Look at the stock Brockton head/shoulder junction from a few views (grey clay, neutral light).
import sys, math
R = '/tmp/claude-0/-home-user-parkdalebrass-revamp/e54d4393-a275-5163-bee1-b666adb65d3b/scratchpad/render'
sys.path.insert(0, R); sys.path.insert(0, R + '/scenes/macro')
import bpy, pblib as pb
from PIL import Image
which = sys.argv[1] if len(sys.argv) > 1 else 'stock'
views = [(0, 28, 'front'), (-40, 22, 'q34'), (-90, 8, 'side'), (0, 5, 'frontlow')]
tiles = []
for az, el, tag in views:
    pb.setup_scene(400, 400, 12, seed=1)
    pb.ground(pb.matte_black_card(), size=(400, 400))
    mat, nt, bsdf, nb = pb._new_mat('clay')
    bsdf.inputs['Base Color'].default_value = (0.5, 0.5, 0.5, 1); bsdf.inputs['Roughness'].default_value = 0.5
    if which == 'stock':
        ring = pb.signet_ring(material=mat, face_material=mat)
    else:
        import macro
        ring = macro.brockton(mat, mat, **eval('dict(%s)' % (sys.argv[2] if len(sys.argv) > 2 else '')))
    pb.set_pose(ring, (0, 0, 0), (0, 0, 0)); pb.rest_on_ground(ring, sink=0.0)
    pb.key_light(target=(0, 0, 15), azimuth_deg=-50, elevation_deg=45, intensity=1.2, cards=False, env=0.0, fill=0.25)
    pb.camera(look_at=(0, 0, 17), distance=pb.frame_distance(22, 1.0, 100, aspect=1.0), elevation_deg=el, azimuth_deg=az, focal_mm=100, fstop=None)
    p = R + '/out/macro/tests2/geo_%s_%s.png' % (which, tag)
    pb.render(p); tiles.append(p)
sheet = Image.new('RGB', (800, 800))
for i, p in enumerate(tiles):
    sheet.paste(Image.open(p), ((i % 2) * 400, (i // 2) * 400))
sheet.save(R + '/out/macro/tests2/geo_%s_sheet.png' % which)
