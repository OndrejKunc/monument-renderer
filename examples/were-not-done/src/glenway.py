"""Curved West Highland line. Chainage is measured along the track centreline.
All superstructure profiles and the tender and coaches share one alignment.
"""

from form import *
from alps_pines import spruce, sedge
from canopy import copses
from scipy import ndimage as ndi

R = 12 * 20.1168
half = 380.5 / 2
rise = 47.0
bays = 21
pitch = half * 2 / bays
clear = 50 * 0.3048
gauge = 0.7175
flank = gauge + 0.036


def alignment(chain):
    x = np.asarray(chain, dtype="f")
    end = np.clip(x, -half, half)
    a = end / R
    return R * np.sin(a) + (x - end) * np.cos(a), R * (1.0 - np.cos(a)) + (x - end) * np.sin(a), a


def across(x, z):
    # Signed perpendicular distance to the centreline. Beyond the end piers
    # the cutting is tangent to the arch instead of following the circle.
    ang = np.clip(np.arctan2(x, R - z), -half / R, half / R)
    d = z * np.cos(ang) - x * np.sin(ang) + R * (1.0 - np.cos(ang))
    ch = R * ang + x * np.cos(ang) - (R - z) * np.sin(ang)
    return ch, d


def train_pose(station, bogie=0.0):
    a = max(-half, min(half, station))
    dr = station - a
    yaw = a / R
    rho = sqrt(R**2 - bogie**2)
    return T(rho * sin(yaw) + dr * cos(yaw), 0.0, R - rho * cos(yaw) + dr * sin(yaw)) @ Y(-yaw)


def at_stations(x):
    xx, zz, a = alignment(x)
    return series(np.c_[xx, xx * 0.0, zz], 1.0, -a)


def section(profile, start=-half, end=half, spacing=1.36):
    # A profile swept along the alignment. Split normals at all trim seams.
    u = np.linspace(start, end, ceil((end - start) / spacing) + 1, dtype="f")
    xx, zz, a = alignment(u)
    g = []
    for (z, y), (zz2, yy) in zip(profile, profile[1:] + profile[:1]):
        d = v([[z], [zz2]])
        g.append(surface(xx - np.sin(a) * d, v([[y], [yy]]), zz + np.cos(a) * d))
    return join(*g)


def chase(s, chain, y, z, height, width, pigment):
    w = width / 2.0
    h = height / 2.0
    s.add(
        section([(z - w, y - h), (z + w, y - h), (z + w, y + h), (z - w, y + h)], -chain, chain),
        I,
        pigment,
    )


cement = mat("938674", 0.031, 0.821, 0.0, 0.213, 251)
aggregate = mat("746556", 0.027, 0.827, 0.0, 0.233, 251)
soffit = mat("61544b", 0.017, 0.887, 0.0, 0.198, 251)
coping = mat("bfa989", 0.082, 0.78, 0.0, 0.215, 251, 1.0)
castiron = mat("302d2b", 0.628, 0.492, 0.0, 0.329, 243)
corten = mat("63402a", 0.673, 0.514, 0.0, 0.307, 243)
rolled = mat("9ea5a8", 0.886, 0.216, 0.0, 0.143, 242)
pitchpine = mat("514031", 0.031, 0.816, 0.0, 0.36, 21)


