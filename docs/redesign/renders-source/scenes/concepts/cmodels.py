"""Concept-set models and materials (v2), built on pblib's SDF mesher and node helpers.

STAND-INS FOR THE UNPUBLISHED PREVIEW ONLY.  Plain pieces: no engraving, text or marks.
pblib.py itself is shared with the other scene groups and is not edited; these are
concept-specific rebuilds that answer the art-director review of the first drafts:

  junction_cuff   constant 2 mm band, semicircular ends with a 0.45 mm eased edge (no lip),
                  hand-formed asymmetry (+-0.3 mm width, uneven oval, ends not mirror-identical)
  brockton_signet one solid head: the walls loft up from the shoulders to the face, 0.4 mm eased
                  face edge, no overhang or seam; 0.22 mm radius on the comfort-fit inner edges
  lansdowne_band  Voronoi-like planished facets (0.8-1.5 mm, slightly concave, tilted 4-8 deg,
                  crisp creases), per-facet attribute for roughness; smooth comfort-fit inside
  bellwoods       one continuous dome (0.5 mm crown) into a fully rolled edge, no step
Meshes are cached in render/.pbcache with a 'cx_' prefix (keyed on parameters + this file).
"""
import os
import math
import hashlib
import json
import numpy as np
import bpy
from mathutils import Vector, Matrix

import pblib as pb

HERE = os.path.dirname(os.path.abspath(__file__))
with open(os.path.abspath(__file__), 'rb') as _fh:
    _SRC = hashlib.sha1(_fh.read()).hexdigest()[:12]


def _cached(key, builder):
    os.makedirs(pb.CACHE_DIR, exist_ok=True)
    hk = hashlib.sha1(json.dumps(["cx1", key], sort_keys=True, default=str).encode()).hexdigest()[:16]   # bump v= in a model to rebuild
    fn = os.path.join(pb.CACHE_DIR, 'cx_%s_%s.npz' % (key[0], hk))
    if os.path.exists(fn):
        z = np.load(fn)
        return {k: z[k] for k in z.files}
    data = builder()
    np.savez(fn, **data)
    return data


def _finish(name, data, materials, attrs=()):
    ob = pb._mesh_from_arrays(name, data['V'], data['F'], data['N'], data['UV'], data.get('M'),
                              materials)
    me = ob.data
    for an in attrs:
        if an in data:
            at = me.attributes.new(an, 'FLOAT', 'POINT')
            at.data.foreach_set('value', np.ascontiguousarray(data[an], dtype=np.float32))
    bpy.context.view_layer.update()
    return ob


def _sstep(x, a, b):
    t = np.clip((x - a) / (b - a), 0.0, 1.0)
    return t * t * (3 - 2 * t)


def _round_box2(px, py, hx, hy, r):
    """2D rounded box; r may be an array (per-quadrant radius chosen by the caller)."""
    qx = np.abs(px) - hx + r
    qy = np.abs(py) - hy + r
    return np.hypot(np.maximum(qx, 0), np.maximum(qy, 0)) + np.minimum(np.maximum(qx, qy), 0) - r


