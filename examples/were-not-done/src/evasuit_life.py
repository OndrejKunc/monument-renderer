"""Flight hardware. Life support, controls, handrail and a captive safety line."""

from evasuit_arms import AXIS_Y, AXIS_Z, RAIL_R
from evasuit_cut import *


def pack(s):
    # The upper corners clear a rotating helmet, including the sun visor.
    back = T(y=-0.322, z=-0.339)
    outline = [
        (-0.227, -0.304),
        (-0.196, -0.379),
        (0.196, -0.379),
        (0.227, -0.304),
        (0.227, 0.312),
        (0.183, 0.389),
        (-0.183, 0.389),
        (-0.227, 0.312),
    ]
    for scale, z, h, col in [
        (0.944, 0.0, 0.046, NIGHT),
        (0.981, 0.033, 0.019, PLUG),
        (0.994, 0.05, 0.101, PEARL),
        (1.0, 0.139, 0.016, NIGHT),
        (0.996, 0.154, 0.019, ENAMEL),
        (0.946, 0.17, 0.041, DARK),
    ]:
        # Recess the upper cassette behind the full rear hemisphere, not
        # only behind the four corner bolts of the helmet frame.
        cover(s, back @ T(z=0.531 * z), col, np.asarray(outline) * scale, 0.531 * h, 0.023, 0.00371)
    frame = back @ T(y=-0.096, z=0.107)
    tile(s, frame, NIGHT, 0.398, 0.487, 0.093, 0.027, 0.014)
    tile(s, frame @ T(z=0.071), PLUG, 0.347, 0.479, 0.038, 0.047, 0.009)
    tile(s, frame @ T(z=0.094), SEAL, 0.306, 0.451, 0.052, 0.044, 0.013)
    # Five inset covers, coolant vanes and closed-loop fasteners.
    for side in (-1.0, 1.0):
        edge = T(side * 0.222, -0.27, -0.239) @ Y(side * pi / 2.0)
        tile(s, edge, NIGHT, 0.119, 0.466, 0.012, 0.017, 0.0027)
        tile(s, edge @ T(z=0.008), PEARL, 0.101, 0.451, 0.014, 0.014, 0.003)
        for i in range(-9, 6):
            tile(s, edge @ T(y=i * 0.016, z=0.022), DARK, 0.074, 0.006, 0.003, 0.0017, 0.00081)
        for i in (-1.0, 1.0):
            for j in (-1.0, 1.0):
                stud(s, edge @ T(0.037 * i, 0.208 * j, 0.022), 0.00471)
        front = T(0.199 * side, -0.068, -0.173)
        tile(s, front, BRUSHED, 0.059, 0.161, 0.027, 0.014, 0.0037)
        tile(s, front @ T(z=0.019), CLOSED, 0.053, 0.141, 0.017, 0.009, 0.0027)
        tile(s, front @ T(y=0.046, z=0.035), CERULEAN, 0.051, 0.041, 0.013, 0.007)
        tile(s, front @ T(y=0.042, z=0.047), CHAMPAGNE, 0.046, 0.006, 0.003, 0.002)
        tile(s, front @ T(y=-0.024, z=0.033), ENAMEL, 0.049, 0.091, 0.022, 0.006)
        for j in range(5):
            tile(s, front @ T(y=-0.044 + j * 0.011, z=0.055), PLUG, 0.033, 0.0027, 0.00171, 0.001)
        for i in (-1.0, 1.0):
            stud(s, front @ T(i * 0.013, 0.023, 0.053), 0.00331)
        # A textile guard around the pressure-vessel-to-pack clevis.
        p = T(0.238 * side, -0.167, -0.121) @ X(-0.461) @ Y(0.14 * side)
        tile(s, p, BALLISTIC, 0.076, 0.109, 0.059, 0.017, 0.009)
        tile(s, p @ T(y=0.006, z=0.036), BRUSHED, 0.067, 0.089, 0.034, 0.014, 0.0061)
        tile(s, p @ T(y=0.019, z=0.064), ENAMEL, 0.062, 0.047, 0.03, 0.008, 0.003)
        for i in (-1.0, 1.0):
            stud(s, p @ T(0.021 * i, 0.019, 0.094), 0.00429)
        m1 = T(side * 0.179, -0.232, -0.227)
        for j in (-1.0, 1.0):
            start = 0.132 * j
            tube = m1 @ T(y=start)
            bezel(s, tube, NIGHT, 0.039, 0.079, -0.014, 0.014, 0.00211, 72)
            bezel(s, tube, BRUSHED, 0.034, 0.077, -0.007, 0.007, 0.00211, 72)


