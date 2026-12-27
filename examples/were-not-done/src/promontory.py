"""Pedestrians at architectural scale. Reusable mesh library for travelling cameras."""

from form import *
from supporters import cross_sections
from collections import defaultdict

# Separate hue groups for wool, trousers, shirts, hair, skin and travel bags.
wardrobe = [
    [
        "a8967d",
        "293652",
        "35424e",
        "7a3a29",
        "493330",
        "293546",
        "26374a",
        "56625a",
        "b9a491",
        "6b4c37",
        "836951",
        "495157",
        "202029",
        "aea389",
        "304054",
        "733528",
        "4b3b44",
        "514837",
    ],
    ["22232c", "283747", "343538", "514943", "263345", "342e29", "574639", "6a6b69"],
    ["cec1a8", "a29983", "555150", "e1d7bc", "374352", "6a362d", "63635c"],
    [
        "19181c",
        "292225",
        "362720",
        "211c18",
        "483424",
        "785036",
        "8e795e",
        "4d3731",
        "2b2724",
        "50392c",
        "2f2520",
    ],
    ["a87559", "d29678", "dbad8c", "be8970", "a57258", "dcaa8e", "b8866d", "c8957d"],
    ["332c23", "54412e", "734a35", "182133", "292833"],
    ["252227", "363437", "4c382a", "28272c", "c5b9ab"],
    ["84817d", "d2c4ac", "222632", "474945", "36485b", "975a3a"],
]


