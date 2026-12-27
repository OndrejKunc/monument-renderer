"""Mesoscale structure for the weather above Europe.

The measured cloud composite resolves synoptic features only. Advect
humidity through a few synthetic mid-latitude vortices below its scale.
This field seeds the density integrated in 3D by terra_lens.wgsl.
"""

import cv2
import numpy as np


def _curve(x):
    y = np.clip(x, 0.0, 1.0)
    return y * y * (3.0 - 2.0 * y)


def fronts(coverage, land, bounds):
    rng = np.random.default_rng(591)
    H, W = coverage.shape
    w, h = W // 2, H // 2
    west, north, east, south = bounds
    kmx = (east - west) * 74.43 / w
    kmy = (north - south) * 111.19 / h

    def noise(length, anisotropy=1.0, size=(w, h)):
        cols = max(3, round(w * kmx / length))
        rows = max(3, round(h * kmy * anisotropy / length))
        return cv2.resize(
            rng.standard_normal((rows, cols), dtype="f"), size, interpolation=cv2.INTER_CUBIC
        )

    def lookup(source, x, y):
        return cv2.remap(source, x, y, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT_101)

    def expand(source):
        return cv2.resize(source, (W, H), interpolation=cv2.INTER_CUBIC)

    # A blurred marine-air factor avoids cutting the clouds at the coastline.
    shore = cv2.resize(land, (w, h), interpolation=cv2.INTER_AREA).astype("f") / 255.0
    sea = 1.0 - cv2.GaussianBlur(shore, (0, 0), 58.0 / kmx, sigmaY=58.0 / kmy)
    x, y = np.meshgrid(np.arange(w, dtype="f"), np.arange(h, dtype="f"))
    xx = x.copy()
    yy = y.copy()
    for period, strength in [(371.0, 28.0), (118.0, 13.0), (31.0, 3.7)]:
        xx += noise(period) * (strength / kmx)
        yy += noise(period) * (strength / kmy)
    # Integrate backwards through a finite vortex field. Velocities decay
    # rapidly away from a pressure centre, so we modify small patches only.
    centres = [
        (-12.2, 46.0, 502.0, 4.06),
        (-7.1, 56.9, 381.0, 4.18),
        (-1.6, 42.4, 253.0, -2.85),
        (6.2, 39.6, 286.0, 3.12),
        (11.3, 53.8, 317.0, 4.26),
        (24.0, 45.0, 548.0, -2.66),
        (17.0, 41.5, 147.0, 4.12),
        (35.0, 39.0, 319.0, 4.97),
        (7.0, 60.0, 343.0, -3.41),
    ]
    for lon, lat, radius, turn in centres:
        cx = (lon - west) * w / (east - west) - 0.5
        cy = (north - lat) * h / (north - south) - 0.5
        wx = radius / kmx
        wy = radius / kmy
        sx = slice(max(0, int(cx - 2.9 * wx)), min(w, int(cx + 2.9 * wx)))
        sy = slice(max(0, int(cy - 2.9 * wy)), min(h, int(cy + 2.9 * wy)))
        dx = (xx[sy, sx] - cx) / wx
        dy = (yy[sy, sx] - cy) / wy
        angle = turn * np.exp(-1.13 * (dx * dx + dy * dy))
        co = np.cos(angle)
        si = np.sin(angle)
        xx[sy, sx] = cx + (co * dx - si * dy) * wx
        yy[sy, sx] = cy + (si * dx + co * dy) * wy
    water = lookup(
        0.55 * noise(186.0, 2.0)
        + 0.34 * noise(86.0, 3.1)
        + 0.27 * noise(38.0, 2.0)
        + 0.24 * noise(20.0, 1.4),
        xx,
        yy,
    )
    icy = lookup(
        0.52 * noise(138.0, 3.7) + 0.39 * noise(64.0, 4.0) + 0.18 * noise(13.0, 1.9), xx, yy
    )
    # Water vapour drawn into streaks and torn apart at the edges of cells.
    front = (
        _curve((water + 0.095 * noise(51.0) + 0.26 * sea - 0.25) * 1.13) * (0.32 + 0.181 * sea)
        + _curve((icy + 0.17 * sea - 0.49) * 1.33) * 0.337
    )
    fine = 0.092 * noise(9.0, 1.3, (W, H)) + 0.061 * noise(4.0, 1.1, (W, H))
    mixed = expand(front) + 0.79 * coverage.astype("f") / 255.0
    density = mixed + (0.47 + _curve(mixed * 3.1)) * fine
    margin = _curve(
        np.minimum.reduce((x * 0.014, y * 0.029, (w - 1 - x) * 0.014, (h - 1 - y) * 0.029))
    )
    blend = expand(margin)
    return np.clip(coverage * (1.0 - blend) + 255.0 * density * blend, 0.0, 255.0).astype("u1")
