"""St Paul's. The camera clears the transept, then faces the portico."""

from abbey_order import *
from abbey_dome import dome
from abbey_portico import floral_panel, west_front
from abbey_city import cityscape
from abbey_streets import planes, railings
from abbey_lights import barrage
from abbey_quay import gas_lamps


def side_bays(s, m, w, n):
    # A full pair of orders on each façade, with relief between the upper
    # windows and stone balusters connecting the projecting terminal bays.
    for y, h, depth, tone in [
        (1.463, 2.911, 1.127, weathered),
        (2.987, 0.311, 1.442, portland),
        (3.341, 0.371, 1.119, lightcut),
        (4.187, 1.211, 0.379, coping),
        (4.916, 0.194, 0.871, lightcut),
        (19.431, 0.767, 0.577, portland),
        (19.913, 0.376, 0.86, lightcut),
        (34.14, 0.443, 0.681, portland),
    ]:
        dress(s, m, (0.0, y, 0.0), (w + depth * 0.77, h, depth), tone)
    frieze(s, m @ T(y=16.714, z=0.301), w, 2.31)
    frieze(s, m @ T(y=31.861, z=0.338), w, 2.19, True)
    bays = place(m, [T(x=0.5 * w - w * (i + 0.5) / n) for i in range(n)])
    columns = place(m, [T(x=0.5 * w - w * i / n) for i in range(n + 1)])
    arched(s, bays @ T(y=5.341, z=0.114), 2.709, 8.739, 3)
    floral_panel(s, bays @ T(y=15.543, z=0.112), 4.37, 1.603)
    pilaster(s, columns @ T(y=3.339, z=0.451), 1.368, 13.64)
    pilaster(s, columns @ T(y=20.126, z=0.371), 1.217, 11.917)
    upper = bays @ T(0.0, 22.991, 0.084)
    dress(s, upper, (0.0, 2.849, 0.0), (3.19, 5.673, 0.241), darkcut)
    dress(s, upper, (0.0, 2.907, 0.126), (2.877, 5.407, 0.166), weathered)
    dress(s, upper, (0.0, 0.0, 0.213), (4.103, 0.277, 0.594), lightcut)
    dress(s, upper, (0.0, 5.729, 0.214), (3.954, 0.359, 0.641), portland)
    pilaster(s, place(upper, [T(x=-1.751, z=0.189), T(x=1.751, z=0.189)]), 0.371, 5.74)
    pediment(s, upper @ T(y=5.984, z=0.447), 4.169, 1.17, 0.617)
    balustrade(s, bays @ T(y=34.189, z=0.331), w / n - 0.697, 1.193)
    dress(s, columns, (0.0, 34.779, 0.341), (0.911, 1.276, 0.897), lightcut)
    dress(s, columns, (0.0, 35.501, 0.336), (1.131, 0.176, 1.133), weathered)


def long_arm(s):
    # The nave and choir, their lower, lead-roofed aisles and a rounded apse.
    dress(s, I, (0.0, 16.91, -8.661), (38.72, 33.821, 134.417), portland)
    dress(s, I, (0.0, 30.491, -7.917), (16.868, 10.321, 137.341), darkcut)
    folded_roof(s, T(z=-6.531) @ Y(0.5 * pi), 142.41, 17.392, 34.866, 3.719, sheet, 0.993)
    ribs = place(I, [T(z=z) for z in np.linspace(-75.63, 60.87, 82)])
    for sign in (-1, 1):
        m = T(x=19.358 * sign) @ Y(sign * pi * 0.5)
        side_bays(s, m @ T(x=-34.573 * sign), 30.347, 4)
        side_bays(s, m @ T(x=47.653 * sign), 55.62, 7)
        rods(s, ribs, [0.0, 38.633, 0.0], [8.614 * sign, 34.853, 0.0], 0.057, seam, 5)
        dress(s, I, (sign * 13.4, 33.964, -8.071), (10.669, 0.214, 135.316), leadwork)
        spokes = place(I, [T(x=sign * 13.749, z=z) for z in np.linspace(-73.0, 52.0, 39)])
        dress(s, spokes, (0.0, 34.113, 0.0), (10.777, 0.124, 0.179), seam)
    apse = T(0.0, 0.0, -74.268)
    s.add(drum(40, 0.0), apse @ T(y=16.799) @ S(9.936, 33.607, 9.936), portland)
    for y, h, r, col in [
        (2.816, 0.334, 10.772, weathered),
        (17.431, 1.736, 10.489, lightcut),
        (33.141, 1.837, 10.614, portland),
    ]:
        s.add(drum(40, 0.0), apse @ T(y=y) @ S(r, h, r), col)
    rear = place(apse, [Y(pi * 0.5 + i * pi / 6.0) @ T(z=9.769) for i in range(7)])
    arched(s, rear @ T(y=4.84), 1.718, 9.575)
    arched(s, rear @ T(y=21.413), 1.339, 7.931)


