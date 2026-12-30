"""Quarry to the pyramid. Stacked courses, sledges, and a river temple."""

from math import pi, sin, tau

import numpy as np
from monument.geometry import (
    Shape,
    cube,
    drum,
    lathe,
    mat,
    rim,
    surface,
)
from monument.space import I, S, T, X, Y, Z, bar, series, v

from history_craft import (
    bead,
    chalk,
    gilt,
    motes,
    oak,
    ochre,
    palms,
    patina,
    ridges,
    scree,
    sediment,
    standard,
    stone,
    stone_course,
    taper,
    terra,
    timber,
    tint,
    wood,
)
from history_fields import hawks
from history_quarry import PLANE, TRACK, caravan

lapis = mat("184661", 0.243, 0.42, wear=0.41)
henna = mat("9e331a", 0.124, 0.622, wear=0.47)
jet = stone("362c2a")
sunstone = stone("d7ab66")
basalt = stone("52412e")
carved = mat("be884f", 0.04, 0.691, wear=0.289, kind=221)


def slope(x, z):
    x, z = np.asarray(x), np.asarray(z)
    fall = np.clip((abs(z) - 0.47) * 0.42, 0.0, 1.0)
    dune = np.sin(0.42 * z + np.sin(0.71 * x)) * 0.091 + 0.047 * np.sin(1.09 * x + 1.6 * z)
    gravel = 0.029 * np.sin(4.66 * x - 0.42 * z) * np.cos(5.9 * z + 0.51 * x)
    earth = -0.006 + fall * (dune + gravel)
    lane = np.clip((1.91 - np.abs(z - TRACK)) / 0.703, 0.0, 1.0)
    return earth + lane * lane * (3.0 - 2.0 * lane) * (PLANE - earth)


def pyramidion():
    """Each facet has one normal. The four edges can catch a hard glint."""
    angle = np.arange(4) * pi / 2.0
    feet = np.c_[np.cos(angle), np.zeros(4), -np.sin(angle)]
    tip = np.tile([0.0, 1.0, 0.0], (4, 1))
    vertices = np.stack((feet, np.roll(feet, -1, axis=0), tip), axis=1)
    uv = np.tile([[0.0, 0.0], [1.0, 0.0], [0.5, 1.0]], (4, 1))
    return Shape(vertices, np.arange(12), uv=uv)


def pyramid(s, x, z, h, rotation, seed, steps, cap=0.066):
    """Three-dimensional courses with staggered joints. The asymmetric capped
    face catches the sun, the stepped flank is silhouetted against the haze.
    """
    rng = np.random.default_rng(seed)
    side = 1.57 * h
    thick = h / steps

    def courses(material, phase):
        marked = v(material).copy()
        marked[..., 10:] = (h, phase)
        return marked

    with s.scope(T(x, -0.57, z) @ Y(rotation)):
        # Infill prevents pinpricks of sky between weathered corners.
        corn = lathe([(1.0, 0), (0.0, 1.0)], 4)
        s.add(
            corn,
            Y(pi / 4) @ S(side * 0.697, h * 0.99, side * 0.697),
            courses(tint(ochre, 0.59), -84),
        )
        for flank in (0, -1, 1):
            matrices = []
            colors = []
            for row in range(steps):
                f = row / steps
                if f >= 1.0 - cap:
                    break
                edge = side * (1.0 - f)
                count = max(1, round(edge / (thick * 2.15)))
                xbound = np.linspace(-edge * 0.5, edge * 0.5, count + 1)
                # Offset the joints without a straight vertical seam or a
                # repeated diagonal from one course to the next.
                bond = (0.351 * sin(row * 2.293 + seed) + 0.186 * sin(row * 0.743)) * thick
                xbound[1:-1] += bond + rng.uniform(-0.39, 0.39, count - 1) * thick
                centers = (xbound[1:] + xbound[:-1]) * 0.5
                positions = np.c_[
                    centers,
                    np.full(count, (row + 0.49) * thick),
                    edge * 0.5 + thick * rng.uniform(-0.66, -0.48, count),
                ]
                sizes = np.c_[
                    np.diff(xbound) - thick * 0.013,
                    thick * rng.uniform(0.967, 1.04, count),
                    thick * rng.uniform(1.06, 1.28, count),
                ]
                matrices.append(series(positions, sizes))
                # Sand groups entire beds of limestone in slightly different shades.
                bed = 0.931 + 0.116 * sin(row * 0.328) + 0.073 * sin(row * 0.799)
                colors.append(rng.uniform(0.71, 1.279, count) * bed)
            # Retain a deep lee-side shadow beyond the close CSM footprint.
            bounce = 0.526 if flank < 0 else 1.07
            s.add(
                cube(0.028, 1) if steps > 60 else cube(0),
                Y(flank * pi / 2) @ np.concatenate(matrices),
                courses(tint(stone("d4a361", scale=0.274), np.concatenate(colors) * bounce), -83),
            )
        if cap:
            scale = cap + 0.009
            s.add(
                pyramidion(),
                T(y=h * (1.0 - scale))
                @ Y(pi / 4)
                @ S(side * 0.713 * scale, h * scale, side * 0.713 * scale),
                courses(mat("f4bd56", 0.679, 0.273, wear=0.261, kind=243), -85),
            )


