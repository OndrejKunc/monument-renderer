"""A swept-wing European long-haul twinjet. Lengths in metres, nose at +Z."""

from form import *
from scipy.interpolate import PchipInterpolator
from typefoundry import legend
from alps_panels import patch, pane, combine, rounded_uv
from alps_turbo import inlet, turbine, begin
from massif import altitude, mountains

ivory = mat("e4e9ec", 0.19, 0.281, 0.0, 0.035)
paint = mat("e4e9ec", 0.161, 0.276, 0.0, 0.0, 145)
dorsal = mat("ecefeb", 0.183, 0.246, 0.0, 0.031)
pearl = mat("ced7e1", 0.33, 0.291, 0.0, 0.044)
midnight = mat("092552", 0.249, 0.272, 0.009, 0.038)
navy = mat("071b3a", 0.31, 0.282, 0.0, 0.064)
mask = mat("0b141f", 0.38, 0.276, 0.0, 0.023)
dark = mat("171f27", 0.62, 0.414, 0.0, 0.092)
rubber = mat("22242a", 0.111, 0.484, 0.0, 0.057)
steelblue = mat("718194", 0.749, 0.226, 0.0, 0.066)
golden = mat("ecaf43", 0.49, 0.292, 0.061, 0.116)
glass = mat("101a26", 0.447, 0.127, 0.0, 0.0, 148, 0.0)
laminate = mat("122438", 0.58, 0.121, 0.0, 0.0, 148, 1.0)
signal = mat("98292a", 0.331, 0.421, 0.0, 0.17)

# Longitudinal stations. Cabin width, crown and keel follow independent
# splines to leave room for the APU and the forward-sloping pressure dome.
sections = v(
    [
        [-33.06, 0.171, 1.752, 1.397],
        [-32.61, 0.297, 1.848, 1.142],
        [-30.3, 0.73, 2.067, 0.551],
        [-27.0, 1.26, 2.371, -0.279],
        [-23.0, 1.983, 2.686, -1.301],
        [-19.77, 2.594, 2.89, -2.253],
        [-15.46, 2.866, 2.971, -2.835],
        [-12.6, 2.94, 2.98, -2.98],
        [18.1, 2.94, 2.98, -2.98],
        [23.0, 2.878, 2.94, -2.948],
        [25.0, 2.81, 2.891, -2.856],
        [26.34, 2.683, 2.716, -2.73],
        [27.49, 2.504, 2.436, -2.573],
        [28.73, 2.18, 1.999, -2.374],
        [29.581, 1.892, 1.378, -2.221],
        [30.26, 1.571, 0.757, -2.036],
        [30.73, 1.392, 0.467, -1.882],
        [31.32, 1.163, 0.298, -1.668],
        [31.91, 0.934, 0.137, -1.477],
        [32.39, 0.651, -0.062, -1.268],
        [32.72, 0.411, -0.267, -1.053],
        [32.878, 0.248, -0.417, -0.914],
        [32.96, 0.141, -0.528, -0.804],
        [32.991, 0.084, -0.581, -0.741],
        [33.0, 0.0, -0.655, -0.655],
    ]
)
profile = PchipInterpolator(sections[:, 0], sections[:, 1:])
slope = profile.derivative()


def hull(z, angle, offset=0.0):
    w, top, base = np.moveaxis(profile(z), -1, 0)
    return np.stack(
        np.broadcast_arrays(
            np.sin(angle) * (w + offset),
            (top + base) * 0.5 + np.cos(angle) * ((top - base) * 0.5 + offset),
            z,
        ),
        axis=-1,
    )


def side(z, y, k, offset=0.0):
    w, top, base = np.moveaxis(profile(z), -1, 0)
    a = np.arccos(np.clip((2 * y - top - base) / (top - base), -1.0, 1.0))
    return hull(z, a * k, offset)


