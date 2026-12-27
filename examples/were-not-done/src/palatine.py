"""Via Sacra. A compressed view from the Flavian Amphitheatre toward the Palatine.
The size of the Arch of Constantine follows Platner & Ashby (1929).
The surrounding garden terraces, fragments and statuary are interpretive.
"""

from form import *
from canopy import copses, lines, clusters, petal
from typefoundry import incise

limestone = mat("decfb5", 0.013, 0.747, 0, 0.643, 180, 0)
giallo = mat("c2a371", 0.04, 0.617, 0, 0.622, 180, 1)
bone = mat("b7a283", 0.03, 0.718, 0, 0.667, 180, 2)
shell = mat("a7907b", 0.027, 0.864, 0, 0.43, 180, 3)
porphyry = mat("875043", 0.044, 0.621, 0, 0.59, 180, 4)
terracotta = mat("956f58", 0.031, 0.821, 0, 0.161, 181, 0)
garden = mat("3c4221", 0.013, 0.891, 0.0, 0.311, 181, 1)
paving = mat("a49889", 0.032, 0.704, 0, 0.25, 182, 0)
basalt = mat("635856", 0.031, 0.756, 0, 0.15, 182, 1)
metalwork = mat("403b31", 0.57, 0.529, 0, 0.641)
ivy = mat("50602c", 0.015, 0.82, 0.0, 0.261, 71)
iron = mat("443e3d", 0.591, 0.452, 0.0, 0.438)


