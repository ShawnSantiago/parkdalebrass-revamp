"""Parkdale Brass homepage hero stand-in renders (scene group "hero").

LABELLED STAND-INS FOR THE UNPUBLISHED PREVIEW ONLY.  Real photography replaces them.

The two launch pieces together: The Brockton signet ring (standing, face up, turned 3/4) and The
Bellwoods pendant lying face up with its cable chain running back out of frame, on dark charcoal
linen, one warm key from camera-left, generous dark negative space.

Usage (from anywhere):
  R=/tmp/claude-0/-home-user-parkdalebrass-revamp/e54d4393-a275-5163-bee1-b666adb65d3b/scratchpad/render
  $R/.venv/bin/python $R/scenes/hero/hero.py desktop            # draft  (~640 px long edge, 40 spp)
  $R/.venv/bin/python $R/scenes/hero/hero.py mobile og           # several variants
  $R/.venv/bin/python $R/scenes/hero/hero.py all --final         # full size, final samples, JPEG
  (run finals one at a time: desktop ~10 min, mobile ~9.5 min, og ~3.6 min on 2 threads)
Options
  --final              full size (VARIANTS[v]['final']) at final_samples, then post_process to JPEG
  --samples N --size WxH --seed N
  --set path=value     override any setting, e.g. --set key.elevation_deg=24
                       --set desktop.cam.frame_w=96  --set "og.cam.shift=(-0.22, 0.0)"
  --test --tag=_x      write to out/hero/tests/ with a suffix (comparisons; drafts stay clean)
  --border x0,y0,x1,y1 render only that region (fractions from the top-left), e.g. a full-size
                       sharpness / contact check:  desktop --final --samples 40 --border .5,.34,.76,.62
Outputs
  drafts:  out/hero/drafts/pb-standin-hero-<variant>-draft.png   (+ .jpg)
  finals:  out/hero/pb-standin-hero-<variant>.jpg                (+ .png master)
  raw renders (before post): out/hero/raw/
Variants and their final sizes: desktop 2400x2530, mobile 1600x2000, og 1200x630.
The set (piece positions, chain path, light) is shared, as on a real shoot; each variant has its
own camera and framing.  crops.py simulates the theme's object-fit crops; sheet.py compares images.
"""
import sys, os, math, argparse

R = '/tmp/claude-0/-home-user-parkdalebrass-revamp/e54d4393-a275-5163-bee1-b666adb65d3b/scratchpad/render'
sys.path.insert(0, R)
import numpy as np
import bpy
from mathutils import Vector
import pblib as pb

OUT = os.path.join(R, 'out', 'hero')

# ---------------------------------------------------------------------------------------------
# variants: final size, draft size, final samples, camera.  Everything a re-render needs.
# ---------------------------------------------------------------------------------------------
VARIANTS = {
    # right half of the desktop hero, ~1:1.  object-fit: cover crops it anywhere from 0.63:1
    # (960 px viewport) to 1.7:1 (tablet, 750-959 px), so the pieces sit in the middle ~50 %.
    # final_samples are sized to stay under ~12 min on 2 threads.  Measured on this set: the og
    # final (0.76 MP x 128 spp) took 216 s = 2.2 s per MP per sample.  So desktop 6.1 MP x 44 spp
    # ~ 9.8 min, mobile 3.2 MP x 80 ~ 9.4 min, og ~ 3.6 min.  OIDN denoising cleans the rest
    # (full-size detail crops at 32-40 spp were already clean).
    'desktop': dict(final=(2400, 2530), draft=(608, 640), final_samples=44, draft_samples=40,
                    cam=dict(look_at=(2.0, 0.0, 4.0), frame_w=92.0, elevation_deg=38.0,
                             azimuth_deg=0.0, focal_mm=100.0, fstop=20.0, shift=(0.0, 0.0)),
                    # (fstop is only used when SET['focus'] is a point; 'auto' computes it)
                    post=dict(vignette=0.16, grain=0.005, focus=(0.5, 0.5))),
    # separate 4:5 mobile render: phones crop it to ~0.9-1.1:1, so the pieces stay mid-height.
    'mobile': dict(final=(1600, 2000), draft=(512, 640), final_samples=80, draft_samples=40,
                   cam=dict(look_at=(2.0, -1.0, 4.0), frame_w=72.0, elevation_deg=40.0,
                            azimuth_deg=0.0, focal_mm=100.0, fstop=16.0, shift=(0.0, 0.0)),
                   post=dict(vignette=0.16, grain=0.005, focus=(0.5, 0.5))),
    # social preview 1200x630: pieces in the right third, dark room on the left for the wordmark.
    'og': dict(final=(1200, 630), draft=(640, 336), final_samples=128, draft_samples=40,
               cam=dict(look_at=(2.0, 0.0, 4.0), frame_w=130.0, elevation_deg=36.0,
                        azimuth_deg=0.0, focal_mm=100.0, fstop=16.0, shift=(-0.20, 0.0)),
               post=dict(vignette=0.12, grain=0.005, focus=(0.5, 0.5))),
}

