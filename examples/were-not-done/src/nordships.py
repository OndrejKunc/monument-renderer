"""Clinker hull, standing and running rigging, figures and square sail.
Axes are metres, starboard X, the stem in +Z. One set of lofts is shared by
all ships of a given viewing distance. The model is a dramatic interpretation
of the Scandinavian longship, not a reconstruction of any single find.
"""

from form import *

TAR = mat("1f1916", 0.087, 0.519, 0.0, 0.317, 21)
OAK = mat("815330", 0.046, 0.586, 0.0, 0.364, 21)
PINE = mat("ac7443", 0.047, 0.611, 0.0, 0.317, 21)
IRON = mat("3c3a36", 0.79, 0.511, 0.0, 0.416)
TIN = mat("77746c", 0.821, 0.377, 0.0, 0.385)
COPPER = mat("af7838", 0.736, 0.462, 0.0, 0.37)
INLAY = mat("c68a3c", 0.687, 0.397, 0.0, 0.447)
CORD = mat("39281b", 0.0, 0.721, 0.0, 0.271)
HEMP = mat("956b42", 0.0, 0.764, 0.0, 0.316)
BOUND = mat("593726", 0.06, 0.759, 0.0, 0.291)
DECK = mat("4a3223", 0.019, 0.763, 0.0, 0.411, 21)
THWART = mat("69462e", 0.0, 0.823, 0.0, 0.258, 110)
BOARDS = 15
SAIL_TOP = 12.964
SAIL_SPAN = 13.07
SAIL_DROP = 9.79
YARD_Z = 0.28


def plank(side, t, u, rim=0.0):
    """Waterlines narrow at the clinker keel and lengthen at each riser."""
    x = (
        0.033
        + 2.274
        * np.maximum(0.0, 1.0 - t * t) ** 0.818
        * np.sin(np.maximum(0.0, u) * 1.473) ** 0.738
    )
    y = (
        -1.173
        + 2.651 * u
        + np.abs(t) ** 3.7 * (1.042 + 0.394 * u)
        + np.abs(t) ** 9 * (0.236 + 1.273 * u)
    )
    z = t * (12.42 + u * 1.738)
    return np.stack(np.broadcast_arrays(side * (x + rim), y, z), axis=-1)


def inside(z, depth):
    """Width of the hull at a *fixed* station, below the curved rail.

    The strakes lengthen toward the top. Using the top width for a thwart
    makes its ends poke through the thinner, lower boards near the stems.
    """
    top = plank(1, z / 14.158, 1.0)
    level = top[..., 1] - depth
    lo = np.maximum(0.0, (np.abs(z) - 12.42) / 1.738)
    hi = np.ones_like(z)
    for _ in range(19):
        u = (lo + hi) * 0.5
        p = plank(1, z / (12.42 + 1.738 * u), u)
        small = p[..., 1] < level
        lo = np.where(small, u, lo)
        hi = np.where(small, hi, u)
    return np.maximum(0.019, p[..., 0] - 0.086), level


