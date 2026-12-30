"""From teak decking to doped-linen flying surfaces.

At sea the iron liner is the counter-motion to our own moving deck. In the
next set the traveller walks along the upper spar while a second machine
banks across the cloudscape, exposing its entire trussed construction.
"""

from math import cos, pi, sin, tau

import numpy as np
from monument.geometry import (
    Shape,
    arch,
    ball,
    drum,
    lathe,
    mat,
    rim,
    surface,
)
from monument.space import I, S, T, X, Y, Z, bar, series, smooth, unit, v

from history_craft import (
    bead,
    black,
    bronze,
    cloth,
    iron,
    motes,
    oak,
    patina,
    standard,
    taper,
    timber,
    tint,
    wood,
)

navy = mat("13222c", 0.657, 0.476, wear=0.372, kind=202)
oxide = mat("90331f", 0.329, 0.536, wear=0.468, kind=202)
ivory = mat("ded2b1", 0.233, 0.386, wear=0.213, kind=202)
gold = bronze("bf8742", 0.337)
rope = cloth("b79964")
tallow = mat("ffb974", 0.024, 0.45, 3.8, 0.12)
cable = bronze("686151", 0.49)
walnut = timber("784329")


def rope_coil(s):
    """The loose line is belayed, with all of the slack on deck."""
    from scipy.interpolate import CubicSpline

    # Seven turns of 42 mm hawser. The last quarter turn lifts off the
    # deck just outside the cheek of the left bitt.
    angle = np.linspace(-0.371, 14 * pi - 0.371, 481)
    r = 0.067 + 0.00762 * (angle - angle[0])
    path = np.stack(
        (
            -0.889 + r * np.cos(angle),
            0.0211 + 0.0021 * np.sin(angle * 1.83),
            0.429 + r * np.sin(angle),
        ),
        axis=-1,
    ).tolist()
    path.extend(
        [
            (-0.468, 0.053, 0.387),
            (-0.363, 0.143, 0.337),
            (-0.316, 0.177, 0.234),
            (-0.281, 0.181, 0.178),
            (-0.234, 0.18, 0.163),
            (-0.157, 0.183, 0.163),
        ]
    )
    # Lead the line around both barrels. The final turn changes direction
    # across the gap and tucks in, rather than hanging loose over the sea.
    for i in range(3):
        h = 0.185 + 0.046 * i
        for sign in (1, -1):
            turn = np.linspace(0.0, pi, 21)
            for a in turn:
                path.append(
                    (
                        sign * (0.234 + 0.161 * sin(a)),
                        h + 0.017 * a / pi + 0.023 * (sign < 0),
                        sign * 0.161 * cos(a),
                    )
                )
    path.extend(
        [
            (-0.131, 0.322, 0.161),
            (0.115, 0.35, -0.136),
            (0.236, 0.36, -0.163),
            (0.353, 0.357, -0.106),
            (0.389, 0.361, 0.0),
            (0.342, 0.365, 0.123),
            (0.237, 0.366, 0.154),
            (0.136, 0.36, 0.139),
            (-0.012, 0.326, 0.059),
            (-0.063, 0.297, 0.013),
            (-0.079, 0.242, -0.067),
            (-0.074, 0.211, -0.113),
        ]
    )
    path = v(path)
    distance = np.r_[0.0, np.cumsum(np.linalg.norm(np.diff(path, axis=0), axis=1))]
    spline = CubicSpline(distance, path)
    d = np.linspace(0.0, distance[-1], int(distance[-1] / 0.0143))
    center = spline(d)
    forward = unit(spline(d, 1))
    normal = unit(np.cross(forward, [0.0, 1.0, 0.0]))
    up = np.cross(normal, forward)
    for i in range(3):
        a = (d * 47.7 + tau * i / 3.0)[:, None]
        strand = center + 0.0104 * (np.cos(a) * normal + np.sin(a) * up)
        s.pipe(strand, 0.01157, tint(rope, (0.93, 0.77, 1.067)[i]), n=6)


