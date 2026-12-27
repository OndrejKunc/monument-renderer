"""Analytic welding robots. Vitreous orange castings, cooling ring and coaxial torch.
Both rigid links keep their length throughout. Joint origins and cable paths are local.
"""

from calibration import *

vitreous = mat("cb5819", 0.323, 0.291, 0.0, 0.122, 380)
caution = mat("f4aa27", 0.321, 0.311, 0.0, 0.162, 380)
copper = mat("d57c47", 0.846, 0.274, 0.0, 0.217, 240)
burnt = mat("72402e", 0.731, 0.284, 0.0, 0.243, 240)
ion = mat("617f92", 0.573, 0.281, 0.0, 0.047, 386)
arc = mat("65d9ff", 0.02, 0.216, 0.0, 0.0, 387)
weld = mat("ae8d7b", 0.89, 0.357, 0.0, 0.271, 388)

A = 3.831
B = 3.647
LANCE = 2.411
RADIUS = 0.287
WELD_START = 134.841
WELD_END = 136.03
CLAMP = 136.873


def joint(side):
    return v((side * 1.627, -2.841, 0.644))


def circle(t, side):
    phi = 1.32 + tau * smooth(WELD_START - 0.061, WELD_END + 0.053, t)
    return joint(side) + RADIUS * v([side * cos(phi), sin(phi), 0.0])


def origin(side):
    return v((side * 5.993, -5.431, 2.911))


def along(a, b, normal):
    y = unit(b - a)
    x = unit(np.cross(y, normal))
    m = T(a)
    m[:3, :3] = np.column_stack((x, y, np.cross(x, y)))
    return m


def locate(t, side):
    # During the seam the tip stands 2.8 mm away from the work. Withdraw
    # first on the normal, then swing to the next part of the production line.
    relax = smooth(WELD_END, WELD_END + 0.367, t)
    returnToRack = smooth(WELD_END + 0.041, WELD_END + 0.941, t)
    w = unit(
        v(
            [
                side * (0.56 + 0.07 * cos(5.42 * t) - 0.211 * returnToRack),
                0.493 + 0.063 * sin(t * 4.18),
                0.671,
            ]
        )
    )
    tip = (
        circle(t, side)
        + w * (0.028 + 0.473 * relax)
        + v([side * 1.381, -1.376, 0.086]) * returnToRack
    )
    wrist = tip + w * LANCE
    base = origin(side)
    dist = np.linalg.norm(wrist - base)
    assert abs(A - B) < dist < A + B
    axis = (wrist - base) / dist
    pole = unit(np.cross(axis, v((0.0, 1.0, 0.0))))
    upward = unit(np.cross(pole, axis))
    a = (A * A - B * B + dist * dist) / (2.0 * dist)
    elbow = base + axis * a + upward * sqrt(max(0.0, A * A - a * a))
    # Keep handedness and hose side stable all the way around the bearing.
    link0 = along(base, elbow, pole)
    link1 = along(elbow, wrist, pole)
    tool = along(tip, wrist, pole)
    return link0, link1, tool


def pose(c, side, part):
    name = "_arm_" + str(side)
    if not hasattr(c, name):
        setattr(c, name, locate(c.t, side))
    return getattr(c, name)[part]


@lru_cache(None)
def housing(level=0):
    s = Scene()
    s.cyl((0.0, -7.914, 0.0), 1.376, 1.671, basalt, n=40)
    s.cyl((0.0, -7.043, 0.0), 1.371, 0.296, titanium, n=56)
    s.cyl((0.0, -6.841, 0.0), 1.156, 0.267, carbon, n=56)
    s.cyl((0.0, -6.496, 0.0), 1.073, 0.527, vitreous, n=56)
    s.cyl((0.0, -6.247, 0.0), 1.082, 0.141, rubber, n=56)
    s.add(
        lathe(
            [
                (0.914, -6.173),
                (0.969, -6.11),
                (0.869, -5.891),
                (0.736, -5.414),
                (0.638, -5.367),
                (0.0, -5.341),
            ],
            64,
        ),
        I,
        vitreous,
    )
    for y, r, t, material in [
        (-7.363, 1.391, 0.041, rail),
        (-6.983, 1.354, 0.061, iridium),
        (-6.721, 1.19, 0.041, helium),
        (-6.219, 1.097, 0.024, chrome),
    ]:
        s.hoop((0, y, 0), r, t, material, n=56)
    if not level:
        screw(s, X(-pi / 2) @ array(19, y=1.241, z=-6.882) @ S(0.067), titanium, 1)
    return bake(s)


