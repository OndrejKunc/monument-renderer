"""The west reading room. Every exposed shelf consists of books grouped by binding,
with separate gilding, wear and text blocks. World scale is a decimetre.
"""

from phonograph import *
from forum import ornament

BAY = 25.813
HALL = 194.0
BASE = -11.201
wood = mat("4d2616", 0.087, 0.39, 0.0, 0.351, 420)
frame = mat("28150d", 0.117, 0.341, 0.0, 0.317, 420, 1)
cornice = mat("8d5927", 0.213, 0.296, 0.0, 0.334, 420)
ironwork = mat("24211f", 0.756, 0.363, 0.0, 0.347, 240)
tanned = mat("9e6d3e", 0.0, 0.741, 0.0, 0.387, 423)
line = mat("3c2317", 0.17, 0.411, 0.0, 0.243, 420)
trim = mat("80552a", 0.507, 0.41, 0.0, 0.29, 421)
window = mat("efbc76", 0.0, 0.47, 0.23, 0.0, 427)
glass = mat("94afd3", 0.0, 0.36, 0.19, 0.0, 427)
orb = mat("ffd587", 0.08, 0.24, 0.0, 0.0, 428)
mantle = mat("ffd18b", 0.081, 0.241, 0.0, 0.0, 429)
inset = mat("322013", 0.387, 0.37, 0.0, 0.249, 430)
shades = (
    "201713",
    "64291f",
    "70442e",
    "5b351f",
    "344343",
    "61372a",
    "332617",
    "413226",
    "271915",
    "352d29",
    "5e4430",
    "703824",
    "49222a",
    "162933",
    "433729",
    "786037",
    "293834",
    "532621",
)


@lru_cache(None)
def folio():
    # Spine faces +Z. End boards make a half-round.
    xx = [-0.5, -0.5, -0.438, -0.29, 0, 0.29, 0.438, 0.5, 0.5]
    zz = [-0.5, 0.303, 0.419, 0.483, 0.507, 0.483, 0.419, 0.303, -0.5]
    obj = surface(np.asarray(xx)[None], np.array([0.0, 1.0])[:, None], np.asarray(zz)[None])
    obj.data[:, 6] = obj.data[:, 0] + 0.5
    obj.data[:, 7] = obj.data[:, 1]
    return obj


def books(s, central=False):
    rng = np.random.default_rng(60832)
    rows = []
    uprights = []
    bindings = []
    pigment = []
    seeds = []
    shapes = []
    ranges = []
    matrices = []
    lower = []
    for side in (-1, 1):
        for j in range(-7, 8):
            z = BAY * j
            # The shelves project into a side bay. Their spines face the aisle.
            edge = T(side * 48.877, 0.0, z) @ Y(-side * pi / 2)
            for x in (-11.71, -0.036, 11.741):
                for h, ht in [(8.1, 38.69), (48.1, 26.201)]:
                    a = edge @ T(x, h, -2.433)
                    uprights.append(a @ S(0.493, ht, 5.174))
            for level in range(17):
                y = BASE + 1.293 + 3.711 * level + 4.661 * (level >= 10)
                wipe = 2.131 + rng.uniform(0.31, 1.173)
                base = edge @ T(y=y)
                rows.append(base @ T(0, -0.116, -1.944) @ S(23.433, 0.275, 5.322))
                count = 8 if central and abs(z) > 84 else 34
                # A plank in the shadow of each shelf.
                for side2 in (-1, 1):
                    step = 11.11
                    book = base @ T(x=side2 * 5.869)
                    weights = np.clip(rng.normal(0.593, 0.19, count), 0.251, 1.207)
                    i = int(np.searchsorted(np.cumsum(weights), step)) + 1
                    width = weights[:i] * step / sum(weights[:i])
                    i = len(width)
                    x = np.cumsum(width) - 0.5 * width - 0.5 * step
                    ring = shades[rng.integers(len(shades))]
                    cloth = mat(ring, 0.031, 0.489, 0.0, 0.176, 425)
                    hi = np.clip(rng.normal(wipe, 0.249, i), 1.83, 3.376)
                    dz = hi * rng.uniform(0.564, 0.766, i)
                    nz = rng.uniform(-0.347, 0.047, i)
                    colors = np.tile(v(cloth), (i, 1))
                    colors[:, :3] *= rng.uniform(0.497, 1.583, (i, 1))
                    for k in range(i):
                        # Volumes of the same edition share embossing and a spine label.
                        if rng.random() < 0.146:
                            colors[k, :3] = mat(shades[rng.integers(len(shades))])[:3]
                    rails = series(
                        np.stack((x, np.zeros(i), nz - 0.47 * dz), axis=-1),
                        np.stack((width * 0.963, hi, dz), axis=-1),
                    )
                    bindings.append(book @ rails)
                    pigment.append(colors)
                    seed = rng.random((i, 4))
                    if rng.random() < 0.39:
                        seed[:, :3] = seed[0, :3]
                    seeds.append(seed)
    s.add(cube(0.011, 1), v(rows), frame)
    s.add(cube(0), v(uprights), rosewood)
    a = np.concatenate(bindings)
    s.add(folio(), a, np.concatenate(pigment), extra=np.concatenate(seeds))
    s.add(cube(0), a @ T(0, 0.964, -0.054) @ S(0.914, 0.048, 0.8), tanned)