def shell(s, detail):
    # Small changes of slope at each land create real overlaps, shadowing
    # and lines of iron clench nails. Stations cluster toward both stems.
    n = (47, 85, 158)[detail]
    t = np.sin(np.linspace(-1.38, 1.38, n)) / sin(1.38)
    tape = v([-0.028, -0.004, 0.072, 0.69, 0.982, 1.037] if detail != 0 else [0.0, 1.0])
    radius = v([-0.011, 0.038, 0.037, 0.021, 0.009, -0.007] if detail != 0 else [0.028, 0.01])
    for side in (-1, 1):
        for j in range(BOARDS):
            u = (j + tape[:, None]) / BOARDS
            board = plank(side, t[None, :], u, radius[:, None])
            uv = board[:, :, [2, 1]].copy()
            uv[:, :, 1] = tape[:, None]
            skin = surface(*np.moveaxis(board, -1, 0), uv=uv, flip=side == 1)
            s.add(skin, I, mat("69462d", 0.026, 0.568, 0.0, 0.042, 103, j, detail))
            if j in (9, 12, 14):
                r = 0.076 if j == 14 else 0.027
                edge = plank(side, t, (j + 1) / BOARDS, 0.028)
                s.pipe(edge, r, TAR if j != 12 else PINE, 7 if detail else 4)
                if detail:
                    s.pipe(
                        edge + v([side * r * 0.721, -r * 0.63, 0.0]),
                        0.012,
                        INLAY if j == 14 else OAK,
                        6,
                    )
            if detail == 2 and j >= 3:
                # The roves lie under the edge of the next plank.
                z = np.arange(-13.27 + (j % 3) * 0.033, 13.28, 0.271)
                u = (j + 0.178) / BOARDS
                tt = z / (12.42 + u * 1.738)
                tt = tt[abs(tt) < 0.991]
                points = plank(side, tt, u, 0.041)
                slope = (plank(1, tt + 0.001, u) - plank(1, tt - 0.001, u))[:, 0] * 0.5e3 / 14.0
                m = series(points, 1.0, side * np.arctan(-slope))
                s.add(ball(6, 4), m @ S(0.012, 0.017, 0.017), IRON if j < 12 else COPPER)
        # Through frames, deck, thwarts, gunwale and internal longitudinal.
        ts = np.linspace(-0.861, 0.861, 29 if detail else 12)
        top = plank(side, ts, 1.0)
        z0 = top[:, 2]
        xOuter, yOuter = inside(z0, 0.061)
        xInner, yInner = inside(z0, 0.828)
        s.link(np.c_[side * xOuter, yOuter, z0], np.c_[side * xInner, yInner, z0], 0.042, OAK, 7)
        x, y = inside(z0, 0.329)
        s.link(np.c_[side * x, y, z0], np.c_[0.0 * x, yInner, z0], 0.038, DECK, 6)
        inner = plank(side, t, 0.843)
        inner[:, 0] -= 0.077 * side
        s.pipe(inner, 0.049, OAK, 6)
    if detail:
        z = np.linspace(-11.63, 11.63, 32)
        beam, y = inside(z, 0.747)
        m = series(np.c_[z * 0.0, y + 0.071, z])
        m[:, 0, 0] = beam * 1.923
        s.add(cube(0.013, 1), m @ S(1.0, 0.086, 0.164), THWART)
    deckz = np.linspace(-12.72, 12.72, 81 if detail else 27)[:, None]
    deckx = np.linspace(-1.0, 1.0, 11)[None, :]
    beam, y = inside(deckz, 0.871)
    s.add(surface(deckx * beam, y + 0.058 - 0.041 * deckx**2, deckz, flip=True), I, THWART)
    if detail == 2:
        # Belaying pins and coils heaped inboard below the working sheets.
        for side in (-1, 1):
            for z0 in (-5.53, -2.03, 1.67, 4.62, 7.44):
                width, base = inside(z0, 0.62)
                p = (side * (width - 0.416), base, z0)
                s.cyl(p, 0.082, 0.448, TAR, n=9)
                for j in range(4):
                    m = (
                        T(p)
                        @ T(0.017 * sin(j), j * 0.033, 0.013 * cos(j))
                        @ X(0.061 * sin(z0 + j))
                        @ S(0.181, 0.183, 0.291)
                    )
                    s.add(rim(0.113, 26, 6), m, HEMP)
        for loc in ((0.7, 0.816, -3.6), (-0.49, 0.819, -6.8), (0.023, 0.92, 6.17)):
            s.add(cube(0.041, 2), T(loc) @ Y(0.016) @ S(0.61, 0.396, 1.17), TAR)
            for e in (-0.46, 0.46):
                s.add(cube(0.021, 1), T(loc) @ T(z=e) @ S(0.627, 0.408, 0.051), IRON)


