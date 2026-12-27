"""Banked circuit, guard rails, painted kerbs and the forested valley."""

from apex_drive import *
from apex_shop import *
from alps_pines import spruce
from alps_land import relief_noise, grad
from canopy import maple

asphalt = mat("484b52", 0.047, 0.653, 0.0, 0.068, 196)
white = mat("dadad2", 0.083, 0.632, 0.0, 0.134, 196, 1.0)
edge = mat("e9e9dc", 0.084, 0.631, 0.0, 0.159, 196, 2.0)
apron = mat("22765f", 0.076, 0.711, 0.0, 0.087, 196, 3.0)
drain = mat("262a31", 0.571, 0.471, 0.0, 0.097, 196, 4.0)
grit = mat("868075", 0.017, 0.787, 0.0, 0.226, 196, 5.0)
grass = mat("526537", 0.013, 0.891, 0.0, 0.149, 196, 6.0)
inside = mat("777769", 0.041, 0.693, 0.0, 0.079, 196, 7.0)
concrete = mat("afa898", 0.043, 0.832, 0.0, 0.11, 197, 1.0)
barrier = mat("092050", 0.174, 0.429, 0.0, 0.089, 197, 2.0)
fence = mat("464b51", 0.614, 0.591, 0.0, 0.067, 197)
alloy = mat("99a1ac", 0.814, 0.357, 0.0, 0.124, 197)
wire = mat("252a31", 0.37, 0.633, 0.0, 0.141, 197)
glass = mat("163044", 0.641, 0.194, 0.0, 0.041, 197, 3.0)
navy = mat("0d2866", 0.276, 0.353, 0.0, 0.071, 197)
white_shell = mat("dfded5", 0.171, 0.36, 0.0, 0.09, 197)
iron = mat("212b34", 0.67, 0.473, 0.0, 0.127, 197)
amber = mat("f4b51b", 0.23, 0.431, 0.027, 0.093, 197)
red = mat("d23227", 0.157, 0.531, 0.0, 0.174, 196, 1.0)
green = mat("286145", 0.174, 0.491, 0.0, 0.181, 196, 1.0)
glow = lit("ffe9ac", 3.1)
ice = lit("c7e9ff", 2.03)


def station(start, stop, step):
    return np.linspace(start, stop, max(2, 1 + ceil((stop - start) / step)))


def course(s, start, stop, profile, coat, spacing=0.93, wall=False):
    """Sweep a connected profile. The UV pair is lane offset and distance,
    even around the hairpin, so continuous markings follow the racing line.
    """
    u = station(start, stop, spacing)[:, None]
    x, y = np.asarray(profile).T
    if coat == asphalt:
        y = y + joint(u, x)
    p = spine(u, x, y)[0]
    uv = np.stack(np.broadcast_arrays(y if wall else x, u), axis=-1)
    s.add(surface(*np.moveaxis(p, -1, 0), uv=uv, flip=x[-1] > x[0]), I, coat)


def guide(s, lo, hi, x0, x1, y0, y1, coat, step=1.16):
    course(s, lo, hi, [(x0, y0), (x1, y1)], coat, step)


def cable_grid(s, start, stop, sign, x):
    # Slender crossing steel strands. Each has real width in space and
    # follows the banked track. The top strand folds inward over the track.
    def net(u, v):
        off = x - 0.264 * np.maximum(0.0, v - 3.61)
        return spine(u, off * sign, v)[0]

    def wires(u, v, w, d):
        p = np.stack([net(u, v), net(u + w, v), net(u + w, v + d), net(u, v + d)], axis=1)
        ids = np.arange(len(p))[:, None] * 4 + np.array([0, 1, 2, 0, 2, 3])
        s.add(Shape(p, ids), I, wire)

    h = np.arange(start, stop, 0.179)
    wires(h, h * 0.0 + 1.096, 0.0077, 2.533)
    wires(h, h * 0.0 + 3.629, 0.0077, 0.711)
    u, vv = np.meshgrid(station(start, stop, 2.19)[:-1], np.arange(1.134, 4.354, 0.162))
    step = (stop - start) / u.shape[1]
    wires(u.ravel(), vv.ravel(), step, 0.0071)


