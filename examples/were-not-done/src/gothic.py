"""Limestone tracery and modular lancet bays."""

from city import *
from typefoundry import incise, legend
from seal import star

sand = mat("bba37d", 0.045, 0.76, 0, 0.68, 6)
pale = mat("e4cda9", 0.04, 0.71, 0, 0.51, 6)
smoke = mat("6b675e", 0.17, 0.71, 0.0, 0.61, 6, 1)
bone = mat("d6c3a5", 0.33, 0.58, 0.0, 0.53, 6)
somber = mat("262c38", 0.11, 0.63, 0.0, 0.81, 6)
slate = mat("28404a", 0.67, 0.454, 0.0, 0.63)
gilt = mat("c4964e", 0.84, 0.348, 0.016, 0.43)
lead = mat("32393e", 0.77, 0.5, 0.005, 0.54)
window = mat("0b1720", 0.29, 0.21, 0.0, 0.34)


@lru_cache(None)
def pointed(r=1.0, h=2.61, lift=1.73, n=26):
    x = np.linspace(-1, 1, n * 2 + 1)
    y = h + lift * np.sqrt(np.maximum(0.0, 1.0 - ((np.abs(x) + 1.0) * 0.5) ** 2)) / 0.8660254
    return np.r_[v([[-r, 0.0]]), np.c_[x * r, y], v([[r, 0.0]])]


@lru_cache(None)
def lancet(w=0.127, lift=1.73, h=2.61, n=16):
    outer = pointed(1.0, h, lift, n)
    inner = pointed(1.0 - w, h, lift * (1.0 - w), n)
    return solid(np.r_[outer, inner[::-1]], 0.33)


@lru_cache(None)
def point_glass(h=2.61, lift=1.73):
    return solid(pointed(1.0, h, lift, 16), 0.14)


@lru_cache(None)
def finial():
    return lathe(
        [
            (0.0, 0.0),
            (0.079, 0.0),
            (0.079, 0.116),
            (0.068, 0.135),
            (0.052, 0.79),
            (0.067, 0.81),
            (0.067, 0.88),
            (0.054, 0.888),
            (0.022, 0.953),
            (0.0, 1.1),
        ],
        8,
        4,
        0.28,
    )


def quatrefoil(s, ms, depth, paint):
    s.add(wheel(0.91, 32), ms @ X(pi / 2) @ S(0.94, depth, 0.94), paint)
    for k in range(4):
        s.add(
            wheel(0.78, 18),
            ms @ Z(0.5 * pi * k) @ T(0.461, 0, 0.011) @ X(pi / 2) @ S(0.383, depth, 0.383),
            paint,
        )


def square_profile(rows, n=4):
    return lathe([(r * sqrt(2), y) for y, r in rows], n).place(Y(pi / 4))


def ridge(s, m, width, skin, height, ext):
    a = series(m, 1.0) if np.array(m).ndim == 2 and np.array(m).shape[1] == 3 else v(m)
    for i, (y, r, h) in enumerate(
        [
            (0, 0.71, 0.1),
            (0.1, 1.0, 0.07),
            (0.19, 0.89, 0.06),
            (0.39, 0.73, 0.28),
            (0.56, 1.0, 0.06),
            (0.65, 1.1, 0.09),
        ]
    ):
        s.add(
            cube(0.008, 1),
            a @ T(0, y * height, 0.0) @ S(width * 2.0 + ext * r, height * h, width * 2.0 + ext * r),
            skin if i not in (0, 4) else pale,
        )


def arcade(s, ms, glass=window, deep=False):
    s.add(point_glass(), ms @ T(z=-0.116), glass)
    s.add(lancet(), ms, bone)
    s.add(lancet(0.041), ms @ T(z=0.084) @ S(1.09, 1.037, 1.0), smoke)
    s.add(cube(0), ms @ T(0, 1.412, 0.041) @ S(0.099, 2.77, 0.115), pale)
    s.add(cube(0), ms @ T(0, 1.499, 0.04) @ S(1.71, 0.057, 0.118), pale)
    if deep:
        quatrefoil(s, ms @ T(y=3.186, z=0.035) @ S(0.454), 0.22, bone)
        for k in (-1, 1):
            s.add(lancet(0.136), ms @ T(0.426 * k, 1.39, 0.012) @ S(0.399, 0.368, 0.64), pale)
