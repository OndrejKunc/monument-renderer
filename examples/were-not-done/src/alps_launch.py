"""A 28 m crew-transfer catamaran. Water, wake and vessel share a heading.
Each demi-hull contributes three samples to an area-weighted buoyancy plane.
"""

from form import *
from nordwaves import heights

NAVY = mat("112940", 0.271, 0.31, 0.0, 0.19)
BOOT = mat("aa3221", 0.142, 0.42, 0.0, 0.18)
RUBBER = mat("101721", 0.096, 0.62, 0.0, 0.38)
DAY = mat("f16818", 0.241, 0.33, 0.083, 0.15)
TOP = mat("f7f6ec", 0.17, 0.339, 0.0, 0.134)
VIEW = mat("102f45", 0.743, 0.176, 0.0, 0.047)
BEAM, LENGTH, SPEED, YAW = 10.4, 28.0, 10.7, 1.184


def track(t):
    d = SPEED * (t - 36.34)
    return 31.7 + sin(YAW) * d, -187.0 + cos(YAW) * d


def service(c):
    c.aux[3] = (*track(c.t), YAW, LENGTH)
    c.aux[4] = (BEAM, SPEED, 0.0, 0.0)


def heave(c):
    x, z = track(c.t)
    a = np.array([[-3.72, v] for v in (-8.31, 0.0, 8.31)] + [[3.72, v] for v in (-8.31, 0.0, 8.31)])
    world = a @ Y(YAW)[[0, 2]][:, [0, 2]].T + np.array((x, z))
    waves = heights(world, c.t, 0.35).reshape(2, 3)
    pitch = atan(float((waves[:, 0] - waves[:, 2]).mean()) / 16.62)
    roll = atan(float((waves[1] - waves[0]).mean()) / 7.44)
    return T(x, float(waves.mean()), z) @ Y(YAW) @ Z(roll * 0.842) @ X(pitch - 0.017)


def pontoon(s, x):
    # Hard-chine alloy bows pierce the oncoming sea below the platform deck.
    stations = v(
        [
            [-13.4, 1.19, 0.863],
            [-8.0, 1.41, 0.917],
            [4.0, 1.44, 0.933],
            [9.1, 1.36, 0.891],
            [11.3, 0.982, 0.794],
            [13.07, 0.544, 0.613],
            [13.87, 0.041, 0.039],
        ]
    )
    z, w, t = stations.T[:, :, None]
    for y0, w0, y1, w1, coat in [
        (-1.91, 0.083, -1.34, 0.57, BOOT),
        (-1.34, 0.57, 0.073, 0.827, BOOT),
        (0.073, 0.827, 0.441, 0.904, NAVY),
        (0.441, 0.904, 1.88, 1.0, NAVY),
        (1.88, 1.0, 1.97, 1.0, TOP),
        (1.97, 1.0, 2.74, 1.0, NAVY),
    ]:
        for sign in (-1, 1):
            s.add(
                surface(
                    x + w * sign * v([w0, w1]), v([y0, y1]), z + (1.0 - t) * v([y0, y1]) * 0.113
                ),
                I,
                coat,
            )
    s.box((x, 0.706, -13.37), (2.261, 4.14, 0.14), NAVY)
    s.box((x, 1.24, -13.631), (2.047, 2.528, 0.471), RUBBER)
    s.box((x, 0.774, -13.971), (1.143, 0.718, 0.425), gun)


