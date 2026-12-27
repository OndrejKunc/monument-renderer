"""The interruption. A glazed two-aspect stop signal and four index drums."""

from instrument import *
from city import evening
from embers import spray
from edit import camera
from typefoundry import raised_type, legend
from canopy import copses
from glenway import grade

paint = mat("192427", 0.518, 0.343, 0.0, 0.235, 260)
shade = mat("131d23", 0.361, 0.476, 0.0, 0.229, 260)
back = mat("12161a", 0.446, 0.419, 0.0, 0.216, 260)
coal = mat("141619", 0.217, 0.568, 0.0, 0.331, 243)
fibre = mat("0e1114", 0.058, 0.465, 0.0, 0.341, 232)
umber = mat("623328", 0.492, 0.451, 0.0, 0.219, 246)
porcelain = mat("d4d6c9", 0.013, 0.236, 0.0, 0.063)
housing = mat("283436", 0.533, 0.332, 0.0, 0.318, 260)
bracket = mat("3a4443", 0.721, 0.377, 0.0, 0.34, 243)
rust = mat("6b4028", 0.437, 0.556, 0.0, 0.35, 243)
slot = mat("0b1014", 0.31, 0.445, 0.0, 0.29, 260)
front = mat("172127", 0.417, 0.443, 0.0, 0.19, 260)
weather = mat("39373b", 0.728, 0.38, 0.0, 0.238, 260)


def ridge(s):
    # A distant hillside with telegraph strokes in the foreground.
    rng = np.random.default_rng(413)
    x, z = np.meshgrid(np.linspace(-480.0, 486.0, 237), np.linspace(-417.0, -23.0, 233))
    y = grade(x, z) - 14.0
    s.add(surface(x, y, z, flip=True), I, mat("383421", 0.067, 0.863, 0.0, 0.393, 250))
    xx, zz = rng.uniform([-221.0, -155.0], [214.0, -25.0], (1462, 2)).T
    p = np.c_[xx, grade(xx, zz) - 14.0, zz]
    copses(s, p, rng.uniform(6.0, 13.0, len(p)), lod=0, seed=713)
    # A station awning, skylights, iron trusses and incandescent platform lamps.
    for j in range(2):
        x0 = -2.871 if j == 0 else 8.67
        w = 9.871
        z = -17.4 - j * 6.17
        s.box((x0, -2.14, z), (w, 5.117, 7.77), umber, 0.013)
        for k in (-1, 1):
            s.box((x0, 1.076, z + k * 2.236), (w + 0.54, 0.11, 4.653), coal, 0.011, X(k * 0.287))
            s.box((x0, 0.489, z + k * 4.408), (w + 0.54, 0.178, 0.174), ironblack)
        for x in x0 + np.arange(-4.313, 4.49, 0.761):
            tint = rng.uniform(0.077, 5.71) ** 1.11 if rng.random() < 0.691 else 0.0
            s.box((x, -1.0, z + 3.912), (0.553, 1.853, 0.049), lit("ffbc6e", tint))
            s.box((x, -1.0, z + 3.948), (0.061, 1.965, 0.083), paint)
            s.box((x, -0.74, z + 3.954), (0.601, 0.073, 0.082), paint)
    for k in (-1.0, 1.0):
        x = 3.831 * k
        for j in range(11):
            z = -3.11 - j * 3.746
            s.cyl((x, -2.844, z), 0.063, 5.34, ironblack, n=13)
            s.cyl((x, -0.203, z), 0.141, 0.267, oil, n=14)
            s.cyl((x, 0.023, z), 0.172, 0.374, lit("ffaa4f", 13.6), n=14)
            s.cyl((x, 0.184, z), 0.231, 0.136, ironblack, n=14)
        # One arc to the next, attached at the insulator crowns.
        xx = k * (1.553 if k == 1.0 else 4.237)
        for j in range(4):
            z = -4.85 - j * 13.39
            s.cyl((xx, -0.97, z), 0.093, 8.231, mat("443329", 0.043, 0.613, 0.0, 0.541, 21), n=19)
            for y in (1.873, 2.447):
                s.box((xx, y, z), (1.691, 0.081, 0.088), rust)
                for q in np.arange(4):
                    xt = xx + (q - 1.5) * 0.443
                    for a in range(3):
                        s.cyl((xt, y + 0.13 - a * 0.043, z), 0.063, 0.033, porcelain, n=10)
                    if j < 3:
                        s.pipe(
                            [
                                (xt, y + 0.127 - 0.313 * 4.0 * u * (1.0 - u), z - u * 13.39)
                                for u in np.linspace(0.0, 1.0, 19)
                            ],
                            0.009,
                            black,
                            n=6,
                        )


