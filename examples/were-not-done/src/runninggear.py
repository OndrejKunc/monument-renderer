"""Locomotive 103. Geometry and closure tests in SI units. The two sides
are quartered on one rigid axle. Tie rods share the throw of the main pin.
"""

from form import *
import instrument as inst
from millhouse import conrod, slide
from glenway import flank, R

SR = 1.008
speed = 17.487
valve_y = 1.513
guide = 1.053
shoe = 0.181
radius = 0.392
rod = 3.713
length = 1.498
ram_bore = 4.731, 5.738
ecc_rod = 2.752
ecc_pin = 0.157
hanger = 0.636
spindle = 1.461
hinge = (ecc_rod, 1.635)
driver_axles = (-2.116, 0.0, 2.116)


def mile(t):
    return (t - 60.845) * speed


def drive(c):
    return -0.51 - mile(c.t) / SR


carbon = mat("14181b", 0.609, 0.426, 0.0, 0.293, 243)
green = mat("17372d", 0.477, 0.391, 0.0, 0.237, 255)
deep = mat("172622", 0.448, 0.354, 0.0, 0.28, 255)
claret = mat("4e1b14", 0.532, 0.429, 0.0, 0.296, 255)
handpaint = mat("a37842", 0.581, 0.331, 0.0, 0.284, 246)
spoke = mat("19362e", 0.621, 0.382, 0.0, 0.253, 255)
ash = mat("2d2822", 0.507, 0.528, 0.0, 0.309, 243)
black = mat("191c1e", 0.73, 0.46, 0.0, 0.314, 243)
filed = mat("a6a8a6", 0.821, 0.229, 0.0, 0.261, 240)
oil = mat("4c4946", 0.897, 0.297, 0.0, 0.215, 242)
hub = mat("707877", 0.862, 0.261, 0.0, 0.166, 240)
dull = mat("5f6768", 0.843, 0.361, 0.0, 0.239, 242)
rust = mat("72392a", 0.623, 0.443, 0.0, 0.272, 243)
thin = mat("b58046", 0.813, 0.306, 0.0, 0.233, 240)
bronze = inst.rub


def pivot(a):
    # Lower link pin B is on circles about E (return crank) and H (frame).
    # Use the lower of the two intersections through the full revolution.
    x = ecc_pin * sin(a)
    y = SR - ecc_pin * cos(a)
    hx, hy = hinge
    dx = hx - x
    dy = hy - y
    d = hypot(dx, dy)
    along = (ecc_rod * ecc_rod - hanger * hanger + d * d) * 0.5 / d
    down = sqrt(hanger**2 - (d - along) ** 2)
    bx = x + (dx * along + dy * down) / d
    by = y + (dy * along - dx * down) / d
    qx = hx + (bx - hx) * 0.531
    qy = hy + (by - hy) * 0.531
    ram = qx + sqrt(spindle**2 - (valve_y - qy) ** 2)
    return (x, y), (bx, by), (qx, qy), (ram, valve_y)


def linkxy(a, b, z):
    return T(a[0], a[1], z) @ Z(atan2(b[1] - a[1], b[0] - a[0]))


def proof():
    a = np.linspace(0.0, tau, 4097)
    e, b, q, vv = np.array([pivot(t) for t in a]).transpose(1, 0, 2)
    dx = np.array([slide(t, radius, rod) for t in a])
    eyes = v([conrod(t, radius, rod) for t in a]) @ v([rod, 0.0, 0.0, 1.0])
    closure = max(
        np.max(abs(norm(b - e) - ecc_rod)),
        np.max(abs(norm(b - hinge) - hanger)),
        np.max(abs(norm(vv - q) - spindle)),
        np.max(abs(eyes[:, :2] - np.c_[dx, dx * 0])),
    )
    assert closure < 1.0e-6
    clearance = (dx.min() + length - 0.044 - ram_bore[0], ram_bore[1] - dx.max() - length - 0.044)
    assert min(clearance) > 0.015
    assert dx.min() - shoe > 3.113 and dx.max() + shoe < 4.454
    assert np.min(vv[:, 0]) > 3.91 and np.max(vv[:, 0]) < 4.443
    return tuple(round(float(c), 8) for c in (closure, *clearance, vv[:, 0].min(), vv[:, 0].max()))