def pressure(s, m):
    """Sunken barometric backup. No emissive blue monitor glass."""
    disc(s, m, SEAL, 0.0381, 0.006)
    for r0, r1, h0, h1, col in [
        (0.029, 0.0358, 0.004, 0.012, PLUG),
        (0.0293, 0.0349, 0.011, 0.014, BRUSHED),
        (0.0272, 0.0321, 0.013, 0.015, CLOSED),
        (0.0261, 0.0288, 0.013, 0.015, CHAMPAGNE),
    ]:
        bezel(s, m @ X(pi / 2), col, r0, r1, h0, h1, 0.00069)
    disc(s, m @ T(z=0.005), LENS, 0.028, 0.0076)
    for i in range(39):
        t = (-0.721 + 1.442 * i / 38.0) * pi
        tick = m @ Z(t)
        key = AMBER if i > 33 else (EMERALD if 14 <= i <= 23 else PEARL)
        size = 0.0047 if i % 4 == 0 else 0.00241
        tile(
            s,
            tick @ T(y=0.02471 - size * 0.5, z=0.0126),
            key,
            0.00083,
            size,
            0.00031,
            0.00033,
            0.00009,
            3,
        )
    needle = m @ Z(-0.229)
    tile(s, needle @ T(y=0.008, z=0.0131), ENAMEL, 0.00141, 0.029, 0.00071, 0.00051, 0.00021)
    disc(s, m @ T(z=0.0137), BRUSHED, 0.00347, 0.00123, 24)
    disc(s, m @ T(z=0.0149), DARK, 0.00183, 0.00057, 20)
    for i in range(4):
        stud(s, m @ Z((i + 0.5) * pi * 0.5) @ T(y=0.0321, z=0.014), 0.00127, PLUG)


def valve(s, m, angle, paint=ENAMEL):
    disc(s, m, DARK, 0.0191, 0.007, 48)
    bezel(s, m @ X(pi / 2), BRUSHED, 0.014, 0.0213, 0.006, 0.009, 0.00071, 48)
    disc(s, m @ T(z=0.008), CLOSED, 0.016, 0.006)
    disc(s, m @ T(z=0.012), paint, 0.015, 0.014, 52)
    # Knurl lines are not camera sprites. They roll around the knob cylinder.
    for i in range(18):
        k = m @ Z(i * tau / 18.0) @ T(y=0.0149, z=0.02)
        tile(s, k, PEARL, 0.00191, 0.00091, 0.009, 0.000381, 0.00025, 3)
    disc(s, m @ T(z=0.026), BRUSHED, 0.013, 0.0017)
    disc(s, m @ T(z=0.027), NIGHT, 0.011, 0.0017)
    tile(s, m @ Z(angle) @ T(y=0.007, z=0.0286), PEARL, 0.00181, 0.012, 0.00086, 0.00071, 0.00027)
    for i in range(-3, 4):
        tile(
            s,
            m @ Z(0.39 * i) @ T(y=0.024, z=0.00019),
            DARK,
            0.00161,
            0.0037,
            0.00061,
            0.00051,
            0.00019,
        )


