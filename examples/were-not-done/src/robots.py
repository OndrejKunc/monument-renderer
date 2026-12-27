"""The inspection line slows to a halt on the fifth word of the second line.
The quiet macro shot and the entrance to the hall of history meet at a point of light.
"""

from edit import Shot, orbit, camera
from optobus import port, handshake
from calibration import *


def lights(c, offset, large=False):
    c.type = 382.0
    t = c.t
    stop = smooth(115.347, 115.435, t) if t < 125 else 1.0 - smooth(136.87, 137.141, t)
    run = 1.0 - stop
    alert = stop * (1.0 - smooth(115.702, 116.062, t)) if t < 125 else stop * 0.12
    power = 0.45 + 0.55 * run
    c.key = v((1.611, 3.126, 6.17)) * (0.44 + 0.56 * run)
    c.sun = (0.327, 0.613, -0.81)
    c.sky = (0.041, 0.076, 0.133)
    c.horizon = (0.106, 0.151, 0.194)
    c.fog = (0.013, 0.028, 0.044)
    c.interior = 1.0
    c.shadow = (offset, -0.813, 0, 9.94 if large else 4.93)
    c.density = 0.024 if large else 0.031
    c.probe = (3, 0.292 * power, 0.18 * power)
    c.yaw = -0.17
    c.env = 0.34
    c.exposure = 0.713
    c.bloom = 0.861
    c.dust = 0.0
    c.ambient = 0.46 * power
    c.aux[1] = [0.962, 0.891 * run, 0.973 * alert, run + 0.026 * (1.0 - run)]
    c.contrast = 1.097
    c.penumbra = 0.031
    c.rays = 0.027
    c.focal_spread = 1.1
    c.vignette = 1.221
    c.lamp(0, (-1.85 + offset, 1.44, 0.925), v((3.43, 5.68, 9.17)) * power, 0.83, 0.001)
    c.lamp(
        1, (2.27 + offset, 0.64, -1.873), v((15.13, 5.72, 2.79)) * (0.68 + 0.32 * run), 0.37, 0.003
    )
    c.lamp(
        2,
        (-0.87 + offset, -1.076, 1.84),
        v((0.877, 1.33, 1.96)) * run + v((1.311, 0.116, 0.016)) * alert,
        0.39,
        0.0,
    )
    c.lamp(3, (-9.71, 2.44, -1.98), v((7.617, 17.713, 35.63)) * power, 0.672, 0.003)
    c.lamp(4, (7.314, 1.637, 2.571), v((6.171, 14.611, 21.118)) * power, 0.672, 0.001)
    c.lamp(5, (offset + 0.166, -0.218, -6.717), v((13.71, 23.911, 39.87)) * power, 1.072, 0.009)
    if c.name == "hold":
        c.exposure *= 1.0 - 0.643 * smooth(115.664, 116.276, t)
        c.lamp(
            3,
            (offset - 0.48, 0.02, 4.27),
            v((13.461, 6.571, 1.72)) * smooth(115.846, 116.311, t),
            0.114,
            0.0,
        )
    if large:
        c.lamp(0, (-2.971 + offset, 2.627, 4.361), v((14.31, 26.26, 43.97)) * power, 1.731, 0.001)
        c.lamp(4, (12.16, 3.716, 4.116), v((21.173, 38.94, 58.138)) * power, 1.414, 0.001)
    c.shade(0, 0.63, radius=5.81 if large else 2.71)
    c.shade(1, 0.73, radius=3.63)


def inspection(c):
    tall = c.tall
    u = c.u
    t = c.t
    x = belt(t)
    o = v([x, 0.0, 0.0])
    lights(c, x, c.name == "calibration")
    if c.name == "detect":
        c.shadow = (x + 0.381, -0.978, -0.13, 2.823)
        st = ((3.731, -2.253, 0.397), (0.529, -1.551, -0.197), 39.0 if tall else 21.0, -17.0)
        en = ((4.303, -0.478, 1.046), (0.679, -0.321, -0.136), 43.0 if tall else 27.0, -3.0)
        camera(c, st, en, u, aperture=0.041, far=266.0)
        c.eye += o
        c.target += o
    elif c.name == "awake":
        q = 1.0 - (1.0 - u) ** 1.493
        orbit(
            c,
            (0, -0.271, 0.039),
            (0, -0.61, 0.14),
            (28.0, -13.0),
            (5.263, 7.819),
            (0.36, -1.179),
            (52.0, 47.6) if tall else (28.4, 29.3),
            (-3.3, 1.26),
            q,
            aperture=0.112,
            far=234.0,
        )
        c.eye += o
        c.target += o
        aim = (motion(t) @ v([0, 0.096, 0.974, 1]))[:3] + o
        c.focus = float(np.dot(unit(c.target - c.eye), aim - c.eye))
    elif c.name == "calibration":
        if tall:
            st = ((10.071, -1.916, 4.724), (0.121, -1.813, 0.0), 53.0, -2.0)
            en = ((20.471, 2.433, 5.726), (5.913, -1.836, -0.076), 52.0, 0.37)
        else:
            st = ((12.779, -2.16, 6.64), (0.161, -1.716, 0.0), 27.98, -3.0)
            en = ((21.861, 3.712, 9.371), (4.923, -1.884, -0.177), 28.21, 0.23)
        camera(c, st, en, u, aperture=0.103, near=0.09, far=217.0)
        c.focus = float(
            np.dot(
                unit(c.target - c.eye),
                v((x + PITCH * smooth(0.28, 0.92, u), -0.413, 0.911)) - c.eye,
            )
        )
    else:
        orbit(
            c,
            (0, -0.397, 0.189),
            (0, -0.463, 0.371),
            (-8.0, 4.0),
            (7.43, 4.943),
            (-0.676, 0.419),
            (46.7, 51.61) if tall else (26.47, 30.41),
            (1.2, -0.92),
            aperture=0.097,
            far=218.0,
        )
        c.eye += o
        c.target += o
        aim = (motion(t) @ v([0, 0.073, 1.09, 1]))[:3] + o
        c.focus = float(np.dot(unit(c.target - c.eye), aim - c.eye))


cut_v = (
    [
        Shot(111.195, "handshake", port, handshake, 12, 0.471),
        Shot(112.18, "detect", assembly, inspection, 13, 0.414),
        Shot(112.717, "awake", assembly, inspection, 13, 0.446),
        Shot(113.961, "calibration", assembly, inspection, 14, 0.413),
        Shot(115.10, "hold", assembly, inspection, 14, 0.441),
    ],
    116.32,
)
