"""Parkdale Brass homepage hero stand-in renders (scene group "hero"), revision 2.

LABELLED STAND-INS FOR THE UNPUBLISHED PREVIEW ONLY.  Real photography replaces them.

The two launch pieces together on dark honed slate: The Bellwoods pendant lying face up in front
(left) with its cable chain running back out of the top of frame, and The Brockton signet ring
standing behind it on a diagonal (right).  One warm-neutral gridded key from camera-left, no fill
(flagged), generous dark negative space.

Revision 2 applies the art-director review of the first drafts:
  * brass F0 (0.89, 0.77, 0.45) / polished (0.91, 0.795, 0.48); every light, card and the white
    balance at 5000 K, so a grey card is neutral and the brass reads yellow brass, not gold
  * satin shank / bail / chain at roughness 0.30 with anisotropic circumferential brushing and
    +-0.05 low-frequency (2-5 mm) roughness variation; per-link variation on the chain
  * polished signet face 0.09 with a graded strip card (bright-to-black ramp crossing its mirror
    direction diagonally); pendant gets its own wide, gentle gradient card
  * one continuous domed pendant (0.7 mm sagitta, 0.8 mm rolled edge, no inner step, one
    material blended into the satin bail); signet face filleted into the shoulders
  * spot-gridded 300 mm key (elliptical cone so the pool is round on the table), env 0.3,
    cards light-linked to the ring and pendant only, so the chain falls off with the pool
  * chain with variable pitch (+-3 %), rolled +-10 deg, three twists where links lie flat / on
    edge, a slack S beside the bail, both strands out through the top edge
  * one camera elevation, exposure, white balance and focus rule (f/22-32 at the signet face's
    front edge) for all three files

Usage
  R=/tmp/claude-0/-home-user-parkdalebrass-revamp/e54d4393-a275-5163-bee1-b666adb65d3b/scratchpad/render
  $R/.venv/bin/python $R/scenes/hero/hero.py desktop [mobile og]   # drafts
  $R/.venv/bin/python $R/scenes/hero/hero.py desktop --final        # full size + JPEG
Options: --samples N --size WxH --seed N --set path=value --test --tag _x --border x0,y0,x1,y1
         --greycard (adds an 18 % grey card, tests only)  --mask (also render a class mask)
         --plan (no render: print projected layout)  --lightprobe (ground + light only)
"""
import sys, os, math, argparse, json, time

R = '/tmp/claude-0/-home-user-parkdalebrass-revamp/e54d4393-a275-5163-bee1-b666adb65d3b/scratchpad/render'
sys.path.insert(0, R)
import numpy as np
import bpy
from mathutils import Vector, Matrix
from bpy_extras.object_utils import world_to_camera_view
import pblib as pb

OUT = os.path.join(R, 'out', 'hero')

BRASS = (0.875, 0.785, 0.50)      # raw / satin alloy F0 (linear): the art-director value, blue nudged
                                  # up so multi-bounce satin midtones stay <= 0.55 HSV saturation
BRASS_POL = (0.90, 0.785, 0.40)   # polished faces: same alloy, a touch brighter and richer

# ---------------------------------------------------------------------------------------------
# variants
# ---------------------------------------------------------------------------------------------
VARIANTS = {
    'desktop': dict(final=(2400, 2530), draft=(608, 640), final_samples=56, draft_samples=40,
                    cam=dict(look_at=(1.0, 6.0, 4.0), frame_w=96.0, shift=(0.0, 0.0)),
                    post=dict(vignette=0.04, grain=0.004)),
    'mobile': dict(final=(1600, 2000), draft=(512, 640), final_samples=96, draft_samples=40,
                   cam=dict(look_at=(1.0, 6.0, 5.3), frame_w=105.0, shift=(0.0, 0.0)),
                   post=dict(vignette=0.04, grain=0.004)),
    'og': dict(final=(1200, 630), draft=(640, 336), final_samples=128, draft_samples=40,
               cam=dict(look_at=(1.0, 6.0, 4.0), frame_w=150.0, shift=(-0.30, 0.0)),
               post=dict(vignette=0.0, grain=0.003)),
}
CAMERA = dict(elevation_deg=36.0, azimuth_deg=0.0, focal_mm=100.0)

# ---------------------------------------------------------------------------------------------
# the set (world mm; camera looks +Y from -Y; +X is frame right).  Shared by all three variants.
# ---------------------------------------------------------------------------------------------
SET = dict(
    pendant_center=(-9.0, -4.0),
    pendant_rot=14.0,            # deg; 0 = bail toward +Y (away from camera), + turns it left
    ring_loc=(9.5, 5.0),         # behind and right of the pendant, on a diagonal
    ring_rz=-48.0,               # 3/4 turn: face toward camera-left, bore visible
    ring_sink=0.10,              # on stone: a dot of museum wax, not a sink into cloth
    # chain arms (world xy, mm) from the bail outward; the first two points of each arm are set
    # in the bail frame so the chain threads the loop.  Both strands leave through the top.
    arm_left=[(-20.0, 6.1), (-22.6, 8.3), (-23.0, 11.6), (-22.2, 14.6), (-23.6, 19.0), (-24.6, 23.5),
              (-25.3, 30.0), (-25.0, 41.0), (-26.4, 54.0), (-27.6, 70.0), (-27.0, 88.0),
              (-28.8, 110.0), (-31.0, 140.0), (-33.0, 180.0), (-35.0, 240.0)],
    arm_right=[(-4.8, 11.8), (-4.3, 16.5), (-4.9, 23.0), (-4.4, 32.0), (-3.2, 44.0), (-3.8, 58.0),
               (-2.6, 74.0), (-3.6, 94.0), (-5.6, 122.0), (-7.6, 162.0), (-9.6, 230.0)],
    chain=dict(pitch_jitter=0.03, roll_jitter=10.0, twists_mm=(-30.0, -58.0, 36.0), twist_len=4.5,
               wobble=(0.35, 0.9), seed=5),
    ground='slate',              # 'slate' (honed, neutral) or 'linen' (rev-2 jittered weave)
    ground_tone=1.0,
    slate_base=0.070,            # linear albedo of the honed slate (neutral, a hair warm)
    # light: one gridded key (spot cone squashed so the pool is round on the table), no fill
    key=dict(azimuth_deg=-80.0, elevation_deg=32.0, distance=420.0, size=(300.0, 400.0),
             spread_deg=180.0, intensity=3.4, temperature=5000.0, target=(-2.0, 4.0, 0.0),
             # graded top scrim: soft pool centred near the pieces, edges falling to ~1/3
             scrim_z=35.0, scrim_off_scale=0.58, pool_center=(-2.0, 6.0), pool_rot_deg=0.0, pool_axes=(0.9, 1.15, 1.2), r0=16.0, r1=55.0, t_min=0.07),
    # soft overhead table fill, light-linked to the table only (stands in for room bounce off a
    # dark ceiling): lifts the frame edges to onyx / raised black without lighting the metal, so
    # the key's tight pool still sets the falloff on the pieces and the chain
    ground_fill=dict(intensity=1.4, size=(900.0, 900.0), azimuth_deg=-80.0, elevation_deg=75.0,
                     distance=600.0, temperature=5000.0),
    env=0.10,                    # glossy-only studio env (lights nothing), was 1.6
    cards=dict(back=0.9, rim=0.7, front=0.0, temperature=5000.0),
    face_card=dict(distance=150.0, size=(110.0, 80.0), angle_deg=152.0, ramp_w=18.0, offset=(0.0, 0.0),
                   e_max=2.2, e_min=0.0, temperature=5000.0),
    pendant_card=dict(distance=170.0, size=(420.0, 320.0), angle_deg=152.0, ramp_w=95.0,
                      offset=(0.0, 0.0), e_max=1.45, e_min=0.04, temperature=5000.0),
    white_balance_k=5000.0, exposure=-1.0,
    focus=dict(fstop=32.0, max_pendant_blur_px=4.0),
)


