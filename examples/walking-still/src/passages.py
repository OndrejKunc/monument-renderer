"""Objects shared by adjoining sets at the close focus limit.

Use a separate camera-relative basis for each moving gate. Depth of field,
occlusion, specular roll and shutter blur are sampled by Monument. The join
stays inside the solid centre, never across an actor's arms or legs.
"""

from math import cos, sin, tau, pi, tan, radians

import numpy as np
from monument.geometry import mat, ball, ribbon, surface, join
from monument.space import I, T, S, Z, X, Y, v, axes
from score import BY_NAME

# incoming set : (outgoing set, normal, speed in frame widths/heights,
#                 angle in the normalized gate, entrance pupil distance)
PLAN = {
    "fire": ("pond", "x", 1.17, -0.124, 1.91),
    "nile": ("fields", "up", 1.856, 0.038, 1.667),
    "marble": ("palms", "x", 2.193, 0.038, 1.546),
    "flight": ("voyage", "down", 3.413, -0.231, 1.876),
}
BARK = mat("34231e", 0.02, 0.91, 0, 0.49, 471)
CINDER = mat("7c4124", 0.02, 0.76, 0, 0.41, 471, 1)
LIMESTONE = mat("d3a368", 0.03, 0.82, 0, 0.47, 472)
JOINT = mat("775033", 0.017, 0.73, 0, 0.47, 472)
CORD = mat("694332", 0.014, 0.72, 0, 0.171, 473)
STONE = mat("e5cda9", 0.041, 0.671, 0, 0.121, 474)
BRASS = mat("b68a52", 0.77, 0.31, 0, 0.231, 475)
VERDIGRIS = mat("31515d", 0.63, 0.32, 0, 0.148, 475)
SLATE = mat("413529", 0.24, 0.491, 0, 0.17, 475)
SPRUCE = mat("aa693e", 0.06, 0.53, 0, 0.37, 476)
CLOTH = mat("f4d49b", 0.04, 0.71, 0, 0.33, 477)
CABLE = mat("3e3634", 0.716, 0.267, 0, 0.12, 475)


def focus(c):
    # Briefly deepen the field as the lens passes the ropes and fluting.
    for name in ("nile", "marble", "flight"):
        u = abs(c.t - BY_NAME[name].time) * PLAN[name][2]
        if u < 0.95:
            f = min(1.0, (0.95 - u) / 0.72)
            c.aperture *= 1.0 - 0.736 * f * f * (3.0 - 2.0 * f)


def traverse(c, name):
    _, axis, rate, tilt, depth = PLAN[name]
    plate = BY_NAME[name]
    dt = c.t - plate.time
    if abs(dt) > max(1.33, plate.handle + 0.031):
        return T(0, -5103, 0)
    lens = I.copy()
    lens[:3, :3] = v(axes(c.eye - c.target, c.roll)).T
    lens[:3, 3] = c.eye
    height = 2.0 * depth * tan(radians(0.5 * c.fov))
    width = height * c.ar
    x = -dt * rate * width if axis == "x" else 0.0
    y = dt * rate * height if axis == "up" else -dt * rate * height if axis == "down" else 0.0
    return lens @ T(x, y, -depth) @ S(width, height, height) @ Z(tilt)


