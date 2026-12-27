"""Embankment, Westminster Bridge iron ribs and the tidal reach of the Thames."""

from abbey_detail import *
from abbey_city import coping

iron = mat("29433e", 0.473, 0.451, 0.0, 0.118, 165)
band = mat("3d6557", 0.381, 0.419, 0.0, 0.19, 165)
current = mat("0c1a21", 0.04, 0.226, 0.0, 0.0, 168)
asphalt = mat("282930", 0.041, 0.576, 0.0, 0.084, 169)
damp = mat("49433e", 0.069, 0.667, 0.0, 0.118, 163)


def gas_lamps(s, m, bridge=False):
    # Hooded wartime lanterns. A dim blue glint remains behind the slits.
    post = iron if bridge else ebony
    pole = lathe(
        [
            (0.239, 0.0),
            (0.239, 0.182),
            (0.185, 0.286),
            (0.174, 0.681),
            (0.202, 0.744),
            (0.179, 0.806),
            (0.107, 0.862),
            (0.104, 1.128),
            (0.127, 1.279),
            (0.106, 1.358),
            (0.067, 3.376),
            (0.118, 3.423),
            (0.13, 3.616),
            (0.083, 3.68),
            (0.07, 3.911),
        ],
        10,
        5,
        0.051,
    )
    s.add(pole, m, post)
    top = m @ T(y=3.882)
    if bridge:
        pairs = place(top, [Z(-pi * 0.5), Z(pi * 0.5)])
        rods(s, pairs, [0.0, 0.0, 0.0], [0.0, 0.68, 0.0], 0.053, post, 7)
        rods(s, pairs, [-0.54, 0.0, 0.0], [0.0, 0.661, 0.0], 0.032, post, 7)
        rods(s, top, [0.0, 0.0, 0.0], [0.0, 0.61, 0.0], 0.067, post, 7)
        top = place(top, [T(x=-0.69), T(y=0.58), T(x=0.69)])
    s.add(lathe([(0.125, 0.0), (0.197, 0.116), (0.26, 0.567), (0.086, 0.588)], 6), top, lantern)
    s.add(
        lathe(
            [
                (0.16, 0.343),
                (0.31, 0.349),
                (0.339, 0.628),
                (0.381, 0.675),
                (0.223, 0.741),
                (0.069, 0.913),
                (0.017, 1.096),
            ],
            6,
        ),
        top,
        post,
    )
    rods(s, place(top, around(6)), [0.0, 0.0, 0.111], [0.0, 0.552, 0.297], 0.021, post, 5)


