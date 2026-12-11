"""Parkdale Brass, scene group "concepts" (v2): four matching P1-style stand-in renders.

STAND-INS FOR THE UNPUBLISHED PREVIEW ONLY. Real photography replaces them before launch.
No text, marks, people, packaging or tools; plain pieces (no engraving).

v2 answers the art-director review of the v1 drafts (v1 is kept in v2/concepts_v1_backup.py):
  * new models in cmodels.py (solid signet head, planished facets, clean cuff ends with
    hand-formed asymmetry, one-piece domed pendant), brushed cuff finish, one polished-face recipe
  * one lighting set for all four: key, faint fill, the pblib reflector cards, a narrow right strip
    card, a ground-only right fill (light linking: it lifts the right edge of the linen and
    touches nothing else) and a graded scrim on each polished face's reflection cone
  * linen: half the weave relief and thread-tone spread, more slub irregularity; pass-A aperture
    per piece so the cloth reads alike in the grid
  * colour: Khronos PBR Neutral (pblib default), then a measured brass grade in display space
    (dark brass toward warm brown, mid/high saturation +10 %, ground neutralised); see grade()

Usage (R = the render folder):
  $R/.venv/bin/python concepts.py [names...] [--draft | --final] [--size WxH] [--samples N]
  names: junction bellwoods brockton lansdowne (default: all four)
  --draft  (default) 480x600 at 32 spp -> out/concepts/drafts/v2/<output>-draft.png (graded)
  --final  1800x2250 at 64 spp -> out/concepts/final/raw/<output>.png (graded master), then
           pb.post_process -> out/concepts/final/<output>.jpg (q88, sRGB)
  --frame-only  print the framing (no render)
"""
import sys
import os
import math
import json
import time
import argparse

R = '/tmp/claude-0/-home-user-parkdalebrass-revamp/e54d4393-a275-5163-bee1-b666adb65d3b/scratchpad/render'
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, R)
sys.path.insert(0, HERE)
import numpy as np                      # noqa: E402
import bpy                              # noqa: E402
from mathutils import Vector, Matrix    # noqa: E402
import pblib as pb                      # noqa: E402
import cmodels as cm                    # noqa: E402

OUT_DIR = os.path.join(R, 'out', 'concepts')

# ----------------------------------------------------------------------------------------------
# The locked set
# ----------------------------------------------------------------------------------------------
SET = dict(
    elevation=34.0, azimuth=0.0, focal=100.0, sensor=36.0,
    fill=0.58, centre=(0.5, 0.5),
    ref_frame_w=40.0,        # mm; light sizes and distances are given at this frame width
    fstop_ref=16.0,          # pass-A (set) f-number at ref_frame_w (aperture scales with the set)
    stack=True,
    key=dict(azimuth=-62.0, elevation=42.0, distance=260.0, size=(150.0, 210.0),
             temperature=4800.0, intensity=1.0, fill=0.10, spread=100.0),
    cards=dict(distance=300.0, strength=1.0),
    back_elevation=24.0,
    env=1.8,
    right_card=dict(azimuth=68.0, elevation=25.0, strength=0.8),
    ground_fill=dict(azimuth=80.0, elevation=26.0, intensity=0.34, size=1.0, offset=(0.5, -0.25), spread=110.0),
    ground=dict(rotation=8.0, seed=1.0, tone=1.42, tint=(1.0, 1.06, 1.17)),
    view_transform='Khronos PBR Neutral', exposure=-1.0, white_balance=5300.0,
)

PRESETS = dict(draft=dict(size=(480, 600), samples=32),
               final=dict(size=(1800, 2250), samples=64))

OUTPUTS = dict(junction='pb-standin-concept-junction',
               bellwoods='pb-standin-concept-bellwoods',
               brockton='pb-standin-concept-brockton',
               lansdowne='pb-standin-concept-lansdowne')


# ----------------------------------------------------------------------------------------------
# Ground
# ----------------------------------------------------------------------------------------------
def concept_linen(rotation_deg=0.0, seed=0.0, tone=1.0, tint=(1.0, 1.0, 1.0)):
    """pblib's charcoal linen weave with half the thread relief and thread-tone spread, softer
    crevices and more slub / spacing irregularity (review: the ring tiles read as a crisp mesh)."""
    c = 0.030 * tone
    tr, tg, tb = tint
    warp = (c * tr, c * tg, c * tb)
    weft = (c * tr * 0.965, c * tg * 0.965, c * tb * 0.965)   # same hue as the warp: no two-tone
    return pb._fabric_mat('concept_linen', warp, weft, 0.52, 0.58, 'plain', 0.82, 0.55, 1.4, 0.30,
                          0.065, rough=0.9, sheen=0.12, tone_var=0.45, fuzz_var=0.15, fuzz_bump=0.12,
                          crevice=0.24, rotation_deg=rotation_deg, seed=seed, fuzz_freq=14.0,
                          blotch=0.12)


