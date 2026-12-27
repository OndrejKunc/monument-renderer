"""Arcades and marble inlay around the Piazzetta.

All openings in the colonnades are built through, even on the short side.
The two storeys use different spans. Units are metres and local +Z faces out.
"""

from lagoonislands import *
from lagooncampanile import lion
from gothic import pointed, lancet
from city import banner

MOSAIC = mat("e4c2a8", 0.026, 0.682, 0.0, 0.013, 216)
VERONA = mat("c67f6c", 0.041, 0.716, 0.0, 0.081, 215)
INSET = mat("a99880", 0.013, 0.893, 0.0, 0.081, 215)
DARK = mat("151a22", 0.163, 0.343, 0.0, 0.029, 219)
PORTA = mat("472f24", 0.17, 0.476, 0.0, 0.039, 212, 1.0)


def hip(s, m, w, d, y, h, skin=LEAD, rib=0):
    # Four roof slopes meet above the courtyard beams.
    a = w * 0.5
    b = d * 0.5
    r = max(0.177, a - b * 0.833)
    points = v([[-a, 0, b], [a, 0, b], [a, 0, -b], [-a, 0, -b], [-r, h, 0.0], [r, h, 0.0]])
    triangles = np.array([[0, 1, 5], [0, 5, 4], [1, 2, 5], [2, 3, 4], [2, 4, 5], [3, 0, 4]])
    p = points[triangles]
    s.add(Shape(p, np.arange(18), uv=p[:, :, [0, 2]]), m @ T(y=y), skin)
    block(s, m, 0.0, y + h, 0.0, 2 * r, 0.181, 0.23, skin)
    if rib:
        rolls = []
        for x in np.linspace(-a + 0.617, a - 0.617, max(2, int(w / rib))):
            rise = min(1.0, (a - abs(x)) / (a - r))
            for side in (-1, 1):
                rolls.append(
                    bar(
                        (x, 0.031, b * side),
                        (x, rise * h + 0.039, (1.0 - rise) * b * side),
                        0.053,
                        0.091,
                    )
                )
        s.add(cube(0), m @ T(y=y) @ v(rolls), LIME)
    for x, z in [(-a, b), (a, b), (a, -b), (-a, -b)]:
        beam(s, m, (x, y + 0.017, z), (copysign(r, x), y + h + 0.039, 0.0), 0.137, 0.167, skin)


@lru_cache(None)
def quatrefoil_loop(r):
    # Outline of the four intersecting lobes. A single cut-out avoids
    # crossing spokes or dark discs behind the apertures.
    segments = []
    for i in range(4):
        t = i * pi / 2
        a = np.linspace(-pi / 2, pi / 2, 11) + t
        p = np.c_[np.cos(a) + cos(t), np.sin(a) + sin(t)]
        segments.append(p[:-1] * r * 0.5)
    return np.concatenate(segments)


def battlements(s, m, width):
    # Pierced Venetian crenellations, with a spike between each pair.
    count = round(width / 1.717)
    pitch = width / count
    loop = [
        (-0.747, 0.0),
        (-0.661, 0.49),
        (-0.441, 0.801),
        (-0.327, 1.169),
        (-0.177, 1.242),
        (0.0, 1.611),
        (0.177, 1.242),
        (0.327, 1.169),
        (0.441, 0.801),
        (0.661, 0.49),
        (0.747, 0.0),
    ]
    cut = pointed(0.319, 0.246, 0.457, n=8) + v([0.0, 0.049])
    merlon = solid(loop, 0.237, [cut])
    a = m @ v([T((i + 0.5) * pitch, 26.391, 0.0) for i in range(count)])
    s.add(merlon, a, IVORY)
    spire = lathe([(0.119, 0.0), (0.106, 0.617), (0.089, 1.137), (0.036, 1.371)], 7)
    s.add(spire, a @ T(pitch * 0.5, 0.0, 0.0), ISTRIA)
    s.add(ball(7, 4), a @ T(y=1.647) @ S(0.097, 0.133, 0.097), PALIDO)


PALIDO = mat("e0cab1", 0.04, 0.71, 0.0, 0.036, 215)


