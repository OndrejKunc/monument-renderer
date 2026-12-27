"""Wren's crossing, 32-column peristyle, sheet-lead dome and stone lantern."""

from abbey_order import *


def peristyle(s):
    # Three stepped drums and a ring of coupled buttresses under the dome.
    s.add(
        lathe(
            [
                (23.911, 30.36),
                (23.933, 35.81),
                (24.17, 35.936),
                (24.413, 36.269),
                (24.414, 36.564),
                (23.611, 36.778),
                (23.411, 39.161),
                (23.958, 39.421),
                (23.948, 39.933),
                (22.778, 40.119),
                (0.0, 40.115),
            ],
            128,
        ),
        I,
        portland,
    )
    course(
        s,
        I,
        39.706,
        23.89,
        [(-0.219, -0.31), (-0.19, 0.163), (0.031, 0.239), (0.21, 0.17), (0.378, -0.077)],
        lightcut,
        128,
    )
    course(
        s,
        I,
        37.318,
        23.41,
        [(-0.091, 0.02), (-0.064, 0.126), (0.079, 0.107), (0.088, 0.0)],
        weathered,
        112,
    )
    eaves = around(32, 0.5)
    rods(s, eaves, [0.0, 36.51, 23.68], [0.0, 39.899, 23.49], 0.117, darkcut, 6)
    sconces = eaves @ T(y=38.37, z=23.51)
    dress(s, sconces, (0.0, 0.0, 0.0), (0.734, 0.34, 0.561), weathered)
    florette(s, sconces @ T(z=0.27) @ S(0.297), lightcut, darkcut, 6)
    # Deep windows and pilasters behind the outer order. Each fourth bay
    # carries a load-bearing pier with its own tall niche.
    s.add(drum(96, 0.0), T(y=46.667) @ S(17.91, 13.61, 17.91), deep)
    sides = eaves @ T(y=40.116, z=17.916)
    arched(s, sides @ T(y=1.38), 1.713, 8.361, 2)
    dress(s, sides, (0.0, 11.816, 0.0), (2.547, 1.614, 0.356), weathered)
    florette(s, sides @ T(y=11.817, z=0.21) @ S(0.727), lightcut, weathered, 5)
    pier = eaves[::4] @ T(y=40.019, z=19.991)
    dress(s, pier, (0.0, 6.42, 0.0), (4.213, 12.849, 4.52), portland)
    dress(s, pier, (0.0, 6.589, 2.273), (2.439, 10.659, 0.281), darkcut)
    dress(s, pier, (0.0, 6.636, 2.429), (2.18, 10.287, 0.157), coping)
    dress(s, pier, (0.0, 2.059, 2.474), (2.314, 0.692, 0.297), weathered)
    dress(s, pier, (0.0, 9.689, 2.544), (2.392, 0.296, 0.351), portland)
    florette(s, pier @ T(y=10.869, z=2.613) @ S(0.743), lightcut, darkcut, 7)
    a = around(32)
    order(s, a @ T(y=40.038, z=21.706), 1.636, 12.669)
    s.add(
        lathe(
            [
                (17.481, 52.621),
                (22.777, 52.621),
                (22.911, 52.764),
                (22.941, 52.943),
                (22.773, 53.026),
                (22.873, 53.287),
                (23.11, 53.421),
                (23.11, 53.586),
                (22.691, 53.657),
                (22.691, 54.223),
                (23.287, 54.323),
                (23.239, 54.621),
                (23.691, 54.763),
                (23.681, 55.123),
                (23.989, 55.196),
                (23.991, 55.381),
                (16.21, 55.388),
            ],
            128,
        ),
        I,
        lightcut,
    )
    teeth = around(184) @ T(0.0, 54.548, 23.171)
    dress(s, teeth, (0.0, 0.0, 0.0), (0.454, 0.477, 0.664), portland)
    string(s, I, 55.357, 23.971, 0.132, weathered, 128)
    base = a @ T(0.0, 55.431, 22.663)
    dress(s, base, (0.0, 0.68, 0.0), (0.971, 1.413, 0.716), portland)
    dress(s, base, (0.0, 1.361, 0.0), (1.174, 0.271, 0.939), lightcut)
    balustrade(s, eaves @ T(0.0, 55.432, 22.531), 3.637, 1.39)
    course(
        s,
        I,
        55.272,
        17.948,
        [
            (0.0, 0.213),
            (0.23, 0.266),
            (0.411, 0.091),
            (0.571, 0.0),
            (8.804, 0.0),
            (9.033, 0.377),
            (9.874, 0.497),
        ],
        portland,
        112,
    )
    # Small unlit square openings and the paired ribs of the attic drum.
    side = a @ T(0.0, 55.489, 17.939)
    dress(s, side, (0.0, 4.51, 0.114), (0.643, 8.96, 0.594), lightcut)
    dress(s, side, (0.0, 8.54, 0.257), (0.923, 0.231, 0.766), portland)
    pane = eaves @ T(0.0, 62.502, 17.947)
    for z, d, tone in [
        (0.014, 1.869, weathered),
        (0.117, 1.624, lightcut),
        (0.161, 1.311, lantern),
    ]:
        dress(s, pane, (0.0, 0.0, z), (d, d, 0.147), tone)
    dress(s, pane, (0.0, -0.904, 0.138), (1.977, 0.174, 0.519), portland)
    dress(s, pane, (0.0, 0.0, 0.264), (0.071, 1.329, 0.082), ebony)
    string(s, I, 56.941, 17.977, 0.217, lightcut, 104)
    course(
        s,
        I,
        64.451,
        18.177,
        [
            (-0.44, -0.256),
            (-0.186, 0.0),
            (0.017, 0.541),
            (0.241, 0.624),
            (0.347, 0.516),
            (0.621, 1.061),
            (0.839, 1.031),
            (0.927, 0.31),
            (1.041, 0.19),
        ],
        lightcut,
        128,
    )
    string(s, I, 65.312, 19.231, 0.154, weathered, 128)


