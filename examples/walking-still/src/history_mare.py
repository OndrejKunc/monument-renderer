"""Regolith, scarps and a boot tread driven by the same clock as the foot rig.

The rim calculation is adapted from What Comes After Us (craft_mare).
A mirrored, lower crest is lit from the opposite side to match the Earth.
"""

from functools import lru_cache
from math import tau

import numpy as np
from monument.geometry import Shape, mat, surface
from monument.space import I, series, v
from scipy.ndimage import gaussian_filter, map_coordinates
from scipy.spatial import cKDTree

from history_ejecta import debris

# Reference x, lateral offset and forward axis of the planted right boot.
# The left mirrors this frame. Pressure, ejected grains and the ground grid
# must share the same last even on a camera move across the prints.
LAST = (0.336, 0.065975, 0.996304, 0.085894)


def fracture(x, z, seed):
    """Broken blocks in the wall of the primary crater.

    Across each seam the toe of one block meets the steep face of the
    next. Shear aligns the falls, but two faults never run parallel for
    the full length of the wall.
    """
    rng = np.random.default_rng(seed)
    points = rng.uniform((-341.0, -477.0), (315.0, 139.0), (1831, 2))
    uplift = rng.uniform(-0.74, 1.26, len(points))
    slope = rng.uniform((-0.193, -0.064), (0.221, 0.076), points.shape)
    q = np.stack((x, z), axis=-1).reshape(-1, 2)
    d, i = cKDTree(points).query(q, k=2)
    offset = q[:, None, :] - points[i]
    h = uplift[i] + np.sum(offset * slope[i], axis=-1)
    # Flat pads near the foot of the cliff accumulate talus.
    low, high = np.minimum(h[:, 0], h[:, 1]), np.maximum(h[:, 0], h[:, 1])
    seam = (d[:, 1] - d[:, 0]) / (1.071 + 0.603 * (high - low))
    weight = np.clip(0.561 + np.where(h[:, 0] > h[:, 1], 0.711, -0.711) * seam, 0.0, 1.0)
    return (low + (high - low) * weight).reshape(x.shape).astype("f")


