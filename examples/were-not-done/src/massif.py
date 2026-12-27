"""Snow deposition and cast shadows for a pass above the Mont Blanc massif."""

from form import *
from alps_land import relief_noise, grad, horizon, normal_map, cached_terrain
from scipy.ndimage import gaussian_filter
import cv2

# One rotation for the terrain, sun and shadow bake; the peak itself lies
# at the local origin in plan. Keep the highest sampling density there.
azimuth = -0.124
summit = (-2191.0, -5072.0, -1671.0)
sunrise = (-0.617, 0.267, 0.913)
source = ASSETS / "montblanc.npz"


def axis(center, pixels, pitch):
    t = np.linspace(-1.0, 1.0, 1383, dtype="f")
    end = np.where(t < 0, center, pixels - 1 - center) * pitch
    return v(4097.0 * t + (end - 4097.0) * (0.46 * t**3 + 0.54 * t**5))


def geology():
    arr = np.load(source)
    m = float(arr["m"])
    source_h = arr["h"].astype("f")
    nz, nx = source_h.shape
    x0, z0 = arr["center"]
    x = axis(x0, nx, m)
    z = axis(z0, nz, m)
    xx, zz = np.meshgrid(x, z)
    co = v(xx / m + x0), v(zz / m + z0)

    def sample(a):
        return cv2.remap(a, *co, cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)

    # Reintroduce relief at scales smaller than the 26.6m source grid.
    # Convex rock teeth retain sharper features than the sheltered neve.
    h = sample(source_h)
    medium = h - sample(gaussian_filter(source_h, 3.8))
    teeth = h - sample(gaussian_filter(source_h, 1.08))
    shoulder = h - sample(gaussian_filter(source_h, 13.0))
    base = h + 0.627 * medium + 0.38 * teeth
    slope = normal_map(base, z, x)[:, :, 1].copy()
    cliff = 1.0 - grad(0.509, 0.936, slope)
    fault = relief_noise(819, xx + 0.234 * base + 0.18 * zz, zz - 0.32 * base - 0.169 * xx)
    chips = relief_noise(771, xx - 0.427 * base, zz + 0.372 * base)
    chips_0 = chips(63.0, 0.57, 2.4)
    ledges = 17.0 * (0.617 - np.abs(fault(123.0, 0.64))) + 8.8 * (
        0.713 - np.abs(fault(54.0, 0.81, 31.76))
    )
    stones = (
        4.37 * fault(28.0, 0.861, 11.31)
        + 2.38 * chips(17.3, 1.36, 88.0)
        + 1.01 * chips(9.96, 0.89, 97.0)
    )
    amp = 0.074 + 0.919 * cliff + 0.184 * grad(-18.0, 51.0, medium)
    surface = v(base + (ledges + 5.73 * chips_0 + stones) * amp)
    # A thin band of wind-transported snow catches on the lee side.
    lee = grad(-0.11, 0.57, np.gradient(base, z, axis=0))
    drift = grad(0.413, 0.997, slope) * lee * 2.46
    surface += drift
    normals = normal_map(surface, z, x)
    # Ambient occlusion combines local crevices, the middle ridges and
    # the broad horizon. Direct solar occlusion is independent of it.
    shade = horizon(x, z, surface, Y(-azimuth)[:3, :3] @ v(sunrise))
    am = np.clip(0.837 + shoulder / 1164.0 + medium / 217.0, 0.381, 1.0)
    am *= np.clip(0.892 + (surface - base) / 67.0 + teeth / 84.0, 0.471, 1.0)
    am *= np.clip(0.972 + (surface - cv2.GaussianBlur(surface, (7, 7), 1.14)) / 27.0, 0.49, 1.0)
    cover = 0.62 * slope + 0.183 * normals[:, :, 1] + 0.151 * grad(2913.0, 4796.0, h)
    cover += np.clip(-0.00169 * medium, -0.146, 0.146) + 0.034 * chips_0 + 0.041 * lee
    points = np.stack([xx, surface, zz], axis=2)
    return np.concatenate(
        [points, normals, shade[..., None], cover[..., None], am[..., None]], axis=2
    )


@lru_cache(1)
def ridges():
    return cached_terrain("granite", geology, __file__, source)


def mountains(s):
    s.add(ridges(), T(summit) @ Y(azimuth), mat("797677", 0.0, 0.571, 0.0, 0.0, 147))


def altitude(c, clouds=0.46):
    c.sun = sunrise
    c.key = (10.623, 5.78, 2.973)
    c.sky = (0.007, 0.043, 0.151)
    c.horizon = (0.304, 0.429, 0.594)
    c.fog = (0.196, 0.294, 0.443)
    c.sunSize = 1.007
    c.cloud = 1.249
    c.density = 0.000073
    c.rays = 0.117
    c.env = 0.957
    c.ambient = 1.36
    c.exposure = 0.557
    c.bloom = 0.753
    c.probe = (5, 0.657, 0.218)
    c.contrast = 1.193
    c.vignette = 1.374
    c.warm = 0.173
    c.type = 140.0
    c.aux[4, 0] = clouds