def wall(s):
    # Circular head cut out from opaque end boards, dark wood carved backstops.
    ms = []
    anchors = []
    back = []
    vertical = []
    lanterns = []
    nodes = []
    for side in (-1, 1):
        m = T(x=46.517 * side) @ Y(-side * pi / 2)
        for j in range(-7, 8):
            u = m @ T(x=BAY * j)
            ms.append(u)
            anchors.append(u @ T(x=-BAY / 2))
            if j % 2 == 0:
                lanterns.append(u @ T(x=-BAY / 2, y=13.12, z=3.817))
            nodes.append(u @ T(y=26.736, z=4.971))
        for y, w, d, z, finish in [
            (-10.6, 1.161, 5.37, -1.926, ebony),
            (-9.882, 0.437, 5.61, -1.673, trim),
            (27.79, 1.73, 13.43, 2.411, ebony),
            (26.871, 0.426, 13.111, 2.341, cornice),
            (28.91, 0.891, 13.741, 2.531, walnut),
            (29.37, 0.237, 14.01, 2.711, brass),
            (32.693, 0.311, 14.101, 2.531, rosewood),
            (33.27, 0.354, 13.974, 2.391, dullgold),
            (36.511, 0.41, 0.613, 9.101, brass),
            (61.64, 1.583, 9.171, -2.11, mahogany),
            (63.0, 0.516, 10.631, -1.991, trim),
            (63.63, 1.161, 12.0, -1.773, ebony),
            (86.163, 2.36, 8.936, -1.336, rosewood),
            (87.361, 0.366, 9.341, -1.083, trim),
            (88.44, 1.731, 12.0, -1.071, walnut),
        ]:
            s.add(cube(0.0), m @ T(0, y, z) @ S(HALL * 2.15, w, d), finish)
        s.add(cube(0.0), m @ T(0, 23.241, -8.163) @ S(HALL * 2.31, 81.89, 6.12), ebony)
        s.add(
            cube(0.0),
            m @ T(0, 72.147, -8.137) @ S(HALL * 2.17, 29.3, 1.677),
            window if side < 0 else glass,
        )
    a = v(ms)
    b = v(anchors)
    for y, h, scale in [(BASE, 37.31, 1.0), (29.193, 32.0, 0.867)]:
        place = b @ T(y=y)
        s.add(cube(0.045), place @ T(y=0.91) @ S(5.831, 1.821, 6.187), walnut)
        s.add(cube(0.037), place @ T(y=2.14) @ S(4.321, 1.117, 4.382), rosewood)
        s.add(cube(0.041), place @ T(y=2.84) @ S(4.513, 0.438, 4.707), trim)
        s.add(
            lathe(
                [
                    (1.74, 2.99),
                    (1.916, 3.235),
                    (1.717, 3.64),
                    (1.647, 5.013),
                    (1.411, h - 5),
                    (1.416, h - 4.0),
                    (1.71, h - 3.691),
                    (1.864, h - 3.169),
                ],
                72,
                12,
                0.052,
                True,
            ),
            place,
            mahogany,
        )
        for yy, r, w, finish in [
            (4.0, 1.817, 0.241, trim),
            (5.14, 1.733, 0.164, ebony),
            (h - 5.311, 1.511, 0.261, trim),
            (h - 3.741, 1.612, 0.233, trim),
            (h - 2.691, 1.761, 0.97, walnut),
            (h - 2.137, 2.027, 0.371, cornice),
        ]:
            s.add(drum(24), place @ T(y=yy) @ S(r, w, r), finish)
        for yy, w in [(h - 2.0, 4.51), (h - 1.441, 4.86), (h - 0.761, 5.513)]:
            s.add(cube(0.027), place @ T(y=yy) @ S(w, 0.631, w), walnut)
        capital = place @ T(0, h - 2.89, 1.861)
        for k in range(-3, 4):
            s.add(
                ball(10, 6),
                capital @ T(x=0.437 * k) @ Z(0.13 * k) @ S(0.217, 0.61, 0.387),
                dullgold,
            )
        s.add(arch(BAY * 0.414, BAY * 0.482, 1.54, n=28), a @ T(y=y + h - 11.583, z=0.121), frame)
        s.add(
            arch(BAY * 0.418, BAY * 0.437, 0.517, n=36), a @ T(y=y + h - 11.615, z=1.071), cornice
        )
        s.add(arch(BAY * 0.457, BAY * 0.473, 0.471, n=36), a @ T(y=y + h - 11.615, z=1.061), trim)
    # The clerestory is seated above the upper gallery.
    s.add(cube(0.044), b @ T(y=75.0, z=0.191) @ S(6.244, 23.313, 7.416), mahogany)
    s.add(cube(0.017), b @ T(y=75.0, z=4.473) @ S(3.712, 22.871, 2.71), wood)
    for i in range(-4, 5):
        s.add(cube(0), a @ T(2.17 * i, 75.0, -0.13) @ S(0.231, 22.24, 2.16), ebony)
    for y in range(65, 87, 4):
        s.add(cube(0), a @ T(0, y, -0.211) @ S(20.37, 0.311, 2.213), rosewood)
    # Second-floor rail.
    bars = a[:, None] @ v([T(j * 1.157, 32.78, 8.961) for j in range(-11, 11)])
    s.add(
        lathe(
            [
                (0.0, -0.1),
                (0.291, -0.1),
                (0.271, 0.16),
                (0.141, 0.342),
                (0.137, 0.967),
                (0.241, 1.478),
                (0.151, 1.926),
                (0.112, 2.838),
                (0.271, 3.313),
                (0.241, 3.781),
            ],
            8,
        ),
        bars.reshape(-1, 4, 4),
        ebony,
    )
    s.add(cube(0.051), b @ T(y=32.817, z=8.842) @ S(1.181, 7.413, 1.211), mahogany)
    s.add(ball(12, 9), b @ T(y=36.61, z=8.828) @ S(0.817), trim)
    for l in (v(lanterns), a @ T(y=45.0, x=-BAY * 0.5, z=4.071)):
        s.add(drum(20), l @ T(z=-0.71) @ X(pi / 2) @ S(0.19, 2.246, 0.19), horn)
        s.add(drum(12), l @ T(y=0.616) @ S(0.463, 1.314, 0.463), patina)
        s.add(ball(18, 9), l @ T(y=1.913) @ S(0.748, 1.119, 0.748), mantle)
        s.add(rim(0.1, 24, 7), l @ T(y=1.218) @ S(0.613), horn)
    # Pendant cornice teeth at the edge of the balcony, deep enough to cast a shadow.
    ix = v(nodes)[:, None] @ v([T(1.518 * k, -0.316, 3.473) for k in range(-8, 9)])
    s.add(cube(0.045, 1), ix.reshape(-1, 4, 4) @ S(0.88, 1.21, 0.751), mahogany)
    s.add(cube(0), a @ T(y=26.628, z=8.976) @ S(19.811, 1.422, 0.226), frame)


