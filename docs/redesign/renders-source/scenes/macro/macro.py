"""Parkdale Brass macro stand-in renders (scene group "macro"), version 2 (after the art-director
review of the v1 drafts; v1 is kept in dev/macro_v1_draft.py).

LABELLED STAND-INS FOR THE UNPUBLISHED PREVIEW ONLY.  Real photography replaces them.

Two close-ups, both of THE BROCKTON (a launch piece, D-44) in the two confirmed finishes:
  material  pb-standin-material-macro.jpg 2400x2400  homepage "A material with character"
            Extreme close-up (about 15 mm across) of the raw-brass Brockton: the satin, brushed
            shoulder sweeping up into the polished face plate and its eased edge, warm raking key,
            shallow depth of field, frame edges falling to near-black (royal green panel).
  finishes  pb-standin-finishes.jpg 2400x2400  Why Brass "Raw, coated and plated"
            A raw-brass and a chrome-plated Brockton side by side, close and low, on honed dark
            slate, one directional key from camera-left.

One shoot, one set of rules for both images:
  * One brass recipe (brass_satin for shank/shoulders, brass_face for the polished face plate:
    the same alloy colour, different surface finish).
  * Every light, fill and reflector card emits the same neutral daylight white, so an 18% grey
    card renders neutral (checked with --greycard); a slight warm grade (<= 150 K) is applied
    after neutral balance, as the photography brief allows.
  * One key from camera-left, one neutral fill opposite it about 2.75 stops under the key.
  * Tone mapping in numpy from the linear EXR (tonemap()): Khronos PBR Neutral's highlight
    shoulder WITHOUT its toe offset.  Khronos' toe subtracts the darkest channel in the shadows,
    which is what drove shadow brass to olive-mustard with blue = 0 in v1.

Usage:
  R=/tmp/claude-0/-home-user-parkdalebrass-revamp/e54d4393-a275-5163-bee1-b666adb65d3b/scratchpad/render
  $R/.venv/bin/python $R/scenes/macro/macro.py material            # draft (640 px)
  $R/.venv/bin/python $R/scenes/macro/macro.py material finishes   # both drafts
  $R/.venv/bin/python $R/scenes/macro/macro.py all --final         # full size, final samples
  options: --samples N  --size WxH  --seed N  --tag suffix  --test (write to out/macro/tests2/)
           --set material.cam.el=30   (override any setting; value is a Python literal)
           --zoom Z --crop x,y        (detail check: same aperture, zoomed crop)
           --greycard                 (add an 18% grey card in the key light for a WB check)
Outputs
  drafts:  out/macro/drafts/<name>-draft.png (+ -post.jpg)
  finals:  out/macro/final/<name>.jpg (+ .png master), linear EXR in out/macro/final/raw/
"""
import sys, os, math, argparse, time, ast, json

R = '/tmp/claude-0/-home-user-parkdalebrass-revamp/e54d4393-a275-5163-bee1-b666adb65d3b/scratchpad/render'
sys.path.insert(0, R)
import numpy as np
import bpy
from mathutils import Vector, Matrix
import pblib as pb

OUT = os.path.join(R, 'out', 'macro')

# shared look for the set (both images)
LOOK = dict(
    light_rgb=(1.0, 1.0, 1.0),     # neutral daylight white for key, fill, cards and env
    warm=1.0,                      # warm grade after neutral balance: 1.0 = about 150 K warmer
    fill_stops=-2.75,              # fill relative to the key (diffuse illuminance at the target)
)

VARIANTS = {
    'material': dict(
        name='pb-standin-material-macro', final=(2400, 2400), draft=(640, 640),
        final_samples=56, draft_samples=40,
        ring=dict(res=0.04, variation=0.37, face_variation=0.21, fillet=0.9, wt=12.4),
        brass=dict(roughness=0.28, aniso=0.4, brush=1.0, bump_distance=0.003, hair=6, handling=1),
        face=dict(roughness=0.12, scratches=1.0),
        ground=dict(kind='card', seed=3, tone=4.5),
        # camera: look-at point in the ring's LOCAL frame (mm; origin = bore centre, face +Z,
        # finger axis Y), world az/el of the camera (ring upright, turned by ring_rz),
        # frame_w = field width at the focus plane (mm), focus = local point or None (look-at)
        ring_rz=0.0,
        cam=dict(look=(-6.4, -1.5, 9.2), az=-35.0, el=22.0, frame_w=11.0, focal_mm=200.0,
                 fstop=80.0, roll_deg=0.0, focus=(-6.0, -1.5, 10.0), shift=(0.0, 0.0)),
        # key: feathered softbox placed relative to the camera's mirror direction at the look-at
        # point (d_az, d_el in degrees), so its soft reflection lies across the satin shoulder
        key=dict(mode='mirror', d_az=35.0, d_el=-5.0, distance=220.0, size=(160.0, 70.0), strength=9.0,
                 feather=(0.45, 0.45), feather_y=0.35, x_axis='h'),
        fill=dict(opposite=True, el=20.0, distance=300.0, size=(300.0, 300.0)),
        cards=dict(strength=0.15, env=0.12),
        # glossy-only gradient card in the face's mirror direction: a soft gradient on the polish
        scrim=dict(offset_deg=0.0, half_height_deg=5.0, width=300.0, distance=200.0, strength=0.6),
        tone=dict(exposure=0.0, warm=1.0, toe_t=0.035, toe_s=0.07),
        edge=dict(width=0.16, floor=0.5),
        post=dict(vignette=0.10, grain=0.004, focus=(0.5, 0.5)),
    ),
    'finishes': dict(
        name='pb-standin-finishes', final=(2400, 2400), draft=(640, 640),
        final_samples=96, draft_samples=40,
        ground=dict(kind='honed_slate', seed=2.0, tone=1.3),
        raw=dict(loc=(-14.0, 6.0), rz=-28.0, tilt=12.0, variation=0.13, face_variation=0.31),
        chrome=dict(loc=(14.0, -7.0), rz=-62.0, tilt=12.0, variation=0.2, face_variation=0.27),
        ring=dict(res=0.055, fillet=0.9, wt=12.4),
        brass=dict(roughness=0.28, aniso=0.4, brush=1.0, bump_distance=0.003, hair=5, handling=1),
        face=dict(roughness=0.12, scratches=0.4),
        sink=0.03,
        cam=dict(look_at=(0.0, 0.0, 11.0), frame_w=56.0, elevation_deg=28.0, azimuth_deg=0.0,
                 focal_mm=100.0, shift=(0.0, 0.0), focus='auto', max_blur_px=2.0,
                 fstop_range=(11.0, 64.0)),
        key=dict(az=-62.0, el=33.0, distance=450.0, size=(100.0, 140.0), intensity=1.0),
        fill=dict(az=118.0, el=22.0, distance=450.0, size=(400.0, 400.0), glossy=False),
        cards=dict(strength=2.5, env=1.6, back_el=40.0, top=dict(az=40.0, el=58.0, distance=300.0,
                                                    size=(320.0, 240.0), strength=2.2)),
        scrim=dict(offset_deg=0.0, half_height_deg=5.5, width=360.0, distance=200.0, strength=1.7,
                   power=1.5, floor=0.1),
        flag=True,
        tone=dict(exposure=0.0, warm=1.0, toe_t=0.035, toe_s=0.07),
        edge=None,
        post=dict(vignette=0.14, grain=0.004, focus=(0.5, 0.5)),
    ),
}


