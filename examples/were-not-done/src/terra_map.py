"""Build the geographic arrays sampled by terra_lens.wgsl.

The top half is a 8192 x 4096 field for Europe. Below it are the whole
Earth and the two MODIS / weather fields. The lower right quadrant includes
atmospheric integrals and a native-resolution VIIRS pass for low orbits.

Run src/terra_sources.py --fetch before building. Only the derived array
is mapped while the film is being rendered.
"""

import os
from functools import lru_cache
import numpy as np
from space import CACHE

WORLD = (-180, 90, 180, -90)  # west, north, east, south
EUROPE = (-27, 76, 57, 28)
DETAIL = (-9.5, 54.05, -9.5 + 8192.0 / 240.0, 41.25)
SIZE = 8192
VERSION = "terra-atlas-v3"
OUT = CACHE / (VERSION + ".npy")


def _load(basename, color=False):
    import cv2

    path = CACHE / ("terra_" + basename)
    data = cv2.imread(str(path), cv2.IMREAD_COLOR if color else cv2.IMREAD_GRAYSCALE)
    if data is None:
        raise ValueError(f"Could not decode {path}")
    return data


def _coast(size, bounds):
    """16.4 fixed-point coverage on a 2x grid. Preserve estuaries and deltas."""
    import shapefile
    import cv2

    width, height = size
    w, n, e, s = bounds
    xy0 = np.array([w, n])
    zoom = np.array([width * 2.0 / (e - w), height * 2.0 / (s - n)])
    data = np.zeros((height * 2, width * 2), "u1")

    def part(shape):
        left, bot, right, top = shape.bbox
        if left > e or right < w or bot > n or top < s:
            return []
        v = np.asarray(shape.points)
        p = np.rint(((v - xy0) * zoom - 0.5) * 16).astype("i")
        return [r for r in np.split(p, shape.parts[1:]) if len(r) > 1]

    def source(layer):
        return shapefile.Reader(str(CACHE / f"ne_10m_{layer}.zip"))

    with source("land") as r:
        for shape in r.iterShapes():
            loops = part(shape)
            if loops:
                cv2.fillPoly(data, loops, 255, shift=4)
    if bounds == EUROPE:
        # Keep the sub-pixel river signal proportional to width.
        rivers = np.zeros_like(data)
        with source("rivers_lake_centerlines") as r:
            for segment in r.iterShapeRecords():
                loops = part(segment.shape)
                if not loops or segment.record.featurecla != "River":
                    continue
                rank = max(0, segment.record.scalerank)
                depth = round(132 / (1.0 + 0.27 * rank))
                cv2.polylines(rivers, loops, False, depth, 1, cv2.LINE_AA, 4)
        cv2.subtract(data, rivers, dst=data)
        del rivers
    with source("lakes") as r:
        for shape in r.iterShapes():
            loops = part(shape)
            if loops:
                cv2.fillPoly(data, loops, 0, shift=4)
    return cv2.resize(data, size, interpolation=cv2.INTER_AREA)


def _radiance(field):
    """Suppress black-level noise and sharpen only measured local maxima."""
    import cv2

    blurred = cv2.GaussianBlur(field, (0, 0), 1.85)
    raised = cv2.addWeighted(field, 1.42, blurred, -0.42, -6.0)
    x = np.arange(256) / 249.0
    return cv2.LUT(raised, np.rint(np.minimum(1.0, x**1.39) * 255.0).astype("u1"))


def _hemispheres(template, rate, dst, detail=None):
    """Crop before resampling so only one large hemisphere is resident."""
    import cv2

    H, W = dst.shape
    w, n, e, s = EUROPE
    mid = round(W * (-w) / (e - w))
    for tile, west, x0, x1, a, b in [("B1", -90, w, 0, 0, mid), ("C1", 0, 0, e, mid, W)]:
        raw = _load(template.format(tile))
        assert raw.shape == (rate * 90, rate * 90)
        if detail is not None:
            dw, dn, de, ds = DETAIL
            j = round(-dw * rate)
            lo, hi = (0, j) if west else (j, 8192)
            x = round((dw - west) * rate) + lo
            detail[:, lo:hi] = raw[
                round((90 - dn) * rate) : round((90 - ds) * rate), x : x + hi - lo
            ]
        cut = raw[(90 - n) * rate : (90 - s) * rate, (x0 - west) * rate : (x1 - west) * rate]
        if detail is not None:
            cut = _radiance(cut)
        dst[:, a:b] = cv2.resize(cut, (b - a, H), interpolation=cv2.INTER_AREA)
        del cut, raw


