"""Thermal helmet, ellipsoidal seal, visor controls and stereo work lights.
All the shell fasteners use the tangent frame of the actual visor seat.
"""

from form import *

SHADE = 0.201  # Visor radius in metres.

# Coated glass, heat-welded Beta cloth, moulded ceramic fabric covers,
# blued metal, rubber, milled metal, amber clips.
MIRROR = mat("071124", 0.961, 0.033, 0.0, 0.0, 480)
CLOTH = mat("e4e6df", 0.087, 0.61, 0.0, 0.0, 481)
MILK = mat("e9e9df", 0.134, 0.344, 0.0, 0.0, 482)
SLATE = mat("182840", 0.46, 0.38, 0.0, 0.0, 482)
BLUE = mat("113276", 0.305, 0.371, 0.0, 0.0, 482)
VITON = mat("14161a", 0.107, 0.546, 0.0, 0.0, 483)
ALLOY = mat("bfc4bf", 0.901, 0.28, 0.0, 0.0, 484)
TITANIUM = mat("51565b", 0.843, 0.381, 0.0, 0.0, 484)
PIN = mat("c19247", 0.933, 0.297, 0.0, 0.0, 484)
SAFFRON = mat("ff9418", 0.381, 0.253, 0.0, 0.0, 482)
DIODE = mat("c3ecff", 0.087, 0.218, 4.27, 0.0)
OPTIC = mat("102841", 0.843, 0.109, 0.149, 0.0)
LENS = mat("081321", 0.927, 0.133, 0.0, 0.0)
NAVY = mat("0d2248", 0.046, 0.728, 0.0, 0.0, 481)


def sphere_grid(a, b, r):
    a, b, r = np.broadcast_arrays(a, b, r)
    q = np.stack((np.sin(a) * np.cos(b), np.sin(b), np.cos(a) * np.cos(b)), axis=-1)
    return r[..., None] * q, q


def rim_point(theta, offset=0.0, r=SHADE, f=1.0):
    # A C2 rounded window, a little wider at the temples than the jaw.
    x = np.cos(theta)
    y = np.sin(theta)
    d = f / (np.abs(x) ** 3.48 + np.abs(y) ** 3.48) ** (1.0 / 3.48)
    b = d * y * (0.508 + offset)
    a = d * x * (0.904 + offset) * (0.984 + 0.123 * b)
    return sphere_grid(a, b + 0.015 - 0.0175 * a * a, r)


def visor(s):
    theta = np.arange(576) * tau / 576.0
    ring = np.linspace(0.00001, 1.0, 103)[:, None]
    p, n = rim_point(theta, f=ring)
    uv = np.stack(
        (np.broadcast_to(theta / tau, p.shape[:-1]), np.broadcast_to(ring, p.shape[:-1])), axis=-1
    )
    s.add(surface(*np.moveaxis(p, -1, 0), nn=n, uv=uv, closed=True, flip=True), I, MIRROR)

    def profile(points, coat):
        out, r = np.asarray(points).T
        p, n = rim_point(theta, out[:, None], r[:, None])
        s.add(surface(*np.moveaxis(p, -1, 0), closed=True, flip=True), I, coat)

    profile(
        [
            (-0.027, 0.192),
            (-0.012, 0.202),
            (-0.009, 0.2027),
            (0.014, 0.2027),
            (0.024, 0.199),
            (0.034, 0.191),
        ],
        VITON,
    )
    profile(
        [
            (0.007, 0.199),
            (0.011, 0.204),
            (0.013, 0.205),
            (0.021, 0.205),
            (0.023, 0.203),
            (0.024, 0.2),
        ],
        PIN,
    )
    profile(
        [
            (0.023, 0.201),
            (0.026, 0.2051),
            (0.029, 0.2059),
            (0.061, 0.2059),
            (0.071, 0.2051),
            (0.084, 0.202),
            (0.096, 0.19),
        ],
        SLATE,
    )
    profile(
        [(0.062, 0.204), (0.066, 0.2059), (0.069, 0.206), (0.071, 0.2058), (0.076, 0.203)], ALLOY
    )
    profile(
        [
            (0.073, 0.201),
            (0.076, 0.2047),
            (0.079, 0.2054),
            (0.106, 0.2071),
            (0.115, 0.207),
            (0.128, 0.206),
            (0.132, 0.2041),
            (0.14, 0.201),
            (0.145, 0.195),
            (0.16, 0.19),
        ],
        TITANIUM,
    )
    profile(
        [(0.134, 0.202), (0.141, 0.203), (0.146, 0.201), (0.154, 0.197), (0.168, 0.19)], TITANIUM
    )
    pads = []
    for j in range(44):
        a = (j + 0.5) * tau / 44
        p, n = rim_point(a, 0.0453, 0.20586)
        pads.append(normal_mount(p, n))
    fasten(s, v(pads), 0.00211)
    # The outer seal moulded over the pressure glass. Traces follow the pane,
    # including the different temple/jaw radii and the curvature of the brow.
    for f, w, surf in [
        (0.922, 0.000147, bronze),
        (0.928, 0.000091, bronze),
        (0.979, 0.0007, VITON),
    ]:
        track, _ = rim_point(np.linspace(0, tau, 720), r=SHADE + 0.00007, f=f)
        s.pipe(track, w, surf, 6)


