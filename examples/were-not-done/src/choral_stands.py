"""One occupied seat per actor. Hands, lights and body share the same rig."""

from choral_bowl import *
from etoile_people import celebrant, palette, armature, POSES

# The handset of the leading supporter rises in row 12, section H.
HERO = v([12.369, 4.582, 54.266])
DRESS = mat("26354d", 0.017, 0.687, 0.0, 0.061, 357)
SEATING = mat("344973", 0.071, 0.547, 0.0, 0.117, 358)
MOUNTS = mat("283545", 0.511, 0.417, 0.0, 0.071, 354, 1.0)


def shoulder_width(u, r):
    a = 8.0 - np.abs(np.mod(u * 32.0, 16.0) - 8.0)
    return np.where(a < 3.0, 44.0 / 3.0, np.where(a >= 7.0, 17.0, r * pi / 8.0))


def map_seats(tier):
    # Shared vertical stairs. Sectors near a vomitory surrender one or two
    # places on either side while the exposed terraces continue around it.
    cells = []
    u = (np.arange(BLOCKS) + 0.5) / BLOCKS
    for i in range(tier.count):
        r = tier.r(i + 0.481)
        y = tier.y(i)
        lengths = shoulder_width(u, r)
        portal = 9 if tier.upper else 7
        width = 1.971 if portal <= i < portal + 6 else 0.917
        left = np.where(np.arange(BLOCKS) % 2 == 1, width, 0.917)
        right = left[::-1]
        free = lengths - left - right
        count = np.maximum(3, np.round(free / 0.647)).astype(int)
        for j, n in enumerate(count):
            angle = (j + (left[j] + (np.arange(n) + 0.5) * (free[j] / n)) / lengths[j]) / BLOCKS
            cells.append(np.c_[angle, np.full(n, r), np.full(n, y)])
    return np.vstack(cells)


def stars(u, r, y):
    # The upper ring of light is made entirely of people. Map a regular
    # 5-point star to the real heights and arclengths of each occupied row.
    idx = np.round(u * 12.0)
    # The upper rows of the near stand are hidden by the cantilever
    # at the peak of the crane shot. Seat those three stars a few rows
    # lower and narrow them to compensate for the steeper sightline.
    near = np.clip((np.cos(tau * idx / 12.0) - 0.63) / 0.231, 0.0, 1.0)
    x = (u - idx / 12.0) * 32.0 * shoulder_width(u, r) / (12.373 - 2.961 * near)
    h = (y - 21.917 + 2.071 * near) / (6.131 - 1.771 * near)
    a = np.arctan2(x, h)
    local = np.abs(np.mod(a * 5.0 / tau + 0.5, 1.0) - 0.5) * tau / 5.0
    return np.clip(
        0.573 + 3.717 * (1.0 - np.hypot(x, h) * (np.cos(local) + 3.07768 * np.sin(local))), 0.0, 1.0
    )


@lru_cache(None)
def census():
    rng = np.random.default_rng(128971)
    raw = np.vstack([map_seats(tier) for tier in STANDS])
    u, r, y = raw.T
    sites, yaw = loop(u, r, y)
    p = sites.copy()
    p[:, 0] += rng.uniform(-0.041, 0.041, len(p))
    p[:, 2] += rng.uniform(-0.091, 0.091, len(p))
    size = rng.uniform(0.867, 1.073, len(p))
    facing = yaw + rng.normal(0.0, 0.119, len(p)) - 0.071 * np.sign(p[:, 0]) * np.sign(p[:, 2])
    actors = rng.integers(0, len(POSES), len(p))
    jackets, hats = palette()
    pigments = v([DRESS]).repeat(len(p), axis=0)
    pigments[:, :3] = jackets[rng.integers(0, len(jackets), len(p))]
    pigments[:, 8] = u
    pigments[:, 9] = y / 33.0
    pigments[:, 10] = rng.random(len(p))
    pigments[:, 11] = rng.random(len(p))
    extra = np.c_[hats[rng.integers(0, len(hats), len(p))], stars(u, r, y)]
    return sites, yaw, p, facing, size, actors, pigments, extra


def prism(coords, radii, role, weights, sides=4):
    # Economical geometry for people several dozen metres from the lens.
    # Split legs, separate shoulders and elbows survive the farthest shot.
    q = v(coords)
    a = np.arange(sides) * tau / sides
    radius = v(radii)
    dx = np.cos(a)[None, :] * radius[:, 0, None]
    dz = -np.sin(a)[None, :] * radius[:, 1, None]
    points = q[:, None, :] + np.stack([dx, dx * 0.0, dz], axis=2)
    result = Shape(points, gridcols(sides, len(q), True))
    result.data[:, 6] = np.repeat(weights, sides)
    result.data[:, 7] = role
    return result


