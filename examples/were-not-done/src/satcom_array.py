"""Two synchronised four-leaf photovoltaic wings.

Each frame is solved from the hinges, including the offset of every pin
from the cell plane. The folded stack therefore has finite thickness and
opens with opposed angular momentum on the two sides. Kinematics are
shown in editorially compressed time.
"""

from satcom_frame import *


PIVOT_X = 1.619
PIVOT_Y = -0.117
PIVOT_Z = 1.041
LENGTH_LEAF = 2.094
PIN = 0.0573
HEIGHT = 1.947
N_LEAVES = 4


def ramp(x, reach=0.263):
    t = sat(x)
    w = min(t, 1.0 - t)
    a = min(1.0, w / reach)
    d = (reach * a**3 * (1.0 - 0.5 * a) + max(0.0, w - reach)) / (1.0 - reach)
    return d if t <= 0.5 else 1.0 - d


def angle(t):
    # Integrated release and braking ramps. The end stop permits a small
    # elastic rebound, exponentially damped by the rotary damper.
    u = ramp((t - 155.786) / 3.197, 0.216)
    dt = max(0.0, t - 158.983)
    motion = dt * dt * exp(-dt * 13.0) * sin(dt * 29.1)
    return 0.499 * pi * (1.0 - u) - 0.531 * motion


def track(t):
    return -0.171 * ramp((t - 158.113) / 1.963, 0.271)


@lru_cache(1024)
def leaves(t, k):
    basis = T(k * PIVOT_X, PIVOT_Y, PIVOT_Z) @ S(k, 1.0, 1.0) @ X(track(t))
    origin = v([0.0, 0.0, 0.0])
    result = []
    q = angle(t)
    for i in range(N_LEAVES):
        sign = 1.0 if i % 2 == 0 else -1.0
        pose = T(origin) @ Y(q * sign) @ T(0.0, 0.0, PIN * sign)
        result.append(basis @ pose)
        origin = pose[:3, :3] @ v([LENGTH_LEAF, 0.0, PIN * sign]) + pose[:3, 3]
    return tuple(result)


def pin(t, k, i):
    m = leaves(t, k)[i]
    p = v([LENGTH_LEAF, 0.0, PIN * (1.0 - 2.0 * (i % 2))])
    return m[:3, 3] + m[:3, :3] @ p


def spindle(s, k):
    # The array drive is a fixed barrel on the bus and a clocked output
    # flange. Torque tube, slip ring and hold-down fairings share its axis.
    m = T(k * PIVOT_X, PIVOT_Y, PIVOT_Z) @ S(k, 1.0, 1.0)
    tube = m @ Z(-pi * 0.5)
    for x, r, w, surf in [
        (-0.397, 0.294, 0.206, liner),
        (-0.299, 0.267, 0.091, silver),
        (-0.246, 0.239, 0.027, brass),
        (-0.218, 0.224, 0.059, coating),
        (-0.171, 0.227, 0.029, brushed),
        (-0.14, 0.213, 0.069, iridium),
        (-0.111, 0.189, 0.067, dark),
        (-0.093, 0.204, 0.043, silver),
    ]:
        s.add(drum(57, 0.036), tube @ T(0.0, x) @ S(r, w, r), surf)
    for x in (-0.211, -0.186, -0.154):
        s.add(rim(0.017, 64, 6), tube @ T(0.0, x) @ S(0.229), silver)
    circle(s, m @ T(-0.257) @ Y(pi / 2), 0.247, 21, 0.011, liner)
    # Outboard release cap, drive links and yoke.
    gid = s.parent
    s.under(s.group(lambda c: m @ X(track(c.t))))
    s.box((-0.073, 0.0, 0.0), (0.101, 0.484, 0.351), liner, 0.063)
    s.box((-0.067, 0.0, 0.0), (0.096, 0.371, 0.431), composite, 0.117)
    for j in (-1, 1):
        p = T(0.0, 0.273 * j)
        s.add(cube(0.103, 1), p @ T(-0.037) @ S(0.223, 0.073, 0.187), silver)
        s.add(drum(25, 0.047), p @ S(0.087, 0.079, 0.087), brass)
        s.add(drum(22, 0.071), p @ T(0.0, j * 0.049) @ S(0.051, 0.029, 0.051), iridium)
    s.cyl((0.0, 0.0, 0.0), 0.033, 0.619, iridium, n=28)
    s.under(gid)


