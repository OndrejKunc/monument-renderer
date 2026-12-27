"""A target becomes visible as the sweep crosses the Channel.
The concentric specular rings continue the movement over the assembly hall.
"""

from instrument import *
from offices import ROOF, RIM, crown_eye
from echo_plan import overlay

scopeGlass = mat("071725", 0.401, 0.169, 0.0, 0.0, 298)
scaleMark = mat("b9e8d9", 0.163, 0.483, 0.744, 0.077)
faint = mat("97abab", 0.16, 0.47, 0.343, 0.032)
dusk = mat("202c38", 0.574, 0.425, 0.0, 0.246, 260)
moulding = mat("101a23", 0.223, 0.575, 0.0, 0.41, 243)
knurled = mat("354147", 0.779, 0.379, 0.0, 0.264, 240)
sealMat = mat("090b0f", 0.043, 0.717, 0.0, 0.296)
indicator = lit("62d8d1", 2.91)
green = lit("4cfee1", 4.04)
amber = lit("ff9237", 5.433)
unlit = mat("1e332d", 0.264, 0.285, 0.119, 0.042)
hole = mat("070809", 0.722, 0.359, 0.0, 0.041)
RADIUS = 1.521
FOCUS = 0.485


def decal(s, text, x, y, z, width, surf=scaleMark, theta=0.0):
    incise(s, text, (x, y, z), width, 0.004, surf, 0.103, 690, Z(theta), "BarlowCondensed-Bold")


def knob(s, x, y, tick, legend):
    s.under(s.group(T(x, y, 0.294)))
    disc(s, 0.282, 0.0, 0.081, ironblack)
    edge(s, 0.294, 0.009, 0.048, sheen)
    tube(s, 0.266, 0.033, 0.039, 0.037, gunmetal)
    # Radial hatch scale, reference paint, slotted aluminium cap and rubber grip.
    for j in range(31):
        a = -2.446 + j * 4.892 / 30
        l = 0.067 if j % 5 == 0 else 0.039
        s.add(
            cube(0.048, 1),
            Z(a) @ T(y=0.32 - 0.5 * l, z=0.054) @ S(0.012, l, 0.011),
            scaleMark if j % 5 == 0 else faint,
        )
    disc(s, 0.211, 0.119, 0.207, moulding)
    shank = lathe(
        [
            (0.0, 0.053),
            (0.196, 0.054),
            (0.214, 0.073),
            (0.219, 0.177),
            (0.214, 0.201),
            (0.179, 0.217),
            (0.0, 0.218),
        ],
        108,
        36,
        0.037,
    )
    s.add(shank, X(pi / 2), knurled)
    edge(s, 0.161, 0.014, 0.219, jet)
    disc(s, 0.148, 0.221, 0.016, sheen)
    edge(s, 0.139, 0.002, 0.232, stainless)
    s.add(
        cube(0.061, 1),
        Z(tick) @ T(0.0, 0.123, 0.234) @ S(0.024, 0.146, 0.011),
        amber if x > 0.0 else green,
    )
    panhead(s, T(z=0.231) @ Z(tick * 0.5) @ S(0.047), gunmetal)
    decal(s, legend, 0.0, -0.331, 0.018, 0.063 * len(legend), faint)
    s.under(0)


def keypad(s, k):
    m = T(2.846 * k)
    s.add(cube(0.034, 1), m @ T(z=0.133) @ S(0.674, 3.319, 0.154), dusk)
    s.add(cube(0.034, 1), m @ T(z=0.219) @ S(0.622, 3.139, 0.058), moulding)
    words = (
        ("RANGE", "BRILL", "SEA", "RAIN", "ACQ", "GAIN", "ZOOM", "TEST", "STBY")
        if k < 0
        else ("EBL", "VRM", "TRAIL", "GUARD", "MARK", "MODE", "MAP", "NAV", "TX")
    )
    for j, w in enumerate(words):
        y = (4 - j) * 0.327
        n = m @ T(y=y, z=0.261)
        s.add(cube(0.064, 1), n @ S(0.51, 0.273, 0.095), ironblack)
        s.add(cube(0.111, 2), n @ T(z=0.036) @ S(0.466, 0.229, 0.117), dusk)
        s.add(
            cube(0.114, 2),
            n @ T(y=-0.079, z=0.099) @ S(0.171, 0.014, 0.012),
            amber if j == 4 else indicator if j in (0, 5, 8) else unlit,
        )
        decal(s, w, 2.846 * k, y + 0.025, 0.359, 0.045 * len(w))
    panhead(s, [m @ T(y=j * 1.584, z=0.21) @ S(0.034) for j in (-1, 1)], steelblue)


