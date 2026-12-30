"""After the rain. Traffic at the red signal and a last electric tram.
Car origin is between the axles, +Z to the headlights.
"""

from functools import lru_cache
from math import cos, sin, pi, tau
import numpy as np

from monument.geometry import Shape, ball, drum, lathe, mat, ribbon, surface, wheel
from monument.space import T, S, X, Y, Z, series, unit, v
from future_works import Parts, box, gasket, hoop_xy, install, pipe, stick, xyz
from future_walk import Wardrobe, mount

TYRE = mat("14161a", 0.06, 0.587, 0.0, 0.14, 304)
SEAM = mat("141c22", 0.31, 0.346, 0.0, 0.096, 304)
GRILLE = mat("232a31", 0.76, 0.27, 0.0, 0.054, 304)
SILVER = mat("b0b3b1", 0.903, 0.176, 0.0, 0.043, 304)
WINDSHIELD = mat("233442", 0.267, 0.157, 0.0, 0.023, 305)
BRAKE = mat("ff1c0c", 0.0, 0.274, 19.2, 0.0, 307)
MARKER = mat("ff8a28", 0.18, 0.34, 9.41, 0.0, 307)
HID = mat("dbf6ff", 0.124, 0.217, 56.9, 0.0, 307)
WARM = mat("ffd595", 0.124, 0.217, 47.1, 0.0, 307)
WINDOW = mat("ffeabe", 0.1, 0.213, 1.917, 0.0, 308)
LIT_CAB = mat("ffd694", 0.073, 0.381, 1.951, 0.0, 307)
METRO = mat("ac3825", 0.412, 0.231, 0.0, 0.165, 304)
TWILIGHT = mat("d4d7cb", 0.361, 0.241, 0.0, 0.053, 304)
PAINTS = [
    mat(col, 0.583, 0.176, 0.0, 0.054, 304)
    for col in ("4b626e", "a43822", "bcc7c5", "df9531", "293243", "1a2531", "e2dedd")
]


