"""Sainte lumière. A radiating rose, grouped piers and a full set of sexpartite ribs."""

from gothic import *
from edit import *
import opal

dark = mat("4d4644", 0.16, 0.71, 0.0, 0.61, 6)
gris = mat("928678", 0.19, 0.67, 0.0, 0.46, 6)
crown = mat("bd9362", 0.76, 0.39, 0.035, 0.43)
sill = mat("a69984", 0.11, 0.69, 0.0, 0.53, 6)


def rib(s, begin, end, peak, n=31, r=0.21, profile=None, cross=I):
    u = np.linspace(0, 1, n)
    # A two-centred arch. The two tangent points are not rounded off at the crown.
    y = np.sqrt(np.clip(1.0 - (0.5 + abs(u - 0.5)) ** 2, 0.0, 1.0)) / 0.8660254
    pts = v(begin)[None] + (v(end) - v(begin))[None] * u[:, None]
    pts[:, 1] += y * peak
    s.pipe(pts, r, profile or gris, n=12)
    if r > 0.14:
        s.pipe(pts - v([0, 0.154, 0]), r * 0.5, dark, n=8)
        s.pipe(pts - v([0, 0.209, 0]), r * 0.26, crown, n=8)
    return pts


def nave(small=False):
    s = Scene(small)
    ground(s, 122, mat("423a36", 0.35, 0.373, 0, 0.473, 11))
    opal.window_rose(s)
    opal.organ(s)
    # The enclosing west face has an actual hole for the rose.
    a = np.linspace(0, tau, 144, endpoint=False)
    hole = np.c_[7.76 * np.sin(a), 7.76 * np.cos(a) + 20.0]
    s.add(
        solid([(-12.0, 0.0), (12.0, 0.0), (12.0, 37.0), (-12.0, 37.0)], 1.41, [hole]),
        T(z=-0.366),
        dark,
    )
    g = mat("4b6ca2", 0.2, 0.371, 0.51, 0.04, 234, 0)
    for xx in np.linspace(-7.23, 7.23, 9):
        mm = T(xx, 2.76, 0.518) @ S(0.88, 2.044, 1.0)
        arcade(s, mm, g, True)
    zz = np.arange(0.0, 77.0, 7.8)
    zzmid = 0.5 * (zz[1:] + zz[:-1])
    for sign in (-1, 1):
        m = series(np.c_[sign * 9.0 + zz * 0.0, 0.0 * zz, zz], 1)
        s.box((12.165 * sign, 17.0, 36.0), (1.13, 35.0, 73.0), dark, 0.0)
        s.add(
            lathe(
                [
                    (0.992, 0.0),
                    (1.02, 0.37),
                    (0.846, 0.51),
                    (0.77, 1.292),
                    (0.742, 23.812),
                    (0.91, 24.3),
                    (0.91, 24.7),
                ],
                24,
            ),
            m,
            gris,
        )
        # Engaged shafts run straight from the plinth to the springing line.
        for j in range(12):
            q = m @ Y(j * tau / 12.0) @ T(x=0.761)
            s.add(drum(12, 0), q @ T(y=12.492) @ S(0.151, 24.12, 0.151), sill)
            for y in (0.63, 11.67, 16.22, 23.965):
                s.add(drum(10, 0), q @ T(y=y) @ S(0.211, 0.319, 0.211), gris)
        for y in (0.167, 0.568, 1.47, 11.67, 16.32, 23.75, 24.316):
            s.add(drum(24, 0.07), m @ T(y=y) @ S(1.047, 0.182, 1.047), bone)
            s.add(drum(24, 0.04), m @ T(y=y + 0.133) @ S(1.08, 0.075, 1.08), crown)
        side = series(np.c_[sign * 10.0 + zzmid * 0.0, zzmid * 0, zzmid], 1) @ Y(-pi * 0.5 * sign)
        for yy in (11.93, 15.77, 16.39, 17.432, 24.13, 25.16):
            s.box((sign * 9.41, yy, 35.63), (1.43, 0.184, 71.26), gris, 0.009)
            s.box((sign * 9.411, yy + 0.126, 35.63), (1.81, 0.059, 71.26), crown, 0.008)
        for level, h, z in [(17.73, 2.251, 0.664), (12.48, 0.782, 0.544)]:
            for x in (-1.68, 0, 1.68):
                q = side @ T(x, level, z) @ S(0.887, h, 1.21)
                arcade(s, q, g, True)
        s.add(lancet(0.09, 1.6, 2.46), side @ T(0.0, 0.0, 1.11) @ S(3.21, 4.436, 3.8), sill)
        s.add(lancet(0.07, 1.6, 2.46), side @ T(0.0, 0.0, 1.64) @ S(3.37, 4.619, 1.42), gris)
        for z in zzmid:
            for r in [-0.461, 0.461]:
                rib(
                    s,
                    (sign * 9 + r, 24.14, z - 3.85),
                    (sign * 9 + r, 24.14, z + 3.85),
                    5.91,
                    n=18,
                    r=0.157,
                )
    for z in zz:
        rib(s, (-9.0, 24.08, z), (9.0, 24.08, z), 9.38, r=0.362, n=48)
    for z0, z1 in zip(zz[:-1], zz[1:]):
        for a, b in [(-9.0, 9.0), (9.0, -9.0)]:
            rib(s, (a, 24.11, z0), (b, 24.11, z1), 9.27, r=0.212, n=42)
        s.cyl((0.0, 33.04, (z0 + z1) * 0.5), 0.38, 0.516, crown, n=16)
    u = np.linspace(-1.0, 1.0, 44)[:, None]
    h = np.sqrt(np.maximum(0.0, 1.0 - ((1.0 + abs(u)) * 0.5) ** 2)) / 0.866
    s.add(surface(u * 9.95, 24.2 + 9.47 * h, np.arange(7)[None, :] * 13.0), I, dark)
    # Twin rows of candles inside the aisles and a continuous rim of sanctuary lights.
    candle = []
    for z in np.arange(10.03, 64.0, 5.46):
        for x in (-6.941, 6.941):
            p = T(x, 0, z)
            s.add(
                lathe(
                    [
                        (0.47, 0.0),
                        (0.27, 0.44),
                        (0.103, 0.77),
                        (0.09, 2.706),
                        (0.48, 2.951),
                        (0.46, 3.13),
                    ],
                    18,
                ),
                p,
                crown,
            )
            s.hoop((x, 3.06, z), 0.579, 0.052, gold, n=24)
            for j in range(11):
                candle.append(p @ Y(j * tau / 11) @ T(0.494, 3.127, 0))
    ms = v(candle)
    opal.candlelight(s, ms, 1.679)
    spray(
        s,
        4127,
        pos=(0.0, 12.41, 19.86),
        spread=(9.041, 12.636, 19.22),
        vel=(0.136, 0.16, -0.216),
        r=0.0064,
        life=4.4,
        color=(4.0, 2.47, 0.919),
        seed=44,
    )
    return s


