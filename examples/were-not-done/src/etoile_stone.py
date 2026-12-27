"""Lutetian limestone, section mouldings, the four piers and their plinths.
Coordinates are local metres. The positive z façade faces the Champs-Élysées.
"""

from form import *
from abbey_detail import place, around, radial, dress, disc, bezel, roll, beads, rods, florette
from etoile_procession import procession

X_EDGE = 22.41
Z_EDGE = 11.105
MAIN_R = 7.31
MAIN_Y = 21.88
SIDE_R = 4.22
SIDE_Y = 14.46
PIER_W = X_EDGE - MAIN_R
PIER_D = Z_EDGE - SIDE_R
PIER_X = (X_EDGE + MAIN_R) * 0.5
PIER_Z = (Z_EDGE + SIDE_R) * 0.5
PYLONS = v([T(a * PIER_X, 0.0, b * PIER_Z) for a in (-1, 1) for b in (-1, 1)])
FRONTS = v([I, Y(pi)])
SIDES = v([Y(pi / 2), Y(-pi / 2)])
FACES = v([T(z=Z_EDGE), Y(pi) @ T(z=Z_EDGE)])
FLANKS = v([q @ T(z=X_EDGE) for q in SIDES])
CORNERS = place(FACES, [T(x=-PIER_X), T(x=PIER_X)])
INSIDE = v([T(-j * MAIN_R, 0.0, s * PIER_Z) @ Y(j * pi / 2.0) for s in (1, -1) for j in (1, -1)])

BEDS = mat("ddbfa4", 0.041, 0.707, 0.0, 0.079, 270, 1.0, 1.0)
LIME = mat("ecd6b6", 0.041, 0.73, 0.0, 0.083, 270, 0.97, 0.94)
SHELL = mat("dfc9aa", 0.047, 0.704, 0.0, 0.086, 271)
LIGHT = mat("f4dfbf", 0.044, 0.677, 0.0, 0.077, 271)
RECESS = mat("ae997f", 0.046, 0.766, 0.0, 0.074, 271)
UMBER = mat("806e54", 0.048, 0.749, 0.0, 0.071, 271)
IVORY = mat("f5e1c4", 0.053, 0.661, 0.0, 0.081, 272)
TILE = mat("b1a28e", 0.047, 0.716, 0.0, 0.091, 270, 0.51, 0.73)
SILHOUETTE = mat("504336", 0.087, 0.713, 0.0, 0.076, 271)
LEAF = mat("ce9652", 0.733, 0.394, 0.0, 0.097, 273)
PEWTER = mat("343740", 0.571, 0.446, 0.0, 0.096, 273)
RIVET = mat("9b856d", 0.571, 0.381, 0.0, 0.112, 273)
HOT = mat("ffce70", 0.243, 0.341, 4.7, 0.044)


def rectband(s, m, w, d, path, paint):
    """Mitred return around all four corners, with actual facets in section."""
    h, o = v(path).T
    signs = v([[-1.0, 1.0], [1.0, 1.0], [1.0, -1.0], [-1.0, -1.0], [-1.0, 1.0]])
    points = v(
        [(sx * (w * 0.5 + q), y, sz * (d * 0.5 + q)) for y, q in zip(h, o) for sx, sz in signs]
    ).reshape(-1, 5, 3)
    # Independent normals preserve hard arrises and fillets.
    p = v(
        [
            points[[i, i, i + 1, i + 1], [j, j + 1, j + 1, j]]
            for i in range(len(h) - 1)
            for j in range(4)
        ]
    )
    f = np.arange(0, len(p) * 4, 4)[:, None] + np.array([0, 1, 2, 0, 2, 3])
    s.add(Shape(p, f), m, paint)


def panel(s, m, w, h, band, depth, paint, back=None):
    """Raised rail around a sunken panel, measured on its outside arrises."""
    if back is not None:
        dress(s, m, (0.0, 0.0, -0.013), (w, h, 0.033), back)
    long = place(m, [T(y=k * (h - band) * 0.5) for k in (-1, 1)])
    short = place(m, [T(x=k * (w - band) * 0.5) for k in (-1, 1)])
    dress(s, long, (0.0, 0.0, 0.5 * depth), (w, band, depth), paint)
    dress(s, short, (0.0, 0.0, 0.5 * depth), (band, h - 2.0 * band, depth), paint)


@lru_cache(None)
def key_tile():
    # An interlocking fret cut into the horizontal band below the arch.
    path = v(
        [
            [-0.57, 0.412],
            [0.43, 0.412],
            [0.43, -0.231],
            [-0.186, -0.231],
            [-0.186, 0.071],
            [0.163, 0.071],
            [0.163, 0.157],
            [-0.311, 0.157],
            [-0.311, -0.367],
            [0.571, -0.367],
        ]
    )
    pieces = []
    for a, b in zip(path[:-1], path[1:]):
        p = (a + b) * 0.5
        w, h = abs(a - b)
        pieces.append(cube(0.0).place(T(p[0], p[1], 0.0) @ S(w + 0.089, h + 0.089, 0.073)))
    pieces.append(cube(0.0).place(T(-0.521, 0.021, 0.0) @ S(0.097, 0.859, 0.067)))
    return join(*pieces)


