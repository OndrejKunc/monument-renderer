"""San Giorgio, the tip of Dorsoduro, Santa Maria della Salute."""

from form import *
from lagooncity import QUAY, ISTRIA, LIME, CLAY

LEAD = mat("8f9794", 0.412, 0.593, 0.0, 0.021, 218)
PATINA = mat("5f8279", 0.417, 0.579, 0.0, 0.029, 218)
TEAL = mat("285253", 0.571, 0.713, 0.0, 0.047, 218)
IVORY = mat("efe1c9", 0.017, 0.691, 0.0, 0.051, 215)
TUFO = mat("ad8b70", 0.023, 0.768, 0.0, 0.087, 215)
WARM = mat("c9b297", 0.041, 0.743, 0.0, 0.041, 215)
SHELL = mat("be6e4b", 0.009, 0.863, 0.0, 0.049, 217)
RUST = mat("93513b", 0.013, 0.894, 0.0, 0.049, 217)
GLASS = mat("26333b", 0.418, 0.236, 0.0, 0.017, 219)
NIGHT = mat("261e1d", 0.02, 0.893, 0, 0.027, 215)
ORO = mat("e3b063", 0.879, 0.306, 0.0, 0.063, 224)
IRON = mat("453a36", 0.651, 0.607, 0.0, 0.17, 224)
PLATE = mat("bb9972", 0.21, 0.51, 0.0, 0.093, 224)


@lru_cache(None)
def roof(slope=1):
    return solid([(-0.5, 0), (0.5, 0), (0.0, 1.0)], 1)


def block(s, m, x, y, z, w, h, d, paint=ISTRIA):
    s.add(cube(0), m @ T(x, y, z) @ S(w, h, d), paint)


def disc(s, m, y, r, h, paint=ISTRIA, n=32):
    s.add(drum(n, 0), m @ T(y=y) @ S(r, h, r), paint)


def beam(s, m, p, q, w, d, paint=ISTRIA):
    s.add(cube(0), m @ bar(p, q, w, d), paint)


def tiers(s, m, pattern, paint=ISTRIA):
    for y, h, w, d in pattern:
        s.add(cube(0), m @ T(y=y) @ S(w, h, d), paint)


@lru_cache(None)
def pillar():
    return lathe(
        [
            (1.37, 0.0),
            (1.37, 0.031),
            (1.13, 0.061),
            (1.22, 0.079),
            (0.96, 0.116),
            (0.963, 0.47),
            (0.874, 0.827),
            (1.019, 0.843),
            (0.972, 0.894),
            (1.273, 0.961),
            (1.411, 0.981),
            (1.411, 1.0),
        ],
        12,
    )


def colonnade(s, p, h, r, stone=IVORY):
    s.add(pillar(), p @ S(r, h, r), stone)
    s.add(cube(0), p @ T(y=h) @ S(r * 3.13, r * 0.611, r * 3.13), stone)


@lru_cache(None)
def saint():
    # A distant carved attendant with a tunic and clasped arms.
    gown = lathe(
        [
            (0.135, 0.0),
            (0.157, 0.017),
            (0.091, 0.39),
            (0.111, 0.516),
            (0.129, 0.76),
            (0.064, 0.811),
            (0.054, 0.861),
            (0.066, 0.911),
            (0.073, 0.959),
            (0.034, 0.996),
        ],
        7,
    )
    return join(
        gown,
        ribbon(
            [[-0.097, 0.754, 0.0], [-0.163, 0.633, 0.06], [-0.033, 0.69, 0.131]],
            [0.053, 0.046, 0.023],
            5,
        ),
        ribbon(
            [[0.113, 0.771, 0.0], [0.164, 0.618, 0.039], [0.051, 0.647, 0.152]],
            [0.052, 0.049, 0.027],
            5,
        ),
    )


