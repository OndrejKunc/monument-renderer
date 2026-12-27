"""Squero, bricole and water taxis, in metres. Local Z points over the bow."""

from form import *
from nordwaves import heights
import shapely as sh

LACCA = mat("151a20", 0.318, 0.193, 0, 0.027, 212)
PLANK = mat("472016", 0.086, 0.329, 0, 0.043, 212, 1.0)
MAHOGANY = mat("8d4228", 0.179, 0.241, 0, 0.027, 212, 1.0)
TEAK = mat("af7041", 0.093, 0.361, 0, 0.031, 212, 1.0)
FERRO = mat("d3d0c0", 0.961, 0.196, 0, 0.017, 211)
RAGGIO = mat("ffdc88", 0.881, 0.206, 0, 0.021, 211, 1.0)
DORATO = mat("ce8834", 0.866, 0.271, 0, 0.046, 211, 1.0)
ETCH = mat("594333", 0.67, 0.486, 0, 0.264, 211)
CRIMSON = mat("75151d", 0.051, 0.706, 0, 0.039, 213)
HEMP = mat("b49767", 0.046, 0.836, 0, 0.077, 213, 1.0)
CEDAR = mat("815941", 0.039, 0.773, 0, 0.051, 214)
RINGS = mat("4d413c", 0.614, 0.518, 0, 0.347, 214, 1.0)
WATERLINE = 0.163
HALF = 5.263
COVERS = [
    mat(hexcode, 0.013, 0.726, 0, 0.047, 213)
    for hexcode in ("173c62", "173761", "2c536f", "184c5e", "251b21", "69313a")
]


def arc(points, n=13):
    p = v(points)
    u = np.linspace(0.0, 1.0, n)[:, None]
    return (
        (1.0 - u) ** 3 * p[0]
        + 3.0 * (1.0 - u) ** 2 * u * p[1]
        + 3.0 * (1.0 - u) * u * u * p[2]
        + u**3 * p[3]
    )


def bridle(a, b, slack=0.261, n=13):
    u = np.linspace(0.0, 1.0, n)[:, None]
    return (1.0 - u) * v(a) + u * v(b) - v([0, 1, 0]) * slack * u * (1.0 - u) * 4.0


def body(u):
    # The left-right asymmetry allows a single oar on one side.
    k = np.abs(u)
    bias = 0.187 * (u * u - 0.134) + 0.041 * u
    beam = 0.023 + 0.678 * np.maximum(0.0, 1.0 - k**2.25) ** 0.792
    floor = -0.287 + 0.374 * k**3.19 + 0.316 * k**16
    sheer = 0.347 + 0.226 * k * k + 0.477 * k**12 - 0.058 * u
    return bias, beam, floor, sheer


def ends(z):
    x, w, _, h = body(z / HALF)
    return x, h, z


@lru_cache(None)
def molding(steps):
    # Six forward teeth, a single reverse one and the swept sestiere crown.
    neck = arc([[-0.686, -0.019], [-0.324, 0.023], [-0.021, 0.18], [0.002, 0.498]], steps)
    skirt = arc([[0.066, 0.491], [0.029, 0.13], [-0.249, -0.019], [-0.684, -0.049]], steps)
    brow = arc([[0.149, 1.108], [0.133, 1.292], [0.149, 1.523], [0.176, 1.791]], steps)
    back = arc([[0.176, 1.791], [-0.114, 1.72], [-0.186, 1.419], [-0.126, 1.169]], steps)
    a = np.vstack(
        [
            neck,
            [0.021, 1.159],
            [0.149, 1.108],
            brow[1:],
            back[1:],
            [-0.133, 1.101],
            [-0.061, 1.079],
            [-0.059, 0.521],
            arc([[-0.059, 0.521], [-0.078, 0.173], [-0.327, 0.049], [-0.686, -0.019]], steps)[1:],
        ]
    )
    crown = sh.Polygon(a).buffer(0)
    stem = sh.Polygon(np.vstack([neck, [0.024, 1.129], [0.099, 1.1], skirt]))
    fins = [sh.box(0.029, 0.514 + j * 0.1, 0.242, 0.578 + j * 0.1) for j in range(6)]
    rear = sh.box(-0.25, 1.014, -0.044, 1.078)
    blade = sh.union_all([stem, crown, *fins, rear]).buffer(0.0041).buffer(-0.0041)
    # A real bridge opening below the bonnet and above the top prong.
    x = np.arange(33) * pi / 32
    hole = sh.Polygon(np.c_[0.176 + 0.097 * np.cos(x), 1.078 + 0.063 * np.sin(x)])
    blade = blade.union(sh.box(-0.11, 1.041, 0.146, 1.166)).difference(hole)
    blade = blade.buffer(-0.0041, quad_segs=2).buffer(0.0041, quad_segs=3).simplify(0.00043)
    path = sh.get_coordinates(blade.exterior)[:-1]
    result = solid(path, 0.024)
    hair = np.c_[path, np.full(len(path), 0.01174)]
    trim = ribbon(np.r_[hair, hair[:1]], 0.00231, 6)
    return result, join(trim, trim.place(S(1, 1, -1)))