# ----------------------------------------------------------------------------------------------
# The Junction: open cuff
# ----------------------------------------------------------------------------------------------
def junction_cuff(material, inner_w=60.0, inner_d=48.0, width=10.0, thickness=2.0, opening=25.0,
                  edge_r=0.45, res=0.085, seed=5, name='junction_cuff'):
    """Oval in local XY (inner_w along X, inner_d along Y), band height along Z (about 0..width),
    opening centred on -Y, origin at the oval centre on the bottom edge."""
    p = dict(A=inner_w / 2 + thickness / 2, B=inner_d / 2 + thickness / 2, W=width, t=thickness,
             gap=opening, re=edge_r, seed=seed, v=3)

    def build():
        A, B, th, re = p['A'], p['B'], p['t'], p['re']
        rng = np.random.default_rng(p['seed'])
        ph = rng.uniform(0, 2 * np.pi, 6)

        # centreline C(t) = (A (1+e) cos t, B (1+e) sin t): an oval that is not a perfect ellipse
        def eps(t):
            return (0.0045 * np.sin(2 * t + ph[0]) + 0.0030 * np.sin(3 * t + ph[1]) +
                    0.0015 * np.sin(5 * t + ph[2]))

        def deps(t):
            return (0.009 * np.cos(2 * t + ph[0]) + 0.009 * np.cos(3 * t + ph[1]) +
                    0.0075 * np.cos(5 * t + ph[2]))

        def d2eps(t):
            return (-0.018 * np.sin(2 * t + ph[0]) - 0.027 * np.sin(3 * t + ph[1]) -
                    0.0375 * np.sin(5 * t + ph[2]))

        def C(t):
            e = 1 + eps(t)
            return A * e * np.cos(t), B * e * np.sin(t)

        def dC(t):
            e, de = 1 + eps(t), deps(t)
            return A * (de * np.cos(t) - e * np.sin(t)), B * (de * np.sin(t) + e * np.cos(t))

        def d2C(t):
            e, de, dde = 1 + eps(t), deps(t), d2eps(t)
            return (A * (dde * np.cos(t) - 2 * de * np.sin(t) - e * np.cos(t)),
                    B * (dde * np.sin(t) + 2 * de * np.cos(t) - e * np.sin(t)))

        # arc length table, s = 0 at the back of the band (t = pi/2), positive toward +X side
        tt = np.linspace(np.pi / 2 - np.pi, np.pi / 2 + np.pi, 60001)
        dx, dy = dC(tt)
        sp = np.hypot(dx, dy)
        s_tab = np.concatenate([[0], np.cumsum((sp[1:] + sp[:-1]) / 2 * np.diff(tt))])
        s_tab -= np.interp(np.pi / 2, tt, s_tab)
        s_tab = -s_tab               # t increasing goes toward -X; make +s the +X arm
        # end positions: centreline tips at x = +-gap/2 (then slightly uneven)
        t_r = -np.pi / 2 + math.asin(min(1.0, (p['gap'] / 2) / A))     # +X tip (near -Y)
        t_l = 3 * np.pi / 2 - math.asin(min(1.0, (p['gap'] / 2) / A))   # -X tip
        S_r = float(np.interp(t_r if t_r >= tt[0] else t_r + 2 * np.pi, tt, s_tab)) + 0.25
        S_l = -float(np.interp(t_l if t_l <= tt[-1] else t_l - 2 * np.pi, tt, s_tab)) - 0.2

        def band_hw(s):
            return 0.5 * p['W'] + 0.15 * (0.6 * np.sin(2 * np.pi * s / 97.0 + ph[3]) +
                                          0.4 * np.sin(2 * np.pi * s / 41.0 + ph[4]))

        def band_zc(s):
            return 0.5 * p['W'] + 0.07 * np.sin(2 * np.pi * s / 71.0 + ph[5])

        def closest(x, y):
            t = np.arctan2(A * y, B * x)
            for _ in range(8):
                cx, cy = C(t)
                dxv, dyv = dC(t)
                ddx, ddy = d2C(t)
                rx, ry = cx - x, cy - y
                g = rx * dxv + ry * dyv
                gp = dxv * dxv + dyv * dyv + rx * ddx + ry * ddy
                gp = np.where(np.abs(gp) < 1e-6, 1e-6, gp)
                t = t - np.clip(g / gp, -0.25, 0.25)
            return t

        def sdf(x, y, z):
            t = closest(x, y)
            cx, cy = C(t)
            dxv, dyv = dC(t)
            ln = np.hypot(dxv, dyv) + 1e-12
            nx, ny = dyv / ln, -dxv / ln                  # outward for a CCW curve
            n = (x - cx) * nx + (y - cy) * ny
            ta = np.mod(t - np.pi / 2 + np.pi, 2 * np.pi) - np.pi + np.pi / 2
            s = np.interp(ta, tt, s_tab)
            hw = band_hw(s)
            qz = z - band_zc(s)
            # semicircular ends (radius = local half width) in the (s, z) plane
            er = hw
            qr = s - (S_r - er)
            ql = -s - (S_l - er)
            q = np.maximum(qr, ql)
            d_face = np.where(q > 0, np.hypot(q, qz), np.abs(qz)) - hw
            wx = d_face + re
            wy = np.abs(n) - th / 2 + re
            return (np.hypot(np.maximum(wx, 0), np.maximum(wy, 0)) +
                    np.minimum(np.maximum(wx, wy), 0) - re)

        bmin = (-(A + th + 0.6), -(B + th + 0.6), -0.3)
        bmax = (A + th + 0.6, B + th + 0.6, p['W'] + 0.6)
        V, F, N = pb.sdf_mesh_arrays(sdf, bmin, bmax, res)
        t = closest(V[:, 0], V[:, 1])
        ta = np.mod(t - np.pi / 2 + np.pi, 2 * np.pi) - np.pi + np.pi / 2
        UV = np.stack([np.interp(ta, tt, s_tab), V[:, 2]], 1)
        return dict(V=V, F=F, N=N, UV=UV)

    data = _cached(('cuff', p, res), build)
    return _finish(name, data, [material])