def normal_mount(p, n):
    m = I.copy()
    m[:3, 3] = p
    m[:3, :3] = np.stack(axes(n), axis=1)
    return m


def fasten(s, frames, r):
    s.add(
        drum(24, 0.07), frames @ T(z=r * 0.03) @ X(pi / 2) @ S(r * 1.07, r * 0.173, r * 1.07), VITON
    )
    s.add(
        drum(18, 0.14),
        frames @ T(z=r * 0.16) @ X(pi / 2) @ S(r * 0.893, r * 0.37, r * 0.893),
        ALLOY,
    )
    s.add(
        drum(6, 0.0),
        frames @ T(z=r * 0.346) @ X(pi / 2) @ S(r * 0.431, r * 0.025, r * 0.431),
        VITON,
    )


def pressure_mask(s):
    # Replaceable hard upper surround. Separate fabric thermal cheeks, a sliding
    # filtered outer pane and accessible fasteners, each with a shadow gap.
    t = np.arange(504) * tau / 504

    def band(z, steps, coat, thicken=True):
        f, r = np.asarray(steps).T
        p, n = rim_point(z, f[:, None], r[:, None])
        if thicken:
            l = np.clip((f[:, None] - 0.11) * 8.71, 0.0, 1.0)
            high = np.sqrt(np.clip(np.sin(z), 0.0, 1.0))
            p[..., 1] *= 1.0 + 0.117 * l * high
            p[..., 2] += (0.009 + 0.004 * high) * l
        s.add(surface(*np.moveaxis(p, -1, 0), closed=z is t, flip=True), I, coat)

    band(
        t,
        [
            (0.094, 0.202),
            (0.101, 0.2078),
            (0.109, 0.21),
            (0.141, 0.21),
            (0.146, 0.21),
            (0.15, 0.202),
            (0.179, 0.191),
        ],
        VITON,
    )
    band(
        t,
        [
            (0.112, 0.205),
            (0.124, 0.212),
            (0.13, 0.213),
            (0.148, 0.213),
            (0.16, 0.211),
            (0.19, 0.207),
            (0.212, 0.204),
            (0.225, 0.197),
            (0.234, 0.187),
        ],
        MILK,
    )
    band(
        t,
        [(0.112, 0.207), (0.117, 0.2107), (0.119, 0.2117), (0.126, 0.2129), (0.128, 0.2121)],
        ALLOY,
    )
    band(t, [(0.189, 0.206), (0.193, 0.2077), (0.202, 0.206), (0.205, 0.2053), (0.219, 0.2)], SLATE)
    # Triple-panel insulated side pieces.
    high = np.linspace(0.465, pi - 0.465, 292)
    band(
        high,
        [
            (0.201, 0.203),
            (0.206, 0.207),
            (0.219, 0.207),
            (0.236, 0.209),
            (0.257, 0.211),
            (0.306, 0.21),
            (0.362, 0.208),
            (0.413, 0.204),
            (0.49, 0.197),
            (0.551, 0.184),
        ],
        CLOTH,
    )
    band(
        high,
        [
            (0.218, 0.203),
            (0.221, 0.209),
            (0.233, 0.214),
            (0.242, 0.214),
            (0.249, 0.212),
            (0.257, 0.209),
        ],
        MILK,
    )
    band(
        high, [(0.304, 0.209), (0.308, 0.211), (0.316, 0.211), (0.318, 0.21), (0.321, 0.207)], NAVY
    )
    band(high, [(0.392, 0.204), (0.394, 0.209), (0.402, 0.208), (0.41, 0.202)], MILK)
    for k in (-1, 1):
        a = np.linspace(-0.746, 0.481, 122)
        z = a if k > 0 else pi - a
        band(
            z,
            [
                (0.176, 0.196),
                (0.193, 0.208),
                (0.207, 0.211),
                (0.278, 0.207),
                (0.419, 0.203),
                (0.53, 0.19),
            ],
            CLOTH,
        )
        band(
            z,
            [(0.193, 0.207), (0.196, 0.209), (0.204, 0.212), (0.211, 0.212), (0.213, 0.208)],
            MILK,
        )
        zt = np.linspace(-0.76, 0.55, 115)
        zt = zt if k > 0 else pi - zt
        band(
            zt,
            [(0.22, 0.202), (0.242, 0.212), (0.272, 0.215), (0.28, 0.215), (0.321, 0.207)],
            VITON,
        )
        band(
            zt,
            [(0.23, 0.205), (0.237, 0.214), (0.251, 0.216), (0.262, 0.216), (0.263, 0.212)],
            TITANIUM,
        )
    chin = np.linspace(3.84, 5.585, 128)
    band(
        chin,
        [
            (0.171, 0.205),
            (0.19, 0.208),
            (0.221, 0.212),
            (0.232, 0.211),
            (0.252, 0.187),
            (0.279, 0.172),
        ],
        CLOTH,
    )
    band(
        chin,
        [(0.207, 0.21), (0.221, 0.213), (0.234, 0.214), (0.248, 0.209), (0.251, 0.197)],
        TITANIUM,
    )
    # Filter handles curve around the brow. No part is suspended in the air.
    for side in (-1, 1):
        root = Y(side * 0.561) @ T(0.0, 0.109, 0.179) @ X(-0.511)
        s.add(cube(0.119, 3), root @ S(0.059, 0.017, 0.024), SLATE)
        s.add(cube(0.139, 3), root @ T(0.0, 0.0, 0.004) @ S(0.057, 0.014, 0.022), MILK)
        s.add(cube(0.143), root @ T(0.0, 0.0, 0.014) @ S(0.031, 0.01, 0.004), TITANIUM)
        s.add(cube(0.141), root @ T(0.0, 0.0, 0.016) @ S(0.014, 0.007, 0.004), PIN)
        fasten(s, root @ v([T(0.022 * x, 0.0, 0.015) for x in (-1, 1)]), 0.00259)
        tab = Y(side * 0.47) @ T(0.0, -0.106, 0.168) @ X(0.593)
        s.add(cube(0.054), tab @ S(0.037, 0.031, 0.022), SLATE)
        s.add(cube(0.113), tab @ T(z=0.012) @ S(0.029, 0.023, 0.005), MILK)
        fasten(s, tab @ v([T(0.009 * x, 0.0, 0.015) for x in (-1, 1)]), 0.00233)
        s.add(cube(0.093), tab @ T(z=0.015) @ S(0.011, 0.013, 0.003), SAFFRON)


