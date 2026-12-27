"""Reference geometry from IGN France, BD TOPO. Store a local reproducible snapshot.
The render uses only vector outlines, road axes, levels and heights.
"""

from pathlib import Path
import urllib.request, json, gzip, time
from space import *

source = "https://data.geopf.fr/wfs/ows?SERVICE=WFS&VERSION=2.0.0&REQUEST=GetFeature&TYPENAMES=BDTOPO_V3:"
box = "2.258,48.832,2.34,48.886"


def features(layer):
    root = CACHE / "ign"
    root.mkdir(exist_ok=True, parents=True)
    index = 0
    while True:
        f = root / (layer + f"-{index}.geojson.gz")
        if not f.exists():
            url = f"{source}{layer}&SRSNAME=CRS:84&BBOX={box},CRS:84&COUNT=4000&STARTINDEX={index}&OUTPUTFORMAT=application/json"
            headers = {"User-Agent": "European architecture study 1.0", "Accept-Encoding": "gzip"}
            for i in range(5):
                try:
                    with urllib.request.urlopen(
                        urllib.request.Request(url, headers=headers), timeout=87
                    ) as r:
                        d = r.read()
                    if d[:2] == b"\x1f\x8b":
                        d = gzip.decompress(d)
                    obj = json.loads(d)
                    if "features" not in obj:
                        raise ValueError(d[:250])
                    f.write_bytes(gzip.compress(d, compresslevel=3))
                    print(layer, index, obj["numberReturned"], obj["numberMatched"], flush=True)
                    break
                except Exception as e:
                    print(e, flush=True)
                    if i == 4:
                        raise
                    time.sleep(0.8 * (i + 1))
        else:
            obj = json.loads(gzip.decompress(f.read_bytes()))
        yield from obj["features"]
        index += len(obj["features"])
        if index >= int(obj["numberMatched"]) or not len(obj["features"]):
            break


def download():
    for layer in ["batiment", "troncon_de_route", "surface_hydrographique"]:
        print(layer, sum(1 for _ in features(layer)), flush=True)


if __name__ == "__main__":
    download()
