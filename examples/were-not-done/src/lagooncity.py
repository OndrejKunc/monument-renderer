"""Plan to skyline. Houses fold over their own irregular footprints.

The hip and ridge construction uses a triangulated medial spine, including
inner courtyards. Rows of windows use facade-local bays, not world-aligned
stripes, so the inflected roots of the calli remain legible on a flyover.
"""

from form import *
from lagoon_map import (
    read,
    HOUSE,
    TOWER,
    CHURCH,
    CANOPY,
    LAND,
    CANAL,
    GREEN,
    PIER,
    BRIDGE,
    TREE,
    CENTRE,
    ROW,
)
import shapely as sh
import mapbox_earcut
from collections import defaultdict

# These individual landmarks have their own models in the stage.
HERO = {
    138803915,
    138800932,
    206333242,
    252637693,
    252637694,
    138801509,
    138804537,
    430963095,
    431003750,
    -2317795,
    138800753,
    138803888,
    410344923,
    410344936,
    584779748,
    584779749,
    -2080520,
    1135139240,
    1479988516,
    1479988518,
}
# Landing stages, including the stops mapped as standalone transportation
# buildings rather than piers. Keep the original survey untouched.
PLATFORMS = {1561045445, 1561045446, 138802511, 138803561, 138803710, 265937512, 292750092}
QUAY = 1.335
ISTRIA = mat("e5d5ba", 0.019, 0.701, 0.0, 0.08, 215)
LIME = mat("ac9b89", 0.013, 0.807, 0.0, 0.08, 215)
HAND = mat("705c51", 0.011, 0.722, 0.0, 0.073, 214)
CLAY = mat("b26748", 0.011, 0.776, 0.0, 0.01, 221)
LEAF = mat("425535", 0, 0.946, 0.0, 0.0, 223)
PLASTERS = [
    "ba6b42",
    "d39c76",
    "d8b27e",
    "ddc7a8",
    "d6ac80",
    "da905a",
    "cc926a",
    "d2b292",
    "e3ccb1",
    "a75637",
    "cb8662",
    "caac88",
    "b59374",
    "cc7d52",
    "d6ad8d",
    "be7156",
    "e1b977",
    "d39860",
    "d2957c",
    "ce8d70",
]
WALL = v([mat(color, 0.011, 0.811, 0, 0.0, 220) for color in PLASTERS])


def plate(poly, top=QUAY, bed=-1.9):
    paths = [sh.get_coordinates(x)[:-1] for x in sh.get_rings(poly)]
    ends = np.cumsum([len(x) for x in paths], dtype="uint32")
    p = np.concatenate(paths)
    triangles = mapbox_earcut.triangulate_float64(p, ends).reshape(-1, 3)
    a = np.c_[p[:, 0], np.full(len(p), top), p[:, 1]]
    lid = Shape(a, triangles[:, ::-1], (0, 1, 0), p)
    q = np.roll(a, -1, axis=0)
    q[ends - 1] = a[np.r_[0, ends[:-1]]]
    drop = np.array([0, top - bed, 0])
    wall = np.stack([a - drop, q - drop, q, a], 1)
    sides = np.arange(len(p))[:, None] * 4 + np.array([0, 2, 1, 0, 3, 2])
    return join(lid, Shape(wall, sides))


def shore(s, rows):
    # Subtract mapped canal surfaces from island contours. A few narrower
    # waterways have centrelines only, buffered where a surface is missing.
    streams = sh.union_all([sh.Polygon(p) for _, k, r, p, *_ in rows if k == CANAL and r == 1])
    missing = []
    for _, k, r, p, *_ in rows:
        if k != CENTRE:
            continue
        line = sh.LineString(p)
        if not streams.intersects(line.interpolate(0.5, normalized=True)):
            missing.append(line.buffer(2.56))
    land = sh.union_all([sh.Polygon(p) for _, k, r, p, *_ in rows if k == LAND and r == 1])
    layers = sh.difference(land, sh.union_all([streams, *missing]))
    plates = []
    for a in sh.get_parts(layers):
        if a.area > 1.3:
            plates.append(plate(sh.simplify(a, 0.114)))
    s.add(join(*plates), I, mat("9b8e82", 0.0, 0.844, 0.0, 0.0, 222))
    parks = [
        plate(sh.Polygon(p), QUAY + 0.047, QUAY - 0.065)
        for _, k, r, p, *_ in rows
        if k == GREEN and r == 1 and len(p) > 2
    ]
    s.add(join(*parks), I, mat("46593a", 0.0, 0.913, 0.0, 0.12, 223))


