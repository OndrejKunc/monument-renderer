"""Elizabeth Tower, from the clock room to the iron finial at 96.3 metres."""

from abbey_detail import *
from abbey_dial import dial

midnight = mat("26303d", 0.413, 0.414, 0.0, 0.079, 167)
george = mat("7f2521", 0.264, 0.541, 0.0, 0.143, 161)
worn = mat("d4c9a6", 0.187, 0.557, 0.0, 0.174, 163, 0.0, 1.0)


def ledge(s, rot, y, r, profile):
    # Independent mouldings around a square drum. A rounded lip catches the
    # streak of a searchlight even when viewed nearly edge-on.
    for dz, offset, h, col in profile:
        dress(
            s,
            rot,
            (0.0, y + dz, r + offset - 0.167),
            (2.0 * (r + offset), h, 0.337),
            col,
            0.017 if h > 0.121 else 0.0,
        )


def crosshead(s, m, h, paint, ornate=False):
    m = m @ S(h)
    rods(s, m, (0.0, 0.0, 0.0), (0.0, 1.0, 0.0), 0.018, paint, 9)
    rods(s, m, (-0.267, 0.684, 0.0), (0.267, 0.684, 0.0), 0.015, paint, 8)
    if ornate:
        rods(s, m, (0.0, 0.684, -0.267), (0.0, 0.684, 0.267), 0.015, paint, 8)
        roll(s, m @ T(y=0.684), 0.137, 0.0091, paint, 28)
    s.add(
        ball(9, 5),
        place(
            m, [T(0.0, 1.0, 0.0), T(0.267, 0.684, 0.0), T(-0.267, 0.684, 0.0), T(0.0, 0.684, 0.0)]
        )
        @ S(0.034),
        paint,
    )


def canopy(s, mt, w, h, body, cap, high=False):
    # Niches have an opening recessed behind two receding layers of stone.
    depth = min(w * 0.291, 0.193)
    spring = 0.57 * h
    base = mt @ S(0.5 * w, 1.0, 1.0)
    s.add(point_glass(spring, h - spring), base @ T(z=-depth * 0.42) @ S(0.927, 1.0, 0.64), pitch)
    s.add(
        lancet(0.114 if high else 0.164, h - spring, spring, 12 if high else 6),
        base @ T(z=depth * 0.11) @ S(0.996, 1.0, depth * 2.9),
        body,
    )
    if high:
        s.add(
            lancet(0.041, h - spring, spring, 14),
            base @ T(z=depth * 0.78) @ S(1.026, 1.016, depth * 0.72),
            cap,
        )
        # A cusped secondary arch returns into the opening.
        for sign in (-1, 1):
            t = np.linspace(0.0, pi, 21)
            xx = sign * (w * 0.227 + w * 0.177 * np.cos(t))
            yy = spring + 0.117 * h * np.sin(t) + w * 0.037
            s.add(
                ribbon(np.c_[xx, yy, xx * 0.0 + depth * 0.144], min(0.027, w * 0.067), 6), mt, body
            )
        s.add(
            ball(12, 7), mt @ T(y=spring + 0.037 * w, z=depth * 0.107) @ S(0.075, 0.112, 0.069), cap
        )


def rain_shield(s, mt):
    points = [
        (-0.257, 0.316),
        (-0.257, -0.088),
        (-0.213, -0.174),
        (-0.117, -0.257),
        (0.0, -0.31),
        (0.117, -0.257),
        (0.213, -0.174),
        (0.257, -0.088),
        (0.257, 0.316),
    ]
    shield = solid(points, 0.13)
    s.add(shield, mt @ T(z=-0.013) @ S(1.104, 1.091, 1.0), tarnish)
    s.add(shield, mt @ T(z=0.055) @ S(1.0, 1.0, 0.627), worn)
    dress(s, mt, (0.0, 0.061, 0.101), (0.516, 0.121, 0.023), george, 0.03)
    dress(s, mt, (0.0, 0.011, 0.1), (0.126, 0.591, 0.027), george, 0.01)