@lru_cache(None)
def car(kind=0, hero=False):
    """Three body styles sharing an axle, bumper and engine platform."""
    o = Parts()
    roof, tail, front = [(1.48, -1.12, 0.43), (1.612, -1.627, 0.59), (1.334, -0.951, 0.26)][kind]
    z, w, level = v(
        [
            [-2.204, 0.431, 0.786],
            [-2.156, 0.797, 0.849],
            [-1.991, 0.924, 0.889],
            [-1.647, 0.949, 0.934],
            [-1.34, 0.952, 0.943],
            [-0.843, 0.929, 0.948],
            [0.117, 0.918, 0.932],
            [1.32, 0.94, 0.891],
            [1.693, 0.944, 0.854],
            [1.931, 0.91, 0.826],
            [2.107, 0.832, 0.754],
            [2.166, 0.581, 0.722],
            [2.174, 0.476, 0.681],
        ]
    ).T
    # The roof crown and shoulder are separate skins. The low valance wraps
    # right round the car and picks up moving headlights on its turned lip.
    section = v(
        [
            [-0.783, 0.0],
            [-0.963, 0.027],
            [-1.0, 0.42],
            [-0.981, 0.634],
            [-1.0, 0.753],
            [-0.966, 0.886],
            [-0.873, 0.958],
            [-0.73, 0.93],
            [-0.517, 0.994],
            [0.0, 1.0],
        ]
    )
    u, h = np.r_[section, section[-2::-1] * [-1.0, 1.0]].T
    o.set(
        "paint",
        surface(w[:, None] * u, 0.242 + (level[:, None] - 0.242) * h, z[:, None], closed=True),
    )
    o.set(SEAM, box((0.0, 0.356, 0.0), (1.69, 0.356, 4.062), 0.065))
    zz, ww, hh = v(
        [
            [-1.95, 0.794, 0.913],
            [tail - 0.21, 0.716, roof - 0.068],
            [tail, 0.681, roof - 0.013],
            [-0.427, 0.677, roof],
            [front, 0.677, roof - 0.034],
            [front + 0.128, 0.693, roof - 0.08],
            [1.303, 0.817, 0.918],
            [1.36, 0.855, 0.868],
        ]
    ).T
    a, b = v(
        [
            [-1.0, 0.0],
            [-0.947, 0.803],
            [-0.876, 0.932],
            [-0.7, 0.979],
            [0.0, 1.0],
            [0.7, 0.979],
            [0.876, 0.932],
            [0.947, 0.803],
            [1.0, 0.0],
        ]
    ).T
    o.set(WINDSHIELD, surface(ww[:, None] * a, 0.901 + (hh[:, None] - 0.901) * b, zz[:, None]))
    o.set(
        "paint",
        surface(ww[1:6, None] * a[1:-1], 0.925 + (hh[1:6, None] - 0.914) * b[1:-1], zz[1:6, None]),
    )
    for side in (-1.0, 1.0):
        x = side * 0.853
        o.set(
            "paint",
            stick((x, 0.89, 1.365), (side * 0.604, roof - 0.079, front + 0.044), 0.068, 0.117),
            stick((x, 0.885, -1.915), (side * 0.628, roof - 0.077, tail), 0.084, 0.237),
            stick(
                (side * 0.616, roof - 0.072, tail),
                (side * 0.617, roof - 0.075, front),
                0.059,
                0.082,
            ),
        )
        o.set(SEAM, stick((x, 0.868, -0.391), (side * 0.61, roof - 0.073, -0.37), 0.106, 0.14))
        o.set(
            SILVER,
            box((x, 0.891, -0.306), (0.087, 0.021, 3.17)),
            stick((x * 0.97, 0.917, 0.661), (side * 0.953, 0.981, 0.791), 0.05),
        )
        o.set("paint", box((side * 0.997, 0.997, 0.766), (0.19, 0.093, 0.18), 0.2))
        o.set(MARKER, box((side * 1.013, 0.987, 0.859), (0.122, 0.0076, 0.011)))
        for axle in (-1.413, 1.382):
            at = T(0.866 * side, 0.333, axle) @ Z(pi * 0.5)
            if hero:
                o.set(
                    TYRE,
                    lathe(
                        [
                            (0.204, -0.117),
                            (0.288, -0.112),
                            (0.32, -0.087),
                            (0.333, -0.067),
                            (0.333, 0.067),
                            (0.32, 0.087),
                            (0.288, 0.112),
                            (0.204, 0.117),
                        ],
                        n=24,
                        smoothness=True,
                    ).place(at),
                )
                o.set(SEAM, gasket((side * 0.953, 0.333, axle), 0.227, 0.066, 24, Z(pi * 0.5)))
                o.set(
                    SILVER,
                    wheel(0.872, 18).place(
                        T(side * 0.986, 0.333, axle) @ Z(pi * 0.5) @ S(0.229, 0.01, 0.229)
                    ),
                )
                for t in np.arange(10) * tau / 10:
                    o.set(
                        GRILLE,
                        stick(
                            (side * 0.987, 0.333, axle),
                            (side * 0.989, 0.333 + 0.215 * cos(t), axle + 0.215 * sin(t)),
                            0.029,
                        ),
                    )
                theta = np.linspace(0.0, pi, 16)
                o.set(
                    SEAM,
                    ribbon(
                        xyz(
                            side * 0.945,
                            0.338 + 0.368 * np.sin(theta),
                            axle + 0.374 * np.cos(theta),
                        ),
                        0.027,
                        5,
                    ),
                )
            else:
                o.set(TYRE, drum(12, 0).place(at @ S(0.332, 0.217, 0.332)))
                o.set(GRILLE, gasket((side * 0.975, 0.333, axle), 0.209, 0.017, 8, Z(pi * 0.5)))
        o.set(
            GRILLE, box((side * 0.643, 0.638, 2.118), (0.391, 0.166, 0.128), 0.12, Y(side * 0.352))
        )
        o.set(
            "lamp", box((side * 0.652, 0.636, 2.179), (0.314, 0.0378, 0.044), 0.087, Y(side * 0.37))
        )
        o.set(
            BRAKE,
            box((0.585 * side, 0.734, -2.153), (0.386, 0.064, 0.093), 0.099, Y(-side * 0.288)),
        )
        if hero:
            for j in range(4):
                at = (0.508 + 0.078 * j) * side, 0.622, 2.239 - 0.03 * j
                o.set("lamp", gasket(at, 0.0327, 0.023, 13, X(pi * 0.5)))
            o.set(SILVER, stick((0.468 * side, 0.704, 2.254), (0.859 * side, 0.699, 2.092), 0.017))
            o.set(
                "lamp",
                stick((0.452 * side, 0.684, 2.246), (0.835 * side, 0.681, 2.109), 0.0117),
                stick((0.834 * side, 0.686, 2.109), (0.816 * side, 0.457, 2.126), 0.0168),
            )
            o.set(
                SEAM,
                box((side * 0.728, 0.406, 2.119), (0.184, 0.143, 0.075), 0.123, Y(side * 0.38)),
            )
            o.set(
                MARKER,
                box((side * 0.726, 0.442, 2.167), (0.098, 0.017, 0.024), 0.15, Y(side * 0.38)),
            )
            for j in range(3):
                o.set(
                    GRILLE,
                    box(
                        (side * 0.721, 0.327 + 0.029 * j, 2.161),
                        (0.163, 0.013, 0.01),
                        0,
                        Y(side * 0.38),
                    ),
                )
            o.set("paint", stick((side * 0.423, 0.814, 1.626), (side * 0.611, 0.923, 1.252), 0.024))
            o.set(SEAM, stick((side * 0.92, 0.212, -1.087), (side * 0.92, 0.21, 1.081), 0.04, 0.07))
            for lo, hi in [(0.941, 1.544), (-1.561, -0.816)]:
                o.set(
                    SEAM, stick((side * 0.894, 0.823, lo), (side * 0.896, 0.821, hi), 0.011, 0.026)
                )
    o.set(
        "paint",
        box((0.0, 0.629, 2.12), (0.934, 0.178, 0.117), 0.095),
        box((0.0, 0.638, -2.128), (1.34, 0.369, 0.091), 0.095),
    )
    o.set(SEAM, box((0.0, 0.396, 2.165), (1.125, 0.225, 0.099), 0.111))
    o.set(GRILLE, box((0.0, 0.618, 2.19), (0.941, 0.104, 0.03), 0.067))
    if hero:
        for j in range(5):
            o.set(GRILLE, box((0.0, 0.31 + 0.033 * j, 2.224), (1.0 + j * 0.013, 0.012, 0.012)))
        o.set(
            SILVER,
            box((0.0, 0.43, 2.236), (0.485, 0.112, 0.033), 0.047),
            hoop_xy((0.0, 0.617, 2.216), 0.039, 0.011, 0.012, 16),
            stick((-0.461, 0.699, 2.208), (0.461, 0.699, 2.208), 0.009),
        )
        for z_ in (-1.0, 1.0):
            o.set(
                SEAM,
                stick((z_ * 0.537, 0.942, 1.315), (0.06 + z_ * 0.517, 1.049, 1.192), 0.007),
                stick((z_ * 0.603, 1.047, 1.188), (z_ * 0.117, 1.084, 1.128), 0.012),
            )
        for j in range(7):
            o.set(
                SEAM, box((-0.18 + j * 0.057, 0.43, 2.254), (0.023 + 0.007 * (j % 3), 0.052, 0.003))
            )
    return o.freeze()


