"""The Union patch on the port arm, down to individual satin stitches.

The embroidered flag field is .132 x .088 m before wrapping. A 6 mm seam
allowance surrounds it. Each of the 60 points has its own direction of lay.
"""

from evasuit_cut import *

ROOT_L = along((0.316, -0.354, 0.017), (-0.231, 0.972, -0.047), (0.471, 0.0, 0.882))
R = 0.10573
FACE_W, FACE_H = 0.132, 0.088
OUT_W, OUT_H = FACE_W + 0.012, FACE_H + 0.012
OUT_R = 0.0074
CATALOG = fabric("063b96", 526, 0.657, 0.000312)
STAR_GROUND = fabric("bc7a20", 527, 0.646, 0.000124, 0.0)
STAR_SILK = fabric("ffcb32", 527, 0.576, 0.000106, 1.0)
BOUND = fabric("101f43", 528, 0.573, 0.000128, 0.1)
OVERCAST = fabric("163979", 528, 0.571, 0.000113, 1.0)
BINDER = fabric("315fa9", 529, 0.623, 0.000131)
FIBRE = fabric("4a679a", 529, 0.671, 0.000123)
PRESS = fabric("a9adab", 520, 0.731, 0.000354)


def sleeve(a, t, side=1):
    """Continuous upper-arm cutting surface, from bellows to shoulder."""
    q = side * 0.561
    # Deltoid fullness falls gradually into the reinforced shoulder insert.
    d = field(
        t,
        [
            (-0.201, 0.024),
            (-0.17, 0.064),
            (-0.126, 0.089),
            (-0.081, 0.0996),
            (-0.05, 0.1034),
            (0.0, R),
            (0.05, 0.1071),
            (0.083, 0.1084),
            (0.113, 0.098),
            (0.14, 0.073),
            (0.158, 0.043),
            (0.166, 0.014),
            (0.168, 0.004),
        ],
    )
    inside = 0.5 - 0.5 * np.cos(a - 1.071)
    face = f(np.abs(a), 0.624, 0.967)
    notched = 1.0 - f(np.abs(t), 0.039, 0.071)
    panel = (1.0 - face) * notched * (1.0 if side > 0 else 0.19)
    d = mix(d, R, panel)
    side_seam = 0.928 + 0.066 * np.sin(t * 34.0 + q)
    gather = 0.797 * roll(
        (t + 0.093 + 0.007 * np.cos(2.0 * a) + 0.004 * np.cos(5.0 * a + q)) / 0.00671
    )
    gather += 1.17 * roll(
        (t + 0.079 + 0.009 * np.sin(a - q) + 0.003 * np.cos(4.0 * a + q)) / 0.00491
    )
    gather += 0.713 * roll(
        (t + 0.064 - 0.018 * np.sin(2.0 * a + 1.0) + 0.005 * np.cos(3.0 * a + q)) / 0.00471
    )
    gather += 0.567 * roll(
        (t - 0.073 - 0.011 * np.cos(3.0 * a + q) + 0.002 * np.cos(5.0 * a)) / 0.00421
    )
    gather += 0.851 * roll(
        (t - 0.088 + 0.013 * np.sin(3.0 * a + q) + 0.003 * np.sin(a * 7.0)) / 0.00634
    )
    gather += 0.573 * roll((t - 0.113 + 0.007 * np.sin(5.0 * a + q)) / 0.00392)
    gather += 0.411 * roll((t - 0.128 + 0.014 * np.sin(3.0 * a + 1.4 * q)) / 0.00471)
    gather += 0.831 * roll(
        (t + 0.119 + 0.014 * np.sin(2.0 * a + q) + 0.008 * np.sin(3.0 * a)) / 0.00681
    )
    gather += (
        0.387
        * np.sin(7.0 * a + t * 36.0 + q)
        * np.cos(21.0 * a + t * 45.0 + 3.0 * np.cos(t * 61.0))
    )
    gather += (
        0.365 * np.sin(5.0 * a - t * 44.0 + q) * np.sin(2.0 * a + t * 81.0 + np.sin(4.0 * a + q))
    )
    gather += 0.426 * np.cos(3.0 * a + 1.2 * q) * np.cos(t * 37.0 + q)
    asym = 1.0 - panel
    d += asym * (0.00344 + 0.00161 * inside) * gather * f(t, -0.173, -0.133) * f(t, 0.162, 0.126)
    seam = np.minimum(np.abs(a - side_seam), np.abs(a + 0.97 - 0.067 * np.cos(t * 48.0 + q)))
    d += (
        0.00173 * welt(seam / 0.0281)
        + 0.00092 * roll((seam - 0.137 - 0.043 * np.sin(t * 63.0)) / 0.033)
    ) * asym
    d += (
        0.00214
        * welt((t - 0.106 - 0.008 * np.cos(2.0 * a + q)) / 0.00312)
        * f(np.abs(a), 3.05, 2.77)
    )
    d += 0.00124 * welt((t + 0.106 - 0.007 * np.cos(a * 2.0 + q)) / 0.00351)
    d += 0.000304 * np.sin(79.0 * t + 0.37 * np.sin(8.0 * a) + 3.0 * a + q) + 0.000249 * np.cos(
        59.0 * t - 4.0 * a + 0.29 * np.sin(t * 211.0)
    )
    dx = -0.0193 * f(t, 0.047, 0.165)
    dz = -0.0124 * f(t, 0.051, 0.157)
    return grid(dx + d * np.sin(a), t, dz + d * np.cos(a))