@lru_cache(None)
def winged_stamp():
    # The same sculpted relief returns on the bell tower. Flatten the
    # foundry master into a die, with a nimbus and two incised ripples.
    from lagooncampanile import lion

    press = S(0.186, 0.221, 0.111) @ T(-0.21, -1.319, 0.0)
    halo = rim(0.046, 53, 6).place(T(-1.374, 1.791, -0.031) @ X(pi / 2) @ S(0.764))
    t = np.linspace(-0.317, 0.357, 32)
    strokes = []
    for j in range(2):
        line = -0.351 - 0.029 * j + 0.231 * t * t + 0.004 * np.cos(53.0 * t + 2.0 * j)
        strokes.append(ribbon(np.c_[t, line, np.zeros(len(line))], 0.0067, 5))
    return join(lion().place(press), halo.place(press), *strokes)


def stem_post(s, m):
    # The forefoot bears against the inside of the blade continuously,
    # including the turn below the waterline. Taper it into the keel.
    t = np.linspace(0.0, 1.0, 41)
    edge = arc([[-0.686, -0.019], [-0.327, 0.049], [-0.078, 0.173], [-0.059, 0.521]], len(t))
    x, y = edge.T
    z = 0.016 + 0.059 * (1.0 - t) ** 1.39
    for side in (-1, 1):
        xx = np.stack((x + 0.029, x - 0.071, x - 0.103))
        yy = np.stack((y - 0.013, y + 0.041, y + 0.171))
        zz = side * np.stack((z, z + 0.01, z + 0.013))
        s.add(surface(xx, yy, zz), m, LACCA)
    plate = solid(np.r_[edge, [[0.001, 0.948], [-0.034, 0.933], [-0.761, 0.119]]], 0.0271)
    s.add(plate, m, LACCA)


