"""The outlying light. A weathered granite tower in an Atlantic squall.

No skyline or photograph. A jointed skerry intersects a breaking spectrum.
The pressure plumes use the same release positions, speeds and timing as
the volumetric water in nord_lens.wgsl.
"""

from form import *
from tide import sea
from nordwash import spindrift

black = mat("171b1f", 0.541, 0.343, 0.0, 0.194, 114, 0.277)
iron = mat("3a413e", 0.637, 0.318, 0.0, 0.237, 114, 0.487)
brass = mat("96643b", 0.843, 0.293, 0.0, 0.233, 114, 0.463)
copper = mat("733b24", 0.691, 0.394, 0.0, 0.283, 114, 0.713)
zinc = mat("625957", 0.719, 0.319, 0.0, 0.221, 114, 0.411)
rimred = mat("7f2118", 0.437, 0.51, 0.0, 0.217, 114, 0.447)
darkred = mat("8d251a", 0.017, 0.787, 0.0, 0.112, 117, 0.61)
chalk = mat("c2c1ad", 0.013, 0.684, 0.0, 0.126, 117, 0.671)
granite = mat("5e5d55", 0.049, 0.731, 0.0, 0.276, 117, 1.0)
edge = mat("70675b", 0.037, 0.724, 0.0, 0.239, 117, 0.861)
flame = mat("ffbb72", 0.181, 0.327, 2.77, 0.091)
cliff = mat("353832", 0.073, 0.68, 0.0, 0.147, 118, 0.2)


