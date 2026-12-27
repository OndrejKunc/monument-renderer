"""Projection column, diagnostic pickups and cable management in the clean cell.

The image-side numerical aperture and moving stage are schematic. The front
optical stack is shouldered into a keyed ceramic flange on a metrology bridge.
"""

from apex_fab import *
from apex_stage import APERTURE


def objective(s):
    """Polished front group with two split clamps, a slit and an AR element."""
    gap = APERTURE
    s.add(
        lathe(
            [
                (0.0, gap + 0.0063),
                (0.119, gap + 0.0063),
                (0.128, gap + 0.0115),
                (0.129, gap + 0.024),
                (0.115, gap + 0.031),
                (0.0, gap + 0.031),
            ],
            164,
        ),
        I,
        ar_glass,
    )
    s.box((0.0, gap + 0.0057, 0.0), (0.049, 0.0024, 0.211), black_glass, 0.027)
    s.box((0.0, gap + 0.0043, 0.0), (0.0147, 0.0013, 0.184), exposure, 0.07)
    for k in (-1, 1):
        s.box((k * 0.0183, gap + 0.0037, 0.0), (0.0041, 0.0013, 0.188), bright, 0.021)
        s.box((k * 0.0173, gap + 0.0041, 0.0), (0.00097, 0.0008, 0.195), goldplate, 0.028)
    # Backed flanges are visually distinct at grazing angle. No part of
    # the outer barrel intersects the reflected image of the exit pupil.
    for y, ri, ro, h, coat in [
        (0.063, 0.116, 0.134, 0.016, gunmetal),
        (0.065, 0.133, 0.139, 0.014, bright),
        (0.074, 0.137, 0.151, 0.02, gunmetal),
        (0.091, 0.118, 0.165, 0.029, tin),
        (0.09, 0.165, 0.171, 0.011, bright),
        (0.097, 0.168, 0.193, 0.015, ebony),
        (0.107, 0.0, 0.213, 0.019, rail),
        (0.116, 0.191, 0.228, 0.017, tungsten),
        (0.119, 0.218, 0.232, 0.006, goldplate),
        (0.132, 0.0, 0.251, 0.019, gunmetal),
        (0.142, 0.237, 0.263, 0.007, bright),
        (0.157, 0.0, 0.315, 0.026, tungsten),
        (0.167, 0.286, 0.319, 0.007, tin),
        (0.188, 0.0, 0.307, 0.037, slate),
        (0.2, 0.308, 0.32, 0.018, bright),
        (0.221, 0.0, 0.336, 0.039, tin),
    ]:
        trim(s, y, ri, ro, h, coat, edge=0.0013, n=184)
    for i in range(5):
        trim(s, 0.169 + i * 0.0057, 0.303, 0.309, 0.0021, tungsten, 0.0005)
    # Lower black-glass rim carries a blue-white inspection backlight.
    trim(s, 0.0912, 0.179, 0.184, 0.0041, ar_glass, 0.00047, n=184)
    trim(s, 0.136, 0.247, 0.251, 0.0053, black_glass, 0.00052, n=208)
    trim(s, 0.137, 0.248, 0.2515, 0.0011, blue_pin, 0.00025, n=208)
    s.add(cube(0.0), polar(160, 0.31521, 0.156, pi / 160.0) @ S(0.00367, 0.014, 0.0013), hardcoat)
    s.add(cube(0.0), polar(16, 0.31548, 0.156) @ S(0.00373, 0.021, 0.0013), goldplate)
    screws(s, polar(16, 0.292, 0.143997) @ X(pi), 0.00714, gunmetal, n=16)
    screws(s, polar(8, 0.203, 0.09769) @ X(pi), 0.00463, tin, n=14)
    for i in range(8):
        m = Y(i * pi * 0.25)
        s.add(cube(0.08), m @ T(0.0, 0.209, 0.326) @ S(0.042, 0.046, 0.039), hardcoat)
        s.add(cube(0.081), m @ T(0.0, 0.196, 0.342) @ S(0.039, 0.071, 0.016), tin)
        screws(s, m @ T(0.0, 0.205, 0.35) @ X(pi / 2), 0.00905, bright, n=18)
    s.add(cube(0.036), polar(64, 0.25, 0.13, pi / 64.0) @ S(0.0031, 0.0097, 0.00131), ebony)
    s.add(cube(0.037), polar(12, 0.226, 0.117, pi / 12.0) @ S(0.0047, 0.0132, 0.0033), bright)
    s.add(cube(0.073), polar(15, 0.193, 0.097, pi / 15.0) @ S(0.024, 0.017, 0.006), slate)
    screws(s, polar(15, 0.196, 0.097, pi / 15.0) @ X(pi / 2), 0.00391, tin, n=14)
    s.add(cube(0.05), polar(128, 0.171, 0.09) @ S(0.00131, 0.0074, 0.00081), hardcoat)
    for k in range(12):
        m = Y(k * pi / 6.0)
        arc(s, m, 0.069, 0.1367, 0.1422, -0.119, 0.119, 0.0071, slate, 8)
        screws(s, m @ T(0.0, 0.069, 0.1422) @ X(pi / 2), 0.0024, bright, n=12)
    # Datum strokes extend around the curved portion. Each numeral sits on
    # its own tangent so the raised edges are visible in the reflected image.
    for n in range(8):
        m = Y((n + 0.5) * pi * 0.25)
        i = f"{n + 1:02d}"
        for j, k in enumerate(i):
            p = m @ Y((j - 0.5) * 0.045)
            obj, w = legend(k, 0.121, 790, "BarlowCondensed-ExtraBold")
            s.add(
                obj,
                p @ T(0.0, 0.218, 0.3363) @ S(0.011 / w, 0.017 / np.ptp(obj.data[:, 1]), 0.00043),
                ink,
            )


