"""Survey and road geometry for the launch site, in local metres.

The two centre lines meeting the detailed platform are (0, 55) pointing
south and (-44, 33) pointing southwest. Their crowns are at datum zero.
"""

from functools import lru_cache

import numpy as np
from scipy.spatial import Delaunay, cKDTree

from form import Shape, gridcols, mat
from space import I, unit, v

SEA = -3.18
# (x,z, width,depth) with the long side of the assembly hall north-south.
PLOTS = (
    (-342.0, -178.0, 165.0, 166.0),
    (214.0, -122.0, 121.0, 145.0),
    (-272.0, 207.0, 192.0, 116.0),
    (0.0, 512.0, 216.0, 172.0),
    (-625.0, 110.0, 139.0, 104.0),
    (214.0, 197.0, 112.0, 95.0),
)


def ease(a, b, x):
    t = np.clip((x - a) / (b - a), 0.0, 1.0)
    return t * t * (3.0 - 2.0 * t)


def grain(x, z, wavelength, phase=0.0):
    """Continuous, non-repeating low-frequency undulation at the requested scale."""
    a = x / wavelength + phase
    b = z / wavelength - 0.781 * phase
    return (
        0.409 * np.sin(0.918 * a + 0.53 * b)
        + 0.317 * np.sin(1.337 * b - 0.619 * a + 0.743)
        + 0.226 * np.sin(1.939 * a - 0.17 * b - 1.631)
        + 0.137 * np.cos(1.793 * b + 0.915 * a - 0.27)
    )


def boundary(x, z):
    # The seaward face is broken by a mangrove-lined inlet. Locations are
    # invented for the film rather than reconstructed from a real launch site.
    along = 0.919 * x - 0.394 * z
    cross = 0.394 * x + 0.919 * z
    shore = (
        cross
        + 621.0
        + 98.0 * np.sin(0.00471 * along + 0.419)
        + 43.0 * np.sin(0.01037 * along - 0.761)
        + 21.0 * np.sin(0.0231 * along + 0.97)
        + 6.0 * grain(x, z, 9.3)
        + 2.7 * grain(x, z, 3.8, 1.3)
    )
    bend = (
        432.0
        + 56.0 * np.sin(0.0092 * z + 0.67)
        + 64.0 * np.sin(0.00339 * z - 0.192)
        + 17.0 * np.sin(0.0213 * z + 2.6)
    )
    delta = ease(457.0, 0.0, shore)
    width = 32.0 + 11.8 * np.sin(0.0171 * z + 0.827) + 97.0 * delta
    estuary = np.abs(x - bend) - width + 6.17 * grain(x, z, 7.36, 8.7)
    west = np.abs(x + 203.0 - 57.0 * np.sin(z * 0.023) - 73.0 * np.sin(z * 0.012 + 1.36))
    tidal = west - 16.0 - 16.0 * np.cos(z * 0.0229) + 7.0 * grain(x, z, 5.6)
    creek = np.maximum(z + 248.0 + 21.0 * np.sin(0.014 * x), tidal)
    pond = 57.0 * (np.hypot((x + 87.0 + 0.32 * z) / 95.0, (z + 343.0) / 57.0) - 1.0)
    estuary = np.minimum(estuary, np.minimum(creek, pond + 11.0 * grain(x, z, 5.33)))
    # An island divides the inlet. Low sandy tips catch the surf.
    island = 68.0 * (1.0 - np.hypot((x - bend + 17.0) / 51.0, (z + 897.0) / 189.0))
    water = np.maximum(np.minimum(shore, estuary), island + 5.0 * grain(x, z, 8.1))
    return shore, water