# ----------------------------------------------------------------------------------------------
# Pieces. Each returns dict(subject=[objects framed], piece=[all piece objects], extra={},
# scrim=(face normal world vector) or None)
# ----------------------------------------------------------------------------------------------
CUFF_POSE = dict(turn=42.0, tilt=0.0)


def _pose_matrix(rx=0.0, ry=0.0, rz=0.0, pre=None):
    M = (Matrix.Rotation(math.radians(rz), 4, 'Z') @ Matrix.Rotation(math.radians(ry), 4, 'Y') @
         Matrix.Rotation(math.radians(rx), 4, 'X'))
    if pre is not None:
        M = pre @ M
    return M


def build_junction():
    cuff = cm.junction_cuff(cm.raw_brass_cuff())
    # standing on its outer curve, opening on top (oval plane vertical), turned toward the key
    M = Matrix.Rotation(math.radians(CUFF_POSE['tilt']), 4, 'X') @ _pose_matrix(-90, 0, CUFF_POSE['turn'])
    cuff.matrix_world = M
    bpy.context.view_layer.update()
    pb.rest_on_ground(cuff, sink=0.12)
    return dict(subject=[cuff], piece=[cuff], face_normal=None)


SIGNET_POSE = dict(turn=36.0, tilt=18.0)


def build_brockton():
    sm = cm.signet_material(seed=0.43)
    ring = cm.brockton_signet(sm, sm)
    # upright, turned 3/4, then tipped toward the lens so the oval face reads (held on hidden wax)
    M = Matrix.Rotation(math.radians(SIGNET_POSE['tilt']), 4, 'X') @ _pose_matrix(0, 0, SIGNET_POSE['turn'])
    ring.matrix_world = M
    bpy.context.view_layer.update()
    pb.rest_on_ground(ring, sink=0.2)
    n = (M.to_3x3() @ Vector((0, 0, 1))).normalized()
    return dict(subject=[ring], piece=[ring], face_normal=n)


def build_lansdowne():
    band = cm.lansdowne_band(cm.hammered_brass())
    pb.set_pose(band, (0, 0, 0), (0, 0, 28))
    pb.rest_on_ground(band, sink=0.2)
    return dict(subject=[band], piece=[band], face_normal=None)


def build_bellwoods():
    pend = cm.bellwoods_pendant(cm.polished_face(seed=0.12, name='bellwoods_face'))
    pend.rotation_euler = (0, 0, math.radians(-4.0))
    bpy.context.view_layer.update()
    tilt = pb.settle(pend, 0.0)
    n = (pend.matrix_world.to_3x3() @ Vector((0, 0, 1))).normalized()
    return dict(subject=[pend], piece=[pend], face_normal=n, pendant=pend, settle_tilt=tilt)


PIECES = dict(junction=build_junction, bellwoods=build_bellwoods, brockton=build_brockton,
              lansdowne=build_lansdowne)

# per-piece framing / aperture (fstop_ref: pass-A f-number at the reference frame width)
FRAMING = dict(
    junction=dict(fill=0.58, fstop_ref=64.0),
    bellwoods=dict(fill=0.52, centre=(0.5, 0.45), stack=False, fstop_ref=44.0),
    brockton=dict(fill=0.58, fstop_ref=9.0),
    lansdowne=dict(fill=0.58, fstop_ref=9.0),
)


# one graded-scrim recipe for both polished faces; ramp_half (card UV) is matched to each face's
# angular reflection window (pendant dome about +-16 deg, flat signet table about +-8 deg)
SCRIM = dict(bellwoods=dict(ramp_half=0.22, strength=1.6, grad_deg=330.0),
             brockton=dict(ramp_half=0.035, strength=1.6, grad_deg=330.0))


# ----------------------------------------------------------------------------------------------
# Bellwoods chain: designed in the image, laid on the linen
# ----------------------------------------------------------------------------------------------
def _bezier(P0, P1, P2, P3, n):
    t = np.linspace(0, 1, n)[:, None]
    P0, P1, P2, P3 = (np.asarray(q, float) for q in (P0, P1, P2, P3))
    return ((1 - t) ** 3) * P0 + 3 * ((1 - t) ** 2) * t * P1 + 3 * (1 - t) * t * t * P2 + t ** 3 * P3


