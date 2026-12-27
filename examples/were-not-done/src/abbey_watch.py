"""The inspection road, BT-11 profile, and the last November before reunification.

A cylindrical stack of concrete rings carries a shallow octagonal booth. The
lamp, its glass and the shaft in the fog all follow the same pair of bearings.
"""

from abbey_detail import *
from abbey_streets import planes, winter_tree, bole, bark

limestone = mat("9b9b8e", 0.054, 0.811, 0.0, 0.114, 172)
putty = mat("b7b8ac", 0.053, 0.776, 0.0, 0.107, 172)
oldcoat = mat("777871", 0.044, 0.824, 0.0, 0.161, 172)
shadowcoat = mat("636763", 0.041, 0.846, 0.0, 0.171, 172)
iron = mat("434742", 0.467, 0.573, 0.0, 0.067, 173)
rusting = mat("513b2e", 0.533, 0.558, 0.0, 0.054, 173)
alloy = mat("979887", 0.668, 0.412, 0.0, 0.064, 173)
rubber = mat("171f21", 0.081, 0.616, 0.0, 0.143)
rime = mat("2b3c44", 0.38, 0.127, 0.0, 0.039, 166)
polecoat = mat("878880", 0.519, 0.593, 0.0, 0.261, 165)
headlamp = mat("ffefce", 0.117, 0.277, 12.31, 0.0)
arc = lit("fff9dd", 41.36)

BT = T(-25.73, 0.0, -8.71) @ Y(0.149)
YOKE = BT @ T(0.0, 12.387, 0.74)


def rotation(c):
    # The moving arc light crosses the path of the camera in the wide.
    a = sat((c.t - 44.057) / 1.127)
    return 1.27 - a * a * 1.791, 0.317 + 0.266 * sin(pi * a)


def search(c):
    theta, angle = rotation(c)
    return YOKE @ Y(theta) @ X(angle)


def lens_data(c):
    m = search(c)
    eye = (m @ T(z=0.467))[:3, 3]
    normal = m[:3, 2]
    c.aux[2] = v([*eye, 0.367])
    c.aux[3] = v([*normal, 0.0491])
    return eye, normal


def lamp(s):
    # The azimuth platform turns under the head. Pivots remain fixed to
    # either side of the U, beyond the glass so the lamp can actually tilt.
    g = s.group(lambda c: YOKE @ Y(rotation(c)[0]))
    s.under(g)
    course(
        s,
        I,
        -0.737,
        0.17,
        [
            (-0.973, 0.139),
            (-0.91, 0.129),
            (-0.87, 0.051),
            (-0.841, 0.014),
            (-0.36, 0.0),
            (-0.163, 0.0),
            (-0.15, 0.027),
            (-0.11, 0.031),
            (-0.096, 0.0),
            (0.0, 0.0),
        ],
        iron,
        18,
    )
    dress(s, I, (0.0, -0.625, 0.0), (1.046, 0.134, 0.167), iron, 0.036)
    for sign in (-1, 1):
        dress(s, I, (0.494 * sign, -0.254, 0.0), (0.083, 0.738, 0.138), alloy, 0.025)
        s.add(drum(16, 0.021), T(x=0.462 * sign) @ Z(pi * 0.5) @ S(0.118, 0.229, 0.118), iron)
        s.add(drum(8, 0.0), T(x=0.574 * sign) @ Z(pi * 0.5) @ S(0.047, 0.06, 0.047), rusting)
    s.under(s.group(lambda c: X(rotation(c)[1])))
    tube = X(pi * 0.5)
    course(
        s,
        tube,
        0.0,
        0.373,
        [
            (-0.49, -0.277),
            (-0.441, -0.143),
            (-0.321, -0.079),
            (-0.229, -0.031),
            (-0.139, 0.0),
            (0.321, 0.0),
            (0.331, 0.018),
            (0.424, 0.028),
            (0.452, 0.021),
            (0.452, -0.03),
            (0.399, -0.057),
        ],
        iron,
        32,
    )
    for z in (-0.122, -0.083, 0.277, 0.39):
        roll(s, T(z=z), 0.378 if z != 0.39 else 0.404, 0.012, alloy)
    mounts = radial(12) @ T(0.0, 0.411, 0.394)
    dress(s, mounts, (0.0, 0.0, 0.0), (0.036, 0.054, 0.157), rusting, 0.04)
    disc(s, T(z=0.448), 0.336, 0.013, headlamp, 36)
    s.add(ball(36, 12), T(z=0.451) @ S(0.202, 0.202, 0.037), arc)
    s.add(
        ribbon(
            [
                (0.0, -0.13, -0.27),
                (-0.08, -0.234, -0.483),
                (-0.139, -0.421, -0.621),
                (-0.213, -0.633, -0.511),
                (-0.251, -0.693, -0.116),
            ],
            0.026,
            7,
        ),
        I,
        rubber,
    )
    s.under(0)