# ----------------------------------------------------------------------------------------------
# The Brockton: signet
# ----------------------------------------------------------------------------------------------
def brockton_signet(material, face_material, inner_d=18.2, face_l=13.0, face_w=11.0, face_t=2.2,
                    shank_w=3.0, shank_t=1.8, res=0.05, name='brockton_signet'):
    """Axis (finger) = local Y, face on +Z, origin = bore centre.  Material slot 0 = body (raw),
    slot 1 = polished face (the flat table and its eased edge)."""
    p = dict(ri=inner_d / 2, fl=face_l, fw=face_w, ft=face_t, wb=shank_w, tb=shank_t, v=10)

    def build():
        ri = p['ri']
        ztop = ri + p['ft']                 # face table height (2.2 mm of metal over the bore)
        a_t, b_t = p['fw'] / 2, p['fl'] / 2
        z_m = ztop - 0.45                   # walls upright at the face edge, then roll inward
        z_b = ri + 0.1                      # head walls meet the shoulders here
        a_b, b_b = 4.8, 5.85                # head section at z_b (inside the shoulders)
        W_top, T_sh, T_bot = 12.2, 3.65, p['tb']
        re_face = 0.42

        def head(x, y, z):
            # lofted oval: semi-axes grow from the shoulders (z_b) to the face (z_m), concave flare
            f = np.clip((z - z_b) / (z_m - z_b), 0.0, 1.0)
            g = 1.0 - (1.0 - f) ** 1.8        # convex: vertical at the face edge, no undercut
            a = a_b + (a_t * 0.99 - a_b) * g
            b = b_b + (b_t * 0.99 - b_b) * g
            # slight draft on the upright part of the wall (wider at the very top)
            up = np.clip((z - z_m) / (ztop - z_m), 0.0, 1.0)
            a = a + a_t * 0.01 * up
            b = b + b_t * 0.01 * up
            slope = np.where(f < 1.0, 1.8 * (1.0 - f) ** 0.8 * (a_t - a_b) / (z_m - z_b), 0.05)
            de = pb._sd_ellipse(x, y, a, b) / np.sqrt(1.0 + slope * slope)
            wx = de + re_face
            wy = (z - ztop) + re_face
            d = np.hypot(np.maximum(wx, 0), np.maximum(wy, 0)) + np.minimum(np.maximum(wx, wy), 0) - re_face
            return np.maximum(d, (z_b - 0.35) - z)

        def shank(x, y, z):
            rho = np.sqrt(x * x + z * z) + 1e-9
            c = z / rho
            t = np.clip((c + 1.0) * 0.5, 0, 1)
            W = p['wb'] + (W_top - p['wb']) * t ** 3.5
            T = T_bot + (T_sh - T_bot) * t ** 4      # shoulders swell up to meet the face edge
            hw = W / 2
            rin = ri + 0.2 * np.clip(y / hw, -1, 1) ** 2       # comfort fit: domed inside
            rout = ri + T
            u = rho - (rin + rout) / 2
            hu = (rout - rin) / 2
            r = np.where(u > 0, np.minimum(0.62, 0.42 * T), 0.22)    # soft outside, 0.22 inside
            d = _round_box2(u, y, hu, hw, r)
            return pb._smax(d, z - (ztop - 0.2), 0.5)              # the head covers the top

        def sdf(x, y, z):
            dh = head(x, y, z)
            ds = shank(x, y, z)
            # the shoulders sweep up into the face perimeter: trim them to an envelope that is the
            # face oval at the top and widens downward (no ledge beside the table)
            dz = np.maximum(ztop - z, 0.0)
            d_env = pb._sd_ellipse(x, y, a_t + 0.95 * dz, b_t + 0.35 * dz) / 1.25
            ds = pb._smax(ds, d_env, 0.35)
            # shoulders flow into the head walls: generous blend low down, none at the face
            k = 0.9 * np.clip((ztop - 0.6 - z) / 1.2, 0.0, 1.0) + 1e-4
            h = np.clip(0.5 + 0.5 * (ds - dh) / k, 0.0, 1.0)
            d = ds + (dh - ds) * h - k * h * (1.0 - h)
            # keep the bore clean (the blend must not creep inside the finger hole)
            rho = np.sqrt(x * x + z * z)
            hw = 0.5 * (p['wb'] + (W_top - p['wb']) * np.clip((z / (rho + 1e-9) + 1) * 0.5, 0, 1) ** 3.5)
            rin = ri + 0.2 * np.clip(y / hw, -1, 1) ** 2
            return pb._smax(d, rin - rho, 0.22)

        bmin = (-(ri + 3.2), -(b_t + 0.5), -(ri + p['tb'] + 0.5))
        bmax = (ri + 3.2, b_t + 0.5, ztop + 0.4)
        V, F, N = pb.sdf_mesh_arrays(sdf, bmin, bmax, res)
        th = np.arctan2(V[:, 0], V[:, 2])
        UV = np.stack([th * ri, V[:, 1]], 1)
        fc = V[F].mean(1)
        fn = N[F].mean(1)
        # polished: the table, its eased edge and the top of the head wall (no material line on the edge)
        M = ((fn[:, 2] > -0.3) & (fc[:, 2] > ztop - 0.8)).astype(np.int32)
        return dict(V=V, F=F, N=N, UV=UV, M=M)

    data = _cached(('signet', p, res), build)
    return _finish(name, data, [material, face_material])


