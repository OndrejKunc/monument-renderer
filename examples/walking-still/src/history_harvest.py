"""The grain growing on the lip of the valley.

A culm has swollen joints under its sheathing leaves. Its last internode
carries the rachis. The paired glumes, grain and bristles follow alternating
sides of that spine. Each patch receives a mixture of early and late plants.
The film uses one set of roots through both night and morning.
"""

from functools import lru_cache
from math import cos, sin, tau

import numpy as np
from monument.geometry import Shape, gridcols, join, mat
from monument.space import series, unit, v


def patch(vertices, tissue, transverse, shade=1.0, closed=False, normals=None):
    rows, cols, _ = vertices.shape
    uv = np.broadcast_to(np.asarray(transverse), (rows, cols))
    idx = gridcols(cols, rows, closed)
    ambient = np.broadcast_to(shade, (rows, cols))
    return Shape(vertices, idx, normals, np.stack((uv * 0.0 + tissue, uv), -1), ambient)


def stalk(points, radii, sides, tissue=0, shade=1.0):
    """Tube with normals perpendicular to the growing axis."""
    along = unit(np.gradient(points, axis=0))
    x = unit(np.cross(along, v([0.0, 0.0, 1.0])))
    z = np.cross(x, along)
    angle = -np.arange(sides) * tau / sides
    rim = x[:, None] * np.cos(angle)[:, None] + z[:, None] * np.sin(angle)[:, None]
    return patch(
        points[:, None] + np.array(radii)[:, None, None] * rim, tissue, 0.0, shade, True, rim
    )


def strand(a, b, front, width):
    """A translucent tapered awn with a vein reflecting along the length."""
    w = width * unit(np.cross(front, b - a))
    c = a + (b - a) * 0.49 + front * 0.0016
    pts = v([a - w, a + w, c - w * 0.69, c + w * 0.69, b])
    uv = v([[7.0, 0.0], [7.0, 0.0], [7.0, 0.49], [7.0, 0.49], [7.0, 1.0]])
    return Shape(pts, [0, 1, 2, 2, 1, 3, 2, 3, 4], uv=uv, ambient=[0.52, 0.52, 0.9, 0.9, 0.93])


def leaf(origin, angle, length, bend, width, grade, kind):
    """Twisted, longitudinally ridged flag leaf. The tip bows under gravity."""
    h = (10, 6, 4)[grade]
    if grade == 0:
        u = v([-1.0, -0.16, 0.0, 0.16, 1.0])[None, :]
    elif grade == 1:
        u = v([-1.0, 0.0, 1.0])[None, :]
    else:
        u = v([-1.0, 1.0])[None, :]
    # The flag next to the spike is newer and stands higher than basal leaves.
    s = np.linspace(0.0, 1.0, h)[:, None]
    a = 0.331 + (bend - 0.18) * (s**1.43)
    y, z = np.cos(a), np.sin(a)
    direction = v([cos(angle), 0.0, sin(angle)])
    side = v([-sin(angle), 0.0, cos(angle)])
    up = v([0.0, 1.0, 0.0])
    tangent = up * y + direction * z
    axis = origin + length * np.cumsum(
        np.vstack([[0.0] * 3, 0.5 * (tangent[1:] + tangent[:-1])]), 0
    ) / (h - 1.0)
    normal = up * z - direction * y
    roll = (1.34 + 0.3 * cos(angle)) * np.sin(2.94 * s + 0.37 * angle) * s
    transverse = side * np.cos(roll) + normal * np.sin(roll)
    crease = normal * np.cos(roll) - side * np.sin(roll)
    size = width * np.interp(
        s, [0.0, 0.21, 0.56, 0.77, 0.94, 1.0], [0.31, 0.91, 1.0, 0.74, 0.34, 0.01]
    )
    k = size * (0.193 * np.abs(u) - 0.09 * np.cos(3.21 * u) + 0.063 * np.sin(27.0 * s) * u)
    verts = (
        axis[:, None]
        + (u * size)[:, :, None] * transverse[:, None]
        + k[:, :, None] * crease[:, None]
    )
    return patch(verts, kind, u, 0.65 + 0.34 * s)


