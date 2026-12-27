"""Lattice tower, beacon, roofscape and the illuminated approaches."""

from city import *
from scipy.interpolate import PchipInterpolator


def tower(s):
    burnish = mat("8f6c4a", 0.72, 0.44, 0.03, 0.38, 12, 0.12)
    dark = mat("483e34", 0.75, 0.4, 0.01, 0.46, 12, 0.047)
    warm = mat("dd9c47", 0.61, 0.39, 0.01, 0.19, 12, 0.64)
    light = mat("ffcf71", 0.41, 0.4, 0.1, 0.18, 12, 4.7)
    white = mat("fee2a6", 0.21, 0.2, 0.3, 0.2, 12, 9.3)
    # Piers are built as quadrilateral trusses. The windward bend accelerates at the foot.
    corners = v([[1, 1], [-1, 1], [-1, -1], [1, -1]])
    x = PchipInterpolator(
        [0.0, 6, 15, 32, 55, 72, 93, 115, 157, 200, 246, 277],
        [53.8, 51.3, 47.9, 41.1, 31.8, 26.8, 21.4, 16.9, 10.75, 7.0, 4.69, 3.8],
    )
    w = PchipInterpolator([0.0, 55, 115, 166, 224, 277], [8.95, 6.12, 4.88, 3.68, 2.3, 1.34])
    steps = np.r_[
        np.linspace(3.2, 54.8, 8),
        np.linspace(60, 113, 9),
        np.linspace(118, 170, 10),
        np.linspace(175, 223, 12),
        np.linspace(227, 275, 14),
    ]
    for k, target in enumerate(corners):

        def rails(y):
            dx, dz = (x(y)[:, None, None] * target + w(y)[:, None, None] * corners).transpose(
                2, 0, 1
            )
            return v(np.stack([dx, np.broadcast_to(y[:, None], dx.shape), dz], axis=2))

        pos = rails(steps)
        p0 = pos[:-1]
        p1 = pos[1:]
        thick = np.broadcast_to((0.246 + 0.76 * w(steps[:-1]) / 9)[:, None], p0.shape[:2]).ravel()

        def girder(a, b, w, d, surf):
            s.beam(a.reshape(-1, 3), b.reshape(-1, 3), w, d, surf)

        girder(p0, p1, thick, thick, burnish)
        girder(p0, np.roll(p0, -1, axis=1), thick * 0.56, thick * 0.47, burnish)
        girder(p0, np.roll(p1, -1, axis=1), thick * 0.35, thick * 0.48, burnish)
        girder(p0, np.roll(p1, 1, axis=1), thick * 0.37, thick * 0.41, dark)
        # Riveted sections of the long outer flanges and diagonal webs.
        for j in (0, 1, 2, 3):
            pa = mix(p0, p1, j / 4)
            pb = mix(p0, p1, (j + 1) / 4)
            near = np.roll(pa, -1, axis=1)
            far = np.roll(pb, -1, axis=1)
            girder(pa, mix(near, pb, 0.18), thick * 0.11, thick * 0.12, dark)
            girder(pa, mix(far, pa, 0.24), thick * 0.12, thick * 0.12, burnish)
        s.beam(
            p0[:, k] + v([target[0] * 0.39, 0.0, target[1] * 0.39]),
            p1[:, k] + v([target[0] * 0.39, 0.0, target[1] * 0.39]),
            thick.reshape(-1, 4)[:, 0] * 0.36,
            thick.reshape(-1, 4)[:, 0] * 0.28,
            warm,
        )
        # Inclined elevator shafts and lift cabins.
        a = pos.mean(axis=1)
        s.beam(a[:-1], a[1:], thick.reshape(-1, 4)[:, 0] * 2.35, 1.88, dark)
        s.beam(a[:-1] + v([0, 0, 1.1]), a[1:] + v([0, 0, 1.1]), 0.32, 0.32, gold)
        top = target * 53.0
        s.add(
            lathe([(1.5, 0.0), (1.33, 0.75), (1.2, 1.0), (0, 1.0)], 4),
            T(top[0], 0, top[1]) @ Y(pi / 4) @ S(11.45, 5.75, 11.45),
            stone,
        )
        s.box((top[0], 0.85, top[1]), (26.4, 1.7, 26.4), marble)
    for k in range(4):
        r = s.group(Y(k * pi / 2))
        s.under(r)

        # Four giant scalloped arches supporting the first promenade.
        def curve(radius, fall, depth, n=65):
            t = np.linspace(0.0, pi, n)
            return v(
                np.c_[np.cos(t) * radius, 6.7 + np.sin(t) * fall, 52.4 - np.sin(t) * 12.74 + depth]
            )

        for radx, height, z, thick, surf in [
            (42.6, 37.25, 0.25, 1.12, burnish),
            (43.24, 39.87, -0.25, 0.68, dark),
            (44.01, 41.22, -0.92, 0.43, warm),
            (42.52, 36.69, 0.35, 0.27, light),
        ]:
            p = curve(radx, height, z)
            s.beam(p[:-1], p[1:], thick, thick, surf)
        p = curve(42.6, 37.25, 0.0)
        q = curve(44.01, 41.22, -0.92)
        s.beam(p, q, 0.32, 0.38, burnish)
        s.beam(p[:-1], q[1:], 0.28, 0.25, burnish)
        high = np.c_[p[:, 0] * 0.84, p[:, 0] * 0 + 51.2, p[:, 0] * 0 + 38.5]
        s.beam(q[5:-4:2], high[5:-4:2], 0.32, 0.31, burnish)
        s.beam(q[4:-5:2], high[5:-4:2], 0.21, 0.28, burnish)
        # Deck girders, arcades, glass enclosures, trim and handrails.
        for i, (y, size, height, count) in enumerate(
            [(55, 39.5, 6.1, 28), (114, 22.94, 5.0, 15), (275.5, 9.5, 2.7, 10)]
        ):
            s.box((0, y - 0.21, size), (2 * size, 2.55, 1.1), burnish, 0.012)
            for dy, dz, wid, th, surf in [
                (0.74, 0, 1.51, 0.35, light),
                (-height, 0, 1.34, 0.66, warm),
                (-height + 0.88, 0, 0.98, 0.46, dark),
                (-0.96, 0.14, 1.43, 0.27, light),
                (2.36, -0.16, 0.19, 0.12, burnish),
                (6.37, -2.0, 2.2, 0.65, warm),
                (7.98, -1.92, 0.21, 0.56, white),
            ]:
                s.box((0, y + dy, size + dz), (size * 2.0, th, wid), surf, 0)
            for a, b, y1, y2, width, surf in [
                (size, size, 0.0, -height, 0.32, burnish),
                (size, size, 0.01, 2.38, 0.175, warm),
                (size - 2, size - 2, 0.35, 6.33, 0.52, burnish),
                (size - 2, size - 2, 6.33, 7.99, 0.23, dark),
            ]:
                xx = np.linspace(-a, a, count * 2 + 1)
                start = np.c_[xx, xx * 0 + y + y1, xx * 0 + a]
                stop = np.c_[xx * b / a, xx * 0 + y + y2, xx * 0 + b]
                s.beam(start, stop, width, width, surf)
                if y2 < 0:
                    s.beam(start[:-2], stop[2:], width, width, warm)
                    s.beam(start[2:], stop[:-2], width, width, burnish)
            if i < 2:
                p = np.linspace(-size + 1.6, size - 1.6, count // 2 + 2)
                q = series(np.c_[p, p * 0 + y + 2.3, p * 0 + size - 1.8], 1.0 if i == 0 else 0.89)
                s.add(arch(2.12, 2.46, 0.63, n=16), q, burnish)
                s.add(arch(1.96, 2.04, 0.64, n=16), q, warm)

        # Mesh cross ties on the upper shaft.
        def spine(ys):
            hh = x(ys) + w(ys)
            return v(np.c_[x(ys) - w(ys), ys, hh])

        p = spine(steps[16:])
        q = p * v([-1, 1, 1])
        for a, b in [(p, q), (p[:-1], q[1:]), (q[:-1], p[1:])]:
            s.beam(a, b, 0.23, 0.26, burnish)
        s.under(0)
    # Deck slabs have an open centre. The uppermost cabin tapers toward the aerial.
    for y, width, inner in [(55, 39.0, 20.0), (114, 22.46, 7.4), (275.5, 9.47, 0.0)]:
        for k in range(4):
            s.add(
                cube(0),
                Y(k * pi / 2)
                @ T(0, y - 0.24, (width + inner) * 0.5)
                @ S(2.0 * width, 1.75, width - inner),
                dark,
            )
        if inner > 0:
            for j in range(4):
                arm = Y(j * pi / 2.0) @ T(0.0, y + 3.1, 0.5 * (inner + width))
                s.add(
                    cube(0.017, 1),
                    arm @ S(1.48 * width, 6.22, 0.714 * (width - inner)),
                    mat("4a5254", 0.51, 0.25, 0, 0.21, 10),
                    extra=(width * 1.48, 6.0, 0.714 * (width - inner), 0.21),
                )
                s.add(
                    cube(0),
                    arm @ T(0.0, -0.18, -0.411 * (width - inner)) @ S(1.09 * width, 0.27, 0.68),
                    light,
                )
    for y, h, ra, surf in [
        (283.6, 3.0, 8.0, burnish),
        (286.6, 3.3, 6.4, dark),
        (288.6, 1.2, 7.1, light),
        (291, 3.7, 5.3, burnish),
        (293.4, 0.61, 6.7, warm),
        (295.3, 3.2, 3.3, steel),
        (297.24, 0.65, 5.2, white),
        (300, 5, 1.9, burnish),
        (308, 14, 1.16, steel),
        (317, 4, 0.72, white),
        (322, 8, 0.45, steel),
    ]:
        s.cyl((0, y, 0), ra, h, surf, n=16, b=0.012)
    for y in (298, 302, 312, 319, 326):
        s.add(ball(10, 6), T(y=y) @ S(0.61), lit("ff4e21", 4.7))
    # Thousands of individual incandescent fittings mounted to the ironwork.
    rng = np.random.default_rng(515)
    points = []
    for k in range(4):
        tt = np.sort(rng.uniform(3.5, 280, 1120))
        pp = rails(tt).mean(axis=1)
        pp[:, [0, 2]] = x(tt)[:, None] * corners[k]
        section = rng.integers(0, 4, len(tt))
        dx = rng.uniform(-1, 1, len(tt))
        zz = section % 2 == 1
        pp[:, 0] += np.where(zz, dx, np.where(section == 2, -1.0, 1.0)) * (w(tt) + 0.54)
        pp[:, 2] += np.where(~zz, dx, np.where(section == 3, 1.0, -1.0)) * (w(tt) + 0.54)
        points.append(pp)
    coords = np.concatenate(points)
    s.add(ball(5, 3), series(coords, 0.18), light)


def paris(small=False):
    s = Scene(small)
    tower(s)
    promenade(s)
    from rive import arrondissement

    arrondissement(s)
    for k in (-1, 1):
        for x, wid, z, depth, skin in [
            (83.0, 9, 0, 1900, mat("302f2b", 0.5, 0.41)),
            (66.0, 18, -418, 600, mat("222f1d", 0.02, 0.85)),
            (36.0, 20, -400, 600, mat("26351f", 0.02, 0.85)),
            (106.0, 19.0, -515.0, 990.0, mat("1a251b")),
            (35.0, 15.0, -51.0, 18.0, mat("64604b")),
        ]:
            s.box((k * x, 0.02, z), (wid, 0.04, depth), skin, 0)
        z = np.arange(-886, 802, 13.0)
        streetlight(s, np.c_[z * 0 + 91.0 * k, z * 0, z])
        z = np.arange(-746, -88, 16.0)
        streetlight(s, np.c_[z * 0 + 25.0 * k, z * 0, z], 4.7)
    # Five shallow arch spans, two stone kerbs, lamp standards on the Pont d'Iéna.
    for k in (-1, 1):
        s.box((k * 17.27, 1.473, 251), (1.24, 0.581, 158.0), stone, 0)
        z = np.arange(184, 331, 15.46)
        streetlight(s, np.c_[z * 0 + k * 16.861, z * 0 + 2.01, z])
    s.box((0, 0.681, 251.0), (35.0, 1.231, 161.0), mat("303337"), 0)
    for k in (-1.0, 1.0):
        s.add(
            cube(0),
            T(z=251.0 + k * 98.71, y=0.527) @ X(k * 0.033) @ S(34.82, 0.33, 39.12),
            mat("303337"),
        )
    for z in np.arange(184.0, 339.0, 29.35):
        s.box((0, -2.631, z), (38.0, 6.663, 3.54), stone)
        s.box((0, -0.933, z), (38.696, 0.557, 3.86), stone)
    deck = arch(0.93, 1.14, 36.0, 0.0, pi, n=38)
    for z in np.arange(198.675, 331.0, 29.35):
        s.add(deck, T(0.0, -3.22, z) @ Y(pi / 2) @ S(14.48, 3.47, 1.0), stone)
    return s


def paris_sunset(c, night=0.73):
    evening(c, night)
    c.sun = (-0.16, 0.145, -1.0)
    c.horizon = mix(v([0.92, 0.44, 0.22]), v([0.053, 0.102, 0.198]), night)
    c.sky = mix(v([0.031, 0.11, 0.21]), v([0.002, 0.012, 0.046]), night)
    c.fog = mix(v([0.42, 0.37, 0.31]), v([0.023, 0.045, 0.086]), night)
    c.density = 0.00063
    c.cloud = 0.79
    c.key = mix(v([10.0, 4.78, 1.68]), v([0.19, 0.33, 0.79]), night)
    c.rays = 0.085
    c.exposure = 0.86
    c.bloom = 1.09
    c.shadow = (0, 93, 0, 182)
    c.env = 0.35
    c.lamp(0, (0, 296, 0), (394.0, 499.0, 781.0), 1.56, 0.28)
    for i, xyz in enumerate([(-58, 7, 48), (58, 7, 48), (-48, 7, -46), (48, 7, -46)]):
        c.lamp(1 + i, xyz, (1720.0, 704.0, 176.0), 3.8, 0.046)


def promenade(s):
    from canopy import copses
    from quarter import avenue
    from arena import spectator

    rng = np.random.default_rng(411)
    # Structured lines of plane trees on both banks and garden edges.
    for sign in (-1, 1):
        for j, (x, z0, z1) in enumerate(
            [
                (59.0, -790.0, -105.0),
                (99.0, -745, 105),
                (110.0, 368.0, 635.0),
                (46.0, -873.0, -137.0),
                (79.0, -725.0, -109.0),
                (111.0, -921.0, 119.0),
                (123.0, -780.0, 92.0),
            ]
        ):
            z = np.arange(z0, z1, 8.52)
            xx = np.full_like(z, sign * x)
            hh = rng.uniform(8.73, 15.46, len(z))
            pos = np.c_[xx, np.full_like(z, 0.01), z]
            near = abs(z) < 234.0
            copses(s, pos[near], hh[near], lod=1, seed=j + 16)
            copses(s, pos[~near], hh[~near], lod=0, seed=j + 6)
        for bank in [164.0, 357.0]:
            x = np.arange(36.0, 235.0, 11.14) * sign
            copses(
                s,
                np.c_[x, np.full_like(x, 1.96), np.full_like(x, bank)],
                rng.uniform(9.84, 16.938, len(x)),
                lod=1,
                seed=sign + 31,
            )
            s.box((sign * 127.0, 0.386, bank), (211.0, 1.064, 15.29), stone, 0.0)
        # Stone bollards and iron parapets on the bridge.
        x = 16.714 * sign
        z = np.arange(172.0, 331.0, 3.411)
        s.add(
            cube(0.04, 1),
            series(np.c_[np.full_like(z, x), z * 0 + 1.93, z]) @ S(0.413, 1.178, 0.47),
            stone,
        )
        for y in [1.617, 2.0, 2.524]:
            s.box((x, y, 251.0), (0.125, 0.127, 158.0), gun, 0.0)
        z = np.arange(172.0, 331.0, 0.416)
        s.add(
            cube(0.0),
            series(np.c_[np.full_like(z, x), z * 0 + 1.899, z]) @ S(0.06, 1.112, 0.065),
            black,
        )
        z = np.arange(-27.0, 136.0, 6.461)
        s.add(
            drum(10, 0.071),
            series(np.c_[np.full_like(z, 21.04 * sign), z * 0 + 0.49, z]) @ S(0.189, 0.978, 0.189),
            gun,
        )
        z = np.arange(-71.0, 127.0, 17.69)
        streetlight(s, np.c_[np.full_like(z, 29.476 * sign), z * 0, z], 7.381)
        q = np.arange(-693.0, 84.0, 6.9)
        s.add(
            cube(0),
            series(np.c_[np.full_like(q, 83.0 * sign), q * 0 + 0.064, q]) @ S(0.123, 0.021, 3.1),
            marble,
        )
    avenue(
        s,
        [
            ((-395.0, 0.122, 115.91), (411.0, 0.122, 115.91), 4, 3.31, 47),
            ((-311.0, 1.01, 362.21), (331.0, 1.01, 362.21), 4, 3.12, 37),
            ((83.0, 0.094, -898.0), (83.0, 0.094, 91.0), 2, 3.53, 64),
            ((-83.0, 0.094, -898.0), (-83.0, 0.094, 91.0), 2, 3.53, 67),
        ],
    )
    for k in (-1, 1):
        pos = np.c_[
            rng.uniform(17.0, 62.0, 716) * k, np.full(716, 0.072), rng.uniform(-83.0, 84.0, 716)
        ]
        xy = rng.uniform(0.867, 1.071, len(pos))
        outfits = v(
            [
                mat(x, 0.063, 0.76, 0.0, 0.247, 14, 2.0, 0.081)
                for x in ("4e3822", "374054", "141c2a", "14243c", "e0cd98", "201d1c")
            ]
        )
        mats = outfits[rng.integers(len(outfits), size=len(pos))]
        mats[:, 8] = rng.uniform(0.0, 6.27, len(pos))
        s.add(spectator(0, False), series(pos, xy, rng.uniform(-1.41, 1.41, len(pos))), mats)
    for k in range(4):
        # The lower deck seen through the vault is cross-braced, including the void in the middle.
        rot = Y(k * pi / 2.0)
        xs = np.arange(-37.0, 37.0, 2.317)
        v0 = np.stack([xs, xs * 0 + 52.98, xs * 0 + 38.88], axis=-1)
        v1 = np.stack([xs, xs * 0 + 52.98, xs * 0 + 14.17], axis=-1)
        mid = (v0 + v1) * 0.5
        a0 = mat("62431e", 0.73, 0.429, 0.013, 0.59, 12, 0.134)
        a1 = mat("755638", 0.818, 0.345, 0.013, 0.59, 12, 0.17)
        a2 = mat("e38132", 0.633, 0.314, 0.03, 0.29, 12, 1.138)
        sets = [
            (v0, v1, 0.36, 0.43, a0),
            (v0[:-1], mid[1:] - 0.47, 0.142, 0.197, a1),
            (v1[:-1], mid[1:] - 0.47, 0.142, 0.197, a1),
            (mid[:-1], mid[1:], 0.237, 0.316, a2),
            (v0 - 0.74, v1 - 0.74, 0.089, 0.238, a1),
        ]
        for a, b, w, d, surf in sets:
            s.add(cube(0.0), rot @ bar(a, b, w, d), surf)
        for h in (52.0, 52.71, 53.79):
            s.add(cube(0), rot @ T(0.0, h, 18.733) @ S(39.0, 0.273, 0.451), a2 if h > 52.3 else a1)
        for h, b in [(54.8, 39.0), (114.0, 22.93)]:
            p0 = np.arange(-b + 0.4, b - 0.3, 0.659)
            s.add(
                cube(0),
                rot
                @ series(np.c_[p0, p0 * 0 + h + 1.91, p0 * 0 + b + 0.22])
                @ S(0.068, 2.1, 0.139),
                a1,
            )
            s.add(
                ball(6, 4),
                rot @ series(np.c_[p0, p0 * 0 + h + 2.873, p0 * 0 + b + 0.22]) @ S(0.092),
                lit("ffe7bc", 5.81),
            )
        # Upper gallery lamps make distinct points as the camera passes the deck.
        x = np.arange(-36.0, 36.0, 0.78)
        p0 = rot @ series(np.c_[x, x * 0 + 58.43, x * 0 + 38.741])
        s.add(cube(0.0), p0 @ S(0.551, 2.74, 0.073), mat("56370e", 0.669, 0.23, 0.55, 0.311))
        s.add(cube(0.0), p0 @ T(0.0, -0.52, 0.146) @ S(0.481, 1.183, 0.074), lit("feb155", 1.9))
    # Recessed soffit beneath the two public galleries. Deepening rings avoid
    # a flat unlit rectangle when the dolly runs under the lower platform.
    for h, outer in [(51.81, 18.3), (110.61, 8.48)]:
        for i in range(4):
            w = outer - i * 0.839
            for k in range(4):
                circuit = Y(k * pi / 2.0) @ T(0.0, h + i * 0.32, w)
                s.add(
                    cube(0),
                    circuit @ S(2 * w, 0.198, 0.263),
                    mat("744023", 0.654, 0.353, 0.16, 0.431, 12, 0.496),
                )
                s.add(cube(0.0), circuit @ T(y=-0.096) @ S(2 * w, 0.063, 0.078), lit("ffe0a2", 2.4))
        for d in range(4):
            edge = Y(d * pi / 2.0)
            for level in range(3):
                rim = outer * 0.874 - 0.173 * level
                s.add(
                    cube(0),
                    edge @ T(y=h + level * 0.57, z=rim) @ S(rim * 2.04, 0.421, 0.295),
                    mat("af8150", 0.41, 0.4, 0.24, 0.51),
                )
            xs = np.linspace(-outer * 0.85, outer * 0.85, 20)
            a = edge @ series(
                np.c_[xs, np.full_like(xs, h + 1.79), np.full_like(xs, outer * 0.846)]
            )
            s.add(cube(0), a @ S(0.196, 3.8, 0.241), mat("896445", 0.71, 0.4, 0.07, 0.45))
            for j in (1, -1):
                s.add(
                    cube(0),
                    a @ T(x=outer * 0.046) @ Z(j * 0.475) @ S(0.111, 3.923, 0.111),
                    mat("cc7d2f", 0.73, 0.34, 0.23, 0.427),
                )
            s.add(ball(9, 5), a @ T(y=-2.211) @ S(0.168), lit("ffedd0", 11.44))
        s.hoop((0, h - 0.19, 0.0), outer * 0.764, 0.187, bronze)
        s.hoop((0, h - 0.316, 0.0), outer * 0.769, 0.061, lit("ffbf61", 2.931))
    # Slow, individually timed bulbs travelling up the ironwork.
    ys = rng.uniform(5.41, 288.6, 2391)
    curve = PchipInterpolator(
        [0.0, 6, 15, 32, 55, 72, 93, 115, 157, 200, 246, 277, 291],
        [53.8, 51.3, 47.9, 41.1, 31.8, 26.8, 21.4, 16.9, 10.75, 7.0, 4.69, 3.8, 2.8],
    )
    rr = curve(ys)
    size = 1.1 + 8.8 * np.exp(-ys / 134.0)
    v1 = rng.integers(0, 2, (len(ys), 2)) * 2.0 - 1.0
    v2 = np.stack([np.full_like(rr, 1.0), rng.uniform(-0.94, 0.97, len(rr))], axis=1)
    v2[::2] = v2[::2, ::-1]
    pts = (rr[:, None] + v2 * size[:, None]) * v1
    s.add(
        ball(5, 3),
        series(np.c_[pts[:, 0], ys, pts[:, 1]], rng.uniform(0.062, 0.194, len(pts))),
        mat("fff4cd", 0.017, 0.19, 0.16, 0.0, 76),
    )


def afterglow(c):
    c.type = 76.0
    c.horizon = (0.069, 0.099, 0.178)
    c.sky = (0.004, 0.016, 0.051)
    c.fog = (0.019, 0.038, 0.073)
    c.density = 0.000838
    c.key = (0.314, 0.417, 0.712)
    c.sun = (0.013, 0.167, -1.0)
    c.sunSize = 0.0
    c.cloud = 1.188
    c.stars = 0.24
    c.bloom = 0.918
    c.ambient = 0.441
    c.exposure = 0.697
    c.lamp(0, (0, 296, 0), (297.0, 389.0, 617.0), 1.81, 0.238)
    c.probe = (8, 0.33, 0.117)
    c.env = 0.516
    c.contrast = 1.08
    c.glow = 0.947
    c.warm = 0.237
    c.aux[1, 0] = 1.378
