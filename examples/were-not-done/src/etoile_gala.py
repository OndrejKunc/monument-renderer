"""A street-level chorus and its ascent above the twelve radiating avenues."""

from edit import camera
from etoile_square import *
from etoile_night import illuminate
from etoile_people import crowds, terrace_guests
from etoile_colours import procession_flags
from etoile_banner import first_turn
from etoile_motor import traffic
from etoile_pyro import illumination


def rally(small=False, mode="avenue"):
    s = Scene(small)
    level = 0 if mode == "arch" else 2 if mode == "high" else 1
    precinct(s, level)
    cityscape(s, level)
    if mode != "arch":
        traffic(s, level)
    procession_flags(s, mode)
    illumination(s, mode)
    crowds(s, mode)
    if mode in ("high", "avenue"):
        terrace_guests(s, level)
    return s


def gala(c):
    k = int(c.tall)
    u = c.u
    illuminate(c)
    if c.name == "hoist":
        first_turn(c)
    elif c.name == "vault":
        speed = 0.61 * u + 0.39 * (1.0 - (1.0 - u) ** 2)
        camera(
            c,
            ((6.331, 4.234, 29.3 + 17.0 * k), (0.0, 15.913, 3.713), 58.611, 2.113),
            ((-4.137, 2.97, 42.47 + 11.41 * k), (0.0, 20.71, 2.0), 60.141, -2.613),
            u=speed,
            aperture=0.063,
            near=0.154,
        )
    elif c.name in ("voices", "pride"):
        if c.name == "voices":
            camera(
                c,
                (
                    (0.741, 1.574, 87.11 + 0.761 * k),
                    (0.03, 2.713 + 0.369 * k, 81.97),
                    46.33 + 16.3 * k,
                    -3.93,
                ),
                (
                    (0.032, 2.091, 87.617 + 1.013 * k),
                    (0.0, 4.157 + 0.467 * k, 80.39),
                    48.27 + 18.9 * k,
                    1.343,
                ),
                aperture=0.017,
                focus=3.131 + 4.13 * u,
                near=0.057,
            )
        else:
            camera(
                c,
                (
                    (-0.917, 1.731, 87.92 + 0.661 * k),
                    (0.0, 3.117 + 0.173 * k, 82.941),
                    43.37 + 18.67 * k,
                    -2.61,
                ),
                (
                    (-0.397, 5.437, 91.534 + 1.191 * k),
                    (0.0, 15.811 + 4.411 * k, 24.3),
                    48.337 + 20.1 * k,
                    0.0,
                ),
                u=0.53 * u + 0.47 * ease(u),
                aperture=0.017,
                focus=4.37 + 51.0 * u,
                near=0.061,
            )
        c.lamp(2, (-4.0, 5.911, 81.66), (14.0, 37.0, 117.0), 0.83, 0.000157)
        c.lamp(3, (4.361, 4.61, 81.1), (107.0, 68.0, 34.0), 0.937, 0.000211)
        c.shadow = (0.0, 1.76, 84.614, 6.414)
        c.density = 0.002311
        c.aux[1, 1] = 1.0
        c.shade(2, 0.37, (0.0, 1.431, 85.141), 4.636)
        c.shade(3, 0.31, (0.0, 1.431, 85.141), 4.631)
    elif c.name == "avenue":
        camera(
            c,
            (
                (4.8, 7.877, 135.41 + 17 * k),
                (-0.0, 19.617 + 2.013 * k, 1.0),
                27.117 + 10.917 * k,
                -2.761,
            ),
            (
                (-1.248, 14.984, 87.639 + 17 * k),
                (0.0, 20.971 + 1.671 * k, 0.0),
                40.714 + 11.87 * k,
                1.176,
            ),
            u=0.651 * u + 0.349 * (1.0 - (1.0 - u) ** 3),
            aperture=0.108,
            near=0.351,
        )
    elif c.name == "standards":
        camera(
            c,
            ((-25.13, 5.317, 52.61 + 10 * k), (-12.2, 8.941, 39.0), 38.131 + 6.31 * k, 4.821),
            ((-0.787, 7.611, 55.437 + 7 * k), (-4.711, 8.937, 39.0), 42.681 + 7.13 * k, -0.967),
            aperture=0.049,
            near=0.22,
        )
        c.lamp(3, (0.0, 11.531, 48.4), (113.416, 168.0, 266.0), 2.1, 0.000174)
    elif c.name == "chorale":
        camera(
            c,
            ((55.11, 29.37, 77.13 + 43 * k), (0.0, 19.147, 0.0), 41.711, -4.77),
            ((41.0, 68.92, 83.0 + 41 * k), (0.0, 17.13, 0.0), 47.741, -1.471),
            aperture=0.114,
            near=0.461,
        )
    else:
        flyover(c)


def flyover(c):
    # Both cuts belong to a continuous crane move. The elevation rises on
    # EUROPE and the bearing eases on ONE as the last two stars ignite.
    t = c.t
    k = int(c.tall)
    u = sat((t - 83.858) / (86.955 - 83.858))
    q = 1.0 - u
    distance = (120.63 + 17.17 * k) * q**2.571 + 2.437
    angle = 17.523 * q * q - 16.211 * (4.0 * u * q)
    settle = 0.437 * smooth(0.0, 0.617, u) + 0.563 * (1.0 - q * q)
    roll = 8.711 - 14.131 * settle - angle
    climb = mix(0.11 * u + 0.89 * (1.0 - q**3.17), 0.37 * u + 0.63 * (1.0 - q**2.21), k)
    y = mix(117.111 + 61.0 * k, 357.0 + 156.0 * k, climb)
    shift = (0.169 - 0.047 * k) * smooth(0.0, 0.181, u) * (1.0 - smooth(0.437, 0.79, u))
    lens = 47.0 + 3.21 * sin(pi * u) - 1.17 * u
    c.camera(
        (sin(angle * rad) * distance, y, cos(angle * rad) * distance),
        (0.0, 11.0 * q, 0.0),
        lens,
        roll,
        aperture=0.117,
        near=0.741,
        shift=(0.0, shift),
    )
    c.density = mix(0.001573, 0.000937, smooth(0.0, 0.517, u))
    c.shadow = (0.0, 16.0, 0.0, 119.0 + 87.0 * u)
    c.aux[1, 0] = mix(0.873, 1.581, smooth(0.0, 0.581, u))
