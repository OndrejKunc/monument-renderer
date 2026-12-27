"""Bell exits and attachment references are in the local shuttle frame.

The exit points, axis vectors and radii below generate the visible metal. A
flight rig may consume these exact datums for exhaust and reflected light.
Forward is +Z, exhaust runs toward -Z, the vehicle floor is on the -Y side.
"""

from aero_skin import *
from aero_body import point, LOFT, Z0


@dataclass(frozen=True, eq=False)
class Nozzle:
    name: str
    center: np.ndarray
    axis: np.ndarray
    radius: float
    rim: float
    main: bool
    length: float

    @property
    def pose(self):
        # The local Y axis of a turned part follows the exhaust.
        return frame3(self.center, self.axis) @ X(pi / 2.0)


NOZZLES = (
    Nozzle(
        "port",
        v([0.818, -0.433, -9.558]),
        unit(v([0.031, -0.036, -1.0])),
        0.638,
        0.689,
        True,
        1.347,
    ),
    Nozzle(
        "starboard",
        v([-0.818, -0.433, -9.558]),
        unit(v([-0.031, -0.036, -1.0])),
        0.638,
        0.689,
        True,
        1.347,
    ),
    Nozzle(
        "dorsal", v([0.0, 0.918, -9.527]), unit(v([0.0, 0.049, -1.0])), 0.636, 0.683, True, 1.316
    ),
    Nozzle(
        "port orbital",
        v([1.826, 0.881, -9.167]),
        unit(v([0.103, 0.064, -1.0])),
        0.291,
        0.328,
        False,
        0.719,
    ),
    Nozzle(
        "starboard orbital",
        v([-1.826, 0.881, -9.167]),
        unit(v([-0.103, 0.064, -1.0])),
        0.291,
        0.328,
        False,
        0.719,
    ),
)


@dataclass(frozen=True, eq=False)
class Hardpoint:
    center: np.ndarray
    axis: np.ndarray
    radius: float


AFT_HARDPOINTS = tuple(
    Hardpoint(v([x, y, -8.337]), v([0.0, 0.0, -1.0]), 0.107)
    for x, y in [(-1.616, -0.589), (1.616, -0.589), (-0.855, 1.519), (0.855, 1.519)]
)


def lower_point(x, z):
    width, base, hi, lo, p = LOFT(z)
    y = base - (base - lo) * (1.0 - (abs(x) / width) ** (2.0 / p)) ** (0.5 * p)
    return Hardpoint(v([x, y - 0.047, z]), v([0.0, -1.0, 0.0]), 0.107)


BELLY_HARDPOINTS = (
    lower_point(0.0, 4.217),
    lower_point(-1.137, -4.571),
    lower_point(1.137, -4.571),
)


def pads(s):
    for pad in AFT_HARDPOINTS + BELLY_HARDPOINTS:
        b = frame3(pad.center, pad.axis)
        m = b @ X(pi / 2)
        s.add(drum(40, 0.066), m @ T(0.0, -0.084) @ S(0.142, 0.147, 0.142), graphite)
        s.add(drum(40, 0.033), m @ T(0.0, -0.016) @ S(0.121, 0.029, 0.121), titanium)
        s.add(wheel(0.653, 44), m @ T(0.0, -0.005) @ S(pad.radius, 0.01, pad.radius), heatsteel)
        s.add(drum(36, 0.027), m @ T(0.0, -0.0047) @ S(0.071, 0.0063, 0.071), seal)
        ringbolts(s, b @ T(0.0, 0.0, -0.0017), 0.088, 8, 0.0076, nickel)


def bell_curve(z):
    # z=0 throat, z=1 exit. The local tangent flattens toward the lip.
    return 0.393 + 0.607 * (1.0 - (1.0 - np.clip(z, 0.0, 1.0)) ** 1.49)


