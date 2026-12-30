"""Street at the edge of sleep. Two lit boulevards and a crossing in the rain.

The station's three gold bands reappear on the skyline of the next chapter.
The only path between the buildings is aimed exactly at the little saddle
on the phone screen.
"""

from functools import lru_cache
from math import cos, sin, pi, tau

import numpy as np
from monument.geometry import ball, cube, drum, lathe, mat, surface, wheel
from monument.space import I, T, S, X, Y, Z, series, v
from future_works import (
    Parts,
    box,
    gasket,
    hoop_xy,
    install,
    pipe,
    rows,
    stick,
    xyz,
)
from future_traffic import rush, traffic
from future_foothills import foothills

TAR = mat("464953", 0.23, 0.332, 0.0, 0.0, 300)
BLOCK = mat("776f69", 0.07, 0.52, 0.0, 0.0, 301)
GRIT = mat("928676", 0.043, 0.677, 0.0, 0.337, 302)
STONE = mat("ae9074", 0.044, 0.661, 0.0, 0.274, 302)
BASALT = mat("414049", 0.183, 0.544, 0.0, 0.352, 302)
AGE = mat("6c4a32", 0.753, 0.306, 0.0, 0.177, 303)
BRONZE = mat("b98751", 0.79, 0.228, 0.0, 0.197, 303)
IRON = mat("232a30", 0.68, 0.328, 0.0, 0.314, 303)
METAL = mat("424951", 0.727, 0.244, 0.0, 0.172, 303)
RUBBER = mat("0c1316", 0.13, 0.471, 0.0, 0.15, 303)
TURQUOISE = mat("67ddfb", 0.08, 0.226, 3.67, 0.0, 307)
EMBER = mat("ff4b21", 0.078, 0.232, 4.77, 0.0, 307)
SUNSET = mat("ffba6f", 0.031, 0.212, 5.34, 0.0, 307)
PEARL = mat("ffe5b6", 0.081, 0.211, 2.26, 0.0, 307)
RED = mat("ff220a", 0.054, 0.182, 16.0, 0.0, 307)
GREEN = mat("31ffd3", 0.053, 0.178, 15.1, 0.0, 307)
FROST = mat("e1f7ff", 0.162, 0.213, 5.86, 0.0, 307)
GRILLE = mat("1c1c24", 0.521, 0.323, 0.0, 0.29, 303)
DARK = mat("15191c", 0.39, 0.186, 0.0, 0.017, 305)
AMBER = mat("ffc784", 0.073, 0.246, 1.57, 0.0, 308)
PLATE = mat("8c693e", 0.38, 0.284, 0.0, 0.034, 309)
LIGHTS = mat("5c7584", 0.632, 0.257, 0.0, 0.0, 310)


