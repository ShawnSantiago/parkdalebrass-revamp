"""Still-life extras for scene group "stilllife" (v2, after the art-director review).

LABELLED STAND-INS FOR THE UNPUBLISHED PREVIEW ONLY.  Nothing here models text, marks,
packaging, tools or engraving.

Contents
  metal2()               pblib-style brass with random-direction polishing scratches and per-object
                         (per-link) roughness / brightness / hue jitter
  brockton_mats()        ONE locked material set for The Brockton (story and care share it)
  bellwoods_mats()       pendant body, satin-polished face, chain
  lobster_clasp2()       a real lobster claw (curved claw body, gate seam on the inner curve,
                         trigger tab, swivel loop), same interface as pblib.lobster_clasp
  walnut2, linen2, slate2, microfibre2   grounds / props
  sheet_solid()          thin-sheet solid (top + bottom + rounded rims) from a midsurface grid
  polishing_cloth()      a real quarter-folded sheet (two folds, nested rolls, staggered free
                         edges, a curled top corner, creases near the fold, a dent for the ring)
  linen_strip2()         a narrow linen strip as a real sheet: narrow rolled hems, low undulations,
                         its far end folded back on itself
  ramp_card(), flag(), band_flags()      light shaping (cards are glossy-only, flags shadow-only)
"""
import math
import numpy as np
import bpy
import bmesh
from mathutils import Vector, Matrix
import pblib as pb


def smoothstep(e0, e1, x):
    t = np.clip((x - e0) / (e1 - e0), 0.0, 1.0)
    return t * t * (3 - 2 * t)


# =============================================================================================
# metals
# =============================================================================================
_SCR_ROT = [(0, 0, 23), (25, 0, 118), (0, 0, 64), (18, 0, 157), (0, 0, 3), (31, 0, 91)]


def metal2(name, base, rough, rough_var=0.035, aniso=0.0, brush=0.0, scratches=0.3, scratch_dirs=2,
           scratch_scale=(0.16, 3.5, 0.16), scratch_w=0.007, scratch_cover=(0.45, 0.6),
           tone_var=0.08, seed=0.0, micro=0.02, per_object=None):
    """pblib._metal, extended: `scratch_dirs` scratch families (random directions), and
    per_object=dict(rough=, bright=, hue=) jitter from Object Info > Random (for chain links)."""
    mat, nt, bsdf, nb = pb._new_mat(name)
    bsdf.inputs['Metallic'].default_value = 1.0
    P = pb._coords(nb, 'Object')
    rnd = None
    if per_object:
        oi = nb.node('ShaderNodeObjectInfo')
        rnd = oi.outputs['Random']
        P = nb.vm('ADD', P, nb.vec(nb.mul(rnd, 137.0), nb.mul(rnd, 71.0), nb.mul(rnd, 29.0)))
    u, v, _ = nb.sep(pb._uv(nb))
    s = float(seed) * 17.123
    tone = nb.noise(nb.vm('ADD', P, (s, s * 0.7, s * 1.3)), scale=0.11, detail=2, rough=0.55, out='Color')
    t1, t2, t3 = nb.sep(tone)
    dark = tuple(c * f for c, f in zip(base, (0.84, 0.82, 0.76)))
    light = tuple(min(1.0, c * f) for c, f in zip(base, (1.04, 1.045, 1.06)))
    col = nb.mixc(nb.mul(nb.remap(t1, 0.35, 0.68, 0.0, 1.0), tone_var / 0.08 * 0.55), base, dark)
    col = nb.mixc(nb.mul(nb.remap(t2, 0.5, 0.75, 0.0, 1.0), tone_var / 0.08 * 0.35), col, light)
    if rnd is not None:
        r2 = nb.fmod(nb.mul(rnd, 7.31), 1.0)
        r3 = nb.fmod(nb.mul(rnd, 13.77), 1.0)
        b = nb.madd(nb.sub(r2, 0.5), 2.0 * per_object.get('bright', 0.03), 1.0)
        hh = nb.mul(nb.sub(r3, 0.5), 2.0 * per_object.get('hue', 0.03))
        col = nb.vm('MULTIPLY', col, nb.vec(nb.mul(b, nb.add(1.0, nb.mul(hh, 0.6))), b,
                                            nb.mul(b, nb.sub(1.0, nb.mul(hh, 0.9)))))
    bru = nb.noise(nb.vec(nb.mul(u, 0.3), nb.mul(v, 50.0), s), scale=1.0, detail=4, rough=0.6)
    sc_h = None
    if scratches > 0:
        for k in range(scratch_dirs):
            rot = _SCR_ROT[k % len(_SCR_ROT)]
            Pk = nb.mapping(P, loc=(s * 3 + k * 11, k * 5.0, k * 2.0), rot_deg=rot, scale=scratch_scale)
            n = nb.noise(Pk, scale=1.0, detail=1.5, rough=0.4)
            line = nb.sub(1.0, nb.ss(nb.ab(nb.sub(n, 0.5)), 0.0, scratch_w))
            if scratch_dirs > 2:
                # each family only in its own patches: short, random polishing marks
                pm = nb.noise(nb.mapping(P, loc=(k * 31.0, s, k * 7.0)), scale=0.35, detail=1)
                line = nb.mul(line, nb.ss(pm, *scratch_cover))
            sc_h = line if sc_h is None else nb.mx(sc_h, line)
        if scratch_dirs <= 2:
            sc_h = nb.mul(sc_h, nb.ss(t2, *scratch_cover))
    rr = nb.madd(nb.sub(t3, 0.5), rough_var * 2.0, rough)
    rr = nb.madd(nb.sub(bru, 0.5), rough_var * 0.8, rr)
    if sc_h is not None:
        rr = nb.madd(sc_h, 0.06 * scratches, rr)
    if rnd is not None:
        rr = nb.madd(nb.sub(rnd, 0.5), 2.0 * per_object.get('rough', 0.05), rr)
    nb.set(bsdf, 'Roughness', nb.clamp01(rr))
    nb.set(bsdf, 'Base Color', col)
    if aniso > 0:
        tg = nb.node('ShaderNodeTangent', {'direction_type': 'UV_MAP', 'uv_map': 'UVMap'})
        nb.set(bsdf, 'Anisotropic', aniso)
        nb.set(bsdf, 'Tangent', tg.outputs['Tangent'])
    grain = nb.noise(P, scale=9.0, detail=2, rough=0.6)
    h = nb.mul(nb.sub(grain, 0.5), micro)
    if brush > 0:
        h = nb.madd(nb.sub(bru, 0.5), brush, h)
    if sc_h is not None:
        h = nb.madd(sc_h, -0.6 * scratches, h)
    nb.set(bsdf, 'Normal', nb.bump(h, strength=1.0, distance=0.004))
    return mat