def toggles(s, m):
    tile(s, m, NIGHT, 0.083, 0.061, 0.009, 0.005)
    tile(s, m @ T(z=0.006), PLUG, 0.079, 0.057, 0.006, 0.004)
    tile(s, m @ T(z=0.009), CLOSED, 0.074, 0.051, 0.006, 0.004)
    for j in (-1, 0, 1):
        p = m @ T(x=j * 0.023, z=0.015)
        disc(s, p, BRUSHED, 0.00763, 0.0021, 6)
        disc(s, p @ T(z=0.002), SEAL, 0.00571, 0.0031, 20)
        lever = p @ X(-0.43) @ T(z=0.0036)
        disc(s, lever, POLISHED, 0.00219, 0.0163, 16)
        disc(s, lever @ T(z=0.0131), PEARL if j < 1 else CERULEAN, 0.00393, 0.0071, 24)
        tile(s, p @ T(y=-0.013), DARK, 0.011, 0.004, 0.0019, 0.0019)
        tile(
            s,
            p @ T(y=-0.013, z=0.0018),
            EMERALD if j != 1 else ENAMEL,
            0.007,
            0.0021,
            0.00091,
            0.00089,
            0.00039,
        )
    for i in (-0.034, 0.034):
        guard = np.array(
            [
                [i, -0.017, 0.01],
                [i, -0.016, 0.031],
                [i, -0.01, 0.039],
                [i, 0.008, 0.039],
                [i, 0.016, 0.031],
                [i, 0.017, 0.01],
            ]
        )
        s.add(pipe(polyline(guard, 31), 0.00211, 12), m, BRUSHED)
        for j in (-1, 1):
            stud(s, m @ T(x=i, y=j * 0.024, z=0.0121), 0.00173)


def chest(s):
    base = T(0.0, -0.339, 0.125) @ X(-0.093)
    shape = np.array(
        [
            (-0.146, -0.053),
            (-0.118, -0.098),
            (0.118, -0.098),
            (0.146, -0.053),
            (0.146, 0.063),
            (0.121, 0.095),
            (-0.121, 0.095),
            (-0.146, 0.063),
        ]
    )
    for scale, z, h, col in [
        (1.086, -0.013, 0.044, NIGHT),
        (1.052, 0.023, 0.026, PEARL),
        (0.974, 0.046, 0.011, PLUG),
        (0.981, 0.054, 0.009, CLOSED),
        (0.973, 0.061, 0.023, ENAMEL),
    ]:
        cover(s, base @ T(z=z), col, shape * scale, h, 0.013, 0.0031)
    # Floating cover and a narrow raised status rail.
    face = base @ T(z=0.084)
    bumper = [
        (-0.134, -0.026),
        (-0.123, -0.042),
        (0.11, -0.042),
        (0.119, -0.033),
        (0.119, 0.026),
        (0.107, 0.042),
        (-0.123, 0.042),
        (-0.134, 0.03),
    ]
    ledge = face @ T(y=-0.027)
    cover(s, ledge, BRUSHED, bumper, 0.0037, 0.006, 0.00087)
    cover(s, ledge @ T(z=0.003), ENAMEL, np.asarray(bumper) * (0.984, 0.927), 0.006, 0.005, 0.0013)
    toggles(s, ledge @ T(x=-0.067, z=0.009))
    pressure(s, ledge @ T(x=0.075, z=0.009))
    valve(s, ledge @ T(x=0.007, z=0.009), 0.33)
    slot = face @ T(y=0.044)
    tile(s, slot, NIGHT, 0.241, 0.046, 0.007, 0.007)
    tile(s, slot @ T(x=-0.016, z=0.005), BRUSHED, 0.196, 0.035, 0.005, 0.005)
    tile(s, slot @ T(x=-0.017, z=0.009), SEAL, 0.182, 0.026, 0.004, 0.003)
    # Independent status slits behind ceramic shields.
    for i, lamp in enumerate([EMERALD, PEARL, AMBER]):
        p = slot @ T(x=-0.084 + i * 0.025, z=0.013)
        tile(s, p, PLUG, 0.0197, 0.014, 0.002, 0.0017, 0.00071)
        tile(s, p @ T(z=0.0018), lamp, 0.012, 0.0079, 0.00113, 0.0017, 0.00047)
    tile(s, slot @ T(x=0.026, z=0.013), LENS, 0.076, 0.019, 0.00171, 0.002)
    for i in range(14):
        tile(
            s,
            slot @ T(x=-0.005 + i * 0.00461, z=0.015),
            EMERALD if i < 9 else DARK,
            0.00217,
            0.00841,
            0.00063,
            0.000431,
            0.00019,
        )
    for j in (-1.0, 1.0):
        stud(s, slot @ T(x=0.101, y=j * 0.011, z=0.007), 0.00221)
        p = base @ T(j * 0.149, -0.003, 0.045)
        tile(s, p, BRUSHED, 0.026, 0.092, 0.03, 0.007, 0.00419)
        tile(s, p @ T(z=0.018), ENAMEL, 0.021, 0.081, 0.017, 0.005)
        tile(s, p @ T(z=0.034), NIGHT, 0.013, 0.044, 0.004, 0.002)
        for k in (-1.0, 1.0):
            stud(s, p @ T(y=k * 0.03, z=0.035), 0.00317)
        for x, y in [
            (j * 0.097, -0.078),
            (j * 0.114, 0.072),
            (j * 0.13, 0.012),
            (j * 0.127, -0.043),
        ]:
            stud(s, face @ T(x, y, 0.0), 0.00271, PLUG)
        # Secondary release plates at the upper corners.
        lug = base @ T(0.145 * j, 0.067, 0.036) @ Z(j * 0.41)
        tile(s, lug, DARK, 0.032, 0.069, 0.024, 0.004)
        tile(s, lug @ T(z=0.019), BRUSHED, 0.028, 0.063, 0.016, 0.005)
        tile(s, lug @ T(z=0.034), CERULEAN, 0.019, 0.043, 0.005, 0.002)
        for i in (-1.0, 1.0):
            stud(s, lug @ T(y=0.025 * i, z=0.035), 0.0026)