# =============================================================================================
# geometry: The Brockton with a filleted head (the v1 plate overhung narrower shoulders)
# =============================================================================================

def brockton_params(fillet=0.9, wt=12.4, tt=2.2):
    return dict(ri=9.1, a=5.5, b=6.5, ft=2.2, wb=3.0, tb=1.8, wt=wt, tt=tt, fillet=fillet,
                re=0.5, rb=0.35, v='macro-3')


def brockton_parts(p):
    """Component distances of the Brockton: returns f(x, y, z) -> (d_plate, d_shank, W, T, r)."""
    ri, a, b, ft = p['ri'], p['a'], p['b'], p['ft']
    ztop = ri + ft
    zp = ztop - ft

    def parts(x, y, z):
        rho = np.sqrt(x * x + z * z) + 1e-9
        c = z / rho
        t = np.clip((c + 1.0) * 0.5, 0, 1)
        sw = t ** 6
        st = (t * t * (3 - 2 * t)) ** 1.7
        W = p['wb'] + (p['wt'] - p['wb']) * sw
        T = p['tb'] + (p['tt'] - p['tb']) * st
        u = rho - ri - T / 2
        rr = np.minimum(0.62, 0.42 * T)
        d_sh = pb._sd_round_rect(u, y, T / 2, W / 2, rr)
        d_sh = pb._smax(d_sh, z - (ztop - 0.3), 0.3)
        # the face plate: oval prism zp..ztop, eased top edge re, softer bottom edge rb
        de = pb._sd_ellipse(x, y, a, b)
        zc = z - (zp + ztop) / 2
        r = np.where(zc > 0, p['re'], p['rb'])
        wx = de + r
        wy = np.abs(zc) - ft / 2 + r
        d_pl = np.hypot(np.maximum(wx, 0), np.maximum(wy, 0)) + np.minimum(np.maximum(wx, wy), 0) - r
        return d_pl, d_sh, W, T, rr
    return parts


def brockton_sdf(p):
    ri, ft = p['ri'], p['ft']
    ztop = ri + ft
    parts = brockton_parts(p)

    def sdf(x, y, z):
        d_pl, d_sh, _, _, _ = parts(x, y, z)
        rho = np.sqrt(x * x + z * z) + 1e-9
        # fillet: none in the eased top edge, full `fillet` from 1.4 mm under the face down
        kz = np.clip((ztop - 0.6 - z) / 0.8, 0.0, 1.0)
        kz = p['fillet'] * kz * kz * (3 - 2 * kz) + 1e-4
        hh = np.clip(0.5 + 0.5 * (d_sh - d_pl) / kz, 0.0, 1.0)
        d = d_sh + (d_pl - d_sh) * hh - kz * hh * (1.0 - hh)
        return pb._smax(d, ri - rho, 0.3)
    return sdf


def brush_cross(V, p):
    """Brushing 'across' coordinate (mm) for circumferential brushing: the perimeter coordinate of
    the band's rounded-rectangle profile, so grooves (its level sets) are circles around the ring
    axis everywhere: along the band on the outer face, concentric on the side faces and the face
    plate's front and back walls, continuous round the eased corners (V = y alone crossed those
    as a hatch or ribbing)."""
    x, y, z = V[:, 0], V[:, 1], V[:, 2]
    _, _, W, T, r = brockton_parts(p)(x, y, z)
    rho = np.sqrt(x * x + z * z)
    u = rho - p['ri'] - T / 2
    hx, hy = T / 2, W / 2
    cu, cy = hx - r, hy - r
    ay, sg = np.abs(y), np.where(y < 0, -1.0, 1.0)
    s = np.where(ay <= cy, ay,
                 np.where(u > cu, cy + r * np.arctan2(ay - cy, np.maximum(u - cu, 0.0)),
                          cy + r * np.pi / 2 + (cu - u)))
    return sg * s


def brockton(material=None, face_material=None, res=0.055, fillet=0.9, wt=12.4, tt=2.2, location=(0, 0, 0),
             rotation_deg=(0, 0, 0), name='brockton'):
    """The Brockton signet (same spec as pb.signet_ring: inner d 18.2, oval face 13 along the
    finger x 11, 2.2 mm face plate with 0.5 mm eased top edge, comfort-fit 3 x 1.8 mm shank),
    rebuilt so the head is one casting: the shoulders flare to `wt` mm at the top (the plate is
    13 mm long, so they sit just inside it), are a little slimmer at the top (`tt`) so they do not
    climb the plate's sides, and the plate's underside blends into them with a `fillet` mm
    concave fillet.  The top 0.6 mm (the eased edge) stays crisp.
    Materials: slot 1 (polished) = the whole face plate (face, eased edge and wall, split from the
    shoulders along the middle of the fillet), slot 0 (satin, brushed round the ring) = shank and
    shoulders.  UV: U = mm around the ring, V = brush_cross().
    Axis = local Y, face on +Z, origin = bore centre."""
    p = brockton_params(fillet, wt, tt)

    def build():
        ri, b = p['ri'], p['b']
        ztop = ri + p['ft']
        zp = ztop - p['ft']
        sdf = brockton_sdf(p)
        ext = max(b, p['wt'] / 2) + 0.6
        bmin = (-(ri + 3.5), -ext, -(ri + p['tb'] + 0.5))
        bmax = (ri + 3.5, ext, ztop + 0.4)
        V, F, N = pb.sdf_mesh_arrays(sdf, bmin, bmax, res)
        th = np.arctan2(V[:, 0], V[:, 2])
        UV = np.stack([th * ri, brush_cross(V, p)], 1)
        fc = V[F].mean(1)
        d_pl, d_sh, _, _, _ = brockton_parts(p)(fc[:, 0], fc[:, 1], fc[:, 2])
        rho = np.sqrt(fc[:, 0] ** 2 + fc[:, 2] ** 2)
        M = ((d_pl < d_sh) & (fc[:, 2] > zp + 0.15) & (rho > ri + 0.05)).astype(np.int32)
        return dict(V=V, F=F, N=N, UV=UV, M=M)

    data = pb._cached(('brockton_macro', p, res), build)
    mats = [material or brass_satin(0.1), face_material or brass_face(0.1)]
    ob = pb._finish(name, data, mats, location, rotation_deg)
    ob['pb_params'] = json.dumps(p)
    # per-vertex 'polish' (1 on the face plate, 0 on the shoulders; ~0.12 mm soft boundary)
    V = data['V']
    d_pl, d_sh, _, _, _ = brockton_parts(p)(V[:, 0], V[:, 1], V[:, 2])
    zp = p['ri']
    rho = np.sqrt(V[:, 0] ** 2 + V[:, 2] ** 2)
    q = np.clip((d_sh - d_pl) / 0.12 + 0.5, 0.0, 1.0)
    q = q * q * (3 - 2 * q)
    q *= np.clip((V[:, 2] - (zp + 0.1)) / 0.1, 0, 1) * np.clip((rho - p['ri'] - 0.03) / 0.05, 0, 1)
    at = ob.data.attributes.new('polish', 'FLOAT', 'POINT')
    at.data.foreach_set('value', q.astype(np.float32))
    return ob