def stem(s, detail):
    for sign in (-1, 1):
        # The carved knee is scarfed into the ends of the strakes.
        u = np.linspace(0.0, 1.0, 41 if detail else 13)
        p = plank(1, sign, u)
        p[:, 0] = 0.0
        top = p[-1]
        height = 1.039 if sign > 0 else 0.522
        tip = top + v([0.0, height, 0.18 * sign])
        path = np.r_[p, [top + v([0.0, height * 0.4, 0.116 * sign]), tip]]
        rad0 = np.r_[0.118 + 0.066 * np.sin(pi * u * 0.786), 0.137, 0.124]
        s.pipe(path, rad0, TAR, 12 if detail else 7)
        if detail:
            for side in (-1.0, 1.0):
                s.pipe(
                    path + np.stack([side * rad0 * 0.91, rad0 * 0.0, sign * rad0 * 0.433], axis=1),
                    rad0 * 0.158,
                    OAK,
                    8,
                )
                s.pipe(
                    path + np.stack([side * rad0 * 0.593, rad0 * 0.0, sign * rad0 * 0.78], axis=1),
                    rad0 * 0.093,
                    INLAY,
                    7,
                )
            for u0 in (0.74, 0.82, 0.952):
                k = round(u0 * (len(p) - 1))
                s.link(p[k], p[k + 1], rad0[k] * 1.08, COPPER, 14)
        # Plain narrow stem caps on the escorts and stern.
        if detail < 2 or sign < 0:
            s.add(ball(9, 4), T(tip) @ S(0.127, 0.1, 0.132), COPPER if detail else OAK)
            continue
        carve(s, tip)


def carve(s, tip):
    """Layered stem carving, forked throat, inset eye and a narrow gilt edge."""
    # The drawing plane runs in the direction of travel.
    C = T(tip) @ Y(-pi / 2.0) @ S(0.919)
    outline = v(
        [
            (-0.127, -0.51),
            (-0.172, -0.152),
            (-0.246, 0.039),
            (-0.374, 0.199),
            (-0.5, 0.273),
            (-0.417, 0.297),
            (-0.311, 0.312),
            (-0.513, 0.487),
            (-0.397, 0.464),
            (-0.212, 0.412),
            (-0.287, 0.531),
            (-0.312, 0.709),
            (-0.261, 0.676),
            (-0.15, 0.539),
            (-0.077, 0.527),
            (0.042, 0.574),
            (0.109, 0.568),
            (0.19, 0.523),
            (0.218, 0.476),
            (0.407, 0.404),
            (0.533, 0.463),
            (0.644, 0.424),
            (0.641, 0.331),
            (0.588, 0.246),
            (0.523, 0.215),
            (0.476, 0.271),
            (0.284, 0.266),
            (0.226, 0.217),
            (0.281, 0.179),
            (0.572, 0.141),
            (0.603, 0.168),
            (0.636, 0.158),
            (0.594, 0.082),
            (0.472, 0.039),
            (0.254, 0.048),
            (0.171, -0.061),
            (0.114, -0.303),
            (0.121, -0.51),
        ]
    )
    s.add(solid(outline, 0.227), C, TAR)
    for side in (-1, 1):
        m = C @ T(z=0.1135 * side)
        s.add(ribbon(np.c_[outline, np.zeros(len(outline))], 0.027, 7), m, OAK)
        # Negative space in the knot is left in the oak, including the hock.
        crest = np.array(
            [
                (-0.056, -0.46),
                (-0.019, -0.139),
                (0.109, 0.092),
                (0.146, 0.239),
                (0.31, 0.324),
                (0.491, 0.321),
                (0.614, 0.38),
                (0.511, 0.402),
                (0.298, 0.352),
                (0.133, 0.482),
                (-0.011, 0.471),
                (-0.206, 0.318),
                (-0.07, 0.241),
                (-0.013, 0.152),
                (0.027, 0.027),
                (-0.047, -0.098),
            ]
        )
        s.add(ribbon(np.c_[crest, np.zeros(len(crest))], 0.019, 7), m, INLAY)
        m1 = m @ T(0.066, 0.36, 0.011 * side)
        s.add(rim(0.151, 29, 6), m1 @ X(pi / 2.0) @ S(0.088), COPPER)
        s.add(ball(12, 6), m1 @ S(0.067, 0.063, 0.029), IRON)
        s.add(ball(9, 6), m @ T(0.571, 0.374, 0.013 * side) @ S(0.031, 0.024, 0.016), TAR)
        for k in range(3):
            s.add(ball(8, 5), m @ T(0.004, 0.012 - 0.154 * k, 0.011 * side) @ S(0.018), COPPER)
    s.add(drum(21), T(tip) @ T(y=-0.283) @ S(0.192, 0.091, 0.192), INLAY)


