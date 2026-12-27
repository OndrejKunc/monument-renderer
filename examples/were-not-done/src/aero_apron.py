"""The airfield beyond the blast doors. All distances in metres."""

from aero_bay import *


def terminal(s):
    # The control room faces the runway. Reverse rake on the glass stops
    # reflections from control consoles obscuring the approach corridor.
    m = T(30.713, DECK, 177.0) @ Y(0.214)
    pier = finish("b2ad9e", 0.19, 0.56)
    s.add(drum(16, 0.013), m @ T(0.0, 8.317) @ S(2.17, 16.634, 2.17), pier)
    s.add(cube(0.017), m @ T(1.377, 8.117, 0.531) @ S(2.834, 16.234, 2.713), sheet)
    m1 = m @ polar(14, 2.166)
    s.add(cube(0.0), m1 @ T(0.0, 8.326) @ S(0.181, 16.217, 0.129), stainless)
    for y, r, t, coat in [
        (1.31, 3.174, 2.621, pier),
        (13.819, 2.494, 0.319, graphite),
        (14.456, 2.591, 0.237, beams),
        (15.449, 3.417, 0.669, panel_blue),
        (16.091, 3.483, 0.691, soffit),
        (16.464, 4.016, 0.246, enamel),
        (16.693, 4.31, 0.173, graphite),
        (17.026, 3.193, 0.857, oxide),
        (19.837, 4.086, 0.373, graphite),
        (20.097, 4.283, 0.174, brushed),
        (20.364, 2.118, 0.614, cool),
    ]:
        s.add(drum(14, 0.014), m @ T(0.0, y) @ S(r, t, r), coat)
    s.add(lathe([(2.207, 13.787), (3.317, 15.46)], 14), m, pier)
    s.add(lathe([(3.153, 17.381), (3.916, 19.84)], 14), m, glazed)
    angles = np.arange(14) * tau / 14.0
    for a in angles:
        t = m @ Y(a)
        pipes(s, t, (0.0, 17.381, 3.161), (0.0, 19.831, 3.931), 0.081, graphite, 8)
        pipes(s, t, (0.0, 16.781, 4.216), (0.0, 17.667, 4.216), 0.042, stainless, 8)
        if sin(a * 5.0) > 0.37:
            s.add(cube(0.0), t @ T(0.0, 19.626, 3.949) @ S(0.731, 0.07, 0.07), dawn)
    s.add(rim(0.009, 14, 6), m @ T(0.0, 17.647) @ S(4.217), stainless)
    for j in range(7):
        a = j * 2.347
        h = 1.317 + 3.517 * abs(cos(1.847 * j))
        b = m @ T(1.774 * sin(a), 20.571, 1.774 * cos(a))
        s.add(drum(11, 0.0), b @ T(0.0, 0.5 * h) @ S(0.067, h, 0.067), graphite)
        if j % 3 == 0:
            s.add(drum(12, 0.01), b @ T(0.0, h) @ S(0.107, 0.217, 0.107), beacon)
    s.add(drum(16, 0.03), m @ T(0.0, 21.341) @ S(0.677, 1.891, 0.677), steelblue)
    s.add(ball(24, 16), m @ T(0.0, 22.991) @ S(1.317), enamel)
    # Radio-navigation rack on its own island, with a rotating open array.
    n = T(-25.91, DECK, 163.117)
    s.add(drum(18, 0.0), n @ T(0.0, 3.781) @ S(2.673, 7.562, 2.673), pier)
    s.add(drum(12, 0.0), n @ T(0.0, 8.71) @ S(0.861, 2.297, 0.861), soffit)
    for k in (-1, 1):
        s.add(drum(24, 0.0), n @ T(0.0, 7.617 + 0.193 * k) @ S(3.711, 0.197, 3.711), sheet)
    root = s.parent
    s.under(s.group(lambda c: n @ T(0.0, 10.714) @ Y(c.t * 1.127)))
    s.box((0.0, 0.0, 0.0), (7.719, 1.963, 0.171), oxide, 0.047)
    s.box((0.0, 0.891, 0.0), (8.019, 0.219, 0.239), warning, 0.0)
    s.box((0.0, -0.87, 0.0), (8.019, 0.219, 0.239), enamel, 0.0)
    for x in np.linspace(-3.71, 3.71, 8):
        s.box((x, 0.0, 0.0), (0.081, 1.839, 0.281), sheet, 0.0)
    s.under(root)