def lumen(c):
    c.sun = (-0.053, 0.476, -0.76)
    c.key = (1.74, 1.24, 0.75)
    c.sky = (0.019, 0.066, 0.19)
    c.horizon = (0.162, 0.126, 0.112)
    c.fog = (0.015, 0.027, 0.059)
    c.density = 0.00717
    c.type = 230.0
    c.ambient = 0.41
    c.env = 0.217
    c.bloom = 0.414
    c.exposure = 0.598
    c.rays = 0.0
    c.probe = (1, 0.417, 0.108)
    c.glow = 0.83
    c.contrast = 1.077
    c.warm = 0.023
    c.interior = 1.0
    c.shadow = (0.0, 20.0, 2.5, 23.0)
    c.lamp(0, (-1.0, 19.0, 2.41), (47.0, 34.0, 17.0), 2.67, 0.0024)
    c.lamp(1, (-6.0, 15.0, 12.0), (36.0, 72.0, 163.0), 2.21, 0.0029)
    c.lamp(2, (6.0, 18.0, 15.0), (173.0, 98.0, 36.0), 2.94, 0.0031)
    c.lamp(3, (0.0, 3.0, 8.0), (181.0, 86.0, 36.0), 2.28, 0.0015)
    c.lamp(4, (-1.6, 24.0, 0.1), (84.0, 144.0, 262.0), 2.71, 0.0009)
    c.lamp(5, (0.0, 6.0, 28.0), (48.0, 39.0, 23.0), 2.12, 0.0015)
    k = int(c.tall)
    # A single continuous crane passage from the nave to the compass on the rose.
    w = sat((c.t - 48.65) / (51.06667 - 48.65))
    advance = (1.0 - (1.0 - w) ** 1.781) * 0.763 + 0.237 * w
    y = ease(w**0.82)
    focus = smooth(0.03, 0.583, w)
    roll = 2.76 - 5.62 * w - 7.81 * sin(pi * w) ** 2
    eye = (
        mix(-0.582, -0.586, w) + 2.71 * sin(pi * w) ** 2,
        mix(1.379, 20.952, y),
        mix(42.0 + 5 * k, 8.868 + 6.628 * k, advance),
    )
    target = (0.0, mix(9.46, 19.77, focus), mix(5.819, -0.018, focus))
    angle = mix(44.88, 48.0, w) + 11.168 * sin(pi * w) + k * mix(19.0, 0.0, w)
    c.camera(eye, target, angle, roll, aperture=0.046, near=0.16)


cut_g = ([Shot(48.65, "nave", nave, lumen, 11), Shot(49.638, "rose", nave, lumen, 10)], 51.07)
