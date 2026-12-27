"""A loom and an escapement. Six straps arrest the line shaft; the last on is the first to tear."""

from instrument import *
from seal import star

PIVOT = v((-1.42, 3.54, 0.0))
LENGTH = 2.86
STARS = 0.529
FACE = 0.812
STEPS = [
    # Time the shuttle crosses the centre, angle, tangential offset, width.
    (66.749, 26.0, 0.232, 0.391),
    (67.083, -21.0, -0.226, 0.362),
    (67.525, -51.0, -0.135, 0.408),
    (67.791, 58.0, 0.115, 0.332),
    (68.073, 88.0, -0.138, 0.383),
    (68.363, 4.0, 0.011, 0.506),
]
stamped = mat("ca8e32", 0.861, 0.292, 0.0, 0.227, 240)
twelve = mat("ffc45b", 0.874, 0.264, 0.216, 0.144, 240)
enamel = mat("113779", 0.29, 0.213, 0.054, 0.03, 264)
striped = mat("192c33", 0.61, 0.39, 0.0, 0.39, 243)


def brake(t, a, b):
    # Integral of 1-smoothstep. Velocity and acceleration are continuous at the lock.
    if t <= a:
        return t - a
    if t >= b:
        return 0.5 * (b - a)
    u = (t - a) / (b - a)
    return (u - u * u * u + 0.5 * u**4) * (b - a)


def locked(c):
    return (
        0.263
        + 1.723 * brake(c.t, 67.037, 68.633)
        + 2.25 * (0.5 * (75.84 - 74.781) - brake(2.0 * 75.84 - c.t, 75.84, 2.0 * 75.84 - 74.781))
    )


def hub(s):
    """The shaft turns inside a stationary bearing. The enamel cap does not turn with the teeth."""
    s.under(s.group(lambda c: T(PIVOT) @ Z(tau * 0.255 * locked(c) - 0.36)))
    for r, w, z, h, f in [
        (0.966, 0.238, 0.467, 0.155, cast),
        (0.965, 0.022, 0.56, 0.05, gunmetal),
        (0.959, 0.057, 0.549, 0.034, alloy),
        (0.887, 0.032, 0.563, 0.032, brass),
        (0.831, 0.117, 0.55, 0.079, jet),
        (0.847, 0.034, 0.592, 0.059, sheen),
    ]:
        tube(s, r, w, z, h, f)
    edge(s, 0.938, 0.008, 0.568, brass)
    s.add(cube(0.038, 1), array(120, y=0.909, z=0.578) @ S(0.012, 0.036, 0.023), steelblue)
    strain(s, array(18, y=0.802, z=0.59) @ X(pi / 2), 0.028, 3, sheen)
    s.under(s.group(T(PIVOT), 0))
    disc(s, 0.759, 0.647, 0.144, scale)
    disc(s, 0.723, 0.733, 0.135, ironblack)
    tube(s, 0.739, 0.038, 0.738, 0.058, alloy)
    edge(s, 0.728, 0.018, 0.769, stamped)
    edge(s, 0.701, 0.013, 0.789, gunmetal)
    disc(s, 0.678, FACE - 0.021, 0.042, enamel, 256)
    for r, w, z, f in [
        (0.682, 0.016, 0.807, brass),
        (0.655, 0.004, 0.814, bright),
        (0.645, 0.002, 0.814, sheen),
        (0.404, 0.003, 0.814, alloy),
        (0.393, 0.0018, 0.814, brass),
        (0.252, 0.006, 0.815, alloy),
    ]:
        edge(s, r, w, z, f, 216)
    # Bronze and nickel counterweight around a sealed grease port.
    tube(s, 0.252, 0.073, 0.81, 0.051, blued)
    tube(s, 0.238, 0.042, 0.839, 0.012, brass)
    panhead(s, array(8, y=0.216, z=0.846) @ Z(0.411) @ S(0.013), steelblue)
    disc(s, 0.182, 0.833, 0.044, ironblack)
    disc(s, 0.157, 0.844, 0.041, alloy, 12)
    edge(s, 0.135, 0.015, 0.863, bright)
    disc(s, 0.114, 0.859, 0.029, brass)
    edge(s, 0.087, 0.003, 0.874, stamped)
    edge(s, 0.073, 0.002, 0.874, jet)
    panhead(s, T(z=0.879) @ Z(0.443) @ S(0.039), steelblue)
    s.add(cube(0.1, 2), array(72, y=0.348, z=0.813) @ S(0.006, 0.069, 0.004), stamped)
    s.add(cube(0.09, 2), array(60, y=0.703, z=0.787) @ S(0.031, 0.01, 0.009), brass)
    mats = [T(STARS * sin(tau * i / 12), STARS * cos(tau * i / 12), FACE) for i in range(12)]
    s.add(star(), v(mats) @ S(STARS * 0.179, STARS * 0.179, 0.049), alloy)
    s.add(star(), v(mats) @ T(z=0.009) @ S(STARS / 6), twelve)
    s.under(0)


