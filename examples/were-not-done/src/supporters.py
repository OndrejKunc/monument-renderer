"""A winter terrace. All lengths are in metres, standing height 1.80.
The arm garment, palm and scarf knot meet the same wrist landmark. The two
sleeves and scarf form one animated assembly, including their yarn fringes.
"""

from form import *
from scipy.interpolate import PchipInterpolator, CubicSpline


def cross_sections(rows, n=24, wrinkle=0.0):
    # y, horizontal radii, centre offsets
    a = np.linspace(0, tau, n, endpoint=False)[None, :]
    row = v(rows)
    y, rx, rz, dx, dz = [f[:, None] for f in row.T]
    r = 1.0 + wrinkle * (
        0.58 * np.sin(7.0 * a + y * 7.13)
        + 0.29 * np.sin(13.0 * a + 2.0 * y)
        + 0.13 * np.cos(18.0 * a - 9.0 * y)
    )
    return surface(rx * r * np.cos(a) + dx, y, -rz * r * np.sin(a) + dz, closed=True)


def textile(hue, style, seed=0):
    return mat(hue, 0.015, 0.762, 0.0, 0.213, 64, style, seed)


def cut(x, a, b):
    f = np.clip((x - a) / (b - a), 0, 1)
    return f * f * (3 - 2 * f)


def sections(profile, count, cyclic=True):
    a = v(profile)
    # Arc length protects the rolled-back edges and cuffs.
    t = np.r_[0.0, np.cumsum(np.linalg.norm(np.diff(a, axis=0), axis=1))]
    return (PchipInterpolator if cyclic else CubicSpline)(t, a)(np.linspace(0, t[-1], count))


def column(rows, h, w, pleat=None):
    y, x, z, dx, dz = [u[:, None] for u in sections(rows, h).T]
    a = np.linspace(0, tau, w, endpoint=False)[None, :]
    u = np.linspace(0, 1, h)[:, None]
    r = 1.0
    if pleat is not None:
        y, x, z, dx, dz, r, a = pleat(y, x, z, dx, dz, a, u)
    uv = np.stack(
        np.broadcast_arrays(np.linspace(-0.5, 0.5, w, endpoint=False)[None, :], u), axis=2
    )
    return surface(x * r * np.sin(a) + dx, y, z * r * np.cos(a) + dz, uv=uv, closed=True)


def raised(mesh, ao):
    mesh.data[:, 8] = ao.ravel()
    return mesh


def soften(p, x=0.034):
    # Positive x raises a convex roll on the positive side of a crease.
    return (
        0.39 * np.exp(-(((p + 0.152) / 0.128) ** 2))
        - np.exp(-((p / x) ** 2))
        + 0.43 * np.exp(-(((p - 0.106) / 0.127) ** 2))
    )


@lru_cache(None)
def anorak(size, fitted=0):
    profile = [
        (0.796, 0.19, 0.132, 0.0, 0.0),
        (0.815, 0.212, 0.146, 0.0, 0.01),
        (0.833, 0.202, 0.147, 0.0, 0.01),
        (0.88, 0.202, 0.155, 0.01, 0.006),
        (0.91, 0.215, 0.152, 0.006, 0.003),
        (1.02, 0.198, 0.148, 0.005, 0.006),
        (1.104, 0.198, 0.139, 0.007, 0.006),
        (1.23, 0.207, 0.147, 0.005, 0.013),
        (1.343, 0.218, 0.153, 0.0, 0.018),
        (1.419, 0.242, 0.153, 0.0, 0.015),
        (1.464, 0.251, 0.144, 0.0, 0.016),
        (1.507, 0.24, 0.125, 0.0, 0.016),
        (1.55, 0.19, 0.104, 0.0, 0.013),
        (1.583, 0.084, 0.085, 0.0, 0.0),
        (1.559, 0.03, 0.021, 0.0, 0.0),
    ]

    def cutj(y, w, d, x, z, a, u):
        # The pads flatten at the side panels. Down loft falls off at each stitched seam.
        side = np.sin(a) ** 6
        tension = np.clip((y - 1.11) * 2.1, 0.0, 1.0)
        w = w * (1.0 - fitted * 0.11 + 0.054 * tension)
        d = d * (1.0 - fitted * 0.061)
        s = (
            y * 8.46
            + 0.76
            + 0.322 * side
            + 0.38 * tension * np.sin(2 * a + 0.41)
            + 0.136 * np.cos(5 * a + 11 * y)
        )
        seam = s - np.floor(s) - 0.5
        grain = 0.024 * np.sin(6 * a + 12.7 * y) + 0.027 * np.sin(13 * a - 6.73 * y)
        grain += 0.016 * np.sin(17 * a + 35.0 * y + 3.1 * np.sin(2 * a + 24 * y))
        crimp = 0.1 * np.exp(-(((seam - 0.003) / 0.067) ** 2))
        puff = 0.027 * np.cos((seam + 0.5) * tau) - crimp * 0.81
        folds = 0.08 * np.exp(-(((y - 1.19 - 0.187 * np.sin(a)) / 0.034) ** 2))
        r = 1.0 + puff * (1.0 - 0.72 * side) + grain - folds
        shear = 0.0091 * np.sin(5.1 * a + 2.7 * y) + 0.0151 * np.sin(a * 2.7 + 1.6 * y)
        return y + shear, w, d, x, z, r, a

    return column(profile, [41, 101, 213][size], [24, 54, 104][size], cutj)


