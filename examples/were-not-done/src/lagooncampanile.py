"""The isolated belfry of San Marco.

The sides of the attic alternate a winged lion and Venice personified.
The bells hang independently from the ironwork and are visible through
four open arcades per elevation. The spire has folded copper panels.
"""

from lagoonislands import *

ORIGIN = T(-35.237, QUAY, -103.347) @ Y(0.0698)
BRONZO = mat("826547", 0.761, 0.493, 0.0, 0.074, 224)
HONEY = mat("efbc62", 0.817, 0.286, 0.149, 0.061, 224)
BELL = mat("655643", 0.849, 0.431, 0.0, 0.099, 224)
PALIDO = mat("e4d7bf", 0.044, 0.673, 0.0, 0.039, 215)
VERDE = mat("75a397", 0.387, 0.593, 0.0, 0.023, 218, 1.0)
CANNA = mat("383432", 0.673, 0.619, 0.0, 0.04, 224)
CHALK = mat("b7ad9c", 0.037, 0.719, 0.0, 0.051, 215)
TERRACOTTA = mat("af5031", 0.011, 0.811, 0.0, 0.033, 217)
RUSSET = mat("92452d", 0.01, 0.836, 0.0, 0.033, 217)


def orb(p, r, rot=I, n=11):
    return ball(n, max(5, n // 2)).place(T(p) @ rot @ S(r))


def sculpture_mesh(parts):
    shape = join(*parts)
    return shape


@lru_cache(None)
def lion():
    # Lateral stance, one paw resting on the open gospel. Long tapered
    # secondary feathers read as a wing even in a short grazing-light pass.
    out = []

    def volume(p, scale, r=I):
        out.append(orb(p, scale, r, 13))

    def stroke(points, r):
        out.append(ribbon(points, r, 8))

    def box(p, d, r=I):
        out.append(cube(0.033, 1).place(T(p) @ r @ S(d)))

    volume((0.31, 1.219, -0.014), (1.447, 0.461, 0.483), Z(-0.131))
    volume((-0.781, 1.291, 0.0), (0.681, 0.627, 0.541))
    volume((1.443, 1.063, 0.0), (0.591, 0.534, 0.414))
    for sign in (-1, 1):
        z = sign * 0.282
        x = sign * 0.243
        volume((1.313 + x, 0.807, z), (0.32, 0.483, 0.234), Z(0.397))
        stroke(
            [
                [1.217 + x, 0.918, z],
                [1.041 + x, 0.649, z],
                [1.45 + x, 0.393, z],
                [1.427 + x, 0.073, z],
            ],
            [0.221, 0.197, 0.123, 0.093],
        )
        volume((1.309 + x, 0.083, z), (0.231, 0.107, 0.146))
    stroke(
        [
            [-0.783, 1.267, -0.271],
            [-0.941, 0.719, -0.283],
            [-0.964, 0.227, -0.279],
            [-1.097, 0.107, -0.276],
        ],
        [0.253, 0.203, 0.124, 0.091],
    )
    volume((-1.193, 0.116, -0.276), (0.21, 0.115, 0.158))
    stroke(
        [[-1.07, 1.373, 0.271], [-1.413, 0.836, 0.373], [-1.864, 0.877, 0.353]],
        [0.231, 0.137, 0.129],
    )
    volume((-1.931, 0.816, 0.323), (0.251, 0.138, 0.199))
    for x in (-2.071, -1.69):
        box((x, 0.391, 0.294), (0.36, 0.743, 0.132), Y((x + 1.88) * 0.581))
        for j in range(5):
            box((x, 0.583 - j * 0.101, 0.384), (0.257, 0.027, 0.039))
    box((-1.863, 0.376, 0.277), (0.067, 0.761, 0.131))
    for dx in (-0.11, 0.0, 0.11):
        volume((-2.018 + dx, 0.817, 0.456), (0.067, 0.093, 0.083))
        volume((-1.239 + dx, 0.087, -0.167), (0.071, 0.061, 0.14))
    # Tail turns back up toward the pinions.
    stroke(
        [
            [1.691, 1.319, -0.041],
            [1.984, 1.281, -0.06],
            [2.213, 1.041, 0.17],
            [2.293, 0.669, 0.269],
            [2.541, 0.653, 0.319],
            [2.681, 0.851, 0.322],
        ],
        [0.137, 0.103, 0.096, 0.071, 0.061, 0.042],
    )
    volume((2.695, 0.931, 0.321), (0.087, 0.201, 0.066), Z(-0.367))
    for sign in (-1, 1):
        z = sign * 0.327
        stroke(
            [
                [-0.467, 1.417, z],
                [-0.124, 2.1, z * 1.41],
                [0.681, 2.361, z * 1.79],
                [1.673, 2.883, z * 2.0],
            ],
            [0.241, 0.238, 0.137, 0.033],
        )
        for i in range(13):
            f = i / 12
            end = 1.793 - 1.157 * f**1.71
            y = 2.897 - 1.232 * f
            dz = z * (2.177 - 0.394 * f)
            stroke(
                [
                    [-0.68, 1.683, z],
                    [-0.09, 2.114 - 0.51 * f, z * 1.43],
                    [0.38 + 0.327 * (1.0 - f), y * 0.871, dz * 0.936],
                    [end, y, dz],
                ],
                [0.143, 0.128, 0.097, 0.012],
            )
        for j in range(8):
            f = j / 8
            volume(
                (-0.083 + 0.813 * f, 2.036 - 0.129 * f, z * 1.711), (0.303, 0.143, 0.178), Z(0.193)
            )
    # Mane in swept locks. A slightly turned muzzle clears the profile.
    volume((-1.101, 1.727, 0.031), (0.553, 0.681, 0.553))
    for i in range(24):
        a = i * tau / 24
        x = -1.173 + 0.49 * cos(a)
        y = 1.731 + 0.599 * sin(a)
        z = 0.097 + 0.11 * cos(3 * a)
        stroke(
            [[x, y, z], [x + 0.121, y - 0.116, z + 0.19], [x + 0.271, y - 0.313, z + 0.211]],
            [0.164, 0.12, 0.021],
        )
    volume((-1.401, 1.851, 0.184), (0.428, 0.457, 0.454))
    volume((-1.738, 1.753, 0.377), (0.214, 0.194, 0.228))
    volume((-1.736, 1.531, 0.33), (0.187, 0.081, 0.224))
    volume((-1.871, 1.781, 0.447), (0.113, 0.087, 0.11))
    volume((-1.441, 1.994, 0.611), (0.151, 0.073, 0.064), Z(-0.23))
    volume((-1.447, 1.939, 0.639), (0.071, 0.046, 0.039))
    volume((-1.289, 2.231, 0.373), (0.103, 0.187, 0.091), Z(-0.376))
    volume((-1.539, 2.137, -0.047), (0.106, 0.151, 0.093), Z(0.341))
    for j in range(7):
        a = j / 7
        volume((-1.204 + 0.397 * a, 1.709 - 0.657 * a, 0.441), (0.087, 0.246, 0.129), Z(0.641))
    return sculpture_mesh(out)


@lru_cache(None)
def human_head():
    parts = [
        orb((0.0, 0.004, 0.012), (0.087, 0.114, 0.089), n=17),
        orb((0.0, -0.063, 0.041), (0.067, 0.061, 0.069), n=14),
        orb((0.0, -0.023, 0.102), (0.019, 0.044, 0.024), X(-0.32)),
        orb((0.0, -0.069, 0.104), (0.031, 0.01, 0.009)),
    ]
    for sign in (-1, 1):
        parts.append(orb((sign * 0.041, 0.016, 0.093), (0.039, 0.011, 0.014), Z(-sign * 0.13)))
        parts.append(orb((sign * 0.082, -0.006, 0.0), (0.019, 0.037, 0.021)))
        parts.append(orb((sign * 0.036, -0.006, 0.094), (0.019, 0.01, 0.011)))
    for i in range(18):
        t = tau * i / 18
        parts.append(
            orb(
                (0.073 * sin(t), 0.056 + 0.014 * cos(5.71 * t), 0.079 * cos(t) - 0.016),
                (0.031, 0.049, 0.043),
            )
        )
    parts.append(orb((0.0, 0.078, -0.009), (0.094, 0.069, 0.101), n=16))
    return join(*parts)


def gilt_wing(side):
    # A thin hammered wing with a rolled upper edge. Each row of
    # coverts ends above the primaries. Shingle the feather edges
    # and keep the silhouette of the last row free.
    items = []

    def curve(u, t):
        u, t = np.broadcast_arrays(np.clip(u, 0.0, 1.0), t)
        bend = np.sin(u * pi)
        tip = u**1.37
        x = 0.109 + 0.661 * u + 0.047 * bend + 0.163 * t * t * tip
        y = 1.439 + 0.364 * bend + 0.106 * u - t * (0.427 + 0.314 * bend + 0.843 * u)
        z = -0.083 - 0.611 * u - 0.084 * bend - 0.243 * t * (u + 0.697)
        shoulder = 0.077 * np.sin(t * pi)
        return np.stack((side * (x + shoulder), y, z + shoulder * 0.63), -1)

    t = np.linspace(0.0, 1.0, 19)[:, None]
    u = np.linspace(0.0, 1.0, 31)
    core = curve(u, t * 0.917)
    items.append(surface(*np.moveaxis(core, -1, 0)))
    items.append(ribbon(curve(u, 0.0), 0.043 + 0.031 * np.sin(pi * u), 9))
    # A slight bow across a chased feather catches a moving line of sun.
    for row, (count, a, b) in enumerate(
        [(12, 0.217, 1.0), (10, 0.093, 0.641), (9, 0.023, 0.417), (8, 0.0, 0.261)]
    ):
        for j in range(count):
            u = (j + 0.5) / count
            t = np.linspace(0.0, 1.0, 9)[:, None]
            cross = np.linspace(-1.0, 1.0, 7)
            w = (0.662 - 0.462 * t**5 - 0.10 * t) * cross
            q = u + w / count
            sweep = (0.039 - 0.027 * w * w) * t**3
            f = a + (b - a) * t + sweep
            offsets = 0.033 * row + 0.019 + 0.021 * np.sin(pi * t) + 0.021 * (1.0 - cross * cross)
            point = curve(q, f)
            point[:, :, 0] += side * offsets * 0.35
            point[:, :, 2] += offsets
            items.append(surface(*np.moveaxis(point, -1, 0), flip=side > 0))
            if row in (0, 1):
                items.append(ribbon(point[:, 3], 0.0057, 5))
    return join(*items)


def annunciation():
    # The blessing hand, flowering branch, shoulder mantle and nimbus of
    # the golden vane share its pivot. The lightning rod passes the ring.
    parts = []

    def stroke(p, r):
        parts.append(ribbon(p, r, 8))

    def leaf(p, r, rot=I):
        parts.append(orb(p, r, rot, n=11))

    for side in (-1, 1):
        m = [0.17 * side, 1.431, -0.006]
        if side < 0:
            elbow = [-0.409, 1.474, 0.167]
            hand = [-0.511, 1.759, 0.321]
            cuff = [-0.271, 1.451, 0.071]
            for j in range(4):
                x = -0.532 + 0.018 * j
                stroke(
                    [
                        [x, 1.781, 0.319],
                        [x - 0.014, 1.811, 0.324],
                        [x + 0.019, 1.846 - 0.011 * j, 0.353],
                    ],
                    [0.015, 0.013, 0.009],
                )
            stroke(
                [[-0.503, 1.763, 0.331], [-0.475, 1.791, 0.36], [-0.457, 1.821, 0.361]],
                [0.019, 0.015, 0.011],
            )
        else:
            elbow = [0.227, 1.173, -0.011]
            hand = [0.213, 1.126, 0.263]
            cuff = [0.211, 1.327, 0.047]
            stem = [
                [0.234, 0.847, 0.223],
                [0.219, 1.023, 0.261],
                [0.21, 1.293, 0.297],
                [0.319, 1.643, 0.221],
                [0.386, 1.747, 0.217],
            ]
            stroke(stem, [0.017, 0.015, 0.013, 0.011, 0.006])
            for j in range(12):
                f = j / 11
                sign = 1 if j % 2 else -1
                branch = [0.211 + f * 0.136, 1.293 + f * 0.357, 0.271 - f * 0.041]
                node = [branch[0] + sign * 0.089, branch[1] + 0.063, branch[2] + 0.051]
                stroke([branch, node], [0.007, 0.004])
                leaf(node, (0.021, 0.067, 0.017), Z(-sign * 0.61))
                leaf(
                    [node[0] - 0.043 * sign, node[1] + 0.031, node[2] + 0.029],
                    (0.019, 0.046, 0.017),
                    X(0.361),
                )
            for j in range(5):
                a = tau * j / 5
                leaf(
                    [0.386 + 0.027 * cos(a), 1.743, 0.217 + 0.027 * sin(a)],
                    (0.018, 0.056, 0.024),
                    Y(a) @ Z(0.647),
                )
        leaf(hand, (0.044, 0.063, 0.041), X(0.113))
        stroke([m, cuff, elbow], [0.094, 0.083, 0.061])
        stroke([elbow, 0.67 * v(elbow) + 0.33 * v(hand), hand], [0.067, 0.064, 0.043])
        leaf(cuff, (0.119, 0.133, 0.107), Z(side * 0.491))
        for j in range(4):
            leaf(
                v(cuff) + v([side * j * 0.021, 0.014 - 0.007 * j, 0.007 * j]),
                (0.087, 0.117, 0.091),
                Z(side * 0.693),
            )
        parts.append(gilt_wing(side))
    # Folded edges of a short mantle, draped diagonally from the right.
    u = np.linspace(0.0, 1.0, 17)[:, None]
    a = np.linspace(-pi, pi, 57)
    fall = 0.19 + 0.091 * np.cos(a + 0.751)
    edge = 0.067 * u * np.sin(4.36 * a) ** 2
    y = 1.526 - u * fall - 0.119 * u + 0.024 * np.sin(2 * a)
    x = -0.031 + 0.251 * u**0.49 * np.sin(a) + 0.371 * edge * np.sin(a)
    z = 0.041 + 0.194 * u**0.571 * np.cos(a) + edge * np.cos(a)
    mantle = np.stack((np.broadcast_to(x, y.shape), y, z), -1)
    parts.append(surface(*np.moveaxis(mantle, -1, 0)))
    for k in (-1, -5, -9):
        stroke(mantle[k], 0.014)
    parts.append(rim(0.039, 53, 7).place(T(-0.043, 1.817, 0.0) @ X(-0.351) @ S(0.214)))
    return join(*parts)


@lru_cache(None)
def draped(attitude):
    # Height 1.8 above plinth. Cross sections follow the shifted weight
    # over the planted leg. Rolled cloth cascades towards the freer leg.
    angel = attitude == 1
    out = []
    rows = np.linspace(0.0, 1.0, 46)[:, None]
    t = np.arange(82) * tau / 82
    keys = [0.0, 0.063, 0.413, 0.563, 0.641, 0.695, 0.831, 0.897, 0.937, 1.0]

    def profile(values):
        return np.interp(rows, keys, values)

    radius = profile([0.269, 0.281, 0.194, 0.169, 0.193, 0.139, 0.191, 0.211, 0.157, 0.067])
    dz = profile([0.214, 0.197, 0.129, 0.124, 0.147, 0.107, 0.131, 0.147, 0.111, 0.063])
    path = 0.054 * sin(1.0) * np.sin(2.94 * rows) - 0.067 * rows**4
    flutter = 0.57 * np.sin(3.116 * rows) + 0.391 * np.sin(t + 1.817 * rows)
    pleat = np.sin(13 * t + 3.817 * flutter) + 0.374 * np.sin(19 * t - 4.817 * rows)
    curl = 0.031 * np.cos(8.0 * t + 0.644 * rows) * np.exp(-7.0 * rows)
    drag = (-0.337 * np.exp(-4.81 * rows) * np.clip(-np.cos(t), 0.0, 1.0)) if angel else 0.0
    x = path + (radius + 0.0173 * pleat) * np.sin(t)
    y = 0.074 + 1.491 * rows + curl - 0.063 * np.sin(2.0 * t) * np.sin(pi * rows)
    z = (dz + 0.0173 * pleat) * np.cos(t) + drag
    out.append(surface(x, y, z, closed=True))
    for j in range(4):
        out.append(
            rim(0.07, 31, 5).place(
                T(0.037, 1.084 + j * 0.019, 0.0) @ Z(-0.123) @ S(0.16, 0.131, 0.13)
            )
        )
    out.append(
        human_head().place(T(-0.043, 1.674, 0.031) @ Y(0.421 if angel else -0.134) @ X(-0.067))
    )
    out.append(orb((-0.043, 1.55, 0.007), (0.071, 0.151, 0.067)))
    for side in (-1, 1):
        out.append(orb((side * 0.091, 0.041, 0.067 + side * 0.056), (0.061, 0.053, 0.136)))
        if angel:
            continue
        hand = [-0.367, 1.49, 0.211] if side < 0 else [0.46, 1.313, 0.17]
        elbow = [-0.313, 1.168, 0.041] if side < 0 else [0.247, 1.184, 0.011]
        shoulder = [-0.03 + side * 0.163, 1.431, 0.0]
        u = np.linspace(0.0, 1.0, 12)[:, None]
        p = (1.0 - u) * v(shoulder) + u * v(elbow)
        out.append(ribbon(p, 0.096 + 0.014 * np.sin(16 * u) + 0.014 * u, 9))
        out.append(
            ribbon([elbow, 0.63 * v(elbow) + 0.37 * v(hand), hand], [0.061, 0.069, 0.041], 9)
        )
        out.append(orb(hand, (0.044, 0.077, 0.037)))
    if angel:
        out.append(annunciation())
    else:
        # Justice, with sword and suspended balance.
        out.append(cube(0).place(T(-0.371, 1.813, 0.204) @ S(0.039, 0.81, 0.04)))
        out.append(cube(0).place(T(-0.371, 1.567, 0.204) @ S(0.237, 0.039, 0.037)))
        out.append(cube(0).place(T(0.447, 1.364, 0.217) @ S(0.426, 0.021, 0.022)))
        for x in (0.249, 0.653):
            for d in (-1, 1):
                out.append(ribbon([[x, 1.375, 0.211], [x + 0.123 * d, 1.083, 0.214]], 0.0097, 6))
            out.append(
                lathe([(0.014, 0.0), (0.117, 0.044), (0.139, 0.061)], 13).place(T(x, 1.021, 0.199))
            )
    return join(*out)


def base(s, m):
    block(s, m, 0.0, 26.761, 0.0, 12.137, 53.617, 12.137, TERRACOTTA)
    tiers(
        s,
        m,
        [
            (0.213, 0.426, 13.512, 13.512),
            (0.537, 0.231, 13.24, 13.24),
            (1.061, 0.817, 12.697, 12.697),
            (1.581, 0.23, 13.071, 13.071),
        ],
        CHALK,
    )
    faces = v([m @ Y(k * pi / 2) for k in range(4)])
    for i in range(5):
        x = (i - 2) * 2.917
        block(s, faces, x, 27.78, 6.136, 0.473, 52.296, 0.46, TERRACOTTA)
        block(s, faces, x, 27.623, 6.347, 0.253, 52.203, 0.109, RUSSET)
    for k in range(4):
        face = m @ Y(k * pi * 0.5)
        for j in range(8):
            side = -1.0 if k in (0, 1) else 1.0
            x = 4.326 * side
            y = 5.173 + 6.157 * j + 1.426 * (k % 4)
            if y > 52.3:
                continue
            g = face @ T(x, y, 6.081)
            block(s, g, 0.0, 0.11, 0.0, 0.811, 1.376, 0.124, PALIDO)
            block(s, g, 0.0, 0.206, 0.091, 0.47, 1.193, 0.093, NIGHT)
            block(s, g, 0.0, -0.613, 0.091, 0.967, 0.177, 0.281, IVORY)
            s.add(arch(0.23, 0.403, 0.181, n=13), g @ T(y=0.784, z=0.041), PALIDO)
            s.add(drum(13, 0), g @ T(y=0.778, z=0.067) @ X(pi / 2) @ S(0.241, 0.117, 0.241), NIGHT)
    # Frieze and blind arches above the pilaster strips.
    block(s, m, 0.0, 55.157, 0.0, 12.451, 2.713, 12.451, CHALK)
    frame = faces[:, None] @ v([T((i - 1.5) * 2.917, 53.796, 6.193) for i in range(4)])
    frame = frame.reshape(-1, 4, 4)
    for i, (r, w, d) in enumerate(
        [(1.213, 0.253, 0.371), (0.866, 0.171, 0.236), (0.813, 0.057, 0.381)]
    ):
        s.add(arch(r, r + w, d, n=19), frame @ T(z=0.031 * i), PALIDO)
    for a0 in np.linspace(0.0, pi, 9):
        s.add(cube(0.033, 1), frame @ Z(a0) @ T(0.774, 0.0, 0.064) @ S(0.207, 0.091, 0.293), LIME)
    for x in np.linspace(-5.84, 5.84, 5):
        block(s, faces, x, 53.76, 6.149, 0.939, 0.276, 0.599, IVORY)
        block(s, faces, x, 53.59, 6.149, 0.703, 0.117, 0.521, CHALK)
    tiers(
        s,
        m,
        [
            (55.38, 0.191, 12.81, 12.81),
            (55.619, 0.247, 12.994, 12.994),
            (55.817, 0.111, 13.173, 13.173),
            (56.203, 0.643, 13.0, 13.0),
            (56.631, 0.217, 13.473, 13.473),
            (56.836, 0.213, 13.89, 13.89),
            (57.077, 0.244, 14.31, 14.31),
            (57.524, 0.739, 13.57, 13.57),
            (57.941, 0.134, 13.891, 13.891),
        ],
        IVORY,
    )
    blocks = v([T(x, 56.419, 6.681) for x in np.linspace(-6.19, 6.19, 34)])
    s.add(cube(0), (faces[:, None] @ blocks).reshape(-1, 4, 4) @ S(0.174, 0.249, 0.433), CHALK)


@lru_cache(None)
def bell_profile():
    return lathe(
        [
            (0.94, 0.0),
            (1.034, 0.047),
            (1.016, 0.087),
            (0.961, 0.143),
            (0.939, 0.176),
            (0.913, 0.191),
            (0.917, 0.229),
            (0.886, 0.253),
            (0.823, 0.286),
            (0.717, 0.449),
            (0.649, 0.63),
            (0.604, 0.87),
            (0.57, 1.046),
            (0.576, 1.098),
            (0.577, 1.146),
            (0.541, 1.161),
            (0.557, 1.233),
            (0.451, 1.373),
            (0.291, 1.393),
            (0.063, 1.417),
            (0.071, 1.271),
            (0.343, 1.273),
            (0.441, 1.216),
            (0.527, 0.701),
            (0.651, 0.374),
            (0.831, 0.0),
            (0.94, 0.0),
        ],
        32,
        smoothness=True,
    )


def chimes(s, m):
    # Five bronze castings supported by a separate frame.
    for i, (x, y, z, scale) in enumerate(
        [
            (2.81, 60.17, 2.77, 1.317),
            (-2.81, 60.73, -2.681, 1.074),
            (2.861, 60.261, -2.86, 1.216),
            (-2.87, 60.71, 2.711, 0.966),
            (0.0, 61.47, 0.0, 0.83),
        ]
    ):
        a = m @ T(x, y, z) @ Y((i % 2) * pi / 2.0) @ S(scale)
        s.add(bell_profile(), a, BELL)
        for h, r in [(0.227, 0.917), (0.287, 0.826), (0.949, 0.593), (1.123, 0.573)]:
            s.add(rim(0.017, 31, 5), a @ T(y=h) @ S(r), BRONZO)
        s.add(drum(11, 0), a @ T(y=0.41) @ S(0.067, 1.56, 0.067), IRON)
        s.add(ball(11, 6), a @ T(y=-0.311) @ S(0.142, 0.217, 0.142), IRON)
        block(s, a, 0.0, 1.526, 0.0, 2.707, 0.31, 0.614, CANNA)
        s.add(drum(12, 0.01), a @ T(y=1.511) @ Z(pi * 0.5) @ S(0.119, 3.717, 0.119), CANNA)
        wheel0 = a @ T(1.476, 1.466, 0.0)
        s.add(rim(0.046, 41, 6), wheel0 @ Z(pi / 2) @ S(1.147), CANNA)
        for j in range(6):
            block(s, wheel0 @ X(pi * j / 6), 0.0, 0.0, 0.0, 0.061, 2.27, 0.051, CANNA)
    for dx in (-4.47, -1.233, 1.233, 4.47):
        block(s, m, dx, 61.06, 0.0, 0.161, 6.17, 0.179, IRON)
        for z in (-4.2, 4.2):
            block(s, m, dx, 61.06, z, 0.169, 6.17, 0.203, IRON)
        for y in (58.371, 62.317, 63.767):
            block(s, m, dx, y, 0.0, 0.213, 0.233, 9.041, CANNA)
            block(s, m, 0.0, y, dx, 9.041, 0.217, 0.193, CANNA)
    for z in (-4.11, 4.11):
        for x in (-4.19, 0.0):
            beam(s, m, (x, 58.17, z), (x + 4.19, 63.419, z), 0.181, 0.153, CANNA)


def arches(s, m):
    # Four apertures between square corner piers. Each opening has a
    # fluted member on the outside and a paired structural shaft within.
    face = v([m @ Y(k * pi / 2.0) for k in range(4)])
    mm = face @ T(5.613, 0.0, 5.613)
    tiers(
        s,
        mm,
        [
            (58.246, 0.561, 1.717, 1.717),
            (58.583, 0.177, 1.913, 1.913),
            (60.853, 4.367, 1.587, 1.587),
            (62.966, 0.283, 1.82, 1.82),
            (63.23, 0.263, 1.931, 1.931),
            (63.47, 0.212, 2.13, 2.13),
            (64.147, 1.231, 1.6, 1.6),
        ],
        IVORY,
    )
    shaft = lathe(
        [
            (0.414, 0.0),
            (0.434, 0.067),
            (0.424, 0.134),
            (0.364, 0.169),
            (0.377, 0.214),
            (0.317, 0.278),
            (0.314, 0.396),
            (0.296, 2.313),
            (0.277, 3.661),
            (0.292, 3.724),
            (0.291, 3.79),
            (0.331, 3.842),
            (0.307, 3.926),
            (0.39, 4.081),
            (0.416, 4.157),
            (0.491, 4.201),
        ],
        23,
        11,
        0.023,
    )
    centres = v([T(x, 58.211, 6.03) for x in np.linspace(-4.744, 4.744, 5)])
    mm = (face[:, None] @ centres).reshape(-1, 4, 4)
    s.add(shaft, mm, IVORY)
    s.add(shaft, mm @ T(z=-0.649), CHALK)
    block(s, mm, 0.0, 0.023, -0.247, 0.96, 0.199, 1.531, CHALK)
    block(s, mm, 0.0, 4.21, -0.217, 1.093, 0.167, 1.617, IVORY)
    block(s, mm, 0.0, 4.372, -0.217, 1.181, 0.156, 1.69, CHALK)
    for side in (-1, 1):
        curl = mm @ T(0.364 * side, 4.033, 0.257) @ X(pi / 2)
        s.add(rim(0.247, 11, 5), curl @ S(0.127), IVORY)
        s.add(drum(8, 0.0), curl @ S(0.084, 0.11, 0.084), WARM)
    arch_m = (
        face[:, None] @ v([T(x, 62.631, 6.03) for x in np.linspace(-3.558, 3.558, 4)])
    ).reshape(-1, 4, 4)
    for inn, outer, z, d, colour in [
        (1.003, 1.186, -0.197, 1.643, CHALK),
        (0.931, 1.117, 0.329, 0.153, IVORY),
        (0.957, 1.019, 0.419, 0.171, PALIDO),
        (1.091, 1.204, 0.389, 0.137, IVORY),
    ]:
        s.add(arch(inn, outer, d, n=27), arch_m @ T(z=z), colour)
    # Spandrels between the arches.
    a = np.linspace(0.0, pi, 19)
    loop = np.vstack(
        (np.c_[1.186 * np.cos(a), 1.186 * np.sin(a)], [[-1.186, 2.112], [1.186, 2.112]])
    )
    s.add(solid(loop, 1.571), arch_m @ T(z=-0.413), IVORY)
    medallion = mm @ T(0.0, 5.467, 0.4) @ X(pi / 2)
    s.add(drum(23, 0.033), medallion @ S(0.233, 0.117, 0.233), CHALK)
    s.add(rim(0.097, 23, 5), medallion @ T(y=0.079) @ S(0.232), IVORY)
    s.add(ball(11, 6), medallion @ T(y=0.097) @ S(0.091, 0.083, 0.091), IVORY)
    # Narrow railing on the inside face of the openings.
    for y in (58.461, 58.871, 59.287):
        block(s, face, 0.0, y, 5.76, 9.716, 0.051, 0.041, IRON)
    mm = (face[:, None] @ v([T(x, 58.61, 5.76) for x in np.linspace(-4.53, 4.53, 29)])).reshape(
        -1, 4, 4
    )
    s.add(cube(0), mm @ S(0.031, 1.347, 0.031), IRON)
    tiers(
        s,
        m,
        [
            (64.236, 0.419, 13.191, 13.191),
            (64.573, 0.217, 13.731, 13.731),
            (65.021, 0.696, 13.223, 13.223),
            (65.461, 0.146, 13.833, 13.833),
            (65.784, 0.481, 14.093, 14.093),
            (66.171, 0.338, 14.647, 14.647),
            (66.419, 0.149, 14.896, 14.896),
        ],
        IVORY,
    )
    # Modillions and drain spills around the overhang.
    mm = (face[:, None] @ v([T(x, 65.671, 6.973) for x in np.linspace(-6.793, 6.793, 38)])).reshape(
        -1, 4, 4
    )
    s.add(cube(0), mm @ S(0.161, 0.246, 0.336), CHALK)
    for x in (-5.191, 5.191):
        block(s, face, x, 65.641, 7.146, 0.24, 0.247, 0.611, CHALK)


def attic(s, m):
    sides = v([m @ Y(pi * 0.5 * i) for i in range(4)])
    block(s, m, 0.0, 67.049, 0.0, 12.317, 1.277, 12.317, NIGHT)
    for x in (-6.141, -2.971, 0.0, 2.971, 6.141):
        block(s, sides, x, 67.093, 6.447, 0.533, 1.357, 0.749, IVORY)
    rail = lathe(
        [
            (0.147, 0.0),
            (0.161, 0.091),
            (0.091, 0.279),
            (0.16, 0.561),
            (0.057, 0.823),
            (0.067, 0.979),
            (0.137, 1.053),
        ],
        9,
    )
    mm = (
        sides[:, None] @ v([T(x, 66.537, 6.573) for x in np.linspace(-5.914, 5.914, 25)])
    ).reshape(-1, 4, 4)
    s.add(rail, mm, IVORY)
    tiers(
        s,
        m,
        [
            (66.533, 0.139, 13.967, 13.967),
            (67.713, 0.249, 13.883, 13.883),
            (67.921, 0.171, 13.441, 13.441),
        ],
    )
    block(s, m, 0.0, 71.073, 0.0, 12.46, 6.347, 12.46, TERRACOTTA)
    for sign in (-1, 1):
        for x, w in [(6.111, 0.291), (5.493, 0.153)]:
            block(s, sides, x * sign, 71.141, 6.273, w, 6.443, 0.132, IVORY)
        block(s, sides, 0.0, 71.141 + sign * 2.761, 6.273, 11.114, 0.137, 0.129, IVORY)
    tiers(
        s,
        m,
        [
            (74.297, 0.231, 12.811, 12.811),
            (74.49, 0.117, 13.157, 13.157),
            (74.741, 0.379, 13.429, 13.429),
            (74.973, 0.142, 13.973, 13.973),
            (75.127, 0.162, 14.193, 14.193),
        ],
        IVORY,
    )
    # Winged lions north and south. Venice, holding scales, east and west.
    for i, side in enumerate(sides):
        block(s, side, 0.0, 68.683, 6.741, 5.417 if i % 2 == 0 else 3.147, 0.291, 1.217, CHALK)
        if i % 2 == 0:
            s.add(lion(), side @ T(-0.13, 68.831, 6.691) @ S(1.261, 1.397, 0.873), PALIDO)
            s.add(
                rim(0.057, 29, 6),
                side @ T(-1.861, 71.429, 6.827) @ X(pi / 2) @ S(0.889, 0.119, 0.889),
                ORO,
            )
        else:
            g = side @ T(0.0, 68.829, 6.721) @ S(2.139, 2.037, 1.91)
            block(s, g, 0.0, 0.49, -0.103, 0.933, 0.919, 0.156, LIME)
            block(s, g, 0.0, 0.284, 0.096, 1.019, 0.261, 0.346, CHALK)
            s.add(draped(0), g, IVORY)
            for x in (-0.357, 0.357):
                s.add(ball(11, 5), g @ T(x, 0.861, 0.007) @ S(0.143, 0.174, 0.159), BRONZO)
            s.add(
                lathe([(0.117, 0.0), (0.116, 0.059), (0.154, 0.091)], 9),
                g @ T(-0.046, 1.779, 0.033),
                ORO,
            )


def spire(s, m):
    # Panel courses and folded diagonal hip seams, not a featureless cone.
    m = m @ T(y=75.207)
    corners = v([m @ Y(i * pi * 0.5) for i in range(4)])
    h = 19.391
    r = 6.557
    top = 0.347
    path = np.array([[-r, 0.0, r], [r, 0.0, r], [top, h, top], [-top, h, top]])
    shape = Shape(path, [[0, 1, 2], [0, 2, 3]], uv=[[-r, 0.0], [r, 0.0], [top, h], [-top, h]])
    s.add(shape, corners, VERDE)
    for y in np.linspace(0.171, h - 0.531, 23):
        w = mix(r, top, y / h)
        block(s, corners, 0.0, y, w, w * 2.0, 0.041, 0.079, TEAL)
    for side in (-1, 1):
        beam(s, corners, (side * r, 0.0, r), (side * top, h, top), 0.256, 0.247, PALIDO)
        beam(
            s,
            corners,
            (side * (r - 0.583), 0.0, r + 0.01),
            (side * top * 0.41, h, top),
            0.057,
            0.068,
            IVORY,
        )
        beam(
            s,
            corners,
            (side * (r - 0.104), 0.0, r + 0.047),
            (side * top * 0.87, h, top + 0.036),
            0.14,
            0.161,
            CHALK,
        )
    for x0 in np.linspace(-5.6, 5.6, 16):
        bias = x0 / r
        beam(s, corners, (x0, 0.0, r + 0.019), (top * bias, h, top + 0.019), 0.044, 0.074, PATINA)
    for y in (1.871, 5.041, 8.231, 11.377):
        w = mix(r, top, y / h)
        for sign in (-1, 1):
            x = sign * w * 0.449
            g = corners @ T(x, y, w) @ X(0.311)
            block(s, g, 0.0, 0.0, 0.0, 0.481, 0.471, 0.291, TEAL)
            block(s, g, 0.0, 0.0, 0.159, 0.319, 0.344, 0.031, NIGHT)
            block(s, g, 0.0, 0.211, 0.157, 0.581, 0.073, 0.441, VERDE)
    tiers(
        s,
        m,
        [
            (19.39, 0.139, 1.53, 1.53),
            (19.513, 0.121, 1.213, 1.213),
            (19.69, 0.211, 1.099, 1.099),
            (19.859, 0.103, 0.921, 0.921),
        ],
        PATINA,
    )
    for y, h, side in [
        (19.971, 0.153, 0.877),
        (20.071, 0.071, 0.963),
        (20.207, 0.207, 0.83),
        (20.336, 0.119, 0.916),
        (20.436, 0.074, 0.779),
    ]:
        block(s, m, 0.0, y, 0.0, side, h, side, PATINA if y < 20.391 else ORO)
    body = m @ T(y=20.457) @ Y(1.688)
    s.add(draped(1), body @ S(1.564, 1.591, 1.551), HONEY)
    rod = body @ T(-0.061, 2.911, -0.063)
    s.add(drum(9, 0.0), rod @ S(0.021, 1.517, 0.021), CANNA)
    s.add(drum(9, 0.0), rod @ T(y=0.144) @ S(0.039, 0.156, 0.039), HONEY)


def loggetta(s, m):
    g = m @ Y(pi / 2) @ T(z=13.39)
    block(s, g, 0.0, 3.617, -3.583, 15.17, 7.231, 7.167, WARM)
    for x in (-6.71, -2.237, 2.237, 6.71):
        colonnade(s, g @ T(x, 0.491, 0.0), 4.691, 0.271)
    for x in (-4.47, 0.0, 4.47):
        block(s, g, x, 2.063, 0.0, 2.427, 3.44, 0.17, NIGHT)
        s.add(drum(17, 0), g @ T(x, 3.763, 0.03) @ X(pi / 2) @ S(1.227, 0.19, 1.227), NIGHT)
        s.add(arch(1.209, 1.389, 0.409, n=13), g @ T(x, 3.76, 0.11), IVORY)
    tiers(
        s,
        g,
        [(0.244, 0.488, 15.811, 1.0), (5.29, 0.311, 15.913, 1.07), (7.13, 0.436, 15.981, 0.916)],
    )
    for i in range(5):
        block(s, g, 0.0, 0.237 - i * 0.091, 0.773 + i * 0.267, 15.919, 0.183, 0.433, IVORY)


def tower(s):
    base(s, ORIGIN)
    chimes(s, ORIGIN)
    arches(s, ORIGIN)
    attic(s, ORIGIN)
    spire(s, ORIGIN)
    loggetta(s, ORIGIN)
