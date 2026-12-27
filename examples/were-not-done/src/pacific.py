"""Locomotive 103. 4-6-2 running gear, live rods, a tender and a rake of coaches."""

from crank import *
from city import *
from glenway import train_pose, permanent, R, flank
import runninggear as gearset
from runninggear import SR, speed, mile, drive
import instrument as inst
from ironhorse import gallery, fittings

green = mat("133c2c", 0.452, 0.309, 0, 0.243, 255)
emerald = mat("225038", 0.499, 0.36, 0, 0.234, 255)
charcoal = mat("151719", 0.614, 0.417, 0, 0.246, 255)
livery = mat("4d1f17", 0.417, 0.433, 0, 0.239, 255)
butter = mat("cea969", 0.256, 0.437, 0, 0.212, 255)
scarlet = mat("711b14", 0.366, 0.378, 0, 0.211, 255)
glass_car = mat("0a181e", 0.782, 0.181, 0, 0.094)


def outside(s, side):
    pivot = s.parent

    def theta(c):
        return drive(c) + pi * 0.5 * (1 - side) * 0.5

    gearset.driving(s, theta)
    for xx, r, h, m in [
        (4.63, 0.163, 0.29, iron),
        (4.746, 0.293, 0.156, latten),
        (5.26, 0.381, 1.01, gun),
        (5.248, 0.402, 0.674, green),
        (5.827, 0.431, 0.129, iron),
        (5.912, 0.338, 0.039, steel),
    ]:
        s.cyl((xx, SR, 1.053), r, h, m, Z(pi / 2), n=36)
    for xx in (4.842, 5.626):
        s.cyl((xx, SR, 1.053), 0.406, 0.066, brass, Z(pi / 2), n=36)
    bolts(s, T(5.931, SR, 1.053) @ Y(pi / 2), 0.289, 14, 0.034, 0.084)
    pipes(
        s,
        [(5.306, 1.119, 1.029), (5.306, 1.721, 1.029), (5.537, 1.99, 0.91), (5.537, 2.26, 0.51)],
        0.131,
        gun,
        steel,
    )
    for x in (-4.362, 4.472, 6.118):
        r = 0.596 if x < 0 else 0.489
        # Leading and trailing trucks steer relative to the longer rigid frame.
        z = (x * x - 1.497**2) / 2.0 / R
        s.under(
            s.group(
                lambda c, x=x, r=r, z=z: (
                    T(x, r, z * side) @ Y(-x / R * side) @ T(z=flank + 0.007) @ Z(-mile(c.t) / r)
                ),
                pivot,
            )
        )
        gearset.flange(s, r, gearset.deep, 65, inst.sheen)
        m = v([Z(i * tau / 14) for i in range(14)])
        s.add(cube(0.064, 1), m @ T(0.431 * r, 0, 0) @ S(0.624 * r, 0.061, 0.084), charcoal)
        s.cyl((0.0, 0.0, 0.0), 0.164, 0.266, iron, X(pi / 2), 24)
        s.cyl((0.0, 0.0, 0.143), 0.106, 0.037, brass, X(pi / 2), 24)
    s.under(pivot)
    for x in (-2.116, 0.0, 2.116):
        s.add(arch(1.047, 1.156, 0.264, start=0.57, end=pi - 0.57), T(x, SR, 0.86), green)
        s.add(arch(1.093, 1.11, 0.034, start=0.57, end=pi - 0.57), T(x, SR, 1.012), brass)
        m = v([T(x, SR, 1.023) @ Z(a) @ T(x=1.122) for a in np.linspace(0.59, pi - 0.59, 17)])
        s.add(ball(8, 4), m @ S(0.012), nickel)


