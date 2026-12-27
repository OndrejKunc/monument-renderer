"""Tools, steel, and energy. Reusable foundry architecture and involute gearing."""

from form import *
from embers import spray
from city import ground
from look import *
from edit import *

neutral_iron = mat("7c848a", 0.59, 0.48, 0.035, 0.43)
burnt = mat("4e4b45", 0.77, 0.57, 0.0, 0.86, 17)
iron = mat("31353a", 0.84, 0.39, 0.0, 0.73, 17)
copper = mat("bc6833", 0.93, 0.36, 0.0, 0.69)
latten = mat("b8965b", 0.86, 0.34, 0.0, 0.44)
coal = mat("20232a", 0.43, 0.6, 0.0, 0.8)
oxide = mat("744331", 0.83, 0.56, 0.0, 0.85, 17)
heat = mat("fff5cc", 0, 0.52, 12.0, 0.11, 16, 0.0)
pool = mat("fff5cc", 0, 0.48, 5.87, 0.09, 16, 1.0)
sheet = mat("505865", 0.83, 0.43, 0, 0.47)


def rivets(s, m, r, num, w, skin=steel):
    mats = [m @ Z(tau * i / num) @ T(r, 0, 0) @ S(w, w, w * 0.685) for i in range(num)]
    s.add(ball(10, 6), mats, skin)


def bolts(s, m, r, n, w, d, surf=steel):
    mats = [m @ Z(tau * i / n) @ T(r, 0, 0) @ X(pi / 2) @ S(w, d, w) for i in range(n)]
    s.add(drum(6, 0.044), mats, surf)
    s.add(drum(16, 0), v(mats) @ S(1.33, 0.392, 1.33), surf)


def pipes(s, pts, ra, skin=iron, rings=steel, interval=2.1, n=24):
    points = v(pts)
    s.pipe(points, ra, skin, n=n)
    for a, b in zip(points[:-1], points[1:]):
        l = float(norm(b - a)[0])
        if l < 0.48:
            continue
        pos = np.linspace(a, b, ceil(l / interval) + 2)[1:-1]
        delta = unit(b - a) * ra * 0.22
        s.link(pos - delta, pos + delta, ra * 1.17, rings, n=16)


def gantry(s, m, length, width, depth, steps=13, r=0.083, surf=iron):
    parent = s.parent
    s.under(s.group(m))
    x = np.linspace(-length / 2, length / 2, steps + 1)
    y = x * 0 + width * 0.5
    for i in (-1, 1):
        p = np.c_[x, y, x * 0 + i * 0.5 * depth]
        q = p * v([1.0, -1.0, 1.0])
        for a, b, w in [
            (p[:-1], p[1:], r * 1.52),
            (q[:-1], q[1:], r * 1.52),
            (p, q, r),
            (p[:-1], q[1:], r * 0.72),
            (q[:-1], p[1:], r * 0.72),
        ]:
            s.beam(a, b, w, w, surf)
        s.beam(p, p * v([1, 1, -1.0]), r, r, surf)
    s.under(parent)