def surface_frame(ob, local_guess):
    """Project a local point onto the Brockton surface; returns (world point, world normal,
    local point)."""
    sdf = brockton_sdf(json.loads(ob['pb_params']))
    q = np.array(local_guess, float)
    e = 1e-3
    for _ in range(20):
        d = float(sdf(*[np.array([c]) for c in q])[0])
        g = np.array([(float(sdf(*[np.array([q[j] + (e if j == i else 0)]) for j in range(3)])[0]) - d) / e
                      for i in range(3)])
        g /= max(np.linalg.norm(g), 1e-9)
        q = q - d * g
        if abs(d) < 1e-5:
            break
    M = ob.matrix_world
    n = (M.to_3x3() @ Vector(tuple(g))).normalized()
    return M @ Vector(tuple(q)), n, q


FACE_TOP = 9.1 + 2.2    # local z of the Brockton face


# =============================================================================================
# materials: one brass recipe for the set
# =============================================================================================

def _tone_drift(nb, P, base, s, tone_var=0.08):
    tone = nb.noise(nb.vm('ADD', P, (s, s * 0.7, s * 1.3)), scale=0.11, detail=2, rough=0.55, out='Color')
    t1, t2, t3 = nb.sep(tone)
    dark = tuple(c * f for c, f in zip(base, (0.86, 0.84, 0.80)))
    light = tuple(min(1.0, c * f) for c, f in zip(base, (1.035, 1.04, 1.05)))
    col = nb.mixc(nb.mul(nb.remap(t1, 0.35, 0.68, 0.0, 1.0), tone_var / 0.08 * 0.5), base, dark)
    col = nb.mixc(nb.mul(nb.remap(t2, 0.5, 0.75, 0.0, 1.0), tone_var / 0.08 * 0.35), col, light)
    return col, t3


def _line_family(nb, a, b, density, width, keep, seed, seg_scale=0.0, seg_lo=0.45, seg_hi=0.55):
    """Straight lines along `a`, one candidate per 1/density mm cell in `b`, each kept with
    probability `keep`, at a random offset inside its cell (so spacing is random, between about
    0.2/density and 1.8/density mm) with a random width (0.4..1.6 x width) and depth.
    seg_scale 0 = continuous lines.  Returns (mask 0..1, per-line depth 0..1)."""
    w = nb.mul(b, density)
    cell = nb.flo(w)
    f = nb.sub(w, cell)
    r1, r2, r3 = nb.sep(nb.white(nb.vec(cell, seed, 1.0), out='Color'))
    on = nb.gt(r1, 1.0 - keep)
    centre = nb.madd(r2, 0.8, 0.1)
    wid = nb.mul(width * density, nb.madd(r3, 1.2, 0.4))
    prof = nb.sub(1.0, nb.ss(nb.div(nb.ab(nb.sub(f, centre)), wid), 0.0, 1.0))
    m = nb.mul(prof, on)
    if seg_scale > 0:
        seg = nb.ss(nb.noise(nb.vec(nb.mul(a, seg_scale), nb.mul(cell, 7.13), seed + 0.5), scale=1.0, detail=0),
                    seg_lo, seg_hi)
        m = nb.mul(m, seg)
    return m, r3


def _segment(nb, u, v, u0, v0, ang_deg, length, width, taper=0.25):
    """Soft straight segment in (u, v) mm: centre (u0, v0), angle from +u, length, width (mm).
    Ends taper over `taper` of the length.  Returns a 0..1 mask."""
    ca, sa = math.cos(math.radians(ang_deg)), math.sin(math.radians(ang_deg))
    du = nb.sub(u, u0)
    dv = nb.sub(v, v0)
    along = nb.madd(du, ca, nb.mul(dv, sa))
    across = nb.sub(nb.mul(dv, ca), nb.mul(du, sa))
    prof = nb.sub(1.0, nb.ss(nb.div(nb.ab(across), width), 0.0, 1.0))
    ends = nb.ss(nb.sub(length / 2.0, nb.ab(along)), 0.0, length * taper)
    return nb.mul(prof, ends)


def brass_satin(variation=0.0, roughness=0.31, aniso=0.4, brush=1.0, bump_distance=0.0012,
                hair=5, handling=1, region=((-12.0, 12.0), (-6.0, 6.0)), base=None, name=None, into=None):
    """Raw brass, satin (the default finish): pblib's raw-brass colour and tonal drift, with
      * dead-straight continuous brushing grooves along UV U (two scales of anisotropic noise
        stretched > 1000:1, plus random-spaced lines 0.01-0.06 mm apart), shown through the
        normal and per-line roughness, not base colour (colour streaks +/- 1 %);
      * a low-frequency mask (features 2-4 mm, +/- 35 % depth) so the brushing is not uniform;
      * `hair` long isolated hairlines at 3-15 deg to the brushing and `handling` short handling
        scratches across it, placed inside `region` ((u0, u1), (v0, v1)) in UV mm;
      * anisotropy `aniso` with the tangent rotated 90 deg from the brushing: Cycles stretches a
        highlight along the tangent, and real grooves stretch it ACROSS the grooves.
    UV map 'UVMap': U = mm along the brushing, V = mm across."""
    base = base or pb.BRASS_RAW
    if into is None:
        mat, nt, bsdf, nb = pb._new_mat(name or 'brass_satin_%g' % variation)
    else:
        mat, nt, nb = into
        bsdf = nb.node('ShaderNodeBsdfPrincipled')
    bsdf.inputs['Metallic'].default_value = 1.0
    P = pb._coords(nb, 'Object')
    u, v, _ = nb.sep(pb._uv(nb))
    s = float(variation) * 17.123
    col, t3 = _tone_drift(nb, P, base, s)
    st = nb.noise(nb.vec(nb.mul(u, 0.01), nb.mul(v, 3.0), s + 2.0), scale=1.0, detail=1, rough=0.5)
    col = nb.mulc(col, nb.madd(nb.sub(st, 0.5), 0.02 * brush, 1.0))
    # grooves (no warp: straight along U)
    g_fine = nb.noise(nb.vec(nb.mul(u, 0.04), nb.mul(v, 60.0), s), scale=1.0, detail=2.0, rough=0.55)
    g_med = nb.noise(nb.vec(nb.mul(u, 0.01), nb.mul(v, 9.0), s + 4.0), scale=1.0, detail=1.0, rough=0.5)
    lines, ldep = _line_family(nb, u, v, density=28.0, width=0.0035, keep=0.55, seed=s + 3.0)
    lines2, _ = _line_family(nb, u, v, density=6.0, width=0.005, keep=0.5, seed=s + 7.0)
    mask = nb.noise(nb.vm('ADD', P, (s + 9.0, s, 0.0)), scale=0.33, detail=1.0, rough=0.5)
    mask = nb.remap(mask, 0.3, 0.7, 0.65, 1.35)
    h = nb.mul(nb.sub(g_fine, 0.5), 1.3)
    h = nb.madd(nb.sub(g_med, 0.5), 0.6, h)
    h = nb.madd(nb.mul(lines, ldep), -1.2, h)
    h = nb.madd(lines2, -0.45, h)
    # side faces (normal along the ring axis, object Y) are finished smoother than the outer face
    geo = nb.node('ShaderNodeNewGeometry')
    vt = nb.node('ShaderNodeVectorTransform', {'vector_type': 'NORMAL', 'convert_from': 'WORLD',
                                               'convert_to': 'OBJECT'})
    nb.L.new(geo.outputs['Normal'], vt.inputs[0])
    ny = nb.ab(nb.sep(vt.outputs[0])[1])
    side = nb.sub(1.0, nb.mul(nb.ss(ny, 0.45, 0.85), 0.75))
    h = nb.mul(h, nb.mul(nb.mul(mask, brush), side))
    rr = nb.madd(nb.sub(t3, 0.5), 0.05, roughness)
    rr = nb.madd(nb.mul(lines, 0.04), brush, rr)
    rr = nb.madd(nb.mul(lines2, 0.05), brush, rr)
    # isolated long hairlines and short handling scratches (seeded layout in UV mm)
    rng = np.random.RandomState(int(variation * 1000) + 11)
    (u0, u1), (v0, v1) = region
    marks = None
    for i in range(int(hair)):
        ang = rng.uniform(3.0, 15.0) * rng.choice([-1, 1])
        m = _segment(nb, u, v, rng.uniform(u0, u1), rng.uniform(v0, v1), ang, rng.uniform(5.0, 12.0),
                     rng.uniform(0.006, 0.011))
        marks = m if marks is None else nb.mx(marks, m)
    for i in range(int(handling)):
        ang = rng.uniform(65.0, 115.0)
        m = _segment(nb, u, v, rng.uniform(u0, u1), rng.uniform(v0, v1), ang, rng.uniform(1.2, 2.6),
                     rng.uniform(0.005, 0.008), taper=0.35)
        marks = m if marks is None else nb.mx(marks, nb.mul(m, 0.8))
    if marks is not None:
        h = nb.madd(marks, -1.4, h)
        rr = nb.madd(marks, 0.035, rr)
    nb.set(bsdf, 'Roughness', nb.clamp01(rr))
    nb.set(bsdf, 'Base Color', col)
    tg = nb.node('ShaderNodeTangent', {'direction_type': 'UV_MAP', 'uv_map': 'UVMap'})
    nb.set(bsdf, 'Anisotropic', aniso)
    nb.set(bsdf, 'Anisotropic Rotation', 0.25)
    nb.set(bsdf, 'Tangent', tg.outputs['Tangent'])
    nb.set(bsdf, 'Normal', nb.bump(h, strength=1.0, distance=bump_distance))
    return mat if into is None else bsdf