@lru_cache(2)
def rim_field(small=False):
    rng = np.random.default_rng(413610)
    nx, nz = (837, 489) if small else (1347, 784)
    u = np.linspace(-211.0, 191.0, nx, dtype="f")[None, :]
    z = np.linspace(-21.0, -316.0, nz, dtype="f")[:, None]
    x = u + np.zeros_like(z)
    z = z + np.zeros_like(u)
    # Rim headwalls and ejecta from two successive impacts. The debris
    # crosses the ridge in narrow fans at right angles to the crest.
    ridge = np.zeros_like(z)
    w0 = rng.standard_normal((7, 321, 321), "f")

    def layer(i, x0, y0, r):
        return map_coordinates(w0[i], (x0 / r, y0 / r), mode="grid-wrap", order=1)

    variance = 5.1 * layer(0, x + 0.431 * z, 0.813 * z - 0.47 * x, 17.4)
    for j, (cx, cz, rx, rz, rise) in enumerate(
        [(7.0, 54.0, 137.0, 211.0, 26.7), (-53.0, -413.0, 228.0, 161.0, 39.1)]
    ):
        a, b = (x - cx) / rx, (z - cz) / rz
        d = np.hypot(a, b) + variance * 0.0031
        angle = np.arctan2(a, 0.001 - b)
        k = 1.0 + 0.293 * np.sin(7.31 * angle + 0.3) + 0.164 * np.sin(14.619 * angle + 0.79 * j)
        crest = rise * k * np.exp(-(np.abs((d - 1.0) / 0.17) ** 1.181))
        ridge += crest * (1.0 + variance * 0.018)
    fold = np.zeros_like(x)
    for i, (r, m) in enumerate(
        (
            (24.0, 4.71),
            (13.1, 2.614),
            (6.13, 1.22),
            (3.1, 0.69),
            (1.54, 0.317),
            (0.727, 0.16),
            (0.341, 0.069),
        )
    ):
        q = x + 0.31 * z + 0.094 * variance + 0.091 * fold
        k = z - 0.313 * x + 0.113 * fold
        fold += m * (0.716 - abs(layer(i, q, k, r)))
    attack = np.clip((-z - 24.0) / 53.0, 0.0, 1.0)
    ridge += fold * attack * 1.249
    # Faults run across the exposed face at different angles. A pair
    # of ridged fields gives each flank a comb of steep, brittle spurs.
    # The long-wavelength silhouettes still clear the limb of Earth.
    exposure = np.clip(ridge / 11.7, 0.0, 1.0) * attack
    warp = 1.67 * layer(1, x, z, 8.19) + 0.28 * layer(6, x, z, 1.341)
    fault = (x + 0.63 * z + 0.183 * fold) + warp
    chute = z - 0.57 * x + 0.13 * variance
    crack = layer(4, fault, chute * 0.37, 3.2)
    scar = layer(2, fault + 0.93 * crack, chute * 0.67, 1.41)
    chip = layer(5, x - 0.38 * z + 0.41 * scar, 0.357 * x + z, 0.619)
    shard = layer(3, x + 0.41 * z + 0.13 * scar, chute * 0.73, 0.343)
    spurs = 1.07 * (0.543 - np.abs(crack)) + 0.43 * (0.52 - np.abs(scar))
    ledges = ridge + spurs - 0.227 * x - 0.084 * z
    terraces = np.tanh(2.4 * np.sin(ledges * 2.71 + 0.51 * warp))
    blocks = fracture(1.63 * x + 0.63 * z + 0.39 * warp, 0.804 * z - 0.331 * x, 11381)
    ridge += exposure * (spurs + terraces * 0.16 + 1.312 * blocks)
    ridge += attack * (0.48 + 0.52 * exposure) * (0.191 * chip + 0.128 * shard)
    # Small superposed craters with a steeper inner wall. Work only on
    # their support for a dense field without a matrix of crater images.
    for i in range(833):
        cx = rng.uniform(-171.0, 177.0)
        cz = rng.uniform(-224.0, -51.0)
        r = min(11.9, 0.75 + rng.pareto(1.37) * 1.269)
        ix0, ix1 = np.searchsorted(x[0], [cx - r * 1.673, cx + r * 1.673])
        iz0, iz1 = np.searchsorted(-z[:, 0], [-cz - r * 1.673, -cz + r * 1.673])
        sl = np.s_[iz0:iz1, ix0:ix1]
        d = np.hypot(x[sl] - cx, z[sl] - cz) / r
        line = np.exp(-(((d - 1.0) / 0.211) ** 2))
        ridge[sl] += r * (0.111 * line - 0.214 * np.maximum(0.0, 1.0 - d**2) ** 2)
    height = 0.819 * (0.715 * ridge - 3.91 - 17.0 * np.exp(-np.abs(0.061 * (z + 21.0))))
    # The light travels across the grid from lower x to higher x. World
    # X is the mirror of this grid. Skewing makes the incoming light
    # path contiguous, so the high-water mark is the true local horizon.
    cols = np.arange(nx)[None, :]
    rows = np.arange(nz)[:, None]
    offset = (x[:1, :] - x[0, 0]) * (0.371 / 0.934) * (nz - 1) / 295.0
    slope = -0.213 / 0.934
    # Camera sees only the central region. Pad the high elevation end so
    # clamping doesn't project an edge shadow across the entire range.
    pad = int(offset.max()) + 3
    rgrid = np.arange(nz + pad)[:, None]
    skew = map_coordinates(
        height, np.broadcast_arrays(rgrid - offset, cols), order=1, mode="constant", cval=-153.0
    )
    horizon = np.maximum.accumulate(skew - slope * x[0], axis=1)
    above = map_coordinates(horizon, np.broadcast_arrays(rows + offset, cols), order=1)
    shade = np.clip((above + slope * x - height - 0.027) * 6.7, 0.0, 1.0)
    # Soft occlusion in the valley floor, with much tighter contact
    # around an individual boulder or a broken lip of the impact crater.
    softness = 0.67 if small else 1.0
    fine = gaussian_filter(height, 2.11 * softness)
    broad = gaussian_filter(height, 9.83 * softness)
    cavity = 0.897 * (fine - height) + 0.293 * (broad - height)
    values = np.stack([shade, np.clip(cavity, -0.67, 0.89)], axis=-1)
    mesh = surface(-x, height, z, uv=values, flip=True)
    # Skip the near wings, outside even the handles of the wide shot.
    outside = (abs(x) > 31.0 - 1.1 * z).ravel()
    mesh.indices = mesh.indices[~outside[mesh.indices].all(axis=1)]
    return mesh


