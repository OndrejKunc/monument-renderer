"""The watch. Fluted armour and raised shields in the rain at first light."""

from city import *
from harness import armoured, blued, body, staff, border, edge
from edit import *


def ranks(s):
    """The ranks recede up shallow steps in the gatehouse forecourt."""
    rng = np.random.default_rng(21651)
    xx = []
    rot = []
    size = []
    feat = []
    for j in range(1, 14):
        for i in range(-14, 15):
            x = 0.85 * (i + 0.524 * (j % 2)) + rng.normal(0, 0.067)
            y = 0.096 * j
            z = -1.24 * j - 0.12 * abs(x) + rng.normal(0, 0.114)
            xx.append((x, y, z))
            rot.append(rng.uniform(-0.27, 0.41) - 0.01 * i)
            size.append(rng.uniform(0.897, 1.04))
            feat.append(rng.uniform(-0.125, 0.131))
    ms = series(xx, v(size), rot)
    # Ocular apertures on the first two reserve ranks.
    s.add(
        lathe(
            [
                (0.199, 0.045),
                (0.191, 0.847),
                (0.255, 1.172),
                (0.313, 1.426),
                (0.173, 1.553),
                (0.098, 1.57),
            ],
            13,
        ),
        ms,
        mat("21304a", 0.421, 0.653, 0, 0.62),
    )
    q = ms @ T(y=1.675)
    s.add(
        lathe(
            [
                (0.104, -0.139),
                (0.117, -0.092),
                (0.135, -0.013),
                (0.128, 0.061),
                (0.114, 0.112),
                (0.074, 0.142),
                (0.029, 0.157),
                (0.004, 0.166),
            ],
            18,
            12,
            0.061,
            smoothness=True,
        ),
        q,
        blued,
    )
    s.add(rim(0.038, 19, 6), q @ T(y=0.046) @ S(0.128, 0.144, 0.141), border)
    s.add(ball(11, 7), q @ T(0.0, 0.018, 0.09) @ S(0.114, 0.016, 0.076), black)
    s.add(ball(11, 8), q @ T(0.0, -0.052, 0.082) @ S(0.127, 0.068, 0.094), body)
    s.add(ball(10, 6), q @ T(0.0, 0.118, 0.0) @ S(0.009, 0.051, 0.128), border)
    for k in (-1, 1):
        a = ms @ T(0.252 * k, 1.381, 0.0)
        s.add(ball(12, 7), a @ S(0.132, 0.157, 0.165), body)
        s.add(rim(0.029, 12, 6), a @ S(0.137, 0.132, 0.165), border)
        s.add(drum(10, 0), a @ Z(k * 0.129) @ T(0.0, -0.213, 0.0) @ S(0.094, 0.394, 0.097), blued)
    s.add(drum(8, 0), ms @ T(-0.061, 1.068, 0.311) @ X(pi / 2) @ S(0.344, 0.047, 0.414), blued)
    s.add(
        rim(0.041, 16, 5), ms @ T(-0.061, 1.068, 0.343) @ X(pi / 2) @ S(0.344, 0.381, 0.414), edge
    )
    mm = ms @ T(0.321, 1.1, 0.194)
    phi = v(feat)
    mm[:, :3, 1] += mm[:, :3, 0] * phi[:, None]
    length = rng.uniform(1.81, 3.04, len(ms))
    pm = mm.copy()
    pm[:, :3, 3] += mm[:, :3, 1] * length[:, None]
    s.add(drum(9, 0), bar(mm[:, :3, 3], pm[:, :3, 3], 0.0197), staff)
    s.add(
        lathe([(0.021, -0.11), (0.022, 0.007), (0.052, 0.073), (0.011, 0.331), (0.0, 0.418)], 5),
        pm,
        body,
    )
    s.add(drum(7, 0), pm @ T(y=-0.101) @ S(0.027, 0.024, 0.027), border)


