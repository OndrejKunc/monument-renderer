"""Paired orders, carved Portland stone, mouldings and sculpture for St Paul's."""

from abbey_detail import *
from abbey_city import coping

weathered = mat("8f897c", 0.041, 0.817, 0.0, 0.137, 163, 1.0, 0.0)
lightcut = mat("c9c6b7", 0.041, 0.76, 0.0, 0.116, 163, 1.0, 1.0)
darkcut = mat("7f7970", 0.032, 0.803, 0.0, 0.14, 163, 0.0, 1.0)
deep = mat("383834", 0.026, 0.876, 0.0, 0.117, 163, 0.0, 0.0)
sheet = mat("53606a", 0.429, 0.479, 0.0, 0.11, 167)
seam = mat("777f84", 0.611, 0.513, 0.0, 0.142, 165)


@lru_cache(None)
def foliate():
    # Acanthus frond. The tips are rolled forward; the flutes pick up light
    # from directly above the portico.
    y, x = np.mgrid[0.0:1.0:8j, -1.0:1.0:7j]
    arch = 0.45 * np.sin(pi * 0.93 * y) ** 0.694 * (1.0 + 0.11 * np.cos(5.0 * pi * y))
    z = (
        0.52 * y
        + 0.247 * np.sin(1.71 * y)
        + 0.12 * x * x
        + 0.06 * np.cos(pi * 2.0 * x)
        - 0.19 * np.sin(3.42 * y)
    )
    return surface(x * arch, y - 0.31 * y**6, z)


@lru_cache(None)
def column_parts(high=True):
    # Local shaft is one diameter wide and ten high. Use a gentle entasis.
    plinth = cube(0).place(T(y=0.097) @ S(1.357, 0.194, 1.357))
    base = lathe(
        [
            (0.621, 0.182),
            (0.657, 0.237),
            (0.661, 0.281),
            (0.629, 0.362),
            (0.533, 0.378),
            (0.534, 0.431),
            (0.583, 0.458),
            (0.589, 0.506),
            (0.548, 0.549),
            (0.497, 0.561),
            (0.488, 0.669),
        ],
        22 if high else 12,
    )
    shaft = lathe(
        [
            (0.502, 0.529),
            (0.499, 1.413),
            (0.492, 3.874),
            (0.48, 5.111),
            (0.456, 7.144),
            (0.43, 8.52),
            (0.419, 8.891),
        ],
        64 if high else 16,
        16 if high else 8,
        0.026 if high else 0.013,
        True,
    )
    bell = lathe(
        [
            (0.427, 8.801),
            (0.468, 8.825),
            (0.472, 8.89),
            (0.417, 8.963),
            (0.431, 9.118),
            (0.468, 9.37),
            (0.574, 9.588),
            (0.641, 9.691),
            (0.646, 9.752),
            (0.55, 9.781),
            (0.539, 9.871),
        ],
        18 if high else 12,
    )
    crown = cube(0).place(T(y=9.941) @ S(1.363, 0.171, 1.363))
    cap = [crown, bell]
    if high:
        scroll = ribbon(
            [
                (0.0, 0.0, 0.0),
                (0.16, 0.097, 0.0),
                (0.24, 0.244, 0.0),
                (0.17, 0.33, 0.0),
                (0.06, 0.37, 0.0),
                (-0.019, 0.31, 0.0),
                (-0.017, 0.214, 0.0),
                (0.083, 0.218, 0.0),
            ],
            0.042,
            5,
        )
        for k in range(4):
            q = Y(k * pi * 0.5) @ T(0.0, 9.411, 0.531)
            for sign in (-1, 1):
                cap.append(scroll.place(q @ T(x=sign * 0.376) @ (Y(pi) if sign < 0 else I)))
            cap.append(ball(7, 4).place(q @ T(y=0.284, z=0.131) @ S(0.113, 0.149, 0.084)))
        frond = foliate()
        for k in range(8):
            cap.append(frond.place(Y(k * pi * 0.25) @ T(y=8.91, z=0.428) @ S(0.311, 0.62, 0.231)))
    return join(plinth, base), shaft, join(*cap)


def order(s, m, d, h, high=True):
    base, shaft, top = column_parts(high)
    shape = m @ S(d, h * 0.1, d)
    s.add(base, shape, whitestone)
    s.add(shaft, shape, portland)
    s.add(top, shape, lightcut)


