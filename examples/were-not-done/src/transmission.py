"""Fitted pinions, crowned tooth ends, galleries machined into the outer race."""

from form import *
from embers import spray

polish = mat("a5a097", 0.938, 0.274, 0.0, 0.293, 94)
blackening = mat("24282f", 0.68, 0.56, 0.0, 0.446, 17)
manganese = mat("61544d", 0.844, 0.388, 0.0, 0.78, 17)
brass = mat("af753e", 0.916, 0.311, 0.0, 0.364, 94)
alloy = mat("7f8186", 0.907, 0.286, 0.0, 0.519, 94)


@lru_cache(None)
def hob(n, web):
    # Pitch radius is unity. The normal of each cut flank is offset inwards
    # to form a narrow, curved polished edge continuous around the tooth tip.
    alpha = 20.0 * rad
    db = cos(alpha)
    top = 1 + 2.0 / n
    root = 1.0 - 2.42 / n

    def flank(r):
        a = acos(min(1.0, db / r))
        return 0.476 * pi / n + tan(alpha) - alpha - tan(a) + a

    rs = np.linspace(max(root, db), top, 10)
    path = []
    for j in range(n):
        theta = j * tau / n
        for sign in (-1, 1):
            radii = [root, *rs] if root < db else rs
            for r in radii[::(-sign)]:
                phi = theta + sign * flank(r)
                path.append((r * cos(phi), r * sin(phi)))
    x = v(path)
    edge = unit(np.roll(x, -1, axis=0) - x)
    right = np.c_[edge[:, 1], -edge[:, 0]]
    kn = unit(right + np.roll(right, 1, axis=0))
    scale = 1.0 / np.maximum(0.63, (kn * right).sum(1))[:, None]
    width = 0.232 / n
    tip = x - width * kn * scale
    bore = web * np.c_[np.cos(np.arange(128) * tau / 128), np.sin(np.arange(128) * tau / 128)]
    # Only the planar surfaces and inner rim of this extrusion are visible.
    cap = solid(tip, 0.9995, [bore])
    flankPts = []
    flankFaces = []
    smooth = []
    for sgn in (-1, 1):
        fillet = np.linspace(0.0, pi / 2.0, 5)
        for t in fillet if sgn == -1 else fillet[::-1]:
            a = x - width * kn * scale * (1.0 - sin(t))
            flankPts.append(np.c_[a, np.full(len(a), sgn * (0.456 + 0.044 * cos(t)))])
            smooth.append(np.c_[kn * sin(t), np.full(len(x), sgn * cos(t))])
    hull = Shape(flankPts, gridcols(len(x), len(flankPts), True), smooth)
    return cap, hull


def collars(s, n, r, d, boss, spokes, race):
    # All brass scales and dowels travel with the body in the local angular frame.
    for sign in (-1, 1):
        z = sign * d
        base = T(z=0.51 * z) @ X(pi / 2)
        for a, b, w, e, matl in [
            (0.873, 0.861, 0.019, 0.018, manganese),
            (0.852, 0.832, 0.028, 0.024, polish),
            (0.779, 0.757, 0.021, 0.022, blackening),
            (0.743, 0.718, 0.061, 0.033, race),
            (0.708, 0.694, 0.052, 0.041, brass),
            (0.269, 0.229, 0.226, 0.173, alloy),
            (0.231, 0.214, 0.371, 0.211, blackening),
            (0.191, 0.17, 0.477, 0.27, race),
        ]:
            s.add(wheel(b / a, 104), base @ T(y=e * z) @ S(r * a, d * w, r * a), matl)
        if sign == -1:
            continue
        # A nineteen-tooth pinion gets a different division pitch than a slow flywheel.
        count = 4 * n
        phi = np.arange(count) * tau / count
        divisions = np.arange(count) % 4
        m = series(np.c_[r * 0.888 * np.cos(phi), r * 0.888 * np.sin(phi), phi * 0 + z * 0.5016])
        m[:, :3, 0] = np.c_[np.cos(phi), np.sin(phi), phi * 0]
        m[:, :3, 1] = np.c_[-np.sin(phi), np.cos(phi), phi * 0]
        s.add(cube(0), m @ S(r * 0.024, r * 0.0029, d * 0.007), blackening)
        s.add(cube(0), m[divisions == 0] @ S(r * 0.037, r * 0.0037, d * 0.011), polish)
        p0 = (np.arange(spokes * 2) + 0.32) * tau / (spokes * 2)
        m = series(np.c_[r * 0.728 * np.cos(p0), r * 0.728 * np.sin(p0), p0 * 0 + 0.551 * d])
        s.add(drum(21, 0.03), m @ X(pi / 2) @ S(r * 0.023, d * 0.056, r * 0.023), manganese)
        s.add(
            drum(6, 0.062),
            m @ T(z=0.042 * d) @ X(pi / 2) @ S(r * 0.016, d * 0.083, r * 0.016),
            race,
        )
        s.add(
            drum(6, 0),
            m @ T(z=0.088 * d) @ X(pi / 2) @ S(r * 0.007, d * 0.009, r * 0.007),
            blackening,
        )
        # A round radial rib blends into the cast web beside a square-tapered rib.
        base = v([Z(i * tau / spokes) for i in range(spokes)])
        for k in (-1.0, 1.0):
            s.add(
                cube(0.088, 1),
                base @ T(0.472 * r, k * 0.034 * r, 0.432 * d) @ S(0.451 * r, 0.019 * r, 0.053 * d),
                blackening,
            )
            s.add(
                drum(10, 0.026),
                base
                @ T(0.482 * r, k * 0.047 * r, 0.377 * d)
                @ Z(1.571)
                @ S(0.011 * r, 0.431 * r, 0.011 * r),
                brass,
            )
            m = base @ T(0.377 * r, k * 0.029 * r, 0.529 * d)
            s.add(drum(7, 0.027), m @ X(pi / 2) @ S(0.019 * r, 0.047 * d, 0.019 * r), manganese)
        # Castellated shaft caps, centre oil nipples and a washer locked by a tab.
        s.add(
            drum(64, 0.032),
            T(z=1.109 * z) @ X(pi / 2) @ S(0.043 * r, 0.078 * d, 0.043 * r),
            blackening,
        )
        s.add(
            wheel(0.653, 58), T(z=1.142 * z) @ X(pi / 2) @ S(0.044 * r, 0.041 * d, 0.044 * r), alloy
        )
        s.add(
            drum(6, 0.091), T(z=1.178 * z) @ X(pi / 2) @ S(0.025 * r, 0.056 * d, 0.025 * r), brass
        )
        m = v([Z(a * tau / 8) @ T(0.181 * r, 0.0, 0.894 * d) for a in range(8)])
        s.add(cube(0.06, 1), m @ S(0.087 * r, 0.026 * r, 0.056 * d), polish)
        s.add(
            cube(0.043, 1),
            m @ T(x=-0.01 * r, z=0.03 * d) @ S(0.016 * r, 0.032 * r, 0.037 * d),
            blackening,
        )