def obelisk(s, point, h):
    with s.scope(T(point) @ S(h / 9.67)):
        s.box((0, 0.24, 0), (1.54, 0.72, 1.6), basalt, 0.021)
        s.box((0, 0.675, 0), (1.31, 0.178, 1.38), ochre, 0.024)
        s.box((0, 0.79, 0), (1.11, 0.117, 1.21), jet, 0.016)
        pyramidion = lathe([(0.713, 0.8), (0.507, 8.93), (0.491, 9.024)], 4)
        s.add(pyramidion, Y(pi / 4), carved)
        s.add(lathe([(0.524, 8.95), (0.481, 9.08), (0.0, 9.76)], 4), Y(pi / 4), gilt)
        for side in (-1, 1):
            s.beam((side * 0.427, 0.816, 0.513), (side * 0.316, 8.91, 0.37), 0.023, 0.028, patina)
        for off in (0.846, 1.02, 8.81, 8.92):
            d = 1.03 if off < 2 else 0.754
            s.box((0.0, off, 0.0), (d, 0.041, d), gilt, 0.009)


def solar_disk(s, xy, size):
    """Winged sun with staggered inlaid feathers and open spaces."""
    with s.scope(T(xy) @ S(size)):
        bead(s, (0, 0, 0.0), (0.237, 0.223, 0.126), gilt, detail=12)
        s.add(rim(0.077, 32, 5), T(z=0.034) @ X(pi / 2) @ S(0.263), lapis)
        for sign in (-1, 1):
            for layer in (0, 1):
                for i in range(14):
                    u = i / 14
                    x = 0.241 + u * 1.13
                    y = 0.221 - 0.366 * sin(1.91 * u + 0.47) - 0.1 * layer
                    start = (x * sign, y + 0.166, 0.0 - 0.054 * layer)
                    end = (
                        (x + 0.173 + 0.13 * u) * sign,
                        y - 0.128 - 0.117 * u,
                        0.0 - 0.044 * layer,
                    )
                    s.add(
                        taper(1, 0.31, 5),
                        bar(start, end, 0.062, 0.047),
                        (gilt, lapis, henna, lapis)[(i + layer * 2) % 4] if layer else gilt,
                    )
            s.pipe(
                [
                    (sign * (0.181 + u * 1.28), 0.414 - 0.366 * sin(1.91 * u + 0.47), 0.034)
                    for u in np.linspace(0, 1, 13)
                ],
                0.042,
                gilt,
                7,
            )


