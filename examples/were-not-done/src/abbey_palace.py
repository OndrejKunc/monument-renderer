"""The Palace on the north bank, dark windows under the roofline."""

from abbey_tower import canopy, crosshead, ledge
from abbey_detail import *


def great_window(s, m, wide=False, upper=False):
    # Three-light window. A succession of shallow steps, a transom and
    # stone mullions stand in front of the glazing and cast real shadows.
    w = 2.867 if wide else 2.419
    h = 6.063 if wide else 4.712
    if upper:
        h = 3.538
    dress(s, m, (0.0, 0.481 * h, -0.021), (w + 0.321, h + 0.231, 0.199), drip)
    dress(s, m, (0.0, 0.5 * h, 0.068), (w, h, 0.078), lantern)
    bays = place(m, [T(k * w / 3.0, 0.0, 0.164) for k in (-1, 0, 1)])
    span = w / 3.0 - 0.042
    rim = place(m, [T(x, 0.0, 0.151) for x in (-w * 0.527, w * 0.527)])
    dress(s, rim, (0.0, h * 0.507, 0.0), (0.129, h * 1.013, 0.289), dressed)
    dress(s, m, (0.0, h + 0.062, 0.171), (w + 0.378, 0.174, 0.329), dressed)
    dress(s, m, (0.0, h + 0.198, 0.214), (w + 0.467, 0.101, 0.424), cliff)
    dress(s, m, (0.0, -0.076, 0.234), (w + 0.316, 0.164, 0.484), dressed)
    dress(s, m, (0.0, -0.207, 0.126), (w + 0.293, 0.091, 0.267), drip)
    s.add(lancet(0.141, 0.897, h - 0.917, 5), bays @ S(span * 0.5, 1.0, 0.616), cliff)
    dress(s, m, (0.0, h * 0.561, 0.181), (w, 0.094, 0.291), cliff)
    if not upper:
        for y in (0.238, 0.741):
            dress(s, m, (0.0, h * y, 0.127), (w, 0.047, 0.149), drip)
        dress(s, bays, (0.0, 0.317 * h, 0.149), (0.051, 0.59 * h, 0.093), drip)
    if wide:
        flare = place(bays, [T(0.183 * k, 0.663 * h, 0.097) for k in (-1, 1)])
        s.add(lancet(0.27, 0.384, h * 0.192, 4), flare @ S(0.181, 1.0, 0.383), dressed)
        bezel(s, bays @ T(y=h * 0.917, z=0.088), 0.166, 0.051, 0.157, dressed, 10)


def pinnacled_bay(s, m, w, h):
    # Tall square lanterns divide the long river frontage.
    dress(s, m, (0.0, h * 0.5, -w * 0.5), (w, h, w), cliff, 0.0)
    sides = place(m @ T(z=-w * 0.5), around(4)) @ T(z=w * 0.5)
    ms = place(sides, [T(k * w * 0.209, 0.0, 0.04) for k in (-1, 1)])
    for i, y in enumerate((4.777, 12.129, 19.786)):
        great_window(s, ms @ T(y=y), True)
    inner = place(sides, [T(x, 0.0, 0.0) for x in (-w * 0.427, 0.0, w * 0.427)])
    dress(s, inner, (0.0, h * 0.481, 0.131), (0.254, h * 0.962, 0.352), dressed)
    dress(s, inner, (0.0, h * 0.48, 0.341), (0.122, h * 0.959, 0.181), cliff)
    for y, h0, d in [
        (3.71, 0.411, 0.41),
        (4.221, 0.199, 0.507),
        (11.31, 0.327, 0.371),
        (11.577, 0.091, 0.424),
        (18.813, 0.326, 0.403),
        (19.112, 0.113, 0.491),
        (26.606, 0.42, 0.593),
        (27.203, 0.109, 0.539),
        (h - 0.376, 0.426, 0.383),
        (h, 0.23, 0.47),
    ]:
        dress(s, sides, (0.0, y, 0.034), (w + d, h0, 2.0 * d), dressed)
    panes = place(sides, [T(x, 27.437, 0.067) for x in np.linspace(-w * 0.419, w * 0.419, 9)])
    canopy(s, panes, w * 0.082, 1.971, cliff, dressed, False)
    corners = place(
        m, [T(k * (0.5 * w - 0.41), 0.0, z) for k in (-1, 1) for z in (-0.351, -w + 0.351)]
    )
    s.add(drum(8, 0.0), corners @ T(y=h * 0.5) @ S(0.937, h + 1.52, 0.937), cliff)
    for y in (4.39, 11.43, 18.96, 26.541, 29.52, 30.155):
        s.add(drum(8, 0.072), corners @ T(y=y) @ S(1.071, 0.39, 1.071), dressed)
    s.add(drum(8, 0.0), corners @ T(y=h + 2.35) @ S(0.717, 4.412, 0.717), drip)
    shell = place(corners, around(6)) @ T(0.0, h + 2.36, 0.71)
    s.add(drum(7, 0.0), shell @ S(0.092, 4.861, 0.092), dressed)
    s.add(drum(8, 0.031), corners @ T(y=h + 4.376) @ S(0.917, 0.369, 0.917), dressed)
    pinnacles(s, corners @ T(y=h + 4.456), 7.51, dressed, False)
    # A slate cap, crocketed balustrade and ventilator over the bay.
    s.add(
        square_profile(
            [
                (h - 0.02, w * 0.511),
                (h + 1.531, w * 0.399),
                (h + 5.661, w * 0.314),
                (h + 5.73, w * 0.318),
                (h + 5.83, w * 0.313),
            ]
        ),
        m @ T(z=-0.5 * w),
        zinc,
    )
    dress(s, m, (0.0, h + 5.894, -w * 0.5), (w * 0.63, 0.313, w * 0.63), leadwork)
    crests = place(sides, [T(x, h - 0.16, 0.023) for x in np.linspace(-w * 0.387, w * 0.387, 12)])
    pinnacles(s, crests, 1.68, dressed)
    dress(s, sides, (0.0, h + 0.329, 0.079), (w, 0.116, 0.147), cliff)
    for k in (-1, 1):
        dress(s, m, (k * 1.36, h + 6.48, -w * 0.5), (0.872, 1.54, 1.128), drip)