def nose(s):
    # The windshield edge was lofted through four stations per side. The
    # centre panes rake back further than the side panes. The two sides
    # meet at the centre pillar, with independent gaskets and wiper arms.
    seams = np.array([0.0, 0.38, 0.713, 1.0])
    outline = np.array(
        [
            [0.0, 30.381, 0.0, 29.272],
            [0.666, 29.997, 0.527, 28.951],
            [1.157, 28.651, 0.919, 27.976],
            [1.393, 26.984, 1.116, 26.479],
        ]
    )
    eyes = PchipInterpolator(seams, outline)

    def screen(u, f, k, off):
        lo, z0, hi, z1 = np.moveaxis(eyes(u), -1, 0)
        return hull(z0 + (z1 - z0) * f, k * (lo + (hi - lo) * f), off)

    for k in (-1, 1):
        u, w = rounded_uv(0.121, 0.393, 49, 11)
        # Charcoal surround and the sealing band under the frames.
        q = screen(u * 1.061, -0.099 + w * 1.179, k, 0.012)
        s.add(patch(q, u, w), I, mask)
        for i, (l, r) in enumerate(zip(seams, seams[1:])):
            u, w = rounded_uv((0.064, 0.089, 0.147)[i], 0.141, 16, 12)
            for margin, depth, surf in [
                (0.002, 0.021, steelblue),
                (0.007, 0.028, dark),
                (0.0138, 0.036, laminate),
            ]:
                x = mix(l + margin, r - margin, u)
                h = mix(0.009 + margin * 4.0, 0.993 - margin * 4.0, w)
                p = screen(x, h, k, depth)
                if surf is laminate:
                    s.add(pane(p, u, w), I, surf)
                else:
                    s.add(patch(p, u, w), I, surf)
        # Light shields are seated against the lower edge of the frame.
        path = screen(np.linspace(0.012, 0.301, 12), np.linspace(0.083, 0.147, 12), k, 0.049)
        s.pipe(path, 0.0148, rubber, n=8)
        s.link(screen(0.329, 0.001, k, 0.043), path[6], 0.013, steelblue, n=8)
        for j in range(3):
            z = 28.991 + j * 0.317
            pt = side(z, -0.301 - 0.13 * j, k, 0.016)
            s.add(ball(12, 6), T(pt) @ S(0.059, 0.071, 0.203), steelblue)
            s.link(pt, pt + v([0.161 * k, -0.038, 0.169]), 0.024, silver, n=8)
    for z, b, col in [(31.061, 0.014, dark), (31.042, 0.011, steelblue), (32.746, 0.004, pearl)]:
        ring = hull(v([[z - b], [z + b]]), np.linspace(0, tau, 149)[None, :], 0.009)
        s.add(patch(ring), I, col)
    for a in np.linspace(0.0, tau, 9, endpoint=False):
        z = np.linspace(31.1, 32.742, 33)
        s.pipe(hull(z, a, 0.006), 0.0081, pearl, n=6)


@lru_cache(1)
def title():
    import trimesh

    label, width = legend("EUROPE", 0.104, 758)
    # A thin coat of paint follows the body. Tessellate the front face
    # before conforming it, including the long, otherwise flat letter stems.
    f = label.indices[label.data[label.indices, 2].min(axis=1) > 0.0]
    a, faces = trimesh.remesh.subdivide_to_size(label.data[:, :3], f, max_edge=0.066, max_iter=7)
    return a[:, :2] * (10.33 / width), faces


def cabin(s):
    rims = []
    seals = []
    portholes = []
    outlines = []
    doors = []
    rivets = []
    latches = []
    red = []
    stations = (22.83, 7.625, -6.047, -18.844)
    for k in (-1, 1):
        a, faces = title()
        z = 15.23 - k * a[:, 0]
        s.add(Shape(side(z, 1.602 + 0.934 * a[:, 1], k, 0.010), faces), I, midnight)
        # Window foils and lip seals sit against the skin. Use different
        # panels for the passenger row, door lites and pressure relief valves.
        u, vv = rounded_uv(0.417, 0.326, 3, 4, 3)
        for j in np.arange(-19.932, 24.47, 0.793):
            if min(abs(j - t) for t in stations) < 0.869:
                continue
            for scale, depth, layer in [
                (1.0, 0.017, rims),
                (0.886, 0.024, seals),
                (0.741, 0.031, portholes),
            ]:
                points = side(
                    j + 0.377 * scale * (u - 0.5), 0.312 + 0.519 * scale * (vv - 0.5), k, depth
                )
                layer.append(patch(points, u, vv))
        for j in stations:
            u0, v0 = rounded_uv(0.153, 0.087, 4, 11)
            for w, h, off, layer in [(1.241, 2.167, 0.013, outlines), (1.198, 2.121, 0.021, doors)]:
                layer.append(
                    patch(side(j + w * (u0 - 0.5), 0.171 + h * (v0 - 0.5), k, off), u0, v0)
                )
            for w, h, off, layer in [(0.276, 0.366, 0.029, rims), (0.218, 0.324, 0.037, portholes)]:
                layer.append(patch(side(j + w * (u - 0.5), 0.473 + h * (vv - 0.5), k, off), u, vv))
            # Latch trim, key barrel and two red safety marks.
            for x, y, w, h, off, layer in [
                (0.19, -0.031, 0.312, 0.164, 0.038, rivets),
                (0.201, -0.033, 0.206, 0.051, 0.041, latches),
                (-0.306, -0.066, 0.161, 0.147, 0.038, red),
                (0.0, 1.103, 0.361, 0.057, 0.032, red),
            ]:
                layer.append(patch(side(j + x + w * (u - 0.5), y + h * (vv - 0.5), k, off), u, vv))
            for y in (0.978, -0.613):
                rivets.append(patch(side(j + 0.548 + 0.094 * u, y + 0.105 * vv, k, 0.032), u, vv))
        # Service stencils at the forward door, metal cargo hatch surrounds.
        u0, v0 = rounded_uv(0.071, 0.088, 7, 9)
        for j in (-13.43, 13.07):
            for d, off, layer in [(0.0, 0.013, outlines), (0.046, 0.021, latches)]:
                zz = j + (u0 - 0.5) * (3.22 - d)
                a = 2.215 + (v0 - 0.5) * (0.535 - d * 0.39)
                layer.append(patch(hull(zz, k * a, off), u0, v0))
        for j in (20.966, 24.393):
            for m in (-1, 1):
                y = 1.05 + m * 0.047
                latches.append(patch(side(j + u * 0.44, y + vv * 0.031, k, 0.021), u, vv))
    for parts, col in [
        (rims, steelblue),
        (seals, rubber),
        (portholes, glass),
        (outlines, dark),
        (doors, paint),
        (rivets, steelblue),
        (latches, navy),
        (red, signal),
    ]:
        combine(s, parts, col)