def ground(s):
    # A single surface for wet bitumen and road paint. No coplanar markings.
    s.box((20.0, -0.173, -68.5), (292.0, 0.346, 137.0), TAR, 0.0)
    s.box((20.0, -0.173, 20.5), (292.0, 0.346, 41.0), TAR, 0.0)
    # Retaining walls seen in section when the road slides to either side.
    # A thin hot line in the cut becomes the brass line on the new deck.
    for sign in (-1.0, 1.0):
        s.box((20.0, -13.31, sign * 4.93), (292.0, 26.0, 7.53), BASALT, 0.0)
        s.box((20.0, -0.636, sign * 0.383), (292.0, 0.71, 0.746), METAL, 0.0)
        s.box((20.0, -0.347, sign * 0.121), (292.0, 0.067, 0.223), BRONZE, 0.0)
        s.box((20.0, -0.43, sign * 0.011), (292.0, 0.032, 0.021), SUNSET, 0.0)
        for level in (-1.07, -4.78, -8.49, -12.2):
            s.box((20.0, level, sign * 0.874), (292.0, 0.28, 1.34), AGE, 0.0)
            s.box((20.0, level - 0.23, sign * 0.947), (292.0, 0.077, 1.02), AMBER, 0.0)
        for i in range(-1, 34):
            x = 14.0 + 4.33 * i
            s.box((x, -8.71, sign * 0.702), (0.39, 16.56, 1.148), STONE, 0.019)
            s.box((x, -7.77, sign * 0.138), (0.11, 13.43, 0.123), BRONZE, 0.01)
            s.box((x, -1.73, sign * 0.511), (0.571, 1.47, 0.913), METAL, 0.019)
            s.box((x, -1.385, sign * 0.043), (0.24, 0.487, 0.096), PEARL, 0.019)
    for sign in (-1.0, 1.0):
        x = 7.59 + sign * 7.61
        for z, depth in [(-11.61, 16.4), (-67.0, 77.14), (22.81, 38.8)]:
            # Leave a clear pedestrian cut between the rain channels.
            s.box((x + sign * 57.0, 0.056, z), (114.0, 0.112, depth), BLOCK, 0.0006)
            blocks = []
            for u in np.arange(z - depth * 0.5 + 0.489, z + depth * 0.5, 0.99):
                blocks.append(((x, 0.06, u), (0.26, 0.12, 0.98)))
            s.add(cube(0.034, 1), rows(blocks), GRIT)
        s.box((x + sign * 0.297, 0.001, -0.01), (1.3, 0.003, 5.91), BLOCK, 0.0)
        # Storm grate, grilles and a brass inspection cover.
        for z in (-2.573, 2.661):
            s.box((x - 0.311 * sign, 0.002, z), (0.438, 0.005, 0.743), RUBBER, 0.0)
            for zz in np.linspace(-0.344, 0.344, 18):
                s.box((x - 0.311 * sign, 0.009, z + zz), (0.418, 0.014, 0.016), METAL, 0.047)
            for u in (-0.187, 0.0, 0.187):
                s.box((x - 0.311 * sign + u, 0.011, z), (0.017, 0.011, 0.69), IRON, 0.028)
            s.box((x + 0.86 * sign, 0.0105, z * 0.897), (1.47, 0.023, 0.34), AGE, 0.021)
            u, w = np.meshgrid(np.linspace(-0.687, 0.687, 23), np.arange(-2, 3) * 0.061)
            marks = xyz(x + 0.86 * sign + u, 0.028, z * 0.897 + w).reshape(-1, 3)
            s.add(
                drum(7, 0.047),
                series(marks, np.tile((0.014, 0.013, 0.014), (len(marks), 1))),
                BRONZE,
            )
        # Tight perpendicular setback at the mouths of the promenade.
        for side in (-1.0, 1.0):
            for j in range(40):
                s.box(
                    (x + sign * (0.5 + j), 0.058, side * 3.415), (0.986, 0.116, 0.256), GRIT, 0.011
                )
    for x, z in ((1.38, -1.02), (9.17, 1.62), (15.82, -1.316)):
        s.cyl((x, 0.003, z), 0.341, 0.012, IRON)
        s.hoop((x, 0.011, z), 0.331, 0.0071, METAL, n=36)
        s.hoop((x, 0.011, z), 0.263, 0.004, METAL, n=36)
        for t in np.arange(30) * tau / 30:
            s.box(
                (x + 0.292 * cos(t), 0.013, z + 0.292 * sin(t)),
                (0.036, 0.005, 0.013),
                METAL,
                0.0,
                Y(-t),
            )
        for w in np.linspace(-0.185, 0.185, 7):
            s.box((x + w, 0.013, z), (0.011, 0.005, 0.418 - 2.7 * w * w), METAL, 0.0)


@lru_cache(None)
def apartment():
    o = Parts()
    o.set(
        "stone",
        box((0.0, 0.0, -0.257), (3.49, 3.646, 0.51)),
        box((0.0, -1.464, 0.137), (2.43, 0.22, 0.516)),
        box((0.0, 1.217, 0.089), (2.43, 0.297, 0.447)),
        box((0.0, 1.64, 0.144), (3.51, 0.171, 0.48)),
    )
    for k in (-1.0, 1.0):
        o.set(
            GRIT,
            box((k * 1.127, -0.103, 0.091), (0.167, 2.623, 0.387)),
            box((k * 1.47, -0.11, 0.13), (0.116, 3.317, 0.397)),
            box((k * 1.489, 1.316, 0.195), (0.371, 0.256, 0.433)),
        )
    o.set("pane", box((0.0, -0.107, 0.042), (2.134, 2.476, 0.073)))
    o.set(
        AGE,
        box((0.0, -0.13, 0.107), (0.049, 2.443, 0.082)),
        box((0.0, 0.631, 0.106), (2.074, 0.063, 0.095)),
    )
    o.set(IRON, box((0.0, -1.02, 0.38), (2.343, 0.053, 0.054)))
    for x in np.linspace(-1.11, 1.11, 14):
        o.set(IRON, box((x, -1.239, 0.379), (0.026, 0.479, 0.035)))
    return o.freeze()


