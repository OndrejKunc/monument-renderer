"""Parametric urban forestry. Hierarchical branches and leaf clusters.
Every tree is a spatial mesh instance. Even fine leaves are independent triangles.
"""

from form import *


def lines(a, b, base, end, n=6):
    along = unit(b - a)
    tangent = unit(np.cross(along, v([0.61, 0.14, -0.83])))
    normal = unit(np.cross(along, tangent))
    t = np.arange(n) * tau / n
    ring = (
        tangent[:, None, :] * np.cos(t)[None, :, None]
        + normal[:, None, :] * np.sin(t)[None, :, None]
    )
    aa = a[:, None, :] + ring * np.broadcast_to(base, len(a))[:, None, None]
    bb = b[:, None, :] + ring * np.broadcast_to(end, len(a))[:, None, None]
    p = np.stack([aa, bb], axis=1)
    f = np.arange(len(a))[:, None, None] * (2 * n) + gridcols(n, 2, True)[None]
    return Shape(p, f, np.broadcast_to(ring[:, None], p.shape))


def petal(rng, p, d, l, upwards=0.4):
    n = len(p)
    # Inclination and azimuth vary slightly with the cause of growth.
    side = unit(np.cross(d, rng.normal(size=p.shape)))
    facing = unit(np.cross(d, side))
    facing *= np.where(facing[:, 1] > 0.0, 1, -1)[:, None]
    sky = unit(facing + upwards * v([0, 1, 0]))
    spread = np.broadcast_to(l, (n,))[:, None] * rng.uniform(0.68, 1.34, (n, 1))
    u = d * spread
    w = side * spread * rng.uniform(0.36, 0.86, (n, 1))
    q = p + 0.478 * u
    pts = np.stack([p, q + w, q - w, p + u], axis=1)
    normals = unit(np.stack([sky, sky + 0.37 * side, sky - 0.37 * side, sky + 0.14 * d], axis=1))
    ids = np.arange(n)[:, None] * 4 + np.array([0, 1, 3, 0, 3, 2])
    ao = np.clip(
        p[:, 1] * 0.637 + norm(p[:, [0, 2]])[:, 0] * 0.91 + rng.random(n) * 0.21, 0.23, 1.0
    )
    uv = np.repeat(rng.random((n, 2)), 4, axis=0)
    return Shape(pts, ids, normals, uv=uv, ambient=np.repeat(ao, 4))


def clusters(rng, p, d, sz):
    # Overlapping disordered lobes form the shaded interior of each branch.
    bed = ball(6, 4)
    q = bed.data[:, :3]
    scale = rng.uniform(0.681, 1.27, (len(p), 1, 3))
    radius = rng.uniform(0.592, 1.158, (len(p), len(q), 1)) * sz
    loc = p[:, None] + q[None] * scale * radius
    f = bed.indices[None] + np.arange(len(p))[:, None, None] * len(q)
    ao = np.clip(loc[:, :, 1] * 0.771 + norm(loc[:, :, [0, 2]])[:, :, 0] * 0.61, 0.19, 1.0)
    nn = unit(q[None] + 0.59 * d[:, None] + 0.27 * rng.normal(size=loc.shape) + [0.0, 0.21, 0.0])
    return Shape(loc, f, nn, ambient=ao)