@lru_cache(1)
def Fresnel():
    # Real sawtooth profilings under the front gasket. The film shader samples
    # their curvature on a denser scale for prismatic facets and scattering.
    steps = []
    steps.append((0.0, 0.0473))
    for j in range(19):
        for x, h in [(0.071, -0.00117), (0.49, -0.000297), (0.78, 0.000653), (0.976, 0.000836)]:
            r = 0.119 * (j + x) / 19.0
            steps.append((r, 0.0473 - 0.0237 * (r / 0.119) ** 2 + h))
    steps.extend([(0.119, 0.0211), (0.12, 0.008), (0.0, 0.006)])
    return lathe(steps, 146).place(X(pi / 2))


def hood(s):
    # Raised lip, a return on the outside, runoff channels and real fasteners.
    u = np.linspace(-0.344, pi + 0.344, 112)[None, :]
    z = np.linspace(0.0, 1.0, 31)[:, None]
    r = 0.142 + 0.0176 * z + 0.0029 * smooth_rise(0.86, 1.0, z)
    x = r * np.cos(u)
    y = r * np.sin(u)
    d = 0.104 + z * (0.198 + 0.116 * np.sin(u))
    inside = surface(x, y, d)
    outside = surface(x * 1.028, y * 1.028, d - 0.001, flip=True)
    s.add(inside, I, back)
    s.add(outside, I, paint)
    s.pipe(np.c_[x[-1] * 1.011, y[-1] * 1.011, d[-1]], 0.0048, weather, 12)
    for i in [0, -1]:
        s.pipe(np.c_[x[:, i], y[:, i], d[:, i]], 0.0043, weather, n=9)
    for a in [0.076, 0.473, 0.79]:
        r = 0.145 + 0.0171 * a
        u0 = np.linspace(-0.347, pi + 0.347, 60)
        s.pipe(
            np.c_[r * np.cos(u0), r * np.sin(u0), 0.105 + a * (0.198 + 0.116 * np.sin(u0))],
            0.0024,
            bracket,
            8,
        )
    pad = v(
        [Z(t) @ T(0.157, 0.0, 0.0) @ Y(pi / 2.0) for t in [0.0, 0.49, 1.076, 1.79, 2.39, 3.141]]
    )
    for q in (0.144, 0.182):
        m = T(z=q) @ pad
        s.add(drum(16, 0.05), m @ X(pi / 2) @ S(0.012, 0.006, 0.012), black)
        s.add(drum(7, 0.09), m @ T(z=0.004) @ X(pi / 2.0) @ S(0.008, 0.009, 0.008), steelblue)


def smooth_rise(a, b, t):
    return ease(np.clip((t - a) / (b - a), 0.0, 1.0))


def aspect(s, k):
    for z, r, h, skin in [
        (-0.054, 0.211, 0.106, shade),
        (0.017, 0.188, 0.072, paint),
        (0.038, 0.172, 0.051, bracket),
        (0.076, 0.148, 0.081, paint),
        (0.107, 0.141, 0.029, black),
        (0.129, 0.136, 0.021, gunmetal),
        (0.141, 0.122, 0.009, slot),
    ]:
        disc(s, r, z, h, skin, 86)
    for r, w, z, skin in [
        (0.187, 0.003, 0.054, steelblue),
        (0.178, 0.005, 0.054, shade),
        (0.139, 0.006, 0.119, inst_metal),
        (0.13, 0.007, 0.14, oil),
        (0.123, 0.005, 0.151, back),
        (0.12, 0.003, 0.157, steelblue),
    ]:
        edge(s, r, w, z, skin, 92)
    s.add(
        Fresnel(),
        T(z=0.137),
        mat("ff1b06" if k < 0 else "02fc81", 0.056, 0.173, 1.0, 0.017, 261, k),
    )
    strain(s, array(10, x=0.165, z=0.051, phase=0.5) @ X(pi / 2), 0.011, 3, steelblue)
    hood(s)
    for k in (-1, 1):
        m = T(0.217 * k, 0.0, 0.012)
        s.add(cube(0.061), m @ S(0.043, 0.293, 0.051), paint)
        s.add(drum(17, 0.047), m @ T(z=0.029) @ S(0.021, 0.291, 0.021), weather)
        for i in range(-2, 3):
            s.add(drum(17, 0.03), m @ T(y=i * 0.046, z=0.029) @ S(0.024, 0.012, 0.024), gunmetal)
        for side in (-1, 1):
            s.add(cube(0.139), m @ T(0.0, side * 0.116, 0.024) @ S(0.066, 0.053, 0.019), bracket)
            panhead(s, m @ T(y=side * 0.116, z=0.044) @ S(0.013), steelblue)


