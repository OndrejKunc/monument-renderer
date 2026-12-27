"""Machined finishes and fittings for the exposure room and packaged die.

Local units in the machine are decimetres. The interposer detail is photographed
separately at ten times magnification. Bolts and scales are true solids.
"""

from form import *
from typefoundry import legend


def finish(code, metal, rough, treatment=0, grain=1.0, light=0.0):
    return mat(code, metal, rough, light, 0.0, 204, treatment, grain)


# Treatment 1 is turned, 2 is ground, 3 is glazed alumina, 4 is satin bead
# blast, 5 is polymer and 6 is woven hose. Metallic roughness stays high on
# aluminium except for the two polished chamfers on an edge.
tin = finish("b0b4b6", 0.79, 0.335, 1)
bright = finish("e2dfd8", 0.974, 0.142, 1)
gunmetal = finish("515962", 0.91, 0.261, 1)
tungsten = finish("292b2e", 0.816, 0.331, 1)
goldplate = finish("f2b352", 0.94, 0.214, 1)
copperplate = finish("dc8451", 0.912, 0.22, 1)
brassplate = finish("d8ac6a", 0.91, 0.277, 1)
rail = finish("81878d", 0.87, 0.226, 2)
extruded = finish("92a1ad", 0.815, 0.326, 2)
hardcoat = finish("2a3949", 0.639, 0.399, 4)
slate = finish("434f57", 0.749, 0.354, 4)
argent = finish("b8bdbd", 0.627, 0.331, 4)
porcelain = finish("d2d3cb", 0.086, 0.306, 3)
porcelain_blue = finish("29457a", 0.291, 0.239, 3)
nitrile = finish("0b0f12", 0.108, 0.571, 5)
ebony = finish("14191e", 0.403, 0.466, 4)
silica_braid = finish("484d52", 0.53, 0.441, 6)
orange = finish("f38129", 0.086, 0.327, 5)
ink = finish("101e28", 0.187, 0.514, 4)
enamel = finish("e8e4da", 0.146, 0.436, 4)
amber_pin = lit("ffac41", 6.3)
blue_pin = lit("73c7ff", 6.7)
white_strip = lit("e4f0ff", 2.76)
black_glass = mat("111724", 0.77, 0.172, 0.0, 0.0, 205)
ar_glass = mat("5944aa", 0.68, 0.125, 0.0, 0.0, 205, 1)
exposure = mat("7964fc", 0.623, 0.147, 0.0, 0.0, 205, 2)


def textplate(s, word, center, width, height, paint=ink, rot=I, depth=0.00063, space=0.136):
    obj, w = legend(word, space, 790, "BarlowCondensed-ExtraBold")
    h = float(np.ptp(obj.data[:, 1]))
    s.add(obj, T(center) @ rot @ S(width / w, height / h, depth), paint)


@lru_cache(120)
def turned(ri, ro, h, bev, n):
    b = min(h * 0.44, 0.205 * (ro - ri), bev)
    q = [(ro - b, -h * 0.5), (ro, -h * 0.5 + b), (ro, h * 0.5 - b), (ro - b, h * 0.5)]
    if ri > 0.0:
        return lathe(
            [
                (ri + b, -h * 0.5),
                *q,
                (ri + b, h * 0.5),
                (ri, h * 0.5 - b),
                (ri, -h * 0.5 + b),
                (ri + b, -h * 0.5),
            ],
            n,
        )
    return lathe([(0.0, -h * 0.5), *q, (0.0, h * 0.5)], n)


def trim(s, y, inner, outer, height, paint, edge=0.0019, n=168, base=I):
    """Concentric ring with equal physical chamfers on the four lips."""
    s.add(turned(inner, outer, height, edge, n), base @ T(0.0, y), paint)


def polar(n, r, y, offset=0.0, sweep=tau):
    # Local +Z points away from the turntable.
    a = offset + np.arange(n) * (sweep / n)
    return series(np.stack((r * np.sin(a), np.full(n, y), r * np.cos(a)), axis=1), yaw=a)


def screws(s, poses, r, paint=bright, inset=ebony, n=24):
    """Counterbore, bevelled shoulder, hexagonal keyway and blind bottom.
    Local origin is the support plane, +Y points out.
    """
    base = v(poses).reshape(-1, 4, 4) @ S(r)
    s.add(drum(n, 0.051), base @ T(0.0, 0.011) @ S(1.397, 0.062, 1.397), inset)
    s.add(turned(1.117, 1.299, 0.097, 0.022, n), base @ T(0.0, 0.079), gunmetal)
    s.add(turned(0.451, 1.0, 0.303, 0.079, n), base @ T(0.0, 0.179), paint)
    s.add(drum(6, 0.037), base @ T(0.0, 0.216) @ S(0.579, 0.241, 0.579), nitrile)


def arc(s, base, y, ri, ro, start, end, h, paint, sub=48):
    obj = arch(ri, ro, h, pi * 0.5 - end, pi * 0.5 - start, sub)
    s.add(obj, base @ T(0.0, y) @ X(pi * 0.5), paint)


def indicator(s, base, r, height=0.006, paint=blue_pin):
    s.add(turned(0.78, 1.24, 0.47, 0.088, 28), base @ S(r, height * 2.0, r), bright)
    s.add(drum(28, 0.086), base @ S(0.795 * r, height, 0.795 * r), paint)


def conduit(s, points, r, coat=silica_braid):
    # Centripetal sampling lengthens the bend at a connector, so a hose
    # never folds back through its ferrule even on the short branch runs.
    from scipy.interpolate import CubicSpline

    a = v(points)
    u = np.r_[0, np.cumsum(np.linalg.norm(np.diff(a, axis=0), axis=-1) ** 0.5)]
    p = CubicSpline(u, a, bc_type="natural")(np.linspace(0, u[-1], len(points) * 9))
    s.pipe(p, r, coat, 16)
    for end, other in ((a[0], p[1]), (a[-1], p[-2])):
        d = unit(other - end)
        for start, width, k, paint in [
            (0.0, 1.4, 1.61, gunmetal),
            (0.83, 1.52, 1.331, tin),
            (1.251, 0.41, 1.42, bright),
            (2.38, 0.563, 1.169, nitrile),
        ]:
            s.link(end + r * d * start, end + r * d * (start + width), k * r, paint, n=24)
