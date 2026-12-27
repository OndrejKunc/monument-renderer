"""Light on stone. Doric order, hand-built metopes and four concentric vaulted galleries."""

from city import *
from antique import *
from seal import star
from forum import acropolis, pediment, blocks_of_stone, rome_arcades, foro

lime = mat("d0bf9d", 0.045, 0.76, 0, 0.51, 6)
chalk = mat("e5d7bb", 0.03, 0.66, 0, 0.51, 6)
sienna = mat("916447", 0.037, 0.82, 0, 0.71, 6)
clay = mat("895637", 0.061, 0.69, 0, 0.41, 6)
crypt = mat("605241", 0.057, 0.81, 0, 0.68, 6)
cenotaph = mat("958064", 0.04, 0.8, 0, 0.4, 6, 1)
cornice = mat("e4c691", 0.21, 0.62, 0, 0.47, 6)
azure = mat("173355", 0.31, 0.45, 0, 0.46, 6)


def doric(s, ms, grooves=True):
    # The entasis is visible at distance against the sky.
    shaft = [
        (0.975, 0.0),
        (0.975, 0.3),
        (0.961, 1.3),
        (0.931, 3.8),
        (0.885, 6.1),
        (0.792, 9.21),
        (0.79, 9.43),
    ]
    head = [
        (0.78, 9.42),
        (0.84, 9.46),
        (0.85, 9.49),
        (0.82, 9.54),
        (0.87, 9.58),
        (0.9, 9.67),
        (0.99, 9.76),
        (1.01, 9.88),
        (1.024, 9.97),
        (1.021, 10.06),
    ]
    s.add(
        lathe(shaft, 120 if grooves else 40, 20 if grooves else 0, 0.031 if grooves else 0),
        ms,
        lime,
    )
    s.add(lathe(head, 40), ms, chalk)
    for y, r in [(9.35, 0.8), (9.40, 0.802), (9.54, 0.871), (9.63, 0.901)]:
        s.add(drum(24, 0), ms @ T(y=y) @ S(r, 0.028, r), cornice)
    s.add(cube(0.017, 1), ms @ T(y=10.30) @ S(2.23, 0.56, 2.23), chalk)
    # Subtle axial stone joints in the drums.
    if grooves:
        for i in range(1, 8):
            y = i * 1.14
            r = float(np.interp(y, [q[1] for q in shaft], [q[0] for q in shaft]))
            s.add(drum(40, 0), ms @ T(y=y) @ S(r * 1.008, 0.018, r * 1.008), cenotaph)


