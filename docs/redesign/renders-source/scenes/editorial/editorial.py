"""Parkdale Brass homepage "Considered forms" banner stand-ins (scene group "editorial"), v2.

LABELLED STAND-INS FOR THE UNPUBLISHED PREVIEW ONLY.  Real photography replaces them.

The brief (E4) asks for on-body workwear styling.  No people can be rendered, so this is a styled
FLAT-LAY that carries the same feeling: The Junction open cuff (brushed) and The Bellwoods pendant
on its cable chain, lying on the cuffed hem end of a flattened leg of dark raw denim (two layers, a
35 mm turn-up showing the lighter reverse, a chain-stitched hem band with roping, a flat-felled
inseam with twin stitching) that lies across heathered charcoal wool flannel with soft folds.
High 3/4 view, one warm key low from camera-left with long soft shadows, a dim bounce fill from the
right, a feathered flag cutting the key off the left foreground.

v2 answers the art-director review of the v1 drafts (see dev2/editorial_v1.py for v1):
  denim rebuilt as a jean leg, greyer raw-indigo material with slubs and ecru flecks, quieter
  yarn-level contrast, matte; diagonal irregular roping; varied tobacco stitches; heathered wool
  flannel without visible twill; brushed (anisotropic, rotated) cuff; micro-scratched domed pendant
  face lit by a small scrim; chain re-laid (kinks, twists, clasp in frame); cloth dimples under
  the pieces; fill + flag; and a scene tone curve (tonemap.py) that keeps Khronos for the brass
  but has a softer toe (no crushed, navy-saturated darks) and a warmer shoulder.

Usage (from anywhere):
  R=/tmp/claude-0/-home-user-parkdalebrass-revamp/e54d4393-a275-5163-bee1-b666adb65d3b/scratchpad/render
  $R/.venv/bin/python $R/scenes/editorial/editorial.py desktop          # draft
  $R/.venv/bin/python $R/scenes/editorial/editorial.py desktop mobile   # both drafts
  $R/.venv/bin/python $R/scenes/editorial/editorial.py desktop --final  # full size -> out/editorial/final/
Options
  --final  --samples N  --size WxH  --seed N  --tag _x  --test (write drafts to tests/)
  --set path=value      override a setting, e.g. --set key.elevation_deg=22 --set desktop.cam.frame_w=330
  --border x0,y0,x1,y1  render only that region at the chosen size (fractions from the top-left)
  --topdown             orthographic layout check of the whole set
Outputs
  drafts: out/editorial/drafts/pb-standin-editorial-<variant>-draft.png (+ .jpg)
  finals: out/editorial/final/pb-standin-editorial-<variant>.jpg (+ .png master)
  16-bit linear-ish renders and tone-mapped raws: out/editorial/raw/

Render budget (measured, 2 threads, nothing else rendering): desktop final 3360x1440 @ 40 spp
475 s; mobile final 1600x2000 @ 48 spp 376 s; drafts ~30-60 s; set build ~16 s.  Finals are
clean after OIDN at these counts (checked at 100 %).  QC: qc.py desktop|mobile, crops2.py,
metrics.py; manifest: manifest.py.

Rules kept: no text, logos, people, hands, packaging, tools, tags or engraving.  The denim has no
rivets, patches, labels or coloured selvedge ID.  Pieces are plain (D-44).
"""
import sys, os, math, argparse, ast, json, time

R = '/tmp/claude-0/-home-user-parkdalebrass-revamp/e54d4393-a275-5163-bee1-b666adb65d3b/scratchpad/render'
HERE = os.path.join(R, 'scenes', 'editorial')
sys.path.insert(0, R)
sys.path.insert(0, HERE)
import numpy as np
import bpy
from mathutils import Vector, Matrix
from mathutils.kdtree import KDTree
import pblib as pb
import tonemap as tm

OUT = os.path.join(R, 'out', 'editorial')

# ---------------------------------------------------------------------------------------------
# variants: size, samples, camera, piece layout, post.  frame_w = frame width (mm) at look-at.
# Piece layout and chain are per variant (each frame is styled for its own camera).
# chain arms: world (dx, dy) offsets from the bail centre, after two automatic threading points
# along the bail hole axis.  kinks are built into the points; twists = (link_from, link_to, deg).
# ---------------------------------------------------------------------------------------------
VARIANTS = {
    'desktop': dict(
        final=(3360, 1440), draft=(800, 343), final_samples=40, draft_samples=40,
        cam=dict(look_at=(6.0, 2.0, 3.0), frame_w=336.0, elevation_deg=63.0, azimuth_deg=0.0,
                 focal_mm=100.0),
        cuff=dict(loc=(-17.0, 8.0), rz=-38.0),
        pendant=dict(center=(37.0, -8.0), rot=64.0),
        arm_a=[(4.0, 12.0), (8.5, 24.0), (9.0, 33.0), (7.8, 37.0), (9.5, 41.0), (15.0, 52.0),
               (22.0, 63.0), (27.0, 77.0), (27.0, 92.0), (22.0, 106.0), (19.0, 120.0), (22.0, 136.0),
               (28.0, 150.0)],
        arm_b=[(-4.6, -9.1), (-9.6, -17.1), (-16.6, -24.1), (-24.6, -28.1), (-32.6, -29.6),
               (-35.6, -32.1), (-39.6, -31.1), (-46.6, -28.6), (-53.6, -26.6), (-58.6, -24.6),
               (-61.6, -22.1)],
        twists=[(58, 84, 42.0), (138, 156, -38.0)],
        post=dict(vignette=0.16, grain=0.005, focus=(0.5, 0.5))),
    'mobile': dict(
        final=(1600, 2000), draft=(512, 640), final_samples=48, draft_samples=40,
        cam=dict(look_at=(1.0, 6.0, 3.0), frame_w=150.0, elevation_deg=63.0, azimuth_deg=0.0,
                 focal_mm=100.0),
        cuff=dict(loc=(-17.0, 8.0), rz=-38.0),
        pendant=dict(center=(37.0, -8.0), rot=64.0),
        arm_a=[(4.0, 12.0), (7.0, 22.0), (6.0, 31.0), (3.5, 35.0), (5.0, 39.5), (11.0, 49.0),
               (19.0, 58.0), (25.0, 70.0), (26.0, 84.0), (21.0, 97.0), (14.0, 109.0), (12.0, 124.0),
               (16.0, 140.0)],
        arm_b=[(-4.6, -9.1), (-9.0, -17.5), (-15.0, -24.6), (-23.0, -29.0), (-30.5, -30.4),
               (-34.0, -33.4), (-38.0, -32.6), (-44.0, -30.0), (-50.0, -27.4), (-54.5, -23.6),
               (-57.0, -19.4)],
        twists=[(52, 76, -40.0), (134, 152, 44.0)],
        post=dict(vignette=0.12, grain=0.005, focus=(0.5, 0.5))),
}