def catch_fence(s, lo, hi, sign):
    x = 14.73
    # Continuous concrete toe, replaceable painted barrier panels and
    # steel post shoes. Saw-cut joints are shaded in the panel chart.
    course(
        s,
        lo,
        hi,
        [
            (sign * (x - 0.649), -0.111),
            (sign * (x - 0.649), 0.217),
            (sign * (x - 0.37), 0.664),
            (sign * (x - 0.37), 1.121),
            (sign * (x - 0.306), 1.176),
            (sign * (x + 0.267), 1.176),
            (sign * (x + 0.267), -0.171),
        ],
        concrete,
        1.31,
        True,
    )
    course(
        s, lo, hi, [(sign * (x - 0.713), 0.21), (sign * (x - 0.703), 1.081)], barrier, 0.994, True
    )
    course(s, lo, hi, [(sign * (x - 0.714), 1.066), (sign * (x - 0.309), 1.146)], iron, 0.997, True)
    cable_grid(s, lo, hi, sign, x - 0.39)
    u = station(lo, hi, 3.913)
    m = basis(u, x * sign)
    for dz, w, vv in [(0.0, 0.087, 0.141), (0.083, 0.136, 0.021), (-0.083, 0.136, 0.021)]:
        s.add(cube(0), m @ T(-sign * 0.31, 2.387, dz) @ S(w, 2.519, vv), fence)
    s.add(cube(0.017, 1), m @ T(-sign * 0.31, 1.211, 0.0) @ S(0.263, 0.074, 0.373), iron)
    s.add(
        cube(0),
        m @ bar((-sign * 0.31, 3.631, 0.0), (-sign * 0.526, 4.417, 0.0), 0.104, 0.169),
        fence,
    )
    for y in (1.287, 2.19, 3.21, 3.649, 4.362):
        x1 = x - 0.371 - 0.269 * max(0.0, y - 3.61)
        guide(s, lo, hi, x1 * sign, x1 * sign, y, y + 0.0341, fence, 2.1)
    # Intermittent luminaires are fixed to tubular uprights outside the mesh.
    heads = m[3::9] @ T(x=sign * 0.673)
    for radius, y, h in ((0.196, 1.16, 2.561), (0.123, 5.344, 9.321), (0.106, 10.204, 1.431)):
        s.add(drum(9, 0.016), heads @ T(y=y) @ S(radius, h, radius), alloy)
    s.add(drum(8, 0), heads @ bar((0.0, 10.817, 0.0), (-sign * 1.751, 11.507, 0.0), 0.094), alloy)
    s.add(drum(8, 0), heads @ bar((0.0, 10.214, 0.0), (-sign * 0.781, 11.131, 0.0), 0.061), alloy)
    head = heads @ T(-sign * 1.822, 11.413, 0.0) @ Z(-sign * 0.431)
    s.add(cube(0.083, 2), head @ S(0.831, 0.287, 2.617), iron)
    for k in range(3):
        s.add(cube(0.034, 1), head @ T(y=-0.163, z=0.827 * (k - 1)) @ S(0.713, 0.061, 0.717), ice)
    # One row of brake-distance boards on the approach to the bend.
    if lo > 0 and sign < 0.0:
        for i, d in enumerate((150, 100, 50)):
            base = basis(361.0 - d, sign * (x - 0.311), 2.13)
            s.add(cube(0.031, 2), base @ Y(0.437) @ S(2.117, 1.367, 0.16), white_shell)
            obj, w = legend(str(d), 0.017, 804, font)
            s.add(
                obj,
                base
                @ Y(0.437)
                @ T(z=-0.091)
                @ Y(pi)
                @ S(1.741 / w, 1.03 / np.ptp(obj.data[:, 1]), 0.011),
                inlet,
            )


