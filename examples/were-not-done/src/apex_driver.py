"""Single-seater cockpit and full-face helmet with a freeform optical shield."""

from apex_shop import *
from apex_drive import GO, telemetry


def neck(c, team):
    data = telemetry(c, team)
    lateral = data[3] * data[4]
    inhale = 0.00068 * sin(5.41 * c.t + 0.43 * team)
    tyre = 0.0007 * min(1.0, data[3] / 31.0) * sin(96.317 * c.t + team)
    glance = 0.081 + 0.014 * sin(4.31 * c.t) if c.t < GO else 0.061 + 0.0024 * lateral
    launch = smooth(GO + 0.097, GO + 0.179, c.t) * (1.0 - smooth(GO + 0.201, GO + 0.414, c.t))
    return (
        T(-0.00027 * lateral, 0.812 + inhale + tyre, -0.143 - 0.019 * launch)
        @ Y(glance)
        @ Z(0.00142 * lateral)
        @ X(-0.013 - 0.038 * launch + 0.0034 * sin(c.t * 32.1))
    )


@lru_cache(None)
def formers():
    profile = v(
        [
            [-0.166, 0.101, 0.122, 0.057],
            [-0.153, 0.131, 0.163, 0.034],
            [-0.128, 0.144, 0.186, 0.018],
            [-0.084, 0.15, 0.191, 0.009],
            [-0.049, 0.153, 0.184, 0.0],
            [0.012, 0.154, 0.181, -0.006],
            [0.067, 0.146, 0.164, -0.009],
            [0.097, 0.131, 0.146, -0.015],
            [0.127, 0.106, 0.113, -0.018],
            [0.152, 0.071, 0.074, -0.021],
            [0.166, 0.031, 0.034, -0.023],
            [0.169, 0.001, 0.001, -0.024],
        ]
    )
    return PchipInterpolator(profile[:, 0], profile[:, 1:], axis=0)


def helmet_point(phi, y):
    # Both intake ramps and the shell use the same monotone former.
    phi, y = np.broadcast_arrays(phi, y)
    xw, zw, d = np.moveaxis(formers()(y), -1, 0)
    x = xw * spow(np.sin(phi), 0.969)
    z = d + zw * spow(np.cos(phi), 0.929)
    corner = np.clip((0.09 - y) / 0.231, 0.0, 1.0) * np.clip(np.cos(phi), 0.0, 1.0) ** 4.0
    return np.stack((x, y, z + 0.012 * corner), axis=-1)


def skin(phi, y, rise=0.0):
    a = helmet_point(phi + 0.00017, y) - helmet_point(phi - 0.00017, y)
    b = helmet_point(phi, y + 0.000071) - helmet_point(phi, y - 0.000071)
    return helmet_point(phi, y) + unit(np.cross(a, b)) * np.asarray(rise)[..., None]


def vent(s, a, h, xr, yr, width, depth, tilt, body, vanes=0):
    # A smoothly raised pressure duct with a recessed black intake, attached
    # to the doubly curved shell at its entire outer gasket.
    phi = tau * np.arange(61) / 61.0
    u = spow(np.cos(phi), 0.536)
    v0 = spow(np.sin(phi), 0.634)

    def contour(scale, rise):
        y = h + yr * scale * v0
        angle = a + xr * scale * u + (y - h) * tilt
        return skin(angle, y, rise + 0.163 * rise * v0)

    def rim(points):
        return surface(
            *np.moveaxis(np.asarray([contour(x, r) for x, r in points]), -1, 0), closed=True
        )

    s.add(rim([(1.031, -0.0006), (1.014, 0.00039), (0.984, 0.00074)]), I, rubber)
    s.add(
        rim(
            [
                (0.99, 0.0006),
                (0.946, depth * 0.781),
                (0.911, depth),
                (width + 0.037, depth * 1.04),
                (width, depth * 0.967),
            ]
        ),
        I,
        body,
    )
    s.add(
        rim(
            [
                (width + 0.016, depth * 0.967),
                (width - 0.031, depth * 0.691),
                (width - 0.057, 0.000617),
                (0.31, 0.000611),
                (0.0, 0.000611),
            ]
        ),
        I,
        inlet,
    )
    if vanes:
        for dy in np.linspace(-yr * 0.47, yr * 0.47, vanes):
            angle = np.linspace(-0.937, 0.937, 39) * xr * width + a + dy * tilt
            s.pipe(skin(angle, h + dy, depth * 0.617), 0.00087, darkmetal, n=7)


