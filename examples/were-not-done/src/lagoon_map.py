"""Local planar measurements for Venice. See assets/lagoon-credits.md.

The renderer reads only the resulting 2-D survey. No web access during
scene construction. Explicit --fetch downloads an Overpass snapshot.
"""

from pathlib import Path
import math
import re
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
SURVEY = ROOT / "assets" / "lagoon-plan.npz"
NOTICE = (
    "© OpenStreetMap contributors. Local planar extract, ODbL 1.0. "
    "https://www.openstreetmap.org/copyright "
    "https://opendatacommons.org/licenses/odbl/1-0/"
)
BASE = "[out:json][timeout:105][bbox:45.4196,12.3125,45.4475,12.3546]"
# Separate the large building and polygon requests from relation assembly.
QUERIES = (
    (
        "src",
        "2026-12-26T12:21:35Z",
        "(way[building];rel[building];way[natural=coastline];way[waterway=canal];"
        "way[natural=water];way[place=island];way[leisure=park];way[landuse=forest];"
        "way[landuse=grass];way[man_made=pier];way[bridge];); out tags geom;",
    ),
    (
        "delta",
        "2026-12-26T12:22:35Z",
        "(rel[natural=water];rel[place=island];rel[place=islet];way[man_made=quay];"
        "way[barrier=retaining_wall];way[place=islet];way[natural=land];); "
        "out tags geom(45.407,12.300,45.46,12.366);",
    ),
    (
        "shapes",
        "2026-12-26T12:23:36Z",
        "(rel[building];rel[place=island];rel[place=islet];rel[natural=water][water=canal];"
        "way[leisure=garden];way[natural=tree_row];way[man_made=tower];way[natural=wood];"
        "node[natural=tree];); out body geom;",
    ),
)
HOUSE, CHURCH, TOWER, CANOPY = 1, 2, 3, 4
LAND, CANAL, GREEN, PIER, BRIDGE, TREE, CENTRE, ROW = range(10, 18)


def measure(nodes):
    # Local, small-area metric approximation. Rotate the axes onto the
    # waterside facade of Palazzo Ducale, positive Z out into the basin.
    u = math.atan2(20.05, 70.99)
    c, s = math.cos(u), math.sin(u)
    coord = np.array(
        [[(n["lon"] - 12.33894) * 78234.0, -(n["lat"] - 45.43404) * 111180.0] for n in nodes]
    )
    return np.rint(
        ((coord - [84.18, 59.86]) @ np.array([[c, s], [-s, c]]) + [21.75, -25.5]) * 1000
    ).astype("i")


def osm_records(fetch=False, latest=False):
    import json, gzip, urllib.parse, urllib.request

    results = {}
    for suffix, date, query in QUERIES:
        f = ROOT / ".cache" / ("lagoon_" + suffix + ".json")
        if fetch:
            spec = BASE + ("" if latest else f'[date:"{date}"]') + ";" + query
            url = "https://overpass-api.de/api/interpreter?" + urllib.parse.urlencode(
                dict(data=spec)
            )
            request = urllib.request.Request(
                url,
                headers={
                    "User-Agent": "WeAreNotDone/1.0 Venice scenery",
                    "Accept-Encoding": "gzip",
                },
            )
            with urllib.request.urlopen(request, timeout=137) as r:
                body = r.read()
                if r.getheader("Content-Encoding") == "gzip":
                    body = gzip.decompress(body)
            if "elements" not in json.loads(body):
                raise ValueError("Missing survey data")
            f.parent.mkdir(parents=True, exist_ok=True)
            f.write_bytes(body)
        data = json.loads(f.read_bytes())
        if data.get("remark"):
            raise ValueError(data["remark"])
        for e in data["elements"]:
            if e["type"] == "relation" and "members" not in e:
                continue
            results[(e["type"], e["id"])] = e
    return (results[k] for k in sorted(results))


def classify(a):
    if a.get("place") in ("island", "islet"):
        return LAND
    if a.get("natural") == "water":
        return CANAL
    if a.get("waterway") == "canal":
        return CENTRE
    if a.get("natural") == "tree":
        return TREE
    if a.get("natural") == "tree_row":
        return ROW
    if a.get("man_made") == "pier":
        return PIER
    if a.get("man_made") == "tower" or a.get("building") in ("tower", "bell_tower"):
        return TOWER
    if a.get("building") in ("church", "chapel", "cathedral", "basilica"):
        return CHURCH
    if a.get("building") in ("roof", "hut", "shed"):
        return CANOPY
    if "building" in a:
        return HOUSE
    if (
        a.get("leisure") in ("garden", "park")
        or a.get("landuse") in ("grass", "forest")
        or a.get("natural") == "wood"
    ):
        return GREEN
    if "bridge" in a:
        return BRIDGE


def number(a):
    m = re.match(r"^\s*(\d+(\.\d+)?)", a or "")
    return float(m.group(1)) if m else 0.0


def assemble(e):
    from shapely import LineString, get_coordinates
    from shapely.ops import polygonize

    if e["type"] == "node":
        yield 1, measure([e])
    elif e["type"] == "way":
        q = measure(e["geometry"])
        closed = np.array_equal(q[0], q[-1])
        yield (1 if closed else 0), q[:-1] if closed else q
    else:
        for role, sign in [("outer", 1), ("inner", -1)]:
            lines = [
                LineString(measure(m["geometry"]))
                for m in e["members"]
                if m.get("geometry") and m["role"] == role and len(m["geometry"]) > 1
            ]
            for p in polygonize(lines):
                yield sign, get_coordinates(p.exterior).astype("i")[:-1]


def build(fetch=False, latest=False):
    from collections import Counter

    raw = []
    features = []
    ptr = 0
    for e in osm_records(fetch, latest):
        attributes = e["tags"]
        category = classify(attributes)
        if not category:
            continue
        height = number(attributes.get("height"))
        levels = number(attributes.get("building:levels"))
        code = -e["id"] if e["type"] == "relation" else e["id"]
        for sign, nodes in assemble(e):
            if not len(nodes):
                continue
            features.append(
                [code, category, sign, ptr, len(nodes), round(height * 100.0), round(levels * 10.0)]
            )
            raw.append(nodes)
            ptr += len(nodes)
    table = np.asarray(features, "<i8")
    np.savez_compressed(
        SURVEY, records=table, vertices=np.concatenate(raw).astype("<i4"), notice=NOTICE
    )
    print(
        SURVEY.name,
        len(features),
        "rings / open lines / points",
        ptr,
        "vertices",
        Counter(table[:, 1].tolist()),
    )


def read():
    with np.load(SURVEY, allow_pickle=False) as data:
        p = data["vertices"].astype("d") * 0.001
        rows = data["records"].tolist()
    for code, kind, role, i, n, h, levels in rows:
        yield code, kind, role, p[i : i + n], h * 0.01, levels * 0.1


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--fetch", action="store_true", help="fetch the original snapshot dates")
    parser.add_argument("--latest", action="store_true", help="fetch current data instead")
    args = parser.parse_args()
    build(args.fetch or args.latest, args.latest)