def rounded(controls, radius=18.0, closed=False):
    """Round each corner with a quadratic arc, then resample by chainage."""
    p = v(controls)
    out = []
    for i, b in enumerate(p):
        if not closed and (i == 0 or i == len(p) - 1):
            out.append(b)
            continue
        a = p[i - 1] - b
        c = p[(i + 1) % len(p)] - b
        span = min(radius, 0.42 * np.linalg.norm(a), 0.42 * np.linalg.norm(c))
        a, c = unit(a) * span, unit(c) * span
        for t in np.linspace(0.0, 1.0, 15):
            out.append(b + a * (1.0 - t) ** 2 + c * t * t)
    if closed:
        out.append(out[0])
    path = v(out)
    step = np.linalg.norm(np.diff(path, axis=0), axis=-1)
    run = np.r_[0.0, np.cumsum(step)]
    s = np.linspace(0.0, run[-1], 1 + int(np.ceil(run[-1] / 2.31)), dtype="f")
    p = v([np.interp(s, run, y) for y in path.T]).T
    tangent = unit(np.gradient(p, axis=0))
    if closed:
        tangent[0] = tangent[-1] = unit(tangent[0] + tangent[-1])
    normal = np.column_stack([tangent[:, 1], -tangent[:, 0]])
    return p, normal, s


def routes():
    # width, elevation, class (1 service, 2 assembly, 3 perimeter, 4 access),
    # turn radii, control polygon. Crossing surfaces have millimetric offsets.
    yield 13.2, 0.0, 2, 47.0, [(0, 55), (0, 441)]
    yield (
        7.4,
        0.0,
        1,
        39.0,
        [(-44, 33), (-156, 117), (-327, 117), (-455, 84), (-556, 84), (-559, 84)],
    )
    yield (
        6.4,
        -0.038,
        3,
        44.0,
        [
            (-119, -138),
            (99, -138),
            (127, -101),
            (127, 64),
            (94, 104),
            (-65, 104),
            (-135, 65),
            (-135, -91),
        ],
    )
    yield 9.6, -0.057, 4, 36.0, [(-135, -76), (-223, -76), (-255, -112), (-282, -112)]
    yield 6.9, -0.055, 1, 23.0, [(-206, -76), (-206, 117)]
    yield 6.7, -0.064, 1, 40.0, [(-273, 117), (-273, 173)]
    yield 6.8, -0.061, 4, 28.0, [(0, 265), (-104, 265), (-145, 221), (-200, 221)]
    yield 7.4, -0.046, 4, 27.0, [(127, -82), (174, -82)]
    yield 5.2, -0.057, 3, 18.0, [(123, 69), (163, 98), (170, 151), (201, 170)]
    yield 7.7, -0.043, 1, 44.0, [(0, 347), (182, 347), (216, 311), (216, 231)]
    yield (
        6.3,
        -0.041,
        1,
        38.0,
        [(-635, 126), (-672, 245), (-653, 334), (-588, 404), (-314, 441), (-213, 477), (-93, 477)],
    )
    yield (
        9.1,
        -0.027,
        4,
        43.0,
        [
            (0, 585),
            (0, 744),
            (-116, 834),
            (-336, 860),
            (-476, 976),
            (-655, 1030),
            (-1054, 1010),
            (-1751, 1239),
        ],
    )


class Site:
    def __init__(self):
        self.lines = []
        for w, y, k, r, points in routes():
            p, n, s = rounded(points, r, len(points) == 8 and w == 6.4)
            self.lines.append((p, n, s, w, y, k))
        pts = np.concatenate([p for p, *_ in self.lines])
        self.tree = cKDTree(pts)
        self.width = np.concatenate([np.full(len(p), w * 0.5) for p, n, s, w, y, k in self.lines])

    def clearance(self, x, z):
        p = np.stack([x, z], axis=-1)
        dist, index = self.tree.query(p)
        lane = dist - self.width[index]
        edge = np.minimum(np.hypot(x, z) - 55.0, lane)
        for cx, cz, width, depth in PLOTS:
            d = np.maximum(abs(x - cx) - width * 0.5, abs(z - cz) - depth * 0.5)
            edge = np.minimum(edge, d)
        return edge

    def land(self, x, z):
        coast, water = boundary(x, z)
        radial = np.hypot(x, z)
        edge = self.clearance(x, z)
        high = grain(x, z, 61.0, 9.2)
        small = grain(x, z, 13.4, 1.8)
        hill = grain(x, z, 319.0, 3.8)
        grass = grain(x, z, 28.0, 4.7)
        finish = ease(3.2, 32.0, edge)
        # Reclaim service verges and gently pitch them into the grass.
        y = high * 1.36 + small * 0.31 + hill * 1.86 + grass * 0.16
        y += ease(411.0, 2420.0, radial) * (12.0 + 37.0 * hill + 6.0 * grain(x, z, 84.0, 5.11))
        y += 0.64 * ease(134.0, 302.0, radial)
        y = -0.18 + np.maximum(-2.31, y) * finish * ease(55.0, 132.0, radial)
        bank = SEA + np.clip(water * 0.117, -6.0, 3.2) + 0.18 * small
        y = np.where(
            water < 0.0, bank, (1.0 - ease(1.0, 57.0, water)) * bank + ease(1.0, 57.0, water) * y
        )
        # The forest edge follows the creeks, with broad mown firebreaks.
        forest = ease(3.0, 32.0, edge) * ease(4.0, 29.0, water)
        clearing = radial + 31.0 * high + 48.0 * grass + 11.0 * small
        forest *= ease(149.0, 236.0, clearing)
        forest *= ease(-0.39, 0.28, grass + high * 0.62 + small * 0.44 + 0.19)
        forest = np.minimum(1.0, forest * (1.16 + 0.63 * ease(180.0, 440.0, radial)))
        return y, coast, water, forest, edge