def brass_face(variation=0.0, roughness=0.12, scratches=1.0, base=None, name=None, into=None):
    """The polished face plate: the same alloy colour as brass_satin, smoother (roughness ~0.12),
    a faint polishing haze and sparse, faint micro-scratches at random angles (object XY = the
    face plane).  Plain: nothing that could read as engraving."""
    base = base or pb.BRASS_RAW
    if into is None:
        mat, nt, bsdf, nb = pb._new_mat(name or 'brass_face_%g' % variation)
    else:
        mat, nt, nb = into
        bsdf = nb.node('ShaderNodeBsdfPrincipled')
    bsdf.inputs['Metallic'].default_value = 1.0
    P = pb._coords(nb, 'Object')
    x, y, _ = nb.sep(P)
    s = float(variation) * 17.123 + 0.5
    col, t3 = _tone_drift(nb, P, base, s, tone_var=0.05)
    nb.set(bsdf, 'Base Color', col)
    haze = nb.noise(nb.vm('ADD', P, (s, 0, 0)), scale=2.5, detail=2, rough=0.5)
    rr = nb.madd(nb.sub(t3, 0.5), 0.03, roughness)
    rr = nb.madd(nb.sub(haze, 0.5), 0.03, rr)
    h = nb.mul(nb.sub(nb.noise(P, scale=12.0, detail=2, rough=0.6), 0.5), 0.15)
    if scratches > 0:
        sc_all = None
        for k, (ang, dens) in enumerate(((23.0, 1.4), (-38.0, 1.1), (71.0, 0.9), (128.0, 0.8))):
            q = nb.mapping(nb.vec(x, y, 0.0), rot_deg=(0, 0, ang + 17.0 * variation))
            qa, qb, _ = nb.sep(q)
            ln, dep = _line_family(nb, qa, qb, density=dens, width=0.0035, keep=0.35, seed=s + 11.0 + k * 3.7,
                                   seg_scale=0.45, seg_lo=0.5, seg_hi=0.56)
            ln = nb.mul(ln, nb.madd(dep, 0.6, 0.4))
            sc_all = ln if sc_all is None else nb.mx(sc_all, ln)
        clus = nb.ss(nb.noise(nb.vm('ADD', P, (s + 5.0, 0, 0)), scale=0.3, detail=1), 0.4, 0.62)
        sc_all = nb.mul(nb.mul(sc_all, clus), scratches)
        h = nb.madd(sc_all, -1.0, h)
        rr = nb.madd(sc_all, 0.05, rr)
    nb.set(bsdf, 'Roughness', nb.clamp01(rr))
    nb.set(bsdf, 'Normal', nb.bump(h, strength=1.0, distance=0.0008))
    return mat if into is None else bsdf


def brass_signet(satin, face, name='brass_signet'):
    """The raw-brass Brockton as ONE material: brass_satin (shank, shoulders) and brass_face (the
    face plate) mixed by the mesh's per-vertex 'polish' attribute, so the polished plate meets the
    satin shoulders along a smooth ~0.1 mm line instead of a stair-stepped face boundary."""
    mat, nt, bsdf0, nb = pb._new_mat(name)
    out = nt.nodes.get('Material Output')
    nt.nodes.remove(bsdf0)
    b_s = brass_satin(**satin, into=(mat, nt, nb))
    b_f = brass_face(**face, into=(mat, nt, nb))
    at = nb.node('ShaderNodeAttribute', {'attribute_name': 'polish', 'attribute_type': 'GEOMETRY'})
    mx = nb.node('ShaderNodeMixShader')
    nb.L.new(at.outputs['Fac'], mx.inputs[0])
    nb.L.new(b_s.outputs[0], mx.inputs[1])
    nb.L.new(b_f.outputs[0], mx.inputs[2])
    nb.L.new(mx.outputs[0], out.inputs['Surface'])
    return mat


def chrome_mat(variation=0.0, roughness=0.045):
    """Chrome plate over the brass (finishes scene only): pblib's CHROME colour (bright, slightly
    cool), near mirror, with only a slow +/- 0.01 roughness drift and no bump.  (pblib's chrome
    carries micro-grain and scratch bump that jagged sharp reflected edges inside the bore.)"""
    mat, nt, bsdf, nb = pb._new_mat('chrome_plate_%g' % variation)
    bsdf.inputs['Metallic'].default_value = 1.0
    bsdf.inputs['Base Color'].default_value = (*pb.CHROME, 1.0)
    P = pb._coords(nb, 'Object')
    n = nb.noise(nb.vm('ADD', P, (variation * 13.0, 0, 0)), scale=0.15, detail=1, rough=0.5)
    nb.set(bsdf, 'Roughness', nb.madd(nb.sub(n, 0.5), 0.02, roughness))
    return mat


