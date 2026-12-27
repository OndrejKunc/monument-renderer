"""Launch control tower, elevators and rigid distribution lines."""

from umbilical import *
from functools import partial
from embers import spray


def truss(s, start, end, up, ribs, x, web, colour, brace, of=1):
    a = v(start)
    b = v(end)
    h = v(up)
    for k in (0.0, 1.0):
        s.beam(a + h * k, b + h * k, x, x, colour)
    pts = np.linspace(a, b, ribs + 1)
    s.add(cube(0.0), bar(pts, pts + h, x * 0.777, x * 0.777), colour)
    a = np.arange(ribs)
    bottom = pts[:-1] + h * ((a % 2)[:, None])
    top = pts[1:] + h * (1 - (a % 2)[:, None])
    s.add(cube(0.0), bar(bottom, top, web, web), brace)
    if of:
        s.add(
            cube(0.0),
            bar(
                bottom + h * (1.0 - 2.0 * (a % 2)[:, None]),
                top + h * (-1.0 + 2.0 * (a % 2)[:, None]),
                web * 0.73,
                web * 0.73,
            ),
            brace,
        )


def perimeter(s, origin, ex, ez, colour=handrail):
    x, y, z = origin
    edge(s, (x - ex, y, z - ez), (x - ex, y, z + ez), colour)
    edge(s, (x + ex, y, z - ez), (x + ex, y, z + ez), colour)
    edge(s, (x - ex, y, z - ez), (x + ex, y, z - ez), colour)
    edge(s, (x - ex, y, z + ez), (x + ex, y, z + ez), colour)


def landing(s, origin, ex, ez, bottom=slate, rails=handrail, steelwork=True):
    x, y, z = origin
    s.box((x, y - 0.087, z), (2.0 * ex, 0.147, 2.0 * ez), tread, b=0.011)
    s.box((x, y - 0.267, z), (2.0 * ex - 0.091, 0.26, 2.0 * ez - 0.044), bottom, b=0.011)
    for side in (-1, 1):
        for dy in (-0.439, -0.171):
            s.box((x, y + dy, z + side * ez), (2.0 * ex, 0.054, 0.21), bottom, b=0.019)
        if steelwork:
            ms = series(
                [
                    (j, y - 0.241, z + side * ez)
                    for j in np.linspace(x - ex + 0.281, x + ex - 0.281, ceil(ex * 1.387))
                ]
            )
            s.add(cube(0.019, 1), ms @ S(0.11, 0.441, 0.197), graphite)
            s.add(
                cube(0.041, 1),
                ms[::2] @ T(0.0, -0.298, side * 0.043) @ S(0.271, 0.109, 0.123),
                worklamp,
            )
    if rails is not None:
        perimeter(s, origin, ex - 0.091, ez - 0.091, rails)


def antenna(s, start, height=22.0, w=1.96, levels=7):
    x, y, z = start
    points = v([(x + i * w * 0.5, y, z + j * w * 0.5) for i in [-1, 1] for j in [-1, 1]])
    tier = height / levels
    home = s.parent
    for i in range(levels):
        pt = points + v([0.0, i * tier, 0.0])
        main = oxide if i % 2 else cream
        s.add(cube(0.011, 1), bar(pt, pt + v([0.0, tier + 0.03, 0.0]), w * 0.083, w * 0.083), main)
        for side in (0, 1, 2, 3):
            a = pt[side]
            b = pt[(side ^ 1) if side in (0, 3) else (side ^ 2)]
            s.beam(a, b, w * 0.073, w * 0.073, main)
            s.beam(a, b + v([0.0, tier, 0.0]), w * 0.054, w * 0.054, main)
            if w > 1.3:
                s.beam(a + v([0.0, tier, 0.0]), b, w * 0.049, w * 0.049, fogblue)
    s.under(s.group(T(x, y + height, z)))
    landing(s, (0.0, 0.0, 0.0), w * 0.817, w * 0.817, oxide, primer if w > 1.3 else None, False)
    s.cyl((0.0, 1.121, 0.0), w * 0.133, 2.283, cream, n=12)
    s.cyl((0.0, 2.276, 0.0), w * 0.183, 0.281, oxide, n=12)
    s.cyl((0.0, 2.517, 0.0), w * 0.113, 0.393, beacon, n=12)
    s.cyl((0.0, 3.717, 0.0), 0.044, 2.98, zinc, n=9)
    s.cyl((0.0, 5.121, 0.0), 0.036, 0.268, beacon, n=9)
    s.under(home)


