"""Walking Still • bind-space reflectance, skin relief and stromal fibres.

The geometry is already shaded by its baked cavity. We add the capillary
bed, sebaceous areas, wrinkles and follicles before the local head studies
contribute their registered pore relief and pigment, when available.

Four sheets use a cylindrical unwrap about the bind-space head, then one
seamless micro-detail sheet and a magnified view of the iris. Values are
linear, including on disk. A source change invalidates only this local cache.
"""

from functools import lru_cache
from hashlib import sha256
from pathlib import Path
import os

import cv2
import numpy as np


SIDE = 2048
F = np.float32
STORE = Path(__file__).resolve().parents[1] / ".cache" / "walker"


def transition(a, b, x):
    w = np.clip((x - a) / (b - a), 0.0, 1.0)
    return w * w * (3.0 - 2.0 * w)


def pack(*bands):
    return np.clip(0.5 + 255.0 * np.stack(np.broadcast_arrays(*bands), axis=2), 0, 255).astype("u1")


def grain(rng, cols, rows=None):
    """Tileable cubic value noise, specified as number of ridges per sheet."""
    rows = rows or cols
    knots = rng.standard_normal((rows, cols), dtype=F)
    knots = np.pad(knots, 2, mode="wrap")
    dx, dy = max(1, round(2 * SIDE / cols)), max(1, round(2 * SIDE / rows))
    return cv2.resize(knots, (SIDE + 2 * dx, SIDE + 2 * dy), interpolation=cv2.INTER_CUBIC)[
        dy : dy + SIDE, dx : dx + SIDE
    ]


def band(rng, scale, count, decay=0.63, ratio=0.553):
    z = np.zeros((SIDE, SIDE), F)
    for i in range(count):
        n = scale * 2**i
        z += decay**i * grain(rng, n, round(n * ratio))
    return z


def scatter(rng, count, r, spread=1.0):
    """Irregular elliptical roots, made in a separate scalar field."""
    q = np.zeros((SIDE, SIDE), F)
    st = rng.integers(0, SIDE, (2, count))
    q[st[0], st[1]] = rng.uniform(0.26, 0.967, count)
    q = cv2.GaussianBlur(q, (0, 0), r, sigmaY=r * spread)
    return np.minimum(1.0, q * (6.03 * r * r * spread))


