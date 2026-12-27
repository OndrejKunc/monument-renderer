"""Layers of slate rooftops, party walls and stock-brick terraces.
Projecting eaves, chimney pots and spires break a real silhouette.
"""

from abbey_detail import *

clay = mat("764d3c", 0.0, 0.786, 0.0, 0.19, 164)
slate_tile = mat("3c4755", 0.44, 0.491, 0.0, 0.176, 167, 1.0)
coping = mat("8f8777", 0.041, 0.729, 0.0, 0.12, 163, 0.0, 1.0)
pot = mat("744938", 0.039, 0.762, 0.0, 0.191, 163, 0.0, 1.0)


def corners(s, m):
    """Lantern belfries punctuate the roofline without a repeated skyline."""
    walls = place(m, around(4)) @ T(z=3.819)
    dress(s, m, (0.0, 14.65, 0.0), (7.617, 29.3, 7.618), coping)
    dress(s, m, (0.0, 30.0, 0.0), (8.67, 1.496, 8.678), dressed)
    dress(s, m, (0.0, 30.733, 0.0), (7.59, 1.177, 7.59), charcoal)
    dress(s, m, (0.0, 36.298, 0.0), (6.291, 10.431, 6.291), coping)
    dress(s, m, (0.0, 41.584, 0.0), (7.19, 0.943, 7.191), dressed)
    dress(s, m, (0.0, 42.238, 0.0), (7.93, 0.164, 7.934), portland)
    dress(s, m, (0.0, 42.791, 0.0), (6.363, 0.986, 6.363), charcoal)
    dress(s, walls, (0.0, 36.211, -0.629), (3.313, 7.731, 0.111), whisper)
    rods(s, walls, [0.0, 32.326, -0.539], [0.0, 40.31, -0.539], 0.121, coping)
    cnr = place(m, [T(k * 3.108, 0.0, z) for k in (-1, 1) for z in (-3.119, 3.119)])
    rods(s, cnr, [0.0, 31.24, 0.0], [0.0, 41.941, 0.0], 0.477, portland)
    s.add(finial(), cnr @ T(y=42.124) @ S(4.567), portland)
    s.add(
        lathe(
            [
                (3.336, 43.2),
                (3.441, 43.881),
                (2.522, 45.263),
                (1.872, 48.356),
                (1.627, 49.37),
                (1.871, 49.691),
                (1.514, 50.443),
                (0.206, 61.867),
                (0.094, 65.133),
            ],
            8,
        ),
        m,
        verdigris,
    )
    s.add(ball(10, 6), m @ T(y=61.91) @ S(0.384), gild)


