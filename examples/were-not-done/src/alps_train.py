"""Eight-car European electric set with a continuous lofted pressure shell.
Metres, +Z forward. Contact surface of the rail is the local Y datum.
"""

from form import *
from scipy.interpolate import PchipInterpolator
from alps_panels import patch, pane, combine, rounded_uv

# Dimensions shared with the permanent way and overhead line.
L = 25.31
cars = 8
gauge = 1.435
rail_center = gauge * 0.5 + 0.036
wheel_radius = 0.437
wire_y = 5.52
span = 46.5
anchor0 = 5.6


def contact(x):
    # The stagger distributes wear along the carbon pans; contact height
    # follows the shallow pre-sag below the stitched catenary.
    span_number = (x - anchor0) / span
    nearest = np.floor(span_number)
    u = span_number - nearest
    return 0.219 * (1.0 - 2.0 * u) * np.cos(pi * nearest), wire_y - 0.0157 * 4.0 * u * (1.0 - u)


post_metal = mat("c6cdd1", 0.391, 0.378, 0.0, 0.122)
aluminium = mat("97a3ad", 0.786, 0.329, 0.0, 0.147)
enamel = mat("e4e6e2", 0.147, 0.259, 0.0, 0.031)
silverline = mat("b7c8ce", 0.824, 0.203, 0.0, 0.059)
frame = mat("19232c", 0.673, 0.375, 0.0, 0.161)
rubber = mat("171a1f", 0.068, 0.653, 0.0, 0.223)
liner = mat("101620", 0.211, 0.311, 0.0, 0.051)
tint = mat("071423", 0.417, 0.141, 0.0, 0.019)
shadow = mat("080d12", 0.224, 0.412, 0.0, 0.147)
chassis = mat("323a42", 0.734, 0.412, 0.0, 0.291)
dark_sill = mat("4b5051", 0.577, 0.437, 0.0, 0.274)
ivory = mat("dcdedb", 0.223, 0.317, 0.0, 0.076)
safety = mat("ba2028", 0.264, 0.312, 0.0, 0.088)
orange = mat("db6726", 0.387, 0.381, 0.0, 0.116)
contact_copper = mat("7b5036", 0.831, 0.346, 0.0, 0.217)
insulator = mat("445862", 0.371, 0.296, 0.0, 0.164)
bearing = mat("805d47", 0.627, 0.528, 0.0, 0.357)
surface_livery = [mat("e6ebe9", 0.151, 0.246, 0.0, 0.0, 150, flag) for flag in (0.0, 1.0)]
glass = [mat("182435", 0.333, 0.157, 0.0, 0.0, 151, i) for i in range(4)]

# Stations of the driver's cab. Decoupled roof and floor curvature keep
# a high beltline and a low, gently rounded coupler fairing.
stations = np.array(
    [
        [-L, 1.485, 0.512, 3.981, 0.437],
        [-11.873, 1.485, 0.512, 3.981, 0.437],
        [-9.181, 1.483, 0.512, 3.953, 0.447],
        [-8.093, 1.477, 0.508, 3.884, 0.479],
        [-6.871, 1.467, 0.501, 3.686, 0.507],
        [-5.641, 1.435, 0.485, 3.277, 0.537],
        [-4.117, 1.378, 0.481, 2.673, 0.588],
        [-3.187, 1.327, 0.481, 2.384, 0.647],
        [-2.167, 1.252, 0.497, 2.176, 0.701],
        [-1.238, 1.136, 0.53, 2.014, 0.717],
        [-0.719, 0.981, 0.563, 1.907, 0.769],
        [-0.398, 0.796, 0.644, 1.809, 0.817],
        [-0.182, 0.581, 0.76, 1.683, 0.877],
        [-0.076, 0.371, 0.888, 1.553, 0.904],
        [-0.025, 0.217, 1.035, 1.428, 0.973],
        [-0.006, 0.113, 1.122, 1.335, 0.98],
        [0.0, 0.005, 1.219, 1.231, 1.0],
    ]
)
cab_shape = PchipInterpolator(stations[:, 0], stations[:, 1:])


def signed_power(x, p):
    return np.sign(x) * np.abs(x) ** p


def loft(z, cab):
    return np.moveaxis(cab_shape(z if cab else z * 0.0 - 18.0), -1, 0)