# The Brockton: one locked material set for every still life (story and care)
BROCKTON = dict(
    shank=dict(rough=0.17, rough_var=0.035, aniso=0.35, brush=0.9, scratches=0.35, scratch_dirs=2,
               tone_var=0.08, seed=0.15, micro=0.025),
    # polished face: smooth, not a mirror; micro-scratch amplitude half of pblib.polished_brass
    face=dict(rough=0.085, rough_var=0.018, aniso=0.0, brush=0.0, scratches=0.09, scratch_dirs=2,
              tone_var=0.05, seed=0.65, micro=0.008),
)


def brockton_mats():
    return (metal2('brockton_shank', pb.BRASS_RAW, **BROCKTON['shank']),
            metal2('brockton_face', pb.BRASS_POLISHED, **BROCKTON['face']))


def bellwoods_mats(face_rough=0.125):
    body = metal2('bellwoods_body', pb.BRASS_RAW, 0.17, rough_var=0.035, aniso=0.35, brush=0.9,
                  scratches=0.35, seed=0.3, micro=0.025)
    # satin-polished face: roughness ~0.12, fine random polishing micro-scratches
    face = metal2('bellwoods_face', pb.BRASS_POLISHED, face_rough, rough_var=0.02, aniso=0.0, brush=0.0,
                  scratches=0.32, scratch_dirs=6, scratch_scale=(0.45, 7.0, 0.45), scratch_w=0.006,
                  scratch_cover=(0.5, 0.62), tone_var=0.06, seed=0.8, micro=0.012)
    chain = metal2('bellwoods_chain', pb.BRASS_RAW, 0.21, rough_var=0.03, aniso=0.2, brush=0.5,
                   scratches=0.2, seed=0.5, micro=0.02, per_object=dict(rough=0.05, bright=0.03, hue=0.03))
    return body, face, chain


# =============================================================================================
# lobster clasp (a real claw, not a snap hook)
# =============================================================================================
def lobster_clasp2(material=None, length=10.0, res=0.03, location=(0, 0, 0), rotation_deg=(0, 0, 0),
                   name='lobster_clasp'):
    """Lobster claw clasp lying flat (local XY, thickness along Z centred on z = 0).  Origin =
    centre of its swivel loop (same loop size as pblib's, so pblib._chain_end attaches it); the
    body runs along +Y: a neck, an egg-shaped claw body with the spine bulging on -X, a pointed
    beak curling toward +X, the spring gate on the inner (+X) curve (hairline seam, slightly
    recessed) and a small trigger tab sticking out of the +X side near the neck."""
    k = length / 10.0

    def build():
        def sdf(x, y, z):
            x = x / k
            y = y / k
            z = z / k
            # the claw is bent like a banana: spine (-X) convex, gate side (+X) nearly straight
            tb = np.clip((y - 1.0) / 9.4, 0, 1)
            xb = x + 0.85 * np.sin(np.pi * tb)
            a = math.radians(-5.0)
            xe = (xb + 0.1) * math.cos(a) + (y - 5.6) * math.sin(a)
            ye = -(xb + 0.1) * math.sin(a) + (y - 5.6) * math.cos(a)
            body = pb._sd_ellipse(xe, ye, 2.05, 3.75)
            neck = pb._sd_uneven_capsule(x, y, 0.0, 0.95, 0.62, -0.35, 2.7, 1.15)
            beak = pb._sd_uneven_capsule(x, y, -0.55, 8.2, 1.25, 0.75, 10.3, 0.34)
            d2 = pb._smin(pb._smin(body, neck, 0.7), beak, 0.6)
            notch = np.hypot(x - 1.55, y - 9.05) - 0.62
            d2 = pb._smax(d2, -notch, 0.3)
            # a rounded, almost tubular section: thick along the spine, thinner at the gate
            hz = 1.3 - 0.3 * np.clip((x + 0.6) / 2.0, 0, 1)
            hz = hz * (0.72 + 0.28 * np.clip((y - 1.2) / 2.2, 0, 1)) * (1.0 - 0.3 * np.clip((y - 8.6) / 1.8, 0, 1))
            re = 0.95
            wx = d2 + re
            wy = np.abs(z) - hz + re
            d = np.hypot(np.maximum(wx, 0), np.maximum(wy, 0)) + np.minimum(np.maximum(wx, wy), 0) - re
            # gate: a separate lever on the inner (+X) curve, outlined by a fine seam
            gr = np.hypot(x + 3.6, y - 6.1)
            seam = np.maximum(np.abs(gr - 4.95) - 0.07, np.abs(y - 6.05) - 3.05)
            d = pb._smax(d, -seam, 0.05)
            # trigger tab (thumb lever) sticking out of the gate side near the neck
            tr = pb._sd_round_rect(x - 1.45, y - 3.05, 0.6, 0.38, 0.3)
            q1, q2 = tr + 0.22, np.abs(z - 0.25) - 0.42 + 0.22
            tr3 = np.hypot(np.maximum(q1, 0), np.maximum(q2, 0)) + np.minimum(np.maximum(q1, q2), 0) - 0.22
            d = pb._smin(d, tr3, 0.16)
            # swivel loop (axis Z)
            ql = np.hypot(x, y) - 0.95
            dl = np.hypot(ql, z) - 0.42
            d = pb._smin(d, dl, 0.25)
            return d * k

        bmin = (-3.4 * k, -1.6 * k, -1.35 * k)
        bmax = (3.2 * k, 10.9 * k, 1.35 * k)
        V, F, N = pb.sdf_mesh_arrays(sdf, bmin, bmax, res)
        UV = np.stack([V[:, 1], V[:, 0]], 1)
        return dict(V=V, F=F, N=N, UV=UV)

    data = pb._cached(('stilllife_lobster_v3', dict(L=length), res), build)
    return pb._finish(name, data, [material or pb.raw_brass(0.45)], location, rotation_deg)