def loggia(s, m, count, pitch, h0, upper=False):
    xx = np.linspace(0.0, pitch * count, count + 1)
    posts = m @ series(np.c_[xx, xx * 0.0 + h0, xx * 0.0])
    chains = posts[:-1] @ T(x=pitch * 0.5)
    height = 2.761 if upper else 3.377
    lift = 1.197 if upper else 2.497
    half = pitch * 0.5
    width = half - (0.171 if upper else 0.273)
    rise = height + lift
    ceiling = 5.183 if upper else 6.491
    r = 0.173 if upper else 0.347
    profile = [
        (1.134 * r, 0.0),
        (1.2 * r, 0.123),
        (1.16 * r, 0.234),
        (0.981 * r, 0.331),
        (0.963 * r, height - 0.76),
        (0.947 * r, height - 0.553),
        (1.061 * r, height - 0.471),
        (1.031 * r, height - 0.381),
        (1.197 * r, height - 0.306),
        (1.417 * r, height - 0.137),
        (1.57 * r, height - 0.07),
    ]
    s.add(lathe(profile, 12), posts, IVORY)
    block(s, posts, 0.0, height - 0.051, 0.0, 3.407 * r, 0.171, r * 3.419, PALIDO)
    petals = lathe([(1.267 * r, -0.316), (1.518 * r, -0.147), (1.419 * r, -0.089)], 16, 7, 0.13)
    s.add(petals, posts @ T(y=height), ISTRIA)
    if upper:
        # Two coloured shafts on the long gallery.
        s.add(lathe(profile, 12), posts[8:10] @ S(1.034, 1.0, 1.034), VERONA)
    else:
        for idx in range(5):
            s.add(
                ball(6, 4),
                posts
                @ Y(idx * pi / 5 - pi * 0.4)
                @ T(0.0, height - 0.196, 0.479)
                @ S(0.117, 0.158, 0.121),
                LIME,
            )
    spring = pointed(width, 0.0, lift, n=12)[1:-1]
    loop = np.vstack(
        [spring, [half, 0.0], [half, ceiling - height], [-half, ceiling - height], [-half, 0.0]]
    )
    holes = []
    if upper:
        holes = [quatrefoil_loop(0.517) + [0.0, 1.751]]
    s.add(solid(loop, 0.617, holes), chains @ T(y=height, z=-0.086), ISTRIA)
    # A recessed bead picks out the pointed arch even on the shaded side.
    arch_in = pointed(0.937 * width, 0.0, lift * 0.934, n=11)[1:-1]
    ring = solid(np.vstack([spring, arch_in[::-1]]), 0.331)
    s.add(ring, chains @ T(y=height, z=0.176), PALIDO)
    if upper:
        s.add(
            wheel(0.843, 23),
            chains @ T(y=height + 1.754, z=0.271) @ X(pi / 2) @ S(0.633, 0.161, 0.633),
            IVORY,
        )
        for side in (-1, 1):
            # Cusps project into the upper opening, not over the circle.
            a = chains @ T(side * width * 0.647, height + 0.267, 0.143)
            s.add(arch(0.211, 0.319, 0.347, start=0.0, end=pi, n=8), a @ Z(side * 0.927), IVORY)
    post_depth = 3.176 if upper else 3.911
    block(s, posts, 0.0, height - 0.017, -post_depth, 0.751, height * 1.94, 0.496, TUFO)
    block(
        s,
        chains,
        0.0,
        ceiling - 0.063,
        -0.5 * post_depth,
        pitch + 0.013,
        0.217,
        post_depth + 0.926,
        INSET,
    )
    if upper:
        railing = lathe(
            [(0.093, 0.0), (0.083, 0.043), (0.06, 0.301), (0.081, 0.633), (0.067, 0.837)], 7
        )
        for dx in np.linspace(-0.317, 0.317, 5):
            s.add(railing, chains @ T(x=dx * pitch, y=0.16), IVORY)
        block(s, m, count * pitch * 0.5, h0 + 0.154, 0.0, count * pitch, 0.223, 0.431, IVORY)
        block(s, m, count * pitch * 0.5, h0 + 1.011, 0.0, count * pitch, 0.162, 0.384, IVORY)
    else:
        # Rear portals rather than a single black fill behind the vaults.
        block(s, chains, 0.0, 2.411, -4.04, 1.837, 4.822, 0.331, PORTA)
        s.add(arch(0.914, 1.117, 0.414, n=11), chains @ T(0.0, 4.231, -3.76), LIME)
        block(s, chains, 0.0, 2.997, -3.79, 0.084, 4.383, 0.113, IRON)