def skin(z, a, depth=0.0, cab=True):
    w, lo, hi, p = loft(z, cab)
    x = (w + depth) * signed_power(np.sin(a), p)
    y = 0.5 * (lo + hi) + (0.5 * (hi - lo) + depth) * signed_power(np.cos(a), p)
    if cab:
        z = z + depth * np.clip(1.0 + z, 0.0, 1.0)
    return np.stack(np.broadcast_arrays(x, y, z), axis=-1)


def side(z, y, k, depth=0.0, cab=True):
    w, lo, hi, p = loft(z, cab)
    h = np.clip((2.0 * y - lo - hi) / (hi - lo), -0.999, 0.999)
    a = np.arccos(signed_power(h, 1.0 / p))
    return skin(z, a * k, depth, cab)


def side_panel(z, y, width, height, k, depth, cab=True, fillet=0.117):
    u, h = rounded_uv(min(0.47, fillet / width), min(0.47, fillet / height), 4, 7)
    return patch(side(z + (u - 0.5) * width, y + (h - 0.5) * height, k, depth, cab), u, h)


@lru_cache(2)
def car_shell(cab):
    if cab:
        z = np.r_[
            np.linspace(-L + 0.187, -11.9, 26, endpoint=False),
            np.linspace(-11.9, -1.23, 117, endpoint=False),
            np.linspace(-1.23, -0.187, 37, endpoint=False),
            np.linspace(-0.187, -0.025, 29, endpoint=False),
            np.linspace(-0.025, 0.0, 17),
        ]
    else:
        z = np.linspace(-L + 0.187, -0.187, 49)
    a = np.arange(128)[None, :] * tau / 128 + 0.0000001
    xyz = skin(z[:, None], a, cab=cab)
    return surface(*xyz.transpose(2, 0, 1), closed=True, flip=True)


def visor(u, h, depth):
    z = -3.462 - 3.749 * h - (2.56 - 0.961 * h) * u * u
    a = u * (1.412 - 0.293 * h)
    return skin(z, a, depth)


def main_glass(s):
    # One curved, laminated wraparound visor, individual side lites, wipers
    # following the base of the glazing and a recess for the upper lamp.
    u, h = rounded_uv(0.121, 0.211, 46, 23, 6)
    for dx, dy, d, material in [
        (0.0, 0.0, 0.012, frame),
        (0.013, 0.014, 0.017, shadow),
        (0.032, 0.036, 0.023, steel),
        (0.039, 0.041, 0.028, liner),
        (0.052, 0.064, 0.033, glass[0]),
    ]:
        xyz = visor((2.0 * u - 1.0) * (1.0 - dx), dy + (1.0 - 2.0 * dy) * h, d)
        s.add(patch(xyz, u, h), I, material)
    for k in (-1, 1):
        for d, dh, du, col in [
            (0.012, 0.0, 0.0, liner),
            (0.023, 0.043, 0.037, frame),
            (0.032, 0.081, 0.061, glass[1]),
        ]:
            u, h = rounded_uv(0.083, 0.159, 14, 9)
            x = du + (1.0 - 2.0 * du) * u
            v1 = dh + (1.0 - 2.0 * dh) * h
            junction = visor(k * np.ones_like(v1), v1, 0.0)
            z = mix(junction[:, :, 2] + 0.16, -10.091, x)
            y = mix(junction[:, :, 1] - 0.041, 2.273 + 1.031 * v1, x)
            p = side(z, y, k, d)
            s.add(pane(p, u, h) if col is glass[1] else patch(p, u, h), I, col)
        # Driver's cab side pillar and recessed mirror camera.
        s.add(side_panel(-9.374, 2.769, 0.062, 1.037, k, 0.043, True, 0.016), I, rubber)
        s.add(ball(21, 12), T(side(-8.288, 2.18, k, 0.064)) @ S(0.142, 0.088, 0.227), frame)
        s.add(ball(16, 8), T(side(-8.433, 2.178, k, 0.108)) @ S(0.078, 0.056, 0.112), tint)
        # Lower drive and pantograph linkage. Wipers arc across the real visor.
        p = visor(k * np.linspace(0.036, 0.747, 37), np.linspace(0.116, 0.151, 37), 0.061)
        s.pipe(p, 0.018, rubber, n=8)
        m = visor(0.673 * k, 0.031, 0.067)
        s.link(m, p[15], 0.022, frame, n=9)
        s.link(m + v([0.039 * k, 0.039, 0.0]), p[19], 0.012, aluminium, n=7)
        s.add(ball(18, 9), T(m) @ S(0.057, 0.053, 0.056), chassis)
    s.pipe(visor(v([0.0] * 25), np.linspace(0.026, 0.951, 25), 0.044), 0.0154, frame, n=8)