# =============================================================================================
# grounds and props: materials
# =============================================================================================
def walnut2(rotation_deg=0.0, seed=0.0, tone=1.0, base=(0.0205, 0.0158, 0.0123), contrast=0.5,
            pitch=2.1, d0=48.0, slope=0.11, rough=0.4, spec=0.5, name='walnut2'):
    """Oiled walnut, flat-sawn: growth rings of a log cut by a slightly tilted plane, so they
    form low cathedral arches along the board (grain along X), with ring spacing and latewood
    width varying (rings wander and merge), fine longitudinal streaks, pore flecks along the
    grain, broad colour drift; a soft oiled sheen (roughness ~0.4).  Colours are kept near
    neutral so the deep shadows stay a warm near-black, not orange."""
    mat, nt, bsdf, nb = pb._new_mat(name)
    P = nb.mapping(pb._coords(nb, 'Object'), loc=(seed * 37.0, seed * 11.0, 0), rot_deg=(0, 0, rotation_deg))
    x, y, z = nb.sep(P)
    dn = nb.noise(nb.vm('MULTIPLY', P, (0.012, 0.03, 0.03)), scale=1.0, detail=3, rough=0.55, out='Color')
    n1, n2, n3 = nb.sep(dn)
    yy = nb.madd(nb.sub(n1, 0.5), 10.0, y)
    dd = nb.add(nb.madd(x, slope, d0), nb.mul(nb.sub(n2, 0.5), 9.0))
    R = nb.sqrt(nb.add(nb.mul(yy, yy), nb.mul(dd, dd)))
    rn = nb.noise(nb.vec(nb.mul(R, 0.09), seed * 3.1, 0.5), scale=1.0, detail=2.0, rough=0.5)
    phase = nb.madd(nb.sub(rn, 0.5), 7.0, nb.div(R, pitch))
    f = nb.fmod(phase, 1.0)
    wv = nb.noise(nb.vm('MULTIPLY', P, (0.02, 0.06, 0.06)), scale=1.0, detail=2)
    w = nb.madd(wv, 0.32, 0.1)
    late = nb.mul(nb.ss(f, 0.0, 0.07), nb.sub(1.0, nb.ss(f, w, nb.add(w, 0.2))))
    fine = nb.noise(nb.mapping(P, scale=(0.08, 3.5, 3.5)), scale=1.0, detail=4, rough=0.6, dist=0.5)
    pores = nb.noise(nb.mapping(P, scale=(0.3, 6.5, 6.5)), scale=1.0, detail=2, rough=0.5)
    pm = nb.ss(pores, 0.63, 0.75)
    drift = nb.noise(nb.vm('MULTIPLY', P, (0.006, 0.012, 0.012)), scale=1.0, detail=2)
    base = tuple(v * tone for v in base)
    darkc = tuple(v * (1.0 - 0.55 * contrast) for v in base)
    c = nb.mixc(late, base, darkc)
    c = nb.mulc(c, nb.madd(nb.sub(fine, 0.5), 0.36, 1.0))
    c = nb.mulc(c, nb.madd(nb.sub(drift, 0.5), 0.3, 1.0))
    c = nb.mulc(c, nb.sub(1.0, nb.mul(pm, 0.42)))
    nb.set(bsdf, 'Base Color', c)
    rr = nb.madd(pm, 0.14, nb.madd(nb.sub(fine, 0.5), 0.06, rough))
    nb.set(bsdf, 'Roughness', nb.clamp01(rr))
    nb.set(bsdf, 'Specular IOR Level', spec)
    h = nb.madd(pm, -0.9, nb.madd(fine, 0.22, nb.mul(late, 0.3)))
    nb.set(bsdf, 'Normal', nb.bump(h, strength=1.0, distance=0.014))
    return mat


def _weave2(nb, P, pitch_warp, pitch_weft, width=0.84, slub=0.5, slub_len=2.0, wander=0.22, seed=0.0,
            fuzz_freq=14.0, thick_j=0.36, space_j=0.3):
    """pblib._weave (plain) with irregular yarn: per-thread thickness jitter (+-thick_j) and
    smoothly varying thread spacing (+-space_j), stronger slubs."""
    x, y, z = nb.sep(P)
    s = float(seed)
    wn = nb.noise(nb.vec(nb.mul(x, 0.06), nb.mul(y, 0.06), s), scale=1.0, detail=4.0, rough=0.62,
                  lac=3.2, out='Color')
    wx, wy, _ = nb.sep(wn)
    xw = nb.madd(nb.sub(wx, 0.5), wander * 2.4, x)
    yw = nb.madd(nb.sub(wy, 0.5), wander * 2.4, y)
    # spacing: 1D warps along each axis (local crowding / opening of threads)
    lx, ly = pitch_warp * 4.0, pitch_weft * 4.0
    jx = nb.noise(nb.vec(nb.div(xw, lx), s + 3.1, 0.7), scale=1.0, detail=1.0)
    jy = nb.noise(nb.vec(nb.div(yw, ly), s + 8.3, 0.2), scale=1.0, detail=1.0)
    xw = nb.madd(nb.sub(jx, 0.5), space_j * lx * 0.8, xw)
    yw = nb.madd(nb.sub(jy, 0.5), space_j * ly * 0.8, yw)
    X = nb.div(xw, pitch_warp)
    Y = nb.div(yw, pitch_weft)
    i = nb.flo(X)
    j = nb.flo(Y)
    fx = nb.sub(nb.sub(X, i), 0.5)
    fy = nb.sub(nb.sub(Y, j), 0.5)
    ew = nb.madd(nb.m('COSINE', nb.mul(nb.sub(nb.sub(Y, 0.5), i), math.pi)), 0.5, 0.5)
    ef = nb.madd(nb.m('COSINE', nb.mul(nb.sub(nb.sub(X, 1.5), j), math.pi)), 0.5, 0.5)
    snw = nb.noise(nb.vec(nb.add(nb.mul(i, 1.37), s), nb.div(y, slub_len), 0.0), scale=1.0, detail=1.5)
    snf = nb.noise(nb.vec(nb.div(x, slub_len), nb.add(nb.mul(j, 1.37), s + 50.0), 0.0), scale=1.0, detail=1.5)
    # per-thread yarn thickness
    tw = nb.madd(nb.sub(nb.white(nb.vec(i, s + 1.0, 0.0)), 0.5), 2.0 * thick_j, 1.0)
    tf = nb.madd(nb.sub(nb.white(nb.vec(j, s + 2.0, 1.0)), 0.5), 2.0 * thick_j, 1.0)
    thw = nb.ss(snw, 0.6, 0.72)
    thf = nb.ss(snf, 0.6, 0.72)
    ww = nb.mn(nb.mul(nb.mul(width, tw), nb.madd(thw, slub * 1.2, nb.madd(nb.sub(snw, 0.5), slub * 2.0, 1.0))), 1.3)
    wf = nb.mn(nb.mul(nb.mul(width, tf), nb.madd(thf, slub * 1.2, nb.madd(nb.sub(snf, 0.5), slub * 2.0, 1.0))), 1.3)
    qw = nb.div(fx, ww)
    qf = nb.div(fy, wf)
    pw = nb.m('MULTIPLY_ADD', nb.mul(qw, qw), -4.0, 1.0, clamp=True)
    pf = nb.m('MULTIPLY_ADD', nb.mul(qf, qf), -4.0, 1.0, clamp=True)
    hw = nb.mul(nb.mul(pw, nb.madd(ew, 0.72, 0.28)), nb.madd(tw, 0.5, 0.5))
    hf = nb.mul(nb.mul(pf, nb.madd(ef, 0.72, 0.28)), nb.madd(tf, 0.5, 0.5))
    h = nb.mx(hw, hf)
    mask = nb.gt(hw, hf)
    fuzz = nb.noise(nb.vec(nb.mul(x, fuzz_freq), nb.mul(y, fuzz_freq), s + 2), scale=1.0, detail=1.5, rough=0.6)
    tone = nb.lerp(nb.mul(snf, nb.madd(tf, 0.3, 0.7)), nb.mul(snw, nb.madd(tw, 0.3, 0.7)), mask)
    return dict(h=h, mask=mask, fuzz=fuzz, tone=tone)