# ---------------------------------------------------------------------------------------------
# materials
# ---------------------------------------------------------------------------------------------
def hero_metal(name, rough=0.30, aniso=0.5, lf_rough=0.05, brush=0.6, scratches=0.3, tone_var=0.06,
               micro=0.02, seed=0.0, polish_attr=False, rough_pol=0.09, per_object=False):
    """Brass for the hero.  Satin part: roughness `rough`, anisotropic along UV-U with the tangent
    rotated 90 deg (circumferential brushing spreads the highlight across the brushing, as real
    brushed metal does), +-lf_rough roughness variation at 2-5 mm (handling), fine brushing, sparse
    scratches, slow tonal drift.  polish_attr: blend to a polished part (F0 BRASS_POL, roughness
    rough_pol, no brushing) by the mesh point attribute 'polish' (0..1), so a piece has one
    material and no hard finish line.  per_object: offset noise per object (chain links)."""
    mat, nt, bsdf, nb = pb._new_mat(name)
    bsdf.inputs['Metallic'].default_value = 1.0
    P = pb._coords(nb, 'Object')
    s = float(seed) * 17.123
    rnd = None
    if per_object:
        oi = nb.node('ShaderNodeObjectInfo')
        rnd = oi.outputs['Random']
        P = nb.vm('ADD', P, nb.vec(nb.mul(rnd, 137.0), nb.mul(rnd, 71.0), nb.mul(rnd, 29.0)))
    u, v, _ = nb.sep(pb._uv(nb))
    pol = None
    if polish_attr:
        at = nb.node('ShaderNodeAttribute', {'attribute_name': 'polish', 'attribute_type': 'GEOMETRY'})
        pol = nb.clamp01(at.outputs['Fac'])
    base = nb.mixc(pol, BRASS, BRASS_POL) if pol is not None else BRASS
    # slow tonal drift
    tone = nb.noise(nb.vm('ADD', P, (s, s * 0.7, s * 1.3)), scale=0.11, detail=2, rough=0.55, out='Color')
    t1, t2, t3 = nb.sep(tone)
    dark = nb.vm('MULTIPLY', base, (0.86, 0.845, 0.80))
    light = nb.vm('MULTIPLY', base, (1.03, 1.035, 1.045))
    col = nb.mixc(nb.mul(nb.remap(t1, 0.35, 0.68, 0.0, 1.0), tone_var / 0.08 * 0.55), base, dark)
    col = nb.mixc(nb.mul(nb.remap(t2, 0.5, 0.75, 0.0, 1.0), tone_var / 0.08 * 0.35), col, light)
    nb.set(bsdf, 'Base Color', col)
    # satin roughness
    lf = nb.noise(nb.vm('ADD', P, (s + 3.0, 1.0, s * 2.0)), scale=0.32, detail=2, rough=0.5)
    rr = nb.add(rough, nb.remap(lf, 0.32, 0.68, -lf_rough, lf_rough))
    rr = nb.madd(nb.sub(t3, 0.5), 0.04, rr)
    bru = nb.noise(nb.vec(nb.mul(u, 0.3), nb.mul(v, 50.0), s), scale=1.0, detail=4, rough=0.6)
    rr = nb.madd(nb.sub(bru, 0.5), 0.03, rr)
    if rnd is not None:
        rr = nb.madd(nb.sub(rnd, 0.5), 0.06, rr)
    sc_h = None
    if scratches > 0:
        for k, rot in enumerate(((0, 0, 23), (25, 0, 118))):
            Pk = nb.mapping(P, loc=(s * 3 + k * 11, k * 5.0, 0), rot_deg=rot, scale=(0.16, 3.5, 0.16))
            n = nb.noise(Pk, scale=1.0, detail=1.5, rough=0.4)
            line = nb.sub(1.0, nb.ss(nb.ab(nb.sub(n, 0.5)), 0.0, 0.007))
            sc_h = line if sc_h is None else nb.mx(sc_h, line)
        sc_h = nb.mul(sc_h, nb.ss(t2, 0.45, 0.6))
        rr = nb.madd(sc_h, 0.06 * scratches, rr)
    if pol is not None:
        # polished part: smooth but not a mirror, a faint slow variation and very fine marks
        lfp = nb.noise(nb.vm('ADD', P, (s + 7.0, 2.0, 1.0)), scale=0.25, detail=2, rough=0.5)
        rp = nb.add(rough_pol, nb.remap(lfp, 0.32, 0.68, -0.012, 0.012))
        rr = nb.lerp(rr, rp, pol)
    nb.set(bsdf, 'Roughness', nb.clamp01(rr))
    if aniso > 0:
        tg = nb.node('ShaderNodeTangent', {'direction_type': 'UV_MAP', 'uv_map': 'UVMap'})
        an = aniso if pol is None else nb.mul(nb.sub(1.0, pol), aniso)
        nb.set(bsdf, 'Anisotropic', an)
        nb.set(bsdf, 'Anisotropic Rotation', 0.25)
        nb.set(bsdf, 'Tangent', tg.outputs['Tangent'])
    grain = nb.noise(P, scale=9.0, detail=2, rough=0.6)
    h = nb.mul(nb.sub(grain, 0.5), micro)
    if brush > 0:
        bh = nb.mul(nb.sub(bru, 0.5), brush)
        if pol is not None:
            bh = nb.mul(bh, nb.sub(1.0, pol))
        h = nb.add(h, bh)
    if sc_h is not None:
        sh = nb.mul(sc_h, -0.6 * scratches)
        if pol is not None:
            sh = nb.mul(sh, nb.sub(1.0, nb.mul(pol, 0.8)))
        h = nb.add(h, sh)
    nb.set(bsdf, 'Normal', nb.bump(h, strength=1.0, distance=0.004))
    return mat


def hero_slate(base=0.05, seed=3.0, tone=1.0):
    """Honed dark slate, colour-neutral (a hair warm so it sits with onyx #121211): quiet
    mottling, fine grain, faint cleft relief, rare mineral flecks, low satin sheen."""
    mat, nt, bsdf, nb = pb._new_mat('hero_slate')
    P = nb.mapping(pb._coords(nb, 'Object'), loc=(seed * 9.0, seed * 4.0, 0))
    c = base * tone
    col0 = (c, c * 0.985, c * 0.96)
    Pc = nb.mapping(P, rot_deg=(0, 0, 18), scale=(0.35, 1.0, 1.0))
    cleft = nb.noise(Pc, scale=0.06, detail=5, rough=0.6, dist=0.6)
    riven = nb.noise(nb.mapping(P, rot_deg=(0, 0, 18), scale=(0.5, 1.0, 1.0)), scale=0.5, detail=3, rough=0.55)
    grain = nb.noise(P, scale=6.0, detail=3, rough=0.6)
    fine = nb.noise(P, scale=40.0, detail=1, rough=0.5)
    mott = nb.noise(nb.vm('ADD', P, (3.0, 7.0, 0)), scale=0.04, detail=4, rough=0.6)
    vein = nb.noise(nb.mapping(P, rot_deg=(0, 0, 18), scale=(0.15, 1.0, 1.0)), scale=0.9, detail=2, rough=0.5)
    glint = nb.ss(nb.white(nb.vm('FLOOR', nb.vm('MULTIPLY', P, (12.0, 12.0, 12.0)))), 0.993, 1.0)
    f = nb.madd(nb.sub(mott, 0.5), 0.55, 1.0)
    f = nb.mul(f, nb.madd(nb.sub(grain, 0.5), 0.45, 1.0))
    f = nb.mul(f, nb.madd(nb.sub(riven, 0.5), 0.25, 1.0))
    f = nb.mul(f, nb.madd(nb.ss(vein, 0.62, 0.7), 0.12, 1.0))
    f = nb.madd(glint, 0.5, f)
    nb.set(bsdf, 'Base Color', nb.mulc(col0, f))
    rr = nb.madd(nb.sub(mott, 0.5), 0.12, 0.66)
    rr = nb.madd(nb.sub(fine, 0.5), 0.10, rr)
    rr = nb.madd(glint, -0.25, rr)
    nb.set(bsdf, 'Roughness', nb.clamp01(rr))
    nb.set(bsdf, 'Specular IOR Level', 0.30)
    h = nb.madd(riven, 0.25, nb.mul(cleft, 1.2))
    h = nb.madd(grain, 0.06, h)
    h = nb.madd(fine, 0.015, h)
    nb.set(bsdf, 'Normal', nb.bump(h, strength=1.0, distance=0.12))
    return mat


