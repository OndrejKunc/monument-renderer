"""Shared machinery and thermal finishes for an original European lifting body.

Lengths are metres. Thermal meshes carry an independent two-dimensional chart
in physical units. Directional marks, blankets, tiles and stitching keep their
size when the vehicle changes attitude or the camera changes scale.
"""

from form import *
from alps_panels import patch, pane, combine, rounded_uv
from typefoundry import legend
from scipy.interpolate import PchipInterpolator, CubicSpline


def thermal(code, layer, metal, rough, x, y, emit=0.0):
    return mat(code, metal, rough, emit, 0.0, layer, x, y)


# AF-RSI blanket, tougher white tile, black reusable tile and the RCC leading lip.
blanket = thermal("dddcd5", 330, 0.066, 0.619, 0.572, 0.458)
cowl = thermal("e1e2dd", 330, 0.081, 0.604, 0.431, 0.384)
shingle = thermal("dadbd6", 331, 0.093, 0.526, 0.202, 0.191)
belly = thermal("25282d", 331, 0.213, 0.496, 0.158, 0.147)
flap = thermal("25272d", 331, 0.219, 0.497, 0.151, 0.148)
carbon = thermal("292c31", 332, 0.29, 0.437, 0.461, 0.89)
edgecap = thermal("181d25", 332, 0.277, 0.454, 0.287, 0.87)
window = mat("061322", 0.67, 0.164, 0.0, 0.0, 333, 0.0)
outer = mat("061328", 0.62, 0.147, 0.0, 0.0, 333, 1.0)
foil = mat("b69254", 0.78, 0.321, 0.0, 0.0, 339)
silverfoil = mat("a9a9a5", 0.84, 0.337, 0.0, 0.0, 339, 1.0)


def ink(code, finish=0.0, light=0.0, metal=0.157):
    return mat(code, metal, 0.391, light, 0.0, 334, finish)


def metal(code, rough=0.339, metal=0.812, mode=0.0, scale=1.0):
    return mat(code, metal, rough, 0.0, 0.0, 335, mode, scale)


titanium = metal("818689", 0.291, 0.936)
nickel = metal("b6bdc2", 0.244, 0.847)
polish = metal("dcdad8", 0.146, 0.969, 1.0)
steelblue = metal("495463", 0.371, 0.778)
graphite = metal("29323a", 0.429, 0.614)
brushed = metal("8c9da7", 0.294, 0.814, 1.0)
copper = metal("ba693d", 0.264, 0.913)
brassy = metal("d9af66", 0.231, 0.861)
heatsteel = metal("6c6057", 0.333, 0.899, 2.0)
ceramic = metal("d9dbdc", 0.328, 0.137)
seal = metal("0a1018", 0.524, 0.13, 3.0)
capsule = metal("454b4d", 0.386, 0.527)
rubber = mat("14161a", 0.061, 0.613, 0.0, 0.0, 336)
bell = mat("484342", 0.841, 0.344, 0.0, 0.0, 337)
liner = mat("3d3836", 0.79, 0.357, 0.0, 0.0, 337, 1)
orange = ink("ee6722", light=0.037)
redmark = ink("a62d20", light=0.016)
naval = ink("0f336f", 2.0, 0.018)
naval_dark = ink("0e2347", 2.0, 0.012)
lettering = ink("101d33", 1.0)
paleprint = ink("dde4e3", 1.0, 0.017)
yellow = ink("eca52a", 1.0, 0.067)
dorado = ink("f6bd39", 1.0, 0.277, 0.369)
euro = ink("123575", 3.0, 0.018)
shadow = mat("080d17", 0.333, 0.446, 0.0, 0.04)
beacon = mat("ff4e28", 0.117, 0.337, 4.41, 0.0, 338, 1.0)
port = mat("ff2c18", 0.196, 0.244, 4.31, 0.0, 338)
starboard = mat("4effa1", 0.176, 0.273, 4.18, 0.0, 338)
running = mat("9fcfff", 0.243, 0.209, 4.7, 0.0, 338, 0.0)
flood = mat("d4e4ff", 0.27, 0.316, 4.1, 0.0, 338, 2.0)
DECK = -3.181


def quint(q):
    t = sat(q)
    return t**3 * (10.0 - 15.0 * t + 6.0 * t * t)


def hinge(a, b, q):
    """Rigid rotation about a measured 3-D hinge line."""
    direction = unit(v(b) - v(a))
    x, y, z = direction
    cross = v([[0, -z, y], [z, 0, -x], [-y, x, 0]])
    turn = I.copy()
    turn[:3, :3] += cross * sin(q) + (cross @ cross) * (1.0 - cos(q))
    return T(a) @ turn @ T(-v(a))