def constantine(s, xz=(-92.0, 75.0), attitude=0.863):
    # Three open vaults cut through a single marble mass. The base is rectangular
    # with a deep attic, a little narrower than the projecting front cornice.
    from forum import ornament

    origin = T(xz[0], 0.024, xz[1]) @ Y(attitude)
    radius = 12.85
    depth = 6.01
    arcades = [(-8.04, 1.68, 5.72), (0.0, 3.25, 8.25), (8.04, 1.68, 5.72)]
    edge = [(-radius, 0.0)]
    for x, r, spring in arcades:
        edge.append((x - r, 0.0))
        edge.extend((x + r * cos(a), spring + r * sin(a)) for a in np.linspace(pi, 0.0, 54))
        edge.append((x + r, 0.0))
    edge.extend([(radius, 0.0), (radius, 14.18), (-radius, 14.18)])
    s.add(solid(edge, depth), origin, bone)
    for x, r, spring in arcades:
        q = origin @ T(x, spring, 0.0)
        for k in (-1, 1):
            t = q @ T(k * (r + 0.588), 0.0, 0.0)
            for h, y, d, w, skin in [
                (0.151, 0.123, 6.41, 1.49, limestone),
                (0.29, -0.12, 6.24, 1.37, giallo),
                (0.12, -0.29, 6.39, 1.58, limestone),
                (0.758, 0.529 - spring, 6.391, 1.46, shell),
            ]:
                s.add(cube(0.024, 1), t @ T(y=y) @ S(w, h, d), skin)
        for j in range(19):
            start, end = (j + 0.008) * pi / 19, (j + 0.99) * pi / 19
            stone = arch(r - 0.012, r + 0.486, depth + 0.296, start, end, 4)
            s.add(stone, q, (bone, limestone, giallo, bone, limestone)[j % 5])
        for a, b, d, skin in [
            (r - 0.03, r + 0.039, 6.45, limestone),
            (r + 0.315, r + 0.36, 6.392, limestone),
            (r + 0.419, r + 0.579, 6.25, limestone),
        ]:
            s.add(arch(a, b, d, n=57), q, skin)
        # Recessed coffers inside the triumphal passage.
        for j in range(17):
            t = q @ Z((j + 0.5) * pi / 17) @ T(x=r - 0.045)
            rows = np.linspace(-2.51, 2.51, 9)
            ms = t @ series(np.c_[rows * 0, rows * 0, rows])
            s.add(cube(0), ms @ S(0.034, r * 0.153, 0.455), bone)
            s.add(cube(0), ms @ T(x=-0.021) @ S(0.024, r * 0.13, 0.39), shell)
    s.add(cube(0.012, 1), origin @ T(y=17.612) @ S(25.527, 6.243, 5.944), limestone)
    for y, h, d, offset, skin in [
        (13.284, 0.18, 6.38, 0.064, limestone),
        (13.551, 0.376, 6.533, 0.09, giallo),
        (13.824, 0.107, 6.614, 0.11, limestone),
        (14.198, 0.643, 6.317, 0.14, bone),
        (14.672, 0.31, 6.607, 0.186, limestone),
        (14.947, 0.267, 6.933, 0.276, giallo),
        (15.271, 0.438, 7.143, 0.437, limestone),
        (15.721, 0.511, 6.211, 0.121, shell),
        (16.124, 0.244, 6.366, 0.152, bone),
        (20.584, 0.337, 6.333, 0.151, bone),
        (20.871, 0.262, 6.77, 0.416, limestone),
    ]:
        s.add(cube(0.011, 1), origin @ T(y=y) @ S(25.7 + offset * 2, h, d), skin)
    # Pairs of sculpted roundels above each lateral arch.
    x = np.array([-9.33, -6.716, 6.716, 9.33])
    for sign in (-1, 1):
        m = origin @ Y(0 if sign == 1 else pi)
        a = m @ series(np.c_[x, x * 0 + 10.881, x * 0 + 3.066])
        s.add(cube(0.016, 1), a @ S(2.514, 2.611, 0.168), porphyry)
        for z, r, h, skin in [
            (0.0, 1.16, 0.244, giallo),
            (0.119, 1.068, 0.183, bone),
            (0.209, 0.98, 0.097, shell),
        ]:
            s.add(drum(46, 0.041), a @ T(z=z) @ X(pi / 2) @ S(r, h, r), skin)
        s.add(rim(0.042, 47, 7), a @ T(z=0.243) @ X(pi / 2) @ S(1.043), limestone)
        s.add(ornament(99, 1250), a[::2] @ T(z=0.314) @ S(1.263, 1.263, 0.396) @ X(pi), limestone)
        s.add(
            ornament(123, 1356),
            a[1::2] @ T(z=0.314) @ S(1.326, 1.376, 0.451) @ X(pi / 2),
            limestone,
        )
        # Relief panels, recessed inscription and cornice modillions.
        letters = (
            "IMP CAES FL CONSTANTINO MAXIMO",
            "P F AVGVSTO  S P Q R",
            "QVOD INSTINCTV DIVINITATIS",
            "MENTIS MAGNITVDINE CVM EXERCITV SVO",
            "TAM DE TYRANNO QVAM DE OMNI EIVS",
            "FACTIONE VNO TEMPORE IVSTIS",
            "REM PVBLICAM VLTVS EST ARMIS",
            "ARCVM TRIVMPHIS INSIGNEM DICAVIT",
        )
        s.add(cube(0.007, 1), m @ T(0.0, 18.386, 3.03) @ S(8.352, 3.87, 0.159), bone)
        if sign > 0:
            old = s.parent
            s.under(s.group(m))
            for j, text in enumerate(letters):
                incise(
                    s,
                    text,
                    (0.0, 19.92 - j * 0.421, 3.119),
                    7.51 if j != 1 else 5.31,
                    0.004,
                    metalwork,
                    0.087,
                    540,
                )
            s.under(old)
        for j in range(3):
            y = (8.862, 12.363, 14.514)[j]
            xx = np.linspace(-12.611, 12.611, 81)
            if j < 2:
                xx = xx[abs(xx) > (4.29 if j == 0 else 0.0)]
            ma = m @ series(np.c_[xx, xx * 0 + y, xx * 0 + 3.031])
            s.add(cube(0.013, 1), ma @ S(0.237, 0.413, 0.264), limestone if j == 2 else bone)
            s.add(cube(0.028, 1), ma @ T(y=0.168, z=0.106) @ S(0.143, 0.239, 0.131), limestone)
        for x0 in (-8.111, 8.111):
            t = m @ T(x0, 18.31, 3.007)
            s.add(cube(0.017, 1), t @ S(4.4, 3.894, 0.292), giallo)
            for k in (1, -1):
                f = t @ T(k * 1.04, 0.0, 0.16)
                s.add(cube(0.059, 2), f @ S(1.938, 3.783, 0.192), shell)
                s.add(ornament(85, 2428), f @ T(z=0.15) @ S(1.838, 2.604, 0.541), limestone)
        # Corinthian capitals with three offset rings of acanthus leaves.
        x1 = np.array([-11.337, -4.794, 4.794, 11.337])
        q = m @ series(np.c_[x1, x1 * 0, x1 * 0 + 3.618])
        col = lathe(
            [
                (0.791, 2.531),
                (0.792, 2.669),
                (0.743, 2.762),
                (0.59, 2.968),
                (0.619, 3.396),
                (0.547, 11.92),
                (0.529, 12.171),
                (0.593, 12.273),
            ],
            48,
            18,
            0.014,
        )
        s.add(col, q, giallo)
        for r, y, h, skin in [
            (0.921, 2.644, 0.162, limestone),
            (0.681, 2.993, 0.128, limestone),
            (0.643, 12.166, 0.177, limestone),
            (0.701, 12.337, 0.191, bone),
            (0.758, 12.793, 0.832, limestone),
            (0.853, 13.218, 0.133, giallo),
        ]:
            s.add(drum(27, 0.074), q @ T(y=y) @ S(r, h, r), skin)
        for width, y, h, d, skin in [
            (2.083, 0.177, 0.344, 2.0, limestone),
            (1.862, 1.336, 2.042, 1.872, bone),
            (2.041, 2.452, 0.216, 2.08, limestone),
            (1.842, 13.457, 0.267, 1.847, limestone),
            (1.944, 14.128, 1.144, 2.032, bone),
            (2.136, 14.973, 0.632, 2.347, limestone),
            (2.027, 15.731, 0.891, 1.747, bone),
            (1.531, 16.365, 0.394, 1.473, limestone),
        ]:
            s.add(cube(0.016, 2), q @ T(y=y) @ S(width, h, d), skin)
        for layer in range(3):
            branches = np.concatenate(
                [
                    q @ Y(j * tau / 10 + layer * 0.37) @ T(0.0, 12.462 + layer * 0.273, 0.711)
                    for j in range(10)
                ]
            )
            s.add(ball(10, 6), branches @ X(0.355) @ S(0.169, 0.316, 0.124), limestone)
        relief = q @ T(0.0, 1.39, 0.956) @ S(0.96, 1.423, 0.371)
        s.add(ornament(123, 1288), relief[::2] @ X(pi / 2), limestone)
        s.add(ornament(99, 1273), relief[1::2] @ X(pi), limestone)
        # Carved drapery and heads above each engaged column.
        s.add(
            lathe(
                [
                    (0.597, 16.49),
                    (0.686, 16.652),
                    (0.577, 16.883),
                    (0.454, 17.713),
                    (0.511, 18.384),
                    (0.641, 18.921),
                    (0.697, 19.263),
                    (0.364, 19.524),
                ],
                28,
                9,
                0.087,
            ),
            q,
            porphyry if sign < 0 else shell,
        )
        s.add(ball(14, 9), q @ T(y=19.761) @ S(0.377, 0.461, 0.422), bone)
        for k in (-1, 1):
            s.add(
                ball(12, 7),
                q @ T(0.394 * k, 18.723, 0.267) @ Z(-0.371 * k) @ S(0.231, 0.703, 0.284),
                bone,
            )
    # Steps and setting stones. A dark cobble route frames the plinth.
    for i in range(3):
        s.add(
            cube(0.023, 1),
            origin @ T(y=-0.095 + 0.071 * i) @ S(29.11 - 0.91 * i, 0.231, 13.6 - 0.933 * i),
            limestone if i == 2 else shell,
        )


