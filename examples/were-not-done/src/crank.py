"""The age of machines. One crank angle drives the pin, connecting rod and crosshead."""

from boiler import *

myrtle = mat("125951", 0.558, 0.341, 0.0, 0.385)
leaf = mat("338373", 0.661, 0.327, 0.0, 0.36)
park = mat("122b2b", 0.52, 0.451, 0, 0.487)
rubber = mat("322017", 0.163, 0.686, 0, 0.47)
vermilion = mat("872821", 0.597, 0.367, 0, 0.423)
nickel = mat("c2c1ba", 0.844, 0.259, 0, 0.313)

import millhouse
from millhouse import slide, conrod

mill = millhouse.spinning


def industry(c):
    k = int(c.tall)
    c.key = (2.38, 1.77, 1.3)
    c.sun = (0.51, 0.63, 0.621)
    c.sky = (0.027, 0.058, 0.11)
    c.horizon = (0.21, 0.159, 0.116)
    c.interior = 1.0
    c.shadow = (0.0, 3.6, 0.0, 9.3)
    c.env = 0.452
    c.ambient = 0.514
    c.density = 0.036
    c.fog = (0.034, 0.058, 0.095)
    c.exposure = 0.534
    c.bloom = 0.524
    c.rays = 0.116
    c.probe = (1, 0.363, 0.113)
    c.contrast = 1.113
    c.glow = 0.851
    c.env = 0.519
    c.type = 246.0
    c.reflections = 0.247
    c.lamp(0, (-5.41, 7.41, 0.822), (101.0, 131.0, 228.0), 0.51, 0.0032)
    c.lamp(1, (-3.16, 4.86, -2.47), (261.0, 129.0, 41.0), 0.74, 0.0025)
    c.lamp(2, (-0.462, 6.553, 3.0), (35.0, 26.0, 16.0), 1.83, 0.002)
    c.lamp(3, (4.857, 3.886, 4.191), (33.0, 56.0, 92.0), 1.22, 0.004)
    c.lamp(4, (7.26, 9.124, -5.2), (231.0, 124.0, 44.0), 1.686, 0.004)
    c.lamp(5, (0.0, 3.7, -9.0), (341.0, 411.0, 552.0), 1.142, 0.003)
    c.shade(0, 0.728, (-2.87, 3.39, 0.0), 4.377)
    c.shade(3, 0.51, (2.3, 3.3, 0.74), 4.347)
    if c.name == "rod":
        camera(
            c,
            ((4.22, 3.962, 2.726 + 1.131 * k), (1.281, 3.282, 0.627), 31.71, -4.76),
            ((1.24, 3.162, 3.152 + 1.354 * k), (-0.477, 3.41, 0.631), 34.44, 2.74),
            aperture=0.013,
            near=0.044,
        )
        a = millhouse.shaft(c.t)
        point = v([slide(a, millhouse.R, millhouse.L) - 2.866, 3.39, 1.1])
        c.target = mix(c.target, point, 0.364 * (1.0 - smooth(0.28, 0.92, c.u)))
        c.focus = float(norm(c.eye - point)[0]) + 0.077
        if c.tall:
            # Follow the crosshead, then the crank pin. No teleport at the changeover.
            a = millhouse.shaft(c.t)
            q = smooth(0.41, 1.0, c.u)
            c.target[0] = mix(point[0], -2.866 + 1.118 * cos(a), q)
            c.target[1] = 3.39 + 1.118 * sin(a) * q
            c.target[2] = 1.19
            c.focus = float(norm(c.eye - c.target)[0]) - 0.047
    elif c.name == "flywheel":
        camera(
            c,
            ((0.477, 2.54, 4.544 + 2.142 * k), (-2.72, 3.31, 0.0), 49.0, -2.418),
            ((-4.91, 1.11, 7.776 + 4.488 * k), (-1.921, 3.621, 0.0), 46.0, 1.9),
            aperture=0.052,
            near=0.091,
        )
    else:
        camera(
            c,
            ((5.741, 4.617, 9.474 + 4.22 * k), (-0.346 - 1.58 * k, 3.319, -3.261), 46.0, 3.71),
            ((2.312, 2.091, 12.58 + 4.28 * k), (-1.466, 3.571, -2.176), 42.0, 0.0),
            aperture=0.068,
            near=0.186,
        )
        if c.tall:
            camera(
                c,
                ((6.33, 9.326, 16.88), (0.517, 3.368, -1.251), 55.58, 3.733),
                ((2.719, 4.291, 19.138), (0.417, 3.367, -1.512), 56.136, -0.62),
                aperture=0.078,
                near=0.171,
            )


cut_j = (
    [
        Shot(55.087, "rod", mill, industry, 15, 0.321),
        Shot(55.937, "flywheel", mill, industry, 14, 0.529),
        Shot(56.723, "machines", mill, industry, 11),
    ],
    57.45,
)
