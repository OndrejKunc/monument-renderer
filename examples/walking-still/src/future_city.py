"""The second city. The same dark shape from the phone rests beyond the canal.

A high grassy promontory melts into a porcelain footbridge. Several levels
of water traffic, electric trains and slow buoyant freighters use the valley
under the pedestrian path. Nothing in the city faces the camera by design.
"""

from functools import lru_cache
from math import atan2, cos, sin, pi, tau

import numpy as np
from monument.geometry import ball, cube, join, lathe, mat, ribbon, solid, surface
from monument.space import I, T, S, X, Y, Z, bar, series, unit, v
from future import STATIONS
from future_works import (
    BLACK,
    BRASS,
    CARBON,
    CERAMIC,
    EDGE,
    HONEY,
    ICE,
    LUMEN,
    NICKEL,
    SLATE,
    WHITE,
    Parts,
    box,
    detail,
    gasket,
    hill,
    hoop_xy,
    install,
    stick,
    sweep,
    xyz,
)
from future_spires import NIGHT, SEA, districts

BASIN = mat("226279", 0.418, 0.194, 0.0, 0.0, 325)
SOIL = mat("99804d", 0.04, 0.753, 0.0, 0.0, 326)
STALK = mat("bf983e", 0.041, 0.72, 0.0, 0.038, 327)
BLADE = mat("647221", 0.065, 0.577, 0.0, 0.036, 327)
ENAMEL = mat("ba4e1f", 0.416, 0.217, 0.0, 0.081, 321)
INSET = mat("394b51", 0.811, 0.181, 0.0, 0.14, 328)
ROAD = mat("868788", 0.484, 0.36, 0.0, 0.114, 329)
BEACON = mat("ff6a1e", 0.063, 0.212, 7.31, 0.0, 332)
PLUME = mat("73d6f1", 0.138, 0.216, 6.93, 0.0, 332)
GLAZE = mat("345361", 0.688, 0.163, 0.0, 0.038, 328)
MEADOW = mat("92794e", 0.037, 0.792, 0.0, 0.077, 326, 0.3)
BANNER = mat("c54821", 0.107, 0.513, 0.0, 0.0, 354)
NIGHT_BLUE = mat("17364b", 0.107, 0.513, 0.0, 0.0, 354)
PEARL = mat("eee1cb", 0.107, 0.513, 0.0, 0.0, 354)
MILL = mat("9c6959", 0.047, 0.483, 0.0, 0.0, 356)


def basin(s, distant=False):
    # The foreground retains enough tessellation for the travelling swell
    # to show up on the horizon of the water as well as in reflections.
    u = np.linspace(-1.0, 1.0, 54 if distant else 172)
    d = 117.0 * u + 381.0 * u**5
    x, z = np.meshgrid(17.0 + d, -54.0 + d)
    s.add(surface(x, np.full_like(x, SEA), z, flip=True), I, BASIN)
    # A softly rolling, unoccupied range beyond the shipping lane.
    along = np.linspace(-161.0, 161.0, 151)[None, :]
    u = np.linspace(0.0, 1.0, 42)[:, None]
    y = -41.0 + (hill(along / 134.0 + 0.047) - 0.13) * 157.0 * np.exp(-(((u - 0.58) * 3.91) ** 2))
    s.add(surface(237.0 + u * 91.0 + along * 0.49, y, -167.0 + along), I, MEADOW)


def shoulder(x, z):
    # Tangent to the footpath at the crown. The headland falls away more
    # steeply on the city side to expose the promenade emerging from it.
    edge = np.maximum(0.0, (np.abs(z) - 1.21)) * np.maximum(0.317, 0.819 + 0.091 * x)
    rise = (
        0.44 * np.sin(x * 0.81 + z * 0.93)
        + 0.32 * np.sin(z * 1.13 - 0.36 * x)
        + 0.127 * np.sin(3.1 * x + 1.6 * z)
    )
    front = np.maximum(0.0, x - 3.717 + 0.376 * np.sin(z * 2.7))
    return (
        -0.021
        - 0.093 * edge * edge
        + (0.043 + 0.226 * rise) * np.clip(edge, 0.0, 1.0)
        - 0.116 * front**2 * (1.0 + 0.147 * np.cos(z * 2.0))
        - 0.023 * np.maximum(0.0, -x - 1.6) ** 2
    )


