"""A barred spiral density field, synthesised locally for the ray integrator.

Stored channels are evolved stellar population, hot young clusters, dust
column and emission nebulae. This is a material lookup in the galaxy's own
co-rotating frame. The camera, line-of-sight depth, extinction, bulge,
lighting and perspective are evaluated separately at each shutter sample.
"""

from functools import lru_cache
from pathlib import Path
import cv2
import numpy as np
from monument.cache import texture

DIM = 4096


def clamp(x):
    return np.clip(x, 0.0, 1.0)


def ease(a, b, x):
    r = clamp((x - a) / (b - a))
    return r * r * (3.0 - 2.0 * r)


def turbulence(rng, scale, octaves, ratio, dim=DIM):
    out = np.zeros((dim, dim), "f")
    amp = 1.0
    for i in range(octaves):
        n = round(scale * 1.939**i)
        small = rng.standard_normal((n, n), dtype="f")
        out += cv2.resize(small, (dim, dim), interpolation=cv2.INTER_CUBIC) * amp
        amp *= ratio
    return (out - out.mean()) / out.std()


def sample(points, x, y):
    return cv2.remap(
        points,
        (x + 1.0) * (DIM * 0.5),
        (y + 1.0) * (DIM * 0.5),
        cv2.INTER_LINEAR,
        borderMode=cv2.BORDER_REFLECT_101,
    )


def warp(photo, r):
    """Shear the interstellar wisps along their orbits, avoiding a polar seam."""
    q = (np.arange(DIM, dtype="f") + 0.5) * (2.0 / DIM) - 1.0
    x = q[None, :]
    y = q[:, None]
    a = np.log(0.089 + r) * 3.11
    u, v = np.cos(a), np.sin(a)
    return sample(photo, x * u + y * v, y * u - x * v)


def light(rng, field, density, sigma):
    # A clustered mixed-luminosity population. A Poisson draw in each region
    # seeds the bright stellar associations; unresolved light stays diffuse.
    y, x = (rng.random((2, density), dtype="f") * DIM).astype("i")
    d = rng.random(density, dtype="f")
    p = field[y, x] * (0.093 + 0.907 * d**6.3)
    p *= 0.91 + rng.random(density, dtype="f") * 0.241
    out = np.zeros_like(field)
    np.add.at(out, (y, x), p)
    return cv2.GaussianBlur(out, (0, 0), sigma)


def build():
    rng = np.random.default_rng(59172)
    q = (np.arange(DIM, dtype="f") + 0.5) * (2.0 / DIM) - 1.0
    x = q[None, :]
    y = q[:, None]
    r = np.hypot(x, y)
    angle = np.arctan2(y, x)
    curve = turbulence(rng, 17, 7, 0.692)
    patch = turbulence(rng, 71, 7, 0.871)
    filament = warp(turbulence(rng, 47, 7, 0.849), r)
    lane = warp(turbulence(rng, 166, 5, 0.883), r)
    halo = warp(turbulence(rng, 13, 6, 0.83), r)
    roll = warp(turbulence(rng, 99, 5, 0.913), r)
    rad = r * (1.0 + 0.037 * curve + 0.013 * filament)
    # The pitch angle changes slightly with galactocentric radius. Two
    # dominant arms start at the ends of the bar. Fainter interarm spurs
    # separate and dissolve before they reach the limiting radius.
    phase = angle - 0.273 - 3.11 * np.log((rad + 0.077) / 0.313) + 0.096 * halo
    phase += 0.139 * np.sin(3.0 * angle - 1.6) + 0.141 * np.sin(5.1 * rad + 4.0 * angle)
    width = 0.249 + 0.103 * ease(0.41, 0.84, r)
    major = np.exp(-((np.sin(phase) / width) ** 2))
    minor = np.exp(-((np.sin(phase + 1.53 + 0.35 * np.sin(6.0 * rad)) / 0.351) ** 2))
    arm = major + 0.67 * minor
    envelope = ease(0.133, 0.351, r) * ease(0.967, 0.487, rad) * (0.61 + 0.39 * np.exp(-2.0 * r))
    spiral = arm * envelope
    dust_arc = np.exp(-((np.sin(phase - 0.019 * lane + 0.112) / (0.217 + 0.077 * r)) ** 2))
    dust_inner = np.exp(-((np.sin(phase + 1.681 + 0.35 * np.sin(6.0 * rad)) / 0.183) ** 2))
    dust_band = (dust_arc + 0.71 * dust_inner + 0.141 * arm) * envelope
    dust = clamp(0.243 + 0.191 * filament + 0.106 * lane + 0.087 * curve + 0.073 * halo)
    dust *= ease(0.049, 0.193, r) * ease(1.0, 0.693, rad) * (0.476 + 2.0 * dust_band)
    dust += 0.126 * clamp(0.27 + 0.211 * filament) * envelope
    centres = ease(0.067, 0.277, r) * ease(0.989, 0.654, rad)
    stars = np.exp(-3.71 * r) * ease(1.0, 0.644, rad)
    old = (0.097 * stars + stars * 0.237 * arm * centres) * np.exp(0.168 * filament + 0.07 * patch)
    young = (0.057 * stars * centres + 0.163 * spiral) * np.exp(
        0.31 * curve + 0.371 * lane + 0.625 * roll
    )
    young *= ease(0.0, 0.068, r)
    nebula = clamp(0.383 * patch + 0.177 * curve + 0.28 * filament + 0.15 * halo - 0.313) ** 2
    nebula *= 0.144 * centres + 1.73 * spiral
    nebula += 1.17 * light(rng, nebula, 287941, 2.1)
    old += 1.3 * light(rng, old, 1271886, 0.481) + 0.97 * light(rng, old, 187643, 1.671)
    young += 2.46 * light(rng, young, 1995758, 0.539) + 2.21 * light(rng, young, 647211, 1.67)
    young *= np.exp(0.143 * patch)
    result = np.empty((DIM, DIM, 4), "u1")
    for index, data in enumerate((old * 2.7, young * 0.97, dust, nebula)):
        result[..., index] = np.rint(np.sqrt(clamp(data)) * 255.0).astype("u1")
    return result


@lru_cache(maxsize=1)
def atlas(cache: Path):
    """Reuse the checked 4K density field in the caller's own cache."""
    return texture(Path(cache) / "voyage-disc-01.npy", (DIM, DIM, 4), build)