def cliffs(s):
    # Shoaling ledges. An oblique family of joint planes fractures the granite
    # rather than making the perimeter a radial layer cake.
    from scipy.ndimage import gaussian_filter

    rng = np.random.default_rng(86421)
    n = 373
    a = np.linspace(-39.0, 39.0, n)
    x, z = np.meshgrid(a, a)
    angle = np.arctan2(x, z)
    radius = np.sqrt((x * 0.857) ** 2 + (z * 1.033) ** 2)

    def noise(depth):
        p = gaussian_filter(rng.normal(size=x.shape), depth)
        return p / p.std()

    bulk = 0.49 * noise(13.71) + 0.31 * noise(6.91) + 0.26 * noise(2.33)
    rough = 0.14 * noise(0.97) + 0.043 * noise(0.31)
    line = 1.13 * x + 0.374 * z + 0.571 * bulk
    joint = np.abs(np.sin(line * 0.619 - 0.19 * bulk))
    detail = np.abs(np.sin(line * 1.637 + 0.51 * bulk))
    cross = np.abs(np.sin(z * 0.931 - 0.317 * x + 0.227 * line))
    head = 2.431 * np.cos(angle * 3.0 + 0.739) + 1.331 * np.cos(angle * 6.0 + 1.47)
    shelf = (joint - 0.5) * 0.81 + (detail - 0.5) * 0.337 + (cross - 0.5) * 0.381
    joints = np.maximum(0.0, 1.0 - 16.0 * np.minimum(detail, cross))
    grain = np.maximum(0.0, 1.0 - 7.0 * joint)
    r = radius - bulk * 1.497 - head
    y = (
        4.21
        - 0.163 * r
        - 0.0137 * r * r
        + 0.391 * bulk
        + shelf
        - joints * 0.43
        - 0.61 * grain
        + rough
    )
    y = np.maximum(y, 4.617 - radius * 0.237 - 0.00861 * radius**2 + 0.317 * bulk + rough)
    y += (
        2.176
        * (((np.sin(0.41 * x + 0.73 * z) + 1.0) * 0.5) ** 4)
        * np.exp(-(((radius - 14.74) / 5.71) ** 2))
    )
    y = np.maximum(y, -7.0)
    s.add(surface(x, y, z, flip=True), I, cliff)
    # Fracture meshes with a planar strike, fine-grained displacement, and
    # strongly unequal axes. Each of the 15 forms is instanced sparingly.
    for j in range(15):
        u, vv = np.meshgrid(np.linspace(-1.0, 1.0, 14), np.linspace(-1.0, 1.0, 14))
        pieces = []
        p = 0.57 + 0.241 * rng.uniform()
        phase = rng.uniform(-pi, pi, 5)
        for rot in (I, Y(pi), Y(pi / 2), Y(-pi / 2), X(pi / 2), X(-pi / 2)):
            base = np.stack((u, vv, np.ones_like(u)), axis=-1) @ rot[:3, :3].T
            vector = unit(base)
            a1, b1, c1 = vector.transpose(2, 0, 1)
            carve = np.abs(np.sin(5.41 * a1 - 3.1 * b1 + 1.97 * c1 + phase[1]))
            offset = (
                0.119 * np.sin(3.43 * a1 + phase[0])
                + 0.081 * carve
                - 0.193 * np.maximum(0.0, 1.0 - carve * 6.0)
            )
            offset += 0.083 * np.sin(7.14 * b1 - 5.73 * c1 + phase[3]) + 0.047 * np.sin(
                18.14 * a1 + 9.13 * b1 + phase[2]
            )
            rock = np.sign(vector) * np.abs(vector) ** p * (1.0 + offset[:, :, None])
            rock[:, :, 1] = np.minimum(
                rock[:, :, 1], 0.717 + 0.329 * a1 - 0.193 * c1 + 0.307 * np.sin(phase[4])
            )
            rock[:, :, 0] += 0.241 * rock[:, :, 1]
            pieces.append(surface(*rock.transpose(2, 0, 1)))
        body = join(*pieces)
        count = 9
        if j < 9:
            a0 = rng.uniform(-pi, pi, count)
            rr = rng.uniform(8.13, 22.37, count)
            xx = np.sin(a0) * rr * 1.169
            zz = np.cos(a0) * rr * 0.973
            yy = 3.73 - 0.139 * rr - 0.0071 * rr**2
            size = (3.91 - 0.112 * rr) * rng.uniform(0.743, 1.361, count)
        else:
            count = 6
            root_x, root_z = [
                (-39.0, 6.0),
                (37.0, -7.0),
                (-62.0, -15.0),
                (59.0, 17.0),
                (-26.0, 18.0),
                (23.0, 5.0),
            ][j - 9]
            xx = root_x + rng.normal(0.0, 3.71, count)
            zz = root_z + rng.normal(0.0, 2.11, count)
            yy = rng.uniform(-1.41, 0.03, count)
            size = rng.uniform(1.11, 4.361, count)
        x_axis = size * rng.uniform(0.736, 1.163, count)
        z_axis = size * rng.uniform(1.437, 2.091, count)
        y_axis = size * rng.uniform(0.739, 1.286, count)
        mats = series(
            np.c_[xx, yy, zz], np.c_[x_axis, y_axis, z_axis], rng.normal(0.431, 0.297, count)
        )
        tone = ["2f3131", "403e39", "4a463d", "303435", "34322d", "474c48"][j % 6]
        s.add(body, mats, mat(tone, 0.058, 0.673, 0.0, 0.183, 118, rng.uniform(0.17, 0.61)))


