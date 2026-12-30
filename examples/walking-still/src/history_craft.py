"""Common tools of the historical sets. Everything here has a physical silhouette.

All measurements are in metres. Arrays of transforms are local to the moving floor.
Objects preserve the same local coordinates in the colour, depth and shadow passes.
"""

from functools import lru_cache
from math import pi, sin, tau

import numpy as np
from monument.geometry import (
    Shape,
    ball,
    cube,
    join,
    lathe,
    mat,
    panel,
    ribbon,
    surface,
)
from monument.space import I, S, T, Y, Z, series, unit, v


def stone(col, rough=0.78, scale=0.52):
    return mat(col, 0.014, rough, wear=0.37, kind=200, p1=3, p2=scale)


def plaster(col, scale=0.36):
    return mat(col, 0.012, 0.85, wear=0.32, kind=200, p1=14, p2=scale)


def timber(col):
    return mat(col, 0.025, 0.61, wear=0.32, kind=201)


def bronze(col, rough=0.33):
    return mat(col, 0.86, rough, wear=0.33, kind=202)


def cloth(col):
    return mat(col, 0.02, 0.72, wear=0.28, kind=203)


def carrara(col):
    return mat(col, 0.025, 0.44, wear=0.17, kind=204)


def sediment(col, scale=0.79):
    return mat(col, 0.018, 0.89, wear=0.32, kind=205, p1=scale)


def tint(m, factor):
    """Multiply pigment in linear space, allow per-instance or uniform variation."""
    f = v(factor)
    out = np.broadcast_to(v(m), f.shape + (12,)).copy()
    out[..., :3] *= f[..., None]
    return out


gilt = bronze("efb960")
patina = bronze("6b5134", 0.44)
iron = bronze("313539", 0.41)
wood = timber("774129")
oak = timber("a57043")
ebony = timber("301a14")
black = mat("151215", 0.04, 0.84, wear=0.08)
ochre = stone("be8751")
chalk = stone("d8b27d")
terra = stone("875638")


def bead(s, p, size, surf, rot=I, detail=8):
    s.add(ball(detail * 2, detail), T(p) @ rot @ S(size), surf)


@lru_cache(maxsize=24)
def taper(r0=1.0, r1=0.87, n=8):
    return lathe([(0.0, -0.5), (r0, -0.5), (r1, 0.5), (0.0, 0.5)], n)


def stone_course(s, origin, length, width, tall, face, along=0.78, gap=0.012, seed=334):
    """A single actual course, laid with variable joint spacing."""
    rng = np.random.default_rng(seed)
    n = max(1, round(length / along))
    ends = np.linspace(-length * 0.5, length * 0.5, n + 1)
    ends[1:-1] += rng.uniform(-0.165, 0.165, n - 1) * length / n
    centers = np.zeros((n, 3), "f")
    centers[:, 0] = 0.5 * (ends[:-1] + ends[1:])
    centers += v(origin)
    centers[:, 2] += rng.uniform(-gap, gap, n)
    dims = np.column_stack((np.diff(ends) - gap, np.full(n, tall), np.full(n, width)))
    s.add(cube(0.025, 1), series(centers, dims), tint(face, rng.uniform(0.72, 1.16, n)))


def paving(s, tint0=chalk, x=(-11, 19), z=(-12, 8), dy=-0.003, seed=997, size=0.74):
    rng = np.random.default_rng(seed)
    s.box(
        ((x[0] + x[1]) / 2, dy - 0.39, (z[0] + z[1]) / 2),
        (x[1] - x[0], 0.7, z[1] - z[0]),
        tint(tint0, 0.48),
        0,
    )
    d = z[0]
    while d < z[1]:
        depth = size * rng.uniform(0.65, 1.13)
        stone_course(
            s,
            ((x[0] + x[1]) * 0.5, dy - 0.14, d + depth / 2),
            x[1] - x[0],
            depth - 0.012,
            0.28,
            tint0,
            size * 1.46,
            0.008,
            int(rng.integers(10**5)),
        )
        d += depth