def ironwork(s, rot):
    # The cast iron case is square, its four dials share a common clock train.
    face = rot @ T(0.0, 60.0, 5.46)
    s.box((0.0, 60.0, 0.0), (10.53, 10.36, 10.53), charcoal, 0.013)
    dial(s, face)
    for sign in (-1, 1):
        m = face @ T(4.524 * sign, 0.0, -0.013)
        dress(s, m, (0.0, 0.0, 0.0), (0.301, 9.79, 0.511), pitch, 0.039)
        for side in (-1, 1):
            rods(s, m, [0.139 * side, -4.88, 0.272], [0.139 * side, 4.91, 0.272], 0.021, gild)
        ms = place(m, [T(0.0, -4.58 + 0.326 * i, 0.281) for i in range(29)])
        dress(s, ms, (0.0, 0.0, 0.0), (0.244, 0.158, 0.084), gild, 0.027)
        florette(s, ms @ T(z=0.052) @ S(0.101), leaf, tarnish, 4)
        ms = place(m, [T(0.0, y, 0.0) for y in (-4.414, -3.04, 0.0, 3.04, 4.412)])
        s.add(drum(8, 0.0), ms @ S(0.341, 0.121, 0.386), gild)
        s.add(drum(8, 0.047), ms @ T(y=0.074) @ S(0.378, 0.044, 0.427), leaf)
        s.add(drum(8, 0.043), ms @ T(y=-0.083) @ S(0.364, 0.048, 0.419), leaf)
        s.add(finial(), m @ T(y=4.574) @ S(2.837, 1.382, 2.837), gild)
        florette(s, m @ T(y=6.01) @ S(0.138), leaf, tarnish, 4, 1)
    # Victoria's dedication runs continuously beneath the clock face.
    ms = rot @ T(0.0, 55.414, 5.566)
    dress(s, ms, (0.0, 0.0, 0.0), (9.693, 0.675, 0.369), pitch, 0.029)
    obj, w = legend("DOMINE SALVAM FAC REGINAM NOSTRAM VICTORIAM PRIMAM", 0.039, 782)
    s.add(obj, ms @ T(z=0.218) @ S(8.593 / w, 0.328 / np.ptp(obj.data[:, 1]), 0.045), gild)
    for k in (-1, 1):
        dress(s, ms, (0.0, k * 0.271, 0.199), (9.643, 0.039, 0.096), leaf)
    # Six heraldic shields separate the dial from the open gallery.
    fascia = rot @ T(0.0, 64.834, 5.482)
    dress(s, fascia, (0.0, 0.0, 0.0), (9.421, 0.694, 0.443), charcoal)
    shields = place(fascia, [T((i - 2.5) * 1.311, 0.008, 0.286) for i in range(6)])
    rain_shield(s, shields)
    garland = place(fascia, [T((i - 3.0) * 1.311, 0.0, 0.296) for i in range(7)])
    for side in (-1, 1):
        s.add(
            ball(12, 6),
            garland @ T(0.222 * side, 0.0, 0.0) @ Z(-0.91 * side) @ S(0.083, 0.218, 0.073),
            tarnish,
        )
    florette(s, garland @ T(z=0.041) @ S(0.168), gild, tarnish)
    for offset in (-0.257, 0.257):
        dress(s, fascia, (0.0, offset, 0.234), (9.34, 0.067, 0.107), dressed)
    rail = rot @ T(y=65.193, z=5.64)
    dress(s, rail, (0.0, 0.0, 0.0), (9.37, 0.158, 0.423), cliff)
    m = place(rail, [T(1.31 * (i - 2.5), 0.424, 0.0) for i in range(6)])
    for u in (-1.0, 1.0):
        rods(s, m, [0.0, u * 0.43, 0.118], [0.404, u * 0.0, 0.118], 0.029, gild)
        rods(s, m, [0.0, u * 0.43, 0.118], [-0.404, u * 0.0, 0.118], 0.029, gild)
        rods(s, m, [0.0, 0.476, 0.0], [u * 0.474, 0.0, 0.0], 0.066, dressed)
    florette(s, m @ T(z=0.137) @ S(0.137), leaf, gild)
    pins = place(rail, [T((i - 17.0) * 0.253, 0.0, 0.0) for i in range(35)])
    dress(s, pins, (0.0, 0.277, 0.037), (0.029, 0.514, 0.05), gild)
    dress(s, rail, (0.0, 0.491, 0.0), (9.46, 0.096, 0.177), gild)


