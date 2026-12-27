"""Pattern table for the terrace outfits. All dimensions in metres.

The larger shells are parametric sheets. Their bindings and tape use the very
same surface, including its compression folds. No floating patches or decals.
"""

from form import *
from scipy.interpolate import CubicSpline, PchipInterpolator
from scipy.ndimage import map_coordinates


def f(x, a, b):
    v = np.clip((x - a) / (b - a), 0.0, 1.0)
    return (3.0 - 2.0 * v) * v * v


def bell(x):
    return np.exp(-x * x)


def roll(x):
    # A pressed fold with the cloth displaced more to one side.
    return 0.63 * bell((x + 0.997) / 1.23) - bell(x / 0.697) + 0.33 * bell((x - 1.11) / 1.26)


def welt(x):
    # Narrow seam between lofted channels of insulation.
    return (
        0.26 * bell((x + 0.96) / 0.783)
        + 0.19 * bell((x - 1.07) / 0.664)
        - 0.69 * bell(x / 1.53)
        - 0.47 * bell(x / 0.413)
    )


def loft(profile, n):
    p = v(profile)
    u = np.r_[0.0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=-1))]
    return PchipInterpolator(u, p)(np.linspace(0.0, u[-1], n))


def path_frame(points):
    # Arc-length transport. Starting normal is chosen along the back of the hand.
    tangent = unit(np.gradient(points, axis=0))
    u = v([0.0, 0.0, 1.0])
    axes = []
    for forward in tangent:
        u = unit(u - forward * np.dot(u, forward))
        axes.append(u)
    axes = v(axes)
    return axes, np.cross(tangent, axes), tangent


def grid(x, y, z):
    return v(np.stack(np.broadcast_arrays(x, y, z), axis=-1))


def pair(x, y):
    return v(np.stack(np.broadcast_arrays(x, y), axis=-1))


def smoothn(p, closed=False):
    a = np.gradient(p, axis=1)
    b = np.gradient(p, axis=0)
    if closed:
        a[:, [0, -1]] = a[:, [0, -1]].mean(axis=1, keepdims=True)
    return unit(np.cross(a, b))


def panel_mesh(p, uv, occlusion=1.0, closed=False):
    h, w, _ = p.shape
    return Shape(p, gridcols(w, h), smoothn(p, closed), uv, occlusion)


def threadway(p, width, normal=None, rise=0.00024, stitch=0.00383, fill=0.67):
    """Rows of individual, slotted lockstitches sewn along a 3D seam."""
    p = v(p)
    route = np.r_[0.0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]
    if route[-1] < stitch * 2.0:
        return
    l = np.linspace(0.0, route[-1], max(1, round(route[-1] / stitch)) + 1)
    t = (
        l[:-1, None]
        + np.array([0.0, 0.38 * fill, 0.74 * fill, fill])[None, :] * np.diff(l)[:, None]
    )
    path = v(np.stack([np.interp(t, route, x) for x in p.T], axis=-1))
    if normal is None:
        normal = p * 0.0 + v([0, 0, 1.0])
    nn = unit(v(np.stack([np.interp(t, route, x) for x in normal.T], axis=-1)))
    axis = unit(path[:, -1] - path[:, 0])
    tangent = unit(np.cross(nn, axis[:, None]))
    rand = np.sin(l[:-1] * 567.42 + 1.384)
    angle = np.arange(4)[None, None, :, None] * pi * 0.5
    n = nn[:, :, None, :] * np.cos(angle) + tangent[:, :, None, :] * np.sin(angle)
    y = v([-0.44, 0.86, 0.92, -0.413])[None, :, None] * rise
    center = path + y * nn + tangent * rand[:, None, None] * width * 0.271
    dep = v([0.73, 1.0, 1.0, 0.71])[None, :, None, None]
    xyz = center[:, :, None, :] + n * (width * dep)
    idx = np.arange(len(t))[:, None, None] * 16 + gridcols(4, 4, True)[None]
    return Shape(xyz, idx, n)


def binding(p, radius, radial=6):
    """Circular welt. Its normals travel with the stitch direction."""
    p = v(p)
    l = len(p)
    u = np.gradient(p, axis=0)
    n = unit(
        np.cross(u, np.where(abs(unit(u)[:, 2:]) < 0.98, v([0.0, 0.0, 1.0]), v([1.0, 0.0, 0.0])))
    )
    b = unit(np.cross(u, n))
    a = np.arange(radial) * tau / radial
    normal = n[:, None] * np.cos(a)[None, :, None] + b[:, None] * np.sin(a)[None, :, None]
    xyz = p[:, None] + normal * v(radius).reshape(-1, 1, 1)
    cont = np.r_[0.0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]
    uv = pair(cont[:, None], a[None, :] / tau)
    return Shape(xyz, gridcols(radial, l, True), normal, uv)