def viaduct(s):
    # Monolithic, board-formed concrete. Each solid is radial to the curve,
    # including the reveals and the inner faces of the semicircular soffits.
    r = clear * 0.5
    spring = -10.64
    foot = half - pitch * 0.5
    stations = np.linspace(-foot, foot, bays)
    m = at_stations(stations)

    # Half-depths vary from the deck to the spring course.
    def bend(shp):
        p = shp.data[:, :3].copy()
        n = shp.data[:, 3:6].copy()
        x, y, z = p.T
        a = x / R
        ca = np.cos(a)
        sa = np.sin(a)
        shp.data[:, :3] = np.c_[(R - z) * sa, y, z + (R - z) * (1.0 - ca)]
        shp.data[:, 3:6] = np.c_[ca * n[:, 0] - sa * n[:, 2], n[:, 1], sa * n[:, 0] + ca * n[:, 2]]
        return shp

    # Spandrel is sampled on a regular arc with cornices above the crown.
    a = np.linspace(pi, 0.0, 65)
    xx = np.r_[-pitch * 0.5, r * np.cos(a), pitch * 0.5]
    yy = np.r_[spring, spring + r * np.sin(a), spring]
    for k in (-1, 1):
        z = 2.401 * k
        top = xx * 0.0 - 0.712
        f = surface(xx, np.stack([yy, top]), z, flip=k < 0)
        f.data[: len(xx), 8] = 0.698
        s.add(bend(f), m, cement)
        shp = arch(r - 0.029, r + 0.506, 0.158, 0.0, pi, n=68).place(T(y=spring, z=z))
        s.add(bend(shp), m, aggregate)
        shp = arch(r + 0.497, r + 0.549, 0.191, 0.0, pi, n=68).place(T(y=spring, z=z))
        s.add(bend(shp), m, coping)
    f = surface(xx, yy, v([[-2.413], [2.413]]))
    f.data[:, 8] = 0.576
    s.add(bend(f), m, soffit)
    b = at_stations(np.linspace(-half, half, bays + 1)) @ T(y=spring)
    xs = v([1.0, -1.0, -1.0, 1.0, 1.0])
    zs = v([1.0, 1.0, -1.0, -1.0, 1.0])
    hh = v([-78.0, -31.7, -18.0, -1.0, -0.396, 0.0])[:, None]
    wx = (pitch - clear) * 0.5 - hh * 0.0321
    wz = 2.413 - hh * 0.032
    for j in range(4):
        side = surface(xs[None, j : j + 2] * wx, hh, zs[None, j : j + 2] * wz, flip=True)
        s.add(bend(side), b, cement)
    for yy, l, h, w, p in [
        (0.094, 2.966, 0.29, 5.013, aggregate),
        (-0.115, 3.073, 0.203, 5.108, coping),
        (-0.339, 3.042, 0.249, 4.981, aggregate),
        (-17.97, 4.346, 0.451, 6.239, aggregate),
        (-35.61, 4.645, 35.0, 6.454, soffit),
    ]:
        s.add(cube(0.017, 1), b @ T(y=yy) @ S(l, h, w), p)
    chase(s, half, -0.863, 0.0, 0.61, 4.805, cement)
    for k in (-1.0, 1.0):
        for y, z, h, w, p in [
            (-1.486, 2.403, 0.174, 0.144, aggregate),
            (-1.291, 2.433, 0.219, 0.223, cement),
            (-1.133, 2.434, 0.111, 0.336, coping),
            (-0.767, 2.298, 0.683, 0.481, cement),
            (-0.449, 2.364, 0.16, 0.454, aggregate),
            (-0.33, 2.342, 0.127, 0.507, coping),
        ]:
            chase(s, half, y, z * k, h, w, p)
        # Expansion grooves, rainwater scuppers and small refuges.
        s.add(cube(0.008, 1), b @ T(0.0, 8.874, k * 2.365) @ S(0.298, 0.873, 0.314), aggregate)
        s.add(
            drum(10, 0.02),
            b @ T(0.0, 8.268, k * 2.496) @ X(pi / 2) @ S(0.11, 0.361, 0.11),
            castiron,
        )
        s.add(cube(0), b @ T(y=4.617, z=2.407 * k) @ S(0.046, 9.418, 0.025), soffit)
        s.add(cube(0.017, 1), b[1::4] @ T(0.0, 9.567, k * 2.638) @ S(2.121, 1.276, 0.637), cement)
        s.add(cube(0.021, 1), b[1::4] @ T(0.0, 10.29, k * 2.638) @ S(2.182, 0.184, 0.814), coping)
        for t in (-1.0, 1.0):
            s.add(
                cube(0.021, 1),
                b[1::4] @ T(t * 0.67, 8.917, k * 2.521) @ X(0.38 * k) @ S(0.29, 1.876, 0.31),
                aggregate,
            )
    for end in (-half, half):
        for k in (-1.0, 1.0):
            s.add(
                cube(0.007, 1),
                train_pose(end) @ T(0.0, -7.39, k * 1.98) @ S(6.181, 14.211, 0.912),
                cement,
            )


