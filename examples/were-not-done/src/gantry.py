"""Launch platform for the film. Geometry above and below +14.75 m.
The flame ducts, umbilicals and vents respect the flow simulation coordinates.
"""

from carrier import *
from typefoundry import incise

oxide = mat("8d3821", 0.58, 0.432, 0.0, 0.37, 451)
primer = mat("d05329", 0.44, 0.399, 0.0, 0.26, 451)
safety = mat("d79626", 0.49, 0.332, 0.0, 0.257, 451)
fogblue = mat("586675", 0.67, 0.441, 0.0, 0.39, 451)
slate = mat("25344a", 0.68, 0.371, 0.0, 0.31, 451)
cream = mat("ccc7b9", 0.43, 0.433, 0.0, 0.31, 451)
handrail = mat("f4bb2b", 0.37, 0.32, 0.0, 0.181, 451)
graphite = mat("4b4d51", 0.72, 0.369, 0.0, 0.36, 451)
heatshield = mat("322f2c", 0.48, 0.613, 0.0, 0.54, 452)
pads = mat("9d9a8f", 0.03, 0.657, 0.0, 0.43, 453)
hardstand = mat("75716c", 0.031, 0.574, 0.0, 0.36, 453)
tiles = mat("474341", 0.277, 0.63, 0.0, 0.551, 454)
beacon = mat("eb3011", 0.07, 0.371, 0.0, 0.061, 455)
amber = mat("ffc246", 0.09, 0.264, 1.31, 0.069, 455, 1.0)
blinkWhite = mat("fbeac4", 0.09, 0.253, 1.13, 0.09, 455, 2.0)
tread = mat("656361", 0.682, 0.413, 0.0, 0.31, 456)
barricade = mat("c9841f", 0.28, 0.431, 0.0, 0.323, 457)
sodium = lit("ffae62", 7.4)
worklamp = lit("bedbff", 5.31)
cream_light = lit("fff2da", 9.0)
rust = mat("724430", 0.55, 0.557, 0.0, 0.41, 451)
stageblue = mat("073670", 0.407, 0.389, 0.0, 0.318, 451)
cable = mat("1e2022", 0.331, 0.496, 0.0, 0.262, 451)


def edge(s, a, b, colour=handrail, height=1.09, spacing=1.262, foot=True):
    """Continuous handrails and a raised kick plate."""
    a = v(a)
    b = v(b)
    length = float(norm(b - a)[0])
    x = np.linspace(a, b, max(2, ceil(length / spacing) + 1))
    s.add(drum(8, 0.0), bar(x, x + v([0.0, height, 0.0]), 0.023), colour)
    for k in (0.514, 1.0):
        dy = v((0.0, k * height, 0.0))
        s.link(a + dy, b + dy, 0.028 if k == 1.0 else 0.017, colour, 9)
    if foot:
        d = unit(b - a)
        mid = (a + b) * 0.5 + v((0.0, 0.079, 0.0))
        s.box(mid, (length, 0.158, 0.042), colour, b=0.011, rot=Y(-atan2(d[2], d[0])))