def hero_linen(seed=11.0, tone=1.0, rotation_deg=7.0):
    """Rev-2 linen: neutral albedo (c, 0.99c, 0.97c), thread pitch jittered +-20 % (1D warps per
    axis), thread width 0.7-1.3x per thread, frequent slubs, weave relief cut ~30 %."""
    mat, nt, bsdf, nb = pb._new_mat('hero_linen2')
    P = nb.mapping(pb._coords(nb, 'Object'), rot_deg=(0, 0, rotation_deg))
    x, y, z = nb.sep(P)
    s = float(seed)
    pw, pf = 0.46, 0.50
    # 1D warps: local pitch changes +-20 % (derivative of the warp ~0.2)
    wx = nb.noise(nb.vec(nb.mul(x, 0.55), s, 0.0), scale=1.0, detail=2, rough=0.5)
    wy = nb.noise(nb.vec(s + 4.0, nb.mul(y, 0.55), 0.0), scale=1.0, detail=2, rough=0.5)
    slow = nb.noise(nb.vec(nb.mul(x, 0.05), nb.mul(y, 0.05), s), scale=1.0, detail=3, rough=0.6, out='Color')
    sx_, sy_, _ = nb.sep(slow)
    xw = nb.add(nb.madd(nb.sub(wx, 0.5), 0.55, x), nb.mul(nb.sub(sx_, 0.5), 0.6))
    yw = nb.add(nb.madd(nb.sub(wy, 0.5), 0.55, y), nb.mul(nb.sub(sy_, 0.5), 0.6))
    X = nb.div(xw, pw)
    Y = nb.div(yw, pf)
    i = nb.flo(X)
    j = nb.flo(Y)
    fx = nb.sub(nb.sub(X, i), 0.5)
    fy = nb.sub(nb.sub(Y, j), 0.5)
    ew = nb.madd(nb.m('COSINE', nb.mul(nb.sub(nb.sub(Y, 0.5), i), math.pi)), 0.5, 0.5)
    ef = nb.madd(nb.m('COSINE', nb.mul(nb.sub(nb.sub(X, 1.5), j), math.pi)), 0.5, 0.5)
    # per-thread width 0.7-1.3x and slubs (3-5 per 10 mm along each thread)
    rw = nb.white(nb.vec(i, s, 1.0))
    rf = nb.white(nb.vec(j, s, 2.0))
    snw = nb.noise(nb.vec(nb.add(nb.mul(i, 1.37), s), nb.div(y, 1.1), 0.0), scale=1.0, detail=1.5)
    snf = nb.noise(nb.vec(nb.div(x, 1.1), nb.add(nb.mul(j, 1.37), s + 50.0), 0.0), scale=1.0, detail=1.5)
    thw = nb.ss(snw, 0.58, 0.68)
    thf = nb.ss(snf, 0.58, 0.68)
    ww = nb.mul(0.86, nb.mul(nb.madd(rw, 0.6, 0.7), nb.madd(thw, 0.35, 1.0)))
    wf = nb.mul(0.86, nb.mul(nb.madd(rf, 0.6, 0.7), nb.madd(thf, 0.35, 1.0)))
    qw = nb.div(fx, nb.mn(ww, 1.25))
    qf = nb.div(fy, nb.mn(wf, 1.25))
    pwp = nb.m('MULTIPLY_ADD', nb.mul(qw, qw), -4.0, 1.0, clamp=True)
    pfp = nb.m('MULTIPLY_ADD', nb.mul(qf, qf), -4.0, 1.0, clamp=True)
    hw = nb.mul(pwp, nb.madd(ew, 0.6, 0.4))
    hf = nb.mul(pfp, nb.madd(ef, 0.6, 0.4))
    h = nb.mx(hw, hf)
    mask = nb.gt(hw, hf)
    fuzz = nb.noise(nb.vec(nb.mul(x, 14.0), nb.mul(y, 14.0), s + 2), scale=1.0, detail=1.5, rough=0.6)
    c = 0.034 * tone
    base = nb.mixc(mask, (c * 0.95, c * 0.94, c * 0.92), (c, c * 0.99, c * 0.97))
    tone_t = nb.lerp(nb.madd(rf, 0.5, nb.mul(thf, 0.5)), nb.madd(rw, 0.5, nb.mul(thw, 0.5)), mask)
    f = nb.madd(nb.sub(tone_t, 0.5), 0.45, 1.0)
    f = nb.mul(f, nb.madd(nb.sub(fuzz, 0.5), 0.5, 1.0))
    f = nb.mul(f, nb.madd(h, 0.18, 0.82))
    bl = nb.noise(P, scale=0.03, detail=3, rough=0.6)
    f = nb.mul(f, nb.madd(nb.sub(bl, 0.5), 0.3, 1.0))
    nb.set(bsdf, 'Base Color', nb.mulc(base, f))
    nb.set(bsdf, 'Roughness', 0.9)
    nb.set(bsdf, 'Specular IOR Level', 0.0)
    nb.set(bsdf, 'Sheen Weight', 0.25)
    nb.set(bsdf, 'Sheen Roughness', 0.45)
    height = nb.madd(nb.sub(fuzz, 0.5), 0.8, h)
    nb.set(bsdf, 'Normal', nb.bump(height, strength=1.0, distance=0.03))
    return mat


def grey_card_mat():
    mat, nt, bsdf, nb = pb._new_mat('grey_card_18')
    nb.set(bsdf, 'Base Color', (0.18, 0.18, 0.18))
    nb.set(bsdf, 'Roughness', 1.0)
    nb.set(bsdf, 'Specular IOR Level', 0.0)
    return mat


# ---------------------------------------------------------------------------------------------
# models (local SDF variants of pblib's, built and cached with pblib's mesher)
# ---------------------------------------------------------------------------------------------
def _with_polish(ob, polish):
    me = ob.data
    at = me.attributes.new('polish', 'FLOAT', 'POINT')
    at.data.foreach_set('value', np.ascontiguousarray(polish, dtype=np.float32))
    return ob