def grass(s, rng, low):
    x, z = np.meshgrid(np.linspace(-21.0, 12.0, 147), np.linspace(-17.0, 17.0, 127))
    y = shoulder(x, z)
    s.add(surface(x, y, z, flip=True), I, SOIL)
    # A migrating band of seed heads. Adjacent blades share a gust field but
    # have a different natural bend and length. All the blades are solid leaves.
    count = 5300 if low else 18400
    x, z = rng.uniform((-7.56, -6.13), (8.76, 5.34), (count, 2)).T
    h = shoulder(x, z)
    keep = (h > -3.2) & (np.abs(z) > 0.613 + 0.123 * np.sin(2.6 * x + z)) & (x < 6.61)
    x, z, h = x[keep], z[keep], h[keep]
    bloom = np.sin(x * 0.744 + z * 0.716) + 0.6 * np.cos(x * 1.811 - z * 2.234)
    size = rng.uniform(0.117, 0.257, x.shape) * (0.81 + 0.37 * bloom)
    size *= np.clip((np.abs(z) - 0.436) * 1.21, 0.19, 1.17)
    m = series(xyz(x, h - 0.017, z), xyz(size, size, size), rng.uniform(0.0, tau, size.shape))
    blade = surface(
        v([[-0.047, 0.047], [-0.046, 0.046], [0.054, 0.091], [0.211, 0.22]]),
        v([[0.0], [0.364], [0.736], [1.01]]),
        v([[0.0], [0.11], [0.234], [0.22]]),
    )
    detail(blade, np.repeat([0.213, 0.53, 0.82, 1.0], 2))
    tints = v([STALK, BLADE, mat("dae087", 0.06, 0.52, 0.0, 0.142, 327)])
    palm = tints[rng.choice(3, len(x), p=[0.43, 0.48, 0.09])]
    s.add(blade, m, palm)
    # Sparse seed plumes, tapered to a point.
    spike = lathe([(0.0, 0.86), (0.023, 0.99), (0.025, 1.184), (0.0, 1.277)], n=4)
    tuft = join(spike, blade)
    s.add(tuft, m[::7] @ S(1.37), STALK)


def abutment(s, origin, back):
    # The two piers are made from the same casting. The broad upper shelf
    # carries ceremonial paving. The narrow toe receives the first lock.
    with s.scope(T(origin, 0.0, 0.0) @ Y(pi if back else 0.0)):
        s.box((-10.1, -0.239, 0.0), (19.8, 0.478, 2.448), ROAD, 0.006)
        # A tapered lip sits flush with the walking surface. The staggered
        # jaws below it are the sockets that receive the final bridge leaf.
        lip = [
            (-0.416, -0.279),
            (-0.316, -0.273),
            (-0.113, -0.139),
            (0.0, -0.106),
            (0.0, -0.031),
            (-0.047, 0.0),
            (-0.416, 0.0),
        ]
        s.add(solid(lip, 1.937), I, NICKEL)
        s.box((-0.033, -0.043, 0.0), (0.081, 0.069, 1.921), EDGE, 0.076)
        s.box((-0.034, -0.043, 0.0), (0.097, 0.024, 1.331), ICE, 0.061)
        for z in np.linspace(-0.787, 0.787, 9):
            s.beam((-0.536, -0.577, z), (-0.083, -0.113, z), 0.096, 0.089, CERAMIC)
            s.beam((-0.479, -0.594, z), (-0.041, -0.176, z), 0.031, 0.057, BRASS)
            s.box((-0.059, -0.181, z), (0.136, 0.117, 0.137), SLATE, 0.073)
            s.cyl((0.011, -0.18, z), 0.037, 0.026, EDGE, Z(0.5 * pi), 11, 0.0)
            s.cyl((0.026, -0.18, z), 0.021, 0.014, CARBON, Z(0.5 * pi), 7, 0.0)
        s.box((-1.279, -0.72, 0.0), (2.479, 0.647, 1.547), SLATE, 0.073)
        for k in (-1.0, 1.0):
            s.box((-10.171, -0.126, k * 1.227), (19.643, 0.246, 0.096), WHITE, 0.012)
            s.box((-10.146, -0.071, k * 1.284), (19.61, 0.043, 0.02), LUMEN, 0.0)
            s.box((-10.171, -0.206, k * 1.29), (19.63, 0.027, 0.031), BRASS, 0.0)
            s.box((-10.197, -0.391, k * 1.118), (19.591, 0.271, 0.327), CERAMIC, 0.012)
            s.box((-10.307, -0.57, k * 0.957), (19.386, 0.173, 0.283), EDGE, 0.012)
            s.box((-10.143, 0.0011, k * 0.764), (19.628, 0.004, 0.032), BRASS, 0.0)
            s.box((-10.143, 0.0012, k * 0.817), (19.628, 0.004, 0.0067), SLATE, 0.0)
            s.beam((-4.0, -3.191, k * 0.396), (-0.663, -0.442, k * 0.664), 0.399, 0.323, WHITE)
            s.beam((-4.223, -2.716, k * 0.493), (-1.116, -0.384, k * 0.686), 0.153, 0.187, BRASS)
        for x in np.arange(-0.426, -19.87, -0.69):
            s.box((x, 0.002, 0.0), (0.007, 0.005, 2.287), SLATE, 0.0)
            for k in (-1.0, 1.0):
                s.box((x - 0.11, -0.147, k * 1.292), (0.148, 0.023, 0.009), INSET, 0.0)
        s.cyl((-4.93, -34.0, 0.0), 1.143, 66.61, SLATE, n=17)
        s.cyl((-4.93, -0.741, 0.0), 1.823, 0.39, NICKEL, n=31)
        mech = lathe(
            [
                (1.327, -68.0),
                (1.176, -43.0),
                (1.213, -9.0),
                (1.394, -5.7),
                (1.83, -3.74),
                (2.527, -2.575),
                (2.66, -1.697),
                (2.14, -0.92),
            ],
            n=32,
            flutes=8,
            ripple=0.071,
        )
        s.add(mech, T(-4.93), WHITE)
        for j in range(8):
            theta = j * tau / 8.0
            s.box(
                (-4.93 + 1.32 * cos(theta), -26.3, 1.32 * sin(theta)),
                (0.18, 44.0, 0.182),
                BRASS,
                0.0,
            )
        for y in (-7.19, -10.37, -17.48, -32.0, -61.0):
            s.cyl((-4.93, y, 0.0), 1.54, 0.38, SLATE, n=24, b=0.0)
            s.cyl((-4.93, y + 0.184, 0.0), 1.59, 0.079, HONEY, n=24, b=0.0)