@lru_cache(None)
def carriage(cab):
    o = Parts()
    half = 4.24
    o.set(
        METRO,
        box((0.0, 0.81, 0.0), (half * 2, 1.114, 2.42), 0.035),
        box((0.0, 3.047, 0.0), (half * 2, 0.452, 2.31), 0.037),
    )
    o.set(TWILIGHT, box((0.0, 1.418, 0.0), (half * 2, 0.116, 2.422)))
    o.set(GRILLE, box((0.0, 0.337, 0.0), (half * 1.91, 0.451, 2.052)))
    # Open the camera side of the car. Real silhouettes and brass grab
    # bars pass in front of the illuminated far wall as the tram recedes.
    o.set(LIT_CAB, box((0.0, 2.153, -1.133), (8.34, 1.465, 0.097)))
    o.set(WARM, box((0.0, 2.783, 0.0), (8.337, 0.077, 0.081)))
    o.set(GRILLE, box((0.0, 2.669, -0.18), (8.28, 0.034, 0.053)))
    rng = np.random.default_rng(216 + int(cab))
    for j in range(13):
        x = -3.84 + j * 0.63
        if j in (2, 8, 10):
            continue
        at = T(x, 0.92 - rng.uniform(0.0, 0.39), rng.uniform(-0.476, 0.823)) @ Y(
            rng.uniform(0.0, tau)
        )
        o.set(
            GRILLE,
            lathe([(0.199, 0.27), (0.217, 0.871), (0.183, 1.016), (0.067, 1.093)], 8).place(
                at @ S(0.641, 1.0, 1.0)
            ),
        )
        o.set(SEAM, ball(7, 5).place(at @ T(0.069, 1.17, 0.0) @ S(0.107, 0.143, 0.103)))
        o.set(TYRE, ball(7, 4).place(at @ T(0.041, 1.222, 0.0) @ S(0.119, 0.117, 0.109)))
        if j % 3 == 0:
            o.set(GRILLE, pipe((x, 1.41, 0.34), (x, 2.713, 0.34), 0.021, 7))
            o.set(GRILLE, pipe((x - 0.097, 1.87, 0.43), (x, 2.431, 0.34), 0.047, 6))
        else:
            o.set(SEAM, hoop_xy((x, 2.576, -0.18), 0.069, 0.019, 0.027, 9))
    for k in (-1.0, 1.0):
        for j in range(7):
            x = -3.48 + 1.16 * j
            if j in (1, 5):
                o.set(GRILLE, box((x, 1.48, k * 1.21), (1.056, 2.63, 0.059)))
                o.set(SEAM, box((x, 1.458, k * 1.246), (0.045, 2.52, 0.023)))
                for side in (-1.0, 1.0):
                    o.set(WINDOW, box((x + side * 0.261, 2.14, k * 1.253), (0.371, 1.154, 0.007)))
                    o.set(MARKER, box((x + side * 0.457, 1.482, k * 1.253), (0.018, 2.35, 0.014)))
            else:
                if k < 0.0:
                    o.set(WINDOW, box((x, 2.138, k * 1.193), (1.078, 1.246, 0.018), 0.032))
                o.set(SEAM, box((x, 2.764, k * 1.193), (1.144, 0.122, 0.036)))
                o.set(SEAM, box((x, 1.499, k * 1.193), (1.144, 0.076, 0.036)))
                o.set(SEAM, box((x, 2.51, k * 1.213), (1.107, 0.042, 0.027)))
                o.set(TWILIGHT, box((x - 0.581, 2.14, k * 1.209), (0.081, 1.359, 0.069)))
        for j in (-1.0, 1.0):
            for dz in (-0.441, 0.441):
                o.set(
                    TYRE, gasket((j * 2.636 + dz, 0.309, k * 0.82), 0.326, 0.179, 14, X(pi * 0.5))
                )
        o.set(MARKER, box((1.21, 3.012, k * 1.157), (1.455, 0.064, 0.014)))
        o.set(SEAM, box((0.0, 3.373, k * 0.497), (4.71, 0.352, 0.771), 0.067))
        for x in np.linspace(-2.26, 2.26, 22):
            o.set(GRILLE, box((x, 3.598, k * 0.497), (0.039, 0.16, 0.813)))
    if cab:
        o.set(WINDSHIELD, box((4.217, 2.188, 0.0), (0.141, 1.464, 2.207), 0.034, Z(0.114)))
        for k in (-1.0, 1.0):
            o.set(HID, box((4.257, 0.88, k * 0.83), (0.067, 0.071, 0.411)))
    else:
        o.set(SEAM, box((4.59, 1.81, 0.0), (0.891, 2.83, 2.033)))
        for x in np.arange(4.29, 4.94, 0.074):
            o.set(GRILLE, box((x, 1.81, 0.0), (0.042, 2.79, 2.121)))
    return o.freeze()