@lru_cache(None)
def boss(detail):
    profile = (
        [
            (0.0, 0.0),
            (0.173, 0.0),
            (0.174, 0.011),
            (0.146, 0.021),
            (0.131, 0.045),
            (0.116, 0.083),
            (0.091, 0.116),
            (0.052, 0.136),
            (0.0, 0.142),
        ]
        if detail == 2
        else [(0.0, 0.0), (0.154, 0.0), (0.137, 0.028), (0.092, 0.112), (0.0, 0.14)]
    )
    return lathe(profile, (9, 15, 28)[detail], smoothness=True)


def shields(s, detail):
    # The disks rest against the rails. Five smaller diagonal dark straps
    # crossing the sheer are visible through the gaps between them.
    n = (11, 17, 32)[detail]
    for side in (-1, 1):
        rg = np.random.default_rng(side + 17)
        z = np.arange(-10, 11) * 0.893
        tt = z / 14.158
        top = plank(side, tt, 1.0)
        w = (plank(1, tt + 0.001, 1.0) - plank(1, tt - 0.001, 1.0))[:, 0] * 0.5e3 / 14.158
        yaw = side * (pi * 0.5 + np.arctan(w))
        hang = rg.uniform(0.132, 0.223, len(z))
        roots = series(top - np.column_stack([z * 0.0, hang, z * 0.0]), 1.0, yaw)
        mounts = roots @ T(z=0.133) @ X(pi / 2.0)
        if detail:
            s.add(drum(n, 0.017), mounts @ T(y=-0.027) @ S(0.431, 0.061, 0.431), BOUND)
        for j, tint in enumerate(("662723", "b99558", "222f39", "8a311d", "263b43")):
            discs = mounts[j::5]
            m = mat(tint, 0.061, 0.641, 0.0, 0.109, 104, j, detail)
            s.add(drum(n, 0), discs @ S(0.409, 0.019, 0.409), m)
        if detail:
            s.add(rim(0.039, n, 5), mounts @ T(y=0.002) @ S(0.413), BOUND)
            ties = series(top + v([side * 0.036, 0.018, 0.091])) @ Y(side * pi / 2.0)
            s.add(cube(0), ties @ X(-0.56) @ S(0.077, 0.141, 0.217), BOUND)
        s.add(boss(detail), mounts @ T(y=0.011), IRON if detail == 0 else TIN)
        if detail == 2:
            for i in range(7):
                m = mounts @ Y(tau * i / 7) @ T(0.156, 0.032, 0.0)
                s.add(ball(6, 4), m @ S(0.013, 0.009, 0.013), COPPER)
            for i in range(24):
                m = mounts @ Y(tau * i / 24) @ T(0.412, 0.017, 0.0)
                s.add(ball(5, 3), m @ S(0.017, 0.006, 0.005), CORD)


