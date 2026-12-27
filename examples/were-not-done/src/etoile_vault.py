"""Barrel vaults, archivolts, mouldings, rosettes and spandrel sculpture."""

from etoile_stone import *
from etoile_carving import Studio, human, trumpet, triumph_wing, turn
from etoile_procession import reduce_shape, wreath, ribbon_tie


@lru_cache(None)
def rosette(level):
    # A stone boss with a rim of overlapping, fluted leaves. Each petal
    # rolls toward the observer near its tip, leaving a hollow beneath.
    c = Studio()
    c.add(ball(8, 4), S(0.227, 0.227, 0.211))
    for j in range(8):
        u = j * tau / 8
        m = Z(u)
        y, x = np.mgrid[0.0:1.0:6j, -1.0:1.0:4j]
        leaf = surface(
            (0.081 + 0.261 * np.sin(2.694 * y) ** 0.591) * x,
            0.111 + 0.867 * y,
            0.021 + 0.146 * np.sin(4.05 * y) + 0.144 * x * x - 0.013 * np.cos(pi * 2 * x),
        )
        c.add(leaf, m)
        if level == 0:
            c.add(ball(6, 4), m @ T(0.0, 0.453, 0.111) @ X(-0.091) @ S(0.059, 0.321, 0.093))
            c.add(ball(8, 4), m @ Z(tau / 16) @ T(0.0, 0.249, 0.053) @ S(0.084, 0.167, 0.089))
    return c.cast()


@lru_cache(None)
def caisson(r, angle, step, level):
    # Arch section in polar coordinates. The perimeter of each coffer
    # follows the barrel exactly. +Z points into the space under the vault.
    profile = v(
        [
            (0.999, 0.039),
            (0.946, 0.011),
            (0.837, 0.011),
            (0.802, 0.047),
            (0.799, 0.097),
            (0.761, 0.103),
            (0.746, 0.079),
            (0.703, 0.081),
            (0.641, 0.159),
            (0.624, 0.189),
            (0.584, 0.189),
            (0.579, 0.226),
            (0.0, 0.226),
        ]
    )
    if level > 0:
        profile = profile[[0, 2, 4, 7, 9, 11, 12]]
    corner = v(
        [
            [-1.0, -1.0],
            [1.0, -1.0],
            [1.0, -0.51],
            [1.0, 0.0],
            [1.0, 0.51],
            [1.0, 1.0],
            [-1.0, 1.0],
            [-1.0, 0.51],
            [-1.0, 0.0],
            [-1.0, -0.51],
            [-1.0, -1.0],
        ]
    )
    points = profile[:, None, :1] * corner[None, ...]
    z = profile[:, 1:2]
    u, vv = points.transpose(2, 0, 1)
    theta = angle * 0.5 * vv
    coords = np.stack(
        [u * step * 0.5, (r + z) * np.sin(theta), r - (r + z) * np.cos(theta)], axis=-1
    )
    patches = coords.shape[0] - 1
    sections = coords.shape[1] - 1
    j, i = np.mgrid[0:patches, 0:sections]
    p = np.stack([coords[j, i], coords[j, i + 1], coords[j + 1, i + 1], coords[j + 1, i]], axis=-2)
    f = np.arange(patches * sections)[:, None] * 4 + np.array([0, 1, 2, 0, 2, 3])
    ambient = 0.49 + 0.47 * (1.0 - np.clip(-p[..., 2] / 0.229, 0.0, 1.0))
    return Shape(p, f, ambient=ambient)


def coffers(s, m, r, length, level, main):
    divisions, rows = (11, 11) if main else (7, 9)
    spacing = length / rows
    alpha = pi / divisions
    group = place(
        m,
        [
            Z(alpha * (i + 0.5)) @ T(r, 0.0, (j - (rows - 1) * 0.5) * spacing) @ Y(-pi * 0.5)
            for i in range(divisions)
            for j in range(rows)
        ],
    )
    s.add(caisson(r, alpha, spacing, level), group, SHELL)
    radius = min(spacing, alpha * r) * 0.183
    s.add(rosette(level), group @ T(z=-0.171) @ S(radius), IVORY)
    disc(s, group @ T(z=-0.206), radius * 1.22, 0.059, RECESS, 16)
    if level == 0:
        roll(s, group @ T(z=-0.169), radius * 1.23, 0.019, SHELL, 14, 4)