@lru_cache(maxsize=24)
def shard(seed, n=7):
    """Fractured rather than ellipsoidal stone. Softened face normals on rolled edges."""
    rng = np.random.default_rng(seed)
    q = np.arange(n) * tau / n
    a = q + rng.uniform(-0.21, 0.21, n)
    r = rng.uniform(0.67, 1.16, n)
    l = 3 if n < 7 else 5
    radii = [0, 1, 0.01] if l == 3 else [0, 0.86, 1.0, 0.77, 0]
    rr = np.outer(radii, r)
    y = np.linspace(-1.0, 1.0, l)[:, None] + rng.uniform(-0.16, 0.16, (l, n))
    x = rr * np.cos(a) + y * rng.uniform(-0.24, 0.24)
    z = -rr * np.sin(a) + y * rng.uniform(-0.24, 0.24)
    smooth = surface(x, y, z, closed=True)
    tri = smooth.data[smooth.indices]
    flat = Shape(tri[:, :, :3], np.arange(len(tri) * 3, dtype=np.uint32))
    flat.data[:, 3:6] = unit(0.77 * flat.data[:, 3:6] + 0.23 * tri[:, :, 3:6].reshape(-1, 3))
    flat.data[:, 8] = 0.54 + 0.46 * np.clip(0.5 + flat.data[:, 1], 0, 1)
    return flat


@lru_cache(maxsize=32)
def pebble(seed):
    """Fracture an eroded boulder on five differently oriented bedding planes.
    Keep the worn edges soft, but preserve a mineral glint on an exposed plane.
    """
    rng = np.random.default_rng(seed)
    base = ball(7, 4)
    p = base.data[:, :3].copy()
    for normal in unit(rng.normal(size=(5, 3))):
        distance = rng.uniform(0.39, 0.91)
        p -= np.maximum(0.0, p @ normal - distance)[:, None] * normal
    rough = 1.0 + rng.normal(0.0, 0.093, (len(p), 1))
    # Lathed poles have one coincident vertex per meridian. A shared
    # perturbation keeps the resulting fracture surface closed at either end.
    rough[abs(base.data[:, 1]) > 0.999] = 1.0
    p *= rough
    mesh = Shape(p, base.indices, ambient=np.clip(0.734 + 0.42 * p[:, 1], 0.21, 1.0))
    mesh.data[:, 3:6] = unit(0.77 * mesh.data[:, 3:6] + 0.23 * base.data[:, 3:6])
    return mesh


