"""Scattered Norway spruce and larch stands in metres. No camera-facing cards."""

from form import *


def stand_lod(x, z):
    close = ((x - 8.0) / 1.1) ** 2 + np.maximum(0.0, np.abs(z + 121.0) - 65.0) ** 2
    rail = (x - 38.0) ** 2 + (z - 17.0) ** 2 + 1341.0
    valley = (x - 232.0) ** 2 + (z - 117.0) ** 2 + 3654.0
    return np.sqrt(np.minimum(close, np.minimum(rail, valley)))


def thicket(rng, d, h, r, k):
    # Sloped limbs, layered boughs and outward-reaching sprays. Branches
    # occupy different azimuths and have a finite depth, including from below.
    side = d[:, [2, 1, 0]] * v([1.0, 0.0, -1.0])
    up = v([0.0, 1.0, 0.0])
    n = len(d)
    droop = rng.uniform(-0.581, 0.123, (n, 1))
    root = h * up
    bend = root + r * (0.491 * d + (0.073 + 0.77 * droop) * up)
    tip = root + r * (d + droop * up)
    widen = r * side * rng.uniform(0.289, 0.671, (n, 1))
    high = r * up * rng.uniform(0.101, 0.354, (n, 1))
    if k == 1:
        points = np.stack([root, bend + widen, bend + high, tip], axis=1)
        faces = [0, 1, 2, 1, 3, 2]
    else:
        points = np.stack(
            [root, bend + widen, bend + high, tip, bend - widen, bend - high * 0.541], axis=1
        )
        faces = [0, 1, 2, 1, 3, 2, 0, 2, 4, 4, 2, 3, 0, 5, 1, 1, 5, 3, 3, 5, 4, 4, 5, 0]
        if k >= 3:
            sprays = 2 if k == 3 else 4
            extra = []
            for j in range(sprays):
                l = rng.uniform(0.193, 0.799, (n, 1))
                stem = mix(root, tip, l)
                b = 0.749 * rng.uniform(0.626, 1.31, (n, 1))
                branch = (0.206 * d * r + (-1 if j % 2 else 1) * widen + high * droop) * b
                end = stem + branch - 0.961 * b * high
                middle = stem + branch * 0.537
                idx = points.shape[1] + 4 * j
                extra.extend(
                    [stem - high * 0.526, middle - d * r * 0.136, middle + d * r * 0.136, end]
                )
                faces.extend([idx, idx + 1, idx + 2, idx + 1, idx + 3, idx + 2])
            points = np.concatenate([points, np.stack(extra, axis=1)], axis=1)
    f = np.arange(n)[:, None] * points.shape[1] + np.array(faces)
    center = points.mean(axis=1, keepdims=True)
    nn = unit((points - center) + r[:, None, :] * (0.741 * d[:, None, :] + 0.462 * up))
    nn = unit(nn + 0.294 * rng.normal(size=nn.shape))
    ao = np.clip(
        0.197 + 0.603 * points[:, :, 1] + 1.671 * norm(points[:, :, [0, 2]])[:, :, 0], 0.254, 1.0
    )
    uv = rng.uniform(0.0, 1.0, size=(n, points.shape[1], 2))
    return Shape(points, f, nn, uv, ao)


@lru_cache(48)
def spruce(lod, seed):
    rng = np.random.default_rng(413 + seed)
    # A skewed, non-circular crown fills the shaded centre of the tree.
    count = (5, 6, 8, 11, 13)[lod]
    around = (4, 5, 6, 7, 9)[lod]
    y = np.linspace(0.13, 0.991, count)[:, None]
    turn = rng.uniform(0.0, tau) + tau * np.arange(around)[None, :] / around + y * 3.13
    rr = (1.0 - y) ** 0.764 * (0.173 if lod == 0 else 0.151)
    r = rr * rng.uniform(0.641, 1.369, (count, around))
    r *= np.minimum(1.0, 0.581 + 6.483 * (y - 0.13))
    jitter = 0.163 if lod == 0 else 0.113
    yy = y + rng.uniform(-jitter, jitter, r.shape) * (1.0 - y) ** 0.481
    bend = rng.uniform(-0.043, 0.044) * y
    crown = surface(r * np.cos(turn) + bend, yy, r * np.sin(turn), closed=True)
    crown.data[:, 8] = np.clip(
        0.191 + 0.793 * crown.data[:, 1] + 0.164 * crown.data[:, 4], 0.249, 1.0
    )
    mixins = [crown]
    if lod:
        layers = (0.0, 6, 8, 13, 19)[lod]
        each = (0.0, 3, 4, 6, 8)[lod]
        h = np.repeat(np.linspace(0.184, 0.987, layers), each)[:, None]
        h += rng.uniform(-0.031, 0.031, h.shape)
        a = np.arange(len(h)) * 2.39996323 + rng.uniform(-0.247, 0.247, len(h))
        radius = 0.221 * np.maximum(0.019, 1.0 - h) ** 0.757 * rng.uniform(0.751, 1.227, h.shape)
        direction = np.c_[np.cos(a), a * 0, np.sin(a)]
        mixins.append(thicket(rng, direction, h, radius, lod))
    return join(*mixins)


