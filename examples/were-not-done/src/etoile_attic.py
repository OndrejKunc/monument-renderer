"""Sculpted history panels and upper orders of the Arc de Triomphe."""

from etoile_stone import *
from etoile_carving import Studio
from etoile_procession import reduce_shape
from abbey_order import relief_figure
from pariser import horse


@lru_cache(None)
def silhouette_pose(seed):
    # A shallow, small member of the army on the long procession frieze.
    # A loose coat, straight leading leg and arm held at a different angle
    # keep the outline distinct even from far below.
    c = Studio()
    a = sin(seed * 2.634)
    c.add(
        lathe(
            [
                (0.13, 0.236),
                (0.137, 0.356),
                (0.103, 0.536),
                (0.124, 0.716),
                (0.107, 0.779),
                (0.061, 0.816),
            ],
            8,
            4,
            0.063,
        ),
        Z(0.11 * a),
    )
    head = v([-0.081 * a, 0.903, 0.037])
    c.bead(head, (0.077, 0.093, 0.083), n=7, h=4)
    c.add(drum(6), T(head) @ Z(0.071 * a) @ T(0.0, 0.043, 0.0) @ S(0.094, 0.057, 0.089))
    for k in (-1, 1):
        p = v([0.077 * k - 0.039 * a, 0.369, 0.0])
        b = v([0.093 * k, 0.217, 0.067])
        d = v([k * 0.081 * (1.0 + 0.857 * a), 0.031, -k * a * 0.089])
        c.wire([p, b, d], [0.074, 0.039, 0.037], 5)
        shoulder = v([0.124 * k - 0.071 * a, 0.733, 0.0])
        elbow = shoulder + v([0.071 * k, -0.091 + 0.091 * a, 0.071])
        wrist = elbow + v([k * 0.071 * sin(seed), 0.151 * cos(1.37 * seed + k), 0.104])
        c.wire([shoulder, elbow, wrist], [0.046, 0.044, 0.031], 5)
    return c.cast()


@lru_cache(None)
def relief_man(side, n):
    return reduce_shape(relief_figure(side, False, n), 877)


@lru_cache(None)
def charger():
    # A half-depth horse and rider for the narrow frieze.
    c = Studio()
    c.add(ball(11, 5), T(0.0, 0.441, 0.0) @ S(0.441, 0.137, 0.129))
    c.add(ball(8, 4), T(0.334, 0.539, 0.0) @ Z(-0.511) @ S(0.117, 0.231, 0.081))
    c.add(reduce_shape(horse(), 513), T(0.431, 0.713, 0.0) @ Y(pi / 2.0) @ S(0.49))
    for k in (-1, 1):
        for j in (-1, 1):
            c.wire(
                [
                    (0.319 * k, 0.417, 0.031 * j),
                    (0.311 * k + 0.091 * j, 0.243, 0.071 * j),
                    (0.311 * k + 0.217 * j, 0.031, 0.081 * j),
                ],
                [0.061, 0.026, 0.031],
                5,
            )
    c.add(silhouette_pose(4), T(-0.041, 0.371, 0.0) @ S(0.617))
    return c.cast()