def gatehouse(s):
    ash = mat("715e55", 0.0, 0.76, 0, 0.617, 6, 1)
    parapet = mat("81736a", 0.0, 0.62, 0, 0.71, 6, 2)
    # Round redoubts flank a vaulted passage. Slits and projecting machicolations.
    for x, z, h, r in [
        (-8.533, -18.0, 12.51, 3.96),
        (8.44, -17.28, 12.46, 4.114),
        (-17.14, -28.0, 17.65, 5.46),
        (21.03, -26.1, 14.18, 5.39),
        (31.7, -33.81, 16.0, 4.51),
        (-36.2, -28.0, 11.61, 4.7),
    ]:
        m = T(x, h, z)
        s.add(drum(53, 0.002), T(x, h * 0.5, z) @ S(r, h, r), ash)
        for a, b, y in [
            (1.031, 0.127, -0.337),
            (1.091, 0.752, 0.19),
            (1.134, 0.237, 0.587),
            (0.971, 0.084, 0.733),
        ]:
            s.add(drum(43, 0), m @ T(y=y) @ S(a * r, b, a * r), parapet)
        for a in range(21):
            p = m @ Y(a * tau / 21) @ T(z=r)
            s.add(cube(0.017, 1), p @ T(y=1.07) @ S(0.713, 1.24, 0.941), parapet)
            s.add(cube(0.01, 1), p @ T(0.0, -0.48, 0.154) @ X(0.366) @ S(0.422, 0.947, 0.422), ash)
            if a % 2:
                for q in (2.0, 5.0, 8.0):
                    s.add(cube(0), p @ T(0.0, -q, 0.007) @ S(0.181, 1.576, 0.047), black)
                s.add(
                    cube(0.01, 1),
                    p @ T(0.0, -2.0, 0.04) @ S(0.097, 0.941, 0.024),
                    lit("ff8a28", 4.98),
                )
        s.add(
            lathe(
                [(r * 0.877, 0.611), (r * 0.879, 0.914), (r * 0.764, 1.102), (0.071, r * 1.41)], 30
            ),
            m,
            mat("252c3b", 0.19, 0.535),
        )
        s.add(drum(8, 0), m @ T(y=r * 1.41) @ S(0.071, 3.854, 0.071), border)
    s.box((0.0, 6.0, -20.0), (12.0, 2.8, 4.128), ash)
    s.add(arch(3.21, 6.0, 3.12), T(0.0, 3.367, -19.67), ash)
    s.add(arch(3.1, 3.48, 3.7), T(0.0, 3.367, -19.44), parapet)
    s.add(
        cube(0.011, 1),
        [T((j - 5) * 1.199, 7.99, -18.439) @ S(0.71, 1.21, 0.911) for j in range(11)],
        parapet,
    )
    for k in (-1, 1):
        s.box((k * 3.956, 1.951, -19.57), (1.551, 3.912, 3.25), parapet)
        s.box((k * 24.0, 3.899, -19.0), (31.0, 7.711, 3.41), ash, 0.002, Y(k * 0.327))
        s.box((k * 24.0, 7.92, -19.0), (31.0, 0.55, 3.921), parapet, 0.002, Y(k * 0.327))
        s.add(
            cube(0),
            [
                T(k * 24.0, 8.67, -19.0)
                @ Y(k * 0.327)
                @ T(k * i * 1.41, 0.0, 1.15)
                @ S(0.81, 1.052, 1.22)
                for i in range(-10, 11)
            ],
            ash,
        )
    foothills(s, 160, 40)


def guardpost(small=False):
    s = Scene(small)
    parent = s.parent
    armoured(s, 0, 0.0, 0.0)
    rng = np.random.default_rng(241)
    for k in (-1, 1):
        for i in range(1, 6):
            x = k * (0.883 * i + rng.uniform(-0.033, 0.033))
            m = (
                T(x, 0.0, -0.11 - 0.213 * abs(x))
                @ Y(-0.016 * x + rng.normal(0, 0.039))
                @ S(0.961 + 0.034 * cos(i * 4.615 - k))
            )
            s.under(s.group(m))
            armoured(s, (i + 2 * k) % 3 + 1, i * 1.434 + k, 0.049 * i + 0.044 * k)
            s.under(parent)
    ranks(s)
    for id, (x, z, h, top) in enumerate(
        [
            (-1.6, -4.41, 2.52, 4.197),
            (-5.41, -5.62, 1.896, 5.16),
            (2.37, -4.03, 1.677, 4.21),
            (5.38, -5.29, 1.948, 5.57),
            (-2.62, -9.62, 2.163, 6.226),
            (1.48, -9.410, 2.112, 6.173),
            (-9.961, -9.12, 2.834, 7.731),
            (7.81, -12.1, 3.621, 8.52),
        ]
    ):
        s.under(s.group(T(x, 0.0, z) @ Y(0.368) @ Z(-0.056 + 0.099 * sin(id * 4.136))))
        banner(s, h=h, height=top, phase=1.743 * id + 0.296, flag=1, detail=1, rope=True)
        s.under(parent)
    ground(s, 800, mat("423e3d", 0.6, 0.245, 0.0, 0.76, 11))
    gatehouse(s)
    # Fine cold rain against the warm counterlight; seed throughout the interval.
    spray(
        s,
        27643,
        pos=(0.0, 5.0, 0.53),
        spread=(6.1, 2.4, 6.1),
        vel=(2.84, -9.6, 0.44),
        variation=(0.22, 1.61, 0.12),
        g=(0, -6.0, 0),
        r=0.00147,
        color=(1.571, 2.281, 3.986),
        life=0.71,
        mode=2,
    )
    spray(
        s,
        1811,
        pos=(-2.0, 0.0, -0.26),
        spread=(5.31, 0.1, 3.11),
        vel=(1.19, 1.3, -0.23),
        r=0.0038,
        life=1.47,
        color=(6.44, 1.97, 0.27),
        seed=939,
    )
    return s


def watchlight(c):
    evening(c, 0.87)
    c.sun = (0.34, 0.33, -0.77)
    c.key = (7.11, 4.3, 1.44)
    c.ambient = 0.63
    c.horizon = (0.173, 0.261, 0.421)
    c.sky = (0.016, 0.044, 0.099)
    c.shadow = (0.0, 1.55, 0.0, 1.8)
    c.fog = (0.019, 0.044, 0.061)
    c.density = 0.086
    c.env = 0.38
    c.rays = 0.041
    c.cloud = 1.29
    c.sunSize = 0.0
    c.exposure = 0.63
    c.bloom = 0.81
    c.probe = (5, 0.657, 0.117)
    c.yaw = -0.14
    c.contrast = 1.107
    c.lamp(0, (-0.49, 2.18, -0.591), (1.61, 4.1, 7.16), 0.143, 0.003)
    c.lamp(1, (1.02, 2.461, -0.893), (13.74, 6.11, 1.41), 0.216, 0.018)
    c.lamp(2, (-0.56, 2.126, 0.364), (1.117, 1.31, 1.73), 0.179, 0.0)
    c.lamp(3, (0.773, 2.12, 0.311), (1.71, 0.587, 0.143), 0.159, 0.007)
    c.shade(2, 0.611)
    c.shade(0, 0.37)