@lru_cache(None)
def shell():
    y = np.linspace(-0.166, 0.169, 81)[:, None]
    phi = tau * np.arange(136) / 136
    return surface(*np.moveaxis(helmet_point(phi, y), -1, 0), closed=True)


def shield_point(angle, t):
    # The y section is more strongly bowed than the horizontal radius.
    # A continuous normal lets the starting LEDs move over the shield.
    y = -0.058 + 0.118 * t + 0.014 * (np.sin(angle) ** 2)
    x = (0.164 - 0.76 * (y + 0.017) ** 2) * np.sin(angle)
    z = 0.011 + (0.193 - 3.19 * (y + 0.012) ** 2) * np.cos(angle)
    return np.stack(np.broadcast_arrays(x, y, z), axis=-1)


@lru_cache(None)
def shield_mesh():
    a = np.linspace(-1.371, 1.371, 153)[None, :]
    b = np.linspace(0.0, 1.0, 57)[:, None]
    p = shield_point(a, b)
    return surface(*np.moveaxis(p, -1, 0), uv=np.stack(np.broadcast_arrays(a, b), axis=-1))


@lru_cache(None)
def brow():
    a = np.linspace(-1.343, 1.343, 139)[None, :]
    b = np.linspace(0.906, 1.071, 5)[:, None]
    p = shield_point(a, b)
    return surface(*np.moveaxis(p * v([1.003, 1.0, 1.005]), -1, 0))


def helmet(s, team):
    arm = s.parent
    s.under(s.group(lambda c: neck(c, team)))
    detail = team < 2
    if detail:
        s.add(shell(), I, mat("eeeae2", 0.216, 0.223, 0.0, 0.029, 195, team))
        s.add(shield_mesh(), I, mat("462618", 0.411, 0.118, 0.0, 0.0, 194, team))
        s.add(brow(), I, night if not team else enamel(team))
        for t, thick, color in [
            (0.0, 0.0057, rubber),
            (0.902, 0.0013, accent(team)),
            (1.07, 0.0045, rubber),
        ]:
            s.pipe(shield_point(np.linspace(-1.353, 1.353, 117), t), thick, color, 10)
        # Clear tear-off ripples, tapped fasteners and the vented chin bar.
        for sign in (-1.0, 1.0):
            p = shield_point(sign * 1.325, 0.537)
            s.cyl(p, 0.028, 0.012, darkmetal, Z(pi / 2), n=39)
            s.cyl(p + v([0.0061 * sign, 0.0, 0.0]), 0.023, 0.008, carbon, Z(pi / 2), n=38)
            s.cyl(p + v([0.0097 * sign, 0.0, 0.0]), 0.014, 0.006, chrome, Z(pi / 2), n=38)
            s.cyl(p + v([0.0137 * sign, 0.0, 0.0]), 0.0077, 0.0023, inlet, Z(pi / 2), n=6)
            trace(
                s,
                [p, shield_point(1.229 * sign, 0.83), shield_point(0.96 * sign, 0.941)],
                0.0031,
                chrome,
                14,
                7,
            )
            for a, t in ((0.847, 0.336), (0.626, 0.753)):
                q = shield_point(sign * a, t)
                m = T(q) @ Y(a * sign) @ X(-0.097)
                s.add(drum(21, 0.03), m @ X(pi / 2) @ S(0.0051, 0.0046, 0.0051), gun)
                s.add(
                    drum(18, 0.023), m @ T(z=0.0024) @ X(pi / 2) @ S(0.0026, 0.0019, 0.0026), metal
                )
            for j in range(3):
                vent(
                    s,
                    sign * (0.616 + 0.079 * j),
                    -0.095 + 0.003 * j,
                    0.026,
                    0.023 - 0.0021 * j,
                    0.721,
                    0.00261,
                    sign * 1.713,
                    carbon,
                )
            vent(
                s,
                sign * 0.564,
                0.097,
                0.113,
                0.0097,
                0.734,
                0.00391,
                sign * 3.13,
                night if not team else enamel(team),
                2,
            )
        vent(s, 0.0, -0.116, 0.361, 0.0241, 0.811, 0.00641, 0.0, carbon, 5)
        vent(s, 0.0, 0.114, 0.253, 0.0091, 0.739, 0.00471, 0.0, night, 2)
        # Rim on the lower seal remains clear of the head restraint.
        s.add(
            lathe([(0.119, -0.164), (0.132, -0.154), (0.136, -0.15)], 55),
            T(z=0.043) @ S(1.0, 1.0, 1.301),
            carbon,
        )
    else:
        s.add(ball(22, 12), S(0.158, 0.162, 0.196), accent(team))
        s.add(ball(24, 9), T(z=0.027) @ S(0.163, 0.088, 0.181), dielectric)
    s.under(arm)


