"""Prepare plain sculpture geometry. Source archives and a construction preview stay in .cache."""

import sys, io, json, zipfile, hashlib, time, urllib.request
from pathlib import Path
import numpy as np
import trimesh
import fast_simplification as fs

BASE = Path(__file__).resolve().parents[1]
C = BASE / ".cache"


def simplify(v, f, count):
    if len(f) <= count:
        return v, f
    return fs.simplify(
        np.ascontiguousarray(v, dtype="d"),
        np.ascontiguousarray(f, dtype="i"),
        target_count=count,
        agg=6,
    )


def restore(n, limit=450000):
    begin = time.monotonic()
    p = C / f"scan-{n}.zip"
    if not p.exists():
        url = json.loads((BASE / "assets" / "origins.json").read_text(encoding="utf8"))[str(n)][
            "download"
        ]
        urllib.request.urlretrieve(url, p)
    z = zipfile.ZipFile(p)
    name = z.namelist()[0]
    asset = trimesh.load_mesh(
        io.BytesIO(z.read(name)), file_type=name.split(".")[-1].lower(), process=False
    )
    if name.lower().endswith(".stl"):
        # Consolidate duplicate vertices before normal calculation.
        asset.merge_vertices(merge_tex=True, merge_norm=True)
    asset.remove_unreferenced_vertices()
    b = asset.bounds
    v = (np.asarray(asset.vertices) - b.mean(0)) / (b[1] - b[0]).max()
    f = np.asarray(asset.faces)
    print(n, len(v), len(f), np.round((b[1] - b[0]) / (b[1] - b[0]).max(), 3), flush=True)
    if asset.volume < 0:
        f = f[:, ::-1]
    for cap, label in [(limit, "mesh"), (26000, "draft")]:
        v, f = simplify(v, f, cap)
        np.savez_compressed(C / f"{label}-{n}.npz", v=v.astype("f"), f=f.astype("i"))
    print(n, "saved", round(time.monotonic() - begin, 1), flush=True)


if __name__ == "__main__":
    for n in sys.argv[1:]:
        restore(int(n))