@lru_cache(None)
def arm_link(stage=0, level=0):
    """Origin on +Y proximal trunnion. The far trunnion is carried by next part."""
    s = Scene()
    lo = level > 0
    length = A if stage == 0 else B
    scale = 1.0 if not stage else 0.774
    n = 21 if lo else 43
    size = 0.581 * scale
    d = 0.951 * scale
    # Hollow double cheeks on the shoulder bearing and the barrel at the distal end.
    s.add(drum(n, 0.037), X(pi / 2) @ S(size * 1.276, d * 1.287, size * 1.276), vitreous)
    s.add(
        drum(n, 0.031),
        T(y=length) @ X(pi / 2) @ S(0.533 * scale, d * 0.976, 0.533 * scale),
        vitreous,
    )
    for side in (-1, 1):
        m = S(1, 1, side)
        s.add(
            drum(n, 0.023),
            m @ T(z=d * 0.641) @ X(pi / 2) @ S(size * 1.143, d * 0.123, size * 1.143),
            basalt,
        )
        service(s, m @ T(z=0.709 * d), 0.597 * scale, int(lo), section, signal)
        if not lo:
            s.add(
                drum(n, 0.023),
                m @ T(y=length, z=0.531 * d) @ X(pi / 2) @ S(size * 0.791, d * 0.129, size * 0.791),
                rail,
            )
            s.add(
                drum(n, 0.023),
                m @ T(y=length, z=0.602 * d) @ X(pi / 2) @ S(size * 0.671, d * 0.073, size * 0.671),
                basalt,
            )
    loop = [
        (-0.63 * scale, 0.231),
        (0.581 * scale, 0.217),
        (0.453 * scale, length - 0.563),
        (0.49 * scale, length - 0.23),
        (0.31 * scale, length + 0.21),
        (-0.21 * scale, length + 0.22),
        (-0.464 * scale, length - 0.213),
    ]
    s.add(solid(loop, d * 0.937), I, vitreous)
    for side in (-1, 1):
        m = S(1.0, 1.0, side)
        s.add(
            cube(0.113),
            m @ T(0, length * 0.543, d * 0.472) @ S(0.796 * scale, length * 0.612, d * 0.213),
            vitreous,
        )
        s.add(
            cube(0.091),
            m @ T(0, length * 0.54, d * 0.597) @ S(0.561 * scale, length * 0.483, 0.058),
            basalt,
        )
        s.add(
            cube(0.044),
            m @ T(0.219 * scale, length * 0.54, d * 0.633) @ S(0.047, length * 0.421, 0.013),
            caution,
        )
        if not lo:
            mm = v(
                [
                    m
                    @ T(0.0, (0.418 + 0.031 * k) * length, 0.634 * d)
                    @ S(0.271 * scale, 0.044, 0.024)
                    for k in range(7)
                ]
            )
            s.add(cube(0.036, 1), mm, gunmetal)
            screw(
                s,
                v(
                    [
                        m @ T(i * 0.27 * scale, h * length, 0.586 * d) @ S(0.036)
                        for i in (-1, 1)
                        for h in (0.279, 0.808)
                    ]
                ),
                rail,
                1,
            )
            s.add(
                cube(0.063), m @ T(0, 0.691 * length, 0.637 * d) @ S(0.247, 0.219, 0.034), lightgrey
            )
            for k in range(5):
                s.add(
                    cube(0.0),
                    m @ T(0.0, 0.691 * length - 0.06 + 0.03 * k, 0.66 * d) @ S(0.181, 0.012, 0.013),
                    basalt,
                )
    for sg in (-1.0, 1.0):
        x = sg * 0.289 * d
        s.cyl((-0.637 * scale, 0.413 * length, x), 0.117 * scale, 0.611 * length, carbon, n=n)
        s.cyl((-0.637 * scale, 0.712 * length, x), 0.071 * scale, 0.421 * length, chrome, n=n)
        for t in (0.241, 0.331, 0.646, 0.719):
            s.cyl(
                (-0.638 * scale, t * length, x),
                0.134 * scale,
                0.133 * scale,
                chrome if t > 0.7 else titanium,
                n=n,
            )
    if not lo:
        for j in range(3):
            path = v(
                [
                    (0.364 * scale, 0.168, 0),
                    (0.84 * scale, 0.519, 0),
                    (0.911 * scale, 1.114, 0),
                    (0.879 * scale, length * 0.585, 0),
                    (0.583 * scale, length - 0.647, 0),
                    (0.781 * scale, length - 0.041, 0.0),
                    (0.741 * scale, length + 0.461, 0.0),
                    (0.387 * scale, length + 0.497, 0.0),
                    (0.073 * scale, length + 0.317, 0.0),
                ]
            )
            path[:, 2] = (0.166 * j - 0.128) * d
            wires(s, path, 0.084 * scale, [darkwire, rubber, twill][j], n=46, sides=8)
        for y in (1.14, 1.917):
            s.box(
                (0.722 * scale, y, 0), (0.581 * scale, 0.177 * scale, 0.76 * scale), basalt, 0.117
            )
            s.box((1.016 * scale, y, 0), (0.064 * scale, 0.157 * scale, 0.707 * scale), rail, 0.117)
    return bake(s)