def livery(s):
    z = np.r_[
        np.linspace(-33.06, -14.0, 71, endpoint=False),
        np.linspace(-14.0, 19.0, 23, endpoint=False),
        np.linspace(19.0, 31.82, 134, endpoint=False),
        np.linspace(31.82, 32.883, 32, endpoint=False),
        np.linspace(32.883, 33.0, 22),
    ][:, None]
    q = np.arange(172)[None, :] * tau / 172
    mesh = hull(z, q)
    s.add(surface(*mesh.transpose(2, 0, 1), closed=True, flip=True), I, paint)
    nose(s)
    cabin(s)
    # Independent exhaust, a low-drag dorsal antenna and two blade aerials.
    s.add(
        lathe(
            [(0.167, -0.216), (0.164, -0.291), (0.197, -0.339), (0.196, 0.104), (0.156, 0.196)], 44
        ),
        T(0.0, 1.573, -32.938) @ X(pi / 2),
        steel,
    )
    s.cyl((0.0, 1.576, -33.112), 0.163, 0.046, mask, X(pi / 2), n=38, b=0.06)
    s.add(ball(36, 19), T(0.0, 2.916, -12.1) @ S(0.779, 0.192, 1.41), ivory)
    s.add(ball(32, 14), T(0.0, 2.96, 2.26) @ S(0.117, 0.067, 0.191), lit("ff2619", 4.4))
    fin = solid([(-0.286, -0.182), (-0.193, 0.401), (-0.055, 0.401), (0.209, -0.104)], 0.048)
    for z, y in [(10.5, 2.98), (-7.3, 2.98), (-22.11, 2.716)]:
        s.add(fin, T(0.0, y, z) @ Y(-pi / 2), pearl)


# Span, height at 1/4 chord, leading & trailing Z, section depth and local cant.
wing_sections = np.array(
    [
        (1.3, -0.531, 8.086, -7.13, 1.66, 0.0),
        (3.0, -0.596, 7.519, -6.86, 1.43, 0.0),
        (7.0, -0.389, 5.072, -6.429, 1.12, 0.0),
        (12.0, 0.11, 2.035, -5.921, 0.838, 0.0),
        (19.0, 0.947, -2.14, -8.311, 0.52, 0.0),
        (27.0, 2.0, -6.95, -10.77, 0.27, 0.09),
        (30.008, 2.604, -8.969, -11.839, 0.172, 0.241),
        (31.279, 3.124, -10.093, -12.316, 0.151, 0.493),
        (31.911, 3.785, -11.021, -12.75, 0.118, 0.913),
        (32.312, 4.817, -12.49, -13.492, 0.084, 1.158),
        (32.414, 5.093, -13.0, -13.769, 0.062, 1.263),
        (32.458, 5.184, -13.359, -13.838, 0.053, 1.298),
        (32.461, 5.196, -13.551, -13.731, 0.013, 1.312),
    ]
)
rudder_sections = np.array(
    [
        (1.284, 0.0, -19.071, -30.177, 1.034, 0.0),
        (2.396, 0.0, -18.281, -30.684, 0.962, 0.0),
        (3.193, 0.0, -21.207, -30.926, 0.884, 0.0),
        (4.197, 0.0, -23.119, -31.046, 0.793, 0.0),
        (7.471, 0.0, -26.127, -31.562, 0.514, 0.0),
        (10.49, 0.0, -28.811, -31.957, 0.27, 0.0),
        (10.84, 0.0, -29.154, -31.981, 0.18, 0.0),
        (10.916, 0.0, -29.376, -31.922, 0.07, 0.0),
        (10.927, 0.0, -29.57, -31.881, 0.0081, 0.0),
    ]
)
stabilizer_sections = np.array(
    [
        (0.34, 1.192, -21.949, -28.514, 0.857, 0.0),
        (2.0, 1.362, -23.0, -28.874, 0.656, 0.0),
        (5.5, 2.103, -25.464, -29.827, 0.384, 0.0),
        (9.63, 2.934, -28.421, -30.482, 0.136, 0.0),
        (9.987, 3.016, -28.846, -30.523, 0.083, 0.0),
        (10.016, 3.022, -29.107, -30.482, 0.016, 0.0),
    ]
)
wing_at = PchipInterpolator(np.arange(len(wing_sections)), wing_sections)


