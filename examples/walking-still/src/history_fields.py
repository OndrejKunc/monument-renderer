"""A whole river valley lights up in the wake of a single torch.

The high route lies at y=0. Below it the river cuts two winding banks into
the land, with tessellated grain plots and scattered granaries on the banks.
"""

from math import atan, cos, pi, sin, tau

import numpy as np
from monument.geometry import Shape, ball, cube, drum, join, mat, ribbon, surface
from monument.space import I, S, T, X, Y, Z, bar, series, v
from scipy.spatial import cKDTree

from history_craft import (
    black,
    ebony,
    gilt,
    motes,
    palms,
    plaster,
    ridges,
    scree,
    standard,
    stone,
    taper,
    timber,
    tint,
    wood,
)
from history_harvest import grain
from history_reedbank import alluvium, bank_life, braziers, courts, settlement


def river(z):
    d = -z
    return 3.18 + 0.479 * d + 6.1 * np.sin(d * 0.157 - 0.87) + 0.061 * d * np.sin(0.221 * d)


def width(z):
    return 2.26 + np.abs(z) * 0.043 + 0.517 * np.sin(z * 0.32)


def terrain(x, z):
    x, z = np.asarray(x), np.asarray(z)
    fall = np.clip((-z - 2.61) / 8.71, 0.0, 1.0)
    fall = fall * fall * (3.0 - 2.0 * fall)
    shore = np.clip((np.abs(x - river(z)) - width(z) - 0.4) * 0.714, -1.23, 0.0)
    ripples = 0.12 * np.sin(0.45 * x + 0.13 * z) * np.cos(0.46 * z - 0.56) + 0.071 * np.sin(
        1.38 * x - 0.21 * z
    )
    hummock = 0.011 * np.sin(x * 5.31 + z * 2.7) + 0.008 * np.sin(11.9 * z + 1.81 * x)
    ridge = np.clip(abs(z) * 0.71 - 0.34, 0.0, 1.0)
    return -0.006 + fall * (-8.84 + shore) + ridge * (ripples * (0.74 - 0.32 * fall) + hummock)


def hawks(s, count=11, seed=92, scale=1.0, origin=(8.0, 2.8, -21.0), span=8.0, speed=2.4):
    rng = np.random.default_rng(seed)
    # Long-necked ibises. Baked as one mesh to flex around the pectoral joint.
    body = [
        ball(8, 4).place(S(0.079, 0.082, 0.226)),
        ribbon(
            [(0.0, 0.021, 0.067), (0.0, 0.052, 0.23), (0.0, 0.083, 0.38), (0.0, 0.077, 0.493)],
            [0.064, 0.031, 0.042, 0.005],
            5,
        ),
    ]
    for sign in (-1, 1):
        p = v(
            [
                [0, 0.0, 0.08],
                [0.269, 0.013, 0.162],
                [0.75, 0.044, -0.047],
                [0.597, 0.022, -0.154],
                [0.223, 0.0, -0.139],
                [0, 0.0, -0.112],
            ]
        )
        p[:, 0] *= sign
        body.append(Shape(p, [0, 1, 4, 0, 4, 5, 1, 2, 3, 1, 3, 4]))
        body.append(
            ribbon([(0.031 * sign, -0.013, -0.106), (0.052 * sign, -0.028, -0.33)], 0.009, 3)
        )
    flock = join(*body)
    arm = rng.uniform(-1.0, 1.0, count)
    positions = np.c_[
        arm * span,
        rng.uniform(-0.45, 0.62, count) - 0.54 * abs(arm),
        rng.uniform(-1.6, 1.3, count) + np.abs(arm) * 1.6,
    ]
    with s.scope(
        lambda c: T(v(origin) + v([speed * (c.local - 2.0), 0.179 * c.local, 0.331 * c.local]))
    ):
        transforms = series(
            positions, rng.uniform(0.67, 1.0, count) * scale, rng.uniform(1.22, 1.54, count)
        )
        motion = np.column_stack(
            (rng.uniform(6.0, 9.0, count), rng.uniform(0, tau, count), np.zeros((count, 2)))
        )
        s.add(flock, transforms, mat("3e3931", 0.06, 0.68, wear=0.214, kind=215), extra=motion)


def mark_course(s, first, start, drop):
    """Keep a whole course on one setting-out line, including its windows.

    The crest vertex stage uses the last two material parameters for the
    assembly date and height below grade. A negative drop keys the individual
    village blocks to the timing of the expanding river banks.
    """
    for i in range(first, len(s.items)):
        mesh, local, material, group, extra = s.items[i]
        m = v(material).copy()
        m[..., 10:12] = (start, drop)
        s.items[i] = mesh, local, m, group, extra