@lru_cache(None)
def lance(level=0):
    s = Scene()
    n = 34 if level else 81
    # Gas lens. The bore remains open all the way to the tungsten.
    s.add(
        lathe(
            [
                (0.043, 0.008),
                (0.057, 0.0),
                (0.081, 0.0),
                (0.091, 0.009),
                (0.094, 0.159),
                (0.132, 0.356),
                (0.136, 0.432),
                (0.127, 0.449),
                (0.095, 0.43),
                (0.052, 0.15),
                (0.043, 0.008),
            ],
            n,
        ),
        I,
        copper,
    )
    s.add(
        lathe(
            [
                (0.095, 0.294),
                (0.114, 0.242),
                (0.131, 0.264),
                (0.146, 0.342),
                (0.146, 0.413),
                (0.16, 0.462),
                (0.229, 0.576),
                (0.223, 0.702),
                (0.176, 0.736),
                (0.147, 0.84),
            ],
            n,
        ),
        I,
        burnt,
    )
    s.cyl((0, 0.094, 0), 0.0141, 0.224, chrome, n=n)
    s.cyl((0, 0.027, 0), 0.033, 0.013, basalt, n=n)
    s.cyl((0, 0.501, 0), 0.163, 0.111, iridium, n=n)
    s.cyl((0, 0.692, 0), 0.221, 0.218, titanium, n=n)
    s.cyl((0, 0.941, 0), 0.19, 0.537, carbon, n=n)
    s.cyl((0, 1.218, 0), 0.253, 0.174, brass, n=n)
    s.cyl((0, 1.512, 0), 0.317, 0.464, navy, n=n)
    s.cyl((0, 1.787, 0), 0.363, 0.171, rail, n=n)
    s.cyl((0, 2.129, 0), 0.344, 0.823, vitreous, n=n)
    s.add(ball(36, 19), T(y=LANCE) @ S(0.447), titanium)
    s.add(drum(28, 0.06), T(y=LANCE) @ X(pi / 2) @ S(0.337, 0.779, 0.337), carbon)
    if not level:
        for k, r, h, co in [
            (0.016, 0.09, 0.005, iridium),
            (0.151, 0.094, 0.007, brass),
            (0.22, 0.106, 0.007, burnt),
            (0.32, 0.15, 0.008, burnt),
            (0.483, 0.178, 0.009, jet),
            (0.607, 0.228, 0.011, chrome),
            (1.21, 0.261, 0.027, titanium),
            (1.528, 0.32, 0.022, iridium),
            (1.791, 0.36, 0.021, chrome),
        ]:
            s.hoop((0.0, k, 0.0), r, h, co, n=n)
        s.add(rim(0.093, 36, 7), v([T(y=0.819 + 0.039 * k) @ S(0.199) for k in range(8)]), rubber)
        s.add(
            cube(0.094, 1), X(-pi / 2) @ array(26, 0.0, 0.338, 1.412) @ S(0.027, 0.031, 0.176), rail
        )
        for k in (-1.0, 1.0):
            for j in (0.0, 1.0):
                path = [
                    (0.171 * k, 0.681, j * 0.06),
                    (0.266 * k, 0.911, (j - 0.5) * 0.216),
                    (0.35 * k, 1.291, (j - 0.5) * 0.29),
                    (0.361 * k, 1.618, (j - 0.5) * 0.317),
                    (0.31 * k, 1.994, (j - 0.5) * 0.317),
                ]
                wires(s, path, 0.034, [copper, darkwire][int(j)], n=36, sides=8)
    return bake(s)


