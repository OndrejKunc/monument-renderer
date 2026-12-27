"""Overture. Die strike, continent, horse, Paris, standard, Athena, Athens and Rome."""

from edit import *
from seal import *
from antique import *
from paris import *
from arena import stand, auditorium
from oldworld import *
from functools import partial


def issue(c):
    minted(c)
    u = c.u
    t = c.t
    if c.name == "strike":
        k = 0.97 if c.tall else 0.0
        # The downbeat happens once, about 140ms after the first sample.
        a = ((-1.12, 3.36, 1.3 + k), (0.0, 4.885, 0.22), 27, -15)
        b = ((1.16, 2.52, 2.49 + k), (0.0, 4.82, 0.12), 30, 8)
        camera(c, a, b, u + 0.064 * sin(pi * u), aperture=0.025, near=0.044)
        c.exposure *= 0.86 + 0.15 * smooth(0.0, 0.13, t)
        c.lamp(
            3,
            (-0.23, 4.86, 0.7),
            v([0.61, 0.14, 0.018]) * max(0.0, 1.0 - abs(t - 0.19) * 9.0),
            0.281,
            0.015,
        )
    elif c.name == "coasts":
        z = 6.9 if c.tall else 0
        a = ((-1.85, -3.87, 2.65), (-0.21, -0.78, 0.14), 34, -13)
        b = ((0.4, -1.47, 9.72 + z), (0.19, 0.13, 0.15), 42, 4)
        camera(c, a, b, 1.0 - (1.0 - u) ** 1.72, aperture=mix(0.046, 0.065, u))
        c.exposure *= 1.11
    elif c.name == "continent":
        z = 14.61 if c.tall else 0
        a = ((0.11, -0.77, 6.11 + z), (0, -0.12, 0.32), 41, 3)
        b = ((-0.06, 0.28, 11.86 + z * 0.79), (0, 0.0, 0.11), 41, 0)
        camera(c, a, b, 0.6 * u + 0.4 * (1.0 - (1.0 - u) ** 4), aperture=0.046)
        c.exposure *= 0.95
        c.aux[1, 0] = 4.6


def courser(c):
    sculpture_light(c)
    u = c.u
    h = 1.28 if c.tall else 0.0
    orbit(
        c,
        (0.62, 0.92, 0.44),
        (0.46, 0.51, 0.28),
        (-30.0, 7.0),
        (4.01 + h, 5.95 + h),
        (-0.64, -0.42),
        (27, 33),
        (6, -3),
        aperture=0.043,
    )
    c.lamp(0, (-1.0 + 2.34 * u, 2.67, 2.24), (8.7, 16.9, 25.9), 0.77)
    c.lamp(1, (2.21, 1.41, 1.4), (14.6, 8.6, 3.3), 0.86)
    c.key = (12.0, 7.0, 3.8)
    c.exposure = 0.54


def light_city(c):
    u = c.u
    if c.name == "iron":
        paris_sunset(c, 0.925)
        afterglow(c)
        orbit(
            c,
            (0, 135, 0),
            (0, 146.0, 0),
            (-31.0, -8.0),
            (483.0, 351.0),
            (108.0, 42.0),
            (44.0, 51.9),
            (-3.3, 1.3),
            near=0.81,
            far=4300.0,
            aperture=0.417,
        )
    else:
        paris_sunset(c, 0.92)
        afterglow(c)
        camera(
            c,
            ((13.0, 5.46, 162.0), (0.0, 46.0, 27.0), 56.0, 6.5),
            ((-7.0, 6.12, 24.0), (0.0, 69.0, -26.0), 71.0, -4.5),
            u**1.19,
            near=0.3,
            far=4100.0,
            aperture=0.267,
        )
        c.lamp(0, (-26, 12, -154), (340.0, 196.0, 117.0), 20.4, 0.001)
        c.bloom = 0.83
        c.sun = (0.013, 0.167, -1.0)
        c.sunSize = 0.0
        c.key = (0.641, 0.521, 0.496)
        c.cloud = 1.204
        c.aux[1, 0] = 1.28
        c.rays = 0.16


def colours(c):
    pennant(c)
    k = 10.34 if c.tall else 0.0
    camera(
        c,
        ((0.35, 8.73, 7.75 + k), (2.64, 9.73, 0), 37, -9),
        ((3.36, 8.08, 5.61 + k), (2.74, 9.76, 0), 35.0, 2.0),
        aperture=0.053,
        near=0.12,
    )


