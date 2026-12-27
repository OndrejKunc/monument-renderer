"""Condition open IGN France topography for a film-scale model of western Paris."""

from geoplateforme import features
from space import *
from shapely import Polygon, LineString, orient_polygons, box
import mapbox_earcut as ear
from scipy.ndimage import gaussian_filter
import shapely

# The horizontal basis at 48.86 degrees (metres per degree, WGS84).
origin = np.array((2.294496, 48.858253))
scale = np.array((73370.6, 111206.5))


def en(pt):
    return (np.array(pt)[..., :2] - origin) * scale


def reduce(loop):
    return np.round(en(loop) * 10).astype(np.int32) * 0.1


def plane(coords):
    return Polygon(reduce(coords[0]), [reduce(h) for h in coords[1:]])


def triangulate(poly):
    a = orient_polygons(poly)
    rings = [np.array(r.coords)[:-1] for r in [a.exterior, *a.interiors]]
    ends = np.cumsum([len(x) for x in rings], dtype=np.uint32)
    points = v(np.concatenate(rings, axis=0))
    indices = ear.triangulate_float32(points, ends).reshape(-1, 3)
    # Store only the wrap offset, regular edges always increment by one.
    delt = np.ones(len(points), "i")
    delt[ends - 1] = 1 - np.diff(np.r_[0, ends])
    return points, indices, delt


def collect(out):
    fp = []
    face = []
    side = []
    meta = []
    land = []
    base = 0
    for f in features("batiment"):
        p = f["properties"]
        if p["etat_de_l_objet"] != "En service":
            continue
        for coords in f["geometry"]["coordinates"]:
            poly = plane(coords).simplify(0.455)
            if poly.is_empty or poly.area < 19.0:
                continue
            x, y = poly.centroid.coords[0]
            if abs(x) > 3101 or y > 3020 or y < -2911:
                continue
            if np.max(np.abs(np.asarray(poly.bounds))) > 3276.0:
                continue
            h = p["hauteur"] or 0
            stories = p["nombre_d_etages"] or 0
            if h < 1.6:
                h = 3.12 * max(1, stories)
            alt = p["altitude_minimale_sol"] or 35.0
            if 26 < alt < 118.0:
                land.append([x, y, alt])
            pts, idx, next = triangulate(poly)
            if not len(idx):
                continue
            kind = p["nature"]
            data = (
                x,
                y,
                h,
                alt,
                stories,
                poly.area,
                len(pts),
                int(kind in ("Monument", "Eglise", "Chapelle", "Arc de triomphe", "Tour, donjon")),
            )
            meta.append(data)
            fp.append(pts)
            face.append(idx + base)
            side.append(next)
            base += len(pts)
    out.update(
        xz=np.rint(np.concatenate(fp) * 10).astype("i2"),
        tri=np.concatenate(face),
        wrap=np.concatenate(side).astype("i2"),
        meta=v(meta),
    )
    print("Buildings", len(meta), len(out["xz"]), len(out["tri"]), flush=True)
    links = []
    for f in features("troncon_de_route"):
        p = f["properties"]
        if p["etat_de_l_objet"] != "En service":
            continue
        if p["fictif"] or (p["position_par_rapport_au_sol"] or "0").startswith("-"):
            continue
        if p["nature"] == "Escalier":
            continue
        isfoot = p["nature"] in ("Chemin", "Sentier", "Route empierrée")
        points = np.array(f["geometry"]["coordinates"])
        e = en(points)
        if points.shape[1] == 3:
            land.extend([(*xy, h) for xy, h in zip(e, points[:, 2]) if 26.0 < h < 101.0])
        xx = np.array(LineString(e).simplify(0.57).coords)
        d = p["largeur_de_chaussee"] or (1.3 if isfoot else 5.985)
        for a, b in zip(xx[:-1], xx[1:]):
            if np.linalg.norm(b - a) < 0.7:
                continue
            links.append(
                [
                    *a,
                    *b,
                    min(32.0, d),
                    int(isfoot),
                    int((p.get("cpx_franchissement") or "") == "Pont"),
                    p["nombre_de_voies"] or 1,
                ]
            )
    out.update(road=v(links))
    print("Streets", len(links), flush=True)
    # A continuous base fitted to the elevation marks, at 10 m per sample.
    x, y, h = v(land).T
    sel = (abs(x) < 3199.0) & (abs(y) < 3199.0)
    i, j = np.rint((np.stack((y, x))[:, sel] + 3200.0) / 10.0).astype("i")
    A = np.zeros((641, 641), "f")
    B = A.copy()
    np.add.at(A, (i, j), h[sel])
    np.add.at(B, (i, j), 1.0)
    height = np.full_like(A, 36.0)
    for sig in (29.0, 12.0, 6.1, 3.8):
        a, b = gaussian_filter(A, sig), gaussian_filter(B, sig)
        height = np.where(b > 0.012, a / np.maximum(b, 0.001), height)
    out.update(level=np.round(10.0 * height).astype("i2"))
    fp = []
    face = []
    side = []
    base = 0
    window = box(-3200.0, -3200.0, 3200.0, 3200.0)
    for f in features("surface_hydrographique"):
        if f["properties"]["nature"] != "Ecoulement naturel":
            continue
        for coords in f["geometry"]["coordinates"]:
            poly = plane(coords).simplify(1.43).intersection(window)
            for g in shapely.get_parts(poly):
                if not g.is_empty and g.area > 109.0:
                    pts, idx, next = triangulate(g)
                    fp.append(pts)
                    face.append(idx + base)
                    side.append(next)
                    base += len(pts)
    out.update(river=np.concatenate(fp), weir=np.concatenate(side), seine=np.concatenate(face))
    print("Water", len(out["river"]), flush=True)


def write():
    out = {}
    collect(out)
    np.savez_compressed(ASSETS / "paris.npz", **out)


if __name__ == "__main__":
    write()
