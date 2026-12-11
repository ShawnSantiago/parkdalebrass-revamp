"""Parkdale Brass still-life stand-ins (scene group "stilllife"), v2 after the art-director review.

LABELLED STAND-INS FOR THE UNPUBLISHED PREVIEW ONLY.  Real photography replaces them.

Two quiet 4:5 still lifes (final 1800 x 2250), shown uncropped in a gold double frame:

  story  pb-standin-story.jpg   homepage "Rooted in Parkdale" pb-split + Our Story image block.
         An archive-feel still life on oiled walnut: a narrow strip of charcoal linen runs up the
         right third (its far end folded back on itself, two soft undulations); The Brockton
         stands on the linen's left edge; The Bellwoods lies face-up on the walnut beside it.
         One arm of its cable chain pools in a loose coil, lobster clasp lying in the centre
         (about 250 mm of chain, half the 508 mm necklace); the other arm drapes across the linen
         and runs out of frame on the right, so only one end of the chain is ever shown (D-44).
         One warm, low window light from camera-left; shadows fall right; foreground flagged.
  care   pb-standin-care.jpg    Why Brass "How brass wears, and how to care for it" pb-split.
         The same raw brass Brockton (same locked material) standing in a pressed dimple on a
         quarter-folded thick charcoal microfibre polishing cloth: the staggered, serged free
         edges face the window light, the clean fold roll on the shaded side, the top layer's
         corner curling up.  Dark honed slate.  Same window light as the story image.

Usage:
  R=/tmp/claude-0/-home-user-parkdalebrass-revamp/e54d4393-a275-5163-bee1-b666adb65d3b/scratchpad/render
  $R/.venv/bin/python $R/scenes/stilllife/stilllife.py story care          # drafts (512 x 640)
  $R/.venv/bin/python $R/scenes/stilllife/stilllife.py story --final       # 1800x2250 master + JPEG
Options: --samples N --size WxH --seed N --set path=value --test --tag=_x --border x0,y0,x1,y1
         --topdown
Outputs
  drafts:  out/stilllife/drafts/pb-standin-<v>-draft.png (+ .jpg)
  finals:  out/stilllife/final/pb-standin-<v>.jpg (+ .png master); raw render in out/stilllife/raw/
  every render also writes <png>.layout.json (piece boxes and face polygons in pixels) and prints
  the metrics the review asked for.

Rules kept: no text, logos, people, hands, packaging, tools, tags, paper, bottles or engraving.
Pieces are plain (D-44).
"""
import sys, os, math, argparse, ast, time, copy, json

R = '/tmp/claude-0/-home-user-parkdalebrass-revamp/e54d4393-a275-5163-bee1-b666adb65d3b/scratchpad/render'
sys.path.insert(0, R)
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
import bpy
from mathutils import Vector, Matrix
import pblib as pb
import slx

OUT = os.path.join(R, 'out', 'stilllife')

# real lobster claw for every chain end in this group
pb.lobster_clasp = slx.lobster_clasp2

# one window for both images: camera-left, low, warm
WINDOW = dict(azimuth_deg=-90.0, temperature=4800.0, spread_deg=90.0)

