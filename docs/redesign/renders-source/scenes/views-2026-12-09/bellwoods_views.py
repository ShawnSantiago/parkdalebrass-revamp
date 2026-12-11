"""Parkdale Brass, The Bellwoods: two more concept views in the look of pb-standin-concept-bellwoods.

  side    the pendant lying flat, seen from a low angle: edge thickness, bail, chain leaving it
  detail  the lobster clasp and the chain end ring on the linen, pendant soft in the background

Same pendant model, materials, chain, linen, light set, tone mapping and grade as concepts.py
(imported, not copied). CONCEPT RENDERS: no text, marks, people, packaging or props.

Usage:
  $R/.venv/bin/python bellwoods_views.py side|detail [--draft | --final] [--size WxH] [--samples N]
      [--frame-only] [--suffix S] [--set key=json]
  --draft  600x750 at 32 spp  -> bellwoods/drafts/<output>-draft<suffix>.png
  --final  1800x2250 at 64 spp (side: 52) -> bellwoods/raw/<output>.png, then JPEG q88 sRGB in render2/final/
"""
import sys
import os
import math
import json
import argparse

R = '/tmp/claude-0/-home-user-parkdalebrass-revamp/e54d4393-a275-5163-bee1-b666adb65d3b/scratchpad/render2'
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, R)
sys.path.insert(0, os.path.join(R, 'scenes', 'concepts'))
import numpy as np                      # noqa: E402
import bpy                              # noqa: E402
from mathutils import Vector, Matrix    # noqa: E402
import pblib as pb                      # noqa: E402
import cmodels as cm                    # noqa: E402
import concepts as C                    # noqa: E402

OUTPUTS = dict(side='pb-concept-bellwoods-side', detail='pb-concept-bellwoods-detail')
FINAL_DIR = os.path.join(R, 'final')

# ----------------------------------------------------------------------------------------------
# View parameters (everything not listed here comes from concepts.SET)
# ----------------------------------------------------------------------------------------------
SIDE = dict(
    elevation=19.0,            # low angle (the set's standard view is 34)
    turn=-58.0,                # pendant Rz: bail to camera-right and a little back
    fill=0.58, centre=(0.47, 0.45),
    fstop_ref=44.0,            # as the existing Bellwoods view (single pass with real DOF)
    ground_size=1600.0,
    # At this grazing angle the same linen under the same lights reads lighter near the lens and
    # falls to black toward the top of the frame (the lights are local). To keep the ground at
    # the level of the 34 deg views: a lower linen tone, and a ground-only far fill (light
    # linking, invisible in reflections) behind the piece on the key side.
    ground_tone=0.5,           # x SET ground tone
    far_fill=dict(offset=170.0, azimuth=-62.0, elevation=52.0, distance=300.0, size=320.0,
                  intensity=0.38, spread=70.0),
    # chain arms as cubic Beziers on the linen. Each: length of the first handle along the bail
    # axis (mm), then two image points (u right, v up) that are unprojected onto the ground.
    front=dict(h=10.0, p2=(0.76, 0.24), p3=(1.15, 0.24)),
    back=dict(h=12.0, p2=(0.74, 0.70), p3=(1.10, 0.74)),
    chain_seed=8,
)

DETAIL = dict(
    elevation=34.0,
    fill=0.62, centre=(0.5, 0.39),
    fstop=20.0,                # pass A (linen + pendant) aperture; clasp and ring are focus-stacked
    samples_a_frac=0.69,       # pass A samples = 0.69 x samples (44 of 64): keeps the final under 12 min
    ground_size=700.0,
    # world mm, subject near the origin; camera looks +Y
    clasp_arm=[(34.0, 9.0), (25.0, 6.5), (17.0, 3.2), (11.5, 1.2), (8.6, 0.45)],     # ends at the clasp
    ring_arm=[(-10.8, -0.6), (-13.6, 0.2), (-18.6, 2.2), (-26.0, 4.0), (-38.0, 4.6)],  # starts at the ring
    pendant=dict(xy=(2.0, 34.0), turn=-62.0),
    pend_front=dict(h=7.0, p2=(22.0, 27.0), p3=(42.0, 29.5)),
    pend_back=dict(h=7.0, p2=(8.5, 56.0), p3=(12.0, 80.0)),
    chain_seed=5,              # background chain jitter seed with clean link clearance
)

