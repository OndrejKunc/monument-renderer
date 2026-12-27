"""Layered mangrove, palms and grassland. The tree library is all solid
geometry, down to the folded tips and split pinnae of the palm leaves.
"""

from functools import lru_cache

import numpy as np
from scipy.spatial import Delaunay, cKDTree

from form import Shape, join, mat, series, v, unit, I
from shore_site import boundary, grain, ease, sample_area

TAU = 2.0 * np.pi


def crown(rng, x, y, z, width, height, segments, bands):
    # Windward edges grow lower. Each species has an irregular lateral
    # silhouette and 3D lobes rather than a single ellipsoidal crown.
    phase = rng.random() * TAU
    tone = rng.uniform(0.72, 1.17)
    tip = np.array([rng.normal(0, 0.15), 0.98, rng.normal(0, 0.17)])
    pos = [tip]
    normals = [[0.0, 1.0, 0.0]]
    ao = [1.0]
    for layer in range(bands):
        t = np.arange(segments) * TAU / segments + phase + layer * 0.37
        r = rng.uniform(0.73, 1.23, segments)
        if bands == 2 and layer == 0:
            r *= 0.791
        dy = 0.48 - 0.88 * layer if bands == 2 else 0.02
        h = dy + rng.uniform(-0.347, 0.217, segments)
        tilt = (0.86 if not layer else 0.19) + 0.23 * h
        for a, b, c, g in zip(np.cos(t) * r, np.sin(t) * r, h, tilt):
            pos.append([a, c, b])
            normals.append([a, g, b])
            ao.append(rng.uniform(0.79, 1.11) * (0.93 if not layer else 0.611))
    pos.append([-0.07, -0.97, 0.05])
    normals.append([0.0, -1.0, 0.0])
    ao.append(0.19)
    faces = []
    for i in range(segments):
        a, b = i + 1, (i + 1) % segments + 1
        faces.append((0, b, a))
        if bands == 2:
            faces.extend([(a, b, b + segments), (b + segments, a + segments, a)])
            a += segments
            b += segments
        faces.append((len(pos) - 1, a, b))
    pos = v(pos) * v((width, height, width)) + v((x, y, z))
    uv = np.column_stack([np.full(len(pos), tone), pos[:, 1]])
    return Shape(pos, faces, n=unit(v(normals)), uv=uv, ambient=ao)


def stalk(a, b, base, tip, n=4):
    a, b = v(a), v(b)
    axis = unit(b - a)
    u = unit(np.cross(axis, v((0.0, 0.0, 1.0))))
    w = np.cross(axis, u)
    t = np.arange(n) * TAU / n
    ring = np.cos(t)[:, None] * u + np.sin(t)[:, None] * w
    pos = np.concatenate([a + base * ring, b + tip * ring])
    uv = np.column_stack([-np.ones(len(pos)), pos[:, 1]])
    ids = []
    for j in range(n):
        k = (j + 1) % n
        ids.extend([(j, k, k + n), (k + n, j + n, j)])
    return Shape(pos, ids, n=np.tile(ring, (2, 1)), uv=uv)


@lru_cache(None)
def mangrove(level, seed):
    rng = np.random.default_rng(1807 + seed * 3 + level)
    if level == 2:
        dome = crown(rng, 0.0, 0.798, 0.0, 1.08, 0.295, 5, 2)
        return join(dome, stalk((0.0, -0.071, 0.0), (0.0, 0.81, 0.0), 0.067, 0.041, 3))
    clumps = [crown(rng, 0.0, 0.82, 0.0, 0.93, 0.201, 7, 2)]
    branches = 3 if not level else 1
    skew = rng.random() * TAU
    for j in range(branches):
        t = skew + TAU * (j + rng.uniform(-0.12, 0.12)) / branches
        d = rng.uniform(0.51, 0.81)
        x, z = np.cos(t) * d, np.sin(t) * d
        y = rng.uniform(0.58, 0.814)
        clumps.append(
            crown(rng, x, y, z, rng.uniform(0.56, 0.81), rng.uniform(0.136, 0.22), 5, 2 - level)
        )
    foot = (0.0, -0.071, 0.0)
    clumps.append(stalk(foot, (0.0, 0.79, 0.016), 0.081, 0.031, 4 if level == 0 else 3))
    return join(*clumps)


