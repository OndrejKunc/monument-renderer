"""San Marco and the Piazza, from the waterline to the courts."""

from lagoonpalazzo import *
from lagooncampanile import draped
from promontory import footfall
from flock import airborne

LANTERN = mat("566956", 0.619, 0.571, 0.0, 0.057, 224)
GLIMMER = mat("fac58e", 0.0, 0.314, 1.746, 0.019)
CRUST = mat("b7a99a", 0.017, 0.781, 0.0, 0.113, 215)
INLAY = mat("e4d7c3", 0.047, 0.614, 0.0, 0.093, 215)
PORPHYRY = mat("71544a", 0.107, 0.636, 0.0, 0.047, 215)


def poses(m, n, d):
    xx = np.arange(n) * d
    return m @ series(np.c_[xx, xx * 0.0, xx * 0.0])


@lru_cache(None)
def spandrels(pitch, r, h):
    t = np.linspace(0.0, pi, 15)
    p = np.c_[np.cos(t) * r, np.sin(t) * r]
    return solid(
        np.vstack(
            [p, [[-pitch * 0.5, 0.0], [-pitch * 0.5, h], [pitch * 0.5, h], [pitch * 0.5, 0.0]]]
        ),
        0.697,
    )


def sansovino(s, m, count, pitch):
    # Twin orders over the open portico, with a marble crest of statues.
    w = pitch * count
    for level, y, h in [(0, 0.0, 7.357), (1, 7.357, 7.996)]:
        g = m @ T(y=y)
        posts = poses(g, count + 1, pitch)
        bays = posts[:-1] @ T(x=pitch * 0.5)
        height = 4.513 if not level else 4.997
        r = 1.396 if not level else 1.22
        colonnade(s, posts @ T(z=0.31), h * 0.814, 0.359 if not level else 0.323, IVORY)
        block(s, posts, 0.0, height * 0.5, -0.29, pitch - 2 * r, height, 1.721, WARM)
        s.add(spandrels(pitch, r, h - height), bays @ T(0.0, height, -0.29), ISTRIA)
        s.add(arch(r - 0.029, r + 0.246, 0.791, n=17), bays @ T(y=height, z=0.119), IVORY)
        block(s, bays, 0.0, height + r + 0.081, 0.459, 0.46, 0.39, 0.39, PALIDO)
        block(s, bays, 0.0, height + r + 0.417, -0.19, pitch, 0.482, 1.027, CHALK0)
        if level:
            block(s, bays, 0.0, 3.319, -0.837, 2 * r + 0.39, 6.613, 0.781, DARK)
            block(s, bays, 0.0, height * 0.5, -0.051, 0.123, height, 0.131, IRON)
            block(s, bays, 0.0, 3.141, -0.051, r * 2.0, 0.097, 0.21, IRON)
            for x in (-1.253, 1.253):
                colonnade(s, bays @ T(x, 0.641, 0.173), height - 0.693, 0.161, PALIDO)
            for x in np.linspace(-1.064, 1.064, 6):
                s.add(drum(7, 0), bays @ T(x, 0.551, 0.397) @ S(0.067, 0.719, 0.067), IVORY)
            block(s, bays, 0.0, 0.897, 0.427, 2.77, 0.231, 0.361, IVORY)
        else:
            block(s, bays, 0.0, 3.163, -3.381, 2.617, 6.37, 0.217, PORTA)
            block(s, bays, 0.0, 6.103, -1.401, pitch, 0.331, 3.721, INSET)
        for xx in (-0.311, 0.311):
            s.add(
                ball(7, 4),
                bays @ T(xx * pitch, height + 1.187, 0.193) @ S(0.231, 0.311, 0.183),
                PALIDO,
            )
        for yy, a, b in [
            (h - 0.911, 0.17, 0.971),
            (h - 0.39, 0.357, 1.163),
            (h - 0.121, 0.137, 1.653),
        ]:
            block(s, g, w * 0.5, yy, 0.046, w + 0.547, a, b, IVORY)
    tiers(
        s,
        m @ T(x=w * 0.5),
        [
            (15.886, 1.19, w + 0.397, 1.231),
            (16.531, 0.236, w + 0.761, 1.673),
            (16.861, 0.379, w + 0.837, 1.781),
            (18.237, 0.211, w + 0.617, 0.691),
        ],
        PALIDO,
    )
    crest = poses(m, count + 1, pitch) @ T(y=17.709)
    block(s, crest, 0.0, 0.0, 0.0, 0.739, 1.401, 0.879, IVORY)
    s.add(saint(), crest @ T(y=0.611) @ S(2.311), IVORY)
    rail = lathe(
        [
            (0.147, 0.0),
            (0.116, 0.16),
            (0.087, 0.281),
            (0.131, 0.641),
            (0.077, 0.897),
            (0.121, 1.076),
        ],
        6,
    )
    mm = poses(m, count * 10, pitch / 10.0) @ T(0.0, 17.061, 0.0)
    s.add(rail, mm, IVORY)
    bottom = poses(m, count * 7, pitch / 7.0)
    block(s, bottom, 0.0, 15.731, 0.57, 0.181, 0.466, 0.197, INSET)
    for x in (0.0, w):
        s.add(
            lathe([(0.51, 18.3), (0.37, 19.1), (0.163, 21.413), (0.057, 22.17)], 4),
            m @ T(x=x),
            IVORY,
        )