@lru_cache(None)
def carriage(lead):
    m = Parts()
    m.set(CARBON, box((0.0, 0.191, 0.0), (2.27, 0.557, 7.171), 0.121))
    m.set(
        WHITE,
        box((0.0, 0.44, 0.0), (2.456, 0.283, 7.323), 0.131),
        box((0.0, 1.979, -0.014), (2.328, 0.374, 7.071), 0.147),
    )
    m.set(GLAZE, box((0.0, 1.224, 0.0), (2.311, 1.462, 7.11), 0.111))
    for k in (-1.0, 1.0):
        m.set(LUMEN, box((k * 1.173, 0.894, 0.0), (0.053, 0.083, 6.841)))
        m.set(ENAMEL, box((k * 1.227, 0.544, 0.0), (0.032, 0.167, 6.721)))
        for j in range(8):
            m.set(BRASS, box((k * 1.148, 1.337, -3.1 + 0.883 * j), (0.146, 1.267, 0.083)))
    if lead:
        m.set(CERAMIC, ball(12, 8).place(T(0.0, 0.637, 3.193) @ S(1.251, 0.531, 2.71)))
        m.set(NIGHT, ball(12, 8).place(T(0.0, 1.229, 2.794) @ S(1.06, 0.77, 2.159)))
        for k in (-1.0, 1.0):
            m.set(ICE, box((k * 0.467, 0.776, 5.682), (0.46, 0.071, 0.129), 0.096, Y(k * 0.27)))
    return m.freeze()


def viaduct(s, line, width, scale, rail=True):
    """A continuous three-dimensional clothoid-like railway through the valley.
    Bogies follow its tangent. Separate train segments bank along the same curve.
    """
    t = np.linspace(0.0, 1.0, 70)
    p = line(t)
    tangent = unit(np.gradient(p, axis=0))
    right = unit(np.cross(tangent, v([0.0, 1.0, 0.0])))
    up = np.cross(right, tangent)
    a, b = v(
        [
            [-1.0, 0.0],
            [-1.0, -0.29],
            [-0.63, -0.513],
            [0.63, -0.513],
            [1.0, -0.29],
            [1.0, 0.0],
            [0.89, 0.106],
            [-0.89, 0.106],
        ]
    ).T
    deck = p[:, None, :] + width * (
        right[:, None, :] * a[None, :, None] + up[:, None, :] * b[None, :, None]
    )
    s.add(sweep(deck, caps=True), I, WHITE)
    for k in (-1.0, 1.0):
        lip = p + right * (width * 1.011 * k)
        s.pipe(lip - up * 0.1, 0.081 * width, NICKEL, 6)
        s.pipe(lip - up * 0.199 * width, 0.044 * width, HONEY if rail else ICE, 6)
        s.pipe(p + right * (width * 0.576 * k) + up * 0.143 * width, 0.066 * width, BRASS, 6)
    for j in range(8, 63, 13):
        b = p[j]
        s.link(b, (b[0], SEA, b[2]), 0.341 * width, NICKEL, n=10)
        for k in (-1, 1):
            s.beam(
                b - v([0.0, 5.07 * width, 0.0]), p[j + 2 * k], 0.372 * width, 0.514 * width, WHITE
            )
    if not rail:
        return
    total = np.linalg.norm(np.diff(p, axis=0), axis=1).sum()

    def move(c, i):
        f = (0.424 + (c.t - 107.0) * 17.77 / total - i * 7.66 * scale / total) % 1.0
        pos, ahead = line(f), line(f + 0.003)
        t = unit(ahead - pos)
        theta = atan2(t[0], t[2])
        return T(pos + [0.0, width * 0.144, 0.0]) @ Y(theta) @ X(-t[1]) @ S(scale)

    for i in range(6):
        with s.scope(lambda c, i=i: move(c, i)):
            install(s, carriage(i == 0))


def railways(s, name):
    def high(t):
        return xyz(
            -152.0 + t * 335.0,
            -21.0 + 7.72 * np.sin(t * pi) + 2.4 * np.sin(t * 7.12),
            -106.0 + 52.0 * np.sin(t * 4.714 - 1.16),
        )

    def south(t):
        return xyz(
            66.0 + 19.84 * np.cos(t * 4.61), -39.0 + 7.48 * np.sin(t * 8.01), 106.0 - 242.0 * t
        )

    def north(t):
        return xyz(
            -87.0 + t * 237.0, -42.0 - 4.7 * np.sin(t * 4.3), -96.0 + 17.0 * np.sin(t * 4.73)
        )

    viaduct(s, high, 1.32, 0.816)
    if name != "ring":
        viaduct(s, north, 1.11, 0.631, False)
    if name == "city":
        viaduct(s, south, 1.41, 0.913)


