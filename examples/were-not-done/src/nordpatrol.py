"""Machinery of the Channel patrol cutter and the inflatable launch.
Dimensions are metres. The searchlight, azimuth drive and rotating lens
share their local frame with the atmospheric scattering integrator.
"""

from form import *
from typefoundry import incise

oxide = mat("47525e", 0.763, 0.331, 0.0, 0.204, 114, 0.47)
grey = mat("87919b", 0.651, 0.324, 0.0, 0.173, 114, 0.31)
stainless = mat("98a6ab", 0.884, 0.194, 0.0, 0.188, 114, 0.11)
satin = mat("bec6bf", 0.283, 0.423, 0.0, 0.141, 114, 0.43)
paint = mat("d6d3bf", 0.139, 0.468, 0.0, 0.146, 114, 0.49)
black = mat("0d1012", 0.278, 0.477, 0.0, 0.176, 114, 0.21)
rubber = mat("131519", 0.061, 0.722, 0.0, 0.289, 114, 0.12)
cable = mat("121213", 0.267, 0.482, 0.0, 0.121)
orange = mat("b64218", 0.241, 0.418, 0.0, 0.236, 114, 0.52)
navy = mat("1b2936", 0.731, 0.347, 0.0, 0.27, 114, 0.43)
red = mat("e73319", 0.077, 0.227, 3.717, 0.161)
green = mat("30cb9e", 0.087, 0.208, 3.21, 0.183)
lamp = mat("cde7fb", 0.191, 0.264, 0.0, 0.073, 116)
bronze = mat("775538", 0.841, 0.328, 0.0, 0.113)
glass = mat("20435b", 0.616, 0.183, 0.0, 0.112, 115)
deck = mat("373e43", 0.39, 0.573, 0.0, 0.273, 114, 0.374, 1.0)
oilskin = mat("18212c", 0.041, 0.583, 0.0, 0.291, 114, 0.08, 2.0)
ochre = mat("a68146", 0.134, 0.656, 0.0, 0.281, 114, 0.33, 2.0)


def thread(s, points, r=0.012, hue=cable):
    from scipy.interpolate import CubicSpline

    knots = v(points)
    arc = np.r_[0.0, np.cumsum(norm(np.diff(knots, axis=0)).ravel())]
    pts = CubicSpline(arc, knots)(np.linspace(0.0, arc[-1], len(knots) * 5))
    s.pipe(pts, r, hue, 8)


def hexes(s, base, r, count, thick=0.013, hue=stainless):
    turns = v([base @ Z(j * tau / count) @ T(x=r) @ X(pi / 2.0) for j in range(count)])
    s.add(drum(12, 0), turns @ S(thick * 1.393, thick * 0.626, thick * 1.393), oxide)
    s.add(drum(6, 0.077), turns @ S(thick, thick * 1.236, thick), hue)


def port(s, x, y, z, sz=1.0, red_side=True):
    # Navigation light in its shield, port red and starboard green.
    anchor = T(x, y, z) @ S(sz)
    s.add(drum(32, 0.037), anchor @ S(0.181, 0.312, 0.181), black)
    s.add(drum(43, 0.023), anchor @ S(0.186, 0.22, 0.186), red if red_side else green)
    cap = v([anchor @ T(y=i * 0.063) @ S(0.194, 0.013, 0.194) for i in (-2, -1, 0, 1, 2)])
    s.add(drum(36, 0.083), cap, black)
    big = v([anchor @ T(y=i * 0.147) @ S(0.214, 0.043, 0.214) for i in (-1, 1)])
    s.add(drum(36, 0.131), big, stainless)
    s.add(cube(0.061), anchor @ T(z=-0.151) @ S(0.363, 0.347, 0.073), black)


