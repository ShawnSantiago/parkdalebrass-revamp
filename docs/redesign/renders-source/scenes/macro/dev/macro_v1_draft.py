"""Parkdale Brass macro stand-in renders (scene group "macro").

LABELLED STAND-INS FOR THE UNPUBLISHED PREVIEW ONLY.  Real photography replaces them.

Two close-ups:
  material  pb-standin-material-macro.jpg 2400x2400  homepage "A material with character"
            An extreme close-up (about 16 mm across) of The Junction cuff's brushed raw-brass
            band: the outer face at a rounded band end with its eased edge, a warm low key
            raking across it so the brushing along the band and fine handling scratches read,
            shallow depth of field, the frame falling off to near-black at every edge (it sits
            on a royal green panel).
  finishes  pb-standin-finishes.jpg 2400x2400  Why Brass "Raw, coated and plated"
            Two Brockton signets side by side, close and low on honed dark slate: raw brass
            (warm, satin) and chrome-plated (cool, near-mirror), one warm key.

Usage (from anywhere):
  R=/tmp/claude-0/-home-user-parkdalebrass-revamp/e54d4393-a275-5163-bee1-b666adb65d3b/scratchpad/render
  $R/.venv/bin/python $R/scenes/macro/macro.py material            # draft (640 px, 40 spp)
  $R/.venv/bin/python $R/scenes/macro/macro.py material finishes   # both drafts
  $R/.venv/bin/python $R/scenes/macro/macro.py all --final         # full size, final samples
  options: --samples N  --size WxH  --seed N  --tag suffix  --test (write to out/macro/tests/)
           --set material.cam.el=30   (override any setting; value is a Python literal)

Outputs
  drafts:  out/macro/drafts/<name>-draft.png  (+ .jpg after post)
  finals:  out/macro/<name>.jpg               (+ .png master)
  raw renders (before post): out/macro/raw/
"""
import sys, os, math, argparse, time, ast

R = '/tmp/claude-0/-home-user-parkdalebrass-revamp/e54d4393-a275-5163-bee1-b666adb65d3b/scratchpad/render'
sys.path.insert(0, R)
import numpy as np
import bpy
from mathutils import Vector
import pblib as pb

OUT = os.path.join(R, 'out', 'macro')

