from airframe import *
from edit import *


def ignition(c):
    begin(c)
    z = 2.49 if c.tall else 0.0
    if c.name == "fan":
        camera(
            c,
            ((0.012, 2.77, 4.87 + z), (0.0, 2.77, -0.32), 37, 0.0),
            ((-0.37, 2.53, 2.64 + z), (0.17, 2.82, -0.38), 43.0, -4.1),
            u=0.37 * c.u + 0.63 * c.u**2,
            aperture=0.081 - 0.041 * c.u,
            near=0.044,
        )
    else:
        camera(
            c,
            ((1.29, 1.82, 3.01 + z * 0.24), (0.08, 2.77, -0.31), 42.0, 2.0),
            ((0.28, 2.63, 0.93 + z * 0.07), (-0.39, 2.95, -0.46), 48.0, 11.5),
            aperture=0.041 - 0.033 * c.u,
            near=0.043,
        )


def jet(c):
    xyz = flight(c)
    u = c.u
    k = 1 if c.tall else 0
    if c.name == "lift":
        # Match the spinner at the cut, then pull away into the climb.
        a = ((11.114, -4.657, 11.132 + 4.77 * k), (9.957, -3.417, 5.749), 36.0, -6.0)
        b = (
            (43.0 + 7 * k, -1.0 + 22 * k, 64.0 + 62 * k),
            (1.0, 1.4, 1.0 + 10 * k),
            35.0 + 4 * k,
            2.0 - 7 * k,
        )
        camera(c, a, b, u=0.57 * u + 0.43 * u * u, aperture=0.025 + 0.024 * u, near=0.31, far=43000)
    elif c.name == "summit":
        a = (
            (41.0 + 63 * k, 14.0 + 17 * k, 73.0 + 91 * k),
            (1.3, 1.61, 0.3 - 1.6 * k),
            34.0 + 6 * k,
            -6.1 - 9 * k,
        )
        b = (
            (87.0 + 99 * k, 24.0 + 29 * k, 16.0 + 46 * k),
            (0.0, 1.34, -1.47 * k),
            33.4 + 7.13 * k,
            2.7 - 18 * k,
        )
        camera(c, a, b, aperture=0.058, near=0.72, far=43000)
    elif c.name == "bank":
        a = (
            (62.0 + 41 * k, 69.0 + 52 * k, 74.0 + 57 * k),
            (0, 1.36, 5.0 - 5 * k),
            38.0 + 3 * k,
            -3.1 - 3 * k,
        )
        b = (
            (84.0 + 51 * k, 67.0 + 43 * k, -48.0 - 29 * k),
            (0.0, 1.0, -3.0 + 3 * k),
            38.3 + 2.7 * k,
            6.73 - 13 * k,
        )
        # Bow outward over the valley so that the flexed wing tip stays
        # inside the frame and passes above the words of the chant.
        arc = sin(pi * u)
        camera(c, a, b, aperture=0.061, near=0.53, far=43000)
        if k:
            c.eye += 0.125 * arc * (c.eye - c.target)
        else:
            # The wing crosses the caption's centre towards the end.
            # Continue the crane across the cut, without a return move.
            c.eye += (0.193 * arc + 0.051 * u) * (c.eye - c.target)
            c.target[1] -= 2.0 * arc + 8.66 * smooth(0.0, 0.79, u)
    else:
        a = ((53.0 + 58 * k, 8.17, -65.0 - 56 * k), (0.0, 1.4, -4.0 + 3 * k), 35.0 + 2 * k, -2.0)
        b = ((89.0 + 36 * k, -2.0, -171.0 - 56 * k), (1.0, 1.0, -5.0), 31.0, 2.7)
        camera(c, a, b, aperture=0.079, near=0.62, far=43000)
    c.eye += xyz
    c.target += xyz