def light_head(s, yaw):
    """Salt-water resistant arc lamp on a two-axis yoke."""
    par = s.parent
    pivot = v([0.0, 8.427, 2.774])
    # Cast base and selector, bolted into the steel frame below the roof.
    s.under(s.group(T(pivot)))
    for y, r, h, col in [
        (-1.361, 0.411, 0.113, navy),
        (-1.29, 0.364, 0.047, stainless),
        (-1.223, 0.281, 0.123, grey),
        (-0.931, 0.211, 0.671, oxide),
        (-0.743, 0.258, 0.331, satin),
        (-0.617, 0.277, 0.046, black),
        (-0.596, 0.286, 0.041, grey),
    ]:
        s.cyl((0.0, y, 0.0), r, h, col, n=64, b=0.042)
    hexes(s, T(y=-1.291) @ X(-pi / 2.0), 0.371, 12, 0.019)
    for h in np.arange(6) * 0.034 - 1.144:
        s.hoop((0.0, h, 0.0), 0.217, 0.011, black, n=57)
    for k in (-1.0, 1.0):
        s.cyl((k * 0.23, -1.181, 0.0), 0.073, 0.133, stainless, Z(pi / 2.0), n=32)
        s.cyl((k * 0.303, -1.181, 0.0), 0.044, 0.037, black, Z(pi / 2.0), n=21)
        thread(
            s,
            [
                (0.301 * k, -1.181, 0.0),
                (0.381 * k, -1.226, 0.0),
                (0.473 * k, -1.367, -0.11),
                (0.474 * k, -1.391, -0.377),
                (0.347 * k, -1.391, -0.664),
            ],
            0.027,
            cable,
        )
        s.cyl((0.347 * k, -1.383, -0.664), 0.061, 0.111, black, n=22)
    s.under(s.group(lambda c: Y(yaw(c.t))))
    s.cyl((0.0, -0.55, 0.0), 0.274, 0.067, grey, n=63)
    s.box((0.0, -0.491, 0.0), (1.003, 0.103, 0.341), satin, 0.116)
    for sign in (-1.0, 1.0):
        pos = T(x=0.474 * sign)
        s.add(cube(0.158), pos @ T(y=-0.207) @ S(0.111, 0.593, 0.307), satin)
        s.add(cube(0.211), pos @ T(sign * 0.054, -0.281, 0.0) @ S(0.023, 0.274, 0.217), grey)
        s.add(cube(0.096), pos @ T(sign * 0.073, -0.293, 0.0) @ S(0.011, 0.187, 0.134), navy)
        for k in range(6):
            s.add(
                cube(0.077),
                pos @ T(sign * 0.081, -0.349 + k * 0.022, 0.0) @ S(0.013, 0.009, 0.094),
                grey,
            )
        for a, b in ((-0.371, 0.114), (-0.371, -0.114), (-0.176, -0.114), (-0.176, 0.114)):
            s.add(
                drum(7, 0.17),
                pos @ T(sign * 0.076, a, b) @ Z(pi / 2.0) @ S(0.011, 0.019, 0.011),
                stainless,
            )
        s.cyl((sign * 0.457, 0.0, 0.0), 0.126, 0.21, black, Z(pi / 2.0), n=48)
        s.cyl((sign * 0.527, 0.0, 0.0), 0.161, 0.123, satin, Z(pi / 2.0), n=49)
        s.cyl((sign * 0.593, 0.0, 0.0), 0.103, 0.031, stainless, Z(pi / 2.0), n=39)
        s.cyl((sign * 0.614, 0.0, 0.0), 0.076, 0.023, navy, Z(pi / 2.0), n=33)
        hexes(s, T(x=0.591 * sign) @ Y(sign * pi / 2.0), 0.132, 9, 0.012)
        s.cyl((sign * 0.632, 0.0, 0.0), 0.046, 0.026, black, Z(pi / 2.0), n=27)
        thread(
            s,
            [
                (0.489 * sign, -0.321, -0.139),
                (0.461 * sign, -0.342, -0.247),
                (0.434 * sign, -0.227, -0.393),
                (0.317 * sign, -0.146, -0.431),
                (0.271 * sign, -0.087, -0.417),
            ],
            0.018,
            cable,
        )
    s.under(s.group(X(0.201)))
    # Barrel, heat fins and the turned rim ahead of the glass.
    prof = [
        (0.0, -0.423),
        (0.276, -0.423),
        (0.32, -0.369),
        (0.371, -0.284),
        (0.382, -0.256),
        (0.379, 0.226),
        (0.396, 0.239),
        (0.404, 0.261),
        (0.402, 0.287),
        (0.338, 0.309),
        (0.329, 0.267),
        (0.0, 0.267),
    ]
    s.add(lathe(prof, 104), X(pi / 2), satin)
    for z, r, h, col in (
        (-0.421, 0.306, 0.071, navy),
        (-0.457, 0.216, 0.041, stainless),
        (-0.486, 0.194, 0.067, black),
        (-0.313, 0.376, 0.071, grey),
        (0.151, 0.386, 0.017, black),
        (0.184, 0.387, 0.037, navy),
        (0.221, 0.397, 0.033, stainless),
        (0.234, 0.401, 0.014, black),
    ):
        s.cyl((0.0, 0.0, z), r, h, col, X(pi / 2.0), n=72)
    for z, r in [
        (-0.361, 0.339),
        (-0.34, 0.353),
        (-0.28, 0.378),
        (-0.234, 0.384),
        (0.111, 0.379),
        (0.297, 0.389),
    ]:
        s.hoop((0.0, 0.0, z), r, 0.013, stainless, X(pi / 2.0), n=76)
    hexes(s, T(z=-0.454), 0.251, 13, 0.017)
    hexes(s, T(z=0.301), 0.368, 20, 0.011)
    slots = v(
        [Z(tau * j / 44.0) @ T(0.0, 0.385, -0.143) @ S(0.019, 0.046, 0.169) for j in range(44)]
    )
    s.add(cube(0.114, 1), slots, oxide)
    s.add(drum(104, 0.041), T(z=0.284) @ X(pi / 2.0) @ S(0.327, 0.041, 0.327), lamp)
    s.hoop((0.0, 0.0, 0.302), 0.329, 0.017, black, X(pi / 2.0), n=98)
    s.hoop((0.0, 0.0, 0.311), 0.344, 0.011, stainless, X(pi / 2.0), n=98)
    # Rain visor and three fine impact guards clear of the glass.
    s.add(arch(0.384, 0.396, 0.184, start=0.19, end=pi - 0.19, n=80), T(z=0.371), satin)
    s.add(arch(0.389, 0.403, 0.019, start=0.19, end=pi - 0.19, n=80), T(z=0.458), stainless)
    for j in (-1, 0, 1):
        half = sqrt(0.341**2 - (0.183 * j) ** 2)
        s.link((-half, 0.183 * j, 0.329), (half, 0.183 * j, 0.329), 0.0079, black, n=8)
        for sign in (-1, 1):
            s.box((sign * half, 0.183 * j, 0.314), (0.034, 0.039, 0.037), grey, 0.084)
    s.link((0.0, -0.344, 0.331), (0.0, 0.344, 0.331), 0.0073, black, n=8)
    for sign in (-1.0, 1.0):
        s.add(
            cube(0.051),
            T(sign * 0.373, -0.119, -0.031) @ Z(-sign * 0.307) @ S(0.014, 0.073, 0.189),
            navy,
        )
        s.add(cube(0.061), T(sign * 0.387, 0.071, -0.081) @ S(0.016, 0.123, 0.114), grey)
    s.under(par)


