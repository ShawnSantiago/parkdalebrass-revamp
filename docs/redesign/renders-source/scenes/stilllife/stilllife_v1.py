"""Parkdale Brass still-life stand-ins (scene group "stilllife").

LABELLED STAND-INS FOR THE UNPUBLISHED PREVIEW ONLY.  Real photography replaces them.

Two quiet 4:5 still lifes (final 1800 x 2250), both shown uncropped in a gold double frame
(pb-split `frame_image` -> aspect-ratio 4/5, object-fit cover on an exact 4:5 image):

  story  pb-standin-story.jpg   homepage "Rooted in Parkdale" pb-split + Our Story page image.
         The brief (E5) wants neighbourhood imagery or a founder portrait, which cannot be made;
         instead an archive-feel still life: The Brockton signet standing on a hemmed strip of
         charcoal linen, The Bellwoods pendant face-up on oiled walnut beside it with its cable
         chain loosely coiled (end ring inside the coil, clasp loose on the wood).  One warm,
         window-like light from camera-left, a soft flag dimming the far table, deep shadows.
  care   pb-standin-care.jpg    Why Brass "How brass wears, and how to care for it" pb-split.
         A raw brass Brockton standing on a neatly quarter-folded, thick, soft charcoal
         microfibre polishing cloth (the clean rolled fold toward the camera and the light, the
         cloth's own layered edges running back on the right in shade, short loose fibres on the
         surface and silhouette) on dark honed slate.  One warm light from front-left, flagged
         into a soft band so the far slate and the foreground fall away.

Usage:
  R=/tmp/claude-0/-home-user-parkdalebrass-revamp/e54d4393-a275-5163-bee1-b666adb65d3b/scratchpad/render
  $R/.venv/bin/python $R/scenes/stilllife/stilllife.py story care          # drafts (640 px long edge)
  $R/.venv/bin/python $R/scenes/stilllife/stilllife.py story --final       # 1800x2250, final spp, JPEG
Options
  --final               full size (VARIANTS[v]['final']) at final_samples, then post_process -> JPEG
  --samples N --size WxH --seed N
  --set path=value      override any setting, e.g. --set story.key.elevation_deg=22
                        --set "care.ring.loc=(10.0, -6.0)"
  --test --tag=_x       write to out/stilllife/tests/ with a suffix (drafts stay clean)
  --border x0,y0,x1,y1  render only that region (fractions from the top-left) for detail checks
  --topdown             diagnostic orthographic top view of the whole set (layout check)
Outputs
  drafts:  out/stilllife/drafts/pb-standin-<variant>-draft.png  (+ .jpg via post_process)
  finals:  out/stilllife/pb-standin-<variant>.jpg               (+ .png master)
  raw renders (before post): out/stilllife/raw/

RENDER BUDGET (2 threads, nothing else rendering), measured on full-size region renders at
32 spp: story ~2.2 s per MP per sample (linen bump keeps adaptive sampling busy), care ~1.8
(+ ~27 s to mesh the cloth and grow its fibres).  1800 x 2250 = 4.05 MP, so at the default
final 64 spp: story ~9.5 min, care ~8.5 min.  80 spp would be ~12 min (story) / ~10.5 (care):
only if nothing else is rendering.  Estimates, not yet run end to end.  Drafts: 512 x 640 at
40 spp take ~27 s each.

Rules kept: no text, logos, people, hands, packaging, tools, tags, paper, bottles or engraving.
Pieces are plain (D-44).
"""
import sys, os, math, argparse, ast, time, copy

R = '/tmp/claude-0/-home-user-parkdalebrass-revamp/e54d4393-a275-5163-bee1-b666adb65d3b/scratchpad/render'
sys.path.insert(0, R)
import numpy as np
import bpy
from mathutils import Vector, Matrix
import pblib as pb

OUT = os.path.join(R, 'out', 'stilllife')
import hashlib
with open(os.path.abspath(__file__), 'rb') as _fh:
    SCRIPT_HASH = hashlib.sha1(_fh.read()).hexdigest()[:10]   # cloth mesh cache follows this file