def lotus(s, positions, h):
    """Bundled papyrus shafts, blue faience rings, layered floral capitals."""
    roots = series(positions) @ S(h / 7.8)
    base = lathe(
        [(0.962, 0.0), (0.962, 0.231), (0.804, 0.31), (0.799, 0.39), (0.72, 0.437), (0.67, 0.491)],
        24,
    )
    s.add(base, roots, ochre)
    rings = [
        (0.657, 0.41),
        (0.612, 0.69),
        (0.641, 0.811),
        (0.629, 1.21),
        (0.612, 2.77),
        (0.548, 5.62),
        (0.56, 5.97),
    ]
    s.add(lathe(rings, 48, 16, 0.059), roots, sunstone)
    collar = lathe(
        [(0.529, 5.958), (0.637, 6.239), (0.802, 6.49), (0.969, 6.75), (1.11, 6.836)], 40, 10, 0.041
    )
    s.add(collar, roots, lapis)
    for i in range(13):
        u = i * tau / 13
        s.add(
            taper(0.73, 1.0, 6),
            roots @ Y(u) @ bar((0, 5.94, 0.557), (0, 6.82, 1.094), 0.104, 0.057),
            gilt,
        )
    for dy, r, band, m0 in (
        (0.516, 0.698, 0.132, henna),
        (0.661, 0.673, 0.089, lapis),
        (0.749, 0.696, 0.053, gilt),
        (1.198, 0.666, 0.153, lapis),
        (1.42, 0.679, 0.092, gilt),
        (5.279, 0.599, 0.237, lapis),
        (5.45, 0.616, 0.057, gilt),
        (5.693, 0.607, 0.24, henna),
        (5.91, 0.647, 0.182, gilt),
        (6.871, 1.173, 0.132, ochre),
        (7.014, 1.087, 0.17, sunstone),
    ):
        s.add(drum(24, 0), roots @ T(y=dy) @ S(r, band, r), m0)
    s.add(cube(0.021, 1), roots @ T(y=7.406) @ S(1.27, 0.65, 1.32), chalk)
    s.add(cube(0.016, 1), roots @ T(y=7.789) @ S(1.65, 0.18, 1.69), ochre)


def guardian_leg(s, x, sign, granite):
    """Deep relief on the throne. Ankle, calf, kneecap and carved sandal."""
    lower = lathe(
        [
            (0.123, 0.483),
            (0.167, 0.552),
            (0.151, 0.739),
            (0.16, 0.91),
            (0.201, 1.087),
            (0.248, 1.38),
            (0.251, 1.521),
            (0.224, 1.72),
            (0.269, 1.846),
            (0.29, 1.938),
            (0.266, 2.031),
        ],
        23,
        smoothness=True,
    )
    y = lower.data[:, 1]
    lower.data[:, 2] += 0.72 - 0.082 * np.exp(-(((y - 1.348) / 0.246) ** 2))
    s.add(lower, T(x=x), granite)
    bead(s, (x, 1.943, 0.384), (0.349, 0.327, 0.681), granite)
    bead(s, (x, 1.843, 0.882), (0.208, 0.226, 0.151), granite)
    bead(s, (x, 0.55, 0.81), (0.204, 0.113, 0.328), granite)
    bead(s, (x, 0.598, 0.698), (0.166, 0.148, 0.177), granite)
    s.add(drum(21, 0.051), T(x, 0.456, 0.842) @ S(0.232, 0.058, 0.388), patina)
    for k in range(5):
        dx = sign * (-0.151 + 0.078 * k)
        toe = (x + dx, 0.521, 1.128 - 0.008 * k * k)
        bead(s, toe, (0.056 - 0.005 * k, 0.054 - 0.004 * k, 0.108 - 0.011 * k), granite, detail=5)
    s.pipe(
        [
            (x - 0.197, 0.508, 0.951),
            (x - 0.126, 0.593, 0.984),
            (x, 0.635, 1.01),
            (x + 0.126, 0.593, 0.984),
            (x + 0.197, 0.508, 0.951),
        ],
        0.021,
        gilt,
        n=7,
    )
    for j in (0, 1):
        s.add(
            drum(20, 0.013),
            T(x, 0.726 + j * 0.052, 0.72) @ S(0.162, 0.037, 0.162),
            gilt if j else lapis,
        )