def deck_lantern(s, m):
    """A low guard, fresnel lens and vented cap at the mooring station."""
    with s.scope(m):
        s.box((0.0, -0.013, -0.089), (0.067, 0.029, 0.191), navy, 0.033)
        s.link((0.0, -0.017, 0.0), (0.0, -0.142, -0.164), 0.011, iron, n=7)
        s.cyl((0.0, 0.017, 0.0), 0.087, 0.047, iron, n=24)
        s.cyl((0.0, 0.04, 0.0), 0.084, 0.014, gold, n=24)
        for i in range(8):
            h = 0.056 + 0.017 * i
            glass = mat("f4c18a", 0.061, 0.283, 0.673 if i % 2 else 0.827, 0.063)
            s.cyl((0.0, h, 0.0), 0.069, 0.0183, glass, n=26, b=0.074)
        for a in np.arange(7) * tau / 7:
            s.cyl((0.073 * cos(a), 0.11, 0.073 * sin(a)), 0.0043, 0.157, navy, n=7)
        s.cyl((0.0, 0.189, 0.0), 0.086, 0.017, gold, n=26)
        cap = lathe(
            [
                (0.091, 0.193),
                (0.09, 0.207),
                (0.041, 0.237),
                (0.04, 0.263),
                (0.049, 0.267),
                (0.049, 0.273),
                (0.0, 0.28),
            ],
            24,
        )
        s.add(cap, I, iron)
        s.add(rim(0.167, 21, 6), T(y=0.284) @ X(pi / 2) @ S(0.0231), gold)


def ship_deck(s):
    rng = np.random.default_rng(1285)
    s.box((0.0, -0.116, 1.42), (29.0, 0.169, 6.42), navy, 0.0)
    # Planks and plugs, following irregular but stable scarph joints.
    for j in range(33):
        z = -1.637 + j * 0.191
        x = -10.0 + (j % 3) * 1.163
        while x < 13.0:
            w = rng.uniform(3.627, 4.421)
            tone = mat("75432b", 0.029, 0.541, wear=0.237, kind=227, p1=rng.uniform(-7.0, 7.0))
            s.box(
                (x + w * 0.5, -0.043, z),
                (w - 0.004, 0.081, 0.1907),
                tint(tone, rng.uniform(0.717, 1.127)),
                0.009,
            )
            for dx in (0.059, w - 0.054):
                for dz in (-0.052, 0.052):
                    s.cyl((x + dx, -0.002, z + dz), 0.009, 0.003, patina, n=7, b=0.0)
            x += w
    s.box((1.5, 0.04, -1.621), (21.0, 0.083, 0.23), navy, 0.016)
    s.box((1.5, 0.134, -1.722), (21.0, 0.231, 0.107), ivory, 0.011)
    s.box((1.5, 0.987, -1.671), (21.0, 0.087, 0.086), walnut, 0.013)
    posts = series(
        np.column_stack((np.arange(-6.0, 11.0, 1.447), np.zeros(12), np.full(12, -1.678)))
    )
    s.add(drum(10, 0), posts @ T(y=0.523) @ S(0.023, 0.931, 0.023), ivory)
    s.add(drum(11, 0), posts @ T(y=0.169) @ S(0.057, 0.186, 0.057), navy)
    s.add(ball(11, 5), posts @ T(y=0.934) @ S(0.036), gold)
    for y in (0.393, 0.657, 0.914):
        s.link((-9.0, y, -1.673), (12.0, y, -1.673), 0.011 if y < 0.7 else 0.024, ivory, n=10)
        s.add(drum(10, 0), posts @ T(y=y) @ S(0.031, 0.063, 0.031), gold)
    for x in (-2.11, 5.732):
        with s.scope(T(x, 0.0, -1.264)):
            s.box((0.0, 0.07, 0.0), (0.91, 0.132, 0.467), navy, 0.016)
            for sign in (-1, 1):
                s.add(
                    lathe(
                        [
                            (0.167, 0.129),
                            (0.137, 0.19),
                            (0.129, 0.437),
                            (0.167, 0.479),
                            (0.171, 0.533),
                            (0.0, 0.551),
                        ],
                        20,
                    ),
                    T(x=0.234 * sign),
                    iron,
                )
                for h, r in ((0.147, 0.174), (0.471, 0.164), (0.533, 0.173)):
                    s.cyl((0.234 * sign, h, 0.0), r, 0.014, bronze("785634"), n=26, b=0.011)
            rope_coil(s)
    for i in (3, 7):
        deck_lantern(s, posts[i] @ T(0.0, 0.608, 0.187))
    # Bolted feet, bronze saddles and a bright rubbed edge on the rail.
    s.add(drum(16, 0), posts @ T(y=0.087) @ S(0.089, 0.024, 0.089), iron)
    for k in (-1, 1):
        for j in (-1, 1):
            offset = T(0.05 * k, 0.102, 0.049 * j)
            s.add(drum(6, 0), posts @ offset @ S(0.009, 0.013, 0.009), gold)
    s.add(drum(16, 0.011), posts @ T(y=0.934) @ S(0.048, 0.026, 0.048), gold)
    s.link((-9.0, 1.026, -1.634), (12.0, 1.026, -1.634), 0.0047, gold, n=6)
    for x in (-3.384, 6.178):
        with s.scope(T(x, 0.68, -1.578)):
            s.add(rim(0.216, 52, 10), X(pi / 2) @ S(0.318), oxide)
            for i in range(4):
                t = i * pi / 2 + 0.427
                s.add(arch(0.24, 0.395, 0.116, t, t + 0.357, 12), T(z=0.013), ivory)
            s.add(rim(0.036, 61, 6), X(pi / 2) @ S(0.424), rope)
    # Standing rigging is tied to the rail, not the camera.
    for x in (-2.654, 6.141):
        side = -1.0 if x < 0 else 1.0
        for i in range(4):
            start = v([x + 0.251 * i, 0.151, -1.47])
            end = v([x + side * 3.47, 7.47, -0.91])
            axis = unit(end - start)
            s.link(start, end, 0.014, iron, n=6)
            s.add(drum(8, 0), bar(start + 0.153 * axis, start + 0.519 * axis, 0.031), gold)
            for h in (0.172, 0.477):
                s.add(
                    drum(10, 0),
                    bar(start + h * axis, start + (h + 0.039) * axis, 0.038),
                    bronze("593421"),
                )
        for i in range(7):
            y = 0.787 + 0.26 * i
            u = (y - 0.151) / (7.47 - 0.151)
            edge = (1.0 - u) * v((x, 0.151, -1.47)) + u * end
            s.link(edge, edge + v((0.753 * (1.0 - u), 0.0, 0.0)), 0.011, rope, n=6)


