"""The river at the foot of the pass, in survey coordinates.

A single channel cuts through the lee of the range. Water, gravel, old
towpaths and the little fires on either bank follow the same signed curve.
The DEM is shared with the pasture, so carve a private copy for this view.
"""

from functools import lru_cache

import numpy as np
from scipy.interpolate import PchipInterpolator
from scipy.spatial import cKDTree

from monument.geometry import Shape, ball, gridcols, mat, surface
from monument.space import series, v
from alps_land import normal_map
from highland import geography


# Distance along the basin, transverse offset, and the water level at each
# bend. The river runs towards the camera from the hanging valley above.
_STATIONS = np.array(
    [
        [-80.0, -31.0, -91.15],
        [7.0, -30.0, -88.53],
        [61.0, -8.0, -85.92],
        [99.0, 16.0, -83.62],
        [116.0, 7.0, -83.19],
        [141.0, 29.0, -82.21],
        [174.0, -9.0, -80.66],
        [194.0, -5.0, -80.22],
        [239.0, -44.0, -79.43],
        [288.0, -31.0, -79.11],
        [333.0, -60.0, -78.06],
        [381.0, -48.0, -77.93],
        [432.0, -96.0, -76.31],
        [525.0, -95.0, -71.57],
        [622.0, -97.0, -61.85],
    ]
)
_COURSE = PchipInterpolator(_STATIONS[:, 0], _STATIONS[:, 1:], axis=0)
_COS, _SIN = np.cos(0.696), np.sin(0.696)


def smooth(a, b, x):
    t = np.clip((x - a) / (b - a), 0.0, 1.0)
    return t * t * (3.0 - 2.0 * t)


def channel(u):
    side, level = np.moveaxis(_COURSE(u), -1, 0)
    side += (
        3.13 * np.sin(0.136 * u + 1.6)
        + 0.91 * np.sin(0.362 * u + 0.3)
        + 0.43 * np.sin(0.751 * u + 1.5)
    )
    width = 2.29 + 0.43 * np.sin(0.27 * u) + 0.21 * np.cos(0.68 * u - 1.0)
    width += (
        3.49 * np.exp(-(((u - 232.0) / 17.31) ** 2))
        + 1.4 * np.exp(-(((u - 141.0) / 11.3) ** 2))
        + 0.32 * np.sin(0.067 * u)
    )
    return side, level, width


def world(u, w):
    return u * _COS + w * _SIN, w * _COS - u * _SIN


def carve(x, z, original):
    """Reconnect the ice basin through the low saddles, leaving rock
    outcrops and the survey boundary untouched beyond the last bend.
    """
    u = x * _COS - z * _SIN
    side, level, width = channel(np.clip(u, -80.0, 622.0))
    bank = x * _SIN + z * _COS - side
    shore = abs(bank) - width
    terraces = smooth(-45.0, 23.0, u) * smooth(534.0, 406.0, u)
    terraces *= smooth(53.0, 17.0, shore)
    bank_slope = 0.27 + 0.034 * np.maximum(shore, 0.0) ** 1.41
    island = 1.316 * np.exp(-(((u - 232.0) / 11.51) ** 2) - ((bank - 0.613) / 1.973) ** 2)
    channel_depth = 0.937 * smooth(1.46, -1.03, shore)
    alluvium = 0.043 * np.sin(0.73 * x + 0.42 * z) + 0.147 * np.sin(0.45 * z - 0.322 * x)
    flat = level + bank_slope + island - channel_depth
    flat += alluvium + 0.46 * np.sin(0.17 * z - 0.14 * x) * smooth(1.0, 14.0, shore)
    # A succession of lateral spurs breaks the light along the sides.
    # Feather each gully before reaching the inhabited gravel banks.
    height = original + (flat - original) * terraces
    shoulder = smooth(4.37, 39.0, shore) * smooth(133.0, 54.0, shore)
    shoulder *= smooth(-39.0, -78.0, height)
    phase = u + 6.46 * np.sin(0.109 * bank + 0.087 * u) + 0.67 * height
    high = (
        np.sin(0.351 * phase)
        + 0.61 * np.cos(0.79 * phase - 0.117 * bank)
        + 0.29 * np.sin(0.454 * z + 0.77 * x)
    )
    low = np.sin(0.083 * u + 0.136 * bank) + 0.7 * np.sin(0.124 * x - 0.177 * z + 0.051 * height)
    height += shoulder * (3.46 * low + 1.11 * high - 0.84 * np.abs(high))
    return v(height), v(shore)