def locomotive(s):
    pivot = s.parent
    # Plate frames run behind the rotating parts. The separate axles are quartered.
    for sign in (-1, 1):
        s.box((0.477, 1.079, sign * 0.453), (11.082, 0.707, 0.16), charcoal)
        s.under(s.group(S(1.0, 1.0, sign), pivot))
        outside(s, sign)
        s.under(pivot)
    for x in (-2.116, 0.0, 2.116):
        s.cyl((x, SR, 0.0), 0.169, 1.539, iron, X(pi / 2), 24)
    s.box((0.71, 1.874, 0.0), (12.695, 0.236, 1.297), charcoal)
    s.box((5.27, 1.539, 0.0), (4.387, 0.222, 1.965), charcoal)
    for x in (5.38, -4.588):
        s.box((x, 1.573, 0.0), (3.4, 0.142, 2.614), iron)
        s.box((x, 1.677, 0.0), (3.48, 0.038, 2.631), emerald)
    # The top of the firebox is nearly flush with the boiler.
    s.box((-2.99, 2.602, 0.0), (1.267, 1.875, 1.881), green, 0.172)
    y = 2.761
    for xx, ra, h, m in [
        (0.861, 0.932, 7.858, green),
        (5.636, 0.997, 1.941, charcoal),
        (4.657, 1.036, 0.15, gun),
        (6.613, 1.022, 0.123, steel),
        (6.72, 0.97, 0.139, charcoal),
    ]:
        s.cyl((xx, y, 0.0), ra, h, m, Z(pi / 2), n=92, b=0.014)
    # Smoke-box door, hinges, dog clamps and the front hand wheel.
    nose = T(6.822, y, 0.0) @ Y(pi / 2)
    s.add(ball(58, 18), nose @ S(0.917, 0.917, 0.194), charcoal)
    s.add(rim(0.042, 86, 8), nose @ X(pi / 2) @ S(0.946), gun)
    s.add(rim(0.017, 86, 8), nose @ T(z=0.139) @ X(pi / 2) @ S(0.781), nickel)
    rivets(s, nose @ T(z=0.061), 0.913, 42, 0.038, steel)
    for off in (-0.415, 0.414):
        s.add(cube(0.041, 1), nose @ T(-0.366, off, 0.182) @ S(1.266, 0.068, 0.071), iron)
    s.add(drum(21), nose @ T(z=0.216) @ X(pi / 2) @ S(0.112, 0.133, 0.112), brass)
    for k in (0.19, -0.901):
        s.add(cube(0.11, 2), nose @ T(z=0.268) @ Z(k) @ T(x=0.173) @ S(0.613, 0.051, 0.041), steel)
    s.add(rim(0.093, 50, 8), nose @ T(z=0.244) @ X(pi / 2) @ S(0.307), iron)
    s.add(cube(0.061, 2), nose @ T(0.0, 0.648, 0.162) @ S(0.62, 0.168, 0.113), gun)
    for k in (-1, 1):
        for j in range(3):
            s.add(
                drum(16, 0),
                nose @ T(-0.742 + 0.042 * j, 0.391 * k, 0.182) @ S(0.043, 0.231, 0.043),
                steel,
            )
    # Lagging bands, handrails and fasteners.
    for xx in (4.856, 6.422):
        m = v([T(xx, y, 0.0) @ X(i * tau / 44) @ T(z=1.0) @ S(0.027) for i in range(44)])
        s.add(ball(8, 5), m, steel)
    for x in [-2.676, -2.36, -1.103, 0.477, 2.091, 3.713, 4.356]:
        s.cyl((x, y, 0.0), 0.951, 0.066, park, Z(pi / 2), n=72, b=0.0)
        for dx in (-0.036, 0.036):
            s.cyl((x + dx, y, 0.0), 0.956, 0.009, inst.rub, Z(pi / 2), n=72, b=0.0)
        for sign in (-1, 1):
            s.cyl((x, y + 0.05, 1.016 * sign), 0.021, 0.239, brass, X(pi / 2), n=14)
    for sign in (-1, 1):
        for h, z, th, k in [
            (2.17, 0.828, 0.024, inst.rub),
            (2.81, 1.086, 0.026, steel),
            (2.267, 0.832, 0.021, inst.sheen),
        ]:
            s.cyl((1.407, h, z * sign), th, 9.79, k, Z(pi / 2), n=12)
    # Dome, chimney lip, relief valves and whistle.
    s.add(
        lathe(
            [
                (0.671, 3.454),
                (0.564, 3.591),
                (0.46, 3.687),
                (0.414, 3.903),
                (0.369, 4.025),
                (0.214, 4.131),
                (0.0, 4.148),
            ],
            48,
        ),
        T(x=0.416),
        green,
    )
    s.cyl((0.416, 3.824, 0.0), 0.451, 0.066, brass, n=48)
    s.add(
        lathe(
            [
                (0.614, 3.531),
                (0.581, 3.69),
                (0.368, 3.757),
                (0.301, 3.867),
                (0.37, 4.234),
                (0.412, 4.266),
                (0.412, 4.312),
                (0.312, 4.312),
                (0.246, 3.891),
                (0.0, 3.87),
            ],
            64,
        ),
        T(x=5.822),
        charcoal,
    )
    s.cyl((5.822, 4.198, 0.0), 0.375, 0.046, brass, n=48)
    for x in (-2.567, -2.094):
        s.cyl((x, 3.633, 0), 0.18, 0.71, mustard)
        s.cyl((x, 3.947, 0), 0.244, 0.143, brass)
    # Cab has open window bays.
    s.box((-4.436, 2.104, 0.0), (2.201, 1.0, 2.488), green)
    s.box((-3.473, 3.122, 0.0), (0.149, 1.857, 2.311), green)
    for k in (-1, 1):
        for x in (-5.437, -4.201, -3.471):
            s.box((x, 3.146, k * 1.194), (0.149, 1.27, 0.122), green)
        for hh in (2.588, 3.823):
            s.box((-4.462, hh, 1.182 * k), (2.112, 0.139, 0.142), emerald)
        s.box((-4.449, 2.647, 1.266 * k), (2.159, 0.047, 0.044), brass)
        s.box((-4.431, 2.066, 1.27 * k), (1.023, 0.387, 0.058), latten)
        s.box((-4.431, 2.066, 1.31 * k), (0.958, 0.32, 0.053), charcoal)
        post = s.group(T(-4.431, 2.066, k * 1.35) @ Y(pi if k < 0 else 0.0), pivot)
        s.under(post)
        incise(s, "103", (0.0, 0.0, 0.0), 0.493, 0.028, mustard)
        s.under(pivot)
    s.add(
        arch(3.068, 3.187, 2.572, start=1.117, end=pi - 1.117),
        T(-4.503, 1.0, 0.0) @ Y(pi / 2),
        charcoal,
    )
    # Buffers, lamps, guard irons and coupling.
    s.box((7.026, 1.133, 0.0), (0.318, 0.438, 2.788), scarlet, 0.038)
    s.box((7.026, 1.395, 0.0), (0.394, 0.105, 2.809), iron, 0.023)
    for k in (-1, 1):
        s.cyl((7.246, 1.128, k * 0.936), 0.123, 0.573, iron, Z(pi / 2), n=22)
        s.cyl((7.564, 1.128, k * 0.936), 0.256, 0.08, gun, Z(pi / 2), n=36)
        s.box((6.931, 0.673, 0.798 * k), (0.122, 0.869, 0.127), iron, 0.027, Z(0.14))
        s.box((7.092, 1.814, k * 1.051), (0.309, 0.538, 0.342), charcoal, 0.047)
        s.box((7.071, 2.079, k * 1.051), (0.319, 0.066, 0.358), iron, 0.037)
        s.cyl((7.051, 2.152, k * 1.051), 0.081, 0.169, gun, n=14)
        s.cyl((7.051, 2.233, k * 1.051), 0.103, 0.04, steel, n=12)
        s.pipe(
            [
                (7.398, 0.984, 0.47 * k),
                (7.476, 0.72, 0.475 * k),
                (7.49, 0.514, 0.518 * k),
                (7.36, 0.41, 0.636 * k),
                (7.171, 0.447, 0.663 * k),
                (7.021, 0.91, 0.627 * k),
            ],
            0.049,
            charcoal,
        )
        for t in (0.0, 0.39, 0.756, 1.181):
            s.cyl((7.207, 1.266, k * t), 0.039, 0.078, steel, Z(pi / 2), n=7)
        s.cyl((7.267, 1.881, k * 1.051), 0.143, 0.096, brass, Z(pi / 2), n=26)
        s.cyl((7.328, 1.881, k * 1.051), 0.11, 0.042, lit("ffcb72", 10.0), Z(pi / 2), n=26)
    fittings(s)
    s.hoop((7.328, 0.963, 0.0), 0.23, 0.047, iron, X(pi / 2), n=22)
    s.link((7.074, 0.96, 0.0), (7.32, 1.1, 0.0), 0.071, gun)
    s.under(pivot)


