"""Silhouette above Pariser Platz. The pre-restoration, open wreath."""

from abbey_order import *
from pariser import horse
from scipy.interpolate import CubicSpline

copper = mat("4b6a61", 0.616, 0.471, 0.0, 0.137, 175)
bronzed = mat("3c574f", 0.719, 0.419, 0.0, 0.114, 175)
saddle = mat("253d37", 0.631, 0.573, 0.0, 0.156, 175)
polished = mat("809784", 0.733, 0.394, 0.0, 0.116, 175)


@lru_cache(None)
def horse_trunk():
    # Clipped elliptical sections along the spine. The flanks tuck above
    # the fetlocks, then widen again into the shoulder and withers.
    ribs = v(
        [
            [-1.533, 2.118, 0.041, 0.067],
            [-1.407, 2.139, 0.311, 0.394],
            [-1.177, 2.139, 0.519, 0.559],
            [-0.814, 2.129, 0.554, 0.611],
            [-0.512, 2.106, 0.497, 0.536],
            [-0.177, 2.051, 0.473, 0.587],
            [0.411, 2.051, 0.519, 0.676],
            [0.833, 2.102, 0.536, 0.733],
            [1.177, 2.173, 0.471, 0.657],
            [1.328, 2.196, 0.361, 0.437],
            [1.456, 2.197, 0.079, 0.13],
        ]
    )
    t = np.linspace(ribs[0, 0], ribs[-1, 0], 48)
    h, r, s = CubicSpline(ribs[:, 0], ribs[:, 1:], axis=0)(t).T
    theta = (np.arange(24) * tau / 24)[None]
    return surface(
        r[:, None] * np.sin(theta),
        h[:, None] + s[:, None] * np.cos(theta),
        t[:, None],
        closed=True,
        flip=True,
    )


@lru_cache(None)
def feather():
    # Each wing feather is bent about its long axis, with raised quill and
    # a tapering edge. The overlap faces west towards the camera.
    y, x = np.mgrid[0.0:1.0:17j, -1.0:1.0:7j]
    arc = 0.233 * np.sin(pi * y * 0.82) - 0.111 * y
    span = x * (0.096 + 0.049 * np.sin(pi * y)) * (1.0 - y**4.63)
    z = 0.047 * np.abs(x) + 0.041 * np.square(1.0 - y) + 0.091 * np.sin(2.861 * y)
    leaf = surface(span + arc, y, z)
    q = np.c_[arc[:, 3], y[:, 3], z[:, 3] - 0.011]
    return join(leaf, ribbon(q, np.linspace(0.026, 0.006, len(q)), 5))