@lru_cache(None)
def emergent(seed):
    # Small asymmetric sprays subdivide the sunlit outlines of the
    # large trees that pass behind the vertical stack in the aerial turn.
    rng = np.random.default_rng(87213 + seed)
    sprays = []
    a = rng.uniform(-1.6, 1.8)
    for k in range(4):
        t = a + k * 2.39
        d = rng.uniform(0.489, 0.957)
        x, z = np.cos(t) * d, np.sin(t) * d
        y = rng.uniform(0.736, 0.91)
        width = rng.uniform(0.231, 0.411)
        depth = rng.uniform(0.076, 0.146)
        sprays.append(crown(rng, x, y, z, width, depth, 5, 2))
    return join(*sprays)


@lru_cache(None)
def saltwood(seed):
    # The long coast is seen in silhouette against the water. Lower skirts
    # conceal isolated pole-like trunks and overlap the salt marsh below.
    rng = np.random.default_rng(seed + 8276)
    sprays = [crown(rng, 0.0, 0.411, 0.0, 1.121, 0.333, 5, 2)]
    phase = rng.random() * TAU
    for j in range(3):
        t = phase + j * 2.091
        d = rng.uniform(0.36, 0.79)
        x, z = np.cos(t) * d, np.sin(t) * d
        y = rng.uniform(0.771, 0.958)
        sprays.append(
            crown(rng, x, y, z, rng.uniform(0.433, 0.61), rng.uniform(0.107, 0.173), 4, 2)
        )
    return join(*sprays)


def coastal_edge(s, plan):
    # Smaller salt-tolerant groups along the inlet, below the main canopy.
    rng = np.random.default_rng(93517)
    q = sample_area((-592.0, 197.0), (-738.0, -133.0), 6.11, rng)
    x, z = q.T
    h, sea, wet, wood, clear = plan.land(x, z)
    eligible = (wet > 2.66) & (wet < 24.0) & (sea < 83.0) & (clear > 8.0)
    take = eligible & (rng.random(len(x)) < 0.819)
    roots = np.column_stack([x[take], h[take], z[take]])
    height = rng.uniform(3.71, 10.43, len(roots))
    size = height[:, None] * v([0.72, 1.0, 0.693])
    tops = [crown(rng, 0.0, 0.417, 0.0, 1.0, 0.571, 5, 2) for _ in range(7)]
    scatter(s, rng, roots, size, tops, mat("426635", kind=502, wear=0))


@lru_cache(None)
def palm(seed):
    rng = np.random.default_rng(seed + 617)
    lean = rng.uniform(0.42, 1.73)
    height = rng.uniform(9.46, 14.57)
    t = np.linspace(0.0, 1.0, 7)
    foot = np.column_stack(
        [
            lean * t * t + (t - 0.13) * 0.37,
            height * t - 0.26,
            0.43 * np.sin(t * rng.uniform(-2.2, 3.8)),
        ]
    )
    bunch = [
        stalk(a, b, 0.241 - 0.071 * u, 0.241 - 0.071 * (u + 0.17), 6)
        for a, b, u in zip(foot, foot[1:], t)
    ]
    top = foot[-1]
    phase = rng.random() * TAU
    # Young, tightly folded fronds form the spear. Older fronds droop past
    # horizontal and part into individual fingers at the outer edge.
    for i in range(14):
        angle = i * 2.39996323 + phase + rng.uniform(-0.116, 0.116)
        along = v([np.cos(angle), 0.0, np.sin(angle)])
        across = v([-np.sin(angle), 0.0, np.cos(angle)])
        strength = 1.0 - i / 13.0
        span = (1.87 + 1.93 * strength**0.5) * rng.uniform(0.87, 1.124)
        height = (4.31 * strength - 2.67) * rng.uniform(0.89, 1.21)
        pitch = (1.63 + 0.4 * strength) * rng.uniform(0.81, 1.27)
        if i < 2:
            span *= 0.59
            height += 1.17
        tone = rng.uniform(0.79, 1.141)
        pos = []
        st = []
        ao = []
        ids = []

        def point(x):
            return (
                top
                + along * (x * span)
                + across * (x * x * 0.41)
                + v([0.0, height * x + pitch * 3.1 * x * (1.0 - x), 0.0])
            )

        for j in range(8):
            f = j / 7.0
            w = 0.042 + 0.371 * np.sin(np.pi * f) ** 0.731
            base = point(f)
            for k in (-1, 0, 1):
                edge = w * k * rng.uniform(0.86, 1.12)
                pos.append(base + across * edge + v([0.0, -abs(edge) * 0.711, 0.0]))
                st.append((tone, f))
                ao.append((0.61 + 0.39 * f) * (1.0 if not k else 0.71))
            if j:
                a = (j - 1) * 3
                for d in (0, 1):
                    ids.extend([(a + d, a + d + 1, a + d + 3), (a + d + 3, a + d + 1, a + d + 4)])
        for j in range(1, 7):
            f = j / 7.0
            for k in (-1, 1):
                a = j * 3 + k + 1
                ids.append((a, a + 3, len(pos)))
                pos.append(
                    point(f + 0.124)
                    + across * (k * 0.72 * np.sin(np.pi * f) ** 0.43)
                    + v([0.0, -rng.uniform(0.34, 0.69), 0.0])
                )
                st.append((tone, f + 0.119))
                ao.append(0.84)
        bunch.append(Shape(pos, ids, uv=st, ambient=ao))
    return join(*bunch)


