"""A river port built around common hearths on the first morning.

Set out courts, then reserve space for each roof, door and oven. The same
coordinates light soil, steps, plaster and reeds. The settlement rides the
turning banks in crest, so all placement and lighting are in floodplain units.
"""

from functools import lru_cache
from math import atan2, cos, sin, tau

import numpy as np
from monument.geometry import cube, drum, join, lathe, mat, surface
from monument.space import S, T, X, Y, series, v
from scipy.spatial import cKDTree

from history_craft import ebony, plaster, taper, timber, tint, wood


@lru_cache(maxsize=3)
def courts(seed, river, width, terrain):
    """Poisson rejection in plan. A court keeps its river-facing side open."""
    rng = np.random.default_rng(seed)
    homes, fires, reserved = [], [], []

    def clear(x, z, radius):
        if z > -12.45 or z < -61.7 or abs(x - river(z)) < width(z) + 1.36 + radius:
            return False
        # Landings, the west stair of the temple and east rampart.
        if (x > 18 and -24 < z < -12) or (x > 19 and -34 < z < -23):
            return False
        if abs(z + 30.331) < 1.11 + radius and abs(x - river(z)) < 8.3:
            return False
        return all((x - a) ** 2 + (z - b) ** 2 > (radius + r) ** 2 for a, b, r in reserved)

    for i in range(195):
        side = 1 if i % 2 else -1
        z = rng.uniform(-59.2, -13.1)
        x = river(z) + side * (width(z) + rng.uniform(2.37, 24.9))
        # Space courts apart even where no houses have been raised yet.
        if not clear(x, z, 1.52):
            continue
        size = rng.uniform(0.72, 1.24)
        if i % 4:
            size *= 0.73
        date = (
            50.72
            + 1.51 * (1.0 - np.exp(-0.132 * np.hypot(max(0.529 * x - 1.74, 0.0), 0.529 * z + 2.94)))
            + rng.uniform(0.01, 0.26)
        )
        court = (x, terrain(x, z) + 0.158, z, size, date)
        start = len(homes)
        angle = rng.uniform(-0.45, 0.45) - side * tau / 4.0
        for a in angle + np.arange(6) * tau / 6.0:
            scale = rng.uniform(0.682, 1.119)
            kind = int(rng.integers(0, 3))
            if rng.random() < (0.2 if z > -25.0 else 0.66):
                kind = 3 + int(rng.random() < 0.39)
            radius = (0.995, 1.084, 1.187, 1.05, 1.07)[kind] * scale
            dist = rng.uniform(0.843, 1.686) + radius
            a += rng.uniform(-0.18, 0.18)
            px, pz = x + sin(a) * dist, z + cos(a) * dist
            if not clear(px, pz, radius):
                continue
            yaw = atan2(x - px, z - pz) + rng.uniform(-0.224, 0.224)
            h = terrain(px, pz) + 0.129
            homes.append((kind, px, h, pz, yaw, scale, radius, len(fires)))
            reserved.append((px, pz, radius))
        if len(homes) != start:
            reserved.append((x, z, 0.567 * size))
            fires.append(court)
    return v(homes), v(fires)