# ---------------------------------------------------------------------------------------------
# settings: everything a re-render needs.  World mm; camera looks +Y from -Y; +X = frame right.
# ---------------------------------------------------------------------------------------------
VARIANTS = {
    'story': dict(
        out='pb-standin-story', final=(1800, 2250), draft=(512, 640), final_samples=64,
        draft_samples=40, seed=11, white_balance_k=5300.0, exposure=-1.0,
        # focus sits midway (in distance) between the pendant and the far side of the coil; at
        # f/28 every piece stays within ~3 px of blur at 1800 px, the far table falls off softly
        cam=dict(look_at=(-1.0, 3.0, 3.0), frame_w=116.0, elevation_deg=52.0, azimuth_deg=0.0,
                 focal_mm=100.0, fstop=28.0, focus=(-8.0, 6.0, 3.0), roll_deg=0.0),
        post=dict(vignette=0.16, grain=0.005, focus=(0.5, 0.5)),
        walnut=dict(rotation_deg=-14.0, seed=3, tone=1.2, sat=0.25, ring_scale=0.35, ring_dist=11.0,
                    ring_stretch=1.0, size=(900.0, 900.0)),
        # hemmed charcoal linen strip: centre, direction (deg from +X), width, length
        linen=dict(center=(38.0, 8.0), angle_deg=70.0, width=50.0, length=520.0, t_body=0.45,
                   t_hem=0.75, hem_w=5.0, stitch_from_edge=3.8, edge_wobble=1.1, lift=0.6,
                   ridges=[(-90.0, -12.0, -20.0, 16.0, 0.8, 4.5), (60.0, 14.0, 120.0, -10.0, 0.7, 4.0)],
                   seed=5, rotation_deg=1.5, tone=1.9, cool=1.0, flat=[(33.0, 19.0, 9.0)]),
        signet=dict(loc=(33.0, 19.0), rz=-32.0, sink=0.25, variation=0.15),
        pendant=dict(center=(-31.0, -24.0), rot=8.0, variation=0.3,
                     # chain arms in the BAIL frame (u along the bail hole axis, w away from disc)
                     arm_left=[(-1.5, 0.0), (-5.0, 0.6), (-9.0, 2.4), (-12.0, 5.6), (-13.5, 10.0)],
                     # the right arm swings round beside the disc and ends in the loose clasp
                     arm_right=[(1.5, 0.0), (5.0, 0.6), (9.0, 1.6), (12.5, 0.4), (15.0, -3.5),
                                (16.8, -9.0), (17.6, -15.0), (17.4, -21.0)],
                     # the left arm runs up into a loose clockwise coil (end ring at its centre)
                     pool=dict(center=(-30.0, 24.0), r_outer=15.5, r_inner=6.5, turns=1.85,
                               wobble=2.0, seed=4, cw=True),
                     chain_seed=6),
        key=dict(target=(-4.0, 4.0, 3.0), azimuth_deg=-96.0, elevation_deg=24.0, distance=900.0,
                 size=(320.0, 620.0), intensity=1.5, temperature=4800.0, spread_deg=90.0,
                 fill=0.02, card_strength=0.85, env=1.4, back_elevation_deg=44.0),
        # glossy-only gradient card in the signet face's mirror direction (see face_scrim)
        # (closer than the library's top card, which otherwise sits in the face's mirror path)
        scrim=dict(offset_deg=-2.4, height=19.0, width=130.0, distance=140.0, strength=2.2,
                   temperature=4700.0, power=1.4),
        # flags: soft shadow-casting black planes (invisible to camera and reflections) standing
        # between the window and the table, so the light falls as a soft band across the pieces
        # and the far table and the foreground drop into shadow, as under a real window
        flags=[dict(location=(-170.0, 262.0, 150.0), size=(300.0, 400.0), rotation_deg=(0.0, 90.0, 0.0)),
               dict(location=(-170.0, -262.0, 150.0), size=(300.0, 400.0), rotation_deg=(0.0, 90.0, 0.0))],
    ),
    'care': dict(
        out='pb-standin-care', final=(1800, 2250), draft=(512, 640), final_samples=64,
        draft_samples=40, seed=21, white_balance_k=5300.0, exposure=-1.0,
        cam=dict(look_at=(-2.0, 6.0, 4.0), frame_w=80.0, elevation_deg=34.0, azimuth_deg=0.0,
                 focal_mm=100.0, fstop=28.0, focus=(0.0, -8.0, 4.0), roll_deg=0.0),
        post=dict(vignette=0.16, grain=0.005, focus=(0.5, 0.5)),
        slate=dict(seed=2, tone=0.85, base=(0.021, 0.025, 0.032), size=(900.0, 900.0)),
        # quarter-folded cloth (local frame: second fold = one clean roll at -Y; first fold = two
        # stacked rolls at -X with mirror=True; the cloth's own staggered edges at +X and +Y).
        # Turned -25 deg: the clean roll faces the camera and the key, the layered free edges run
        # back on the right, in shade; the corner where they meet sits just right of centre.
        cloth=dict(center=(-16.0, 22.0), rz=-25.0, W=80.0, D=62.0, layer_t=1.1, sink=0.25,
                   corner_r=3.0, puff=0.35, wobble=0.9, lumps=0.22, spring=0.5, mirror=True,
                   stagger=1.8, edge_wander=0.5, seed=3, res=0.12, tone=1.0,
                   fuzz=True, fuzz_density=9.0, fuzz_len=(0.18, 0.5)),
        # ring position in the CLOTH frame (mm from the pad centre), dent under its shank
        ring=dict(local=(22.0, -14.0), rz=-30.0, dent=0.45, dent_r=(2.6, 4.2), sink=0.05,
                  variation=0.12),
        key=dict(target=(-2.0, 0.0, 5.0), azimuth_deg=-50.0, elevation_deg=24.0, distance=800.0,
                 size=(280.0, 520.0), intensity=1.45, temperature=4800.0, spread_deg=80.0,
                 fill=0.035, card_strength=0.9, env=1.5, back_elevation_deg=32.0,
                 band=dict(dist=170.0, lo=-45.0, hi=55.0, height=300.0, length=400.0)),
        # glossy-only gradient card in the polished face's mirror direction (a soft bright-to-
        # dark falloff across the signet face instead of a flat yellow oval)
        scrim=dict(offset_deg=-2.6, height=34.0, width=240.0, distance=260.0, strength=2.3,
                   temperature=4700.0, power=1.4),
        flags=[],
    ),
}


# ---------------------------------------------------------------------------------------------
# small helpers
# ---------------------------------------------------------------------------------------------
def smoothstep(e0, e1, x):
    t = np.clip((x - e0) / (e1 - e0), 0.0, 1.0)
    return t * t * (3 - 2 * t)


def surface_height(xy, objs, z_from=200.0):
    """Highest surface z (mm) among objs under each (x, y), by ray casting straight down."""
    bpy.context.view_layer.update()
    out = np.full(len(xy), -1e9)
    for o in objs:
        Mi = o.matrix_world.inverted()
        d = (Mi.to_3x3() @ Vector((0, 0, -1))).normalized()
        for k, (x, y) in enumerate(xy):
            hit, loc, nrm, idx = o.ray_cast(Mi @ Vector((float(x), float(y), z_from)), d)
            if hit:
                out[k] = max(out[k], (o.matrix_world @ loc).z)
    out[out < -1e8] = 0.0
    return out


