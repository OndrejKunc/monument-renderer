"""Independent fittings for the locomotive, tender and passenger stock."""

from runninggear import *
from seal import star
from typefoundry import raised_type


def field(s, ms, r=0.023, skin=black, n=9):
    s.add(ball(n, n // 2 + 1), v(ms) @ S(r, r, r * 0.638), skin)


def row(xx, y, z):
    return v([T(x, y, z) for x in xx])


def roundpipe(s, points, r, skin):
    from scipy.interpolate import CubicSpline

    a = v(points)
    d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(a, axis=0), axis=1))]
    a = CubicSpline(d, a, bc_type="natural")(np.linspace(0, d[-1], len(points) * 4))
    s.pipe(a, r, skin, 11)


def cooling(s):
    # Twin sand lines, superheater collectors and oil delivery tubing.
    pipe = inst.rub
    for x in driver_axles:
        for i in [0, 1]:
            z = 0.574 + 0.052 * i
            roundpipe(
                s,
                [
                    (x - 0.093, 1.707, z),
                    (x + 0.577, 1.635, z),
                    (x + 0.892, 1.193, z),
                    (x + 0.875, 0.621, z),
                    (x + 0.664, 0.25, z),
                    (x + 0.573, 0.084, z + 0.071),
                ],
                0.021,
                pipe if i else carbon,
            )
        # Axle box and stacked equalizer springs. All behind the spokes.
        s.box((x, 0.978, 0.565), (0.523, 0.721, 0.147), ash, 0.064)
        s.cyl((x, SR, 0.618), 0.237, 0.093, oil, X(pi / 2), n=34)
        for j in range(6):
            w = 0.683 - 0.057 * j
            s.pipe(
                [(x + t, 1.472 + 0.027 * j - 0.231 * t * t, 0.561) for t in np.linspace(-w, w, 13)],
                0.024,
                black,
                7,
            )
        for dx in (-0.583, 0.0, 0.583):
            s.box((x + dx, 1.487, 0.572), (0.059, 0.294, 0.13), dull, 0.041)
    for x0, r in ((-4.362, 0.596), (4.472, 0.489), (6.118, 0.489)):
        s.cyl((x0, r, 0.379), 0.109, 0.955, black, X(pi / 2), n=19)
        s.box((x0, r + 0.237, 0.552), (0.437, 0.642, 0.259), black, 0.106)
    s.box((0.0, 1.247, 0.479), (11.78, 0.531, 0.278), carbon, 0.069)
    s.box((0.7, 1.827, 0.581), (11.98, 0.166, 0.216), black, 0.033)
    for y in (1.123, 1.437, 1.837):
        field(s, row(np.arange(-5.0, 6.2, 0.227), y, 0.625), 0.024, dull)
    s.box((0.133, 1.872, 0.715), (7.667, 0.079, 0.13), ash, 0.032)
    # Coupling the sand valves, injector, vacuum pipe and silencer.
    x = 5.28
    for y, r, t in [(1.449, 0.04, 0.89), (1.532, 0.051, 0.837), (1.097, 0.081, 0.906)]:
        s.cyl((4.579, y, t), r, 4.421, oil, Z(pi / 2), n=16)
    roundpipe(
        s,
        [
            (6.874, 1.472, 1.238),
            (6.098, 1.462, 1.211),
            (5.911, 1.341, 1.22),
            (5.825, 1.242, 1.335),
            (5.533, 1.104, 1.464),
            (5.451, 1.017, 1.479),
            (5.391, 0.865, 1.431),
            (5.248, 0.674, 1.329),
            (5.193, 0.523, 1.153),
        ],
        0.017,
        thin,
    )
    for x in (4.981, 5.51):
        s.cyl((x, 0.625, 1.147), 0.039, 0.212, bronze, n=14)
        s.cyl((x, 0.561, 1.147), 0.063, 0.061, dull, n=9)
        s.cyl((x, 0.494, 1.147), 0.047, 0.119, black, n=14)
    s.link((4.832, 0.485, 1.154), (5.697, 0.485, 1.154), 0.023, oil, 13)
    for x in np.linspace(4.843, 5.671, 5):
        s.cyl((x - 0.027, 1.43, 1.031), 0.038, 0.232, carbon, Z(pi / 2), n=13)
    for i in (-1, 1):
        field(s, row(np.linspace(4.891, 5.587, 8), 1.008 + i * 0.214, 1.397), 0.014, dull)
    s.add(rim(0.039, 62, 7), T(5.932, SR, 1.053) @ Z(pi / 2) @ S(0.214), inst.sheen)
    for r, h, k, skin in [
        (0.133, 0.051, 5.953, dull),
        (0.117, 0.044, 5.982, oil),
        (0.079, 0.067, 5.993, inst.steelblue),
        (0.041, 0.054, 6.033, black),
    ]:
        s.cyl((k, SR, 1.053), r, h, skin, Z(pi / 2), n=16)
    # Running plate, stay, leaf and footplate brackets.
    for x in [-3.033, -1.053, 1.059, 3.151]:
        z = 0.861
        s.box((x, 1.854, z), (0.271, 0.17, 0.412), green, 0.041)
        s.box((x, 1.897, z), (0.314, 0.044, 0.466), carbon, 0.041)
        s.box((x, 1.759, z), (0.23, 0.05, 0.391), oil, 0.041)
        field(s, [T(x + j * 0.069, 1.851, 1.073) for j in [-1, 0, 1]], 0.017, dull)
    for x in [-3.211, -1.61, 0.241, 1.576, 3.99]:
        s.box((x, 2.473, 0.919), (0.033, 0.073, 0.397), deep, 0.079)
        for d in (0.0, 0.058):
            s.cyl((x + 0.073 * d, 2.485 + d, 1.127), 0.024, 0.119, oil, Z(pi / 2), n=11)
    for j in [0, 1]:
        z = 1.127 + j * 0.016
        roundpipe(
            s,
            [
                (-3.59, 2.424 + 0.061 * j, 1.227),
                (-2.848, 2.481 + 0.061 * j, z),
                (0.188, 2.476 + 0.061 * j, z),
                (3.768, 2.481 + 0.061 * j, z),
                (4.199, 2.452 + 0.061 * j, z),
                (4.563, 2.241 + 0.088 * j, 1.114),
                (4.761, 2.083 + 0.093 * j, 1.035),
                (4.816, 1.78, 1.033),
            ],
            0.016,
            black if j else inst.rub,
        )
    roundpipe(
        s,
        [
            (0.315, 3.916, 0.302),
            (0.221, 3.857, 0.513),
            (0.15, 3.634, 0.726),
            (0.174, 3.309, 0.896),
            (-0.249, 3.039, 0.954),
            (-1.532, 2.986, 0.951),
            (-2.497, 3.117, 0.962),
            (-3.476, 3.028, 0.987),
        ],
        0.019,
        inst.rub,
    )
    for i, x in enumerate([(-2.51, -1.93), (-1.31, -0.741), (2.084, 2.883), (3.773, 4.0)]):
        for t in x:
            s.cyl((t, 2.813, 1.086), 0.047, 0.072, thin, Z(pi / 2), n=12)
    # Cab steps, glazed opening, pressure instrument, rain gutter.
    s.box(
        (-4.674, 3.194, 1.211),
        (1.056, 1.039, 0.021),
        mat("172024", 0.673, 0.168, 0.0, 0.111),
        0.051,
    )
    for x in (-5.146, -4.705, -4.267):
        s.box((x, 3.185, 1.235), (0.039, 1.086, 0.041), deep, 0.071)
        s.box((x, 3.17, 1.261), (0.011, 1.031, 0.014), thin, 0.071)
    for y in (2.724, 3.33, 3.681):
        s.box((-4.674, y, 1.226), (0.952, 0.046, 0.039), green, 0.063)
    for y in (1.748, 1.814, 2.44, 2.504):
        s.box((-4.411, y, 1.246), (2.113, 0.019, 0.016), thin, 0.021)
    for y in (1.915, 2.205):
        field(s, row([-4.857, -4.032], y, 1.335), 0.013, inst.sheen)
    for x in (-5.451, -3.499):
        field(s, [T(x, y, 1.259) for y in np.linspace(1.718, 3.624, 14)], 0.017, inst.gunmetal)
    s.cyl((-4.516, 3.798, 1.382), 0.037, 2.623, deep, Z(pi / 2), n=17)
    for x in (-5.562, -4.996):
        s.box((x, 0.996, 1.24), (0.078, 1.359, 0.108), black, 0.054)
        s.cyl((x, 2.337, 1.338), 0.026, 1.369, dull, n=11)
        for y in (1.743, 3.001):
            s.cyl((x, y, 1.26), 0.035, 0.199, oil, X(pi / 2), n=13)
    for y in (0.481, 0.834, 1.181, 1.545):
        s.box((-5.337, y, 1.246), (0.761, 0.044, 0.389), oil, 0.039)
        bars = row(np.linspace(-5.677, -5.0, 12), y + 0.019, 1.246)
        s.add(cube(0.063, 1), bars @ S(0.016, 0.039, 0.384), hub)
    s.box((-4.883, 1.282, 0.923), (1.183, 0.471, 0.384), black, 0.047)
    s.box((-4.883, 0.989, 0.923), (1.169, 0.138, 0.419), dull, 0.078)
    s.cyl((-4.113, 2.75, 0.71), 0.257, 0.489, black, n=27)
    for y in (2.682, 2.744, 2.809):
        s.cyl((-4.113, y, 0.71), 0.258, 0.033, thin, n=22)
    s.hoop((-3.701, 3.143, 0.584), 0.209, 0.027, claret, Y(pi / 2) @ X(pi / 2), n=24)