CHALK0 = mat("c9bfb1", 0.021, 0.76, 0.0, 0.073, 215)


def library(s):
    m = T(-19.517, QUAY, -4.821) @ Y(0.0997)
    a = m @ T(x=-20.51)
    sansovino(s, a, 5, 4.102)
    sansovino(s, m @ Y(pi / 2), 21, 3.994)
    block(s, m, -11.937, 8.209, -43.127, 16.387, 16.481, 80.011, WARM)
    block(s, m, -10.397, 11.771, -42.497, 18.479, 8.933, 82.181, INSET)
    hip(s, m @ T(-10.141, 0.0, -41.83) @ Y(pi / 2), 83.317, 19.761, 16.334, 3.106, LEAD, 1.017)
    # The Zecca is broader and heavily rusticated on the ground floor.
    g = m @ T(x=-40.663)
    block(s, g, 10.43, 9.171, -24.29, 20.86, 18.34, 48.58, CHALK0)
    hip(s, g @ T(10.43, 0.0, -24.197) @ Y(pi / 2), 48.849, 20.916, 18.323, 3.719, LEAD, 1.241)
    for y in (1.113, 6.17, 11.916, 17.749, 18.371):
        block(s, g, 10.431, y, 0.0, 21.31, 0.284, 1.117, IVORY)
        block(s, g, 0.0, y, -24.281, 0.931, 0.284, 48.671, IVORY)
    for pose, count in [(g, 7), (g @ T(z=-48.44) @ Y(-pi / 2), 15)]:
        d = 20.86 / count if count == 7 else 48.44 / count
        mm = poses(pose, count, d) @ T(x=d * 0.5)
        for y in (3.191, 8.873, 14.611):
            block(s, mm, 0.0, y, 0.031, 1.717, 3.847, 0.191, GLASS)
            block(s, mm, 0.0, y - 1.947, 0.147, 2.093, 0.261, 0.527, IVORY)
            block(s, mm, 0.0, y, 0.167, 0.089, 3.883, 0.107, IRON)
        colonnade(s, mm @ T(0.5 * d, 6.811, 0.073), 10.216, 0.223)
    for y in np.arange(0.0, 6.0, 0.571):
        block(s, g, 10.393, y, -0.021, 20.841, 0.494, 0.153, ISTRIA)
    for pose, count in [(g, 7), (g @ T(z=-48.44) @ Y(-pi / 2), 15)]:
        d = 20.86 / count if count == 7 else 48.44 / count
        mm = poses(pose, count, d) @ T(x=d * 0.5)
        for y in (8.873, 14.611):
            for x in (-0.941, 0.941):
                block(s, mm, x, y, 0.164, 0.161, 3.791, 0.317, IVORY)
            for x in (-0.476, 0.497):
                block(s, mm, x, y, 0.141, 0.064, 3.777, 0.171, IRON)
            for dx in (-0.873, 0.381, 1.179):
                block(s, mm, 0.0, y + dx, 0.171, 1.697, 0.057, 0.131, IRON)
            block(s, mm, 0.0, y + 1.917, 0.171, 2.157, 0.179, 0.397, INSET)
            block(s, mm, 0.0, y + 2.031, 0.207, 2.361, 0.137, 0.647, IVORY)
            if y > 10.0:
                s.add(roof(), mm @ T(y=y + 2.077, z=0.159) @ S(2.17, 0.46, 0.463), IVORY)
        # Round rusticated arches over the lower smithy windows.
        s.add(arched_light(1.011, 3.59), mm @ T(0.0, 0.821, 0.267), NIGHT)
        s.add(arch(0.971, 1.291, 0.467, n=12), mm @ T(y=4.391, z=0.466), ISTRIA)
        block(s, mm, 0.0, 5.497, 0.641, 0.317, 0.617, 0.407, IVORY)
        for x in (-1.111, 1.111):
            for j in range(7):
                block(s, mm, x, 0.871 + 0.551 * j, 0.402, 0.36, 0.509, 0.711, ISTRIA)
        for x in np.linspace(-0.746, 0.746, 4):
            block(s, mm, x, 2.697, 0.49, 0.076, 3.671, 0.139, IRON)
        block(s, mm, 0.0, 4.347, 0.489, 1.913, 0.127, 0.144, INSET)
        block(s, mm, 0.0, 0.831, 0.437, 2.14, 0.361, 0.641, LIME)


