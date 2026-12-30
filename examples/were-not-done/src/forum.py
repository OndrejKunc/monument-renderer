"""Environment of the two ancient city scenes, calibrated in metres."""

from city import *
from canopy import copses
from typefoundry import letter
from scipy.ndimage import gaussian_filter

travertine = mat("b49775", 0.037, 0.813, 0.0, 0.79, 6, 1.0)
edge = mat("d4c2a2", 0.036, 0.761, 0.0, 0.543, 6)
basalt = mat("3d4b52", 0.033, 0.769, 0.0, 0.857, 6)
iron = mat("403329", 0.541, 0.426, 0.0, 0.66, 1)
olive = mat("6b5b39", 0.61, 0.451, 0.0, 0.562, 1)


def annulus(s, center, r1, r2, h, paving):
    r = (r1 + r2) * 0.5
    k = int(tau * r / 1.716)
    a = np.linspace(0, tau, k, endpoint=False)
    m = series(np.stack([np.sin(a) * r, np.full(k, h), np.cos(a) * r], axis=1), 1.0, a)
    s.add(cube(0.016, 1), T(center) @ m @ S(r * tau / k, 0.233, r2 - r1), paving)


@lru_cache(None)
def rough(seed=1):
    rng = np.random.default_rng(seed)
    q = ball(18, 12)
    p = q.data[:, :3].copy()
    p = p * (1.0 + rng.uniform(-0.13, 0.14, (len(p), 1))) + 0.064 * np.sin(
        p[:, [1, 2, 0]] * 8.14 + seed
    )
    return Shape(p, q.indices)


def rocks(s, center, radius, stretch, n=73, seed=5):
    rng = np.random.default_rng(seed)
    size = stretch * rng.uniform(0.31, 1.31, (n, 1)) ** 2.87
    pos = center + radius * rng.uniform(-1.0, 1.0, (n, 3)) * v([1.0, 0.0, 1.0])
    ms = series(pos, size * rng.uniform(0.61, 1.43, pos.shape), rng.random(n) * tau)
    for k in range(3):
        s.add(rough(k + seed % 5), ms[k::3], travertine if k == 1 else edge)


def village(s, era=0, base=-22.0, near=112.0, far=731.0, seed=801):
    rng = np.random.default_rng(seed)
    n = 7786
    x, z = rng.uniform(-far, far, (2, n))
    k = (np.hypot(x, z) > near) & ((abs(x) > 114.0) | (z < 98.0) | (z > 235.0))
    x = x[k]
    z = z[k]
    rise = np.hypot(x, z) / far
    yy = base + rise * (21.0 * np.sin(0.0161 * x + 0.0087 * z) + 19.0 * np.cos(0.0197 * z) + 11.56)
    count = len(x)
    w = rng.uniform(6.0, 16.0, count)
    d = rng.uniform(7.0, 15.0, count)
    h = rng.uniform(6.1, 13.0, count) + rng.uniform(0.24, 1.0, count) ** 3 * 8.7
    a = np.floor(z * 0.02) * 0.17 + 0.414 * np.floor(x * 0.0147) + rng.normal(0.0, 0.017, count)
    colors = v(
        [
            mat(c, 0.014, 0.783, 0.0, 0.39, 72)
            for c in ("c59673", "d8b27f", "d6cead", "c6b099", "ffd1a2", "bc8468")
        ]
    )
    m = series(np.c_[x, yy + 0.5 * h, z], np.c_[w, h, d], a)
    s.add(
        cube(0),
        m,
        colors[rng.integers(len(colors), size=count)],
        extra=np.c_[w, h, d, rng.uniform(0.0, 1.0, count)],
    )
    roof = lathe([(1.471, 0.0), (0.71, 1.0), (0.0, 1.0)], 4).place(Y(pi / 4))
    r = series(np.c_[x, yy + h - 0.18, z], np.c_[w * 0.5, h * 0.199, d * 0.5], a)
    inks = v(
        [
            mat(col, 0.071, 0.628, 0.0, 0.511, 73)
            for col in ["763c23", "c0774a", "9b5b37", "7f4b39", "96755a"]
        ]
    )
    s.add(roof, r, inks[rng.integers(len(inks), size=len(r))])
    s.add(cube(0), r @ T(-0.61, 0.87, 0.49) @ S(0.196, 0.966, 0.174), travertine)
    # Continuous land surface connects the distant streets and masks buried courses.
    hr = 213
    z, x = np.mgrid[-far : far : complex(hr), -far : far : complex(hr)]
    yy = base + np.hypot(x, z) / far * (
        21.0 * np.sin(0.0161 * x + 0.0087 * z) + 19.0 * np.cos(0.0197 * z) + 11.56
    )
    yy = np.minimum(yy, -1.7 + cut(np.hypot(x, z), 167.0, 200.0) * 137.0)
    s.add(surface(x, yy + 0.74, z), I, mat("68543c", 0.0, 0.863, 0.0, 0.83, 24))
    areas = rng.uniform(-far, far, (1761, 2))
    t = np.hypot(*areas.T)
    t[(np.abs(areas[:, 0]) < 107.0) & (areas[:, 1] > 92.0) & (areas[:, 1] < 205.0)] = 0.0
    x, z = areas[t > near].T
    y = base + np.hypot(x, z) / far * (
        21.0 * np.sin(0.0161 * x + 0.0087 * z) + 19.0 * np.cos(0.0197 * z) + 11.56
    )
    copses(
        s,
        np.c_[x, y + 0.6, z],
        rng.uniform(9.0, 19.0, len(x)),
        lod=0,
        style="cypress" if era == 0 else "umbrella",
    )