@lru_cache(None)
def site():
    return Site()


def sample_area(xrange, zrange, step, rng):
    x, z = np.meshgrid(np.arange(*xrange, step, dtype="f"), np.arange(*zrange, step, dtype="f"))
    p = np.stack([x.ravel(), z.ravel()], axis=-1)
    return p + rng.uniform(-0.39, 0.39, p.shape) * step


def grade(s, plan, cast=None):
    rng = np.random.default_rng(53771)
    pts = []
    inner = 0.0
    for r, step in [(195, 2.77), (491, 6.51), (1091, 14.4), (2024, 31.0), (4490, 91.0)]:
        q = sample_area((-r, r), (-r, r), step, rng)
        keep = np.max(abs(q), axis=1) >= inner
        pts.append(q[keep])
        inner = r
    # Resolve the full perimeter of the wet banks and the seaward sand bars.
    q = sample_area((-1365, 1365), (-1710, 850), 5.41, rng)
    pts.append(q[np.abs(boundary(q[:, 0], q[:, 1])[1]) < 42.0])
    for p, n, survey, w, *_ in plan.lines:
        pts.extend([p + n * d for d in (-0.5 * w - 2.42, 0.5 * w + 2.42)])
    for cx, cz, w, d in PLOTS:
        a = np.linspace(-0.5 * w, 0.5 * w, int(w / 4.5))
        b = np.linspace(-0.5 * d, 0.5 * d, int(d / 4.5))
        for sign in (-1, 1):
            pts.extend(
                [
                    np.column_stack([cx + a, cz + 0 * a + sign * d * 0.5]),
                    np.column_stack([cx + b * 0 + sign * w * 0.5, cz + b]),
                ]
            )
    angle = np.linspace(0.0, 2.0 * np.pi, 280, endpoint=False)
    ring = np.column_stack([np.cos(angle), np.sin(angle)])
    for r in (55.0, 56.1, 6640.0, 10032.0, 16044.0, 30000.0, 60000.0):
        pts.append(ring * r)
    pts = np.unique(np.round(np.concatenate(pts), 3), axis=0)
    x, z = pts.T
    h, coast, wet, forest, edge = plan.land(x, z)
    faces = Delaunay(pts).simplices[:, ::-1]
    terrain = faces[np.max(h[faces], axis=1) > SEA - 0.35]
    flooded = faces[np.min(h[faces], axis=1) < SEA + 0.35]
    pos = np.column_stack([x, h, z])
    uv = np.column_stack([np.clip(wet, -171.0, 741.0), forest])
    ditch = 1.0 - 0.39 * ease(2.2, -0.2, edge) * ease(55.0, 59.0, np.hypot(x, z))
    sun = 1.0 if cast is None else cast(x, z)
    ditch *= sun
    s.add(Shape(pos, terrain, uv=uv, ambient=ditch), I, mat("658040", 0, 0.86, wear=0, kind=500))
    uv = np.column_stack([wet, coast])
    pos[:, 1] = SEA
    s.add(
        Shape(pos, flooded, n=np.tile([0, 1, 0], (len(pos), 1)), uv=uv, ambient=sun),
        I,
        mat("104751", 0, 0.32, wear=0, kind=501),
    )


