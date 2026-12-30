"""Anatomical lofts and bound skin for the two related herds.

The rest pose looks along positive X with the near shoulder on positive Z.
A mesh is cached by profile and distance. Each side has its own joints, so
a crease along the ear or a lock of fur moves with the mass underneath.
"""

from functools import lru_cache
from math import cos, pi, sin, tau

import numpy as np
from monument.geometry import Shape, ball, join, ribbon, surface
from monument.space import S, T, Y, Z, unit, v
from scipy.interpolate import CubicSpline, PchipInterpolator

from tundra_gait import (
    BLINK,
    BODY,
    BRUSH,
    HEAD,
    LEFT_EAR,
    LEG,
    LEGS,
    NOSE,
    RIGHT_EAR,
    SNOUT,
    TAIL,
    ease,
)
from tundra_sculpt import muscles

# The wing of the ear has its own translucent material. Dark skin in the
# mouth and socket shares the same rig as the eye and the surrounding cheek.
HIDE, COAT, PINNA, TRUNK, LIMB, EYE, TUSK, NAIL = range(431, 439)


def bind(mesh, a, b=0, w=0.0):
    mesh.data[:, 6] = 64 * a + b
    mesh.data[:, 7] = w
    return mesh


def pipe(points, radii, runs=17, sides=7):
    ticks = np.linspace(0.0, 1.0, len(points))
    t = np.linspace(0.0, 1.0, runs)
    return ribbon(CubicSpline(ticks, points, axis=0)(t), PchipInterpolator(ticks, radii)(t), sides)


def bell(p, mid, span):
    return np.exp(-(((p - mid) / span) ** 2))


# Flattened, radial ear membranes run over the unified hide.