def drive(s):
    # Non-explosive rotary root clevis. Its lips straddle the hub yoke.
    local = T(0.0, 0.0, -PIN)
    s.add(drum(28, 0.027), local @ S(0.053, 0.43, 0.053), brushed)
    for j in (-1, 1):
        y = j * 0.167
        m = local @ T(0.0, y)
        s.add(drum(31, 0.043), m @ S(0.074, 0.131, 0.074), liner)
        s.add(drum(24, 0.026), m @ T(0.0, j * 0.071) @ S(0.066, 0.017, 0.066), brass)
        s.add(
            cube(0.067, 1),
            m @ T(0.061, 0.0, PIN * 0.461) @ Y(-0.414) @ S(0.167, 0.081, 0.079),
            silver,
        )
        a = v([0.103, y, 0.0])
        b = v([0.611, j * 0.793, 0.0])
        for lo, hi, r, coat in [
            (0.0, 0.127, 0.047, brushed),
            (0.117, 0.173, 0.041, liner),
            (0.161, 0.821, 0.037, composite),
            (0.817, 0.867, 0.043, brass),
            (0.839, 1.017, 0.047, brushed),
        ]:
            s.link(mix(a, b, lo), mix(a, b, hi), r, coat, n=16)
        s.box((0.617, j * 0.823, 0.0), (0.149, 0.154, 0.086), silver, 0.071)
        s.link((0.14, y, 0.0), (0.593, 0.057 * j, 0.0), 0.019, composite, n=13)
        s.link((0.187, j * 0.281, 0.0), (0.591, j * 0.374, 0.0), 0.016, liner, n=13)
        s.link(mix(a, b, 0.591), mix(a, b, 0.787), 0.053, brass, n=19)
        cap(s, T(0.614, j * 0.826, 0.046), 0.022, liner, True)
        path = [
            (0.063, j * 0.084, -0.014),
            (0.144, j * 0.111, -0.037),
            (0.277, j * 0.176, -0.041),
            (0.456, j * 0.164, -0.026),
            (0.586, j * 0.137, -0.019),
        ]
        harness(s, I, path, 0.011, coating, 3)
    s.link((0.241, -0.32, 0.0), (0.241, 0.32, 0.0), 0.014, iridium, n=12)
    s.link((0.471, -0.646, 0.0), (0.471, 0.646, 0.0), 0.021, liner, n=14)
    s.box((0.527, 0.0, 0.0), (0.157, 0.261, 0.069), silver, 0.069)
    s.box((0.529, 0.0, 0.036), (0.113, 0.213, 0.017), composite, 0.041)


FLEX_BASE = 0.051
FLEX_FACE = 0.041
FLEX_LENGTH = 0.271


def flex(angle):
    # Fixed-length insulated copper circuit in a bisecting frame. With the
    # hinge rotation known the half chord and its axial offset are fixed.
    # Solve the remaining loop height using the integrated parabola length.
    d = PIN + FLEX_FACE
    span = FLEX_BASE * cos(angle) + d * sin(angle)
    offset = FLEX_BASE * sin(angle) - d * cos(angle)
    lo = 0.0
    hi = FLEX_LENGTH * 0.5
    for _ in range(19):
        h = 0.5 * (lo + hi)
        ratio = 2.0 * h / span
        length = span * (hypot(1.0, ratio) + asinh(ratio) / ratio)
        if length > FLEX_LENGTH:
            hi = h
        else:
            lo = h
    return (span, offset, 0.5 * (lo + hi), FLEX_LENGTH)


@lru_cache(1)
def harness_leaf():
    t, y = np.meshgrid(np.linspace(-1.0, 1.0, 51), np.array([-0.0187, 0.0187]))
    return surface(t, y, 0.0)