def timecode(t):
    return sat((t - WELD_START) / (WELD_END - WELD_START))


def open_arc(t):
    return smooth(WELD_START, WELD_START + 0.046, t) * (
        1 - smooth(WELD_END - 0.021, WELD_END + 0.033, t)
    )


def rise(t):
    return 1.747 * (1.0 - smooth(135.719, CLAMP, t))


def index(t):
    q = max(0.0, t - 137.271)
    return 2.67 * (q - 0.207) if q >= 0.414 else 2.67 * q * q / 0.828


def seated(t):
    # Head seats in the gimbal before the side clamps open. Body and
    # finished head then translate on the same indexing table.
    q = smooth(137.129, 137.957, t)
    a = 0.331 * smooth(137.647, 138.79, t)
    return (
        T(0, -1.053 + rise(t), -0.208)
        @ Y(a)
        @ X(-0.087 * q + 0.041 * smooth(138.1, 138.68, t))
        @ T(0, 0.839, 0.208)
    )


@lru_cache(None)
def collar(level=0):
    s = Scene()
    # Formed shoulders shroud the moving spindle. The weld follows the
    # concentric top fillet between the brushed barrel and the outer ring.
    n = 48 if level else 164
    disc(s, 0.387, -0.222, 0.473, titanium, n)
    disc(s, 0.381, -0.044, 0.053, carbon, n)
    tube(s, 0.39, 0.093, -0.018, 0.036, iridium, n)
    disc(s, 0.273, -0.041, 0.083, rail, n)
    edge(s, 0.361, 0.014, 0.002, chrome, n)
    edge(s, 0.261, 0.008, 0.001, chrome, n)
    disc(s, 0.241, 0.011, 0.021, navy, n)
    disc(s, 0.19, 0.021, 0.022, basalt, n)
    disc(s, 0.153, 0.026, 0.031, rail, n)
    disc(s, 0.09, 0.047, 0.021, rubber, n)
    tube(s, 0.068, 0.017, 0.059, 0.019, helium, n)
    if not level:
        tube(s, 0.318, 0.017, -0.004, 0.013, basalt, n)
        screw(s, array(12, y=0.332, z=0.006, phase=0.5) @ S(0.012), basalt)
        screw(s, array(5, y=0.172, z=0.033, phase=0.5) @ S(0.013), rail, 1)
        s.add(cube(0.03, 1), array(38, y=0.224, z=0.026) @ S(0.004, 0.016, 0.006), aluminium)
        # Bead relief follows the radius. The shader progressively heats
        # and cools it at the exact angular position of the moving lance.
        for r in [0.285, 0.289]:
            s.hoop((0, 0, 0.0), r, 0.011, weld, rot=X(pi / 2), n=204)
    return bake(s)