def guardian_kilt(s):
    """Carved pleated linen draped across both knees and a lapis inlay."""
    x = np.linspace(-0.71, 0.71, 73)[None, :]
    u = np.linspace(0.0, 1.0, 22)[:, None]
    fold = 0.011 * np.sin(x * 83.0 - 0.431 * u + 3.64 * x * u)
    v0 = np.clip((u - 0.391) / 0.609, 0.0, 1.0)
    wrap = 1.0 - np.sqrt(np.clip(1.0 - (x / 0.731) ** 2, 0.0, 1.0))
    knee = 0.048 * np.cos((np.abs(x) - 0.35) * 5.31)
    z = 0.034 + 1.069 * np.sin(np.minimum(1.0, u / 0.619) * pi / 2.0) - 0.323 * wrap
    z += v0 * (0.071 + fold) + knee * np.sin(np.pi * v0)
    y = 2.403 - 0.147 * u - 0.492 * v0**2 - 0.133 * wrap + 0.084 * np.cos(5.6 * x) * v0 + fold
    s.add(surface(x, y, z), surf=stone("cda674", 0.683, 0.68))
    for j in (0, 1):
        xyz = np.c_[x.ravel(), y[-1 - j], z[-1 - j]]
        s.pipe(xyz, 0.019 if j else 0.023, lapis if j else gilt, n=6)
    s.box((0.0, 1.504, 1.152), (0.255, 0.742, 0.067), lapis, 0.014)
    for sign in (-1, 1):
        s.box((0.126 * sign, 1.486, 1.193), (0.024, 0.743, 0.033), gilt, 0.004)
    s.add(drum(17, 0), T(0.0, 1.783, 1.191) @ X(pi / 2.0) @ S(0.126, 0.052, 0.126), gilt)
    s.add(drum(21, 0), T(0.0, 1.783, 1.224) @ X(pi / 2.0) @ S(0.083, 0.031, 0.083), henna)


