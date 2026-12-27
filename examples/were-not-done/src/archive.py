"""Record, horn, reading room, armillary. Leave a single point for the phone glass."""

from functools import partial
from edit import Shot, camera, orbit
from armillary import *


def replay(c):
    tall = c.tall
    u = c.u
    micro = c.name == "needle"
    c.type = 420.0
    c.sun = (-0.74, 0.351, -0.377)
    c.key = (5.117, 3.8, 1.97)
    c.sky = (0.061, 0.117, 0.211)
    c.horizon = (0.217, 0.159, 0.133)
    c.fog = (0.041, 0.023, 0.013)
    c.interior = 1.0
    c.probe = (1, 0.569, 0.136)
    c.yaw = -0.13
    c.env = 0.38
    c.exposure = 0.69
    c.ambient = 0.63
    c.penumbra = 0.027
    c.density = 0.007
    c.dust = 0.006
    c.rays = 0.127
    c.contrast = 1.097
    c.aux[1] = [1.0, 0.817, 1.0, 1.0]
    c.bloom = 0.927
    c.pivot = 0.211 if micro else 0.0
    off = v((0.0, 0.0, 61.78))
    c.lamp(0, off + v((-1.741, 2.233, -1.62)), (24.34, 11.917, 3.986), 0.715, 0.004)
    c.lamp(1, off + v((2.497, 1.71, 2.76)), (17.91, 8.86, 3.83), 0.211, 0.002)
    c.lamp(2, off + v((-2.51, 0.919, 1.61)), (2.817, 4.831, 7.917), 0.416, 0.002)
    c.lamp(3, (-25.73, 24.136, 43.972), (1384.0, 721.0, 394.0), 2.471, 0.0007)
    c.lamp(4, (24.73, 24.136, 27.772), (216.0, 451.0, 878.0), 2.241, 0.0007)
    c.lamp(5, SUN_PT, (939.0, 473.0, 141.0), 1.731, 0.0006)
    if micro:
        c.shadow = (0.645, 0.25, 0.771 + 61.78, 1.177)
        c.lamp(2, off + v((0.947, 0.411, 0.043)), (0.314, 0.191, 0.107), 0.031, 0.0)
        c.lamp(0, off + v((-0.017, 0.817, 1.23)), (1.742, 0.913, 0.437), 0.145, 0.009)
        c.lamp(1, off + v((1.67, 0.316, 0.073)), (0.91, 1.17, 1.89), 0.066, 0.001)
        c.exposure = 0.616
        c.reflections = 0.754
        c.bounce = 0.47
        c.probe = (1, 0.264, 0.137)
        st = ((0.874, 0.217, 1.414), (0.643, 0.047, 0.78), 43.0 if tall else 27.0, -3.0)
        en = ((-1.118, 0.486, 2.747), (0.587, 0.135, 0.769), 33.0 if tall else 22.0, 1.4)
        camera(
            c, st, en, u * 0.571 + u * u * 0.429, aperture=0.012 + 0.015 * u, near=0.008, far=281.0
        )
        c.focus = float(
            np.dot(
                unit(c.target - c.eye),
                v((0.644, 0.033 + 0.411 * smooth(0.46, 0.93, u), 0.791)) - c.eye,
            )
        )
        c.lamp(3, (0.563, 0.078, 62.621), (0.0071, 0.0029, 0.00087), 0.0008, 0.0)
        c.lamp(4, (0.731, 0.131, 62.603), (0.0038, 0.0031, 0.0027), 0.015, 0.0)
    else:
        c.shadow = (0, 1.5, 61.78, 7.471)
        st = ((-7.911, 4.443, 8.31), (-0.397, 1.623, 0.0), 64.0 if tall else 38.71, -4.0)
        en = ((-1.246, 3.963, 15.731), (-0.237, 1.271, -0.17), 58.0 if tall else 34.21, 0.6)
        camera(c, st, en, aperture=0.271, near=0.033, far=381.0)
    c.eye += off
    c.target += off
    c.shade(0, 0.61)
    c.shade(1, 0.46)


def memory(c):
    tall = c.tall
    t = c.t
    u = c.u
    wide = c.name == "gallery"
    c.type = 421.0 if wide else 422.0
    dim = 1.0 - smooth(119.721, 120.851, t)
    c.aux[1] = [dim, 1.17 * dim, 0.0, 0.0]
    c.sun = (-0.724, 0.931, -0.241)
    c.key = v([5.7, 3.4, 1.66]) * dim
    c.sky = (0.074, 0.12, 0.233)
    c.horizon = (0.163, 0.126, 0.127)
    c.fog = v((0.031, 0.057, 0.123)) * (0.044 + 0.956 * dim)
    c.interior = 1.0
    c.probe = (1, 0.42 * (0.091 + 0.909 * dim), 0.127 * dim)
    c.yaw = -0.137
    c.env = 0.391 * dim + 0.013
    c.exposure = 0.723
    c.ambient = 0.61 * (0.163 + dim * 0.837)
    c.penumbra = 0.019
    c.density = 0.0043
    c.dust = 0.0
    c.rays = 0.013
    c.contrast = 1.101
    c.shadow = (0.0, 19.367, -56.183, 98.71) if wide else (0.0, 11.714, -62.0, 23.541)
    c.bloom = 0.881
    c.lamp(0, SUN_PT, v((287.81, 122.0, 41.911)) * (0.001 + 0.999 * dim), 1.861, 0.003)
    for k, z in enumerate([20.0, -45.0, -117.0]):
        c.lamp(k + 1, (-29.71, 28.391, z), v((1841.0, 913.0, 331.0)) * dim, 4.131, 0.0006)
    c.lamp(4, (31.717, 48.713, -46.129), v((1103.0, 1486.0, 2736.0)) * dim, 4.123, 0.0003)
    c.lamp(5, (0.0, 13.3, -88.71), v((1107.0, 436.0, 156.0)) * dim, 4.75, 0.00034)
    if wide:
        st = ((-14.53, 17.04, 45.86), (1.713, 30.29, -63.811), 76.0 if tall else 52.11, -2.0)
        en = ((5.831, 10.216, 14.279), (0.0, 14.761, -62.0), 74.116 if tall else 49.82, 0.81)
        camera(c, st, en, u, aperture=0.432, near=0.23, far=537.0)
        c.shade(2, 0.913, radius=62.0)
        c.lens_grade = 0.133
    else:
        p = v(SUN_PT)
        dolly = 1.0 - (1.0 - u) ** 1.39
        f = 67.1 if tall else 39.711
        orbit(
            c,
            p,
            p,
            (21.0, -4.0),
            (53.613 if tall else 62.83, 39.96 if tall else 54.961),
            (9.312, 11.714),
            (f, f),
            (-5.4, 0.0),
            dolly,
            aperture=0.382,
            near=0.21,
            far=501.0,
        )
        c.eye[2] -= 62.0
        c.focus = float(norm(c.target - c.eye)[0])
        c.opacity = 1.0


room = partial(records, False)
cut_w = (
    [
        Shot(116.32, "needle", records, replay, 14, 0.401),
        Shot(117.451, "stories", records, replay, 13, 0.44),
        Shot(118.394, "gallery", room, memory, 13, 0.45),
        Shot(119.747, "armillary", room, memory, 13, 0.461),
    ],
    120.98,
)