def pinna(ice, variant, side, close):
    """Radial surface from the root to a scalloped, curled helix."""
    count = 81 if close else 22
    n = 21 if close else 6
    ear = np.array(
        [
            (1.971, 2.931),
            (1.844, 3.189),
            (1.491, 3.309),
            (1.141, 3.357),
            (0.81, 3.247),
            (0.599, 3.031),
            (0.538, 2.817),
            (0.623, 2.639),
            (0.598, 2.427),
            (0.776, 2.259),
            (0.963, 1.973),
            (1.102, 1.811),
            (1.219, 1.639),
            (1.382, 1.618),
            (1.558, 1.756),
            (1.681, 2.167),
            (1.872, 2.389),
            (1.891, 2.603),
            (1.971, 2.931),
        ]
    )
    t = np.arange(count)[None, :] / count
    edge = CubicSpline(np.linspace(0.0, 1.0, len(ear)), ear, bc_type="periodic")(t)
    u = np.linspace(0.003, 1.0, n)[:, None]
    width = (0.492 if ice else 1.017) * (1.0, 1.048, 0.954, 0.851)[variant]
    length = (0.554 if ice else 0.953) * (1.027, 1.0, 0.934, 0.911)[variant]
    scallop = 0.017 * np.sin(tau * (7.0 * t + 0.143 * variant)) + 0.012 * np.sin(tau * 16.0 * t)
    scallop += 0.009 * np.cos(tau * (21.0 * t + 0.07 * side))
    if variant == 0:
        scallop -= 0.084 * bell(t, 0.389 + 0.047 * side, 0.011) + 0.127 * bell(
            t, 0.596 - 0.137 * side, 0.009
        )
    if variant == 1:
        scallop -= 0.071 * bell(t, 0.376 - 0.039 * side, 0.009)
    radius = u * (1.0 + scallop * u**3)
    x = 1.852 + width * radius * (edge[:, :, 0] - 1.852)
    y = 2.642 + length * radius * (edge[:, :, 1] - 2.642) + 0.033 * np.sin(4.0 * u + tau * t)
    flap = 0.161 * (1.871 - x) + 0.576 * u - 0.056 * u * u
    radial = 0.018 * np.sin(13.0 * tau * t + 1.81 * u) + 0.009 * np.sin(27.0 * tau * t - 3.0 * u)
    drape = 0.061 * np.sin(4.0 * tau * t + 2.97 * u) - 0.031 * np.cos(7.0 * tau * t - 2.0 * u)
    contour = 0.12 * np.sin(3.47 * u) + 0.083 * bell(u, 0.852, 0.136) - 0.123 * bell(u, 1.03, 0.129)
    # Cup the broad membrane backward against the neck. The outer trailing
    # corner droops independently, instead of rolling the full perimeter.
    contour = contour * (0.503 + 0.367 * ease(2.71, 3.136, y))
    z = 0.498 + (0.707 if ice else 1.0) * (flap + contour + (radial + drape) * u**1.43)
    z += 0.216 * (1.831 - x) - 0.046 * ease(2.533, 1.722, y)
    z += 0.073 * bell(x, 1.461, 0.299) * bell(y, 2.476, 0.514)
    x -= 0.123 * ease(2.671, 1.81, y)
    z += 0.098 * bell(y, 3.138, 0.108) * bell(x, 1.476, 0.511)
    mesh = surface(x, y, z * side, closed=True, flip=side > 0)
    mesh.data[:, 8] = np.clip(
        0.497 + 0.41 * u + 1.064 * radial * u + 0.61 * contour, 0.391, 1.0
    ).ravel()
    joint = LEFT_EAR if side > 0.0 else RIGHT_EAR
    w = np.repeat(ease(0.013, 0.981, u[:, 0]), count)
    p = bind(mesh, HEAD, joint, w)
    if not close:
        return p
    # A true rolled edge and thin raised branches at the root of the pinna.
    edge = np.column_stack((x[-1], y[-1], z[-1] * side))
    tube = ribbon(
        np.r_[edge, edge[:1]], 0.009 + 0.011 * ease(2.81, 3.3, np.r_[edge[:, 1], edge[0, 1]]), 6
    )
    # Curved branching vessels stay on the skin even at full extension.
    # Sample the original tessellation at fractional azimuths. Only a
    # sliver of each taper breaks the surface. The rest sits under it.
    membrane = np.stack((x, y, z * side), axis=-1)
    rng = np.random.default_rng(59 + variant + 4 * (side + 1))
    veins = []

    def vessel(rows, column, radius):
        prev = np.floor(column).astype(int)
        frac = (column - prev)[:, None]
        path = (1.0 - frac) * membrane[rows, prev % count] + frac * membrane[
            rows, (prev + 1) % count
        ]
        s = np.linspace(0.0, 1.0, len(rows))
        taper = radius * (1.0 - 0.944 * s)
        path[:, 2] -= side * taper * (0.413 + 0.91 * ease(0.351, 0.0, s))
        branch = ribbon(path, taper, 5)
        branch.data[:, 8] = (0.538 + 0.221 * s).repeat(5)
        veins.append(bind(branch, HEAD, joint, ease(0.013, 0.981, u[rows, 0]).repeat(5)))

    for j in (9, 15, 23, 31, 39, 48, 57, 65):
        rows = np.arange(rng.integers(2, 6), rng.integers(16, 20))
        s = np.linspace(0.0, 1.0, len(rows))
        phi = rng.uniform(-pi, pi)
        col = j + rng.uniform(-2.61, 2.61) * (1.0 - s)
        col += 1.41 * np.sin(6.7 * s + phi) + 0.31 * np.cos(14.3 * s + phi)
        r = (0.83 if ice else 1.0) * rng.uniform(0.008, 0.012)
        vessel(rows, col, r)
        for k, branch in ((3, 1.0), (6, -1.0)):
            split = np.linspace(0.0, 1.0, len(rows) - k)
            offset = rng.uniform(2.07, 3.94) * branch * ease(-0.15, 1.11, split)
            vessel(rows[k:], col[k:] + offset, r * 0.477)
    return join(p, bind(tube, joint), *veins)


# Nails remain rigid while the pad above them bends under load.


