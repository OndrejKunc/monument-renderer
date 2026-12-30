"""On the far shore. Individual fractured basalt columns, salt spray and tidal bars."""

from functools import lru_cache
from math import sin, cos, pi, tau
import numpy as np
from monument.geometry import Shape, gridcols, mat, surface, ball
from monument.space import T, S, Y, Z, v, unit, smooth, series
from earthwork import landscape, land_height, chip, noise, step as falloff
from monument.particles import spray
from score import travel, step


def knoll(s):
    """The last piece of Earth. A worn path with a short leeward sward."""
    from heath import alpine

    alpine(s)
    landscape(s, "meadow", 218)
    spray(
        s,
        2349,
        pos=(3.8, 1.14, -3.1),
        spread=(7.0, 2.2, 1.36),
        vel=(-1.6, 0.01, 0.043),
        variation=(0.08, 0.27, 0.041),
        life=4.6,
        r=0.0073,
        color=(3.31, 2.31, 0.91),
        seed=191,
    )


@lru_cache(None)
def basalt(seed, vault=False):
    rng = np.random.default_rng(seed)
    n = rng.integers(6, 10)
    r = rng.uniform(0.877, 1.079, (1, n))
    a = tau * np.arange(n)[None, :] / n + rng.uniform(-0.087, 0.087, (1, n))
    crown = rng.uniform(0.88, 1.03, (1, n))
    radius = r * v([1.0, 1.02, 0.92, 0.79, 0.78, 0.681, 0.001])[:, None]
    y = crown * v([-0.03, 0.47, 0.77, 0.94, 0.963, 0.999, 1.009])[:, None]
    if vault:
        # An exposed column splits off below a horizontal seam. Close the
        # underside with an oblique fracture rather than a flat open tube.
        strike = rng.uniform(-0.27, 0.27) * np.cos(a) + rng.uniform(-0.24, 0.24) * np.sin(a)
        lower = v([0.001, 0.53, 0.773, 0.921, 1.0, 1.01, 0.917, 0.877, 0.691, 0.34, 0.001])[:, None]
        height = v([-0.20, -0.163, -0.071, 0.041, 0.19, 0.53, 0.73, 0.886, 0.961, 1.036, 1.08])[
            :, None
        ]
        angle = height * strike
        y = height * crown + lower * (
            angle + 0.177 * strike + rng.normal(0.0, 0.043, (len(lower), n))
        )
        radius = lower * r * rng.uniform(0.841, 1.069, (len(lower), n))
    x = radius * np.cos(a) + 0.11 * y
    z = radius * np.sin(a) - 0.04 * y
    orig = surface(x, y, z, closed=True)
    # Split the grain at each cooling facet. The chipped edges catch the sun.
    p = orig.data[orig.indices, :3]
    return Shape(
        p,
        np.arange(p.size // 3).reshape(-1, 3),
        ambient=np.clip(0.54 + 0.51 * p[:, :, 1], 0.46, 1.0),
    )


def causeway(s):
    rng = np.random.default_rng(9381)
    rock = mat("5b4241", 0.043, 0.716, 0, 0.39, 452)
    # Behind the arch a sequence of sea stacks diminishes into haze.
    for seed, (x, z, size) in enumerate(
        [
            (6, -40, 1.14),
            (34, -54, 0.82),
            (77, -19, 1.65),
            (21, -62, 0.93),
            (-4, -24, 0.64),
            (-25, -61, 1.38),
            (68, 11, 1.07),
            (91, -42, 2.96),
            (133, -28, 3.8),
            (-84, -44, 3.28),
            (-42, -15, 1.46),
        ]
    ):
        n = 212
        angle = seed * 1.578
        a = rng.uniform(-6.0, 6.0, n)
        b = rng.normal(0.0, 2.73, n)
        width = rng.uniform(0.39, 1.11, n)
        depth = np.hypot(a * 0.175, b * 0.211)
        h = np.maximum(0.74, 12.4 * (1.17 - depth) + noise(a * 0.43, b * 0.57, 13) * 1.76)
        height = 1.47 + np.round(h * 2.7) / 2.7
        with s.scope(T(x, -2.61, z) @ Y(angle) @ S(size) @ Z(0.13 * cos(seed * 1.6))):
            for i in range(5):
                sel = slice(i, None, 5)
                stacks = series(
                    np.stack((a[sel], -height[sel] * 0.06, b[sel]), 1),
                    np.column_stack((width[sel], height[sel], width[sel])),
                    rng.uniform(0, tau, len(a[sel])),
                )
                s.add(basalt(i + 17), stacks, rock)
    # A scalloped windward break in the cliffs. The reverse view follows
    # the younger traveller around the last of the tall columns.
    bank = np.random.default_rng(1083)
    for seed, (x, z, size, h, tilt) in enumerate(
        (
            (14.0, 16.0, 3.7, 7.3, -0.17),
            (22.0, 22.0, 5.4, 8.7, 0.16),
            (35.0, 15.0, 3.2, 5.1, 0.13),
            (46.0, 24.0, 8.4, 17.0, -0.13),
            (7.0, 42.0, 16.0, 38.0, 0.07),
            (-28.0, 21.0, 11.0, 31.0, -0.12),
            (-46.0, 68.0, 16.0, 49.0, 0.19),
        )
    ):
        for i in range(5):
            n = 22
            u = bank.uniform(-1.0, 1.0, n)
            a = bank.normal(0.0, 0.39, n)
            width = size * bank.uniform(0.061, 0.191, n)
            line = 1.13 - np.hypot(0.84 * u, 0.71 * a) + 0.14 * np.cos(8.0 * u)
            length = h * np.maximum(0.104, line + bank.normal(0.0, 0.061, n))
            y = land_height(x + u * size, z + a * size, "shore") - 1.42 - 0.074 * length
            matrix = series(
                np.stack((x + u * size, y, z + a * size), 1),
                np.stack((width, length + 1.611, width * 0.941), 1),
                bank.uniform(0, tau, n),
            )
            s.add(basalt(66 + i).place(Z(tilt)), matrix, rock)
    # A basalt arch. The inner soffit is irregular, the top is walkable stone.
    with s.scope(T(30.0, -0.8, -29.0) @ Y(0.266)):
        for i in range(6):
            n = 159
            t = rng.uniform(-0.28, pi + 0.28, n)
            length = rng.uniform(8.47, 12.73, n)
            x = np.cos(t) * length
            z = rng.uniform(-1.6, 1.6, n)
            y = np.sin(t) * (length * 0.697 + 0.611) - 1.21 + noise(x * 0.31, z * 0.46, 64) * 0.69
            y += 0.341 * np.cos(0.57 * x - 0.3) + 0.571 * np.sin(0.29 * x + 0.3)
            w = rng.uniform(0.281, 0.931, n)
            h = rng.uniform(1.33, 2.27, n)
            h *= 1.0 + 0.117 * noise(x * 0.79, z * 0.691, 93)
            stone = basalt(i + 34, True).place(Z(0.061 * cos(i * 2.7)))
            s.add(
                stone,
                series(np.stack((x, y, z), 1), np.stack((w, h, w), 1), rng.uniform(0.0, tau, n)),
                rock,
            )
            # Thinner ribs just beyond the main surface, with shortened
            # toe columns tracing the load back into the water.
            splinter = np.random.default_rng(413 + i)
            inner = 0.411 + splinter.uniform(0.0, 0.37, n)
            w2 = splinter.uniform(0.104, 0.331, n)
            h2 = h * splinter.uniform(0.591, 1.06, n)
            small = np.stack((x + w * 0.49, y - 0.21, z + inner * w), 1)
            s.add(
                basalt(i + 279, True),
                series(small, np.stack((w2, h2, w2), 1), splinter.uniform(0.0, tau, n)),
                rock,
            )
    # A second, older stratum. Long skerries sit low in the gaps between
    # the columns. Their opposite bearings survive the reverse on the pair.
    bank = np.random.default_rng(591)
    for i, (cx, cz, span, h, axis) in enumerate(
        (
            (-66.0, -3.0, 18.0, 4.4, 0.91),
            (-39.0, -25.0, 14.0, 2.7, 0.77),
            (-49.0, -50.0, 22.0, 5.3, -0.48),
            (-20.0, -78.0, 27.0, 3.1, -0.28),
            (14.0, -83.0, 17.0, 2.6, 0.41),
            (51.0, -65.0, 21.0, 3.1, -0.43),
            (62.0, -31.0, 14.0, 2.2, -0.81),
            (82.0, -4.0, 12.0, 2.6, 0.93),
        )
    ):
        n = 62
        u = bank.uniform(-1.0, 1.0, n)
        a = bank.normal(0.0, 0.93, n)
        decay = np.maximum(0.0, 1.0 - u * u) ** 0.71
        crest = decay * (0.641 + 0.22 * np.cos(7.0 * u + i) + 0.17 * np.sin(17.0 * u + i))
        column = 1.19 + h * np.maximum(0.04, crest + bank.normal(0.0, 0.084, n))
        width = bank.uniform(0.36, 1.63, n)
        p = np.stack(
            (
                cx + span * u * cos(axis) + a * sin(axis),
                -0.03 * column - 1.42,
                cz + span * u * sin(axis) - a * cos(axis),
            ),
            1,
        )
        scale = np.stack((width, column, width * 1.14), 1)
        s.add(basalt(i % 5 + 17), series(p, scale, bank.uniform(0.0, tau, n)), rock)


def shore_stones(s, floor):
    """Seat the beach chippings on the same surveyed surface as the surf."""
    rng = np.random.default_rng(721)
    colors = ("514035", "5a5145", "8d7765", "af8b67", "745744")
    contacts = []
    for size, count, far in [(0.024, 4210, False), (0.107, 1052, False), (0.48, 131, True)]:
        for i, col in enumerate(colors):
            num = count // 5
            x = rng.uniform(-3.0, 46.0, num)
            z = rng.uniform(-1, 1, num) * (5.4 if far else 2.71)
            r = size * rng.uniform(0.14, 1.12, num) ** 1.56
            z += np.sign(z) * (0.47 + 1.03 * r if size > 0.03 else 0.187)
            if far:
                z = -abs(z) - 0.62
            elif size > 0.03:
                # Finer shingle on the two low passes. Angular fist-sized
                # pieces otherwise eclipse the foreground in the foot lens.
                hollow = falloff(11.9, 12.81, x) * (1.0 - falloff(16.31, 17.4, x))
                hollow += falloff(21.3, 22.17, x) * (1.0 - falloff(25.71, 26.8, x))
                r *= 1.0 - 0.713 * hollow * (z > 0.0) * (1.0 - falloff(1.47, 2.43, z))
            z -= (z < 0.0) * falloff(23.18, 26.01, x) * 0.947
            y = floor(x, z) - 0.13 * r
            scales = np.stack(
                (r, r * rng.uniform(0.34, 0.86, num), r * rng.uniform(0.74, 1.57, num)), 1
            )
            matrix = series(np.stack((x, y, z), 1), scales, rng.uniform(0, tau, num))
            s.add(chip(i + 31, far), matrix, mat(col, 0.021, 0.72, 0, 0.6, 411, 1.0))
            if far:
                contacts.extend(zip(x, y, z, r, scales[:, 1]))
    return contacts


@lru_cache(maxsize=12)
def strand_lava(seed):
    """Salt-worn lava boulders, split along oblique cooling planes."""
    rng = np.random.default_rng(seed)
    source = ball(23, 14)
    p = source.data[:, :3].copy()
    x, y, z = p.T
    rough = 0.061 * noise(x * 2.7 + y, z * 2.26, seed) + 0.021 * noise(
        z * 4.3, x * 3.1 + y, seed + 7
    )
    p *= 1.0 + rough[:, None]
    for i in range(7):
        direction = unit(rng.normal(size=3))
        p -= np.maximum(0.0, p @ direction - rng.uniform(0.717, 0.923))[:, None] * direction
    seam = 0.883 * x + 0.44 * z + 0.261 * y + rng.uniform(-0.341, 0.491)
    crack = 1.0 - falloff(0.02, 0.169, abs(seam))
    crown = 0.787 + 0.143 * x - 0.106 * z + 0.061 * rough
    p[:, 1] = (
        np.minimum(crown, 0.871 * y - 0.084 * x) + 0.053 * np.tanh(rough * 5.7) - 0.054 * crack
    )
    p[:, 0] *= 1.0 - 0.097 * crack
    p[:, 2] *= 1.0 - 0.091 * crack
    return Shape(
        p, source.indices, ambient=np.clip(0.824 + 0.31 * p[:, 1] - 0.34 * crack, 0.42, 1.0)
    )


def strand_talus(s, floor):
    """Low, broken spurs emerge through the windward dune faces."""
    rng = np.random.default_rng(9521)
    for i, (cx, cz, size) in enumerate(
        (
            (45.6, -7.3, 1.07),
            (48.0, -9.1, 1.32),
            (50.8, -3.91, 0.891),
            (39.4, -5.7, 0.417),
            (47.3, 1.91, 0.67),
            (43.11, 0.63, 0.391),
            (42.71, 5.71, 0.644),
        )
    ):
        spread = rng.normal(0.0, 1.27, 29)
        x = cx + spread * size
        z = cz + (0.63 * spread + rng.normal(0.0, 0.676, 29)) * size
        width = rng.uniform(0.14, 0.94, 29) * size / np.sqrt(1.0 + spread**2)
        h = rng.uniform(0.427, 1.39, 29) * width
        y = floor(x, z) - 0.209 * h
        positions = np.stack((x, y, z), 1)
        matrices = series(
            positions, np.stack((width, h, width * 0.871), 1), rng.uniform(-pi, pi, 29)
        )
        s.add(strand_lava(147 + i), matrices, mat("675046", 0.043, 0.613, 0, 0.316, 452))


def spillway(s):
    """The broken rim of the lake that spills into the mountain basin."""
    from coda import REST

    rng = np.random.default_rng(41121)
    for k, (z0, h0, span) in enumerate(
        (
            (-7.1, 1.11, 1.0),
            (-12.31, 2.14, 1.37),
            (-22.0, 4.31, 1.37),
            (-36.0, 9.67, 1.81),
            (-44.1, 16.3, 1.96),
            (-59.0, 25.0, 2.537),
        )
    ):
        for j in range(4):
            n = 24
            z = z0 + span * rng.normal(0.0, 1.28, n)
            progress = np.exp(-(((z - z0) / (1.31 * span)) ** 2))
            x = 0.31 + 0.36 * np.maximum(0.0, -z - 4.91) - span * rng.uniform(0.0, 1.411, n)
            length = 2.74 + h0 * rng.uniform(0.47, 1.18, n) * progress
            width = span * rng.uniform(0.119, 0.481, n)
            center = np.stack(
                (x + travel(REST) - travel(191.50), -2.927 - 0.04 * length, z), axis=-1
            )
            scale = np.stack((width, length, width * 0.93), axis=-1)
            matrix = series(center, scale, rng.uniform(0.0, tau, n))
            stone = basalt(61 + j).place(Z(0.087 * cos(0.714 * k + 0.61 * j)))
            s.add(stone, matrix, mat("544046", 0.043, 0.716, 0, 0.39, 452))


def ocean(s, contacts, sand, floor):
    # Measure shoal depth and horizontal distance to the lava outcrops
    # once. The rising water can then draw foam precisely at both edges.
    offshore = np.linspace(0.0, 1.0, 112)[1:]
    xs = np.r_[
        -14.0 - offshore[::-1] * 72.0 - 312.0 * offshore[::-1] ** 4,
        np.linspace(-14.0, 49.0, 691),
        49.0 + offshore * 72.0 + 312.0 * offshore**4,
    ]
    deep = np.linspace(0.0, 1.0, 139)[1:]
    depths = np.r_[
        np.linspace(0.67, 7.0, 109), 7.0 + deep * 14.0 + deep**2 * 53.0 + deep**5 * 303.0
    ]
    x, z = np.meshgrid(xs, -depths)
    sea = surface(x, -0.417, z)
    base = np.full(x.shape, -3.0, np.float32)
    shelf = (z >= -12.0) & (x >= -94.0) & (x <= 126.0)
    base[shelf] = floor(x[shelf], z[shelf])
    distance = np.full(x.shape, 2.4, dtype=np.float32)
    rng = np.random.default_rng(416)
    # Outcrops of lava interrupt the surf line. Their wet lower ends are
    # shaded separately where the tide changes albedo.
    for i in range(7):
        x = rng.uniform(-17.0, 64.0, 39)
        z = rng.uniform(-19.1, -3.28, 39)
        size = rng.uniform(0.146, 1.46, 39)
        h = rng.uniform(0.14, 1.37, 39)
        y = -1.0 + 0.47 * np.sin(x * 0.81) + wave_setup(z)
        s.add(
            strand_lava(i + 147),
            series(np.stack((x, y, z), 1), np.stack((size, h, size), 1), rng.uniform(-pi, pi, 39)),
            mat("463a36", 0.05, 0.34, 0, 0.41, 452),
        )
        contacts.extend(zip(x, y, z, size, h))
    for cx, cy, cz, r, up in contacts:
        ratio = max(0.0, (-0.417 + wave_setup(cz) - cy) / (0.76 * up))
        if ratio >= 1.0 or r < 0.097:
            continue
        radius = r * np.sqrt(1.0 - ratio**2)
        a, b = np.searchsorted(xs, [cx - r - 1.6, cx + r + 1.6])
        j, k = np.searchsorted(depths, [-cz - r - 1.6, -cz + r + 1.6])
        delta = np.hypot(xs[None, a:b] - cx, depths[j:k, None] + cz) - 0.83 * radius
        distance[j:k, a:b] = np.minimum(distance[j:k, a:b], delta)
    sea.data[:, 6] = base.ravel()
    sea.data[:, 7] = distance.ravel()
    # Give both sides of the contact the same local water displacement.
    # Continue the white water for a few centimetres as a sheet on sand.
    wet = (sand.data[:, 2] < -0.73) & (sand.data[:, 1] < -0.01)
    sand.data[:, 7] = 2.4
    read = triangle_sampler(xs, depths, distance)
    sand.data[wet, 7] = read(sand.data[wet, 0], -sand.data[wet, 2])
    s.add(sea, surf=mat("26435a", 0.317, 0.147, 0, 0.0, 453))


def offer(s):
    """The hill on his phone returns, this time built out in full relief."""
    from future_works import hill

    rng = np.random.default_rng(5768)
    m, n = 66, 219
    u, k = np.meshgrid(np.linspace(-1.0, 1.0, n), np.linspace(-1.0, 1.0, m))
    # Put the crest behind his hand in the 207.36 shoulder view.
    contour = hill(u + 0.057 * np.sin(7.0 * k)) * np.exp(-2.87 * (k + 0.12) ** 2)
    high = 0.124 * noise(u * 2.7, k * 3.1, 100) + 0.057 * noise(u * 6.0, k * 9.0, 7)
    high += 0.016 * noise(u * 17.0, k * 27.0, 111)
    contour += high * (0.76 - 0.67 * np.exp(-3.17 * k * k))
    contour += 0.123 * np.exp(-3.1 * (k + 0.71) ** 2) * np.cos(8.0 * u)
    height = np.maximum(0.019, contour) * (1.0 - 0.52 * (u**6 + k**6))
    x = 0.833 + 0.32 * u - 0.169 * k
    z = -0.297 + 0.276 * u + 0.206 * k
    y = 1.39 + 0.514 * height
    p = np.stack((x, y, z), -1)
    w = rng.uniform(0.00053, 0.00131, (m, 1, 1))
    verts = np.stack((p - [0.0, 1.0, 0.0] * w, p + [0.0, 1.0, 0.0] * w), axis=2)
    ids = gridcols(2, n)[None] + 2 * n * np.arange(m)[:, None, None]
    uv = np.repeat(np.stack((u, k), -1)[:, :, None, :], 2, axis=2)
    points = Shape(verts, ids, uv=uv, ambient=np.repeat(height[:, :, None], 2, axis=2))
    # A thin set of vertical, living filaments hangs underneath the contours.
    u0 = p[:, ::7].reshape(-1, 3)
    h0 = np.repeat(uv[:, ::7, 0].reshape(-1, 2)[:, None, :], 4, axis=1)
    span = rng.uniform(0.003, 0.084, (len(u0), 1)) ** 1.19
    rad = rng.uniform(0.00013, 0.00131, (len(u0), 1))
    d = rad * np.array([1.0, 0.0, 1.0])
    e = span * np.array([0.0, 1.0, 0.0])
    ids = 4 * np.arange(len(u0))[:, None, None] + np.array([[0, 1, 2], [2, 1, 3]])
    fibers = Shape(np.stack((u0 - d, u0 + d, u0 - e, u0 - e - d), 1), ids, uv=h0, ambient=0.11)
    with s.scope(lambda c: T(c.distance, 0, 0)):
        s.add(points, surf=mat("126dae", 0, 0.43, 0, 0, 465))
        s.add(fibers, surf=mat("176db4", 0, 0.43, 0, 0, 465))
        s.add(ball(36, 18), T(0.992, 1.687, -0.31) @ S(0.0231), mat("fdb548", 0, 0.49, 0, 0, 466))


@lru_cache(maxsize=2)
def contact_history(woman):
    """Sample each planted heel once, in metres relative to the shore.

    A step is struck at the heel and rolls forward to the ball. Sample
    the pose a little after the heel strike, when the foot is flat.
    Bracket the pause separately from the footprints on the way out.
    """
    from scipy.optimize import brentq
    from walker_pose import pose
    from coda import distance, pickup

    def phase(t):
        gain = distance(t)
        return step(t) + (gain / 0.68 if woman else 0.0) + pickup(t, woman)

    def at(k):
        return brentq(lambda t: phase(t) - k, 193.0, 227.67)

    events = []

    def plant(left, start, flat):
        p = pose(flat, step(flat), woman)
        heel = p.left_heel if left else p.heel
        # The footprint window is shorter than one 16 m cell. Keep a
        # fixed grid in shore space as the camera moves. 13 bits X,
        # 10 bits Z, side, then 5 bits of contact in the frame update.
        x = round((float(heel[0]) + travel(flat) - travel(191.50)) * 512.0) & 8191
        z = round((float(heel[2]) + 1.25) * 512.0)
        word = (1 << 29) | (int(left) << 23) | (z << 13) | x
        events.append((start, flat, word))

    if woman:
        plant(False, 212.66, 212.95)
    end = 408 if woman else 407
    for i in range(401 if woman else 366, end):
        plant(i % 2, at(i - 0.024), at(i + 0.226))
    plant(end % 2, 219.308, 219.69)
    plant(1 - end % 2, 219.82, 219.978)
    for i in range(end + 1, int(phase(227.67) - 0.226) + 1):
        plant(i % 2, at(i - 0.024), at(i + 0.226))
    return tuple(events)


def track_window(t):
    """Four marks per person. Exponent bits 30:29 = 01 exclude NaNs and denormals."""
    marks = np.zeros(8, np.uint32)
    if t < 194.42:
        return marks.view(np.float32)
    for who in range(1 + int(t > 212.59)):
        history = contact_history(bool(who))
        count = sum(start < t for start, _, _ in history)
        for i, (start, flat, word) in enumerate(history[max(0, count - 4) : count]):
            marks[4 * who + i] = word | (round(31.0 * smooth(start, flat, t)) << 24)
    return marks.view(np.float32)


def high_water(x):
    """Edge of the packed walking lanes, in positive seaward metres."""
    return 0.327 + 0.767 * falloff(22.69, 25.39, x)


def wave_setup(z):
    """Shoaling raises the mean surface over the bar, as in swBore."""
    return 0.198 * (1.0 - falloff(3.75, 9.43, -z))


def strand_bar(x):
    """A low bar in two coves, scalloped by returning streams."""
    wide = falloff(6.0, 12.0, x) * (1.0 - falloff(15.0, 22.0, x))
    line = 3.46 + 0.72 * wide - 0.391 * falloff(17.0, 25.0, x)
    cusps = 0.289 * np.sin(0.914 * x + 0.483 * np.sin(0.619 * x)) + 0.207 * np.sin(1.71 * x + 0.41)
    rivulets = 0.184 * np.tanh(noise(x * 0.97, 1.0, 9)) + 0.072 * np.sin(x * 5.31)
    return line + cusps + rivulets


def strand_height(x, z):
    """Wet, compacted sand extends from his first stride to hers.

    The coast is still rolling where the surf breaks. In the two lanes
    the swash has left a millimetre of relief, including under her palm.
    """
    shore = land_height(x, z, "shore")
    edge = high_water(x)
    tide = falloff(-edge - 0.43, -edge, z) * (1.0 - falloff(0.294, 0.796, z))
    tide *= 1.0 - falloff(39.21, 40.31, x)
    packed = -0.0025 + 0.0011 * noise(1.37 * x, 4.71 * z, 16)
    wind = falloff(37.24, 43.72, x)
    shore += wind * (
        0.147 * noise(0.57 * x, 0.341 * z, 224) + 0.047 * noise(1.71 * x, 1.34 * z, 109)
    )
    dry = shore + tide * (packed - shore)
    # Tangent to the packed sand, reaching mean sea level at u=1.
    # A shallow last metre lets the lip of each bore run up and back.
    # Return to the surveyed terrain under water and at both headlands.
    u = np.maximum(0.0, (-z - edge) / (strand_bar(x) - edge))
    profile = u * (1.0 - np.maximum(0.0, 1.0 - u) ** 2)
    grooves = 0.016 * np.tanh(noise(3.2 * x - 0.27 * z, 1.3 * z, 128))
    grooves += 0.0081 * np.tanh(noise(5.4 * x, 7.2 * z, 24))
    bank = packed - (0.415 - wave_setup(z)) * profile + grooves * falloff(0.23, 0.71, u)
    limits = falloff(-12.0, -4.0, x) * (1.0 - falloff(36.67, 41.43, x))
    shelf = limits * falloff(0.0, 0.13, u) * (1.0 - falloff(1.91, 2.77, u))
    return dry + shelf * (bank - dry)


def strand_sand(s):
    from scipy.ndimage import gaussian_filter

    n = 267 if s.small else 403
    u = np.linspace(-1.0, 1.0, n)
    tail = np.linspace(0.0, 1.0, 86)[1:]
    xs = np.r_[
        np.linspace(-94.0, -14.0, 46)[:-1],
        np.linspace(-14.0, 43.0, int(1.52 * n)),
        43.0 + 14.0 * tail + 69.0 * tail**3,
    ]
    zs = u * 4.4 + 7.6 * u**5
    x, z = np.meshgrid(xs, zs)
    y = strand_height(x, z)
    sand = surface(x, y, z, flip=True)
    sand.data[:, 8] = np.clip(0.98 - 2.42 * (gaussian_filter(y, 3) - y), 0.47, 1.0).ravel()
    return sand, triangle_sampler(xs, zs, y)


def triangle_sampler(xs, zs, y):
    # Interpolate the actual two triangles in each grid square. Sampling
    # the analytic grooves alone can leave a grain suspended in mid-air.
    def floor(x, z):
        i = np.clip(np.searchsorted(xs, x) - 1, 0, len(xs) - 2)
        j = np.clip(np.searchsorted(zs, z) - 1, 0, len(zs) - 2)
        a = (x - xs[i]) / (xs[i + 1] - xs[i])
        b = (z - zs[j]) / (zs[j + 1] - zs[j])
        base = (1.0 - a - b) * y[j, i] + a * y[j, i + 1] + b * y[j + 1, i]
        diagonal = y[j + 1, i + 1] - y[j + 1, i] - y[j, i + 1] + y[j, i]
        return base + np.maximum(0.0, a + b - 1.0) * diagonal

    return floor


def surfline(s, offset, paired):
    from landfall_garden import garden

    # Shared coordinates ensure that the beach has no cut under the new palm.
    with s.scope(T(-offset)):
        landscape(s, "shore", 264)
        sand, floor = strand_sand(s)
        contacts = shore_stones(s, floor)
        if paired:
            spillway(s)
        else:
            strand_talus(s, floor)
        causeway(s)
        ocean(s, contacts, sand, floor)
        s.add(sand, surf=mat("ac8971", 0.01, 0.79, 0, 0.26, 410, 0.0, 1.0))
        garden(s, floor)
    sea_spray = spray(
        s,
        1873,
        pos=(3.61, 0.39, -2.37),
        spread=(6.3, 1.3, 3.1),
        vel=(-1.64, 0.077, 0.181),
        life=3.19,
        r=0.0084,
        color=(0.93, 0.67, 0.417),
        seed=143,
    )
    # Keep the high salt haze behind the walkers as the camera passes
    # between them and the water. Only low spray crosses the lens.
    peak = sea_spray[:, 1] + np.maximum(0.0, sea_spray[:, 5]) * sea_spray[:, 7]
    sea_spray[peak > 1.16, 2] -= 6.9
    sea_spray[:, 11] = np.minimum(sea_spray[:, 11], 0.0123)
    if paired:
        from walker_pose import pose

        t = 212.55
        where = pose(t, step(t), True).hand
        for k in range(4):
            spray(
                s,
                218,
                at=t + 0.043 * k,
                pos=where,
                spread=(0.081, 0.018, 0.037),
                vel=(-1.12, 0.47, 0.04),
                variation=(0.61, 0.31, 0.51),
                g=(0.13, -1.43, 0.0),
                color=(1.61, 2.77, 3.31),
                r=0.0037,
                life=0.91,
                mode=1,
                span=0.15,
                seed=178 + k,
            )
    else:
        offer(s)
    return floor
