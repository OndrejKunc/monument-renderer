"""A change in the signal, a mechanical counter and the imprint on a permit."""

from boiler import *
from city import *
from typefoundry import legend, incise

nickel = mat("a5a9a9", 0.85, 0.32, 0, 0.355)
clockink = mat("f4e3ba", 0.064, 0.553, 0.163, 0.136)
ptype = "BarlowCondensed-Bold"
from switchyard import signal, stop, winding, bronze_case
from pressroom import stamp, review

# Clocks, forms and steel are built as physical objects so they can be viewed obliquely.
charcoal = mat("12171c", 0.41, 0.481, 0, 0.655)


@lru_cache(None)
def character(i):
    f, w = legend(str(i), 0.046, 700, ptype)
    d = np.ptp(f.data[:, 1])
    q = f.place(S(0.317 / d, 0.317 / d, 0.006))
    # Curved type has to follow the drum also along long straight edges on the 1 and 7.
    import trimesh

    pos, ids = trimesh.remesh.subdivide_to_size(
        q.data[:, :3], q.indices, max_edge=0.052, max_iter=6
    )
    q = Shape(pos, ids)
    a = q.data[:, 1] / 0.791
    z = 0.791 + q.data[:, 2]
    q.data[:, 1] = np.sin(a) * z
    q.data[:, 2] = np.cos(a) * z
    q.data[:, 3:6] = np.c_[a * 0, np.sin(a), np.cos(a)]
    return q


def counter(small=False):
    s = Scene(small)
    for k in range(4):
        x = (k - 1.5) * 0.381

        def digits(c, k=k, x=x):
            t = c.t
            start = 63.681 - k * 0.041
            finish = 63.878 - k * 0.026
            turn = smooth(start, finish, t)
            pos = [0.0, 9.0, 9.0, 9.0][k] + turn
            if k == 3:
                pos -= 1.0 - smooth(63.427, 63.554, t)
            dt = max(0.0, t - finish)
            pos += 0.026 * sin(dt * 81.0) * exp(-dt * 29.0)
            return T(x, 0.0, -0.787) @ X(pos * tau / 10)

        s.under(s.group(digits, 0))
        s.cyl(
            (0.0, 0.0, 0.0), 0.784, 0.371, charcoal if k < 3 else oxblood, Z(pi / 2), n=136, b=0.006
        )
        for j in range(10):
            s.add(character(j), X(-tau * j / 10), clockink)
            for x1 in (-0.127, 0.127):
                s.add(
                    cube(0.039, 1),
                    X(-tau * j / 10) @ T(x1, 0.0, 0.783) @ S(0.04, 0.008, 0.003),
                    brass,
                )
        for x1 in (-0.181, 0.181):
            s.add(wheel(0.961, 96), T(x1, 0.0, 0.0) @ Z(pi / 2) @ S(0.789, 0.009, 0.789), brass)
    s.under(0)
    for k in [-1.0, 1.0]:
        s.box((k * 1.14, 0.0, -0.061), (0.753, 2.46, 0.304), haze, 0.021)
        s.box((k * 0.781, 0.0, 0.053), (0.044, 0.562, 0.123), latten, 0.059)
        s.box((0.0, k * 0.659, 0.0), (1.591, 0.817, 0.214), burnt, 0.036)
        s.box((0.0, k * 0.254, 0.086), (1.599, 0.049, 0.049), brass, 0.036)
        s.box((0.0, k * 0.362, 0.104), (1.712, 0.019, 0.02), nickel)
        for j in [-1.0, 1.0]:
            p = (j * 0.931, k * 0.311, 0.113)
            s.cyl(p, 0.066, 0.059, steel, X(pi / 2), n=28)
            s.box(
                (j * 0.931, k * 0.311, 0.143), (0.097, 0.014, 0.007), black, 0.0, Z(0.715 * k * j)
            )
        for j in range(6):
            s.box((k * (1.171 + 0.059 * j), 0.0, 0.154), (0.033, 0.61, 0.039), iron)
    s.box((0.0, 0.0, -1.73), (4.341, 3.96, 0.28), iron)
    bronze_case(s)
    return s


def waitline(c):
    c.key = (3.47, 2.246, 1.26)
    c.sun = (0.7, 0.67, 0.316)
    c.sky = (0.029, 0.067, 0.117)
    c.horizon = (0.226, 0.114, 0.075)
    c.env = 0.43
    c.interior = 1.0
    c.ambient = 0.58
    c.fog = (0.036, 0.058, 0.098)
    c.density = 0.0391
    c.shadow = (0.0, 0.0, 0.0, 2.144)
    c.exposure = 0.587
    c.bloom = 0.799
    c.lamp(0, (-1.019, 0.476, 0.79), (1.84, 3.376, 6.123), 0.295, 0.009)
    c.lamp(1, (1.22, 0.39, 1.04), (4.33, 2.69, 1.341), 0.327, 0.013)
    c.lamp(2, (-0.22, -1.166, 0.216), (1.52, 0.263, 0.077), 0.139, 0.004)
    if c.name == "signal":
        return stop(c)
    if c.name == "thousand":
        return winding(c)
    return review(c)


cut_l = (
    [
        Shot(62.555, "signal", signal, waitline, 12),
        Shot(63.467, "thousand", counter, waitline, 12),
        Shot(64.177, "form", stamp, waitline, 11),
        Shot(65.037, "press", stamp, waitline, 11),
        Shot(65.731, "pending", stamp, waitline, 10),
    ],
    66.46,
)