def transepts(s):
    # Wren's semicircular entrance porticoes, under paired upper pediments.
    dress(s, I, (0.0, 16.978, 0.0), (72.492, 33.968, 39.642), portland)
    folded_roof(s, I, 71.69, 16.46, 34.136, 3.314, sheet, 0.946)
    arms = place(I, [Y(sign * pi * 0.5) @ T(z=36.216) for sign in (-1, 1)])
    lateral = place(
        I,
        [T(x, 0.0, z) @ Y(a) for x in (-27.921, 27.921) for z, a in [(19.821, 0.0), (-19.821, pi)]],
    )
    side_bays(s, lateral, 16.469, 2)
    side_bays(s, arms, 39.417, 5)
    for y, h, r, col in [
        (3.198, 0.271, 8.814, portland),
        (16.872, 0.431, 8.323, weathered),
        (17.316, 0.371, 8.677, portland),
        (17.891, 0.831, 8.51, lightcut),
        (18.394, 0.283, 8.894, portland),
        (18.823, 0.631, 9.121, weathered),
        (19.135, 0.171, 9.13, sheet),
    ]:
        s.add(drum(48, 0.0), arms @ T(y=y) @ S(r, h, r), col)
    for i in range(13):
        r = 12.841 - 0.36 * i
        s.add(drum(42, 0.0), arms @ T(y=0.117 * (i + 1)) @ S(r, 0.234 * (i + 1), r), coping)
    cols = place(arms, [Y(a) @ T(y=3.024, z=7.283) for a in np.linspace(-1.312, 1.312, 6)])
    order(s, cols, 1.357, 13.713, False)
    deck = place(arms, [Y(a) @ T(y=19.071, z=8.621) for a in np.linspace(-1.48, 1.48, 10)])
    balustrade(s, deck, 2.818, 1.026)
    dress(s, arms, (0.0, 24.836, 0.841), (16.143, 16.191, 1.314), portland)
    paired = place(arms, [T(x, 19.617, 1.623) for x in (-7.068, -5.341, 5.341, 7.068)])
    order(s, paired, 1.237, 12.48, False)
    arched(s, arms @ T(y=20.814, z=1.527), 3.548, 9.221, 5)
    frieze(s, arms @ T(y=31.961, z=1.647), 16.834, 1.961, True)
    pediment(s, arms @ T(y=34.028, z=2.381), 17.963, 3.533, 2.731)
    florette(s, arms @ T(y=35.824, z=2.531) @ S(1.121), lightcut, weathered, 6)
    for x in (-7.614, 0.0, 7.614):
        carved(s, arms @ T(x, 34.719 if x else 38.114, 2.257), 2.687, 1 if x >= 0.0 else -1)
    # Stone haunches tie the cylinder to the crossing below.
    s.add(
        lathe(
            [(28.29, 31.72), (28.338, 33.967), (27.773, 34.14), (24.13, 36.071), (23.187, 36.139)],
            32,
        ),
        I,
        sheet,
    )
    line = around(32)
    rods(s, line, [0.0, 33.963, 28.28], [0.0, 36.112, 23.91], 0.127, seam, 6)


def precinct(s):
    # The lower street enters the frame in a few vertical samples.
    dress(s, I, (0.0, -0.309, 0.0), (1832.0, 0.524, 1872.0), darkcut)
    dress(s, I, (0.0, -0.084, 0.0), (103.173, 0.161, 186.151), coping)
    for sign in (-1, 1):
        railings(s, T(50.147 * sign, 0.0, 89.433) @ Y(pi * 0.5), 5.24, 34)
        railings(s, T(36.322 * sign, 0.0, 88.087), 5.138, 3)
        gas_lamps(
            s,
            place(
                I,
                [
                    T(x, y, z)
                    for x, y, z in [
                        (36.77 * sign, 0.0, 84.0),
                        (34.17 * sign, 0.0, 76.8),
                        (48.437 * sign, 0.0, 67.1),
                        (49.13 * sign, 0.0, 53.42),
                    ]
                ],
            ),
        )
    trees = [
        (sign * x, z)
        for sign in (-1, 1)
        for x, z in [
            (33.12, 47.51),
            (41.29, 57.22),
            (32.157, 62.12),
            (36.311, 39.09),
            (28.07, 29.3),
            (41.68, -29.17),
            (36.21, -33.16),
            (38.41, -58.72),
            (43.61, -41.82),
        ]
    ]
    planes(s, trees, 421)


def cathedral(s):
    long_arm(s)
    transepts(s)
    west_front(s)
    dome(s)


def stpaul(small=False):
    s = Scene(small)
    cathedral(s)
    precinct(s)
    cityscape(s, True)
    barrage(s, True)
    return s
