"""A fictional administrative complex. Glass solar drum over a 136-bay hemicycle."""

from bureaux import *
from city import streetlight, ground, blocks
from canopy import copses
from functools import partial

blackout = mat("131c21", 0.527, 0.347, 0.0, 0.227, 290)
safety = lit("fe2816", 5.13)
aqua = lit("78d9ec", 3.71)
slate = mat("292e35", 0.369, 0.427, 0.0, 0.387, 296)
bronzeGlass = mat("121f2b", 0.385, 0.27, 0.12, 0.19, 294)


def rings(s, r, y, w, h, coat, n=204):
    s.add(wheel(1.0 - w / r, n), T(y=y) @ S(r, h, r), coat)


def bayline(n=bays, half=0.0):
    return v([Y((i + half) * tau / n) for i in range(n)])


def foundation(s):
    m = bayline()
    # Wet limestone steps, circular pilotis and a lobby visible through the gaps between piers.
    for y, h, dep, r0, coat in [
        (2.586, 5.464, 2.117, 60.93, bronzeGlass),
        (5.476, 0.361, 3.911, 62.773, fin),
        (5.099, 0.241, 3.066, 62.416, column),
        (4.907, 0.127, 2.716, 62.1, chrome),
        (61.581, 0.49, 1.88, 62.91, fin),
        (62.04, 0.361, 1.37, 63.079, porcelain),
    ]:
        s.add(cube(0), m @ T(y=y, z=r0) @ S(2.0 * r0 * tan(pi / bays) + 0.148, h, dep), coat)
    for x in (-0.43, 0.43):
        s.add(cube(0), m @ T(x=x, y=2.511, z=62.37) @ S(0.059, 5.13, 0.079), bracket)
    s.add(cube(0.113, 1), m @ T(y=2.457, z=62.912) @ S(0.439, 5.212, 1.16), porcelain)
    for z in (62.419, 63.435):
        s.add(cube(0), m @ T(y=2.381, z=z) @ S(0.112, 4.76, 0.167), bronzed)
    s.add(cube(0), m @ T(y=4.687, z=63.719) @ S(2.537, 0.084, 0.144), nightlight)
    for i in range(7):
        y = -1.24 + 0.187 * i
        r = 78.0 - 1.189 * i
        s.cyl((0.0, y, 0.0), r, 0.237, tile, n=216, b=0.0)
        rings(s, r + 0.023, y + 0.096, 0.217, 0.078, fin)
    # Radial load-bearing rails and pairs of struts carry the dark rim over the blind motors.
    rails = m[2::8] @ Y(0.5 * tau / bays)
    for j in (-1, 1):
        s.add(cube(0), rails @ T(j * 0.25, 33.14, 63.774) @ S(0.138, 56.63, 0.982), fin)
        s.add(cube(0), rails @ T(j * 0.25, 33.14, 64.271) @ S(0.179, 56.63, 0.077), chrome)
        s.add(cube(0), rails @ T(j * 0.164, 33.14, 64.146) @ S(0.045, 55.48, 0.082), cool)
    for i in range(7):
        y = increment * 2 * i + 6.872
        for sign in (-1, 1):
            s.add(
                cube(0),
                rails @ T(y=y + 1.79, z=64.07) @ Z(sign * 0.139) @ S(0.067, 3.766, 0.164),
                chrome,
            )
        s.add(cube(0), rails @ T(y=y, z=63.94) @ S(0.814, 0.619, 1.143), gutter)
    for k in (-1, 1):
        base = span(k * 6, 0.0, 64.41)
        s.add(cube(0.034, 1), base @ T(y=2.211) @ S(12.311, 4.657, 2.372), blackout)
        s.add(cube(0.031, 1), base @ T(y=4.171) @ S(14.638, 0.541, 7.228), column)
        s.add(cube(0), base @ T(y=3.948, z=3.22) @ S(14.723, 0.181, 0.113), nightlight)
        for i in range(8):
            x = (i - 3.5) * 1.414
            s.add(cube(0), base @ T(x, 1.891, 1.201) @ S(1.411, 3.913, 0.118), gloss)
            s.add(cube(0), base @ T(x + 0.69, 1.891, 1.23) @ S(0.042, 3.913, 0.194), chrome)


