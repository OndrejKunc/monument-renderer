"""Winter in the Tiergarten. Bodies, not billboard cutouts.

A local human frame faces -Z. Sleeves and skin share a pivot at each
shoulder. The hand at a pole uses a fixed, two-point grip. Variants are
joined by garment before instancing so folds and cuffs survive at scale.
"""

from collections import defaultdict
from scipy.interpolate import CubicSpline, PchipInterpolator
from abbey_detail import *
from seam_groom import cranium, scalp, edge

COATS = (
    "172932",
    "3c4148",
    "3e4442",
    "345061",
    "41332c",
    "574031",
    "5c533d",
    "55332b",
    "404741",
    "674735",
    "243348",
    "34353a",
    "455064",
    "455567",
    "482e2b",
    "162634",
    "4d463b",
    "3f3433",
    "634c36",
    "1a2433",
    "6d463b",
    "805644",
    "536058",
    "795d41",
    "57302e",
    "645848",
    "37323b",
    "424554",
    "516877",
    "353943",
    "4d5054",
    "646353",
)
WOOL = (
    "2d3442",
    "522e25",
    "46403c",
    "6f2924",
    "796343",
    "b5956f",
    "ab8867",
    "665635",
    "9a6a4f",
    "44403f",
    "553334",
    "4b5851",
    "293544",
    "342f2d",
    "6b6154",
    "4d4953",
)
SKIN = ("ca9376", "d69576", "c58964", "cba28e", "c69479", "ba815f", "d6a180", "c39178")
HAIR = (
    "251e1b",
    "3b2b21",
    "564233",
    "81664b",
    "784e37",
    "2f251c",
    "4b3624",
    "9a7a4e",
    "78685a",
    "35241f",
    "926644",
    "635442",
    "ab8557",
    "4b4239",
)
SEATS = ("153142", "21364a", "272936", "1e252a", "393632", "333b42", "283139", "22272d")


def lofted(rows, n, h=0, wear=0.0, seed=0.0):
    # Height, full semi-axes and optional centreline in Z. PCHIP preserves
    # a tight ribbed band at the hem without overshooting on a long coat.
    data = v(rows)
    y = data[:, 0]
    if h:
        t = np.linspace(0.0, 1.0, len(y))
        data = PchipInterpolator(t, data, axis=0)(np.linspace(0.0, 1.0, h))
    y, w, d, z = [q[:, None] for q in data.T]
    a = (np.arange(n) * tau / n)[None, :]
    x = np.sin(a)
    back = np.cos(a)
    shifts = np.sin(5.33 * a + 11.3 * y + seed) * 0.003
    shifts += 0.006 * np.sin(3.0 * a - 0.71 * y + seed) + 0.0023 * np.sin(
        11.0 * a + 19.0 * y + seed
    )
    t = 0.0074 * np.sin(3.0 * a + 2.67 * y + seed) + 0.0041 * np.sin(7.0 * a - 9.49 * y + seed)
    noise = wear * shifts * np.clip(w / 0.14, 0.0, 1.0)
    return surface((w + noise) * x, y + wear * t, z + (d + noise) * back, closed=True)


