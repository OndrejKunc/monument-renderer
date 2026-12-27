"""Extravehicular pressure garment. All pattern and hardware dimensions in metres.

The pattern room works in cut length, not normalised texture coordinates.
The same coordinate system carries the geometry, lockstitches and weave.
"""

from form import *
from scipy.interpolate import CubicSpline, PchipInterpolator
from seam_cut import Dress, Cloth, bell, roll, welt, f, pair, grid, binding, threadway, smoothn


# Compact material families. The geometric folds carry most of the contrast.
def fabric(tint, kind=520, rough=0.723, pitch=0.000412, finish=0.5):
    return mat(tint, 0.0, rough, 0.0, 0.057, kind, pitch, finish)


THERMAL = fabric("ebe8de")
PARCHMENT = fabric("d6d5cb")
CORDURA = fabric("e5e3d8", 521, 0.714, 0.000471, 0.65)
FLEX = fabric("969fa6", 520, 0.639, 0.000337)
BALLISTIC = fabric("26374d", 521, 0.651, 0.000544)
INK = fabric("101927", 521, 0.733, 0.000414)
AZURE = fabric("184993", 521, 0.607, 0.000389)
SNOW = fabric("f7f5eb", 521, 0.661, 0.000427)
PIPING = fabric("ece8db", 529, 0.579, 0.000117)
HEMP = fabric("a5a297", 529, 0.611, 0.000127)
REEF = fabric("173364", 529, 0.551, 0.000151)
GILT = fabric("daa959", 529, 0.513, 0.000107)
KEVLAR = fabric("616879", 522, 0.607, 0.001921, 0.64)
PAD = fabric("38424d", 522, 0.573, 0.002161, 0.57)
SILICONE = fabric("212733", 525, 0.533, 0.00111)
SEAL = fabric("10161c", 525, 0.567, 0.00111)
HALO = fabric("b5bab7", 525, 0.481, 0.00141)


def ceramic(tint, rough=0.32, metal=0.184):
    return mat(tint, metal, rough, 0.0, 0.043, 523)


def alloy(tint, rough=0.26, metal=0.922, finish=1.0):
    return mat(tint, metal, rough, 0.0, 0.062, 524, finish)


ENAMEL = ceramic("efece2")
PEARL = ceramic("dadfdc", 0.369, 0.216)
CERULEAN = ceramic("19438a", 0.279, 0.254)
NIGHT = ceramic("18283f", 0.374, 0.28)
DARK = alloy("333c4c", 0.386)
BRUSHED = alloy("bbc2c4", 0.371, 0.894, 0.43)
POLISHED = alloy("dbe0de", 0.199, 0.943, 0.426)
CHAMPAGNE = alloy("d4a25a", 0.284, 0.847, 0.627)
BRASS = alloy("a5753f", 0.309, 0.852, 0.764)
PLUG = alloy("747f8c", 0.321)
CLOSED = alloy("142131", 0.476, 0.793)
LENS = mat("112841", 0.73, 0.141, 0, 0.03, 523)
EMERALD = mat("6df6ce", 0.14, 0.242, 2.1, 0.0, 523)
AMBER = mat("ffae57", 0.19, 0.233, 1.71, 0.0, 523)
LINE = fabric("393f48", 531, 0.571, 0.004)
CABLE = fabric("d1c9b0", 531, 0.571, 0.004)


# Local XY design plane and +Z outwards, or tangent XZ plane and local +Y along a shaft.
def outside(p, normal, up=(0, 1, 0)):
    z = unit(v(normal))
    x = unit(np.cross(v(up), z))
    y = np.cross(z, x)
    m = T(p)
    m[:3, :3] = np.column_stack([x, y, z])
    return m


def along(p, axis, front=(0, 0, 1)):
    y = unit(v(axis))
    x = unit(np.cross(y, v(front)))
    z = np.cross(x, y)
    m = T(p)
    m[:3, :3] = np.column_stack([x, y, z])
    return m


def point(m, q):
    return np.asarray(q) @ m[:3, :3].T + m[:3, 3]


def distances(x):
    return np.r_[0.0, np.cumsum(np.linalg.norm(np.diff(x, axis=0), axis=-1))]


def signpow(x, a):
    return np.sign(x) * np.abs(x) ** a


def field(t, keys):
    return PchipInterpolator(*zip(*keys))(t)


def pipe(points, radius, n=8):
    return ribbon(points, radius, n)


def polyline(points, n=64):
    pts = v(points)
    seg = distances(pts)
    return CubicSpline(seg, pts)(np.linspace(0.0, seg[-1], n))


def stitch(d, cloth, u, w, tint=PIPING, raise_by=0.00043, size=0.00032, period=0.0031):
    p, n = cloth.sample(u, w, raise_by, True)
    d.add(tint, threadway(p, size, n, size * 0.83, period, 0.714))


def welt_line(d, cloth, u, w, tint=CORDURA, h=0.00037, r=0.001211):
    d.add(tint, binding(cloth.sample(u, w, h), r, 8))