def bridge(s):
    # The seven elliptical arches carry a single deck. Chords, trefoils and
    # keystones share the same span stations so perspective never drifts.
    pitch = 36.49
    deck = T(37.72, 0.0, 16.938) @ Y(-pi * 0.5)
    spans = place(deck, [T(x=(i + 0.5) * pitch) for i in range(7)])
    piers = place(deck, [T(x=i * pitch) for i in range(8)])
    dress(s, piers, (0.0, -2.433, 0.0), (4.716, 7.676, 23.348), coping)
    dress(s, piers, (0.0, -4.211, 0.0), (5.391, 4.118, 24.614), damp)
    piers = place(piers, [T(z=11.477), Y(pi) @ T(z=11.477)])
    s.add(
        lathe(
            [
                (2.746, -6.29),
                (2.479, -3.6),
                (2.338, -3.418),
                (2.102, -2.97),
                (2.214, -2.661),
                (2.057, -2.493),
                (1.834, 1.848),
                (1.941, 1.972),
                (2.128, 2.411),
                (2.184, 2.613),
            ],
            14,
        ),
        piers,
        cliff,
    )
    s.add(drum(16, 0), piers @ T(y=2.691) @ S(2.411, 0.271, 2.411), iron)
    s.add(drum(16, 0), piers @ T(y=2.814) @ S(2.139, 0.089, 2.139), damp)
    bases = piers @ T(y=2.82, z=1.382)
    s.add(
        lathe(
            [
                (0.834, 0.0),
                (0.831, 0.161),
                (0.677, 0.217),
                (0.649, 1.017),
                (0.741, 1.06),
                (0.737, 1.187),
                (0.559, 1.23),
            ],
            8,
        ),
        bases,
        iron,
    )
    s.add(drum(8, 0.0), bases @ T(y=1.242) @ S(0.579, 0.113, 0.579), band)
    dress(s, spans, (0.0, 2.324, 0.0), (pitch + 0.026, 0.816, 23.316), charcoal)
    ribs = place(spans, [T(z=z) for z in np.linspace(-11.284, 11.284, 6)])
    cross = np.linspace(-16.527, 16.527, 35)

    def spring(x):
        return 1.694 - 4.439 * (x / 16.527) ** 2

    deckline = np.c_[cross, spring(cross)]
    s.add(solid(np.r_[deckline, deckline[::-1] + [0.0, -0.644]], 0.496), ribs, iron)
    edges = place(spans, [T(z=11.31), Y(pi) @ T(z=11.31)])
    for dy in (-0.658, 0.014):
        s.add(
            solid(np.r_[deckline + [0.0, dy], deckline[::-1] + [0.0, dy + 0.123]], 0.154),
            edges @ T(z=0.216),
            band,
        )
    for y, h, z, w, tone in [
        (2.031, 0.853, 0.0, 0.981, iron),
        (2.354, 0.17, 0.496, 0.152, band),
        (1.679, 0.201, 0.451, 0.336, band),
        (2.623, 0.257, 0.368, 0.859, iron),
        (2.727, 0.168, 0.841, 0.18, band),
    ]:
        dress(s, edges, (0.0, y, z), (pitch + 0.053, h, w), tone)
    for k in (-1, 1):
        for x in [6.0, 7.53, 9.43, 11.73, 14.58]:
            h = 1.89 - spring(x)
            dress(s, edges, (x * k, 1.888 - h * 0.5, 0.0), (0.264, h, 0.689), iron)
            r = min(0.914, h * 0.363)
            bezel(s, edges @ T((x + 1.173) * k, 1.57 - r, 0.064), r, 0.12, 0.27, band, 14)
    # Open tracery reads as wrought rail even without modern street lighting.
    lattice(s, edges @ T(0.0, 2.717, 0.47), 1.121, pitch, 132, band)
    for n in range(12):
        dress(s, edges, ((n - 5.5) * pitch / 12.0, 3.307, 0.46), (0.139, 1.264, 0.219), iron)
    gas_lamps(s, bases @ T(y=1.27), True)
    # Paving strips sit on the side girders. Continue the pavements, kerbs
    # and road surface down the sloping abutment to the street.
    for sign in (-1, 1):
        dress(s, spans, (0.0, 2.801, sign * 9.564), (pitch + 0.023, 0.151, 3.789), damp)
        dress(s, spans, (0.0, 2.829, sign * 7.599), (pitch + 0.021, 0.213, 0.194), coping)
        for z in (2.116, 5.08):
            dress(s, spans, (0.0, 2.786, sign * z), (pitch + 0.02, 0.029, 0.063), zinc)
    dress(s, spans, (0.0, 2.713, 0.0), (pitch + 0.019, 0.104, 15.151), asphalt)
    dress(s, spans, (0.0, 2.774, 0.0), (pitch + 0.024, 0.036, 0.087), coping)
    dress(s, deck, (-0.971, 0.191, 0.0), (2.173, 4.924, 23.436), damp)
    incline = deck @ T(-27.536, 1.351, 0.0) @ Z(atan(2.761 / 55.071))
    dress(s, incline, (0.0, -1.757, 0.0), (55.259, 3.516, 23.294), damp)
    dress(s, incline, (0.0, 0.019, 0.0), (55.319, 0.043, 15.287), asphalt)
    dress(s, incline, (0.0, 0.051, 0.0), (55.301, 0.031, 0.087), coping)
    for sign in (-1, 1):
        dress(s, incline, (0.0, 0.081, sign * 9.564), (55.293, 0.171, 3.794), damp)
        dress(s, incline, (0.0, 0.112, sign * 7.599), (55.307, 0.223, 0.201), coping)
        for z in (2.116, 5.08):
            dress(s, incline, (0.0, 0.051, sign * z), (55.316, 0.029, 0.063), zinc)
        curb = incline @ T(z=sign * 11.419)
        dress(s, curb, (0.0, 0.472, 0.0), (55.318, 0.646, 0.729), coping)
        dress(s, curb, (0.0, 0.869, 0.0), (55.319, 0.177, 0.849), cliff)
        lattice(s, curb @ T(y=0.94), 0.449, 55.291, 127, iron)
        lamps = place(
            curb, [T(x, k, 0.0) for x, k in [(-19.288, 0.894), (-4.113, 0.895), (11.183, 0.894)]]
        )
        dress(s, lamps, (0.0, 0.0, 0.0), (0.647, 1.051, 0.961), coping)
        gas_lamps(s, lamps @ T(y=0.497) @ Z(-0.051))
    # Sectioned stonework and low parapet on each girder over the piers.
    dress(s, piers, (0.0, 3.271, 0.961), (3.748, 1.034, 0.456), band)
    dress(s, piers, (0.0, 3.819, 0.961), (3.941, 0.16, 0.597), iron)
    # Short blast baffles close the crossing.
    baffles = place(
        incline,
        [
            T(x, 0.0, z)
            for x, z in [(17.286, 3.41), (14.931, -3.229), (-7.117, 3.461), (-6.981, -3.233)]
        ],
    )
    dress(s, baffles, (0.0, 0.513, 0.0), (0.943, 1.031, 6.771), coping)
    dress(s, baffles, (0.0, 1.083, 0.0), (1.124, 0.141, 6.88), damp)
    marks = place(baffles, [T(0.486, 0.511, z) for z in np.linspace(-2.734, 2.73, 6)])
    dress(s, marks @ X(0.4), (0.0, 0.0, 0.0), (0.038, 1.081, 0.317), ebony)