VARIANTS = {
    'story': dict(
        out='pb-standin-story', final=(1800, 2250), draft=(512, 640), final_samples=72,
        draft_samples=40, seed=11, white_balance_k=5300.0, exposure=-1.0,
        cam=dict(look_at=(-2.0, -2.0, 2.0), frame_w=112.0, elevation_deg=56.0, azimuth_deg=0.0,
                 focal_mm=100.0, fstop=22.0, focus=(0.0, 2.0, 3.0)),
        post=dict(vignette=0.10, grain=0.004, focus=(0.5, 0.5)),
        walnut=dict(rotation_deg=-7.0, seed=3, tone=1.0, base=(0.0196, 0.0160, 0.0136), contrast=0.7,
                    pitch=2.1, rough=0.4, spec=0.5),
        linen=dict(through=(31.0, 0.0), angle_deg=92.0, width=36.0, s0=-150.0, s_fold=66.0, back=27.0,
                   fold_tilt=4.0, tone=1.6, cool=1.6, seed=5,
                   # (u along strip, angle deg, lift mm, sigma mm, edge_keep)
                   edge_wobble=1.4,
                   ridges=[(-44.0, 52.0, 2.6, 6.5, 0.35), (36.0, -48.0, 1.9, 7.0, 0.4), (-95.0, 35.0, 1.6, 8.0, 0.5)],
                   flat=[(20.5, 12.0, 11.0), (17.0, -3.5, 8.0), (32.0, -8.0, 8.0)]),
        signet=dict(loc=(20.5, 12.0), rz=-35.0, sink=0.25),
        pendant=dict(center=(-9.0, -2.0), rot=-40.0, face_rough=0.125, chain_seed=6,
                     # the clasp arm wraps round the pendant's left side, then into the coil
                     wrap=[(-12.5, 15.5), (-20.5, 10.0), (-24.5, 1.0)],
                     coil_lead=(-25.5, -11.0),
                     coil=dict(center=(-22.0, -41.0), r_outer=17.5, r_inner=9.0, turns=2.6, wobble=1.2, seed=4),
                     # the other arm: across the linen and out of frame right
                     out_arm=[(7.0, -0.5), (14.0, -4.0), (24.0, -7.0), (36.0, -9.0), (50.0, -11.0),
                              (63.0, -13.5), (80.0, -17.0)],
                     clasp_tilt=24.0),
        key=dict(target=(-6.0, 0.0, 3.0), elevation_deg=17.0, distance=260.0, size=(170.0, 60.0),
                 intensity=1.3, fill=0.01, card_strength=0.8, env=1.0, back_elevation_deg=46.0,
                 band=dict(dist=95.0, lo=-400.0, hi=62.0, height=300.0, length=500.0)),
        ring_card=dict(distance=120.0, size=(150.0, 70.0), angle_deg=90.0, ramp_w=12.0, e_max=1.5,
                       e_min=0.42, offset=(0.0, 0.0), temperature=4900.0, half=5.0),
        pend_card=dict(distance=150.0, size=(240.0, 200.0), angle_deg=90.0, ramp_w=90.0, e_max=1.45,
                       e_min=0.25, offset=(0.0, 0.0), temperature=4900.0, half=6.5),
        probes=dict(walnut_left=(-45.0, 10.0), walnut_right=(50.0, 40.0), walnut_far=(-30.0, 70.0),
                    linen=(36.0, -30.0)),
        sheen_card=dict(azimuth_deg=180.0, elevation_deg=38.0, distance=420.0, size=(900.0, 420.0),
                        angle_deg=90.0, ramp_w=380.0, e_max=0.5, e_min=0.0, temperature=5200.0),
    ),
    'care': dict(
        out='pb-standin-care', final=(1800, 2250), draft=(512, 640), final_samples=72,
        draft_samples=40, seed=21, white_balance_k=5300.0, exposure=-1.0,
        cam=dict(look_at=(-1.5, 3.0, 13.5), frame_w=60.0, elevation_deg=33.0, azimuth_deg=0.0,
                 focal_mm=100.0, fstop=22.0, focus=(-1.0, 3.0, 10.0)),
        post=dict(vignette=0.10, grain=0.004, focus=(0.5, 0.5)),
        slate=dict(seed=2, tone=1.0, base=(0.0160, 0.0178, 0.0218), rough=0.5, spec=0.32,
                   mottle=1.1, vein_amp=2.4, vein_w=0.003, vein_cover=(0.5, 0.58)),
        cloth=dict(center=(-0.5, 5.0), rz=30.0, W=50.0, D=42.0, t=1.0, seed=3, tone=0.64,
                   base=(0.0128, 0.0172, 0.0262),
                   creases=[(-11.0, -19.5, 72.0, 12.0, 0.5, 2.0), (7.0, -19.5, 104.0, 8.0, 0.4, 1.7),
                            (22.5, 8.0, 172.0, 10.0, 0.35, 1.8)],
                   corner_lift=4.0, puff=0.3),
        # ring position in the PAD frame (mm from the pad centre); the dimple under its shank
        ring=dict(local=(2.0, 2.0), rz=-35.0, dent=1.0, dent_r=5.5, sink=0.3),
        key=dict(target=(0.0, 0.0, 5.0), elevation_deg=20.0, distance=260.0, size=(170.0, 60.0),
                 intensity=1.3, fill=0.02, card_strength=0.8, env=1.0, back_elevation_deg=26.0,
                 band=dict(dist=80.0, lo=-75.0, hi=40.0, height=300.0, length=500.0)),
        ring_card=dict(distance=120.0, size=(150.0, 70.0), angle_deg=90.0, ramp_w=12.0, e_max=1.6,
                       e_min=0.35, offset=(0.0, 0.0), temperature=4900.0, half=5.0),
        probes=dict(cloth_left=(-16.0, 2.0), cloth_front=(-6.0, -10.0), slate_front=(-5.0, -40.0),
                    slate_far=(-10.0, 60.0)),
        sheen_card=dict(azimuth_deg=180.0, elevation_deg=24.0, distance=420.0, size=(900.0, 420.0),
                        angle_deg=90.0, ramp_w=380.0, e_max=0.12, e_min=0.0, temperature=5200.0),
    ),
}