def history(s, m, w, h, y, level):
    # The figures stand against an inset, darker panel. A low row of
    # cavalry crosses in front of standards and the second rank.
    cells = m @ T(0.0, y, 0.041)
    k = 1 if w < 13.0 else 2
    panel(s, cells, w, h, 0.173, 0.233, SHELL, RECESS)
    panel(s, cells, w - 0.367, h - 0.367, 0.063, 0.149, UMBER)
    panel(s, cells, w - 0.571, h - 0.571, 0.181, 0.094, LIGHT)
    if level < 2:
        panel(s, cells, w - 0.976, h - 0.976, 0.083, 0.176, IVORY)
        panel(s, cells, w - 1.191, h - 1.191, 0.094, 0.112, RECESS)
        panel(s, cells, w - 1.423, h - 1.423, 0.053, 0.141, LIGHT)
    rng = np.random.default_rng(117 + k)
    across = int((w - 1.483) * 1.023)
    for row in range(2 if level < 2 else 1):
        xs = np.linspace(-w * 0.5 + 1.336, w * 0.5 - 1.364, across + 2 * row)
        for i, x in enumerate(xs):
            sign = 1 if i % 2 else -1
            base = (h - 1.773) * rng.uniform(0.744, 0.997)
            pos = (-h * 0.5 + 0.876) if not row else (-h * 0.5 + 1.472)
            if row:
                base *= 0.849
            depth = 0.177 - row * 0.187 + 0.031 * sin(x * 1.711)
            skew = rng.uniform(-0.161, 0.161)
            model = (
                cells
                @ T(x, pos, depth)
                @ S(base, base, 0.587 + base * 0.16)
                @ Z(skew)
                @ Y(0.413 * sign)
            )
            figure = relief_man(sign, i % 5) if level == 0 else silhouette_pose(i % 7)
            s.add(figure, model, IVORY if not row else SHELL)
            if row == 1 and i % 3 == 0:
                pole = cells @ T(x + 0.211, pos, 0.041) @ Z(0.251 * sin(x))
                rods(s, pole, (0.0, 0.0, 0.0), (0.0, h - 2.37, 0.0), 0.044, LIGHT, 6)
            if i % 4 == 0 and not row:
                disc(
                    s,
                    cells @ T(x - 0.261, pos + 1.216, 0.347) @ Y(0.511 * sign),
                    0.436,
                    0.127,
                    LIGHT,
                    13,
                )
                roll(
                    s,
                    cells @ T(x - 0.261, pos + 1.216, 0.437) @ Y(0.511 * sign),
                    0.371,
                    0.037,
                    IVORY,
                    12,
                    4,
                )
        if level < 2 and row == 0:
            s.add(
                charger(),
                cells @ T(w * 0.14, -h * 0.5 + 0.819, 0.277) @ S(-2.914, 3.073, 0.821),
                SHELL,
            )
    if level == 0:
        n = int((w - 0.663) / 0.199)
        f = series(
            np.c_[np.linspace(-w * 0.5 + 0.363, w * 0.5 - 0.367, n), np.zeros(n), np.zeros(n)]
        )
        teeth = place(cells @ T(0.0, h * 0.5 - 0.241, 0.207), f)
        dress(s, teeth, (0.0, 0.0, 0.0), (0.113, 0.091, 0.073), LIGHT)


def parade(s, m, w, level):
    # A continuous two-metre-high narrative around all four elevations.
    # Every standard is rooted at the edge of the stone bed.
    frame = m @ T(0.0, 33.997, 0.059)
    dress(s, frame, (0.0, 1.017, -0.103), (w, 2.139, 0.237), RECESS)
    rng = np.random.default_rng(round(514 * w))
    for row in range(1 + (level == 0)):
        count = int(w / (0.513 if row else 0.566))
        a = np.linspace(-w * 0.5 + 0.31, w * 0.5 - 0.31, count)
        rot = rng.uniform(-0.203, 0.161, count)
        theta = rng.uniform(-0.914, 0.914, count)
        h = rng.uniform(1.439, 2.089, count) - row * 0.253
        y = np.zeros(count) + 0.03 + 0.321 * row
        ms = series(
            np.c_[a, y, 0.133 - row * 0.131 + 0.033 * np.sin(1.213 * a)],
            np.c_[h, h, 0.471 + 0.237 * h],
            theta,
        )
        ms = ms @ v([Z(k) for k in rot])
        for j in range(7):
            s.add(silhouette_pose(j), place(frame, ms[j::7]), SHELL if row else IVORY)
        if not row:
            spears = place(frame, ms[1::6])
            rods(s, spears, (0.151, 0.011, 0.133), (0.337, 1.019, 0.133), 0.019, LIGHT, 6)
            dress(s, spears, (0.301, 0.893, 0.131), (0.193, 0.126, 0.041), LIGHT)
            for k in (-1, 1):
                group = frame @ T(k * w * 0.271, 0.047, 0.147) @ S(2.111 * k, 2.011, 0.741)
                s.add(charger(), group, LIGHT)


@lru_cache(None)
def anthemion(big):
    # Small and large antefixes alternate around the roofline.
    c = Studio()
    n = 4 if big else 3
    for i in range(-n, n + 1):
        a = i / n
        q = Z(a * 0.97)
        c.add(ball(7, 4), q @ T(0.0, 0.393, 0.0) @ S(0.063, 0.49 - 0.111 * abs(a), 0.101))
        c.add(
            ribbon(
                [(0.0, 0.064, 0.117), (0.0, 0.337, 0.147), (0.0, 0.617 - 0.074 * abs(a), 0.111)],
                [0.019, 0.031, 0.011],
                4,
            ),
            q,
        )
    c.add(ball(8, 5), T(0.0, 0.114, 0.023) @ S(0.229, 0.217, 0.189))
    c.add(cube(0.0), T(0.0, 0.014, 0.0) @ S(0.771, 0.1, 0.264))
    return c.cast()