def arc_road(s):
    # Joints radiate from the amphitheatre. The dark band and pale curb
    # are continuous throughout the lateral move, even at grazing angles.
    a = np.linspace(-pi, pi, 596, endpoint=False)[None, :]
    r = np.linspace(0.0, 17.0, 14)[:, None]
    x = (98.3 + r) * np.sin(a)
    z = (82.75 + r) * np.cos(a)
    s.add(surface(x, -0.036, z, closed=True), I, basalt)
    for i, step in enumerate([-0.12, 0.62, 5.51, 6.11, 16.91, 17.716]):
        p = np.arange(503) * tau / 503
        dx = 98.3 + step
        dz = 82.75 + step
        x = dx * np.sin(p)
        z = dz * np.cos(p)
        w = np.hypot(dx * np.cos(p), dz * np.sin(p)) * tau / 503.0
        m = series(
            np.stack([x, np.full_like(x, -0.076), z], axis=1),
            np.stack(
                [w - 0.009, w * 0 + 0.186, w * 0 + (0.783 if i in (0, 1, 4, 5) else 0.156)], axis=1
            ),
            np.arctan2(np.sin(p) / dx, np.cos(p) / dz),
        )
        s.add(cube(0.019, 1), m, limestone if i in (2, 3) else bone)
    # Large pavement blocks and small concentric stone drains around the arch.
    for i in [3.19, 3.54, 10.48, 10.91, 11.21]:
        s.add(
            surface(
                (98.3 + i + np.array([[0.0], [0.13]])) * np.sin(a),
                -0.021,
                (82.75 + i + np.array([[0.0], [0.13]])) * np.cos(a),
                closed=True,
            ),
            I,
            bone,
        )
    for i in range(-9, 6):
        x = i * 6.92
        z = sqrt(max(0.0, 1 - (x / 115.0) ** 2)) * 103.6
        m = T(x, -0.113, z) @ Y(atan2(x, z))
        s.add(drum(24, 0.07), m @ S(0.593, 0.291, 0.593), bone)
        s.add(drum(24, 0.081), m @ S(0.417, 0.302, 0.417), iron)
        s.add(
            cube(0),
            [m @ T(0.0, 0.156, q * 0.061) @ S(0.552, 0.013, 0.024) for q in range(-4, 5)],
            metalwork,
        )
    # Individual bollards, hand-forged chains and anchors mark the archaeological site.
    for r1, r2 in [(96.12, 80.921)]:
        a = np.arange(-1.572, 0.737, 0.0274)
        a = a[(np.abs((a * 40.0 / pi + 0.5) % 10 - 5.0) > 0.613)]
        p = np.c_[r1 * np.sin(a), np.zeros(len(a)), r2 * np.cos(a)]
        base = lathe(
            [
                (0.23, 0.0),
                (0.23, 0.084),
                (0.174, 0.132),
                (0.15, 0.16),
                (0.148, 0.722),
                (0.178, 0.786),
                (0.174, 0.821),
                (0.123, 0.887),
                (0.061, 0.91),
            ],
            16,
        )
        s.add(base, series(p), shell)
        ring = series(p) @ T(y=0.917)
        s.add(rim(0.179, 13, 5), ring @ X(pi / 2) @ S(0.055), iron)
        c0 = np.linspace(0, 1, 11)
        chain = []
        for p0, p1 in zip(p, p[1:]):
            if norm(p0 - p1) > 0.295e1:
                continue
            pp = p0 + (p1 - p0) * c0[:, None]
            pp[:, 1] = 0.773 - 0.224 * np.sin(pi * c0)
            chain.append(ribbon(pp, 0.012, 6))
        s.add(join(*chain), I, iron)
    for x, z, angle in [(-92, 75, 0.863), (-144.0, 4.0, 0.971)]:
        a = np.linspace(0, tau, 408, endpoint=False)
        co = np.c_[17.0 * np.sin(a), np.full(len(a), -0.029), 11.0 * np.cos(a)]
        m = T(x, 0, z) @ Y(angle) @ series(co, 1.0, np.arctan2(11.0 * np.sin(a), 17.0 * np.cos(a)))
        s.add(cube(0), m @ S(0.178, 0.135, 0.373), bone)