def feeds(s, side, sign):
    # The bonded pads on the two leaves are independent. There is only
    # one bridge per pair, in the coordinates of the driving leaf.
    at = side * sign
    strip = finish("d08d37", 0.579, 0.273, 407)
    y0 = (-0.667, -0.591, 0.591, 0.667)
    x = LENGTH_LEAF if side > 0 else 0.0
    plugs = v([T(x - side * FLEX_BASE, y, -at * FLEX_FACE) @ Y(0.5 * pi * (1.0 + at)) for y in y0])
    s.add(cube(0.047, 1), plugs @ T(0.0, 0.0, -0.013) @ S(0.067, 0.056, 0.031), liner)
    s.add(cube(0.031, 1), plugs @ T(0.0, 0.0, 0.0013) @ S(0.043, 0.047, 0.009), brass)
    s.add(cube(0.0), plugs @ T(-0.011, 0.0, 0.007) @ S(0.011, 0.041, 0.004), brushed)
    if side > 0:
        for y in y0:
            s.add(harness_leaf(), I, strip, extra=(x, y, at * PIN, at))


def leaf_hinge(s, i):
    j = 1.0 - 2.0 * (i % 2)
    for side in (-1, 1):
        if i == 0 and side < 0:
            continue
        if i == N_LEAVES - 1 and side > 0:
            continue
        feeds(s, side, j)
        # The driven half carries the pin, thrust bearing and damper
        # between the two receiving lugs on the neighbouring leaf.
        m = T(LENGTH_LEAF if side > 0 else 0.0, 0.0, j * side * PIN)
        bearing = side > 0
        y = np.array([-0.847, -0.401, 0.401, 0.847])
        poses = series(np.stack((y * 0.0, y, y * 0.0), axis=-1)) @ m
        if bearing:
            s.add(drum(18, 0.063), poses @ S(0.011, 0.214, 0.011), iridium)
            s.add(drum(24, 0.063), poses @ S(0.024, 0.081, 0.024), brass)
            s.add(drum(17, 0.047), poses @ S(0.026, 0.043, 0.026), silver)
            brace(s, poses, (-0.041, 0.0, -j * PIN), (0.0, 0.0, 0.0), 0.057, 0.029, brushed)
            for h in (-0.096, 0.096):
                s.add(drum(18, 0.033), poses @ T(0.0, h) @ S(0.021, 0.017, 0.021), liner)
                s.add(drum(7, 0.021), poses @ T(0.0, h * 1.11) @ S(0.014, 0.014, 0.014), silver)
        else:
            for h in (-0.061, 0.061):
                s.add(drum(22, 0.047), poses @ T(0.0, h) @ S(0.023, 0.037, 0.023), brushed)
                brace(s, poses, (0.041, h, j * PIN), (0.0, h, 0.0), 0.017, 0.031, iridium)
        s.add(
            cube(0.041, 1),
            poses @ T(-side * 0.076, 0.0, -side * j * PIN) @ S(0.114, 0.193, 0.054),
            liner,
        )
        for h in (-0.063, 0.063):
            cap(s, poses @ T(-side * 0.083, h, -side * j * PIN + 0.027), 0.0093, brushed)
        if bearing:
            # Visible torsion tube across the centre of the seam.
            s.add(drum(14, 0.014), m @ S(0.013, 0.691, 0.013), iridium)
            for h in (-0.173, 0.173):
                s.add(drum(17, 0.029), m @ T(0.0, h) @ S(0.027, 0.197, 0.027), liner)
                b = m @ T(0.0, h) @ Z(pi * 0.5) @ row(0.157, 7) @ Z(-pi * 0.5)
                s.add(drum(13, 0.0), b @ S(0.028, 0.009, 0.028), gilding)
                brace(s, m, (-0.081, h, -j * PIN), (0.0, h, 0.0), 0.039, 0.014, brushed)


@lru_cache(8)
def blank(depth):
    # A minute bow of the honeycomb panel changes the Fresnel highlight
    # at grazing angles, while the actual perimeter remains in the frame.
    u, w = np.meshgrid(np.linspace(0.0, 1.0, 27), np.linspace(0.0, 1.0, 34))
    z = depth * np.sin(pi * u) * np.sin(pi * w)
    return surface(u - 0.5, w - 0.5, z, uv=np.stack((u, w), axis=-1))