# ---------------------------------------------------------------------------------------------
# variants: everything a re-render needs.  Final samples keep each final under ~12 min on
# 2 threads (5.76 MP; see the timing notes printed after each draft).
# ---------------------------------------------------------------------------------------------
VARIANTS = {
    'material': dict(
        name='pb-standin-material-macro', final=(2400, 2400), draft=(640, 640),
        # measured ~2.3 s/MP/sample on 2 threads (draft incl. overhead 2.8): 40 spp ~ 9-11 min
        final_samples=40, draft_samples=40,
        post=dict(vignette=0.30, grain=0.004, focus=(0.5, 0.5)),
        # extra falloff in the outer 14 % of each side (linear light, down to 30 % at the very
        # edge) so the frame sinks to near-black on the royal green panel
        edge_fade=dict(width=0.14, floor=0.3),
        # ---- the set -------------------------------------------------------------------
        # The cuff stands on its spine with the opening up (stable: the oval's flattest part is
        # the base), so the outer face near a band end faces up and can mirror the key.
        cuff=dict(res=0.05, variation=0.6, pose='spine', side=1),
        # macro brass (local shader on pblib's raw-brass base colour; see macro_brass())
        brass=dict(roughness=0.16, aniso=0.5, hair=1.5, med=1.5, lines=1.0, scratches=1.0,
                   bump_distance=0.0015, streaks=2.0, variation=0.6),
        # the ground is never in focus or lit in this frame (the cuff stands ~45 mm above it at the
        # target); matte black card keeps the render lean
        ground=dict(kind='card', seed=3, tone=0.9),
        # look-at point on the outer face: mm from the band tip (along the band) and across the
        # band (0..10 mm band width).  Detail checks: --zoom 6 --crop x,y (see detail_crop).
        target=dict(from_tip=9.0, across=5.0),
        # camera in the face's frame (n = outward normal, t = along the band toward the tip,
        # b = across the band toward the far edge): az from n toward t, el from there toward b.
        # frame_w = field width (mm) at the focus distance.  focus = (from_tip, across) or None.
        # fstop: Cycles thin-lens f-number (no macro extension factor).  f/48 at a 16 mm field
        # keeps ~0.6 mm of depth within 2 px at 2400 px: a crisp diagonal swath through the middle
        # of the face, the tip and the far band falling soft
        cam=dict(az=50.0, el=-15.0, frame_w=16.0, focal_mm=300.0, fstop=48.0, roll_deg=-12.0,
                 focus=(8.0, 3.5), shift=(-0.05, -0.05)),
        # key: a strip softbox placed relative to the camera's mirror direction at the target
        # (d_az along t, d_el along b, degrees), long side along the band so its edge, seen in
        # the brushed face, sits across the brushing; raking because the camera is low too.
        # kind 'softbox' = feathered emissive panel (softbox()); strength = emission at its centre.
        # 4400 K warms the brass a touch (brief: "warmed slightly in grade if needed").
        # (kind 'area' would use a plain pblib area light with intensity / spread_deg instead.)
        key=dict(mode='mirror', d_az=8.0, d_el=11.0, distance=260.0, size=(420.0, 110.0),
                 kind='softbox', strength=4.0, feather=(0.45, 0.45), feather_y=0.2,
                 intensity=0.08, temperature=4400.0, spread_deg=60.0),
        # no reflector cards; a faint glossy-only pblib studio env so shadowed metal is not void
        cards=dict(strength=0.0, env=0.5),
        white_balance_k=5300.0, exposure=-1.0,
    ),
    'finishes': dict(
        name='pb-standin-finishes', final=(2400, 2400), draft=(640, 640),
        # measured ~1.8 s/MP/sample incl. overhead (640 px draft): 56 spp ~ 9-10 min at 2400 px
        final_samples=56, draft_samples=40,
        post=dict(vignette=0.16, grain=0.004, focus=(0.5, 0.5)),
        # ---- the set -------------------------------------------------------------------
        # honed dark slate; both Brocktons stand upright, faces up, turned 3/4 the same way, raw
        # brass on the left, chrome-plated on the right.  On hard slate a standing ring needs a
        # hidden dab of jeweller's wax (as on any shoot); `sink` is the wax-level contact (mm).
        # local honed slate (pblib dark_slate colour, no riven relief: that streaks at low angles)
        ground=dict(kind='honed_slate', seed=2.0, tone=0.55, relief=2.5),
        raw=dict(loc=(-12.5, 3.0), rz=-30.0, variation=0.13, face_variation=0.31, face_scratches=0.07),
        chrome=dict(loc=(12.5, -3.0), rz=-25.0, variation=0.2, face_variation=0.27),
        sink=0.03,
        # camera: look_at (mm), frame_w = field width at the look-at distance, low elevation
        cam=dict(look_at=(1.0, 0.0, 9.5), frame_w=62.0, elevation_deg=16.0, azimuth_deg=0.0,
                 focal_mm=100.0, fstop=22.0, shift=(0.0, 0.0),
                 # 'auto': both rings sharp to max_blur_px at the final size, slate falls off
                 focus='auto', max_blur_px=2.0, fstop_range=(11.0, 90.0)),
        # one warm key from camera-left (pblib key_light: softbox + faint cool fill), plus pblib's
        # glossy-only reflector cards (invisible to camera and diffuse light) so the chrome
        # mirrors a studio, not a void
        key=dict(azimuth_deg=-62.0, elevation_deg=20.0, distance=300.0, size=(220.0, 300.0),
                 intensity=1.0, temperature=4800.0, spread_deg=50.0, fill=0.04,
                 # env 0: pblib's glossy studio env puts a pale band across the far slate at this
                 # low angle; the cards alone give the chrome enough room to mirror
                 card_strength=1.2, env=0.0, back_elevation_deg=12.0,
                 # the studio around the key (white cards, walls) is neutral: daylight-balanced
                 # cards and env, so the chrome mirrors a neutral room and reads cool-neutral
                 # beside the brass, while the key itself stays warm
                 card_temperature=5600.0, env_temperature=5800.0),
        # optional glossy-only soft strip across the signet faces' mirror direction (as the hero
        # scene), e.g. dict(offset_deg=3.0, half_height_deg=6.0, width=360.0, distance=200.0,
        # strength=1.0, temperature=5600.0).  Off: at this low angle a flat face samples only ~1
        # deg of it, so it dims the faces without a visible gradient; the back card reads better.
        scrim=None,
        white_balance_k=5300.0, exposure=-1.0,
    ),
}


# ---------------------------------------------------------------------------------------------
# small geometry helpers
# ---------------------------------------------------------------------------------------------

def dir_to_azel(d):
    """World direction -> pblib (azimuth, elevation) degrees (az 0 = -Y, +90 = +X)."""
    d = Vector(d).normalized()
    return math.degrees(math.atan2(d.x, -d.y)), math.degrees(math.asin(max(-1.0, min(1.0, d.z))))


def sframe_dir(n, t, b, az_deg, el_deg):
    """Direction in a surface frame (n normal, t tangent, b binormal): az from n toward t,
    then el toward b."""
    a, e = math.radians(az_deg), math.radians(el_deg)
    h = Vector(n) * math.cos(a) + Vector(t) * math.sin(a)
    return (h * math.cos(e) + Vector(b) * math.sin(e)).normalized()


def sframe_angles(n, t, b, d):
    d = Vector(d).normalized()
    return (math.degrees(math.atan2(d.dot(Vector(t)), d.dot(Vector(n)))),
            math.degrees(math.asin(max(-1.0, min(1.0, d.dot(Vector(b)))))))


def aim_light(ob, target, x_hint):
    """Point an area light's -Z at target and turn it so its local X (size x) follows x_hint."""
    z = (ob.location - Vector(target)).normalized()          # local +Z points away from target
    x = Vector(x_hint) - z * Vector(x_hint).dot(z)
    if x.length < 1e-6:
        x = Vector((1, 0, 0)) - z * z.x
    x.normalize()
    y = z.cross(x)
    from mathutils import Matrix
    M = Matrix((x, y, z)).transposed()
    ob.rotation_euler = M.to_euler()
    bpy.context.view_layer.update()