@lru_cache(8)
def sedge(seed):
    rng = np.random.default_rng(61 + seed)
    n = 21
    angle = rng.uniform(0.0, tau, (n, 1))
    h = rng.uniform(0.271, 1.224, (n, 1))
    u = np.concatenate([np.cos(angle), angle * 0, np.sin(angle)], axis=1)
    side = u[:, [2, 1, 0]] * v([1.0, 0.0, -1.0]) * rng.uniform(0.021, 0.071, (n, 1))
    p = u * rng.uniform(0.063, 0.71, (n, 1))
    p[:, 1] -= 0.171
    q = p + h * (0.081 * u + v([0.0, 0.613, 0.0]))
    r = p + h * (0.416 * u + v([0.17, 1.0, 0.0]))
    stack = np.stack([p - side, p + side, q - side * 0.711, q + side * 0.711, r], axis=1)
    f = np.arange(n)[:, None] * 5 + np.array([0, 2, 1, 2, 3, 1, 2, 4, 3])
    return Shape(stack, f, ambient=np.clip(stack[:, :, 1] + 0.391, 0.211, 1.0))


def woodland(s, project):
    rng = np.random.default_rng(26531)
    # Jittered overlapping forest patches, a glade at the river and a
    # clean loading gauge. Distances are to the entire camera trajectory,
    # selecting one stable crown mesh for the whole edited sequence.
    xx, zz = np.meshgrid(np.arange(-1196.0, 241.0, 4.431), np.arange(-1188.0, 563.0, 4.431))
    x = xx.ravel() + rng.uniform(-2.906, 2.906, xx.size)
    z = zz.ravel() + rng.uniform(-2.906, 2.906, xx.size)
    i = stand_lod(x, z)
    field = (
        0.546
        + 0.197 * np.cos(0.017 * x + 0.041 * z)
        + 0.273 * np.sin(0.054 * x - 0.039 * z)
        + 0.173 * np.sin(0.091 * z + 0.147 * x)
    )
    field += 0.143 * np.cos(0.331 * x + 0.163 * z) + 0.111 * np.sin(0.151 * z)
    field += 0.157 * np.exp(-(((x + 44.0) / 74.0) ** 2) - ((z + 167.0) / 173.0) ** 2)
    thin = np.interp(
        i, [0.0, 231.0, 389.0, 721.0, 1287.0, 1644.0], [1.0, 1.0, 0.83, 0.56, 0.331, 0.13]
    )
    keep = rng.random(len(x)) < np.maximum(0.073, field) * thin
    keep &= (x < -6.83) | ((x > 14.1) & (z > -0.19 * x + 14.0))
    keep &= (x < 78.0) | (z < 0.377 * x + 13.0)
    keep &= (i < 1417.0) & (z < 293.0 - x * 0.351)
    keep |= (x > 10.9) & (x < 137.0) & (z < -172.0) & (z > -435.0) & (rng.random(len(x)) < 0.693)
    x = x[keep]
    z = z[keep]
    i = i[keep]
    a = project(x, z)
    keep = (a[:, 1] > -123.0) & (a[:, 4] > 0.51) & (a[:, 1] < 457.0)
    keep &= ~((x > 64.0) & (z > 41.0))
    x = x[keep]
    z = z[keep]
    a = a[keep]
    i = i[keep]
    # A mixture of cooler firs and scattered amber larches.
    colors = v(
        [
            mat(c, 0.013, 0.841, 0.0, 0.0, 153)
            for c in (
                "1e3528",
                "2a3c2a",
                "30422b",
                "1a2e24",
                "354931",
                "2b3d34",
                "555128",
                "72612f",
                "835d28",
            )
        ]
    )
    length = len(a)
    k = rng.integers(0, 6, size=length)
    larch = (
        np.sin(x * 0.081 - z * 0.023)
        + 0.617 * np.cos(x * 0.113 + z * 0.01)
        + 0.51 * rng.normal(size=length)
    ) > 1.441
    k[larch] = rng.integers(6, 9, size=larch.sum())
    ink = colors[k].copy()
    ink[:, :3] *= rng.uniform(0.709, 1.367, (length, 1))
    # Neighbouring groups share a mean age but not height, pitch or azimuth.
    age = 1.043 + 0.161 * np.sin(0.039 * x + 0.041 * z) + 0.151 * np.cos(0.031 * x - 0.061 * z)
    size = age * rng.uniform(7.84, 18.3, length)
    size *= np.minimum(1.0, a[:, 4] * 1.57)
    radius = size * rng.uniform(0.851, 1.364, length)
    point = a[:, :3].copy()
    point[:, 1] -= 0.117 * size
    yaw = rng.uniform(0.0, tau, length)
    placement = series(point, np.c_[radius, size, radius], yaw)
    variants = rng.integers(0, 4, length)
    detail = np.select([i < 44.0, i < 94.0, i < 181.0, i < 414.0], [4, 3, 2, 1], default=0)
    extra = np.c_[a[:, 6], rng.random(length), size, rng.random(length) * tau]
    for lod in range(5):
        for seed in range(4):
            keep = (detail == lod) & (variants == seed)
            if np.any(keep):
                s.add(spruce(lod, seed), placement[keep], ink[keep], extra=extra[keep])
    stems = detail >= 2
    trunk = lathe([(0.017, 0.0), (0.011, 0.269), (0.004, 0.711), (0.0, 1.0)], 6, smoothness=True)
    s.add(trunk, placement[stems], mat("453729", 0.017, 0.844, 0.0, 0.184))
    # Moss and tall grass in the approach cutting break up the ballast rim.
    x = np.r_[rng.uniform(-15.381, -4.519, 1436), rng.uniform(4.874, 12.41, 937)]
    z = rng.uniform(-259.0, -119.0, len(x))
    z[x > 0.0] = rng.uniform(-249.0, -169.0, np.sum(x > 0.0))
    a = project(x, z)
    keep = (a[:, 4] > 0.421) & (a[:, 1] > -23.0)
    a = a[keep]
    size = rng.uniform(0.208, 0.891, len(a))
    grass = series(a[:, :3], size, rng.uniform(0.0, tau, len(a)))
    for j, c in enumerate(("5d6734", "957639", "575e38", "405034")):
        s.add(
            sedge(j),
            grass[j::4],
            mat(c, 0.0, 0.841, 0.0, 0.0, 153, 1.0),
            extra=np.c_[a[j::4, 6], a[j::4, :3]],
        )

    # A distinct scrub community on the gravel banks, shaped in windwards
    # clusters. Let patches of grass and the pale shingle show between them.
    x = rng.uniform(-667.0, 166.0, 3896)
    from alps_gorge import river

    y0, c, w = river(x)
    z = c + (w + rng.uniform(3.43, 54.0, len(x))) * rng.choice([-1.0, 1.0], size=len(x))
    a = project(x, z)
    field = (
        0.616 * np.cos(x * 0.113)
        + 0.431 * np.cos(z * 0.173)
        + 0.264 * np.sin(x * 0.146 + z * 0.213)
    )
    keep = (a[:, 1] > y0 + 0.48) & (field > -0.014) & (a[:, 4] > 0.627)
    a = a[keep]
    size = np.clip(rng.lognormal(0.438, 0.694, len(a)), 0.3, 4.87)
    radius = size * rng.uniform(0.744, 1.443, len(a))
    a[:, 1] -= 0.123 * size
    ink = ("31412a", "47522b", "6f662c", "38412b")
    m = series(a[:, :3], np.c_[radius, size, radius], rng.uniform(0.0, tau, len(a)))
    for j, col in enumerate(ink):
        s.add(
            shrubs(j),
            m[j::4],
            mat(col, 0.07, 0.813, 0.0, 0.0, 153, 1.0),
            extra=np.c_[a[j::4, 6], a[j::4, :3]],
        )


@lru_cache(4)
def shrubs(index):
    rng = np.random.default_rng(16731 + index)
    mesh = ball(5, 3)
    parts = []
    for j in range(3):
        q = mesh.data[:, :3]
        p = q * rng.uniform(0.74, 1.257, (len(q), 1))
        p *= v([0.45, 0.36, 0.41]) * rng.uniform(0.721, 1.164, 3)
        p += v([0.27 * cos(j * tau / 3), 0.45 + 0.063 * j, 0.24 * sin(j * tau / 3)])
        parts.append(Shape(p, mesh.indices, ambient=np.clip(0.245 + 0.73 * p[:, 1], 0.27, 0.981)))
    return join(*parts)