def column(s):
    objective(s)
    s.add(
        lathe(
            [
                (0.0, 0.232),
                (0.354, 0.232),
                (0.393, 0.249),
                (0.398, 0.274),
                (0.401, 0.305),
                (0.401, 0.441),
                (0.414, 0.449),
                (0.417, 0.483),
                (0.0, 0.483),
            ],
            196,
        ),
        I,
        gunmetal,
    )
    for y, ri, ro, h, paint in [
        (0.246, 0.357, 0.386, 0.017, bright),
        (0.268, 0.391, 0.399, 0.018, tin),
        (0.282, 0.395, 0.403, 0.009, black_glass),
        (0.294, 0.397, 0.407, 0.004, bright),
        (0.309, 0.394, 0.406, 0.011, copperplate),
        (0.372, 0.395, 0.412, 0.089, ebony),
        (0.389, 0.407, 0.416, 0.011, gunmetal),
        (0.434, 0.409, 0.433, 0.064, tin),
        (0.471, 0.415, 0.437, 0.016, bright),
        (0.49, 0.0, 0.499, 0.021, ebony),
        (0.516, 0.0, 0.537, 0.037, rail),
        (0.544, 0.0, 0.542, 0.021, tin),
        (0.559, 0.0, 0.543, 0.012, tungsten),
        (0.59, 0.0, 0.552, 0.049, argent),
        (0.719, 0.0, 0.527, 0.241, gunmetal),
        (0.847, 0.0, 0.559, 0.051, bright),
        (0.92, 0.0, 0.637, 0.123, slate),
        (0.977, 0.0, 0.65, 0.029, bright),
        (1.123, 0.0, 0.654, 0.293, hardcoat),
        (1.296, 0.0, 0.699, 0.064, rail),
        (1.591, 0.0, 0.61, 0.613, tungsten),
    ]:
        trim(s, y, ri, ro, h, paint, n=213, edge=0.00214)
    s.add(cube(0.083), polar(96, 0.412, 0.353) @ S(0.00548, 0.0452, 0.00375), rail)
    s.add(cube(0.072), polar(12, 0.413, 0.357) @ S(0.00771, 0.061, 0.00311), goldplate)
    screws(s, polar(24, 0.475, 0.497) @ X(pi), 0.0156, gunmetal, n=18)
    screws(s, polar(16, 0.546, 0.877) @ X(pi), 0.0226, tin, n=18)
    # Eight ceramic shoulder sectors with datum stripes and brass adjusters.
    for i in range(8):
        m = Y(i * pi / 4.0)
        arc(s, m, 0.725, 0.511, 0.571, -0.374, 0.374, 0.193, porcelain, 32)
        arc(s, m, 0.812, 0.567, 0.572, -0.372, 0.372, 0.012, argent, 32)
        arc(s, m, 0.631, 0.567, 0.572, -0.372, 0.372, 0.012, hardcoat, 32)
        for k in (-1, 1):
            u = m @ Y(k * 0.274) @ T(0.0, 0.718, 0.572) @ X(pi / 2.0)
            screws(s, u, 0.01532, tungsten, n=20)
        if i != 0:
            s.add(cube(0.0), m @ T(0.0, 0.684, 0.57) @ S(0.112, 0.006, 0.009), ink)
            for x in (-0.044, -0.022, 0.0, 0.022, 0.044):
                s.add(cube(0.0), m @ T(x, 0.697, 0.57) @ S(0.0037, 0.018, 0.009), ink)
            for x in (-0.027, 0.027):
                screws(s, m @ T(x, 0.757, 0.572) @ X(pi / 2), 0.01391, bright, n=14)
            continue
        s.add(cube(0.047), m @ T(0.0, 0.719, 0.57) @ S(0.199, 0.119, 0.022), porcelain_blue)
        letter, w = legend("12", 0.074, 730, "BarlowCondensed-ExtraBold")
        s.add(
            letter,
            m @ T(0.041, 0.721, 0.5812) @ S(0.062 / w, 0.071 / np.ptp(letter.data[:, 1]), 0.00068),
            enamel,
        )
        # Three small spectral lines mark the calibration number.
        for j in range(3):
            s.add(
                cube(0.0),
                m @ T(-0.048, 0.70 + 0.019 * j, 0.5812) @ S(0.057 - 0.011 * j, 0.0083, 0.00077),
                goldplate if j == 2 else enamel,
            )
    for i in range(12):
        m = Y(i * pi / 6.0)
        s.add(cube(0.065), m @ T(0.0, 1.098, 0.637) @ S(0.282, 0.241, 0.115), slate)
        s.add(cube(0.042), m @ T(0.0, 1.123, 0.699) @ S(0.259, 0.159, 0.025), ebony)
        s.add(cube(0.041), m @ T(0.0, 1.134, 0.706) @ S(0.214, 0.1, 0.041), rail)
        m1 = m @ T(0.0, 1.106, 0.738) @ X(pi / 2.0)
        screws(s, m1 @ T(-0.076, 0.0, 0.0), 0.013, gunmetal, n=14)
        screws(s, m1 @ T(0.076, 0.0, 0.0), 0.013, gunmetal, n=14)
        indicator(s, m1, 0.018, 0.017, amber_pin if i % 4 == 0 else blue_pin)
        # Barrel adjustment studs pointing down.
        s.add(drum(24, 0.087), m @ T(0.0, 0.964, 0.643) @ S(0.037, 0.133, 0.037), gunmetal)
        s.add(drum(6, 0.049), m @ T(0.0, 0.925, 0.643) @ S(0.051, 0.031, 0.051), bright)
        s.add(drum(20, 0.04), m @ T(0.0, 0.89, 0.643) @ S(0.029, 0.039, 0.029), goldplate)
    # Two opposed optical pickups and a guided nitrogen line, at a known
    # clearance above the table throughout its entire range of travel.
    for k in (-1, 1):
        p = T(k * 0.724, 0.0, -0.109) @ Z(-k * 0.257)
        for cy, r, h, paint in [
            (0.348, 0.065, 0.114, ebony),
            (0.367, 0.067, 0.028, bright),
            (0.458, 0.086, 0.164, tin),
            (0.524, 0.093, 0.027, hardcoat),
            (0.553, 0.092, 0.012, goldplate),
            (0.657, 0.098, 0.209, porcelain),
            (0.741, 0.112, 0.033, gunmetal),
            (0.848, 0.113, 0.211, slate),
        ]:
            s.add(drum(48, 0.037), p @ T(0.0, cy) @ S(r, h, r), paint)
        s.add(drum(52, 0.016), p @ T(0.0, 0.289) @ S(0.051, 0.009, 0.051), ar_glass)
        s.add(rim(0.1, 50, 6), p @ T(0.0, 0.292) @ S(0.059), blue_pin)
        s.add(cube(0.063), T(k * 0.766, 0.849, -0.1) @ S(0.619, 0.174, 0.323), rail)
        s.add(cube(0.081), T(k * 0.958, 0.863, -0.1) @ S(0.262, 0.223, 0.348), porcelain)
        screws(s, T(k * 0.964, 0.857, 0.076) @ X(pi / 2), 0.0371, gunmetal)
        for j in range(3):
            conduit(
                s,
                [
                    (k * (0.961 + j * 0.042), 0.958, -0.174 + j * 0.063),
                    (k * (0.974 + j * 0.042), 1.061, -0.174 + j * 0.063),
                    (k * (1.013 + j * 0.04), 1.221, -0.241 + j * 0.087),
                    (k * 1.014, 1.34, -0.517 + j * 0.123),
                    (k * 0.848, 1.434, -0.617 + j * 0.087),
                    (k * 0.735, 1.48, -0.641 + j * 0.137),
                ],
                0.0177,
                (silica_braid, nitrile, orange)[j],
            )
        # A machined yoke wraps around the pickup rather than terminating
        # at a butt joint in the arm. The line purge returns to the rear.
        part = [
            (0.539, 0.934),
            (0.541, 0.719),
            (0.701, 0.717),
            (0.831, 0.776),
            (0.873, 0.812),
            (0.873, 0.91),
        ]
        brace = solid([(k * x, y) for x, y in part], 0.034)
        s.add(brace, T(0.0, 0.0, 0.068), gunmetal)
        for x, y in ((0.587, 0.758), (0.786, 0.854)):
            screws(s, T(k * x, y, 0.085) @ X(pi / 2), 0.01344, tin, n=14)
        s.add(
            cube(0.068),
            T(k * 0.695, 0.821, 0.084) @ Z(k * 0.271) @ S(0.142, 0.017, 0.007),
            tungsten,
        )
        m1 = T(k * 0.968, 0.856, 0.068)
        for y in (-0.053, 0.066):
            for x in (-0.084, 0.084):
                screws(s, m1 @ T(x, y, 0.007) @ X(pi / 2), 0.0118, gunmetal, n=12)
        s.add(cube(0.213), m1 @ T(0.0, -0.068, 0.008) @ S(0.081, 0.014, 0.007), black_glass)
        s.add(cube(0.137), m1 @ T(k * 0.019, -0.068, 0.011) @ S(0.024, 0.007, 0.004), amber_pin)
        s.add(cube(0.021), m1 @ T(k * 0.114, 0.0, -0.139) @ S(0.037, 0.184, 0.198), hardcoat)
        for j in range(3):
            s.add(
                cube(0.034),
                m1 @ T(k * 0.124, 0.0471 * (j - 1), -0.131) @ S(0.033, 0.014, 0.19),
                bright,
            )
        # Three-point fasteners on the 44 mm inspection barrel.
        for cy, r, h, paint in [
            (0.413, 0.087, 0.013, gunmetal),
            (0.446, 0.0865, 0.0071, bright),
            (0.473, 0.087, 0.0051, hardcoat),
            (0.504, 0.087, 0.0091, gunmetal),
            (0.584, 0.099, 0.0091, gunmetal),
            (0.716, 0.102, 0.018, bright),
        ]:
            s.add(drum(40, 0.021), p @ T(0.0, cy) @ S(r, h, r), paint)
        s.add(cube(0.021), p @ polar(16, 0.097, 0.634) @ S(0.0047, 0.044, 0.0041), gunmetal)
        screws(s, p @ polar(5, 0.098, 0.689) @ X(pi / 2), 0.00929, bright, n=12)
        conduit(
            s,
            [
                (k * 0.862, 0.629, -0.209),
                (k * 0.878, 0.661, -0.264),
                (k * 0.987, 0.701, -0.339),
                (k * 1.061, 0.879, -0.299),
                (k * 1.047, 1.076, -0.329),
                (k * 0.849, 1.11, -0.502),
                (k * 0.671, 1.051, -0.472),
                (k * 0.513, 1.051, -0.409),
            ],
            0.0194,
            nitrile,
        )
    # Keyed upper shell on a planar aperture frame, overhead bridge.
    loop = [
        (-1.0, -0.407),
        (-0.56, -0.88),
        (0.56, -0.88),
        (1.0, -0.407),
        (1.0, 0.427),
        (0.611, 0.803),
        (-0.611, 0.803),
        (-1.0, 0.427),
    ]
    body = solid(loop, 0.483)
    s.add(body, T(0.0, 1.591) @ X(pi / 2), porcelain)
    s.add(body, T(0.0, 1.374) @ S(1.014, 0.116, 1.014) @ X(pi / 2), tin)
    s.add(body, T(0.0, 1.809) @ S(1.014, 0.087, 1.014) @ X(pi / 2), hardcoat)
    s.box((0.0, 1.592, 0.798), (1.077, 0.292, 0.073), porcelain_blue, 0.114)
    for k in range(13):
        x = 0.0673 * (k - 6.0)
        h = 0.046 + 0.116 * exp(-((k - 6.0) ** 2) * 0.123)
        s.box((x, 1.592, 0.837), (0.0321, h, 0.013), blue_pin if k == 6 else rail, 0.03)
    for k in (-1, 1):
        screws(s, T(k * 0.492, 1.592, 0.834) @ X(pi / 2), 0.01521, bright, n=18)
    s.box((0.0, 1.904, -1.587), (2.461, 0.352, 4.637), hardcoat, 0.061)
    for k in (-1, 1):
        s.box((k * 0.9, 2.117, -1.644), (0.374, 0.373, 4.458), extruded, 0.066)
        s.box((k * 0.9, 1.388, -2.976), (0.583, 1.436, 0.766), porcelain, 0.083)
        s.box((k * 0.9, 0.476, -2.978), (0.63, 0.565, 0.843), rail, 0.043)
        s.box((k * 0.9, -0.359, -2.977), (0.742, 1.217, 0.926), ebony, 0.041)


