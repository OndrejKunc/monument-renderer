"""One chorus. A full bowl of individually placed supporters and moving stadium lights."""

from city import *
from supporters import lift, terrace_lighting
from seal import star
from functools import partial
from edit import *

lounge = mat("26354f", 0.33, 0.48, 0, 0.7)
neutral = mat("9da7b7", 0.56, 0.42, 0, 0.3)
lamp_white = mat("fff3d4", 0.16, 0.23, 1.3, 0.0, 15, 0.0, 10.0)
lamp_blue = mat("88caff", 0.16, 0.22, 0.71, 0.0, 15, 0.0, 6.0)
lamp_amber = mat("ffaf3c", 0.16, 0.21, 0.76, 0.0, 15, 0.0, 7.0)
ice = mat("acf0ff", 0.4, 0.28, 0.15, 0.22, 15, 0.0, 3.1)
cobalt = mat("0a3b8c", 0.21, 0.36, 0.19, 0.41, 15, 0.0, 0.71)


def rim_at(a, y, r, w=20.0):
    return v(np.stack(np.broadcast_arrays(np.sin(a) * (r + w), y, np.cos(a) * r), axis=-1))


def tiers(s):
    # The risers, galleries and continuous LED ribbons follow the same oval as the seats.
    for y, ri, ro in [(0.0, 58.0, 72.0), (0.0, 72.0, 82.0), (0.0, 82.0, 95.0)]:
        s.add(wheel(ri / ro, 160), T(y=-0.27) @ S(ro + 20.0, 0.5, ro), lounge)

    def ring(r, d, y, h, surf):
        out = r + d * 0.5
        s.add(wheel(1.0 - d / out, 196), T(y=y) @ S(out + 20.0, h, out), surf)

    for r0, y0, height, rows in [
        (58.0, 2.0, 0.393, 22),
        (77.0, 14.0, 0.465, 20),
        (95.0, 28.0, 0.578, 19),
    ]:
        for i in range(rows):
            r = r0 + i * 0.76
            ring(r + 0.4, 1.07, y0 + i * height - 0.31, 0.58, lounge)
        ring(r0 - 0.15, 0.6, y0 - 2, 3.98, lounge)
        ring(r0 - 0.39, 0.12, y0 - 1.42, 0.97, cobalt)
        ring(r0 - 0.41, 0.12, y0 - 0.83, 0.075, lamp_white)
        ring(r0 - 0.41, 0.12, y0 - 2.0, 0.105, lamp_amber)
        ring(r0 - 0.41, 0.34, y0 - 0.32, 0.17, gun)
        for k in range(2):
            ring(r0 - 0.12, 0.071, y0 + 0.17 + 0.39 * k, 0.065, steel)
    ring(108.0, 0.96, 41, 4.2, lounge)
    ring(109.0, 1.24, 44.1, 0.42, lamp_blue)
    ring(99.0, 29.0, 46.0, 1.21, black)
    ring(84.5, 1.1, 45.98, 0.2, lamp_amber)
    ring(85.1, 1.6, 45.14, 0.6, steel)
    ring(85.0, 0.4, 47.41, 0.4, steel)
    # Arched roof girders over the upper tier.
    a = np.linspace(0, tau, 108, endpoint=False)
    z = a * 0
    p0 = rim_at(a, 40, 111.0)
    p1 = rim_at(a, 48.6, 114.0)
    p2 = rim_at(a, 52.4, 93.0)
    p3 = rim_at(a, 47.0, 84.0)
    p4 = rim_at(a, 43.7, 85.0)
    for x, y, r, surf in [
        (p0, p1, 0.44, steel),
        (p1, p2, 0.43, steel),
        (p2, p3, 0.4, neutral),
        (p3, p4, 0.31, steel),
        (p3, np.roll(p4, 1, axis=0), 0.19, neutral),
        (p1, p3, 0.19, steel),
        (p2, np.roll(p2, 1, axis=0), 0.21, gun),
    ]:
        s.link(x, y, r, surf, n=7)
    # Metal halide banks set down and in toward the ring.
    a = np.linspace(0, tau, 36, endpoint=False)
    pp = series(rim_at(a, 43.3, 84.2), 1.0, a) @ X(-0.37)
    s.add(cube(0.02, 1), pp @ S(9.48, 2.52, 0.98), gun)
    for i in range(11):
        for j in (0, 1, 2):
            s.add(
                cube(0.04, 1),
                pp @ T((i - 5) * 0.84, (j - 1) * 0.79, -0.56) @ S(0.61, 0.55, 0.13),
                lamp_white if (i % 2 + j) % 3 else lamp_blue,
            )
    # Support struts, continuous overhang of the lower boxes.
    for r0, y0 in [(77, 14), (95, 28)]:
        a = np.arange(172) * tau / 172
        mm = series(rim_at(a, y0 - 2.45, r0 - 0.67), 1.0, a)
        s.add(cube(0), mm @ S(0.275, 3.13, 0.37), neutral)
        z = np.arange(652) * tau / 652
        s.add(
            cube(0),
            series(rim_at(z, y0 - 2.84, r0 - 0.71), 1.0, z) @ S(0.84, 0.24, 0.14),
            lamp_blue,
        )