def traffic(s):
    # The red-light queue ends at the far edge of the crossing. The two
    # leading bonnets have independent low beam colours and projection masks.
    for i, (x, z, kind, color) in enumerate(
        [
            (1.69, -5.949, 2, 0),
            (5.837, -6.623, 0, 3),
            (1.61, -11.71, 0, 5),
            (5.44, -12.21, 1, 1),
            (1.72, -17.47, 1, 6),
            (5.69, -17.833, 0, 2),
        ]
    ):
        install(
            s,
            car(kind, i < 2),
            T(x, 0.0, z),
            {"paint": PAINTS[color], "lamp": WARM if i % 2 else HID},
        )
    rng = np.random.default_rng(9529)
    for lane, x in enumerate([1.66, 5.55, 9.57, 13.41]):
        facing = Y(pi if lane > 1 else 0.0)
        for k in range(3):
            loc = [
                (x + rng.uniform(-0.17, 0.17), 0.0, -31.7 - 7.646 * j - rng.uniform(0.0, 1.11))
                for j in range(k, 13, 3)
            ]
            vehicle = series(loc) @ facing
            paint = v(PAINTS)[rng.integers(len(PAINTS), size=len(loc))]
            install(s, car(k), vehicle, {"paint": paint, "lamp": WARM if k % 2 else HID})
    with s.scope(lambda c: T(7.5 + 6.721 * (c.t - 92.7), 0.0, -23.76)):
        for i in range(3):
            install(s, carriage(i == 0), T(-9.24 * i))
        for end in (-1.0, 1.0):
            z = end * 0.389
            s.link((-0.31, 3.66, z), (-1.529, 4.487, z), 0.041, SEAM)
            s.link((-1.529, 4.487, z), (-0.316, 5.29, z), 0.033, SEAM)
        s.box((-0.316, 5.313, 0), (0.083, 0.046, 1.862), GRILLE, 0)
    for side in (-1.0, 1.0):
        s.box((5.0, 0.004, -23.76 + side * 0.786), (241.0, 0.007, 0.057), GRILLE, 0.0)
        s.link(
            (-104.0, 5.36, -23.76 + side * 0.065),
            (122.0, 5.36, -23.76 + side * 0.065),
            0.018,
            SEAM,
            6,
        )


