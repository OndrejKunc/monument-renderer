"""Broken faces in the debris field of the final lunar approach.

The large blocks are cut by joint planes, chipped at the corners, then
fractured a second time along their exposed edges. Smaller fragments form
streaks radiating away from the same falls. The substrate is the actual
triangulated field, which is not the analytic height field on its own.
"""

from functools import lru_cache
from math import tau

import numpy as np
from monument.geometry import Shape, join, mat
from monument.space import series, unit
from scipy.spatial import HalfspaceIntersection


@lru_cache(maxsize=24)
def shard(seed, level):
    rng = np.random.default_rng(11641 + seed)
    # Opposing fracture planes and sheared edges. Avoid rounding off
    # every corner equally. Several of the planes miss the stone.
    base = np.concatenate((np.eye(3), -np.eye(3)))
    tilt = 0.59 * np.sin(seed * 4.12)
    base[:, 0] += base[:, 1] * tilt
    base += rng.uniform(-0.331, 0.331, base.shape)
    extra = rng.normal(0.0, 1.0, ((6, 11, 14)[level], 3))
    normal = np.concatenate((base, extra))
    normal /= np.linalg.norm(normal, axis=1)[:, None]
    reach = np.r_[rng.uniform(0.73, 1.09, 6), rng.uniform(0.521, 1.08, len(extra))]
    points = HalfspaceIntersection(np.c_[normal, -reach], np.zeros(3)).intersections
    active = np.abs(normal @ points.T - reach[:, None]) < 1.0e-6
    span = np.ptp(points, axis=0)
    face_n = unit(normal * span)
    outward = unit(active.T @ face_n)
    points -= 0.49 * (points.max(axis=0) + points.min(axis=0))
    points /= np.amax(np.abs(points), axis=0)
    # Bevelled corners are shared by all faces. Another cut is sampled
    # on the longest edges, common to both sides of that edge.
    outer = points * rng.uniform(0.964, 0.998, (len(points), 1))
    marks = {}

    def midpoint(i, j):
        key = tuple(sorted((i, j)))
        if key not in marks:
            a = rng.uniform(0.26, 0.71)
            b = 0.008 if rng.random() < 0.57 else 0.069
            marks[key] = (
                (1.0 - a) * points[i] + a * points[j],
                ((1.0 - a) * outer[i] + a * outer[j]) * (1.0 - b),
                unit(outward[i] + outward[j]),
            )
        return marks[key]

    parts = []
    for n, mask in zip(face_n, active):
        if not mask.any():
            continue
        indices = np.flatnonzero(mask)
        center = np.mean(points[mask], axis=0)
        first = points[indices[0]] - center
        other = np.cross(n, first)
        loop = indices[
            np.argsort(np.arctan2((points[mask] - center) @ other, (points[mask] - center) @ first))
        ]
        ring = []
        for i, j in zip(loop, np.roll(loop, -1)):
            ring.append((points[i], outer[i], outward[i]))
            if level >= 2 and np.linalg.norm(points[j] - points[i]) > 0.71:
                ring.append(midpoint(i, j))
        original, boundary, directions = (np.stack(r) for r in zip(*ring))
        count = len(ring)
        k = np.arange(count, dtype=int)
        k1 = (k + 1) % count
        face = unit(np.cross(original[1] - original[0], center - original[0]))
        if np.dot(face, n) < 0.0:
            face = -face
        if level == 0:
            pts = original
            normals = unit(0.857 * face + 0.143 * directions)
            seams = np.zeros(count)
            ids = np.c_[k[1:-1] * 0, k[1:-1], k[2:]]
        else:
            amount = rng.uniform(0.563, 0.776, (count, 1))
            inner = center + amount * (original - center)
            inner *= rng.uniform(0.989, 1.011, (count, 1))
            pts = np.concatenate((center[None], inner, boundary))
            normals = np.concatenate(
                (
                    face[None],
                    unit(0.939 * face + 0.061 * directions),
                    unit(0.387 * face + 0.613 * directions),
                )
            )
            seams = np.r_[np.zeros(count + 1), np.ones(count)]
            ids = np.concatenate(
                (
                    np.c_[k * 0, k + 1, k1 + 1],
                    np.c_[k + 1, k + count + 1, k1 + 1],
                    np.c_[k1 + 1, k + count + 1, k1 + count + 1],
                )
            )
        uv = np.c_[seams, np.full(len(seams), rng.uniform(-1.0, 1.0))]
        parts.append(Shape(pts, ids, normals, uv))
    return join(*parts)


def surface_height(xs, zs, y, x, z):
    """Match Monument gridcols exactly, including its diagonal."""
    i = np.clip(np.searchsorted(xs, x) - 1, 0, len(xs) - 2)
    j = np.clip(np.searchsorted(-zs, -z) - 1, 0, len(zs) - 2)
    u = (x - xs[i]) / (xs[i + 1] - xs[i])
    v = (z - zs[j]) / (zs[j + 1] - zs[j])
    p = np.maximum(u, v)
    q = np.minimum(u, v)
    opposite = np.where(u > v, y[j, i + 1], y[j + 1, i])
    return (1.0 - p) * y[j, i] + (p - q) * opposite + q * y[j + 1, i + 1]