def shop(s, modern=False):
    metal = sheet if modern else burnt
    soffit = mat("343c46", 0.67, 0.43, 0, 0.36) if modern else coal
    lamp = lit("c1e6ff", 7.0) if modern else lit("ffb550", 7.0)
    ground(s, 112, mat("44494c", 0.53, 0.39, 0, 0.54, 11))
    for k in (-1, 1):
        s.box((k * 18.0, 9.0, 0), (0.47, 20.0, 75.0), soffit, 0)
        s.box((0, 9.0, 31.0 * k), (38.0, 20.0, 0.47), soffit, 0)
        # Service walks, iron beams and safety rails
        for y in (4.72, 10.6):
            s.box((k * 14.75, y, 0), (6.1, 0.235, 60.9), metal, 0)
            s.box((0, y, 27.34 * k), (27.0, 0.235, 6.7), metal, 0)
            z = np.arange(-30, 30, 1.37)
            p = np.c_[z * 0 + 11.8 * k, z * 0 + y, z]
            s.beam(p, p + v([0, 1.29, 0]), 0.084, 0.084, metal)
            for dy in (0.53, 1.23):
                s.box((11.79 * k, y + dy, 0), (0.083, 0.084, 59.9), copper, 0)
        z = np.arange(-30.0, 30.0, 4.0)
        spans = series(np.c_[z * 0 + 11.99 * k, z * 0, z], 1.0)
        s.add(cube(0), spans @ T(y=8.5) @ S(0.61, 17.4, 0.33), metal)
        for side in (-1, 1):
            s.add(cube(0), spans @ T(0.0, 8.5, 0.178 * side) @ S(0.86, 17.4, 0.074), metal)
            for y in (5.0, 11.0):
                s.add(
                    cube(0),
                    spans @ T(-k * 0.93, y - 0.936, 0) @ Z(-k * 0.846) @ S(0.17, 2.7, 0.24),
                    metal,
                )
        # Clerestory lighting.
        for y in (8.3, 14.4):
            m = series(np.c_[z * 0 + 17.61 * k, z * 0 + y, z], 1)
            s.add(cube(0), m @ S(0.14, 3.8, 3.38), lit("afcee3", 0.83 if modern else 0.32))
            for i in range(3):
                s.add(cube(0), m @ T(-k * 0.158, 0, i - 0.924) @ S(0.23, 3.92, 0.133), soffit)
            s.add(cube(0), m @ T(-k * 0.158, 0, 0.0) @ S(0.23, 0.115, 3.63), soffit)
        for x in (4.0, 10.8):
            pos = np.c_[z * 0 + x * k, z * 0 + 12.6, z]
            m = series(pos, 1.0)
            s.add(drum(16, 0), m @ T(y=1.6) @ S(0.033, 3.2, 0.033), metal)
            s.add(lathe([(0.42, 0.0), (0.15, 0.36), (0.03, 0.42)], 18), m, metal)
            s.add(drum(16, 0), m @ S(0.39, 0.12, 0.39), lamp)
    s.box((0, 18.3, 0), (36.6, 0.34, 65.0), soffit, 0)
    for z in np.arange(-25.0, 26.0, 5.0):
        gantry(s, T(0.0, 16.8, z), 35.2, 1.8, 0.9, steps=16, r=0.115, surf=metal)
    # Backlit columns of pipework ending in pressure tanks.
    for i, x in enumerate([-8.0, 7.86]):
        s.cyl((x, 4.0, -10.0), 2.06, 8.0, metal, b=0.067)
        for y in np.linspace(0.4, 7.77, 8):
            s.cyl((x, y, -10), 2.13, 0.14, steel, b=0)
        for j in range(5):
            z = -12.0 - j * 0.51
            pipes(
                s,
                [
                    (x + 1.23 - 0.43 * j, 5.0, z),
                    (x + 1.23 - 0.43 * j, 9.3 + 0.64 * j, z),
                    (x + 1.01 - 0.43 * j, 9.54 + 0.64 * j, z),
                    (-9.46, 9.54 + 0.64 * j, z),
                    (-10.0, 9.26 + 0.64 * j, z),
                    (-10.0, -1.0, z),
                ],
                0.131 + j * 0.021,
                metal,
            )
    z = np.arange(-24.0, 27.0, 2.2)
    for k in (-1, 1):
        s.box((k * 2.35, 0.04, 0), (0.14, 0.08, 53.0), steel, 0)
        s.add(
            cube(0),
            series(np.c_[z * 0 + k * 2.41, z * 0 + 0.014, z], 1.0) @ S(0.56, 0.04, 0.31),
            metal,
        )