# Reusable performers, 1.77 m tall with their forward vector on local +X.
# Their placements are static. Translation and alternating limbs use the
# same speed and phase in the depth, shadow and colour vertex programs.
COATS = [
    mat(col, 0.016, 0.641, 0.0, 0.0, 350, 1.0)
    for col in ("223040", "213f46", "be7932", "7a3533", "17212e", "89624c", "ded6c9", "8ba9ae")
]
CANOPIES = [
    mat(col, 0.061, 0.336, 0.0, 0.0, 353)
    for col in ("1b2837", "234961", "d99d57", "a52c21", "1a171d", "47394e", "e2cfad", "43686e")
]
HAT = mat("211d1e", 0.041, 0.673, 0.0, 0.0, 350, 1.0)
SKIN = mat("ac744e", 0.041, 0.593, 0.0, 0.0, 350)
LAPEL = mat("293341", 0.011, 0.664, 0.0, 0.0, 350, 1.0)
TROUSER = mat("232637", 0.027, 0.572, 0.0, 0.0, 351, 1.0)
SHOE = mat("161c26", 0.173, 0.341, 0.0, 0.0, 351)
STRAP = mat("492d23", 0.166, 0.436, 0.0, 0.0, 352)
SLEEVE = mat("2d3946", 0.061, 0.419, 0.0, 0.0, 352)
RIM = mat("989a9d", 0.631, 0.213, 0.0, 0.0, 350)


def parasol(o):
    # Eight radial gores curve between the tips. The rod has a real hook.
    frame = T(0.286, 2.067, 0.127) @ Z(-0.15) @ X(-0.073)
    radii = [
        (0.0, 0.047),
        (0.137, 0.031),
        (0.277, -0.011),
        (0.41, -0.062),
        (0.508, -0.121),
        (0.569, -0.187),
        (0.593, -0.259),
    ]
    u = np.linspace(0.0, tau, 33)[None, :]
    r, y = np.array(radii).T[:, :, None]
    trough = 0.5 - 0.5 * np.cos(8.0 * u)
    dr = r * (1.0 - 0.048 * trough)
    dy = y + trough * (0.069 * r * r - 0.016 * r)
    o.set("cap", surface(dr * np.cos(u), dy, dr * np.sin(u)).place(frame))
    points = xyz(dr * np.cos(u), dy, dr * np.sin(u))
    o.set(RIM, ribbon(points[-1], 0.0031, 4).place(frame))
    for j in range(8):
        o.set(HAT, ribbon(points[:, 4 * j], 0.0041, 4).place(frame))
        o.set(HAT, stick((0.0, -0.259, 0.0), tuple(points[4, 4 * j]), 0.009).place(frame))
    o.set(RIM, gasket((0.0, -0.437, 0.0), 0.011, 1.137, 8).place(frame))
    o.set(HAT, gasket((0.0, 0.106, 0.0), 0.019, 0.123, 8).place(frame))
    hook = np.linspace(pi, 2 * pi, 8)
    o.set(
        HAT,
        ribbon(
            xyz(0.051 + 0.051 * np.cos(hook), -1.017 + 0.051 * np.sin(hook), 0.0), 0.017, 6
        ).place(frame),
    )


@lru_cache(None)
def visage(woman):
    """Cluster the film's original head scans to the crossing distance.
    Averaging bind normals preserves the cheek and eye shadows between
    pixels. No animated skin palette is required on a background performer.
    """
    from walker_mesh import anatomy

    body = anatomy(woman)
    data = body.data
    keep = data[:, 1] > (1.371 if woman else 1.409)
    faces = body.indices[np.all(keep[body.indices], axis=1)]
    faces = np.cumsum(keep)[faces] - 1
    data = data[keep]
    cell = np.floor(data[:, :3] / 0.0137).astype(np.int32)
    _, index = np.unique(cell, return_inverse=True, axis=0)
    index = index.flatten()
    vtx = np.zeros((max(index) + 1, 9), dtype="f")
    np.add.at(vtx, index, data)
    vtx /= np.bincount(index)[:, None]
    faces = index[faces]
    valid = np.all(faces != np.roll(faces, 1, axis=1), axis=1)
    xyz_ = vtx[:, :3] - v([0.058, 1.529 if woman else 1.567, 0.0])
    return Shape(xyz_, faces[valid], unit(vtx[:, 3:6]), ambient=vtx[:, 8])


