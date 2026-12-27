"""Terrarium tensor around Glen Finnan in the Western Highlands. Local Y up,
X east, Z south. Cropped and stored in quarter metres for repeatable staging.
"""

from heights import *


def retrieve():
    lon, lat = -5.431914, 56.876285
    # Field is 32 km across. Fine foreground scarps are detailed procedurally.
    z, n = 12, 6
    f = 2**z
    xt = f * (lon + 180) / 360
    yt = f * (1 - asinh(tan(lat * rad)) / pi) * 0.5
    i, j = round(xt) - n // 2, round(yt) - n // 2
    xp, yp = (xt - i) * 256 - 0.5, (yt - j) * 256 - 0.5
    metres = 40075016.68 * cos(lat * rad) / f / 256
    tiles = [(z, i + a, j + b) for b in range(n) for a in range(n)]
    with ThreadPoolExecutor(4) as worker:
        dem = np.stack(list(worker.map(download, tiles)))
    dem = dem.reshape(n, n, 256, 256).transpose(0, 2, 1, 3).reshape(n * 256, n * 256)
    print("Finnan", dem.shape, xp, yp, metres, dem.min(), dem.max())
    np.savez_compressed(
        ASSETS / "shiel.npz",
        h=np.rint(dem * 4).astype("i2"),
        center=v([xp, yp]),
        m=metres,
        source=np.array(tiles),
        ack=ACK,
    )


if __name__ == "__main__":
    retrieve()