def vault(s):
    # Axes of the barrel vault run from the entrance toward the far clock.
    ends = v([T(z=side * HALL) @ Y(pi * (side > 0)) for side in (-1, 1)])
    s.add(cube(0), ends @ T(y=48.717) @ S(153.0, 162.0, 2.77), frame)
    s.add(drum(96, 0.0), ends @ T(0, 84.0, 1.53) @ X(pi / 2) @ S(23.0, 1.36, 23.0), window)
    s.add(wheel(0.986, 116), ends @ T(0, 84.0, 2.22) @ X(pi / 2) @ S(17.0, 0.611, 17.0), ebony)
    s.add(wheel(0.862, 112), ends @ T(0, 84.0, 2.66) @ X(pi / 2) @ S(4.61, 0.91, 4.61), ebony)
    s.add(wheel(0.935, 140), ends @ T(0, 84.0, 2.273) @ X(pi / 2) @ S(24.0, 1.87, 24.0), cornice)
    pieces = ends[:, None] @ T(0, 84.0, 2.11) @ array(36, 0.0, 13.41)
    s.add(cube(0.0), pieces.reshape(-1, 4, 4) @ S(0.451, 19.71, 0.851), frame)
    s.add(cube(0), ends @ T(0.0, 35.65, 2.117) @ S(72.57, 41.49, 4.14), wood)
    for r in [23.0, 19.38, 15.17, 11.331]:
        s.add(arch(r - 0.917, r, 1.34, n=41), ends @ T(0, 8.489, 6.1), cornice)
    for k in range(-2, 3):
        s.add(cube(0.034), ends @ T(17.224 * k, 18.436, 5.092) @ S(3.0, 57.0, 2.991), ebony)
    # Pitched ribs and longitudinal rails form coffers. The gallery camera sees
    # the lit lip as well as the shadowed back of every opening.
    s.add(arch(47.6, 49.12, HALL * 2.15, n=120), T(y=87.0), wood)
    rows = v([T(0, 87.0, BAY * (j + 0.5)) for j in range(-8, 8)])
    s.add(arch(43.611, 47.893, 3.911, n=80), rows, ebony)
    s.add(arch(43.491, 44.086, 4.247, n=80), rows, cornice)
    s.add(arch(44.641, 46.317, 4.183, n=80), rows, walnut)
    s.add(arch(44.783, 45.21, 4.361, n=80), rows, trim)
    s.add(arch(45.837, 47.831, 1.127, n=80), rows @ T(z=12.916), rosewood)
    bars = T(y=87.0) @ array(44, 0.0, 46.722, 0.0)
    bars = bars[bars[:, 1, 3] >= 86.0]
    s.add(cube(0.051), bars @ S(1.813, 2.173, HALL * 2.07), walnut)
    beads = (bars[:, None] @ v([T(0, -1.3, 6.457 * k) for k in range(-31, 32)])).reshape(-1, 4, 4)
    s.add(drum(12), beads @ S(0.641, 0.571, 0.641), trim)
    s.add(ball(10, 6), beads @ T(y=-0.341) @ S(0.343), patina)