@lru_cache(None)
def airship():
    """A lifting body, part ocean liner, part high-altitude wind turbine."""
    o = Parts()
    z = np.array([-1.0, -0.936, -0.73, -0.39, -0.13, 0.26, 0.549, 0.771, 0.921, 0.986, 1.0])
    w = np.sqrt(np.maximum(0.001, 1.0 - z * z)) * (0.921 + 0.117 * z)
    phi = np.linspace(0.0, tau, 25)[None, :]

    def hull(a, b, radial):
        return surface(
            0.257 * w[:, None] * np.cos(phi[:, a:b]) * radial,
            0.226 * w[:, None] * np.sin(phi[:, a:b]) * radial,
            z[:, None],
        )

    o.set(CERAMIC, hull(0, 25, 1.0))
    o.set(ENAMEL, hull(3, 5, 1.013), hull(7, 9, 1.013))
    o.set(GLAZE, hull(14, 23, 1.008))
    for j in range(0, 24, 3):
        t = j * tau / 24.0
        o.set(BRASS, ribbon(xyz(0.258 * w * cos(t), 0.227 * w * sin(t), z), 0.0051, 5))
    for j in (2, 4, 6, 8):
        tape = hoop_xy((0.0, 0.0, z[j]), 0.25 * w[j], 0.012, 0.031, 24)
        o.set(BRASS, tape.place(S(1.039, 0.923, 1.0)))
    for k in (-1.0, 1.0):
        # Paired pivoting propulsors and a V-shaped tail.
        o.set(NICKEL, stick((k * 0.104, -0.074, -0.372), (k * 0.347, -0.107, -0.312), 0.039))
        o.set(BLACK, hoop_xy((k * 0.334, -0.091, -0.341), 0.083, 0.029, 0.146, 21))
        o.set(ICE, hoop_xy((k * 0.334, -0.091, -0.419), 0.079, 0.013, 0.023, 18))
        o.set(WHITE, stick((k * 0.044, 0.0, -0.634), (k * 0.206, 0.218, -1.043), 0.063, 0.121))
        o.set(ENAMEL, stick((k * 0.148, 0.138, -0.878), (k * 0.213, 0.219, -1.041), 0.072, 0.13))
        o.set(BEACON, box((k * 0.217, 0.227, -1.048), (0.031, 0.031, 0.034)))
    o.set(CARBON, box((0.0, -0.228, 0.27), (0.176, 0.097, 0.644), 0.073))
    o.set(LUMEN, box((0.0, -0.231, 0.362), (0.191, 0.019, 0.439)))
    o.set(WHITE, box((0.0, -0.279, 0.267), (0.176, 0.041, 0.593), 0.064))
    return o.freeze()


@lru_cache(None)
def skiff():
    o = Parts()
    o.set("body", ball(9, 5).place(S(0.34, 0.163, 1.0)))
    o.set(GLAZE, ball(8, 4).place(T(0.0, 0.086, 0.163) @ S(0.223, 0.142, 0.46)))
    for sign in (-1.0, 1.0):
        o.set(NICKEL, stick((0.0, 0.0, -0.16), (0.461 * sign, 0.0, -0.441), 0.046, 0.181))
        o.set(CARBON, box((0.464 * sign, 0.0, -0.451), (0.149, 0.116, 0.532)))
        o.set("nav", box((0.464 * sign, 0.0, -0.743), (0.132, 0.089, 0.116)))
    return o.freeze()


def shipping(s, rng, low):
    # The largest airships have a cross-wind drift to contrast with the
    # faster swarm. No sprites, and the wings remain visible from beneath.
    trajectories = [
        ((69.0, -4.7, -23.0), (-0.71, 0.071, -4.17), 7.41),
        ((9.41, 10.37, -97.0), (4.11, 0.13, -1.07), 6.1),
        ((-17.0, 11.0, -111.0), (1.34, 0.77, -0.51), 5.41),
        ((-32.0, -7.11, 6.0), (2.31, 0.06, -2.873), 3.747),
        ((104.0, 7.3, -64.0), (-5.11, 0.37, -1.36), 7.37),
        ((54.0, 26.0, -146.0), (-4.41, -0.21, 1.36), 6.74),
    ]
    for j, (place, course, radius) in enumerate(trajectories):

        def flight(c, j=j, place=v(place), course=v(course), scale=radius):
            t = c.t - 109.0
            loc = place + course * t
            loc[1] += 0.71 * sin(0.321 * t + j)
            if j == 4:
                # The descending liner briefly banks above the gallery,
                # so the first reflected head is framed against open sky.
                loc[1] += 7.31 * np.exp(-(((t - 16.67) / 3.17) ** 2))
            return (
                T(loc) @ Y(atan2(course[0], course[2])) @ Z(0.086 * sin(0.291 * t + j)) @ S(scale)
            )

        with s.scope(flight):
            install(s, airship())
    height_change = {1: -5.16, 2: -6.41, 5: -5.19, 6: -4.73, 9: 17.3}
    for i in range(10):
        n = 6 if low else 12
        # Clear the opening above the walkway and keep the lower streams
        # behind the diagonal of the railway as the camera circles.
        h = rng.uniform(-41.0, 17.0) + height_change.get(i, 0.0)
        radius = rng.uniform(0.637, 1.39)
        if i % 2:
            yaw = rng.uniform(1.031, 2.221)
            road = T(6.0, h, -31.0 - 5.47 * i)
        else:
            yaw = rng.uniform(-0.347, 0.373)
            road = T(55.0 + i * 8.674, h, -31.0)
        a = road @ Y(yaw + (pi if i % 3 else 0.0))
        local = xyz(
            rng.uniform(-1.37, 1.37, n),
            rng.uniform(-0.77, 0.77, n),
            np.linspace(-225.0, 218.0, n) + rng.uniform(-7.0, 7.0, n),
        )
        speed = rng.uniform(11.0, 18.0)
        with s.scope(lambda c, m=a, rate=speed: m @ T(z=(c.t - 118.36) * rate)):
            install(
                s,
                skiff(),
                series(local, radius),
                {"body": CERAMIC if i % 3 else ENAMEL, "nav": ICE if i % 2 else BEACON},
            )