def cell(s):
    """Metrology cell. Service looms sit behind the load station, away
    from the wafer and out of the crossed sightlines of the two lenses.
    """
    s.box((-1.87, 1.67, -4.393), (16.0, 6.0, 0.41), slate, 0.028)
    s.box((-1.9, 8.421, 0.0), (16.0, 0.207, 10.0), ebony, 0.016)
    for k in (-1, 1):
        m = T(k * 7.68 - 1.837, 1.17, 0.0) @ Y(-k * pi * 0.5)
        s.add(cube(0.017), m @ S(9.7, 5.9, 0.441), hardcoat)
        for j in range(7):
            p = m @ T(-3.43 + 1.126 * j, 0.0, 0.267)
            s.add(cube(0.024), p @ S(0.83, 5.4, 0.207), slate)
            s.add(cube(0.071), p @ T(0.387, 0.0, 0.162) @ S(0.081, 4.63, 0.036), white_strip)
    for x in (-7.35, -4.971, -2.047, 2.184, 4.121):
        s.box((x, 8.258, 0.0), (0.636, 0.146, 8.093), tin, 0.019)
        s.box((x, 8.189, 0.0), (0.443, 0.062, 8.087), white_strip, 0.042)
    for x in (-7.817, -6.581, -5.339, -4.136, -2.922, -1.7, -0.477, 0.778, 2.019, 3.257, 4.539):
        s.box((x, 1.813, -3.93), (1.142, 5.072, 0.499), hardcoat, 0.029)
        s.box((x, 1.583, -3.602), (0.937, 4.568, 0.163), ebony, 0.046)
        s.box((x, 1.583, -3.518), (0.782, 4.471, 0.113), slate, 0.038)
        for k in (-1, 1):
            s.box((x + k * 0.47, 1.574, -3.528), (0.067, 4.726, 0.137), extruded, 0.027)
            s.box((x + k * 0.423, 1.574, -3.493), (0.017, 4.726, 0.067), white_strip, 0.014)
        s.box((x, 1.502, -3.437), (0.828, 1.916, 0.129), nitrile, 0.031)
        s.box((x, 1.572, -3.381), (0.739, 1.669, 0.094), black_glass, 0.042)
        s.box((x, 1.539, -3.332), (0.69, 1.578, 0.039), hardcoat, 0.033)
        for k in range(4):
            s.box(
                (x - 0.244 + 0.162 * k, 1.161, -3.3),
                (0.059, 0.879, 0.04),
                blue_pin if k == 1 else gunmetal,
                0.048,
            )
            s.box(
                (x - 0.237 + 0.162 * k, 1.827, -3.301),
                (0.081, 0.082, 0.043),
                amber_pin if k % 2 else blue_pin,
                0.043,
            )
        s.box((x, 0.231, -3.361), (0.748, 0.476, 0.229), rail, 0.068)
        for j in range(8):
            s.box((x, 0.066 + j * 0.043, -3.244), (0.526, 0.0196, 0.013), ebony, 0.021)
    for k in (-1, 1):
        for j in range(4):
            x = k * (1.964 + j * 0.157)
            s.link((x, -0.693, -3.111), (x, 2.808, -3.111), 0.065, porcelain if j % 2 else tin, 32)
            for y in (0.231, 1.84, 2.31):
                s.cyl((x, y, -3.111), 0.079, 0.126, gunmetal, b=0.067)
                s.cyl((x, y + 0.042, -3.111), 0.081, 0.018, goldplate)
        x = k * 2.83
        s.box((x, 0.461, -3.317), (0.583, 2.068, 0.593), porcelain, 0.083)
        s.box((x, 0.987, -3.006), (0.427, 0.732, 0.103), hardcoat, 0.108)
        s.box((x, 1.126, -2.94), (0.257, 0.056, 0.037), amber_pin, 0.029)
        s.box((x, 0.881, -2.94), (0.257, 0.267, 0.037), black_glass, 0.054)
        for j in range(4):
            conduit(
                s,
                [
                    (x - 0.174 + j * 0.112, 1.497, -3.282),
                    (x - 0.174 + j * 0.112, 1.639, -3.268),
                    (x - 0.147 + j * 0.114, 1.847, -3.126),
                    (x - 0.137 + j * 0.114, 2.227, -3.072),
                    (x - 0.118 + j * 0.106, 2.418, -3.197),
                    (x - 0.118 + j * 0.106, 2.44, -3.501),
                ],
                0.042,
                (orange, silica_braid, nitrile, silica_braid)[j],
            )
    # At the load port, pick-up slots either side of the open carriage.
    for i in (-1, 1):
        z = i * 2.86
        s.box((-6.582, 0.0, z), (1.48, 1.53, 0.614), porcelain, 0.069)
        s.box((-6.463, 0.586, z - i * 0.32), (0.964, 0.109, 0.116), rail, 0.031)
        s.box((-6.399, 0.643, z - i * 0.357), (0.477, 0.071, 0.213), blue_pin, 0.051)
        s.box((-6.173, 0.613, z - i * 0.438), (0.209, 0.148, 0.127), ebony, 0.061)
    for j in (-1, 1):
        z = 0.864 * j
        p = (-7.599, -0.407, z)
        s.box(p, (1.247, 0.871, 0.947), hardcoat, 0.066)
        s.box((-7.599, 0.024, z), (1.193, 0.064, 0.877), rail, 0.029)
        for k in range(12):
            s.box((-8.129 + k * 0.096, 0.067, z), (0.041, 0.032, 0.679), ebony, 0.021)
        s.box((-6.907, -0.111, z), (0.299, 0.318, 0.826), porcelain, 0.061)
        s.box((-6.831, 0.043, z), (0.106, 0.022, 0.621), amber_pin, 0.013)
