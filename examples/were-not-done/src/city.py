"""Modular city blocks and civic flags. Everything is built to world scale."""

from form import *
from look import *
from embers import spray


def evening(c, night=0.4):
    # The single variable switches on lights at the end of civil twilight.
    a = night
    c.key = mix(v([6.7, 3.98, 1.9]), v([0.45, 0.62, 1.0]), a)
    c.sky = mix(v([0.046, 0.134, 0.265]), v([0.003, 0.009, 0.031]), a)
    c.horizon = mix(v([0.94, 0.68, 0.45]), v([0.062, 0.113, 0.2]), a)
    c.fog = mix(v([0.32, 0.37, 0.45]), v([0.031, 0.057, 0.12]), a)
    c.aux[1, 0] = 0.035 + 1.33 * a * a
    c.sun = (-0.16, 0.16 - 0.07 * a, -1.0)
    c.sunSize = 1.77 * (1.0 - a)
    c.cloud = 0.78
    c.bloom = 0.79
    c.density = 0.001
    c.env = 0.54
    c.rays = 0.12
    c.ambient = 0.64
    c.exposure = 0.62 + a * 0.27
    c.stars = 0.5 * a


def blocks(s, spacing=28.0, distance=1500.0, keep=None, seed=5, y=0, style=0):
    # Dressed-stone facades around a network of avenues, with mansard rooflines.
    gen = np.random.default_rng(seed)
    n = ceil(distance / spacing)
    ix, iz = np.mgrid[-n:n, -n:n]
    x = (ix + 0.5 + (iz // 5 % 2) * 0.28) * spacing
    z = (iz + 0.5) * spacing
    sel = ix * ix + iz * iz < n * n
    if keep is not None:
        sel &= keep(x, z)
    x = x[sel]
    z = z[sel]
    num = len(x)
    w = gen.uniform(0.62, 0.95, num) * spacing
    d = gen.uniform(0.56, 0.94, num) * spacing
    h = gen.uniform(11, 26, num) + gen.random(num) ** 15 * 6.0
    h *= 1.0 + style * 0.32
    tile = v(gen.uniform(-0.041, 0.041, num) + ((z // 170) % 3 - 1) * 0.056)
    pos = np.c_[x, y + 0.5 * h, z]
    m = series(pos, np.c_[w, h, d], tile)
    pigment = np.repeat(v(mat("aca28d", 0.13, 0.77, 0, 0.62, 72, style))[None], num, axis=0)
    pigment[:, :3] *= gen.uniform(0.55, 1.16, (num, 1))
    s.add(cube(0), m, pigment, extra=np.c_[w, h, d, gen.random(num)])
    roof = lathe([(1.44, 0.0), (1.2, 0.51), (0.77, 1.0), (0.0, 1.0)], 4).place(Y(pi / 4))
    s.add(
        roof,
        series(np.c_[x, y + h - 0.12, z], np.c_[w * 0.5, h * 0.185, d * 0.5], tile),
        mat("455568", 0.24, 0.5, 0, 0.64, 73),
    )

    def satellite(mask, px, py, pz, size, surf):
        mats = series(np.stack([px, py, pz], axis=-1), size, tile)
        s.add(cube(0), mats[mask], surf)

    sel = x * x + z * z < 750**2
    if sel.any():
        for k in (-1, 1):
            satellite(
                sel,
                x + w * 0.35 * k,
                y + h * 1.14,
                z + d * 0.33,
                np.c_[w * 0.1, h * 0.14, w * 0.065],
                stone,
            )
    from quarter import roofscape

    roofscape(s, x, y, z, w, h, d, tile, gen, seed, style)
    # Pinlights along street fronts remain attached to the street.
    m = gen.random(num) > 0.58
    a = spray(
        s,
        int(m.sum()),
        vel=(0, 0, 0),
        variation=(0, 0, 0),
        spread=(0, 0, 0),
        color=(12, 5.1, 1.4),
        mode=4,
        r=0.51,
        seed=133 + seed,
    )
    a[:, :3] = np.c_[x, w * 0 + y + 4.4, z + spacing * 0.5][m]


def ground(s, width=3500.0, surf=None, y=0):
    s.box((0, y - 1.6, 0), (width, 3.2, width), surf or mat("362f2b", 0.36, 0.52, 0, 0.57, 11), 0)


def streetlight(s, positions, height=6.0):
    mt = series(positions, height / 6)
    s.add(
        lathe(
            [
                (0.0, 0.0),
                (0.34, 0.0),
                (0.34, 0.16),
                (0.217, 0.23),
                (0.18, 0.89),
                (0.115, 1.18),
                (0.071, 5.27),
                (0.26, 5.6),
                (0.27, 5.62),
            ],
            8,
        ),
        mt,
        gun,
    )
    s.add(lathe([(0.18, 5.56), (0.31, 5.99), (0.03, 6.1)], 6), mt, lit("ffcb72", 5.0))
    s.add(lathe([(0.36, 6.0), (0.32, 6.1), (0.054, 6.28), (0.025, 6.49)], 8), mt, black)


def banner(s, h=3.6, height=7.0, phase=0.38, detail=1, rope=True, flag=0):
    # Flag plane starts at local x=0, y=height. Its hoist has zero dynamic offset.
    w = h * {
        2: 5 / 3,
        5: 1.6,
        6: 1.6,
        7: 18 / 11,
        9: 1.625,
        10: 2.0,
        13: 1.5,
        14: 3 / 2,
        15: 1.5,
    }.get(flag, 1.5)
    main = mat("073d9b", 0.043, 0.55, 0, 0.27, 7, flag, phase)
    m = T(w * 0.5, height - h * 0.5, 0) @ S(w, h, h)
    s.add(panel(*[(31, 21), (100, 70), (336, 224)][detail]), m, main)
    r = h * 0.011
    s.cyl(
        (-r, 0.5 * (height + 0.16 * h), 0),
        r,
        height + 0.16 * h,
        steel,
        n=(10, 18, 40)[detail],
        b=0.0,
    )
    s.add(ball(16, 10), T(-r, height + h * 0.149, 0) @ S(r * 2.35), gold)
    if rope and detail > 0:
        ys = np.linspace(height - height * 0.001, height - h, 13)
        for j, y in enumerate(ys):
            s.hoop((-0.63 * r, y, 0.0), 1.81 * r, 0.169 * r, steel, n=24)
            s.cyl((-r, y, 0.0), 1.17 * r, 0.317 * r, steel, n=20, b=0.0)
        s.hoop((-r, height + 0.161 * h, 0.0), 2.373 * r, 0.136 * r, bronze, n=24)
        s.link((-r * 2.23, height, 0.0), (-r * 1.53, 0.39 * height, 0.0), 0.13 * r, marble)
    if rope:
        for i in [0, 0.5, 1.0]:
            s.cyl((-r, height - h * i, 0), r * 1.43, r * 2.4, gold, n=16)
        s.cyl((-r * 2.5, height * 0.526, 0), r * 0.18, height * 1.049, marble, n=8, b=0)
        s.cyl((-r, height * 0.157, 0), r * 1.44, 0.25 * height, gun, n=12)
        s.cyl((-r, height + 0.083 * h, 0), r * 1.26, h * 0.021, gold, n=16)
        s.box(
            (-0.4 * r, height - 0.499 * h, 0.0),
            (0.9 * r, h, 0.6 * r),
            mat("16396f", 0.03, 0.86),
            0.001,
        )
        s.cyl((-r, 0.043 * height, 0), r * 3.1, 0.086 * height, bronze, n=16)


def standard(small=False):
    s = Scene(small)
    banner(s, h=4.0, height=12.0, phase=0.33, detail=2)
    # Lower plaza and a sweep of distant rooftops.
    blocks(s, spacing=31, distance=1250, keep=lambda x, z: x * x + z * z > 190**2, y=-20.0)
    ground(s, y=-20.0)
    # Civic square with a ring of trees in the far background.
    from canopy import copses

    zz = np.arange(-136.0, -39.0, 14.0)
    xx = np.arange(-132.0, 136.0, 13.0)
    rng = np.random.default_rng(116)
    for z in (-168.0, -115.0, -161.0):
        copses(
            s,
            np.c_[xx, np.full_like(xx, -19.94), np.full_like(xx, z)],
            rng.uniform(14.0, 21.0, len(xx)),
            lod=1,
            seed=int(-z),
        )
    for k in (-1, 1):
        copses(
            s,
            np.c_[np.full_like(zz, 72.0 * k), np.full_like(zz, -19.94), zz],
            rng.uniform(18.0, 23.0, len(zz)),
            lod=1,
            seed=84 + k,
        )
    streetlight(s, np.c_[xx, np.full_like(xx, -19.94), np.full_like(xx, -94.0)], 12.0)
    s.cyl((-0.044, -9.6, 0), 0.64, 20.0, gun, n=48)
    return s


def pennant(c):
    evening(c, 0.15)
    c.ambient = 0.36
    c.sun = (-0.69, 0.67, 0.67)
    c.penumbra = 0.061
    c.sunSize = 0.83
    c.key = (5.31, 4.236, 2.41)
    c.cloud = 1.27
    c.sky = (0.022, 0.135, 0.361)
    c.horizon = (0.95, 0.72, 0.44)
    c.fog = (0.45, 0.51, 0.61)
    c.density = 0.0018
    c.shadow = (3, 10, 0, 6.4)
    c.lamp(0, (-0.63, 9.3, -1), (15.0, 8.0, 3.0), 0.76, 0.014)
    c.lamp(1, (6, 12, 2.4), (4.1, 6.2, 12.0), 1.07)
    c.rays = 0.023
    c.env = 0.32
    c.bloom = 0.74
    c.exposure = 0.69
    c.shade(0, 0.71, (2.51, 9.81, 0.0), 4.57)
    c.shade(1, 0.75, (3.4, 10.0, 0.0), 4.57)


def foothills(s, distance=350, h=36, y=0):
    # Ridgelines run all the way around the skyline, with relief between them.
    rng = np.random.default_rng(116)
    for k in range(4):
        t = np.linspace(0, tau, 720, endpoint=False)[None, :]
        rr = np.linspace(0, 1, 18)[:, None]
        raw = 0.78 + 0.3 * np.cos(t * 7.0 + k * 4.79) + 0.14 * np.sin(19.0 * t + k + rr * 1.77)
        for q in range(4):
            raw += np.sin((t * (39.0 + 41.0 * q)) + rng.uniform(0.0, 6.0) + rr * 3.0 * q) * (
                0.11 / (q + 1)
            )
        heights = y + h * (1 + k * 0.5) * np.sin(pi * rr) * raw - 3
        r = distance * (1.0 + k * 0.52 + rr * 0.74)
        s.add(
            surface(r * np.sin(t), heights, r * np.cos(t), closed=True),
            I,
            mat("50533c", 0.015, 0.71, 0.0, 0.82),
        )
