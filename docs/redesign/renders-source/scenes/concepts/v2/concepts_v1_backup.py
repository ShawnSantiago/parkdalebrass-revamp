"""Parkdale Brass, scene group "concepts": four matching P1-style stand-in renders.

STAND-INS FOR THE UNPUBLISHED PREVIEW ONLY. Real photography replaces them before launch.

One locked set (photography brief P1 consistency): the same charcoal linen, the same light, the
same camera elevation, azimuth and lens, and the same fill and centring for every piece. Each
piece is shot at the distance that makes it fill FILL of the frame width, and everything that
sets the "look" (key and fill distance and size, reflector cards, aperture diameter) is scaled
with that distance, so the four images are the same photograph at four scales. Only the linen
weave keeps its real size, as it would in a studio.

Outputs (4:5):
  pb-standin-concept-junction.jpg   The Junction open cuff, upright on its outer curve, opening on top
  pb-standin-concept-bellwoods.jpg  The Bellwoods pendant flat, chain in a loose S out of frame
  pb-standin-concept-brockton.jpg   The Brockton signet, upright, face rolled toward camera
  pb-standin-concept-lansdowne.jpg  The Lansdowne hammered band, upright, at 3/4

Usage (R = the render folder):
  $R/.venv/bin/python concepts.py [names...] [--draft | --final] [--size WxH] [--samples N]
                                  [--seed N] [--out DIR] [--no-post]
  names: junction bellwoods brockton lansdowne (default: all four)
  --draft  (default) 512x640 at 40 spp -> out/concepts/drafts/<output>-draft.png
  --final  1800x2250 at 64 spp -> out/concepts/raw/<output>.png, then pb.post_process ->
           out/concepts/<output>.jpg (q88, sRGB, vignette 0.06, grain 0.005) + PNG master
  --size / --samples override either preset, e.g. --final --samples 96.
  --set key=JSON overrides a SET value for one run, e.g. --set elevation=36 --set stack=false;
  --set cuff_pose='{"kind":"edge","turn":-30}' switches the cuff pose.

Focus stack (SET['stack'], on for the cuff and both rings): pass A renders the set with depth of
field and the piece hidden from the camera only; pass B renders the piece sharp over a holdout
ground; B is laid over A in scene-linear light and tone-mapped once. The pendant is one pass,
because it and its chain lie on the linen and must share its depth of field.

Pass B renders only the piece's bounding box (plus 3%), so it is cheap.

Measured (2 threads): drafts 512x640 at 40 spp take 23 s (pendant) and 29 to 30 s stacked
(A about 22 s + B 6 to 8 s). A full-size check of the stack (lansdowne, 1800x2250 at only 8 spp)
took A 86 s + B 65 s before B used a border. Pass A scales at about 1.67 s per MP per sample, so a
1800x2250 final at 64 spp should take about 7.5 min for A plus about 2 to 3 min for B (estimate,
not yet rendered). Expect longer if another render shares the CPU.
"""
import sys
import os
import math
import json
import argparse

R = '/tmp/claude-0/-home-user-parkdalebrass-revamp/e54d4393-a275-5163-bee1-b666adb65d3b/scratchpad/render'
sys.path.insert(0, R)
import numpy as np                      # noqa: E402
import bpy                              # noqa: E402
from mathutils import Vector            # noqa: E402
import pblib as pb                      # noqa: E402

OUT_DIR = os.path.join(R, 'out', 'concepts')

# ----------------------------------------------------------------------------------------------
# The locked set. Change values here and every image changes together.
# ----------------------------------------------------------------------------------------------
SET = dict(
    elevation=34.0,          # camera elevation, degrees above the linen (all four)
    azimuth=0.0,             # camera azimuth (all four)
    focal=100.0,             # 100 mm macro on full frame
    sensor=36.0,
    fill=0.58,               # subject width / frame width
    centre=(0.5, 0.5),       # subject bounding-box centre in the frame (u right, v up)
    ref_frame_w=40.0,        # mm; light / aperture values below are given at this frame width
    fstop_ref=32.0,          # f-number at ref_frame_w; scaled so the aperture scales with the set
    stack=True,              # focus stack: piece rendered sharp (no DOF) over the DOF background
    key=dict(azimuth=-62.0, elevation=38.0, distance=260.0, size=(220.0, 300.0),
             temperature=4800.0, intensity=1.0, fill=0.07, spread=100.0),
    cards=dict(distance=300.0, strength=1.0),
    back_elevation=24.0,     # back reflector strip (a little below the camera elevation)
    env=1.8,
    # linen: pblib charcoal_linen weave; tint calibrated so the lit cloth reads charcoal, not brown,
    # through the Khronos toe (measured edge tones about sRGB 15 to 25, near the site's blacks)
    ground=dict(rotation=8.0, seed=1.0, tone=1.65, tint=(1.0, 1.093, 1.255)),
    view_transform='Khronos PBR Neutral',
    exposure=-1.0,
    white_balance=5300.0,
)