def fret(s, m, w, step=1.051):
    count = round(w / step)
    sw = w / count
    xs = sw * (np.arange(count) - (count - 1) * 0.5)
    plaques = series(np.stack((xs, xs * 0, xs * 0), axis=-1))
    s.add(key_tile(), place(m, plaques) @ S(sw / 1.141, 0.879, 1.0), IVORY)


def ledges(s, level):
    # The impost spans both verticals on each side as it also supports the
    # uninterrupted stone bed above the secondary vault.
    both = v([T(x=k * PIER_X) for k in (-1, 1)])
    rectband(
        s,
        both,
        PIER_W,
        2 * Z_EDGE,
        [
            (19.997, -0.013),
            (20.0, 0.03),
            (20.057, 0.09),
            (20.132, 0.09),
            (20.147, 0.071),
            (20.177, 0.07),
            (20.196, 0.111),
            (20.243, 0.114),
        ],
        LIGHT,
    )
    rectband(s, both, PIER_W, 2 * Z_EDGE, [(20.22, 0.013), (21.201, 0.013)], RECESS)
    rectband(
        s,
        both,
        PIER_W,
        2 * Z_EDGE,
        [
            (21.091, 0.033),
            (21.092, 0.157),
            (21.149, 0.158),
            (21.19, 0.203),
            (21.28, 0.232),
            (21.31, 0.193),
            (21.359, 0.193),
            (21.41, 0.331),
            (21.47, 0.343),
            (21.493, 0.411),
            (21.581, 0.428),
            (21.62, 0.497),
            (21.647, 0.617),
            (21.746, 0.617),
            (21.783, 0.674),
            (21.843, 0.674),
            (21.878, 0.729),
            (21.941, 0.729),
            (21.983, 0.457),
            (21.991, -0.031),
        ],
        SHELL,
    )
    rectband(
        s,
        both,
        PIER_W,
        2 * Z_EDGE,
        [(21.291, 0.221), (21.317, 0.263), (21.396, 0.263), (21.427, 0.197)],
        LIGHT,
    )
    if level < 2:
        fret(s, CORNERS @ T(0.0, 20.68, 0.041), PIER_W)
        inside = v([T(-j * MAIN_R, 20.68, 0.0) @ Y(j * pi / 2) for j in (-1, 1)])
        fret(s, inside @ T(z=0.049), Z_EDGE * 2)
        fret(s, FLANKS @ T(0.0, 20.68, 0.046), Z_EDGE * 2)
        # Repeated cyma dentils extend around the corners.
        for arr, w in [(CORNERS, PIER_W), (FLANKS, Z_EDGE * 2), (inside @ T(y=-20.68), 2 * Z_EDGE)]:
            x = np.arange(-w * 0.5 + 0.121, w * 0.5, 0.249)
            dentils = series(np.c_[x, x * 0 + 21.384, x * 0 + 0.328])
            dress(s, place(arr, dentils), (0.0, 0.0, 0.0), (0.143, 0.133, 0.071), LIGHT)