def linen2(seed=0.0, tone=1.0, cool=1.0, sheen=0.22, hem=None, name='linen2'):
    """Charcoal linen on a sheet mesh: the weave runs in sheet (UV, mm) coordinates, so it follows
    the cloth through folds.  hem=dict(w=, e_lo=, e_hi=, stitch_e=, pitch=) adds the rolled hem's
    stitch line along both long edges (UV v = +-w/2) with irregular stitch pulls."""
    mat, nt, bsdf, nb = pb._new_mat(name)
    uu, vv, _ = nb.sep(pb._uv(nb))
    P = nb.vec(uu, vv, 0.0)
    wv = _weave2(nb, P, 0.44, 0.48, seed=seed, slub=0.6)
    c = 0.032 * tone
    k = cool
    warp = (c * (1 - 0.06 * k), c * 1.0, c * (1 + 0.10 * k))
    weft = (c * 0.93 * (1 - 0.05 * k), c * 0.93, c * 0.93 * (1 + 0.09 * k))
    base = nb.mixc(wv['mask'], weft, warp)
    tn = nb.madd(nb.sub(wv['tone'], 0.5), 0.9, 1.0)
    fz = nb.madd(nb.sub(wv['fuzz'], 0.5), 0.5, 1.0)
    cre = nb.madd(wv['h'], 0.3, 0.7)
    bl = nb.noise(nb.vm('ADD', P, (seed * 13.0, 0, 0)), scale=0.03, detail=3, rough=0.6)
    blf = nb.madd(nb.sub(bl, 0.5), 0.36, 1.0)
    f = nb.mul(nb.mul(nb.mul(tn, fz), cre), blf)
    height = nb.madd(nb.sub(wv['fuzz'], 0.5), 0.18, wv['h'])
    if hem:
        e = nb.sub(hem['w'] / 2.0, nb.ab(vv))                      # distance to the nearest long edge
        jit = nb.noise(nb.vec(nb.mul(uu, 0.05), 3.0 + seed, 0.0), scale=1.0, detail=2)
        se = nb.madd(nb.sub(jit, 0.5), 0.35, hem['stitch_e'])
        line = nb.m('EXPONENT', nb.mul(nb.mul(nb.sub(e, se), nb.sub(e, se)), -1.0 / (0.16 ** 2)))
        uj = nb.madd(nb.sub(nb.noise(nb.vec(nb.mul(uu, 0.45), seed, 4.0), scale=1.0, detail=1), 0.5), 0.9, uu)
        pull = nb.pw(nb.madd(nb.m('COSINE', nb.mul(uj, 2 * math.pi / hem['pitch'])), 0.5, 0.5), 3.0)
        dep = nb.noise(nb.vec(nb.mul(uu, 0.3), seed + 9.0, 0.0), scale=1.0, detail=1)
        groove = nb.mul(line, nb.madd(pull, 0.55, nb.mul(dep, 0.45)))
        height = nb.sub(height, nb.mul(groove, 1.1))
        f = nb.mul(f, nb.sub(1.0, nb.mul(groove, 0.25)))
    nb.set(bsdf, 'Base Color', nb.mulc(base, f))
    nb.set(bsdf, 'Roughness', 0.9)
    nb.set(bsdf, 'Specular IOR Level', 0.0)
    nb.set(bsdf, 'Sheen Weight', sheen)
    nb.set(bsdf, 'Sheen Roughness', 0.45)
    nb.set(bsdf, 'Normal', nb.bump(height, strength=1.0, distance=0.075))
    return mat