def stairwell(s):
    # A caged elevator and its staircase are separately supported from the risers.
    x = -7.611
    z = -14.941
    s.box((x, 41.943, z), (3.477, 79.393, 3.871), slate, b=0.012)
    for side in (-1.0, 1.0):
        s.box((x + 1.743 * side, 42.071, z + 0.13), (0.197, 78.68, 3.166), fogblue, b=0.013)
        s.box((x + 1.714 * side, 42.227, z + 0.086), (0.273, 77.97, 0.31), handrail, b=0.013)
        s.box((x + 1.217 * side, 42.289, z + 1.94), (0.161, 79.029, 0.13), primer, b=0.013)
    for i, y in enumerate(np.arange(4.137, 79.0, 3.913)):
        s.box((x, y + 1.736, z + 1.961), (2.064, 3.133, 0.096), graphite, b=0.01)
        s.box(
            (x, y + 3.26, z + 2.041), (1.777, 0.117, 0.127), worklamp if i % 3 else sodium, b=0.022
        )
        s.box((x, y + 2.0, z + 2.048), (0.057, 2.59, 0.099), chrome, b=0.009)
        s.box((x, y, z + 1.937), (3.773, 0.291, 0.214), oxide, b=0.009)
        landing(s, (-3.336, y, -15.73), 1.83, 1.094, slate, None, False)
        if y > 76.0:
            break
        # The switchback rests on every landing.
        side = 1.0 - 2.0 * (i % 2)
        stairs_pos = (-3.32 + side * 0.817, y, -15.379 if side > 0 else -11.793)
        steps(s, stairs_pos, 3.913, -pi * 0.5 * side, 3.586, 1.269, frame=graphite)
        s.box((-3.336, y, -11.713), (3.531, 0.199, 1.397), slate, b=0.012)
        for k in (-1.0, 1.0):
            s.beam(
                (-3.336 + 1.76 * k, y, -11.8),
                (-3.336 + 1.76 * k, y + 3.913, -11.8),
                0.129,
                0.134,
                fogblue,
            )
            s.beam(
                (-3.336 + 1.76 * k, y, -15.728),
                (-3.336 + 1.76 * k, y + 3.913, -15.728),
                0.129,
                0.134,
                fogblue,
            )
    for i in range(13):
        y = 5.341 + i * 5.61
        m = T(-9.471, y, -16.29)
        s.add(cube(0.022), m @ S(0.266, 4.611, 1.297), cream if i % 3 else oxide)
        s.add(cube(0.021), m @ T(-0.139, 0.0, 0.0) @ S(0.091, 3.927, 0.926), fogblue)
        grills = v([m @ T(-0.181, j, 0.0) for j in np.arange(-1.811, 1.811, 0.136)])
        s.add(cube(0.0), grills @ S(0.143, 0.069, 0.947), graphite if i % 3 else oxide)