@lru_cache(None)
def cowl(size, high):
    # A collapsed, lined hood with two nested rolls draping onto the back.
    prof = [
        (1.301, 0.011, 0.028, -0.028, 0.168),
        (1.338, 0.109, 0.053, -0.003, 0.198),
        (1.434, 0.164, 0.081, 0.002, 0.148),
        (1.518, 0.152, 0.113, 0.0, 0.076),
        (1.573, 0.144, 0.143, -0.001, 0.032),
        (1.6, 0.137, 0.128, 0.002, 0.034),
        (1.578, 0.115, 0.118, 0.0, 0.04),
        (1.54, 0.125, 0.102, 0.0, 0.051),
        (1.531, 0.107, 0.099, 0.0, 0.039),
        (1.564, 0.109, 0.118, 0.0, 0.019),
        (1.584, 0.101, 0.108, 0.0, 0.0),
        (1.568, 0.076, 0.085, 0.0, -0.013),
    ]

    def fold(y, w, d, x, z, a, u):
        spread = cut(u, 0, 0.39)
        twist = a + 0.17 * np.sin(1.1 + u * 5.91)
        y = y + 0.011 * np.sin(5 * twist - 9 * u) - (0.054 if not high else 0.008) * spread
        y = y - 0.016 * np.sin(3 * twist + 0.81) - 0.025 * np.cos(a) * spread
        frac = 10 * u + 0.36 * np.sin(3 * a + 5.0 * u) + 0.37 * np.sin(twist * 2 + 9.0 * u)
        r = 1.0 + 0.022 * np.sin(8 * twist + 4 * u) + 0.017 * np.sin(13 * twist - 8.67 * u)
        r = (
            r
            + 0.041 * np.sin(14.03 * u + 4.0 * np.cos(twist + u))
            + 0.029 * np.sin(0.5 + frac * 4.9)
        )
        z = z + 0.021 * np.cos(2.0 * twist + 2.6 * u) + 0.007 * np.sin(6.0 * twist - 6.4 * u)
        return y, w * 0.896, d * 0.782, x, z * 0.919, r, a

    cut0 = column(prof, [24, 54, 121][size], [22, 52, 98][size], fold)
    cut0.data[:, 8] *= 1.0 - 0.63 * np.exp(-(((cut0.data[:, 7] - 0.787) / 0.154) ** 2))
    return cut0


@lru_cache(None)
def wool_cap(size, model=0):
    # A close fitting watch cap with a continuous turned-up ribbed brim.
    crown = [
        (-0.069, 0.074, 0.082, 0.0, 0.0),
        (-0.052, 0.101, 0.113, 0.0, 0.004),
        (-0.026, 0.108, 0.126, 0.0, 0.006),
        (0.028, 0.107, 0.124, 0.0, 0.007),
        (0.079, 0.101, 0.112, 0.0, 0.009),
        (0.104, 0.092, 0.099, 0.0, 0.016),
        (0.139, 0.063, 0.071, -0.007, 0.019),
        (0.148, 0.041, 0.045, -0.012, 0.024),
        (0.156, 0.022, 0.021, -0.014, 0.028),
        (0.151, 0.0002, 0.0002, -0.018, 0.034),
    ]
    turn = [
        (-0.052, 0.098, 0.113, 0.0, 0.0),
        (-0.063, 0.107, 0.121, 0.0, 0.007),
        (-0.0634, 0.111, 0.125, 0.0, 0.007),
        (-0.056, 0.113, 0.129, 0.0, 0.007),
        (-0.037, 0.115, 0.131, 0.0, 0.006),
        (-0.007, 0.114, 0.13, 0.0, 0.006),
        (0.003, 0.112, 0.128, 0.0, 0.008),
        (0.007, 0.109, 0.125, 0.0, 0.008),
        (0.007, 0.104, 0.12, 0.0, 0.007),
    ]

    def knit(y, w, d, x, z, a, u):
        rib = 0.0053 * np.cos(([32, 71, 106][size]) * a + 3 * y + 0.23 * np.sin(5 * a))
        edge = 0.012 * np.sin(6 * a + 1.7 * y + model) + 0.011 * np.sin(9 * a + 3 * y)
        h = 0.004 * np.sin(3 * a - 0.45) + 0.0023 * np.sin(9 * a - 0.3)
        if model == 1:
            h += 0.018
        pinches = np.exp(-(((np.cos(a * 3 + 4.6 * y + 0.187)) / 0.174) ** 2)) * cut(y, 0.036, 0.132)
        bump = 0.024 * np.sin(5 * a + 28.0 * y) + 0.009 * np.sin(7 * a - 82 * y)
        return (
            y + h * (1.0 - cut(y, 0.11, 0.15)),
            w,
            d,
            x,
            z,
            1.0 + rib + edge + bump - 0.087 * pinches,
            a,
        )

    return (
        column(crown, [22, 49, 92][size], [38, 182, 459][size], knit),
        column(turn, [12, 21, 34][size], [36, 181, 463][size], knit),
    )


@lru_cache(None)
def head(size=0):
    profile = [
        (-0.143, 0.019, 0.036, 0.0, -0.05),
        (-0.116, 0.053, 0.069, 0.0, -0.041),
        (-0.083, 0.073, 0.088, 0.0, -0.014),
        (-0.054, 0.08, 0.102, 0.0, -0.003),
        (-0.025, 0.087, 0.107, 0.0, -0.002),
        (0.032, 0.086, 0.108, 0.0, 0.001),
        (0.081, 0.081, 0.099, 0.0, 0.007),
        (0.112, 0.064, 0.072, 0.0, 0.012),
        (0.128, 0.04, 0.055, 0.0, 0.009),
        (0.14, 0.0001, 0.0001, 0.0, 0.007),
    ]
    return column(profile, 14 + size * 10, 19 + size * 20)


@lru_cache(None)
def pant():
    return cross_sections(
        [
            (0.01, 0.073, 0.081, 0.0, 0.0),
            (0.26, 0.074, 0.088, 0.0, 0.0),
            (0.39, 0.083, 0.086, 0.0, 0.009),
            (0.47, 0.087, 0.087, 0.0, 0.001),
            (0.6, 0.089, 0.092, 0.0, 0.003),
            (0.92, 0.112, 0.123, 0.0, 0.0),
        ],
        14,
        0.057,
    )