def temple(small=False):
    s = Scene(small)
    acropolis(s)
    blocks_of_stone(s)
    s.box((0, -0.8, 0), (78, 0.78, 130), mat("ac916e", 0.085, 0.748, 0.0, 0.77, 78), 0.002)
    for i in range(4):
        s.box((0, -0.154 + 0.369 * i, 0), (34.18 - i, 0.366, 72.32 - i), lime, 0.008)
    xx = np.linspace(-13.96, 13.96, 8)
    zz = np.linspace(-33.4, 33.4, 17)
    m = np.stack(
        [
            T(a, 1.136, b)
            for a in xx
            for b in zz
            if abs(a) > 13.9 or abs(b) > 33 or (27 < abs(b) < 30 and abs(a) < 12)
        ]
    )
    doric(s, m)
    for h, dh, w, skin in [
        (11.85, 0.29, 31.27, lime),
        (12.48, 1.0, 31.13, lime),
        (13.06, 0.14, 31.25, chalk),
        (13.7, 1.15, 30.77, cenotaph),
        (14.36, 0.18, 31.4, chalk),
        (14.61, 0.38, 31.93, lime),
        (14.85, 0.13, 32.07, cornice),
    ]:
        s.box((0, h, 0), (w, dh, w + 38.88), skin, 0.004)
    # Triglyphs and metopes alternating around the perimeter.
    for k in range(4):
        r = s.group(Y(k * pi / 2))
        s.under(r)
        a, b, count = (14.13, 34.87, 15) if k % 2 == 0 else (33.4, 15.46, 33)
        t = np.linspace(-a, a, count)
        ms = series(np.c_[t, t * 0 + 13.716, t * 0 + b], 1)
        s.add(cube(0.017, 1), ms @ S(0.806, 1.14, 0.26), lime)
        for j in (-1, 0, 1):
            s.add(cube(0.0), ms @ T(j * 0.258, 0, 0.142) @ S(0.094, 1.11, 0.046), crypt)
        metopes = ms[:-1] @ T(a / (count - 1), 0, 0.05)
        s.add(cube(0.0), metopes @ S(1.09, 1.1, 0.19), chalk)
        s.add(
            drum(24, 0.15),
            metopes @ T(z=0.128) @ X(pi / 2) @ S(0.38, 0.16, 0.38),
            ancient("ceab78"),
        )
        # Mutules along the eaves.
        t = np.linspace(-a - 0.8, a + 0.8, count * 4)
        s.add(
            cube(0),
            series(np.c_[t, t * 0 + 14.28, t * 0 + (b + 0.26)], 1.0) @ S(0.28, 0.158, 0.39),
            cornice,
        )
        if k % 2 == 0:
            if k == 0:
                pediment(s, b)
            s.add(solid([(-15.53, 0), (15.53, 0), (0, 3.94)], 0.86), T(0, 14.87, b - 0.22), lime)
            s.add(solid([(-13.22, 0), (13.22, 0), (0, 3.28)], 0.04), T(0, 14.97, b + 0.213), crypt)
            s.box((0, 14.958, b + 0.44), (31.91, 0.158, 0.935), cornice)
            for sign in (-1, 1):
                for dh, dd, width, skin in [
                    (0.0, 0.73, 0.47, lime),
                    (0.28, 0.96, 0.17, cornice),
                    (0.43, 1.24, 0.16, chalk),
                ]:
                    s.beam(
                        (0, 18.75 + dh, b + 0.29),
                        (16.21 * sign, 14.73 + dh, b + 0.29),
                        width,
                        dd,
                        skin,
                    )
            # Radiating pediment over a bronze shield.
            center = T(0, 16.36, b + 0.28)
            for r, th, dx, skin in [
                (1.19, 0.137, 0.03, bronze),
                (1.08, 0.22, 0.07, gold),
                (1.0, 0.239, 0.09, azure),
            ]:
                s.add(drum(60, 0.04), center @ T(z=dx) @ X(pi / 2) @ S(r, th, r), skin)
            s.add(star(), center @ T(z=0.22) @ S(0.816, 0.816, 0.321), gold)
            for sign in (-1, 1):
                for i in range(0 if k == 0 else 14):
                    a = i / 13
                    s.beam(
                        (sign * 1.12, 15.19 + a * 2.52, b + 0.253),
                        (sign * (11.24 - 9.16 * a), 15.08 + 0.158 * i, b + 0.253),
                        0.074,
                        0.136,
                        cornice,
                    )
            for x, high in [(0, 19.24), (-15.39, 15.47), (15.39, 15.47)]:
                s.add(
                    lathe(
                        [
                            (0.0, 0.0),
                            (0.45, 0.0),
                            (0.44, 0.18),
                            (0.19, 0.31),
                            (0.26, 0.64),
                            (0.11, 0.87),
                            (0.0, 1.13),
                        ],
                        18,
                        6,
                        0.1,
                    ),
                    T(x, high, b + 0.25),
                    cornice,
                )
        s.under(0)
    for k in (-1, 1):
        m = T(k * 7.9, 16.98, 0) @ Z(-k * 0.243)
        s.add(cube(0.016, 1), m @ S(16.66, 0.47, 69.48), clay)
        a = np.linspace(-34, 34, 168)
        s.add(
            cube(0), m @ series(np.c_[a * 0, a * 0 + 0.26, a], 1.0) @ S(16.37, 0.097, 0.083), sienna
        )
        s.box((10.61 * k, 6.0, 0), (0.9, 12.19, 51.25), cenotaph, 0.007)
        s.box((6.82 * k, 6.0, 25.29), (6.86, 12.19, 1.12), cenotaph, 0.008)
        s.box((3.43 * k, 6.0, 25.96), (0.41, 9.69, 0.75), cornice, 0.022)
        s.box((1.69 * k, 5.63, 25.71), (3.36, 8.94, 0.39), ancient("654124"), 0.009)
        for x in range(3):
            for i in range(8):
                s.box(
                    (k * (0.61 + 1.068 * x), 1.81 + 1.074 * i, 25.98),
                    (0.89, 0.88, 0.12),
                    bronze,
                    0.047,
                )
    s.box((0, 10.54, 25.63), (8.44, 0.68, 1.93), cornice)
    # Bronze lamps with real bowls at either side.
    for sign in (-1, 1):
        p = T(sign * 7.9, 1.1, 35.06)
        s.add(
            lathe(
                [
                    (0, 0),
                    (0.79, 0),
                    (0.71, 0.34),
                    (0.55, 0.38),
                    (0.36, 0.56),
                    (0.30, 1.9),
                    (0.49, 2.02),
                    (0.84, 2.21),
                    (0.9, 2.36),
                    (0.86, 2.39),
                    (0.3, 2.17),
                    (0, 2.17),
                ],
                40,
            ),
            p,
            bronze,
        )
        s.add(drum(32, 0), p @ T(y=2.34) @ S(0.83, 0.045, 0.83), fire)
        spray(
            s,
            122,
            pos=(sign * 7.9, 3.46, 35.06),
            spread=(0.78, 0.008, 0.38),
            vel=(0.24, 2.35, 0.06),
            variation=(0.28, 0.6, 0.23),
            color=(12, 3, 0.12),
            r=0.013,
            mode=2,
            g=(0, -3.6, 0),
            life=0.64,
            seed=sign + 23,
        )
    foothills(s, 686, 61.0, -39.7)
    spray(
        s,
        2700,
        pos=(0, 8, 32),
        spread=(19.0, 15.0, 12.0),
        vel=(0.4, 0.51, -0.08),
        r=0.015,
        life=4.0,
        color=(2.7, 1.62, 0.75),
    )
    return s


