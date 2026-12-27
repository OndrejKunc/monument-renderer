"""The four dials. Cast letters, pierced ornament and motion on one arbor."""

from abbey_detail import *
from scipy.interpolate import CubicSpline


@lru_cache(None)
def character(mark):
    # The hour strokes have spear-shaped ends. The X has a crossbar and
    # a curling tail, and the numeral IV is used on the fourth cartouche.
    upright = [
        (-0.046, -0.252),
        (-0.081, -0.279),
        (0.0, -0.343),
        (0.082, -0.279),
        (0.046, -0.252),
        (0.046, 0.249),
        (0.083, 0.274),
        (0.0, 0.343),
        (-0.083, 0.274),
        (-0.046, 0.249),
    ]
    if mark == "I":
        return solid(upright, 0.051), 0.171
    if mark == "V":
        a = [
            (-0.192, 0.264),
            (-0.116, 0.342),
            (-0.043, 0.272),
            (-0.068, 0.238),
            (0.022, -0.187),
            (0.107, 0.236),
            (0.066, 0.279),
            (0.127, 0.337),
            (0.191, 0.273),
            (0.152, 0.231),
            (0.046, -0.227),
            (0.072, -0.272),
            (0.0, -0.343),
            (-0.087, -0.254),
            (-0.058, -0.226),
            (-0.153, 0.221),
        ]
        return solid(a, 0.051), 0.382
    # Pugin's blackletter ten. One curving stem, forked foot and small serifs.
    body = [
        (-0.132, -0.276),
        (-0.074, -0.218),
        (-0.055, 0.23),
        (-0.121, 0.262),
        (-0.035, 0.339),
        (0.044, 0.276),
        (0.051, 0.138),
        (0.109, 0.201),
        (0.157, 0.26),
        (0.186, 0.231),
        (0.159, 0.153),
        (0.049, 0.031),
        (0.047, -0.021),
        (0.136, -0.189),
        (0.183, -0.214),
        (0.123, -0.309),
        (0.066, -0.268),
        (0.003, -0.129),
        (-0.012, -0.249),
        (0.027, -0.283),
        (-0.065, -0.342),
    ]
    bar = [
        (-0.176, 0.085),
        (-0.136, 0.129),
        (-0.111, 0.087),
        (-0.032, 0.087),
        (-0.032, 0.032),
        (-0.12, 0.032),
        (-0.169, -0.064),
    ]
    return join(solid(body, 0.051), solid(bar, 0.052)), 0.38


@lru_cache(None)
def numerals():
    cast = []
    for i, word in enumerate(
        ("XII", "I", "II", "III", "IV", "V", "VI", "VII", "VIII", "IX", "X", "XI")
    ):
        text = [character(c) for c in word]
        x = -0.5 * sum(w for _, w in text)
        for obj, w in text:
            m = Z(-i * tau / 12.0 - (x + 0.5 * w) / 2.332) @ T(0.0, 2.329, 0.029)
            cast.append(obj.place(m))
            x += w
    return join(*cast)


def minutes(s, mt):
    # A lit flange appears inside the dark outer frame.
    disc(s, mt @ T(z=-0.076), 3.523, 0.148, opal, 232)
    for r, wd, deep, z, col in [
        (3.794, 0.278, 0.219, -0.097, tarnish),
        (3.769, 0.058, 0.151, -0.016, leaf),
        (3.697, 0.147, 0.13, -0.054, gild),
        (3.588, 0.092, 0.146, 0.039, tarnish),
        (3.534, 0.037, 0.164, 0.063, leaf),
        (3.481, 0.046, 0.1, 0.049, ink),
        (3.213, 0.061, 0.084, 0.033, ink),
        (2.816, 0.072, 0.077, 0.034, ink),
        (2.689, 0.071, 0.091, 0.042, ink),
        (2.024, 0.049, 0.067, 0.033, ink),
        (1.916, 0.061, 0.099, 0.042, ink),
        (1.857, 0.031, 0.081, 0.027, tarnish),
    ]:
        bezel(s, mt @ T(z=z), r, wd, deep, col, 192)
    for r, w, z, col in [
        (3.762, 0.019, 0.061, leaf),
        (3.645, 0.021, 0.036, leaf),
        (3.564, 0.016, 0.119, gild),
        (3.489, 0.021, 0.096, ebony),
        (3.191, 0.011, 0.078, ebony),
        (2.771, 0.013, 0.081, ink),
    ]:
        roll(s, mt @ T(z=z), r, w, col, 192, 6)
    beads(s, mt @ T(z=0.042), 3.692, 0.051, 130, leaf)
    sixty = place(mt, radial(60))
    twelve = place(mt, radial(12))
    shifted = place(mt, radial(12, 0.5))
    # Thin lead came between the larger figures and their frosted glass.
    dress(s, sixty, (0.0, 2.334, 0.004), (0.014, 0.626, 0.024), tarnish)
    dress(s, sixty, (0.0, 2.996, 0.033), (0.052, 0.447, 0.072), ink, 0.067)
    s.add(ball(8, 4), sixty @ T(0.0, 3.184, 0.079) @ S(0.023, 0.026, 0.014), ebony)
    s.add(ball(7, 4), sixty @ T(0.0, 2.771, 0.084) @ S(0.024, 0.024, 0.016), ebony)
    # Spearhead at each fifth minute, with a cast quatrefoil and two curls.
    spear = [
        (-0.054, 2.69),
        (-0.054, 2.926),
        (-0.137, 2.932),
        (-0.16, 2.893),
        (-0.196, 2.988),
        (-0.16, 3.049),
        (-0.122, 3.011),
        (-0.061, 3.018),
        (-0.054, 3.172),
        (-0.107, 3.253),
        (0.0, 3.455),
        (0.107, 3.253),
        (0.054, 3.172),
        (0.061, 3.018),
        (0.122, 3.011),
        (0.16, 3.049),
        (0.196, 2.988),
        (0.16, 2.893),
        (0.137, 2.932),
        (0.054, 2.926),
        (0.054, 2.69),
    ]
    s.add(solid(spear, 0.062), twelve @ T(z=0.064), ink)
    s.add(cube(0.054, 1), twelve @ T(0.0, 2.984, 0.097) @ Z(pi / 4) @ S(0.106, 0.106, 0.017), ebony)
    s.add(cube(0.022, 1), twelve @ T(0.0, 1.942, 0.048) @ Z(pi / 4) @ S(0.096, 0.096, 0.071), ink)
    dress(s, shifted, (0.0, 1.94, 0.035), (0.028, 0.099, 0.068), ink)
    s.add(numerals(), mt, ink)


