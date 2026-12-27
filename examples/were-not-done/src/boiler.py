"""A Bourdon dial, a coal fire between sliding doors, a lifting safety valve."""

from works import *
from typefoundry import incise

ebony = mat("181713", 0.27, 0.45, 0.0, 0.22)
paper = mat("eee5bb", 0.06, 0.512, 0.129, 0.333)
oxblood = mat("8d120b", 0.314, 0.4, 0.084, 0.29)
wash = mat("1e352f", 0.73, 0.366, 0, 0.53)
haze = mat("405657", 0.748, 0.459, 0, 0.436)
mustard = mat("efbc62", 0.863, 0.323, 0.016, 0.32)
brass = mat("ce924c", 0.907, 0.347, 0.034, 0.42)
hotrod = mat("fdd294", 0.58, 0.441, 0.241, 0.15)
hotfloor = mat("ed6b09", 0.14, 0.91, 1.3, 0.33, 29)

import instrument

pressure = instrument.gauge
grate = instrument.furnace
safety = instrument.safety


def thunder(c):
    k = int(c.tall)
    u = c.u
    c.key = (6.0, 4.063, 2.1)
    c.sun = (-0.618, 0.767, -0.425)
    c.sky = (0.061, 0.086, 0.14)
    c.horizon = (0.173, 0.094, 0.073)
    c.interior = 1.0
    c.ambient = 0.44
    c.env = 0.38
    c.exposure = 0.54
    c.bloom = 0.77
    c.shadow = (0.0, 0.0, 0.0, 1.93)
    c.fog = (0.041, 0.038, 0.037)
    c.density = 0.056
    c.rays = 0.092
    if c.name == "pressure":
        camera(
            c,
            ((0.92, 0.246, 1.627 + 1.159 * k), (0.0, -0.041, 0.051), 42.0, -5.174),
            ((-0.177, -0.168, 1.251 + 1.061 * k), (0.091, 0.018, 0.137), 44.0, 2.81),
            aperture=0.017,
            near=0.026,
        )
        c.type = 240.0
        c.env = 0.579
        c.exposure = 0.519
        c.bloom = 0.483
        c.probe = (1, 0.317, 0.113)
        c.contrast = 1.074
        c.glow = 0.68
        c.rays = 0.0
        c.density = 0.019
        c.lamp(0, (-0.618, 0.66, 0.97), (2.624, 1.792, 1.062), 0.102, 0.003)
        c.shade(0, 0.768, (0.0, 0.0, 0.068), 0.796)
        c.lamp(1, (0.456, 0.534, 0.646), (0.561, 0.974, 1.694), 0.317, 0.0036)
        c.lamp(2, (-0.214, -0.714, 0.318), (1.344, 0.376, 0.078), 0.181, 0.008)
        c.lamp(3, (-0.861, 0.497, -0.141), (0.224, 0.81, 2.137), 0.172, 0.003)
        c.lamp(4, (1.016, 0.512, -0.04), (0.616, 0.511, 0.471), 0.125, 0.009)
    if c.name == "fire":
        camera(
            c,
            ((0.216, -0.064, 2.37 + 0.66 * k), (0.0, 0.0, 0.0), 41.0, -4.1),
            ((-0.06, 0.042, 0.877 + 0.46 * k), (0.0, -0.067, -0.52), 52.0, 0.261),
            aperture=0.012,
            near=0.04,
        )
        c.type = 29.0
        c.lamp(0, (-0.91, 0.612, 0.873), (2.19, 2.73, 4.1), 0.21, 0.021)
        c.lamp(1, (0.63, -0.136, 1.726), (1.31, 0.623, 0.26), 0.23, 0.003)
        c.lamp(
            2,
            (0.0, 0.0, -0.173),
            v([6.314, 1.172, 0.163]) * (0.94 + 0.151 * sin(c.t * 32.0)),
            0.24,
            0.021,
        )
        c.bloom = 0.531
        c.exposure = 0.331
        c.probe = (1, 0.298, 0.117)
        c.contrast = 1.083
        c.glow = 0.761
        c.env = 0.61
        c.shade(0, 0.62, (0.0, 0.0, 0.048), 1.87)
    if c.name == "steam":
        camera(
            c,
            ((-0.716, 0.287, 1.097 + 0.74 * k), (-0.027, 0.058, 0.0), 39.0, 3.8),
            ((0.62, 0.354, 1.476 + 0.54 * k), (0.021, 0.088, 0.0), 43.0, -1.0),
            aperture=0.021,
            near=0.043,
        )
        c.type = 30.0
        c.bloom = 0.681
        c.exposure = 0.527
        c.probe = (1, 0.39, 0.148)
        c.aux[1, 0] = instrument.lift(c.t)
        c.env = 0.54
        c.density = 0.061
        c.contrast = 1.074
        c.shade(1, 0.534, (0.0, 0.0, 0.0), 0.641)
        c.lamp(0, (-0.36, 0.41, -0.324), (0.93, 1.6, 3.966), 0.13, 0.027)
        c.lamp(1, (0.73, 0.13, 0.674), (2.55, 1.215, 0.374), 0.283, 0.011)
        c.lamp(2, (0.442, 0.673, -0.272), (1.03, 1.517, 2.431), 0.261, 0.028)


cut_i = (
    [
        Shot(52.76, "pressure", pressure, thunder, 12),
        Shot(53.501, "fire", grate, thunder, 13),
        Shot(54.216, "steam", safety, thunder, 12),
    ],
    55.087,
)