def undergrowth(s, plan, rng):
    # Short vegetation between taller trees closes the distant skyline.
    stacks = []
    for inner, r, step in [(0, 447, 7.3), (447, 1510, 15.91), (1510, 4202, 61.3)]:
        q = sample_area((-r, r), (-r, r), step, rng)
        stacks.append(q[np.max(abs(q), axis=-1) >= inner])
    points = np.concatenate(stacks)
    x, z = points.T
    h, coast, wet, forest, clear = plan.land(x, z)
    tall = grain(x, z, 21.0, 6.72)
    fraction = ease(0.03, 0.81, forest)
    heights = fraction * (6.37 + 3.1 * tall + 3.6 * rng.random(len(h)))
    pos = np.column_stack([x, h - 0.89 + heights, z])
    st = np.column_stack([0.87 + 0.28 * tall, heights * 0.094])
    ao = 0.34 + 0.43 * fraction
    ids = Delaunay(points).simplices[:, ::-1]
    ids = ids[heights[ids].max(axis=1) > 1.0]
    s.add(Shape(pos, ids, uv=st, ambient=ao), I, mat("233f2a", kind=502, wear=0))


def jitter_trees(plan, rng, inner, r, step):
    q = sample_area((-r, r), (-r, r), step, rng)
    x, z = q.T
    distance = np.hypot(x, z)
    take = (distance >= inner) & (distance < r)
    x, z = x[take], z[take]
    y, _, wet, forest, clear = plan.land(x, z)
    density = np.minimum(0.917, forest * 0.968)
    pick = (wet > 1.3) & (clear > 5.1) & (rng.random(len(x)) < density)
    x, z, y, forest = x[pick], z[pick], y[pick], forest[pick]
    pos = np.column_stack([x, y, z])
    height = (10.7 + 6.32 * forest + 4.33 * grain(x, z, 53.0, 6.1)) * rng.uniform(
        0.71, 1.24, len(x)
    )
    radius = np.minimum(step * 0.89, step * rng.uniform(0.37, 0.74, len(x)))
    size = np.column_stack([radius, height, radius * rng.uniform(0.76, 1.27, len(x))])
    return pos, size


def scatter(s, rng, pos, size, shapes, paint):
    if not len(pos):
        return
    ids = rng.integers(0, len(shapes), len(pos))
    yaw = rng.uniform(0.0, TAU, len(pos))
    transforms = series(pos, size, yaw)
    for i, shape in enumerate(shapes):
        group = transforms[ids == i]
        if len(group):
            s.add(shape, group, paint)


def grove(s, plan, rng):
    # Scattered storm-bent palms meet the road verge and the wet margins.
    roots = []
    for anchor in (
        (-144, -59),
        (-80, -103),
        (-63, -163),
        (-117, 83),
        (-191, -122),
        (-185, 129),
        (-237, -175),
        (171, 7),
        (131, -74),
        (66, 141),
        (114, 81),
        (105, -158),
        (165, 112),
        (-53, 147),
        (-138, -204),
        (-356, -69),
        (-278, -76),
        (-307, -269),
        (-29, -219),
    ):
        spread = rng.uniform(4.5, 12.0)
        roots.extend(rng.normal(anchor, spread, (10, 2)))
    x, z = np.asarray(roots).T
    y, _, wet, forest, clear = plan.land(x, z)
    take = np.flatnonzero((wet > 7.0) & (clear > 3.0) & (np.hypot(x, z) > 82.0) & (forest < 0.52))
    kept = []
    for i in take:
        if all((x[i] - x[j]) ** 2 + (z[i] - z[j]) ** 2 > 18.6 for j in kept):
            kept.append(i)
    pos = np.column_stack([x[kept], y[kept], z[kept]])
    scale = rng.uniform(0.72, 1.32, len(pos))
    scatter(s, rng, pos, scale, [palm(j) for j in range(8)], mat("536c30", kind=503, wear=0))
    return pos, scale


