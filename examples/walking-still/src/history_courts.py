"""Two courts. Red silk, bronze, ranks of lacquer and a winter retreat."""

from itertools import pairwise
from math import cos, pi, sin, tau

import numpy as np
from monument.geometry import (
    ball,
    cube,
    drum,
    join,
    lathe,
    mat,
    ribbon,
    rim,
    surface,
)
from monument.space import I, S, T, X, Y, Z, bar, series, v

from history_craft import (
    bead,
    black,
    bronze,
    cloth,
    gilt,
    iron,
    motes,
    oak,
    patina,
    paving,
    ridges,
    scree,
    shard,
    standard,
    stone,
    stone_course,
    taper,
    timber,
    wood,
)
from history_extras import cast

cinnabar = mat("992115", 0.179, 0.483, wear=0.31, kind=202)
tile = mat("2b4a47", 0.357, 0.337, wear=0.22, kind=202)
chili = mat("5b170e", 0.239, 0.51, wear=0.39, kind=202)
yellow = bronze("d9973e", 0.432)
jade = mat("155951", 0.266, 0.42, wear=0.183, kind=202)
paper = mat("cf3414", 0.032, 0.659, 0.653, 0.23, 203)
slate = stone("867b67")
stonewhite = stone("c4b598")
iced = mat("ced7db", 0.019, 0.823, wear=0.176, kind=222)
powder = mat("e5e9f1", 0.027, 0.894, wear=0.081, kind=222)


def lanterns(s, roots):
    bulb = lathe(
        [
            (0.079, -0.34),
            (0.247, -0.254),
            (0.311, -0.111),
            (0.326, 0.0),
            (0.312, 0.144),
            (0.233, 0.27),
            (0.126, 0.311),
        ],
        24,
        12,
        0.052,
        smoothness=True,
    )
    s.add(bulb, roots, paper)
    for y, r, h, m in (
        (-0.36, 0.164, 0.063, yellow),
        (0.335, 0.171, 0.071, patina),
        (0.382, 0.121, 0.046, gilt),
        (-0.431, 0.041, 0.134, gilt),
    ):
        s.add(drum(12, 0), roots @ T(y=y) @ S(r, h, r), m)
    s.add(taper(0.058, 0.024, 6), roots @ T(y=-0.612) @ S(1.0, 0.276, 1.0), cinnabar)
    s.add(drum(6, 0), roots @ T(y=0.663) @ S(0.012, 0.521, 0.012), patina)


def roof(s, r, d, h, small=False):
    """The two flanks meet along curved hips. The corner rises by a third of
    the roof height. Every clay roll has its own end cap under the ridge."""
    inner = 0.61 * r

    def shell(u, t):
        x = (inner + (r - inner) * t) * u
        y = h * (1.0 - t) ** 2 + 0.36 * h * (abs(u) ** 5) * t**1.62
        return np.stack(np.broadcast_arrays(x, y, d * t), axis=-1)

    for sign in (-1, 1):
        with s.scope(Y(0.0 if sign == 1 else pi)):
            t, u = np.meshgrid(np.linspace(0, 1, 13), np.linspace(-1, 1, 67), indexing="ij")
            p = shell(u, t)
            slope = surface(*[p[:, :, i] for i in range(3)], flip=True)
            s.add(slope, I, tile)
            for xsign in (-1, 1):
                q = shell(np.full_like(t, xsign), t)
                q[:, :, 2] *= u
                q[:, :, 1] -= 0.36 * h * t**1.62 * (1.0 - abs(u) ** 5)
                half = q[:, 33:]
                s.add(surface(*[half[:, :, i] for i in range(3)], flip=xsign > 0), I, tile)
                hip = shell(np.array([xsign] * 13), np.linspace(0, 1, 13))
                s.pipe(hip, 0.11, yellow, 7)
                tips = hip[-1]
                fin = v(
                    [
                        tips + v([0.071 * xsign, 0.0, 0.0]),
                        tips + v([0.312 * xsign, 0.234, 0.088]),
                        tips + v([0.547 * xsign, 0.692, 0.269]),
                        tips + v([0.483 * xsign, 0.82, 0.328]),
                    ]
                )
                s.pipe(fin, [0.132, 0.109, 0.081, 0.017], yellow, 8)
                for k in range(4):
                    p0 = hip[-1 - k] + v([0.0, 0.154, 0.0])
                    bead(s, p0, (0.063, 0.104, 0.141), gilt, detail=4)
                root = hip[-1]
                s.link(root, root + [0.0, -0.483, 0.0], 0.014, gilt, n=5)
                s.add(taper(0.157, 0.079, 9), T(root) @ T(y=-0.543) @ S(1.0, 0.217, 1.0), yellow)
            t = np.linspace(0.0, 1.0, 9)
            xcoords = np.linspace(-0.994, 0.994, round(2 * r / (0.413 if small else 0.247)))
            ribs = [
                ribbon(
                    shell(np.full_like(t, x), t) + [0.0, 0.028, 0.0], 0.051 if small else 0.056, 4
                )
                for x in xcoords
            ]
            s.add(join(*ribs), I, bronze("48655f", 0.447))
            centers = shell(xcoords, 1.0)
            s.add(drum(6, 0), series(centers) @ X(pi / 2) @ S(0.066, 0.184, 0.066), yellow)
            sill = shell(np.linspace(-1.0, 1.0, 43), 1.0)
            for y, thick, m in (
                (-0.011, 0.081, yellow),
                (-0.133, 0.096, cinnabar),
                (-0.249, 0.063, jade),
            ):
                s.pipe(sill + v([0.0, y, 0.0]), thick, m, 7)
            # Ornamental bracketing and underside of the eave.
            bracket = centers[::2] + v([0, -0.23, -0.074])
            anchors = bracket.copy()
            anchors[:, 0] = np.clip(0.86 * anchors[:, 0], -r * 0.74, r * 0.74)
            anchors[:, 2] = d * 0.52
            anchors[:, 1] = -0.534
            s.add(cube(0), bar(anchors, bracket, 0.137, 0.133), cinnabar)
            s.add(cube(0), series(anchors) @ S(0.217, 0.304, 0.441), jade)
            s.add(cube(0), series(anchors) @ T(y=-0.151) @ S(0.282, 0.069, 0.481), yellow)
    s.box((0, h + 0.047, 0), (2 * inner + 0.53, 0.213, 0.244), yellow, 0.014)
    for sign in (-1, 1):
        s.pipe(
            [
                (sign * (inner - 0.14), h + 0.037, 0),
                (sign * (inner + 0.37), h + 0.194, 0),
                (sign * (inner + 0.461), h + 0.492, 0),
                (sign * (inner + 0.317), h + 0.641, 0),
            ],
            [0.163, 0.147, 0.106, 0.037],
            yellow,
            n=8,
        )


