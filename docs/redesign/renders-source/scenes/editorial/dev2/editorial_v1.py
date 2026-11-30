"""Parkdale Brass homepage "Considered forms" banner stand-ins (scene group "editorial").

LABELLED STAND-INS FOR THE UNPUBLISHED PREVIEW ONLY.  Real photography replaces them.

The brief (E4) asks for on-body workwear styling.  No people can be rendered, so this is a styled
FLAT-LAY that carries the same feeling: The Junction open cuff and The Bellwoods pendant on its
cable chain, lying on the hem end of a flattened leg of dark raw denim (3/1 twill, a turned-up
chain-stitched hem, rounded side fold) that lies across charcoal wool flannel.  High 3/4 view,
one warm key low from camera-left with long soft shadows, sparse, dark, lots of cloth texture.

Usage (from anywhere):
  R=/tmp/claude-0/-home-user-parkdalebrass-revamp/e54d4393-a275-5163-bee1-b666adb65d3b/scratchpad/render
  $R/.venv/bin/python $R/scenes/editorial/editorial.py desktop          # draft (640 px long edge, 40 spp)
  $R/.venv/bin/python $R/scenes/editorial/editorial.py desktop mobile   # both drafts
  $R/.venv/bin/python $R/scenes/editorial/editorial.py desktop --final  # full size, final spp, JPEG
  $R/.venv/bin/python $R/scenes/editorial/crops.py [drafts|final]      # theme crop simulation sheet
  (run finals one at a time: desktop 3360x1440 @ 56 spp ~ 9.5-10 min, mobile 1600x2000 @ 80 spp
   ~ 9-10 min, on 2 threads with nothing else rendering; see RENDER BUDGET below)
Options
  --final               full size (VARIANTS[v]['final']) at final_samples, then post_process to JPEG
  --samples N --size WxH --seed N
  --set path=value      override any setting, e.g. --set key.elevation_deg=24
                        --set desktop.cam.frame_w=330   --set "cuff.loc=(-20.0, 6.0)"
  --test --tag=_x       write to out/editorial/tests/ with a suffix (comparisons; drafts stay clean)
  --border x0,y0,x1,y1  render only that region (fractions from the top-left), e.g. a full-size
                        sharpness / contact check:  desktop --final --samples 32 --border .4,.3,.6,.7
  --topdown             diagnostic: orthographic top view of the whole set (layout check)
Outputs
  drafts:  out/editorial/drafts/pb-standin-editorial-<variant>-draft.png  (+ .jpg)
  finals:  out/editorial/pb-standin-editorial-<variant>.jpg                (+ .png master)
  raw renders (before post): out/editorial/raw/
Slots: homepage pb-editorial-banner `image` (desktop, 21:9, shown uncropped at >= 750 px) and
`image_mobile` (4:5; the theme shows it 440 px tall with object-fit: cover, so it is cropped to
anywhere from ~0.75:1 at 360 px to ~1.6:1 at 749 px: the pieces sit at 0.33-0.63 of its height,
inside the 0.25-0.75 band the widest crop keeps).  Desktop pieces: x 0.36-0.645 (centre third).

RENDER BUDGET (2 threads, nothing else rendering): full-size detail crops of this set measured
1.75-2.1 s per MP per sample on cloth and ~2.5 on the metal-heavy middle (denim + wool bump keep
adaptive sampling busy), plus ~10 s to build the set.  desktop final = 4.84 MP x 56 spp ~ 9.5-10
min; mobile final = 3.2 MP x 80 spp ~ 9-10 min (estimated from crops, not yet run end to end).
Full-size crops at 32 spp were already clean after OIDN.  If another render shares the CPU, expect
longer; lower --samples (48 / 64) rather than exceed ~12 min.

Rules kept: no text, logos, people, hands, packaging, tools, tags or engraving.  The denim has no
rivets, patches or labels.  Pieces are plain (D-44).
"""
import sys, os, math, argparse, ast

R = '/tmp/claude-0/-home-user-parkdalebrass-revamp/e54d4393-a275-5163-bee1-b666adb65d3b/scratchpad/render'
sys.path.insert(0, R)
import numpy as np
import bpy
from mathutils import Vector, Matrix, Quaternion
import pblib as pb

OUT = os.path.join(R, 'out', 'editorial')

# ---------------------------------------------------------------------------------------------
# variants: final size, draft size, samples, camera, post.  Everything a re-render needs.
# frame_w = width of the frame (mm) at the look-at point.
# ---------------------------------------------------------------------------------------------
VARIANTS = {
    # 21:9, shown uncropped on desktop (aspect-ratio: 21/9).  Pieces inside the centre third.
    'desktop': dict(final=(3360, 1440), draft=(640, 274), final_samples=56, draft_samples=40,
                    cam=dict(look_at=(-5.0, 2.0, 3.0), frame_w=340.0, elevation_deg=62.0,
                             azimuth_deg=0.0, focal_mm=100.0, shift=(0.0, 0.0)),
                    post=dict(vignette=0.18, grain=0.005, focus=(0.5, 0.5))),
    # 4:5 separate camera, closer; pieces in the middle band so the 1.6:1 mobile crop keeps them.
    'mobile': dict(final=(1600, 2000), draft=(512, 640), final_samples=80, draft_samples=40,
                   # camera swung 12 deg to the right: the key becomes a pure side light, the hem
                   # runs up-right and the hem's corner and the wool show at the bottom left
                   cam=dict(look_at=(-4.0, 5.0, 3.0), frame_w=168.0, elevation_deg=62.0,
                            azimuth_deg=12.0, focal_mm=100.0, shift=(0.0, 0.0)),
                   post=dict(vignette=0.14, grain=0.005, focus=(0.5, 0.5))),
}