@lru_cache(None)
def jaw(lod=False):
    s = Scene()
    # Local x=0 is the plane of contact with the right ear cap. The lower
    # fingers register on its rim and come away horizontally.
    s.box((0.374, 0.817, 0.0), (0.64, 2.1, 0.574), aluminium, 0.121)
    s.box((0.417, 0.941, -0.03), (0.79, 1.291, 0.709), navy, 0.073)
    s.box((0.427, 1.607, 0.0), (0.816, 0.261, 0.696), section, 0.044)
    s.box((0.383, 0.361, 0.0), (0.77, 0.139, 0.777), vitreous, 0.033)
    s.cyl((0.219, 0.0, 0.0), 0.314, 0.428, basalt, Y(pi / 2) @ X(pi / 2), n=32, b=0.064)
    s.cyl((0.027, 0.0, 0.0), 0.284, 0.097, rubber, Z(pi / 2), n=32)
    s.box((0.373, 0.816, 0.339), (0.571, 1.214, 0.073), greyguard, 0.053)
    s.box((0.344, 0.961, 0.377), (0.214, 0.741, 0.077), carbon, 0.034)
    s.box((0.348, 0.961, 0.419), (0.066, 0.63, 0.043), prism, 0.043)
    if not lod:
        service(s, T(0.692, 0.0, 0.0) @ Y(pi / 2), 0.27, 0, carbon, signal)
        screw(
            s,
            v([T(x, y, 0.397) @ S(0.041) for x in [0.193, 0.546] for y in [0.529, 1.34]]),
            basalt,
            1,
        )
        wires(
            s,
            [
                (0.57, 0.091, -0.16),
                (0.626, 0.41, -0.49),
                (0.617, 0.67, -0.63),
                (0.549, 1.316, -0.61),
                (0.494, 1.714, -0.111),
            ],
            0.084,
            darkwire,
            n=31,
        )
    return bake(s)


@lru_cache(None)
def ram(level):
    s = Scene()
    s.box((0.0, 2.076, 0.0), (4.34, 0.789, 0.987), titanium, 0.093)
    s.box((0.0, 2.017, 0.419), (4.183, 0.618, 0.363), carbon, 0.071)
    s.box((0.0, 2.071, 0.627), (3.957, 0.343, 0.142), vitreous, 0.031)
    s.box((0.0, 1.683, 0.079), (4.637, 0.241, 1.117), basalt, 0.051)
    s.box((0.0, 1.574, 0.086), (4.137, 0.109, 1.217), iridium, 0.031)
    s.cyl((0.0, 3.213, 0.0), 0.626, 1.891, carbon, n=34)
    s.cyl((0.0, 6.131, 0.0), 0.414, 5.341, chrome, n=34)
    s.box((0.0, 2.337, -0.03), (2.914, 0.451, 0.817), navy, 0.051)
    for k in (-1, 1):
        s.cyl((1.409 * k, 4.114, 0.0), 0.215, 4.671, iridium, n=28)
        s.cyl((1.409 * k, 2.746, 0.0), 0.347, 0.611, carbon, n=28)
        if not level:
            s.cyl((1.409 * k, 2.919, 0.0), 0.356, 0.136, bronzed, n=32)
            s.cyl((1.409 * k, 3.913, 0.0), 0.261, 0.219, carbon, n=32)
            s.cyl((1.409 * k, 4.217, 0.0), 0.256, 0.226, basalt, n=32)
            s.box((1.917 * k, 2.071, 0.709), (0.157, 0.323, 0.037), caution, 0.06)
    return bake(s)


def machine(s, side, lod):
    base = s.parent
    m = T(5.993 * side, 0.0, 2.911)
    install(s, housing(lod), m)
    for k, part in enumerate([arm_link(0, lod), arm_link(1, lod), lance(lod)]):
        s.under(s.group(lambda c, k=k: pose(c, side, k), base))
        install(s, part)
    s.under(base)
    if lod:
        return
    # Arc core, shrouded by the copper tip as angle of view changes.
    s.add(ball(36, 21), lambda c: T(circle(c.t, side)) @ S(0.037 * max(0.0001, open_arc(c.t))), arc)