def mast(s):
    # The scanner clears the reflector. Its tubular tower sits on through-bolted
    # feet. The paired backstays and rigging converge at the radio crosshead.
    roof = 7.004
    for side in (-1.0, 1.0):
        x = 1.417 * side
        for fore in (-1.0, 1.0):
            a = v([x, roof, -0.471 + 0.66 * fore])
            b = v([0.217 * side, 10.864, -0.471 + 0.211 * fore])
            s.link(a, b, 0.078, grey, 21)
            s.add(cube(0.061), T(a) @ S(0.413, 0.07, 0.39), oxide)
            hexes(s, T(a) @ T(y=0.037) @ X(-pi / 2.0), 0.174, 7, 0.017)
            for i in range(7):
                low = mix(a, b, i / 7.0)
                high = mix(a, b, (i + 1) / 7.0)
                s.link(low, mix(low, high, 0.17), 0.083, stainless, 14)
                if i % 2 == (side > 0):
                    s.link(low, high * v([-1.0, 1.0, 1.0]), 0.039, navy, 11)
                if side < 0.0:
                    s.link(low, low * v([-1.0, 1.0, 1.0]), 0.044, oxide, 12)
                if fore < 0.0:
                    shallow = mix(
                        v([x, roof, 0.189]), v([0.217 * side, 10.864, -0.26]), (i + 1) / 7.0
                    )
                    s.link(low, shallow, 0.032, grey, 11)
        # Flexible aerial and red marker.
        x1 = 1.547 * side
        s.cyl((x1, 7.114, -4.138), 0.133, 0.263, navy, n=25)
        s.cyl((x1, 9.14, -4.138), 0.032, 4.33, stainless, n=14)
        port(s, x1, 11.337, -4.138, 0.334, True)
        s.link((2.241 * side, 7.0, -4.477), (0.0, 12.714, -0.47), 0.017, oxide, 7)
        s.link((1.338 * side, 7.0, 2.307), (0.0, 12.714, -0.471), 0.011, cable, 5)
        for k in (-1.0, 1.0):
            s.link((x + 0.116 * k, 7.113, 0.172), (0.337 * side, 10.707, -0.117), 0.021, cable, 9)
    s.cyl((0.0, 10.347, -0.473), 0.119, 6.759, grey, n=34)
    s.cyl((0.0, 8.35, -0.471), 0.197, 2.699, oxide, n=27)
    for h in np.arange(11.04, 13.418, 0.416):
        s.cyl((0.0, h, -0.473), 0.14, 0.096, navy, n=22)
    s.cyl((0.0, 13.825, -0.473), 0.118, 0.17, mat("ffce8b", 0.0, 0.186, 3.187), n=19)
    for side in (-1.0, 1.0):
        p = v([2.11 * side, 11.12, -0.471])
        s.pipe([(0.0, 11.12, -0.471), p], 0.089, satin, 18)
        s.link((0.0, 10.373, -0.471), p, 0.051, grey, 14)
        s.cyl((p[0], 11.547, p[2]), 0.053, 0.874, stainless, n=18)
        port(s, p[0], 12.047, p[2], 0.611, True)
        s.cyl((p[0], 11.209, p[2]), 0.121, 0.153, navy, n=17)
    # Open array radar and its reflector drive.
    for sign in (-1.0, 1.0):
        s.link((sign * 0.691, 9.211, 0.064), (sign * 0.361, 9.483, 2.037), 0.067, grey, n=14)
        s.link((sign * 0.919, 8.402, 0.039), (sign * 0.361, 9.483, 2.037), 0.039, oxide, n=13)
    for z in np.linspace(0.0, 2.36, 8):
        s.box((0.0, 9.437, z), (0.974, 0.119, 0.13), grey, 0.057)
    s.box((0.0, 9.537, 1.947), (0.922, 0.087, 0.838), navy, 0.093)
    for r, y, h, hue in (
        (0.321, 9.604, 0.119, stainless),
        (0.291, 9.751, 0.267, satin),
        (0.27, 9.899, 0.072, black),
        (0.236, 9.934, 0.091, stainless),
    ):
        s.cyl((0.0, y, 1.947), r, h, hue, n=49)
    hexes(s, T(0.0, 9.663, 1.947) @ X(-pi / 2.0), 0.301, 17, 0.011)
    thread(
        s,
        [
            (-0.927, 8.717, 0.091),
            (-0.713, 8.879, 0.594),
            (-0.386, 9.297, 1.31),
            (-0.297, 9.58, 1.664),
            (-0.221, 9.741, 1.763),
        ],
        0.027,
        cable,
    )
    par = s.parent
    s.under(s.group(lambda c: T(0.0, 10.113, 1.947) @ Y(c.t * 2.761)))
    s.box((0.0, 0.0, 0.0), (3.417, 0.263, 0.428), satin, 0.116)
    for k in (-1.0, 1.0):
        s.box((0.0, 0.0, 0.214 * k), (3.219, 0.157, 0.021), grey, 0.087)
        s.box((1.47 * k, -0.036, 0.0), (0.061, 0.227, 0.427), black, 0.096)
        s.box((1.619 * k, 0.0, 0.0), (0.139, 0.26, 0.421), satin, 0.073)
    s.under(par)


def aft_engine(s, sign):
    par = s.parent
    s.under(s.group(T(sign * 0.536, 0.0, -4.579) @ X(-0.137)))
    s.box((0.0, 0.173, 0.0), (0.407, 1.127, 0.629), black, 0.193)
    s.box((0.0, 0.743, 0.0), (0.583, 0.749, 0.76), navy, 0.184)
    s.box((0.0, 0.951, 0.0), (0.597, 0.334, 0.776), oxide, 0.181)
    s.box((0.0, 0.823, 0.0), (0.597, 0.047, 0.773), black, 0.091)
    s.box((0.0, 0.818, -0.392), (0.512, 0.037, 0.021), orange, 0.037)
    s.box((0.0, -0.441, 0.061), (0.219, 1.12, 0.457), black, 0.143, X(0.147))
    for k in range(6):
        s.box((0.0, 0.917 + k * 0.023, -0.382), (0.431, 0.013, 0.024), black, 0.047)
    s.box((0.0, 1.104, -0.011), (0.331, 0.073, 0.437), navy, 0.131)
    for k in (-1, 1):
        thread(
            s,
            [
                (0.21 * k, 0.711, 0.189),
                (0.217 * k, 0.771, 0.326),
                (0.213 * k, 0.627, 0.431),
                (0.161 * k, 0.531, 0.677),
            ],
            0.027,
            cable,
        )
        s.cyl((0.29 * k, 0.717, 0.061), 0.071, 0.029, stainless, Z(pi / 2), n=17)
    s.under(par)