# Measured joint centres, one canonical right arm. Mirror for the left.
def pose_points(pose, variant):
    dx = (variant - 1) * 0.059
    shoulder = v([0.184, 1.421, 0.015])
    if pose == "scarf":
        elbow = v([0.375, 1.694, 0.056])
        wrist = v([0.462, 1.988, -0.023])
    elif pose == "flag":
        elbow = v([0.365, 1.503, -0.04])
        wrist = v([0.314, 1.733, -0.214])
    elif pose in ("open", "fist"):
        elbow = v([0.345 + dx, 1.692, -0.027 + dx])
        wrist = v([0.302 + dx * 2.7, 1.98 - dx * 0.79, -0.117 + dx])
    else:
        elbow = v([0.28, 1.148, 0.007])
        wrist = v([0.212, 0.998, -0.227])
    return shoulder, elbow, wrist


def parallel(points):
    tangent = unit(np.gradient(points, axis=0))
    u = v([0.0, 0.0, 1.0])
    axes = []
    for forward in tangent:
        u = unit(u - forward * np.dot(u, forward))
        axes.append(u)
    axes = v(axes)
    return axes, np.cross(tangent, axes), tangent


def ruled(p, u, b, r, angles, extra=None):
    r = np.asarray(r)
    normals = u[:, None] * np.cos(angles)[..., None] + b[:, None] * np.sin(angles)[..., None]
    pts = p[:, None] + normals * r[..., None]
    if extra is not None:
        pts = pts + extra
    return surface(*np.moveaxis(pts, -1, 0), closed=True)


def crease(x):
    return np.exp(-x * x)


@lru_cache(None)
def sleeve(size, pose, variant):
    root, elbow, wrist = pose_points(pose, variant)
    s = np.linspace(0, 1, [46, 97, 181][size])
    w = [18, 39, 72][size]
    a = np.linspace(0, tau, w, endpoint=False)[None, :]
    # One continuous sleeve. At the elbow the cross section follows the instantaneous
    # tangent of a soft, constant-length bend rather than intersecting cylinders.
    key = [-0.16, 0.0, 0.32, 0.5, 0.69, 0.92, 1.0]
    pts = [
        root - v([0.071, 0.026, 0.004]),
        root,
        mix(root, elbow, 0.651),
        elbow,
        mix(elbow, wrist, 0.412),
        mix(elbow, wrist, 0.848),
        wrist,
    ]
    center = CubicSpline(key, pts)(s * 1.16 - 0.16)
    u, b, t = parallel(center)
    t0 = s[:, None]
    radius = PchipInterpolator(
        [
            0.0,
            0.046,
            0.137,
            0.23,
            0.36,
            0.48,
            0.549,
            0.595,
            0.667,
            0.793,
            0.899,
            0.91,
            0.922,
            0.942,
            0.979,
            0.991,
            1.0,
        ],
        [
            0.046,
            0.079,
            0.098,
            0.101,
            0.085,
            0.073,
            0.075,
            0.078,
            0.073,
            0.065,
            0.057,
            0.055,
            0.05,
            0.044,
            0.043,
            0.039,
            0.037,
        ],
    )(t0)
    # Hand-set diagonal compression lines combine with weaker creases around the sleeve.
    ang = a - 0.427 + variant * 0.87
    seam = (
        t0 * 6.17
        + 0.13 * np.cos(1.8 * t0 + 2 * a)
        + 0.083 * np.sin(3 * a - 1.0 * t0)
        + 0.29 * np.cos(a)
    )
    cutline = seam - np.floor(seam) - 0.48
    panel = 0.009 * np.cos((cutline + 0.5) * tau) - 0.046 * crease(cutline / 0.052)
    fold = 0.034 * np.sin(7 * ang - 12 * t0 + 1.13 * np.cos(ang + 13 * t0))
    fold += 0.022 * np.sin(13 * ang + 17 * t0) + 0.009 * np.sin(4 * a - 81 * t0)
    pinch = np.zeros_like(fold)
    for i, (y, tilt, depth, width) in enumerate(
        [
            (0.192, 0.04, 0.06, 0.022),
            (0.356, -0.062, 0.081, 0.014),
            (0.479, 0.04, 0.119, 0.022),
            (0.568, -0.039, 0.152, 0.019),
            (0.621, 0.046, 0.128, 0.019),
            (0.762, 0.051, 0.097, 0.013),
            (0.81, -0.043, 0.121, 0.014),
            (0.876, 0.015, 0.13, 0.011),
            (0.903, 0.009, 0.182, 0.008),
        ]
    ):
        p = (t0 - y - tilt * np.sin(a + 0.67 * i) - 0.009 * np.sin(4 * ang + 3.65 * i)) / width
        pinch += (
            depth
            * (0.51 + 0.43 * np.sin(2 * ang + 0.9 * i))
            * (0.5 * crease((p + 1.63) / 1.52) - crease(p))
        )
    r = radius * (1.0 + (panel + pinch * 0.616 + fold * 0.862) * (1.0 - cut(t0, 0.86, 0.952)))
    body = ruled(center, u, b, r, a)
    body.data[:, 8] = np.clip(0.967 + 0.933 * (pinch + fold + panel), 0.52, 1.0).ravel()
    body.data[:, 6] = np.tile(np.arange(w) / w, len(s))
    return body


def phalanx(profile, n, w, trim=False):
    a = sections(profile, n, False)
    p = a[:, :3]
    u, b, t = parallel(p)
    angles = np.arange(w)[None, :] * tau / w
    s = np.linspace(0.0, 1.0, n)[:, None]
    r = a[:, 3:4] * (
        1.0
        + 0.014 * np.cos(5 * angles + 2 * s)
        - 0.061 * crease((s - 0.39) / 0.023)
        - 0.047 * crease((s - 0.694) / 0.027)
    )
    mesh = ruled(p, u, b, r, angles)
    stripe = None
    if trim:
        stripe = ribbon(p[1:-1] + (u[1:-1] * 0.924 + b[1:-1] * 0.345) * r[1:-1, :1], 0.00047, 5)
    return mesh, stripe