@lru_cache(12)
def pino(spec, near):
    """Umbrella pine in normalised coordinates. A crooked leader divides into
    several curved ascending limbs. Flattened sprays collect at their tips."""
    rng = np.random.default_rng(7913 + spec)
    P = []
    Q = []
    R = []
    U = []

    def wood(a, b, r0, r1, drift, steps=6):
        t = np.linspace(0, 1, steps)
        p = (
            a[:, None, :]
            + t[None, :, None] * (b - a)[:, None, :]
            + np.sin(pi * t)[None, :, None] * drift[:, None, :]
        )
        p += rng.normal(0.0, 0.0028 if steps > 4 else 0.0012, p.shape) * np.sin(
            t[None, :, None] * pi
        )
        d = (1.0 - t)[None, :] * r0[:, None] + t[None, :] * r1[:, None]
        P.append(p[:, :-1].reshape(-1, 3))
        Q.append(p[:, 1:].reshape(-1, 3))
        R.append(d[:, :-1].ravel())
        U.append(d[:, 1:].ravel())
        return p

    trunk = wood(
        v([[0.0, -0.013, 0.0]]),
        v([[rng.uniform(-0.041, 0.039), 0.747, rng.uniform(-0.057, 0.05)]]),
        v([0.024]),
        v([0.0094]),
        v([[0.014, 0.0, -0.013]]),
        14,
    )[0]
    nd = 15 if near else 11
    phi = np.arange(nd) * 2.39996323 + rng.uniform(-0.237, 0.227, nd)
    origin = trunk[np.clip(np.int32(np.linspace(6, 13, nd)), 5, 13)]
    out = np.c_[np.sin(phi), np.zeros(nd), np.cos(phi)]
    d = out * np.linspace(0.319, 0.026, nd)[:, None]
    tip = d.copy()
    tip[:, 1] = rng.uniform(0.841, 0.944, nd) - 0.117 * norm(d)[:, 0]
    centre = wood(
        origin,
        tip,
        np.linspace(0.012, 0.006, nd),
        rng.uniform(0.003, 0.005, nd),
        out * rng.uniform(0.016, 0.064, (nd, 1)) - v([0.0, 0.039, 0.0]),
        7,
    )
    for j in range(2 if near else 1):
        m = [6, 4][j]
        a = np.repeat(centre[:, -3], m, axis=0)
        b = np.repeat(tip, m, axis=0)
        delta = unit(rng.normal(size=b.shape)) * v([0.079, 0.024, 0.079]) / (j + 0.91)
        tip = b + delta + rng.uniform(0.027, 0.051, len(b))[:, None] * v([0.0, 1.0, 0.0])
        centre = wood(
            a,
            tip,
            np.full(len(a), 0.0042 / (1.0 + j)),
            np.full(len(a), 0.0014 / (1 + j)),
            delta * 0.347 - v([0.0, 0.069 / (1 + j), 0.0]),
            4,
        )
    stems = lines(
        np.concatenate(P), np.concatenate(Q), np.concatenate(R), np.concatenate(U), 6 if near else 4
    )
    axis = unit(tip - trunk[-1])
    size = 0.039 if near else 0.061
    q = tip.copy()
    q[:, 1] *= 1.63
    clumps = clusters(rng, q, axis, size).place(S(1.0, 1.0 / 1.63, 1.0))
    tips = np.repeat(tip, 23 if near else 15, axis=0)
    jets = unit(rng.normal(size=tips.shape) + np.array([0.0, 0.314, 0.0]))
    petals = petal(
        rng, tips + jets * size * np.array([0.971, 0.621, 0.971]), jets, size * 0.648, 0.41
    )
    return stems, clumps, petals


def pinewood(s, places, rng, detail=True):
    for k in range(min(4, len(places))):
        q = v(places)[k::4]
        m = series(
            q[:, :3],
            np.c_[
                q[:, 3] * rng.uniform(0.74, 1.29, len(q)),
                q[:, 3],
                q[:, 3] * rng.uniform(0.86, 1.183, len(q)),
            ],
            rng.uniform(-pi, pi, len(q)),
        )
        stems, green, tufts = pino(k, detail)
        s.add(stems, m, mat("543e30", 0.013, 0.844, 0.0, 0.591, 21))
        color = v(
            [
                mat(x, 0.017, 0.881, 0.0, 0.417, 71)
                for x in ("4e501e", "455021", "293619", "28391c", "474a2c")
            ]
        )
        mats = color[rng.integers(len(color), size=len(q))]
        mats[:, 8] = rng.uniform(0.0, tau, len(q))
        shadow = mats.copy()
        shadow[:, :3] *= 0.554
        shadow[:, 9] = 1.0
        s.add(green, m, shadow)
        s.add(tufts, m, mats)


