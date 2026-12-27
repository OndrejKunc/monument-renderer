"""Small sculptor's studio for the Champs-Élysées face.

Human units here are one standing height. The arrangements are original
interpretations in stone of the gestures, weapons and draperies on the
historic piers. All figures have tunics or cloaks, including the allegories.
"""

from form import *
from scipy.interpolate import CubicSpline, PchipInterpolator
from abbey_victory import feather


def ring(path, width, n=7):
    points = v(path)
    return ribbon(points, width, n)


def turn(p, q):
    # Local +Y points along the cast, +Z is the front unless foreshortened.
    axis = unit(v(q) - v(p))
    across = np.cross(axis, v([0.0, 0.0, 1.0]))
    if np.linalg.norm(across) < 0.019:
        across = np.cross(axis, v([1.0, 0.0, 0.0]))
    x = unit(across)
    m = T(p)
    m[:3, :3] = np.column_stack([x, axis, np.cross(x, axis)])
    return m


class Studio:
    def __init__(self):
        self.meshes = []

    def add(self, body, m=I):
        self.meshes.append(body if m is I else body.place(m))

    def cast(self):
        return join(*self.meshes)

    def bead(self, pos, axes, rot=I, n=11, h=7):
        self.add(ball(n, h), T(pos) @ rot @ S(axes))

    def wire(self, path, width, n=7):
        self.add(ring(path, width, n))

    def curve(self, path, r, n=13, k=6):
        t = np.linspace(0.0, 1.0, len(path))
        grid = np.linspace(0.0, 1.0, n)
        q = CubicSpline(t, v(path), axis=0)(grid)
        radius = r if np.isscalar(r) else PchipInterpolator(t, v(r))(grid)
        self.wire(q, radius, k)

    def fold(self, lo, hi, profile, roll=0.0, n=16, silk=0.0):
        """Loft a taper with an optional twisted, fluted section."""
        length = float(np.linalg.norm(v(hi) - v(lo)))
        u, w, d = v(profile).T
        a = np.arange(n) * tau / n
        y = u[:, None]
        b = a[None, :] + y * roll
        raised = silk * (
            0.7 * np.sin(9.0 * a[None, :] + y * 0.61) + 0.31 * np.sin(17.0 * a[None, :] + 3.21 * y)
        )
        mesh = surface(
            (w[:, None] + raised) * np.sin(b),
            y * length,
            (d[:, None] + raised) * np.cos(b),
            closed=True,
        )
        self.add(mesh, turn(lo, hi))


@lru_cache(None)
def clipped_head(helm):
    # Reuse the Arezzo scan for a stone face, set in a scale-appropriate
    # skull and neck. A helmet survives on only one of the figures.
    from inlay import ATHENA, BASIS
    import fast_simplification as simplify

    q = I.copy()
    q[:3, :3] = BASIS.T
    original = sculpture(10100).place(q @ ATHENA)
    xyz = original.data[:, :3]
    h = xyz[:, 1]
    sel = (h > -1.384) & (h < (3.0 if helm else 0.759))
    keep = original.indices[sel[original.indices].all(axis=1)]
    idx, f = np.unique(keep.ravel(), return_inverse=True)
    p, f = simplify.simplify(
        xyz[idx].copy(), f.astype("i").reshape(-1, 3), target_count=6811 if helm else 4591
    )
    return Shape(p, f).place(S(0.0397))


