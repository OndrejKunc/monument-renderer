"""The backhead. Blued-steel Bourdon instrument, sprung relief valve and draught gear."""

from works import *
from typefoundry import incise

glazed = mat("efe4c9", 0.041, 0.435, 0.009, 0.038, 241)
stove = mat("171719", 0.739, 0.469, 0.003, 0.43, 243)
scale = mat("252529", 0.667, 0.508, 0.0, 0.349, 243)
cast = mat("373638", 0.754, 0.514, 0.0, 0.31, 243)
brunswick = mat("233d38", 0.523, 0.422, 0.0, 0.45, 243)
ink = mat("111416", 0.034, 0.353, 0.0, 0.083)
cherry = mat("a50f0a", 0.046, 0.367, 0.0, 0.149)
wine = mat("6a100b", 0.147, 0.54, 0.0, 0.116, 243)
rivet = mat("33353c", 0.821, 0.371, 0.0, 0.153, 240)
lignum = mat("261412", 0.15, 0.502, 0.0, 0.51, 232)
gunmetal = mat("363d43", 0.912, 0.357, 0.0, 0.284, 242)
sheen = mat("918578", 0.91, 0.261, 0.0, 0.137, 240)
brass = mat("d6a461", 0.888, 0.304, 0.0, 0.164, 240)
bezel = mat("e4ac59", 0.893, 0.297, 0.0, 0.123, 240, 1)
bright = mat("ebd09b", 0.913, 0.164, 0.0, 0.158, 240)
alloy = mat("a97133", 0.857, 0.322, 0.0, 0.183, 242)
rub = mat("965b29", 0.843, 0.412, 0.0, 0.274, 242)
pink = mat("ae542d", 0.921, 0.318, 0.0, 0.318, 242)
stainless = mat("bfc4bf", 0.884, 0.198, 0.0, 0.143, 240)
blued = mat("071c2a", 0.81, 0.232, 0.0, 0.083, 240)
jet = mat("09111a", 0.623, 0.312, 0.0, 0.141, 240)
ironblack = mat("191d20", 0.796, 0.312, 0.0, 0.173, 240)
rimmed = mat("46403b", 0.821, 0.339, 0.0, 0.363, 240)
steelblue = mat("536471", 0.817, 0.261, 0.0, 0.123, 242)
wetsteel = mat("737c83", 0.87, 0.276, 0.0, 0.193, 242, 1)
wetbrass = mat("d29b4d", 0.904, 0.289, 0.0, 0.362, 242, 1)
sealred = mat("792d1a", 0.403, 0.617, 0.0, 0.413, 243)


def array(n, x=0.0, y=0.0, z=0.0, phase=0.0):
    return v([Z(tau * (i + phase) / n) @ T(x, y, z) for i in range(n)])


def tube(s, r, w, z, d, f, n=172):
    s.add(wheel(1.0 - w / r, n), T(z=z) @ X(pi / 2) @ S(r, d, r), f)


def edge(s, r, w, z, f, n=172):
    s.add(rim(w / r, n, 9), T(z=z) @ X(pi / 2) @ S(r), f)


def disc(s, r, z, d, f, n=144):
    s.add(drum(n, 0.023), T(z=z) @ X(pi / 2) @ S(r, d, r), f)


def panhead(s, mats, finish=brass):
    """Screw axis +Z. Individual driver slots run in the actual head plane."""
    ls = v(mats)
    s.add(
        lathe(
            [
                (0.0, -0.314),
                (0.94, -0.314),
                (1.0, -0.227),
                (0.956, 0.174),
                (0.811, 0.284),
                (0.591, 0.366),
                (0.354, 0.408),
                (0.0, 0.413),
            ],
            24,
        ),
        ls @ X(pi / 2),
        finish,
    )
    s.add(cube(0.064, 1), ls @ T(z=0.367) @ S(1.423, 0.172, 0.143), jet)
    s.add(rim(0.113, 32, 8), ls @ T(z=-0.236) @ X(pi / 2) @ S(1.096), gunmetal)


def threaded(s, mats, width=0.018, turns=7, length=0.046, skin=sheen):
    """Sweep a rounded 60-degree thread up a spindle in +Y."""
    u = np.linspace(0, 1, turns * 21)
    a = tau * turns * u
    r = length / turns * 0.359
    helix = ribbon(np.c_[width * np.cos(a), length * u, -width * np.sin(a)], r, 6)
    s.add(helix, mats, skin)
    s.add(drum(21), v(mats) @ T(y=length * 0.5) @ S(width * 0.947, length, width * 0.947), skin)