PRESETS = dict(draft=dict(size=(512, 640), samples=40),
               final=dict(size=(1800, 2250), samples=64))   # stacked final ~11 min on 2 threads

OUTPUTS = dict(junction='pb-standin-concept-junction',
               bellwoods='pb-standin-concept-bellwoods',
               brockton='pb-standin-concept-brockton',
               lansdowne='pb-standin-concept-lansdowne')


# ----------------------------------------------------------------------------------------------
# Ground
# ----------------------------------------------------------------------------------------------
def concept_linen(rotation_deg=0.0, seed=0.0, tone=1.0, tint=(1.0, 0.97, 0.92)):
    """pb.charcoal_linen with the same weave, slubs and fuzz, but an explicit warp colour tint
    (pb.charcoal_linen uses (1, 0.97, 0.92)). Khronos PBR Neutral's toe subtracts almost the whole
    minimum channel in deep shadow, so a warm-grey cloth under the warm key turns brown on screen;
    a slightly cooler tint keeps the linen charcoal next to the site's raised black #1B1A18."""
    c = 0.030 * tone
    tr, tg, tb = tint
    warp = (c * tr, c * tg, c * tb)
    weft = (c * tr * 0.93, c * tg * 0.938, c * tb * 0.946)   # same warp/weft ratio as pblib
    return pb._fabric_mat('concept_linen', warp, weft, 0.52, 0.58, 'plain', 0.84, 0.45, 1.6, 0.22,
                          0.13, rough=0.9, sheen=0.15, tone_var=0.9, fuzz_var=0.25, fuzz_bump=0.18,
                          crevice=0.42, rotation_deg=rotation_deg, seed=seed, fuzz_freq=14.0,
                          blotch=0.18)


# ----------------------------------------------------------------------------------------------
# Pieces. Each returns dict(subject=[objects the camera frames], piece=[every object of the
# piece, for the focus stack], extra=dict(values logged to the JSON sidecar)).
# ----------------------------------------------------------------------------------------------
# Upright on its outer curve, opening on top, turned like the rings (outer face toward the key).
# Standing on the band edge left both broad faces mirroring the dark linen (dull olive brass).
CUFF_POSE = dict(kind='upright', turn=30.0)


def build_junction():
    """kind: 'edge'    standing on the band edge, opening turned by `turn` (deg about Z);
             'upright' standing on its outer curve with the opening on top. This is the stable
                       rest: the centre of mass sits well below the 39 mm radius of the oval's
                       flatter end, and pb.settle() from a 40 deg roll returns it here."""
    cuff = pb.open_cuff(material=pb.raw_brass(variation=0.21, name='junction_brass'))
    P = CUFF_POSE
    if P['kind'] == 'edge':
        pb.set_pose(cuff, (0, 0, 0), (0, 0, P['turn']))
        pb.rest_on_ground(cuff, sink=0.15)
    else:
        # rx = -90: oval plane vertical, opening up, band width along the view axis
        pb.set_pose(cuff, (0, 0, 0), (-90, 0.0, P['turn']))
        pb.rest_on_ground(cuff, sink=0.12)
    return dict(subject=[cuff], piece=[cuff])


def build_brockton():
    ring = pb.signet_ring(material=pb.raw_brass(variation=0.43, name='brockton_brass'),
                          face_material=pb.polished_brass(variation=0.43, roughness=0.1,
                                                          name='brockton_face'))
    # upright, turned 3/4, rolled 12 deg on its shank so the face tips toward the camera
    pb.set_pose(ring, (0, 0, 0), (0, 12, 36))
    pb.rest_on_ground(ring, sink=0.25)
    return dict(subject=[ring], piece=[ring])


def build_lansdowne():
    band = pb.textured_band(material=pb.raw_brass(variation=0.67, roughness=0.15,
                                                  name='lansdowne_brass'))
    pb.set_pose(band, (0, 0, 0), (0, 0, 34))
    pb.rest_on_ground(band, sink=0.2)
    return dict(subject=[band], piece=[band])


