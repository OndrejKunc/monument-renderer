"""From the approach cutting to open air above the glacial river."""

from form import *
from alps_train import consist, rolling, lamp_origins, L, cars
from alps_bridge import bridge
from alps_gorge import trench, project, valley_sun
from alps_pines import woodland


def route(small=False):
    s = Scene(small)
    trench(s)
    woodland(s, project)
    bridge(s)
    consist(s)
    return s


def express(c):
    z = rolling(c.t)
    c.sun = valley_sun
    c.key = (10.11, 6.771, 3.98)
    c.cloud = 1.193
    c.rays = 0.367
    c.fog = (0.141, 0.247, 0.397)
    c.density = 0.00113
    c.horizon = (0.593, 0.681, 0.783)
    c.sky = (0.013, 0.071, 0.183)
    c.bloom = 0.731
    c.exposure = 0.561
    c.ambient = 1.541
    c.env = 0.816
    c.reflections = 0.329
    c.contrast = 1.187
    c.warm = 0.159
    c.vignette = 1.361
    c.probe = (7, 0.416, 0.186)
    c.shadow = (0.0, 0.0, z - 8.6, 48.0)
    if c.name == "rail":
        c.shadow = (0.0, -11.0, z - 24.0, 117.0)
    if c.name == "viaduct":
        c.shadow = (0.0, -57.0, -7.0, 229.0)
        c.rays = 0.239
        c.density = 0.00093
        c.contrast = 1.216
    c.type = 141.0
    c.aux[1] = [z, z - cars * L, 0.0, 0.0]
    for i, k in enumerate(lamp_origins):
        c.lamp(i, k + [0.0, 0.0, z], (2.17, 3.36, 5.47), 0.109, 0.021)
    return z
