"""A shellac deck, acoustic reproducer and brass petal horn.
In this insert the optics are in decimetres and the motor is geared for 78 rpm.
"""

from instrument import *
from seal import star
from scipy.interpolate import CubicSpline
from typefoundry import incise

ebony = mat("30140c", 0.14, 0.229, 0.0, 0.267, 420)
walnut = mat("66331b", 0.09, 0.371, 0.0, 0.419, 420)
rosewood = mat("451f14", 0.11, 0.321, 0.0, 0.327, 420, 1)
maple = mat("a56d34", 0.134, 0.361, 0.0, 0.333, 420, 1)
mahogany = mat("77361c", 0.11, 0.309, 0.0, 0.251, 420)
horn = mat("f4bf61", 0.88, 0.275, 0.0, 0.217, 421)
patina = mat("ab6728", 0.869, 0.329, 0.0, 0.392, 421)
shellac = mat("1e1714", 0.292, 0.253, 0.0, 0.177, 422)
paper = mat("101e35", 0.018, 0.502, 0.006, 0.19, 423)
paperold = mat("bfa174", 0.021, 0.651, 0.006, 0.233, 423)
leather = mat("531d19", 0.111, 0.495, 0.0, 0.341, 424)
pitch = mat("190f0c", 0.18, 0.43, 0.0, 0.227, 424)
green = mat("132f31", 0.147, 0.412, 0.0, 0.22, 424)
felt = mat("2d150f", 0.022, 0.78, 0.0, 0.327, 424)
dullgold = mat("e3ae5e", 0.731, 0.412, 0.0, 0.273, 421)
vermilion = mat("550c0c", 0.311, 0.313, 0.0, 0.22, 424)


def turntable(s):
    # The upper lip and the fine spiral share a single hub.
    s.cyl((0, -0.249, 0), 1.525, 0.101, ebony, n=176)
    s.cyl((0, -0.174, 0), 1.476, 0.097, brass, n=224)
    s.cyl((0, -0.114, 0), 1.441, 0.062, basalt, n=235)
    s.cyl((0.0, -0.072, 0), 1.484, 0.045, felt, n=228)
    holder = s.parent
    s.under(s.group(lambda c: Y((c.t - 116.32) * -tau * 78 / 60)))
    s.add(
        lathe(
            [
                (0.0, -0.049),
                (1.472, -0.049),
                (1.489, -0.036),
                (1.492, -0.019),
                (1.486, -0.007),
                (1.411, 0.0),
                (0.49, 0.0),
                (0.44, 0.004),
                (0.0, 0.004),
            ],
            384,
        ),
        I,
        shellac,
    )
    s.cyl((0, 0.006, 0), 0.441, 0.012, paper, n=212)
    for r in (0.105, 0.124, 0.172, 0.303, 0.395, 0.427):
        s.hoop((0, 0.014, 0), r, 0.0031, dullgold, n=132)
    for k in range(12):
        s.add(
            star(),
            Y(k * tau / 12) @ T(z=0.239, y=0.015) @ X(-pi / 2) @ S(0.042, 0.042, 0.005),
            brass,
        )
    s.cyl((0, 0.027, 0), 0.087, 0.039, brass, n=54)
    s.cyl((0, 0.083, 0), 0.044, 0.119, stainless, n=48, b=0.15)
    s.hoop((0, 0.099, 0), 0.043, 0.005, jet, n=46)
    for i in range(85):
        s.add(
            cube(0.01, 1),
            Y(tau * i / 85.0)
            @ T(0.0, 0.014, 0.361)
            @ S(0.007, 0.001, 0.031 if i % 5 == 0 else 0.012),
            dullgold,
        )
    s.under(holder)


basalt = mat("1c1916", 0.681, 0.329, 0.0, 0.161, 240)
CONTACT = (0.643, 0.0, 0.773)
SOUNDBOX = (0.683, 0.522, 0.821)