def long_range(s, m, count, pitch, w0=18.41, roofline=True):
    # The two Procuratie meet the Ala Napoleonica on the short west side.
    w = count * pitch
    block(s, m, w * 0.5, 9.581, -w0 * 0.5 - 0.719, w, 19.161, w0, CRUST)
    front = poses(m, count, pitch) @ T(x=0.5 * pitch)
    block(s, front, 0.0, 2.177, -0.637, pitch * 0.797, 4.368, 0.47, NIGHT)
    block(s, front, 0.0, 1.973, -0.614, pitch * 0.539, 3.971, 0.541, PORTA)
    for y, n in [(3.77, 1), (9.63, 2), (15.163, 2)]:
        sub = poses(m, count * n, pitch / n)
        block(s, sub, 0.0, y - 1.247, -0.216, pitch / n * 0.217, 4.497, 0.921, IVORY)
        q = sub @ T(x=pitch * 0.5 / n)
        if n > 1:
            block(s, q, 0.0, y - 1.061, -0.447, pitch / n * 0.72, 3.171, 0.674, GLASS)
            block(s, q, 0.0, y - 1.061, 0.046, 0.071, 3.111, 0.131, IRON)
        r = 0.416 * pitch / n
        s.add(arch(r - 0.179, r, 0.667, n=9), q @ T(y=y, z=-0.021), ISTRIA)
        block(s, q, 0.0, y + r + 0.316, -0.241, pitch / n, 0.751, 1.291, PALIDO)
        block(s, q, 0.0, y + r + 0.737, 0.0, pitch / n, 0.167, 1.416, IVORY)
    for y in (6.211, 11.873, 17.47, 19.13):
        block(s, m, w * 0.5, y, 0.0, w + 0.57, 0.269, 1.93, IVORY)
    # A second facade faces the small service courts and gardens.
    rear = m @ T(0.0, 0.0, -w0 - 0.791)
    rearbays = poses(rear, count * 2, pitch * 0.5) @ T(x=pitch * 0.25)
    for y in (3.396, 8.887, 14.647):
        block(s, rearbays, 0.0, y, 0.0, 1.17, 2.917, 0.171, GLASS)
        block(s, rearbays, 0.0, y - 1.491, -0.093, 1.481, 0.177, 0.341, IVORY)
    if roofline:
        hip(s, m @ T(0.5 * w, 0.0, -0.5 * w0 - 0.627), w + 0.273, w0 + 1.731, 19.241, 3.511, CLAY)
        mm = poses(m, count, pitch) @ T(x=pitch * 0.5)
        for j in (1, -1):
            chimneys = mm[::2] @ T(0.0, 21.071, -w0 * (0.5 + 0.244 * j))
            block(s, chimneys, 0.0, 0.0, 0.0, 0.671, 3.941, 0.614, PALIDO)
            s.add(
                lathe([(0.416, 1.913), (0.629, 2.491), (0.591, 2.671), (0.493, 2.737)], 6),
                chimneys,
                CLAY,
            )
            dormer = mm[1::2] @ T(0.0, 20.671, -w0 * (0.5 + 0.271 * j))
            block(s, dormer, 0.0, 0.0, 0.0, 2.317, 2.513, 2.613, WARM)
            block(s, dormer, 0.0, 0.439, 0.0, 1.301, 1.477, 2.687, GLASS)
            s.add(roof(), dormer @ T(y=1.196) @ S(2.727, 0.817, 2.913), CLAY)