def nails(index, track):
    guide, side = LEGS[index]
    toes = []
    fore = index < 2
    for j in range(5 if fore else 4):
        t = 0.623 * (j - (2 if fore else 1.5))
        scale = 1.0 if fore else 0.89
        x = guide[-1, 0] + scale * (0.261 * cos(t) + 0.011)
        z = track * side + scale * 0.225 * sin(t)
        m = T(x, 0.083, z) @ Y(-t) @ Z(0.13) @ S(0.029, 0.079 - 0.017 * abs(sin(t)), 0.071)
        nail = ball(13, 9).place(m)
        nail.data[:, 1] = np.maximum(nail.data[:, 1], 0.017)
        toes.append(nail)
    return bind(join(*toes), LEG + index * 4 + 3)


def snout(close):
    # Two tall columns of muscle and a shallow median furrow. Compressed
    # skin bunches into narrow, uneven creases between the broad folds.
    num = 311 if close else 40
    sides = 37 if close else 10
    radius = [
        0.302,
        0.316,
        0.291,
        0.264,
        0.217,
        0.202,
        0.171,
        0.151,
        0.142,
        0.133,
        0.119,
        0.099,
        0.085,
        0.081,
    ]
    t = np.linspace(0.0, len(SNOUT) - 1, num)
    mid = CubicSpline(np.arange(len(SNOUT)), SNOUT)(t)
    r = PchipInterpolator(np.arange(len(SNOUT)), radius)(t)
    tangent = unit(np.gradient(mid, axis=0))
    i = unit(np.cross(tangent, [0.0, 0.0, 1.0]))
    j = unit(np.cross(tangent, i))
    a = np.linspace(0.0, tau, sides, endpoint=False)[None, :]
    ridge = np.cos(2.0 * a) * 0.013 + 0.016 * np.cos(4.0 * a)
    if close:
        u = t[:, None]
        wave = 22.361 * u + 1.427 * np.sin(3.794 * u) + 0.77 * np.cos(2.19 * u + a)
        wave += 0.713 * np.sin(3.0 * a + 1.381 * u) + 0.301 * np.sin(9.0 * a - 3.283 * u)
        fold = np.sin(0.5 * wave)
        depth = 0.018 + 0.009 * np.cos(a) + 0.011 * np.sin(4.97 * u - 3.0 * a)
        ridge = ridge + depth * (0.33 - np.exp(-5.4 * fold**2))
        ridge -= 0.043 * bell(np.sin(a), 0.0, 0.19) * ease(10.731, 0.261, u)
    r = r[:, None] * (1.0 + ridge)
    shape = (
        mid[:, None, :]
        + i[:, None, :] * (r * np.cos(a))[:, :, None]
        + j[:, None, :] * (r * np.sin(a))[:, :, None]
    )
    hose = surface(*np.moveaxis(shape, -1, 0), closed=True)
    k = np.minimum(len(SNOUT) - 2, np.floor(t).astype(int))
    base = np.repeat(k + NOSE, sides)
    hose.data[:, 8] = np.broadcast_to(0.873 + 2.761 * ridge, (num, sides)).ravel()
    bind(hose, base, base + 1, np.repeat(t - k, sides))
    if not close:
        return hose
    tips = [hose]
    for side in (-1, 1):
        m = T(SNOUT[-1]) @ T(0.0, 0.0, side * 0.039)
        nostril = ball(12, 7).place(m @ S(0.062, 0.047, 0.039))
        tips.append(bind(nostril, NOSE + len(SNOUT) - 1))
    for sign in (-1, 1):
        peg = ball(9, 6).place(
            T(SNOUT[-1]) @ T(sign * 0.057, 0.019, 0.0) @ Z(-sign * 0.33) @ S(0.023, 0.055, 0.033)
        )
        tips.append(bind(peg, NOSE + len(SNOUT) - 1))
    return join(*tips)