def robot_fixture(s, level=0):
    orig = s.parent
    lift = s.group(lambda c: T(x=index(c.t)))
    s.under(lift)
    install(s, shoe(bool(level)))
    install(s, breast(level))
    for k in (-1, 1):
        install(s, collar(level), T(joint(k)))
    s.under(s.group(lambda c: seated(c.t)))
    install(s, head_cover(level))
    s.under(orig)
    # The outer ram is locked to the roof, with a telescoping service piston.
    s.cyl((0.0, 10.331, -0.147), 0.79, 7.344, basalt, n=24)
    s.cyl((0.0, 6.7, -0.147), 0.891, 0.297, titanium, n=24)
    for k in (-1, 1):
        s.cyl((k * 1.409, 8.243, -0.147), 0.357, 5.771, navy, n=24)
        s.cyl((k * 1.409, 5.461, -0.147), 0.413, 0.371, vitreous, n=24)
    root = s.group(
        lambda c: T(0.0, -0.214 + rise(c.t) + 2.844 * smooth(137.127, 137.617, c.t), -0.146)
    )
    s.under(root)
    install(s, ram(level))
    for k in (-1, 1):
        s.under(
            s.group(
                lambda c, k=k: S(k, 1, 1) @ T(x=0.989 + 0.73 * smooth(CLAMP, 137.127, c.t)), root
            )
        )
        install(s, jaw(level))
        s.under(orig)
        machine(s, k, level)
    s.under(orig)


def spatter(s, side):
    # Spawn in the travelling coordinate system of the seam. X and Y
    # lie in the contact plane, Z is into the air in front of the metal.
    rng = np.random.default_rng(4118 + side)
    for n, at, duration, vel, r in [
        (2424, WELD_START, WELD_END - WELD_START, 14.41, 0.004117),
        (836, 134.889, 0.157, 17.146, 0.00517),
        (1161, 135.711, 0.277, 20.619, 0.006817),
    ]:
        q = spray(
            s,
            n,
            at=at,
            spread=(0, 0, 0.0),
            mode=1,
            span=duration,
            life=0.314,
            color=(51.76, 17.38, 3.37),
            r=r,
            g=(0.0, -91.677, 0.0),
            seed=43 + side + n,
        )
        t = q[:, 3]
        f = np.clip((t - WELD_START + 0.061) / (WELD_END - WELD_START + 0.114), 0.0, 1.0)
        phi = 1.32 + tau * f * f * (3.0 - 2.0 * f)
        q[:, :3] = joint(side) + RADIUS * np.c_[side * np.cos(phi), np.sin(phi), np.zeros(n)]
        q[:, 2] += 0.012
        q[:, 4] = side * vel * rng.normal(0.299, 0.711, n)
        q[:, 5] = vel * rng.normal(0.721, 0.619, n)
        q[:, 6] = vel * rng.uniform(0.081, 0.661, n)
        q[:, 11] = np.minimum(q[:, 11], 0.011)
        q[:, 8:11] *= rng.uniform(0.617, 1.176, (n, 1))


def workcell():
    s = Scene()
    cleanroom(s, extent=6, seed=431)
    for row in (-1, 0, 1):
        for j in range(-2, 3):
            if row == 1 and j == 0:
                continue
            if row == -1 and j % 2 == 1:
                continue
            x = j * 18.6
            z = row * 13.861
            s.under(s.group(T(x, 0.0, z)))
            hero = not row and not j
            if hero or (not row and abs(j) == 1):
                robot_fixture(s, int(not hero))
            else:
                install(s, bridge(True), T(x=2.7))
                s.under(s.group(lambda c: T(x=index(c.t))))
                install(s, shoe(True))
                unit_cell(s, I, 2, 0.0)
            s.under(0)
        if row:
            s.box((0.0, -9.373, row * 13.861), (98.573, 4.623, 4.161), titanium, 0.025)
            s.box((0.0, -7.371, row * 13.861 + 1.93), (98.573, 0.573, 0.741), basalt, 0.031)
    s.box((0.0, -10.831, 2.961), (97.0, 4.517, 3.677), section, 0.021)
    s.box((0.0, -10.911, 2.661), (97.0, 4.036, 4.172), navy, 0.017)
    for k in (-1, 1):
        spatter(s, k)
    return s