def ranges(s):
    z = T(-40.61, QUAY, -87.29) @ Y(pi + 0.0947)
    long_range(s, z, 32, 4.611, 16.071)
    g = z @ T(z=-26.231)
    long_range(s, g, 32, 4.611, 10.317)
    for a in range(8):
        ma = z @ T(2.17 + a * 19.891, 0.0, -21.471)
        block(s, ma, 0.0, 8.766, 0.0, 5.847, 17.611, 12.41, TUFO)
        hip(s, ma @ Y(pi / 2), 12.617, 6.271, 17.561, 1.69, CLAY)
    long_range(s, T(-181.41, QUAY, -131.47) @ Y(0.2711), 34, 4.549, 20.311)
    long_range(s, T(-178.21, QUAY, -66.37) @ Y(pi * 0.5 - 0.029), 14, 4.603, 17.721)
    # Astronomical dial behind the Piazzetta.
    m = T(-21.482, QUAY, -159.41) @ Y(0.261)
    block(s, m, 0.0, 10.1, 0.0, 13.191, 20.191, 11.617, IVORY)
    block(s, m, 0.0, 20.431, 0.0, 14.39, 0.816, 12.47, IVORY)
    s.add(
        drum(37, 0.0),
        m @ T(0.0, 10.87, 5.931) @ X(pi / 2) @ S(3.47, 0.343, 3.47),
        mat("144566", 0.33, 0.316, 0.0, 0.049),
    )
    for r in (1.449, 2.667, 3.437):
        s.add(rim(0.041, 37, 5), m @ T(0.0, 10.87, 6.161) @ X(pi / 2) @ S(r), ORO)
    # Wings, through passage, zodiac and gilded markers of the clock.
    for sign in (-1, 1):
        a = m @ T(6.71 if sign > 0 else -23.71, 0.0, 4.19)
        long_range(s, a, 4, 4.247, 13.191, False)
        hip(s, a @ T(8.617, 0.0, -6.719), 17.57, 14.237, 19.031, 1.863, CLAY)
        block(s, m, 6.1 * sign, 10.19, 5.937, 0.56, 19.937, 1.031, IVORY)
    s.add(arched_light(2.417, 3.416), m @ T(z=5.911), NIGHT)
    s.add(arch(2.414, 2.817, 0.613, n=21), m @ T(0.0, 3.417, 6.311), IVORY)
    for y in (5.981, 6.711, 14.621, 15.061, 19.847):
        block(s, m, 0.0, y, 5.801, 13.493, 0.211, 1.171, IVORY)
    ray = v([m @ T(0.0, 10.87, 6.137) @ Z(i * pi / 12) @ T(y=3.046) for i in range(24)])
    block(s, ray, 0.0, 0.0, 0.0, 0.161, 0.471, 0.231, ORO)
    s.add(ball(19, 9), m @ T(0.0, 10.87, 6.27) @ S(0.691), ORO)
    block(s, m, 0.797, 11.771, 6.279, 0.127, 2.937, 0.173, ORO)
    s.add(lion(), m @ T(0.0, 15.583, 5.843) @ S(1.37), ORO)
    s.add(drum(13, 0), m @ T(y=21.781) @ S(0.957, 1.917, 0.957), IRON)
    for x in (-2.443, 2.443):
        s.add(saint(), m @ T(x, 20.77, 0.0) @ S(3.373), TEAL)


