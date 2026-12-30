"""Tools for the two cities. Section sweeps, modular kits and cast metal."""

from collections import defaultdict
from math import tau

import numpy as np
from monument.geometry import Shape, cube, drum, gridcols, join, mat
from monument.space import I, T, S, bar, series, unit, v


def xyz(x, y, z):
    return np.stack(np.broadcast_arrays(x, y, z), axis=-1).astype("f")


def detail(mesh, ao):
    mesh.data[:, 8] *= v(ao).ravel()
    return mesh


def box(p, size, b=0.0, rot=I):
    return cube(b, 1).place(T(p) @ rot @ S(size))


def stick(a, b, w, d=None):
    return cube(0).place(bar(a, b, w, d))


def pipe(a, b, r, n=8):
    return drum(n, 0).place(bar(a, b, r))


def gasket(p, r, h, n=24, rot=I):
    return drum(n, 0).place(T(p) @ rot @ S(r, h, r))


def sweep(points, closed=True, ao=1.0, caps=False):
    """Connect all section stations, keeping hard edges between the facets.
    Normals are interpolated in the longitudinal direction. Caps are suitable
    for a convex section only. The first array dimension travels down the guide.
    """
    pts = v(points)
    steps, n = pts.shape[:2]
    side = n if closed else n - 1
    pts_a = pts[:, :side]
    pts_b = np.roll(pts, -1, axis=1)[:, :side]
    p = np.stack((pts_a, pts_b), axis=2).reshape(steps, 2 * side, 3)
    widths = np.repeat(pts_b - pts_a, 2, axis=1)
    ns = unit(np.cross(widths, np.gradient(p, axis=0))).reshape(-1, 3)
    faces = gridcols(2 * side, steps).reshape(steps - 1, 2 * side - 1, 2, 3)[:, ::2].reshape(-1, 3)
    shade = np.broadcast_to(ao, (steps, 1, 1)) * np.ones((1, 2 * side, 1))
    with_uv = np.repeat(np.arange(side), 2)
    uv = np.stack(
        np.broadcast_arrays(
            (with_uv + np.arange(2 * side) % 2) / side, np.linspace(0.0, 1.0, steps)[:, None]
        ),
        axis=-1,
    )
    shell = Shape(p, faces, ns, uv, shade.ravel())
    if not caps:
        return shell
    tris = np.stack([np.zeros(n - 2), np.arange(1, n - 1), np.arange(2, n)], axis=-1)
    return join(shell, Shape(pts[0], tris), Shape(pts[-1], tris[:, ::-1]))


def hoop_xy(centre, radius, width, depth, seg=64, start=0.0, end=tau):
    t = np.linspace(start, end, seg + 1)[:, None]
    r = radius + v([-0.5, 0.5, 0.5, -0.5]) * width
    z = depth * v([-0.5, -0.5, 0.5, 0.5])
    return sweep(xyz(np.cos(t) * r, np.sin(t) * r, z) + v(centre), caps=end - start < tau - 0.001)


def rows(pairs):
    """Unpack any number of translated, scaled boxes as instance matrices."""
    return series(*zip(*pairs))


class Parts:
    """Reusable assembly. Group a prototype by finish before instancing it."""

    def __init__(self):
        self.by_finish = defaultdict(list)

    def set(self, material, *meshes):
        self.by_finish[material].extend(meshes)

    def freeze(self):
        return tuple((key, join(*shapes)) for key, shapes in self.by_finish.items())


def install(scene, parts, matrices=I, palette=None, *, extra=None):
    replacements = palette or {}
    for key, shape in parts:
        scene.add(shape, matrices, replacements.get(key, key), extra=extra)


def hill(x):
    """The same saddle as the phone image and the horizon beyond the boulevard."""
    return (
        0.21
        + 0.31 * np.exp(-(((x - 0.23) * 1.77) ** 2))
        + 0.05 * np.exp(-(((x + 0.48) * 4.2) ** 2))
        - 0.025 * np.exp(-(((x - 0.64) * 6.7) ** 2))
    )


BRASS = mat("c39057", 0.854, 0.273, 0.0, 0.193, 320)
EDGE = mat("f0c089", 0.929, 0.193, 0.0, 0.057, 320)
WHITE = mat("d6d3c8", 0.287, 0.293, 0.0, 0.139, 321)
CERAMIC = mat("f3ede0", 0.317, 0.248, 0.0, 0.083, 321)
NICKEL = mat("70818b", 0.842, 0.263, 0.0, 0.177, 320)
SLATE = mat("2b3847", 0.563, 0.311, 0.0, 0.167, 320)
CARBON = mat("16202a", 0.316, 0.483, 0.0, 0.297, 320)
BLACK = mat("0c141e", 0.579, 0.211, 0.0, 0.077, 320)
HONEY = mat("ff982e", 0.127, 0.273, 2.67, 0.0, 332)
LUMEN = mat("ffdfaa", 0.071, 0.273, 4.76, 0.0, 332)
ICE = mat("86eaff", 0.166, 0.221, 3.18, 0.0, 332)
