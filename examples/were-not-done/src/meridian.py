"""A square-rigger under way. The compass and wheel are mounted on the quarterdeck."""

from ocean import *
from typefoundry import incise
import nordmaritime
import nordrig
import nordwash

lapis = mat("172e43", 0.126, 0.651, 0, 0.243, 113)
sheath = mat("714629", 0.78, 0.41, 0, 0.68)
cord = mat("291e14", 0.064, 0.69, 0, 0.34)
bone = mat("bf9053", 0.063, 0.653, 0, 0.12, 113)
cane = mat("643e26", 0.073, 0.508, 0, 0.179, 112)
heart = mat("543523", 0.061, 0.561, 0, 0.121, 112, 2)
gilt = mat("c49955", 0.853, 0.286, 0, 0.131, 112, 3)


def rose(s):
    """Mechanically turned bronze boss. Ivory and bronze halves in a blued field."""
    ink = mat("061524", 0.553, 0.384, 0.0, 0.191)
    ivory = mat("efcf8b", 0.17, 0.341, 0.017, 0.106)
    copper = mat("b77132", 0.751, 0.317, 0.011, 0.197, 112, 3)
    hub = lathe(
        [
            (0.0, 0.0),
            (0.188, 0.0),
            (0.204, 0.013),
            (0.206, 0.028),
            (0.196, 0.061),
            (0.183, 0.07),
            (0.178, 0.084),
            (0.174, 0.089),
            (0.148, 0.089),
            (0.14, 0.08),
            (0.0, 0.08),
        ],
        128,
    )
    s.add(hub, T(z=-0.414) @ X(-pi / 2), gilt)
    s.cyl((0.0, 0.0, -0.496), 0.155, 0.017, ink, X(pi / 2), 128, 0.073)
    for r, t, z, hue in (
        (0.202, 0.003, -0.463, copper),
        (0.187, 0.004, -0.48, gilt),
        (0.166, 0.002, -0.503, copper),
        (0.151, 0.003, -0.504, gilt),
        (0.143, 0.0014, -0.505, copper),
        (0.111, 0.001, -0.505, gilt),
        (0.054, 0.0013, -0.505, gilt),
    ):
        s.hoop((0.0, 0.0, z), r, t, hue, X(pi / 2), n=112)
    ticks = [
        T(z=-0.505)
        @ Z(tau * j / 96.0)
        @ T(y=0.139)
        @ S(0.003 if j % 3 == 0 else 0.0012, 0.012 if j % 3 == 0 else 0.006, 0.002)
        for j in range(96)
        if j % 24 not in (0, 1, 2, 22, 23)
    ]
    s.add(cube(0), ticks, gilt)
    for j, key in enumerate("NESW"):
        x, y = -sin(j * pi / 2.0) * 0.128, cos(j * pi / 2.0) * 0.128
        incise(
            s,
            key,
            (x, y, -0.507),
            (0.026, 0.019, 0.017, 0.029)[j],
            0.004,
            ivory,
            weight=760,
            rot=Y(pi),
        )
    for k in range(16):
        m = T(z=-0.509 + (k % 2) * 0.003) @ Z(tau * k / 16)
        direct = k % 4 == 0
        h = 0.109 if direct else 0.088 if k % 2 == 0 else 0.071
        b = 0.027 if direct else 0.017 if k % 2 == 0 else 0.011
        # The two faces of every point receive the key from different directions.
        for sign in (-1, 1):
            patch = solid([(0.0, 0.0), (0.0, h), (sign * b, 0.029)], 0.003)
            s.add(patch, m @ Y(sign * 0.089), ivory if sign > 0 else copper)
    for radius, z, depth, hue in (
        (0.022, -0.516, 0.014, gilt),
        (0.016, -0.525, 0.007, ink),
        (0.011, -0.527, 0.007, brasswork),
    ):
        s.cyl((0.0, 0.0, z), radius, depth, hue, X(pi / 2.0), 36, 0.187)
    s.add(ball(18, 9), T(z=-0.531) @ S(0.008, 0.008, 0.004), gilt)