def head(s):
    # Steel needle, needle bar, isolators and the knurled tensioner.
    s.link(CONTACT, (0.647, 0.042, 0.778), 0.00274, chromeTip, n=16)
    s.link((0.647, 0.042, 0.778), (0.662, 0.213, 0.793), 0.008, chromeTip, n=24)
    s.link((0.654, 0.123, 0.783), (0.681, 0.411, 0.811), 0.021, stainless, n=16)
    s.link((0.658, 0.147, 0.791), (0.681, 0.373, 0.814), 0.039, gunmetal, n=30)
    for y, r, t, material in [
        (0.161, 0.041, 0.019, brass),
        (0.181, 0.041, 0.023, chromeTip),
        (0.207, 0.062, 0.047, basalt),
        (0.264, 0.047, 0.044, brass),
        (0.309, 0.051, 0.041, iridium),
    ]:
        s.cyl(
            (0.662 + (y - 0.2) * 0.107, y, 0.791 + (y - 0.2) * 0.097),
            r,
            t,
            material,
            rot=X(0.091) @ Z(-0.103),
            n=34,
            b=0.056,
        )
    orig = s.parent
    s.under(s.group(T(SOUNDBOX) @ Y(-0.219) @ Z(-0.097)))
    # Back and membrane.
    disc(s, 0.321, -0.074, 0.159, patina)
    disc(s, 0.314, 0.003, 0.054, gunmetal)
    disc(s, 0.286, 0.041, 0.063, brass)
    disc(s, 0.223, 0.071, 0.032, basalt)
    disc(s, 0.195, 0.089, 0.018, steelblue, 144)
    for i, r in enumerate([0.143, 0.182, 0.201, 0.231, 0.277, 0.303]):
        edge(
            s,
            r,
            0.006,
            0.093 - 0.006 * i,
            [stainless, brass, rivet, sheen, bright, gunmetal][i],
            116,
        )
    disc(s, 0.074, 0.096, 0.033, stainless, 84)
    disc(s, 0.036, 0.116, 0.017, gunmetal, 72)
    s.add(cube(0.012), array(86, 0, 0.239, 0.081) @ S(0.004, 0.028, 0.006), bright)
    panhead(s, array(8, 0, 0.272, 0.072, 0.417) @ S(0.017), stainless)
    s.add(
        ribbon(
            [
                (0, -0.405, -0.013),
                (0, -0.321, 0.024),
                (0, -0.263, 0.132),
                (0, -0.09, 0.137),
                (0, 0.0, 0.126),
            ],
            [0.036, 0.031, 0.021, 0.011, 0.011],
            13,
        ),
        I,
        stainless,
    )
    s.box((0.0, -0.32, 0.014), (0.107, 0.111, 0.152), rub, 0.111)
    s.cyl((-0.073, -0.318, 0.023), 0.036, 0.047, gunmetal, Z(pi / 2), n=14)
    s.cyl((-0.109, -0.318, 0.016), 0.056, 0.034, bright, Z(pi / 2), n=30)
    s.cyl((-0.127, -0.318, 0.029), 0.022, 0.014, jet, Z(pi / 2), n=6)
    s.add(cube(0.027), T(-0.135, -0.317, 0.033) @ X(0.18) @ S(0.019, 0.071, 0.017), brass)
    disc(s, 0.153, -0.173, 0.072, gunmetal, 72)
    disc(s, 0.145, -0.223, 0.051, brass, 72)
    s.under(orig)
    panhead(s, T(0.654, 0.213, 0.86) @ S(0.024), stainless)


iridium = mat("665948", 0.823, 0.319, 0.0, 0.192, 240)
chromeTip = mat("e1d7c6", 0.878, 0.16, 0.0, 0.157, 240)


def neck(s):
    # A continuously tapered tonearm leads to a ball joint at the rear corner.
    curve = v(
        [
            (0.724, 0.522, 0.61),
            (0.769, 0.548, 0.423),
            (0.924, 0.603, 0.268),
            (1.121, 0.653, 0.223),
            (1.426, 0.721, 0.096),
            (1.551, 0.799, -0.183),
            (1.543, 0.973, -0.718),
            (1.496, 1.069, -1.304),
            (1.48, 1.121, -1.573),
        ]
    )
    t = np.arange(len(curve))
    u = np.linspace(0, t[-1], 119)
    p = CubicSpline(t, curve, axis=0)(u)
    s.pipe(p, np.linspace(0.087, 0.143, len(p)), stainless, n=35)
    for k in [3, 6, 9, 13, 31, 67, 71, 99, 104, 108]:
        r = 0.107 + 0.056 * k / len(p)
        s.add(drum(40, 0.066), bar(p[k - 1], p[k + 1], r), [iridium, brass, patina][k % 3])
    s.cyl((1.48, 0.319, -1.573), 0.124, 1.71, gunmetal, n=48)
    s.add(ball(36, 21), T(1.48, 1.121, -1.573) @ S(0.221), brass)
    for y, r, h in [
        (-0.284, 0.259, 0.161),
        (-0.116, 0.174, 0.181),
        (0.692, 0.187, 0.227),
        (0.84, 0.152, 0.133),
    ]:
        s.cyl((1.48, y, -1.573), r, h, brass, n=60)
        s.hoop((1.48, y + 0.35 * h, -1.573), r, 0.011, bright, n=60)
    # Large bell drawn along a flaring curve. Transport a tangent basis to avoid
    # a twist where the throat starts vertically.
    key = v(
        [
            (1.48, 1.116, -1.573),
            (1.47, 1.649, -1.637),
            (1.314, 2.218, -1.806),
            (0.748, 2.59, -1.911),
            (0.113, 2.791, -1.834),
            (-0.339, 2.897, -1.547),
            (-0.694, 3.126, -0.928),
            (-0.959, 3.349, -0.161),
        ]
    )
    h = np.array([0.146, 0.167, 0.206, 0.263, 0.402, 0.65, 1.118, 2.079])
    sub = np.r_[np.linspace(0, 5, 49)[:-1], np.linspace(5, 7, 69)]
    curve = CubicSpline(np.arange(len(key)), key, axis=0)(sub)
    rad = CubicSpline(np.arange(len(h)), h)(sub)
    tangent = unit(np.gradient(curve, axis=0))
    right = v([1.0, 0.0, 0.0])
    R = []
    for forward in tangent:
        right = unit(right - forward * np.dot(right, forward))
        R.append(right)
    right = v(R)
    up = np.cross(tangent, right)
    a = np.linspace(0.0, tau, 289)
    t = sub[:, None] / 7
    f = 12.0 * a
    rib = 0.01 * np.sin(f * 0.5) ** 4 + 0.032 * np.sin(f * 0.5) ** 8
    scallop = 0.084 * np.sin(f * 0.5) ** 2
    axes = right[:, None, :] * np.cos(a)[None, :, None] + up[:, None, :] * np.sin(a)[None, :, None]
    radius = rad[:, None] * (1.0 - rib * t**8)
    base = curve[:, None, :] + tangent[:, None, :] * (scallop * t**12)[..., None]
    xx = base + radius[..., None] * axes
    inn = base + (radius - 0.017)[..., None] * axes
    for cols, flip in [(xx, False), (inn, True)]:
        y0 = np.broadcast_to(t, cols.shape[:2])
        x0 = np.broadcast_to(a / tau, cols.shape[:2])
        s.add(
            surface(*np.moveaxis(cols, -1, 0), uv=np.stack((x0, y0), axis=-1), flip=flip),
            I,
            horn if flip else patina,
        )
    for j in range(12):
        k = 24 * j
        s.pipe((inn - 0.006 * axes)[41:, k], np.linspace(0.006, 0.021, len(sub) - 41), bright, n=7)
        s.pipe((xx + 0.004 * axes)[41:, k], np.linspace(0.006, 0.019, len(sub) - 41), dullgold, n=7)
    for k in [-1, -4, -7, 42, 38, 31, 29, 25, 11, 8]:
        s.pipe(
            xx[k],
            0.032 if k == -1 else (0.011 if k < 0 else 0.023),
            bright if k % 3 else gunmetal,
            n=9,
        )
    for n in (-4, -8, -14):
        s.pipe(inn[n], 0.014 if n == -4 else 0.007, bright, n=7)