def strain(s, mats, width=0.027, turns=4, skin=steelblue):
    """Forged nut + washer on an up-facing stud."""
    mm = v(mats) @ S(width)
    s.add(drum(22, 0.056), mm @ T(y=0.117) @ S(1.374, 0.234, 1.374), gunmetal)
    s.add(drum(6, 0.087), mm @ T(y=0.701) @ S(1.085, 0.924, 1.085), skin)
    s.add(wheel(0.722, 24), mm @ T(y=1.167) @ S(0.639, 0.031, 0.639), rivet)
    threaded(s, mm @ T(y=0.92), 0.483, turns, 1.015, skin)
    s.add(drum(18, 0.147), mm @ T(y=1.946) @ S(0.474, 0.154, 0.474), skin)


def bronze_pipes(s, m, verticals, girth=1.0):
    """Expansion glands, hexagonal shoulders and standoff clips behind the fittings."""
    parent = s.parent
    s.under(s.group(m))
    for j, (x, z) in enumerate(verticals):
        r = girth * (0.062 if j % 3 != 1 else 0.043)
        s.cyl((x, 0.0, z), r, 4.417, pink if j % 3 != 1 else alloy, n=32)
        for y in (-0.71 + 0.143 * (j % 3), 0.473 + 0.167 * cos(0.91 * j)):
            mt = T(x, y, z)
            h = lathe(
                [
                    (1.0, -1.393),
                    (1.22, -1.23),
                    (1.22, -0.82),
                    (1.43, -0.77),
                    (1.43, -0.57),
                    (1.21, -0.51),
                    (1.127, -0.12),
                    (1.51, -0.08),
                    (1.53, 0.1),
                    (1.041, 0.126),
                    (1.198, 0.871),
                    (1.353, 0.977),
                    (1.261, 1.118),
                    (1.0, 1.243),
                ],
                24,
            )
            s.add(h, mt @ S(r), alloy)
            s.add(drum(8, 0.085), mt @ T(y=0.631 * r) @ S(1.54 * r, 0.89 * r, 1.54 * r), brass)
            s.add(rim(0.092, 22, 6), mt @ T(y=1.09 * r) @ S(1.21 * r), sheen)
            s.add(rim(0.079, 22, 6), mt @ T(y=-0.43 * r) @ S(1.214 * r), stove)
        s.box((x, 0.093, z - 0.064), (0.071, 0.061, 0.118), gunmetal)
        s.add(drum(24, 0.09), T(x, 0.093, z) @ S(r * 1.082, 0.041, r * 1.082), stove)
        s.add(
            drum(6, 0.014), T(x, 0.093, z + r * 1.091) @ X(pi / 2) @ S(0.013, 0.016, 0.013), sheen
        )
    s.under(parent)


def backboard(s):
    # A true back extending beyond the first frame and a cast circular seat.
    s.box((0.0, 0.0, -0.773), (19.0, 6.11, 0.276), brunswick, 0.06)
    disc(s, 0.641, -0.465, 0.326, ironblack)
    tube(s, 0.651, 0.044, -0.361, 0.113, cast)
    disc(s, 0.677, -0.523, 0.146, cast)
    strain(s, array(14, y=0.654, z=-0.445, phase=0.5) @ X(pi / 2), 0.019, 3, rivet)
    for k in (-1, 1):
        m = T(k * 0.813, 0.0, -0.284)
        bronze_pipes(
            s,
            m,
            [(0.0, 0.0), (k * 0.19, 0.0), (k * 0.36, 0.0), (k * 0.59, -0.121), (k * 0.789, 0.04)],
        )
        s.box((0.0, 0.842 * k, -0.546), (3.817, 0.082, 0.062), ironblack)
        if k == 1:
            rivets(s, T(0.0, 0.0, -0.595), 0.748, 38, 0.016, sheen)
        mt = T(k * 0.785, -0.279, -0.137)
        s.add(wheel(0.817, 54), mt @ X(pi / 2) @ S(0.133, 0.026, 0.133), wine)
        s.add(rim(0.089, 64, 9), mt @ X(pi / 2) @ S(0.128), wine)
        for j in range(5):
            s.add(cube(0.061, 1), mt @ Z(tau * j / 5.0) @ T(y=0.061) @ S(0.023, 0.126, 0.024), wine)
        s.add(drum(12), mt @ X(pi / 2) @ S(0.043, 0.131, 0.043), brass)
        strain(s, mt @ T(z=0.066) @ X(pi / 2), 0.02, 4, ironblack)
        s.add(drum(12), mt @ T(z=-0.123) @ X(pi / 2) @ S(0.036, 0.246, 0.036), rub)
    # Steam connection screwed into the underside.
    s.add(
        lathe(
            [
                (0.119, -1.22),
                (0.109, -1.193),
                (0.073, -1.162),
                (0.069, -0.944),
                (0.089, -0.902),
                (0.127, -0.876),
                (0.132, -0.852),
                (0.119, -0.713),
                (0.139, -0.702),
                (0.139, -0.663),
                (0.091, -0.607),
                (0.087, -0.517),
            ],
            48,
        ),
        T(z=-0.068),
        rub,
    )
    s.add(drum(6, 0.074), T(0.0, -0.814, -0.068) @ S(0.159, 0.102, 0.159), brass)
    threaded(s, T(0, -0.99, -0.068), 0.081, 9, 0.134, alloy)
    for y in (-0.693, -0.873):
        s.cyl((0.0, y, -0.068), 0.147, 0.019, sheen)


