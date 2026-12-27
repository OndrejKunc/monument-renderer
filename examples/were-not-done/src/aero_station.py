"""Scale details for the integration bay. Crew and machinery are clear
of the maintenance exclusion rectangle before the doors start closing.
"""

from aero_bay import *


def roller(s, poses, r, w, coat=steelblue):
    base = v(poses).reshape(-1, 4, 4) @ Z(-pi * 0.5)
    s.add(drum(22, 0.083), base @ S(r, w, r), nitrile)
    for k in (-1, 1):
        m = base @ T(0.0, w * 0.479 * k)
        s.add(drum(18, 0.046), m @ S(r * 0.626, w * 0.143, r * 0.626), coat)
        s.add(
            drum(14, 0.014),
            m @ T(0.0, w * 0.114 * k) @ S(r * 0.287, w * 0.194, r * 0.287),
            stainless,
        )


def tug(s, b):
    # A low counterweight tug with all-wheel steering. The cab has a
    # raked windshield, roof beacons, a tow eye and signalled corners.
    body = finish("d6d4c9", 0.169, 0.373)
    glass = finish("143445", 0.696, 0.147)
    s.add(cube(0.113, 2), b @ T(0.0, 0.431) @ S(2.086, 0.576, 4.914), soffit)
    s.add(cube(0.047, 2), b @ T(0.0, 0.979) @ S(2.676, 0.271, 5.031), body)
    s.add(cube(0.043, 1), b @ T(0.0, 0.817) @ S(2.699, 0.127, 5.137), panel_blue)
    s.add(cube(0.063, 1), b @ T(0.0, 1.19, -0.733) @ S(2.437, 0.233, 2.964), body)
    s.add(cube(0.063, 2), b @ T(0.0, 1.334, -0.494) @ S(2.153, 0.11, 1.983), steelblue)
    s.add(cube(0.069, 1), b @ T(0.0, 0.486) @ S(2.549, 0.539, 1.679), body)
    for j in (-1, 1):
        end = b @ T(0.0, 0.0, 2.287 * j) @ Y(0.5 * pi * (j - 1))
        s.add(cube(0.043), end @ T(0.0, 0.464) @ S(2.596, 0.579, 0.527), body)
        s.add(cube(0.074), end @ T(0.0, 0.296, 0.203) @ S(2.403, 0.174, 0.307), graphite)
        s.add(cube(0.036), end @ T(0.0, 0.594, 0.284) @ S(0.719, 0.179, 0.121), graphite)
        s.add(drum(12, 0.037), end @ T(0.0, 0.572, 0.433) @ S(0.067, 0.321, 0.067), brushed)
        for h in (0.424, 0.721):
            s.add(cube(0.027), end @ T(0.0, h, 0.404) @ S(0.241, 0.037, 0.254), titanium)
        for k in (-1, 1):
            t = end @ T(k * 0.981, 0.653, 0.274)
            s.add(cube(0.063, 1), t @ S(0.347, 0.174, 0.117), graphite)
            s.add(
                cube(0.073, 1),
                t @ T(0.0, 0.0, 0.051) @ S(0.257, 0.107, 0.079),
                honey if j > 0 else close_red,
            )
            for i in range(3):
                y = end @ T(k * (0.523 + 0.179 * i), 0.979, 0.23) @ Z(-0.457 * k)
                s.add(cube(0.0), y @ S(0.071, 0.181, 0.009), close_red)
    for k in (-1, 1):
        m = b @ T(k * 1.286, 0.47) @ Y(k * pi * 0.5)
        louvre(s, m @ T(0.0, 0.0, 0.01), 1.079, 0.417, 6)
        for j in (-1, 1):
            t = b @ T(k * 1.131, 0.427, 1.414 * j) @ Z(-k * pi * 0.5)
            s.add(drum(40, 0.066), t @ S(0.427, 0.436, 0.427), nitrile)
            s.add(rim(0.027, 38, 7), t @ T(0.0, 0.199) @ S(0.364), nitrile)
            s.add(drum(36, 0.033), t @ T(0.0, 0.203) @ S(0.281, 0.106, 0.281), decking)
            s.add(drum(28, 0.017), t @ T(0.0, 0.257) @ S(0.179, 0.037, 0.179), oxide)
            s.add(drum(22, 0.011), t @ T(0.0, 0.296) @ S(0.093, 0.131, 0.093), body)
            s.add(drum(8, 0.0), t @ polar(9, 0.227, 0.259) @ S(0.017, 0.041, 0.017), graphite)
        t = b @ T(k * 1.199, 1.112, -0.854)
        pipes(s, t, (0.0, 0.141, -1.216), (0.0, 0.141, 1.007), 0.021, stainless, 8)
        for z in (-1.216, 0.0, 1.007):
            pipes(s, t, (0.0, 0.0, z), (0.0, 0.141, z), 0.021, stainless, 8)
        t = b @ T(k * 1.271, 1.461, 1.394)
        pipes(s, t, (0.0, 0.0, 0.0), (0.171 * k, 0.13, 0.0), 0.031, graphite)
        s.add(cube(0.13, 2), t @ T(0.18 * k, 0.131, 0.0) @ S(0.163, 0.221, 0.103), sheet)
    cabin = b @ T(0.0, 1.191, 1.513)
    s.add(cube(0.039, 1), cabin @ S(2.569, 0.371, 1.819), body)
    s.add(cube(0.029, 1), cabin @ T(0.0, 0.533, 0.0) @ S(2.343, 0.837, 1.451), glass)
    s.add(cube(0.041), cabin @ T(0.0, 0.946, 0.0) @ S(2.573, 0.131, 1.537), body)
    s.add(cube(0.043), cabin @ T(0.0, 1.013, 0.0) @ S(1.947, 0.087, 1.341), decking)
    for k in (-1, 1):
        w = cabin @ T(0.0, 0.531, k * 0.747) @ X(-k * 0.153)
        s.add(cube(0.021), w @ S(2.41, 0.754, 0.083), membrane)
        s.add(cube(0.0), w @ T(0.0, 0.0, k * 0.041) @ S(0.071, 0.759, 0.044), graphite)
        for j in (-1, 1):
            s.add(cube(0.031), w @ T(j * 1.187) @ S(0.113, 0.781, 0.114), body)
        side = cabin @ T(k * 1.203, 0.537, 0.0)
        s.add(cube(0.0), side @ S(0.061, 0.739, 1.424), glass)
        s.add(cube(0.0), side @ T(k * 0.037) @ S(0.041, 0.773, 0.049), stainless)
        s.add(drum(20, 0.017), cabin @ T(k * 1.017, 1.049, 0.0) @ S(0.137, 0.111, 0.137), graphite)
        s.add(drum(24, 0.146), cabin @ T(k * 1.017, 1.161, 0.0) @ S(0.091, 0.161, 0.091), honey)