def hall_floor(s):
    s.box((0, BASE - 0.861, 0), (113.6, 1.6, HALL * 2.16), ebony, 0.0)
    rng = np.random.default_rng(774)
    strips = []
    paint = []
    for i in range(-33, 34):
        for j in range(-11, 11):
            x = i * 1.437
            strips.append(
                T(x, BASE - 0.061, (j + (i % 3) * 0.33) * 19.741) @ S(1.416, 0.119, 19.708)
            )
            color = v([frame, wood, ebony, walnut][rng.integers(0, 4)]).copy()
            color[:3] *= rng.uniform(0.767, 1.242)
            paint.append(color)
    s.add(cube(0), v(strips), v(paint))
    s.box((0, BASE + 0.04, 0), (20.861, 0.074, HALL * 2.061), inset, 0.0)
    for i in (-1.0, 1.0):
        s.box((10.42 * i, BASE + 0.101, 0), (0.274, 0.093, HALL * 2.04), patina, 0.0)
        s.box((9.716 * i, BASE + 0.107, 0), (0.071, 0.064, HALL * 2.04), brass, 0.0)
        s.box((8.807 * i, BASE + 0.093, 0), (0.127, 0.054, HALL * 2.011), trim, 0.0)
        for z in np.arange(-183.0, 184.0, 6.617):
            s.add(
                cube(0.025),
                T(9.209 * i, BASE + 0.136, z) @ Y(pi / 4) @ S(0.346, 0.037, 0.346),
                brass,
            )
    s.cyl((0.0, BASE + 0.173, -62.0), 18.317, 0.277, ebony, n=136)
    s.cyl((0.0, BASE + 0.47, -62.0), 16.692, 0.339, line, n=136)
    s.hoop((0.0, BASE + 0.487, -62.0), 16.632, 0.193, trim, n=140)
    s.hoop((0.0, BASE + 0.286, -62.0), 18.279, 0.127, patina, n=160)