def sailors(s, detail):
    """A steering watch, lookout and crews sheltered behind the gunwale."""
    n = (6, 9, 13)[detail]
    linen = [
        mat(t, 0.015, 0.871, 0.0, 0.371) for t in ("4c3730", "6b2b1d", "33433b", "5b4638", "322a27")
    ]
    rg = np.random.default_rng(98)
    bronze = mat("8d632f", 0.548, 0.448, 0.0, 0.371)
    hair = [mat(t, 0.0, 0.781, 0.0, 0.261) for t in ("6c4a31", "3d281c", "92673c")]
    skin = mat("a37251", 0.014, 0.747, 0.0, 0.251)
    rest = []
    stand = []
    look = []
    head = []
    for side in (-1, 1):
        for j, z in enumerate(np.linspace(-9.78, 9.52, (9, 12, 13)[detail])):
            t = (z + side * 0.18) / 14.158
            sheer = plank(side, t, 1.0)
            upright = j in (0, 3, 7, 10, 12) and (side < 0 or j != 7)
            h = rg.uniform(1.69, 1.886)
            hip = h * 0.458 if upright else rg.uniform(0.331, 0.621)
            pt = sheer + v([-side * rg.uniform(0.592, 0.856), hip - 0.81, 0.0])
            facing = -side * rg.uniform(0.04, 0.764) + (0.69 * side if j % 3 == 0 else 0.0)
            m = T(pt) @ Y(facing) @ Z(rg.uniform(-0.109, 0.112)) @ S(h / 1.803)
            (stand if upright else rest).append(m)
            turn = rg.uniform(-0.613, 0.569)
            look.append(m @ X(0.087))
            head.append(m @ T(0.0, 0.794, 0.046) @ Y(turn) @ X(rg.uniform(-0.166, 0.212)))
    people = v(look)
    hood = v(head)
    tunic = lathe(
        [
            (0.221, -0.08),
            (0.183, 0.19),
            (0.201, 0.39),
            (0.26, 0.538),
            (0.19, 0.603),
            (0.081, 0.661),
        ],
        n,
        smoothness=True,
    )
    for j, coat in enumerate(linen):
        s.add(tunic, people[j :: len(linen)] @ S(1.0, 1.0, 0.693), coat)
    if detail:
        s.add(drum(n, 0), people @ T(y=0.09) @ S(0.214, 0.073, 0.15), BOUND)
        s.add(ball(n, 6), hood @ S(0.102, 0.144, 0.116), skin)
        if detail == 2:
            # Eyes sit under the brow. The rim of the iron nasal helm and a
            # wool coif keep the faces readable mainly in silhouette.
            dark = mat("331f17", 0.0, 0.86, 0.0, 0.27)
            for sign in (-1, 1):
                s.add(
                    ball(8, 4), hood @ T(sign * 0.061, -0.026, 0.072) @ S(0.038, 0.044, 0.036), skin
                )
                s.add(
                    ball(8, 4),
                    hood @ T(sign * 0.043, 0.013, 0.105) @ Z(-sign * 0.09) @ S(0.038, 0.012, 0.014),
                    dark,
                )
                s.add(
                    ball(8, 5), hood @ T(sign * 0.039, 0.034, 0.101) @ S(0.046, 0.018, 0.019), skin
                )
                s.add(
                    ball(8, 4),
                    hood @ T(sign * 0.108, -0.023, -0.003) @ S(0.019, 0.037, 0.023),
                    skin,
                )
                s.add(
                    ball(10, 4),
                    hood @ T(sign * 0.084, -0.057, 0.011) @ S(0.033, 0.092, 0.057),
                    hair[1],
                )
            s.add(
                ball(10, 5), hood @ T(0.0, -0.013, 0.111) @ X(-0.377) @ S(0.019, 0.051, 0.023), skin
            )
            s.add(ball(8, 4), hood @ T(0.0, -0.071, 0.122) @ S(0.037, 0.013, 0.014), dark)
            for sign in (-1, 1):
                s.add(
                    ball(7, 4),
                    hood
                    @ T(sign * 0.028, -0.057, 0.123)
                    @ Z(-sign * 0.264)
                    @ S(0.044, 0.018, 0.017),
                    hair[1],
                )
        for j, hue in enumerate(hair):
            s.add(ball(n, 5), hood[j::3] @ T(0.0, -0.106, 0.037) @ S(0.096, 0.128, 0.081), hue)
            s.add(ball(n, 5), hood[j::3] @ T(0.0, 0.02, -0.054) @ S(0.116, 0.157, 0.109), hue)
        for side in (-1.0, 1.0):
            s.add(
                ball(n, 5),
                people
                @ T(side * 0.226, 0.388, 0.038)
                @ Z(0.071 * side)
                @ X(-0.218)
                @ S(0.091, 0.223, 0.087),
                linen[0],
            )
            s.add(
                ball(n, 5),
                people @ T(side * 0.224, 0.239, 0.196) @ X(-1.54) @ S(0.068, 0.197, 0.071),
                linen[2],
            )
            s.add(ball(n, 4), people @ T(side * 0.22, 0.233, 0.37) @ S(0.05, 0.056, 0.076), BOUND)
            s.add(ball(n, 4), v(stand) @ T(side * 0.104, -0.372, 0.0) @ S(0.111, 0.508, 0.113), TAR)
            s.add(
                ball(n, 4),
                v(rest) @ T(side * 0.101, -0.104, 0.126) @ X(-1.0) @ S(0.119, 0.28, 0.112),
                TAR,
            )
        s.add(ball(n, 5), hood @ T(y=-0.158) @ S(0.107, 0.112, 0.12), DECK)
    else:
        s.add(ball(6, 4), hood @ S(0.117, 0.16, 0.127), BOUND)
    helm = lathe(
        [(0.138, 0.0), (0.131, 0.077), (0.097, 0.133), (0.041, 0.177), (0.0, 0.184)],
        n,
        smoothness=True,
    )
    for j in (0, 1, 3):
        part = hood[j::4]
        s.add(helm, part, IRON if j else TIN)
        if detail:
            s.add(
                drum(n, 0), part @ T(y=0.022) @ S(0.144, 0.031, 0.145), bronze if j == 0 else IRON
            )
            s.add(cube(0.038, 1), part @ T(0.0, -0.012, 0.137) @ S(0.021, 0.126, 0.012), IRON)
        if detail == 2:
            s.add(arch(0.134, 0.141, 0.017, n=18), part @ Y(pi / 2.0) @ S(1.0, 1.325, 1.0), bronze)
            # Forged brow and the side lames just below it.
            s.add(cube(0.029, 1), part @ T(0.0, -0.029, 0.146) @ S(0.018, 0.138, 0.011), IRON)
            for eye in (-1, 1):
                s.add(
                    ball(8, 4),
                    part @ T(eye * 0.092, -0.041, 0.081) @ Y(eye * 0.73) @ S(0.031, 0.083, 0.012),
                    IRON,
                )
                s.add(ball(8, 4), part @ T(eye * 0.046, 0.016, 0.129) @ S(0.009), TIN)
    if detail == 2:
        # Individual mantles form a loose collar and flare over the shoulder
        # on the seaward side. The standing watch keeps the forearm free.
        for j, tint in enumerate(linen):
            g = people[j::5]
            s.add(ball(12, 6), g @ T(y=0.554) @ X(0.037) @ S(0.302, 0.109, 0.203), tint)
            s.add(ball(12, 7), g @ T(0.0, 0.296, -0.143) @ X(0.135) @ S(0.247, 0.34, 0.071), tint)
            s.add(ball(9, 5), g @ T(0.119, 0.529, 0.178) @ S(0.031, 0.033, 0.014), COPPER)
            s.add(
                rim(0.171, 19, 5),
                g @ T(0.0, 0.626, 0.024) @ S(0.153, 0.086, 0.117),
                linen[(j + 1) % 5],
            )
    if detail:
        leaders = v(stand)
        leaders = leaders[leaders[:, 2, 3] < -0.52]
        s.add(
            drum(8, 0), leaders @ T(-0.218, 0.781, 0.374) @ Z(0.037) @ S(0.028, 3.126, 0.028), PINE
        )
        tip = lathe([(0.017, 0.0), (0.042, 0.098), (0.0, 0.316)], 6)
        s.add(tip, leaders @ T(-0.275, 2.347, 0.374) @ Z(0.037), TIN)