def honed_slate(seed=0.0, tone=1.0):
    """Honed dark slate, neutral to faintly warm (sits with onyx #121211 / raised black #1B1A18),
    matte: roughness ~0.78, low specular (IOR level 0.18), so the rings throw no glossy pools.
    Mineral speckle and mottle at 0.2-2 mm and rare pale flecks.  The variation is +/- 14 % rather
    than +/- 5 %: at this tone (sRGB ~20) +/- 5 % is about one 8-bit level and does not show.
    No specular: even a low sheen mirrored the glossy-only cards and env at grazing angles and lit
    the far slate brighter than the near (the v1 problem)."""
    mat, nt, bsdf, nb = pb._new_mat('honed_slate_v2')
    P = nb.mapping(pb._coords(nb, 'Object'), loc=(seed * 9.0, seed * 4.0, 0))
    base = tuple(c * tone for c in (0.0215, 0.0208, 0.0200))
    cloud = nb.noise(nb.mapping(P, rot_deg=(0, 0, 18), scale=(0.4, 1.0, 1.0)), scale=0.04, detail=3, rough=0.55)
    mott = nb.noise(nb.vm('ADD', P, (3.0, 7.0, 0)), scale=0.6, detail=3, rough=0.6)     # ~1-2 mm
    speck = nb.noise(P, scale=4.0, detail=2, rough=0.6)                                 # ~0.2-0.3 mm
    # rare pale mineral flecks: round soft dots (Voronoi points), not grid cells (those read as squares)
    vor = nb.node('ShaderNodeTexVoronoi', {'feature': 'F1', 'voronoi_dimensions': '2D'})
    nb.set(vor, 'Vector', P)
    nb.set(vor, 'Scale', 3.0)
    vd = vor.outputs['Distance']
    vc = nb.sep(vor.outputs['Color'])[0]
    pale = nb.mul(nb.sub(1.0, nb.ss(vd, 0.08, 0.2)), nb.ss(vc, 0.93, 0.97))
    f = nb.madd(nb.sub(cloud, 0.5), 0.4, 1.0)
    f = nb.mul(f, nb.madd(nb.sub(mott, 0.5), 0.4, 1.0))
    f = nb.mul(f, nb.madd(nb.sub(speck, 0.5), 0.4, 1.0))
    f = nb.madd(pale, 1.2, f)
    col = nb.mulc(base, f)
    nb.set(bsdf, 'Base Color', col)
    rr = nb.madd(nb.sub(mott, 0.5), 0.2, 0.82)
    rr = nb.madd(nb.sub(speck, 0.5), 0.15, rr)
    nb.set(bsdf, 'Roughness', nb.clamp01(rr))
    nb.set(bsdf, 'Specular IOR Level', 0.0)
    h = nb.madd(speck, 0.4, nb.mul(mott, 0.6))
    nb.set(bsdf, 'Normal', nb.bump(h, strength=1.0, distance=0.004))
    return mat


def make_ground(g, size=(600.0, 600.0)):
    k = g.get('kind', 'card')
    if k == 'honed_slate':
        m = honed_slate(seed=g.get('seed', 0), tone=g.get('tone', 1.0))
    elif k == 'card':
        m = pb.matte_black_card(seed=g.get('seed', 0), tone=g.get('tone', 1.0))
    else:
        raise ValueError(k)
    return pb.ground(m, size=size)


# =============================================================================================
# lights: everything neutral white
# =============================================================================================

def whiten(nt):
    """Replace every Blackbody colour in a node tree with the set's neutral light colour."""
    for nd in list(nt.nodes):
        if nd.bl_idname == 'ShaderNodeBlackbody':
            for ln in list(nt.links):
                if ln.from_node == nd:
                    sock = ln.to_socket
                    nt.links.remove(ln)
                    sock.default_value = (*LOOK['light_rgb'], 1.0)


def neutral_light(ob):
    ld = ob.data
    ld.use_temperature = False
    ld.color = LOOK['light_rgb']
    return ob


def aim_light(ob, target, x_hint):
    """Point -Z at target, local X along x_hint."""
    z = (ob.location - Vector(target)).normalized()
    x = Vector(x_hint) - z * Vector(x_hint).dot(z)
    if x.length < 1e-6:
        x = Vector((1, 0, 0)) - z * z.x
    x.normalize()
    y = z.cross(x)
    ob.rotation_euler = Matrix((x, y, z)).transposed().to_euler()
    bpy.context.view_layer.update()


def softbox(name, target, direction, distance, size, strength, x_axis, feather=(0.35, 0.35),
            feather_y=0.15):
    """Feathered softbox: an emissive plane (lights the set, shows in reflections, invisible to
    the camera) whose emission falls smoothly to zero at its edges.  Strength = emission at the
    centre.  Neutral white."""
    sx, sy = size
    V = np.array([[-sx / 2, -sy / 2, 0], [sx / 2, -sy / 2, 0], [sx / 2, sy / 2, 0], [-sx / 2, sy / 2, 0]], float)
    UV = np.array([[0, 0], [1, 0], [1, 1], [0, 1]], float)
    mat, nt, bsdf, nb = pb._new_mat(name + '_mat')
    out = nt.nodes.get('Material Output')
    nt.nodes.remove(bsdf)
    em = nb.node('ShaderNodeEmission')
    nb.set(em, 'Color', LOOK['light_rgb'])
    uu, vv, _ = nb.sep(pb._uv(nb))
    fx0, fx1 = feather
    gx = nb.mul(nb.ss(uu, 0.0, max(fx0, 1e-3)), nb.ss(nb.sub(1.0, uu), 0.0, max(fx1, 1e-3)))
    gy = nb.mul(nb.ss(vv, 0.0, max(feather_y, 1e-3)), nb.ss(nb.sub(1.0, vv), 0.0, max(feather_y, 1e-3)))
    nb.set(em, 'Strength', nb.mul(nb.mul(gx, gy), strength))
    nb.L.new(em.outputs[0], out.inputs['Surface'])
    ob = pb._mesh_from_arrays(name, V, np.array([[0, 1, 2, 3]]), None, UV, materials=[mat])
    ob.location = Vector(target) + Vector(direction).normalized() * distance
    aim_light(ob, target, x_axis)
    ob.visible_camera = False
    return ob


def sph(az, el):
    return Vector(tuple(pb._sph(az, el, 1.0)))


def key_area(target, az, el, distance, size, intensity, x_hint=None):
    """Directional key: pblib area light (intensity 1 = white card at target reads 1.0), neutral."""
    ob = pb.area_light('macro_key', tuple(target), az, el, distance, size, intensity, 5000.0, 180.0)
    neutral_light(ob)
    if x_hint is not None:
        aim_light(ob, target, x_hint)
    return ob


def fill_light(target, f, key_intensity):
    """Neutral fill opposite the key, LOOK['fill_stops'] under it.  glossy=True: visible in
    reflections like a real bounce card (macro); False keeps a low fill out of the slate's sheen."""
    inten = key_intensity * 2.0 ** LOOK['fill_stops']
    ob = pb.area_light('macro_fill', tuple(target), f['az'], f['el'], f['distance'], f['size'], inten,
                       5000.0, 180.0, glossy_visible=f.get('glossy', True))
    return neutral_light(ob)


def glossy_cards(target, key_az, strength, camera_az=0.0, back_el=20.0, distance=300.0):
    cards = pb.reflector_cards(tuple(target), key_azimuth_deg=key_az, strength=strength,
                               distance=distance, camera_azimuth_deg=camera_az,
                               back_elevation_deg=back_el)
    for c in cards:
        whiten(c.active_material.node_tree)
    return cards