def permanent(s, close=False):
    a, b = (-126.0, 57.0) if close else (-312.0, 312.0)
    x = np.arange(a, b, 0.696)
    ms = at_stations(x) @ T(y=-0.237)
    s.add(cube(0.022, 1), ms @ S(0.261, 0.169, 2.624), pitchpine)
    ballast = mat("514a43", 0.151, 0.792, 0.0, 0.287, 252)
    s.add(
        section([(-2.01, -0.743), (2.01, -0.743), (1.541, -0.301), (-1.541, -0.301)], a, b),
        I,
        ballast,
    )
    for sign in (-1.0, 1.0):
        z = flank * sign
        for y, h, w, color in [
            (-0.136, 0.032, 0.144, corten),
            (-0.083, 0.113, 0.039, castiron),
            (-0.029, 0.056, 0.072, rolled),
        ]:
            chase(s, b if b > abs(a) else abs(a), y, z, h, w, color)
        more = ms if close else ms[::1]
        s.add(cube(0.039, 1), more @ T(y=0.088, z=z) @ S(0.219, 0.048, 0.314), castiron)
        for dz in (-0.123, 0.123):
            s.add(drum(6, 0), more @ T(y=0.112, z=z + dz) @ S(0.03, 0.07, 0.03), corten)
            if close:
                s.add(
                    cube(0.071, 1),
                    more @ T(y=0.121, z=z + dz * 0.74) @ S(0.116, 0.051, 0.081),
                    rolled,
                )
    if close:
        rng = np.random.default_rng(4137)
        x = rng.uniform(-92.0, 5.0, 23893)
        ms = at_stations(x)
        z = rng.uniform(-1.91, 1.91, len(x))
        h = -0.298 - rng.uniform(0.016, 0.095, len(x)) - 0.92 * np.maximum(0.0, abs(z) - 1.5)
        p = np.stack([x * 0, h, z], axis=1)
        stone = mat("514740", 0.031, 0.711, 0.0, 0.541, 251)
        ms = ms @ series(p, rng.uniform(0.026, 0.11, (len(p), 3)), rng.random(len(p)) * tau)
        for j in range(3):
            s.add(scree(j), ms[j::3], stone)


@lru_cache(9)
def scree(seed):
    g = ball(5, 3).place(I)
    rng = np.random.default_rng(seed + 381)
    g.data[:, :3] *= rng.uniform(0.68, 1.29, (len(g.data), 1))
    g.data[:, 3:6] = unit(g.data[:, :3] + rng.normal(size=(len(g.data), 3)) * 0.179)
    return g


@lru_cache(1)
def field():
    with np.load(ASSETS / "shiel.npz") as archive:
        dem = archive["h"].astype("f") * 0.25
        cx, cy = archive["center"]
        m = float(archive["m"])
    rng = np.random.default_rng(5151)
    noise = []
    for f in [17.12, 6.39, 2.351, 0.813]:
        tile = rng.standard_normal((524, 524), dtype="f")
        noise.append((f, tile))
    return ndi.spline_filter(dem, order=3, output="f"), cx, cy, m, noise


def stream(z):
    return (
        17.76
        + z * 0.153
        - 13.31 * np.sin(z * 0.028)
        - 7.717 * np.sin(z * 0.043)
        - 0.0024 * np.maximum(z - 141.0, 0.0) ** 2
    )


def riverbed(z):
    return 16.07 - 0.027 * z - rise


def riverwidth(z):
    return 8.6 + 1.231 * np.cos(z * 0.035) + 0.739 * np.cos(z * 0.14)


def grade(x, z):
    dem, cx, cy, m, noise = field()
    h = (
        ndi.map_coordinates(dem, [cy + z / m, cx + x / m], order=3, mode="nearest", prefilter=False)
        - rise
    )
    # Sub-grid heather, scree, wet moor and water cuts.
    valley = (
        np.maximum(-26.1 + (0.073 * x + 0.031 * z), -30.0)
        + np.maximum(0.0, abs(x) - 11.0) * 0.211
        + np.maximum(0.0, abs(z) - 33.0) * 0.26
    )
    h -= np.maximum(0.0, h - valley) * (
        1.0 - ease(np.clip((np.hypot(x, z) - 42.0) / 137.0, 0.0, 1.0))
    )
    n = 0.0
    for scale, tile in noise:
        n = n + ndi.map_coordinates(tile, [x / scale, z / scale], order=1, mode="grid-wrap") * (
            scale**0.73 * 0.272
        )
    h += n * (0.589 + np.clip((h + 12.0) * 0.012, 0.0, 1.138))
    edge = abs(x - stream(z)) - riverwidth(z)
    deep = ease(np.clip((z + 364.0) / 124.0, 0, 1) * np.clip((631.0 - z) / 116.0, 0, 1))
    rb = riverbed(z) - 2.081 + np.minimum(np.maximum(0.0, edge + 4.0) * 0.592, 7.121) + 0.331 * n
    blend = (1.0 - ease(np.clip((edge - 4.0) / 33.0, 0, 1))) * deep
    h = mix(h, rb, blend)
    ch, d = across(x, z)
    # River embankment and portals at the very end piers.
    e = np.maximum(0.0, abs(d) - 3.676)
    bank = -0.737 - 0.9 * e - np.maximum(0.0, half + 1.315 - abs(ch)) * 0.641 - 0.27 * np.abs(n)
    cutting = -0.72 + e * 1.12 - 0.217 * np.abs(n)
    envelope = 1.0 - ease(np.clip((abs(ch) - 297.0) / 28.0, 0.0, 1.0))
    h = mix(h, np.clip(h, bank, cutting), envelope)
    return h


