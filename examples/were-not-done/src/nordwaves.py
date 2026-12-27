"""Three gravity-wave bands on periodic domains, advected in Fourier space.
For each time step store the Lagrangian displacement, slopes, compression and a
persistent (decaying) breaking-wave field. The mesh and hull sample the same data.
No captured water or photographic displacement maps are used.
"""

from space import *
from scipy.fft import ifft2, fftfreq

# Six banks of 128 temporal tiles, alternating position and derivatives.
N0 = 224
BORDER = (256 - N0) // 2
FRAMES = 128
# (period-m, duration-sec, dominant k, target rms-m, steepness, +/- storage ranges)
BANDS = np.asarray(
    [
        (164.0, 8.0, 0.181, 0.452, 1.127, 1.92, 0.982),
        (24.7, 4.0, 1.271, 0.0623, 1.242, 0.266, 0.971),
        (3.17, 2.0, 9.788, 0.00613, 1.316, 0.026, 0.841),
    ]
)
# The integer value 128 denotes the exact rest surface.
VERSION = "nord-field-3"
SIZE = (8192, 6144, 4)


def spectrum(i):
    extent, duration, ko, rms, rough, xyz_unit, grad_unit = BANDS[i]
    freq = (tau * fftfreq(N0, extent / N0)).astype("f")
    kx, kz = np.meshgrid(freq, freq)
    k = np.maximum(0.00001, np.hypot(kx, kz))
    dx, dz = kx / k, kz / k
    # Deep water gravity waves with a capillary tail. The dispersion is snapped
    # to whole periods so a single packet can be sampled at arbitrary time.
    phase = np.rint(np.sqrt(9.81 * k + 7.13e-5 * k**3) * duration / tau) * tau / duration
    n = k / ko
    # Radial energy ~ k^-3 with an enhanced peak. Another factor of k^-1
    # comes from Cartesian density when assembling circular shells.
    sigma = np.where(n < 1.0, 0.112, 0.187)
    boost = np.exp(-0.5 * ((np.sqrt(n) - 1.0) / sigma) ** 2)
    envelope = np.exp(-1.28 / n**2) * np.power(n, -4.0) * 2.761**boost
    envelope *= np.exp(-0.86 * (k * extent / (N0 * pi)) ** 8)
    # A primary wave train and a cross-sea reflected from the fjord walls.
    axis = np.interp(i, (0, 1, 2), (0.928, 1.168, 1.273))
    main = np.maximum(0.0, dx * np.cos(axis) + dz * np.sin(axis))
    side = np.maximum(0.0, -dx * 0.953 + dz * 0.303)
    opposing = np.maximum(0.0, dx * 0.297 - dz * 0.955)
    weight = 0.057 + main ** (5.0 + 2.0 * i) + 0.383 * side**5 + 0.391 * opposing**4
    rng = np.random.default_rng(692713 + 17 * i)
    amplitude = (rng.normal(size=k.shape) + 1j * rng.normal(size=k.shape)) * np.sqrt(
        envelope * weight
    )
    amplitude[0, 0] = 0
    amplitude *= (
        rms * N0 * N0 / sqrt(0.5 * np.abs(amplitude).ravel().dot(np.abs(amplitude).ravel()))
    )
    amp = amplitude.astype("complex64")
    # Re[h exp(i k.x)] creates a converging horizontal displacement at crests.
    pack = np.stack(
        [
            amp * (1j * rough * dx),
            amp,
            amp * (1j * rough * dz),
            amp * (1j * kx),
            amp * (1j * kz),
            amp * (-rough * kx * dx),
            amp * (-rough * kz * dz),
            amp * (-rough * kz * dx),
        ]
    )
    pack = pack.astype("complex64")
    for j in range(FRAMES):
        a = np.exp((-1j * duration * j / FRAMES) * phase).astype("complex64")
        ux, h, uz, sx, sz, xx, zz, xz = ifft2(
            pack * a[None, :, :], workers=2, overwrite_x=True
        ).real
        J = (1 + xx) * (1 + zz) - xz * xz
        yield ux, h, uz, J, sx, sz, xx, zz, xz


def signed(q, r):
    return np.clip(np.rint(q * (127.0 / r) + 128.0), 1.0, 255.0).astype("uint8")