def mounts(s, m):
    ms = []
    for j in range(4):
        k = j - 1.5
        ms.append(m @ T(k * 1.829, 0.0, 0.491 if abs(k) < 1 else -0.241) @ Y(0.078 * k))
    # Every trace is tied off at a real anchor, including when the four
    # teams are at different angles and depths.
    reins = m @ T(0.0, 0.819, -2.663) @ Y(0.146) @ T(0.721, 2.377, 0.913)
    horses = v(ms)
    s.add(horse_trunk(), horses, copper)
    for i, body in enumerate(horses):
        k = i - 1.5
        head = body @ T(0.0, 3.126, 1.379) @ Y(k * 0.146) @ X(-0.141)
        s.add(horse(), head @ S(2.367), copper)
        at = np.linalg.inv(body)
        nose = at @ head @ X(0.141)
        # Bridge the cut plane of the bust into the withers. A narrow
        # plait follows the crest, individual locks overlap the casting.
        s.add(
            ribbon(
                [
                    (0.0, 2.148, 0.579),
                    (0.0, 2.49, 0.447),
                    (0.0, 2.79, 0.511),
                    (0.0, 3.027, 0.639),
                    (0.0, 3.339, 0.946),
                    (0.0, 3.773, 1.44),
                ],
                [0.391, 0.449, 0.419, 0.319, 0.326, 0.219],
                22,
            ),
            body,
            copper,
        )
        spine = T(0.0, -3.126, -1.379)
        s.add(
            ribbon(
                [
                    (0.0, 2.562, 0.09),
                    (0.0, 2.742, 0.184),
                    (0.0, 3.029, 0.259),
                    (0.0, 3.174, 0.429),
                    (0.0, 3.449, 0.623),
                    (0.0, 3.784, 1.092),
                ],
                [0.21, 0.185, 0.139, 0.184, 0.174, 0.159],
                15,
            ),
            body @ nose @ spine,
            bronzed,
        )
        a = np.linspace(0.0, 1.0, 9)
        for strand in range(13):
            u = strand / 12.0
            x = -0.071 + 0.049 * np.cos(14 * u) + np.sin(2.799 * a) * 0.186 * np.sign(k)
            y = 2.753 + 1.23 * u - 0.477 * a + 0.047 * np.sin(4.691 * a - 3.71 * u)
            z = 0.116 + 1.033 * u**1.501 - 0.199 * np.sin(3.721 * a) + 0.02 * np.sin(7.13 * u)
            s.add(
                ribbon(np.c_[x, y, z], np.linspace(0.073, 0.021, len(a)), 6),
                body @ nose @ spine,
                bronzed,
            )
        # A fan of cast strands gives the tail an asymmetric silhouette.
        a = np.linspace(0.0, 1.0, 19)
        for strand in range(7):
            dx = (strand - 3) * 0.039
            x = (
                0.093 * np.sin(k * 1.7 + a * 5.0)
                + 0.213 * a * a * np.sign(k)
                + dx * (1.0 - 0.56 * a)
            )
            y = 2.319 - 1.996 * a + 0.079 * np.sin(5.47 * a + strand * 0.221)
            z = -1.321 - 0.376 * a - 0.133 * np.sin(4.21 * a) - 0.09 * cos(strand * 1.131)
            s.add(
                ribbon(np.c_[x, y, z], np.linspace(0.103, 0.016, len(a)), 6),
                body,
                bronzed if strand % 2 else saddle,
            )
        for sign in (-1, 1):
            # The raised hoof varies by side; the weight-bearing rear leg
            # reaches the base even on the more prominently rearing horses.
            down = sign == (-1 if i % 2 else 1)
            for forward in (False, True):
                if forward and down:
                    points = [
                        (0.253, 2.219, 0.961),
                        (0.373, 1.711, 0.871),
                        (0.387, 1.487, 0.776),
                        (0.397, 0.921, 1.037),
                        (0.413, 0.391, 1.123),
                        (0.413, 0.159, 1.181),
                    ]
                elif forward:
                    points = [
                        (0.293, 2.131, 1.016),
                        (0.4, 1.817, 1.153),
                        (0.446, 1.493, 1.473),
                        (0.453, 1.269, 1.831),
                        (0.479, 0.896, 1.771),
                        (0.477, 0.706, 1.683),
                    ]
                elif down:
                    points = [
                        (0.31, 2.219, -0.937),
                        (0.351, 1.769, -1.061),
                        (0.387, 1.529, -0.909),
                        (0.397, 0.97, -1.266),
                        (0.387, 0.482, -1.339),
                        (0.393, 0.149, -1.363),
                    ]
                else:
                    points = [
                        (0.287, 2.121, -1.012),
                        (0.38, 1.796, -0.841),
                        (0.369, 1.494, -0.597),
                        (0.396, 1.011, -0.846),
                        (0.388, 0.371, -0.691),
                        (0.389, 0.15, -0.598),
                    ]
                limb = v(points) * v([sign, 1.0, 1.0])
                t = np.linspace(0.0, 1.0, 21)
                curve = CubicSpline(np.linspace(0.0, 1.0, len(limb)), limb, axis=0)(t)
                radii = np.interp(
                    t,
                    [0.0, 0.191, 0.43, 0.558, 0.819, 0.934, 1.0],
                    [0.251, 0.273, 0.167, 0.137, 0.077, 0.102, 0.127],
                )
                s.add(ribbon(curve, radii, 10), body, copper)
                hoof = body @ T(limb[-1]) @ X(-0.134)
                s.add(
                    lathe([(0.176, -0.116), (0.173, -0.023), (0.117, 0.109)], 10),
                    hoof @ S(1.0, 1.0, 1.226),
                    saddle,
                )
            bit = (nose @ spine @ v((0.236 * sign, 2.621, 2.28, 1.0)))[:3]
            s.add(rim(0.179, 13, 5), body @ T(bit) @ Z(pi * 0.5) @ S(0.071), polished)
            harness = [
                (0.389 * sign, 2.437, 1.237),
                (0.611 * sign, 2.135, 1.131),
                (0.671 * sign, 1.72, 0.167),
                (0.667 * sign, 1.59, -1.179),
                (at @ m @ T(0.934 * sign, 1.349, -2.068))[:3, 3],
            ]
            s.add(ribbon(harness, 0.039, 6), body, saddle)
            neck = (nose @ spine @ v((0.326 * sign, 3.381, 2.102, 1.0)))[:3]
            rein = [
                bit,
                (0.469 * sign, 2.564, 1.533),
                (0.587 * sign, 2.409, 0.119),
                (0.511 * sign, 2.52, -1.597),
                (at @ reins)[:3, 3],
            ]
            s.add(ribbon(rein, 0.027, 6), body, bronzed)
            s.add(
                ribbon([bit, neck, (nose @ spine @ v((0.011, 3.851, 1.72, 1.0)))[:3]], 0.026, 6),
                body,
                polished,
            )
        path = np.linspace(-0.81 * pi, 0.81 * pi, 31)
        s.add(
            ribbon(
                np.c_[0.574 * np.sin(path), 2.027 + 0.711 * np.cos(path), 0.678 + path * 0.04],
                0.071,
                7,
            ),
            body,
            polished,
        )


