"""The stairs of the old city.

The procession leaves a narrow opening to the sun. Cut nine shallow steps
behind the audience, turn the next flight toward the terrace and carry its
long sight line through a second pair of colonnades. The two leaves of the
bronze doors sit open, held by their pivot shoes.
"""

from functools import lru_cache
from math import cos, pi, sin, tau

import numpy as np
from monument.geometry import (
    arch,
    ball,
    drum,
    join,
    lathe,
    mat,
    ribbon,
    rim,
    surface,
)
from monument.space import I, S, T, X, Y, Z, series, v

from history_craft import (
    bead,
    bronze,
    gilt,
    oak,
    patina,
    plaster,
    stone,
    stone_course,
    timber,
    tint,
)

GATE = 1.162
SPAN = 4.514
WALL = -7.412
ASHLAR = stone("ca9d65", 0.754, 0.417)
CHALK = stone("ead0a1", 0.692, 0.391)
RUSSET = stone("866247", 0.817, 0.481)
CINNABAR = plaster("8c3d2c", 0.671)
INK = plaster("164649", 0.391)
LIMESTONE = plaster("efd2a7", 0.367)
WOOD = timber("542f1f")
VERDIGRIS = bronze("265344", 0.507)
FILIGREE = bronze("c39146", 0.362)
GLOW = mat("ff872d", 0.024, 0.329, 2.967, 0.151)
LAMP = mat("ffa62e", 0.019, 0.411, 3.661, 0.017, 218)


@lru_cache(None)
def rosette(n=9):
    leaf = ball(9, 5).place(T(y=0.472) @ S(0.196, 0.463, 0.097))
    return join(*(leaf.place(Z(k * tau / n)) for k in range(n)))


@lru_cache(None)
def plaque(n=10):
    ring = rim(0.078, 26, 6).place(X(pi / 2))
    petals = rosette(n)
    boss = ball(14, 7).place(T(z=0.071) @ S(0.183, 0.183, 0.16))
    return join(ring, petals, boss)


def door(s, x, z, k):
    """Cedar stiles, inset panels with studs, eight-lobed bronze bosses."""
    with s.scope(T(x, 1.829, z) @ Y(-k * 1.249) @ S(1.0, 0.817, 1.0)):
        s.box((-k * 0.743, 1.089, 0.0), (1.512, 2.185, 0.151), WOOD, 0.019)
        for u in (0.06, 1.421):
            s.box((-k * u, 1.099, 0.098), (0.139, 2.204, 0.069), patina, 0.034)
            for y in (0.057, 0.21, 0.53, 0.868, 1.326, 1.673, 2.011):
                bead(s, (-k * u, y, 0.142), (0.037, 0.037, 0.026), gilt, detail=4)
        for u in (0.372, 0.779, 1.137):
            s.box((-k * u, 1.113, 0.088), (0.073, 2.163, 0.041), oak, 0.021)
        for y in (0.093, 0.793, 1.447, 2.099):
            s.box((-k * 0.741, y, 0.127), (1.481, 0.071, 0.047), FILIGREE, 0.019)
        for j in range(3):
            y = 0.443 + 0.667 * j
            for i in range(2):
                at = (-k * (0.427 + i * 0.62), y, 0.119)
                s.box(at, (0.539, 0.553, 0.063), VERDIGRIS, 0.031)
                s.add(plaque(8), T(at) @ T(z=0.04) @ S(0.212), FILIGREE)
        s.add(rim(0.113, 25, 6), T(-k * 1.287, 1.123, 0.191) @ X(pi / 2) @ S(0.101), gilt)
        bead(s, (-k * 1.287, 1.218, 0.169), (0.063, 0.063, 0.071), patina, detail=6)


@lru_cache(None)
def fluted():
    return lathe(
        [
            (0.266, 0.0),
            (0.266, 0.094),
            (0.251, 0.106),
            (0.237, 0.173),
            (0.224, 0.493),
            (0.221, 0.711),
            (0.204, 0.951),
            (0.226, 0.98),
            (0.226, 1.0),
        ],
        56,
        14,
        0.059,
    )