@lru_cache(None)
def launch():
    """Twin skegs, hydrofoil struts and a small glass saloon on the water."""
    m = Parts()
    u = np.linspace(0.0, tau, 13)[None, :]
    z = v([-5.27, -4.7, -2.36, 0.41, 2.77, 4.173, 5.144, 5.34])[:, None]
    r = v([0.23, 0.57, 0.67, 0.68, 0.59, 0.417, 0.114, 0.019])[:, None]
    for k in (-1.0, 1.0):
        hull = surface(1.476 * k + r * np.cos(u), 0.436 + 1.273 * r * np.sin(u) + 0.016 * z * z, z)
        m.set(WHITE, hull)
        m.set(
            SLATE,
            stick((1.473 * k, -0.47, -2.891), (0.917 * k, 1.583, -2.491), 0.227, 0.631),
            stick((1.473 * k, -0.47, 2.991), (0.917 * k, 1.583, 2.493), 0.227, 0.631),
        )
        m.set("hull", stick((1.773 * k, 1.393, 2.617), (1.773 * k, 1.393, -3.717), 0.197, 0.313))
        m.set(ICE, stick((1.806 * k, 1.527, 0.0), (1.806 * k, 1.527, -2.784), 0.093))
        for j in range(7):
            m.set(BRASS, box((k * 1.371, 2.026, -2.614 + j * 0.826), (0.134, 1.137, 0.083)))
    m.set(NICKEL, box((0.0, 1.351, -0.377), (3.531, 0.476, 7.421), 0.14))
    m.set(GLAZE, box((0.0, 2.016, -0.097), (2.751, 1.314, 5.417), 0.18))
    m.set(WHITE, box((0.0, 2.573, -0.154), (3.163, 0.347, 5.83), 0.206))
    m.set("hull", box((0.0, 2.83, -1.147), (1.387, 0.433, 1.734), 0.147))
    m.set(SLATE, gasket((0.0, 3.686, -1.07), 0.064, 1.839, 8))
    m.set(BEACON, gasket((0.0, 4.639, -1.07), 0.109, 0.117, 7))
    return m.freeze()


def ferries(s):
    # fsWake uses the same three centre lines and the same tide epoch.
    for i, (x, z, rate, size) in enumerate(
        [(18.91, -98.37, 5.67, 1.0), (29.67, -116.21, 3.86, 0.871), (11.71, -89.13, -3.41, 0.737)]
    ):

        def cross(c, i=i, x=x, z=z, rate=rate, size=size):
            dt = c.t - 118.36
            bob = 0.119 * sin(dt * 1.763 + i * 4.37)
            roll = 0.077 * sin(dt * 1.741 + 4.1 * i)
            return T(x, SEA + bob, z + rate * dt) @ Y(0.0 if rate > 0.0 else pi) @ Z(roll) @ S(size)

        with s.scope(cross):
            install(s, launch(), palette={"hull": [ENAMEL, HONEY, CERAMIC][i]})


def shoreline(s, name):
    rng = np.random.default_rng(746169)
    from future_joins import rise

    with s.scope(rise(103.3, 104.96, 61.0, 131.82, 133.2)):
        basin(s)
        railways(s, "city")
        shipping(s, rng, s.small)
        ferries(s)
    districts(s, rng, s.small)

    launch = STATIONS["bridge"] + 0.91
    receipt = STATIONS["ring"] - 0.77
    with s.scope(rise(104.57, 105.15, 1.52)):
        grass(s, rng, s.small)
        abutment(s, launch, False)
    # Wildflowers grow over the arrival pier. Only retract the plate once
    # the earth is already flush with the bottom of the mechanical foot.
    with s.scope(rise(104.8, 106.24, 2.1, 133.12, 133.39)):
        abutment(s, receipt, True)
    if name in {"street", "city"}:
        with s.scope(rise(104.98, 106.33, 12.0, 110.71, 112.43)):
            terminal(s, receipt)
            amphitheatre(s, receipt)
            flypast(s)
    if name in {"bridge", "ring"}:
        from future_orbit import tether

        with s.scope(rise(122.57, 126.22, 397.0, 132.25, 133.34)):
            tether(s)