def lead_dome(s):
    # Each raised roll follows the meridian, bending across several lead
    # courses. Paired beads on its shoulders retain the grazing highlight.
    ry = 21.654
    rx = 18.371
    base = 65.308
    top = 1.293
    t = np.linspace(0.0, top, 57)
    h = base + ry * np.sin(t)
    rr = rx * np.cos(t)
    s.add(lathe(np.c_[rr, h], 192, smoothness=True), I, sheet)
    rib = around(32)
    for dx, r, offset, paint in [
        (0.0, 0.138, 0.053, seam),
        (-0.207, 0.059, 0.034, leadwork),
        (0.207, 0.059, 0.034, leadwork),
    ]:
        path = np.c_[dx * np.cos(t), h + offset * np.sin(t), rr + offset * np.cos(t)]
        wire = ribbon(path, r * (1.0 - 0.249 * np.sin(t)), 7)
        s.add(wire, rib, paint)
    for a0 in np.linspace(0.139, 1.172, 9):
        r = rx * cos(a0)
        s.add(rim(0.025 / r, 144, 4), T(y=base + ry * sin(a0)) @ S(r), leadwork)
    # A shallow raised hatch at the foot of every second seam.
    hatch = around(16, 0.25) @ T(0.0, 66.84, 18.367) @ X(-0.079)
    dress(s, hatch, (0.0, 0.0, 0.0), (1.142, 1.634, 0.267), leadwork)
    dress(s, hatch, (0.0, 0.0, 0.132), (0.811, 1.301, 0.111), charcoal)
    dress(s, hatch, (0.0, 0.817, 0.144), (1.211, 0.154, 0.412), seam)
    rods(s, hatch, [-0.0, -0.613, 0.216], [0.0, 0.69, 0.216], 0.036, leadwork, 5)
    course(
        s,
        I,
        86.032,
        5.697,
        [
            (-0.716, 0.536),
            (-0.357, 0.1),
            (-0.202, 0.061),
            (0.0, -0.216),
            (0.279, -0.198),
            (0.761, -0.301),
            (0.841, -0.597),
        ],
        leadwork,
        88,
    )


