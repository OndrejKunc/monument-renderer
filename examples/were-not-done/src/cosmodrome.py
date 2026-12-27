"""Guyane. The apron, deluge header, tank farm, roads and lightning arrestors
are modelled at the local scale of the spaceport. Positive Z on screen is
the pipe bridge approach, not the direction of the launch.
"""

from service import *


# Circumferential guide marks and grated cable trunks
def marking(s, a, b, width, finish):
    a = v(a)
    b = v(b)
    length = float(np.linalg.norm(b - a))
    theta = atan2(*(b - a)[[0, 2]])
    s.add(cube(0.0), T((a + b) * 0.5) @ Y(theta) @ S(width, 0.009, length), finish)


def approach(s, theta, width, rails=False):
    old = s.parent
    s.under(s.group(Y(theta)))
    z1 = 13.831 if rails else 26.317
    z2 = 55.88
    w = width * 0.5
    s.box((0.0, -0.077, (z1 + z2) * 0.5), (width, 0.165, z2 - z1), pads, b=0.003)
    for k in (-1.0, 1.0):
        x1 = k * (w - 0.697)
        x2 = k * (w - 0.266)
        for x, finish in [(x1, ceramic), (x2, daygold)]:
            marking(s, (x, 0.018, z1), (x, 0.018, z2), 0.147, finish)
        ms = series([(k * (w + 0.348), 0.041, z) for z in np.arange(z1, z2, 0.697)])
        s.add(cube(0.017, 1), ms @ S(0.384, 0.126, 0.583), hardstand)
        stem = ms[::6]
        s.add(cube(0.084, 1), stem @ T(y=0.166) @ S(0.244, 0.519, 0.233), safety)
        s.add(cube(0.067, 1), stem @ T(y=0.424) @ S(0.183, 0.091, 0.171), worklamp)
        if rails:
            for d in (-0.87, 0.87):
                x = k * (3.816 + d)
                marking(s, (x, 0.027, z1), (x, 0.027, z2), 0.277, graphite)
                marking(s, (x, 0.042, z1), (x, 0.042, z2), 0.089, chrome)
            s.add(
                cube(0.0), ms @ T(-k * (w - 3.432), -0.04, 0.0) @ S(2.777, 0.093, 0.149), graphite
            )
        else:
            ms = series([(0.0, 0.034, z) for z in np.arange(z1 + 0.7, z2 - 0.78, 3.567)])
            s.add(cube(0.0), ms @ S(0.147, 0.01, 1.377), chalk)
    s.under(old)