def min_bend_radius(P):
    P = np.asarray(P, float)
    a, b, c = P[:-2], P[1:-1], P[2:]
    ab, bc, ca = (np.linalg.norm(b - a, axis=1), np.linalg.norm(c - b, axis=1), np.linalg.norm(a - c, axis=1))
    cross = np.abs((b - a)[:, 0] * (c - a)[:, 1] - (b - a)[:, 1] * (c - a)[:, 0])
    with np.errstate(divide='ignore', invalid='ignore'):
        r = ab * bc * ca / (2 * cross)
    return float(np.nanmin(np.where(cross > 1e-9, r, np.inf)))


def unproject_ground(cam, W, H, u, v, z=0.0):
    """Image (u right, v up, 0..1) -> world point on the plane z."""
    cd = cam.data
    long_ = max(W, H)
    sw = cd.sensor_width * W / long_
    sh = cd.sensor_width * H / long_
    sx = (u - 0.5) * sw + cd.shift_x * cd.sensor_width
    sy = (v - 0.5) * sh + cd.shift_y * cd.sensor_width
    d_cam = Vector((sx / cd.lens, sy / cd.lens, -1.0))
    M = cam.matrix_world
    o = M.translation
    d = (M.to_3x3() @ d_cam).normalized()
    t = (z - o.z) / d.z
    return np.array(o + d * t)[:2]


CHAIN = dict(
    # image-space cubic Beziers (u right, v up); each arm starts where it leaves the bail hole
    right=[(0.28, 0.0), (0.72, 0.70), (1.07, 0.80)],                   # |P1| along the bail axis, P2, P3
    left=[(-0.28, 0.0), (0.19, 0.71), (0.39, 0.86)],
    left2=[(0.50, 0.945), (0.60, 1.0), (0.69, 1.09)],                   # Q1, Q2, Q3 (exits top)
)


def chain_paths(cam, W, H, bail_c, bail_ax):
    """An open S designed in the image and laid on the linen: both arms leave the bail hole along
    the bail axis, bend up at 30-45 deg; the right arm leaves the right edge about 20 % from the
    top, the left arm swings up-left, turns, and leaves the top edge near u 0.65. The top-left
    badge zone stays clear."""
    c = np.array(bail_c[:3], float)
    ax = np.array([bail_ax[0], bail_ax[1], 0.0])
    ax /= np.linalg.norm(ax)

    def img(pw):
        u, v = project(cam, np.array([[pw[0], pw[1], 0.0]]), W, H)
        return np.array([u[0], v[0]])

    def ground(curve):
        return np.array([unproject_ground(cam, W, H, u, v) for u, v in curve])

    C = CHAIN
    r0w, l0w = c[:2] + ax[:2] * 1.6, c[:2] - ax[:2] * 1.6
    r0, l0 = img(r0w), img(l0w)
    rp = C['right']
    rdir = img(c[:2] + ax[:2] * 4.0) - r0
    rdir /= np.linalg.norm(rdir)
    ldir = img(c[:2] - ax[:2] * 4.0) - l0
    ldir /= np.linalg.norm(ldir)
    # P1 lies on the bail axis (tangent-continuous with the chain inside the bail hole)
    right_img = _bezier(r0, r0 + rdir * abs(rp[0][0]), rp[1], rp[2], 120)
    lp = C['left']
    l3 = np.array(lp[2])
    q = C['left2']
    t3 = np.array(q[0]) - l3                      # tangent continuity at the join
    l2 = l3 - t3 * 1.0
    left_img = np.vstack([_bezier(l0, l0 + ldir * abs(lp[0][0]), l2, l3, 100)[:-1],
                          _bezier(l3, q[0], q[1], q[2], 100)])
    right = np.vstack([[c[:2]], ground(right_img)])
    left = np.vstack([[c[:2]], ground(left_img)])
    return left, right, right_img, left_img