def glossy_card(name, target, az, el, distance, size, strength, axis='V', power=None, floor=0.0):
    """pblib reflector card (glossy-only: invisible to camera and diffuse light, no shadow), neutral
    white; power None = soft strip, a number = ramp 0..1 along `axis` with a `floor`."""
    c = pb.reflector_card(name, tuple(target), az, el, distance, size, strength, axis=axis, power=power)
    if floor > 0 and power is not None:
        c.data.materials[0] = pb._card_material(name + '_mat2', strength, 5000.0, axis, power, floor)
    whiten(c.active_material.node_tree)
    return c


def env(strength, camera_az=0.0, key_az=-62.0):
    w = pb.studio_env(strength, camera_azimuth_deg=camera_az, key_azimuth_deg=key_az)
    whiten(w.node_tree)
    return w


# =============================================================================================
# render + tone mapping (linear EXR -> numpy -> sRGB 8-bit PNG)
# =============================================================================================

def render_exr(path):
    sc = bpy.context.scene
    s = sc.render.image_settings
    s.file_format = 'OPEN_EXR'
    s.color_mode = 'RGB'
    s.color_depth = '32'
    s.exr_codec = 'ZIP'
    path = os.path.abspath(path)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    sc.render.filepath = path
    t = time.time()
    bpy.ops.render.render(write_still=True)
    dt = time.time() - t
    mp = sc.render.resolution_x * sc.render.resolution_y / 1e6
    print('[macro] rendered %s %dx%d %d spp %.1f s (%.1f s/MP)' % (
        os.path.basename(path), sc.render.resolution_x, sc.render.resolution_y, sc.cycles.samples, dt, dt / mp))
    return dt


def load_exr(path):
    img = bpy.data.images.load(path, check_existing=False)
    w, h = img.size
    a = np.empty(w * h * 4, np.float32)
    img.pixels.foreach_get(a)
    bpy.data.images.remove(img)
    return a.reshape(h, w, 4)[::-1, :, :3].astype(np.float64)


def warm_gains(warm):
    """Warm grade: warm=1.0 is about 150 K warmer than neutral at ~5300 K (B/R -4.5 %)."""
    return np.array([1.0 + 0.02 * warm, 1.0, 1.0 - 0.025 * warm])


def tonemap(lin, exposure=0.0, warm=1.0, edge=None, start=0.76, desat=0.15, toe_t=0.035, toe_s=0.07):
    """Scene-linear -> display sRGB (0..1).  Exposure (stops), warm grade, optional edge falloff
    (linear light), then Khronos PBR Neutral with a soft toe: Khronos subtracts
    offset(x_min) = x_min - 6.25 x_min^2 (x_min < 0.08) else 0.04 from every channel, which in
    shadows removes nearly all of the darkest channel (shadow brass -> olive with blue = 0).  Here
    offset = toe_t * (1 - exp(-x_min / toe_s)): the same ~0.035 lift of contrast in mid-tones and
    highlights, but in shadows at most ~70 % of the darkest channel, so dark brass stays a warm
    brown with its blue channel.  Then Khronos' highlight shoulder (peak above `start` compressed
    toward 1 and gently desaturated) and the sRGB curve."""
    x = lin * (2.0 ** exposure) * warm_gains(warm)
    if edge:
        h, w = x.shape[:2]

        def ramp(n):
            q = (np.arange(n) + 0.5) / n
            d = np.minimum(q, 1.0 - q) / edge['width']
            t = np.clip(d, 0.0, 1.0)
            return edge['floor'] + (1.0 - edge['floor']) * t * t * (3 - 2 * t)
        x = x * (ramp(h)[:, None] * ramp(w)[None, :])[..., None]
    x = np.maximum(x, 0.0)
    if toe_t > 0:
        xm = x.min(-1, keepdims=True)
        x = x - toe_t * (1.0 - np.exp(-xm / toe_s))
    peak = x.max(-1, keepdims=True)
    d = 1.0 - start
    newp = 1.0 - d * d / (peak + d - start)
    comp = peak > start
    y = np.where(comp, x * newp / np.maximum(peak, 1e-9), x)
    g = 1.0 - 1.0 / (desat * (peak - newp) + 1.0)
    y = np.where(comp, y * (1 - g) + newp * g, y)
    y = np.clip(y, 0.0, 1.0)
    return np.where(y <= 0.0031308, y * 12.92, 1.055 * np.power(y, 1 / 2.4) - 0.055)


def to8(a, seed=0):
    rng = np.random.default_rng(seed)
    q = a * 255.0 + rng.uniform(-0.5, 0.5, a.shape[:2])[..., None]
    return np.clip(np.round(q), 0, 255).astype(np.uint8)


def write_png(a8, path):
    from PIL import Image
    os.makedirs(os.path.dirname(path), exist_ok=True)
    Image.fromarray(a8, 'RGB').save(path)
    return path


# =============================================================================================
# scene builders
# =============================================================================================

def ring_matrix(loc, rz, tilt=0.0, sink=0.0):
    """Upright ring turned by rz (deg) about Z, then tipped `tilt` deg toward the camera (-Y)."""
    M = Matrix.Rotation(math.radians(tilt), 4, 'X') @ Matrix.Rotation(math.radians(rz), 4, 'Z')
    return M


def place_ring(ob, loc, rz, tilt, sink):
    ob.matrix_world = Matrix.Translation(Vector((loc[0], loc[1], 0.0))) @ ring_matrix(loc, rz, tilt)
    bpy.context.view_layer.update()
    pb.rest_on_ground(ob, sink=sink)
    bpy.context.view_layer.update()


def greycard(target, normal_toward, size=6.0):
    """18% grey diffuse card (linear albedo 0.18) facing `normal_toward`, for a WB check."""
    mat, nt, bsdf, nb = pb._new_mat('greycard')
    bsdf.inputs['Base Color'].default_value = (0.18, 0.18, 0.18, 1)
    bsdf.inputs['Roughness'].default_value = 0.9
    bsdf.inputs['Specular IOR Level'].default_value = 0.0
    V = np.array([[-size / 2, -size / 2, 0], [size / 2, -size / 2, 0], [size / 2, size / 2, 0], [-size / 2, size / 2, 0]])
    ob = pb._mesh_from_arrays('greycard', V, np.array([[0, 1, 2, 3]]), None,
                              np.array([[0, 0], [1, 0], [1, 1], [0, 1]], float), materials=[mat])
    ob.location = Vector(target)
    ob.rotation_euler = (Vector(normal_toward) - Vector(target)).to_track_quat('Z', 'Y').to_euler()
    return ob