def hero_signet(material, inner_d=18.2, face_l=13.0, face_w=11.0, face_t=2.2, shank_w=3.0,
                shank_t=1.8, fillet=1.3, edge_r=0.5, res=0.05, name='brockton_signet'):
    """The Brockton (pblib geometry) with the face plate filleted into the shoulders (~fillet mm
    right up to just under the face edge) so head and shank read as one casting.  One material;
    the 'polish' attribute marks the flat face and the upper half of its eased edge."""
    p = dict(ri=inner_d / 2, b=face_l / 2, a=face_w / 2, ft=face_t, wb=shank_w, tb=shank_t,
             fil=fillet, re=edge_r, v=3)

    def build():
        ri, a, b = p['ri'], p['a'], p['b']
        ztop = ri + p['ft']
        Hh = 4.6
        wt, tt = 10.0, 2.7
        re = p['re']

        def sdf(x, y, z):
            rho = np.sqrt(x * x + z * z) + 1e-9
            c = z / rho
            t = np.clip((c + 1.0) * 0.5, 0, 1)
            sw = t ** 6
            st = (t * t * (3 - 2 * t)) ** 1.7
            W = p['wb'] + (wt - p['wb']) * sw
            T = p['tb'] + (tt - p['tb']) * st
            u = rho - ri - T / 2
            d_sh = pb._sd_round_rect(u, y, T / 2, W / 2, np.minimum(0.62, 0.42 * T))
            d_sh = pb._smax(d_sh, z - (ztop - 0.5), 0.3)
            zz = z - (ztop - Hh / 2)
            sh = 1.0 - 0.07 * np.clip((ztop - z) / 2.2, 0, 1)
            de = pb._sd_ellipse(x, y, a * sh, b * sh)
            wx = de + re
            wy = np.abs(zz) - Hh / 2 + re
            d_hd = np.hypot(np.maximum(wx, 0), np.maximum(wy, 0)) + np.minimum(np.maximum(wx, wy), 0) - re
            # fillet: ~p['fil'] mm up to ~1.1 mm under the face, easing to 0.35x at the face edge
            kz = np.clip((ztop - 0.2 - z) / 0.9, 0.0, 1.0)
            kz = p['fil'] * (0.35 + 0.65 * kz * kz * (3 - 2 * kz)) + 1e-4
            hh = np.clip(0.5 + 0.5 * (d_hd - d_sh) / kz, 0.0, 1.0)
            d = d_hd + (d_sh - d_hd) * hh - kz * hh * (1.0 - hh)
            d = pb._smax(d, ri - rho, 0.3)
            return d

        bmin = (-(ri + 3.5), -(b + 0.8), -(ri + p['tb'] + 0.5))
        bmax = (ri + 3.5, b + 0.8, ztop + 0.4)
        V, F, N = pb.sdf_mesh_arrays(sdf, bmin, bmax, res)
        th = np.arctan2(V[:, 0], V[:, 2])
        UV = np.stack([th * ri, V[:, 1]], 1)
        zt = V[:, 2]
        q = np.clip((zt - (ztop - 0.42)) / 0.24, 0, 1)
        pol = q * q * (3 - 2 * q)
        return dict(V=V, F=F, N=N, UV=UV, P=pol)

    data = pb._cached(('hero_signet', p, res), build)
    ob = pb._mesh_from_arrays(name, data['V'], data['F'], data['N'], data['UV'], None, [material])
    return _with_polish(ob, data['P'])


PEND = dict(D=20.0, t=2.0, sag=0.7, rf=0.8, rb=0.4, Rb=1.95, rbw=0.5)


def _pend_geom(pp=PEND):
    R = pp['D'] / 2
    Rs = (R * R + pp['sag'] ** 2) / (2 * pp['sag'])
    cz = pp['t'] - Rs
    rim = pp['t'] - pp['sag']
    yb = R + pp['Rb'] - 0.35
    zb = rim / 2
    return R, Rs, cz, rim, yb, zb


def hero_pendant(material, res=0.045, name='bellwoods_pendant'):
    """The Bellwoods as one continuous dome: 20 mm disc, 2.0 mm at the centre, spherical dome
    with 0.7 mm sagitta rolling into a 0.8 mm front edge radius (0.4 mm at the back), no inner
    step.  Soldered 5 mm loop bail at +Y, hole axis along X.  'polish' = 1 on the disc, blending
    to 0 (satin) across the solder joint onto the bail."""
    pp = dict(PEND, v=2)

    def build():
        R, Rs, cz, rim, yb, zb = _pend_geom(PEND)
        rf, rb, Rb, rbw = PEND['rf'], PEND['rb'], PEND['Rb'], PEND['rbw']

        def rint(qa, qb):
            return np.hypot(np.maximum(qa, 0), np.maximum(qb, 0)) + np.minimum(np.maximum(qa, qb), 0)

        def sdf(x, y, z):
            r = np.hypot(x, y)
            d_front = rint(r - (R - rf), np.sqrt(r * r + (z - cz) ** 2) - (Rs - rf)) - rf
            d_back = rint(r - (R - rb), rb - z) - rb
            d = np.maximum(d_front, d_back)
            qb = np.hypot(y - yb, z - zb) - Rb
            db = np.hypot(qb, x) - rbw
            return pb._smin(d, db, 0.45)

        top_y = yb + Rb + rbw
        bmin = (-R - 0.3, -R - 0.3, zb - Rb - rbw - 0.3)
        bmax = (R + 0.3, top_y + 0.3, PEND['t'] + 0.3)
        V, F, N = pb.sdf_mesh_arrays(sdf, bmin, bmax, res)
        r = np.hypot(V[:, 0], V[:, 1])
        q = np.clip((r - (R + 0.05)) / 0.6, 0, 1)
        pol = 1.0 - q * q * (3 - 2 * q)
        # UV: disc planar; bail = arc length around the loop (brushing along the wire)
        bail = r > R + 0.2
        ang = np.arctan2(V[:, 2] - zb, V[:, 1] - yb)
        UV = np.stack([np.where(bail, ang * Rb, V[:, 0]), np.where(bail, V[:, 0], V[:, 1])], 1)
        return dict(V=V, F=F, N=N, UV=UV, P=pol)

    data = pb._cached(('hero_pendant', pp, res), build)
    ob = pb._mesh_from_arrays(name, data['V'], data['F'], data['N'], data['UV'], None, [material])
    return _with_polish(ob, data['P'])


def pendant_bail_frame(pend):
    R, Rs, cz, rim, yb, zb = _pend_geom()
    M = pend.matrix_world
    c = M @ Vector((0, yb, zb))
    ax = (M.to_3x3() @ Vector((1, 0, 0))).normalized()
    return c, ax, PEND['Rb'] - PEND['rbw'], PEND['Rb'] + PEND['rbw']


# ---------------------------------------------------------------------------------------------
# chain: variable pitch, rolled with smooth jitter, twists, wobble
# ---------------------------------------------------------------------------------------------
def _smooth_noise(n, rng, corr=4.0):
    x = rng.normal(0, 1, n + 40)
    k = np.exp(-0.5 * (np.arange(-12, 13) / corr) ** 2)
    y = np.convolve(x, k / np.sqrt((k * k).sum()), 'same')[20:20 + n]
    return y / max(np.abs(y).max(), 1e-9)