def reed_cap(style, n):
    """Shingled bundles with frayed lower ends, compressed at each tie.

    Sample the reed direction along v and split the perimeter at the back
    so the texture never interpolates across the entire circumference.
    """
    rng = np.random.default_rng(591 + style)
    a = np.linspace(0.0, tau, n + 1)[None, :]
    edge = rng.uniform(-1.0, 1.0, (1, n + 1))
    edge[:, -1] = edge[:, 0]
    swelling = 1.0 + 0.018 * np.sin(7 * a + style) + 0.015 * np.cos(11 * a) + 0.013 * edge
    tilt = 0.026 * np.sin(a) + 0.021 * np.cos(3 * a + 0.31)
    # Three drying methods, from a low sheaf to a high, pegged crown.
    wide, height, layers = ((1.0, 0.703, 3), (1.063, 1.034, 4), (1.165, 0.62, 3))[style]
    groups = []
    for k in range(layers):
        h = v([-0.017, 0.0, 0.173, 0.84, 1.19])[:, None]
        u = np.minimum((k + h) / layers, 1.054)
        r = np.maximum(0.016, (1.0 - 0.94 * u) * (1.0 - 0.107 * np.sin(u * np.pi)))
        r *= v([0.829, 1.0, 0.973, 0.886, 0.87])[:, None]
        bend = np.cos(3 * a + 1.31 * k)
        y = height * u + tilt * (1.0 - u) + (1.0 - h) * (0.034 * edge + 0.016 * bend)
        rx = r * swelling * wide
        x = 0.954 * rx * np.cos(a) + 0.057 * u * sin(1.3 + style)
        z = -0.954 * r * swelling * np.sin(a) * (0.943 if style == 2 else 1.0) + 0.037 * u
        skin = surface(x, y, z, uv=np.stack(np.broadcast_arrays(a / tau, u), axis=-1))
        ring = skin.data.reshape(len(h), -1, 9)
        ring[:, :, 8] = v([0.31, 0.852, 1.0, 0.766, 0.33])[:, None]
        ring[:, -1, 3:6] = ring[:, 0, 3:6] = 0.5 * (ring[:, -1, 3:6] + ring[:, 0, 3:6])
        groups.append(skin)
    return join(*groups)


def light_vectors(fires, ids):
    # The field model is mounted on a 0.529-scale turntable about the crest.
    origins = fires[ids, :3].copy()
    origins[:, 1] += 0.277 * fires[ids, 3]
    return np.c_[0.529 * origins, fires[ids, 4]]


def join_timbers(parts):
    return join(*(cube(0).place(T(x, y, z) @ S(w, h, d)) for x, y, z, w, h, d in parts))


def portal(s, base, phase, rng):
    """A reed screen leaves a warm slit between a pair of solid jambs."""
    oak = join_timbers(
        [
            (-0.196, 0.377, 0.012, 0.059, 0.79, 0.096),
            (0.194, 0.377, 0.012, 0.053, 0.783, 0.094),
            (0.011, 0.743, 0.033, 0.532, 0.072, 0.129),
            (0.0, 0.033, 0.057, 0.521, 0.077, 0.283),
        ]
    )
    s.add(oak, base, timber("996243"))
    s.add(cube(0), base @ T(0.0, 0.37, 0.007) @ S(0.355, 0.712, 0.057), ebony)
    n = len(base)
    warm = rng.uniform(0.406, 1.32, n) * np.where(rng.random(n) < 0.24, 0.061, 1.0)
    s.add(
        cube(0),
        base @ T(0.0, 0.343, 0.036) @ S(0.323, 0.606, 0.015),
        tint(mat("ff973d", 0.0, 0.78, 1.663, 0.07, 236), warm),
        extra=phase,
    )
    width = rng.uniform(0.068, 0.307, n)
    screen = series(
        np.c_[0.159 - 0.5 * width, np.full(n, 0.354), np.full(n, 0.061)],
        np.c_[width, np.full(n, 0.689), np.full(n, 0.034)],
    )
    s.add(cube(0), base @ screen, tint(timber("96572d"), rng.uniform(0.52, 1.33, n)))


def jars(s, bases):
    clay = lathe(
        [
            (0.071, 0.0),
            (0.148, 0.169),
            (0.14, 0.216),
            (0.071, 0.291),
            (0.073, 0.323),
            (0.095, 0.33),
            (0.09, 0.35),
            (0.052, 0.35),
            (0.046, 0.278),
        ],
        9,
    )
    s.add(clay, bases, plaster("c26e49"))
    s.add(drum(9, 0), bases @ T(y=0.298) @ S(0.048, 0.014, 0.048), ebony)