# ---------------------------------------------------------------------------------------------
# the set (world mm; camera looks +Y from -Y; +X is frame right; z up, wool top at z ~ 0)
# ---------------------------------------------------------------------------------------------
SET = dict(
    wool=dict(rotation_deg=9.0, seed=3, tone=0.95, tint=(0.84, 0.91, 1.05), size=(1400.0, 1400.0), grid=3.0,
              wrinkle=1.6, wrinkle_seed=7, flat_center=(0.0, 0.0), flat_radius=70.0,
              flat_ramp=60.0,
              # soft fold ridges in the wool: (x0, y0, x1, y1, height mm, half-width mm)
              ridges=[(60.0, -150.0, 230.0, -40.0, 3.0, 12.0)]),
    # the denim: hem end of a flattened jean leg.  origin = centre of the hem fold edge, angle =
    # direction of the leg (toward the waist, off frame) in degrees from +X.
    denim=dict(origin=(40.0, -45.0), angle_deg=122.0, width=196.0, taper=0.035, length=520.0,
               h_leg=2.2, h_hem=5.6, hem_w=14.0, corner_r=4.0,
               side_wobble=0.9, end_wobble=0.7, wrinkle=0.8, wobble_seed=5,
               # the top layer puffs a little over the trapped air in the middle of the leg (mm)
               puff=0.9,
               # where the pieces lie, the undulation is damped so they sit flat: (x, y, r) world
               flat_zones=[(-22.0, 10.0, 40.0), (34.0, -8.0, 16.0)], flat_keep=0.15,
               # soft creases (u0, v0, u1, v1, height, half-width), leg frame, kept clear of the pieces
               creases=[(70.0, -95.0, 210.0, -30.0, 1.6, 7.0), (150.0, 98.0, 260.0, 45.0, 1.3, 6.0),
                        (25.0, 98.0, 70.0, 70.0, 1.0, 5.0), (200.0, -60.0, 300.0, 20.0, 1.2, 9.0)],
               roping=0.11, roping_pitch=7.5,
               stitch_u=11.2, stitch_len=2.9, stitch_gap=0.55, thread_w=0.62, thread_h=0.40,
               tone=1.1, seed=4, rotation_deg=0.0,
               warp=(0.0100, 0.0115, 0.0185), weft=(0.030, 0.030, 0.031),
               thread_color=(0.052, 0.041, 0.029)),   # muted tobacco cotton, low saturation
    cuff=dict(loc=(-22.0, 10.0), rz=-30.0, sink=0.12, variation=0.6),
    # pendant centre (xy), rotation (deg; 0 = bail toward +Y, away from camera)
    pendant=dict(center=(34.0, -8.0), rot=12.0, sink=0.06,
                 # chain arms in the BAIL frame (u along the bail hole axis, w away from the disc);
                 # both strands run up and out of every frame (the clasp end is not in shot),
                 # drifting left with the leg so the chain stays on the denim
                 arm_right=[(1.5, 0.0), (5.0, 0.6), (9.5, 2.6), (13.5, 6.5), (16.0, 12.0),
                            (17.2, 20.0), (17.6, 32.0), (16.8, 48.0), (14.0, 66.0), (9.5, 88.0),
                            (6.0, 112.0), (5.0, 140.0), (2.0, 172.0), (-6.0, 205.0), (-15.0, 240.0)],
                 arm_left=[(-1.5, 0.0), (-5.0, 0.7), (-9.5, 2.8), (-13.0, 7.0), (-15.0, 13.0),
                           (-16.0, 22.0), (-16.8, 35.0), (-18.5, 52.0), (-22.0, 70.0),
                           (-27.0, 90.0), (-30.5, 114.0), (-31.5, 142.0), (-35.0, 175.0),
                           (-43.0, 208.0), (-52.0, 242.0)]),
    # glossy-only soft strip for the polished pendant face, placed relative to the face's mirror
    # direction so the face shows a soft bright-to-dark gradient (as in a studio), not flat yellow
    scrim=dict(offset_deg=-3.0, half_height_deg=6.0, width=300.0, distance=170.0, strength=1.0,
               temperature=4500.0),
    focus='auto', max_piece_blur_px=2.2, fstop_range=(5.6, 32.0),
    # one warm key, low (13 deg) from camera-left: long soft shadows to the right, raking the
    # twill (intensity raised to make up for the grazing angle).  Far away (800 mm) so the falloff
    # across a 340 mm frame is a gentle left-to-right gradient, not a hot spot.
    key=dict(target=(0.0, 0.0, 3.0), azimuth_deg=-78.0, elevation_deg=13.0, distance=800.0,
             size=(380.0, 560.0), intensity=1.25, temperature=4900.0, spread_deg=50.0, fill=0.035, card_strength=0.9,
             env=1.6),
    white_balance_k=5400.0, exposure=-1.0,
)


# ---------------------------------------------------------------------------------------------
# small helpers
# ---------------------------------------------------------------------------------------------
def smoothstep(e0, e1, x):
    t = np.clip((x - e0) / (e1 - e0), 0.0, 1.0)
    return t * t * (3 - 2 * t)


def graded_positions(total, spacing_fn):
    """Positions 0..total whose spacing is spacing_fn(distance), rescaled to end at total."""
    pos = [0.0]
    x = 0.0
    while x < total:
        x += float(spacing_fn(x))
        pos.append(x)
    pos = np.array(pos)
    return pos * (total / pos[-1])


def surface_height(xy, objs, z_from=200.0):
    """Highest surface (mm) among `objs` under each (x, y), by ray casting straight down."""
    bpy.context.view_layer.update()
    out = np.full(len(xy), -1e9)
    for o in objs:
        Mi = o.matrix_world.inverted()
        d = (Mi.to_3x3() @ Vector((0, 0, -1))).normalized()
        for k, (x, y) in enumerate(xy):
            hit, loc, nrm, idx = o.ray_cast(Mi @ Vector((x, y, z_from)), d)
            if hit:
                out[k] = max(out[k], (o.matrix_world @ loc).z)
    out[out < -1e8] = 0.0
    return out