def apron(s, t, scaffolds=1):
    """Two diagonal pipe runs, and the personnel stair landing."""
    for side in (-1, 1):
        m = Y(side * pi / 2 if t else (0 if side > 0 else pi))
        r = 10.4 if t else 11.4
        x = 10.9 if t else 9.91
        home = s.parent
        s.under(s.group(m))
        s.box((0.0, DECK - 0.164, r), (2 * x + 0.41, 0.228, 2.52), tread, b=0.011)
        s.box((0.0, DECK - 0.339, r + 1.231), (2 * x + 0.42, 0.483, 0.142), slate, b=0.031)
        s.box((0.0, DECK - 0.263, r + 0.815), (2 * x + 0.447, 0.311, 0.122), oxide, b=0.03)
        if t:
            edge(s, (-x - 0.147, DECK - 0.07, r + 1.16), (x + 0.147, DECK - 0.07, r + 1.16))
        elif side > 0:
            for a, b in [(-11.49, -4.779), (-3.321, 11.49)]:
                edge(s, (a, DECK - 0.07, 11.57), (b, DECK - 0.07, 11.57))
        else:
            edge(s, (-11.49, DECK - 0.07, 11.57), (11.49, DECK - 0.07, 11.57))
        ms = series(v([(z, DECK - 0.28, r) for z in np.linspace(-x, x, 14)]))
        s.add(cube(0.025, 1), ms @ S(0.181, 0.291, 2.677), slate)
        s.add(
            cube(0.0), ms @ bar((0.0, -1.651, -1.827), (0.0, -0.181, 1.051), 0.151, 0.179), primer
        )
        s.add(cube(0.0), ms @ T(0.0, -0.693, -0.145) @ S(0.083, 1.321, 0.147), graphite)
        s.add(cube(0.087, 1), ms @ T(0.0, -0.395, 1.364) @ S(0.42, 0.143, 0.1), fogblue)
        s.add(cube(0.041, 1), ms @ T(0.0, -0.266, 1.367) @ S(0.229, 0.088, 0.08), sodium)
        for j, rho in enumerate((0.119, 0.061, 0.084)):
            z = r - 0.91 + 0.44 * j
            pos = v((-x, DECK - 0.66 - 0.14 * j, z))
            s.link(pos, pos + v((x * 2.0, 0.0, 0.0)), rho, [zinc, rust, inox][j], 14)
            s.add(
                drum(10, 0.0),
                ms
                @ T(0.0, -0.381 - 0.14 * j, z - r)
                @ Z(pi / 2)
                @ S(rho + 0.031, 0.093, rho + 0.031),
                slate,
            )
        s.under(home)