def bindings(s):
    # The king spoke can be recognised by touch in the dark.
    cord = mat("bd955e", 0.0, 0.636, 0.0, 0.287)
    for start, end, radius in ((0.477, 0.652, 0.057), (1.095, 1.168, 0.064)):
        turns = (end - start) / 0.011
        a = np.linspace(0.0, tau * turns, int(24 * turns) + 1)
        y = mix(start, end, a / a[-1])
        rr = radius - 0.069 * (y - start)
        for strand in range(3):
            phi = 0.967 * a + strand * tau / 3.0
            radius1 = rr + 0.003 * np.cos(phi)
            s.pipe(
                np.c_[radius1 * np.cos(a), y + 0.003 * np.sin(phi), -0.315 + radius1 * np.sin(a)],
                0.0034,
                cord,
                6,
            )
        for y in (start - 0.007, end + 0.007):
            s.hoop((0.0, y, -0.315), radius - 0.069 * (y - start), 0.006, cord, n=28)


def helm(s):
    parent = s.parent
    s.under(s.group(T(0, 7.57, -15.58)))
    for k in (-1, 1):
        s.cyl((0.0, -0.714, 0.109 + 0.16 * k), 0.11, 1.517, walnut)
    s.box((0.0, -1.311, -0.111), (0.616, 0.231, 0.94), oak)
    s.box((0.0, -0.742, 0.023), (0.458, 1.561, 0.299), walnut)
    s.cyl((0.0, 0.0, -0.18), 0.186, 0.622, gilt, X(pi / 2), n=48)
    wheel_root = s.group(lambda c: Z(0.037 + 0.088 * sin(2.731 * c.t + 0.9)))
    s.under(wheel_root)
    for rr, w, d, z, m in [
        (1.029, 0.146, 0.119, -0.314, heart),
        (0.89, 0.018, 0.129, -0.314, gilt),
        (1.001, 0.023, 0.133, -0.314, gilt),
        (0.866, 0.027, 0.064, -0.292, brasswork),
        (0.271, 0.091, 0.156, -0.317, cane),
        (0.24, 0.062, 0.197, -0.32, gilt),
    ]:
        s.add(wheel(1.0 - w / rr, 160), T(z=z) @ X(pi / 2) @ S(rr, d, rr), m)
    s.cyl((0.0, 0.0, -0.303), 0.207, 0.218, walnut, X(pi / 2), 86, 0.024)
    for radius, z, width, hue in (
        (0.901, -0.375, 0.0033, gilt),
        (0.979, -0.375, 0.0033, gilt),
        (0.998, -0.366, 0.011, gilt),
        (0.887, -0.362, 0.018, cane),
        (1.019, -0.361, 0.013, cane),
        (0.248, -0.404, 0.011, gilt),
    ):
        s.hoop((0.0, 0.0, z), radius, width, hue, X(pi / 2), n=144)
    rose(s)
    bindings(s)
    for j in range(12):
        m = Z(j * pi / 6) @ T(z=-0.315)
        s.add(
            lathe(
                [
                    (0.068, 0.237),
                    (0.073, 0.29),
                    (0.076, 0.302),
                    (0.048, 0.326),
                    (0.055, 0.34),
                    (0.061, 0.381),
                    (0.057, 0.499),
                    (0.037, 0.773),
                    (0.054, 0.822),
                    (0.063, 0.836),
                    (0.053, 0.864),
                    (0.061, 0.91),
                    (0.061, 1.05),
                    (0.068, 1.062),
                    (0.057, 1.076),
                    (0.061, 1.157),
                    (0.054, 1.219),
                    (0.027, 1.246),
                    (0, 1.251),
                ],
                32,
            ),
            m,
            cane,
            extra=(0.143 * j, 0.0, 0.0, 0.0),
        )
        for t in (0.331, 0.819, 1.062, 1.081):
            s.add(drum(20, 0.091), m @ T(y=t) @ S(0.073, 0.024, 0.073), gilt)
    rivets(s, T(z=-0.378), 0.941, 36, 0.023, gilt)
    rivets(s, T(z=-0.419), 0.218, 16, 0.016, gold)
    seats = [
        T(z=-0.374) @ Z(tau * j / 36.0) @ T(y=0.941) @ X(pi / 2.0) @ S(0.031, 0.01, 0.031)
        for j in range(36)
    ]
    s.add(drum(24, 0.0), seats, cord)
    s.add(wheel(0.799, 28), v(seats) @ S(0.929, 1.31, 0.929), brasswork)
    s.under(parent)


