"""AURORA. Small-scale hardware, materials and shared vehicle datums.

All lengths are in metres. The rigid service bus is the origin. Its two array
spindles are parallel to X. The face carrying the mast points towards +Z.
"""

from form import *
from aero_skin import frame3, polar, mark, tube_curve
from alps_panels import rounded_uv


def finish(code, metal=0.67, rough=0.34, layer=402, p1=0.0, p2=0.0, light=0.0):
    return mat(code, metal, rough, light, 0.0, layer, p1, p2)


composite = finish("171d2d", 0.347, 0.361, 403)
dark = finish("090d17", 0.111, 0.677)
coating = finish("101727", 0.337, 0.383)
liner = finish("434d57", 0.781, 0.341)
iridium = finish("b8c2c9", 0.937, 0.193, p1=1.0)
silver = finish("a1aab3", 0.873, 0.292, p1=1.0)
brushed = finish("d4d7d9", 0.813, 0.266, p1=1.0)
copper = finish("c87747", 0.793, 0.307)
gilding = finish("e5ab4f", 0.867, 0.257, p1=1.0)
brass = finish("b4813e", 0.816, 0.343, p1=1.0)
ceramic = finish("dddedb", 0.161, 0.377, p1=2.0)
glacier = finish("9aa7ad", 0.347, 0.421, p1=2.0)
blue = finish("173578", 0.281, 0.374)
trim = finish("eba71d", 0.477, 0.271)
black_foil = finish("333136", 0.717, 0.349, 401, 0.0)
silver_foil = finish("aea797", 0.886, 0.307, 401, 1.0)
gold_foil = finish("d5922c", 0.837, 0.281, 401, 2.0)
chromate = finish("7c5631", 0.81, 0.273, 401, 3.0)
plate = finish("efece2", 0.291, 0.314, 404, 0.0)
porcelain = finish("43557c", 0.761, 0.237, 404, 1.0)
quartz = finish("16304e", 0.837, 0.121, 405, 0.0)
green = finish("37f9b9", 0.247, 0.197, 406, 0.0, light=2.731)
orange = finish("ffa441", 0.173, 0.172, 406, 1.0, light=3.41)
radiator = finish("ced4d9", 0.49, 0.332, 409)
badge = finish("113681", 0.293, 0.349, 411, light=0.021)
ink = finish("11234a", 0.273, 0.431, 412)
whiteprint = finish("dcdfe7", 0.284, 0.387, 412)
saffron = finish("f2b83e", 0.461, 0.327, 412, light=0.063)
spectrum = finish("9f703b", 0.819, 0.263, 413)


def cap(s, m, r=0.012, surf=brushed, full=False):
    """Hex recesses cut into washer-backed screws facing local +Z."""
    t = v(m).reshape(-1, 4, 4) @ X(pi / 2.0) @ S(r)
    if full:
        s.add(drum(16, 0.011), t @ S(1.379, 0.193, 1.379), liner)
    s.add(drum(12, 0.13), t @ T(0.0, 0.121) @ S(1.0, 0.317, 1.0), surf)
    s.add(drum(6, 0.0), t @ T(0.0, 0.283) @ S(0.417, 0.047, 0.417), dark)


def circle(s, m, r, count, size=0.013, surf=brushed, full=False):
    cap(s, m @ X(pi / 2.0) @ polar(count, r) @ X(-pi / 2.0), size, surf, full)


def row(w, n):
    x = np.linspace(-0.5 * w, 0.5 * w, n)
    return series(np.stack((x, x * 0.0, x * 0.0), axis=-1))


def brace(s, m, a, b, w, d, surf=composite):
    s.add(cube(0.0), m @ bar(a, b, w, d), surf)


def strut(s, m, a, b, r, surf=composite, sub=12):
    s.add(drum(sub, 0.0), m @ bar(a, b, r), surf)


def gland(s, m, r=0.037):
    base = m @ X(pi / 2.0) @ S(r)
    for h, w, d, coat, n in [
        (0.0, 1.41, 0.2, liner, 16),
        (0.179, 1.117, 0.261, iridium, 6),
        (0.337, 1.0, 0.131, dark, 16),
        (0.497, 1.061, 0.193, brass, 16),
        (0.687, 0.917, 0.173, brushed, 12),
        (0.766, 0.691, 0.104, coating, 12),
    ]:
        s.add(drum(n, 0.017), base @ T(0.0, h) @ S(w, d, w), coat)


def harness(s, m, points, r=0.014, surf=coating, clips=3, ends=True):
    # The radius is real cable insulation. Collars are perpendicular to
    # the local path and sit directly on it, including on tight bends.
    p = tube_curve(points)
    s.add(ribbon(p, r, 10), m, surf)
    terminals = []
    if ends:
        for i, j in [(0, 1), (-1, -2)]:
            q = p[i]
            d = unit(p[j] - p[i]) * r
            s.add(drum(11, 0.013), m @ bar(q, q + d * 1.67, r * 1.613), brass)
            s.add(drum(14, 0.014), m @ bar(q + d * 1.63, q + d * 3.137, r * 1.287), silver)
    for i in np.linspace(1, len(p) - 2, clips + 2, dtype=int)[1:-1]:
        t = unit(p[i + 1] - p[i - 1]) * r * 0.447
        terminals.append(bar(p[i] - t, p[i] + t, r * 1.136))
    if terminals:
        g = v(m).reshape(-1, 4, 4)[:, None] @ v(terminals)[None]
        s.add(drum(10, 0.014), g.reshape(-1, 4, 4), ceramic)


def insignia(s, m, w, h):
    u, vv = rounded_uv(0.022, 0.032, 20, 16, 5)
    obj = surface((u - 0.5) * w, (vv - 0.5) * h, u * 0.0, uv=np.stack((u, vv), axis=-1))
    s.add(obj, m, badge)