def gallery(s, r, d, height, small=False):
    w = r * 0.759
    span = d * 0.71
    s.box((0.0, height * 0.467, 0.0), (w * 1.91, height * 0.978, span * 1.83), chili, 0.009)
    n = 2 * max(2, round(w / 1.94)) + 1
    columns = np.linspace(-w, w, n)
    ts = series([[x, 0.0, z] for x in columns for z in (span, -span)])
    s.add(drum(12, 0), ts @ T(y=height * 0.5) @ S(0.193, height, 0.194), cinnabar)
    for y, radius, h, m in (
        (0.22, 0.304, 0.448, stonewhite),
        (0.516, 0.246, 0.151, gilt),
        (height - 0.671, 0.201, 0.328, jade),
        (height - 0.421, 0.264, 0.198, gilt),
    ):
        s.add(drum(14, 0), ts @ T(y=y) @ S(radius, h, radius), m)
    ts = series([[(x + y) * 0.5, 0.0, span * 0.933] for x, y in pairwise(columns)])
    width = columns[1] - columns[0] - 0.379
    s.add(cube(0), ts @ T(y=height * 0.47) @ S(width, height * 0.631, 0.078), black)
    panes = 5 if small else 9
    for i in range(panes):
        x = width * ((i + 0.5) / panes - 0.5)
        s.add(
            cube(0),
            ts @ T(x, height * 0.474, 0.054) @ S(0.043, height * 0.643, 0.061),
            cinnabar if i % 4 else yellow,
        )
    for i in range(5):
        s.add(
            cube(0),
            ts @ T(0.0, height * (0.18 + i * 0.149), 0.054) @ S(width, 0.067, 0.067),
            yellow if i in (0, 4) else chili,
        )
    for y, m in ((height - 0.33, jade), (height - 0.17, gilt), (height - 0.027, cinnabar)):
        s.box((0.0, y, 0.0), (w * 2.19, 0.162, 2.14 * span), m, 0.006)
    if not small:
        lanterns(s, ts @ T(0.0, height - 0.991, 0.643) @ S(0.728))


def pagoda(s, r, d, levels, small=False):
    y = 0.0
    for i in range(levels):
        width = r * (1.0 - i * 0.217)
        length = d * (1.0 - i * 0.181)
        frame = (2.91 if not small else 2.19) - 0.33 * i
        rise = (2.18 if not small else 1.53) - 0.24 * i
        with s.scope(T(y=y)):
            gallery(s, width, length, frame, small)
        with s.scope(T(y=frame + y)):
            roof(s, width, length, rise, small)
        y += frame + rise * 0.67
    cap = lathe(
        [
            (0.357, 0.0),
            (0.376, 0.189),
            (0.21, 0.247),
            (0.161, 0.482),
            (0.223, 0.573),
            (0.12, 0.817),
            (0.109, 1.076),
            (0.224, 1.237),
            (0.139, 1.41),
            (0.017, 1.868),
        ],
        12,
    )
    s.add(cap, T(y=y + rise * 0.22), gilt)


