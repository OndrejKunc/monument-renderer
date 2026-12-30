"""Solid ground, from angular shards of shale to continental folds.

All the close soil detail, including the windbreaks, is in metres. Remote
land uses progressively coarser rings of triangles around the route.
"""

from functools import lru_cache
from math import sin, cos, pi, tau
import numpy as np
from scipy.ndimage import gaussian_filter
from monument.geometry import Shape, gridcols, mat, ribbon, surface, join, ball
from monument.space import T, S, X, Y, Z, v, unit, smooth, series, I

# A periodic, smooth lattice. The offsets are seeds, not frame numbers.
_LATTICE = np.random.default_rng(42).standard_normal((512, 512)).astype("f")


def noise(x, z, seed=0):
    a = x + seed * 3.114
    b = z + seed * 9.137
    ix = np.floor(a).astype("i")
    iz = np.floor(b).astype("i")
    u = a - ix
    w = b - iz
    u = u * u * (3 - 2 * u)
    w = w * w * (3 - 2 * w)
    return (1 - w) * (
        (1 - u) * _LATTICE[iz % 512, ix % 512] + u * _LATTICE[iz % 512, (ix + 1) % 512]
    ) + w * (
        (1 - u) * _LATTICE[(iz + 1) % 512, ix % 512] + u * _LATTICE[(iz + 1) % 512, (ix + 1) % 512]
    )


def step(a, b, t):
    f = np.clip((t - a) / (b - a), 0, 1)
    return f * f * (3 - 2 * f)


def relief(x, z, seed=0):
    a = x * 0.007
    b = z * 0.0064
    a += 0.21 * noise(a * 1.7, b * 1.7, seed + 154)
    b += 0.23 * noise(a * 2.0, b * 2.0, seed + 177)
    base = noise(a * 0.57, b * 0.93, seed)
    return (
        base * 0.73
        + 0.44 * noise(1.91 * a, 1.91 * b, seed + 3)
        + 0.19 * noise(4 * a, 4 * b, seed + 7)
    )


def landscape(s, kind, seed=4):
    if kind == "summit":
        from valley import valley

        valley(s)
        return
    if kind in {"ice", "meadow", "shore"}:
        from highland import mountains

        mountains(s, kind)
        return
    ticks = np.linspace(-1.0, 1.0, 390)
    domain = 140 * ticks + 765 * ticks**3
    x, z = np.meshgrid(domain + 19.0, domain)
    r = np.sqrt((x - 14) ** 2 + z * z)
    h = relief(x, z, seed)
    wave = relief(x * 2.7, z * 2.7, seed + 3)
    y = (h * 0.085 + 0.029 * wave + 0.062) * r
    y += np.exp(-(((x - 53) / 34) ** 2 + ((z + 35) / 33) ** 2)) * 8.0
    y -= 11 * (1.0 - step(25.0, 57.0, r))
    y += step(75.0, 215.0, r) * 13.0
    y -= step(740.0, 933.0, r) * 92.0
    mesh = surface(x, y, z, flip=True)
    pits = gaussian_filter(y, 4) - y
    mesh.data[:, 8] = np.clip(0.95 - 0.031 * pits, 0.43, 1.0).ravel()
    s.add(mesh, surf=mat("947554", 0.015, 0.86, 0, 0.33, 409))