def spray(s, seed, origin, spread, velocity, radius, count):
    # Emit small, irregular droplets, with gravity measured in metres per second.
    rng = np.random.default_rng(seed)
    points = v(origin) + rng.normal(0.0, 1.0, (count, 3)) * v(spread)
    speed = rng.uniform([0.47, 0.711, 0.58], [1.31, 1.214, 1.316], (count, 3)) * v(velocity)
    phase = rng.uniform(0.0, 1.4, count)
    sizes = (
        rng.power(0.61, (count, 1))
        * rng.uniform([0.66, 0.711, 0.51], [1.37, 1.731, 0.86], (count, 3))
        * radius
    )
    sizes = np.maximum(sizes, 0.0007)
    droplet = Shape(
        [[-1, -1, 0.0], [0.0, 1.3, -1], [1, -0.4, 0.0], [0.0, 0.4, 0.7]],
        [0, 1, 2, 1, 3, 2, 0, 3, 1, 0, 2, 3],
    )
    m = mat("aed7e8", 0.053, 0.591, 0.514, 0.017, 242)
    s.add(
        droplet,
        series(points, sizes),
        tint(m, rng.uniform(0.791, 1.317, count)),
        extra=np.c_[speed, phase],
    )


def hull(s):
    """Transverse curved sections narrowing to a raked bow at negative X."""
    a = np.linspace(-1.0, 1.0, 127)
    z = 1.0 - np.maximum(0.0, abs(a) - 0.443) ** 2 * 3.196
    z = np.clip(z, 0.005, 1.0) ** 0.749
    keel = np.array(
        [
            [-3.4, 0.31],
            [-1.81, 0.73],
            [-0.475, 0.967],
            [0.0, 0.979],
            [1.216, 0.99],
            [2.67, 1.0],
            [4.07, 1.0],
            [4.317, 1.005],
            [4.804, 1.0],
        ]
    )
    rng = np.random.default_rng(923)
    wet = mat("7b3021", 0.296, 0.477, wear=0.317, kind=241)
    steel = mat("132132", 0.496, 0.413, wear=0.367, kind=241)
    for side in (-1, 1):
        for start, end, m in ((0, 4, wet), (4, 7, steel), (7, 8, ivory)):
            y, f = keel[start : end + 1].T
            length = 94.0 * (0.943 + 0.053 * np.clip((y + 1.81) / 6.7, 0.0, 1.0))
            dx = length[:, None] * a * 0.5
            height = y[:, None] + 0.794 * a**4
            breadth = z * 0.5 * 12.7 * f[:, None]
            s.add(surface(dx, height, breadth * side, flip=side < 0), I, m)
        for level in (1.84, 3.146):
            x = np.arange(-41.0, 42.0, 1.216)
            zz = np.interp(x / 46.0, a, z) * 6.37
            roots = series(np.c_[x, level + 0.727 * (x / 46.0) ** 4, side * zz])
            lights = rng.random(len(x)) < (0.694 if level > 3 else 0.269)
            s.add(drum(8, 0), roots @ X(pi / 2) @ S(0.19, 0.331, 0.19), patina)
            paints = np.where(lights[:, None], v(tallow), v(black))
            s.add(drum(8, 0), roots @ X(pi / 2) @ S(0.153, 0.358, 0.153), paints)
        for x in (-41.3, 40.615):
            with s.scope(T(x, 3.47, 4.17 * side)):
                s.add(rim(0.197, 18, 4), X(pi / 2) @ S(0.453), iron)
                s.link((0.0, 0.0, 0.0), (0.0, -1.43, 0.0), 0.081, iron, n=6)
                s.add(arch(0.683, 0.787, 0.17, pi, 2 * pi, 16), T(y=-0.67), iron)
    # Cap the stepped hull. The rails follow the actual sheer and narrow
    # with the hull towards the bow and stern.
    deck_w = 0.5 * 12.7 * z
    deck_y = 4.804 + 0.794 * a**4
    s.add(surface(dx[-1], deck_y, np.stack((deck_w, -deck_w))), I, walnut)
    for sign in (-1, 1):
        x = sign * np.linspace(34.0, 46.53, 17)
        height = np.interp(abs(x), dx[-1], deck_y)
        width = np.interp(abs(x), dx[-1], deck_w)
        for side in (-1, 1):
            stanchions = series(np.c_[x, height + 0.431, side * width * 0.921])
            s.add(drum(7, 0), stanchions @ S(0.041, 0.867, 0.041), ivory)
            for h in (0.434, 0.866):
                s.pipe(
                    np.c_[x, height + h, side * width * 0.921],
                    0.032,
                    walnut if h > 0.5 else ivory,
                    n=5,
                )