def shaft(s, x, z, y, h, scale=1.0, ornate=False):
    """Pale shaft on a warm base, carved acanthus crown and rolled fillet."""
    with s.scope(T(x, y, z) @ S(scale)):
        s.box((0.0, 0.079, 0.0), (0.759, 0.158, 0.759), RUSSET, 0.018)
        s.box((0.0, 0.173, 0.0), (0.701, 0.061, 0.701), CHALK, 0.016)
        s.add(
            lathe(
                [
                    (0.329, 0.189),
                    (0.31, 0.237),
                    (0.289, 0.246),
                    (0.294, 0.284),
                    (0.273, 0.304),
                    (0.251, 0.32),
                ],
                21,
            ),
            I,
            ASHLAR,
        )
        s.add(fluted(), T(y=0.32) @ S(1.0, h - 0.697, 1.0), CHALK)
        crown = lathe(
            [
                (0.206, -0.374),
                (0.253, -0.331),
                (0.261, -0.29),
                (0.316, -0.197),
                (0.334, -0.153),
                (0.387, -0.121),
                (0.387, -0.043),
            ],
            27,
            9,
            0.037,
        )
        s.add(crown, T(y=h), ASHLAR)
        s.box((0.0, h - 0.049, 0.0), (0.861, 0.099, 0.861), CHALK, 0.021)
        if not ornate:
            return
        for yy, r, w, c in (
            (0.293, 0.296, 0.031, patina),
            (0.351, 0.278, 0.047, FILIGREE),
            (0.437, 0.267, 0.019, gilt),
            (h - 0.417, 0.235, 0.051, patina),
            (h - 0.377, 0.247, 0.037, FILIGREE),
            (h - 0.136, 0.389, 0.038, FILIGREE),
        ):
            s.add(drum(24, 0.069), T(y=yy) @ S(r, w, r), c)
        leaf = ball(7, 4).place(T(0.0, h - 0.251, 0.282) @ X(0.462) @ S(0.061, 0.144, 0.043))
        s.add(leaf, v([Y(i * tau / 15.0) for i in range(15)]), CHALK)
        for k in (-1, 1):
            s.add(plaque(7), T(k * 0.291, h - 0.169, 0.31) @ S(0.099), gilt)


def lamp(s, x, y, z, seed, hang=None, height=1.0):
    """Pierced dish full of glowing oil, with a plaited central wick."""
    rng = np.random.default_rng(seed)
    with s.scope(T(x, y, z)):
        if hang is None:
            stand = lathe(
                [
                    (0.136, 0.0),
                    (0.141, 0.051),
                    (0.074, 0.091),
                    (0.049, 0.109),
                    (0.034, 0.734),
                    (0.059, 0.788),
                    (0.049, 0.812),
                    (0.114, 0.94),
                    (0.111, 0.974),
                ],
                23,
                7,
                0.061,
            )
            s.add(stand, S(1.0, height, 1.0), patina)
            for yy in (0.117, 0.691, 0.747, 0.791):
                s.add(drum(19, 0.12), T(y=yy * height) @ S(0.064, 0.037, 0.064), FILIGREE)
            at = height
        else:
            at = 0.0
            s.link((0.0, hang, 0.0), (0.0, 0.394, 0.0), 0.009, WOOD, n=6)
            s.add(rim(0.143, 16, 6), T(y=0.381) @ X(pi / 2) @ S(0.041), gilt)
            for i in range(3):
                a = tau * i / 3.0
                s.link(
                    (0.191 * cos(a), 0.017, 0.191 * sin(a)), (0.0, 0.374, 0.0), 0.0079, patina, n=5
                )
        bowl = lathe(
            [
                (0.0, -0.116),
                (0.081, -0.103),
                (0.109, -0.081),
                (0.161, -0.047),
                (0.199, -0.017),
                (0.204, 0.014),
                (0.181, 0.014),
                (0.139, -0.043),
                (0.0, -0.074),
            ],
            25,
        )
        s.add(bowl, T(y=at), FILIGREE)
        s.add(drum(19, 0), T(y=at + 0.006) @ S(0.171, 0.014, 0.171), GLOW)
        wicks = lathe([(0.426, 0.0), (0.419, 0.3), (0.267, 0.58), (0.041, 0.913), (0.001, 1.0)], 7)
        phase = rng.uniform(0.0, tau, 9)
        r = rng.uniform(0.019, 0.121, 9)
        centres = np.c_[r * np.cos(phase), np.full(9, at + 0.013), r * np.sin(phase)]
        dims = np.c_[np.full(9, 0.063), 0.227 - 1.11 * r, np.full(9, 0.051)]
        s.add(
            wicks,
            series(centres, dims),
            LAMP,
            extra=np.c_[np.full(9, 65.0), phase, np.zeros((9, 2))],
        )


