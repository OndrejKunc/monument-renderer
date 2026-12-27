"""Kepler orbital works. Local +Z points from the EVA helmet to the camera.
The station fixture turns pressure-hull, truss and power assemblies together.
All fittings are dimensioned in metres, including the cable and fasteners.
"""

from form import *
from aero_skin import frame3, polar, tube_curve
from scipy.ndimage import gaussian_filter


STATION = frame3((-3.911, -6.271, -22.11), (-0.344, 0.294, 0.889), (0.94, 0.413, 0.18))
CARRIER = STATION @ T(0.0, -3.413, 1.67) @ Y(pi * 0.5)
SCIENCE = STATION @ T(0.0, 0.0, 1.779)
LAB_LENGTH = 8.391
LAB_RADIUS = 2.153
AIR_LENGTH = 11.739
AIR_RADIUS = 1.719
SERVICE_X = 9.451
HAND_HEIGHT = -0.634
HAND_DEPTH = 0.389
HAND_ATTACH = 0.751


def datum(x=0.0, y=0.0, z=0.0):
    return (STATION @ T(x, y, z))[:3, 3]


def paint(color, metal=0.711, rough=0.29, layer=540, mode=0.0, factor=0.0):
    return mat(color, metal, rough, 0.0, 0.0, layer, mode, factor)


# Bare finishes, insulating fabrics, rolled foil, photovoltaics and optics.
dural = paint("bec3c8", 0.831, 0.312)
alloy = paint("88939e", 0.774, 0.341)
satin = paint("d9dee4", 0.89, 0.237, 540, 1.0)
indium = paint("b9bdbe", 0.929, 0.183, 540, 1.0)
bronze = paint("b17847", 0.799, 0.329, 540, 1.0)
gilt = paint("d89235", 0.89, 0.276, 540, 1.0)
seal = paint("111a22", 0.227, 0.631)
iron = paint("48505a", 0.791, 0.407)
graphite = paint("202731", 0.71, 0.391)
black = paint("080d17", 0.143, 0.586)
chalk = paint("d5d5ce", 0.219, 0.429, 541)
porcelain = paint("eee9dd", 0.201, 0.419, 541, 1.0)
grey = paint("a0a9b3", 0.394, 0.437, 541, 2.0)
mica = paint("cdab75", 0.514, 0.321, 541, 2.0)
kapton = paint("e19a29", 0.858, 0.312, 542, 1.0)
mirrored = paint("b9b6ad", 0.849, 0.339, 542)
honey = paint("a76b2c", 0.837, 0.301, 542, 2.0)
glass = paint("101924", 0.847, 0.119, 544)
optic = paint("09234d", 0.777, 0.117, 544, 1.0)
carbon = paint("24272c", 0.513, 0.339, 545)
canvas = paint("dddcd7", 0.103, 0.639, 545, 1.0)
umbilical = paint("484443", 0.577, 0.44, 545)
indigo = paint("1e3c66", 0.379, 0.334, 548)
rust = paint("aa4324", 0.347, 0.331, 548)
amber = paint("ecac38", 0.439, 0.329, 548)
enamel = paint("ebe9e2", 0.141, 0.387, 548)


def line(count, pitch):
    x = (np.arange(count) - 0.5 * (count - 1)) * pitch
    return series(np.stack((x, x * 0.0, x * 0.0), axis=-1))


def chain_m(a, b):
    # All pairwise compositions, e.g. five heads on each of eight flanges.
    return (v(a).reshape(-1, 1, 4, 4) @ v(b).reshape(1, -1, 4, 4)).reshape(-1, 4, 4)


def disk(s, m, r, h, coat, n=36, b=0.0):
    s.add(drum(n, b), m @ X(pi * 0.5) @ S(r, h, r), coat)


def ring(s, m, ri, ro, h, coat, n=64):
    s.add(wheel(round(ri / ro, 6), n), m @ X(pi * 0.5) @ S(ro, h, ro), coat)


def rolled(s, m, r, b, coat, n=48, layers=7):
    s.add(rim(round(b / r, 6), n, layers), m @ X(pi * 0.5) @ S(r), coat)


def screws(s, m, r=0.013, coat=alloy, inset=False):
    base = m @ X(pi * 0.5) @ S(r)
    if inset:
        s.add(drum(10, 0.0), base @ S(1.37, 0.19, 1.37), graphite)
    s.add(drum(6, 0.0), base @ T(0.0, 0.24) @ S(1.0, 0.51, 1.0), coat)
    if inset:
        s.add(drum(6, 0.0), base @ T(0.0, 0.501) @ S(0.451, 0.047, 0.451), black)