def land_height(x, z, kind, seed=1):
    """Dry on the centre line, with room for a washed-away bank or a cliff."""
    if kind == "pond":
        # One survey for the hero, herd, stones, blades and ground. The
        # path becomes the dry savanna at its old chainage beyond the ford.
        from score import travel

        x = np.asarray(x)
        z = np.asarray(z)
        at = x - (travel(7.9) - travel(0.0))
        bank = step(-1.28, 0.97, at + 0.41 * noise(x * 0.16, z * 0.66, 543))
        wet = land_height(x, z, "ford", seed)
        dry = land_height(at, z, "savanna", seed)
        # Continue the pool below the lens of the vertical camera. A lip
        # of the old bank occluded the reflected toes on the second step.
        water = step(0.24, 0.62, z) * (1.0 - step(3.21, 4.27, z)) * (1.0 - step(3.14, 6.17, x))
        return wet + bank * (dry - wet) - water * 0.361
    outside = step(0.24, 2.7, np.abs(z))
    y = (
        0.025 * noise(x * 1.4, z * 1.4, seed)
        + 0.009 * noise(x * 6, z * 6, seed + 1)
        + 0.004 * noise(x * 19, z * 19, seed + 2)
        + 0.061 * noise(x * 0.47, z * 0.41, seed + 3)
    )
    y = y * (0.032 + 0.968 * step(0.22, 1.6, np.abs(z))) - 0.004
    y += outside * 0.27 * noise(x * 0.135, z * 0.113, seed + 4)
    if kind == "ford":
        y -= 0.084 * step(0.06, 0.68, abs(z))
        y += 0.124 * outside * step(-1.3, 1.1, noise(x * 0.27, z * 0.27, 33))
    if kind == "ice":
        y += outside * (0.086 + 0.113 * noise(x * 0.26, z * 0.17, 17))
    if kind in {"summit", "meadow"}:
        edge = 12.02 if kind == "summit" else 13.87
        shoulder = (
            abs(z) - (1.73 if kind == "summit" else 4.02) - 0.51 * noise(x * 0.74, z * 0.68, 63)
        )
        crown = x - edge - 0.47 * noise(x * 0.47, z * 0.51, 78) * outside
        if kind == "summit":
            # Keep each side a single bank. A radial fold can re-emerge
            # beyond the cliff edge as a narrow vertical needle.
            side = np.sign(z)
            eroded = 0.34 * noise(x * 0.743, side * 2.0, 63) + 0.193 * noise(
                x * 1.41, side * 3.1, 234
            )
            shoulder = abs(z) - 1.81 - eroded + 0.136 * np.sin(x * 0.71 + z * 2.7)
            crown += 0.247 * np.sin(z * 1.11) + 0.061 * noise(x * 1.17, z * 1.67, 53)
            y += step(0.25, 1.5, abs(z)) * (
                0.063 * noise(x * 1.33, z * 0.87, 26) + 0.071 * noise(x * 0.77, z * 3.1, 14)
            )
        r = np.maximum(shoulder, crown)
        y -= np.maximum(0.0, r) * (0.51 + 0.143 * noise(x * 0.59, z * 0.55, seed + 6))
        y -= step(0.32, 1.14, r) * (5.0 + 1.037 * noise(x * 1.3, z * 1.2, seed + 7))
        y -= step(1.0, 9.0, r) * 31.0
        y -= step(edge + 0.5, edge + 3, x) * 9.0
    if kind == "shore":
        y += 0.341 * step(-0.51, -3.3, z) * noise(x * 0.081, z * 0.232, 28)
        y -= 0.98 * step(-1.41, -5.7, z)
        y += step(6.91, 22.0, z) * (0.71 + 1.79 * noise(x * 0.147, z * 0.14, 613))
        y += step(36.8, 55.0, x) * (2.84 + 2.01 * noise(x * 0.074, z * 0.193, 791))
    return y


def land(s, kind, x0, x1, depth=45.0, seed=1):
    count = 275 if s.small else 461
    u = np.linspace(-1, 1, count)
    x = np.linspace(x0, x1, count)
    x = np.r_[np.linspace(x0 - 80, x0, 46)[:-1], x, np.linspace(x1, x1 + 83, 63)[1:]]
    z = u * 4.4 + (depth - 4.4) * u**5
    x, z = np.meshgrid(x, z)
    y = land_height(x, z, kind, seed)
    mesh = surface(x, y, z, flip=True)
    pits = gaussian_filter(y, 3) - y
    mesh.data[:, 8] = np.clip(0.98 - 2.42 * pits, 0.47, 1.0).ravel()
    tint = {
        "pond": "4c4433",
        "ice": "cfdfec",
        "summit": "705338",
        "meadow": "6e6c38",
        "shore": "ac8971",
        "savanna": "91582c",
        "fire": "573b23",
    }[kind]
    s.add(
        mesh, surf=mat(tint, 0.01, 0.79, 0, 0.26, 410, float(kind == "ice"), float(kind == "shore"))
    )


@lru_cache(None)
def chip(seed, fine):
    # A deformed volume with several planar cleavage faces.
    b = ball(16, 11) if fine else ball(7, 4)
    p = b.data[:, :3].copy()
    a, b0, c = p.T
    rng = np.random.default_rng(seed)
    p *= (1.0 + 0.14 * noise(a * 2.7 + b0, c * 1.9, seed))[:, None]
    p[:, 1] = np.minimum(0.78, p[:, 1] - 0.23 * a + 0.095 * c)
    for k in range(5):
        d = unit(rng.normal(size=3))
        p -= np.maximum(0, (p @ d) - rng.uniform(0.63, 0.944))[:, None] * d
    return Shape(p, b.indices, ambient=np.clip(0.76 + 0.31 * p[:, 1], 0.54, 1.0))