@lru_cache(None)
def spectator(variant, mid=False):
    # Small-screen silhouette library in 3D. Raised arms pivot together with the torso.
    a = variant
    if mid:
        body = lathe(
            [
                (0.18, 0.012),
                (0.20, 0.35),
                (0.173, 0.68),
                (0.221, 0.98),
                (0.21, 1.39),
                (0.26, 1.48),
                (0.103, 1.58),
            ],
            7,
        )
        head = ball(7, 5).place(T(0, 1.67, 0) @ S(0.111, 0.148, 0.118))
    else:
        body = lathe([(0.184, 0.0), (0.237, 1.43), (0.12, 1.58)], 5)
        head = lathe([(0.014, 1.5), (0.103, 1.62), (0.088, 1.76), (0.008, 1.81)], 5)
    pts = [body, head]
    for k in [-1, 1]:
        low = (k * 0.21, 1.423, 0)
        if a == 0 or (a == 3 and k < 0):
            midp = (k * 0.257, 1.16, 0.03)
            high = (k * 0.223, 1.0, -0.12)
        elif a == 1:
            midp = (k * 0.37, 1.686, 0.03)
            high = (k * 0.486, 2.0, -0.05)
        elif a == 2 or a == 3:
            midp = (k * 0.31, 1.736, 0.0)
            high = (k * 0.323, 2.049, -0.077)
        else:
            midp = (k * 0.403, 1.64, 0.07)
            high = (k * 0.17, 1.886, -0.071)
        if a or mid:
            shape = drum(5, 0) if mid else cube(0)
            for x, y, w in [(low, midp, 0.085), (midp, high, 0.067)]:
                pts.append(shape.place(bar(x, y, w if mid else 1.48 * w)))
        if mid:
            pts.append(ball(5, 3).place(T(high) @ S(0.058, 0.093, 0.063)))
    if a == 1:
        pts.append(cube(0).place(T(0, 2.0, -0.068) @ S(0.995, 0.097, 0.038)))
    return join(*pts)


