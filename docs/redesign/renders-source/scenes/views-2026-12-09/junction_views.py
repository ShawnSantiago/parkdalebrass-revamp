"""Parkdale Brass concepts: two more views of The Junction open cuff (same model, material, ground,
light set, grade and post chain as concepts.py; only the pose / framing change).

  side   : the cuff standing as in the first view, turned so the camera looks through the oval:
           the C profile, the opening and the band thickness.
  detail : the first view's pose, camera moved in on one rounded end. Lights stay where they are
           in the first view (scaled and aimed for the whole cuff), so it reads as the same set-up.

Usage: python junction_views.py side|detail [--draft|--final] [--size WxH] [--samples N]
       [--set key=json] [--suffix S] [--frame-only]
"""
import sys, os, math, json, argparse
R = '/tmp/claude-0/-home-user-parkdalebrass-revamp/e54d4393-a275-5163-bee1-b666adb65d3b/scratchpad/render2'
sys.path.insert(0, R)
sys.path.insert(0, os.path.join(R, 'scenes', 'concepts'))
import numpy as np
import bpy
from mathutils import Vector, Matrix
import pblib as pb
import cmodels as cm
import concepts as cc

HERE = os.path.dirname(os.path.abspath(__file__))
FINAL = os.path.join(R, 'final')

VIEWS = dict(
    side=dict(out='pb-concept-junction-side', turn=-10.0, tilt=0.0, fill=0.58, centre=(0.5, 0.5),
              end=None),
    detail=dict(out='pb-concept-junction-detail', turn=42.0, tilt=14.0, fill=0.62, centre=(0.5, 0.45),
                end='right', end_len=22.0, hero_light=True, ground_samples=40),
)


def build_cuff(V):
    cuff = cm.junction_cuff(cm.raw_brass_cuff())
    M = Matrix.Rotation(math.radians(V['tilt']), 4, 'X') @ cc._pose_matrix(-90, 0, V['turn'])
    cuff.matrix_world = M
    bpy.context.view_layer.update()
    pb.rest_on_ground(cuff, sink=0.12)
    return cuff


def end_points(cuff, which, length):
    """World vertices within `length` mm (arc length) of one tip. UV.u = arc length s."""
    me = cuff.data
    uv = np.empty(len(me.loops) * 2, np.float32)
    me.uv_layers[0].data.foreach_get('uv', uv)
    uv = uv.reshape(-1, 2)
    li = np.empty(len(me.loops), np.int32)
    me.loops.foreach_get('vertex_index', li)
    s = np.zeros(len(me.vertices), np.float32)
    s[li] = uv[:, 0]
    P = pb.world_vertices(cuff)
    sel = {}
    sel['pos'] = P[s > s.max() - length]
    sel['neg'] = P[s < s.min() + length]
    return sel


def render_view(view, W, H, samples, seed, out_png, overrides=None, frame_only=False):
    V = dict(VIEWS[view])
    S = dict(cc.SET)
    if overrides:
        for k, v in overrides.items():
            if k in V or k in ('end_len', 'hero_light', 'fstop', 'ground_samples'):
                V[k] = v
            else:
                S[k] = v
    sc = pb.setup_scene(W, H, samples, seed=seed, exposure=S['exposure'],
                        view_transform=S['view_transform'], look='None',
                        white_balance_k=S['white_balance'])
    cuff = build_cuff(V)
    cam = pb.camera(look_at=(0, 0, 0), distance=100, elevation_deg=S['elevation'],
                    azimuth_deg=S['azimuth'], focal_mm=S['focal'], fstop=None,
                    sensor_mm=S['sensor'], name='concept_cam')
    # whole-cuff framing first (gives the first view's light scale and target)
    st0 = cc.frame_subject(cam, [cuff], W, H, 0.58, (0.5, 0.5), S['elevation'], S['azimuth'])
    if V.get('end'):
        ends = end_points(cuff, V['end'], V['end_len'])
        # 'left' = the tip that sits left in the whole-cuff image
        ul = {k: float(cc.project(cam, p, W, H)[0].mean()) for k, p in ends.items()}
        key = min(ul, key=ul.get) if V['end'] == 'left' else max(ul, key=ul.get)
        pts = ends[key]
        proxy = pb._mesh_from_arrays('frame_proxy', pts[:: max(1, len(pts) // 20000)],
                                     np.zeros((0, 3), int), None, None, materials=[])
        proxy.hide_render = True
        st = cc.frame_subject(cam, [proxy], W, H, V['fill'], tuple(V['centre']), S['elevation'], S['azimuth'])
    else:
        st = cc.frame_subject(cam, [cuff], W, H, V['fill'], tuple(V['centre']), S['elevation'], S['azimuth'])
    if V.get('hero_light'):
        s, target = st0['frame_w'] / S['ref_frame_w'], Vector(st0['look_at'])
    else:
        s, target = st['frame_w'] / S['ref_frame_w'], Vector(st['look_at'])
    # the piece's own image bbox (pass-B crop), clipped to the frame
    u, v = cc.project(cam, cc.subject_points([cuff]), W, H)
    pb_box = [float(np.clip(x, 0, 1)) for x in (u.min(), v.min(), u.max(), v.max())]
    st.update(view=view, scale=s, piece_bbox_uv=[float(u.min()), float(v.min()), float(u.max()), float(v.max())],
              light_target=list(target), pose=dict(turn=V['turn'], tilt=V['tilt']))
    if frame_only:
        print('FRAMING', json.dumps(st))
        return st
    fstop = V.get('fstop') or cc.FRAMING['junction']['fstop_ref'] / (st0['frame_w'] / S['ref_frame_w'])
    cd = cam.data
    cd.dof.use_dof = True
    cd.dof.aperture_fstop = fstop * sc.unit_settings.scale_length
    cd.dof.aperture_blades = 7
    cd.dof.aperture_rotation = math.radians(12)
    cd.dof.focus_distance = st['distance']
    g = S['ground']
    gsize = max(500.0, 14.0 * st0['frame_w'])
    ground = pb.ground(cc.concept_linen(rotation_deg=g['rotation'], seed=g['seed'], tone=g['tone'],
                                        tint=tuple(g['tint'])),
                       size=(gsize, gsize), location=(float(target.x), float(target.y)))
    built = dict(subject=[cuff], piece=[cuff], face_normal=None)
    cc.light_set(S, target, s, ground, 'junction', built, cam)
    st.update(fstop=fstop, size=[W, H], samples=samples, seed=seed, stack=True)
    print('FRAMING', json.dumps(st), flush=True)
    raw = os.path.splitext(out_png)[0] + '.display.png'
    # optional lower sample count for pass A (the defocused ground only); the piece keeps `samples`
    a_spp = V.get('ground_samples')
    if a_spp:
        _orig = cc._render_exr

        def _rx(sc_, path, rgba):
            sc_.cycles.samples = int(a_spp) if path.endswith('.A.exr') else samples
            return _orig(sc_, path, rgba)
        cc._render_exr = _rx
        st['ground_samples'] = int(a_spp)
    secs = cc.render_passes(sc, cam, ground, [cuff], raw, True, bbox_uv=pb_box)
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
        png = os.path.join(HERE, 'drafts', name + '-draft.png')
        render_view(a.view, W, H, samples, a.seed, png, ov, a.frame_only)


if __name__ == '__main__':
    main(sys.argv[1:])
