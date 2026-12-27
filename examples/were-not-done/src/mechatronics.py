"""Milled housings and flexures used both on an inspection line and during assembly.
In the workshop detail rigs a model unit is 100 mm.
"""

from instrument import *
from scipy.interpolate import PchipInterpolator, CubicSpline

porcelain = mat("efece2", 0.287, 0.278, 0.0, 0.061, 380)
ceramic = mat("cbd1d3", 0.374, 0.283, 0.0, 0.043, 380)
cobalt = mat("0a3797", 0.51, 0.241, 0.0, 0.041, 380)
navy = mat("122b59", 0.57, 0.246, 0.0, 0.038, 380)
aluminium = mat("b7c1c8", 0.907, 0.271, 0.0, 0.08, 381)
titanium = mat("828c96", 0.854, 0.331, 0.0, 0.126, 381)
chrome = mat("c2cacf", 0.91, 0.176, 0.0, 0.068, 240)
rail = mat("687683", 0.847, 0.234, 0.0, 0.124, 240)
carbon = mat("212739", 0.43, 0.321, 0.0, 0.18, 382)
basalt = mat("141e27", 0.671, 0.262, 0.0, 0.097, 381)
rubber = mat("0d1218", 0.087, 0.531, 0.0, 0.147)
seal = mat("03080d", 0.13, 0.442, 0.0, 0.07)
signal = mat("e07c12", 0.35, 0.265, 0.0, 0.078, 380)
redlead = mat("c73b12", 0.036, 0.413, 0.0, 0.11)
gasket = mat("130908", 0.23, 0.311, 0.0, 0.12)
helium = mat("b4d2ec", 0.034, 0.112, 0.0, 0.0, 60, 1.31)
prism = mat("3d5267", 0.261, 0.186, 0.0, 0.0, 60, 0.496)
visual = mat("091d29", 0.17, 0.142, 0.0, 0.014, 59)
onblack = mat("08121d", 0.14, 0.132, 0.0, 0.03, 383)
matte = mat("101a20", 0.392, 0.426, 0.0, 0.11, 383)
bronzed = mat("e7a14f", 0.866, 0.269, 0.0, 0.084, 240)
lightgrey = mat("aeb4b6", 0.59, 0.398, 0.0, 0.219)
darkwire = mat("1e2931", 0.12, 0.353, 0.0, 0.126, 384)
twill = mat("636c73", 0.78, 0.31, 0.0, 0.131, 384)
iridium = mat("8d9ba4", 0.89, 0.279, 0.0, 0.077, 240)
darkblue = mat("1d4364", 0.374, 0.353, 0.0, 0.114)
tracer = mat("ffc24f", 0.0, 0.326, 0.0, 0.0, 385)
fibre = mat("64d3e2", 0.17, 0.24, 0, 0.0, 61, 1.23)
section = mat("68717a", 0.699, 0.39, 0.0, 0.19, 382)


def screw(s, mm, skin=steelblue, lod=0):
    """Countersunk socket heads facing forward."""
    mm = v(mm)
    s.add(drum(16 if lod else 24, 0.113), mm @ X(pi / 2) @ S(1.0, 0.51, 1.0), skin)
    s.add(drum(6, 0), mm @ T(z=0.256) @ X(pi / 2) @ S(0.473, 0.038, 0.473), seal)
    if not lod:
        s.add(wheel(0.799, 32), mm @ T(z=-0.081) @ X(pi / 2) @ S(1.151, 0.321, 1.151), rubber)
        s.add(rim(0.064, 24, 7), mm @ T(z=0.168) @ X(pi / 2) @ S(0.935), skin)


def wires(s, path, r, skin=darkwire, n=39, sides=10, phase=None):
    """Route a loom using a cubic centerline and parallel-transported cross section."""
    a = v(path)
    d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(a, axis=0), axis=-1))]
    curve = CubicSpline(d, a, bc_type="natural")
    u = np.linspace(0, d[-1], n)
    path = curve(u)
    cord = ribbon(path, r, sides)
    arc = np.r_[0, np.cumsum(np.linalg.norm(np.diff(path, axis=0), axis=-1))]
    cord.data[:, 6] = np.repeat(arc, sides)
    cord.data[:, 7] = np.tile(np.arange(sides) / sides, n)
    s.add(cord, I, skin, extra=phase)


def profile(vals):
    p = np.asarray(vals)
    return PchipInterpolator(p[:, 0], p[:, 1:], extrapolate=True)


def station(f, a, y, e=0):
    """Superellipse lofts. y is real, a the polar angle, e an inset."""
    a, y, e = np.broadcast_arrays(a, y, e)
    x, z, d, n = np.moveaxis(f(y), -1, 0)
    sn = np.sin(a)
    cs = np.cos(a)
    k = (np.abs(sn) ** n + np.abs(cs) ** n) ** (-1 / n)
    return np.stack((sn * (x + e) * k, y, d + cs * (z + e) * k), axis=-1)


