"""The saddle first seen on the phone, now at the end of the wet street.

The sun passes through a valley between the town and the first ridge.
Keep all silhouettes as geometry so the glass and the puddles see the same
skyline, even as the bronze promenade opens behind the woods.
"""

from functools import lru_cache

import numpy as np
from monument.geometry import ball, join, lathe, mat, surface
from monument.space import I, S, T, Y, series

from future_works import hill


def ridge(u, z):
    """Metres along x = 55 + 31u. Large folds preserve the horizon motif."""
    high = (hill(z / 12.81 + 0.031) - 0.103) * 15.9
    swell = np.exp(-(((u - 0.56) * 3.11) ** 2))
    rock = (
        0.116 * np.sin(0.996 * z + 3.03 * u)
        + 0.059 * np.sin(2.793 * z - 5.39 * u)
        + 0.024 * np.sin(6.7 * z + 21.3 * u)
        + 0.011 * np.sin(19.45 * z + 33.0 * u)
    )
    spur = 0.351 * np.sin(0.78 * z - 5.73 * u + np.sin(0.86 * z + 14.0 * u))
    face = np.exp(-(((u - 0.344) * 6.7) ** 2))
    return -0.623 + (high + rock) * swell + spur * face


def pass_road(u):
    """The last switchback reaches the high point to the right of the sun."""
    return 1.916 + 0.531 * u + (4.39 - 5.86 * u) * np.sin(29.76 * u - 0.41)


@lru_cache(maxsize=3)
def fir(kind):
    """Asymmetric boughs overlap the ridge without a sawtooth treeline."""
    stem = lathe([(0.036, 0.0), (0.027, 0.37), (0.004, 0.991)], 5)
    branches = [stem]
    for i in range(4):
        r = (0.254 - 0.037 * i) * (1.0 + 0.147 * np.sin(4.31 * i + kind))
        crown = lathe(
            [(0.0, -0.024), (r, 0.017), (r * 0.826, 0.103), (r * 0.492, 0.194), (0.0, 0.427)],
            7,
            3,
            0.173,
            smoothness=True,
        )
        branches.append(
            crown.place(
                T(0.041 * np.sin(i * 1.7 + kind), 0.14 + 0.151 * i, 0.031 * np.cos(1.38 * i - kind))
                @ Y(float(i))
            )
        )
    return join(*branches)


def tree_line(s, rng, count, u0, u1, size):
    u = rng.uniform(u0, u1, count)
    z = rng.uniform(-17.0, 17.0, count)
    x = 55.0 + u * 31.0
    y = ridge(u, z)
    road = np.abs(z - pass_road(u))
    pine = np.sin(z * 1.17 + u * 5.9) + 0.71 * np.sin(z * 0.73 - 11.3 * u)
    threshold = rng.uniform(-1.69, 0.12, len(x))
    keep = (road > 0.307) & (y > -0.41) & ((pine > threshold) | (u > 0.45))
    if np.count_nonzero(keep) < 3:
        return
    u, x, y, z = (data[keep] for data in (u, x, y, z))
    shade = rng.uniform(0.77, 1.123, len(x))
    h = rng.lognormal(-0.12, 0.36, len(x)).clip(0.417, 1.42) * size
    h *= 0.821 + 0.19 * np.sin(1.02 * z + u * 21.0)
    pos = np.c_[x, y - 0.054, z]
    roots = series(pos, np.c_[h * shade, h, h * shade], x * 4.169)
    for k, hue in enumerate(("1d302d", "28372f", "34413d")):
        s.add(fir(k), roots[k::3], mat(hue, 0.012, 0.94, 0.0, 0.17, 311, 3.0))


def foothills(s):
    rng = np.random.default_rng(8143)
    z = np.linspace(-36.0, 36.0, 513)[None, :]
    u = np.linspace(0.0, 1.0, 127)[:, None]
    s.add(surface(55.0 + u * 31.0, ridge(u, z), z), I, mat("62533f", 0.046, 0.832, 0.0, 0.277, 311))
    # A thin band of luminous mist separates the first foothill from two
    # more distant spurs. The negative space stays open under the sun.
    for i in (0, 1):
        across = z * (1.79 + 0.84 * i)
        k = z + 4.54 * i
        roll = np.abs(np.sin(0.18 * k + 1.141 * i + u))
        sharp = np.abs(np.sin(0.39 * k - 0.181 * i + 1.317 * u))
        frost = np.abs(np.sin(k * 2.83 + np.cos(0.534 * k) + 3.816 * u))
        height = (
            4.967
            + 2.457 * i
            + 3.973 * roll
            + 0.819 * sharp
            + 0.281 * frost
            + 0.107 * np.sin(7.86 * k + 4.183 * u)
        )
        valley = 1.0 - 0.452 * np.exp(-(((k - 2.71 - 2.1 * i) / 5.01) ** 2))
        y = -1.237 + height * valley * np.exp(-(((u - 0.57) * 4.176) ** 2))
        s.add(
            surface(91.0 + i * 27.3 + u * 31.0, y, across),
            I,
            mat(("705750", "98847e")[i], 0.021, 0.876, 0.0, 0.24, 311, 1.0 + i),
        )
    tree_line(s, rng, 3558, 0.164, 0.518, 0.531)
    tree_line(s, rng, 1043, 0.512, 0.618, 0.422)
    # A fine unbroken trail over the shoulder, with real points of light
    # on the outside edge so there is a way up the dark side of the hill.
    t = np.linspace(0.109, 0.564, 231)[:, None]
    z = pass_road(t) + np.linspace(-0.111, 0.111, 4)
    s.add(
        surface(55.0 + 31.0 * t, ridge(t, z) + 0.034, z),
        I,
        mat("dfa457", 0.02, 0.663, 0.167, 0.27, 311, 4.0),
    )
    u = np.linspace(0.161, 0.53, 25)
    z = pass_road(u) - 0.148
    y = ridge(u, z)
    s.add(
        ball(7, 4),
        series(np.c_[55.0 + u * 31.0, y + 0.074, z], rng.uniform(0.024, 0.044, len(z))),
        mat("ffad54", 0.03, 0.31, 4.71, 0.0, 311, 5.0),
    )