def justice(c):
    sculpture_light(c)
    u = c.u
    k = 3.22 if c.tall else 0.0
    if c.name == "gaze":
        orbit(
            c,
            (-0.64, 0.41, 1.09),
            (-0.46, 0.24, 1.17),
            (-82, -51),
            (5.14 + k, 5.47 + k),
            (0.18, -0.34),
            (27, 31),
            (-6, 1),
            aperture=0.072,
        )
    else:
        orbit(
            c,
            (-0.28, 0.26, 1.01),
            (-0.07, 0.15, 0.51),
            (-44, -11),
            (6.16 + k, 9.82 + k),
            (-0.46, -1.54),
            (37, 39),
            (3, 0),
            aperture=0.091,
        )
    c.sun = (-0.61, 0.417, -0.711)
    c.key = (1.74, 2.411, 3.713)
    c.probe = (0, 0.32, 0.231)
    c.env = 0.54
    c.ambient = 0.41
    t = smooth(7.145, 9.46, c.t)
    c.lamp(0, (-2.0, 4.631, -2.44), (139.0, 83.0, 41.0), 0.946, 0.00147)
    c.lamp(1, (2.167, 0.446, 1.721), (18.1, 43.0, 77.0), 0.451, 0.002)
    c.lamp(2, (-1.61 + 1.84 * t, 3.817 - 0.657 * t, 4.231), (76.0, 58.0, 37.0), 1.341, 0.0)
    c.lamp(3, (-4.933, -1.621, -0.377), (1.6, 3.4, 6.821), 1.1, 0.0)
    c.lamp(4, (3.0, 0.12, -4.0), (47, 22, 3), 1.2, 0.007)
    c.lamp(5, (-1.9, -1.17, 4.44), (4.14, 2.57, 1.213), 1.43)
    c.bloom = 0.617
    c.density = 0.0073
    c.exposure = 0.77
    c.shade(0, 0.64)
    c.shade(2, 0.663)
    c.aux[0] = [0.0, 0.0, 0.0, 0.0]


def hellenic(c):
    helas(c)
    k = 20.1 if c.tall else 0.0
    if c.name == "order":
        c.sun = (-0.87, 0.351, -0.223)
        c.rays = 0.236
        c.sunSize = 1.39
        c.probe = (2, 0.557, 0.252)
        c.ambient = 0.74
        camera(
            c,
            ((7.02, 3.87, 39.0), (-6.53, 7.16, 33.12), 51.0, 7.0),
            ((-0.94, 4.87, 40.0), (-9.57, 9.0, 31.0), 55.0, 1.0),
            near=0.18,
            aperture=0.038,
        )
    else:
        camera(
            c,
            ((-9.38, 2.38, 58.74 + k), (0, 9.3, 31.0), (69.7 if c.tall else 48.44), -3.69),
            ((2.61, 3.21, 67.63 + k), (0.0, 9.3, 31.0), (61.68 if c.tall else 40.57), -0.6),
            near=0.27,
            aperture=0.061,
        )


def eternal(c):
    rome(c)
    u = c.u
    if c.name == "via":
        k = 3.0 if c.tall else 0.0
        camera(
            c,
            ((73.0, 21.0, 144.0 + k), (5.0, 22.0, 69.0), (59.3 if c.tall else 38.0), 3.6),
            ((33.0, 4.0, 128.0 + k), (-4.0, 21.0, 69.0), (73.0 if c.tall else 51.0), -1.0),
            near=0.24,
            aperture=0.085,
        )
    else:
        camera(
            c,
            ((18.0, 4.5, 97.0), (-13.0, 17.65, 76.0), 58.0, -5.0),
            ((-12.0, 5.88, 89.0), (-24.0, 14.0, 71.0), 69.0, 7.0),
            near=0.22,
            aperture=0.06,
        )
    first = c.name == "via"
    c.shadow = (-49.0, 18.0, 74.0, 111.0) if first else (-48, 16, 75, 78)
    c.sun = (-0.78, 0.44, 0.173) if first else (-0.761, 0.38, -0.316)
    c.horizon = (0.413, 0.331, 0.274)
    c.fog = (0.131, 0.139, 0.166)
    c.density = 0.00213
    c.key = (6.3, 4.417, 2.71)
    c.contrast = 1.124
    c.ambient = 0.67
    c.probe = (7, 0.55, 0.49)
    c.exposure = 0.832
    c.rays = 0.104
    c.warm = 0.109
    c.bloom = 0.566
    c.sky = (0.046, 0.108, 0.173)
    c.cloud = 1.313
    c.lamp(0, (-87.0, 40.0, 119.0), (11361.0, 7236.0, 4351.0), 20.0, 0.0)
    c.lamp(1, (32.0, 7.0, 103.0), (552.0, 813.0, 1121.0), 29.0, 0.0)


cut_a = (
    [
        Shot(0.0, "strike", partial(medallion, "mark"), issue, 11, 0.48, "stamp"),
        Shot(0.73, "coasts", partial(medallion, "mark"), issue, 10, 0.47, "stamp"),
        Shot(1.32, "continent", partial(medallion, "europa"), issue, 8),
        Shot(2.495, "supporters", auditorium, stand, 12),
        Shot(3.66, "iron", paris, light_city, 9, 0.51),
        Shot(4.82, "arches", paris, light_city, 10, 0.49),
        Shot(5.995, "standard", standard, colours, 8),
        Shot(7.145, "gaze", partial(cast_hero, "athena-close"), justice, 12),
        Shot(8.34, "wisdom", partial(cast_hero, "athena"), justice, 9),
        Shot(9.46, "order", temple, hellenic, 10),
        Shot(10.43, "athens", temple, hellenic, 8),
        Shot(11.48, "via", amphitheatre, eternal, 9),
        Shot(12.62, "rome", amphitheatre, eternal, 11),
    ],
    13.84,
)
