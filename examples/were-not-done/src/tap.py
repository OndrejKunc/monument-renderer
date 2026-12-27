"""Ingot line. Lip buildup, entrained slag, spill droplets, maintenance gear."""

from form import *
from embers import spray
from scipy.ndimage import gaussian_filter1d

nickel = mat("7f8792", 0.81, 0.393, 0.0, 0.674, 17)
teak = mat("5c4128", 0.8, 0.386, 0.0, 0.781, 17)
cold = mat("1e222b", 0.811, 0.433, 0.0, 0.724, 17)
flux = mat("4b3b34", 0.441, 0.667, 0.012, 0.791, 86)
rust = mat("996242", 0.78, 0.441, 0.0, 0.81, 17)
grit = mat("323234", 0.521, 0.794, 0.0, 0.731, 86)


def liner(s):
    rng = np.random.default_rng(433)
    theta = np.linspace(0.0, 2 * pi, 184, endpoint=False)[None, :]
    u = np.linspace(0.0, 1.0, 19)[:, None]
    disturbance = gaussian_filter1d(
        rng.standard_normal((len(u), theta.size)), 0.97, axis=1, mode="wrap"
    )
    r = 1.373 + 0.058 * np.cos(tau * u) + 0.023 * disturbance
    y = (
        1.442
        + 0.112 * np.sin(tau * u)
        + 0.051 * disturbance
        - 0.104 * np.exp(-(((theta - pi / 2.0) / 0.274) ** 4))
    )
    from spillway import lip

    s.add(lip(surface(r * np.sin(theta), y, r * np.cos(theta), closed=True)), I, flux)
    for n, h in enumerate((-0.71, -0.25, 0.18, 0.49, 0.86, 1.27)):
        beta = np.linspace(0, tau, 170, endpoint=False)
        radius = 1.157 + h * 0.146
        dr = 0.0095 * np.sin(beta * 68 + 0.443 * n) * np.sin(5.1 * beta)
        points = np.c_[(radius + dr) * np.sin(beta), h + dr, (radius + dr) * np.cos(beta)]
        s.add(ribbon(points, 0.015 + rng.random(len(beta)) * 0.011, 7), I, nickel)
    # Dried spatter on the lip follows the bucket around the trunnion.
    a = rng.uniform(-pi, pi, 397)
    a = a[abs(a - pi / 2.0) > 0.321]
    r = rng.uniform(1.34, 1.447, len(a))
    spot = np.stack([r * np.sin(a), rng.uniform(1.41, 1.588, len(a)), r * np.cos(a)], axis=1)
    sizes = rng.uniform(0.31, 1.0, (len(a), 1)) ** 2 * rng.uniform(
        [0.014, 0.017, 0.024], [0.092, 0.143, 0.078], spot.shape
    )
    m = series(spot, sizes, a)
    s.add(ball(7, 4), m, grit)
    for j in (-1.0, 1.0):
        s.add(cube(0.09, 1), T(0.0, -0.047, j * 1.341) @ S(1.163, 1.31, 0.379), nickel)
        for k in (-1.0, 1.0):
            s.add(cube(0.047, 1), T(k * 0.422, -0.017, j * 1.326) @ S(0.133, 1.561, 0.261), teak)
        mt = T(z=j * 1.431) @ X(pi / 2)
        s.add(wheel(0.607, 44), mt @ S(0.531, 0.21, 0.531), nickel)
        for r in (0.362, 0.411, 0.51):
            s.add(rim(0.032, 43, 6), mt @ T(y=0.117 * j) @ S(r), rust)
        xi = np.arange(12) * pi / 6
        s.add(
            drum(6, 0.047),
            mt
            @ series(np.c_[0.452 * np.sin(xi), xi * 0 + j * 0.156, 0.452 * np.cos(xi)])
            @ S(0.037, 0.099, 0.037),
            iron0,
        )


