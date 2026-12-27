"""Monumental scale, Aegis. Frames are always set in metres, never in screen space."""

from form import *
from look import *
from embers import spray


def colonnade(s, r=6, base=-6, h=14, step=22, phase=0.08):
    k = np.arange(step) * tau / step + phase
    places = np.stack([r * np.sin(k), k * 0 + base, r * np.cos(k)], axis=-1)
    matx = series(places, h / 10, yaw=k)
    c = lathe(
        [
            (0.687, 0.70),
            (0.683, 0.92),
            (0.662, 1),
            (0.649, 1.8),
            (0.625, 3.8),
            (0.604, 5.9),
            (0.554, 8.94),
            (0.58, 9.12),
        ],
        120,
        24,
        0.024,
    )
    s.add(c, matx, mat("697384", 0.09, 0.75, 0, 0.7))
    profile = lathe(
        [
            (0.0, 0.03),
            (0.9, 0.03),
            (0.9, 0.15),
            (0.8, 0.19),
            (0.8, 0.23),
            (0.86, 0.25),
            (0.86, 0.41),
            (0.84, 0.45),
            (0.74, 0.49),
            (0.7, 0.57),
            (0.74, 0.61),
            (0.74, 0.64),
            (0.8, 0.66),
            (0.8, 0.72),
            (0.68, 0.77),
        ],
        64,
    )
    s.add(profile, matx, mat("4a515e", 0.27, 0.53, 0, 0.66))
    s.add(profile, matx @ T(y=9.91) @ X(pi), stone)
    s.add(cube(0.025, 1), matx @ T(y=9.91) @ S(1.82, 0.35, 1.82), stone)
    for y, thick, r0 in [
        (0.2, 0.05, 0.84),
        (0.58, 0.026, 0.754),
        (0.88, 0.017, 0.683),
        (8.87, 0.05, 0.596),
        (9.08, 0.07, 0.622),
        (9.33, 0.034, 0.778),
    ]:
        s.add(drum(56, 0), matx @ T(y=y) @ S(r0, thick, r0), bronze)
    s.add(wheel(1.0 - 1.9 / r, 144), T(y=base + h * 1.082) @ S(r + 1.04, h * 0.15, r + 1.04), gun)
    s.add(wheel(1.0 - 1.9 / r, 144), T(y=base + h * 1.038) @ S(r + 1.1, 0.12, r + 1.1), gold)


def dial(s, p, r, tilt=I, litline=False):
    base = T(p) @ tilt @ S(r) @ X(pi / 2)
    for a, w, d, b, color in [
        (1, 0.036, 0.045, 0, bronze),
        (0.956, 0.01, 0.055, 0.01, gold),
        (0.93, 0.003, 0.065, 0.01, lit("fea539", 3) if litline else bronze),
        (1.072, 0.009, 0.067, -0.024, gold),
        (1.019, 0.005, 0.038, 0.0, bronze),
    ]:
        s.add(wheel(1.0 - w, 196), base @ T(y=b) @ S(a, d, a), color)
    bez = base @ X(-pi / 2)
    count = 192
    transforms = [
        bez
        @ Z(i * tau / count)
        @ T(0.988, 0, 0.034)
        @ S(0.056 if i % 4 == 0 else 0.024, 0.004, 0.013)
        for i in range(count)
    ]
    s.add(cube(0), transforms, gold)
    poly = [
        (sin(pi * k / 5) * (0.382 if k % 2 else 1.0), cos(pi * k / 5) * (0.382 if k % 2 else 1.0))
        for k in range(10)
    ]
    s.add(
        solid(poly, 0.28),
        [
            bez @ T(1.02 * sin(k * tau / 12), 1.02 * cos(k * tau / 12), 0.046) @ S(0.052)
            for k in range(12)
        ],
        gold,
    )


def cast_hero(name, small=False):
    s = Scene(small)
    if name.startswith("athena"):
        from inlay import portrait

        portrait(s, 0)
        dial(s, [0, 0.19, -1.62], 3.94, Y(-0.14), False)
        colonnade(s, 14.0, -12, 22, 21, 0.195)
        radius = 6
    elif name.startswith("horse"):
        s.add(sculpture(99), Y(-0.76) @ X(pi) @ S(4.2) @ T(0.11, 0.04, 0), ancient("98826f"))
        dial(s, [0, 0.05, -2.36], 3.16, Y(-0.16), True)
        colonnade(s, 11, -8, 17, 20, 0.13)
        radius = 7
    elif name.startswith("eagle"):
        s.add(sculpture(34), S(4) @ Y(-1.3), ancient("b58541"))
        dial(s, [0, 0.45, -2.2], 3.25, Y(-0.24), True)
        colonnade(s, 10, -10, 22, 18, 0.16)
        radius = 6.0
    elif name.startswith("armour"):
        s.add(sculpture(132), Y(1.46) @ S(3.67), mat("606f81", 0.875, 0.27, 0.0, 0.68))
        colonnade(s, 9, -7, 15, 16, 0.22)
        radius = 6
    else:
        s.add(sculpture(123), Y(-1.14) @ X(1.45) @ S(4), carrara())
        colonnade(s, 9, -8, 16, 19, 0.12)
        radius = 7
    spray(
        s,
        918,
        spread=(radius, 5.0, radius),
        vel=(0.26, 0.39, -0.07),
        r=0.010,
        life=4.0,
        color=(1.87, 1.03, 0.37),
    )
    spray(
        s,
        164,
        pos=(0, -1.0, -0.7),
        spread=(3, 2, 1.4),
        vel=(0.64, 1.88, 0.21),
        r=0.008,
        life=2.0,
        color=(14, 4.7, 0.58),
        seed=43,
    )
    return s


def sculpture_light(c):
    midnight(c)
    c.interior = 1
    c.key = (12.0, 7.6, 4.35)
    c.sun = (-0.71, 0.56, -0.56)
    c.env = 0.25
    c.shadow = (0, 0.0, 0, 4)
    c.horizon = (0.07, 0.113, 0.17)
    c.fog = (0.02, 0.054, 0.084)
    c.density = 0.019
    c.rays = 0.038
    c.exposure = 0.48
    c.bloom = 0.59
    c.lamp(0, (-3, 2.4, 2.0), (4.6, 8.3, 16.9), 0.67)
    c.lamp(1, (2.5, 1.9, 0.98), (11.0, 6.9, 3.8), 0.48)
    c.lamp(2, (-0.58, -0.06, -2.9), (60, 24, 4), 0.34, 0.007)
    c.lamp(3, (-5.0, 0.04, -3.3), (25, 56, 126), 0.27, 0.013)
    c.lamp(4, (3.0, 0.12, -4.0), (45, 28, 12), 0.24, 0.006)


if __name__ == "__main__":
    from workbench import *

    p = Projector(550, 340, 1536)
    pics = []
    for name in ["athena", "athena-close", "horse", "eagle", "armour", "lion"]:
        p.use(cast_hero(name))
        for i, k in enumerate([-0.7, 0.04, 0.72]):
            c = Frame(2.0, 0, p.aspect)
            sculpture_light(c)
            h = 7.95 if name != "athena-close" else 4.4
            c.camera(
                [h * sin(k), -0.7, h * cos(k)],
                [0.0, 0.29, 0.94],
                38 if name != "athena-close" else 23,
                roll=3,
                aperture=0.046,
            )
            c.aux[0] = [0.36, 0.74 if name.startswith("athena") else 0.09, 0.0, 0.0]
            pics.append(p.expose(lambda _: c, 8))
    contact(pics, "antique", 3)
