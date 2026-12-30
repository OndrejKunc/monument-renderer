"""Periodic, multi-scale 3D density fields. No photographic smoke elements."""

import numpy as np
import wgpu as g


def thermal(cache, n=128):
    from .cache import texture

    return texture(cache / f"thermal{n}.npy", (n, n, n, 4), lambda: _synthesise(n))


def _synthesise(n):
    from scipy.ndimage import gaussian_filter

    rng = np.random.default_rng(11621)
    out = np.empty((n, n, n, 4), "u1")

    def shape(s, curve=0.52):
        z = 0.0
        for j in range(5):
            f = rng.standard_normal((n, n, n), dtype="f")
            a = gaussian_filter(f, s * 0.52**j, mode="wrap")
            z += a / np.std(a) * curve**j
        return np.clip(0.5 + 0.189 * z / np.std(z), 0.0, 1.0)

    for i, dist in enumerate([8.1, 5.6, 4.2, 2.4]):
        out[:, :, :, i] = (255.0 * shape(dist, 0.64 if i != 1 else 0.73)).astype("u1")
    return out


def upload(ctx):
    f = thermal(ctx.cache)
    n = f.shape[0]
    tex = ctx.device.create_texture(
        size=(n, n, n),
        format="rgba8unorm",
        dimension="3d",
        usage=g.TextureUsage.TEXTURE_BINDING | g.TextureUsage.COPY_DST,
    )
    ctx.queue.write_texture(
        dict(texture=tex), f, dict(bytes_per_row=n * 4, rows_per_image=n), (n, n, n)
    )
    return tex.create_view()