def cord(s, p0, p1, r=0.026, sag=0.093, m=CORD, detail=2):
    if not detail:
        s.link(p0, p1, r, m, n=5)
        return
    f = np.linspace(0.0, 1.0, 7 + 5 * detail)
    pts = mix(v(p0), v(p1), f[:, None])
    pts[:, 1] -= 4.0 * sag * f * (1.0 - f)
    s.pipe(pts, r, m, 8 if detail == 2 else 5)


def yard_arms(s, h, width, detail=2):
    # A single hewn spar, thickest at the parrel and bound at the slings.
    a = width * 0.545
    axis = T(0, h, YARD_Z) @ Z(pi / 2.0)
    profile = [
        (0.0, -a),
        (0.066, -a),
        (0.093, -0.57 * a),
        (0.152, 0.0),
        (0.093, 0.57 * a),
        (0.066, a),
        (0.0, a),
    ]
    s.add(lathe(profile, 13 if detail else 6, smoothness=True), axis, OAK)
    if detail:
        x = np.linspace(-0.493, 0.493, 41) * width
        r = np.interp(abs(x), [0.0, a * 0.57, a], [0.152, 0.093, 0.066]) + 0.014
        rings = series(np.column_stack([x, x * 0.0 + h, x * 0.0 + YARD_Z]), r) @ Z(pi / 2.0)
        s.add(rim(0.123, 12, 5), rings, HEMP)
        for loc in (-a * 0.949, -0.194, 0.194, a * 0.949):
            w = 0.116 if abs(loc) > 1.0 else 0.163
            s.cyl((loc, h, YARD_Z), w, 0.142, CORD, Z(pi / 2), n=11, b=0.0)