def crown(s):
    # The upper lantern is hollow. Its small paired columns and crown
    # remain distinct against the darkest sky.
    for y, r, h, col in [
        (86.872, 5.206, 1.022, weathered),
        (87.378, 5.839, 0.219, lightcut),
        (87.689, 5.976, 0.487, portland),
        (88.013, 5.518, 0.287, leadwork),
        (88.372, 4.043, 0.741, lightcut),
    ]:
        s.add(drum(44, 0.0), T(y=y) @ S(r, h, r), col)
    string(s, I, 87.973, 5.829, 0.161, lightcut, 72)
    balustrade(s, around(16, 0.5) @ T(0.0, 88.069, 5.484), 2.192, 1.067)
    s.add(drum(8, 0.0), around(16) @ T(y=88.636, z=5.571) @ S(0.143, 1.431, 0.143), weathered)
    m = around(8)
    s.add(drum(8, 0.0), T(y=91.711) @ S(2.861, 6.29, 2.861), deep)
    order(s, place(m, [T(x, 88.421, 3.126) for x in (-0.589, 0.589)]), 0.633, 6.16, False)
    arched(s, around(8, 0.5) @ T(0.0, 89.361, 2.717), 1.061, 4.326)
    course(
        s,
        I,
        94.696,
        3.389,
        [
            (-0.369, -0.267),
            (-0.183, 0.219),
            (0.141, 0.457),
            (0.279, 0.541),
            (0.354, 0.211),
            (0.788, 0.111),
            (0.916, 0.417),
            (1.141, 0.879),
            (1.299, 0.977),
            (1.414, -0.377),
        ],
        lightcut,
        16,
    )
    course(
        s,
        I,
        96.478,
        2.681,
        [(-0.671, 0.61), (-0.113, 0.517), (0.091, 0.0), (2.441, 0.0), (2.73, 0.311), (2.97, 0.381)],
        lightcut,
        16,
    )
    top = m @ T(0.0, 97.644, 2.717)
    disc(s, top, 0.694, 0.307, darkcut, 20)
    bezel(s, top @ T(z=0.146), 0.691, 0.133, 0.137, lightcut, 20)
    disc(s, top @ T(z=0.179), 0.503, 0.139, lantern, 18)
    course(
        s,
        I,
        99.114,
        2.919,
        [
            (0.0, 0.237),
            (0.278, 0.436),
            (0.419, 0.411),
            (0.621, 0.0),
            (1.32, -0.113),
            (2.23, -0.431),
            (3.174, -1.167),
            (3.463, -1.824),
            (3.964, -2.16),
        ],
        leadwork,
        32,
    )
    string(s, I, 99.511, 3.191, 0.247, lightcut, 48)
    fin = m @ T(0.0, 95.754, 3.316)
    urn(s, fin, 1.917)
    s.add(drum(20, 0.0), T(y=103.19) @ S(0.647, 1.794, 0.647), portland)
    s.add(ball(32, 16), T(y=104.393) @ S(1.037), gild)
    # The cross must read in silhouette from both three-quarter approaches.
    dress(s, I, (0.0, 107.911, 0.0), (0.451, 6.566, 0.463), leaf, 0.077)
    dress(s, I, (0.0, 109.031, 0.0), (4.49, 0.461, 0.483), leaf, 0.064)
    for x, y in [(-2.251, 109.031), (2.251, 109.031), (0.0, 111.203)]:
        s.add(ball(14, 7), T(x, y, 0.0) @ S(0.274), palegold)
    for y in (105.426, 105.678, 106.191):
        s.add(drum(16, 0.061), T(y=y) @ S(0.539, 0.144, 0.539), gild)


def dome(s):
    peristyle(s)
    lead_dome(s)
    crown(s)