def round_houses(s, root, light, phase, style, rng):
    n = len(root)
    width = (1.0, 1.0, 1.159)[style]
    high = (0.928, 1.076, 0.976)[style]
    h = root @ S(width, high, 1.0)
    wall = mat(("dfb580", "c08a5b", "e6bf8c")[style], 0.016, 0.88, 0.0, 0.3, 206)
    s.add(
        taper(1.0, 0.915, 20),
        h @ T(y=0.413) @ S(0.748, 1.153, 0.748),
        tint(wall, rng.uniform(0.72, 1.18, n)),
        extra=light,
    )
    s.add(taper(1.0, 0.97, 19), h @ T(y=0.113) @ S(0.774, 0.284, 0.775), plaster("98644a"))
    s.add(drum(20, 0), h @ T(y=0.913) @ S(0.782, 0.097, 0.777), wood)
    shed = root @ T(y=0.95 * high) @ S(1.0, rng.uniform(0.889, 1.136), 1.0)
    straw = mat(("d9ab57", "bf8343", "efc780")[style], 0.01, 0.793, 0.0, 0.16, 207)
    s.add(
        reed_cap(style, 53 if not s.small else 33),
        shed,
        tint(straw, rng.uniform(0.52, 1.13, n)),
        extra=light,
    )
    top = (0.703, 1.034, 0.62)[style]
    s.add(
        taper(1.0, 0.58, 9),
        shed @ T(0.055 * sin(1.3 + style), top, 0.036) @ S(0.091, 0.263, 0.091),
        timber("ad7631"),
    )
    s.add(
        drum(8, 0),
        shed @ T(0.055 * sin(1.3 + style), top + 0.026, 0.036) @ S(0.093, 0.043, 0.093),
        timber("5d3721"),
    )
    ribs = join(
        *(
            drum(5, 0).place(Y(a) @ T(0.0, 0.475, 0.72) @ X(-0.061) @ S(0.034, 1.049, 0.033))
            for a in np.arange(8) * tau / 8.0 + tau / 16.0
        )
    )
    s.add(ribs, h, timber("844d2d"))
    portal(s, h @ T(z=0.728), phase, rng)
    jars(s, h[::2] @ T(0.433, 0.011, 0.691) @ S(0.893))
    if style == 1:
        s.add(
            join_timbers(
                [
                    (-0.321, 0.407, 0.971, 0.048, 0.896, 0.041),
                    (0.321, 0.407, 0.971, 0.048, 0.896, 0.041),
                ]
            ),
            h,
            wood,
        )
        s.add(
            cube(0), h @ T(0.0, 0.891, 0.917) @ X(0.31) @ S(0.772, 0.056, 0.594), timber("bc8e52")
        )