def balcony(s, m):
    block(s, m, 0.0, -0.139, 0.537, 5.436, 0.347, 2.063, IVORY)
    block(s, m, 0.0, 0.131, 1.361, 5.221, 0.317, 0.471, WARM)
    block(s, m, 0.0, 1.017, 1.361, 5.17, 0.197, 0.457, IVORY)
    rail = lathe([(0.129, 0.0), (0.101, 0.221), (0.067, 0.491), (0.123, 0.811)], 7)
    x = np.arange(-2.31, 2.39, 0.309)
    s.add(rail, m @ series(np.c_[x, x * 0.0 + 0.21, x * 0.0 + 1.361]), ISTRIA)
    for dx in (-2.364, 2.364):
        a = m @ T(x=dx)
        colonnade(s, a @ T(z=0.336), 7.673, 0.241, IVORY)
        block(s, a, 0.0, 2.891, 0.131, 0.711, 8.791, 0.734, IVORY)
        block(s, a, 0.0, 8.281, 0.317, 0.912, 0.327, 0.979, IVORY)
        s.add(saint(), a @ T(y=8.316, z=0.27) @ S(1.914), PALIDO)
        beam(s, a, (0.0, -1.471, -0.141), (0.0, -0.037, 1.341), 0.314, 0.417, IVORY)
    block(s, m, 0.0, 7.36, 0.017, 4.431, 2.71, 0.411, TUFO)
    block(s, m, 0.0, 8.839, 0.143, 5.237, 0.283, 0.757, IVORY)
    s.add(lion(), m @ T(-0.021, 6.434, 0.457) @ S(0.597, 0.631, 0.383), IVORY)
    s.add(roof(), m @ T(0.0, 8.971, 0.173) @ S(4.33, 1.464, 1.121), PALIDO)
    s.add(saint(), m @ T(y=10.347, z=0.093) @ S(2.131), IVORY)


def palace_face(s, m, w, count, flags=False):
    loggia(s, m, count, w / count, 0.0)
    loggia(s, m, count * 2, w / (count * 2), 6.719, True)
    # Open gallery above a second, windowed wall.
    block(
        s, m, w * 0.5 + (2.011 if flags else -2.011), 5.729, -10.51, w - 4.91, 11.507, 12.81, WARM
    )
    xx = np.arange(0.0, w - 2.0, 4.47) + 2.23
    back = m @ series(np.c_[xx, xx * 0.0 + 6.947, xx * 0.0 - 3.781])
    block(s, back, 0.0, 2.216, -0.047, 2.694, 4.34, 0.174, DARK)
    for j in (-1, 1):
        block(s, back, 0.484 * j, 2.337, 0.017, 0.081, 4.143, 0.103, IRON)
    for y, h, d, paint in [
        (6.491, 0.349, 0.937, IVORY),
        (6.739, 0.19, 1.061, IVORY),
        (11.783, 0.279, 0.793, IVORY),
        (12.079, 0.232, 0.991, PALIDO),
        (12.271, 0.131, 1.19, IVORY),
        (25.684, 0.293, 0.916, IVORY),
        (25.91, 0.191, 1.073, PALIDO),
        (26.173, 0.334, 1.357, IVORY),
    ]:
        block(s, m, w * 0.5, y, 0.0, w + 0.677, h, d, paint)
    # Window cuts are made through the marble. The gallery, sash and
    # metal mullions sit at three different depths behind the arch.
    x = np.linspace(6.221, w - 6.221, 7)
    cutouts = []
    trims = []
    upper = []
    for i, dx in enumerate(x):
        lift = 1.729 if i != 3 else 2.19
        hh = 3.417 if i != 3 else 4.231
        r = 1.716 if i != 3 else 1.947
        p = pointed(r, hh, lift, n=12)
        cutouts.append(p + [dx, 15.731 if i != 3 else 14.916])
        if i != 3:
            trims.append(m @ T(dx, 15.731, 0.0))
            upper.append(m @ T(dx, 23.017, 0.0))
            cutouts.append(quatrefoil_loop(0.547) + [dx, 23.017])
    wall = solid([[0.0, 11.906], [w, 11.906], [w, 25.79], [0.0, 25.79]], 0.821, cutouts)
    s.add(wall, m @ T(z=-0.441), MOSAIC)
    mm = v(trims)
    for r, dep, w0 in [(1.031, 0.277, 0.051), (1.111, 0.131, 0.039)]:
        s.add(
            lancet(w0, 1.014, 1.991, 13),
            mm @ T(z=0.013) @ S(r * 1.716, r * 1.716, dep * 3.0),
            PALIDO,
        )
    block(s, mm, 0.0, -0.181, 0.097, 3.914, 0.261, 0.813, IVORY)
    block(s, mm, 0.0, 2.541, -0.941, 3.911, 5.793, 0.381, GLASS)
    for d in (-1.29, -0.61, 0.0, 0.61, 1.29):
        block(s, mm, d, 2.341, -0.357, 0.096, 5.013, 0.131, IRON)
    for y in (1.46, 2.611):
        block(s, mm, 0.0, y, -0.294, 3.463, 0.113, 0.169, IRON)
    s.add(wheel(0.813, 19), v(upper) @ X(pi / 2) @ S(0.699, 0.171, 0.699), IVORY)
    block(s, v(upper), 0.0, 0.0, -0.914, 1.413, 1.481, 0.111, DARK)
    middle = m @ T(w * 0.5, 14.917, 0.0)
    block(s, middle, 0.0, 3.36, -0.914, 4.23, 6.91, 0.167, DARK)
    s.add(lancet(0.079, 1.109, 2.183, 17), middle @ S(2.017, 2.017, 1.79), IVORY)
    balcony(s, middle)
    battlements(s, m, w)
    if flags:
        parent = s.parent
        for sign, code in [(-1, 0), (1, 4)]:
            s.under(s.group(middle @ T(sign * 1.027, 0.834, 1.149) @ Y(0.07) @ Z(-sign * 0.129)))
            banner(s, 1.781, 3.73, 2.134 + sign, detail=0, rope=True, flag=code)
            s.under(parent)


