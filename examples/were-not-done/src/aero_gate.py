"""Eight leaves, four sill rails and one synchronised centre interlock."""

from aero_bay import *


MODULE = 0.25 * APERTURE
PANEL = MODULE + 0.233
HEIGHT = HIGH - DECK


def opening(t):
    # Editorial time compression. The coast is linear. Integrate a cubic
    # speed ramp at either end so position, velocity and acceleration are
    # continuous when the lock meets on the last syllable.
    phase = sat((t - 108.673) / (110.678 - 108.673))
    if t > 130.0:
        phase = 1.0 - sat((t - 139.203) / 2.061)
    ramp = 0.193
    u = min(phase, 1.0 - phase)
    q = min(1.0, u / ramp)
    distance = (ramp * q * q * q * (1.0 - 0.5 * q) + max(0.0, u - ramp)) / (1.0 - ramp)
    return 1.0 - distance if phase < 0.5 else distance


def gate_leaf(s, k, lane):
    # The leading carriage pulls each following leaf at a successively
    # lower speed. Relative overlap stays positive through the whole move.
    def motion(c):
        x = MODULE * (lane + (4 - lane) * opening(c.t))
        return T(k * x, DECK, FRONT + 0.527 * lane) @ S(k, 1.0, 1.0)

    root = s.parent
    s.under(s.group(motion))
    mid = 0.5 * PANEL
    h = HEIGHT * 0.5
    skin = mat("4b6172", 0.657, 0.397, 0.0, 0.0, 344, lane, 1.0)
    s.box((mid, h, 0.0), (PANEL, HEIGHT - 0.127, 0.159), skin, 0.002)
    # Material folds and rivet battens, stiffened horizontal joints and
    # cross-brace clevises, bolted into the two edge channels.
    x = np.arange(0.213, PANEL - 0.19, 0.136)
    z = series(np.stack((x, x * 0.0 + h, x * 0.0 - 0.089), axis=-1))
    s.add(cube(0.0), z @ S(0.059, HEIGHT - 0.49, 0.031), beams)
    for x0 in (0.107, PANEL - 0.107):
        m = T(x0, h, -0.127)
        girder(s, m @ Z(pi * 0.5), HEIGHT - 0.103, 0.187, 0.241, soffit)
        s.add(cube(0.0), m @ T(0.0, 0.0, -0.116) @ S(0.191, HEIGHT - 0.141, 0.047), sheet)
    top = np.linspace(0.364, HEIGHT - 0.381, 5)
    y = 0.5 * (top[:-1] + top[1:])
    for yy in top:
        m = T(mid, yy, -0.143)
        girder(s, m, PANEL - 0.124, 0.219, 0.163, beams)
        s.add(cube(0.0), m @ T(0.0, 0.064, -0.074) @ S(PANEL - 0.17, 0.031, 0.067), decking)
        for i in (-1, 1):
            p = m @ T(i * (mid - 0.227), 0.0, -0.089)
            s.add(cube(0.0), p @ S(0.347, 0.437, 0.079), soffit)
            screw(
                s,
                [p @ T(x, y, -0.041) @ Y(pi) for x in (-0.104, 0.104) for y in (-0.117, 0.117)],
                0.028,
                nickel,
                8,
            )
    for j, yy in enumerate(y):
        dy = (top[1] - top[0]) * 0.5 - 0.119
        m = T(mid, yy, -0.151)
        if j == 2:
            # Inspection glazing, no unbacked holes through the sound seal.
            s.add(cube(0.031, 1), m @ S(PANEL - 0.746, 1.411, 0.111), graphite)
            s.add(
                cube(0.037, 1), m @ T(0.0, 0.0, -0.057) @ S(PANEL - 0.871, 1.247, 0.067), membrane
            )
            for x0 in (-0.891, 0.0, 0.891):
                s.add(cube(0.0), m @ T(x0, 0.0, -0.106) @ S(0.067, 1.257, 0.073), stainless)
            s.add(cube(0.0), m @ T(0.0, -0.718, -0.07) @ S(PANEL - 0.596, 0.071, 0.163), sheet)
            s.add(cube(0.0), m @ T(0.0, 0.747, -0.071) @ S(2.167, 0.047, 0.147), cool_light)
        else:
            sign = 1 if (lane + j) % 2 == 0 else -1
            base = (-mid + 0.241, -sign * dy, 0.0)
            end = (mid - 0.241, sign * dy, 0.0)
            span = hypot(2.0 * (mid - 0.241), 2.0 * dy)
            girder(s, m @ station(base, end, 0.5), span, 0.131, 0.119, decking)
    # The sealed pressure bands are visible alongside the moving rail.
    s.box((mid, 0.139, -0.143), (PANEL - 0.017, 0.216, 0.211), nitrile, 0.013)
    # Wiping strips are carried just inboard of the first rail and meet
    # at a butt joint below the central pressure band at full closure.
    s.box((mid, 0.077, -0.231), (PANEL, 0.153, 0.073), nitrile, 0.017)
    s.box((mid, HEIGHT - 0.163, -0.141), (PANEL - 0.147, 0.147, 0.207), nitrile, 0.013)
    for x0 in (0.613, PANEL - 0.613):
        p = T(x0, 0.193, 0.0)
        s.add(drum(24, 0.023), p @ X(pi / 2.0) @ S(0.169, 0.117, 0.169), graphite)
        s.add(
            drum(12, 0.037),
            p @ T(0.0, 0.0, -0.084) @ X(pi / 2.0) @ S(0.083, 0.041, 0.083),
            titanium,
        )
    s.box((mid, 0.824, -0.221), (3.183, 0.391, 0.181), inkblue, 0.041)
    s.box((mid, 0.841, -0.32), (3.076, 0.071, 0.041), cool_light, 0.019)
    s.box((mid, 0.763, -0.321), (3.079, 0.023, 0.023), stainless, 0.031)
    if lane == 0:
        # A guard edge, two redundant safety strips, a photoeye at shin
        # height, movement beacons and castellated centre latch housings.
        s.box((0.083, h, -0.143), (0.166, HEIGHT - 0.076, 0.439), nitrile, 0.013)
        s.box((0.193, h, -0.266), (0.154, HEIGHT - 0.177, 0.327), panel_blue, 0.009)
        s.box((0.296, h, -0.277), (0.041, HEIGHT - 0.241, 0.117), warning, 0.0)
        s.box((0.174, h, -0.437), (0.051, HEIGHT - 0.291, 0.023), strobe, 0.011)
        s.box((0.069, h, -0.373), (0.017, HEIGHT - 0.29, 0.031), stainless, 0.009)
        for yy in (1.327, 4.416, 7.627, 11.114, 13.13):
            m = T(0.294, yy, -0.417)
            s.add(cube(0.073, 1), m @ S(0.557, 0.374, 0.207), inkblue)
            s.add(cube(0.066, 1), m @ T(0.041, 0.0, -0.109) @ S(0.431, 0.254, 0.067), decking)
            s.add(cube(0.089, 1), m @ T(0.078, 0.0, -0.139) @ S(0.261, 0.141, 0.113), strobe)
            for i in (-1, 1):
                screw(s, m @ T(-0.117, 0.089 * i, -0.143) @ Y(pi), 0.022, graphite)
        for i in range(25):
            p = T(0.367, 1.146 + i * 0.511, -0.174)
            s.add(cube(0.0), p @ Z(-0.414) @ S(0.081, 0.314, 0.03), warning)
    s.under(root)