def collar(s):
    """Annular casting supports the six opposing ribbon drums and their bearings."""
    s.under(s.group(T(PIVOT)))
    tube(s, 3.196, 0.489, 0.699, 0.135, striped, 280)
    tube(s, 3.142, 0.092, 0.767, 0.039, scale, 264)
    tube(s, 2.77, 0.062, 0.77, 0.033, alloy, 256)
    edge(s, 2.717, 0.016, 0.785, brass, 240)
    edge(s, 2.821, 0.007, 0.768, alloy, 240)
    edge(s, 3.18, 0.014, 0.771, steelblue, 240)
    s.add(cube(0.041, 1), array(240, y=3.123, z=0.79) @ S(0.017, 0.073, 0.014), brass)
    strain(s, array(72, y=2.79, z=0.771) @ X(pi / 2), 0.026, 3, sheen)
    for sign in (-1, 1):
        s.box((sign * 2.235, -2.899, -0.033), (0.297, 1.739, 1.377), cast, 0.084, Z(-sign * 0.275))
        s.box((sign * 2.393, -3.499, 0.277), (0.958, 0.223, 1.61), steelblue, 0.064)
        s.box((sign * 2.393, -3.316, 0.828), (0.685, 0.277, 0.237), cast, 0.053)
        strain(s, [T(sign * 2.39 + dx, -3.187, 0.847) for dx in (-0.232, 0.232)], 0.054)
    s.under(0)


def run(t, at):
    return smooth(at - 0.196, at + 0.196, t) * 2.0 - 1.0


def cleats(s, j, at, w, direction):
    base = s.parent
    # The front bar carries the web across. Its back nests in the take-up slot.
    gid = s.group(
        lambda c: T(
            direction * LENGTH * run(c.t, at), 0.0, 0.086 * (1.0 - abs(run(c.t, at)) ** 1.8)
        )
    )
    s.under(gid)
    s.box((0, 0, 0.0), (0.137, w + 0.055, 0.087), jet, 0.077)
    s.box((0, 0, 0.035), (0.149, w + 0.052, 0.036), rub, 0.111)
    s.box((0, 0, 0.053), (0.124, w + 0.007, 0.021), alloy, 0.075)
    s.box((0, 0, 0.064), (0.085, w - 0.014, 0.012), cast, 0.14)
    s.add(
        cube(0.085, 1),
        [T(0.0, q, 0.071) @ S(0.067, 0.009, 0.006) for q in np.linspace(-w * 0.26, w * 0.26, 11)],
        steelblue,
    )
    panhead(
        s, [T(y=k * (w * 0.5 - 0.028), z=0.077) @ Z(0.59 * j) @ S(0.019) for k in (-1, 1)], bright
    )
    s.under(base)
    # Each roller has two flanged guides, a travelling tongue, a brass spring and a bearing.
    for sign in (-1, 1):
        end = base
        h = sign * LENGTH
        s.under(s.group(T(h + sign * 0.103), base))
        zbase = 0.753 - (0.934 + 0.055 * j)
        s.box((0.0, 0.0, (zbase - 0.131) * 0.5), (0.347, w + 0.154, -0.085 - zbase), cast, 0.064)
        s.cyl((sign * 0.053, 0.0, -0.133), 0.139, w + 0.078, gunmetal, n=52)
        s.cyl(
            (sign * 0.053, 0.0, -0.129),
            0.128,
            w - 0.004,
            mat("5b0713", 0.1, 0.487, 0.0, 0.394),
            n=46,
        )
        s.cyl((sign * 0.053, 0.0, -0.133), 0.061, w + 0.363, steelblue, n=24)
        for k in (-1, 1):
            s.cyl((sign * 0.053, k * (w * 0.5 + 0.022), -0.133), 0.15, 0.049, stamped, n=42)
            s.cyl((sign * 0.053, k * (w * 0.5 + 0.089), -0.133), 0.136, 0.087, cast, n=36)
            s.cyl((sign * 0.053, k * (w * 0.5 + 0.143), -0.133), 0.074, 0.039, brass, n=24)
            s.box((0.0, k * (w * 0.5 + 0.101), -0.092), (0.283, 0.091, 0.297), steelblue, 0.084)
            s.box((-sign * 0.056, k * (w * 0.5 + 0.101), 0.037), (0.199, 0.123, 0.039), jet, 0.132)
            panhead(
                s,
                T(-sign * 0.056, k * (w * 0.5 + 0.101), 0.063) @ Z(0.611 * j + k) @ S(0.036),
                bright,
            )
        s.under(end)
    s.under(base)