def pilaster(s, m, d, h, high=False):
    """Projecting rectangular order with stepped abacus and fluted reveal."""
    scale = m @ S(d, h * 0.1, d)
    dress(s, scale, (0.0, 4.914, 0.0), (0.937, 9.33, 0.463), lightcut)
    for y, h0, w, z, paint in [
        (0.157, 0.314, 1.363, 0.714, lightcut),
        (0.441, 0.263, 1.131, 0.594, portland),
        (8.887, 0.134, 1.067, 0.593, weathered),
        (9.39, 0.892, 1.177, 0.657, portland),
        (9.813, 0.173, 1.386, 0.744, whitestone),
        (9.954, 0.124, 1.431, 0.827, lightcut),
    ]:
        dress(s, scale, (0.0, y, 0.031), (w, h0, z), paint)
    if high:
        grooves = place(scale, [T(x=0.167 * k) for k in (-2, -1, 0, 1, 2)])
        dress(s, grooves, (0.0, 4.683, 0.234), (0.051, 7.911, 0.071), portland)
        for x in (-0.331, 0.0, 0.331):
            s.add(foliate(), scale @ T(x, 9.039, 0.323) @ S(0.377, 0.811, 0.27), lightcut)


def frieze(s, m, w, h=2.14, high=False):
    """Entablature with a shadow gap, dentils, weather strip and drip line."""
    scale = m @ S(1.0, h * 0.5, 1.0)
    for y, r, t, material in [
        (0.0, 0.11, 0.21, darkcut),
        (0.163, 0.237, 0.317, portland),
        (0.347, 0.144, 0.281, lightcut),
        (0.477, 0.17, 0.412, whitestone),
        (0.836, 0.611, 0.172, portland),
        (1.188, 0.141, 0.373, lightcut),
        (1.318, 0.116, 0.523, whitestone),
        (1.509, 0.318, 0.347, darkcut),
        (1.71, 0.143, 0.718, lightcut),
        (1.861, 0.231, 0.884, portland),
        (1.971, 0.069, 0.94, lightcut),
        (2.046, 0.084, 0.96, darkcut),
    ]:
        dress(s, scale, (0.0, y, t * 0.397), (w + t * 1.433, r, t * 1.22), material)
    if high:
        count = max(4, round(w / 0.642))
        dx = (w + 0.1) / count
        teeth = place(scale, [T(x, 1.5, 0.479) for x in np.linspace(-w * 0.5, w * 0.5, count)])
        dress(s, teeth, (0.0, 0.0, 0.0), (dx * 0.533, 0.301, 0.558), lightcut)
        dress(s, teeth, (0.0, 0.124, 0.159), (dx * 0.612, 0.087, 0.344), dressed)


def balustrade(s, m, w, h=1.49):
    base = m @ S(1.0, h, 1.0)
    dress(s, base, (0.0, 0.091, 0.0), (w, 0.182, 0.561), weathered)
    dress(s, base, (0.0, 0.197, 0.0), (w + 0.087, 0.059, 0.633), portland)
    dress(s, base, (0.0, 0.846, 0.0), (w, 0.087, 0.497), lightcut)
    dress(s, base, (0.0, 0.957, 0.0), (w + 0.063, 0.141, 0.579), portland)
    count = max(3, round(w / 0.568))
    stems = place(base, [T(x=x) for x in np.linspace(-w * 0.5 + 0.149, w * 0.5 - 0.149, count)])
    s.add(
        lathe(
            [
                (0.163, 0.173),
                (0.163, 0.284),
                (0.112, 0.311),
                (0.177, 0.421),
                (0.141, 0.511),
                (0.081, 0.742),
                (0.138, 0.781),
                (0.137, 0.831),
            ],
            7,
        ),
        stems,
        lightcut,
    )


def urn(s, m, h=2.17):
    q = m @ S(h)
    s.add(
        lathe(
            [
                (0.209, 0.0),
                (0.219, 0.071),
                (0.174, 0.089),
                (0.127, 0.131),
                (0.134, 0.286),
                (0.216, 0.331),
                (0.293, 0.447),
                (0.316, 0.641),
                (0.286, 0.704),
                (0.347, 0.721),
                (0.352, 0.763),
                (0.298, 0.794),
                (0.276, 0.836),
                (0.079, 0.958),
                (0.037, 1.0),
            ],
            12,
            6,
            0.059,
        ),
        q,
        portland,
    )
    s.add(ball(8, 4), q @ T(y=1.016) @ S(0.074, 0.131, 0.074), lightcut)