def helas(c):
    boreal(c)
    c.type = 77.0
    c.sun = (-0.927, 0.54, 0.32)
    c.sky = (0.031, 0.096, 0.226)
    c.key = (6.3, 4.52, 2.54)
    c.horizon = (0.88, 0.77, 0.48)
    c.fog = (0.158, 0.183, 0.217)
    c.density = 0.0024
    c.exposure = 0.57
    c.cloud = 1.253
    c.probe = (2, 0.37, 0.186)
    c.contrast = 1.07
    c.penumbra = 0.019
    c.shadow = (0, 8, 30, 24)
    c.env = 0.56
    c.rays = 0.3
    c.bloom = 0.64
    for i, k in enumerate((-1, 1)):
        c.lamp(
            i,
            (7.9 * k, 3.91, 35.1),
            v([14.0, 4.7, 1.2]) * (1.0 + 0.18 * sin(12 * c.t + 4.0 * k)),
            0.71,
            0.034,
        )


def amphitheatre(small=False):
    s = Scene(small)
    from palatine import paving, palazzo, restoration

    s.cyl((0.0, -2.21, 0.0), 423.0, 4.36, paving, n=172, b=0.0)
    foro(s)
    foothills(s, 840.0, 69.0, -1.6)
    # An ellipse, 80 arch bays. The missing outer shell opens onto the arena.
    gen = np.random.default_rng(216)
    body = mat("bfa382", 0.03, 0.82, 0, 0.23, 183, 1)
    fill = mat("93715e", 0.01, 0.8, 0, 0.16, 183, 2)
    brick = mat("724833", 0.02, 0.76, 0, 0.23, 181, 0)
    archA = arch(2.025, 2.52, 1.28, n=18)
    archB = arch(2.01, 2.08, 1.41, n=16)
    archC = arch(2.04, 2.72, 1.28, n=16)
    scroll = lathe(
        [
            (0.61, 0.0),
            (0.64, 0.21),
            (0.525, 0.29),
            (0.545, 0.43),
            (0.49, 0.54),
            (0.43, 3.8),
            (0.396, 7.36),
            (0.48, 7.52),
            (0.53, 7.74),
            (0.55, 7.92),
            (0.664, 8.07),
        ],
        16,
    )
    count = 80
    angles = np.arange(count) * tau / count
    # Ground tiers and three arcades.
    for layer, (rx, rz, num) in enumerate(
        [(93.0, 78.0, 4), (85.0, 70.0, 3), (75.0, 60.0, 3), (63.0, 48.0, 2), (53.0, 38.0, 2)]
    ):
        a = angles
        x = rx * np.sin(a)
        z = rz * np.cos(a)
        yaw = np.arctan2(np.sin(a) / rx, np.cos(a) / rz)
        width = np.hypot(rx * np.cos(a), rz * np.sin(a)) * tau / count
        span = np.c_[width / 6.7, width * 0 + 1.0, width * 0 + 1.0]
        heights = [0.0, 12.89, 24.5, 35.86, 48.0]
        for k in range(num):
            keep = np.ones(count, bool)
            if layer == 0:
                keep = np.cos(a + 1.24) > -0.13 + 0.08 * k
            elif layer == 1 and k == 2:
                keep = np.cos(a - 1.42) < 0.4
            elif layer == 2 and k == 2:
                keep = np.cos(a - 1.49) < 0.26
            if layer > 0 and k > 0:
                keep &= gen.random(count) > 0.044
            if not keep.any():
                continue
            y0 = heights[k]

            def group(offset, offsetY, rot=yaw):
                return series(np.c_[x, y0 + x * 0 + offsetY, z][keep], span[keep], rot[keep]) @ T(
                    offset
                )

            v1 = group((0.0, 0.0, 0.0), 0.0)
            if layer == 0:
                palazzo(s, v1, k, 5.19 if k else 6.43)
                restoration(s, v1, k)
            surf = body if layer == 0 else fill if layer <= 1 else brick
            if k < 3:
                base = 5.19 if k else 6.43
                for d in (-1.0, 1.0):
                    s.add(cube(0), v1 @ T(d * 2.694, base * 0.5, 0) @ S(1.383, base, 3.23), surf)
                    s.add(
                        cube(0),
                        v1 @ T(d * 2.696, base - 0.12, 0) @ S(1.51, 0.294, 3.48),
                        cornice if layer == 0 else surf,
                    )
                    s.add(cube(0), v1 @ T(d * 2.663, base + 1.26, 0) @ S(1.49, 2.53, 3.19), surf)
                s.add(archA if layer < 2 else archC, v1 @ T(0, base, 0) @ S(1, 1, 2.54), surf)
                cap = heights[k + 1] - y0 - (base + 2.42)
                s.add(cube(0), v1 @ T(0, base + 2.4 + 0.5 * cap, 0) @ S(6.76, cap, 3.23), surf)
                for dy, h, thick, paint in [
                    (-0.19, 0.34, 4.3, lime),
                    (-0.67, 0.51, 3.66, cornice),
                    (-1.09, 0.22, 3.46, cornice),
                    (-2.01, 0.31, 3.72, chalk),
                ]:
                    s.add(
                        cube(0),
                        v1 @ T(0, heights[k + 1] - y0 + dy, 0) @ S(6.83, h, thick),
                        paint if layer == 0 else surf,
                    )
                if layer == 0:
                    rome_arcades(s, v1, base, k)
                    s.add(archB, v1 @ T(0, base, 1.56) @ S(1, 1, 0.35), chalk)
                    s.add(
                        scroll,
                        v1 @ T(-3.31, 1.0, 1.62) @ S(1.0, 1.22 if not k else 1.08, 1.0),
                        lime,
                    )
                    s.add(cube(0.017, 1), v1 @ T(-3.31, 0.53, 1.62) @ S(1.56, 1.06, 1.07), cornice)
                    s.add(
                        cube(0.012, 1), v1 @ T(-3.31, base + 3.03, 1.64) @ S(1.45, 0.42, 1.4), chalk
                    )
                    s.add(cube(0.03, 1), v1 @ T(0, base + 2.36, 1.61) @ S(0.56, 0.76, 0.53), lime)
                    if k > 0:
                        s.add(cube(0), v1 @ T(0, 0.52, 1.31) @ S(4.54, 1.04, 0.46), lime)
                # Retaining walls behind the vaults.
                if layer < 3:
                    s.add(
                        cube(0),
                        v1 @ T(-3.23, base * 0.641, -4.32) @ S(0.78, 1.3 * base, 6.17),
                        fill if layer == 0 else brick,
                    )
                    s.add(
                        cube(0),
                        v1 @ T(0, heights[k + 1] - y0 - 1.01, -4.14) @ S(6.7, 1.49, 6.4),
                        fill,
                    )
            else:
                for d in (-1, 1):
                    s.add(cube(0), v1 @ T(d * 2.21, 6.0, 0) @ S(2.31, 12.0, 3.18), surf)
                    s.add(cube(0), v1 @ T(d * 1.04, 5.75, 1.56) @ S(0.21, 3.25, 0.25), lime)
                s.add(cube(0), v1 @ T(0, 2.13, 0) @ S(6.8, 4.26, 3.24), surf)
                s.add(cube(0), v1 @ T(0, 9.78, 0) @ S(6.8, 4.91, 3.27), surf)
                s.add(cube(0), v1[::2] @ T(0, 5.83, 0) @ S(2.34, 3.22, 3.2), surf)
                s.add(cube(0), v1 @ T(-3.32, 5.24, 1.74) @ S(1.01, 10.48, 0.61), lime)
                for h, dh, skin in [
                    (1.2, 0.3, cornice),
                    (10.58, 0.39, chalk),
                    (11.0, 0.22, cornice),
                    (12.06, 0.31, chalk),
                ]:
                    s.add(cube(0), v1 @ T(0, h, 0) @ S(6.8, dh, 4.24), skin)
                # Tufa plugs, broken edge stones and recessed fastening holes.
                h0 = gen.uniform(0.031, 0.467, len(v1))
                m0 = v1.copy()
                m0[:, 1, 3] += 12.063 + h0 * 0.5
                s.add(
                    cube(0.024, 1),
                    m0
                    @ S(6.654, 1.0, 3.09)
                    @ series(np.zeros((len(v1), 3)), np.c_[1.0 + h0 * 0.06, h0, 1.0 - h0 * 0.21]),
                    surf,
                )
                for x0 in (-2.0, 0.0, 2.0):
                    s.add(cube(0), v1 @ T(x0, 9.31, 1.91) @ S(0.514, 0.68, 1.43), cornice)
    # Crumbling internal rings and radial partitions exposed where the high facade fell.
    for i in range(25):
        a = angles + 0.5 * pi / 40
        r = 44 + i * 0.64
        s.add(
            cube(0),
            series(
                np.c_[(r + 5) * np.sin(a), np.full(80, i * 0.59), (0.83 * r - 2) * np.cos(a)],
                np.c_[a * 0 + r * 0.091, a * 0 + 0.73, a * 0 + 1.4],
                a,
            ),
            fill,
        )
    pos = gen.uniform([-44, 0, -28], [44, 0, 28], (350, 3))
    pos = pos[(pos[:, 0] / 42) ** 2 + (pos[:, 2] / 28) ** 2 < 1]
    s.add(
        cube(0.012, 1),
        series(
            pos,
            gen.uniform([0.8, 1.2, 0.8], [5.3, 7.6, 2.2], pos.shape),
            gen.uniform(-0.11, 0.11, len(pos)),
        ),
        brick,
    )
    spray(
        s,
        5400,
        pos=(0, 22, 82),
        spread=(108.0, 38.0, 44.0),
        vel=(1.61, -0.43, 0.2),
        r=0.037,
        life=5,
        color=(4.0, 2.0, 0.57),
    )
    return s


def rome(c):
    boreal(c)
    c.sun = (-0.2, 0.14, -1.0)
    c.horizon = (0.82, 0.38, 0.163)
    c.sky = (0.036, 0.068, 0.103)
    c.fog = (0.23, 0.154, 0.105)
    c.density = 0.0035
    c.key = (9.21, 4.1, 1.55)
    c.env = 0.34
    c.shadow = (0, 21, 50, 109)
    c.sunSize = 1.43
    c.rays = 0.223
    c.cloud = 1.261
    c.bloom = 0.77
    c.exposure = 0.72
    c.probe = (2, 0.607, 0.238)
    c.ambient = 0.72
    c.density = 0.00267
    c.penumbra = 0.013
    c.lamp(0, (-88.0, 46.0, 119.0), (2143.0, 1132.0, 547.0), 17.8, 0.0)