def balustrade(s, m, width):
    n = max(3, round(width / 1.327))
    roots = m @ series(
        np.column_stack((np.linspace(-width * 0.5, width * 0.5, n), np.zeros((n, 2))))
    )
    s.add(cube(0.017, 1), roots @ T(y=0.46) @ S(0.164, 0.967, 0.166), stonewhite)
    s.add(taper(0.154, 0.063, 6), roots @ T(y=1.006) @ S(1.0, 0.23, 1.0), stonewhite)
    s.add(ball(7, 4), roots @ T(y=1.12) @ S(0.093), stonewhite)
    s.add(cube(0.017, 1), m @ T(y=0.77) @ S(width, 0.094, 0.127), stonewhite)
    s.add(cube(0.017, 1), m @ T(y=0.27) @ S(width, 0.287, 0.089), slate)


def palace(s):
    with s.scope(T(9.43, -0.1, -40.52) @ Y(-0.097)):
        for i in range(3):
            y = i * 0.644 + 0.291
            s.box((0.0, y, 0.0), (31.0 - 1.17 * i, 0.691, 17.2 - i * 0.94), slate, 0.012)
            s.box(
                (0.0, y + 0.284, 0.0), (31.24 - 1.17 * i, 0.19, 17.46 - i * 0.94), stonewhite, 0.009
            )
        for i in range(13):
            s.box(
                (0.0, 0.085 + i * 0.154, 12.76 - 0.449 * i), (7.64, 0.173, 0.49), stonewhite, 0.009
            )
        for sign in (-1, 1):
            s.beam((3.86 * sign, 0.173, 12.976), (3.86 * sign, 2.06, 7.196), 0.357, 0.42, slate)
            balustrade(s, T(8.81 * sign, 1.963, 7.196), 9.74)
        with s.scope(T(y=1.942)):
            pagoda(s, 13.13, 7.06, 3)
        for sign in (-1, 1):
            with s.scope(T(22.27 * sign, 1.513, 4.118)):
                pagoda(s, 5.87, 4.347, 3, True)
        s.box((0.0, 1.227, -5.0), (102.0, 2.933, 2.19), chili, 0.007)
        s.box((0.0, 2.71, -5.0), (103.0, 0.33, 2.39), tile, 0.006)


def silks(s):
    pikes = []
    for i, z in enumerate((-3.9, -8.6, -14.0, -19.8, -25.1, -30.0)):
        for side in (-1, 1):
            x = 3.78 + (5.411 + 0.231 * (-z)) * side
            h = 5.56 + i * 0.283
            x += 0.68 if side < 0 else -0.34
            pikes.append(T(x, 0, z) @ Y(-0.24 * side) @ S(1.0, h / 6.0, 1.0))
    roots = v(pikes)
    s.add(drum(10, 0), roots @ T(y=3.0) @ S(0.053, 6.34, 0.054), timber("5e241b"))
    for y, r, h in (
        (0.18, 0.136, 0.38),
        (1.2, 0.061, 0.084),
        (5.72, 0.071, 0.241),
        (6.06, 0.104, 0.136),
    ):
        s.add(drum(12, 0), roots @ T(y=y) @ S(r, h, r), gilt)
    s.add(drum(10, 0), roots @ T(y=5.68, z=0.036) @ Z(pi / 2) @ S(0.044, 2.033, 0.044), yellow)
    s.add(taper(0.127, 0.01, 8), roots @ T(y=6.362) @ S(1.0, 0.59, 1.0), gilt)
    s.add(rim(0.113, 20, 5), roots @ T(0.0, 5.986, 0.116) @ X(pi * 0.5) @ S(0.168), gilt)
    standard(s, roots @ T(0.0, 5.66, 0.102), (1.76, 3.271), "ab2111", 1, vertical=True)
    for sign in (-1, 1):
        standard(
            s,
            roots @ T(0.926 * sign, 5.69, 0.041),
            (0.121, 3.891),
            "a22311",
            4,
            vertical=True,
            detail=0.354,
        )
        s.add(
            taper(0.057, 0.041, 7),
            roots @ T(sign * 1.019, 5.683, 0.041) @ Z(-sign * pi / 2) @ S(1.0, 0.321, 1.0),
            gilt,
        )