def heather(s, rng, ground):
    # Fixed world-space scatter, with LOD chosen over the entire camera path.
    xx, zz = np.meshgrid(np.arange(-1017.0, 1296.0, 6.467), np.arange(-1374.0, 781.0, 6.467))
    x = xx.ravel() + rng.uniform(-3.011, 3.011, xx.size)
    z = zz.ravel() + rng.uniform(-3.071, 3.711, zz.size)
    y = grade(x, z)
    _, gap = across(x, z)
    line = abs(x - stream(z)) - riverwidth(z)
    patch = (
        np.sin(0.016 * x + 0.013 * z)
        + 0.61 * np.sin(0.074 * x - 0.041 * z)
        + 0.743 * np.sin(0.047 * z + 0.021 * x)
    )
    habitat = (
        (patch > rng.uniform(-1.892, 2.211, len(x)))
        & (y < rng.uniform(103.0, 232.0, len(x)))
        & (y > -40.0)
        & (line > 7.81)
    )
    habitat &= ~((abs(gap) < 14.177) & (y > -22.4))
    habitat &= abs(gap) > 7.341
    x, y, z = x[habitat], y[habitat], z[habitat]
    n = len(x)
    dist = np.hypot(x, np.maximum(0.0, np.abs(z) - 73.0))
    h = rng.uniform(4.3, 15.8, n) * np.clip(0.931 - y * 0.0021, 0.421, 1.0)
    pos = np.c_[x, y - 0.127 * h, z]
    yaw = rng.uniform(0.0, tau, n)
    ms = series(
        pos, np.c_[h * rng.uniform(0.91, 1.417, n), h, h * rng.uniform(0.946, 1.31, n)], yaw
    )
    # A stand mixes smaller broad-leaved rowans, old spruce, scrub and larch.
    ms[:, 0, 1] += h * rng.uniform(-0.067, 0.087, n)
    ms[:, 2, 1] += h * rng.uniform(-0.047, 0.07, n)
    site = np.sin(0.033 * x - 0.017 * z) + 0.691 * np.cos(0.015 * x + 0.046 * z)
    secondary = np.flatnonzero((dist < 409.0) & (site + rng.uniform(-0.5, 1.19, n) > 0.871))
    warm = ["6f4a1f", "80532b", "4a421b", "683d21", "5c3b19", "554d27", "36361a", "57482e"]
    copses(s, pos[secondary], h[secondary] * 0.716, "broad", 0, 891, warm, 6)
    # Low-frequency shadow of every tree persists outside the moving shadow map.
    canvas = np.zeros((1064, 1064), "f")

    def coords(x, z):
        return [(z + 1440.0) * 0.405, (x + 1240.0) * 0.405]

    a, b = coords(x, z)
    np.add.at(canvas, (a.astype(int), b.astype(int)), np.clip(h * 0.12, 0.481, 1.64))
    shade = 0.96 * ndi.gaussian_filter(canvas, 1.261) + 0.784 * ndi.gaussian_filter(canvas, 3.713)
    st = coords(ground.data[:, 0], ground.data[:, 2])
    ground.data[:, 8] = np.clip(
        np.exp(-ndi.map_coordinates(shade, st, order=1) * 4.831), 0.237, 1.0
    )
    ground.data[:, 6] = ground.data[:, 8]
    values = v(
        [
            mat(x, 0.017, 0.842, 0.0, 0.13, 253)
            for x in ("303422", "24362b", "433823", "383920", "202f26", "1f3125", "2b3c2a")
        ]
    )
    material = values[rng.integers(len(values), size=n)]
    material[:, :3] *= rng.uniform(0.673, 1.242, (n, 1))
    forest = np.ones(n, dtype=bool)
    forest[secondary] = False
    for lod, near, far in [
        (0, 392.0, 99999.0),
        (1, 231.0, 392.0),
        (2, 116.0, 231.0),
        (3, 49.0, 116.0),
        (4, 0.0, 49.0),
    ]:
        q = np.flatnonzero(forest & (dist >= near) & (dist < far))
        if not len(q):
            continue
        for i in range(5):
            s.add(spruce(lod, i), ms[q[i::5]], material[q[i::5]])
        if lod:
            s.add(drum(5, 0), ms[q] @ T(y=0.191) @ S(0.012, 0.471, 0.012), pitchpine)
    # Secondary bushes, grass and stony tors on the flood plain.
    xx, zz = rng.uniform([-169.0, -137.0], [212.0, 242.0], (12529, 2)).T
    yy = grade(xx, zz)
    ch, gap = across(xx, zz)
    shore = abs(xx - stream(zz)) - riverwidth(zz)
    ok = (yy < -2.47) & (shore > 1.31) & (abs(gap) > 3.11)
    pos = np.c_[xx, yy, zz][ok]
    n = len(pos)
    ms = series(
        pos, rng.uniform(0.193, 1.473, (n, 3)) * v([1.0, 0.516, 1.23]), rng.uniform(0.0, tau, n)
    )
    auburn = mat("8d6739", 0.023, 0.832, 0.0, 0.188, 253)
    s.add(scree(6), ms[::4], aggregate)
    for i in range(4):
        s.add(sedge(i), ms[2 + i :: 5], auburn)