@lru_cache(None)
def face(kind):
    c = Studio()
    c.add(clipped_head(kind == 1))
    # Stone eyes and shallow irises are explicitly seated in the two inlays.
    for sign in (-1, 1):
        p = v([0.003 + 0.0161 * sign, 0.011, 0.0498])
        c.bead(p, (0.0084, 0.0051, 0.004), n=10, h=5)
        c.bead(p + v([0.0, 0.0, 0.0036]), (0.0027, 0.0027, 0.0013), n=7, h=4)
    if kind != 1:
        c.bead((0.0, 0.014, -0.011), (0.047, 0.054, 0.052), n=18, h=10)
        for i in range(17):
            theta = tau * i / 17.0
            x = sin(theta)
            z = cos(theta)
            a = theta + 0.19
            w = 0.009 + 0.003 * cos(1.71 - i * 3.48)
            height = 0.027 + 0.016 * z + 0.006 * sin(2.39 * i)
            c.curve(
                [
                    (0.024 * sin(a), 0.059, 0.024 * cos(a) - 0.003),
                    (0.043 * x, height + 0.018, 0.048 * z - 0.008),
                    (0.047 * x, height, 0.049 * z - 0.009),
                    (0.044 * sin(a), height - 0.009, 0.048 * cos(a) - 0.009),
                ],
                [0.013, w * 1.14, w, 0.002],
                7,
                5,
            )
    if kind in (0, 3):
        for j in range(13):
            t = (j - 6) * 0.19
            x = 0.039 * sin(t)
            c0 = cos(t)
            reach = 0.029 + 0.019 * cos(2.113 * j) + 0.021 * (kind == 3)
            c.curve(
                [
                    (x, -0.017, 0.041 * c0 + 0.007),
                    (0.97 * x, -0.041, 0.039 * c0 + 0.011),
                    (0.891 * x - 0.004, -0.05 - 0.33 * reach, 0.041 * c0 + 0.016),
                    (0.641 * x + 0.004, -0.044 - reach, 0.033 * c0 + 0.011),
                ],
                [0.007, 0.013, 0.009, 0.001],
                7,
                6,
            )
        for k in (-1, 1):
            c.wire(
                [
                    (0.0, -0.013, 0.051),
                    (0.014 * k, -0.015, 0.057),
                    (0.023 * k, -0.022, 0.052),
                    (0.031 * k, -0.039, 0.041),
                ],
                [0.005, 0.007, 0.006, 0.003],
                6,
            )
    if kind in (2, 4):
        # A thin wreath nestled in the locks.
        for j in range(19):
            theta = tau * j / 19.0
            c.add(ball(7, 4), Y(theta) @ T(0.0, 0.039, 0.047) @ Z(0.63) @ S(0.012, 0.006, 0.007))
        c.bead((0.0, 0.027, -0.068), (0.033, 0.029, 0.026), n=9, h=6)
    return c.cast()


def hand(c, elbow, wrist, open_palm, side):
    q = turn(elbow, wrist)
    q[:3, 3] = v(wrist)
    q = q @ Y(0.381 * side)
    c.add(ball(9, 5), q @ T(y=0.024) @ S(0.027, 0.036, 0.018))
    for j in range(4):
        x = (j - 1.5) * 0.0117
        finger = v([[x, 0.027, 0.009], [x, 0.049, 0.004], [x, 0.054, -0.011], [x, 0.042, -0.021]])
        if open_palm:
            finger[2] = [x * 1.23, 0.069, 0.0]
            finger[3] = [x * 1.397, 0.084 - 0.004 * abs(j - 1), -0.006]
        c.add(ring(finger, [0.0077, 0.007, 0.0063, 0.0043], 5), q)
    c.add(
        ring(
            [
                (0.022 * side, 0.019, 0.0),
                (0.032 * side, 0.029, -0.006),
                (0.031 * side, 0.041, -0.015),
                (0.021 * side, 0.043, -0.021),
            ],
            [0.011, 0.01, 0.008, 0.005],
            5,
        ),
        q,
    )


