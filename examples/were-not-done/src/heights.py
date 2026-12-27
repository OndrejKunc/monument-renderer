"""Decode Mapzen's Terrarium elevation numbers; extract a local metric height field."""

from pathlib import Path
from space import *
from PIL import Image
from concurrent.futures import ThreadPoolExecutor
import urllib.request, time, hashlib

ACK = "Terrain Tiles by Mapzen. Europe terrain data produced using Copernicus data and information funded by the European Union - EU-DEM layers. Global GMTED2010 and SRTM terrain data courtesy of the U.S. Geological Survey."


def download(item):
    z, i, j = item
    path = CACHE / f"h-{z}-{i}-{j}.png"
    url = f"https://s3.amazonaws.com/elevation-tiles-prod/terrarium/{z}/{i}/{j}.png"
    if not path.is_file():
        for k in range(3):
            try:
                with urllib.request.urlopen(url, timeout=22) as resp:
                    raw = resp.read()
                if not raw.startswith(b"\x89PNG"):
                    raise ValueError("not elevation data")
                path.write_bytes(raw)
                break
            except OSError:
                if k == 2:
                    raise
                time.sleep(0.71)
    ar = np.asarray(Image.open(path), dtype=np.int32)
    return (ar[:, :, 0] * 256 + ar[:, :, 1] - 32768 + ar[:, :, 2] / 256.0).astype("f")


def montblanc(lon=6.865, lat=45.835, z=12, n=5):
    tiles = 2**z
    xt = tiles * (lon + 180) / 360
    yt = tiles * (1 - asinh(tan(lat * rad)) / pi) * 0.5
    i, j = int(xt) - n // 2, int(yt) - n // 2
    xp, yp = (xt - i) * 256, (yt - j) * 256
    resolution = 40075016.68 * cos(lat * rad) / tiles / 256
    grid = [(z, i + a, j + b) for b in range(n) for a in range(n)]
    with ThreadPoolExecutor(4) as worker:
        dem = np.stack(list(worker.map(download, grid)))
    dem = dem.reshape(n, n, 256, 256).transpose(0, 2, 1, 3).reshape(n * 256, n * 256)
    print(dem.shape, resolution, dem.min(), dem.max(), np.unravel_index(dem.argmax(), dem.shape))
    np.savez_compressed(
        ASSETS / "montblanc.npz",
        h=np.rint(dem).astype("i2"),
        center=v([xp, yp]),
        m=resolution,
        source=np.array(grid),
        ack=ACK,
    )


if __name__ == "__main__":
    montblanc()