def terminal(s, start):
    """Arrival pier glimpsed across the gap. A triangulated apron leads
    into a narrow, glazed train shed above the easternmost tower."""
    for k in (-1.0, 1.0):
        x0 = start + 1.273
        x1 = start + 18.417
        s.link((x0, -0.377, k * 1.349), (x1, -0.377, k * 1.349), 0.174, BRASS)
        s.link((x0, -0.571, k * 1.349), (x1, -0.571, k * 1.349), 0.053, HONEY)
        for j in range(11):
            x = x0 + 1.56 * j
            a = (x, -0.418, k * 1.173)
            b = (x + 0.78, -1.12, k * 0.913)
            s.beam(a, b, 0.077, 0.111, NICKEL)
            s.beam(b, (x + 1.56, -0.418, k * 1.173), 0.077, 0.113, NICKEL)
        s.beam(
            (start + 2.53, -0.71, k * 1.184), (start + 4.72, -3.711, k * 0.943), 0.26, 0.347, BRASS
        )
        s.beam(
            (start + 0.713, -0.64, k * 0.84),
            (start + 4.893, -3.729, k * 1.337),
            0.347,
            0.317,
            WHITE,
        )
    x = start + 4.93
    for y, r, h, pigment in [
        (-1.129, 2.81, 0.553, EDGE),
        (-1.71, 2.97, 0.724, SLATE),
        (-1.963, 3.03, 0.157, ICE),
        (-2.327, 2.807, 0.516, WHITE),
        (-3.957, 2.127, 0.736, NICKEL),
        (-4.221, 2.174, 0.136, HONEY),
    ]:
        s.cyl((x, y, 0.0), r, h, pigment, n=36, b=0.021)
    for j in range(17):
        t = j * tau / 17.0
        s.beam(
            (x + 1.341 * cos(t), -9.1, 1.341 * sin(t)),
            (x + 2.719 * cos(t), -2.046, 2.719 * sin(t)),
            0.186,
            0.253,
            BRASS,
        )
    # The future mirror is visible edge-on from the hill.
    for j in range(6):
        x = start + 1.113 + 1.449 * j
        s.box((x, 1.503, -1.537), (1.411, 3.07, 0.117), GLAZE, 0.017)
        s.box((x - 0.714, 1.516, -1.537), (0.076, 3.11, 0.143), EDGE, 0.053)
        s.box((x - 0.747, 1.52, -1.471), (0.037, 3.12, 0.051), HONEY, 0.0)
    s.box((start + 4.732, 3.327, -1.57), (9.143, 0.671, 1.637), WHITE, 0.067)
    s.box((start + 4.732, 3.286, -0.723), (9.113, 0.137, 0.124), ICE, 0.073)
    # Supporting pier at the other end of the forecourt.
    s.cyl((start + 19.0, -34.0, 0.0), 3.67, 67.0, SLATE, n=16, b=0.0)
    s.cyl((start + 19.0, -0.436, 0.0), 4.12, 0.849, WHITE, n=31)
    s.cyl((start + 19.0, -0.681, 0.0), 4.17, 0.157, LUMEN, n=31)
    for x in start + np.array([16.57, 17.44, 18.37, 19.47, 21.67]):
        theta = np.linspace(0.0, pi, 23)
        s.pipe(xyz(x, 4.176 * np.sin(theta), 2.67 * np.cos(theta)), 0.189, WHITE, 8)
        s.pipe(xyz(x - 0.117, 4.047 * np.sin(theta), 2.587 * np.cos(theta)), 0.071, HONEY, 8)
    s.box((start + 31.447, -0.383, 0.0), (19.783, 0.766, 4.337), NICKEL, 0.0)


@lru_cache(None)
def celebrant(style):
    """Spectators at the far end of the new bridge, seen at 12-24 pixels."""
    o = Parts()
    o.set(
        "coat",
        lathe(
            [(0.197, 0.781), (0.183, 1.042), (0.223, 1.331), (0.129, 1.418), (0.083, 1.429)],
            7,
            smoothness=True,
        ).place(S(0.711, 1.0, 1.0)),
    )
    o.set(MILL, ball(7, 5).place(T(0.043, 1.529, 0.0) @ S(0.11, 0.143, 0.103)))
    o.set(CARBON, ball(6, 4).place(T(0.016, 1.587, 0.0) @ S(0.12, 0.109, 0.114)))
    for k in (-1.0, 1.0):
        a = (0.017, 1.341, k * 0.177)
        raised = (style == 0 and k > 0.0) or (style == 1 and k < 0.0) or style == 2
        b = (0.103, 1.536, k * 0.291) if raised else (-0.06, 1.087, k * 0.241)
        d = (0.157, 1.819, k * 0.337) if raised else (0.147, 0.873, k * 0.214)
        o.set("coat", ribbon([a, b, d], [0.079, 0.066, 0.051], 5))
        o.set(MILL, ball(5, 3).place(T(d) @ S(0.049, 0.084, 0.046)))
        o.set(
            SLATE,
            stick((-0.033 * k, 0.813, k * 0.091), (0.071 * k, 0.041, k * 0.157), 0.126, 0.134),
        )
    return o.freeze()