def joint(c, a, b, d, r, leg):
    """Single continuous sweep through shoulder, elbow and wrist.

    The forearm turns near the crook. A common frame avoids the seam
    between opposing parts that appears when two cones meet at a joint.
    """
    a, b, d = v(a), v(b), v(d)
    m = np.linspace(0.0, 2.0, 32)[:, None]
    u = np.clip(m - 1.0, -0.095, 0.095) / 0.095
    u = 0.5 + 0.5 * u
    u = u * u * (3.0 - 2.0 * u)
    p = mix(a + (b - a) * m, b + (d - b) * (m - 1.0), u)
    dy = unit(np.gradient(p, axis=0))
    dx = unit(np.cross(dy, v([0.0, 0.121, 1.0])))
    dz = unit(np.cross(dx, dy))
    theta = np.arange(13)[None, :] * tau / 13.0
    tilt = 0.163 + 0.633 * m
    # More oval around the triceps, narrower immediately above the
    # kneecap, with an offset just below the calf.
    if leg:
        profile = v(
            [
                [0.0, 0.066, 0.073],
                [0.31, 0.069, 0.076],
                [0.61, 0.062, 0.063],
                [0.89, 0.044, 0.043],
                [1.01, 0.045, 0.049],
                [1.14, 0.043, 0.044],
                [1.34, 0.044, 0.049],
                [1.77, 0.028, 0.03],
                [2.0, 0.026, 0.03],
            ]
        )
    else:
        profile = v(
            [
                [0.0, 0.047, 0.046],
                [0.16, 0.048, 0.045],
                [0.441, 0.039, 0.043],
                [0.619, 0.041, 0.046],
                [0.88, 0.031, 0.031],
                [1.01, 0.031, 0.032],
                [1.21, 0.034, 0.036],
                [1.491, 0.029, 0.031],
                [1.82, 0.019, 0.022],
                [2.0, 0.021, 0.02],
            ]
        )
    width, depth = PchipInterpolator(profile[:, 0], profile[:, 1:], axis=0)(m[:, 0]).T
    across = (width[:, None] + 0.002 * np.cos(4.0 * theta + tilt)) * np.sin(theta + tilt)
    along = depth[:, None] * np.cos(theta + tilt) + (
        0.004 * np.cos(m * 3.48) if leg else 0.003 * np.cos(m * 5.61)
    )
    pts = p[:, None, :] + across[..., None] * dx[:, None, :] + along[..., None] * dz[:, None, :]
    c.add(surface(*pts.transpose(2, 0, 1), closed=True))
    c.bead(a, (r, r, r), n=11, h=6)
    if leg:
        c.bead(d, (0.027, 0.028, 0.026), n=8, h=5)
    else:
        c.bead(d, (0.021, 0.021, 0.022), n=8, h=5)