def flange(s, r, material, n, a):
    # Wheel flange inside the rails. The tread coincides with the rail top at
    # every crank phase. Material break at the shrink-fit tyre.
    profile = [
        (r * 0.88, -0.093),
        (r + 0.023, -0.093),
        (r + 0.028, -0.089),
        (r + 0.028, -0.073),
        (r + 0.016, -0.062),
        (r + 0.003, -0.057),
        (r, -0.048),
        (r, 0.073),
        (r - 0.006, 0.081),
        (r - 0.049, 0.081),
        (r - 0.054, 0.074),
        (r - 0.055, -0.092),
        (r * 0.88, -0.093),
    ]
    s.add(lathe(profile, n), X(pi / 2), filed)
    inst.tube(s, r - 0.049, 0.072, 0.0, 0.141, material, n)
    inst.edge(s, r - 0.065, 0.009, 0.071, dull, n)
    inst.edge(s, r - 0.092, 0.008, 0.072, a, n)
    inst.tube(s, r - 0.121, 0.038, 0.0, 0.119, black, n)
    inst.edge(s, r - 0.132, 0.014, 0.053, oil, n)


@lru_cache(2)
def cast_spoke():
    # The shoulders are filleted at both ends. Elliptical web with a ridge.
    x, z, y = v(
        [
            [0.132, 0.071, 0.117],
            [0.227, 0.061, 0.071],
            [0.291, 0.056, 0.055],
            [0.367, 0.051, 0.041],
            [0.701, 0.048, 0.036],
            [0.771, 0.051, 0.04],
            [0.823, 0.054, 0.071],
            [0.856, 0.058, 0.103],
            [0.871, 0.061, 0.124],
        ]
    ).T
    t = np.arange(16)[None, :] * tau / 16.0
    return surface(x[:, None], np.sin(t) * y[:, None], np.cos(t) * z[:, None], closed=True)


def wheelset(s, master):
    flange(s, SR, spoke, 134, thin)
    m = inst.array(19)
    s.add(cast_spoke(), m, spoke)
    s.add(cube(0.113, 2), m @ T(0.553, 0.0, 0.0477) @ S(0.579, 0.024, 0.009), deep)
    s.add(drum(11), m @ T(0.823, 0.031, 0.067) @ X(pi / 2) @ S(0.013, 0.012, 0.013), oil)
    for r, z, d, skin in [
        (0.236, -0.007, 0.174, spoke),
        (0.212, 0.078, 0.035, deep),
        (0.161, 0.084, 0.057, black),
        (0.116, 0.097, 0.032, dull),
        (0.089, 0.117, 0.011, carbon),
    ]:
        inst.disc(s, r, z, d, skin, 68)
    inst.edge(s, 0.181, 0.009, 0.097, thin, 64)
    s.add(
        drum(6, 0.049),
        inst.array(8, y=0.147, z=0.117, phase=0.5) @ X(pi / 2.0) @ S(0.014, 0.024, 0.014),
        filed,
    )
    # Integral cast counterweight opposite the crank and crescent flange.
    m0 = 0.916 if master else 0.773
    s.add(arch(0.647 if master else 0.731, 0.868, 0.151, pi - m0, pi + m0, 54), I, deep)
    s.add(
        arch(0.666 if master else 0.751, 0.857, 0.021, pi - m0 + 0.03, pi + m0 - 0.03, 47),
        T(z=0.071),
        spoke,
    )
    m = v([Z(a) @ T(x=-0.811, z=0.083) for a in np.linspace(-m0 + 0.09, m0 - 0.09, 10)])
    s.add(drum(9, 0.04), m @ X(pi / 2) @ S(0.019, 0.011, 0.019), black)
    s.add(drum(9), m @ X(pi / 2) @ S(0.009, 0.013, 0.009), dull)
    s.box((0.261, -0.0, 0.021), (0.351, 0.272, 0.109), spoke, 0.193)
    for r, z, d, skin in [
        (0.183, 0.009, 0.153, deep),
        (0.151, 0.073, 0.06, spoke),
        (0.131, 0.091, 0.058, hub),
        (0.098, 0.133, 0.067, thin),
        (0.079, 0.216, 0.159, oil),
    ]:
        s.cyl((radius, 0.0, z), r, d, skin, X(pi / 2.0), n=48, b=0.039)