def deck(s):
    for y, w, d, h, plank in [
        (-2.01, 4.474, 4.473, 0.16, ebony),
        (-1.892, 4.316, 4.391, 0.158, walnut),
        (-1.763, 4.29, 4.273, 0.107, brass),
        (-1.681, 4.231, 4.227, 0.133, ebony),
        (-1.139, 4.061, 4.116, 1.021, walnut),
        (-0.663, 4.136, 4.253, 0.112, rosewood),
        (-0.598, 4.328, 4.347, 0.081, brass),
        (-0.521, 4.441, 4.455, 0.132, walnut),
        (-0.396, 4.524, 4.521, 0.173, mahogany),
        (-0.341, 4.253, 4.25, 0.134, ebony),
    ]:
        s.box((0, y, 0), (w, h, d), plank, 0.064)
    for sign in (-1, 1):
        for other in (-1, 1):
            s.add(
                lathe(
                    [
                        (0, -2.337),
                        (0.242, -2.337),
                        (0.251, -2.303),
                        (0.231, -2.206),
                        (0.204, -2.163),
                        (0.222, -2.107),
                        (0.277, -2.076),
                        (0.277, -2.014),
                        (0, -2.014),
                    ],
                    38,
                ),
                T(sign * 1.771, 0, other * 1.723),
                ebony,
            )
            x = sign * 1.785
            z = other * 1.803
            s.cyl((x, -1.137, z), 0.217, 1.171, ebony, n=40)
            for y in [-1.59, -1.53, -0.757, -0.713]:
                s.hoop((x, y, z), 0.231, 0.022, brass)
            panhead(s, T(sign * 1.89, -0.257, other * 1.914) @ X(-pi / 2) @ S(0.037), brass)
    s.box((0, -1.161, 2.081), (3.477, 0.71, 0.077), rosewood, 0.071)
    s.box((0, -1.161, 2.123), (2.676, 0.53, 0.056), maple, 0.081)
    s.box((0, -1.161, 2.164), (2.551, 0.461, 0.054), ebony, 0.084)
    s.box((0, -1.161, 2.19), (1.68, 0.371, 0.038), brass, 0.086)
    s.box((0, -1.161, 2.219), (1.517, 0.288, 0.033), pitch, 0.078)
    incise(s, "EUROPA", (0, -1.162, 2.239), 1.173, 0.011, brass, 0.166)
    panhead(s, v([T(x, -1.161, 2.216) @ S(0.034) for x in (-0.794, 0.794)]), stainless)
    s.cyl((2.071, -1.283, 0.211), 0.176, 0.241, brass, rot=Z(pi / 2))
    s.link((2.193, -1.283, 0.211), (2.62, -1.283, 0.211), 0.066, brass)
    s.link((2.62, -1.283, 0.211), (2.62, -1.901, 0.527), 0.071, gunmetal)
    s.link((2.62, -1.901, 0.527), (3.257, -1.901, 0.527), 0.074, chromeTip)
    s.add(ball(34, 24), T(3.018, -1.901, 0.526) @ S(0.28, 0.136, 0.136), ebony)


def player(s):
    deck(s)
    neck(s)
    turntable(s)
    head(s)