def fittings(s):
    pivot = s.parent
    for k in (-1.0, 1.0):
        s.under(s.group(S(1.0, 1.0, k), pivot))
        cooling(s)
    s.under(pivot)
    nose = T(6.822, 2.761, 0.0) @ Y(pi / 2)
    s.under(s.group(nose))
    # Hinged front door, dogs, separate spring plungers and cotter pins.
    clips = v(
        [
            Z(a) @ T(x=0.916, z=0.121)
            for a in [-2.27, -1.81, -1.354, -0.812, -0.376, 0.019, 0.516, 0.908, 1.38, 1.827, 2.29]
        ]
    )
    s.add(cube(0.133), clips @ T(x=-0.011) @ S(0.197, 0.077, 0.081), dull)
    s.add(drum(16, 0.029), clips @ T(z=0.027) @ X(pi / 2) @ S(0.052, 0.109, 0.052), black)
    inst.strain(s, clips @ T(z=0.063) @ X(pi / 2), 0.034, 4, oil)
    raised_type(s, "103", (0.0, 0.649, 0.237), 0.351, 0.026, inst.bright)
    inst.panhead(s, v([T(x, 0.651, 0.225) @ S(0.021) for x in (-0.243, 0.243)]))
    inst.edge(s, 0.912, 0.012, 0.097, inst.sheen, 102)
    s.cyl((-0.742, 0.0, 0.19), 0.041, 1.118, oil, n=19)
    for h in (0.359, 0.448, -0.344, -0.442):
        s.cyl((-0.742, h, 0.19), 0.063, 0.077, hub, n=17)
    s.cyl((0.0, 0.0, 0.307), 0.089, 0.061, dull, X(pi / 2), n=13)
    s.cyl((0.0, 0.0, 0.334), 0.067, 0.096, thin, X(pi / 2), n=8)
    s.under(pivot)
    # Steps, external pipes and metalwork around the buffer beam.
    for k in (-1.0, 1.0):
        p = T(7.197, 1.128, k * 0.936) @ Y(pi / 2)
        s.add(cube(0.083), p @ S(0.331, 0.373, 0.046), oil)
        for j in range(6):
            s.add(
                drum(27, 0.023),
                p @ T(z=0.044 + j * 0.017) @ X(pi / 2) @ S(0.151, 0.014, 0.151),
                dull,
            )
        s.add(drum(56, 0.016), p @ T(z=0.449) @ X(pi / 2) @ S(0.223, 0.024, 0.223), carbon)
        s.add(rim(0.061, 48, 7), p @ T(z=0.442) @ X(pi / 2) @ S(0.241), hub)
        inst.strain(
            s,
            v([p @ T(x, y, 0.031) @ X(pi / 2) for x in (-0.139, 0.139) for y in (-0.149, 0.149)]),
            0.031,
            3,
            dull,
        )
        bracket = T(7.174, 1.818, 1.05 * k) @ Y(pi / 2)
        s.add(cube(0.033), bracket @ T(y=-0.289) @ S(0.395, 0.181, 0.137), carbon)
        s.add(cube(0.054), bracket @ T(y=-0.212) @ S(0.436, 0.053, 0.281), oil)
        s.add(rim(0.071, 58, 8), bracket @ T(y=0.066, z=0.178) @ X(pi / 2) @ S(0.132), hub)
        s.add(rim(0.046, 43, 8), bracket @ T(y=0.066, z=0.183) @ X(pi / 2) @ S(0.114), thin)
        s.add(
            drum(58, 0.031),
            bracket @ T(y=0.066, z=0.18) @ X(pi / 2) @ S(0.087, 0.007, 0.087),
            lit("ffeab4", 25.0),
        )
        for t in [-0.062, 0.0, 0.062]:
            s.add(cube(0.03), bracket @ T(t, 0.066, 0.192) @ S(0.007, 0.207, 0.007), black)
        roundpipe(
            s,
            [
                (7.137, 1.413, 0.547 * k),
                (7.036, 1.583, 0.553 * k),
                (6.942, 1.809, 0.624 * k),
                (6.861, 2.018, 0.711 * k),
                (6.799, 2.351, 0.954 * k),
                (6.731, 2.717, 1.099 * k),
                (6.501, 2.813, 1.087 * k),
                (6.237, 2.813, 1.087 * k),
            ],
            0.028,
            oil,
        )
        s.pipe(
            [
                (6.547, 1.734, k * 1.249),
                (6.564, 2.317, k * 1.251),
                (6.533, 2.422, k * 1.252),
                (6.467, 2.44, k * 1.246),
                (6.301, 2.44, k * 1.241),
                (6.234, 2.353, k * 1.234),
                (6.215, 1.713, k * 1.219),
            ],
            0.017,
            dull,
            10,
        )
        field(s, row(np.linspace(3.802, 6.951, 23), 1.587, k * 1.307), 0.024, dull)
        for x in [4.091, 4.867, 5.746, 6.539]:
            s.box((x, 1.712, k * 1.173), (0.136, 0.071, 0.272), oil, 0.089)
        s.box((7.173, 1.16, k * 1.336), (0.053, 0.277, 0.051), dull, 0.061)
    # Separate short whistle, dome rim with stay bolts, smoke deflector lip.
    for x, r, y in [(5.822, 0.411, 3.747), (0.416, 0.487, 3.693)]:
        m = v([T(x, y, 0.0) @ Y(a) @ T(z=r) for a in np.linspace(0.0, tau, 22, endpoint=False)])
        s.add(drum(7, 0.038), m @ S(0.019, 0.071, 0.019), oil)
        s.add(rim(0.039, 63, 8), T(x, y, 0.0) @ S(r * 1.042), black)
    for x in (-1.837, -1.723):
        for r, y, l, k in [
            (0.031, 3.791, 0.359, oil),
            (0.048, 3.818, 0.117, thin),
            (0.074, 3.95, 0.148, dull),
            (0.083, 4.021, 0.038, thin),
        ]:
            s.cyl((x, y, 0.0), r, l, k, n=21)
    for y in (4.171, 4.237, 4.327):
        s.hoop((5.822, y, 0.0), 0.372 if y < 4.2 else 0.399, 0.015, oil, n=54)
    s.under(pivot)


