"""Lighting of the limestone piers and the Champs-Élysées."""

from space import *
from city import evening


def illuminate(c):
    evening(c, 0.961)
    t = c.t
    c.key = (0.331, 0.77, 1.673)
    c.sun = (-0.466, 0.407, -0.811)
    c.sunSize = 0.0
    c.ambient = 0.351
    c.sky = (0.0013, 0.0041, 0.018)
    c.horizon = (0.036, 0.073, 0.161)
    c.fog = (0.017, 0.029, 0.071)
    c.stars = 0.297
    c.cloud = 0.681
    c.density = 0.002317
    c.bloom = 0.681
    c.exposure = 0.537
    c.env = 0.371
    c.rays = 0.071
    c.shadow = (0.0, 21.0, 0.0, 36.0)
    c.type = 270.0
    c.aux[1, 0] = 0.573
    c.contrast = 1.103
    c.shutter = 0.411
    # Stage floor across the western side. Keep the beam crossing low on
    # the reliefs, with independent area shadows from the two main lights.
    up = 0.917 + 0.141 * c.pulse + smooth(78.781, 79.44, t) * 0.171
    c.aux[0, 1] = up
    c.lamp(0, (-22.731, 2.117, 20.313), v([1067.0, 536.0, 191.0]) * up, 2.417, 0.000327)
    c.lamp(1, (8.215, 2.073, 19.711), v([773.0, 409.0, 171.0]) * up, 2.397, 0.000327)
    c.lamp(2, (-34.171, 29.757, 34.311), v([1091.0, 743.0, 381.0]) * up, 5.641, 0.00037)
    c.lamp(3, (31.817, 34.141, 23.771), v([911.0, 773.0, 574.0]) * up, 5.331, 0.000131)
    c.lamp(4, (7.421, 21.0, 3.931), (84.0, 116.0, 193.0), 1.731, 0.000083)
    c.lamp(5, (-1.0, 17.63, -9.173), v([339.0, 519.0, 919.0]) * up, 2.131, 0.00049)
    if c.name == "hoist":
        c.lamp(0, (-7.431, 12.611, 3.719), (219.0, 123.0, 39.0), 1.34, 0.0)
        c.lamp(1, (8.215, 2.073, 19.711), (116.0, 61.0, 29.0), 2.397, 0.000327)
        c.lamp(2, (-34.171, 29.757, 34.311), (241.0, 164.0, 91.0), 5.641, 0.00037)
        c.lamp(3, (31.817, 34.141, 23.771), (237.0, 191.0, 151.0), 5.331, 0.000131)
        c.lamp(4, (7.421, 21.0, 3.931), (122.0, 171.0, 276.0), 1.731, 0.000083)
        c.lamp(5, (-1.0, 17.63, -9.173), (63.0, 97.0, 179.0), 2.131, 0.00049)
        c.shadow = (0.0, 16.913, 2.71, 14.613)
    elif c.name in ("vault", "avenue", "standards", "chorale"):
        c.shade(0, 0.37, (-14.86, 14.331, 11.181), 14.117)
        c.shade(1, 0.37, (14.86, 14.331, 11.181), 14.117)
