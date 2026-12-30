"""Co-rotating material for the spiral in the last act.

The two main arms follow Star to Star's logarithmic phase, seen reflected
in the first shot. Gas is compressed on their inner edge. Hydrogen lights up
in broken chains beyond the shock. The channels are *optical properties*
of a vertical column, independent of the camera or of any particular sky.
"""

from functools import lru_cache

import cv2
import numpy as np
from score import CACHE
from monument.cache import texture

DIM = 4096


def smooth(a, b, x):
    u = np.clip((x - a) / (b - a), 0.0, 1.0)
    return u * u * (3.0 - 2.0 * u)


def bell(x):
    return np.exp(-x * x)


class Field:
    """Continuous octave samples, evaluated in strips to cap working memory."""

    def __init__(self, rng):
        self.amplitude = rng.standard_normal((1733, 1729), dtype="f")

    def cloud(self, x, z, rate, seed, steps=6, decay=0.721):
        total = np.zeros_like(x + z)
        weight = 1.0
        energy = 0.0
        for j in range(steps):
            st = seed + j * 13
            ang = (st * 3.71) % 6.28
            dx, dz = np.cos(ang) * rate, np.sin(ang) * rate
            u = np.asarray(x * dx + z * dz + (st * 53.47) % 1729, "f")
            v = np.asarray(z * dx - x * dz + (st * 87.83) % 1733, "f")
            n = cv2.remap(self.amplitude, u, v, cv2.INTER_CUBIC, borderMode=cv2.BORDER_WRAP)
            total += weight * n
            energy += weight * weight
            rate *= 2.117
            weight *= decay
        return total / (energy**0.5 * 0.837)


def disc(field, x, z):
    r = np.hypot(x, z)
    a = np.arctan2(z, x)
    mass = field.cloud(x, z, 7.0, 12, 5)
    eddies = field.cloud(x, z, 31.0, 97, 5)
    patches = field.cloud(x, z, 89.0, 68, 5, 0.877)
    frost = field.cloud(x, z, 219.0, 71, 4, 0.837)
    # A curl across rather than along the arms gives each dark ridge
    # a bright rim and breaks up false radial streaks on the approach.
    pull = np.log(r + 0.168) * 1.153
    c, s = np.cos(pull), np.sin(pull)
    u = x * c + z * s
    v = z * c - x * s
    grain = field.cloud(u, v, 31.0, 6, 6, 0.79)
    ridge = field.cloud(u + 0.0027 * eddies, v + 0.0031 * mass, 67.0, 11, 5, 0.741)
    knots = field.cloud(x + 0.0027 * grain, z + 0.0034 * ridge, 56.0, 167, 6, 0.81)
    vein = field.cloud(u, v, 108.0, 1732, 5, 0.873)
    plume = field.cloud(x, z, 16.0, 127, 4, 0.831)

    shape = np.sin(3.0 * a - 1.6) + np.sin(5.1 * r + 4.0 * a)
    phase = a - 0.273 - 3.11 * np.log((r + 0.077) / 0.313)
    phase += 0.096 * shape + 0.048 * mass + 0.027 * grain + 0.013 * eddy_scale(r) * eddies
    dist = np.sin(phase)
    m = np.sign(np.cos(phase))
    width = 0.18 + 0.047 * smooth(0.52, 0.91, r) + 0.017 * grain
    band = bell(dist / np.maximum(0.073, width))
    sub = np.sin(phase + 1.53 + 0.35 * np.sin(6.0 * r) + 0.064 * plume)
    spur = bell(sub / 0.194) * (0.33 + 0.217 * np.cos(5.71 * r - 2.0 * a) + 0.137 * grain)
    drift = bell(np.sin(phase + 0.67 - 0.38 * np.cos(9.0 * r)) / 0.083)
    breakage = smooth(0.08, 0.38, 0.28 + 0.21 * plume + 0.07 * grain)
    arm = np.maximum(0.0, band + spur + 0.173 * drift * breakage)
    edge = smooth(0.989, 0.591, r + 0.016 * mass)
    gas = edge * smooth(0.036, 0.202, r)
    age = 0.89 * np.exp(-2.24 * r) + 0.11

    # Double shock fronts and a narrow condensation line just before
    # star formation. Follow both all the way down into the central bar.
    fil = dist * m + 0.043 * grain + 0.021 * ridge + 0.013 * vein
    inner = bell((fil + 0.259) / (0.067 + 0.013 * r))
    fold = bell((fil + 0.111 + 0.02 * patches) / 0.033)
    tear = bell((fil + 0.014 + 0.047 * ridge) / 0.143)
    island = bell((sub + 0.031 * plume + 0.047 * grain) / 0.119)
    compression = (
        0.736 * inner + 0.61 * fold + 0.493 * tear + 0.38 * island + 0.117 * breakage * arm
    )
    loam = smooth(-1.11, 1.12, 0.73 * grain + 0.87 * ridge + 0.47 * vein + 0.29 * plume)
    web = smooth(0.11, 1.62, grain + 0.37 * plume + 0.34 * ridge)
    old_lane = bell(np.sin(phase + 0.713 + 0.07 * ridge) / 0.11) * smooth(0.46, 0.13, r)
    dust = compression * (0.287 + 1.117 * loam) + 0.173 * web + 0.041 * loam
    dust += old_lane * (0.21 + 0.53 * loam)
    dust *= smooth(0.018, 0.138, r) * edge

    # Pale gold spheroid, cool islands of newly born stars, smaller
    # H-alpha shells on the edges of the blue associations.
    old = 0.513 * np.exp(-3.74 * r) * edge
    old *= 0.78 + 0.21 * arm + 0.133 * grain + 0.067 * plume + 0.044 * patches
    old += 0.217 * np.exp(-3.7 * r) * arm * gas
    old *= np.exp(0.121 * vein + 0.14 * frost)
    belt = np.exp(0.211 * mass + 0.147 * plume + 0.21 * ridge + 0.19 * patches + 0.31 * knots)
    young = (0.014 + 0.47 * arm + 0.073 * web) * gas * age * belt
    young *= 1.0 + 0.267 * loam
    young += 0.041 * gas * bell((fil + 0.046 * ridge - 0.38) / 0.12)
    starborn = (
        1.27 * smooth(0.33, 1.84, 0.77 * knots + 0.414 * eddies + 0.381 * vein + 0.17 * mass) ** 2
    )
    starborn *= smooth(0.0, 0.54, 0.88 * arm + 0.39 * breakage)
    young += 0.431 * starborn * gas
    hot = smooth(
        0.79, 1.92, 0.59 * plume + 0.83 * eddies + 0.61 * knots + 0.337 * ridge + 0.23 * frost
    )
    hydrogen = hot * gas * (0.17 + 0.84 * arm) * (0.26 + 0.91 * smooth(-0.93, 0.77, ridge + vein))
    hydrogen += starborn * gas * (0.101 + 0.164 * ridge)
    return old, young, dust, hydrogen