# ----------------------------------------------------------------------------------------------
# The Lansdowne: hammered band
# ----------------------------------------------------------------------------------------------
def lansdowne_band(material, inner_d=18.0, width=6.0, thickness=1.8, spacing=1.12, seed=7,
                   res=0.04, name='lansdowne_band'):
    """Axis = local Y, origin = centre.  Outside: planished facets, each a shallow, slightly
    concave, tilted cut; neighbouring cuts meet in crisp creases (a power-diagram of the blows).
    Inside: smooth comfort fit.  Vertex attribute 'facet' (0..1, random per facet) and 'outer'
    (1 on the hammered outside) drive per-facet roughness in the material."""
    p = dict(ri=inner_d / 2, hw=width / 2, t=thickness, sp=spacing, seed=seed, v=3)

    def build():
        ri, hw = p['ri'], p['hw']
        ro = ri + p['t']
        rng = np.random.default_rng(p['seed'])
        circ = 2 * np.pi * ro
        sp_ = p['sp']
        ncol = int(round(circ / sp_))
        du = circ / ncol
        vext = hw + 0.9
        rows = int(math.ceil(2 * vext / (sp_ * 0.87)))
        dv = 2 * vext / rows
        sites = []
        for r_ in range(rows):
            for c_ in range(ncol):
                u0 = (c_ + 0.5 * (r_ % 2)) * du + rng.uniform(-0.3, 0.3) * du
                v0 = -vext + (r_ + 0.5) * dv + rng.uniform(-0.28, 0.28) * dv
                sites.append((u0 % circ, v0))
        sites = np.array(sites)
        ns = len(sites)
        dep = rng.uniform(0.055, 0.095, ns)                 # depth of each cut at its centre
        tilt = np.radians(rng.uniform(4.0, 8.0, ns))
        tdir = rng.uniform(0, 2 * np.pi, ns)
        gu, gv = np.tan(tilt) * np.cos(tdir), np.tan(tilt) * np.sin(tdir)
        Rc = rng.uniform(4.5, 9.0, ns)                        # concavity radius (mm)
        fr = rng.uniform(0, 1, ns)                            # per-facet random value
        hu = 0.016
        nu = int(math.ceil(circ / hu))
        hu = circ / nu
        vv = np.arange(-hw - 0.75, hw + 0.75 + 1e-9, 0.016)
        uu = np.arange(nu) * hu
        D = np.full((nu, len(vv)), -1.0)
        I = np.zeros((nu, len(vv)), np.int32)
        k = 0.0045                                           # crease rounding (~0.04 mm wide)
        S = np.zeros((nu, len(vv)))
        win = int(2.2 / hu)
        for pass_ in (0, 1):
            for s_ in range(ns):
                cu = int(sites[s_, 0] / hu)
                iu = np.arange(cu - win, cu + win) % nu
                a_ = ((uu[iu] - sites[s_, 0] + circ / 2) % circ - circ / 2)[:, None]
                b_ = (vv - sites[s_, 1])[None, :]
                cut = dep[s_] + gu[s_] * a_ + gv[s_] * b_ - (a_ * a_ + b_ * b_) / (2 * Rc[s_])
                if pass_ == 0:
                    better = cut > D[iu]
                    Dsub = D[iu]
                    Isub = I[iu]
                    Dsub[better] = cut[better]
                    Isub[better] = s_
                    D[iu] = Dsub
                    I[iu] = Isub
                else:
                    S[iu] += np.exp(-np.clip(D[iu] - cut, 0, 40 * k) / k)
        Ds = D + k * np.log(np.maximum(S, 1.0))
        Ds = np.maximum(Ds, 0.0)
        Rmap = ro - Ds
        FR = fr[I]
        v0, dvv = vv[0], vv[1] - vv[0]
        # eased band edges: radius varies a little around the band (hammered, not machined)
        erad = 0.45 + 0.12 * np.sin(np.arange(nu) * hu / circ * 2 * np.pi * 3 + 1.3)

        def idx(th, y):
            fu = (np.mod(th, 2 * np.pi) * ro) / hu
            fv = np.clip((y - v0) / dvv, 0, len(vv) - 1.001)
            i0 = np.floor(fu).astype(np.int64) % nu
            j0 = np.floor(fv).astype(np.int64)
            return fu, fv, i0, j0

        def lookup(th, y):
            fu, fv, i0, j0 = idx(th, y)
            i1 = (i0 + 1) % nu
            tu = fu - np.floor(fu)
            tv = fv - j0
            return ((Rmap[i0, j0] * (1 - tu) + Rmap[i1, j0] * tu) * (1 - tv) +
                    (Rmap[i0, j0 + 1] * (1 - tu) + Rmap[i1, j0 + 1] * tu) * tv), erad[i0]

        def sdf(x, y, z):
            rho = np.sqrt(x * x + z * z) + 1e-9
            th = np.arctan2(x, z)
            Ro, er = lookup(th, y)
            d_out = rho - Ro
            d_in = (ri + 0.2 * (y / hw) ** 2) - rho
            d_sd = np.abs(y) - hw
            hh = np.clip(0.5 + 0.5 * (d_out - d_sd) / er, 0.0, 1.0)      # smooth max, varying k
            d = d_sd + (d_out - d_sd) * hh + er * hh * (1.0 - hh)
            d = pb._smax(d, pb._smax(d_in, d_sd, 0.45), 0.0)
            # the inner edge: 0.2 mm radius where the comfort fit meets the side
            return d

        bmin = (-(ro + 0.4), -(hw + 0.4), -(ro + 0.4))
        bmax = (ro + 0.4, hw + 0.4, ro + 0.4)
        V, F, N = pb.sdf_mesh_arrays(sdf, bmin, bmax, res)
        th = np.arctan2(V[:, 0], V[:, 2])
        UV = np.stack([th * ro, V[:, 1]], 1)
        fu, fv, i0, j0 = idx(th, V[:, 1])
        facet = FR[i0, np.clip(np.round(fv).astype(np.int64), 0, len(vv) - 1)]
        rho = np.hypot(V[:, 0], V[:, 2])
        outer = _sstep(rho, ri + 0.9, ri + 1.3)
        return dict(V=V, F=F, N=N, UV=UV, facet=facet.astype(np.float32),
                    outer=outer.astype(np.float32))

    data = _cached(('band', p, res), build)
    return _finish(name, data, [material], attrs=('facet', 'outer'))


