"""Numerical optical-depth and diffuse sky tables for the Earth pass.

Units are kilometres. A spherical, exponential atmosphere, an ozone layer
and an isotropic closure for orders two and above. Sky rays integrate the
angle-dependent first order at render time. See assets/terra-credits.md.
"""

import numpy as np
from terra import RADIUS as R

TOP = 120.0
RAY = np.array([0.005802, 0.013558, 0.033100], dtype="f")
MIE = 0.003996
EXT = 0.004440
OZONE = np.array([0.000650, 0.001881, 0.000085], dtype="f")


def _dip(h):
    return np.sqrt(h * (2.0 * R + h)) / (R + h)


def _smooth(x):
    x = np.clip(x, 0.0, 1.0)
    return x * x * (3.0 - 2.0 * x)


def _direct(cols=1024, rows=256, count=112):
    h = TOP * np.linspace(0.0, 1.0, rows, dtype="f")[:, None] ** 2
    mu = np.linspace(0.0, 1.0, cols, dtype="f") ** 2 * 1.22 - 0.012 - _dip(h)
    mu = np.minimum(1.0, mu)
    b = (R + h) * mu
    distance = np.sqrt(b * b + (TOP - h) * (2.0 * R + TOP + h)) - b
    tr, tm, to = (np.zeros_like(distance) for _ in range(3))
    for j in range(count):
        u = ((j + 0.5) / count) ** 2
        ds = distance * ((j + j + 1) / count**2)
        x = distance * u
        d2 = h * (2.0 * R + h) + x * (2.0 * b + x)
        height = np.maximum(0.0, d2 / (np.sqrt(R * R + d2) + R))
        tr += ds * np.exp(-height / 8.0)
        tm += ds * np.exp(-height / 1.2)
        to += ds * np.maximum(0.0, 1.0 - np.abs(height - 25.0) / 15.0)
    total = tr[:, :, None] * RAY + tm[:, :, None] * EXT + to[:, :, None] * OZONE
    disk = _smooth(0.5 + (mu + _dip(h)) / 0.00930)
    return np.exp(-total) * disk[:, :, None]


def _multiple(direct, width=256, height=128, rays=52, segments=32):
    """Hemispherical paths plus a dark diffuse ground term.

    Stratify the sphere in elevation, then rotate each stratum by the
    golden angle. The direction integration includes a single sun pass
    and a unit external illumination pass for the next-order ratio.
    """
    import cv2

    h = (TOP * np.linspace(0.0, 1.0, height, dtype="f") ** 2)[:, None]
    mu = np.linspace(-0.34, 1.0, width, dtype="f")
    horizontal = np.sqrt(np.maximum(0.0, 1.0 - mu * mu))
    result = np.zeros((height, width, 3), "f")
    gain = np.zeros((height, 1, 3), "f")

    def received(e, k):
        x = np.sqrt(np.clip((k + _dip(e[:, None]) + 0.012) / 1.22, 0.0, 1.0)) * (
            direct.shape[1] - 1
        )
        y = np.broadcast_to(np.sqrt(e[:, None] / TOP) * (direct.shape[0] - 1), x.shape)
        return cv2.remap(direct, x, y, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)

    # End-weighted quadrature resolves aerosols near the viewer and surface.
    u = np.linspace(0.0, 1.0, segments + 1, dtype="f")
    blend = np.where(u < 0.5, 2.0 * u * u, 1.0 - 2.0 * (1.0 - u) ** 2)
    for k in range(rays):
        m = (k + 0.5) * 2.0 / rays - 1.0
        cosaz = np.cos(2.399963229728653 * k)
        st = horizontal * np.float32(cosaz * np.sqrt(1.0 - m * m)) + mu * m
        b = (R + h) * m
        ground = m < -_dip(h)
        limit = np.where(
            ground,
            -b - np.sqrt(np.maximum(0.0, b * b - h * (2.0 * R + h))),
            np.sqrt(b * b + (TOP - h) * (2.0 * R + TOP + h)) - b,
        )
        tr = np.ones((height, 3), "f")
        for s, t in zip(blend, blend[1:]):
            x = limit * (0.5 * (s + t))
            ds = limit * (t - s)
            d2 = h * (2.0 * R + h) + x * (2.0 * b + x)
            e = np.clip(d2 / (np.sqrt(R * R + d2) + R), 0.0, TOP)
            sun = ((R + h) * mu + x * st) / (R + e)
            r = np.exp(-e / 8.0) * RAY
            a = np.exp(-e / 1.2)
            o = np.maximum(0.0, 1.0 - np.abs(e - 25.0) / 15.0) * OZONE
            beta = r + a * EXT + o
            atten = np.exp(-ds * beta)
            weight = tr * (1.0 - atten) * (r + a * MIE) / np.maximum(beta, 1.0e-10)
            tr *= atten
            # Variation in phase around a given incoming direction is
            # retained for the direct solar scattering feeding this table.
            rayleigh = 0.75 * (1.0 + st**2)
            beam = received(e[:, 0], sun)
            gain += weight[:, None, :]
            result += beam * weight[:, None, :] * (rayleigh / (4.0 * np.pi))[None, :, None]
        sr = ((R + h) * mu + limit * st) / R
        received_ground = received(np.zeros(height, "f"), sr)
        result += (
            received_ground
            * np.maximum(0.0, sr)[:, :, None]
            * (0.12 / np.pi)
            * tr[:, None, :]
            * ground[:, :, None]
        )
    return (result / rays) / np.maximum(0.05, 1.0 - gain / rays)


def _encode(data):
    return np.rint(np.clip(data, 0.0, 1.0) ** 0.25 * 255.0).astype("u1")


def bake(tile):
    direct = _direct()
    indirect = _multiple(direct)
    tile[:256, :1024, :3] = _encode(direct)
    tile[:128, 1024:1280, :3] = _encode(indirect * 16.0)