@lru_cache(None)
def halo_profile():
    # A forged hoop fades into two low rear mounts and a central titanium rib.
    a = np.linspace(-2.01, 2.01, 109)
    return np.c_[0.303 * np.sin(a), 0.751 + 0.114 * np.cos(a), -0.143 + 0.559 * np.cos(a)]


def controls(s, team):
    # Short butterfly wheel, rotary switches, shift LEDs and thumb rests.
    s.box((0.0, 0.681, 0.224), (0.291, 0.119, 0.021), carbon, 0.141, X(-0.17))
    panel = T(0.0, 0.691, 0.195) @ X(-0.17)
    s.add(cube(0.089, 3), panel @ S(0.137, 0.079, 0.011), carbon)
    s.add(cube(0.07, 2), panel @ T(z=-0.006) @ S(0.119, 0.067, 0.004), dielectric)
    for i in range(-7, 8):
        colour = lit("4fffb6", 2.4) if abs(i) > 4 else lit("ffa53a", 2.1) if abs(i) > 2 else inlet
        s.add(ball(11, 7), panel @ T(i * 0.0091, 0.046, -0.009) @ S(0.0034, 0.0027, 0.0021), colour)
    # A segmented zero on the stationary driver's display.
    for y in (-0.017, 0.017):
        s.add(cube(0), panel @ T(y=y, z=-0.0087) @ S(0.019, 0.0031, 0.0011), lit("d2eeff", 2.1))
    for sign in (-1.0, 1.0):
        s.add(
            cube(0),
            panel @ T(x=sign * 0.009, z=-0.0087) @ S(0.0031, 0.031, 0.0011),
            lit("d2eeff", 2.1),
        )
        for j in range(5):
            s.add(
                cube(0),
                panel @ T(sign * 0.037, -0.015 + 0.009 * j, -0.0087) @ S(0.021, 0.0021, 0.0013),
                lit("65cdff", 1.31),
            )
        for j in range(3):
            s.add(
                drum(14, 0.039),
                panel @ T(0.086 * sign, 0.031 - 0.029 * j, -0.003) @ X(pi / 2) @ S(0.011),
                accent(team) if j == 1 else metal,
            )
        trace(
            s,
            [
                (sign * 0.136, 0.739, 0.224),
                (sign * 0.151, 0.698, 0.223),
                (sign * 0.147, 0.661, 0.231),
                (sign * 0.123, 0.637, 0.227),
            ],
            0.018,
            leather,
            19,
            10,
        )