# ----------------------------------------------------------------------------------------------
# The Bellwoods: round pendant
# ----------------------------------------------------------------------------------------------
def bellwoods_pendant(material, diameter=20.0, thickness=2.0, edge_t=1.5, res=0.045,
                      name='bellwoods_pendant'):
    """Lying face up: disc in local XY, flat back on z = 0.  The front is one spherical dome
    (crown = thickness - edge_t) offset-rounded into a fully rolled half-round edge, so the
    surface is tangent-continuous from the centre over the rim (no crease, no bezel line).
    Soldered loop bail at +Y (hole axis X), same placement as pblib.round_pendant so
    pb.pendant_bail_frame() applies."""
    p = dict(D=diameter, t=thickness, te=edge_t, v=2)

    def build():
        R, zb, Rb, rb, yb = pb._pendant_params(diameter, thickness, edge_t, True)
        re = edge_t / 2.0
        crown = thickness - edge_t
        L = R - re                                  # radius of the inner lens
        Ra = (L * L + crown * crown) / (2 * crown)  # arc radius of the offset dome
        zc = re + crown - Ra                        # arc centre (top of the inner lens at re+crown)
        phi1 = math.asin(min(1.0, L / Ra))

        def prof(r, z):
            # exact distance to the inner lens S0 = {z >= re} & {|(r, z - zc)| <= Ra} (r >= 0)
            # (its boundary: bottom segment z = re, r in [0, L]; arc from angle 0 to phi1)
            dzb = z - re
            rcl = np.clip(r, 0, L)
            d_bot = np.hypot(r - rcl, dzb)
            vx, vz = r, z - zc
            rr = np.hypot(vx, vz) + 1e-12
            ang = np.arctan2(vx, vz)
            on_arc = (ang >= 0) & (ang <= phi1)
            d_arc_in = np.abs(rr - Ra)
            ex, ez = L, zc + Ra * math.cos(phi1)
            d_end = np.hypot(r - ex, z - ez)
            d_arc = np.where(on_arc, d_arc_in, np.minimum(d_end, np.hypot(r, z - (zc + Ra))))
            dmin = np.minimum(d_bot, d_arc)
            inside = (z >= re) & (rr <= Ra)
            return np.where(inside, -dmin, dmin) - re

        def sdf(x, y, z):
            r = np.hypot(x, y)
            d = prof(r, z)
            qb = np.hypot(y - yb, z - zb) - Rb
            db = np.hypot(qb, x) - rb
            return pb._smin(d, db, 0.45)

        top_y = yb + Rb + rb
        bmin = (-R - 0.3, -R - 0.3, -(Rb + rb) + zb - 0.3)
        bmax = (R + 0.3, top_y + 0.3, max(thickness, zb + Rb + rb) + 0.3)
        V, F, N = pb.sdf_mesh_arrays(sdf, bmin, bmax, res)
        UV = np.stack([V[:, 0], V[:, 1]], 1)
        return dict(V=V, F=F, N=N, UV=UV)

    data = _cached(('pendant', p, res), build)
    return _finish(name, data, [material])