def complexion(woman):
    rng = np.random.default_rng(576531 + int(woman))
    x = ((np.arange(SIDE, dtype=F)[None, :] + 0.5) / SIDE - 0.5) * 0.49
    y = (np.arange(SIDE, dtype=F)[:, None] + 0.5) / SIDE * 0.29 + 1.403
    # Keep the landmarks stable when the two travellers stand together.
    az = abs(x)
    w = float(woman)
    jitter = 0.00043 * band(rng, 64, 3, 0.43)
    hx = az + 0.43 * jitter
    hy = y + 0.46 * jitter
    mouth = 1.50164 + 0.00229 * w

    def spot(px, py, rx, ry):
        return np.exp(-(((hx - px) / rx) ** 2) - ((hy - py) / ry) ** 2)

    # Hemoglobin sits beneath a quieter melanin field. The latter is broken
    # into warm and cool patches at several physical scales.
    red = (
        0.067 * band(rng, 17, 5, 0.641)
        + 0.032 * band(rng, 121, 3, 0.681)
        + 0.33 * spot(0.067, 1.545, 0.043, 0.024)
        + 0.291 * spot(0.005, 1.535, 0.021, 0.015)
        + 0.16 * spot(0.201, 1.536, 0.027, 0.039)
        + 0.18 * spot(0.017, 1.468, 0.035, 0.021)
    )
    red += 0.25 * spot(0.094, 1.506, 0.036, 0.034) * (1.0 - w)
    pigment = 0.044 * band(rng, 29, 6, 0.71) + 0.011 * grain(rng, 1561, 1033)
    pigment += 0.018 * band(rng, 6, 3, 0.54)
    pigment *= 0.91 - 0.11 * w
    freckles = 0.69 * scatter(rng, 2883, 1.97, 1.53) + 0.43 * scatter(rng, 11608, 0.987, 1.49)
    freckles *= (
        0.29 + 1.38 * spot(0.062, 1.544, 0.047, 0.021) + 0.87 * spot(0.004, 1.551, 0.027, 0.018)
    )
    pigment += 0.473 * freckles * (0.8 + 0.2 * w)
    red += 0.22 * freckles

    # Concentric folds follow the orbital rim. Soft alar creases sweep around
    # the nose and down towards the mouth. The ridges are encoded in relief
    # independently of the dye map so that they turn with the light.
    arch = 1.567 + 0.0027 * ((hx - 0.035) / 0.021) ** 2 + 0.0013 * np.sin(107 * x)
    bag = 1.559 + 0.0047 * ((hx - 0.035) / 0.025) ** 2 + 0.001 * np.sin(96 * x)
    folds = 0.57 * np.exp(-(((hy - arch) / 0.00078) ** 2)) * spot(0.036, 1.568, 0.018, 0.009)
    folds += 0.372 * np.exp(-(((hy - bag) / 0.00073) ** 2)) * spot(0.037, 1.56, 0.024, 0.01)
    for i in range(3):
        crease = 1.575 - 0.0039 * i + (0.19 - 0.131 * i) * (hx - 0.069) + 0.173 * jitter
        folds += 0.254 * np.exp(-(((hy - crease) / 0.00041) ** 2)) * spot(0.067, 1.57, 0.013, 0.009)
    dx = hx - 0.0168 - 0.614 * (1.532 - hy) + 7.26 * (1.531 - hy) ** 2
    folds += 0.369 * np.exp(-((dx / 0.00123) ** 2)) * spot(0.026, 1.517, 0.019, 0.019)
    folds += 0.159 * spot(0.018, 1.529, 0.0029, 0.006)
    for i in range(3):
        line = 1.6037 + i * 0.0063 + 0.0017 * np.sin(x * 92.0 - i * 0.703) + 0.386 * jitter
        folds += 0.168 * np.exp(-(((hy - line) / 0.00052) ** 2)) * spot(0.021, 1.612, 0.057, 0.024)
    folds *= 1.0 - 0.57 * w
    sockets = spot(0.035, 1.573, 0.026, 0.014) + 0.3 * spot(0.038, 1.562, 0.023, 0.009)
    brow = spot(0.034, 1.591, 0.026, 0.0046)
    freckles = None
    pigment += 0.089 * sockets + 0.106 * brow + 0.151 * folds
    pigment += 0.047 * spot(0.065, 1.511, 0.026, 0.028)
    red += 0.102 * sockets + 0.067 * folds

    # Vermilion border and central tubercle. The lateral notch is asymmetrical.
    centre = mouth - (0.000127 + 0.00037 * w) * np.exp(-((az / 0.0059) ** 2))
    centre -= 0.00072 * transition(0.014, 0.025, az)
    pair = np.exp(-(((az - 0.0057) / 0.00471) ** 2))
    upper = (0.00617 + 0.00181 * pair + 0.000273 * w) * (1.0 - 0.14 * transition(0.009, 0.017, az))
    lower = (0.00697 + 0.000874 * w) + 0.000316 * pair
    lip_edge = transition(0.0276 - 0.0031 * w, 0.0137, hx)
    line = centre + 0.314 * jitter
    extent = transition(0.028 - 0.0042 * w, 0.0237 - 0.0042 * w, hx)
    top = transition(0.00261, -0.00193, hy - (line + upper * lip_edge))
    bottom = transition(-0.00237, 0.00163, hy - (line - lower * lip_edge))
    lips = top * bottom * extent
    division = np.exp(-(((hy - line) / 0.000536) ** 2)) * extent
    grooves = 0.56 * grain(rng, 732, 73) + 0.71 * grain(rng, 413, 116)
    grooves *= lips
    red += 0.581 * lips
    pigment += 0.104 * lips + 0.097 * grooves + 0.111 * division
    pigment += 0.087 * transition(0.003, 0.007, hy - mouth) * lips
    # Penned ducts and the tiny blue-grey shadow of the hair under the jaw.
    beard = np.zeros_like(red)
    if not woman:
        h = np.interp(
            az,
            [0.0, 0.019, 0.029, 0.042, 0.083, 0.105, 0.127, 0.148, 0.176],
            [1.483, 1.487, 1.501, 1.509, 1.523, 1.535, 1.559, 1.548, 1.507],
        ).astype(F)
        beard = (
            transition(0.011, -0.008, hy - h + 0.94 * jitter)
            * transition(1.421, 1.457, hy)
            * transition(0.187, 0.134, hx)
        )
        top_lip = (
            transition(0.029, 0.016, hx)
            * transition(1.503, 1.512, hy + 0.29 * hx)
            * transition(1.526, 1.52, hy + 0.28 * hx)
        )
        beard = np.maximum(beard, top_lip) * np.maximum(0.0, 1.0 - 1.48 * lips)
        points = scatter(rng, 107432, 0.683, 1.66)
        beard *= 0.85 + 0.212 * band(rng, 63, 3, 0.72)
        pigment += (0.241 + 0.632 * points) * beard
        red -= 0.127 * beard
        del points
    pore = scatter(rng, 137850, 0.697, 1.51)
    pigment += 0.094 * pore
    # Coefficients are ratios to the base of each character. More light can
    # emerge in the red channel, especially through a backlit ear or fingertip.
    red = np.maximum(-0.57, red)
    bright = np.exp(-pigment)
    r = bright * np.exp(-0.122 * red)
    g = bright * np.exp(-0.562 * red - 0.193 * division)
    b = bright * np.exp(-0.467 * red - 0.118 * division + 0.124 * sockets)
    albedo = pack(r / 1.5, g / 1.5, b / 1.5, lips)
    del bright, r, g, b, red, pigment, brow, sockets, top, bottom, division
    relief = -0.317 * folds - 0.163 * grooves - 0.068 * pore + 0.036 * band(rng, 251, 3, 0.81)
    dx = cv2.Sobel(relief, cv2.CV_32F, 1, 0, ksize=3)
    dy = cv2.Sobel(relief, cv2.CV_32F, 0, 1, ksize=3)
    # Dense oil film over the nose and inner cheek, matte stubble elsewhere.
    wetness = (
        0.196
        + 0.54 * spot(0.0, 1.552, 0.019, 0.037)
        + 0.196 * spot(0.037, 1.562, 0.023, 0.023)
        + 0.26 * spot(0.013, 1.606, 0.061, 0.024)
        + 0.513 * lips
        + 0.139 * band(rng, 33, 4, 0.72)
        - 0.22 * beard
    )
    thin = (
        0.141
        + 0.634 * spot(0.198, 1.535, 0.044, 0.042)
        + 0.411 * spot(0.01, 1.535, 0.023, 0.019)
        + 0.287 * lips
        + 0.218 * spot(0.038, 1.572, 0.019, 0.009)
    )
    relief_map = pack(0.5 - 0.447 * dx, 0.5 - 0.719 * dy, thin, wetness)
    return albedo, relief_map