# ---------------------------------------------------------------------------------------------
# the set (world mm; camera looks +Y from -Y; +X is frame right; z up, wool top at z ~ 0)
# ---------------------------------------------------------------------------------------------
SET = dict(
    exposure=-1.15, white_balance_k=5400.0,
    # scene tone curve (tonemap.pb_soft): Khronos above the toe; softer toe; warmer shoulder
    tone=dict(toe_t=0.04, toe_s=0.055, desat=0.12),
    wool=dict(seed=3, tone=0.88, tint=(0.92, 0.96, 1.05), sheen=0.03,
              fine_box=(-280.0, -230.0, 280.0, 260.0), fine=1.0, coarse=4.0, half=900.0,
              wrinkle=1.1, wrinkle_seed=7, flat_center=(10.0, 10.0), flat_radius=150.0, flat_ramp=80.0,
              # broad soft folds: (x0, y0, x1, y1, height, half-width left, half-width right)
              folds=[(-260.0, 30.0, -40.0, -120.0, 9.0, 11.0, 17.0),
                     (-45.0, -64.0, 5.0, -132.0, 6.0, 9.0, 14.0),
                     (175.0, 150.0, 235.0, -120.0, 6.0, 15.0, 11.0)]),
    denim=dict(origin=(125.0, -4.5), angle_deg=160.0, width=186.0, taper=0.03, length=560.0,
               grid=0.35, fine_u=430.0,
               turnup=35.0, turnup_wander=1.4, hem_band=11.0, hem_wander=0.7,
               h_leg=1.9, h_turnup=3.7, h_hem=5.8, h_var=0.07,
               corner_r=(5.5, 9.0), side_wobble=0.8, end_wobble=0.9,
               wrinkle=0.6, puff=0.5, geo_seed=5,
               # flat-felled inseam along the +v (near, bottom) edge
               seam_in=1.3, seam_out=10.8, seam_h=0.55, seam_rows=(3.2, 9.2),
               # soft creases (u0, v0, u1, v1, height, half-width a, half-width b), leg frame
               creases=[(36.5, -62.0, 150.0, -96.0, 1.5, 3.5, 5.0),
                        (36.5, 28.0, 120.0, 52.0, 1.2, 4.5, 3.0),
                        (36.5, 70.0, 95.0, 84.0, 1.0, 3.0, 4.0),
                        (175.0, -88.0, 330.0, -42.0, 1.4, 5.0, 4.0),
                        (114.0, -64.0, 196.0, 3.0, 1.3, 4.0, 5.5)],
               roping_amp=(0.25, 0.55), roping_lam=(6.0, 12.0), roping_tilt_deg=25.0,
               flat_keep=0.15, dimple_cuff=0.8, dimple_pend=0.3, dimple_r=3.0, dimple_rim=0.15,
               warp=(0.0103, 0.0133, 0.0272), weft=(0.024, 0.0257, 0.034), ecru=(0.20, 0.185, 0.16),
               rev_weft=(0.045, 0.046, 0.050), tone=1.0, mat_seed=4, sheen=0.02,
               thread=(0.13, 0.075, 0.036),
               stitch_len=2.9, stitch_gap=0.6, thread_w=0.6, thread_h=0.38),
    cuff=dict(sink=0.05, variation=0.6, rough=0.335, aniso=0.77),
    pendant=dict(sink=0.04, thickness=2.0, edge_t=1.4),
    # glossy-only small soft box for the polished pendant face (relative to its mirror direction)
    scrim=dict(offset_deg=-4.0, offset_az=-14.0, half_height_deg=5.0, width=110.0, distance=170.0,
               strength=3.5, temperature=4600.0),
    focus='auto', max_piece_blur_px=2.2, fstop_range=(11.0, 32.0),
    key=dict(azimuth_deg=-76.0, elevation_deg=19.0, distance=900.0, size=(300.0, 420.0),
             intensity=1.35, temperature=4900.0, spread_deg=60.0, card_strength=0.9, env=1.6),
    # dim bounce fill opposite the key (about -2.8 stops), glossy-visible so concave metal faces
    # pick up warm brass instead of mirroring black
    fill=dict(azimuth_deg=96.0, elevation_deg=24.0, distance=700.0, size=(900.0, 500.0),
              ratio=0.7, temperature=5000.0),
    # feathered flag (shadow-only card) between the key and the left foreground
    flag=dict(enabled=True, x_edge=-255.0, height=60.0, transmit=0.45, depth=500.0, width=900.0),
)


# ---------------------------------------------------------------------------------------------
# small helpers
# ---------------------------------------------------------------------------------------------
def smoothstep(e0, e1, x):
    t = np.clip((x - e0) / (e1 - e0), 0.0, 1.0)
    return t * t * (3 - 2 * t)


def graded_positions(total, spacing_fn):
    pos = [0.0]
    x = 0.0
    while x < total:
        x += float(spacing_fn(x))
        pos.append(x)
    pos = np.array(pos)
    return pos * (total / pos[-1])


class Noise1D:
    """Smooth 1D noise: a sum of sines with fixed random wavelengths and phases (amp ~ peak)."""

    def __init__(self, rng, amp, lam=(30.0, 90.0), n=3):
        self.l = rng.uniform(lam[0], lam[1], n)
        self.p = rng.uniform(0, 2 * np.pi, n)
        self.w = rng.uniform(0.6, 1.0, n)
        self.amp = amp / self.w.sum() * 1.6

    def __call__(self, x):
        x = np.asarray(x, float)
        out = np.zeros_like(x)
        for l, p, w in zip(self.l, self.p, self.w):
            out = out + w * np.sin(x * 2 * np.pi / l + p)
        return out * self.amp


def surface_height(xy, objs, z_from=200.0, normals=False):
    bpy.context.view_layer.update()
    xy = np.asarray(xy, float)
    out = np.full(len(xy), -1e9)
    nout = np.tile(np.array([0.0, 0.0, 1.0]), (len(xy), 1))
    for o in objs:
        Mi = o.matrix_world.inverted()
        M3 = o.matrix_world.to_3x3()
        d = (Mi.to_3x3() @ Vector((0, 0, -1))).normalized()
        for k, (x, y) in enumerate(xy):
            hit, loc, nrm, idx = o.ray_cast(Mi @ Vector((x, y, z_from)), d)
            if hit:
                z = (o.matrix_world @ loc).z
                if z > out[k]:
                    out[k] = z
                    nn = (M3 @ nrm).normalized()
                    nout[k] = (nn.x, nn.y, nn.z)
    out[out < -1e8] = 0.0
    return (out, nout) if normals else out


def rest_on_surface(obj, surfs, sink=0.0, tilt=True, band=0.6, max_pts=1500):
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
    return tdeg


# ---------------------------------------------------------------------------------------------
# wool flannel ground
# ---------------------------------------------------------------------------------------------
def wool_height(X, Y, s=None):
    w = (s or SET)['wool']
    rng = np.random.default_rng(w['wrinkle_seed'])
    X = np.asarray(X, float)
    Y = np.asarray(Y, float)
    H = np.zeros_like(X)
    for k in range(6):
        ang = rng.uniform(0, np.pi)
        lam = rng.uniform(60, 170)
        ph = rng.uniform(0, 2 * np.pi)
        H = H + np.sin((np.cos(ang) * X + np.sin(ang) * Y) * 2 * np.pi / lam + ph) / 6 ** 0.5
    cx, cy = w['flat_center']
    t = smoothstep(w['flat_radius'], w['flat_radius'] + w['flat_ramp'], np.hypot(X - cx, Y - cy))
    H = H * w['wrinkle'] * (0.25 + 0.75 * t)
    for (x0, y0, x1, y1, hh, hwa, hwb) in w['folds']:
        dx, dy = x1 - x0, y1 - y0
        L = math.hypot(dx, dy)
        nx, ny = -dy / L, dx / L
        dist = (X - x0) * nx + (Y - y0) * ny
        along = ((X - x0) * dx + (Y - y0) * dy) / L
        fade = smoothstep(-60, 20, along) * (1 - smoothstep(L - 20, L + 60, along))
        hw = np.where(dist > 0, hwa, hwb)
        # a buckled fold: rounded crown, steeper flanks, with a slow wander of height
        prof = np.exp(-(dist / hw) ** 2) ** 1.0
        wob = 1.0 + 0.18 * np.sin(along * 2 * np.pi / 90.0 + x0)
        H = H + hh * prof * fade * wob
    return H


def tensor_axis(lo, hi, flo, fhi, fine, coarse):
    a = list(np.arange(lo, flo, coarse))
    a += list(np.arange(flo, fhi, fine))
    a += list(np.arange(fhi, hi + coarse * 0.5, coarse))
    return np.array(a)


def build_wool(s):
    w = s['wool']
    x0, y0, x1, y1 = w['fine_box']
    h = w['half']
    xs = tensor_axis(-h, h, x0, x1, w['fine'], w['coarse'])
    ys = tensor_axis(-h + 150, h + 150, y0, y1, w['fine'], w['coarse'])
    X, Y = np.meshgrid(xs, ys, indexing='ij')
    Z = wool_height(X, Y, s)
    V = np.stack([X.ravel(), Y.ravel(), Z.ravel()], 1)
    nx, ny = len(xs), len(ys)
    idx = np.arange(nx * ny).reshape(nx, ny)
    F = np.stack([idx[:-1, :-1].ravel(), idx[1:, :-1].ravel(), idx[1:, 1:].ravel(),
                  idx[:-1, 1:].ravel()], 1)
    mat = wool_mat(seed=w['seed'], tone=w['tone'], tint=w['tint'], sheen=w['sheen'])
    ob = pb._mesh_from_arrays('ed_wool', V, F, None, V[:, :2].copy(), materials=[mat])
    pb._log('wool: %d x %d grid' % (nx, ny))
    return ob