def audience(s, rng, points, facing):
    colors = v(
        [
            mat(q, 0.077, 0.593, 0.0, 0.0, 356)
            for q in ("dad7c4", "e1b45d", "745051", "143443", "212731", "a05331", "c39d64")
        ]
    )
    for style in range(4):
        pts = points[style::4]
        n = len(pts)
        place = series(
            pts, rng.uniform(0.87, 1.074, n), facing[style::4] + rng.uniform(-0.31, 0.31, n)
        )
        install(
            s,
            celebrant(style),
            place,
            {"coat": colors[rng.integers(len(colors), size=n)]},
            extra=rng.random((n, 4)),
        )


def flags(s, frames, phase):
    # Repeated sun emblem, sewn in four dyes, printed on both faces.
    cols, rows = 32, 13
    u, w = np.meshgrid(np.linspace(0.0, 1.0, cols), np.linspace(0.0, 1.0, rows))
    mesh = surface(u, w, np.zeros_like(u))
    colors = v([BANNER, NIGHT_BLUE, PEARL, NIGHT_BLUE, BANNER])
    s.add(
        mesh,
        frames,
        colors[np.arange(len(frames)) % len(colors)],
        extra=np.stack([phase, phase * 0.1, phase * 0.2, phase * 0.0], axis=-1),
    )


def amphitheatre(s, start):
    rng = np.random.default_rng(411)
    # Seen end-on from the crown of the hill. The same sunburst repeated on
    # the store windows opens here into a canopy and three shallow terraces.
    x = start + 13.871
    base = T(x, 0.0, 0.0) @ S(1.134, 1.0, 1.0)
    profile = [
        (2.196, -67.7),
        (1.337, -16.3),
        (2.287, -8.73),
        (3.191, -5.7),
        (4.363, -4.121),
        (5.236, -3.417),
        (7.337, -2.731),
        (8.041, -2.397),
        (8.123, -1.571),
        (7.851, -1.373),
        (0.0, -1.373),
    ]
    s.add(lathe(profile, 61), base, SLATE)
    for r, y, h, pigment in [
        (8.19, -1.774, 0.267, WHITE),
        (8.247, -1.91, 0.083, HONEY),
        (8.11, -2.131, 0.166, BRASS),
        (7.91, -2.371, 0.077, ICE),
        (7.683, -1.251, 0.436, WHITE),
        (6.28, -0.888, 0.381, WHITE),
        (5.043, -0.533, 0.41, WHITE),
        (4.17, -0.321, 0.243, ROAD),
    ]:
        s.add(gasket((0.0, y, 0.0), r, h, 47), base, pigment)
    a = np.arange(37) * tau / 37.0
    edge = xyz(x + 9.103 * np.cos(a), -1.831, 8.087 * np.sin(a))
    root = xyz(x + 2.661 * np.cos(a + 0.281), -7.942, 2.227 * np.sin(a + 0.281))
    s.add(cube(0.0), bar(root, edge, 0.171, 0.331), WHITE)
    s.add(cube(0.0), bar(root, edge + xyz(0.0, -0.113, 0.0), 0.191, 0.123), EDGE)
    for y, rad in [(-1.04, 7.63), (-0.374, 4.997)]:
        a = np.linspace(0.0, tau, 73)
        xx = x + rad * np.cos(a) * 1.134
        zz = rad * np.sin(a)
        s.pipe(xyz(xx, 0.947 + y, zz), 0.043, EDGE, 6)
        s.pipe(xyz(xx, 0.376 + y, zz), 0.029, NICKEL, 6)
        s.add(cube(0.0), bar(xyz(xx, y - 0.34, zz), xyz(xx, 0.937 + y, zz), 0.064), NICKEL)
    # Leave open passage behind the colonnade. Two rows of onlookers
    # wave as the ceremonial formation threads the gap above them.
    crowd = []
    for zside in (-1.0, 1.0):
        for r, y, count in [(7.171, -1.033, 23), (5.76, -0.702, 17), (4.61, -0.327, 13)]:
            theta = np.linspace(0.429, 2.763, count) + rng.uniform(-0.031, 0.031, count)
            for a in theta:
                radius = r + rng.uniform(-0.207, 0.207)
                xx, zz = x + radius * 1.134 * cos(a), radius * sin(a) * zside
                if xx < x + 3.46:
                    crowd.append((xx, y, zz))
    crowd = v(crowd)
    audience(s, rng, crowd, pi + rng.uniform(-0.31, 0.31, len(crowd)))
    frames = []
    for k in (-1.0, 1.0):
        for j in range(4):
            a = 1.56 + j * 0.44
            u, w = x + 9.03 * cos(a), 7.96 * sin(a) * k
            height = 5.236 - j * 0.376
            s.cyl((u, 0.5 * height - 1.841, w), 0.041, height, BRASS, n=8, b=0.0)
            s.cyl((u, -0.74, w), 0.091, 1.14, WHITE, n=8, b=0.0)
            s.cyl((u, height - 1.871, w), 0.071, 0.164, EDGE, n=8, b=0.0)
            s.add(ball(7, 5), T(u, height - 1.737, w) @ S(0.081), LUMEN)
            frames.append(T(u, height - 3.19, w) @ Y(0.707 + 0.173 * k) @ S(2.417, 1.31, 1.61))
    flags(s, v(frames), rng.random(len(frames)) * tau)
    # Curved bronze spokes echo the bridge instead of a box-shaped station.
    for j in range(3):
        at = T(x + 3.34 + j * 1.137) @ Y(0.5 * pi)
        s.add(
            hoop_xy((0.0, 0.0, 0.0), 5.09 - 0.13 * j, 0.289, 0.277, 43, 0.0, pi),
            at @ S(1.17, 1.0, 1.0),
            CERAMIC,
        )
        s.add(
            hoop_xy((0.0, 0.0, 0.0), 4.881 - 0.13 * j, 0.077, 0.164, 43, 0.0, pi),
            at @ S(1.17, 1.0, 1.0),
            HONEY,
        )
    for j in range(31):
        a = j * pi / 30.0
        s.beam(
            (x + 3.317, 5.19 * sin(a), 6.093 * cos(a)),
            (x + 5.734, 4.927 * sin(a), 5.746 * cos(a)),
            0.087,
            0.13,
            EDGE,
        )