def vault(s):
    """Warm amber reveal, a ring of sculpted petals and a band of lapis."""
    z = WALL + 0.708
    r = 1.681
    for j in range(-2, 3):
        x = GATE + SPAN * j
        with s.scope(T(x, 2.881, z)):
            s.add(arch(r - 0.019, r + 0.049, 0.119, n=47), I, FILIGREE)
            s.add(arch(r + 0.093, r + 0.32, 0.1, n=42), I, INK)
            s.add(arch(r + 0.357, r + 0.391, 0.128, n=41), I, gilt)
            angles = (np.arange(19) + 0.5) * pi / 19
            places = v([Z(a) @ T(r + 0.209, 0.0, 0.057) @ S(0.088) for a in angles])
            s.add(rosette(8), places, FILIGREE)
            # The curved intrados catches the repeated scratches of the joints.
            for dz in (-0.391, -0.741, -1.067):
                s.add(arch(r - 0.077, r - 0.011, 0.033, n=41), T(z=dz), RUSSET)
            s.add(plaque(12), T(0.0, r + 0.263, 0.201) @ S(0.241), gilt)
        if j == 2:
            continue
        axis = x + 0.5 * SPAN
        s.box((axis, 1.721, z - 0.226), (0.471, 3.442, 0.644), CINNABAR, 0.011)
        for k in (-1, 1):
            shaft(s, axis + 0.324 * k, z + 0.314, 0.092, 2.887, 0.992, True)
        s.box((axis, 3.051, z + 0.191), (1.441, 0.183, 1.051), ASHLAR, 0.019)
        s.box((axis, 3.141, z + 0.243), (1.52, 0.083, 1.114), CHALK, 0.018)
        s.box((axis, 3.501, z - 0.064), (0.714, 0.681, 0.917), INK, 0.017)
        s.add(plaque(9), T(axis, 3.49, z + 0.419) @ S(0.278), FILIGREE)


