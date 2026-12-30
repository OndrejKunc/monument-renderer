"""Light on the far side of the ridge.

Measure the walker in metres. Fold the distant terrain down to about 1:24
so a single Monument frustum resolves everything from the dirt between his
toes to the rock teeth above the névé. Reproject the measured DEMs for this
particular path; no dependence on the cameras of the previous film.
"""

from functools import lru_cache
from math import cos, sin, radians
from pathlib import Path
from tempfile import NamedTemporaryFile

import cv2
import numpy as np
from monument.cache import fingerprint
from monument.space import v
from monument.geometry import Shape, gridcols, mat
from alps_land import horizon, relief_noise, normal_map, grad
from score import CACHE, V2


def survey(kind):
    if kind == "summit":
        return "montblanc", 226.0, 490.0, 2690.0, 35.0, 0.0397, 1.173, (0.966, 0.126, -0.486)
    if kind == "ice":
        return "nord_fjord", 559.0, 481.0, 142.0, 169.0, 0.0511, 0.877, (0.61, 0.12, -0.84)
    if kind == "shore":
        return "nord_fjord", 610.0, 1420.0, 107.0, 34.0, 0.0541, 0.76, (0.751, 0.149, -0.697)
    if kind == "meadow":
        return "montblanc", 374.0, 476.0, 2320.0, -13.0, 0.0346, 1.021, (0.477, 0.43, -0.719)
    raise ValueError(kind)


def axis(n, near, far, fine):
    f = np.linspace(-1.0, 1.0, n, dtype="f")
    return f * (fine + f**2 * (np.where(f < 0.0, np.float32(near), np.float32(far)) - fine))


def geography(kind, draft):
    from alps_land import __file__ as methods

    world, x0, z0, y0, theta, s, aspect, sun = survey(kind)
    high = kind in {"summit", "meadow"}
    wing = 1.0 if high else 0.73
    nx, nz = (783, 653) if draft else ((1349, 1069) if kind == "summit" else (1041, 927))
    path = V2.parent / "assets" / (world + ".npz")
    folder = CACHE / "ridges"
    key = fingerprint({"heights": path, "bake": Path(methods), "path": Path(__file__)})
    dest = folder / f"{kind}_{nx}_{key[:16]}.npy"
    if dest.exists():
        return np.load(dest, allow_pickle=False)
    grid = np.load(path)
    h = grid["h"].astype("f")
    m = float(grid["m"])
    x = wing * axis(nx, 591.0, 1169.0, 564.0 if high else 271.0)
    z = wing * axis(nz, 1076.0, 626.0, 457.0 if high else 249.0)
    xx, zz = np.meshgrid(x, z)
    a = radians(theta)
    u = xx * cos(a) - zz * sin(a)
    w = xx * sin(a) + zz * cos(a)
    coords = v(x0 + u / (m * s)), v(z0 + w / (m * s))

    def sample(field):
        return cv2.remap(field, *coords, cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT_101)

    def soft(field, size):
        return cv2.GaussianBlur(field, (0, 0), size)

    height = sample(h)
    crease = height - sample(soft(h, 1.17))
    bed = height - sample(soft(h, 3.8))
    # A rock face keeps its contrast in the distance. Add structure below
    # native resolution only to the cliffs, not the beds of old glaciers.
    base = (height + 0.46 * bed + 0.137 * crease - y0) * s * aspect
    steep = normal_map(base, z, x)[:, :, 1].copy()
    flutes = relief_noise(3487, u + 0.31 * base + 0.18 * w, w - 0.61 * base - 0.071 * u)
    knives = relief_noise(356, u - 0.33 * base, w + 0.46 * base)
    stone = flutes(1.76, 0.51, -1.47)
    gravel = knives(0.816, 1.34, 0.71)
    fracture = (0.677 - np.abs(flutes(4.21, 0.69, 2.4))) * 0.447 + (0.52 - np.abs(stone)) * 0.227
    shadow = (1.0 - grad(0.49, 0.956, steep)) * grad(51.0, 173.0, height)
    alt = base + (fracture + 0.156 * gravel) * shadow
    r = np.hypot(xx - 7.0, zz)
    # Anchor the slope out of sight of the close ground. On the shore the
    # floor of the fjord meets the ocean, elsewhere the walk ends on a spur.
    far = grad(43.0, 122.0, r)
    if kind == "summit":
        alt -= 13.0 * (1.0 - grad(28.0, 111.0, r))
        alt -= np.maximum(0.0, alt + 7.0) * (1.0 - far)
    elif kind == "meadow":
        alt -= 19.0 * (1.0 - far)
    elif kind == "shore":
        alt -= 22.0 * (1.0 - grad(66.0, 209.0, r))
        # Open water behind the gate to frame the giant at landfall.
        alt -= grad(41.0, -127.0, zz) * grad(-156.0, 43.0, xx + zz * 0.34) * 32.0
    else:
        alt -= 11.0 * (1.0 - far)
    alt -= grad(837.0 * wing, 1117.0 * wing, r) * 79.0
    alt = v(alt)
    norm = normal_map(alt, z, x)
    light = horizon(x, z, alt, sun, dmin=1.83, dmax=678.0, samples=42, blur=0.013)
    # Shelter on three length scales: fine flake, gully, lee of a ridge.
    detail = alt - soft(alt, 1.28)
    weather = alt - soft(alt, 5.47)
    cirque = alt - soft(alt, 17.1)
    cavity = np.clip(0.837 + 0.312 * detail + 0.071 * weather + 0.026 * cirque, 0.273, 1.0)
    drift = 0.57 * steep + 0.33 * norm[:, :, 1] + 0.097 * grad(-37.0, 46.0, alt)
    drift += np.clip(-0.059 * weather, -0.15, 0.11) + 0.047 * stone + 0.034 * gravel
    result = v(np.dstack((xx, alt, zz, norm, light, drift, cavity)))
    if not np.isfinite(result).all():
        raise ValueError(f"{kind} survey failed")
    folder.mkdir(exist_ok=True, parents=True)
    with NamedTemporaryFile(dir=folder, suffix=".npy", delete=False) as handle:
        scratch = Path(handle.name)
        np.save(handle, result, allow_pickle=False)
    scratch.replace(dest)
    return result


@lru_cache(maxsize=3)
def ridge(kind, draft):
    data = geography(kind, draft)
    z, x = data.shape[:2]
    piece = Shape.__new__(Shape)
    piece.data = data.reshape(-1, 9)
    piece.indices = gridcols(x, z)[:, ::-1]
    return piece


def mountains(s, kind):
    sheet = ridge(kind, s.small)
    snow = {"summit": 1.0, "meadow": 0.18, "shore": 0.0, "ice": 0.98}[kind]
    s.add(sheet, surf=mat("675449", 0.0, 0.786, 0.0, 0.0, 430, snow, float(kind == "shore")))