# ---------------------------------------------------------------------------------------------
# helpers
# ---------------------------------------------------------------------------------------------
def surface_height(xy, objs, z_from=200.0):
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
    return np.maximum(out, 0.0)


def rest_on_surfaces(obj, surfs, sink=0.0, band=0.5, max_pts=800):
    bpy.context.view_layer.update()
    W = pb.world_vertices(obj)
    lo = W[W[:, 2] < W[:, 2].min() + band]
    lo = lo[::max(1, len(lo) // max_pts)]
    hz = surface_height(lo[:, :2], surfs)
    obj.location.z += float(np.max(hz - lo[:, 2])) - sink
    bpy.context.view_layer.update()


def place_camera(cam, aspect):
    look = cam['look_at']
    dist = pb.frame_distance(cam['frame_w'], 1.0, cam['focal_mm'], aspect=aspect)
    c = Vector(look) + pb._sph(cam['azimuth_deg'], cam['elevation_deg'], dist)
    fd = (Vector(cam['focus']) - c).length if cam.get('focus') else None
    return pb.camera(look_at=look, distance=dist, elevation_deg=cam['elevation_deg'],
                     azimuth_deg=cam['azimuth_deg'], focal_mm=cam['focal_mm'], fstop=cam['fstop'],
                     focus_distance=fd, roll_deg=cam.get('roll_deg', 0.0)), c


def face_top(ring):
    me = ring.data
    mi = np.empty(len(me.polygons), np.int32)
    me.polygons.foreach_get('material_index', mi)
    W = pb.world_vertices(ring)
    return Vector(W[W[:, 2] > W[:, 2].max() - 0.05].mean(0))


def mirror_dir(point, cam_pos, normal=(0, 0, 1)):
    n = Vector(normal).normalized()
    vd = (Vector(point) - Vector(cam_pos)).normalized()
    return vd - 2 * vd.dot(n) * n


def drape_z(dense_xy, surfs, win=1.6, step=0.4):
    """Surface height under a chain path, dilated over +-win mm and smoothed, so the chain
    bridges small steps (a hem, a cloth edge) instead of diving into them."""
    z = surface_height(dense_xy, surfs)
    k = max(1, int(round(win / step)))
    zp = np.pad(z, k, mode='edge')
    dil = np.max(np.stack([zp[i:i + len(z)] for i in range(2 * k + 1)]), 0)
    ker = np.ones(2 * k + 1) / (2 * k + 1)
    sm = np.convolve(np.pad(dil, k, mode='edge'), ker, mode='valid')
    return np.maximum(sm, z)


# ---------------------------------------------------------------------------------------------
# story
# ---------------------------------------------------------------------------------------------
def build_story(S):
    wn = S['walnut']
    ground = pb.ground(slx.walnut2(rotation_deg=wn['rotation_deg'], seed=wn['seed'], tone=wn['tone'],
                                   base=wn['base'], contrast=wn['contrast'], pitch=wn['pitch'],
                                   rough=wn['rough'], spec=wn['spec']), size=(900.0, 900.0))
    ln = S['linen']
    lmat = slx.linen2(seed=ln['seed'], tone=ln['tone'], cool=ln['cool'],
                      hem=dict(w=ln['width'], stitch_e=2.0, pitch=2.5))
    strip = slx.linen_strip2(lmat, ln['through'], ln['angle_deg'], width=ln['width'], s0=ln['s0'],
                             s_fold=ln['s_fold'], back=ln['back'], fold_tilt=ln['fold_tilt'],
                             ridges=ln['ridges'], flat=ln['flat'], seed=ln['seed'],
                             edge_wobble=ln.get('edge_wobble', 0.7))
    sg = S['signet']
    shank, face = slx.brockton_mats()
    ring = pb.signet_ring(material=shank, face_material=face)
    pb.set_pose(ring, (sg['loc'][0], sg['loc'][1], 8.0), (0, 0, sg['rz']))
    rest_on_surfaces(ring, [strip], sink=sg['sink'])
    nk = necklace_story(S['pendant'], [ground, strip])
    return dict(ground=ground, ring=ring, strip=strip, necklace=nk, pendant=nk['pendant'], probes=S.get('probes'),
                pieces=[ring, nk['pendant']] + nk['chain']['links'] + nk['chain']['parts'])


def necklace_story(P, surfs):
    """The Bellwoods face-up, its chain threaded through the bail.  Both arms leave the bail along
    the bail's hole axis.  The clasp arm wraps round the pendant's left side and runs into a loose
    counter-clockwise coil, turning inward at the end so the lobster clasp lies across the middle
    of the coil; the other arm drapes across the linen and runs out of frame (its end never
    shows).  Waypoints are world (x, y) mm; the coil is entered along its tangent."""
    body, face, chain_mat = slx.bellwoods_mats(P['face_rough'])
    pend = pb.round_pendant(material=body, face_material=face)
    pend.rotation_euler = (0, 0, math.radians(P['rot']))
    pend.location = (P['center'][0], P['center'][1], 0)
    bpy.context.view_layer.update()
    pb.settle(pend, 0.0)
    c, ax, r_in, r_out = pb.pendant_bail_frame(pend)
    pc = np.array(c)
    a2 = np.array([ax[0], ax[1]], float)
    a2 /= np.linalg.norm(a2)
    if a2[0] < 0:
        a2 = -a2                                   # +a2 = toward the out arm (frame right)
    cl = P['coil']
    Lp = np.array(P['coil_lead'], float)
    pp = pb.pool_path(center=cl['center'], r_outer=cl['r_outer'], r_inner=cl['r_inner'],
                      turns=cl['turns'], wobble=cl['wobble'], seed=cl['seed'], z=0.0, lead=tuple(Lp))
    T = pp[12, :2]
    dT = (T - Lp) / np.linalg.norm(T - Lp)
    # inward turn at the coil's end: the clasp then lies across the coil's middle
    cc = np.array(cl['center'], float)
    E = pp[-1, :2]
    tail = []
    for fr, rot in ((0.93, 10.0), (0.8, 19.0), (0.64, 25.0)):
        v = (E - cc) * fr
        ca, sa = math.cos(math.radians(rot)), math.sin(math.radians(rot))
        tail.append(cc + np.array([v[0] * ca - v[1] * sa, v[0] * sa + v[1] * ca]))
    out_arm = [pc[:2] + a2 * 2.5, pc[:2] + a2 * 6.0] + [np.array(q, float) for q in P['out_arm']]
    clasp_arm = [pc[:2] - a2 * 2.5, pc[:2] - a2 * 6.0] + [np.array(q, float) for q in P['wrap']] + \
                [Lp - dT * 7.0, Lp]
    pts = list(reversed(out_arm)) + [pc[:2]] + clasp_arm + [q[:2] for q in pp[1:]] + tail
    pts = np.array(pts)
    dense = pb._resample(np.column_stack([pts, np.zeros(len(pts))]), 0.4)
    dense[:, 2] = drape_z(dense[:, :2], [s for s in surfs if s.name != 'pb_ground'])
    z_hole_bottom = pc[2] - r_in
    d = np.linalg.norm(dense[:, :2] - pc[None, :2], axis=1)
    s = np.clip((d - 1.2) / 5.5, 0, 1)
    lift = z_hole_bottom * (1 - s ** 2 * (3 - 2 * s))
    dense[:, 2] = np.maximum(dense[:, 2], lift)
    ch = pb.cable_chain(dense[::2], material=chain_mat, mode='surface', seed=P['chain_seed'],
                        clasp_end=True, ring_start=False, name='bellwoods_chain')
    L = float(np.sum(np.linalg.norm(np.diff(dense, axis=0), axis=1)))
    i_b = int(np.argmin(d))
    L_clasp_arm = float(np.sum(np.linalg.norm(np.diff(dense[i_b:], axis=0), axis=1)))
    pcen = np.array(P['center'], float)
    far = np.linalg.norm(dense[:, :2] - pcen[None], axis=1)
    away = d > 8.0
    pb._log('chain path %.0f mm modelled, bail -> clasp %.0f mm (necklace is 508 mm); closest '
            'approach to the pendant centre away from the bail %.1f mm (disc r = 10)'
            % (L, L_clasp_arm, far[away].min()))
    clasp = [o for o in ch['parts'] if o.name.startswith('lobster_clasp')]
    if clasp and P.get('clasp_tilt'):
        o = clasp[0]
        Mw = o.matrix_world.copy()
        axis = (Mw.to_3x3() @ Vector((0, 1, 0))).normalized()
        piv = Mw.translation.copy()
        Rm = Matrix.Rotation(math.radians(P['clasp_tilt']), 4, axis)
        o.matrix_world = Matrix.Translation(piv) @ Rm @ Matrix.Translation(-piv) @ Mw
        bpy.context.view_layer.update()
        W = pb.world_vertices(o)
        o.location.z -= W[:, 2].min()
        bpy.context.view_layer.update()
    return dict(pendant=pend, chain=ch, bail_center=c, path=dense)


# ---------------------------------------------------------------------------------------------
# care
# ---------------------------------------------------------------------------------------------
def build_care(S):
    sl = S['slate']
    ground = pb.ground(slx.slate2(seed=sl['seed'], tone=sl['tone'], base=sl['base'], rough=sl['rough'],
                                  spec=sl['spec'], mottle=sl.get('mottle', 0.55), vein_amp=sl.get('vein_amp', 0.9),
                                  vein_w=sl.get('vein_w', 0.0022), vein_cover=sl.get('vein_cover', (0.6, 0.66))),
                       size=(900.0, 900.0))
    C = S['cloth']
    rg = S['ring']
    lx, ly = rg['local']
    cloth, info = slx.polishing_cloth(W=C['W'], D=C['D'], t=C['t'], seed=C['seed'], creases=C['creases'],
                                      corner_c=C.get('corner_c', 15.0),
                                      corner_lift=C['corner_lift'], puff=C['puff'],
                                      dents=[(lx, ly, rg['dent'], rg['dent_r'], rg['dent_r'])])
    cloth.data.materials.append(slx.microfibre2(seed=C['seed'], tone=C['tone'], base=C['base'],
                                                sheet_rect=info['sheet_rect']))
    cloth.location = (C['center'][0], C['center'][1], -0.05)
    cloth.rotation_euler = (0, 0, math.radians(C['rz']))
    bpy.context.view_layer.update()
    wpos = cloth.matrix_world @ Vector((lx, ly, 0))
    shank, face = slx.brockton_mats()
    ring = pb.signet_ring(material=shank, face_material=face)
    pb.set_pose(ring, (wpos.x, wpos.y, 20.0), (0, 0, rg['rz']))
    rest_on_surfaces(ring, [cloth], sink=rg['sink'])
    return dict(ground=ground, ring=ring, cloth=cloth, pieces=[ring], probes=S.get('probes'))


BUILDERS = dict(story=build_story, care=build_care)


# ---------------------------------------------------------------------------------------------
# lights
# ---------------------------------------------------------------------------------------------
def lights(S, built, cam_pos):
    k = S['key']
    tgt = k['target']
    out = pb.key_light(target=tgt, azimuth_deg=WINDOW['azimuth_deg'], elevation_deg=k['elevation_deg'],
                       distance=k['distance'], size=tuple(k['size']), intensity=k['intensity'],
                       temperature=WINDOW['temperature'], spread_deg=WINDOW['spread_deg'], fill=k['fill'],
                       card_strength=k['card_strength'], env=k['env'], camera_azimuth_deg=0.0,
                       back_elevation_deg=k['back_elevation_deg'])
    out['key'].visible_camera = False
    if k.get('band'):
        out['flags'] = slx.band_flags(tgt, WINDOW['azimuth_deg'], name='pb_fgflag', **k['band'])
    ring = built.get('ring')
    if ring is not None and S.get('ring_card'):
        f = S['ring_card']
        ft = face_top(ring)
        m = mirror_dir(ft, cam_pos)
        slx.ramp_card('pb_ring_card', ft, m, f['distance'], f['size'], f['angle_deg'], f['ramp_w'],
                      f['e_max'], f['e_min'], f['temperature'], f['offset'],
                      receivers=slx.collection_of('recv_ring', [ring]),
                      opaque_from=(tuple(ft), f['half']))
    pend = built.get('pendant')
    if pend is not None and S.get('pend_card'):
        f = S['pend_card']
        pc = pend.matrix_world @ Vector((0.0, 0.0, 2.0))
        nrm = (pend.matrix_world.to_3x3() @ Vector((0, 0, 1))).normalized()
        m = mirror_dir(pc, cam_pos, nrm)
        slx.ramp_card('pb_pend_card', pc, m, f['distance'], f['size'], f['angle_deg'], f['ramp_w'],
                      f['e_max'], f['e_min'], f['temperature'], f['offset'],
                      receivers=slx.collection_of('recv_pend', [pend]),
                      opaque_from=(tuple(pc), f['half']))
    if S.get('sheen_card') and built.get('ground') is not None:
        f = S['sheen_card']
        d = pb._sph(f['azimuth_deg'], f['elevation_deg'], 1.0)
        slx.ramp_card('pb_sheen_card', Vector(S['cam']['look_at']), d, f['distance'], f['size'],
                      f['angle_deg'], f['ramp_w'], f['e_max'], f['e_min'], f['temperature'],
                      receivers=slx.collection_of('recv_ground', [built['ground']]), feather=0.3)
    return out


# ---------------------------------------------------------------------------------------------
# metrics
# ---------------------------------------------------------------------------------------------
def _hull(P):
    P = sorted(map(tuple, P))
    if len(P) < 3:
        return P

    def cross(o, a, b):
        return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])
    lo, up = [], []
    for p in P:
        while len(lo) >= 2 and cross(lo[-2], lo[-1], p) <= 0:
            lo.pop()
        lo.append(p)
    for p in reversed(P):
        while len(up) >= 2 and cross(up[-2], up[-1], p) <= 0:
            up.pop()
        up.append(p)
    return lo[:-1] + up[:-1]