def censer(s, x, z, seed):
    rng = np.random.default_rng(seed)
    with s.scope(T(x, 0.0, z)):
        s.add(cube(0.017, 1), T(y=0.112) @ S(0.896, 0.246, 0.867), slate)
        s.add(
            lathe(
                [
                    (0.447, 0.198),
                    (0.423, 0.312),
                    (0.307, 0.439),
                    (0.301, 0.702),
                    (0.417, 0.841),
                    (0.557, 0.877),
                    (0.613, 0.988),
                    (0.621, 1.198),
                    (0.67, 1.31),
                    (0.573, 1.359),
                    (0.491, 1.267),
                    (0.134, 1.133),
                ],
                31,
                18,
                0.049,
            ),
            I,
            patina,
        )
        for d, r, h, m in (
            (0.276, 0.456, 0.063, gilt),
            (0.421, 0.339, 0.067, jade),
            (0.731, 0.373, 0.069, gilt),
            (0.971, 0.647, 0.063, yellow),
            (1.074, 0.656, 0.137, cinnabar),
            (1.161, 0.659, 0.071, gilt),
            (1.304, 0.708, 0.057, yellow),
        ):
            s.add(drum(32, 0), T(y=d) @ S(r, h, r), m)
        for k in range(18):
            a = k * tau / 18.0
            s.add(ball(6, 4), Y(a) @ T(0.649, 1.061, 0.0) @ S(0.044, 0.045, 0.045), gilt)
            if not k % 3:
                s.add(
                    taper(0.057, 0.013, 6),
                    Y(a) @ T(0.607, 1.47, 0.0) @ Z(-0.376) @ S(1.0, 0.365, 1.0),
                    gilt,
                )
        for sign in (-1, 1):
            s.add(rim(0.161, 24, 6), T(sign * 0.717, 1.061, 0.0) @ X(pi / 2) @ S(0.171), yellow)
        # A bed of incandescent coals, with the flame volume rising directly
        # from its surface for the two ceremonial fires nearest to the road.
        n = 37
        a = rng.uniform(0, tau, n)
        r = rng.uniform(0.047, 0.479, n)
        scale = 0.843 - 0.834 * r + rng.uniform(-0.124, 0.197, n)
        dims = np.c_[scale * 0.379, scale, scale * 0.41]
        centers = np.c_[r * np.cos(a), np.full(n, 1.292), r * np.sin(a)]
        flame = lathe(
            [
                (0.386, 0.0),
                (0.442, 0.12),
                (0.312, 0.37),
                (0.161, 0.646),
                (0.037, 0.912),
                (0.0, 1.0),
            ],
            7,
        )
        if z > -4.0:
            s.add(
                shard(741),
                series(centers, dims * 0.46, rng.uniform(0.0, tau, n)),
                mat("8f2f16", 0.02, 0.58, 0.951, 0.14),
            )
        else:
            s.add(
                flame,
                series(centers, dims),
                mat("ff6117", 0.01, 0.35, 6.69, 0.01, 218),
                extra=np.c_[np.full(n, 63.0), rng.uniform(0, tau, n), np.zeros((n, 2))],
            )
        s.add(drum(24, 0), T(y=1.311) @ S(0.53, 0.04, 0.526), mat("ff5812", 0.02, 0.58, 4.61, 0.01))
        embers = series(centers[:20], rng.uniform(0.007, 0.021, 20))
        s.add(
            shard(712, 5),
            embers,
            mat("ffbd51", 0.03, 0.47, 5.6, 0.01, 238),
            extra=np.c_[rng.uniform(1.0, 2.0, 20), rng.uniform(0.0, 1.0, 20), np.zeros((20, 2))],
        )


def silk(s):
    from history_silk import legion

    paving(s, stone("88776a"), x=(-15, 27), z=(-29, 8), seed=774, size=0.84)
    s.box((0.0, -0.346, -34.0), (140.0, 0.59, 61.0), slate, 0.0)
    # A shallow stair divides the empty processional route from the army.
    for z in (-1.71, 1.73):
        stone_course(s, (3.0, 0.003, z), 25.0, 0.36, 0.134, stonewhite, 1.728)
        for d in (-0.122, 0.122):
            s.box((3.0, 0.067, z + d), (25.0, 0.014, 0.016), gilt, 0.0)
    ridges(s, 808, [(-49.0, -1.0, 17.4, "514e4b"), (-94.0, -3.1, 31.9, "838177")])
    palace(s)
    silks(s)
    legion(s)
    for i, (x, z) in enumerate(
        ((-1.846, -2.631), (7.811, -2.613), (-8.66, -11.92), (16.433, -12.33))
    ):
        censer(s, x, z, 247 + i * 17)
    motes(s, 1483, 651, "d09045", (0.004, 0.016), (21.0, 8.0, 19.0), (-1.51, -0.42, 0.0), 0.074)


def snowbank(x, z):
    x, z = np.asarray(x), np.asarray(z)
    a = np.clip((abs(z) - 0.31) / 1.16, 0.0, 1.0)
    drift = (
        0.031 * np.sin(x * 2.7 + z * 4.31)
        + 0.052 * np.sin(z * 1.6 - 0.61 * x)
        + 0.021 * np.sin(8.7 * z + 0.71 * x)
    )
    valley = -1.76 * np.sin(np.clip(-z / 34.0, 0.0, 1.0) * pi) ** 2 + np.clip(
        (-z - 23.0) * 0.163, 0.0, 4.7
    )
    ridge = (0.31 * np.sin(x * 0.271 - 0.316 * z) + 0.61 * np.cos(z * 0.132 + 0.21 * x)) * np.clip(
        (-z - 5.0) / 24.0, 0.0, 1.0
    )
    return -0.008 + a * (drift + ridge + valley)