def wool_mat(seed=0.0, tone=1.0, tint=(1.0, 1.0, 1.0), sheen=0.35):
    """Heathered charcoal wool flannel: two-tone fibre speckle at 0.2-0.5 mm (+45 / -32 %), a 0.6-1.2 mm heather
    mottle (+/-27 %), short
    light and dark fibres in random directions, slow mottling, and a fuzzy nap that hides the
    weave (no twill).  Matte, with a faint fuzz sheen at grazing angles."""
    mat, nt, bsdf, nb = pb._new_mat('ed_wool')
    P = pb._coords(nb, 'Object')
    s = float(seed)
    c = 0.021 * tone
    base = (c * tint[0], c * tint[1], c * tint[2])
    # fibre speckle (two tones), ~0.2-0.5 mm blobs
    sp1 = nb.noise(nb.vm('ADD', P, (s * 3.1, 1.7, 0.0)), scale=3.2, detail=1.0, rough=0.5)
    sp2 = nb.noise(nb.vm('ADD', P, (2.3, s * 4.3, 5.0)), scale=2.4, detail=1.0, rough=0.5)
    light = nb.ss(sp1, 0.56, 0.66)
    dark = nb.ss(sp2, 0.56, 0.66)
    # short fibres (0.15 x ~1.2 mm) in two directions
    f1 = nb.noise(nb.mapping(P, loc=(s, 0, 0), rot_deg=(0, 0, 33), scale=(0.9, 6.0, 6.0)), scale=1.0, detail=1.0)
    f2 = nb.noise(nb.mapping(P, loc=(0, s, 2), rot_deg=(0, 0, -61), scale=(0.9, 6.0, 6.0)), scale=1.0, detail=1.0)
    fib = nb.mx(nb.ss(f1, 0.64, 0.70), nb.ss(f2, 0.65, 0.71))
    mott = nb.noise(nb.vm('ADD', P, (s * 7.0, 0, 0)), scale=0.05, detail=3, rough=0.55)
    mott2 = nb.noise(nb.vm('ADD', P, (0, s * 9.0, 0)), scale=0.012, detail=2)
    # mid-scale heather mottle (0.6-1.2 mm): what reads as 'heathered' at web size
    hm = nb.noise(nb.vm('ADD', P, (s * 1.3, 4.1, 0.0)), scale=1.1, detail=2.0, rough=0.55)
    f = nb.madd(nb.sub(mott, 0.5), 0.12, 1.0)
    f = nb.mul(f, nb.madd(nb.sub(mott2, 0.5), 0.14, 1.0))
    f = nb.mul(f, nb.madd(nb.sub(hm, 0.5), 0.55, 1.0))
    f = nb.mul(f, nb.madd(light, 0.45, 1.0))
    f = nb.mul(f, nb.madd(dark, -0.32, 1.0))
    f = nb.mul(f, nb.madd(fib, 0.55, 1.0))
    f = nb.mul(f, 0.93)
    nb.set(bsdf, 'Base Color', nb.mulc(base, f))
    nb.set(bsdf, 'Roughness', 1.0)
    nb.set(bsdf, 'Specular IOR Level', 0.0)
    nb.set(bsdf, 'Sheen Weight', sheen)
    nb.set(bsdf, 'Sheen Roughness', 0.65)
    # nap: multi-octave fuzz + fibres, no weave
    fuzz = nb.noise(nb.vm('MULTIPLY', P, (2.6, 2.6, 2.6)), scale=1.0, detail=4, rough=0.65)
    hgt = nb.madd(fuzz, 0.8, nb.madd(fib, 0.5, nb.madd(hm, 0.6, nb.mul(light, 0.25))))
    nb.set(bsdf, 'Normal', nb.bump(hgt, strength=1.0, distance=0.07))
    return mat


# ---------------------------------------------------------------------------------------------
# raw denim
# ---------------------------------------------------------------------------------------------
def denim_mat(name, d, reverse=False):
    """Raw indigo 3/1 twill, UV-driven (U along the leg, mm).  Greyer warp (raw indigo under a
    warm key is blue-black, not navy), per-yarn contrast kept low so the ~0.85 mm twill wale
    carries the weave, warp slub streaks 3-10 mm long (+/-8 %), sparse ecru weft flecks, matte
    (no specular; a weak, rough sheen).  reverse=True: the weft-faced back of the cloth (lighter
    grey-blue), twill mirrored, as seen on the turn-up."""
    mat, nt, bsdf, nb = pb._new_mat(name)
    u, v, _ = nb.sep(pb._uv(nb))
    if reverse:
        v = nb.mul(v, -1.0)
    P = nb.vec(v, u, 0.0)                 # pblib weave: warp along Y -> along the leg
    tone_ = d['tone']
    seed = float(d['mat_seed']) + (7.0 if reverse else 0.0)
    wv = pb._weave(nb, P, 0.30, 0.34, 'twill31', 0.95, 0.35, 5.0, 0.09, seed, 20.0)
    warp = tuple(c * tone_ for c in d['warp'])
    weft = tuple(c * tone_ for c in (d['rev_weft'] if reverse else d['weft']))
    if reverse:
        base = nb.mixc(wv['mask'], warp, weft)      # weft-faced: the weft shows where the face shows warp
    else:
        base = nb.mixc(wv['mask'], weft, warp)
    x, y, _ = nb.sep(P)
    # per-yarn tone (kept low) and crevice shading (kept low)
    tone = nb.madd(nb.sub(wv['tone'], 0.5), 0.35, 1.0)
    cre = nb.madd(wv['h'], 0.22, 0.78)
    fz = nb.madd(nb.sub(wv['fuzz'], 0.5), 0.3, 1.0)
    # warp slub streaks: along the warp (y), a few threads wide, 3-10 mm long, +/-8 %
    sl = nb.noise(nb.vec(nb.div(x, 0.75), nb.div(y, 7.0), seed + 3.0), scale=1.0, detail=2.0, rough=0.5)
    slub = nb.madd(nb.sub(sl, 0.5), 0.45, 1.0)
    sl2 = nb.noise(nb.vec(nb.div(x, 0.32), nb.div(y, 4.0), seed + 9.0), scale=1.0, detail=1.0)
    slub = nb.mul(slub, nb.madd(nb.ss(sl2, 0.64, 0.74), -0.16, 1.0))
    sl3 = nb.noise(nb.vec(nb.div(x, 2.2), nb.div(y, 14.0), seed + 15.0), scale=1.0, detail=2.0)
    slub = nb.mul(slub, nb.madd(nb.sub(sl3, 0.5), 0.18, 1.0))
    # slow dye blotch
    bl = nb.noise(nb.vm('ADD', P, (seed * 13.0, 0, 0)), scale=0.025, detail=3, rough=0.6)
    blf = nb.madd(nb.sub(bl, 0.5), 0.22, 1.0)
    f = nb.mul(nb.mul(nb.mul(nb.mul(tone, cre), fz), slub), blf)
    col = nb.mulc(base, f)
    # sparse ecru weft flecks (neps / thick weft floats) only where the weft is on top
    ne = nb.noise(nb.vec(nb.div(x, 0.9), nb.div(y, 1.4), seed + 21.0), scale=1.0, detail=1.0)
    fl = nb.ss(ne, 0.775 if not reverse else 0.765, 0.795 if not reverse else 0.79)
    wmask = wv['mask'] if reverse else nb.sub(1.0, wv['mask'])
    col = nb.mixc(nb.mul(nb.mul(fl, wmask), 0.45), col, tuple(c * tone_ for c in d['ecru']))
    nb.set(bsdf, 'Base Color', col)
    nb.set(bsdf, 'Roughness', 0.82)
    nb.set(bsdf, 'Specular IOR Level', 0.0)
    nb.set(bsdf, 'Sheen Weight', d['sheen'])
    nb.set(bsdf, 'Sheen Roughness', 0.8)
    height = nb.madd(nb.sub(wv['fuzz'], 0.5), 0.25, wv['h'])
    nb.set(bsdf, 'Normal', nb.bump(height, strength=1.0, distance=0.05))
    return mat


def thread_mat(color):
    """Cotton stitching thread: tobacco / copper, matte, twisted-ply relief."""
    mat, nt, bsdf, nb = pb._new_mat('ed_thread')
    u, v, _ = nb.sep(pb._uv(nb))
    ply = nb.m('SINE', nb.mul(nb.add(nb.div(u, 0.42), nb.mul(v, 2.0)), 2 * math.pi))
    n = nb.noise(nb.vec(nb.mul(u, 3.0), nb.mul(v, 3.0), 0.0), scale=1.0, detail=2)
    f = nb.madd(ply, 0.08, nb.madd(nb.sub(n, 0.5), 0.3, 1.0))
    nb.set(bsdf, 'Base Color', nb.mulc(color, f))
    nb.set(bsdf, 'Roughness', 0.85)
    nb.set(bsdf, 'Specular IOR Level', 0.15)
    nb.set(bsdf, 'Sheen Weight', 0.25)
    nb.set(bsdf, 'Sheen Roughness', 0.5)
    nb.set(bsdf, 'Normal', nb.bump(nb.madd(ply, 0.5, 0.5), strength=0.6, distance=0.04))
    return mat