def block_houses(s, root, light, phase, kind, rng):
    """Sun-dried brick houses, some with a stepped open upper room."""
    n = len(root)
    body = root @ S(1.0, 1.213 if kind == 4 else 1.0, 1.0)
    adobe = mat("e1ac79", 0.014, 0.891, 0.0, 0.28, 206)
    s.add(
        cube(0.042, 1),
        body @ T(y=0.51) @ S(1.517, 1.339, 1.127),
        tint(adobe, rng.uniform(0.626, 1.176, n)),
        extra=light,
    )
    s.add(cube(0.027, 1), body @ T(y=1.148) @ S(1.628, 0.079, 1.219), timber("966749"))
    cap = join_timbers(
        [(0.0, 1.224, z, 1.535, 0.172, 0.104) for z in (-0.523, 0.523)]
        + [(x, 1.224, 0.0, 0.096, 0.172, 1.047) for x in (-0.717, 0.717)]
    )
    s.add(cap, body, tint(adobe, rng.uniform(0.78, 1.21, n)), extra=light)
    beams = join_timbers(
        [(x, 1.068, 0.0, 0.068, 0.084, 1.434) for x in np.linspace(-0.661, 0.661, 6)]
    )
    s.add(beams, body, wood)
    portal(s, root @ T(0.209, 0.0, 0.556), phase, rng)
    s.add(cube(0.028, 1), root @ T(-0.357, 0.721, 0.572) @ S(0.412, 0.367, 0.053), ebony)
    s.add(
        cube(0),
        root @ T(-0.36, 0.72, 0.602) @ S(0.327, 0.242, 0.01),
        tint(mat("ffad50", 0.0, 0.63, 2.317, 0.061, 236), rng.uniform(0.42, 1.42, n)),
        extra=phase,
    )
    s.add(
        join_timbers(
            [
                (-0.36, 0.572, 0.614, 0.428, 0.062, 0.133),
                (-0.358, 0.719, 0.615, 0.029, 0.277, 0.032),
            ]
        ),
        root,
        wood,
    )
    if kind == 4:
        s.add(
            cube(0.037, 1),
            body @ T(-0.174, 1.388, -0.105) @ S(0.947, 0.53, 0.697),
            adobe,
            extra=light,
        )
        s.add(
            cube(0.017, 1),
            body @ T(-0.174, 1.672, -0.105) @ S(1.061, 0.082, 0.816),
            plaster("c07946"),
        )
        s.add(
            cube(0),
            body @ T(-0.167, 1.442, 0.246) @ S(0.431, 0.226, 0.049),
            mat("ffa54c", 0.0, 0.56, 1.196, 0.02, 236),
            extra=phase,
        )
        jars(s, body @ T(0.508, 1.186, 0.239))
    else:
        s.add(
            join_timbers(
                [
                    (-0.607, 0.459, 0.896, 0.047, 0.982, 0.047),
                    (0.599, 0.459, 0.896, 0.047, 0.982, 0.047),
                ]
            ),
            body,
            timber("73412a"),
        )
        s.add(
            cube(0),
            body @ T(0.0, 0.986, 0.804) @ X(0.26) @ S(1.397, 0.052, 0.648),
            tint(timber("dc8c59"), rng.uniform(0.45, 1.08, n)),
        )


def tongues():
    """A low coal bed, a broken outer skirt and three separate tips."""
    parts = []
    for dx, dz, w, h, turn in (
        (0.0, 0.0, 1.0, 1.0, 0.0),
        (-0.087, 0.069, 0.51, 0.57, 0.9),
        (0.071, 0.052, 0.42, 0.78, 3.02),
        (0.04, -0.081, 0.61, 0.49, 1.6),
    ):
        flame = lathe(
            [
                (0.094, 0.0),
                (0.111, 0.044),
                (0.087, 0.116),
                (0.064, 0.173),
                (0.036, 0.239),
                (0.018, 0.327),
                (0.003, 0.433),
            ],
            8,
            3,
            0.173,
            smoothness=True,
        )
        y = flame.data[:, 1]
        flame.data[:, 0] += 0.084 * y + 0.044 * np.sin(y * 14.19)
        flame.data[:, 2] += y * 0.118
        flame.data[:, 6] = turn
        flame.data[:, 7] = y / 0.433
        parts.append(flame.place(T(dx, 0.0, dz) @ Y(turn) @ S(w, h, w)))
    return join(*parts)


def braziers(s, bases, phase):
    dish = lathe(
        [
            (0.081, -0.094),
            (0.149, -0.067),
            (0.192, 0.029),
            (0.198, 0.049),
            (0.167, 0.055),
            (0.129, 0.014),
            (0.0, 0.009),
        ],
        11,
    )
    s.add(dish, bases, timber("613c29"))
    s.add(
        drum(10, 0),
        bases @ T(y=0.03) @ S(0.144, 0.018, 0.144),
        mat("ff5821", 0.0, 0.6, 2.79, 0.08, 236),
        extra=phase,
    )
    s.add(tongues(), bases @ T(y=0.04), mat("ff741d", 0.0, 0.47, 6.84, 0.0, 218), extra=phase)