def mantle(c, seed, suit):
    # Height, half breadth and half depth. The clavicles and waist
    # carry the robe. Undercut the shoulders and relieve its long folds.
    profile = v(
        [
            [0.0, 0.178, 0.128],
            [0.094, 0.181, 0.143],
            [0.241, 0.153, 0.133],
            [0.364, 0.135, 0.131],
            [0.481, 0.111, 0.104],
            [0.531, 0.101, 0.092],
            [0.576, 0.087, 0.078],
            [0.601, 0.087, 0.077],
            [0.659, 0.096, 0.081],
            [0.718, 0.108, 0.089],
            [0.757, 0.119, 0.093],
            [0.781, 0.125, 0.082],
            [0.797, 0.126, 0.069],
            [0.823, 0.067, 0.053],
            [0.843, 0.042, 0.044],
        ]
    )
    if suit == 1:
        profile[:, 1] *= 1.061
    elif suit == 2:
        profile[:, 1] *= 0.943
    ymin = 0.046 if suit == 0 else 0.44
    h = np.linspace(ymin, 0.843, 65 if suit == 0 else 41)[:, None]
    w, d = PchipInterpolator(profile[:, 0], profile[:, 1:], axis=0)(h[:, 0]).T
    t = np.arange(65)[None, :] * tau / 65.0
    skirt = np.clip((0.561 - h) * 2.537, 0.0, 1.0)
    angle = t + 0.164 * h + 0.391 * np.sin(h * 6.92 + t) * skirt
    lobe = 0.961 * np.sin(10.0 * t - 5.373 * h + 0.519 * np.sin(5.0 * t + seed)) + 0.533 * np.sin(
        17.0 * t + 10.41 * h
    )
    pleat = np.sin(5.641 * t - 11.19 * h + 2.271 * np.cos(3.0 * t + h * 7.84))
    fold = 0.041 * np.exp(-(((h - 0.559) / 0.061) ** 2))
    belly = 0.0066 if suit == 1 else 0.0143
    if suit == 1:
        ripple = lobe * (0.002 + skirt * 0.013) + 0.0023 * pleat
    else:
        ripple = lobe * (0.004 + skirt * 0.013) + 0.0041 * pleat
    x = (w[:, None] + ripple) * np.sin(angle) + skirt * 0.031 * np.sin(10.21 * h + seed)
    x += 0.009 * np.sin(8.43 * h - 1.11 * seed)
    y = h + skirt**3 * 0.018 * np.sin(5.0 * t + 0.449 * seed)
    z = (d[:, None] + ripple + fold * 0.117) * np.cos(angle)
    z += (
        0.018 * skirt
        + 0.005 * np.sin(12.761 * h + seed)
        + belly * (1.0 - np.cos(t * 2.114)) * np.exp(-(((h - 0.731) / 0.032) ** 2))
    )
    # Large diagonal folds span the shoulder and gather near a clasp.
    amp = (
        np.clip((h - 0.467) * 23.0, 0.0, 1.0)
        * np.clip((0.827 - h) * 51.0, 0.0, 1.0)
        * np.clip((z + 0.014) * 14.0, 0.0, 1.0)
    )
    if suit != 1:
        area = h + 0.632 * x - 0.167 * x * x - 0.047 * np.sin(7.711 * x)
        z += amp * (0.0053 * np.sin(91.0 * area + seed) + 0.003 * np.cos(151.0 * area - 1.41))
        z += amp * 0.021 * np.exp(-(((h - 0.633 + 0.632 * x) / 0.031) ** 2))
    else:
        z += amp * (
            0.007 * np.cos(68.0 * (h + 0.177 * np.cos(4.31 * x))) + 0.003 * np.sin(8.841 * t)
        )
    c.add(surface(x, y, z, closed=True))
    c.bead((0.0, 0.775, 0.0), (0.118, 0.054, 0.072), n=14, h=7)
    if suit == 0:
        # Raised gathering on the left hip and curls below the waist.
        for j in range(5):
            pos = (j - 2.5) * 0.021
            c.curve(
                [
                    (-0.114, 0.557, 0.0),
                    (-0.079 + pos, 0.506, 0.091),
                    (0.013 + pos, 0.467, 0.112),
                    (0.076 + pos, 0.451, 0.08 - 0.631 * pos),
                    (0.122, 0.453, -0.018),
                ],
                [0.003, 0.014, 0.017, 0.011, 0.003],
                13,
                6,
            )
        c.add(ring(np.stack((x[0], y[0], z[0]), axis=-1), 0.006, 5))
    elif suit == 1:
        for i in range(23):
            angle = tau * i / 23.0
            q = Y(angle) @ T(0.0, 0.47, 0.109) @ X(-0.137 + 0.031 * cos(2.547 * i))
            length = 0.119 + 0.029 * cos(i * 1.173)
            c.add(cube(0.121, 1), q @ S(0.034, length, 0.014))
            c.add(ball(7, 4), q @ T(0.0, -0.331 * length, 0.007) @ S(0.006, 0.006, 0.003))
        c.add(wheel(0.819, 24), T(y=0.531) @ S(0.122, 0.032, 0.109))
        c.add(wheel(0.894, 24), T(y=0.569) @ Z(-0.083) @ S(0.112, 0.013, 0.099))
        for j in range(7):
            a = 0.391 * j - 1.173
            c.bead((0.119 * sin(a), 0.531, 0.111 * cos(a)), (0.006, 0.006, 0.006), n=6, h=4)
        c.bead((0.0, 0.535, 0.104), (0.024, 0.024, 0.016), n=10, h=5)
        for j in range(2):
            c.bead((0.051 * (1 - 2 * j), 0.724, 0.064), (0.057, 0.041, 0.034), n=10, h=5)
    # Cord and ornament at the sternum. Plate harnesses receive a
    # short, pleated leather sleeve in place of the long windblown fold.
    if suit == 1:
        for j in range(3):
            y = (j - 1) * 0.014
            c.curve(
                [
                    (-0.089, 0.797 + y, -0.04),
                    (-0.102, 0.777 + y, 0.059),
                    (-0.041, 0.707 + y, 0.101),
                    (0.063, 0.629 + y, 0.077),
                    (0.081, 0.571 + y, 0.041),
                ],
                [0.017, 0.015, 0.013, 0.011, 0.006],
                13,
                6,
            )
    else:
        for j in range(4):
            c.curve(
                [
                    (-0.083, 0.801, 0.001),
                    (-0.101, 0.781, 0.069),
                    (-0.087, 0.711 - j * 0.031, 0.088),
                    (-0.124, 0.627 - j * 0.029, 0.047),
                    (-0.133, 0.551 - j * 0.071, 0.011),
                ],
                [0.031, 0.018, 0.014, 0.009, 0.002],
                12,
                6,
            )
        for j in range(3):
            y = 0.771 - j * 0.013
            c.curve(
                [
                    (-0.097, y, 0.063),
                    (-0.039, y - 0.027, 0.109),
                    (0.023, y - 0.019, 0.11),
                    (0.092, y + 0.027, 0.047),
                ],
                [0.014, 0.013, 0.009, 0.007],
                13,
                6,
            )
    c.bead((-0.091, 0.781, 0.081), (0.024, 0.024, 0.02), n=13, h=7)
    return c