def gallery(s, tender):
    a = 3.41 if tender else 8.485
    mid = 1.887 if tender else 6.086
    # Bellows and couplers bridge the gap between adjacent carriages.
    for k in (-1, 1):
        for sign in (-1, 1):
            s.cyl((k * (a + 0.159), 0.998, sign * 0.937), 0.083, 0.372, black, Z(pi / 2), n=11)
            s.cyl((k * (a + 0.356), 0.998, sign * 0.937), 0.134, 0.063, oil, Z(pi / 2), n=14)
        s.box((k * (a + 0.212), 0.938, 0.0), (0.512, 0.119, 0.201), oil, 0.044)
        if not tender:
            s.box((k * (a + 0.169), 2.438, 0.0), (0.542, 2.184, 1.131), black, 0.083)
            rows = row(k * (a + np.arange(5) * 0.081), 2.441, 0.0)
            s.add(cube(0.061, 1), rows @ S(0.044, 2.251, 1.256), ash)
            s.box((k * (a + 0.139), 1.31, 0.0), (0.614, 0.131, 1.232), oil)
        s.box((0.0, 0.782, k * 0.971), (2 * mid + 0.922, 0.144, 0.146), black)
        s.box((0.0, 0.809, k * 0.698), (2 * mid - 3.1, 0.542, 0.478), black)
        for t in (mid, -mid):
            s.box((t, 0.712, k * 1.042), (2.931, 0.184, 0.236), carbon)
            s.box((t, 0.548, k * 1.062), (1.541, 0.132, 0.231), oil)
            for x in (t - 0.531, t + 0.531):
                m = v([T(x, 0.491 + j * 0.058, 1.076 * k) for j in range(7)])
                s.add(drum(11, 0.0), m @ S(0.129, 0.034, 0.137), dull)
        if tender:
            for y in (1.491, 1.614, 2.962, 3.126, 3.478):
                field(s, row(np.linspace(-3.24, 3.241, 36), y, k * 1.377), 0.014, dull)
            for x in (-3.19, -2.841, 2.649, 3.19):
                field(
                    s, [T(x, y, k * 1.374) for y in np.linspace(1.48, 3.44, 12)], 0.013, inst.sheen
                )
            # Twelve small brass stars on the tender. All have vertical points.
            s.add(rim(0.014, 56, 7), T(y=2.374, z=1.369 * k) @ X(pi / 2.0) @ S(0.547), bronze)
            m = v(
                [
                    T(0.427 * sin(t), 2.374 + 0.427 * cos(t), 1.381 * k)
                    for t in np.arange(12) * pi / 6.0
                ]
            )
            s.add(star(), m @ S(0.081, 0.081, 0.063), inst.brass)
            for x in (-2.534, 2.534):
                for i in range(4):
                    s.box((x, 2.266 + i * 0.089, 1.368 * k), (0.773, 0.026, 0.067), dull, 0.076)
            s.box((-3.319, 3.307, 0.0), (0.099, 0.581, 2.546), deep)
        else:
            for x in (-7.491, 0.0, 7.421):
                s.box((x, 1.127, 1.344 * k), (1.293, 0.084, 0.144), oil)
                s.box((x, 1.851, k * 1.434), (0.212, 0.047, 0.054), thin)
                s.box((x + 0.48, 2.141, k * 1.444), (0.067, 0.941, 0.044), dull)
    if not tender:
        x = np.linspace(-7.687, 7.687, 12)
        ms = row(x, 4.036, 0.0)
        s.add(drum(12), ms @ S(0.101, 0.137, 0.101), ash)
        s.add(drum(14), ms @ T(y=0.066) @ S(0.169, 0.071, 0.169), oil)
        for t in (-1.0, 1.0):
            s.add(cube(0.079, 1), ms @ T(z=0.792 * t, y=-0.119) @ S(0.049, 0.163, 0.986), black)
    else:
        rng = np.random.default_rng(413)
        x, z = rng.uniform([-3.12, -1.147], [3.1, 1.136], (666, 2)).T
        y = 3.25 + (0.576 - 0.035 * x * x - 0.254 * z * z) * rng.uniform(0.677, 1.0, len(x))
        ms = series(np.c_[x, y, z], rng.uniform(0.093, 0.283, len(x)), rng.random(len(x)) * pi)
        for k in range(6):
            s.add(inst.clinker(k), ms[k::6], mat("171517", 0.293, 0.388, 0.0, 0.371, 243))