def anthemia(s, m, w, n, level):
    x = np.linspace(-w * 0.5 + 0.526, w * 0.5 - 0.526, n + 1)
    p = series(np.c_[x, 0.0 * x + 48.273, 0.0 * x - 0.061])
    if level < 2:
        s.add(anthemion(True), place(m, p) @ S(1.13, 1.364, 0.871), SHELL)
        mid = (x[1:] + x[:-1]) * 0.5
        a = series(np.c_[mid, 0.0 * mid + 48.276, 0.0 * mid - 0.061])
        s.add(anthemion(False), place(m, a) @ S(0.743, 0.737, 0.727), LIGHT)
    else:
        s.add(ball(7, 4), place(m, p) @ T(y=0.497) @ S(0.433, 0.581, 0.281), SHELL)


def shields(s, m, w, n, level):
    # Eleven round shields across each broad elevation and four on either
    # narrow side. There are thirty distinct bays with projecting pilasters.
    step = (w - 1.723) / n
    x = (np.arange(n) - (n - 1) * 0.5) * step
    centres = series(np.c_[x, x * 0 + 44.82, x * 0 + 0.019])
    q = place(m, centres)
    disc(s, q, 0.841, 0.121, RECESS, 26)
    disc(s, q @ T(z=0.091), 0.761, 0.143, LIGHT, 26)
    if level < 2:
        roll(s, q @ T(z=0.151), 0.754, 0.059, IVORY, 24, 5)
        roll(s, q @ T(z=0.189), 0.616, 0.029, RECESS, 24, 5)
        s.add(ball(17, 7), q @ T(z=0.157) @ S(0.639, 0.639, 0.124), SHELL)
        dress(s, q, (0.0, 0.0, 0.274), (1.087, 0.173, 0.023), RECESS)
        dress(s, q, (0.0, 0.0, 0.287), (0.959, 0.124, 0.011), SHELL)
    if level == 0:
        # The engraved names visible from the upper east and north bays.
        from typefoundry import legend

        names = (
            (
                "VALMY",
                "JEMMAPES",
                "FLEURUS",
                "MONTENOTTE",
                "LODI",
                "CASTIGLIONE",
                "ARCOLE",
                "RIVOLI",
                "LES PYRAMIDES",
                "ABOUKIR",
                "ALKMAER",
            )
            if n == 11
            else ("ZURICH", "HELIOPOLIS", "MARENGO", "HOHENLINDEN")
        )
        for t, word in zip(q[:n], names):
            symbol, width = legend(word, 0.071, 630)
            scale = min(0.109, 0.909 / width)
            s.add(symbol, t @ T(0.0, 0.0, 0.293) @ S(scale, 0.103, 0.011), SILHOUETTE)
    x = (np.arange(n + 1) - n * 0.5) * step
    q = place(m, series(np.c_[x, x * 0 + 44.87, x * 0 + 0.117]))
    # Deep, stepped frames with an upright palmette relief.
    dress(s, q, (0.0, 0.0, 0.0), (1.534, 3.881, 0.257), SHELL)
    if level < 2:
        panel(s, q @ T(z=0.161), 1.221, 3.091, 0.081, 0.099, IVORY, RECESS)
        rods(s, q, (0.0, -1.31, 0.27), (0.0, 1.063, 0.27), 0.093, LIGHT, 7)
        for j in (-1, 1):
            s.add(anthemion(False), q @ T(0.0, 0.677 * j, 0.226) @ S(0.557, 0.743 * j, 0.47), SHELL)
    dress(s, q, (0.0, -1.781, 0.091), (1.679, 0.143, 0.257), LIGHT)
    dress(s, q, (0.0, 1.724, 0.121), (1.689, 0.174, 0.276), IVORY)