def cuff_face_frame(from_tip, z, inner_w=60.0, inner_d=48.0, thickness=2.0, opening=25.0, side=1):
    """Point on The Junction's OUTER face in the cuff's LOCAL coordinates (pb.open_cuff), `from_tip`
    mm along the band from the +X (side=1) or -X (side=-1) band tip, at band height z (0..10).
    Returns (P, n, t_tip): the point, the outward normal and the tangent toward the tip."""
    A = inner_w / 2 + thickness / 2
    B = inner_d / 2 + thickness / 2
    tau = np.linspace(-np.pi, np.pi, 40001)
    tt = np.pi / 2 + tau
    sp = np.sqrt((A * np.sin(tt)) ** 2 + (B * np.cos(tt)) ** 2)
    s_tab = np.concatenate([[0], np.cumsum((sp[1:] + sp[:-1]) / 2 * np.diff(tau))])
    s_tab -= np.interp(0.0, tau, s_tab)
    tau_end = np.pi - math.asin(min(1.0, (opening / 2) / A))
    S = float(np.interp(tau_end, tau, s_tab))
    s = (S - from_tip) * (-1 if side > 0 else 1)
    tp = float(np.interp(s, s_tab, tau))
    t = np.pi / 2 + tp
    C = Vector((A * math.cos(t), B * math.sin(t), 0.0))
    n = Vector((B * math.cos(t), A * math.sin(t), 0.0)).normalized()
    tg = Vector((-A * math.sin(t), B * math.cos(t), 0.0)).normalized()   # toward +s
    t_tip = -tg if side > 0 else tg
    P = C + n * (thickness / 2)
    P.z = z
    return P, n, t_tip


def softbox(name, target, direction, distance, size, strength, temperature, x_axis,
            feather=(0.35, 0.35), feather_y=0.15, camera_visible=False):
    """A feathered softbox: an emissive plane (it lights the set and shows in reflections) whose
    emission falls smoothly to zero over `feather` (fractions of the long side x, at the -x and
    +x ends) and `feather_y` on the short side, like a diffused box with a soft edge.  Aimed at
    target from `direction`, its x side following x_axis.  Strength is the emission strength
    (radiance x pi) at the centre."""
    sx, sy = size
    V = np.array([[-sx / 2, -sy / 2, 0], [sx / 2, -sy / 2, 0], [sx / 2, sy / 2, 0], [-sx / 2, sy / 2, 0]], float)
    UV = np.array([[0, 0], [1, 0], [1, 1], [0, 1]], float)
    mat, nt, bsdf, nb = pb._new_mat(name + '_mat')
    out = nt.nodes.get('Material Output')
    nt.nodes.remove(bsdf)
    em = nb.node('ShaderNodeEmission')
    bb = nb.node('ShaderNodeBlackbody')
    nb.set(bb, 'Temperature', temperature)
    nb.set(em, 'Color', bb.outputs[0])
    uu, vv, _ = nb.sep(pb._uv(nb))
    fx0, fx1 = feather
    gx = nb.mul(nb.ss(uu, 0.0, max(fx0, 1e-3)), nb.ss(nb.sub(1.0, uu), 0.0, max(fx1, 1e-3)))
    gy = nb.mul(nb.ss(vv, 0.0, max(feather_y, 1e-3)), nb.ss(nb.sub(1.0, vv), 0.0, max(feather_y, 1e-3)))
    nb.set(em, 'Strength', nb.mul(nb.mul(gx, gy), strength))
    nb.L.new(em.outputs[0], out.inputs['Surface'])
    ob = pb._mesh_from_arrays(name, V, np.array([[0, 1, 2, 3]]), None, UV, materials=[mat])
    ob.location = Vector(target) + Vector(direction).normalized() * distance
    aim_light(ob, target, x_axis)
    ob.visible_camera = camera_visible
    ob.visible_shadow = False
    return ob


def place_camera(look, direction, frame_w, focal_mm, fstop, roll_deg=0.0, focus=None):
    """pblib camera looking at `look` from `direction`; frame_w = field width (mm) of a square
    frame at the look-at distance."""
    dist = frame_w * focal_mm / 36.0
    az, el = dir_to_azel(direction)
    cam = pb.camera(look_at=tuple(look), distance=dist, elevation_deg=el, azimuth_deg=az,
                    focal_mm=focal_mm, fstop=fstop, roll_deg=roll_deg)
    bpy.context.view_layer.update()
    if focus is not None:
        fwd = (cam.matrix_world.to_3x3() @ Vector((0, 0, -1))).normalized()
        cam.data.dof.focus_distance = (Vector(focus) - cam.location).dot(fwd)
    return cam


# ---------------------------------------------------------------------------------------------
# macro brass: pblib raw brass (same base colour and tonal drift) plus the detail that only
# resolves at macro scale: multi-scale brushing along the band, sparse deeper brushing lines,
# and fine handling scratches at random angles.  Brushing coordinates come from the 'Brush' UV
# map (add_brush_uv): mm along the band, and band height plus centre-line offset across it.
# ---------------------------------------------------------------------------------------------