def case(s):
    profile = [
        (0.0, -0.322),
        (0.513, -0.322),
        (0.551, -0.307),
        (0.611, -0.273),
        (0.624, -0.266),
        (0.631, -0.23),
        (0.604, -0.213),
        (0.603, -0.21),
        (0.612, -0.204),
        (0.612, -0.038),
        (0.636, -0.031),
        (0.637, -0.017),
        (0.647, -0.013),
        (0.648, 0.036),
        (0.636, 0.063),
        (0.591, 0.063),
        (0.538, 0.028),
        (0.0, 0.028),
    ]
    s.add(lathe(profile, 224), X(pi / 2), stove)
    for r, w, z, col in [
        (0.616, 0.008, -0.23, sheen),
        (0.613, 0.003, -0.193, gunmetal),
        (0.616, 0.004, -0.051, gunmetal),
        (0.639, 0.007, -0.009, rivet),
        (0.638, 0.011, 0.036, bezel),
        (0.612, 0.003, 0.077, ironblack),
        (0.613, 0.005, 0.089, brass),
        (0.611, 0.002, 0.111, rub),
    ]:
        edge(s, r, w, z, col)
    # Spun brass rim and the rubber crystal seat.
    collar = [
        (0.524, 0.043),
        (0.594, 0.039),
        (0.614, 0.07),
        (0.617, 0.081),
        (0.616, 0.087),
        (0.609, 0.093),
        (0.606, 0.116),
        (0.603, 0.123),
        (0.606, 0.127),
        (0.605, 0.184),
        (0.613, 0.194),
        (0.612, 0.207),
        (0.601, 0.217),
        (0.58, 0.223),
        (0.563, 0.224),
        (0.547, 0.215),
        (0.538, 0.204),
        (0.533, 0.188),
        (0.529, 0.089),
        (0.524, 0.081),
        (0.524, 0.043),
    ]
    s.add(lathe(collar, 192), X(pi / 2), bezel)
    tube(s, 0.546, 0.024, 0.146, 0.11, ironblack)
    edge(s, 0.53, 0.004, 0.191, rivet)
    tube(s, 0.527, 0.007, 0.128, 0.081, alloy)
    edge(s, 0.571, 0.0029, 0.224, bright)
    edge(s, 0.596, 0.0027, 0.221, bright)
    edge(s, 0.55, 0.003, 0.216, brass)
    # Circumferential tooling, milled grip and cap-head screws.
    grip = array(314, y=0.606, z=0.157)
    s.add(cube(0.178, 1), grip @ S(0.007, 0.007, 0.057), brass)
    panhead(s, array(8, y=0.581, z=0.223, phase=0.5) @ S(0.012), gunmetal)
    s.add(wheel(0.979, 100), T(z=0.08) @ X(pi / 2) @ S(0.524, 0.009, 0.524), brass)