class Leg:
    """Geometry of the flattened jean leg in its own frame: u along the leg from the bottom fold
    (u = 0, at the hem end) toward the waist, v across (+v = the near / bottom edge in frame).
    All outline wander, stack thickness and seam positions are smooth fixed-random functions."""

    def __init__(self, d):
        self.d = d
        rng = np.random.default_rng(d['geo_seed'])
        th = math.radians(d['angle_deg'])
        self.ax = np.array([math.cos(th), math.sin(th)])
        self.bx = np.array([-math.sin(th), math.cos(th)])
        self.O = np.array(d['origin'], float)
        self.side_p = Noise1D(rng, d['side_wobble'], (40, 140))
        self.side_m = Noise1D(rng, d['side_wobble'], (40, 140))
        self.end = Noise1D(rng, d['end_wobble'], (30, 110))
        self.tu = Noise1D(rng, d['turnup_wander'], (25, 80))
        self.hb = Noise1D(rng, d['hem_wander'], (20, 60))
        self.hvar = Noise1D(rng, d['h_var'], (15, 45), n=4)
        self.hvar2 = Noise1D(rng, d['h_var'], (25, 70), n=3)
        self.rope_amp = Noise1D(rng, 1.0, (18, 45))
        self.rope_lam = Noise1D(rng, 1.0, (14, 40))
        self.rope_ph = rng.uniform(0, 1)

    def half_w(self, u, sign):
        d = self.d
        return d['width'] / 2 + d['taper'] * np.maximum(u, 0) + (self.side_p(u) if sign > 0 else self.side_m(u))

    def world(self, u, v):
        u = np.asarray(u, float)
        v = np.asarray(v, float)
        return self.O + u[..., None] * self.ax + v[..., None] * self.bx

    def to_leg(self, xy):
        p = np.asarray(xy, float) - self.O
        return p @ self.ax, p @ self.bx

    def turnup_u(self, v):
        return self.d['turnup'] + self.tu(v)

    def hem_inner_u(self, v):
        return self.turnup_u(v) - (self.d['hem_band'] + self.hb(v))

    def roping_phase(self, v):
        """cumulative phase (cycles) along v with a wavelength wandering 6-12 mm."""
        lo, hi = self.d['roping_lam']
        vv = np.linspace(-200, 200, 4001)
        lam = lo + (hi - lo) * (0.5 + 0.5 * np.clip(self.rope_lam(vv) / 1.2, -1, 1))
        ph = np.concatenate([[0], np.cumsum(np.diff(vv) / lam[1:])])
        return np.interp(v, vv, ph) + self.rope_ph


def build_denim(s, footprints):
    """Height-field shell of the cuffed hem end of a flattened raw-denim jean leg, lying over the
    wool.  footprints: list of (xy array, depth mm) - cloth dimples under the pieces.
    Returns (object, Leg)."""
    d = s['denim']
    leg = Leg(d)
    rng = np.random.default_rng(d['geo_seed'] + 1)
    W0, L = d['width'], d['length']
    Tu0 = d['turnup']

    def sp_t(t):
        if t < 3.0:
            return 0.03 + 0.03 * t
        if t < Tu0 + 8.0:
            return 0.12
        if t < d['fine_u']:
            return d['grid']
        return min(1.5, d['grid'] + (t - d['fine_u']) * 0.03)
    T = graded_positions(L, sp_t)
    Wmax = W0 + 2 * d['taper'] * L + 4 * d['side_wobble']

    def sp_e(x):
        e = min(x, 1.0 - x)
        e_mm = e * W0
        if e_mm < 3.0:
            return (0.025 + 0.04 * e_mm) / W0
        if e_mm < 13.0:
            return 0.15 / W0
        return d['grid'] / W0
    S01 = graded_positions(1.0, sp_e)
    S = 2 * S01 - 1.0
    TT, SS = np.meshgrid(T, S, indexing='ij')

    # outline: half widths per side, bottom fold wander
    hw = np.where(SS >= 0, leg.half_w(TT, +1), leg.half_w(TT, -1))
    V_ = SS * hw
    U_ = TT + leg.end(V_)
    d_side = (1 - np.abs(SS)) * hw
    d_end = TT
    rc = np.where(SS >= 0, d['corner_r'][0], d['corner_r'][1])
    qx, qy = rc - d_side, rc - d_end
    corner = (qx > 0) & (qy > 0)
    dist = np.where(corner, rc - np.hypot(np.maximum(qx, 0), np.maximum(qy, 0)), np.minimum(d_side, d_end))

    # stack thickness: leg / turn-up / hem band; inseam band; slow thickness variation
    Tu = leg.turnup_u(V_)
    Hi = leg.hem_inner_u(V_)
    var = 1.0 + leg.hvar(U_) + leg.hvar2(V_)
    h_leg = d['h_leg'] * var
    h_tu = d['h_turnup'] * var
    h_hem = d['h_hem'] * (1.0 + leg.hvar(V_ * 1.7 + 11.0))
    x_top = Tu - U_                     # distance inside the hem band from its top (turned) edge
    r_f = (h_hem - h_leg) / 2.0
    q = np.clip(x_top / np.maximum(r_f, 1e-3), 0, 1)
    fold_prof = np.where(x_top > 0, 0.5 + 0.5 * np.sqrt(np.clip(1 - (1 - q) ** 2, 0, 1)), 0.0)
    H = h_leg + (h_hem - h_leg) * fold_prof
    # hem allowance inner edge: small rounded step down from the hem band to the turn-up body
    x_in = U_ - Hi
    in_band = smoothstep(-0.25, 0.45, x_in)
    H = np.where(U_ < Tu, h_tu + (H - h_tu) * in_band, H)
    # flat-felled inseam on the +v edge: raised band with soft shoulders, slight groove at the felled edge
    e_v = np.where(SS >= 0, d_side, 1e3)
    band = smoothstep(d['seam_in'] - 0.3, d['seam_in'] + 0.7, e_v) * (1 - smoothstep(d['seam_out'] - 0.8, d['seam_out'] + 0.4, e_v))
    groove = np.exp(-((e_v - (d['seam_out'] - 0.5)) / 0.35) ** 2) * 0.18
    H = H + d['seam_h'] * band - groove
    # edge profile: rounded folds (radius = half the local stack)
    r = H / 2.0
    qq = dist / r
    prof = np.where(qq >= 1.0, 1.0, 0.5 + 0.5 * np.sqrt(np.clip(1 - (1 - np.clip(qq, 0, 1)) ** 2, 0, 1)))
    inside = dist > 1e-6

    # cloth undulation: directional (mostly along / across the leg), plus the top layer's puff
    wr = np.zeros_like(TT)
    for k in range(6):
        a_ = rng.choice([rng.uniform(-0.35, 0.35), rng.uniform(1.2, 1.9), rng.uniform(0, np.pi)])
        l_ = rng.uniform(28, 110)
        wr += np.sin((math.cos(a_) * U_ + math.sin(a_) * V_) * 2 * np.pi / l_ + rng.uniform(0, 6.3)) / 6 ** 0.5
    wr *= d['wrinkle']
    wr += d['puff'] * (1 - SS ** 2) * smoothstep(Tu0 + 4.0, Tu0 + 40.0, TT)
    # creases running from the hem (asymmetric ridges, tapering along their length)
    for (u0, v0, u1, v1, hh, hwa, hwb) in d['creases']:
        du, dv = u1 - u0, v1 - v0
        Lc = math.hypot(du, dv)
        nu, nv = -dv / Lc, du / Lc
        dd = (U_ - u0) * nu + (V_ - v0) * nv
        al = ((U_ - u0) * du + (V_ - v0) * dv) / Lc
        fade = smoothstep(-6, 6, al) * (1 - smoothstep(Lc * 0.55, Lc + 15, al))
        hw_ = np.where(dd > 0, hwa, hwb)
        wr += hh * np.exp(-(dd / hw_) ** 2) * fade * (1.0 - 0.35 * np.clip(al / Lc, 0, 1))
    # chain-stitched hem roping: diagonal irregular ridges across the hem band
    tilt = math.tan(math.radians(d['roping_tilt_deg']))
    ph = leg.roping_phase(V_ - (U_ - Tu) * tilt)
    a_lo, a_hi = d['roping_amp']
    amp = a_lo + (a_hi - a_lo) * (0.5 + 0.5 * np.clip(leg.rope_amp(V_), -1, 1))
    hem_w = smoothstep(Hi + 0.6, Hi + 2.0, U_) * (1 - smoothstep(Tu - 2.2, Tu - 0.6, U_))
    rop = 0.5 * amp * (np.sin(2 * np.pi * ph) + 0.3 * np.sin(4 * np.pi * ph + 1.0)) * hem_w
    # also a faint twist ripple carried into the turn-up body just below the hem band
    rop += 0.35 * amp * np.sin(2 * np.pi * ph) * smoothstep(Hi - 9.0, Hi - 1.0, U_) * (1 - smoothstep(Hi - 0.6, Hi, U_))

    XY = leg.world(U_, V_)
    X, Y = XY[..., 0], XY[..., 1]
    # damp undulation and creases under the pieces; dimples where the pieces press the cloth
    damp = np.ones_like(X)
    dim = np.zeros_like(X)
    for (pts, depth) in footprints:
        kd = KDTree(len(pts))
        for i, p in enumerate(pts):
            kd.insert((p[0], p[1], 0.0), i)
        kd.balance()
        c = pts.mean(0)
        rad = np.max(np.linalg.norm(pts - c, axis=1)) + 6.0
        near = np.hypot(X - c[0], Y - c[1]) < rad + 40.0
        ii = np.nonzero(near)
        dd = np.array([kd.find((x, y, 0.0))[2] for x, y in zip(X[ii], Y[ii])])
        dm = np.zeros_like(X)
        dm[ii] = dd
        dm[~near] = 1e3
        rim = d['dimple_rim'] * (depth / 0.8) * np.exp(-((dm - d['dimple_r'] * 1.1) / 1.3) ** 2)
        dim = np.maximum(dim, depth * (1 - smoothstep(0.0, d['dimple_r'], dm)) - rim)
        damp = np.minimum(damp, d['flat_keep'] + (1 - d['flat_keep']) * smoothstep(4.0, 26.0, dm))
    wr = wr * damp * smoothstep(0.0, 6.0, dist)
    base = wool_height(X, Y, s)
    Z = np.where(inside, base + H * prof + wr + rop * smoothstep(1.0, 3.0, dist) - dim, base - 0.4)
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
    # material: reverse side on the turn-up body (and the bottom fold), face side elsewhere
    rev_v = (U_ < Hi).astype(float).ravel()
    mi = (rev_v[F].mean(1) > 0.5).astype(np.int32)
    mats = [denim_mat('ed_denim_face', d), denim_mat('ed_denim_reverse', d, reverse=True)]
    ob = pb._mesh_from_arrays('ed_denim', Vt, F, None, UV, mat_idx=mi, materials=mats)
    pb._log('denim: %d x %d grid, %d verts' % (nt_, ns_, len(Vt)))
    return ob, leg