def groundsite(s):
    # Strengthened concrete on permeable, irregular shoulders.
    s.cyl((0.0, -0.379, 0.0), 54.979, 0.739, hardstand, n=172, b=0.001)
    s.cyl((0.0, -0.136, 0.0), 37.611, 0.266, pads, n=144, b=0.001)
    approach(s, 0.0, 13.2, True)
    approach(s, atan2(-0.8, 0.6), 7.4)
    for k in (36.14, 36.64, 49.074, 52.261):
        s.add(
            wheel(1.0 - 0.134 / k, 208),
            T(y=0.022 if k < 40 else 0.009) @ S(k, 0.009, k),
            daygold if k in (36.14, 52.261) else ceramic,
        )
    for i, angle in enumerate(np.linspace(-pi, pi, 117)):
        if abs(angle) < 0.157 or abs(angle + 0.927) < 0.137:
            continue
        pos = Y(angle)
        s.add(cube(0.041, 1), pos @ T(0.0, 0.36, 52.78) @ S(0.219, 0.724, 0.219), handrail)
        s.add(cube(0.041, 1), pos @ T(0.0, 0.619, 52.78) @ S(0.224, 0.164, 0.224), ink)
        s.add(
            cube(0.053, 1),
            pos @ T(0.0, 0.797, 52.78) @ S(0.211, 0.143, 0.211),
            sodium if i % 2 else cream_light,
        )
        s.add(cube(0.0), pos @ T(0.0, 0.021, 50.69) @ S(0.183, 0.009, 1.427), ceramic)
    for j in (-1, 1):
        for k in (-1, 1):
            # Diagonal keep-clear hatching on the outer corners.
            ms = v(
                [T(a * j, 0.01, k * 10.91) @ Y(j * k * 0.667) for a in np.arange(21.0, 34.0, 0.79)]
            )
            s.add(cube(0.001, 1), ms @ S(0.257, 0.011, 4.223), daygold)
        s.box((j * 11.571, 0.077, 28.481), (1.43, 0.154, 20.64), hardstand, b=0.019)
        for k in (-1.0, 1.0):
            s.link(
                (11.571 * j + k * 0.369, 0.429, 18.717),
                (11.571 * j + k * 0.369, 0.429, 38.513),
                0.119,
                chrome if k < 0 else oxide,
            )
        s.add(
            cube(0.0),
            series([(11.571 * j, 0.276, z) for z in np.arange(18.731, 38.23, 1.366)])
            @ S(1.364, 0.216, 0.139),
            slate,
        )
        m = series(v([(j * 36.413, 0.31, z) for z in np.linspace(-7.0, 7.0, 19)]))
        s.add(cube(0.037, 1), m @ S(0.417, 0.627, 0.727), graphite)
        s.add(cube(0.031, 1), m[::2] @ T(y=0.321) @ S(0.427, 0.081, 0.679), safety)
        s.box((j * 35.673, -0.071, 0.0), (3.176, 0.21, 14.74), heatshield, b=0.009)
    # Asphalt service loop and access bays.
    s.add(wheel(0.878, 180), T(y=-0.003) @ S(48.957, 0.011, 48.957), graphite)
    arc = v(
        [
            Y(i * tau / 137) @ T(0.0, 0.009, 46.116)
            for i in range(137)
            if i not in (0, 1, 2, 3, 118, 117, 116, 115, 136, 135, 134)
        ]
    )
    s.add(cube(0.0), arc @ S(0.851, 0.01, 0.126), ceramic)
    s.add(wheel(0.997, 180), T(y=0.002) @ S(43.441, 0.007, 43.441), ceramic)
    # Parking pads, ducts and low walls beyond the launch table.
    for sign in (-1.0, 1.0):
        s.box((21.0 * sign, 0.141, -20.71), (18.859, 0.344, 18.438), pads, b=0.018)
        s.box((30.013 * sign, 0.99, -20.643), (0.777, 2.117, 17.73), hardstand, b=0.021)
        s.box((30.017 * sign, 2.161, -20.71), (0.892, 0.217, 17.819), oxide, b=0.023)
        s.box((15.241 * sign, 0.451, -19.631), (0.92, 0.887, 12.738), cream, b=0.041)
        s.box((14.131 * sign, 0.117, -27.317), (5.317, 0.31, 4.173), pads, b=0.017)
        s.box((14.131 * sign, 1.571, -27.471), (4.873, 2.764, 3.336), fogblue, b=0.029)
        s.box((14.111 * sign, 3.011, -27.471), (5.417, 0.277, 3.781), cream, b=0.02)
        for i in range(2):
            s.box(
                (14.17 * sign + i * 1.333 - 0.61, 3.397, -27.471),
                (0.897, 0.561, 0.988),
                ivory,
                b=0.071,
            )
    incise(
        s,
        "E 02",
        (-20.69, 0.019, 16.843),
        8.163,
        0.006,
        ceramic,
        rot=X(-pi * 0.5),
        name="BarlowCondensed-Bold",
    )


