"""The people of Place Charles de Gaulle.

Each spectator has an independent tempo and shoulder motion. Handheld
phones are part of the same deforming arm mesh, not a sprinkle of lights.
A far, medium and close version retain each person's choice of gesture.
"""

from form import *
from etoile_boulevard import SQ, SIDEWALK, PAVE, RING, rays
from etoile_colours import positions, hand_flags
from abbey_vigil import walker, armature, lofted, POSES, COATS, WOOL, SKIN, HAIR, SEATS
from supporters import lift

CAPS = WOOL + ("1f3667", "243f7f", "203e71", "cb994f", "c4b8a4", "424340", "4d637d")
JACKETS = COATS + ("1f3a5e", "172148", "244b85", "a49f91", "4e6081", "884821", "183979", "25386e")
ROLES = {"coat": 0, "hat": 1, "scarf": 2, "edge": 3, "skin": 4, "hair": 5, "jeans": 6}


def far_outline(seed):
    # A reduced silhouette for the aerial camera. There are openings between
    # the sleeves and the coat, necks under the hats, and a separate stance.
    pieces = []

    def add(shape, index, limb=0.0):
        q = shape.place(I)
        q.data[:, 6] = limb
        q.data[:, 7] = index
        pieces.append(q)

    h = 0.717 if seed % 3 == 0 else 0.913
    add(
        lofted(
            [
                (h, 0.183, 0.139, 0.0),
                (1.193, 0.214, 0.153, 0.0),
                (1.406, 0.24, 0.14, 0.0),
                (1.491, 0.149, 0.106, 0.0),
                (1.547, 0.084, 0.063, -0.011),
            ],
            6,
        ),
        0,
    )
    add(
        lofted(
            [
                (1.503, 0.07, 0.07, -0.017),
                (1.618, 0.103, 0.119, -0.031),
                (1.727, 0.099, 0.111, -0.037),
                (1.789, 0.021, 0.037, -0.047),
            ],
            5,
        ),
        4,
    )
    add(
        lofted(
            [
                (1.643, 0.111, 0.121, -0.011),
                (1.757, 0.107, 0.116, -0.024),
                (1.806, 0.017, 0.024, -0.027),
            ],
            6,
        ),
        1 if seed % 3 else 5,
    )
    for k, j in zip((-1, 1), POSES[seed % len(POSES)]):
        a, b, d = armature(seed, k, j)
        f = unit(d - b)
        sleeve = ribbon([a, mix(a, b, 0.273), b, d], [0.099, 0.111, 0.091, 0.063], 4)
        add(sleeve, 0, np.repeat(v([0.0, 0.73, 1.0, 1.0]) * k, 4))
        add(ribbon([d - f * 0.019, d + f * 0.073, d + f * 0.131], [0.049, 0.057, 0.027], 4), 4, k)
        shift = 0.071 * sin(seed * 0.911 + k)
        add(
            ribbon(
                [(0.097 * k, 0.966, 0.0), (0.103 * k, 0.516, -0.011), (0.13 * k, 0.053, shift)],
                [0.109, 0.089, 0.073],
                4,
            ),
            6,
        )
    return pieces


def smartphone(seed, lod):
    # A held handset's screen faces the owner. Its torch points in the
    # opposite direction, so the two sides are distinct in the air.
    if seed % 5 not in (0, 2):
        return []
    poses = POSES[seed % len(POSES)]
    k = 1 if poses[1] else -1
    kind = poses[int(k > 0)]
    if not kind:
        return []
    _, elbow, wrist = armature(seed, k, kind)
    grip = wrist + unit(wrist - elbow) * 0.112
    m = T(grip) @ Z(-0.071 * k) @ X(-0.307)
    parts = []

    def add(shape, index):
        shape.data[:, 6] = k
        shape.data[:, 7] = index
        parts.append(shape)

    add(
        cube(0.061 if lod >= 2 else 0.0, 1).place(
            m @ T(0.0, 0.049, -0.011) @ S(0.081, 0.151, 0.017)
        ),
        7,
    )
    add(panel(1, 1).place(m @ T(0.0, 0.051, -0.0017) @ S(0.073, 0.133, 1.0)), 8)
    if lod:
        add(panel(1, 1).place(m @ Y(pi) @ T(0.016, 0.099, 0.024) @ S(0.029, 0.031, 1.0)), 9)
    return parts


@lru_cache(None)
def celebrant(seed, lod):
    if lod == 0:
        parts = far_outline(seed)
    else:
        parts = []
        for role, model in walker(lod - 1, seed).items():
            mesh = model.place(I)
            mesh.data[:, 7] = ROLES[role]
            parts.append(mesh)
    parts.extend(smartphone(seed, lod))
    return join(*parts)


@lru_cache(None)
def palette():
    def rgb(values):
        return v([mat(x)[:3] for x in values])

    return rgb(JACKETS), rgb(CAPS)