@lru_cache(28)
def pattern(seed):
    # Height 1.78 m. Forward is +Z. Positive limb IDs are the right side.
    rng = np.random.default_rng(seed * 4627 + 15)
    pieces = defaultdict(list)

    def add(part, colid, obj, m=I):
        pieces[(part, colid)].append(obj.place(m))

    def section(part, colid, rows, n=12, d=0.011):
        add(part, colid, cross_sections(rows, n, d))

    shape = seed % 2
    coat = seed % 5 in (0, 1)
    w = 1.0 - shape * 0.092
    L = 0.631 if coat else 0.896
    section(
        0,
        0,
        [
            (L, (0.214 if coat else 0.178) * w, 0.124, 0.0, -0.021),
            (L + 0.044, 0.193 * w, 0.131, 0.0, -0.014),
            (0.98, 0.181 * w, 0.14, 0.0, -0.011),
            (1.144, 0.156 * w, 0.117, 0.0, 0.0),
            (1.28, 0.182 * w, 0.132, 0.0, 0.0),
            (1.39, 0.214 * w, 0.119, 0.0, -0.001),
            (1.458, 0.186 * w, 0.093, 0.0, -0.009),
            (1.489, 0.098, 0.083, 0.0, -0.013),
        ],
        14,
        0.036,
    )
    section(0, 2, [(1.429, 0.088, 0.068, 0.0, -0.012), (1.504, 0.078, 0.073, 0.0, -0.018)], 11)
    add(
        0,
        2,
        ribbon(
            [(0, 1.465, 0.087), (0, 1.358, 0.121), (0, 1.265, 0.137), (0, 1.17, 0.125)], 0.015, 6
        ),
    )
    if seed % 3 == 1:
        section(
            0,
            7,
            [
                (1.431, 0.142, 0.094, 0.0, 0.003),
                (1.473, 0.12, 0.104, 0.0, 0.013),
                (1.513, 0.093, 0.088, 0.0, 0.02),
            ],
            12,
            0.047,
        )
        add(0, 7, cube(0.126, 1), T(0.061, 1.315, 0.138) @ Z(-0.132) @ S(0.067, 0.321, 0.021))
    # Nose, ear, chin, hairline, hat and scarf break up the head contour in backlight.
    add(0, 4, drum(9, 0.0), T(0.0, 1.505, 0.006) @ S(0.054, 0.144, 0.059))
    face = T(0.0, 1.512, 0.021) @ Y(rng.uniform(-0.524, 0.664)) @ X(rng.uniform(-0.213, 0.161))
    head = cross_sections(
        [
            (0.01, 0.021, 0.037, 0.0, 0.052),
            (0.037, 0.062, 0.064, 0.0, 0.027),
            (0.084, 0.081, 0.088, 0.0, 0.01),
            (0.117, 0.083, 0.097, 0.0, 0.0),
            (0.163, 0.088, 0.094, 0.0, -0.004),
            (0.198, 0.072, 0.076, 0.0, 0.0),
            (0.226, 0.038, 0.047, 0.0, -0.018),
            (0.231, 0.0, 0.0, 0.0, -0.019),
        ],
        13,
    )
    add(0, 4, head, face)
    add(0, 4, ball(7, 4), face @ T(0.0, 0.092, 0.094) @ S(0.015, 0.021, 0.018))
    add(0, 3, ball(13, 7), face @ T(y=0.176, z=-0.019) @ S(0.093, 0.082, 0.107))
    add(0, 3, ball(10, 6), face @ T(y=0.127, z=-0.062) @ S(0.089, 0.093, 0.064))
    for k in (-1, 1):
        add(0, 4, ball(6, 4), face @ T(0.082 * k, 0.099, -0.005) @ S(0.011, 0.026, 0.014))
        add(0, 3, ball(7, 5), face @ T(0.072 * k, 0.144, -0.031) @ S(0.019, 0.046, 0.071))
    if seed % 3 == 0:
        add(0, 7, ball(11, 7), face @ T(y=0.199, z=-0.017) @ S(0.102, 0.089, 0.111))
        add(0, 7, rim(0.176, 13, 6), face @ T(y=0.175, z=-0.021) @ S(0.097, 0.104, 0.11))
    elif shape and seed % 5 != 1:
        add(0, 3, ball(10, 6), face @ T(y=0.017, z=-0.119) @ X(-0.11) @ S(0.079, 0.158, 0.054))
        add(0, 3, ball(9, 5), face @ T(y=0.151, z=-0.129) @ S(0.06, 0.069, 0.061))
    if seed % 3 != 2:
        for i in (-1, 1):
            add(
                0,
                5,
                ribbon(
                    [
                        (0.127 * i, 1.28, 0.091),
                        (0.122 * i, 1.427, 0.057),
                        (0.107 * i, 1.46, -0.061),
                        (0.084 * i, 1.389, -0.186),
                    ],
                    0.024,
                    6,
                ),
            )
        add(0, 5, cube(0.237, 2), T(0.0, 1.24, -0.161) @ X(-0.074) @ S(0.276, 0.366, 0.139))
        add(0, 7, cube(0.137, 1), T(0.0, 1.187, -0.246) @ S(0.236, 0.161, 0.064))
    for k in (-1, 1):
        d = k * 0.083 * w
        p = k * 0.219 * w
        # The shoulder pivot is on the clavicular line. Upper and lower
        # sleeves overlap at a lightly flexed elbow and share the swing.
        section(
            k * 4,
            0,
            [
                (0.941, 0.047, 0.034, p * 1.14, 0.097),
                (0.981, 0.051, 0.056, p * 1.156, 0.098),
                (1.162, 0.059, 0.073, p * 1.13, 0.003),
                (1.329, 0.078, 0.086, p, -0.011),
                (1.415, 0.071, 0.077, p * 0.916, -0.009),
                (1.448, 0.047, 0.06, p * 0.831, -0.004),
                (1.459, 0.014, 0.028, p * 0.711, -0.014),
            ],
            9,
            0.051,
        )
        add(k * 4, 4, ball(8, 5), T(p * 1.106, 0.905, 0.105) @ X(-0.331) @ S(0.036, 0.073, 0.045))
        section(
            k,
            1,
            [
                (0.449, 0.067, 0.067, d, 0.0),
                (0.558, 0.076, 0.077, d, -0.009),
                (0.763, 0.089, 0.103, d, -0.008),
                (0.883, 0.094, 0.117, d, 0.0),
                (0.993, 0.089, 0.109, d, 0.0),
            ],
            10,
            0.036,
        )
        section(
            k * 2,
            1,
            [
                (0.105, 0.056, 0.067, d, -0.011),
                (0.161, 0.064, 0.062, d, 0.0),
                (0.204, 0.054, 0.06, d, -0.004),
                (0.337, 0.065, 0.076, d, -0.011),
                (0.49, 0.071, 0.07, d, 0.0),
                (0.527, 0.061, 0.061, d, 0.0),
            ],
            10,
            0.041,
        )
        add(k * 3, 6, ball(10, 5), T(d, 0.068, 0.033) @ S(0.062, 0.066, 0.136))
        add(k * 3, 6, cube(0.211, 1), T(d, 0.024, 0.038) @ S(0.119, 0.043, 0.249))
    return [(part, it, join(*items)) for (part, it), items in pieces.items()]