class Dress:
    def __init__(self):
        self.by = {}

    def add(self, key, mesh):
        if mesh is None:
            return
        self.by.setdefault(key, []).append(mesh)

    def finish(self):
        return tuple(
            (name, join(*pieces) if len(pieces) > 1 else pieces[0])
            for name, pieces in self.by.items()
        )


class Cloth:
    """A shell together with a sampler for stitching, yokes and embroidery."""

    def __init__(self, p, uv, occlusion=1.0, closed=True):
        self.p = p = v(p)
        self.uv = uv
        self.n = smoothn(p, closed)
        self.h = h = len(p)
        self.w = w = p.shape[1]
        self.mesh = Shape(p, gridcols(w, h), self.n, uv, occlusion)

    def sample(self, u, v0, d=0.0, full=False):
        a, b = np.broadcast_arrays(u, v0)
        s = np.stack([b * (self.h - 1), a * (self.w - 1)], axis=0)
        shape = s.shape[1:]
        s = s.reshape(2, -1)

        def resample(arr):
            return np.stack(
                [map_coordinates(arr[:, :, i], s, order=1, mode="nearest") for i in range(3)],
                axis=-1,
            ).reshape(*shape, 3)

        p = resample(self.p)
        n = unit(resample(self.n))
        p += n * np.asarray(d)[..., None]
        return (p, n) if full else p

    def seam(self, dress, u, v0, d=0.0, r=0.0012, key="hem", sewn=False, step=0.00383):
        p, n = self.sample(u, v0, d, True)
        dress.add(key, threadway(p, r, n, r * 0.94, step) if sewn else binding(p, r))

    def facing(self, dress, u, v0, d, key, occlusion=1.0, uv=None, closed=False):
        pt = self.sample(u, v0, d)
        if uv is None:
            uv = pair(u, v0)
        dress.add(key, panel_mesh(pt, uv, occlusion, closed))

    def stud(self, dress, u, v0, radius=0.007, metal="bronze", tint="dark", d=0.003):
        p, n = self.sample(u, v0, d, True)
        x = unit(np.cross(v([0.0, 1.0, 0.0]), n))
        z = unit(np.cross(x, n))
        m = I.copy()
        m[:3, :3] = np.column_stack([x, n, z])
        m[:3, 3] = p
        dress.add(tint, drum(22, 0.157).place(m @ S(radius * 1.154, 0.003, radius * 1.154)))
        dress.add(metal, drum(24, 0.217).place(m @ T(y=0.00174) @ S(radius, 0.0028, radius)))
        dress.add(
            tint,
            drum(22, 0.11).place(m @ T(y=0.002781) @ S(0.719 * radius, 0.0013, 0.719 * radius)),
        )
        dress.add(metal, rim(0.096, 19, 6).place(m @ T(y=0.00331) @ S(0.62 * radius)))


def after_rain(dress, cloth, seed, count, horizontal, vertical):
    """Hydrophobic fabric, sub-millimetre droplets with the occasional larger
    bead. Roots are fixed to the real cloth, stretched down the slope a little.
    """
    rng = np.random.default_rng(seed)
    n = 2 * count
    u = rng.uniform(*horizontal, n)
    t = rng.uniform(*vertical, n)
    p, normal = cloth.sample(u, t, full=True)
    # Choose exposed facets, with greater density where water can settle.
    chance = (0.274 + 0.64 * f(normal[:, 1], -0.423, 0.724)) * f(normal[:, 2], -0.347, 0.175)
    sample = rng.random(n) < chance
    p, normal = p[sample], normal[sample]
    down = v([0.0, -1.0, 0.0])
    tangent = unit(down - normal * np.sum(normal * down, axis=-1, keepdims=True))
    cross = unit(np.cross(normal, tangent))
    n = len(p)
    if not n:
        return
    size = 0.000247 + 0.001161 * rng.random(n) ** 3.731
    elongation = 1.0 + (0.16 + 0.48 * rng.random(n)) * (1.0 - np.abs(normal[:, 1])) * (
        size / 0.00146
    )
    radial = 9
    a = np.linspace(0.067, 1.746, 5)[None, :, None, None]
    az = np.arange(radial)[None, None, :, None] * (tau / radial) + rng.uniform(
        0.0, 1.3, (n, 1, 1, 1)
    )
    sa = np.sin(a)
    ca = np.cos(a)
    x = tangent[:, None, None] * sa * np.sin(az)
    y = cross[:, None, None] * sa * np.cos(az)
    z = normal[:, None, None] * ca
    lean = elongation[:, None, None, None]
    bead = x * lean + y + z * 0.854
    normal = unit(x / lean + y + z / 0.854)
    pts = p[:, None, None] + bead * size[:, None, None, None]
    index = gridcols(radial, 5, True)[None] + np.arange(n)[:, None, None] * radial * 5
    scale = np.broadcast_to(size[:, None, None], pts.shape[:-1])
    uv = pair(scale * 1000.0, np.cos(a[..., 0]))
    dress.add("bead", Shape(pts, index, normal, uv))