def gear(s, mt):
    # The inner rosette has twelve eyelets and a second interlaced row of
    # cusped petals. All the rods are in front of the opal glass.
    flower = place(mt, radial(12))
    mid = place(mt, radial(12, 0.5))
    bezel(s, flower @ T(y=0.423, z=0.027), 0.117, 0.021, 0.054, gild, 28)
    bezel(s, mt @ T(z=0.07), 0.322, 0.041, 0.09, ebony, 64)

    def scroll(base, coords, r, z, col, segments=18):
        t = np.linspace(0.0, 1.0, len(coords))
        p = CubicSpline(t, v(coords), bc_type="natural")(np.linspace(0.0, 1.0, segments))
        s.add(ribbon(np.c_[p, p[:, 0] * 0.0 + z], r, 6), base, col)

    for k in (-1, 1):
        a, b = flower, mid
        scroll(
            a,
            [
                (0.0, 0.533),
                (k * 0.137, 0.581),
                (k * 0.192, 0.689),
                (k * 0.231, 0.797),
                (k * 0.364, 0.933),
                (k * 0.377, 1.083),
                (k * 0.351, 1.211),
                (k * 0.381, 1.318),
            ],
            0.014,
            0.026,
            gild,
        )
        scroll(
            b,
            [
                (0.0, 0.422),
                (k * 0.092, 0.571),
                (k * 0.097, 0.734),
                (k * 0.158, 0.948),
                (k * 0.237, 1.061),
                (k * 0.234, 1.176),
                (k * 0.128, 1.327),
                (0.0, 1.414),
            ],
            0.014,
            0.026,
            gild,
        )
        rods(s, a, [0.0, 1.809, 0.029], [k * 0.377, 1.318, 0.029], 0.015, gild)
        rods(s, b, [0.0, 1.411, 0.029], [k * 0.238, 1.803, 0.029], 0.014, gild)
    dress(s, flower, (0.0, 1.49, 0.029), (0.022, 0.63, 0.043), gild)
    s.add(ball(9, 5), mid @ T(y=1.414, z=0.037) @ S(0.027), leaf)