def slate2(seed=0.0, tone=1.0, base=(0.0215, 0.0215, 0.0222), rough=0.5, spec=0.32, veins=3,
           mottle=0.55, vein_amp=0.9, vein_w=0.0022, vein_cover=(0.6, 0.66), name='slate2'):
    """Dark honed slate, near-neutral (B never above R once lit by the warm key): faint tonal
    mottling at 10-40 mm, fine grain, a few very fine pale veins / scratches, rare mineral glints,
    soft satin sheen."""
    mat, nt, bsdf, nb = pb._new_mat(name)
    P = nb.mapping(pb._coords(nb, 'Object'), loc=(seed * 9.0, seed * 4.0, 0))
    base = tuple(v * tone for v in base)
    m1 = nb.noise(P, scale=0.035, detail=3, rough=0.55)        # ~30 mm
    m2 = nb.noise(nb.vm('ADD', P, (5.0, 1.0, 0)), scale=0.09, detail=2, rough=0.5)   # ~11 mm
    grain = nb.noise(P, scale=4.0, detail=3, rough=0.6)
    speck = nb.noise(P, scale=24.0, detail=1, rough=0.5)
    glint = nb.ss(nb.white(nb.vm('FLOOR', nb.vm('MULTIPLY', P, (12.0, 12.0, 12.0)))), 0.992, 1.0)
    f = nb.madd(nb.sub(m1, 0.5), mottle, 1.0)
    f = nb.mul(f, nb.madd(nb.sub(m2, 0.5), mottle * 0.55, 1.0))
    f = nb.mul(f, nb.madd(nb.sub(grain, 0.5), 0.3, 1.0))
    f = nb.madd(nb.ss(speck, 0.64, 0.76), 0.2, f)
    vein_h = None
    for kk in range(veins):
        Pv = nb.mapping(P, loc=(kk * 17.0 + seed, kk * 9.0, 0), rot_deg=(0, 0, 25 + 47 * kk), scale=(0.12, 1.0, 1.0))
        nv = nb.noise(Pv, scale=0.012, detail=3, rough=0.5)
        ln = nb.sub(1.0, nb.ss(nb.ab(nb.sub(nv, 0.5)), 0.0, vein_w))
        msk = nb.ss(nb.noise(nb.vm('ADD', P, (kk * 40.0, 3.0, 0)), scale=0.012, detail=1), *vein_cover)
        ln = nb.mul(ln, msk)
        vein_h = ln if vein_h is None else nb.mx(vein_h, ln)
    if vein_h is not None:
        f = nb.madd(vein_h, vein_amp, f)
    f = nb.madd(glint, 0.6, f)
    nb.set(bsdf, 'Base Color', nb.mulc(base, f))
    rr = nb.madd(nb.sub(m1, 0.5), 0.12, rough)
    rr = nb.madd(glint, -0.25, rr)
    nb.set(bsdf, 'Roughness', nb.clamp01(rr))
    nb.set(bsdf, 'Specular IOR Level', spec)
    h = nb.madd(grain, 0.15, nb.mul(m2, 0.4))
    h = nb.madd(speck, 0.03, h)
    if vein_h is not None:
        h = nb.madd(vein_h, -0.08, h)
    nb.set(bsdf, 'Normal', nb.bump(h, strength=1.0, distance=0.05))
    return mat


def microfibre2(seed=0.0, tone=1.0, base=(0.0262, 0.0262, 0.0262), sheet_rect=None, hem_w=2.0,
                stitch_pitch=0.42, press_dark=0.4, name='microfibre2'):
    """Thick soft charcoal microfibre: neutral, velvety (sheen 0.5, sheen roughness 0.4, neutral
    tint), soft mottling and nap, fibre speckle kept low.  sheet_rect=(u0, u1, v0, v1): the
    serged (overlocked) hem ~hem_w mm wide along the cloth's edges, from the sheet UV (mm), with
    fine slanted stitch ridges.  Mesh attribute 'press' (0..1) darkens the pile where a piece
    presses into it."""
    mat, nt, bsdf, nb = pb._new_mat(name)
    P = nb.mapping(pb._coords(nb, 'Object'), loc=(seed * 7.0, seed * 3.0, 0))
    base = tuple(v * tone for v in base)
    mott = nb.noise(P, scale=0.08, detail=3, rough=0.55)
    nap = nb.noise(nb.mapping(P, rot_deg=(0, 0, 28), scale=(0.25, 2.2, 1.0)), scale=0.6, detail=3, rough=0.6)
    pile = nb.noise(P, scale=6.0, detail=2, rough=0.6)
    f = nb.madd(nb.sub(mott, 0.5), 0.3, 1.0)
    f = nb.mul(f, nb.madd(nb.sub(nap, 0.5), 0.22, 1.0))
    f = nb.mul(f, nb.madd(nb.sub(pile, 0.5), 0.12, 1.0))
    fine = nb.noise(P, scale=22.0, detail=1, rough=0.5)
    clump = nb.noise(P, scale=2.6, detail=3, rough=0.65, dist=0.4)
    h = nb.madd(pile, 0.3, nb.mul(fine, 0.2))
    h = nb.madd(nap, 0.3, h)
    h = nb.madd(clump, 0.45, h)
    sheen_w = 0.5
    if sheet_rect is not None:
        u0, u1, v0, v1 = sheet_rect
        uu, vv, _ = nb.sep(pb._uv(nb))
        du = nb.mn(nb.sub(uu, u0), nb.sub(u1, uu))
        dv = nb.mn(nb.sub(vv, v0), nb.sub(v1, vv))
        de = nb.mn(du, dv)
        hem = nb.sub(1.0, nb.ss(de, hem_w - 0.25, hem_w + 0.15))
        along = nb.add(nb.mul(nb.lt(du, dv), vv), nb.mul(nb.sub(1.0, nb.lt(du, dv)), uu))
        ph = nb.add(nb.div(along, stitch_pitch), nb.div(de, 1.6))
        rid = nb.pw(nb.madd(nb.m('SINE', nb.mul(ph, 2 * math.pi)), 0.5, 0.5), 1.5)
        h = nb.lerp(h, nb.madd(rid, 0.3, 0.6), hem)
        # the overlock thread: very slightly lighter, smoother
        f = nb.mul(f, nb.madd(nb.mul(hem, rid), 0.05, 1.0))
    at = nb.node('ShaderNodeAttribute', {'attribute_name': 'press', 'attribute_type': 'GEOMETRY'})
    press = nb.clamp01(at.outputs['Fac'])
    f = nb.mul(f, nb.sub(1.0, nb.mul(press, press_dark)))
    nb.set(bsdf, 'Base Color', nb.mulc(base, f))
    nb.set(bsdf, 'Roughness', 1.0)
    nb.set(bsdf, 'Specular IOR Level', 0.0)
    nb.set(bsdf, 'Sheen Weight', sheen_w)
    nb.set(bsdf, 'Sheen Roughness', 0.4)
    nb.set(bsdf, 'Sheen Tint', (0.9, 0.9, 0.9))
    nb.set(bsdf, 'Normal', nb.bump(h, strength=1.0, distance=0.05))
    return mat


