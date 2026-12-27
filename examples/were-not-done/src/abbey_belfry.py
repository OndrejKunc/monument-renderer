"""Paired Baroque west towers. A clock in one oculus, a deep reveal in the other."""

from abbey_order import *
from abbey_dial import numerals


def clock(s, m):
    face = m @ T(z=0.239)
    disc(s, face, 2.788, 0.387, ebony, 40)
    bezel(s, face @ T(z=0.183), 2.483, 0.079, 0.081, palegold, 48)
    bezel(s, face @ T(z=0.197), 1.714, 0.053, 0.074, palegold, 48)
    s.add(numerals(), face @ T(z=0.223) @ S(0.906), leaf)
    dress(
        s, place(face @ T(z=0.233), radial(60)), (0.0, 2.636, 0.0), (0.046, 0.174, 0.094), tarnish
    )
    for hour, r, w, z in [(10.133 / 12.0, 1.776, 0.194, 0.346), (8.0 / 60.0, 2.402, 0.128, 0.456)]:
        hand = face @ T(z=z) @ Z(-tau * hour)
        dress(s, hand, (0.0, r * 0.351, 0.0), (w, r * 1.287, 0.139), leaf)
        s.add(
            solid([(-w, -0.184), (0.0, -0.457), (w, -0.184), (0.0, 0.137)], 0.171),
            hand @ T(y=r - 0.121),
            leaf,
        )
    disc(s, face @ T(z=0.549), 0.247, 0.118, gild, 16)