def plinth(s):
    s.add(
        lathe(
            [
                (7.637, 0.0),
                (7.94, 0.97),
                (7.694, 3.717),
                (7.627, 4.393),
                (7.941, 4.447),
                (7.94, 4.677),
                (7.631, 4.777),
                (7.733, 5.497),
                (0.0, 5.497),
            ],
            128,
        ),
        I,
        granite,
    )
    s.add(
        lathe(
            [
                (7.61, 5.477),
                (7.994, 5.536),
                (8.031, 5.774),
                (7.941, 5.861),
                (7.211, 5.879),
                (7.171, 5.641),
                (0.0, 5.641),
            ],
            112,
        ),
        I,
        edge,
    )
    # A gallery with a break at the pilot ladder.
    angles = np.arange(36) * tau / 36.0
    angles = angles[np.abs(np.angle(np.exp(1j * (angles - 0.813)))) > 0.113]
    m = v([Y(a) @ T(z=7.633) for a in angles])
    s.add(drum(10, 0.073), m @ T(y=6.453) @ S(0.059, 1.317, 0.059), iron)
    s.add(drum(13, 0.06), m @ T(y=5.934) @ S(0.126, 0.179, 0.126), black)
    s.add(ball(11, 6), m @ T(y=7.131) @ S(0.084), copper)
    for h in (6.43, 7.127):
        s.add(arch(7.596, 7.669, 0.074, 0.082, 6.072, 151), T(y=h) @ Y(-0.719) @ X(pi / 2.0), iron)
    for sign in (-1.0, 1.0):
        rail = Y(0.831) @ T(sign * 0.717, 3.27, 8.086) @ X(-0.091)
        s.add(drum(14, 0.03), rail @ S(0.077, 7.321, 0.077), iron)
    rung = [
        Y(0.831)
        @ T(0.0, 6.661 - 0.329 * j, 7.811 + j * 0.029)
        @ Z(pi / 2.0)
        @ S(0.056, 1.577, 0.056)
        for j in range(18)
    ]
    s.add(drum(12, 0.031), rung, iron)
    # Massive ground course, rain-shedding plinth and dressed doorway.
    s.add(
        lathe(
            [
                (6.391, 5.613),
                (6.433, 5.932),
                (6.21, 6.017),
                (5.817, 8.429),
                (5.741, 8.461),
                (5.854, 8.86),
                (5.551, 8.957),
            ],
            113,
        ),
        I,
        granite,
    )
    steps = Y(0.233)
    for j in range(3):
        q = steps @ T(0.0, 5.771 + j * 0.173, 6.931 - 0.361 * j)
        s.add(cube(0.017), q @ S(2.541, 0.251, 0.433), edge)
    q = Y(0.233) @ T(0.0, 7.697, 6.047) @ X(-0.131)
    s.add(cube(0.013), q @ S(2.711, 3.017, 0.541), edge)
    s.add(cube(0.047), q @ T(z=0.247) @ S(2.091, 2.761, 0.311), black)
    s.add(cube(0.061), q @ T(z=0.437) @ S(1.617, 2.631, 0.147), rimred)
    for y in (-1.011, 0.029, 0.911):
        s.add(cube(0.044), q @ T(y=y, z=0.531) @ S(1.667, 0.103, 0.057), black)
    s.add(cube(0.043), q @ T(y=0.611, z=0.527) @ S(0.977, 0.561, 0.034), flame)
    s.add(cube(0.06), q @ T(y=1.611, z=0.071) @ S(2.97, 0.214, 1.143), edge)
    for x in (-0.303, 0.0, 0.303):
        s.add(cube(0.041), q @ T(x, 0.609, 0.584) @ S(0.057, 0.577, 0.071), iron)