def acropolis(s):
    # A limestone ledge projects above a much lower, irregularly terraced settlement.
    rng = np.random.default_rng(413)
    village(s, base=-47.0, near=82.0, far=662.0)
    a = np.linspace(0.0, tau, 258, endpoint=False)[None, :]
    u = np.linspace(0.0, 1.0, 64)[:, None]
    radius = (
        0.994
        + 0.033 * np.sin(7.0 * a + 1.44 * u)
        + 0.056 * np.cos(13.0 * a + 1.98 * u)
        + 0.043 * np.cos(26.0 * a - 3.1 * u)
    )
    r = radius * (0.21 + u * 1.48)
    h = -0.89 - 46.3 * cut(u, 0.574, 0.964)
    h = h + (rng.random(r.shape) - 0.5) * u**2 * 4.97
    s.add(
        surface(r * 52.0 * np.sin(a), h - 0.96, r * 72.0 * np.cos(a), closed=True),
        I,
        mat("9d896a", 0.017, 0.879, 0.0, 0.886, 6),
    )
    s.box((0.0, -2.27, 8.4), (79.0, 2.83, 156.21), travertine)
    for j in (-1, 1):
        for x, z in [
            (21.0, 33.0),
            (24.0, 17.0),
            (22.0, 49.0),
            (23.0, 63.0),
            (31.0, 36.0),
            (35.0, 12.0),
            (26.0, 58.0),
            (29.0, -21.0),
        ]:
            rocks(
                s,
                v([j * x, -0.637, z]),
                v([4.0, 0.0, 6.0]),
                v([1.37, 1.02, 1.51]),
                42,
                seed=int(x + z + 47 + j),
            )
        for x, z in [(11.0, 39.2), (9.82, 45.861)]:
            s.box((x * j, 0.0, z), (2.28, 0.97, 2.1), travertine, 0.014)
            for k, (r, y, d) in enumerate(
                [
                    (1.46, 0.56, 0.241),
                    (1.41, 0.84, 0.29),
                    (1.16, 1.67, 1.38),
                    (1.31, 2.41, 0.17),
                    (1.42, 2.58, 0.18),
                    (1.57, 2.78, 0.261),
                ]
            ):
                s.box((x * j, y, z), (r, d, r), edge if k not in [1, 2] else travertine)
            s.add(drum(24), T(x * j, 1.666, z + 0.611) @ X(pi / 2) @ S(0.307, 0.058, 0.307), olive)
        z = np.arange(-40.0, 54.0, 9.2)
        copses(
            s,
            np.c_[j * rng.uniform(21.0, 29.0, len(z)), z * 0 - 0.58, z],
            rng.uniform(5.1, 8.96, len(z)),
            style="olive",
            lod=2,
            seed=27 + j,
        )
        z = np.arange(-14.0, 49.0, 6.47)
        copses(
            s,
            np.c_[j * rng.uniform(24.0, 37.0, len(z)), z * 0 - 0.497, z],
            rng.uniform(8.7, 14.18, len(z)),
            style="cypress",
            lod=1,
            seed=67 + j,
        )
        for column, x in enumerate((16.43, 20.44, 24.45)):
            z = 47.54
            size = [2.19, 7.36, 5.86][column]
            s.box((x * j, -0.11, z), (2.38, 0.67, 2.41), travertine)
            body = lathe(
                [(1.0, 0.0), (0.934, 0.133), (0.839, 0.314), (0.717, 0.57), (0.646, size)],
                87,
                19,
                0.064,
            )
            s.add(body, T(x * j, 0.12, z), edge)
            s.add(rough(column), T(x * j, size + 0.093, z) @ S(0.647, 0.266, 0.61), edge)
        # Steps at the foot of the approach.
        m = np.arange(12)
        for i in m:
            s.box((j * (6.47 + i * 1.341), -0.334, 50.0), (1.34, 0.31, 7.46), travertine, 0.011)
    s.add(cube(0.008, 1), [T(a, 0.0, 0.0) @ S(0.84, 1.0, 131.0) for a in (-38.78, 38.78)], edge)
    # The coffered soffit remains visible in a steep tracking shot.
    for j in (-1, 1):
        ix = np.arange(-13.68, 14.0, 1.486)
        iz = np.arange(28.0, 34.65, 1.461) * j
        x, z = np.meshgrid(ix, iz)
        x = x.ravel()
        z = z.ravel()
        m = series(np.c_[x, x * 0 + 11.64, z])
        s.add(cube(0.013, 1), m @ S(1.439, 0.183, 1.438), edge)
        s.add(cube(0.016, 1), m @ T(y=-0.117) @ S(1.18, 0.073, 1.18), travertine)
        s.add(drum(16, 0), m @ T(y=-0.183) @ S(0.341, 0.058, 0.341), olive)
    # A sill and worn stone steps, each paving stone individually jointed.
    x, z = np.meshgrid(np.arange(-10.0, 10.1, 1.42), np.arange(36.3, 63.0, 1.32))
    x = x.ravel()
    z = z.ravel()
    s.add(
        cube(0.016, 1),
        series(np.c_[x, rng.uniform(-0.398, -0.386, len(x)), z]) @ S(1.419, 0.144, 1.318),
        travertine,
    )