def port(s, m, open_valve=False):
    turned(
        s,
        m @ X(pi / 2),
        SEAL,
        [(0.0, -0.02), (0.048, -0.02), (0.046, 0.0), (0.044, 0.014), (0.0, 0.014)],
        72,
    )
    for r0, r1, h0, h1, col in [
        (0.021, 0.045, -0.007, 0.003, NIGHT),
        (0.028, 0.039, 0.003, 0.009, BRUSHED),
        (0.019, 0.036, 0.009, 0.013, CERULEAN),
        (0.018, 0.034, 0.013, 0.022, DARK),
        (0.02, 0.033, 0.021, 0.025, CHAMPAGNE),
        (0.018, 0.029, 0.025, 0.031, PLUG),
    ]:
        bezel(s, m @ X(pi / 2), col, r0, r1, h0, h1, 0.00091, 54)
    for i in range(5):
        h = m @ Z(i * tau / 5.0)
        stud(s, h @ T(y=0.041, z=0.003), 0.00241)
        tile(s, h @ T(y=0.034, z=0.013), ENAMEL, 0.009, 0.0041, 0.009)
    if not open_valve:
        disc(s, m @ T(z=0.022), CLOSED, 0.023, 0.01)
        disc(s, m @ T(z=0.032), PEARL, 0.022, 0.0057)
        tile(s, m @ T(z=0.037), DARK, 0.026, 0.007, 0.00191, 0.002)
        tile(s, m @ T(z=0.038), BRUSHED, 0.021, 0.0047, 0.002, 0.0013)


def cooling(s):
    # One continuous corrugated liquid-cooling hose, secured at both ends.
    socket = T(-0.079, -0.492, 0.143) @ Y(-0.07) @ X(0.261)
    port(s, socket, True)
    terminal = T(-0.171, -0.571, 0.082) @ Y(-0.511) @ X(0.309)
    port(s, terminal, True)
    port(s, T(0.089, -0.489, 0.143) @ Y(0.261) @ X(0.097))
    way = polyline(
        [
            point(socket, (0, 0, 0.026)),
            point(socket, (0, 0, 0.078)),
            (-0.102, -0.559, 0.248),
            (-0.151, -0.607, 0.247),
            (-0.196, -0.624, 0.213),
            (-0.222, -0.611, 0.164),
            point(terminal, (0, 0, 0.063)),
            point(terminal, (0, 0, 0.027)),
        ],
        97,
    )
    s.add(pipe(way, 0.01871, 21), I, SILICONE)
    total = distances(way)
    t = np.linspace(0.029, total[-1] - 0.026, 46)
    profile = CubicSpline(total, way)
    for i, u in enumerate(t):
        m = along(profile(u), profile(u, 1), (1.0, 1.0, 0.341))
        s.add(rim(0.092, 26, 6), m @ S(0.01897), BRUSHED if i in (0, 1, 44, 45) else LINE)
    for m in (socket, terminal):
        bezel(s, m @ X(pi / 2), BRUSHED, 0.0141, 0.024, 0.029, 0.054, 0.00127, 54)
        bezel(s, m @ X(pi / 2), CLOSED, 0.0171, 0.0241, 0.044, 0.049, 0.00091, 54)


