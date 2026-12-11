"""Scene tone mapping for the editorial banner, done in numpy from a 16-bit 'Standard' render.

Why: pblib's Khronos PBR Neutral subtracts a toe offset set by the darkest channel (up to 0.04
linear).  In this all-dark denim-and-wool frame that crushes the cloth into near-black and
multiplies any small cast into a saturated navy.  Above the toe, Khronos is (almost) the
identity minus 0.04, which is what keeps brass its rich yellow; this module keeps that for the
metal and only softens the toe, and its shoulder desaturates less so brass highlights stay warm.

Pipeline: render with view 'Standard', exposure = scene_exposure - HEADROOM_STOPS, 16-bit PNG,
no dither  ->  decode sRGB -> scene-linear (white balance already applied by Blender)
->  x 2**HEADROOM_STOPS  ->  tone curve  ->  sRGB 8-bit PNG (then pblib.post_process)."""
import numpy as np
from PIL import Image

HEADROOM_STOPS = 4.0


def srgb_decode(a):
    return np.where(a <= 0.04045, a / 12.92, ((a + 0.055) / 1.055) ** 2.4)


def srgb_encode(l):
    l = np.clip(l, 0, 1)
    return np.where(l <= 0.0031308, l * 12.92, 1.055 * np.power(l, 1 / 2.4) - 0.055)


def load_linear(path16):
    im = Image.open(path16)
    a = np.asarray(im)
    if a.dtype != np.uint16:
        a = np.array(im, dtype=np.uint16) if im.mode.startswith('I;16') else a
    a = a.astype(np.float64)
    a = a / (65535.0 if a.max() > 255 else 255.0)
    if a.ndim == 3 and a.shape[2] == 4:
        a = a[..., :3]
    return srgb_decode(a) * 2.0 ** HEADROOM_STOPS


def khronos(c, start=0.8 - 0.04, desat=0.15, toe_t=0.04):
    """Khronos PBR Neutral (reference formula).  toe_t generalises the toe: offset = x - x^2/(4t)
    for x < 2t, else t (Khronos: t = 0.04)."""
    c = np.array(c, dtype=np.float64)
    x = c.min(-1, keepdims=True)
    off = np.where(x < 2 * toe_t, x - x * x / (4 * toe_t), toe_t)
    c = c - off
    peak = c.max(-1, keepdims=True)
    d = 1.0 - start
    newp = 1.0 - d * d / (peak + d - start)
    comp = peak >= start
    c2 = np.where(comp, c * newp / np.maximum(peak, 1e-9), c)
    g = 1.0 - 1.0 / (desat * (peak - newp) + 1.0)
    c2 = np.where(comp, c2 * (1 - g) + newp * g, c2)
    return c2


def pb_soft(c, toe_t=0.04, toe_s=0.055, desat=0.06, start=0.8 - 0.04):
    """Khronos PBR Neutral with a softer toe and a warmer shoulder.
    Khronos subtracts offset(x_min) = x - 6.25 x^2 (x < 0.08) else 0.04 from every channel: in a
    dark frame that crushes the cloth (quadratic toe) and multiplies small casts into saturated
    colour (the min channel goes to ~0).  Here offset = toe_t * (1 - exp(-x_min / toe_s)): the
    same 0.04 for the brass (x_min > ~0.15, identical result), but a linear toe (slope
    1 - toe_t/toe_s near black) so shadows keep their ratios.  desat: shoulder desaturation
    (Khronos 0.15 bleaches brass highlights toward white; ~0.06 keeps them warm)."""
    c = np.array(c, dtype=np.float64)
    x = c.min(-1, keepdims=True)
    off = toe_t * (1.0 - np.exp(-np.maximum(x, 0) / toe_s))
    c = c - off
    peak = c.max(-1, keepdims=True)
    d = 1.0 - start
    newp = 1.0 - d * d / (peak + d - start)
    comp = peak >= start
    c2 = np.where(comp, c * newp / np.maximum(peak, 1e-9), c)
    g = 1.0 - 1.0 / (desat * (peak - newp) + 1.0)
    c2 = np.where(comp, c2 * (1 - g) + newp * g, c2)
    return np.maximum(c2, 0.0)


def to8(lin, seed=0):
    s = srgb_encode(lin) * 255.0
    rng = np.random.default_rng(seed)
    s = s + rng.uniform(-0.5, 0.5, s.shape)          # dither before quantising
    return np.clip(np.round(s), 0, 255).astype(np.uint8)


def apply(path16, out8, **kw):
    lin = load_linear(path16)
    out = pb_soft(lin, **kw)
    Image.fromarray(to8(out), 'RGB').save(out8)
    return out8