def belltower(s, frame, clockwise):
    # A shallow pediment over a circular hood. The outer clock ring rises
    # above the cheeks of the rectangular base.
    sides = frame @ around(4) @ T(0.0, 39.981, 5.442)
    # Each opening is actually cut in the tower. The north tower's eye
    # shows a raking reveal and an unlit ringing chamber, not a black disc.
    angle = np.linspace(0.0, tau, 49)
    circle = np.c_[np.sin(angle), np.cos(angle)]
    s.add(
        solid(
            [(-5.46, -5.27), (5.46, -5.27), (5.46, 4.382), (-5.46, 4.382)], 1.154, [circle * 2.841]
        ),
        sides @ T(z=-0.619),
        portland,
    )
    s.add(
        solid(
            [(-4.096, -3.872), (4.096, -3.872), (4.096, 3.83), (-4.096, 3.83)],
            0.231,
            [circle * 2.871],
        ),
        sides @ T(z=0.039),
        lightcut,
    )
    s.add(wheel(0.941, 36), sides @ T(z=-0.847) @ X(pi * 0.5) @ S(2.966, 1.799, 2.966), weathered)
    dress(s, frame, (0.0, 39.979, 0.0), (4.782, 8.231, 4.782), deep)
    interior = place(sides, [T(x=0.493 * i, z=-2.277) for i in range(-5, 6)])
    dress(s, interior, (0.0, 0.0, 0.0), (0.143, 6.148, 0.132), charcoal)
    for y0 in (-1.617, 0.361, 2.238):
        dress(s, sides, (0.0, y0, -2.253), (6.143, 0.127, 0.211), charcoal)
    dress(s, frame, (0.0, 35.324, 0.0), (11.289, 0.838, 11.284), lightcut)
    dress(s, frame, (0.0, 35.984, 0.0), (11.637, 0.416, 11.642), weathered)
    trim = place(sides, [T(x=-4.837), T(x=4.837)])
    dress(s, trim, (0.0, 0.019, 0.082), (0.491, 8.096, 0.481), lightcut)
    dress(s, trim, (0.0, -3.76, 0.112), (1.953, 0.537, 0.581), portland)
    dress(s, trim, (0.0, 3.994, 0.147), (2.014, 0.683, 0.619), portland)
    dress(s, trim, (0.0, 4.412, 0.231), (2.618, 0.224, 0.917), weathered)
    s.add(
        arch(3.853, 4.667, 0.827, start=0.441, end=pi - 0.441, n=26), sides @ T(z=0.149), portland
    )
    s.add(
        arch(4.437, 4.671, 0.949, start=0.543, end=pi - 0.543, n=26), sides @ T(z=0.176), weathered
    )
    for r, w, h, z, tone in [
        (3.556, 0.381, 0.443, 0.177, weathered),
        (3.281, 0.423, 0.712, 0.397, portland),
        (3.027, 0.307, 0.845, 0.413, lightcut),
        (2.899, 0.131, 0.341, 0.31, ebony),
    ]:
        bezel(s, sides @ T(z=z), r, w, h, tone, 48)
    beads(s, sides @ T(z=0.634), 3.411, 0.177, 48, lightcut)
    if clockwise:
        clock(s, sides[:2])
    for sign in (-1, 1):
        pedestal = sides @ T(4.449 * sign, -3.968, 0.581)
        carved(s, pedestal @ Y(-sign * 0.646) @ S(0.87), 2.913, sign, False, 3 if clockwise else 1)
    # The upper tiers are broken up by eight freestanding columns and four
    # concave corner inserts. Three steeple registers step into a lead cupola.
    foot = frame @ T(y=44.473)
    s.add(
        lathe(
            [
                (3.336, -0.349),
                (4.618, 0.0),
                (4.876, 0.279),
                (4.963, 0.751),
                (4.511, 0.977),
                (3.418, 1.141),
                (2.773, 1.492),
                (2.684, 7.984),
                (3.614, 8.123),
                (4.612, 8.269),
                (4.698, 8.491),
                (4.456, 8.611),
                (4.904, 8.791),
                (4.923, 9.243),
                (4.946, 9.541),
                (3.544, 9.612),
            ],
            32,
        ),
        foot,
        portland,
    )
    group = foot @ around(4)
    arches = group @ T(y=1.293, z=2.681)
    arched(s, arches, 1.937, 6.21, 2)
    order(s, place(group, [T(x, 0.89, 3.461) for x in (-1.807, 1.807)]), 0.834, 7.331)
    order(s, group @ T(0.0, 0.641, 4.18), 0.676, 7.599, False)
    dress(s, group, (0.0, 8.327, 3.927), (4.954, 0.413, 1.24), weathered)
    dress(s, group, (0.0, 8.953, 3.861), (5.369, 0.877, 1.998), portland)
    dress(s, group, (0.0, 9.594, 3.913), (5.771, 0.394, 2.177), lightcut)
    frieze(s, group @ T(y=8.768, z=4.82), 4.932, 0.928, True)
    diagonals = foot @ around(4, 0.5)
    pilaster(s, diagonals @ T(0.0, 0.914, 3.673), 0.736, 7.69)
    dress(s, diagonals, (0.0, 9.116, 3.773), (1.711, 1.118, 1.147), lightcut)
    pediment(s, diagonals @ T(0.0, 9.78, 4.349), 2.329, 0.873)
    finial = place(group, [T(x, 9.833, 4.369) for x in (-2.141, 2.141)])
    urn(s, finial, 1.691)
    # Windows set into an octagonal drum over the parapet.
    top = frame @ T(y=54.371)
    course(
        s,
        top,
        0.0,
        3.374,
        [
            (-0.423, 0.244),
            (0.061, 0.517),
            (0.221, 0.0),
            (0.561, -0.114),
            (3.57, -0.377),
            (3.821, 0.048),
            (4.117, -0.147),
            (4.381, 0.097),
            (4.594, 0.137),
            (4.712, -0.378),
        ],
        lightcut,
        16,
    )
    faces = top @ around(8)
    arched(s, faces @ T(0.0, 0.504, 3.149) @ X(-0.08), 0.941, 2.437)
    dress(s, faces, (0.0, 3.491, 3.187), (1.83, 0.236, 0.84), portland)
    s.add(
        drum(10, 0.0), top @ around(8, 0.5) @ T(y=2.154, z=3.177) @ S(0.254, 4.121, 0.254), portland
    )
    s.add(
        lathe(
            [
                (3.363, 4.427),
                (3.669, 4.739),
                (3.676, 4.951),
                (3.298, 5.21),
                (3.193, 6.293),
                (2.876, 7.198),
                (2.167, 8.072),
                (1.29, 8.99),
                (0.859, 9.431),
                (0.683, 9.641),
            ],
            40,
        ),
        top,
        sheet,
    )
    line = v(
        [
            [0.0, y, r]
            for y, r in [
                (4.91, 3.619),
                (5.221, 3.333),
                (6.293, 3.251),
                (7.238, 2.893),
                (8.177, 2.122),
                (8.99, 1.281),
                (9.641, 0.691),
            ]
        ]
    )
    s.add(ribbon(line, 0.137, 6), faces, seam)
    for y, r, h in [
        (5.321, 3.389, 0.127),
        (8.46, 1.896, 0.19),
        (9.39, 1.172, 0.291),
        (9.786, 1.211, 0.274),
        (10.17, 0.731, 0.637),
    ]:
        s.add(drum(24, 0.0), top @ T(y=y) @ S(r, h, r), seam)
    # Gilt fruit and wind vane, kept open enough to read against the fire.
    s.add(ball(16, 8), top @ T(y=10.881) @ S(0.711, 0.941, 0.711), gild)
    petals = faces @ T(y=10.782, z=0.437)
    s.add(foliate(), petals @ S(0.591, 1.273, 0.537), leaf)
    rods(s, top, [0.0, 11.51, 0.0], [0.0, 13.469, 0.0], 0.11, gild)
    for angle in (0.491, 0.491 + pi * 0.5):
        rods(s, top @ Y(angle), [-0.961, 12.121, 0.0], [0.966, 12.121, 0.0], 0.077, palegold, 6)
    s.add(ball(8, 4), top @ T(y=13.489) @ S(0.169), leaf)


def west_towers(s):
    for sign in (-1, 1):
        # The clock tower is on the right, seen from the west steps.
        belltower(s, T(22.141 * sign, 0.0, 63.447), sign == 1)