def hills(s):
    rng = np.random.default_rng(1391)
    # Foveated terrain runs from 60 cm on the bank to 216 m on the skyline.
    a = np.linspace(-1.0, 1.0, 704, dtype="f")
    a = 229.0 * a + 647.0 * a**5 + 1530.0 * a**9 + 9740.0 * a**21
    x, z = np.meshgrid(a, a)
    y = grade(x, z)
    dz, dx = np.gradient(y, a, a)
    g = surface(x, y, z, nn=unit(np.stack([-dx, np.ones_like(x), -dz], axis=2)), flip=True)
    s.add(g, I, mat("695837", 0.021, 0.858, 0.0, 0.203, 250))
    # Loch Shiel. The river surface falls to meet the loch. Bank details use
    # the very same depth and meander as the water, avoiding travelling seams.
    s.box(
        (0.0, 2.62 - rise, 2794.0),
        (9447.0, 0.1, 5278.0),
        mat("384854", 0.481, 0.265, 0.0, 0.074, 254),
        0.0,
    )
    z = np.linspace(-327.0, 518.0, 647)[:, None]
    u = np.linspace(-1.0, 1.0, 23)[None, :]
    x = stream(z) + u * (riverwidth(z) + 3.111)
    water = surface(x, riverbed(z), z, flip=True)
    s.add(water, I, mat("2b3a43", 0.564, 0.227, 0.0, 0.067, 254, 1.0))
    z = rng.uniform(-126.0, 191.0, 1868)
    x = stream(z) + rng.choice([-1.0, 1.0], size=len(z)) * (
        riverwidth(z) + rng.uniform(-2.861, 0.947, len(z))
    )
    yy = np.minimum(riverbed(z) + 0.21, grade(x, z) + 0.783)
    scale = rng.uniform(0.093, 1.246, (len(x), 3))
    pos = np.c_[x, yy - 0.24, z]
    ms = series(pos, scale, rng.uniform(0.0, tau, len(x)))
    for i in range(7):
        s.add(scree(i), ms[i::7], soffit)
    heather(s, rng, g)


def shoulder(s):
    # The low tracking lens can see the other side of the valley between
    # wheel spokes even at a fraction of a metre above rail height.
    x, z = np.meshgrid(np.linspace(-917.0, 581.0, 192), np.linspace(-1462.0, 3.0, 227))
    y = grade(x, z)
    m = surface(x, y, z, flip=True)
    m.data[:, 6] = 0.461
    s.add(m, I, mat("695837", 0.021, 0.858, 0.0, 0.203, 250))