def build_material(v, w, h, samples, seed, grey=False):
    pb.setup_scene(w, h, samples, seed=seed, white_balance_k=None)
    sc = bpy.context.scene
    sc.view_settings.view_transform = 'Standard'
    make_ground(v['ground'])
    rg, b, f = v['ring'], v['brass'], v['face']
    # UV region for the hairlines/handling marks: the outer face of the shoulder on the camera
    # side (U = mm around the ring from the top, V = brush_cross ~ mm across the band)
    mat = brass_signet(dict(variation=rg['variation'], roughness=b['roughness'], aniso=b['aniso'],
                            brush=b['brush'], bump_distance=b['bump_distance'], hair=b['hair'],
                            handling=b['handling'], region=((-7.0, -2.0), (-2.2, 1.0))),
                       dict(variation=rg['face_variation'], roughness=f['roughness'], scratches=f['scratches']))
    ring = brockton(mat, mat, res=rg['res'], fillet=rg['fillet'], wt=rg['wt'], name='brockton_raw')
    place_ring(ring, (0, 0), v['ring_rz'], 0.0, 0.25)
    c = v['cam']
    look, nrm, _ = surface_frame(ring, c['look'])
    cdir = sph(c['az'], c['el'])
    dist = c['frame_w'] * c['focal_mm'] / 36.0
    cam = pb.camera(look_at=tuple(look), distance=dist, elevation_deg=c['el'], azimuth_deg=c['az'],
                    focal_mm=c['focal_mm'], fstop=c['fstop'], roll_deg=c['roll_deg'], shift=c['shift'])
    bpy.context.view_layer.update()
    if c.get('focus') is not None:
        fp = surface_frame(ring, c['focus'])[0]
        fwd = (cam.matrix_world.to_3x3() @ Vector((0, 0, -1))).normalized()
        cam.data.dof.focus_distance = (fp - cam.location).dot(fwd)
        from bpy_extras.object_utils import world_to_camera_view
        q = world_to_camera_view(bpy.context.scene, cam, fp)
        q2 = world_to_camera_view(bpy.context.scene, cam, look)
        print('[macro] focus point at image (%.3f, %.3f), look at (%.3f, %.3f) (x, y from top-left)'
              % (q.x, 1 - q.y, q2.x, 1 - q2.y))
    k = v['key']
    if k.get('mode') == 'mirror':
        # key placed relative to the camera's mirror direction at the look-at point
        r = 2 * nrm.dot(cdir) * nrm - cdir
        raz = math.degrees(math.atan2(r.x, -r.y))
        rel = math.degrees(math.asin(max(-1.0, min(1.0, r.z))))
        kaz, kel = raz + k['d_az'], rel + k['d_el']
        print('[macro] normal %s, mirror az/el %.1f/%.1f -> key %.1f/%.1f' % (
            tuple(round(x, 2) for x in nrm), raz, rel, kaz, kel))
    else:
        kaz, kel = k['az'], k['el']
    kdir = sph(kaz, kel)
    xh = Vector((0, 0, 1)).cross(kdir) if k.get('x_axis') == 'h' else Vector((0, 0, 1))
    softbox('macro_key', look, kdir, k['distance'], k['size'], k['strength'], xh,
            feather=k['feather'], feather_y=k['feather_y'])
    # fill: diffuse illuminance LOOK['fill_stops'] under the key's
    fe = softbox_illuminance(k)
    fl = dict(v['fill'])
    if fl.get('opposite'):
        fl['az'], fl['el'] = kaz + 180.0, fl['el']
    fill_light(look, fl, fe)
    cd = v['cards']
    if cd['strength'] > 0:
        glossy_cards(look, kaz, cd['strength'], camera_az=c['az'], back_el=max(2.0, c['el'] - 10.0))
    if cd['env'] > 0:
        env(cd['env'], camera_az=c['az'], key_az=kaz)
    if v.get('scrim'):
        face_scrim([ring], cam, v['scrim'])
    if grey:
        greycard(look + cdir * 4.0 + Vector((0, 0, 3.0)), look + kdir * 100 + cdir * 100, size=4.0)
    print('[macro] material: look %s, cam dist %.1f mm, key illum %.3f, fill %.3f' % (
        tuple(round(x, 2) for x in look), dist, fe, fe * 2.0 ** LOOK['fill_stops']))
    return cam


def softbox_illuminance(k):
    """Approximate illuminance (as pblib 'intensity': white card reads this) of a softbox at its
    target: radiance L = strength/pi, E = L * solid angle * mean feather gain; white card
    (albedo 1) reads E/pi."""
    sx, sy = k['size']
    fx = 1.0 - 0.5 * sum(k['feather'])     # mean of the smoothstep feathers ~ 1 - feather/2 each side
    fy = 1.0 - k['feather_y']
    omega = sx * sy / k['distance'] ** 2
    L = k['strength'] / math.pi
    return L * omega * fx * fy / math.pi


def face_scrim(rings, cam, sc):
    """Glossy-only soft gradient card centred (plus offset) on the mean mirror direction of the
    (tilted) signet faces, so each face shows a top-to-bottom gradient."""
    ms, fcs = [], []
    for ring in rings:
        n = (ring.matrix_world.to_3x3() @ Vector((0, 0, 1))).normalized()
        fc = ring.matrix_world @ Vector((0, 0, FACE_TOP))
        d = (fc - cam.location).normalized()
        ms.append(d - 2 * d.dot(n) * n)
        fcs.append(fc)
    m = sum(ms, Vector()).normalized()
    fc = sum(fcs, Vector()) / len(fcs)
    el = math.degrees(math.asin(m.z))
    az = math.degrees(math.atan2(m.x, -m.y))
    D = sc['distance']
    hh = 2 * D * math.tan(math.radians(sc['half_height_deg']))
    card = glossy_card('finishes_scrim', fc, az, el + sc['offset_deg'], D, (sc['width'], hh),
                       sc['strength'], axis='V', power=sc.get('power', 1.4), floor=sc.get('floor', 0.0))
    print('[macro] face mirror el %.1f az %.1f -> scrim at el %.1f' % (el, az, el + sc['offset_deg']))
    return card


def black_flag(a, b, height=40.0, width=26.0):
    """Off-camera black flag between two rings (visible to glossy rays only): stops each ring
    mirroring the other, as a black card between pieces would on set."""
    mat, nt, bsdf, nb = pb._new_mat('flag')
    bsdf.inputs['Base Color'].default_value = (0.004, 0.004, 0.004, 1)
    bsdf.inputs['Roughness'].default_value = 0.9
    mid = (Vector(a) + Vector(b)) / 2
    d = (Vector(b) - Vector(a))
    d.z = 0
    d.normalize()
    V = np.array([[-width / 2, 0, 0], [width / 2, 0, 0], [width / 2, 0, height], [-width / 2, 0, height]], float)
    ob = pb._mesh_from_arrays('flag', V, np.array([[0, 1, 2, 3]]), None,
                              np.array([[0, 0], [1, 0], [1, 1], [0, 1]], float), materials=[mat])
    ob.location = (mid.x, mid.y, 0.05)
    ob.rotation_euler = (0, 0, math.atan2(d.y, d.x) + math.pi / 2)
    ob.visible_camera = False
    ob.visible_diffuse = False
    ob.visible_shadow = False
    return ob


def focus_objects(cam, objs, final_w, final_h, max_blur_px=2.0, fstop_range=(11.0, 64.0)):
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
    print('[macro] focus %.1f mm (pieces %.1f-%.1f mm), f/%.1f for <= %.1f px blur at %d px'
          % (s_f, near, far, N, max_blur_px, final_w))
    return s_f, N


