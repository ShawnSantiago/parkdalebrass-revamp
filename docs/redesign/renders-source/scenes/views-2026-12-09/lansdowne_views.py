"""Parkdale Brass concepts: two more views of The Lansdowne hammered band (same model, material,
ground, light set, grade and post chain as concepts.py; only the pose / framing change).

  side   : the band lying flat on the linen, seen from the set's camera: the top edge (wall
           thickness), the inner surface on the far side, the hammered outside on the near side.
  detail : the band upright as in the first view but turned to 45 deg (first view: 28); the camera stays where the whole-band framing
           puts it and the lens is lengthened / shifted onto a window of that image (a true optical
           crop: same perspective, same light, same aperture diameter). Lights stay scaled and
           aimed for the whole band, so it reads as the same set-up.

Usage: python lansdowne_views.py side|detail [--draft|--final] [--size WxH] [--samples N]
       [--set key=json] [--suffix=S] [--frame-only]
"""
import sys, os, math, json, argparse
R = '/tmp/claude-0/-home-user-parkdalebrass-revamp/e54d4393-a275-5163-bee1-b666adb65d3b/scratchpad/render2'
sys.path.insert(0, R)
sys.path.insert(0, os.path.join(R, 'scenes', 'concepts'))
import numpy as np
import bpy
from mathutils import Vector
import pblib as pb
import cmodels as cm
import concepts as cc

HERE = os.path.dirname(os.path.abspath(__file__))
FINAL = os.path.join(R, 'final')

VIEWS = dict(
    # rot = XYZ euler degrees (band axis = local Y). (90, 0, turn) lays it flat.
    side=dict(out='pb-concept-lansdowne-side', rot=(90.0, 0.0, 28.0), fill=0.58, centre=(0.5, 0.5),
              window=None),
    # window = (u centre, v centre (v up), width) as fractions of the whole-band image of this pose
    detail=dict(out='pb-concept-lansdowne-detail', rot=(0.0, 0.0, 45.0), fill=0.58, centre=(0.5, 0.5),
                window=(0.27, 0.56, 0.42)),
)
VKEYS = ('rot', 'fill', 'centre', 'window', 'fstop', 'sink')


def build_band(V):
    band = cm.lansdowne_band(cm.hammered_brass())
    pb.set_pose(band, (0, 0, 0), tuple(V['rot']))
    pb.rest_on_ground(band, sink=V.get('sink', 0.2))
    return band


def render_view(view, W, H, samples, seed, out_png, overrides=None, frame_only=False):
    V = dict(VIEWS[view])
    S = dict(cc.SET)
    for k, v in (overrides or {}).items():
        (V if k in VKEYS else S)[k] = v
    sc = pb.setup_scene(W, H, samples, seed=seed, exposure=S['exposure'],
                        view_transform=S['view_transform'], look='None',
                        white_balance_k=S['white_balance'])
    band = build_band(V)
    cam = pb.camera(look_at=(0, 0, 0), distance=100, elevation_deg=S['elevation'],
                    azimuth_deg=S['azimuth'], focal_mm=S['focal'], fstop=None,
                    sensor_mm=S['sensor'], name='concept_cam')
    st = cc.frame_subject(cam, [band], W, H, V['fill'], tuple(V['centre']), S['elevation'], S['azimuth'])
    s, target = st['frame_w'] / S['ref_frame_w'], Vector(st['look_at'])
    fstop = V.get('fstop') or cc.FRAMING['lansdowne']['fstop_ref'] / s
    st = dict(st)
    st['whole_frame_w'] = st['frame_w']
    if V.get('window'):
        cu, cv, ww = V['window']
        cd = cam.data
        long_ = max(W, H)
        cd.shift_x = (cd.shift_x + (cu - 0.5) * W / long_) / ww
        cd.shift_y = (cd.shift_y + (cv - 0.5) * H / long_) / ww
        cd.lens = cd.lens / ww
        fstop = fstop / ww                       # same aperture diameter as the whole-band view
        bpy.context.view_layer.update()
        st.update(frame_w=st['frame_w'] * ww, lens=cd.lens, shift=[cd.shift_x, cd.shift_y])
    u, v = cc.project(cam, cc.subject_points([band], max_pts=200000), W, H)
    box = [float(np.clip(x, 0, 1)) for x in (u.min(), v.min(), u.max(), v.max())]
    st.update(view=view, scale=s, piece_bbox_uv=[float(u.min()), float(v.min()), float(u.max()), float(v.max())],
              light_target=list(target), rot=list(V['rot']), fstop=fstop)
    if frame_only:
        print('FRAMING', json.dumps(st))
        return st
    cd = cam.data
    cd.dof.use_dof = True
    cd.dof.aperture_fstop = fstop * sc.unit_settings.scale_length
    cd.dof.aperture_blades = 7
    cd.dof.aperture_rotation = math.radians(12)
    cd.dof.focus_distance = st['distance']
    g = S['ground']
    gsize = max(500.0, 14.0 * st['whole_frame_w'])
    ground = pb.ground(cc.concept_linen(rotation_deg=g['rotation'], seed=g['seed'], tone=g['tone'],
                                        tint=tuple(g['tint'])),
                       size=(gsize, gsize), location=(float(target.x), float(target.y)))
    built = dict(subject=[band], piece=[band], face_normal=None)
    cc.light_set(S, target, s, ground, 'lansdowne', built, cam)
    st.update(size=[W, H], samples=samples, seed=seed, stack=True)
    print('FRAMING', json.dumps(st), flush=True)
    raw = os.path.splitext(out_png)[0] + '.display.png'
    secs = cc.render_passes(sc, cam, ground, [band], raw, True, bbox_uv=box)
    cc.grade_png(raw, out_png, seed=seed)
    st['seconds'] = secs
    with open(os.path.splitext(out_png)[0] + '.json', 'w') as f:
        json.dump(dict(set=S, view=V, framing=st, grade=cc.GRADE), f, indent=1, default=str)
    return st


def main(argv):
    ap = argparse.ArgumentParser()
    ap.add_argument('view', choices=list(VIEWS))
    ap.add_argument('--draft', action='store_true')
    ap.add_argument('--final', action='store_true')
    ap.add_argument('--frame-only', action='store_true')
    ap.add_argument('--size')
    ap.add_argument('--samples', type=int)
    ap.add_argument('--seed', type=int, default=11)
    ap.add_argument('--suffix', default='')
    ap.add_argument('--set', action='append', default=[])
    a = ap.parse_args(argv)
    W, H, samples = (1800, 2250, 64) if a.final else (600, 750, 32)
    if a.size:
        W, H = map(int, a.size.lower().split('x'))
    samples = a.samples or samples
    ov = {}
    for kv in a.set:
        k, v = kv.split('=', 1)
        ov[k] = json.loads(v)
    name = VIEWS[a.view]['out'] + a.suffix
    if a.final:
        png = os.path.join(FINAL, 'raw', name + '.png')
        render_view(a.view, W, H, samples, a.seed, png, ov, a.frame_only)
        if not a.frame_only:
            pb.post_process(png, os.path.join(FINAL, name + '.jpg'), size=(1800, 2250), vignette=0.0,
                            grain=0.004, quality=88, seed=a.seed, png_master=False)
    else:
        png = os.path.join(HERE, 'drafts', name + a.suffix * 0 + '-draft.png')
        render_view(a.view, W, H, samples, a.seed, png, ov, a.frame_only)


if __name__ == '__main__':
    main(sys.argv[1:])