def roman_terrace(s):
    rng = np.random.default_rng(625)
    # The first tree line leaves the three apertures and Colosseum unobstructed.
    low = []
    for x, z in [
        (-104.0, 36.0),
        (-108.0, 43.0),
        (-110.0, 58.0),
        (-108.0, 67.0),
        (-119.0, 54.0),
        (-112.0, 78.0),
        (-108.0, 83.0),
        (-104.0, 87.0),
        (-112.0, 94.0),
        (-102.0, 99.0),
        (-101.0, 104.0),
        (-95.0, 117.0),
        (-88.0, 129.0),
        (-79.0, 139.0),
        (-64.0, 148.0),
        (-41.0, 154.0),
        (-133.0, 72.0),
        (-119.0, 51.0),
    ]:
        low.append((x, -0.21, z, rng.uniform(14.8, 23.2)))
    pinewood(s, low, rng)
    places = []
    for j in range(5):
        h = 0.4 + j * 4.97
        z0 = 27.0 + 42.0 * sin(2.07 * j)
        x0 = -121.23 - 23.7 * j
        cols = series(np.array([[x0, h, z0]])) @ Y(-pi / 2 + 0.116 * cos(j))
        s.add(cube(0.003, 1), cols @ T(y=2.7, z=17.612) @ S(431.0, 5.46, 43.76), terracotta)
        s.add(cube(0.002, 1), cols @ T(y=5.431, z=17.661) @ S(433.0, 0.373, 47.226), garden)
        # Recessed red-brick exedras along the embankment.
        x = np.arange(-171.0, 173.0, 7.14)
        ms = cols @ series(np.c_[x, x * 0, x * 0 - 4.2])
        s.add(arch(2.88, 3.164, 0.81, n=19), ms @ T(y=1.221), terracotta)
        s.add(arch(2.792, 2.88, 0.94, n=18), ms @ T(y=1.221), bone)
        s.add(cube(0), ms @ T(x=3.116, y=0.672) @ S(0.571, 1.344, 0.971), terracotta)
        s.add(
            drum(16, 0),
            ms @ T(0.0, 1.24, 0.006) @ X(pi / 2) @ S(2.638, 0.172, 2.638),
            mat("593626", 0.0, 0.831),
        )
        s.add(cube(0), ms @ T(y=4.66) @ S(7.141, 0.163, 1.04), shell)
        n = 27
        x = rng.uniform(-149.0, 151.0, n)
        z = rng.uniform(1.0, 34.0, n)
        xy = np.c_[x, x * 0 + 5.564, z] @ cols[0, :3, :3].T + cols[0, :3, 3]
        places.extend(np.c_[xy, rng.uniform(11.0, 23.0, n)])
        q = rng.uniform(-167.0, 167.0, 15)
        xy = (
            np.c_[q, q * 0 + 5.511, rng.uniform(1.0, 10.0, len(q))] @ cols[0, :3, :3].T
            + cols[0, :3, 3]
        )
        copses(s, xy, rng.uniform(10.151, 21.98, len(xy)), style="cypress", lod=1, seed=j * 7 + 5)
    pinewood(s, places, rng, False)
    # Evergreen undergrowth around the retaining walls and the feet of the pines.
    for seed, n, style in [(16, 149, "olive"), (17, 223, "broad"), (18, 39, "cypress")]:
        x = rng.uniform(-122.0, -104.0, n)
        z = rng.uniform(-70.0, 175.0, n)
        pos = np.c_[x, np.full(n, -0.28), z]
        h = rng.uniform(1.0, 5.31, n) if seed == 17 else rng.uniform(4.44, 11.22, n)
        copses(s, pos, h, style, 1 if seed != 17 else 0, seed)
    # Broken brick and free-standing vaults crest the ridge.
    for x, y, z, yaw, amount in [
        (-184.0, 15.42, 131.0, 0.417, 15),
        (-163.0, 10.57, 31.0, 0.127, 9),
        (-204.28, 20.22, -31.0, 0.46, 9),
        (-187.0, 14.81, 10.0, -0.112, 7),
    ]:
        p = T(x, y, z) @ Y(-pi / 2 + yaw)
        for k in range(2):
            xx = np.arange(amount - k * 3) * 6.871 - amount * 3.431
            m = p @ T(y=k * 8.0) @ series(np.c_[xx, xx * 0, xx * 0])
            s.add(cube(0.023, 1), m @ T(x=3.432, y=3.15) @ S(1.647, 6.3, 4.76), terracotta)
            s.add(arch(2.49, 3.427, 4.57, n=19), m @ T(y=4.11), terracotta)
            s.add(cube(0.011, 1), m @ T(y=7.535) @ S(6.914, 1.0, 4.57), terracotta)
            s.add(cube(0), m @ T(y=7.89) @ S(6.915, 0.347, 5.11), bone)
            if k:
                for i, a in enumerate(xx):
                    s.add(
                        cube(0.021, 1),
                        m[i] @ T(y=8.016) @ S(6.824, rng.uniform(0.071, 1.231), 4.77),
                        terracotta,
                    )
    # Beyond the park, just the skyline of the city is visible.
    horizon(s, rng)