def rest_on_surfaces(obj, surfs, sink=0.0, band=0.5, max_pts=800):
    """Lift/lower obj so its lowest points touch the highest surface under them, pressed
    `sink` mm in.  Returns the resulting min gap (should be ~ -sink)."""
    bpy.context.view_layer.update()
    W = pb.world_vertices(obj)
    lo = W[W[:, 2] < W[:, 2].min() + band]
    lo = lo[::max(1, len(lo) // max_pts)]
    hz = surface_height(lo[:, :2], surfs)
    lift = float(np.max(hz - lo[:, 2])) - sink
    obj.location.z += lift
    bpy.context.view_layer.update()
    return -sink


def flag(name, location, size, rotation_deg):
    """Black shadow-casting plane: invisible to camera, glossy and diffuse rays."""
    sx, sy = size
    V = np.array([[-sx / 2, -sy / 2, 0], [sx / 2, -sy / 2, 0], [sx / 2, sy / 2, 0], [-sx / 2, sy / 2, 0]], float)
    mat, nt, bsdf, nb = pb._new_mat(name + '_mat')
    nb.set(bsdf, 'Base Color', (0, 0, 0))
    nb.set(bsdf, 'Specular IOR Level', 0.0)
    ob = pb._mesh_from_arrays(name, V, np.array([[0, 1, 2, 3]]), None, V[:, :2].copy(), materials=[mat])
    ob.location = location
    ob.rotation_euler = tuple(math.radians(a) for a in rotation_deg)
    ob.visible_camera = False
    ob.visible_glossy = False
    ob.visible_diffuse = False
    ob.visible_transmission = False
    ob.visible_shadow = True
    return ob


def band_flags(target, azimuth_deg, dist=170.0, lo=-60.0, hi=60.0, height=300.0, length=400.0):
    """Two flags standing between the key and the set, facing the key, leaving a gap from
    lateral offset lo to hi (mm, measured across the light direction through `target`; + is to
    the right when looking from the light).  The key then falls as a soft band across the set."""
    a = math.radians(azimuth_deg)
    d = np.array([math.sin(a), -math.cos(a)])          # toward the light (horizontal)
    l = np.array([math.cos(a), math.sin(a)])           # across the light
    rz = math.degrees(math.atan2(d[1], d[0]))
    t = np.array(target[:2], float)
    out = []
    for k_, off in enumerate((hi + length / 2, lo - length / 2)):
        p = t + d * dist + l * off
        out.append(flag('pb_band_%d' % k_, (p[0], p[1], height / 2), (height, length), (0.0, 90.0, rz)))
    return out


def face_scrim(ring, cam_pos, offset_deg=0.0, height=34.0, width=240.0, distance=260.0,
               strength=1.5, temperature=4700.0, power=1.4):
    """A glossy-only gradient card (dark at the bottom, bright at the top) placed where the flat,
    upward-facing polished face mirrors the camera, offset by `offset_deg` in elevation, so the
    face shows a soft bright-to-dark falloff instead of a flat yellow oval."""
    bpy.context.view_layer.update()
    W = pb.world_vertices(ring)
    top = W[W[:, 2] > W[:, 2].max() - 0.05].mean(0)
    v = np.array(cam_pos, float) - top
    r = np.array([-v[0], -v[1], v[2]])                 # mirror of the view ray about +Z
    r /= np.linalg.norm(r)
    az = math.degrees(math.atan2(r[0], -r[1]))
    el = math.degrees(math.asin(r[2]))
    pb._log('face scrim: face at %s, mirror az %.1f el %.1f' % (np.round(top, 1), az, el))
    return pb.reflector_card('pb_face_scrim', tuple(top), az, el + offset_deg, distance,
                             (width, height), strength, temperature, axis='V', power=power)


def place_camera(cam, aspect):
    look = cam['look_at']
    dist = pb.frame_distance(cam['frame_w'], 1.0, cam['focal_mm'], aspect=aspect)
    focus = cam.get('focus')
    fd = None
    if focus is not None:
        # distance from the camera to the focus point
        c = Vector(look) + pb._sph(cam['azimuth_deg'], cam['elevation_deg'], dist)
        fd = (Vector(focus) - c).length
    return pb.camera(look_at=look, distance=dist, elevation_deg=cam['elevation_deg'],
                     azimuth_deg=cam['azimuth_deg'], focal_mm=cam['focal_mm'], fstop=cam['fstop'],
                     focus_distance=fd, roll_deg=cam.get('roll_deg', 0.0))


def wave_field(U, V, seed, n=7, lam=(30.0, 90.0)):
    """Sum of random plane waves, roughly in -1..1 (numpy, mm)."""
    rng = np.random.default_rng(seed)
    H = np.zeros_like(U)
    for _ in range(n):
        ang = rng.uniform(0, np.pi)
        lm = rng.uniform(*lam)
        ph = rng.uniform(0, 2 * np.pi)
        H += np.sin((np.cos(ang) * U + np.sin(ang) * V) * 2 * np.pi / lm + ph)
    return H / math.sqrt(n / 2.0)


# ---------------------------------------------------------------------------------------------
# grounds tuned for these scenes.  The library's Khronos PBR Neutral toe subtracts the darkest
# channel from all three in deep shadows, which pushes near-neutral darks toward brown / olive
# under a warm key.  These keep pblib's shaders but start from slightly cooler, less saturated
# base colours so the charcoal cloth still reads charcoal and the walnut a deep, quiet brown.
# ---------------------------------------------------------------------------------------------
def charcoal_linen_n(rotation_deg=0.0, seed=0.0, tone=1.0, cool=1.0):
    c = 0.032 * tone
    k = cool
    warp = (c * (1 - 0.06 * k), c * 1.0, c * (1 + 0.10 * k))
    weft = (c * 0.93 * (1 - 0.05 * k), c * 0.93, c * 0.93 * (1 + 0.09 * k))
    return pb._fabric_mat('charcoal_linen_n', warp, weft, 0.52, 0.58, 'plain', 0.84, 0.45, 1.6, 0.22,
                          0.13, rough=0.9, sheen=0.22, tone_var=0.9, fuzz_var=0.25, fuzz_bump=0.18,
                          crevice=0.42, rotation_deg=rotation_deg, seed=seed, fuzz_freq=14.0,
                          blotch=0.18)


def oiled_walnut_n(rotation_deg=0.0, seed=0.0, tone=1.0, sat=0.75, ring_scale=0.35, ring_dist=11.0,
                   ring_stretch=1.0):
    """pblib.oiled_walnut with its colours pulled toward neutral by `sat` (1 = library), and the
    growth-ring figure adjustable: ring_scale (lower = wider bands), ring_dist (more = wilder
    figure), ring_stretch (> 1 = longer, lazier cathedral arcs)."""
    mat, nt, bsdf, nb = pb._new_mat('oiled_walnut_n')
    P = nb.mapping(pb._coords(nb, 'Object'), loc=(seed * 37.0, seed * 11.0, 0), rot_deg=(0, 0, rotation_deg))

    def ds(c):
        m = sum(c) / 3.0
        return tuple((m + (v - m) * sat) * tone for v in c)
    dark = ds((0.0105, 0.0060, 0.0038))
    mid = ds((0.024, 0.0142, 0.0085))
    light = ds((0.040, 0.025, 0.0150))
    Pg = nb.mapping(P, scale=(0.06 / ring_stretch, 1.0, 1.0))
    grain = nb.wave(Pg, scale=ring_scale, dist=ring_dist, detail=5, dscale=0.6, droughness=0.65, direction='Y')
    fine = nb.noise(nb.mapping(P, scale=(0.08, 3.5, 3.5)), scale=1.0, detail=4, rough=0.6, dist=0.5)
    figure = nb.noise(nb.mapping(P, scale=(0.02, 0.15, 1.0)), scale=1.0, detail=3)
    pores = nb.noise(nb.mapping(P, scale=(0.35, 7.0, 7.0)), scale=1.0, detail=2, rough=0.5)
    pm = nb.ss(pores, 0.62, 0.74)
    c = nb.mixc(nb.ss(grain, 0.3, 0.85), dark, mid)
    c = nb.mixc(nb.mul(nb.ss(figure, 0.5, 0.75), 0.5), c, light)
    c = nb.mulc(c, nb.madd(nb.sub(fine, 0.5), 0.7, 1.0))
    c = nb.mulc(c, nb.sub(1.0, nb.mul(pm, 0.55)))
    nb.set(bsdf, 'Base Color', c)
    rr = nb.madd(pm, 0.2, nb.madd(nb.sub(figure, 0.5), 0.1, 0.5))
    nb.set(bsdf, 'Roughness', nb.clamp01(rr))
    nb.set(bsdf, 'Specular IOR Level', 0.38)
    h = nb.madd(pm, -0.8, nb.madd(fine, 0.25, grain))
    nb.set(bsdf, 'Normal', nb.bump(h, strength=1.0, distance=0.02))
    return mat


def dark_slate_n(seed=0.0, tone=1.0, base=(0.021, 0.025, 0.032)):
    """Dark honed slate after pblib.dark_slate, retuned for this close view: a configurable,
    slightly cool base (stays blue-black next to the warm charcoal cloth under the warm key),
    isotropic mottling and a fine mineral speckle instead of long streaks (which read as brushed
    metal this close), matte honed finish with rare glints."""
    mat, nt, bsdf, nb = pb._new_mat('dark_slate_n')
    P = nb.mapping(pb._coords(nb, 'Object'), loc=(seed * 9.0, seed * 4.0, 0))
    base = tuple(v * tone for v in base)
    cleft = nb.noise(nb.mapping(P, rot_deg=(0, 0, 18), scale=(0.7, 1.0, 1.0)), scale=0.08, detail=6,
                     rough=0.62, dist=0.8)
    riven = nb.noise(nb.mapping(P, rot_deg=(0, 0, 18), scale=(0.85, 1.0, 1.0)), scale=0.5, detail=4, rough=0.55)
    grain = nb.noise(P, scale=5.0, detail=3, rough=0.6)
    speck = nb.noise(P, scale=28.0, detail=1, rough=0.5)
    mott = nb.noise(nb.vm('ADD', P, (3.0, 7.0, 0)), scale=0.05, detail=4, rough=0.6)
    glint = nb.ss(nb.white(nb.vm('FLOOR', nb.vm('MULTIPLY', P, (14.0, 14.0, 14.0)))), 0.988, 1.0)
    f = nb.madd(nb.sub(mott, 0.5), 0.9, 1.0)
    f = nb.mul(f, nb.madd(nb.sub(grain, 0.5), 0.55, 1.0))
    f = nb.mul(f, nb.madd(nb.sub(riven, 0.5), 0.35, 1.0))
    f = nb.madd(nb.ss(speck, 0.62, 0.75), 0.35, f)
    f = nb.madd(glint, 0.8, f)
    nb.set(bsdf, 'Base Color', nb.mulc(base, f))
    rr = nb.madd(nb.sub(mott, 0.5), 0.16, 0.72)
    rr = nb.madd(nb.sub(speck, 0.5), 0.1, rr)
    rr = nb.madd(glint, -0.3, rr)
    nb.set(bsdf, 'Roughness', nb.clamp01(rr))
    nb.set(bsdf, 'Specular IOR Level', 0.34)
    h = nb.madd(riven, 0.35, nb.mul(cleft, 2.0))
    h = nb.madd(grain, 0.1, h)
    h = nb.madd(speck, 0.03, h)
    nb.set(bsdf, 'Normal', nb.bump(h, strength=1.0, distance=0.12))
    return mat


# ---------------------------------------------------------------------------------------------
# props: linen strip (story)
# ---------------------------------------------------------------------------------------------
def linen_strip(material, center, angle_deg, width, length, t_body=0.45, t_hem=1.2, hem_w=5.5,
                stitch_from_edge=4.2, edge_wobble=0.5, lift=0.35, ridges=(), seed=0, flat=(),
                du=0.35, name='linen_strip', **_):
    """A hemmed strip of cloth lying on a hard surface (z = 0): a height-field top with
    double-folded hems along both long edges (thicker, with a stitch line), soft rolled edges
    dropping to the table, gentle lift / ridges in the body (never below the table), wavy
    edges.  Built in strip-local coords (u along local X, v across) and rotated into place, so
    the linen weave (object coords) runs with the hems.  flat: [(x, y, r)] world spots kept
    flat (where a piece stands)."""
    L = length
    nu = int(L / du) + 1
    u = np.linspace(-L / 2, L / 2, nu)
    rng = np.random.default_rng(seed)
    # wavy edges (low-frequency wander of each edge)
    def wander(uu, k):
        w = np.zeros_like(uu)
        for _ in range(4):
            lam = rng.uniform(40, 160)
            w += np.sin(uu * 2 * np.pi / lam + rng.uniform(0, 6.3)) * rng.uniform(0.3, 1.0)
        return w / 2.0 * edge_wobble
    vl = -width / 2 + wander(u, 0)
    vr = width / 2 + wander(u, 1)
    # across-strip parameter, dense near both edges (rolled edge + hem step + stitch groove)
    e_edge = np.concatenate([np.linspace(0, 0.8, 12, endpoint=False),
                             np.linspace(0.8, hem_w + 1.5, 46, endpoint=False),
                             np.linspace(hem_w + 1.5, width / 2, 40)])
    ns_half = len(e_edge)
    # s from left edge: e_edge then mirrored
    UU = np.repeat(u[:, None], 2 * ns_half - 1, 1)
    frac = np.concatenate([e_edge / width, 1.0 - e_edge[::-1][1:] / width])
    VV = vl[:, None] + frac[None, :] * (vr - vl)[:, None]
    E = np.minimum(VV - vl[:, None], vr[:, None] - VV)            # distance to nearest edge (mm)
    # thickness: hem (3 layers) near the edges, body (1 layer) inside
    hem = 1.0 - smoothstep(hem_w - 0.5, hem_w + 0.35, E)
    T = t_body + (t_hem - t_body) * hem
    # rolled edge profile: quarter-round of radius T/2 on top of the mid-height
    r = t_hem / 2
    z = np.where(E < r, r + np.sqrt(np.maximum(r * r - (r - E) ** 2, 0.0)), T)
    # hem step slope already in T; stitch line: a groove with stitch pulls every 2.6 mm
    st = np.exp(-((E - stitch_from_edge) / 0.2) ** 2)
    pulls = 0.5 + 0.5 * np.cos(UU * 2 * np.pi / 2.6)
    z -= st * (0.06 + 0.1 * pulls ** 3)
    # gentle lift of the body, never below the table; zero at the very edge
    W1 = wave_field(UU, VV, seed + 11, n=6, lam=(25.0, 80.0))
    Lf = lift * smoothstep(-0.3, 1.2, W1) * smoothstep(0.0, hem_w + 3.0, E)
    for (u0, v0, u1, v1, hgt, hw) in ridges:
        # a soft ridge (bunched cloth) along segment (u0,v0)-(u1,v1) in strip coords
        p0, p1 = np.array([u0, v0]), np.array([u1, v1])
        dvec = p1 - p0
        tt = np.clip(((UU - u0) * dvec[0] + (VV - v0) * dvec[1]) / (dvec @ dvec), 0, 1)
        dd = np.hypot(UU - (u0 + tt * dvec[0]), VV - (v0 + tt * dvec[1]))
        Lf += hgt * np.exp(-(dd / hw) ** 2) * np.sin(np.pi * tt) ** 0.5 * smoothstep(0.0, hem_w, E)
    # flat spots (world xy -> strip local)
    ca, sa = math.cos(math.radians(angle_deg)), math.sin(math.radians(angle_deg))
    for (fx, fy, fr) in flat:
        lx = (fx - center[0]) * ca + (fy - center[1]) * sa
        ly = -(fx - center[0]) * sa + (fy - center[1]) * ca
        dd = np.hypot(UU - lx, VV - ly)
        Lf *= smoothstep(fr * 0.6, fr * 1.6, dd)
    z = z + Lf
    ny = UU.shape[1]
    top = np.stack([UU.ravel(), VV.ravel(), z.ravel()], 1)
    # skirt: one extra row under each long edge at the table (z = -0.05)
    skl = np.stack([u, vl, np.full(nu, -0.05)], 1)
    skr = np.stack([u, vr, np.full(nu, -0.05)], 1)
    Vtx = np.vstack([top, skl, skr])
    idx = np.arange(nu * ny).reshape(nu, ny)
    F = [np.stack([idx[:-1, :-1].ravel(), idx[1:, :-1].ravel(), idx[1:, 1:].ravel(), idx[:-1, 1:].ravel()], 1)]
    il = nu * ny + np.arange(nu)
    ir = nu * ny + nu + np.arange(nu)
    # left skirt: between skirt row and the first top column (v = vl), facing -v
    F.append(np.stack([il[:-1], il[1:], idx[1:, 0], idx[:-1, 0]], 1))
    F.append(np.stack([idx[:-1, -1], idx[1:, -1], ir[1:], ir[:-1]], 1))
    F = np.vstack(F)
    ob = pb._mesh_from_arrays(name, Vtx, F, None, Vtx[:, :2].copy(), materials=[material])
    # recompute smooth normals consistently (the quads above are wound for +z up)
    ob.location = (center[0], center[1], 0.0)
    ob.rotation_euler = (0, 0, math.radians(angle_deg))
    bpy.context.view_layer.update()
    return ob


# ---------------------------------------------------------------------------------------------
# props: folded polishing cloth (care)
# ---------------------------------------------------------------------------------------------
def _box_round(x, y, z, hx, hy, hz, r):
    qx = np.abs(x) - hx + r
    qy = np.abs(y) - hy + r
    qz = np.abs(z) - hz + r
    out = np.sqrt(np.maximum(qx, 0) ** 2 + np.maximum(qy, 0) ** 2 + np.maximum(qz, 0) ** 2)
    return out + np.minimum(np.maximum(qx, np.maximum(qy, qz)), 0) - r


def folded_cloth_mesh(W=84.0, D=64.0, layer_t=1.2, corner_r=2.5, puff=0.35, wobble=0.35, seed=3,
                      res=0.14, dents=(), lumps=0.3, spring=0.6, mirror=False, stagger=1.2,
                      edge_wander=0.6, name='polish_cloth',
                      material=None):
    """A thick soft cloth quarter-folded into a W x D pad of 4 layers (height 4 * layer_t), in
    local coords: pad centred on the origin, bottom at z = 0.
      -Y side (front): the second fold, one clean rolled edge over the full height;
      +X side: the first fold, two stacked rolled edges (one per 2-layer half);
      -X and +Y sides: the cloth's own edges, 4 soft layers, slightly uneven.
    The top pillows up a little (puff) and the edges wander (wobble).  dents: [(x, y, depth,
    rx, ry)] local soft depressions (where a piece presses into the pile)."""
    t = layer_t
    H = 4 * t
    rng = np.random.default_rng(seed)
    # per-layer free-edge offsets (mm): layers never line up perfectly
    # lower layers stick out a little further than the ones above (no dark undercuts)
    off_mx = np.sort(rng.uniform(-stagger, stagger * 0.3, 4))
    off_py = np.sort(rng.uniform(-stagger, stagger * 0.3, 4))[::-1].copy()
    lk = rng.uniform(0.06, 0.16, 8)                    # per-layer edge wander (rad/mm, phase)
    lph = rng.uniform(0, 6.3, 8)
    wph = rng.uniform(0, 6.3, 8)

    zl = (np.arange(4) + 0.5) * t                  # layer mid-heights

    def rr2(px, pz, hx, hz, r):
        r = np.minimum(r, np.minimum(hx, hz))
        return pb._sd_round_rect(px, pz, hx, hz, r)

    def sdf(x, y, z):
        if mirror:                                     # first fold on -X, free edges on +X
            x = -x
        # gentle wandering of the edges
        xw = x - wobble * (np.sin(y * 0.07 + wph[0]) * 0.7 + np.sin(y * 0.23 + wph[1]) * 0.25)
        yw = y - wobble * (np.sin(x * 0.06 + wph[2]) * 0.7 + np.sin(x * 0.21 + wph[3]) * 0.25)
        # pillowing of the top: dome, soft lumps, folds springing up, dents
        ex = np.clip(1.0 - (xw / (W / 2)) ** 2, 0, 1)
        ey = np.clip(1.0 - (yw / (D / 2)) ** 2, 0, 1)
        pil = puff * (ex * ey) ** 0.6
        pil = pil + lumps * (np.sin(x * 0.19 + wph[4]) * np.sin(y * 0.23 + wph[5]) * 0.6 +
                             np.sin(x * 0.083 - y * 0.061 + wph[6]) * 0.4)
        pil = pil + spring * np.exp(-((yw + D / 2 - H / 2) / 8.0) ** 2)
        pil = pil + spring * 0.5 * np.exp(-((xw - W / 2 + H / 4) / 6.0) ** 2)
        for (dx, dy, dd, rx, ry) in dents:
            if mirror:
                dx = -dx
            q = ((x - dx) / rx) ** 2 + ((y - dy) / ry) ** 2
            pil = pil - dd * np.exp(-q)
        zt = z - pil * np.clip(z / H, 0, 1)            # domain warp: the top rises, bottom stays
        zc = zt - H / 2
        # layers' free edges are staggered a little (cloth never lines up perfectly)
        # stepped (with a narrow smooth blend at each seam, so the SDF stays continuous): each
        # layer ends on its own line
        # and each layer's edge wanders on its own (soft cloth, never ruler-straight)
        def lay_mx(i):
            return off_mx[i] + edge_wander * np.sin(yw * lk[i] + lph[i])

        def lay_py(i):
            return off_py[i] + edge_wander * np.sin(xw * lk[i + 4] + lph[i + 4])
        omx = lay_mx(0)
        opy = lay_py(0)
        for i in (1, 2, 3):
            w_ = smoothstep(i * t - 0.22 * t, i * t + 0.22 * t, zt)
            omx = omx + (lay_mx(i) - lay_mx(i - 1)) * w_
            opy = opy + (lay_py(i) - lay_py(i - 1)) * w_
        # The profiles run down to z = -zb (under the table): the cloth rests flat on the slate,
        # with no rounded underside lifting off it.
        zb = 0.6
        zc2 = zt - (H - zb) / 2
        hz2 = (H + zb) / 2
        # (y, z) profile: the clean second fold at -Y is one full roll on top (radius H/2),
        # pressed flat underneath; the free edges at +Y are soft (radius ~ half a layer)
        y0, y1 = -D / 2, D / 2 + opy
        cy, hy = (y0 + y1) / 2, (y1 - y0) / 2
        front = np.where(zt > H / 2, rr2(yw - cy, zc2, hy, hz2, H / 2 * 0.985),
                         rr2(yw - cy, zc2, hy, hz2, 0.4))
        back = rr2(yw - cy, zc2, hy, hz2, 0.55 * t)
        d_yz = np.where(yw < cy, front, back)
        # (x, z) profile: +X is the first fold, two stacked rolls (radius H/4, one per half);
        # -X shows the four free edges
        x0, x1 = -W / 2 + omx, W / 2
        cx, hx = (x0 + x1) / 2, (x1 - x0) / 2
        hb = (H / 2 + zb) / 2
        lower = np.where(zt > H / 4, rr2(xw - cx, zt - (H / 2 - zb) / 2, hx, hb, H / 4 * 0.97),
                         rr2(xw - cx, zt - (H / 2 - zb) / 2, hx, hb, 0.4))
        rl = pb._smin(lower, rr2(xw - cx, zt - 3 * H / 4, hx, H / 4, H / 4 * 0.97), 0.12)
        # fill the seam between the two rolls everywhere except at the fold itself (otherwise
        # its near-zero distance leaves a crease line across the other faces)
        xe = x1 - H / 4 - 0.15
        inner = rr2(xw - (x0 + xe) / 2, zc2, (xe - x0) / 2, hz2, 0.55 * t)
        rl = np.minimum(rl, inner)
        fr = rr2(xw - cx, zc2, hx, hz2, 0.55 * t)
        d_xz = np.where(xw > cx, rl, fr)
        d = pb._smax(d_yz, d_xz, 0.5)
        # grooves between the layers on the free sides (-X and +Y), stopping short of the folds
        gr = 0.30
        for zi in (t, 2 * t, 3 * t):
            # -X side: a tube along Y at the layer seam
            # (the groove fades out as the layers run into the clean roll at -Y)
            j = int(round(zi / t))
            ex_ = -W / 2 + np.maximum(lay_mx(j - 1), lay_mx(j))   # at the receding layer's edge
            tap = smoothstep(-D / 2 + 0.3 * H, -D / 2 + 3.0 * H, yw)
            g = np.sqrt((xw - ex_) ** 2 + (zt - zi) ** 2) - gr * tap - 0.02 * (tap - 1.0)
            d = pb._smax(d, -g, 0.18)
            # +Y side: a tube along X
            ey_ = D / 2 + np.minimum(lay_py(j - 1), lay_py(j))
            if abs(zi - 2 * t) > 1e-6:      # the outer seams fade into the first fold's rolls
                tap = 1.0 - smoothstep(W / 2 - 3.0 * H / 2, W / 2 - 0.2 * H, xw)
            else:                            # the middle seam runs on between the two rolls
                tap = 1.0
            g = np.sqrt((yw - ey_) ** 2 + (zt - zi) ** 2) - gr * tap + 0.02 * (1.0 - tap)
            d = pb._smax(d, -g, 0.18)
        # rounded plan corners (soft cloth corners)
        cr = corner_r
        qx = np.abs(xw - cx) - hx + cr
        qy = np.abs(yw - cy) - hy + cr
        dc = np.hypot(np.maximum(qx, 0), np.maximum(qy, 0)) + np.minimum(np.maximum(qx, qy), 0) - cr
        d = pb._smax(d, dc, 0.6)
        return d

    def build():
        m = stagger + edge_wander + wobble + 1.5       # free edges stick out by up to this
        bmin = (-W / 2 - m, -D / 2 - wobble - 1.5, -0.3)
        bmax = (W / 2 + wobble + 1.5, D / 2 + m, H + puff + lumps + spring + 1.0)
        if mirror:
            bmin, bmax = (-bmax[0], bmin[1], bmin[2]), (-bmin[0], bmax[1], bmax[2])
        V, F, N = pb.sdf_mesh_arrays(sdf, bmin, bmax, res)
        return dict(V=V, F=F, N=N, UV=V[:, :2].copy())

    key = ('stilllife_cloth', dict(W=W, D=D, t=layer_t, cr=corner_r, puff=puff, wob=wobble,
                                   seed=seed, lumps=lumps, spring=spring, mirror=mirror,
                                   stagger=stagger, ew=edge_wander,
                                   dents=[list(map(float, d)) for d in dents], src=SCRIPT_HASH), res)
    data = pb._cached(key, build)
    mats = [material] if material is not None else []
    ob = pb._mesh_from_arrays(name, data['V'], data['F'], data['N'], data['UV'], None, mats)
    return ob, sdf


def microfibre(seed=0.0, tone=1.0, name='charcoal_microfibre'):
    """Thick soft charcoal microfibre / suede-like polishing cloth: no visible weave, a dense
    velvety pile (strong soft sheen at grazing angles), soft mottling and faint nap streaks."""
    mat, nt, bsdf, nb = pb._new_mat(name)
    P = nb.mapping(pb._coords(nb, 'Object'), loc=(seed * 7.0, seed * 3.0, 0))
    base = tuple(v * tone for v in (0.0262, 0.0275, 0.0302))
    mott = nb.noise(P, scale=0.08, detail=3, rough=0.55)
    nap = nb.noise(nb.mapping(P, rot_deg=(0, 0, 28), scale=(0.25, 2.2, 1.0)), scale=0.6, detail=3, rough=0.6)
    pile = nb.noise(P, scale=6.0, detail=2, rough=0.6)
    fine = nb.noise(P, scale=22.0, detail=1, rough=0.5)
    f = nb.madd(nb.sub(mott, 0.5), 0.35, 1.0)
    f = nb.mul(f, nb.madd(nb.sub(nap, 0.5), 0.3, 1.0))
    f = nb.mul(f, nb.madd(nb.sub(pile, 0.5), 0.25, 1.0))
    nb.set(bsdf, 'Base Color', nb.mulc(base, f))
    nb.set(bsdf, 'Roughness', 1.0)
    nb.set(bsdf, 'Specular IOR Level', 0.0)
    nb.set(bsdf, 'Sheen Weight', 0.55)
    nb.set(bsdf, 'Sheen Roughness', 0.35)
    nb.set(bsdf, 'Sheen Tint', (0.62, 0.62, 0.64))
    clump = nb.noise(P, scale=2.6, detail=3, rough=0.65, dist=0.4)
    h = nb.madd(pile, 0.6, nb.mul(fine, 0.4))
    h = nb.madd(nap, 0.3, h)
    h = nb.madd(clump, 0.9, h)
    nb.set(bsdf, 'Normal', nb.bump(h, strength=1.0, distance=0.06))
    return mat


def cloth_fuzz(obj, sdf_local, density=6.0, length=(0.25, 0.6), radius=0.0045, seed=0,
               material=None, name='cloth_fuzz', exclude=()):
    """Short loose fibres standing off the cloth surface (hair curves, 3 points each), so the
    silhouette and the fold read soft.  density = fibres per mm^2 of surface.  exclude:
    [(x, y, r)] local discs left bare (under a ring)."""
    rng = np.random.default_rng(seed)
    me = obj.data
    nv = len(me.vertices)
    co = np.empty(nv * 3)
    me.vertices.foreach_get('co', co)
    co = co.reshape(-1, 3)
    # sample surface points from the polygons (area-weighted)
    npg = len(me.polygons)
    ctr = np.empty(npg * 3)
    me.polygons.foreach_get('center', ctr)
    ctr = ctr.reshape(-1, 3)
    area = np.empty(npg)
    me.polygons.foreach_get('area', area)
    nrm = np.empty(npg * 3)
    me.polygons.foreach_get('normal', nrm)
    nrm = nrm.reshape(-1, 3)
    keep = ctr[:, 2] > 0.05
    for (ex, ey, er) in exclude:
        keep &= np.hypot(ctr[:, 0] - ex, ctr[:, 1] - ey) > er
    ctr, area, nrm = ctr[keep], area[keep], nrm[keep]
    n = int(area.sum() * density)
    pick = rng.choice(len(ctr), size=n, p=area / area.sum())
    # jitter within ~ half a cell on the tangent plane
    P0 = ctr[pick] + rng.normal(0, 0.05, (n, 3))
    Nn = nrm[pick]
    rnd = rng.normal(0, 1, (n, 3))
    tang = rnd - (rnd * Nn).sum(1, keepdims=True) * Nn
    tang /= np.maximum(np.linalg.norm(tang, axis=1, keepdims=True), 1e-9)
    lean = rng.uniform(0.35, 1.2, n)[:, None]                 # fibres lean over, curl a little
    L = rng.uniform(*length, n)[:, None]
    d1 = Nn + tang * lean
    d1 /= np.linalg.norm(d1, axis=1, keepdims=True)
    P1 = P0 + d1 * L * 0.55
    d2 = d1 + tang * 0.6 + rng.normal(0, 0.25, (n, 3))
    d2 /= np.linalg.norm(d2, axis=1, keepdims=True)
    P2 = P1 + d2 * L * 0.45
    P0 = P0 - Nn * 0.03                                        # root inside the surface
    pts = np.stack([P0, P1, P2], 1).reshape(-1, 3)
    hc = bpy.data.hair_curves.new(name)
    hc.add_curves([3] * n)
    hc.position_data.foreach_set('vector', pts.astype(np.float32).ravel())
    rad = np.tile(np.array([radius, radius * 0.8, radius * 0.5], np.float32), n)
    try:
        hc.attributes['radius'].data.foreach_set('value', rad)
    except Exception:
        a = hc.attributes.new('radius', 'FLOAT', 'POINT')
        a.data.foreach_set('value', rad)
    if material is not None:
        hc.materials.append(material)
    ob = bpy.data.objects.new(name, hc)
    pb._link(ob)
    ob.matrix_world = obj.matrix_world.copy()
    pb._log('fuzz: %d fibres' % n)
    return ob


def fibre_material(tone=1.0, name='fibre'):
    """Loose cloth fibres: dark, matte (diffuse with a faint sheen), so they read as a soft
    velvety haze on the edges rather than bright specks of lint."""
    mat, nt, bsdf, nb = pb._new_mat(name)
    c = tuple(v * tone for v in (0.062, 0.062, 0.065))
    nb.set(bsdf, 'Base Color', c)
    nb.set(bsdf, 'Roughness', 1.0)
    nb.set(bsdf, 'Specular IOR Level', 0.0)
    nb.set(bsdf, 'Sheen Weight', 0.8)
    nb.set(bsdf, 'Sheen Roughness', 0.4)
    nb.set(bsdf, 'Sheen Tint', (0.75, 0.75, 0.77))
    return mat


# ---------------------------------------------------------------------------------------------
# props: necklace with a pooled coil (story)
# ---------------------------------------------------------------------------------------------
def necklace_coiled(center, rot, arm_left, arm_right, pool, chain_seed=0, variation=0.3,
                    ground_z=0.0, name='bellwoods', **_):
    """The Bellwoods face-up, chain threaded through the bail: the left arm runs out and into a
    loose pooled coil (end ring at the coil's centre), the right arm runs out to the lobster
    clasp lying loose on the surface.  arms in the bail frame (see pblib.necklace_flatlay)."""
    pend = pb.round_pendant(material=pb.raw_brass(variation), face_material=pb.polished_brass(variation))
    pend.rotation_euler = (0, 0, math.radians(rot))
    pend.location = (center[0], center[1], 0)
    bpy.context.view_layer.update()
    pb.settle(pend, ground_z)
    c, ax, r_in, r_out = pb.pendant_bail_frame(pend)
    ax = np.array(ax)
    ax[2] = 0
    ax /= np.linalg.norm(ax)
    yv = np.array([-ax[1], ax[0], 0.0])
    pc = np.array(c)
    if (pc[:2] - np.array(center)) @ yv[:2] < 0:
        yv = -yv

    def to_world(xy):
        return pc[:2] + ax[:2] * xy[0] + yv[:2] * xy[1]

    left = [to_world(p) for p in arm_left]
    right = [to_world(p) for p in arm_right]
    lead = left[-1]
    pcx = pool['center'][0]
    cw = pool.get('cw', False)
    lead_p = (2 * pcx - lead[0], lead[1]) if cw else tuple(lead)
    pp = pb.pool_path(center=pool['center'], r_outer=pool['r_outer'], r_inner=pool['r_inner'],
                      turns=pool['turns'], wobble=pool.get('wobble', 0.6), seed=pool.get('seed', 0),
                      z=ground_z, lead=lead_p)
    if cw:                                       # mirror about the coil's vertical axis: clockwise
        pp[:, 0] = 2 * pcx - pp[:, 0]
    coil = pp[::-1][:, :2]                       # inner end -> outer -> lead point
    pts = [p for p in coil[:-1]]
    pts += [p for p in reversed(left)]           # lead (far) -> near bail
    pts.append(pc[:2])
    pts += right
    pts = np.array(pts)
    pts3 = np.column_stack([pts, np.full(len(pts), ground_z)])
    dense = pb._resample(pts3, 0.4)
    z_hole_bottom = pc[2] - r_in
    d = np.linalg.norm(dense[:, :2] - pc[None, :2], axis=1)
    s = np.clip((d - 1.2) / 5.5, 0, 1)
    lift = (z_hole_bottom - ground_z) * (1 - s ** 2 * (3 - 2 * s))
    dense[:, 2] = ground_z + np.maximum(lift, 0)
    ch = pb.cable_chain(dense[::2], material=pb.raw_brass(variation + 0.2, brushed=0.6),
                        mode='surface', seed=chain_seed, clasp_end=True, ring_start=True,
                        name=name + '_chain')
    return dict(pendant=pend, chain=ch, bail_center=c, path=dense)


# ---------------------------------------------------------------------------------------------
# scenes
# ---------------------------------------------------------------------------------------------
def build_story(S):
    wn = S['walnut']
    pb.ground(oiled_walnut_n(rotation_deg=wn['rotation_deg'], seed=wn['seed'], tone=wn['tone'],
                             sat=wn['sat'], ring_scale=wn['ring_scale'], ring_dist=wn['ring_dist'],
                             ring_stretch=wn['ring_stretch']), size=wn['size'])
    ln = S['linen']
    strip = linen_strip(charcoal_linen_n(rotation_deg=ln['rotation_deg'], seed=ln['seed'],
                                         tone=ln['tone'], cool=ln['cool']), **ln)
    sg = S['signet']
    ring = pb.signet_ring(material=pb.raw_brass(sg['variation']),
                          face_material=pb.polished_brass(sg['variation']))
    pb.set_pose(ring, (sg['loc'][0], sg['loc'][1], 5.0), (0, 0, sg['rz']))
    rest_on_surfaces(ring, [strip], sink=sg['sink'])
    nk = necklace_coiled(**S['pendant'])
    return dict(ring=ring, strip=strip, necklace=nk, pieces=[ring, nk['pendant']])


def build_care(S):
    sl = S['slate']
    pb.ground(dark_slate_n(seed=sl['seed'], tone=sl['tone'], base=sl['base']), size=sl['size'])
    C = S['cloth']
    rg = S['ring']
    lx, ly = rg['local']
    # dent under the ring's shank: elongated along the ring axis (finger axis = ring local Y)
    a = math.radians(rg['rz'] - C['rz'])
    rx, ry = rg['dent_r']
    # express the dent ellipse axes in the cloth frame (approximate: rotate radii)
    dent_rx = math.hypot(rx * math.cos(a), ry * math.sin(a))
    dent_ry = math.hypot(rx * math.sin(a), ry * math.cos(a))
    dents = [(lx, ly, rg['dent'], dent_rx, dent_ry)]
    cloth, sdf = folded_cloth_mesh(W=C['W'], D=C['D'], layer_t=C['layer_t'], corner_r=C['corner_r'],
                                   puff=C['puff'], wobble=C['wobble'], seed=C['seed'], res=C['res'],
                                   dents=dents, lumps=C['lumps'], spring=C['spring'],
                                   mirror=C['mirror'], stagger=C['stagger'],
                                   edge_wander=C['edge_wander'],
                                   material=microfibre(seed=C['seed'], tone=C['tone']))
    cloth.location = (C['center'][0], C['center'][1], -C['sink'])
    cloth.rotation_euler = (0, 0, math.radians(C['rz']))
    bpy.context.view_layer.update()
    fuzz = None
    if C.get('fuzz'):
        fuzz = cloth_fuzz(cloth, sdf, density=C['fuzz_density'], length=tuple(C['fuzz_len']),
                          seed=C['seed'], material=fibre_material(C['tone']),
                          exclude=[(lx, ly, 3.0)])
    M = cloth.matrix_world
    wpos = M @ Vector((lx, ly, 0))
    ring = pb.signet_ring(material=pb.raw_brass(rg['variation']),
                          face_material=pb.polished_brass(rg['variation']))
    pb.set_pose(ring, (wpos.x, wpos.y, 20.0), (0, 0, rg['rz']))
    rest_on_surfaces(ring, [cloth], sink=rg['sink'])
    return dict(ring=ring, cloth=cloth, fuzz=fuzz, pieces=[ring])


BUILDERS = dict(story=build_story, care=build_care)


# ---------------------------------------------------------------------------------------------
# main
# ---------------------------------------------------------------------------------------------
def set_path(d, path, val):
    keys = path.split('.')
    for k in keys[:-1]:
        d = d[int(k)] if isinstance(d, list) else d[k]
    last = keys[-1]
    if isinstance(d, list):
        d[int(last)] = val
    else:
        d[last] = val


def run(name, args):
    S = copy.deepcopy(VARIANTS[name])
    for s in args.set or []:
        p, v = s.split('=', 1)
        if p.startswith(name + '.'):
            set_path(S, p[len(name) + 1:], ast.literal_eval(v))
    if args.final:
        W, H = S['final']
        spp = S['final_samples']
    else:
        W, H = S['draft']
        spp = S['draft_samples']
    if args.size:
        W, H = map(int, args.size.lower().split('x'))
    if args.samples:
        spp = args.samples
    seed = args.seed if args.seed is not None else S['seed']
    sc = pb.setup_scene(W, H, spp, seed=seed, white_balance_k=S['white_balance_k'], exposure=S['exposure'])
    t0 = time.time()
    built = BUILDERS[name](S)
    k = S['key']
    lights = pb.key_light(target=k['target'], azimuth_deg=k['azimuth_deg'], elevation_deg=k['elevation_deg'],
                          distance=k['distance'], size=tuple(k['size']), intensity=k['intensity'],
                          temperature=k['temperature'], spread_deg=k['spread_deg'], fill=k['fill'],
                          card_strength=k['card_strength'], env=k['env'],
                          camera_azimuth_deg=S['cam']['azimuth_deg'],
                          back_elevation_deg=k['back_elevation_deg'])
    for i, f in enumerate(S.get('flags', [])):
        flag('pb_flag_%d' % i, f['location'], f['size'], f['rotation_deg'])
    if k.get('band'):
        band_flags(k['target'], k['azimuth_deg'], **k['band'])
    cm = S['cam']
    cam_pos = Vector(cm['look_at']) + pb._sph(cm['azimuth_deg'], cm['elevation_deg'],
                                              pb.frame_distance(cm['frame_w'], 1.0, cm['focal_mm'], aspect=W / H))
    if S.get('scrim') and built.get('ring') is not None:
        face_scrim(built['ring'], cam_pos, **S['scrim'])
    aspect = W / H
    if args.topdown:
        cd = bpy.data.cameras.new('top')
        cd.type = 'ORTHO'
        cd.ortho_scale = args.topdown_scale
        ob = bpy.data.objects.new('top', cd)
        pb._link(ob)
        lk = S['cam']['look_at']
        ob.location = (lk[0], lk[1], 400.0)
        sc.camera = ob
    else:
        place_camera(S['cam'], aspect)
    if args.border:
        x0, y0, x1, y1 = map(float, args.border.split(','))
        sc.render.use_border = True
        sc.render.use_crop_to_border = True
        sc.render.border_min_x, sc.render.border_max_x = x0, x1
        sc.render.border_min_y, sc.render.border_max_y = 1 - y1, 1 - y0
    pb._log('set built in %.1f s' % (time.time() - t0))
    tag = args.tag or ''
    if args.topdown:
        tag += '_top'
    if args.final and not (args.test or args.border):
        raw = os.path.join(OUT, 'raw', S['out'] + '.png')
        pb.render(raw)
        pb.post_process(raw, os.path.join(OUT, S['out'] + '.jpg'), size=tuple(S['final']),
                        seed=seed, **S['post'])
    elif args.test or args.border or args.topdown:
        p = os.path.join(OUT, 'tests', S['out'] + ('-final' if args.final else '-draft') + tag + '.png')
        pb.render(p)
    else:
        raw = os.path.join(OUT, 'raw', S['out'] + '-draft.png')
        pb.render(raw)
        pb.post_process(raw, os.path.join(OUT, 'drafts', S['out'] + '-draft.jpg'), size=(W, H),
                        seed=seed, **S['post'])


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('names', nargs='+', choices=list(VARIANTS))
    ap.add_argument('--final', action='store_true')
    ap.add_argument('--samples', type=int)
    ap.add_argument('--size')
    ap.add_argument('--seed', type=int)
    ap.add_argument('--set', action='append')
    ap.add_argument('--test', action='store_true')
    ap.add_argument('--tag', default='')
    ap.add_argument('--border')
    ap.add_argument('--topdown', action='store_true')
    ap.add_argument('--topdown-scale', type=float, default=200.0)
    args = ap.parse_args()
    for n in args.names:
        run(n, args)
