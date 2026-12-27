"""The last light in the upper gallery. A mechanical armillary with a fixed sun."""

from stacks import *
from embers import spray

SUN_PT = (0.0, 11.714, -62.0)
track = mat("244664", 0.486, 0.37, 0.0, 0.194, 421)
brunished = mat("703419", 0.766, 0.316, 0.0, 0.457, 421)


def armillary(s):
    root = s.parent
    s.under(s.group(T(SUN_PT)))
    base = s.parent
    # The stone plinth starts at the top step.
    for y, h, r, col in [
        (-21.817, 1.539, 9.117, rosewood),
        (-20.914, 0.718, 8.817, cornice),
        (-20.46, 0.344, 8.91, patina),
        (-19.658, 1.411, 7.991, ebony),
        (-18.733, 0.638, 7.517, rosewood),
        (-17.86, 1.143, 7.284, ebony),
        (-17.213, 0.263, 7.103, dullgold),
        (-16.96, 0.325, 6.886, walnut),
    ]:
        s.cyl((0.0, y, 0.0), r, h, col, n=122)
    s.add(
        lathe(
            [
                (1.036, -18.231),
                (3.021, -17.671),
                (3.153, -17.121),
                (2.817, -16.611),
                (2.189, -15.103),
                (1.318, -14.873),
                (1.121, -14.317),
                (1.123, -10.31),
                (1.381, -10.17),
                (1.384, -9.463),
                (1.012, -8.836),
                (0.647, -8.31),
                (0.514, -1.44),
                (0.389, -0.974),
            ],
            94,
            18,
            0.05,
        ),
        I,
        patina,
    )
    for y, r, t in [
        (-15.27, 2.526, 0.19),
        (-14.277, 1.367, 0.263),
        (-11.821, 1.213, 0.223),
        (-10.46, 1.297, 0.277),
        (-8.317, 0.799, 0.127),
        (-2.01, 0.611, 0.113),
        (-0.947, 0.782, 0.091),
    ]:
        s.hoop((0, y, 0), r, t, horn, n=112)
    # Spatially separated cradle and meridian so none of the tracks overlap.
    for k in range(4):
        m = Y(k * tau / 4 + pi / 4)
        s.add(
            lathe(
                [
                    (1.319, -16.931),
                    (1.423, -16.674),
                    (1.231, -15.761),
                    (0.911, -15.521),
                    (0.77, -9.327),
                    (0.54, -8.311),
                    (0.31, -7.41),
                ],
                30,
            ),
            m @ T(x=5.351),
            brunished,
        )
        s.add(ball(36, 19), m @ T(5.351, -7.241, 0.0) @ S(0.937), horn)
        s.add(rim(0.113, 32, 7), m @ T(5.351, -14.677, 0.0) @ S(0.932), brass)
    s.hoop((0, -7.381, 0), 5.41, 0.335, horn)
    s.add(arch(11.234, 12.208, 0.577, -pi, pi, 196), Z(0.417), track)
    # Thin, polished rim and time graduations.
    for r in (11.241, 12.183):
        edge(s, r, 0.157, 0.341, bright, 236)
    for k in (0.0, 0.5):
        h = 0.343 if k else 0.521
        s.add(cube(0.016, 1), array(180, y=11.623, z=0.307, phase=k) @ S(0.046, h, 0.051), dullgold)
    for k in range(12):
        m = Z((k + 0.5) * tau / 12.0) @ T(0.0, 11.689, 0.364)
        s.add(ball(12, 9), m @ S(0.361, 0.371, 0.12), basalt)
        s.add(star(), m @ Z(-tau * (k + 0.5) / 12.0) @ T(z=0.122) @ S(0.296, 0.296, 0.14), bright)
    for a, r in [(54.0, 10.491), (83.0, 9.818), (126.0, 8.88), (162.0, 7.87)]:
        s.under(
            s.group(lambda c, a=a: Z(0.397) @ Y(a * rad - 0.134 * (c.t - 118.2)) @ X(pi / 2), base)
        )
        s.add(wheel(1.0 - 0.196 / r, 167), S(r, 0.524, r), horn)
        s.hoop((0.0, 0.229, 0.0), r, 0.091, dullgold, n=134)
        s.hoop((0.0, -0.229, 0.0), r, 0.091, bright, n=134)
        s.under(base)
    # Inclined ecliptic with motive gears. The suspension below the central
    # globe is strong enough to support it from all viewing angles.
    s.under(s.group(Z(0.397) @ X(-0.239)))
    tic = s.parent
    s.add(wheel(0.976, 221), S(13.811, 1.142, 13.811), patina)
    for y in [-0.573, -0.386, 0.386, 0.573]:
        s.hoop((0, y, 0), 13.811, 0.051, bright, n=214)
    ticks = v(
        [
            Y(k * tau / 144) @ T(z=13.853) @ S(0.109, 0.811 if k % 3 == 0 else 0.427, 0.141)
            for k in range(144)
        ]
    )
    s.add(cube(0.086, 1), ticks, dullgold)
    s.cyl((0.0, 0.0, 0.0), 0.166, 28.124, brass, n=56)
    s.add(ball(36, 18), T(y=13.473) @ S(0.741, 1.456, 0.741), horn)
    s.add(ball(36, 18), T(y=-13.814) @ S(0.911), horn)
    # Small enamelled orbits.
    for i, (r, h, sz, speed, k, color) in enumerate(
        [
            (6.873, -2.61, 0.881, 0.74, 2.973, track),
            (4.746, -2.19, 0.686, -0.941, 5.886, brunished),
            (3.0, -1.947, 0.376, 0.863, 4.617, bright),
        ]
    ):
        s.under(
            s.group(lambda c, h=h, speed=speed, k=k: T(y=h) @ Y((c.t - 118.0) * speed + k), tic)
        )
        s.hoop((0.0, 0.0, 0.0), r, 0.041, bright, n=121)
        s.cyl((0.0, 0.0, 0.0), 0.531, 0.319, dullgold, n=41)
        s.link((0.0, 0.0, 0.0), (r, 0.0, 0.0), 0.061, horn, n=12)
        s.cyl((r, 0.394, 0.0), 0.066, 1.211, brass, n=16)
        s.add(ball(43, 27), T(r, 1.17, 0.0) @ S(sz), color)
        s.hoop((r, 1.17, 0.0), sz, 0.026, bright, n=58)
        s.add(ball(14, 9), T(r, 1.17 + sz, 0.0) @ S(0.116), brass)
    s.under(base)
    s.add(ball(92, 54), I @ S(0.851), orb)
    s.under(root)