def thrust(s, ms, r, skin, deep_cap=True):
    # Bronze bearing, castellated locking cap and slot, in a forged big end.
    m = v(ms) @ S(r)
    for rr, y, d, f, n in [
        (1.0, 0.0, 0.751, skin, 52),
        (0.963, 0.32, 0.172, hub, 48),
        (0.816, 0.451, 0.19, bronze, 48),
        (0.762, 0.472, 0.19, thin, 48),
        (0.698, 0.562, 0.131, ash, 48),
        (0.542, 0.616, 0.151, oil, 38),
        (0.381, 0.671, 0.16, filed, 8),
        (0.336, 0.769, 0.147, dull, 8),
        (0.259, 0.821, 0.101, carbon, 21),
    ]:
        if not deep_cap and y > 0.616:
            continue
        s.add(drum(n, 0.046), m @ T(y=0.0, z=y) @ X(pi / 2) @ S(rr, d, rr), f)
    s.add(rim(0.042, 45, 7), m @ T(z=0.541) @ X(pi / 2) @ S(0.739), inst.sheen)
    s.add(
        drum(6, 0.033),
        (m.reshape(-1, 1, 4, 4) @ inst.array(8, y=0.887, z=0.438, phase=0.5)).reshape(-1, 4, 4)
        @ X(pi / 2)
        @ S(0.068, 0.107, 0.068),
        inst.ironblack,
    )
    if deep_cap:
        s.add(cube(0.057, 1), m @ T(z=0.862) @ S(0.681, 0.077, 0.071), filed)


def rod_eye(s, l, w, d, skin, shade=black, screw=True):
    # The relieved web follows the I-section and drilled oil holes.
    loop = [
        (0.0, w * 0.84),
        (0.113, w * 0.77),
        (0.24, w * 0.521),
        (l - 0.227, w * 0.432),
        (l - 0.157, w * 0.566),
        (l, w * 0.721),
    ]
    s.add(solid(loop + [(x, -y) for x, y in loop[::-1]], d), I, skin)
    s.box((l * 0.5, 0.0, d * 0.496), (l - 0.343, w * 0.57, d * 0.117), shade, 0.15)
    for k in (-1, 1):
        s.box(
            (l * 0.5, k * w * 0.295, d * 0.55),
            (l - 0.446, w * 0.076, d * 0.146),
            filed,
            0.123,
            Z(-k * 0.00191),
        )
    if screw:
        m = v([T(t, 0.0, d * 0.549) for t in (0.241, l - 0.241)])
        s.add(drum(6, 0.043), m @ X(pi / 2) @ S(0.022, 0.014, 0.022), carbon)
        s.add(drum(8, 0.037), m @ X(pi / 2) @ S(0.011, 0.019, 0.011), oil)


def valvegear(s, base, theta):
    def group(part):
        def k(c):
            a = theta(c)
            (ex, ey), b, d, p = pivot(a)
            if part == 0:
                return T(0.0, SR, 1.334) @ Z(a)
            if part == 1:
                return linkxy((ex, ey), b, 1.421)
            if part == 2:
                return linkxy(hinge, b, 1.344)
            if part == 3:
                return linkxy(d, p, 1.389)
            return T(p[0], p[1], 1.319)

        return s.group(k, base)

    s.under(group(0))
    k = hypot(radius, ecc_pin)
    s.add(
        cube(0.129),
        linkxy((radius, 0.0), (0.0, -ecc_pin), 0.0) @ T(x=0.5 * k) @ S(k, 0.102, 0.069),
        oil,
    )
    for x, y in [(radius, 0.0), (0.0, -ecc_pin)]:
        s.cyl((x, y, 0.0), 0.087, 0.105, oil, X(pi / 2), n=44)
        s.cyl((x, y, 0.054), 0.064, 0.037, hub, X(pi / 2), n=10)
        s.cyl((x, y, 0.078), 0.034, 0.044, black, X(pi / 2), n=7)
    s.under(group(1))
    rod_eye(s, ecc_rod, 0.074, 0.044, inst.steelblue, oil, False)
    thrust(s, v([I, T(x=ecc_rod)]), 0.081, hub)
    s.under(group(2))
    s.box((0.287, 0.0, 0.0), (0.841, 0.127, 0.069), carbon, 0.131)
    for v0 in (-1.0, 1.0):
        s.box((0.29, 0.061 * v0, 0.037), (0.694, 0.017, 0.024), filed, 0.121)
    for x in (0.0, hanger, 0.531 * hanger):
        s.cyl((x, 0.0, 0.0), 0.086, 0.12, dull, X(pi / 2), n=26)
        s.cyl((x, 0.0, 0.067), 0.058, 0.064, oil, X(pi / 2), n=16)
    s.under(group(3))
    rod_eye(s, spindle, 0.081, 0.047, dull, oil, False)
    thrust(s, v([I, T(x=spindle)]), 0.074, hub)
    s.under(group(4))
    s.cyl((0.57, 0.0, 0.0), 0.044, 1.139, filed, Z(pi / 2), n=26)
    s.box((0.0, 0.0, 0.0), (0.217, 0.116, 0.114), oil, 0.061)
    s.under(base)
    s.cyl((*hinge, 1.115), 0.086, 0.481, oil, X(pi / 2), n=27)
    s.box((2.791, 1.68, 1.053), (0.222, 0.386, 0.479), deep, 0.052, Z(-0.137))
    for j in range(3):
        s.cyl((2.77 + j * 0.11, 1.76, 1.269), 0.027, 0.049, dull, X(pi / 2), n=8)
    for x, r, l, f in [
        (4.61, 0.086, 0.17, thin),
        (4.73, 0.13, 0.166, hub),
        (5.031, 0.153, 0.617, deep),
        (5.493, 0.158, 0.267, oil),
        (5.627, 0.193, 0.041, filed),
        (5.679, 0.141, 0.064, black),
    ]:
        s.cyl((x, valve_y, 1.319), r, l, f, Z(pi / 2), n=32)
    for x in (4.842, 5.356):
        s.box((x, 1.372, 1.23), (0.119, 0.361, 0.316), ash, 0.062)
        s.cyl((x, 1.513, 1.319), 0.161, 0.074, thin, Z(pi / 2), n=30)