def hull(s, detail):
    z = np.linspace(-1.0, 1.0, 152)
    width, top = nordrig.hull_face(z * 23.58)
    for side in (-1.0, 1.0):

        def strake(h):
            return np.c_[
                side * width * np.sin(0.438 + 0.81 * h) ** 0.732,
                -3.93 + (3.93 + top) * h,
                z * 23.58,
            ]

        for j in range(21):
            p = strake(j / 21.0)
            q = strake((j + 1) / 21.0)
            skin = sheath if j <= 7 else lapis if j < 17 else walnut
            if j in (15, 16, 17, 18):
                skin = bone
            s.add(surface(*np.stack([p, q]).transpose(2, 0, 1), flip=side > 0), I, skin)
            if j in (12, 14, 15, 16, 18, 19, 20):
                s.pipe(
                    q + v([0.027 * side, 0.0, 0.0]),
                    0.071 if j < 19 else 0.128,
                    gilt if j in (15, 18, 20) else cord,
                    8,
                )
        p = strake(1.0)
        s.add(
            surface(
                np.stack([p[:, 0] * 0, p[:, 0]]),
                np.stack([p[:, 1] - 0.46, p[:, 1] - 0.46]),
                np.stack([p[:, 2], p[:, 2]]),
            ),
            I,
            oak,
        )
        z1 = np.linspace(-19.42, 19.42, 56)
        xx = np.interp(z1, p[:, 2], p[:, 0])
        yy = np.interp(z1, p[:, 2], p[:, 1])
        pts = np.c_[xx, yy, z1]
        s.link(pts, pts + v([0.0, 0.72, 0.0]), 0.048, walnut, 8)
        for y in (0.31, 0.71):
            s.pipe(pts + v([0, y, 0]), 0.047, brasswork, 8)
        nordrig.flank(s, np.linspace(-17.828, 17.716, 15), side, detail)
        if detail:
            # Heads of copper fastenings and pinrails along the gunwale.
            for j in (13, 15, 18, 20):
                station = strake(j / 21.0)[::2] + v([side * 0.031, 0.0, 0.0])
                s.add(ball(7, 4), series(station, 0.027), brasswork)
            for x1 in (-14.724, -2.613, 10.33):
                rail = pts[np.argmin(abs(z1 - x1))]
                s.add(cube(0.012, 1), T(rail) @ T(0.0, 0.109, 0.0) @ S(0.327, 0.181, 2.786), oak)
                for k in range(11):
                    s.cyl(rail + v([0.0, 0.307, -1.226 + k * 0.24]), 0.033, 0.381, cane, n=7, b=0.0)
    s.link((0.0, -0.726, 23.529), (0.0, 7.18, 23.58), 0.193, walnut)
    nordrig.bow_gear(s, detail)
    s.box((0.0, 5.8, -15.34), (6.042, 0.617, 7.51), walnut, 0.006)
    if detail:
        for j in range(-10, 11):
            planks = ("60462e", "5a3c25", "705139", "67503a", "59432e", "684936")
            paint = mat(planks[(7 * j + 3) % 6], 0.027, 0.612, 0.0, 0.132, 112, 1)
            s.add(
                cube(0.017),
                T(j * 0.292, 6.17, -15.34) @ S(0.287, 0.17, 7.51),
                paint,
                extra=(0.271 * j, 0.0, 0.0, 0.0),
            )
        pl = [
            T(j * 0.292 + k * 0.092, 6.253, -18.96 + 1.236 * l) @ S(0.011, 0.005, 0.011)
            for j in range(-10, 11)
            for k in (-1, 1)
            for l in range(7)
        ]
        s.add(drum(9, 0.0), pl, cord)
    for k in (-1, 1):
        s.box((k * 3.0, 6.25, -15.34), (0.13, 1.03, 7.6), lapis)
        for y in [6.83, 6.53]:
            s.box((k * 3.0, y, -15.34), (0.144, 0.076, 7.74), brasswork)
        zz = np.linspace(-19.0, -11.82, 14)
        ms = series(np.c_[zz * 0.0 + 3 * k, zz * 0 + 6.986, zz], 1)
        s.add(drum(14, 0), ms @ S(0.049, 0.339, 0.049), walnut)
        s.box((k * 3.0, 7.14, -15.34), (0.15, 0.096, 7.74), cane)