def _line_family(nb, a, b, density, width, keep, seg_scale, seed, wander=0.0, wander_scale=0.1):
    """Sparse straight lines running along `a` (mm), spaced 1/density mm apart in `b`, each line
    kept with probability `keep`, broken into segments.  Returns a 0..1 line mask (soft profile).
    One white-noise lookup per line (its colour output gives three random numbers)."""
    w = nb.mul(b, density)
    if wander:
        w = nb.madd(nb.sub(nb.noise(nb.vec(nb.mul(a, wander_scale), seed, 0.0), scale=1.0, detail=0), 0.5),
                    wander, w)
    cell = nb.flo(w)
    f = nb.sub(w, cell)
    r1, r2, r3 = nb.sep(nb.white(nb.vec(cell, seed, 1.0), out='Color'))
    on = nb.gt(r1, 1.0 - keep)
    centre = nb.madd(r2, 0.6, 0.2)
    wid = nb.mul(width * density, nb.madd(r3, 1.2, 0.4))         # line width in cell units
    prof = nb.sub(1.0, nb.ss(nb.div(nb.ab(nb.sub(f, centre)), wid), 0.0, 1.0))
    seg = nb.ss(nb.noise(nb.vec(nb.mul(a, seg_scale), nb.mul(cell, 7.13), seed + 0.5), scale=1.0, detail=0),
                0.48, 0.56)
    return nb.mul(nb.mul(prof, on), nb.mul(seg, nb.madd(r3, 0.6, 0.4)))


def macro_brass(variation=0.6, roughness=0.16, aniso=0.5, hair=1.0, med=1.0, lines=1.0,
                scratches=1.0, bump_distance=0.0012, tone_var=0.08, streaks=1.0, brush_uv='Brush',
                name=None):
    """Raw brass for extreme close-ups.  Same base colour (pb.BRASS_RAW) and slow tonal drift as
    pb.raw_brass, plus detail that only resolves at macro scale:
      hair      dense hairline brushing (~17 um down to ~2 um across, tens of mm long)
      med       broader brushing undulation (~80 um), visible at draft scale
      lines     sparse deeper grit tracks (8-16 um wide, a few mm long)
      scratches thin handling scratches at three angles to the brushing, clustered
    The anisotropy is rotated 90 deg from the brushing (Anisotropic Rotation 0.25): Cycles
    stretches highlights ALONG its tangent, and grooves along the band stretch real highlights
    ACROSS the band.  Brushing coordinates come from the UV map `brush_uv` (see add_brush_uv):
    U = mm along the band, V = mm across the brushing."""
    mat, nt, bsdf, nb = pb._new_mat(name or 'macro_brass_%g' % variation)
    bsdf.inputs['Metallic'].default_value = 1.0
    base = pb.BRASS_RAW
    P = pb._coords(nb, 'Object')
    u, cross, _ = nb.sep(pb._uv(nb, brush_uv))
    s = float(variation) * 17.123
    # tonal drift (as pblib: large, slow, darker/browner patches, a few brighter)
    tone = nb.noise(nb.vm('ADD', P, (s, s * 0.7, s * 1.3)), scale=0.11, detail=2, rough=0.55, out='Color')
    t1, t2, t3 = nb.sep(tone)
    dark = tuple(c * f for c, f in zip(base, (0.84, 0.82, 0.76)))
    light = tuple(min(1.0, c * f) for c, f in zip(base, (1.04, 1.045, 1.06)))
    col = nb.mixc(nb.mul(nb.remap(t1, 0.35, 0.68, 0.0, 1.0), tone_var / 0.08 * 0.55), base, dark)
    col = nb.mixc(nb.mul(nb.remap(t2, 0.5, 0.75, 0.0, 1.0), tone_var / 0.08 * 0.35), col, light)
    # faint tonal streaks along the brushing (abrasive pressure varies): colour only
    st = nb.noise(nb.vec(nb.mul(u, 0.012), nb.mul(cross, 4.0), s + 2.0), scale=1.0, detail=2, rough=0.5)
    col = nb.mulc(col, nb.madd(nb.sub(st, 0.5), 0.08 * streaks, 1.0))
    # brushing relief
    hl = nb.noise(nb.vec(nb.mul(u, 0.02), nb.mul(cross, 60.0), s), scale=1.0, detail=3.0, rough=0.6)
    md = nb.noise(nb.vec(nb.mul(u, 0.01), nb.mul(cross, 12.0), s + 4.0), scale=1.0, detail=2.0, rough=0.5)
    gl = _line_family(nb, u, cross, density=7.0, width=0.008, keep=0.4, seg_scale=0.12, seed=s + 3.0,
                      wander=0.25, wander_scale=0.03)
    gl2 = _line_family(nb, u, cross, density=29.0, width=0.004, keep=0.4, seg_scale=0.25, seed=s + 5.0,
                       wander=0.2, wander_scale=0.04)
    grit = nb.mx(gl, nb.mul(gl2, 0.6))
    sc_all = None
    if scratches > 0:
        fams = ((17.0, 2.2, 0.0045, 0.30, 0.18), (-31.0, 1.6, 0.0035, 0.30, 0.22),
                (74.0, 1.3, 0.0030, 0.25, 0.3))
        for k, (ang, dens, wid, keep, segs) in enumerate(fams):
            q = nb.mapping(nb.vec(u, cross, 0.0), rot_deg=(0, 0, ang + 9.0 * variation))
            qa, qb, _ = nb.sep(q)
            ln = _line_family(nb, qa, qb, density=dens, width=wid, keep=keep, seg_scale=segs,
                              seed=s + 11.0 + k * 3.7)
            sc_all = ln if sc_all is None else nb.mx(sc_all, ln)
        # clustered: handling marks gather in patches
        clus = nb.ss(nb.noise(nb.vm('ADD', P, (s + 5.0, 0, 0)), scale=0.25, detail=1), 0.42, 0.6)
        sc_all = nb.mul(nb.mul(sc_all, clus), scratches)
    # roughness: base + slow variation + marks (no streak modulation: it reads as coarse bands)
    rgh = nb.madd(nb.sub(t3, 0.5), 0.06, roughness)
    rgh = nb.madd(grit, 0.05 * lines, rgh)
    if sc_all is not None:
        rgh = nb.madd(sc_all, 0.06, rgh)
    nb.set(bsdf, 'Roughness', nb.clamp01(rgh))
    nb.set(bsdf, 'Base Color', col)
    tg = nb.node('ShaderNodeTangent', {'direction_type': 'UV_MAP', 'uv_map': 'UVMap'})
    nb.set(bsdf, 'Anisotropic', aniso)
    nb.set(bsdf, 'Anisotropic Rotation', 0.25)
    nb.set(bsdf, 'Tangent', tg.outputs['Tangent'])
    h = nb.mul(nb.sub(hl, 0.5), hair)
    h = nb.madd(nb.sub(md, 0.5), 2.0 * med, h)
    h = nb.madd(grit, -1.2 * lines, h)
    if sc_all is not None:
        h = nb.madd(sc_all, -1.2, h)
    nb.set(bsdf, 'Normal', nb.bump(h, strength=1.0, distance=bump_distance))
    return mat