# =============================================================================================
# thin sheets
# =============================================================================================
def sheet_solid(M, T, UV, name, material, attrs=None, rim_n=8, rim_bulge=1.0):
    """Closed solid of a thin sheet: midsurface grid M (nu, nv, 3), per-vertex thickness T
    (nu, nv), sheet UV (nu, nv, 2).  Top = M + N T/2, bottom = M - N T/2 (N = the midsurface
    normal), joined all round by rounded rims (semicircles of radius T/2 bulging outward).
    attrs: {name: (nu, nv) float array} stored as point attributes (rims copy the edge value)."""
    nu, nv, _ = M.shape
    du = np.gradient(M, axis=0)
    dv = np.gradient(M, axis=1)
    N = np.cross(du, dv)
    N /= np.maximum(np.linalg.norm(N, axis=2, keepdims=True), 1e-12)
    h = (T / 2.0)[..., None]
    top = (M + N * h).reshape(-1, 3)
    bot = (M - N * h).reshape(-1, 3)
    nn = nu * nv
    idx = np.arange(nn).reshape(nu, nv)
    Ft = np.stack([idx[:-1, :-1].ravel(), idx[1:, :-1].ravel(), idx[1:, 1:].ravel(), idx[:-1, 1:].ravel()], 1)
    Fb = Ft[:, ::-1] + nn
    # boundary loop
    loop = [(i, 0) for i in range(nu)] + [(nu - 1, j) for j in range(1, nv)] + \
           [(i, nv - 1) for i in range(nu - 2, -1, -1)] + [(0, j) for j in range(nv - 2, 0, -1)]
    li = np.array([a for a, b in loop])
    lj = np.array([b for a, b in loop])
    L = len(loop)
    Mb = M[li, lj]
    Nb = N[li, lj]
    hb = (T[li, lj] / 2.0)[:, None]
    # outward in-plane direction
    out = np.zeros((L, 3))
    out += np.where((lj == 0)[:, None], -dv[li, lj], 0)
    out += np.where((lj == nv - 1)[:, None], dv[li, lj], 0)
    out += np.where((li == 0)[:, None], -du[li, lj], 0)
    out += np.where((li == nu - 1)[:, None], du[li, lj], 0)
    out -= (out * Nb).sum(1, keepdims=True) * Nb
    out /= np.maximum(np.linalg.norm(out, axis=1, keepdims=True), 1e-12)
    rims = []
    for m in range(1, rim_n):
        th = math.pi * m / rim_n
        rims.append(Mb + Nb * hb * math.cos(th) + out * hb * math.sin(th) * rim_bulge)
    rim = np.vstack(rims) if rims else np.zeros((0, 3))
    V = np.vstack([top, bot, rim])
    flat = li * nv + lj
    # rim index table: row 0 = top boundary, rows 1..rim_n-1 = rim, row rim_n = bottom boundary
    R = np.zeros((rim_n + 1, L), np.int64)
    R[0] = flat
    for m in range(1, rim_n):
        R[m] = 2 * nn + (m - 1) * L + np.arange(L)
    R[rim_n] = flat + nn
    k = np.arange(L)
    k1 = (k + 1) % L
    Fr = []
    for m in range(rim_n):
        Fr.append(np.stack([R[m, k], R[m + 1, k], R[m + 1, k1], R[m, k1]], 1))
    F = np.vstack([Ft, Fb] + Fr)
    UVf = UV.reshape(-1, 2)
    UVall = np.vstack([UVf, UVf, np.tile(UV[li, lj], (rim_n - 1, 1))])
    ob = pb._mesh_from_arrays(name, V, F, None, UVall, materials=[material] if material else [])
    me = ob.data
    bm = bmesh.new()
    bm.from_mesh(me)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(me)
    bm.free()
    me.shade_smooth()
    if attrs:
        for an, arr in attrs.items():
            a = arr.reshape(-1)
            full = np.concatenate([a, a, np.tile(arr[li, lj], rim_n - 1)]).astype(np.float32)
            at = me.attributes.new(an, 'FLOAT', 'POINT')
            at.data.foreach_set('value', full)
    me.update()
    return ob


def _graded(lo, hi, base, fine, zones):
    """1D sample positions from lo to hi with step `base`, refined to `fine` inside zones."""
    xs = [lo]
    x = lo
    while x < hi:
        st = base
        for (a, b) in zones:
            if a - base <= x <= b:
                st = fine
        x = min(hi, x + st)
        xs.append(x)
    return np.array(xs)


def _fold(X, Y, Z, p0, ndir, h_c):
    """Fold the part of the sheet on the +ndir side of the line through p0 (perpendicular to the
    in-plane unit ndir) over onto the top of the stack, around an axis at height h_c: a point at
    height Z rolls round a half-circle of radius h_c - Z, then lies flat at 2 h_c - Z."""
    s = (X - p0[0]) * ndir[0] + (Y - p0[1]) * ndir[1]
    m = s > 0
    r = np.maximum(h_c - Z, 1e-3)
    th = s / r
    inroll = m & (th < np.pi)
    s_new = np.where(inroll, r * np.sin(np.minimum(th, np.pi)), -(s - np.pi * r))
    z_new = np.where(inroll, h_c - r * np.cos(np.minimum(th, np.pi)), 2 * h_c - Z)
    X2 = np.where(m, X + (s_new - s) * ndir[0], X)
    Y2 = np.where(m, Y + (s_new - s) * ndir[1], Y)
    Z2 = np.where(m, z_new, Z)
    return X2, Y2, Z2, m


