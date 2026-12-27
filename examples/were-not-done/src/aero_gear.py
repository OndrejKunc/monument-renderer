"""Static loaded undercarriage, open pressure doors and stowed flight covers."""

from aero_skin import *
from aero_wing import plan
from aero_body import LOFT


@dataclass(frozen=True)
class Leg:
    sign: int
    x: float
    z: float
    r: float
    offset: float
    crown: float

    @property
    def axle(self):
        return DECK + 0.976 * self.r

    @property
    def top(self):
        return v([self.x - self.sign * 0.163, self.crown, self.z + 0.111])


LEGS = (
    Leg(-1, -3.381, -2.669, 0.557, 0.284, -0.921),
    Leg(1, 3.381, -2.669, 0.557, 0.284, -0.921),
    Leg(0, 0.0, 6.182, 0.372, 0.196, -1.23),
)


def tyre():
    # Circumferential high-pressure grooves, reinforced bead and two
    # raised shoulders. Keep the tread isolated from the wheel centre.
    cross = [
        (0.631, -0.291),
        (0.726, -0.322),
        (0.793, -0.334),
        (0.858, -0.327),
        (0.921, -0.307),
        (0.966, -0.274),
        (0.983, -0.242),
        (0.994, -0.217),
        (0.998, -0.191),
    ]
    for y in (-0.127, -0.043, 0.043, 0.127):
        cross.extend(
            [
                (1.0, y - 0.016),
                (1.0, y - 0.009),
                (0.984, y - 0.007),
                (0.971, y - 0.004),
                (0.971, y + 0.004),
                (0.984, y + 0.007),
                (1.0, y + 0.009),
                (1.0, y + 0.016),
            ]
        )
    cross += [(r, -y) for r, y in cross[8::-1]]
    cross.extend([(0.59, 0.247), (0.589, -0.247), (0.631, -0.291)])
    return lathe(cross, 103, smoothness=True)


def wheel_unit(s, leg, k, tread):
    x = leg.x + k * leg.offset
    m = T(x, leg.axle, leg.z) @ Z(-k * pi * 0.5) @ S(leg.r)
    s.add(tread, m, rubber)
    for i, rr in enumerate((0.646, 0.733, 0.846)):
        s.add(rim(0.009, 89, 6), m @ T(0.0, (0.297, 0.318, 0.328)[i]) @ S(rr), rubber)
    s.add(drum(70, 0.027), m @ S(0.61, 0.571, 0.61), graphite)
    s.add(wheel(0.739, 68), m @ T(0.0, 0.204) @ S(0.636, 0.194, 0.636), brushed)
    s.add(rim(0.041, 73, 9), m @ T(0.0, 0.289) @ S(0.606), nickel)
    s.add(drum(72, 0.028), m @ T(0.0, 0.26) @ S(0.516, 0.043, 0.516), seal)
    # Brake ventilation slots and a separate, bolted split wheel rim.
    m0 = m @ polar(16, 0.407, 0.274)
    s.add(cube(0.17, 1), m0 @ S(0.066, 0.043, 0.157), titanium)
    s.add(wheel(0.71, 68), m @ T(0.0, 0.274) @ S(0.368, 0.046, 0.368), titanium)
    s.add(drum(46, 0.027), m @ T(0.0, 0.289) @ S(0.233, 0.133, 0.233), brushed)
    s.add(drum(40, 0.066), m @ T(0.0, 0.354) @ S(0.157, 0.071, 0.157), graphite)
    s.add(drum(6, 0.029), m @ T(0.0, 0.383) @ S(0.11, 0.061, 0.11), nickel)
    ringbolts(s, m @ T(0.0, 0.309) @ X(-pi / 2.0), 0.559, 19, 0.027, graphite)
    ringbolts(s, m @ T(0.0, 0.312) @ X(-pi / 2.0), 0.309, 9, 0.036, nickel)
    s.add(drum(40, 0.037), m @ T(0.0, -0.296) @ S(0.443, 0.124, 0.443), heatsteel)
    s.add(drum(40, 0.03), m @ T(0.0, -0.364) @ S(0.312, 0.073, 0.312), titanium)
    # Parking restraint. The cable joins the fore and aft chocks without
    # lifting either wedge off the floor.
    if leg.sign:
        for j in (-1, 1):
            q = T(x, DECK + 0.001, leg.z + j * 0.359) @ Y(j * pi / 2.0)
            wedge = solid([(-0.083, 0.0), (0.103, 0.0), (0.103, 0.046), (-0.081, 0.146)], 0.271)
            s.add(wedge, q, yellow)
            s.add(cube(0.013), q @ T(-0.061, 0.013, 0.0) @ S(0.024, 0.022, 0.284), graphite)
        a = x + 0.154 * k
        s.pipe(
            [
                (a, DECK + 0.029, leg.z - 0.414),
                (a + 0.076 * k, DECK + 0.011, leg.z - 0.384),
                (a + 0.171 * k, DECK + 0.009, leg.z - 0.213),
                (a + 0.193 * k, DECK + 0.009, leg.z + 0.084),
                (a + 0.117 * k, DECK + 0.011, leg.z + 0.369),
                (a, DECK + 0.031, leg.z + 0.417),
            ],
            0.0073,
            orange,
            8,
        )