@lru_cache(None)
def glove(size, pose):

    # The dorsal pad flows from the gauntlet's turned edge to four distinct
    # metacarpals. Fold the last two phalanges around a 37 mm bundle of wool.
    palm = [
        (-0.061, 0.042, 0.044, 0.0, -0.013),
        (-0.052, 0.048, 0.048, 0.0, -0.004),
        (-0.044, 0.049, 0.048, 0.0, 0.001),
        (-0.033, 0.048, 0.046, 0.0, 0.002),
        (-0.019, 0.043, 0.041, 0.0, 0.001),
        (-0.004, 0.037, 0.036, 0.0, 0.004),
        (0.009, 0.036, 0.037, -0.002, 0.01),
        (0.021, 0.039, 0.037, -0.004, 0.013),
        (0.036, 0.045, 0.036, -0.007, 0.014),
        (0.056, 0.05, 0.031, -0.006, 0.014),
        (0.074, 0.05, 0.027, -0.004, 0.013),
        (0.088, 0.046, 0.021, -0.004, 0.012),
        (0.097, 0.033, 0.015, -0.004, 0.011),
        (0.097, 0.024, 0.014, -0.004, 0.011),
        (0.096, 0.012, 0.008, -0.004, 0.011),
    ]

    def hand(y, w, d, x, z, a, u):
        y = (
            y
            + 0.0039 * np.sin(a * 1.17 + 0.58) * cut(y, 0.042, 0.093)
            + 0.0018 * np.sin(4 * a - 38 * y)
        )
        chords = 0.041 * cut(y, 0.003, 0.055) * np.cos(8 * a + 3.46 * y)
        crease0 = 0.047 * np.cos(18 * a + 64 * y) * np.exp(-(((y + 0.015) / 0.014) ** 2))
        return y, w, d, x, z, 1.0 + chords + crease0 + 0.027 * np.cos(4 * a + 87 * y), a

    body = column(palm, 16 + 18 * size, 18 + 16 * size, hand)
    pieces = [body]
    seams = []
    n = 11 + 10 * size
    w = 8 + 6 * size
    for i, (dx, hi, r) in enumerate(
        [
            (-0.038, 0.0, 0.0145),
            (-0.0147, 0.0053, 0.0146),
            (0.0095, 0.0031, 0.0138),
            (0.0329, -0.009, 0.0125),
        ]
    ):
        p = [
            (dx * 0.78, 0.049, 0.022, r * 0.85),
            (dx * 0.948, 0.073 + hi, 0.024, r * 1.06),
            (dx, 0.089 + hi, 0.022, r * 1.025),
            (dx + 0.002, 0.106 + hi, 0.018, r * 0.96),
            (dx + 0.003, 0.12 + hi, 0.008, r * 0.955),
            (dx + 0.003, 0.124 + hi, -0.006, r),
            (dx + 0.002, 0.121 + hi, -0.021, r * 0.91),
            (dx + 0.001, 0.115 + hi, -0.036, r * 0.822),
            (dx, 0.102 + hi, -0.047, r * 0.91),
            (dx - 0.002, 0.09 + hi, -0.049, r * 0.816),
            (dx - 0.004, 0.078 + hi, -0.042, r * 0.774),
            (dx - 0.004, 0.074 + hi, -0.039, r * 0.41),
            (dx - 0.004, 0.073 + hi, -0.036, 0.00003),
        ]
        if pose not in ("scarf", "flag"):
            p = [
                (x, (y - 0.063) * 0.756 + 0.062, z * (0.736 if z < 0.0 else 1.0), r)
                for x, y, z, r in p
            ]
        finger, stitch = phalanx(p, n, w, size > 0)
        pieces.append(finger)
        if stitch is not None:
            seams.append(stitch)
    thumb = [
        (-0.024, 0.018, 0.009, 0.017),
        (-0.041, 0.039, 0.006, 0.02),
        (-0.052, 0.052, 0.002, 0.019),
        (-0.055, 0.061, -0.008, 0.017),
        (-0.057, 0.069, -0.024, 0.0167),
        (-0.054, 0.077, -0.041, 0.0141),
        (-0.044, 0.081, -0.056, 0.014),
        (-0.033, 0.079, -0.061, 0.0135),
        (-0.022, 0.079, -0.057, 0.011),
        (-0.013, 0.079, -0.053, 0.00005),
    ]
    if pose not in ("scarf", "flag"):
        thumb = [(x, y - 0.006, z * 0.742, r) for x, y, z, r in thumb]
    finger, welt = phalanx(thumb, n, w, size > 0)
    pieces.append(finger)
    if welt is not None:
        seams.append(welt)
    if size > 0:
        for i in range(3):
            y = np.linspace(0.015, 0.062, 19)
            x = (i - 1) * (0.012 + 0.23 * y) - 0.009
            z = (
                0.05
                - 0.007 * cut(y, 0.038, 0.06)
                - 0.0065 * (i - 1) ** 2
                + 0.0011 * np.cos(137 * y + 1.79 * i)
            )
            seams.append(ribbon(np.stack((x, y, z), axis=-1), 0.00087, 4))
    return join(*pieces), join(*seams) if seams else None