def commuter_head(o, hood, shelter):
    # A short fringe under the hood and a loose low bun under the parasol.
    head = T(0.091 if hood else 0.067, 1.628, 0.0) @ Z(-0.173 if hood else -0.106)
    o.set(SKIN, gasket((0.023, 1.501, 0.0), 0.059, 0.156, 8))
    o.set(SKIN, visage(shelter).place(head @ S(0.919 if hood else 0.963, 1.0, 1.0)))
    for k in (-1.0, 1.0):
        o.set(HAT, ball(7, 4).place(head @ T(0.076, 0.008, 0.034 * k) @ S(0.014, 0.004, 0.019)))
        o.set(
            HAT,
            ribbon(
                [(0.078, 0.019, k * 0.014), (0.078, 0.023, k * 0.037), (0.065, 0.021, k * 0.057)],
                [0.004, 0.005, 0.002],
                5,
            ).place(head),
        )
    o.set(HAT, ball(11, 6).place(head @ T(-0.028, 0.078, 0.0) @ S(0.112, 0.073, 0.096)))
    if hood:
        # A single open cowl, rolled over the forehead and tucked into the
        # collar. The asymmetric aperture keeps the mouth and nose in profile.
        a = np.linspace(0.0, tau, 23)[None, :]
        u = np.linspace(0.0, 1.0, 11)[:, None]
        x = -0.207 + 0.112 * u + 0.148 * u * u + 0.058 * (np.sin(a) - 0.29) * u
        neck = 0.117 * u**3 * np.maximum(0.0, -np.sin(a))
        r = 0.137 * np.sin(1.989 * u + 0.031) + 0.004 * np.cos(7 * a + u * 5.0)
        y = -0.017 + r * 1.127 * np.sin(a) - neck
        z = r * np.cos(a)
        o.set("coat", surface(x, y, z).place(head))
        o.set(HAT, ribbon(xyz(x[-1], y[-1], z[-1]), 0.01, 7).place(head))
        for side in (-1.0, 1.0):
            o.set(
                HAT,
                ribbon(
                    [
                        (0.13, 1.47, 0.091 * side),
                        (0.174, 1.359, 0.081 * side),
                        (0.163, 1.268, 0.061 * side),
                    ],
                    0.005,
                    5,
                ),
            )
            o.set(RIM, gasket((0.163, 1.261, 0.061 * side), 0.006, 0.021, 7))
    elif shelter:
        o.set(HAT, ball(10, 7).place(head @ T(-0.086, 0.013, 0.0) @ S(0.071, 0.122, 0.089)))
        o.set(HAT, ball(9, 6).place(head @ T(-0.137, -0.047, 0.0) @ S(0.064, 0.064, 0.061)))
        for k in (-1.0, 1.0):
            for j in range(7):
                q = 0.039 - 0.007 * j
                o.set(
                    HAT,
                    ribbon(
                        [
                            (q, 0.067, 0.074 * k),
                            (q - 0.027, 0.027, 0.086 * k),
                            (q - 0.079, -0.038, 0.083 * k),
                            (q - 0.097, -0.092, 0.066 * k),
                            (q - 0.067, -0.171, 0.076 * k),
                        ],
                        [0.013, 0.014, 0.011, 0.008, 0.002],
                        4,
                    ).place(head),
                )
    else:
        o.set(LAPEL, gasket((0.061, 1.693, 0.0), 0.114, 0.049, 12))