@lru_cache(None)
def arched_light(radius, h):
    t = np.linspace(0.0, pi, 23)
    return solid(
        np.r_[np.c_[radius * np.cos(t), h + radius * np.sin(t)], [[-radius, 0.0], [radius, 0.0]]],
        0.214,
    )


def chancel(s, g, span=7.629, count=3, loft=16.48):
    # The baptistery returns around the corner of the Basilica, with two
    # arcaded registers. Silhouettes of ogees and pinnacles reach past the
    # parapet, breaking up the line in front of the leaded domes.
    posts = poses(g, count + 1, span)
    bays = posts[:-1] @ T(x=span * 0.5)
    w = span * count
    block(s, g, w * 0.5, loft * 0.5, -0.177, w, loft, 0.611, PALIDO)
    for y, h, depth in [
        (0.311, 0.622, 1.4),
        (1.061, 0.193, 0.78),
        (1.371, 0.136, 0.917),
        (5.161, 0.211, 0.837),
        (7.973, 0.389, 0.973),
        (8.291, 0.173, 1.311),
        (8.461, 0.193, 1.687),
        (10.296, 0.271, 0.531),
        (loft, 0.371, 0.86),
    ]:
        block(s, g, w * 0.5, y, 0.093, w + 0.31, h, depth, IVORY)
    for x in (-0.417, 0.417):
        colonnade(s, posts @ T(x, 0.496, 0.543), 4.617, 0.257, PORPHYRY)
        colonnade(s, posts @ T(x, 8.446, 0.37), 5.891, 0.203, TUFO)
    block(s, posts, 0.0, 8.616, 0.213, 0.567, 16.337, 0.871, ISTRIA)
    for y, r, h in [(1.37, 2.411, 3.713), (9.637, 2.851, 4.117)]:
        s.add(arched_light(r, h), bays @ T(y=y, z=0.17), NIGHT if y < 3.0 else GLASS)
        for ii, (d, paint) in enumerate(
            [(-0.046, ORO), (0.131, PORPHYRY), (0.343, IVORY), (0.563, IVORY)]
        ):
            s.add(
                arch(r + d, r + d + 0.219, 0.319, n=21),
                bays @ T(y=y + h, z=0.341 + 0.091 * ii),
                paint,
            )
        block(s, bays, 0.0, y + h, 0.369, r * 2.0, 0.249, 0.217, IVORY)
        for x in (-2.43, -1.47, -0.509, 0.509, 1.47, 2.43):
            if abs(x) > r:
                continue
            rise = h + sqrt(r * r - x * x)
            block(s, bays, x, y + rise * 0.5, 0.356, 0.115, rise, 0.187, IRON)
        if y > 3.0:
            for x in (-1.107, 1.107):
                colonnade(s, bays @ T(x, y, 0.463), h, 0.144, PALIDO)
                s.add(arch(0.699, 0.823, 0.317, n=12), bays @ T(x, y + h - 0.827, 0.427), IVORY)
            block(s, bays, 0.0, y + 1.179, 0.313, r * 2.0, 0.081, 0.197, IRON)
        else:
            for dx in (-0.854, 0.854):
                block(s, bays, dx, y + 1.759, 0.39, 1.637, 3.511, 0.241, PORTA)
                for k in range(3):
                    block(s, bays, dx, y + 0.58 + k * 1.133, 0.517, 1.297, 0.857, 0.137, INSET)
    rail = poses(g, count * 12, span / 12.0) @ T(0.0, 9.309, 0.671)
    s.add(drum(6, 0), rail @ S(0.083, 1.683, 0.083), IVORY)
    block(s, g, w * 0.5, 10.117, 0.531, w, 0.216, 0.73, IVORY)
    spears = lathe(
        [
            (0.563, 0.0),
            (0.617, 0.271),
            (0.419, 0.431),
            (0.319, 1.417),
            (0.234, 1.749),
            (0.053, 3.731),
        ],
        8,
    )
    s.add(spears, posts @ T(y=loft, z=0.391), IVORY)
    s.add(ball(11, 5), posts @ T(y=loft + 3.777, z=0.391) @ S(0.221), ORO)
    for level in (0.0, 1.0):
        x = np.linspace(0.0, 0.5, 9)
        x = np.r_[x, 0.5 + x[1:]]
        y = (x - 0.61) ** 3 + 1.391 * x
        contour = np.c_[x * span * 0.466, loft + 1.874 - y * 2.013]
        ridge = solid(np.r_[contour, contour[::-1] + [0.0, 0.291]], 0.413)
        s.add(ridge, bays @ T(z=0.583) @ S(1.0 - 2.0 * level, 1.0, 1.0), IVORY)
    s.add(saint(), bays @ T(y=loft + 2.381, z=0.617) @ S(1.957), ORO)
    # Miniature roof rails and warm lead returning over each half-bay.
    block(s, g, w * 0.5, loft + 0.057, -2.14, w, 0.169, 4.137, LEAD)