def header(s):
    h = 0.5 * (16.673 - HIGH)
    # The pocket carries the outer track. Inboard cabinets and guide bars
    # leave room behind them for each folded stack.
    for k in (-1, 1):
        m = T(k * (APERTURE + 0.5 * (WIDTH - APERTURE)), DECK, FRONT - 0.447)
        s.add(
            cube(0.0),
            m @ T(0.0, 0.5 * HEIGHT, 0.0) @ S(WIDTH - APERTURE + 0.114, HEIGHT, 0.331),
            soffit,
        )
        s.add(
            cube(0.0),
            m @ T(0.0, 0.5 * HEIGHT, 3.019) @ S(WIDTH - APERTURE + 0.574, HEIGHT, 0.373),
            soffit,
        )
        for j in range(5):
            base = m @ T(k * (j - 2.0) * 1.51, 0.5 * HEIGHT, -0.281)
            girder(s, base @ Z(pi / 2.0), HEIGHT, 0.294, 0.311, beams)
        m1 = T(k * APERTURE, DECK, FRONT - 0.847)
        s.add(cube(0.0), m1 @ T(0.0, HEIGHT * 0.5) @ S(0.454, HEIGHT, 0.83), oxide)
        for x in (-0.171, 0.171):
            s.add(cube(0.0), m1 @ T(x, 0.5 * HEIGHT, -0.417) @ S(0.073, HEIGHT, 0.113), warning)
        for y in np.arange(0.47, HEIGHT, 0.771):
            p = m1 @ T(0.0, y, -0.463)
            s.add(cube(0.0), p @ Z(-k * 0.477) @ S(0.101, 0.437, 0.0431), warning)
        s.add(cube(0.047), m1 @ T(0.0, 3.161, -0.467) @ S(0.489, 1.217, 0.334), inkblue)
        for j, coat in enumerate((strobe, caution, exit_lamp)):
            s.add(
                drum(28, 0.087),
                m1 @ T(0.0, 3.56 - 0.39 * j, -0.651) @ X(pi / 2) @ S(0.173, 0.127, 0.173),
                coat,
            )
        chromatic_panels(s, m @ T(0.0, 1.961, -0.267), 3.341, 3.914, 0.091, panel_blue)
        s.add(cube(0.0), m @ T(0.0, 3.484, -0.373) @ S(2.281, 0.079, 0.087), exit_lamp)
        s.add(cube(0.047), m @ T(0.0, 1.69, -0.371) @ S(2.161, 3.27, 0.113), decking)
        s.add(cube(0.047), m @ T(0.0, 2.117, -0.47) @ S(1.717, 0.613, 0.089), membrane)
    s.box((0.0, HIGH + h, FRONT + 0.447), (49.18, 2.0 * h, 3.041), panel_blue, 0.0)
    # Aperture head carries a full-depth rail, bridge and acoustic baffles.
    for j in range(4):
        girder(s, T(0.0, HIGH + 0.111, FRONT + j * 0.527), 41.84, 0.339, 0.481, decking)
    girder(s, T(0.0, HIGH + 0.577, FRONT - 1.339), 41.786, 0.971, 0.947, beams)
    s.box((0.0, HIGH + 0.131, FRONT - 1.84), (40.71, 0.196, 0.137), graphite, 0.0)
    for x in np.linspace(-17.826, 17.826, 12):
        s.box((x, HIGH + 0.133, FRONT - 1.907), (2.817, 0.079, 0.093), work_light, 0.0)
    s.box((0.0, HIGH + 1.861, FRONT - 1.231), (15.39, 1.664, 0.563), soffit, 0.023)
    s.box((0.0, HIGH + 1.873, FRONT - 1.563), (14.987, 1.537, 0.193), navy, 0.037)
    mark(
        s, "EUROPA", T(0.0, HIGH + 1.871, FRONT - 1.673) @ Y(pi), 5.337, 0.817, enamel, 0.217, 0.024
    )
    for k in (-1, 1):
        for j in range(4):
            s.box(
                (k * (4.931 + 0.531 * j), HIGH + 1.883, FRONT - 1.681),
                (0.159, 0.783, 0.051),
                warning if j == 0 else decking,
                0.0,
                Z(-0.37),
            )
    s.box((0.0, 16.513, FRONT + 0.23), (48.54, 0.793, 2.7), soffit, 0.0)
    gable = solid([(-WIDTH, 16.141), (0.0, CROWN), (WIDTH, 16.141)], 0.411)
    s.add(gable, T(0.0, 0.0, FRONT), soffit)
    for k in (-1, 1):
        guard(s, T(k * 14.43, HIGH + 1.163, FRONT - 1.869), 12.07, 0.973, 1.207, 0.024)


def gate(s):
    header(s)
    for k in (-1, 1):
        for j in range(4):
            gate_leaf(s, k, j)
