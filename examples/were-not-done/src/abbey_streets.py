"""Winter plane trees and iron street furniture, made for the low waterline view."""

from abbey_detail import *
from abbey_city import coping

bark = mat("4e4031", 0.018, 0.896, 0.0, 0.237, 163, 0.0, 1.0)
bole = mat("352f28", 0.016, 0.873, 0.0, 0.217, 163, 0.0, 1.0)
hessian = mat("71634e", 0.016, 0.873, 0.0, 0.217, 163, 0.0, 1.0)


@lru_cache(6)
def winter_tree(seed):
    rng = np.random.default_rng(seed)
    branches = []

    # Shared bifurcations preserve the fork of a branch in silhouette.
    def grow(start, axis, w, long, order, crown=False):
        if order < 0:
            return
        stem = unit(v(axis))
        up = v([0.0, 1.0, 0.0])
        count = 6 if crown else 4 if order > 1 else 3
        pts = [v(start)]
        for _ in range(count):
            sway = rng.normal(size=3) * (0.12 if crown else 0.19)
            stem = unit(0.963 * stem + 0.143 * up + sway)
            pts.append(pts[-1] + stem * (long / count))
        radius = w * np.linspace(1.0, 0.395 if order > 0 else 0.19, count + 1)
        if crown:
            radius[:2] *= [1.57, 1.116]
        branches.append(ribbon(pts, radius, 7 if order > 2 else 4))
        if not order:
            return
        angle = rng.uniform(-pi, pi)
        total = 7 if crown else 3 if order > 1 else 2
        for j in range(total):
            angle += 2.39996 + rng.normal() * 0.23
            p = pts[min(count, 2 + j)] if crown else pts[-1 - (j + 1) % 3]
            lateral = v([cos(angle), rng.uniform(0.264, 0.736), sin(angle)])
            direction = unit((0.2 + 0.65 * rng.uniform()) * stem + lateral)
            grow(
                p,
                direction,
                w * rng.uniform(0.367, 0.543),
                long * rng.uniform(0.516, 0.768),
                order - 1,
            )

    grow((0.0, -0.16, 0.0), (0.0, 1.0, 0.0), 0.428, 6.413, 4, True)
    return join(*branches)


def planes(s, xz, seed=143):
    rng = np.random.default_rng(seed)
    points = v([(x, 0.0, z) for x, z in xz])
    frames = series(points, rng.uniform(0.839, 1.238, len(xz)), rng.uniform(-pi, pi, len(xz)))
    for i in range(4):
        s.add(winter_tree(i + 512), frames[i::4], bole if i % 2 else bark)
    # Small grille, guard ring and stake. Kept in scale with the trunk.
    dress(s, frames, (0.0, 0.021, 0.0), (1.834, 0.077, 1.83), charcoal)
    s.add(wheel(0.91, 12), frames @ T(y=0.117) @ S(0.819, 0.143, 0.819), ebony)
    s.add(
        drum(6, 0), place(frames, around(4)) @ T(y=0.537, z=0.747) @ S(0.041, 1.109, 0.041), pitch
    )
    s.add(wheel(0.947, 12), frames @ T(y=0.973) @ S(0.791, 0.064, 0.791), ebony)


def obstructions(s):
    # Low sandbag blast walls at the entrances. Half-lapped courses, with the
    # rough ends tied back under each new row.
    shelter = place(
        I,
        [
            T(x, 0.0, z)
            for x, z in [
                (-21.61, 4.811),
                (-34.61, 5.441),
                (-64.0, 4.781),
                (-85.0, 4.781),
                (13.0, 8.652),
            ]
        ],
    )
    rng = np.random.default_rng(746)
    bags = []
    for z in (-0.183, 0.182):
        for j in range(8):
            for i in range(11 - (j % 2)):
                x = (i - 5.0 + (j % 2) * 0.5) * 0.636
                bags.append(
                    T(x, j * 0.178 + 0.087, z + rng.normal() * 0.026)
                    @ Y(rng.normal() * 0.12)
                    @ Z(rng.normal() * 0.057)
                )
    s.add(cube(0.184, 1), place(shelter, bags) @ S(0.673, 0.233, 0.397), hessian)
    deck = place(shelter, [T(-3.41, 0.0, 1.0), T(3.41, 0.0, 1.0)])
    dress(s, deck, (0.0, 0.58, 0.0), (0.418, 1.462, 2.38), coping)
    dress(s, shelter, (0.0, 1.874, 1.183), (7.473, 0.251, 3.39), charcoal)
    dress(s, deck @ T(y=1.647), (0.0, 0.0, 0.0), (0.133, 1.067, 0.151), gun)