def crucible(s):
    # The ladle rolls about its lip while the trunnion assembly translates.
    lip = v([-0.418, 3.994, 0.0])

    def tilt(c):
        return T(lip) @ Z(-1.005 - 0.062 * sin(1.88 * (c.t - 12.0))) @ T(-1.44, -1.46, 0.0)

    g = s.group(tilt)
    s.under(g)
    body = lathe(
        [
            (0.0, -1.42),
            (0.91, -1.42),
            (1.0, -1.32),
            (1.39, 1.38),
            (1.46, 1.4),
            (1.46, 1.52),
            (1.32, 1.52),
            (1.28, 1.438),
            (0.85, -1.28),
            (0.0, -1.28),
        ],
        264,
    )
    from spillway import lip as carve, channel

    s.add(carve(body), I, iron)
    for i, (y, r, h) in enumerate(
        [
            (-1.28, 1.047, 0.17),
            (-0.98, 1.114, 0.09),
            (-0.72, 1.18, 0.12),
            (-0.15, 1.23, 0.29),
            (0.26, 1.27, 0.14),
            (0.75, 1.35, 0.21),
            (1.04, 1.37, 0.11),
            (1.32, 1.46, 0.21),
        ]
    ):
        s.add(wheel(0.892, 96), T(y=y) @ S(r, h, r), burnt if i % 2 else steel)
        if i in (0, 3, 5, 7):
            a = np.arange(42) * tau / 42
            s.add(ball(10, 6), series(np.c_[r * np.sin(a), a * 0 + y, r * np.cos(a)], 0.047), steel)
    from tap import liner, meniscus

    liner(s)
    channel(s)
    # Support is carried at the side trunnions only.
    for k in (-1, 1):
        s.cyl((0, 0, k * 1.549), 0.365, 0.787, steel, X(pi / 2), n=36)
        s.cyl((0, 0, k * 1.876), 0.427, 0.163, iron, X(pi / 2), n=36)
        s.cyl((0, 0, k * 2.013), 0.267, 0.154, copper, X(pi / 2), n=36)
        rivets(s, T(0, 0, k * 2.09), 0.18, 7, 0.034)
    s.under(0)
    meniscus(s)
    # Suspension length changes with the hoist. Bearings remain at their pivots.
    for k in (-1, 1):

        def shaft(c, k=k):
            p = tilt(c)[:3, 3] + v([0, 0, 1.7 * k])
            return bar(p, v([-1.9, 11.0, 1.7 * k]), 0.302, 0.32)

        s.add(cube(0.017, 1), shaft, mat("9a8358", 0.52, 0.46, 0.12, 0.43, 17))

        def brake(c, k=k):
            p = tilt(c)[:3, 3] + v([0, 0, 1.928 * k])
            return T(p) @ X(pi / 2) @ S(0.331, 0.21, 0.33)

        s.add(drum(16, 0.085), brake, latten)
        for side in (-1, 1):
            s.add(
                cube(0),
                lambda c, shaft=shaft, side=side: (
                    shaft(c) @ T(side * 0.436, 0.0, 0.0) @ S(0.143, 0.979, 1.16)
                ),
                neutral_iron,
            )
    gantry(s, T(-1.9, 11.3, 0) @ Y(pi / 2), 5.08, 0.72, 0.68, 8, r=0.082)
    s.box((-1.9, 12.34, 0), (1.8, 1.46, 4.9), burnt, 0.05)
    s.box((-1.9, 15.46, 0), (2.36, 0.74, 52.0), iron, 0)
    for k in (-1, 1):
        s.box((-1.9, 14.32, k * 1.51), (0.38, 2.52, 0.38), steel)
    # The upper collector joins the ballistic run in tap.meniscus.
    x = np.arange(-1.0, 9.0, 0.75)
    for k in (-1, 1):
        s.box((3.91, 0.37, k * 0.68), (10.8, 0.76, 0.19), burnt, 0.026)
        s.add(
            cube(0.012, 1),
            series(np.c_[x, x * 0 + 0.42, x * 0 + 0.819 * k], 1) @ S(0.116, 0.91, 0.14),
            iron,
        )
        s.add(ball(10, 6), series(np.c_[x, x * 0 + 0.68, x * 0 + 0.89 * k], 0.048), steel)
    s.box((3.91, 0.28, 0), (10.78, 0.528, 1.23), burnt, 0.012)
    s.box((-1.39, 0.31, 0), (0.26, 0.64, 1.47), iron, 0.024)
    for k in (-1, 1):
        pipes(
            s,
            [
                (-8.0, 1.0, -3.0 * k),
                (-4.0, 1.0, -3.0 * k),
                (-3.7, 1.0, -3.31 * k),
                (-3.7, 1.0, -9.0 * k),
            ],
            0.215,
        )
    for j in range(3):
        q = spray(
            s,
            765,
            pos=(0.524, 0.555, 0.0),
            spread=(0.096, 0.04, 0.13),
            vel=(0.62, 2.0 + j * 0.87, 0.0),
            variation=(1.74, 2.0, 1.43),
            g=(0, -9.81, 0),
            color=(29.0, 5.0 + j * 3, 1.0),
            r=0.0037 + j * 0.00092,
            life=0.74,
            mode=2,
            seed=787 + j,
        )
        q[:, 5] = abs(q[:, 5])
    spray(
        s,
        1160,
        pos=(0.52, 0.551, 0.0),
        spread=(0.29, 0.17, 0.23),
        vel=(0.31, 1.77, 0.0),
        variation=(0.62, 0.75, 0.49),
        life=2.25,
        r=0.0036,
        color=(11.0, 3.11, 0.079),
        seed=329,
    )
    for t in (13.86, 14.56, 74.48, 135.12):
        spray(
            s,
            780,
            at=t,
            pos=(0.536, 0.583, 0.0),
            spread=(0.14, 0.017, 0.19),
            vel=(0.43, 4.87, 0.0),
            variation=(2.91, 2.32, 2.19),
            g=(0, -9.81, 0),
            color=(28.0, 9.4, 0.86),
            r=0.0048,
            life=0.75,
            mode=1,
            span=0.133,
            seed=int(t * 32),
        )