def table(s):
    h = DECK
    table_top = solid(
        [(-11.0, -10.0), (11.0, -10.0), (11.0, 10.0), (-11.0, 10.0)],
        0.43,
        [[(7.0 * sin(a), 7.0 * cos(a)) for a in np.arange(157) * tau / 157]],
    )
    s.add(table_top, T(y=h - 0.215) @ X(-pi / 2), tread)
    # Segmented protective lip, water curtain and recessed spray heads.
    for y, r, t, w, surf in [
        (-0.079, 7.297, 0.213, 0.331, graphite),
        (-0.727, 7.168, 1.273, 0.226, heatshield),
        (-1.453, 7.341, 0.227, 0.357, rust),
        (-1.589, 7.121, 0.108, 0.19, inox),
        (-1.737, 7.213, 0.167, 0.216, graphite),
    ]:
        ring(s, r, h + y, t, surf, 128, w)
    for i, angle in enumerate([pi * 0.25, pi * 0.75, -pi * 0.25, -pi * 0.75]):
        home = s.parent
        s.under(s.group(Y(angle)))
        # Four inboard outriggers per booster, all clear before lift.
        for j in (-1, 1):
            s.box((j * 0.839, h - 0.43, 7.591), (0.711, 1.287, 3.407), slate, b=0.044)
            s.box((j * 0.814, h + 0.078, 7.489), (0.616, 0.21, 3.33), heatshield, b=0.033)
            s.beam(
                (j * 0.819, h - 0.633, 7.331), (j * 0.764, h + 0.84, 5.964), 0.529, 0.317, fogblue
            )
            s.box((j * 0.767, h + 0.83, 5.898), (0.42, 0.523, 0.531), clamp, b=0.052)
            s.cyl((j * 0.767, h + 0.964, 5.862), 0.274, 0.61, zinc, Z(0.5 * pi), n=20)
            s.box((j * 0.771, h + 1.168, 5.958), (0.349, 0.247, 0.283), rubber, b=0.067)

            # Piston driven retention latch pivots downhill before lift.
            def breakaway(c, j=j):
                a = smooth(LIFT - 0.064, LIFT + 0.339, c.t)
                return T(j * 0.768, h + 0.974, 5.917) @ X(a * 1.873)

            g = s.group(breakaway)
            s.add(cube(0.044), T(0.0, 0.33, 0.047) @ S(0.253, 0.934, 0.284), oxide, g)
            s.add(cube(0.071), T(0.0, 0.761, -0.073) @ S(0.254, 0.17, 0.369), graphite, g)
            s.cyl((0.0, 0.649, 0.05), 0.13, 0.297, chrome, Z(pi / 2), n=18, parent=g)
            s.add(cube(0.021), T(j * 0.769, h + 0.181, 7.77) @ S(0.776, 0.219, 1.04), barricade)
            x = j * 1.127
            s.link((x, h + 0.184, 6.31), (x, h + 0.623, 6.876), 0.103, chrome)
            s.link((x, h + 0.453, 6.653), (x, h + 0.817, 7.215), 0.137, oxide)
            s.cyl((x, h + 0.763, 7.231), 0.153, 0.384, graphite, Z(pi / 2), n=16)
            s.add(cube(0.013), T(x, h + 0.56, 7.241) @ S(0.33, 0.31, 0.521), slate)
        s.cyl((0.0, h + 0.197, 7.877), 0.427, 0.427, graphite, n=24)
        s.cyl((0.0, h + 0.434, 7.877), 0.299, 0.117, zinc, n=21)
        s.cyl((0.0, h + 0.591, 7.877), 0.156, 0.267, amber, n=18)
        s.under(home)
    ms = radial(72, 7.091, h - 1.49)
    s.add(drum(10, 0.0), ms @ X(1.361) @ S(0.104, 0.61, 0.104), billet)
    s.add(wheel(0.616, 10), ms @ T(0.0, -0.066, -0.313) @ X(1.361) @ S(0.111, 0.11, 0.111), inox)
    s.add(drum(9, 0.0), ms @ T(0.0, -0.061, -0.341) @ X(1.361) @ S(0.083, 0.017, 0.083), unlit)
    pin(s, radial(96, 7.172, h + 0.041), 0.045, zinc, True)
    # Trussed bridge axes lie on the two banks of the trench.
    for side in (-1, 1):
        for x in (-9.336, -5.653, 0.0, 5.653, 9.336):
            z = side * 8.46
            s.box((x, 8.666, z), (0.914, 10.66, 1.449), slate, b=0.013)
            s.box((x, 8.43, z), (0.341, 10.68, 1.56), fogblue, b=0.014)
            for y in [4.127, 9.14, 12.763]:
                s.box((x, y, z), (1.591, 0.462, 2.37), graphite, b=0.044)
                s.box((x, y - 0.211, z), (1.164, 0.227, 1.96), oxide, b=0.044)
            for j in (-1, 1):
                s.beam((x, 9.24, z), (x + 1.89 * j, 13.314, z), 0.38, 0.338, fogblue)
            s.beam((x, 9.24, z), (x, 13.57, z * 1.301), 0.368, 0.47, oxide)
        for y in [4.427, 9.137, 13.137]:
            s.box((0.0, y, 8.438 * side), (21.64, 0.817, 2.556), heatshield, b=0.021)
            for sign in (-1, 1):
                s.box(
                    (0.0, y + 0.416 * sign, 8.438 * side), (21.67, 0.144, 2.649), graphite, b=0.021
                )
            s.box((0.0, y, 9.763 * side), (21.677, 0.231, 0.123), oxide, b=0.017)
        for j in range(10):
            x = -9.742 + 2.161 * j
            s.box(
                (x, 6.8, 9.617 * side),
                (2.103, 3.379, 0.174),
                graphite if j % 3 else fogblue,
                b=0.019,
            )
            s.box((x, 7.38, 9.736 * side), (1.541, 1.174, 0.069), slate, b=0.033)
            for k in range(5):
                s.box((x, 7.053 + 0.166 * k, 9.784 * side), (1.41, 0.054, 0.097), graphite, b=0.007)
        for j in range(4):
            x = side * (9.74 - 0.244 * j)
            s.link((x, 11.09, 8.61 * side), (x, 11.09, -8.61 * side), 0.133, chrome)
            s.beam((x, 10.086, 8.27 * side), (x, 13.64, -8.27 * side), 0.113, 0.113, oxide)
        # Refractory side shield and large expansion joints.
        for z in (-7.162, 7.162):
            x = side * 5.282
            s.box((x, 8.113, z), (10.534, 10.471, 0.281), tiles, b=0.007)
            s.add(
                cube(0.0),
                series(v([(a, 8.11, z * 0.977) for a in np.linspace(0, side * 10.381, 9)]))
                @ S(0.157, 10.731, 0.126),
                rust,
            )
    apron(s, 0)
    apron(s, 1)
    # Symmetric water manifolds and segmented internal skirt.
    for side in (-1, 1):
        for j in range(3):
            s.link(
                (-10.911, 12.63 - j * 0.473, 6.913 * side),
                (10.911, 12.63 - j * 0.473, 6.913 * side),
                0.157,
                nickel if j == 0 else graphite,
                n=18,
            )
            ms = series(
                [(x, 12.63 - j * 0.473, 6.913 * side) for x in np.linspace(-10.53, 10.53, 12)]
            )
            s.add(drum(14), ms @ Z(pi / 2) @ S(0.209, 0.069, 0.209), rust)
    for r, w, y, finish in [
        (6.785, 0.177, -0.663, inox),
        (6.738, 0.108, -0.977, loam),
        (6.934, 0.193, -1.827, graphite),
    ]:
        s.hoop((0.0, h + y, 0.0), r, w, finish, n=117)
    m = radial(51, 6.999, h - 0.977)
    s.add(cube(0.037, 1), m @ S(0.142, 2.13, 0.763), heatshield)
    s.add(cube(0.013), m @ T(0.0, 0.123, -0.307) @ S(0.091, 1.794, 0.23), inox)
    s.add(cube(0.064, 1), m @ T(0.0, -0.771, -0.347) @ S(0.347, 0.254, 0.19), graphite)
    s.add(cube(0.042, 1), m @ T(0.0, -0.786, -0.443) @ S(0.288, 0.16, 0.042), slate)
    s.add(cube(0.033, 1), m[::3] @ T(0.0, -0.786, -0.469) @ S(0.217, 0.093, 0.028), sodium)
    s.add(drum(10, 0.0), m @ T(0.0, -0.523, -0.431) @ X(1.411) @ S(0.031, 0.371, 0.031), chrome)
    pin(s, radial(51, 6.588, h - 0.244), 0.05, chrome)
    # Twin aprons close the sight line from the exit of the exhaust duct.
    for side in (-1, 1):
        x = 8.99 * side
        s.box((x, 13.7, 0.0), (3.47, 1.083, 14.18), heatshield, b=0.022)
        s.box((x + 0.73 * side, 13.627, 0.0), (0.719, 1.59, 14.52), oxide, b=0.043)
        s.box((x - 1.406 * side, 13.712, 0.0), (0.272, 1.711, 8.41), graphite, b=0.022)
        s.box((x, 12.97, 0.0), (3.23, 0.367, 14.671), tiles, b=0.013)
        for j in range(7):
            s.link(
                (x, 12.713, -6.5 + j * 2.08),
                (x - 1.31 * side, 12.713, -6.5 + j * 2.08),
                0.094,
                zinc,
            )