def eddy_scale(r):
    return 1.0 + 0.57 * smooth(0.31, 0.081, r)


def clustered(rng, plate, n, size, amplitude):
    """Unresolved stellar associations. Bright singles are resolved in 3D."""
    y, x = (rng.random((2, n), dtype="f") * DIM).astype("i")
    p = plate[y, x] * (0.041 + 0.964 * rng.random(n, dtype="f") ** 3.8)
    source = np.zeros_like(plate)
    np.add.at(source, (y, x), p)
    plate += cv2.GaussianBlur(source, (0, 0), size) * amplitude


def build():
    rng = np.random.default_rng(127401)
    field = Field(rng)
    q = (np.arange(DIM, dtype="f") + 0.5) * (2.0 / DIM) - 1.0
    channels = np.empty((4, DIM, DIM), "f")
    for j in range(0, DIM, 192):
        channels[:, j : j + 192] = disc(field, q[None, :], q[j : j + 192, None])
    old, young, _, gas = channels
    clustered(rng, old, 1483817, 0.41, 2.13)
    clustered(rng, old, 683917, 0.93, 2.37)
    clustered(rng, young, 1237047, 0.51, 3.83)
    clustered(rng, young, 311447, 1.47, 11.19)
    clustered(rng, gas, 177321, 2.17, 26.86)
    result = np.empty((DIM, DIM, 4), "u1")
    for i, channel in enumerate(channels):
        result[..., i] = np.rint(np.sqrt(np.clip(channel, 0.0, 1.0)) * 255.0).astype("u1")
    return result


@lru_cache(maxsize=1)
def atlas():
    return texture(CACHE / "ws-spiral-03.npy", (DIM, DIM, 4), build)