def bearing(s, pivot, r):
    m = T(pivot) @ X(pi / 2)
    for z, a, w, c in [
        (-1.72, 0.27, 0.54, blackening),
        (-1.29, 0.307, 0.22, alloy),
        (-1.389, 0.41, 0.69, manganese),
        (-0.97, 0.35, 0.21, blackening),
        (-0.841, 0.344, 0.094, brass),
        (-0.709, 0.32, 0.11, blackening),
    ]:
        s.add(drum(42, 0.034), m @ T(y=z) @ S(a * r, w, a * r), c)
    s.add(drum(9, 0.04), m @ T(y=-0.63) @ S(0.29 * r, 0.23, 0.29 * r), manganese)
    for k in (-1.0, 1.0):
        b = T(pivot) @ T(0.473 * r * k, 0.0, -1.69)
        s.add(cube(0.069, 1), b @ S(0.34 * r, 0.68 * r, 0.86), blackening)
        s.add(cube(0.061, 1), b @ S(0.471 * r, 0.216 * r, 1.05), manganese)
        s.add(drum(6, 0.038), b @ T(y=0.4 * r) @ S(0.123 * r, 0.17, 0.123 * r), alloy)
    # Steel retaining cap and the paired bolts keep the journal tied to the base.
    s.add(arch(0.408, 0.472, 0.447, n=36), T(pivot) @ T(z=-1.375) @ S(r, r, 1), polish)
    s.add(
        cube(0.014, 1),
        T(pivot) @ T(y=-0.422 * r, z=-1.581) @ S(1.286 * r, 0.263 * r, 1.177),
        blackening,
    )


def mill(s):
    from works import pipes, gantry

    rng = np.random.default_rng(945)
    # A labyrinth of lube oil lines, heavy flanges, caged running gear and
    # floor bracing behind the moving wheels. Do not cut into the pitch circles.
    for side in (-1, 1):
        z = -3.624
        for i in range(6):
            dx = side * (4.39 + i * 0.31)
            x1 = side * (2.94 + i * 0.116)
            pipes(
                s,
                [
                    (dx, -0.31, z),
                    (dx, 0.65, z),
                    (dx, 0.794, z + 0.218),
                    (dx, 5.63 + 0.418 * i, z + 0.218),
                    (x1, 6.37 + 0.17 * i, z + 0.46),
                    (x1, 8.634, z + 0.46),
                ],
                0.094 + 0.026 * (i % 3),
                brass if i % 2 else blackening,
                alloy,
                2.0,
                12,
            )
        gantry(
            s,
            T(1.0, 5.53, -3.961) @ Y(side * 0.473),
            12.0,
            0.43,
            0.731,
            steps=14,
            r=0.048,
            surf=manganese,
        )
    for i in range(3):
        m = T(-0.6, 0.24 + 3.49 * i, -3.236)
        s.add(cube(0), m @ S(13.14, 0.329, 0.571), blackening)
        s.add(cube(0), m @ T(y=0.166) @ S(13.16, 0.128, 0.716), manganese)
        s.add(cube(0), m @ T(y=0.233) @ S(12.916, 0.047, 0.757), brass)
    x = np.arange(-6.0, 6.0, 0.387)
    p = series(np.c_[x, x * 0 + 3.694, x * 0 - 5.184])
    s.add(cube(0), p @ S(0.27, 8.681, 0.27), blackening)
    s.add(cube(0), p @ T(x=0.14) @ S(0.087, 8.682, 0.096), mat("e46513", 0.69, 0.429, 0.579, 0.38))
    spray(
        s,
        3009,
        pos=(0.0, 3.54, 0.87),
        spread=(4.16, 4.118, 2.875),
        vel=(0.117, 0.18, -0.21),
        variation=(0.091, 0.084, 0.093),
        life=7.0,
        r=0.0037,
        color=(1.68, 1.009, 0.524),
        seed=473,
    )