def ascent(s):
    """A broad, raking flight of steps. Keep the final opening clear of
    house fronts so that the light at its top leads past the first arcade."""
    land = 0.684
    for j in range(9):
        x = GATE + 0.486 * (1.0 - j / 8)
        y = land + 0.127 * (j + 0.5)
        z = -4.189 - 0.302 * j
        stone_course(s, (x, y, z), 3.971, 0.307, 0.127, CHALK, 0.669, seed=521 + j)
        s.box((x, y - 0.297, z), (3.957, 0.477, 0.294), RUSSET, 0.0)
        s.box((x, y + 0.031, z + 0.144), (3.969, 0.021, 0.036), ASHLAR, 0.041)
        # A long woven runner with two edge stripes follows the stone risers.
        for dx, width, c in (
            (0.0, 1.741, CINNABAR),
            (-0.773, 0.027, FILIGREE),
            (0.773, 0.027, FILIGREE),
        ):
            s.box((x + dx, y + 0.061, z), (width, 0.008 if dx == 0.0 else 0.014, 0.309), c, 0.0)
            s.box((x + dx, y, z + 0.159), (width, 0.127, 0.013 if dx == 0.0 else 0.018), c, 0.0)
    # The flat sill extends beyond the open bronze doors.
    for j in range(8):
        stone_course(
            s, (GATE, 1.691, -6.978 - 0.491 * j), 4.617, 0.494, 0.273, CHALK, 0.774, seed=937 + j
        )
    for k in (-1, 1):
        for j in (0, 4, 8):
            x = GATE + 0.486 * (1.0 - j / 8) + k * 1.329
            y = land + 0.127 * (j + 1)
            z = -4.189 - 0.302 * j
            lamp(s, x, y, z, 742 + 3 * j + k, height=0.827 + 0.027 * j)
        door(s, GATE + k * 1.553, WALL - 0.017, k)
    # Turn away up the hill, one more level visible through the portal.
    for j in range(11):
        x = GATE - 0.091 * j
        y = 1.829 + 0.121 * (j + 0.5)
        z = -10.853 - 0.344 * j
        stone_course(s, (x, y, z), 7.81, 0.346, 0.121, CHALK, 0.817, seed=834 + j)
    s.box((-0.619, 1.423, -16.31), (14.87, 3.49, 4.181), LIMESTONE, 0.013)
    for i in range(-4, 5):
        shaft(s, -0.537 + i * 1.479, -14.921, 3.169, 4.437, 1.14, False)
    for y, h, c in ((8.201, 0.276, RUSSET), (8.417, 0.157, FILIGREE), (8.573, 0.193, CHALK)):
        s.box((-0.621, y, -14.881), (14.34, h, 1.92), c, 0.019)
    for k in (-1, 1):
        x = GATE + 2.057 * k
        for i in range(4):
            shaft(
                s,
                x - 0.349 * i,
                -8.827 - i * 1.543,
                1.827 + 0.379 * max(0, i - 1),
                3.421,
                0.897,
                False,
            )


def canopy(s):
    """Hanging panels span the gaps between the freestanding pillars."""
    for j in range(-2, 2):
        x = GATE + SPAN * (j + 0.5)
        z = -5.972
        top = 4.127 + 0.137 * cos(j * 2.7)
        s.link((x - 0.667, top, z), (x + 0.667, top, z), 0.027, WOOD, n=8)
        for k in (-1, 1):
            s.link(
                (x + 0.459 * k, top + 0.011, z),
                (x + 0.459 * k, top + 0.241, z - 0.673),
                0.021,
                patina,
                n=7,
            )
            bead(s, (x + 0.657 * k, top, z), (0.053, 0.053, 0.053), gilt, detail=4)
        # Fold toward the wall at the middle. Pin the hem under the two
        # small embroidered discs. The shader adds wind between the pins.
        u, t = np.meshgrid(np.linspace(-0.5, 0.5, 34), np.linspace(0.0, 1.0, 51))
        fold = 19.43 * u + 0.937 * np.cos(4.0 * u + 0.73 * j) + 1.396 * t
        width = 0.778 + 0.091 * t
        qx = x + u * width
        qy = top - 1.763 * t - 0.137 * np.cos(pi * u) * t + 0.011 * np.sin(fold) * t
        qz = (
            z
            + 0.054 * np.sin(fold)
            + 0.013 * np.sin(2.46 * fold - 0.33 * t)
            + 0.079 * np.sin(t * pi)
        )
        banner = surface(qx, qy, qz, uv=np.stack((u + 0.5, t), -1), flip=True)
        s.add(
            banner,
            I,
            mat("98391e" if j % 2 else "1b474c", 0.014, 0.649, wear=0.214, kind=247, p1=j),
        )
        for k in (-1, 1):
            xx = x + k * 0.361
            s.add(plaque(8), T(xx, top - 1.817, z + 0.101) @ S(0.067), FILIGREE)
            s.link((xx, top - 1.797, z + 0.073), (xx, top - 1.984, z + 0.011), 0.029, FILIGREE, n=6)
    for j in (-1, 0, 1):
        x = GATE + SPAN * j
        z = -6.251
        # Bronze suspension and small lamp chains.
        for k in (-1, 1):
            t = np.linspace(0.0, 1.0, 31)
            p = np.column_stack(
                (
                    x + 1.93 * k * t,
                    4.491 - 1.099 * t - 0.971 * t * (1.0 - t),
                    z + 0.083 * np.sin(3.1 * t),
                )
            )
            s.add(ribbon(p, 0.0161, 6), I, patina)
            for i in (17, 25) if j == 0 else (9, 17, 25):
                q = p[i]
                length = 0.369 + 0.069 * cos(1.17 * i)
                lamp(s, q[0], q[1] - length, q[2], 1471 + 7 * i + k, hang=length)
        s.link((x, 4.481, z), (x, 4.641, z - 0.467), 0.021, patina, n=6)
        if j != 0:
            lamp(s, x, 3.617, z, 123 + j, hang=0.874)