def hero_chain(points, material, bail_xy, seed=5, L=2.5, W=1.85, w=0.55, roll=45.0, roll_jitter=10.0,
               pitch_jitter=0.03, twists_mm=(), twist_len=4.5, name='hero_chain', ground_fn=None,
               lift_fn=None):
    """Surface cable chain along `points` (N x 3; z = surface height) like pblib.cable_chain, plus:
    per-link pitch +-pitch_jitter, a smooth roll wander of +-roll_jitter deg (correlated over a few
    links so neighbours keep their 90 deg), and twists at signed arc positions (mm from the bail,
    - = left arm) where the roll swings to 0 so one link lies flat and the next stands on edge."""
    rng = np.random.default_rng(seed)
    dense = pb._resample(points, 0.05)
    p0 = 0.5 * (L / 2.0 + (L - 2 * w))
    J = [dense[0]]
    i = 0
    cur = dense[0]
    n = len(dense)
    while True:
        pitch = p0 * (1.0 + pitch_jitter * rng.uniform(-1, 1))
        j = i + 1
        while j < n and np.linalg.norm(dense[j] - cur) < pitch:
            j += 1
        if j >= n:
            break
        a, b = dense[j - 1], dense[j]
        d = b - a
        f = a - cur
        A_, B_, C_ = d @ d, 2 * f @ d, f @ f - pitch * pitch
        t = (-B_ + math.sqrt(max(B_ * B_ - 4 * A_ * C_, 0))) / (2 * A_)
        cur = a + np.clip(t, 0, 1) * d
        J.append(cur)
        i = j - 1
    J = np.array(J)
    nl = len(J) - 1
    C = (J[:-1] + J[1:]) / 2
    seg = np.linalg.norm(np.diff(J, axis=0), axis=1)
    s_arc = np.concatenate([[0], np.cumsum(seg)])[:-1] + seg / 2
    kb = int(np.argmin(np.linalg.norm(C[:, :2] - np.asarray(bail_xy)[None], axis=1)))
    s_rel = s_arc - s_arc[kb]
    rollv = roll + roll_jitter * _smooth_noise(nl, rng, 3.0) + rng.normal(0, 1.5, nl)
    for tw in twists_mm:
        rollv = rollv - 45.0 * np.exp(-0.5 * ((s_rel - tw) / twist_len) ** 2)
    up = np.array([0, 0, 1.0])
    me = pb.link_mesh(L, W, w, name + '_linkmesh')
    me.materials.append(material)
    half_c = (W - w) / 2

    def frame(a, b, k):
        X = b - a
        X /= np.linalg.norm(X)
        N0 = up - (up @ X) * X
        N0 /= np.linalg.norm(N0)
        Z = pb._rot_about(N0, X, math.radians(rollv[k] + 90.0 * (k % 2)))
        Z -= (Z @ X) * X
        Z /= np.linalg.norm(Z)
        return X, np.cross(Z, X), Z

    # pass 1: the rest height each link needs on its own (45 deg: 0.735 mm; flat 0.275; on edge
    # 0.925).  Joints take the higher of their two links, so where a link stands on edge its
    # flat neighbours ride up onto it (tilted), as real cable chain does at a twist.
    e = np.empty(nl)
    for k in range(nl):
        X, Y, Z = frame(J[k], J[k + 1], k)
        e[k] = abs(Y @ up) * half_c + w / 2
    jh = np.empty(nl + 1)
    jh[0], jh[-1] = e[0], e[-1]
    jh[1:-1] = np.maximum(e[:-1], e[1:])
    J3 = J.copy()
    J3[:, 2] += jh
    links, frames = [], []
    for k in range(nl):
        a, b = J3[k], J3[k + 1]
        X, Y, Z = frame(a, b, k)
        c = (a + b) / 2
        M = Matrix(((X[0], Y[0], Z[0], c[0]), (X[1], Y[1], Z[1], c[1]), (X[2], Y[2], Z[2], c[2]), (0, 0, 0, 1)))
        ob = bpy.data.objects.new('%s_%04d' % (name, k), me)
        ob.matrix_world = M
        pb._link(ob)
        links.append(ob)
        frames.append((c, X, Y, Z))
    mc, bad = pb.chain_clearance(frames, L, W, w, report=True)
    if bad:
        worst = sorted(bad, key=lambda b: b[2])[:10]
        print('[hero] worst overlaps (link, dk, mm, s_rel mm, xy):',
              [(k, dk, c, round(float(s_rel[k]), 1), tuple(np.round(C[k, :2], 1))) for k, dk, c in worst])
    print('[hero] chain: %d links, pitch %.3f +-%d%%, min wire clearance %.3f mm%s' % (
        nl, p0, round(pitch_jitter * 100), mc, ('  overlaps: %s' % bad[:8]) if bad else ''))
    bpy.context.view_layer.update()
    return dict(links=links, joints=J, centres=C, s_rel=s_rel, min_clearance=mc, roll=rollv)


# ---------------------------------------------------------------------------------------------
# the set
# ---------------------------------------------------------------------------------------------
def build_set(s=SET, greycard=False):
    if s['ground'] == 'linen':
        gm = hero_linen(tone=s['ground_tone'])
    else:
        gm = hero_slate(base=s['slate_base'], tone=s['ground_tone'])
    g = pb.ground(gm, size=(1200, 1200), location=(0, 0))
    satin = hero_metal('hero_ring_brass', seed=0.13, polish_attr=True)
    ring = hero_signet(satin)
    pb.set_pose(ring, (s['ring_loc'][0], s['ring_loc'][1], 0), (0, 0, s['ring_rz']))
    pb.rest_on_ground(ring, sink=s['ring_sink'])
    pend = hero_pendant(hero_metal('hero_pendant_brass', seed=0.44, polish_attr=True))
    pend.rotation_euler = (0, 0, math.radians(s['pendant_rot']))
    pend.location = (s['pendant_center'][0], s['pendant_center'][1], 0)
    bpy.context.view_layer.update()
    tilt = pb.settle(pend, 0.0)
    c, ax, r_in, r_out = pendant_bail_frame(pend)
    pc = np.array(c)
    ax = np.array(ax)
    ax[2] = 0
    ax /= np.linalg.norm(ax)
    yv = np.array([-ax[1], ax[0], 0.0])
    if (pc[:2] - np.array(s['pendant_center'])) @ yv[:2] < 0:
        yv = -yv

    def bf(u, w_):
        return pc[:2] + ax[:2] * u + yv[:2] * w_

    left = [bf(-1.5, 0.0), bf(-5.0, 0.6)] + [np.array(p) for p in s['arm_left']]
    right = [bf(1.5, 0.0), bf(5.0, 0.6)] + [np.array(p) for p in s['arm_right']]
    pts = np.array(list(reversed(left)) + [pc[:2]] + right)
    # lateral wobble away from the bail (the path is not a perfect spline)
    cs = s['chain']
    dense = pb._resample(np.column_stack([pts, np.zeros(len(pts))]), 0.4)
    tang = np.gradient(dense[:, :2], axis=0)
    tang /= np.linalg.norm(tang, axis=1)[:, None] + 1e-12
    nrm = np.stack([-tang[:, 1], tang[:, 0]], 1)
    arc = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(dense[:, :2], axis=0), axis=1))])
    db = np.linalg.norm(dense[:, :2] - pc[None, :2], axis=1)
    rng = np.random.default_rng(cs['seed'] + 100)

    def smooth_rand(lam, amp):
        kn = np.arange(-2 * lam, arc[-1] + 3 * lam, lam)
        val = rng.normal(0, 1, len(kn))
        f = np.interp(arc, kn, val)
        sig = max(1, int(round(lam / 2 / 0.4)))
        k = np.exp(-0.5 * (np.arange(-3 * sig, 3 * sig + 1) / sig) ** 2)
        f = np.convolve(np.pad(f, 3 * sig, mode='edge'), k / k.sum(), 'valid')
        return amp * f / max(np.abs(f).max(), 1e-9)
    wob = smooth_rand(7.0, cs['wobble'][0]) + smooth_rand(22.0, cs['wobble'][1])
    tt = np.clip((db - 7.0) / 8.0, 0, 1)
    dense[:, :2] += nrm * (wob * tt * tt * (3 - 2 * tt))[:, None]
    z_hole_bottom = pc[2] - r_in
    t = np.clip((db - 1.2) / 5.5, 0, 1)
    lift = z_hole_bottom * (1 - t ** 2 * (3 - 2 * t))
    dense[:, 2] = np.maximum(lift, 0.0)
    chain = hero_chain(dense[::2], hero_metal('hero_chain_brass', seed=0.57, brush=0.4, per_object=True),
                       pc[:2], seed=cs['seed'], roll_jitter=cs['roll_jitter'], pitch_jitter=cs['pitch_jitter'],
                       twists_mm=cs['twists_mm'], twist_len=cs['twist_len'])
    gc = None
    if greycard:
        V = np.array([[-9, -9, 0], [9, -9, 0], [9, 9, 0], [-9, 9, 0]], float)
        gc = pb._mesh_from_arrays('grey_card', V, np.array([[0, 1, 2, 3]]), None, V[:, :2].copy(),
                                  materials=[grey_card_mat()])
        gc.location = (-34.0, -14.0, 0.05)
        gc.rotation_euler = (0, 0, math.radians(-12))
    bpy.context.view_layer.update()
    # ring vs chain footprint check
    Wv = pb.world_vertices(ring)
    low = Wv[Wv[:, 2] < 3.0][:, :2]
    Jc = chain['centres'][:, :2]
    dmin = np.sqrt(((Jc[:, None, :] - low[None, ::4, :]) ** 2).sum(2)).min()
    print('[hero] pendant tilt %.1f deg; chain-to-ring footprint min xy distance %.2f mm' % (tilt, dmin))
    return dict(ground=g, ring=ring, pendant=pend, chain=chain, bail=pc, greycard=gc)


# ---------------------------------------------------------------------------------------------
# light
# ---------------------------------------------------------------------------------------------
def _collection(name, objs):
    c = bpy.data.collections.new(name)
    for o in objs:
        c.objects.link(o)
    return c