def ear(rng, o, axis, droop, grade):
    # A gentle curve under the weight of the ripe grain, with a staggered pair
    # of seams. The filled middle of the head is wider than its two ends.
    count = (14, 12, 10)[grade]
    total = rng.uniform(0.123, 0.159)
    awn = rng.uniform(0.051, 0.102)
    beta = rng.uniform(-1.1, 1.1)

    def spine(s):
        return o + total * (s * axis + (0.5 * s * s) * droop)

    p = np.linspace(0.0, 1.06, 5)[:, None]
    spine_mesh = stalk(spine(p), np.linspace(0.0031, 0.0011, len(p)), 4 - grade // 2, 4)
    head = [spine_mesh]
    for i in range(count):
        u = (i + rng.uniform(-0.041, 0.041)) / count
        face = beta + np.pi * i + u * 0.88 + rng.uniform(-0.12, 0.12)
        scale = np.interp(u, [0.0, 0.26, 0.68, 1.0], [0.75, 1.0, 0.847, 0.31]) * rng.uniform(
            0.91, 1.13
        )
        along = unit(axis + u * droop)
        side = unit(np.cross(v([cos(face), 0.0, sin(face)]), along))
        front = np.cross(along, side)
        base = spine(u)
        # Each pair leans away at the rachis and back in again towards the tip.
        h = along * (0.019 + 0.013 * scale) + front * 0.015 * scale
        q = front * (0.002 + 0.0046 * scale)
        w = side * (0.0038 + 0.0061 * scale)
        if grade < 2:
            a = (v([0.0, 0.31, 0.67, 1.0]) if grade == 0 else v([0.0, 0.47, 1.0]))[:, None]
            r = (v([0.17, 1.0, 0.89, 0.12]) if grade == 0 else v([0.16, 1.0, 0.11]))[:, None]
            phi = tau * np.arange(5 if grade == 0 else 4) / (5 if grade == 0 else 4)
            axis2 = base + h * a + q * (2.0 * a * (1.0 - a))
            bulge = q * np.cos(phi)[:, None] + w * np.sin(phi)[:, None]
            head.append(patch(axis2[:, None] + r[:, :, None] * bulge, 5, a, 0.34 + 0.61 * a, True))
            # Convex glumes meeting in a narrow V. They reach slightly beyond
            # the filled grain. Awn starts at exactly the uppermost vertex.
            for sign in (-1, 1):
                along_husk = h * rng.uniform(1.04, 1.26) + w * (sign * 0.48)
                if grade == 0:
                    t = v([0.0, 0.31, 0.69, 1.0])[:, None]
                    e = v([-1.0, 0.0, 1.0])[None, :]
                    half = v([0.31, 1.0, 0.81, 0.06])[:, None]
                    crown = base + t * along_husk + q * (0.15 + 0.93 * np.sin(np.pi * t))
                    strip = (
                        crown[:, None]
                        + (e * half)[:, :, None] * (w * 0.61 - sign * 0.43 * q)
                        - (0.371 * e * e * half)[:, :, None] * q
                    )
                    head.append(patch(strip, 6, e, 0.39 + 0.55 * t))
                    tip = crown[-1]
                else:
                    tip = base + along_husk + 0.27 * q
                    c = base + 0.47 * along_husk + q * 1.1
                    head.append(
                        patch(
                            v(
                                [
                                    [base - w * 0.14, base + w * 0.14],
                                    [c - w * 0.58, c + w * 0.58],
                                    [tip - w * 0.04, tip + w * 0.04],
                                ]
                            ),
                            6,
                            v([-1.0, 1.0]),
                            v([[0.41], [0.79], [0.95]]),
                        )
                    )
                # A rolled edge catches the sun. Keep the bristle below two
                # millimetres yet give it a chance at full film resolution.
                if sign == 1 or (grade == 0 and (i + 1) % 3):
                    a = tip + awn * rng.uniform(0.73, 1.12) * (
                        unit(along + droop * 0.19 + front * 0.169 + side * 0.061 * sign)
                    )
                    head.append(strand(tip, a, front, 0.00117))
                elif grade == 0:
                    head.append(
                        strand(tip, tip + (along + side * sign * 0.18) * 0.019, front, 0.001)
                    )
        else:
            c = base + h * 0.49 + q * 0.5
            tip = base + h
            ring = c + v([-q, w, q, -w])
            pts = v([base, *ring, tip, tip + (along + 0.187 * front) * awn])
            idx = [0, 1, 2, 0, 2, 3, 0, 3, 4, 0, 4, 1, 1, 5, 2, 2, 5, 3, 3, 5, 4, 4, 5, 1, 3, 5, 6]
            uv = v([[5.0, k] for k in (0.0, 0.58, 0.61, 0.58, 0.62, 1.0, 1.0)])
            head.append(
                Shape(pts, idx, uv=uv, ambient=v([0.36, 0.71, 0.67, 0.91, 0.65, 0.95, 1.0]))
            )
    return head


@lru_cache(None)
def wheat(grade, seed):
    rng = np.random.default_rng(4130 + seed)
    h = rng.uniform(0.658, 0.787)
    angle = rng.uniform(-0.14, 0.14)
    lean = rng.uniform(0.026, 0.149) + (0.107 if seed % 8 == 0 else 0.0)

    def culm(u):
        return (
            u * v([angle, h, 0.0])
            + u**2 * v([0.0, 0.0, 0.04])
            + u**3 * v([lean, -lean * 0.226, -0.033])
        )

    axis = unit(culm(1.0) - culm(0.969))
    droop = v([lean * 1.62, -lean * 0.617, -0.063])
    joints = v([0.164, 0.389, 0.637, 0.749]) + rng.uniform(-0.044, 0.039, 4)
    joints[-1] += 0.042
    pieces = []
    if grade == 0:
        t = np.sort(np.r_[0.0, joints - 0.018, joints - 0.009, joints, joints + 0.021, 1.0])[
            :, None
        ]
        # Distinct darker node just at the base of each leaf sheath.
        swelling = 0.0019 * np.max(np.exp(-(((t - joints + 0.006) / 0.011) ** 2)), axis=1)
    else:
        t = np.r_[0.0, joints, 1.0][:, None]
        swelling = 0.0
    pieces.append(stalk(culm(t), 0.00472 - 0.00217 * t.ravel() + swelling, 5 if grade == 0 else 3))
    phi = rng.uniform(0.0, tau)
    for i, where in enumerate(joints):
        if i == 0 and grade == 2:
            continue
        angle_phi = phi + 0.14 * i + np.pi * i + rng.uniform(-0.44, 0.44)
        length = (0.31, 0.38, 0.26, 0.18)[i] * rng.uniform(0.77, 1.15)
        bend = (3.47, 2.7, 1.91, 1.03)[i] * rng.uniform(0.71, 1.21)
        w = (0.0119, 0.0132, 0.0113, 0.0091)[i]
        pieces.append(leaf(culm(where), angle_phi, length, bend, w, grade, 2 + (i > 1)))
        if grade == 0:
            b = 0.0063 - 0.0023 * where
            pieces.append(
                stalk(
                    culm(where + v([[-0.011], [-0.004], [0.028]])),
                    [b, b + 0.00068, b - 0.0002],
                    5,
                    1,
                )
            )
    pieces.extend(ear(rng, culm(1.0), axis, droop, grade))
    plant = join(*pieces)
    y = plant.data[:, 1]
    plant.data[:, 8] *= np.clip(0.08 + 0.914 * y / h, 0.11, 1.0)
    return plant


@lru_cache(None)
def verge(seed, stem):
    """Short seedling grass and broken internodes along the worn edges."""
    rng = np.random.default_rng(seed)
    pieces = []
    for i in range(7 if stem else 10):
        p = rng.normal(0.0, 0.019, 3)
        p[1] = 0.0
        az = i * 2.39
        if stem:
            h = rng.uniform(0.043, 0.165)
            c = p + h * v([0.27 * cos(az), 1.0, 0.27 * sin(az)])
            pieces.append(stalk(v([p, c]), [0.0041, 0.0032], 3, 9))
            if i % 2 == 0:
                pieces.append(leaf(p, az, 0.161, 3.8, 0.008, 1, 9))
        else:
            pieces.append(
                leaf(p, az, rng.uniform(0.102, 0.281), rng.uniform(1.19, 3.6), 0.0091, 1, 8)
            )
    return join(*pieces)


@lru_cache(None)
def poppy(seed):
    """A few wild poppies and nodding buds at the field boundary."""
    rng = np.random.default_rng(seed)
    pieces = []
    for i in range(3):
        h = rng.uniform(0.274, 0.527)
        a = i * 2.39
        axis = v([0.073 * cos(a), 0.0, 0.073 * sin(a)])
        root = axis * 0.22
        d = v([0.0, h, 0.0])
        top = axis + d
        pieces.append(
            stalk(
                v([root, axis * 0.51 + d * 0.38, axis * 0.94 + d * 0.77, top]),
                [0.0026, 0.0023, 0.0019, 0.0017],
                4,
                8,
            )
        )
        for k in range(3):
            pieces.append(leaf(root + d * 0.08 * k, a + k, 0.119, 1.3, 0.011, 2, 8))
        tilt = rng.uniform(0.4, 1.18)
        up = v([0.0, cos(tilt), sin(tilt)])
        side = v([0.0, -sin(tilt), cos(tilt)])
        for k in range(4):
            u = np.linspace(0.0, 1.0, 4)[:, None]
            w = np.linspace(-1.0, 1.0, 7)[None, :]
            direction = a + k * np.pi * 0.5 + w * 1.07
            radial = (
                np.cos(direction)[:, :, None] * v([1.0, 0.0, 0.0])
                + np.sin(direction)[:, :, None] * side
            )
            span = u * (0.034 - 0.006 * w * w) * rng.uniform(0.83, 1.08)
            rise = u * (
                0.009
                + 0.009 * np.sin(u * 2.713)
                + 0.006 * w * w
                + 0.002 * np.cos(w * 9.17 + a)
                + 0.006 * (k % 2)
            )
            petals = top + span[:, :, None] * radial + rise[:, :, None] * up
            pieces.append(patch(petals, 10, u, 0.4 + 0.59 * u))
        pieces.append(
            stalk(v([top, top + up * 0.012, top + up * 0.016]), [0.004, 0.008, 0.0], 7, 11)
        )
    return join(*pieces)


def litter(s, heights, rng, sign):
    """Dry splinters and loose pairs of husks embedded in the earthen track."""
    for i in range(5):
        length = rng.uniform(0.093, 0.183)
        p = v(
            [
                [-0.5 * length, -0.002, 0.0],
                [0.063 * length, 0.002, 0.001],
                [0.5 * length, -0.001, 0.002],
            ]
        )
        pieces = [stalk(p, [0.0029, 0.0038, 0.0032], 4, 9, 0.64)]
        if i % 2 == 0:
            p = v(
                [
                    [-0.041, 0.001, 0.006],
                    [-0.021, 0.003, 0.008],
                    [0.013, 0.011, 0.019],
                    [0.056, -0.003, 0.027],
                ]
            )
            a = v([0.0, 0.062, 0.998]) * v([0.0013, 0.0043, 0.0041, 0.00031])[:, None]
            pieces.append(patch(np.stack([p - a, p + a], axis=1), 9, 0.0, 0.59))
        n = 69
        x = rng.uniform(1.27, 15.61, n)
        verge = boundary(x, sign > 0.0)
        z = sign * (0.16 + (verge - 0.14) * rng.power(2.16, n) + rng.normal(0.0, 0.051, n))
        bank, cliff = heights(x, z)
        poses = series(
            np.c_[x, bank + 0.001, z], rng.uniform(0.24, 1.19, n), rng.uniform(-1.694, 1.67, n)
        )
        material = np.tile(mat("b28a54", 0.019, 0.739, wear=0.342, kind=210), (n, 1))
        material[:, :3] *= rng.uniform(0.376, 1.12, (n, 1))
        mo = np.c_[rng.uniform(0.0, tau, n), cliff + 0.001, np.zeros(n), rng.random(n)]
        s.add(join(*pieces), poses, material, extra=mo)


def boundary(x, near):
    if near:
        return 1.63 + 0.177 * np.sin(1.26 * x + 0.782) + 0.062 * np.cos(6.11 * x)
    return (
        0.69
        + 0.099 * np.sin(1.76 * x)
        + 0.081 * np.cos(3.43 * x - 0.31)
        + 0.046 * np.sin(11.641 * x)
    )


def sow(s, heights, rng, mesh, x, z, size, tint, ripe, spring):
    bank, cliff = heights(x, z)
    # Let the buried few centimetres ride the original and the unfolded banks.
    buried = np.minimum(0.024, 0.043 * size)
    poses = series(np.c_[x, bank - buried, z], size, rng.uniform(0.0, tau, len(x)))
    material = np.tile(mat("ddaf4d", 0.019, 0.594, wear=0.214, kind=210), (len(x), 1))
    material[:, :3] = tint
    material[:, 8] = ripe
    motion = np.column_stack(
        (
            rng.uniform(0.0, tau, len(x)),
            cliff - buried,
            rng.uniform(0.72, 1.27, len(x)) * spring,
            rng.random(len(x)),
        )
    )
    s.add(mesh, poses, material, extra=motion)


def grain(s, seed, heights):
    rng = np.random.default_rng(seed)
    for sign in (-1.0, 1.0):
        litter(s, heights, np.random.default_rng(seed + int(103 * sign)), sign)
    # Tufts of several tillers follow a hand-cut edge. Back rows can be lighter
    # geometrically as their heads are seen between nearer stalks or from above.
    for near in (False, True):
        sign = 1 if near else -1
        n = 895 if near else 1531
        x = rng.uniform(0.754, 17.4, n)
        depth = rng.uniform(-0.046, 1.683, n)
        counts = rng.integers(2, 5, n)
        x, depth = np.repeat(x, counts), np.repeat(depth, counts)
        n = len(x)
        x += rng.normal(0.0, 0.061, n)
        depth += rng.normal(0.0, 0.044, n)
        z = sign * (boundary(x, near) + depth)
        root = np.clip((x - 0.51 + 0.29 * np.cos(3.93 * z)) / 2.16, 0.0, 1.0)
        district = np.sin(1.671 * x + 3.41 * z) + 0.61 * np.cos(4.391 * x - 2.37 * z)
        ripe = np.clip(
            0.47
            + 0.27 * np.sin(1.417 * x - 4.1 * z)
            + 0.116 * district
            + rng.normal(0.0, 0.207, n),
            0.0,
            1.0,
        )
        size = (
            1.0
            + 0.081 * district
            + 0.094 * np.sin(x * 0.916 - z * 1.213)
            + rng.normal(0.0, 0.113, n)
        )
        size *= root * np.clip(0.846 + depth * 1.09, 0.47, 1.09)
        if near:
            # Leave two openings low in the frame to see the heel strike.
            size *= np.clip(
                0.468
                + 0.104 * np.sin(1.563 * x)
                + 0.041 * np.cos(x * 3.67)
                - 0.112 * np.exp(-(((x - 8.29) / 0.59) ** 2)),
                0.317,
                0.65,
            )
        keep = (size > 0.124) & (rng.random(n) > 0.071 + 0.04 * district)
        grade = (depth > 0.314).astype(int) + (depth > 1.036).astype(int)
        # A few broken ears outside the row and occasional shoots in the gaps.
        grade = np.where(size < 0.301, 2, grade)
        grade = np.where(
            (x > 14.71) | (s.small & (grade == 0) & (depth > 0.119)), np.maximum(1, grade), grade
        )
        green = v(mat("c9b269"))[:3]
        honey = v(mat("e1a239"))[:3]
        straw = v(mat("f2cd84"))[:3]
        blend = np.clip(0.308 + 0.144 * district + rng.uniform(-0.367, 0.44, n), 0.0, 1.0)[:, None]
        tint = green + (honey - green) * ripe[:, None]
        tint = (tint + (straw - tint) * blend) * rng.uniform(0.69, 1.096, (n, 1))
        seedling = rng.integers(0, 12, n)
        for g in (0, 1, 2):
            for i in range(12):
                selected = keep & (grade == g) & (seedling == i)
                if selected.any():
                    sow(
                        s,
                        heights,
                        rng,
                        wheat(g, i),
                        x[selected],
                        z[selected],
                        size[selected],
                        tint[selected],
                        ripe[selected],
                        1.0,
                    )

        for i, col in enumerate(("a79a45", "b99755", "718542", "7c8a47", "9ba24e", "aec250")):
            bloom = i > 3
            n = 16 if bloom else (86 if near else 112)
            x = rng.uniform(1.03, 15.2, n)
            offset = rng.uniform(-0.118, 0.22, n) if bloom else rng.uniform(-0.211, 0.171, n)
            z = sign * np.maximum(0.383, boundary(x, near) + offset)
            size = rng.uniform(0.471, 1.34, n) * np.clip((x - 0.41) / 1.93, 0.071, 1.0)
            if near:
                size *= 0.66
            tint = v(mat(col))[:3] * rng.uniform(0.43, 0.88, (n, 1))
            shape = poppy(i) if bloom else verge(67 + i, i % 2 == 1)
            sow(s, heights, rng, shape, x, z, size, tint, rng.uniform(0.0, 1.0, n), 0.85)