def blanket(s):
    t = np.linspace(-0.71, pi / 2, 104)
    r = 0.194 * np.cos(t)
    y = 0.194 * np.sin(t)
    r *= 1.0 + 0.0017 * np.sin(t * 84.0) + 0.0012 * np.sin(t * 49.0 + 1.7)
    inner = np.r_[
        [[0.00, -0.149], [0.141, -0.149], [0.154, -0.148], [0.157, -0.142], [0.157, -0.124]],
        np.stack((r, y), axis=1),
    ]
    s.add(lathe(inner, 224, smoothness=True), I, CLOTH)
    # Bearing nested into the torso hard-stop. Y=-154 mm is the joint plane.
    for yy, rr, h, m in [
        (-0.152, 0.174, 0.004, ALLOY),
        (-0.147, 0.17, 0.006, SLATE),
        (-0.142, 0.172, 0.003, ALLOY),
        (-0.138, 0.168, 0.006, MILK),
        (-0.134, 0.165, 0.003, PIN),
        (-0.131, 0.162, 0.005, VITON),
        (-0.128, 0.161, 0.004, MILK),
        (-0.124, 0.16, 0.005, MILK),
    ]:
        s.cyl((0, yy, 0), rr, h, m, n=176, b=0.008)
    detents = v([Y(i * tau / 56) @ T(0.0, -0.147, 0.1701) for i in range(56)])
    s.add(cube(0.083), detents @ S(0.0033, 0.0043, 0.0013), TITANIUM)
    q = np.linspace(-pi / 2, pi / 2, 201)
    for k in (-1, 1):
        for a, w in [(0.71, 0.0021), (0.91, 0.00177)]:
            x = k * 0.194 * cos(a)
            y = np.cos(q) * 0.1943 * sin(a)
            z = np.sin(q) * 0.1943 * sin(a)
            s.pipe(np.stack((y * 0 + x, y, z), axis=-1), w, MILK)
    # Semi-rigid pressure cap made of overlapping insulated panels.
    for j in range(9):
        a = np.linspace(
            -pi * 0.583 + j * pi * 0.145, -pi * 0.583 + (j + 1) * pi * 0.145 - 0.005, 32
        )
        b = np.linspace(-0.68, 1.52, 87)[:, None]
        u = np.linspace(0.0, pi, len(a))
        r = 0.1941 + 0.00241 * np.sin(u) ** 0.714 * np.cos(b) ** 0.5
        p, n = sphere_grid(a + pi, b, r)
        s.add(surface(*np.moveaxis(p, -1, 0)), I, CLOTH)
    # Raised centre cap and bonded blue piping. Runs over the crown, not a decal.
    for a0, a1, w, col in [
        (-0.551, 0.551, 0.0, MILK),
        (-0.49, -0.421, 0.0016, BLUE),
        (-0.411, -0.398, 0.0015, PIN),
        (0.421, 0.49, 0.0016, BLUE),
        (0.398, 0.411, 0.0015, PIN),
        (-0.574, -0.563, -0.002, ALLOY),
        (0.563, 0.574, -0.002, ALLOY),
    ]:
        a = np.linspace(a0, a1, 66)
        b = np.linspace(0.0, 1.0, 118)[:, None]
        q = 0.689 - 0.0091 * a * a + b * (2.33 + 0.13 * a * a)
        thickness = 0.198 + w + 0.00687 * np.cos(a * 2.7) ** 2 + 0.002 * np.cos(q * 2.31)
        p, n = sphere_grid(a, q, thickness)
        s.add(surface(*np.moveaxis(p, -1, 0), nn=n), I, col)
    # Small fixing points on the reinforced brow
    for side in (-1, 1):
        a = side * np.array([0.284, 0.37])
        b = 0.75
        p, n = sphere_grid(a, b, 0.2013)
        fasten(s, v([normal_mount(x, y) for x, y in zip(p, n)]), 0.00215)