def coach(s, tender=False):
    pivot = s.parent
    h = 6.82 if tender else 16.97
    gallery(s, tender)
    s.box((0.0, 1.116, 0.0), (h, 0.489, 2.412), charcoal, 0.044)
    s.box((0.0, 1.724, 0.0), (h - 0.12, 0.878, 2.746), green if tender else livery, 0.042)
    s.box((0.0, 1.343, 0.0), (h, 0.09, 2.863), iron)
    for x in [-2.673, -1.101, 1.101, 2.673] if tender else [-7.112, -5.061, 5.061, 7.112]:
        s.cyl((x, 0.479, 0.0), 0.122, 1.966, gun, X(pi / 2), n=11)
        for k in (-1, 1):
            s.cyl((x, 0.479, 0.757 * k), 0.474, 0.167, charcoal, X(pi / 2), n=26)
            s.add(
                wheel(0.904, 28), T(x, 0.479, 0.767 * k) @ X(pi / 2) @ S(0.479, 0.166, 0.479), steel
            )
            s.cyl((x, 0.479, 0.891 * k), 0.229, 0.133, gun, X(pi / 2), n=16)
            s.box((x, 0.603, 0.987 * k), (0.357, 0.389, 0.137), iron)
            s.box((x, 0.876, 1.013 * k), (1.2, 0.133, 0.189), gun)
    s.box((-h * 0.5, 0.92, 0.0), (1.68, 0.189, 0.27), iron)
    if tender:
        s.box((0.0, 2.442, 0.0), (6.613, 1.559, 2.682), green)
        for sign in (-1, 1):
            s.box((0.0, 3.396, 1.304 * sign), (6.619, 0.48, 0.147), green)
            for y in (1.516, 1.611, 3.182, 3.466):
                s.box((0.0, y, 1.379 * sign), (6.589, 0.028, 0.041), brass)
    else:
        s.box((0.0, 2.768, 0.0), (h - 0.177, 1.335, 2.619), butter)
        s.box((0.0, 3.702, 0.0), (h - 0.144, 0.574, 2.852), charcoal, 0.146)
        s.box((0.0, 3.436, 0.0), (h - 0.097, 0.103, 2.923), iron)
        s.box((0.0, 2.176, 0.0), (h - 0.129, 0.065, 2.837), brass)
        x = np.linspace(-7.442, 7.442, 13)
        for sign in (-1, 1):
            mm = series(np.c_[x, x * 0 + 2.831, x * 0 + 1.348 * sign], 1.0)
            s.add(cube(0.041, 1), mm @ S(1.034, 0.944, 0.069), livery)
            s.add(cube(0.024, 1), mm @ T(z=0.052 * sign) @ S(0.92, 0.878, 0.062), glass_car)
            s.add(cube(0), mm @ T(y=0.218, z=0.093 * sign) @ S(0.914, 0.048, 0.048), butter)
            s.add(cube(0), mm @ T(x=0.56, y=-0.416, z=0.02 * sign) @ S(0.047, 1.99, 0.062), brass)


def train(small=False, close=False):
    s = Scene(small)
    permanent(s, close)
    root = s.group(lambda c: train_pose(mile(c.t), 1.497))
    s.under(root)
    locomotive(s)
    s.under(s.group(lambda c: train_pose(mile(c.t) - 9.38, 1.888), 0))
    coach(s, True)
    if not close:
        for j in range(7):
            s.under(s.group(lambda c, j=j: train_pose(mile(c.t) - 22.14 - j * 17.73, 6.087), 0))
            coach(s)
    s.under(0)
    return s