def rest_on_surface(obj, surfs, sink=0.0, tilt=True, band=0.6, max_pts=1500):
    """Rest obj on the (gently undulating) surfaces below it: optionally tilt it to the plane
    fitted under its footprint, then lift it so its lowest contact presses `sink` mm into the
    cloth.  Returns (tilt_deg, max_penetration_after)."""
    bpy.context.view_layer.update()

    def low_pts():
        W = pb.world_vertices(obj)
        lo = W[W[:, 2] < W[:, 2].min() + band]
        return lo[::max(1, len(lo) // max_pts)]

    tdeg = 0.0
    if tilt:
        lo = low_pts()
        hz = surface_height(lo[:, :2], surfs)
        A = np.column_stack([lo[:, 0], lo[:, 1], np.ones(len(lo))])
        (a, b, c), *_ = np.linalg.lstsq(A, hz, rcond=None)
        n = Vector((-a, -b, 1.0)).normalized()
        q = Vector((0, 0, 1)).rotation_difference(n)
        tdeg = math.degrees(q.angle)
        com = Vector(lo.mean(0))
        T = Matrix.Translation(com)
        obj.matrix_world = T @ q.to_matrix().to_4x4() @ T.inverted() @ obj.matrix_world
        bpy.context.view_layer.update()
    lo = low_pts()
    hz = surface_height(lo[:, :2], surfs)
    lift = float(np.max(hz - lo[:, 2])) - sink
    obj.location.z += lift
    bpy.context.view_layer.update()
    return tdeg, sink


# ---------------------------------------------------------------------------------------------
# cloth surfaces
# ---------------------------------------------------------------------------------------------
def wool_height(X, Y, s=None):
    """Charcoal wool undulation (mm): slow soft waves, flat around the set, plus fold ridges."""
    w = (s or SET)['wool']
    rng = np.random.default_rng(w['wrinkle_seed'])
    H = np.zeros_like(np.asarray(X, float))
    for k in range(6):
        ang = rng.uniform(0, np.pi)
        lam = rng.uniform(55, 150)
        ph = rng.uniform(0, 2 * np.pi)
        H = H + np.sin((np.cos(ang) * X + np.sin(ang) * Y) * 2 * np.pi / lam + ph) / 6 ** 0.5
    cx, cy = w['flat_center']
    t = smoothstep(w['flat_radius'], w['flat_radius'] + w['flat_ramp'], np.hypot(X - cx, Y - cy))
    H = H * w['wrinkle'] * t
    for (x0, y0, x1, y1, hh, hw) in w['ridges']:
        dx, dy = x1 - x0, y1 - y0
        L = math.hypot(dx, dy)
        nx, ny = -dy / L, dx / L
        dist = (X - x0) * nx + (Y - y0) * ny
        along = ((X - x0) * dx + (Y - y0) * dy) / L
        fade = smoothstep(-80, 0, along) * (1 - smoothstep(L, L + 80, along))
        H = H + hh * np.exp(-(dist / hw) ** 2) * fade
    return H


def build_wool(s):
    w = s['wool']
    sx, sy = w['size']
    n_x, n_y = int(sx / w['grid']) + 1, int(sy / w['grid']) + 1
    xs = np.linspace(-sx / 2, sx / 2, n_x)
    ys = np.linspace(-sy / 2, sy / 2, n_y) + 150.0
    X, Y = np.meshgrid(xs, ys, indexing='ij')
    Z = wool_height(X, Y, s)
    V = np.stack([X.ravel(), Y.ravel(), Z.ravel()], 1)
    idx = np.arange(n_x * n_y).reshape(n_x, n_y)
    F = np.stack([idx[:-1, :-1].ravel(), idx[1:, :-1].ravel(), idx[1:, 1:].ravel(),
                  idx[:-1, 1:].ravel()], 1)
    mat = wool_mat(rotation_deg=w['rotation_deg'], seed=w['seed'], tone=w['tone'], tint=w['tint'])
    return pb._mesh_from_arrays('ed_wool', V, F, None, V[:, :2].copy(), materials=[mat])


def wool_mat(rotation_deg=0.0, seed=0.0, tone=1.0, tint=(1.0, 1.0, 1.0), relief=0.04):
    """Charcoal wool flannel.  pblib's 2/2 twill weave (lower relief) under a soft nap: visible
    heather (sparse light and dark fibre flecks ~0.3 x 1 mm, in two directions), slow mottling
    and fibre fuzz.  pblib's charcoal_wool read as a crisp technical twill at banner scale (its
    heather is ~0.04 mm, below a pixel).  `tint` is tuned against the Khronos PBR Neutral toe,
    which subtracts an offset set by the darkest channel and so strongly amplifies any small cast
    in a near-black cloth (pblib's warm-neutral base read olive-brown, sat ~0.15)."""
    mat, nt, bsdf, nb = pb._new_mat('ed_wool')
    P = nb.mapping(pb._coords(nb, 'Object'), rot_deg=(0, 0, rotation_deg))
    s = float(seed)
    wv = pb._weave(nb, P, 0.62, 0.62, 'twill22', 1.0, 0.35, 3.0, 0.25, s, 7.0)
    c = 0.020 * tone
    base = (c * tint[0], c * tint[1], c * tint[2])
    h1 = nb.noise(nb.mapping(P, loc=(s * 3.0, 0, 0), rot_deg=(0, 0, 30), scale=(1.0, 3.5, 3.5)),
                  scale=1.0, detail=2, rough=0.5)
    h2 = nb.noise(nb.mapping(P, loc=(0, s * 5.0, 1.0), rot_deg=(0, 0, -55), scale=(1.0, 3.5, 3.5)),
                  scale=1.0, detail=2, rough=0.5)
    light = nb.mx(nb.ss(h1, 0.63, 0.73), nb.ss(h2, 0.65, 0.75))
    dark = nb.ss(nb.noise(nb.vm('MULTIPLY', P, (2.5, 2.5, 2.5)), scale=1.0, detail=2), 0.58, 0.7)
    mott = nb.noise(nb.vm('ADD', P, (s * 7.0, 0, 0)), scale=0.12, detail=3, rough=0.55)
    mott2 = nb.noise(nb.vm('ADD', P, (0, s * 9.0, 0)), scale=0.025, detail=2)
    f = nb.madd(nb.sub(mott, 0.5), 0.35, 1.0)
    f = nb.mul(f, nb.madd(nb.sub(mott2, 0.5), 0.3, 1.0))
    f = nb.mul(f, nb.madd(nb.sub(wv['tone'], 0.5), 0.15, 1.0))
    f = nb.mul(f, nb.madd(wv['h'], 0.2, 0.8))
    f = nb.mul(f, nb.madd(dark, -0.35, 1.0))
    f = nb.madd(light, 1.6, f)
    nb.set(bsdf, 'Base Color', nb.mulc(base, f))
    nb.set(bsdf, 'Roughness', 0.95)
    nb.set(bsdf, 'Specular IOR Level', 0.0)
    nb.set(bsdf, 'Sheen Weight', 0.5)
    nb.set(bsdf, 'Sheen Roughness', 0.5)
    fuzz = nb.noise(nb.vm('MULTIPLY', P, (2.2, 2.2, 2.2)), scale=1.0, detail=3, rough=0.6)
    hgt = nb.madd(wv['h'], 0.5, nb.madd(fuzz, 0.6, nb.mul(light, 0.3)))
    nb.set(bsdf, 'Normal', nb.bump(hgt, strength=1.0, distance=relief))
    return mat


def fabric_mat_uv(name, base_warp, base_weft, pitch_warp, pitch_weft, pattern, width, slub,
                  slub_len, wander, thread_height, rough=0.85, sheen=0.4, sheen_tint=(1, 1, 1),
                  tone_var=0.35, fuzz_var=0.35, fuzz_bump=0.25, crevice=0.45, rotation_deg=0.0,
                  seed=0.0, fuzz_freq=18.0, blotch=0.15, uv_swap=True):
    """pblib's woven-fabric shader, but driven by the mesh UV map (in mm) instead of object
    coordinates, so the weave follows the cloth around folds and hems.  With uv_swap the warp
    (pblib: along Y) follows U (along the leg)."""
    mat, nt, bsdf, nb = pb._new_mat(name)
    u, v, _ = nb.sep(pb._uv(nb))
    P0 = nb.vec(v, u, 0.0) if uv_swap else nb.vec(u, v, 0.0)
    P = nb.mapping(P0, rot_deg=(0, 0, rotation_deg))
    wv = pb._weave(nb, P, pitch_warp, pitch_weft, pattern, width, slub, slub_len, wander, seed, fuzz_freq)
    base = nb.mixc(wv['mask'], base_weft, base_warp)
    tone = nb.madd(nb.sub(wv['tone'], 0.5), tone_var, 1.0)
    fz = nb.madd(nb.sub(wv['fuzz'], 0.5), fuzz_var * 2.0, 1.0)
    cre = nb.madd(wv['h'], crevice, 1.0 - crevice)
    bl = nb.noise(nb.vm('ADD', P, (seed * 13.0, 0, 0)), scale=0.03, detail=3, rough=0.6)
    blf = nb.madd(nb.sub(bl, 0.5), blotch * 2.0, 1.0)
    f = nb.mul(nb.mul(nb.mul(tone, fz), cre), blf)
    nb.set(bsdf, 'Base Color', nb.mulc(base, f))
    nb.set(bsdf, 'Roughness', rough)
    nb.set(bsdf, 'Specular IOR Level', 0.0)
    nb.set(bsdf, 'Sheen Weight', sheen)
    nb.set(bsdf, 'Sheen Roughness', 0.45)
    nb.set(bsdf, 'Sheen Tint', sheen_tint)
    height = nb.madd(nb.sub(wv['fuzz'], 0.5), fuzz_bump, wv['h'])
    nb.set(bsdf, 'Normal', nb.bump(height, strength=1.0, distance=thread_height))
    return mat


def denim_uv(tone=1.0, seed=0.0, rotation_deg=0.0, warp=(0.0090, 0.0112, 0.0205),
             weft=(0.030, 0.030, 0.031)):
    """pblib raw_denim recipe (very dark indigo 3/1 twill, lighter weft), UV-driven.  pblib's
    warp (0.0075, 0.0105, 0.026) read as a saturated navy here (the Khronos toe amplifies casts in
    near-black colours); real raw indigo under a warm key is a greyer blue-black."""
    warp = tuple(v * tone for v in warp)
    weft = tuple(v * tone for v in weft)
    # vs pblib: slubbier, longer slubs and more per-yarn tone (rope-dyed warp is uneven), a bit
    # more thread wander and blotch, so it reads as raw denim rather than a smooth satin twill
    return fabric_mat_uv('ed_denim', warp, weft, 0.30, 0.34, 'twill31', 0.95, 0.55, 4.5, 0.10, 0.085,
                         rough=0.78, sheen=0.12, sheen_tint=(0.55, 0.65, 1.0), tone_var=0.85,
                         fuzz_var=0.32, fuzz_bump=0.2, crevice=0.5, rotation_deg=rotation_deg,
                         seed=seed, fuzz_freq=20.0, blotch=0.2)


def thread_mat(color):
    """Cotton stitching thread: muted tobacco, matte, twisted-ply relief along the thread."""
    mat, nt, bsdf, nb = pb._new_mat('ed_thread')
    u, v, _ = nb.sep(pb._uv(nb))
    ply = nb.m('SINE', nb.mul(nb.add(nb.div(u, 0.42), nb.mul(v, 2.0)), 2 * math.pi))
    n = nb.noise(nb.vec(nb.mul(u, 3.0), nb.mul(v, 3.0), 0.0), scale=1.0, detail=2)
    f = nb.madd(nb.madd(ply, 0.12, 0.0), 1.0, nb.madd(nb.sub(n, 0.5), 0.4, 1.0))
    nb.set(bsdf, 'Base Color', nb.mulc(color, f))
    nb.set(bsdf, 'Roughness', 0.8)
    nb.set(bsdf, 'Specular IOR Level', 0.2)
    nb.set(bsdf, 'Sheen Weight', 0.3)
    nb.set(bsdf, 'Sheen Roughness', 0.4)
    nb.set(bsdf, 'Normal', nb.bump(nb.madd(ply, 0.5, 0.5), strength=0.6, distance=0.04))
    return mat


def build_denim(s):
    """Hem end of a flattened raw-denim jean leg as a dense height-field shell over the wool.
    Leg frame: u along the leg from the hem fold (u = 0), v across (+v = left of the leg axis).
    The stack is h_leg thick (two layers) and h_hem in the turned-up hem band (u < hem_w); every
    outline edge is a rounded fold (radius = half the local stack).  UVs are arc length in mm so
    the twill runs over the folds.  Returns (object, grid dict for stitches)."""
    d = s['denim']
    rng = np.random.default_rng(d['wobble_seed'])
    W0, L = d['width'], d['length']
    th = math.radians(d['angle_deg'])
    ax = np.array([math.cos(th), math.sin(th)])
    bx = np.array([-math.sin(th), math.cos(th)])
    O = np.array(d['origin'], float)

    # along the leg (t from the hem fold): very fine at the fold, fine through the hem band
    hw_ = d['hem_w']

    def sp_t(t):
        if t < 4.0:
            return 0.02 + 0.03 * t
        if t < hw_ + 4.0:
            return 0.14
        return min(1.0, 0.14 + (t - hw_ - 4.0) * 0.02)
    T = graded_positions(L, sp_t)

    # across (distance from the nearer side fold): very fine at the folds
    def sp_e(x):
        e = min(x, W0 - x)
        if e < 5.0:
            return 0.02 + 0.04 * e
        return min(0.6, 0.22 + (e - 5.0) * 0.04)
    E = graded_positions(W0, sp_e)
    S = 2 * E / W0 - 1.0                       # -1 .. 1 across

    # outline wobble (folds are never ruler-straight)
    def wob(x, amp, n=3, lam=(40, 140)):
        out = np.zeros_like(x)
        for k in range(n):
            l_ = rng.uniform(*lam)
            out += np.sin(x * 2 * np.pi / l_ + rng.uniform(0, 2 * np.pi)) * amp / n ** 0.5
        return out

    TT, SS = np.meshgrid(T, S, indexing='ij')
    hw_l = W0 / 2 + d['taper'] * TT + wob(TT, d['side_wobble'])     # half width, +v side
    hw_r = W0 / 2 + d['taper'] * TT + wob(TT, d['side_wobble'])     # half width, -v side
    hw = np.where(SS >= 0, hw_l, hw_r)
    V_ = SS * hw
    t0 = wob(SS * W0 / 2, d['end_wobble'], n=2, lam=(60, 160))     # end fold wobble
    U_ = TT + t0

    # inner distance to the outline (rounded corners in plan)
    d_side = (1 - np.abs(SS)) * hw
    d_end = TT
    rc = d['corner_r']
    qx, qy = rc - d_side, rc - d_end
    corner = (qx > 0) & (qy > 0)
    dist = np.where(corner, rc - np.hypot(np.maximum(qx, 0), np.maximum(qy, 0)), np.minimum(d_side, d_end))

    # stack height: hem band thicker, soft step at the turned edge (inside the hem band)
    hem = 1.0 - smoothstep(hw_ - 1.6, hw_ + 1.0, TT)
    H = d['h_leg'] + (d['h_hem'] - d['h_leg']) * hem
    r = H / 2.0
    q = dist / r
    prof = np.where(q >= 1.0, 1.0, 0.5 + 0.5 * np.sqrt(np.clip(1 - (1 - np.clip(q, 0, 1)) ** 2, 0, 1)))
    inside = dist > 1e-6
    # gentle cloth undulation + soft creases (fade toward the outline so folds stay round)
    wr = np.zeros_like(TT)
    for k in range(5):
        a_ = rng.uniform(0, np.pi)
        l_ = rng.uniform(22, 75)
        wr += np.sin((math.cos(a_) * U_ + math.sin(a_) * V_) * 2 * np.pi / l_ + rng.uniform(0, 6.3)) / 5 ** 0.5
    wr *= d['wrinkle']
    for (u0, v0, u1, v1, hh, hwc) in d['creases']:
        du, dv = u1 - u0, v1 - v0
        Lc = math.hypot(du, dv)
        nu, nv = -dv / Lc, du / Lc
        dd = (U_ - u0) * nu + (V_ - v0) * nv
        al = ((U_ - u0) * du + (V_ - v0) * dv) / Lc
        fade = smoothstep(-25, 10, al) * (1 - smoothstep(Lc - 10, Lc + 25, al))
        wr += hh * np.exp(-(dd / hwc) ** 2) * fade
    # chain-stitched hems twist ("roping"): faint diagonal ripples across the hem band
    rop = d['roping'] * np.sin((V_ + 0.55 * U_) * 2 * np.pi / d['roping_pitch']) * hem * smoothstep(1.5, 4.0, dist)
    # trapped-air puff: highest mid-leg, zero at the side folds, damped in the hem band
    wr = wr + d['puff'] * (1 - SS ** 2) * smoothstep(hw_ + 2.0, hw_ + 30.0, TT)

    XY = O[None, None, :] + U_[..., None] * ax[None, None, :] + V_[..., None] * bx[None, None, :]
    X, Y = XY[..., 0], XY[..., 1]
    # damp the undulation and the puff under the pieces so they sit flat and fully in contact
    # (as if their weight pressed the loose top layer down a fraction of a millimetre)
    damp = np.ones_like(X)
    for (fx, fy, fr) in d['flat_zones']:
        damp = np.minimum(damp, d['flat_keep'] + (1 - d['flat_keep']) * smoothstep(fr, fr + 25.0, np.hypot(X - fx, Y - fy)))
    wr = wr * damp
    wr = wr * smoothstep(0.0, 6.0, dist) + rop
    base = wool_height(X, Y, s)
    Z = np.where(inside, base + H * prof + wr, base - 0.35)
    P = np.stack([X, Y, Z], -1)

    # arc-length UVs (mm)
    du_ = np.linalg.norm(np.diff(P, axis=0), axis=-1)
    Uuv = np.concatenate([np.zeros((1, P.shape[1])), np.cumsum(du_, axis=0)], 0)
    dv_ = np.linalg.norm(np.diff(P, axis=1), axis=-1)
    Vuv = np.concatenate([np.zeros((P.shape[0], 1)), np.cumsum(dv_, axis=1)], 1)
    jc = np.argmin(np.abs(S))
    Vuv = Vuv - Vuv[:, jc:jc + 1]

    nt_, ns_ = P.shape[:2]
    Vt = P.reshape(-1, 3)
    UV = np.stack([Uuv.ravel(), Vuv.ravel()], 1)
    idx = np.arange(nt_ * ns_).reshape(nt_, ns_)
    F = np.stack([idx[:-1, :-1].ravel(), idx[:-1, 1:].ravel(), idx[1:, 1:].ravel(),
                  idx[1:, :-1].ravel()], 1)
    mat = denim_uv(d['tone'], d['seed'], d['rotation_deg'], d['warp'], d['weft'])
    ob = pb._mesh_from_arrays('ed_denim', Vt, F, None, UV, materials=[mat])
    pb._log('denim: %d x %d grid, %d verts' % (nt_, ns_, len(Vt)))
    grid = dict(P=P, T=T, S=S, Vuv=Vuv, dist=dist, H=H, base=base, Z=Z)
    return ob, grid


def build_stitches(s, grid):
    """Hem stitching: short thread dashes along the cross-section row at u = stitch_u, following
    the surface (over the top and around the upper half of each side fold), ends tucked in."""
    d = s['denim']
    P, T, Vuv, H, base, Z = grid['P'], grid['T'], grid['Vuv'], grid['H'], grid['base'], grid['Z']
    i = int(np.argmin(np.abs(T - d['stitch_u'])))
    row = P[i]
    rowB = P[min(i + 1, len(T) - 1)]
    vv = Vuv[i]
    # usable span: where the surface is on the top or the upper half of the fold
    ok = (Z[i] - base[i]) > 0.62 * H[i]
    js = np.where(ok)[0]
    v_lo, v_hi = vv[js.min()], vv[js.max()]
    rng = np.random.default_rng(11)
    tw, thh = d['thread_w'] / 2, d['thread_h'] / 2
    Vs, Fs, UVs = [], [], []
    off = 0
    nw = 10
    pos = v_lo + 0.8
    while pos + d['stitch_len'] < v_hi - 0.8:
        a, b = pos, pos + d['stitch_len'] * rng.uniform(0.95, 1.05)
        m = 26
        sv = np.linspace(a, b, m)
        C = np.stack([np.interp(sv, vv, row[:, k]) for k in range(3)], 1)
        Cb = np.stack([np.interp(sv, vv, rowB[:, k]) for k in range(3)], 1)
        Tg = np.gradient(C, axis=0)
        Tg /= np.linalg.norm(Tg, axis=1, keepdims=True)
        A = Cb - C
        A -= (A * Tg).sum(1, keepdims=True) * Tg
        A /= np.linalg.norm(A, axis=1, keepdims=True) + 1e-12
        N = np.cross(A, Tg)
        N *= np.sign(N[:, 2:3] + 1e-9)
        A = np.cross(Tg, N)
        x = np.linspace(0, 1, m)
        # lift: thread sits proud in the middle, dives into the cloth at both ends
        lift = thh * 0.75 * np.sin(np.pi * x) ** 0.5 - thh * 0.35
        slant = rng.normal(0, 0.12)
        C2 = C + N * lift[:, None] + A * (slant * (x - 0.5))[:, None]
        ang = np.linspace(0, 2 * np.pi, nw, endpoint=False)
        taper = 0.55 + 0.45 * np.sin(np.pi * x) ** 0.35
        ring = (np.cos(ang)[None, :, None] * A[:, None, :] * tw * taper[:, None, None] +
                np.sin(ang)[None, :, None] * N[:, None, :] * thh * taper[:, None, None])
        Vk = (C2[:, None, :] + ring).reshape(-1, 3)
        ii = np.arange(m * nw).reshape(m, nw)
        Fk = np.stack([ii[:-1, :].ravel(), ii[1:, :].ravel(), np.roll(ii[1:, :], -1, 1).ravel(),
                       np.roll(ii[:-1, :], -1, 1).ravel()], 1)
        UVk = np.stack([np.repeat(sv - a, nw), np.tile(ang / (2 * np.pi), m)], 1)
        Vs.append(Vk)
        Fs.append(Fk + off)
        UVs.append(UVk)
        off += len(Vk)
        pos = b + d['stitch_gap'] * rng.uniform(0.85, 1.15)
    V = np.vstack(Vs)
    F = np.vstack(Fs)
    UV = np.vstack(UVs)
    ob = pb._mesh_from_arrays('ed_hem_stitch', V, F, None, UV, materials=[thread_mat(d['thread_color'])])
    pb._log('hem stitches: %d' % len(Vs))
    return ob


# ---------------------------------------------------------------------------------------------
# pieces
# ---------------------------------------------------------------------------------------------
def face_brass(variation=0.0, scratches=0.07):
    """Polished brass for the pendant face: pblib's polished recipe with fewer fine scratches,
    so a plain face never reads as marked or engraved."""
    return pb._metal('ed_face_brass_%g' % variation, pb.BRASS_POLISHED, 0.085, rough_var=0.018,
                     aniso=0.0, brush=0.0, scratches=scratches, tone_var=0.05, seed=variation + 0.5,
                     micro=0.008)


def necklace_on(surfs, center, rotation_deg, arm_left, arm_right, seed=0, sink=0.06,
                chain_material=None, pendant_material=None, face_material=None, name='bellwoods'):
    """The Bellwoods face-up on the cloth (settled onto its bail), its chain threaded through the
    bail (lifted into the hole) and draped onto the cloth surfaces by ray casting.  Arms are
    (u, w) in the bail frame; both run out of frame (no clasp in shot)."""
    pend = pb.round_pendant(material=pendant_material, face_material=face_material, name=name + '_pendant')
    pend.rotation_euler = (0, 0, math.radians(rotation_deg))
    pend.location = (center[0], center[1], 0)
    bpy.context.view_layer.update()
    tilt = pb.settle(pend, 0.0)
    rest_on_surface(pend, surfs, sink=sink, tilt=False, band=0.3)
    c, ax, r_in, r_out = pb.pendant_bail_frame(pend)
    pc = np.array(c)
    ax = np.array(ax)
    ax[2] = 0
    ax /= np.linalg.norm(ax)
    yv = np.array([-ax[1], ax[0], 0.0])
    if (pc[:2] - np.array(center)) @ yv[:2] < 0:
        yv = -yv
    z_hole_bottom = pc[2] - r_in

    def to_world(p):
        return pc[:2] + ax[:2] * p[0] + yv[:2] * p[1]

    pts = [to_world(p) for p in reversed(arm_left)] + [pc[:2]] + [to_world(p) for p in arm_right]
    pts3 = np.column_stack([np.array(pts), np.zeros(len(pts))])
    dense = pb._resample(pts3, 0.4)
    base = surface_height(dense[:, :2], surfs)
    dd = np.linalg.norm(dense[:, :2] - pc[None, :2], axis=1)
    t = np.clip((dd - 1.2) / 5.5, 0, 1)
    ground_here = float(np.interp(0.0, dd, base)) if len(dd) else 0.0
    lift = (z_hole_bottom - ground_here) * (1 - t ** 2 * (3 - 2 * t))
    dense[:, 2] = np.maximum(base, ground_here + np.maximum(lift, 0)) - 0.05   # settles into the cloth
    ch = pb.cable_chain(dense[::2], material=chain_material, mode='surface', seed=seed,
                        clasp_end=False, ring_start=False, name=name + '_chain')
    return dict(pendant=pend, chain=ch, bail_center=c, tilt=tilt)


def build_set(s=SET):
    wool = build_wool(s)
    denim, grid = build_denim(s)
    stitches = build_stitches(s, grid)
    cf = s['cuff']
    cuff = pb.open_cuff(material=pb.raw_brass(cf['variation']))
    pb.set_pose(cuff, (cf['loc'][0], cf['loc'][1], 10.0), (0, 0, cf['rz']))
    tdeg, _ = rest_on_surface(cuff, [denim, wool], sink=cf['sink'], tilt=True)
    pb._log('cuff tilt %.2f deg' % tdeg)
    p = s['pendant']
    nk = necklace_on([denim, wool], p['center'], p['rot'], p['arm_left'], p['arm_right'], seed=5,
                     sink=p['sink'], chain_material=pb.raw_brass(0.57, brushed=0.6),
                     pendant_material=pb.raw_brass(0.22), face_material=face_brass(0.44))
    check_clearance(cuff, nk)
    return dict(wool=wool, denim=denim, stitches=stitches, cuff=cuff, nk=nk)


def check_clearance(cuff, nk, margin=3.0):
    from mathutils.kdtree import KDTree
    W = pb.world_vertices(cuff)
    low = W[W[:, 2] < W[:, 2].min() + 4.0][:, :2]
    kd = KDTree(len(low))
    for i, p in enumerate(low):
        kd.insert((p[0], p[1], 0.0), i)
    kd.balance()

    def mind(pts):
        return min(kd.find((p[0], p[1], 0.0))[2] for p in pts)
    d = mind(np.asarray(nk['chain']['joints'])[:, :2])
    dp = mind(pb.world_vertices(nk['pendant'])[:, :2][::5])
    print('[editorial] chain-to-cuff min xy %.1f mm, pendant-to-cuff %.1f mm' % (d, dp))
    if min(d, dp) < margin:
        print('[editorial] WARNING: chain or pendant within %.1f mm of the cuff; reroute' % margin)


# ---------------------------------------------------------------------------------------------
# camera, focus, render
# ---------------------------------------------------------------------------------------------
def setup_camera(v, w, h):
    c = v['cam']
    dist = pb.frame_distance(c['frame_w'], 1.0, c['focal_mm'], aspect=w / h)
    cam = pb.camera(look_at=c['look_at'], distance=dist, elevation_deg=c['elevation_deg'],
                    azimuth_deg=c['azimuth_deg'], focal_mm=c['focal_mm'], fstop=8.0, shift=c['shift'])
    bpy.context.view_layer.update()
    return cam


def focus_pieces(cam, objs, final_w, final_h, max_blur_px=2.2, fstop_range=(5.6, 32.0)):
    """Focus so every vertex of `objs` is within max_blur_px of sharp at the final size (Cycles'
    thin-lens model), using the widest aperture that allows it, so the cloth toward the frame
    edges falls off naturally."""
    fwd = (cam.matrix_world.to_3x3() @ Vector((0, 0, -1))).normalized()
    co = np.array(cam.location)
    depths = np.concatenate([(pb.world_vertices(o) - co) @ np.array(fwd) for o in objs])
    near, far = float(depths.min()), float(depths.max())
    f = cam.data.lens
    s_f = 2 * near * far / (near + far)
    sensor_w = cam.data.sensor_width * (final_w / final_h if final_w < final_h else 1.0)
    b = max_blur_px * sensor_w / final_w
    A = b * s_f * near / (f * (s_f - near))
    N = min(max(f / A, fstop_range[0]), fstop_range[1])
    cam.data.dof.focus_distance = s_f
    cam.data.dof.aperture_fstop = N * bpy.context.scene.unit_settings.scale_length
    print('[editorial] focus %.1f mm (pieces %.1f-%.1f mm deep), f/%.1f for <= %.1f px blur'
          % (s_f, near, far, N, max_blur_px))
    return s_f, N


def face_scrim(pend, cam, sc):
    """Glossy-only soft strip set relative to the pendant face's mirror direction (pblib's
    reflector cards alone left the polished face a flat yellow)."""
    W = pb.world_vertices(pend)
    top = W[W[:, 2] > W[:, 2].max() - 0.05]
    fc = Vector(top.mean(0))
    vdir = (fc - cam.location).normalized()
    m = Vector((vdir.x, vdir.y, -vdir.z))
    el = math.degrees(math.asin(m.z))
    az = math.degrees(math.atan2(m.x, -m.y))
    D = sc['distance']
    hh = 2 * D * math.tan(math.radians(sc['half_height_deg']))
    card = pb.reflector_card('ed_scrim', tuple(fc), az, el + sc['offset_deg'], D,
                             (sc['width'], hh), sc['strength'], sc['temperature'], axis='V', power=None)
    print('[editorial] pendant face mirror el %.1f az %.1f -> scrim at el %.1f' % (el, az, el + sc['offset_deg']))
    return card


def piece_objects(st):
    return [st['cuff'], st['nk']['pendant']]


def apply_override(spec):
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
    print('[editorial] override %s = %r' % (path, d[keys[-1]]))


def report_framing(cam, st, w, h):
    """Where the pieces land in the frame (fractions), to check the centre-third rule and the
    mobile middle band."""
    from bpy_extras.object_utils import world_to_camera_view
    sc = bpy.context.scene
    pts = np.vstack([pb.world_vertices(o)[::5] for o in piece_objects(st)])
    co = [world_to_camera_view(sc, cam, Vector(p)) for p in pts]
    xs = np.array([c.x for c in co])
    ys = 1.0 - np.array([c.y for c in co])
    print('[editorial] pieces span x %.3f-%.3f, y %.3f-%.3f (fractions from top-left)'
          % (xs.min(), xs.max(), ys.min(), ys.max()))
    return xs.min(), xs.max(), ys.min(), ys.max()


def run(variant, final=False, samples=None, size=None, seed=3, tag='', test=False, border=None,
        topdown=False):
    v = VARIANTS[variant]
    w, h = size or (v['final'] if final else v['draft'])
    spp = samples or (v['final_samples'] if final else v['draft_samples'])
    s = SET
    pb.setup_scene(w, h, spp, seed=seed, exposure=s['exposure'], white_balance_k=s['white_balance_k'])
    st = build_set(s)
    k = s['key']
    pb.key_light(target=k['target'], azimuth_deg=k['azimuth_deg'], elevation_deg=k['elevation_deg'],
                 distance=k['distance'], size=k['size'], intensity=k['intensity'],
                 temperature=k['temperature'], spread_deg=k['spread_deg'], fill=k['fill'],
                 card_strength=k['card_strength'], env=k['env'],
                 back_elevation_deg=v['cam']['elevation_deg'] - 10.0,
                 camera_azimuth_deg=v['cam']['azimuth_deg'])
    name = 'pb-standin-editorial-%s' % variant
    if topdown:
        cd = bpy.data.cameras.new('topdown')
        cd.type = 'ORTHO'
        cd.ortho_scale = 420.0
        ob = bpy.data.objects.new('topdown', cd)
        bpy.context.scene.collection.objects.link(ob)
        ob.location = (0, 0, 600)
        bpy.context.scene.camera = ob
        bpy.context.scene.render.resolution_x, bpy.context.scene.render.resolution_y = 700, 700
        raw = os.path.join(OUT, 'tests', 'topdown' + tag + '.png')
        pb.render(raw)
        return raw
    cam = setup_camera(v, w, h)
    if s['focus'] == 'auto':
        focus_pieces(cam, piece_objects(st), v['final'][0], v['final'][1], s['max_piece_blur_px'],
                     s['fstop_range'])
    if s['scrim']:
        face_scrim(st['nk']['pendant'], cam, s['scrim'])
    report_framing(cam, st, w, h)
    if border:
        x0, y0, x1, y1 = border
        r = bpy.context.scene.render
        r.use_border, r.use_crop_to_border = True, True
        r.border_min_x, r.border_max_x = x0, x1
        r.border_min_y, r.border_max_y = 1.0 - y1, 1.0 - y0
        raw = os.path.join(OUT, 'tests', name + '-detail' + tag + '.png')
        t = pb.render(raw)
        print('[editorial] detail crop -> %s (%.1f s)' % (raw, t))
        return raw
    raw = os.path.join(OUT, 'raw', name + ('-final' if final else '-draft') + tag + '.png')
    t = pb.render(raw)
    if final:
        dst = os.path.join(os.path.join(OUT, 'tests') if test else OUT, name + tag + '.jpg')
        pb.post_process(raw, dst, size=v['final'], quality=90, **v['post'])
    else:
        dst = os.path.join(OUT, 'tests' if test else 'drafts', name + '-draft' + tag + '.jpg')
        pb.post_process(raw, dst, size=(w, h), quality=90, **v['post'])
    print('[editorial] %s -> %s  (%.1f s)' % (variant, dst, t))
    return dst


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('variants', nargs='*', default=['desktop'])
    ap.add_argument('--final', action='store_true')
    ap.add_argument('--samples', type=int)
    ap.add_argument('--size')
    ap.add_argument('--seed', type=int, default=3)
    ap.add_argument('--tag', default='')
    ap.add_argument('--set', action='append', default=[], help='override, e.g. key.elevation_deg=22')
    ap.add_argument('--test', action='store_true', help='write the draft to out/editorial/tests/')
    ap.add_argument('--border', help='detail check: x0,y0,x1,y1 fractions from the top-left')
    ap.add_argument('--topdown', action='store_true', help='orthographic layout check')
    a = ap.parse_args()
    for spec in a.set:
        apply_override(spec)
    vs = list(VARIANTS) if 'all' in a.variants else a.variants
    size = tuple(map(int, a.size.split('x'))) if a.size else None
    for vn in vs:
        run(vn, final=a.final, samples=a.samples, size=size, seed=a.seed, tag=a.tag, test=a.test,
            border=tuple(map(float, a.border.split(','))) if a.border else None, topdown=a.topdown)