def write_layout(path, built, cam, sc):
    bpy.context.view_layer.update()
    lay = dict(size=[sc.render.resolution_x, sc.render.resolution_y])
    ring = built.get('ring')
    if ring is not None:
        lay['ring_box'] = slx.bbox_px([ring], cam, sc)
        fp = slx.face_polygon(ring, 1, cam, sc)
        W = pb.world_vertices(ring)
        top = W[W[:, 2] > W[:, 2].max() - 0.05]
        lay['ring_face'] = [list(p) for p in _hull(slx.project(cam, sc, top[::3]))]
    pend = built.get('pendant')
    if pend is not None:
        lay['pend_box'] = slx.bbox_px([pend], cam, sc)
        lay['pend_face'] = [list(p) for p in _hull(slx.face_polygon(pend, 1, cam, sc))]
        nk = built['necklace']
        lay['chain_box'] = slx.bbox_px(nk['chain']['links'][::3] + nk['chain']['parts'], cam, sc, step=3)
        cl = [o for o in nk['chain']['parts'] if o.name.startswith('lobster')]
        if cl:
            lay['clasp_box'] = slx.bbox_px(cl, cam, sc, step=3)
    if built.get('cloth') is not None:
        lay['cloth_box'] = slx.bbox_px([built['cloth']], cam, sc, step=11)
    pr = {}
    surfs = [o for o in (built.get('cloth'), built.get('strip')) if o is not None]
    for nm, (x, y) in (built.get('probes') or {}).items():
        z = float(surface_height([(x, y)], surfs)[0]) if surfs else 0.0
        pr[nm] = list(slx.project(cam, sc, [(x, y, z)])[0])
    lay['probes'] = pr
    with open(path + '.layout.json', 'w') as fh:
        json.dump(lay, fh)
    return lay