def gravel(x, z):
    x = np.asarray(x)
    z = np.asarray(z)
    fade = np.clip((abs(z) - 0.181) * 0.83, 0.0, 1.0)
    distance = np.clip((abs(z) - 0.271) / 9.0, 0.0, 1.0)
    dune = 0.397 * np.sin(x * 0.367 + z * 0.87 + 0.39) * np.cos(z * 0.343 - x * 0.091)
    ridge = 0.436 * np.sin(x * 0.173 - z * 0.176) + 0.183 * np.cos(z * 1.14 + x * 0.39)
    dust = 0.011 * np.sin(x * 11.41 + z * 13.142) * np.cos(x * 16.232 - z * 2.881)
    flex = 0.047 * np.sin(x * 2.917 + z * 4.181) * np.cos(x * 0.991 - z * 3.13)
    # Break up the bearing surface below the tread with shallow scars.
    # Keep sub-millimetre variation under both heels to avoid a regular
    # interference pattern in long shadows.
    p = z * 61.47 + x * 11.6 + 1.21 * np.sin(28.51 * x + 17.73 * z)
    q = x * 54.11 - z * 7.31 + 1.41 * np.cos(37.32 * z - 11.94 * x)
    point = 0.000754 * np.sin(p) * np.cos(q)
    point += 0.00037 * np.cos(1.043 * p + 1.393 * q) + 0.000237 * np.sin(2.917 * p - 0.412 * q)
    return 0.0071 + point + fade * (dust + flex * 0.491) + distance * (dune + ridge - 0.17)


def craters(x, z):
    # A rim steepened on its interior. Thin fans of ejecta brighten the
    # surviving ridges, while the central crossing stays almost flat.
    height = np.zeros_like(x)
    for cx, cz, r in (
        (0.97, -2.14, 0.781),
        (5.117, -2.681, 1.537),
        (2.414, -6.17, 1.314),
        (7.14, -8.311, 2.067),
        (-1.417, -4.41, 1.731),
        (4.781, 2.19, 1.099),
        (-3.233, -11.131, 2.517),
        (13.671, -15.49, 4.217),
    ):
        angle = np.arctan2(z - cz, x - cx)
        d = (
            np.hypot(x - cx, z - cz) / r
            + 0.014 * np.sin(23.713 * angle)
            + 0.023 * np.cos(9.0 * angle)
        )
        rim = 0.112 * np.exp(-(((d - 1.0) / 0.181) ** 2)) * (0.89 + 0.227 * np.sin(7.0 * angle))
        basin = 0.277 * np.maximum(0.0, 1.0 - d * d) ** 1.563
        height += r * (rim - basin)
    return height


def impacts(x, z):
    """Superposed small craters, each on its own patch of the ground."""
    xs = x[0]
    zs = z[:, 0]
    rng = np.random.default_rng(10891)
    h = np.zeros_like(x)
    for j in range(733):
        if j < 493:
            cx, cz = rng.uniform(-6.0, 11.0), rng.uniform(-5.3, 1.93)
            radius = min(0.331, 0.036 + rng.pareto(1.37) * 0.073)
        else:
            cx, cz = rng.uniform(-17.0, 23.0), rng.uniform(-22.0, -3.1)
            radius = min(2.84, 0.319 + rng.pareto(1.37) * 0.482)
        reach = radius * 1.711
        if abs(cz) < reach + 0.264:
            continue
        x0, x1 = np.searchsorted(xs, [cx - reach, cx + reach])
        z0, z1 = np.searchsorted(-zs, [-cz - reach, -cz + reach])
        sl = np.s_[z0:z1, x0:x1]
        dy = z[sl] - cz
        dx = x[sl] - cx
        angle = np.arctan2(dy, dx)
        age = rng.uniform(0.17, 1.0)
        az = rng.uniform(0.0, tau)
        d = np.hypot(dx, dy) / radius
        d += 0.037 * np.cos(5.0 * angle + az) + 0.014 * np.cos(13.0 * angle - 0.817 * az)
        rim = np.exp(-(((d - 1.0) / (0.229 - 0.113 * age)) ** 2))
        bowl = np.maximum(0.0, 1.0 - d * d) ** 1.39
        fan = 0.049 * np.maximum(0.0, np.cos(6.0 * angle - 0.27 * az)) ** 3
        h[sl] += radius * age * ((0.113 + fan) * rim - 0.206 * bowl)
    return h


