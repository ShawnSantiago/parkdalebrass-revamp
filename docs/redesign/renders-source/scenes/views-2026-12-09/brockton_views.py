"""Parkdale Brass concepts: two more views of The Brockton signet ring (same model, material, ground,
light set, grade and post chain as concepts.py; only the pose / camera height / framing change).

  side   : the ring upright, seen along the finger axis (turned a few degrees): the profile of the
           head, the shoulders tapering into the shank, and the thickness of the face.
  detail : the first view's pose (turn 36, tipped 18 toward the lens), camera raised to look down
           onto the oval face and moved in. Lights stay where they are in the first view (scaled
           and aimed for the whole ring), so it reads as the same set-up.

Usage: python brockton_views.py side|detail [--draft|--final] [--size WxH] [--samples N]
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
    side=dict(out='pb-concept-brockton-side', turn=8.0, tilt=-10.0, fill=0.58, centre=(0.5, 0.5),
              face=False),
    detail=dict(out='pb-concept-brockton-detail', turn=36.0, tilt=18.0, fill=0.62, centre=(0.5, 0.5),
                face=True, elevation=62.0, hero_light=True, ground_focus=True,
                crease=dict(dot_min=0.97, zmin=10.3, iters=8, rings=3)),
)
VKEYS = ('reuse_a', 'ground_focus', 'crease', 'test_box', 'turn', 'tilt', 'fill', 'centre', 'face', 'hero_light', 'fstop', 'ground_samples', 'face_z',
         'top_strip')


def build_ring(V):
    sm = cm.signet_material(seed=0.43)
    ring = cm.brockton_signet(sm, sm)
    M = Matrix.Rotation(math.radians(V['tilt']), 4, 'X') @ cc._pose_matrix(0, 0, V['turn'])
    ring.matrix_world = M
    bpy.context.view_layer.update()
    pb.rest_on_ground(ring, sink=0.2)
    n = (M.to_3x3() @ Vector((0, 0, 1))).normalized()
    return ring, n


def soften_crease(ring, iters=6, rings=3, dot_min=0.92, zmin=8.5, pos_iters=0):
    """Shading-only fix for the stair-stepped line where the head wall meets the shoulders: the
    mesh normals come from the SDF gradient, which flips from one side of that sharp crease to the
    other vertex by vertex. Average the normals of the vertices on and next to the crease with
    their neighbours (no vertex moves unless pos_iters > 0; the shape is unchanged)."""
    me = ring.data
    nv = len(me.vertices)
    li = np.empty(len(me.loops), np.int32)
    me.loops.foreach_get('vertex_index', li)
    cn = np.empty(len(me.loops) * 3, np.float32)
    me.corner_normals.foreach_get('vector', cn)
    N = np.zeros((nv, 3), np.float64)
    N[li] = cn.reshape(-1, 3)
    co = np.empty(nv * 3, np.float32)
    me.vertices.foreach_get('co', co)
    co = co.reshape(-1, 3).astype(np.float64)
    ed = np.empty(len(me.edges) * 2, np.int32)
    me.edges.foreach_get('vertices', ed)
    ed = ed.reshape(-1, 2)
    d = (N[ed[:, 0]] * N[ed[:, 1]]).sum(1)
    bad = d < dot_min
    flag = np.zeros(nv, bool)
    flag[ed[bad].ravel()] = True
    flag &= co[:, 2] > zmin
    n0 = int(flag.sum())
    w = flag.astype(np.float64)
    for _ in range(rings):
        nb = np.zeros(nv)
        np.maximum.at(nb, ed[:, 0], w[ed[:, 1]])
        np.maximum.at(nb, ed[:, 1], w[ed[:, 0]])
        w = np.maximum(w, 0.7 * nb)
    sel = w > 0
    cnt = np.zeros(nv)
    np.add.at(cnt, ed[:, 0], 1)
    np.add.at(cnt, ed[:, 1], 1)
    for _ in range(iters):
        acc = np.zeros((nv, 3))
        np.add.at(acc, ed[:, 0], N[ed[:, 1]])
        np.add.at(acc, ed[:, 1], N[ed[:, 0]])
        avg = acc / np.maximum(cnt, 1)[:, None]
        Nn = N + (avg - N) * w[:, None]
        Nn /= np.maximum(np.linalg.norm(Nn, axis=1), 1e-12)[:, None]
        N[sel] = Nn[sel]
    for _ in range(pos_iters):      # tangential relax of the crease vertices only (sub-cell moves)
        acc = np.zeros((nv, 3))
        np.add.at(acc, ed[:, 0], co[ed[:, 1]])
        np.add.at(acc, ed[:, 1], co[ed[:, 0]])
        avg = acc / np.maximum(cnt, 1)[:, None]
        co[sel] += 0.5 * w[sel, None] * (avg[sel] - co[sel])
    if pos_iters:
        me.vertices.foreach_set('co', co.astype(np.float32).ravel())
        me.update()
    me.normals_split_custom_set_from_vertices(np.ascontiguousarray(N, dtype=np.float32))
    print('[brockton] soften_crease: %d crease vertices, %d touched' % (n0, int(sel.sum())), flush=True)


def face_points(ring, zmin):
    """World vertices of the face table and its eased edge (local z above zmin)."""
    me = ring.data
    co = np.empty(len(me.vertices) * 3, np.float32)
    me.vertices.foreach_get('co', co)
    co = co.reshape(-1, 3)
    return pb.world_vertices(ring)[co[:, 2] > zmin]


def render_view(view, W, H, samples, seed, out_png, overrides=None, frame_only=False):
    V = dict(VIEWS[view])
    S = dict(cc.SET)
    if 'elevation' in V:
        S['elevation'] = V['elevation']
    if overrides:
        for k, v in overrides.items():
            if k in VKEYS:
                V[k] = v
            else:
                S[k] = v
    sc = pb.setup_scene(W, H, samples, seed=seed, exposure=S['exposure'],
                        view_transform=S['view_transform'], look='None',
                        white_balance_k=S['white_balance'])
    ring, normal = build_ring(V)
    if V.get('crease'):
        soften_crease(ring, **(V['crease'] if isinstance(V['crease'], dict) else {}))
    cam = pb.camera(look_at=(0, 0, 0), distance=100, elevation_deg=S['elevation'],
                    azimuth_deg=S['azimuth'], focal_mm=S['focal'], fstop=None,
                    sensor_mm=S['sensor'], name='concept_cam')
    st0 = cc.frame_subject(cam, [ring], W, H, 0.58, (0.5, 0.5), S['elevation'], S['azimuth'])
    if V.get('face'):
        pts = face_points(ring, V.get('face_z', 10.6))
        proxy = pb._mesh_from_arrays('frame_proxy', pts[:: max(1, len(pts) // 20000)],
                                     np.zeros((0, 3), int), None, None, materials=[])
        proxy.hide_render = True
        st = cc.frame_subject(cam, [proxy], W, H, V['fill'], tuple(V['centre']), S['elevation'], S['azimuth'])
    else:
        st = cc.frame_subject(cam, [ring], W, H, V['fill'], tuple(V['centre']), S['elevation'], S['azimuth'])
    if V.get('hero_light'):
        s, target = st0['frame_w'] / S['ref_frame_w'], Vector(st0['look_at'])
    else:
        s, target = st['frame_w'] / S['ref_frame_w'], Vector(st['look_at'])
    u, v = cc.project(cam, cc.subject_points([ring]), W, H)
    pb_box = [float(np.clip(x, 0, 1)) for x in (u.min(), v.min(), u.max(), v.max())]
    st.update(view=view, scale=s, piece_bbox_uv=[float(u.min()), float(v.min()), float(u.max()), float(v.max())],
              light_target=list(target), pose=dict(turn=V['turn'], tilt=V['tilt']))
    if frame_only:
        print('FRAMING', json.dumps(st))
        return st
    fstop = V.get('fstop') or cc.FRAMING['brockton']['fstop_ref'] / s
    cd = cam.data
    cd.dof.use_dof = True
    cd.dof.aperture_fstop = fstop * sc.unit_settings.scale_length
    cd.dof.aperture_blades = 7
    cd.dof.aperture_rotation = math.radians(12)
    cd.dof.focus_distance = st['distance']
    if V.get('ground_focus'):
        # pass A is the linen alone: focus it where the view axis meets the cloth (under the ring),
        # as in the first view, where the cloth is sharp at the ring's foot and falls off behind
        d = (Vector(st['look_at']) - cam.location).normalized()
        cd.dof.focus_distance = float(cam.location.z / -d.z)
        st['ground_focus_distance'] = cd.dof.focus_distance
    g = S['ground']
    gsize = max(500.0, 14.0 * st0['frame_w'])
    ground = pb.ground(cc.concept_linen(rotation_deg=g['rotation'], seed=g['seed'], tone=g['tone'],
                                        tint=tuple(g['tint'])),
                       size=(gsize, gsize), location=(float(target.x), float(target.y)))
    built = dict(subject=[ring], piece=[ring], face_normal=normal)
    info = cc.light_set(S, target, s, ground, 'brockton', built, cam)
    ts = V.get('top_strip')
    if ts:   # optional: re-place the top strip card (az, el) if it lands in the face's reflection
        cc._place(bpy.data.objects[ts['name']], target, ts['az'], ts['el'], S['cards']['distance'] * s * 0.9)
    st.update(fstop=fstop, size=[W, H], samples=samples, seed=seed, stack=True, **info)
    print('FRAMING', json.dumps(st), flush=True)
    raw = os.path.splitext(out_png)[0] + '.display.png'
    if V.get('test_box'):      # quick look at one region at full size: piece pass only, no grade
        r = sc.render
        r.use_border, r.use_crop_to_border = True, True
        r.border_min_x, r.border_min_y, r.border_max_x, r.border_max_y = V['test_box']
        cd.dof.use_dof = False
        r.image_settings.file_format = 'PNG'
        r.filepath = out_png
        bpy.ops.render.render(write_still=True)
        return st
    a_spp = V.get('ground_samples')
    if a_spp:
        _orig = cc._render_exr

        def _rx(sc_, path, rgba):
            sc_.cycles.samples = int(a_spp) if path.endswith('.A.exr') else samples
            return _orig(sc_, path, rgba)
        cc._render_exr = _rx
        st['ground_samples'] = int(a_spp)
    if V.get('reuse_a'):    # resume: keep a finished ground pass (work/*.A.exr) from an interrupted run
        _orig2 = cc._render_exr

        def _rx2(sc_, path, rgba):
            if path.endswith('.A.exr') and os.path.exists(path):
                print('[brockton] reusing', path, flush=True)
                return 0.0
            return _orig2(sc_, path, rgba)
        cc._render_exr = _rx2
    secs = cc.render_passes(sc, cam, ground, [ring], raw, True, bbox_uv=pb_box)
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