def ship(s, phase, detail):
    hull(s, detail)
    for j in range(len(nordrig.MASTS)):
        nordrig.rig(s, j, phase + j * 1.173, detail)
    nordrig.headsails(s, detail)
    if detail:
        helm(s)
        nordrig.signal_gear(s, detail)
        nordrig.boatswains(s)


def atlantic(small=False):
    s = Scene(small)
    sea(s, 1.18, 2900.0, 661)
    for j, vessel in enumerate(nordmaritime.FRIGATES):
        s.under(s.group(lambda c, vessel=vessel: vessel.ride(c.t)))
        ship(s, j * 1.217, j == 0)
        s.under(0)
        nordwash.bow(
            s,
            vessel.bow,
            vessel.beam,
            vessel.speed,
            vessel.spectrum,
            vessel.track,
            2 if j == 0 else 0,
            1968 + j,
        )
    return s


def ocean_light(c):
    k = int(c.tall)
    vessel = nordmaritime.FRIGATES[0]
    z = (c.t - vessel.epoch) * vessel.speed
    vessel.wake(c, 1.326)
    c.aux[3, 1] = vessel.beam
    c.aux[3, 3] = 1.0
    c.type = 101.0
    c.sky = (0.027, 0.088, 0.202)
    c.horizon = (0.619, 0.659, 0.623)
    c.key = (9.431, 6.426, 3.911)
    c.sun = (0.73, 0.27, 0.39)
    c.cloud = 1.349
    c.fog = (0.144, 0.187, 0.246)
    c.density = 0.00374
    c.env = 0.593
    c.exposure = 0.668
    c.bloom = 0.622
    c.contrast = 1.037
    c.ambient = 0.696
    c.rays = 0.092
    c.shadow = (0.0, 16.0, z, 39.0)
    if c.name == "helm":
        c.sky = (0.043, 0.121, 0.317)
        c.horizon = (0.792, 0.639, 0.392)
        m = vessel.ride(c.t)
        c.shadow = (m @ v([0, 7.0, -15.58, 1.0]))[:3].tolist() + [5.13]
        camera(
            c,
            ((0.13, 7.781, -17.86 - 1.47 * k), (0.0, 7.519, -15.89), 48.0, -2.86),
            ((1.316, 8.231, -18.871 - 2.37 * k), (0.0, 7.438, -15.79), 45.0, 3.41),
            aperture=0.025,
            near=0.051,
        )
        c.eye = (m @ v([*c.eye, 1.0]))[:3]
        c.target = (m @ v([*c.target, 1.0]))[:3]
        c.lamp(0, (m @ v([-0.761, 8.6, -17.67, 1.0]))[:3], (8.7, 5.75, 3.14), 0.417, 0.025)
        c.lamp(1, (m @ v([1.37, 7.12, -17.03, 1.0]))[:3], (1.71, 3.86, 6.14), 0.39)
    else:
        c.sun = (0.331, 0.366, -0.946)
        camera(
            c,
            (
                (30.7 + 17 * k, 3.713 + 3 * k, 58.17 + z + 33 * k),
                (-2.39 * k, 15.022, 4.0 + z + 1.37 * k),
                47.81 + 1.1 * k,
                -3.11,
            ),
            (
                (49.76 + 33 * k, 8.92, 39.86 + z + 37 * k),
                (-1.83 * k, 14.981, 3.88 + z + 1.91 * k),
                48.26 + 0.8 * k,
                1.53,
            ),
            aperture=0.071,
            near=0.376,
            far=4300.0,
        )


cut_h = (
    [
        Shot(51.067, "helm", atlantic, ocean_light, 13),
        Shot(51.644, "explore", atlantic, ocean_light, 12),
    ],
    52.76,
)