def chariot(s, m):
    tub = m @ T(0.0, 0.0, -2.749)
    dress(s, tub, (0.0, 0.698, 0.0), (2.227, 0.264, 1.797), bronzed, 0.053)
    dress(s, tub, (0.0, 0.869, 0.0), (2.237, 0.119, 1.867), polished, 0.041)
    rods(s, tub, [-1.56, 0.869, 0.0], [1.56, 0.869, 0.0], 0.143, saddle, 12)
    sides = place(tub, [T(x=-1.326), T(x=1.326)]) @ Z(pi * 0.5)
    s.add(rim(0.088, 48, 8), sides @ T(x=0.841) @ S(0.773), copper)
    s.add(drum(16, 0), sides @ T(x=0.841) @ S(0.214, 0.39, 0.214), bronzed)
    spokes = place(sides @ T(x=0.841), around(12))
    rods(s, spokes, [0.0, 0.0, 0.126], [0.0, 0.0, 0.747], 0.043, copper, 7)
    a = np.linspace(-1.851, 1.851, 29)
    y = 0.81 + 1.092 * np.cos(a * 0.317)
    x = 1.073 * np.sin(a)
    z = 0.52 + 0.672 * np.cos(a)
    outer = np.stack([x, y, z], axis=-1)
    s.add(
        surface(np.tile(x, (2, 1)), v([np.full(len(x), 0.817), y]), np.tile(z, (2, 1))), tub, copper
    )
    s.add(ribbon(outer, 0.081, 8), tub, polished)
    # The charioteer's torso turns slightly against the direction of travel.
    rider = tub @ T(y=0.819, z=0.086) @ Y(0.146)
    drape = lathe(
        [
            (0.52, 0.0),
            (0.618, 0.179),
            (0.611, 0.31),
            (0.536, 0.449),
            (0.479, 0.887),
            (0.411, 1.119),
            (0.379, 1.36),
            (0.313, 1.677),
            (0.384, 1.796),
            (0.427, 2.123),
            (0.489, 2.371),
            (0.48, 2.481),
            (0.363, 2.557),
            (0.153, 2.661),
            (0.141, 2.888),
        ],
        42,
        13,
        0.131,
        True,
    )
    p = drape.data[:, :3]
    p[:, 2] -= 0.397 * np.exp(-p[:, 1])
    drape.data[:, 3:6] = normals(p, drape.indices)
    s.add(drape, rider, copper)
    s.add(ball(18, 9), rider @ T(0.0, 2.932, 0.031) @ S(0.241, 0.349, 0.251), copper)
    s.add(ball(14, 7), rider @ T(0.0, 3.047, -0.117) @ S(0.31, 0.294, 0.314), bronzed)
    s.add(ball(12, 6), rider @ T(0.0, 2.924, -0.419) @ S(0.173, 0.15, 0.167), bronzed)
    for j in range(14):
        s.add(
            ball(8, 5),
            rider
            @ T(0.0, 3.103, -0.113)
            @ Y(j * tau / 14)
            @ T(z=0.239)
            @ X(-0.289)
            @ T(y=0.021 * cos(j * 2.176))
            @ S(0.083, 0.229, 0.093),
            bronzed if j % 3 else copper,
        )
    for sign in (-1, 1):
        palm = (0.721, 2.377, 0.913) if sign > 0 else (-0.53, 2.647, 0.39)
        s.add(
            ribbon(
                [(0.384 * sign, 2.419, 0.0), (0.656 * sign, 2.177, 0.326), palm],
                [0.179, 0.116, 0.099],
                10,
            ),
            rider,
            copper,
        )
        s.add(ball(10, 6), rider @ T(palm) @ S(0.111, 0.131, 0.147), copper)
        root = rider @ T(0.256 * sign, 2.206, -0.184)
        for i in range(16):
            u = i / 15.0
            q = root @ Y(0.071 * sign) @ Z(-sign * (0.623 + 0.852 * u)) @ X(-0.281 - 0.22 * u)
            s.add(
                feather(),
                q @ S(sign * 1.171, 2.396 - 1.041 * u, 1.44),
                bronzed if i % 3 == 0 else copper,
            )
        rods(s, root, [0.0, 0.0, 0.0], [1.473 * sign, 1.61, -0.781], 0.061, polished)
    staff = rider @ T(-0.53, 0.0, 0.39)
    rods(s, staff, [0.0, 0.241, 0.0], [0.0, 3.873, 0.0], 0.067, polished, 9)
    wreath = staff @ T(y=4.513)
    roll(s, wreath, 0.667, 0.081, bronzed, 36)
    laurel = place(wreath, radial(29))
    for sign in (-1, 1):
        s.add(ball(7, 4), laurel @ T(y=0.677) @ Z(0.721 * sign) @ S(0.163, 0.069, 0.089), polished)


def victory(s):
    # The sculpture faces into Pariser Platz, away from the western camera.
    m = T(0.0, 20.391, 0.0) @ Y(pi)
    mounts(s, m)
    chariot(s, m)