def bell_assembly(s, nozzle):
    m = nozzle.pose
    d = nozzle.length
    r = nozzle.radius
    outer = nozzle.rim
    h = 0.744 * d
    u = np.linspace(0.0, 1.0, 41)
    ir = r * bell_curve(u)
    hw = (outer - r) * (0.79 - 0.21 * u)
    y = (u - 1.0) * h
    rows = np.column_stack([ir + hw, y])
    shell = lathe(rows, 147, smoothness=True)
    wall = lathe(np.column_stack([ir, y])[::-1], 147, smoothness=True)
    s.add(shell, m, bell, extra=(h, r, 1.0, 0.0))
    s.add(wall, m, liner, extra=(h, r, -1.0, 0.0))
    # The thrust chamber continues past the throat. A cooled lip and
    # a stepped throat catch a little side light through the nozzle.
    insulator = metal("0a0c12", 0.832, 0.047)
    depth = 0.917 * d
    throat = lathe(
        [
            (ir[0] * 1.031, -h + 0.003),
            (ir[0], -h - 0.017 * r),
            (ir[0] * 0.936, -h - 0.049 * r),
            (ir[0] * 0.89, -h - 0.071 * r),
            (ir[0] * 0.871, -depth),
        ],
        89,
        smoothness=True,
    )
    s.add(throat, m, insulator)
    s.add(rim(0.017, 93, 7), m @ T(0.0, -h - 0.021 * r) @ S(ir[0] * 0.983), heatsteel)
    s.add(drum(76, 0.017), m @ T(0.0, -depth) @ S(ir[0] + hw[0], 0.017, ir[0] + hw[0]), insulator)
    # The mouth is measured on its outside face at local y=0. The bore
    # never narrows past the declared radius at that final plane.
    rolled = lathe(
        [
            (outer * 0.984, -0.093 * r),
            (outer, -0.073 * r),
            (outer, -0.017 * r),
            (outer - 0.016 * r, 0.0),
            (r, 0.0),
            (r, -0.074 * r),
            (outer * 0.984, -0.093 * r),
        ],
        148,
    )
    s.add(rolled, m, heatsteel)
    s.add(wheel(0.987, 144), m @ T(0.0, -0.0011) @ S(outer * 0.956, 0.00217, outer * 0.956), copper)
    for i, f in enumerate((0.061, 0.188, 0.351, 0.494, 0.636, 0.758, 0.867, 0.958)):
        rr = float(r * bell_curve(f) + (outer - r) * (0.79 - 0.21 * f))
        y0 = h * (f - 1.0)
        s.add(rim(0.0148, 114, 8), m @ T(0.0, y0) @ S(rr), brushed if i % 3 else copper)
        s.add(
            wheel(0.977, 112),
            m @ T(0.0, y0 - 0.0191 * r) @ S(rr + 0.004, 0.0211 * r, rr + 0.004),
            heatsteel,
        )
    # Regenerative coolant channels and four separate feed manifolds.
    u = np.linspace(0.091, 0.942, 25)
    curve = bell_curve(u) * r + (outer - r) * (0.791 - 0.211 * u)
    pts = np.stack((curve, (u - 1.0) * h, u * curve * 0.064), axis=-1)
    ribs = ribbon(pts, r * 0.0067, 5)
    count = 86 if nozzle.main else 42
    s.add(ribs, m @ polar(count, 0.0), titanium)
    for i in range(4):
        b = m @ Y(i * pi * 0.5 + 0.214)
        x = lambda t: r * bell_curve(t) + (outer - r) * (0.797 - 0.211 * t) + r * 0.041
        c0 = np.linspace(0.167, 0.945, 19)
        p0 = np.stack([x(c0), (c0 - 1.0) * h, 0.043 * c0 * r], axis=-1)
        p1 = join(ribbon(p0, r * 0.0194, 10), ribbon(p0 + v([0.0, 0.0, 0.057 * r]), r * 0.013, 8))
        s.add(p1, b, brassy if i % 2 else brushed)
        s.add(
            drum(12, 0.027),
            b @ T(x(0.938), -0.059 * h, 0.056 * r) @ S(0.037 * r, 0.113 * r, 0.037 * r),
            graphite,
        )
    # Insulated throat, main gimbal and the aft retaining plate.
    for a, b, coat in [
        (0.0, 0.937, steelblue),
        (0.071, 0.936, titanium),
        (0.136, 0.783, silverfoil),
        (0.214, 0.646, graphite),
        (0.247, 0.538, brushed),
        (0.307, 0.447, heatsteel),
    ]:
        rr = b * r
        depth = 0.077 * d
        ring = drum(84, 0.031) if a < 0.07 else wheel(min(0.913, r * 0.407 / rr), 84)
        s.add(ring, m @ T(0.0, d * (a - 0.984)) @ S(rr, depth, rr), coat)
    ringbolts(
        s,
        m @ T(0.0, -0.874 * d) @ X(-pi / 2.0),
        r * 0.839,
        24 if nozzle.main else 12,
        0.029 * r,
        nickel,
    )
    for j in range(8):
        b = m @ Y((j + 0.5) * pi * 0.25)
        a = v([0.813 * r, -d * 0.877, 0.0])
        end = v([0.66 * r, -d * 0.523, 0.119 * r])
        delta = end - a
        s.add(drum(14, 0.027), b @ bar(a, a + delta * 0.826, 0.042 * r), titanium)
        s.add(drum(14, 0.021), b @ bar(a + 0.821 * delta, end, 0.029 * r), polish)
        s.add(ball(12, 7), b @ T(end) @ S(0.051 * r), steelblue)
        s.add(
            drum(12, 0.037), b @ T(a) @ X(pi / 2.0) @ S(0.077 * r, 0.149 * r, 0.077 * r), graphite
        )