def ironwork(s, hi):
    x, _, z = ends(HALF)
    m = T(x, -0.027, z) @ Y(-pi / 2)
    if not hi:
        loop = [
            (-0.36, 0.015),
            (0.018, 0.39),
            (0.031, 1.124),
            (0.23, 1.135),
            (0.182, 1.792),
            (-0.067, 1.576),
            (-0.147, 1.181),
            (-0.043, 1.01),
            (-0.047, 0.465),
        ]
        s.add(solid(loop, 0.038), m, FERRO)
        mm = v([m @ T(0.127, 0.544 + j * 0.10, 0.0) for j in range(6)] + [m @ T(-0.144, 1.03, 0.0)])
        s.add(cube(0), mm @ S(0.235, 0.069, 0.036), FERRO)
        return
    stem_post(s, m)
    plate, trim = molding(24)
    s.add(plate, m, FERRO)
    s.add(trim, m, FERRO)
    for face in (-1, 1):
        a = m @ S(1.0, 1.0, face) @ T(z=0.0121)
        s.add(winged_stamp(), a @ T(0.026, 1.421, 0.0011) @ S(0.18, 0.179, 0.029), ETCH)
        s.add(winged_stamp(), a @ T(0.027, 1.423, 0.0024) @ S(0.174, 0.173, 0.046), DORATO)
        s.add(ball(11, 5), a @ T(-0.027, 1.447, 0.0056) @ S(0.0017), ETCH)
        rays = np.arange(39) * tau / 39
        s.add(
            cube(0),
            v(
                [
                    a
                    @ T(0.027, 1.428, 0.00087)
                    @ Z(k)
                    @ T(0.1101, 0.0, 0.0)
                    @ S(0.006, 0.0017, 0.0021)
                    for k in rays
                ]
            ),
            ETCH,
        )
        for radius, paint in [(0.102, ETCH), (0.107, RAGGIO)]:
            s.add(rim(0.014, 56, 4), a @ T(0.027, 1.428, 0.0) @ X(pi / 2) @ S(radius), paint)
        # Rivets and incised arcs in the back spine.
        xy = [(0.016, 0.551), (-0.003, 1.077), (-0.078, 1.199), (0.217, 0.542), (0.216, 1.043)]
        s.add(
            ball(11, 5), v([a @ T(i, j, 0.001) @ S(0.0078, 0.0078, 0.0041) for i, j in xy]), DORATO
        )
        for y in (0.544, 1.046):
            s.add(cube(0), a @ T(0.132, y, 0.0009) @ S(0.121, 0.0021, 0.0017), ETCH)
        for side in (-1, 1):
            pp = arc([[-0.233, 1.046], [-0.181, 1.01], [-0.204, 1.082], [-0.149, 1.046]])
            pp[:, 1] = 1.046 + side * (pp[:, 1] - 1.046)
            s.add(ribbon(np.c_[pp, np.zeros(len(pp))], 0.0023, 6), a, ETCH)
    # Pierced ornaments occupy alternating gaps without filling them in.
    for y in (0.594, 0.794, 0.994):
        s.add(rim(0.157, 29, 6), m @ T(0.152, y, 0.0) @ X(pi / 2) @ S(0.0149), RAGGIO)
        for side in (-1, 1):
            s.add(
                ball(13, 5), m @ T(0.151 + side * 0.043, y, 0.0) @ S(0.031, 0.0041, 0.0051), RAGGIO
            )
            s.add(
                solid([[-0.014, 0], [0.0, 0.016], [0.014, 0.0], [0.0, -0.016]], 0.006),
                m @ T(0.151 + side * 0.061, y, 0.0),
                DORATO,
            )
    # Stern counterweight. The returned blade cradles the aft rail.
    x, y, z = ends(-HALF)
    pp = arc(
        [[x, 0.197, z + 0.294], [x, 0.479, z - 0.176], [x, 1.216, z - 0.027], [x, 1.347, z + 0.071]]
    )
    s.pipe(pp, 0.034, FERRO)


def upholster(s, hi):
    s.box((0.0, 0.439, -1.043), (1.073, 0.209, 0.897), CRIMSON, 0.141)
    seat = T(-0.01, 0.743, -1.447) @ X(-0.197)
    s.add(cube(0.136, 3), seat @ S(1.072, 0.821, 0.157), CRIMSON)
    s.add(cube(0.11, 1), seat @ T(z=-0.071) @ S(1.184, 0.901, 0.092), PLANK)
    for side in (-1, 1):
        h = side * 0.561
        s.cyl((h, 0.781, -1.473), 0.049, 0.77, DORATO, n=10, b=0.031)
        s.add(ball(10, 6), T(h, 1.197, -1.473) @ S(0.083, 0.092, 0.083), RAGGIO)
        s.box((h, 0.677, -0.93), (0.18, 0.19, 0.864), CRIMSON, 0.161)
        s.cyl((h, 0.466, -0.519), 0.032, 0.46, RAGGIO, n=8)
        if hi:
            pp = arc(
                [
                    [h, 1.157, -1.454],
                    [h * 1.04, 0.916, -1.05],
                    [h * 1.13, 0.572, -0.189],
                    [h, 0.671, -0.471],
                ]
            )
            s.pipe(pp, 0.023, DORATO)
            pp = arc(
                [
                    [h, 1.097, -1.454],
                    [h * 1.019, 1.299, -1.491],
                    [h * 0.26, 1.267, -1.496],
                    [0.0, 1.201, -1.527],
                ]
            )
            s.pipe(pp, 0.014, RAGGIO)
    if hi:
        t = [
            seat @ T(x, y, 0.081) @ S(0.013, 0.013, 0.011)
            for x in np.linspace(-0.421, 0.421, 7)
            for y in (-0.286, -0.015, 0.264)
        ]
        s.add(ball(8, 4), v(t), RAGGIO)
        for z in (-0.027, 0.763):
            s.box((0.0, 0.325, z), (1.264, 0.131, 0.411), PLANK, 0.081)
            s.box((0.0, 0.402, z), (1.221, 0.067, 0.364), CRIMSON, 0.094)