# Flame deflection flumes.
def trench(s):
    # Split the exhaust to straight, water-cooled channels aligned East-West.
    profile = [
        (0.0, 4.2),
        (0.314, 3.994),
        (1.339, 2.097),
        (2.317, 1.14),
        (3.344, 0.761),
        (6.341, 0.376),
        (16.0, 0.367),
        (23.0, 0.517),
        (28.31, 0.812),
        (31.7, 1.976),
        (33.659, 3.131),
        (34.074, 0.12),
    ]
    p = [(-x, y) for x, y in profile[::-1] if x > 0.0] + profile
    s.add(solid(p, 13.97), I, tiles)
    s.add(drum(28), T(0.0, 4.113, 0.0) @ X(pi / 2) @ S(0.167, 14.07, 0.167), heatshield)
    for sign in (-1.0, 1.0):
        s.add(
            solid(
                [
                    (-34.0, -0.21),
                    (34.0, -0.21),
                    (34.0, 4.078),
                    (31.713, 6.199),
                    (28.519, 7.23),
                    (13.47, 7.23),
                    (11.77, 9.789),
                    (-11.77, 9.789),
                    (-13.47, 7.23),
                    (-28.519, 7.23),
                    (-31.71, 6.19),
                    (-34.0, 4.078),
                ],
                1.814,
            ),
            T(z=sign * 7.921),
            pads,
        )
        s.box((0.0, 1.992, sign * 10.183), (26.871, 4.113, 6.067), hardstand, b=0.019)
        s.box((0.0, 3.681, sign * 10.238), (27.11, 0.476, 6.12), pads, b=0.034)
        s.box((0.0, 3.441, sign * 10.511), (27.096, 0.143, 5.91), oxide, b=0.019)
        for side in (-1.0, 1.0):
            p = v([(side * x, 3.161, sign * 8.944) for x in np.linspace(13.461, 29.882, 8)])
            s.add(cube(0.019, 1), series(p) @ S(0.931, 6.313, 1.963), hardstand)
            for x in np.arange(14.0, 29.0, 2.0):
                s.box((side * x, 4.123, sign * 7.141), (1.967, 6.013, 0.487), tiles, b=0.007)
            s.link(
                (side * 8.1, 7.164, sign * 7.128),
                (side * 29.514, 7.164, sign * 7.128),
                0.189,
                graphite,
            )
            s.link(
                (side * 8.1, 7.681, sign * 7.759),
                (side * 29.524, 7.681, sign * 7.759),
                0.137,
                nickel,
            )
            s.add(
                drum(11),
                series(p + v([0.0, 4.517, -sign * 1.181])) @ Z(pi / 2) @ S(0.201, 0.067, 0.201),
                rust,
            )
            edge(
                s,
                (side * 12.297, 7.241, sign * 8.513),
                (side * 28.231, 7.241, sign * 8.513),
                safety,
            )
            s.add(
                cube(0.024, 1),
                series(p + v((0.0, 2.822, 0.921 * sign))) @ S(1.212, 0.39, 0.148),
                barricade,
            )
        for j in range(5):
            s.link(
                (-24.1 + j * 0.21, 0.871 + 0.33 * j, 9.93 * sign),
                (-12.1, 0.871 + 0.33 * j, 9.93 * sign),
                0.127,
                [marine, nickel, cream, rust, chrome][j],
                14,
            )
            s.cyl(
                (-24.1 + j * 0.21, 0.871 + 0.33 * j, 9.93 * sign),
                0.174,
                0.253,
                safety,
                Z(pi / 2),
                n=18,
            )
    # Access to lower side of table and its protection screens.
    for sign in (-1.0, 1.0):
        steps(s, (13.937 * sign, 0.0, 10.577), 4.141, -0.5 * pi * sign, 4.813)
        steps(s, (-4.0, 4.069, 12.693 * sign), 5.061, pi, 5.443)
        s.box((-10.096, 8.981, 12.723 * sign), (1.666, 0.23, 1.887), tread, b=0.022)
        steps(s, (-10.217, 9.123, 12.729 * sign), 5.47, 0.0, 6.141)
        s.box((-4.0, 14.461, 12.093 * sign), (1.623, 0.233, 1.621), tread, b=0.024)
        s.beam((-10.157, 3.69, 12.773 * sign), (-10.157, 9.041, 12.773 * sign), 0.289, 0.321, oxide)
        for x in (-8.0, 0.0, 7.724):
            s.box((x, 2.041, 13.251 * sign), (2.783, 3.661, 0.187), slate, b=0.01)
            s.box((x, 2.034, 13.358 * sign), (2.435, 3.541, 0.053), fogblue, b=0.013)
            s.box((x, 3.713, 13.541 * sign), (2.551, 0.099, 0.457), safety, b=0.023)
            s.add(
                cube(0.027, 1),
                series([(x, y, 13.39 * sign) for y in np.arange(0.21, 3.49, 0.117)])
                @ S(2.443, 0.083, 0.061),
                graphite,
            )
            for k in (-1, 1):
                s.box(
                    (x + k * 1.433, 1.63, 13.491 * sign), (0.177, 3.11, 0.237), barricade, b=0.011
                )
                s.box((x + k * 1.453, 3.621, 13.488 * sign), (0.17, 0.18, 0.143), amber, b=0.067)