@lru_cache(1)
def cells():
    # 70 individually chamfered cover slips per module. The chart spans
    # the complete module, so ribbons cross the correct trimmed edges.
    u, w = np.meshgrid(np.arange(5) + 0.5, np.arange(14) + 0.5)
    centres = np.stack((u.ravel(), w.ravel()), axis=-1)[:, None, :] / v([5.0, 14.0])
    poly = v(
        [
            [-0.369, -0.471],
            [0.369, -0.471],
            [0.479, -0.303],
            [0.479, 0.303],
            [0.369, 0.471],
            [-0.369, 0.471],
            [-0.479, 0.303],
            [-0.479, -0.303],
        ]
    )
    rings = np.concatenate((poly * 0.891, poly * 0.963, poly), axis=0)
    face = np.concatenate((np.zeros((1, 2)), rings), axis=0)
    uv = centres + face[None, :, :] / v([5.0, 14.0])
    x = uv[:, :, 0]
    y = uv[:, :, 1]
    z = 0.0037 * np.sin(pi * x) * np.sin(pi * y)
    z[:, 9:17] -= 0.00007
    z[:, 17:] -= 0.00081
    p = np.stack((x - 0.5, y - 0.5, z), axis=-1)
    nx = -pi * 0.0037 * np.cos(pi * x) * np.sin(pi * y)
    ny = -pi * 0.0037 * np.sin(pi * x) * np.cos(pi * y)
    nx[:, 9:17] += 0.143 * poly[None, :, 0]
    ny[:, 9:17] += 0.171 * poly[None, :, 1]
    nx[:, 17:] += 0.491 * poly[None, :, 0]
    ny[:, 17:] += 0.671 * poly[None, :, 1]
    ns = unit(np.stack((nx, ny, np.ones_like(z)), axis=-1))
    faces = []
    for i in range(8):
        j = 1 + i
        k = 1 + (i + 1) % 8
        faces.append((0, j, k))
        for ring in (0, 8):
            faces.extend(
                [(j + ring, j + ring + 8, k + ring + 8), (j + ring, k + ring + 8, k + ring)]
            )
    idx = np.array(faces)[None, :, :] + 25 * np.arange(len(centres))[:, None, None]
    return Shape(p, idx, ns, uv)


@lru_cache(1)
def ribbons():
    # Paired welds land on each neighbouring cover strip. The slightly
    # raised middle of each foil contact crosses the open glass seam.
    x, y = np.meshgrid((np.arange(10) + 0.5) * 0.1, np.arange(1, 14) / 14.0)
    x = x.reshape(-1, 1, 1)
    y = y.reshape(-1, 1, 1)
    dx, dy = np.meshgrid(np.array([-0.0047, 0.0047]), np.linspace(-0.00337, 0.00337, 6))
    u, w = np.broadcast_arrays(x + dx, y + dy)
    z = 0.0037 * np.sin(pi * u) * np.sin(pi * w) + 0.000263 + 0.00041 * np.cos(pi * dy / 0.00674)
    points = np.stack((u - 0.5, w - 0.5, z), axis=-1)
    idx = gridcols(2, 6)[None] + 12 * np.arange(len(x))[:, None, None]
    return Shape(points, idx)