def overcoat(o, skirt, hood, shelter):
    # The hem is caught by the same wind as the red tram. The banding in
    # the sleeves and the bias of the raincoat have different frequencies.
    a = np.linspace(0.0, tau, 23)[None, :]
    yy = np.linspace(skirt, 1.454, 18)
    bands = [skirt, 0.951, 1.137, 1.269, 1.374, 1.423, 1.454]
    rx = np.interp(yy, bands, [0.172, 0.156, 0.142, 0.154, 0.119, 0.103, 0.071])[:, None]
    rz = np.interp(yy, bands, [0.217, 0.196, 0.178, 0.189, 0.208, 0.154, 0.103])[:, None]
    y = yy[:, None]
    wind = np.clip((0.951 - y) / (0.956 - skirt), 0.0, 1.0) ** 2
    u = 0.014 + 0.047 * (y - 1.11) - 0.043 * wind
    g = np.sin(7.0 * a + y) + 0.53 * np.cos(13.0 * a + 2.0 * y)
    crease = np.cos(61.0 * y - 4.1 * a + g) + 0.61 * np.sin(113.0 * y + 4.0 * a)
    fold = 0.004 * crease + 0.006 * g + 0.009 * wind * np.sin(a * 5.0 + y)
    x = u + (rx + fold) * np.cos(a)
    z = (rz + fold) * np.sin(a)
    y = y + 0.024 * wind * np.sin(2 * a + 0.35)
    o.set("coat", surface(x, y, z))
    o.set(LAPEL, ribbon(xyz(x[0], y[0], z[0]), 0.0073, 5))
    o.set(HAT, ribbon(xyz(x[:, 0], y[:, 0], z[:, 0]), 0.006, 5))
    o.set(RIM, ribbon(xyz(x[:, 0] + 0.004, y[:, 0], z[:, 0] + 0.003), 0.0021, 4))
    o.set(
        LAPEL,
        lathe(
            [
                (0.127, 1.385),
                (0.131, 1.414),
                (0.137, 1.427),
                (0.129, 1.441),
                (0.137, 1.466),
                (0.129, 1.493),
                (0.111, 1.517),
                (0.061, 1.519),
            ],
            12,
            4,
            0.041,
            True,
        ).place(T(0.013) @ Z(0.104) @ T(0.149) @ S(1.0, 1.0, 1.131)),
    )
    for side in (-1.0, 1.0):
        o.set(
            LAPEL, stick((0.136, 0.937, side * 0.127), (0.153, 1.059, side * 0.077), 0.017, 0.014)
        )
        if not hood:
            o.set(
                HAT,
                ribbon(
                    [
                        (0.127, 1.414, side * 0.097),
                        (0.173, 1.341, side * 0.059),
                        (0.164, 1.231, side * 0.017),
                    ],
                    [0.018, 0.031, 0.014],
                    5,
                ),
            )
    if shelter:
        o.set(HAT, lathe([(0.144, 1.074), (0.144, 1.103)], 16).place(T(0.017) @ S(1.0, 1.0, 1.317)))
        o.set(RIM, box((0.159, 1.085, 0.0), (0.014, 0.027, 0.061)))


@lru_cache(None)
def pedestrian(style):
    """Oilskin with an umbrella, hooded messenger or coat and briefcase."""
    o = Wardrobe()
    shelter = style == 0
    hood = style == 1
    skirt = 0.644 if shelter else (0.871 if hood else 0.762)
    overcoat(o, skirt, hood, shelter)
    o.part = "head"
    commuter_head(o, hood, shelter)
    o.part = "pack"
    if hood:
        o.set(LAPEL, ball(10, 6).place(T(-0.157, 1.161, 0.0) @ S(0.133, 0.256, 0.19)))
        o.set(HAT, box((-0.26, 1.211, 0.0), (0.071, 0.291, 0.293), 0.17))
        for k in (-1.0, 1.0):
            o.set(
                HAT,
                ribbon(
                    [
                        (-0.207, 1.137, 0.147 * k),
                        (-0.093, 1.409, 0.136 * k),
                        (0.043, 1.423, 0.17 * k),
                        (0.153, 1.223, 0.103 * k),
                        (-0.026, 1.068, 0.197 * k),
                    ],
                    0.022,
                    6,
                ),
            )
    for side in (-1.0, 1.0):
        # Knee and ankle folds sit on genuine ring sections, so the bending
        # knees keep a separate profile on the opposite side of the street.
        o.side = side
        o.part = "leg"
        leg = lathe(
            [
                (0.041, 0.057),
                (0.067, 0.096),
                (0.069, 0.126),
                (0.061, 0.156),
                (0.071, 0.247),
                (0.079, 0.314),
                (0.069, 0.426),
                (0.079, 0.467),
                (0.074, 0.524),
                (0.091, 0.637),
                (0.099, 0.761),
                (0.113, 0.896),
            ],
            9,
            flutes=5,
            ripple=0.067,
            smoothness=True,
        )
        o.set(TROUSER, leg.place(T(0.0, 0.0, side * 0.096) @ S(1.0, 1.0, 0.826)))
        o.part = "shoe"
        foot = T(0.0, 0.0, side * 0.096) @ Y(-side * 0.082)
        o.set(SHOE, ball(9, 5).place(foot @ T(0.051, 0.059, 0.0) @ S(0.146, 0.056, 0.054)))
        o.set(SHOE, box((0.061, 0.023, 0.0), (0.248, 0.024, 0.106), 0.153).place(foot))
        for cx, length in ((-0.019, 0.089), (0.123, 0.124)):
            o.set(SHOE, box((cx, 0.009, 0.0), (length, 0.018, 0.103), 0.128).place(foot))
        o.set(SHOE, gasket((0.0, 0.083, 0.0), 0.056, 0.091, 8).place(foot))
        shoulder = (0.017, 1.346, side * 0.194)
        if shelter and side > 0.0:
            o.part = "pack"
            wrist = (0.156, 1.163, 0.191)
            o.set(
                "coat",
                ribbon(
                    [shoulder, (-0.044, 1.127, 0.254), (-0.037, 1.044, 0.246), wrist],
                    [0.084, 0.073, 0.071, 0.051],
                    8,
                ),
            )
            o.set(HAT, ball(8, 5).place(T(wrist) @ S(0.051, 0.067, 0.051)))
            o.part = "canopy"
            parasol(o)
        else:
            o.part = "arm"
            wrist = (0.027, 0.829, side * 0.249)
            along = np.linspace(0.0, 1.0, 21)
            height = 1.346 - 0.517 * along
            width = 0.196 + 0.053 * along + 0.019 * np.sin(pi * along)
            swing = 0.017 + 0.01 * along - 0.066 * np.sin(pi * along)
            bend = 0.0037 * np.cos(118.0 * height) + 0.0023 * np.sin(67.0 * height)
            r = 0.087 - 0.034 * along + 0.01 * np.sin(pi * along) + bend
            o.set("sleeve", ribbon(xyz(swing, height, side * width), r, 9))
            o.set(STRAP, gasket(wrist, 0.049, 0.043, 9))
            o.set("sleeve", ball(8, 5).place(T(shoulder) @ S(0.08, 0.078, 0.083)))
            o.set(
                STRAP, ball(7, 5).place(T(wrist) @ T(0.019, -0.049, 0.0) @ S(0.042, 0.084, 0.034))
            )
    if style == 2:
        o.part, o.side = "case", -1.0
        o.set(STRAP, box((0.046, 0.571, -0.283), (0.366, 0.249, 0.123), 0.067))
        o.set(SLEEVE, box((0.046, 0.651, -0.289), (0.383, 0.116, 0.123), 0.077))
        o.set(STRAP, hoop_xy((0.046, 0.696, -0.283), 0.074, 0.014, 0.021, 11, 0.0, pi))
    return o.freeze()