def grip_fold(x, y, z, u):
    # The hands draw the 178 mm scarf into a folded 28 mm section. The
    # lower turn tucks up against the supporting thumb, the upper turn
    # runs under the proximal joints and opens again past the little finger.
    dx = np.abs(x) - 0.462
    grip = cut(dx, -0.105, -0.051) * (1.0 - cut(dx, 0.041, 0.108)) * cut(y, 1.932, 2.016)
    thumb = 1.0 - cut(dx, -0.049, -0.008)
    bias = np.cos(8.67 * u + dx * 28.0 + 0.763)
    wrap = (
        2.076
        + 0.0031 * thumb
        + u * (0.0149 - 0.0029 * thumb)
        + 0.0018 * bias
        + 0.0013 * np.sin(39.0 * dx)
    )
    pleat = (
        -0.043
        - 0.0017 * thumb
        + 0.0067 * np.sin(10.73 * u + 21.61 * dx + 0.367)
        + 0.0023 * np.cos(17.9 * u - 71.3 * dx)
    )
    return y + grip * (wrap - y), z + grip * (pleat - z)


@lru_cache(None)
def muffler(size, bunched=False):
    # UV x is signed length from the centre. The final 65 mm on either side are
    # tightly bunched inside the hand. Two bending, pleated ends hang under gravity.
    h = [11, 29, 69][size]
    w = [72, 163, 363][size]
    d = np.linspace(-0.462, 0.462, w)[None, :]
    u = np.linspace(-1, 1, h)[:, None]
    a = np.abs(d)
    f = cut(a, 0.295, 0.451)
    slack = 1.0 - (a / 0.462) ** 2
    x = d + 0.00173 * np.sin(7.23 * u + 27.1 * d) * slack
    y = (
        2.076
        - 0.047 * slack
        + 0.089 * u * (1.0 - 0.741 * f)
        + 0.0021 * np.sin(16.0 * d + 0.51 * u) * slack
        + 0.0027 * np.sin(d * 3.1)
    )
    z = (
        -0.041
        - 0.068 * slack
        + 0.0076 * np.sin(27.0 * d + 1.3 * u)
        - 0.0073 * np.cos(u * 4 + 8.1 * d) * slack
    )
    z = (
        z
        + 0.0029 * np.sin(28.0 * d + 6.93 * u)
        + f * (0.0131 * np.cos(11.9 * u + 2.6 * f) + 0.005 * np.sin(16.7 * u - 0.91 * f))
    )
    if bunched:
        y, z = grip_fold(x, y, z, u)
    uv = np.stack(np.broadcast_arrays(0.5 + d / 0.924, 0.5 + 0.5 * u), axis=2)
    span = surface(x, y, z, uv=uv)
    span.data[:, 8] = (0.99 - 0.29 * f + u * 0.0).ravel()
    cloth = [span]
    fringes = []
    emb = []
    for k in (-1, 1):
        m = [16, 46, 89][size]
        t = np.linspace(0.0, 1.0, m)[:, None]
        j = np.linspace(-1, 1, h)[None, :]
        spread = cut(t, 0.021, 0.458)
        sag = cut(t, 0.115, 1.0)
        turn = np.minimum(t / 0.291, 1.0)
        px = (
            0.462
            + 0.112 * np.sin(turn * 1.44)
            + 0.011 * sag
            + 0.026 * np.sin(7.21 * t + 0.59 * k) * sag
        )
        weight = 0.019 + 0.061 * spread
        x = k * (px + j * weight * np.sin(turn * 1.54))
        y = 2.076 + 0.008 * np.sin(14.9 * t) - 0.381 * t**1.31 - 0.011 * t
        y = y + j * (weight * np.cos(1.38 * turn) + 0.027 * np.sin(8.7 * t))
        z = (
            -0.041
            - 0.014 * spread
            + 0.023 * np.cos(7.4 * j + 4.46 * t + k * 0.47)
            + 0.009 * np.sin(4.1 * j - 3.78 * t)
        )
        z = (
            z
            - 0.022 * sag
            + 0.042 * sag * np.sin(t * 8.15 + k * 1.476 + j * 1.6)
            + 0.016 * j * spread
        )
        if bunched:
            y, z = grip_fold(x, y, z, j)
        z[0] = span.data[:, 2].reshape(h, w)[:, -1 if k == 1 else 0]
        y[0] = span.data[:, 1].reshape(h, w)[:, -1 if k == 1 else 0]
        uv = np.stack(np.broadcast_arrays(0.5 + k * (0.5 + 0.504 * t), 0.5 + 0.5 * j), axis=2)
        end = surface(x, y, z, uv=uv)
        end.data[:, 8] = (0.96 - 0.287 * (1.0 - spread) + j * 0.0).ravel()
        cloth.append(end)
        rng = np.random.default_rng(814 + k)
        card = [18, 39, 68][size]
        for i, q in enumerate(np.linspace(-1.0, 1.0, card)):
            base = v([np.interp(q, j[0], arr[-1]) for arr in (x, y, z)])
            steps = [4, 7, 10][size]
            count = steps + 1
            q0 = np.linspace(0, 1, count)[:, None]
            track = base + q0 * v(
                [
                    -0.007 * k + rng.normal() * 0.004,
                    -0.055 + rng.normal() * 0.004,
                    0.009 * k + rng.normal() * 0.008,
                ]
            )
            track[:, 0] += 0.0017 * np.sin(9.12 * q0[:, 0] + i * 0.619)
            track[:, 2] += 0.0026 * np.cos(7.6 * q0[:, 0] + i * 9.17)
            strand = ribbon(
                track,
                [0.0029, 0.00161, 0.00133][size] * (0.67 + 0.34 * np.sin(q0 * 8) ** 2),
                4 + size,
            )
            strand.data[:, 6] = 0.5 + k * 1.003
            (fringes if (i % 7) < 4 else emb).append(strand)
    return join(*cloth), join(*fringes), join(*emb)