@lru_cache(None)
def planking(hi):
    n = 121 if hi else 31
    u = np.sin(np.linspace(-pi / 2, pi / 2, n))
    x, w, bed, h = body(u)
    t = (
        np.array([0.0, 0.047, 0.142, 0.341, 0.626, 0.847, 1.0])[:, None]
        if hi
        else np.array([0.0, 0.217, 0.773, 1.0])[:, None]
    )
    strips = []
    gold = []
    silver = []
    sills = []
    for sign in (-1, 1):
        low = bed + (h - bed) * t**1.67
        wide = w * (0.447 + 0.553 * np.sin(t * pi * 0.5) ** 0.786)
        strips.append(surface(x + sign * wide, low, u * HALF, flip=sign < 0))
        strips.append(
            surface(
                x + w * sign * np.array([[1.0], [0.927]]),
                h - 0.022 * np.array([[1.0], [0.0]]),
                u * HALF,
            )
        )
        strips.append(
            surface(
                x + sign * w * np.array([[0.927], [0.617]]), np.stack([h, bed + 0.092]), u * HALF
            )
        )
        pts = np.c_[x + sign * w, h - 0.017, u * HALF]
        if hi:
            sills.append(ribbon(pts, 0.036, 10))
            silver.append(ribbon(pts + v([0.016 * sign, 0.023, 0.0]), 0.013, 8))
            gold.append(ribbon(pts + v([0.029 * sign, -0.037, 0]), 0.006, 6))
            gold.append(ribbon(pts + v([0.017 * sign, -0.081, 0]), 0.0041, 6))
            silver.append(ribbon(pts + v([-0.086 * sign, -0.044, 0.0]), 0.008, 6))
        else:
            gold.append(ribbon(pts, 0.017, 4))
    deck = []
    for sign, length in ((1, 1.284), (-1, 1.891)):
        f = np.linspace(length / HALF, 1.0, 47 if hi else 13) * sign
        a, b, c, d = body(f)
        k = np.linspace(-0.941, 0.941, 9 if hi else 3)[:, None]
        roof = d + 0.073 * (1.0 - k * k) * (1.0 - f**4) - 0.03
        deck.append(surface(a + b * k, roof, f * HALF, flip=sign > 0))
        if hi:
            for j in (-1, 1):
                pts = np.c_[
                    a + 0.69 * b * j, d + 0.073 * (1.0 - 0.69**2) * (1.0 - f**4) - 0.029, f * HALF
                ]
                gold.append(ribbon(pts, 0.0045, 6))
            sills.append(ribbon(np.c_[a, d + 0.073 * (1.0 - f**4) - 0.029, f * HALF], 0.023, 8))
            silver.append(ribbon(np.c_[a, d + 0.073 * (1.0 - f**4) - 0.011, f * HALF], 0.009, 8))
    floor = surface(np.stack([x - w * 0.579, x + w * 0.579]), bed + 0.017, u * HALF)
    main = [(join(*strips, *deck), LACCA), (join(*gold), RAGGIO), (floor, PLANK)]
    if hi:
        main.extend([(join(*sills), LACCA), (join(*silver), FERRO)])
    return main