def driving(s, theta):
    pivot = s.parent
    for x in driver_axles:
        s.under(s.group(lambda c, x=x: T(x, SR, flank + 0.007) @ Z(theta(c)), pivot))
        wheelset(s, x == 0.0)

    def pin(c):
        a = theta(c)
        return T(radius * cos(a), radius * sin(a) + SR, 0.965)

    s.under(s.group(pin, pivot))
    rod_eye(s, 2.116, 0.122, 0.079, hub, oil)
    s.under(s.group(T(-2.116, 0.0, 0.0)))
    rod_eye(s, 2.116, 0.122, 0.079, hub, oil)
    thrust(s, v([I, T(x=4.232)]), 0.137, hub)
    thrust(s, T(x=2.116), 0.147, dull, False)
    for x in (0.0, 2.116, 4.232):
        s.box((x, 0.143, -0.021), (0.153, 0.069, 0.061), oil, 0.111)
        s.cyl((x, 0.183, -0.029), 0.025, 0.014, thin, n=8)
    s.under(s.group(lambda c: T(0, SR, 1.173) @ conrod(theta(c), radius, rod), pivot))
    rod_eye(s, rod, 0.158, 0.107, filed, carbon)
    thrust(s, I, 0.173, hub)
    thrust(s, T(x=rod), 0.143, hub)
    s.under(s.group(lambda c: T(slide(theta(c), radius, rod), SR, guide), pivot))
    s.box((0.0, 0.0, 0.0), (0.31, 0.329, 0.173), black, 0.123)
    s.cyl((0.0, 0.0, 0.04), 0.118, 0.18, dull, X(pi / 2), n=42)
    s.cyl((length / 2.0, 0.0, 0.0), 0.063, length, filed, Z(pi / 2), n=36)
    s.cyl((length, 0.0, 0.0), 0.251, 0.088, dull, Z(pi / 2), n=42)
    for k in (-1.0, 1.0):
        s.box((0.0, 0.181 * k, 0.0), (2 * shoe, 0.051, 0.207), bronze, 0.031)
    s.under(pivot)
    for k in (-1.0, 1.0):
        s.box((3.882, SR + k * 0.241, guide), (1.524, 0.068, 0.186), hub, 0.038)
        s.box((3.882, SR + k * 0.275, guide), (1.496, 0.011, 0.137), oil, 0.034)
    for x in (3.191, 4.426):
        s.box((x, SR, 0.906), (0.136, 0.647, 0.144), black, 0.084)
        inst.strain(
            s, v([T(x, SR + 0.239 * k, 1.147) @ X(pi / 2.0) for k in (-1.0, 1.0)]), 0.031, 3, dull
        )
    valvegear(s, pivot, theta)
    s.under(pivot)


if __name__ == "__main__":
    print(proof())
