from works import *
from vigil import *
from arena import *
from ocean import *


def melt(c):
    hearth(c)
    u = c.u
    k = 0.89 if c.tall else 0.0
    if c.name == "spark":
        camera(
            c,
            ((1.42, 1.296, 1.31 + k), (0.539, 0.713, 0), 36.1, -6),
            ((1.38, 1.866, 2.42 + k), (0.521, 0.976, 0), 39, 4),
            aperture=0.0107,
        )
    else:
        # Catch the bright bath and the weir first, then descend on the stream.
        slide = 1.0 - (1.0 - u) ** 1.37
        if c.tall:
            camera(
                c,
                ((3.363, 5.878, 3.54), (-0.221, 3.131, 0), 45.0, -4.1),
                ((1.38, 1.187, 8.74), (-0.421, 2.351, 0), 52.13, 2.67),
                u=slide,
                near=0.077,
                aperture=0.049,
            )
        else:
            camera(
                c,
                ((2.79, 5.57, 2.344), (-0.429, 3.741, 0.0), 40.83, -5.7),
                ((1.171, 1.463, 7.982), (-0.461, 2.328, 0), 53.21, 2.63),
                u=slide,
                near=0.077,
                aperture=0.047,
            )


def motion(c):
    machine(c)
    k = 1.77 if c.tall else 0.0
    camera(
        c,
        ((1.477, 4.76, 1.67 + k), (0.78, 4.19, 0.211), 39, -18),
        ((0.72, 3.257, 4.72 + k), (0.111, 4.018, 0.0), 51, -0.47),
        u=0.34 * c.u + 0.66 * ease(c.u),
        aperture=0.032,
    )


def vigil(c):
    watchlight(c)
    k = 0.27 if c.tall else 0.0
    if c.name == "visor":
        if c.tall:
            k = 0.422 - 0.19 * c.u
        camera(
            c,
            ((-0.437, 1.653, 0.491 + k), (0.009, 1.71, 0.031), 30.7, -3.3),
            ((0.117, 1.684, 0.757 + k), (0.008, 1.692, 0.036), 32.0, 1.1),
            near=0.016,
            aperture=0.008,
        )
    else:
        c.fog = (0.036, 0.073, 0.147)
        c.density = 0.103
        c.sun = (-0.46, 0.57, -0.815)
        c.key = (3.91, 5.87, 8.61)
        c.probe = (6, 0.461, 0.217)
        c.lamp(0, (-1.6, 2.44, -0.62), (1.639, 5.21, 11.741), 0.253, 0.003)
        c.lamp(1, (1.28, 2.254, -0.91), (26.42, 11.76, 2.98), 0.371, 0.012)
        c.lamp(2, (-0.57, 2.33, 0.82), (1.87, 3.669, 4.76), 0.231, 0.0)
        c.lamp(3, (1.69, 2.54, 0.913), (7.13, 4.99, 1.34), 0.191, 0.002)
        c.lamp(4, (-0.517, 2.31, -2.131), (1.11, 4.44, 12.41), 0.331, 0.007)
        c.lamp(5, (-0.063, 1.81, 1.731), (2.14, 1.537, 0.76), 0.176, 0.0033)
        c.shadow = (0.0, 1.51, -0.563, 3.72)
        c.key = v(c.key) * (0.93 + 0.71 * c.pulse)
        u = 0.574 * c.u + 0.426 * ease(c.u)
        # Counter-motion on the downbeat as the shield rims align.
        j = max(0.0, c.t - 18.604)
        bounce = 0.009 * exp(-11.0 * j) * sin(47.0 * j)
        camera(
            c,
            ((-1.597, 1.447, 1.411 + 1.36 * k), (-0.156, 1.304, 0.073), 36.0, -4.1),
            ((0.356, 0.917, 2.528 + 2.041 * k), (-0.047, 1.384, 0.016), 43.0, 1.363),
            u=u,
            near=0.048,
            aperture=0.014,
        )
        c.target[1] += bounce


def chant(c):
    nightgame(c)
    k = 12 if c.tall else 0
    if c.name == "chorus":
        orbit(
            c,
            (5.46, 14.0, 0),
            (4.0, 12.7, 0),
            (-48.0, -9.0),
            (67.0 + k, 56.0 + k),
            (31.0, 45.0),
            (48.0, 58.0),
            (-4.0, 2.0),
            aperture=0.097,
            near=0.42,
        )
    if c.name == "anthem":
        camera(
            c,
            ((24.0, 6.0, 38.0 + k), (5.4, 22.0, 0.0), 42.0, 3.0),
            ((2.67, 6.21, 29.0 + k), (8.44, 25.0, 0.0), 45.0, -1.0),
            near=0.18,
            aperture=0.108,
        )
    if c.name == "circle":
        camera(
            c,
            ((-5.1, 74.0, 58.0 + k), (0, 1.51, 0), 65.0, -15.0),
            ((0.19, 102.0, 9.0 + k), (0.0, 1.0, 0.0), 52.0, -1.6),
            near=0.68,
        )
    c.aux[1, 3] = 2.0
    c.aux[1, 2] = 0.87 + 0.39 * c.pulse


def sing(c):
    grandstand(c)
    z = 1.24 if c.tall else 0.0
    camera(
        c,
        ((0.68, 6.52 + 0.48 * z, 65.72 + z), (0.07, 6.16, 62.88), 35.0, 3.0),
        ((-0.39, 5.84 + 0.37 * z, 64.515 + z), (0.0, 6.12, 62.9), 36.0, -2.8),
        aperture=0.012,
        near=0.072,
    )
    c.aux[1, 3] = 1.41


# voyage and northsea are paired in ocean.py.
cut_b = (
    [
        Shot(13.84, "spark", foundry, melt, 11),
        Shot(14.55, "steel", foundry, melt, 10),
        Shot(15.68, "drive", mechanism, motion, 11),
        Shot(16.74, "visor", guardpost, vigil, 12),
        Shot(17.97, "shields", guardpost, vigil, 11),
        Shot(19.46, "spray", northsea, voyage, 10),
        Shot(20.335, "north", northsea, voyage, 9),
        Shot(21.105, "fleet", northsea, voyage, 9),
        Shot(22.31, "anthem", arena, chant, 9),
        Shot(23.26, "chorus", arena, chant, 10),
        Shot(24.61, "scarves", auditorium, sing, 12),
        Shot(25.75, "circle", arena, chant, 10),
    ],
    26.59,
)