def chainplate(s, source, x, side):
    a = x / (47.0 * 0.996)
    width = 6.35 * (1.0 - max(0.0, abs(a) - 0.443) ** 2 * 3.196) ** 0.749
    anchor = v((x, 4.804 + 0.794 * a**4, side * min(3.76, width * 0.786)))
    direction = unit(source - anchor)
    s.cyl(anchor, 0.238, 0.233, iron, n=9)
    s.add(drum(8, 0.0), bar(anchor, anchor + 0.713 * direction, 0.091), gold)
    s.link(source, anchor + 0.432 * direction, 0.043, iron, n=6)


def liner(s):
    from history_promenade import promenade

    hull(s)
    promenade(s, ivory, navy)
    # Bridge, aeration cowls and buff chimneys.
    s.box((-25.107, 10.451, 0.0), (5.273, 2.084, 8.111), ivory, 0.014)
    s.box((-25.41, 10.846, 0.0), (5.084, 0.693, 9.131), navy, 0.010)
    s.box((-25.41, 11.347, 0.0), (6.314, 0.312, 9.199), ivory, 0.015)
    # Separate panes on the raised bridge, with a bright line of brass
    # beneath the sill. The watch can see the bow from either side.
    for sign in (-1, 1):
        s.link((-27.97, 10.451, 4.569 * sign), (-22.87, 10.451, 4.569 * sign), 0.059, gold, n=7)
        for i in range(7):
            x = -27.536 + 0.706 * i
            s.box(
                (x, 10.843, 4.568 * sign),
                (0.611, 0.491, 0.033),
                tallow if i in (0, 3) else patina,
                0.046,
            )
            s.box((x - 0.343, 10.846, 4.593 * sign), (0.064, 0.686, 0.054), ivory, 0.027)
    for x in (-16.0, 0.0, 16.0):
        with s.scope(T(x, 9.703, 0.0) @ Z(-0.111)):
            s.cyl(
                (0.0, 3.79, 0.0),
                2.223,
                8.071,
                mat("cb7931", 0.33, 0.429, wear=0.47, kind=202),
                n=31,
                b=0.01,
            )
            s.cyl((0.0, 7.22, 0.0), 2.269, 2.591, navy, n=31, b=0.006)
            s.cyl((0.0, 8.536, 0.0), 2.354, 0.183, iron, n=31, b=0.01)
            for side in (-1, 1):
                for k in (-1, 1):
                    s.link(
                        (side * 1.681, 6.617, k * 1.49),
                        (side * 5.45, 0.0, k * 3.87),
                        0.049,
                        cable,
                        n=5,
                    )
                s.link((2.26, 0.0, 0.63 * side), (2.26, 7.677, 0.63 * side), 0.116, iron, n=7)
            for y in (0.707, 5.931, 7.941):
                s.cyl((0.0, y, 0.0), 2.317, 0.116, iron, n=26, b=0.0)
            # Service ladder up the lee side of the funnel and twin stays.
            for dx in (1.189, 1.661):
                s.link((dx, 0.0, 1.939), (dx, 7.731, 1.939), 0.047, iron, n=6)
            for y in np.arange(0.3, 7.81, 0.346):
                s.link((1.173, y, 1.956), (1.69, y, 1.956), 0.042, iron, n=6)
            for y in (0.831, 3.669, 6.943):
                s.link((1.47, y, 1.474), (1.47, y, 1.921), 0.061, iron, n=7)
    for side in (-1, 1):
        for i in range(8):
            x = (i - 3.5) * 6.39
            bead(s, (x, 9.932, side * 4.388), (2.67, 0.531, 0.713), ivory, detail=6)
            bead(s, (x, 10.279, side * 4.389), (2.66, 0.196, 0.692), walnut, detail=6)
            for sign in (-1, 1):
                s.pipe(
                    [
                        (x + 1.83 * sign, 9.92, side * 3.18),
                        (x + 1.83 * sign, 11.154, side * 3.37),
                        (x + 1.83 * sign, 11.524, side * 4.41),
                        (x + 1.83 * sign, 10.66, side * 4.41),
                    ],
                    0.071,
                    ivory,
                    n=5,
                )
        for i in range(6):
            x = -21.37 + i * 7.61
            s.pipe(
                [
                    (x, 9.54, side * 2.83),
                    (x, 11.721, side * 2.83),
                    (x - 0.412, 12.151, side * 2.83),
                    (x - 0.843, 12.19, side * 2.83),
                ],
                [0.267, 0.306, 0.351, 0.612],
                ivory,
                n=10,
            )
            s.cyl((x - 0.85, 12.19, side * 2.83), 0.54, 0.063, navy, Z(pi / 2), n=10, b=0.0)
    for x in (-34.0, 32.0):
        s.add(taper(0.221, 0.057, 12), T(x, 14.4, 0.0) @ Z(-0.041) @ S(1.0, 18.37, 1.0), wood)
        s.cyl((x + 0.276, 17.1, 0.0), 0.73, 0.781, oak, n=12, b=0.014)
        for side in (-1, 1):
            chainplate(s, v([x + 0.371, 22.69, 0.0]), x + side * 9.19, side)
            chainplate(s, v([x + 0.05, 15.11, 0.0]), x + side * 6.92, side)
            s.link((x + 0.1, 12.16, 0.0), (x + side * 4.417, 15.16, side * 0.44), 0.093, wood, n=6)
            s.link(
                (x + side * 4.417, 15.161, side * 0.44), (x + 0.413, 21.13, 0.0), 0.033, iron, n=5
            )
    s.pipe(
        [(-33.63, 22.61, 0.0), (-14.0, 20.974, 0.0), (17.0, 20.973, 0.0), (32.413, 22.61, 0.0)],
        0.042,
        iron,
        n=5,
    )
    standard(s, T(32.417, 22.747, 0.0) @ Y(pi), (4.13, 2.413), "8c2119", 4, detail=0.47)
    for x0, x1, y0, y1 in ((-33.63, -14.0, 22.61, 20.974), (17.0, 32.413, 20.973, 22.61)):
        for i, (hue, u) in enumerate(
            zip(("173551", "b44231", "c4ae79", "772820"), (0.164, 0.317, 0.491, 0.674))
        ):
            x = x0 + (x1 - x0) * u
            y = y0 + (y1 - y0) * u
            standard(
                s,
                T(x, y, 0.031) @ Y(0.12 * i),
                (0.876, 1.033),
                hue,
                4,
                seed=851 + i,
                vertical=True,
                detail=0.341,
            )
    # A breaking bow wave under the anchor, and the widening wake aft.
    for side in (-1, 1):
        spray(
            s,
            671 + side,
            (-43.83, 0.012, side * 3.144),
            (1.634, 0.184, 0.731),
            (7.914, 5.264, side * 2.347),
            0.096,
            2751,
        )
        spray(
            s,
            914 + side,
            (37.71, -0.171, side * 5.87),
            (6.416, 0.271, 0.692),
            (6.211, 3.813, side * 1.917),
            0.074,
            1331,
        )