def ramp_card(name, center, direction, distance, size, angle_deg, ramp_w, e_max, e_min, temperature,
              offset=(0.0, 0.0), receivers=None, opaque_from=None):
    """Glossy-only graded card: a plane `distance` mm from `center` along `direction`, facing it.
    Emission ramps from e_max to e_min across a band `ramp_w` mm wide, the band's axis rotated
    angle_deg from the card's horizontal (card +X is the viewer's left seen from `center`, +Y up).
    Outer 12 % feathered.  receivers: collection the card is light-linked to (only they see it)."""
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
    u, v, _ = nb.sep(pb._uv(nb))
    th = math.radians(angle_deg)
    sxm = nb.sub(nb.mul(nb.sub(u, 0.5), sx), offset[0])
    sym = nb.sub(nb.mul(nb.sub(v, 0.5), sy), offset[1])
    sc = nb.add(nb.mul(sxm, math.cos(th)), nb.mul(sym, math.sin(th)))
    g = nb.ss(sc, -ramp_w / 2.0, ramp_w / 2.0)
    e = nb.add(e_min, nb.mul(g, e_max - e_min))
    fe = nb.mul(nb.ss(nb.mn(u, nb.sub(1.0, u)), 0.0, 0.12), nb.ss(nb.mn(v, nb.sub(1.0, v)), 0.0, 0.12))
    nb.set(em, 'Strength', nb.mul(e, fe))
    # emission + clear transparency: objects the card is not light-linked to see straight through
    # it (to their own card) instead of a black panel; linked receivers see its emission
    tr = nb.node('ShaderNodeBsdfTransparent')
    if opaque_from is None:
        add = nb.node('ShaderNodeAddShader')
        nb.L.new(em.outputs[0], add.inputs[0])
        nb.L.new(tr.outputs[0], add.inputs[1])
        nb.L.new(add.outputs[0], out.inputs['Surface'])
    else:
        # opaque (a real graded card) for rays arriving from around `opaque_from` (the piece it
        # serves); clear for rays from anywhere else, so the other piece sees its own card
        pt, half = opaque_from
        geo = nb.node('ShaderNodeNewGeometry')
        to_p = nb.vm('NORMALIZE', nb.vm('SUBTRACT', tuple(pt), geo.outputs['Position']))
        cosv = nb.vm('DOT_PRODUCT', to_p, geo.outputs['Incoming'])
        opq = nb.gt(cosv, math.cos(math.radians(half)))
        mix = nb.node('ShaderNodeMixShader')
        nb.set(mix, 0, opq)
        nb.L.new(tr.outputs[0], mix.inputs[1])
        nb.L.new(em.outputs[0], mix.inputs[2])
        nb.L.new(mix.outputs[0], out.inputs['Surface'])
    try:
        mat.cycles.emission_sampling = 'NONE'
    except Exception:
        pass
    ob = pb._mesh_from_arrays(name, V, np.array([[0, 1, 2, 3]]), None, UV, materials=[mat])
    ob.location = Vector(center) + Vector(direction).normalized() * distance
    pb._aim(ob, center)
    for k in ('visible_camera', 'visible_diffuse', 'visible_shadow', 'visible_transmission',
              'visible_volume_scatter'):
        setattr(ob, k, False)
    ob.visible_glossy = True
    if receivers is not None:
        ob.light_linking.receiver_collection = receivers
    return ob


def hero_env(strength=0.3, temperature=5000.0, key_az=-62.0):
    """Glossy-only world: soft overhead dome brighter toward the key side, a low key-side strip,
    dark toward the camera and on the side opposite the key (no opposite strip: flagged)."""
    w = bpy.context.scene.world
    nt = w.node_tree
    nb = pb.NB(nt)
    bg = nt.nodes.get('Background')
    out = nt.nodes.get('World Output')
    lp = nb.node('ShaderNodeLightPath')
    tc = nb.node('ShaderNodeTexCoord')
    d = nb.vm('NORMALIZE', tc.outputs['Generated'])
    dz = nb.sep(d)[2]

    def lobe(az, el, half):
        c = tuple(pb._sph(az, el, 1.0))
        cosv = nb.vm('DOT_PRODUCT', d, c)
        return nb.ss(cosv, math.cos(math.radians(half * 1.6)), math.cos(math.radians(half * 0.4)))

    L = nb.madd(nb.ss(dz, 0.35, 0.9), 0.55, 0.025)
    L = nb.madd(lobe(key_az, 28.0, 30.0), 0.7, L)
    L = nb.madd(lobe(180.0, 18.0, 35.0), 0.25, L)
    L = nb.mul(L, nb.madd(lobe(0.0, 15.0, 45.0), -0.8, 1.0))
    L = nb.mul(L, nb.madd(lobe(-key_az, 20.0, 45.0), -0.85, 1.0))
    bb = nb.node('ShaderNodeBlackbody')
    nb.set(bb, 'Temperature', temperature)
    bg2 = nb.node('ShaderNodeBackground')
    nb.set(bg2, 'Color', bb.outputs[0])
    nb.set(bg2, 'Strength', nb.mul(L, strength))
    ms = nb.node('ShaderNodeMixShader')
    nb.set(ms, 0, lp.outputs['Is Glossy Ray'])
    nb.L.new(bg.outputs[0], ms.inputs[1])
    nb.L.new(bg2.outputs[0], ms.inputs[2])
    nb.L.new(ms.outputs[0], out.inputs['Surface'])


def key_area(k):
    """The key: one 300 x 400 mm softbox (warm-neutral, 5000 K) from camera-left.  Light-sampled
    only (no MIS), so its reflection in the metal goes through shadow rays and therefore through
    the graded top scrim too: metal outside the pool does not see the softbox, as with a real
    flag.  intensity 1.0 = a white card facing the light at the target reads scene-linear 1.0."""
    ob = pb.area_light('hero_key', k['target'], k['azimuth_deg'], k['elevation_deg'], k['distance'],
                       k['size'], k['intensity'], k['temperature'], k['spread_deg'])
    ob.data.cycles.use_multiple_importance_sampling = False
    ob.visible_camera = False
    return ob


def top_scrim(k):
    """Graded scrim (a 'cutter' flag) z_g mm above the table, between the key and the set.  It
    shapes the key into a soft pool: clear within r0 of the pool centre, falling to t_min by r1
    (its pattern is offset toward the light by z_g / tan(elevation), so it lands on the table where
    intended).  Seen only by shadow rays: invisible to camera, reflections and bounce light."""
    zg = k['scrim_z']
    h = Vector(pb._sph(k['azimuth_deg'], 0.0, 1.0))
    off = k.get('scrim_off_scale', 1.0) * zg / math.tan(math.radians(k['elevation_deg']))
    pc = k['pool_center']
    c = Vector((pc[0], pc[1], zg)) + h * off
    V = np.array([[-700, -700, 0], [700, -700, 0], [700, 700, 0], [-700, 700, 0]], float)
    mat, nt, bsdf, nb = pb._new_mat('hero_scrim_mat')
    o = nt.nodes.get('Material Output')
    nt.nodes.remove(bsdf)
    tr = nb.node('ShaderNodeBsdfTransparent')
    x0_, y0_, _ = nb.sep(pb._coords(nb, 'Object'))
    ph = math.radians(k.get('pool_rot_deg', 0.0))      # + turns the long (back) axis toward +x
    x = nb.sub(nb.mul(x0_, math.cos(ph)), nb.mul(y0_, math.sin(ph)))
    y = nb.add(nb.mul(x0_, math.sin(ph)), nb.mul(y0_, math.cos(ph)))
    ax, ayb, ayf = k['pool_axes']          # x half-axis scale; y scale behind / in front of centre
    ay = nb.add(ayf, nb.mul(nb.gt(y, 0.0), ayb - ayf))
    r = nb.sqrt(nb.add(nb.mul(nb.div(x, ax), nb.div(x, ax)), nb.mul(nb.div(y, ay), nb.div(y, ay))))
    T = nb.add(k['t_min'], nb.mul(nb.sub(1.0, nb.ss(r, k['r0'], k['r1'])), 1.0 - k['t_min']))
    nb.set(tr, 'Color', nb.vec(T, T, T))
    nb.L.new(tr.outputs[0], o.inputs['Surface'])
    ob = pb._mesh_from_arrays('hero_scrim', V, np.array([[0, 1, 2, 3]]), None, V[:, :2].copy(), materials=[mat])
    ob.location = c
    for a in ('visible_camera', 'visible_diffuse', 'visible_glossy', 'visible_transmission',
              'visible_volume_scatter'):
        setattr(ob, a, False)
    ob.visible_shadow = True
    return ob