def architrave(s, m, r, main, level):
    d = 1.0 if main else 0.681
    profile = [
        (0.0, 0.157, 0.41, -0.119, IVORY),
        (0.134, 0.403, 0.329, -0.089, BEDS),
        (0.317, 0.038, 0.291, 0.039, RECESS),
        (0.437, 0.197, 0.31, 0.043, SHELL),
        (0.629, 0.113, 0.349, 0.037, LIGHT),
        (0.713, 0.037, 0.331, 0.033, UMBER),
        (0.749, 0.221, 0.191, 0.011, RECESS),
        (0.971, 0.109, 0.243, 0.023, IVORY),
        (1.061, 0.12, 0.19, 0.037, SHELL),
        (1.151, 0.221, 0.213, 0.091, RECESS),
        (1.347, 0.086, 0.173, 0.147, IVORY),
        (1.403, 0.047, 0.177, 0.09, SHELL),
    ]
    for inner, thickness, extrusion, z, surf in profile:
        s.add(
            arch(
                r + inner * d, r + (inner + thickness) * d, extrusion * d, n=82 if level < 2 else 31
            ),
            m @ T(z=z * d),
            surf,
        )
    # The outer channel has inset stone petals arrayed with their stems radial.
    if level < 2:
        count = 93 if main else 47
        run = place(
            m, [Z((j + 0.5) * pi / count) @ T(r + 1.254 * d, 0.0, 0.213 * d) for j in range(count)]
        )
        s.add(ball(7, 4), run @ S(0.074 * d, 0.104 * d, 0.067 * d), IVORY)
        inner = place(
            m, [Z((j + 0.5) * pi / count) @ T(r + 0.847 * d, 0.0, 0.132 * d) for j in range(count)]
        )
        dress(s, inner, (0.0, 0.0, 0.0), (0.171 * d, 0.183 * d, 0.116 * d), LIGHT)
        # Separate trapezoidal stones terminate at the intrados.
        da = pi / (39 if main else 25)
        wedge = arch(r + 0.041 * d, r + 0.746 * d, 0.036 * d, -da * 0.469, da * 0.469, 3)
        ends = place(m, [Z((i + 0.5) * da) for i in range(round(pi / da))])
        s.add(wedge, ends @ T(z=0.111 * d), SHELL)
    # A rolled acanthus forms the capstone, stepped out from the archivolt.
    key = m @ T(y=r) @ S(d)
    s.add(
        solid([(-0.47, -0.311), (0.47, -0.311), (0.811, 1.667), (-0.811, 1.667)], 0.631),
        key @ T(z=0.197),
        SHELL,
    )
    dress(s, key, (0.0, 1.731, 0.587), (1.896, 0.214, 0.53), LIGHT, 0.013)
    dress(s, key, (0.0, -0.214, 0.546), (1.11, 0.217, 0.279), RECESS, 0.021)
    dress(s, key, (0.0, -0.331, 0.597), (1.02, 0.134, 0.267), IVORY, 0.041)
    if level < 2:
        for i in range(-4, 5):
            p = v(
                [
                    [i * 0.124, -0.124, 0.551],
                    [i * 0.131, 0.431, 0.564],
                    [i * 0.141, 1.003, 0.617],
                    [i * 0.159, 1.343, 0.716],
                    [i * 0.161, 1.51, 0.676],
                    [i * 0.159, 1.563, 0.531],
                ]
            )
            s.add(ribbon(p, [0.041, 0.067, 0.067, 0.087, 0.081, 0.099], 7), key, LIGHT)