def _offset(P, d):
    """Offset a 2D polyline by d (scalar or per point) along its left normal."""
    P = np.asarray(P, float)
    T = np.gradient(P, axis=0)
    T /= np.linalg.norm(T, axis=1)[:, None]
    Nrm = np.stack([-T[:, 1], T[:, 0]], 1)
    return P + Nrm * np.reshape(np.asarray(d, float), (-1, 1))


def _bezier(P0, P1, P2, P3, n):
    t = np.linspace(0, 1, n)[:, None]
    P0, P1, P2, P3 = (np.asarray(q, float) for q in (P0, P1, P2, P3))
    return ((1 - t) ** 3) * P0 + 3 * ((1 - t) ** 2) * t * P1 + 3 * (1 - t) * t * t * P2 + t ** 3 * P3


def min_bend_radius(P):
    """Smallest radius of curvature (mm) along a 2D polyline (three-point circles)."""
    P = np.asarray(P, float)
    a, b, c = P[:-2], P[1:-1], P[2:]
    ab, bc, ca = (np.linalg.norm(b - a, axis=1), np.linalg.norm(c - b, axis=1),
                  np.linalg.norm(a - c, axis=1))
    cross = np.abs((b - a)[:, 0] * (c - a)[:, 1] - (b - a)[:, 1] * (c - a)[:, 0])
    with np.errstate(divide='ignore', invalid='ignore'):
        r = ab * bc * ca / (2 * cross)
    return float(np.nanmin(np.where(cross > 1e-9, r, np.inf)))


def bellwoods_arms(length=120.0, amp=9.0, wavelength=56.0, gap=2.6, phase=0.0, join_y=24.0,
                   flare=11.5, p2=(0.5, 4.0)):
    """Two chain arms in the bail frame (origin = bail hole, +X = through the bail, +Y = away from
    the disc). Each leaves the bail along +-X, swings round in a smooth teardrop (cubic Bezier,
    bends kept over 3.5 mm radius) and joins its strand of a loose S-curve; the two strands run
    side by side, `gap` mm apart centre to centre, for `length` mm (well out of frame)."""
    y = np.linspace(join_y, length, 160)
    ramp = np.clip((y - join_y) / 24.0, 0, 1)   # 24 mm: inner strand keeps > 3.8 mm bends
    ramp = ramp * ramp * (3 - 2 * ramp)
    x = amp * ramp * np.sin(2 * np.pi * (y - join_y) / wavelength + phase)
    C = np.stack([x, y], 1)
    # strands drift a little closer and apart, as hand-laid chain does (2.3 to 2.9 mm, never touching:
    # a 45-deg-rolled link is about 1.9 mm across)
    gap_y = gap + 0.3 * np.sin(2 * np.pi * (y - join_y) / 37.0 + 1.0) * ramp
    arms = []
    for side in (+1, -1):
        strand = _offset(C, -side * gap_y / 2)          # right strand at +x, left at -x
        x0 = side * 1.5
        xe = strand[0, 0]
        # p2 / flare found by a small search that maximises the smallest bend radius (3.7 mm)
        head = _bezier((x0, 0.0), (x0 + side * flare, 0.0), (xe + side * p2[0], join_y - p2[1]),
                       (xe, join_y), 40)
        path = np.vstack([head[:-1], strand])
        rmin = min_bend_radius(np.vstack([[[0.0, 0.0]], path[::2]]))
        if rmin < 3.5:
            print('WARNING bellwoods arm %+d: min bend radius %.2f mm' % (side, rmin))
        arms.append([tuple(q) for q in path[::2]])
    arm_r, arm_l = arms
    return arm_l, arm_r


def build_bellwoods():
    arm_l, arm_r = bellwoods_arms()
    chain_mat = pb.raw_brass(variation=0.35, brushed=0.6, name='bellwoods_chain')
    # bail turned a little to camera-left so the S (which swings right first) runs out of the top
    # of the frame rather than the corner; chain ends lie far outside the frame (no clasp needed)
    nk = pb.necklace_flatlay(center=(0, 0), rotation_deg=7, arm_left=arm_l, arm_right=arm_r,
                             chain_material=chain_mat,
                             pendant_material=pb.raw_brass(variation=0.12, name='bellwoods_brass'),
                             face_material=pb.polished_brass(variation=0.12, roughness=0.1,
                                                             name='bellwoods_face'),
                             seed=8, clasp=False)   # seed 8: cleanest of 1-12 (-0.013 mm at the bail)
    ch = nk['chain']
    return dict(subject=[nk['pendant']], piece=[nk['pendant']] + ch['links'] + ch['parts'],
                extra=dict(chain_links=len(ch['links']), chain_min_clearance=ch['min_clearance']))