# Elbow/wrist pairs, given for a right arm; sign reflects the other side.
ATTITUDES = {
    "call": ((0.235, 0.867, 0.033), (0.311, 1.011, 0.036)),
    "palm": ((0.157, 0.913, 0.087), (0.171, 1.084, 0.071)),
    "sword": ((0.297, 0.791, 0.076), (0.443, 0.804, 0.103)),
    "shield": ((0.183, 0.651, 0.044), (0.124, 0.537, 0.147)),
    "fold": ((0.189, 0.651, 0.086), (0.044, 0.586, 0.156)),
    "hang": ((0.196, 0.621, 0.041), (0.204, 0.461, 0.073)),
    "touch": ((0.221, 0.713, 0.067), (0.304, 0.602, 0.119)),
    "kneel": ((0.179, 0.621, 0.191), (0.327, 0.613, 0.237)),
    "horn": ((0.243, 0.809, 0.116), (0.131, 0.916, 0.173)),
    "standard": ((0.284, 0.779, 0.071), (0.344, 0.911, 0.059)),
    "hold": ((0.194, 0.671, 0.083), (0.121, 0.759, 0.171)),
    "staff": ((0.201, 0.663, 0.091), (0.24, 0.551, 0.166)),
    "laurel": ((0.216, 0.923, 0.233), (0.244, 1.051, 0.286)),
    "lyre": ((0.273, 0.787, 0.011), (0.401, 0.706, -0.003)),
    "reach": ((0.306, 0.734, 0.094), (0.423, 0.697, 0.103)),
}