def colossus(s, m):
    """A seated mythic guardian, crowned by a sun, in the dark of the portico."""
    from history_figures import bust

    granite = stone("946948", 0.567)
    with s.scope(m):
        s.box((0, 0.2, 0), (2.14, 0.47, 2.38), terra, 0.027)
        s.box((0, 1.13, -0.536), (1.73, 1.94, 1.32), carved, 0.024)
        s.box((0, 2.08, -1.02), (1.03, 4.27, 0.34), stone("93663f"), 0.02)
        for sign in (-1, 1):
            x = 0.348 * sign
            guardian_leg(s, x, sign, granite)
            bead(s, (0.711 * sign, 2.963, -0.378), (0.28, 0.679, 0.286), granite, Z(-0.16 * sign))
            s.link(
                (0.779 * sign, 2.559, -0.348), (0.547 * sign, 2.397, 0.726), 0.164, granite, n=12
            )
            bead(s, (0.514 * sign, 2.369, 0.823), (0.15, 0.104, 0.263), granite)
            s.pipe(
                [
                    (0.489 * sign, 2.377, 0.748),
                    (0.399 * sign, 2.361, 0.811),
                    (0.353 * sign, 2.342, 0.968),
                ],
                [0.069, 0.057, 0.033],
                granite,
                n=8,
            )
            for k in range(4):
                dx = sign * (0.422 + 0.061 * k)
                s.pipe(
                    [
                        (dx, 2.379, 0.886),
                        (dx, 2.338, 1.047 - 0.024 * k),
                        (dx, 2.261, 1.114 - 0.018 * k),
                        (dx - 0.011 * sign, 2.161 + 0.014 * k, 1.157 - 0.017 * k),
                    ],
                    [0.041, 0.038, 0.034, 0.023],
                    granite,
                    n=6,
                )
            s.add(rim(0.093, 19, 5), T(0.558 * sign, 2.404, 0.618) @ X(1.736) @ S(0.179), gilt)
        bead(s, (0, 2.111, -0.089), (0.734, 0.332, 0.69), carved)
        guardian_kilt(s)
        s.add(
            lathe(
                [
                    (0.513, 1.997),
                    (0.59, 2.477),
                    (0.574, 2.684),
                    (0.819, 3.257),
                    (0.777, 3.461),
                    (0.25, 3.766),
                ],
                32,
                smoothness=True,
            ),
            T(z=-0.38) @ S(1.0, 1.0, 0.684),
            granite,
        )
        for i in range(8):
            s.add(
                rim(0.057, 30, 4),
                T(0, 3.291 + i * 0.061, -0.267)
                @ X(0.343)
                @ S(0.81 - i * 0.043, 0.6, 0.636 - i * 0.031),
                gilt if i % 2 else lapis,
            )
        solar_disk(s, (0.0, 2.97, 0.181), 0.357)
        face = T(0.0, 4.117, -0.362) @ S(4.36, 3.98, 3.903) @ T(y=-1.59)
        s.add(bust(False, 0), face, stone("b77b49", 0.48, 0.61))
        # Inlaid eyes and horizontal brows above a carved, geometric beard.
        bead(s, (0.0, 3.829, 0.115), (0.094, 0.014, 0.028), patina)
        s.add(taper(0.73, 1.0, 11), T(0.0, 3.546, 0.167) @ X(0.014) @ S(0.071, 0.341, 0.074), lapis)
        for k in range(6):
            s.add(drum(10, 0), T(0.0, 3.409 + k * 0.057, 0.167) @ S(0.074, 0.014, 0.083), gilt)
        for sign in (-1, 1):
            bead(s, (sign * 0.147, 4.106, 0.084), (0.079, 0.031, 0.042), chalk, Z(sign * 0.067))
            bead(s, (sign * 0.146, 4.113, 0.122), (0.026, 0.029, 0.017), jet)
            s.pipe(
                [
                    (sign * 0.054, 4.104, 0.112),
                    (sign * 0.121, 4.141, 0.134),
                    (sign * 0.178, 4.137, 0.129),
                    (sign * 0.233, 4.103, 0.094),
                    (sign * 0.339, 4.132, 0.033),
                ],
                [0.011, 0.014, 0.021, 0.019, 0.004],
                jet,
                n=7,
            )
            s.pipe(
                [
                    (sign * 0.052, 4.209, 0.123),
                    (sign * 0.171, 4.217, 0.108),
                    (sign * 0.233, 4.203, 0.082),
                    (sign * 0.311, 4.18, -0.014),
                ],
                [0.014, 0.026, 0.023, 0.004],
                jet,
                n=7,
            )
            cheek = T(sign * 0.414, 3.956, -0.279) @ Z(-sign * 0.153)
            s.add(taper(1.0, 0.719, 9), cheek @ S(0.196, 0.973, 0.344), lapis)
            for i in range(11):
                s.add(
                    drum(10, 0),
                    cheek @ T(y=i * 0.081 - 0.441) @ S(0.207 - 0.004 * i, 0.029, 0.357 - 0.007 * i),
                    gilt,
                )
        bead(s, (0, 4.342, -0.292), (0.487, 0.317, 0.454), lapis)
        s.add(drum(32, 0), T(0, 4.258, -0.291) @ S(0.509, 0.086, 0.473), gilt)
        bead(s, (0, 4.829, -0.273), (0.353, 0.367, 0.12), gilt)
        s.pipe(
            [(0.0, 4.141, 0.113), (0.0, 4.341, 0.209), (0.0, 4.539, 0.187), (0.0, 4.536, 0.281)],
            [0.031, 0.041, 0.067, 0.033],
            gilt,
            n=8,
        )