def contour(seed):
    pieces = [
        prism(
            [[0.0, 0.831, 0.0], [0.0, 1.191, -0.011], [0.0, 1.417, 0.0], [0.0, 1.551, -0.011]],
            [[0.197, 0.141], [0.213, 0.147], [0.241, 0.161], [0.071, 0.071]],
            0,
            [0.0] * 4,
            5,
        ),
        prism(
            [[0.0, 1.517, -0.017], [0.0, 1.651, -0.037], [0.0, 1.717, -0.039]],
            [[0.074, 0.071], [0.113, 0.119], [0.089, 0.099]],
            4,
            [0.0] * 3,
            4,
        ),
        prism(
            [[0.0, 1.641, -0.017], [0.0, 1.763, -0.031], [0.0, 1.824, -0.041]],
            [[0.117, 0.141], [0.109, 0.121], [0.011, 0.011]],
            1 if seed % 3 else 5,
            [0.0] * 3,
            4,
        ),
    ]
    for k, j in zip((-1, 1), POSES[seed]):
        a, b, d = armature(seed, k, j)
        q = ribbon([a, b, d], [0.113, 0.091, 0.054], 3)
        q.data[:, 6] = np.repeat([0.0, k, k], 3)
        q.data[:, 7] = 0.0
        pieces.append(q)
        pieces.append(
            prism(
                [[0.113 * k, 0.0, -0.013], [0.111 * k, 0.991, 0.011]],
                [[0.087, 0.077], [0.121, 0.103]],
                6,
                [0.0] * 2,
                3,
            )
        )
    return join(*pieces)


def holding_hand(seed):
    a, b = POSES[seed]
    if b in (1, 3):
        return 1
    if a in (1, 3):
        return -1
    return 1 if b else -1 if a else 0


def handset_pose(seed, k):
    _, elbow, wrist = armature(seed, k, POSES[seed][int(k > 0)])
    forward = unit(wrist - elbow)
    x = unit(np.cross(forward, v([0.0, 0.0, 1.0])))
    palm = T(wrist)
    palm[:3, :3] = np.column_stack([x, forward, np.cross(x, forward)])
    return palm @ Y(0.21 * k + 0.191 * sin(0.761 * seed + k))


def handset(add, seed, lod, k):
    """The small lights are seated on the back of a phone. Fingertips
    curve around both edges, the heel of the hand rests under the case."""
    pivot = handset_pose(seed, k)

    def place(mesh, role, m):
        add(mesh, role, pivot @ m, k)

    phone = T(-0.009 * k, 0.139, -0.039) @ X(-0.073)
    casing = cube(0.113 if lod >= 3 else 0.0, 1)
    place(casing, 7, phone @ S(0.079, 0.157, 0.0121))
    place(panel(1, 1), 8, phone @ T(0.0, 0.0, 0.0063) @ S(0.071, 0.147, 1.0))
    if lod >= 3:
        place(cube(0.153, 1), 9, phone @ T(0.017, 0.051, -0.0079) @ S(0.035, 0.047, 0.0047))
        for y in (0.061, 0.041):
            place(
                drum(7, 0.0),
                7,
                phone @ T(0.021, y, -0.011) @ X(pi * 0.5) @ S(0.0083, 0.003, 0.0083),
            )
    pos = (pivot @ phone @ T(0.007, 0.061, -0.0121))[:3, 3]
    place(ball(8, 5), 11, T(y=0.067) @ S(0.049, 0.073, 0.039))
    if lod >= 3:
        for i in range(4):
            h = 0.119 - 0.0201 * i
            finger = v(
                [
                    [0.023, h - 0.017, 0.004],
                    [0.043, h - 0.007, -0.009],
                    [0.046, h, -0.031],
                    [0.043, h, -0.049],
                    [0.026, h + 0.001, -0.059],
                    [0.009 + 0.004 * i, h - 0.003, -0.057],
                ]
            )
            finger[:, 0] *= k
            place(ribbon(finger, [0.016, 0.013, 0.012, 0.011, 0.011, 0.008], 5), 11, I)
        thumb = v(
            [
                [-0.023, 0.041, -0.003],
                [-0.046, 0.071, -0.011],
                [-0.057, 0.091, -0.019],
                [-0.053, 0.109, -0.029],
                [-0.041, 0.123, -0.033],
            ]
        )
        thumb[:, 0] *= k
        place(ribbon(thumb, [0.023, 0.019, 0.016, 0.014, 0.011], 6), 11, I)
    return pos