def light_set(st, s=SET, cam=None):
    k = s['key']
    key = key_area(k)
    scrim = top_scrim(k)
    ring_, pend_ = st['ring'], st['pendant']
    gf = s['ground_fill']
    fill = None
    if gf['intensity'] > 0:
        fill = pb.area_light('hero_table_fill', (0.0, 10.0, 0.0), gf['azimuth_deg'], gf['elevation_deg'],
                             gf['distance'], gf['size'], gf['intensity'], gf['temperature'], 180.0,
                             glossy_visible=False)
        fill.visible_camera = False
        tbl = [st['ground']] + ([st['greycard']] if st.get('greycard') is not None else [])
        fill.light_linking.receiver_collection = _collection('recv_table', tbl)
        # shadow linking: the pieces and chain shade the table fill; the key's scrim does not
        fill.light_linking.blocker_collection = _collection('block_fill', [ring_, pend_] + st['chain']['links'])
    ring, pend = st['ring'], st['pendant']
    rec_both = _collection('recv_pieces', [ring, pend])
    rec_ring = _collection('recv_ring', [ring])
    rec_pend = _collection('recv_pendant', [pend])
    cd = s['cards']
    tgt = (2.0, 4.0, 6.0)
    side = 1.0   # key on camera-left -> rim card on the right
    back = pb.reflector_card('hero_card_back', tgt, 180.0 - 14.0, 22.0, 300.0, (520.0, 150.0),
                             cd['back'], cd['temperature'], axis='V', power=None)
    rim = pb.reflector_card('hero_card_rim', tgt, side * 118.0, 18.0, 300.0, (90.0, 260.0),
                            cd['rim'], cd['temperature'], axis='U', power=None)
    cards_ = [back, rim]
    if cd.get('front', 0) > 0:
        # dim broad card beside the camera on the shadow side: the metal's dark sides reflect a
        # little neutral light (one bounce: brass brown) instead of only metal-on-metal olive
        cards_.append(pb.reflector_card('hero_card_front', tgt, 28.0, 14.0, 320.0, (420.0, 160.0),
                                        cd['front'], cd['temperature'], axis='U', power=None))
    for c in cards_:
        c.light_linking.receiver_collection = rec_both
    hero_env(s['env'], cd['temperature'], k['azimuth_deg'])
    cards = list(cards_)
    if cam is not None:
        # signet face: graded strip card across its mirror direction
        fc, m = face_mirror(ring, cam)
        f = s['face_card']
        cards.append(ramp_card('hero_face_card', fc, m, f['distance'], f['size'], f['angle_deg'],
                               f['ramp_w'], f['e_max'], f['e_min'], f['temperature'], f['offset'], rec_ring,
                               opaque_from=(tuple(fc - Vector((0, 0, 1.0))), 4.5)))
        pcen, pm = pendant_mirror(pend, cam)
        f = s['pendant_card']
        cards.append(ramp_card('hero_pendant_card', pcen, pm, f['distance'], f['size'], f['angle_deg'],
                               f['ramp_w'], f['e_max'], f['e_min'], f['temperature'], f['offset'], rec_pend,
                               opaque_from=(tuple(pcen), 5.0)))
    return dict(key=key, cards=cards)


def face_mirror(ring, cam):
    Wv = pb.world_vertices(ring)
    top = Wv[Wv[:, 2] > Wv[:, 2].max() - 0.05]
    fc = Vector(top.mean(0))
    vd = (fc - cam.location).normalized()
    return fc, Vector((vd.x, vd.y, -vd.z))


def pendant_mirror(pend, cam):
    """Dome apex of the (settled, tilted) pendant and the camera ray's mirror direction there."""
    pc = pend.matrix_world @ Vector((0.0, 0.0, PEND['t']))
    nrm = (pend.matrix_world.to_3x3() @ Vector((0, 0, 1))).normalized()
    vd = (pc - cam.location).normalized()
    m = vd - 2 * vd.dot(nrm) * nrm
    return pc, m


# ---------------------------------------------------------------------------------------------
# camera and focus
# ---------------------------------------------------------------------------------------------
def setup_camera(v, w, h):
    c = v['cam']
    dist = pb.frame_distance(c['frame_w'], 1.0, CAMERA['focal_mm'], aspect=w / h)
    cam = pb.camera(look_at=c['look_at'], distance=dist, elevation_deg=CAMERA['elevation_deg'],
                    azimuth_deg=CAMERA['azimuth_deg'], focal_mm=CAMERA['focal_mm'], fstop=22.0,
                    shift=c['shift'])
    bpy.context.view_layer.update()
    return cam


def _depths(cam, P):
    fwd = np.array((cam.matrix_world.to_3x3() @ Vector((0, 0, -1))).normalized())
    return (np.asarray(P) - np.array(cam.location)) @ fwd


def _blur_px(cam, s_f, N, d, final_w, final_h):
    f = cam.data.lens
    sensor_w = cam.data.sensor_width * (final_w / final_h if final_w < final_h else 1.0)
    A = f / N
    return A * f * np.abs(d - s_f) / (s_f * d) / sensor_w * final_w


def focus_signet(cam, st, final_w, final_h, s=SET):
    """Focus on the signet face's front edge; the widest f-number in fstop range that keeps the
    whole pendant within max_pendant_blur_px at the final size (f/32 at most; if even f/32 is
    not enough, the focus moves toward the pendant just far enough)."""
    ring, pend = st['ring'], st['pendant']
    me = ring.data
    pol = np.empty(len(me.vertices), np.float32)
    me.attributes['polish'].data.foreach_get('value', pol)
    Wv = pb.world_vertices(ring)
    face = Wv[pol > 0.9]
    dface = _depths(cam, face)
    s_f = float(dface.min())
    dp = _depths(cam, pb.world_vertices(pend))
    N = s['focus']['fstop']
    maxb = s['focus']['max_pendant_blur_px']
    face_front = s_f
    best = None
    for ds in np.arange(0.0, 15.01, 0.1):
        for sf in (face_front + ds, face_front - ds):
            if _blur_px(cam, sf, N, dp, final_w, final_h).max() <= maxb:
                best = sf
                break
        if best is not None:
            break
    s_f = best if best is not None else face_front
    print('[hero] depths: signet face front %.1f, pendant %.1f..%.1f mm; focus %.1f (nudge %+.1f)'
          % (face_front, dp.min(), dp.max(), s_f, s_f - face_front))
    cam.data.dof.focus_distance = s_f
    cam.data.dof.aperture_fstop = N * bpy.context.scene.unit_settings.scale_length
    info = dict(focus_mm=round(s_f, 1), fstop=float(N),
                pendant_blur_px_max=round(float(_blur_px(cam, s_f, N, dp, final_w, final_h).max()), 2),
                signet_blur_px_max=round(float(_blur_px(cam, s_f, N, _depths(cam, Wv), final_w, final_h).max()), 2),
                blur_px_40mm_behind=round(float(_blur_px(cam, s_f, N, np.array([s_f + 40.0]), final_w, final_h)[0]), 1),
                blur_px_80mm_behind=round(float(_blur_px(cam, s_f, N, np.array([s_f + 80.0]), final_w, final_h)[0]), 1))
    print('[hero] focus', info)
    return info