# ----------------------------------------------------------------------------------------------
# Materials
# ----------------------------------------------------------------------------------------------
def metal(name, base=pb.BRASS_RAW, rough=0.17, tone_var=0.08, seed=0.0, blotch=0.05,
          handling=0.0, aniso=0.0, brush_bump=0.0, brush_rough=0.03, scratches=0.0,
          iso_scratches=0.0, micro=0.02, facet_rough=0.0, inner=None, edge_rough=0.0, _target=None):
    """Metal for the concept set.
    aniso      : Principled anisotropy with the UV-U tangent rotated 90 deg, so a surface
                 brushed along U spreads its highlight ACROSS the brushing, as real brushed
                 metal does.
    brush_bump : strength of the fine linear brushing relief along U (0.02-0.05 mm lines).
    scratches  : sparse longer scratches along U (cuff); iso_scratches: fine random-direction
                 micro-scratches (polished faces).
    blotch     : +- low-frequency roughness variation; handling: faint soft smudges.
    facet_rough: +- roughness from the mesh attribute 'facet' (band).
    inner      : (radius_mm, roughness) roughness inside that radius about the local Y axis."""
    mat, nt, bsdf, nb = _target if _target is not None else pb._new_mat(name)
    bsdf.inputs['Metallic'].default_value = 1.0
    P = pb._coords(nb, 'Object')
    u, v, _ = nb.sep(pb._uv(nb))
    s = float(seed) * 17.123
    tone = nb.noise(nb.vm('ADD', P, (s, s * 0.7, s * 1.3)), scale=0.11, detail=2, rough=0.55, out='Color')
    t1, t2, t3 = nb.sep(tone)
    dark = tuple(c * f for c, f in zip(base, (0.84, 0.82, 0.76)))
    light = tuple(min(1.0, c * f) for c, f in zip(base, (1.04, 1.045, 1.06)))
    col = nb.mixc(nb.mul(nb.remap(t1, 0.35, 0.68, 0.0, 1.0), tone_var / 0.08 * 0.55), base, dark)
    col = nb.mixc(nb.mul(nb.remap(t2, 0.5, 0.75, 0.0, 1.0), tone_var / 0.08 * 0.35), col, light)
    nb.set(bsdf, 'Base Color', col)
    # roughness
    bl = nb.noise(nb.vm('ADD', P, (s * 2 + 4, 1, s)), scale=0.35, detail=2, rough=0.5)
    rr = nb.madd(nb.sub(bl, 0.5), blotch * 2.4, rough)
    if handling > 0:
        hm = nb.noise(nb.vm('ADD', P, (s + 9, s * 3, 2)), scale=0.9, detail=3, rough=0.55)
        rr = nb.madd(nb.ss(hm, 0.62, 0.74), handling, rr)
    bru = bruc = None
    if brush_bump > 0 or brush_rough > 0:
        bru = nb.noise(nb.vec(nb.mul(u, 0.06), nb.mul(v, 42.0), s), scale=1.0, detail=3, rough=0.55)
        bru2 = nb.noise(nb.vec(nb.mul(u, 0.25), nb.mul(v, 140.0), s + 3), scale=1.0, detail=1, rough=0.5)
        bru = nb.lerp(bru, bru2, 0.4)
        # coarse streaks (0.15-0.4 mm across, tens of mm long): the brushing reads at web size
        bruc = nb.noise(nb.vec(nb.mul(u, 0.012), nb.mul(v, 2.6), s + 5), scale=1.0, detail=3, rough=0.6)
        rr = nb.madd(nb.sub(bru, 0.5), brush_rough, rr)
        rr = nb.madd(nb.sub(bruc, 0.5), brush_rough * 2.4, rr)
        col = nb.mulc(col, nb.madd(nb.sub(bruc, 0.5), 0.08 * brush_rough / 0.035, 1.0))
        nb.set(bsdf, 'Base Color', col)
    sc_h = None
    if scratches > 0:
        # sparse longer scratches, mostly along the brushing
        for kk, (rot, sc) in enumerate((((0, 0, 0), (0.05, 6.0, 1.0)), ((0, 0, 0), (0.08, 9.0, 1.0)),
                                         ((0, 0, 0), (0.03, 4.0, 1.0)))):
            Pk = nb.vec(nb.mul(u, sc[0]), nb.mul(v, sc[1] * 0.5), s + kk * 7.0)
            n_ = nb.noise(Pk, scale=1.0, detail=1.0, rough=0.4)
            line = nb.sub(1.0, nb.ss(nb.ab(nb.sub(n_, 0.5)), 0.0, 0.016))
            gate = nb.ss(nb.noise(nb.vec(nb.mul(u, 0.12), nb.mul(v, 0.4), s + kk * 3.0 + 1), scale=1.0, detail=1), 0.55, 0.65)
            line = nb.mul(line, gate)
            sc_h = line if sc_h is None else nb.mx(sc_h, line)
        sc_h = nb.mul(sc_h, scratches)
        rr = nb.madd(sc_h, 0.05, rr)
    iso_h = None
    if iso_scratches > 0:
        for kk, rot in enumerate(((0, 0, 17), (0, 0, 71), (0, 0, 128), (0, 0, 163), (0, 0, 44))):
            Pk = nb.mapping(P, loc=(s * 3 + kk * 11, kk * 5.0, kk), rot_deg=rot, scale=(0.22, 7.0, 0.22))
            n_ = nb.noise(Pk, scale=1.0, detail=1.2, rough=0.4)
            line = nb.sub(1.0, nb.ss(nb.ab(nb.sub(n_, 0.5)), 0.0, 0.006))
            gate = nb.ss(nb.noise(nb.mapping(P, loc=(kk * 3.1, s, 0)), scale=0.9, detail=1), 0.5, 0.62)
            line = nb.mul(line, gate)
            iso_h = line if iso_h is None else nb.mx(iso_h, line)
        iso_h = nb.mul(iso_h, iso_scratches)
        rr = nb.madd(iso_h, 0.05, rr)
    if facet_rough > 0:
        fa = nb.node('ShaderNodeAttribute', {'attribute_name': 'facet', 'attribute_type': 'GEOMETRY'})
        ou = nb.node('ShaderNodeAttribute', {'attribute_name': 'outer', 'attribute_type': 'GEOMETRY'})
        rr = nb.madd(nb.mul(nb.sub(fa.outputs['Fac'], 0.5), ou.outputs['Fac']), facet_rough * 2.0, rr)
    if inner is not None:
        px, py, pz = nb.sep(P)
        rho = nb.sqrt(nb.add(nb.mul(px, px), nb.mul(pz, pz)))
        m_in = nb.sub(1.0, nb.ss(rho, inner[0] - 0.05, inner[0] + 0.35))
        rr = nb.lerp(rr, inner[1], m_in)
    if edge_rough > 0:
        gm = nb.node('ShaderNodeNewGeometry')
        pt = gm.outputs['Pointiness']
        rr = nb.madd(nb.ss(pt, 0.52, 0.62), edge_rough, rr)
    nb.set(bsdf, 'Roughness', nb.clamp01(rr))
    if aniso > 0:
        tg = nb.node('ShaderNodeTangent', {'direction_type': 'UV_MAP', 'uv_map': 'UVMap'})
        nb.set(bsdf, 'Anisotropic', aniso)
        nb.set(bsdf, 'Anisotropic Rotation', 0.25)
        nb.set(bsdf, 'Tangent', tg.outputs['Tangent'])
    # micro relief
    grain = nb.noise(P, scale=9.0, detail=2, rough=0.6)
    h = nb.mul(nb.sub(grain, 0.5), micro)
    if bru is not None and brush_bump > 0:
        h = nb.madd(nb.sub(bru, 0.5), brush_bump, h)
        h = nb.madd(nb.sub(bruc, 0.5), brush_bump * 3.0, h)
    if sc_h is not None:
        h = nb.madd(sc_h, -0.5, h)
    if iso_h is not None:
        h = nb.madd(iso_h, -0.35, h)
    nb.set(bsdf, 'Normal', nb.bump(h, strength=1.0, distance=0.004))
    return mat