def shoulder(s, k):
    # Conformal orbital manoeuvring pack. A sliced oval section meets
    # the aft frame flat and feathers into the shuttle shoulder at the nose.
    sec = np.array(
        [
            [-8.466, 1.743, 0.831, 0.484, 0.527],
            [-8.144, 1.783, 0.826, 0.571, 0.639],
            [-7.717, 1.821, 0.837, 0.594, 0.697],
            [-7.061, 1.862, 0.887, 0.531, 0.668],
            [-6.411, 1.871, 0.876, 0.411, 0.557],
            [-5.964, 1.858, 0.829, 0.337, 0.451],
            [-5.581, 1.762, 0.741, 0.214, 0.313],
            [-5.329, 1.707, 0.686, 0.093, 0.198],
        ]
    )
    form = PchipInterpolator(sec[:, 0], sec[:, 1:])

    def skin(z, a, depth=0.0):
        x, y, w, h = np.moveaxis(form(z), -1, 0)
        return np.stack(
            np.broadcast_arrays(k * (x + (w + depth) * np.sin(a)), y + (h + depth) * np.cos(a), z),
            axis=-1,
        )

    z = np.linspace(-8.466, -5.329, 103)[None, :]
    for start, end, coat in [(0.0, 1.937, cowl), (1.937, 4.63, belly), (4.63, tau, cowl)]:
        a = np.linspace(start, end, 33)[:, None]
        s.add(patch(skin(z, a), z, a * 0.563), I, coat)
    a = np.linspace(0.0, tau, 104)
    for t, col, r in [
        (-8.441, steelblue, 0.037),
        (-8.347, graphite, 0.017),
        (-7.267, seal, 0.009),
        (-6.631, titanium, 0.0071),
    ]:
        s.pipe(skin(t, a, 0.0047), r, col, 7)
    rear = skin(-8.466, a[:-1])[:, :2]
    s.add(solid(rear, 0.036), T(0.0, 0.0, -8.448), heatsteel)
    for center, shift in [(-7.93, 1.345), (-7.48, 0.614)]:
        u, w = oval(0.176, 0.214, 9, 13)
        for width, height, depth, coat in [
            (0.413, 0.74, 0.012, graphite),
            (0.386, 0.694, 0.0193, shingle),
        ]:
            z = center + u * width
            a = shift + w * height
            s.add(patch(skin(z, a, depth), z, a * 0.638), I, coat)
        for j in (-1, 1):
            for i in (-1, 1):
                z = center + j * 0.084
                a = shift + i * 0.147
                p = skin(z, a, 0.023)
                n = unit(skin(z, a, 0.034) - p)
                pose = frame3(p, n, (0.0, 0.0, 1.0))
                s.add(drum(24, 0.07), pose @ X(pi / 2) @ S(0.071, 0.029, 0.071), edgecap)
                s.add(
                    wheel(0.793, 24),
                    pose @ T(0.0, 0.0, 0.019) @ X(pi / 2) @ S(0.059, 0.017, 0.059),
                    brushed,
                )
                s.add(
                    drum(20, 0.0),
                    pose @ T(0.0, 0.0, 0.017) @ X(pi / 2) @ S(0.049, 0.0031, 0.049),
                    shadow,
                )
    # Anti-collision light embedded in the upper frame.
    a = 1.117
    p = skin(-8.281, a, 0.016)
    s.add(ball(22, 12), T(p) @ S(0.087, 0.073, 0.114), graphite)
    s.add(ball(20, 12), T(skin(-8.302, a, 0.061)) @ S(0.057, 0.041, 0.087), running)