# ---------------------------------------------------------------------------------------------
# the set (world mm; camera looks +Y from -Y; +X is frame right)
# ---------------------------------------------------------------------------------------------
SET = dict(
    pendant_center=(-9.0, -3.0),
    pendant_rot=19.0,            # deg; 0 = bail toward +Y (away from camera), + turns it to the left
    ring_loc=(13.0, -7.0),
    ring_rz=-34.0,               # deg; turns the signet 3/4 to camera
    ring_sink=0.25,              # pressed into the linen so it stands (stylist's trick)
    # chain arms in the BAIL frame (mm): u along the bail hole axis (+u = arm_right), w away from
    # the disc.  A relaxed necklace: a soft teardrop near the pendant whose strands sway left as
    # they recede, running out of every crop (the clasp end is not in shot).
    arm_right=[(1.5, 0.0), (5.0, 0.6), (10.0, 2.8), (15.0, 7.0), (19.0, 14.0), (22.0, 24.0),
               (23.5, 38.0), (23.0, 55.0), (21.0, 75.0), (17.0, 100.0), (11.0, 130.0),
               (4.0, 165.0), (-4.0, 205.0), (-12.0, 250.0), (-20.0, 300.0), (-27.0, 350.0)],
    arm_left=[(-1.5, 0.0), (-5.0, 0.7), (-10.0, 3.0), (-15.0, 7.5), (-19.0, 15.0), (-22.0, 26.0),
              (-24.0, 42.0), (-25.5, 62.0), (-27.0, 85.0), (-30.0, 112.0), (-35.0, 145.0),
              (-41.0, 185.0), (-48.0, 230.0), (-55.0, 280.0), (-61.0, 330.0)],
    ground='linen_soft',         # 'linen' (pblib default), 'linen_soft' (local, less regular), 'slate'
    linen_rot=7.0, linen_seed=11, linen_tone=1.1,
    # local linen tuning (see hero_linen): at hero scale (~26 px/mm) pblib's linen reads as a
    # regular basket mesh, so the hero uses longer slubs, more thread wander and a lower relief.
    linen_soft=dict(pitch=(0.42, 0.47), width=0.92, slub=0.9, slub_len=6.0, wander=0.38,
                    thread_height=0.045, tone_var=1.4, fuzz_var=0.55, fuzz_bump=0.8,
                    crevice=0.25, blotch=0.22, sheen=0.25),
    wrinkle=1.8, flat_radius=50.0, wrinkle_seed=4,   # soft linen undulation outside the set (mm)
    # glossy-only scrim behind the set for the flat polished faces (signet face, pendant dome):
    # centred `offset_deg` from the signet face's mirror direction, so the face shows a soft
    # bright-to-dark gradient instead of mirroring the black room.  It must sit closer than
    # pblib's back card (~240 mm from the face), or that card occludes it.
    scrim=dict(offset_deg=-2.5, half_height_deg=7.0, width=340.0, distance=190.0, strength=1.1,
               temperature=4400.0),
    face_scratches=0.07,         # polished faces: fewer fine scratches than pblib's 0.18 (cleaner)
    focus='auto',                # 'auto' = focus_pieces(); or an (x, y, z) point in mm
    # auto focus: both pieces sharp to within this blur (px at the FINAL size), like a
    # focus-stacked product shot; the receding chain and linen still fall off naturally
    max_piece_blur_px=2.5, fstop_range=(11.0, 90.0),
    # one warm-neutral key from camera-left, low enough to rake the linen, with a grid (spread)
    # so the set falls off into shadow toward frame-right and the back.
    key=dict(azimuth_deg=-70.0, elevation_deg=20.0, distance=300.0, size=(160.0, 240.0),
             intensity=1.0, temperature=4900.0, spread_deg=40.0, fill=0.035, card_strength=0.9,
             env=1.6),
    # balanced near a grey card, warmed slightly (brief: "warmed slightly in grade if needed"):
    # the linen reads warm charcoal, brass reads warm yellow (hue ~41-44 deg), not pale or orange
    white_balance_k=5400.0, exposure=-1.0,
)