def basilica(s):
    m = T(39.311, QUAY, -143.393) @ Y(-pi / 2)
    block(s, m, 0.0, 8.197, 0.0, 42.71, 16.414, 75.31, SHELL)
    block(s, m, 0.0, 9.473, 0.0, 60.571, 19.171, 29.383, IVORY)
    block(s, m, 0.0, 16.771, 0.0, 23.817, 11.917, 71.671, WARM)
    block(s, m, 0.0, 16.661, 0.0, 57.629, 7.83, 20.61, WARM)
    chancel(s, m @ T(21.376, 0.0, 37.433) @ Y(pi / 2))
    chancel(s, m @ T(30.294, 0.0, 14.511) @ Y(pi / 2), 7.26, 4, 19.317)
    chancel(s, m @ T(21.376, 0.0, -14.711) @ Y(pi / 2))
    # Five domes rising out of the Greek-cross plan.
    for j, (x, z) in enumerate(
        [(0.0, 0.0), (22.0, 0.0), (-22.0, 0.0), (0.0, 22.91), (0.0, -22.91)]
    ):
        h = 25.671 if not j else 20.217
        r = 12.217 if not j else 10.321
        g = m @ T(x, h, z)
        disc(s, g, -1.637, r * 0.944, 8.997, ISTRIA, 32)
        a = v([g @ Y(tau * i / 20) @ T(z=r * 0.951) for i in range(20)])
        block(s, a, 0.0, 0.697, 0.0, 1.373, 2.961, 0.241, GLASS)
        block(s, a, r * 0.154, 0.611, 0.0, 0.437, 3.49, 0.413, PALIDO)
        disc(s, g, 2.384, r * 1.013, 0.817, IVORY)
        dome(s, g @ T(y=3.0), r, r * 1.076, LEAD, 16)
    front = m @ T(z=37.739)
    for j in range(5):
        d = (j - 2) * 9.921
        g = front @ T(x=d)
        block(s, g, 0.0, 7.719, -0.817, 10.161, 15.437, 1.691, IVORY)
        block(s, g, 0.0, 2.834, 0.114, 5.419, 5.667, 0.47, NIGHT)
        block(s, g, 0.0, 12.987, 0.079, 7.481, 7.74, 0.117, GLASS)
        for y in (5.571, 14.517):
            for r in (2.91, 3.214, 3.53, 3.991):
                s.add(
                    arch(r, r + 0.277, 0.871, n=16),
                    g @ T(y=y, z=r * 0.337 - 0.761),
                    IVORY if r != 3.214 else ORO,
                )
        for x in (-4.571, -3.993, -3.217, 3.217, 3.993, 4.571):
            colonnade(s, g @ T(x, 0.0, 0.981), 5.813, 0.231, PALIDO)
        block(s, g, 0.0, 9.831, 0.351, 10.231, 0.439, 2.461, IVORY)
        ped = m @ T(d, 17.787, 37.871)
        s.add(roof(), ped @ S(8.336, 3.917, 1.177), IVORY)
        s.add(saint(), ped @ T(y=3.331) @ S(2.964), ORO)
    for j in range(6):
        g = front @ T((j - 2.5) * 9.921, 0.0, 0.0)
        colonnade(s, g @ T(y=9.717), 11.713, 0.471)
        s.add(lathe([(0.839, 21.417), (0.917, 22.071), (0.174, 24.417)], 8), g, LEAD)
        s.add(ball(9, 5), g @ T(y=24.67) @ S(0.283), ORO)