def shell(s):
    # The outer ring of the roof is matched in projection to a brass bearing scale.
    m = bayline()
    s.cyl((0.0, 61.563, 0.0), 62.751, 0.87, slate, n=204, b=0.0)
    for r, w, y, d, f in [
        (63.52, 0.41, 62.17, 1.131, rib),
        (63.439, 0.169, 62.855, 0.086, aqua),
        (62.724, 0.121, 62.214, 0.157, chrome),
        (60.72, 0.17, 62.211, 0.113, fin),
        (54.593, 0.188, 62.136, 0.211, chrome),
        (50.261, 0.344, 62.114, 0.166, column),
        (43.62, 0.76, 63.26, 2.714, gutter),
        (42.967, 0.813, 64.597, 0.179, fin),
        (42.661, 0.181, 64.759, 0.263, nightlight),
        (40.0, 0.612, 64.428, 0.597, column),
    ]:
        rings(s, r, y, w, d, f, 272)
    for k in (-1, 1):
        arm = T(x=k * 0.99, y=62.54, z=63.46)
        s.add(cube(0.071, 1), m @ arm @ S(0.173, 0.732, 0.27), fin)
    s.add(cube(0.047, 1), m @ T(y=62.787, z=63.784) @ S(0.049, 0.223, 0.519), chrome)
    s.add(cube(0.092, 1), m[::8] @ T(y=62.873, z=63.817) @ S(0.437, 0.267, 0.681), safety)
    s.add(cube(0.034, 1), m @ T(y=62.23, z=51.93) @ S(0.073, 0.193, 16.597), fin)
    # Raised acoustic plant enclosures at alternate positions.
    for i in range(2):
        angle = m[i::4]
        s.add(cube(0.047, 1), angle @ T(y=62.83, z=54.321) @ S(1.96, 1.724, 6.886), fin)
        s.add(cube(0), angle @ T(y=63.572, z=54.321) @ S(1.817, 0.314, 6.452), gutter)
        for j in range(12):
            s.add(
                cube(0),
                angle @ T(y=63.777, z=51.264 + 0.557 * j) @ X(0.348) @ S(1.843, 0.114, 0.241),
                chrome,
            )
        for j in (-1, 1):
            s.add(
                wheel(0.893, 14),
                angle @ T(y=63.732, z=54.31 + j * 1.472) @ S(0.619, 0.43, 0.619),
                column,
            )
        s.add(cube(0), m[i + 2 :: 4] @ T(y=62.213, z=53.484) @ S(0.857, 0.168, 4.522), bronzeGlass)

    # Catenary glazing over the chamber.
    def height(r):
        return 74.27 - 10.12 * (r / 42.91) ** 1.883

    radius = np.linspace(42.863, 0.0, 31)
    dome = lathe([(float(r), float(height(r))) for r in radius], 204, smoothness=True)
    s.add(dome, I, gloss)
    profile = np.linspace(0.0, 42.785, 19)
    path = v([[0.0, height(r) + 0.141, r] for r in profile])
    m = bayline(96)
    s.add(ribbon(path, 0.089, 6), m, fin)
    s.add(ribbon(path[1:], 0.143, 7), m[::8], bronzed)
    s.add(ribbon(path[3:] + v((0.0, 0.102, 0.0)), 0.073, 6), m[::8], lit("76aecc", 1.64))
    for j in range(1, 13):
        r = j * 3.23
        rings(s, r, height(r) + 0.095, 0.071, 0.165, fin, 198)
    rings(s, 21.04, height(21.0) + 0.114, 0.311, 0.257, column)
    rings(s, 20.981, height(21.0) + 0.257, 0.151, 0.093, cool)
    s.cyl((0.0, 74.363, 0.0), 4.73, 0.61, fin, n=94)
    s.cyl((0.0, 74.719, 0.0), 4.126, 0.31, blackout, n=82)
    s.hoop((0.0, 74.856, 0.0), 3.81, 0.249, cool, n=72)
    s.add(cube(0), bayline(28) @ T(y=74.914, z=2.09) @ S(0.179, 0.112, 3.731), fin)