def meadow(s, plan, rng):
    n = 44877
    phase = rng.uniform(0.0, TAU, n)
    radius = rng.uniform(60.4, 177.0, n)
    x, z = radius * np.cos(phase), radius * np.sin(phase)
    y, _, wet, forest, clear = plan.land(x, z)
    cluster = grain(x, z, 4.27, 2.1) + 0.52 * grain(x, z, 1.138, 4.33)
    index = (wet > 5.0) & (clear > 2.91) & (forest < 0.42) & (cluster > rng.uniform(-0.53, 1.09, n))
    root = np.column_stack([x[index], y[index] - 0.063, z[index]])
    n = len(root)
    if n == 0:
        return
    num = 5
    k = n * num
    base = np.repeat(root, num, axis=0)
    base[:, [0, 2]] += rng.normal(0, 0.129, (k, 2))
    t = rng.uniform(0.0, TAU, k)
    width = rng.uniform(0.019, 0.084, k)
    reach = rng.uniform(0.227, 0.561, k)
    lateral = np.column_stack([np.cos(t), np.zeros(k), -np.sin(t)]) * width[:, None]
    tip = (
        base
        + np.column_stack([0.41 * np.sin(t) + 0.11, np.ones(k), 0.43 * np.cos(t)]) * reach[:, None]
    )
    leaves = np.stack([base + lateral, base - lateral, tip], axis=1)
    tone = rng.uniform(0.67, 1.39, (k, 1))
    uv = np.stack(np.broadcast_arrays(tone, v([0.0, 0.0, 1.0])), axis=-1)
    ao = np.tile(v([0.31, 0.31, 0.98]), k)
    s.add(Shape(leaves, np.arange(3 * k), uv=uv, ambient=ao), I, mat("86953e", kind=504, wear=0))


class Cast:
    """Projected crown ellipses shared by grass, estuary, aprons and lanes.

    Beyond the detailed pad shadow map the projection of a crown radius R
    and half-height H extends hypot(R,H/tan(sun_elevation)) along the
    direction of the shadow. Compress this axis for the nearest search,
    then evaluate each candidate using the actual size of that tree.
    """

    def __init__(self, pos, radius, height):
        from ignition_solver import SUN

        direction = -SUN[[0, 2]]
        cot = np.linalg.norm(direction) / SUN[1]
        along = unit(direction)
        cross = v([-along[1], along[0]])
        self.basis = np.stack((along * 0.259, cross), axis=-1)
        centre = pos[:, [0, 2]] + along * (height * 0.773 * cot)[:, None]
        length = np.hypot(radius, height * 0.216 * cot)
        self.points = centre @ self.basis
        self.scale = np.column_stack([length * 0.259, radius * 1.082])
        self.tree = cKDTree(self.points)

    def __call__(self, x, z):
        points = np.stack([x, z], axis=-1) @ self.basis
        _, ids = self.tree.query(points, k=6)
        dx = (points[..., None, :] - self.points[ids]) / self.scale[ids]
        d2 = np.sum(dx * dx, axis=-1)
        shade = ease(1.514, 0.163, d2)
        return 1.0 - 0.625 * (1.0 - np.prod(1.0 - 0.843 * shade, axis=-1))


def vegetation(s, plan):
    rng = np.random.default_rng(3962)
    undergrowth(s, plan, rng)
    pieces = []
    for level, (a, b, step) in enumerate(
        ((110.0, 335.0, 7.14), (335.0, 711.0, 9.67), (711.0, 1492.0, 15.4))
    ):
        pos, size = jitter_trees(plan, rng, a, b, step)
        trees = [mangrove(level, j) for j in range(12)]
        paint = mat("374e2d", kind=502, wear=0)
        scatter(s, rng, pos, size, trees, paint)
        if level == 0:
            coast = (
                (pos[:, 2] < -22.0) & (pos[:, 0] < 186.0) & (np.hypot(*pos[:, [0, 2]].T) < 321.0)
            )
            sprigs = [emergent(j) for j in range(9)]
            scatter(s, np.random.default_rng(4247), pos[coast], size[coast], sprigs, paint)
        if level > 0:
            x, y, z = pos.T
            sea, wet = boundary(x, z)
            coast = (x < 315.0) & (x > -823.0) & (z < -172.0) & ((sea < 97.0) | (wet < 34.0))
            sprays = [saltwood(j) for j in range(11)]
            scatter(s, np.random.default_rng(12917), pos[coast], size[coast], sprays, paint)
        if level < 2:
            pieces.append((pos, size[:, 0], size[:, 1]))
    coastal_edge(s, plan)
    pos, k = grove(s, plan, rng)
    pieces.append((pos, k * 3.11, k * 12.47))
    meadow(s, plan, rng)
    return Cast(*(np.concatenate(a) for a in zip(*pieces)))