def oleo(s, leg):
    x, z, y = leg.x, leg.z, leg.axle
    root = leg.top
    joint = v([x, y + 0.09, z])
    d = root - joint
    r = 0.107 if leg.sign else 0.084
    for start, end, radius, paint in [
        (-0.097, 1.04, 0.884, titanium),
        (-0.033, 0.237, 1.321, graphite),
        (0.211, 0.471, 0.997, polish),
        (0.413, 0.961, 1.271, brushed),
        (0.774, 1.037, 1.428, steelblue),
    ]:
        s.link(joint + d * start, joint + d * end, radius * r, paint, n=36)
    for h in (0.071, 0.197, 0.409, 0.47, 0.697, 0.737, 0.791, 0.914):
        s.link(joint + d * h, joint + d * (h + 0.023), 1.479 * r, nickel, n=28)
    s.cyl((x, y, z), r * 1.231, leg.offset * 2.761, graphite, Z(pi / 2), n=38)
    s.cyl((x, y, z), r * 1.071, leg.offset * 3.114, brushed, Z(pi / 2), n=32)
    # Torque links oppose steering loads, with a working hinge where the
    # polished piston enters the oleo cylinder.
    a = joint + d * 0.117
    b = joint + d * 0.52
    a[2] += 0.097
    b[2] += 0.14
    knee = 0.5 * (a + b) + v([0.0, 0.0, 0.216])
    for k in (-1, 1):
        for p, q in ((a, knee), (b, knee)):
            s.beam(
                p + v([0.071 * k, 0.0, -0.077]),
                q + v([0.054 * k, 0.0, 0.0]),
                0.043,
                0.063,
                titanium,
            )
    for p in (a, knee, b):
        s.cyl(p, 0.048, 0.207, steelblue, Z(pi * 0.5), n=18)
        for k in (-1, 1):
            s.cyl(p + v([k * 0.107, 0.0, 0.0]), 0.039, 0.021, nickel, Z(pi * 0.5), n=6)
    if leg.sign:
        k = leg.sign
        anchor = root + v([-0.947 * k, -0.087, -0.817])
        cb = joint + 0.237 * d
        knee2 = mix(anchor, cb, 0.551) + v([0.019 * k, 0.041, 0.117])
        for a, b in ((anchor, knee2), (knee2, cb)):
            s.link(a, b, 0.071, brushed, 24)
            s.link(mix(a, b, 0.117), mix(a, b, 0.804), 0.0761, graphite, 18)
        for p in (anchor, knee2, cb):
            s.cyl(p, 0.097, 0.241, titanium, X(pi * 0.5), n=16)
            s.cyl(p + v([0.0, 0.0, 0.116]), 0.077, 0.031, graphite, X(pi * 0.5), n=12)
        upper = root + v([-0.673 * k, 0.0, 0.966])
        lower = joint + d * 0.421
        s.link(upper, lower, 0.071, nickel, 22)
        s.link(mix(upper, lower, 0.23), mix(upper, lower, 0.871), 0.0827, steelblue, 18)
        s.link(upper, mix(upper, lower, 0.217), 0.119, graphite, 18)
    else:
        s.link(root + v([0.0, 0.0, -0.713]), joint + d * 0.366, 0.076, steelblue, 22)
        for k in (-1, 1):
            p = T(k * 0.117, -2.074, 6.269) @ X(pi * 0.5)
            s.add(drum(36, 0.049), p @ S(0.099, 0.176, 0.099), graphite)
            s.add(wheel(0.741, 36), p @ T(0.0, 0.09) @ S(0.093, 0.024, 0.093), titanium)
            s.add(drum(36, 0.027), p @ T(0.0, 0.091) @ S(0.071, 0.011, 0.071), flood)
    for k in (-1, 1):
        hose(
            s,
            [
                root + v([k * 0.113, 0.0, -0.034]),
                root + v([k * 0.162, -0.317, -0.194]),
                joint + d * 0.473 + v([k * 0.154, 0.017, -0.221]),
                joint + d * 0.287 + v([k * 0.116, -0.047, -0.21]),
                joint + v([k * 0.091, 0.137, -0.199]),
                joint + v([k * 0.087, 0.028, -0.081]),
            ],
            0.017,
            seal,
            nickel,
            10,
        )
        hose(
            s,
            [
                root + v([k * 0.077, 0.0, 0.0]),
                joint + d * 0.68 + v([k * 0.146, 0.0, -0.031]),
                joint + d * 0.341 + v([k * 0.119, 0.0, -0.027]),
                joint + v([k * 0.101, 0.091, -0.141]),
                joint + v([k * 0.087, 0.0, -0.106]),
            ],
            0.006,
            brassy,
            nickel,
            8,
        )