JUMP = dict(r=1.25, w=0.5)          # jump ring (pblib _chain_end sizes)
ENDRING = dict(r=2.0, w=0.62)       # end ring (pblib _chain_end sizes)
LINK = dict(L=2.5, W=1.85, w=0.55)  # cable link (pblib defaults, as the existing render)
GAP = 0.03                          # contact gap between linked wires, mm


# ----------------------------------------------------------------------------------------------
# Chain with physically linked ends.
# pblib.cable_chain rolls every link 45 deg (how cable chain lies on a surface). pblib's own end
# parts (_chain_end) overlap the last link and the end ring slightly, which never showed because
# the existing render has the ends out of frame. For the close view the ends are built here:
# the roll eases from 45 to 0 / 90 over the last links, the last link lies flat and rises to the
# middle of an upright jump ring, and the clasp loop / end ring are threaded through that ring.
# ----------------------------------------------------------------------------------------------
def _sst(x, a, b):
    t = np.clip((x - a) / (b - a), 0.0, 1.0)
    return t * t * (3 - 2 * t)


def chain_ex(points, material, seed=0, name='chain', taper_end=False, taper_start=False,
             n_taper=8, n_lift=4, z_last=1.36):
    L, W, w = LINK['L'], LINK['W'], LINK['w']
    rng = np.random.default_rng(seed)
    up = np.array([0, 0, 1.0])
    dense = pb._resample(np.asarray(points, float), 0.05)
    pitch = 0.5 * (L / 2.0 + (L - 2 * w))
    J = pb._joints(dense, pitch)
    n = len(J) - 1
    me = pb.link_mesh(L, W, w, name + '_linkmesh')
    me.materials.append(material)
    half_c = (W - w) / 2
    h45 = math.sin(math.radians(45)) * half_c + w / 2          # centre height of a 45 deg link
    h90 = half_c + w / 2                                         # 0 / 90 chain: all centres here
    # per-joint taper weight (0 = normal 45 deg lay, 1 = the 0 / 90 end) and lift toward the jump ring
    jt = np.zeros(n + 1)
    jl = np.zeros(n + 1)
    a_end = 45.0
    idx = np.arange(n + 1, dtype=float)
    if taper_end:
        jt = np.maximum(jt, _sst(idx, n - n_taper, n))
        jl = np.maximum(jl, _sst(idx, n - n_lift, n))
        a_end = 0.0 if (n - 1) % 2 == 0 else 90.0
    if taper_start:
        jt = np.maximum(jt, _sst(-idx, -n_taper, 0))
        jl = np.maximum(jl, _sst(-idx, -n_lift, 0))
        a_end = 0.0
    Jz = J.copy()
    Jz[:, 2] += (h45 + (h90 - h45) * jt + (z_last - h90) * jl) * (jt > 0)
    links, frames = [], []
    for k in range(n):
        t = 0.5 * (jt[k] + jt[k + 1])
        tapered = jt[k] > 0 or jt[k + 1] > 0
        if tapered:
            a, b = Jz[k].copy(), Jz[k + 1].copy()
            for q, j in ((a, k), (b, k + 1)):
                if jt[j] == 0:
                    q[2] += h45
        else:
            a, b = J[k], J[k + 1]
        Cc = (a + b) / 2
        X = b - a
        X /= np.linalg.norm(X)
        a_k = 45.0 + (a_end - 45.0) * t
        N0 = up - (up @ X) * X
        N0 /= np.linalg.norm(N0)
        ang = math.radians(a_k + 90.0 * (k % 2) + rng.normal(0, 3.0) * (1 - t))
        Z = pb._rot_about(N0, X, ang)
        Z -= (Z @ X) * X
        Z /= np.linalg.norm(Z)
        Y = np.cross(Z, X)
        if not tapered:
            Cc = Cc + up * (abs(Y @ up) * half_c + w / 2)
        else:
            lo = Cc[2] - (abs(Y @ up) * half_c + w / 2)       # never below the linen
            if lo < 0:
                Cc = Cc - up * lo
        M = Matrix(((X[0], Y[0], Z[0], Cc[0]), (X[1], Y[1], Z[1], Cc[1]), (X[2], Y[2], Z[2], Cc[2]), (0, 0, 0, 1)))
        ob = bpy.data.objects.new('%s_%04d' % (name, k), me)
        ob.matrix_world = M
        pb._link(ob)
        links.append(ob)
        frames.append((Cc, X, Y, Z))
    clear, bad = pb.chain_clearance(frames, L, W, w, report=True)
    bpy.context.view_layer.update()
    return dict(links=links, frames=frames, parts=[], min_clearance=float(clear), bad=bad)