def settlement(s, seed, river, width, terrain, mark):
    rng = np.random.default_rng(seed + 317)
    homes, fires = courts(seed, river, width, terrain)
    first = len(s.items)
    for k in range(5):
        row = homes[homes[:, 0] == k]
        if not len(row):
            continue
        base = series(row[:, 1:4], row[:, 5], row[:, 4])
        light = light_vectors(fires, row[:, 7].astype(int))
        phase = np.c_[
            light[:, 3] + rng.uniform(-0.137, 0.217, len(row)),
            rng.uniform(0.0, tau, len(row)),
            np.zeros((len(row), 2)),
        ]
        build = round_houses if k < 3 else block_houses
        build(s, base, light, phase, k, rng)
    mark(s, first, 50.442, -2.189)

    first = len(s.items)
    hearth = series(fires[:, :3], fires[:, 3], rng.uniform(0.0, tau, len(fires)))
    firebox = join(
        *(
            cube(0.114, 1).place(Y(a) @ T(0.0, 0.041, 0.243) @ S(0.169, 0.157, 0.1))
            for a in np.arange(9) * tau / 9.0
        )
    )
    s.add(firebox, hearth, plaster("a2775b"))
    s.add(drum(10, 0), hearth @ T(y=-0.057) @ S(0.312, 0.227, 0.304), plaster("80583f"))
    phase = np.c_[fires[:, 4], rng.uniform(0.0, tau, len(fires)), np.zeros((len(fires), 2))]
    braziers(s, hearth @ T(y=0.092) @ S(1.15), phase)
    mark(s, first, 50.437, -1.087)
    return homes, fires


def alluvium(s, river, width, terrain, homes, tree, fires):
    """Continuous cultivated ground. Bake distance to each house, using
    the oriented footprint rather than the much larger roof bounding disk.
    A sparse band of tightly planted reeds hides the muddy high-water line.
    """
    walls = cKDTree(homes[:, (1, 3)])
    rng = np.random.default_rng(7635)
    for sign in (-1, 1):
        # Grid density follows the camera. The two sides share a water level.
        nz, nx = (201, 145) if s.small else (381, 267)
        u = np.linspace(0.0, 1.0, nz)[:, None]
        z = -10.57 - 67.7 * (0.52 * u + 0.48 * u * u)
        w = np.linspace(-0.9, 39.0, nx)[None, :]
        x = river(z) + sign * (width(z) + w)
        ripple = 0.014 * np.cos(x * 5.19 + z * 1.21) + 0.021 * np.sin(0.417 * z - x * 2.71)
        grade = np.clip((w + 0.11) * 1.42, 0.0, 1.0)
        y = terrain(x, z) + (0.107 + ripple) * grade
        ground = surface(x, y, z, flip=sign < 0)
        xz = ground.data[:, [0, 2]]
        df, fire = tree.query(xz)
        _, ids = walls.query(xz, k=2)
        close = homes[ids]
        dx = xz[:, None, 0] - close[:, :, 1]
        dz = xz[:, None, 1] - close[:, :, 3]
        cx = np.cos(close[:, :, 4])
        sx = np.sin(close[:, :, 4])
        side = np.abs(dx * cx - dz * sx)
        fore = dx * sx + dz * cx
        size = close[:, :, 5]
        box = np.maximum(side - 0.762 * size, np.abs(fore) - 0.56 * size)
        ring = np.hypot(side, fore) - 0.754 * size
        wall = np.min(np.where(close[:, :, 0] < 3, ring, box), axis=1)
        # Occlusion from buildings and the ring of stones round the coals.
        near = np.minimum(wall, df - 0.23 * fires[fire, 3])
        contact = np.clip(near, 0.0, 1.0)
        ground.data[:, 6] = df
        ground.data[:, 7] = fires[fire, 4]
        ground.data[:, 8] = 1.0 - 0.94 * np.exp(-5.1 * contact)
        s.add(ground, surf=mat("99764c", 0.012, 0.91, wear=0.37, kind=237))

    return walls