def tusk_collar(path, radius, side, close):
    """Fold skin around the *actual* direction and girth of this tusk."""
    # The gum starts well inside the cheek and rolls back into ivory at
    # the rim. Use distance along the curve so a juvenile's shorter tusk
    # emerges at the right angle too.
    length = np.r_[0.0, np.cumsum(np.linalg.norm(np.diff(path, axis=0), axis=1))]
    knots = np.array([-0.176, 0.0, 0.167, 0.248, 0.301, 0.34, 0.363, 0.374, 0.387])
    along = np.linspace(knots[0], knots[-1], 29 if close else 9)
    mid = CubicSpline(length, path)(np.maximum(along, 0.0))
    mid += np.minimum(along, 0.0)[:, None] * unit(path[1] - path[0])
    tangent = unit(np.gradient(mid, axis=0))
    i = unit(np.cross(tangent, [0.0, 0.0, 1.0]))
    j = unit(np.cross(tangent, i))
    edge = PchipInterpolator(length, radius)(np.maximum(along, 0.0))
    drape = PchipInterpolator(knots, [0.83, 1.34, 1.37, 1.31, 1.19, 1.14, 1.17, 1.13, 0.91])
    a = np.linspace(0.0, tau, 23 if close else 9, endpoint=False)[None, :]
    u = along[:, None]
    r = (edge * drape(along))[:, None]
    r = r * (1.0 + 0.073 * np.cos(2.0 * a) * ease(0.381, 0.004, u))
    r *= 1.0 + 0.029 * np.sin(12.0 * a - 4.0 * u) * ease(0.366, 0.164, u)
    shape = mid[:, None, :] + (r * np.cos(a))[:, :, None] * i[:, None, :]
    shape += (r * np.sin(a))[:, :, None] * j[:, None, :]
    lip = (0.014 * np.cos(a) + 0.011 * side * np.sin(3.0 * a)) * ease(0.214, 0.366, u)
    shape += tangent[:, None, :] * lip[:, :, None]
    collar = surface(*np.moveaxis(shape, -1, 0), closed=True)
    tint = 0.803 - 0.349 * ease(0.311, 0.388, u)
    collar.data[:, 8] = (tint + 0.043 * np.sin(5.0 * a + 8.0 * u)).ravel()
    return collar


def tusk(ice, side, variant, close):
    if ice:
        knots = [
            (2.073, 2.163, 0.353),
            (2.442, 1.921, 0.493),
            (2.839, 1.524, 0.747),
            (3.274, 1.302, 0.92),
            (3.748, 1.315, 0.962),
            (4.182, 1.612, 0.877),
            (4.371, 2.036, 0.681),
            (4.274, 2.474, 0.383),
            (4.127, 2.71, 0.152),
        ]
    else:
        knots = [
            (2.076, 2.178, 0.354),
            (2.41, 1.935, 0.421),
            (2.73, 1.677, 0.529),
            (3.071, 1.547, 0.621),
            (3.499, 1.593, 0.684),
            (3.807, 1.714, 0.721),
            (4.073, 1.933, 0.724),
            (4.197, 2.112, 0.747),
            (4.247, 2.242, 0.752),
        ]
    length = (1.0, 0.671, 0.394, 0.113)[variant]
    # One polished, slightly broken tip on the older bull's far tusk.
    length *= 0.939 if side < 0 and variant == 0 else 0.981 + 0.021 * side
    thickness = (1.087, 0.842, 0.679, 0.37)[variant]
    n = 46 if close else 13
    sub = 17 if close else 8
    u = np.linspace(0.0, 0.871 if variant == 0 and side < 0 else 1.0, n)
    path = CubicSpline(np.linspace(0.0, 1.0, 9), knots, axis=0)(u)
    path[1:] = path[0] + (path[1:] - path[0]) * length
    path[:, 2] *= side
    path[:, 2] += side * 0.067 * np.sin(u * pi) * variant
    if ice and variant == 0:
        # Wear and a slightly different angle of the sockets of the older
        # tusker reveal the farther shaft when seen at three quarters.
        path[:, 1] += side * 0.169 * ease(0.137, 0.571, u)
        path[:, 0] += side * 0.116 * u
    if variant == 1:
        path[:, 1] += (0.263 if ice else -0.009) * u**2
        path[:, 0] += (0.394 if ice else -0.189) * u**2
    if variant == 2:
        path[:, 0] += 0.263 * u**3
        path[:, 1] -= 0.147 * u**2
    radius = PchipInterpolator(
        [0.0, 0.226, 0.734, 0.893, 1.0], [0.153, 0.117, 0.069, 0.038, 0.003]
    )(u)
    radius *= thickness
    if close:
        radius *= 1.0 + 0.011 * np.cos(72.0 * u + side) + 0.004 * np.sin(42.0 * u)
    ivory = ribbon(path, radius, sub)
    along = np.r_[0.0, np.cumsum(np.linalg.norm(np.diff(path, axis=0), axis=1))]
    ivory.data[:, 8] = np.repeat(0.329 + 0.671 * ease(0.279, 0.863, along), sub)
    if variant == 0 and side < 0:
        cap = ball(9, 6).place(T(path[-1]) @ S(radius[-1]))
        ivory = join(ivory, cap)
    gum = tusk_collar(path, radius, side, close)
    return bind(ivory, HEAD), bind(gum, HEAD)