def footfall(s, people, centre=12.648, seed=51, variations=14):
    """x,y,z, azimuth, speed (metres per second), scale."""
    rng = np.random.default_rng(seed)
    q = v(people)
    if not len(q):
        return
    rng.shuffle(q)
    for k in range(min(variations, len(q))):
        x, y, z, yaw, speed, h = q[k::variations].T
        n = len(h)
        m = series(np.c_[x, y, z], np.c_[h * rng.uniform(0.917, 1.122, n), h, h], yaw)
        pal = v([rng.integers(len(c), size=n) for c in wardrobe]).astype("i")
        phi = rng.uniform(0.0, 1.0, n)
        freq = np.where(
            speed > 0.0, 0.813 + 0.686 * (speed - 0.747) + rng.uniform(-0.041, 0.039, n), 0.311
        )
        step = np.minimum(0.984, speed / h / freq)
        motion = np.c_[phi, freq, step, np.full(n, centre)]
        for limb, id, mesh in pattern(k):
            hue = v(
                [
                    mat(col, 0.017, 0.813, 0.0, 0.26, 184, float(limb), float(id))
                    for col in wardrobe[id]
                ]
            )[pal[id]]
            s.add(mesh, m, hue, extra=motion)


def piazza(s):
    # Groups are laid out clear of the stanchions and of the travelling lens.
    rng = np.random.default_rng(515)
    points = []
    for i in range(89):
        theta = rng.uniform(-1.32, 0.573)
        off = rng.uniform(6.831, 21.13)
        x, z = (93.0 + off) * sin(theta), (78.0 + off) * cos(theta)
        if i % 7 == 1:
            x, z = rng.uniform(-76.0, -51.0), rng.uniform(71.0, 126.0)
        if x > 0 and z > 103:
            continue
        moving = rng.random() > 0.43
        az = (
            theta + pi * 0.5 * (1.0 if i % 2 else -1.0)
            if moving
            else theta + pi + rng.uniform(-0.38, 0.38)
        )
        speed = rng.uniform(0.69, 1.293) if moving else 0.0
        for j in range(int(rng.choice([1, 1, 2, 2, 2, 3, 3, 4]))):
            f = z - j * 0.871 * sin(az) + rng.normal(0, 0.271)
            d = x + j * 0.871 * cos(az) + rng.normal(0, 0.223)
            if f > 88 - abs(d) * 0.089 and -26.0 < d < 31.0:
                continue
            if (d / 98.662) ** 2 + (f / 83.561) ** 2 < 1:
                continue
            if any((d - p[0]) ** 2 + (f - p[2]) ** 2 < 0.64 for p in points):
                continue
            points.append(
                (
                    d,
                    0.021,
                    f,
                    az + rng.normal(0.0, 0.097 if speed else 0.47),
                    speed,
                    rng.uniform(0.906, 1.065),
                )
            )
    footfall(s, points)