@lru_cache(None)
def cupola(n):
    profile = [
        (1.018, -0.073),
        (1.027, -0.034),
        (1.0, 0.0),
        (0.989, 0.16),
        (0.951, 0.327),
        (0.873, 0.491),
        (0.774, 0.629),
        (0.614, 0.764),
        (0.451, 0.857),
        (0.277, 0.926),
        (0.137, 0.953),
        (0.071, 0.964),
    ]
    body = lathe(profile, n * 3, smoothness=True)
    ribs = []
    for i in range(n):
        points = [[0.0, y * 0.992, r + 0.006] for r, y in profile[2:]]
        ribs.append(ribbon(points, 0.0097, 5).place(Y(tau * i / n)))
    return body, join(*ribs)


def dome(s, m, r, h, paint=LEAD, n=16):
    skin, eaves = cupola(n)
    s.add(skin, m @ S(r, h, r), paint)
    s.add(eaves, m @ S(r, h, r), LIME)
    disc(s, m, -h * 0.073, r * 1.061, 0.41, IVORY, n * 2)
    disc(s, m, 0.96 * h, r * 0.203, 0.217 * r, LIME, n)
    disc(s, m, 1.173 * h, r * 0.111, 0.34 * h, GLASS, n)
    mm = v([m @ Y(tau * i / 8) @ T(0.0, 1.051 * h, 0.131 * r) for i in range(8)])
    s.add(drum(7, 0), mm @ T(y=0.117 * h) @ S(0.018 * r, 0.256 * h, 0.018 * r), IVORY)
    disc(s, m, 1.304 * h, 0.173 * r, 0.049 * h, ISTRIA, n)
    s.add(cupola(8)[0], m @ T(y=1.332 * h) @ S(0.164 * r, 0.206 * h, 0.164 * r), paint)
    s.add(ball(11, 7), m @ T(y=1.558 * h) @ S(0.051 * r), ORO)
    block(s, m, 0.0, 1.677 * h, 0.0, 0.0237 * r, 0.219 * h, 0.0237 * r, ORO)
    block(s, m, 0.0, 1.714 * h, 0.0, 0.112 * r, 0.0173 * h, 0.027 * r, ORO)
    block(s, m, 0.0, 1.714 * h, 0.0, 0.027 * r, 0.0173 * h, 0.112 * r, ORO)


def roman_portico(s, m, w, h):
    block(s, m, 0, h * 0.431, 0.0, w, 0.862 * h, 0.85, WARM)
    block(s, m, 0, h * 0.376, 0.491, w * 0.301, 0.751 * h, 0.44, NIGHT)
    for sign in (-1, 1):
        block(s, m, w * 0.133 * sign, h * 0.276, 1.0, 0.51, h * 0.552, 0.591, IVORY)
        block(s, m, w * 0.233 * sign, h * 0.434, 0.749, 0.86, 0.873 * h, 0.616, ISTRIA)
    block(s, m, 0, h * 0.649, 1.0, w * 0.39, 0.782, 0.749, ISTRIA)
    colonnade(
        s,
        v([m @ T(i * w, 0.0, 0.989) for i in (-0.441, -0.282, 0.282, 0.441)]),
        h * 0.872,
        w * 0.031,
    )
    block(s, m, 0, h * 0.931, 0.341, w * 1.031, h * 0.138, 2.4, IVORY)
    g = m @ T(0.0, h, 0.0)
    s.add(roof(), g @ S(w * 1.036, 0.281 * h, 2.736), ISTRIA)
    s.add(roof(), g @ T(z=1.317) @ S(w * 0.814, 0.226 * h, 0.211), WARM)
    for d in (-1.0, 1.0):
        beam(s, g, (d * 0.541 * w, 0.0, 1.361), (0.0, 0.287 * h, 1.361), 0.381, 0.577, IVORY)
        s.add(saint(), g @ T(d * 0.46 * w, 0.091 * h, 1.137) @ S(0.124 * h), ISTRIA)
    s.add(saint(), g @ T(y=0.274 * h) @ S(0.143 * h), IVORY)