def roadbed(s, lo, hi):
    course(s, lo, hi, [(x, 0.0) for x in np.linspace(-7.713, 7.713, 33)], asphalt, 0.279)
    for sign in (-1, 1):
        guide(s, lo, hi, sign * 7.437, sign * 7.611, 0.0031, 0.0031, white, 0.537)
        profile = [(7.633, 0.0009), (7.831, 0.0197), (8.44, 0.061), (8.597, 0.065), (8.673, 0.044)]
        # Repeated shallow ribs give the kerb a working edge, including the
        # low side-light and shadows visible in the crane shot.
        u = station(lo, hi, 0.123)[:, None]
        x, y = np.asarray(profile).T
        depth = 0.0131 * np.cos(tau * u / 0.713) * v([0.0, 0.441, 1.0, 1.0, 0.0])
        p = spine(u, x * sign, y + depth)[0]
        uv = np.stack(np.broadcast_arrays(x, u), axis=-1)
        s.add(surface(*np.moveaxis(p, -1, 0), uv=uv, flip=sign > 0.0), I, edge)
        guide(s, lo, hi, sign * 8.679, sign * 10.943, 0.044, 0.061, apron, 0.711)
        guide(s, lo, hi, sign * 10.943, sign * 11.116, 0.061, 0.061, white, 0.711)
        guide(s, lo, hi, sign * 11.116, sign * 11.387, 0.057, 0.044, drain, 0.711)
        guide(s, lo, hi, sign * 11.387, sign * 14.272, 0.031, 0.023, grass if lo > 0 else inside)
        guide(s, lo, hi, sign * 14.272, sign * 36.0, -0.017, -0.221, inside)
        course(
            s,
            lo,
            hi,
            [
                (sign * x, y)
                for x, y in [
                    (34.0, -0.261),
                    (44.0, -0.31),
                    (54.0, 0.17),
                    (74.0, 1.761),
                    (104.0, 3.46),
                ]
            ],
            grass,
            2.79,
        )
        catch_fence(s, lo, hi, sign)
    if lo <= 0.0:
        # White grid marks, yellow wheel-stopping line and checker stripe.
        for j in range(2):
            cols = np.arange(44)
            m = series(
                np.stack(
                    ((cols - 21.5) * 0.341, 0.003 + cols * 0.0, 7.0 + j * 0.348 + cols * 0.0),
                    axis=1,
                )
            )
            for k, skin in enumerate((white, mat("1b1c21", 0.0, 0.73, 0.0, 0.117, 196, 1.0))):
                s.add(cube(0), m[(k + j) % 2 :: 2] @ S(0.341, 0.004, 0.348), skin)
        for j in range(14):
            x, z = grid_offset(j)
            s.box((x, 0.004, z + 2.886), (2.76, 0.006, 0.136), white, 0.0)
            s.box(
                (x, 0.003, z + 1.771),
                (2.491, 0.004, 0.059),
                mat("e7b838", 0.043, 0.611, 0.0, 0.081, 196, 1.0),
                0.0,
            )
            for k in (-1, 1):
                s.box((x + 1.311 * k, 0.004, z + 1.876), (0.121, 0.006, 2.01), white, 0.0)
        guide(s, lo, hi, 6.17, 6.291, 0.003, 0.003, white)


@lru_cache(None)
def ranges(flying):
    radius = np.geomspace(348.0, 2217.0, 117)[:, None]
    theta = np.arange(1021) * tau / 1021.0
    x = 99.0 + radius * np.cos(theta)
    z = (336.0 if flying else 14.0) + radius * np.sin(theta)
    # The circuit lies on a wooded shelf. The nearest undulation is almost
    # level and each receding ridge has finer, less strongly lit relief.
    bed = relief_noise(138, x + 0.163 * z, z - 0.063 * x)
    cloud = relief_noise(563, x, z)
    hills = bed(437.0, 0.731, 0.413) * 0.41 + 0.213 * bed(169.0, 1.4, 1.391)
    dome = 197.0 + 116.0 * hills + 17.1 * cloud(93.0, 0.779, 2.1) + 8.7 * bed(53.0, 1.39)
    ridge = np.maximum(0.0, 1.0 - abs(cloud(107.0, 0.447, 3.717)))
    height = dome + ridge * 17.6 + 3.13 * cloud(14.0, 1.53, 4.291)
    skirt = 31.0 + 27.1 * cloud(321.0, 0.617, 0.831) + 7.1 * cloud(54.0, 0.743)
    y = -13.0 + skirt * grad(391.0, 679.0, radius) + height * grad(597.0, 1471.0, radius)
    return surface(x, y, z, closed=True)