def foundry(small=False):
    s = Scene(small)
    shop(s)
    from tap import runner, metallurgy

    crucible(s)
    runner(s)
    metallurgy(s)
    return s


def hearth(c):
    midnight(c)
    c.sun = (-0.73, 0.69, -0.21)
    c.key = (1.81, 2.5, 4.21)
    c.sky = (0.023, 0.047, 0.093)
    c.horizon = (0.114, 0.166, 0.243)
    c.fog = (0.014, 0.028, 0.049)
    c.density = 0.04
    c.rays = 0.61
    c.shadow = (0, 4, 0, 13.0)
    from tap import tilt_at

    c.type = 16.0
    c.aux[2, 0] = tilt_at(c.t)
    c.ambient = 0.43
    c.env = 0.62
    c.bloom = 0.633
    c.exposure = 0.418 if c.name == "spark" else 0.482
    hot = v([1.0, 0.181, 0.012])
    flicker = 0.88 + 0.16 * sin(c.t * 37.0) + 0.11 * c.pulse
    c.lamp(0, (0.59, 0.881, 0.0), hot * 10.4 * flicker, 0.49, 0.019)
    c.lamp(1, (-0.64, 3.89, 0.02), hot * 17.86, 0.86, 0.021)
    c.lamp(2, (0.34, 2.34, 0.0), hot * 5.65, 0.49, 0.004)
    c.lamp(3, (-5.0, 4.0, -6.0), (39.0, 92.0, 191.0), 0.81, 0.036)
    c.lamp(4, (3.0, 7.18, -10.0), (46.0, 125.0, 214.0), 0.73, 0.044)
    c.lamp(5, (4.0, 0.76, 0.03), hot * 33.0, 1.04, 0.013)
    c.shade(4, 0.812, (-1.0, 2.0, 0.0), 7.1)
    c.shade(3, 0.621, (-0.57, 2.0, 0.0), 6.32)
    c.probe = (1, 0.517, 0.142)
    c.bounce = 1.09
    c.reflections = 0.821
    c.key = (0.71, 1.37, 2.81)
    c.contrast = 1.109
    c.vignette = 0.717
    c.fog = (0.013, 0.028, 0.054)
    c.density = 0.061
    c.rays = 0.479
    c.warm = 0.19