def watch(s):
    # Fine black gaps in the joints and a slightly proud edge on the rings.
    levels = v([BT @ T(y=i * 0.737) for i in range(11)])
    for i, paint in enumerate((oldcoat, limestone, limestone, putty)):
        course(
            s,
            levels[i::4],
            0.0,
            0.84,
            [
                (0.003, -0.017),
                (0.016, 0.0),
                (0.043, 0.007),
                (0.097, 0.0),
                (0.682, -0.004),
                (0.724, -0.017),
                (0.734, -0.041),
            ],
            paint,
            48,
        )
    s.add(drum(42, 0.0), BT @ T(y=4.05) @ S(0.813, 8.137, 0.813), shadowcoat)
    course(
        s,
        BT,
        8.08,
        0.896,
        [
            (-0.217, -0.048),
            (-0.147, 0.0),
            (-0.064, 0.0),
            (-0.049, 0.239),
            (0.019, 0.267),
            (0.133, 0.269),
            (0.17, 0.317),
            (0.179, 0.317),
            (0.179, 0.621),
            (0.213, 0.647),
            (0.319, 0.647),
        ],
        shadowcoat,
        48,
    )
    # A canted wall carried between the posts. The glazed top band of each
    # facet is framed in rubber. Smaller openings sit at elbow level.
    faces = place(BT, around(8))
    low = faces @ T(0.0, 8.361, 1.323) @ X(0.079)
    dress(s, low, (0.0, 0.581, 0.0), (1.227, 1.177, 0.209), limestone, 0.01)
    dress(s, low, (0.0, 0.068, 0.107), (1.252, 0.103, 0.071), oldcoat, 0.017)
    dress(s, low, (0.0, 0.471, 0.124), (0.34, 0.634, 0.061), oldcoat, 0.021)
    dress(s, low, (0.0, 0.485, 0.163), (0.282, 0.553, 0.027), iron, 0.011)
    dress(s, low, (0.0, 0.489, 0.182), (0.224, 0.493, 0.024), whisper)
    dress(s, low, (0.0, 0.216, 0.186), (0.311, 0.054, 0.113), alloy)
    dress(s, low, (0.0, 1.137, 0.103), (1.264, 0.079, 0.114), putty, 0.021)
    high = faces @ T(0.0, 9.528, 1.454) @ X(0.129)
    dress(s, high, (0.0, 0.519, -0.086), (1.387, 1.071, 0.165), shadowcoat, 0.016)
    dress(s, high, (0.0, 0.506, 0.031), (1.119, 0.934, 0.094), iron, 0.021)
    dress(s, high, (0.0, 0.512, 0.077), (1.048, 0.862, 0.037), rubber, 0.01)
    dress(s, high, (0.0, 0.512, 0.097), (0.992, 0.81, 0.02), rime)
    dress(s, high, (0.0, 0.081, 0.119), (1.146, 0.047, 0.142), alloy, 0.024)
    trim = place(high, [T(x=-0.511), T(x=0.511)])
    dress(s, trim, (0.0, 0.546, 0.116), (0.032, 0.881, 0.037), alloy)
    posts = place(BT, around(8, 0.5))
    rods(s, posts, (0.0, 8.331, 1.462), (0.0, 10.638, 1.756), 0.124, putty, 8)
    dress(
        s,
        posts @ T(0.0, 9.495, 1.622) @ X(0.118),
        (0.0, 0.0, 0.0),
        (0.113, 2.14, 0.294),
        oldcoat,
        0.02,
    )
    dress(s, faces, (0.0, 10.574, 1.547), (1.342, 0.15, 0.227), putty, 0.01)
    octagon = BT @ Y(pi * 0.125)
    s.add(drum(8, 0.016), octagon @ T(y=10.667) @ S(1.914, 0.087, 1.914), iron)
    s.add(drum(8, 0.018), octagon @ T(y=10.737) @ S(1.844, 0.097, 1.844), oldcoat)
    dress(s, faces, (0.0, 10.749, 1.73), (1.446, 0.134, 0.083), alloy, 0.025)
    # The ladder hatch, conduit and aerial break the silhouette asymmetrically.
    dress(s, BT, (0.0, 10.794, -0.578), (0.921, 0.103, 0.89), iron, 0.033)
    for y in (11.207, 11.646):
        rods(s, faces, (-0.654, y, 1.55), (0.654, y, 1.55), 0.017, iron, 7)
    rods(s, posts, (0.0, 10.732, 1.677), (0.0, 11.736, 1.677), 0.028, iron)
    rods(s, posts, (0.0, 10.736, 1.384), (0.0, 11.16, 1.677), 0.017, alloy)
    mast = BT @ T(-1.046, 10.674, -0.811)
    rods(s, mast, (0.0, 0.0, 0.0), (0.0, 1.161, 0.0), 0.049, iron)
    rods(s, mast, (0.0, 1.136, 0.0), (0.0, 2.653, 0.0), 0.019, iron)
    rods(s, mast, (-0.293, 2.217, 0.0), (0.296, 2.217, 0.0), 0.011, alloy)
    s.add(ball(9, 4), mast @ T(y=2.671) @ S(0.053, 0.081, 0.053), lit("ff3519", 4.72))
    uprights = BT @ Y(0.696)
    s.add(
        ribbon(
            [
                (0.0, 0.0, 0.864),
                (0.0, 7.931, 0.864),
                (0.0, 8.117, 1.351),
                (0.0, 8.279, 1.624),
                (0.0, 10.573, 1.851),
            ],
            0.032,
            8,
        ),
        uprights,
        rubber,
    )
    s.add(wheel(0.976, 24), BT @ T(y=7.117) @ S(0.896, 0.093, 0.896), iron)
    dress(s, uprights, (0.0, 6.553, 0.924), (0.36, 0.524, 0.201), iron, 0.026)
    lamp(s)


