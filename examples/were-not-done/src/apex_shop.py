"""Section lofts, curved dry transfers, clear lacquer and wing tooling."""

from form import *
from typefoundry import legend, incise
from scipy.interpolate import PchipInterpolator

TEAMS = (
    ("174fd0", "ffbd22", "12"),
    ("cc141d", "fff4df", "26"),
    ("036355", "ffc440", "07"),
    ("d8e6e9", "176bde", "16"),
    ("ff9224", "282444", "35"),
)


def enamel(team=0, panel=0):
    return mat(TEAMS[team][0], 0.526, 0.216, 0.0, 0.024, 190, panel, team)


def accent(team=0):
    return mat(TEAMS[team][1], 0.288, 0.237, 0.013, 0.024, 190, 8, team)


carbon = mat("151a22", 0.436, 0.363, 0.0, 0.049, 191)
satin = mat("20252c", 0.374, 0.409, 0.0, 0.042, 191, 1.0)
leather = mat("101318", 0.037, 0.677, 0.0, 0.156, 191, 2.0)
gloss = mat("131821", 0.676, 0.184, 0.0, 0.027, 191, 3.0)
inlet = mat("080b0f", 0.314, 0.661, 0.0, 0.071)
night = mat("081743", 0.548, 0.236, 0.0, 0.036, 190)
yellow = accent()
cream = mat("f4f4ef", 0.19, 0.292, 0.021, 0.027, 190, 8)
indigo = enamel()
chrome = mat("d6d4cb", 0.948, 0.198, 0.0, 0.113, 193)
ceramic = mat("26262b", 0.364, 0.647, 0.0, 0.13, 193)
metal = mat("959ba1", 0.873, 0.301, 0.0, 0.067, 193)
darkmetal = mat("434853", 0.802, 0.366, 0.0, 0.097, 193)
titanium = mat("83818b", 0.912, 0.273, 0.0, 0.097, 193, 1.0)
bronzed = mat("b89959", 0.877, 0.269, 0.0, 0.132, 193)
lock = mat("b5371b", 0.756, 0.286, 0.0, 0.081, 193)
rubber = mat("101219", 0.104, 0.679, 0.0, 0.119)
dielectric = mat("0b2444", 0.762, 0.106, 0.017, 0.031, 190)
font = "BarlowCondensed-ExtraBold"


def arc(points, n=32):
    p = v(points)
    d = np.r_[0, np.cumsum(norm(np.diff(p, axis=0))[:, 0])]
    return PchipInterpolator(d, p, axis=0)(np.linspace(0, d[-1], n))


def trace(s, points, r, coat, n=28, rounds=9):
    s.pipe(arc(points, n), r, coat, rounds)


def spow(x, e):
    return np.sign(x) * np.abs(x) ** e


class Loft:
    """Monotone Hermite formers at z, centre x,y, half-width and half-height."""

    def __init__(self, stations, e=0.721):
        a = np.array(stations)
        self.z = a[:, 0]
        self.e = e
        self.f = PchipInterpolator(a[:, 0], a[:, 1:5], axis=0)

    def mould(self, n=52, depth=65, shade=0.52):
        z = np.unique(np.r_[np.linspace(self.z[0], self.z[-1], depth), self.z])[:, None]
        u = tau * np.arange(n) / n
        x, y, a, b = self.f(z[:, 0]).T[:, :, None]
        # Close the entire circumference, carrying a normalized width/height
        # chart so the paint never slips around a curved or reflected panel.
        vx, vy = spow(np.cos(u), self.e), spow(np.sin(u), self.e)
        points = surface(
            x + a * vx,
            y + b * vy,
            z,
            closed=True,
            uv=np.stack(np.broadcast_arrays(vx + z * 0.0, vy), axis=-1),
        )
        points.data[:, 8] = np.tile(np.clip(0.879 + (0.85 - shade) * vy, shade, 1.0), len(z))
        return points

    def top(self, x, z, raise_by=0.00077):
        wx, wy, a, b = np.moveaxis(self.f(z), -1, 0)
        y = wy + b * np.clip(1.0 - abs((x - wx) / a) ** (2.0 / self.e), 0.0, 1.0) ** (0.5 * self.e)
        return np.stack(np.broadcast_arrays(x, y + raise_by, z), axis=-1)

    def side(self, y, z, sign=1, raise_by=0.00081):
        wx, wy, a, b = np.moveaxis(self.f(z), -1, 0)
        x = wx + a * np.clip(1.0 - abs((y - wy) / b) ** (2.0 / self.e), 0.0, 1.0) ** (0.5 * self.e)
        return np.stack(np.broadcast_arrays(sign * (x + raise_by), y, z), axis=-1)