def volume(s, at, size, jacket):
    m = at @ S(size)
    s.add(cube(0.034, 1), m @ T(y=0.497) @ S(0.951, 0.791, 0.959), paperold)
    s.add(cube(0.016, 1), m @ T(y=0.066) @ S(1.0, 0.112, 1.0), jacket)
    s.add(cube(0.016, 1), m @ T(y=0.924) @ S(1.0, 0.119, 1.0), jacket)
    s.add(cube(0.076), m @ T(0, 0.499, 0.461) @ S(1.0, 0.987, 0.123), jacket)
    for k in (-0.386, -0.286, 0.286, 0.386):
        s.add(cube(0.087, 1), m @ T(k, 0.494, 0.523) @ S(0.009, 0.896, 0.008), dullgold)
    s.add(cube(0.061), m @ T(0.0, 0.499, 0.532) @ S(0.443, 0.719, 0.007), pitch)
    s.add(cube(0.076), m @ T(0.0, 0.499, 0.537) @ S(0.34, 0.066, 0.002), trim)
    for k in (-1, 1):
        for j in (0, 1):
            s.add(
                cube(0),
                m @ T(0.0, 0.50 + k * (0.411 - 0.089 * j), 0.525) @ S(0.819, 0.027, 0.003),
                trim,
            )
            s.add(cube(0), m @ T(0.0, 1.001, 0.33 * k - 0.019 * j) @ S(0.844, 0.004, 0.012), patina)
        s.add(cube(0), m @ T(0.407 * k, 1.002, 0.0) @ S(0.006, 0.003, 0.669), trim)
        s.add(cube(0), m @ T(0.378 * k, 1.002, 0.0) @ S(0.003, 0.003, 0.637), trim)
    for k in range(14):
        s.add(cube(0), m @ T(0.0, 0.141 + 0.054 * k, -0.05) @ S(0.952, 0.007, 0.846), tanned)