# ---------------------------------------------------------------------------------------------
# layout report (projected positions)
# ---------------------------------------------------------------------------------------------
def layout(cam, st):
    sc = bpy.context.scene

    def proj(P):
        out = []
        for p in P:
            q = world_to_camera_view(sc, cam, Vector(p))
            out.append((q.x, 1.0 - q.y))
        return np.array(out)

    def bbox(o):
        Q = proj(pb.world_vertices(o)[::7])
        return [round(float(Q[:, 0].min()), 3), round(float(Q[:, 1].min()), 3),
                round(float(Q[:, 0].max()), 3), round(float(Q[:, 1].max()), 3)]

    rb, pbx = bbox(st['ring']), bbox(st['pendant'])
    Cc = proj(st['chain']['centres'])
    inside = (Cc[:, 0] >= 0) & (Cc[:, 0] <= 1) & (Cc[:, 1] >= 0) & (Cc[:, 1] <= 1)
    exits = []
    for k in range(1, len(Cc)):
        if inside[k] != inside[k - 1]:
            q = Cc[k] if inside[k - 1] else Cc[k - 1]
            edge = 'top' if q[1] < 0 else 'bottom' if q[1] > 1 else 'left' if q[0] < 0 else 'right'
            a = Cc[k - 1] if inside[k - 1] else Cc[k]
            exits.append(dict(edge=edge, x=round(float(a[0]), 3), y=round(float(a[1]), 3)))
    bail = proj([st['bail']])[0]
    face = proj([face_mirror(st['ring'], cam)[0]])[0]
    info = dict(ring_bbox=rb, pendant_bbox=pbx, chain_exits=exits,
                bail=[round(float(bail[0]), 3), round(float(bail[1]), 3)],
                signet_face=[round(float(face[0]), 3), round(float(face[1]), 3)],
                pieces_bbox=[min(rb[0], pbx[0]), min(rb[1], pbx[1]), max(rb[2], pbx[2]), max(rb[3], pbx[3])],
                ring_to_pendant_width=round((rb[2] - rb[0]) / (pbx[2] - pbx[0]), 3))
    print('[hero] layout', json.dumps(info))
    return info


# ---------------------------------------------------------------------------------------------
# class mask (for measurements): ring satin=red, ring polished face=green, pendant=blue,
# chain=yellow, grey card=magenta, ground=black
# ---------------------------------------------------------------------------------------------
def _emit_mat(name, color, polish_split=None):
    mat, nt, bsdf, nb = pb._new_mat(name)
    out = nt.nodes.get('Material Output')
    nt.nodes.remove(bsdf)
    em = nb.node('ShaderNodeEmission')
    if polish_split is not None:
        at = nb.node('ShaderNodeAttribute', {'attribute_name': 'polish', 'attribute_type': 'GEOMETRY'})
        nb.set(em, 'Color', nb.mixc(nb.gt(at.outputs['Fac'], 0.5), color, polish_split))
    else:
        nb.set(em, 'Color', color)
    nb.set(em, 'Strength', 1.0)
    nb.L.new(em.outputs[0], out.inputs['Surface'])
    return mat


def render_mask(st, path):
    sc = bpy.context.scene
    st['ring'].data.materials[0] = _emit_mat('m_ring', (1, 0, 0), (0, 1, 0))
    st['pendant'].data.materials[0] = _emit_mat('m_pend', (0, 0, 1))
    st['chain']['links'][0].data.materials[0] = _emit_mat('m_chain', (1, 1, 0))
    st['ground'].data.materials[0] = _emit_mat('m_ground', (0, 0, 0))
    if st.get('greycard') is not None:
        st['greycard'].data.materials[0] = _emit_mat('m_gc', (1, 0, 1))
    for o in list(bpy.data.objects):
        if o.type == 'LIGHT' or o.name.startswith('hero_scrim') or o.name.startswith('hero_card') or o.name.startswith('hero_face_card') \
                or o.name.startswith('hero_pendant_card'):
            o.hide_render = True
    sc.world.node_tree.nodes.get('Background').inputs['Strength'].default_value = 0.0
    for n in list(sc.world.node_tree.nodes):
        if n.type == 'BACKGROUND':
            n.inputs['Strength'].default_value = 0.0
    sc.view_settings.view_transform = 'Standard'
    sc.view_settings.exposure = 0.0
    sc.view_settings.use_white_balance = False
    sc.cycles.samples = 16
    sc.cycles.use_adaptive_sampling = False
    sc.cycles.use_denoising = False
    sc.cycles.max_bounces = 0
    sc.render.dither_intensity = 0.0
    pb.render(path)


# ---------------------------------------------------------------------------------------------
def apply_override(spec):
    import ast
    path, val = spec.split('=', 1)
    keys = path.split('.')
    root = VARIANTS if keys[0] in VARIANTS else (CAMERA if keys[0] == 'CAMERA' else SET)
    if keys[0] == 'CAMERA':
        keys = keys[1:]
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


def run(variant, final=False, samples=None, size=None, seed=3, tag='', test=False, border=None,
        greycard=False, mask=False, plan=False, lightprobe=False):
    v = VARIANTS[variant]
    w, h = size or (v['final'] if final else v['draft'])
    spp = samples or (v['final_samples'] if final else v['draft_samples'])
    s = SET
    pb.setup_scene(w, h, spp, seed=seed, exposure=s['exposure'], white_balance_k=s['white_balance_k'])
    t0 = time.time()
    st = build_set(s, greycard=greycard)
    cam = setup_camera(v, w, h)
    lights = light_set(st, s, cam)
    fi = focus_signet(cam, st, v['final'][0], v['final'][1], s)
    lay = layout(cam, st)
    name = 'pb-standin-hero-%s' % variant
    kind = 'final' if final else 'draft'
    meta = dict(variant=variant, size=[w, h], samples=spp, focus=fi, layout=lay, set_build_s=round(time.time() - t0, 1))
    if plan:
        return meta
    if lightprobe:
        for o in [st['ring'], st['pendant']] + st['chain']['links']:
            o.hide_render = True
    if border:
        x0, y0, x1, y1 = border
        r = bpy.context.scene.render
        r.use_border, r.use_crop_to_border = True, True
        r.border_min_x, r.border_max_x = x0, x1
        r.border_min_y, r.border_max_y = 1.0 - y1, 1.0 - y0
        raw = os.path.join(OUT, 'tests', name + '-detail' + tag + '.png')
        meta['seconds'] = pb.render(raw)
        json.dump(meta, open(raw[:-4] + '.json', 'w'), indent=1)
        return raw
    sub = 'tests' if (test or lightprobe) else ('raw' if not final else 'final/raw')
    raw = os.path.join(OUT, sub, name + '-' + kind + tag + '.png')
    meta['seconds'] = pb.render(raw)
    json.dump(meta, open(raw[:-4] + '.json', 'w'), indent=1)
    if mask:
        render_mask(st, raw[:-4] + '-mask.png')
    if lightprobe:
        return raw
    if final:
        dst = os.path.join(OUT, 'tests' if test else 'final', name + tag + '.jpg')
        pb.post_process(raw, dst, size=v['final'], quality=88, **v['post'])
    else:
        dst = os.path.join(OUT, 'tests' if test else 'drafts', name + '-draft' + tag + '.jpg')
        pb.post_process(raw, dst, size=(w, h), quality=90, **v['post'])
    print('[hero] %s -> %s  (%.1f s)' % (variant, dst, meta['seconds']))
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
    ap.add_argument('--greycard', action='store_true')
    ap.add_argument('--mask', action='store_true')
    ap.add_argument('--plan', action='store_true')
    ap.add_argument('--lightprobe', action='store_true')
    a = ap.parse_args()
    for spec in a.set:
        apply_override(spec)
    vs = list(VARIANTS) if 'all' in a.variants else a.variants
    size = tuple(map(int, a.size.split('x'))) if a.size else None
    for vn in vs:
        run(vn, final=a.final, samples=a.samples, size=size, seed=a.seed, tag=a.tag, test=a.test,
            border=tuple(map(float, a.border.split(','))) if a.border else None,
            greycard=a.greycard, mask=a.mask, plan=a.plan, lightprobe=a.lightprobe)