def columns(s):
    for i, (x, z) in enumerate([(9.163, -11.777), (-12.29, -10.147)]):
        g = T(x, QUAY, z)
        block(s, g, 0.0, 0.177, 0.0, 4.79, 0.357, 4.791, CHALK0)
        block(s, g, 0.0, 0.457, 0.0, 3.899, 0.257, 3.901, IVORY)
        block(s, g, 0.0, 0.731, 0.0, 3.217, 0.311, 3.217, INSET)
        block(s, g, 0.0, 1.037, 0.0, 2.91, 0.331, 2.91, IVORY)
        stone = mat("b2a292" if i else "a98d7e", 0.133, 0.584, 0.0, 0.093, 215)
        s.add(
            lathe(
                [
                    (1.451, 1.197),
                    (1.239, 1.431),
                    (1.147, 1.613),
                    (1.191, 1.769),
                    (0.937, 1.939),
                    (0.911, 2.364),
                    (0.891, 6.78),
                    (0.817, 12.677),
                    (0.943, 12.814),
                    (0.967, 13.16),
                ],
                23,
            ),
            g,
            stone,
        )
        disc(s, g, 13.297, 1.117, 0.391, ISTRIA, 18)
        crown = lathe([(1.023, 13.391), (1.361, 13.99), (1.397, 14.14)], 29, 13, 0.093)
        s.add(crown, g, IVORY)
        block(s, g, 0.0, 14.293, 0.0, 2.846, 0.314, 2.873, IVORY)
        if not i:
            s.add(lion(), g @ T(0.0, 14.439, 0.0) @ Y(-0.211) @ S(0.911, 0.983, 0.793), TEAL)
        else:
            s.add(draped(0), g @ T(0.0, 14.847, 0.0) @ Y(0.617) @ S(1.613), LIME)
            s.add(ball(13, 5), g @ T(0.0, 14.596, 0.0) @ S(1.17, 0.23, 0.493), CHALK0)
            s.add(drum(9, 0.0), g @ T(0.741, 16.347, 0.0) @ S(0.051, 3.79, 0.051), IRON)


def pavement(s):
    # Contrasting Istrian bands over trachyte. Group paving in perspective.
    for x in np.array([-16.0, -12.117, 0.0, 12.231, 17.33]):
        for d in (-0.304, 0.304):
            block(s, I, x + d, QUAY + 0.021, -69.0, 0.319, 0.043, 119.0, INLAY)
    for y in np.arange(-19.0, -118.0, -10.317):
        block(s, I, -0.711, QUAY + 0.021, y, 42.17, 0.041, 0.417, INLAY)
    for i in range(12):
        f = i / 11.0
        x = mix(-164.0, -2.0, f)
        z = mix(-126.0, -161.0, f)
        a = mix(-71.0, -93.0, f)
        for d in (-0.241, 0.241):
            block(s, I, x + d, QUAY + 0.02, 0.5 * (z + a), 0.297, 0.043, a - z, INLAY)
    for j in (0.0, 0.51, 1.0):
        a = T(-164.0, QUAY + 0.023, mix(-71.0, -126.0, j)) @ Y(mix(0.137, 0.211, j))
        for d in (-0.247, 0.247):
            block(s, a, 81.0, 0.0, d, 162.0, 0.047, 0.244, INLAY)
    # The flagpoles extend through marble plinths.
    for i, x in enumerate((-25.617, -22.391, -19.103)):
        a = T(x, QUAY, -126.971 - i * 14.417)
        block(s, a, 0.0, 0.191, 0.0, 2.317, 0.39, 2.317, ISTRIA)
        disc(s, a, 1.173, 0.413, 2.146, TEAL, 12)
        disc(s, a, 12.581, 0.143, 23.147, mat("9a3023", 0.27, 0.53, 0.0, 0.036), 11)
        s.add(ball(12, 7), a @ T(y=24.31) @ S(0.24), ORO)
    lamps = [[x, QUAY, 5.07 - 0.091 * x] for x in np.linspace(-48.0, 97.0, 15)]
    lamps += [[x, QUAY, z] for x in (-17.131, 17.174) for z in np.arange(-21.0, -97.0, -15.67)]
    a = series(lamps)
    s.add(
        lathe(
            [
                (0.273, 0.0),
                (0.284, 0.241),
                (0.197, 0.386),
                (0.164, 1.417),
                (0.097, 1.613),
                (0.089, 4.717),
                (0.167, 5.134),
            ],
            9,
        ),
        a,
        LANTERN,
    )
    for sign in (-1, 0, 1):
        g = a @ T(sign * 0.691, 4.951 + 0.431 * (1 - abs(sign)), 0.0)
        if sign:
            beam(s, a, (0.0, 4.417, 0.0), (sign * 0.691, 5.073, 0.0), 0.067, 0.073, LANTERN)
        s.add(lathe([(0.123, 0.0), (0.23, 0.591)], 6), g, GLIMMER)
        s.add(
            lathe([(0.253, 0.567), (0.217, 0.641), (0.053, 0.791), (0.011, 0.917)], 6), g, LANTERN
        )