def shaft(s, rot):
    s.box((0.0, 27.39, 0.0), (10.4, 55.02, 10.4), drip, 0.003)
    # Three tall, deeply cut stone stages under the clock gallery.
    outer = place(rot, [T(k * 5.279, 0.0, 5.276) for k in (-1, 1)])
    for dx, w, z, d, col in [
        (5.011, 0.672, 5.32, 0.642, cliff),
        (4.502, 0.361, 5.387, 0.511, drip),
        (4.856, 0.276, 5.69, 0.176, dressed),
        (4.326, 0.154, 5.494, 0.506, cliff),
    ]:
        dress(
            s,
            place(rot, [T(-dx, 0.0, z), T(dx, 0.0, z)]),
            (0.0, 32.876, 0.0),
            (w, 65.751, d),
            col,
            0.041,
        )
    for edge in (0.0, 0.233, -0.233):
        dress(
            s,
            outer,
            (edge, 32.697, 0.297),
            (0.167, 65.391, 0.441),
            cliff if edge == 0 else dressed,
            0.047,
        )
    shaft_positions = place(rot, [T(x, 0.0, 5.156) for x in np.linspace(-4.297, 4.297, 8)])
    dress(s, shaft_positions, (0.0, 26.0, 0.193), (0.316, 51.57, 0.79), cliff, 0.04)
    dress(s, shaft_positions, (0.0, 26.0, 0.653), (0.112, 51.57, 0.291), dressed)
    for offset in (-0.161, 0.161):
        dress(s, shaft_positions, (offset, 26.0, 0.433), (0.067, 51.52, 0.194), dressed)
    carved = place(rot, [T(x, 0.0, 5.219) for x in np.linspace(-3.682, 3.682, 7)])
    for i, (y, h) in enumerate(
        ((0.75, 8.3), (9.27, 8.31), (17.92, 8.49), (26.87, 8.61), (35.78, 7.99), (44.23, 7.57))
    ):
        ms = carved @ T(y=y)
        canopy(s, ms, 0.829, h, cliff, dressed, high=False)
        dress(s, ms, (0.0, h * 0.39, -0.068), (0.76, h * 0.765, 0.136), charcoal)
        dress(s, ms, (0.0, h * 0.337, 0.067), (0.072, h * 0.656, 0.077), drip)
        lintels = place(ms, [T(0.0, t * h, 0.091) for t in (0.181, 0.361, 0.535, 0.637)])
        dress(s, lintels, (0.0, 0.0, 0.0), (0.724, 0.058, 0.068), drip)
        for sign in (-1, 1):
            dress(s, ms, (0.329 * sign, h * 0.26, 0.087), (0.064, h * 0.544, 0.083), drip)
        for y1, h1, d1, col in [
            (y, 0.124, 0.42, dressed),
            (y + 0.146, 0.132, 0.284, cliff),
            (y - 0.097, 0.081, 0.271, drip),
        ]:
            dress(s, rot, (0.0, y1, 5.288), (10.639, h1, d1), col)
    ledge(
        s,
        rot,
        52.0,
        5.54,
        [
            (-0.407, 0.37, 0.117, drip),
            (-0.29, 0.306, 0.17, dressed),
            (-0.096, 0.163, 0.317, cliff),
            (0.101, 0.306, 0.091, dressed),
            (0.201, 0.391, 0.094, drip),
            (0.31, 0.452, 0.139, dressed),
        ],
    )
    ms = place(rot, [T(x, 52.416, 5.473) for x in np.linspace(-4.224, 4.224, 8)])
    canopy(s, ms, 0.874, 2.244, cliff, dressed, True)
    dress(s, ms, (0.0, 0.816, -0.212), (0.854, 1.676, 0.251), charcoal)
    florette(s, ms @ T(y=0.66, z=0.006) @ S(0.161), gild, leaf)
    posts = rot @ T(5.277, 0.0, 5.277)
    corners = place(
        posts,
        [T(0.0, y, 0.0) for y in (8.75, 17.92, 26.87, 35.18, 43.72, 52.03, 54.998, 64.74, 67.18)],
    )
    s.add(drum(8, 0.07), corners @ S(0.724, 0.243, 0.724), dressed)
    s.add(drum(8, 0.071), corners @ T(y=0.177) @ S(0.653, 0.119, 0.662), cliff)
    ledge(
        s,
        rot,
        55.0,
        5.631,
        [
            (-0.309, 0.149, 0.227, dressed),
            (-0.179, 0.233, 0.123, drip),
            (-0.079, 0.371, 0.097, gild),
            (0.017, 0.337, 0.116, cliff),
            (0.107, 0.126, 0.041, leaf),
        ],
    )
    # Full-height fluted shafts, rosettes and caps at the four clock corners.
    for k in (-1, 1):
        ms = rot @ T(k * 5.143, 55.0, 5.498)
        s.add(drum(13, 0), ms @ T(y=5.782) @ S(0.431, 11.774, 0.518), cliff)
        canes = place(ms, [T(x, 5.053, 0.449) for x in (-0.199, 0.0, 0.199)])
        s.add(drum(8, 0.0), canes @ S(0.109, 9.821, 0.153), dressed)
        for y in (0.481, 1.617, 5.011, 8.794, 9.958, 10.633):
            s.add(drum(12, 0.083), ms @ T(y=y) @ S(0.541, 0.253, 0.661), dressed)
            s.add(drum(12, 0.086), ms @ T(y=y + 0.17) @ S(0.49, 0.12, 0.622), tarnish)
        shield = place(ms, [T(0.0, y, 0.581) for y in (1.157, 5.884, 9.316)])
        florette(s, shield @ S(0.236), gild, tarnish)
    # The smaller open iron gallery directly above the shields.
    s.box((0.0, 66.567, 0.0), (10.462, 3.097, 10.462), pitch, 0.006)
    arcade0 = place(rot, [T(1.233 * (j - 3.0), 65.364, 5.392) for j in range(7)])
    canopy(s, arcade0, 1.189, 2.565, dressed, gild, True)
    ribs = place(rot, [T(1.233 * (j - 3.5), 66.528, 5.331) for j in range(8)])
    dress(s, ribs, (0.0, 0.0, 0.0), (0.228, 2.833, 0.362), cliff, 0.04)
    dress(s, ribs, (0.0, 0.0, 0.171), (0.094, 2.833, 0.137), dressed)
    ledge(
        s,
        rot,
        68.0,
        5.52,
        [
            (-0.074, 0.039, 0.149, cliff),
            (0.028, 0.137, 0.071, dressed),
            (0.14, 0.093, 0.162, drip),
            (0.273, 0.278, 0.091, cliff),
            (0.388, 0.331, 0.122, dressed),
            (0.508, 0.416, 0.117, leadwork),
        ],
    )
    ms = place(rot, [T((i - 8.0) * 0.671, 68.152, 5.681) for i in range(17)])
    florette(s, ms @ S(0.111), gild, leaf)
    pinnacles(s, posts @ T(y=64.99), 3.079, dressed, False)
    s.add(drum(8, 0.064), posts @ T(y=68.527) @ S(0.389, 0.834, 0.398), zinc)
    s.add(drum(8, 0.067), posts @ T(y=69.148) @ S(0.211, 0.854, 0.211), tarnish)
    crosshead(s, posts @ T(y=69.581), 2.856, gild)