def people(s, frames, lods, seeds, phases, spirits, colours):
    if not len(frames):
        return
    coats, hats = palette()
    a = v([mat("313237", 0.017, 0.687, 0.0, 0.093, 280)])
    pigments = np.repeat(a, len(frames), axis=0)
    pigments[:, :3] = coats[colours[:, 0]]
    pigments[:, 8] = phases
    pigments[:, 9] = colours[:, 2] * 0.001
    pigments[:, 10] = colours[:, 3] * 0.001
    pigments[:, 11] = lods
    detail = np.c_[hats[colours[:, 1]], spirits]
    for lod in np.unique(lods):
        for seed in range(len(POSES)):
            chosen = (seeds == seed) & (lods == lod)
            if chosen.any():
                s.add(
                    celebrant(seed, int(lod)),
                    frames[chosen],
                    pigments[chosen],
                    extra=detail[chosen],
                )


def free_star(points, pad=0.61):
    # Same world transform as in the direct pass. Reserve the entire
    # silhouette plus a clear strip for the edge of the projection.
    x, z = points[:, 0], points[:, 2]
    theta = np.round(np.arctan2(x, z) * 12.0 / tau) * tau / 12.0
    dx = x - RING * np.sin(theta)
    dz = RING * np.cos(theta) - z
    angle = np.arctan2(dx, dz)
    local = np.abs(np.mod(angle * 5.0 / tau + 0.5, 1.0) - 0.5) * tau / 5.0
    return np.hypot(dx, dz) * (np.cos(local) + 3.07768 * np.sin(local)) > 10.911 + pad * 3.236


@lru_cache(None)
def plaza():
    rng = np.random.default_rng(283681)

    # A staggered grid with individual displacements keeps family groups
    # close and leaves several access aisles around the security perimeter.
    def stagger(x0, x1, z0, z1):
        x, z = np.meshgrid(np.arange(x0, x1, 0.706), np.arange(z0, z1, 0.787))
        x[::2] += 0.343
        xx = x + rng.uniform(-0.119, 0.119, x.shape)
        zz = z + rng.uniform(-0.141, 0.141, z.shape)
        return xx.ravel(), zz.ravel()

    x, z = stagger(-81.0, 81.0, -81.0, 81.0)
    angle = np.arctan2(x, z)
    r = np.hypot(x, z)
    p = np.c_[x, x * 0.0 + PAVE, z]
    aisle = np.abs(np.sin(6.0 * (angle - 0.137))) * r / 6.0
    cluster = (
        0.81 + 0.09 * np.cos(1.173 * x + 2.617 * np.sin(z)) + 0.08 * np.cos(z * 0.413 + x * 0.169)
    )
    region = (r > 47.941) & (r < 80.613)
    use = rng.random(len(r))
    keep = region & free_star(p) & (aisle > 1.17) & (use < cluster)
    # Individual supporters and the projections together form the stars.
    # An unoccupied border helps the five points remain legible as the
    # camera goes from an oblique angle to a near-vertical view.
    star_group = region & (~free_star(p, -0.037)) & (use < 0.917)
    blocks = [p[keep], p[star_group]]
    for i, road in enumerate(rays()):
        x, z = stagger(-road.wide + 0.573, road.wide - 0.53, 81.691, 120.731)
        q = np.c_[x, x * 0.0 + PAVE - 0.003, z]
        frame = road.frame()
        q = q @ frame[:3, :3].T + frame[:3, 3]
        fill = 0.871 if i == 0 else 0.716 if i in (3, 6, 9) else 0.549
        keep = rng.random(len(q)) < fill
        keep &= (z < 117.13) & (abs(z - 103.17) > 1.131)
        if i == 0:
            keep &= ~((abs(q[:, 0]) < 4.131) & (q[:, 2] > 81.571) & (q[:, 2] < 94.451))
            keep &= (x > -0.827 * road.wide) & (x < 0.827 * road.wide)
        else:
            keep &= abs(x) > 0.863
        blocks.append(q[keep])
    p = np.vstack(blocks)
    # Remove any place occupied by a flagstaff or freestanding base.
    keep = np.ones(len(p), bool)
    for mf, *_ in positions():
        keep &= np.linalg.norm(p - mf[:3, 3], axis=1) > 0.766
    p = p[keep]
    x, y, z = p.T
    pointing = np.arctan2(x, z)
    yaw = pointing + rng.uniform(-0.433, 0.433, len(p))
    sz = rng.uniform(0.867, 1.077, len(p))
    seeds = rng.integers(len(POSES), size=len(p))
    palette0 = palette()
    colours = rng.integers(0, [len(palette0[0]), len(palette0[1]), 1000, 1000], size=(len(p), 4))
    phases = rng.uniform(-pi, pi, len(p))
    spirits = rng.uniform(0.337, 1.117, len(p))
    marked = (rng.random(len(p)) < 0.0097) & (abs(x) > 3.317) & (z < 109.11) & free_star(p, 1.07)
    return p, yaw, sz, seeds, colours, phases, spirits, marked