def orient(f, a, y, e=0.0):
    a, y = np.asarray(a), np.asarray(y)
    at = station(f, a, y, e)
    dx = station(f, a + 0.0008, y, e) - station(f, a - 0.0008, y, e)
    dy = station(f, a, y + 0.0008, e) - station(f, a, y - 0.0008, e)
    fw = unit(np.cross(dx, dy))
    x = unit(dx)
    m = np.empty(at.shape[:-1] + (4, 4), "f")
    m[..., :, :] = I
    m[..., :3, 3] = at
    m[..., :3, 0] = x
    m[..., :3, 1] = np.cross(fw, x)
    m[..., :3, 2] = fw
    return m


def segment(n, fd):
    if not fd:
        return np.linspace(0.0, 1.0, n + 1)
    f = min(0.12, fd)
    return np.r_[
        0, 0.18 * f, 0.48 * f, np.linspace(f, 1.0 - f, n + 1), 1.0 - 0.48 * f, 1.0 - 0.18 * f, 1.0
    ]


def skin(f, arc, span, offset=0.0, n=80, h=27, edge=0.016, wide=1.0):
    """True rolled lips, with 4 extra rows controlling edge curvature and light traps."""
    a, b = arc
    low, high = span
    ext = lambda g, x: g(x) if callable(g) else g
    dx = abs(ext(a, 0.5) - ext(b, 0.5)) * wide
    start = ext(a, 0.5)
    dy = abs(ext(high, start) - ext(low, start))
    u, w = np.meshgrid(segment(n, edge / max(0.021, dx)), segment(h, edge / max(0.021, dy)))
    ax = mix(ext(a, w), ext(b, w), u)
    y = mix(ext(low, ax), ext(high, ax), w)
    inset = offset
    if edge:
        d = np.minimum(np.minimum(u, 1.0 - u) * dx, np.minimum(w, 1.0 - w) * dy)
        fraction = np.minimum(d / edge, 1.0)
        bevel = 1.0 - np.sqrt(np.clip(1.0 - (1.0 - fraction) ** 2, 0.0, 1.0))
        inset = inset - bevel * edge
    p = station(f, ax, y, inset)
    obj = Shape(p, gridcols(p.shape[1], p.shape[0]), uv=np.stack((u, w), axis=-1))
    # Remove diagonal bias from anisotropic bevel topology.
    dv, du = np.gradient(p, axis=(0, 1))
    obj.data[:, 3:6] = unit(np.cross(du, dv)).reshape(-1, 3)
    if edge:
        obj.data[:, 8] = (0.52 + 0.48 * np.sqrt(fraction)).ravel()
    return obj


def service(s, m, r=0.331, lod=0, skin=cobalt, lit=helium):
    """Removable wave gear pack, face out along z. Local depth −.155 to +.25 r."""
    g = s.parent
    s.under(s.group(m @ S(r)))
    n = 48 if lod else 96
    disc(s, 1.0, -0.029, 0.25, basalt, n)
    tube(s, 0.973, 0.13, 0.106, 0.08, titanium, n)
    tube(s, 0.931, 0.071, 0.145, 0.05, iridium, n)
    disc(s, 0.811, 0.161, 0.112, skin, n)
    edge(s, 0.806, 0.021, 0.205, lit, n)
    if not lod:
        edge(s, 0.984, 0.019, 0.079, chrome, n)
        tube(s, 0.74, 0.012, 0.218, 0.019, aluminium, n)
        tube(s, 0.553, 0.118, 0.218, 0.021, basalt, n)
        tube(s, 0.482, 0.017, 0.237, 0.019, chrome, n)
        s.add(cube(0), array(96, 0, 0.613, 0.221) @ S(0.018, 0.049, 0.008), aluminium)
        screw(s, array(6, 0, 0.894, 0.155, phase=0.5) @ S(0.051), steelblue)
        screw(s, array(3, 0, 0.346, 0.223) @ S(0.052), iridium)
    disc(s, 0.29, 0.221, 0.044, brass if not lod else titanium, 32)
    disc(s, 0.196, 0.243, 0.023, basalt, 32)
    tube(s, 0.121, 0.046, 0.255, 0.01, lit, 40)
    s.under(g)


def engrave(s, f, a, y, word, width, material=basalt, off=0.006, spacing=0.102):
    """Wrap raised transfer, in radians of housing angle, onto the actual surface."""
    from typefoundry import legend

    obj, w = legend(word, spacing, 700, "BarlowCondensed-Bold")
    x, dy, z = obj.data[:, :3].T
    aa = a + x * width / w
    yy = y + dy * width / w
    pp = station(f, aa, yy, off + 0.002 * z)
    normals = orient(f, aa, yy, off)[..., :3, 2]
    s.add(Shape(pp, obj.indices, normals), I, material)


def serial(s, f, x, y, width, offset=0.003, seed=5):
    """Etched machine identification, asymmetrical double stop on the right."""
    rnd = np.random.default_rng(seed)
    q = 0
    stripes = []
    for i in range(24):
        t = rnd.uniform(0.311, 1.49)
        a = x + width * (q / 41.0 - 0.5)
        stripes.append(orient(f, a, y, offset) @ S(t * width / 41.0, width * 0.137, 0.001))
        q += t + 0.943
    s.add(cube(0), v(stripes), basalt)