@lru_cache(None)
def shop(style):
    o = Parts()
    o.set(
        BASALT,
        box((0.0, 2.286, -0.238), (3.51, 4.57, 0.501)),
        box((0.0, 0.401, 0.147), (3.51, 0.741, 0.316)),
        box((0.0, 4.131, 0.441), (3.501, 0.248, 1.24)),
    )
    o.set(
        IRON,
        box((0.0, 3.782, 0.131), (3.51, 0.626, 0.241)),
        box((0.0, 3.58, 0.48), (3.51, 0.057, 1.21)),
    )
    o.set(AMBER if style else DARK, box((0.0, 2.13, 0.033), (3.379, 2.732, 0.121)))
    for j in range(8):
        x = (j - 3.5) * 0.406
        o.set(AGE, box((x, 2.124, 0.136), (0.033, 2.711, 0.043)))
    for j in range(2):
        o.set(BRONZE, box((0.0, 3.277 - 0.398 * j, 0.156), (3.311, 0.047, 0.041)))
    o.set(AGE, box((0.0, 0.802, 0.289), (3.491, 0.07, 0.511)))
    o.set(
        EMBER if style else TURQUOISE,
        box((0.0, 3.626, 1.066), (3.51, 0.054, 0.035)),
        box((0.0, 3.731, 1.066), (3.51, 0.027, 0.028)),
    )
    o.set(PEARL, box((0.0, 4.077, 1.083), (3.511, 0.034, 0.031)))
    o.set("stone", box((-1.712, 1.978, 0.158), (0.241, 3.49, 0.584)))
    for x in (-1.771, -1.687, -1.602):
        o.set(BRONZE, box((x, 2.009, 0.466), (0.054, 3.317, 0.074)))
    if style:
        # A café behind the glass. The real seats and lights cast shadows
        # through the rails and leave a warm stripe on the wet parapet.
        for x in (-1.213, -0.31, 0.641, 1.247):
            o.set(GRIT, box((x, 1.047, 0.323), (0.292, 0.281, 0.123), 0.067))
            o.set(IRON, pipe((x, 2.584, 0.306), (x, 3.37, 0.306), 0.011, 5))
            o.set(AGE, gasket((x, 2.58, 0.306), 0.096, 0.161, 8))
            o.set(SUNSET, gasket((x, 2.468, 0.306), 0.177, 0.088, 10))
    return o.freeze()