def scree(s, ground, mat0, seed=991, count=3400, scale=0.14, x=(-6, 14), z=(-9, 6), bias=1.0):
    """Ground takes arrays x, z. Keep walking lane clear of ankle-high rocks."""
    rng = np.random.default_rng(seed)
    for i in range(11):
        n = max(1, count // 11)
        a, b = rng.uniform(*x, n), rng.uniform(*z, n)
        number = (
            0.547 + 0.243 * np.sin(a * 1.417 + b * 0.623) + 0.241 * np.cos(a * 0.627 - b * 2.114)
        )
        k = scale * (0.04 + rng.power(0.407, n) ** bias) * np.clip(0.074 + abs(b) * 0.67, 0.075, 1)
        k *= 0.643 + 0.822 * number
        h = ground(a, b)
        dims = k[:, None] * rng.uniform([0.87, 0.27, 0.47], [1.57, 0.81, 1.11], (n, 3))
        y = h - dims[:, 1] * rng.uniform(0.107, 0.467, n)
        obj = series(np.column_stack((a, y, b)), dims, rng.uniform(0.0, tau, n))
        s.add(pebble(256 + i), obj, tint(mat0, rng.uniform(0.487, 1.24, n)))


def ridges(s, seed, rows, extent=(-95, 155), peak=0.62):
    """Folded, striated far terrain. rows = (depth, base, height, hue)."""
    rng = np.random.default_rng(seed)
    for i, (z0, base, h, color) in enumerate(rows):
        z, x = np.meshgrid(np.linspace(0, 1, 47), np.linspace(*extent, 486), indexing="ij")
        z = z + 0.027 * np.sin(0.164 * x + i) + 0.008 * np.sin(2.71 * z + 0.57 * x)
        broad = (
            0.56 + 0.25 * np.sin(0.111 * x + i) + 0.13 * np.sin(0.27 * x + rng.uniform(-3.0, 3.0))
        )
        crest = np.exp2(-12.0 * abs(z - peak) ** 1.36)
        local = np.zeros_like(crest)
        for k in range(6):
            a = rng.uniform(-2.0, 2.0)
            scale = 0.31 * 1.991**k
            q = scale * x + 23.0 * scale * z * a + 0.93 * np.sin(x * 0.33 + z * 7)
            local += (1.0 - abs(np.sin(q))) * 0.189 * 0.56**k
        y = base + h * ((local + broad) * crest - 0.234 - 0.12 * abs(z - 0.52))
        zz = z0 + h * (1.95 - 3.84 * z + 0.11 * np.sin(x * 0.21 + i))
        g = surface(x, y, zz)
        g.data[:, 8] = np.clip(0.61 + g.data[:, 4] * 0.31 + 0.23 * local.ravel(), 0.26, 0.96)
        s.add(g, I, mat(color, 0.028, 0.87, wear=0.46, kind=200, p1=13, p2=0.087))


@lru_cache(maxsize=10)
def date_leaf(k, low=False):
    """A bent rachis and two rows of folded, separated pinnae."""
    rng = np.random.default_rng(k + 308)
    # The upper crown aims skyward, the old lower branches turn below horizontal.
    start = 1.56 - 0.24 * k
    curvature = 0.96 + 0.084 * k
    t = np.linspace(0.0, 1.0, 16)
    a = start - curvature * t
    x = (np.sin(start) - np.sin(a)) / curvature
    y = (np.cos(a) - np.cos(start)) / curvature
    z = 0.062 * t**2 * rng.uniform(-1, 1)
    stem = np.column_stack((x, y, z))
    twigs = [ribbon(stem[:: 2 if low else 1], (0.011 - 0.008 * t)[:: 2 if low else 1], 3)]
    for sign in (-1, 1):
        m = 10 if low else 25
        u = np.linspace(0.134, 0.962, m) + rng.uniform(-0.37 / m, 0.37 / m, m)
        mid = np.column_stack([np.interp(u, t, e) for e in stem.T])
        tangent = np.column_stack(
            (np.cos(start - curvature * u), np.sin(start - curvature * u), np.zeros(m))
        )
        span = np.sin(u * np.pi) ** 0.41 * rng.uniform(0.84, 1.18, m)
        side = np.column_stack(
            (np.zeros(m), rng.uniform(-0.087, -0.026, m), sign * (0.135 - 0.048 * u))
        )
        tip = mid + (side + tangent * (0.079 + u[:, None] * 0.035)) * span[:, None]
        w = tangent * (0.46 / m)
        if low:
            parts = np.stack((mid - w, mid + w, tip), axis=1)
            ids = np.arange(3 * m)
        else:
            bend = 0.58 * (tip - mid) + mid + [0, 0.029, 0]
            parts = np.stack((mid - w, mid + w, bend - w, bend + w, tip), axis=1)
            ids = np.array([0, 1, 2, 1, 3, 2, 2, 3, 4]) + 5 * np.arange(m)[:, None]
        twigs.append(Shape(parts, ids))
    leaf = join(*twigs)
    p = leaf.data[:, :3]
    leaf.data[:, 6] = np.linalg.norm(p, axis=1)
    leaf.data[:, 8] = np.clip(0.51 + leaf.data[:, 6] * 0.76, 0.46, 1.0)
    return leaf


@lru_cache(maxsize=2)
def date_trunk(low):
    # The collar swells and narrows in rings left by old fronds.
    n = 8 if low else 12
    t = np.linspace(0.0, 1.0, 11 if low else 94)[:, None]
    phase = np.arange(n) * tau / n
    a = phase + t * 1.74
    r = 0.135 + 0.063 * (1 - t) ** 5 + 0.13 * t**12
    if not low:
        r = r + 0.02 * (np.arange(len(t))[:, None] % 2) + 0.02 * np.sin(a * 3 + t * 24)
    x = r * np.cos(a) + 0.36 * t * t
    z = -r * np.sin(a) - 0.22 * np.sin(t * np.pi)
    mesh = surface(x, t * 5.0, z, closed=True)
    mesh.data[:, 8] = (
        0.81 + 0.16 * np.sin(mesh.data[:, 1] * 58.0) - 0.29 * t.repeat(n, 1).ravel() ** 7
    )
    return mesh


def palms(s, trees, seed=461, low=False):
    """trees = [(x,y,z,stem height), ...]. Frond ripples share the wind on the flags."""
    if not len(trees):
        return
    rng = np.random.default_rng(seed)
    roots = v(
        [
            T(x, y, z)
            @ Y(rng.uniform(0, tau))
            @ Z(rng.uniform(-0.115, 0.115))
            @ S((h / 5.0) ** 0.68, h / 5.0, (h / 5.0) ** 0.68)
            for x, y, z, h in trees
        ]
    )
    s.add(date_trunk(low), roots, timber("78614a"))
    center = roots @ T(0.36, 4.93, 0)
    s.add(ball(8, 5), center @ S(0.325, 0.42, 0.33), timber("513519"))
    tones = ["9caa4a", "809b43", "758d42", "6b843b", "617d37", "5a7331", "5e622b", "836131"]
    density = (1, 2, 2, 2, 2, 3, 2, 1) if low else (2, 3, 4, 5, 5, 6, 6, 4)
    for j, k in enumerate(density):
        transforms = []
        for i in range(k):
            a = (i + rng.uniform(0.12, 0.52)) * tau / k + j * 2.39
            size = (0.92 - 0.054 * abs(j - 4)) * rng.uniform(2.37, 3.11)
            transforms.append(center @ Y(a) @ Z(rng.uniform(-0.09, 0.09)) @ S(size))
        batch = np.concatenate(transforms)
        m = mat(tones[j], 0.04, 0.72, wear=0.34, kind=211, p1=j)
        s.add(
            date_leaf(j, low),
            batch,
            tint(m, rng.uniform(0.71, 1.32, len(batch))),
            extra=np.column_stack((rng.uniform(0.0, tau, len(batch)), np.zeros((len(batch), 3)))),
        )


def road_frond(seed):
    """A rib of date palm laid flat on the paving, with folded, separated leaflets."""
    rng = np.random.default_rng(seed)
    q = np.linspace(0.0, 1.0, 16)
    length = rng.uniform(0.793, 1.174)
    stem = np.column_stack(
        (q * length, 0.007 + 0.014 * np.sin(4.31 * q) ** 2, 0.037 * np.sin(3.8 * q))
    )
    pieces = [ribbon(stem, 0.009 * (1.0 - 0.73 * q), 5)]
    for sign in (-1, 1):
        for i in range(21):
            t = (i + 2) / 24.0
            p = v([np.interp(t, q, data) for data in stem.T])
            f = sin(pi * t) ** 0.627
            end = p + v([0.161, rng.uniform(-0.003, 0.009), sign * f * rng.uniform(0.162, 0.221)])
            mid = 0.52 * (p + end) + v([0.0, 0.019, 0.0])
            pieces.append(
                Shape(
                    [p, p + [0.033, 0.001, 0.0], mid, mid + [0.031, -0.007, 0.0], end],
                    [0, 1, 2, 1, 2, 3, 2, 3, 4],
                )
            )
    return join(*pieces)


def standard(s, m, size, color, motif, seed=377, vertical=False, detail=1.0, phase=None, fray=0.0):
    """A standard fixed at its upper hoist. Positive width blows towards -X."""
    mats = v(m).reshape(-1, 4, 4)
    w, h = size
    phase = np.random.default_rng(seed).uniform(0, tau, len(mats)) if phase is None else phase
    off = T(y=-0.5 * h) if vertical else T(-0.5 * w, -0.5 * h, 0)
    dims = (w, h, (h if vertical else w))
    cl = mat(color, 0.024, 0.67, wear=0.21, kind=213 if vertical else 212, p1=motif)
    cloth = panel(max(7, round(46 * detail)), max(5, round(28 * detail)))
    if fray:
        # Tear actual fibres from the fly edge. Darts cut through the braid
        # beneath it, leaving the old seam intact close to the mast.
        cloth = cloth.place(I)
        rng = np.random.default_rng(seed + 67)
        u, t = cloth.data[:, 6:8].T
        edge = 0.03 * rng.uniform(0.0, 1.0, len(u))
        for i in range(8):
            y = rng.uniform(0.016, 0.984)
            edge += rng.uniform(0.027, 0.217) * np.maximum(
                0.0, 1.0 - abs(t - y) / rng.uniform(0.017, 0.048)
            )
        erosion = u - fray * edge
        cloth.indices = cloth.indices[erosion[cloth.indices].mean(axis=1) > 0.0]
        cloth.data[:, 8] = np.clip(0.57 + 9.0 * erosion, 0.39, 1.0)
    s.add(cloth, mats @ off @ S(dims), cl, extra=np.column_stack((phase, np.zeros((len(mats), 3)))))


def motes(s, count, seed, color, size, box, drift, bright=0.0):
    """Tumblers crossing the camera volume, periodic in space and time."""
    rng = np.random.default_rng(seed)
    centers = rng.uniform(-0.5, 0.5, (count, 3)) * v(box)
    scale = rng.uniform(size[0], size[1], count)[:, None] * rng.uniform(
        [0.6, 0.5, 0.5], [1.0, 1.0, 0.8], (count, 3)
    )
    surf = mat(color, 0.03, 0.67, bright, 0.07, 219, box[0], box[1])
    motion = np.column_stack(
        (rng.uniform(0.61, 1.21, (count, 1)) * v(drift), rng.uniform(0, tau, count))
    )
    with s.scope(lambda c: T(c.distance, box[1] * 0.38, -box[2] * 0.5 + 2.8)):
        s.add(shard(282, 4), series(centers, scale), surf, extra=motion)
