import sys, math
sys.path.insert(0, '/tmp/claude-0/-home-user-parkdalebrass-revamp/e54d4393-a275-5163-bee1-b666adb65d3b/scratchpad/render')
import bpy, numpy as np
import pblib as pb
from mathutils import Vector
from PIL import Image
out = '/tmp/claude-0/-home-user-parkdalebrass-revamp/e54d4393-a275-5163-bee1-b666adb65d3b/scratchpad/render/out/hero/tests/scrim_%s.png'
EL, AZ, D = 32.0, -62.0, 420.0
def scrim(zg, r0, r1, tmin, center=(0, 0)):
    h = Vector(pb._sph(AZ, 0, 1.0)); off = zg / math.tan(math.radians(EL))
    c = Vector((center[0], center[1], zg)) + h * off
    V = np.array([[-500, -500, 0], [500, -500, 0], [500, 500, 0], [-500, 500, 0]], float)
    mat, nt, bsdf, nb = pb._new_mat('scrim'); o = nt.nodes.get('Material Output'); nt.nodes.remove(bsdf)
    tr = nb.node('ShaderNodeBsdfTransparent')
    x, y, _ = nb.sep(pb._coords(nb, 'Object'))
    r = nb.sqrt(nb.add(nb.mul(x, x), nb.mul(y, y)))
    T = nb.add(tmin, nb.mul(nb.sub(1.0, nb.ss(r, r0, r1)), 1.0 - tmin))
    nb.set(tr, 'Color', nb.vec(T, T, T)); nb.L.new(tr.outputs[0], o.inputs['Surface'])
    ob = pb._mesh_from_arrays('scrim', V, np.array([[0, 1, 2, 3]]), None, V[:, :2].copy(), materials=[mat])
    ob.location = c
    ob.visible_camera = False; ob.visible_diffuse = False
    return ob
for tag, sz, zg, r0, r1, tmin in [('none', (300, 400), None, 0, 0, 0), ('z35', (300, 400), 35, 25, 70, 0.15), ('z35b', (300, 400), 35, 35, 90, 0.2)]:
    pb.setup_scene(160, 160, 16, exposure=-1.0, white_balance_k=5000)
    mat, nt, bsdf, nb = pb._new_mat('g'); nb.set(bsdf, 'Base Color', (0.18, 0.18, 0.18)); nb.set(bsdf, 'Roughness', 1.0)
    pb.ground(mat, size=(800, 800))
    pb.area_light('key', (0, 0, 0), AZ, EL, D, sz, 1.0, 5000, 90)
    if zg: scrim(zg, r0, r1, tmin)
    pb.camera(look_at=(0, 0, 0), distance=1000, elevation_deg=89.9, focal_mm=50, fstop=None)  # 720 mm field -> 4.5 mm/px
    p = out % tag; pb.render(p)
    a = np.asarray(Image.open(p).convert('L')).astype(float)
    print(tag, 'centre', round(a[78:82, 78:82].mean(), 1), 'row(9mm)', np.round(a[80, 40:121:2]).astype(int).tolist())
    print(tag, 'col(9mm)', np.round(a[40:121:2, 80]).astype(int).tolist())