@lru_cache(None)
def bird():
    """Sunbird, a two-seat lifting body with rolled wingtips. Nose on +Z."""
    o = Parts()
    za = np.array([-3.77, -3.49, -2.94, -1.333, 0.16, 1.637, 2.707, 3.519, 4.087])
    r = np.array([0.31, 0.61, 0.72, 0.813, 0.731, 0.547, 0.313, 0.144, 0.011])
    o.set(
        WHITE,
        lathe(np.stack([r, za], -1), 17, smoothness=True).place(X(0.5 * pi) @ S(1.0, 1.0, 0.693)),
    )
    o.set(GLAZE, ball(13, 7).place(T(0.0, 0.449, 1.063) @ S(0.511, 0.416, 1.627)))
    o.set(CARBON, box((0.0, -0.339, -1.073), (1.187, 0.371, 4.037), 0.117))
    for k in (-1.0, 1.0):
        # Concave trailing edge, ellipsoidal cross section with a slight
        # camber. The rib rolls back on itself at the very last station.
        u = np.linspace(0.0, 1.0, 23)
        a = np.linspace(0.0, tau, 13)[None, :]
        x = k * (0.17 + 5.23 * u - 0.31 * u**8)
        y = 0.477 * u - 0.299 * np.sin(pi * u) + 0.981 * u**9
        fore = 2.71 - 3.841 * u - 0.936 * u**3
        aft = -3.48 + 1.936 * np.sin(pi * 0.946 * u) + 1.146 * u - 0.16 * u**6
        chord = 0.5 * (fore - aft)
        centre = 0.5 * (fore + aft)
        r = 0.291 * (1.0 - u) ** 1.343 + 0.029
        wing = xyz(
            x[:, None],
            y[:, None] + r[:, None] * np.sin(a),
            centre[:, None] + chord[:, None] * np.cos(a),
        )
        o.set(CERAMIC, surface(*np.moveaxis(wing[:18], -1, 0)))
        o.set(ENAMEL, surface(*np.moveaxis(wing[17:], -1, 0)))
        o.set(BRASS, ribbon(xyz(x, y, fore), 0.051, 6))
        o.set(ICE, ribbon(xyz(x[15:], y[15:], fore[15:] + 0.043), 0.047, 6))
        o.set(GLAZE, ribbon(xyz(x, y, aft), 0.059, 6))
        o.set(BRASS, ribbon(wing[17], 0.047, 5))
        o.set(BRASS, ribbon(wing[16], 0.023, 5))
        o.set(CARBON, gasket((k * 1.191, 0.0, -1.796), 0.379, 3.376, 14, X(pi * 0.5)))
        o.set(ENAMEL, gasket((k * 1.191, 0.0, -1.627), 0.413, 1.376, 14, X(pi * 0.5)))
        o.set(PLUME, gasket((k * 1.191, 0.0, -3.483), 0.286, 0.147, 11, X(pi * 0.5)))
        fin = T(0.46 * k, 0.0, -2.56) @ Z(-0.734 * k) @ Y(0.5 * pi)
        o.set(
            ENAMEL,
            solid(
                [(-0.791, 0.07), (0.146, 0.596), (0.689, 0.81), (0.86, 0.793), (0.74, 0.03)], 0.107
            ).place(fin),
        )
        o.set(BEACON, ball(7, 4).place(T(x[-1], y[-1], centre[-1]) @ S(0.067)))
    return o.freeze()


def flypast(s):
    # fsFlypast traces the same climb backwards through the condensation.
    for side in (-2.0, -1.0, 0.0, 1.0, 2.0):
        lag = abs(side) * 0.226

        def plane(c, side=side, lag=lag):
            t = c.t - 107.57 - lag
            centre = v([49.0 + 17.0 * t, 9.91 + 1.17 * t + 0.411 * t * t, -17.0 + 27.0 * t])
            right = v([0.846, 0.0, -0.533])
            along = centre + side * 7.173 * right
            along[1] += side * 2.347
            rise = atan2(1.17 + 0.822 * t, 31.89)
            roll = 0.74 + 0.387 * sin(2.63 * t + 0.17 * side)
            return T(along) @ Y(0.562) @ X(-rise) @ Z(roll) @ S(0.737)

        with s.scope(plane):
            install(s, bird())