def ground_height(gobj, xy):
    """Height (mm) of the ground mesh under each (x, y), by ray casting straight down."""
    bpy.context.view_layer.update()
    Mi = gobj.matrix_world.inverted()
    zs = []
    for x, y in xy:
        o = Mi @ Vector((x, y, 500.0))
        d = (Mi.to_3x3() @ Vector((0, 0, -1))).normalized()
        hit, loc, nrm, idx = gobj.ray_cast(o, d)
        zs.append((gobj.matrix_world @ loc).z if hit else 0.0)
    return np.array(zs)


def necklace_world(center, rotation_deg, arm_left, arm_right, seed=0, ground_z=0.0,
                   chain_material=None, pendant_material=None, face_material=None,
                   name='bellwoods', gobj=None):
    """Local variant of pb.necklace_flatlay: long arms that run out of frame (no clasp or end
    ring in shot) and are draped onto the (undulating) ground mesh `gobj`.  Arms are (u, w)
    in the bail frame: u along the bail hole axis, w away from the disc.  The pendant is settled
    face-up onto its bail and the chain is lifted into the bail hole."""
    pend = pb.round_pendant(material=pendant_material, face_material=face_material, name=name + '_pendant')
    pend.rotation_euler = (0, 0, math.radians(rotation_deg))
    pend.location = (center[0], center[1], 0)
    bpy.context.view_layer.update()
    tilt = pb.settle(pend, ground_z)
    c, ax, r_in, r_out = pb.pendant_bail_frame(pend)
    pc = np.array(c)
    ax = np.array(ax)
    ax[2] = 0
    ax /= np.linalg.norm(ax)
    yv = np.array([-ax[1], ax[0], 0.0])            # in-plane, pointing away from the disc
    if (pc[:2] - np.array(center)) @ yv[:2] < 0:
        yv = -yv
    z_hole_bottom = pc[2] - r_in

    def to_world(p):
        return pc[:2] + ax[:2] * p[0] + yv[:2] * p[1]

    pts = [to_world(p) for p in reversed(arm_left)] + [pc[:2]] + [to_world(p) for p in arm_right]
    pts3 = np.column_stack([np.array(pts), np.full(len(pts), ground_z)])
    dense = pb._resample(pts3, 0.4)
    d = np.linalg.norm(dense[:, :2] - pc[None, :2], axis=1)
    t = np.clip((d - 1.2) / 5.5, 0, 1)
    lift = (z_hole_bottom - ground_z) * (1 - t ** 2 * (3 - 2 * t))
    base = ground_height(gobj, dense[:, :2]) if gobj is not None else np.full(len(dense), ground_z)
    dense[:, 2] = np.maximum(base, ground_z + np.maximum(lift, 0))
    ch = pb.cable_chain(dense[::2], material=chain_material, mode='surface', seed=seed,
                        clasp_end=False, ring_start=False, name=name + '_chain')
    return dict(pendant=pend, chain=ch, bail_center=c, tilt=tilt)