cut_c = (
    [
        Shot(26.59, "fan", turbine, ignition, 12, 0.428),
        Shot(27.69, "blades", turbine, ignition, 16, 0.339),
        Shot(28.125, "lift", aloft, jet, 11),
        Shot(29.3, "summit", aloft, jet, 9),
        Shot(30.46, "bank", aloft, jet, 10),
        Shot(31.63, "flight", aloft, jet, 9),
    ],
    32.8,
)
from viaduct import route, express, rolling
from northsea import wind, breeze


def bridge_run(c):
    z = express(c)
    k = 1 if c.tall else 0
    if c.name == "alpine":
        camera(
            c,
            (
                (5.19 + 4 * k, 1.753 + 2.6 * k, 10.741 + 10 * k),
                (0.0, 1.869, -2.131),
                35.4 + 3 * k,
                -2.941,
            ),
            (
                (11.313 + 6 * k, 3.731 + 2.4 * k, 5.319 + 12 * k),
                (0.0, 1.884, -4.127),
                32.7 + 4 * k,
                2.273,
            ),
            aperture=0.029,
            near=0.31,
            far=9740.0,
        )
        c.eye[2] += z
        c.target[2] += z
    elif c.name == "rail":
        camera(
            c,
            ((25.0 + 24 * k, 17.0 + 19 * k, 12.0 + 42 * k), (0.0, 1.371, -16.13), 35.4, -3.71),
            ((39.0 + 23 * k, 62.0 + 31 * k, 36.0 + 46 * k), (0.0, -9.0, -31.7), 37.7, 4.88),
            aperture=0.081,
            near=0.48,
            far=9740.0,
        )
        c.eye[2] += z
        c.target[2] += z
    else:
        camera(
            c,
            (
                (244.0 + 15 * k, 85.0 + 17 * k, 112.0 + 57 * k),
                (0.0, -43.0, -21.0 + 39 * k),
                42.0 + 3 * k,
                -1.981,
            ),
            (
                (224.0 + 22 * k, -21.0 + 16 * k, 74.0 + 69 * k),
                (0.0, -29.0 + 3 * k, -3.0 + 51 * k),
                39.7 + 4 * k,
                1.621,
            ),
            aperture=0.131,
            near=0.67,
            far=9740.0,
        )


def offshore(c):
    breeze(c)
    k = 1.0 if c.tall else 0.0
    if c.name == "reserve":
        camera(
            c,
            (
                (206.0, 161.0, 299.0 + 63 * k),
                (36.0 - 45 * k, 112.0 - 4.7 * k, -24.0),
                40.0 + 4 * k,
                3.2,
            ),
            (
                (96.0, 127.0, 249.0 + 74 * k),
                (35.0 - 40 * k, 107.0 - 4.4 * k, -17.0),
                47.0 + 2 * k,
                -1.0,
            ),
            aperture=0.112,
            near=0.681,
            far=9200.0,
        )
    else:
        # Last-frame match to the Westminster dial. Project the hub and outer
        # service lip onto the clock pivot and bezel independently in each gate.
        camera(
            c,
            ((32.0 + 2 * k, 169.0, 58.0 + 26 * k), (0.0, 135.0, 6.0), 50.0 + 2 * k, -5.7),
            (
                (0.2604 - 0.1279 * k, 135.682 + 0.6764 * k, 16.941 + 8.437 * k),
                (-0.0926 + 0.0772 * k, 135.12 + 0.014 * k, 10.112),
                51.0 + 2 * k,
                3.0,
            ),
            u=1.626 * c.u - 0.626 * c.u * c.u,
            aperture=0.063,
            near=0.31,
            far=9200.0,
        )
        c.shadow = (0.0, 135.0, 7.0, 37.0)


cut_d = (
    [
        Shot(32.8, "alpine", route, bridge_run, 14, 0.379),
        Shot(33.96, "rail", route, bridge_run, 10),
        Shot(34.56, "viaduct", route, bridge_run, 9),
        Shot(35.72, "reserve", wind, offshore, 10),
        Shot(36.86, "power", wind, offshore, 10),
    ],
    38.035,
)