inst_metal = mat("2b3234", 0.816, 0.219, 0.0, 0.18, 242)


def signal(small=False):
    s = Scene(small)
    ridge(s)
    s.cyl((0.0, -2.983, -0.255), 0.098, 5.992, weather, n=47)
    s.box((0.0, 0.0, -0.071), (0.521, 0.947, 0.173), shade, 0.057)
    s.box((0.0, 0.0, -0.082), (0.581, 1.036, 0.039), paint, 0.044)
    s.box((0.0, 0.0, -0.211), (0.384, 0.854, 0.31), paint, 0.106)
    for y in [-0.537, -0.491, -0.412, -0.251, 0.163, 0.341]:
        s.cyl((0.0, y, -0.254), 0.157, 0.041, bracket, n=36)
    for k in (-1, 1):
        s.under(s.group(T(y=0.217 * k), 0))
        aspect(s, k)
        s.under(0)
        s.box((k * 0.258, 0.0, -0.054), (0.016, 1.033, 0.031), inst_metal)
        for y in (-0.441, 0.441):
            panhead(s, T(0.221 * k, y, 0.024) @ Z(y * 3.419) @ S(0.015), steelblue)
        s.box((k * 0.179, 0.0, -0.241), (0.07, 1.117, 0.089), bracket, 0.023)
        s.pipe(
            [
                (0.21 * k, 0.113, -0.23),
                (0.248 * k, -0.369, -0.229),
                (0.241 * k, -0.621, -0.218),
                (0.214 * k, -0.676, -0.213),
                (0.127 * k, -0.757, -0.193),
                (0.073 * k, -0.871, -0.176),
                (0.063 * k, -1.998, -0.199),
            ],
            0.014,
            fibre,
        )
    for y in [-0.487, 0.487]:
        s.box((0.0, y, -0.013), (0.484, 0.036, 0.091), housing, 0.071)
        s.box((0.0, y, 0.031), (0.417, 0.017, 0.007), steelblue, 0.056)
    rng = np.random.default_rng(613)
    for i in range(2):
        q = spray(
            s,
            134,
            at=62.47,
            pos=(0.0, 0.57, 0.001),
            spread=(0.736, 0.63, 1.081),
            vel=(-0.394, -3.612, -0.163),
            variation=(0.104, 0.263, 0.114),
            color=(1.371, 1.716, 2.27),
            r=0.0012,
            mode=2,
            seed=761 + i,
        )
        q[:, 7] = 0.461
        q[:, 3] = rng.uniform(0.0, 0.461, len(q))
    return s