def epidermis():
    rng = np.random.default_rng(71)
    tile = 0.081 * band(rng, 83, 4, 0.741, 0.94) + 0.031 * grain(rng, 1467, 1231)
    # Ducts cut through a fine crossed relief and carry a soft annular ridge.
    binary = rng.random((SIDE, SIDE), dtype=F)
    binary = (binary > 0.984) * (binary - 0.974) * 39.0
    d = cv2.GaussianBlur(binary, (0, 0), 1.16)
    ring = cv2.GaussianBlur(binary, (0, 0), 2.471)
    height = tile - 0.82 * d * 7.4 + 0.21 * ring * 25.0
    nx = cv2.Sobel(height, cv2.CV_32F, 1, 0, ksize=3)
    ny = cv2.Sobel(height, cv2.CV_32F, 0, 1, ksize=3)
    return pack(
        0.5 - 0.39 * nx, 0.5 - 0.39 * ny, 0.49 + tile - 0.9 * d, 0.45 + 1.24 * tile + 0.71 * d
    )


def iris(sources):
    """Radial fibres and a ragged collarette. One region per character."""
    from walker_projection import stromal_detail

    rng = np.random.default_rng(583)
    xx = (np.arange(SIDE, dtype=F)[None, :] + 0.5) * (4.7 / SIDE)
    x = (xx * 2.0) % 4.7 - 2.35
    y = (xx - 2.35).T
    r = np.sqrt(x * x + y * y)
    angle = np.arctan2(y, x)
    jitter = 0.017 * band(rng, 9, 5, 0.416, 1.0)
    s = r + 0.54 * jitter
    angular = angle + 0.042 * np.sin(11.0 * s + 13.0 * angle) + 0.017 * jitter
    rad = ((angular / (2 * np.pi) + 0.5) * SIDE).astype(F)
    row = (s * SIDE * 0.641).astype(F)
    strands = cv2.remap(grain(rng, 551, 9), rad, row, cv2.INTER_LINEAR, borderMode=cv2.BORDER_WRAP)
    strands += 0.47 * cv2.remap(
        grain(rng, 957, 13), rad, row, cv2.INTER_LINEAR, borderMode=cv2.BORDER_WRAP
    )
    web = (
        0.41 * strands + 0.214 * np.sin(137 * angle + 21 * s) + 0.21 * band(rng, 109, 3, 0.71, 1.0)
    )
    spokes = cv2.remap(grain(rng, 51, 4), rad, row, cv2.INTER_LINEAR, borderMode=cv2.BORDER_WRAP)
    cracks = cv2.remap(
        grain(rng, 89, 6), rad, row * 0.67, cv2.INTER_LINEAR, borderMode=cv2.BORDER_WRAP
    )
    collar = np.exp(-(((s - 0.41 - 0.024 * web - 0.029 * spokes) / 0.073) ** 2))
    mottled = stromal_detail(sources, angle, r)
    rays = 0.478 + 0.261 * web + 0.171 * spokes + 0.096 * cracks + 0.027 * collar + 1.29 * mottled
    rays *= transition(1.046, 0.887, s + jitter * 0.41 + 0.017 * spokes)
    edge = transition(0.697, 1.036, s + jitter + 0.023 * cracks)
    blood = cv2.remap(
        grain(rng, 243, 9), rad, row * 0.27, cv2.INTER_LINEAR, borderMode=cv2.BORDER_WRAP
    )
    veins = np.exp(-(((blood - 0.137) / 0.091) ** 2)) * transition(1.126, 2.1, s)
    return pack(rays, edge, collar, veins)