def lay_chain(pend, cam, W, H, material, seed=8):
    c, ax, r_in, r_out = pb.pendant_bail_frame(pend)
    ax = np.array(ax)
    ax[2] = 0
    ax /= np.linalg.norm(ax)
    left, right, right_img, left_img = chain_paths(cam, W, H, c, ax)
    pts = np.vstack([left[::-1][:-1], right])
    rmin = min_bend_radius(pts[::3])
    # separation between strands (outside 8 mm of the bail)
    far_l = left[np.linalg.norm(left - left[0], axis=1) > 8]
    far_r = right[np.linalg.norm(right - right[0], axis=1) > 8]
    sep = float(np.min(np.linalg.norm(far_l[:, None] - far_r[None], axis=2))) if len(far_l) and len(far_r) else -1
    z_hole_bottom = c[2] - r_in
    pts3 = np.column_stack([pts, np.zeros(len(pts))])
    dense = pb._resample(pts3, 0.4)
    d = np.linalg.norm(dense[:, :2] - np.array(c)[None, :2], axis=1)
    t = np.clip((d - 1.2) / 5.5, 0, 1)
    lift = z_hole_bottom * (1 - t * t * (3 - 2 * t))
    dense[:, 2] = np.maximum(lift, 0)
    ch = pb.cable_chain(dense[::2], material=material, mode='surface', seed=seed, name='bellwoods_chain')
    # image-space checks: departure angle (deg above horizontal, in pixels) and badge-zone clearance
    def ang(curve, k=12):
        d = (curve[k] - curve[0]) * np.array([W, H])
        return float(np.degrees(np.arctan2(d[1], abs(d[0]))))
    allimg = np.vstack([right_img, left_img])
    inb = (allimg[:, 0] < 0.37) & (allimg[:, 1] > 0.86)
    return ch, dict(min_bend_mm=rmin, strand_sep_mm=sep, right_depart_deg=ang(right_img, 25),
                    left_depart_deg=ang(left_img, 25), badge_zone_points=int(inb.sum()),
                    right_exit_v=float(np.interp(1.0, right_img[:, 0], right_img[:, 1])),
                    left_exit_u=float(np.interp(1.0, left_img[100:, 1], left_img[100:, 0])))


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
    P = subject_points(objs)
    lo, hi = P.min(0), P.max(0)
    look = (lo + hi) / 2
    size = float(max(hi[0] - lo[0], hi[1] - lo[1]))
    dist = pb.frame_distance(size, fill, cam.data.lens, cam.data.sensor_width, W / H)
    cam.data.shift_x = cam.data.shift_y = 0.0
    for _ in range(iters):
        place_camera(cam, look, dist, elevation, azimuth)
        u, v = project(cam, P, W, H)
        dist *= (u.max() - u.min()) / fill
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
# Lighting
# ----------------------------------------------------------------------------------------------
def _place(ob, target, az, el, dist):
    ob.location = Vector(target) + pb._sph(az, el, dist)
    pb._aim(ob, target)


def face_scrim(target, normal, cam_loc, s, strength=1.6, half_deg=26.0, grad_deg=35.0, ramp_half=0.2,
               temperature=4900.0, name='pb_face_scrim'):
    """Graded scrim (glossy-only, invisible to camera / diffuse) centred on the mirror direction
    of a polished face: brightest toward the face's top-left in the image, fading to dark at its
    bottom-right, with no edge inside the reflection cone (one recipe for signet and pendant)."""
    t = Vector(target)
    d = (t - Vector(cam_loc)).normalized()
    n = Vector(normal).normalized()
    r = (d - 2 * d.dot(n) * n).normalized()          # mirror direction
    dist = 300.0 * s
    size = 2 * dist * math.tan(math.radians(half_deg)) * 1.6
    mat, nt, bsdf, nb = pb._new_mat(name + '_mat')
    out = nt.nodes.get('Material Output')
    nt.nodes.remove(bsdf)
    em = nb.node('ShaderNodeEmission')
    bb = nb.node('ShaderNodeBlackbody')
    nb.set(bb, 'Temperature', temperature)
    nb.set(em, 'Color', bb.outputs[0])
    u, v, _ = nb.sep(pb._uv(nb))
    # gradient along a direction in the card's UV plane
    ga = math.radians(grad_deg)
    g = nb.madd(nb.sub(u, 0.5), math.cos(ga), nb.mul(nb.sub(v, 0.5), math.sin(ga)))
    ramp = nb.ss(g, -ramp_half, ramp_half)             # 0 -> 1 across the face's reflection cone
    ramp = nb.madd(ramp, 0.94, 0.06)
    # feather the outer border so no card edge can ever show in a reflection
    ru = nb.ss(nb.mn(u, nb.sub(1.0, u)), 0.0, 0.2)
    rv = nb.ss(nb.mn(v, nb.sub(1.0, v)), 0.0, 0.2)
    nb.set(em, 'Strength', nb.mul(nb.mul(nb.mul(ramp, ru), rv), strength))
    nb.L.new(em.outputs[0], out.inputs['Surface'])
    try:
        mat.cycles.emission_sampling = 'NONE'
    except Exception:
        pass
    V = np.array([[-size / 2, -size / 2, 0], [size / 2, -size / 2, 0], [size / 2, size / 2, 0], [-size / 2, size / 2, 0]], float)
    UV = np.array([[0, 0], [1, 0], [1, 1], [0, 1]], float)
    ob = pb._mesh_from_arrays(name, V, np.array([[0, 1, 2, 3]]), None, UV, materials=[mat])
    ob.location = t + r * dist
    pb._aim(ob, t)
    for attr in ('visible_camera', 'visible_diffuse', 'visible_shadow', 'visible_transmission',
                 'visible_volume_scatter'):
        setattr(ob, attr, False)
    ob.visible_glossy = True
    el = math.degrees(math.asin(max(-1, min(1, r.z))))
    az = math.degrees(math.atan2(r.x, -r.y))
    return ob, dict(scrim_el=el, scrim_az=az)


