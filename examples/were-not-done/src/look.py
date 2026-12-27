from form import *


def midnight(c, energy=1, warm=0):
    c.sun = (-0.5, 0.57, -0.72)
    c.key = v((6.3, 4.7, 2.5)) * energy
    c.sky = (0.004, 0.012, 0.029)
    c.horizon = (0.042, 0.088, 0.155)
    c.fog = (0.026, 0.061, 0.116)
    c.exposure = 0.77
    c.density = 0.034
    c.sunSize = 0.0
    c.rays = 0.25
    c.cloud = 0.26
    c.env = 0.53
    c.ambient = 0.46
    c.bloom = 0.64
    if warm:
        c.horizon = (0.17, 0.063, 0.021)
        c.fog = (0.118, 0.052, 0.019)


def boreal(c):
    c.sun = (0.3, 0.24, -1)
    c.key = (6.8, 4.1, 1.98)
    c.sky = (0.016, 0.052, 0.10)
    c.horizon = (0.66, 0.58, 0.44)
    c.fog = (0.24, 0.32, 0.4)
    c.density = 0.009
    c.exposure = 0.77
    c.cloud = 0.87
    c.env = 0.6
    c.sunSize = 1.5
    c.bloom = 0.66


def dark_steel():
    return mat("41424c", 0.84, 0.39, 0.0, 0.54)


def ancient(color="a77643"):
    return mat(color, 0.85, 0.39, 0, 0.61, 1)


def carrara():
    return mat("d5c6b1", 0.04, 0.47, 0, 0.54, 2)