def reservoir(s, x, z, r=4.3, y=6.1, gas=0):
    home = s.parent
    s.under(s.group(T(x, 0.0, z)))
    s.cyl((0.0, 0.341, 0.0), r + 1.137, 0.681, hardstand, n=46, b=0.011)
    form = ball(58, 30)
    s.add(form, T(y=y) @ S(r), ceramic if gas else ivory)
    for a in (-0.681, -0.311, 0.0, 0.311, 0.681):
        rho = cos(a) * r
        h = y + sin(a) * r
        s.hoop((0.0, h, 0.0), rho, 0.041, clamp if a else chrome, n=65)
    rho = r * 0.881
    m = radial(12, rho, 0.0)
    s.add(drum(10, 0.0), m @ T(y=y * 0.43) @ S(0.193, y * 0.82, 0.193), slate)
    s.add(cube(0.0), m @ T(y=0.736) @ S(0.771, 0.249, 0.711), graphite)
    s.add(cube(0.006, 1), m @ T(y=0.53 * y) @ S(0.441, 0.591, 0.338), oxide)
    q = m[:, :3, 3]
    s.add(
        drum(9, 0.0),
        bar(q + v([0.0, 0.77, 0.0]), np.roll(q, -1, axis=0) + v([0.0, y * 0.649, 0.0]), 0.071),
        fogblue,
    )
    s.add(
        drum(9, 0.0),
        bar(q + v([0.0, 0.77, 0.0]), np.roll(q, 1, axis=0) + v([0.0, y * 0.649, 0.0]), 0.047),
        fogblue,
    )
    for i in range(10):
        s.add(rim(0.009, 48, 6), Y(i * pi / 10) @ X(pi / 2) @ T(0.0, 0.0, -y) @ S(r + 0.006), ivory)
    s.cyl((0.0, y + r, 0.0), 0.68, 0.54, slate, n=21)
    s.cyl((0.0, y + r + 0.33, 0.0), 0.71, 0.14, cream, n=22)
    s.hoop((0.0, y + r + 0.57, 0.0), 1.041, 0.037, handrail, n=21)
    s.add(drum(9, 0.0), radial(9, 1.041, y + r + 0.11) @ S(0.023, 0.92, 0.023), handrail)
    s.cyl((0.0, y + r + 0.617, 0.0), 0.134, 0.677, graphite, n=12)
    s.cyl((0.0, y + r + 1.076, 0.0), 0.143, 0.329, beacon, n=12)
    for a in (-0.311, 0.311):
        s.link((a, 0.1, r + 0.414), (a, y + r + 0.971, r + 0.414), 0.052, slate, n=9)
    m = series([(0.0, h, r + 0.414) for h in np.arange(0.397, y + r + 0.587, 0.349)])
    s.add(cube(0.0), m @ S(0.767, 0.061, 0.099), zinc)
    s.add(rim(0.037, 12, 5), m[6::3] @ T(z=0.284) @ S(0.44), graphite)
    s.add(cube(0.0), T(0.0, 0.11 + y + r, r * 0.611) @ S(0.914, 0.122, r * 0.983), tread)
    for i in (-1, 1):
        x1 = i * 0.387
        edge(s, (x1, y + r + 0.15, r + 0.36), (x1, y + r + 0.15, 1.09), height=0.843)
        s.cyl((x1, 1.127, -0.213), 0.164, 1.87, zinc, n=14)
    s.under(home)


def deluge(s, x=-22.0, z=21.0):
    # High head gravity feed.
    home = s.parent
    s.under(s.group(T(x, 0.0, z)))
    legs = radial(9, 3.61, 0.0)
    p = legs[:, :3, 3]
    s.add(drum(12), legs @ T(y=13.51) @ S(0.281, 27.033, 0.281), fogblue)
    s.add(cube(0.023, 1), legs @ T(y=0.713) @ S(1.277, 1.453, 1.364), pads)
    s.cyl((0.0, 0.121, 0.0), 5.37, 0.327, pads, n=34)
    for i in range(6):
        base = p + v((0.0, 1.271 + 4.167 * i, 0.0))
        mid = np.roll(base, -1, axis=0)
        s.add(cube(0.0), bar(base, mid, 0.194), slate)
        s.add(cube(0.0), bar(base, mid + v((0.0, 4.177, 0.0)), 0.148), oxide if i % 2 else fogblue)
        s.add(cube(0.0), bar(mid, base + v((0.0, 4.177, 0.0)), 0.114), slate)
    s.cyl((0.0, 13.491, 0.0), 0.711, 27.0, ivory, n=24)
    s.cyl((0.0, 26.721, 0.0), 4.919, 0.551, slate, n=36)
    s.add(
        lathe(
            [
                (0.631, 25.9),
                (3.821, 26.761),
                (4.471, 27.71),
                (4.471, 33.781),
                (4.067, 34.19),
                (0.861, 34.731),
                (0.0, 34.761),
            ],
            68,
        ),
        I,
        ceramic,
    )
    for y, h, co in [
        (27.82, 0.31, stageblue),
        (28.277, 0.081, handrail),
        (30.397, 0.127, ivory),
        (33.09, 0.737, marine),
        (33.644, 0.254, primer),
    ]:
        ring(s, 4.519, y, h, co, n=47, w=0.154)
    s.cyl((0.0, 34.744, 0.0), 0.797, 0.341, graphite, n=22)
    s.hoop((0.0, 27.814, 0.0), 4.824, 0.036, handrail, n=58)
    s.add(drum(8), radial(36, 4.824, 27.41) @ S(0.034, 1.193, 0.034), handrail)
    s.hoop((0.0, 34.431, 0.0), 4.291, 0.031, handrail, n=49)
    s.add(drum(8), radial(36, 4.291, 34.033) @ S(0.027, 1.041, 0.027), handrail)
    s.cyl((0.0, 35.371, 0.0), 0.119, 1.141, slate, n=11)
    s.cyl((0.0, 36.0, 0.0), 0.133, 0.329, beacon, n=10)
    s.under(home)


