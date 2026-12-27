"""Height of the medal's relief from open geographic data.
Equal-area azimuthal projection, centre 11.4 E / 52 N. Quantities in metres
are exaggerated solely in the Z direction, as on a physical relief map.
"""

from form import *
from cartography import *
from heights import download, ACK
from concurrent.futures import ThreadPoolExecutor
from scipy.spatial import Delaunay
from scipy.ndimage import map_coordinates, gaussian_filter
from shapely import contains_xy, prepare


def invert(x, y):
    r = np.hypot(x, y)
    phi = 52.0 * rad
    t = 2.0 * np.arcsin(r / 19.6)
    sx = np.sin(t)
    cx = np.cos(t)
    h = sx / np.maximum(r, 1e-8)
    lng = 11.4 * rad + np.arctan2(x * h, cos(phi) * cx - y * sin(phi) * h)
    lat = np.arcsin(cx * sin(phi) + y * h * cos(phi))
    return lng, lat


def heights(pts, z=6):
    lng, lat = invert(*pts.T)
    xyz = np.column_stack([0.5 + lng / tau, 0.5 - np.arcsinh(np.tan(lat)) / tau]) * (1 << z)
    which = np.floor(xyz).astype("i")
    ids, inv = np.unique(which, axis=0, return_inverse=True)
    locs = (xyz - which) * 256.0 - 0.5
    output = np.zeros(len(pts), "f")
    tiles = [(z, int(i), int(j)) for i, j in ids]
    print("Terrain for", len(tiles), "local tiles", flush=True)

    def sample(k):
        a = download(tiles[k])
        where = np.nonzero(inv == k)[0]
        return where, map_coordinates(a, locs[where][:, ::-1].T, order=1, mode="nearest")

    with ThreadPoolExecutor(5) as pool:
        for i, (wh, val) in enumerate(pool.map(sample, range(len(tiles)))):
            output[wh] = val
            if (i + 1) % 25 == 0:
                print("sampled", i + 1, flush=True)
    return output, tiles


def forge(pitch=0.0081):
    regions = json.loads((ASSETS / "coast.json").read_text())
    polygons = [Polygon(main, holes) for main, *holes in regions]
    land = make_valid(union_all(polygons))
    prepare(land)
    lowx, lowy, highx, highy = land.bounds
    y, x = np.mgrid[lowy : highy : pitch * 0.8660254, lowx:highx:pitch]
    x[1::2] += pitch * 0.5
    rng = np.random.default_rng(108)
    x += rng.uniform(-0.11, 0.11, x.shape) * pitch
    y += rng.uniform(-0.11, 0.11, y.shape) * pitch
    ok = contains_xy(land, x, y)
    pts = np.column_stack([x[ok], y[ok]])
    outlines = []
    for p in polygons:
        shape = segmentize(p, pitch * 0.923)
        for g in [shape.exterior, *shape.interiors]:
            outlines.append(np.array(g.coords)[:-1])
    contour = np.unique(np.vstack(outlines), axis=0)
    pts = np.concatenate((pts, contour))
    tri = Delaunay(pts).simplices
    q = pts[tri]
    inside = contains_xy(land, *q.mean(axis=1).T)
    side = np.roll(q, -1, axis=1) - q
    inside &= np.sum(side**2, axis=-1).max(axis=1) < (pitch * 2.47) ** 2
    tri = tri[inside]
    print(len(pts), len(tri), pts.min(axis=0), pts.max(axis=0), flush=True)
    h, tiles = heights(pts)
    h[ok.sum() :] = 0
    np.savez_compressed(
        ASSETS / "europa.npz",
        p=v(pts),
        h=np.rint(h).astype("i2"),
        tri=tri.astype("i4"),
        tiles=np.array(tiles),
        ack=ACK,
    )
    print(float(h.max()), np.argmax(h))


@lru_cache(None)
def relief():
    data = np.load(ASSETS / "europa.npz")
    p, h, tri = data["p"], data["h"].astype("f"), data["tri"]
    height = 0.076 + np.clip(h / 2000.0, 0.0, 1.62) ** 0.816 * 0.101
    xyz = np.column_stack([p, height])
    edges = tri[:, [[0, 1], [1, 2], [2, 0]]].reshape(-1, 2)
    keys = edges.min(axis=1).astype("int64") * len(p) + edges.max(axis=1)
    ids, ix, n = np.unique(keys, return_counts=True, return_index=True)
    border = edges[ix[n == 1]]
    # Only coastline edges are extruded. The adjacent triangles share their normals.
    a, b = xyz[border[:, 0]], xyz[border[:, 1]]
    reset = a.copy()
    reset[:, 2] = -0.114
    drop = b.copy()
    drop[:, 2] = -0.114
    coords = np.stack([a, reset, drop, b], axis=1)
    faces = (np.arange(len(border))[:, None] * 4 + np.array([[0, 1, 2, 0, 2, 3]])).reshape(-1, 3)
    return join(Shape(xyz, tri, uv=np.c_[p[:, 0] * 0.0, height]), Shape(coords, faces))


if __name__ == "__main__":
    forge()