# ---------------------------------------------------------------------------------------------
# grounds
# ---------------------------------------------------------------------------------------------

def honed_slate(seed=0.0, tone=1.0, relief=1.0):
    """Honed dark slate for close, low views: pblib's dark_slate colour (blue-black, mottled,
    fine mineral grain, rare glints) without its riven cleft relief, which reads as streaks at
    grazing angles.  Fine grain only, a faint satin sheen."""
    mat, nt, bsdf, nb = pb._new_mat('honed_slate')
    P = nb.mapping(pb._coords(nb, 'Object'), loc=(seed * 9.0, seed * 4.0, 0))
    base = tuple(c * tone for c in (0.024, 0.026, 0.030))
    mott = nb.noise(nb.vm('ADD', P, (3.0, 7.0, 0)), scale=0.05, detail=4, rough=0.6)
    cloud = nb.noise(nb.mapping(P, rot_deg=(0, 0, 18), scale=(0.5, 1.0, 1.0)), scale=0.3, detail=3, rough=0.55)
    grain = nb.noise(P, scale=7.0, detail=3, rough=0.6)
    fine = nb.noise(P, scale=45.0, detail=1, rough=0.5)
    glint = nb.ss(nb.white(nb.vm('FLOOR', nb.vm('MULTIPLY', P, (14.0, 14.0, 14.0)))), 0.99, 1.0)
    f = nb.madd(nb.sub(mott, 0.5), 1.0, 1.0)
    f = nb.mul(f, nb.madd(nb.sub(cloud, 0.5), 0.35, 1.0))
    f = nb.mul(f, nb.madd(nb.sub(grain, 0.5), 0.6, 1.0))
    f = nb.madd(glint, 0.7, f)
    nb.set(bsdf, 'Base Color', nb.mulc(base, f))
    rr = nb.madd(nb.sub(mott, 0.5), 0.12, 0.6)
    rr = nb.madd(nb.sub(fine, 0.5), 0.1, rr)
    rr = nb.madd(glint, -0.25, rr)
    nb.set(bsdf, 'Roughness', nb.clamp01(rr))
    nb.set(bsdf, 'Specular IOR Level', 0.4)
    h = nb.madd(grain, 0.3, fine)
    nb.set(bsdf, 'Normal', nb.bump(h, strength=1.0, distance=0.006 * relief))
    return mat


def make_ground(g, size=(600.0, 600.0)):
    k = g.get('kind', 'linen')
    if k == 'linen':
        m = pb.charcoal_linen(rotation_deg=g.get('rotation_deg', 0.0), seed=g.get('seed', 0), tone=g.get('tone', 1.0))
    elif k == 'slate':
        m = pb.dark_slate(seed=g.get('seed', 0), tone=g.get('tone', 1.0))
    elif k == 'honed_slate':
        m = honed_slate(seed=g.get('seed', 0), tone=g.get('tone', 1.0), relief=g.get('relief', 1.0))
    elif k == 'card':
        m = pb.matte_black_card(seed=g.get('seed', 0), tone=g.get('tone', 1.0))
    else:
        raise ValueError(k)
    return pb.ground(m, size=size)


# ---------------------------------------------------------------------------------------------
# scene builders
# ---------------------------------------------------------------------------------------------

