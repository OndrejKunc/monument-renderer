"""West side of the Brandenburg Gate. Four cast horses above twelve fluted columns."""

from oldworld import *
from arena import spectator
from edit import *

verde = mat("366266", 0.78, 0.53, 0, 0.7, 1)


@lru_cache(None)
def horse():
    import fast_simplification

    mesh = sculpture(99)
    p, f = fast_simplification.simplify(
        mesh.data[:, :3].copy(), mesh.indices.astype("i"), target_count=7840
    )
    return Shape(p, f).place(Y(-1.39) @ X(pi))


def quadriga(s):
    # The quadriga looks toward Pariser Platz. The first shot approaches from the Tiergarten.
    par = s.parent
    s.under(s.group(T(0, 20.56, 0) @ Y(pi)))
    center = s.parent
    a = ball(18, 10)
    for k, j in enumerate([-1.5, -0.5, 0.5, 1.5]):
        s.under(s.group(T(1.33 * j, 0.0, 0.26 if abs(j) < 1 else -0.05) @ Y(j * 0.079), center))
        s.add(a, T(0.0, 2.01, -0.12) @ X(-0.07) @ S(0.473, 0.65, 1.36), verde)
        s.add(a, T(0, 2.1, 0.71) @ S(0.48, 0.63, 0.513), verde)
        s.add(horse(), T(0.0, 2.979, 1.12) @ Y(0.106 * j) @ S(2.07), verde)
        s.pipe(
            [(0, 2.26, -1.0), (0.0, 2.12, -1.47), (0.02, 1.27, -1.58), (0.149, 0.31, -1.74)],
            [0.21, 0.17, 0.155, 0.029],
            verde,
        )
        for side in (-1, 1):
            down = side == (1 if k % 2 else -1)
            x = side * 0.28
            for z in (-1.0, 0.865):
                knee = z + (0.122 if z > 0 else -0.27)
                mid = (x, 1.14, knee)
                foot = (x, 0.061, knee - 0.132 if z > 0 else knee + 0.03)
                if z > 0 and not down:
                    mid = (x, 1.53, 1.56)
                    foot = (x, 0.78, 1.206)
                elif z < 0 and down:
                    mid = (x, 1.08, -1.44)
                    foot = (x, 0.043, -0.79)
                p = (x * 0.74, 2.0, z * 0.834)
                s.pipe(
                    [p, mid, mix(v(mid), v(foot), 0.77), foot], [0.244, 0.129, 0.072, 0.126], verde
                )
                s.add(a, T(foot) @ S(0.132, 0.137, 0.163), verde)
            s.pipe(
                [
                    (x * 1.6, 2.0, 1.4),
                    (x * 1.91, 1.681, 0.31),
                    (x * 2.0, 1.66, -1.11),
                    (-j * 1.33, 0.9, -2.95),
                ],
                0.029,
                verde,
                6,
            )
    s.under(center)
    s.box((0, 0.63, -2.19), (1.72, 0.44, 1.42), verde)
    for sign in (-1, 1):
        m = T(0.961 * sign, 0.68, -2.35) @ Z(pi / 2)
        s.add(rim(0.093, 36, 6), m @ S(0.625), verde)
        for k in range(6):
            s.add(drum(8, 0), m @ Y(k * pi / 6) @ X(pi / 2) @ S(0.04, 1.245, 0.04), verde)
    s.add(
        lathe(
            [
                (0.48, 0.76),
                (0.615, 0.96),
                (0.442, 1.51),
                (0.359, 1.99),
                (0.361, 2.3),
                (0.23, 2.65),
                (0.411, 2.99),
                (0.327, 3.126),
                (0.147, 3.32),
            ],
            24,
            12,
            0.111,
        ),
        T(0, 0, -2.08),
        verde,
    )
    s.add(a, T(0.0, 3.441, -2.0) @ S(0.222, 0.291, 0.264), verde)
    s.link((0.338, 3.0, -2.0), (0.654, 2.82, -1.2), 0.124, verde)
    s.link((-0.338, 3.0, -2.0), (-0.611, 3.446, -1.75), 0.112, verde)
    for sign in (-1, 1):
        for i in range(14):
            angle = 0.068 * i
            s.beam(
                (0.13 * sign, 2.96, -2.22),
                (
                    (1.77 - 0.117 * cos(angle * 2.7)) * sign * cos(angle * 0.929),
                    4.77 - 1.11 * angle - 0.705 * sin(angle * 1.8),
                    -2.27 - 1.13 * angle,
                ),
                0.145,
                0.081,
                verde,
            )
    s.cyl((-0.653, 2.914, -1.74), 0.063, 4.132, verde)
    s.hoop((-0.653, 4.925, -1.74), 0.406, 0.066, verde, X(pi / 2), 40)
    for m in [I, Z(pi / 2)]:
        s.box((-0.653, 4.925, -1.74), (0.114, 0.68, 0.104), verde, 0, m)
    for k in (-1, 1):
        s.beam((-0.653, 5.48, -1.74), (-0.653 + k * 0.527, 5.712, -1.74), 0.156, 0.171, verde)
    s.cyl((-0.653, 5.468, -1.74), 0.117, 0.43, verde)
    s.under(par)