def cargo(s, base):
    # Secured gear bags, straps passing over the covers to the tie-downs.
    colors = ("625946", "454438", "554839", "493f35", "56524c", "48443e")
    rg = np.random.default_rng(864)
    for i, (x, z) in enumerate([(k * 0.447, z) for z in (-1.677, -2.576, -3.427) for k in (-1, 1)]):
        h = rg.uniform(0.379, 0.513)
        m = base @ T(x, 0.651 + h * 0.5, z) @ Y(rg.uniform(-0.041, 0.051))
        col = mat(colors[i], 0.073, 0.717, 0.0, 0.249, 114, 0.117, 2.0)
        # Seams stitched around a slightly sagging canvas shoulder.
        shape = cube(0.161, 4)
        p = shape.data[:, :3].copy()
        p[:, 1] -= 0.114 * (1.0 - 4.0 * p[:, 0] ** 2) * (1.0 - 4.0 * p[:, 2] ** 2)
        p[:, 1] += 0.019 * np.cos(17.861 * p[:, 2] + i + 0.731 * p[:, 0])
        p[:, 0] += 0.019 * np.cos(14.73 * p[:, 2] + i + 2.318 * p[:, 1])
        s.add(Shape(p, shape.indices.copy()), m @ S(0.827, h, 0.741), col)
        for k in (-1, 1):
            # Webbing and quick-release buckles.
            s.add(cube(0.119, 3), m @ T(z=k * 0.198) @ S(0.841, h + 0.016, 0.061), black)
            s.add(
                cube(0.084), m @ T(0.0, h * 0.5 + 0.011, k * 0.198) @ S(0.113, 0.023, 0.084), bronze
            )
            s.add(
                cube(0.084), m @ T(0.0, h * 0.5 + 0.026, k * 0.198) @ S(0.069, 0.013, 0.053), black
            )
            s.add(cube(0.037), m @ T(0.0, h * 0.21, 0.362 * k) @ S(0.713, 0.016, 0.019), ochre)
    for sign in (-1, 1):
        thread(
            s,
            [
                (sign * 0.879, 0.737, -1.341),
                (sign * 0.824, 1.046, -1.531),
                (sign * 0.216, 1.136, -2.269),
                (-sign * 0.611, 1.102, -3.144),
                (-sign * 0.876, 0.996, -3.611),
                (-sign * 0.89, 0.633, -3.991),
            ],
            0.016,
            ochre,
        )


def raft_console(s):
    # Folded metal console, protective hoop and a sealed luminous plotter.
    s.box((0.0, 1.083, 0.454), (0.947, 0.917, 0.647), navy, 0.061, X(0.113))
    s.box((0.0, 1.148, 0.77), (0.861, 0.637, 0.053), oxide, 0.069, X(0.113))
    s.box((0.0, 1.151, 0.798), (0.669, 0.453, 0.043), navy, 0.081, X(0.113))
    for i in range(7):
        s.box(
            (0.0, 1.117 + i * 0.032, 0.831 + i * 0.0037),
            (0.511, 0.013, 0.019),
            black,
            0.066,
            X(0.113),
        )
    for sign in (-1, 1):
        for y in (0.924, 1.374):
            s.cyl(
                (sign * 0.366, y, 0.829 + 0.113 * (y - 1.11)),
                0.021,
                0.024,
                stainless,
                X(pi / 2.0),
                n=11,
            )
        thread(
            s,
            [
                (sign * 0.471, 0.613, 0.657),
                (sign * 0.481, 0.876, 0.671),
                (sign * 0.488, 1.394, 0.733),
                (sign * 0.473, 1.817, 0.544),
                (sign * 0.439, 1.934, 0.481),
                (sign * 0.374, 1.973, 0.47),
            ],
            0.031,
            stainless,
        )
        s.link((0.477 * sign, 1.531, 0.689), (0.489 * sign, 1.593, 0.126), 0.023, stainless, n=11)
        s.link((0.477 * sign, 1.593, 0.126), (0.481 * sign, 0.723, 0.177), 0.023, stainless, n=11)
        s.box((sign * 0.446, 1.513, 0.51), (0.079, 0.034, 0.496), black, 0.109)
    s.link((-0.374, 1.973, 0.47), (0.374, 1.973, 0.47), 0.031, stainless, n=13)
    s.box((0.0, 1.721, 0.617), (0.906, 0.473, 0.027), glass, 0.031, X(-0.412))
    s.box((0.0, 1.538, 0.141), (0.611, 0.229, 0.127), black, 0.064, X(0.493))
    s.box(
        (0.0, 1.529, 0.076),
        (0.511, 0.137, 0.037),
        mat("5dbfb6", 0.091, 0.141, 1.63),
        0.081,
        X(0.493),
    )
    s.cyl((0.0, 1.341, 0.123), 0.099, 0.19, navy, X(pi / 2 - 0.49))
    s.hoop((0.0, 1.326, 0.0), 0.191, 0.023, stainless, X(pi / 2 - 0.49))
    for k in range(3):
        q = T(y=1.326) @ X(pi / 2 - 0.49) @ Y(k * tau / 3)
        s.add(cube(0.023), q @ T(x=0.086) @ S(0.167, 0.021, 0.047), black)
    s.box((0.347, 1.416, 0.139), (0.117, 0.147, 0.117), navy, 0.081)
    s.link((0.347, 1.416, 0.123), (0.349, 1.604, 0.049), 0.019, stainless)
    s.add(ball(11, 7), T(0.349, 1.604, 0.049) @ S(0.044), black)
    s.link((-0.437, 1.494, 0.543), (-0.443, 2.526, 0.267), 0.011, black, n=7)