def hipped(s, m, rows, lanes=21):
    # Four planar faces with real rolled seams, no averaged circular normals.
    yy, rr = v(rows).T
    tx = np.linspace(-1.0, 1.0, lanes + 1)
    x = rr[:, None] * tx[None, :]
    z = x * 0.0 + rr[:, None]
    y = x * 0.0 + yy[:, None]
    surface_normals = unit(
        np.stack([x * 0.0, -np.gradient(z, axis=0), np.gradient(y, axis=0)], axis=-1)
    )
    s.add(surface(x, y, z, nn=surface_normals), m, midnight)
    for k in tx[:-1]:
        ridge_points = np.c_[k * rr, yy, rr + 0.011]
        s.add(
            ribbon(ridge_points, 0.071 if k < -0.99 else 0.026, 6),
            m,
            zinc if k > -0.99 else palegold,
        )
    # The roof is plated in courses. Ribs emerge at their joints.
    for y0, r0 in rows[1:-1]:
        dress(s, m, (0.0, y0, r0 + 0.007), (2.0 * r0 + 0.046, 0.067, 0.067), zinc)
    return lambda yy0: float(np.interp(yy0, yy, rr))


def dormers(s, m, w, h):
    m = m @ S(w, h, w)
    dress(s, m, (0.0, 0.246, -0.266), (0.879, 0.48, 0.611), charcoal)
    s.add(solid([(-0.457, 0.473), (0.457, 0.473), (0.0, 0.97)], 0.61), m @ T(z=-0.264), zinc)
    s.add(point_glass(0.48, 0.38), m @ T(z=0.052) @ S(0.296, 1.0, 0.413), pitch)
    s.add(lancet(0.153, 0.38, 0.48, 7), m @ T(z=0.114) @ S(0.341, 1.0, 0.419), palegold)
    dress(s, m, (0.0, 0.327, 0.161), (0.032, 0.677, 0.046), tarnish)
    dress(s, m, (0.0, 0.032, 0.089), (0.944, 0.066, 0.213), leadwork)
    for k in (-1, 1):
        rods(s, m, [0.516 * k, 0.42, 0.13], [0.0, 1.04, 0.13], 0.038, gild)
        dress(
            s,
            m @ T(0.252 * k, 0.722, -0.281) @ Z(k * 0.706),
            (0.0, 0.0, 0.0),
            (0.077, 0.784, 0.814),
            leadwork,
        )
    s.add(finial(), m @ T(0.0, 1.0, 0.079) @ S(0.417), gild)