def victoria(s):
    # The stone roof lanterns and Victoria Tower rise behind the west wing.
    m = T(-241.0, 0.0, -39.0)
    sides = around(4) @ T(z=12.189)
    tower = m @ sides
    dress(s, m, (0.0, 45.0, 0.0), (24.12, 90.0, 24.12), cliff)
    ribs = place(tower, [T(x, 0.0, -0.121) for x in np.linspace(-11.432, 11.432, 8)])
    dress(s, ribs, (0.0, 45.21, 0.171), (0.786, 90.422, 0.88), dressed)
    for y in (2.0, 23.61, 46.94, 68.12, 87.437, 89.961):
        dress(s, tower, (0.0, y, 0.0), (25.419, 0.96, 1.327), dressed)
        dress(s, tower, (0.0, y + 0.61, 0.031), (26.174, 0.241, 1.81), drip)
    win = place(
        tower,
        [T(x, y, 0.0) for x in np.linspace(-9.632, 9.632, 7) for y in (6.36, 26.5, 50.0, 71.22)],
    )
    canopy(s, win, 2.38, 14.971, dressed, drip)
    dress(s, win, (0.0, 5.531, 0.111), (0.136, 11.071, 0.222), dressed)
    peaks = place(m, [T(x, 0.0, z) for x in (-11.91, 11.91) for z in (-11.91, 11.91)])
    s.add(drum(8, 0.0), peaks @ T(y=46.0) @ S(1.614, 92.0, 1.614), cliff)
    s.add(drum(8, 0.053), peaks @ T(y=91.73) @ S(1.816, 0.67, 1.816), dressed)
    pinnacles(s, peaks @ T(y=92.049), 10.263, dressed, False)
    top = place(tower, [T(x, 90.12, -0.17) for x in np.linspace(-10.213, 10.213, 13)])
    pinnacles(s, top, 4.061, dressed)
    dress(s, tower, (0.0, 91.49, 0.0), (24.66, 0.25, 0.441), cliff)
    dress(s, m, (0.0, 90.34, 0.0), (23.261, 1.962, 23.261), zinc)
    rods(s, m, [0.0, 90.51, 0.0], [0.0, 120.129, 0.0], 0.148, tarnish, 12)
    # The open, octagonal central spire is visibly different from Big Ben.
    m = T(-124.0, 0.0, -42.25)
    s.add(
        lathe(
            [
                (7.2, 0.0),
                (7.2, 45.41),
                (7.821, 45.803),
                (7.786, 46.42),
                (6.89, 47.318),
                (6.79, 54.53),
                (7.17, 55.62),
                (6.213, 56.31),
                (3.69, 69.43),
                (0.331, 87.913),
            ],
            8,
        ),
        m,
        drip,
    )
    sides = m @ around(8)
    canopy(s, sides @ T(0.0, 46.491, 6.42), 3.657, 8.36, dressed, cliff, True)
    for j in (0.0, 0.47, -0.47):
        rods(s, sides, [j * 4.82, 55.441, 6.41], [j * 0.254, 87.79, 0.335], 0.13, dressed, 7)
    for y, r in [
        (49.0, 6.95),
        (54.95, 7.223),
        (59.0, 6.347),
        (64.25, 5.37),
        (69.44, 4.13),
        (76.611, 2.837),
        (80.37, 2.118),
    ]:
        s.add(drum(8, 0.0), m @ T(y=y) @ S(r, 0.454, r), dressed)
    s.add(drum(8, 0.0), sides @ T(y=41.0, z=7.073) @ S(0.584, 31.72, 0.584), cliff)
    pinnacles(s, sides @ T(y=54.66, z=6.934), 9.12, dressed)
    crosshead(s, m @ T(y=87.54), 4.133, gild)