def arrows(s, mt):
    # A 22:08 silhouette keeps the two hands clear of each other. Both
    # hands continue to advance at their respective rates through the blackout.
    minute = [
        (-0.086, -0.413),
        (-0.119, -0.288),
        (-0.119, 0.114),
        (-0.086, 0.278),
        (-0.086, 0.681),
        (-0.079, 1.733),
        (-0.078, 2.741),
        (-0.083, 3.357),
        (-0.049, 3.439),
        (0.0, 3.473),
    ]
    hour = [
        (-0.072, -0.944),
        (-0.257, -0.753),
        (-0.217, -0.551),
        (-0.269, -0.411),
        (-0.151, -0.222),
        (-0.161, 0.361),
        (-0.136, 0.616),
        (-0.176, 0.708),
        (-0.187, 0.881),
        (-0.129, 0.923),
        (-0.119, 1.352),
        (-0.164, 1.411),
        (-0.151, 1.577),
        (-0.194, 1.69),
        (-0.276, 1.768),
        (-0.324, 1.918),
        (-0.286, 2.019),
        (-0.319, 2.087),
        (-0.24, 2.107),
        (-0.142, 2.436),
        (0.0, 2.707),
    ]
    # The mechanism sits in local +Z, separated by the two nested shafts.
    for i, coords in enumerate((hour, minute)):
        outline = coords + [(-x, y) for x, y in reversed(coords[:-1])]
        depth = 0.092 if i else 0.121
        hand = solid(outline, depth)
        origin = mt @ T(z=0.392 if i else 0.218)
        angle = -(8.0 / 60.0 if i else (10.0 + 8.0 / 60.0) / 12.0) * tau
        # The arbor rotation in the vertex pass also moves its cast shadow.
        active = (160.0, float(i), 0.0, 160.0)
        m = origin @ Z(angle)
        s.add(hand, m, ink, extra=active)
        edge = v(outline + [outline[0]])
        s.add(
            ribbon(np.c_[edge, edge[:, 0] * 0.0 + depth * 0.489], 0.0096 if i else 0.0128, 7),
            m,
            ebony,
            extra=active,
        )
        for y in [0.36, 1.49, 2.601, 3.27] if i else [-0.611, 0.382, 0.794, 1.428, 1.99]:
            s.add(
                drum(10, 0.12),
                m @ T(y=y, z=depth * 0.51) @ X(pi / 2) @ S(0.023, 0.019, 0.023),
                ebony,
                extra=active,
            )
    for r, d, z, col in [
        (0.291, 0.116, 0.143, ink),
        (0.234, 0.34, 0.306, ink),
        (0.253, 0.088, 0.493, ebony),
        (0.223, 0.076, 0.547, ink),
        (0.163, 0.029, 0.597, ebony),
        (0.069, 0.048, 0.639, ink),
    ]:
        disc(s, mt @ T(z=z), r, d, col)
    roll(s, mt @ T(z=0.584), 0.198, 0.009, ebony)
    beads(s, mt @ T(z=0.611), 0.121, 0.029, 8, ebony)


def spandrels(s, mt):
    cross = place(mt, radial(4))
    # An ornamental square with a returning moulding of gilded bead and reel.
    for y, h, z, w, d, col in [
        (3.791, 0.051, 0.041, 7.597, 0.136, gild),
        (3.846, 0.063, 0.071, 7.744, 0.133, leaf),
        (3.907, 0.054, 0.04, 7.876, 0.088, ink),
        (3.981, 0.083, 0.073, 8.044, 0.181, gild),
        (4.144, 0.216, 0.072, 8.507, 0.334, dressed),
        (4.274, 0.064, 0.243, 8.667, 0.117, drip),
        (4.349, 0.109, 0.177, 8.786, 0.246, dressed),
    ]:
        dress(s, cross, (0.0, y, z), (w, h, d), col, 0.033)
    m = cross @ T(3.133, 3.133, 0.008)
    disc(s, m, 0.558, 0.113, pitch)
    bezel(s, m @ T(z=0.089), 0.564, 0.031, 0.156, gild)
    roll(s, m @ T(z=0.184), 0.524, 0.022, leaf)
    petals = place(m, radial(4))
    disc(
        s,
        petals @ T(y=0.285, z=0.087),
        0.173,
        0.071,
        mat("172653", 0.303, 0.453, 0.0, 0.057, 161),
        32,
    )
    roll(s, petals @ T(y=0.273, z=0.143), 0.188, 0.02, gild, 28)
    beads(s, m @ T(z=0.211), 0.494, 0.042, 29, gild)
    florette(s, m @ T(z=0.239) @ S(0.36), gild, tarnish, 5, 1)
    florette(s, m @ T(z=0.319) @ Z(0.62) @ S(0.196), leaf, gild, 5)
    # Cropped leaves under the two pointed returns of the archivolt.
    motif = [
        (0.0, 0.0),
        (0.0, 0.462),
        (0.054, 0.618),
        (0.163, 0.669),
        (0.256, 0.643),
        (0.319, 0.546),
        (0.298, 0.447),
        (0.246, 0.415),
        (0.192, 0.442),
        (0.154, 0.531),
        (0.123, 0.512),
        (0.101, 0.432),
        (0.096, 0.284),
        (0.156, 0.341),
        (0.216, 0.331),
        (0.233, 0.272),
        (0.207, 0.224),
        (0.101, 0.163),
        (0.076, 0.03),
    ]
    curling = solid(motif, 0.068)
    for k in (-1, 1):
        m0 = cross if k > 0 else cross @ S(-1.0, 1.0, 1.0)
        s.add(curling, m0 @ T(1.862, 3.661, 0.098) @ Z(-1.68) @ S(0.879, 1.123, 0.797), gild)
        s.add(curling, m0 @ T(2.639, 3.654, 0.092) @ Z(1.481) @ S(-0.612, 1.029, 0.743), tarnish)
        roll(s, m0 @ T(2.493, 3.527, 0.102), 0.151, 0.027, gild, 24)
        rods(s, m0, [1.26, 3.749, 0.118], [2.558, 3.719, 0.118], 0.019, leaf)


def dial(s, mt):
    dress(s, mt, (0.0, 0.0, -0.271), (8.64, 8.64, 0.36), charcoal, 0.013)
    dress(s, mt, (0.0, 0.0, -0.148), (7.941, 7.941, 0.191), pitch)
    minutes(s, mt)
    gear(s, mt)
    arrows(s, mt)
    spandrels(s, mt)