def human(seed, kind, head, attitude, stance=0, yaw=0.0, tilt=0.0):
    c = Studio()
    mantle(c, seed, kind)
    # Superpose the head on a neck broad enough to carry the helmet.
    c.wire(
        [(0.0, 0.791, 0.0), (0.0, 0.833, 0.0), (0.0, 0.893, 0.007), (0.0, 0.904, 0.027)],
        [0.061, 0.049, 0.046, 0.039],
        14,
    )
    c.add(
        face(head),
        T(0.0, 0.895, 0.027) @ Y(yaw) @ X(tilt) @ Z(0.071 * cos(seed * 1.173)) @ S(1.151),
    )
    for index, sign in enumerate((-1, 1)):
        j = attitude[index]
        elbow, wrist = v(ATTITUDES[j]) * v([sign, 1.0, 1.0])
        shoulder = (0.119 * sign, 0.769, 0.0)
        joint(c, shoulder, elbow, wrist, 0.047, False)
        hand(c, elbow, wrist, j in ("palm", "reach", "lyre", "touch"), sign)
        if kind == 1:
            for j in range(5):
                c.add(
                    cube(0.119, 1),
                    turn(shoulder, elbow)
                    @ Y((j - 2.0) * 0.457)
                    @ T(0.0, 0.036, 0.048)
                    @ S(0.021, 0.071, 0.009),
                )
            c.bead(shoulder, (0.051, 0.053, 0.064), n=11)
            c.add(wheel(0.891, 11), turn(shoulder, elbow) @ T(y=0.046) @ S(0.051, 0.014, 0.051))
        thigh = v([0.067 * sign, 0.491, 0.0])
        if stance == 1:
            knee = v([sign * 0.086, 0.263, 0.071 * sign + 0.064])
            ankle = v([sign * 0.133, 0.047, -0.019 * sign + 0.017])
        elif stance == 2:
            knee = v([0.143 * sign, 0.297, 0.081 if sign > 0 else -0.083])
            ankle = v([0.259 * sign, 0.078, 0.099 if sign > 0 else -0.19])
        elif stance == 3:
            knee = v([sign * 0.077, 0.301, 0.157])
            ankle = v([0.129 * sign, 0.259, -0.13])
            if sign < 0:
                knee = v([-0.167, 0.404, 0.161])
                ankle = v([-0.221, 0.184, 0.128])
        elif stance == 4:
            knee = v([0.047 * sign - 0.061, 0.31, 0.043 * sign])
            ankle = v([sign * 0.094 + 0.051, 0.061, -0.076])
        else:
            knee = v([0.084 * sign, 0.273, 0.011 * sign])
            ankle = v([0.079 * sign, 0.061, 0.043 * sign])
        if kind:
            joint(c, thigh, knee, ankle, 0.067, True)
            # A sandal and the two bindings rise on opposite diagonals.
            c.add(
                wheel(0.83, 10), turn(ankle, knee) @ T(y=0.071) @ Z(0.143) @ S(0.041, 0.017, 0.041)
            )
            c.add(
                wheel(0.81, 10), turn(ankle, knee) @ T(y=0.092) @ Z(-0.193) @ S(0.047, 0.016, 0.047)
            )
            if kind == 2:
                for i in range(5):
                    a = 0.7 * i - 0.831
                    d = v([0.074 * sin(a), 0.019, 0.067 * cos(a)])
                    c.curve(
                        [
                            thigh + d,
                            mix(thigh, knee, 0.461) + d,
                            knee + d * 0.931,
                            knee + d * 0.881 + v([0.0, -0.071, 0.0]),
                        ],
                        [0.019, 0.026, 0.014, 0.002],
                        11,
                        6,
                    )
        if kind or seed != 3:
            if kind == 0:
                ankle = v([0.075 * sign, 0.049, 0.043])
            c.bead(
                ankle + v([0.011 * sign, -0.016, 0.043]),
                (0.037, 0.031, 0.096),
                Y(0.217 * sign),
                n=11,
                h=6,
            )
            q = T(ankle) @ Y(0.293 * sign)
            c.add(cube(0.131, 1), q @ T(0.0, -0.041, 0.039) @ S(0.072, 0.016, 0.167))
            c.add(cube(0.193, 1), q @ T(0.0, -0.006, 0.073) @ X(-0.214) @ S(0.077, 0.047, 0.033))
            c.add(cube(0.193, 1), q @ T(0.0, -0.014, 0.107) @ X(-0.141) @ S(0.071, 0.044, 0.027))
    return c.cast()


def blade(c, start, end, width=0.105):
    a, b = v(start), v(end)
    d = np.linalg.norm(b - a)
    q = turn(a, b)
    # A tapered lozenge section with raised central ridge and short guard.
    profile = v(
        [
            [-0.711, -0.0],
            [0.711, -0.0],
            [0.717, 0.298 * d],
            [0.521, d * 0.83],
            [0.0, d],
            [-0.541, d * 0.883],
            [-0.698, 0.294 * d],
        ]
    )
    profile[:, 0] *= width
    c.add(solid(profile, 0.57 * width), q)
    c.wire([a, b], [width * 0.41, 0.011], 6)
    c.add(drum(10, 0.13), q @ Z(pi * 0.5) @ S(0.719 * width, 6.127 * width, 0.871 * width))
    c.add(drum(9, 0.02), q @ T(y=-2.51 * width) @ S(0.473 * width, 5.183 * width, 0.473 * width))
    c.add(ball(7, 4), q @ T(y=-4.871 * width) @ S(0.819 * width))


