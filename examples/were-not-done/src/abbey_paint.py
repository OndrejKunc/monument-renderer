"""Original spray marks, pasted layers and three broad brush loads.

A generated pigment atlas, in metres of wall. No photographs, stored signs
or screen-space elements. Stone, cracks and chipped edges are shaded in 3D.
"""

from form import *
import cv2

# Horizontal from -23.4 to +10.2. The hand-painted central motif is unique
# within the camera's field. Deep recesses cycle through old tags only.
LO = -23.4
WIDE = 33.6
W = 8192
H = 2048
ink_black = "171925"
cream = "e0cea3"
# A few stencilled and slanted letters are embedded in the old paint layers.
# Coordinates advance from the baseline.
GLYPH = {
    "0": [
        [
            (0.14, 0),
            (0.0, 0.13),
            (0.0, 0.84),
            (0.17, 1),
            (0.62, 1),
            (0.8, 0.83),
            (0.8, 0.17),
            (0.63, 0),
            (0.14, 0),
        ]
    ],
    "1": [[(0.12, 0.76), (0.4, 1), (0.4, 0.0)], [(0.09, 0.0), (0.69, 0.0)]],
    "8": [
        [
            (0.17, 0.0),
            (0.0, 0.14),
            (0.0, 0.38),
            (0.21, 0.5),
            (0.58, 0.5),
            (0.8, 0.63),
            (0.8, 0.87),
            (0.64, 1),
            (0.15, 1),
            (0.0, 0.85),
            (0.0, 0.61),
            (0.21, 0.5),
            (0.58, 0.5),
            (0.8, 0.39),
            (0.8, 0.12),
            (0.63, 0.0),
            (0.17, 0.0),
        ]
    ],
    "9": [
        [
            (0.0, 0.07),
            (0.24, 0.0),
            (0.61, 0.0),
            (0.79, 0.18),
            (0.79, 0.81),
            (0.62, 1),
            (0.2, 1),
            (0.0, 0.79),
            (0.0, 0.59),
            (0.19, 0.42),
            (0.76, 0.42),
        ]
    ],
    "A": [[(0.0, 0.0), (0.363, 1), (0.469, 1), (0.819, 0.0)], [(0.179, 0.36), (0.686, 0.36)]],
    "B": [
        [(0.0, 0.0), (0.0, 1), (0.57, 1), (0.75, 0.82), (0.75, 0.67), (0.58, 0.52), (0.0, 0.52)],
        [(0.54, 0.52), (0.82, 0.358), (0.82, 0.139), (0.61, 0.0), (0.0, 0.0)],
    ],
    "E": [[(0.78, 1), (0.0, 1), (0.0, 0.0), (0.793, 0.0)], [(0.0, 0.519), (0.633, 0.519)]],
    "I": [[(0.0, 1), (0.773, 1)], [(0.383, 1), (0.383, 0.0)], [(0.0, 0.0), (0.773, 0.0)]],
    "L": [[(0.0, 1), (0.0, 0.0), (0.796, 0.0)]],
    "N": [[(0.0, 0.0), (0.0, 1), (0.783, 0.0), (0.783, 1)]],
    "O": [
        [
            (0.157, 0.0),
            (0.0, 0.178),
            (0.0, 0.849),
            (0.167, 1),
            (0.633, 1),
            (0.812, 0.839),
            (0.812, 0.16),
            (0.621, 0.0),
            (0.157, 0.0),
        ]
    ],
    "R": [
        [
            (0.0, 0.0),
            (0.0, 1),
            (0.591, 1),
            (0.767, 0.849),
            (0.767, 0.627),
            (0.596, 0.491),
            (0.0, 0.491),
        ],
        [(0.274, 0.493), (0.829, 0.0)],
    ],
    "S": [
        [
            (0.811, 0.887),
            (0.613, 1),
            (0.213, 1),
            (0.0, 0.833),
            (0.0, 0.644),
            (0.737, 0.367),
            (0.811, 0.191),
            (0.618, 0.0),
            (0.197, 0.0),
            (0.0, 0.117),
        ]
    ],
    "T": [[(0.0, 1), (0.818, 1)], [(0.41, 1), (0.41, 0.0)]],
    "W": [
        [(0.0, 1), (0.113, 0.0), (0.27, 0.0), (0.403, 0.729), (0.573, 0.0), (0.756, 0.0), (0.86, 1)]
    ],
    "Z": [[(0.0, 1), (0.844, 1), (0.0, 0.0), (0.839, 0.0)]],
}