def lamps(u, vv, k, d=0.0):
    # Both halves of the lower light cluster are fitted to the same loft.
    z = -0.657 - 1.742 * u + 0.108 * vv
    a = 1.243 - 0.177 * u + 0.027 * np.sin(u * pi) - vv * (0.487 - 0.167 * u)
    return skin(z, k * a, d)


lamp_origins = [lamps(0.268, 0.49, k, 0.092) for k in (-1, 1)]


def head(s, cab):
    main_glass(s)
    led = lit("c7ebff", 12.46) if cab > 0 else lit("ff1710", 5.81)
    drl = lit("a8dafa", 6.9) if cab > 0 else lit("ff1413", 3.04)
    # A central marker in the base of the windscreen.
    for scale, depth, col in [
        (1.0, 0.017, frame),
        (0.881, 0.024, liner),
        (0.613, 0.041, led if cab > 0 else tint),
    ]:
        u, h = rounded_uv(0.219, 0.394, 8, 7)
        xyz = visor((u - 0.5) * 0.071 * scale, 0.092 + (h - 0.5) * 0.091 * scale, depth + 0.044)
        s.add(patch(xyz, u, h), I, col)
    for k in (-1, 1):
        u, h = rounded_uv(0.269, 0.39, 22, 10)
        for sideMargin, upperMargin, depth, col in [
            (0.0, 0.0, 0.009, aluminium),
            (0.017, 0.041, 0.034, liner),
            (0.041, 0.107, 0.041, tint),
            (0.069, 0.156, 0.047, shadow),
        ]:
            p = lamps(
                mix(sideMargin, 1.0 - sideMargin, u),
                mix(upperMargin, 1.0 - upperMargin, h),
                k,
                depth,
            )
            s.add(patch(p, u, h), I, col)
        for j in (0.201, 0.386):
            for d, scale, col in [
                (0.052, 1.0, aluminium),
                (0.061, 0.883, tint),
                (0.072, 0.647, led),
            ]:
                p = lamps(j + 0.087 * (u - 0.5) * scale, 0.567 + 0.364 * (h - 0.5) * scale, k, d)
                s.add(patch(p, u, h), I, col)
        for t in np.arange(0.13, 0.863, 0.071):
            p = lamps(t + 0.061 * (u - 0.5), 0.276 + 0.096 * (h - 0.5), k, 0.062)
            s.add(patch(p, u, h), I, drl)
        # Brake cooling grille and a small plated service handle.
        z = np.linspace(-1.56, -3.39, 29)
        for j in range(4):
            path = side(z, 0.783 - 0.047 * j, k, 0.023)
            s.pipe(path, 0.017, frame, n=7)
        s.add(side_panel(-3.704, 1.887, 0.31, 0.077, k, 0.019, True, 0.028), I, aluminium)
        s.add(side_panel(-3.683, 1.892, 0.24, 0.048, k, 0.027, True, 0.021), I, rubber)
    # The coupler cover follows the broad nose, with a precise inset joint.
    a = np.linspace(0, tau, 139)
    z = -0.291 - 0.433 * np.sin(a) ** 2 - 0.052 * (1.0 - np.cos(a))
    for offset, r, material in [(0.0, 0.0043, post_metal), (-0.008, 0.0029, aluminium)]:
        s.pipe(skin(z + offset, a, 0.007), r, material, n=7)
    s.pipe(skin(np.linspace(-0.291, -3.433, 57), 0.0, 0.003), 0.0051, aluminium, n=6)
    # A separate lower aerodynamic skirt and a steel deflector.
    q = np.array(
        [
            [-10.01, 1.198, 0.221, 0.64],
            [-6.147, 1.179, 0.191, 0.612],
            [-4.056, 1.089, 0.152, 0.592],
            [-2.441, 1.031, 0.137, 0.628],
            [-1.371, 0.981, 0.154, 0.653],
            [-0.918, 0.803, 0.223, 0.727],
            [-0.611, 0.184, 0.314, 0.703],
            [-0.572, 0.0, 0.503, 0.503],
        ]
    )
    z = np.linspace(q[0, 0], q[-1, 0], 51)[:, None]
    w, bot, top = PchipInterpolator(q[:, 0], q[:, 1:])(z).transpose(2, 0, 1)
    a = np.linspace(0, tau, 33)[None, :]
    x = w * signed_power(np.sin(a), 0.451)
    y = (bot + top) * 0.5 + signed_power(np.cos(a), 0.513) * (top - bot) * 0.5
    s.add(surface(x, y, z), I, frame)
    s.add(cube(0.145, 2), T(0.0, 0.188, -1.923) @ S(1.917, 0.138, 1.984), chassis)
    s.add(cube(0.109, 1), T(0.0, 0.137, -1.554) @ S(1.763, 0.093, 1.22), steel)