def raw_brass_cuff(seed=0.21):
    return metal('junction_brass', pb.BRASS_RAW, rough=0.30, seed=seed, blotch=0.05, handling=0.04,
                 aniso=0.72, brush_bump=1.1, brush_rough=0.035, scratches=0.8, micro=0.02)


def raw_brass_body(seed=0.43, name='raw_body', rough=0.22):
    """Satin raw brass for shanks, rims and chain: lightly brushed, light scratches."""
    return metal(name, pb.BRASS_RAW, rough=rough, seed=seed, blotch=0.04, handling=0.03,
                 aniso=0.35, brush_bump=0.6, brush_rough=0.03, scratches=0.4, micro=0.02,
                 edge_rough=0.0)


def polished_face(seed=0.12, name='polished_face', rough=0.14):
    """The one polished-face recipe for the signet table and the pendant dome."""
    # same alloy colour as the raw pieces (a touch brighter), so the set matches per value band
    return metal(name, (0.89, 0.735, 0.37), rough=rough, tone_var=0.05, seed=seed, blotch=0.025,
                 handling=0.025, iso_scratches=0.35, micro=0.008)


def hammered_brass(seed=0.67):
    return metal('lansdowne_brass', pb.BRASS_RAW, rough=0.16, seed=seed, blotch=0.035,
                 handling=0.03, micro=0.012, facet_rough=0.04, inner=(9.0 + 0.35, 0.24),
                 iso_scratches=0.4)