def eastern_wing(s, m, w):
    # The Rio wall changes from warm brick next to the basin to a light
    # stone pilaster rhythm as it turns towards the covered crossing.
    g = m @ T(x=w) @ Y(pi / 2)
    for start, length, paint, bays in [(0.0, 17.713, RUST, 4), (17.713, 104.347, IVORY, 24)]:
        d = length / bays
        p = g @ T(x=start)
        block(s, p, 0.5 * length, 12.827, -0.07, length, 25.654, 0.69, paint)
        mm = p @ series(np.c_[np.arange(bays) * d + 0.5 * d, np.zeros((bays, 2))])
        for y, h in ((3.071, 2.117), (8.641, 3.719), (15.119, 4.031), (21.937, 2.677)):
            block(s, mm, 0.0, y, 0.31, 1.671, h, 0.247, DARK)
            for x in (-0.897, 0.897):
                block(s, mm, x, y, 0.431, 0.184, h + 0.163, 0.317, IVORY)
            for x in (-0.411, 0.0, 0.411):
                block(s, mm, x, y, 0.471, 0.067, h + 0.091, 0.094, IRON)
            block(s, mm, 0.0, y - h * 0.5 - 0.093, 0.551, 2.116, 0.197, 0.643, IVORY)
            if y > 11.0:
                s.add(arch(0.917, 1.071, 0.317, n=12), mm @ T(y=y + h * 0.5, z=0.391), IVORY)
                s.add(
                    drum(16, 0),
                    mm @ T(y=y + h * 0.5, z=0.34) @ X(pi / 2) @ S(0.883, 0.217, 0.883),
                    GLASS,
                )
            else:
                block(s, mm, 0.0, y + h * 0.5 + 0.031, 0.443, 2.171, 0.093, 0.436, IVORY)
            if start > 1.0:
                block(s, mm, d * 0.5, y, 0.371, 0.431, h + 1.691, 0.333, PALIDO)
        for y, h, d in (
            (1.414, 2.83, 0.819),
            (5.171, 0.319, 1.151),
            (11.611, 0.411, 0.89),
            (18.461, 0.537, 1.317),
            (24.447, 0.241, 0.947),
            (25.331, 0.399, 1.471),
        ):
            block(s, p, 0.5 * length, y, 0.176, length + 0.11, h, d, LIME if y < 2.0 else IVORY)
    a = g @ T(0.61, 0.0, 0.381)
    for y in (1.097, 5.446, 12.029, 18.971, 25.419):
        block(s, a, 0.0, y, 0.0, 1.431, 0.193, 1.463, ISTRIA)
    colonnade(s, a @ T(y=11.917), 13.463, 0.363)
    s.add(saint(), a @ T(y=25.519) @ S(2.377), IVORY)