def audience(s, close=False):
    rng = np.random.default_rng(535)
    rows = []
    for r0, y0, height, nrow in [
        (58.0, 2.0, 0.393, 22),
        (77.0, 14.0, 0.465, 20),
        (95.0, 28.0, 0.578, 19),
    ]:
        for i in range(nrow):
            r = r0 + 0.31 + i * 0.76
            n = int((r + 10) * tau / 0.71)
            a = np.arange(n) * tau / n + (0.5 if i % 2 else 0) * tau / n
            a = a[np.abs(np.sin(a * 12)) > 0.143]
            if close:
                # The hero row has real volunteers and a clear aisle behind for the dolly.
                a = a[((abs(np.sin(a)) > 0.068) | (np.cos(a) < 0.77) | (r >= 75.0))]
                a = a[(np.cos(a) < 0.26) | (r < 82.0)]
            pos = rim_at(a, y0 + i * height, r)
            rows.append(np.c_[pos, a])
    data = np.concatenate(rows)
    qty = len(data)
    a = data[:, 3]
    spots = data[:, :3] + rng.uniform([-0.058, 0.0, -0.08], [0.058, 0.01, 0.08], (qty, 3))
    cfg = rng.choice(5, qty, p=[0.24, 0.14, 0.233, 0.21, 0.177])
    yaw = a + rng.uniform(-0.26, 0.26, qty)
    scale = rng.uniform(0.875, 1.092, qty)
    skin = v(
        [
            mat(x, 0.01, 0.78, 0, 0.23, 14)
            for x in (
                "142955",
                "07152b",
                "223751",
                "071323",
                "121c36",
                "1468ac",
                "7e602f",
                "202539",
                "484b65",
                "bd9d59",
            )
        ]
    )
    mats = skin[rng.integers(0, len(skin), qty)]
    mats[:, 8] = rng.uniform(0, tau, qty)
    mats[:, 9] = rng.uniform(0.5, 1.75, qty)
    mats[:, 10] = (rng.uniform(0.0, 1.0, qty) < 0.25).astype("f")
    near = (np.abs(spots[:, 0]) < 17) & (spots[:, 2] > 52) & (spots[:, 2] < 73) & close
    for i in range(5):
        for mid in [True, False]:
            ix = (cfg == i) & (mid == near)
            if np.any(ix):
                s.add(spectator(i, mid), series(spots[ix], scale[ix], yaw[ix]), mats[ix])
    # Phones and compact lights follow the same vertical movement as their owners.
    zoom = (rng.random(qty) > 0.47) & (cfg > 0)
    pts = spots[zoom]
    hz = scale[zoom]
    lights = mats[zoom].copy()
    lights[:, 0:3] = v(
        [[1.0, 0.51, 0.121], [0.48, 0.69, 1.0], [1.0, 0.85, 0.54], [0.74, 0.81, 1.0]]
    )[rng.integers(0, 4, len(lights))]
    lights[:, 9] = 15.0
    lights[:, 10] = 1.0
    s.add(
        cube(0), series(pts, hz, yaw[zoom]) @ T(0.31, 2.039, -0.085) @ S(0.103, 0.14, 0.086), lights
    )
    # Flags with poles fixed to the front of the second deck.
    for i, angle in enumerate(np.linspace(0.0, tau, 72, endpoint=False)):
        if close and cos(angle) > 0.48:
            continue
        parent = s.parent
        loc = rim_at(angle, 13.6, 76.45)
        s.under(s.group(T(loc) @ Y(angle - pi) @ Z(rng.uniform(-0.22, 0.22))))
        banner(s, h=2.79, height=6.9, phase=rng.uniform(0, 6.1), detail=0, rope=False)
        s.under(parent)


def first_rows(s):
    rng = np.random.default_rng(55)
    for i in range(7):
        z = 58.31 + i * 0.76
        level = 2.0 + 0.393 * i
        for j in range(-6, 7):
            x = 0.913 * (j + (0.0 if i % 2 == 0 else 0.5))
            if abs(x) > 5.27:
                continue
            lead = i == 6 and j == 0
            if (i in (5, 4)) and abs(x) < 0.68:
                continue
            if lead:
                lift(s, T(0.0, level, z), "scarf", 4, True)
                continue
            if i >= 4:
                pose = "open" if rng.random() > 0.43 else "fist"
                if i == 4 and j == -3:
                    pose = "flag"
                if i == 6 and j == -2:
                    pose = "pennant"
                if i == 6 and j == 3:
                    pose = "scarf"
                if i == 5 and j == 2:
                    pose = "flag"
                if i == 6 and j == 1:
                    pose = "fist"
                if i == 6 and j == -1:
                    pose = "left"
                seed = int(rng.integers(100, 1001))
                lift(
                    s,
                    T(x + rng.uniform(-0.06, 0.06), level, z + rng.uniform(-0.14, 0.11))
                    @ Y(rng.uniform(-0.21, 0.21))
                    @ S(rng.uniform(0.898, 1.06)),
                    pose,
                    seed,
                    False,
                    seed % 3 == 0,
                    seed % 4 == 0,
                    size=int(abs(x) < 2.06),
                )
            else:
                pose = rng.choice(["fist", "open", "scarf"])
                if (i, j) in ((0, -1), (1, 3), (0, -5)):
                    pose = "flag"
                seed = i * 99 + j + 158
                if pose == "scarf" and x < 0.85:
                    pose = "fist" if seed % 2 else "open"
                lift(
                    s,
                    T(x, level, z) @ Y(rng.uniform(-0.28, 0.28)) @ S(rng.uniform(0.864, 1.067)),
                    pose,
                    seed,
                    False,
                    False,
                    seed % 4 == 0,
                    size=0,
                )
    for i in range(7, 22):
        for j in (-5.1, -4.47, -3.84, 3.84, 4.47, 5.1):
            s.add(spectator(2), T(j, 2.0 + i * 0.393, 58.31 + i * 0.76), mat("18263f", 0.01, 0.71))