@lru_cache(None)
def jacquard():
    """Rasterise the lettering outlines as a loom design, indexed by yarn coordinates."""
    from typefoundry import letter
    import cv2

    # No type card or camera overlay. UV coordinates follow every fold and gathering.
    w = 4096
    h = 832
    design = np.zeros((h, w, 4), "uint8")
    word = "EUROPE"
    tracking = 0.047
    glyphs = [letter(k, 793) for k in word]
    width = sum(advance for g, advance in glyphs) + tracking * (len(word) - 1)
    scale = w * 0.631 / width
    offset = (w - scale * width) * 0.5
    for glyph, advance in glyphs:
        verts = glyph.data[:, :3]
        pt = verts[:, :2] * scale + v([offset, h * 0.5 - 0.347 * scale])
        f = glyph.indices[verts[glyph.indices, 2].min(axis=1) > 0.0]
        for poly in np.int32(np.round(pt[f])):
            cv2.fillConvexPoly(design, poly, (255, 0, 0, 255))
        offset += scale * (advance + tracking)
    # A slight bevel on the thread boundaries, with a second channel for the welt.
    ink = design[:, :, 0]
    dist = cv2.distanceTransform(ink, cv2.DIST_L2, 3) - cv2.distanceTransform(
        255 - ink, cv2.DIST_L2, 3
    )
    design[:, :, 1] = np.clip(128.0 + dist * 16.0, 0.0, 255.0).astype("uint8")
    return design


def fibres(p, r):
    # Three-sided, tapered fibres with transported normals and random width.
    n, l, _ = p.shape
    forward = unit(np.gradient(p, axis=1))
    u = unit(np.cross(forward, [1.0, 0.0, 0.0]))
    b = unit(np.cross(forward, u))
    t = np.arange(3)[None, None, :, None] * tau / 3.0
    nrm = u[:, :, None, :] * np.cos(t) + b[:, :, None, :] * np.sin(t)
    pts = p[:, :, None] + nrm * r[:, :, None, None]
    idx = np.arange(n)[:, None, None] * (l * 3) + gridcols(3, l, True)[None]
    return Shape(pts, idx, nrm)


@lru_cache(None)
def hair(size, long):
    rng = np.random.default_rng(1673 + int(long))
    total = [161, 461, 1405][size]
    t = np.linspace(0.0, 1, [7, 12, 16][size])[None, :]
    angle = rng.uniform(-3.14, 3.14, (total, 1))
    h = rng.uniform(0.064, 0.12, (total, 1))
    b = rng.uniform(0.914, 1.08, (total, 1))
    phase = rng.random((total, 1)) * tau
    if long:
        th = t * 1.52
        ang = (
            angle
            + 0.13 * np.sin(6.6 * t + 0.38 * phase + 0.61 * angle)
            + 0.062 * np.sin(13 * t + 1.91 * angle)
        )
        start = -0.073 + 0.057 * np.cos(angle) + 0.016 * rng.normal(size=(total, 1))
        y = 0.031 - (0.317 + 0.114 * b - 0.084 * np.sin(angle)) * t + 0.547 * start
        x = (0.085 + 0.028 * t) * b * np.sin(ang) + 0.021 * np.sin(11.57 * t + 1.72 * angle) * t
        z = (
            0.005
            + np.cos(ang) * b * 0.103
            + 0.192 * cut(t, 0.12, 0.713)
            + 0.013 * np.sin(15 * t + angle * 3.47)
            + 0.023 * np.cos(5.1 * t + angle * 1.76)
        )
        shell = column(
            [
                (-0.361, 0.01, 0.027, 0.023, 0.24),
                (-0.272, 0.084, 0.093, 0.022, 0.184),
                (-0.171, 0.091, 0.102, 0.018, 0.116),
                (-0.099, 0.099, 0.098, 0.0, 0.042),
                (0.016, 0.09, 0.11, 0.0, 0.0),
            ],
            26,
            31,
        )
    else:
        ang = (
            angle
            + 0.16 * t
            + 0.103 * np.sin(angle * 5.61 + 3.46 * t)
            + 0.06 * np.cos(5.1 * t + phase)
        )
        y = 0.101 - 0.182 * t + rng.normal(0, 0.01, (total, 1)) * t - 0.034 * np.cos(angle) * t
        x = 0.096 * b * np.sin(ang) * np.sqrt(np.clip(1.0 - (y / 0.164) ** 2, 0.0, 1.0))
        x += 0.0041 * np.cos(t * 9.41 + phase)
        z = 0.005 + b * 0.125 * np.cos(ang) * np.sqrt(np.clip(1.0 - (y / 0.157) ** 2, 0.0, 1.0))
        z += 0.006 * np.sin(t * 7.51 + phase)
        shell = head(0).place(S(1.086, 1.0, 1.092))
    stream = np.stack([x, y, z], axis=-1)
    hair = fibres(stream, rng.uniform(0.00049, 0.00219, (total, 1)) * (1.0 - t**4))
    return join(shell, hair)