def signet_material(seed=0.43, ztop=11.3, name='brockton_brass'):
    """One material for the whole signet: satin raw-brass body blended into the polished table
    across the top of the head wall (object Z), so there is no stair-stepped material boundary
    along the face edge. Same recipes as raw_brass_body / polished_face, with lighter scratches
    (the big flat table shows every scratch at full size)."""
    mat, nt, b1, nb = pb._new_mat(name)
    b2 = nb.node('ShaderNodeBsdfPrincipled')
    metal(name, pb.BRASS_RAW, rough=0.22, seed=seed, blotch=0.04, handling=0.03, aniso=0.35,
          brush_bump=0.6, brush_rough=0.03, scratches=0.18, micro=0.02, _target=(mat, nt, b1, nb))
    metal(name, (0.89, 0.735, 0.37), rough=0.14, tone_var=0.05, seed=seed + 0.5, blotch=0.025,
          handling=0.025, iso_scratches=0.12, micro=0.008, _target=(mat, nt, b2, nb))
    P = pb._coords(nb, 'Object')
    fac = nb.ss(nb.sep(P)[2], ztop - 0.95, ztop - 0.5)
    mix = nb.node('ShaderNodeMixShader')
    nb.set(mix, 0, fac)
    nb.L.new(b1.outputs[0], mix.inputs[1])
    nb.L.new(b2.outputs[0], mix.inputs[2])
    out = nt.nodes.get('Material Output')
    nb.L.new(mix.outputs[0], out.inputs['Surface'])
    return mat