def add_brush_uv(cuff, inner_w=60.0, inner_d=48.0, thickness=2.0):
    """Second UV map 'Brush' on pb.open_cuff: (mm along the band, z + offset from the band's
    centre line).  The across-coordinate is the band height on the faces and the radial offset
    on the top and bottom edges, so the brushing runs exactly along the band everywhere."""
    A = inner_w / 2 + thickness / 2
    B = inner_d / 2 + thickness / 2
    me = cuff.data
    nv = len(me.vertices)
    co = np.empty(nv * 3)
    me.vertices.foreach_get('co', co)
    co = co.reshape(-1, 3)
    x, y, z = co[:, 0], co[:, 1], co[:, 2]
    t = np.arctan2(A * y, B * x)
    for _ in range(8):
        ct, st = np.cos(t), np.sin(t)
        g = (A * A - B * B) * st * ct - x * A * st + y * B * ct
        gp = (A * A - B * B) * (ct * ct - st * st) - x * A * ct - y * B * st
        gp = np.where(np.abs(gp) < 1e-9, 1e-9, gp)
        t = t - np.clip(g / gp, -0.3, 0.3)
    ex, ey = A * np.cos(t), B * np.sin(t)
    out = (x / A) ** 2 + (y / B) ** 2 > 1.0
    n = np.hypot(x - ex, y - ey) * np.where(out, 1.0, -1.0)
    uv0 = me.uv_layers['UVMap']
    nl = len(me.loops)
    u0 = np.empty(nl * 2)
    uv0.data.foreach_get('uv', u0)
    u0 = u0.reshape(-1, 2)
    vi = np.empty(nl, np.int64)
    me.loops.foreach_get('vertex_index', vi)
    cross = z + 0.9 * n
    nb_ = me.uv_layers.new(name='Brush')
    nb_.data.foreach_set('uv', np.stack([u0[:, 0], cross[vi]], 1).astype(np.float32).ravel())
    me.uv_layers.active = me.uv_layers['UVMap']
    return cuff


def cuff_world_frame(cuff, from_tip, across, side=1):
    """World-space (P, n, t, b) on the cuff's outer face; b points across the band toward +local Z."""
    P, n, t = cuff_face_frame(from_tip, across, side=side)
    M = cuff.matrix_world
    R3 = M.to_3x3()
    return M @ P, (R3 @ n).normalized(), (R3 @ t).normalized(), (R3 @ Vector((0, 0, 1))).normalized()


def build_material(v, w, h, samples, seed):
    pb.setup_scene(w, h, samples, seed=seed, exposure=v['exposure'], white_balance_k=v['white_balance_k'])
    make_ground(v['ground'])
    b = v['brass']
    mat = macro_brass(**b)
    cu = v['cuff']
    cuff = pb.open_cuff(material=mat, res=cu['res'])
    add_brush_uv(cuff)
    if cu['pose'] == 'spine':
        # standing on its spine, opening up; band width runs along +Y (away from camera az 0)
        pb.set_pose(cuff, (0, 0, 0), (-90, 0, 0))
    else:
        pb.set_pose(cuff, (0, 0, 0), (0, 0, 0))
    pb.rest_on_ground(cuff, sink=0.1)
    tg = v['target']
    P, n, t, bb = cuff_world_frame(cuff, tg['from_tip'], tg['across'], cu['side'])
    c = v['cam']
    cdir = sframe_dir(n, t, bb, c['az'], c['el'])
    focus = c.get('focus')
    if focus is not None:
        focus = cuff_world_frame(cuff, focus[0], focus[1], cu['side'])[0]
    cam = place_camera(P, cdir, c['frame_w'], c['focal_mm'], c['fstop'], roll_deg=c['roll_deg'],
                       focus=focus)
    cam.data.shift_x, cam.data.shift_y = c.get('shift', (0.0, 0.0))
    k = v['key']
    if k.get('mode') == 'mirror':
        r = 2 * n.dot(cdir) * n - cdir
        raz, rel = sframe_angles(n, t, bb, r)
        kdir = sframe_dir(n, t, bb, raz + k['d_az'], rel + k['d_el'])
    else:
        kdir = sframe_dir(n, t, bb, k['az'], k['el'])
    kaz, kel = dir_to_azel(kdir)
    if k.get('kind', 'area') == 'softbox':
        softbox('macro_key', P, kdir, k['distance'], k['size'], k['strength'], k['temperature'],
                t, feather=k['feather'], feather_y=k['feather_y'])
    else:
        key = pb.area_light('macro_key', tuple(P), kaz, kel, k['distance'], k['size'], k['intensity'],
                            k['temperature'], k['spread_deg'])
        aim_light(key, P, t)
    cd = v['cards']
    caz, cel = dir_to_azel(cdir)
    if cd['strength'] > 0:
        pb.reflector_cards(tuple(P), key_azimuth_deg=kaz, strength=cd['strength'],
                           camera_azimuth_deg=caz, back_elevation_deg=max(2.0, cel - 10.0))
    if cd['env'] > 0:
        pb.studio_env(cd['env'], camera_azimuth_deg=caz, key_azimuth_deg=kaz)
    print('[macro] target %s n %s  cam az/el %.1f/%.1f (world)  key az/el %.1f/%.1f (world), '
          'key above horizon %.1f deg' % (tuple(round(x, 2) for x in P), tuple(round(x, 2) for x in n),
                                          caz, cel, kaz, kel, kel))
    return cam