def operator(s):
    # Life vest and slicker deform about a crouched seated pose.
    s.box((0.0, 0.863, -0.594), (0.553, 0.433, 0.571), rubber, 0.146)
    s.box((0.0, 1.151, -0.804), (0.494, 0.413, 0.18), rubber, 0.196, X(-0.141))
    upper = T(0.0, 1.023, -0.563) @ X(0.274)
    jacket = [
        (0.206, 0.0),
        (0.198, 0.119),
        (0.217, 0.219),
        (0.243, 0.437),
        (0.259, 0.471),
        (0.236, 0.529),
        (0.167, 0.591),
        (0.103, 0.602),
        (0.089, 0.647),
    ]
    s.add(lathe(jacket, 27, 9, 0.021, True), upper @ S(1.0, 1.0, 0.791), oilskin)
    vest = lathe(
        [(0.213, 0.147), (0.234, 0.292), (0.251, 0.434), (0.233, 0.477)], 26, smoothness=True
    )
    s.add(vest, upper @ S(1.0, 1.0, 0.869), navy)
    s.add(drum(24, 0.07), upper @ T(y=0.248) @ S(0.24, 0.041, 0.217), black)
    for k in (-1, 1):
        shoulder = upper @ T(k * 0.146, 0.477, 0.047) @ Z(-k * 0.33)
        s.add(ball(15, 9), shoulder @ S(0.083, 0.134, 0.167), navy)
        s.add(cube(0.086), shoulder @ T(y=0.111) @ S(0.032, 0.023, 0.143), ochre)
        sleeve = [
            (k * 0.223, 1.532, -0.381),
            (k * 0.286, 1.412, -0.399),
            (k * 0.299, 1.287, -0.326),
            (k * 0.247, 1.294, -0.186),
            (k * 0.177, 1.361, -0.011),
        ]
        thread(s, sleeve, 0.086, oilskin)
        s.link(sleeve[-2], sleeve[-1], 0.071, black)
        s.add(ball(13, 7), T(k * 0.177, 1.361, -0.011) @ S(0.064, 0.061, 0.084), rubber)
        thread(
            s,
            [
                (k * 0.146, 1.076, -0.561),
                (k * 0.219, 0.976, -0.291),
                (k * 0.271, 0.937, -0.134),
                (k * 0.267, 0.729, -0.209),
            ],
            0.112,
            navy,
        )
    head = T(0.0, 1.729, -0.276) @ X(0.029)
    s.add(ball(19, 12), head @ S(0.123, 0.151, 0.117), rubber)
    hood = lathe(
        [
            (0.0, -0.149),
            (0.127, -0.144),
            (0.149, -0.036),
            (0.137, 0.091),
            (0.104, 0.153),
            (0.063, 0.179),
            (0.0, 0.187),
        ],
        31,
        6,
        0.037,
        True,
    )
    s.add(hood, head @ T(z=-0.036) @ S(1.0, 1.0, 1.16), oilskin)
    s.add(ball(21, 11), head @ T(0.0, 0.014, 0.073) @ S(0.132, 0.073, 0.083), black)
    s.add(ball(21, 11), head @ T(0.0, 0.017, 0.089) @ S(0.121, 0.063, 0.071), glass)
    s.add(ball(21, 9), head @ T(0.0, 0.081, 0.069) @ S(0.148, 0.029, 0.127), navy)
    for k in (-1, 1):
        s.add(ball(13, 9), head @ T(0.129 * k, 0.014, 0.011) @ S(0.041, 0.091, 0.063), black)
    s.add(rim(0.191, 31, 9), upper @ T(y=0.577) @ S(0.169, 0.281, 0.191), navy)


def inflatable(s, hull):
    z, w, _, y1, _ = hull
    for side in (-1, 1):
        stations = np.c_[side * w, y1, z]
        track = stations.copy()
        path = track[::2]
        s.pipe(path, 0.311, rubber, 31)
        s.add(ball(26, 12), T(path[0]) @ S(0.311, 0.311, 0.434), rubber)
        s.add(ball(28, 16), T(path[-1]) @ S(0.309, 0.311, 0.301), rubber)
        angles = np.arctan(np.gradient(w, z)) * side
        facing = v(np.c_[np.cos(angles) * side, angles * 0, -side * np.sin(angles)])
        for dy in (-0.113, 0.0, 0.083):
            lip = stations + facing * sqrt(0.311**2 - dy * dy) + v([0.0, dy, 0.0])
            s.pipe(lip, 0.027 if dy == 0 else 0.015, navy if dy == 0 else black, 9)
        for j in range(6, len(z) - 3, 11):
            m = T(stations[j]) @ Y(angles[j]) @ X(pi / 2.0)
            s.add(wheel(0.978, 34), m @ S(0.319, 0.071, 0.319), black)
            s.add(wheel(0.978, 32), m @ T(y=0.037) @ S(0.317, 0.017, 0.317), oxide)
        # Recessed fabric patches, the D-rings and a continuous safety line.
        d = stations[[3, 12, 24, 36, 49, 61, 73, 84, 93, 99]] + v([0.0, 0.303, 0.0])
        for a, b in zip(d, d[1:]):
            m = T(a)
            s.add(cube(0.167), m @ S(0.144, 0.041, 0.21), black)
            s.add(rim(0.178, 17, 7), m @ T(y=0.048) @ X(pi / 2.0) @ S(0.057), oxide)
            q = v([a, mix(a, b, 0.367), mix(a, b, 0.707), b])
            q[:, 1] += [0.073, 0.036, 0.023, 0.073]
            q[1:3, 0] += 0.024 * side
            thread(s, q, 0.017, black)
        s.add(rim(0.178, 17, 7), T(d[-1]) @ T(y=0.048) @ X(pi / 2.0) @ S(0.057), oxide)
        aft_engine(s, side)
        s.pipe(np.c_[side * w * 0.719, y1 + 0.074, z][12:87], 0.021, black, 7)
        for i in range(7):
            s.box((0.601 * side, 0.741, 1.271 + 0.211 * i), (0.061, 0.039, 0.127), black, 0.111)
    s.add(cube(0.047), T(0.0, 0.817, 2.411) @ X(-0.081) @ S(1.207, 0.112, 1.528), navy)
    q = T(0.0, 0.886, 2.371) @ X(-0.081)
    s.add(cube(0.073), q @ S(0.971, 0.051, 1.334), deck)
    s.add(cube(0.073), q @ T(z=0.416, y=0.036) @ S(0.29, 0.034, 0.093), oxide)
    for x in (-0.431, 0.431):
        for z1 in (-0.608, 0.609):
            s.add(drum(6, 0.0), q @ T(x, 0.033, z1) @ S(0.027, 0.027, 0.027), stainless)
    s.link((0.0, 1.12, 3.713), (0.0, 1.391, 3.731), 0.071, black)
    s.box((0.0, 1.421, 3.731), (0.319, 0.061, 0.071), stainless, 0.114)
    thread(
        s,
        [
            (-0.043, 1.371, 3.694),
            (-0.321, 1.223, 3.337),
            (-0.414, 0.993, 3.024),
            (-0.171, 0.953, 2.714),
            (0.113, 0.953, 2.697),
            (0.211, 0.957, 2.916),
            (0.074, 0.974, 3.096),
        ],
        0.024,
        ochre,
    )
    cargo(s, I)
    raft_console(s)
    operator(s)