def railings(s, m, pitch, count):
    panel = place(m, [T(x=i * pitch) for i in range(count)])
    dress(s, panel, (0.0, 0.337, 0.0), (pitch + 0.026, 0.708, 0.77), coping)
    dress(s, panel, (0.0, 0.763, 0.0), (pitch + 0.034, 0.184, 0.871), dressed)
    lattice(s, panel @ T(y=0.837), 1.277, pitch, 29, ebony)
    posts = panel @ T(x=-pitch * 0.5)
    dress(s, posts, (0.0, 1.013, 0.0), (0.474, 2.019, 0.717), cliff)
    dress(s, posts, (0.0, 2.16, 0.0), (0.627, 0.219, 0.912), coping)
    s.add(ball(8, 5), posts @ T(y=2.476) @ S(0.281), cliff)


def parliament_street(s):
    # A setback roadway and railings reduce the visual gap between the quay
    # and Palace. Do not scatter lamps or other props across the water.
    railings(s, T(-176.17, 0.0, 0.777), 4.841, 34)
    railings(s, T(8.786, 0.0, -3.18) @ Y(pi * 0.5), 5.427, 10)
    dress(s, I, (-95.0, 0.017, 6.29), (213.0, 0.079, 10.122), charcoal)
    dress(s, I, (37.71, 0.013, -37.312), (20.14, 0.056, 87.241), charcoal)
    planes(
        s,
        [
            (-211.0, 12.0),
            (-181.0, 11.18),
            (-148.0, 9.67),
            (-127.18, 7.88),
            (-110.12, 12.121),
            (-93.7, 9.74),
            (-88.32, 10.66),
            (-51.27, 8.94),
            (-38.39, 7.71),
            (-12.93, 8.24),
            (13.37, 7.07),
            (17.17, -5.653),
            (18.66, -17.61),
            (23.43, -29.65),
            (19.47, -39.63),
            (52.39, -5.62),
            (54.211, 10.77),
            (67.91, 13.278),
            (84.71, 12.711),
            (96.61, 12.441),
            (105.7, 12.991),
            (119.0, 10.72),
            (128.7, 10.22),
            (129.67, 13.41),
        ],
    )
    obstructions(s)
    # A dressed-stone frontage running along the road behind the bridge.
    # This turns the closest row of end walls into a composed street corner.
    m = T(58.62, 0.0, -3.7) @ Y(-pi * 0.5)
    dress(s, m, (0.0, 8.481, -1.731), (29.597, 17.091, 9.681), cliff)
    approaches = place(
        I, [m @ T(z=3.123), m @ T(14.788, 0.0, -1.731) @ Y(pi * 0.5) @ S(0.334, 1.0, 1.0)]
    )
    bounds = place(approaches, [T(x=x) for x in np.linspace(-14.18, 14.18, 9)])
    dress(s, bounds, (0.0, 8.611, 0.142), (0.631, 17.271, 0.641), coping)
    for y, h, d in [
        (1.37, 2.741, 0.249),
        (4.561, 0.397, 0.517),
        (4.886, 0.216, 0.624),
        (11.839, 0.387, 0.421),
        (16.48, 0.419, 0.371),
        (16.973, 0.332, 0.842),
        (17.287, 0.109, 1.0),
    ]:
        dress(s, approaches, (0.0, y, 0.031), (30.263, h, d), dressed)
    panes = place(
        approaches,
        [T(x, y, 0.031) for x in np.linspace(-12.366, 12.366, 8) for y in (5.217, 8.481, 12.72)],
    )
    dress(s, panes, (0.0, 1.318, 0.032), (1.747, 2.613, 0.143), lantern)
    dress(s, panes, (0.0, 1.341, 0.152), (1.87, 0.091, 0.119), whitestone)
    dress(s, panes, (0.0, 1.334, 0.156), (0.093, 2.679, 0.141), whitestone)
    dress(s, panes, (0.0, 0.0, 0.151), (2.186, 0.198, 0.427), dressed)
    dress(s, panes, (0.0, 2.761, 0.161), (2.211, 0.327, 0.377), portland)
    doors = place(approaches, [T(x, 0.0, 0.139) for x in np.linspace(-12.366, 12.366, 8)])
    dress(s, doors, (0.0, 1.49, 0.067), (2.34, 2.969, 0.242), whisper)
    disc(s, doors @ T(y=2.881, z=0.148), 1.211, 0.151, whisper, 12)
    s.add(arch(1.24, 1.392, 0.246, n=16), doors @ T(y=2.881, z=0.211), dressed)
    dress(s, doors, (0.0, 1.47, 0.167), (2.411, 2.94, 0.131), whisper)
    folded_roof(s, m @ T(z=-1.732), 30.18, 10.31, 17.218, 3.63, zinc, 0.631)