def layers():
    from walker_projection import references

    return _layers(references())


def fingerprint(sources):
    h = sha256()
    for module in ("atlas", "projection", "likeness", "portrait", "elysian", "form", "mesh"):
        h.update(Path(__file__).with_name("walker_" + module + ".py").read_bytes())
    for asset in ("male.npz", "female.npz"):
        h.update((Path(__file__).resolve().parents[1] / "assets" / "walker" / asset).read_bytes())
    for name, image in zip(("Walker", "Eira"), sources):
        h.update(name.encode())
        h.update(sha256(image).digest() if image else b"numerical")
    return h.hexdigest()[:16]


@lru_cache(maxsize=1)
def _layers(sources):
    from walker_projection import transfer

    STORE.mkdir(exist_ok=True, parents=True)
    identity = fingerprint(sources)
    file = STORE / ("portraits-" + identity + ".npy")
    if not file.exists():
        temp = STORE / ("portraits-" + identity + "-" + str(os.getpid()) + ".npy")
        sheets = np.lib.format.open_memmap(temp, mode="w+", shape=(6, SIDE, SIDE, 4), dtype="u1")
        try:
            for index, encoded in enumerate(sources):
                u = 2 * index
                sheets[u : u + 2] = complexion(bool(index))
                transfer(bool(index), encoded, sheets[u], sheets[u + 1])
            sheets[4] = epidermis()
            sheets[5] = iris(sources)
        finally:
            del sheets
        if not file.exists():
            os.replace(temp, file)
        else:
            temp.unlink(missing_ok=True)
    return np.load(file, mmap_mode="r")