def tender(s):
    s.under(s.group(heave))
    for sign in (-1.0, 1.0):
        x = 3.72 * sign
        pontoon(s, x)
        s.box((4.94 * sign, 2.32, -1.0), (0.471, 1.06, 24.71), NAVY)
        s.box((5.189 * sign, 2.33, -0.77), (0.174, 0.463, 24.04), RUBBER)
        s.box((5.097 * sign, 2.74, -0.96), (0.101, 0.191, 24.181), DAY)
    s.box((0.0, 2.237, -0.651), (10.1, 0.94, 25.69), NAVY, 0.047)
    s.box((0.0, 2.713, -0.431), (9.974, 0.178, 25.396), steel)
    s.box((0.0, 2.541, 12.41), (8.263, 1.05, 2.65), NAVY, 0.103)
    s.box((0.0, 2.21, 13.71), (6.691, 2.04, 0.637), RUBBER, 0.081)
    for x in (-2.32, -1.13, 0.0, 1.13, 2.32):
        s.box((x, 2.11, 14.0), (0.721, 2.16, 0.241), RUBBER)
    s.box((0.0, 4.11, -0.641), (7.7, 2.71, 12.6), TOP, 0.047)
    s.box((0.0, 5.46, -0.56), (7.93, 0.273, 12.971), DAY)
    s.box((0.0, 6.38, 1.74), (6.863, 1.67, 6.17), DAY, 0.094)
    s.box((0.0, 7.59, 1.89), (7.224, 0.31, 7.043), TOP, 0.083)
    for sign in (-1.0, 1.0):
        for z in np.arange(-5.83, 5.17, 1.59):
            s.box((3.86 * sign, 4.26, z), (0.081, 1.04, 1.29), VIEW, 0.095)
        for z in (-0.41, 1.01, 2.431, 3.851):
            s.box((3.431 * sign, 6.856, z), (0.151, 1.083, 1.281), VIEW, 0.026, Z(-0.103 * sign))
        for z in np.arange(-12.61, 12.0, 1.431):
            s.cyl((4.79 * sign, 3.259, z), 0.044, 0.98, TOP, n=7, b=0)
        for y in (3.341, 3.767):
            s.link((4.79 * sign, y, -12.63), (4.79 * sign, y, 11.741), 0.043, TOP, 7)
        for z in (-7.66, -10.04):
            s.cyl((sign * 2.821, 3.174, z), 0.38, 1.63, TOP, X(pi / 2), 12)
            s.box((sign * 2.821, 3.16, z), (0.81, 0.914, 0.334), DAY)
        for z in (-5.611, -1.21, 4.24):
            s.hoop((4.887 * sign, 3.559, z), 0.367, 0.099, DAY, Z(pi / 2), 26)
        s.cyl(
            (3.116 * sign, 7.947, 3.66),
            0.119,
            0.32,
            lit("26ff8b" if sign == 1.0 else "ff4431", 18.0),
            n=8,
        )
        s.link((sign * 2.72, 7.72, 0.0), (sign * 2.72, 10.971, 0.31), 0.031, steel, 6)
    for x in np.arange(-2.828, 3.41, 1.421):
        s.box((x, 6.844, 4.821), (1.269, 1.19, 0.12), VIEW, 0.026, X(0.166))
    s.box((0.0, 7.267, 1.723), (6.8, 0.416, 6.31), DAY)
    s.box((0.0, 7.981, 0.163), (3.941, 0.271, 1.34), TOP)
    s.cyl((0.0, 9.2, 0.0), 0.191, 2.79, TOP)
    s.cyl((0.0, 10.671, 0.0), 0.191, 0.481, lit("ffc58c", 22.0))
    s.link((-1.719, 9.33, 0.0), (1.719, 9.33, 0.0), 0.094, TOP, 8)
    s.add(
        cube(0.061, 2), lambda c: T(0.0, 10.04, 0.0) @ Y(3.616 * c.t) @ S(2.917, 0.174, 0.391), TOP
    )
    s.cyl((0.0, 8.06, 3.04), 0.47, 0.72, TOP)
    s.add(ball(14, 7), T(y=8.32, z=3.04) @ S(0.47), TOP)
    s.box((-1.5, 3.83, -8.2), (1.06, 2.25, 1.1), DAY)
    s.beam((-1.5, 4.81, -8.2), (0.0, 5.73, -10.7), 0.53, 0.61, DAY)
    s.beam((0.0, 5.73, -10.7), (1.8, 4.22, -12.41), 0.52, 0.47, DAY)
    s.box((0.0, 3.14, -11.41), (4.14, 0.736, 2.14), NAVY)
    s.under(0)
