"""Common mouldings, cast-ironwork and masonry for the London unit.
Lengths are in metres. In each object's local frame the façade faces +Z.
"""

from gothic import *

# Tarnished wartime iron, gilt, soot-darkened Anston stone and Portland stone.
opal = mat("fff0d6", 0.011, 0.417, 0.0, 0.013, 160)
ink = mat("101723", 0.31, 0.353, 0.0, 0.034, 161)
pitch = mat("0c1120", 0.18, 0.497, 0.0, 0.044, 161)
ebony = mat("1e2932", 0.46, 0.337, 0.0, 0.088, 161)
gild = mat("d69d42", 0.846, 0.381, 0.0, 0.12, 162)
leaf = mat("e4b761", 0.861, 0.316, 0.012, 0.09, 162)
tarnish = mat("997546", 0.71, 0.454, 0.0, 0.17, 162)
cliff = mat("b7a688", 0.023, 0.787, 0.0, 0.132, 163, 0.0, 0.0)
drip = mat("756951", 0.049, 0.766, 0.0, 0.136, 163, 0.0, 0.0)
portland = mat("cecbba", 0.033, 0.742, 0.0, 0.116, 163, 1.0, 0.0)
dressed = mat("c9b897", 0.041, 0.717, 0.0, 0.11, 163, 0.0, 1.0)
whitestone = mat("dcd5c1", 0.036, 0.773, 0.0, 0.11, 163, 1.0, 1.0)
charcoal = mat("2f2c2d", 0.051, 0.863, 0.0, 0.114, 163, 0.0, 1.0)
verdigris = mat("365454", 0.56, 0.401, 0.0, 0.151, 165)
zinc = mat("36444b", 0.58, 0.44, 0.0, 0.138, 165)
leadwork = mat("555d62", 0.62, 0.467, 0.0, 0.118, 165)
lantern = mat("18232f", 0.19, 0.239, 0.0, 0.056, 166)
whisper = mat("0e171c", 0.09, 0.658, 0.0, 0.071)
palegold = mat("cda15d", 0.777, 0.418, 0.0, 0.114, 162)


def place(m, parts):
    """Broadcast local placements on all instances without a Python draw loop."""
    frame = v(m).reshape(-1, 4, 4)
    q = v(parts).reshape(-1, 4, 4)
    return (frame[:, None] @ q[None]).reshape(-1, 4, 4)


def around(n, phase=0.0):
    return v([Y((i + phase) * tau / n) for i in range(n)])


def radial(n, phase=0.0):
    return v([Z(-(i + phase) * tau / n) for i in range(n)])


def dress(s, m, pos, dims, paint=dressed, bevel=0.0):
    s.add(cube(bevel, 1), m @ T(pos) @ S(dims), paint)


def disc(s, m, r, depth, paint, n=64):
    s.add(drum(n, 0.0), m @ X(pi / 2.0) @ S(r, depth, r), paint)


def bezel(s, m, r, width, depth, paint, n=72):
    s.add(wheel(1.0 - width / r, n), m @ X(pi / 2) @ S(r, depth, r), paint)


def roll(s, m, r, width, paint, n=36, k=6):
    s.add(rim(width / r, n, k), m @ X(pi / 2.0) @ S(r), paint)


def beads(s, m, r, diameter, n, paint, high=False):
    a = tau * np.arange(n) / n
    pos = series(np.c_[r * np.sin(a), r * np.cos(a), 0.0 * a], diameter * 0.5)
    s.add(ball(10, 6) if high else ball(7, 4), place(m, pos), paint)


def course(s, m, h, r, profile, paint, segments=40, flutes=0, ripple=0.0):
    s.add(lathe([(r + dr, h + dh) for dh, dr in profile], segments, flutes, ripple), m, paint)