def plain(s):
    # The central band resolves the individual chevrons. The grid spreads out
    # between steps. Its shared boundary samples the same function as the plain.
    xx = np.sort(
        np.concatenate(
            [
                LAST[0]
                + 0.68 * k
                + v(np.r_[np.linspace(-0.128, 0.386, 141), np.linspace(0.393, 0.541, 15)])
                for k in range(-1, 11)
            ]
        )
    )
    zz = np.linspace(0.238, -0.238, 129)
    z, x = np.meshgrid(zz, xx, indexing="ij")
    tx, tz = x, z
    ty = gravel(x, z)
    # Coarsen away from the contact strip, stitching identical edge samples in
    # world coordinates. Leave only the walking strip out of the triangulation.
    xp = np.r_[
        np.linspace(-53.0, -8.0, 87),
        np.linspace(-7.93, xx[0] - 0.06, 68),
        xx[0],
        np.linspace(xx[0] + 0.013, xx[-1] - 0.013, 294),
        xx[-1],
        np.linspace(xx[-1] + 0.06, 17.0, 146),
        np.linspace(17.191, 54.0, 71),
    ]
    zp = np.r_[
        np.linspace(15.0, 2.71, 51),
        np.linspace(2.617, 0.263, 79),
        zz[0],
        np.linspace(0.211, -0.211, 14),
        zz[-1],
        np.linspace(-0.261, -2.71, 89),
        np.linspace(-2.766, -8.0, 82),
        np.linspace(-8.144, -32.0, 105),
    ]
    z, x = np.meshgrid(zp, xp, indexing="ij")
    y = gravel(x, z) + craters(x, z) + impacts(x, z)
    # Loose talus below the near rim. Its shadowed face runs across the
    # foreground rather than drifting under the travelling coordinate system.
    debris_noise = np.random.default_rng(22981).standard_normal((314, 378), "f")
    ramp = np.clip((-z - 2.117) * 0.081, 0.0, 1.0)
    y += ramp * (
        0.169 * map_coordinates(debris_noise, (x * 1.113, z * 1.483), order=1, mode="grid-wrap")
        + 0.071 * map_coordinates(debris_noise, (x * 3.93, z * 2.15), order=1, mode="grid-wrap")
    )
    # Each edge of the fine band samples a piecewise-linear edge of the broad
    # plain exactly, including the two short returns at its ends. The smooth
    # centimetre ripples cannot open a crack between their different LODs.
    for i in (0, -1):
        xi = int(np.argmin(abs(xp - xx[i])))
        zi = int(np.argmin(abs(zp - zz[i])))
        ty[i, :] = np.interp(xx, xp, y[zi])
        ty[:, i] = np.interp(zz, zp[::-1], y[::-1, xi])
    trace = surface(tx, ty, tz)
    s.add(trace, I, mat("857e79", 0.037, 0.817, wear=0.131, kind=230))
    field = surface(x, y, z)
    p = field.data[:, :3]
    centroid = np.mean(p[field.indices], axis=1)
    inside = (abs(centroid[:, 2]) < zz[0]) & (centroid[:, 0] > xx[0]) & (centroid[:, 0] < xx[-1])
    field.indices = field.indices[~inside]
    s.add(field, I, mat("857e79", 0.037, 0.817, wear=0.131, kind=231))
    return xp, zp, y, field