# Base of each mast sits on a pier so the floodlight cassettes can slew.
def lamps(s, x, z, a, ht):
    s.cyl((x, 0.431, z), 1.491, 0.839, pads, n=14, b=0.023)
    s.cyl((x, ht * 0.5, z), 0.199, ht, graphite, n=12)
    s.cyl((x, 1.936, z), 0.347, 2.707, ivory, n=16, b=0.017)
    s.cyl((x, ht - 0.027, z), 0.514, 1.167, slate, n=16, b=0.024)
    m = T(x, ht, z) @ Y(a) @ X(0.14)
    s.add(cube(0.017), m @ S(2.127, 1.29, 0.311), graphite)
    lamps = v(
        [m @ T(u, k, 0.0) for u in (-0.731, -0.249, 0.249, 0.731) for k in (-0.38, 0.0, 0.38)]
    )
    s.add(drum(10, 0.0), lamps @ T(z=0.281) @ X(pi / 2) @ S(0.181, 0.35, 0.181), fogblue)
    s.add(drum(10, 0.0), lamps @ T(z=0.464) @ X(pi / 2) @ S(0.146, 0.041, 0.146), cream_light)
    s.add(cube(0.061), m @ T(0.0, 0.781, 0.0) @ S(0.187, 0.248, 0.199), beacon)


def ducts(s, points):
    for y, rho, skin in [(1.37, 0.244, chrome), (0.776, 0.311, cream), (1.786, 0.123, primer)]:
        path = v([(x, y, z) for x, z in points])
        plumbing(s, path, rho, skin, sub=len(path) * 5, fineness=12)
        bars = []
        for a, b in zip(path[:-1], path[1:]):
            if float(norm(b - a)[0]) > 2.317:
                for t in np.arange(0.0, 0.918, 2.337 / norm(b - a)[0]):
                    p = mix(a, b, t)
                    bars.append(bar(p + 0.13 * unit(a - b), p - 0.13 * unit(a - b), rho + 0.047))
        if bars:
            s.add(drum(14, 0.0), v(bars), graphite)
        if rho < 0.15:
            ms = v([m[:3, 3] for m in bars])
            ms[:, 1] = 0.941
            s.add(cube(0.0), series(ms) @ S(0.227, 1.911, 0.731), slate)


def field(s):
    groundsite(s)
    for k in (-1, 1):
        for j in (0, 1):
            reservoir(
                s,
                (22.0 + j * 3.431) * k,
                -16.797 - 10.749 * j,
                4.117 - j * 0.636,
                6.1 - j * 0.773,
                j,
            )
        ducts(
            s,
            [
                (25.31 * k, -27.414),
                (25.31 * k, -25.037),
                (22.071 * k, -21.116),
                (22.0 * k, -17.281),
                (20.173 * k, -15.527),
                (13.191 * k, -15.231),
                (9.71 * k, -15.151),
                (0.0, -15.031),
            ],
        )
        ducts(
            s,
            [
                (22.0 * k, -17.53),
                (22.0 * k, -12.47),
                (19.517 * k, -11.91),
                (17.681 * k, -11.126),
                (16.417 * k, -11.113),
                (14.937 * k, -11.027),
                (9.433 * k, -10.711),
            ],
        )
    deluge(s, -14.481, 27.943)
    ducts(
        s,
        [
            (-14.49, 27.91),
            (-14.54, 24.13),
            (-13.611, 21.73),
            (-13.73, 15.371),
            (-12.871, 12.11),
            (-11.0, 10.491),
        ],
    )
    for i, (x, z) in enumerate([(-31.741, -27.413), (31.741, -27.413), (-25.5, 31.341)]):
        # A pier, insulating base, lattice tower and red position indicator.
        s.cyl((x, 0.591, z), 2.336, 1.233, hardstand, n=22)
        antenna(s, (x, 1.191, z), 78.93 - 8.29 * i, 1.647, 17)
    for i, a in enumerate((-0.479, -1.31, -2.163, -2.731, 2.631, 1.96, 1.161, 0.348)):
        x = sin(a) * 40.719
        z = cos(a) * 40.719
        lamps(s, x, z, pi + a, 13.114 + 3.711 * (i % 2))


def install(s):
    field(s)
    table(s)
    trench(s)
    flash(s)
    tower(s)
    return s