def leaf(s, i):
    if i == 0:
        drive(s)
    leaf_hinge(s, i)
    a = 0.577 if i == 0 else 0.031
    b = LENGTH_LEAF - 0.031
    length = b - a
    centre = (a + b) * 0.5
    width = HEIGHT
    edge = 0.034
    m = T(centre, 0.0, 0.0)
    # Venting composite frame with tapered edge slats and insulated
    # silver cell interconnects. Both faces carry photovoltaic cells.
    s.add(cube(0.037, 1), m @ S(length, width, 0.031), composite)
    for side in (-1, 1):
        s.add(cube(0.013, 1), m @ T((length - edge) * 0.5 * side) @ S(edge, width, 0.063), liner)
        s.add(
            cube(0.017, 1), m @ T(0.0, (width - edge) * 0.5 * side) @ S(length, edge, 0.063), silver
        )
        t = m @ T(0.0, (width - 0.0791) * 0.5 * side, 0.026)
        s.add(cube(0.0), t @ S(length - 0.069, 0.019, 0.011), brass)
        u = t @ row(length - 0.123, 13)
        cap(s, u @ T(0.0, 0.0, 0.006), 0.0083, liner)
    cols = 3 if i == 0 else 4
    rows = 2
    n, m0 = np.meshgrid(np.arange(cols), np.arange(rows))
    pitch_x = (length - 0.103) / cols
    pitch_y = (width - 0.109) / rows
    size_x = pitch_x - 0.019
    size_y = pitch_y - 0.025
    u = centre + (n.reshape(-1) - 0.5 * (cols - 1)) * pitch_x
    w = (m0.reshape(-1) - 0.5 * (rows - 1)) * pitch_y
    tiles = series(np.stack((u, w, u * 0.0), axis=-1))
    s.add(cube(0.0), tiles @ S(size_x + 0.007, size_y + 0.011, 0.041), dark)
    for side in (-1, 1):
        datum = tiles @ T(0.0, 0.0, 0.0223 * side) @ Y(pi * 0.5 * (1 - side))
        coat = finish("1d4187", 0.47, 0.167, 400, 5.0, 14.0)
        chart = datum @ S(size_x, size_y, 1.0)
        s.add(blank(0.0037), chart @ T(0.0, 0.0, -0.00089), dark)
        s.add(cells(), chart, coat, extra=(side, i, 0.0, 0.0))
        s.add(ribbons(), chart, silver)
        s.add(cube(0.0), m @ T(0.0, 0.0, 0.021 * side) @ S(length - 0.091, 0.011, 0.007), silver)
        for j in (-1, 1):
            t = tiles @ T(size_x * 0.507 * j, 0.0, 0.0217 * side)
            s.add(cube(0.0), t @ S(0.0043, size_y + 0.013, 0.006), gilding)
        for j in (-1, 1):
            t = tiles @ T(0.0, size_y * 0.508 * j, 0.022 * side)
            s.add(cube(0.0), t @ S(size_x, 0.0047, 0.004), brushed)
            s.add(cube(0.0), t @ T(0.0, 0.0037 * j, 0.0) @ S(size_x, 0.0013, 0.003), brass)
    # Modest thermal strap and local diode-access hatch at the ends.
    for j in (-1, 1):
        m0 = m @ T((length - 0.063) * 0.5 * j, 0.0, 0.03)
        s.add(cube(0.041), m0 @ S(0.064, 0.207, 0.023), liner)
        s.add(cube(0.0), m0 @ T(0.0, 0.0, 0.013) @ S(0.057, 0.127, 0.016), chromate)
        for h in (-0.081, 0.081):
            cap(s, m0 @ T(0.0, h, 0.011), 0.01, silver)
    if i == N_LEAVES - 1:
        t = T(b + 0.019)
        s.add(cube(0.027), t @ S(0.031, width, 0.079), silver)
        for j in (-1, 1):
            t0 = t @ T(0.0, 0.864 * j)
            s.add(cube(0.071), t0 @ S(0.063, 0.161, 0.091), liner)
            s.add(cube(0.031), t0 @ T(0.0, 0.0, 0.047) @ S(0.043, 0.124, 0.004), ceramic)
            s.add(cube(0.0), t0 @ T(0.0, 0.0, 0.051) @ S(0.037, 0.031, 0.004), saffron)