def sodium(s):
    # Galvanised swan-necks and the distinctive low, pressed-metal heads.
    # An opening in the spacing keeps the gate and the guard cabin clear.
    mast = v(
        [T(x, 0.0, -3.47) for x in (-130, -113, -96, -79, -62, -45, 33, 50, 67, 84, 101, 118, 135)]
    )
    course(
        s,
        mast,
        0.0,
        0.08,
        [
            (0.0, 0.131),
            (0.14, 0.131),
            (0.18, 0.033),
            (1.15, 0.033),
            (1.29, 0.018),
            (5.66, 0.0),
            (6.162, -0.021),
            (6.377, -0.021),
        ],
        polecoat,
        12,
    )
    s.add(
        ribbon(
            [
                (0.0, 6.34, 0.0),
                (0.0, 6.61, 0.0),
                (0.0, 6.764, 0.029),
                (0.0, 6.872, 0.126),
                (0.0, 6.941, 0.284),
                (0.0, 7.292, 1.493),
            ],
            0.044,
            9,
        ),
        mast,
        polecoat,
    )
    dress(s, mast, (0.0, 1.241, 0.131), (0.174, 0.43, 0.134), iron, 0.084)
    head = mast @ T(0.0, 7.293, 1.663) @ X(-0.184)
    s.add(ball(16, 7), head @ S(0.311, 0.132, 0.556), iron)
    s.add(ball(16, 8), head @ T(y=-0.073) @ S(0.269, 0.075, 0.46), lit("ffe5b6", 8.14))
    # Pot-style street fittings on the western path. They recede along the
    # edge of the frame on the rail move, picking out leafless silhouettes.
    lamp = v([T(-42.0 - 17.5 * i, 0.0, 7.19) @ Y(-pi * 0.219) for i in range(7)])
    course(
        s,
        lamp,
        0.0,
        0.123,
        [
            (0.0, 0.08),
            (0.24, 0.08),
            (0.296, 0.046),
            (0.717, 0.037),
            (3.102, 0.017),
            (3.219, 0.0),
            (5.537, -0.021),
            (5.631, 0.016),
            (5.645, 0.021),
        ],
        polecoat,
        12,
        9,
        0.044,
    )
    s.add(ball(14, 6), lamp @ T(y=5.667) @ S(0.146, 0.166, 0.146), iron)
    bracket = place(lamp, around(3))
    rods(s, bracket, (0.0, 5.64, 0.083), (0.0, 6.014, 0.226), 0.027, iron)
    rods(s, bracket, (0.0, 6.014, 0.226), (0.0, 6.883, 0.334), 0.024, iron)
    course(s, lamp, 0.0, 0.364, [(6.047, -0.117), (6.814, -0.029)], lit("ffbc6c", 4.76), 12)
    course(
        s,
        lamp,
        0.0,
        0.34,
        [
            (6.769, -0.094),
            (6.767, 0.117),
            (6.826, 0.117),
            (6.944, -0.053),
            (7.013, -0.273),
            (7.13, -0.314),
        ],
        iron,
        15,
    )
    s.add(ball(10, 6), lamp @ T(y=7.111) @ S(0.067, 0.104, 0.067), alloy)