@lru_cache(None)
def cut_gear(n, web=0.69):
    # Unit pitch radius involute, 20 degree pressure angle and addendum of one module.
    alpha = 20.0 * rad
    db = cos(alpha)
    top = 1 + 2.0 / n
    root = 1.0 - 2.42 / n

    def flank(r):
        a = acos(min(1.0, db / r))
        return 0.476 * pi / n + tan(alpha) - alpha - tan(a) + a

    rs = np.linspace(max(root, db), top, 7)
    polygon = []
    for j in range(n):
        a = j * tau / n
        for sign in (-1, 1):
            radii = [root, *rs] if root < db else rs
            for r in radii[::(-sign)]:
                phi = a + sign * flank(r)
                polygon.append((r * cos(phi), r * sin(phi)))
    a = np.linspace(0, tau, 104, endpoint=False)
    bore = web * np.c_[np.cos(a), np.sin(a)]
    return solid(polygon, 1.0, [bore])


def gear(s, teeth, r, d, finish=steel, race=latten, spokes=8, boss=0.252, rim=0.69):
    from transmission import collars, hob, polish

    cap, tooth = hob(teeth, rim)
    surfaceGear = list(finish)
    surfaceGear[7] = 93.0
    s.add(cap, S(r, r, d), surfaceGear)
    s.add(tooth, S(r, r, d), polish)
    collars(s, teeth, r, d, boss, spokes, race)
    for k in (-1, 1):
        m = T(z=0.48 * d * k) @ X(pi / 2)
        for radius, hole, high, skin in [
            (0.841, 0.951, 0.22, iron),
            (0.804, 0.938, 0.14, race),
            (0.728, 0.928, 0.185, finish),
            (boss * 1.41, 0.664, 0.22, finish),
            (boss * 1.16, 0.83, 0.5, race),
        ]:
            s.add(wheel(hole, 96), m @ S(r * radius, d * high, r * radius), skin)
        for radius in (0.746, 0.804):
            s.hoop((0, 0, k * 0.549 * d), radius * r, r * 0.0062, race, X(pi / 2), n=112)
        rivets(s, T(z=0.533 * d * k), r * 0.767, spokes * 3, r * 0.0148, race)
        bolts(s, T(z=0.588 * d * k), r * boss * 1.224, spokes, r * 0.028, r * 0.029, steel)
    s.cyl((0.0, 0.0, 0.0), r * boss, d * 1.63, finish, X(pi / 2), n=54, b=0.054)
    s.cyl((0.0, 0.0, 0.0), r * boss * 0.83, d * 1.76, iron, X(pi / 2), n=54, b=0.036)
    s.add(
        cube(0.06, 2),
        [
            Z(j * tau / spokes) @ T(r * 0.451, 0, 0) @ S(r * 0.586, r * 0.098, d * 0.81)
            for j in range(spokes)
        ],
        finish,
    )
    s.add(
        cube(0.03, 1),
        [
            Z(j * tau / spokes) @ T(r * 0.473, 0, 0) @ S(r * 0.526, r * 0.049, d * 0.964)
            for j in range(spokes)
        ],
        race,
    )
    for k in (-1, 1):
        s.cyl((0.0, 0.0, k * 0.83 * d), r * 0.128, d * 0.4, race, X(pi / 2), n=15, b=0.12)
        s.cyl((0.0, 0.0, k * 1.07 * d), r * 0.084, d * 0.109, steel, X(pi / 2), n=6, b=0.072)


def teeth(s, mt, n, d=0.15, r=1.0):
    s.add(cut_gear(n), mt @ S(r, r, d), steel)