def pressure(x, y):
    # The needle compresses the backing round each embroidered point.
    # Work in the nearest 30 degree sector, but keep the points upright.
    sector = np.rint(np.arctan2(x, y) * 12.0 / tau) * (tau / 12.0)
    px = x - np.sin(sector) * FACE_H / 3.0
    py = y - np.cos(sector) * FACE_H / 3.0
    angle = np.abs((np.arctan2(px, py) + pi / 5.0) % (tau / 5.0) - pi / 5.0)
    radius = np.sqrt(px * px + py * py)
    arm = FACE_H / 18.0 / (np.cos(angle) + 3.0776835 * np.sin(angle))
    gap = radius - arm
    tuck = -0.00016 * bell(gap / 0.00113) + 0.000083 * bell((gap - 0.001873) / 0.00117)
    puckering = 0.000061 * np.cos(21.0 * angle + 31.0 * x) * np.sin(827.0 * radius)
    return tuck + puckering * bell((gap - 0.00084) / 0.00274)


def lift(x, y, d=0.0):
    a = x / R
    # A small tension trough follows the row of machine stitching.
    edge = np.minimum(OUT_H * 0.5 - np.abs(y), OUT_W * 0.5 - np.abs(x))
    seam = bell((edge - 0.00413) / 0.00081)
    taper = 0.00162 + 0.000392 * f(edge, 0.001, 0.008) - 0.000284 * seam
    taper += 0.000112 * np.sin(331.0 * x + 207.0 * y) * np.cos(97.0 * y - 39.0 * x)
    taper += 0.000173 * np.sin(167.0 * x - 64.0 * y) * np.sin(144.0 * y + 139.0 * x)
    taper += pressure(x, y)
    radial = grid(np.sin(a), 0.0, np.cos(a))
    return sleeve(a, y) + (d + taper)[..., None] * radial


def patch_frame():
    """World centre frame (X right, Y up, Z above cloth) and cut dimensions."""
    centre = lift(0.0, 0.0)
    # Average over the embroidered disc, not a local ripple under the needle.
    step = 0.031
    ground = lambda x, y: lift(x, y, -pressure(x, y))
    x = unit(ground(step, 0.0) - ground(-step, 0.0))
    y = unit(ground(0.0, step) - ground(0.0, -step))
    return ROOT_L @ outside(centre, np.cross(x, y), y), OUT_W, OUT_H


def rim_path(inset, n=77):
    w = OUT_W * 0.5 - inset
    h = OUT_H * 0.5 - inset
    r = OUT_R - inset
    p, k = rounded([(-w, -h), (w, -h), (w, h), (-w, h)], r, 27)
    # Endpoints of the corner fillets already belong to adjacent lines.
    segments = []
    axes = []
    for j in range(4):
        segments.extend([p[j], np.linspace(p[j, -1], p[(j + 1) % 4, 0], n)[1:-1]])
        axes.extend([k[j], np.tile(k[j, -1], (n - 2, 1))])
    return np.concatenate(segments + [p[0, :1]]), np.concatenate(axes + [k[0, :1]])