def rig(s, detail, yaw):
    # Yaw the yard and sail as a single unit. Braces and sheets finish in
    # ship space at bollards just inside the rails.
    h = SAIL_TOP
    w = SAIL_SPAN
    d = SAIL_DROP

    def to_ship(p):
        return Y(yaw)[:3, :3] @ v(p)

    s.add(
        lathe(
            [
                (0.199, 0.436),
                (0.186, 3.8),
                (0.146, 8.92),
                (0.12, h + 0.066),
                (0.068, 14.938),
                (0.059, 15.46),
                (0.0, 15.58),
            ],
            18 if detail else 8,
        ),
        I,
        OAK,
    )
    for y, r in (
        (1.914, 0.207),
        (7.7, 0.161),
        (11.399, 0.143),
        (12.462, 0.133),
        (13.106, 0.126),
        (14.881, 0.086),
    ):
        s.cyl((0.0, y, 0.0), r, 0.108, CORD, n=9, b=0.0)
    # The yard rests against the front of the mast.
    if detail:
        s.add(rim(0.196, 23, 7), T(0.0, h + 0.016, 0.122) @ S(0.229, 0.171, 0.371), BOUND)
    for side in (-1, 1):
        for j, z in enumerate((-6.841, -3.427, -1.401)):
            target = plank(side, z / 14.158, 1.0)
            target[0] -= side * 0.128
            high = (0.068 * side, 13.114 - 0.076 * j, -0.076)
            cord(s, target, high, 0.026 if j else 0.038, 0.013, CORD, detail)
            if detail:
                s.add(ball(11, 5), T(target) @ T(y=0.139) @ S(0.063, 0.089, 0.073), OAK)
        high = (0.0, 14.952, 0.0)
        low = plank(1, 0.917 * side, 1.0)
        low[0] = 0.0
        cord(s, low, high, 0.041, 0.067, CORD, detail)
        low[1] -= 0.147
        cord(s, low, (0.0, 14.68, 0.0), 0.021, 0.096, HEMP, detail)
        end = to_ship((side * w * 0.533, h, YARD_Z))
        block = plank(side, -0.642, 1.0)
        block[0] -= 0.133 * side
        cord(s, end, block, 0.021, 0.194, CORD, detail)
        cord(s, end, (0.0, 14.88, 0.0), 0.024, 0.027, CORD, detail)
        cord(s, to_ship((side * w * 0.261, h, YARD_Z)), (0.0, 14.87, 0.0), 0.031, 0.0, HEMP, detail)
        # Exact d=1, |x|=1 solution of nordSail. Both clews are pinned.
        clew = to_ship((side * w * 0.438, h - d, YARD_Z + w * 0.061))
        anchor = plank(side, -0.563 if side > 0 else 0.719, 1.0)
        anchor[0] -= 0.077 * side
        cord(s, clew, anchor, 0.033, 0.138, CORD, detail)
        if detail:
            second = plank(side, 0.541 if side > 0 else -0.479, 1.0)
            cord(s, clew, second, 0.023, 0.276, HEMP, detail)
            s.add(ball(12, 6), T(clew) @ S(0.076, 0.124, 0.076), OAK)
            for x in (end, block, anchor):
                s.add(ball(9, 5), T(x) @ S(0.087, 0.132, 0.096), TAR)
    # The rudder is a steering oar secured to a rowlock on starboard.
    if detail:
        m = plank(1, -0.737, 1.0)
        s.link(m - v([-0.718, 2.273, 1.37]), m + v([-0.063, 0.891, 0.418]), 0.078, OAK, 9)
        s.link(m + v([-0.053, 0.823, 0.396]), m + v([-1.066, 0.686, 0.716]), 0.051, OAK, 8)
        s.add(ball(8, 5), T(m) @ S(0.24, 0.156, 0.236), TAR)