def arcade(s, matrix, bays, stories, style, rng):
    stone = [STONE, GRIT, BASALT][style]
    local = np.arange(bays) * 3.51
    install(s, shop(style % 2), matrix @ series(xyz(local, 0.0, 0.0)), {"stone": stone})
    xx, yy = np.meshgrid(local, 6.477 + np.arange(stories) * 3.646)
    night = v(
        [
            mat("1e2b37", 0.57, 0.207, 0.0, 0.017, 309, 0.0),
            mat("73523c", 0.26, 0.231, 0.173, 0.033, 309, 1.0),
            mat("dc9754", 0.12, 0.236, 0.76, 0.0, 309, 2.0),
            mat("75a3b8", 0.37, 0.221, 0.57, 0.0, 309, 3.0),
        ]
    )
    pane = night[rng.choice(4, xx.size, p=[0.458, 0.281, 0.158, 0.103])]
    install(
        s,
        apartment(),
        matrix @ series(xyz(xx, yy, 0.0).reshape(-1, 3)),
        {"stone": stone, "pane": pane},
    )
    with s.scope(matrix):
        cx = 0.5 * local[-1]
        height = 4.65 + 3.646 * stories
        s.box((cx, 0.5 * height, -2.29), (3.501 * bays, height, 3.534), stone, 0.0)
        for y, h, z in [
            (4.493, 0.141, 0.61),
            (4.657, 0.118, 0.516),
            (height - 0.067, 0.28, 0.763),
            (height + 0.317, 0.39, 1.11),
        ]:
            s.box((cx, y, 0.13), (3.51 * bays + 0.068, h, z), stone, 0.011)
        s.box((cx, 4.525, 0.468), (3.51 * bays, 0.037, 0.067), EMBER if style else TURQUOISE, 0.011)
        # Profiled projecting sign, lit on both sides.
        x = -1.053 if style != 2 else cx
        s.box((x, 8.27, 0.851), (0.59, 5.593, 1.172), IRON, 0.043)
        hot = [TURQUOISE, EMBER, PEARL][style]
        for k in (-1.0, 1.0):
            s.box((x + k * 0.216, 8.27, 1.467), (0.034, 5.524, 0.036), hot, 0.013)
            s.box((x + k * 0.311, 8.27, 1.177), (0.032, 5.353, 0.036), hot, 0.013)
        for j in range(14):
            s.box((x, 5.91 + 0.363 * j, 1.427), (0.413, 0.028, 0.048), BRONZE, 0.0)
        for k in range(5):
            s.box((cx + 1.173 * k, height + 1.036, -0.647), (0.671, 1.167, 1.11), METAL, 0.0)


@lru_cache(None)
def clock():
    """The terminal clock, over the door, with no logo or lettering."""
    o = Parts()
    o.set(IRON, gasket((0.0, 0.0, -0.078), 1.487, 0.329, 54, X(pi * 0.5)))
    o.set(PLATE, gasket((0.0, 0.0, 0.116), 1.256, 0.107, 64, X(pi * 0.5)))
    o.set(
        BRONZE,
        hoop_xy((0.0, 0.0, 0.14), 1.303, 0.093, 0.147, 64),
        hoop_xy((0.0, 0.0, 0.194), 1.214, 0.021, 0.049),
        hoop_xy((0.0, 0.0, 0.194), 0.919, 0.017, 0.031, 56),
    )
    o.set(
        SUNSET,
        hoop_xy((0.0, 0.0, 0.204), 1.349, 0.027, 0.023),
        hoop_xy((0.0, 0.0, 0.176), 1.416, 0.013, 0.023),
    )
    for j in range(60):
        f = j * tau / 60.0
        u = v([cos(f), sin(f), 0.0])
        major = j % 5 == 0
        base = v([0.0, 0.0, 0.216])
        o.set(
            PEARL,
            stick(
                base + u * (0.939 if major else 1.081),
                base + u * 1.164,
                0.059 if major else 0.019,
                0.027,
            ),
        )
    o.set(
        BRONZE,
        stick((0.0, 0.0, 0.247), (-0.638, 0.036, 0.247), 0.13, 0.064),
        stick((0.0, 0.0, 0.269), (0.527, 0.879, 0.269), 0.094, 0.046),
    )
    o.set(
        PEARL,
        stick((0.0, 0.0, 0.289), (-0.617, 0.035, 0.289), 0.049, 0.021),
        stick((0.0, 0.0, 0.304), (0.501, 0.851, 0.304), 0.037, 0.014),
    )
    o.set(EMBER, gasket((0.0, 0.0, 0.319), 0.087, 0.081, 15, X(pi * 0.5)))
    return o.freeze()