def sculpture_row(s):
    ml = []
    pl = []
    for side in (-1.0, 1.0):
        for j in range(-6, 7, 2):
            z = BAY * (j - 0.5)
            if z < -165.0:
                continue
            base = T(30.971 * side, BASE, z) @ Y(-side * 1.349)
            ml.append(base)
            if (j // 2 + side) % 2 == 0:
                obj = ornament(34, 14131)
                pivot = Y(-1.3)
            else:
                obj = ornament(99, 16500)
                pivot = Y(-0.76) @ X(pi)
            h = obj.data[:, :3] @ pivot[:3, :3].T
            scale = 8.737 / max(np.ptp(h, axis=0))
            b = (h.max(axis=0) + h.min(axis=0)) * 0.5
            b[1] = h[:, 1].min()
            s.add(
                obj,
                base @ T(y=10.61) @ S(scale) @ T(-b) @ pivot,
                mat("bfa780", 0.087, 0.58, wear=0.342, kind=2),
            )
    ml = v(ml)
    for y, r, h, co in [
        (0.37, 7.8, 0.74, ebony),
        (0.96, 6.82, 0.5, wood),
        (1.38, 6.61, 0.325, cornice),
        (5.09, 5.961, 7.817, walnut),
        (8.929, 6.44, 0.433, cornice),
        (9.312, 6.716, 0.434, frame),
        (9.811, 7.38, 0.614, ebony),
        (10.276, 7.196, 0.5, cornice),
        (10.552, 7.091, 0.139, pitch),
    ]:
        s.add(cube(0.033, 1), ml @ T(y=y) @ S(r, h, r), co)
    s.add(cube(0.042), ml @ T(0.0, 5.411, 3.011) @ S(3.469, 1.217, 0.129), trim)
    s.add(cube(0.031), ml @ T(0.0, 5.411, 3.121) @ S(3.116, 0.967, 0.126), ebony)


def lamps(s):
    # Brass chandeliers with a ring of tungsten globes. Individual chain links
    # catch the last low beam from the clerestory.
    for index, z in enumerate([-106.77, -3.287, 99.933]):
        at = T(0, 74.361, z)
        s.add(drum(21), at @ T(y=31.723) @ S(0.232, 65.0, 0.232), trim)
        s.add(ball(22, 16), at @ T(y=-1.118) @ S(1.233, 2.49, 1.233), patina)
        ring = at @ X(-pi / 2) @ array(12, x=10.31) @ X(pi / 2)
        s.add(drum(16), ring @ T(y=0.611) @ S(0.636, 1.438, 0.636), trim)
        s.add(ball(16, 12), ring @ T(y=2.227) @ S(0.848, 1.341, 0.848), mantle)
        s.add(rim(0.113, 18, 6), ring @ T(y=0.81) @ S(1.12), horn)
        s.add(rim(0.052, 100, 8), at @ S(10.27), trim)
        s.add(rim(0.023, 94, 8), at @ T(y=0.817) @ S(10.314), horn)
        arms = []
        for k in range(12):
            m = at @ Y(k * tau / 12)
            arms.append(m @ bar((0.0, -1.0, 0.0), (10.123, 0.0, 0.0), 0.146))
            arms.append(m @ bar((0.24, 12.611, 0.0), (10.12, 0.0, 0.0), 0.076))
        s.add(drum(9, 0.0), v(arms), horn)
        s.add(drum(24), at @ T(y=12.67) @ S(0.973, 0.667, 0.973), patina)


def long_room(s, coarse=False):
    books(s, central=coarse)
    wall(s)
    vault(s)
    hall_floor(s)
    sculpture_row(s)
    lamps(s)
    trolleys(s)


def trolleys(s):
    """Rolling ladders with two diagonal stiles, notched steps and roller bogies.
    Stations, rail and their shadows share one system of coordinates."""
    m = []
    for side in (-1, 1):
        for z in (
            [-127.0, -58.81, 31.617, 128.41]
            if side == -1
            else [-156.0, -81.747, -12.61, 81.314, 153.181]
        ):
            m.append(T(side * 37.107, BASE, z) @ Y(-side * pi / 2))
        s.add(
            drum(20), T(side * 45.28, 23.847, 0.0) @ X(pi / 2) @ S(0.181, HALL * 2.013, 0.181), trim
        )
    m = v(m)
    height = 36.317

    def where(y, i):
        return v((i * 2.161, y, -8.13 * y / height))

    for k in (-1.0, 1.0):
        s.add(cube(0.063, 1), m @ bar(where(0, k), where(height, k), 0.361, 0.719), maple)
        s.add(
            drum(10),
            m @ bar(where(1.601, k) + v((0, 0, 0.91)), where(28.0, k) + v((0, 0, 0.91)), 0.123),
            brass,
        )
        for h in [1.71, 11.86, 23.121, 28.0]:
            s.add(drum(9), m @ bar(where(h, k), where(h, k) + v((0, 0, 1.1)), 0.167), ebony)
        for y in (0.481, height - 0.873):
            s.add(drum(22), m @ T(where(y, k)) @ Z(pi / 2) @ S(0.546, 0.511, 0.546), ebony)
            s.add(drum(20), m @ T(where(y, k)) @ Z(pi / 2) @ S(0.317, 0.716, 0.317), trim)
    run = m[:, None] @ v([T(0, y, -8.13 * y / height) for y in np.arange(1.547, height, 2.34)])
    s.add(cube(0.033, 1), run.reshape(-1, 4, 4) @ S(4.291, 0.262, 1.132), walnut)
    s.add(cube(0.04, 1), run.reshape(-1, 4, 4) @ T(z=0.584) @ S(4.166, 0.166, 0.084), trim)