def gondola(s, hi=0, cover=None):
    for mesh, paint in planking(hi):
        s.add(mesh, I, paint)
    ironwork(s, hi)
    if cover is not None:
        z = np.linspace(-3.11, 2.38, 29 if hi else 9)
        a, b, _, h = body(z / HALF)
        x = np.linspace(-1.0, 1.0, 19 if hi else 5)[:, None]
        tension = 1.0 - x * x
        ridges = 0.341 * np.exp(-(((z + 1.449) * 1.311) ** 2)) + 0.087 * np.sin(z * 1.41) ** 2
        y = h + 0.047 + (0.217 + ridges) * tension + 0.026 * x * np.sin(z * 8.01 + x * 5.61)
        s.add(surface(a + x * (b + 0.011), y, z), I, cover)
        for i in (0, -1):
            s.add(
                surface(
                    a[i] + x.T * b[i], np.stack([y[:, i], x.ravel() * 0.0 + h[i] - 0.033]), z[i]
                ),
                I,
                cover,
            )
        if hi:
            for side in (0, -1):
                s.pipe(np.c_[a + float(x[side, 0]) * (b + 0.017), y[side], z], 0.013, HEMP)
    elif hi:
        upholster(s, hi)
    else:
        s.box((0.0, 0.547, -1.227), (1.121, 0.481, 0.837), CRIMSON, 0.0)
        s.box((0.0, 0.987, -1.519), (1.157, 0.664, 0.197), CRIMSON, 0.0, X(-0.17))
    if hi:
        # Split walnut rowlock and an ash oar stowed along the gunwale.
        a, b, _, h = body(-3.147 / HALF)
        x = a + b - 0.037
        loop = [
            (-0.047, 0.0),
            (0.049, 0.0),
            (0.057, 0.321),
            (0.141, 0.393),
            (0.217, 0.391),
            (0.25, 0.467),
            (0.196, 0.471),
            (0.123, 0.456),
            (0.073, 0.509),
            (0.079, 0.637),
            (0.104, 0.684),
            (0.127, 0.709),
            (0.026, 0.773),
            (-0.043, 0.731),
            (-0.027, 0.596),
            (-0.069, 0.476),
            (-0.127, 0.441),
            (-0.111, 0.316),
        ]
        s.add(solid(loop, 0.089), T(x, h - 0.16, -3.147) @ Y(pi / 2), MAHOGANY)
        s.pipe(
            [
                [x, 0.742, -3.377],
                [0.556, 0.507, -1.68],
                [0.541, 0.473, 0.37],
                [0.543, 0.506, 1.643],
            ],
            [0.031, 0.034, 0.038, 0.06],
            TEAK,
        )
    for z in [3.71, -4.133]:
        x, h, z = ends(z)
        s.cyl((x, h + 0.07, z), 0.024, 0.119, DORATO, n=8, b=0.0)
        s.link((x - 0.097, h + 0.117, z), (x + 0.097, h + 0.117, z), 0.021, RAGGIO, n=8)


def post(s, x, z, h=2.7, near=False):
    r = 0.147 + 0.017 * sin(17.31 * x - 13.11 * z)
    s.cyl((x, 0.5 * h - 1.0, z), r, h + 2.0, CEDAR, n=16, b=0.0)
    s.cyl((x, h - 0.074, z), r + 0.011, 0.113, RINGS, n=14, b=0.017)
    if near:
        for y in (h - 0.314, 0.391, 0.49, 1.129):
            s.cyl((x, y, z), r + 0.017, 0.036, RINGS, n=13, b=0.03)
        for j in range(4):
            s.hoop((x, 0.869 + 0.033 * j, z), r + 0.011, 0.018, HEMP, n=17)
        s.cyl((x, h - 0.013, z), r * 0.864, 0.031, TEAK, n=14, b=0.01)


# Tracks are centre position at the middle of the beat, heading, speed.
TAXIS = [
    (-28.0, 61.49, 1.676, 7.63),
    (83.0, 39.176, -1.34, 6.17),
    (-178.0, 104.81, -1.367, 7.47),
    (-451.0, 94.163, 1.856, 8.53),
]


def boat_layout():
    boats = [(10.15, 23.224, -0.808, 0)]
    for j in range(-18, 20):
        if j in (-1, 0):
            continue
        x = 10.15 + 4.018 * j
        z = 23.224 - 0.093 * (x - 10.0) + 0.613 * sin(j * 4.97)
        yaw = -0.792 + 0.094 * cos(j * 2.813)
        boats.append((x, z, yaw, j))
    return boats


MOOR = boat_layout()


def layout(t):
    x, z, yaw, num = np.array(MOOR).T
    yaw += 0.053 * np.sin(1.151 * t + num * 1.117)
    x += 0.133 * np.sin(t + num * 0.64)
    z += 0.192 * np.cos(t * 1.231 - num * 0.639)
    pos = np.c_[x, z, yaw]
    x, z, yaw, speed = np.array(TAXIS).T
    d = (t - 71.341) * speed
    taxi = np.c_[x + np.sin(yaw) * d, z + np.cos(yaw) * d, yaw]
    return np.r_[pos, taxi]