def hinge_panel(s, pose, h, w):
    # A shallow, boxed door with a stiffened interior. The hinge along y=0
    # is the load-bearing edge, the exposed lower corners have a chamfer.
    poly = [
        (-w * 0.5, 0.0),
        (w * 0.5, 0.0),
        (w * 0.5, -0.583 * h),
        (0.389 * w, -h),
        (-0.397 * w, -h),
        (-w * 0.5, -0.79 * h),
    ]
    s.add(solid(poly, 0.043), pose, steelblue)
    outer = solid([(x * 0.977, y * 0.967) for x, y in poly], 0.018)
    outer.data[:, 6:8] = outer.data[:, :2]
    s.add(outer, pose @ T(0.0, -0.007, 0.03), belly)
    s.add(outer, pose @ T(0.0, -0.007, -0.03), titanium)
    for i in range(5):
        u = (i - 2) * 0.178 * w
        s.add(cube(0.071, 1), pose @ T(u, -0.511 * h, -0.049) @ S(0.023, h * 0.789, 0.014), brushed)
        for y in (-0.117, -0.794):
            screw(s, pose @ T(u, h * y, 0.041), 0.0093, nickel, 10)
    s.add(drum(18, 0.031), pose @ Z(pi * 0.5) @ S(0.043, 0.931 * w, 0.043), titanium)


def doors(s, leg, flight):
    z = leg.z
    if leg.sign:
        k = leg.sign
        xx = abs(leg.x) - 0.226

        def under(x0, z0, b=0.0):
            return plan(xx + x0, z + z0, k, -1.0, b)

        x0 = 1.613
        w = 1.879
    else:

        def under(x0, z0, b=0.0):
            station = z + z0
            width, sill, hi, lo, p = np.moveaxis(LOFT(station), -1, 0)
            h = sill - (sill - lo) * np.maximum(
                0.0001, 1.0 - (np.abs(x0) / width) ** (2.0 / p)
            ) ** (0.5 * p)
            return np.stack(np.broadcast_arrays(x0, h - b, station), axis=-1)

        x0 = 1.094
        w = 1.577
    u, w0 = oval(0.083, 0.073, 16, 19)
    for f, b, coat in [
        (1.0, 0.017, titanium),
        (0.981, 0.023, seal),
        (0.936, 0.029, belly if flight else graphite),
    ]:
        p = under(u * x0 * f, w0 * w * f, b)
        s.add(patch(p, u * x0, w0 * w), I, coat)
    if flight:
        path = under(0.0, np.linspace(-0.481 * w, 0.481 * w, 41), 0.033)
        s.pipe(path, 0.0093, seal, 7)
        return
    if leg.sign:
        k = leg.sign
        p = under(0.469 * x0, 0.0, 0.019)
        pose = T(p) @ Z(k * 0.219) @ Y(k * pi * 0.5)
        hinge_panel(s, pose, 0.761, w * 0.937)
        s.link(under(0.14 * x0, 0.066, 0.013), p + v([0.116 * k, -0.523, 0.0]), 0.039, brushed, 14)
    else:
        for k in (-1, 1):
            p = under(0.457 * x0 * k, 0.0, 0.021)
            pose = T(p) @ Z(k * 0.317) @ Y(k * pi * 0.5)
            hinge_panel(s, pose, 0.569, w * 0.907)
            s.link(
                under(0.274 * x0 * k, 0.011, 0.033),
                p + v([0.124 * k, -0.403, 0.0]),
                0.0234,
                brushed,
                14,
            )


def gear(s, flight):
    profile = tyre() if not flight else None
    for leg in LEGS:
        doors(s, leg, flight)
        if flight:
            continue
        oleo(s, leg)
        for k in (-1, 1):
            wheel_unit(s, leg, k, profile)