def crown(s, level):
    w, d = 2 * X_EDGE, 2 * Z_EDGE
    rectband(
        s,
        I,
        w,
        d,
        [
            (31.661, -0.011),
            (31.676, 0.073),
            (32.28, 0.071),
            (32.39, 0.169),
            (32.417, 0.237),
            (33.01, 0.237),
            (33.127, 0.277),
            (33.419, 0.28),
            (33.453, 0.139),
            (33.566, 0.139),
            (33.584, 0.211),
            (33.717, 0.214),
            (33.739, 0.151),
            (33.886, 0.151),
            (33.919, 0.177),
            (33.96, -0.021),
        ],
        SHELL,
    )
    dress(s, I, (0.0, 35.031, 0.0), (w, 2.149, d), BEDS)
    rectband(
        s,
        I,
        w,
        d,
        [
            (36.079, 0.0),
            (36.08, 0.219),
            (36.131, 0.219),
            (36.197, 0.313),
            (36.316, 0.337),
            (36.471, 0.471),
            (36.61, 0.549),
            (36.681, 0.611),
            (37.36, 0.639),
            (37.521, 1.157),
            (37.623, 1.337),
            (37.633, 1.541),
            (37.84, 1.541),
            (37.85, 1.513),
            (38.266, 1.513),
            (38.31, 1.539),
            (38.492, 1.607),
            (38.579, 1.717),
            (38.746, 1.718),
            (38.773, 1.676),
            (39.41, 1.681),
            (39.679, 1.814),
            (39.801, 1.911),
            (39.899, 1.911),
            (39.936, 1.884),
            (39.957, -0.917),
        ],
        SHELL,
    )
    dress(s, I, (0.0, 38.031, 0.0), (w - 0.01, 3.937, d - 0.011), BEDS)
    rectband(
        s,
        I,
        w,
        d,
        [
            (39.939, 0.066),
            (40.377, 0.036),
            (40.411, 0.013),
            (40.681, 0.011),
            (40.703, -0.043),
            (40.877, -0.211),
            (41.261, -0.233),
            (41.321, -0.31),
            (41.81, -0.31),
            (41.891, -0.187),
            (42.071, -0.183),
            (42.126, -0.41),
        ],
        SHELL,
    )
    dress(s, I, (0.0, 44.471, 0.0), (w - 0.737, 5.673, d - 0.741), BEDS)
    rectband(
        s,
        I,
        w,
        d,
        [
            (42.056, -0.377),
            (42.061, -0.133),
            (42.273, -0.117),
            (42.333, -0.011),
            (42.571, -0.011),
            (42.611, -0.119),
            (42.736, -0.121),
            (42.781, -0.371),
        ],
        LIGHT,
    )
    rectband(
        s,
        I,
        w,
        d,
        [
            (46.609, -0.401),
            (46.626, -0.093),
            (46.766, 0.019),
            (46.796, 0.067),
            (47.141, 0.089),
            (47.226, 0.267),
            (47.463, 0.271),
            (47.487, 0.371),
            (47.683, 0.367),
            (47.711, 0.469),
            (47.871, 0.476),
            (47.967, 0.573),
            (48.119, 0.576),
            (48.231, 0.571),
            (48.293, 0.521),
            (48.31, -0.643),
        ],
        SHELL,
    )
    dress(s, I, (0.0, 47.763, 0.0), (w - 0.971, 1.066, d - 0.971), TILE)
    for m, width, n in ((FACES, w, 11), (FLANKS, d, 4)):
        history(s, CORNERS if n == 11 else m, 10.451 if n == 11 else 17.391, 5.597, 27.174, level)
        parade(s, m, width, level)
        for y, dy, width0, depth, z0, step in [
            (33.661, 0.231, 0.113, 0.121, 0.309, 0.213),
            (37.073, 0.696, 0.591, 0.847, 0.921, 1.139),
            (38.594, 0.137, 0.151, 0.117, 1.714, 0.217),
            (46.953, 0.213, 0.123, 0.093, 0.119, 0.223),
        ]:
            if level == 2 and step < 1.0:
                continue
            travel = width + 2 * z0 - 0.541 * step
            x = np.linspace(-travel * 0.5, travel * 0.5, round(travel / step))
            q = place(m, series(np.c_[x, 0.0 * x + y, 0.0 * x + z0]))
            dress(s, q, (0.0, 0.0, 0.0), (width0, dy, depth), LIGHT)
            if depth > 0.81 and level < 2:
                dress(s, q, (0.0, 0.284, 0.077), (0.719, 0.173, 0.891), IVORY)
                dress(s, q, (0.0, -0.331, 0.0), (0.416, 0.137, 0.67), RECESS)
        if level < 2:
            x = np.linspace(-width * 0.5 - 0.641, width * 0.5 + 0.641, round(width / 3.711) + 1)
            q = place(m, series(np.c_[x, x * 0.0 + 39.114, x * 0.0 + 1.779]))
            florette(s, q @ S(0.437, 0.439, 0.511), IVORY, LIGHT, 7)
            x = np.linspace(-width * 0.5 - 1.1, width * 0.5 + 1.1, round(width / 0.463) + 4)
            q = place(m, series(np.c_[x, x * 0.0 + 38.861, x * 0.0 + 1.684]))
            s.add(anthemion(False), q @ S(0.43, 0.664, 0.481), SHELL)
        shields(s, m @ T(z=-0.369), width - 0.74, n, level)
        anthemia(s, m, width, 24 if n == 11 else 12, level)
