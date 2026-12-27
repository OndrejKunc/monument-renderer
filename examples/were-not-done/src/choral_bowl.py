"""One continuous stadium envelope, in metres.

The four stands and four rounded corners have independent lengths. Seat
counts follow their arc lengths. Aisles remain on the same rays at every
height, including in the transitions between the straight and curved rows.
"""

from form import *
from dataclasses import dataclass
from abbey_detail import dress, rods, place

CONCRETE = mat("8c8f97", 0.043, 0.741, 0.0, 0.133, 354)
FACIA = mat("4a596d", 0.533, 0.41, 0.0, 0.097, 354, 1.0)
CABLE = mat("2b3441", 0.751, 0.397, 0.0, 0.071, 354, 1.0)
STEEL = mat("a9adad", 0.673, 0.297, 0.0, 0.071, 354, 1.0)
SHADOW = mat("131d28", 0.117, 0.737, 0.0, 0.143, 354, 2.0)
LEDGE = mat("e4d7b1", 0.143, 0.517, 0.0, 0.047, 354, 3.0)
PAINT = mat("1b3562", 0.057, 0.623, 0.0, 0.071, 354, 4.0)
ENTRY = mat("9ffbdb", 0.093, 0.361, 1.774, 0.031, 355, 1.0)
CORNICE = mat("ffb647", 0.337, 0.383, 0.0, 0.047, 355, 2.0)
RIBBON = mat("3368e3", 0.047, 0.481, 0.0, 0.031, 355, 3.0)
DIODE = mat("ffba67", 0.117, 0.277, 0.0, 0.031, 355, 4.0)
TUBE = mat("acd3ff", 0.211, 0.361, 0.0, 0.077, 355, 5.0)
WINDOW = mat("112033", 0.641, 0.333, 0.0, 0.077, 355, 6.0)
FLOOD = mat("eef4ff", 0.193, 0.274, 0.0, 0.047, 355, 7.0)


@dataclass(frozen=True)
class Stand:
    upper: bool
    first: float
    start: float
    count: int
    pitch: float
    rise: float
    curve: float

    def r(self, row):
        return self.first + row * self.pitch

    def y(self, row):
        return self.start + row * (self.rise + self.curve * row)

    @property
    def end(self):
        return self.r(self.count)


LOWER = Stand(False, 27.817, 0.849, 27, 0.823, 0.317, 0.002031)
UPPER = Stand(True, 50.413, 15.137, 36, 0.807, 0.457, 0.001143)
STANDS = (LOWER, UPPER)
BLOCKS = 32


def loop(u, r, y=0.0):
    """Map normalized architectural stations to position and outward normal."""
    t = np.mod(np.asarray(u), 1.0)
    a = 8.0 - np.abs(np.mod(t * 32.0, 16.0) - 8.0)
    sn = np.where(t > 0.5, -1.0, 1.0)
    cs = np.where((t > 0.25) & (t < 0.75), -1.0, 1.0)
    theta = np.clip((a - 3.0) * pi / 8.0, 0.0, pi / 2.0)
    nx, nz = sn * np.sin(theta), cs * np.cos(theta)
    x = sn * np.minimum(a * (44.0 / 3.0), 44.0) + nx * r
    z = cs * np.minimum((8.0 - a) * 17.0, 17.0) + nz * r
    return np.stack(np.broadcast_arrays(x, y, z), axis=-1), np.arctan2(nx, nz)


def stations(u, r, y=0.0):
    p, a = loop(u, r, y)
    p, a = p.reshape(-1, 3), np.broadcast_to(a, p.shape[:-1]).reshape(-1)
    return series(p, 1.0, a)


def ring(shape, r, y=0.0, n=32, phase=0.0):
    """Compact placement helper for instances around the stadium."""
    return stations((np.arange(n) + phase) / n, r, y) @ shape