def longship(detail, yaw):
    s = Scene()
    shell(s, detail)
    stem(s, detail)
    shields(s, detail)
    sailors(s, detail)
    rig(s, detail, yaw)
    return s


@lru_cache(None)
def yard_shapes(detail):
    s = Scene()
    yard_arms(s, SAIL_TOP, SAIL_SPAN, detail)
    return s.items


@lru_cache(None)
def hull_template(detail, yaw):
    return longship(detail, yaw).items


def dress(s, detail, phase, dye, yaw):
    for mesh, m, material, _, extra in hull_template(detail, yaw):
        s.add(mesh, m, material, extra=extra)
    a = Y(yaw)
    for mesh, m, material, _, extra in yard_shapes(detail):
        s.add(mesh, a @ m, material, extra=extra)
    w = SAIL_SPAN
    d = SAIL_DROP
    h = SAIL_TOP
    g = panel(*((42, 23), (92, 47), (198, 107))[detail])
    m = a @ T(0.0, h - 0.5 * d, YARD_Z) @ S(w, d, w)
    s.add(g, m, mat("d4ab72", 0.02, 0.824, 0.0, 0.0, 106, dye, phase))
    # A short wool streamer at the mast head; the luff always touches the mast.
    s.add(
        panel(34 if detail else 13, 6),
        T(0.0, 15.213, 0.0) @ Y(-1.361) @ S(2.087, 0.391, 0.681),
        mat("ab391e", 0.0, 0.864, 0.0, 0.193, 107, dye, phase),
    )


@lru_cache(None)
def seabird_wing(side):
    t = np.linspace(0.0, 1.0, 19)
    u = np.array([0.0, 0.38, 0.77, 1.0])[:, None]
    x = side * t * 0.787
    y = 0.117 * np.sin(1.37 * pi * t) + 0.021 * np.sin(u * pi)
    leading = 0.093 + 0.103 * np.sin(t * pi) - 0.306 * t * t
    width = (0.173 + 0.133 * np.sin(t * pi)) * np.maximum(0.0, 1.0 - t) ** 0.442
    z = leading - u * (width - 0.017 * np.sin(31.0 * t) * t * (1.0 - t))
    return surface(x, y, z)


def birds(s):
    """A small flock crossing the far bank gives a scale to the approach."""
    grey = mat("827e76", 0.013, 0.893, 0.0, 0.117)
    white = mat("e3dbcf", 0.0, 0.922, 0.0, 0.137)
    blacktip = mat("48423a", 0.023, 0.729, 0.0, 0.116)
    parent = s.parent
    for i, (x, y, z, offset) in enumerate(
        [
            (18.1, 14.4, -31.0, 0.0),
            (14.6, 15.7, -34.0, 1.4),
            (17.9, 14.8, -39.0, 2.8),
            (9.2, 15.0, -38.0, 0.93),
            (12.7, 14.3, -32.0, 2.6),
            (10.9, 17.4, -45.0, 4.7),
            (5.3, 14.7, -46.0, 0.41),
            (20.3, 13.7, -35.0, 3.4),
        ]
    ):

        def flight(c, x=x, y=y, z=z, offset=offset):
            t = c.t - 21.0
            a = t * 1.711 + offset
            return (
                T(x + 9.736 * t, y + 0.73 * sin(a), z + 2.918 * t + 0.591 * cos(a))
                @ Y(1.263 + 0.126 * sin(a))
                @ Z(0.243 * cos(a))
            )

        s.under(s.group(flight))
        s.add(ball(7, 4), S(0.093, 0.077, 0.279), white)
        s.add(ball(7, 4), T(0.0, 0.046, 0.213) @ S(0.067, 0.064, 0.082), white)
        s.add(ball(6, 4), T(z=-0.198) @ S(0.106, 0.021, 0.127), grey)
        s.link((0.0, 0.041, 0.219), (0.0, 0.026, 0.376), 0.018, blacktip, n=5)
        for side in (-1, 1):

            def flap(c, side=side, offset=offset):
                a = c.t * 1.84 + offset
                gain = 0.53 * smooth(0.0, 0.8, sin(a))
                return Z(side * (0.127 + 0.061 * sin(a) + gain * sin(19.431 * c.t + offset)))

            s.add(seabird_wing(side), flap, grey)
        s.under(parent)
