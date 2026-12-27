"""Incoming assemblies. The serial number repeats the tempo of the recording.
Use a line fixture instead of legs, partly assembled shoulders and articulated optical sensors.
Local zero is the centre of the optical head.
"""

from robothead import *
from seal import star

body = profile(
    [
        (-5.884, 0.71, 0.649, -0.19, 2.411),
        (-5.31, 0.94, 0.691, -0.21, 2.72),
        (-4.58, 1.083, 0.752, -0.211, 3.54),
        (-4.115, 1.228, 0.781, -0.247, 3.24),
        (-3.65, 1.392, 0.871, -0.207, 3.14),
        (-3.22, 1.472, 0.979, -0.197, 3.08),
        (-2.87, 1.477, 0.993, -0.203, 2.816),
        (-2.59, 1.411, 0.867, -0.254, 2.54),
        (-2.321, 1.307, 0.782, -0.233, 2.317),
        (-2.147, 1.071, 0.713, -0.199, 2.345),
        (-2.019, 0.823, 0.63, -0.208, 2.14),
        (-1.961, 0.592, 0.582, -0.21, 2.0),
    ]
)
elbow = profile(
    [
        (-4.28, 0.308, 0.389, -0.096, 2.351),
        (-3.91, 0.384, 0.531, -0.104, 2.823),
        (-3.34, 0.455, 0.655, -0.163, 2.831),
        (-2.89, 0.569, 0.781, -0.192, 2.731),
        (-2.693, 0.595, 0.736, -0.211, 2.574),
        (-2.43, 0.563, 0.589, -0.219, 2.332),
        (-2.238, 0.44, 0.536, -0.247, 2.36),
        (-2.109, 0.184, 0.284, -0.263, 2.0),
        (-2.061, 0.026, 0.067, -0.261, 2.0),
    ]
)
cowl = profile(
    [
        (-2.046, 0.532, 0.542, -0.223, 2.0),
        (-1.914, 0.567, 0.551, -0.228, 2.19),
        (-1.814, 0.531, 0.529, -0.213, 2.1),
        (-1.785, 0.51, 0.51, -0.207, 2.0),
    ]
)


def eyeangles(t, lag=0.0):
    """Accelerate smoothly to the witness mark. A brief tracking move, then return to park."""
    t -= lag
    if t < 125.0:
        high = smooth(112.287, 112.967, t)
        align = smooth(112.616, 113.285, t)
        # A controlled, powered return to neutral, followed by a gravity settle.
        rest = smooth(115.363, 116.045, t)
        yaw = -0.51 + 0.531 * align + 0.042 * smooth(113.446, 114.193, t) - 0.063 * rest
        pitch = 0.37 - 0.408 * high + 0.078 * smooth(113.542, 114.791, t) + 0.35 * rest
        return yaw, pitch
    # In the reprise the same subject completes its inspection, then looks up.
    q = smooth(137.121, 137.934, t)
    return -0.199 + 0.538 * smooth(137.007, 138.606, t), 0.391 - 0.519 * q


def motion(t, lag=0.0):
    a, b = eyeangles(t, lag)
    return T(0, -1.053, -0.208) @ Y(a) @ X(b) @ T(0, 0.839, 0.208)