def bank_life(s, homes, fires, walls, terrain, river, width, mark):
    from history_craft import palms
    from history_extras import cast

    first = len(s.items)
    rng = np.random.default_rng(1147)
    # Bodies are no taller than the door lintels. A few hands tend a fire
    # or bring amphorae out to the road. Keep them out of the embers.
    people, pots, trees, racks = [], [], [], []
    for i, (x, y, z, size, date) in enumerate(fires):
        if z < -41:
            continue
        a = rng.uniform(-0.45, 0.45)
        for k in range(5):
            angle = a + k * 1.254
            px, pz = x + 0.719 * sin(angle), z + 0.719 * cos(angle)
            if walls.query([px, pz])[0] < 1.071:
                continue
            b = T(px, terrain(px, pz) + 0.119, pz) @ Y(angle + tau / 2.0 + rng.uniform(-0.3, 0.3))
            if k in (0, 3):
                people.append(b @ S(rng.uniform(0.39, 0.468)))
            elif k == 1:
                pots.append(b @ S(rng.uniform(0.78, 1.28)))
            elif k == 4 and i % 2:
                trees.append((px, y - 0.127, pz, rng.uniform(1.71, 3.56)))
            elif k == 2 and i % 2:
                racks.append(b @ S(0.62))
    cast(s, "hauler", people, 715, lod=2)
    if pots:
        jars(s, v(pots))
    if racks:
        rack = join_timbers(
            [
                (-0.471, 0.322, 0.0, 0.057, 0.752, 0.054),
                (0.473, 0.322, 0.0, 0.077, 0.817, 0.059),
                (0.0, 0.611, 0.0, 1.222, 0.049, 0.074),
            ]
        )
        s.add(rack, v(racks), wood)
        s.add(
            cube(0), v(racks) @ T(0.046, 0.417, 0.015) @ S(0.683, 0.409, 0.062), plaster("ad4932")
        )
    palms(s, trees, 209, True)

    # Break the two mathematically smooth river edges with damp stones,
    # reeds at different heights and scrub in the gaps between compounds.
    rx, rz, rw, rh = [], [], [], []
    for sign in (-1, 1):
        centers = rng.uniform(-58.0, -12.65, 81)
        z = np.repeat(centers, 17) + rng.normal(0.0, 0.481, len(centers) * 17)
        across = rng.uniform(0.048, 1.454, len(z))
        x = river(z) + sign * (width(z) + across)
        rx.extend(x)
        rz.extend(z)
        rw.extend(rng.uniform(0.076, 0.267, len(x)))
        rh.extend(rng.uniform(0.101, 0.481, len(x)))
    x, z = v(rx), v(rz)
    h = terrain(x, z)
    w = v(rw)
    s.add(
        taper(1.0, 0.49, 6),
        series(np.c_[x, h + 0.041, z], np.c_[w, 0.037 + 0.813 * w, w * 0.826], x * 11.31),
        tint(plaster("886341"), rng.uniform(0.52, 1.22, len(x))),
    )
    z = rng.uniform(-46.0, -12.71, 7631)
    x = river(z) - width(z) - rng.uniform(1.39, 28.0, len(z))
    clearance, owner = walls.query(np.c_[x, z])
    gap = (clearance - homes[owner, 6] > 0.132) & (np.sin(x * 2.21 + 1.341 * z) > 0.27)
    clearance, _ = cKDTree(fires[:, [0, 2]]).query(np.c_[x, z])
    gap &= clearance > 1.29
    rx.extend(x[gap])
    rz.extend(z[gap])
    rw.extend(rng.uniform(0.042, 0.157, np.count_nonzero(gap)))
    rh.extend(rng.uniform(0.036, 0.239, np.count_nonzero(gap)))
    x, z = v(rx), v(rz)
    tuft = join(
        *(
            taper(0.316, 0.034, 3).place(Y(a) @ T(0.203, 0.264, -0.164) @ X(-0.61))
            for a in (0.0, 2.14, 4.52)
        )
    )
    s.add(
        tuft,
        series(np.c_[x, terrain(x, z) + 0.121, z], np.c_[v(rw), v(rh), v(rw)], z * 17.31),
        tint(plaster("aa9753"), rng.uniform(0.682, 1.51, len(x))),
    )
    mark(s, first, 50.527, -2.119)
