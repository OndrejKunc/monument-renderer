"""Buoyancy and inertial response of each ship to its local wave spectrum."""

from space import *
from scipy.ndimage import gaussian_filter1d
import nordwaves

STORM = 1.21
CENTRE = v([2.4, -14.3])
SPEED = 6.81
BOW = 12.48
# x/z stagger, length ratio, sailcloth palette, forward speed and heading.
FLEET = v(
    [
        (0.0, 0.0, 1.0, 0.0, SPEED, 0.0),
        (-24.4, -12.1, 0.877, 1.0, 6.57, 0.031),
        (26.9, -17.4, 0.849, 2.0, 6.37, -0.071),
        (10.3, -52.7, 0.942, 3.0, 6.43, 0.013),
        (-14.3, -42.4, 0.849, 4.0, 6.34, -0.037),
        (-46.1, -27.6, 0.873, 3.0, 6.47, 0.049),
        (47.0, -38.6, 0.916, 4.0, 6.04, -0.035),
        (-34.0, -61.0, 0.907, 2.0, 6.22, 0.026),
        (32.0, -61.7, 0.867, 3.0, 6.17, 0.071),
        (51.7, -76.8, 1.016, 1.0, 6.31, -0.033),
        (-53.1, -68.3, 0.794, 4.0, 6.14, 0.049),
        (-6.7, -89.4, 0.914, 1.0, 6.11, 0.071),
        (15.9, -80.6, 0.824, 2.0, 6.13, -0.066),
        (-21.6, -112.2, 0.926, 1.0, 6.58, -0.071),
        (29.7, -126.3, 0.939, 4.0, 6.45, 0.052),
        (2.1, -134.1, 0.83, 3.0, 6.31, -0.029),
    ]
)
HZ = 64
START = 18.41
END = 23.45


def origin(t):
    return CENTRE + v([0.0, SPEED * (t - 21.0)])


@lru_cache(None)
def logbook():
    # Integrate pressure along the submerged profile rather than following
    # a single wave under the bow or imposing a periodic bobbing motion.
    z = np.linspace(-12.2, 12.2, 17)
    k = np.maximum(0.0, 1.0 - (z / 13.8) ** 2)
    x = k**0.82 * 1.963
    sample = np.stack([np.tile(z, 3), np.r_[z * 0.0, x, -x]], axis=1)
    weights = np.outer(v([1.0, 0.51, 0.51]), k).ravel()
    time = np.arange(START, END, 1.0 / HZ)
    frames = len(time)
    design = np.column_stack([np.ones(len(sample)), sample])
    fit = np.linalg.solve((design.T * weights) @ design, design.T * weights)
    yaw = FLEET[:, 5]
    size = FLEET[:, 2]
    ahead = np.stack([np.sin(yaw), np.cos(yaw)], axis=-1)
    side = np.stack([np.cos(yaw), -np.sin(yaw)], axis=-1)
    locations = CENTRE + FLEET[:, :2]
    speeds = FLEET[:, 4:5] * ahead
    base = locations[None] + (time[:, None, None] - 21.0) * speeds[None]
    stations = (ahead[:, None] * sample[:, 0:1] + side[:, None] * sample[:, 1:2]) * size[
        :, None, None
    ]
    field = base[:, :, None, :] + stations[None]
    h = np.empty(field.shape[:-1], "f")
    for j, t in enumerate(time):
        h[j] = nordwaves.heights(field[j].reshape(-1, 2), t, STORM).reshape(field.shape[1:-1])
    v0 = h @ fit.T
    heights = gaussian_filter1d(v0[:, :, 0], 0.193 * HZ, axis=0)
    pitch = -np.arctan(gaussian_filter1d(v0[:, :, 1], 0.223 * HZ, axis=0) / size)
    turn = gaussian_filter1d(v0[:, :, 2], 0.269 * HZ, axis=0) / size
    roll = 0.536 * np.arctan(turn) + 0.039
    penetration = h[:, :, 16] - heights + size * pitch * 12.2
    punch = gaussian_filter1d(penetration, 0.077 * HZ, axis=0)
    strength = np.clip(0.614 + 0.44 * punch + 0.078 * np.gradient(punch * HZ, axis=0), 0.087, 1.426)
    water = gaussian_filter1d(h[:, :, 16], 0.074 * HZ, axis=0)
    return np.stack((base[:, :, 0], heights, base[:, :, 1], pitch, roll, strength, water), axis=-1)


@lru_cache(6)
def shipset(t):
    data = logbook()
    u = np.clip((t - START) * HZ, 0.0, len(data) - 1.001)
    k = int(u)
    return mix(data[k], data[k + 1], u - k)


def ride(t, index):
    x, y, z, pitch, roll, _, _ = shipset(t)[index]
    return T(x, y, z) @ Y(FLEET[index, 5]) @ X(pitch) @ Z(roll) @ S(FLEET[index, 2])