def dial(s, side):
    # Opposed manual pivots are identical assemblies on different bearings.
    root = T(0.178 * side, 0.0, 0.017) @ Y(side * pi / 2.0)
    for radius, z, h, finish in [
        (0.0731, -0.002, 0.016, VITON),
        (0.071, 0.004, 0.014, MILK),
        (0.0637, 0.0107, 0.009, SLATE),
        (0.0601, 0.015, 0.008, MILK),
        (0.0548, 0.019, 0.005, TITANIUM),
        (0.0503, 0.022, 0.005, PIN),
        (0.0481, 0.024, 0.004, SLATE),
        (0.0462, 0.026, 0.004, BLUE),
        (0.0377, 0.028, 0.004, ALLOY),
        (0.0343, 0.031, 0.007, VITON),
        (0.031, 0.035, 0.005, MILK),
        (0.027, 0.036, 0.006, MILK),
    ]:
        s.add(drum(112, 0.014), root @ T(z=z) @ X(pi / 2) @ S(radius, h, radius), finish)
    pins = root @ v([Z(j * tau / 36.0) for j in range(36)])
    s.add(cube(0.18), pins @ T(0.034, 0.0, 0.0321) @ S(0.0047, 0.00236, 0.0026), TITANIUM)
    fasten(s, pins[::4] @ T(0.0431, 0.0, 0.0281), 0.00233)
    s.add(cube(0.142, 4), root @ Z(side * 0.491) @ T(z=0.04) @ S(0.058, 0.016, 0.018), MILK)
    s.add(cube(0.159, 4), root @ Z(side * 0.491) @ T(z=0.048) @ S(0.047, 0.006, 0.0031), SAFFRON)
    fasten(s, pins[::6] @ T(0.06631, 0.0, 0.0117), 0.00268)
    # The inner visor lever and rigid lower pivot arm.
    a = v([side * 0.195, 0.015, 0.034])
    b = v([side * 0.153, -0.073, 0.099])
    s.link(a, b, 0.011, VITON, n=28)
    s.beam(a, b, 0.016, 0.012, ALLOY)
    s.add(ball(36), T(b) @ S(0.016, 0.017, 0.024), TITANIUM)
    m = T(0.181 * side, 0.027 if side < 0 else -0.014, 0.094) @ Y(side * 0.567) @ Z(-side * 0.107)
    s.add(cube(0.19, 5), m @ S(0.051, 0.094, 0.069), SLATE)
    s.add(cube(0.134, 5), m @ T(z=0.007) @ S(0.05, 0.091, 0.068), MILK)
    s.add(cube(0.12, 4), m @ T(z=0.0394) @ S(0.044, 0.082, 0.009), VITON)
    s.add(cube(0.12, 4), m @ T(z=0.0427) @ S(0.041, 0.078, 0.006), TITANIUM)
    # One clear lens and two smaller work lights in a paired sealed housing.
    lenses = (
        [(0, 0.015, 0.016), (-0.009, -0.017, 0.0078), (0.009, -0.017, 0.0078)]
        if side < 0
        else [(0, 0.019, 0.0116), (0, -0.007, 0.0116), (0, -0.026, 0.0041)]
    )
    for index, (x, y, r) in enumerate(lenses):
        pos = m @ T(x, y, 0.046)
        for radius, z, h, finish in [
            (1.0, 0.0, 0.29, SLATE),
            (0.91, 0.21, 0.206, ALLOY),
            (0.86, 0.29, 0.12, VITON),
            (0.757, 0.351, 0.104, PIN),
            (0.68, 0.398, 0.077, OPTIC),
            (0.53, 0.43, 0.037, LENS),
            (0.346, 0.47, 0.03, OPTIC if side < 0 and index == 0 else DIODE),
        ]:
            s.add(
                drum(48, 0.054),
                pos @ T(z=z * r) @ X(pi / 2) @ S(r * radius, h * r, r * radius),
                finish,
            )
        s.add(
            ball(18, 9),
            pos @ T(-r * 0.31, r * 0.221, r * 0.496) @ S(0.104 * r, 0.061 * r, 0.034 * r),
            DIODE,
        )
    for i in range(7 if side < 0 else 0):
        s.add(
            cube(0.087),
            m @ T((i - 3) * 0.0037, -0.031, 0.046) @ S(0.00187, 0.0041, 0.00052),
            DIODE if (i < 2 and side < 0) else SLATE,
        )
    fasten(s, m @ v([T(x * 0.0159, y * 0.0348, 0.0459) for x in (-1, 1) for y in (-1, 1)]), 0.00151)
    for k in range(5):
        s.add(
            cube(0.12),
            m @ T(0.025 * side, -0.014 + k * 0.007, 0.017) @ S(0.0015, 0.0029, 0.03),
            SLATE,
        )
    # Move the miniature camera out ahead of the sight line and sleeve
    # the fixed work lamp in a separate titanium heat shield.
    for sidewall in (-1, 1):
        s.add(
            cube(0.137, 3),
            m @ T(0.0217 * sidewall, 0.002, 0.023) @ S(0.006, 0.069, 0.042),
            TITANIUM,
        )
        s.add(cube(0.124, 3), m @ T(0.0217 * sidewall, 0.002, 0.039) @ S(0.007, 0.062, 0.007), MILK)
    if side < 0:
        front = m @ T(0.0, 0.015, 0.053)
        for radius, z, h, finish in [
            (0.016, 0.0, 0.01, VITON),
            (0.017, 0.005, 0.006, ALLOY),
            (0.01687, 0.01, 0.009, SLATE),
            (0.014, 0.014, 0.0038, PIN),
            (0.012, 0.017, 0.0081, LENS),
        ]:
            s.add(wheel(0.782, 72), front @ T(z=z) @ X(pi / 2) @ S(radius, h, radius), finish)
        grip = [
            front @ Z(t) @ T(0.017, 0.0, 0.008) @ S(0.0017, 0.00081, 0.009)
            for t in np.arange(72) * tau / 72
        ]
        s.add(cube(0.083), grip, TITANIUM)
        s.add(ball(64, 24), front @ T(z=0.012) @ S(0.0102, 0.0102, 0.0047), OPTIC)
        s.add(
            ball(24, 12),
            front @ T(-0.0043, 0.0036, 0.016) @ S(0.0019, 0.001, 0.00034),
            lit("83b9fc", 0.75),
        )
    # Shielded power cable routes around the ear and into the collar.
    t = np.linspace(0.0, 1.0, 117)[:, None]
    path = (1 - t) ** 3 * (m @ v([0.0, -0.039, 0.0, 1.0]))[:3] + 3.0 * (1 - t) ** 2 * t * v(
        [0.218 * side, -0.11, 0.079]
    )
    path += 3.0 * (1 - t) * t * t * v([0.131 * side, -0.077, -0.109]) + t**3 * v(
        [0.121 * side, -0.144, -0.091]
    )
    s.pipe(path, 0.0059, VITON, 14)
    for d in (-1, 1):
        s.pipe(path + v([0.0021 * d, 0.0, 0.0]), 0.0041, SLATE, 10)
    clamps = [bar(a, b, 0.00712) for a, b in zip(path[5:104:4], path[6:105:4])]
    s.add(drum(15, 0.047), clamps, ALLOY)


def install(s):
    from eva_camera import turn

    parent = s.parent
    s.under(s.group(lambda c: turn(c.t)))
    blanket(s)
    visor(s)
    pressure_mask(s)
    for side in (-1, 1):
        dial(s, side)
    s.under(parent)