def band(s, j, at, deg, dh, w):
    station = T(PIVOT) @ Z(deg * rad) @ T(y=dh, z=0.934 + 0.055 * j)
    s.under(s.group(station))
    side = 1.0 - 2.0 * (j % 2)
    cleats(s, j, at, w, side)
    # Additional loops near each frayed edge. Half-strips meet along the same broken line.
    cloth = panel(88, 122)
    color = ["97141a", "6d0612", "860814", "7f1010", "90131e", "a80a17"][j]
    tape = mat(color, 0.037, 0.578, 0.0, 0.0, 35, at, side)
    for k in (-1.0, 1.0):
        s.add(cloth, I, tape, extra=(k, j, w, LENGTH))
    s.under(0)


def sparking(s):
    spray(
        s,
        1043,
        pos=(-1.5, 3.734, 1.0),
        spread=(4.112, 3.6, 2.279),
        vel=(0.041, 0.16, 0.09),
        variation=(0.104, 0.094, 0.063),
        r=0.0037,
        life=4.7,
        color=(1.34, 0.891, 0.442),
        seed=44,
    )
    rng = np.random.default_rng(815)
    for j, (at, deg, dh, w) in enumerate(STEPS):
        # Ignite right on the tear, travelling across the width of the strap.
        start = 74.437 + (5 - j) * 0.114
        n = 113 if j == 5 else 68
        a = spray(
            s,
            n,
            at=start,
            pos=(0.0, 0.0, 0.0),
            spread=(0, 0, 0),
            vel=(0.0, 1.64, 0.36),
            variation=(2.76, 1.97, 0.59),
            g=(0.0, -5.7, -0.21),
            r=0.0054,
            color=(18.0, 6.33, 0.532),
            life=0.83,
            mode=3,
            seed=47 + j,
        )
        across = rng.uniform(-0.5, 0.5, n)
        a[:, 3] += 0.118 * abs(across) + rng.uniform(-0.009, 0.042, n)
        q = v(
            np.c_[
                0.155 * w * across + v(rng.normal(0, 0.019, n)),
                dh + w * across,
                1.023 + 0.055 * j + rng.uniform(0.012, 0.073, n),
            ]
        )
        a[:, :3] = q @ Z(deg * rad)[:3, :3].T + PIVOT
        a[:, 11] = np.minimum(0.0103, a[:, 11])
    # Filings from the moving ring run tangentially as the train bites again.
    for k in range(7):
        a = 0.33 + 0.73 * k
        for sign in (-1, 1):
            r = 1.3 + 0.38 * sign
            q = PIVOT + v((r * cos(a), r * sin(a), 0.258))
            spray(
                s,
                46,
                at=75.13 + 0.097 * k,
                pos=q,
                spread=(0.162, 0.097, 0.083),
                vel=(-1.7 * sin(a), 1.7 * cos(a), 0.37),
                variation=(0.764, 0.75, 0.418),
                g=(0.0, -3.84, 0.0),
                r=0.0049,
                color=(10.0, 3.1, 0.49),
                life=0.83,
                mode=3,
                seed=214 + 4 * k + sign,
                span=0.483,
            )


def embroidered():
    from blueprint import Plate, wingedwheel

    plate = Plate(64, 32, 24)
    wingedwheel(plate, 32.0, 16.0)
    data = np.zeros((32 * 24, 64 * 24, 4), "uint8")
    data[:, :, 0] = np.asarray(plate.img)
    return data


def bound(small=False):
    s = mechanism(small, locked, False)
    s.atlas = embroidered()
    hub(s)
    collar(s)
    for j, args in enumerate(STEPS):
        band(s, j, *args)
    sparking(s)
    return s