def build_finishes(v, w, h, samples, seed, grey=False):
    pb.setup_scene(w, h, samples, seed=seed, white_balance_k=None)
    bpy.context.scene.view_settings.view_transform = 'Standard'
    make_ground(v['ground'], size=(3000.0, 3000.0))
    rw, ch, rg, b, f = v['raw'], v['chrome'], v['ring'], v['brass'], v['face']
    mat = brass_signet(dict(variation=rw['variation'], roughness=b['roughness'], aniso=b['aniso'],
                            brush=b['brush'], bump_distance=b['bump_distance'], hair=b['hair'],
                            handling=b['handling'], region=((-14.0, 14.0), (-2.5, 2.5))),
                       dict(variation=rw['face_variation'], roughness=f['roughness'], scratches=f['scratches']))
    raw = brockton(mat, mat, res=rg['res'], fillet=rg['fillet'], wt=rg['wt'], name='brockton_raw')
    chm = chrome_mat(ch['variation'])
    chr_ = brockton(chm, chrome_mat(ch['face_variation']), res=rg['res'], fillet=rg['fillet'], wt=rg['wt'],
                    name='brockton_chrome')
    for ob, d in ((raw, rw), (chr_, ch)):
        place_ring(ob, d['loc'], d['rz'], d['tilt'], v['sink'])
    cm = v['cam']
    tgt = Vector(cm['look_at'])
    k = v['key']
    key_area(tgt, k['az'], k['el'], k['distance'], k['size'], k['intensity'])
    fill_light(tgt, v['fill'], k['intensity'])
    cd = v['cards']
    if cd['strength'] > 0:
        glossy_cards(tgt, k['az'], cd['strength'], camera_az=cm['azimuth_deg'],
                     back_el=cd.get('back_el', cm['elevation_deg'] - 10.0))
    if cd.get('top'):
        t = cd['top']
        glossy_card('finishes_top', tgt, t['az'], t['el'], t['distance'], t['size'], t['strength'],
                    axis='V', power=1.2)
    if cd['env'] > 0:
        env(cd['env'], camera_az=cm['azimuth_deg'], key_az=k['az'])
    dist = pb.frame_distance(cm['frame_w'], 1.0, cm['focal_mm'], aspect=w / h)
    cam = pb.camera(look_at=tuple(tgt), distance=dist, elevation_deg=cm['elevation_deg'],
                    azimuth_deg=cm['azimuth_deg'], focal_mm=cm['focal_mm'], fstop=22.0, shift=cm['shift'])
    bpy.context.view_layer.update()
    focus_objects(cam, [raw, chr_], v['final'][0], v['final'][1], cm['max_blur_px'], cm['fstop_range'])
    if v.get('scrim'):
        face_scrim([raw, chr_], cam, v['scrim'])
    if v.get('flag'):
        black_flag(raw.matrix_world.translation, chr_.matrix_world.translation)
    if grey:
        greycard(Vector((0.0, -14.0, 3.5)), Vector((0.0, -14.0, 3.5)) + sph(k['az'], k['el']) * 50
                 + sph(0, cm['elevation_deg']) * 50, size=7.0)
    Wa, Wb = pb.world_vertices(raw), pb.world_vertices(chr_)
    print('[macro] ring gap (x): %.2f mm' % (Wb[:, 0].min() - Wa[:, 0].max()))
    return cam


BUILDERS = dict(material=build_material, finishes=build_finishes)


# =============================================================================================
# run
# =============================================================================================

def apply_override(spec):
    path, val = spec.split('=', 1)
    keys = path.split('.')
    d = VARIANTS if keys[0] in VARIANTS else LOOK
    if d is LOOK:
        keys = keys[1:] if keys[0] == 'LOOK' else keys
    for kk in keys[:-1]:
        d = d[kk]
    if keys[-1] not in d:
        raise KeyError('unknown setting %s' % path)
    try:
        d[keys[-1]] = ast.literal_eval(val)
    except (ValueError, SyntaxError):
        d[keys[-1]] = val
    print('[macro] override %s = %r' % (path, d[keys[-1]]))


def detail_crop(zoom, crop):
    """Narrow the camera to a crop at the same aperture (same blur): zoom 3.75 on a 640 px test
    = the final 2400 px pixel density.  crop = (x, y) centre from top-left, 0..1."""
    cd = bpy.context.scene.camera.data
    cd.lens *= zoom
    if cd.dof.use_dof:
        cd.dof.aperture_fstop *= zoom
    cd.shift_x = (cd.shift_x + crop[0] - 0.5) * zoom
    cd.shift_y = (cd.shift_y + 0.5 - crop[1]) * zoom


def run(variant, final=False, samples=None, size=None, seed=3, tag='', test=False, zoom=None,
        crop=(0.5, 0.5), grey=False):
    v = VARIANTS[variant]
    w, h = size or (v['final'] if final else v['draft'])
    spp = samples or (v['final_samples'] if final else v['draft_samples'])
    t0 = time.time()
    BUILDERS[variant](v, w, h, spp, seed, grey=grey)
    if zoom:
        detail_crop(zoom, crop)
    if final:
        folder = os.path.join(OUT, 'final')
        exr = os.path.join(folder, 'raw', v['name'] + tag + '.exr')
        tm = os.path.join(folder, 'raw', v['name'] + tag + '-tm.png')
        dst = os.path.join(folder, v['name'] + tag + '.jpg')
    else:
        folder = os.path.join(OUT, 'tests2' if (test or zoom or grey) else 'drafts')
        exr = os.path.join(folder, v['name'] + '-draft' + tag + '.exr')
        tm = os.path.join(folder, v['name'] + '-draft' + tag + '.png')
        dst = os.path.join(folder, v['name'] + '-draft' + tag + '-post.jpg')
    dt = render_exr(exr)
    lin = load_exr(exr)
    edge = None if zoom else v.get('edge')
    a = tonemap(lin, edge=edge, **v['tone'])
    write_png(to8(a, seed), tm)
    post = dict(v['post'])
    if zoom:
        post['vignette'] = 0.0
    pb.post_process(tm, dst, size=(v['final'] if final else (w, h)), seed=seed, png_master=final, **post)
    if not final:
        os.remove(exr)
    mp = w * h / 1e6
    print('[macro] %s %dx%d %d spp: render %.1f s (%.2f s/MP/sample); total %.1f s' % (
        variant, w, h, spp, dt, dt / mp / spp, time.time() - t0))
    fw, fh = v['final']
    print('[macro] estimated final %dx%d at %d spp: %.1f min' % (
        fw, fh, v['final_samples'], dt / mp / spp * fw * fh / 1e6 * v['final_samples'] / 60.0))
    print('[macro] out: %s  %s' % (tm, dst))
    return tm, dst


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('variants', nargs='*', default=['material'])
    ap.add_argument('--final', action='store_true')
    ap.add_argument('--samples', type=int)
    ap.add_argument('--size')
    ap.add_argument('--seed', type=int, default=3)
    ap.add_argument('--tag', default='')
    ap.add_argument('--set', action='append', default=[])
    ap.add_argument('--test', action='store_true')
    ap.add_argument('--greycard', action='store_true')
    ap.add_argument('--zoom', type=float)
    ap.add_argument('--crop', default='0.5,0.5')
    a = ap.parse_args()
    for s in a.set:
        apply_override(s)
    vs = list(VARIANTS) if 'all' in a.variants else a.variants
    size = tuple(int(x) for x in a.size.split('x')) if a.size else None
    for name in vs:
        run(name, final=a.final, samples=a.samples, size=size, seed=a.seed, tag=a.tag, test=a.test,
            zoom=a.zoom, crop=tuple(float(x) for x in a.crop.split(',')), grey=a.greycard)