def _torus(name, r, w, mat, origin, ex, ey):
    """Ring of centreline radius r, wire w, in the plane spanned by unit vectors ex, ey."""
    ex = np.asarray(ex, float)
    ey = np.asarray(ey, float)
    ez = np.cross(ex, ey)
    V, F, N, UV = pb._torus_arrays(r, w / 2, 96, 20)
    ob = pb._mesh_from_arrays(name, V, F, N, UV, materials=[mat])
    ob.matrix_world = Matrix(((ex[0], ey[0], ez[0], origin[0]), (ex[1], ey[1], ez[1], origin[1]),
                              (ex[2], ey[2], ez[2], origin[2]), (0, 0, 0, 1)))
    a = np.linspace(0, 2 * np.pi, 240, endpoint=False)
    curve = np.asarray(origin, float)[None] + r * (np.cos(a)[:, None] * ex[None] + np.sin(a)[:, None] * ey[None])
    return ob, curve


def _link_curve(frame):
    Cc, X, Y, Z = frame
    P, _, _ = pb._stadium_centerline(LINK['L'], LINK['W'], LINK['w'], 240)
    return Cc + P[:, 0:1] * X + P[:, 1:2] * Y


def _clear(a, ra, b, rb):
    d = np.linalg.norm(a[:, None, :] - b[None, :, :], axis=2).min()
    return float(d - ra - rb)