def acacia(s):
    """The last live bough of the savanna, its inner face already charred."""
    rng = np.random.default_rng(952)
    y = np.linspace(-0.861, 0.861, 96)[:, None]
    a = np.linspace(0, tau, 173, endpoint=False)[None, :]
    x0 = 0.024 * np.sin(4.16 * y + 0.61) - 0.023 * y
    z0 = 0.031 * np.cos(4.7 * y)
    r = (
        0.12
        - 0.043 * y
        + 0.071 * y * y
        + 0.011 * np.cos(6.0 * a + 7.0 * y)
        + 0.004 * np.cos(17.0 * a + 9.0 * y)
    )
    phi = a + 0.14 * np.sin(6.7 * y)
    r += 0.0027 * np.sin(47.0 * phi + 7.0 * np.sin(38.0 * y + a))
    s.add(surface(x0 + r * np.cos(a), y, z0 + 1.23 * r * np.sin(a), closed=True), I, BARK)
    for k in (-1, 1):
        for i in range(3):
            u = np.linspace(0.0, 1.0, 27)
            x = k * (0.027 + u * (0.42 + 0.04 * i))
            h = 0.163 + 0.267 * i - 0.127 * k + u * (0.91 - 0.33 * i) + 0.043 * np.sin(5.31 * u + i)
            path = np.column_stack((x, h, 0.086 * np.cos(4.3 * u + i)))
            s.pipe(path, 0.091 * (1.07 - u) ** 0.71, BARK, 11)
    curls = [[], []]
    for i in range(96):
        u = np.linspace(*np.sort(rng.uniform(-0.731, 0.731, 2)), 34)
        a0 = rng.uniform(-0.04, 3.54)
        phase = a0 + 0.24 * np.sin(4.7 * u + 2.9 * a0) + 0.03 * np.sin(13.0 * u + i)
        r = 0.119 - 0.045 * u + 0.067 * u * u
        x = 0.024 * np.sin(4.16 * u + 0.61) - 0.023 * u + r * np.cos(phase)
        z = 0.031 * np.cos(4.7 * u) + 1.29 * r * np.sin(phase)
        b = np.column_stack((x, u, z))
        curls[i % 7 == 0].append(
            ribbon(b, rng.uniform(0.0013, 0.0089) * np.sin(np.linspace(0.07, 3.1, 34)), 7)
        )
    s.add(join(*curls[0]), I, BARK)
    s.add(join(*curls[1]), I, CINDER)


def lintel(s):
    """A rising block, its rope sling and a cascade of falling grit."""
    rng = np.random.default_rng(1936)
    s.box((0, 0, -0.047), (1.57, 0.304, 0.19), LIMESTONE, 0.023)
    s.box((0, -0.137, 0.042), (1.516, 0.014, 0.017), JOINT, 0.09)
    s.box((0, -0.124, 0.043), (1.516, 0.011, 0.019), LIMESTONE, 0.18)
    for side in (-1, 1):
        x = side * 0.294
        for j in range(5):
            lane = x + 0.0091 * (j - 2)
            sling = np.array(
                [
                    [lane, 1.53, -0.013],
                    [lane, 0.2, 0.042],
                    [lane, 0.144, 0.064],
                    [lane, -0.14, 0.064],
                    [lane, -0.162, 0.021],
                    [lane, -0.163, -0.14],
                ]
            )
            s.pipe(sling, 0.0067, CORD, 8)
            u = np.linspace(-0.137, 0.143, 83)
            turn = u * 369.0 + 0.43 * j
            s.pipe(
                np.column_stack((lane + 0.0057 * np.cos(turn), u, 0.064 + 0.0057 * np.sin(turn))),
                0.00178,
                BRASS,
                6,
            )
        for j in range(4):
            s.box((x, 0.069 + 0.0071 * j, 0.067), (0.056, 0.0069, 0.01), CORD, 0.29)
        s.box((x, -0.154, 0.013), (0.084, 0.041, 0.217), SLATE, 0.1)
        for sign in (-1, 1):
            s.add(
                ball(11, 7), T(x + sign * 0.026, -0.148, 0.124) @ S(0.0057, 0.0089, 0.0047), BRASS
            )
    # A sun carved into the next lintel echoes the fire in the preceding hand.
    with s.scope(lambda c: S(0.66, 0.371, 1.0) if c.tall else S(0.579, 1, 1)):
        s.hoop((0, 0.011, 0.047), 0.093, 0.0067, JOINT, X(pi / 2))
        s.hoop((0, 0.011, 0.048), 0.071, 0.0039, JOINT, X(pi / 2))
        s.cyl((0, 0.011, 0.051), 0.043, 0.009, BRASS, X(pi / 2), n=44)
        for i in range(32):
            a = tau * i / 32
            s.box(
                (0.063 * cos(a), 0.011 + 0.063 * sin(a), 0.051),
                (0.031, 0.005, 0.006),
                JOINT,
                0.06,
                Z(a),
            )
        for k in (-1, 1):
            for i in range(14):
                x = 0.119 + i * 0.020
                rise = 0.016 + 0.061 * np.sin(0.22 * i)
                a = (x * k, rise, 0.048)
                b = ((x + 0.041 + 0.013 * cos(i)) * k, rise - 0.056 - 0.031 * sin(i * 0.27), 0.049)
                s.link(a, b, 0.0051, JOINT, n=6)
    for sign in (-1, 1):
        for i in range(62):
            x = sign * rng.uniform(0.026, 0.676)
            y = rng.exponential(0.071) + 0.155
            scale = rng.uniform(0.0004, 0.005) * min(1.0, 0.181 / y)
            s.add(
                ball(5, 4),
                T(x, -y, rng.uniform(-0.051, 0.071)) @ S(scale, scale * 1.35, scale),
                LIMESTONE,
            )