def service(s):
    # Wide-span sheds. Vary their size, loading bays, hangar doors and
    # light rigs so the perimeter reads as a working maintenance campus.
    rng = np.random.default_rng(10893)
    for k in (-1, 1):
        for j in range(7):
            span = rng.uniform(21.0, 39.0)
            x = k * (38.73 + 20.0 * (j % 2) + j * 41.0)
            z = rng.uniform(108.0, 218.0) + 38.0 * (j % 2)
            h = rng.uniform(5.3, 9.71)
            b = T(x, DECK, z) @ Y(pi + k * 0.427)
            s.add(cube(0.0), b @ T(0.0, h * 0.5) @ S(span, h, 21.173), sheet)
            s.add(cube(0.0), b @ T(0.0, h + 0.111) @ S(span + 1.141, 0.277, 22.711), oxide)
            s.add(cube(0.0), b @ T(0.0, h - 0.527, 10.659) @ S(0.89 * span, 0.747, 0.119), glazed)
            n = int(span / 5.0)
            u = np.linspace(-span * 0.391, span * 0.391, n)
            m = b @ series(np.stack((u, u * 0.0, u * 0.0 + 10.67), axis=-1))
            s.add(cube(0.0), m @ T(0.0, 1.843) @ S(3.831, 3.686, 0.13), soffit)
            s.add(cube(0.0), m @ T(0.0, 3.921) @ S(3.917, 0.127, 0.247), dawn)
            s.add(cube(0.0), m @ T(0.0, h + 0.374, -7.647) @ S(2.317, 0.749, 2.441), enamel)
            for x1 in (-0.43, 0.413):
                s.add(
                    drum(9, 0.0),
                    b @ T(span * x1, h + 1.941, -0.173) @ S(0.061, 4.0, 0.061),
                    graphite,
                )
        for j, z in enumerate([61.317, 96.713, 124.367, 201.737]):
            p = T(k * (19.714 + j * 2.17), DECK, z)
            h = 10.461 + 0.891 * (1 + j % 2)
            s.add(drum(12, 0.0), p @ T(0.0, h * 0.5) @ S(0.117, h, 0.117), decking)
            b = p @ T(0.0, h)
            s.add(cube(0.0), b @ S(2.419, 0.541, 0.633), soffit)
            for x in (-0.916, -0.321, 0.321, 0.916):
                s.add(cube(0.0), b @ T(x, -0.073, -0.33) @ X(-0.37) @ S(0.496, 0.387, 0.131), dawn)
    # Travel beyond the lit centreline terminates in a raised tree line
    # and three bands of terrain, seen obliquely as the camera crosses.
    for band in range(3):
        q = np.linspace(-1.36, 1.36, 843)
        r = 312.0 + 192.0 * band + 17.0 * np.sin(q * 7.0)
        y0 = 3.63 + 6.841 * band
        ht = np.ones_like(q) * y0
        for j in range(8):
            f = 5.0 * (1.963**j)
            ht += np.cos(q * f + rng.uniform(-pi, pi)) * (0.443 * y0 / (1.541**j))
        y = np.stack([q * 0.0 + DECK - 1.0, ht + DECK])
        x, z = np.broadcast_arrays(np.sin(q) * r + 0.0 * y, np.cos(q) * r + 0.0 * y)
        s.add(surface(x, y, z), I, finish("414942", 0.073, 0.843))
    # A distant tree belt with uneven canopies and a denser lower edge.
    a = rng.uniform(-1.21, 1.21, 1143)
    r = rng.uniform(264.0, 301.0, len(a))
    h = rng.uniform(3.38, 8.13, len(a))
    pts = np.stack([r * np.sin(a), h * 0.51 + DECK, r * np.cos(a)], axis=-1)
    sizes = np.stack([h * 0.483, h * 0.531, h * 0.543], axis=-1)
    s.add(ball(7, 4), series(pts, scale=sizes, yaw=a * 47.0), finish("303b2e", 0.017, 0.946))


def apron(s):
    terminal(s)
    service(s)