def lift(
    s, basis, pose, seed=5, lead=False, female=False, force_hat=False, flag_tilt=0.39, size=None
):
    if size is None:
        size = 2 if lead else 1
    rng = np.random.default_rng(seed)
    mode = seed % 8
    jacket = seed % 3
    key = (
        "203664"
        if lead
        else ["48474a", "393329", "49485b", "1a2e47", "6e4935", "242428", "423d39", "203b65"][mode]
    )
    style = 0 if lead else (jacket % 2)
    outer = textile(key, style, seed)
    cuffs = textile("121628", 2, seed)
    caps = ["594337", "3f424b", "716557", "3b3634", "21365c", "554239", "162c52", "723133"]
    hat = textile("192c4b" if lead else caps[mode], 2.0, seed)
    wool = textile("193264" if lead else caps[mode], 3.0, float(lead))
    skin = mat(
        ["c89572", "daaa86", "af7752", "b67d65"][seed % 4], 0.021, 0.651, 0, 0.26, 68, 0.0, seed
    )
    shade = mat(["513429", "664735", "392d24", "8f6440"][seed % 4], 0.1, 0.548, 0.0, 0.34, 69)
    gloves = mat(
        ["21212a", "2c211e", "141a22", "2f2527"][seed % 4], 0.031, 0.54, 0.0, 0.363, 65, 0.0, seed
    )
    seam = mat("4d515b", 0.073, 0.712, 0.0, 0.31, 65, 0.36, seed)
    root = s.parent
    wave = float(rng.random() * tau)

    def motion(c):
        q = c.t * 3.16 + wave
        travel = 0.011 * sin(1.068 * q) + c.pulse * 0.012
        return (
            basis
            @ T(0.013 * cos(q * 0.741), 0.87 + travel, 0.0)
            @ Z((0.024 if lead else 0.068) * sin(q * 0.49))
            @ X(-0.02 + 0.027 * cos(q * 0.56))
            @ T(y=-0.87)
        )

    def cheer(c):
        q = c.t * 4.86 + wave
        reach = sin(q * 0.81) - 0.38 * sin(q * 1.9)
        return (
            T(0.0, 1.43 + 0.014 * sin(q * 0.94) + c.pulse * 0.016, 0.0)
            @ X(0.083 * reach)
            @ Z((0.051 if lead else 0.121) * sin(0.74 * q))
            @ T(0.0, -1.43, 0.0)
        )

    shoulders = s.group(motion)
    s.under(shoulders)
    # The nearest two tiers receive the full pattern and grip geometry.
    custom = size > 0
    short_flag = pose == "pennant"
    if short_flag:
        pose = "flag"
    cheering = s.group(cheer, shoulders)
    if custom:
        hat = mat("20375a" if lead else caps[mode], 0.008, 0.774, 0.0, 0.16, 127, 0.0, float(lead))
        wool = mat(
            "203867" if lead else caps[mode], 0.011, 0.767, 0.0, 0.16, 127, float(lead), float(lead)
        )
        from seam import zip_up, dress_arm

        s.under(cheering)
        coat = zip_up(s, size, lead, seed, pose, wave)
        s.under(shoulders)
    else:
        s.add(anorak(size, int(female)), I, outer)
        if lead or (seed % 3 and pose != "fist"):
            s.add(
                cowl(size, int(lead or seed % 2)), T(y=-0.041), outer if seed % 3 or lead else cuffs
            )
        else:
            s.add(neckerchief(size), I, textile("334572" if seed % 2 else "2b3343", 4.0, seed))
    if custom:
        from seam_denim import dress_legs

        dress_legs(s, size, seed)
    else:
        for k in (-1, 1):
            s.add(pant(), T(0.101 * k, 0.0, 0.0), black)
        s.add(drum(24, 0.07), T(0.0, 1.508, 0.0) @ S(0.078, 0.209, 0.081), skin)
        s.add(drum(32, 0.17), T(0.0, 1.548, 0.0) @ S(0.111, 0.126, 0.112), cuffs)
    # A slight asynchronous turn of the head, lifted toward the stage.
    skew = rng.uniform(-0.27, 0.26)
    skull = lambda c: (
        T(0.0, 1.672, -0.024)
        @ Y(skew + 0.063 * sin(c.t * 2.7 + wave))
        @ X(0.164 + 0.036 * cos(c.t * 2.93 + wave))
        @ Z(0.055 * cos(c.t * 1.391 + wave))
        @ S(0.966 if female else 1.0)
    )
    s.under(s.group(skull))
    if custom:
        from seam_groom import neck

        s.add(neck(size), I, skin)
    s.add(head(size), I, skin)
    if female and not lead:
        s.add(hair(size, female), T(0, -0.01, -0.003) @ S(0.884, 0.927, 0.871), shade)
    crown, turn = wool_cap(size, int(female))
    if not (lead or force_hat or pose == "left") and (
        (pose == "fist" and size) or mode in (0, 1, 6)
    ):
        if custom:
            from seam_groom import dress_head

            dress_head(s, size, seed, skin)
        else:
            s.add(crewcut(size), I, shade)
            for k in (-1, 1):
                s.add(ear(size), T(k * 0.089, -0.014, -0.002) @ S(k, 1, 1), skin)
    else:
        s.add(crown, I, hat)
        s.add(turn, I, wool)
        if size:
            s.add(halo(size), I, hat)
    s.under(cheering)
    if pose == "scarf":
        s.atlas = jacquard()
        cloth, a, b = muffler(size, custom)
        s.add(cloth, I, mat("063478", 0.017, 0.716, 0.11, 0.26, 66, float(lead), wave))
        s.add(a, I, mat("ffcf68", 0.013, 0.84, 0.11, 0.26, 67, 0.37, wave))
        s.add(b, I, mat("1d3465", 0.013, 0.84, 0.063, 0.17, 67, 0.23, wave))
    for k in (-1, 1):
        kind = pose if pose in ("scarf", "open") or k > 0 else "rest"
        if pose == "left":
            kind = "fist" if k < 0 else "rest"
        variant = (seed + (1 if k == 1 else 0)) % 3 if kind in ("open", "fist") else 1
        shoulder, elbow, wrist = pose_points(kind, variant)
        mirror = S(k, 1.0, 1.0)
        if custom:
            dress_arm(s, size, kind, variant, k, coat, wave)
        else:
            s.add(sleeve(size, kind, variant), mirror, outer)
        palm = T(wrist if kind == "scarf" else mix(wrist, elbow, 0.026))
        if short_flag and kind == "flag":
            from seam_glove import bearing

            palm, staff = bearing(wrist, 0.303)
        elif kind == "flag":
            palm = palm @ Z(flag_tilt - 1.43) @ Y(0.54) @ T(-0.063, 0.043, 0.005)
        elif kind == "rest":
            palm = palm @ X(-2.41)
        elif kind != "scarf":
            palm = palm @ Z(0.18 - variant * 0.12) @ Y(-0.236 + 0.57 * variant) @ X(0.027)
        if custom:
            from seam_glove import dress_hand

            dress_hand(s, size, kind, mirror @ palm, seed, lead)
        else:
            g1, g2 = glove(size, kind)
            s.add(g1, mirror @ palm, gloves)
            if g2 is not None:
                s.add(g2, mirror @ palm, seam)
        if short_flag and kind == "flag":
            from seam_glove import pennant

            pennant(s, mirror @ staff, wave)
        elif kind == "flag":
            from city import banner

            parent = s.parent
            s.under(
                s.group(
                    mirror @ palm @ T(0.0, 0.086, -0.021) @ Z(1.43) @ Y(-0.54) @ T(0.0, -0.73, 0.0)
                )
            )
            banner(s, h=1.08, height=3.12, phase=wave, detail=1, rope=False)
            s.under(parent)
    s.under(root)