def horizon(s, rng):
    # A domed campanile and distant belfries. Window spacing is derived
    # from the real bay width, not normalised over the whole building.
    for x, z, d in [
        (-318.0, -47.0, 0.877),
        (-459.0, 31.0, 1.227),
        (-622.0, -276.0, 0.88),
        (-391.0, -281.0, 0.93),
        (-532.0, 151.0, 1.231),
    ]:
        m = T(x, -1.0, z) @ Y(0.52) @ S(d)
        s.add(cube(0.012, 1), m @ T(y=15.0) @ S(37.0, 30.0, 41.0), shell)
        s.add(drum(24, 0.012), m @ T(y=33.1) @ S(13.71, 7.23, 13.71), bone)
        for h in (30.4, 35.8, 36.3):
            s.add(drum(24, 0.073), m @ T(y=h) @ S(14.532, 0.611, 14.532), limestone)
        t = np.linspace(0.0, pi / 2, 31)
        q = np.stack([13.84 * np.cos(t), 36.52 + 17.61 * np.sin(t)], axis=-1)
        s.add(
            lathe(q, 96, 16, 0.026, smoothness=True), m, mat("797772", 0.19, 0.531, 0.0, 0.713, 6)
        )
        s.add(
            lathe(
                [(2.83, 53.42), (2.77, 55.22), (1.89, 55.626), (1.99, 60.422), (0.158, 64.04)], 18
            ),
            m,
            bone,
        )
        s.add(drum(8, 0), m @ T(y=64.62) @ S(0.118, 4.799, 0.118), metalwork)
        s.add(cube(0), m @ T(y=65.33) @ S(2.77, 0.142, 0.144), metalwork)
        ms = np.stack([m @ Y(j * tau / 16) for j in range(16)])
        s.add(
            ribbon(np.c_[t * 0, 36.52 + 17.61 * np.sin(t), 13.893 * np.cos(t)], 0.173, 7), ms, shell
        )
        s.add(cube(0), ms @ T(0.0, 33.34, 13.713) @ S(1.537, 3.151, 0.214), metalwork)
        s.add(drum(8, 0), ms @ T(1.93, 33.34, 13.74) @ S(0.441, 5.114, 0.441), limestone)
        b = m @ T(22.7, 0.0, 4.11)
        s.add(cube(0), b @ T(y=19.47) @ S(9.0, 39.0, 9.0), terracotta)
        for h in (27.0, 32.0, 37.0, 41.42):
            s.add(cube(0), b @ T(y=h) @ S(9.71, 0.632, 9.71), bone)
            for k in (0, 1, 2, 3):
                mm = b @ Y(k * pi / 2.0) @ T(y=h, z=4.19)
                s.add(cube(0), mm @ T(y=2.081) @ S(8.7, 3.46, 0.63), shell)
                for j in (-1, 0, 1):
                    t1 = mm @ T(x=2.536 * j, y=2.174)
                    s.add(cube(0), t1 @ T(y=-0.153, z=0.382) @ S(1.362, 2.453, 0.32), metalwork)
                    s.add(arch(0.751, 1.129, 0.771, n=10), t1 @ T(y=1.1, z=0.296), limestone)
                    s.add(
                        drum(8, 0), t1 @ T(-1.083, -0.436, 0.58) @ S(0.21, 3.21, 0.214), limestone
                    )
        s.add(lathe([(7.0, 41.842), (0.11, 49.41)], 4), b @ Y(0.25 * pi), terracotta)
    # Layered tile ridges and courtyard blocks along the distant skyline.
    for j in range(9):
        xx = np.arange(-71.0, 731.0, 17.4)
        x = -303.0 - 40.0 * j + rng.uniform(-7.0, 7.0, len(xx))
        z = xx + rng.uniform(-4.0, 4.0, len(xx))
        h = rng.uniform(14.0, 33.0, len(xx)) + j * 1.12 + 9.4 * np.sin(z * 0.023 + j * 0.114)
        w = rng.uniform(15.6, 22.7, len(xx))
        d = rng.uniform(18.14, 36.34, len(xx))
        a = np.full_like(z, 1.38) + 0.417 * np.sin(z * 0.03)
        m = series(np.c_[x, h * 0.5 - 1.0, z], np.c_[w, h, d], a)
        s.add(
            cube(0),
            m,
            mat("b69373", 0.06, 0.782, 0.0, 0.373, 72),
            extra=np.c_[w, h, d, rng.random(len(h))],
        )
        top = series(np.c_[x, h - 1.0, z], np.c_[w, w * 0 + 1.0, d], a)
        s.add(cube(0), top @ S(1.04, 0.866, 1.04), bone)
        s.add(
            lathe([(0.734, 0.0), (0.337, 3.14), (0.0, 3.141)], 4).place(Y(pi / 4)), top, terracotta
        )
        for k in (1, -1):
            s.add(cube(0), top @ T(k * 0.331, 1.716, -0.281) @ S(0.067, 4.6, 0.044), shell)


def roman(n):
    v = n // 10
    x = n % 10
    return (
        ("L" if v >= 5 else "")
        + "X" * (v % 5)
        + ("", "I", "II", "III", "IV", "V", "VI", "VII", "VIII", "IX")[x]
    )