def pressure_face(s):
    disc(s, 0.53, 0.048, 0.024, glazed, 184)
    for r, w in [(0.516, 0.003), (0.458, 0.004), (0.328, 0.0026)]:
        tube(s, r, w, 0.062, 0.002, ink)
    # Numerals have a common cap height. Full-scale 10 bar, 0.1 bar subdivisions.
    span = 1.48 * pi
    for i in range(101):
        a = (-0.5 + i / 100.0) * span
        face = T(z=0.063) @ Z(-a)
        width = 0.0081 if i % 10 == 0 else 0.0041
        length = 0.053 if i % 10 == 0 else 0.039 if i % 5 == 0 else 0.023
        s.add(
            cube(0.0),
            face @ T(y=0.455 + length * 0.5) @ S(width, length, 0.002),
            ink if i < 84 else cherry,
        )
        if i % 10 == 0:
            label = str(i // 10)
            w = 0.067 if i != 10 else 0.039
            if i == 100:
                w = 0.108
            incise(s, label, (0.386 * sin(a), 0.386 * cos(a), 0.0631), w, 0.0016, ink, 0.028, 612)
    s.add(arch(0.459, 0.483, 0.0016, start=-0.244 * pi, end=0.008 * pi), T(z=0.064), cherry)
    for sign in (-1.0, 1.0):
        s.add(
            arch(0.341, 0.349, 0.002, pi * 0.772, pi * 0.862),
            T(z=0.062) @ Y(pi * 0.5 * (sign + 1)),
            alloy,
        )
    # Small enamelled plaque, cast maker mark and engraved range.
    incise(s, "STEAM", (0.0, 0.209, 0.0627), 0.243, 0.002, ink, 0.147, 663)
    incise(s, "BAR", (0.0, 0.148, 0.0631), 0.124, 0.002, ink, 0.173, 687)
    incise(s, "No 4187", (0.0, -0.241, 0.0632), 0.172, 0.002, ink, 0.096, 637)
    incise(s, "BOURDON", (0.0, -0.382, 0.0627), 0.236, 0.002, ink, 0.126, 619)
    for sign in (-1, 1):
        for j, dx in enumerate((0.043, 0.061)):
            s.box((sign * 0.115, 0.148 - 0.009 * j, 0.0628), (dx, 0.0024, 0.001), ink, 0.0)
        m = T(0.227 * sign, -0.124, 0.068)
        panhead(s, m @ Z(sign * 0.346 + 0.771) @ S(0.018), bezel)
        for y in (-0.331, -0.432):
            s.add(cube(0), T(sign * 0.063, y, 0.0629) @ S(0.126, 0.0024, 0.0012), brass)
    # Mechanical stop pin above the zero mark.
    s.add(drum(24), T(-0.217, -0.314, 0.103) @ X(pi / 2) @ S(0.012, 0.087, 0.012), rivet)
    s.add(drum(22), T(-0.217, -0.314, 0.152) @ X(pi / 2) @ S(0.016, 0.017, 0.016), bezel)
    s.add(rim(0.061, 32, 8), T(-0.217, -0.314, 0.066) @ X(pi / 2) @ S(0.032), alloy)
    # The movement drives a light stamped-steel hand with a pierced counterweight.
    s.cyl((0.0, 0.0, 0.112), 0.031, 0.127, gunmetal, X(pi / 2), 48)

    def sweep(c):
        delta = c.t - 52.76
        level = smooth(-0.147, 0.624, delta)
        t = -1.613 + 3.455 * level + 0.037 * sin(c.t * 46.0) + 0.017 * sin(c.t * 87.0)
        t += (
            0.071
            * sin((delta - 0.546) * 41.0)
            * smooth(0.49, 0.58, delta)
            * exp(-9.0 * max(0.0, delta - 0.567))
        )
        return T(z=0.123) @ Z(-t)

    parent = s.parent
    s.under(s.group(sweep))
    hand = solid(
        [
            (-0.016, -0.126),
            (-0.009, -0.101),
            (-0.011, -0.071),
            (-0.023, -0.026),
            (-0.023, 0.031),
            (-0.015, 0.082),
            (-0.004, 0.444),
            (0.0, 0.497),
            (0.004, 0.444),
            (0.015, 0.082),
            (0.023, 0.031),
            (0.023, -0.026),
            (0.011, -0.071),
            (0.009, -0.101),
            (0.016, -0.126),
        ],
        0.0067,
    )
    s.add(hand, I, jet)
    s.add(wheel(0.554, 52), T(0.0, -0.154, 0.0) @ X(pi / 2.0) @ S(0.043, 0.013, 0.043), jet)
    s.add(rim(0.044, 48, 7), T(0.0, -0.154, 0.006) @ X(pi / 2.0) @ S(0.036), ironblack)
    s.add(
        solid(
            [(-0.0014, 0.432), (0.0, 0.499), (0.0014, 0.432), (0.008, 0.377), (-0.008, 0.377)],
            0.003,
        ),
        T(z=0.0036),
        cherry,
    )
    s.add(solid([(-0.006, 0.061), (0.0, 0.369), (0.001, 0.061)], 0.001), T(z=0.0037), blued)
    for r, z, d, skin in [
        (0.054, -0.008, 0.015, gunmetal),
        (0.049, 0.009, 0.014, jet),
        (0.038, 0.019, 0.012, bezel),
        (0.019, 0.032, 0.011, gunmetal),
    ]:
        disc(s, r, z, d, skin, n=72)
    edge(s, 0.044, 0.002, 0.017, bright, 72)
    panhead(s, T(z=0.036) @ S(0.017), bezel)
    s.under(parent)


def gauge(small=False):
    s = Scene(small)
    backboard(s)
    case(s)
    pressure_face(s)
    return s


def lift(t):
    # The valve cracks under load and chatters once against the return spring.
    dt = t - 54.306
    ring = max(0.0, dt - 0.129)
    return (
        0.1021 * smooth(0.0, 0.143, dt)
        + 0.0094 * sin(ring * 99.0) * exp(-ring * 9.0)
        - 0.007 * smooth(0.469, 0.893, dt)
    )


def safety(small=False):
    s = Scene(small)
    s.box((0.0, 0.0, -1.21), (7.0, 5.0, 0.884), brunswick, 0.008)
    bronze_pipes(
        s,
        T(0.0, 0.0, -0.477),
        [
            (-1.51, 0.01),
            (-1.313, 0.0),
            (-0.794, -0.01),
            (-0.577, 0.03),
            (0.44, -0.128),
            (0.674, 0.04),
            (0.89, 0.01),
            (1.2, -0.12),
        ],
        1.27,
    )
    for k in (-1, 1):
        m = T(k * 0.916, 0.0, -0.361)
        s.add(
            lathe(
                [
                    (0.121, -1.1),
                    (0.121, -0.493),
                    (0.151, -0.456),
                    (0.151, -0.41),
                    (0.162, -0.38),
                    (0.142, -0.31),
                    (0.142, 0.41),
                    (0.173, 0.44),
                    (0.158, 0.49),
                    (0.128, 0.517),
                    (0.131, 1.3),
                ],
                32,
            ),
            m,
            cast,
        )
        for y in (-0.41, 0.481):
            s.add(drum(38), m @ T(y=y) @ S(0.181, 0.032, 0.181), alloy)
        p = T(k * 0.522, 0.0, -0.64)
        s.add(drum(52), p @ S(0.185, 1.873, 0.185), alloy)
        for y in (-0.656, 0.131, 0.239, 0.734):
            s.add(rim(0.093, 42), p @ T(y=y) @ S(0.188), wetbrass)
    # Coupling and bolted flanges. Wet in a narrow band from condensation.
    for r, h, y, skin in (
        (0.198, 1.34, -0.844, cast),
        (0.254, 0.128, -0.473, stove),
        (0.264, 0.016, -0.391, rub),
        (0.274, 0.071, -0.348, gunmetal),
        (0.279, 0.02, -0.309, sealred),
        (0.274, 0.081, -0.264, rimmed),
        (0.201, 0.151, -0.152, brunswick),
        (0.224, 0.027, -0.121, gunmetal),
        (0.228, 0.023, -0.081, alloy),
    ):
        s.cyl((0.0, y, 0.0), r, h, skin, n=84, b=0.013)
    # Flange studs and washers follow the circular bolt pattern.
    studs = X(-pi / 2.0) @ array(14, y=0.236, z=-0.223, phase=0.5) @ X(pi / 2)
    strain(s, studs, 0.0191, 5, wetsteel)
    s.add(drum(6, 0.12), studs @ T(y=-0.174) @ S(0.024, 0.037, 0.024), gunmetal)
    s.add(
        lathe(
            [
                (0.207, -0.093),
                (0.215, -0.089),
                (0.216, -0.069),
                (0.229, -0.058),
                (0.231, -0.028),
                (0.219, -0.024),
                (0.212, -0.017),
                (0.204, -0.014),
                (0.197, -0.009),
                (0.174, -0.009),
                (0.161, 0.002),
                (0.13, 0.002),
                (0.127, -0.101),
            ],
            118,
        ),
        I,
        wetbrass,
    )
    for r, y, d, skin in (
        (0.229, -0.051, 0.0047, bright),
        (0.205, -0.014, 0.0038, rub),
        (0.16, 0.0001, 0.003, sheen),
        (0.196, -0.167, 0.004, alloy),
        (0.212, -0.117, 0.009, wetbrass),
        (0.198, -0.194, 0.006, gunmetal),
    ):
        s.hoop((0.0, y, 0.0), r, d, skin, n=72)
    s.cyl((0.0, -0.068, 0.0), 0.132, 0.033, jet, n=64)
    # Fixed bridge, positive top stop, hose connection at the side of the inlet.
    yy = 0.552
    guide = v([T(k * 0.291, 0.0, 0.0) for k in (-1, 1)])
    s.add(drum(42, 0.047), guide @ T(y=0.191) @ S(0.027, 0.749, 0.027), stainless)
    s.add(drum(36, 0.091), guide @ T(y=0.077) @ S(0.031, 0.271, 0.031), wetsteel)
    s.add(cube(0.088, 2), guide @ T(y=-0.147) @ S(0.221, 0.097, 0.113), cast)
    s.add(drum(48, 0.073), guide @ T(y=-0.137) @ S(0.076, 0.124, 0.076), cast)
    for y, h, rr, f, n in (
        (-0.061, 0.028, 0.062, alloy, 6),
        (-0.038, 0.017, 0.041, stove, 24),
        (-0.006, 0.039, 0.037, wetbrass, 24),
        (0.194, 0.016, 0.034, alloy, 24),
        (0.404, 0.024, 0.044, brass, 24),
        (0.462, 0.066, 0.059, alloy, 8),
    ):
        s.add(drum(n, 0.073), guide @ T(y=y) @ S(rr, h, rr), f)
    # Cast curved yoke has a real opening above the spring seat.
    loops = [
        (-0.354, 0.484),
        (-0.344, 0.564),
        (-0.279, 0.586),
        (-0.14, 0.596),
        (-0.083, 0.632),
        (0.083, 0.632),
        (0.14, 0.596),
        (0.279, 0.586),
        (0.344, 0.564),
        (0.354, 0.484),
        (0.203, 0.484),
        (0.127, 0.513),
        (0.084, 0.473),
        (-0.084, 0.473),
        (-0.127, 0.513),
        (-0.203, 0.484),
    ]
    s.add(solid(loops, 0.165), I, cast)
    s.add(solid(loops, 0.013), T(0.0, 0.0, 0.085) @ S(0.978, 0.973, 1), gunmetal)
    s.add(drum(28, 0.057), guide @ T(y=0.53) @ S(0.081, 0.109, 0.081), rivet)
    strain(s, guide @ T(y=0.583), 0.043, 5, brass)
    # Inner and outer spring seats.
    for r, y, h, skin, n in (
        (0.107, 0.488, 0.032, steelblue, 64),
        (0.077, 0.454, 0.037, wetsteel, 48),
        (0.131, 0.511, 0.047, alloy, 64),
        (0.119, 0.577, 0.132, brass, 64),
        (0.112, 0.664, 0.061, bezel, 6),
        (0.094, 0.697, 0.023, gunmetal, 48),
    ):
        s.cyl((0.0, y, 0.0), r, h, skin, n=n, b=0.036)
    for r in (0.105, 0.128):
        s.hoop((0.0, 0.495, 0.0), r, 0.0037, bright, n=64)
    s.add(drum(36, 0.047), guide @ T(y=0.451) @ S(0.043, 0.067, 0.043), wetsteel)
    # The coil deforms axially along its centreline, retaining its wire diameter.
    u = np.linspace(0.0, 1.0, 491)
    theta = tau * 8.46 * u + 0.348
    locked = u * u * (3.0 - 2.0 * u)
    u = 0.681 * u + 0.319 * locked
    pts = np.c_[0.071 * np.cos(theta), 0.119 + (0.446 - 0.119) * u, 0.071 * np.sin(theta)]
    spring = ribbon(pts, 0.0121, 14)
    spring.data[:, 6] = np.repeat(1.0 - u, 14)
    s.add(spring, I, mat("495158", 0.926, 0.223, 0.0, 0.211, 245))
    # Moving poppet and spindle. All ornament, castellations and bolts ride together.
    s.under(s.group(lambda c: T(y=lift(c.t))))
    poppet = [
        (0.0, 0.002),
        (0.142, 0.002),
        (0.152, 0.005),
        (0.168, 0.014),
        (0.196, 0.017),
        (0.204, 0.021),
        (0.206, 0.031),
        (0.197, 0.037),
        (0.196, 0.041),
        (0.204, 0.044),
        (0.204, 0.056),
        (0.189, 0.062),
        (0.151, 0.062),
        (0.143, 0.079),
        (0.098, 0.084),
        (0.087, 0.096),
        (0.052, 0.105),
        (0.0, 0.105),
    ]
    s.add(lathe(poppet, 132), I, wetbrass)
    for r, y, d, f in (
        (0.2, 0.033, 0.0032, rivet),
        (0.195, 0.04, 0.0035, pink),
        (0.159, 0.066, 0.0035, bright),
        (0.136, 0.071, 0.003, ironblack),
    ):
        s.hoop((0.0, y, 0.0), r, d, f, n=74)
    seats = X(-pi / 2) @ array(16, y=0.173, z=0.063, phase=0.5) @ X(pi / 2.0)
    s.add(drum(16, 0.097), seats @ S(0.009, 0.007, 0.009), gunmetal)
    s.add(drum(6, 0.071), seats @ T(y=0.005) @ S(0.006, 0.006, 0.006), bright)
    s.cyl((0.0, 0.097, 0.0), 0.103, 0.019, steelblue, n=64)
    s.cyl((0.0, 0.111, 0.0), 0.056, 0.016, wetsteel, n=64)
    s.cyl((0.0, 0.444, 0.0), 0.032, 0.771, stainless, n=48)
    threaded(s, T(y=0.697), 0.032, 14, 0.137, wetsteel)
    s.cyl((0.0, 0.779, 0.0), 0.053, 0.066, alloy, n=8)
    s.cyl((0.0, 0.819, 0.0), 0.041, 0.014, stainless, n=48)
    s.under(0)
    return s


def clinker(seed):
    from scipy.spatial import ConvexHull

    rng = np.random.default_rng(seed)
    q = unit(rng.normal(size=(38, 3)))
    q = q * (0.694 + 0.484 * rng.random((len(q), 1)))
    q[:, 1] *= 0.619
    ids = ConvexHull(q).simplices.copy()
    p = q[ids]
    n = np.cross(p[:, 1] - p[:, 0], p[:, 2] - p[:, 0])
    inv = (n * p[:, 0]).sum(1) < 0
    ids[inv] = ids[inv, ::-1]
    # Bevelled ridges catch firelight without rounding the whole lump.
    p = q[ids]
    center = p.mean(1)[:, None, :]
    inner = p * 0.836 + center * 0.164
    rim = p * 0.926
    patches = np.stack([rim, inner], axis=1).reshape(-1, 3)
    ix = gridcols(3, 2, True)
    ix = np.r_[ix, [[3, 4, 5]]]
    ix = ix[None] + np.arange(len(ids))[:, None, None] * 6
    return Shape(patches, ix)


def firebed(s):
    rng = np.random.default_rng(5353)
    clinker_stone = mat("211716", 0.29, 0.841, 0.0, 0.377, 244)
    hot = mat("b12209", 0.17, 0.77, 2.1, 0.278, 244, 1.0)
    s.box((0.0, 0.0, -1.661), (3.0, 2.15, 0.161), cast, 0)
    # A refractory lining and dark fire-bars on which the coals sit.
    for sign in (-1.0, 1.0):
        s.box((0.0, 1.008 * sign, -0.94), (3.1, 0.25, 1.7), scale, 0)
        s.box((1.06 * sign, 0.0, -0.94), (0.25, 2.0, 1.7), cast, 0)
    for i in range(-5, 6):
        mats = v([T(0.32 * (j + 0.5 * (i % 2)), 0.173 * i, -1.529) for j in range(-4, 5)])
        s.add(
            cube(0.045, 1),
            mats @ S(0.311, 0.161, 0.151),
            mat("5b2b1d", 0.08, 0.94, 0.13, 0.21, 243),
        )
    grate = v([T(0.072 * j, -0.514, -0.931) for j in range(-14, 15)])
    s.add(cube(0.079, 1), grate @ S(0.049, 0.084, 1.318), scale)
    q = rng.uniform([-0.94, -0.53, -1.50], [0.94, -0.212, -0.334], (1786, 3))
    q[:, 1] += (
        0.161 * (-q[:, 2] - 0.846)
        - 0.03 * np.sin(6.7 * q[:, 0])
        - 0.031 * np.cos(11.62 * q[:, 0] - 6.6 * q[:, 2])
    )
    for j in range(13):
        pts = q[j::13]
        size = rng.uniform(0.037, 0.133, (len(pts), 1)) * rng.uniform(
            [0.74, 0.65, 0.707], [1.31, 1.16, 1.444], pts.shape
        )
        yaw = rng.uniform(0.0, tau, len(pts))
        extra = rng.random((len(pts), 4))
        s.add(
            clinker(j + 9241),
            series(pts, size, yaw),
            clinker_stone if j % 3 != 1 else hot,
            extra=extra,
        )
    s.add(wheel(0.367, 144), T(0.0, 0.0, -0.22) @ X(pi / 2) @ S(2.981, 0.231, 2.981), cast)
    broad = [
        (0.584, -0.281),
        (0.579, -0.208),
        (0.582, -0.051),
        (0.603, 0.042),
        (0.621, 0.078),
        (0.656, 0.092),
        (0.681, 0.057),
        (0.693, 0.043),
        (0.718, 0.051),
        (0.734, 0.092),
        (0.768, 0.117),
        (0.792, 0.108),
        (0.819, 0.079),
        (0.914, 0.057),
        (0.925, 0.003),
        (0.944, -0.053),
        (0.959, -0.132),
        (0.586, -0.132),
    ]
    s.add(lathe(broad, 196), X(pi / 2.0), stove)
    for r, w, z, col in [
        (0.596, 0.011, 0.033, gunmetal),
        (0.633, 0.008, 0.087, alloy),
        (0.651, 0.009, 0.094, rub),
        (0.758, 0.007, 0.117, brass),
        (0.787, 0.009, 0.117, steelblue),
        (0.839, 0.008, 0.086, cast),
        (0.914, 0.012, 0.048, rivet),
    ]:
        edge(s, r, w, z, col)
    strain(s, array(26, y=0.708, z=0.043, phase=0.5) @ X(pi / 2), 0.027, 3, rimmed)
    outer = array(42, y=0.877, z=0.069)
    s.add(ball(15, 9), outer @ S(0.027, 0.027, 0.024), gunmetal)
    # Heavy sliding shoes with iron guides. Their travel is limited by the end collars.
    for sign in (-1, 1):
        m = T(y=sign * 0.644)
        s.add(cube(0.028, 2), m @ T(z=0.174) @ S(4.327, 0.149, 0.206), cast)
        s.add(
            drum(28, 0.0),
            m @ T(y=-sign * 0.073, z=0.334) @ Z(pi / 2) @ S(0.034, 4.418, 0.034),
            stainless,
        )
        s.add(cube(0.038, 1), m @ T(y=0.046 * sign, z=0.317) @ S(4.116, 0.053, 0.041), gunmetal)
        m1 = m @ v([T(j * 0.145, y=0.047 * sign, z=0.339) for j in range(-13, 14)])
        s.add(drum(6, 0.097), m1 @ X(pi / 2.0) @ S(0.019, 0.024, 0.019), brass)
        m2 = m @ v([T(k * 1.83, -sign * 0.067, 0.34) for k in (-1, 1)])
        s.add(drum(8, 0.132), m2 @ Z(pi / 2.0) @ S(0.086, 0.192, 0.086), alloy)
        for t in (1, 2):
            s.cyl((sign * (0.88 + t * 0.166), 0.0, 0.009), 0.067, 4.0, pink, n=28)

        def door(c, k=sign):
            return T(k * (0.452 + 0.894 * smooth(53.474, 53.843, c.t)), 0.0, 0.212)

        parent = s.parent
        s.under(s.group(door))
        s.box((0.0, 0.0, 0.0), (0.904, 1.093, 0.124), scale, 0.018)
        s.box((-0.413 * sign, 0.0, 0.061), (0.069, 1.019, 0.051), gunmetal, 0.071)
        s.box((-0.45 * sign, 0.0, 0.023), (0.014, 1.076, 0.048), rub)
        s.box((0.039 * sign, 0.0, 0.068), (0.754, 0.849, 0.084), cast, 0.026)
        s.box((0.041 * sign, 0.0, 0.109), (0.678, 0.714, 0.037), ironblack, 0.044)
        louvres = v([T(sign * 0.074, 0.084 * j, 0.151) @ X(0.607) for j in range(-3, 4)])
        s.add(cube(0.073, 2), louvres @ S(0.491, 0.063, 0.029), cast)
        s.add(cube(0.071, 1), louvres @ T(y=0.031) @ S(0.491, 0.011, 0.033), gunmetal)
        rivetrow = v([T(-sign * 0.421, 0.117 * j, 0.088) for j in range(-4, 5)])
        s.add(ball(14, 8), rivetrow @ S(0.017), rimmed)
        for k in (-1, 1):
            s.box((0.0, k * 0.448, 0.112), (0.891, 0.133, 0.119), stove, 0.044)
            s.box((0.047 * sign, k * 0.495, 0.185), (0.701, 0.029, 0.053), rimmed)
            strain(
                s,
                v([T(x, k * 0.432, 0.179) @ X(pi / 2) for x in (-0.337, -0.118, 0.113, 0.334)]),
                0.031,
                4,
                sheen,
            )
            s.box((-0.157 * sign, k * 0.532, 0.126), (0.221, 0.097, 0.171), cast, 0.091)
            s.cyl((-0.157 * sign, k * 0.579, 0.128), 0.061, 0.274, gunmetal, Z(pi / 2), n=21)
        # Handle pivots and horizontal draught rods disappear behind the rail.
        m = T(-sign * 0.298, 0.0, 0.162)
        s.add(drum(25, 0.073), m @ T(z=0.07) @ S(0.028, 0.467, 0.028), lignum)
        for y in (-0.215, 0.215):
            s.add(drum(24, 0.07), m @ T(y=y, z=0.07) @ S(0.037, 0.044, 0.037), brass)
            s.add(drum(19, 0.03), m @ T(y=y, z=0.027) @ X(pi / 2) @ S(0.032, 0.153, 0.032), rimmed)
        s.under(parent)


def furnace(small=False):
    s = Scene(small)
    firebed(s)
    spray(
        s,
        4260,
        at=53.487,
        pos=(0, -0.193, -0.377),
        spread=(0.626, 0.111, 0.126),
        vel=(0.081, 1.671, 0.554),
        variation=(0.746, 0.895, 0.518),
        g=(-0.121, 1.326, -0.077),
        color=(29.0, 5.17, 0.349),
        r=0.00291,
        life=0.53,
        mode=3,
        seed=8,
        span=1.22,
    )
    spray(
        s,
        721,
        at=53.446,
        pos=(0, -0.089, -0.461),
        spread=(0.513, 0.091, 0.143),
        vel=(-0.347, 2.43, 0.697),
        variation=(0.836, 0.973, 0.61),
        g=(-0.161, 1.624, -0.101),
        color=(18.0, 4.12, 0.241),
        r=0.0037,
        life=0.61,
        mode=3,
        seed=144,
        span=1.356,
    )
    return s