def crowds(s, mode):
    p, yaw, sz, seeds, colours, phases, spirits, marked = plaza()
    x, y, z = p.T
    select = np.ones(len(p), bool)
    if mode == "arch":
        select &= (z < -0.5) & (abs(x) < 49.0)
    elif mode == "people":
        select &= (z < 90.0) & (abs(x) < 69.0)
        select &= (z > 13.0) | (abs(x) < 41.0)
    elif mode == "avenue":
        select &= (z < 114.0) & (z > -81.0)
    depth = np.hypot(x, z - 86.371)
    lods = np.zeros(len(p), int)
    if mode == "people":
        lods[depth < 29.0] = 1
        lods[depth < 13.0] = 2
        lods[depth < 6.531] = 3
    elif mode == "avenue":
        near = np.hypot(x, z - 104.0)
        lods[(near < 21.0) | ((abs(x + 11.0) < 14.0) & (abs(z - 48.0) < 13.0))] = 1
        lods[(near < 9.0) | ((abs(x + 11.0) < 11.0) & (abs(z - 48.0) < 7.0))] = 2
    body = select & (~marked)
    v0 = series(p[body], sz[body], yaw[body])
    people(s, v0, lods[body], seeds[body], phases[body], spirits[body], colours[body])
    near = select & marked
    hand_flags(s, p[near], sz[near], yaw[near], 112 if mode == "people" else 207)
    if mode != "arch":
        first_row(s, mode)
    return int(select.sum())


def terrace_guests(s, level):
    # Access to the observation deck remains clear along the stair axes.
    rng = np.random.default_rng(1834)
    pos = []
    for k in (-1, 1):
        for x in np.arange(-19.217, 19.817, 0.941):
            if rng.random() > 0.617 or 8.19 < abs(x) < 13.377:
                continue
            pos.append([x, 48.856, k * rng.uniform(8.813, 9.331)])
        for z in np.arange(-8.317, 8.49, 0.941):
            if rng.random() > 0.551:
                continue
            pos.append([k * rng.uniform(19.52, 20.511), 48.861, z])
    p = v(pos)
    angle = np.arctan2(p[:, 0], p[:, 2]) + pi + rng.uniform(-0.713, 0.713, len(p))
    frames = series(p, rng.uniform(0.849, 1.097, len(p)), angle)
    palette0 = palette()
    colours = rng.integers(0, [len(palette0[0]), len(palette0[1]), 1000, 1000], size=(len(p), 4))
    people(
        s,
        frames,
        np.full(len(p), 0),
        rng.integers(0, len(POSES), size=len(p)),
        rng.uniform(-pi, pi, len(p)),
        rng.uniform(0.181, 0.47, len(p)),
        colours,
    )


def first_row(s, mode):
    # Head height, bearing and garment seed are independent across this row.
    # The lane directly behind them is kept open for the two tracking shots.
    rng = np.random.default_rng(19173)
    for i, (x, z, pose, seed, h, hat) in enumerate(
        (
            (-3.612, 85.116, "fist", 11, 0.939, True),
            (-2.659, 85.411, "left", 17, 1.051, False),
            (-1.677, 85.147, "pennant", 8, 0.984, True),
            (-0.661, 84.917, "open", 5, 0.941, False),
            (0.443, 85.143, "fist", 14, 1.014, True),
            (1.514, 85.177, "left", 11, 0.947, False),
            (2.641, 85.397, "pennant", 12, 1.031, True),
            (3.511, 84.957, "open", 3, 0.971, True),
        )
    ):
        size = 1 if mode == "people" and 2 <= i <= 5 else 0
        start = len(s.items)
        lift(
            s,
            T(x, PAVE - 0.003, z) @ Y(0.079 * x + 0.117 * sin(seed)) @ S(h),
            pose,
            seed=seed,
            force_hat=hat,
            female=i in (3, 5, 7),
            lead=False,
            size=size,
        )
        for j in range(start, len(s.items)):
            body, m, paint, g, extra = s.items[j]
            if paint[7] == 7:
                tone = v(paint).copy()
                if i == 6:
                    tone[8] = 3.0
                s.items[j] = (body, m, tone, g, (0.0, 0.0, 0.0, 277.0))
    # A second and third row prevent a uniform empty gap under the hands.
    positions = []
    for z in (82.133, 82.971, 83.811):
        for j in range(-5, 6):
            positions.append(
                [
                    j * 0.746 + rng.uniform(-0.103, 0.103),
                    PAVE - 0.003,
                    z + rng.uniform(-0.091, 0.091),
                ]
            )
    n = len(positions)
    sets = palette()
    colours = rng.integers(0, [len(sets[0]), len(sets[1]), 1000, 1000], size=(n, 4))
    style = rng.integers(len(POSES), size=n)
    frames = series(v(positions), rng.uniform(0.883, 0.993, n), rng.uniform(-0.227, 0.319, n))
    lods = 3 if mode == "people" else 1
    people(
        s,
        frames,
        np.full(n, lods),
        style,
        rng.uniform(-pi, pi, n),
        rng.uniform(0.45, 0.983, n),
        colours,
    )