def triumph_wing(c, m, spread=1.0):
    # The long primaries tuck under a second, shorter line of coverts.
    for j in range(17):
        u = j / 16.0
        angle = -0.354 - 0.911 * u
        q = m @ Z(angle) @ Y(0.087 * u) @ X(0.184 * sin(u * 4.0))
        c.add(feather(), q @ S(1.377, (3.994 - 1.719 * u) * spread, 0.841))
    for j in range(13):
        u = j / 12.0
        q = m @ T(z=0.189) @ Z(-0.339 - 1.14 * u)
        c.add(feather(), q @ S(1.112, (2.041 - 0.887 * u) * spread, 0.831))
    c.add(ball(13, 7), m @ T(0.419, 0.431, 0.071) @ Z(-0.714) @ S(0.47, 0.917, 0.363))


def palm(c, m):
    stem = v([(0.0, 0.0, 0.0), (0.16, 0.27, 0.11), (0.317, 0.583, 0.071), (0.364, 1.0, 0.017)])
    c.add(ring(stem, [0.026, 0.041, 0.021, 0.007], 7), m)
    for k in (-1, 1):
        for j in range(13):
            u = 0.093 + 0.863 * j / 13.0
            loc = (0.347 * sin(1.724 * u), u, 0.081 * sin(2.84 * u))
            length = 0.262 * (1.0 - u**4) + 0.04
            q = m @ T(loc) @ Z(-0.31 - k * 0.467 * (1.0 - u * 0.714))
            c.add(ball(7, 4), q @ T(0.0, length * 0.341, 0.0) @ S(0.021, length * 0.399, 0.026))


def pennant(c, m):
    # Drapery returning around a staff or passing behind a shoulder.
    y, x = np.mgrid[0.0:1.0:31j, 0.0:1.0:47j]
    column = 0.111 * np.sin(9.27 * x + y * 1.13) + 0.061 * np.sin(21.3 * x + 0.737 * y)
    seam = 0.033 * np.cos(37.8 * x - 5.217 * y) * np.sin(pi * y)
    curtain = surface(
        x + 0.113 * np.sin(y * 3.94) * x,
        y - 0.146 * np.sin(pi * x) + 0.091 * np.sin(7.23 * x) * y,
        column + seam,
    )
    c.add(curtain, m)
    for i in (0, -1):
        c.add(ring(curtain.data[:, :3].reshape(31, 47, 3)[i], 0.014, 5), m)


def trumpet(c, m):
    horn = lathe(
        [
            (0.014, 0.0),
            (0.031, 0.01),
            (0.021, 0.071),
            (0.023, 0.663),
            (0.035, 0.811),
            (0.073, 0.891),
            (0.149, 0.989),
            (0.163, 1.0),
            (0.139, 1.0),
            (0.067, 0.914),
            (0.021, 0.873),
        ],
        17,
    )
    c.add(horn, m)
    c.add(rim(0.113, 18, 6), m @ T(y=0.993) @ S(0.161))


def buckler(c, m, width):
    c.add(
        lathe(
            [
                (0.911, -0.091),
                (0.973, -0.086),
                (1.0, -0.033),
                (0.993, 0.037),
                (0.917, 0.073),
                (0.877, 0.039),
                (0.833, 0.061),
                (0.597, 0.117),
                (0.413, 0.171),
                (0.167, 0.227),
                (0.0, 0.244),
            ],
            32,
        ),
        m @ X(pi * 0.5) @ S(width),
    )
    c.add(rim(0.019, 36, 5), m @ T(z=0.073 * width) @ X(pi * 0.5) @ S(0.781 * width))
    for i in range(16):
        c.add(
            ball(6, 4),
            m @ Z(tau * i / 16.0) @ T(0.0, 0.881 * width, 0.061 * width) @ S(0.041 * width),
        )