@lru_cache(None)
def foliate():
    # Acanthus leaf with nine flutes, folded out at its tip.
    h = np.linspace(0.0, 1.0, 19)[:, None]
    u = np.linspace(-1.0, 1.0, 14)[None, :]
    x = u * 0.199 * (0.61 + 0.56 * np.sin(h * pi) - 0.46 * h**6) * (0.92 + 0.18 * np.sin(h * 21.0))
    y = 0.679 * h - 0.047 * u**2
    z = (
        0.081 * (1.0 - u**2)
        + 0.241 * h**4
        + 0.038 * np.cos(5 * pi * u + 7 * h)
        + 0.013 * np.sin(3 * u)
    )
    return surface(x, y, z)


def palazzo(s, m, level, base):
    """The surviving skin of the curved facade and the return of its buttress."""
    d = [12.873, 11.592, 11.36, 12.12][level]
    if level == 0:
        ang = np.arctan2(m[:, 0, 3] / 93.0, m[:, 2, 3] / 78.0)
        from typefoundry import legend

        # The preserved bays carry their old sector numbers in a sunk panel.
        for theta, p in zip(ang, m):
            if not -1.32 < theta < 0.5:
                continue
            u = 60 + 5 - int(round(theta * 40 / pi))
            if u > 80:
                u = 1 + (u - 81)
            t = p @ T(y=base + 2.812, z=1.893)
            obj, w = legend(roman(u), 0.061, 560)
            height = 0.392
            ww = w * height
            s.add(cube(0.014, 1), t @ S(ww + 0.227, 0.577, 0.261), limestone)
            s.add(cube(0.031, 1), t @ T(z=0.133) @ S(ww + 0.08, 0.389, 0.041), bone)
            s.add(obj, t @ T(z=0.163) @ S(height, height, 0.052), metalwork)
    # The engaged orders change from Doric at ground level through Ionic
    # volutes to an acanthus crown on the upper colonnade.
    if level in (1, 2):
        a = m @ T(-3.31, base + 2.171, 1.711)
        s.add(rim(0.093, 28, 8), a @ S(0.593), limestone)
        s.add(drum(24, 0.08), a @ T(y=0.58) @ S(0.712, 0.28, 0.711), bone)
        if level == 1:
            for k in (-1, 1):
                q = a @ T(k * 0.481, 0.573, 0.476) @ X(pi / 2)
                for r, z, m0 in [
                    (0.268, 0.0, limestone),
                    (0.211, 0.163, bone),
                    (0.168, 0.196, limestone),
                    (0.102, 0.24, shell),
                ]:
                    s.add(rim(0.177, 17, 5), q @ T(y=z) @ S(r), m0)
        else:
            for j in range(2):
                branch = np.concatenate(
                    [
                        a @ Y((i + j * 0.5) * pi / 5) @ T(0.0, j * 0.21 - 0.088, 0.453)
                        for i in range(-3, 4)
                    ]
                )
                s.add(foliate(), branch, bone if j else limestone)
    if level < 3:
        # Projecting stone bands run past every column.
        for y, h, rr in [
            (d - 1.171, 0.057, 1.942),
            (d - 0.946, 0.157, 1.937),
            (d - 0.67, 0.083, 2.053),
            (d - 0.31, 0.096, 2.173),
        ]:
            s.add(cube(0), m @ T(0.0, y, rr) @ S(6.88, h, 0.184), bone if h < 0.09 else limestone)
        for k in (-1, 1):
            s.add(
                cube(0.017, 1), m @ T(k * 2.114, base - 0.588, 1.676) @ S(0.254, 1.111, 0.154), bone
            )
            if level == 0:
                # Deep metal gates follow the arch profile and sit inside the reveal.
                pos = m[:, 0, 3]
                ids = (
                    ((pos > 2.9) & (pos < 16.1))
                    | ((pos < -11.6) & (pos > -26.3))
                    | ((pos < -38.0) & (pos > -47.0))
                )
                gates = m[ids]
                if len(gates):
                    g = gates @ T(0.0, 0.0, -0.891)
                    s.add(cube(0), g @ T(x=k * 1.733, y=2.761) @ S(0.073, 5.531, 0.141), iron)
                    for y in (1.066, 3.376, 5.141):
                        s.add(cube(0), g @ T(y=y) @ S(4.31, 0.068, 0.084), iron)
                    if k == 1:
                        h = np.linspace(-1.967, 1.967, 31)
                        s.add(
                            drum(6, 0),
                            np.concatenate(
                                [g @ T(x, 0.0, 0.0) @ T(y=2.67) @ S(0.029, 5.362, 0.029) for x in h]
                            ),
                            iron,
                        )
        # Match the stepped last three arches of the restored western spur.
        stop = m[m[:, 0, 3].argmax()]
        for x, w, y0 in [(3.311, 0.789, 0.0), (3.47, 0.65, 1.77)]:
            s.add(
                cube(0.011, 1),
                stop @ T(x, y0 + (d - y0) * 0.5, -1.676) @ S(w, d - y0, 6.634),
                terracotta,
            )
        s.add(cube(0.013, 1), stop @ T(3.365, d * 0.5, 1.47) @ S(0.841, d, 0.491), giallo)
        s.add(
            drum(20, 0.03),
            stop @ T(3.234, (d - 2.116) * 0.5 + 0.84, 1.71) @ S(0.449, d - 2.168, 0.449),
            bone,
        )
        wedge = solid([(3.336, 0.0), (6.536, 0.0), (3.55, d - 1.41)], 4.738)
        s.add(wedge, stop @ T(z=-1.396), terracotta)
        for j in range(6):
            s.add(
                cube(0.013, 1),
                stop @ T(3.574, 1.317 + j * 1.644, -0.738) @ S(0.925, 0.117, 4.496),
                bone,
            )
        # Shadows of the deep semicylindrical vaults.
        s.add(arch(2.066, 2.17, 5.932, n=25), m @ T(0.0, base, -4.41), shell)
    else:
        t = m[m[:, 0, 3].argmax()]
        s.add(cube(0.04, 1), t @ T(3.416, 5.96, -1.61) @ S(0.563, 11.96, 6.533), terracotta)
        s.add(solid([(3.47, 0.0), (5.159, 0.0), (3.614, 11.41)], 4.7), t @ T(z=-1.421), terracotta)
        for x in (-2.093, 0.0, 2.093):
            s.add(cube(0.016, 1), m @ T(x, 9.247, 2.121) @ S(0.569, 0.236, 0.672), limestone)
            s.add(cube(0.044, 1), m @ T(x, 8.931, 1.973) @ X(-0.311) @ S(0.426, 0.567, 0.63), bone)
            s.add(cube(0.033, 1), m @ T(x, 9.473, 2.216) @ S(0.257, 0.182, 0.276), shell)
        # Raised attic cornice. Some field stones have been lost along the skyline.
        for x0, y, h, z, w, t0 in [
            (0.0, 11.844, 0.231, 2.127, 6.844, 0.342),
            (0.0, 10.433, 0.161, 1.924, 6.837, 0.421),
            (0.0, 11.13, 0.221, 2.044, 6.66, 0.214),
        ]:
            s.add(cube(0.011, 1), m @ T(0.0, y, z) @ S(w, h, t0), limestone)
    # Long alternating bands of patching vary by height, not by repeated UVs.
    a = np.arctan2(m[:, 0, 3] / 93.0, m[:, 2, 3] / 78.0)
    ids = (a > -0.041) & (a < 0.83)
    if np.any(ids):
        side = m[ids]
        s.add(cube(0), side @ T(3.284, d - 0.81, -0.466) @ S(0.897, 0.7, 3.972), bone)