def pitch(s):
    ground(s, 800, black, -0.31)
    s.cyl(
        (0, -0.15, 0),
        57.8,
        0.29,
        mat("042354", 0.214, 0.38, 0.037, 0.34, 15, 0.0, 0.48),
        n=192,
        b=0.0,
    )
    for k in range(12):
        a = k * tau / 12
        pos = T(36.0 * sin(a), 0.084, -36.0 * cos(a))
        s.add(
            star(),
            pos @ X(-pi / 2) @ S(6.6, 6.6, 0.69),
            mat("ffcb55", 0.53, 0.39, 0.33, 0.15, 15, 0.0, 4.47),
        )
    for j in (24.0, 46.5, 54.8):
        s.add(wheel(1.0 - 0.13 / j, 192), T(y=0.035) @ S(j, 0.08, j), lamp_blue)
    s.cyl((0, 0.48, 0), 18.0, 0.95, mat("0b172b", 0.69, 0.32, 0, 0.27), n=124, b=0.007)
    for i in (0, 1):
        s.hoop((0, 0.95, i * 0.0), 16.9 + i * 0.85, 0.054, lamp_amber, n=128)
    s.cyl((0, 1.62, 0), 0.63, 1.41, steel, n=32)
    banner(s, h=14.71, height=35.0, phase=0.82, detail=2)


def arena(close=False, small=False):
    s = Scene(small)
    tiers(s)
    audience(s, close)
    pitch(s)
    field_show(s, close)
    if close:
        first_rows(s)
    fireworks(s, close)
    return s


auditorium = partial(arena, True)


def nightgame(c, roar=1.0):
    evening(c, 0.97)
    c.sun = (-0.24, 0.36, -1.0)
    c.key = (1.34, 1.99, 3.31)
    c.sky = (0.0028, 0.0061, 0.024)
    c.horizon = (0.021, 0.049, 0.097)
    c.fog = (0.017, 0.042, 0.087)
    c.cloud = 0.38
    c.stars = 0.21
    c.density = 0.0074
    c.sunSize = 0.0
    c.env = 0.23
    c.rays = 0.0
    c.bloom = 1.12
    c.exposure = 0.77
    c.aux[1, 2] = roar
    c.aux[1, 3] = 1
    c.type = 14.0
    c.shadow = (0, 12, 0, 85.0)
    c.ambient = 0.33
    c.lamp(0, (-9.0, 40.0, -51.0), v([16514.0, 18321.0, 22436.0]) * roar, 3.6, 0.0032)
    c.lamp(1, (67.0, 36.0, 21.0), v([8441.0, 11676.0, 18817.0]) * roar, 5.1, 0.0026)
    c.lamp(2, (-65.0, 39.0, 17.0), v([10614.0, 7412.0, 3706.0]) * roar, 4.3, 0.0032)


def grandstand(c, roar=1.0):
    nightgame(c, roar)
    c.density = 0.0063
    c.shadow = (0, 5.0, 62.0, 5.46)
    c.lamp(0, (-9.0, 42.0, -68.0), (3255.0, 3165.0, 2942.0), 3.8, 0.0052)
    c.lamp(3, (-5.4, 8.5, 50.0), v([244.0, 158.0, 60.0]) * roar, 1.33, 0.013)
    c.lamp(4, (5.6, 7.0, 49.0), v([135.0, 218.0, 347.0]) * roar, 1.05, 0.012)
    c.lamp(5, (0.89, 7.53, 64.622), (2.71, 3.38, 4.52), 0.636)
    c.shade(5, 0.84, (0.0, 5.88, 62.88), 1.743)
    c.shade(3, 0.67, (0.0, 5.82, 62.87), 2.52)
    c.probe = (9, 0.219, 0.119)
    c.ambient = 0.46
    c.key = (1.61, 2.14, 3.94)
    c.env = 0.34
    c.penumbra = 0.027
    c.bloom = 1.17
    c.exposure = 0.693
    terrace_lighting(c)