def frame3(center, normal, right=(1.0, 0.0, 0.0)):
    z = unit(v(normal))
    x = unit(v(right) - z * np.dot(z, v(right)))
    y = np.cross(z, x)
    pose = T(center)
    pose[:3, :3] = np.column_stack([x, y, z])
    return pose


def tangent(fn, x, y, standoff=0.0, back=1.0):
    p = fn(x, y)
    a = unit(fn(x + 0.0005, y) - fn(x - 0.0005, y))
    b = unit(fn(x, y + 0.0005) - fn(x, y - 0.0005))
    n = unit(np.cross(a, b)) * back
    return frame3(p + n * standoff, n, a)


def chain(q):
    p = v(q)
    return v(np.r_[0.0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=-1))])


def grid_chart(points):
    # Centre-line lengths for seam charts. This keeps corresponding rows on
    # either side in register even where the outer and inner radii diverge.
    h, w = points.shape[:2]
    dx = chain(points[h // 2])
    dy = chain(points[:, w // 2])
    return dx[None, :], dy[:, None]


def tube_curve(points, count=6):
    pts = v(points)
    dx = np.linalg.norm(np.diff(pts, axis=0), axis=1)
    t = np.r_[0.0, np.cumsum(np.sqrt(dx))]
    return CubicSpline(t, pts, bc_type="natural")(np.linspace(0.0, t[-1], len(points) * count))


def hose(s, pts, radius, surf=graphite, cap=nickel, sides=12, ports=True):
    points = tube_curve(pts)
    s.pipe(points, radius, surf, sides)
    if ports:
        for i, j in [(0, 1), (-1, -2)]:
            p = points[i]
            q = unit(points[j] - p) * radius
            s.link(p, p + q * 1.73, radius * 1.419, cap, n=16)
            s.link(p + q * 1.7, p + q * 2.7, radius * 1.211, brassy, n=12)
            s.link(p + q * 1.26, p + q * 1.39, radius * 1.57, graphite, n=12)


def polar(n, r, h=0.0, start=0.0):
    a = tau * np.arange(n) / n + start
    return series(np.stack((r * np.sin(a), a * 0.0 + h, r * np.cos(a)), axis=1), yaw=a)


def screw(s, poses, r, coat=titanium, sides=12):
    """Flush cap screw. Local +Z points away from the material."""
    p = v(poses).reshape(-1, 4, 4) @ X(pi / 2.0) @ S(r)
    s.add(drum(sides, 0.02), p @ S(1.093, 0.124, 1.093), seal)
    s.add(drum(sides, 0.093), p @ T(0.0, 0.092) @ S(0.909, 0.169, 0.909), coat)
    s.add(drum(6, 0.0), p @ T(0.0, 0.178) @ S(0.371, 0.047, 0.371), shadow)


def ringbolts(s, base, r, count, head=0.017, coat=titanium):
    screw(s, base @ X(pi / 2) @ polar(count, r) @ X(-pi / 2), head, coat)


def mark(s, word, base, width, height, coat=lettering, space=0.117, depth=0.0016):
    obj, w = legend(word, space, 740, "BarlowCondensed-ExtraBold")
    h = float(np.ptp(obj.data[:, 1]))
    s.add(obj, base @ S(width / w, height / h, depth), coat)


@lru_cache(40)
def printmesh(word, space=0.103, size=0.087):
    import trimesh

    glyph, width = legend(word, space, 730, "BarlowCondensed-ExtraBold")
    f = glyph.indices[glyph.data[glyph.indices, 2].min(axis=1) > 0.0]
    p, idx = trimesh.remesh.subdivide_to_size(glyph.data[:, :3], f, max_edge=size, max_iter=6)
    return p[:, 0] / width, p[:, 1] / np.ptp(p[:, 1]), idx


def decal(s, word, fn, width, height, coat=lettering, space=0.099):
    """Paint the letters into the actual curved surface chart."""
    x, y, idx = printmesh(word, space)
    p = fn(x * width, y * height)
    s.add(Shape(p, idx), I, coat)


@lru_cache(8)
def oval(rx, ry, nx=5, ny=5):
    u, w = rounded_uv(rx, ry, nx, ny, 6)
    return u - 0.5, w - 0.5


def trace(points):
    p = v(points)
    return np.concatenate([p[0], p[1:, -1], p[-1, -2::-1], p[-2::-1, 0]])


def flagshape(s, fn, w, h, r=0.03, coat=euro):
    x, y = rounded_uv(r, r, 28, 21, 5)
    pts = fn((x - 0.5) * w, (y - 0.5) * h)
    s.add(patch(pts, x, y), I, coat)