def temple(s):
    with s.scope(T(13.71, -0.14, -8.836) @ Y(-0.41)):
        for i in range(4):
            stone_course(
                s,
                (1.0, -0.01 + 0.13 * i, 0.0),
                11.0 - 0.377 * i,
                7.3 - 0.42 * i,
                0.169,
                chalk,
                1.33,
                seed=95 + i,
            )
        positions = [(x, 0.42, z) for x in (-2.61, 0.14, 2.89, 5.64) for z in (1.37, -1.3, -4.01)]
        lotus(s, positions, 7.23)
        for k, m in enumerate((terra, sunstone, lapis, henna, gilt)):
            s.box(
                (1.436, 7.93 + (0.39, 0.91, 1.18, 1.32, 1.415)[k], -1.44),
                (11.32 + k * 0.1, (0.83, 0.24, 0.28, 0.112, 0.088)[k], 7.54 + k * 0.09),
                m,
                0.016,
            )
        s.box((1.41, 4.177, -4.51), (10.97, 8.64, 0.92), carved, 0.017)
        # A continuous painted cornice, with dark sockets beneath the eaves.
        for j in range(35):
            x = -3.952 + j * 0.319
            s.box((x, 8.82, 2.438), (0.26, 0.147, 0.101), gilt if j % 4 == 2 else lapis, 0.009)
            s.box((x, 8.04, 2.389), (0.192, 0.136, 0.16), patina, 0.008)
        for x in (-2.718, 5.566):
            s.box((x, 8.394, 2.369), (2.52, 0.534, 0.076), carved, 0.011)
        solar_disk(s, (1.41, 8.42, 2.48), 1.241)
        colossus(s, T(-1.276, 0.43, 1.947) @ S(1.29))
        colossus(s, T(3.683, 0.43, 1.748) @ S(1.14))
        poles = []
        for x in (-2.81, 2.83, 5.61):
            s.link((x, 0.37, 2.36), (x, 7.312, 2.36), 0.042, wood, n=8)
            s.link((x - 0.741, 6.82, 2.37), (x + 0.741, 6.82, 2.37), 0.058, gilt, n=8)
            poles.append(T(x, 6.83, 2.431))
        standard(s, poles, (1.28, 3.336), "8f241d", 3, vertical=True)
    obelisk(s, (-1.866, -0.14, -6.84), 8.63)
    obelisk(s, (-6.48, -0.18, -10.751), 9.03)
    lotus(s, [(x, -0.2, -11.521) for x in np.arange(-25.0, -5.67, 2.24)], 6.93)
    s.box((-15.57, 7.014, -11.52), (19.83, 0.932, 1.698), carved, 0.019)
    for y, m in ((6.68, lapis), (7.4, gilt), (7.63, terra)):
        s.box((-15.57, y, -11.52), (20.0, 0.163, 1.81), m, 0.006)


def quarry_hoist(s):
    """A limestone lintel clears the traveller as the camera passes beneath.
    The sling is bundled around the stone and hung from a solid oak spreader.
    """
    rope = timber("b39062")
    block = stone("c49b67", 0.81, 0.59)

    # The moving lift never intersects the hoe or the headdress at frames
    # shared by the two stages. The capstan bridge clears the full camera cone.
    def lift(c):
        t = c.local
        h = 2.761 + 0.089 * sin(2.441 * t) + 2.024 * max(0.0, t - 0.21)
        return T(0.541 + 0.094 * sin(2.917 * t), h, -0.717) @ Y(-0.151) @ Z(0.026 * sin(t * 3.611))

    with s.scope(lift):
        s.box((0.0, 0.823, 0.0), (2.817, 1.601, 1.859), block, 0.036)
        s.box((0.0, 0.311, 0.003), (2.861, 0.251, 1.887), carved, 0.014)
        s.box((0.0, 0.139, 0.004), (2.873, 0.056, 1.903), lapis, 0.016)
        for sign in (-1, 1):
            x = 0.847 * sign
            s.box((x, -0.013, 0.0), (0.241, 0.173, 2.31), oak, 0.018)
            for dx in (-0.039, 0.042):
                cord = x + dx
                s.pipe(
                    [
                        (cord * 0.78, 2.746, -0.006),
                        (cord, 1.638, 1.013),
                        (cord, -0.087, 1.007),
                        (cord, -0.122, 0.879),
                        (cord, -0.122, -0.903),
                        (cord, -0.074, -1.024),
                        (cord, 1.642, -1.021),
                        (cord * 0.78, 2.746, 0.0),
                    ],
                    0.046,
                    rope,
                    n=8,
                )
                s.link(
                    (cord * 0.78, 2.691, -0.028), (cord * 0.78, 10.343, -0.028), 0.039, rope, n=7
                )
            for z in (-1.0, 1.0):
                for i in range(5):
                    s.add(rim(0.191, 16, 5), T(x, 0.66 + i * 0.043, z) @ S(0.11), wood)
        s.box((0.0, 2.676, 0.0), (2.138, 0.231, 0.213), wood, 0.021)
        for sign in (-1, 1):
            for i in range(4):
                s.add(
                    rim(0.19, 16, 5),
                    T(sign * (0.577 + 0.054 * i), 2.671, 0.0) @ Z(pi / 2) @ S(0.137),
                    rope,
                )