@lru_cache(None)
def breast(level=0):
    s = Scene()
    lo = level > 0
    near = level == 0
    n, h = (38, 16) if lo else (96, 43)
    s.add(skin(body, (-pi, pi), (-5.854, -1.961), -0.053, n, h, 0), I, carbon)
    s.add(
        skin(
            body,
            (-1.7, 1.7),
            (-5.616, lambda a: -4.511 - 0.219 * cos(0.1) - 0.243 * np.cos(1.34 * a)),
            0.0,
            n,
            h // 2,
            0.013,
        ),
        I,
        navy,
    )
    s.add(
        skin(
            body,
            (-0.511, 0.511),
            (-3.765, lambda a: -2.42 + 0.211 * np.abs(a) / 0.5),
            -0.014,
            n,
            h // 2,
            0.023,
        ),
        I,
        titanium,
    )
    s.add(skin(body, (-0.212, 0.212), (-3.618, -2.523), 0.013, n // 2, h // 2, 0.023), I, porcelain)
    for side in (-1, 1):
        m = S(side, 1, 1)
        s.add(
            skin(
                body,
                (lambda t: 0.239 + 0.196 * (1 - t), 1.713),
                (lambda a: -3.552 + 0.119 * np.cos(3.43 * a), lambda a: -2.337 + 0.163 * np.sin(a)),
                0.044,
                n,
                h,
                0.041,
                1.44,
            ),
            m,
            ceramic,
        )
        s.add(
            skin(
                body,
                (lambda t: 0.236 + 0.195 * (1 - t), 1.723),
                (
                    lambda a: -3.631 + 0.119 * np.cos(3.43 * a),
                    lambda a: -3.493 + 0.114 * np.cos(3.421 * a),
                ),
                0.034,
                n // 2,
                8,
                0.014,
            ),
            m,
            navy,
        )
        s.add(
            skin(
                body,
                (1.721, 3.14),
                (-4.876, lambda a: -2.426 - 0.124 * np.cos(a)),
                0.024,
                n,
                h,
                0.031,
            ),
            m,
            rail,
        )
        for k in range(3):
            s.add(
                skin(
                    body,
                    (lambda t: 0.522 + 0.116 * (1 - t), 1.868),
                    (
                        lambda a: -4.463 + 0.08 * np.cos(a) + 0.246 * k,
                        lambda a: -4.261 + 0.08 * np.cos(a) + 0.246 * k,
                    ),
                    0.023,
                    n // 2,
                    6,
                    0.034,
                ),
                m,
                ceramic if k < 2 else rail,
            )
        s.add(
            skin(
                body,
                (0.352, 1.767),
                (lambda a: -2.304 + 0.14 * np.sin(a), lambda a: -2.112 + 0.031 * np.sin(1.11 * a)),
                0.047,
                n // 2,
                8,
                0.021,
            ),
            m,
            navy,
        )
        # Recessed overlapping collar supports at the clavicle.
        y0 = T(0.871, -2.131, -0.267) @ Z(-0.196)
        s.add(cube(0.178), m @ y0 @ S(1.713, 0.321, 1.017), basalt)
        s.add(cube(0.124), m @ y0 @ T(y=0.117) @ S(1.368, 0.176, 0.981), aluminium)
        s.add(cube(0.081), m @ y0 @ T(y=0.201) @ S(0.981, 0.059, 0.84), ceramic)
        # Shoulder clevis. The upper arms are fitted in the next production cell.
        axis = m @ T(1.993, -2.792, -0.214) @ Y(pi / 2)
        s.add(drum(n), axis @ T(z=-0.11) @ X(pi / 2) @ S(0.493, 1.154, 0.493), rubber)
        s.add(
            ball(32 if not lo else 12, 20 if not lo else 8),
            m @ T(2.016, -2.811, -0.222) @ S(0.531, 0.642, 0.628),
            basalt,
        )
        s.add(
            skin(elbow, (-1.886, 2.481), (-3.171, -2.067), 0.0, n, h, 0.041),
            m @ T(x=2.011),
            porcelain,
        )
        s.add(
            skin(elbow, (-1.886, 2.481), (-3.331, -3.201), 0.0, n // 2, 7, 0.011),
            m @ T(x=2.011),
            navy,
        )
        service(s, axis @ T(z=0.585), 0.527, int(lo), basalt, prism)
        s.add(drum(24), m @ T(2.015, -3.641, -0.159) @ S(0.318, 0.891, 0.318), iridium)
        s.add(wheel(0.722, 24), m @ T(2.015, -4.034, -0.159) @ S(0.4, 0.267, 0.4), carbon)
        s.add(
            skin(elbow, (-1.0, 1.5), (-4.168, -3.392), 0.0, n // 2, h // 2, 0.023),
            m @ T(x=2.011),
            ceramic,
        )
        s.add(drum(n), m @ T(1.992, -4.855, -0.216) @ S(0.273, 1.713, 0.273), rubber)
        s.add(drum(n), m @ T(1.99, -5.343, -0.215) @ S(0.346, 0.872, 0.346), navy)
        s.add(drum(n), m @ T(1.97, -4.971, -0.207) @ S(0.378, 0.143, 0.378), titanium)
        s.add(drum(n), m @ T(1.971, -5.89, -0.214) @ S(0.226, 0.511, 0.226), chrome)
        for k in [-1, 1]:
            s.add(
                drum(16), m @ T(1.992 + k * 0.27, -4.37, 0.056) @ S(0.066, 1.106, 0.066), titanium
            )
            s.add(drum(16), m @ T(1.992 + k * 0.27, -4.68, 0.056) @ S(0.084, 0.31, 0.084), carbon)
        if level < 2:
            s.add(rim(0.113, 40, 7), m @ T(1.97, -5.711, -0.213) @ S(0.329), chrome)
            screws = orient(
                elbow, [-0.54, 0.48, -0.359, 0.321], [-3.018, -3.018, -2.486, -2.486], 0.007
            )
            screw(s, m @ T(x=2.011) @ screws @ S(0.029), iridium, int(lo))
            s.add(
                skin(elbow, (0.421, 1.949), (-2.569, -2.491), 0.008, 28, 5, 0.004),
                m @ T(x=2.011),
                navy,
            )
            s.add(
                skin(elbow, (-1.17, -0.478), (-2.939, -2.708), 0.007, 21, 5, 0.011),
                m @ T(x=2.011),
                matte,
            )
            if near:
                wires(
                    s,
                    [
                        [1.774 * side, -4.086, -0.266],
                        [1.653 * side, -4.184, -0.237],
                        [1.617 * side, -4.645, -0.081],
                        [1.814 * side, -5.172, -0.136],
                    ],
                    0.05,
                    redlead,
                )
        if level < 2:
            s.add(
                skin(
                    body,
                    (0.531, 1.29),
                    (lambda a: -3.275 + 0.323 * a, lambda a: -3.147 + 0.323 * a),
                    0.053,
                    n // 2,
                    7,
                    0.017,
                ),
                m,
                basalt,
            )
            s.add(
                skin(
                    body,
                    (0.581, 1.184),
                    (lambda a: -3.235 + 0.323 * a, lambda a: -3.212 + 0.323 * a),
                    0.063,
                    n // 2,
                    4,
                    0.008,
                ),
                m,
                prism,
            )
            s.add(
                skin(
                    body,
                    (0.361, 1.061),
                    (lambda a: -2.681 + 0.359 * a, lambda a: -2.542 + 0.359 * a),
                    0.051,
                    n // 2,
                    8,
                    0.016,
                ),
                m,
                matte,
            )
            roof = np.linspace(0.19, 1.553, 21)
            pt = station(body, roof, -2.179 + 0.106 * np.sin(roof), 0.051)
            s.add(ribbon(pt, 0.021, 8), m, rail)
            phase = orient(
                body,
                [0.479, 0.681, 1.0, 1.374, 1.34, 0.597],
                [-2.793, -2.67, -2.446, -2.314, -3.473, -3.49],
                0.059,
            )
            screw(s, m @ phase @ S(0.031), iridium, int(lo))
            s.add(
                skin(elbow, (-0.118, 0.108), (-2.924, -2.571), 0.012, 8, 7, 0.024),
                m @ T(x=2.011),
                rubber,
            )
            s.add(
                skin(elbow, (-0.036, 0.033), (-2.887, -2.609), 0.023, 8, 7, 0.016),
                m @ T(x=2.011),
                helium,
            )
            if near:
                for k, r in enumerate([0.067, 0.057, 0.058]):
                    w = v(
                        [
                            [0.624, -2.881, -0.879],
                            [0.974, -2.461, -0.754],
                            [1.339, -2.236, -0.641],
                            [1.617, -2.426, -0.432],
                            [1.801, -2.911, -0.321],
                        ]
                    )
                    w[:, 2] -= k * 0.133
                    wires(s, w * v([side, 1, 1]), r, [rubber, signal, darkwire][k])
    m = orient(body, 0.0, -2.997, 0.035)
    s.add(drum(n, 0.07), m @ X(pi / 2) @ S(0.203, 0.039, 0.203), navy)
    if level < 2:
        s.add(
            star(),
            v(
                [
                    m
                    @ T(0.138 * cos(k * tau / 12), 0.138 * sin(k * tau / 12), 0.025)
                    @ S(0.026, 0.026, 0.01)
                    for k in range(12)
                ]
            ),
            gold,
        )
        s.add(rim(0.042, n, 6), m @ T(z=0.019) @ X(pi / 2) @ S(0.204), titanium)
        engrave(s, body, 0.724, -3.311, "E   1 0 3", 0.287, navy, 0.053)
        serial(s, body, -0.706, -3.33, 0.231, 0.05, 87)
    s.add(skin(cowl, (-pi, pi), (-2.044, -1.785), 0.038, n, 12, 0.037), I, porcelain)
    s.cyl((0, -1.797, -0.206), 0.498, 0.159, jet, n=n)
    s.cyl((0, -1.335, -0.206), 0.44, 1.071, section, n=n)
    for y, r, t, material in [
        (-1.792, 0.534, 0.043, iridium),
        (-1.743, 0.532, 0.031, prism),
        (-1.691, 0.478, 0.071, rail),
        (-1.06, 0.448, 0.095, titanium),
    ]:
        s.cyl((0, y, -0.211), r, t, material, n=n)
    if level < 2:
        # Fixed spindle column and a telescoping bellows. Clusters of electrical umbilicals.
        q = np.arange(9) * 0.059 - 1.602
        s.add(rim(0.056, 56 if near else 26, 8), v([T(0, y, -0.207) @ S(0.454) for y in q]), rubber)
        for i in range(-4, 5):
            a = 0.319 * i
            group = s.parent
            s.under(s.group(T(z=-0.207) @ Y(a)))
            s.cyl((0, -1.457, 0.473), 0.045, 0.326, rail, n=16)
            s.cyl((0, -1.257, 0.473), 0.026, 0.336, chrome, n=16)
            s.cyl((0, -1.621, 0.473), 0.057, 0.106, navy if i % 2 else bronzed, n=12)
            if near:
                s.cyl((0, -1.31, 0.473), 0.053, 0.043, titanium, n=16)
                s.cyl((0, -1.287, 0.473), 0.041, 0.014, basalt, n=16)
                s.cyl((0, -1.116, 0.473), 0.045, 0.184, rail, n=16)
            s.under(group)
        for k in [-1, 1]:
            for j in range(4 if near else 2):
                z = -0.317 + j * 0.132
                path = [
                    [0.737 * k, -2.194, z - 0.437],
                    [0.599 * k, -1.758, z - 0.477],
                    [0.544 * k, -1.423, z - 0.282],
                    [0.512 * k, -1.298, z - 0.117],
                    [0.486 * k, -0.887, z],
                ]
                wires(s, path, 0.044, [darkwire, twill, navy, redlead][j], n=39, sides=12)
                if near:
                    base = v(path[-2])
                    tan = unit(v(path[-1]) - base)
                    for d, l, r, finish in [
                        (-0.013, 0.064, 0.057, rubber),
                        (0.027, 0.043, 0.059, rail),
                        (0.062, 0.027, 0.059, chrome),
                        (0.092, 0.034, 0.065, basalt),
                        (0.141, 0.081, 0.069, titanium),
                        (0.21, 0.084, 0.071, rubber),
                    ]:
                        s.add(
                            drum(21, 0.051),
                            bar(base + tan * (d - l * 0.5), base + tan * (d + l * 0.5), r),
                            finish,
                        )
                    for d in (0.173, 0.184, 0.198, 0.21):
                        s.add(
                            drum(21, 0.011),
                            bar(base + tan * (d - 0.002), base + tan * (d + 0.002), 0.074),
                            bronzed,
                        )
                    # Visible ferrules seat in a collar underneath the optical housing.
                    if j == 0:
                        s.add(
                            cube(0.09),
                            T(0.487 * k, -1.041, -0.189) @ S(0.214, 0.163, 0.687),
                            basalt,
                        )
                        s.add(
                            cube(0.091),
                            T(0.613 * k, -1.114, -0.208) @ S(0.063, 0.087, 0.711),
                            titanium,
                        )
                        screw(
                            s,
                            v(
                                [
                                    T(0.644 * k, -1.124, z) @ Y(k * pi / 2) @ S(0.03)
                                    for z in (-0.523, 0.094)
                                ]
                            ),
                            iridium,
                        )
    # Concealed wrist gimbal allowing the optical head to move relative to the neck.
    s.add(ball(n // 2, h), T(0, -0.933, -0.199) @ S(0.531, 0.449, 0.54), basalt)
    s.cyl((0, -5.527, -0.212), 0.657, 1.64, titanium, n=n)
    s.cyl((0, -6.116, -0.212), 0.741, 0.199, rubber, n=n)
    s.cyl((0, -6.214, -0.212), 0.936, 0.124, navy, n=n)
    s.add(drum(n, 0.048), T(0, -6.362, -0.212) @ S(1.37, 0.251, 1.37), rail)
    return bake(s)


def unit_cell(s, m=I, level=0, lag=0.0):
    last = s.parent
    s.under(s.group(m))
    install(s, breast(level))
    s.under(s.group(lambda c: motion(c.t, lag)))
    install(s, head_cover(level))
    s.under(last)