def spire(s, rot):
    # Lower steep pavilion, the open-sided belfry and the slender upper spire.
    lower = [
        (68.51, 5.742),
        (68.969, 5.389),
        (69.55, 4.994),
        (70.12, 4.646),
        (70.88, 4.242),
        (71.48, 3.951),
        (72.19, 3.65),
        (72.99, 3.38),
        (73.687, 3.207),
        (74.2, 3.09),
    ]
    lower_r = hipped(s, rot, lower, 25)
    for y, xs, w, h in [
        (69.061, (-3.13, -1.554, 0.0, 1.554, 3.13), 0.816, 1.386),
        (71.18, (-2.218, 0.0, 2.218), 0.776, 1.387),
    ]:
        dormers(s, place(rot, [T(x, y, lower_r(y) + 0.071) for x in xs]), w, h)
    # Openwork iron crest. Every X is braced against a vertical post.
    rail = rot @ T(0.0, 68.557, 5.694)
    x = np.arange(21) * 0.534 - 5.34
    m = place(rail, [T(xx, 0.0, 0.0) for xx in x])
    rods(s, m, [0.0, 0.0, 0.0], [0.0, 0.721, 0.0], 0.024, zinc)
    mx = place(rail, [T(xx, 0.0, 0.0) for xx in x[:-1]])
    for side in (-1, 1):
        rods(
            s,
            mx,
            [0.0, 0.374 - 0.233 * side, 0.0],
            [0.534, 0.374 + 0.233 * side, 0.0],
            0.023,
            leadwork,
        )
    dress(s, rail, (0.0, 0.609, 0.0), (10.932, 0.067, 0.073), leadwork)
    s.add(finial(), m @ T(y=0.693) @ S(0.369), gild)
    # The clock bell is in the open cage behind the sound louvers.
    s.box((0.0, 76.012, 0.0), (5.313, 4.248, 5.313), pitch, 0.0)
    ledge(
        s,
        rot,
        73.778,
        3.067,
        [
            (-0.234, 0.137, 0.129, zinc),
            (-0.137, 0.191, 0.093, gild),
            (0.0, 0.321, 0.123, tarnish),
            (0.149, 0.364, 0.099, leadwork),
            (0.263, 0.309, 0.134, gild),
            (0.391, 0.207, 0.147, zinc),
        ],
    )
    frames = place(rot, [T((i - 2.0) * 1.162, 74.18, 2.951) for i in range(5)])
    canopy(s, frames, 0.982, 3.995, tarnish, gild, True)
    bays = place(rot, [T((i - 2.5) * 1.162, 74.111, 2.954) for i in range(6)])
    dress(s, bays, (0.0, 1.964, 0.0), (0.258, 3.941, 0.417), leadwork)
    rods(s, bays, [0.0, 0.0, 0.227], [0.0, 4.016, 0.227], 0.084, gild)
    facets = place(bays, [T(0.0, y, 0.163) for y in (0.075, 0.316, 0.569, 1.81, 3.169, 3.767)])
    s.add(drum(10, 0.071), facets @ S(0.184, 0.117, 0.184), palegold)
    s.add(finial(), bays @ T(0.0, 3.497, 0.193) @ S(1.46), gild)
    horizontal = place(rot, [T(0.0, y, 2.711) for y in np.arange(74.397, 77.773, 0.183)])
    dress(s, horizontal @ X(-0.349), (0.0, 0.0, 0.0), (5.693, 0.068, 0.216), ebony)
    ledge(
        s,
        rot,
        78.134,
        3.07,
        [
            (-0.307, 0.109, 0.081, gild),
            (-0.186, 0.151, 0.117, zinc),
            (-0.042, 0.206, 0.109, gild),
            (0.107, 0.219, 0.147, leadwork),
            (0.23, 0.248, 0.076, leaf),
            (0.37, 0.33, 0.13, zinc),
            (0.553, 0.419, 0.171, palegold),
            (0.769, 0.433, 0.289, zinc),
        ],
    )
    corners = rot @ T(3.022, 78.737, 3.032)
    s.add(drum(9, 0.08), corners @ S(0.178, 1.777, 0.178), gild)
    crosshead(s, corners @ T(y=0.817), 2.519, gild)
    upper = [
        (78.91, 3.391),
        (79.393, 3.183),
        (79.911, 2.972),
        (80.593, 2.714),
        (81.46, 2.411),
        (82.47, 2.081),
        (83.48, 1.776),
        (84.388, 1.513),
        (85.321, 1.271),
        (86.239, 1.051),
        (87.309, 0.819),
        (88.319, 0.626),
        (89.341, 0.478),
        (90.391, 0.376),
        (91.237, 0.307),
    ]
    roof_r = hipped(s, rot, upper, 14)
    for y, k, w, h in [
        (79.594, 5, 0.577, 1.179),
        (81.511, 4, 0.548, 1.116),
        (83.516, 3, 0.487, 1.067),
        (85.589, 2, 0.439, 0.948),
        (87.425, 1, 0.396, 0.841),
    ]:
        xs = np.linspace(-0.527 * (k - 1), 0.527 * (k - 1), k)
        dormers(s, place(rot, [T(x, y, roof_r(y) + 0.025) for x in xs]), w, h)
    # The Ayrton light is dark. Its galleries support a branched weather vane.
    s.add(
        lathe(
            [
                (0.289, 90.897),
                (0.313, 91.173),
                (0.661, 91.431),
                (0.707, 91.503),
                (0.619, 91.59),
                (0.491, 91.61),
                (0.481, 92.268),
                (0.628, 92.327),
                (0.611, 92.38),
                (0.382, 92.589),
                (0.214, 92.719),
                (0.151, 93.169),
            ],
            20,
        ),
        I,
        zinc,
    )
    s.add(drum(18, 0.0), I @ T(y=91.947) @ S(0.493, 0.684, 0.493), lantern)
    ribs = around(10) @ T(0.0, 91.942, 0.496)
    s.add(drum(7, 0.0), ribs @ S(0.051, 0.692, 0.051), gild)
    for y, r, h in [
        (91.496, 0.793, 0.096),
        (91.711, 0.539, 0.071),
        (92.308, 0.796, 0.109),
        (92.611, 0.314, 0.087),
        (92.979, 0.279, 0.145),
        (93.247, 0.233, 0.056),
    ]:
        s.cyl((0.0, y, 0.0), r, h, gild, n=24, b=0.079)
    crown = T(y=93.067)
    crosshead(s, crown, 3.169, gild, True)
    s.add(ball(18, 9), crown @ T(y=1.029) @ S(0.183, 0.296, 0.183), leaf)
    s.add(ball(14, 7), crown @ T(y=2.736) @ S(0.112), leaf)
    florette(s, crown @ T(y=2.143) @ S(0.593), gild, tarnish, 4)


def clock_tower(s):
    rot = around(4)
    shaft(s, rot)
    ironwork(s, rot)
    spire(s, rot)