@lru_cache(40)
def windows(cab):
    # Three conformal layers per side: the seat, a thin brushed rim and the
    # actual glazing. UV coordinates restart inside each pane.
    parts = [[], [], []]
    count = 6 if cab else 12
    z0 = -12.92 if cab else -3.523
    stations = np.linspace(z0, -21.806, count)
    for k in (-1, 1):
        for j in stations:
            for i, (w, h, d, r) in enumerate(
                [
                    (1.494, 1.051, 0.012, 0.141),
                    (1.457, 1.017, 0.017, 0.127),
                    (1.397, 0.952, 0.023, 0.117),
                ]
            ):
                parts[i].append(side_panel(j, 2.77, w, h, k, d, cab, r))
    return [join(*p) for p in parts]


@lru_cache(16)
def entry(cab):
    parts = [[] for _ in range(10)]
    for k in (-1, 1):
        for i, j in enumerate((-11.171 if cab else -1.823, -23.458)):
            driver = cab and i == 0
            width = 0.891 if driver else 1.197

            def panel(index, z, y, w, h, d, r=0.013):
                parts[index].append(side_panel(z, y, w, h, k, d, cab, r))

            panel(0, j, 2.159, width + 0.091, 2.493, 0.012, 0.106)
            panel(1, j, 2.159, width + 0.049, 2.452, 0.021, 0.081)
            panel(2, j, 2.159, width, 2.411, 0.033, 0.061)
            panel(3, j, 2.719, width * 0.628, 1.021, 0.041, 0.117)
            panel(4, j, 2.719, width * 0.564, 0.963, 0.049, 0.097)
            for x in (-1, 1):
                panel(5, j + (width * 0.5 + 0.131) * x, 1.696, 0.037, 1.17, 0.028, 0.017)
                for y in (1.144, 2.247):
                    panel(6, j + (width * 0.5 + 0.131) * x, y, 0.063, 0.071, 0.036, 0.023)
            panel(0, j + width * 0.296, 1.811, 0.171, 0.189, 0.044, 0.069)
            panel(7, j + width * 0.296, 1.811, 0.117, 0.127, 0.056, 0.051)
            panel(5, j, 1.039, width * 0.814, 0.049, 0.039, 0.014)
            for m in (-1, 1):
                panel(6, j - 0.277, 1.879 + m * 0.039, 0.139, 0.028, 0.049, 0.007)
            if not driver:
                panel(8, j - 0.21, 1.671, 0.139, 0.093, 0.051, 0.041)
                panel(9, j - 0.21, 1.677, 0.113, 0.067, 0.058, 0.031)
    return [join(*p) for p in parts]


@lru_cache(8)
def bellows():
    # The weather seal rims share the same centre as the drawbar.
    a = tau * np.arange(64)[None, :] / 64 + 0.00001
    z = np.linspace(-0.244, 0.244, 39)[:, None]
    r = 0.038 * np.cos(5.0 * tau * z / 0.488)
    x = (1.311 + r) * signed_power(np.sin(a), 0.391)
    y = 2.197 + (1.577 + r) * signed_power(np.cos(a), 0.411)
    return surface(x, y, z, closed=True)