@lru_cache(8)
def stance(t):
    # All the boats solve flotation together, on the same wave field as
    # the lens. Seven stations per keel and two transverse stations.
    x, z, yaw = layout(t).T
    dx = np.sin(yaw)
    dz = np.cos(yaw)
    offsets = np.array([-4.4, -3.3, -1.9, 0.0, 1.9, 3.3, 4.4, 0.0, 0.0])[:, None]
    roll = np.array([0.0] * 7 + [0.703, -0.703])[:, None]
    points = np.stack((x + offsets * dx + roll * dz, z + offsets * dz - roll * dx), axis=-1)
    h = heights(points, t, WATERLINE)
    y = h[:7].mean(0)
    pitch = -np.sum(offsets * h, axis=0) / np.sum(offsets**2)
    tilt = 0.431 * (h[7] - h[8]) + 0.0171 * np.cos(t * 1.63 + np.arange(len(x)))
    pitch[-4:] -= 0.023
    y[-4:] += 0.071
    m = series(np.c_[x, y, z], 1.0, yaw)
    px = np.cos(pitch)
    pz = np.sin(pitch)
    tx = np.cos(tilt)
    ty = np.sin(tilt)
    m0 = m.copy()
    m0[:, :3, 1] = tx[:, None] * m[:, :3, 1] - ty[:, None] * m[:, :3, 0]
    m0[:, :3, 0] = ty[:, None] * m[:, :3, 1] + tx[:, None] * m[:, :3, 0]
    m[:, :3, 0] = m0[:, :3, 0]
    m[:, :3, 1] = px[:, None] * m0[:, :3, 1] + pz[:, None] * m0[:, :3, 2]
    m[:, :3, 2] = -pz[:, None] * m0[:, :3, 1] + px[:, None] * m0[:, :3, 2]
    return m


def stem(t):
    return (stance(t)[0] @ v([body(1.0)[0], 0.963, HALF + 0.043, 1.0]))[:3]


def moorings(s, close=False):
    # The piers follow the sloping quay. Piles, cleats and ropes are
    # spatially attached. A sagged line is evaluated against each boat pose.
    rng = np.random.default_rng(411)
    for idx, (x, z, yaw, j) in enumerate(MOOR):

        def ride(c, i=idx):
            return stance(c.t)[i]

        g = s.group(ride)
        s.under(g)
        hi = close and j in (0, -2, -3, 1, 2)
        cover = None if j == 0 or rng.random() > 0.79 else COVERS[rng.integers(len(COVERS))]
        gondola(s, hi, cover)
        s.under(0)
        anchor_z = -4.133
        mid = T(x, 0.0, z) @ Y(yaw)
        x0, y0, z0 = ends(anchor_z)
        point = v([x0, y0 + 0.093, z0, 1.0])
        p = mid @ point
        pole = v([p[0] + 0.639, 0.934, p[2] - 0.951])
        post(s, pole[0], pole[2], rng.uniform(2.27, 3.55), hi)

        def fasten(c, fn=ride, point=point, finish=pole):
            a = (fn(c) @ point)[:3]
            return bar(a, finish, 0.025)

        s.add(drum(7, 0.0), fasten, HEMP)
        # Second line led across the foredeck to a waterside bricola.
        x0, y0, z0 = ends(3.71)
        point = v([x0, y0 + 0.098, z0, 1.0])
        p = mid @ point
        pole = v([p[0] + 1.461, 0.919, p[2] + 0.266])
        post(s, pole[0], pole[2], rng.uniform(2.06, 3.604), hi)

        def sag(c, fn=ride, point=point, finish=pole):
            return bridle((fn(c) @ point)[:3], finish, 0.17, 6)

        for k in range(5 if hi else 1):

            def rope(c, i=k, detail=hi, fn=sag):
                w = fn(c)
                return bar(w[i], w[i + 1 if detail else -1], 0.017)

            s.add(drum(7, 0.0), rope, HEMP)
    pier = Y(0.093)
    for j in range(-7, 10):
        x = j * 8.01 + 5.1
        z = 11.04 - 0.0921 * x
        m = T(x, 0, z) @ pier
        s.add(cube(0.003, 1), m @ T(y=0.819, z=3.0) @ S(1.493, 0.317, 9.79), CEDAR)
        for y in (1.619, 1.981):
            s.add(cube(0), m @ T(x=-0.677, y=y, z=3.0) @ S(0.067, 0.093, 9.116), RINGS)
        for sign in (-1, 1):
            for dz in (0.043, 3.739, 7.319):
                p = m @ v([sign * 0.681, 0.0, dz, 1.0])
                post(s, p[0], p[2], 2.113 if sign < 0 else 1.271, abs(j) < 2)
        if abs(j) < 3:
            d = np.linspace(-1.69, 7.719, 66)
            s.add(
                cube(0),
                m @ series(np.c_[d * 0.0, d * 0.0 + 0.991, d]) @ S(1.529, 0.041, 0.134),
                TEAK,
            )