def lamp(k, tip, lod):
    # Sampling the optical spread through geometry preserves the preceding
    # row's depth and the near-field occlusion of each small source.
    scale = (0.093, 0.079, 0.047, 0.029, 0.021)[lod]
    if lod < 2:
        corners = v(
            [
                [1.0, 0.0, 0.0],
                [0.0, 1.0, 0.0],
                [-1.0, 0.0, 0.0],
                [0.0, -1.0, 0.0],
                [0.0, 0.0, 1.0],
                [0.0, 0.0, -1.0],
            ]
        )
        mesh = Shape(
            tip + corners * scale,
            [
                [0, 1, 4],
                [1, 2, 4],
                [2, 3, 4],
                [3, 0, 4],
                [1, 0, 5],
                [2, 1, 5],
                [3, 2, 5],
                [0, 3, 5],
            ],
            corners,
        )
    else:
        mesh = ball(8 if lod == 2 else 11, 5).place(T(tip) @ S(scale))
    mesh.data[:, 6] = k
    mesh.data[:, 7] = 10.0
    mesh.data[:, 8] = scale
    return mesh


@lru_cache(None)
def silhouette(seed, lod):
    from abbey_vigil import torso, armrest, helmet_hair
    from etoile_people import ROLES

    k = holding_hand(seed)
    if lod < 2:
        body = contour(seed) if lod == 0 else celebrant(seed, 0)
        if not k:
            return body
        _, elbow, wrist = armature(seed, k, POSES[seed][int(k > 0)])
        tip = wrist + unit(wrist - elbow) * 0.171
        return join(body, lamp(k, tip, lod))
    pieces = []

    def add(shape, index, m=I, arm=0.0):
        mesh = shape.place(m)
        if index == 8:
            # The display keeps its surface coordinates without disturbing
            # the signed shoulder weight in the other vertex attribute.
            mesh.data[:, 8] = mesh.data[:, 6]
            mesh.data[:, 7] = index + 0.81 * (mesh.data[:, 7] - 0.5)
        else:
            mesh.data[:, 7] = index
        mesh.data[:, 6] = arm
        pieces.append(mesh)

    def dress(role, shape, m=I, arm=0.0):
        add(shape, ROLES[role], m, arm)

    level = lod - 2
    torso(dress, level, seed)
    gaze = (
        T(0.0, 1.642, -0.033) @ Y(0.283 * sin(seed * 1.771)) @ X(0.063 + 0.071 * cos(seed * 1.239))
    )
    helmet_hair(dress, level, gaze, seed % 8)
    for side, pose in zip((-1, 1), POSES[seed]):
        if side != k:
            armrest(dress, level, seed, side, pose)
            continue
        _, _, wrist = armature(seed, k, pose)

        def jacket(role, shape, m=I, arm=0.0):
            if role == "skin":
                return
            if role == "edge":
                centre = (m @ T(shape.data[:, :3].mean(axis=0)))[:3, 3]
                if centre[1] > wrist[1] + 0.017:
                    return
            dress(role, shape, m, arm)

        armrest(jacket, level, seed, side, pose)
        tip = handset(add, seed, lod, side)
        pieces.append(lamp(k, tip, lod))
    return join(*pieces)


def frames(s, p, yaw, level):
    # Seat back and folded cushion on two separate pivots. Interior
    # upholstery is only resolved in the rows that the dolly passes.
    if not len(p):
        return
    frame = series(p, 1.0, yaw)
    detail = level > 1
    dress(s, frame, (0.0, 0.487, 0.317), (0.479, 0.473, 0.039), SEATING, 0.037 if detail else 0.0)
    if level:
        dress(
            s, frame, (0.0, 0.391, 0.227), (0.429, 0.419, 0.087), SEATING, 0.049 if detail else 0.0
        )
        dress(s, frame, (0.0, 0.169, 0.261), (0.079, 0.347, 0.127), MOUNTS)
    if detail:
        for x in (-0.237, 0.237):
            dress(s, frame, (x, 0.431, 0.223), (0.047, 0.291, 0.051), MOUNTS, 0.031)
            dress(s, frame, (x, 0.573, 0.157), (0.047, 0.037, 0.181), SEATING, 0.071)
        dress(s, frame, (0.0, 0.681, 0.341), (0.151, 0.049, 0.017), MOUNTS, 0.033)