def encode(ocean, i, report=False):
    extent, duration, ko, rms, rough, xyz_unit, grad_unit = BANDS[i]
    activity = np.zeros((FRAMES, N0, N0), "f")

    def store_band(j, slot, arrays):
        # Tile all 768 pages in a 24 x 32 grid. The halo guarantees valid GPU
        # filter footprints at mip levels 0 through 4 at atlas borders.
        page = (i * 2 + slot) * FRAMES + j
        col = (page % 24) * 256
        row = (page // 24) * 256
        if row + 256 > ocean.shape[0]:
            raise ValueError((ocean.shape, row, col, page))
        payload = np.stack(arrays, axis=-1)
        ocean[row : row + 256, col : col + 256, : payload.shape[-1]] = np.pad(
            payload, ((BORDER, BORDER), (BORDER, BORDER), (0, 0)), mode="wrap"
        )

    for j, fields in enumerate(spectrum(i)):
        ux, h, uz, J, sx, sz, xx, zz, xz = fields
        if report and not j:
            print(
                "rms xyzh",
                i,
                [round(float(f.std()), 4) for f in (ux, uz, h, sx, sz)],
                "Jacobian quantiles",
                np.round(np.percentile(J, [0.1, 1, 5, 50, 95, 99]), 3),
                flush=True,
            )
        store_band(j, 0, [signed(f, xyz_unit) for f in (ux, h, uz)] + [signed(1.0 - J, 1.18)])
        # A crest must be both compressed and elevated to inject foam.
        birth = np.clip((0.718 - J) * 4.0, 0.0, 1.0) * np.clip(0.646 + 0.378 * h / rms, 0.0, 1.0)
        activity[j] = birth * birth * (3.0 - 2.0 * birth)
        store_band(
            j,
            1,
            [signed(f, grad_unit) for f in (sx, sz)] + [signed(xx - zz, 1.0), signed(xz, 0.647)],
        )
    # Decaying foam, advected with the water rather than pinned to crests.
    life = np.exp(-duration / FRAMES / (0.816, 0.294, 0.13)[i])
    after = np.zeros((N0, N0), "f")
    for z in range(FRAMES * 2):
        j = z % FRAMES
        after = np.maximum(activity[j], life * after)
        if z >= FRAMES:
            col = ((i * 2 * FRAMES + j) % 24) * 256
            row = ((i * 2 * FRAMES + j) // 24) * 256
            # The centre of mass is retained in RGB, old foam replaces instantaneous J in A.
            ocean[row : row + 256, col : col + 256, 3] = np.pad(
                np.rint(after * 255.0).astype("uint8"), BORDER, mode="wrap"
            )


def build():
    import os

    CACHE.mkdir(exist_ok=True, parents=True)
    target = CACHE / (VERSION + ".npy")
    tmp = CACHE / (VERSION + f"-{os.getpid()}.npy")
    field = np.lib.format.open_memmap(tmp, mode="w+", dtype="u1", shape=SIZE)
    for i in range(len(BANDS)):
        encode(field, i, True)
    field.flush()
    del field
    if not target.is_file():
        os.replace(tmp, target)
    else:
        tmp.unlink(missing_ok=True)
    return target


@lru_cache(None)
def atlas():
    p = CACHE / (VERSION + ".npy")
    if not p.is_file():
        build()
    return np.load(p, mmap_mode="r")


def sample(points, t, idx):
    # Bilinear, matching the shader's bounded atlas domain including the halo.
    extent, duration, _, _, _, unit0, _ = BANDS[idx]
    page = t * (FRAMES / duration)
    j = int(floor(page))
    st = np.remainder(points / extent, 1.0) * N0 + BORDER
    uv = np.floor(st).astype("i")
    f = st - uv
    a = atlas()

    def read(j):
        tile = (2 * idx) * FRAMES + (j % FRAMES)
        p0 = uv + np.asarray([(tile % 24) * 256, (tile // 24) * 256])
        x, z = p0[..., 0], p0[..., 1]
        q00 = a[z, x, :3].astype("f")
        q10 = a[z, x + 1, :3].astype("f")
        q01 = a[z + 1, x, :3].astype("f")
        q11 = a[z + 1, x + 1, :3].astype("f")
        return mix(mix(q00, q10, f[..., 0:1]), mix(q01, q11, f[..., 0:1]), f[..., 1:2])

    return (mix(read(j), read(j + 1), page - j) - 128.0) * (unit0 / 127.0)


def xyz(points, t, amount):
    return (sample(points, t, 0) + sample(points, t, 1)) * amount


def heights(points, t, amount=1.0):
    points = np.asarray(points)
    q = points
    for _ in range(2):
        q = points - xyz(q, t, amount)[..., [0, 2]]
    return xyz(q, t, amount)[..., 1]


if __name__ == "__main__":
    build()