def signet_face_brass(variation=0.0, scratches=0.07):
    """pblib polished brass with fewer fine scratches, so the plain face never reads as marked
    (same recipe the hero scene uses)."""
    return pb._metal('finishes_face_brass_%g' % variation, pb.BRASS_POLISHED, 0.085, rough_var=0.018,
                     aniso=0.0, brush=0.0, scratches=scratches, tone_var=0.05, seed=variation + 0.5,
                     micro=0.008)


def focus_objects(cam, objs, final_w, final_h, max_blur_px=2.0, fstop_range=(11.0, 90.0)):
    """Focus so every vertex of `objs` is within max_blur_px of sharp at the FINAL size (Cycles'
    own pinhole + thin-aperture model): focus at the harmonic mean of the nearest and farthest
    depths, then the widest aperture that keeps the blur under the limit (clamped)."""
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


def face_scrim(rings, cam, sc):
    """Glossy-only soft strip placed relative to the mean mirror direction of the signet faces."""
    ms = []
    fcs = []
    for ring in rings:
        W = pb.world_vertices(ring)
        top = W[W[:, 2] > W[:, 2].max() - 0.05]
        fc = Vector(top.mean(0))
        vd = (fc - cam.location).normalized()
        ms.append(Vector((vd.x, vd.y, -vd.z)))
        fcs.append(fc)
    m = sum(ms, Vector()).normalized()
    fc = sum(fcs, Vector()) / len(fcs)
    el = math.degrees(math.asin(m.z))
    az = math.degrees(math.atan2(m.x, -m.y))
    D = sc['distance']
    hh = 2 * D * math.tan(math.radians(sc['half_height_deg']))
    card = pb.reflector_card('finishes_scrim', tuple(fc), az, el + sc['offset_deg'], D,
                             (sc['width'], hh), sc['strength'], sc['temperature'], axis='V', power=None)
    print('[macro] face mirror el %.1f az %.1f -> scrim centred at el %.1f' % (el, az, el + sc['offset_deg']))
    return card


def build_finishes(v, w, h, samples, seed):
    pb.setup_scene(w, h, samples, seed=seed, exposure=v['exposure'], white_balance_k=v['white_balance_k'])
    make_ground(v['ground'], size=(4000.0, 4000.0))
    r, c = v['raw'], v['chrome']
    raw = pb.signet_ring(material=pb.raw_brass(r['variation']),
                         face_material=signet_face_brass(r['face_variation'], r['face_scratches']),
                         name='brockton_raw')
    chr_ = pb.signet_ring(material=pb.chrome(c['variation']), face_material=pb.chrome(c['face_variation']),
                          name='brockton_chrome')
    for ob, d in ((raw, r), (chr_, c)):
        pb.set_pose(ob, (d['loc'][0], d['loc'][1], 0.0), (0, 0, d['rz']))
        pb.rest_on_ground(ob, sink=v['sink'])
    k = v['key']
    cm = v['cam']
    tgt = (0, 0, 8)
    pb.key_light(target=tgt, azimuth_deg=k['azimuth_deg'], elevation_deg=k['elevation_deg'],
                 distance=k['distance'], size=k['size'], intensity=k['intensity'],
                 temperature=k['temperature'], spread_deg=k['spread_deg'], fill=k['fill'],
                 cards=False, env=0.0, camera_azimuth_deg=cm['azimuth_deg'])
    if k['card_strength'] > 0:
        pb.reflector_cards(tgt, key_azimuth_deg=k['azimuth_deg'], strength=2.0 * k['card_strength'],
                           temperature=k['card_temperature'], camera_azimuth_deg=cm['azimuth_deg'],
                           back_elevation_deg=k['back_elevation_deg'])
    if k['env'] > 0:
        pb.studio_env(k['env'], temperature=k['env_temperature'], camera_azimuth_deg=cm['azimuth_deg'],
                      key_azimuth_deg=k['azimuth_deg'])
    dist = pb.frame_distance(cm['frame_w'], 1.0, cm['focal_mm'], aspect=w / h)
    cam = pb.camera(look_at=cm['look_at'], distance=dist, elevation_deg=cm['elevation_deg'],
                    azimuth_deg=cm['azimuth_deg'], focal_mm=cm['focal_mm'], fstop=cm['fstop'],
                    shift=cm['shift'])
    bpy.context.view_layer.update()
    if cm.get('focus') == 'auto':
        focus_objects(cam, [raw, chr_], v['final'][0], v['final'][1], cm['max_blur_px'], cm['fstop_range'])
    elif cm.get('focus') is not None:
        fwd = (cam.matrix_world.to_3x3() @ Vector((0, 0, -1))).normalized()
        cam.data.dof.focus_distance = (Vector(cm['focus']) - cam.location).dot(fwd)
    if v.get('scrim'):
        face_scrim([raw, chr_], cam, v['scrim'])
    # the two rings must not touch
    Wa, Wb = pb.world_vertices(raw), pb.world_vertices(chr_)
    print('[macro] ring gap (x): %.2f mm' % (Wb[:, 0].min() - Wa[:, 0].max()))
    return cam