def mechanism(small=False, clock=None, hot=True):
    s = Scene(small)
    shop(s)
    from transmission import mill, bearing

    mill(s)
    moment = clock or (lambda c: c.t - 15.0)
    root = (-1.42, 3.54, 0.0)
    # Every pitch circle is tangent, adjacent angular velocities inverse to tooth counts.
    parts = []

    def pair(parent, n, angle, z, d, skin, race):
        module = 0.101
        radius = n * 0.5 * module
        if parent is None:
            pivot = v(root)
            omega = tau * 0.255
            phase = -0.36
        else:
            at, n1, omega1, phase1 = parts[parent]
            omega = -omega1 * n1 / n
            phase = (angle + pi) - (pi - n1 * (angle - phase1)) / n
            pivot = at + (n + n1) * 0.5 * module * v([cos(angle), sin(angle), 0])
        pivot[2] = z
        parts.append((pivot, n, omega, phase))
        bearing(s, pivot, radius)
        s.under(s.group(lambda c: T(pivot) @ Z(omega * moment(c) + phase)))
        gear(s, n, radius, d, skin, race, 10 if n > 39 else 7)
        s.under(0)
        s.cyl(pivot - v([0.0, 0.0, 2.52]), radius * 0.16, 4.92, iron, X(pi / 2), n=32, b=0.025)
        s.cyl(pivot - v([0.0, 0.0, 3.45]), radius * 0.178, 1.3, steel, X(pi / 2), n=36, b=0.025)
        s.box(pivot - v([0.0, 0.0, 4.51]), (radius * 0.81, radius * 0.98, 1.32), burnt, 0.056)
        s.box((pivot[0], pivot[1] * 0.54, -4.75), (radius * 0.52, pivot[1] * 1.19, 0.7), iron)

    pair(None, 46, 0, 0.0, 0.55, iron, latten)
    pair(0, 23, 0.29, 0.0, 0.52, steel, copper)
    pair(0, 18, 1.519, 0.0, 0.51, copper, steel)
    pair(0, 18, -0.812, 0.0, 0.46, steel, latten)
    pair(1, 39, -0.56, 0.0, 0.53, burnt, steel)
    # Rear bank and brass regulator.
    for x in (-5.89, 6.58):
        s.under(s.group(lambda c, x=x: T(x, 5.0, -2.29) @ Z((moment(c) + 15.0) * 1.44)))
        gear(s, 52, 2.77, 0.29, bronze, steel)
        s.under(0)
        s.cyl((x, 5.0, -4.0), 0.48, 3.3, iron, X(pi / 2))
    for k in (-1, 1):
        pipes(
            s,
            [
                (k * 6.0, -0.2, 1.14),
                (k * 6.0, 6.8, 1.14),
                (k * 5.61, 7.44, 1.14),
                (k * 5.12, 8.0, 1.14),
                (0.0, 8.0, 1.14),
            ],
            0.22,
            bronze,
        )
    if hot:
        spray(
            s,
            2100,
            pos=(0.0, 1.2, 0.0),
            spread=(6.0, 3.1, 2.4),
            vel=(0.66, 1.78, 0.53),
            variation=(0.28, 0.6, 0.44),
            r=0.0038,
            life=2.18,
            color=(9.3, 2.1, 0.23),
        )
    return s


def machine(c):
    midnight(c)
    c.sun = (-0.61, 0.841, 0.11)
    c.ambient = 0.41
    c.key = (3.47, 2.18, 1.42)
    c.fog = (0.031, 0.052, 0.086)
    c.density = 0.027
    c.shadow = (0, 3.51, -0.22, 8.52)
    c.exposure = 0.633
    c.bloom = 0.674
    c.rays = 0.12
    c.env = 0.486
    c.lamp(0, (-0.84, 3.72, -1.47), (79.0, 28.0, 4.7), 0.88, 0.013)
    c.lamp(1, (-4.0, 2.0, 3.0), (14.0, 38.0, 79.0), 0.66, 0.018)
    c.lamp(2, (3.49, 4.87, 2.84), (31.0, 18.0, 11.87), 0.97, 0.008)
    c.lamp(3, (0.75, 1.46, 1.64), (31.0, 8.7, 1.49), 0.5, 0.009)
    c.lamp(4, (1.0, 7.0, -4.0), (34.0, 71.0, 123.0), 0.4, 0.023)
    c.key = (1.771, 1.114, 0.74)
    c.ambient = 0.41
    c.shade(0, 0.81, (-1.0, 3.67, 0.147), 4.32)
    c.shade(2, 0.76, (-0.2, 3.717, 0.0), 3.727)
    c.probe = (1, 0.477, 0.202)
    c.yaw = -0.19
    c.bounce = 0.99
    c.reflections = 0.812
    c.contrast = 1.12
    c.warm = 0.143
