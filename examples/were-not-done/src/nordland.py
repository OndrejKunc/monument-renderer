"""Norwegian terrain for the short northward passage.
Source attribution and the unaltered tile addresses are stored with the DSM.
"""

from form import *
from heights import download, ACK
from concurrent.futures import ThreadPoolExecutor
from scipy import ndimage as ndi


def sound(lon, lat, z=12, n=4):
    tiles = 2**z
    xt = tiles * (lon + 180) / 360
    yt = tiles * (1 - asinh(tan(lat * rad)) / pi) * 0.5
    i, j = round(xt - n * 0.5), round(yt - n * 0.5)
    xp, yp = (xt - i) * 256, (yt - j) * 256
    resolution = 40075016.68 * cos(lat * rad) / tiles / 256
    grid = [(z, i + a, j + b) for b in range(n) for a in range(n)]
    with ThreadPoolExecutor(4) as worker:
        dem = np.stack(list(worker.map(download, grid)))
    dem = dem.reshape(n, n, 256, 256).transpose(0, 2, 1, 3).reshape(n * 256, n * 256)
    print(
        dem.shape,
        resolution,
        dem.min(),
        dem.max(),
        np.unravel_index(dem.argmax(), dem.shape),
        xp,
        yp,
    )
    return dict(
        h=np.rint(dem).astype("i2"),
        center=v([xp, yp]),
        m=resolution,
        source=np.array(grid),
        ack=ACK + " Norway terrain data © Kartverket under CC BY 4.0.",
    )


def geiranger():
    """A low camera on Geirangerfjord looking back inland. Heights in metres."""
    lon, lat, z, n = 7.077, 62.12, 13, 8
    q = sound(lon, lat, z, n)
    i, j = q["source"][0, 1:]
    q["eye"] = v(
        [(2127 * 256 + 546.5) * 2.0 - i * 256 - 0.5, (1138 * 256 + 399.5) * 2.0 - j * 256 - 0.5]
    )
    q["heading"] = 132.0 * rad
    print("eye, check", q["eye"], q["h"][round(q["eye"][1]), round(q["eye"][0])])
    np.savez_compressed(ASSETS / "nord_fjord.npz", **q)


if __name__ == "__main__":
    geiranger()


# All features inside the fjord are real triangles. A uniform compression of
# this particular vista keeps it inside the renderer's depth precision.
FJORD_SCALE = 0.267
SUN = (0.249, 0.319, -1.0)


@lru_cache(None)
def mountains():
    with np.load(ASSETS / "nord_fjord.npz") as data:
        h = data["h"].astype("f")
        m = float(data["m"])
        heading = float(data["heading"])
        eye = data["eye"]
    # Preserve the projected resolution of the far ridges, where each
    # radial sample covers many metres. Ignore unseen underwater faces.
    theta = np.linspace(-118.0, 117.0, 1877, dtype="f")[None, :] * rad
    radius = np.geomspace(298.0, 11973.0, 421, dtype="f")[:, None]
    x = radius * np.sin(theta)
    z = -radius * np.cos(theta)
    xy = np.stack(
        (
            eye[1] + radius * np.sin(heading + theta) / m,
            eye[0] + radius * np.cos(heading + theta) / m,
        )
    )

    def sample(grid):
        return ndi.map_coordinates(grid, xy, order=1, mode="nearest")

    y = sample(h)
    # A subtle ridge-preserving high pass restores relief averaged by the
    # original DEM. The coastline extends below the lowest possible trough.
    local = y - sample(ndi.gaussian_filter(h, 2.1))
    rim = y - sample(ndi.gaussian_filter(h, 8.4))
    # Resolve jointed granite between survey points. The perturbation is in
    # terrain coordinates, so no detail slides as the camera moves.
    rg = np.random.default_rng(7635)
    field = rg.standard_normal((271, 271), "f")

    def ledges(size):
        st = np.stack([x / size + (z + 0.186 * x) / size * 0.48, (z - 0.43 * x) / size])
        return ndi.map_coordinates(field, st, order=1, mode="grid-wrap")

    ridge = ledges(89.0) * 12.0 + ledges(33.0) * 5.7 + ledges(12.0) * 2.7
    gain = np.clip(y * 0.012, 0.0, 1.0)
    y = y + 0.413 * local + ridge * gain
    y -= np.clip(1.0 - y * 0.063, 0.0, 1.0) * 18.0
    # Topographic shadow including the far banks outside the hero shadow map.
    bearing = heading + atan2(SUN[0], -SUN[2])
    altitude = SUN[1] / hypot(*SUN[::2])
    offset = v([sin(bearing), cos(bearing)])[:, None, None] / m
    shadow = np.zeros_like(y)
    for distance in np.geomspace(19.0, 4200.0, 24):
        iy, ix = np.rint(xy + offset * np.float32(distance)).astype("i")
        high = h[np.clip(iy, 0, len(h) - 1), np.clip(ix, 0, len(h[0]) - 1)]
        shadow = np.maximum(shadow, (high - y + ridge * gain) / distance - altitude)
    horizon = np.exp(-shadow * 15.0)
    ambient = np.clip(0.663 + 0.037 * local + 0.013 * rim + 0.013 * ridge, 0.234, 0.99)
    xyz = np.stack([x, y, z], axis=-1) * FJORD_SCALE
    slope = unit(np.cross(np.gradient(xyz, axis=1), np.gradient(xyz, axis=0)))
    f = gridcols(y.shape[1], y.shape[0])
    f = f[y.ravel()[f].max(axis=1) > -16.0]
    used, f = np.unique(f, return_inverse=True)
    return Shape(
        xyz.reshape(-1, 3)[used],
        f,
        slope.reshape(-1, 3)[used],
        np.column_stack((ambient.ravel()[used], horizon.ravel()[used])),
    )


def fjord(s):
    land = mountains()
    s.add(land, I, mat("49515a", 0.017, 0.847, 0.0, 0.0, 101, FJORD_SCALE))
    p = land.data[:, :3]
    eligible = (p[:, 1] > 1.8) & (p[:, 1] < 119.0) & (land.data[:, 4] > 0.62) & (p[:, 2] < 61.0)
    points = p[eligible]
    if len(points) == 0:
        return
    g = np.random.default_rng(3179)
    stems = points[g.choice(len(points), min(len(points), 14233), replace=False)]
    # Broken treeline. The tiny trees have separate crowns and taper to a
    # stalk, to retain a human sense of scale along the fjord walls.
    a = g.uniform(-pi, pi, len(stems))
    size = (
        FJORD_SCALE
        * g.uniform(3.2, 15.2, len(stems))
        * (1.0 - np.minimum(0.731, 0.006 * stems[:, 1]))
    )
    start = stems - v([0.0, 0.711, 0.0])
    crown = lathe(
        [
            (0.046, 0.0),
            (0.134, 0.34),
            (0.061, 0.48),
            (0.137, 0.441),
            (0.093, 0.64),
            (0.11, 0.611),
            (0.0, 1.21),
        ],
        4,
        smoothness=True,
    )
    s.add(crown, series(start, size, a), mat("13201e", 0.0, 0.926, 0.0, 0.122, 102))