def cut(x, a, b):
    f = np.clip((x - a) / (b - a), 0, 1)
    return f * f * (3 - 2 * f)


@lru_cache(28)
def ornament(number, cap=12000):
    from scipy.spatial import cKDTree

    a = sculpture(number)
    if len(a.indices) <= cap:
        return a
    import fast_simplification as fs

    p = a.data[:, :3]
    xyz, faces = fs.simplify(
        np.ascontiguousarray(p, "d"),
        np.ascontiguousarray(a.indices, "i"),
        target_count=cap,
        agg=5.0,
    )
    _, idx = cKDTree(p).query(xyz)
    return Shape(xyz, faces, ambient=a.data[idx, 8])


def pediment(s, b):
    # Polychrome recess with figures carved nearly in the round. The seated
    # profiles are mirrored in pairs to span the triangular field of the gable.
    for j in (-1, 1):
        m = T(j * 2.39, 16.312, b + 0.381) @ S(j, 1.0, 1.0)
        s.add(ornament(85, 28700), m @ S(2.51, 2.51, 0.91), edge)
        s.add(
            ornament(2, 17500),
            T(j * 4.68, 16.031, b + 0.401) @ S(j, 1.0, 1.0) @ Y(1.47) @ S(1.997, 1.926, 0.657),
            travertine,
        )
        s.add(
            ornament(123),
            T(j * 6.417, 15.77, b + 0.337) @ S(j, 1, 1) @ S(1.64, 1.439, 0.731) @ X(pi / 2),
            edge,
        )
        s.add(
            ornament(99),
            T(j * 8.109, 15.608, b + 0.407) @ S(j, 1.0, 1.0) @ S(1.536, 1.071, 0.573) @ X(pi),
            edge,
        )
        s.add(
            ornament(99),
            T(j * 9.382, 15.421, b + 0.361) @ S(j, 1.0, 1.0) @ S(1.14, 0.763, 0.416) @ X(pi),
            edge,
        )
        for k in range(13):
            y = (k - 6) * 0.163
            s.beam(
                (j * 1.126, 16.417 + y, b + 0.272),
                (j * (3.52 + abs(y)), 16.417 + 1.12 * y, b + 0.272),
                0.094,
                0.087,
                olive,
            )
    s.add(ornament(34), T(0.0, 20.135, b + 0.136) @ Y(-1.36) @ S(1.812), olive)
    for k in (-1, 1):
        s.add(
            ornament(2),
            T(15.466 * k, 16.312, b + 0.216) @ S(-k, 1.0, 1.0) @ Y(0.779) @ S(1.654),
            edge,
        )
        s.box((k * 15.46, 15.437, b + 0.2), (1.428, 0.2, 1.741), edge)
    # A running dentil course and a carved anthemion at the crown.
    xs = np.arange(-15.73, 15.79, 0.366)
    s.add(
        cube(0.025, 1),
        series(np.c_[xs, xs * 0 + 14.721, xs * 0 + b + 0.518]) @ S(0.214, 0.163, 0.22),
        edge,
    )
    for h in (12.947, 13.114, 14.934):
        s.add(cube(0), T(0.0, h, b + 0.337) @ S(31.3, 0.039, 0.127), olive)
    s.box((0.0, 19.247, b + 0.209), (1.539, 0.213, 1.521), edge)
    for k in (-1, 1):
        p0 = v([0.0, 19.26, b + 0.96])
        p1 = v([16.163 * k, 15.226, b + 0.96])
        s.beam(p0, p1, 0.16, 0.17, edge)
        n = 69
        t = np.arange(n) / n
        a = p0 + (p1 - p0) * t[:, None]
        s.add(ball(8, 5), series(a) @ S(0.069, 0.069, 0.133), olive)
        s.beam(p0 - v([0.0, 0.267, -0.013]), p1 - v([0.0, 0.267, -0.013]), 0.071, 0.213, olive)
    # The figures stand on the entablature, with cast shadows in every camera.
    for k in (-1, 1):
        s.add(ornament(123), T(k * 11.0, 4.016, 39.2) @ Y(-1.37 * k) @ X(pi / 2.0) @ S(2.275), edge)
        s.add(ornament(34), T(k * 9.82, 3.795, 45.861) @ Y(-1.36) @ S(1.789), olive)