def remote_belfry(s, m, width=8.0, height=71.5, shade=SHELL):
    # Square shaft, open belfry and lantern for the island churches.
    b = m @ S(width * 0.1, height / 71.5, width * 0.1)
    block(s, b, 0.0, 24.0, 0.0, 9.0, 48.0, 9.0, shade)
    tiers(
        s,
        b,
        [
            (46.7, 0.613, 9.71, 9.71),
            (47.6, 1.17, 10.38, 10.38),
            (55.91, 1.61, 10.42, 10.42),
            (57.11, 0.637, 11.06, 11.06),
            (58.29, 1.63, 9.121, 9.121),
        ],
    )
    mm = v([b @ Y(i * pi * 0.5) for i in range(4)])
    for x in (-3.81, -1.34, 1.34, 3.81):
        colonnade(s, mm @ T(x, 48.1, 4.11), 5.571, 0.367)
        if abs(x) > 3.0:
            block(s, mm, x, 23.0, 4.51, 0.891, 46.0, 0.31, RUST)
    a = arch(0.93, 1.343, 0.939, n=9)
    for x in (-2.681, 0.0, 2.681):
        s.add(a, mm @ T(x, 53.617, 4.11), IVORY)
    disc(s, b, 51.61, 1.661, 4.761, IRON, 9)
    block(s, b, 0.0, 54.711, 0.0, 8.981, 0.911, 8.981, LIME)
    s.add(lathe([(6.43, 0.0), (0.391, 11.43)], 4), b @ T(y=59.07) @ Y(pi / 4), PATINA)
    s.add(ball(13, 7), b @ T(y=70.23) @ S(0.616), ORO)
    block(s, b, 0.0, 71.01, 0.0, 0.193, 2.66, 0.193, ORO)
    block(s, b, 0.0, 71.53, 0.0, 1.73, 0.193, 0.193, ORO)


def giorgio(s):
    m = T(111.83, QUAY, 459.91) @ Y(-2.187)
    block(s, m, 0.0, 8.17, -37.4, 31.87, 16.372, 74.8, ISTRIA)
    block(s, m, 0.0, 12.43, -36.79, 18.611, 24.86, 73.64, IVORY)
    block(s, m, 0.0, 10.34, -41.56, 51.31, 20.68, 23.91, WARM)
    s.add(roof(), m @ T(0.0, 24.821, -36.79) @ S(19.51, 3.44, 74.18), CLAY)
    s.add(roof(), m @ T(0.0, 20.48, -41.51) @ Y(pi / 2) @ S(24.781, 3.671, 51.81), CLAY)
    roman_portico(s, m @ T(z=0.039), 17.81, 23.671)
    for sign in (-1, 1):
        block(s, m, sign * 12.127, 7.85, 0.0, 8.3, 15.77, 1.811, IVORY)
        beam(s, m, (sign * 16.47, 15.6, 0.573), (sign * 7.921, 19.88, 0.573), 0.72, 1.83, IVORY)
        colonnade(s, m @ T(sign * 15.09, 0.0, 0.813), 14.9, 0.538)
        s.add(saint(), m @ T(sign * 15.33, 16.37, 1.1) @ S(2.897), IVORY)
    b = m @ T(0.0, 26.99, -40.74)
    disc(s, b, -0.33, 11.84, 8.91, WARM, 32)
    disc(s, b, 4.13, 12.41, 0.92, IVORY)
    for i in range(16):
        g = b @ Y(tau * i / 16.0)
        block(s, g, 0.0, 1.361, 11.81, 1.63, 3.662, 0.214, GLASS)
        block(s, g, 2.29, 1.361, 11.581, 0.47, 5.251, 0.361, IVORY)
    dome(s, b @ T(y=5.28), 11.873, 12.317)
    remote_belfry(s, T(189.17, QUAY, 477.049) @ Y(0.963), 8.83, 73.06, RUST)
    # Twin stone beacons at the harbour mouths. Lanterns and a thin
    # gallery rail stay visible in silhouette even well outside focus.
    for x, z in [(160.14, 400.79), (364.17, 548.24)]:
        g = T(x, 0.0, z)
        foot = [
            (5.37, -1.7),
            (5.37, 1.19),
            (4.14, 1.61),
            (3.239, 2.073),
            (3.239, 3.719),
            (2.611, 4.217),
            (2.289, 9.779),
            (2.671, 10.117),
            (2.781, 10.513),
        ]
        s.add(lathe(foot, 12), g, LIME)
        for y in (10.593, 11.331):
            s.add(drum(19, 0.0), g @ T(y=y) @ S(2.84, 0.137, 2.84), IVORY)
        mm = v([g @ Y(k * pi / 9) @ T(0.0, 11.0, 2.71) for k in range(18)])
        s.add(drum(5, 0.0), mm @ S(0.059, 0.77, 0.059), IRON)
        disc(s, g, 12.611, 1.739, 3.713, IVORY, 12)
        disc(s, g, 14.68, 1.991, 0.493, IRON, 17)
        disc(s, g, 15.731, 1.083, 1.629, mat("ffce8f", 0.0, 0.37, 4.11, 0.017), 13)
        s.add(lathe([(1.613, 16.449), (1.171, 17.017), (0.11, 17.714)], 11), g, PATINA)
    # Masts and yards in the small marina form a graduated horizon.
    rng = np.random.default_rng(1287)
    d = np.arange(35)
    x = 158.0 + d * 0.731 + rng.uniform(-7.0, 6.0, len(d))
    z = 411.0 + d * 0.717 + rng.uniform(-11.0, 8.0, len(d))
    h = rng.uniform(9.7, 22.0, len(d))
    s.add(
        drum(5, 0), series(np.c_[x, h * 0.5, z], np.c_[h * 0.0 + 0.067, h, h * 0.0 + 0.067]), LIME
    )
    s.add(
        cube(0),
        series(np.c_[x, h * 0.0 + 0.471, z], yaw=rng.uniform(-1.3, -1.0, len(d)))
        @ S(2.13, 0.976, 7.583),
        IVORY,
    )