def _emission(dst, bounds):
    """Bloom from the urban field and population-weighted metropolitan cores.

    The fourth channel is low-frequency irradiance above the ground. It
    contributes to both the air and the underside of low-lying clouds.
    """
    import shapefile
    import cv2

    H, W = dst.shape[:2]
    w, n, e, s = bounds
    lights = dst[:, :, 1].copy()
    cores = np.zeros((H, W), "u1")
    with shapefile.Reader(str(CACHE / "ne_10m_populated_places_simple.zip")) as r:
        for record in r.iterRecords():
            x, y = record.longitude, record.latitude
            if x < w or y < s or x > e or y > n:
                continue
            u, v = (x - w) * W / (e - w) - 0.5, (n - y) * H / (n - s) - 0.5
            m = np.sqrt(max(1000, record.pop_max) / 1e6)
            pxkm = H / ((n - s) * 111.2)
            sig = np.clip((0.6 + 1.25 * m) * pxkm, 0.41, 7.0)
            ew = sig / max(0.3, np.cos(np.radians(y)))
            x0, x1 = max(0, int(u - 3 * ew)), min(W, int(u + 3 * ew + 1))
            y0, y1 = max(0, int(v - 3 * sig)), min(H, int(v + 3 * sig + 1))
            kernel = np.exp(
                -0.5
                * (
                    ((np.arange(x0, x1) - u) / ew) ** 2
                    + ((np.arange(y0, y1) - v)[:, None] / sig) ** 2
                )
            )
            value = kernel * min(255, 60 + 144 * m + 14 * record.adm0cap)
            sub = cores[y0:y1, x0:x1]
            np.maximum(sub, value.astype("u1"), out=sub)
    cv2.max(lights, cores, dst=lights)
    # A small canopy over villages and roads, a broader one over a city.
    base = cv2.addWeighted(lights, 1.0, cores, 0.31, 0.0)
    sigma = 1.35 if bounds == WORLD else 5.85
    glow = cv2.GaussianBlur(base, (0, 0), sigma * 1.35, sigmaY=sigma)
    quarter = cv2.resize(base, (W // 4, H // 4), interpolation=cv2.INTER_AREA)
    far = cv2.GaussianBlur(quarter, (0, 0), sigma * 1.26, sigmaY=sigma * 0.98)
    glow = cv2.addWeighted(glow, 0.77, cv2.resize(far, (W, H)), 0.42, 0.0)
    dst[:, :, 1] = lights
    dst[:, :, 3] = glow


def _geography(atlas):
    import cv2

    region = atlas[:4096]
    world = atlas[4096:6144, :4096]
    detail = np.empty((3072, 8192), "u1")
    _hemispheres("BlackMarble_2016_{}_gray.jpg", 240, region[:, :, 1], detail)
    from terra_urban import illuminate

    illuminate(atlas, _radiance(detail), DETAIL)
    del detail
    _hemispheres("gebco_08_rev_elev_{}_grey_geo.tif", 120, region[:, :, 0])
    world[:, :, 0] = cv2.resize(
        _load("gebco_08_rev_elev_21600x10800.jpg"), (4096, 2048), interpolation=cv2.INTER_AREA
    )
    world[:, :, 1] = cv2.resize(
        _radiance(_load("BlackMarble_2016_3km_gray.jpg")),
        (4096, 2048),
        interpolation=cv2.INTER_AREA,
    )
    for bounds, field in [(EUROPE, region), (WORLD, world)]:
        field[:, :, 2] = _coast((field.shape[1], field.shape[0]), bounds)
        _emission(field, bounds)


def _color(atlas):
    import cv2

    world = atlas[4096:6144, 4096:]
    region = atlas[6144:, :4096]
    raw = _load("world.200408.3x21600x10800.jpg", True)
    h, w = world.shape[:2]
    world[:, :, :3] = cv2.resize(raw, (w, h), interpolation=cv2.INTER_AREA)[:, :, ::-1]
    left, top, right, bottom = EUROPE
    sub = raw[(90 - top) * 60 : (90 - bottom) * 60, (left + 180) * 60 : (right + 180) * 60]
    region[:, :, :3] = cv2.resize(sub, (w, h), interpolation=cv2.INTER_AREA)[:, :, ::-1]
    del raw, sub
    # The source cloud composite serves as a synoptic-scale coverage field.
    # Density and lighting inside the high and low decks are evaluated in 3D.
    climate = _load("cloud_combined_2048.jpg")
    world[:, :, 3] = cv2.resize(climate, (w, h), interpolation=cv2.INTER_CUBIC)
    pxperdeg = climate.shape[1] / 360.0
    x = ((np.arange(w, dtype="f") + 0.5) * (right - left) / w + left + 180) * pxperdeg - 0.5
    y = (90 - top + (np.arange(h, dtype="f") + 0.5) * (top - bottom) / h) * pxperdeg - 0.5
    from terra_fronts import fronts

    humidity = cv2.remap(climate, *np.meshgrid(x, y), cv2.INTER_CUBIC)
    region[:, :, 3] = fronts(humidity, atlas[:4096, :, 2], EUROPE)


def _build():
    import cv2
    import terra_sources
    import terra_atmosphere

    terra_sources.check()
    original = cv2.getNumThreads()
    data = np.zeros((SIZE, SIZE, 4), "u1")
    try:
        cv2.setNumThreads(min(4, original))
        _geography(data)
        _color(data)
        terra_atmosphere.bake(data[6144:6656, 4096:])
    finally:
        cv2.setNumThreads(original)
    return data


@lru_cache(maxsize=1)
def atlas():
    if not OUT.exists():
        part = CACHE / f"{VERSION}-{os.getpid()}.npy"
        try:
            np.save(part, _build())
            if not OUT.exists():
                part.replace(OUT)
        finally:
            part.unlink(missing_ok=True)
    data = np.load(OUT, allow_pickle=False, mmap_mode="r")
    if data.shape != (SIZE, SIZE, 4) or data.dtype != "u1":
        raise ValueError(f"Unexpected Terra atlas format in {OUT}")
    return data


if __name__ == "__main__":
    from time import perf_counter

    t = perf_counter()
    a = atlas()
    print(OUT, a.shape, f"{perf_counter() - t:.2f} s")
