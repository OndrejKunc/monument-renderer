"""Directional occlusion for the fixed, large scenery outside the EVA shadow box.

The camera's sub-metre projection tracks the suit and grab rail. Behind them
the fixed Sun changes direction by less than a tenth of a degree. Rasterise
that view of the larger pressure hulls once on CPU, and store the fraction of
immediate sunlight in the existing vertex visibility channel. No second atlas.
"""

from form import *


def instances(mesh, poses):
    m = np.concatenate(poses)
    count = len(mesh.data)
    obj = Shape.__new__(Shape)
    d = np.empty((len(m), count, 9), "f")
    d[:, :, :3] = mesh.data[:, :3] @ m[:, :3, :3].transpose(0, 2, 1) + m[:, None, :3, 3]
    d[:, :, 3:6] = unit(mesh.data[:, 3:6] @ np.linalg.inv(m[:, :3, :3]))
    d[:, :, 6:] = mesh.data[:, 6:]
    obj.data = d.reshape(-1, 9)
    offset = np.arange(len(m), dtype="uint32") * count
    obj.indices = (mesh.indices[None] + offset[:, None, None]).reshape(-1, 3)
    return obj


def pack(scene):
    groups = {}
    for mesh, transform, coat, group, extra in scene.items:
        assert group == 0 and extra is None
        parts = groups.setdefault(coat, {})
        parts.setdefault(mesh, []).append(v(transform).reshape(-1, 4, 4))
    return [
        (join(*(instances(mesh, poses) for mesh, poses in parts.items())), coat)
        for coat, parts in groups.items()
    ]


def columns(a, b):
    # Enumerate internal integer samples from arbitrary fractional intervals.
    first = np.ceil(a).astype("i")
    count = np.maximum(0, np.floor(b).astype("i") + 1 - first)
    index = np.repeat(np.arange(len(first), dtype="i"), count)
    shift = first - (np.cumsum(count, dtype="i") - count)
    return index, np.arange(len(index), dtype="i") + shift[index]


def raster(depth, tri, flip):
    # Turn each projected triangle into two linear edges and fill each column
    # between those edges. Rasterising along the short axis bounds memory on
    # the long rows of tubes and rails in the truss.
    if not len(tri):
        return
    if flip:
        tri = tri[:, :, (1, 0, 2)]
    order = np.argsort(tri[:, :, 0], axis=1)
    p = tri[np.arange(len(tri))[:, None], order]
    i, x = columns(p[:, 0, 0], p[:, 2, 0])
    if not len(i):
        return
    half = (x > p[i, 1, 0]).astype("i")

    def edge(a, b):
        q = p[i, a]
        d = p[i, b] - q
        t = np.clip((x.astype("f") - q[:, 0]) / np.maximum(1e-8, d[:, 0]), 0.0, 1.0)
        return q[:, 1:] + d[:, 1:] * t[:, None]

    edge0 = edge(0, 2)
    edge1 = edge(half, half + 1)
    low = np.minimum(edge0[:, 0], edge1[:, 0])
    high = np.maximum(edge0[:, 0], edge1[:, 0])
    j, y = columns(low, high)
    if not len(j):
        return
    r = edge1 - edge0
    dz = r[:, 1] / np.where(np.abs(r[:, 0]) < 1.0e-7, 1.0, r[:, 0])
    z = edge0[j, 1] + dz[j] * (y.astype("f") - edge0[j, 0])
    x = x[j]
    np.maximum.at(depth, (x, y) if flip else (y, x), z)


def shadows(parts, pitch=0.0227):
    light = unit(v([-0.31656, 0.35032, 0.88151]))
    basis = v(axes(light))
    basis[:2] /= pitch
    projected = [obj.data[:, :3] @ basis.T for obj, coat in parts]
    low = np.floor(np.min([p[:, :2].min(axis=0) for p in projected], axis=0)) - 3
    high = np.ceil(np.max([p[:, :2].max(axis=0) for p in projected], axis=0)) + 4
    depth = np.full((high - low).astype("i")[::-1], -1.0e6, "f")
    for xy, (obj, coat) in zip(projected, parts):
        xy[:, :2] -= low
        for start in range(0, len(obj.indices), 12037):
            tri = xy[obj.indices[start : start + 12037]]
            span = np.ptp(tri[:, :, :2], axis=1)
            keep = np.max(span, axis=1) > 0.61
            swap = span[:, 0] > span[:, 1]
            raster(depth, tri[keep & swap], True)
            raster(depth, tri[keep & ~swap], False)
    for xy, (obj, coat) in zip(projected, parts):
        x, y = np.floor(xy[:, :2]).astype("i").T
        a, b = xy[:, 0] - x, xy[:, 1] - y

        def visibility(dx, dy):
            # A grazing face needs a larger receiver bias. At this distance
            # the filtered edge transitions through about two centimetres.
            d = depth[y + dy, x + dx] - xy[:, 2] - bias
            return np.clip(1.0 - d / 0.051, 0.0, 1.0)

        facing = np.abs(obj.data[:, 3:6] @ light)
        bias = 0.0087 + 0.47 * pitch / np.maximum(0.143, facing)
        vis = (1.0 - b) * mix(visibility(0, 0), visibility(1, 0), a) + b * mix(
            visibility(0, 1), visibility(1, 1), a
        )
        obj.data[:, 8] *= 0.031 + 0.969 * vis
