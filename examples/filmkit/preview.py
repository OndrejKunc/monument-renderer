"""Small offline material arrays and a synthetic Earth for the orbit camera.

The demo keeps the exact geographic UV layout used by the production
shaders. Land coverage and the city centres are Natural Earth. Elevation,
humidity, ground colours and sprawl are deliberately procedural.
"""

from functools import lru_cache
from pathlib import Path

import cv2
import numpy as np

ASSETS = Path(__file__).with_name("assets")


def material_library(r, light=False):
    """Upload a complete array with filtered mips, including for grazing rays."""
    import wgpu as g

    with np.load(ASSETS / "materials.npz", allow_pickle=False) as data:
        a = data["light" if light else "surface"]
    layers, h, w, _ = a.shape
    levels = h.bit_length()
    tex = r.device.create_texture(
        size=(w, h, layers),
        format="rgba16float" if light else "rgba8unorm",
        usage=g.TextureUsage.TEXTURE_BINDING | g.TextureUsage.COPY_DST,
        mip_level_count=levels,
    )
    for j in range(levels):
        block = np.ascontiguousarray(a, dtype="float16" if light else "uint8")
        r.queue.write_texture(
            {"texture": tex, "mip_level": j},
            block,
            {"bytes_per_row": block.strides[1], "rows_per_image": h},
            (w, h, layers),
        )
        if h == 1:
            break
        w, h = w // 2, h // 2
        a = np.stack(
            [cv2.resize(t, (w, h), interpolation=cv2.INTER_AREA) for t in a.astype("f", copy=False)]
        )
        if light and w >= 12:
            for i, probe in enumerate(a):
                border = cv2.copyMakeBorder(probe, 0, 0, 3, 3, cv2.BORDER_WRAP)
                a[i] = cv2.GaussianBlur(border, (7, 5), 0.273 + 0.084 * j)[:, 3:-3]
    return tex.create_view(dimension="2d-array")


def tile(masks, north, south, seed):
    h, w, _ = masks.shape
    rng = np.random.default_rng(seed)

    def noise(n):
        low = rng.standard_normal((n, n * 2), dtype=np.float32)
        return cv2.resize(low, (w, h), interpolation=cv2.INTER_CUBIC)

    def u8(x):
        return np.clip(x, 0, 255).astype("u1")

    land = masks[:, :, 1] / np.float32(255)
    latitude = np.abs(np.linspace(north, south, h, dtype="f")[:, None])
    terrain = noise(16) * 0.47 + noise(62) * 0.33 + noise(164) * 0.22 + noise(561) * 0.12
    ridges = np.exp(-3.2 * np.abs(terrain))
    rocks = land * (9 + np.clip(noise(19) + 0.6, 0, 2.4) * (8 + 47 * ridges))
    field = np.empty((h, w, 4), "u1")
    field[:, :, 0] = u8(rocks)
    field[:, :, 1:] = masks
    halos = cv2.GaussianBlur(masks[:, :, 0], (0, 0), 2.3)
    suburbs = np.clip(7.5 + noise(391) * 7, 0, 20) * halos
    field[:, :, 1] = u8(masks[:, :, 0] * 1.17 + suburbs * land)
    field[:, :, 3] = u8(1.7 * masks[:, :, 2] + 0.35 * suburbs)

    sand = np.exp(-(((latitude + 4 * terrain - 24) * 0.092) ** 2))
    snow = np.clip((latitude - 61 + terrain * 6) / 15 + rocks * 0.004, 0, 1)
    sea = np.array([9.0, 29.0, 57.0], dtype="f")
    green = np.array([66.0, 83.0, 49.0], dtype="f")
    albedo = green + sand[:, :, None] * np.array([135.0, 84.0, 73.0], dtype="f")
    albedo *= np.clip(0.95 + 0.22 * terrain + 0.11 * ridges, 0.35, 1.5)[:, :, None]
    albedo += (232.0 - albedo) * snow[:, :, None]
    colour = np.empty_like(field)
    colour[:, :, :3] = u8(sea + land[:, :, None] * (albedo - sea))
    colour[:, :, 3] = u8(104 + noise(9) * 39 + noise(25) * 30 + noise(74) * 16 + noise(164) * 7)
    return field, colour


@lru_cache(1)
def globe():
    """Lay out two geographic scales plus the atmospheric scattering LUT."""
    from terra_atmosphere import bake

    data = np.zeros((8192, 8192, 4), "u1")
    with np.load(ASSETS / "coasts.npz", allow_pickle=False) as maps:
        for name, north, south, geo, rgb, seed in (
            ("world", 90, -90, data[4096:6144, :4096], data[4096:6144, 4096:], 431),
            ("europe", 76, 28, data[:4096], data[6144:, :4096], 1121),
        ):
            for out, a in zip((geo, rgb), tile(maps[name], north, south, seed)):
                cv2.resize(a, (out.shape[1], out.shape[0]), dst=out, interpolation=cv2.INTER_CUBIC)
    bake(data[6144:6656, 4096:])
    return data


@lru_cache(1)
def earth_texture():
    """Global RGBA colour + cloud sheet for shaders with equirectangular UVs."""
    with np.load(ASSETS / "coasts.npz", allow_pickle=False) as masks:
        _, colour = tile(masks["world"], 90, -90, 431)
    return cv2.resize(colour, (4096, 2048), interpolation=cv2.INTER_CUBIC)