def lift(s, b, n, extension):
    # Fold axis at the exact intersection of each pair. The end rollers
    # lie in a captive channel on either side of the service platform.
    s.add(cube(0.057, 1), b @ T(0.0, 0.354) @ S(1.267, 0.396, 2.681), work)
    s.add(cube(0.024, 1), b @ T(0.0, 0.549) @ S(1.197, 0.141, 2.616), panel_blue)
    m = v([b @ T(k * 0.636, 0.216, j * 1.019) for j in (-1, 1) for k in (-1, 1)])
    roller(s, m, 0.216, 0.147, warning)
    height = 0.617 + n * extension
    for k in (-1, 1):
        q = b @ T(k * 0.441, 0.617)
        m = v([q @ T(0.0, extension * j) for j in range(n)])
        for j in (-1, 1):
            x = 0.039 * j * k
            brace(s, m, (x, 0.0, j * 1.117), (x, extension, -j * 1.117), 0.067, 0.111, decking)
            pipes(s, m, (0.0, 0.0, j * 1.117), (0.147 * k, 0.0, j * 1.117), 0.084, warning)
        pipes(
            s,
            m,
            (-0.041 * k, extension * 0.5, 0.0),
            (0.117 * k, extension * 0.5, 0.0),
            0.093,
            graphite,
        )
        pipes(
            s,
            m,
            (0.117 * k, extension * 0.5, 0.0),
            (0.147 * k, extension * 0.5, 0.0),
            0.041,
            stainless,
        )
        s.add(cube(0.0), b @ T(k * 0.483, height) @ S(0.211, 0.144, 2.674), work)
        guard(
            s,
            b @ T(k * 0.657, height + 0.147) @ Y(pi * 0.5),
            2.641,
            height=1.061,
            pitch=0.981,
            radius=0.023,
        )
        guard(
            s, b @ T(0.0, height + 0.147, k * 1.311), 1.331, height=1.053, pitch=1.494, radius=0.023
        )
    s.add(cube(0.017), b @ T(0.0, height + 0.111) @ S(1.413, 0.134, 2.781), work)
    s.add(
        cube(0.027),
        b @ T(0.337, height + 1.196, 0.986) @ X(0.171) @ S(0.413, 0.173, 0.337),
        panel_blue,
    )
    s.add(drum(9, 0.0), b @ T(0.341, height + 1.373, 0.987) @ S(0.056, 0.179, 0.056), graphite)
    s.add(ball(11, 7), b @ T(0.342, height + 1.49, 0.987) @ S(0.074), warning)