def terminal(s):
    with s.scope(T(18.105, 0.0, -6.31) @ Y(-pi * 0.25)):
        s.box((0.0, 10.427, -0.771), (5.18, 20.714, 1.51), BASALT, 0.014)
        s.box((0.0, 12.371, -0.681), (3.266, 24.346, 1.793), IRON, 0.034)
        for sign in (-1.0, 1.0):
            for u in range(6):
                top = 24.4 - u * 0.987
                x = sign * (1.231 + u * 0.224)
                s.box((x, 0.5 * top, 0.317), (0.137, top, 0.513 - u * 0.033), BRONZE, 0.026)
                s.box((x, 0.5 * top, 0.588 - u * 0.017), (0.033, top - 0.437, 0.034), SUNSET, 0.0)
            s.box((sign * 0.649, 2.0, 0.299), (1.27, 3.926, 0.113), AMBER, 0.018)
            s.box((sign * 0.159, 1.37, 0.437), (0.067, 0.646, 0.057), BRONZE, 0.011)
            for u in (0.13, 0.347, 0.563, 0.761):
                s.box((u * sign, 14.4, 0.359), (0.061, 18.83, 0.113), BRONZE, 0.0)
        s.box((0.0, 4.08, 0.797), (4.56, 0.417, 2.24), IRON, 0.027)
        for y in (3.973, 4.123, 4.246):
            s.box((0.0, y, 1.931), (4.426, 0.043, 0.043), TURQUOISE, 0.0)
        install(s, clock(), T(0.0, 6.739, 0.834))
        # Long red sweep in real time.
        s.add(
            cube(0.03, 1),
            lambda c: (
                T(0.0, 6.739, 1.151)
                @ Z(-tau * (c.t - 90.31) / 60.0)
                @ T(y=0.339)
                @ S(0.023, 1.41, 0.011)
            ),
            EMBER,
        )


def masonry(s, rng):
    # The arterial street recedes away from the original side view.
    arcade(s, T(-2.187, 0.0, -6.937) @ Y(pi * 0.5), 4, 4, 0, rng)
    arcade(s, T(17.42, 0.0, -17.635) @ Y(-pi * 0.5), 3, 5, 1, rng)
    arcade(s, T(21.241, 0.0, -5.651), 6, 4, 1, rng)
    arcade(s, T(37.897, 0.0, 6.237) @ Y(pi), 6, 4, 0, rng)
    for sign in (-1.0, 1.0):
        x = 7.601 + sign * 10.087
        arcade(
            s,
            T(x, 0.0, -48.46 if sign > 0 else -30.84) @ Y(-sign * pi * 0.5),
            6,
            5,
            2 if sign > 0 else 1,
            rng,
        )
    terminal(s)
    # Distant blocks have real setbacks. Their window bands and furniture
    # are shaded on the actual walls. The corner of the tower is kept clean.
    pos, scales, finishes = [], [], []

    def block(x, z, w, d, h, level=0.0):
        pos.append((x, level + 0.5 * h, z))
        scales.append((w, h, d))
        finishes.append(
            mat(
                rng.choice(["32404e", "5a575b", "5f5951", "435668", "424951"]),
                0.421,
                0.283,
                0.0,
                0.018,
                310,
                rng.uniform(0.14, 0.56),
                rng.uniform(0.0, 100.0),
            )
        )

    for side in (-1.0, 1.0):
        for i in range(7):
            x = 7.6 + side * (21.1 + 15.03 * i)
            for j in range(9):
                z = -36.47 - j * 17.84
                if i == 0 and j < 1:
                    continue
                h = rng.integers(6, 19) * 3.62
                if not i and j < 4:
                    h *= 0.61
                block(x, z, 14.62, 16.73, h)
                if rng.random() > 0.27:
                    block(x, z, 11.93, 12.61, 0.24 * h, h)
                    s.box((x + 2.36, 1.24 * h + 1.66, z), (4.18, 3.32, 6.37), METAL, 0.0)
                    s.cyl((x, 1.24 * h + 4.51, z), 0.147, 9.02, IRON, n=8, b=0.0)
                    s.cyl((x, 1.24 * h + 9.04, z), 0.184, 0.293, RED, n=8, b=0.0)
                for k in (-1.0, 1.0):
                    s.box((x + k * 7.348, 0.5 * h, z), (0.31, h, 16.95), BASALT, 0.0)
        for j in range(1):
            w = 17.12
            x = 48.21 + j * (w + 0.34)
            z = side * 16.481
            h = rng.integers(3, 7) * 3.62
            block(x, z, w, 18.43, h)
            for height, material in [(3.49, SUNSET), (3.781, METAL), (h, GRIT)]:
                s.box((x, height, side * 7.161), (w + 0.06, 0.146, 0.476), material, 0.0)
        block(31.48, side * 16.13, 16.74, 12.67, 25.97)
    s.add(cube(0.0), series(pos, scales), v(finishes))
    # A distant spire closing the vanishing point behind the tram.
    for j, (level, r, h) in enumerate(
        [(0.0, 8.0, 41.0), (41.0, 6.0, 11.0), (52.0, 4.0, 8.0), (60.0, 2.0, 11.0)]
    ):
        s.cyl((6.206, level + h * 0.5, -127.0), r, h, LIGHTS, n=8, b=0.0)
        for j in range(12):
            a = tau * j / 12.0
            s.box(
                (6.206 + r * cos(a), level + h * 0.5, -127.0 + r * sin(a)),
                (0.104, h, 0.104),
                TURQUOISE if j % 3 == 0 else METAL,
                0.0,
            )
    foothills(s)