def stones(s, kind, x0, x1, n=2500, seed=1):
    rng = np.random.default_rng(721)
    for size, count, far in [(0.024, n, False), (0.107, n // 4, False), (0.48, n // 32, True)]:
        for i, col in enumerate(("514035", "5a5145", "8d7765", "af8b67", "745744")):
            num = max(1, count // 5)
            x = rng.uniform(x0, x1, num)
            z = rng.uniform(-1, 1, num) * (5.4 if far else 2.71)
            r = size * rng.uniform(0.14, 1.12, num) ** 1.56
            z += np.sign(z) * (0.47 + 1.03 * r if size > 0.03 else 0.11)
            if far:
                z = -abs(z) - 0.62
            if kind == "shore":
                # The second path runs along the tideline, on the left.
                z -= (z < 0.0) * step(23.18, 26.01, x) * 0.947
            y = land_height(x, z, kind, seed) - 0.12 * r
            if kind == "pond":
                # Keep the shallow near bank below the low portrait lens.
                lane = step(0.024, 0.357, z) * (1.0 - step(4.17, 6.14, x))
                y -= lane * (0.058 + 1.23 * r)
            p = np.column_stack([x, y, z])
            scales = np.stack(
                (r, r * rng.uniform(0.34, 0.86, num), r * rng.uniform(0.74, 1.57, num)), 1
            )
            tint = col if kind != "ice" else ("686a66", "7a7b72", "9bafbf", "b6c1cb", "645953")[i]
            s.add(
                chip(i + 31, far),
                series(p, scales, rng.uniform(0, tau, num)),
                mat(tint, 0.021, 0.72, 0, 0.6, 411),
            )


def reeds(s, kind, x0, x1, n=52000, seed=1):
    """Five vertices for each foxtail blade. Pale seeds use a second spikelet."""
    rng = np.random.default_rng(367 + seed)
    if s.small:
        n = n // 2
    x = rng.uniform(x0, x1, n)
    z = rng.uniform(-11.0, 4.7, n)
    if kind in {"meadow", "summit"}:
        z *= 0.43
    z += np.sign(z) * (0.27 + 0.06 * np.sin(3 * x))
    root = land_height(x, z, kind, seed)
    density = noise(x * 0.39, z * 0.47, 12) * 0.29 + 0.14 * noise(x * 1.7, z * 1.4, 44)
    h = rng.uniform(0.07, 0.67, n) * np.clip(0.81 + density, 0.28, 1.33) * step(0.18, 0.93, abs(z))
    if kind == "pond":
        bank = step(8.68, 10.72, x + 0.47 * noise(x * 0.23, z * 0.81, 737))
        h *= (1.0 - bank) * step(-0.052, -0.007, root) * step(2.94, 5.21, -z) + bank * (
            1.0 - 0.884 * step(0.14, 0.83, z)
        )
    elif kind == "summit":
        h *= 0.34 * step(
            -0.74, 0.81, noise(x * 0.937, z * 1.37, 55) + 0.617 * noise(x * 2.0, z * 3.0, 44)
        )
    elif kind == "fire":
        h *= 0.34
    elif kind == "meadow":
        # Keep the late arm of his shadow on short grass in the leeward patch.
        shoulder = (
            step(0.24, 1.49, x) * step(9.43, 6.17, x) * step(0.0, 0.32, z) * step(3.21, 2.69, z)
        )
        h *= 0.81 * (1.0 - 0.946 * shoulder)
    if kind == "savanna":
        h *= 1.0 - 0.884 * step(0.14, 0.83, z)
    keep = (h > 0.024) & (root > -3.1)
    x, z, y, h = x[keep], z[keep], root[keep], h[keep]
    n = len(x)
    angle = rng.uniform(-pi, pi, n)
    side = np.stack((np.cos(angle), np.zeros(n), np.sin(angle)), 1)
    width = rng.uniform(0.0028, 0.016, n)[:, None] * side
    offset = (
        np.stack((-np.sin(angle), np.zeros(n), np.cos(angle)), 1) * rng.uniform(-0.45, 0.56, (n, 1))
        + np.array([0.14, 0, 0.03])
    ) * h[:, None]
    p = np.stack((x, y - 0.025, z), 1)
    head = p + h[:, None] * [0, 1.0, 0] + offset
    mid = p + h[:, None] * [0, 0.62, 0] + offset * 0.227
    verts = np.stack((p - width, p + width, mid - 0.64 * width, mid + 0.64 * width, head), 1)
    indices = 5 * np.arange(n)[:, None, None] + np.array([[0, 1, 2], [2, 1, 3], [2, 3, 4]])
    ao = np.array([0.28, 0.28, 0.7, 0.7, 1.0])[None, :] * rng.uniform(0.86, 1.09, (n, 1))
    u = np.broadcast_to([0, 0, 0.54, 0.54, 1], (n, 5))
    uv = np.stack((u, np.broadcast_to(rng.uniform(0.0, 1.0, (n, 1)), (n, 5))), 2)
    nn = np.cross(side, head - p) + np.stack([np.zeros(n), h * 0.81, np.zeros(n)], axis=1)
    surf = Shape(verts, indices, np.repeat(unit(nn), 5, axis=0), uv, ao)
    color = "69732b" if kind == "meadow" else ("8e8445" if kind == "pond" else "c38c38")
    s.add(surf, surf=mat(color, 0.01, 0.71, 0, 0.09, 412))
    # Three rows of kernels on selected long stems.
    k = (h > 0.23) & (angle > 1.8)
    if np.any(k):
        q = head[k]
        direction = head[k] - mid[k]
        side = width[k] * 0.66
        kernel = np.stack((q - 0.16 * direction, q - side, q + side, q + 0.27 * direction), axis=1)
        ids = 4 * np.arange(len(q))[:, None, None] + np.array([[0, 1, 2], [1, 2, 3]])
        uv = np.tile([[0.89, 0.5], [1, 0.77], [1, 0.77], [1.08, 0.91]], (len(q), 1))
        s.add(
            Shape(kernel, ids, np.repeat(unit(nn[k]), 4, axis=0), uv),
            surf=mat("efd497" if kind != "meadow" else "e5ca70", 0.01, 0.67, 0, 0.1, 412),
        )


def thorn(s, loc, size, seed=0, burn=False, angle=0, rounded=False):
    """A low, wide umbrella thorn with a wind-broken leader and layered canopy."""
    rng = np.random.default_rng(seed)
    bark = mat("483123" if not burn else "241813", 0, 0.89, 0, 0.48, 413, 1 if burn else 0)
    canopy = []
    wood = []

    def fork(p, axis, r, depth):
        u = unit(axis)
        axis = v(axis)
        drift = 0.16 * unit(rng.normal(size=3)) * np.linalg.norm(axis)
        knee = p + axis * 0.38 + drift
        neck = p + axis * 0.77 - drift * 0.39
        distal = p + axis
        takeoff = distal - 0.106 * axis
        if rounded:
            # The mature thorns have broad, curving leaders. Attach
            # each fork to its parent curve, including the lowest bough
            # seen in profile, and keep the short spurs at its tip.
            knee = knee + 0.716 * drift
            neck = neck - 0.41 * drift

            def trunk(t):
                return (
                    (1.0 - t) ** 3 * p
                    + 3.0 * (1.0 - t) ** 2 * t * knee
                    + 3.0 * (1.0 - t) * t * t * neck
                    + t**3 * distal
                )

            t = np.linspace(0.0, 1.0, 5 + depth * 3)[:, None]
            spine = trunk(t)
            radial = r * (1.0 - 0.411 * t[:, 0] + 0.13 * (1.0 - t[:, 0]) ** 9)
            radial *= 1.0 + 0.037 * np.cos(13.13 * t[:, 0] + depth)
            wood.append(ribbon(spine, radial, 5 + depth * 2))
            takeoff = trunk(0.894)
            if depth == 4:
                # Fluted root flare, sinking into the bank.
                for j in range(7):
                    phi = tau * j / 7.0 + 0.16 * np.sin(23.6 * j)
                    out = v([np.cos(phi), 0.0, np.sin(phi)])
                    buttress = [
                        trunk(0.513) + 0.016 * out,
                        trunk(0.383) + 0.039 * out,
                        trunk(0.248) + 0.061 * out,
                        trunk(0.181) + 0.087 * out,
                        trunk(0.071) + (0.122 + 0.019 * np.sin(j)) * out,
                    ]
                    wood.append(ribbon(buttress, [0.009, 0.023, 0.036, 0.031, 0.011], 7))
        else:
            wood.append(
                ribbon([p, knee, neck, distal], [r, r * 0.83, r * 0.71, r * 0.58], 4 + depth * 2)
            )
        if not depth:
            canopy.append(distal)
            return
        branches = 4 if depth > 2 else 3
        phase = rng.uniform(-pi, pi)
        for k in range(branches):
            phi = k * tau / branches + phase + rng.uniform(-0.451, 0.451)
            out = v([cos(phi), rng.uniform(0.04, 0.68), sin(phi)])
            tip = (
                unit(u * 0.68 + out + v([0.10, 0.12, 0]))
                * np.linalg.norm(axis)
                * rng.uniform(0.489, 0.761)
            )
            tip[1] *= 0.83
            if depth == 4 and k == 0:
                tip *= 0.87
            fork(takeoff, tip, r * rng.uniform(0.42, 0.64), depth - 1)

    fork(v([0, -0.08, 0]), v([0.054, 0.45, 0.02]), 0.066, 4)
    with s.scope(T(loc) @ Y(angle) @ S(size)):
        s.add(join(*wood), surf=bark)
        if burn:
            return
        # Acacia crowns grow out of the fork tips. Every leaflet and its
        # stem share an origin so there are no stray facets above the treeline.
        centre = np.asarray(canopy)
        origin = np.repeat(centre, 15, axis=0)
        n = len(origin)
        az = rng.uniform(-pi, pi, n)
        reach = rng.uniform(0.028, 0.114, n)
        radial = np.stack([np.cos(az), np.zeros(n), np.sin(az)], 1)
        lateral = np.stack([-np.sin(az), np.zeros(n), np.cos(az)], 1)
        end = origin + radial * reach[:, None]
        end[:, 1] += rng.uniform(-0.003, 0.045, n) - 0.019 * (reach / 0.114) ** 2
        scale = reach[:, None]
        # The twigs taper into the fan, crossing its first pair of leaves.
        root = origin + 0.031 * (end - origin)
        side = 0.023 * lateral * scale
        mid = (root + end) * 0.5
        mid[:, 1] += 0.008 * reach / 0.1
        twigs = np.stack([root - side, root + side, mid - 0.57 * side, mid + 0.57 * side, end], 1)
        tri = np.arange(n)[:, None, None] * 5 + np.array([[0, 1, 2], [2, 1, 3], [2, 3, 4]])
        twign = unit(rng.normal(size=(n, 3)) + [0, 1, 0])
        s.add(Shape(twigs, tri, np.repeat(twign, 5, axis=0)), surf=bark)
        # Each pair grows obliquely from the stem. A raised midrib breaks
        # up the outer edge even in a travelling silhouette.
        f = np.linspace(0.196, 1.0, 7)[None, :, None]
        a = origin[:, None, :] + f * (end - origin)[:, None, :]
        a[:, :, 1] += 0.008 * (reach / 0.1)[:, None] * np.sin(f[:, :, 0] * pi)
        sign = np.where(np.arange(7) % 2, -1.0, 1.0)[None, :, None]
        direction = radial[:, None, :] * 0.71 + lateral[:, None, :] * sign * 0.71
        wing = np.cross(direction, v([0.0, 1.0, 0.0]))
        size = rng.uniform(0.016, 0.039, (n, 7, 1)) * (1.0 - 0.271 * f)
        b = a + direction * size
        b[:, :, 1] += rng.uniform(-0.013, 0.018, (n, 7))
        crest = 0.44 * a + 0.56 * b
        wing *= size * 0.271
        wing[:, :, 1] += rng.uniform(-0.006, 0.006, (n, 7))
        blade = np.stack([a, crest - wing, crest + wing, b], axis=2).reshape(-1, 4, 3)
        normal = unit(np.cross(b - a, wing)).reshape(-1, 3)
        normal *= np.where(normal[:, 1:2] < 0, -1.0, 1.0)
        tri = 4 * np.arange(n * 7)[:, None, None] + np.array([[0, 1, 2], [2, 1, 3]])
        tone = rng.uniform(0.347, 1.0, (n * 7, 1)) * (
            0.787 + 0.213 * np.tile(f.reshape(7), n)[:, None]
        )
        uv = np.zeros((n * 7, 4, 2), "f")
        uv[:, :, 0] = [0.0, 0.56, 0.56, 1.0]
        uv[:, :, 1] = tone
        s.add(
            Shape(blade, tri, np.repeat(normal, 4, axis=0), uv),
            surf=mat("67622d", 0.0, 0.786, 0.0, 0.13, 414),
        )
