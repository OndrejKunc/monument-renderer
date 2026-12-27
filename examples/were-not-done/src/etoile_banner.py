"""The large, vertically suspended standard below the crossing.

First frame shares the bolt circle and projected radius of the previous
enamelled hub. In the following gust the free edge crosses the arch.
"""

from form import *
from abbey_detail import rods, dress

WIDTH = 12.42
DROP = 1.5 * WIDTH
TOP = 26.311
AXIS = 2.171
CENTRE = TOP - DROP * 0.5
DAIS = 0.447
HALYARD = mat("35394b", 0.711, 0.316, 0.0, 0.07, 161)
BRAID = mat("a98652", 0.726, 0.377, 0.0, 0.071, 162)
CANVAS = mat("163c9a", 0.017, 0.61, 0.0, 0.017, 275)


@lru_cache(None)
def silk(level):
    px = (191, 122, 45)[level]
    h, x = np.mgrid[0.0 : 1.0 : complex(0, round(px * 1.5)), 0.0 : 1.0 : complex(0, px)]
    return surface((x - 0.5) * WIDTH, (h - 0.5) * DROP, 0.0)


def suspension(s, level=0):
    s.add(silk(level), T(0.0, CENTRE, AXIS), CANVAS)
    if level > 1:
        return
    q = T(0.0, TOP, AXIS)
    rods(s, q, (-6.679, 0.137, 0.0), (6.679, 0.137, 0.0), 0.067, HALYARD, 16)
    for k in (-1, 1):
        dress(s, q, (k * 6.677, 0.137, 0.0), (0.137, 0.157, 0.171), HALYARD, 0.041)
        rods(s, q, (6.578 * k, 0.137, 0.0), (7.473 * k, -0.223, 0.0), 0.041, HALYARD)
    # Rim y=21.88, radius 7.31. Two equal falls per rail segment with
    # toggles, eyelets and a cable terminating inside the real vault.
    for x in (-5.191, -3.513, 0.0, 3.513, 5.191):
        ceiling = 21.88 + sqrt(7.31**2 - x * x) - TOP + 0.183
        rods(s, q, (x, 0.127, 0.0), (x, ceiling, 0.0), 0.0243, HALYARD)
        rods(s, q, (x, 0.191, 0.0), (x, 0.371, 0.0), 0.0411, BRAID)
    for x in np.linspace(-WIDTH * 0.5 + 0.039, WIDTH * 0.5 - 0.039, 21):
        a = q @ T(x, 0.069, 0.0)
        s.add(rim(0.191, 16, 6), a @ Z(pi * 0.5) @ S(0.142, 0.141, 0.113), BRAID)
        dress(s, a, (0.0, -0.061, 0.0), (0.057, 0.041, 0.087), BRAID)
        s.add(ball(9, 6), a @ T(0.0, -0.06, 0.049) @ S(0.021, 0.017, 0.014), HALYARD)


def first_turn(c):
    k = int(c.tall)
    radius = WIDTH / 3.0
    d0 = 18.4 + 5.6 * k
    half = atan(radius / ((0.43 if k else 0.75) * d0))
    u = sat((c.u - 1.0 / 70.0) / (1.0 - 1.0 / 70.0))
    gust = smooth(0.03, 0.87, u)
    whole = 1.0 - (1.0 - u) ** 1.37
    alpha = 0.41 * whole
    d = d0 + (4.447 + 6.811 * k) * u**1.399
    eye = (d * sin(alpha), CENTRE + DAIS - 5.176 * whole, AXIS + d * cos(alpha))
    target = (0.241 * gust, CENTRE + DAIS - 1.11 * whole, AXIS + 0.611 * gust)
    c.camera(
        eye,
        target,
        half * 2.0 / rad + 12.7 * whole,
        -3.161 * sin(2.1 * u),
        aperture=0.052,
        near=0.187,
    )