@lru_cache(None)
def streetlamp(style):
    p = Parts()
    p.set(
        IRON,
        lathe(
            [
                (0.0, 0.077),
                (0.189, 0.077),
                (0.184, 0.31),
                (0.126, 0.37),
                (0.12, 0.873),
                (0.083, 1.01),
                (0.078, 4.397),
                (0.066, 5.102),
                (0.033, 5.213),
                (0.0, 5.222),
            ],
            n=12,
        ),
    )
    for h in (0.336, 0.439, 0.815, 1.031, 3.74, 4.62, 4.915):
        p.set(AGE, gasket((0.0, h, 0.0), 0.136 if h < 0.84 else 0.097, 0.061, 10))
    p.set(
        IRON,
        pipe((0.0, 4.94, 0.0), (1.744, 4.94, 0.0), 0.051),
        pipe((0.0, 4.244, 0.0), (0.986, 4.94, 0.0), 0.026),
    )
    p.set(METAL, box((1.681, 4.898, 0.0), (0.699, 0.126, 0.354), 0.091))
    p.set(PEARL if style else FROST, box((1.68, 4.816, 0.0), (0.593, 0.053, 0.288), 0.058))
    if style:
        p.set(EMBER, box((-0.046, 2.612, 0.068), (0.021, 1.968, 0.014)))
    else:
        p.set(TURQUOISE, box((-0.046, 2.612, 0.068), (0.021, 1.968, 0.014)))
    return p.freeze()


@lru_cache(None)
def signal(pedestrian):
    o = Parts()
    count = 2 if pedestrian else 3
    h = 0.327 * count
    o.set(
        IRON,
        box((0.0, 0.0, 0.0), (0.342, h, 0.263), 0.073),
        box((0.0, 0.0, -0.076), (0.457, h + 0.16, 0.054), 0.074),
    )
    o.set(METAL, box((0.0, 0.0, -0.217), (0.076, h + 0.055, 0.097)))
    for i in range(count):
        y = (0.5 * (count - 1) - i) * 0.327
        at = T(0.0, y, 0.143) @ X(pi * 0.5)
        o.set(GRILLE, wheel(0.93, 24).place(at @ S(0.142, 0.039, 0.142)))
        o.set(IRON, hoop_xy((0.0, y, 0.209), 0.148, 0.023, 0.16, 11, 0.0, pi))
        active = (i == 1) if pedestrian else i == 0
        o.set(
            DARK if pedestrian or not active else RED,
            ball(20, 10).place(at @ S(0.131, 0.034, 0.131)),
        )
        if pedestrian and active:
            o.set(
                GREEN,
                gasket((0.026, y + 0.077, 0.196), 0.022, 0.017, 9, X(pi * 0.5)),
                stick((0.019, y + 0.046, 0.194), (-0.018, y - 0.014, 0.194), 0.036),
                stick((-0.018, y - 0.014, 0.194), (-0.063, y - 0.087, 0.194), 0.021),
                stick((-0.018, y - 0.014, 0.194), (0.047, y - 0.085, 0.194), 0.021),
                stick((-0.012, y + 0.021, 0.194), (-0.073, y - 0.014, 0.194), 0.016),
                stick((0.012, y + 0.04, 0.194), (0.071, y + 0.018, 0.194), 0.016),
            )
        elif active:
            for j in range(7):
                o.set(RUBBER, box((0.0, y + (j - 3) * 0.033, 0.181), (0.182, 0.002, 0.003)))
    return o.freeze()


