"""A distant second vehicle on a nearly parallel orbit. Its small-angle
silhouette retains the dish, lower antenna cluster and eight open leaves.
"""

from satcom_array import *


REFERENCE = v([163.403, -35.4, 27.0])
FOLLOW = v([0.077, -0.004, 0.017])


def location(c):
    return REFERENCE + (c.t - 159.861) * FOLLOW


def partner(s, attitude):
    root = s.parent

    def pose(c):
        return T(location(c)) @ attitude(c.t) @ Z(-0.237) @ Y(0.31) @ X(-0.113)

    s.under(s.group(pose))
    s.box((0.0, 0.0, 0.0), (2.561, 2.573, 2.211), gold_foil, 0.031)
    s.box((0.0, 0.0, 1.161), (2.357, 2.36, 0.137), gold_foil, 0.047)
    s.box((0.57, 0.571, 1.271), (0.974, 0.957, 0.131), ceramic, 0.037)
    s.add(panel(), T(0.57, 0.631, 1.343) @ S(0.791, 0.527, 1.0), badge)
    s.cyl((-0.39, -0.517, 1.457), 0.516, 0.661, liner, X(pi * 0.5), n=19)
    s.cyl((-0.39, -0.517, 1.794), 0.461, 0.091, iridium, X(pi * 0.5), n=19)
    s.cyl((-0.39, -0.517, 1.847), 0.367, 0.041, quartz, X(pi * 0.5), n=19)
    s.cyl((0.0, -1.471, 0.0), 0.884, 0.373, silver, n=17)
    s.add(drum(9, 0.0), T(0.0, -1.714) @ polar(11, 0.647) @ S(0.14, 0.347, 0.14), ceramic)
    s.cyl((0.671, 1.713, -0.497), 0.119, 0.913, liner, n=11)
    dish = frame3((-0.647, 1.194, 1.757), (-0.211, 0.074, 1.0))
    t = dish @ X(pi * 0.5)
    q = np.linspace(0.001, 0.917, 11)
    s.add(lathe(np.stack([q, q * q / (4.0 * 0.623)], axis=-1), 34, smoothness=True), t, plate)
    s.add(drum(28, 0.0), t @ T(0.0, -0.261) @ S(0.171, 0.537, 0.171), liner)
    s.add(rim(0.019, 34, 6), t @ T(0.0, 0.339) @ S(0.917), brushed)
    strut(s, t @ polar(3, 0.0), (0.0, 0.337, 0.84), (0.0, 0.713, 0.081), 0.021, liner, 7)
    s.add(drum(13, 0.0), t @ T(0.0, 0.76) @ S(0.093, 0.241, 0.093), gilding)
    for k in (-1, 1):
        m = T(k * PIVOT_X, PIVOT_Y, PIVOT_Z) @ S(k, 1.0, 1.0) @ X(-0.354)
        s.add(drum(13, 0.011), m @ T(-0.171) @ Z(pi * 0.5) @ S(0.211, 0.517, 0.211), silver)
        for j in (-1, 1):
            strut(s, m, (0.0, 0.17 * j, 0.0), (0.61, 0.79 * j, 0.0), 0.037, silver, 7)
        for i in range(4):
            first = 0.577 if not i else 0.031
            span = LENGTH_LEAF - 0.031 - first
            t = m @ T(LENGTH_LEAF * i + first + 0.5 * span, 0.0, PIN)
            s.add(cube(0.0), t @ S(span, HEIGHT, 0.081), liner)
            coat = finish("1d4187", 0.47, 0.167, 400, 20.0 if i else 15.0, 28.0)
            for j in (-1, 1):
                m1 = t @ T(0.0, 0.0, j * 0.043) @ S(span - 0.093, HEIGHT - 0.093, 1.0)
                s.add(panel(), m1, coat, extra=(1.0, i, 0.0, 0.0))
                s.add(cube(0.0), t @ T(0.0, 0.5 * j * HEIGHT) @ S(span, 0.031, 0.083), brushed)
    s.under(root)