def tower(s):
    # Battered wall. Each level has its own radius and projecting weather course.
    profile = [
        (8.739, 5.639),
        (12.47, 5.23),
        (16.791, 4.712),
        (20.36, 4.341),
        (25.91, 3.897),
        (31.53, 3.53),
        (37.716, 3.227),
    ]
    for j, ((h0, r0), (h1, r1)) in enumerate(zip(profile, profile[1:])):
        surf = (granite, chalk, chalk, darkred, chalk, darkred)[j]
        s.add(lathe([(r0, h0), (r1, h1)], 148), I, surf)
        lip = lathe(
            [
                (r0, h0 - 0.167),
                (r0 + 0.077, h0 - 0.113),
                (r0 + 0.073, h0 + 0.031),
                (r0, h0 + 0.083),
            ],
            131,
        )
        s.add(lip, I, surf)
        if j == 2:
            continue
        slope = atan2(r1 - r0, h1 - h0)
        y = mix(h0, h1, 0.569)
        r = mix(r0, r1, 0.569)
        for i in range(4):
            q = Y(i * pi * 0.5 - 0.093 + 0.091 * (j % 2)) @ T(0.0, y, r - 0.071) @ X(slope)
            s.add(cube(0.047), q @ S(1.136, 1.873, 0.38), edge)
            s.add(cube(0.117), q @ T(z=0.146) @ S(0.937, 1.544, 0.249), black)
            s.add(cube(0.041), q @ T(z=0.243) @ S(0.684, 1.321, 0.094), flame)
            for x1 in (-0.147, 0.147):
                s.add(cube(0.063), q @ T(x1, 0.0, 0.319) @ S(0.037, 1.37, 0.043), zinc)
            for y1 in (-0.31, 0.0, 0.31):
                s.add(cube(0.073), q @ T(y=y1, z=0.334) @ S(0.731, 0.041, 0.046), zinc)
            for y1 in (-0.931, 0.973):
                s.add(cube(0.036), q @ T(y=y1, z=0.061) @ S(1.341, 0.224, 0.461), granite)
                s.add(cube(0.034), q @ T(y=y1 + 0.086, z=0.069) @ S(1.461, 0.084, 0.617), edge)
    # Rainwater leader and keepers' brackets.
    for sign in (-1.0, 1.0):
        angle = sign * 0.941
        pts = []
        for h, r in profile:
            pts.append(((r + 0.136) * sin(angle), h, (r + 0.136) * cos(angle)))
            s.add(cube(0.073), Y(angle) @ T(0.0, h, r + 0.051) @ S(0.291, 0.181, 0.323), iron)
        s.pipe(pts, 0.084, iron, 14)
    # Curved corbels below the gallery.
    section = [
        (-0.153, 0.0),
        (0.31, 0.259),
        (0.394, 0.681),
        (0.561, 1.139),
        (0.826, 1.513),
        (1.163, 1.749),
        (1.163, 2.021),
        (-0.231, 2.021),
    ]
    support = solid(section, 0.289)
    m = v([Y(j * tau / 24.0) @ T(0.0, 35.804, 3.264) @ Y(-pi / 2.0) for j in range(24)])
    s.add(support, m, granite)
    shelves = lathe(
        [
            (3.224, 35.819),
            (3.36, 35.944),
            (3.37, 36.132),
            (3.3, 36.191),
            (3.624, 37.28),
            (4.261, 37.661),
            (4.449, 37.814),
            (4.456, 38.117),
            (4.223, 38.177),
            (4.504, 38.41),
            (4.607, 38.457),
            (4.573, 38.866),
            (4.463, 38.917),
            (0.0, 38.917),
        ],
        144,
    )
    s.add(shelves, I, granite)
    for y, r, t, col in [
        (35.91, 3.391, 0.079, iron),
        (37.874, 4.457, 0.093, edge),
        (38.57, 4.571, 0.084, iron),
        (38.794, 4.541, 0.097, brass),
    ]:
        s.hoop((0.0, y, 0.0), r, t, col, n=126)