def field(seed):
    """Scatter the basalt, then splinter it into successively smaller falls."""
    rng = np.random.default_rng(seed)
    chunks = []
    for count, nominal, z0, z1 in (
        (57, 0.318, -16.31, -3.04),
        (158, 0.124, -7.13, -1.03),
        (371, 0.072, -5.7, 2.38),
        (682, 0.036, -3.42, 1.731),
        (1263, 0.015, -4.41, 1.38),
        (1117, 0.0067, -1.683, 1.4),
    ):
        z = rng.uniform(z0, z1, count)
        x = 2.673 - 0.167 * z + rng.uniform(-1.0, 1.0, count) * (6.412 - 0.446 * z)
        r = nominal * rng.uniform(0.49, 1.38, count)
        chunks.append(np.c_[x, z, r, rng.uniform(0.0, tau, count)])
    # A broken face in the wall and smaller angular blocks at its feet.
    chunks.append(
        np.array(
            [
                [-2.418, -3.327, 0.674, 0.91],
                [-2.08, -3.187, 0.381, 0.871],
                [1.32, -5.741, 0.387, 1.39],
                [6.26, -2.16, 0.311, 5.63],
                [6.012, -2.073, 0.203, 5.218],
                [3.77, -1.385, 0.145, 3.717],
                [4.83, -0.718, 0.053, 2.57],
                [5.131, 0.51, 0.039, 0.16],
            ]
        )
    )
    x, z, r, angle = np.concatenate(chunks).T
    # Neighbouring fragments from the same shatter cone stay aligned.
    large = np.flatnonzero((r > 0.021) & (rng.random(len(r)) < 0.682))
    i = np.repeat(large, rng.integers(3, 10, len(large)))
    az = angle[i] + rng.normal(0.0, 0.681, len(i))
    dist = r[i] * (1.1 + rng.pareto(2.17, len(i)).clip(0, 6) * 1.51)
    x = np.r_[x, x[i] + dist * np.cos(az)]
    z = np.r_[z, z[i] + dist * np.sin(az)]
    r = np.r_[r, r[i] * rng.uniform(0.07, 0.53, len(i)) ** 1.29]
    angle = np.r_[angle, angle[i] + rng.normal(0.0, 0.409, len(i))]
    rx = r * rng.uniform(0.831, 1.461, len(r))
    ry = r * rng.uniform(0.311, 1.02, len(r))
    rz = r * rng.uniform(0.547, 0.996, len(r))
    # Clear the future footfalls and the unobstructed near-camera path.
    width = np.hypot(rx * np.sin(angle), rz * np.cos(angle))
    keep = (abs(z) > 0.24 + 1.423 * width + 0.044 * (z > 0)) & (r > 0.0029)
    keep &= (z < 0.0) | ((ry < 0.086) & (z < 2.117))
    keep &= (z > -26.0) & (np.abs(x - 2.37) < 8.6 - 0.977 * z)
    return np.c_[x, z, rx, ry, rz, angle][keep]


def debris(s, substrate):
    xp, zp, y, field_mesh = substrate
    x, z, rx, ry, rz, angle = field(20955).T
    rng = np.random.default_rng(6631)
    ground = surface_height(xp, zp, y, x, z)
    bury = rng.uniform(0.13, 0.41, len(x))
    origin = np.c_[x, ground - bury * ry, z]
    # Dense contact near the craters and softer darkening where fine
    # grains against a half-buried fragment are in permanent shade.
    ambient = field_mesh.data[:, 8].reshape(y.shape)
    size = 0.57 * rx + 0.43 * rz
    for i in np.flatnonzero(size > 0.029):
        span = 2.07 * max(rx[i], rz[i])
        i0, i1 = np.searchsorted(xp, [x[i] - span, x[i] + span])
        j0, j1 = np.searchsorted(-zp, [-z[i] - span, -z[i] + span])
        dx, dz = xp[None, i0:i1] - x[i], zp[j0:j1, None] - z[i]
        ca, sa = np.cos(angle[i]), np.sin(angle[i])
        radius = ((dx * ca - dz * sa) / rx[i]) ** 2 + ((dx * sa + dz * ca) / rz[i]) ** 2
        contact = 1.0 - 0.77 * np.exp(-0.913 * radius)
        a = ambient[j0:j1, i0:i1]
        np.minimum(a, contact, out=a)
    grade = (size > 0.041).astype(int) + (size > 0.136)
    if s.small:
        grade = np.minimum(grade, 1)
    family = rng.integers(0, 7, len(x))
    tint = rng.uniform(0.67, 1.29, len(x))
    transforms = series(origin, np.c_[rx, ry, rz], angle)
    for level in range(3):
        for j in range(7):
            ids = (grade == level) & (family == j)
            if not np.any(ids):
                continue
            mesh = shard(61 * level + j, level)
            color = ("675f5e", "797575", "504d51", "76767a", "5b5855", "686165", "5e5e67")[j]
            extra = np.c_[tint[ids], bury[ids], x[ids], z[ids]]
            s.add(
                mesh, transforms[ids], mat(color, 0.057, 0.893, wear=0.131, kind=249), extra=extra
            )