def foil(span, chord, thickness=0.031, sweep=0.0, kick=0.0, angle=0.0, bow=0.0, relief=0.0, res=33):
    # First axis is the span. Chord shrinks toward the wingtip. Both skins
    # meet on an elliptical leading edge and finish on a sharp trailing edge.
    theta = tau * np.arange(36) / 36.0
    r = np.linspace(-1.0, 1.0, res)[:, None]
    u = 0.5 - 0.5 * np.cos(theta)
    profile = 5.0 * (
        0.2969 * np.sqrt(u) - 0.1260 * u - 0.3516 * u * u + 0.2843 * u**3 - 0.1015 * u**4
    )
    t = np.sign(np.sin(theta))
    p = (0.5 - u) * chord * (1.0 - abs(r) ** 2 * 0.14)
    dz = thickness * t * profile + 4.0 * u * (1.0 - u) * bow
    x = r * span * 0.5
    y = (
        kick * abs(r) ** 2.1
        + relief * np.exp(-(((abs(r) - 0.571) / 0.31) ** 2))
        - p * sin(angle)
        + dz * cos(angle)
    )
    z = p * cos(angle) + dz * sin(angle) - sweep * abs(r) ** 2.3
    return surface(x, y, z, closed=True, uv=np.stack(np.broadcast_arrays(r, u), axis=-1))


def aero_link(a, b, w, h):
    # A wishbone is a lens section elongated in the direction of travel.
    p = v(a)
    q = v(b)
    axis = unit(q - p)
    fore = unit(v([0, 0, 1]) - axis * axis[2])
    up = unit(np.cross(fore, axis))
    angles = np.arange(16) * tau / 16.0
    span = np.array([0.0, 0.04, 0.397, 0.91, 1.0])[:, None, None]
    offset = fore * np.cos(angles)[:, None] * w + up * np.sin(angles)[:, None] * h
    pos = p + span * (q - p) + offset * (1.0 - 0.19 * span)
    return surface(*np.moveaxis(pos, -1, 0), closed=True)


@lru_cache(60)
def ink(text, tracking=0.011):
    glyph, width = legend(text, tracking, 812, font)
    p = glyph.data[:, :3]
    face = glyph.indices[p[glyph.indices, 2].min(axis=1) > 0.0]
    return p[face, :2] / width


@lru_cache(None)
def stars():
    a = tau * np.arange(10) / 10
    d = np.where(np.arange(10) % 2, 0.382, 1.0) * 0.097
    p = np.stack([d * np.sin(a), d * np.cos(a)], axis=-1)
    t = np.arange(12) * tau / 12
    center = 0.408 * np.stack([np.sin(t), np.cos(t)], axis=-1)
    tris = np.stack([np.zeros_like(p), np.roll(p, -1, axis=0), p], axis=1)
    return (center[:, None, None, :] + tris[None, :, :, :]).reshape(-1, 3, 2)


def transfer(text, width, project, height=None, slant=0.0, scale=0.043, tracking=0.011):
    """Raise a stencil a fraction of a millimetre off the curved bodywork.
    Long triangles are divided before projection, including the thin digits.
    """
    raw = stars() if text == "*" else ink(text, tracking)
    h = np.ptp(raw[:, :, 1])
    points = raw * v([width, width if height is None else height / h])
    points[:, :, 0] += slant * points[:, :, 1]
    chunks = []
    for _ in range(9):
        edges = norm(points - np.roll(points, -1, axis=1))[:, :, 0]
        complete = edges.max(axis=1) < scale
        chunks.append(points[complete])
        if complete.all():
            break
        best = np.argmax(edges[~complete], axis=1)
        p = points[~complete]
        ii = np.arange(len(p))
        a, b, d = [p[ii, (best + j) % 3] for j in range(3)]
        mid = 0.5 * (a + b)
        points = np.concatenate([np.stack([a, mid, d], 1), np.stack([mid, b, d], 1)])
    else:
        chunks.append(points)
    xy = np.concatenate(chunks).reshape(-1, 2)
    x, y = xy.T
    p = project(x, y)
    a = project(x + 0.00007, y) - project(x - 0.00007, y)
    b = project(x, y + 0.00007) - project(x, y - 0.00007)
    return Shape(p, np.arange(len(p)), unit(np.cross(a, b)), xy)


@lru_cache(None)
def star():
    a = tau * np.arange(10) / 10.0
    d = np.where(np.arange(10) % 2, 0.382, 1.0)
    return solid(np.c_[d * np.sin(a), d * np.cos(a)], 0.021)


def rings(s, base, radius, paint=yellow):
    local = base @ S(radius)
    ms = v(
        [
            local @ T(sin(i * tau / 12), cos(i * tau / 12), 0.0) @ S(0.195, 0.195, 0.112)
            for i in range(12)
        ]
    )
    s.add(star(), ms, paint)