def safety(s):
    # A running eye around the rail takes the safety lanyard, terminated in
    # a ferrule at each end. It clears the moving loop of the cooling hose.
    clip = T(-0.463, AXIS_Y, AXIS_Z) @ Z(-pi / 2)
    bezel(s, clip, BRUSHED, 0.0174, 0.0261, -0.016, 0.016, 0.00217, 64)
    bezel(s, clip, NIGHT, 0.0247, 0.0271, -0.011, 0.011, 0.0011, 64)
    for sign in (-1.0, 1.0):
        stud(s, clip @ T(y=0.006 * sign, z=0.0271), 0.00297)
    a = v([-0.463, AXIS_Y - 0.049, AXIS_Z - 0.017])
    b = v([-0.182, -0.696, 0.117])
    start = outside(a, v([0.04, -0.96, -0.29]))
    stop = outside(b, v([-0.57, -0.44, 0.329]))
    clevis = outside((-0.15, -0.696, 0.083), (-0.677, 0.0, 0.736))
    tile(s, clevis, DARK, 0.056, 0.049, 0.021, 0.005, 0.003)
    tile(s, clevis @ T(z=0.017), BRUSHED, 0.051, 0.041, 0.013, 0.004)
    tile(s, clevis @ T(z=0.029), PLUG, 0.029, 0.031, 0.013, 0.004)
    for k in (-1.0, 1.0):
        stud(s, clevis @ T(0.019 * k, 0.0, 0.03), 0.00329, BRUSHED)
    for joint in (start, stop):
        tile(s, joint @ T(z=-0.026), PLUG, 0.037, 0.023, 0.029, 0.006, 0.003)
        tile(s, joint @ T(z=-0.012), BRUSHED, 0.031, 0.019, 0.021, 0.005, 0.003)
        bezel(s, joint @ X(pi / 2), CHAMPAGNE, 0.0051, 0.0113, 0.004, 0.021, 0.00171, 44)
        bezel(s, joint @ X(pi / 2), DARK, 0.0031, 0.0097, 0.019, 0.034, 0.00129, 44)
    points = polyline(
        [
            a,
            point(start, (0, 0, 0.039)),
            [-0.433, -0.781, 0.337],
            [-0.374, -0.814, 0.288],
            [-0.287, -0.777, 0.204],
            point(stop, (0, 0, 0.044)),
            b,
        ],
        213,
    )
    s.add(pipe(points, 0.00773, 16), I, CABLE)
    # Helical tracer yarn on the cable sheath.
    p = unit(np.gradient(points, axis=0))
    right = unit(np.cross(p, v([0.31, -0.27, 1.0])))
    left = np.cross(right, p)
    t = distances(points)[:, None] * tau / 0.041
    s.add(pipe(points + 0.00737 * (np.cos(t) * right + np.sin(t) * left), 0.000892, 6), I, REEF)


def rail(s):
    base = T(0.0, AXIS_Y, AXIS_Z) @ Z(-pi / 2)
    s.add(drum(144, 0.0), base @ S(RAIL_R, 1.54, RAIL_R), BRUSHED)
    for side in (-1.0, 1.0):
        for x, w, u, col in [
            (0.171, 0.0141, 0.01667, POLISHED),
            (0.183, 0.0051, 0.01621, NIGHT),
            (0.191, 0.0041, 0.01617, CHAMPAGNE),
            (0.573, 0.021, 0.01681, BALLISTIC),
            (0.594, 0.011, 0.0171, CHAMPAGNE),
            (0.616, 0.027, 0.01731, DARK),
            (0.657, 0.041, 0.0181, POLISHED),
            (0.684, 0.011, 0.01691, CLOSED),
        ]:
            bezel(s, base, col, 0.01497, u, x * side - w * 0.5, x * side + w * 0.5, 0.00041, 76)
        for i in range(5):
            m = base @ T(y=side * (0.133 - i * 0.006))
            bezel(s, m, PLUG, 0.015, 0.01619, -0.00059, 0.00059, 0.00017, 58)
    safety(s)


def systems(s):
    pack(s)
    chest(s)
    cooling(s)
    rail(s)