def grains(k):
    """Heel compression, the squeeze at the ball, then the short toe flick.

    The regolith does not form a suspended cloud. Small groups of grains
    share their launch direction and diverge in flight. All experience
    the same constant downward acceleration in the vacuum.
    """
    from score import BY_NAME, step

    rng = np.random.default_rng(41130 + k)
    side = 1.0 - 2.0 * (k % 2)
    ankle, offset, ca, sa = LAST
    foot_x = ankle + 0.68 * k
    foot_z = side * offset
    groups = []
    for mode, count in enumerate((466, 287, 841)):
        # Most ejecta are small and leave in a low skirt. A few finer
        # particles carry more speed, especially at the tip of the toe.
        index = rng.integers(0, 21, count)
        height = rng.uniform(0.0, 1.0, count) ** 1.537
        magnitude = rng.uniform(0.37, 0.931, 21)[index]
        spread = rng.uniform(0.79, 1.27, count) * magnitude
        azimuth = rng.normal(0.0, 0.133, count)
        if mode == 0:
            # Back and out from the heel. The rear chevrons land first.
            angle = rng.uniform(1.41, 4.87, 21)[index] + azimuth
            x = -0.012 + 0.068 * np.cos(angle)
            z = 0.051 * np.sin(angle)
            arrival = rng.normal(0.019, 0.026, count).clip(-0.025, 0.09)
            vx = (0.37 * np.cos(angle) - 0.117) * spread
            vz = 0.397 * np.sin(angle) * spread
            vy = (0.167 + 0.312 * height) * spread
        elif mode == 1:
            # The ridge rolls down the outer edges of the boot.
            x = rng.uniform(-0.027, 0.192, count)
            sig = np.where(rng.random(count) > 0.5, 1.0, -1.0)
            z = sig * (0.059 + 0.081 * x)
            arrival = 0.223 * np.sqrt((x + 0.05) / 0.267) + rng.normal(0.0, 0.023, count)
            vx = rng.normal(-0.03, 0.073, count)
            vz = sig * (0.194 + 0.23 * height) * spread
            vy = (0.143 + 0.281 * height) * spread
        else:
            # In the last 80 ms, the toe digs in, bends and then slides
            # 91 mm along the surface. The toe stays clear of its own fan.
            flick = rng.beta(2.4, 2.1, count)
            arrival = 1.228 + 0.181 * flick
            angle = rng.uniform(-1.28, 1.27, 21)[index] + azimuth
            x = 0.237 + 0.09 * flick * flick + 0.011 * np.cos(angle)
            z = 0.035 * np.sin(angle) + 0.013 * flick * side
            vx = (0.379 + 0.511 * flick) * np.cos(angle) * spread
            vz = 0.611 * np.sin(angle) * spread
            vy = (0.243 + 0.388 * height) * spread
        x, z = foot_x + ca * x - sa * side * z, foot_z + sa * side * x + ca * z
        size = rng.uniform(0.000833, 0.00301, count) * (1.13 - 0.353 * height)
        origin = np.c_[x, gravel(x, z) - 0.00081, z]
        groups.append((origin, np.c_[vx, vy, vz], arrival, size))
    origin, velocity, arrival, radius = (np.concatenate(a) for a in zip(*groups))
    # Invert the shared clock, then integrate in seconds, even across a
    # music cue. Clock drift is not allowed to change gravity.
    base = BY_NAME["moon"].time
    seconds = np.linspace(-0.11, 6.17, 613)
    phase = np.array([step(base + t) for t in seconds])
    t0 = np.interp(162.0 + k + arrival, phase, seconds)
    return origin, velocity, t0, radius


def kicked_dust(s):
    # A very small number of stone chips have enough momentum for a
    # second hop. The remainder stick in the powder at first contact.
    particle = Shape(
        [[-1.0, -0.711, -0.631], [0.987, -0.891, 0.46], [0.0, 1.13, -0.514], [-0.061, 0.177, 1.03]],
        [0, 2, 1, 0, 3, 2, 1, 2, 3, 0, 1, 3],
    )
    rng = np.random.default_rng(1147)
    for k in range(9):
        xyz, speed, start, radius = grains(k)
        count = len(xyz)
        # One small, resolved grain represents an aggregate of illuminated
        # fines. Keep the reflectance below that of the white pressure suit.
        materials = np.tile(mat("99958f", 0.019, 0.879, 0.106, 0.0, 232), (count, 1))
        materials[:, :3] *= rng.uniform(0.614, 1.174, (count, 1))
        materials[:, 8] = rng.uniform(0.0, tau, count)
        materials[:, 9] = rng.uniform(14.0, 42.0, count)
        materials[:, 10] = np.where(radius > 0.00181, rng.uniform(0.136, 0.281, count), 0.0)
        s.add(particle, series(xyz, radius), materials, extra=np.c_[speed, start])


def moon(s):
    substrate = plain(s)
    debris(s, substrate)
    kicked_dust(s)
    s.add(rim_field(s.small), I, mat("726b66", 0.031, 0.861, wear=0.117, kind=233))