def prigioni(s):
    # The seven open bays of the Prigioni Nuove and the low stone arch
    # visible between the two loggias from across the basin.
    m = T(107.74, QUAY, -25.49) @ Y(-0.0606)
    w = 33.067
    d = (w - 1.071) / 7
    g = m @ T(x=0.535)
    posts = g @ series(np.c_[np.arange(8) * d, np.zeros((8, 2))])
    openings = posts[:-1] @ T(x=d * 0.5)
    block(s, m, w * 0.5, 6.767, -10.711, w, 13.537, 14.517, INSET)
    block(s, m, w * 0.5, 6.277, -35.217, w, 12.551, 9.317, LIME)
    for x in (4.397, 28.671):
        block(s, m, x, 6.817, -31.237, 8.739, 13.631, 29.571, WARM)
        hip(s, m @ T(x, 0.0, -31.371) @ Y(pi / 2), 30.31, 9.437, 13.614, 2.371, LEAD)
    block(s, m, w * 0.5, 9.871, -1.741, w, 7.193, 3.71, IVORY)
    block(s, m, w * 0.5, 5.99, -1.411, w, 0.731, 4.139, IVORY)
    hip(s, m @ T(w * 0.5, 0.0, -8.347), w + 0.391, 17.731, 13.491, 3.217, LEAD, 1.211)
    for j in range(7):
        block(s, posts, 0.0, 0.247 + j * 0.411, -0.137, 1.414, 0.389, 1.519, ISTRIA)
    for j in range(2):
        block(s, posts, 0.0, 3.012 + j * 0.171, -0.061, 1.531, 0.141, 1.719, IVORY)
    a = np.linspace(0.0, pi, 19)
    path = np.c_[1.571 * np.cos(a), 1.571 * np.sin(a)]
    filling = solid(
        np.r_[path, [[-0.5 * d, 0.0], [-0.5 * d, 2.77], [0.5 * d, 2.77], [0.5 * d, 0.0]]], 1.13
    )
    s.add(filling, openings @ T(y=3.14, z=-0.086), ISTRIA)
    s.add(arch(1.547, 1.777, 1.321, n=17), openings @ T(y=3.137, z=0.097), IVORY)
    block(s, openings, 0.0, 2.191, -3.381, 2.773, 4.397, 0.297, PORTA)
    for y, h, t in [
        (5.349, 0.241, 1.411),
        (5.633, 0.271, 1.176),
        (6.311, 0.231, 1.73),
        (11.93, 0.137, 1.119),
        (12.391, 0.541, 1.297),
        (13.451, 0.431, 1.491),
    ]:
        block(s, m, w * 0.5, y, 0.166, w + 0.537, h, t, IVORY)
    colonnade(s, posts @ T(y=6.441, z=0.191), 6.027, 0.287)
    block(s, openings, 0.0, 9.041, 0.131, 1.871, 4.103, 0.341, DARK)
    for x in (-1.011, 1.011):
        block(s, openings, x, 9.041, 0.283, 0.217, 4.197, 0.371, ISTRIA)
    for x in (-0.397, 0.0, 0.397):
        block(s, openings, x, 9.041, 0.347, 0.071, 4.117, 0.137, IRON)
    for y in (7.576, 8.619, 9.741):
        block(s, openings, 0.0, y, 0.391, 1.871, 0.087, 0.169, IRON)
    block(s, openings, 0.0, 11.117, 0.311, 2.617, 0.347, 0.937, IVORY)
    s.add(roof(), openings @ T(y=11.271, z=0.337) @ S(2.681, 0.64, 0.911), IVORY)
    mm = g @ series(np.c_[np.arange(84) * d / 12, np.zeros((84, 2))])
    s.add(lathe([(0.107, 6.41), (0.069, 6.787), (0.119, 7.091)], 6), mm @ T(z=0.629), IVORY)
    block(s, m, w * 0.5, 7.113, 0.671, w, 0.171, 0.429, IVORY)
    for y in (2.771, 7.347, 11.411):
        p = m @ T(z=-19.071) @ Y(-pi / 2)
        for i in range(6):
            block(s, p, i * 2.841 + 1.7, y, 0.0, 1.17, 2.044, 0.389, DARK)
            block(s, p, i * 2.841 + 1.73, y - 1.074, 0.167, 1.475, 0.173, 0.427, IVORY)