def chain_end(ch, which, kind, mat, name):
    """Jump ring + (clasp | end ring) on the flat last / first link of a chain_ex chain."""
    L, w = LINK['L'], LINK['w']
    up = np.array([0, 0, 1.0])
    Cc, X, Y, Z = ch['frames'][-1 if which == 'end' else 0]
    X = X * (1.0 if which == 'end' else -1.0)
    Xh = np.array([X[0], X[1], 0.0])
    Xh /= np.linalg.norm(Xh)
    rj, wj = JUMP['r'], JUMP['w']
    tip = Cc + Xh * ((L - w) / 2)                                   # centreline tip of the last link
    zj = rj + wj / 2                                                # upright ring standing on the linen
    dz = tip[2] - zj
    x_cross = math.sqrt(max(rj * rj - dz * dz, 0.0))                # ring wire at the link's height
    cj = tip + Xh * (x_cross - (w + wj) / 2 - GAP)
    cj[2] = zj
    jr, jc = _torus(name + '_jumpring', rj, wj, mat, cj, Xh, up)
    parts, checks = [jr], {}
    lc = _link_curve(ch['frames'][-1 if which == 'end' else 0])
    checks['link_jump'] = _clear(lc, w / 2, jc, wj / 2)
    if kind == 'clasp':
        loop_r, loop_w = pb.CLASP_LOOP['radius'], pb.CLASP_LOOP['wire']
        hz = 1.15
        cl = pb.lobster_clasp(material=mat)
        Yc = Xh
        Zc = -up                                                     # flipped: gate and trigger toward the lens
        Xc = np.cross(Yc, Zc)
        V0 = pb.world_vertices(cl)                                   # local (identity) vertices
        Rm = np.array([Xc, Yc, Zc]).T
        loc = V0[np.linalg.norm(V0[:, :2], axis=1) < 2.2][::2]       # the loop end of the clasp
        best = (-9.0, 0.0)
        for off in np.linspace(0.7, 1.7, 51):                        # slide the loop along the ring
            cc = cj + Xh * off
            cc[2] = hz
            d = np.linalg.norm((loc @ Rm.T + cc)[:, None, :] - jc[None, ::2, :], axis=2).min() - wj / 2
            if d > best[0]:
                best = (float(d), float(off))
        cc = cj + Xh * best[1]
        cc[2] = hz
        checks['clasp_offset'] = best[1]
        cl.matrix_world = Matrix(((Xc[0], Yc[0], Zc[0], cc[0]), (Xc[1], Yc[1], Zc[1], cc[1]),
                                  (Xc[2], Yc[2], Zc[2], cc[2]), (0, 0, 0, 1)))
        bpy.context.view_layer.update()
        parts.append(cl)
        Vw = pb.world_vertices(cl)
        near = Vw[np.linalg.norm(Vw - cj[None], axis=1) < rj + 1.5]
        d = np.linalg.norm(near[::3, None, :] - jc[None, :, :], axis=2).min() if len(near) else 9.0
        checks['jump_clasp'] = float(d - wj / 2)
        checks['clasp_zmin'] = float(Vw[:, 2].min())
    else:
        ro, wo = ENDRING['r'], ENDRING['w']
        # tilted: far side on the linen, near side resting on the bottom of the jump ring's hole
        z_near = wj + wo / 2 + GAP
        z_far = wo / 2
        tau = math.asin((z_near - z_far) / (2 * ro))
        u = math.cos(tau) * Xh - math.sin(tau) * up
        near = cj + Xh * 0.02
        near[2] = z_near
        co = near + u * ro
        er, ec = _torus(name + '_endring', ro, wo, mat, co, u, np.cross(up, Xh))
        parts.append(er)
        checks['jump_endring'] = _clear(jc, wj / 2, ec, wo / 2)
        checks['endring_zmin'] = float(ec[:, 2].min() - wo / 2)
        checks['endring_tilt_deg'] = math.degrees(tau)
        checks['link_endring'] = _clear(lc, w / 2, ec, wo / 2)
    ch['parts'] += parts
    return parts, checks


# ----------------------------------------------------------------------------------------------
# Pendant + chain through the bail (world-space path)
# ----------------------------------------------------------------------------------------------
def build_pendant(turn, xy=(0.0, 0.0)):
    pend = cm.bellwoods_pendant(cm.polished_face(seed=0.12, name='bellwoods_face'))
    pend.rotation_euler = (0, 0, math.radians(turn))
    pend.location = (xy[0], xy[1], 0.0)
    bpy.context.view_layer.update()
    tilt = pb.settle(pend, 0.0)
    n = (pend.matrix_world.to_3x3() @ Vector((0, 0, 1))).normalized()
    return pend, n, tilt


def bail_chain(pend, material, front, back, seed, name):
    """front / back: dict(h, p2, p3) with p2, p3 world xy. `front` is the arm on the side of the
    bail axis that points toward the camera (-Y)."""
    c, ax, r_in, r_out = pb.pendant_bail_frame(pend)
    c = np.array(c)
    ax = np.array(ax)
    ax[2] = 0
    ax /= np.linalg.norm(ax)
    if ax[1] > 0:
        ax = -ax                                   # ax points toward the camera
    a2 = ax[:2]
    f0, b0 = c[:2] + a2 * 1.6, c[:2] - a2 * 1.6
    fr = C._bezier(f0, f0 + a2 * front['h'], front['p2'], front['p3'], 140)
    bk = C._bezier(b0, b0 - a2 * back['h'], back['p2'], back['p3'], 140)
    pts = np.vstack([bk[::-1], [c[:2]], fr])
    rmin = C.min_bend_radius(pts[::3])
    pts3 = np.column_stack([pts, np.zeros(len(pts))])
    dense = pb._resample(pts3, 0.4)
    d = np.linalg.norm(dense[:, :2] - c[None, :2], axis=1)
    t = np.clip((d - 1.2) / 5.5, 0, 1)
    dense[:, 2] = np.maximum((c[2] - r_in) * (1 - t * t * (3 - 2 * t)), 0)
    ch = pb.cable_chain(dense[::2], material=material, mode='surface', seed=seed, name=name)
    return ch, dict(min_bend_mm=rmin, chain_links=len(ch['links']), chain_min_clearance=ch['min_clearance']), pts