GRADE = dict(y0=6.0, y1=46.0, k0=0.42, warm=(1.0, 0.985, 0.955))


def grade(src, dst, g=GRADE):
    """Shadow-only grade (applied to the raw render, before pblib.post_process): below luma y1
    the colour is pulled toward a slightly warm neutral, down to k0 of its chroma at luma y0.
    The Khronos PBR Neutral toe subtracts the darkest channel in deep shadow, which turns any
    warm dark (walnut, warm-lit charcoal) orange-brown; this undoes that and nothing else.
    Pixels above luma y1 (all lit brass, cloth and wood) are untouched."""
    from PIL import Image
    a = np.asarray(Image.open(src).convert('RGB')).astype(np.float64)
    Y = 0.299 * a[..., 0] + 0.587 * a[..., 1] + 0.114 * a[..., 2]
    t = np.clip((Y - g['y0']) / (g['y1'] - g['y0']), 0, 1)
    t = t * t * (3 - 2 * t)
    k = g['k0'] + (1 - g['k0']) * t
    neut = Y[..., None] * np.array(g['warm'])[None, None, :]
    neut *= (Y / np.maximum(0.299 * neut[..., 0] + 0.587 * neut[..., 1] + 0.114 * neut[..., 2], 1e-6))[..., None]
    out = neut + (a - neut) * k[..., None]
    Image.fromarray(np.clip(out + 0.5, 0, 255).astype(np.uint8), 'RGB').save(dst)
    return dst