def palace(s):
    # A staggered run of long shared wings, five projecting pavilions,
    # recessed bays, tracery over the mansards and squat ventilation stacks.
    wing = place(I, [T(-29.37 - 45.28 * i, 0.0, -9.6) for i in range(5)])
    dress(s, wing, (0.0, 13.07, -17.281), (45.31, 26.18, 34.67), cliff)
    dress(s, wing, (0.0, 2.0, -17.132), (45.447, 4.0, 35.298), drip)
    for y, h, d, col in [
        (3.12, 0.28, 0.671, drip),
        (3.449, 0.36, 0.991, dressed),
        (4.21, 0.171, 0.791, cliff),
        (10.13, 0.37, 0.756, drip),
        (10.551, 0.224, 0.876, dressed),
        (16.96, 0.367, 0.673, cliff),
        (17.318, 0.116, 0.89, dressed),
        (22.561, 0.322, 0.721, drip),
        (22.857, 0.168, 0.939, dressed),
        (24.836, 0.131, 0.813, cliff),
        (25.218, 0.352, 0.736, dressed),
        (26.183, 0.311, 0.912, dressed),
    ]:
        dress(s, wing, (0.0, y, 0.0), (45.361, h, d), col)
    bays = place(wing, [T(x, 0.0, 0.091) for x in np.linspace(-19.1, 19.1, 12)])
    for y in (4.727, 11.58, 18.197):
        great_window(s, bays @ T(y=y), False, y > 18.0)
    buttress = place(wing, [T(x, 0.0, 0.371) for x in np.linspace(-20.836, 20.836, 13)])
    dress(s, buttress, (0.0, 14.977, 0.043), (0.419, 22.882, 0.894), cliff)
    dress(s, buttress, (0.0, 15.731, 0.467), (0.126, 21.123, 0.207), dressed)
    crest = place(bays, [T(i, 23.321, 0.243) for i in (-0.941, 0.0, 0.941)])
    canopy(s, crest, 0.89, 1.466, drip, cliff)
    pinnacles(s, buttress @ T(0.0, 25.656, 0.211), 3.731, dressed)
    # Rail and high roofs recede behind chimneys along the embankment.
    folded_roof(s, wing @ T(z=-7.0), 45.4, 14.6, 25.687, 5.832, zinc, 0.961)
    folded_roof(s, wing @ T(z=-25.19), 45.4, 17.92, 25.471, 4.81, zinc, 0.854)
    chimneys = place(wing, [T(t, 25.976, -4.71) for t in np.arange(-19.5, 20.1, 6.14)])
    dress(s, chimneys, (0.0, 3.319, 0.0), (1.286, 6.718, 1.629), drip)
    dress(s, chimneys, (0.0, 6.424, 0.0), (1.479, 0.479, 1.862), cliff)
    shafts = place(chimneys, [T(i, 6.937, 0.0) for i in (-0.451, 0.451)])
    s.add(drum(7, 0), shafts @ S(0.248, 0.811, 0.247), drip)
    for x in (-4.65, 4.337):
        folded_roof(s, T(x, 0.0, -27.0), 10.167, 22.0, 27.211, 6.811, zinc, 0.199)
    dress(s, I, (-0.156, 13.681, -22.961), (19.281, 27.362, 34.328), drip)
    facings = place(T(-0.156, 0.0, -22.961), [T(z=17.16), Y(pi * 0.5) @ T(z=9.639)])
    for y in (4.72, 11.917, 19.271):
        great_window(s, place(facings, [T(x, y, 0.031) for x in np.linspace(-7.523, 7.523, 5)]))
        dress(s, facings, (0.0, y - 0.537, 0.0), (19.81, 0.346, 0.81), dressed)
    dress(s, I, (-0.156, 27.171, -22.961), (20.13, 0.377, 35.86), cliff)
    p = place(I, [T(9.23, 0.0, z) for z in np.linspace(-39.52, -6.216, 8)])
    dress(s, p, (0.0, 13.614, 0.0), (1.286, 27.227, 1.116), cliff)
    pinnacles(s, p @ T(y=26.92), 3.7, dressed)
    small = place(I, [T(-23.3 - 45.28 * j, 0.0, -5.514) for j in range(5)])
    pinnacled_bay(s, small, 10.416, 30.124)
    victoria(s)