PORT_SEED = 978


def cooking_fires():
    """Two strong fires overlooking the river, in world metres."""
    _, flames = courts(PORT_SEED, river, width, terrain)
    near = flames[(flames[:, 2] > -25.0) & (flames[:, 0] > -2.0) & (flames[:, 0] < 5.0)]
    if len(near) < 2:
        near = flames
    order = np.argsort(near[:, 3])
    return 0.529 * near[order[-2:], :][:, (0, 2)].ravel()


def early_town(s, seed):
    # Towers on the rise before the next plain. Distinct ramparts cross the bend.
    rng = np.random.default_rng(seed)
    first = len(s.items)
    base = v(
        [[x, -8.99, z] for x in np.arange(16.0, 32.0, 2.38) for z in np.arange(-12.0, -19.0, -2.14)]
    )
    base[:, 0] += rng.uniform(-0.32, 0.32, len(base))
    scale = rng.uniform(0.81, 1.16, len(base))
    m = series(base, scale, rng.uniform(-0.127, 0.125, len(base)))
    s.add(cube(0.043, 1), m @ T(y=1.61) @ S(2.43, 3.52, 2.31), plaster("c29757"))
    s.add(cube(0), m @ T(y=3.12) @ S(2.53, 0.174, 2.42), timber("765228"))
    s.add(cube(0.04, 1), m @ T(y=3.33) @ S(2.34, 0.46, 2.23), plaster("a7764c"))
    for x in (-0.91, -0.6, -0.29, 0.02, 0.33, 0.64, 0.95):
        s.add(cube(0), m @ T(x, 3.017, 1.14) @ S(0.098, 0.121, 0.442), ebony)
        light = np.c_[
            rng.uniform(51.37, 53.113, len(m)), rng.uniform(0.0, tau, len(m)), np.zeros((len(m), 2))
        ]
        s.add(
            cube(0),
            m @ T(x, 2.32, 1.15) @ S(0.153, 0.343, 0.142),
            mat("ff9842", 0.0, 0.41, 4.87, 0.07, 236),
            extra=light,
        )
    for x in (13.7, 18.3, 22.9):
        with s.scope(T(x, -8.95, -10.52)):
            s.box((0.0, 2.1, 0.0), (1.31, 4.87, 1.27), plaster("a16939"), 0.036)
            s.box((0.0, 4.51, 0.0), (1.51, 0.64, 1.44), plaster("a97747"), 0.03)
            for off in (-0.57, 0.0, 0.57):
                s.box((off, 4.92, 0.59), (0.29, 0.38, 0.27), plaster("b7874e"), 0.018)
            s.box((0.0, 3.52, 0.637), (0.18, 0.62, 0.06), black, 0.0)
            s.box((2.3, 1.68, 0.0), (4.01, 3.8, 0.72), stone("95663c"), 0.014)
    mark_course(s, first, 51.89, 3.17)
    with s.scope(T(21.57, -8.86, -24.3) @ S(1.46, 1.31, 1.46)):
        terraces(s, True)