def metrics(png, lay=None):
    from PIL import Image, ImageDraw
    im = np.asarray(Image.open(png).convert('RGB')).astype(float)
    H, W = im.shape[:2]
    if lay is None:
        for cand in (png + '.layout.json', png.replace('_graded.png', '.png') + '.layout.json'):
            if os.path.exists(cand):
                lay = json.load(open(cand))
                break
    sx = W / lay['size'][0] if lay else 1.0
    Y = 0.299 * im[..., 0] + 0.587 * im[..., 1] + 0.114 * im[..., 2]
    mx = im.max(2)
    mn = im.min(2)
    sat = np.where(mx > 0, (mx - mn) / np.maximum(mx, 1e-6), 0)
    out = {}
    out['mean'] = Y.mean()
    th = W // 3
    out['left/right third'] = Y[:, :th].mean() / max(Y[:, -th:].mean(), 1e-6)
    out['top25'] = Y[:H // 4].mean()
    out['bottom15'] = Y[-int(H * 0.15):].mean()
    out['mid'] = Y[int(H * 0.3):int(H * 0.7)].mean()
    m = (Y >= 10) & (Y <= 15)
    if m.sum() > 50:
        out['deep sat'] = float(np.median(sat[m]))
        out['deep R-B'] = float(np.mean(im[..., 0][m] - im[..., 2][m]))
    out['clipped %'] = 100.0 * np.mean(mx >= 254.5)

    def poly_mask(poly):
        mk = Image.new('L', (W, H), 0)
        ImageDraw.Draw(mk).polygon([(x * sx, y * sx) for x, y in poly], fill=255)
        a = np.asarray(mk) > 0
        # erode a little (edges)
        return a

    def hue_of(mask):
        r, g, b = im[..., 0][mask], im[..., 1][mask], im[..., 2][mask]
        mxx = np.maximum(np.maximum(r, g), b)
        mnn = np.minimum(np.minimum(r, g), b)
        d = np.maximum(mxx - mnn, 1e-6)
        h = np.where(mxx == r, ((g - b) / d) % 6, np.where(mxx == g, (b - r) / d + 2, (r - g) / d + 4)) * 60
        return float(np.median(h)), float(np.median(d / np.maximum(mxx, 1e-6)))
    if lay:
        for key in ('ring_face', 'pend_face'):
            if key in lay and len(lay[key]) >= 3:
                mk = poly_mask(lay[key])
                v = Y[mk]
                if v.size:
                    out[key + ' p99/p50/p5'] = (np.percentile(v, 99), np.percentile(v, 50), np.percentile(v, 5))
                    out[key + ' hue/sat'] = hue_of(mk & (Y > 60))
        if 'ring_box' in lay:
            x0, y0, x1, y1 = [int(v * sx) for v in lay['ring_box']]
            mk = np.zeros((H, W), bool)
            mk[max(y0, 0):y1, max(x0, 0):x1] = True
            if 'ring_face' in lay:
                mk &= ~poly_mask(lay['ring_face'])
            mk &= Y > 70
            if mk.sum():
                out['ring shank hue/sat (Y>70)'] = hue_of(mk)
                out['ring shank p90'] = float(np.percentile(Y[mk], 90))
        for key in ('ring_box', 'pend_box', 'chain_box', 'clasp_box', 'cloth_box'):
            if key in lay:
                x0, y0, x1, y1 = lay[key]
                Wl, Hl = lay['size']
                out[key + ' margins %'] = (round(100 * x0 / Wl, 1), round(100 * y0 / Hl, 1),
                                           round(100 * (Wl - x1) / Wl, 1), round(100 * (Hl - y1) / Hl, 1))
    if lay and lay.get('probes'):
        for nm, (px, py) in lay['probes'].items():
            x, y = int(px * sx), int(py * sx)
            r = max(3, int(6 * sx))
            if 0 <= x < W and 0 <= y < H:
                patch = im[max(0, y - r):y + r + 1, max(0, x - r):x + r + 1].reshape(-1, 3).mean(0)
                out['probe ' + nm + ' rgb'] = tuple(patch)
    for k_, v in out.items():
        if isinstance(v, tuple):
            print('  %-28s %s' % (k_, ', '.join('%.2f' % x for x in v)))
        else:
            print('  %-28s %.3f' % (k_, v))
    return out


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
    W, H = S['final'] if args.final else S['draft']
    spp = S['final_samples'] if args.final else S['draft_samples']
    if args.size:
        W, H = map(int, args.size.lower().split('x'))
    if args.samples:
        spp = args.samples
    seed = args.seed if args.seed is not None else S['seed']
    sc = pb.setup_scene(W, H, spp, seed=seed, white_balance_k=S['white_balance_k'], exposure=S['exposure'])
    t0 = time.time()
    built = BUILDERS[name](S)
    cam_obj, cam_pos = place_camera(S['cam'], W / H)
    lights(S, built, cam_pos)
    if args.topdown:
        cd = bpy.data.cameras.new('top')
        cd.type = 'ORTHO'
        cd.ortho_scale = args.topdown_scale
        ob = bpy.data.objects.new('top', cd)
        pb._link(ob)
        lk = S['cam']['look_at']
        ob.location = (lk[0], lk[1], 400.0)
        sc.camera = ob
    if args.border:
        x0, y0, x1, y1 = map(float, args.border.split(','))
        sc.render.use_border = True
        sc.render.use_crop_to_border = True
        sc.render.border_min_x, sc.render.border_max_x = x0, x1
        sc.render.border_min_y, sc.render.border_max_y = 1 - y1, 1 - y0
    pb._log('set built in %.1f s' % (time.time() - t0))
    tag = (args.tag or '') + ('_top' if args.topdown else '')
    if args.final and not (args.test or args.border):
        raw = os.path.join(OUT, 'raw', S['out'] + '.png')
    elif args.test or args.border or args.topdown:
        raw = os.path.join(OUT, 'tests', S['out'] + ('-final' if args.final else '-draft') + tag + '.png')
    else:
        raw = os.path.join(OUT, 'raw', S['out'] + '-draft.png')
    lay = None
    if not args.topdown and not args.border:
        lay = write_layout(raw, built, cam_obj, sc)
    pb.render(raw)
    graded = raw
    if not args.topdown:
        graded = os.path.splitext(raw)[0] + '_graded.png'
        grade(raw, graded)
    if lay is not None:
        print('[metrics] %s (graded)' % os.path.basename(raw))
        metrics(graded, lay)
    if args.final and not (args.test or args.border):
        pb.post_process(graded, os.path.join(OUT, 'final', S['out'] + '.jpg'), size=tuple(S['final']),
                        seed=seed, **S['post'])
    elif not (args.test or args.border or args.topdown):
        pb.post_process(graded, os.path.join(OUT, 'drafts', S['out'] + '-draft.jpg'), size=(W, H),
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