@lru_cache(6)
def aero(which, k):
    rows = (wing_sections, stabilizer_sections, rudder_sections)[which]
    n = (169, 88, 102)[which]
    sec = PchipInterpolator(np.arange(len(rows)), rows)(np.linspace(0, len(rows) - 1, n)[:, None])
    dx, dy, zfront, zback, thick, cant = sec.transpose(2, 0, 1)
    # Continuous cambered pressure and suction faces. The trailing edge closes
    # to the same point as the first section, even through the winglet bend.
    a = tau * np.arange(128)[None, :] / 128
    h = 0.5 - 0.5 * np.cos(a)
    camber = 0.0 if which else 0.117
    t = 5.0 * (0.2969 * np.sqrt(h) - 0.126 * h - 0.3516 * h * h + 0.2843 * h**3 - 0.1036 * h**4)
    d = thick * (t * np.sign(np.sin(a)) + camber * np.sin(pi * h))
    x = k * (dx - d * np.sin(cant))
    y = dy + d * np.cos(cant)
    if which == 2:
        x, y = y, x
    coords = np.stack(np.broadcast_arrays(h, dx), axis=2)
    return surface(x, y, zfront + (zback - zfront) * h, uv=coords, closed=True)


def flex(x):
    # Rigid housings and their beacons follow the local flex of the composite
    # shell. Match the bending mode in alps_geo, including its local slope.
    def bend(c):
        k = 1 if x > 0.0 else -1
        sec = c.t - 29.0
        peak = (
            0.353 * sin(sec * 3.13) + 0.154 * sin(sec * 5.31 + 0.621) + k * 0.074 * sin(sec * 4.29)
        )
        u = max(0.0, abs(x) - 11.1) / 21.4
        return T(x, peak * u * u, 0.0) @ Z(k * 2.0 * u * peak / 21.4) @ T(-x, 0.0, 0.0)

    return bend


def flap_canoes(s, k):
    # A row of link housings under the trailing edge meets the rail doors
    # through a recessed, metallic hinge. Tip length reduces outboard.
    u = np.array(
        [
            [0.024, -1.89],
            [0.368, -1.531],
            [0.633, -1.221],
            [0.86, -0.716],
            [1.01, -0.34],
            [1.067, 0.073],
            [0.87, 0.86],
            [0.567, 1.48],
            [0.12, 1.781],
            [0.0, 1.84],
        ]
    )
    car = lathe(u, 22, smoothness=True)
    for i in [1.74, 2.641, 3.349, 4.056, 4.705, 5.363]:
        x, y, a, b, h, cant = wing_at(i)
        parent = s.parent
        s.under(s.group(flex(k * x)))
        m = T(k * x, y - 0.282 * h, b + 0.444 * h) @ X(pi / 2 - 0.039)
        s.add(car, m @ S(0.214 * h, 1.107 * h, 0.358 * h), ivory)
        s.add(wheel(0.876, 25), m @ S(0.227 * h, 0.035 * h, 0.38 * h), steelblue)
        s.add(
            cube(0.127, 1),
            T(k * x, y - 0.116 * h, b + 0.443 * h) @ S(0.29 * h, 0.571 * h, 1.967 * h),
            pearl,
        )
        s.under(parent)


