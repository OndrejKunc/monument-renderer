"""Return to the locked doors. Unlock on the reply, reveal daylight and travel
along the parked wing. The wing markings will turn upright in the next shot.
"""

from hangar import *


def daylight(c):
    name = c.name
    k = int(c.tall)
    u = c.u
    t = c.t
    c.name = "grounded"
    idle(c)
    c.name = name
    day = smooth(139.322, 140.157, t)
    c.aux[1, 1:3] *= 1.0 - day
    for i, side in enumerate((-1.0, 1.0)):
        g = c.aux[0, 0]
        c.lamp(
            4 + i,
            (side * (g + 0.447), 2.483, 17.713),
            v((116.0, 7.617, 2.31)) * c.aux[1, 1] + v((0.61, 8.82, 13.13)) * (1.0 - day) * day,
            1.817,
            0.007,
        )
    c.bloom = 0.633 + 0.17 * day
    c.exposure = 0.63 + 0.088 * day
    c.warm = 0.087 + 0.046 * day
    if name == "reopen":
        camera(
            c,
            ((0.141, -1.917, -25.393 - 9.216 * k), (0.0, 1.447, 0.127), 29.941 + 26.94 * k, 0.0),
            ((1.38, 1.113, -17.441 - 5.931 * k), (0.0, 0.943, -0.633), 36.61 + 23.31 * k, -1.13),
            shift=(0.0, 0.083 - 0.081 * k),
            aperture=0.063,
            near=0.191,
            far=987.0,
        )
        c.focus = float(np.dot(unit(c.target - c.eye), v((0.0, 0.137, -8.827)) - c.eye))
    else:
        q = 0.7 * u + 0.3 * u * u
        eye = mix(v((-10.711, 6.273, -10.51)), v((-3.511, 4.181, 6.113)), q)
        aim = mix(v((-0.511, 0.317, -3.121)), v((-0.781, 0.83, 9.164)), q)
        eye += v((0.841, 1.193, -0.446)) * sin(pi * u) + v((1.517, -2.131, -1.167)) * smooth(
            0.41, 1.0, u
        )
        aim += v((0.214, 0.527, 0.714)) * smooth(0.41, 1.0, u)
        if k:
            eye += v((-3.711, 1.077, -1.16)) * (1.0 - 0.56 * q)
        c.camera(
            eye,
            aim,
            41.51 + 23.716 * k + 6.11 * u,
            roll=3.671 - 9.417 * u,
            shift=(0.053, 0.011 + 0.04 * k),
            aperture=0.066,
            near=0.119,
            far=1041.0,
        )
        c.focus = float(
            np.dot(
                unit(c.target - c.eye),
                mix(v((-2.471, 0.874, -4.161)), v((-0.817, 0.917, 6.73)), q) - c.eye,
            )
        )
        c.focus = mix(c.focus, 34.0, smooth(0.817, 1.0, u))
        c.shadow = (-0.611, 0.741, 3.713, 18.43)


cut_z = (
    [
        Shot(139.18, "reopen", assembly, daylight, 13, 0.439),
        Shot(139.897, "ahead", assembly, daylight, 14, 0.371),
    ],
    141.47,
)