def steps(s, start, height, angle, run, w=1.177, frame=oxide):
    """Stair flights. In local coordinates +X is the high end."""
    old = s.parent
    s.under(s.group(T(start) @ Y(angle)))
    n = ceil(height / 0.23)
    span = np.linspace((0.0, 0.0, 0.0), (run, height, 0.0), n + 1)
    s.add(cube(0.009, 1), series(span) @ S(1.072 * run / n, 0.064, w), tread)
    for side in (-1.0, 1.0):
        z = 0.477 * w * side
        s.beam((0.0, -0.093, z), (run, height - 0.093, z), 0.191, 0.103, frame)
        edge(s, (0.0, 0.0, z), (run, height, z), spacing=1.41, foot=False)
    s.under(old)


def flash(s):
    """Two pyrotechnic hydrogen burn-off igniters below the main exit,
    then a shower of drops from the water manifold."""
    from embers import spray

    for i, side in enumerate((-1.0, 1.0)):
        m = T(side * 5.274, 12.891, -0.433)
        s.add(cube(0.021), m @ T(side * 0.674, 0.14, 0.0) @ S(1.981, 0.344, 0.281), heatshield)
        s.add(cube(0.015), m @ T(side * 0.61, 0.289, 0.0) @ S(1.941, 0.11, 0.364), graphite)
        s.add(drum(20), m @ Z(-side * 0.374) @ S(0.124, 0.566, 0.124), heatshield)
        e = v([4.431 * side, 13.141, -0.427])
        s.add(drum(18), bar(e, v([side * 5.601, 12.773, -0.427]), 0.116), rust)
        s.add(wheel(0.657, 22), T(e) @ Z(1.266 * side) @ S(0.187, 0.161, 0.187), chrome)
        spray(
            s,
            1457,
            at=BURN - 0.231 + 0.033 * i,
            pos=e,
            spread=(0.081, 0.067, 0.073),
            vel=(-side * 16.43, 4.51, 0.91),
            variation=(4.24, 2.81, 2.69),
            g=(0.0, -13.0, 0.11),
            color=(9.116, 3.781, 0.671),
            r=0.00761,
            life=0.35,
            mode=1,
            span=0.43,
            seed=445 + i,
        )
    rng = np.random.default_rng(907)
    for k in range(42):
        t = k * tau / 42.0
        axis = v((sin(t), 0.0, cos(t)))
        pos = axis * 6.603 + v((0.0, 13.369, 0.0))
        spray(
            s,
            76,
            at=BURN + 0.261 + rng.uniform(-0.041, 0.041),
            pos=pos,
            spread=(0.09, 0.065, 0.09),
            vel=axis * -4.811 + v((0.0, -5.411, 0.0)),
            variation=(1.34, 0.83, 1.31),
            g=(0.0, -16.0, 0.0),
            color=(0.56, 0.631, 0.76),
            r=0.00717,
            life=0.712,
            mode=1,
            span=1.99,
            seed=464 + k,
        )