def belts(s):
    # Separate service lanes, tram rails and a ring of lighting.
    for r0, f in (
        (89.0, chrome),
        (89.819, chrome),
        (96.553, nightlight),
        (110.141, fin),
        (121.0, slate),
        (130.0, alloy),
    ):
        rings(s, r0, -1.23, 0.174, 0.167, f)
    m = bayline(120)
    rings(s, 110.0, -1.232, 12.137, 0.071, blackout)
    s.add(cube(0), m @ T(y=-1.181, z=104.0) @ S(2.69, 0.035, 0.107), porcelain)
    rings(s, 109.0, -1.184, 0.157, 0.022, porcelain)
    # A queue of moving cars, with wheels on the wet road instead of floating light dots.
    rng = np.random.default_rng(411)
    for j in (-1, 1):
        gid = s.group(lambda c, j=j: Y(j * 0.1037 * (c.t - 101.281)))
        s.under(gid)
        m = v(
            [
                Y((i + rng.uniform(-0.31, 0.31)) * tau / 53)
                @ T(y=-1.183, z=104.0 + j * 2.821)
                @ Y(j * pi / 2)
                for i in range(53)
            ]
        )
        colors = v(
            [
                mat(x, 0.634, 0.24, 0.0, 0.175, 290)
                for x in ("3e464d", "716e65", "a7b3b4", "212a39", "592a2c")
            ]
        )
        s.add(
            cube(0.164, 1),
            m @ T(y=0.68) @ S(1.76, 0.671, 4.34),
            colors[rng.integers(0, len(colors), len(m))],
        )
        s.add(cube(0.187, 1), m @ T(y=1.097, z=-0.19) @ S(1.66, 0.711, 2.593), bronzeGlass)
        for dx in (-0.681, 0.681):
            for dz in (-1.36, 1.36):
                s.add(
                    drum(9, 0.0),
                    m @ T(dx, 0.292, dz) @ Z(pi * 0.5) @ S(0.291, 0.391, 0.291),
                    rubber,
                )
            s.add(
                cube(0.082, 1),
                m @ T(dx, 0.677, 2.154) @ S(0.437, 0.169, 0.089),
                lit("ffeec4", 14.924),
            )
            s.add(cube(0.082, 1), m @ T(dx, 0.766, -2.163) @ S(0.364, 0.187, 0.063), safety)
        s.under(0)
    # Paired limes on the two walks, rows interrupted in front of the entrances.
    m = bayline(68)
    pos = (m @ T(y=-1.187, z=95.0))[:, :3, 3]
    streetlight(s, pos, 5.2)
    s.add(cube(0), m @ T(y=-1.097, z=79.17) @ S(3.721, 0.082, 0.231), nightlight)
    for r0 in (83.541, 115.217, 125.911):
        a = np.arange(82) * tau / 82.0 + rng.uniform(-0.0043, 0.0043, 82)
        a = a[np.abs(np.cos(a)) < 0.965]
        r = r0 + rng.uniform(-0.789, 0.789, len(a))
        pos = np.c_[r * np.sin(a), np.full(len(a), -1.24), r * np.cos(a)]
        copses(s, pos, rng.uniform(5.3, 9.81, len(a)), lod=0, diversity=3, seed=int(r0 * 4))