def hull_face(s, shape):
    """Steel rubbing strakes, fairleads, reels and seaward freeing ports."""
    z, w, _, y1, y2 = shape
    for side in (-1, 1):
        for h, r, hue in ((0.979, 0.054, navy), (0.897, 0.017, grey), (0.361, 0.021, oxide)):
            width = w * mix(0.933, 1.0, sat((h - 0.362) / 0.638))
            edge = np.c_[side * width, mix(y2, y1, h), z]
            s.pipe(edge, r, hue, 9)
        for part in np.linspace(-12.437, 2.01, 12):
            xx = np.interp(part, z, w)
            a = np.interp(part, z, y1)
            b = np.interp(part, z, y2)
            roll = float(np.interp(part, z, np.gradient(w, z)))
            q = T(side * xx * 0.99, a * 0.849 + 0.151 * b, part) @ Y(side * (pi * 0.5 + atan(roll)))
            s.add(cube(0.119), q @ S(0.647, 0.149, 0.063), black)
            s.add(cube(0.093), q @ T(y=0.074) @ S(0.693, 0.023, 0.129), grey)
        k = np.arange(4, len(z), 5)
        bases = series(np.c_[side * w[k], y1[k] + 0.084, z[k]], 1)
        s.add(drum(11, 0.0), bases @ S(0.073, 0.193, 0.073), grey)
        k = k[:-1:2]
        s.link(
            np.c_[side * w[k], y1[k] + 0.631, z[k]],
            np.c_[side * w[k + 1], y1[k + 1] + 0.057, z[k + 1]],
            0.017,
            oxide,
            n=7,
        )
        for x, z1 in ((1.517, 6.331), (1.796, 5.622), (1.61, -9.443), (1.61, -10.217)):
            y = np.interp(z1, z, y1)
            s.cyl((x * side, y + 0.241, z1), 0.124, 0.469, black, n=22)
            s.cyl((x * side, y + 0.466, z1), 0.194, 0.073, stainless, n=22)
            s.cyl((x * side, y + 0.067, z1), 0.216, 0.123, navy, n=25)
        # Hinged mooring bollards and recessed hawsepipe on the flare.
        p = 11.71
        crown = np.interp(p, z, y1)
        bottom = np.interp(p, z, y2)
        x = np.interp(p, z, w) * 0.986
        m = (
            T(x * side, crown * 0.741 + bottom * 0.259, p)
            @ Y(side * (pi / 2.0 - 0.42))
            @ Z(-side * 0.147)
        )
        s.add(drum(39, 0.041), m @ X(pi / 2.0) @ S(0.357, 0.113, 0.193), black)
        s.add(rim(0.113, 39, 9), m @ T(z=0.061) @ X(pi / 2.0) @ S(0.364, 0.287, 0.201), stainless)
        s.add(drum(23, 0.061), m @ X(pi / 2.0) @ S(0.073, 0.216, 0.074), grey)
        # Three fenders hung aft at irregular heights, clear of the windows.
        for j, z1 in enumerate((-5.217, -7.011, -9.231)):
            xx = side * (np.interp(z1, z, w) + 0.011)
            h = np.interp(z1, z, y1)
            q = (
                T(xx, h - 0.444 + 0.141 * cos(j * 1.073), z1)
                @ Z(-0.083 * side)
                @ Y(side * pi / 2.0)
            )
            s.add(rim(0.309, 34, 11), q @ X(pi / 2) @ S(0.347), rubber)
            for k in (-1, 1):
                s.add(rim(0.053, 31, 9), q @ T(z=0.086 * k) @ X(pi / 2.0) @ S(0.331), black)
            thread(
                s,
                [
                    (xx, h - 0.23, z1),
                    (xx + 0.091 * side, h + 0.18, z1 - 0.033),
                    (xx, h + 0.593, z1 - 0.137),
                    (xx - 0.167 * side, h + 0.491, z1 - 0.141),
                ],
                0.027,
                cable,
            )
        # Inflatable liferaft on chocks.
        anchor = T(2.071 * side, 2.679, -8.311)
        s.add(cube(0.071), anchor @ T(y=-0.531) @ S(1.116, 0.281, 1.861), navy)
        shell = lathe(
            [
                (0.0, -0.939),
                (0.281, -0.916),
                (0.436, -0.727),
                (0.449, 0.716),
                (0.307, 0.877),
                (0.0, 0.941),
            ],
            24,
            smoothness=True,
        )
        s.add(shell, anchor @ X(pi / 2.0), satin)
        for z1 in (-0.571, 0.571):
            s.add(rim(0.049, 32, 8), anchor @ T(z=z1) @ X(pi / 2.0) @ S(0.457), navy)
        s.add(cube(0.157), anchor @ T(0.441 * side, 0.0, 0.0) @ S(0.041, 0.276, 0.431), orange)