def regiment(s):
    rng = np.random.default_rng(216)
    # The distant silhouettes beyond the ridge. The forward eight rows
    # and the standing crew use the full articulated company below.
    for company, (first, last, pace, angle) in enumerate(
        ((8, 13, 0.547, -1.262), (13, 33, 0.817, -1.369)), start=1
    ):
        batch = []
        colors = []
        for row in range(first, last):
            z = -5.31 - 1.177 * row - 0.58 * company
            extent = round(11 + row * 0.39)
            stagger = sin(row * 2.7) * 0.441
            for col in range(-extent, extent + 1):
                if (col + row // 3 + 3) % 10 in (0, 1) or rng.random() < 0.103:
                    continue
                x = (
                    3.14
                    + col * 1.084
                    - 0.244 * z
                    + 0.093 * row
                    + stagger
                    + rng.uniform(-0.127, 0.167)
                )
                dz = z + rng.uniform(-0.179, 0.197) + 0.113 * sin(x * 0.653)
                if any(
                    abs(x - cx) < 3.42 and abs(dz - cz) < 1.164
                    for cx, cz in ((11.274, -8.84), (-8.2, -6.2), (16.21, -10.9))
                ):
                    continue
                y = snowbank(x, dz)
                yaw = angle + rng.uniform(-0.193, 0.201)
                m = T(x, y - 0.021, dz) @ Y(yaw) @ S(rng.uniform(0.867, 1.041))
                batch.append(m)
                if row % 4 == 2 and col % 9 == 1:
                    colors.append(
                        T(x - 0.24, y, dz + 0.31)
                        @ Y(rng.uniform(-0.551, 0.174))
                        @ Z(rng.uniform(-0.121, 0.119))
                        @ S(rng.uniform(0.764, 1.316))
                    )

        def march(c, a=angle, speed=pace):
            u = (c.local - 2.14) * speed
            return T(sin(a) * u, 0.0, cos(a) * u)

        with s.scope(march):
            cast(s, "soldier", batch, 400 + 7 * company, lod=2, gait=pace / 1.147)
            if colors:
                guidons = v(colors)
                s.add(drum(7, 0), guidons @ T(y=2.014) @ S(0.023, 4.473, 0.023), timber("613726"))
                s.add(taper(0.069, 0.014, 6), guidons @ T(y=4.326) @ S(1.0, 0.217, 1.0), yellow)
                for k, sub in enumerate((guidons[::2], guidons[1::2])):
                    if len(sub):
                        crimson = bool(k)
                        standard(
                            s,
                            sub @ T(y=4.117),
                            (2.13, 1.31),
                            "a82119" if crimson else "4a2430",
                            2 if crimson else 4,
                            seed=577 + 13 * company + k,
                            detail=0.51,
                            fray=0.661,
                        )
    from history_winter import guard

    guard(s)


def copse(s, seed):
    """Bare limbs stand against drawn-out steam and ash."""
    rng = np.random.default_rng(seed)
    x = rng.uniform(-38.0, 55.0, 116)
    z = rng.uniform(-63.0, -31.0, 116)
    outer = np.abs(x - 10.3) > 11.0
    z[outer] += rng.uniform(1.0, 18.0, outer.sum())
    mats = series(
        np.c_[x, snowbank(x, z) - 0.13, z],
        rng.uniform(0.594, 1.52, len(x)),
        rng.uniform(0, tau, len(x)),
    )
    for p in range(4):
        pieces = [
            ribbon(
                [
                    (0.0, 0.0, 0.0),
                    (0.13, 1.6, 0.02),
                    (0.02, 3.8, 0.07),
                    (0.4, 5.6, -0.13),
                    (0.23, 6.8, -0.25),
                ],
                [0.174, 0.131, 0.083, 0.047, 0.012],
                6,
            )
        ]
        for k in range(9):
            a = 2.4 * k + rng.uniform(-0.37, 0.37)
            b = 0.86 + k * 0.527
            root = v([0.121, b, 0.02])
            reach = rng.uniform(0.83, 2.1)
            u = v([cos(a) * reach, 0.61 * reach, sin(a) * reach])
            end = root + u + v([0.0, 0.76, 0.0])
            pieces.append(
                ribbon(
                    [root, root + u * 0.36, root + u * 0.77 + v([0, 0.27, 0]), end],
                    [0.067, 0.053, 0.027, 0.008],
                    4,
                )
            )
            for i in range(3):
                g = root + u * (0.24 + i * 0.193)
                tip = (
                    g
                    + 0.347 * u
                    + v(
                        [
                            0.441 * sin(a + i * 0.81),
                            rng.uniform(0.68, 1.566),
                            0.442 * cos(a + i * 0.81),
                        ]
                    )
                )
                pieces.append(
                    ribbon(
                        [g, g * 0.37 + tip * 0.63 + v([0.094, 0.0, 0.0]), tip],
                        [0.031, 0.017, 0.007],
                        3,
                    )
                )
        s.add(join(*pieces), mats[p::4], timber("433534"))


def carriage(s, m):
    """Field gun and two iron-rimmed wheels, partly buried in the drift."""
    with s.scope(m):
        for d in (-1, 1):
            with s.scope(T(0.0, 0.671, d * 0.706)):
                s.add(rim(0.092, 36, 6), X(pi / 2) @ S(0.663), iron)
                s.add(rim(0.094, 36, 6), X(pi / 2) @ S(0.597), wood)
                s.cyl((0.0, 0.0, 0.0), 0.117, 0.274, wood, X(pi / 2), n=11, b=0.0)
                for k in range(6):
                    a = k * pi / 6
                    s.beam(
                        (0.581 * cos(a), 0.581 * sin(a), 0.0),
                        (-0.581 * cos(a), -0.581 * sin(a), 0.0),
                        0.057,
                        0.069,
                        oak,
                    )
            s.beam(
                (0.321, 0.871, 0.233 * d),
                (-1.781, 0.073, 0.189 * d),
                0.171,
                0.234,
                timber("4e482f"),
            )
        s.link((0.0, 0.664, -0.937), (0.0, 0.664, 0.937), 0.053, iron)
        gun = lathe(
            [
                (0.0, -1.05),
                (0.131, -1.006),
                (0.174, -0.914),
                (0.181, -0.842),
                (0.23, -0.807),
                (0.233, -0.664),
                (0.21, -0.609),
                (0.16, 0.781),
                (0.198, 0.943),
                (0.198, 1.008),
                (0.121, 1.008),
                (0.121, 0.641),
                (0.0, 0.64),
            ],
            19,
        )
        s.add(gun, T(0.276, 0.973, 0.0) @ Z(-1.434), patina)


def horse_pose(which):
    if which == 0:
        return T(-1.762, -0.133, -3.347) @ Y(-0.229) @ S(1.041)
    return T(6.471, -0.182, -3.239) @ Y(pi + 0.213) @ S(1.047)


def restless(c, which):
    t = c.local + which * 1.713
    pick = sin(1.731 * t)
    return (
        T(0.477, 1.396, 0.0)
        @ Y(0.076 * sin(1.937 * t))
        @ Z(-0.069 + 0.096 * pick - 0.067 * sin(3.347 * t))
        @ T(-0.477, -1.396, 0.0)
    )


def muzzle(c, which):
    lifted = horse_pose(which) @ restless(c, which) @ T(1.291, 1.543, 0.0)
    return lifted[:3, 3] - v((c.distance, 0.0, 0.0))


def charger(s, which, colour):
    """The winter remounts shift the weight of the poll and muzzle. The
    neck, shoulder, hock and fetlock are separate, articulated profiles.
    """
    from history_figures import wrapped_rings

    hide = mat(colour, 0.019, 0.517, wear=0.253, kind=239)
    forelock = mat("201817", 0.023, 0.531, wear=0.241, kind=239)
    leather = timber("321916")
    hoof = mat("292526", 0.041, 0.583, wear=0.281, kind=239)
    rng = np.random.default_rng(349 + which)

    def foot_level(x, z):
        m = horse_pose(which)
        px, py, pz = (m @ T(x, 0.0, z))[:3, 3]
        return (snowbank(px, pz) - 0.039 - py) / m[1, 1]

    def form(path, surf=hide, n=17):
        profile = v(path)
        if profile[-1, 1] < 0.108:
            dy = foot_level(profile[-1, 0] + 0.034, profile[-1, 2])
            profile[:, 1] += dy * (1.0 - np.clip((profile[:, 1] - 0.11) / 0.42, 0.0, 1.0))
        mesh = wrapped_rings(profile[:, :3], profile[:, 3], n, profile[:, 4], 0.029)
        s.add(mesh, I, surf)

    with s.scope(horse_pose(which)):
        form(
            [
                (-0.893, 1.293, 0.0, 0.007, 0.012),
                (-0.859, 1.296, 0.0, 0.137, 0.134),
                (-0.717, 1.252, 0.0, 0.294, 0.247),
                (-0.536, 1.244, 0.0, 0.353, 0.327),
                (-0.349, 1.216, 0.0, 0.326, 0.297),
                (-0.124, 1.179, 0.0, 0.339, 0.321),
                (0.093, 1.176, 0.0, 0.381, 0.349),
                (0.249, 1.198, 0.0, 0.381, 0.342),
                (0.424, 1.213, 0.0, 0.366, 0.316),
                (0.578, 1.222, 0.0, 0.317, 0.243),
                (0.701, 1.214, 0.0, 0.217, 0.167),
                (0.763, 1.212, 0.0, 0.076, 0.087),
                (0.783, 1.241, 0.0, 0.009, 0.006),
            ],
            n=27,
        )
        for side in (-1, 1):
            z = 0.166 * side
            reach = (0.051 if which else -0.077) * side
            form(
                [
                    (0.474, 1.457, z, 0.131, 0.094),
                    (0.507, 1.347, z, 0.233, 0.148),
                    (0.491, 1.239, z, 0.227, 0.162),
                    (0.464, 1.061, z, 0.186, 0.134),
                    (0.436, 0.954, z, 0.126, 0.107),
                    (0.451, 0.798, z, 0.094, 0.078),
                    (0.494 + reach * 0.4, 0.66, z, 0.073, 0.064),
                    (0.537 + reach * 0.6, 0.563, z, 0.059, 0.046),
                    (0.538 + reach * 0.6, 0.534, z, 0.061, 0.056),
                    (0.554 + reach * 0.73, 0.451, z, 0.039, 0.037),
                    (0.563 + reach * 0.88, 0.251, z, 0.037, 0.036),
                    (0.571 + reach, 0.174, z, 0.059, 0.046),
                    (0.617 + reach, 0.087, z, 0.047, 0.044),
                ]
            )
            reach2 = (-0.131 if which else 0.094) * side
            form(
                [
                    (-0.569, 1.467, z, 0.147, 0.097),
                    (-0.573, 1.317, z, 0.237, 0.148),
                    (-0.56, 1.247, z, 0.267, 0.171),
                    (-0.529, 1.116, z, 0.232, 0.149),
                    (-0.49, 0.97, z, 0.183, 0.134),
                    (-0.442, 0.863, z, 0.129, 0.114),
                    (-0.462, 0.791, z, 0.116, 0.093),
                    (-0.581 + reach2 * 0.61, 0.646, z, 0.079, 0.06),
                    (-0.626 + reach2 * 0.74, 0.556, z, 0.068, 0.054),
                    (-0.637 + reach2 * 0.765, 0.514, z, 0.071, 0.061),
                    (-0.626 + reach2 * 0.846, 0.45, z, 0.047, 0.041),
                    (-0.579 + reach2, 0.257, z, 0.037, 0.037),
                    (-0.582 + reach2, 0.183, z, 0.062, 0.047),
                    (-0.563 + reach2, 0.14, z, 0.052, 0.044),
                    (-0.516 + reach2, 0.069, z, 0.043, 0.041),
                ]
            )
            for dx in (0.647 + reach, -0.477 + reach2):
                dy = foot_level(dx, z)
                s.add(
                    taper(1.0, 0.699, 12),
                    T(dx, dy + 0.061, z) @ Z(-0.123) @ S(0.097, 0.123, 0.082),
                    hoof,
                )
                s.add(rim(0.093, 12, 4), T(dx, dy + 0.021, z) @ S(0.093, 0.066, 0.079), iron)
        # An oxblood saddle blanket rides below a leather seat and girth.
        t, u = np.meshgrid(np.linspace(-1.26, 1.27, 19), np.linspace(-1.0, 1.0, 17), indexing="ij")
        x = 0.351 * u - 0.041
        y = 1.179 + (0.412 - 0.066 * u**2) * np.cos(t) - 0.034 * t**2 + 0.031 * (u**4)
        z = 0.373 * np.sin(t)
        s.add(surface(x, y, z, flip=True), I, cloth("741f23"))
        for sign in (-1, 1):
            s.pipe(np.c_[x[0], y[0], sign * z[0]], 0.011, gilt, 5)
            s.pipe(np.c_[x[:, 0] + 0.31 * (sign + 1), y[:, 0], z[:, 0]], 0.011, leather, 5)
            s.link((0.179, 1.546, 0.197 * sign), (0.094, 1.021, 0.39 * sign), 0.017, leather, n=7)
            s.add(rim(0.127, 17, 5), T(0.097, 0.977, 0.39 * sign) @ X(pi / 2.0) @ S(0.081), patina)
        bead(s, (-0.019, 1.574, 0.0), (0.274, 0.081, 0.229), leather)
        bead(s, (-0.291, 1.619, 0.0), (0.069, 0.094, 0.164), leather, Z(-0.441))
        s.add(rim(0.042, 39, 6), T(0.133, 1.194, 0.0) @ Z(pi / 2) @ S(0.399, 0.48, 0.359), leather)

        with s.scope(lambda c: restless(c, which)):
            form(
                [
                    (0.414, 1.193, 0.0, 0.167, 0.164),
                    (0.461, 1.363, 0.0, 0.256, 0.243),
                    (0.513, 1.512, 0.0, 0.264, 0.216),
                    (0.596, 1.658, 0.0, 0.229, 0.182),
                    (0.649, 1.794, 0.0, 0.201, 0.154),
                    (0.724, 1.913, 0.0, 0.173, 0.129),
                    (0.812, 1.968, 0.0, 0.133, 0.123),
                    (0.874, 1.976, 0.0, 0.063, 0.053),
                ],
                n=22,
            )
            form(
                [
                    (0.726, 1.982, 0.0, 0.042, 0.034),
                    (0.805, 1.991, 0.0, 0.111, 0.094),
                    (0.899, 1.942, 0.0, 0.154, 0.144),
                    (0.944, 1.884, 0.0, 0.173, 0.143),
                    (1.011, 1.806, 0.0, 0.144, 0.123),
                    (1.082, 1.741, 0.0, 0.106, 0.091),
                    (1.161, 1.679, 0.0, 0.088, 0.081),
                    (1.207, 1.626, 0.0, 0.089, 0.073),
                    (1.231, 1.586, 0.0, 0.108, 0.089),
                    (1.273, 1.538, 0.0, 0.081, 0.079),
                    (1.29, 1.499, 0.0, 0.037, 0.039),
                    (1.294, 1.487, 0.0, 0.013, 0.012),
                ],
                n=21,
            )
            for sign in (-1, 1):
                form(
                    [
                        (0.813, 2.067, 0.073 * sign, 0.051, 0.041),
                        (0.821, 2.122, 0.087 * sign, 0.043, 0.026),
                        (0.856, 2.191, 0.094 * sign, 0.008, 0.004),
                    ],
                    n=11,
                )
                bead(s, (1.243, 1.623, 0.079 * sign), (0.032, 0.014, 0.017), black, Z(-0.647))
                bead(s, (1.004, 1.937, 0.129 * sign), (0.036, 0.024, 0.021), black, Z(-0.391))
                bead(s, (1.013, 1.947, 0.147 * sign), (0.007, 0.005, 0.006), gilt)
                s.pipe(
                    [
                        (0.826, 2.061, 0.12 * sign),
                        (0.903, 1.916, 0.143 * sign),
                        (1.091, 1.733, 0.108 * sign),
                        (1.167, 1.569, 0.089 * sign),
                    ],
                    [0.017, 0.019, 0.013, 0.014],
                    leather,
                    n=7,
                )
                s.add(rim(0.166, 15, 4), T(1.16, 1.582, 0.093 * sign) @ X(pi / 2) @ S(0.046), gilt)
                s.pipe(
                    [
                        (1.167, 1.582, 0.12 * sign),
                        (0.947, 1.536, 0.186 * sign),
                        (0.53, 1.586, 0.254 * sign),
                        (0.193, 1.697, 0.141 * sign),
                    ],
                    0.012,
                    leather,
                    n=7,
                )
                s.pipe(
                    [
                        (0.767, 1.831, 0.154 * sign),
                        (0.917, 1.837, 0.165 * sign),
                        (1.011, 1.903, 0.126 * sign),
                        (1.081, 1.942, 0.043 * sign),
                    ],
                    0.011,
                    leather,
                    n=5,
                )
            s.add(
                rim(0.094, 19, 6), T(1.154, 1.656, 0.0) @ Z(0.716) @ S(0.118, 0.132, 0.105), leather
            )
            # Locks overhang the crest. Each silhouette is tapered to a point.
            locks = []
            for i in range(54):
                f = i / 53.0
                side = -1 if i % 3 else 1
                root = v((0.779 - 0.418 * f, 2.098 - 0.562 * f + 0.062 * sin(pi * f), 0.021 * side))
                b = root + v((-0.107, 0.019, 0.077 * side))
                tip = root + v(
                    (rng.uniform(-0.234, -0.107), rng.uniform(-0.344, -0.145), 0.141 * side)
                )
                locks.append(ribbon([root, b, tip], [0.031, 0.033, 0.004], 4))
            s.add(join(*locks), I, forelock)
        with s.scope(lambda c: T(-0.836, 1.398, 0.0) @ X(0.134 * sin(3.14 * c.t + which * 2.761))):
            strands = []
            for i in range(32):
                y = rng.uniform(-1.243, -0.911)
                x = rng.uniform(-0.613, -0.339)
                z = rng.uniform(-0.141, 0.163)
                strands.append(
                    ribbon(
                        [
                            (0.0, 0.0, 0.0),
                            (-0.236, -0.196, 0.41 * z),
                            (-0.291, -0.666, 0.74 * z),
                            (x, y, z),
                        ],
                        [0.057, 0.029, 0.019, 0.003],
                        5,
                    )
                )
            s.add(join(*strands), I, forelock)


def empire(s):
    from history_winter import field

    s.add(surface(*field()), I, powder)
    ridges(s, 724, [(-79.0, 0.0, 16.9, "a4b0ba"), (-104.0, 1.0, 26.14, "b7c7cf")])
    copse(s, 463)
    regiment(s)
    for x, z in ((-4.881, -3.23), (10.115, -4.011), (11.274, -8.84), (-8.2, -6.2), (16.21, -10.9)):
        carriage(s, T(x, snowbank(x, z) - 0.041, z) @ Y(-0.317 if z > -5.0 else -0.372 * x))
    charger(s, 0, "64402e")
    charger(s, 1, "412924")
    scree(s, snowbank, iced, 209, 3300, 0.182, (-9.0, 18.0), (-7.3, 4.41))
    motes(s, 11368, 548, "e5eeff", (0.003, 0.019), (24.0, 9.0, 26.0), (-2.797, -1.417, 0.034), 0.54)
    motes(s, 804, 982, "f1f8ff", (0.006, 0.027), (14.0, 6.0, 5.8), (-3.17, -1.68, 0.016), 0.37)
