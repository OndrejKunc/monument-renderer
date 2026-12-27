"""Facades, roof furniture and traffic shared by the city sequences."""

from form import *
from canopy import copses
from embers import spray


def roofscape(s, x, y, z, w, h, d, azimuth, rng, seed, style):
    # Local coordinates scaled by individual building dimensions. The stone
    # ribbons wrap all four elevations, including the returns at street corners.
    near = x * x + z * z < 589**2
    if not near.any():
        return
    x = x[near]
    z = z[near]
    w = w[near]
    h = h[near]
    d = d[near]
    a = azimuth[near]
    p = series(np.stack([x, y + 0.5 * h, z], axis=1), np.stack([w, h, d], axis=1), a)
    stone0 = mat("8f8577", 0.163, 0.742, 0, 0.473)
    limestone = mat("d6cab7", 0.059, 0.698, 0.0, 0.371)
    zinc = mat("49515c", 0.66, 0.47, 0.0, 0.573)
    lead = mat("3d444e", 0.43, 0.489, 0.0, 0.491, 73)
    copper = mat("4d7267", 0.641, 0.53, 0.0, 0.61)
    slate = mat("434852", 0.24, 0.551, 0.0, 0.417, 73)
    for y0, size, th, colour in [
        (0.49, 1.046, 0.031, stone0),
        (0.509, 1.05, 0.011, zinc),
        (0.346, 1.027, 0.023, limestone),
        (-0.227, 1.021, 0.021, limestone),
        (-0.49, 1.061, 0.044, stone0),
    ]:
        s.add(cube(0), p @ T(y=y0) @ S(size, th, size), colour)
    # Chimneys, flashings, pots, vents, gutters, leads, sloped mansards, roof lights.
    tops = series(np.stack([x, y + h, z], axis=1), 1.0, a)
    n = len(p)
    xx = rng.uniform(-0.37, 0.37, n) * w
    zz = rng.choice([-0.323, 0.315], n) * d
    chim = tops.copy()
    chim[:, :3, 3] += (tops[:, :3, :3] @ np.stack([xx, h * 0.166, zz], axis=1)[:, :, None])[:, :, 0]
    s.add(cube(0), chim @ S(2.94, 3.8, 1.11), stone0)
    s.add(cube(0), chim @ T(y=1.94) @ S(3.21, 0.19, 1.19), zinc)
    for i in (-1, 0, 1):
        m = chim @ T(i * 0.79, 2.38, 0.0)
        s.add(drum(6, 0), m @ S(0.232, 0.74, 0.233), bronze if i else lead)
        s.add(drum(6, 0), m @ T(y=0.32) @ S(0.256, 0.133, 0.256), gun)
    s.add(cube(0), p @ T(-0.218, 0.528, 0.041) @ S(0.131, 0.167, 0.216), slate)
    # Two families of roof skylights, broad metal flashes and dormer windows.
    dormer = p.copy()
    ix = np.nonzero(x * x + z * z < 411**2)[0]
    if not len(ix):
        return
    plat = dormer[ix]
    fm = mat("59687b", 0.59, 0.316, 0.0, 0.39)
    for orient in range(4):
        facade = plat @ Y(orient * pi / 2.0)
        for off in (-0.351, -0.127, 0.106, 0.346):
            m = facade @ T(off, 0.557, 0.473)
            s.add(cube(0), m @ S(0.087, 0.103, 0.071), zinc)
            s.add(cube(0), m @ T(z=0.036) @ S(0.071, 0.083, 0.012), fm)
            s.add(cube(0), m @ T(y=0.049) @ S(0.094, 0.014, 0.078), slate)
        for floor in (-0.203, 0.361):
            balcony = facade @ T(0.0, floor, 0.509)
            s.add(cube(0), balcony @ T(y=-0.015) @ S(1.061, 0.014, 0.033), stone0)
            s.add(cube(0), balcony @ T(0.0, 0.024, 0.016) @ S(1.057, 0.006, 0.003), gun)
            s.add(cube(0), balcony @ T(0.0, 0.003, 0.018) @ S(1.054, 0.019, 0.003), gun)
    # Variation in the silhouettes. A few streets have projecting, rounded corners.
    candidates = ix[((np.arange(len(ix)) + seed) % 9) == 0]
    if len(candidates):
        corner = p[candidates] @ T(0.399, 0.0, 0.399)
        s.add(drum(12, 0.0), corner @ S(0.153, 1.0, 0.153), stone0)
        base = lathe(
            [
                (0.156, 0.493),
                (0.151, 0.547),
                (0.117, 0.578),
                (0.102, 0.696),
                (0.064, 0.761),
                (0.019, 0.799),
                (0.008, 0.871),
            ],
            12,
        )
        s.add(base, corner, copper if style != 1 else zinc)
        for lev in (-0.232, 0.026, 0.348, 0.47, 0.53, 0.754):
            u = 0.159 if lev < 0.55 else 0.068
            s.add(
                drum(12, 0.0),
                corner @ T(y=lev) @ S(u, 0.011, u),
                limestone if lev < 0.5 else bronze,
            )