def stairs(s, b):
    steps = 16
    rise = 0.198
    run = 0.249
    high = steps * rise
    span = steps * run
    m = v([b @ T(0.0, rise * (j + 1), run * (j + 0.5)) for j in range(steps)])
    s.add(cube(0.019, 1), m @ S(1.071, 0.047, 0.263), decking)
    s.add(cube(0.0), m @ T(0.0, 0.0, -0.136) @ S(1.083, 0.053, 0.041), warning)
    s.add(cube(0.017), b @ T(0.0, high, span + 0.777) @ S(1.317, 0.091, 1.564), decking)
    for k in (-1, 1):
        a = b @ T(k * 0.617)
        brace(s, a, (0.0, 0.071, 0.0), (0.0, high - 0.027, span), 0.094, 0.171, beams)
        brace(s, a, (0.0, 0.233, 0.537), (0.0, 0.233, span + 1.396), 0.114, 0.161, decking)
        for z in (span, span + 1.41):
            brace(s, a, (0.0, 0.194, z), (0.0, high, z), 0.114, 0.133, sheet)
        brace(s, a, (0.0, 0.237, span + 1.417), (0.0, high, span), 0.073, 0.089, sheet)
        brace(s, a, (0.0, 0.237, span - 1.773), (0.0, high, span), 0.071, 0.087, sheet)
        for h in (0.647, 1.113):
            pipes(s, a, (0.0, h, 0.0), (0.0, h + high, span), 0.026, warning, 9)
            pipes(s, a, (0.0, h + high, span), (0.0, h + high, span + 1.407), 0.026, warning, 9)
            pipes(
                s,
                b,
                (-0.617, h + high, span + 1.407),
                (0.617, h + high, span + 1.407),
                0.026,
                warning,
                9,
            )
        for u in np.linspace(0.0, 1.0, 6):
            pipes(
                s,
                a,
                (0.0, u * high, u * span),
                (0.0, u * high + 1.113, u * span),
                0.023,
                warning,
                9,
            )
        pipes(s, a, (0.0, high, span + 1.407), (0.0, high + 1.113, span + 1.407), 0.023, warning, 9)
        for z in (0.611, span + 1.179):
            t = a @ T(0.0, 0.127, z)
            roller(s, t, 0.127, 0.097)
            s.add(cube(0.027), t @ T(0.0, 0.111) @ S(0.176, 0.153, 0.143), steelblue)