def light_set(S, target, s, ground, piece_name, built, cam):
    k = S['key']
    lights = pb.key_light(target=tuple(target), azimuth_deg=k['azimuth'], elevation_deg=k['elevation'],
                          distance=k['distance'] * s, size=(k['size'][0] * s, k['size'][1] * s),
                          intensity=k['intensity'], temperature=k['temperature'], spread_deg=k['spread'],
                          fill=k['fill'], cards=False, env=S['env'], camera_azimuth_deg=S['azimuth'])
    cards = pb.reflector_cards(tuple(target), key_azimuth_deg=k['azimuth'],
                               strength=2.0 * S['cards']['strength'], distance=S['cards']['distance'] * s,
                               camera_azimuth_deg=S['azimuth'], back_elevation_deg=S['back_elevation'])
    rc = S['right_card']
    dist = S['cards']['distance'] * s
    pb.reflector_card('pb_card_right', tuple(target), rc['azimuth'], rc['elevation'], dist,
                      (dist * 0.28, dist * 0.8), rc['strength'], 5000.0, axis='U', power=None)
    info = {}
    # polished faces: graded scrim on the reflection cone; move strip cards out of that cone
    if built.get('face_normal') is not None:
        sp = SCRIM.get(piece_name, {})
        ob, info = face_scrim(target, built['face_normal'], cam.location, s, **sp)
        if piece_name == 'bellwoods':
            _place(cards[0], target, 180.0 - 12.0, 6.0, dist)          # back strip below the cone
            _place(cards[2], target, 165.0, 80.0, dist * 0.9)          # top strip above it
        elif piece_name == 'brockton':
            _place(cards[2], target, 150.0, 40.0, dist * 0.9)          # top strip below the cone
    # ground-only fill from camera-right (light linking): lifts the right edge of the linen
    gf = S['ground_fill']
    col = bpy.data.collections.new('ground_only')
    bpy.context.scene.collection.children.link(col)
    col.objects.link(ground)
    fw = 40.0 * s
    gt = Vector(target) + Vector((gf['offset'][0] * fw, gf['offset'][1] * fw, -float(target.z)))
    lf = pb.area_light('pb_ground_fill', tuple(gt), gf['azimuth'], gf['elevation'], 220.0 * s,
                       (gf['size'] * 200.0 * s, gf['size'] * 200.0 * s), gf['intensity'], 5200.0,
                       spread_deg=gf['spread'], glossy_visible=False)
    lf.light_linking.receiver_collection = col
    return info


# ----------------------------------------------------------------------------------------------
# Rendering (scene-linear EXR passes -> one display transform -> 8-bit PNG)
# ----------------------------------------------------------------------------------------------
def _render_exr(sc, path, rgba):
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
    print('[concepts] pass %s  %.1f s' % (os.path.basename(path), dt), flush=True)
    return dt


def _load_exr(path, W, H):
    im = bpy.data.images.load(path, check_existing=False)
    a = np.empty(W * H * 4, np.float32)
    im.pixels.foreach_get(a)
    bpy.data.images.remove(im)
    return a.reshape(H, W, 4)


def _save_display_png(sc, rgb_lin, path):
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


def render_passes(sc, cam, ground, piece_objs, out_png, stack, bbox_uv=None, margin=0.03,
                  keep_exr=False):
    W, H = sc.render.resolution_x, sc.render.resolution_y
    work = os.path.join(os.path.dirname(out_png), 'work')
    base = os.path.splitext(os.path.basename(out_png))[0]
    pa, pb_ = os.path.join(work, base + '.A.exr'), os.path.join(work, base + '.B.exr')
    if not stack:
        ta = _render_exr(sc, pa, rgba=False)
        A = _load_exr(pa, W, H)
        _save_display_png(sc, A[..., :3], out_png)
        tb = 0.0
    else:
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
        ground.is_holdout = False
        sc.render.film_transparent = False
        cam.data.dof.use_dof = True
    if not keep_exr:
        for p in (pa, pb_):
            if os.path.exists(p):
                os.remove(p)
        try:
            os.rmdir(work)
        except OSError:
            pass
    print('[concepts] %s  %dx%d  %.1f s (A %.1f + B %.1f)' % (os.path.basename(out_png), W, H, ta + tb, ta, tb), flush=True)
    return ta + tb