def dais(s, detail):
    s.box((0.0, -2.707, -0.647), (18.616, 0.731, 9.617), rosewood, 0.024)
    s.box((0.0, -3.314, -0.647), (17.91, 0.413, 9.316), walnut, 0.014)
    s.box((0.0, -3.122, -0.647), (17.97, 0.111, 9.395), dullgold, 0.019)
    s.box((0.0, -3.927, -0.647), (17.673, 1.013, 8.71), ebony, 0.041)
    for i in (-1, 1):
        for j in (-1, 1):
            x = i * 7.68
            z = j * 3.68 - 0.645
            s.add(
                lathe(
                    [
                        (0.913, BASE),
                        (0.941, -10.873),
                        (0.717, -10.411),
                        (0.634, -9.868),
                        (0.467, -8.431),
                        (0.537, -7.271),
                        (0.836, -6.146),
                        (0.751, -5.911),
                        (0.591, -5.112),
                        (0.841, -4.571),
                        (0.868, -3.993),
                    ],
                    48,
                    8,
                    0.073,
                ),
                T(x, 0, z),
                walnut,
            )
            for y, r in [(-10.911, 0.931), (-5.71, 0.827), (-4.638, 0.861)]:
                s.hoop((x, y, z), r, 0.084, trim, n=36)
        if detail:
            for j in range(5 if i == 1 else 3):
                volume(
                    s,
                    T(i * (6.116 + 0.387 * sin(j * 4.727)), -2.337 + j * 0.491, 0.141 * i)
                    @ Y(0.16 * cos(j * 7.117)),
                    (3.627, 0.481, 3.16),
                    [leather, pitch, green, vermilion][j % 4],
                )
    if detail:
        for i in (-1, 1):
            x = 4.333 * i
            z = -3.318
            cand = lathe(
                [
                    (0.716, -2.318),
                    (0.721, -2.232),
                    (0.619, -2.171),
                    (0.289, -2.031),
                    (0.277, -1.916),
                    (0.163, -1.781),
                    (0.094, -0.31),
                    (0.171, 0.121),
                    (0.121, 0.341),
                    (0.36, 0.525),
                    (0.386, 0.683),
                    (0.187, 0.713),
                ],
                48,
            )
            s.add(cand, T(x, 0.0, z), brass)
            s.cyl((x, 1.617, z), 0.241, 1.881, paperold, n=32)
            s.cyl((x, 2.578, z), 0.023, 0.197, pitch, n=12)
            s.add(ball(32, 14), T(x, 2.925, z) @ Z(0.113) @ S(0.116, 0.382, 0.123), mantle)
            s.hoop((x, 0.679, z), 0.371, 0.034, bright, n=56)
            s.add(
                lathe(
                    [
                        (0.071, 2.491),
                        (0.163, 2.486),
                        (0.196, 2.534),
                        (0.237, 2.547),
                        (0.241, 2.376),
                    ],
                    51,
                    9,
                    0.036,
                ),
                T(x, 0, z),
                paperold,
            )


def records(close=True):
    s = Scene()
    long_room(s, coarse=close)
    armillary(s)
    s.under(s.group(T(0, 0, 61.78)))
    if close:
        player(s)
    dais(s, close)
    s.under(0)
    spray(
        s,
        15671,
        pos=(0.0, 29.0, -36.0),
        spread=(39.0, 54.0, 149.0),
        vel=(0.117, 0.167, 0.093),
        variation=(0.083, 0.113, 0.156),
        color=(7.11, 4.287, 1.731),
        life=7.0,
        r=0.013,
        mode=0,
        seed=723,
    )
    if close:
        spray(
            s,
            441,
            pos=(0.41, 1.33, 61.67),
            spread=(3.611, 3.106, 3.415),
            vel=(0.031, 0.127, 0.073),
            variation=(0.08, 0.04, 0.031),
            color=(2.016, 1.34, 0.73),
            life=9.0,
            r=0.0047,
            mode=0,
            seed=411,
        )
    return s