def terraces(s, far=False):
    """A terraced sanctuary. The retaining walls are buttressed at each storey.
    A long, open ceremonial stair climbs from the river between two parapets.
    """
    rng = np.random.default_rng(576)
    dark = plaster("724732")
    fired = plaster("af7950")
    glazed = stone("366169")
    sand = plaster("c19461")
    light = mat("ffa952", 0.0, 0.41, 3.46, 0.07, 236)
    date = 51.86 if far else 51.99
    for level in range(5):
        first = len(s.items)
        w = 9.91 - level * 1.747
        h = level * 1.241
        s.box((0.0, h + 0.597, 0.0), (w, 1.33, w * 0.844), fired, 0.018)
        s.box((0.0, h + 1.23, 0.0), (w + 0.259, 0.173, w * 0.844 + 0.23), sand, 0.016)
        s.box((0.0, h + 1.106, 0.0), (w + 0.184, 0.08, w * 0.844 + 0.137), dark, 0.008)
        # A recessed panel between each rib, with a ceramic band under the eaves.
        for side in (-1, 0):
            span, depth = (0.844 * w, w) if side else (w, 0.844 * w)
            n = round(span / 0.723)
            wall = Y(side * tau / 4) @ T(0.0, h, depth / 2)
            posts = v(
                [
                    wall @ T(x, 0.54, 0.07)
                    for x in np.linspace(-span / 2 + 0.116, span / 2 - 0.116, n)
                ]
            )
            s.add(
                cube(0.041, 1),
                posts @ Z(0.011) @ S(0.263, 1.13, 0.207),
                tint(sand, rng.uniform(0.81, 1.14, len(posts))),
            )
            s.add(cube(0), posts @ T(0.0, 0.39, 0.114) @ S(0.286, 0.141, 0.09), glazed)
            if level > 1:
                # Short windows overlook the river. Dawn reaches the upper rooms first.
                recess = posts[:-1] @ T((span - 0.232) / (2 * (n - 1)), 0.211, -0.074)
                s.add(
                    cube(0),
                    recess @ S(0.149, 0.278, 0.058),
                    light,
                    extra=np.c_[
                        rng.uniform(51.24, 52.95, n - 1),
                        rng.uniform(0.0, tau, n - 1),
                        np.zeros((n - 1, 2)),
                    ],
                )
            # A broad enamel ribbon and gilded insets pick up blue hour.
            s.add(cube(0), wall @ T(y=1.073, z=0.129) @ S(span + 0.143, 0.103, 0.076), glazed)
            s.add(cube(0), wall @ T(y=1.134, z=0.143) @ S(span + 0.16, 0.024, 0.061), gilt)
            if level in (1, 3):
                pennants = [wall @ T(sign * (span / 2 - 0.643), 1.178, 0.317) for sign in (-1, 1)]
                standard(
                    s,
                    pennants,
                    (0.537, 0.987),
                    "982d19",
                    4,
                    seed=619 + level,
                    vertical=True,
                    detail=0.44,
                )
            if not far:
                # The two walls meet at one corner. Light it only once.
                for sign in (-1, 1) if side else (1,):
                    end = wall @ T(sign * (span * 0.5 - 0.088), 1.357, 0.041)
                    s.add(taper(1.0, 0.863, 7), end @ S(0.113, 0.211, 0.113), dark)
                    braziers(
                        s,
                        end @ T(y=0.147) @ S(0.586),
                        v((date + level * 0.184 + 0.26, level * 1.38 + sign, 0.0, 0.0)),
                    )
        mark_course(s, first, date + level * 0.184, 1.76 + level * 1.241)
    first = len(s.items)
    # Stair descends west toward the water, with solid cheeks beneath it.
    stairs = []
    for k in range(39):
        t = (k + 0.5) / 39
        stairs.append(
            T(-0.94 - 5.13 * t, 3.187 * (1.0 - t), 0.0) @ S(0.156, 6.374 * (1.0 - t), 1.18)
        )
    stairs = v(stairs)
    s.add(cube(0.013, 1), stairs, tint(sand, rng.uniform(0.81, 1.12, len(stairs))))
    for sign in (-1, 1):
        s.add(cube(0.018, 1), stairs @ T(0.0, -0.03, 0.527 * sign) @ S(1.0, 1.161, 0.171), fired)
        s.add(
            cube(0.018, 1),
            bar([-0.903, 6.768, 0.623 * sign], [-6.23, 0.176, 0.623 * sign], 0.248),
            sand,
        )
    mark_course(s, first, date + 0.647, 7.19)
    first = len(s.items)
    # Roofed sanctuary, with four visible columns, gold-capped horns and woven banners.
    with s.scope(T(0.0, 6.37, 0.0)):
        s.box((0.13, 0.54, -0.061), (1.786, 1.19, 1.116), dark, 0.021)
        s.box((0.0, 1.23, 0.0), (2.797, 0.312, 2.189), glazed, 0.018)
        s.box((0.0, 1.413, 0.0), (2.944, 0.112, 2.232), sand, 0.013)
        for x in (-1.18, -0.376, 0.376, 1.18):
            for z in (-0.844, 0.844):
                s.box((x, 0.567, z), (0.218, 1.21, 0.218), sand, 0.014)
                s.box((x, 0.978, z), (0.263, 0.177, 0.263), gilt, 0.014)
                s.box((x, 1.593, z), (0.237, 0.32, 0.231), sand, 0.015)
        for z in (-0.466, 0.0, 0.466):
            s.add(
                cube(0.013, 1),
                T(-0.771, 0.561, z) @ S(0.081, 0.661, 0.19),
                light,
                extra=v([51.637 + z, 0.381 + z, 0.0, 0.0]),
            )
        for sign in (-1, 1):
            s.cyl((-0.99, 1.753, sign * 0.877), 0.034, 1.74, ebony, n=7, b=0.0)
        standard(
            s,
            [T(-0.99, 2.53, z) for z in (-0.877, 0.877)],
            (1.43, 0.418),
            "9d321d" if far else "9b3b20",
            0.0,
            seed=241 if far else 954,
            detail=0.36,
        )
    mark_course(s, first, date + 0.894, 9.79)