def stitch_rows(rows, denim, d, name='ed_stitches', seed=11):
    """Thread dashes following the cloth: rows = list of world-xy polylines.  Stitch length
    +/-10 %, lateral wander +/-0.3 mm, some stitches sunk into the cloth."""
    rng = np.random.default_rng(seed)
    tw, thh = d['thread_w'] / 2, d['thread_h'] / 2
    Vs, Fs, UVs = [], [], []
    off = 0
    nw, m = 8, 18
    for row in rows:
        row = np.asarray(row, float)
        seg = np.linalg.norm(np.diff(row, axis=0), axis=1)
        s_ = np.concatenate([[0], np.cumsum(seg)])
        total = s_[-1]
        pos = rng.uniform(0.2, 1.0)
        lat_walk = 0.0
        while pos + d['stitch_len'] < total - 0.5:
            Ls = d['stitch_len'] * rng.uniform(0.9, 1.1)
            a, b = pos, pos + Ls
            sv = np.linspace(a, b, m)
            C2 = np.stack([np.interp(sv, s_, row[:, 0]), np.interp(sv, s_, row[:, 1])], 1)
            tg = C2[-1] - C2[0]
            tg /= np.linalg.norm(tg)
            nrm2 = np.array([-tg[1], tg[0]])
            lat_walk = 0.6 * lat_walk + rng.normal(0, 0.13)
            lat = np.clip(lat_walk, -0.3, 0.3) + rng.normal(0, 0.04) * (np.linspace(-1, 1, m))
            C2 = C2 + nrm2[None] * lat[:, None]
            z, N = surface_height(C2, [denim], normals=True)
            C = np.column_stack([C2, z])
            Tg = np.gradient(C, axis=0)
            Tg /= np.linalg.norm(Tg, axis=1, keepdims=True)
            N = N - (N * Tg).sum(1, keepdims=True) * Tg
            N /= np.linalg.norm(N, axis=1, keepdims=True)
            A = np.cross(Tg, N)
            x = np.linspace(0, 1, m)
            sunk = rng.uniform() < 0.18
            proud = thh * (0.35 if sunk else rng.uniform(0.7, 0.95))
            lift = proud * np.sin(np.pi * x) ** 0.5 - thh * 0.45
            Cc = C + N * lift[:, None]
            ang = np.linspace(0, 2 * np.pi, nw, endpoint=False)
            taper = 0.55 + 0.45 * np.sin(np.pi * x) ** 0.35
            w_ = tw * rng.uniform(0.9, 1.08)
            ring = (np.cos(ang)[None, :, None] * A[:, None, :] * w_ * taper[:, None, None] +
                    np.sin(ang)[None, :, None] * N[:, None, :] * thh * taper[:, None, None])
            Vk = (Cc[:, None, :] + ring).reshape(-1, 3)
            ii = np.arange(m * nw).reshape(m, nw)
            Fk = np.stack([ii[:-1, :].ravel(), ii[1:, :].ravel(), np.roll(ii[1:, :], -1, 1).ravel(),
                           np.roll(ii[:-1, :], -1, 1).ravel()], 1)
            UVk = np.stack([np.repeat(sv - a, nw), np.tile(ang / (2 * np.pi), m)], 1)
            Vs.append(Vk)
            Fs.append(Fk + off)
            UVs.append(UVk)
            off += len(Vk)
            pos = b + d['stitch_gap'] * rng.uniform(0.8, 1.25)
    ob = pb._mesh_from_arrays(name, np.vstack(Vs), np.vstack(Fs), None, np.vstack(UVs),
                              materials=[thread_mat(d['thread'])])
    pb._log('stitches: %d' % len(Vs))
    return ob


def build_stitches(s, leg, denim, u_max=440.0):
    d = s['denim']
    rows = []
    # hem chain stitch: across the leg, 2.6 mm inside the hem allowance's inner edge
    v = np.linspace(-d['width'] / 2 + 3.0, d['width'] / 2 - 3.0, 600)
    keep = []
    for vi in v:
        sign = 1 if vi >= 0 else -1
        if abs(vi) < leg.half_w(0.0, sign) - 3.5:
            keep.append(vi)
    v = np.array(keep)
    u = leg.hem_inner_u(v) + 2.6
    rows.append(leg.world(u, v))
    # flat-felled inseam twin rows along the +v edge
    for e in d['seam_rows']:
        ve = d['width'] / 2 - e
        tu = float(leg.turnup_u(ve))
        hi = float(leg.hem_inner_u(ve))
        for (ua, ub) in ((2.0, hi - 1.2), (tu + 1.2, u_max)):
            u = np.linspace(ua, ub, max(20, int((ub - ua) * 3)))
            vv = leg.half_w(u, +1) - e
            rows.append(leg.world(u, vv))
    return stitch_rows(rows, denim, d)