def polishing_cloth(W=56.0, D=46.0, t=1.0, gap=0.04, ext=(0.0, 2.2, 1.2, 0.0), tilt1=1.6, tilt2=-1.1,
                    warp=0.45, puff=0.3, creases=(), corner_lift=4.0, corner_c=17.0, dents=(),
                    res=0.34, fine=0.1, seed=3, material=None, name='polish_cloth'):
    """A square microfibre cloth quarter-folded for real: the flat sheet (2W x 2D, plus ext =
    extra mm at -u, +u, -v, +v) is folded over at u = W/2 (fold 1: two stacked rolls on +X) and
    then at v = -D/2 (fold 2: one clean nested roll on -Y).  The free edges (4 layers each) end
    up on -X and +Y, staggered by the rolls' different arc lengths, the slightly skewed folds
    (tilt1/tilt2 deg) and the wavy cut (warp mm).  Pad centred on the origin, bottom at z = 0.
      creases: [(x, y, angle_deg, length, amp, sigma)] soft ridges (pad coords, after folding)
      dents:   [(x, y, depth, rx, ry)] where a piece presses in (layers compress)
      corner_lift: the top layer's free corner (-X, +Y) curls up this many mm.
    Returns (object, info dict)."""
    rng = np.random.default_rng(seed)
    p = t + gap
    a0, a1, b0, b1 = ext
    u_lo, u_hi = -W / 2 - a0, 3 * W / 2 + a1
    v_lo, v_hi = -3 * D / 2 - b0, D / 2 + b1
    us = _graded(u_lo, u_hi, res, fine, [(W / 2 - 1.0, W / 2 + 3.6)])
    vs = _graded(v_lo, v_hi, res, fine, [(-D / 2 - 6.0, -D / 2 + 1.0)])
    U, V = np.meshgrid(us, vs, indexing='ij')
    ph = rng.uniform(0, 2 * np.pi, 6)
    X = U + warp * (0.7 * np.sin(2 * np.pi * V / 47 + ph[0]) + 0.4 * np.sin(2 * np.pi * V / 17 + ph[1]))
    Y = V + warp * (0.7 * np.sin(2 * np.pi * U / 53 + ph[2]) + 0.4 * np.sin(2 * np.pi * U / 21 + ph[3]))
    Z = np.full_like(X, p / 2)
    a1r = math.radians(tilt1)
    X, Y, Z, f1 = _fold(X, Y, Z, (W / 2, 0.0), (math.cos(a1r), math.sin(a1r)), p)
    a2r = math.radians(tilt2)
    X, Y, Z, f2 = _fold(X, Y, Z, (0.0, -D / 2), (math.sin(a2r), -math.cos(a2r)), 2 * p)
    layer = np.where(f1, 1, 0)
    layer = np.where(f2, 3 - layer, layer)
    H = 4 * p
    # pillow (soft dome) + creases + dents, applied through the whole stack
    xc = X.mean()
    yc = Y.mean()
    ex = np.clip(1 - ((X - xc) / (W / 2)) ** 2, 0, 1)
    ey = np.clip(1 - ((Y - yc) / (D / 2)) ** 2, 0, 1)
    Pf = puff * (ex * ey) ** 0.6
    for (cx, cy, ang, ln, amp, sg) in creases:
        ca, sa = math.cos(math.radians(ang)), math.sin(math.radians(ang))
        lx = (X - cx) * ca + (Y - cy) * sa
        ly = -(X - cx) * sa + (Y - cy) * ca
        along = np.clip(lx / ln, 0, 1)
        taper = np.sin(np.pi * np.clip(lx / ln, 0, 1)) ** 0.6 * (1 - along) ** 0.5
        Pf = Pf + amp * np.exp(-(ly / sg) ** 2) * taper
    press = np.zeros_like(X)
    for (dx, dy, dd, rx, ry) in dents:
        q = np.exp(-(((X - dx) / rx) ** 2 + ((Y - dy) / ry) ** 2))
        Pf = Pf - dd * q
        press = np.maximum(press, q)
    fac = 1 + Pf / H
    Z = Z * fac
    T = t * np.minimum(1 + np.minimum(Pf, 0) / H * 1.0, 1.0)
    # the top layer's free corner curls up (only that layer: a wedge of air opens under it)
    a = U - u_lo
    b = V - v_lo
    wcur = np.clip(1 - (a + b) / corner_c, 0, 1) ** 2
    Z = Z + corner_lift * wcur * (layer == 3)
    M = np.stack([X, Y, Z], -1)
    M[..., 0] -= (X.min() + X.max()) / 2
    M[..., 1] -= (Y.min() + Y.max()) / 2
    shift = np.array([(X.min() + X.max()) / 2, (Y.min() + Y.max()) / 2])
    UV = np.stack([U, V], -1)
    top_mask = (layer == 3).astype(np.float32)
    ob = sheet_solid(M, T, UV, name, material, attrs=dict(press=press * top_mask))
    info = dict(sheet_rect=(u_lo, u_hi, v_lo, v_hi), shift=shift, H=H)
    return ob, info


def linen_strip2(material, center, angle_deg, width=38.0, s0=-170.0, s_fold=62.0, back=30.0,
                 t=0.42, t_hem=0.62, hem_w=2.4, loop=0.9, gap=0.04, edge_wobble=0.7, ridges=(),
                 flat=(), seed=5, ds=0.45, fold_tilt=4.0, name='linen_strip'):
    """A narrow linen strip as a real thin sheet lying on a hard surface (z = 0): narrow rolled
    hems (a soft rib, thicker than the body) along both long edges, wavy cut edges, soft low
    undulations (ridges: [(u, angle_deg, lift, sigma, edge_keep)] in strip coords, lifting the
    cloth off the table with air beneath), and its far end folded back on itself: a soft loop
    at s_fold, the returning layer settling onto the strip for `back` mm.  flat: [(x, y, r)]
    world spots kept flat (where a piece stands).  The strip runs along local +X, rotated by
    angle_deg about Z and placed at center (world)."""
    rng = np.random.default_rng(seed)
    r_mid = (t + gap) / 2 + loop
    s1 = s_fold + math.pi * (t_hem + gap) / 2 + loop * math.pi + back
    ss_ = _graded(s0, s1, ds, 0.12, [(s_fold - 1.0, s_fold + math.pi * r_mid * 1.4 + 1.0)])
    # across: fine near the edges (hem rib), coarser in the body
    e_in = np.concatenate([np.linspace(0, hem_w + 1.2, 26, endpoint=False),
                           np.linspace(hem_w + 1.2, width / 2, max(8, int((width / 2 - hem_w - 1.2) / 0.6)))])
    vs = np.concatenate([-width / 2 + e_in, (width / 2 - e_in[::-1])[1:]])
    S, Vv = np.meshgrid(ss_, vs, indexing='ij')
    # wavy cut edges: move the sheet's long edges in and out a little (smooth along s)
    ph = rng.uniform(0, 2 * np.pi, 8)

    def wander(sv, k):
        return edge_wobble * (0.6 * np.sin(sv * 2 * np.pi / rng.uniform(60, 120) + ph[k]) +
                              0.4 * np.sin(sv * 2 * np.pi / rng.uniform(18, 35) + ph[k + 1]))
    wl = wander(ss_, 0)[:, None]
    wr = wander(ss_, 2)[:, None]
    frac = (Vv + width / 2) / width
    Vw = Vv + (1 - frac) * wl + frac * wr
    E = width / 2 - np.abs(Vv)                                    # sheet distance to nearest long edge
    hem = 1 - smoothstep(hem_w - 0.35, hem_w + 0.35, E)
    T = t + (t_hem - t) * hem * smoothstep(0.0, 0.5, E + 0.25)
    # midsurface: the lower layer rests on the table (bottom at z = 0); the fold at s_fold
    Z0 = T / 2
    r = (T + gap) / 2 + loop
    # fold line through (s_fold, 0), skewed by fold_tilt deg: the returning layer comes back at
    # twice that angle, as a hand-folded strip does
    al = math.radians(fold_tilt)
    na = (math.cos(al), math.sin(al))
    sd = (S - s_fold) * na[0] + Vw * na[1]
    m = sd > 0
    th = sd / r
    inroll = m & (th < np.pi)
    d = sd - np.pi * r
    s_new = np.where(inroll, r * np.sin(np.minimum(th, np.pi)), -d)
    X = np.where(m, S + (s_new - sd) * na[0], S)
    Vw = np.where(m, Vw + (s_new - sd) * na[1], Vw)
    settle_ = 2 * loop * (1 - np.exp(-np.maximum(d, 0) / 4.5))
    Z = np.where(inroll, Z0 + r * (1 - np.cos(np.minimum(th, np.pi))), np.where(m, Z0 + 2 * r - settle_, Z0))
    # undulations (applied to every layer, so the fold rides on them)
    lift = np.zeros_like(X)
    for (u0, ang, lf, sg, keep) in ridges:
        ca, sa = math.cos(math.radians(ang)), math.sin(math.radians(ang))
        dd = (X - u0) * ca + Vw * sa
        edge_f = keep + (1 - keep) * smoothstep(0.0, width * 0.35, E)
        lift += lf * np.exp(-(dd / sg) ** 2) * edge_f
    ca, sa = math.cos(math.radians(angle_deg)), math.sin(math.radians(angle_deg))
    WX = center[0] + X * ca - Vw * sa
    WY = center[1] + X * sa + Vw * ca
    for (fx, fy, fr) in flat:
        dd = np.hypot(WX - fx, WY - fy)
        lift *= smoothstep(fr * 0.7, fr * 1.6, dd)
    Z = Z + lift
    M = np.stack([X, Vw, Z], -1)
    UV = np.stack([S, Vv], -1)
    ob = sheet_solid(M, T, UV, name, material, rim_n=8)
    ob.location = (center[0], center[1], 0.0)
    ob.rotation_euler = (0, 0, math.radians(angle_deg))
    bpy.context.view_layer.update()
    return ob