def surface_street(s):
    # The road and the slabs are at different levels. The footprint of the
    # simulated wall remains at zero, clear of the stones beside the drain.
    ground(s, 4800.0, mat("46443f", 0.114, 0.617, 0.0, 0.164, 176))
    rng = np.random.default_rng(13912)
    x = np.arange(-167.5, 91.5, 1.12)
    curb = series(np.c_[x, np.tile(0.036, len(x)), np.tile(6.11, len(x))])
    dress(s, curb, (0.0, 0.0, 0.0), (1.106, 0.198, 0.32), oldcoat, 0.041)
    dress(
        s,
        I,
        (-38.0, 0.012, 8.52),
        (259.0, 0.236, 4.542),
        mat("5f5951", 0.119, 0.42, 0.0, 0.07, 176, 1.0),
    )
    plate = v([T(x, 0.136, 6.671) for x in (-87.12, -61.0, -15.31, 18.0, 46.123)])
    dress(s, plate, (0.0, 0.0, 0.0), (0.561, 0.051, 0.591), iron, 0.029)
    slots = place(plate, [T(x=0.047 * i) for i in range(-5, 6)])
    dress(s, slots, (0.0, 0.026, 0.0), (0.027, 0.011, 0.461), rubber)
    # Irregular remnants at the foot of the wall and scattered road grit.
    # Large clasts are angular little fractured rocks with one level side.
    for i in range(4):
        n = 527 - i * 83
        x = rng.uniform(-68.0, 14.0, n)
        z = 0.122 + np.square(rng.random(n)) * (0.916 if i != 0 else 4.231)
        h = rng.uniform(0.012, 0.036 + i * 0.012, n)
        pos = np.c_[x, 0.337 * h, z]
        frame = series(pos, np.c_[h * 1.466, h * 0.82, h * 0.94], rng.uniform(0.0, tau, n))
        fragment = ball(5 + (i % 2), 3).place(I)
        fragment.data[:, :3] += rng.normal(size=fragment.data[:, :3].shape) * 0.147
        fragment.data[:, 3:6] = normals(fragment.data[:, :3], fragment.indices)
        paint = mat("726f64", 0.021, 0.74, 0.0, 0.33, 172)
        s.add(fragment, frame, paint if i % 2 else shadowcoat)
    # Low western barriers avoid the axis of the historic opening.
    row = v([T(x, 0.0, 6.243) for x in np.arange(-132.0, -28.0, 2.1)])
    course(
        s,
        row,
        0.0,
        0.077,
        [
            (0.0, 0.05),
            (0.121, 0.05),
            (0.172, 0.017),
            (0.793, 0.007),
            (0.838, 0.026),
            (0.874, 0.026),
            (0.931, -0.013),
            (0.951, -0.036),
        ],
        iron,
        10,
    )
    path = np.linspace(0.0, 1.0, 19)
    q = np.c_[2.1 * path, 0.773 - 0.233 * np.sin(pi * path), np.sin(pi * path) * 0.027]
    s.add(ribbon(q, 0.019, 5), row[:-1], rusting)


