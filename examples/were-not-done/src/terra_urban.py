"""Night lighting down to the central European districts.

VIIRS provides the geographic signal and relative intensity. ESA
WorldCover's built-up class modulates it within each measurement.
Individual street lights below that scale are an artistic simulation.
"""

from pathlib import Path
import struct
import zlib

import cv2
import numpy as np
from terra_sources import SOURCES

# Atlas x, packed width, north-west corner, samples per geographic degree.
# The subtiles use all four channels for a two by two light sample quad.
CORES = (
    (5376, 1024, 0.70, 49.70, 600.0),  # Paris
    (6400, 768, -1.44, 52.33, 600.0),  # London
    (7168, 1024, 7.25, 46.33, 576.0),  # Po Valley
)


def _layer(path: Path):
    """Read the tiled, deflated categorical IFD of one verified COG.

    Files contain only their TIFF directory, the 1/8-resolution raster
    and smaller overviews. No TIFF inflation above one 1024² block.
    """
    raw = path.read_bytes()
    if raw[:4] != b"II*\0":
        raise ValueError(f"Unexpected TIFF format in {path}")
    pos = struct.unpack_from("<I", raw, 4)[0]
    while pos:
        count = struct.unpack_from("<H", raw, pos)[0]
        tags = {}
        for i in range(count):
            key, kind, n, location = struct.unpack_from("<HHII", raw, pos + 2 + 12 * i)
            if key in (324, 325) and kind == 4 and n > 1:
                tags[key] = struct.unpack_from(f"<{n}I", raw, location)
            else:
                tags[key] = location
        if tags[256] == 4500:
            layout = [tags[k] for k in (257, 258, 259, 277, 317, 322, 323)]
            if layout != [4500, 8, 8, 1, 1, 1024, 1024] or len(tags[324]) != 25:
                raise ValueError(f"Unexpected ESA overview layout in {path}")
            out = np.empty((4500, 4500), "u1")
            for i, (start, length) in enumerate(zip(tags[324], tags[325])):
                y = (i // 5) * 1024
                x = (i % 5) * 1024
                category = zlib.decompress(raw[start : start + length])
                block = np.frombuffer(category, "u1").reshape(1024, 1024)
                piece = out[y : y + 1024, x : x + 1024]
                piece[:] = np.where(block[: piece.shape[0], : piece.shape[1]] == 50, 255, 0)
            return out
        pos = struct.unpack_from("<I", raw, pos + 2 + count * 12)[0]
    raise ValueError(f"Missing overview in {path}")


def _project(x, y, rate, w, h):
    return x + (np.arange(w, dtype="f") + 0.5) / rate, y - (np.arange(h, dtype="f") + 0.5) / rate


def _sample(out, orig, X, Y, west, north, rate):
    ix = np.flatnonzero((X >= west) & (X < west + 3.0))
    iy = np.flatnonzero((Y > north - 3.0) & (Y <= north))
    if ix.size and iy.size:
        mx = (X[ix] - west) * 1500.0 - 0.5
        my = (north - Y[iy]) * 1500.0 - 0.5
        ratio = 1500.0 / rate
        # Integrate each footprint. The categories are discrete, so prepare
        # the proper antialiasing filter before evaluating the pixel centre.
        f = cv2.GaussianBlur(orig, (0, 0), ratio * 0.443)
        buf = cv2.remap(f, *np.meshgrid(mx, my), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
        out[iy[0] : iy[-1] + 1, ix[0] : ix[-1] + 1] = buf


def _redistribute(signal, built, rate):
    """Keep broad radiance while locating its sources on built surfaces."""
    viirs = signal.astype("f") / 255.0
    area = built.astype("f") / 255.0
    weight = np.sqrt(area)
    neighbourhood = cv2.GaussianBlur(weight, (0, 0), rate * 0.0097)
    cluster = weight / np.maximum(0.17, neighbourhood)
    # Measured non-urban sources (airports, quays) also emit light.
    scale = 0.076 + 0.54 * weight + 0.338 * np.minimum(cluster, 2.4)
    lit = viirs * scale
    roads = np.minimum(0.62, np.sqrt(cv2.GaussianBlur(viirs, (0, 0), rate * 0.0106))) * area
    return np.clip((lit + 0.32 * roads) * 255.0, 0.0, 255.0).astype("u1")


def _store(out, values):
    h, w = out.shape[:2]
    out[:] = values.reshape(h, 2, w, 2).transpose(0, 2, 1, 3).reshape(h, w, 4)


def illuminate(atlas, detail, extent):
    west, north, east, south = extent
    X, Y = _project(west, north, 240.0, 8192, 3072)
    built = np.zeros(detail.shape, "u1")
    crops = []
    for base, width, x, y, rate in CORES:
        a, b = _project(x, y, rate, width * 2, 1024)
        crops.append((base, width, rate, a, b, np.zeros((1024, width * 2), "u1")))
    for source in SOURCES:
        if not source.overview:
            continue
        tile = source.path.name.split("_")[-2]
        x = float(tile[4:]) * (1.0 if tile[3] == "E" else -1.0)
        y = float(tile[1:3]) + 3.0
        raw = _layer(source.path)
        _sample(built, raw, X, Y, x, y, 240.0)
        for _, _, rate, a, b, city in crops:
            _sample(city, raw, a, b, x, y, rate)
        del raw
    # The published night field repeats native samples on a finer
    # geographic grid. Reconstruct a smooth response before relighting.
    signal = cv2.GaussianBlur(detail, (0, 0), 1.37, sigmaY=1.04)
    lit = _redistribute(signal, built, 240.0)
    weight = np.minimum(np.clip((X + 6.0) * 2.0, 0.0, 1.0), np.clip((18.0 - X) * 2.0, 0.0, 1.0))
    mask = weight[None, :] * np.clip((54.0 - Y[:, None]) * 2.0, 0.0, 1.0)
    combined = (lit * mask + signal * (1.0 - mask)).astype("u1")
    _store(atlas[6656:, 4096:], combined)
    for base, width, rate, a, b, city in crops:
        uv = np.meshgrid((a - west) * 240.0 - 0.5, (north - b) * 240.0 - 0.5)
        exposed = cv2.remap(signal, *uv, cv2.INTER_CUBIC)
        _store(atlas[6144:6656, base : base + width], _redistribute(exposed, city, rate))