def bolts(s, m, r, n=10, head=0.013, coat=satin, inset=False):
    array = X(pi * 0.5) @ polar(n, r) @ X(-pi * 0.5)
    screws(s, chain_m(m, array), head, coat, inset)


def rod(s, m, a, b, r=0.037, coat=dural, n=10):
    s.add(drum(n, 0.0), m @ bar(a, b, r), coat)


def box(s, m, w, h, d, coat, b=0.0):
    s.add(cube(b, 1), m @ S(w, h, d), coat)


def pipe(s, m, points, r=0.034, coat=alloy, n=9, clips=0):
    p = tube_curve(points, 4)
    s.add(ribbon(p, r, n), m, coat)
    if clips:
        idx = np.linspace(1, len(p) - 2, clips, dtype=int)
        delta = unit(p[idx + 1] - p[idx - 1]) * r * 0.41
        caps = bar(p[idx] - delta, p[idx] + delta, r * 1.217)
        s.add(drum(n, 0.0), chain_m(m, caps), satin)


def feed(s, m, r=0.046):
    disk(s, m, r * 1.53, r * 0.447, graphite, 12)
    disk(s, m @ T(0.0, 0.0, r * 0.39), r * 1.29, r * 0.471, gilt, 6)
    disk(s, m @ T(0.0, 0.0, r * 0.69), r * 1.11, r * 0.217, indium, 14)
    disk(s, m @ T(0.0, 0.0, r * 0.813), r * 0.73, r * 0.061, black, 12)


def gait(s, m, w=0.791, h=0.109, r=0.017, coat=indigo):
    # Continuous handrail with rounded weld heels. Its face points toward +Z.
    b = min(h * 0.54, w * 0.163)
    t = np.linspace(0.0, pi * 0.5, 6)
    x = w * 0.5 + b * (np.cos(t) - 1.0)
    z = h + b * (np.sin(t) - 1.0)
    p = np.stack(
        (np.r_[w * 0.5, x, -x[::-1], -w * 0.5], np.zeros(14), np.r_[0.0, z, z[::-1], 0.0]), axis=-1
    )
    s.add(ribbon(p, r, 9), m, coat)
    ends = chain_m(m, line(2, w))
    box(s, ends, 0.089, 0.073, 0.021, alloy)
    disk(s, ends @ T(0.0, 0.0, 0.019), r * 1.47, 0.029, satin, 10)


@lru_cache(60)
def pleats(w, h, seed):
    # Pinch the aluminised membrane at each bound edge with a field of
    # overlapping creases in the otherwise unstressed fabric.
    rng = np.random.default_rng(seed)
    nx = min(91, max(13, ceil(w / 0.047)))
    ny = min(91, max(13, ceil(h / 0.047)))
    x, y = np.meshgrid(np.linspace(-w / 2, w / 2, nx), np.linspace(-h / 2, h / 2, ny))

    def field(a, b):
        noise = gaussian_filter(rng.normal(size=x.shape), (a, b))
        return noise / max(0.00001, noise.std())

    f = field(3.21, 6.17)
    g = field(1.47, 1.91)
    k = field(0.71, 0.61)
    d = np.minimum(w * 0.5 - np.abs(x), h * 0.5 - np.abs(y))
    pin = np.clip(d / 0.054, 0.0, 1.0)
    slack = np.sin(23.0 * np.arctan2(y - 0.34 * h, x + 0.5 * w) + 3.71 * f + 1.41 * g)
    z = pin * (0.021 + 0.0117 * np.abs(f) + 0.006 * np.abs(slack) - 0.007 * np.abs(g) + 0.0057 * k)
    z = np.maximum(0.0, z) + 0.0031
    return x, y, z


@lru_cache(45)
def pad(w, h, seed):
    x, y, z = pleats(w, h, seed)
    return surface(x, y, z, uv=np.stack((x, y), axis=-1))


def wrap(s, m, w, h, coat=kapton, seed=3):
    s.add(pad(w, h, seed), m, coat)
    box(s, m @ T(0.0, 0.0, -0.013), w, h, 0.033, honey if coat is kapton else iron)
    yoke = gilt if coat is kapton else satin
    for side in (-1, 1):
        box(s, m @ T(side * (w - 0.027) * 0.5, 0.0, 0.009), 0.029, h, 0.013, yoke)
        box(s, m @ T(0.0, side * (h - 0.027) * 0.5, 0.009), w, 0.029, 0.013, yoke)