def dye(code, opacity=1.0):
    return (*[int(code[i : i + 2], 16) for i in (0, 2, 4)], int(opacity * 255))


def xy(pts):
    p = v(pts)
    return np.int32(np.rint((p - [LO, 3.302]) * [W / WIDE, -H / 3.302]))


def poly(img, pts, c):
    cv2.fillPoly(img, [xy(pts)], c, cv2.LINE_AA)


def stroke(img, pts, c, thickness):
    cv2.polylines(img, [xy(pts)], False, c, max(1, int(thickness * W / WIDE)), cv2.LINE_AA)


def spot(img, p, r, c):
    xy0 = xy(p)
    cv2.ellipse(
        img,
        xy0,
        (max(1, int(r * W / WIDE)), max(1, int(r * H / 3.302))),
        0.0,
        0.0,
        360.0,
        c,
        -1,
        cv2.LINE_AA,
    )


def letters(img, x, y, h, s, text, c, rng, lean=0.19, line=0.07, tilt=0.0):
    for j, ch in enumerate(text):
        for path in GLYPH[ch]:
            q = v(path)
            a = q[:, 0] + j + lean * q[:, 1]
            stroke(img, np.c_[x + a * s * h, y + q[:, 1] * h + a * tilt], c, line * h)


def tag(img, x, y, size, c, rng, tilt=0.0):
    number = rng.integers(3, 8)
    base = rng.uniform(-0.041, 0.039) * size
    for j in range(number):
        n = rng.integers(4, 9)
        q = rng.uniform([-0.32, -0.17], [0.63, 1.061], (n, 2))
        if rng.random() < 0.691:
            q[0] = [0.0, 0.1]
            q[1] = [0.0, 1.0]
        a = q[:, 0] + 0.463 * j + q[:, 1] * 0.221
        stroke(
            img,
            np.c_[x + a * size, y + size * q[:, 1] + a * (base + tilt)],
            c,
            rng.uniform(0.016, 0.11) * size + 0.003,
        )
    w = size * number * 0.463
    stroke(
        img,
        [
            (x - 0.13 * size, y - 0.17 * size),
            (x + w * 1.1, y - 0.063 * size),
            (x + w * 0.64, y - 0.29 * size),
            (x + w * 0.71, y - 0.211 * size),
        ],
        c,
        size * 0.041 + 0.003,
    )


def peel(img, x, y, w, h, rng, letters0):
    # Torn poster under the spray. The torn edge follows the seam of a panel.
    p = []
    for a, b in [
        ((0.0, 0.0), (1.0, 0.0)),
        ((1.0, 0.0), (1.0, 1.0)),
        ((1.0, 1.0), (0.0, 1.0)),
        ((0.0, 1.0), (0.0, 0.0)),
    ]:
        for t in np.arange(21) / 21.0:
            loc = mix(v(a), v(b), t) + rng.normal(size=2) * 0.021
            p.append([x + w * loc[0] + 0.082 * h * loc[1], y + h * loc[1]])
    poly(img, p, dye("c1b69f", 0.811))
    tone = dye("171b2d", 0.889)
    letters(
        img,
        x + w * 0.14,
        y + h * 0.732,
        0.184 * h,
        0.74 * w / h / len(letters0) / 0.184,
        letters0,
        tone,
        rng,
        0.03,
        0.155,
    )
    for i in range(13):
        a, b = y + h * (0.07 + 0.042 * i), rng.uniform(0.677, 0.929)
        stroke(img, [(x + w * 0.117, a), (x + w * b, a + h * 0.007)], tone, h * 0.012)
    for i in range(9):
        j = rng.integers(80)
        poly(
            img,
            [p[j], p[j + 4], [x + w * rng.uniform(0.03, 0.91), y + h * rng.uniform(0.13, 0.88)]],
            dye("8b887c", 0.19),
        )