def string(s, m, h, r, w, paint, segments=72):
    course(
        s,
        m,
        h,
        r,
        [
            (-w * 0.5, -w * 0.22),
            (-w * 0.5, 0.0),
            (-w * 0.32, w * 0.19),
            (0.0, w * 0.21),
            (w * 0.39, w * 0.09),
            (w * 0.5, 0.0),
            (w * 0.5, -w * 0.22),
        ],
        paint,
        segments,
    )


def profile(s, m, h, r, data, paint):
    s.add(square_profile([(h + dh, r + dr) for dh, dr in data]), m, paint)


def rods(s, m, start, end, r, paint, n=8):
    s.add(drum(n, 0), m @ bar(start, end, r), paint)


def florette(s, m, paint, heart, k=4, detail=0):
    # A dimensional, fluted Tudor rosette with inner seed and displaced petals.
    petals = place(m, radial(k))
    petal = ball(9 + detail * 3, 5 + detail * 2)
    s.add(petal, petals @ T(0.0, 0.498, 0.0) @ X(0.21) @ S(0.294, 0.481, 0.174), paint)
    if detail:
        s.add(petal, petals @ T(0.0, 0.552, 0.101) @ X(0.171) @ S(0.067, 0.277, 0.116), heart)
    s.add(ball(10, 6), m @ T(z=0.18) @ S(0.306, 0.306, 0.267), heart)


@lru_cache(None)
def crocketed(n=7):
    bits = [
        lathe(
            [
                (0.097, 0.0),
                (0.108, 0.029),
                (0.108, 0.047),
                (0.089, 0.068),
                (0.078, 0.223),
                (0.091, 0.24),
                (0.091, 0.259),
                (0.068, 0.27),
                (0.014, 0.877),
                (0.032, 0.899),
                (0.031, 0.922),
                (0.01, 0.94),
                (0.0, 1.0),
            ],
            8,
            4,
            0.119,
        )
    ]
    bud = ball(6, 3)
    for t in np.linspace(0.331, 0.81, n):
        for i in range(4):
            q = Y(i * pi * 0.5) @ T(0.0, t, 0.119 - 0.097 * t) @ X(0.57)
            bits.append(bud.place(q @ S(0.017, 0.041, 0.018)))
    return join(*bits)


def pinnacles(s, m, h, stone, small=True):
    s.add(crocketed(4 if small else 7), m @ S(h), stone)


@lru_cache(None)
def slope(w=1.0):
    # Four folds of a mansard or pitched roof. Local eaves span 1x1.
    z = w * 0.5
    p = v([[-0.5, 0, -0.5], [0.5, 0, -0.5], [0.5, 0, 0.5], [-0.5, 0, 0.5], [-z, 1, 0], [z, 1, 0]])
    faces = [[4, 5, 1, 0], [5, 2, 1], [5, 4, 3, 2], [4, 0, 3]]
    return join(
        *[Shape(p[f], [[0, 1, 2], [0, 2, 3]] if len(f) > 3 else [[0, 1, 2]]) for f in faces]
    )


def folded_roof(s, m, w, d, y, h, surf=zinc, hip=0.77):
    s.add(slope(hip), m @ T(y=y) @ S(w, h, d), surf)
    dress(s, m, (0.0, y + h, 0.0), (w * hip + 0.08, 0.151, 0.221), leadwork)
    for k in (-1, 1):
        dress(s, m, (0.0, y + 0.021, d * 0.5 * k), (w + 0.11, 0.168, 0.17), leadwork)


def lattice(s, m, h, width, n, paint):
    """An exterior row of tall cast-iron bars with two rails."""
    x = np.linspace(-width * 0.5, width * 0.5, n)
    ms = series(np.c_[x, x * 0.0 + h * 0.5, x * 0.0], 1.0)
    s.add(cube(0), place(m, ms) @ S(0.036, h, 0.036), paint)
    for y0 in (0.149, h):
        dress(s, m, (0.0, y0, 0.0), (width + 0.08, 0.063, 0.071), paint)