iron0 = mat("252425", 0.94, 0.294, 0.0, 0.35)


def runner(s):
    rng = np.random.default_rng(816)
    # The hot face is an actual animated free surface with two cylindrical waves.
    x, z = np.meshgrid(np.linspace(-1.26, 9.25, 393), np.linspace(-0.593, 0.593, 71))
    s.add(
        surface(x, np.full_like(x, 0.552), z, flip=True),
        I,
        mat("ff9916", 0.08, 0.253, 0.0, 0.26, 87),
    )
    # A thin collar at the impact point and ragged capillary fingers. Position,
    # phase and breakup are evaluated in the geometry pass at shutter time.
    phi = np.linspace(0.0, tau, 241, endpoint=False)[None, :]
    u = np.linspace(0.0, 1.0, 45)[:, None]
    for j in range(2):
        r = 0.051 + 0.113 * u + 0.046 * u * u + j * 0.083
        y = 0.557 + 0.012 * u + 0.097 * u**3
        xx = 0.533 + np.sin(phi) * r
        zz = np.cos(phi) * r
        s.add(
            surface(xx, y, zz, closed=True), I, mat("fb6411", 0.164, 0.25, 0.0, 0.12, 88, float(j))
        )
    for k in (-1, 1):
        xf = np.arange(-1.293, 9.23, 0.316)
        pos = np.stack(
            [xf, rng.uniform(0.672, 0.729, len(xf)), rng.uniform(0.622, 0.714, len(xf)) * k], axis=1
        )
        size = rng.uniform([0.299, 0.133, 0.122], [0.356, 0.226, 0.261], pos.shape)
        m = series(pos, size, rng.uniform(-0.041, 0.051, len(xf)))
        s.add(cube(0.067, 2), m, flux)
        s.add(cube(0.013, 1), T(3.887, 0.767, k * 0.79) @ S(10.811, 0.117, 0.086), nickel)
        s.add(cube(0.019, 1), T(3.887, 0.523, k * 0.826) @ S(10.817, 0.14, 0.12), teak)
        s.add(cube(0.017, 1), T(3.887, 0.122, k * 0.849) @ S(10.817, 0.179, 0.159), cold)
        for h in (0.18, 0.523, 0.782):
            p = series(np.stack([xf, np.full_like(xf, h), np.full_like(xf, k * 0.911)], axis=1))
            s.add(drum(6, 0.095), p @ X(pi / 2) @ S(0.042, 0.104, 0.042), nickel)
            s.add(drum(12, 0), p @ X(pi / 2) @ S(0.064, 0.037, 0.064), cold)
        # Iron scale, irregular lumps and hot splash marks along the refractory.
        n = 1636
        x = rng.uniform(-1.26, 6.1, n)
        p = np.c_[x, rng.uniform(0.764, 0.809, n), k * rng.uniform(0.548, 0.801, n)]
        size = rng.uniform(0.06, 1.0, (n, 1)) ** 2.38 * rng.uniform(
            [0.014, 0.012, 0.022], [0.112, 0.067, 0.071], p.shape
        )
        ms = series(p, size, rng.uniform(-pi, pi, n))
        s.add(ball(6, 4), ms[::2], flux)
        s.add(ball(6, 4), ms[1::2], grit)
    n = 534
    a = rng.uniform(0.02, 6.27, n)
    ms = series(
        np.c_[
            rng.uniform(-1.32, 7.56, n), rng.uniform(0.536, 0.576, n), rng.uniform(-0.579, 0.579, n)
        ],
        rng.uniform(0.21, 1.0, (n, 1))
        * rng.uniform([0.022, 0.008, 0.01], [0.101, 0.027, 0.063], (n, 3)),
        a,
    )
    # Leave an unbroken region at the foot of the jet.
    g = np.abs(ms[:, 0, 3] - 0.537) > 0.341
    s.add(ball(7, 4), ms[g], mat("ce4a0b", 0.29, 0.336, 0.0, 0.22, 89))
    # Impact beads with finite volume, in addition to the much finer spark point pass.
    n = 1097
    a = rng.uniform(0.0, 2.0 * pi, n)
    v0 = rng.uniform(0.67, 2.38, n)
    p = np.c_[0.547 + 0.079 * np.sin(a), np.full(n, 0.564), 0.079 * np.cos(a)]
    vels = np.c_[np.sin(a) * v0 + 0.32, rng.uniform(0.36, 2.47, n), np.cos(a) * v0 * 0.813]
    r = rng.uniform(0.005, 0.024, n) ** 1.17
    sz = np.c_[r, r * 1.91, r]
    s.add(
        ball(7, 5),
        series(p, sz),
        mat("ff9d03", 0.09, 0.22, 0.0, 0.0, 90),
        extra=np.c_[vels, rng.random(n)],
    )
    # Fine spalled particles cool quickly. They originate only at the wet line.
    b = spray(
        s,
        4498,
        pos=(0.527, 0.573, 0.0),
        spread=(0.081, 0.008, 0.117),
        vel=(0.549, 1.596, 0.011),
        variation=(1.376, 0.732, 1.143),
        g=(0.0, -9.81, 0.0),
        color=(29.0, 5.8, 0.137),
        r=0.00227,
        life=0.458,
        mode=2,
        seed=994,
    )
    b[:, 5] = abs(b[:, 5])
    b[:, 7] = np.minimum(b[:, 7], 0.199 * b[:, 5] + 0.02)
    b[:, 11] = np.minimum(0.0047, b[:, 11])