def embankment(s):
    dress(s, I, (0.0, -2.53, -664.0), (3134.0, 5.0, 1361.7), damp)
    dress(s, I, (0.0, -3.414, 16.419), (1263.0, 6.687, 3.267), damp)
    dress(s, I, (0.0, -1.937, 17.386), (1200.0, 3.817, 1.773), coping)
    for y, h, d, w, tone in [
        (-3.968, 0.261, 17.97, 1.09, drip),
        (-1.581, 0.387, 18.134, 0.932, cliff),
        (-0.538, 0.173, 18.45, 0.197, drip),
        (-0.384, 0.273, 18.216, 0.749, coping),
        (-0.091, 0.232, 17.694, 2.227, dressed),
    ]:
        dress(s, I, (0.0, y, d), (1127.0, h, w), tone)
    posts = place(
        I, [T(x, 0.0, 18.206) for x in np.arange(-336.0, 327.0, 10.634) if x < 23.0 or x > 53.0]
    )
    dress(s, posts, (0.0, -1.711, 0.0), (0.826, 5.749, 0.818), cliff)
    dress(s, posts, (0.0, 1.188, 0.0), (1.017, 0.279, 1.137), dressed)
    dress(s, posts, (0.0, -3.627, 0.0), (1.279, 2.157, 1.269), damp)
    lattice(s, posts @ T(5.317, 0.0, 0.0), 1.181, 10.43, 54, iron)
    gas_lamps(s, posts[::2] @ T(0.0, 0.0, -1.92))
    mooring = place(I, [T(x, 0.037, 17.481) for x in np.arange(-251.0, -9.0, 17.8)])
    s.add(drum(8, 0.0), mooring @ T(y=0.271) @ S(0.181, 0.579, 0.181), ebony)
    s.add(drum(8, 0.0), mooring @ T(y=0.544) @ S(0.262, 0.118, 0.262), ebony)
    # Water stairs and an empty landing stage under the Parliament terrace.
    stair = T(-58.461, 0.0, 19.746)
    treads = place(stair, [T(i * 0.338, -0.159 * i, 0.0) for i in range(31)])
    dress(s, treads, (0.0, -0.38, 0.0), (0.371, 0.761, 2.61), drip)
    dress(s, stair, (5.32, -5.144, 0.0), (15.11, 1.41, 3.29), damp)
    dress(s, stair, (5.32, -4.414, 0.0), (15.42, 0.273, 3.847), coping)
    rods(s, stair, [0.0, 1.026, 1.169], [10.147, -3.75, 1.169], 0.059, iron)
    rods(s, treads[::3], [0.0, 0.0, 1.171], [0.0, 1.04, 1.171], 0.049, iron, 7)
    bridge(s)
    # World-space capillary ripples in paint() sit over four longer swells.
    x, z = np.meshgrid(np.linspace(-245.0, 138.0, 379), np.linspace(16.0, 192.0, 204))
    s.add(surface(x, -4.924, z, flip=True), I, current)