def crowd(s):
    # Small groups stroll parallel to the quay, linger below the columns
    # or cross to the Basilica. Keep walkers clear for the full exposure.
    rng = np.random.default_rng(116831)
    people = []
    for j in range(135):
        if j < 68:
            x = rng.uniform(-49.48, 92.03)
            z = rng.uniform(-16.71 if x > 16.0 else -2.874, 3.911 - 0.071 * x)
            az = (1 if j % 2 else -1) * 1.627
        elif j < 104:
            x = rng.uniform(-14.0, 15.871)
            z = rng.uniform(-107.0, -17.313)
            az = pi * (j % 2)
        else:
            x = rng.uniform(-142.0, -32.0)
            z = rng.uniform(-123.91, -91.19)
            az = pi * 0.5 * (1 if j % 2 else -1)
        pace = rng.uniform(0.617, 1.14) if j % 5 else 0.0
        if pace == 0.0:
            az = rng.uniform(-1.3, 1.3)
        for i in range(int(rng.choice([1, 1, 1, 2, 2, 2, 3, 4]))):
            xx = x + i * 0.918 * cos(az) + rng.normal(0.0, 0.26)
            zz = z - i * 0.918 * sin(az) + rng.normal(0.0, 0.24)
            if zz > 5.681 - 0.083 * xx or zz < -99.0 and xx > -1.0:
                continue
            if min(hypot(xx - 9.0, zz + 11.8), hypot(xx + 12.0, zz + 10.1)) < 3.13:
                continue
            if any((xx - p[0]) ** 2 + (zz - p[2]) ** 2 < 0.497 for p in people):
                continue
            people.append(
                (xx, QUAY + 0.047, zz, az + rng.normal(0.0, 0.117), pace, rng.uniform(0.871, 1.073))
            )
    footfall(s, people, centre=71.247, seed=741, variations=9)


def flight(s):
    rng = np.random.default_rng(116)
    for j in range(31):
        if j < 9:
            x, y, z = rng.normal((9.0, 7.14, 41.0), (16.0, 1.07, 6.21))
            speed = rng.uniform(8.13, 11.741)
            epoch = 71.311
        elif j < 22:
            x, y, z = rng.normal((-74.0, 68.17, -74.0), (9.14, 3.191, 9.117))
            speed = -rng.uniform(9.731, 13.114)
            epoch = 72.57
        else:
            x, y, z = rng.normal((-113.0, 101.41, -3.0), (13.16, 4.187, 17.13))
            speed = rng.uniform(8.96, 15.117)
            epoch = 73.74

        def fly(c, x=x, y=y, z=z, epoch=epoch, speed=speed):
            dt = c.t - epoch
            return (x + speed * dt, y + 1.13 * dt + 0.227 * sin(4.411 * dt + x), z + 1.911 * dt)

        airborne(s, fly, atan2(speed, 1.911), rng.uniform(0.796, 1.077), j + 917)


def piazza(s, people=True):
    library(s)
    ranges(s)
    basilica(s)
    columns(s)
    pavement(s)
    if people:
        crowd(s)
    flight(s)