def column(s):
    """Fluted stone with a dark bronze joint and raised palmettes."""
    y = np.linspace(-0.77, 0.77, 37)[:, None]
    a = np.linspace(0, tau, 312, endpoint=False)[None, :]
    r = (0.129 - 0.012 * y + 0.007 * np.exp(-2.0 * y * y)) * (
        1.0 - 0.076 * np.abs(np.sin(a * 12.0)) ** 0.61
    )
    s.add(surface(r * np.cos(a), y, 1.67 * r * np.sin(a), closed=True), I, STONE)
    for m in (-1, 1):
        for h, width, r, tint in (
            (0.312, 0.064, 0.141, SLATE),
            (0.348, 0.009, 0.15, BRASS),
            (0.276, 0.013, 0.141, BRASS),
            (0.32, 0.016, 0.147, VERDIGRIS),
        ):
            s.cyl((0, m * h, 0), r, width, tint, rot=S(1, 1, 1.688), n=96, b=0.09)
        for a in np.linspace(0.069, pi - 0.069, 25):
            turn = Y(-a)
            s.add(
                ball(13, 9),
                T(0.143 * cos(a), m * 0.312, 0.247 * sin(a)) @ turn @ S(0.007, 0.018, 0.009),
                BRASS,
            )
            s.add(
                ball(11, 7),
                T(0.137 * cos(a), m * 0.244, 0.229 * sin(a)) @ turn @ S(0.0021, 0.021, 0.005),
                SLATE,
            )


def wing(s):
    """Cambered linen skin, aileron hinge, two taut stays and the leading spar."""
    x = np.linspace(-1.0, 1.0, 223)[None, :]
    a = np.linspace(0, tau, 71, endpoint=False)[:, None]
    y = 0.117 * np.cos(a)
    ribs = np.exp(-(np.sin(13.0 * pi * x) ** 2) * 29.0)
    z = 0.039 * np.sin(a) * (0.926 - 0.37 * np.cos(a)) + 0.019 * y + 0.0029 * ribs
    s.add(surface(x, y, z), I, CLOTH)
    for h, size, tint in ((0.113, 0.016, SPRUCE), (0.071, 0.006, CABLE), (-0.114, 0.011, SPRUCE)):
        s.link((-0.99, h, 0.019), (0.99, h, 0.019), size, tint, 14)
    for i in range(-10, 11):
        u = np.linspace(0, pi, 21)
        x = np.full_like(u, i / 13.0)
        s.pipe(
            np.column_stack((x, 0.112 * np.cos(u), 0.043 * np.sin(u) * (0.98 - 0.336 * np.cos(u)))),
            0.0031,
            SPRUCE,
            6,
        )
    for k in (-1, 1):
        s.beam((k * 0.18, -0.086, 0.034), (k * 0.414, 0.536, 0.0), 0.021, 0.031, SPRUCE)
        s.link((k * 0.368, -0.03, 0.043), (-k * 0.014, 0.469, 0.021), 0.0027, CABLE, 7)
        s.box((k * 0.183, -0.052, 0.049), (0.029, 0.086, 0.01), SLATE, 0.086, Z(-0.39 * k))
        for i in range(3):
            s.add(
                ball(12, 7),
                T(k * (0.176 + 0.004 * i), -0.078 + i * 0.017, 0.059) @ S(0.0034, 0.0051, 0.004),
                BRASS,
            )


def build(s, stage):
    active = False
    makers = {"fire": acacia, "nile": lintel, "marble": column, "flight": wing}
    for name, builder in makers.items():
        if stage not in (name, PLAN[name][0]):
            continue
        with s.scope(lambda c, name=name: traverse(c, name), parent=0):
            builder(s)
        active = True
    return active
