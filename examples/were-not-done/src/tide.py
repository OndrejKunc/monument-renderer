"""Shared animated spectral surface and observations for buoyancy."""

from form import *
import nordwaves


def level(x, z, t, amount=1.0):
    return float(nordwaves.heights(np.asarray([[x, z]]), t, amount)[0])


def floatline(t, x, z, amount=1.0):
    # Fit the near water plane, not a single wave peak. The smaller vessels
    # ride across wavelets and respond most strongly to the long gravity band.
    samples = np.array(
        [
            [x, z],
            [x, z + 4.4],
            [x, z - 4.4],
            [x + 1.79, z],
            [x - 1.79, z],
            [x, z + 1.74],
            [x, z - 1.74],
        ]
    )
    center, fore, aft, right, left, a, b = nordwaves.heights(samples, t, amount)
    height = 0.27 * center + 0.21 * (a + b) + 0.155 * (fore + aft)
    pitch = atan((aft - fore) / 8.8)
    roll = atan((right - left) / 3.58) * 0.641
    return T(x, height, z) @ Z(roll) @ X(pitch)


@lru_cache(None)
def sea_floor(n=641, radius=1400.0, offshore=False):
    a = np.linspace(-1.0, 1.0, n)
    if offshore:
        t = (
            a * 183.0
            + np.sign(a) * abs(a) ** 4 * 621.0
            + np.sign(a) * abs(a) ** 9 * (radius - 804.0)
        )
    else:
        t = (
            a * 21.0
            + np.sign(a) * abs(a) ** 3 * 32.0
            + np.sign(a) * abs(a) ** 6 * 118.0
            + np.sign(a) * abs(a) ** 15 * (radius - 171.0)
        )
    x, z = np.meshgrid(t, t)
    dx, dz = np.meshgrid(np.gradient(t), np.gradient(t))
    return surface(x, x * 0.0, z, nn=(0, 1, 0), uv=np.stack((dx, dz), axis=-1), flip=True)


def sea(s, scale=1.0, radius=1400.0, n=641):
    if getattr(s, "atlas", None) is not None:
        raise ValueError("The sea uses this scene texture for spectral wave data")
    s.atlas = nordwaves.atlas()
    offshore = 0.222 < scale < 0.61
    s.add(
        sea_floor(max(n, 628), radius, offshore),
        I,
        mat("063e50", 0.15, 0.22, 0, 0.0, 100, scale, 1.0 if offshore else 0.0),
    )