def shackle(c):
    machine(c)
    c.type = 264
    k = int(c.tall)
    heat = smooth(74.34, 74.55, c.t)
    stress = smooth(66.54, 68.6, c.t) * (1.0 - heat)
    light = smooth(74.81, 75.81, c.t)
    c.sun = (-0.781, 0.375, 0.592)
    c.key = (1.017, 0.81, 0.56)
    c.ambient = 0.394
    c.fog = (0.012, 0.025, 0.054)
    c.density = 0.027
    c.exposure = 0.603
    c.bloom = 0.599
    c.env = 0.552
    c.shadow = (-1.42, 3.54, 0.522, 4.282)
    c.lamp(
        0, (-1.39, 3.46, -1.7), mix(v([8.0, 19.0, 42.0]), v([161.0, 54.0, 9.2]), heat), 0.71, 0.011
    )
    c.lamp(
        1, (-4.147, 5.23, 3.281), v([10.79, 22.63, 57.41]) * (1.0 - 0.527 * stress), 0.465, 0.0047
    )
    c.lamp(
        2,
        (1.912, 4.671, 3.026),
        mix(v([36.0, 22.0, 11.0]), v([23.0, 4.8, 1.256]), stress),
        0.361,
        0.006,
    )
    c.lamp(
        3,
        (-1.391 - 1.42 * light, 0.672, 2.411),
        mix(v([7.0, 0.841, 0.08]), v([27.0, 13.0, 4.0]), light),
        0.424,
        0.003,
    )
    c.lamp(
        4,
        (-3.17 + light * 3.48, 5.766, -3.0 + 6.42 * light),
        mix(v([22.0, 44.0, 91.0]), v([14.0, 24.0, 47.0]), light),
        0.42,
        0.011,
    )
    flicker = 0.31 + 0.281 * cos(54.0 * (c.t - 74.47)) + 0.037 * sin(21.0 * c.t)
    c.lamp(
        5,
        (-1.427, 3.523, 1.79),
        v([1.0, 0.352, 0.068])
        * (0.008 + heat * ((0.54 + 0.844 * flicker) * exp(-max(0.0, c.t - 74.51) * 2.34))),
        0.285,
        0.009,
    )
    c.spots = []
    c.shade(1, 0.531, (-1.32, 3.394, 0.32), 3.832)
    c.shade(2, 0.414, (-1.427, 3.54, 0.321), 3.51)
    c.probe = (1, 0.628, 0.163)
    c.yaw = -0.176
    c.bounce = 0.934
    c.reflections = 0.879
    c.contrast = 1.122
    c.warm = 0.123
    c.penumbra = 0.024
    if c.name == "tape":
        camera(
            c,
            ((1.217, 4.222, 3.642 + 0.667 * k), (-0.376, 4.517, 0.74), 30.61, -4.541),
            ((-1.153, 3.017, 4.473 + 1.42 * k), (-1.302, 3.41, 0.664), 34.21, 2.163),
            aperture=0.063,
            near=0.053,
        )
    elif c.name == "bind":
        camera(
            c,
            ((-5.81, 3.392, 3.284 + 1.807 * k), (-1.61, 3.54, 0.967), 37.97, -7.083),
            ((-1.943, 3.75, 5.532 + 2.36 * k), (-1.42, 3.545, 1.1), 43.49, 0.812),
            aperture=0.063,
            near=0.074,
        )
    elif c.name == "lock":
        camera(
            c,
            ((-0.312, 3.166, 6.729 + 4.77 * k), (-1.427, 3.546, 0.723), 45.61, 3.792),
            ((-1.48, 3.512, 8.528 + 5.73 * k), (-1.42, 3.546, 0.742), 43.72, 0.0),
            aperture=0.051,
            near=0.092,
        )
    elif c.name == "ignite":
        # Rack from the last strap to the bearing as the tear travels across the weave.
        u = c.u * c.u
        camera(
            c,
            ((-1.831, 3.451, 2.411 + 0.547 * k), (-1.42, 3.54, 1.301), 36.7, -3.73),
            ((-0.683, 3.731, 5.49 + 2.24 * k), (-1.417, 3.549, 1.009), 39.75, 0.41),
            u=u,
            aperture=0.029,
            near=0.043,
        )
    else:
        # End precisely on the flag in the next shot, independently in each camera gate.
        fraction = 0.215 if k else 0.375
        u = c.u
        fov = 40.868 - 7.9 * ease(u)
        final = STARS / (2.0 * fraction * tan(fov * rad * 0.5))
        radius = exp(mix(log(6.75 + 5.24 * k), log(final), u**1.054))
        az = 0.417 * sin(pi * u) * (1.0 - u * 0.69)
        elev = 0.198 * sin(pi * u) * (1.0 - u * 0.41)
        pivot = PIVOT + v((0.0, 0.0, FACE + 0.009))
        ray = v((sin(az) * cos(elev), sin(elev), cos(az) * cos(elev)))
        c.camera(pivot + ray * radius, pivot, fov, -5.631 * sin(u * pi), aperture=0.039, near=0.061)


cut_m = (
    [
        Shot(66.46, "tape", bound, shackle, 14, 0.33),
        Shot(67.333, "bind", bound, shackle, 14, 0.418),
        Shot(68.466, "lock", bound, shackle, 10),
    ],
    69.69,
)
cut_o = (
    [
        Shot(74.12, "ignite", bound, shackle, 14, 0.408),
        Shot(75.16, "release", bound, shackle, 13, 0.52),
    ],
    76.771,
)