# ----------------------------------------------------------------------------------------------
# Colour grade (display space). Measured problem: Khronos PBR Neutral's toe subtracts the
# minimum channel in deep shadow, so dark brass lands at hue 45, saturation 0.9 (olive / khaki).
# Real dark brass photographs warm brown. Fix once, for all four images:
#   dark brass (V < ~0.4): hue toward 38, saturation capped near 0.68, a small lift
#   mid / high brass: saturation +10 % (hue held at <= 46)
#   ground (low saturation, dark): chroma pulled toward neutral (removes the warm/cool split)
# ----------------------------------------------------------------------------------------------
def _sst(x, a, b):
    t = np.clip((x - a) / (b - a), 0.0, 1.0)
    return t * t * (3 - 2 * t)


def _rgb_to_hsv(a):
    r, g, b = a[..., 0], a[..., 1], a[..., 2]
    mx = a.max(-1)
    mn = a.min(-1)
    d = mx - mn
    s = np.where(mx > 1e-9, d / np.maximum(mx, 1e-9), 0.0)
    dd = np.maximum(d, 1e-9)
    h = np.where(mx == r, ((g - b) / dd) % 6.0, np.where(mx == g, (b - r) / dd + 2.0, (r - g) / dd + 4.0))
    h = np.where(d > 1e-9, h * 60.0, 0.0)
    return h, s, mx


def _hsv_to_rgb(h, s, v):
    h6 = (h % 360.0) / 60.0
    c = v * s
    x = c * (1 - np.abs(h6 % 2 - 1))
    m = v - c
    z = np.zeros_like(h)
    i = np.floor(h6).astype(int) % 6
    r = np.select([i == 0, i == 1, i == 2, i == 3, i == 4, i == 5], [c, x, z, z, x, c])
    g = np.select([i == 0, i == 1, i == 2, i == 3, i == 4, i == 5], [x, c, c, x, z, z])
    b = np.select([i == 0, i == 1, i == 2, i == 3, i == 4, i == 5], [z, z, x, c, c, x])
    return np.stack([r + m, g + m, b + m], -1)


GRADE = dict(dark_hue=38.0, dark_sat=0.64, dark_lift=0.22, mid_sat=1.02, high_sat_extra=0.30,
             mid_hue=43.5, hue_max=45.5, ground_desat=0.75, edge_lo=24.5, edge_hi=26.5)


def grade(a, G=GRADE):
    """a: float sRGB 0..1 (H, W, 3) -> graded float sRGB."""
    h, s, v = _rgb_to_hsv(a)
    m_h = 1.0 - _sst(np.abs(h - 41.0), 13.0, 24.0)           # brass hues (about 17..65 deg)
    m_s = _sst(s, 0.30, 0.48)
    m = m_h * m_s                                               # brass weight
    t_d = 1.0 - _sst(v, 0.30, 0.55)                             # dark brass
    t_m = _sst(v, 0.32, 0.55)                                   # mid and high brass
    w_d = m * t_d
    w_m = m * t_m
    h2 = h + w_d * (G['dark_hue'] - h) * 0.9
    s_cap = G['dark_sat'] + 0.25 * np.maximum(s - G['dark_sat'], 0)
    s2 = s + w_d * (np.minimum(s, s_cap) - s)
    v2 = v * (1.0 + w_d * G['dark_lift'])
    t_h = _sst(v, 0.62, 0.85)                                   # highlights get a little more
    s2 = s2 * (1.0 + w_m * (G['mid_sat'] - 1.0 + G['high_sat_extra'] * t_h))
    s2 = np.minimum(s2, 0.60) * w_m + s2 * (1 - w_m)
    h2 = h2 + w_m * np.clip(G['mid_hue'] - h2, 0.0, 2.5)           # warm a pale yellow a touch
    h2 = h2 - w_m * np.maximum(h2 - G['hue_max'], 0)
    # ground: neutralise the residual chroma of the charcoal linen
    w_g = (1.0 - _sst(s, 0.30, 0.50)) * (1.0 - _sst(v, 0.16, 0.26))
    s2 = s2 * (1.0 - G['ground_desat'] * w_g)
    out = _hsv_to_rgb(h2, np.clip(s2, 0, 1), np.clip(v2, 0, 1))
    return np.clip(out, 0, 1)