def lines(s):
    # The signal is to the left of the walker, away from the dolly path.
    for sign in (-1.0, 1.0):
        x = 7.61 + sign * 7.84
        for z in (-2.44, -18.85, -29.0, -42.57, -61.11):
            install(s, streetlamp(z != -18.85), T(x, 0.0, z) @ Y(pi if sign == 1.0 else 0.0))
        for j in range(3):
            install(
                s,
                streetlamp((j + int(sign)) % 2),
                T(20.64 + j * 12.921, 0.0, sign * 3.85) @ Y(pi * 0.5 * sign),
            )
        for z in (-19.4, -28.123, -51.6):
            s.cyl((x + 0.716 * sign, 3.221, z), 0.082, 6.442, METAL, n=10, b=0.0)
        s.cyl((x, 1.425, -2.937), 0.06, 2.844, METAL, n=12, b=0.0)
        install(s, signal(True), T(x, 2.34, -2.937) @ Y(-pi * 0.356 * sign))
        install(s, signal(False), T(x - 0.251 * sign, 3.4, -2.41))
        for j in range(7):
            p = (x + sign * (0.694 + 1.84 * j), 0.0, -3.758)
            s.cyl((p[0], 0.52, p[2]), 0.072, 0.81, IRON, n=10, b=0.019)
            s.cyl((p[0], 0.83, p[2]), 0.077, 0.057, BRONZE, n=10, b=0.0)
            s.cyl((p[0], 0.728, p[2]), 0.077, 0.021, PEARL, n=10, b=0.0)
    # A cantilever carries traffic lights above both waiting lanes.
    x = -0.74
    z = -7.463
    s.cyl((x, 3.077, z), 0.116, 6.15, IRON, n=14, b=0.013)
    s.link((x, 5.37, z), (6.717, 5.37, z), 0.078, METAL)
    s.link((x, 6.046, z), (6.636, 5.37, z), 0.031, IRON)
    for x in (1.69, 5.75):
        install(s, signal(False), T(x, 4.721, z))
        s.link((x, 5.37, z), (x, 5.213, z), 0.053, IRON)
    # The city has a recognisable woven ceiling of trolley and feeder lines.
    u = np.linspace(0.0, 1.0, 13)
    for z in (-8.349, -19.4, -28.123, -51.6):
        for k in range(3):
            s.pipe(
                xyz(
                    -2.731 + u * 20.64,
                    6.129 + 0.614 * k - (0.36 + 0.19 * k) * np.sin(pi * u),
                    z + 0.42 * k + 0.041 * np.sin(pi * u),
                ),
                0.012 if k else 0.018,
                IRON,
                5,
            )
    for x in (2.31, 2.72, 10.77):
        for z in (-28.123, -51.6):
            s.pipe(xyz(x, 5.979 - 0.312 * np.sin(pi * u), z + u * 21.73), 0.019, IRON, 5)


def crossing(s):
    rng = np.random.default_rng(2160)
    ground(s)
    masonry(s, rng)
    lines(s)
    traffic(s)
    rush(s)
    # A thin crown of water. Independent trajectories for the leading and
    # trailing edges of the shoe, fired at a contact instead of per frame.
    count = 253
    drops = rng.random((count, 4))
    with s.scope(lambda c: T(c.aux[5, 0])):
        s.add(
            ball(5, 3),
            np.tile(I, (count, 1, 1)),
            mat("bed4dd", 0.717, 0.145, 0.084, 0.0, 312),
            extra=drops,
        )
        # Two closed sheets, the one at the toe launched slightly later.
        theta = np.linspace(0.0, tau, 128)[None, :]
        height = np.linspace(0.0, 1.0, 5)[:, None]
        r = 1.0 + 0.117 * height * height
        collar = surface(np.cos(theta) * r, height, np.sin(theta) * r)
        s.add(
            collar,
            np.tile(I, (2, 1, 1)),
            mat("5998b4", 0.647, 0.126, 0.0, 0.0, 313),
            extra=v([(0.0, 0.0, 0.0, 0.0), (1.0, 0.0, 0.0, 0.0)]),
        )