def buildings(rows, rng, aerial):
    holes = defaultdict(list)
    for code, kind, role, p, *_ in rows:
        if role == -1:
            holes[code].append(p)
    footprints = []
    heights = []
    storeys = []
    church = []
    towers = []
    for code, kind, role, p, h, levels in rows:
        if (
            kind not in (HOUSE, TOWER, CHURCH, CANOPY)
            or role != 1
            or len(p) < 3
            or code in HERO
            or code in PLATFORMS
        ):
            continue
        c = p.mean(0)
        if not aerial and (c[0] < -838 or c[0] > 821 or abs(c[1]) > 953):
            continue
        if aerial and (c[0] > 892 or c[1] < -1425):
            continue
        q = sh.Polygon(p)
        if q.area < 4.4 or h and h < 1.6:
            continue
        if holes[code]:
            q = sh.Polygon(p, [a for a in holes[code] if q.contains(sh.Point(a[0]))])
        if kind == TOWER:
            towers.append((q, h or rng.uniform(27.0, 53.0)))
            continue
        if kind == CANOPY and q.area < 37:
            continue
        if 0.0 < h <= 3.541 and not levels:
            levels = 1.0
        if not levels:
            levels = np.rint(rng.normal(3.71, 0.974)).clip(2, 6)
        if kind == CHURCH:
            levels = 3.0
            h = max(h, rng.uniform(14.751, 22.941))
            if q.area > 678:
                church.append((q, h))
        elif kind == CANOPY:
            h, levels = 4.0, 1.0
        elif q.area < 49 and not h:
            levels = min(3.0, levels)
        hh = h or levels * rng.uniform(3.07, 3.54) + 1.219
        heights.append(hh + 0.316 + rng.uniform(-0.272, 0.271))
        storeys.append(max(1, levels if not h else round(hh / 3.69)))
        footprints.append(q)
    # Do this as one vectorized GEOS operation, including the courtyards.
    p = sh.simplify(footprints, 0.293)
    p = sh.orient_polygons(p, exterior_cw=True)
    return p, np.array(heights), np.array(storeys), towers, church


def plaster(s, footprints, h, floors, rng, aerial):
    ring, building = sh.get_rings(footprints, return_index=True)
    pts, index = sh.get_coordinates(ring, return_index=True)
    valid = np.diff(index) == 0
    p = pts[:-1][valid]
    q = pts[1:][valid]
    which = building[index[:-1][valid]]
    step = q - p
    length = norm(step).ravel()
    mask = length > 0.027
    p, q, step, length, which = (z[mask] for z in (p, q, step, length, which))
    mids = (p + q) * 0.5
    heights = h[which]
    n = floors[which]
    yaw = np.arctan2(-step[:, 1], step[:, 0])
    g = series(np.c_[mids[:, 0], heights * 0.5 - 0.289, mids[:, 1]], 1.0, yaw)
    walls = g.copy()
    walls[:, :3, 0] *= length[:, None]
    walls[:, 1, 1] = heights + 0.578
    colors = WALL[rng.integers(len(WALL), size=len(h))]
    colors[:, :3] *= rng.uniform(0.827, 1.076, len(h))[:, None]
    bays = np.maximum(1.0, np.rint(length / rng.uniform(2.41, 3.21, len(length))))
    bays[length < 1.71] = 0.0
    extra = np.c_[bays, n, rng.uniform(0.0, 1.0, len(n)), heights]
    s.add(panel(), walls, colors[which], extra=extra)
    dist = norm(mids).ravel()
    # Cornices cast horizontal shade, even as the lens passes above them.
    for offset, deep, high, limit, material in [
        (-0.141, 0.51, 0.328, 718.0 if aerial else 421.0, LIME),
        (-0.432, 0.257, 0.152, 328.0, ISTRIA),
        (-0.032, 0.613, 0.132, 473.0, CLAY),
    ]:
        i = np.flatnonzero((dist < limit) & (length > 0.51))
        m = g[i].copy()
        m[:, :3, 0] *= length[i, None] + 0.149
        m[:, 1, 1] = high
        m[:, :3, 2] *= deep
        m[:, 1, 3] = heights[i] + offset
        s.add(cube(0), m, material)
    # Venetian shutters and pale projecting brows, concentrated at the
    # water's edge where the ground-level camera can see their silhouettes.
    cand = np.flatnonzero(
        (dist < 292.0)
        & (length > 4.5)
        & (heights > 8.3)
        & ((g[:, 2, 2] > 0.17) | (mids[:, 1] > 7.0))
        & (n >= 2)
    )
    if len(cand):
        steps = bays[cand].astype(int)
        idx = np.repeat(cand, steps)
        slots = np.arange(len(idx)) - np.repeat(np.cumsum(steps) - steps, steps)
        x = ((slots + 0.5) / bays[idx] - 0.5) * length[idx]
        m = g[idx].copy()
        m[:, :3, 3] += x[:, None] * g[idx, :3, 0]
        for j in (1, 2, 3):
            use = (n[idx] > j) & (rng.random(len(idx)) > 0.39)
            a = m[use].copy()
            u = idx[use]
            a[:, 1, 3] = (j + 0.174) / n[u] * (heights[u] - 1.32) + 1.32
            s.add(cube(0), a @ T(z=0.116) @ S(1.47, 0.159, 0.417), ISTRIA)
            if j == 1:
                b = a[rng.random(len(a)) < 0.32]
                if len(b):
                    s.add(cube(0), b @ T(z=0.311) @ S(1.839, 0.172, 0.84), ISTRIA)
                    s.add(cube(0), b @ T(y=0.494, z=0.68) @ S(1.777, 0.838, 0.11), gun)