PIECES = dict(junction=build_junction, bellwoods=build_bellwoods, brockton=build_brockton,
              lansdowne=build_lansdowne)

# per-piece framing tweaks (kept small so the set stays consistent)
FRAMING = dict(
    junction=dict(fill=SET['fill']),
    # disc framed a touch smaller and lower so the chain leads up and out. No focus stack: the
    # pendant and chain lie on the linen, so they must share its depth of field.
    bellwoods=dict(fill=0.50, centre=(0.5, 0.47), stack=False),
    brockton=dict(fill=SET['fill']),
    lansdowne=dict(fill=SET['fill']),
)


# ----------------------------------------------------------------------------------------------
# Camera framing
# ----------------------------------------------------------------------------------------------
def subject_points(objs, max_pts=40000):
    pts = np.vstack([pb.world_vertices(o) for o in objs])
    step = max(1, len(pts) // max_pts)
    return pts[::step]


def place_camera(cam, look_at, distance, elevation, azimuth):
    cam.location = Vector(look_at) + pb._sph(azimuth, elevation, distance)
    d = Vector(look_at) - cam.location
    cam.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()
    bpy.context.view_layer.update()


def project(cam, P, W, H):
    """World points -> (u, v) in 0..1 (u right, v up) for a perspective camera, sensor fit AUTO."""
    M = np.array(cam.matrix_world.inverted())
    p = P @ M[:3, :3].T + M[:3, 3]
    cd = cam.data
    long_ = max(W, H)
    sx = cd.lens * p[:, 0] / -p[:, 2]
    sy = cd.lens * p[:, 1] / -p[:, 2]
    sw = cd.sensor_width * W / long_
    sh = cd.sensor_width * H / long_
    u = (sx - cd.shift_x * cd.sensor_width) / sw + 0.5
    v = (sy - cd.shift_y * cd.sensor_width) / sh + 0.5
    return u, v


def frame_subject(cam, objs, W, H, fill, centre, elevation, azimuth, iters=6):
    """Set camera distance and lens shift so the subject's projected bounding box has width
    `fill` (fraction of frame width) and its centre at `centre`. Returns stats."""
    P = subject_points(objs)
    lo, hi = P.min(0), P.max(0)
    look = (lo + hi) / 2
    size = float(max(hi[0] - lo[0], hi[1] - lo[1]))
    dist = pb.frame_distance(size, fill, cam.data.lens, cam.data.sensor_width, W / H)
    cam.data.shift_x = cam.data.shift_y = 0.0
    for _ in range(iters):
        place_camera(cam, look, dist, elevation, azimuth)
        u, v = project(cam, P, W, H)
        wf = u.max() - u.min()
        dist *= wf / fill
        place_camera(cam, look, dist, elevation, azimuth)
        u, v = project(cam, P, W, H)
        cu, cv = (u.max() + u.min()) / 2, (v.max() + v.min()) / 2
        long_ = max(W, H)
        cam.data.shift_x += (cu - centre[0]) * W / long_
        cam.data.shift_y += (cv - centre[1]) * H / long_
    u, v = project(cam, P, W, H)
    frame_w = dist * (cam.data.sensor_width * W / max(W, H)) / cam.data.lens
    return dict(look_at=[float(c) for c in look], distance=float(dist), frame_w=float(frame_w),
                fill_w=float(u.max() - u.min()), fill_h=float(v.max() - v.min()),
                bbox_uv=[float(u.min()), float(v.min()), float(u.max()), float(v.max())],
                shift=[cam.data.shift_x, cam.data.shift_y])


# ----------------------------------------------------------------------------------------------
# Focus stack helpers (scene-linear EXR passes, composited, then tone-mapped once by Blender)
# ----------------------------------------------------------------------------------------------
def _render_exr(sc, path, rgba):
    import time
    s = sc.render.image_settings
    s.file_format = 'OPEN_EXR'
    s.color_depth = '32'
    s.color_mode = 'RGBA' if rgba else 'RGB'
    s.exr_codec = 'ZIP'
    os.makedirs(os.path.dirname(path), exist_ok=True)
    sc.render.filepath = path
    t = time.time()
    bpy.ops.render.render(write_still=True)
    dt = time.time() - t
    print('[concepts] pass %s  %.1f s' % (os.path.basename(path), dt))
    return dt


def _load_exr(path, W, H):
    im = bpy.data.images.load(path, check_existing=False)    # Cycles EXR: premultiplied, linear
    a = np.empty(W * H * 4, np.float32)
    im.pixels.foreach_get(a)
    bpy.data.images.remove(im)
    return a.reshape(H, W, 4)


def _save_display_png(sc, rgb_lin, path):
    """Write scene-linear RGB through the scene's own view transform, exposure and white balance
    (identical to a normal render to PNG; checked to within 1 level)."""
    H, W = rgb_lin.shape[:2]
    img = bpy.data.images.new('pb_comp', W, H, alpha=False, float_buffer=True)
    rgba = np.concatenate([rgb_lin, np.ones((H, W, 1), np.float32)], 2)
    img.pixels.foreach_set(rgba.astype(np.float32).ravel())
    s = sc.render.image_settings
    s.file_format = 'PNG'
    s.color_depth = '8'
    s.color_mode = 'RGB'
    os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
    img.save_render(path, scene=sc)
    bpy.data.images.remove(img)


def render_stacked(sc, cam, ground, piece_objs, out_png, keep_exr=False, bbox_uv=None,
                   margin=0.03):
    """Two passes, like a focus-stacked studio shot: (A) the set with depth of field and the piece
    hidden from the camera only (it still casts its shadow, bounces light and is reflected);
    (B) the piece alone with no depth of field over a holdout ground (the ground still appears in
    its reflections). Composite B over A in scene-linear light, then tone-map once."""
    W, H = sc.render.resolution_x, sc.render.resolution_y
    work = os.path.join(os.path.dirname(out_png), 'work')
    base = os.path.splitext(os.path.basename(out_png))[0]
    pa, pb_ = os.path.join(work, base + '.A.exr'), os.path.join(work, base + '.B.exr')
    for o in piece_objs:
        o.visible_camera = False
    cam.data.dof.use_dof = True
    ta = _render_exr(sc, pa, rgba=False)
    for o in piece_objs:
        o.visible_camera = True
    ground.is_holdout = True
    sc.render.film_transparent = True
    cam.data.dof.use_dof = False
    if bbox_uv is not None:
        # only the piece's box (plus a margin for the pixel filter) needs pass B; outside it the
        # film stays transparent and the composite shows pass A
        r = sc.render
        r.use_border = True
        r.use_crop_to_border = False
        r.border_min_x = max(0.0, bbox_uv[0] - margin)
        r.border_min_y = max(0.0, bbox_uv[1] - margin)
        r.border_max_x = min(1.0, bbox_uv[2] + margin)
        r.border_max_y = min(1.0, bbox_uv[3] + margin)
    tb = _render_exr(sc, pb_, rgba=True)
    sc.render.use_border = False
    A = _load_exr(pa, W, H)
    B = _load_exr(pb_, W, H)
    comp = B[..., :3] + (1.0 - B[..., 3:4]) * A[..., :3]
    _save_display_png(sc, comp, out_png)
    # restore the scene as it was
    ground.is_holdout = False
    sc.render.film_transparent = False
    cam.data.dof.use_dof = True
    if not keep_exr:
        for p in (pa, pb_):
            os.remove(p)
        try:
            os.rmdir(work)
        except OSError:
            pass
    print('[concepts] stacked %s  %dx%d  %.1f s (A %.1f + B %.1f)' % (
        os.path.basename(out_png), W, H, ta + tb, ta, tb))
    return ta + tb


# ----------------------------------------------------------------------------------------------
# One image
# ----------------------------------------------------------------------------------------------
def render_piece(name, W, H, samples, seed, out_png, overrides=None, keep_exr=False):
    S = dict(SET)
    if overrides:
        S.update(overrides)
    sc = pb.setup_scene(W, H, samples, seed=seed, exposure=S['exposure'],
                        view_transform=S['view_transform'], look='None',
                        white_balance_k=S['white_balance'])
    built = PIECES[name]()
    fr = dict(fill=S['fill'], centre=S['centre'], stack=S['stack'])
    fr.update(FRAMING.get(name, {}))
    stack = bool(S['stack'] and fr['stack'])

    # camera (created by pblib, then framed here)
    cam = pb.camera(look_at=(0, 0, 0), distance=100, elevation_deg=S['elevation'],
                    azimuth_deg=S['azimuth'], focal_mm=S['focal'], fstop=None,
                    sensor_mm=S['sensor'], name='concept_cam')
    st = frame_subject(cam, built['subject'], W, H, fr['fill'], fr['centre'], S['elevation'],
                       S['azimuth'])
    s = st['frame_w'] / S['ref_frame_w']            # set scale factor
    target = Vector(st['look_at'])

    # depth of field: aperture diameter scales with the set (same look at every scale)
    fstop = S['fstop_ref'] / s
    cd = cam.data
    cd.dof.use_dof = True
    cd.dof.aperture_fstop = fstop * sc.unit_settings.scale_length
    cd.dof.aperture_blades = 7
    cd.dof.aperture_rotation = math.radians(12)
    cd.dof.focus_distance = st['distance']

    # ground: the same linen everywhere, large enough to fill every frame
    g = S['ground']
    gsize = max(500.0, 14.0 * st['frame_w'])
    ground = pb.ground(concept_linen(rotation_deg=g['rotation'], seed=g['seed'], tone=g['tone'],
                                     tint=tuple(g['tint'])),
                       size=(gsize, gsize), location=(float(target.x), float(target.y)))

    # light: the standard set, scaled with the subject
    k = S['key']
    pb.key_light(target=tuple(target), azimuth_deg=k['azimuth'], elevation_deg=k['elevation'],
                 distance=k['distance'] * s, size=(k['size'][0] * s, k['size'][1] * s),
                 intensity=k['intensity'], temperature=k['temperature'], spread_deg=k['spread'],
                 fill=k['fill'], cards=False, env=S['env'], camera_azimuth_deg=S['azimuth'])
    pb.reflector_cards(tuple(target), key_azimuth_deg=k['azimuth'],
                       strength=2.0 * S['cards']['strength'], distance=S['cards']['distance'] * s,
                       camera_azimuth_deg=S['azimuth'], back_elevation_deg=S['back_elevation'])

    st.update(name=name, scale=s, fstop=fstop, size=[W, H], samples=samples, seed=seed,
              stack=stack, **built.get('extra', {}))
    print('FRAMING', json.dumps(st))
    if stack:
        secs = render_stacked(sc, cam, ground, built.get('piece', built['subject']), out_png,
                              keep_exr=keep_exr, bbox_uv=st['bbox_uv'])
    else:
        secs = pb.render(out_png, sc)
    st['seconds'] = secs
    with open(os.path.splitext(out_png)[0] + '.json', 'w') as f:
        json.dump(dict(set=S, framing=st), f, indent=1, default=str)
    return st


def main(argv):
    ap = argparse.ArgumentParser()
    ap.add_argument('names', nargs='*')
    ap.add_argument('--draft', action='store_true')
    ap.add_argument('--final', action='store_true')
    ap.add_argument('--size')
    ap.add_argument('--samples', type=int)
    ap.add_argument('--seed', type=int, default=11)
    ap.add_argument('--out')
    ap.add_argument('--suffix', default='')
    ap.add_argument('--no-post', action='store_true')
    ap.add_argument('--keep-exr', action='store_true', help='keep the focus-stack EXR passes')
    ap.add_argument('--set', action='append', default=[],
                    help='override a SET value, e.g. --set elevation=38 (JSON values)')
    a = ap.parse_args(argv)
    mode = 'final' if a.final else 'draft'
    W, H = PRESETS[mode]['size']
    if a.size:
        W, H = map(int, a.size.lower().split('x'))
    samples = a.samples or PRESETS[mode]['samples']
    overrides = {}
    for kv in a.set:
        k_, v_ = kv.split('=', 1)
        if k_ == 'cuff_pose':
            CUFF_POSE.update(json.loads(v_))
            continue
        overrides[k_] = json.loads(v_)
    names = a.names or list(OUTPUTS)
    for n in names:
        if mode == 'draft':
            d = a.out or os.path.join(OUT_DIR, 'drafts')
            png = os.path.join(d, OUTPUTS[n] + '-draft' + a.suffix + '.png')
            render_piece(n, W, H, samples, a.seed, png, overrides, a.keep_exr)
        else:
            d = a.out or OUT_DIR
            png = os.path.join(d, 'raw', OUTPUTS[n] + a.suffix + '.png')
            render_piece(n, W, H, samples, a.seed, png, overrides, a.keep_exr)
            if not a.no_post:
                pb.post_process(png, os.path.join(d, OUTPUTS[n] + a.suffix + '.jpg'),
                                size=(1800, 2250), vignette=0.06, grain=0.005, quality=88,
                                seed=a.seed)


if __name__ == '__main__':
    main(sys.argv[1:])