def annex(s, base, size, h, n):
    x, y, z = size
    s.add(
        cube(0),
        base @ T(y=y * 0.5) @ S(x, y, z),
        mat("56626e", 0.31, 0.367, 0.0, 0.157, 297, 1.0),
        extra=(x, y, z, h),
    )
    s.add(cube(0.007, 1), base @ T(y=y + 0.362) @ S(x + 1.211, 0.863, z + 1.319), fin)
    s.add(cube(0.009, 1), base @ T(y=y + 0.761) @ S(x - 0.896, 0.357, z - 0.814), tile)
    ms = v([base @ T(y=i * y / n + 0.104) for i in range(n)])
    s.add(cube(0), ms @ S(x + 0.712, 0.264, z + 0.619), column)
    s.add(cube(0), ms @ T(y=0.107) @ S(x + 0.763, 0.121, z + 0.671), chrome)
    fanHeight = y + 1.673
    deck = v([base @ T(-x * 0.35, fanHeight, k) for k in np.arange(-z * 0.41, z * 0.42, 7.411)])
    s.add(cube(0), deck @ S(4.414, 1.61, 4.614), bracket)
    s.add(wheel(0.81, 21), deck @ T(y=0.897) @ S(1.663, 0.233, 1.663), chrome)
    long = v([base @ T(z=k) for k in np.linspace(-z * 0.5, z * 0.5, n * 4)])
    for sign in (-1, 1):
        s.add(cube(0), long @ T(x=sign * x * 0.5, y=y * 0.5) @ S(0.533, y - 0.081, 0.138), chrome)
        s.add(
            cube(0),
            base @ T(x=sign * (x * 0.5 + 0.487), y=y + 0.671) @ S(0.161, 0.174, z + 0.158),
            cool,
        )
        s.add(
            cube(0),
            base @ T(x=sign * (x * 0.5 + 0.487), y=y, z=sign * z * 0.469) @ S(0.285, 0.394, 0.337),
            safety,
        )
    louvres = v([base @ T(y=y + 1.211, z=k) for k in np.arange(-z * 0.41, z * 0.42, 2.231)])
    for i in range(2):
        m = louvres @ T(x=(i - 0.217) * x * 0.271) @ X(0.19)
        s.add(cube(0), m @ S(x * 0.234, 0.147, 1.983), gloss)
        s.add(cube(0), m @ T(y=0.054, z=0.873) @ S(x * 0.238, 0.156, 0.163), chrome)


def precinct(s):
    foundation(s)
    shell(s)
    belts(s)
    from rive import Island

    city = Island("arc")
    city.field = 1110
    city.clearance = 211.0
    s.under(s.group(T(y=-1.24)))
    city.ground(s)
    city.city(s)
    city.streets(s)
    s.under(0)
    s.cyl((0.0, -1.746, 0.0), 215.421, 0.958, tile, n=172, b=0.0)
    rng = np.random.default_rng(108)
    for j in [0, 1, 2, 4, 5, 7, 8, 10, 12]:
        theta = (j + 0.497) * tau / 13.0
        centre = (
            Y(theta)
            @ T(0.0, -1.26, rng.uniform(151.0, 169.23))
            @ Y(pi / 2 + rng.uniform(-0.38, 0.161))
        )
        length = rng.uniform(49.81, 64.12)
        floors = int(rng.integers(6, 14))
        annex(
            s,
            centre,
            (rng.uniform(21.0, 33.0), 3.471 * floors, length),
            0.2831 + j * 0.2631,
            floors,
        )
        if j in (2, 4, 7, 10):
            annex(
                s,
                centre @ T(x=-27.0, z=6.77) @ Y(0.079),
                (16.137, 17.74, length * 0.762),
                0.731 - j,
                5,
            )
    sk = bayline(68, half=0.5)
    streetlight(s, (sk @ T(y=-1.17, z=130.22))[:, :3, 3], 6.1)
    for z in (138.17, 147.81, 166.42, 174.77, 188.13, 198.118):
        a = np.arange(102) * tau / 102.0 + rng.uniform(-0.007, 0.007, 102)
        a = a[np.isin((a * 13 / tau).astype(int), [3, 6, 9, 11])]
        r = z + rng.uniform(-3.334, 3.334, len(a))
        pos = np.c_[r * np.sin(a), np.full(len(a), -1.24), r * np.cos(a)]
        copses(s, pos, rng.uniform(8.7, 13.97, len(a)), lod=0, diversity=3, seed=int(z * 8))
    # A narrow, discontinuous light rail on the paved apron.
    mask = bayline(68)
    s.add(cube(0), mask @ T(y=-1.171, z=134.43) @ S(3.09, 0.088, 0.071), cool)