def restoration(s, m, level):
    """Headers on the exposed edges of the buttress and broken inner wall."""
    h = (12.89, 11.61, 11.36, 12.14)[level]
    t = m[m[:, 0, 3].argmax()]
    if level < 3:
        # The return of the end pier buries the exposed end of the barrel vault.
        s.add(cube(0.004, 1), t @ T(3.022, h * 0.5, -4.41) @ S(1.71, h, 6.576), terracotta)
        s.add(solid([(3.668, 0.0), (5.763, 0.0), (3.668, h - 2.453)], 3.91), t @ T(z=-4.237), shell)
        a, b = v([6.536, 0.0, -1.396]), v([3.55, h - 1.41, -1.396])
        s.add(cube(0.012, 1), t @ bar(a, b, 0.129, 4.87), bone)
        a, b = v([6.679, 0.0, -1.396]), v([3.697, h - 1.374, -1.396])
        s.add(cube(0.004, 1), t @ bar(a, b, 0.139, 4.996), limestone)
        s.add(cube(0.008, 1), t @ T(x=3.538, y=h - 0.891, z=-2.611) @ S(0.737, 1.781, 7.44), bone)
        for j in range(13):
            f = (j + 0.37) / 13
            p = a + (b - a) * f
            s.add(cube(0.03, 1), t @ T(p) @ S(0.307, 0.084, 4.997), bone)
        s.add(cube(0.009, 1), t @ T(3.433, h - 0.216, -2.523) @ S(1.1, 0.471, 8.35), limestone)
    else:
        s.add(cube(0), t @ bar((5.159, 0.0, -1.421), (3.614, 11.41, -1.421), 0.29, 4.946), bone)
    # Pitting and hundreds of individual block edges end the rigid silhouette.
    angles = np.arctan2(m[:, 0, 3] / 93.0, m[:, 2, 3] / 78.0)
    near = m[(angles > -0.88) & (angles < 0.571)]
    rng = np.random.default_rng(4135 + level)
    if level == 3 and len(near):
        x = np.linspace(-3.166, 3.126, 12)
        clips = np.concatenate([near @ T(x0, h - 0.112, 0.0) for x0 in x])
        steps = rng.uniform(0.16, 0.76, len(clips))
        clips[:, 1, 3] += 0.073 + 0.423 * steps
        s.add(
            cube(0.009, 1),
            clips
            @ series(np.zeros((len(clips), 3)), np.c_[steps * 0 + 0.551, steps, steps * 0 + 3.614]),
            bone,
        )
    if len(near):
        cols = near @ T(x=3.223, z=1.739)
        for r in range(5):
            y = (r + 0.46) * 1.091
            s.add(rim(0.019, 16, 6), cols @ T(y=y + 1.04) @ S(0.504, 0.59, 0.504), bone)