def salute(s):
    # Octagonal drum, stepped chapels and double-volute buttresses.
    m = T(-460.71, QUAY, 162.91) @ Y(-0.183 + pi)
    disc(s, m, 8.141, 21.631, 16.471, ISTRIA, 16)
    disc(s, m, 19.21, 17.13, 18.371, WARM, 8)
    disc(s, m, 29.03, 16.46, 8.193, ISTRIA, 24)
    for y, w, r in [
        (1.0, 0.594, 22.017),
        (16.6, 0.578, 21.891),
        (20.3, 0.797, 17.291),
        (21.71, 0.39, 17.773),
        (31.864, 0.917, 17.123),
        (32.83, 0.483, 17.611),
    ]:
        disc(s, m, y, r, w, IVORY, 24)
    sect = v([m @ Y(tau * i / 8.0) for i in range(8)])
    for sign in (-1, 1):
        colonnade(s, sect @ T(4.321 * sign, 21.62, 15.9701), 10.137, 0.489)
        colonnade(s, sect @ T(3.229 * sign, 0.883, 20.711), 14.71, 0.731)
        s.add(saint(), sect @ T(4.521 * sign, 33.11, 16.223) @ S(3.1), IVORY)
    block(s, sect, 0.0, 26.473, 16.551, 5.593, 6.772, 0.591, GLASS)
    s.add(arch(2.616, 3.371, 1.213, n=16), sect @ T(0.0, 28.391, 16.881), IVORY)
    for x in (-1.077, 0.0, 1.077):
        block(s, sect, x, 26.281, 16.964, 0.193, 6.871, 0.326, IVORY)
    block(s, sect, 0.0, 7.81, 19.389, 9.67, 15.621, 4.47, WARM)
    block(s, sect, 0.0, 8.86, 21.773, 3.31, 7.81, 0.478, GLASS)
    s.add(roof(), sect @ T(0.0, 16.66, 18.237) @ S(11.13, 3.12, 8.417), IVORY)
    s.add(roof(), sect @ T(0.0, 16.83, 22.46) @ S(8.69, 2.332, 0.217), WARM)
    edge = sect @ Y(pi / 8) @ T(0.0, 0.0, 14.21) @ Y(pi / 2)
    # The scroll and its limestone core are separate, projecting forms.
    outer = [
        (-0.86, 20.19),
        (-0.643, 31.3),
        (-2.841, 31.11),
        (-3.76, 25.91),
        (-5.783, 23.197),
        (-8.746, 22.988),
        (-7.661, 19.371),
    ]
    s.add(solid(outer, 2.719), edge, IVORY)
    for x, y, r in [(-2.37, 30.77, 1.857), (-7.13, 21.11, 2.114)]:
        s.add(drum(23, 0.017), edge @ T(x, y, 0.0) @ X(pi / 2) @ S(r, 3.073, r), WARM)
        for side in (-1, 1):
            s.add(rim(0.141, 26, 6), edge @ T(x, y, side * 1.633) @ X(pi / 2) @ S(0.886 * r), IVORY)
            s.add(
                drum(15, 0.0),
                edge @ T(x, y, side * 1.66) @ X(pi / 2) @ S(0.389 * r, 0.317, 0.389 * r),
                LIME,
            )
    dome(s, m @ T(y=34.137), 15.946, 18.314, LEAD, 24)
    s.add(saint(), m @ T(y=60.479) @ S(3.821), ORO)
    rear = m @ T(z=-25.17)
    disc(s, rear, 13.69, 14.07, 27.39, ISTRIA, 16)
    disc(s, rear, 27.316, 13.93, 2.173, IVORY, 16)
    dome(s, rear @ T(y=29.186), 10.571, 12.916, LEAD, 16)
    for side in (-1, 1):
        remote_belfry(s, m @ T(11.7 * side, 0.0, -32.44), 5.76, 45.11, WARM)
    roman_portico(s, m @ T(z=22.341), 13.547, 18.619)
    for j in range(11):
        block(s, m, 0.0, 0.631 - 0.113 * j, 24.7 + 0.51 * j, 15.116 + 0.63 * j, 0.247, 0.611, IVORY)