def fireworks(s, close):
    # Each jet comes out of a visible, physically placed nozzle at the edge of the stage.
    for i in range(12):
        a = (i + 0.5) * tau / 12
        pos = np.array([sin(a) * 20.0, 0.22, cos(a) * 20.0])
        s.cyl(pos, 0.35, 0.62, gun, n=8)
        if not close:
            for t in (23.25, 24.64, 83.84, 129.65, 132.98, 144.36, 166.34):
                spray(
                    s,
                    325,
                    at=t,
                    pos=pos,
                    spread=(0.124, 0.38, 0.124),
                    vel=(sin(a) * 3.2, 17.4, cos(a) * 3.2),
                    variation=(1.34, 3.55, 1.34),
                    r=0.088,
                    g=(0.0, -13.0, 0.0),
                    life=1.04,
                    span=0.43,
                    mode=1,
                    color=(24, 11.9, 2.1),
                    seed=i + 120 + int(t),
                )
    # Gold confetti enters late in the song.
    if close:
        for i, t in enumerate([23.0, 129.59, 133.0, 144.0]):
            spray(
                s,
                3200,
                at=t,
                pos=(0.0, 9.1, 56.0),
                spread=(9.6, 3.12, 6.1),
                vel=(1.2, -1.7, -0.66),
                variation=(0.63, 1.12, 0.7),
                r=0.014,
                g=(0.0, -0.81, 0.0),
                life=2.8,
                span=1.0,
                mode=1,
                seed=i + 222,
                color=(5.4, 3.6, 0.64),
            )


def stand(c):
    grandstand(c)
    u = c.u
    k = 1.82 if c.tall else 0.0
    camera(
        c,
        ((-0.792, 5.69 + k * 0.44, 64.848 + k), (0.0, 6.127, 62.81), 32.87, -4.73),
        ((0.337, 5.964 + k * 0.34, 64.398 + k), (0.0, 6.138, 62.81), 32.71, 1.21),
        aperture=0.014,
        near=0.044,
    )
    c.aux[1, 3] = 1.64