def avenue(s, road, height=0.01):
    # Vehicle paths share one orientation and are clipped to their actual road lengths.
    rng = np.random.default_rng(882)
    screen = mat("233241", 0.71, 0.197, 0.0, 0.187)
    for k, (start, end, rows, separation, count) in enumerate(road):
        span = float(norm(v(end) - v(start))[0])
        f = unit(v(end) - v(start))
        left = unit(np.cross([0.0, 1.0, 0.0], f))
        yaw = atan2(f[0], f[2])
        for j in range(rows):
            t0 = (j - 0.5 * (rows - 1)) * separation
            sign = 1.0 if j < rows // 2 else -1.0
            az = yaw if sign > 0 else yaw + pi
            speed = rng.uniform(6.6, 11.31)
            gap = (span - 156.0) / count
            n0 = np.arange(count) + rng.uniform(-0.34, 0.34, count) + 0.5
            v0 = v(start) + (n0[:, None] * gap + 78.0) * f + left * t0
            c = rng.uniform(0.857, 1.141, len(n0))
            m = series(v0, c, np.full(len(n0), az))
            group = s.group(lambda c, velocity=f * sign * speed: T(velocity * (c.t - 4.631)))
            col = v(
                [
                    mat(x, 0.53, 0.284, 0.0, 0.386)
                    for x in ("2e3e59", "4e525c", "656c82", "95857d", "e9d8b8", "481a17", "f3e8cd")
                ]
            )
            s.add(
                cube(0.129, 1),
                m @ T(y=0.636) @ S(1.83, 0.77, 4.23),
                col[rng.integers(len(col), size=len(n0))],
                group,
            )
            s.add(cube(0.196, 1), m @ T(0.0, 1.126, -0.121) @ S(1.683, 0.733, 2.626), screen, group)
            for x in (0.69, -0.69):
                for z in (1.356, -1.356):
                    s.add(
                        drum(8, 0.0),
                        m @ T(x * 1.14, 0.323, z) @ Z(pi / 2) @ S(0.321, 0.26, 0.321),
                        black,
                        group,
                    )
                s.add(
                    cube(0.093, 1),
                    m @ T(x, 0.736, 2.089) @ S(0.417, 0.196, 0.137),
                    lit("ffe7bc", 18.0),
                    group,
                )
                s.add(
                    cube(0.071, 1),
                    m @ T(x, 0.75, -2.089) @ S(0.458, 0.177, 0.14),
                    lit("ff3523", 7.0),
                    group,
                )


def avenue_haze(s, seed=8):
    # Strings of distant building lights along the arterial roads, down below
    # the skyline. Some windows run cool because they still contain offices.
    rng = np.random.default_rng(seed)
    n = 6137
    a = rng.uniform(0.0, tau, n)
    radius = rng.uniform(240.0, 1960.0, n)
    x = radius * np.sin(a)
    z = radius * np.cos(a)
    k = (np.abs(x) > 189.0) & ((z > 275.0) | (z < 116.0))
    pts = np.stack([x, rng.uniform(12.0, 35.0, n), z], axis=-1)[k]
    color = v([[6.0, 1.76, 0.29], [3.77, 2.77, 1.44], [2.0, 2.8, 4.0]])
    fill = spray(
        s, len(pts), mode=4, r=0.319, vel=(0.0, 0.0, 0.0), variation=(0.0, 0.0, 0.0), seed=seed
    )
    fill[:, :3] = pts
    fill[:, 8:11] = color[rng.integers(3, size=len(pts))] * rng.uniform(0.79, 2.71, (len(pts), 1))