def aft(s):
    # Sealed structure, thermal blanket modules and instrument conduits.
    for z, b, paint in [(-8.216, 0.024, brushed), (-8.246, 0.0113, heatsteel)]:
        p = point(Z0, np.linspace(0.0, tau, 169), -0.039)
        p[:, 2] = z
        s.pipe(p, b, paint, 9)
    for k in (-1, 1):
        m = T(k * 1.173, 0.628, -8.223)
        p = [(-0.304, -0.271), (0.371, -0.361), (0.392, 0.427), (-0.183, 0.393), (-0.387, 0.093)]
        s.add(solid([(k * x, y) for x, y in p], 0.044), m, silverfoil)
        for i in range(3):
            s.add(
                cube(0.017),
                m
                @ T(0.064 * k, -0.284 + i * 0.313, -0.029)
                @ Z(-k * 0.063)
                @ S(0.59, 0.031, 0.023),
                brushed,
            )
        p = T(k * 1.161, -0.962, -8.221)
        s.add(cube(0.064), p @ S(0.414, 0.289, 0.067), foil)
        hose(
            s,
            [
                (1.187 * k, 0.919, -8.317),
                (1.119 * k, 0.66, -8.441),
                (1.318 * k, 0.343, -8.479),
                (1.415 * k, 0.264, -8.396),
                (1.488 * k, 0.193, -8.24),
            ],
            0.029,
            heatsteel,
        )
        hose(
            s,
            [
                (1.449 * k, 0.776, -8.216),
                (1.287 * k, 0.529, -8.348),
                (1.414 * k, 0.341, -8.411),
                (1.617 * k, 0.199, -8.394),
                (1.721 * k, 0.219, -8.329),
                (1.75 * k, 0.224, -8.219),
            ],
            0.0191,
            brushed,
        )
        for j in range(3):
            s.box((k * 1.193, 0.616 + j * 0.077, -8.289), (0.129, 0.034, 0.087), graphite, 0.031)
    # The body flap shades the regeneratively cooled bells on re-entry.
    span = np.array([[-1.371, -0.427], [-1.159, 0.591], [1.159, 0.591], [1.371, -0.427]])
    plate = solid(span, 0.121)
    s.add(plate, T(0.0, -1.349, -8.572) @ X(pi * 0.5 - 0.057), carbon)
    for i in range(7):
        x = (i - 3) * 0.341
        s.box((x, -1.272, -8.551), (0.031, 0.063, 0.906), titanium, 0.021, X(-0.057))
    for k in (-1, 1):
        s.link((k * 1.154, -1.167, -8.161), (k * 0.717, -1.256, -8.857), 0.046, graphite, 14)


def propulsion(s):
    aft(s)
    for k in (-1, 1):
        shoulder(s, k)
    for nozzle in NOZZLES:
        bell_assembly(s, nozzle)
    pads(s)