def paglia(s):
    # Stone steps rise to a flat crossing. The arch beneath clears the
    # canal and both parapets return down to the paving at either end.
    g = T(101.217, QUAY, -20.71)
    u = np.linspace(0.0, pi, 25)
    curve = np.c_[6.837 * np.cos(u), -0.241 + 2.971 * np.sin(u)]
    path = np.r_[curve, [[-6.837, 3.41], [6.837, 3.41]]]
    s.add(solid(path, 7.071), g, LIME)
    for side in (-1, 1):
        m = g @ T(z=side * 3.431)
        s.add(arch(6.831, 7.43, 0.633, n=23), m @ T(y=-0.247) @ S(1.0, 0.439, 1.0), IVORY)
        for y in (3.446, 4.361):
            block(s, m, 0.0, y, 0.0, 13.739, 0.237, 0.511, IVORY)
        for x in np.linspace(-6.619, 6.619, 28):
            s.add(drum(7, 0.0), m @ T(x, 3.917, 0.0) @ S(0.113, 0.941, 0.113), IVORY)
    for sign in (-1, 1):
        mm = g @ S(sign, 1.0, 1.0)
        for k in range(19):
            x = 7.117 + k * 0.536
            y = 3.401 - 0.177 * k
            block(s, mm, x, y * 0.5, 0.0, 0.543, y, 7.037, ISTRIA)
            for z in (-3.421, 3.421):
                block(s, mm, x, y + 0.489, z, 0.139, 0.997, 0.137, IVORY)
        for z in (-3.421, 3.421):
            beam(s, mm, (6.787, 4.387, z), (17.109, 0.966, z), 0.217, 0.391, IVORY)


def palace(s):
    m = T(21.75, QUAY, -25.5)
    w = 73.77
    d = 76.41
    palace_face(s, m, w, 17, True)
    palace_face(s, m @ T(z=-d) @ Y(-pi / 2), d, 18)
    # Wings around the internal courtyard, open to the sky.
    for x, y, z, a, h, b in [
        (w * 0.5, 18.947, -9.797, w - 1.11, 13.61, 17.33),
        (9.87, 18.94, -d * 0.5, 17.11, 13.581, d - 2.41),
        (w - 7.231, 12.876, -63.11, 14.44, 25.751, 117.73),
        (w * 0.5 + 2.18, 11.93, -d + 4.317, w - 5.144, 23.81, 10.631),
    ]:
        block(s, m, x, y, z, a, h, b, INSET)
    hip(s, m @ T(w * 0.5, 0.0, -8.93), w, 18.037, 25.611, 3.911, LEAD, 1.143)
    hip(s, m @ T(9.07, 0.0, -d * 0.5) @ Y(pi / 2), d, 18.131, 25.661, 3.773, LEAD, 1.193)
    hip(s, m @ T(w - 7.13, 0.0, -61.0) @ Y(pi / 2), 122.0, 14.46, 25.711, 3.903, LEAD, 1.183)
    hip(s, m @ T(w * 0.5, 0.0, -d + 4.117), w, 11.17, 23.69, 3.117, LEAD, 1.193)
    eastern_wing(s, m, w)
    prigioni(s)
    paglia(s)
    # A covered crossing over Rio del Palazzo.
    block(s, m, w + 6.01, 8.981, -41.37, 12.397, 4.641, 3.741, IVORY)
    for x in (w + 3.711, w + 8.611):
        block(s, m, x, 9.117, -39.371, 1.867, 2.161, 0.177, GLASS)
    s.add(
        arch(5.927, 6.841, 3.973, n=18), m @ T(w + 5.967, 3.11, -41.37) @ S(1.0, 0.693, 1.0), IVORY
    )
    s.add(
        arch(5.842, 6.737, 4.391, n=21), m @ T(w + 5.967, 11.11, -41.37) @ S(1.0, 0.337, 1.0), LEAD
    )