def taxi(s, variant):
    # V-entry, champagne sheer and varnished mahogany foredeck.
    t = np.linspace(-1.0, 1.0, 49)
    width = 1.42 * (0.961 + 0.037 * np.sin(2.421 * t) - 0.967 * np.maximum(0.0, t) ** 2.46)
    base = -0.451 + 0.299 * t * t + 0.302 * np.maximum(0.0, t) ** 5
    rim = 0.781 + 0.061 * t + 0.42 * np.maximum(0.0, t) ** 2.43
    depth = np.array([0.0, 0.144, 0.719, 0.851, 1.0])[:, None]
    low = base + (rim - base) * depth
    for side in (-1, 1):
        half = width * np.array([0.016, 0.724, 0.911, 0.956, 1.0])[:, None] * side
        s.add(surface(half[:3], low[:3], 5.617 * t), I, PLANK)
        s.add(surface(half[2:], low[2:], 5.617 * t), I, MAHOGANY)
        s.pipe(np.c_[side * width, rim, t * 5.617], 0.051, FERRO, n=7)
        s.pipe(np.c_[half[2], low[2], t * 5.617], 0.027, FERRO, n=6)
    s.add(surface(np.stack([-width, width]), rim, t * 5.617), I, TEAK)
    s.box((0.0, 0.413, -5.612), (2.547, 0.717, 0.061), MAHOGANY, 0.016)
    s.box((0.0, 1.111, -0.849), (2.273, 0.891, 6.777), MAHOGANY, 0.091)
    glass = mat("294955", 0.47, 0.221, 0, 0.033, 219)
    cover = mat("f4e3bf", 0.264, 0.317, 0.0, 0.017)
    for side in (-1, 1):
        for z in np.linspace(-3.48, 1.79, 4):
            s.box((side * 1.142, 1.431, z), (0.062, 0.713, 1.614), glass, 0.012)
        for y in (1.174, 1.773):
            s.box((side * 1.166, y, -0.871), (0.061, 0.047, 6.81), FERRO, 0.0)
        for z in (-3.81, -2.36, 1.515, 2.117, 3.26):
            s.cyl((1.201 * side, 0.988, z), 0.029, 0.401, FERRO, n=7, b=0.0)
        s.link((1.201 * side, 1.177, -3.81), (1.201 * side, 1.177, 3.26), 0.023, FERRO, n=7)
    s.box((0.0, 1.408, 2.571), (2.219, 0.861, 0.037), glass, 0.007, X(-0.383))
    s.box((0.0, 1.817, -0.814), (2.376, 0.116, 6.811), cover if variant != 1 else COVERS[0], 0.071)
    s.box((0.0, 1.974, 0.981), (0.783, 0.217, 0.316), mat("e4a449", 0.041, 0.51, 1.31), 0.05)
    s.cyl((0.0, 1.303, 4.316), 0.021, 0.76, FERRO, n=7)
    s.add(ball(11, 7), T(0.0, 1.687, 4.316) @ S(0.076), RAGGIO)


def traffic(s):
    for k in range(len(TAXIS)):
        s.under(s.group(lambda c, k=k: stance(c.t)[len(MOOR) + k]))
        taxi(s, k)
        s.under(0)


def wash(c):
    for k, (x, z, yaw, speed) in enumerate(TAXIS):
        d = (c.t - 71.341) * speed
        c.aux[0, k] = speed
        c.aux[1 + k] = (x + sin(yaw) * d, z + cos(yaw) * d, sin(yaw), cos(yaw))