def braid(p, n, r, uv=None, density=6):
    """Parallel curved threads, with smoothly varying radius and attitude."""
    length, rows = p.shape[:2]
    tangent = unit(np.gradient(p, axis=1))
    across = unit(np.cross(tangent, n))
    up = np.cross(across, tangent)
    t = np.arange(density) * tau / density
    q = up[:, :, None] * np.cos(t)[None, :, None] + across[:, :, None] * np.sin(t)[None, :, None]
    xyz = p[:, :, None] + q * np.broadcast_to(np.asarray(r), p.shape[:2])[:, :, None, None]
    idx = np.arange(length)[:, None, None] * (rows * density) + gridcols(density, rows, True)[None]
    if uv is None:
        uv = pair(np.arange(rows)[None, :, None] * 0.000281, t[None, None, :] * 0.000131)
        uv = np.broadcast_to(uv, xyz.shape[:3] + (2,))
    else:
        uv = np.broadcast_to(uv[:, :, None], xyz.shape[:3] + (2,))
    occlusion = 0.92 + 0.078 * np.cos(t)
    return Shape(xyz, idx, q, uv, np.broadcast_to(occlusion, xyz.shape[:-1]))


def faceplate(d):
    t = np.linspace(-1.0, 1.0, 177)[:, None]
    u = np.linspace(-1.0, 1.0, 257)[None, :]

    def layer(width, height, r, offset):
        y = t * height * 0.5
        a = np.maximum(0.0, np.abs(y) - height * 0.5 + r)
        x = u * (width * 0.5 - r + np.sqrt(np.maximum(0.0, r * r - a * a)))
        return lift(x, y, offset), pair(x, y)

    p, uv = layer(OUT_W, OUT_H, OUT_R, 0.0)
    d.add(CATALOG, Shape(p, gridcols(p.shape[1], p.shape[0]), smoothn(p), uv))
    outline, k = rim_path(0.0)

    def contour(delta, h):
        xy = outline[None, :] + k[None, :] * v(delta)[:, None, None]
        q = lift(xy[..., 0], xy[..., 1], v(h)[:, None])
        return Shape(q, gridcols(q.shape[1], q.shape[0]), smoothn(q, True), xy)

    # The border wraps the edge rather than floating off its substrate.
    d.add(
        BOUND,
        contour(
            [
                -0.0041,
                -0.002,
                -0.00035,
                0.00003,
                0.00017,
                -0.00006,
                -0.00041,
                -0.0017,
                -0.00297,
                -0.00327,
            ],
            [
                -0.00281,
                -0.00257,
                -0.00214,
                -0.00119,
                0.00024,
                0.00102,
                0.00136,
                0.00164,
                0.00121,
                -0.00027,
            ],
        ),
    )
    d.add(
        PRESS,
        contour(
            [-0.00024, 0.0013, 0.0021, 0.0036, 0.0051],
            [-0.00171, -0.00137, -0.00169, -0.00229, -0.00349],
        ),
    )
    contour_c = distances(outline)
    count = round(contour_c[-1] / 0.000343)
    seeds = np.linspace(0.0, contour_c[-1], count, endpoint=False)
    m = np.linspace(0.0, 1.0, 11)
    dt = seeds[:, None] + 0.00039 * m[None, :] + 0.000037 * np.sin(732.0 * seeds[:, None])
    axis = unit(pair(*(np.interp(dt, contour_c, q, period=contour_c[-1]) for q in k.T)))
    path = pair(*(np.interp(dt, contour_c, q, period=contour_c[-1]) for q in outline.T))
    z = field(
        m,
        [
            (0.0, -0.00123),
            (0.141, 0.00039),
            (0.31, 0.00134),
            (0.55, 0.00173),
            (0.73, 0.00161),
            (0.89, 0.00119),
            (1.0, -0.00018),
        ],
    )
    xy = path + axis * (0.000183 - 0.003481 * (0.5 - 0.5 * np.cos(pi * m)))[None, :, None]
    px, py = xy[..., 0], xy[..., 1]
    normal = grid(np.sin(px / R), 0.0, np.cos(px / R))
    d.add(OVERCAST, braid(lift(px, py, z[None]), normal, 0.000183))
    for k0, r, h, key in [
        (0.00337, 0.000293, 0.000271, BOUND),
        (0.00371, 0.000121, 0.00016, BINDER),
        (0.00571, 0.000231, 0.00003, BOUND),
    ]:
        path, _ = rim_path(k0, 213)
        d.add(key, pipe(lift(path[:, 0], path[:, 1], h), r, 6))
    for k0, key, step, size, offset in [
        (0.00428, BINDER, 0.00174, 0.000146, 0.00011),
        (0.00522, REEF, 0.00162, 0.000126, 0.000062),
        (0.00139, BOUND, 0.00272, 0.00014, 0.00179),
    ]:
        p, _ = rim_path(k0, 119)
        n = grid(np.sin(p[:, 0] / R), 0.0, np.cos(p[:, 0] / R))
        d.add(key, threadway(lift(p[:, 0], p[:, 1], offset), size, n, 0.000127, step, 0.76))