def forest(s, lo, hi):
    mountains = mat("5b6557", 0.041, 0.849, 0.0, 0.0, 202)
    s.add(ranges(lo > 0), I, mountains)
    s.add(panel(), T(0.0, -7.11, 179.0) @ X(-pi / 2) @ S(3701.0, 3701.0, 1.0), grass)
    palette = v(
        [
            mat(color, 0.019, 0.814, 0.0, 0.0, 201)
            for color in (
                "1f3a29",
                "2d4024",
                "35482b",
                "414c27",
                "223b27",
                "354429",
                "4c542b",
                "54482b",
            )
        ]
    )
    rng = np.random.default_rng(86497)
    for sign in (-1.0, 1.0):
        # Jittered stands avoid the repeating silhouettes of planted rows.
        # The infield is narrower on the inside radius.
        n = 838 if lo > 0 else 513
        u = rng.uniform(lo, hi, n)
        offset = rng.uniform(38.0, 102.0 if sign < 0 else 93.0, n)
        z = -1.173 + np.maximum(0.0, offset - 53.0) * 0.071
        # Forested sightlines through the gap between the two stands are
        # kept at full detail, including trees more than one row deep.
        section = ((u > 300.0) & (u < 407.0)) if lo > 0 else ((u > 117.0) & (u < 177.0))
        trees = (u > 181.0) & (u < 603.0) if lo > 0 else (u > -96.0) & (u < 183.0)
        clear = trees & ((u > 301.0) if sign > 0 else section)
        kind = rng.random(n) + 0.14 * np.sin(u * 0.13)
        deciduous = kind > 0.287
        quality = np.where(
            ((offset < 66.0) & clear) | ((offset < 84.0) & section), 2, np.where(trees, 1, 0)
        )
        pp = spine(u, sign * offset, z)[0]
        h = rng.uniform(10.21, 21.91, n) * (0.967 + 0.121 * np.sin(u * 0.064))
        h *= np.where(offset < 53.0, 0.761, 1.021)
        h *= np.where(deciduous, 0.851, 0.937)
        r = h * rng.uniform(0.717, 1.093, n)
        tint = palette[rng.integers(len(palette), size=n)]
        tint[:, :3] *= rng.uniform(0.736, 1.341, (n, 1))
        m = series(pp, np.c_[r, h, r], rng.uniform(0.0, tau, n))
        bark = mat("372c1e", 0.0, 0.914, wear=0.131)
        for k in range(3):
            indices = np.flatnonzero((quality == k) & ~deciduous)
            if len(indices):
                s.add(drum(6, 0), m[indices] @ T(y=0.154) @ S(0.013, 0.39, 0.013), bark)
            for seed in range(5):
                ix = indices[seed::5]
                if len(ix):
                    s.add(spruce(k + 2, seed + 21), m[ix], tint[ix])
            indices = np.flatnonzero((quality == k) & deciduous)
            for seed in range(7):
                ix = indices[seed::7]
                if not len(ix):
                    continue
                wood, shell, tips = maple("broad", int(k == 2), seed + 17)
                coat = tint[ix].copy()
                coat[:, :3] *= v([1.116, 1.141, 0.879])
                inner = coat.copy()
                inner[:, :3] *= 0.594
                s.add(wood, m[ix], bark)
                s.add(shell, m[ix], inner)
                s.add(tips, m[ix], coat)