def feed(s):
    # Vessels are filled through a comb of service risers, all clamped at
    # floor level. Twin bends take each line out of its duct to the hinge.
    levels = np.arange(4.167, 76.0, 3.913)
    for j in range(8):
        x = -9.366 + j * 0.891
        z = -9.623 + 0.117 * (j % 2)
        height = [76.0, 63.47, 56.31, 55.741, 75.61, 35.0, 73.4, 71.19][j]
        skin = [cream, inox, cream, graphite, ivory, rust, chrome, fogblue][j]
        rho = [0.184, 0.21, 0.317, 0.119, 0.217, 0.279, 0.119, 0.203][j]
        s.link((x, 0.39, z), (x, height, z), rho, skin, n=16)
        m = series([(x, h, z) for h in levels if h < height])
        s.add(drum(16, 0.0), m @ S(rho + 0.047, 0.147, rho + 0.047), clamp)
        s.add(
            drum(14, 0.0),
            m @ T(y=0.154) @ S(rho + 0.037, 0.063, rho + 0.037),
            [primer, handrail, river][j % 3],
        )
        s.add(cube(0.022, 1), m @ T(0.0, -0.014, -0.469) @ S(rho * 1.999, 0.21, 0.641), slate)
        plumbing(
            s,
            [
                (x, height - 0.01, z),
                (x, height + 0.51, z),
                (x, height + 0.931, z - 0.211),
                (x, height + 1.044, z - 1.773),
                (x, height + 0.837, z - 2.297),
            ],
            rho,
            skin,
            18,
            10,
        )
    for x in (-HINGE, HINGE):
        side = np.sign(x)
        for y in (34.977, 57.428):
            s.link((x, y + 1.224, BACK), (x, y + 2.317, BACK), 0.191, chrome, n=16)
            plumbing(
                s,
                [
                    (x, y + 2.186, BACK),
                    (x, y + 2.426, BACK),
                    (x, y + 2.73, BACK - 0.29),
                    (x, y + 2.736, BACK - 1.947),
                    (x - side * 0.29, y + 2.731, BACK - 2.371),
                    (x - side * 2.881, y + 2.731, BACK - 2.387),
                    (x - side * 4.429, y + 2.731, BACK - 2.387),
                ],
                0.19,
                ceramic,
                21,
                12,
            )
            if x > 0:
                s.link(
                    (x - 4.141, y + 2.731, BACK - 2.387),
                    (-1.27, y + 2.731, BACK - 2.387),
                    0.19,
                    ceramic,
                )
                m = series([(j, y + 2.731, BACK - 2.387) for j in np.arange(-0.5, x - 0.5, 0.717)])
                s.add(drum(13, 0.0), m @ Z(pi / 2) @ S(0.229, 0.119, 0.229), clamp)
    # Secondary utility conduits running along the exterior.
    m = v([T(1.267, 0.0, -16.937 + j * 0.721) for j in range(8)])
    s.add(drum(15), m @ T(y=38.741) @ S(0.237, 75.19, 0.237), cream)
    s.add(
        drum(13, 0.0),
        (m[:, None] @ series([(0.0, y, 0.0) for y in levels])[None]).reshape(-1, 4, 4)
        @ S(0.271, 0.183, 0.271),
        graphite,
    )