def face_brass(variation=0.0, scratches=None):
    """Polished brass for the signet face and pendant face: pblib's polished_brass recipe with
    fewer fine scratches, so a plain face never reads as marked or engraved."""
    sc = SET['face_scratches'] if scratches is None else scratches
    return pb._metal('hero_face_brass_%g' % variation, pb.BRASS_POLISHED, 0.085, rough_var=0.018,
                     aniso=0.0, brush=0.0, scratches=sc, tone_var=0.05, seed=variation + 0.5,
                     micro=0.008)


def hero_linen(rotation_deg=0.0, seed=0.0, tone=1.0, p=None):
    """Charcoal linen tuned for the hero scale (same colour as pb.charcoal_linen), built with
    pblib's own fabric shader; only the weave parameters differ."""
    p = p or SET['linen_soft']
    c = 0.030 * tone
    return pb._fabric_mat('hero_linen', (c, c * 0.97, c * 0.92), (c * 0.93, c * 0.91, c * 0.87),
                          p['pitch'][0], p['pitch'][1], 'plain', p['width'], p['slub'],
                          p['slub_len'], p['wander'], p['thread_height'], rough=0.9,
                          sheen=p['sheen'], tone_var=p['tone_var'], fuzz_var=p['fuzz_var'],
                          fuzz_bump=p['fuzz_bump'], crevice=p['crevice'],
                          rotation_deg=rotation_deg, seed=seed, fuzz_freq=14.0, blotch=p['blotch'])


def ground_material(s):
    if s['ground'] == 'slate':
        return pb.dark_slate(seed=s['linen_seed'], tone=s['linen_tone'])
    if s['ground'] == 'linen':
        return pb.charcoal_linen(rotation_deg=s['linen_rot'], seed=s['linen_seed'], tone=s['linen_tone'])
    return hero_linen(s['linen_rot'], s['linen_seed'], s['linen_tone'])


def build_set(s=SET):
    flat = s['ground'] == 'slate'          # stone does not undulate
    g = pb.ground(ground_material(s), size=(1000, 1000), location=(0, 0),
                  wrinkle=0.0 if flat else s['wrinkle'], flat_radius=s['flat_radius'],
                  seed=s['wrinkle_seed'])
    # pieces: distinct material variations so nothing looks cloned
    ring = pb.signet_ring(material=pb.raw_brass(0.13), face_material=face_brass(0.31))
    pb.set_pose(ring, (s['ring_loc'][0], s['ring_loc'][1], 0), (0, 0, s['ring_rz']))
    pb.rest_on_ground(ring, sink=s['ring_sink'])
    nk = necklace_world(s['pendant_center'], s['pendant_rot'], s['arm_left'], s['arm_right'],
                        seed=5, chain_material=pb.raw_brass(0.57, brushed=0.6),
                        pendant_material=pb.raw_brass(0.22), face_material=face_brass(0.44),
                        gobj=g)
    return ring, nk


def check_ring_chain(ring, nk, margin=2.0):
    """Smallest xy distance between the chain links and the ring's footprint (bottom 3 mm)."""
    W = pb.world_vertices(ring)
    low = W[W[:, 2] < 3.0][:, :2]
    J = np.asarray(nk['chain']['joints'])[:, :2]
    d = np.sqrt(((J[:, None, :] - low[None, :, :]) ** 2).sum(2)).min()
    print('[hero] chain-to-ring footprint min xy distance: %.2f mm' % d)
    if d < margin:
        print('[hero] WARNING: chain within %.1f mm of the ring footprint; reroute the arms' % margin)
    return d