def lanes(s, plan, cast=None):
    for p, n, run, w, y, k in plan.lines:
        half = w * 0.5
        u = v([-half - 1.43, -half - 0.22, -half, 0.0, half, half + 0.22, half + 1.43])
        h = v([-0.262, y - 0.131, y - 0.037, y, y - 0.037, y - 0.131, -0.262])
        q = p[:, None] + n[:, None] * u[None, :, None]
        xyz = np.stack([q[..., 0], 0.0 * q[..., 0] + h, q[..., 1]], axis=-1)
        st = np.stack(np.broadcast_arrays(u, run[:, None]), axis=-1)
        sun = 1.0 if cast is None else cast(xyz[..., 0], xyz[..., 2])
        s.add(
            Shape(xyz, gridcols(len(u), len(p))[:, ::-1], uv=st, ambient=sun),
            I,
            mat("63666b", 0, 0.83, wear=0, kind=505, p1=half, p2=k),
        )
    for j, (cx, cz, w, d) in enumerate(PLOTS):
        x, z = np.meshgrid(
            np.linspace(-w * 0.5, w * 0.5, int(w * 0.11)),
            np.linspace(-d * 0.5, d * 0.5, int(d * 0.11)),
        )
        xyz = np.stack([cx + x, 0.0 * x + 0.041, cz + z], axis=-1)
        st = np.stack([x, z], axis=-1)
        sun = 1.0 if cast is None else cast(xyz[..., 0], xyz[..., 2])
        s.add(
            Shape(xyz, gridcols(x.shape[1], x.shape[0])[:, ::-1], uv=st, ambient=sun),
            I,
            mat("8a8b86", 0, 0.69, wear=0, kind=506, p1=w, p2=d),
        )


def intersections(plan):
    """Survey local junctions, returning each outgoing centreline once."""
    for i, (p, n, length, w, y, k) in enumerate(plan.lines):
        for j, (q, m, other, b, h, kind) in enumerate(plan.lines):
            if j <= i:
                continue
            distance, index = cKDTree(q).query(p)
            a = distance.argmin()
            if distance[a] > 0.5 * (w + b):
                continue
            c = index[a]
            origin = (p[a] + q[c]) * 0.5
            arms = []
            for point, normal, u, width in ((p, n, a, w), (q, m, c, b)):
                tangent = v([-normal[u, 1], normal[u, 0]])
                for sign in (-1, 1):
                    if u + sign < 0 or u + sign >= len(point):
                        continue
                    ray = tangent * sign
                    arms.append((np.arctan2(ray[1], ray[0]), ray, 0.5 * width))
            arms.sort(key=lambda t: t[0])
            yield origin, arms


def junctions(s, plan, cast=None):
    # A radiused asphalt fillet follows the pair of nearest outer kerbs.
    # Avoid thin discontinuities at apron offsets and at tee junctions.
    material = mat("4c5157", 0, 0.82, wear=0, kind=510, p1=2048.0, p2=5.0)
    for center, arms in intersections(plan):
        for i, (a, u, w) in enumerate(arms):
            b, vv, r = arms[(i + 1) % len(arms)]
            angle = (b - a) % (2.0 * np.pi)
            if angle > 2.65 or angle < 0.619:
                continue
            left = center + v([-u[1], u[0]]) * w
            right = center + v([vv[1], -vv[0]]) * r
            length = np.linalg.solve(np.stack([u, -vv], axis=1), right - left)
            t = left + u * length[0]
            radii = min(7.5, max(2.4, (np.pi - angle) * 3.79))
            l = t + u * radii
            end = t + vv * radii
            q = np.linspace(0.0, 1.0, 11)[:, None]
            path = (1.0 - q) ** 2 * l + 2.0 * q * (1.0 - q) * t + q * q * end
            border = np.r_[
                [center],
                [(l + center) * 0.5 + u * 0.48 * radii],
                path,
                [(end + center) * 0.5 + vv * 0.48 * radii],
            ]
            x, z = border.T
            pos = np.column_stack([x, np.full(len(x), -0.107), z])
            ids = [(0, j + 1, j) for j in range(1, len(x) - 1)]
            sun = 1.0 if cast is None else cast(x, z)
            s.add(Shape(pos, ids, uv=border, ambient=sun), I, material)