def trading_route(s):
    """Reed boats carry baskets between the two banks. Poles dip to follow
    the bend. The processional road becomes a timber bridge upstream.
    """
    from history_extras import cast

    rush = timber("af7945")
    for i, (z0, offset, pace, hue) in enumerate(
        (
            (-16.0, 1.01, -0.581, "b85324"),
            (-24.4, -1.06, 0.477, "c79563"),
            (-35.94, 0.734, -0.621, "ac4124"),
            (-46.0, -0.53, 0.446, "cfab72"),
        )
    ):

        def steer(c, start=z0, speed=pace, shift=offset):
            t = c.local
            z = start + speed * t
            x = river(z) + shift
            heading = atan((river(z + 0.1) - river(z - 0.1)) / 0.2) + (pi if speed < 0 else 0.0)
            err = 0.041 * sin(3.417 * t + start)
            return T(x, -9.07 + err, z) @ Y(heading) @ Z(err) @ X(0.037 * cos(1.621 * t + start))

        with s.scope(steer):
            z = np.linspace(-2.31, 2.31, 31)
            a = np.linspace(-1.0, 1.0, 11)
            t = z[:, None] / 2.31
            beam = 0.703 * (1.0 - t * t) ** 0.53
            y = -0.176 + 0.474 * a * a + 0.603 * t**4
            s.add(surface(beam * a, y, z[:, None], flip=True), I, rush)
            for sign in (-1, 1):
                s.pipe(np.c_[sign * beam.ravel(), y[:, 0], z], 0.066, ebony, n=5)
                s.pipe(
                    [
                        (0.0, 0.731, 2.234 * sign),
                        (0.0, 1.091, 2.457 * sign),
                        (0.0, 1.367, 2.253 * sign),
                        (0.0, 1.329, 2.137 * sign),
                    ],
                    [0.134, 0.104, 0.083, 0.013],
                    rush,
                    n=6,
                )
            for q in (-0.81, -0.43, 0.123, 0.761):
                s.box((0.0, 0.186, q), (1.143, 0.136, 0.292), wood, 0.017)
            s.cyl((0.0, 1.437, 0.383), 0.051, 2.827, wood, n=6, b=0.0)
            s.link((-1.21, 2.659, 0.378), (1.21, 2.659, 0.378), 0.047, rush, n=5)
            standard(
                s, T(0.0, 2.641, 0.42), (2.153, 1.67), hue, 4, 753 + i, vertical=True, detail=0.341
            )
            for sign in (-1, 1):
                s.link((sign * 1.117, 2.65, 0.381), (sign * 0.414, 0.267, -1.34), 0.014, rush, n=4)
                s.add(
                    taper(0.73, 1.0, 9),
                    T(sign * 0.326, 0.419, 0.876) @ S(0.214, 0.409, 0.237),
                    rush,
                )
            s.cyl((0.0, 0.38, 1.693), 0.061, 0.61, ebony, n=6, b=0.0)
            braziers(s, T(0.0, 0.681, 1.693) @ S(0.736), v((51.364 + i * 0.287, i, 0.0, 0.0)))
            cast(s, "hauler", [T(-0.16, 0.228, -0.729) @ S(0.674)], 815 + i, lod=2)
            with s.scope(
                lambda c, k=i: T(0.377, 0.973, -0.41) @ X(0.613 * sin(3.827 * c.local + 1.93 * k))
            ):
                s.link((-0.176, 0.149, 0.0), (0.881, -1.417, 0.0), 0.037, wood, n=5)
                s.add(taper(0.104, 0.041, 6), bar((0.561, -0.972, 0.0), (0.934, -1.481, 0.0)), rush)

    z = -30.331
    x = river(z)
    with s.scope(T(x, -8.417, z)):
        posts = v(
            [T(px, 0.0, pz) for px in (-4.21, -1.94, 0.437, 2.527, 4.327) for pz in (-0.623, 0.623)]
        )
        s.add(drum(7, 0), posts @ T(y=-0.871) @ S(0.093, 3.717, 0.091), ebony)
        braziers(
            s,
            posts @ T(y=1.003) @ S(0.871),
            np.c_[
                np.linspace(51.871, 53.37, len(posts)),
                np.arange(len(posts)),
                np.zeros((len(posts), 2)),
            ],
        )
        for side in (-1, 1):
            timberline = np.linspace(-4.71, 4.71, 14)
            diagonal = v(
                [
                    bar((x0, 0.114, side * 0.627), (x1, 0.691, side * 0.627), 0.038)
                    for x0, x1 in zip(timberline[:-1], timberline[1:])
                ]
            )
            s.add(drum(5, 0), diagonal, rush)
            s.link((-4.687, 0.72, side * 0.611), (4.661, 0.72, side * 0.611), 0.051, wood, n=6)
        deck = v([T(px, 0.0, 0.0) @ S(0.257, 0.169, 1.514) for px in np.arange(-4.84, 4.86, 0.267)])
        s.add(cube(0), deck, tint(rush, np.random.default_rng(744).uniform(0.73, 1.21, len(deck))))
        with s.scope(lambda c: T(c.local * 0.361, 0.091, 0.0)):
            cast(
                s,
                "hauler",
                [
                    T(px, 0.0, 0.0) @ Y(pi / 2) @ S(0.731)
                    for px in (-3.81, -2.61, -2.06, -0.73, 0.249)
                ],
                536,
                lod=2,
                gait=0.417,
            )