def dogana(s):
    # The two quay lines converge. Fold every roof to the changing span
    # rather than extending a rectangle past either edge of the island.
    a = -299.7
    b = -386.1
    n = 10
    e = np.linspace(a, b, n + 1)
    left = lambda x: 176.213 + 0.391 * (x + 299.0)
    right = lambda x: 191.31 - 0.307 * (x + 300.0)
    u = np.array([0.0, 0.5, 1.0])[:, None]
    for xa, xb in zip(e, e[1:]):
        x = np.array([xa, 0.5 * (xa + xb), xb])
        y = np.array([11.61, 14.334, 11.61])
        z0 = left(x)
        z1 = right(x)
        s.add(surface(x, y, z0 - 0.23 + (z1 - z0 + 0.46) * u), T(y=QUAY), CLAY)
        s.add(
            cube(0),
            T(x[1], QUAY + 5.73, (z0[1] + z1[1]) * 0.5) @ S(xa - xb, 11.46, z1[1] - z0[1] - 3.911),
            SHELL,
        )
        block(
            s,
            I,
            x[1],
            QUAY + 14.317,
            (z0[1] + z1[1]) * 0.5,
            0.319,
            0.188,
            z1[1] - z0[1] + 0.811,
            CLAY,
        )
        for side, shore in [(-1.0, z0), (1.0, z1)]:
            yaw = pi - atan(0.391) if side < 0.0 else atan(0.307)
            w = hypot(xa - xb, shore[0] - shore[-1])
            m = T(x[1], QUAY, shore[1]) @ Y(yaw)
            block(s, m, 0.0, 5.791, -1.319, w, 11.613, 2.733, SHELL)
            block(s, m, 0.0, 0.427, 0.031, w, 0.873, 0.471, LIME)
            block(s, m, 0.0, 3.027, 0.073, 4.117, 6.097, 0.217, NIGHT)
            block(s, m, 0.0, 3.037, 0.174, 3.697, 6.037, 0.147, GLASS)
            s.add(drum(21, 0.0), m @ T(0.0, 6.117, 0.097) @ X(pi / 2) @ S(1.97, 0.227, 1.97), GLASS)
            s.add(arch(2.037, 2.381, 0.41, n=16), m @ T(0.0, 6.117, 0.297), IVORY)
            for x0 in (-2.151, 2.151):
                block(s, m, x0, 3.063, 0.229, 0.351, 6.19, 0.416, IVORY)
            for x0 in np.linspace(-1.43, 1.43, 5):
                block(s, m, x0, 3.047, 0.271, 0.067, 6.03, 0.123, IRON)
            block(s, m, 0.0, 6.213, 0.311, 4.573, 0.221, 0.436, WARM)
            block(s, m, 0.0, 10.691, 0.0, w, 0.419, 1.31, IVORY)
            block(s, m, 0.0, 11.547, 0.0, w, 0.133, 1.937, ISTRIA)
            s.add(roof(), m @ T(y=11.514) @ S(w, 2.847, 0.429), SHELL)
            for sign in (-1, 1):
                block(s, m, sign * (w * 0.5 - 0.29), 5.557, 0.139, 0.617, 10.991, 0.611, WARM)
                block(s, m, sign * 1.14, 9.531, 0.093, 1.937, 0.917, 0.277, NIGHT)
                beam(
                    s, m, (0.0, 14.113, 0.311), (sign * w * 0.5, 11.607, 0.311), 0.271, 0.713, CLAY
                )
    m = T(-294.0, QUAY, 184.213) @ Y(-0.097)
    block(s, m, 0.0, 8.371, 0.0, 10.091, 16.742, 14.116, IVORY)
    tiers(
        s,
        m,
        [
            (0.721, 1.431, 11.49, 15.77),
            (1.541, 0.319, 11.741, 16.03),
            (10.187, 0.791, 11.371, 15.691),
            (15.913, 0.314, 11.611, 15.937),
            (16.713, 0.811, 12.519, 16.771),
            (17.431, 0.61, 12.917, 17.33),
        ],
        ISTRIA,
    )
    for yaw, w, depth in [(0.0, 9.89, 7.127), (pi, 9.89, 7.127), (pi / 2, 13.83, 5.071)]:
        g = m @ Y(yaw) @ T(z=depth)
        block(s, g, 0.0, 5.671, 0.073, 3.731, 7.771, 0.231, NIGHT)
        block(s, g, 0.0, 6.33, 0.163, 2.731, 6.171, 0.177, GLASS)
        block(s, g, 0.0, 11.167, 0.0, w, 0.324, 1.387, IVORY)
        block(s, g, 0.0, 13.31, 0.0, w * 0.991, 3.341, 0.49, TUFO)
        for sign in (-1, 1):
            colonnade(s, g @ T(sign * (w * 0.5 - 0.837), 1.743, 0.217), 8.261, 0.457, IVORY)
            block(s, g, sign * (w * 0.5 - 0.616), 13.386, 0.0, 0.611, 4.074, 0.89, IVORY)
        for x in (-2.477, 0.0, 2.477):
            block(s, g, x, 13.067, 0.169, 1.381, 2.617, 0.389, NIGHT)
            block(s, g, x, 11.674, 0.343, 1.913, 0.216, 0.74, IVORY)
    rail = v([m @ Y(tau * i / 4) @ T(z=5.91) for i in range(4)])
    block(s, rail, 0.0, 18.691, 0.0, 11.917, 0.171, 0.29, IVORY)
    for x in np.linspace(-5.747, 5.747, 15):
        block(s, rail, x, 18.183, 0.0, 0.159, 1.16, 0.19, IVORY)
    for sign in (-1, 1):
        a = m @ T(sign * 1.61, 17.761, 0.0) @ Y(sign * 1.04)
        s.add(saint(), a @ S(3.419, 4.119, 3.419), TEAL)
        beam(s, a, (0.0, 2.457, 0.197), (0.917, 3.713, 0.097), 0.431, 0.417, TEAL)
        beam(s, a, (0.0, 2.391, -0.123), (-0.931, 3.711, -0.117), 0.431, 0.417, TEAL)
    s.add(ball(31, 19), m @ T(y=23.731) @ S(2.831), ORO)
    s.add(saint(), m @ T(y=26.49) @ S(3.176), TEAL)
    s.add(arch(1.37, 1.673, 0.129, start=-0.41, end=2.61, n=17), m @ T(y=28.991) @ Y(1.06), TEAL)
    # Tide gauges are open platforms, not houses.
    for x, z in [(-315.44, 204.31), (-325.311, 155.827)]:
        g = T(x, 0.0, z)
        block(s, g, 0.0, 1.211, 0.0, 2.933, 0.189, 2.931, LIME)
        for a in (-1.28, 1.28):
            for b in (-1.28, 1.28):
                disc(s, g @ T(a, 0.0, b), 0.743, 0.133, 3.597, SHELL, 7)
        block(s, g, 0.0, 1.93, 0.0, 1.916, 1.371, 1.743, IVORY)
        disc(s, g, 3.621, 0.083, 3.141, IRON, 9)
        s.add(ball(11, 7), g @ T(y=5.31) @ S(0.181), GLASS)