def rails(s):
    # Aft rail and safety cages. The little details repeated at the foot of
    # every stanchion are essential for the scale of the bridge.
    for sign in (-1, 1):
        pts = v([(sign * 2.813, 6.994, z) for z in np.linspace(-5.677, 2.711, 11)])
        pts[:, 1] += 0.019
        base = series(pts, 1)
        s.add(drum(9, 0.023), base @ S(0.071, 0.061, 0.071), oxide)
        s.link(pts, pts + v([0.0, 0.481, 0.0]), 0.017, stainless, n=8)
        for h in (0.171, 0.467):
            s.pipe(pts + v([0.0, h, 0.0]), 0.017, grey, n=7)
        s.box((sign * 2.811, 6.983, 3.019), (0.348, 0.217, 0.659), navy, 0.093)
        port(s, sign * 2.806, 7.223, 3.036, 0.856, sign < 0)
        # Radome, vent stack, pressure switch and exhaust cap.
        m = T(1.976 * sign, 6.977, -4.417)
        s.add(
            lathe(
                [
                    (0.393, 0.0),
                    (0.393, 0.171),
                    (0.284, 0.243),
                    (0.284, 0.619),
                    (0.397, 0.677),
                    (0.584, 0.767),
                    (0.634, 0.941),
                    (0.627, 1.183),
                    (0.499, 1.347),
                    (0.297, 1.49),
                    (0.0, 1.547),
                ],
                41,
                smoothness=True,
            ),
            m,
            satin,
        )
        for y, r, t in (
            (0.169, 0.397, 0.023),
            (0.59, 0.296, 0.019),
            (0.838, 0.619, 0.017),
            (0.793, 0.609, 0.017),
        ):
            s.add(rim(t / r, 41, 7), m @ T(y=y) @ S(r), navy if y < 0.7 else grey)
        s.cyl((sign * 1.14, 7.877, -2.767), 0.223, 1.779, navy)
        for h in (7.214, 7.388, 8.376, 8.607, 8.891):
            s.cyl((sign * 1.14, h, -2.767), 0.261, 0.059, stainless, n=29)
        for h in np.arange(8) * 0.047 + 8.617:
            s.cyl((sign * 1.14, h, -2.767), 0.294, 0.037, grey, n=27)
        s.cyl((sign * 1.14, 9.047, -2.767), 0.31, 0.067, navy)
        # Actual terminations for the rigging visible beneath the radar.
        for x, z in [(1.338, 2.307), (2.241, -4.477)]:
            s.cyl((x * sign, 7.049, z), 0.083, 0.113, stainless, n=14)
    s.box((0.0, 7.006, 0.867), (1.407, 0.033, 2.997), deck, 0.016)
    for k in (-1, 1):
        thread(
            s,
            [
                (0.347 * k, 7.013, 2.112),
                (0.498 * k, 7.031, 1.812),
                (0.654 * k, 7.026, 1.171),
                (0.847 * k, 7.027, 0.387),
                (0.617 * k, 7.311, -0.017),
            ],
            0.021,
            black,
        )


def ring(s, m):
    s.add(rim(0.214, 54, 10), m @ X(pi / 2) @ S(0.368), orange)
    a = np.linspace(0.0, tau, 71)
    rr = 0.474 - 0.031 * np.cos(4.0 * a)
    line = np.c_[rr * np.sin(a), rr * np.cos(a), 0.017 * np.sin(4.0 * a)]
    s.add(ribbon(line, 0.014, 7), m, paint)
    for j in range(4):
        hinge = m @ Z(j * tau / 4.0)
        s.add(cube(0.151), hinge @ T(y=0.369) @ S(0.138, 0.173, 0.166), paint)
        s.add(cube(0.131), hinge @ T(y=0.296, z=-0.074) @ S(0.073, 0.166, 0.079), grey)