def tor(s):
    # 65.5 m from wing to wing. Wider central carriageway.
    col = [-14.282, -9.061, -3.84, 3.84, 9.061, 14.282]
    row = v([T(a, 0, z) @ S(0.946, 1.36, 0.946) for a in col for z in (-4.362, 4.362)])
    doric(s, row)
    for i, x in enumerate(col):
        s.box((x, 7.36, 0), (0.86, 14.62, 8.369), lime, 0)
        for n in range(16):
            s.box((x, 0.836 * n + 0.21, 0), (0.91, 0.018, 8.47), chalk, 0)
        s.box((x, 1.05, 0), (1.24, 2.1, 8.2), cenotaph, 0.008)
        s.box((x, 13.4, 0), (1.354, 0.33, 8.6), chalk, 0.005)
    for y, h, w, d, finish in [
        (14.69, 0.67, 30.77, 10.96, lime),
        (15.07, 0.136, 30.98, 11.0, chalk),
        (15.65, 1.126, 30.48, 10.78, cenotaph),
        (16.255, 0.16, 31.074, 11.44, chalk),
        (16.494, 0.36, 31.314, 11.78, lime),
        (16.722, 0.17, 31.866, 11.91, chalk),
        (17.52, 1.57, 30.18, 10.54, lime),
        (18.39, 0.264, 30.52, 10.899, cornice),
        (18.641, 0.33, 30.773, 11.054, chalk),
        (18.925, 0.41, 28.643, 10.22, lime),
        (19.31, 0.53, 15.137, 10.12, lime),
        (19.621, 0.173, 15.37, 10.24, chalk),
        (20.0, 0.75, 11.044, 9.99, lime),
        (20.423, 0.244, 11.43, 10.058, chalk),
    ]:
        s.box((0, y, 0), (w, h, d), finish, 0.004)
    # Frieze and triglyphs. The recessed panels throw tiny shadows over a stone string course.
    for sign in (-1, 1):
        x = np.linspace(-14.35, 14.35, 17)
        m = series(np.c_[x, x * 0 + 15.647, x * 0 + sign * 5.438], 1)
        s.add(cube(0.013, 1), m @ S(0.553, 1.122, 0.18), lime)
        for j in [-1, 0, 1]:
            s.add(cube(0), m @ T(0.163 * j, 0.0, sign * 0.109) @ S(0.073, 1.102, 0.044), chalk)
        x = np.linspace(-14.65, 14.65, 74)
        m = series(np.c_[x, x * 0 + 17.51, x * 0 + sign * 5.262], 1)
        s.add(cube(0), m @ S(0.084, 1.33, 0.118), cenotaph)
        s.add(cube(0), m @ T(y=0.497) @ S(0.219, 0.36, 0.175), cornice)
        s.add(cube(0), m @ T(y=-1.42, z=0.259 * sign) @ S(0.249, 0.203, 0.24), lime)
        s.add(cube(0), m @ T(y=1.097, z=0.244 * sign) @ S(0.243, 0.284, 0.258), chalk)
        m = series(np.c_[x, x * 0 + 19.357, x * 0 + sign * 5.124], 1)
        s.add(cube(0), m[20:54] @ S(0.19, 0.317, 0.14), cenotaph)
    # The two lower colonnades step away on either side.
    for sign in [-1.0, 1.0]:
        xx = np.linspace(16.775, 31.71, 7) * sign
        doric(s, v([T(x, 0.15, 4.591) @ S(0.508, 0.763, 0.508) for x in xx]))
        s.box((24.237 * sign, 0.11, 0.0), (16.95, 0.22, 10.49), lime, 0.006)
        s.box((24.906 * sign, 4.16, -1.534), (15.61, 8.32, 7.16), cenotaph, 0.001)
        s.box((24.28 * sign, 8.866, 0), (16.969, 1.378, 10.61), lime, 0.004)
        for y in [8.276, 8.803, 9.581, 9.724]:
            s.box((24.27 * sign, y, 0), (17.16, 0.146, 10.937), chalk, 0.008)
        s.add(solid([(-8.57, 0), (8.57, 0), (0, 1.57)], 10.829), T(24.28 * sign, 9.792, 0), verde)
        for x in xx:
            s.box((x, 8.91, 5.36), (0.365, 0.91, 0.106), chalk, 0)
    quadriga(s)


def crowd(s, z0=-36, z1=-63, half=38, seed=72):
    rng = np.random.default_rng(seed)
    xx, zz = np.meshgrid(np.arange(-half, half, 0.713), np.arange(z1, z0, 0.746))
    keep = (zz < z0 - 2.6 - 0.633 * np.sin(xx * 2.7) + rng.normal(size=xx.shape) * 1.13) & (
        rng.random(xx.shape) < 0.831
    )
    xx = xx[keep]
    zz = zz[keep]
    n = len(xx)
    spots = np.c_[xx, np.zeros(n), zz] + rng.uniform(
        [-0.12, 0.0, -0.116], [0.12, 0.0, 0.117], (n, 3)
    )
    ids = rng.choice(5, n, p=[0.24, 0.029, 0.223, 0.326, 0.182])
    mats = v(
        [
            mat(x, 0.013, 0.77, 0, 0.273, 14)
            for x in (
                "665f59",
                "0f2239",
                "27252f",
                "3a3b46",
                "71523b",
                "777279",
                "4d1f24",
                "182b3d",
                "333030",
                "202134",
            )
        ]
    )[rng.integers(10, size=n)]
    mats[:, 8] = rng.uniform(0.0, tau, n)
    mats[:, 9] = rng.uniform(0.14, 1.161, n)
    ms = series(spots, rng.uniform(0.872, 1.077, n), rng.uniform(-1.15, 1.15, n))
    for j in range(5):
        s.add(spectator(j, True), ms[ids == j], mats[ids == j])
    return spots