def groves(s):
    # Tiergarten to the west. A natural stagger on this side contrasts
    # with the regular spacing of Unter den Linden behind the gate.
    rng = np.random.default_rng(6117)
    planes(s, [(x, 8.74) for x in np.arange(-137.0, -27.0, 10.33)], 137)
    n = 48
    forest = series(
        np.c_[rng.uniform(-174.0, -37.0, n), np.zeros(n), rng.uniform(13.0, 43.0, n)],
        rng.uniform(0.98, 1.611, n),
        rng.uniform(-pi, pi, n),
    )
    for j in range(4):
        s.add(winter_tree(j + 512), forest[j::4], bole if j % 2 else bark)
    planes(s, [(24.0 * k, z) for k in (-1, 1) for z in np.arange(-339.0, -121.0, 11.1)], 847)
    planes(
        s,
        [(k * x, z) for z in (-63.0, -49.0) for k in (-1, 1) for x in (45.68, 54.1, 62.76, 73.46)],
        192,
    )


def television(s):
    # The needle is offset north of the gate. Red pin-lights at the upper
    # platforms survive the fog when the rest of the shaft is barely visible.
    base = T(-427.0, 0.0, -2240.0)
    course(
        s,
        base,
        0.0,
        1.0,
        [
            (0.0, 13.93),
            (26.0, 9.117),
            (158.7, 5.013),
            (184.0, 4.849),
            (191.0, 4.846),
            (197.0, 7.14),
            (226.0, 7.14),
            (233.0, 4.07),
            (243.0, 4.07),
        ],
        limestone,
        28,
    )
    s.add(ball(36, 21), base @ T(y=207.11) @ S(16.34), silver)
    for y, h, r, paint in [
        (204.0, 1.02, 16.79, iron),
        (205.93, 2.77, 16.731, rime),
        (207.66, 0.431, 16.88, polecoat),
        (209.62, 2.17, 16.43, rime),
        (211.114, 1.08, 16.21, iron),
        (234.27, 1.52, 5.319, alloy),
        (238.17, 0.731, 6.1, alloy),
    ]:
        s.add(drum(24, 0.0), base @ T(y=y) @ S(r, h, r), paint)
    for i in range(17):
        r = 2.614 - 1.947 * i / 17.0
        s.add(
            drum(9, 0.0),
            base @ T(y=246.71 + 7.349 * i) @ S(r, 7.36, r),
            rusting if i % 2 else putty,
        )
    for y in (237.0, 279.0, 366.0):
        s.add(ball(6, 4), base @ T(y=y) @ S(1.717), lit("ff351b", 8.16))