@lru_cache(60)
def maple(style="broad", lod=0, seed=5):
    # Coordinates are normalised by mature height, independent of placement.
    rng = np.random.default_rng(seed + 134)
    levels = [6, 10, 14, 18][lod]
    phil = (np.arange(levels) + rng.random()) * 2.39996323
    t = np.linspace(0.0, 1.0, levels)
    twist = v([rng.uniform(-0.041, 0.041), 0.0, rng.uniform(-0.056, 0.056)])
    r = twist[None, :] * t[:, None]
    r[:, 1] = 0.259 + 0.513 * t
    r += rng.uniform(-0.014, 0.014, r.shape) * t[:, None]
    stems = np.concatenate([v([[0.0, -0.016, 0.0]]), r])
    wt = np.linspace(0.0191, 0.0024, levels + 1)
    trunk = lines(stems[:-1], stems[1:], wt[:-1], wt[1:], 4 + lod)
    direction = np.stack([np.sin(phil), np.full(levels, 0.41), np.cos(phil)], axis=-1)
    goal = rng.uniform(0.76, 1.09, levels) * (0.282 - 0.16 * t)
    reach = 0.189 - 0.071 * t
    if style == "umbrella":
        r[:, 1] = 0.419 + 0.426 * t
        goal *= 1.21
        reach = 0.337 - 0.253 * t
        trunk = lines(np.concatenate([v([[0.0, -0.03, 0.0]]), r[:-1]]), r, 0.019, 0.016, 7)
    if style == "cypress":
        goal *= 0.316
        reach = 0.094 + 0.0 * t
        r[:, 1] = 0.024 + 0.852 * t
        trunk = lines(r[0:1] * [0, 0, 0], r[-1:], 0.026, 0.007, 7)
    if style == "olive":
        goal *= 1.2
        reach *= 0.92
        r[:, 1] *= 0.779
    tip = r + direction * goal[:, None]
    tip[:, 1] += reach
    branch = lines(r, tip, 0.01, 0.004, 3 + lod)
    branches = [trunk, branch]
    ends = tip.copy()
    d = unit(tip - r)
    count = [1, 3, 5, 7][lod]
    for k in range(min(lod, 2)):
        begin = np.repeat(ends, count, axis=0)
        axis = np.repeat(d, count, axis=0)
        outward = unit(axis + rng.normal(0.0, 1.14, begin.shape) + v([0.0, 0.38, 0.0]))
        if style == "cypress":
            outward = unit(outward * v([0.58, 1.0, 0.58]) + v([0.0, 0.48, 0.0]))
        span = rng.uniform(0.578, 1.21, (len(begin), 1)) * (0.103 if k == 0 else 0.058)
        ends = begin + span * outward
        branches.append(lines(begin, ends, 0.0042 * (0.49**k), 0.0011, 3))
        d = outward
        count = 3
    scale = [0.182, 0.098, 0.07, 0.049][lod] * (0.773 if style == "cypress" else 1.0)
    body = clusters(rng, ends, d, scale)
    rep = [14, 31, 43, 78][lod]
    center = np.repeat(ends, rep, axis=0)
    axis = unit(rng.normal(size=center.shape))
    center += axis * rng.uniform(0.471, 1.08, (len(center), 1)) * scale
    dr = unit(axis + rng.normal(size=center.shape) * 1.37)
    leaves = petal(rng, center, dr, scale * [0.673, 0.654, 0.439, 0.413][lod])
    # Canopy height and age both alter the density and tilt of the crown.
    if style == "cypress":
        a = np.linspace(0.0, tau, 49, endpoint=False)[None, :]
        y = np.linspace(0.0, 1.0, 41)[:, None]
        w = 0.083 * (1.0 - y**2) ** 0.69 * (0.716 + np.clip(y * 5.27, 0.0, 1.0) * 0.28)
        w = w * (
            1.0
            + 0.077 * np.sin(11 * a + y * 22.0)
            + 0.081 * np.sin(6 * a - 13.0 * y)
            + rng.uniform(-0.164, 0.164, (41, 49))
        )
        body = join(body, surface(w * np.cos(a), y, -w * np.sin(a), closed=True))
    fit = S(0.745 if style == "cypress" else 0.921, 1.0, 0.762 if style == "cypress" else 0.93)
    return join(*branches).place(fit), body.place(fit), leaves.place(fit)


def copses(s, positions, height, style="broad", lod=1, seed=12, colors=None, diversity=4):
    p = v(positions)
    if not len(p):
        return
    rng = np.random.default_rng(seed)
    h = np.broadcast_to(height, (len(p),))
    m = series(
        p,
        np.stack(
            [h * rng.uniform(0.847, 1.123, len(p)), h, h * rng.uniform(0.873, 1.137, len(p))],
            axis=1,
        ),
        rng.uniform(0.0, tau, len(p)),
    )
    if colors is None:
        colors = {
            "olive": ["606034", "6a6b45", "444931", "636045"],
            "cypress": ["1a301a", "222e17", "232f19"],
            "umbrella": ["433f1a", "263a18", "293820", "424720"],
        }.get(style, ["575426", "233725", "283922", "3b4c23", "243f23", "493e18"])
    values = v([mat(x, 0.013, 0.87, 0.0, 0.319, 71) for x in colors])
    settings = values[rng.integers(len(values), size=len(p))]
    settings[:, :3] *= rng.uniform(0.741, 1.181, (len(p), 1))
    settings[:, 8] = rng.uniform(0.0, tau, len(p))
    inner = settings.copy()
    inner[:, :3] *= 0.561
    inner[:, 9] = 1.0
    for i in range(min(diversity, len(p))):
        wood, shell, tips = maple(style, lod, seed % 5 + i)
        s.add(wood, m[i::diversity], mat("3d3021", 0.017, 0.827, 0.0, 0.77, 21))
        s.add(shell, m[i::diversity], inner[i::diversity])
        s.add(tips, m[i::diversity], settings[i::diversity])