@lru_cache(None)
def neckerchief(size):
    prof = [
        (1.379, 0.083, 0.086, 0.0, 0.013),
        (1.392, 0.137, 0.148, 0.0, 0.009),
        (1.432, 0.158, 0.15, 0.0, 0.012),
        (1.491, 0.172, 0.143, 0.0, 0.028),
        (1.526, 0.151, 0.124, 0.0, 0.021),
        (1.545, 0.14, 0.123, 0.0, 0.023),
        (1.546, 0.123, 0.119, 0.0, 0.011),
        (1.564, 0.135, 0.146, 0.0, 0.017),
        (1.593, 0.124, 0.126, 0.0, 0.039),
        (1.617, 0.097, 0.097, 0.0, 0.026),
        (1.576, 0.061, 0.079, 0.0, 0.019),
    ]

    def fold(y, w, d, x, z, a, u):
        y = (
            y
            + 0.017 * np.sin(2 * a + 3 * u + 0.02)
            + 0.008 * np.sin(5.1 * a + u * 5.36)
            + 0.019 * np.cos(a + 1.3 * u)
            - 0.015
        )
        r = 1.0 + 0.037 * np.cos(5 * a + 11.7 * u) + 0.016 * np.cos(8 * a + 27 * u)
        d = d * (1.0 + 0.072 * np.sin(21 * u + np.sin(2 * a)))
        return y, w, d, x, z, r, a

    return column(prof, [14, 48, 83][size], [24, 56, 89][size], fold)


@lru_cache(None)
def halo(size):
    rng = np.random.default_rng(411)
    k = 2515 if size == 2 else 431
    desc = join(*wool_cap(size))
    d = desc.data[rng.integers(0, len(desc.data), k)]
    t = np.linspace(0.0, 1.0, 4)[None, :, None]
    direction = unit(rng.normal(size=(k, 1, 3)))
    normal = d[:, None, 3:6]
    length = rng.uniform(0.0005, 0.0067, (k, 1, 1))
    seq = d[:, None, :3] + normal * t * length + direction * length * (1.0 - np.cos(t * 2.7)) * 0.55
    return fibres(seq, rng.uniform(0.000096, 0.00036, (k, 1)) * (1.0 - 0.94 * t[:, :, 0]))


@lru_cache(None)
def ear(size):
    return column(
        [
            (-0.036, 0.00001, 0.001, 0.0, 0.008),
            (-0.029, 0.009, 0.01, 0.001, 0.006),
            (-0.006, 0.015, 0.017, 0.002, 0.003),
            (0.019, 0.017, 0.021, 0.005, 0.003),
            (0.032, 0.009, 0.014, 0.002, 0.005),
            (0.036, 0.001, 0.002, 0.001, 0.007),
        ],
        16,
        13,
    )


@lru_cache(None)
def crewcut(size):
    # Groom the crown around two offset whorls. The taper is close above the ears.
    rng = np.random.default_rng(171)
    k = [213, 2402, 5928][size]
    h = 7 + 4 * size
    a = rng.uniform(-pi, pi, (k, 1))
    t = np.linspace(0.0, 1.0, h)[None, :]
    u = rng.uniform(0.017, 1.0, (k, 1))
    arc = (
        1.62 + 0.491 * np.sin(a) - 0.247 * np.cos(2.0 * a) + 0.068 * np.sin(4.0 * a + 1.21)
    ) * np.sqrt(u)
    short = cut(arc, 1.3, 1.81)
    red = 1.0 - short * 0.756
    th = arc + 0.194 * t * red + t * rng.uniform(-0.018, 0.051, (k, 1))
    ta = (
        a
        + 0.11 * t * np.sin(a + 1.4) * red
        + 0.251 * t * (1.0 - u)
        + 0.056 * np.sin(6 * a + 4 * t + 2 * u)
    )
    ta = ta + (0.011 + 0.007 * short) * np.sin(11.13 * t + a * 13.9) * t
    length = rng.uniform(0.003, 0.018, (k, 1)) * red
    lift = length * (1.0 - np.cos(3.43 * t)) * 0.64
    y = (0.143 + lift) * np.cos(th)
    # Each polar coordinate uses the same scalp radius about X and Z as the skull.
    z = (0.119 + lift) * np.sin(ta) * np.sin(th)
    x = (0.096 + lift) * np.cos(ta) * np.sin(th)
    p = np.stack([x, y, z], axis=-1)
    w = rng.uniform(0.00047, 0.00129, (k, 1)) * (1.0 - 0.94 * t**3)
    main = head(size).place(T(0.0, 0.003, 0.0) @ S(1.042, 1.0, 1.034))
    return join(main, fibres(p, w))


def terrace_lighting(c):
    """Warm bounced light over the left shoulder, colder wash from the aisle.
    Keep the shadows from the stage and let both rims skim the raised arms.
    """
    c.lamp(5, (-1.884, 7.416, 64.457), (16.868, 14.971, 11.917), 0.817)
    c.lamp(2, (1.703, 5.91, 63.644), (4.572, 5.884, 8.968), 0.727)