BUILDERS = dict(material=build_material, finishes=build_finishes)


# ---------------------------------------------------------------------------------------------
# run
# ---------------------------------------------------------------------------------------------

def apply_override(spec):
    path, val = spec.split('=', 1)
    keys = path.split('.')
    d = VARIANTS
    for k in keys[:-1]:
        d = d[k]
    if keys[-1] not in d:
        raise KeyError('unknown setting %s' % path)
    try:
        d[keys[-1]] = ast.literal_eval(val)
    except (ValueError, SyntaxError):
        d[keys[-1]] = val
    print('[macro] override %s = %r' % (path, d[keys[-1]]))


def edge_fade(src, dst, width=0.14, floor=0.3):
    """Darken the outer `width` (fraction of each side) smoothly to `floor` at the edge, in linear
    light; writes an 8-bit sRGB PNG."""
    from PIL import Image
    a = np.asarray(Image.open(src).convert('RGB')).astype(np.float64) / 255.0
    lin = np.where(a <= 0.04045, a / 12.92, ((a + 0.055) / 1.055) ** 2.4)
    h, w = lin.shape[:2]

    def ramp(n):
        x = (np.arange(n) + 0.5) / n
        d = np.minimum(x, 1.0 - x) / width
        t = np.clip(d, 0.0, 1.0)
        return floor + (1.0 - floor) * t * t * (3 - 2 * t)
    lin *= (ramp(h)[:, None] * ramp(w)[None, :])[..., None]
    a = np.where(lin <= 0.0031308, lin * 12.92, 1.055 * np.power(np.maximum(lin, 0), 1 / 2.4) - 0.055)
    Image.fromarray(np.clip(a * 255.0 + 0.5, 0, 255).astype(np.uint8), 'RGB').save(dst)
    return dst


def detail_crop(zoom, crop):
    """Narrow the built camera to a crop of the frame at the same aperture (so the same blur):
    zoom 3.75 on a 640 px test = the final 2400 px pixel density.  crop = (x, y) from top-left."""
    cam = bpy.context.scene.camera
    cd = cam.data
    cd.lens *= zoom
    if cd.dof.use_dof:
        cd.dof.aperture_fstop *= zoom
    cd.shift_x = (cd.shift_x + crop[0] - 0.5) * zoom
    cd.shift_y = (cd.shift_y + 0.5 - crop[1]) * zoom


def run(variant, final=False, samples=None, size=None, seed=3, tag='', test=False, zoom=None, crop=(0.5, 0.5)):
    v = VARIANTS[variant]
    if size:
        w, h = size
    else:
        w, h = v['final'] if final else v['draft']
    spp = samples or (v['final_samples'] if final else v['draft_samples'])
    t0 = time.time()
    BUILDERS[variant](v, w, h, spp, seed)
    if zoom:
        detail_crop(zoom, crop)
    if final:
        raw = os.path.join(OUT, 'raw', v['name'] + tag + '.png')
        dt = pb.render(raw)
        dst = os.path.join(OUT, v['name'] + tag + '.jpg')
        src = raw
        if v.get('edge_fade'):
            src = edge_fade(raw, raw.replace('.png', '-edge.png'), **v['edge_fade'])
        pb.post_process(src, dst, size=v['final'], seed=seed, **v['post'])
    else:
        folder = 'tests' if test else 'drafts'
        raw = os.path.join(OUT, folder, v['name'] + '-draft' + tag + '.png')
        dt = pb.render(raw)
        # post (edge fade, vignette, grain) applied to a copy so the raw draft stays inspectable
        dst = os.path.join(OUT, folder, v['name'] + '-draft' + tag + '-post.jpg')
        src = raw
        if v.get('edge_fade') and not zoom:
            src = edge_fade(raw, raw.replace('.png', '-edge.png'), **v['edge_fade'])
        pb.post_process(src, dst, size=(w, h), seed=seed, png_master=False, **v['post'])
        if src != raw:
            os.remove(src)
    mp = w * h / 1e6
    print('[macro] %s %dx%d %d spp: render %.1f s (%.2f s/MP/sample); total %.1f s' % (
        variant, w, h, spp, dt, dt / mp / spp, time.time() - t0))
    fw, fh = v['final']
    print('[macro] estimated final %dx%d at %d spp: %.1f min' % (
        fw, fh, v['final_samples'], dt / mp / spp * fw * fh / 1e6 * v['final_samples'] / 60.0))
    return raw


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
    ap.add_argument('--zoom', type=float, help='detail check: zoom into the frame (same aperture)')
    ap.add_argument('--crop', default='0.5,0.5', help='detail check centre x,y (0..1 from top-left)')
    a = ap.parse_args()
    for s in a.set:
        apply_override(s)
    vs = list(VARIANTS) if 'all' in a.variants else a.variants
    size = tuple(int(x) for x in a.size.split('x')) if a.size else None
    for name in vs:
        run(name, final=a.final, samples=a.samples, size=size, seed=a.seed, tag=a.tag, test=a.test or bool(a.zoom),
            zoom=a.zoom, crop=tuple(float(x) for x in a.crop.split(',')))