def floodplain(s):
    homes, sparks = settlement(s, PORT_SEED, river, width, terrain, mark_course)
    tree = cKDTree(sparks[:, [0, 2]])
    z, x = np.meshgrid(np.linspace(-4.0, -78.0, 264), np.linspace(-1.0, 1.0, 31), indexing="ij")
    across = river(z) + x * (width(z) + 1.0)
    s.add(
        surface(across, 0.0, z),
        T(y=-9.07),
        mat("223944", 0.412, 0.18, wear=0.035, kind=216, p1=0.093),
    )
    walls = alluvium(s, river, width, terrain, homes, tree, sparks)
    bank_life(s, homes, sparks, walls, terrain, river, width, mark_course)
    first = len(s.items)
    trading_route(s)
    mark_course(s, first, 52.13, 2.19)
    with s.scope(T(5.93, 0.0, -3.4)):
        early_town(s, 518)
    rng = np.random.default_rng(128)
    first = len(s.items)
    copses = []
    for i in range(68):
        z = rng.uniform(-53.0, -9.0)
        x = river(z) + (-1 if i % 2 else 1) * (width(z) + rng.uniform(0.61, 1.86))
        copses.append((x, terrain(x, z), z, rng.uniform(1.43, 3.01)))
    palms(s, copses, 217, True)
    palms(
        s,
        [
            (x, terrain(x, z), z, h)
            for x, z, h in (
                (15.41, -6.14, 3.67),
                (17.12, -7.2, 3.85),
                (12.48, -9.41, 3.12),
                (14.72, -9.11, 4.91),
                (19.8, -7.47, 4.73),
                (3.72, -9.41, 2.7),
            )
        ],
    )
    palms(
        s,
        [
            (21.0 + k * 1.27, terrain(21.0 + k * 1.27, -12.1), -12.1, 4.48 + 0.541 * np.sin(k))
            for k in range(9)
        ],
        341,
        True,
    )
    mark_course(s, first, 52.17, 3.47)
    return tree, sparks


def fields(s, banks=None, heights=None):
    if banks is None or heights is None:
        from crest import banks, heights
    with s.scope(S(0.529)):
        tree, sparks = floodplain(s)
    banks(s, tree, sparks)
    first = len(s.items)
    ridges(
        s,
        126,
        [
            (-48.0, -4.91, 13.2, "795b3f"),
            (-69.0, -5.0, 21.9, "897853"),
            (-96.0, -3.1, 29.3, "81705b"),
        ],
        (-104.0, 189.0),
    )
    mark_course(s, first, 52.06, 45.0)
    # The upper gate on the near escarpment stays at full scale.
    with s.scope(T(17.821, -4.68, -10.66)):
        terraces(s)
    first = len(s.items)
    palms(
        s,
        [
            (13.74, -3.97, -5.72, 6.73),
            (15.37, -4.71, -6.47, 7.35),
            (16.71, -4.73, -7.2, 6.571),
            (18.74, -4.76, -8.37, 7.4),
        ],
        637,
    )
    mark_course(s, first, 52.46, 8.17)
    grain(s, 302, heights)

    def upper(x, z):
        return heights(x, z)[0]

    first = len(s.items)
    scree(s, upper, stone("927357"), 1240, 2100, 0.086, (1.15, 17.0), (-1.24, 1.86))
    mark_course(s, first, 51.39, -0.54)
    first = len(s.items)
    hawks(s, 16, origin=(7.0, 2.63, -28.0), speed=2.64)
    mark_course(s, first, 53.73, 8.73)
    motes(s, 1136, 751, "eebb6f", (0.0027, 0.0123), (17.0, 6.0, 13.0), (-0.876, 0.24, 0.0), 0.166)