def field_show(s, close):
    # Concert crowd on the field. Leave the star inlays, the pyro exclusion
    # ring and twelve radial aisles clear. Lights are attached to the audience.
    rng = np.random.default_rng(411)
    xs, zs = np.meshgrid(np.arange(-57.0, 57.0, 0.684), np.arange(-57.0, 57.0, 0.617))
    x = xs.ravel() + rng.uniform(-0.083, 0.083, xs.size)
    z = zs.ravel() + rng.uniform(-0.096, 0.096, zs.size)
    r = np.hypot(x, z)
    a = np.arctan2(x, -z)
    dam = np.round(a / (tau / 12)) * tau / 12
    dx = x - 36.0 * np.sin(dam)
    dz = z + 36.0 * np.cos(dam)
    d = np.hypot(dx, dz)
    k = np.abs((np.arctan2(dx, -dz) / (0.4 * pi) + 0.5) % 1.0 - 0.5) * 0.4 * pi
    h = d * (np.cos(k) + 3.07768 * np.sin(k))
    ix = (
        (((r > 24.83) & (r < 45.77)) | ((r > 47.36) & (r < 55.67)))
        & (np.abs(np.cos(6.0 * a)) * r > 0.677 * 6.0)
        & (h > 8.38)
    )
    pos = np.stack([x[ix], r[ix] * 0.0 + 0.0, z[ix]], axis=-1)
    n = len(pos)
    # Local -Z is the gaze vector and yaw points the spectator to the stage.
    m = series(pos, rng.uniform(0.884, 1.08, n), pi - a[ix] + rng.normal(0.0, 0.167, n))
    colors = v(
        [
            mat(x, 0.017, 0.737, 0.0, 0.12, 14)
            for x in (
                "10254a",
                "0c1a32",
                "182754",
                "133570",
                "213f62",
                "200f18",
                "041a36",
                "ab8438",
                "464643",
            )
        ]
    )
    body = colors[rng.integers(len(colors), size=n)]
    body[:, 8] = rng.uniform(0.0, tau, n) + pos[:, 0] * 0.317
    body[:, 9] = rng.uniform(0.38, 1.4, n)
    body[:, 10] = rng.random(n) < 0.27
    hand = rng.choice(5, n, p=[0.081, 0.203, 0.416, 0.216, 0.084])
    for i in range(5):
        e = hand == i
        s.add(spectator(i), m[e], body[e])
    e = (rng.random(n) < 0.64) & (hand > 0)
    lights = body[e].copy()
    lights[:, :3] = v(
        [
            [0.041, 0.261, 1.0],
            [0.044, 0.43, 1.0],
            [0.08, 0.14, 0.81],
            [0.22, 0.39, 1.0],
            [0.541, 0.69, 1.0],
        ]
    )[rng.integers(0, 5, len(lights))]
    lights[:, 9] = 13.0
    s.add(cube(0), m[e] @ T(0.307, 2.038, -0.071) @ S(0.123, 0.127, 0.067), lights)
    # Concentric guard rails and housings, with a service ramp at the back.
    for r in (45.96, 46.94, 55.84, 24.49):
        a = np.arange(128) * tau / 128
        pos = series(rim_at(a, 0.51, r, 0.0), 1.0, a)
        s.add(cube(0), pos @ S(0.061, 1.046, 0.072), steel)
        s.hoop((0, 1.03, 0), r, 0.039, steel, n=192)
        s.hoop((0, 0.54, 0), r, 0.033, gun, n=192)
        if r == 45.96:
            s.hoop((0, 0.094, 0), r, 0.123, cobalt, n=192)
    for count, r in [(36, 16.9), (48, 22.3)]:
        a = np.arange(count) * tau / count
        m = series(rim_at(a, 0.22 + (r < 18) * 0.98, r, 0.0), 1.0, a)
        s.add(cube(0.079, 1), m @ S(0.57, 0.36, 0.44), gun)
        s.add(drum(11), m @ T(y=0.32) @ X(-0.74) @ S(0.217, 0.416, 0.217), black)
        s.add(drum(11), m @ T(y=0.32) @ X(-0.74) @ T(y=0.212) @ S(0.19, 0.012, 0.19), lamp_white)
    for r in (0.81, 1.51, 2.11, 4.76, 9.2, 12.41, 12.56, 14.38):
        s.hoop((0.0, 0.984, 0.0), r, 0.033, bronze if r < 6.0 else cobalt)
    for r in (2.37, 3.8, 5.75):
        s.cyl((0.0, 1.62 - 0.086 * r, 0.0), r, 0.414, gun, n=128)
        s.hoop((0, 1.761 - 0.086 * r, 0), r, 0.034, lamp_amber)
    # Fixed high lights mark an open oval roof in the haze.
    aa = np.arange(96) * tau / 96.0
    for rr, y in [(86.0, 48.16), (89.0, 49.0), (97.0, 49.752)]:
        roof = rim_at(aa, y, rr)
        s.link(roof, np.roll(roof, 1, axis=0), 0.126, steel, n=9)
    for a0, b0 in [
        ((84.0, 42.85), (89.0, 49.0)),
        ((86.0, 48.16), (97.0, 49.752)),
        ((97.0, 49.752), (111.0, 41.0)),
    ]:
        for q in (0, -1):
            s.link(
                rim_at(aa, a0[1], a0[0]),
                np.roll(rim_at(aa, b0[1], b0[0]), q, axis=0),
                0.088,
                neutral,
                n=7,
            )
    roof = rim_at(aa, 42.85, 84.0)
    s.link(roof, np.roll(roof, 1, axis=0), 0.136, steel, n=9)
    if close:
        # Bronze motes in the haze. Their optical blur follows each individual depth.
        spray(
            s,
            540,
            pos=(0.0, 6.37, 58.0),
            spread=(5.4, 1.97, 5.64),
            vel=(0.477, 0.19, 0.096),
            variation=(0.265, 0.216, 0.185),
            r=0.0038,
            life=3.46,
            color=(4.0, 2.324, 0.968),
            seed=472,
        )