# ---------------------------------------------------------------------------------------------
# metals
# ---------------------------------------------------------------------------------------------
def brushed_brass(variation=0.6, rough=0.335, aniso=0.77, u_end=None, name='ed_cuff_brass'):
    """The Junction's brushed finish: brushing runs along the band (UV U).  Anisotropic roughness
    ~0.25 along / ~0.45 across (Cycles stretches highlights along the tangent, so the tangent is
    rotated 90 deg: highlights streak ACROSS the band, as on real circumferential brushing).
    Fine hairlines + longer visible brush streaks in the normal; slightly smoother eased edges
    and band ends; raw-brass colour with slow tonal drift and sparse light scratches."""
    mat, nt, bsdf, nb = pb._new_mat(name)
    bsdf.inputs['Metallic'].default_value = 1.0
    P = pb._coords(nb, 'Object')
    u, v, _ = nb.sep(pb._uv(nb))
    s = float(variation) * 17.123
    base = pb.BRASS_RAW
    tone = nb.noise(nb.vm('ADD', P, (s, s * 0.7, s * 1.3)), scale=0.11, detail=2, rough=0.55, out='Color')
    t1, t2, t3 = nb.sep(tone)
    dark = tuple(c * f for c, f in zip(base, (0.85, 0.83, 0.78)))
    light = tuple(min(1.0, c * f) for c, f in zip(base, (1.04, 1.045, 1.06)))
    col = nb.mixc(nb.mul(nb.remap(t1, 0.35, 0.68, 0.0, 1.0), 0.5), base, dark)
    col = nb.mixc(nb.mul(nb.remap(t2, 0.5, 0.75, 0.0, 1.0), 0.3), col, light)
    # brush lines: hairlines (sub-pixel, feed the anisotropy) + visible streaks (0.1-0.2 mm wide)
    hair = nb.noise(nb.vec(nb.mul(u, 0.25), nb.mul(v, 55.0), s), scale=1.0, detail=3, rough=0.6)
    strk = nb.noise(nb.vec(nb.mul(u, 0.05), nb.mul(v, 7.5), s + 3.0), scale=1.0, detail=3, rough=0.55)
    strk2 = nb.noise(nb.vec(nb.mul(u, 0.02), nb.mul(v, 2.2), s + 5.0), scale=1.0, detail=2, rough=0.5)
    # sparse light scratches (random directions)
    sc_h = None
    for k, rot in enumerate(((0, 0, 23), (25, 0, 118), (0, 30, 67))):
        Pk = nb.mapping(P, loc=(s * 3 + k * 11, k * 5.0, 0), rot_deg=rot, scale=(0.16, 3.5, 0.16))
        n = nb.noise(Pk, scale=1.0, detail=1.5, rough=0.4)
        line = nb.sub(1.0, nb.ss(nb.ab(nb.sub(n, 0.5)), 0.0, 0.006))
        sc_h = line if sc_h is None else nb.mx(sc_h, line)
    sc_h = nb.mul(sc_h, nb.ss(t2, 0.5, 0.62))
    # eased edges and band ends slightly smoother (finished by hand)
    ev = nb.mn(v, nb.sub(10.0, v))
    edge = nb.ss(ev, 0.2, 1.4)
    if u_end:
        eu = nb.sub(u_end, nb.ab(u))
        edge = nb.mul(edge, nb.ss(eu, 0.5, 4.0))
    rr = nb.madd(nb.sub(strk, 0.5), 0.10, rough)
    rr = nb.madd(nb.sub(t3, 0.5), 0.06, rr)
    rr = nb.mul(rr, nb.madd(edge, 0.3, 0.7))
    rr = nb.madd(sc_h, 0.05, rr)
    nb.set(bsdf, 'Roughness', nb.clamp01(rr))
    nb.set(bsdf, 'Base Color', col)
    tg = nb.node('ShaderNodeTangent', {'direction_type': 'UV_MAP', 'uv_map': 'UVMap'})
    nb.set(bsdf, 'Anisotropic', aniso)
    nb.set(bsdf, 'Anisotropic Rotation', 0.25)
    nb.set(bsdf, 'Tangent', tg.outputs['Tangent'])
    h = nb.madd(nb.sub(hair, 0.5), 0.6, nb.mul(nb.sub(strk, 0.5), 1.0))
    h = nb.madd(nb.sub(strk2, 0.5), 0.5, h)
    h = nb.mul(h, nb.madd(edge, 0.6, 0.4))
    h = nb.madd(sc_h, -0.5, h)
    nb.set(bsdf, 'Normal', nb.bump(h, strength=1.0, distance=0.0035))
    return mat


def face_brass(variation=0.44, rough=0.085, name='ed_face_brass'):
    """Polished pendant face: smooth but not a mirror.  Polish haze (slow roughness variation),
    low-amplitude random micro-scratches in five directions, slight tonal drift."""
    mat, nt, bsdf, nb = pb._new_mat(name)
    bsdf.inputs['Metallic'].default_value = 1.0
    P = pb._coords(nb, 'Object')
    s = float(variation) * 13.7 + 0.5
    base = pb.BRASS_POLISHED
    tone = nb.noise(nb.vm('ADD', P, (s, s * 0.7, s * 1.3)), scale=0.15, detail=2, rough=0.55, out='Color')
    t1, t2, t3 = nb.sep(tone)
    dark = tuple(c * f for c, f in zip(base, (0.9, 0.885, 0.85)))
    col = nb.mixc(nb.mul(nb.remap(t1, 0.35, 0.68, 0.0, 1.0), 0.45), base, dark)
    haze = nb.noise(nb.vm('ADD', P, (0, s, 2.0)), scale=0.45, detail=3, rough=0.6)
    sc_h = None
    for k, rot in enumerate(((0, 0, 11), (0, 0, 57), (0, 0, 98), (0, 0, 141), (0, 0, 166))):
        Pk = nb.mapping(P, loc=(s * 2 + k * 7.3, k * 3.1, k * 1.7), rot_deg=rot, scale=(0.35, 9.0, 9.0))
        n = nb.noise(Pk, scale=1.0, detail=1.0, rough=0.4)
        line = nb.sub(1.0, nb.ss(nb.ab(nb.sub(n, 0.5)), 0.0, 0.012))
        mk = nb.noise(nb.vm('ADD', P, (k * 5.0, s, 0)), scale=0.6, detail=1.0)
        line = nb.mul(line, nb.ss(mk, 0.52, 0.62))
        sc_h = line if sc_h is None else nb.mx(sc_h, line)
    rr = nb.madd(nb.sub(haze, 0.5), 0.035, rough)
    rr = nb.madd(sc_h, 0.03, rr)
    nb.set(bsdf, 'Roughness', nb.clamp01(rr))
    nb.set(bsdf, 'Base Color', col)
    grain = nb.noise(P, scale=9.0, detail=2, rough=0.6)
    h = nb.madd(nb.sub(grain, 0.5), 0.006, nb.mul(sc_h, -0.35))
    nb.set(bsdf, 'Normal', nb.bump(h, strength=1.0, distance=0.002))
    return mat


def rim_brass(variation=0.22):
    """Rolled edge, bail and back of the pendant: raw brass with more roughness variation so
    the rolled-edge highlight is not uniform."""
    return pb._metal('ed_rim_brass', pb.BRASS_RAW, 0.15, rough_var=0.06, aniso=0.2, brush=0.5,
                     scratches=0.3, tone_var=0.09, seed=variation, micro=0.02)