def lantern(s, angle):
    # Outer guard, enclosed lens house and roof catwalk.
    s.cyl((0.0, 39.331, 0.0), 3.327, 0.863, black, n=96)
    for y, r, t, color in (
        (39.141, 4.311, 0.047, iron),
        (39.697, 4.311, 0.049, iron),
        (40.317, 4.311, 0.071, brass),
        (43.877, 2.911, 0.071, brass),
        (39.617, 3.319, 0.093, rimred),
        (39.714, 3.331, 0.057, brass),
    ):
        s.hoop((0.0, y, 0.0), r, t, color, n=93)
    m = v([Y(j * tau / 36.0) for j in range(36)])
    s.add(drum(11, 0.0), m @ T(y=39.581, z=4.311) @ S(0.047, 1.58, 0.047), black)
    s.add(drum(15, 0.047), m @ T(y=39.047, z=4.311) @ S(0.093, 0.373, 0.093), iron)
    s.add(ball(11, 7), m @ T(y=40.37, z=4.311) @ S(0.077), brass)
    s.add(drum(9, 0.0), m[::2] @ T(y=41.72, z=2.647) @ S(0.076, 4.239, 0.076), black)
    s.add(drum(11, 0.041), m[::2] @ T(y=39.893, z=2.647) @ S(0.147, 0.367, 0.147), copper)
    for y in (40.07, 42.23, 43.676):
        s.hoop((0.0, y, 0.0), 2.659, 0.057, iron, n=72)
    dome = lathe(
        [
            (2.83, 43.713),
            (3.113, 43.912),
            (3.113, 44.047),
            (2.914, 44.081),
            (2.73, 44.491),
            (2.441, 44.911),
            (2.087, 45.297),
            (1.736, 45.647),
            (0.911, 46.093),
            (0.571, 46.269),
            (0.513, 46.611),
            (0.779, 46.677),
            (0.791, 46.773),
            (0.241, 47.139),
            (0.0, 47.177),
        ],
        118,
    )
    s.add(dome, I, rimred)
    cap = ribbon(
        [
            (0.0, 43.917, 3.127),
            (0.0, 44.113, 2.933),
            (0.0, 44.649, 2.671),
            (0.0, 45.101, 2.379),
            (0.0, 45.647, 1.746),
            (0.0, 46.149, 0.947),
            (0.0, 46.271, 0.581),
        ],
        0.041,
        8,
    )
    s.add(cap, m[::3], black)
    s.cyl((0.0, 47.841, 0.0), 0.059, 3.139, iron)
    s.cyl((0.0, 47.259, 0.0), 0.134, 0.493, copper)
    s.hoop((0.0, 46.697, 0.0), 0.797, 0.061, iron)
    s.add(ball(19, 11), T(y=49.419) @ S(0.149), mat("ee2903", 0.047, 0.236, 2.71))
    s.link((-0.571, 48.316, 0.0), (0.571, 48.316, 0.0), 0.041, iron)
    s.add(ball(57, 32), T(y=41.717) @ S(0.739, 1.617, 0.739), mat("ffbc6c", 0.0, 0.291, 26.317))
    for j in range(13):
        s.hoop((0.0, 40.377 + 0.221 * j, 0.0), 1.061, 0.079, flame, n=53)
    par = s.parent
    s.under(s.group(lambda c: T(y=41.717) @ Y(angle(c.t))))
    for k in (-1.0, 1.0):
        s.cyl(
            (0.0, 0.0, 1.483 * k),
            1.249,
            0.217,
            mat("ffdb96", 0.0, 0.391, 11.741),
            X(pi / 2.0),
            n=66,
        )
        for i in range(9):
            s.hoop((0.0, 0.0, 1.611 * k), 0.137 + i * 0.137, 0.017, brass, X(pi / 2.0), n=64)
        s.hoop((0.0, 0.0, 1.517 * k), 1.289, 0.071, black, X(pi / 2.0), n=71)
        for side in (-1.0, 1.0):
            s.link((side * 1.194, -1.774, 1.23 * k), (side * 1.194, 1.764, 1.23 * k), 0.047, brass)
    s.under(par)


# x, z, onset in seconds, peak vertical speed (m/s).
BURSTS = [
    (-19.817, 11.217, 104.672, 13.73),
    (9.71, 1.431, 105.437, 26.1),
    (-6.147, 14.971, 105.693, 13.69),
]


def light_station(s, angle):
    sea(s, 1.547, radius=1637.0, n=731)
    cliffs(s)
    plinth(s)
    tower(s)
    lantern(s, angle)
    for i, meta in enumerate(BURSTS):
        count = [16913, 28617, 15137][i]
        s.add(
            spindrift(count, 817 + i),
            I,
            mat("afcfd1", 0.0, 0.551, 0.0, 0.0, 119, i, 0.0),
            extra=meta,
        )