@lru_cache(None)
def herald(trumpeter, level):
    c = Studio()
    # Plane of the right-hand spandrel, measured from the arch springing.
    q = T(8.117, 4.991, 0.334) @ Z(0.446) @ S(4.457, 4.594, 2.611)
    a = human(4, 0, 2, ("reach", "hold"), 4, -1.031, -0.017)
    c.add(a, q)
    c.add(ball(14, 8), T(7.941, 4.721, 0.264) @ S(0.333))
    triumph_wing(c, T(6.461, 8.611, 0.184) @ Z(1.941) @ S(0.571, 0.914, 0.691))
    ribbon_tie(
        c,
        [
            (8.263, 4.281, 0.104),
            (7.71, 6.143, 0.717),
            (7.533, 7.531, 0.753),
            (7.987, 8.631, 0.414),
            (8.417, 9.041, 0.097),
        ],
        [0.041, 0.369, 0.51, 0.211, 0.041],
    )
    mouth = q[:3, :3] @ v([-0.054, 0.881, 0.049]) + q[:3, 3]
    if trumpeter:
        trumpet(c, turn(mouth, mouth + v([-1.0, 0.019, 0.034])) @ S(3.977))
    else:
        wreath(c, T(3.911, 8.719, 0.787) @ X(1.117) @ S(0.559))
        c.curve(
            [(6.184, 8.619, 0.673), (5.227, 8.731, 0.746), (4.336, 8.707, 0.777)],
            [0.191, 0.139, 0.111],
            8,
            7,
        )
    mesh = c.cast()
    if level:
        return reduce_shape(mesh, 4281)
    return mesh


def spandrels(s, m, level):
    # A triangular recess under the bed of the frieze carries two opposite
    # figures. Both are silhouettes in the first low-angle shot.
    arch_m = m @ T(y=MAIN_Y)
    dress(s, arch_m, (0.0, 9.319, 0.061), (17.883, 0.193, 0.171), RECESS)
    dress(s, arch_m, (0.0, 9.433, 0.117), (18.077, 0.091, 0.267), IVORY)
    for k in (-1, 1):
        dress(s, arch_m, (k * 8.859, 4.63, 0.081), (0.097, 9.213, 0.151), SHELL)
        x = np.linspace(0.0, pi / 2, 36)
        pts = np.c_[8.783 * np.cos(x), 8.783 * np.sin(x)]
        face0 = solid(np.r_[pts, [[0.0, 9.287], [8.788, 9.287]]], 0.056)
        s.add(face0, arch_m @ S(k, 1.0, 1.0), RECESS)
        if level < 2:
            s.add(herald(k == 1, level), arch_m @ S(k, 1.0, 1.0), IVORY)


def barrel(s, m, r, depth, base, h, w, main, level):
    # A masonry slab with an arched opening carved all the way through.
    o = m @ T(y=base)
    theta = np.linspace(0.0, pi, 83 if main else 46)
    inner = r + (0.197 if level < 2 else 0.0)
    if not main:
        w = max(w, 2.0 * inner + 0.036)
        depth += 0.013
    face0 = solid(
        np.r_[
            np.c_[inner * np.cos(theta), inner * np.sin(theta)],
            [[-w / 2.0, 0.0], [-w / 2.0, h], [w / 2.0, h], [w / 2.0, 0.0]],
        ],
        depth,
    )
    s.add(face0, o, LIME)
    if level < 2:
        coffers(s, o, r, depth, level, main)
    ends = place(o, [T(z=depth * 0.5), Y(pi) @ T(z=depth * 0.5)])
    architrave(s, ends, r, main, level)
    if main:
        spandrels(s, FACES, level)


def vault(s, level):
    barrel(s, I, MAIN_R, 2 * Z_EDGE, MAIN_Y, 33.961 - MAIN_Y, 2 * X_EDGE, True, level)
    # Secondary barrels run only through the breadth of each pier.
    starts = v([T(j * PIER_X, 0.0, 0.0) @ Y(pi / 2) for j in (-1, 1)])
    barrel(s, starts, SIDE_R, PIER_W, SIDE_Y, MAIN_Y - SIDE_Y, SIDE_R * 2.0, False, level)
    foot = place(FLANKS, [T(x=k * (SIDE_R + 0.581)) for k in (-1, 1)])
    dress(s, foot, (0.0, SIDE_Y - 0.143, 0.141), (1.833, 0.286, 0.337), LIGHT)
    dress(s, foot, (0.0, SIDE_Y - 0.337, 0.074), (1.681, 0.183, 0.217), RECESS)
    dress(s, foot, (0.0, 10.119, 0.053), (1.361, 7.951, 0.119), SHELL)
    dress(s, foot, (0.0, 10.119, 0.104), (0.891, 7.951, 0.133), BEDS)