@lru_cache(None)
def layers():
    img = np.zeros((H, W, 4), dtype="uint8")
    rng = np.random.default_rng(1287619)
    old = [
        "bb3846",
        "20202a",
        "232125",
        "313156",
        "295e63",
        "bdac95",
        "883e39",
        "28345e",
        "b7884d",
        "888c51",
    ]
    for i in range(92):
        x = rng.uniform(LO, LO + WIDE)
        y = rng.uniform(0.37, 2.38)
        w, h = rng.uniform(0.41, 2.07), rng.uniform(0.33, 1.47)
        theta = np.arange(21) * tau / 21.0
        v0 = rng.uniform(0.651, 1.11, len(theta))
        p = np.c_[x + 0.57 * w * v0 * np.sin(theta), y + 0.47 * h * v0 * np.cos(theta)]
        poly(img, p, dye(rng.choice(old), rng.uniform(0.17, 0.47)))
    for i in range(227):
        tag(
            img,
            rng.uniform(LO, LO + WIDE),
            rng.uniform(0.237, 2.976),
            rng.uniform(0.099, 0.553),
            dye(rng.choice(old), rng.uniform(0.211, 0.762)),
            rng,
        )
    bright = ["34797b", "957253", "624a69", "34334f", "854446", "985e55", "365c79", "5b6d59"]
    rows = [
        (-23.3, "OST"),
        (-20.87, "WIR"),
        (-17.7, "1989"),
        (-13.69, "WEST"),
        (-9.83, "BERLIN"),
        (5.83, "WIR"),
    ]
    for j, (x, word) in enumerate(rows):
        h = rng.uniform(1.191, 1.741)
        y = rng.uniform(0.692, 0.927)
        s = 0.631 if len(word) < 5 else 0.538
        lean = 0.13 + 0.171 * cos(j * 2.7)
        up = 0.063 * sin(0.72 * j)
        for dx, dy, col, a, line in [
            (0.14, -0.121, "28222d", 0.887, 0.377),
            (0.0, 0.0, "ad9165", 0.933, 0.437),
            (0.0, 0.0, ink_black, 0.937, 0.383),
            (0.0, 0.0, bright[j], 0.891, 0.297),
            (-0.016, 0.031, "bda87c", 0.797, 0.039),
        ]:
            letters(img, x + dx, y + dy, h, s, word, dye(col, a), rng, lean, line, up)
    for x, y, w, h, text in [
        (-18.21, 0.89, 0.73, 1.248, "89"),
        (-12.72, 0.261, 0.643, 0.872, "OST"),
        (-6.929, 2.249, 0.91, 0.699, "WIR"),
        (-4.124, 1.146, 0.53, 0.638, "89"),
        (4.589, 0.851, 1.07, 1.2, "89"),
    ]:
        peel(img, x, y, w, h, rng, text)
    # Angular original marker tags and rain streaks over previous layers.
    for i in range(247):
        x = rng.uniform(LO, LO + WIDE)
        y = rng.uniform(0.271, 3.032)
        if abs(x) < 3.1 and rng.random() < 0.744:
            continue
        color = dye(
            rng.choice([cream, "20202a", "232125", "232125", "9e2838", "e8d9ae"]),
            rng.uniform(0.53, 0.891),
        )
        if 0.113 < x < 2.1 and y < 1.293:
            color = dye("3a444c", 0.47)
        tag(img, x, y, rng.uniform(0.079, 0.411), color, rng)
        if i % 2 == 0:
            end = y - rng.uniform(0.031, 0.379)
            stroke(img, [(x, y), (x + 0.003, end)], color, rng.uniform(0.004, 0.023))
            spot(img, (x + 0.003, end), 0.006, color)
    for x, y, r in [(-15.502, 2.24, 0.416), (-7.984, 0.899, 0.388), (7.13, 1.89, 0.479)]:
        hue = dye(cream, 0.817)
        a = np.linspace(0.0, tau, 139)
        p = np.c_[x + r * np.cos(a), y + r * np.sin(a)]
        stroke(img, p + rng.normal(size=p.shape) * 0.007, hue, 0.063)
        for q in (-0.641, 0.0, 0.641):
            stroke(img, [(x, y + r), (x, y), (x + r * sin(q), y - r * cos(q))], hue, 0.053)
    # A single broad German tricolour is painted over the earlier wall.
    # It crosses the movement joint at a shallow angle. Each colour has
    # a distinct run-out and dry-brush profile.
    for k, color in enumerate(["d29927", "ae2921", "1a1921"]):
        c0 = -5.374 + rng.uniform(-0.27, 0.39)
        c1 = 4.988 + rng.uniform(-0.437, 0.371)

        def height(t):
            return (
                1.621
                + 0.412 * (k - 1)
                + 0.167 * t
                + 0.119 * np.sin(1.487 * t + 0.27)
                + 0.031 * np.sin(3.627 * t)
            )

        p = np.linspace(c0, c1, 313)
        h = height(p)
        edge = rng.uniform(0.186, 0.251, len(p))
        edge *= 0.351 + 0.649 * np.clip(np.minimum(p - c0, c1 - p) * 3.21, 0.0, 1.0)
        poly(img, np.vstack([np.c_[p, h + edge], np.c_[p, h - edge][::-1]]), dye(color, 0.968))
        for j in range(188):
            offset = rng.uniform(-0.273, 0.281)
            x = rng.uniform(c0 - 0.091, c1 - 0.347)
            n = rng.integers(3, 9)
            xline = np.linspace(x, x + rng.uniform(0.147, 1.306), n)
            shade = dye(color, rng.uniform(0.357, 0.987))
            hline = height(xline) + offset + rng.normal(size=n) * 0.0077
            stroke(img, np.c_[xline, hline], shade, rng.uniform(0.003, 0.019))
        for j in range(93):
            x = rng.uniform(c0, c1)
            y = height(x) + rng.uniform(-0.264, 0.219)
            length = max(0.0, rng.normal(0.139, 0.099))
            shade = dye(color, rng.uniform(0.493, 0.991))
            stroke(img, [(x, y), (x + 0.002, y - length)], shade, rng.uniform(0.003, 0.017))
            spot(img, (x + 0.002, y - length), rng.uniform(0.004, 0.011), shade)
        for j in range(1522):
            x = rng.uniform(c0 - 0.181, c1 + 0.251)
            y = height(x) + rng.normal() * 0.219
            spot(img, (x, y), rng.uniform(0.002, 0.011), dye(color, rng.uniform(0.31, 0.941)))
    letters(
        img, -2.712, 1.881, 0.367, 0.571, "1989", dye("dfd2b1", 0.853), rng, -0.117, 0.12, 0.021
    )
    # The lower right signature is a single low, open brush line.
    stroke(
        img,
        [
            (2.09, 0.791),
            (2.441, 0.807),
            (2.527, 0.629),
            (2.916, 0.831),
            (2.551, 0.573),
            (2.714, 0.571),
            (2.97, 0.797),
            (2.889, 0.591),
            (3.047, 0.717),
        ],
        dye("201e28", 0.76),
        0.023,
    )
    return img


def pigment_and_contact(footprints):
    """Use the spare 688 columns beside the paint as a ground contact field.

    In west-side metres, 10 texels per metre. Store two scales so pooled
    water can still catch a highlight a short distance from each boot.
    """
    img = layers().copy()
    ground = np.zeros((544, 688, 4), "uint8")
    px = (footprints + v([34.4, 54.4])) * 10.0 - 0.5
    i, j = np.mgrid[-7:8, -7:8]
    dx = (px[:, 0, None, None].round().astype("i") + i).clip(0, 687)
    dy = (px[:, 1, None, None].round().astype("i") + j).clip(0, 543)
    a = dx - px[:, 0, None, None]
    b = dy - px[:, 1, None, None]
    close = 255.0 * np.exp(-0.513 * a * a - 0.197 * b * b)
    broad = 255.0 * np.exp(-0.059 * a * a - 0.054 * b * b)
    np.maximum.at(ground[:, :, 0], (dy, dx), close.astype("uint8"))
    np.maximum.at(ground[:, :, 1], (dy, dx), broad.astype("uint8"))
    img[:544, -688:] = ground
    return img
