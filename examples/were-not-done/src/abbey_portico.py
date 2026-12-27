"""West front, paired colonnades and carved pediment."""

from abbey_order import *
from abbey_belfry import west_towers


def floral_panel(s, m, w, h):
    # Recessed bas-relief panel with a hanging garland and a central boss.
    q = m @ S(w, h, min(w, h))
    dress(s, q, (0.0, 0.0, 0.0), (1.0, 1.0, 0.04), darkcut)
    dress(s, q, (0.0, 0.0, 0.027), (0.949, 0.924, 0.034), weathered)
    florette(s, m @ T(z=0.06 * min(w, h)) @ S(0.263 * min(w, h)), lightcut, darkcut, 6)
    for sign in (-1, 1):
        a = np.linspace(0.0, pi * 0.831, 13)
        pts = np.c_[
            sign * (0.083 + 0.374 * a / (pi * 0.831)),
            0.067 - 0.17 * np.sin(a),
            0.067 + 0.023 * np.cos(a),
        ]
        s.add(ribbon(pts, 0.039, 4), q, portland)
        leaves = [T(pts[i]) @ Z(sign * (0.17 + 0.77 * cos(a[i]))) for i in range(1, len(a), 2)]
        s.add(ball(6, 3), place(q, leaves) @ S(0.037, 0.129, 0.033), lightcut)


def west_wing(s):
    wings = place(I, [T(sign * 22.118, 0.0, 66.416) for sign in (-1, 1)])
    dress(s, wings, (0.0, 17.114, -7.348), (15.461, 34.536, 19.821), portland)
    west = wings @ T(z=2.549)
    flanks = place(I, [T(k * 29.831, 0.0, 59.031) @ Y(k * pi * 0.5) for k in (-1, 1)])
    facings = place(
        I, [west[0], west[1], flanks[0] @ S(1.283, 1.0, 1.0), flanks[1] @ S(1.283, 1.0, 1.0)]
    )
    for y, h, depth, tone in [
        (1.478, 2.964, 1.411, weathered),
        (2.979, 0.279, 1.557, lightcut),
        (3.341, 0.474, 0.943, lightcut),
        (18.718, 0.181, 0.817, weathered),
        (19.537, 0.849, 1.258, portland),
        (20.012, 0.29, 0.813, lightcut),
        (34.339, 0.953, 0.683, lightcut),
        (34.91, 0.261, 1.0, darkcut),
    ]:
        dress(s, facings, (0.0, y, 0.0), (15.79, h, depth), tone)
    frieze(s, facings @ T(y=16.78, z=0.469), 15.741, 2.112, True)
    frieze(s, facings @ T(y=31.761, z=0.462), 15.512, 2.089, True)
    dress(s, facings, (0.0, 4.478, 0.0), (14.991, 1.326, 0.347), lightcut)
    arched(s, facings @ T(y=5.781, z=0.137), 2.27, 7.374, 4)
    for r, w, depth, tone in [
        (1.462, 0.667, 0.753, lightcut),
        (2.138, 0.49, 0.539, weathered),
        (2.712, 0.181, 0.891, portland),
    ]:
        s.add(arch(r, r + w, depth, n=22), facings @ T(0.0, 11.917, 0.057), tone)
    for k in range(13):
        angle = pi * (k + 0.5) / 13.0
        q = facings @ T(0.0, 11.931, 0.0) @ Z(angle)
        dress(s, q, (2.217, 0.0, 0.327), (1.296, 0.063, 0.193), darkcut)
    dress(s, facings, (0.0, 14.286, 0.461), (0.831, 1.55, 0.777), portland)
    florette(s, facings @ T(y=14.661, z=0.894) @ S(0.416), lightcut, weathered, 6)
    floral_panel(s, facings @ T(y=15.84, z=0.13), 4.691, 1.467)
    # Repeated double pilasters and carved capitals flank each deep opening.
    paired = place(facings, [T(x, 0.0, 0.441) for x in (-6.627, -4.763, 4.763, 6.627)])
    pilaster(s, paired @ T(y=3.249), 1.389, 13.691, True)
    pilaster(s, paired @ T(y=20.073), 1.204, 11.819, True)
    upper = facings @ T(0.0, 22.214, 0.0)
    dress(s, upper, (0.0, 2.836, 0.131), (2.379, 5.641, 0.368), lantern)
    dress(s, upper, (0.0, 2.919, 0.364), (0.091, 5.626, 0.138), ebony)
    dress(s, upper, (0.0, -0.157, 0.13), (4.047, 0.489, 0.947), lightcut)
    dress(s, upper, (0.0, 5.909, 0.21), (4.304, 0.473, 1.153), lightcut)
    adjacent = place(upper, [T(x=-1.639), T(x=1.639)])
    order(s, adjacent @ T(z=0.451), 0.473, 5.694, False)
    pediment(s, upper @ T(y=6.277, z=0.521), 4.729, 0.983, 0.672)
    floral_panel(s, facings @ T(y=21.021, z=0.231), 2.427, 1.294)
    floral_panel(s, facings @ T(y=30.718, z=0.13), 5.769, 1.131)
    # Four plinths tie the statues to the outer corners.
    for sign in (-1, 1):
        for x in (15.918, 28.599):
            m = T(x * sign, 34.427, 68.179)
            dress(s, m, (0.0, 0.49, 0.0), (2.25, 1.156, 2.291), portland)
            dress(s, m, (0.0, 1.021, 0.0), (2.528, 0.21, 2.579), lightcut)
            carved(s, m @ T(y=1.111) @ Y(-sign * 0.213), 3.449, sign, False, 2 if x > 20.0 else 4)