def restraint(s, k):
    # A captive, reusable hold-down. Lift the compression pad off the
    # outer rail before withdrawing its carriage into the fixed socket.
    # No pin or lid is ejected into the path of a deploying leaf.
    group = s.parent
    # The restraint is centred on the physical rail, not the hinge line.
    end = leaves(155.664, 1.0)[-1]
    contact = end[:3, :3] @ v([LENGTH_LEAF - 0.054, 0.5 * HEIGHT, 0.0]) + end[:3, 3]
    m = T(1.197 * k, float(contact[1]) + 0.1815, float(contact[2])) @ S(k, 1.0, 1.0)
    seat = float(contact[0]) - 1.197
    travel = seat - 0.449
    fixed = m @ T(0.101, 0.0, 0.0)
    s.add(cube(0.043), fixed @ S(0.189, 0.299, 0.371), liner)
    s.add(cube(0.093), fixed @ T(0.064, 0.0, 0.0) @ S(0.141, 0.243, 0.317), brushed)
    s.add(cube(0.161), fixed @ T(0.123, 0.0, 0.0) @ S(0.107, 0.197, 0.261), coating)
    for y in (-0.089, 0.091):
        p = fixed @ T(0.143, y, 0.0) @ Y(pi * 0.5)
        cap(s, p @ row(0.211, 2), 0.016, liner, True)
    # Guide wipers, end plates and the three ways for the carriage.
    for j in (-1, 1):
        p = m @ T(0.278, 0.0, j * 0.067) @ Z(-pi * 0.5)
        for x, r, w, surf in [
            (0.0, 0.046, 0.017, brushed),
            (0.009, 0.039, 0.011, brass),
            (0.016, 0.033, 0.009, liner),
        ]:
            s.add(drum(24, 0.07), p @ T(0.0, x) @ S(r, w, r), surf)
        cap(s, m @ T(0.277, 0.071 * j, 0.0) @ Y(pi * 0.5) @ row(0.189, 3), 0.011, silver, True)
        cap(s, m @ T(0.176, 0.081 * j, 0.166) @ row(0.049, 2), 0.011, silver, True)

    # Main piston and two anti-rotation guides retract into the body.
    def shuttle(c):
        return m @ T(seat - travel * ramp((c.t - 155.781) / 0.493, 0.281))

    s.under(s.group(shuttle))
    for j in (-1, 1):
        p = T(0.0, 0.0, j * 0.067)
        strut(s, p, (-0.761, 0.0, 0.0), (-0.029, 0.0, 0.0), 0.026, iridium, 18)
        strut(s, p, (-0.131, 0.0, 0.0), (-0.051, 0.0, 0.0), 0.041, brass, 18)
        strut(s, p, (-0.104, 0.0, 0.0), (-0.071, 0.0, 0.0), 0.044, liner, 18)
        for q in range(9):
            s.add(
                drum(16, 0.011),
                p @ T(-0.16 - 0.051 * q) @ Z(pi * 0.5) @ S(0.0267, 0.009, 0.0267),
                liner,
            )
    s.box((-0.413, 0.021, 0.0), (0.779, 0.051, 0.097), liner, 0.013)
    s.box((0.0, 0.0, 0.0), (0.141, 0.111, 0.227), silver, 0.071)
    s.box((0.0, 0.0, 0.114), (0.103, 0.087, 0.009), liner, 0.061)
    s.box((0.0, 0.0, 0.119), (0.029, 0.073, 0.003), saffron, 0.0)
    for j in (-1, 1):
        cap(s, T(0.037 * j, 0.0, 0.12) @ Z(pi * 0.5) @ row(0.057, 2), 0.0093, brushed, True)
        cap(
            s,
            T(0.071, 0.0, 0.087 * j) @ Y(pi * 0.5) @ Z(pi * 0.5) @ row(0.063, 2),
            0.0111,
            liner,
            True,
        )
        cap(s, T(0.0, 0.053, 0.088 * j) @ X(-pi * 0.5) @ row(0.086, 2), 0.0111, liner, True)
    s.cyl((0.0, 0.0, 0.0), 0.065, 0.127, coating, n=36)
    s.cyl((0.0, 0.054, 0.0), 0.071, 0.029, brass, n=31)
    s.cyl((0.0, 0.066, 0.0), 0.067, 0.014, iridium, n=42)
    circle(s, T(0.0, 0.071, 0.0) @ X(-pi * 0.5), 0.053, 9, 0.0067, liner)
    s.cyl((0.0, -0.061, 0.0), 0.061, 0.017, brushed, n=30)
    # A machined shaft retracts into the solenoid. All external parts
    # clear the underside of the sleeve when the end stop is reached.
    s.under(s.group(lambda c: T(0.0, 0.0465 * ramp((c.t - 155.664) / 0.124, 0.273), 0.0)))
    s.cyl((0.0, -0.013, 0.0), 0.033, 0.287, iridium, n=19)
    s.cyl((0.0, 0.133, 0.0), 0.057, 0.031, liner, n=8)
    s.cyl((0.0, 0.147, 0.0), 0.039, 0.009, brass, n=26)
    cap(s, T(0.0, 0.151, 0.0) @ X(-pi * 0.5), 0.021, iridium, True)
    s.cyl((0.0, -0.147, 0.0), 0.051, 0.027, gilding, n=27)
    s.cyl((0.0, -0.141, 0.0), 0.052, 0.007, liner, n=32)
    s.cyl((0.0, -0.124, 0.0), 0.039, 0.009, iridium, n=27)
    s.box((0.0, -0.167, 0.0), (0.079, 0.029, 0.147), coating, 0.047)
    s.under(group)


def wings(s):
    group = s.parent
    for side in (-1, 1):
        restraint(s, side)
        spindle(s, side)
        for q in range(N_LEAVES):
            s.under(s.group(lambda c, k=side, i=q: leaves(c.t, k)[i]))
            leaf(s, q)
            s.under(group)
