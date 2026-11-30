"""pblib - shared render library for Parkdale Brass stand-in renders.

Blender 5.3 (bpy module), Cycles CPU.  1 Blender unit = 1 mm everywhere.
Coordinate convention: Z is up, the ground is the plane z = 0, the default camera
looks along +Y (camera sits on the -Y side).  See pblib.md for the API reference.

These renders are clearly-labelled STAND-INS for the unpublished preview only.
"""
import bpy, bmesh, math, os, time, hashlib, json, warnings
import numpy as np
from mathutils import Vector, Matrix, Quaternion

VERSION = 7
HERE = os.path.dirname(os.path.abspath(__file__))
CACHE_DIR = os.path.join(HERE, '.pbcache')

# ----------------------------------------------------------------------------
# colour constants (scene-linear Rec.709)
# ----------------------------------------------------------------------------

def srgb_to_linear(c):
    """sRGB 0..1 (scalar or tuple) -> scene linear."""
    def f(v):
        return v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4
    if hasattr(c, '__len__'):
        return tuple(f(v) for v in c)
    return f(c)


def hex_to_linear(h):
    h = h.lstrip('#')
    return srgb_to_linear(tuple(int(h[i:i + 2], 16) / 255.0 for i in (0, 2, 4)))


BRASS_POLISHED = (0.91, 0.78, 0.42)    # measured-style F0 for polished yellow brass
BRASS_RAW = (0.85, 0.69, 0.34)         # raw satin: a touch darker and warmer than polished
CHROME = (0.63, 0.645, 0.675)          # bright, slightly cool
ONYX = hex_to_linear('#121211')
RAISED_BLACK = hex_to_linear('#1B1A18')
ROYAL_GREEN = hex_to_linear('#173F31')
IVORY = hex_to_linear('#F2EBDD')


def _log(*a):
    print('[pblib]', *a, flush=True)


# ----------------------------------------------------------------------------
# scene
# ----------------------------------------------------------------------------