def setup_camera(v, w, h, focus=None):
    c = v['cam']
    aspect = w / h
    dist = pb.frame_distance(c['frame_w'], 1.0, c['focal_mm'], aspect=aspect)
    cam = pb.camera(look_at=c['look_at'], distance=dist, elevation_deg=c['elevation_deg'],
                    azimuth_deg=c['azimuth_deg'], focal_mm=c['focal_mm'], fstop=c['fstop'],
                    shift=c['shift'])
    bpy.context.view_layer.update()
    if focus is not None:
        # focus distance measured along the view axis to the focus point
        fwd = (cam.matrix_world.to_3x3() @ Vector((0, 0, -1))).normalized()
        cam.data.dof.focus_distance = (Vector(focus) - cam.location).dot(fwd)
    return cam


def focus_pieces(cam, objs, final_w, final_h, max_blur_px=2.5, fstop_range=(11.0, 90.0)):
    """Focus so every vertex of `objs` (the ring and pendant) is within max_blur_px of sharp at
    the final size: focus at the harmonic mean of the nearest and farthest depth, then the
    widest aperture that keeps the blur under the limit (clamped).  Uses Cycles' own model
    (pinhole field of view + thin aperture: blur/frame = A f |s-d| / (s d W_sensor)), so the
    number matches the render.  At these macro distances the pieces are ~30 mm deep, so the
    result is a small aperture: the look of a focus-stacked product shot, with the receding
    chain and linen still falling off."""
    fwd = (cam.matrix_world.to_3x3() @ Vector((0, 0, -1))).normalized()
    co = np.array(cam.location)
    depths = np.concatenate([(pb.world_vertices(o) - co) @ np.array(fwd) for o in objs])
    near, far = float(depths.min()), float(depths.max())
    f = cam.data.lens
    s_f = 2 * near * far / (near + far)
    sensor_w = cam.data.sensor_width * (final_w / final_h if final_w < final_h else 1.0)
    b = max_blur_px * sensor_w / final_w                 # allowed blur circle on the sensor (mm)
    A = b * s_f * near / (f * (s_f - near))              # aperture diameter (mm)
    N = min(max(f / A, fstop_range[0]), fstop_range[1])
    cam.data.dof.focus_distance = s_f
    cam.data.dof.aperture_fstop = N * bpy.context.scene.unit_settings.scale_length
    print('[hero] focus %.1f mm (pieces %.1f-%.1f mm deep), f/%.1f for <= %.1f px blur'
          % (s_f, near, far, N, max_blur_px))
    return s_f, N


def face_scrim(ring, cam, sc):
    """Glossy-only soft strip placed relative to the signet face's mirror direction."""
    W = pb.world_vertices(ring)
    top = W[W[:, 2] > W[:, 2].max() - 0.05]
    fc = Vector(top.mean(0))
    vdir = (fc - cam.location).normalized()
    m = Vector((vdir.x, vdir.y, -vdir.z))
    el = math.degrees(math.asin(m.z))
    az = math.degrees(math.atan2(m.x, -m.y))
    D = sc['distance']
    hh = 2 * D * math.tan(math.radians(sc['half_height_deg']))
    card = pb.reflector_card('hero_scrim', tuple(fc), az, el + sc['offset_deg'], D,
                             (sc['width'], hh), sc['strength'], sc['temperature'], axis='V', power=None)
    print('[hero] signet face mirror el %.1f az %.1f -> scrim at el %.1f' % (el, az, el + sc['offset_deg']))
    return card


def apply_override(spec):
    """'key.elevation_deg=22' edits SET; 'desktop.cam.frame_w=92' edits VARIANTS['desktop'].
    The value is a Python literal (number, tuple, list, dict, string)."""
    import ast
    path, val = spec.split('=', 1)
    keys = path.split('.')
    root = VARIANTS if keys[0] in VARIANTS else SET
    d = root
    for k in keys[:-1]:
        d = d[k]
    if keys[-1] not in d:
        raise KeyError('unknown setting %s' % path)
    try:
        d[keys[-1]] = ast.literal_eval(val)
    except (ValueError, SyntaxError):
        d[keys[-1]] = val
    print('[hero] override %s = %r' % (path, d[keys[-1]]))