def arched(s, m, w, h, ribs=0):
    """Recess, keystone and concentric archivolts around a round-headed bay."""
    r = w * 0.5
    jamb = h - r
    dress(s, m, (0.0, jamb * 0.5, 0.0), (w, jamb, 0.112), lantern)
    face = m @ T(y=jamb)
    disc(s, face, r, 0.11, lantern, 24)
    legs = place(m, [T(x=x) for x in (-r - 0.181, r + 0.181)])
    dress(s, legs, (0.0, jamb * 0.5, 0.036), (0.362, jamb, 0.416), lightcut)
    dress(s, legs, (0.0, jamb * 0.5, 0.221), (0.131, jamb, 0.114), dressed)
    dress(s, legs, (0.0, jamb, 0.161), (0.537, 0.187, 0.614), portland)
    dress(s, m, (0.0, -0.116, 0.061), (w + 0.926, 0.233, 0.744), portland)
    dress(s, m, (0.0, -0.341, 0.021), (w + 0.681, 0.286, 0.571), weathered)
    for off, t, depth, z, col in [
        (0.0, 0.157, 0.427, 0.126, portland),
        (0.157, 0.223, 0.384, 0.043, lightcut),
        (0.379, 0.069, 0.467, 0.139, portland),
    ]:
        s.add(arch(r + off, r + off + t, depth, n=18), face @ T(z=z), col)
    dress(s, face, (0.0, r + 0.237, 0.247), (0.476, 0.687, 0.579), whitestone)
    if ribs:
        dress(s, m, (0.0, 0.491 * jamb, 0.071), (w, 0.084, 0.103), ebony)
        dress(s, m, (0.0, jamb, 0.071), (w, 0.119, 0.149), ebony)
        dress(s, m, (0.0, h * 0.491, 0.071), (0.143, h, 0.146), ebony)
        posts = place(m, [T(x=x) for x in np.linspace(-r, r, ribs + 2)[1:-1]])
        dress(s, posts, (0.0, 0.498 * jamb, 0.114), (0.057, jamb, 0.077), ebony)
        spokes = place(face, [Z(a) for a in np.linspace(-1.3, 1.3, 7)])
        rods(s, spokes, [0.0, 0.0, 0.092], [0.0, r, 0.092], 0.047, ebony, 5)


def pediment(s, m, w, h, depth=1.192):
    tri = [(-w * 0.5, 0.0), (0.0, h), (w * 0.5, 0.0)]
    s.add(solid(tri, depth), m @ T(z=-0.5 * depth), weathered)
    side = sqrt(0.25 * w * w + h * h)
    for sign in (-1, 1):
        face = m @ T(sign * w * 0.25, h * 0.5, 0.0) @ Z(-sign * atan2(h, w * 0.5))
        dress(
            s,
            face,
            (0.0, 0.053 * h, -depth * 0.31),
            (side * 1.087, 0.111 * h, depth * 1.213),
            portland,
        )
        dress(
            s,
            face,
            (0.0, 0.134 * h, -depth * 0.347),
            (side * 1.106, 0.054 * h, depth * 1.473),
            lightcut,
        )
        dress(
            s,
            face,
            (0.0, 0.17 * h, -depth * 0.377),
            (side * 1.14, 0.033 * h, depth * 1.51),
            darkcut,
        )
        if w > 8.0:
            corbel = place(
                face,
                [
                    T(x, -0.027 * h, 0.187)
                    for x in np.linspace(-side * 0.481, side * 0.481, round(side / 0.633))
                ],
            )
            dress(s, corbel, (0.0, 0.0, 0.0), (0.344, 0.33, 0.436), lightcut)
    dress(s, m, (0.0, 0.0, -depth * 0.31), (w * 1.063, 0.093 * h, depth * 1.277), portland)


