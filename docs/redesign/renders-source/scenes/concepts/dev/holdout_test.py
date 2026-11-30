"""Does an object holdout (ground) still show up in the metal's reflections? Compare piece pixels."""
import sys, os
sys.path.insert(0, '/tmp/claude-0/-home-user-parkdalebrass-revamp/e54d4393-a275-5163-bee1-b666adb65d3b/scratchpad/render/scenes/concepts')
import numpy as np, bpy
import concepts as C
out = os.path.join(C.R, 'out', 'concepts', 'dev')
os.makedirs(out, exist_ok=True)
S = dict(C.SET); S['fstop_ref'] = None
def go(tag, holdout):
    sc = C.pb.setup_scene(256, 320, 24, seed=3, exposure=S['exposure'], view_transform='Standard', look='None', white_balance_k=S['white_balance'])
    built = C.PIECES['brockton']()
    cam = C.pb.camera(look_at=(0,0,0), distance=100, elevation_deg=S['elevation'], focal_mm=100, fstop=None, name='c')
    st = C.frame_subject(cam, built['subject'], 256, 320, S['fill'], S['centre'], S['elevation'], 0)
    s = st['frame_w'] / S['ref_frame_w']
    g = C.pb.ground(C.concept_linen(8, 1, 1.65, (1, 1.093, 1.255)), size=(600, 600))
    k = S['key']
    C.pb.key_light(target=tuple(st['look_at']), distance=k['distance']*s, size=(k['size'][0]*s, k['size'][1]*s), fill=k['fill'], cards=False, env=S['env'])
    C.pb.reflector_cards(tuple(st['look_at']), strength=2.0, distance=300*s, back_elevation_deg=S['back_elevation'])
    if holdout:
        g.is_holdout = True
        sc.render.film_transparent = True
        sc.render.image_settings.color_mode = 'RGBA'
    sc.render.image_settings.file_format = 'OPEN_EXR'
    sc.render.image_settings.color_depth = '32'
    p = os.path.join(out, 'holdout_%s.exr' % tag)
    sc.render.filepath = p
    bpy.ops.render.render(write_still=True)
    im = bpy.data.images.load(p)
    a = np.empty(256*320*4, np.float32); im.pixels.foreach_get(a)
    return a.reshape(320, 256, 4)
A = go('normal', False)
B = go('holdout', True)
m = B[..., 3] > 0.999
print('piece px', m.sum(), 'mean normal', A[m][:, :3].mean(0), 'mean holdout', B[m][:, :3].mean(0))
d = np.abs(A[m][:, :3] - B[m][:, :3]).mean(0)
print('mean abs diff', d, 'rel', d / A[m][:, :3].mean(0))
# lower half of the ring (reflects the ground most)
rows = np.where(m.any(1))[0]; lo = rows.min() + (rows.max()-rows.min())*2//3
mm = m.copy(); mm[:lo] = False
print('lower third: normal', A[mm][:, :3].mean(0), 'holdout', B[mm][:, :3].mean(0))