def liner_position(t):
    return (
        T(-8.1 - 7.1 * t, -2.131 + 0.487 * sin(t * 1.92), -91.884)
        @ Y(0.243)
        @ Z(0.021 * sin(t * 1.64))
    )


def voyage(s):
    ship_deck(s)
    # A geometric grid with progressively longer wavelengths behind the ship.
    zaxis = np.r_[
        np.linspace(10.0, -38.0, 202),
        np.linspace(-38.27, -135.0, 134),
        np.linspace(-136.6, -631.0, 69),
    ]
    xaxis = np.r_[
        np.linspace(-361.0, -84.0, 49),
        np.linspace(-83.37, 83.37, 438),
        np.linspace(84.0, 361.0, 49),
    ]
    z, x = np.meshgrid(zaxis, xaxis, indexing="ij")
    s.add(
        surface(x, 0.0, z),
        lambda c: T(-4.37 * c.local, -2.041, 0.0),
        mat("0a4358", 0.093, 0.261, wear=0.047, kind=216, p1=0.954),
    )
    with s.scope(lambda c: liner_position(c.local)):
        liner(s)
    for side in (-1, 1):
        spray(
            s,
            347 + side,
            (1.83 + 3.67 * side, -0.89, -3.04),
            (0.813, 0.186, 0.267),
            (-2.671, 6.174, 1.117),
            0.021,
            421,
        )
    # The first sign of flight is the cast shadow of a wing overhead.
    with s.scope(
        lambda c: T(c.distance + 5.131 + (84.097 - c.t) * 14.31, 9.634, -8.839) @ Y(-pi / 2)
    ):
        s.box((0.0, 0.0, 0.0), (10.746, 0.117, 1.66), navy, 0.0)
        bead(s, (0.0, 0.13, -0.372), (0.482, 0.374, 2.973), navy)
        s.box((0.0, 0.0, -3.11), (2.901, 0.089, 0.847), navy, 0.0)
    motes(s, 2119, 623, "d9edff", (0.003, 0.018), (26.0, 5.6, 18.0), (-3.28, -1.327, 0.0), 0.186)