def glass(s):
    s.box((0.0, 0.0, -0.37), (7.81, 5.47, 0.774), moulding, 0.118)
    s.box((0.0, 0.0, 0.019), (6.56, 4.157, 0.217), scale, 0.073)
    s.box((0.0, 0.0, 0.139), (5.16, 3.854, 0.21), dusk, 0.101)
    s.box((0.0, 0.0, 0.226), (3.662, 3.63, 0.151), ironblack, 0.097)
    s.box((0.0, 0.0, 0.294), (3.581, 3.569, 0.059), dusk, 0.086)
    for k in (-1, 1):
        keypad(s, k)
        for j in (-1, 1):
            m = T(k * 1.608, j * 1.626, 0.329)
            s.add(drum(28), m @ X(pi / 2) @ S(0.095, 0.023, 0.095), sealMat)
            strain(s, [m @ T(z=0.009) @ X(pi / 2)], 0.057, 3, sheen)
        for j, word in enumerate(
            ("TUNE", "RAIN", "SEA", "GAIN") if k < 0 else ("RANGE", "TRAIL", "MODE", "BRILL")
        ):
            knob(s, 2.122 * k, 1.26 - 0.802 * j, 0.246 + 1.663 * j + 1.323 * k, word)
        for sign in (-1, 1):
            m = T(k * 1.718, sign * 1.292, 0.337)
            s.add(cube(0.074, 1), m @ S(0.017, 0.541, 0.026), finlock)
        for i in range(8):
            m = T(k * (1.598 - i * 0.079), 1.721, 0.333)
            s.add(cube(0.049, 1), m @ S(0.053, 0.081, 0.017), sealMat)
            s.add(
                cube(0.084, 1),
                m @ T(z=0.011) @ S(0.032, 0.067, 0.017),
                indicator if i < 4 - k * 2 else unlit,
            )
    for r, w, z, h, col in [
        (1.775, 0.157, 0.339, 0.071, rivet),
        (1.739, 0.132, 0.366, 0.083, scale),
        (1.681, 0.094, 0.395, 0.059, steelblue),
        (1.663, 0.075, 0.416, 0.023, ironblack),
        (1.612, 0.049, 0.427, 0.051, sheen),
        (1.581, 0.066, 0.452, 0.031, gunmetal),
        (1.563, 0.076, 0.466, 0.033, jet),
        (1.503, 0.146, 0.482, 0.017, ironblack),
        (1.363, 0.062, 0.478, 0.071, sealMat),
        (1.325, 0.041, 0.508, 0.033, ironblack),
    ]:
        tube(s, r, w, z, h, col, 264)
    for r, w, z, col in [
        (1.736, 0.011, 0.381, gunmetal),
        (1.702, 0.006, 0.42, brass),
        (1.68, 0.016, 0.412, gunmetal),
        (1.617, 0.008, 0.445, chrome),
        (1.589, 0.012, 0.459, ironblack),
        (1.556, 0.009, 0.478, brass),
        (RADIUS, 0.006, FOCUS, indicator),
        (1.354, 0.004, 0.512, steelblue),
        (1.313, 0.011, 0.521, sheen),
    ]:
        edge(s, r, w, z, col, 252)
    panhead(s, array(24, y=1.652, z=0.443, phase=0.5) @ Z(0.384) @ S(0.033), steelblue)
    s.add(cube(0), array(360, y=1.376, z=0.491) @ S(0.005, 0.032, 0.011), faint)
    s.add(cube(0), array(72, y=1.387, z=0.496) @ S(0.008, 0.051, 0.011), scaleMark)
    for j in range(36):
        theta = tau * j / 36
        label = "NESW"[j // 9] if j % 9 == 0 else f"{j * 10:03}"
        decal(
            s,
            label,
            1.454 * sin(theta),
            1.454 * cos(theta),
            0.501,
            0.063 if j % 9 == 0 else 0.107,
            indicator if j % 9 == 0 else scaleMark,
            -theta,
        )
    disc(s, 1.3, 0.446, 0.113, scopeGlass, 256)
    decal(s, "CHANNEL", -1.397, -1.62, 0.335, 0.438, scaleMark)
    decal(s, "X BAND", 1.398, -1.62, 0.335, 0.304, scaleMark)
    spray(
        s,
        341,
        pos=(0.0, 0.16, 0.91),
        spread=(3.11, 2.37, 1.4),
        vel=(0.013, 0.018, 0.016),
        variation=(0.01, 0.013, 0.011),
        life=2.7,
        color=(0.311, 0.439, 0.534),
        r=0.0029,
        mode=0,
        seed=994,
    )


finlock = mat("556677", 0.773, 0.281, 0.0, 0.214, 290)
chrome = mat("acc0c6", 0.763, 0.184, 0.0, 0.091, 240)


def scope(small=False):
    s = Scene(small)
    s.atlas = overlay()
    glass(s)
    return s


def scope_start(tall):
    eye, aim, fov, roll = crown_eye(tall)
    change = X(pi * 0.5)[:3, :3]
    tx, ty, _ = axes(change @ (eye - aim))
    transported = change @ axes(eye - aim, roll * rad)[0]
    roll = atan2(np.dot(ty, transported), np.dot(tx, transported)) / rad
    # The outer neon ring in the previous take lies at y=62.855.
    centre = v((0.0, 62.855, 0.0))

    def point(p):
        return v((0.0, 0.0, FOCUS)) + (RADIUS / RIM) * change @ (p - centre)

    return point(eye), point(aim), fov, roll


def contact(c):
    k = int(c.tall)
    u = c.u
    midnight(c)
    c.key = (0.877, 1.61, 1.897)
    c.sun = (0.34, 0.73, 0.291)
    c.interior = 1.0
    c.shadow = (0.1, 0.0, 0.31, 3.74)
    c.bloom = 0.643
    c.env = 0.287
    c.exposure = 0.847
    c.lamp(0, (-1.32, 0.971, 1.774), (0.333, 1.674, 1.193), 0.401)
    c.lamp(1, (1.93, 0.77, 1.426), (1.233, 0.267, 0.043), 0.347)
    c.lamp(2, (-0.318, -1.247, 1.5), (0.069, 0.439, 0.957), 0.369)
    c.shade(0, 0.381, (0.0, 0.0, 0.368), 1.96)
    c.shade(1, 0.273, (0.0, 0.0, 0.387), 1.671)
    c.probe = (3, 0.21, 0.091)
    c.yaw = -0.411
    c.contrast = 1.127
    c.bounce = 0.934
    c.reflections = 0.78
    w = sat((u - 0.5 / 49.0) / (1.0 - 0.5 / 49.0))
    a, b, f, rot = scope_start(k)
    e = v((0.91 + 0.374 * k, 1.093 + 0.666 * k, 1.847 + 0.841 * k))
    target = v((0.293, 0.517, 0.486))
    aim = mix(b, target, smooth(0.0, 0.976, w))
    # Radial motion slows as the tracked return is acquired.
    delta = mix(unit(a - b), unit(e - target), ease(w))
    dist = exp(mix(log(norm(a - b)[0]), log(norm(e - target)[0]), w**1.226))
    cam = aim + dist * unit(delta)
    c.camera(
        cam, aim, mix(f, 36.11 + 5.0 * k, w), mix(rot, 3.791, ease(w)), aperture=0.027, near=0.044
    )