def guests(s, sites):
    from supporters import lift

    # The hands against the near bank are full garments, each assigned
    # to one real seat. Leave the cross aisle clear for the camera.
    select = np.ones(len(sites), bool)
    cast = (
        (5.17, 12, "left", 3, 0),
        (7.13, 12, "fist", 19, 0),
        (7.01, 13, "open", 9, 1),
        (8.94, 13, "pennant", 8, 1),
        (9.58, 13, "fist", 17, 1),
        (10.86, 13, "left", 11, 0),
        (11.06, 12, "open", 7, 0),
        (16.55, 14, "fist", 11, 0),
        (18.47, 15, "open", 4, 0),
        (20.41, 15, "left", 7, 0),
        (22.32, 16, "pennant", 12, 0),
        (23.61, 16, "fist", 3, 0),
    )
    for j, (x, row, gesture, seed, level) in enumerate(cast):
        point = v([x, LOWER.y(row), LOWER.r(row + 0.481) + 17.0])
        i = np.argmin(np.sum((sites - point) ** 2, axis=1))
        select[i] = False
        m = T(sites[i]) @ Y(0.317 + 0.137 * sin(1.713 * seed)) @ S(0.937 + 0.037 * cos(seed))
        lift(s, m, gesture, seed=seed, force_hat=j % 3 != 1, female=j in (0, 5, 8), size=level)
    return select


def blocks(s, setting):
    sites, yaw, p, facing, size, actors, pigments, extra = census()
    x, _, z = p.T
    md = np.hypot(x - HERO[0], z - HERO[2])
    levels = np.zeros(len(p), dtype=int)
    visible = np.ones(len(p), dtype=bool)
    seating = np.zeros(len(p), dtype=int)
    if setting == "macro":
        visible = (z > 53.917) & (abs(x - HERO[0]) < 35.0) & (md > 0.431)
        levels[md < 14.0] = 1
        levels[md < 7.0] = 2
        seating[md < 8.0] = 1
    elif setting == "lower":
        # The tracking shot travels beside the front row of the eastern
        # stand and rises diagonally over the audience.
        dist = np.hypot(np.maximum(0.0, abs(x - 11.0) - 12.0), z - 55.4)
        levels[dist < 43.0] = 1
        levels[dist < 21.0] = 2
        levels[dist < 9.31] = 3
        levels[dist < 4.11] = 4
        seating[dist < 26.0] = 1
        seating[dist < 11.0] = 2
    elif setting == "choir":
        levels[(abs(x) < 49.0) & (z < -37.0)] = 1
        levels[(abs(x) < 27.0) & (z < -37.0) & (z > -64.0)] = 2
        seating[(abs(x) < 49.0) & (z < -37.0)] = 1
        # The crane comes within nine metres of the north terrace.
        north = np.linalg.norm(p - v([-17.317, 14.917, -55.731]), axis=1)
        levels[north < 24.0] = 2
        levels[north < 15.0] = 3
        levels[north < 10.737] = 4
        seating[north < 13.0] = 2
    elif setting == "canopy":
        visible = (z < 47.0) | (abs(x) > 46.0)
        levels[(abs(x) < 41.0) & (z < -37.0) & (z > -59.0)] = 1
    elif setting == "wide":
        visible = np.ones(len(p), dtype=bool)
    else:
        raise ValueError(setting)
    occupants = visible.copy()
    if setting in ("lower", "macro"):
        visible &= np.linalg.norm(sites - HERO, axis=1) > 0.417
    if setting == "lower":
        visible &= guests(s, sites)
        from choral_mobile import first_voice

        first_voice(s)
    for lod in np.unique(levels[visible]):
        for seed in range(len(POSES)):
            ok = visible & (levels == lod) & (actors == seed)
            if not ok.any():
                continue
            m = series(p[ok], np.c_[size[ok] * 0.933, size[ok], size[ok]], facing[ok])
            s.add(silhouette(seed, lod), m, pigments[ok], extra=extra[ok])
    # Backs above the seats remain visible over the standing crowd in a
    # high shot. Keep them out of the macro lens's close clearance.
    for lod in np.unique(seating[occupants]):
        ok = occupants & (seating == lod)
        frames(s, sites[ok], yaw[ok], lod)
    return int(visible.sum())