def eyes(ice, side, variant):
    # The eye sits back in its socket beneath an asymmetric brow. Eyelids
    # overlap the iris, closing on a different beat for each animal.
    z = (0.517, 0.499, 0.473, 0.538)[variant]
    x, y = 2.183, 2.621
    m = T(x, y, side * z) @ S(1.0, 1.0, side)
    size = 0.983 if variant == 3 else 0.872

    def oval(p, r, angle=0.0):
        return ball(16, 9).place(m @ T(p) @ Z(angle) @ S(r) @ S(size))

    socket = oval((-0.009, -0.007, 0.0), (0.139, 0.103, 0.071), 0.074)
    socket.data[:, 8] = 0.531
    globe = oval((0.003, 0.0, 0.055), (0.057, 0.048, 0.036))
    flash = oval((0.021, 0.009, 0.079), (0.009, 0.007, 0.006))
    brow = pipe(
        [
            (-0.207, 0.018, -0.033),
            (-0.103, 0.089, 0.037),
            (-0.023, 0.104, 0.051),
            (0.078, 0.086, 0.049),
            (0.157, 0.013, -0.012),
        ],
        [0.009, 0.038, 0.031, 0.027, 0.005],
        19,
        9,
    ).place(m)
    rim = pipe(
        [
            (-0.136, -0.031, 0.026),
            (-0.086, -0.043, 0.044),
            (-0.016, -0.051, 0.051),
            (0.087, -0.024, 0.059),
            (0.124, 0.016, 0.013),
        ],
        [0.003, 0.014, 0.017, 0.013, 0.003],
        14,
        7,
    ).place(m)
    lid = oval((0.0, 0.041, 0.067), (0.073, 0.034, 0.023), -0.045)
    lashes = pipe(
        [
            (-0.072, 0.009, 0.081),
            (-0.039, 0.028, 0.095),
            (0.0, 0.031, 0.098),
            (0.034, 0.022, 0.093),
            (0.063, 0.003, 0.077),
        ],
        [0.003, 0.006, 0.007, 0.006, 0.003],
        13,
        6,
    ).place(m)
    # Sparse curled hairs cantilever out over the lid. Both the dark
    # lashes and lid ride the blink joint, with the eye fixed in its orbit.
    hairs = []
    rng = np.random.default_rng(746 + 6 * variant + side)
    for k in np.linspace(-1.0, 1.0, 21):
        x0 = k * 0.061
        y0 = 0.029 - 0.023 * k**2
        z0 = 0.097 - 0.016 * k**2
        end = rng.uniform(0.013, 0.033) * (1.0 - 0.266 * abs(k))
        hairs.append(
            ribbon(
                [
                    (x0, y0, z0),
                    (x0 + 0.005 * k, y0 - 0.002, z0 + end * 0.6),
                    (x0 + 0.012 * k, y0 + 0.27 * end, z0 + end),
                ],
                [0.0019, 0.0016, 0.00031],
                4,
            )
        )
    lashes = join(lashes, join(*hairs).place(m))
    return (
        bind(join(socket, brow, rim), HEAD),
        bind(globe, HEAD),
        bind(flash, HEAD),
        bind(lid, BLINK),
        bind(lashes, BLINK),
    )