def helmet_hair(parts, lod, m, look):
    # The head form also supports hair, from a cropped cut to the full bob.
    n = (7, 11, 21)[lod]
    a = (np.arange(n) * tau / n)[None, :]
    b = np.linspace(0.002, 2.978, (5, 8, 13)[lod])[:, None]
    w, d, z = np.moveaxis(cranium()(b), -1, 0)
    head = surface(w * np.sin(a), 0.14 * np.cos(b), z + d * np.cos(a), closed=True, flip=True)
    parts("skin", head, m)
    if lod:
        for i in (-1, 1):
            parts(
                "skin",
                ball(n // 2, 4),
                m @ T(0.086 * i, -0.013, -0.009) @ Y(0.147 * i) @ S(0.012, 0.034, 0.021),
            )
        parts("skin", ball(n // 2, 4), m @ T(y=-0.027, z=-0.104) @ S(0.017, 0.027, 0.02))
    if look in (0, 1, 2):
        peak = (0.0, 0.021, 0.047)[look]
        caprows = [
            (-0.027, 0.091, 0.109, 0.006),
            (-0.007, 0.102, 0.119, 0.007),
            (0.046, 0.101, 0.117, 0.011),
            (0.072, 0.096, 0.107, 0.015),
            (0.121, 0.079, 0.086, 0.02 + peak * 0.53),
            (0.151 + peak * 0.441, 0.047, 0.051, 0.021 + peak),
            (0.163 + peak * 0.611, 0.002, 0.003, 0.022 + peak),
        ]
        if lod == 0:
            caprows = caprows[::2]
        cap = lofted(caprows, n, (0, 0, 13)[lod], 0.113, look)
        q = m @ X(0.261 + peak)
        parts("hat", cap, q)
        if lod:
            brim = lofted(
                [
                    (-0.028, 0.097, 0.117, 0.006),
                    (-0.026, 0.108, 0.122, 0.007),
                    (-0.017, 0.108, 0.124, 0.007),
                    (0.024, 0.107, 0.121, 0.008),
                    (0.031, 0.101, 0.119, 0.008),
                ],
                n,
            )
            parts("edge", brim, q)
            if look == 1:
                parts("scarf", rim(0.16, 14, 4), q @ T(0.0, 0.154, 0.034) @ S(0.041, 0.045, 0.045))
                parts("hat", ball(8, 4), q @ T(0.0, 0.188, 0.041) @ S(0.035, 0.035, 0.04))
        return
    bob = look in (4, 6)
    b = np.linspace(0.002, 1.0, (5, 8, 13)[lod])[:, None]
    beta = b * edge(a)
    dome = scalp(a, beta, 0.003 + 0.011 * bob)
    x, y, z = dome.transpose(2, 0, 1)
    if bob:
        w = (
            (0.683 + 0.317 * np.sin(7.0 * a + 0.4))
            * b**4
            * np.clip(np.cos(a) * 1.76 + 0.484, 0.0, 1.0)
        )
        y = y - w * (0.221 if look == 6 else 0.147)
        z = z + 0.021 * w
        x = x + 0.011 * w * np.sin(a)
    ruffle = (0.004 * np.cos(9.0 * a + 1.57 * b + look) + 0.0023 * np.sin(17.0 * a + 6.0 * b)) * (
        1.0 - np.exp(-7.0 * b)
    )
    x += ruffle * np.sin(a)
    z += ruffle * np.cos(a)
    y += 0.011 * b * b * np.sin(6.7 * a + look) + 0.0027 * np.sin(a * 7.0 + b * 4.0) * b
    parts("hair", surface(x, y, z, closed=True, flip=True), m)
    if lod == 2:
        # Comb loose locks toward the nape. One ring of overlapping tips
        # keeps a textured silhouette without a separate hair simulation.
        for j in range(19):
            t = (j - 9) * 0.171 + 0.033 * sin(j * 1.871)
            u = np.linspace(0.0, 1.0, 8)
            ang = (
                t
                + 0.171 * np.sin(u * 4.371 + j * 0.17 + look)
                + 0.081 * np.sin(5.31 * u + 2.771 * j)
            )
            line = scalp(ang, (0.137 + 0.839 * u) * edge(ang), 0.0041 + bob * 0.009)
            if bob:
                line[:, 1] -= u**3 * (0.127 + 0.061 * (look == 6)) * (0.787 + 0.31 * sin(j * 1.718))
                line[:, 2] += 0.017 * u**3
            line[:, 1] += 0.011 * np.sin(3.1 * u + 0.731 * j)
            parts("hair", ribbon(line, 0.0081 * np.sin(0.131 + 2.94 * u), 5), m)


def torso(parts, lod, seed):
    longcoat = seed % 5 in (1, 4)
    fleece = seed % 7 in (2, 6)
    hem = 0.741 if longcoat else 0.92
    n = (8, 13, 22)[lod]
    rows = [
        (hem, 0.193, 0.14, 0.006),
        (hem + 0.021, 0.211, 0.149, 0.006),
        (hem + 0.071, 0.207, 0.147, 0.009),
        (hem + 0.107, 0.219, 0.164, 0.013),
        (1.113, 0.202, 0.149, 0.014),
        (1.277, 0.224, 0.16, 0.006),
        (1.387, 0.246, 0.151, 0.001),
        (1.441, 0.232, 0.131, -0.011),
        (1.493, 0.161, 0.112, -0.011),
        (1.53, 0.081, 0.073, -0.019),
    ]
    if not lod:
        rows = rows[::2] + rows[-1:]
    body = lofted(rows, n, (0, 14, 33)[lod], 0.817 if lod else 0.0, seed * 0.679)
    # Volume around the blades and a slightly firmer waist. Four shallow
    # diagonals mark compression under the raised arms.
    if lod:
        p = body.data[:, :3]
        x, h, z = p.T
        w = np.exp(-(((h - 1.183) / 0.24) ** 2))
        f = 0.293 * np.sin(h * 111.0 + 17.3 * x + seed) + np.sin(h * 71.0 - 15.3 * x + seed * 0.712)
        p[:, 2] += 0.0073 * w * np.sign(z) * f + 0.0113 * np.exp(-(((h - 1.417) / 0.073) ** 2)) * (
            z > 0.0
        )
        body.data[:, 3:6] = normals(p, body.indices)
    parts("coat", body)
    neck = lofted(
        [
            (1.421, 0.079, 0.077, -0.016),
            (1.514, 0.067, 0.067, -0.024),
            (1.59, 0.069, 0.073, -0.027),
            (1.633, 0.053, 0.061, -0.027),
        ],
        n,
    )
    parts("skin", neck)
    if lod:
        collar = lofted(
            [
                (1.423, 0.111, 0.117, 0.006),
                (1.461, 0.121, 0.113, 0.002),
                (1.517, 0.123, 0.119, 0.001),
                (1.546, 0.117, 0.114, -0.004),
                (1.553, 0.103, 0.101, -0.008),
                (1.538, 0.074, 0.073, -0.01),
            ],
            n,
            0,
            0.68,
            seed,
        )
        parts("edge", collar, T(y=1.473) @ X(-0.214) @ T(y=-1.473))
    if fleece or seed % 3 == 0:
        wrap = lofted(
            [
                (1.417, 0.137, 0.129, 0.001),
                (1.448, 0.153, 0.144, 0.001),
                (1.512, 0.134, 0.137, -0.006),
                (1.546, 0.123, 0.126, -0.007),
                (1.553, 0.094, 0.091, -0.011),
            ],
            n,
            0,
            0.93,
            seed,
        )
        parts("scarf", wrap, T(y=1.471) @ Z(0.13 * cos(seed * 1.37)) @ T(y=-1.471))
        if lod == 2:
            side = 1 if seed % 2 else -1
            ribbonline = np.linspace(0.0, 1.0, 20)[:, None]
            across = np.linspace(-1.0, 1.0, 7)[None, :]
            x = side * (
                0.056 + 0.067 * ribbonline + 0.027 * np.sin(ribbonline * 5.31) + 0.046 * across
            )
            z = (
                0.123
                + 0.076 * np.sin(2.237 * ribbonline)
                + 0.046 * np.sin(4.217 * ribbonline)
                + 0.009 * np.sin(4.0 * across)
            )
            y = 1.496 - 0.37 * ribbonline + 0.018 * np.sin(2.0 * across) * ribbonline
            tail = surface(x, y, z)
            parts("scarf", tail)
            for i in range(7):
                start = tail.data[-7 + i, :3]
                parts(
                    "edge",
                    ribbon(
                        [start, start + v([0.0, -0.041 - 0.011 * sin(i * 1.77), 0.004])], 0.0042, 4
                    ),
                )
    if lod == 2:
        yoke = np.linspace(-0.181, 0.181, 17)
        z = 0.173 * np.sqrt(np.maximum(0.001, 1.0 - (yoke / 0.243) ** 2))
        edge = np.c_[yoke, 1.361 + 0.234 * np.abs(yoke), z + 0.003]
        parts("edge", ribbon(edge, 0.0047, 5))
        if not longcoat:
            welt = lofted(
                [
                    (hem - 0.011, 0.188, 0.137, 0.006),
                    (hem, 0.196, 0.146, 0.011),
                    (hem + 0.036, 0.211, 0.153, 0.007),
                    (hem + 0.048, 0.214, 0.151, 0.008),
                ],
                n,
                0,
                0.557,
                seed,
            )
            parts("edge", welt)
    # Independent weight-bearing legs, offset knees and boots on the wet road.
    for sign in (-1, 1):
        reach = sin(seed * 2.4113 + sign) * 0.114
        hip = v([0.089 * sign, 0.994, 0.0])
        foot = v([0.11 * sign, 0.091, reach])
        pts = [
            hip,
            mix(hip, foot, 0.27),
            mix(hip, foot, 0.51) + v([0.0, 0.0, -0.043]),
            mix(hip, foot, 0.63) + v([0.0, 0.0, -0.027]),
            mix(hip, foot, 0.941),
            foot,
        ]
        if not lod:
            pts = pts[::2] + pts[-1:]
        width = np.interp(
            np.linspace(0.0, 1.0, len(pts)), [0.0, 0.433, 0.701, 1.0], [0.111, 0.089, 0.084, 0.073]
        )
        parts("jeans", ribbon(pts, width, (5, 7, 10)[lod]))
        if lod:
            parts("edge", ball(8, 4), T(foot) @ T(0.0, -0.021, -0.054) @ S(0.079, 0.067, 0.154))


LOWER = v((0.061, 1.161, -0.343))
UPPER = v((0.153, 1.63, -0.389))
POST_AXIS = unit(UPPER - LOWER)
POSES = (
    (1, 2),
    (2, 0),
    (0, 1),
    (3, 1),
    (4, 2),
    (0, 0),
    (0, 3),
    (1, 4),
    (1, 1),
    (2, 1),
    (2, 2),
    (1, 0),
    (3, 0),
    (0, 4),
    (4, 1),
    (1, 3),
    (0, 0),
    (2, 3),
)

# A separate repertoire for the breach, independent of the spectator
# models used by the Paris and stadium cameras. The first six gestures
# are shared. Extra gestures also index the shoulder rig in grenz_geo.
HIGH, CLAP, PUMP, CHEST, JOIN, SHOULDER, WAIST, CALL = range(6, 14)
OVATION = (
    (0, 4),
    (HIGH, HIGH),
    (2, 0),
    (PUMP, 1),
    (0, PUMP),
    (CLAP, CLAP),
    (1, CHEST),
    (0, 3),
    (2, 1),
    (HIGH, HIGH),
    (CHEST, 0),
    (PUMP, 4),
    (0, 1),
    (4, CHEST),
    (CLAP, CLAP),
    (CALL, CALL),
    (0, 2),
    (1, 0),
    (3, 0),
    (2, PUMP),
    (0, CHEST),
    (CLAP, CLAP),
    (PUMP, 0),
    (0, 4),
    (HIGH, HIGH),
    (4, 1),
    (0, PUMP),
    (CHEST, 1),
    (1, 0),
    (0, 2),
    (4, 0),
)


def embrace(sign, kind):
    # Upper and lower contacts in a two-person frame. For JOIN the two
    # sleeves crest 35 mm short of the shared centre. For the embrace,
    # one sleeve lies on the collar and the other follows the lower back.
    elbow, wrist = {
        HIGH: ((0.239, 1.713, -0.113), (0.062, 1.917, -0.123)),
        CLAP: ((0.219, 1.242, -0.209), (0.062, 1.383, -0.367)),
        PUMP: ((0.241, 1.557, -0.207), (0.217, 1.837, -0.189)),
        CHEST: ((0.243, 1.144, -0.091), (0.127, 1.306, -0.257)),
        JOIN: ((0.247, 1.691, 0.016), (0.302, 1.951, -0.053)),
        SHOULDER: ((0.422, 1.528, 0.163), (0.673, 1.524, 0.092)),
        WAIST: ((0.363, 1.205, 0.184), (0.602, 1.163, 0.199)),
        CALL: ((0.311, 1.362, -0.213), (0.167, 1.557, -0.153)),
    }[kind]
    fold = v([sign, 1.0, 1.0])
    return v([sign * 0.179, 1.416, 0.0]), fold * v(elbow), fold * v(wrist)


def armature(seed, sign, kind, close=False):
    if kind >= HIGH:
        return embrace(sign, kind)
    shoulder = v([sign * 0.179, 1.408, 0.0])
    if kind == 5:
        grip = UPPER if sign > 0 else LOWER
        elbow = v([0.363, 1.451, -0.259] if sign > 0 else [-0.217, 1.121, -0.161])
        wrist = grip - unit(grip - elbow) * 0.077
        return shoulder, elbow, wrist
    shoulder += v([0.0, 0.021 if kind else -0.017, 0.0])
    bend = sin(1.727 * seed + sign * 0.611)
    sweep = cos(1.441 * seed + sign * 0.861)
    if kind == 0:
        elbow = v([0.256, 1.116, 0.038])
        wrist = v([0.239, 0.921, -0.167])
    elif kind == 1:
        elbow = v([0.293, 1.709, 0.037])
        wrist = v([0.317, 1.973, -0.037])
    elif kind == 2:
        elbow = v([0.373, 1.657, 0.011])
        wrist = v([0.396, 1.911, -0.061])
    elif kind == 3:
        elbow = v([0.329, 1.635, -0.167])
        wrist = v([0.216, 1.864, -0.249])
    else:
        elbow = v([0.396, 1.591, 0.033])
        wrist = v([0.287, 1.831, -0.054])
    elbow += v([0.029 * bend, 0.041 * sweep, 0.047 * bend])
    wrist += v([0.071 * bend, 0.037 * sweep, 0.074 * bend])
    if close and kind:
        # Tuck the elbow in the standing crowd. Preserve the wrist's
        # larger range of motion and the original seated proportions.
        elbow[0] = 0.232 + 0.323 * (elbow[0] - 0.23)
        wrist[0] = 0.239 + 0.671 * (wrist[0] - 0.24)
    fold = v([sign, 1.0, 1.0])
    return shoulder, fold * elbow, fold * wrist


def applause(parts, lod, palm, side, kind, color):
    # Unlike a fist, a clapping palm is almost parallel to the sagittal
    # plane. Thumb, finger pads and palm return to the same contact plane.
    palm = palm @ T(-0.025 * side, 0.0, 0.0) @ X(-0.611 if kind == CLAP else -0.106)
    if not lod:
        parts(color, ball(5, 3), palm @ T(y=0.076) @ S(0.037, 0.081, 0.052), side)
        return
    parts(color, ball(9, 6), palm @ T(y=0.059) @ S(0.036, 0.073, 0.052), side)
    for j in range(4):
        z = side * (j - 1.5) * 0.021
        h = (0.149, 0.171, 0.179, 0.165)[j]
        f = [
            (0.0, 0.081, z),
            (-0.012 * side, 0.116, z * 1.03),
            (-0.022 * side, h - 0.026, z * 1.08),
            (-0.025 * side, h, z * 1.11),
        ]
        parts(color, ribbon(f, [0.015, 0.014, 0.012, 0.01], 5), palm, side)
    thumb = [
        (0.0, 0.037, 0.026 * side),
        (-0.012 * side, 0.057, 0.051 * side),
        (-0.023 * side, 0.076, 0.067 * side),
        (-0.025 * side, 0.103, 0.071 * side),
    ]
    parts(color, ribbon(thumb, [0.022, 0.02, 0.016, 0.012], 5), palm, side)


def rest_hand(parts, wrist, side, kind, color):
    # Fingers drape over the other coat. Fit the palm to the slope of the
    # deltoid above, or point the fingers around the curve of the waist.
    high = kind == SHOULDER
    along = unit(v([0.81, -0.29, -0.51] if high else [-0.97, -0.11, -0.36]))
    across = unit(np.cross(along, v([0.17, 1.0, 0.0] if high else [0.0, 0.0, 1.0])))
    normal = np.cross(across, along)
    palm = T(wrist)
    palm[:3, :3] = np.column_stack([across, along, normal])
    parts(color, ball(11, 7), palm @ T(y=0.049) @ S(0.047, 0.071, 0.029), side)
    for j in range(4):
        x = (j - 1.5) * 0.021
        h = (0.148, 0.174, 0.17, 0.148)[j]
        f = [
            (x, 0.071, 0.003),
            (x * 1.04, 0.101, -0.004),
            (x * 1.11, h - 0.034, -0.017),
            (x * 1.18, h - 0.008, -0.041 if high else -0.03),
        ]
        parts(color, ribbon(f, [0.015, 0.014, 0.012, 0.009], 5), palm, side)
    f = [
        (0.031, 0.023, 0.0),
        (0.049, 0.047, -0.009),
        (0.067, 0.071, -0.016),
        (0.073, 0.094, -0.028),
    ]
    parts(color, ribbon(f, [0.024, 0.019, 0.016, 0.012], 6), palm, side)


def armrest(parts, lod, seed, side, kind, close=False):
    root, elbow, wrist = armature(seed, side, kind, close)
    # Pad the deltoid and draw the cloth from armpit to raised elbow. Rings
    # concentrate where compression creates a stack of visible short creases.
    pos = v(
        [
            root,
            mix(root, elbow, 0.194),
            mix(root, elbow, 0.607),
            mix(root, elbow, 0.936),
            elbow,
            mix(elbow, wrist, 0.117),
            mix(elbow, wrist, 0.443),
            mix(elbow, wrist, 0.816),
            wrist,
        ]
    )
    seg = (6, 11, 26)[lod]
    k = v([0.0, 0.096, 0.313, 0.464, 0.496, 0.563, 0.729, 0.897, 1.0])
    u = np.linspace(0.0, 1.0, seg)
    path = CubicSpline(k, pos, axis=0)(u)
    thick = np.interp(u, k, [0.114, 0.112, 0.103, 0.096, 0.092, 0.098, 0.091, 0.077, 0.061])
    n = (5, 8, 15)[lod]
    # The upper end is a rounded shoulder cap, not an open cut across
    # a cylinder. Its apex sits just inside the coat, pinned at the socket.
    shoulder = unit(path[1] - path[0])
    cap = np.linspace(-pi * 0.496, -0.233, (2, 3, 5)[lod])
    start = path[0] + np.outer(0.107 * np.sin(cap), shoulder)
    path = np.vstack([start, path])
    thick = np.r_[0.114 * np.cos(cap), thick]
    u = np.r_[np.zeros(len(cap)), u]
    seg = len(u)
    tube = ribbon(path, thick, n)
    phase = seed * 0.761 + side
    if lod:
        base = tube.data[:, :3].reshape(seg, n, 3)
        normal = tube.data[:, 3:6].reshape(seg, n, 3)
        a = np.arange(n) * tau / n
        t = u[:, None] + 0.041 * np.sin(2.0 * a + phase) + 0.013 * np.sin(5.713 * a)
        bend = np.exp(-(((t - 0.521) / 0.133) ** 2))
        lower = np.exp(-(((t - 0.852) / 0.124) ** 2))
        waves = (0.0037 + 0.0057 * bend + 0.0034 * lower) * np.sin(
            73.117 * t + 0.71 * np.sin(3.0 * a + phase)
        )
        folds = 0.0037 * np.sin(a * 4.0 + u[:, None] * 13.17 + phase) + 0.0041 * np.sin(
            2.0 * a + phase
        )
        amplitude = np.clip(thick / 0.097, 0.0, 1.0)[:, None]
        base += normal * ((waves + folds) * amplitude)[:, :, None]
        tube.data[:, 3:6] = normals(tube.data[:, :3], tube.indices)
    weights = side * np.repeat(np.clip((u - 0.021) * 4.19, 0.0, 1.0), n)
    parts("coat", tube, I, weights)
    if lod:
        cuff = ribbon(
            [
                mix(elbow, wrist, 0.789),
                mix(elbow, wrist, 0.86),
                wrist,
                wrist + unit(wrist - elbow) * 0.017,
            ],
            [0.077, 0.078, 0.062, 0.047],
            n,
        )
        parts("edge", cuff, I, side)
        if lod == 2:
            seam = tube.data[:, :3].reshape(seg, n, 3)[:, 4]
            parts(
                "edge",
                ribbon(seam, 0.0031, 5),
                I,
                side * np.repeat(np.clip((u - 0.021) * 4.19, 0.0, 1.0), 5),
            )
    # A small clenched glove, a victory sign or an open waving palm.
    fwd = unit(wrist - elbow)
    x = unit(np.cross(fwd, v([0.0, 0.0, 1.0])))
    palm = T(wrist)
    palm[:3, :3] = np.column_stack([x, fwd, np.cross(x, fwd)])
    color = "edge" if seed % 4 == 0 and kind != 2 else "skin"
    if kind in (HIGH, CLAP):
        applause(parts, lod, T(wrist), side, kind, color)
        return
    if kind in (SHOULDER, WAIST):
        rest_hand(parts, wrist, side, kind, color)
        return
    if kind == JOIN:
        # A clasp with one set of knuckles in front of the other.
        palm = T(0.306 * side, 1.946, -0.051 + side * 0.023) @ Z(-0.59 * side) @ X(-0.126)
    else:
        palm = palm @ Y(0.433 * side + 0.317 * sin(phase))
    if lod == 0:
        parts(color, ball(5, 3), palm @ T(y=0.076) @ S(0.059, 0.081, 0.048), side)
        return
    parts(
        color, ball((0, 6, 9)[lod], (0, 4, 6)[lod]), palm @ T(y=0.064) @ S(0.051, 0.073, 0.04), side
    )
    if kind == 5:
        parts(color, ball(10, 6), T(UPPER if side > 0 else LOWER) @ S(0.057, 0.062, 0.047), side)
    for i in range(4):
        length = (0.071, 0.084, 0.079, 0.063)[i]
        spread = (0.019, 0.044, 0.019, -0.017)[i]
        x = (i - 1.5) * 0.0219
        if kind == 2 and i in (0, 1):
            end = v([x + (-0.023 if i == 0 else 0.024), 0.108 + length, -0.011])
        elif kind == 4:
            end = v([x + 0.449 * spread, 0.09 + length, -0.016])
        else:
            end = v([x, 0.091 + (3 - i) * 0.003, -0.044])
        if lod == 1 and kind not in (2, 4):
            break
        finger = v(
            [[x, 0.077, 0.019], [x, 0.111, 0.011], mix(v([x, 0.127, 0.013]), end, 0.364), end]
        )
        parts(color, ribbon(finger, [0.014, 0.013, 0.012, 0.009], 5), palm, side)
    thumb = v(
        [
            [-0.036 * side, 0.039, 0.0],
            [-0.053 * side, 0.067, -0.011],
            [-0.044 * side, 0.091, -0.031],
            [-0.021 * side, 0.108, -0.043],
        ]
    )
    parts(color, ribbon(thumb, [0.023, 0.022, 0.017, 0.011], 6), palm, side)


@lru_cache(None)
def walker(lod, seed, bearer=False, gestures=None):
    sections = defaultdict(list)
    motion = 0

    def parts(role, shape, m=I, arm=0.0):
        group = shape.place(m) if m is not I else shape
        group.data[:, 6] = arm
        group.data[:, 7] = motion
        sections[role].append(group)

    torso(parts, lod, seed)
    face = (
        T(0.0, 1.642, -0.033) @ Y(0.283 * sin(seed * 1.771)) @ X(0.063 + 0.071 * cos(seed * 1.239))
    )
    if gestures is not None:
        motion = 14
        if gestures[0] == CALL:
            face = T(0.0, 1.642, -0.033) @ X(0.061)
        if SHOULDER in gestures:
            face = T(0.0, 1.642, -0.033) @ Y(-0.451) @ X(0.07)
        if WAIST in gestures:
            face = T(0.0, 1.642, -0.033) @ Y(0.341) @ X(0.11)
    helmet_hair(parts, lod, face, seed % 8)
    gesture = gestures or ((5, 5) if bearer else POSES[seed % len(POSES)])
    for j, k in enumerate(gesture):
        motion = k if gestures else 0
        armrest(parts, lod, seed, 2 * j - 1, k, gestures is not None)
    return {role: join(*shapes) for role, shapes in sections.items()}


def clothe(role, rgba, phase, bearer):
    n = len(phase)
    picks = dict(
        coat=(0, 177, 0.691),
        hat=(1, 177, 0.811),
        scarf=(2, 177, 0.756),
        edge=(3, 177, 0.62),
        skin=(4, 178, 0.48),
        hair=(5, 178, 0.648),
        jeans=(6, 177, 0.712),
    )
    index, tag, rough = picks[role]
    a = np.tile(v(mat("354131", 0.017, rough, 0.0, 0.017, tag)), (n, 1))
    a[:, :3] = rgba[:, index]
    a[:, 8] = phase
    a[:, 9] = 0 if bearer else 1.0
    a[:, 10] = float(index)
    return a


@lru_cache(None)
def dyes(styles):
    return v([mat(col)[:3] for col in styles])


def dress_group(s, lod, seed, frames, rng, bearer=False, gestures=None):
    n = len(frames)

    def sample(styles):
        return dyes(styles)[rng.integers(len(styles), size=n)]

    body = sample(COATS)
    cloth = sample(WOOL)
    seam = body * np.array([[0.734, 0.772, 0.794]])
    rgba = np.stack(
        [body, cloth, sample(WOOL), seam, sample(SKIN), sample(HAIR), sample(SEATS)], axis=1
    )
    rgba *= rng.uniform(0.816, 1.183, (n, 1, 1))
    phase = rng.uniform(0.0, 23.0, n)
    pair = 0.0
    if gestures is not None:
        if JOIN in gestures:
            pair = -1.0 if gestures[1] == JOIN else 1.0
        if SHOULDER in gestures:
            pair = -2.0
        if WAIST in gestures:
            pair = 2.0
        # Shared yaw is a deterministic clock common to both partners.
        if pair:
            phase = 11.391 + 7.328 * np.arctan2(frames[:, 0, 2], frames[:, 2, 2])
    for role, mesh in walker(lod, seed, bearer, gestures).items():
        fabric = clothe(role, rgba, phase, bearer)
        fabric[:, 11] = pair
        s.add(mesh, frames, fabric)


@lru_cache(None)
def fly():
    y, x = np.mgrid[0.0:1.0:37j, 0.0:1.0:73j]
    return surface(x * 1.667, y - 0.5, 0.0 * x, uv=np.stack([x, y], axis=-1))


# Position, pole height, hoist and bearing of the bearer, in metres/radians.
COLOURS = (
    (-8.149, -18.611, 4.117, 1.281, 0.119),
    (3.291, -20.777, 4.659, 1.317, -0.257),
    (-5.621, -24.709, 4.817, 1.476, -0.397),
    (1.139, -28.231, 3.737, 0.981, 0.391),
    (-15.171, -29.343, 3.667, 0.961, -0.464),
    (13.841, -33.561, 4.253, 1.227, 0.179),
)


def colours(s, rng):
    # The wooden staff runs through both hands. The two leather ties around
    # the sleeve, head stop and ferrule share the flag's local hoist axis.
    for i, (x, z, height, hoist, yaw) in enumerate(COLOURS):
        phase = i * 2.741 - 1.621
        reverse = 1.0 if i in (0, 2, 5) else -1.0
        m = T(x, 0.0, z) @ Y(yaw)

        def sway(c, base=m, phase=phase):
            motion = sin(phase + 2.931 * c.t) + 0.393 * sin(3.21 * phase + 4.137 * c.t)
            return base @ Z(0.026 * motion) @ X(0.0113 * cos(phase + 2.327 * c.t))

        parent = s.group(sway, 0)
        s.under(parent)
        frame = S(reverse, 1.0, 1.0)
        dress_group(s, 2, 2 * i + 1, v([frame]), rng, True)
        x_axis = unit(np.cross(POST_AXIS, v([0.0, 0.0, 1.0])))
        hoisted = LOWER + POST_AXIS * ((height - LOWER[1]) / POST_AXIS[1])
        pole = T(hoisted)
        pole[:3, :3] = np.column_stack([x_axis, POST_AXIS, np.cross(x_axis, POST_AXIS)])
        pole = frame @ pole @ S(reverse, 1.0, 1.0)
        wood = mat("50361e", 0.047, 0.614, 0.0, 0.167)
        rods(s, pole, [0.0, -(height - 0.571), 0.0], [0.0, 0.114, 0.0], 0.027, wood, 12)
        rods(s, pole, [0.0, 0.0, 0.0], [0.0, 0.121, 0.0], 0.03, leadwork, 11)
        s.add(ball(11, 6), pole @ T(y=0.117) @ S(0.043, 0.047, 0.043), tarnish)
        staff = pole @ Y(-0.318 - yaw * 0.687 + 0.13 * sin(1.37 * i))
        cloth = staff @ T(0.027, -hoist * 0.5, 0.0) @ S(hoist)
        s.add(fly(), cloth, mat("b35b26", 0.0, 0.76, 0.0, 0.0, 179, 0.0, phase))
        for y in (-0.039, -hoist + 0.036, -hoist * 0.5):
            s.add(drum(10, 0.071), staff @ T(y=y) @ S(0.032, 0.073, 0.032), whisper)
            dress(s, staff, (0.029, y, 0.0), (0.03, 0.047, 0.017), tarnish, 0.011)
        s.under(0)


# Block the few figures carrying the moving close-up explicitly. Each
# mark is a (row, column) in the seeded crowd, never a camera-space slot.
# Shared local X is the contact between partners, also used by the rig.
COMPANIONS = (
    (4, 4, 3.519, -16.93, 0.171, 0.983, 0.95, (3, SHOULDER), (WAIST, 4)),
    (7, 2, 1.429, -19.266, -0.216, 1.028, 0.989, (0, JOIN), (JOIN, PUMP)),
    (9, -5, -3.527, -20.777, -0.247, 1.051, 1.014, (2, SHOULDER), (WAIST, 0)),
)


def pairs():
    marks = {}
    for row, col, x, z, yaw, h, w, left, right in COMPANIONS:
        group = T(x, 0.0, z) @ Y(yaw) @ S(w, h, w)
        half = 0.366 if JOIN in left else 0.282
        marks[row, col] = group @ T(x=-half), left
        marks[row, col + 1] = group @ T(x=half), right
    return marks


# Give each visible edge of the opening a different height, direction,
# and arm silhouette. In the distance the same options are instanced.
LEADS = {
    (1, -9): (0, PUMP),
    (1, 7): (HIGH, HIGH),
    (2, -9): (2, 0),
    (2, 7): (PUMP, CHEST),
    (3, -9): (0, 4),
    (3, -8): (CLAP, CLAP),
    (3, 7): (0, 1),
    (4, -8): (HIGH, HIGH),
    (5, -7): (0, 4),
    (5, 3): (CALL, CALL),
    (5, 6): (2, CHEST),
    (6, -7): (CHEST, 0),
    (6, 3): (2, 0),
    (7, -6): (1, 3),
    (8, -6): (0, PUMP),
    (8, 2): (CHEST, 0),
    (9, 2): (1, 0),
    (10, 0): (2, 0),
    (10, 7): (2, 0),
    (11, -3): (0, 4),
    (11, 4): (CHEST, PUMP),
    (12, -9): (2, 0),
    (12, 0): (HIGH, HIGH),
    (13, -3): (1, CHEST),
    (13, -1): (CLAP, CLAP),
    (13, 2): (1, PUMP),
    (13, 4): (4, PUMP),
    (15, -2): (0, PUMP),
}


def gathering(s):
    # An irregular opening in the front ranks leaves a wet, reflecting
    # approach. Stagger the back rows so faces and raised hands read at
    # different heights against the daylight coming through the colonnade.
    rng = np.random.default_rng(190111)
    reserves = v(COLOURS)[:, :2]
    models = defaultdict(list)
    contacts = []
    partners = pairs()
    for row in range(41):
        d = 13.77 + 0.783 * row
        half = min(32.117, 2.617 + 0.687 * d)
        shift = rng.uniform(-0.347, 0.329)
        for col in range(-int(half / 0.719), 1 + int(half / 0.719)):
            x = col * 0.719 + shift + rng.uniform(-0.096, 0.096)
            z = -d + rng.uniform(-0.183, 0.181)
            center = -0.653 + 0.031 * z + sin(row * 0.691) * 0.37
            gap = 6.01 * max(0.0, (26.136 + z) / 12.1) ** 1.511
            gap += rng.uniform(-0.391, 0.561)
            if abs(x - center) < gap:
                continue
            if np.min(np.linalg.norm(reserves - v([x, z]), axis=1)) < 0.681:
                continue
            if rng.random() < (0.081 if row < 13 else 0.056):
                continue
            height = rng.uniform(0.883, 1.103) if row < 15 else rng.uniform(0.917, 1.093)
            width = rng.uniform(0.91, 1.09)
            angle = rng.normal() * 0.211 + 0.03 * x
            # Keep the open corridor irregular while reserving enough
            # clearance on either side for elbows and winter sleeves.
            if row < 15:
                x = 0.6 * x + 0.4 * (col * 0.719 + shift)
                width *= 0.958
                angle *= 0.813
            # The raised cuff on the right of the aisle clears the elbow
            # of the applauding neighbour as the hands come together.
            if (row, col) == (9, 7):
                angle = -0.119
            pos = T(x, 0.0, z) @ Y(angle) @ S(width, height, width)
            lod = 2 if z > -19.331 and abs(x) < 13.7 else 1 if z > -29.73 and abs(x) < 19.63 else 0
            variant = int(rng.integers(18 if lod == 0 else 31))
            gesture = LEADS.get((row, col), OVATION[variant])
            if (row, col) in partners:
                pos, gesture = partners[row, col]
                lod = 2
            models[lod, variant, gesture].append(pos)
            for sign in (-1, 1):
                reach = sin(variant * 2.4113 + sign) * 0.114
                contacts.append((pos @ v([0.11 * sign, 0.0, reach - 0.054, 1.0]))[[0, 2]])
    for (lod, seed, gesture), frames in models.items():
        dress_group(s, lod, seed, v(frames), rng, gestures=gesture)
    colours(s, rng)
    for x, z, h, k, yaw in COLOURS:
        contacts.extend([(x - 0.11, z - 0.033), (x + 0.11, z - 0.037)])
    return v(contacts)