def ground_power(s, poses):
    m = v(poses)
    # Towable power packs and cable reels.
    s.add(cube(0.051, 1), m @ T(0.0, 0.794) @ S(1.371, 1.081, 2.144), enamel)
    s.add(cube(0.034, 1), m @ T(0.0, 0.293) @ S(1.514, 0.173, 2.213), navy)
    s.add(cube(0.019), m @ T(0.0, 1.354) @ S(1.247, 0.097, 1.717), decking)
    for j in (-1, 1):
        t = m @ T(0.683 * j, 0.86, 0.0) @ Y(j * pi * 0.5)
        louvre(s, t @ T(0.0, 0.0, 0.036), 1.421, 0.441, 8)
        s.add(cube(0.0), t @ T(0.0, -0.331, 0.017) @ S(1.917, 0.057, 0.024), navy)
        roller(s, m @ T(j * 0.696, 0.207, -0.433), 0.207, 0.167)
    for j in (-1, 1):
        brace(s, m, (j * 0.527, 0.241, 1.016), (0.0, 0.29, 1.876), 0.081, 0.091, warning)
        s.add(
            drum(24, 0.041),
            m @ T(j * 0.347, 0.863, -1.257) @ Z(pi * 0.5) @ S(0.346, 0.046, 0.346),
            navy,
        )
        s.add(drum(14, 0.0), m @ T(j * 0.319, 0.611, -1.141) @ S(0.059, 0.741, 0.059), sheet)
    s.add(
        drum(36, 0.047), m @ T(0.0, 0.863, -1.257) @ Z(pi * 0.5) @ S(0.257, 0.667, 0.257), nitrile
    )
    for x in np.linspace(-0.31, 0.31, 12):
        s.add(rim(0.087, 24, 6), m @ T(x, 0.863, -1.257) @ Z(pi * 0.5) @ S(0.257), graphite)
    s.add(drum(12, 0.0), m @ T(0.0, 0.163, 1.706) @ S(0.034, 0.274, 0.034), oxide)
    s.add(drum(10, 0.0), m @ T(0.0, 0.029, 1.706) @ S(0.117, 0.056, 0.117), oxide)


def cones(s, m):
    s.add(cube(0.051, 1), m @ T(0.0, 0.037) @ S(0.413, 0.073, 0.413), nitrile)
    warning_orange = finish("df591b", 0.177, 0.517)
    for t, b, rr, rr2, coat in [
        (0.073, 0.099, 0.178, 0.146, warning_orange),
        (0.099, 0.261, 0.146, 0.119, warning_orange),
        (0.261, 0.381, 0.119, 0.099, enamel),
        (0.381, 0.497, 0.099, 0.077, warning_orange),
        (0.497, 0.587, 0.077, 0.061, enamel),
        (0.587, 0.713, 0.061, 0.041, warning_orange),
        (0.713, 0.741, 0.041, 0.043, warning_orange),
    ]:
        s.add(lathe([(rr, t), (rr2, b)], 16), m, coat)
    s.add(drum(12, 0.0), m @ T(0.0, 0.739) @ S(0.029, 0.006, 0.029), graphite)


def station_equipment(s):
    tug(s, T(12.361, DECK, -9.491) @ Y(0.391))
    lift(s, T(12.713, DECK, 6.937) @ Y(-0.219), 4, 1.071)
    stairs(s, T(15.197, DECK, -4.731) @ Y(0.117))
    lift(s, T(-15.211, DECK, -7.461) @ Y(0.117), 3, 0.383)
    ground_power(
        s,
        [T(14.331, DECK, z) @ Y(-0.26) for z in (12.437, -17.717)]
        + [T(-15.731, DECK, 14.116) @ Y(-0.493)],
    )
    props = [
        (10.084, 4.077),
        (10.317, 9.246),
        (10.373, -6.021),
        (13.074, 14.584),
        (-14.29, -4.771),
        (-13.187, -6.327),
        (10.317, -13.471),
    ]
    cones(s, v([T(x, DECK, z) @ Y(0.491 * i) for i, (x, z) in enumerate(props)]))