def portico(s):
    # Steps taper into the street. The two colonnades frame the unlit doors.
    for i in range(16):
        depth = 12.4 - 0.449 * i
        dress(
            s,
            I,
            (0.0, 0.091 * (i + 1), 69.328 + depth * 0.5),
            (35.47 - i * 0.346, 0.181 * (i + 1), depth),
            coping if i < 2 else portland,
        )
    dress(s, I, (0.0, 1.398, 63.471), (35.917, 2.869, 12.137), weathered)
    dress(s, I, (0.0, 1.937, 60.227), (29.769, 3.876, 9.369), weathered)
    dress(s, I, (0.0, 17.043, 59.426), (29.029, 33.914, 7.371), portland)
    front = T(0.0, 0.0, 70.478)
    xlower = (-12.299, -7.517, -2.631, 2.631, 7.517, 12.299)
    xupper = (-11.843, -4.113, 4.113, 11.843)
    lower = place(front, [T(x + sign * 0.969, 2.888, 0.0) for x in xlower for sign in (-1, 1)])
    upper = place(front, [T(x + sign * 0.941, 19.386, 0.0) for x in xupper for sign in (-1, 1)])
    order(s, lower, 1.414, 13.919)
    order(s, upper, 1.233, 12.421)
    halves = place(front, [T(sign * 14.432, 0.0, -3.427) @ Y(sign * pi * 0.5) for sign in (-1, 1)])
    for y, h, z, w, tone in [
        (16.896, 0.768, -3.329, 8.94, lightcut),
        (17.966, 1.881, -3.147, 9.184, portland),
        (19.076, 0.426, -3.221, 9.667, lightcut),
        (19.443, 0.346, -3.171, 9.123, weathered),
        (31.911, 0.417, -3.141, 9.518, portland),
        (32.863, 1.863, -3.227, 9.114, portland),
        (33.946, 0.377, -3.211, 10.026, lightcut),
    ]:
        dress(s, front, (0.0, y, z), (28.89, h, w), tone)
    for y, h in [(16.77, 2.34), (31.621, 2.444)]:
        frieze(s, front @ T(y=y, z=1.313), 29.239, h, True)
        frieze(s, halves @ T(y=y), 9.663, h, True)
    # Coffers under the cornices.
    beams = place(
        front, [T(x, y, -3.36) for x in np.linspace(-13.911, 13.911, 11) for y in (16.531, 31.61)]
    )
    dress(s, beams, (0.0, 0.0, 0.0), (0.366, 0.389, 8.668), lightcut)
    recess = place(I, [T(14.86 * k, 0.0, 66.473) @ Y(-k * pi * 0.5) for k in (-1, 1)])
    arched(s, recess @ T(0.0, 4.747, 0.0), 2.717, 8.629, 3)
    arched(s, recess @ T(0.0, 20.841, 0.0), 2.759, 7.394, 3)
    framed = place(I, [T(sign * 10.966, 0.0, 63.186) for sign in (-1, 1)])
    arched(s, framed @ T(y=3.781), 3.316, 9.737, 4)
    arched(s, framed @ T(y=20.859), 2.789, 8.138, 4)
    gate = T(0.0, 3.461, 63.116)
    dress(s, gate, (0.0, 5.249, 0.217), (5.031, 10.529, 0.816), deep)
    sides = place(gate, [T(x=-3.167), T(x=3.167)])
    pilaster(s, sides @ T(z=0.636), 0.941, 10.797)
    dress(s, gate, (0.0, 10.894, 0.639), (8.667, 0.766, 1.272), lightcut)
    dress(s, gate, (0.0, 5.26, 0.621), (4.536, 9.917, 0.274), ebony)
    panels = place(gate, [T(x, y, 0.816) for x in (-1.13, 1.13) for y in (1.953, 5.21, 8.439)])
    dress(s, panels, (0.0, 0.0, 0.0), (1.926, 2.809, 0.176), darkcut)
    dress(s, panels, (0.0, 0.0, 0.121), (1.713, 2.637, 0.191), ebony)
    bevel = gate @ T(y=15.994)
    arched(s, bevel, 4.327, 9.891, 6)
    # The tympanum is populated entirely in geometry. The figures turn into
    # their carved background rather than crossing the projecting moulding.
    pediment(s, front @ T(y=34.184, z=1.37), 30.347, 5.447, 9.261)
    relief = front @ T(0.0, 34.49, 1.591)
    # A halo in relief, two reclining groups and a scatter of scrolls.
    rays = place(relief, [T(0.0, 2.911, 0.0) @ Z(i * pi / 16.0) for i in range(32)])
    dress(s, rays, (0.0, 0.911, 0.051), (0.091, 1.61, 0.156), lightcut)
    disc(s, relief @ T(y=2.911, z=0.079), 0.719, 0.291, portland)
    roll(s, relief @ T(y=2.911, z=0.214), 0.531, 0.079, whitestone, 24)
    rng = np.random.default_rng(413)
    for sign in (-1, 1):
        for i, (x, y, theta, h) in enumerate(
            [
                (1.28, 0.0, -0.18, 2.631),
                (2.14, 0.083, -0.77, 3.376),
                (4.442, -0.05, -0.36, 2.526),
                (5.117, 0.321, 1.241, 2.181),
                (7.889, 0.039, -0.62, 1.782),
                (9.114, 0.112, -1.301, 2.231),
            ]
        ):
            pose0 = relief @ T(sign * x, y, (0.143 * i) % 0.31) @ Z(sign * theta) @ Y(sign * 0.31)
            carved(s, pose0 @ S(1.0, 1.0, 0.53), h, -sign, i == 1, (i + 2) % 5)
        for i in range(49):
            x = rng.uniform(0.31, 12.208)
            y = rng.uniform(0.034, 0.371 + 1.619 * (1.0 - x / 13.234))
            z = rng.uniform(-0.207, 0.083)
            m = relief @ T(x * sign, y, z) @ Z(rng.uniform(-0.571, 0.666))
            s.add(
                ball(7, 4),
                m @ S(rng.uniform(0.162, 0.741), rng.uniform(0.126, 0.338), 0.191),
                lightcut,
            )
        carved(s, front @ T(sign * 13.571, 35.131, 1.041) @ Y(-sign * 0.264), 3.618, sign, False, 1)
    carved(s, relief @ T(y=0.811, z=0.237) @ S(1.0, 1.0, 0.59), 2.712, 1, True, 4)
    dress(s, front, (0.0, 40.431, 0.714), (2.714, 0.739, 2.689), lightcut)
    carved(s, front @ T(y=40.776, z=0.894), 3.967, -1)


def west_front(s):
    west_wing(s)
    portico(s)
    west_towers(s)