def level_edges(a, lo=23.5, hi=26.5, band=0.14, sigma=0.015):
    """Edge dodge / burn (like a photographer's border correction): in the outer `band` of the
    frame, pull the low-frequency ground level into [lo, hi] sRGB levels, fading to no change
    toward the interior. Ground-only estimate (brass excluded); the piece is never touched."""
    from PIL import Image, ImageFilter
    H, W = a.shape[:2]
    lin = np.where(a <= 0.04045, a / 12.92, ((a + 0.055) / 1.055) ** 2.4)
    Y = lin.mean(-1)
    _, s_, v_ = _rgb_to_hsv(a)
    gm = ((v_ < 0.2) & (s_ < 0.45)).astype(np.float32)
    k = 8
    w_, h_ = max(8, W // k), max(8, H // k)
    rad = sigma * W / k

    r_ = max(1, int(math.ceil(3 * rad)))
    kern = np.exp(-0.5 * (np.arange(-r_, r_ + 1) / max(rad, 1e-3)) ** 2)
    kern /= kern.sum()

    def g1(x, axis):
        xp = np.pad(x, [(r_, r_) if ax_ == axis else (0, 0) for ax_ in range(2)], mode='reflect')
        out = np.zeros_like(x)
        for i, kv in enumerate(kern):
            sl = [slice(None), slice(None)]
            sl[axis] = slice(i, i + x.shape[axis])
            out += kv * xp[tuple(sl)]
        return out

    def blur(x):
        im = Image.fromarray(np.ascontiguousarray(x, dtype=np.float32)).resize((w_, h_), Image.BOX)
        sm = g1(g1(np.asarray(im, np.float64), 0), 1)
        im = Image.fromarray(np.ascontiguousarray(sm, dtype=np.float32))
        return np.asarray(im.resize((W, H), Image.BICUBIC), np.float64)

    Lg = blur(Y * gm) / np.maximum(blur(gm), 1e-3)
    f = lambda c: ((c / 255.0 + 0.055) / 1.055) ** 2.4          # noqa: E731
    tgt = np.clip(Lg, f(lo), f(hi))
    ratio = np.clip(tgt / np.maximum(Lg, 1e-6), 0.7, 3.2)
    yy, xx = np.mgrid[0:H, 0:W]
    d = np.minimum(np.minimum(xx, W - 1 - xx), np.minimum(yy, H - 1 - yy)) / float(W)
    wgt = 1.0 - _sst(d, 0.035, band)
    gain = 1.0 + wgt * (ratio - 1.0)
    lin = lin * gain[..., None]
    return np.where(lin <= 0.0031308, lin * 12.92, 1.055 * np.power(np.maximum(lin, 0), 1 / 2.4) - 0.055)


def grade_png(src, dst, seed=0):
    from PIL import Image
    a = np.asarray(Image.open(src).convert('RGB')).astype(np.float64) / 255.0
    g = grade(a)
    g = level_edges(g, GRADE['edge_lo'], GRADE['edge_hi'])
    rng = np.random.default_rng(seed)
    g = g * 255.0 + rng.uniform(-0.5, 0.5, g.shape[:2])[..., None]
    Image.fromarray(np.clip(np.round(g), 0, 255).astype(np.uint8), 'RGB').save(dst, compress_level=6)


# ----------------------------------------------------------------------------------------------
# One image
# ----------------------------------------------------------------------------------------------
def render_piece(name, W, H, samples, seed, out_png, overrides=None, frame_only=False, keep_exr=False):
    S = dict(SET)
    if overrides:
        S.update(overrides)
    sc = pb.setup_scene(W, H, samples, seed=seed, exposure=S['exposure'],
                        view_transform=S['view_transform'], look='None',
                        white_balance_k=S['white_balance'])
    built = PIECES[name]()
    fr = dict(fill=S['fill'], centre=S['centre'], stack=S['stack'], fstop_ref=S['fstop_ref'])
    fr.update(FRAMING.get(name, {}))
    for k_ in ('fill', 'centre', 'fstop_ref'):
        if k_ + '_' + name in S:
            fr[k_] = S[k_ + '_' + name]
    stack = bool(S['stack'] and fr['stack'])
    cam = pb.camera(look_at=(0, 0, 0), distance=100, elevation_deg=S['elevation'],
                    azimuth_deg=S['azimuth'], focal_mm=S['focal'], fstop=None,
                    sensor_mm=S['sensor'], name='concept_cam')
    st = frame_subject(cam, built['subject'], W, H, fr['fill'], fr['centre'], S['elevation'], S['azimuth'])
    s = st['frame_w'] / S['ref_frame_w']
    target = Vector(st['look_at'])
    extra = {}
    if name == 'bellwoods':
        chain_mat = cm.raw_brass_body(seed=0.35, name='bellwoods_chain', rough=0.2)
        ch, cinfo = lay_chain(built['pendant'], cam, W, H, chain_mat)
        built['piece'] = built['piece'] + ch['links'] + ch['parts']
        extra.update(cinfo, chain_links=len(ch['links']), chain_min_clearance=ch['min_clearance'],
                     settle_tilt=built.get('settle_tilt'))
    if frame_only:
        st.update(name=name, scale=s, **extra)
        print('FRAMING', json.dumps(st))
        return st
    fstop = fr['fstop_ref'] / s
    cd = cam.data
    cd.dof.use_dof = True
    cd.dof.aperture_fstop = fstop * sc.unit_settings.scale_length
    cd.dof.aperture_blades = 7
    cd.dof.aperture_rotation = math.radians(12)
    cd.dof.focus_distance = st['distance']
    g = S['ground']
    gsize = max(500.0, 14.0 * st['frame_w'])
    ground = pb.ground(concept_linen(rotation_deg=g['rotation'], seed=g['seed'], tone=g['tone'],
                                     tint=tuple(g['tint'])),
                       size=(gsize, gsize), location=(float(target.x), float(target.y)))
    info = light_set(S, target, s, ground, name, built, cam)
    st.update(name=name, scale=s, fstop=fstop, size=[W, H], samples=samples, seed=seed,
              stack=stack, **extra, **info)
    print('FRAMING', json.dumps(st), flush=True)
    raw = os.path.splitext(out_png)[0] + '.display.png'
    secs = render_passes(sc, cam, ground, built['piece'], raw, stack, bbox_uv=st['bbox_uv'],
                         keep_exr=keep_exr)
    grade_png(raw, out_png, seed=seed)
    st['seconds'] = secs
    with open(os.path.splitext(out_png)[0] + '.json', 'w') as f:
        json.dump(dict(set=S, framing=st, grade=GRADE), f, indent=1, default=str)
    return st


def main(argv):
    ap = argparse.ArgumentParser()
    ap.add_argument('names', nargs='*')
    ap.add_argument('--draft', action='store_true')
    ap.add_argument('--final', action='store_true')
    ap.add_argument('--frame-only', action='store_true')
    ap.add_argument('--size')
    ap.add_argument('--samples', type=int)
    ap.add_argument('--seed', type=int, default=11)
    ap.add_argument('--out')
    ap.add_argument('--suffix', default='')
    ap.add_argument('--no-post', action='store_true')
    ap.add_argument('--keep-exr', action='store_true')
    ap.add_argument('--set', action='append', default=[])
    ap.add_argument('--regrade', action='store_true', help='re-grade existing .display.png files')
    a = ap.parse_args(argv)
    mode = 'final' if a.final else 'draft'
    if a.regrade:
        for kv in a.set:
            k_, v_ = kv.split('=', 1)
            if k_ == 'grade':
                GRADE.update(json.loads(v_))
        for n in (a.names or list(OUTPUTS)):
            d = a.out or (os.path.join(OUT_DIR, 'drafts', 'v2') if mode == 'draft' else os.path.join(OUT_DIR, 'final', 'raw'))
            png = os.path.join(d, OUTPUTS[n] + ('-draft' if mode == 'draft' else '') + a.suffix + '.png')
            grade_png(os.path.splitext(png)[0] + '.display.png', png, seed=a.seed)
            print('regraded', png)
        return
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
        if k_ == 'signet_pose':
            SIGNET_POSE.update(json.loads(v_))
            continue
        if k_ == 'grade':
            GRADE.update(json.loads(v_))
            continue
        if k_.startswith('scrim_'):
            SCRIM.setdefault(k_[6:], {}).update(json.loads(v_))
            continue
        if k_ == 'chain':
            CHAIN.update(json.loads(v_))
            continue
        val = json.loads(v_)
        if isinstance(val, dict) and isinstance(SET.get(k_), dict):
            d = dict(SET[k_])
            d.update(val)
            val = d
        overrides[k_] = val
    names = a.names or list(OUTPUTS)
    for n in names:
        if mode == 'draft':
            d = a.out or os.path.join(OUT_DIR, 'drafts', 'v2')
            png = os.path.join(d, OUTPUTS[n] + '-draft' + a.suffix + '.png')
            render_piece(n, W, H, samples, a.seed, png, overrides, a.frame_only, a.keep_exr)
        else:
            d = a.out or os.path.join(OUT_DIR, 'final')
            png = os.path.join(d, 'raw', OUTPUTS[n] + a.suffix + '.png')
            render_piece(n, W, H, samples, a.seed, png, overrides, a.frame_only, a.keep_exr)
            if not a.no_post and not a.frame_only:
                pb.post_process(png, os.path.join(d, OUTPUTS[n] + a.suffix + '.jpg'),
                                size=(1800, 2250), vignette=0.0, grain=0.004, quality=88,
                                seed=a.seed, png_master=False)


if __name__ == '__main__':
    main(sys.argv[1:])