@lru_cache(None)
def relief_figure(side, wing, pose):
    # Anonymous draped allegories. Distinct asymmetry, contrapposto and
    # broken edges read even when the figure is just 20 pixels high.
    parts = []

    def bead(p, size, rot=I):
        parts.append(ball(8, 5).place(T(p) @ rot @ S(size)))

    turn = 0.31 * side - 0.191 * pose
    body = lathe(
        [
            (0.143, 0.021),
            (0.173, 0.109),
            (0.161, 0.233),
            (0.139, 0.359),
            (0.145, 0.466),
            (0.119, 0.56),
            (0.132, 0.621),
            (0.154, 0.73),
            (0.138, 0.781),
            (0.097, 0.812),
            (0.063, 0.831),
        ],
        30,
        11,
        0.106,
        True,
    )
    p = body.data[:, :3]
    p[:, 0] += side * (0.037 * np.sin(6.41 * p[:, 1]) + 0.009 * pose)
    p[:, 2] *= 0.743
    p[:, 2] += 0.047 * np.sin(p[:, 1] * 4.3 + 0.81) + 0.024
    body.data[:, 3:6] = normals(p, body.indices)
    parts.append(body)
    # A ribbed robe with a hem, mantle, two shod feet and a diagonally
    # gathered fold across the torso.
    for j in range(7):
        x = j / 6.0 - 0.5
        dx = side * 0.013 * pose
        parts.append(
            ribbon(
                [
                    (0.31 * x, 0.086, 0.084 - 0.216 * x * x),
                    (0.296 * x + 0.031 * side, 0.247, 0.171 - 0.214 * x * x),
                    (0.25 * x + 0.023 * side + 0.01 * pose, 0.477, 0.139 - 0.197 * x * x),
                    (0.217 * x - 0.019 * side + dx, 0.596, 0.073 - 0.121 * x * x),
                ],
                [0.011, 0.014, 0.017, 0.007],
                4,
            )
        )
    for k in (-1, 1):
        bead((0.073 * k, 0.041, 0.067 if k == side else 0.127), (0.057, 0.053, 0.123), Y(0.127 * k))
    for j in range(3):
        parts.append(
            ribbon(
                [
                    (-side * 0.107, 0.751 + 0.021 * j, 0.079),
                    (-side * 0.031, 0.667 + 0.024 * j, 0.144),
                    (side * 0.121, 0.613 + 0.024 * j, 0.049),
                ],
                [0.017, 0.022, 0.026],
                5,
            )
        )
    # Head pitched toward the tablet, carved locks and a short beard.
    h = T(-side * 0.029, 0.894, 0.021) @ Y(turn) @ X(0.14 + 0.083 * pose)
    for ctr, scl in [
        ((0.0, 0.0, 0.0), (0.064, 0.087, 0.072)),
        ((0.0, 0.042, -0.028), (0.073, 0.064, 0.067)),
        ((0.0, -0.038, 0.052), (0.047, 0.063, 0.034)),
        ((0.0, 0.009, 0.071), (0.013, 0.029, 0.019)),
        ((0.0, -0.077, -0.023), (0.053, 0.081, 0.051)),
    ]:
        parts.append(ball(8, 5).place(h @ T(ctr) @ S(scl)))
    for i in range(7):
        a = 0.944 + 0.712 * i
        parts.append(
            ball(5, 3).place(h @ T(sin(a) * 0.057, 0.029, cos(a) * 0.064) @ S(0.024, 0.043, 0.027))
        )
    arms = [
        ((0.191, 0.571, 0.093), (0.04, 0.651, 0.151)),
        ((0.169, 0.591, 0.11), (0.133, 0.771, 0.113)),
        ((0.201, 0.561, 0.074), (0.171, 0.401, 0.131)),
        ((0.177, 0.607, 0.071), (0.069, 0.563, 0.152)),
        ((0.237, 0.671, 0.027), (0.302, 0.697, 0.123)),
    ]
    for k in (-1, 1):
        (ex, ey, ez), (px, py, pz) = arms[pose if k == side else (pose + 2) % 5]
        arm = (0.123 * k - 0.023 * side, 0.753, 0.0)
        elbow = (ex * k, ey, ez)
        palm = (px * k, py, pz)
        bead(arm, (0.077, 0.061, 0.071))
        parts.append(ribbon([arm, elbow, palm], [0.073, 0.051, 0.035], 6))
        bead(palm, (0.034, 0.046, 0.032))
        if wing:
            tip = (0.293 * k, 1.07, -0.224)
            parts.append(
                ribbon(
                    [(0.08 * k, 0.568, -0.087), (0.217 * k, 0.797, -0.126), tip],
                    [0.071, 0.111, 0.017],
                    6,
                )
            )
            for j in range(4):
                parts.append(
                    ribbon(
                        [
                            (0.09 * k, 0.636, -0.094),
                            (0.16 * k, 0.697, -0.14),
                            ((0.273 - 0.031 * j) * k, 1.069 - 0.077 * j, -0.193),
                        ],
                        [0.031, 0.057, 0.013],
                        4,
                    )
                )
    if pose == 0:
        parts.append(
            cube(0.064, 1).place(
                T(0.081 * side, 0.662, 0.151) @ Z(-0.32 * side) @ S(0.157, 0.207, 0.061)
            )
        )
    elif pose == 2:
        parts.append(drum(6, 0.0).place(T(0.18 * side, 0.43, 0.127) @ S(0.014, 0.861, 0.014)))
    return join(*parts)


def carved(s, m, h, side=1, wing=False, pose=0):
    dress(s, m, (0.0, 0.072 * h, 0.0), (0.457 * h, 0.144 * h, 0.407 * h), weathered)
    s.add(relief_figure(side, wing, pose), m @ T(y=0.117 * h) @ S(h), portland)