# =============================================================================================
# light shaping
# =============================================================================================
def collection_of(name, objs):
    col = bpy.data.collections.new(name)
    for o in objs:
        col.objects.link(o)
    return col


def ramp_card(name, center, direction, distance, size, angle_deg, ramp_w, e_max, e_min, temperature,
              offset=(0.0, 0.0), receivers=None, feather=0.12, opaque_from=None):
    """Glossy-only graded card (after hero.ramp_card): a plane `distance` mm from `center` along
    `direction`, facing it; emission ramps from e_min to e_max across a band ramp_w mm wide whose
    axis is rotated angle_deg from the card's horizontal; edges feathered.  receivers: light-linked
    collection (others see straight through it)."""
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
    fe = nb.mul(nb.ss(nb.mn(u, nb.sub(1.0, u)), 0.0, feather), nb.ss(nb.mn(v, nb.sub(1.0, v)), 0.0, feather))
    nb.set(em, 'Strength', nb.mul(e, fe))
    tr = nb.node('ShaderNodeBsdfTransparent')
    if opaque_from is None:
        add = nb.node('ShaderNodeAddShader')
        nb.L.new(em.outputs[0], add.inputs[0])
        nb.L.new(tr.outputs[0], add.inputs[1])
        nb.L.new(add.outputs[0], out.inputs['Surface'])
    else:
        # opaque (a real graded card) for rays arriving from around `opaque_from` = (point,
        # half-angle deg), i.e. from the piece it serves; clear for every other ray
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


def band_flags(target, azimuth_deg, dist=170.0, lo=-60.0, hi=60.0, height=300.0, length=400.0, name='pb_band'):
    """Two flags standing between the key and the set, facing the key, leaving a gap from lateral
    offset lo to hi (mm across the light direction through `target`; + is to the right seen from
    the light, i.e. toward the camera for a key on camera-left).  The key then falls as a soft
    band; outside it the set drops into shadow."""
    a = math.radians(azimuth_deg)
    d = np.array([math.sin(a), -math.cos(a)])
    l = np.array([math.cos(a), math.sin(a)])
    rz = math.degrees(math.atan2(d[1], d[0]))
    tg = np.array(target[:2], float)
    out = []
    for k_, off in enumerate((hi + length / 2, lo - length / 2)):
        pnt = tg + d * dist + l * off
        out.append(flag('%s_%d' % (name, k_), (pnt[0], pnt[1], height / 2), (height, length), (0.0, 90.0, rz)))
    return out


# =============================================================================================
# measurement (image-space masks of the pieces)
# =============================================================================================
def project(cam, sc, P):
    from bpy_extras.object_utils import world_to_camera_view
    W, H = sc.render.resolution_x, sc.render.resolution_y
    out = []
    for p in P:
        c = world_to_camera_view(sc, cam, Vector(p))
        out.append((c.x * W, (1 - c.y) * H))
    return np.array(out)


def face_polygon(obj, slot, cam, sc, max_pts=4000):
    """Image-space convex hull of the vertices of obj's faces using material slot `slot`."""
    me = obj.data
    mi = np.empty(len(me.polygons), np.int32)
    me.polygons.foreach_get('material_index', mi)
    vid = set()
    for pi in np.nonzero(mi == slot)[0][::max(1, int(np.sum(mi == slot) // max_pts))]:
        vid.update(me.polygons[int(pi)].vertices)
    co = np.array([obj.matrix_world @ me.vertices[i].co for i in vid])
    return project(cam, sc, co)


def bbox_px(objs, cam, sc, step=7):
    pts = []
    for o in objs:
        if o.type != 'MESH':
            continue
        W = pb.world_vertices(o)
        pts.append(W[::step])
    P = np.vstack(pts)
    xy = project(cam, sc, P)
    return [float(xy[:, 0].min()), float(xy[:, 1].min()), float(xy[:, 0].max()), float(xy[:, 1].max())]
