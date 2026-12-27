"""Traffic on the sides of the procession. Vehicles stop before the barriers,
well short of the pedestrian crossings, and remain in their lane.
"""

from functools import lru_cache
from collections import defaultdict
from etoile_boulevard import *

PAINTS = (
    "45566b",
    "7f2832",
    "373843",
    "dfded5",
    "656a6f",
    "aeafb7",
    "1a2231",
    "68727c",
    "61706a",
    "31343d",
    "bfc4c1",
    "243e57",
    "d4c6a9",
)
TYRES = mat("151821", 0.017, 0.781, 0.0, 0.19)
SILL = mat("29323a", 0.513, 0.342, 0.0, 0.13)
GLASS = mat("162737", 0.273, 0.143, 0.0, 0.07)
DAY = mat("e4eeff", 0.091, 0.227, 14.31, 0.0, 279, 0.0)
BRAKE = mat("ff3714", 0.041, 0.214, 9.13, 0.0, 279, 1.0)
BEAM = mat("393b42", 0.136, 0.473, 0.0, 0.079, 276, 7.0)


@lru_cache(None)
def tin(kind):
    # Local +Z points forward. Sections run from the rear bumper to the nose,
    # crown, side glass and pillared roof are all independent of the tyres.
    rear = (-1.361, -1.543, -0.977)[kind]
    height = (1.376, 1.596, 1.39)[kind]
    z, t, w = v(
        [
            [-2.121, 0.694, 0.773],
            [-1.987, 0.834, 0.873],
            [-1.813, 0.911, 0.894],
            [-1.469, 0.946, 0.917],
            [-0.341, 0.933, 0.914],
            [0.691, 0.911, 0.913],
            [1.357, 0.861, 0.891],
            [1.947, 0.781, 0.861],
            [2.12, 0.654, 0.747],
        ]
    ).T
    profile = v(
        [
            [-0.714, 0.0],
            [-0.951, 0.079],
            [-1.0, 0.47],
            [-0.991, 0.847],
            [-0.911, 0.971],
            [-0.471, 1.0],
            [0.0, 1.021],
            [0.717, 0.997],
            [0.911, 0.951],
            [0.991, 0.847],
            [1.0, 0.461],
            [0.941, 0.07],
            [0.731, 0.0],
        ]
    )
    profile = profile[::-1]
    hull = surface(
        profile[None, :, 0] * w[:, None],
        0.244 + (t[:, None] - 0.244) * profile[None, :, 1],
        z[:, None],
        closed=True,
    )
    wall = cube(0.0).place(T(0.0, 0.51, 0.0) @ S(1.544, 0.551, 4.173))
    roof = wheelcase(
        v(
            [
                (-1.811, 0.847, 0.861),
                (rear - 0.031, height - 0.071, 0.726),
                (rear + 0.119, height, 0.683),
                (0.337, height - 0.023, 0.67),
                (1.227, 0.833, 0.814),
            ]
        )
    )
    crown = cube(0.017, 1).place(T(0.0, height, 0.183 + rear * 0.5) @ S(1.364, 0.074, 0.419 - rear))
    grille = cube(0.0).place(T(0.0, 0.494, 2.117) @ S(0.793, 0.217, 0.063))
    rims = []
    rubber = []
    iron = []
    for k in (-1, 1):
        for zz in (-1.341, 1.331):
            m = T(k * 0.831, 0.321, zz) @ Z(pi * 0.5)
            rubber.append(drum(10, 0.0).place(m @ S(0.337, 0.239, 0.337)))
            rims.append(drum(8, 0.0).place(m @ T(y=-k * 0.127) @ S(0.211, 0.037, 0.211)))
        for p, q in [
            ((k * 0.843, 0.913, -0.39), (k * 0.697, height, -0.43)),
            ((k * 0.843, 0.839, 1.211), (k * 0.671, height, 0.33)),
            ((k * 0.841, 0.861, -1.711), (k * 0.701, height, rear)),
        ]:
            iron.append(cube(0.0).place(bar(p, q, 0.061, 0.099)))
        iron.append(cube(0.0).place(T(k * 0.943, 0.929, 0.703) @ S(0.157, 0.117, 0.198)))
    return join(hull, wall, crown, *iron), roof, join(grille, *rubber), join(*rims)