def carsides(s, cab):
    s.add(car_shell(cab), I, surface_livery[int(cab)])
    for p, surf in zip(windows(cab), (rubber, frame, glass[2])):
        s.add(p, I, surf)
    for p, surf in zip(
        entry(cab),
        (
            rubber,
            aluminium,
            mat("e4e6e2", 0.137, 0.263, 0.0, 0.013, 150, int(cab), 1.0),
            liner,
            glass[3],
            steel,
            frame,
            orange,
            safety,
            aluminium,
        ),
    ):
        s.add(p, I, surf)
    # Continuous sill over the service bay. Upper seal, drainage grooves
    # and access equipment are mounted on the curved body.
    z0 = -9.721 if cab else -0.256
    for k in (-1, 1):
        a, b = side(z0, 3.511, k, 0.014, cab), side(-L + 0.251, 3.511, k, 0.014, cab)
        s.link(a, b, 0.021, aluminium, n=8)
        a, b = side(z0, 0.731, k, 0.003, cab), side(-L + 0.251, 0.731, k, 0.003, cab)
        s.link(a, b, 0.026, frame, n=9)
        for z in (-11.171, -23.458) if cab else (-1.823, -23.458):
            s.box((k * 1.336, 0.846, z), (0.277, 0.091, 1.304), shadow, 0.047)
            s.box((k * 1.393, 0.847, z), (0.237, 0.053, 1.123), steel, 0.091)
            s.box((k * 1.416, 0.861, z), (0.145, 0.042, 1.023), orange, 0.051)
        # Recessed dot-matrix destination display and class numbers.
        s.add(side_panel(-21.034, 1.881, 1.006, 0.251, k, 0.016, cab, 0.028), I, frame)
        s.add(side_panel(-21.034, 1.881, 0.939, 0.193, k, 0.024, cab, 0.021), I, shadow)
        u = np.arange(0.0, 0.733, 0.057)
        for i in range(2):
            z = -21.427 + u[(np.arange(len(u)) + i * 3) % 7 != 1]
            p = side(z, np.full(len(z), 1.855 + 0.063 * i), k, 0.028, cab)
            s.add(cube(0), series(p) @ S(0.018, 0.024, 0.038), lit("e4a241", 1.607))


def suspension(s, p):
    # Secondary spring stack and two diagonal dampers at each axle.
    s.add(cube(0.088, 1), p @ S(0.181, 0.187, 3.041), chassis)
    for z in (-1, 1):
        t = p @ T(z=1.241 * z)
        s.add(cube(0.112, 1), t @ S(0.22, 0.297, 0.367), frame)
        s.add(drum(16, 0), t @ Z(pi / 2) @ S(0.108, 0.256, 0.108), bearing)
        s.add(drum(12, 0), t @ Z(pi / 2) @ S(0.074, 0.262, 0.074), steel)
        s.add(cube(0.074, 1), t @ T(y=0.123) @ S(0.257, 0.057, 0.342), aluminium)
        s.add(
            drum(10, 0),
            t @ T(0.013, 0.161, -0.413 * z) @ X(-0.841 * z) @ S(0.033, 0.756, 0.033),
            chassis,
        )
        s.add(
            drum(10, 0),
            t @ T(0.013, 0.077, -0.311 * z) @ X(-0.841 * z) @ S(0.044, 0.481, 0.044),
            bearing,
        )
        for j in range(3):
            s.add(
                drum(12, 0.071),
                t @ T(0.0, 0.091 + 0.061 * j, -0.366 * z) @ S(0.111, 0.048, 0.111),
                steel,
            )


@lru_cache(1)
def wheelset():
    # The flange faces the four-foot. The running surface touches y=0.
    profile = v(
        [
            [0.0, -0.077],
            [0.307, -0.077],
            [0.386, -0.086],
            [0.413, -0.111],
            [0.463, -0.103],
            [0.468, -0.087],
            [0.464, -0.072],
            [0.439, -0.054],
            [0.437, -0.033],
            [0.436, 0.041],
            [0.429, 0.058],
            [0.371, 0.059],
            [0.353, 0.016],
            [0.186, 0.0],
            [0.155, 0.049],
            [0.117, 0.063],
            [0.0, 0.068],
        ]
    )
    return lathe(profile, 32)