def pylons(s, k):
    # The belly fairing tapers at both ends, fairing the swept wing root
    # and the inboard hinge into the pressure vessel.
    rows = np.array(
        [
            [-10.817, 0.33, 0.041, -1.3],
            [-9.816, 1.157, 0.403, -1.312],
            [-7.16, 1.759, 1.03, -1.476],
            [-3.568, 2.113, 1.36, -1.408],
            [2.41, 2.033, 1.24, -1.317],
            [6.396, 1.692, 0.911, -1.408],
            [9.47, 1.091, 0.318, -1.231],
            [10.78, 0.154, 0.046, -1.223],
        ]
    )
    z = np.linspace(rows[0, 0], rows[-1, 0], 87)[:, None]
    rx, ry, mid = PchipInterpolator(rows[:, 0], rows[:, 1:])(z).transpose(2, 0, 1)
    a = np.linspace(0, tau, 71, endpoint=False)[None, :]
    mesh = surface(k * (1.421 + rx * np.cos(a)), mid + ry * np.sin(a), z, closed=True)
    s.add(mesh, I, pearl)

    # Symmetric aerofoil on the pylon, leading the fan load into the spar.
    rows = np.array(
        [
            [-0.537, 0.036, 5.171, 0.317],
            [-0.457, 0.113, 5.446, 0.369],
            [-0.362, 0.196, 5.351, 0.366],
            [-0.046, 0.316, 4.514, 0.292],
            [0.433, 1.4, 2.816, 0.138],
        ]
    )
    y = np.linspace(rows[0, 0], rows[-1, 0], 39)[:, None]
    rear, front, x = PchipInterpolator(rows[:, 0], rows[:, 1:])(y).transpose(2, 0, 1)
    z = rear + (front - rear) * (0.5 + 0.5 * np.cos(a))
    s.add(surface(k * (10.43 + x * np.sin(a)), y, z, closed=True), I, ivory)
    s.add(ball(36, 18), T(k * 10.43, -0.343, 4.761) @ X(0.103) @ S(0.311, 0.191, 0.699), pearl)
    s.add(ball(28, 14), T(k * 10.43, -0.416, 4.787) @ X(0.103) @ S(0.317, 0.139, 0.671), steelblue)
    s.add(ball(22, 14), T(k * 10.43, -0.326, -0.513) @ S(0.31, 0.377, 1.118), pearl)


def airplane(s):
    livery(s)
    s.add(aero(2, 1), I, mat("112b4c", 0.19, 0.25, 0.0, 0.0, 146, 2.0))
    for k in (-1, 1):
        for which in (0, 1):
            s.add(aero(which, k), I, mat("d7dde1", 0.21, 0.281, 0.0, 0.0, 146, float(which)))
        flap_canoes(s, k)
        pylons(s, k)
        parent = s.parent
        s.under(s.group(T(10.43 * k, -2.247, 6.19) @ X(-0.04) @ S(1.119)))
        inlet(s)
        s.under(parent)
        # Starboard green, port red. The camera travels on the port side.
        s.under(s.group(flex(k * 31.827)))
        s.add(
            ball(22, 10),
            T(31.161 * k, 3.053, -10.03) @ S(0.177, 0.083, 0.195),
            lit("cf2813" if k == 1 else "08d7a1", 6.73),
        )
        s.add(
            ball(20, 10), T(32.41 * k, 5.13, -13.706) @ S(0.051, 0.047, 0.107), lit("d2ecff", 3.31)
        )
        s.under(parent)
    s.add(ball(18, 9), T(0.0, 10.734, -31.976) @ S(0.086, 0.069, 0.103), lit("d9ecff", 3.86))
    s.add(ball(18, 9), T(0.0, -2.978, 3.011) @ S(0.086, 0.069, 0.103), lit("ff2619", 4.53))


def jet_pose(t):
    # The bank integrates into a heading change during a shallow climb.
    sec = t - 29.55
    speed = 218.0
    omega = 0.98
    bank = 0.276 + 0.127 * sin(omega * sec)
    k = 9.81 / speed
    yaw = k * (0.287 * sec + 0.142 * (1.0 - cos(omega * sec)) / omega)
    x = speed * k * (0.1435 * sec**2 + 0.142 * (sec - sin(omega * sec) / omega) / omega)
    return T(x, 10.43 * sec, speed * sec) @ Y(yaw) @ X(-0.048) @ Z(-bank)


def aloft(small=False):
    s = Scene(small)
    mountains(s)
    s.under(s.group(lambda c: jet_pose(c.t)))
    airplane(s)
    s.under(0)
    return s


def flight(c):
    altitude(c, 0.061)
    pose = jet_pose(c.t)
    d = pose[:3, 3]
    c.shadow = (*d, 44.0)
    c.aux[:3] = np.linalg.inv(pose)[:3]
    return d