# ---------------------------------------------------------------------------------------------
# pieces
# ---------------------------------------------------------------------------------------------
def make_cuff(s, v):
    cf = s['cuff']
    cuff = pb.open_cuff(material=None)
    UV = np.empty(len(cuff.data.loops) * 2)
    cuff.data.uv_layers['UVMap'].data.foreach_get('uv', UV)
    u_end = float(np.abs(UV[0::2]).max())
    cuff.data.materials.clear()
    cuff.data.materials.append(brushed_brass(cf['variation'], cf['rough'], cf['aniso'], u_end=u_end))
    pb.set_pose(cuff, (v['cuff']['loc'][0], v['cuff']['loc'][1], 0.0), (0, 0, v['cuff']['rz']))
    pb.rest_on_ground(cuff, 0.0)
    W = pb.world_vertices(cuff)
    foot = W[W[:, 2] < W[:, 2].min() + 0.6][:, :2]
    return cuff, foot[::max(1, len(foot) // 3000)]


def make_pendant(s, v):
    p = s['pendant']
    pend = pb.round_pendant(material=rim_brass(0.22), face_material=face_brass(0.44),
                            thickness=p['thickness'], edge_t=p['edge_t'], name='bellwoods_pendant')
    pend.rotation_euler = (0, 0, math.radians(v['pendant']['rot']))
    pend.location = (v['pendant']['center'][0], v['pendant']['center'][1], 0)
    bpy.context.view_layer.update()
    tilt = pb.settle(pend, 0.0)
    W = pb.world_vertices(pend)
    foot = W[W[:, 2] < W[:, 2].min() + 1.6][:, :2]
    return pend, foot[::max(1, len(foot) // 3000)], tilt


def chain_links(points, twists=(), seed=0, material=None, clasp_end=True, name='chain', surfs=()):
    """pblib.cable_chain (surface mode) with a roll profile: links roll from the resting 45 deg
    toward flat / on-edge inside `twists` (link_from, link_to, extra deg), as a chain that has
    been handled lies.  Clasp parts are lifted onto the local cloth surface."""
    rng = np.random.default_rng(seed)
    L_, W_, w_ = 2.5, 1.85, 0.55
    up = np.array([0.0, 0.0, 1.0])
    dense = pb._resample(points, 0.05)
    pitch = 0.5 * (L_ / 2.0 + (L_ - 2 * w_))
    J = pb._joints(dense, pitch)
    me = pb.link_mesh(L_, W_, w_, name + '_linkmesh')
    me.materials.append(material)
    half_c = (W_ - w_) / 2
    frames, links = [], []
    prevZ = None

    def extra(k):
        e = 0.0
        for (a, b, deg) in twists:
            if a <= k <= b:
                t = (k - a) / max(1, b - a)
                e += deg * math.sin(math.pi * t)
        return e
    for k in range(len(J) - 1):
        a, b = J[k], J[k + 1]
        C = (a + b) / 2
        X = b - a
        X /= np.linalg.norm(X)
        N0 = up - (up @ X) * X
        if np.linalg.norm(N0) < 1e-6:
            N0 = prevZ if prevZ is not None else np.array([1.0, 0, 0])
        N0 /= np.linalg.norm(N0)
        ang = math.radians(45.0 + 90.0 * (k % 2) + extra(k) + rng.normal(0, 3.0))
        Z = pb._rot_about(N0, X, ang)
        Z -= (Z @ X) * X
        Z /= np.linalg.norm(Z)
        Y = np.cross(Z, X)
        # lift as for the 45 deg rest: inside a twist the on-edge link sinks ~0.2 mm into the
        # cloth and the flat one rests on its neighbours, so consecutive links never collide
        C = C + up * (0.7071 * half_c + w_ / 2)
        prevZ = Z
        M = Matrix(((X[0], Y[0], Z[0], C[0]), (X[1], Y[1], Z[1], C[1]), (X[2], Y[2], Z[2], C[2]), (0, 0, 0, 1)))
        ob = bpy.data.objects.new('%s_%04d' % (name, k), me)
        ob.matrix_world = M
        pb._link(ob)
        links.append(ob)
        frames.append((C, X, Y, Z))
    parts = []
    if clasp_end:
        parts = pb._chain_end(frames[-1], +1, L_, W_, w_, material, 'clasp', 'surface', up, name)
        bpy.context.view_layer.update()
        for o in parts:
            Wv = pb.world_vertices(o)
            c = Wv.mean(0)
            hz = surface_height(Wv[::max(1, len(Wv) // 200), :2], surfs)
            o.location.z += float(np.max(hz - Wv[::max(1, len(Wv) // 200), 2])) - 0.04
    mc, bad = pb.chain_clearance(frames, L_, W_, w_, report=True)
    pb._log('chain %s: %d links, min clearance %.3f mm%s' % (name, len(links), mc,
                                                             ('  overlaps %s' % bad[:8]) if bad else ''))
    bpy.context.view_layer.update()
    return dict(links=links, parts=parts, joints=J, frames=frames, min_clearance=mc)


def necklace(surfs, pend, v, seed=5):
    c, ax, r_in, r_out = pb.pendant_bail_frame(pend, thickness=SET['pendant']['thickness'],
                                                 edge_t=SET['pendant']['edge_t'])
    pc = np.array(c)
    ax = np.array(ax)
    ax[2] = 0
    ax /= np.linalg.norm(ax)
    yv = np.array([-ax[1], ax[0], 0.0])
    cen = np.array(pend.matrix_world.translation)[:2]
    if (pc[:2] - cen) @ yv[:2] < 0:
        yv = -yv
    # arm A leaves along +hole axis, arm B along -hole axis (whichever is closer to each arm's
    # first design point)
    a0 = np.array(v['arm_a'][0])
    sgn = 1.0 if a0 @ ax[:2] >= 0 else -1.0
    thread_a = [pc[:2] + sgn * ax[:2] * 1.5, pc[:2] + sgn * ax[:2] * 4.0]
    thread_b = [pc[:2] - sgn * ax[:2] * 1.5, pc[:2] - sgn * ax[:2] * 4.0]
    A = thread_a + [pc[:2] + np.array(p) for p in v['arm_a']]
    B = thread_b + [pc[:2] + np.array(p) for p in v['arm_b']]
    pts = list(reversed(A)) + [pc[:2]] + B          # starts off frame (arm A end), ends at the clasp
    print('[editorial] bail centre (%.1f, %.1f, %.2f), hole axis (%.2f, %.2f)' % (pc[0], pc[1], pc[2], ax[0], ax[1]))
    pts3 = np.column_stack([np.array(pts), np.zeros(len(pts))])
    dense = pb._resample(pts3, 0.4)
    base = surface_height(dense[:, :2], surfs)
    dd = np.linalg.norm(dense[:, :2] - pc[None, :2], axis=1)
    t = np.clip((dd - 1.2) / 5.5, 0, 1)
    z_hole_bottom = pc[2] - r_in
    ground_here = float(base[np.argmin(dd)])
    lift = (z_hole_bottom - ground_here) * (1 - t ** 2 * (3 - 2 * t))
    dense[:, 2] = np.maximum(base, ground_here + np.maximum(lift, 0)) - 0.05
    ch = chain_links(dense[::2], twists=v['twists'], seed=seed,
                     material=pb.raw_brass(0.57, brushed=0.6), clasp_end=True,
                     name='bellwoods_chain', surfs=surfs)
    return ch


def check_clearance(cuff, pend, ch, margin=2.5):
    W = pb.world_vertices(cuff)
    low = W[W[:, 2] < W[:, 2].min() + 4.0][:, :2]
    kd = KDTree(len(low))
    for i, p in enumerate(low):
        kd.insert((p[0], p[1], 0.0), i)
    kd.balance()
    J = np.asarray(ch['joints'])[:, :2]
    dch = min(kd.find((p[0], p[1], 0.0))[2] for p in J)
    dp = min(kd.find((p[0], p[1], 0.0))[2] for p in pb.world_vertices(pend)[::5, :2])
    # chain over the pendant disc?
    Pw = pb.world_vertices(pend)[:, :2]
    cen = Pw.mean(0)
    rr = np.linalg.norm(J - cen, axis=1)
    print('[editorial] chain-to-cuff %.1f mm, pendant-to-cuff %.1f mm, chain joints within 10.5 mm of '
          'the disc centre: %d' % (dch, dp, int((rr < 10.5).sum())))
    if min(dch, dp) < margin:
        print('[editorial] WARNING: chain or pendant within %.1f mm of the cuff' % margin)


def build_set(s, v):
    wool = build_wool(s)
    cuff, cfoot = make_cuff(s, v)
    pend, pfoot, ptilt = make_pendant(s, v)
    d = s['denim']
    denim, leg = build_denim(s, [(cfoot, d['dimple_cuff']), (pfoot, d['dimple_pend'])])
    stitches = build_stitches(s, leg, denim)
    tdeg = rest_on_surface(cuff, [denim, wool], sink=s['cuff']['sink'], tilt=True)
    rest_on_surface(pend, [denim, wool], sink=s['pendant']['sink'], tilt=False, band=0.3)
    pb._log('cuff tilt %.2f deg, pendant settle tilt %.2f deg' % (tdeg, ptilt))
    ch = necklace([denim, wool], pend, v)
    check_clearance(cuff, pend, ch)
    return dict(wool=wool, denim=denim, leg=leg, stitches=stitches, cuff=cuff, pend=pend, chain=ch)


# ---------------------------------------------------------------------------------------------
# lights, camera, focus
# ---------------------------------------------------------------------------------------------
def pieces_center(st):
    W = np.vstack([pb.world_vertices(st['cuff'])[::7], pb.world_vertices(st['pend'])[::7]])
    return tuple(W.mean(0))


def lights(s, v, st):
    k = s['key']
    tgt = pieces_center(st)
    tgt = (tgt[0], tgt[1], 3.0)
    cam_el = v['cam']['elevation_deg']
    out = pb.key_light(target=tgt, azimuth_deg=k['azimuth_deg'], elevation_deg=k['elevation_deg'],
                       distance=k['distance'], size=k['size'], intensity=k['intensity'],
                       temperature=k['temperature'], spread_deg=k['spread_deg'], fill=0.0,
                       card_strength=k['card_strength'], env=k['env'],
                       back_elevation_deg=cam_el - 10.0, camera_azimuth_deg=v['cam']['azimuth_deg'])
    f = s['fill']
    out['fill'] = pb.area_light('ed_fill', tgt, f['azimuth_deg'], f['elevation_deg'], f['distance'],
                                f['size'], k['intensity'] * f['ratio'], f['temperature'], 180.0,
                                glossy_visible=True)
    fl = s['flag']
    if fl['enabled']:
        out['flag'] = flag_card(fl)
    return out


def flag_card(fl):
    """Feathered flag: a horizontal shadow-only card above the left foreground, between the key
    and the set; invisible to the camera, reflections and bounce light."""
    x1 = fl['x_edge']
    x0 = x1 - fl['depth']
    hw = fl['width'] / 2
    z = fl['height']
    V = np.array([[x0, -hw, z], [x1, -hw, z], [x1, hw, z], [x0, hw, z]], float)
    mat, nt, bsdf, nb = pb._new_mat('ed_flag')
    out = nt.nodes.get('Material Output')
    nt.nodes.remove(bsdf)
    tr = nb.node('ShaderNodeBsdfTransparent')
    df = nb.node('ShaderNodeBsdfDiffuse')
    nb.set(df, 'Color', (0.0, 0.0, 0.0))
    ms = nb.node('ShaderNodeMixShader')
    nb.set(ms, 0, 1.0 - fl['transmit'])
    nb.L.new(tr.outputs[0], ms.inputs[1])
    nb.L.new(df.outputs[0], ms.inputs[2])
    nb.L.new(ms.outputs[0], out.inputs['Surface'])
    ob = pb._mesh_from_arrays('ed_flag', V, np.array([[0, 1, 2, 3]]), None, V[:, :2].copy(), materials=[mat])
    ob.visible_camera = False
    ob.visible_glossy = False
    ob.visible_diffuse = False
    ob.visible_transmission = False
    ob.visible_volume_scatter = False
    ob.visible_shadow = True
    return ob


def setup_camera(v, w, h):
    c = v['cam']
    dist = pb.frame_distance(c['frame_w'], 1.0, c['focal_mm'], aspect=w / h)
    cam = pb.camera(look_at=c['look_at'], distance=dist, elevation_deg=c['elevation_deg'],
                    azimuth_deg=c['azimuth_deg'], focal_mm=c['focal_mm'], fstop=8.0)
    bpy.context.view_layer.update()
    return cam


def focus_pieces(cam, objs, final_w, final_h, max_blur_px=2.2, fstop_range=(5.6, 32.0)):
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
    """Small glossy-only soft box placed relative to the pendant face's mirror direction, so the
    face shows a curved soft highlight (the 0.6 mm dome bends its edges) and a gradient."""
    W = pb.world_vertices(pend)
    top = W[W[:, 2] > W[:, 2].max() - 0.05]
    fc = Vector(top.mean(0))
    vdir = (fc - cam.location).normalized()
    m = Vector((vdir.x, vdir.y, -vdir.z))
    el = math.degrees(math.asin(m.z))
    az = math.degrees(math.atan2(m.x, -m.y))
    D = sc['distance']
    hh = 2 * D * math.tan(math.radians(sc['half_height_deg']))
    card = pb.reflector_card('ed_scrim', tuple(fc), az + sc['offset_az'], el + sc['offset_deg'], D,
                             (sc['width'], hh), sc['strength'], sc['temperature'], axis='V', power=None)
    print('[editorial] pendant face mirror el %.1f az %.1f -> scrim el %.1f az %.1f'
          % (el, az, el + sc['offset_deg'], az + sc['offset_az']))
    return card


def report_framing(cam, st):
    from bpy_extras.object_utils import world_to_camera_view
    sc = bpy.context.scene
    out = {}
    for nm, objs in (('cuff', [st['cuff']]), ('pendant', [st['pend']]),
                     ('clasp', st['chain']['parts'])):
        pts = np.vstack([pb.world_vertices(o)[::3] for o in objs])
        co = [world_to_camera_view(sc, cam, Vector(p)) for p in pts]
        xs = np.array([c.x for c in co])
        ys = 1.0 - np.array([c.y for c in co])
        out[nm] = (float(xs.min()), float(xs.max()), float(ys.min()), float(ys.max()))
        print('[editorial] %-8s x %.3f-%.3f  y %.3f-%.3f (fractions from top-left)' % (nm, *out[nm]))
    return out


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


def render16(path):
    """Render with the 'Standard' view at exposure - HEADROOM into a 16-bit PNG (no dither)."""
    sc = bpy.context.scene
    sc.view_settings.view_transform = 'Standard'
    sc.view_settings.look = 'None'
    sc.view_settings.exposure = SET['exposure'] - tm.HEADROOM_STOPS
    sc.render.image_settings.color_depth = '16'
    sc.render.dither_intensity = 0.0
    return pb.render(path)


def load16(path):
    img = bpy.data.images.load(path)
    img.colorspace_settings.name = 'Non-Color'
    w, h = img.size
    a = np.empty(w * h * 4, np.float32)
    img.pixels.foreach_get(a)
    bpy.data.images.remove(img)
    a = a.reshape(h, w, 4)[::-1, :, :3].astype(np.float64)
    return tm.srgb_decode(a) * 2.0 ** tm.HEADROOM_STOPS


def tonemap_to(path16, out8, tone):
    from PIL import Image
    lin = load16(path16)
    out = tm.pb_soft(lin, **tone)
    Image.fromarray(tm.to8(out), 'RGB').save(out8)
    return out8


def run(variant, final=False, samples=None, size=None, seed=3, tag='', test=False, border=None,
        topdown=False):
    v = VARIANTS[variant]
    s = SET
    w, h = size or (v['final'] if final else v['draft'])
    spp = samples or (v['final_samples'] if final else v['draft_samples'])
    t0 = time.time()
    pb.setup_scene(w, h, spp, seed=seed, exposure=s['exposure'], white_balance_k=s['white_balance_k'])
    st = build_set(s, v)
    lights(s, v, st)
    name = 'pb-standin-editorial-%s' % variant
    print('[editorial] set built in %.1f s' % (time.time() - t0))
    if topdown:
        cd = bpy.data.cameras.new('topdown')
        cd.type = 'ORTHO'
        cd.ortho_scale = 440.0
        ob = bpy.data.objects.new('topdown', cd)
        bpy.context.scene.collection.objects.link(ob)
        ob.location = (0, 10, 600)
        bpy.context.scene.camera = ob
        r = bpy.context.scene.render
        r.resolution_x, r.resolution_y = 900, 900
        raw16 = os.path.join(OUT, 'tests', 'topdown_%s%s_16.png' % (variant, tag))
        render16(raw16)
        dst = os.path.join(OUT, 'tests', 'topdown_%s%s.png' % (variant, tag))
        tonemap_to(raw16, dst, s['tone'])
        print('[editorial] topdown -> %s' % dst)
        return dst
    cam = setup_camera(v, w, h)
    if s['focus'] == 'auto':
        focus_pieces(cam, [st['cuff'], st['pend']], v['final'][0], v['final'][1],
                     s['max_piece_blur_px'], s['fstop_range'])
    if s['scrim']:
        face_scrim(st['pend'], cam, s['scrim'])
    report_framing(cam, st)
    os.makedirs(os.path.join(OUT, 'raw'), exist_ok=True)
    if border:
        x0, y0, x1, y1 = border
        r = bpy.context.scene.render
        r.use_border, r.use_crop_to_border = True, True
        r.border_min_x, r.border_max_x = x0, x1
        r.border_min_y, r.border_max_y = 1.0 - y1, 1.0 - y0
        raw16 = os.path.join(OUT, 'tests', name + '-detail' + tag + '_16.png')
        t = render16(raw16)
        dst = os.path.join(OUT, 'tests', name + '-detail' + tag + '.png')
        tonemap_to(raw16, dst, s['tone'])
        print('[editorial] detail -> %s (%.1f s)' % (dst, t))
        return dst
    kind = 'final' if final else 'draft'
    raw16 = os.path.join(OUT, 'raw', '%s-%s%s_16.png' % (name, kind, tag))
    t = render16(raw16)
    raw8 = os.path.join(OUT, 'raw', '%s-%s%s.png' % (name, kind, tag))
    tonemap_to(raw16, raw8, s['tone'])
    if final:
        dst = os.path.join(OUT, 'tests' if test else 'final', name + tag + '.jpg')
        pb.post_process(raw8, dst, size=v['final'], quality=88, **v['post'])
    else:
        dst = os.path.join(OUT, 'tests' if test else 'drafts', name + '-draft' + tag + '.jpg')
        pb.post_process(raw8, dst, size=(w, h), quality=90, **v['post'])
    print('[editorial] %s -> %s  (render %.1f s, total %.1f s)' % (variant, dst, t, time.time() - t0))
    return dst


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('variants', nargs='*', default=['desktop'])
    ap.add_argument('--final', action='store_true')
    ap.add_argument('--samples', type=int)
    ap.add_argument('--size')
    ap.add_argument('--seed', type=int, default=3)
    ap.add_argument('--tag', default='')
    ap.add_argument('--set', action='append', default=[])
    ap.add_argument('--test', action='store_true')
    ap.add_argument('--border')
    ap.add_argument('--topdown', action='store_true')
    a = ap.parse_args()
    for spec in a.set:
        apply_override(spec)
    vs = list(VARIANTS) if 'all' in a.variants else a.variants
    size = tuple(map(int, a.size.split('x'))) if a.size else None
    for vn in vs:
        run(vn, final=a.final, samples=a.samples, size=size, seed=a.seed, tag=a.tag, test=a.test,
            border=tuple(map(float, a.border.split(','))) if a.border else None, topdown=a.topdown)