def flight(s):
    from history_airframe import Plane, biplane

    # The ivory carrier. A horizontal wooden walk embedded in its crown keeps
    # all boot contacts at y=0 all the way to the rounded rag-and-dope tip.
    transform = T(-1.967, 0.0, 0.0) @ S(1.364) @ T(0.0, -1.5743, -0.926)
    with s.scope(transform):
        biplane(s, carrier=True)
        for k in (-1, 1):
            s.box(
                (1.917, 1.57431, 0.926 + 0.089 * k),
                (5.493, 0.002, 0.171),
                mat("704129", 0.038, 0.589, wear=0.263, kind=227, p1=0.317 * k, p2=1.0),
                0.0,
            )
            s.box((1.917, 1.577, 0.926 + 0.169 * k), (5.493, 0.004, 0.014), gold, 0.0)
            for x in np.linspace(-0.71, 4.553, 21):
                s.cyl((x, 1.577, 0.926 + 0.142 * k), 0.007, 0.003, iron, n=7, b=0.0)
        wing = Plane(5.13, 1.28, 0.84, carrier=True)
        # Corded seams along the actual cambered cross sections.
        for x in np.arange(-1.207, 4.833, 0.302):
            top = wing.section(x, np.linspace(0.0, 0.676, 37), 1.0)
            s.pipe(top + [0, 0.001, 0], 0.0037, cloth("ba884d"), n=5)

    def companion(c):
        t = c.local
        # The second machine falls behind the walker, banks, then climbs into
        # the silver lining. Propeller, rudder and control horn phases continue.
        x = -15.661 + 7.13 * t + 5.23 * smooth(0.691, 1.421, t)
        z = -14.69 + 2.617 * t
        y = -1.74 - 1.46 * sin(2.31 * t) + 1.412 * t - 0.914 * sin(min(pi, t * 2.361)) ** 2
        bank = -0.18 - 0.437 * sin(2.443 * t - 0.52)
        pitch = -0.238 + 0.169 * cos(2.46 * t)
        heading = 0.786 + 0.293 * sin(2.084 * t + 0.817)
        return T(x + c.distance, y, z) @ Y(heading) @ X(pitch) @ Z(bank) @ S(0.937)

    with s.scope(companion):
        biplane(s)