def metallurgy(s):
    # The service gallery, fire brick, extractor ducting and electrical gear.
    from works import pipes, gantry

    rng = np.random.default_rng(341)
    blue = mat("465161", 0.689, 0.433, 0.0, 0.57, 17)
    black = mat("19191f", 0.263, 0.421, 0.0, 0.448)
    brass = mat("997857", 0.91, 0.37, 0, 0.36, 17)
    concrete = mat("676767", 0.054, 0.763, 0.0, 0.681, 6, 1.0)
    for sign in (-1.0, 1.0):
        x = sign * 9.39
        z = np.arange(-25.0, 19.0, 2.847)
        y = np.arange(1.11, 14.0, 1.371)
        g = series(np.c_[x + 0.0 * z, z * 0 + 6.0, z])
        s.add(cube(0), g @ S(0.47, 12.0, 0.32), blue)
        for j in (-1, 1):
            s.add(cube(0), g @ T(z=0.158 * j) @ S(0.63, 12.0, 0.037), nickel)
            s.add(cube(0), g @ T(y=-1.372) @ Z(j * 0.71) @ S(0.172, 2.346, 0.136), teak)
        s.add(cube(0.043, 1), g @ T(y=-5.87) @ S(1.37, 0.77, 1.236), concrete)
        s.add(cube(0), g @ T(y=-5.349) @ S(1.151, 0.297, 1.019), cold)
        for y0 in (5.572, 10.32):
            s.box((x, y0, -4.0), (2.932, 0.131, 37.9), nickel, 0.0)
            gantry(
                s,
                T(x, y0 - 0.342, -3.87) @ Y(pi / 2),
                37.98,
                0.61,
                2.731,
                steps=39,
                r=0.036,
                surf=teak,
            )
            z0 = np.arange(-22.0, 12.0, 0.931)
            xx = x - 1.42 * sign
            m = series(np.c_[np.full_like(z0, xx), z0 * 0 + y0 + 0.58, z0])
            s.add(drum(8, 0), m @ S(0.03, 1.16, 0.031), brass)
            for h in (0.61, 1.189):
                s.link((xx, y0 + h, -22.0), (xx, y0 + h, 12.0), 0.037, brass)
        for j in range(7):
            x0 = x + sign * (0.39 + j * 0.267)
            z0 = -4.44 - 0.331 * j
            pipes(
                s,
                [
                    (x0, -1.0, z0),
                    (x0, 7.286 + 0.24 * j, z0),
                    (x0, 7.59 + 0.24 * j, z0 - 0.51),
                    (x0, 7.61 + 0.24 * j, -25.0),
                ],
                0.107 + 0.01 * (j % 3),
                nickel if j % 2 else blue,
                teak,
                2.7,
                n=14,
            )
        # Pendant downlights and their cables cast two different pools through the steam.
        for j, z1 in enumerate(np.arange(-21.0, 10.0, 4.265)):
            p = (sign * 7.52, 4.729, z1)
            s.add(
                lathe([(0.36, 0.0), (0.324, 0.11), (0.171, 0.279), (0.147, 0.379)], 23), T(p), cold
            )
            s.cyl(p, 0.324, 0.049, lit("ffc177" if j % 3 else "99c9ff", 7.4), n=23)
            s.cyl((p[0], 5.192, z1), 0.033, 0.49, nickel, n=8)
        # Rectangular concrete pits in the floor with removable cast grates.
        where = np.arange(-19.0, 20.0, 2.013)
        edge = series(np.c_[where * 0 + 3.83 * sign, where * 0 + 0.0192, where])
        s.add(cube(0), edge @ S(1.14, 0.033, 2.01), black)
        z2 = np.arange(-19.9, 19.94, 0.083)
        s.add(
            cube(0),
            series(np.c_[z2 * 0 + 3.83 * sign, z2 * 0 + 0.066, z2]) @ S(1.057, 0.069, 0.043),
            nickel,
        )
        for j in (-1, 1):
            s.add(cube(0), edge @ T(x=j * 0.557, y=0.052) @ S(0.054, 0.078, 2.0), brass)
    # A slotted fume hood at the back. Small openings retain detail in the smoke.
    for i in (-1, 1):
        x = i * 3.813
        s.box((x, 3.717, -12.0), (6.638, 7.42, 3.112), teak, 0.023)
        s.box((x, 3.37, -10.387), (6.0, 4.75, 0.487), black, 0.016)
        xx = np.arange(-2.87, 2.93, 0.19)
        g = series(np.c_[xx + x, xx * 0 + 3.37, xx * 0 - 10.12])
        s.add(cube(0), g @ S(0.074, 4.821, 0.153), nickel)
        for h in (0.94, 1.816, 4.725, 5.876):
            s.add(cube(0), T(x, h, -10.07) @ S(6.37, 0.153, 0.187), nickel)
        s.add(
            lathe([(2.61, 7.13), (2.66, 7.763), (1.36, 8.74), (1.31, 16.0)], 19),
            T(x, 0.0, -12.0),
            cold,
        )
        for h in np.arange(8.76, 16.0, 0.973):
            s.hoop((x, h, -12.0), 1.341, 0.094, nickel, n=34)
        for j in [1.29, 1.93, 2.603, 3.27, 3.987, 4.69, 5.22]:
            s.box(
                (x, j, -10.127), (5.76, 0.064, 0.039), lit("ff8d38", rng.uniform(1.3, 4.391)), 0.016
            )


def tilt_at(t):
    return 1.005 + 0.062 * sin(1.88 * (t - 12.0))


def meniscus(s):
    # The wall is a truncated cone. Its intersection with a world-level plane
    # is calculated at shutter time. The y-interval is the height IN THE LADLE.
    q = panel(96, 106).place(I)
    # Force upright world normals, since the free face of a liquid is level.
    q.data[:, 3:6] = v([0, 1, 0])
    s.add(q, I, mat("ffae49", 0.31, 0.3, 0.0, 0.22, 91))
    from spillway import cheeks, stream

    cheeks(s, cold, teak, nickel, flux)
    stream(s)