def bridge(s):
    # Slightly battered pilothouse walls, steeply raked glass and physically
    # modelled reveals. The windows are individually caulked and framed.
    s.box((0.0, 3.249, -1.371), (4.916, 2.377, 10.211), paint, 0.071)
    s.box((0.0, 4.466, -1.163), (5.017, 0.693, 9.644), satin, 0.113)
    s.box((0.0, 4.828, -1.221), (5.211, 0.219, 9.537), navy, 0.084)
    s.box((0.0, 4.991, -0.971), (5.394, 0.114, 8.731), oxide, 0.079)
    s.box((0.0, 5.734, -0.971), (4.769, 1.403, 7.946), black, 0.131)
    s.box((0.0, 6.559, -1.077), (5.611, 0.279, 9.514), navy, 0.146)
    s.box((0.0, 6.781, -1.09), (5.879, 0.306, 9.67), paint, 0.147)
    s.box((0.0, 6.931, -1.21), (5.947, 0.147, 9.974), oxide, 0.043)
    # Pitched forward glazing and twin-arm windscreen wipers.
    for j in range(7):
        x = (j - 3) * 0.719
        m = T(x, 5.713, 3.377) @ X(0.266)
        s.add(cube(0.036), m @ S(0.723, 1.55, 0.181), grey)
        s.add(cube(0.067), m @ T(z=0.04) @ S(0.681, 1.477, 0.173), black)
        s.add(cube(0.044), m @ T(z=0.081) @ S(0.623, 1.416, 0.139), glass, extra=(j, 1.0, 0.0, 0.0))
        s.add(cube(0.149), m @ T(y=0.713, z=0.154) @ S(0.424, 0.067, 0.067), oxide)
        s.add(cube(0.163), m @ T(y=0.657, z=0.193) @ S(0.121, 0.093, 0.069), black)
        if j in (1, 3, 5):
            arm = m @ T(y=0.613, z=0.163) @ Z(-0.233)
            for a in (-0.031, 0.031):
                s.add(cube(0.116), arm @ T(x=a, y=-0.381, z=0.014) @ S(0.017, 0.797, 0.019), navy)
            s.add(
                cube(0.037), arm @ T(y=-0.823, z=0.013) @ Z(0.263) @ S(0.029, 0.851, 0.037), black
            )
    for sign in (-1.0, 1.0):
        # Bad-weather shutters, eyebrow lights, a watertight side door.
        for j in range(8):
            zz = 2.893 - 1.024 * j
            m = T(sign * 2.509, 5.731, zz) @ Z(-0.137 * sign) @ Y(sign * pi / 2.0)
            s.add(cube(0.053), m @ S(1.033, 1.565, 0.131), satin)
            s.add(cube(0.079), m @ T(z=0.051) @ S(0.967, 1.427, 0.111), black)
            s.add(
                cube(0.064),
                m @ T(z=0.087) @ S(0.909, 1.363, 0.084),
                glass,
                extra=(j, sign, 0.0, 0.0),
            )
            s.add(cube(0.013), m @ T(y=0.668, z=0.131) @ S(0.946, 0.051, 0.157), oxide)
        s.box((sign * 2.394, 5.699, 3.226), (0.287, 1.601, 0.561), navy, 0.117, Z(-0.141 * sign))
        s.box((sign * 2.413, 6.627, 3.487), (0.619, 0.113, 0.53), stainless, 0.114)
        for z1 in (-5.691, 2.911):
            ring(s, T(sign * 2.593, 4.137, z1) @ Y(sign * pi * 0.5) @ S(0.827))
        for z1 in (-5.627, -4.616, -3.609, -1.013, 0.111, 1.211, 2.361):
            m = T(sign * 2.433, 3.136, z1) @ Y(sign * pi * 0.5)
            s.add(cube(0.093), m @ S(0.817, 0.701, 0.171), grey)
            s.add(cube(0.141), m @ T(z=0.083) @ S(0.767, 0.617, 0.131), black)
            s.add(
                cube(0.121),
                m @ T(z=0.131) @ S(0.661, 0.523, 0.081),
                glass,
                extra=(z1 * 2.0, 0.0, 0.0, 0.0),
            )
            s.add(cube(0.071), m @ T(y=0.411, z=0.131) @ S(0.883, 0.053, 0.231), satin)
        incise(
            s,
            "COAST GUARD",
            (2.529 * sign, 4.117, -1.321),
            4.821,
            0.067,
            navy,
            0.029,
            780,
            Y(pi / 2.0 * sign),
            "BarlowCondensed-ExtraBold",
        )
        door = T(sign * 2.464, 3.11, -2.483) @ Y(sign * pi * 0.5)
        s.add(cube(0.064), door @ S(0.987, 1.801, 0.123), navy)
        s.add(cube(0.079), door @ T(z=0.091) @ S(0.904, 1.736, 0.113), satin)
        s.add(cube(0.121), door @ T(y=0.387, z=0.141) @ S(0.597, 0.483, 0.097), black)
        s.add(cube(0.119), door @ T(y=0.387, z=0.181) @ S(0.511, 0.411, 0.077), glass)
        for y in (-0.621, 0.0, 0.621):
            s.add(cube(0.134), door @ T(0.394, y, 0.183) @ S(0.087, 0.113, 0.094), grey)
            s.add(
                drum(17, 0.121),
                door @ T(-0.389, y, 0.179) @ X(pi / 2.0) @ S(0.059, 0.131, 0.059),
                black,
            )
            s.add(cube(0.091), door @ T(-0.293, y, 0.237) @ S(0.241, 0.037, 0.036), oxide)
        # Recessed front panels, no free-floating name plate in front of the bridge.
        m = T(1.481 * sign, 3.41, 3.731)
        s.add(cube(0.071), m @ S(0.827, 1.261, 0.076), grey)
        s.add(cube(0.027), m @ T(z=0.047) @ S(0.743, 1.163, 0.041), black)
        for y in np.arange(13) * 0.083 - 0.503:
            s.add(cube(0.061), m @ T(y=y, z=0.093) @ X(0.49) @ S(0.747, 0.037, 0.136), satin)
        for y in (3.861, 4.347):
            s.add(cube(0.171), T(1.979 * sign, y, 3.723) @ S(0.211, 0.163, 0.147), grey)
        s.add(
            cube(0.174),
            T(2.044 * sign, 4.617, 3.573) @ S(0.381, 0.091, 0.131),
            mat("ffd8a4", 0.061, 0.234, 1.857),
        )
    s.box((0.0, 3.493, 3.737), (1.49, 1.377, 0.146), satin, 0.117)
    ring(s, T(0.0, 3.661, 3.916) @ S(1.137))
    rails(s)
    mast(s)


def winch(s):
    # Windlass down the centreline. Paired chain gypsies on either side.
    s.cyl((0.0, 2.617, 7.733), 0.613, 0.337, navy)
    s.cyl((0.0, 2.828, 7.733), 0.537, 0.231, satin)
    s.box((0.0, 3.063, 7.733), (1.013, 0.646, 0.607), oxide, 0.173)
    for sign in (-1.0, 1.0):
        m = T(sign * 0.633, 3.217, 7.733) @ Z(pi / 2)
        s.add(drum(41, 0.041), m @ S(0.324, 0.743, 0.324), black)
        for x in (-0.271, 0.061, 0.251):
            s.add(drum(43, 0.023), m @ T(y=x) @ S(0.429, 0.091, 0.429), grey)
        s.add(drum(27, 0.061), m @ T(y=-0.367 * sign) @ S(0.211, 0.057, 0.211), navy)
        thread(
            s,
            [
                (0.741 * sign, 3.471, 7.733),
                (0.779 * sign, 3.331, 8.317),
                (0.841 * sign, 2.988, 9.311),
                (0.774 * sign, 3.019, 10.912),
                (0.618 * sign, 3.211, 11.619),
            ],
            0.047,
            black,
        )