def setup_scene(width=800, height=1000, samples=64, seed=0, threads=2, exposure=-1.0,
                view_transform='Khronos PBR Neutral', look=None, white_balance_k=5300.0,
                adaptive_threshold=0.025, world_color=(0.0022, 0.0019, 0.0016),
                world_strength=1.0):
    """Reset Blender and configure a Cycles CPU scene in millimetres.  Returns the scene.
    Tone mapping defaults to Khronos PBR Neutral (built for e-commerce colour fidelity: brass
    base colour survives; AgX turns brass khaki-olive).  view_transform='AgX' uses AgX Punchy."""
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.render.engine = 'CYCLES'
    cy = sc.cycles
    cy.device = 'CPU'
    cy.samples = int(samples)
    cy.use_adaptive_sampling = True
    cy.adaptive_threshold = adaptive_threshold
    cy.adaptive_min_samples = max(12, int(samples) // 4)
    cy.use_denoising = True
    cy.denoiser = 'OPENIMAGEDENOISE'
    cy.denoising_input_passes = 'RGB_ALBEDO_NORMAL'
    cy.denoising_prefilter = 'ACCURATE'
    cy.denoising_quality = 'HIGH'
    cy.max_bounces = 8
    cy.diffuse_bounces = 2
    cy.glossy_bounces = 6
    cy.transmission_bounces = 0
    cy.volume_bounces = 0
    cy.transparent_max_bounces = 4
    cy.caustics_reflective = False
    cy.caustics_refractive = False
    cy.blur_glossy = 0.5
    cy.sample_clamp_direct = 0.0
    cy.sample_clamp_indirect = 8.0
    cy.seed = int(seed)
    cy.use_light_tree = True
    cy.pixel_filter_type = 'BLACKMAN_HARRIS'
    cy.filter_width = 1.5
    r = sc.render
    r.resolution_x, r.resolution_y = int(width), int(height)
    r.resolution_percentage = 100
    r.threads_mode = 'FIXED'
    r.threads = int(threads)
    r.film_transparent = False
    r.dither_intensity = 1.0
    r.image_settings.file_format = 'PNG'
    r.image_settings.color_mode = 'RGB'
    r.image_settings.color_depth = '8'
    r.image_settings.compression = 15
    sc.display_settings.display_device = 'sRGB'
    vs = sc.view_settings
    vs.view_transform = view_transform
    if look is None:
        look = 'AgX - Punchy' if view_transform == 'AgX' else 'None'
    vs.look = look
    vs.exposure = exposure
    vs.gamma = 1.0
    if white_balance_k:
        vs.use_white_balance = True
        vs.white_balance_temperature = white_balance_k
        vs.white_balance_tint = 0.0
    us = sc.unit_settings
    us.system = 'METRIC'
    us.scale_length = 0.001
    us.length_unit = 'MILLIMETERS'
    w = bpy.data.worlds.new('pb_world')
    sc.world = w
    nt = w.node_tree
    bg = nt.nodes.get('Background')
    bg.inputs['Color'].default_value = (*world_color, 1.0)
    bg.inputs['Strength'].default_value = world_strength
    try:
        # never light-sample the world: it is near black for lighting and only matters to glossy
        # rays (studio_env).  Light-sampling it made every shading point pay for the env graph.
        w.cycles.sampling_method = 'NONE'
    except Exception:
        pass
    return sc


def render(path, scene=None):
    """Render the scene to PNG at `path`; prints and returns seconds taken."""
    sc = scene or bpy.context.scene
    path = os.path.abspath(path)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    sc.render.filepath = path
    t = time.time()
    bpy.ops.render.render(write_still=True)
    dt = time.time() - t
    mp = sc.render.resolution_x * sc.render.resolution_y / 1e6
    _log('rendered %s  %dx%d  %d spp  %.1f s  (%.1f s/MP at %d threads)' % (
        os.path.basename(path), sc.render.resolution_x, sc.render.resolution_y,
        sc.cycles.samples, dt, dt / mp, sc.render.threads))
    return dt


# ----------------------------------------------------------------------------
# shader node builder
# ----------------------------------------------------------------------------

def _first_enabled_output(node):
    for s in node.outputs:
        if s.enabled:
            return s
    return node.outputs[0]


class NB:
    """Tiny helper for building shader node graphs from Python."""

    def __init__(self, nt):
        self.nt, self.N, self.L = nt, nt.nodes, nt.links

    def sock_in(self, node, key):
        if isinstance(key, int):
            return node.inputs[key]
        for s in node.inputs:
            if s.name == key and s.enabled:
                return s
        for s in node.inputs:
            if s.identifier == key:
                return s
        return node.inputs[key]

    def set(self, node, key, val):
        sock = key if isinstance(key, bpy.types.NodeSocket) else self.sock_in(node, key)
        if isinstance(val, bpy.types.Node):
            val = _first_enabled_output(val)
        if isinstance(val, bpy.types.NodeSocket):
            self.L.new(val, sock)
            return
        dv = sock.default_value
        if hasattr(dv, '__len__'):
            n = len(dv)
            if not hasattr(val, '__len__'):
                val = (val,) * n if n != 4 else (val, val, val, 1.0)
            val = tuple(val)
            if len(val) < n:
                val = val + (1.0,) * (n - len(val))
            sock.default_value = val[:n]
        else:
            sock.default_value = val

    def node(self, typ, props=None, ins=None):
        nd = self.N.new(typ)
        for k, v in (props or {}).items():
            setattr(nd, k, v)
        for k, v in (ins or {}).items():
            self.set(nd, k, v)
        return nd

    # float math
    def m(self, op, a, b=0.0, c=0.0, clamp=False):
        nd = self.N.new('ShaderNodeMath')
        nd.operation = op
        nd.use_clamp = clamp
        self.set(nd, 0, a)
        self.set(nd, 1, b)
        self.set(nd, 2, c)
        return nd.outputs[0]

    def add(self, a, b): return self.m('ADD', a, b)
    def sub(self, a, b): return self.m('SUBTRACT', a, b)
    def mul(self, a, b): return self.m('MULTIPLY', a, b)
    def div(self, a, b): return self.m('DIVIDE', a, b)
    def mn(self, a, b): return self.m('MINIMUM', a, b)
    def mx(self, a, b): return self.m('MAXIMUM', a, b)
    def flo(self, a): return self.m('FLOOR', a)
    def ab(self, a): return self.m('ABSOLUTE', a)
    def sqrt(self, a): return self.m('SQRT', self.mx(a, 0.0))
    def pw(self, a, b): return self.m('POWER', a, b)
    def fmod(self, a, b): return self.m('FLOORED_MODULO', a, b)
    def lt(self, a, b): return self.m('LESS_THAN', a, b)
    def gt(self, a, b): return self.m('GREATER_THAN', a, b)
    def madd(self, a, b, c): return self.m('MULTIPLY_ADD', a, b, c)
    def clamp01(self, a): return self.m('ADD', a, 0.0, clamp=True)

    def lerp(self, a, b, t):
        return self.madd(self.sub(b, a), t, a)

    def ss(self, x, e0, e1):
        nd = self.node('ShaderNodeMapRange', {'interpolation_type': 'SMOOTHSTEP', 'clamp': True})
        self.set(nd, 'Value', x)
        self.set(nd, 'From Min', e0)
        self.set(nd, 'From Max', e1)
        self.set(nd, 'To Min', 0.0)
        self.set(nd, 'To Max', 1.0)
        return _first_enabled_output(nd)

    def remap(self, x, a, b, c, d, clamp=True):
        nd = self.node('ShaderNodeMapRange', {'clamp': clamp})
        self.set(nd, 'Value', x)
        self.set(nd, 'From Min', a)
        self.set(nd, 'From Max', b)
        self.set(nd, 'To Min', c)
        self.set(nd, 'To Max', d)
        return _first_enabled_output(nd)

    # vectors
    def vec(self, x, y, z):
        nd = self.N.new('ShaderNodeCombineXYZ')
        self.set(nd, 0, x)
        self.set(nd, 1, y)
        self.set(nd, 2, z)
        return nd.outputs[0]

    def sep(self, v):
        nd = self.N.new('ShaderNodeSeparateXYZ')
        self.set(nd, 0, v)
        return nd.outputs[0], nd.outputs[1], nd.outputs[2]

    def vm(self, op, a, b=None, s=None):
        nd = self.N.new('ShaderNodeVectorMath')
        nd.operation = op
        self.set(nd, 0, a)
        if b is not None:
            self.set(nd, 1, b)
        if s is not None:
            self.set(nd, 'Scale', s)
        return _first_enabled_output(nd)

    def mapping(self, v, loc=(0, 0, 0), rot_deg=(0, 0, 0), scale=(1, 1, 1)):
        nd = self.node('ShaderNodeMapping')
        self.set(nd, 'Vector', v)
        self.set(nd, 'Location', loc)
        self.set(nd, 'Rotation', tuple(math.radians(r) for r in rot_deg))
        self.set(nd, 'Scale', scale)
        return nd.outputs[0]

    # textures
    def noise(self, v, scale=1.0, detail=2.0, rough=0.5, dist=0.0, lac=2.0, out='Fac', w=None):
        nd = self.node('ShaderNodeTexNoise')
        if w is not None:
            nd.noise_dimensions = '4D'
            self.set(nd, 'W', w)
        self.set(nd, 'Vector', v)
        self.set(nd, 'Scale', scale)
        self.set(nd, 'Detail', detail)
        self.set(nd, 'Roughness', rough)
        self.set(nd, 'Lacunarity', lac)
        self.set(nd, 'Distortion', dist)
        return nd.outputs[out]

    def white(self, v, out='Value'):
        nd = self.node('ShaderNodeTexWhiteNoise', {'noise_dimensions': '3D'})
        self.set(nd, 'Vector', v)
        return nd.outputs[out]

    def voronoi(self, v, scale=1.0, feature='F1', rand=1.0, out='Distance', smooth=0.0):
        nd = self.node('ShaderNodeTexVoronoi', {'feature': feature})
        self.set(nd, 'Vector', v)
        self.set(nd, 'Scale', scale)
        self.set(nd, 'Randomness', rand)
        if feature == 'SMOOTH_F1':
            self.set(nd, 'Smoothness', smooth)
        return nd.outputs[out]

    def wave(self, v, scale=1.0, dist=0.0, detail=2.0, dscale=1.0, droughness=0.5,
             direction='X', profile='SIN', phase=0.0):
        nd = self.node('ShaderNodeTexWave', {'wave_type': 'BANDS', 'bands_direction': direction,
                                             'wave_profile': profile})
        self.set(nd, 'Vector', v)
        self.set(nd, 'Scale', scale)
        self.set(nd, 'Distortion', dist)
        self.set(nd, 'Detail', detail)
        self.set(nd, 'Detail Scale', dscale)
        self.set(nd, 'Detail Roughness', droughness)
        self.set(nd, 'Phase Offset', phase)
        return nd.outputs['Fac']

    def mixc(self, fac, a, b, blend='MIX'):
        nd = self.node('ShaderNodeMix', {'data_type': 'RGBA', 'blend_type': blend})
        self.set(nd, 'Factor', fac)
        self.set(nd, 'A', a)
        self.set(nd, 'B', b)
        return _first_enabled_output(nd)

    def mulc(self, color, f):
        """colour * scalar (scalar may be a socket)."""
        return self.vm('SCALE', color, s=f)

    def bump(self, height, strength=1.0, distance=0.01, normal=None):
        nd = self.node('ShaderNodeBump')
        self.set(nd, 'Height', height)
        self.set(nd, 'Strength', strength)
        self.set(nd, 'Distance', distance)
        if normal is not None:
            self.set(nd, 'Normal', normal)
        return nd.outputs['Normal']


def _new_mat(name):
    mat = bpy.data.materials.new(name)
    with warnings.catch_warnings():
        warnings.simplefilter('ignore')
        mat.use_nodes = True
    nt = mat.node_tree
    bsdf = nt.nodes.get('Principled BSDF')
    return mat, nt, bsdf, NB(nt)


def _coords(nb, space='Object'):
    tc = nb.node('ShaderNodeTexCoord')
    return tc.outputs[space]


def _uv(nb, name='UVMap'):
    nd = nb.node('ShaderNodeUVMap', {'uv_map': name})
    return nd.outputs['UV']


# ----------------------------------------------------------------------------
# metal materials
# ----------------------------------------------------------------------------

def _metal(name, base, rough, rough_var=0.04, aniso=0.0, brush=0.0, scratches=0.3,
           tone_var=0.08, seed=0.0, spec_tint=(1.0, 1.0, 1.0), micro=0.02):
    """Generic metal: brushed micro-grain along UV 'U' (mm), sparse fine scratches in two
    directions, slow tonal drift and roughness variation.  Kept lean for render speed."""
    mat, nt, bsdf, nb = _new_mat(name)
    bsdf.inputs['Metallic'].default_value = 1.0
    nb.set(bsdf, 'Specular Tint', spec_tint)
    P = _coords(nb, 'Object')
    u, v, _ = nb.sep(_uv(nb))
    s = float(seed) * 17.123
    # tonal drift (large and slow): darker / slightly browner patches, a few brighter
    tone = nb.noise(nb.vm('ADD', P, (s, s * 0.7, s * 1.3)), scale=0.11, detail=2, rough=0.55, out='Color')
    t1, t2, _ = nb.sep(tone)
    dark = tuple(c * f for c, f in zip(base, (0.84, 0.82, 0.76)))
    light = tuple(min(1.0, c * f) for c, f in zip(base, (1.04, 1.045, 1.06)))
    col = nb.mixc(nb.mul(nb.remap(t1, 0.35, 0.68, 0.0, 1.0), tone_var / 0.08 * 0.55), base, dark)
    col = nb.mixc(nb.mul(nb.remap(t2, 0.5, 0.75, 0.0, 1.0), tone_var / 0.08 * 0.35), col, light)
    # brushed streaks along U (long) / across V (very fine)
    bru = nb.noise(nb.vec(nb.mul(u, 0.3), nb.mul(v, 50.0), s), scale=1.0, detail=4, rough=0.6)
    # sparse fine scratches: isolines of stretched noise, two directions, masked
    sc_h = None
    if scratches > 0:
        for k, rot in enumerate(((0, 0, 23), (25, 0, 118))):
            Pk = nb.mapping(P, loc=(s * 3 + k * 11, k * 5.0, 0), rot_deg=rot, scale=(0.16, 3.5, 0.16))
            n = nb.noise(Pk, scale=1.0, detail=1.5, rough=0.4)
            line = nb.sub(1.0, nb.ss(nb.ab(nb.sub(n, 0.5)), 0.0, 0.007))
            sc_h = line if sc_h is None else nb.mx(sc_h, line)
        mask = nb.ss(t2, 0.45, 0.6)
        sc_h = nb.mul(sc_h, mask)
    # roughness: base + slow variation + brushed modulation + scratches
    rr = nb.madd(nb.sub(nb.sep(tone)[2], 0.5), rough_var * 2.0, rough)
    rr = nb.madd(nb.sub(bru, 0.5), rough_var * 0.8, rr)
    if sc_h is not None:
        rr = nb.madd(sc_h, 0.06 * scratches, rr)
    nb.set(bsdf, 'Roughness', nb.clamp01(rr))
    nb.set(bsdf, 'Base Color', col)
    if aniso > 0:
        tg = nb.node('ShaderNodeTangent', {'direction_type': 'UV_MAP', 'uv_map': 'UVMap'})
        nb.set(bsdf, 'Anisotropic', aniso)
        nb.set(bsdf, 'Tangent', tg.outputs['Tangent'])
    # micro relief (mm-scale heights; bump distance tiny)
    grain = nb.noise(P, scale=9.0, detail=2, rough=0.6)
    h = nb.mul(nb.sub(grain, 0.5), micro)
    if brush > 0:
        h = nb.madd(nb.sub(bru, 0.5), brush, h)
    if sc_h is not None:
        h = nb.madd(sc_h, -0.6 * scratches, h)
    nb.set(bsdf, 'Normal', nb.bump(h, strength=1.0, distance=0.004))
    return mat


def raw_brass(variation=0.0, roughness=0.17, brushed=1.0, scratches=0.35, name=None):
    """Default raw / satin brass.  variation: 0..1 seed-like value; changes tonal drift and
    scratch layout so several pieces in one shot do not look cloned.  brushed: 0..1 strength
    of the brushed (anisotropic) micro-grain along the mesh UV 'U' direction."""
    return _metal(name or 'raw_brass_%g' % variation, BRASS_RAW, roughness, rough_var=0.035,
                  aniso=0.35 * brushed, brush=0.9 * brushed, scratches=scratches,
                  tone_var=0.08, seed=variation, micro=0.025)


def polished_brass(variation=0.0, roughness=0.085, name=None):
    """Polished brass for signet / pendant faces: smoother, but not a mirror."""
    return _metal(name or 'polished_brass_%g' % variation, BRASS_POLISHED, roughness,
                  rough_var=0.018, aniso=0.0, brush=0.0, scratches=0.18, tone_var=0.05,
                  seed=variation + 0.5, micro=0.008)


def chrome(variation=0.0, roughness=0.045, name=None):
    """Chrome-plated finish (finishes scene only): bright, slightly cool, near mirror."""
    return _metal(name or 'chrome_%g' % variation, CHROME, roughness, rough_var=0.012,
                  aniso=0.0, brush=0.0, scratches=0.08, tone_var=0.02, seed=variation + 0.25,
                  spec_tint=(0.98, 0.99, 1.0), micro=0.004)


# ----------------------------------------------------------------------------
# ground materials
# ----------------------------------------------------------------------------

def _weave(nb, P, pitch_warp, pitch_weft, pattern='plain', width=0.9, slub=0.3, slub_len=3.0,
           wander=0.08, seed=0.0, fuzz_freq=18.0):
    """Woven fabric height field (kept lean: the bump node evaluates it three times).
    Warp threads run along Y, weft along X (object mm).  Returns sockets h (0..1 relief),
    mask (1 = warp on top), fuzz (fibre noise), tone (per-thread / slub tone 0..1)."""
    x, y, z = nb.sep(P)
    s = float(seed)
    # one fractal noise gives both the slow wander of the weave and the local crowding of threads
    wn = nb.noise(nb.vec(nb.mul(x, 0.06), nb.mul(y, 0.06), s), scale=1.0, detail=4.0, rough=0.62,
                  lac=3.2, out='Color')
    wx, wy, _ = nb.sep(wn)
    xw = nb.madd(nb.sub(wx, 0.5), wander * 2.4, x)
    yw = nb.madd(nb.sub(wy, 0.5), wander * 2.4, y)
    X = nb.div(xw, pitch_warp)
    Y = nb.div(yw, pitch_weft)
    i = nb.flo(X)
    j = nb.flo(Y)
    fx = nb.sub(nb.sub(X, i), 0.5)
    fy = nb.sub(nb.sub(Y, j), 0.5)
    if pattern == 'plain':
        # analytic plain weave: warp i is over weft j when i + j is even
        ew = nb.madd(nb.m('COSINE', nb.mul(nb.sub(nb.sub(Y, 0.5), i), math.pi)), 0.5, 0.5)
        ef = nb.madd(nb.m('COSINE', nb.mul(nb.sub(nb.sub(X, 1.5), j), math.pi)), 0.5, 0.5)
    else:
        jn = nb.sub(nb.sub(nb.mul(nb.flo(nb.add(Y, 0.5)), 2.0), j), 1.0)
        inn = nb.sub(nb.sub(nb.mul(nb.flo(nb.add(X, 0.5)), 2.0), i), 1.0)

        def over(ii, jj):
            if pattern == 'twill31':
                return nb.mn(nb.fmod(nb.sub(ii, jj), 4.0), 1.0)
            if pattern == 'twill22':
                return nb.lt(nb.fmod(nb.sub(ii, jj), 4.0), 1.5)
            raise ValueError(pattern)

        o = over(i, j)
        o_jn = over(i, jn)
        o_in = over(inn, j)
        ew = nb.madd(nb.mul(nb.sub(o_jn, o), 0.5), nb.ss(nb.mul(nb.ab(fy), 2.0), 0.0, 1.0), o)
        ef = nb.madd(nb.mul(nb.sub(o, o_in), 0.5), nb.ss(nb.mul(nb.ab(fx), 2.0), 0.0, 1.0),
                     nb.sub(1.0, o))
    # slubs: thickness (and tone) vary along each thread
    snw = nb.noise(nb.vec(nb.add(nb.mul(i, 1.37), s), nb.div(y, slub_len), 0.0), scale=1.0, detail=1.5)
    snf = nb.noise(nb.vec(nb.div(x, slub_len), nb.add(nb.mul(j, 1.37), s + 50.0), 0.0), scale=1.0, detail=1.5)
    # short thick slubs where the slub noise peaks
    thw = nb.ss(snw, 0.6, 0.72)
    thf = nb.ss(snf, 0.6, 0.72)
    ww = nb.mn(nb.mul(width, nb.madd(thw, slub * 1.2, nb.madd(nb.sub(snw, 0.5), slub * 2.0, 1.0))), 1.25)
    wf = nb.mn(nb.mul(width, nb.madd(thf, slub * 1.2, nb.madd(nb.sub(snf, 0.5), slub * 2.0, 1.0))), 1.25)
    qw = nb.div(fx, ww)
    qf = nb.div(fy, wf)
    pw = nb.m('MULTIPLY_ADD', nb.mul(qw, qw), -4.0, 1.0, clamp=True)     # parabolic thread profile
    pf = nb.m('MULTIPLY_ADD', nb.mul(qf, qf), -4.0, 1.0, clamp=True)
    hw = nb.mul(pw, nb.madd(ew, 0.72, 0.28))
    hf = nb.mul(pf, nb.madd(ef, 0.72, 0.28))
    h = nb.mx(hw, hf)
    mask = nb.gt(hw, hf)
    fuzz = nb.noise(nb.vec(nb.mul(x, fuzz_freq), nb.mul(y, fuzz_freq), s + 2), scale=1.0, detail=1.5, rough=0.6)
    tone = nb.lerp(snf, snw, mask)
    return dict(h=h, mask=mask, fuzz=fuzz, tone=tone, fx=fx, fy=fy)


def _fabric_mat(name, base_warp, base_weft, pitch_warp, pitch_weft, pattern, width, slub,
                slub_len, wander, thread_height, rough=0.85, sheen=0.4, sheen_tint=(1, 1, 1),
                tone_var=0.35, fuzz_var=0.35, fuzz_bump=0.25, crevice=0.45, rotation_deg=0.0,
                seed=0.0, heather=None, fuzz_freq=18.0, blotch=0.15):
    mat, nt, bsdf, nb = _new_mat(name)
    P = nb.mapping(_coords(nb, 'Object'), rot_deg=(0, 0, rotation_deg))
    wv = _weave(nb, P, pitch_warp, pitch_weft, pattern, width, slub, slub_len, wander, seed, fuzz_freq)
    base = nb.mixc(wv['mask'], base_weft, base_warp)
    # per-thread tone and fibre variation
    tone = nb.madd(nb.sub(wv['tone'], 0.5), tone_var, 1.0)
    fz = nb.madd(nb.sub(wv['fuzz'], 0.5), fuzz_var * 2.0, 1.0)
    cre = nb.madd(wv['h'], crevice, 1.0 - crevice)
    # large-scale blotchiness (dye / handling)
    bl = nb.noise(nb.vm('ADD', P, (seed * 13.0, 0, 0)), scale=0.03, detail=3, rough=0.6)
    blf = nb.madd(nb.sub(bl, 0.5), blotch * 2.0, 1.0)
    f = nb.mul(nb.mul(nb.mul(tone, fz), cre), blf)
    col = nb.mulc(base, f)
    if heather is not None:
        # heathered yarn: speckle of lighter fibres
        hn = nb.noise(nb.vm('MULTIPLY', P, (24.0, 24.0, 24.0)), scale=1.0, detail=2)
        hm = nb.mul(nb.ss(hn, 0.62, 0.72), heather[1])
        col = nb.mixc(hm, col, heather[0])
    nb.set(bsdf, 'Base Color', col)
    nb.set(bsdf, 'Roughness', rough)
    # fabrics: no specular lobe (fibres scatter; sheen covers the grazing glow).  This also keeps
    # the glossy-only cards / studio env out of the ground, which would slow adaptive sampling.
    nb.set(bsdf, 'Specular IOR Level', 0.0)
    nb.set(bsdf, 'Sheen Weight', sheen)
    nb.set(bsdf, 'Sheen Roughness', 0.45)
    nb.set(bsdf, 'Sheen Tint', sheen_tint)
    height = nb.madd(nb.sub(wv['fuzz'], 0.5), fuzz_bump, wv['h'])
    nb.set(bsdf, 'Normal', nb.bump(height, strength=1.0, distance=thread_height))
    return mat


def charcoal_linen(rotation_deg=0.0, seed=0.0, tone=1.0):
    """Charcoal linen, plain weave ~0.45 mm threads with slubs and fibre fuzz."""
    c = 0.030 * tone
    return _fabric_mat('charcoal_linen', (c, c * 0.97, c * 0.92), (c * 0.93, c * 0.91, c * 0.87),
                       0.52, 0.58, 'plain', 0.84, 0.45, 1.6, 0.22, 0.13, rough=0.9, sheen=0.15,
                       tone_var=0.9, fuzz_var=0.25, fuzz_bump=0.18, crevice=0.42,
                       rotation_deg=rotation_deg, seed=seed, fuzz_freq=14.0, blotch=0.18)


def raw_denim(rotation_deg=0.0, seed=0.0, tone=1.0):
    """Very dark indigo raw denim, 3/1 right-hand twill."""
    warp = tuple(v * tone for v in (0.0075, 0.0105, 0.026))
    weft = tuple(v * tone for v in (0.030, 0.031, 0.034))
    return _fabric_mat('raw_denim', warp, weft, 0.30, 0.34, 'twill31', 0.95, 0.30, 1.6, 0.06, 0.085,
                       rough=0.78, sheen=0.25, sheen_tint=(0.8, 0.85, 1.0), tone_var=0.55,
                       fuzz_var=0.30, fuzz_bump=0.18, crevice=0.5, rotation_deg=rotation_deg,
                       seed=seed, fuzz_freq=20.0, blotch=0.12)


def charcoal_wool(rotation_deg=0.0, seed=0.0, tone=1.0):
    """Soft charcoal wool flannel: 2/2 twill under a felted, fuzzy surface, heathered."""
    c = 0.020 * tone
    return _fabric_mat('charcoal_wool', (c, c * 0.98, c * 0.95), (c * 0.95, c * 0.94, c * 0.92),
                       0.62, 0.62, 'twill22', 1.0, 0.20, 4.0, 0.12, 0.06, rough=0.95, sheen=0.45,
                       tone_var=0.18, fuzz_var=0.6, fuzz_bump=1.1, crevice=0.25,
                       rotation_deg=rotation_deg, seed=seed,
                       heather=((c * 2.4, c * 2.35, c * 2.25), 0.5), fuzz_freq=7.0)


def green_felt(seed=0.0, tone=1.0):
    """Royal green (#173F31) wool felt, used sparingly as the one accent prop: matted fibres,
    soft mottling, no weave."""
    mat, nt, bsdf, nb = _new_mat('green_felt')
    P = _coords(nb, 'Object')
    base = tuple(v * tone * 0.9 for v in ROYAL_GREEN)
    s = float(seed) * 7.0
    mott = nb.noise(nb.vm('ADD', P, (s, 0, 0)), scale=0.45, detail=4, rough=0.6)
    clump = nb.noise(nb.vm('ADD', P, (0, s, 3)), scale=3.0, detail=3, rough=0.6, dist=0.6)
    fib = nb.noise(nb.mapping(P, loc=(s, 2, 0), rot_deg=(0, 0, 37), scale=(1.0, 6.0, 1.0)), scale=9.0, detail=2)
    fib2 = nb.noise(nb.mapping(P, loc=(3, s, 0), rot_deg=(0, 0, -52), scale=(1.0, 6.0, 1.0)), scale=9.0, detail=2)
    fibl = nb.mx(nb.ss(fib, 0.6, 0.72), nb.ss(fib2, 0.6, 0.72))
    f = nb.madd(nb.sub(mott, 0.5), 0.55, 1.0)
    f = nb.mul(f, nb.madd(nb.sub(clump, 0.5), 0.45, 1.0))
    f = nb.madd(fibl, 0.25, f)
    nb.set(bsdf, 'Base Color', nb.mulc(base, f))
    nb.set(bsdf, 'Roughness', 0.95)
    nb.set(bsdf, 'Specular IOR Level', 0.0)
    nb.set(bsdf, 'Sheen Weight', 0.35)
    nb.set(bsdf, 'Sheen Roughness', 0.5)
    nb.set(bsdf, 'Sheen Tint', (0.75, 1.0, 0.85))
    h = nb.madd(fibl, 0.25, nb.madd(clump, 0.6, nb.mul(mott, 0.4)))
    nb.set(bsdf, 'Normal', nb.bump(h, strength=1.0, distance=0.06))
    return mat


def dark_slate(seed=0.0, tone=1.0):
    """Dark riven slate: blue-grey black, mottled, fine mineral grain with sparse glints,
    soft cleft relief, matte with a faint sheen."""
    mat, nt, bsdf, nb = _new_mat('dark_slate')
    P = nb.mapping(_coords(nb, 'Object'), loc=(seed * 9.0, seed * 4.0, 0))
    base = tuple(v * tone for v in (0.024, 0.026, 0.030))
    # relief: broad cleft undulation, mid riven steps, fine grain
    Pc = nb.mapping(P, rot_deg=(0, 0, 18), scale=(0.35, 1.0, 1.0))
    cleft = nb.noise(Pc, scale=0.08, detail=6, rough=0.62, dist=0.8)
    riven = nb.noise(nb.mapping(P, rot_deg=(0, 0, 18), scale=(0.5, 1.0, 1.0)), scale=0.6, detail=4, rough=0.55)
    grain = nb.noise(P, scale=7.0, detail=3, rough=0.6)
    fine = nb.noise(P, scale=45.0, detail=1, rough=0.5)
    mott = nb.noise(nb.vm('ADD', P, (3.0, 7.0, 0)), scale=0.05, detail=4, rough=0.6)
    glint = nb.ss(nb.white(nb.vm('FLOOR', nb.vm('MULTIPLY', P, (14.0, 14.0, 14.0)))), 0.985, 1.0)
    f = nb.madd(nb.sub(mott, 0.5), 1.1, 1.0)
    f = nb.mul(f, nb.madd(nb.sub(grain, 0.5), 0.7, 1.0))
    f = nb.mul(f, nb.madd(nb.sub(riven, 0.5), 0.5, 1.0))
    f = nb.madd(glint, 0.9, f)
    nb.set(bsdf, 'Base Color', nb.mulc(base, f))
    rr = nb.madd(nb.sub(mott, 0.5), 0.2, 0.62)
    rr = nb.madd(nb.sub(fine, 0.5), 0.12, rr)
    rr = nb.madd(glint, -0.3, rr)
    nb.set(bsdf, 'Roughness', nb.clamp01(rr))
    nb.set(bsdf, 'Specular IOR Level', 0.42)
    h = nb.madd(riven, 0.5, nb.mul(cleft, 3.0))
    h = nb.madd(grain, 0.08, h)
    h = nb.madd(fine, 0.02, h)
    nb.set(bsdf, 'Normal', nb.bump(h, strength=1.0, distance=0.16))
    return mat


def oiled_walnut(rotation_deg=0.0, seed=0.0, tone=1.0):
    """Oiled black-walnut board: dark chocolate brown, grain along X, open pores, satin."""
    mat, nt, bsdf, nb = _new_mat('oiled_walnut')
    P = nb.mapping(_coords(nb, 'Object'), loc=(seed * 37.0, seed * 11.0, 0), rot_deg=(0, 0, rotation_deg))
    dark = tuple(v * tone for v in (0.0105, 0.0060, 0.0038))
    mid = tuple(v * tone for v in (0.024, 0.0142, 0.0085))
    light = tuple(v * tone for v in (0.040, 0.025, 0.0150))
    Pg = nb.mapping(P, scale=(0.06, 1.0, 1.0))
    grain = nb.wave(Pg, scale=0.35, dist=11.0, detail=5, dscale=0.6, droughness=0.65, direction='Y')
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


def matte_black_card(seed=0.0, tone=1.0):
    """Matte black card stock: near black, paper fibre micro-texture, no sheen."""
    mat, nt, bsdf, nb = _new_mat('matte_black_card')
    P = _coords(nb, 'Object')
    base = tuple(v * tone for v in (0.0175, 0.0172, 0.0165))
    fib = nb.noise(nb.mapping(P, loc=(seed * 5, 0, 0), scale=(1.0, 3.0, 1.0)), scale=12.0, detail=5, rough=0.65)
    blot = nb.noise(P, scale=0.05, detail=3)
    fleck = nb.ss(nb.white(nb.vm('MULTIPLY', nb.vm('FLOOR', nb.vm('MULTIPLY', P, (25, 25, 25))), (1, 1, 1))), 0.995, 1.0)
    f = nb.mul(nb.madd(nb.sub(fib, 0.5), 0.3, 1.0), nb.madd(nb.sub(blot, 0.5), 0.15, 1.0))
    f = nb.madd(fleck, 0.8, f)
    nb.set(bsdf, 'Base Color', nb.mulc(base, f))
    nb.set(bsdf, 'Roughness', nb.clamp01(nb.madd(nb.sub(fib, 0.5), 0.1, 0.78)))
    nb.set(bsdf, 'Specular IOR Level', 0.4)
    nb.set(bsdf, 'Normal', nb.bump(fib, strength=1.0, distance=0.012))
    return mat


GROUNDS = ('charcoal_linen', 'dark_slate', 'oiled_walnut', 'raw_denim', 'charcoal_wool',
           'green_felt', 'matte_black_card')


# ----------------------------------------------------------------------------
# object helpers
# ----------------------------------------------------------------------------

def _link(ob):
    bpy.context.scene.collection.objects.link(ob)
    return ob


def _mesh_from_arrays(name, V, F, N=None, UV=None, mat_idx=None, materials=()):
    """Build a smooth-shaded mesh object from numpy arrays (quads or tris)."""
    V = np.ascontiguousarray(V, dtype=np.float32)
    F = np.ascontiguousarray(F, dtype=np.int32)
    nv, nf, k = len(V), len(F), F.shape[1]
    me = bpy.data.meshes.new(name)
    me.vertices.add(nv)
    me.vertices.foreach_set('co', V.ravel())
    me.loops.add(nf * k)
    me.loops.foreach_set('vertex_index', F.ravel())
    me.polygons.add(nf)
    me.polygons.foreach_set('loop_start', (np.arange(nf, dtype=np.int32) * k))
    me.update(calc_edges=True)
    if UV is not None:
        uvl = me.uv_layers.new(name='UVMap')
        uvl.data.foreach_set('uv', np.ascontiguousarray(UV[F.ravel()], dtype=np.float32).ravel())
    if mat_idx is not None:
        me.polygons.foreach_set('material_index', np.ascontiguousarray(mat_idx, dtype=np.int32))
    me.shade_smooth()
    if N is not None:
        me.normals_split_custom_set_from_vertices(np.ascontiguousarray(N, dtype=np.float32))
    for m in materials:
        me.materials.append(m)
    ob = bpy.data.objects.new(name, me)
    return _link(ob)


def world_vertices(obj):
    me = obj.data
    co = np.empty(len(me.vertices) * 3, np.float64)
    me.vertices.foreach_get('co', co)
    co = co.reshape(-1, 3)
    M = np.array(obj.matrix_world)
    return co @ M[:3, :3].T + M[:3, 3]


def rest_on_ground(obj, z=0.0, sink=0.0):
    """Translate obj vertically so its lowest point sits at z (minus `sink` mm into soft fabric)."""
    bpy.context.view_layer.update()
    W = world_vertices(obj)
    obj.location.z += (z - sink) - W[:, 2].min()
    bpy.context.view_layer.update()
    return obj


def settle(obj, z=0.0, sink=0.0, max_points=20000):
    """Rotate obj (about its centroid) onto the nearest stable resting face of its convex hull
    relative to its current orientation, then rest it on the plane z.  Returns the tilt in degrees."""
    bpy.context.view_layer.update()
    W = world_vertices(obj)
    com = W.mean(0)
    sub = W[::max(1, len(W) // max_points)]
    bm = bmesh.new()
    for p in sub:
        bm.verts.new(p)
    res = bmesh.ops.convex_hull(bm, input=list(bm.verts))
    faces = [g for g in res['geom'] if isinstance(g, bmesh.types.BMFace)]
    best, best_dot = None, -2
    for f in faces:
        pts = [np.array(v.co) for v in f.verts]
        n = np.cross(pts[1] - pts[0], pts[2] - pts[0])
        ln = np.linalg.norm(n)
        if ln < 1e-12:
            continue
        n /= ln
        if np.dot(pts[0] - com, n) < 0:
            n = -n
        # stability: projection of com onto face plane lies inside the triangle(s)
        q = com - np.dot(com - pts[0], n) * n
        inside = True
        for a in range(len(pts)):
            e = pts[(a + 1) % len(pts)] - pts[a]
            if np.dot(np.cross(e, q - pts[a]), n) < -1e-9:
                inside = False
                break
        if not inside:
            continue
        d = -n[2]
        if d > best_dot:
            best_dot, best = d, n
    bm.free()
    tilt = 0.0
    if best is not None:
        q = Vector(best).rotation_difference(Vector((0, 0, -1)))
        tilt = math.degrees(q.angle)
        T = Matrix.Translation(Vector(com))
        obj.matrix_world = T @ q.to_matrix().to_4x4() @ T.inverted() @ obj.matrix_world
    rest_on_ground(obj, z, sink)
    return tilt


def set_pose(obj, location=(0, 0, 0), rotation_deg=(0, 0, 0)):
    obj.location = location
    obj.rotation_euler = tuple(math.radians(a) for a in rotation_deg)
    bpy.context.view_layer.update()
    return obj


def empty(name='pb_target', location=(0, 0, 0)):
    ob = bpy.data.objects.new(name, None)
    ob.location = location
    return _link(ob)


# ----------------------------------------------------------------------------
# ground plane
# ----------------------------------------------------------------------------

def ground(material, size=(400.0, 400.0), z=0.0, location=(0.0, 0.0), wrinkle=0.0,
           flat_radius=45.0, seed=0, name='pb_ground'):
    """Ground plane (mm) with `material`.  wrinkle > 0 adds soft fabric undulation (mm amplitude)
    outside `flat_radius` of `location`, so pieces can sit flat in the middle."""
    sx, sy = size
    if wrinkle > 0:
        n = 240
        xs = np.linspace(-sx / 2, sx / 2, n)
        ys = np.linspace(-sy / 2, sy / 2, n)
        X, Y = np.meshgrid(xs, ys, indexing='ij')
        rng = np.random.default_rng(seed)
        H = np.zeros_like(X)
        for k in range(7):
            ang = rng.uniform(0, np.pi)
            lam = rng.uniform(35, 110)
            ph = rng.uniform(0, 2 * np.pi)
            H += np.sin((np.cos(ang) * X + np.sin(ang) * Y) * 2 * np.pi / lam + ph) / 7 ** 0.5
        r = np.hypot(X, Y)
        t = np.clip((r - flat_radius) / 40.0, 0, 1)
        H *= wrinkle * t * t * (3 - 2 * t)
        V = np.stack([X.ravel(), Y.ravel(), H.ravel()], 1)
        idx = np.arange(n * n).reshape(n, n)
        F = np.stack([idx[:-1, :-1].ravel(), idx[1:, :-1].ravel(), idx[1:, 1:].ravel(), idx[:-1, 1:].ravel()], 1)
        UV = V[:, :2].copy()
        ob = _mesh_from_arrays(name, V, F, None, UV, materials=[material])
    else:
        V = np.array([[-sx / 2, -sy / 2, 0], [sx / 2, -sy / 2, 0], [sx / 2, sy / 2, 0], [-sx / 2, sy / 2, 0]], float)
        F = np.array([[0, 1, 2, 3]])
        ob = _mesh_from_arrays(name, V, F, None, V[:, :2].copy(), materials=[material])
    ob.location = (location[0], location[1], z)
    return ob


# ----------------------------------------------------------------------------
# lights
# ----------------------------------------------------------------------------

def _sph(az_deg, el_deg, dist):
    a, e = math.radians(az_deg), math.radians(el_deg)
    return Vector((math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e))) * dist


def _aim(ob, target):
    d = Vector(target) - ob.location
    ob.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()


def area_light(name, target, azimuth_deg, elevation_deg, distance, size, intensity, temperature,
               spread_deg=180.0, shape='RECTANGLE', glossy_visible=True):
    """Generic area light aimed at target.  intensity 1.0 = a white diffuse card facing the light
    at `target` reads scene-linear 1.0 (energy = intensity * pi^2 * distance^2 W)."""
    ld = bpy.data.lights.new(name, 'AREA')
    ld.shape = shape
    ld.size = size[0]
    ld.size_y = size[1]
    ld.use_temperature = True
    ld.temperature = temperature
    ld.color = (1, 1, 1)
    ld.energy = intensity * math.pi ** 2 * distance ** 2
    ld.spread = math.radians(spread_deg)
    ob = bpy.data.objects.new(name, ld)
    ob.location = Vector(target) + _sph(azimuth_deg, elevation_deg, distance)
    _aim(ob, target)
    ob.visible_glossy = glossy_visible
    return _link(ob)


def key_light(target=(0, 0, 0), azimuth_deg=-62.0, elevation_deg=38.0, distance=260.0,
              size=(220.0, 300.0), intensity=1.0, temperature=4800.0, spread_deg=100.0,
              raking=False, fill=0.04, fill_temperature=6000.0, cards=True, card_strength=1.0,
              env=1.8, camera_azimuth_deg=0.0, back_elevation_deg=20.0):
    """The standard set: one large warm softbox from the side (default camera-left, slightly in
    front) whose falloff darkens the far side of the frame, an optional faint cool-neutral fill
    from the opposite side, dim gradient reflector cards (camera-invisible) placed where metal
    faces and rims reflect, and a faint glossy-only studio gradient (env) so metal never mirrors
    pure black.  raking=True: low (9 deg), narrower, harder key for macro texture.
    Returns dict(key=, fill=, cards=[...])."""
    if raking:
        elevation_deg = 9.0 if elevation_deg == 38.0 else elevation_deg
        size = (70.0, 300.0) if size == (220.0, 300.0) else size
        spread_deg = 60.0 if spread_deg == 100.0 else spread_deg
    k = area_light('pb_key', target, azimuth_deg, elevation_deg, distance, size, intensity,
                   temperature, spread_deg)
    out = dict(key=k, fill=None, cards=[])
    if fill and fill > 0:
        out['fill'] = area_light('pb_fill', target, azimuth_deg + 175.0, 22.0, distance * 1.5,
                                 (500.0, 500.0), fill, fill_temperature, 180.0, glossy_visible=False)
    if cards:
        out['cards'] = reflector_cards(target, azimuth_deg, strength=2.0 * card_strength,
                                       camera_azimuth_deg=camera_azimuth_deg,
                                       back_elevation_deg=back_elevation_deg)
    if env:
        studio_env(env, camera_azimuth_deg=camera_azimuth_deg, key_azimuth_deg=azimuth_deg)
    return out


def studio_env(strength=1.0, temperature=5000.0, camera_azimuth_deg=0.0, key_azimuth_deg=-62.0):
    """Glossy-only 'light tent' in the world shader (camera and diffuse rays still see the
    near-black world): a broad overhead softbox, tall soft strips left and right, a low back
    strip, and a darker camera side for contrast.  It lights nothing; it only gives metal a
    studio to reflect.  Built from cheap dot-product lobes (it runs for every escaped glossy
    ray).  Azimuths relative to camera_azimuth_deg."""
    w = bpy.context.scene.world
    nt = w.node_tree
    nb = NB(nt)
    bg = nt.nodes.get('Background')
    out = nt.nodes.get('World Output')
    lp = nb.node('ShaderNodeLightPath')
    tc = nb.node('ShaderNodeTexCoord')
    d = nb.vm('NORMALIZE', tc.outputs['Generated'])
    dz = nb.sep(d)[2]
    keyrel = key_azimuth_deg - camera_azimuth_deg
    side = -1.0 if keyrel < 0 else 1.0

    def hdir(az_rel_deg, el_deg):
        return tuple(_sph(camera_azimuth_deg + az_rel_deg, el_deg, 1.0))

    def lobe(az_rel_deg, el_deg, half_w_deg, half_h_deg):
        # elliptical soft lobe: squash d along Z (or XY) before the dot product
        c = Vector(hdir(az_rel_deg, el_deg))
        sx = 1.0
        sz = max(half_w_deg / max(half_h_deg, 1e-3), 0.05)
        dd = nb.vm('NORMALIZE', nb.vm('MULTIPLY', d, (sx, sx, sz)))
        cc = Vector((c.x * sx, c.y * sx, c.z * sz)).normalized()
        cosv = nb.vm('DOT_PRODUCT', dd, tuple(cc))
        return nb.ss(cosv, math.cos(math.radians(half_w_deg * 1.6)), math.cos(math.radians(half_w_deg * 0.5)))

    overhead = nb.ss(dz, 0.42, 0.85)
    L = nb.madd(overhead, 0.75, 0.04)
    L = nb.madd(lobe(side * 95.0, 22.0, 16.0, 30.0), 0.55, L)
    L = nb.madd(lobe(-side * 100.0, 22.0, 16.0, 30.0), 0.9, L)
    L = nb.madd(lobe(180.0, 14.0, 40.0, 10.0), 0.7, L)
    front = lobe(0.0, 15.0, 45.0, 25.0)                # darker toward the camera side
    L = nb.mul(L, nb.madd(front, -0.75, 1.0))
    g = nb.mul(L, strength)
    bb = nb.node('ShaderNodeBlackbody')
    nb.set(bb, 'Temperature', temperature)
    bg2 = nb.node('ShaderNodeBackground')
    nb.set(bg2, 'Color', bb.outputs[0])
    nb.set(bg2, 'Strength', g)
    ms = nb.node('ShaderNodeMixShader')
    nb.set(ms, 0, lp.outputs['Is Glossy Ray'])
    nb.L.new(bg.outputs[0], ms.inputs[1])
    nb.L.new(bg2.outputs[0], ms.inputs[2])
    nb.L.new(ms.outputs[0], out.inputs['Surface'])
    return w


def _card_material(name, strength, temperature, axis='V', power=1.6, floor=0.0):
    mat, nt, bsdf, nb = _new_mat(name)
    out = nt.nodes.get('Material Output')
    nt.nodes.remove(bsdf)
    em = nb.node('ShaderNodeEmission')
    bb = nb.node('ShaderNodeBlackbody')
    nb.set(bb, 'Temperature', temperature)
    nb.set(em, 'Color', bb.outputs[0])
    u, v, _ = nb.sep(_uv(nb))
    g = v if axis == 'V' else u
    if power is None:
        # soft strip: peak in the middle, feathered to zero at both edges
        grad = nb.pw(nb.m('SINE', nb.mul(nb.clamp01(g), math.pi)), 2.0)
    else:
        # soft gradient: 0 at one edge, 1 at the other
        grad = nb.madd(nb.pw(nb.clamp01(g), power), 1.0 - floor, floor)
    side = nb.ss(nb.mn(u, nb.sub(1.0, u)) if axis == 'V' else nb.mn(v, nb.sub(1.0, v)), 0.0, 0.25)
    nb.set(em, 'Strength', nb.mul(nb.mul(grad, side), strength))
    nb.L.new(em.outputs[0], out.inputs['Surface'])
    try:
        mat.cycles.emission_sampling = 'NONE'
    except Exception:
        pass
    return mat


def reflector_card(name, target, azimuth_deg, elevation_deg, distance, size, strength,
                   temperature=5200.0, axis='V', power=1.6):
    """A dim emissive gradient card, visible ONLY in glossy reflections (not to camera, not as
    diffuse light, casts no shadow).  Gradient runs along the card's V (or U) direction."""
    sx, sy = size
    V = np.array([[-sx / 2, -sy / 2, 0], [sx / 2, -sy / 2, 0], [sx / 2, sy / 2, 0], [-sx / 2, sy / 2, 0]], float)
    UV = np.array([[0, 0], [1, 0], [1, 1], [0, 1]], float)
    mat = _card_material(name + '_mat', strength, temperature, axis, power)
    ob = _mesh_from_arrays(name, V, np.array([[0, 1, 2, 3]]), None, UV, materials=[mat])
    ob.location = Vector(target) + _sph(azimuth_deg, elevation_deg, distance)
    _aim(ob, target)
    ob.visible_camera = False
    ob.visible_diffuse = False
    ob.visible_shadow = False
    ob.visible_transmission = False
    ob.visible_volume_scatter = False
    ob.visible_glossy = True
    return ob


def reflector_cards(target=(0, 0, 0), key_azimuth_deg=-62.0, strength=1.0, distance=300.0,
                    temperature=4700.0, camera_azimuth_deg=0.0, back_elevation_deg=20.0):
    """Three large dim soft-strip cards (glossy-only, invisible to camera and diffuse light):
    back  - wide strip behind the subject, centred 20 deg up: flat faces seen from the front at
            10-35 deg pick up a soft gradient, rims get a horizon line;
    top   - broad overhead strip tilted toward the back: long highlight along upward curves;
    side  - tall strip on the side opposite the key: a rim highlight on far edges;
    front - dim wide strip just beside the camera (like a fill card by the lens) so surfaces
            facing the camera do not mirror a black void.
    Azimuths are relative to camera_azimuth_deg (give the camera's azimuth if it is not 0).
    back_elevation_deg moves the back strip: put it a little BELOW the camera elevation to get
    a bright-to-dark gradient edge across flat polished faces."""
    side = 1.0 if key_azimuth_deg - camera_azimuth_deg < 0 else -1.0
    ca = camera_azimuth_deg
    cards = []
    cards.append(reflector_card('pb_card_back', target, ca + 180.0 - side * 12.0, back_elevation_deg,
                                distance, (distance * 1.8, distance * 0.5), 1.15 * strength,
                                temperature, axis='V', power=None))
    cards.append(reflector_card('pb_card_front', target, ca - side * 25.0, 30, distance * 1.3,
                                (distance * 1.6, distance * 0.8), 0.45 * strength, temperature + 300,
                                axis='U', power=None))
    cards.append(reflector_card('pb_card_top', target, ca + 165.0, 62, distance * 0.9,
                                (distance * 1.2, distance * 0.7), 0.9 * strength, temperature,
                                axis='V', power=None))
    cards.append(reflector_card('pb_card_side', target, ca + side * 100.0, 24, distance,
                                (distance * 0.35, distance * 0.9), 0.85 * strength, temperature + 300,
                                axis='U', power=None))
    return cards


# ----------------------------------------------------------------------------
# camera
# ----------------------------------------------------------------------------

def camera(look_at=(0, 0, 0), distance=150.0, elevation_deg=30.0, azimuth_deg=0.0,
           focal_mm=100.0, fstop=11.0, focus_object=None, focus_distance=None, sensor_mm=36.0,
           roll_deg=0.0, shift=(0.0, 0.0), name='pb_camera'):
    """Physical camera orbiting look_at.  azimuth 0 = camera on the -Y side looking +Y,
    +90 = camera on +X.  Real thin-lens depth of field when fstop is set (None = no DOF).
    Focus on focus_object (its origin) or focus_distance (mm) or, by default, look_at."""
    cd = bpy.data.cameras.new(name)
    cd.lens = focal_mm
    cd.sensor_fit = 'AUTO'
    cd.sensor_width = sensor_mm
    cd.clip_start = 1.0
    cd.clip_end = 100000.0
    cd.shift_x, cd.shift_y = shift
    ob = bpy.data.objects.new(name, cd)
    _link(ob)
    ob.location = Vector(look_at) + _sph(azimuth_deg, elevation_deg, distance)
    d = Vector(look_at) - ob.location
    q = d.to_track_quat('-Z', 'Y')
    if roll_deg:
        q = q @ Quaternion((0, 0, 1), math.radians(roll_deg))
    ob.rotation_euler = q.to_euler()
    if fstop:
        cd.dof.use_dof = True
        # Cycles derives the aperture from the lens in metres; scale the f-number so the
        # aperture is physically right in this millimetre scene (thin-lens DOF).
        cd.dof.aperture_fstop = fstop * bpy.context.scene.unit_settings.scale_length
        cd.dof.aperture_blades = 7
        cd.dof.aperture_rotation = math.radians(12)
        if focus_object is not None:
            cd.dof.focus_object = focus_object
        else:
            cd.dof.focus_distance = focus_distance if focus_distance else distance
    bpy.context.scene.camera = ob
    return ob


def frame_distance(object_size_mm, frame_fraction=0.6, focal_mm=100.0, sensor_mm=36.0, aspect=0.8):
    """Distance (mm) so an object of `object_size_mm` spans `frame_fraction` of the frame WIDTH
    (for a portrait frame of width/height = aspect, AUTO sensor fit on the long edge)."""
    frame_w = object_size_mm / frame_fraction
    sensor_w = sensor_mm * (aspect if aspect < 1 else 1.0)
    return frame_w * focal_mm / sensor_w


# ----------------------------------------------------------------------------
# SDF meshing (narrow-band surface nets + projection)
# ----------------------------------------------------------------------------

def _smin(a, b, k):
    if k <= 0:
        return np.minimum(a, b)
    h = np.clip(0.5 + 0.5 * (b - a) / k, 0.0, 1.0)
    return b + (a - b) * h - k * h * (1.0 - h)


def _smax(a, b, k):
    return -_smin(-a, -b, k)


def _sd_round_rect(px, py, hx, hy, r):
    qx = np.abs(px) - hx + r
    qy = np.abs(py) - hy + r
    return np.hypot(np.maximum(qx, 0), np.maximum(qy, 0)) + np.minimum(np.maximum(qx, qy), 0) - r


def _sd_ellipse(x, y, a, b):
    """Good approximation of 2D signed distance to an ellipse (iq)."""
    k0 = np.hypot(x / a, y / b)
    k1 = np.hypot(x / (a * a), y / (b * b)) + 1e-12
    return k0 * (k0 - 1.0) / k1


def _sd_uneven_capsule(px, py, ax, ay, ra, bx, by, rb):
    """2D signed distance to the tangent hull of circle A (radius ra) and circle B (radius rb)."""
    dx, dy = bx - ax, by - ay
    L = math.hypot(dx, dy)
    ux, uy = dx / L, dy / L
    qx, qy = px - ax, py - ay
    t = qx * ux + qy * uy                 # along A->B
    s = np.abs(-qx * uy + qy * ux)        # across
    b = (ra - rb) / L
    a = math.sqrt(max(1.0 - b * b, 0.0))
    k = -b * s + a * t
    d1 = np.hypot(s, t) - ra
    d2 = np.hypot(s, t - L) - rb
    d3 = s * a + t * b - ra
    return np.where(k < 0.0, d1, np.where(k > a * L, d2, d3))


def _surface_nets(F, bmin, h):
    nx, ny, nz = F.shape
    ins = F < 0
    dims = (nx, ny, nz)
    cdims = (nx - 1, ny - 1, nz - 1)
    cyc = {0: (1, 2), 1: (2, 0), 2: (0, 1)}
    all_cells, all_pos, quads, flips = [], [], [], []
    for ax in range(3):
        sl0 = [slice(None)] * 3
        sl1 = [slice(None)] * 3
        sl0[ax] = slice(0, -1)
        sl1[ax] = slice(1, None)
        e = ins[tuple(sl0)] != ins[tuple(sl1)]
        I = np.nonzero(e)
        base = np.stack(I, 1).astype(np.int64)
        a1, a2 = cyc[ax]
        ok = (base[:, a1] >= 1) & (base[:, a2] >= 1) & (base[:, a1] <= dims[a1] - 2) & (base[:, a2] <= dims[a2] - 2)
        base = base[ok]
        off = np.zeros(3, np.int64)
        off[ax] = 1
        b1 = base + off
        f0 = F[base[:, 0], base[:, 1], base[:, 2]].astype(np.float64)
        f1 = F[b1[:, 0], b1[:, 1], b1[:, 2]].astype(np.float64)
        t = f0 / (f0 - f1)
        p = base.astype(np.float64)
        p[:, ax] += t
        q = []
        for da, db in ((-1, -1), (0, -1), (0, 0), (-1, 0)):
            c = base.copy()
            c[:, a1] += da
            c[:, a2] += db
            cid = (c[:, 0] * cdims[1] + c[:, 1]) * cdims[2] + c[:, 2]
            q.append(cid)
            all_cells.append(cid)
            all_pos.append(p)
        q = np.stack(q, 1)
        flip = f0 >= 0
        q[flip] = q[flip][:, ::-1]
        quads.append(q)
    cells = np.concatenate(all_cells)
    pos = np.concatenate(all_pos)
    uniq, inv = np.unique(cells, return_inverse=True)
    cnt = np.bincount(inv).astype(np.float64)
    V = np.stack([np.bincount(inv, weights=pos[:, d]) / cnt for d in range(3)], 1)
    V = np.asarray(bmin) + V * h
    Q = np.concatenate(quads)
    Fq = np.searchsorted(uniq, Q)
    return V, Fq


def _eval_grid(sdf, bmin, h, shape, B=8):
    nx, ny, nz = shape
    bn = [int(math.ceil(n / B)) for n in shape]
    cx = bmin[0] + (np.arange(bn[0]) * B + (B - 1) / 2.0) * h
    cy = bmin[1] + (np.arange(bn[1]) * B + (B - 1) / 2.0) * h
    cz = bmin[2] + (np.arange(bn[2]) * B + (B - 1) / 2.0) * h
    X, Y, Z = np.meshgrid(cx, cy, cz, indexing='ij')
    dc = sdf(X.ravel(), Y.ravel(), Z.ravel()).reshape(X.shape)
    rad = (B - 1) * h * math.sqrt(3) / 2.0
    active = np.abs(dc) < rad * 1.6 + 2.0 * h
    F = np.repeat(np.repeat(np.repeat(dc.astype(np.float32), B, 0), B, 1), B, 2)[:nx, :ny, :nz].copy()
    act = np.argwhere(active)
    o = np.stack(np.meshgrid(np.arange(B), np.arange(B), np.arange(B), indexing='ij'), -1).reshape(-1, 3)
    chunk = max(1, 1500000 // (B ** 3))
    for c0 in range(0, len(act), chunk):
        idx = (act[c0:c0 + chunk][:, None, :] * B + o[None]).reshape(-1, 3)
        valid = (idx[:, 0] < nx) & (idx[:, 1] < ny) & (idx[:, 2] < nz)
        idx = idx[valid]
        P = np.asarray(bmin) + idx * h
        F[idx[:, 0], idx[:, 1], idx[:, 2]] = sdf(P[:, 0], P[:, 1], P[:, 2])
    return F, int(active.sum())


def _grad(sdf, V, eps):
    g = np.empty_like(V)
    for d in range(3):
        e = np.zeros(3)
        e[d] = eps
        P1 = V + e
        P0 = V - e
        g[:, d] = (sdf(P1[:, 0], P1[:, 1], P1[:, 2]) - sdf(P0[:, 0], P0[:, 1], P0[:, 2])) / (2 * eps)
    return g


def sdf_mesh_arrays(sdf, bmin, bmax, h, project_iters=3):
    """Mesh the zero set of sdf(x, y, z) -> distance (mm) inside the box [bmin, bmax] with cell
    size h.  Returns (V, F, N): vertices, quad indices, unit normals (from the SDF gradient)."""
    t0 = time.time()
    bmin = np.asarray(bmin, float) - 2 * h
    bmax = np.asarray(bmax, float) + 2 * h
    shape = tuple(int(math.ceil((bmax[d] - bmin[d]) / h)) + 1 for d in range(3))
    F, nact = _eval_grid(sdf, bmin, h, shape)
    V, Fq = _surface_nets(F, bmin, h)
    del F
    for _ in range(project_iters):
        d = sdf(V[:, 0], V[:, 1], V[:, 2])
        g = _grad(sdf, V, h * 0.2)
        g2 = np.maximum((g * g).sum(1), 1e-9)
        step = (d / g2)[:, None] * g
        sl = np.linalg.norm(step, axis=1)
        step *= (np.minimum(sl, h) / np.maximum(sl, 1e-12))[:, None]
        V = V - step
    g = _grad(sdf, V, h * 0.15)
    N = g / np.maximum(np.linalg.norm(g, axis=1), 1e-12)[:, None]
    _log('sdf mesh: grid %s, %d verts, %d quads, %.1f s' % (shape, len(V), len(Fq), time.time() - t0))
    return V, Fq, N


def _src_hash():
    try:
        with open(os.path.abspath(__file__), 'rb') as fh:
            return hashlib.sha1(fh.read()).hexdigest()[:12]
    except Exception:
        return str(VERSION)


_SRC_HASH = _src_hash()


def _cached(key, builder):
    """Mesh arrays are cached in .pbcache/ keyed by params + library source hash."""
    os.makedirs(CACHE_DIR, exist_ok=True)
    hk = hashlib.sha1(json.dumps([VERSION, _SRC_HASH, key], sort_keys=True, default=str).encode()).hexdigest()[:16]
    fn = os.path.join(CACHE_DIR, '%s_%s.npz' % (key[0], hk))
    if os.path.exists(fn):
        z = np.load(fn)
        return {k: z[k] for k in z.files}
    data = builder()
    np.savez(fn, **data)
    return data


# ----------------------------------------------------------------------------
# models
# ----------------------------------------------------------------------------

def _finish(name, data, materials, location, rotation_deg):
    ob = _mesh_from_arrays(name, data['V'], data['F'], data['N'], data['UV'],
                           data.get('M'), materials)
    ob.location = location
    ob.rotation_euler = tuple(math.radians(a) for a in rotation_deg)
    bpy.context.view_layer.update()
    return ob


def signet_ring(material=None, face_material=None, inner_d=18.2, face_l=13.0, face_w=11.0,
                face_t=2.2, shank_w=3.0, shank_t=1.8, res=0.055, location=(0, 0, 0),
                rotation_deg=(0, 0, 0), name='brockton_signet'):
    """The Brockton signet.  Ring axis (finger) = local Y, face on +Z, origin = bore centre.
    Oval face face_l (along finger) x face_w, flat and plain; shoulders sweep into a comfort-fit
    shank shank_w x shank_t at the bottom.  material = shank (raw), face_material = face (polished)."""
    p = dict(ri=inner_d / 2, b=face_l / 2, a=face_w / 2, ft=face_t, wb=shank_w, tb=shank_t)

    def build():
        ri, a, b = p['ri'], p['a'], p['b']
        ztop = ri + p['ft']
        Hh = 4.6
        wt, tt = 10.0, 2.7

        def sdf(x, y, z):
            rho = np.sqrt(x * x + z * z) + 1e-9
            c = z / rho
            t = np.clip((c + 1.0) * 0.5, 0, 1)
            sw = t ** 6                                  # width flares late: trumpet shoulders
            st = (t * t * (3 - 2 * t)) ** 1.7            # thickness grows earlier
            W = p['wb'] + (wt - p['wb']) * sw
            T = p['tb'] + (tt - p['tb']) * st
            u = rho - ri - T / 2
            d_sh = _sd_round_rect(u, y, T / 2, W / 2, np.minimum(0.62, 0.42 * T))
            d_sh = _smax(d_sh, z - (ztop - 0.5), 0.3)       # keep the shank below the face
            zz = z - (ztop - Hh / 2)
            sh = 1.0 - 0.07 * np.clip((ztop - z) / 2.2, 0, 1)
            de = _sd_ellipse(x, y, a * sh, b * sh)
            re = 0.5
            wx = de + re
            wy = np.abs(zz) - Hh / 2 + re
            d_hd = np.hypot(np.maximum(wx, 0), np.maximum(wy, 0)) + np.minimum(np.maximum(wx, wy), 0) - re
            # shoulder fillet: generous low down, fading to a crisp junction at the face
            kz = np.clip((ztop - 0.55 - z) / 1.6, 0.0, 1.0)
            kz = 1.8 * kz * kz * (3 - 2 * kz) + 1e-4
            hh = np.clip(0.5 + 0.5 * (d_hd - d_sh) / kz, 0.0, 1.0)
            d = d_hd + (d_sh - d_hd) * hh - kz * hh * (1.0 - hh)
            d = _smax(d, ri - rho, 0.3)
            return d

        bmin = (-(ri + 3.5), -(b + 0.5), -(ri + p['tb'] + 0.5))
        bmax = (ri + 3.5, b + 0.5, ztop + 0.4)
        V, F, N = sdf_mesh_arrays(sdf, bmin, bmax, res)
        th = np.arctan2(V[:, 0], V[:, 2])
        UV = np.stack([th * ri, V[:, 1]], 1)
        fc = V[F].mean(1)
        fn = N[F].mean(1)
        M = ((fn[:, 2] > 0.985) & (fc[:, 2] > ztop - 0.08)).astype(np.int32)
        return dict(V=V, F=F, N=N, UV=UV, M=M)

    data = _cached(('signet', p, res), build)
    mats = [material or raw_brass(0.1), face_material or polished_brass(0.1)]
    return _finish(name, data, mats, location, rotation_deg)


def textured_band(material=None, inner_d=18.0, width=6.0, thickness=1.8, facet=1.35,
                  dent_depth=(0.05, 0.12), dent_radius=14.0, seed=3, res=0.045, location=(0, 0, 0),
                  rotation_deg=(0, 0, 0), name='lansdowne_band'):
    """The Lansdowne hand-hammered band.  Axis = local Y, origin = centre.  Outside: small,
    irregular, shallow hammer facets (overlapping flat-bottomed dents, spacing ~`facet` mm, soft
    ridges); inside: smooth comfort fit (slightly domed)."""
    p = dict(ri=inner_d / 2, hw=width / 2, t=thickness, facet=facet, dd=dent_depth, Rs=dent_radius, seed=seed)

    def build():
        ri, hw = p['ri'], p['hw']
        ro = ri + p['t']
        rng = np.random.default_rng(p['seed'])
        circ = 2 * np.pi * ro
        ncol = int(round(circ / p['facet']))
        du = circ / ncol
        rows = int(math.ceil((2 * hw + 1.2) / (p['facet'] * 0.87)))
        dv = (2 * hw + 1.2) / rows
        sites = []
        for r_ in range(rows):
            for c_ in range(ncol):
                u0 = (c_ + 0.5 * (r_ % 2)) * du + rng.uniform(-0.32, 0.32) * du
                v0 = -hw - 0.6 + (r_ + 0.5) * dv + rng.uniform(-0.3, 0.3) * dv
                sites.append((u0 % circ, v0))
        sites = np.array(sites)
        nsite = len(sites)
        dep = rng.uniform(p['dd'][0], p['dd'][1], nsite)
        # each blow: flat-ish dent (paraboloid of radius Rs, slightly elliptical, random angle)
        ang = rng.uniform(0, np.pi, nsite)
        ecc = rng.uniform(0.75, 1.0, nsite)
        Rs = p['Rs'] * rng.uniform(0.8, 1.25, nsite)
        hu = 0.02
        nu = int(math.ceil(circ / hu))
        hu = circ / nu
        vv = np.arange(-hw - 0.7, hw + 0.7 + 1e-9, 0.02)
        uu = np.arange(nu) * hu
        k = 0.006
        D = np.full((nu, len(vv)), -1.0)
        S = np.zeros((nu, len(vv)))
        win = int(2.6 / hu)
        for pass_ in (0, 1):
            for s_ in range(nsite):
                cu = int(sites[s_, 0] / hu)
                iu = np.arange(cu - win, cu + win) % nu
                du_ = ((uu[iu] - sites[s_, 0] + circ / 2) % circ - circ / 2)[:, None]
                dv_ = (vv - sites[s_, 1])[None, :]
                ca, sa = math.cos(ang[s_]), math.sin(ang[s_])
                a_ = du_ * ca + dv_ * sa
                b_ = (-du_ * sa + dv_ * ca) / ecc[s_]
                depth = dep[s_] - (a_ * a_ + b_ * b_) / (2 * Rs[s_])
                if pass_ == 0:
                    D[iu] = np.maximum(D[iu], depth)
                else:
                    S[iu] += np.exp(-np.clip(D[iu] - depth, 0, 40 * k) / k)
        Ds = D + k * np.log(np.maximum(S, 1.0))     # soft max: rounds the ridges slightly
        Ds = np.maximum(Ds, 0.0)
        Rs_map = ro - Ds
        v0, dvv = vv[0], vv[1] - vv[0]

        def lookup(th, y):
            fu = (np.mod(th, 2 * np.pi) * ro) / hu
            fv = np.clip((y - v0) / dvv, 0, len(vv) - 1.001)
            i0 = np.floor(fu).astype(np.int64) % nu
            i1 = (i0 + 1) % nu
            j0 = np.floor(fv).astype(np.int64)
            tu = fu - np.floor(fu)
            tv = fv - j0
            return ((Rs_map[i0, j0] * (1 - tu) + Rs_map[i1, j0] * tu) * (1 - tv) +
                    (Rs_map[i0, j0 + 1] * (1 - tu) + Rs_map[i1, j0 + 1] * tu) * tv)

        def sdf(x, y, z):
            rho = np.sqrt(x * x + z * z) + 1e-9
            th = np.arctan2(x, z)
            d_out = rho - lookup(th, y)
            d_in = (ri + 0.2 * (y / hw) ** 2) - rho
            d_sd = np.abs(y) - hw
            d = _smax(d_out, d_sd, 0.5)
            d = _smax(d, _smax(d_in, d_sd, 0.6), 0.0)
            return d

        bmin = (-(ro + 0.4), -(hw + 0.4), -(ro + 0.4))
        bmax = (ro + 0.4, hw + 0.4, ro + 0.4)
        V, F, N = sdf_mesh_arrays(sdf, bmin, bmax, res)
        th = np.arctan2(V[:, 0], V[:, 2])
        UV = np.stack([th * ro, V[:, 1]], 1)
        return dict(V=V, F=F, N=N, UV=UV)

    data = _cached(('band', p, res), build)
    return _finish(name, data, [material or raw_brass(0.3, brushed=0.3)], location, rotation_deg)


def open_cuff(material=None, inner_w=60.0, inner_d=48.0, width=10.0, thickness=2.0,
              opening=25.0, edge_r=0.5, res=0.09, location=(0, 0, 0), rotation_deg=(0, 0, 0),
              name='junction_cuff'):
    """The Junction open cuff, standing on its edge: oval in local XY (inner_w along X, inner_d
    along Y), band width along Z (z = 0..width), opening centred on -Y.  Origin = centre of the
    oval at the bottom edge.  Fully rounded band ends, eased edges, brushed along the band."""
    p = dict(A=inner_w / 2 + thickness / 2, B=inner_d / 2 + thickness / 2, W=width, t=thickness,
             gap=opening, re=edge_r)

    def build():
        A, B, hw, th, re = p['A'], p['B'], p['W'] / 2, p['t'], p['re']
        tau = np.linspace(-np.pi, np.pi, 40001)
        tt = np.pi / 2 + tau
        sp = np.sqrt((A * np.sin(tt)) ** 2 + (B * np.cos(tt)) ** 2)
        s_tab = np.concatenate([[0], np.cumsum((sp[1:] + sp[:-1]) / 2 * np.diff(tau))])
        s_tab -= np.interp(0.0, tau, s_tab)
        tau_end = np.pi - math.asin(min(1.0, (p['gap'] / 2) / A))
        S = float(np.interp(tau_end, tau, s_tab))

        def sdf(x, y, z):
            t = np.arctan2(A * y, B * x)
            for _ in range(7):
                ct, st = np.cos(t), np.sin(t)
                g = (A * A - B * B) * st * ct - x * A * st + y * B * ct
                gp = (A * A - B * B) * (ct * ct - st * st) - x * A * ct - y * B * st
                gp = np.where(np.abs(gp) < 1e-9, 1e-9, gp)
                t = t - np.clip(g / gp, -0.3, 0.3)
            ex, ey = A * np.cos(t), B * np.sin(t)
            out = (x / A) ** 2 + (y / B) ** 2 > 1.0
            n = np.hypot(x - ex, y - ey) * np.where(out, 1.0, -1.0)
            ta = np.mod(t - np.pi / 2 + np.pi, 2 * np.pi) - np.pi
            s = np.interp(ta, tau, s_tab)
            qx = np.abs(s) - (S - hw)
            qz = z - hw
            d_face = np.where(qx > 0, np.hypot(qx, qz), np.abs(qz)) - hw
            wx = d_face + re
            wy = np.abs(n) - th / 2 + re
            return np.hypot(np.maximum(wx, 0), np.maximum(wy, 0)) + np.minimum(np.maximum(wx, wy), 0) - re

        bmin = (-(A + th), -(B + th), -0.3)
        bmax = (A + th, B + th, 2 * hw + 0.3)
        V, F, N = sdf_mesh_arrays(sdf, bmin, bmax, res)
        t = np.arctan2(A * V[:, 1], B * V[:, 0])
        ta = np.mod(t - np.pi / 2 + np.pi, 2 * np.pi) - np.pi
        UV = np.stack([np.interp(ta, tau, s_tab), V[:, 2]], 1)
        return dict(V=V, F=F, N=N, UV=UV)

    data = _cached(('cuff', p, res), build)
    return _finish(name, data, [material or raw_brass(0.6)], location, rotation_deg)


def _pendant_params(diameter, thickness, edge_t, bail):
    R = diameter / 2
    zb = edge_t / 2
    Rb, rb = 1.95, 0.5
    yb = R + Rb - 0.35
    return R, zb, Rb, rb, yb


def round_pendant(material=None, face_material=None, diameter=20.0, thickness=2.0, edge_t=1.5,
                  with_bail=True, res=0.05, location=(0, 0, 0), rotation_deg=(0, 0, 0),
                  name='bellwoods_pendant'):
    """The Bellwoods pendant, lying face up: disc in local XY centred on the origin, flat back on
    z = 0, front gently domed (thickness at centre, edge_t at the rim) with a rolled (fully
    rounded) edge.  Soldered loop bail at +Y, its hole axis along X (chain runs along X).
    Use pendant_bail_frame(obj) to get the bail hole centre / axis in world space."""
    p = dict(D=diameter, t=thickness, te=edge_t, bail=with_bail)

    def build():
        R, zb, Rb, rb, yb = _pendant_params(diameter, thickness, edge_t, with_bail)

        def sdf(x, y, z):
            r = np.hypot(x, y)
            q = np.clip(r / R, 0, 1)
            top = edge_t + (thickness - edge_t) * (1 - q * q)
            hz = top / 2
            d = _sd_round_rect(r, z - hz, R, hz, np.minimum(0.72, hz * 0.97))
            if with_bail:
                qb = np.hypot(y - yb, z - zb) - Rb
                db = np.hypot(qb, x) - rb
                d = _smin(d, db, 0.45)
            return d

        top_y = (yb + Rb + rb) if with_bail else R
        bmin = (-R - 0.3, -R - 0.3, -(Rb + rb) + zb - 0.3 if with_bail else -0.3)
        bmax = (R + 0.3, top_y + 0.3, max(thickness, zb + Rb + rb) + 0.3)
        V, F, N = sdf_mesh_arrays(sdf, bmin, bmax, res)
        UV = np.stack([V[:, 0], V[:, 1]], 1)
        fc = V[F].mean(1)
        fn = N[F].mean(1)
        rr = np.hypot(fc[:, 0], fc[:, 1])
        M = ((fn[:, 2] > 0.93) & (rr < R - 0.55) & (fc[:, 2] > 0.5)).astype(np.int32)
        return dict(V=V, F=F, N=N, UV=UV, M=M)

    data = _cached(('pendant', p, res), build)
    mats = [material or raw_brass(0.2), face_material or polished_brass(0.2)]
    return _finish(name, data, mats, location, rotation_deg)


def pendant_bail_frame(pendant, diameter=20.0, thickness=2.0, edge_t=1.5):
    """World-space (centre, hole_axis, inner_radius, up_in_hole) of the pendant's bail loop."""
    R, zb, Rb, rb, yb = _pendant_params(diameter, thickness, edge_t, True)
    M = pendant.matrix_world
    c = M @ Vector((0, yb, zb))
    ax = (M.to_3x3() @ Vector((1, 0, 0))).normalized()
    return c, ax, Rb - rb, Rb + rb


def lobster_clasp(material=None, length=10.0, res=0.035, location=(0, 0, 0), rotation_deg=(0, 0, 0),
                  name='lobster_clasp'):
    """Small lobster clasp lying flat (local XY, thickness along Z centred on z=0).  Origin = the
    centre of its attachment loop; the body extends along +Y.  Gate and trigger on +X side."""
    sc_ = length / 10.0
    p = dict(L=length)

    def build():
        k = sc_

        def sdf(x, y, z):
            x = x / k
            y = y / k
            z = z / k
            outer = _sd_uneven_capsule(x, y, 0.0, 2.0, 1.15, 0.15, 7.25, 2.55)
            inner = _sd_uneven_capsule(x, y, 0.45, 3.7, 0.22, 0.45, 7.1, 1.0)
            d2 = _smax(outer, -inner, 0.25)
            hz = 1.15 - 0.35 * np.clip((x - 0.5) / 2.0, 0, 1)
            re = 0.75
            wx = d2 + re
            wy = np.abs(z) - hz + re
            d = np.hypot(np.maximum(wx, 0), np.maximum(wy, 0)) + np.minimum(np.maximum(wx, wy), 0) - re
            # gate slits (hairline grooves on the +X side)
            for gx, gy, ang in ((1.55, 8.75, 0.55), (1.1, 3.9, -0.35)):
                ca, sa = math.cos(ang), math.sin(ang)
                lx = (x - gx) * ca + (y - gy) * sa
                ly = -(x - gx) * sa + (y - gy) * ca
                slit = np.maximum(np.abs(ly) - 0.06, np.abs(lx) - 1.05)
                d = _smax(d, -slit, 0.05)
            # trigger nub
            tr = _sd_round_rect(x - 1.55, y - 2.2, 0.55, 0.45, 0.35)
            tr = np.maximum(tr, np.abs(z) - 0.55)
            d = _smin(d, tr, 0.25)
            # attachment loop (axis Z)
            ql = np.hypot(x, y - 0.0) - 0.95
            dl = np.hypot(ql, z) - 0.42
            d = _smin(d, dl, 0.3)
            return d * k

        bmin = (-3.2 * k, -1.6 * k, -1.3 * k)
        bmax = (3.4 * k, 10.0 * k, 1.3 * k)
        V, F, N = sdf_mesh_arrays(sdf, bmin, bmax, res)
        UV = np.stack([V[:, 1], V[:, 0]], 1)
        return dict(V=V, F=F, N=N, UV=UV)

    data = _cached(('clasp', p, res), build)
    return _finish(name, data, [material or raw_brass(0.45)], location, rotation_deg)


CLASP_LOOP = dict(radius=0.95, wire=0.84)   # attachment loop of a 10 mm clasp (scaled by length/10)


# ---------------------------- chain -----------------------------------------

def _stadium_centerline(L, W, w, n):
    ls = max((L - W) / 2.0, 0.0)
    rc = (W - w) / 2.0
    per = 4 * ls + 2 * np.pi * rc
    s = np.linspace(0, per, n, endpoint=False)
    P = np.zeros((n, 3))
    T = np.zeros((n, 3))
    seg = [2 * ls * 0 + np.pi * rc, 2 * ls, np.pi * rc, 2 * ls]
    for i, si in enumerate(s):
        # start at +x tip, go counter-clockwise
        a = si
        if a < np.pi * rc / 2:
            ang = a / rc
            P[i] = (ls + rc * np.cos(ang), rc * np.sin(ang), 0)
            T[i] = (-np.sin(ang), np.cos(ang), 0)
            continue
        a -= np.pi * rc / 2
        if a < 2 * ls:
            P[i] = (ls - a, rc, 0)
            T[i] = (-1, 0, 0)
            continue
        a -= 2 * ls
        if a < np.pi * rc:
            ang = np.pi / 2 + a / rc
            P[i] = (-ls + rc * np.cos(ang), rc * np.sin(ang), 0)
            T[i] = (-np.sin(ang), np.cos(ang), 0)
            continue
        a -= np.pi * rc
        if a < 2 * ls:
            P[i] = (-ls + a, -rc, 0)
            T[i] = (1, 0, 0)
            continue
        a -= 2 * ls
        ang = -np.pi / 2 + a / rc
        P[i] = (ls + rc * np.cos(ang), rc * np.sin(ang), 0)
        T[i] = (-np.sin(ang), np.cos(ang), 0)
    return P, T, s


def _tube_mesh(P, T, s, r, nw=16, closed=True):
    n = len(P)
    Z = np.array([0, 0, 1.0])
    Nn = np.cross(Z[None, :].repeat(n, 0), T)  # in-plane normal (pointing outward/inward)
    Nn /= np.linalg.norm(Nn, axis=1)[:, None]
    phi = np.linspace(0, 2 * np.pi, nw, endpoint=False)
    dirs = (np.cos(phi)[None, :, None] * Nn[:, None, :] + np.sin(phi)[None, :, None] * Z[None, None, :])
    V = (P[:, None, :] + r * dirs).reshape(-1, 3)
    N = dirs.reshape(-1, 3)
    UV = np.stack([np.repeat(s, nw), np.tile(phi * r, n)], 1)
    idx = np.arange(n * nw).reshape(n, nw)
    i1 = np.roll(idx, -1, 0) if closed else idx[1:]
    i0 = idx if closed else idx[:-1]
    F = np.stack([i0, np.roll(i0, -1, 1), np.roll(i1, -1, 1), i1], -1).reshape(-1, 4)
    return V, F, N, UV


def _torus_arrays(R, r, n=64, nw=16):
    a = np.linspace(0, 2 * np.pi, n, endpoint=False)
    P = np.stack([R * np.cos(a), R * np.sin(a), np.zeros(n)], 1)
    T = np.stack([-np.sin(a), np.cos(a), np.zeros(n)], 1)
    return _tube_mesh(P, T, a * R, r, nw)


def link_mesh(link_length=2.5, link_width=1.85, wire=0.55, name='pb_link'):
    """Mesh datablock of one oval cable-chain link (stadium centreline) in local XY, long axis X."""
    P, T, s = _stadium_centerline(link_length, link_width, wire, 56)
    V, F, N, UV = _tube_mesh(P, T, s, wire / 2, 16)
    ob = _mesh_from_arrays(name, V, F, N, UV)
    me = ob.data
    bpy.data.objects.remove(ob)
    return me


def _resample(points, step):
    """Smooth Catmull-Rom curve through points, resampled densely (returns dense polyline)."""
    P = np.asarray(points, float)
    if len(P) < 2:
        raise ValueError('need >= 2 points')
    ext = np.vstack([2 * P[0] - P[1], P, 2 * P[-1] - P[-2]])
    out = []
    for i in range(1, len(ext) - 2):
        p0, p1, p2, p3 = ext[i - 1], ext[i], ext[i + 1], ext[i + 2]
        seg = np.linalg.norm(p2 - p1)
        m = max(2, int(seg / step) + 1)
        t = np.linspace(0, 1, m, endpoint=False)[:, None]
        t2, t3 = t * t, t * t * t
        out.append(0.5 * ((2 * p1) + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t2 +
                          (-p0 + 3 * p1 - 3 * p2 + p3) * t3))
    out.append(P[-1:])
    return np.vstack(out)


def _joints(dense, pitch):
    """Walk the dense polyline placing joints at chord distance `pitch`."""
    J = [dense[0]]
    i = 0
    cur = dense[0]
    n = len(dense)
    while True:
        j = i + 1
        while j < n and np.linalg.norm(dense[j] - cur) < pitch:
            j += 1
        if j >= n:
            break
        a, b = dense[j - 1], dense[j]
        # solve |a + t(b-a) - cur| = pitch
        d = b - a
        f = a - cur
        A_ = d @ d
        B_ = 2 * f @ d
        C_ = f @ f - pitch * pitch
        disc = max(B_ * B_ - 4 * A_ * C_, 0)
        t = (-B_ + math.sqrt(disc)) / (2 * A_)
        cur = a + np.clip(t, 0, 1) * d
        J.append(cur)
        i = j - 1
    return np.array(J)


def _rot_about(v, axis, ang):
    axis = axis / np.linalg.norm(axis)
    return (v * math.cos(ang) + np.cross(axis, v) * math.sin(ang) + axis * (axis @ v) * (1 - math.cos(ang)))


def cable_chain(points, link_length=2.5, link_width=1.85, wire=0.55, mode='surface', up=(0, 0, 1),
                roll_deg=45.0, jitter_deg=3.0, pitch=None, material=None,
                seed=0, clasp_end=False, ring_start=False, name='chain', check=True):
    """Interlocking cable chain along a 3D polyline (smoothed with Catmull-Rom).

    mode='surface': `points` lie on the surface (their z is the surface height); every link is
        lifted so its lowest point touches that height.  Consecutive links alternate 90 deg; the
        whole chain is rolled by roll_deg (45 = both links rest on the surface, as real cable
        chain lies), plus small random jitter.
    mode='free': points are the chain centreline in space (e.g. catenary_points); link planes
        alternate about the tangent starting from `up`.
    clasp_end=True adds a jump ring + lobster clasp at the last point (lying flat), ring_start=True
        adds a jump ring + round end ring at the first point.
    Returns dict(links=[objects], parts=[clasp, rings...], joints=array, min_clearance=mm)."""
    rng = np.random.default_rng(seed)
    up = np.asarray(up, float) / np.linalg.norm(up)
    dense = _resample(points, 0.05)
    if pitch is None:
        # valid range: L/2 (links k and k+2 touch) .. L - 2w (links k and k+1 touch); use the middle
        pitch = 0.5 * (link_length / 2.0 + (link_length - 2 * wire))
    J = _joints(dense, pitch)
    me = link_mesh(link_length, link_width, wire, name + '_linkmesh')
    mat = material or raw_brass(0.35, brushed=0.6)
    me.materials.append(mat)
    links, frames = [], []
    prevZ = None
    half_c = (link_width - wire) / 2
    for k in range(len(J) - 1):
        a, b = J[k], J[k + 1]
        C = (a + b) / 2
        X = b - a
        X /= np.linalg.norm(X)
        N0 = up - (up @ X) * X
        if np.linalg.norm(N0) < 1e-6:
            N0 = prevZ if prevZ is not None else np.array([1.0, 0, 0])
        N0 /= np.linalg.norm(N0)
        ang = math.radians(roll_deg + 90.0 * (k % 2) + rng.normal(0, jitter_deg))
        Z = _rot_about(N0, X, ang)
        Z -= (Z @ X) * X
        Z /= np.linalg.norm(Z)
        Y = np.cross(Z, X)
        if mode == 'surface':
            ext = abs(Y @ up) * half_c + wire / 2
            C = C + up * ext
        prevZ = Z
        M = Matrix(((X[0], Y[0], Z[0], C[0]), (X[1], Y[1], Z[1], C[1]), (X[2], Y[2], Z[2], C[2]), (0, 0, 0, 1)))
        ob = bpy.data.objects.new('%s_%04d' % (name, k), me)
        ob.matrix_world = M
        _link(ob)
        links.append(ob)
        frames.append((C, X, Y, Z))
    parts = []
    if clasp_end and len(frames) > 0:
        parts += _chain_end(frames[-1], +1, link_length, link_width, wire, mat, 'clasp', mode, up, name)
    if ring_start and len(frames) > 0:
        parts += _chain_end(frames[0], -1, link_length, link_width, wire, mat, 'ring', mode, up, name)
    res = dict(links=links, parts=parts, joints=J, pitch=pitch, min_clearance=None)
    if check:
        res['min_clearance'], bad = chain_clearance(frames, link_length, link_width, wire, report=True)
        _log('chain %s: %d links, pitch %.3f mm, min wire clearance %.3f mm%s' % (
            name, len(links), pitch, res['min_clearance'],
            ('  overlaps at (link, +k, mm): %s' % bad[:8]) if bad else ''))
    bpy.context.view_layer.update()
    return res


def _chain_end(frame, sign, L, W, w, mat, kind, mode, up, name):
    C, X, Y, Z = frame
    X = X * sign
    tip = C + X * ((L - w) / 2)          # centreline tip of the end link
    rj, wj = 1.25, 0.5                   # jump ring: centreline radius, wire
    parts = []
    # jump ring plane: contains X and the surface normal (stands upright), axis = X x up
    upv = np.asarray(up, float)
    zj = np.cross(X, upv)
    zj /= np.linalg.norm(zj)
    yj = np.cross(zj, X)
    cj = tip - X * ((w + wj) / 2 * 1.04) + X * rj
    if mode == 'surface':
        cj = cj - upv * (cj @ upv) + upv * (rj + wj / 2)
    V, F, N, UV = _torus_arrays(rj, wj / 2, 64, 16)
    jr = _mesh_from_arrays(name + '_jumpring_' + kind, V, F, N, UV, materials=[mat])
    jr.matrix_world = Matrix(((X[0], yj[0], zj[0], cj[0]), (X[1], yj[1], zj[1], cj[1]),
                              (X[2], yj[2], zj[2], cj[2]), (0, 0, 0, 1)))
    parts.append(jr)
    far = cj + X * rj
    if kind == 'clasp':
        loop_r, loop_w = CLASP_LOOP['radius'], CLASP_LOOP['wire']
        cc = far - X * ((wj + loop_w) / 2 * 1.04) + X * loop_r
        cl = lobster_clasp(material=mat)
        Yc = X
        Zc = upv
        Xc = np.cross(Yc, Zc)
        if mode == 'surface':
            cc = cc - upv * (cc @ upv) + upv * 1.15
        cl.matrix_world = Matrix(((Xc[0], Yc[0], Zc[0], cc[0]), (Xc[1], Yc[1], Zc[1], cc[1]),
                                  (Xc[2], Yc[2], Zc[2], cc[2]), (0, 0, 0, 1)))
        parts.append(cl)
    else:
        ro_, wo = 2.0, 0.62
        co = far - X * ((wj + wo) / 2 * 1.04) + X * ro_
        if mode == 'surface':
            co = co - upv * (co @ upv) + upv * (wo / 2)
        V, F, N, UV = _torus_arrays(ro_, wo / 2, 72, 16)
        er = _mesh_from_arrays(name + '_endring', V, F, N, UV, materials=[mat])
        Ze = upv
        Ye = np.cross(Ze, X)
        er.matrix_world = Matrix(((X[0], Ye[0], Ze[0], co[0]), (X[1], Ye[1], Ze[1], co[1]),
                                  (X[2], Ye[2], Ze[2], co[2]), (0, 0, 0, 1)))
        parts.append(er)
    return parts


def chain_clearance(frames, L, W, w, n=48, report=False):
    """Minimum wire-surface clearance (mm) between links k and k+1, k+2 (negative = overlap).
    report=True also returns the list of (k, dk, clearance) below 0."""
    P, _, _ = _stadium_centerline(L, W, w, n)
    pts = []
    for C, X, Y, Z in frames:
        pts.append(C + P[:, 0:1] * X + P[:, 1:2] * Y)
    best = 1e9
    bad = []
    for k in range(len(pts)):
        for dk in (1, 2):
            if k + dk < len(pts):
                d = np.linalg.norm(pts[k][:, None, :] - pts[k + dk][None, :, :], axis=2).min() - w
                best = min(best, d)
                if d < 0:
                    bad.append((k, dk, round(float(d), 3)))
    return (best, bad) if report else best


def catenary_points(p0, p1, sag, n=60):
    """Points of a catenary hanging between p0 and p1 (3D) with `sag` mm below the chord midpoint."""
    p0, p1 = np.asarray(p0, float), np.asarray(p1, float)
    t = np.linspace(0, 1, n)
    chord = p0[None] + (p1 - p0)[None] * t[:, None]
    span = np.linalg.norm((p1 - p0)[:2]) + 1e-9
    # solve a for cosh catenary with given sag
    x = (t - 0.5) * span
    lo, hi = 1e-3, 1e6
    for _ in range(100):
        a = math.sqrt(lo * hi)
        s = a * (math.cosh(span / 2 / a) - 1)
        if s > sag:
            lo = a
        else:
            hi = a
    y = a * (np.cosh(x / a) - math.cosh(span / 2 / a))
    chord[:, 2] += y
    return chord


def pool_path(center=(0, 0), r_outer=14.0, r_inner=5.0, turns=2.2, wobble=0.6, seed=0, z=0.0,
              lead=None):
    """A loose inward (counter-clockwise) spiral of chain pooled on a surface, never crossing
    itself.  lead=(x, y): the point the chain arrives from; the spiral is rotated so the lead
    joins the outer turn along its tangent (no kink, no crossing).  Keep
    (r_outer - r_inner) / turns >= 3 mm.  Reverse the result to end at the lead instead."""
    rng = np.random.default_rng(seed)
    cx, cy = center
    th0 = 0.0
    if lead is not None:
        dx, dy = lead[0] - cx, lead[1] - cy
        D = math.hypot(dx, dy)
        if D <= r_outer * 1.05:
            raise ValueError('lead point must lie outside r_outer')
        th0 = math.atan2(dy, dx) + math.acos(r_outer / D)
    n = int(turns * 80)
    th = th0 + np.linspace(0, 2 * np.pi * turns, n)
    t = np.linspace(0, 1, n)
    r = r_outer + (r_inner - r_outer) * t
    ph = rng.uniform(0, 2 * np.pi, 2)
    r = r + wobble * np.minimum(1.0, t * 8) * (np.sin(th * 1.0 + ph[0]) * 0.6 + np.sin(th * 2.3 + ph[1]) * 0.4)
    pts = np.stack([cx + r * np.cos(th), cy + r * np.sin(th), np.full(n, z)], 1)
    if lead is not None:
        L0 = np.array([lead[0], lead[1], z])
        seg = [L0 + (pts[0] - L0) * f for f in np.linspace(0, 1, 12, endpoint=False)]
        pts = np.vstack([np.array(seg), pts])
    return pts


def s_curve_path(start=(-30, 0), end=(30, 0), amplitude=8.0, waves=1.0, n=40, z=0.0, phase=0.0):
    """A gentle S-curve lying on a surface between start and end (xy)."""
    s = np.asarray(start, float)
    e = np.asarray(end, float)
    t = np.linspace(0, 1, n)
    d = e - s
    L = np.linalg.norm(d)
    nrm = np.array([-d[1], d[0]]) / L
    xy = s[None] + d[None] * t[:, None] + nrm[None] * (amplitude * np.sin(2 * np.pi * waves * t + phase))[:, None]
    return np.column_stack([xy, np.full(n, z)])


def necklace_flatlay(center=(0.0, 0.0), rotation_deg=0.0, arm_left=None, arm_right=None,
                     loop_width=46.0, loop_height=70.0, chain_material=None, pendant_material=None,
                     face_material=None, seed=0, ground_z=0.0, clasp=True, name='bellwoods'):
    """The Bellwoods pendant lying face-up on a surface with its cable chain threaded through the
    bail, running out in two arms (default: a soft teardrop loop of loop_width x loop_height mm
    rising toward +Y) that end in the lobster clasp (right arm) and the end ring (left arm).
    arm_left / arm_right: optional lists of (x, y) points in the pendant's local frame
    (bail hole centre = origin, chain direction through the bail = +X), each starting near the
    bail and running outward.  Returns dict(pendant=, chain=dict, bail_center=Vector)."""
    pend = round_pendant(material=pendant_material, face_material=face_material)
    pend.rotation_euler = (0, 0, math.radians(rotation_deg))
    pend.location = (center[0], center[1], 0)
    bpy.context.view_layer.update()
    settle(pend, ground_z)
    c, ax, r_in, r_out = pendant_bail_frame(pend)
    ax = np.array(ax)
    ax[2] = 0
    ax /= np.linalg.norm(ax)
    yv = np.array([-ax[1], ax[0], 0.0])           # in-plane, pointing away from the disc
    pc = np.array(c)
    if (pc[:2] - np.array(center)) @ yv[:2] < 0:
        yv = -yv
    W2, H = loop_width / 2, loop_height
    if arm_right is None:
        arm_right = [(1.5, 0), (5, 0.6), (10, 2.8), (15.5, 7.5), (19.5, 15), (W2 * 0.98, 26),
                     (W2 * 0.97, 40), (W2 * 0.86, 54), (W2 * 0.68, H - 4), (W2 * 0.56, H + 4)]
    if arm_left is None:
        arm_left = [(-x * 1.03, y * 1.0 + (0.6 if i > 3 else 0)) for i, (x, y) in enumerate(arm_right)]
        arm_left[-1] = (-W2 * 0.62, H + 2)
    # bail contact height: chain rests on the bottom of the bail hole
    z_hole_bottom = pc[2] - r_in
    pts = []

    def to_world(xy):
        x, y = xy
        return pc[:2] + ax[:2] * x + yv[:2] * y

    for xy in reversed(arm_left):
        pts.append(to_world(xy))
    pts.append(to_world((0, 0)))
    for xy in arm_right:
        pts.append(to_world(xy))
    pts = np.array(pts)
    zs = np.full(len(pts), ground_z)
    pts3 = np.column_stack([pts, zs])
    # lift near the bail: dense resample then smooth bump
    dense = _resample(pts3, 0.4)
    d = np.linalg.norm(dense[:, :2] - pc[None, :2], axis=1)
    lift = (z_hole_bottom - ground_z) * (1 - np.clip((d - 1.2) / 5.5, 0, 1) ** 2 * (3 - 2 * np.clip((d - 1.2) / 5.5, 0, 1)))
    dense[:, 2] = ground_z + np.maximum(lift, 0)
    ch = cable_chain(dense[::2], material=chain_material, mode='surface', seed=seed,
                     clasp_end=clasp, ring_start=clasp, name=name + '_chain')
    return dict(pendant=pend, chain=ch, bail_center=c)


# ----------------------------------------------------------------------------
# post-processing
# ----------------------------------------------------------------------------

def post_process(src_png, dst_jpg, size=None, vignette=0.0, grain=0.0, quality=88, focus=(0.5, 0.5),
                 png_master=True, seed=0):
    """Pillow post: crop-to-fill around `focus` (0..1, 0..1) and resize (LANCZOS) to exactly
    size=(w, h); optional subtle vignette (0..0.3, applied in linear light) and fine luminance
    film grain (0..0.02); writes an sRGB JPEG (4:4:4, ICC sRGB) and a PNG master next to it."""
    from PIL import Image
    im = Image.open(src_png).convert('RGB')
    if size:
        W, H = size
        sw, sh = im.size
        scale = max(W / sw, H / sh)
        cw, chh = W / scale, H / scale
        fx, fy = focus
        x0 = min(max(fx * sw - cw / 2, 0), sw - cw)
        y0 = min(max(fy * sh - chh / 2, 0), sh - chh)
        im = im.resize((W, H), Image.LANCZOS, box=(x0, y0, x0 + cw, y0 + chh))
    a = np.asarray(im).astype(np.float64) / 255.0
    if vignette > 0 or grain > 0:
        lin = np.where(a <= 0.04045, a / 12.92, ((a + 0.055) / 1.055) ** 2.4)
        h_, w_ = lin.shape[:2]
        if vignette > 0:
            yy, xx = np.mgrid[0:h_, 0:w_]
            nx_ = (xx - (w_ - 1) / 2) / (w_ / 2)
            ny_ = (yy - (h_ - 1) / 2) / (h_ / 2)
            r2 = (nx_ ** 2 + ny_ ** 2) / 2.0
            lin *= (1.0 - vignette * np.clip(r2, 0, 1) ** 1.3)[..., None]
        a = np.where(lin <= 0.0031308, lin * 12.92, 1.055 * np.power(np.maximum(lin, 0), 1 / 2.4) - 0.055)
        if grain > 0:
            rng = np.random.default_rng(seed)
            g = rng.normal(0, grain, a.shape[:2])
            lum = a.mean(2)
            wgt = 0.6 + 0.4 * np.sin(np.pi * np.clip(lum, 0, 1))
            a = a + (g * wgt)[..., None]
    a = np.clip(a * 255.0 + 0.5, 0, 255).astype(np.uint8)
    out = Image.fromarray(a, 'RGB')
    icc = None
    try:
        from PIL import ImageCms
        icc = ImageCms.ImageCmsProfile(ImageCms.createProfile('sRGB')).tobytes()
    except Exception:
        pass
    os.makedirs(os.path.dirname(os.path.abspath(dst_jpg)), exist_ok=True)
    kw = dict(quality=int(quality), subsampling=0, optimize=True, progressive=True)
    if icc:
        kw['icc_profile'] = icc
    out.save(dst_jpg, 'JPEG', **kw)
    if png_master:
        mp = os.path.splitext(dst_jpg)[0] + '.png'
        out.save(mp, 'PNG', **({'icc_profile': icc} if icc else {}))
    _log('post %s -> %s %s' % (os.path.basename(src_png), os.path.basename(dst_jpg), out.size))
    return dst_jpg