def tower(s):
    # Storm mast. Main arrestors are separate from the umbilical outriggers.
    s.box((-4.0, 2.0, -13.0), (13.974, 4.0, 11.87), hardstand, b=0.021)
    for y in (0.491, 3.766):
        s.box((-4.0, y, -13.941), (14.217, 0.439, 12.884), pads, b=0.013)
    base = v(
        [
            (-9.841, 4.0, -17.371),
            (0.941, 4.0, -17.371),
            (0.941, 4.0, -10.341),
            (-9.841, 4.0, -10.341),
        ]
    )
    for i in range(10):
        y = 7.826 * i
        points = base + v([0.0, y, 0.0])
        coat = oxide if i in (0, 4, 7, 9) else fogblue
        for offset in ((0.0, 0.0, 0.0), (0.0, 0.0, 0.253), (0.0, 0.0, -0.253)):
            s.add(
                cube(0.023, 1),
                bar(
                    points + v(offset),
                    points + v((0.0, 7.831, 0.0)) + v(offset),
                    0.179 if not offset[2] else 0.527,
                    0.517 if not offset[2] else 0.091,
                ),
                slate,
            )
        s.add(cube(0.021, 1), series(points) @ S(0.867, 0.497, 0.847), coat)
        for j in range(4):
            a, b = points[j], points[(j + 1) % 4]
            s.beam(a, b, 0.483, 0.477, coat)
            s.beam(a + v([0.0, 3.913, 0.0]), b + v([0.0, 3.913, 0.0]), 0.187, 0.154, slate)
            s.beam(a, b + v([0.0, 7.823, 0.0]), 0.257, 0.31, coat)
            s.beam(b, a + v([0.0, 7.823, 0.0]), 0.257, 0.19, coat)
            s.box((a + b) * 0.5 + v([0.0, 3.913, 0.0]), (0.614, 0.483, 0.614), graphite, b=0.039)
        landing(s, (-4.441, 4.071 + y, -13.817), 5.757, 4.264, slate, handrail if i % 2 else primer)
    stairwell(s)
    feed(s)
    for y in (34.977, 57.428):
        for j in (-1, 1):
            z = -11.367 + 1.79 * j
            # Cantilever and diagonal ties extending to the right turntable.
            truss(
                s,
                (-1.0, y + 0.973, z),
                (HINGE + 0.61, y + 0.973, z),
                (0.0, 1.279, 0.0),
                8,
                0.236,
                0.153,
                oxide,
                primer,
            )
            truss(
                s,
                (-1.0, y - 2.29, z),
                (HINGE + 0.61, y - 2.29, z),
                (0.0, 1.223, 0.0),
                7,
                0.227,
                0.157,
                slate,
                oxide,
            )
            s.beam(
                (0.967, y + 7.61, -12.743 + 2.731 * j), (7.81, y + 2.177, z), 0.217, 0.237, graphite
            )
            s.beam(
                (0.877, y - 6.913, -12.713 + 2.761 * j), (7.81, y - 2.279, z), 0.23, 0.271, slate
            )
            s.box((HINGE, y + 0.0, z), (0.571, 4.61, 0.483), graphite, b=0.011)
            if j < 0:
                s.box((3.761, y + 0.0, z), (0.247, 4.63, 0.37), oxide, b=0.011)
        landing(s, (3.561, y - 2.292, -11.41), 5.327, 2.113, slate, handrail)
        for j in (-1, 1):
            s.box((HINGE * j, y, -10.761), (1.761, 5.381, 1.77), slate, b=0.024)
            s.box((HINGE * j, y, -9.991), (1.593, 4.83, 0.483), primer, b=0.024)
    landing(s, (-4.376, 82.291, -13.827), 6.293, 4.681, slate, cream)
    s.box((-5.731, 79.317, -14.024), (7.931, 4.566, 6.273), stageblue, b=0.013)
    s.box((-5.731, 79.317, -10.861), (7.527, 3.817, 0.174), marine, b=0.019)
    for k in range(12):
        s.add(
            star(),
            T(-5.731 + sin(k * pi / 6) * 1.291, 79.317 + cos(k * pi / 6) * 1.291, -10.744)
            @ S(0.229, 0.229, 0.147),
            daygold,
        )
    roof = v(
        [
            [-9.947, 82.761, -9.423],
            [-9.947, 82.761, -18.239],
            [1.477, 82.761, -9.423],
            [1.477, 82.761, -18.239],
        ]
    )
    s.add(drum(16), series(roof) @ S(0.198, 0.94, 0.198), graphite)
    s.add(drum(16), series(roof + v([0.0, 0.617, 0.0])) @ S(0.191, 0.35, 0.191), beacon)
    antenna(s, (-3.961, 82.317, -15.847), 9.39, 1.137, 4)
    for j in (-1.0, 1.0):
        s.cyl((-4.39 + j * 2.49, 83.061, -12.341), 0.561, 1.587, ivory, n=24)
        s.add(ball(24, 12), T(-4.39 + j * 2.49, 83.811, -12.341) @ S(0.563), ceramic)
        for h in (18.711, 40.643, 62.773, 71.637):
            x = -4.441 + j * 5.81
            s.beam((x, h - 1.931, -10.423), (x, h, -8.314), 0.177, 0.194, slate)
            s.box((x, h, -8.441), (1.101, 0.376, 0.913), slate, b=0.037)
            m = series(
                [(x + a, h + b, -8.031) for a in (-0.319, 0.0, 0.319) for b in (-0.117, 0.117)]
            )
            s.add(cube(0.058, 1), m @ S(0.23, 0.137, 0.11), worklamp)
    # Service deck behind the interstage, with a circular cutback.
    landing(s, (-0.71, 44.553, -8.06), 7.013, 1.633, oxide, handrail)
    for x in (-6.89, -4.334, -0.541, 1.793, 5.274):
        s.beam((x, 40.341, -10.177), (x, 44.369, -6.719), 0.293, 0.261, fogblue)
    for y in (23.631, 45.081, 66.977):
        s.box((-10.196, y, -13.831), (0.477, 4.51, 5.47), oxide, b=0.014)
        s.box((-10.441, y, -13.831), (0.083, 4.153, 5.041), stageblue, b=0.021)
        incise(
            s,
            "E 02",
            (-10.51, y, -13.831),
            3.657,
            0.043,
            chalk,
            rot=Y(-pi / 2),
            name="BarlowCondensed-Bold",
        )
    disconnects(s)