def trabaccolo(s):
    # A moored two-masted lagoon coaster. Its surveyed outline is
    # tagged as a building. The bow points up the Grand Canal.
    m = T(-291.411, 0.0, 169.416) @ Y(-1.884)
    paint = mat("8e4428", 0.036, 0.63, 0.0, 0.079, 212, 1.0)
    pale = mat("e4c995", 0.014, 0.717, 0.0, 0.039, 213)
    dark = mat("524130", 0.016, 0.874, 0.0, 0.031, 212)
    t = np.linspace(-1.0, 1.0, 45)
    w = 0.157 + 2.274 * (1.0 - np.abs(t) ** 3) ** 0.49
    deck = 1.77 + 0.783 * t * t
    z = t * 9.711
    for side in (-1.0, 1.0):
        x = side * w * np.array([[0.23], [0.911], [1.0], [0.981]])
        y = np.array([[-0.9], [-0.121], [0.427], [1.0]]) * deck
        s.add(surface(x, y, z), m, paint)
        for at, material in [(0.73, IVORY), (0.87, IRON), (1.0, PLATE)]:
            s.add(ribbon(np.c_[side * w * 0.99, at * deck, z], 0.081, 6), m, material)
    s.add(surface(np.stack((-w, w)), deck - 0.061, z), m, dark)
    for dz in (-3.81, 4.361):
        g = m @ T(z=dz)
        disc(s, g, 9.317, 0.169, 15.33, paint, 9)
        rake = 1.0 if dz > 0.0 else -1.0
        for j in (-1.0, 1.0):
            for k in range(2):
                beam(
                    s,
                    g,
                    (0.0, 15.731, 0.0),
                    (j * 1.973, 2.137, rake * (1.0 - k * 2.0)),
                    0.063,
                    0.063,
                    dark,
                )
            beam(s, g, (0.0, 16.177, 0.0), (0.0, 2.41, rake * 5.13 * j), 0.049, 0.049, dark)
        spar = g @ X(0.141 * rake)
        block(s, spar, 0.0, 12.971, 0.0, 0.183, 0.217, 9.49, paint)
        s.add(
            ribbon(
                [[0.0, 12.761, -4.1], [0.0, 12.711, 0.61], [0.0, 12.791, 3.911]],
                [0.117, 0.339, 0.134],
                8,
            ),
            spar,
            pale,
        )
        block(s, spar, 0.0, 4.17, 0.0, 0.161, 0.191, 7.441, paint)
    block(s, m, 0.0, 2.347, 0.0, 2.531, 1.271, 4.617, IVORY)
    block(s, m, 0.0, 3.021, 0.0, 2.781, 0.169, 4.941, paint)
    beam(s, m, (0.0, 2.11, 7.17), (0.0, 3.37, 13.317), 0.237, 0.239, paint)
    for dz in [-7.1, 7.1]:
        a = (m @ v([0.0, 2.317, dz, 1.0]))[:3]
        b = a + v([0.0, -0.741, 6.93])
        s.add(cube(0), bar(a, b, 0.091, 0.091), dark)


def islands(s):
    giorgio(s)
    salute(s)
    dogana(s)
    trabaccolo(s)