def cityscape(s, east=False):
    rng = np.random.default_rng(2421 if east else 871)
    # Rows are punctuated by narrow alleys and slightly different floor levels.
    back = []
    front = []
    far = []
    for j in range(19):
        az = rng.uniform(-0.026, 0.026)
        row = -18.0 - j * 23.97
        x = -576.0 + rng.uniform(-13.0, 7.0)
        while x < 566.0:
            run = int(rng.integers(3, 10))
            b = rng.uniform(6.15, 9.21)
            d = rng.uniform(12.28, 17.74)
            n = int(rng.choice([3, 3, 4, 4, 4, 5, 5, 6]))
            nx = 2 if b < 6.719 else 3
            fh = rng.uniform(3.21, 3.84)
            z = row + rng.normal() * 0.83
            for i in range(run):
                xx = x + b * 0.5
                zz = z + az * x
                x += b
                if east and abs(xx) < 72.0 and abs(zz) < 116.0:
                    continue
                if not east and -267.0 < xx < 49.0 and zz > -77.0:
                    continue
                if not east and 35.0 < xx < 56.0 and zz > -83.0:
                    continue
                floors = n + int(rng.choice([-1, 0, 0, 0, 0, 0, 0, 0, 1]))
                h = floors * (fh + rng.normal() * 0.037)
                spec = (xx, zz, b, d, h, floors, nx, az)
                (
                    (front if abs(xx) < 192.0 and zz > -112.0 else back)
                    if abs(xx) < 293.0 and zz > -251.0
                    else far
                ).append(spec)
            x += rng.uniform(4.71, 12.669)
    if east:
        # Paternoster and Ludgate terraces crossing the sides of the frame.
        for sign in (-1, 1):
            for j in range(4):
                z = 14.52 + 22.37 * j
                for i in range(12):
                    x = sign * (79.0 + i * 8.01 + j * 7.627)
                    n = int(rng.integers(3, 6))
                    front.append((x, z, 8.0, 14.0, n * 3.637, n, 3, 0.0))
        # Far eastern wall comes into view on the first orbit. A second row
        # on each flank keeps the churchyard framed by a continuous street.
        for j in range(13):
            z = 13.0 + j * 23.16
            for i in range(52):
                x = 179.0 + i * 8.341
                n = rng.integers(3, 7)
                far.append((x, z, 8.35, 15.0, n * 3.418, n, 3, 0.0))
        for sign in (-1, 1):
            for i in range(17):
                n = rng.integers(3, 6)
                front.append(
                    (sign * 63.1, -94.1 + i * 11.14, 10.272, 10.369, n * 3.499, n, 4, pi * 0.5)
                )
        for i in range(14):
            n = rng.integers(3, 6)
            front.append((-56.238 + 8.616 * i, -108.941, 8.627, 13.169, n * 3.438, n, 3, 0.0))
    else:
        for i in range(14):
            n = int(rng.integers(4, 6))
            front.append((68.0 + i * 8.39, 3.189, 8.38, 15.77, n * 3.67, n, 3, 0.0))
    for lod, buildings in enumerate([front, back, far]):
        x, z, w, d, h, floors, cols, az = v(buildings).T
        a = np.zeros_like(x)
        n = len(x)
        matset = v(
            [
                mat(col, 0.018, 0.759, 0.0, 0.133, 164)
                for col in [
                    "796756",
                    "76503f",
                    "593d34",
                    "8b7056",
                    "786757",
                    "625c57",
                    "573b38",
                    "857361",
                    "958978",
                ]
            ]
        )
        skin = matset[rng.integers(len(matset), size=n)]
        skin[:, 8] = cols
        skin[:, 9] = floors
        frame = series(np.c_[x, a, z], 1.0, -az)

        def slab(xx, yy, zz, ww, hh, dd):
            return frame @ series(np.c_[a + xx, a + yy, a + zz], np.c_[a + ww, a + hh, a + dd])

        s.add(cube(0), slab(0.0, h * 0.5, 0.0, w + 0.011, h, d), skin)
        rh = rng.uniform(2.313, 4.118, n)
        roo = slab(0.0, h - 0.05, 0.0, w + 0.193, rh, d + 0.439)
        s.add(slope(0.927), roo, slate_tile)
        chim = slab(
            w * 0.423, h + rh * 0.59, d * (-0.081 if lod == 0 else 0.046), 0.91, rh * 1.721, 2.528
        )
        s.add(cube(0), chim, clay)
        if lod == 2:
            continue
        s.add(cube(0), slab(0.0, h + rh, 0.0, w + 0.11, 0.214, 0.319), leadwork)
        s.add(cube(0), slab(0.0, h - 0.086, 0.0, w + 0.313, 0.379, d + 0.689), coping)
        s.add(cube(0), slab(0.0, h - 0.631, d * 0.5, w, 0.173, 0.416), coping)
        s.add(cube(0), slab(0.0, h * 0.314, d * 0.5, w, 0.177, 0.379), coping)
        s.add(cube(0), chim @ T(y=0.47) @ S(1.194, 0.118, 1.096), coping)
        pts = slab(w * 0.423, h + rh * 1.45, d * (-0.081 if lod == 0 else 0.046), 1.0, 1.0, 1.0)
        s.add(
            drum(6, 0),
            place(pts, [T(z=i * 0.714) for i in (-1, 0, 1)]) @ T(y=0.362) @ S(0.198, 0.849, 0.198),
            pot,
        )
        # Lead flashing and firewalls visible between two pitches.
        caps = slab(-w * 0.479, h - 0.043, 0.0, 0.289, rh + 0.438, d + 0.634)
        s.add(slope(1.0), caps, clay)
        if lod:
            continue
        # The nearest rooms get real sash frames, stone lintels, cornice and
        # drainpipes. Upper and lower sashes reflect different slivers of sky.
        by = slab(0.0, h - 0.093, d * 0.5, w + 0.08, 0.533, 0.91)
        s.add(cube(0), by, coping)
        s.add(cube(0), by @ T(y=0.232, z=0.26) @ S(1.016, 0.226, 0.92), dressed)
        s.add(
            drum(6, 0), slab(-w * 0.467, h * 0.49, d * 0.5 + 0.074, 0.087, h * 0.976, 0.087), zinc
        )
        windows = []
        for i in range(n):
            for a0 in range(int(cols[i])):
                for b0 in range(int(floors[i])):
                    spacing = w[i] / cols[i]
                    x0 = (a0 + 0.5) * spacing - w[i] * 0.5
                    y0 = (b0 + 0.502) * h[i] / floors[i]
                    windows.append(
                        frame[i]
                        @ T(x0, y0, d[i] * 0.5 + 0.081)
                        @ S(spacing * 0.584, h[i] / floors[i] * 0.613, 1.0)
                    )
        frames = v(windows)
        dress(s, frames, (0.0, 0.0, 0.0), (1.051, 1.018, 0.133), lantern)
        dress(s, frames, (0.0, 0.0, 0.103), (0.039, 1.08, 0.121), coping)
        dress(s, frames, (0.0, 0.0, 0.131), (1.083, 0.06, 0.144), coping)
        dress(s, frames, (0.0, -0.553, 0.097), (1.283, 0.091, 0.337), dressed)
        dress(s, frames, (0.0, 0.537, 0.049), (1.193, 0.153, 0.213), coping)
        dress(
            s,
            place(frames, [T(x=0.565), T(x=-0.565)]),
            (0.0, 0.0, 0.021),
            (0.113, 1.082, 0.222),
            coping,
        )
        # Stepped dormers, tight to the slate.
        ids = rng.uniform(size=n) > 0.593
        m = slab(0.0, h + 0.179 * rh, 0.273 * d, 1.0, 1.0, 1.0)[ids]
        dormers = place(m, [T(x=-1.674), T(x=1.674)])
        dress(s, dormers, (0.0, 0.78, -1.216), (1.89, 1.56, 2.612), leadwork)
        dress(s, dormers, (0.0, 0.833, 0.111), (1.293, 1.317, 0.112), lantern)
        folded_roof(s, dormers @ T(z=-1.391), 2.13, 3.471, 1.551, 0.763, slate_tile, 0.051)
    belfry = (
        [(-172.0, 0.0, -113.0), (94.0, 0.0, -151.0), (249.0, 0.0, -97.0), (-88.0, 0.0, -260.0)]
        if east
        else [
            (91.0, 0.0, -101.0),
            (174.0, 0.0, -213.0),
            (-267.0, 0.0, -211.0),
            (-45.0, 0.0, -166.0),
        ]
    )
    corners(s, series(belfry, [0.849, 1.15, 0.88, 1.09]))
    # Soot-darkened industrial stacks. No aerials on a wartime skyline.
    stack = series(
        rng.uniform([-446.0, 0.0, -371.0], [457.0, 0.0, -136.0], size=(10, 3)),
        rng.uniform(0.631, 1.039, 10),
    )
    s.add(
        lathe(
            [
                (3.27, 0.0),
                (2.414, 22.03),
                (1.391, 49.6),
                (1.61, 49.74),
                (1.611, 50.731),
                (1.101, 50.739),
            ],
            10,
        ),
        stack,
        clay,
    )
    for y, r in [(36.0, 1.937), (40.519, 1.797), (46.11, 1.622)]:
        s.add(drum(9, 0.0), stack @ T(y=y) @ S(r, 0.307, r), ebony)