def sweep(profile, n=512, crisp=True):
    # All arrises are mitred, including the corners of railings and lights.
    u = np.linspace(0.0, 1.0, n + 1)
    r, y = v(profile).T
    p, _ = loop(u[None, :], r[:, None], y[:, None])
    if not crisp:
        return Shape(p, gridcols(n + 1, len(r)))
    pts = np.stack([p[:-1, :-1], p[:-1, 1:], p[1:, 1:], p[1:, :-1]], axis=2)
    tri = np.arange(0, pts.size // 3, 4)[:, None] + np.array([0.0, 1.0, 2.0, 0.0, 2.0, 3.0])
    return Shape(pts, tri)


def band(s, r, y, w, h, coat, n=256):
    t = 0.5 * w
    d = 0.5 * h
    profile = [(r - t, y + d), (r + t, y + d), (r + t, y - d), (r - t, y - d), (r - t, y + d)]
    s.add(sweep(profile, n), I, coat)


def panel_strip(s, r, y, h, paint, sections, n=8):
    # A sequence of glazed bays or inset lights, following the arc itself.
    q = (np.arange(sections)[:, None] + np.linspace(0.027, 0.973, n + 1)[None]) / sections
    a, _ = loop(q, r, y - h * 0.5)
    b = a + v([0.0, h, 0.0])
    t = np.stack([a[:, :-1], a[:, 1:], b[:, 1:], b[:, :-1]], axis=2)
    tri = np.arange(0, t.size // 3, 4)[:, None] + np.array([0, 1, 2, 0, 2, 3])
    s.add(Shape(t, tri), I, paint)


def steps(s, tier):
    # A tread per row. The passage through the middle of each block has
    # twice as many steps at half the height and an individual nosing.
    points = []
    for i in range(tier.count):
        points.extend([(tier.r(i), tier.y(i)), (tier.r(i + 1), tier.y(i))])
    s.add(sweep(points, 352), I, CONCRETE)
    r = tier.first
    y = tier.start
    band(s, r - 0.091, y - 0.571, 0.297, 1.213, FACIA)
    band(s, r - 0.313, y - 0.173, 0.117, 0.053, CORNICE)
    band(s, r - 0.313, y - 0.74, 0.117, 0.069, RIBBON)
    band(s, r - 0.273, y - 0.43, 0.143, 0.393, PAINT)
    # Continuous rail and stepped braces behind it.
    band(s, r - 0.17, y + 0.863, 0.057, 0.067, STEEL)
    band(s, r - 0.17, y + 0.397, 0.037, 0.041, CABLE)
    m = ring(I, r - 0.17, y, 320)
    dress(s, m, (0.0, 0.413, 0.0), (0.059, 0.853, 0.059), CABLE)
    # Floor-mounted lighting on the near side of the upper tiers.
    up = ring(I, r - 0.37, y - 0.917, 128, 0.5)
    dress(s, up, (0.0, 0.0, 0.0), (0.527, 0.151, 0.277), FACIA, 0.031)
    dress(s, up, (0.0, -0.071, -0.081), (0.479, 0.043, 0.181), DIODE)
    u = np.arange(BLOCKS) / BLOCKS
    yy = tier.y(np.arange(tier.count))
    rr = tier.r(np.arange(tier.count))
    diff = tier.y(np.arange(tier.count) + 1) - yy
    y1 = np.repeat(yy, BLOCKS)
    r1 = np.repeat(rr, BLOCKS)
    hs = np.repeat(diff, BLOCKS)
    m = stations(np.tile(u, tier.count), r1, y1)
    m[:, 1, 1] = hs
    dress(s, m, (0.0, 0.25, 0.739 * tier.pitch), (1.513, 0.51, 0.51 * tier.pitch), CONCRETE)
    dress(s, m, (0.0, 0.537, 0.511 * tier.pitch), (1.513, 0.071, 0.071), LEDGE)
    dress(s, m, (0.0, 0.031, 0.039), (1.517, 0.071, 0.079), LEDGE)
    lit = m.reshape(tier.count, BLOCKS, 4, 4)[::3].reshape(-1, 4, 4)
    for k in (-1, 1):
        dress(s, lit, (k * 0.631, 0.355, 0.477 * tier.pitch), (0.137, 0.111, 0.061), CORNICE)
    # Handrails have a break every five rows for lateral egress.
    bars = []
    legs = []
    for j in range(2, tier.count - 3, 5):
        h = tier.y(j)
        stages = stations(u, tier.r(j), h)
        legs.extend(stages)
        legs.extend(stations(u, tier.r(j + 3), tier.y(j + 3)))
        height = tier.y(j + 3) - h
        bars.extend(
            stages
            @ T(0.0, 0.791 + height * 0.5, tier.pitch * 1.5)
            @ X(-atan2(height, 3.0 * tier.pitch))
        )
    dress(s, v(legs), (0.0, 0.399, 0.0), (0.053, 0.791, 0.053), STEEL)
    dress(s, v(bars), (0.0, 0.0, 0.0), (0.063, 0.063, 2.973 if tier.upper else 2.757), STEEL)


def portals(s, tier):
    # Each vomitory has splayed wing walls, a dark soffit and a separate
    # emergency lamp above the head. Fans are excluded from this footprint.
    u = (np.arange(16) * 2.0 + 1.0) / BLOCKS
    start = 9 if tier.upper else 7
    end = start + 6
    m = stations(u, tier.r(start), tier.y(start))
    h = tier.y(end) - tier.y(start)
    d = tier.r(end) - tier.r(start)
    w = 3.271
    for side in (-1, 1):
        dress(s, m, (side * w * 0.5, h * 0.493, d * 0.47), (0.179, h + 0.141, d * 0.991), CONCRETE)
        dress(s, m, (side * w * 0.5, h * 0.837, 0.117), (0.287, h * 0.319, 0.337), FACIA)
        dress(s, m, (side * w * 0.5, h + 0.431, d * 0.5), (0.071, 0.873, 0.071), STEEL)
        dress(s, m, (side * w * 0.5, h + 0.853, d * 0.5), (0.073, 0.073, d), STEEL)
    dress(s, m, (0.0, h, d * 0.47), (w + 0.343, 0.257, d + 0.017), FACIA)
    dress(s, m, (0.0, h * 0.491, -0.057), (w - 0.171, h - 0.217, 0.051), SHADOW)
    dress(s, m, (0.0, h - 0.151, -0.053), (w + 0.311, 0.341, 0.293), PAINT)
    dress(s, m, (0.0, h - 0.13, -0.213), (0.719, 0.137, 0.063), ENTRY)
    dress(s, m, (0.0, h + 0.813, 0.0), (w, 0.061, 0.071), STEEL)
    dress(s, m, (0.0, h + 0.317, 0.0), (w, 0.049, 0.051), CABLE)
    for k in (-1, 0, 1):
        dress(s, m, (k * w * 0.47, h + 0.417, 0.0), (0.073, 0.791, 0.057), CABLE)


def boxes(s):
    # Glazed hospitality level between the two bowls.
    top = UPPER.start
    base = LOWER.y(LOWER.count - 1)
    radius = UPPER.first + 1.231
    band(s, radius + 0.267, (base + top) * 0.5, 0.51, top - base, SHADOW)
    band(s, radius - 1.0, base + 0.27, 2.41, 0.671, FACIA)
    band(s, radius - 1.0, base + 0.531, 2.71, 0.077, CORNICE)
    band(s, radius - 0.891, top - 1.071, 2.13, 0.263, FACIA)
    band(s, radius - 0.731, top - 1.217, 1.813, 0.049, TUBE)
    panel_strip(s, radius - 0.11, (top + base - 0.531) * 0.5, top - base - 1.921, WINDOW, 192)
    m = ring(I, radius - 0.147, base + 0.571, 192)
    dress(s, m, (0.0, 1.331, 0.0), (0.141, 2.71, 0.243), CABLE)
    dress(s, m, (0.0, 2.217, -0.141), (0.181, 0.661, 0.071), STEEL)
    band(s, radius - 0.29, base + 1.413, 0.037, 0.049, STEEL)
    band(s, radius - 1.81, base + 1.437, 0.039, 0.061, STEEL)
    m = ring(I, radius - 1.81, base + 0.541, 320)
    dress(s, m, (0.0, 0.433, 0.0), (0.041, 0.879, 0.051), CABLE)


def bowl(s):
    for tier in STANDS:
        steps(s, tier)
        portals(s, tier)
    boxes(s)