def works(s):
    rng = np.random.default_rng(1168)
    # A ramp and hauling line rise at an angle across the unfinished flank.
    origin = T(9.47, 0.182, -17.29) @ Y(-0.53) @ Z(0.233)
    with s.scope(origin):
        for i in range(26):
            size = 1.93 + 0.47 * i
            s.box((i * 1.228, -size * 0.5, 0.0), (1.22, size, 3.81), terra, 0.002)
            for sign in (-1, 1):
                s.box((i * 1.228, 0.027, sign * 1.48), (1.217, 0.244, 0.44), ochre, 0.012)
                s.box((i * 1.228, 0.197, sign * 1.48), (1.216, 0.1, 0.51), chalk, 0.012)
        for lane in (-0.439, 0.423):
            s.box((14.51, 0.068, lane), (32.0, 0.129, 0.176), wood, 0.001)
        with s.scope(lambda c: T(0.67 * c.local, 0, 0)):
            s.box((4.86, 1.095, 0.0), (2.4, 1.93, 2.11), sunstone, 0.024)
    # Another sled passes behind the walker.
    caravan(s, slope, origin)
    for x, z, w, h in [
        (-3.0, -4.1, 2.2, 1.32),
        (10.87, -2.61, 1.69, 0.75),
        (12.57, -3.04, 1.78, 1.07),
        (-0.593, -9.41, 1.88, 0.96),
        (4.7, -10.21, 1.64, 0.94),
    ]:
        s.box((x, h * 0.47, z), (w, h, 1.3), tint(chalk, rng.uniform(0.76, 1.14)), 0.023, Y(0.163))
    for x in (9.13, -3.87):
        for k in range(6):
            s.cyl(
                (x + 0.164 * k, 0.114, -1.969), 0.082, 1.47, wood, X(pi / 2 + 0.102), n=10, b=0.01
            )


def nile(s):
    z, x = np.meshgrid(np.linspace(12.0, -29.0, 211), np.linspace(-31.0, 44.0, 297), indexing="ij")
    s.add(surface(x, slope(x, z), z), I, sediment("ca9455"))
    s.box((0, -0.841, -68.0), (271.0, 1.18, 128.0), sediment("c79858"), 0.0)
    ridges(s, 219, [(-82.0, -2.0, 11.1, "a97745"), (-98.0, -0.6, 14.61, "c89b63")])
    pyramid(s, 7.896, -54.0, 31.57, 0.571, 219, 83, 0.089)
    pyramid(s, -21.37, -49.0, 20.375, 0.618, 96, 44, 0.0)
    pyramid(s, 34.35, -61.0, 23.49, 0.27, 44, 55, 0.0)
    temple(s)
    works(s)
    quarry_hoist(s)
    palms(
        s,
        [
            (-4.32, 0.0, -3.2, 4.88),
            (-7.74, 0.0, -4.4, 3.96),
            (9.91, 0.0, -9.38, 4.91),
            (17.43, 0.0, -6.81, 3.09),
            (14.234, 0.0, -7.21, 3.44),
        ],
    )
    palms(
        s,
        [
            (
                k * 2.77 + 0.914 * sin(k * 2.11),
                0.0,
                -15.2 - sin(k) * 2.0,
                3.22 + 1.31 * sin(k * 2.41 - 0.371),
            )
            for k in (-4, -3.4, -2.7, -2, -1.0, -0.51, 0.29, 0.88, 2.3, 3.0, 4.0, 5.3, 6.1)
        ],
        754,
        True,
    )

    def stepped(x, z):
        return slope(x, z) - 0.117 * np.clip((1.51 - np.abs(z - TRACK)) / 0.51, 0.0, 1.0)

    scree(s, stepped, ochre, 713, 4588, 0.117, (-6.0, 15.0), (-11.0, 4.0))
    hawks(s, 13, 282, 0.924, (-6.0, 7.14, -27.1), 8.41, 3.34)
    motes(s, 1678, 516, "efbd73", (0.003, 0.0116), (17.0, 8.0, 12.0), (-1.68, 0.23, 0.0), 0.087)