def contact(frame, x, z):
    """Interpolate the very triangles submitted to Monument, including
    their diagonal. A bilinear patch can hover over a steep gully.
    """
    X, Z = frame[0, :, 0], frame[:, 0, 2]
    i = np.clip(np.searchsorted(X, x) - 1, 0, len(X) - 2)
    j = np.clip(np.searchsorted(Z, z) - 1, 0, len(Z) - 2)
    a, b = (x - X[i]) / (X[i + 1] - X[i]), (z - Z[j]) / (Z[j + 1] - Z[j])
    h = frame[:, :, 1]
    result = h[j, i] * (1.0 - np.maximum(a, b)) + h[j + 1, i + 1] * np.minimum(a, b)
    return result + h[j, i + 1] * np.maximum(a - b, 0.0) + h[j + 1, i] * np.maximum(b - a, 0.0)


def villages(frame):
    rng = np.random.default_rng(7466)
    points = []
    for j in range(38):
        along = 80.0 + j * 8.81 + rng.normal(0.0, 3.41)
        k = (-1.0) ** (j + j // 5)
        size = rng.uniform(0.72, 1.93)
        n = round(size**2 * rng.uniform(9.0, 31.0))
        u = along + rng.normal(0.0, 3.17 * size, n)
        river, y, width = channel(u)
        lane = 4.13 + 1.43 * np.sin(u * 0.39 + 1.54 * k)
        if j % 3 == 1 or j % 4 == 0:
            lane += rng.uniform(3.2, 12.4)
        w = river + k * (width + np.maximum(1.44, lane + rng.normal(0.0, size * 1.54, n)))
        x, z = world(u, w)
        h = contact(frame, x, z)
        good = (h > y + 0.091) & (h < y + 9.0)
        points.append(np.column_stack((x, h, z))[good])
    return np.concatenate(points)


def pools(tree, x, z):
    d, _ = tree.query(np.column_stack((x.ravel(), z.ravel())), k=3)
    warm = np.exp(-1.058 * d[:, 0]) + 0.231 * np.exp(-0.273 * d[:, 2])
    return v(warm.reshape(x.shape))


def water(tree):
    u = np.linspace(13.0, 456.0, 1841)[:, None]
    river, h, width = channel(u)
    slope = np.linspace(1.0, -1.0, 29)[None, :]
    lateral = slope * (width + 2.84)
    x, z = world(u, river + lateral)
    uv = np.stack((pools(tree, x, z), lateral / (width + 1.26)), axis=-1)
    return surface(x, h, z, uv=uv, flip=True)


@lru_cache(maxsize=2)
def basin(draft):
    frame = geography("summit", draft).copy()
    x, z = frame[:, :, 0], frame[:, :, 2]
    near = (x > -149.0) & (x < 491.0) & (z > -514.0) & (z < 132.0)
    h, shore = carve(x[near], z[near], frame[:, :, 1][near])
    frame[:, :, 1][near] = h
    frame[:, :, 3:6] = normal_map(frame[:, :, 1], z[:, 0], x[0])
    points = villages(frame)
    tree = cKDTree(points[:, [0, 2]])
    # Below the snow line use the two free attributes for the gravel
    # distance and for irradiance from actual clusters of dwellings.
    low = frame[:, :, 1] < -49.0
    frame[:, :, 7][low] = 90.0
    frame[:, :, 8][low] = 0.0
    frame[:, :, 7][near & low] = np.clip(shore[h < -49.0], -12.0, 90.0)
    frame[:, :, 8][near & low] = pools(tree, x[near & low], z[near & low])
    piece = Shape.__new__(Shape)
    piece.data = frame.reshape(-1, 9)
    piece.indices = gridcols(frame.shape[1], frame.shape[0])[:, ::-1]
    return piece, water(tree), points


def valley(s):
    terrain, stream, p = basin(s.small)
    s.add(terrain, surf=mat("675449", 0.0, 0.786, 0.0, 0.0, 440, 1.0))
    s.add(stream, surf=mat("327086", 0.0, 0.113, 0.0, 0.0, 441))
    rng = np.random.default_rng(858)
    w = np.clip(rng.lognormal(-2.575, 0.493, len(p)), 0.042, 0.181)
    lamps = p.copy()
    lamps[:, 1] += 0.72 * w
    s.add(
        ball(5, 3),
        series(lamps, np.column_stack([w, w * 1.58, w])),
        mat("ff982f", 0, 0.4, 10.31, 0.0, 425),
    )