def tail(ice, close):
    knots = [
        (-1.543, 2.301 if ice else 2.524, 0.0),
        (-1.781, 2.264 if ice else 2.411, 0.0),
        (-1.961, 2.021, 0.021),
        (-2.048, 1.766, 0.061),
        (-2.101, 1.433, 0.047),
        (-2.117, 1.199, 0.023),
        (-2.187, 0.989, 0.017),
    ]
    cord = pipe(
        knots,
        [0.109, 0.087, 0.047, 0.033, 0.024, 0.027, 0.039],
        27 if close else 11,
        9 if close else 6,
    )
    h = cord.data[:, 1]
    index = np.where(h > 1.876, BODY, TAIL)
    weight = np.where(h > 1.876, ease(2.703, 2.031, h), ease(1.79, 1.041, h))
    return bind(cord, index, np.where(h > 1.876, TAIL, BRUSH), weight)


def switch(close):
    rng = np.random.default_rng(413)
    hairs = []
    for _ in range(41 if close else 6):
        x, z = rng.normal(0.0, [0.043, 0.031])
        a = rng.uniform(-0.041, 0.126)
        path = [
            (-2.116, 1.241, 0.023),
            (-2.153 + x * 0.37, 1.087, 0.016 + z * 0.44),
            (-2.193 + x, 0.948, 0.026 + z),
            (-2.329 + x * 1.36, 0.746 - a, 0.01 + 1.41 * z),
        ]
        hairs.append(
            ribbon(path, [0.007, 0.014, 0.011, 0.002] if close else [0.024, 0.031, 0.027, 0.007], 4)
        )
    return bind(join(*hairs), BRUSH)


def fleece(mesh, region, seed, close):
    """Dry insulating undercoat and longer, wind-combed guard hairs.

    A lock starts on a sampled skin triangle. All its vertices carry the
    weights of the root. Local winds affect the free end and leave no gap.
    """
    rng = np.random.default_rng(seed)
    tri = mesh.data[mesh.indices]
    area = np.linalg.norm(
        np.cross(tri[:, 1, :3] - tri[:, 0, :3], tri[:, 2, :3] - tri[:, 0, :3]), axis=1
    )
    if region == "body":
        area *= ease(0.177, 0.931, tri[:, 0, 1]) * (1.0 - 0.91 * ease(1.967, 2.214, tri[:, 0, 0]))
    count = {"body": (4177, 57317), "ear": (137, 871), "snout": (211, 1473)}[region][int(close)]
    chosen = tri[rng.choice(len(tri), count, p=area / area.sum())]
    alpha = rng.dirichlet([1.0, 1.0, 1.0], count)
    centre = np.einsum("ni,nij->nj", alpha, chosen)
    nearest = chosen[np.arange(count), np.argmax(alpha, axis=1)]
    weights = nearest[:, 6:8].copy()
    keep = (np.ptp(chosen[:, :, 6], axis=1) < 0.01) & (nearest[:, 6] >= 0)
    weights[keep, 1] = centre[keep, 7]
    norm = unit(centre[:, 3:6])
    point = centre[:, :3]
    x, y, z = point.T[:, :, None]
    guard = rng.power(1.464, (count, 1))
    # Flow breaks into broad curls on the haunches, a cap on the head and
    # a parted fringe under the belly. Ragged ends catch the low sun.
    bend = np.sin(x * 13.127 + z * 6.719 + 0.81 * np.cos(5.83 * y)) + np.sin(z * 12.361 + x * 4.77)
    curl = np.cos(16.617 * x + 3.0 * z + 0.519 * np.sin(23.61 * y))
    wind = np.column_stack(
        [-0.433 + 0.193 * bend[:, 0], np.full(count, -0.986), 0.143 * curl[:, 0]]
    )
    if region == "body":
        lens = 0.096 + 0.136 * ease(3.17, 1.017, y)
        beard = 0.279 * bell(x, 1.741, 0.574) * ease(2.612, 1.833, y)
        # A long central ruff breaks up into tufts at the jaw. Keep the
        # muzzle short and the tips around the throat uneven in profile.
        beard *= 1.07 + 0.246 * curl + 0.217 * bend
        crest = 0.052 * ease(2.981, 3.717, y) * ease(1.975, 1.357, x)
        flank = ease(0.411, 0.971, np.abs(x))
        # Leave the crease above the thigh and the carpus visible.
        wet = 0.151 + 0.849 * ease(0.301, 1.316, y)
        lens = (
            (lens + beard + crest + 0.046 * bend)
            * wet
            * (1.0 - 0.39 * flank * ease(1.711, 1.213, y))
        )
        mask = 1.0 - 0.819 * bell(x, 2.163, 0.223) * bell(y, 2.571, 0.171)
        lens *= mask
        wind[:, 0] += 0.316 * ease(1.079, 1.971, x[:, 0])
        wind[:, 2] += 0.417 * (curl * beard)[:, 0]
    elif region == "ear":
        lens = 0.066 + 0.183 * ease(2.611, 1.939, y)
    else:
        lens = 0.031 + 0.051 * ease(1.781, 2.342, y)
    length = np.clip(lens, 0.039, 0.693) * (0.391 + 0.82 * guard)
    streak = rng.normal(0.0, 0.13, (count, 3))
    width = rng.uniform(0.0037, 0.016, (count, 1)) * (1.0 if close else 1.59)
    width *= 0.591 + 0.489 * ease(0.053, 0.151, length)
    tangent = unit(np.cross(norm, wind + streak))
    lean = unit(wind + streak + norm * (0.411 + 0.623 * ease(2.71, 3.311, y)))
    root = point - 0.012 * norm
    mid = root + length * (0.46 * lean + 0.257 * norm)
    tip = mid + length * (0.574 * lean + v([-0.171, -0.117, 0.0]) + streak * 0.32)
    side = width * tangent
    pts = np.stack((root - side, root + side, mid - 0.774 * side, mid + 0.774 * side, tip), axis=1)
    idx = np.array([[0, 1, 2], [2, 1, 3], [2, 3, 4]]) + 5 * np.arange(count)[:, None, None]
    shade = (0.693 + 0.371 * guard + 0.103 * bend + streak[:, 0:1]) * (0.45 + 0.59 * centre[:, 8:9])
    ambient = np.clip(shade * v([0.524, 0.547, 0.836, 0.858, 1.146]), 0.261, 1.0)
    # Slightly turn both flanks of a ribbon away from each other. Tangent
    # normals integrate into a continuous coat under the changing key light.
    n = unit(norm + streak * 0.617 + v([0.0, 0.061, 0.0]))
    normals = np.stack(
        (
            n - 0.174 * tangent,
            n + 0.174 * tangent,
            n - 0.299 * tangent,
            n + 0.299 * tangent,
            n + 0.376 * streak + 0.173 * tangent,
        ),
        axis=1,
    )
    return Shape(pts, idx, unit(normals), uv=np.repeat(weights, 5, axis=0), ambient=ambient)


