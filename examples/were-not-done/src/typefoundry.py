from form import *
from shapely import Polygon, LineString, unary_union
from shapely.ops import polygonize
import freetype

TYPES = ASSETS / "type"


@lru_cache(12)
def face(name="Cinzel", weight=680):
    f = freetype.Face(str(TYPES / (name + ".ttf")))
    if f.has_multiple_masters:
        f.set_var_design_coords([weight])
    return f


def ink(paths):
    """Fill with nonzero winding before building the solid.

    A variable font can draw the stem, crossbar and serifs as overlapping
    contours. One contour's centre inside another is not proof of a counter.
    Node all intersections, then retain faces with a nonzero signed crossing
    count, as in the FreeType rasterizer.
    """
    loops = [np.asarray(p, "d") for p in paths if len(p) >= 3]
    if not loops:
        return []
    lines = unary_union([LineString(np.vstack([p, p[0]])) for p in loops])
    a = np.concatenate(loops)
    b = np.concatenate([np.roll(p, -1, axis=0) for p in loops])
    regions = []
    for part in polygonize(lines):
        point = part.representative_point()
        x, y = point.x, point.y
        cross = (b[:, 0] - a[:, 0]) * (y - a[:, 1]) - (b[:, 1] - a[:, 1]) * (x - a[:, 0])
        positive = (a[:, 1] <= y) & (b[:, 1] > y) & (cross > 0)
        negative = (a[:, 1] > y) & (b[:, 1] <= y) & (cross < 0)
        if positive.sum() != negative.sum():
            regions.append(part)
    skin = unary_union(regions)
    islands = list(skin.geoms) if hasattr(skin, "geoms") else [skin]
    return [p.simplify(1.0e-6, preserve_topology=True) for p in islands if p.area > 1.0e-9]


@lru_cache(128)
def letter(char, weight=680, name="Cinzel"):
    font = face(name, weight)
    font.load_char(char, freetype.FT_LOAD_NO_SCALE | freetype.FT_LOAD_NO_HINTING)
    outline = font.glyph.outline
    paths = []

    def new(pt, user):
        paths.append([np.array([pt.x, pt.y], float)])

    def line(pt, user):
        paths[-1].append(np.array([pt.x, pt.y], float))

    def curve(pt, end, user):
        a = paths[-1][-1]
        b = v((pt.x, pt.y))
        c = v((end.x, end.y))
        for t in np.linspace(0.125, 1.0, 8):
            paths[-1].append(mix(mix(a, b, t), mix(b, c, t), t))

    def cubic(pt, p2, end, user):
        a = paths[-1][-1]
        b = v((pt.x, pt.y))
        c = v((p2.x, p2.y))
        d = v((end.x, end.y))
        for t in np.linspace(0.1, 1.0, 10):
            paths[-1].append(
                (1.0 - t) ** 3 * a
                + 3 * (1.0 - t) ** 2 * t * b
                + 3 * (1.0 - t) * t * t * c
                + d * t**3
            )

    outline.decompose(move_to=new, line_to=line, conic_to=curve, cubic_to=cubic)
    loops = [v(p) / font.units_per_EM for p in paths if len(p) > 2]
    shapes = []
    if loops and name == "Cinzel":
        for island in ink(loops):
            shell = np.asarray(island.exterior.coords)[:-1]
            holes = [np.asarray(h.coords)[:-1] for h in island.interiors]
            shapes.append(solid(shell, 1.0, holes))
    elif loops:
        loops = sorted(loops, key=lambda p: -Polygon(p).area)
        while loops:
            main = loops.pop(0)
            holes = [
                i
                for i, p in enumerate(loops)
                if Polygon(main).contains(Polygon(p).representative_point())
            ]
            shapes.append(solid(main, 1.0, [loops[i] for i in holes]))
            for i in holes[::-1]:
                loops.pop(i)
    return (join(*shapes) if shapes else None), font.glyph.advance.x / font.units_per_EM


@lru_cache(64)
def legend(word, spacing=0.102, weight=680, name="Cinzel"):
    x = 0.0
    layout = []
    for char in word:
        glyph, w = letter(char, weight, name)
        if glyph:
            layout.append(glyph.place(T(x)))
        x += w + spacing
    obj = join(*layout)
    bb = obj.data[:, :2]
    offset = (bb.min(0) + bb.max(0)) * 0.5
    bb -= offset
    return obj, float(np.ptp(bb[:, 0]))


def incise(
    s, word, center, width, depth, paint, spacing=0.097, weight=680, rot=I, name="Cinzel", **kw
):
    obj, w = legend(word, spacing, weight, name)
    s.add(obj, T(center) @ rot @ S(width / w, width / w, depth), paint, **kw)


@lru_cache(28)
def chasing(text, spaces=0.1, weight=720, name="Cinzel", rounding=0.007):
    """Raise a semicircular fillet along every visible stroke, including counters."""
    letters, width = legend(text, spaces, weight, name)
    vtx = letters.data[:, :3]
    face = letters.indices[vtx[letters.indices, 2].min(axis=1) > 0.0]
    edges = face[:, [[0, 1], [1, 2], [2, 0]]].reshape(-1, 2)
    ids = np.min(edges, axis=1).astype("int64") * len(vtx) + np.max(edges, axis=1)
    _, ix, cnt = np.unique(ids, return_counts=True, return_index=True)
    boundary = edges[ix[cnt == 1]]
    orig = vtx[boundary[:, 0]]
    ends = vtx[boundary[:, 1]]
    n = unit(np.cross(ends - orig, [0.0, 0.0, 1.0]))
    ang = np.linspace(-0.11, pi * 0.517, 7)[None, :, None]
    offset = n[:, None] * np.cos(ang) + v([0.0, 0.0, 1.0]) * np.sin(ang)
    a = np.stack([orig, ends], axis=1)
    array = a[:, :, None, :] + offset[:, None, :, :] * v([rounding, rounding, 0.063])
    ii = gridcols(7, 2)
    ind = np.arange(len(a))[:, None, None] * 14 + ii[None, :, :]
    fillet = Shape(array, ind, np.broadcast_to(offset[:, None], array.shape))
    return join(letters, fillet), width


def raised_type(
    s, word, center, width, depth, paint, spacing=0.097, weight=680, rot=I, name="Cinzel", **kw
):
    obj, w = chasing(word, spacing, weight, name)
    s.add(obj, T(center) @ rot @ S(width / w, width / w, depth), paint, **kw)