def stop(c):
    k = int(c.tall)
    evening(c, 0.61)
    c.sun = (-0.361, 0.479, -0.766)
    c.sky = (0.061, 0.144, 0.276)
    c.horizon = (0.644, 0.373, 0.249)
    c.key = (3.306, 2.085, 1.361)
    c.ambient = 0.762
    c.interior = 0.0
    c.env = 0.744
    c.fog = (0.186, 0.226, 0.301)
    c.density = 0.0281
    c.cloud = 1.167
    c.rays = 0.137
    c.exposure = 0.581
    c.bloom = 0.642
    c.contrast = 1.149
    c.reflections = 0.651
    c.probe = (7, 0.573, 0.233)
    c.yaw = -0.312
    c.shadow = (0.0, 0.0, 0.0, 1.43)
    c.aux[1, 2] = smooth(62.93, 62.972, c.t)
    c.type = 260.0
    c.lamp(0, (-0.611, 0.689, 0.583), (0.493, 0.541, 0.727), 0.218, 0.004)
    c.lamp(1, (0.0, 0.217, 0.227), v([0.002, 0.092, 0.032]) * (1.0 - c.aux[1, 2]), 0.081, 0.19)
    c.lamp(2, (0.0, -0.217, 0.227), v([0.207, 0.006, 0.003]) * c.aux[1, 2], 0.081, 0.211)
    c.lamp(3, (0.746, 0.076, -0.931), (1.884, 0.939, 0.371), 0.173, 0.003)
    c.lamp(4, (-0.867, 0.041, -0.231), (0.88, 1.243, 2.17), 0.243, 0.004)
    c.shade(0, 0.71, (0.0, 0.11, 0.08), 0.848)
    # Bring the red lens into the same corner as the fastest (right) drum.
    chase = c.u
    camera(
        c,
        ((0.686, -0.144, 2.21 + 0.484 * k), (0.0, 0.081, 0.09), 32.7, -3.3),
        ((-0.143, -0.326, 0.799 + 0.427 * k), (-0.088 + 0.087 * k, -0.217, 0.152), 35.0, 2.74),
        u=0.63 * chase + 0.37 * chase**2,
        aperture=0.019,
        near=0.026,
    )
    focus = v([0.0, 0.217 - 0.434 * smooth(62.817, 63.26, c.t), 0.175])
    c.focus = float(norm(c.eye - focus)[0])
    frame_mark(c, (0.0, -0.217, 0.181), 0.75 - 0.171 * k, 0.477, smooth(0.483, 0.996, c.u))


def frame_mark(c, point, x, y, blend=1.0):
    # A horizontal film-gate offset aligns the two tracked details without
    # crossing the screen axis between the shots. Use the same optical centre
    # for the blur, shadows and the geometry.
    vp = c.matrices((0.0, 0.0), (0.0, 0.0))[0]
    q = vp @ v([*point, 1.0])
    c.shift = v(c.shift) + blend * (v([2.0 * x - 1.0, 1.0 - 2.0 * y]) - q[:2] / q[3])


def bronze_case(s):
    # Knurled edge, individual slotted brass fittings and enamel stripes.
    for sign in (-1, 1):
        m = T(0.0, sign * 0.282, 0.131)
        for t, rj, h, f in [
            (-0.035, 0.029, 0.048, brass),
            (0.0, 0.013, 0.024, gunmetal),
            (0.039, 0.033, 0.026, gunmetal),
            (0.06, 0.007, 0.029, bright),
            (0.077, 0.023, 0.018, steelblue),
            (0.091, 0.007, 0.021, brass),
        ]:
            s.add(cube(0.066, 1), m @ T(y=t * sign) @ S(1.605, rj, h), f)
        for t in (0.0, 0.044, 0.099):
            s.box((sign * (0.799 + t), 0.0, 0.141), (0.044, 0.751, 0.049), gunmetal, 0.083)
        s.box((sign * 0.831, 0.0, 0.159), (0.137, 0.714, 0.043), oil, 0.056)
        s.box((sign * 0.782, 0.0, 0.17), (0.038, 0.693, 0.039), brass, 0.086)
        s.box((sign * 0.819, 0.0, 0.173), (0.013, 0.637, 0.018), bezel, 0.04)
        screw = v(
            [
                T(sign * 0.862, y, 0.193) @ Z(y * 13.384) @ S(0.023)
                for y in np.linspace(-0.317, 0.317, 5)
            ]
        )
        panhead(s, screw, brass)
        m = v([T(sign * 0.949, y, 0.167) for y in (-0.356, 0.356)])
        s.add(drum(32, 0.039), m @ X(pi / 2) @ S(0.063, 0.036, 0.063), gunmetal)
        panhead(s, m @ Z(sign * 1.231) @ S(0.044), inst_metal)
        field = v([T(0.024 * j, sign * 0.307, 0.153) for j in range(-32, 33)])
        barv = np.ones(65) * 0.023
        barv[::5] = 0.041
        s.add(
            cube(0.071, 1),
            field @ series(np.zeros((65, 3)), np.c_[barv * 0.127, barv, barv * 0.181]),
            brass,
        )
        # Recessed latch and reset spindle at either end of the case.
        m = T(sign * 0.971, 0.0, 0.154)
        for rr, depth, z0, f in [
            (0.114, 0.064, 0.0, ironblack),
            (0.106, 0.022, 0.037, brass),
            (0.097, 0.034, 0.054, gunmetal),
            (0.086, 0.048, 0.077, ironblack),
            (0.073, 0.063, 0.133, steelblue),
        ]:
            s.add(drum(39, 0.056), m @ T(z=z0) @ X(pi / 2) @ S(rr, depth, rr), f)
        s.add(cube(0.097), m @ Z(-1.183 * sign) @ T(z=0.166) @ S(0.177, 0.037, 0.046), oil)
        s.add(cube(0.131), m @ Z(-1.183 * sign) @ T(z=0.191) @ S(0.146, 0.008, 0.013), brass)
        m = series(
            np.c_[np.linspace(-0.917, 0.917, 17), np.full(17, 0.452 * sign), np.full(17, 0.138)]
        )
        s.add(drum(7, 0.034), m @ X(pi / 2) @ S(0.017, 0.036, 0.017), brass)
    for k in range(3):
        x = (k - 1) * 0.381
        s.box((x, 0.0, 0.039), (0.016, 0.527, 0.071), black, 0.053)
        s.box((x, 0.0, 0.081), (0.007, 0.514, 0.019), brass, 0.064)
        for sign in (-1.0, 1.0):
            s.box((x, sign * 0.228, 0.106), (0.042, 0.027, 0.02), bronze, 0.019)
    # Blackened air intakes above and below the window for the vertical gate.
    for sign in (-1.0, 1.0):
        s.box((0.0, sign * 0.865, 0.115), (1.593, 0.635, 0.066), back, 0.051)
        s.box((0.0, sign * 1.217, 0.041), (2.681, 0.147, 0.219), bracket, 0.088)
        s.box((0.0, sign * 1.282, 0.0), (3.119, 0.053, 0.169), gunmetal, 0.088)
        louvres = v([T(y=sign * (0.63 + j * 0.104), z=0.142) @ X(-0.366 * sign) for j in range(5)])
        s.add(cube(0.06, 1), louvres @ S(1.412, 0.041, 0.092), weather)
        side = [T(sign * 0.814, y, -0.021) for y in (-0.88, 0.894)]
        s.add(cube(0.03, 1), v(side) @ S(0.059, 0.656, 0.379), gunmetal)
        s.add(cube(0.019, 1), v(side) @ S(0.012, 0.633, 0.406), oil)
        c0 = v([T(sign * 0.737, k * j, 0.159) for j in (0.58, 1.127) for k in (-1, 1)])
        panhead(s, c0 @ Z(0.687 * sign) @ S(0.022), steelblue)
    s.box((0.0, 0.438, 0.116), (1.794, 0.054, 0.045), oil, 0.043)
    s.box((0.0, -0.438, 0.116), (1.794, 0.054, 0.045), oil, 0.043)