def pedestal(s, level):
    # The plinth below each cast runs well beyond the face of the pier.
    dress(s, PYLONS, (0.0, MAIN_Y * 0.5, 0.0), (PIER_W, MAIN_Y, PIER_D), LIME)
    rectband(
        s,
        PYLONS,
        PIER_W,
        PIER_D,
        [
            (0.0, 0.843),
            (0.153, 0.843),
            (0.177, 0.741),
            (0.216, 0.741),
            (0.223, 0.573),
            (0.627, 0.573),
            (0.631, 0.487),
            (0.683, 0.487),
            (0.831, 0.286),
            (0.883, 0.242),
            (0.917, 0.258),
            (0.963, 0.258),
            (1.021, 0.151),
            (1.074, 0.133),
            (1.243, 0.109),
            (1.259, 0.091),
            (1.281, -0.017),
        ],
        SHELL,
    )
    rectband(s, PYLONS, PIER_W, PIER_D, [(1.244, 0.031), (5.539, 0.031)], BEDS)
    rectband(
        s,
        PYLONS,
        PIER_W,
        PIER_D,
        [
            (5.511, 0.0),
            (5.617, 0.071),
            (5.657, 0.137),
            (5.701, 0.137),
            (5.733, 0.179),
            (5.88, 0.179),
            (5.951, 0.263),
            (6.033, 0.263),
            (6.067, 0.191),
            (6.079, 0.023),
        ],
        SHELL,
    )
    # A row of block keys beneath a second projecting course.
    for arr, w in [(CORNERS, PIER_W), (INSIDE, PIER_D)]:
        x = np.arange(-w * 0.5 + 0.106, w * 0.5, 0.214 if level == 0 else 0.284)
        p = series(np.c_[x, x * 0.0 + 5.774, x * 0.0 + 0.196])
        dress(s, place(arr, p), (0.0, 0.0, 0.0), (0.14, 0.128, 0.081), LIGHT)
    dress(s, CORNERS, (0.0, 3.396, 0.893), (5.797, 4.981, 1.841), BEDS)
    plinth = CORNERS @ T(z=0.907)
    rectband(
        s,
        plinth,
        5.797,
        1.818,
        [
            (0.0, 0.704),
            (0.341, 0.704),
            (0.384, 0.613),
            (0.677, 0.613),
            (0.697, 0.497),
            (0.851, 0.269),
            (0.916, 0.196),
            (0.98, 0.196),
            (1.073, 0.143),
            (1.226, 0.074),
            (1.283, -0.044),
        ],
        SHELL,
    )
    rectband(
        s,
        plinth,
        5.797,
        1.818,
        [
            (5.461, -0.017),
            (5.512, 0.121),
            (5.576, 0.121),
            (5.594, 0.181),
            (5.711, 0.217),
            (5.771, 0.324),
            (5.913, 0.331),
            (5.937, 0.397),
            (6.033, 0.397),
            (6.081, 0.341),
            (6.163, 0.277),
            (6.211, 0.218),
            (6.323, 0.211),
            (6.351, 0.296),
            (6.463, 0.431),
            (6.477, 0.583),
            (6.614, 0.594),
            (6.661, 0.693),
            (6.751, 0.693),
            (6.768, -0.881),
        ],
        SHELL,
    )
    pediments = CORNERS @ T(0.0, 6.773, 1.221)
    dress(s, pediments, (0.0, 0.0, 0.0), (7.16, 0.19, 2.733), LIGHT, 0.013)
    # High relief on the Champs side. Behind the monument, secondary
    # variants of the two draped compositions sit in deeper shadow.
    for i, mirror in enumerate((-1, 1)):
        lead = T(mirror * PIER_X, 6.809, Z_EDGE + 0.049) @ S(0.989, 0.969, 0.716)
        s.add(procession(i, level), lead, IVORY)
        other = Y(pi) @ T(mirror * PIER_X, 6.817, Z_EDGE + 0.113) @ S(-0.933, 0.948, 0.686)
        s.add(procession(1 - i, max(1, level)), other, SHELL)
    ledges(s, level)


def inscription(s, level):
    """Representative lapidary text and dividers carved into the jambs."""
    if level > 0:
        return
    from typefoundry import legend

    # Three distinct campaigns under each arcade. Letter height remains
    # constant across short and long inscriptions, as on the stone.
    columns = (
        (
            "LOANO",
            "MILLESIMO",
            "DEGO",
            "MONDOVI",
            "ROVEREDO",
            "BASSANO",
            "MANTOUE",
            "SEDIMAN",
            "MONT THABOR",
            "SAN GIULIANO",
            "DIETIKON",
            "GÊNES",
            "MONTEBELLO",
            "RAGUSE",
            "GAËTE",
        ),
        (
            "WERTINGEN",
            "GUNTZBOURG",
            "ELCHINGEN",
            "DIERNSTEIN",
            "HOLLABRUNN",
            "SAALFELD",
            "HALLE",
            "LUBECK",
            "PULTUSK",
            "EYLAU",
            "DANTZIG",
            "LANDSHUT",
            "RAAB",
            "POLOTZK",
            "WURSCHEN",
        ),
        (
            "LE BASTAN",
            "BURGOS",
            "ESPINOSA",
            "TUDELA",
            "UCLEZ",
            "VALLS",
            "MEDELLIN",
            "OCANA",
            "VIQUE",
            "LERIDA",
            "ALMEIDA",
            "TORTOSE",
            "BADAJOZ",
            "SAGONTE",
            "VALENCE",
        ),
        (
            "LILLE",
            "HONDSCHOOTTE",
            "WATTIGNIES",
            "ARLON",
            "COURTRAI",
            "TOURCOING",
            "WEISSEMBOURG",
            "LANDAU",
            "NEUWIED",
            "RASTADT",
            "ETLINGEN",
            "NERESHEIM",
            "BAMBERG",
            "BIBERACH",
            "KEHL",
        ),
    )
    for m, lines in zip(INSIDE, columns):
        for j, text in enumerate(lines):
            symbol, w = legend(text, 0.123, 620)
            a = min(0.499, 5.134 / w)
            y = 18.713 - 0.717 * j - 0.511 * (j // 5)
            s.add(symbol, m @ T(0.0, y, 0.0037) @ S(a, 0.493, 0.019), SILHOUETTE)
    for y in (19.361, 15.371, 11.291, 7.193):
        disc(s, INSIDE @ T(0.0, y, 0.001), 0.097, 0.043, UMBER, 14)
        roll(s, INSIDE @ T(0.0, y, 0.021), 0.145, 0.017, RECESS, 17, 5)
    for side in (-1, 1):
        dress(s, INSIDE, (side * 2.761, 12.681, 0.019), (0.09, 13.119, 0.043), SHELL)
        dress(s, INSIDE, (side * 2.899, 12.681, 0.037), (0.113, 13.119, 0.097), RECESS)