def _uv_of(cam, W, H, pts_xy):
    P = np.column_stack([np.asarray(pts_xy, float), np.zeros(len(pts_xy))])
    u, v = C.project(cam, P, W, H)
    return np.column_stack([u, v])


# ----------------------------------------------------------------------------------------------
# Passes (concepts.render_passes plus a set of background objects that stay in pass A only)
# ----------------------------------------------------------------------------------------------
def render_stack(sc, cam, ground, piece_objs, bg_objs, out_png, keep_exr=False, samples_a=None,
                 border=None):
    W, H = sc.render.resolution_x, sc.render.resolution_y
    work = os.path.join(os.path.dirname(out_png), 'work')
    base = os.path.splitext(os.path.basename(out_png))[0]
    pa, pb_ = os.path.join(work, base + '.A.exr'), os.path.join(work, base + '.B.exr')
    for o in piece_objs:
        o.visible_camera = False
    cam.data.dof.use_dof = True
    n_full = sc.cycles.samples
    if samples_a:
        sc.cycles.samples = int(samples_a)      # pass A is only the defocused linen and pendant
    ta = C._render_exr(sc, pa, rgba=False)
    sc.cycles.samples = n_full
    for o in piece_objs:
        o.visible_camera = True
    if border is not None:
        r = sc.render
        r.use_border = True
        r.use_crop_to_border = False
        r.border_min_x, r.border_min_y, r.border_max_x, r.border_max_y = border
    for o in bg_objs:
        o.visible_camera = False
    ground.is_holdout = True
    sc.render.film_transparent = True
    cam.data.dof.use_dof = False
    tb = C._render_exr(sc, pb_, rgba=True)
    sc.render.use_border = False
    A = C._load_exr(pa, W, H)
    B = C._load_exr(pb_, W, H)
    comp = B[..., :3] + (1.0 - B[..., 3:4]) * A[..., :3]
    C._save_display_png(sc, comp, out_png)
    if not keep_exr:
        for p in (pa, pb_):
            if os.path.exists(p):
                os.remove(p)
        try:
            os.rmdir(work)
        except OSError:
            pass
    print('[bellwoods] %s  %dx%d  %.1f s (A %.1f + B %.1f)' % (os.path.basename(out_png), W, H, ta + tb, ta, tb), flush=True)
    return ta + tb