def gloves(s, team):
    suit = mat(TEAMS[team][0], 0.064, 0.573, 0.0, 0.216)
    palm = mat("0d1528", 0.016, 0.674, 0.0, 0.144)
    thread = mat(TEAMS[team][1], 0.031, 0.621, 0.0, 0.061)
    for sign in (-1.0, 1.0):
        trace(
            s,
            [
                (sign * 0.192, 0.581, -0.043),
                (sign * 0.177, 0.641, 0.096),
                (sign * 0.159, 0.677, 0.183),
            ],
            0.0411,
            suit,
            17,
            14,
        )
        s.add(ball(29, 13), T(sign * 0.158, 0.687, 0.198) @ X(0.261) @ S(0.044, 0.053, 0.041), palm)
        s.add(ball(27, 11), T(sign * 0.178, 0.688, 0.187) @ X(0.26) @ S(0.027, 0.051, 0.041), suit)
        # Wrist cuff and the pull tab face the driver.
        s.add(
            drum(31, 0.043), T(sign * 0.164, 0.659, 0.139) @ X(1.261) @ S(0.045, 0.037, 0.046), palm
        )
        for z, y in ((0.131, 0.656), (0.151, 0.663)):
            s.hoop((sign * 0.164, y, z), 0.045, 0.0011, thread, X(1.261), n=21)
        for j in range(4):
            y = 0.714 - 0.018 * j
            length = 1.0 - 0.171 * max(0.0, j - 2.0)
            x0 = sign * (0.181 - 0.004 * j)
            trace(
                s,
                [
                    (x0, y, 0.192),
                    (x0 + 0.003 * sign, y + 0.0007, 0.219),
                    (sign * 0.164, y, 0.244),
                    (sign * 0.141, y, 0.251 * length + 0.04 * (1.0 - length)),
                    (sign * 0.126, y, 0.229),
                ],
                0.0111,
                palm,
                13,
                9,
            )
            trace(
                s,
                [
                    (x0 + 0.007 * sign, y, 0.193),
                    (x0 + 0.007 * sign, y, 0.211),
                    (sign * 0.171, y, 0.241),
                ],
                0.0087,
                suit,
                11,
                7,
            )
            if j < 2:
                trace(
                    s,
                    [
                        (x0 + 0.013 * sign, y, 0.187),
                        (x0 + 0.014 * sign, y, 0.207),
                        (x0 + 0.007 * sign, y, 0.231),
                    ],
                    0.00161,
                    thread,
                    9,
                    6,
                )
        trace(
            s,
            [
                (sign * 0.152, 0.696, 0.169),
                (sign * 0.131, 0.712, 0.183),
                (sign * 0.121, 0.726, 0.207),
                (sign * 0.111, 0.731, 0.222),
            ],
            0.0151,
            palm,
            17,
            11,
        )
        trace(
            s,
            [
                (sign * 0.153, 0.71, 0.167),
                (sign * 0.134, 0.723, 0.184),
                (sign * 0.122, 0.736, 0.201),
            ],
            0.0097,
            suit,
            13,
            7,
        )
        trace(
            s,
            [
                (sign * 0.153, 0.718, 0.164),
                (sign * 0.135, 0.729, 0.177),
                (sign * 0.121, 0.741, 0.194),
            ],
            0.0014,
            thread,
            11,
            7,
        )


def cockpit(s, team, probe=False):
    # Padded neck guard, headrest, visor, folded hands and a small paddle wheel.
    s.add(ball(46, 17), T(0.0, 0.592, -0.047) @ S(0.336, 0.087, 0.443), leather)
    s.add(ball(31, 13), T(0.0, 0.711, -0.329) @ S(0.266, 0.149, 0.124), leather)
    for sign in (-1.0, 1.0):
        s.add(
            cube(0.172, 3),
            T(sign * 0.246, 0.672, -0.177) @ X(0.112) @ S(0.11, 0.161, 0.371),
            leather,
        )
        s.add(
            cube(0.186, 3),
            T(sign * 0.276, 0.626, 0.093) @ Y(-0.151 * sign) @ S(0.09, 0.076, 0.336),
            carbon,
        )
    if not team:
        controls(s, team)
        gloves(s, team)
    else:
        s.box((0.0, 0.681, 0.224), (0.291, 0.119, 0.021), carbon, 0.141, X(-0.17))
        for sign in (-1.0, 1.0):
            s.add(ball(16, 8), T(sign * 0.143, 0.687, 0.196) @ S(0.049, 0.053, 0.044), enamel(team))
            trace(
                s,
                [
                    (sign * 0.164, 0.632, -0.017),
                    (sign * 0.171, 0.666, 0.061),
                    (sign * 0.141, 0.685, 0.193),
                ],
                0.042,
                enamel(team),
                13,
                10,
            )
    if team or not probe:
        helmet(s, team)
    xyz = halo_profile()
    s.pipe(xyz, 0.0311, carbon, n=18)
    s.pipe(xyz + v([0.0, 0.030, 0.0]), 0.0057, accent(team), n=9)
    s.pipe(
        [(0.0, 0.613, 0.551), (0.0, 0.693, 0.521), (0.0, 0.791, 0.462), (0.0, 0.862, 0.418)],
        [0.022, 0.017, 0.013, 0.024],
        satin,
        17,
    )
    for sign in (-1.0, 1.0):
        p = xyz[0 if sign < 0 else -1]
        s.link(p, (0.261 * sign, 0.591, -0.454), 0.041, carbon, n=17)
        if team >= 2:
            continue
        for j in range(4):
            q = xyz[7 + j * 3] if sign < 0 else xyz[-8 - j * 3]
            s.cyl(q + v([0.031 * sign, 0.0, 0.0]), 0.0061, 0.005, metal, Z(pi / 2), n=9)
    a = np.linspace(0, tau, 71)
    s.pipe(
        np.c_[0.331 * np.sin(a), 0.629 + 0.021 * np.sin(2 * a + 0.41), -0.043 + 0.489 * np.cos(a)],
        0.023,
        carbon,
        12,
    )