def run(variant, final=False, samples=None, size=None, seed=3, tag='', test=False, border=None):
    v = VARIANTS[variant]
    w, h = size or (v['final'] if final else v['draft'])
    spp = samples or (v['final_samples'] if final else v['draft_samples'])
    s = SET
    pb.setup_scene(w, h, spp, seed=seed, exposure=s['exposure'], white_balance_k=s['white_balance_k'])
    ring, nk = build_set(s)
    check_ring_chain(ring, nk)
    k = s['key']
    pb.key_light(target=(0, 0, 4), azimuth_deg=k['azimuth_deg'], elevation_deg=k['elevation_deg'],
                 distance=k['distance'], size=k['size'], intensity=k['intensity'],
                 temperature=k['temperature'], spread_deg=k['spread_deg'], fill=k['fill'],
                 card_strength=k['card_strength'], env=k['env'],
                 back_elevation_deg=v['cam']['elevation_deg'] - 10.0)
    if s['focus'] == 'auto':
        cam = setup_camera(v, w, h)
        focus_pieces(cam, [ring, nk['pendant']], v['final'][0], v['final'][1],
                     s['max_piece_blur_px'], s['fstop_range'])
    else:
        cam = setup_camera(v, w, h, focus=s['focus'])
    face_scrim(ring, cam, s['scrim'])
    name = 'pb-standin-hero-%s' % variant
    if border:
        # detail check: render only a region (fractions of width/height from the TOP-left)
        x0, y0, x1, y1 = border
        r = bpy.context.scene.render
        r.use_border, r.use_crop_to_border = True, True
        r.border_min_x, r.border_max_x = x0, x1
        r.border_min_y, r.border_max_y = 1.0 - y1, 1.0 - y0
        raw = os.path.join(OUT, 'tests', name + '-detail' + tag + '.png')
        t = pb.render(raw)
        print('[hero] detail crop -> %s (%.1f s)' % (raw, t))
        return raw
    raw = os.path.join(OUT, 'raw', name + ('-final' if final else '-draft') + tag + '.png')
    t = pb.render(raw)
    if final:
        dst = os.path.join(os.path.join(OUT, 'tests') if test else OUT, name + tag + '.jpg')
        pb.post_process(raw, dst, size=v['final'], quality=90, **v['post'])
    else:
        dst = os.path.join(OUT, 'tests' if test else 'drafts', name + '-draft' + tag + '.jpg')
        pb.post_process(raw, dst, size=(w, h), quality=90, **v['post'])
    print('[hero] %s -> %s  (%.1f s)' % (variant, dst, t))
    return dst


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('variants', nargs='*', default=['desktop'])
    ap.add_argument('--final', action='store_true')
    ap.add_argument('--samples', type=int)
    ap.add_argument('--size')
    ap.add_argument('--seed', type=int, default=3)
    ap.add_argument('--tag', default='')
    ap.add_argument('--set', action='append', default=[], help="override, e.g. key.elevation_deg=22")
    ap.add_argument('--test', action='store_true', help='write the draft to out/hero/tests/')
    ap.add_argument('--border', help='detail check: x0,y0,x1,y1 fractions from the top-left')
    a = ap.parse_args()
    for spec in a.set:
        apply_override(spec)
    vs = list(VARIANTS) if 'all' in a.variants else a.variants
    size = tuple(map(int, a.size.split('x'))) if a.size else None
    for vn in vs:
        run(vn, final=a.final, samples=a.samples, size=size, seed=a.seed, tag=a.tag, test=a.test,
            border=tuple(map(float, a.border.split(','))) if a.border else None)