@lru_cache(maxsize=20)
def assembly(ice, variant, close, track):
    """One indexed batch per dye, shared across all instances of a profile."""
    groups = {}

    def add(dye, piece):
        groups.setdefault(dye, []).append(piece)

    base = muscles(ice, variant, track, close)
    add("stone", base)
    add("stone", tail(ice, close))
    add("mane", switch(close))
    nose = snout(close)
    add("nose", nose)
    if ice:
        add("mane", fleece(base, "body", 171 + variant, close))
        add("mane", fleece(nose, "snout", 791 + variant, close))
    if close:
        for sign in (-1, 1):
            slot = ball(11, 7).place(
                T(SNOUT[-1]) @ T(0.0, 0.045, sign * 0.028) @ S(0.036, 0.012, 0.019)
            )
            add("dark", bind(slot, NOSE + len(SNOUT) - 1))
    for side in (-1, 1):
        ear = pinna(ice, variant, side, close)
        add("ear", ear)
        if ice:
            add("mane", fleece(ear, "ear", 916 + side + variant, close))
        if variant != 3:
            ivory, gum = tusk(ice, side, variant, close)
            add("ivory", ivory)
            add("stone", gum)
        if close:
            socket, globe, flash, lid, lash = eyes(ice, side, variant)
            add("stone", socket)
            add("dark", globe)
            add("light", flash)
            add("stone", lid)
            add("dark", lash)
    if close:
        for i in range(4):
            add("claw", nails(i, track))
    return {dye: join(*parts) for dye, parts in groups.items()}