# ----------------------------------------------------------------------------------------------
# The two views
# ----------------------------------------------------------------------------------------------
def render_view(view, W, H, samples, seed, out_png, frame_only=False, keep_exr=False):
    S = dict(C.SET)
    V = SIDE if view == 'side' else DETAIL
    S['elevation'] = V['elevation']
    sc = pb.setup_scene(W, H, samples, seed=seed, exposure=S['exposure'],
                        view_transform=S['view_transform'], look='None',
                        white_balance_k=S['white_balance'])
    cam = pb.camera(look_at=(0, 0, 0), distance=100, elevation_deg=S['elevation'],
                    azimuth_deg=S['azimuth'], focal_mm=S['focal'], fstop=None,
                    sensor_mm=S['sensor'], name='concept_cam')
    chain_mat = cm.raw_brass_body(seed=0.35, name='bellwoods_chain', rough=0.2)
    extra = {}
    bg = []
    if view == 'side':
        pend, n, tilt = build_pendant(V['turn'])
        st = C.frame_subject(cam, [pend], W, H, V['fill'], V['centre'], S['elevation'], S['azimuth'])
        g = lambda uv: C.unproject_ground(cam, W, H, uv[0], uv[1])        # noqa: E731
        front = dict(h=V['front']['h'], p2=g(V['front']['p2']), p3=g(V['front']['p3']))
        back = dict(h=V['back']['h'], p2=g(V['back']['p2']), p3=g(V['back']['p3']))
        ch, cinfo, pts = bail_chain(pend, chain_mat, front, back, V['chain_seed'], 'bellwoods_chain')
        piece = [pend] + ch['links'] + ch['parts']
        extra.update(cinfo, settle_tilt=tilt)
        s = st['frame_w'] / S['ref_frame_w']
        fstop = V['fstop_ref'] / s
        stack = False
        # how far the linen has to reach at the top of the frame
        far = C.unproject_ground(cam, W, H, 0.5, 1.0)
        extra['ground_far_mm'] = float(np.linalg.norm(far - np.array(st['look_at'][:2])))
    else:
        ca = chain_ex(np.column_stack([np.array(V['clasp_arm']), np.zeros(len(V['clasp_arm']))]),
                      chain_mat, seed=V['chain_seed'], name='clasp_arm', taper_end=True)
        ra = chain_ex(np.column_stack([np.array(V['ring_arm']), np.zeros(len(V['ring_arm']))]),
                      chain_mat, seed=V['chain_seed'] + 1, name='ring_arm', taper_start=True)
        cparts, cchk = chain_end(ca, 'end', 'clasp', chain_mat, 'clasp_arm')
        rparts, rchk = chain_end(ra, 'start', 'ring', chain_mat, 'ring_arm')
        subject = cparts + rparts
        st = C.frame_subject(cam, subject, W, H, V['fill'], V['centre'], S['elevation'], S['azimuth'])
        pd = V['pendant']
        pend, n, tilt = build_pendant(pd['turn'], pd['xy'])
        pch, cinfo, pts = bail_chain(pend, chain_mat, V['pend_front'], V['pend_back'], V['chain_seed'],
                                     'bellwoods_chain')
        piece = ca['links'] + ca['parts'] + ra['links'] + ra['parts']
        bg = [pend] + pch['links'] + pch['parts']
        # nose of the clasp to the end ring (open, unfastened)
        cv = pb.world_vertices(cparts[1])
        rv = pb.world_vertices(rparts[1])
        gap = float(np.linalg.norm(cv[::40, None, :2] - rv[None, ::8, :2], axis=2).min())
        pu = _uv_of(cam, W, H, pb.world_vertices(pend)[::200, :2])
        extra.update(clasp_arm_clearance=ca['min_clearance'], ring_arm_clearance=ra['min_clearance'],
                     clasp_checks=cchk, ring_checks=rchk, clasp_ring_gap_mm=gap,
                     pendant_uv=[float(pu[:, 0].min()), float(pu[:, 1].min()), float(pu[:, 0].max()), float(pu[:, 1].max())],
                     pendant_chain=cinfo, settle_tilt=tilt)
        s = st['frame_w'] / S['ref_frame_w']
        fstop = V['fstop']
        stack = True
    target = Vector(st['look_at'])
    st.update(name='bellwoods-' + view, scale=s, fstop=fstop, size=[W, H], samples=samples, seed=seed,
              stack=stack, **extra)
    if frame_only:
        print('FRAMING', json.dumps(st, default=str))
        return st
    cd = cam.data
    cd.dof.use_dof = True
    cd.dof.aperture_fstop = fstop * sc.unit_settings.scale_length
    cd.dof.aperture_blades = 7
    cd.dof.aperture_rotation = math.radians(12)
    cd.dof.focus_distance = st['distance']
    g = S['ground']
    gsize = max(V['ground_size'], 14.0 * st['frame_w'])
    ground = pb.ground(C.concept_linen(rotation_deg=g['rotation'], seed=g['seed'],
                                       tone=g['tone'] * V.get('ground_tone', 1.0),
                                       tint=tuple(g['tint'])),
                       size=(gsize, gsize), location=(float(target.x), float(target.y)))
    built = dict(face_normal=n)
    info = C.light_set(S, target, s, ground, 'bellwoods', built, cam)
    st.update(info)
    ff = V.get('far_fill')
    if ff and ff['intensity'] > 0:
        ft = Vector((target.x, target.y + ff['offset'] * s, 0.0))
        lf = pb.area_light('pb_ground_far', tuple(ft), ff['azimuth'], ff['elevation'], ff['distance'] * s,
                           (ff['size'] * s, ff['size'] * s), ff['intensity'], 5200.0,
                           spread_deg=ff['spread'], glossy_visible=False)
        lf.light_linking.receiver_collection = bpy.data.collections['ground_only']
    print('FRAMING', json.dumps(st, default=str), flush=True)
    raw = os.path.splitext(out_png)[0] + '.display.png'
    if stack:
        P = np.vstack([pb.world_vertices(o)[::7] for o in piece])
        u, v = C.project(cam, P, W, H)
        border = (0.0, max(0.0, float(v.min()) - 0.03), 1.0, min(1.0, float(v.max()) + 0.03))
        st['pass_b_border'] = border
        secs = render_stack(sc, cam, ground, piece, bg, raw, keep_exr=keep_exr,
                            samples_a=max(8, int(round(samples * V['samples_a_frac']))), border=border)
    else:
        secs = C.render_passes(sc, cam, ground, piece, raw, False, keep_exr=keep_exr)
    C.grade_png(raw, out_png, seed=seed)
    st['seconds'] = secs
    with open(os.path.splitext(out_png)[0] + '.json', 'w') as f:
        json.dump(dict(set=S, view=V, framing=st, grade=C.GRADE), f, indent=1, default=str)
    return st