def stars(d):
    # All twelve stars have the same upright orientation. The points are actual
    # relief made from a backing thread and five banks of transverse stitches.
    radius = FACE_H / 18.0
    inner = sin(pi / 10) / sin(3 * pi / 10)
    l = inner * cos(pi / 5)
    half = inner * sin(pi / 5)
    a = np.repeat(np.arange(12) * tau / 12.0, 5)
    b = np.tile(np.arange(5) * tau / 5.0, 12)
    centre = pair(np.sin(a), np.cos(a)) * FACE_H / 3.0
    way = pair(np.sin(b), np.cos(b))
    cross = pair(np.cos(b), -np.sin(b))

    def place(fraction, transverse):
        span = np.minimum(fraction / l, (1.0 - fraction) / (1.0 - l)) * half
        return centre[:, None, None] + radius * (
            fraction[..., None] * way[:, None, None]
            + (span * transverse)[..., None] * cross[:, None, None]
        )

    i = np.r_[np.linspace(0.00011, l, 4)[:-1], np.linspace(l, 0.99991, 7)]
    j = np.linspace(-1.0, 1.0, 9)
    xy = place(i[None, :, None], j[None, None, :])
    height = (
        0.000166
        + 0.000219 * np.cos(j[None, None, :] * pi * 0.5)
        + 0.000119 * (1.0 - i[None, :, None])
    )
    p = lift(xy[..., 0], xy[..., 1], height)
    n = grid(np.sin(xy[..., 0] / R), 0.0, np.cos(xy[..., 0] / R))
    idx = np.arange(60)[:, None, None] * (len(i) * len(j)) + gridcols(len(j), len(i))[None]
    d.add(STAR_GROUND, Shape(p, idx, n, xy))
    rng = np.random.default_rng(5993)
    s = np.linspace(0.021, 0.989, 23)[None, :, None] + rng.uniform(-0.0031, 0.0031, (60, 23, 1))
    w = np.linspace(-1.026, 1.026, 9)[None, None, :]
    xy = place(s + 0.007 * w, w)
    glint = 0.000028 * np.sin(np.arange(60)[:, None, None] * 2.11 + 127.0 * s) + 0.000011 * np.sin(
        13.0 * w + 71.0 * s
    )
    # The ends go back into the cloth, so the embroideries stay sewn down
    # even when the camera travels past the silhouette of the sleeve.
    h = (
        0.000274
        + 0.000291 * np.cos(w * pi * 0.5)
        + 0.000151 * (1.0 - s)
        + glint
        - 0.000391 * np.abs(w) ** 11
    )
    p = lift(xy[..., 0], xy[..., 1], h)
    n = grid(np.sin(xy[..., 0] / R), 0.0, np.cos(xy[..., 0] / R))
    rw = 0.000146 - 0.000033 * w * w + glint * 0.34
    d.add(STAR_SILK, braid(p.reshape(-1, 9, 3), n.reshape(-1, 9, 3), rw.reshape(-1, 9)))
    # A running stitch binds the satin banks. Each star takes its own
    # closed loop, placed lower than the highlights on the laid threads.
    corner = np.arange(11) * pi / 5.0
    anchors = (
        pair(np.sin(corner), np.cos(corner))
        * radius
        * np.where(np.arange(11) % 2, inner, 1.0)[:, None]
    )
    t = np.linspace(0.0, 1.0, 11, endpoint=False)[None, :, None]
    edge = (anchors[:-1, None] + (anchors[1:] - anchors[:-1])[:, None] * t).reshape(-1, 2)
    xy = centre[::5, None] + np.r_[edge, edge[:1]][None]
    d.add(
        STAR_GROUND,
        braid(
            lift(xy[..., 0], xy[..., 1], 0.000081),
            grid(np.sin(xy[..., 0] / R), 0.0, np.cos(xy[..., 0] / R)),
            0.000123,
            density=5,
        ),
    )
    # An underlay also covers the exposed side of every point.
    xy0 = centre[:, None] + way[:, None] * radius * v([0.0, 1.0])[:, None]
    d.add(
        STAR_GROUND,
        braid(
            lift(xy0[..., 0], xy0[..., 1], 0.000201),
            grid(np.sin(xy0[..., 0] / R), 0.0, np.cos(xy0[..., 0] / R)),
            0.000106,
        ),
    )