def cap(d, cloth, tint):
    rim = cloth.p[-1, :-1]
    normal = unit(cloth.p[-1].mean(axis=0) - cloth.p[-2].mean(axis=0))
    k = np.arange(len(rim))
    points = np.r_[rim, rim.mean(axis=0)[None] + normal * 0.000391]
    idx = np.column_stack([k, np.roll(k, -1), 0 * k + len(rim)])
    d.add(tint, Shape(points, idx, np.tile(normal, (len(points), 1))))


def give(s, d, m=I):
    for surface, mesh in d.finish():
        s.add(mesh, m, surface)


# Turned parts about Y or Z. Profiles are physical radii, not stretched unit cylinders.
def turned(s, m, colour, curve, n=96):
    s.add(lathe(curve, n), m, colour)


def bezel(s, m, colour, r0, r1, h0, h1, e=0.00067, n=72):
    e = min(e, (h1 - h0) * 0.39, (r1 - r0) * 0.38)
    turned(
        s,
        m,
        colour,
        [
            (r0 + e, h0),
            (r1 - e, h0),
            (r1, h0 + e),
            (r1, h1 - e),
            (r1 - e, h1),
            (r0 + e, h1),
            (r0, h1 - e),
            (r0, h0 + e),
            (r0 + e, h0),
        ],
        n,
    )


def pin(s, m, colour, r, h, segments=32, e=0.089):
    s.add(drum(segments, e), m @ X(pi / 2) @ S(r, h, r), colour)


def stud(s, m, r=0.0025, coating=PLUG, slot=CLOSED):
    # A real hexagonal drive and inset seat with bevelled rim.
    pin(s, m, SEAL, 1.139 * r, 0.31 * r, 24)
    pin(s, m @ T(z=0.217 * r), coating, r, 0.441 * r, 30, 0.236)
    pin(s, m @ T(z=0.448 * r), slot, r * 0.449, 0.094 * r, 6, 0.086)


def disc(s, m, col, r, h, n=52):
    pin(s, m @ T(z=h * 0.5), col, r, h, n)


def rounded(points, r, n=5):
    """Round each corner of a strictly convex CCW contour in the XY plane."""
    p = v(points)
    prev = unit(np.roll(p, 1, axis=0) - p)
    nxt = unit(np.roll(p, -1, axis=0) - p)
    theta = np.arccos(np.clip(np.einsum("ij,ij->i", prev, nxt), -0.999, 0.999)) * 0.5
    radii = np.broadcast_to(np.asarray(r), theta.shape)
    c = p + unit(prev + nxt) * (radii / np.sin(theta))[:, None]
    a = np.arctan2(-prev[:, 0], prev[:, 1])  # normal on arrival, perpendicular to incoming edge
    a += pi
    b = a + (pi - 2 * theta)
    t = a[:, None] + (b - a)[:, None] * np.linspace(0, 1, n)
    k = pair(np.cos(t), np.sin(t))
    return c[:, None] + k * radii[:, None, None], k


@lru_cache(172)
def cover_mesh(coords, r, h, e, sub=6):
    p, k = rounded(np.asarray(coords).reshape(-1, 2), r, sub)
    p = p.reshape(-1, 2)
    k = k.reshape(-1, 2)
    e = min(e, 0.436 * h, 0.87 * r)

    # Continuous bevel with common corner normals. Extend to planar end caps.
    def row(offset, z):
        return np.c_[p + k * offset, np.full(len(k), z)]

    profile = np.array(
        [
            [-e, 0.0],
            [-e * 0.293, e * 0.293],
            [0.0, e],
            [0.0, h - e],
            [-e * 0.293, h - e * 0.293],
            [-e, h],
        ]
    )
    normal = np.array(
        [[0.0, -1.0], [0.707, -0.707], [1.0, 0.0], [1.0, 0.0], [0.707, 0.707], [0.0, 1.0]]
    )
    positions = np.array([row(dr, z) for dr, z in profile])
    normals = np.array([np.c_[k * scale, np.full(len(k), nz)] for scale, nz in normal])
    sleeve = Shape(positions, gridcols(len(p), len(profile), True), normals)
    i = np.arange(1, len(p) - 1)
    ids = np.column_stack([0 * i, i, i + 1])
    flat = np.tile(v([0.0, 0.0, 1.0]), (len(k), 1))
    return join(sleeve, Shape(positions[-1], ids, flat), Shape(positions[0], ids[:, ::-1], -flat))


def cover(s, m, colour, points, h, r=0.004, e=0.00124, sub=6):
    s.add(cover_mesh(tuple(np.asarray(points).reshape(-1)), r, h, e, sub), m, colour)


def tile(s, m, colour, w, h, t, r=0.003, e=0.00081, sub=5):
    x = w * 0.5
    y = h * 0.5
    cover(s, m, colour, [(-x, -y), (x, -y), (x, y), (-x, y)], t, min(r, min(x, y) * 0.916), e, sub)
