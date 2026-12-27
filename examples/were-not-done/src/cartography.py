"""Make die-cut coastlines and a spherical geographic atlas from open vector data."""

from space import *
import shapefile
from shapely import (
    box,
    union_all,
    make_valid,
    Polygon,
    geometry,
    segmentize,
    transform,
    intersection,
)
import json


def pieces(g):
    if g.is_empty:
        return
    if isinstance(g, Polygon):
        yield g
    elif hasattr(g, "geoms"):
        for sub in g.geoms:
            yield from pieces(sub)


def mapxy(a):
    x, y = np.radians(a[:, 0] - 11.4), np.radians(a[:, 1])
    lat = 52 * rad
    scale = 9.8 * np.sqrt(
        2.0 / (1.0 + np.sin(lat) * np.sin(y) + np.cos(lat) * np.cos(y) * np.cos(x))
    )
    return np.stack(
        (
            scale * np.cos(y) * np.sin(x),
            scale * (np.cos(lat) * np.sin(y) - np.sin(lat) * np.cos(y) * np.cos(x)),
        ),
        axis=-1,
    )


def cartouche():
    batch = []
    with shapefile.Reader(str(CACHE / "countries.zip")) as f:
        for record in f.iterShapeRecords():
            r = record.record
            if (r["CONTINENT"] == "Europe" or r["ADM0_A3"] in ["CYP", "CYN"]) and r[
                "ADM0_A3"
            ] != "RUS":
                g = make_valid(geometry.shape(record.shape.__geo_interface__))
                batch.extend(pieces(g.intersection(box(-27.0, 33.0, 42.0, 71.6))))
    full = transform(union_all(batch), mapxy)
    # Retain island silhouettes, remove sub-pixel splinters.
    land = make_valid(full.simplify(0.0035)).buffer(0.0002)
    result = []
    for g in sorted(pieces(land), key=lambda p: -p.area):
        if g.area < 0.0005:
            continue
        lines = [list(g.exterior.coords)[:-1]] + [
            list(k.coords)[:-1] for k in g.interiors if Polygon(k).area > 0.002
        ]
        result.append([np.round(points, 5).tolist() for points in lines])
    (ASSETS / "coast.json").write_text(json.dumps(result, separators=(",", ":")))
    print("Coastlines", len(result), len(result[0][0]), land.bounds)


if __name__ == "__main__":
    cartouche()