def nap(d):
    rng = np.random.default_rng(77)
    path, k = rim_path(0.00151)
    index = rng.integers(len(path), size=221)
    p = path[index, None]
    n = k[index, None]
    t = pair(-n[..., 1], n[..., 0])
    x = np.linspace(0.0, 1.0, 5)[None, :, None]
    xy = (
        p
        + n * x * rng.uniform(-0.00057, 0.00159, (len(index), 1, 1))
        + t * x * rng.uniform(-0.0014, 0.0014, (len(index), 1, 1))
    )
    h = 0.00157 + np.sin(x[:, :, 0] * 2.41) * rng.uniform(0.00022, 0.00085, (len(index), 1))
    n = grid(np.sin(xy[..., 0] / R), 0.0, np.cos(xy[..., 0] / R))
    d.add(
        FIBRE,
        braid(lift(xy[..., 0], xy[..., 1], h), n, 0.000037 * (1.0 - 0.81 * x[:, :, 0]), density=3),
    )

    # Loose ends of the weft and the occasional stray gold filament. The
    # tips taper to a few microns, without a camera-facing particle layer.
    for raised, total, tint in [(False, 387, FIBRE), (True, 138, GILT)]:
        u = np.linspace(0.0, 1.0, 6)[None, :]
        angle = rng.uniform(0.0, tau, (total, 1))
        if raised:
            sector = rng.integers(12, size=(total, 1)) * tau / 12.0
            a = angle
            fold = np.abs((a + pi / 5.0) % (tau / 5.0) - pi / 5.0)
            rr = FACE_H / 18.0 / (np.cos(fold) + 3.07768 * np.sin(fold))
            cx = np.sin(sector) * FACE_H / 3.0 + rr * np.sin(a)
            cy = np.cos(sector) * FACE_H / 3.0 + rr * np.cos(a)
            sz = rng.uniform(0.00029, 0.00081, (total, 1))
        else:
            cx = rng.uniform(-FACE_W / 2.0, FACE_W / 2.0, (total, 1))
            cy = rng.uniform(-FACE_H / 2.0, FACE_H / 2.0, (total, 1))
            sz = rng.uniform(0.00059, 0.00171, (total, 1))
        angle = angle + rng.uniform(-0.731, 0.761, (total, 1)) * u
        x = cx + sz * np.sin(angle) * u
        y = cy + sz * np.cos(angle) * u
        height = (0.00014 if raised else -0.00011) + np.sin(u * 2.7) * rng.uniform(
            0.000213, 0.000437, (total, 1)
        )
        d.add(
            tint,
            braid(
                lift(x, y, height),
                grid(np.sin(x / R), 0.0, np.cos(x / R)),
                0.000031 * (1.0 - 0.821 * u),
                density=3,
            ),
        )


@lru_cache(1)
def patch():
    d = Dress()
    faceplate(d)
    stars(d)
    nap(d)
    return d.finish()


def embroider(s):
    for surface, mesh in patch():
        s.add(mesh, ROOT_L, surface)