def bogies(s, cab):
    z0 = -9.457 if cab else -3.196
    z1 = -L + 3.208
    centres = v([z0, z1])
    positions = np.array(
        [[0.0, wheel_radius, z + axle * 1.241] for z in centres for axle in (-1, 1)]
    )
    p = series(positions)
    for k in (-1, 1):
        s.add(wheelset(), p @ T(x=rail_center * k) @ Z(-k * pi * 0.5), dark_sill)
        s.add(drum(17, 0.047), p @ T(x=0.437 * k) @ Z(-pi * 0.5) @ S(0.338, 0.086, 0.338), frame)
        s.add(drum(18, 0), p @ T(x=0.481 * k) @ Z(-pi * 0.5) @ S(0.327, 0.017, 0.327), aluminium)
        t = series(np.c_[centres * 0 + k * 1.021, centres * 0 + 0.456, centres])
        suspension(s, t)
        s.add(cube(0.111, 1), t @ T(y=0.073) @ S(0.256, 0.166, 3.616), dark_sill)
        s.add(drum(13, 0), t @ T(y=0.056) @ S(0.371, 0.177, 0.371), rubber)
    s.add(drum(13, 0), p @ Z(-pi * 0.5) @ S(0.081, 1.993, 0.081), frame)
    # Bolt heads and disc shoes spin under the nonrotating axle boxes.
    for z in positions[:, 2]:
        tr = s.group(lambda c, z=z: T(0.0, wheel_radius, z) @ X(rolling(c.t) / wheel_radius))
        bolts = v(
            [
                X(tau * j / 7) @ T(0.538 * k, 0.247, 0.0) @ Z(pi * 0.5)
                for j in range(7)
                for k in (-1, 1)
            ]
        )
        s.add(drum(6, 0), bolts @ S(0.023, 0.026, 0.023), steel, parent=tr)
    # Battery boxes, fins and electrical cabinets between the bogies.
    length = z0 - z1 - 3.969
    mid = (z0 + z1) * 0.5
    s.box((0.0, 0.466, mid), (2.342, 0.523, length), chassis, 0.063)
    for k in (-1, 1):
        s.box((k * 1.183, 0.492, mid), (0.102, 0.387, length * 0.974), dark_sill, 0.064)
        z = mid + np.arange(-0.451 * length, 0.45 * length, 0.157)
        p = series(np.c_[z * 0 + 1.236 * k, z * 0 + 0.477, z])
        s.add(cube(0), p @ S(0.022, 0.194, 0.058), frame)
        s.box((k * 1.258, 0.371, mid), (0.033, 0.033, length * 0.913), aluminium, 0.04)
        for q in (-0.371, 0.083, 0.392):
            s.box((k * 1.254, 0.488, mid + length * q), (0.022, 0.342, 0.071), chassis, 0.021)


def roofs(s, cab):
    for k in (-1, 1):
        for j in range(2):
            z1 = -10.396 if cab else -0.316
            z2 = -L + 0.316
            s.link(
                (k * (1.021 + 0.071 * j), 3.921, z1),
                (k * (1.021 + 0.071 * j), 3.921, z2),
                0.027,
                aluminium,
                n=7,
            )
    for z in [-14.376, -20.47] if cab else [-3.69, -13.747, -20.47]:
        s.box((0.0, 3.964, z), (2.153, 0.138, 3.37), aluminium, 0.12)
        s.box((0.0, 4.039, z), (1.97, 0.048, 2.949), frame, 0.1)
        u = np.linspace(-1.36, 1.36, 32)
        m = series(np.c_[u * 0, u * 0 + 4.066, u + z])
        s.add(cube(0), m @ X(0.206) @ S(1.927, 0.037, 0.046), steel)
        s.box((0.0, 4.072, z), (0.161, 0.041, 2.941), aluminium, 0.07)
    if cab:
        for j in range(2):
            s.add(ball(22, 9), T(0.0, 3.934, -9.991 - 0.57 * j) @ S(0.201, 0.149, 0.246), ivory)