def passers(s, cast, epoch):
    """Entries are style, palette, location, heading, stature, speed."""
    mount(s, cast, epoch, pedestrian, COATS, CANOPIES)


def commuters():
    # The opposing foot traffic passes behind the traveller in the cut to
    # his phone. At the end he leaves the commuters behind on the kerbs.
    cast = [
        (1, 1, 8.19, 0.0, -1.37, pi, 0.986, 1.293),
        (0, 3, 10.74, 0.0, -1.719, pi, 0.933, 1.148),
        (0, 5, -1.18, 0.112, -5.57, -0.977, 0.951, 0.0),
        (1, 0, -0.89, 0.112, -4.489, -0.33, 1.016, 0.0),
        (2, 1, -1.23, 0.112, -9.881, 0.737, 1.021, 0.0),
        (2, 4, -1.339, 0.112, -11.147, -0.672, 0.989, 0.0),
        (0, 0, -0.913, 0.112, -17.51, -0.437, 0.943, 0.0),
        (1, 3, -0.73, 0.112, -16.37, -0.711, 1.071, 0.0),
        (0, 1, 16.23, 0.112, -7.64, -2.083, 1.021, 0.0),
        (1, 1, 16.34, 0.112, -8.513, -1.947, 0.927, 0.0),
        (2, 5, 16.29, 0.112, -11.57, -1.57, 0.969, 0.0),
        (2, 0, 16.09, 0.112, -14.167, 0.719, 1.011, 0.0),
        (0, 3, 16.29, 0.112, -12.947, 1.141, 0.953, 0.0),
    ]
    # Mark positions at the rear tracking shot rather than at the head of
    # the crossing. The late arrivals close the gaps without walking through
    # the slower figures. Umbrellas pass between lamp standards and shops.
    for sign in (-1.0, 1.0):
        for j, (kind, color, x, lane, scale, speed) in enumerate(
            [
                (0, 0, 18.87, 4.491, 0.964, 1.049),
                (1, 4, 20.48, 4.879, 1.017, 1.172),
                (0, 5, 24.31, 4.499, 0.937, 1.016),
                (2, 1, 26.09, 4.877, 1.023, 1.193),
                (2, 0, 29.12, 4.359, 0.963, 1.169),
                (0, 1, 30.87, 4.503, 0.921, 1.208),
                (1, 5, 32.47, 4.81, 0.997, 1.357),
                (2, 4, 35.87, 4.414, 1.069, 1.263),
            ]
        ):
            if sign > 0.0 and j in (0, 1, 5):
                continue
            if sign > 0.0:
                speed += 0.046 * cos(3.21 * j)
                x += 2.98
                lane += 0.24
                scale *= 1.0 + 0.04 * sin(j * 2.7)
            cast.append((kind, color, x + 13.2 * speed, 0.112, sign * lane, pi, scale, speed))
    return cast


def rush(s):
    cast = commuters()
    passers(s, cast, 90.8)