def winding(c):
    k = int(c.tall)
    c.key = (2.18, 1.627, 1.22)
    c.sun = (0.783, 0.61, 0.483)
    c.contrast = 1.123
    c.probe = (1, 0.281, 0.191)
    c.yaw = -0.034
    c.exposure = 0.614
    c.bloom = 0.576
    c.env = 0.552
    c.reflections = 0.481
    c.shadow = (0.0, 0.0, 0.0, 1.37)
    c.lamp(0, (-0.79, 0.511, 0.677), (2.93, 3.47, 5.664), 0.251, 0.002)
    c.lamp(1, (1.135, 0.529, 1.023), (3.477, 2.139, 1.271), 0.313, 0.003)
    c.lamp(2, (0.0, -0.239, 0.491), (0.39, 0.119, 0.053), 0.18)
    c.lamp(3, (-0.123, 0.671, 0.324), (0.381, 0.741, 1.142), 0.213, 0.004)
    c.shade(0, 0.71, (0.0, 0.0, 0.0), 1.04)
    c.shade(1, 0.66, (0.06, 0.0, 0.0), 1.06)
    s = c.u * 0.89 + 0.11 * smooth(0.0, 0.721, c.u)
    camera(
        c,
        ((0.584, 0.26, 1.384 + 1.414 * k), (0.129 + 0.31 * k, 0.0, 0.0), 35.0, -5.73),
        ((0.003, -0.012, 1.72 + 3.717 * k), (0.0, 0.0, 0.0), 31.76, 0.0),
        u=s,
        aperture=0.016,
        near=0.027,
    )
    frame_mark(c, (0.5715, 0.0, 0.0), 0.75 - 0.171 * k, 0.477, 1.0 - smooth(0.0, 0.654, c.u))
    c.focus = float(norm(c.eye - v([0.56 - 0.56 * s, 0.0, 0.0]))[0])