def rooftops(s, footprints, h, rng, aerial):
    """Raise interior edge midpoints and incentres of constrained triangles.

    Distances to their own footprint, including holes, define pitch. Both
    triangles meeting on an interior edge share exactly the same ridge point.
    This also handles narrow L-shaped courts and triangular blocks.
    """
    t, i = sh.get_parts(sh.constrained_delaunay_triangles(footprints), return_index=True)
    corners = sh.get_coordinates(t).reshape(-1, 4, 2)[:, :3]
    b = np.roll(corners, -1, axis=1)
    d = np.linalg.norm(corners - b, axis=2)
    weights = np.roll(d, -1, axis=1)
    mid = (corners + b) * 0.5
    centre = (corners * weights[:, :, None]).sum(1) / weights.sum(1, keepdims=True)
    ray = np.concatenate([mid, centre[:, None, :]], 1)
    outline = sh.boundary(footprints)[i]
    rise = sh.distance(sh.points(ray), outline[:, None])
    pitch = rng.uniform(0.394, 0.617, len(h))[i, None]
    rise = np.minimum(rise, 7.53) * pitch
    rise[:, 3] = np.maximum(rise[:, 3], np.max(rise[:, :3], axis=1) * 0.92)
    base = h[i, None]
    cross = np.stack((ray[:, :, 0], rise + base, ray[:, :, 1]), 2)
    ridge = cross[:, 3]
    edge = np.empty((len(t), 6, 3))
    edge[:, ::2, 0] = corners[:, :, 0]
    edge[:, ::2, 2] = corners[:, :, 1]
    edge[:, ::2, 1] = base
    edge[:, 1::2] = cross[:, :3]
    ends = np.roll(edge, -1, axis=1)
    triangles = np.stack((edge, ends, np.broadcast_to(ridge[:, None], edge.shape)), 2)
    normals = unit(np.cross(ends - edge, ridge[:, None] - edge))
    normals *= np.where(normals[:, :, 1:2] < 0.0, -1.0, 1.0)
    directions = unit(np.stack((normals[:, :, 2], normals[:, :, 1] * 0.0, -normals[:, :, 0]), 2))
    directions[np.abs(normals[:, :, 1]) > 0.99991] = [1, 0, 0]
    uv = np.einsum(
        "ijkl,ijml->ijkm", triangles, np.stack([directions, np.cross(normals, directions)], 2)
    )
    noise = rng.uniform(0.586, 1.0, len(h))[i]
    lighting = np.broadcast_to(noise[:, None, None], triangles.shape[:3])
    mesh = Shape(
        triangles,
        np.arange(triangles.size // 3),
        np.repeat(normals.reshape(-1, 3), 3, axis=0),
        uv,
        lighting,
    )
    s.add(mesh, I, CLAY)
    # Bell-shaped comignoli with a flared lip, and dark rain in their caps.
    distance = norm(ridge[:, [0, 2]]).ravel()
    sel = (
        (rise[:, 3] > 0.691)
        & (distance < (903.0 if aerial else 613.0))
        & (rng.random(len(t)) < 0.372)
    )
    q = ridge[sel]
    base = series(q, 1.0, rng.random(len(q)) * tau)
    scale = rng.uniform(0.67, 1.17, len(q))
    base[:, :3, :3] *= scale[:, None, None]
    s.add(cube(0), base @ T(y=0.281) @ S(0.647, 1.78, 0.547), LIME)
    s.add(lathe([(0.34, 1.09), (0.571, 1.701), (0.591, 1.802), (0.399, 1.875)], 6), base, CLAY)
    s.add(drum(6, 0), base @ T(y=1.883) @ S(0.38, 0.022, 0.38), mat("34231d", 0, 0.83, wear=0))
    if aerial:
        # Some ridges carry a wooden rooftop terrace (altana).
        sel = (rise[:, 3] > 1.481) & (distance < 477.0) & (rng.random(len(t)) < 0.081)
        p = series(
            ridge[sel],
            1.0,
            np.arctan2(
                corners[sel, 1, 0] - corners[sel, 0, 0], corners[sel, 1, 1] - corners[sel, 0, 1]
            ),
        )
        if len(p):
            s.add(cube(0), p @ T(y=0.632) @ S(3.37, 0.17, 4.14), HAND)
            for sign in (-1, 1):
                s.add(cube(0), p @ T(1.54 * sign, 1.538, 0.0) @ S(0.13, 0.13, 4.01), HAND)
                s.add(cube(0), p @ T(0.0, 1.538, 1.957 * sign) @ S(3.1, 0.13, 0.13), HAND)
                for side in (-1, 1):
                    s.add(
                        cube(0),
                        p @ T(1.54 * sign, 0.28, 1.957 * side) @ S(0.184, 2.77, 0.184),
                        HAND,
                    )


def silhouettes(s, towers, church):
    brick = mat("ad6250", 0.016, 0.87, 0.0, 0.027, 217)
    lead = mat("8d9692", 0.514, 0.772, 0.0, 0.044, 218)
    gilt = mat("dea44b", 0.81, 0.49, 0.0, 0.134)
    # Local parish towers, graded by footprint and surveyed height.
    bell = join(
        *[
            cube(0).place(T(x, 0.5, z) @ S(0.151, 1.0, 0.151))
            for x in (-0.417, 0.417)
            for z in (-0.417, 0.417)
        ]
    )
    peak = lathe([(1.0, 0.0), (0.043, 1.0)], 4)
    cupola = lathe(
        [(1.0, 0.0), (0.93, 0.38), (0.76, 0.581), (0.49, 0.782), (0.267, 0.916), (0.107, 0.951)],
        18,
        smoothness=True,
    )
    for k, (q, h) in enumerate(towers):
        p = np.array(q.exterior.coords)
        x, z = p[:-1].mean(0)
        w = sh.area(q) ** 0.5
        h = max(16.0, h)
        u = p[1] - p[0]
        g = T(x, 0, z) @ Y(atan2(-u[1], u[0]))
        hh = h - min(9.0, h * 0.183)
        b = hh - w * 0.928
        s.add(cube(0), g @ T(y=b * 0.5) @ S(w, b, w), brick if k % 4 else LIME)
        s.add(bell, g @ T(y=b - 0.012) @ S(w, hh - b, w), ISTRIA)
        for y in (b, hh - 0.17):
            s.add(cube(0), g @ T(y=y) @ S(w * 1.133, 0.118 * w, w * 1.133), ISTRIA)
        if k % 3:
            s.add(
                peak,
                g @ T(y=hh) @ Y(pi / 4) @ S(w * 0.706, h - hh, w * 0.706),
                lead if k % 2 else CLAY,
            )
        else:
            s.add(cupola, g @ T(y=hh) @ S(w * 0.493, h - hh, w * 0.493), lead)
        s.add(drum(5, 0), g @ T(y=h + 0.341) @ S(0.117, 1.131, 0.117), gilt)
    for k, (q, h) in enumerate(church):
        if k % 4 != 1:
            continue
        x, z = q.representative_point().coords[0]
        w = min(12.0, sh.area(q) ** 0.5 * 0.23)
        b = T(x, h, z)
        s.add(drum(16, 0), b @ T(y=0.271 * w) @ S(w, 0.713 * w, w), LIME)
        s.add(cupola, b @ T(y=0.611 * w) @ S(w * 1.043, w * 1.23, w * 1.043), lead)
        s.add(drum(8, 0), b @ T(y=1.823 * w) @ S(w * 0.171, w * 0.427, w * 0.171), ISTRIA)
        s.add(cupola, b @ T(y=2.026 * w) @ S(w * 0.213, w * 0.21, w * 0.213), lead)
        s.add(drum(5, 0), b @ T(y=2.248 * w) @ S(0.13, 2.281, 0.13), gilt)


def foliage(rng, colour):
    # Interlocking sprays fan out from a trunk. The outer contour follows
    # the branches rather than fitting a clipped hemisphere.
    sprays = []
    k = colour % 3
    for j in range((9, 6, 8)[k]):
        t = j * 2.39 + colour
        y = 0.42 + j * (0.053 if k != 1 else 0.081)
        f = 0.25 if k == 0 else 0.15 if k == 2 else 0.033
        spread = 0.028 + (1.0 - y) * f * (1.15 + 0.62 * rng.random())
        u = np.linspace(0.0, 1.0, 4)
        az = np.arange(6) * tau / 6.0 + t
        shape = np.array([0.172, 0.994, 0.771, 0.106])[:, None] * rng.uniform(0.61, 1.23, (4, 6))
        width = 0.19 if k == 0 else 0.137 if k == 2 else 0.059
        w = width * (1.39 - 0.79 * y) * shape
        x = w * np.cos(az)[None, :] + spread * cos(t)
        z = w * np.sin(az)[None, :] + spread * sin(t)
        h = y + 0.27 * u[:, None] + rng.uniform(-0.041, 0.041, (4, 6))
        drift = 1.22 if k == 1 else 1.0
        sprays.append(surface(x, h * drift, z, closed=True))
    return join(*sprays)


def gardens(s, rows, rng, aerial, south=False):
    seeds = []
    for _, k, _, p, h, _ in rows:
        if k not in (GREEN, TREE, ROW):
            continue
        if np.linalg.norm(p.mean(0)) > (1450 if aerial else 780):
            continue
        if k == GREEN:
            if len(p) < 3:
                continue
            f = sh.Polygon(p)
            a, b, c, d = f.bounds
            pts = rng.uniform([a, b], [c, d], (min(290, round((c - a) * (d - b) * 0.034)), 2))
            seeds.extend(pts[sh.contains_xy(f, pts[:, 0], pts[:, 1])])
        elif k == ROW:
            path = sh.LineString(p)
            for x in np.arange(0.0, path.length, 4.6):
                seeds.append(path.interpolate(x).coords[0])
        else:
            seeds.append(p[0])
    seeds = v(seeds)
    d = norm(seeds).ravel()
    seeds = seeds[(rng.random(len(seeds)) < (0.207 + 0.819 * np.exp(-d * 0.00219))) & (d > 60.0)]
    if south:
        seeds = seeds[seeds[:, 1] > 18.0]
    from canopy import copses

    near = norm(seeds).ravel() < 203.0
    pp = seeds[near]
    if len(pp):
        copses(
            s,
            np.c_[pp[:, 0], pp[:, 0] * 0.0 + 1.31, pp[:, 1]],
            rng.uniform(7.31, 14.7, len(pp)),
            style="broad",
            lod=1,
            seed=691,
        )
    seeds = seeds[~near]
    count = len(seeds)
    sizes = rng.uniform(6.31, 15.7, count)
    pos = series(
        np.c_[seeds[:, 0], sizes * 0.0 + 1.301, seeds[:, 1]], sizes, rng.uniform(0, tau, count)
    )
    s.add(drum(5, 0), pos @ T(y=0.31) @ S(0.023, 0.66, 0.022), HAND)
    for k in range(8):
        mm = pos[k::8]
        paints = np.broadcast_to(v(LEAF), (len(mm), 12)).copy()
        paints[:, :3] *= rng.uniform(0.529, 1.278, (len(mm), 1))
        paints[:, 1] *= rng.uniform(0.871, 1.128, len(mm))
        s.add(foliage(rng, k), mm, paints)


def crossings(s, rows):
    # The stone bridges rise to clear the gondolas below, then land flush
    # with the paving on the opposite quay. Skip redundant railing paths.
    bridges = []
    piles = []
    decks = []
    for code, k, role, p, *_ in rows:
        if code in PLATFORMS:
            k = PIER
        if k not in (BRIDGE, PIER) or len(p) < 2:
            continue
        centre = p.mean(0)
        if np.linalg.norm(centre) > 1150.0:
            continue
        if k == PIER:
            if abs(centre[0]) < 101.0 and -42.0 < centre[1] < 83.0:
                continue
            if role and len(p) > 2:
                deck = sh.Polygon(p)
                if deck.area > 1.3:
                    decks.append(plate(deck, 1.017, 0.637))
                    if code in PLATFORMS or code in (138802381, 138801183, 138803027, 267114654):
                        # Low open-sided vaporetto shelters. Give the
                        # boarding gate on the water a contrasting stripe.
                        decks.append(plate(deck, 3.911, 3.76))
                        decks.append(plate(deck, 3.661, 3.417))
                        for a, b in zip(p, np.roll(p, -1, axis=0)):
                            d = np.linalg.norm(b - a)
                            if d < 2.1:
                                continue
                            f = np.arange(max(1, round(d / 3.47))) / max(1, round(d / 3.47))
                            xx = a[None, :] + f[:, None] * (b - a)[None, :]
                            m = series(np.c_[xx[:, 0], xx[:, 0] * 0.0 + 2.39, xx[:, 1]])
                            s.add(cube(0.0), m @ S(0.11, 2.77, 0.11), gun)
                            e = (a + b) * 0.5
                            trim = T(e[0], 3.711, e[1]) @ Y(atan2(b[0] - a[0], b[1] - a[1]))
                            s.add(
                                cube(0),
                                trim @ S(0.19, 0.194, d),
                                mat("e3b43b", 0.36, 0.41, wear=0.02),
                            )
                path = p
            else:
                path = p
                for a, b in zip(p, p[1:]):
                    if np.linalg.norm(b - a) < 0.7:
                        continue
                    mid = (a + b) * 0.5
                    decks.append(
                        cube(0).place(
                            T(mid[0], 0.82, mid[1])
                            @ Y(atan2(b[0] - a[0], b[1] - a[1]))
                            @ S(1.47, 0.36, np.linalg.norm(b - a))
                        )
                    )
            piles.extend(path[:: max(1, len(path) // 9)])
            continue
        if role or len(p) < 2:
            continue
        delta = p[-1] - p[0]
        L = np.linalg.norm(delta)
        if L < 5.4 or L > 55.0:
            continue
        if np.linalg.norm(centre) < 119:
            continue
        g = (p[-1] + p[0]) * 0.5
        rise = min(L * 0.218, 3.98)
        bridges.append(
            T(g[0], QUAY, g[1])
            @ Y(atan2(delta[0], delta[1]))
            @ S(0.91 + min(2.346, L * 0.111), rise, L + 0.291)
        )
    if bridges:
        m = v(bridges)
        u = np.linspace(-0.5, 0.5, 13)
        e = 1.0 - 4.0 * u**2
        path = np.c_[u, e]
        floor = solid(np.r_[path, path[::-1] - [0, 0.168]], 1.0)
        s.add(floor, m @ Y(-pi / 2), LIME)
        rail = solid(np.r_[path + (0.0, 0.347), path[::-1] - (0.0, 0.068)], 0.077)
        for side in (-1, 1):
            s.add(rail, m @ T(x=side * 0.458) @ Y(-pi / 2), ISTRIA)
    if piles:
        q = v(piles)
        s.add(
            drum(7, 0),
            series(np.c_[q[:, 0], q[:, 0] * 0.0 + 0.416, q[:, 1]]) @ S(0.194, 4.19, 0.194),
            HAND,
        )
    if decks:
        s.add(join(*decks), I, HAND)


def district(s, aerial=True, south=False):
    rows = list(read())
    rng = np.random.default_rng(21675)
    shore(s, rows)
    footprints, h, n, towers, church = buildings(rows, rng, aerial)
    if south:
        # The water-level opening only sees the southern half-space.
        use = sh.bounds(footprints)[:, 3] > 18.0
        footprints, h, n = footprints[use], h[use], n[use]
        towers = [(q, a) for q, a in towers if q.bounds[3] > 18.0]
        church = [(q, a) for q, a in church if q.bounds[3] > 18.0]
    plaster(s, footprints, h, n, rng, aerial)
    rooftops(s, footprints, h, rng, aerial)
    silhouettes(s, towers, church)
    crossings(s, rows)
    gardens(s, rows, rng, aerial, south)