def wheelcase(rows):
    z, h, w = rows.T
    # The windshield angles inwards on the top edge.
    xz = v(
        [
            [-1.0, 0.0],
            [-1.0, 0.91],
            [-0.881, 0.997],
            [0.0, 1.01],
            [0.873, 0.997],
            [1.0, 0.913],
            [1.0, 0.0],
        ]
    )[::-1]
    return surface(
        xz[None, :, 0] * w[:, None],
        0.837 + (h[:, None] - 0.837) * xz[None, :, 1],
        z[:, None],
        closed=True,
    )


def builds(s, frames, k, rng):
    if not len(frames):
        return
    m = v(frames)
    shades = v([mat(x, 0.571, 0.281, 0.0, 0.057) for x in PAINTS])
    surf = shades[rng.integers(len(shades), size=len(frames))]
    full, roof, rubber, rims = tin(k)
    s.add(full, m, surf)
    s.add(roof, m, GLASS)
    s.add(rubber, m, TYRES)
    s.add(rims, m, RIVET)
    for sign in (-1, 1):
        dress(s, m, (0.594 * sign, 0.68, 2.087), (0.363, 0.127, 0.067), DAY)
        dress(s, m, (0.641 * sign, 0.676, -2.116), (0.354, 0.133, 0.071), BRAKE)
    if k == 1:
        dress(s, m, (0.0, 1.06, -1.859), (0.731, 0.071, 0.083), BRAKE)
    # This additional layer is actual asphalt under the beam, at the same
    # world coordinates as its surrounding road. Its normals and grain
    # therefore coincide as vehicles pull away.
    s.add(PATCH, m, BEAM)


def asphalt():
    z, x = np.mgrid[-3.4:5.7:2j, -1.59:1.59:2j]
    return surface(x, 0.023, z, flip=True)


PATCH = asphalt()


def traffic(s, level):
    rng = np.random.default_rng(921317)
    moving = defaultdict(list)
    fixed = defaultdict(list)
    for i, road in enumerate(rays()):
        frame = road.frame()
        width = road.wide
        if width > 5.47:
            for k in (-1, 1):
                for z in np.arange(129.9, 231.0, 6.71):
                    if 159.0 < z < 177.0 or rng.random() > 0.581:
                        continue
                    kind = int(rng.integers(3))
                    x = k * (width - 1.11) + rng.uniform(-0.041, 0.071)
                    q = (
                        frame
                        @ T(x, 0.051, z + rng.uniform(-0.361, 0.361))
                        @ Y((pi if k > 0 else 0) + rng.uniform(-0.029, 0.029))
                    )
                    fixed[kind].append(q @ S(1.0, 1.0, rng.uniform(0.831, 1.061)))
        # Slow moving lines on the open section before the barriers.
        for k in (-1, 1):
            x = k * min(2.447, width * 0.41)
            for z in (148.0, 157.37, 177.41, 188.51, 202.31, 211.417, 221.34):
                if rng.random() > 0.639:
                    continue
                kind = int(rng.integers(3))
                q = frame @ T(x + rng.uniform(-0.091, 0.091), 0.051, z + rng.uniform(-1.137, 1.131))
                q = q @ Y(pi if k > 0 else 0.0) @ S(1.0, 1.0, rng.uniform(0.909, 1.07))
                moving[kind, k, i].append(q)
        # Portable barriers give a visible end to the motorised street.
        count = max(1, int((width - 1.0) / 0.871))
        xx = np.linspace(-width + 0.77, width - 0.77, count)
        posts = frame @ series(np.c_[xx, np.zeros(len(xx)), 0.0 * xx + 123.31])
        dress(s, posts, (0.0, 0.571, 0.0), (0.077, 0.99, 0.081), RAMP)
        dress(s, posts, (0.0, 0.876, 0.041), (1.611, 0.141, 0.083), MARK)
        dress(
            s,
            posts,
            (0.0, 0.876, 0.087),
            (0.641, 0.149, 0.031),
            mat("c64922", 0.173, 0.433, 0.36, 0.0),
        )
        dress(s, posts, (0.0, 0.116, 0.0), (0.171, 0.119, 0.697), PEWTER)
    for k, frames in fixed.items():
        builds(s, frames, k, rng)
    base = s.parent
    for (kind, k, i), frames in moving.items():
        theta = rays()[i].angle

        def drift(c, k=k, theta=theta, i=i):
            t = c.t - 76.771
            progress = (0.39 + 0.059 * cos(i)) * t if k < 0 else 7.873 * (1.0 - exp(-0.173 * t))
            return T(-k * sin(theta) * progress, 0.0, -k * cos(theta) * progress)

        s.under(s.group(drift, base))
        builds(s, frames, kind, rng)
    s.under(base)