def flats(s, m, columns, floors, style, seed):
    # Slab and spandrel construction, recessed two-light windows and stacks
    # of covered balconies. Penthouse plant and flues vary by roof section.
    rng = np.random.default_rng(seed)
    module = 3.33 if style else 3.81
    height = 3.207
    w, d, h = columns * module, 13.416, floors * height + 1.285
    dress(s, m, (0.0, h * 0.5, 0.0), (w, h, d), oldcoat if style else shadowcoat)
    dress(s, m, (0.0, h - 0.19, 0.0), (w + 0.184, 0.411, d + 0.31), limestone)
    dress(s, m, (0.0, h + 0.191, 0.0), (w + 0.347, 0.341, d + 0.397), iron)
    rows = place(m, [T(y=i * height + 2.189) for i in range(floors)])
    x = (np.arange(columns) - (columns - 1) * 0.5) * module
    face = place(m, [T(z=d * 0.5), Y(pi) @ T(z=d * 0.5)])
    frames = place(face, [T(xp, j * height + 2.189, 0.0) for xp in x for j in range(floors)])
    dress(
        s,
        frames,
        (0.0, 0.0, 0.074),
        (module - 0.081, height - 0.083, 0.121),
        limestone if style else oldcoat,
    )
    dress(s, frames, (0.0, 0.041, 0.162), (module * 0.762, 1.813, 0.094), iron)
    dress(s, frames, (0.0, 0.069, 0.226), (module * 0.713, 1.736, 0.066), rime)
    dress(s, frames, (-module * 0.117, 0.069, 0.279), (0.099, 1.782, 0.073), putty)
    dress(s, rows, (0.0, -1.337, 0.0), (w + 0.223, 0.071, d + 0.061), shadowcoat)
    choice = rng.random(len(frames))
    warm = frames[choice > 0.726]
    if len(warm):
        tone = np.tile(v(lit("ffc977", 1.387)), (len(warm), 1))
        tone[:, 5] *= rng.uniform(0.081, 1.921, len(warm))
        tone[:, 2] *= rng.uniform(0.55, 1.416, len(warm))
        s.add(cube(0), warm @ T(0.461, 0.071, 0.272) @ S(module * 0.441, 1.652, 0.027), tone)
    balcony = place(face, [T(xp, 0.0, 0.0) for xp in x[2::4]])
    if style and len(balcony):
        dress(s, balcony, (-module * 0.456, h * 0.5, 0.771), (0.203, h, 1.567), limestone)
        flanks = place(balcony, [T(0.0, 1.033 + j * height, 0.0) for j in range(floors)])
        dress(s, flanks, (0.0, 0.0, 0.779), (module * 0.951, 0.197, 1.57), putty)
        dress(s, flanks, (0.0, 0.65, 1.513), (module * 0.947, 1.137, 0.079), oldcoat)
        dress(s, flanks, (0.0, 1.271, 1.513), (module * 0.987, 0.089, 0.133), alloy)
    plants = place(m, [T(xp, h, 0.0) for xp in x[2::6]])
    dress(s, plants, (0.0, 0.81, 0.0), (5.117, 1.87, 7.242), shadowcoat)
    dress(s, plants, (0.0, 1.872, 0.0), (5.521, 0.249, 7.319), oldcoat)
    vents = place(m, [T(xp, h, rng.uniform(-4.0, 4.0)) for xp in x[1::4]])
    dress(s, vents, (0.0, 1.628, 0.0), (1.19, 3.319, 0.867), oldcoat)
    dress(s, vents, (0.0, 3.371, 0.0), (1.366, 0.197, 1.096), iron)
    rods(s, plants, (1.26, 0.0, 2.3), (1.26, 6.514, 2.3), 0.041, iron)
    rods(s, plants, (0.271, 6.016, 2.3), (2.01, 6.016, 2.3), 0.044, iron)


def east_side(s):
    # Keep the space immediately behind the columns empty. Dense infill on
    # the flanks of Pariser Platz belongs to the later rebuilding programme.
    flats(
        s,
        v(
            [
                T(x, 0.0, -128.0) @ Y(a)
                for x, a in [(-93.0, -0.034), (123.0, -0.161), (-174.0, 0.071)]
            ]
        ),
        17,
        7,
        1,
        1128,
    )
    flats(
        s,
        v(
            [
                T(-185.0, 0.0, 13.0) @ Y(1.63),
                T(-193.0, 0.0, -61.0) @ Y(1.27),
                T(161.0, 0.0, -42.0) @ Y(-1.69),
            ]
        ),
        14,
        10,
        0,
        131,
    )
    flats(
        s,
        v([T(x, 0.0, -219.0) @ Y(sign * pi * 0.5) for x, sign in [(-54.0, 1), (54.0, -1)]]),
        19,
        6,
        0,
        769,
    )
    television(s)
    groves(s)
    sodium(s)
    watch(s)
    surface_street(s)