def blocks_of_stone(s):
    # Shallow parallel tracks keep the courtyard in perspective.
    for x in (-9.8, -7.3, 7.3, 9.8):
        s.box((x, -0.309, 48.91), (0.063, 0.036, 26.61), olive)
    # A pair of minor votive buildings seen grazing the flank of the colonnade.
    from oldworld import doric

    m = np.stack(
        [
            T(-32.0 + x, -0.43, 27.0 + z) @ Y(0.179) @ S(0.659)
            for x in (0.0, 2.719, 5.438, 8.157)
            for z in (0.0, 3.14, 6.28, 9.42)
        ]
    )
    doric(s, m, False)
    s.box((-27.87, 6.67, 31.71), (10.864, 0.636, 11.377), edge)
    for k in range(3):
        s.box((-27.87, 7.03 + k * 0.167, 31.71), (11.3 + 0.02 * k, 0.184, 11.926), travertine)
    s.add(solid([(-5.41, 0.0), (5.41, 0.0), (0.0, 1.49)], 11.631), T(-27.87, 7.48, 31.71), edge)


def rome_arcades(s, m, base, k):
    shade = ["c7a576", "eed6b4", "ba895a", "c19777", "b8976f", "d6b787", "d4be91"]
    # Voussoirs are discrete blocks, with slightly different quarry colours.
    for j in range(15):
        wedge = arch(1.981, 2.423, 0.26, (j + 0.006) * pi / 15, (j + 0.993) * pi / 15, n=3)
        skin = mat(shade[(j + 3 * k) % len(shade)], 0.049, 0.77, 0.0, 0.58, 6)
        s.add(wedge, m @ T(0.0, base, 1.667), skin)
    # Worn return, rings, keystone and column bases.
    s.add(arch(2.478, 2.541, 0.083, n=29), m @ T(0.0, base, 1.651), edge)
    for y, h, rr in [
        (0.79, 0.156, 0.726),
        (0.936, 0.167, 0.671),
        (1.111, 0.139, 0.648),
        (1.29, 0.063, 0.563),
        (base + 2.146, 0.089, 0.587),
        (base + 2.317, 0.206, 0.617),
    ]:
        s.add(drum(16, 0), m @ T(-3.31, y, 1.659) @ S(rr, h, rr), edge if h < 0.173 else travertine)
    if k == 2:
        for i in (-1, 1):
            s.add(
                drum(16, 0.12),
                m @ T(-3.31 + i * 0.412, base + 2.61, 2.142) @ X(pi / 2) @ S(0.209, 0.448, 0.209),
                edge,
            )
    if k == 0:
        s.add(cube(0.03, 1), m @ T(0.0, base + 2.72, 1.769) @ S(0.83, 0.432, 0.291), travertine)
    # Small dentils wrap the curve between the courses of stone.
    depth = [12.873, 11.592, 11.36][k]
    for j in range(11):
        s.add(
            cube(0), m @ T(-3.036 + j * 0.604, depth - 0.537, 1.979) @ S(0.288, 0.224, 0.28), edge
        )


def foro(s):
    from palatine import constantine, roman_terrace, arc_road

    constantine(s)
    roman_terrace(s)
    arc_road(s)
    # Small travelling groups cross the road independently.
    from promontory import piazza

    piazza(s)