def pantograph(s, offset, raised=True):
    # Independent foot insulators, conductor bank and folded copper braid.
    z = -7.929
    s.box((0.0, 3.997, z), (2.106, 0.094, 4.724), dark_sill, 0.043)
    feet = v([T(k * 0.558, 4.104, z + j * 0.717) for j in (-1, 1) for k in (-1, 1)])
    for j in range(4):
        s.add(drum(16, 0.097), feet @ T(y=0.047 * j) @ S(0.111, 0.031, 0.111), insulator)
    s.add(drum(14, 0), feet @ S(0.049, 0.367, 0.049), contact_copper)
    for k in (-1, 1):
        s.box((0.589 * k, 4.263, z), (0.127, 0.087, 1.967), frame, 0.063)
    s.box((0.0, 4.298, z - 0.071), (1.631, 0.114, 0.117), frame, 0.066)
    s.pipe(
        v(
            [
                [-0.934, 4.087, z - 1.583],
                [-0.897, 4.237, z - 1.561],
                [-0.762, 4.284, z - 0.713],
                [-0.629, 4.312, z - 0.466],
                [-0.256, 4.347, z - 0.23],
            ]
        ),
        0.041,
        contact_copper,
        n=9,
    )
    # The top carbon strip remains in contact through each section's sag.
    parent = s.parent
    base_y = 4.301
    pan_z = z + 0.417

    def sprung(c):
        dy = contact(rolling(c.t) + offset + pan_z)[1] - base_y
        return T(y=base_y) @ S(1.0, dy if raised else 0.159, 1.0) @ T(y=-base_y)

    s.under(s.group(sprung))
    for k in (-1, 1):
        low = v([k * 0.259, base_y, z])
        knee = v([k * 0.286, base_y + 0.472, z - 1.659])
        top = v([k * 0.314, base_y + 0.928, pan_z])
        s.link(low, knee, 0.051, frame, 10)
        s.link(
            low + v([0.131 * k, 0.0, -0.183]),
            knee + v([0.117 * k, -0.086, -0.073]),
            0.024,
            chassis,
            8,
        )
        s.link(knee, top, 0.042, aluminium, 9)
        s.link(
            knee + v([-0.134 * k, 0.023, 0.147]),
            top + v([-0.143 * k, -0.081, -0.101]),
            0.026,
            chassis,
            8,
        )
        s.cyl(knee, 0.097, 0.171, frame, Z(pi / 2), n=14)
        s.cyl(knee + v([0.077 * k, 0.0, 0.0]), 0.058, 0.026, safety, Z(pi / 2), n=10)
        s.link(top, top + v([k * 0.313, 0.01, 0.0]), 0.038, frame, 8)
        for w in (-0.193, 0.193):
            s.link(top, top + v([0.0, 0.039, w]), 0.027, aluminium, 8)
            s.pipe(
                v(
                    [
                        [k * 0.698, base_y + 0.983, pan_z + w],
                        [k * 0.813, base_y + 0.947, pan_z + w],
                        [k * 0.916, base_y + 0.873, pan_z + w],
                        [k * 0.989, base_y + 0.716, pan_z + w],
                    ]
                ),
                0.019,
                dark_sill,
                n=8,
            )
    for w in (-0.193, 0.193):
        s.box((0.0, base_y + 0.982, pan_z + w), (1.453, 0.036, 0.071), rubber, 0.041)
    s.box((0.0, base_y + 0.927, pan_z), (1.259, 0.054, 0.062), frame, 0.046)
    s.under(parent)


def rolling(t):
    return (t - 32.8) * 90.63 - 174.12


def consist(s):
    # Keep the direction of the rear driving car and its red lamps correct.
    parent = s.parent
    train = s.group(lambda c: T(z=rolling(c.t)))
    for i in range(cars):
        cab = 1 if i == 0 else (-1 if i == cars - 1 else 0)
        tr = T(z=-i * L) if cab >= 0 else T(z=-cars * L) @ Y(pi)
        s.under(s.group(tr, train))
        if cab:
            head(s, cab)
        carsides(s, bool(cab))
        bogies(s, bool(cab))
        roofs(s, bool(cab))
        if i in (2, 5):
            pantograph(s, -i * L, i == 2)
    s.under(train)
    z = -np.arange(1, cars) * L
    m = series(np.c_[z * 0, z * 0, z])
    s.add(bellows(), m, rubber)
    s.add(cube(0.073, 1), m @ T(y=0.651) @ S(0.713, 0.273, 0.597), frame)
    s.under(parent)