def main(argv):
    ap = argparse.ArgumentParser()
    ap.add_argument('views', nargs='+', choices=list(OUTPUTS))
    ap.add_argument('--draft', action='store_true')
    ap.add_argument('--final', action='store_true')
    ap.add_argument('--frame-only', action='store_true')
    ap.add_argument('--size')
    ap.add_argument('--samples', type=int)
    ap.add_argument('--seed', type=int, default=11)
    ap.add_argument('--suffix', default='')
    ap.add_argument('--keep-exr', action='store_true')
    ap.add_argument('--set', action='append', default=[], help='side.key=json or detail.key=json')
    a = ap.parse_args(argv)
    for kv in a.set:
        k_, v_ = kv.split('=', 1)
        view, key = k_.split('.', 1)
        tgt = SIDE if view == 'side' else DETAIL
        val = json.loads(v_)
        if isinstance(val, dict) and isinstance(tgt.get(key), dict):
            tgt[key].update(val)
        else:
            tgt[key] = val
    final = a.final
    W, H = (1800, 2250) if final else (600, 750)
    if a.size:
        W, H = map(int, a.size.lower().split('x'))
    for v in a.views:
        # side is one full-frame DOF pass: 52 spp keeps it under 12 min on 2 threads
        samples = a.samples or ((52 if v == 'side' else 64) if final else 32)
        if final:
            png = os.path.join(HERE, 'raw', OUTPUTS[v] + a.suffix + '.png')
        else:
            png = os.path.join(HERE, 'drafts', OUTPUTS[v] + '-draft' + a.suffix + '.png')
        os.makedirs(os.path.dirname(png), exist_ok=True)
        render_view(v, W, H, samples, a.seed, png, a.frame_only, a.keep_exr)
        if final and not a.frame_only:
            pb.post_process(png, os.path.join(FINAL_DIR, OUTPUTS[v] + a.suffix + '.jpg'),
                            size=(1800, 2250), vignette=0.0, grain=0.004, quality=88,
                            seed=a.seed, png_master=False)


if __name__ == '__main__':
    main(sys.argv[1:])