def gateway(s):
    vault(s)
    ascent(s)
    canopy(s)
    petals(s)


def petals(s):
    """Late arrivals from the balconies, and the curled petals on the road."""
    rng = np.random.default_rng(1284)
    for i, colour in enumerate(("9d2015", "c1532b", "e7a330", "debf89")):
        t, u = np.meshgrid(np.linspace(0.0, 1.0, 7), np.linspace(-1.0, 1.0, 5), indexing="ij")
        x = (t - 0.5) * 0.043 + 0.007 * u * u
        z = 0.019 * (0.1 + 0.94 * np.sin(pi * t * 0.944) ** 0.793) * u
        y = 0.0047 * (u**2) + 0.007 * t * t + 0.0043 * np.sin(3.21 * u + 1.6 * t) * t
        blade = surface(x, y, z, uv=np.stack((t, u), -1))
        n = (121, 71, 91, 97)[i]
        centres = np.zeros((n, 3), "f")
        centres[:, 0] = rng.uniform(-1.77, 9.87, n)
        lane = np.where(rng.random(n) < 0.61, -1.0, 1.0)
        centres[:, 2] = lane * rng.uniform(0.229, 0.919, n)
        centres[:, 1] = rng.uniform(-0.0021, 0.0013, n)
        # Keep the scattered colour in small drifts, out of the heel line.
        for j in range(0, n, 7):
            count = min(n - j, 7)
            centres[j : j + count, 0] = centres[j, 0] + rng.normal(0.0, 0.171, count)
        dims = rng.uniform(0.533, 1.08, (n, 1)) * rng.uniform(0.769, 1.123, (n, 3))
        m = series(centres, dims, rng.uniform(0.0, tau, n))
        landed = mat(colour, 0.034, 0.659, wear=0.131, kind=203)
        s.add(blade, m, tint(landed, rng.uniform(0.679, 1.18, n)))
        # Every falling petal has its own landing, walk-up and flutter
        # phases. It remains at that contact through the rest of the shot.
        pick = np.arange(0, n, 13)
        p = centres[pick].copy()
        p[:, 2] = -rng.uniform(0.482, 0.731, len(p))
        size = rng.uniform(0.673, 1.139, len(p))
        m = series(p, size)
        t = rng.uniform(0.3, 8.71, len(p))
        lift = rng.uniform(0.779, 1.312, len(p))
        phase = rng.uniform(0.0, tau, len(p))
        yaw = rng.uniform(0.0, tau, len(p))
        s.add(
            blade,
            m,
            mat(colour, 0.031, 0.684, wear=0.139, kind=248),
            extra=np.c_[t, lift, phase, yaw],
        )
