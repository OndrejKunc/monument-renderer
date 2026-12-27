"""Solid modelling and per-instance scene graph. No billboards or image planes."""

from contextlib import contextmanager
from functools import lru_cache
from math import pi, tau

import numpy as np

from .space import I, S, T, X, Y, bar, unit, v


def normals(p, f):
    tri = p[f]
    q = np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0])
    out = np.zeros_like(p)
    for i in range(3):
        np.add.at(out, f[:, i], q)
    return unit(out)


class Shape:
    def __init__(self, pos, ids, n=None, uv=None, ambient=1):
        p = v(pos).reshape(-1, 3)
        f = np.asarray(ids, dtype="uint32").reshape(-1, 3)
        if n is None:
            n = normals(p, f)
        self.data = np.empty((len(p), 9), "f")
        self.indices = f
        self.data[:, :3] = p
        self.data[:, 3:6] = v(n).reshape(-1, 3)
        self.data[:, 6:8] = v(uv).reshape(-1, 2) if uv is not None else p[:, [0, 1]]
        self.data[:, 8] = v(ambient).reshape(-1)

    def place(self, m):
        p = self.data[:, :3] @ m[:3, :3].T + m[:3, 3]
        n = unit(self.data[:, 3:6] @ np.linalg.inv(m[:3, :3]))
        return Shape(p, self.indices, n, self.data[:, 6:8], self.data[:, 8])


def join(*shapes):
    p = []
    idx = []
    base = 0
    for s in shapes:
        p.append(s.data)
        idx.append(s.indices + base)
        base += len(s.data)
    total = Shape.__new__(Shape)
    total.data = np.concatenate(p)
    total.indices = np.concatenate(idx)
    return total


def gridcols(w, h, closed=False):
    a = np.arange(w * (h - 1), dtype="uint32").reshape(h - 1, w)
    b = np.roll(a, -1, axis=1)
    if not closed:
        a, b = a[:, :-1], b[:, :-1]
    return np.stack((a, b, b + w, a, b + w, a + w), axis=-1).reshape(-1, 3)


def surface(x, y, z, nn=None, uv=None, closed=False, flip=False):
    xyz = np.stack(np.broadcast_arrays(x, y, z), axis=-1)
    h, w, _ = xyz.shape
    f = gridcols(w, h, closed)
    if flip:
        f = f[:, ::-1]
    if uv is None:
        yy, xx = np.mgrid[0:h, 0:w]
        uv = np.stack((xx / (w - 1), yy / (h - 1)), axis=-1)
    return Shape(xyz, f, nn, uv)


@lru_cache(None)
def cube(edge=0.042, segments=2):
    # A true radius, including the bevel around the corners.
    coords = (
        np.array([-0.5, 0.5])
        if edge == 0
        else np.r_[
            np.linspace(-0.5, -0.5 + edge, segments + 1), np.linspace(0.5 - edge, 0.5, segments + 1)
        ]
    )
    x, y = np.meshgrid(coords, coords)
    p = np.stack((x, y, x * 0 + 0.5), axis=-1)
    mid = np.clip(p, -0.5 + edge, 0.5 - edge)
    n = unit(p - mid) if edge else np.broadcast_to(v([0.0, 0.0, 1.0]), p.shape)
    p = mid + n * edge
    face = Shape(p, gridcols(len(coords), len(coords)), n, np.stack((x + 0.5, y + 0.5), axis=-1))
    return join(*[face.place(m) for m in (I, Y(pi), Y(pi / 2), Y(-pi / 2), X(pi / 2), X(-pi / 2))])


@lru_cache(None)
def panel(w=1, h=1):
    y, x = np.mgrid[0 : h + 1, 0 : w + 1]
    return surface(x / w - 0.5, y / h - 0.5, 0.0)


def lathe(profile, n=64, flutes=0, ripple=0, smoothness=False):
    # profile points (radius, y), counterclockwise as viewed from the top.
    q = v(profile)
    if not smoothness:
        q = np.repeat(q, 2, axis=0)[1:-1]
    t = np.arange(n) * tau / n
    r = q[:, 0, None] * (1 + ripple * np.cos(t * flutes))
    x, z = r * np.cos(t), -r * np.sin(t)
    h, w = x.shape
    dy = np.diff(q[:, 1], axis=0)
    dr = np.diff(q[:, 0], axis=0)
    if smoothness:
        dr = np.gradient(q[:, 0])
        dy = np.gradient(q[:, 1])
    else:
        dr = dr[::2].repeat(2)
        dy = dy[::2].repeat(2)
    nn = unit(
        np.stack(
            np.broadcast_arrays(dy[:, None] * np.cos(t), -dr[:, None], -dy[:, None] * np.sin(t)),
            axis=-1,
        )
    )
    result = surface(x, q[:, 1, None], z, nn if not ripple else None, closed=True)
    if not smoothness:
        result.indices = result.indices.reshape(h - 1, -1, 3)[::2].reshape(-1, 3)
    return result


@lru_cache(None)
def drum(n=40, bevel=0.035):
    e = bevel
    return lathe(
        [(0, -0.5), (1 - e, -0.5), (1, -0.5 + e), (1, 0.5 - e), (1 - e, 0.5), (0, 0.5)]
        if e
        else [(0, -0.5), (1, -0.5), (1, 0.5), (0, 0.5)],
        n,
    )


@lru_cache(None)
def ball(n=40, h=20):
    a = np.linspace(-pi / 2, pi / 2, h + 1)
    mesh = lathe(np.stack([np.cos(a), np.sin(a)], axis=-1), n, smoothness=True)
    mesh.data[:, 3:6] = unit(mesh.data[:, :3])
    return mesh


@lru_cache(None)
def rim(thick=0.08, n=96, h=10):
    t = np.linspace(0, tau, h + 1)
    return lathe(np.stack([1 + thick * np.cos(t), thick * np.sin(t)], axis=-1), n, smoothness=True)


@lru_cache(None)
def wheel(inner=0.83, n=64):
    return lathe([(inner, -0.5), (1, -0.5), (1, 0.5), (inner, 0.5), (inner, -0.5)], n)


def ribbon(points, r, sub=12):
    pts = v(points)
    tangent = unit(np.gradient(pts, axis=0))
    u = v([0, 1, 0]) if abs(tangent[0, 1]) < 0.9 else v([1, 0, 0])
    ax = []
    for forward in tangent:
        u = unit(u - forward * np.dot(u, forward))
        ax.append(u)
    angles = np.arange(sub) * tau / sub
    ax = v(ax)
    by = np.cross(tangent, ax)
    n = (
        ax[:, None, :] * np.cos(angles)[None, :, None]
        + by[:, None, :] * np.sin(angles)[None, :, None]
    )
    return Shape(pts[:, None] + n * v(r).reshape(-1, 1, 1), gridcols(sub, len(pts), True), n)


def solid(loop, depth=0.1, holes=()):
    import mapbox_earcut

    # Extrude arbitrary outlines in the xy plane. Top faces towards +Z.
    paths = []
    for i, polygon in enumerate([loop, *holes]):
        p = v(polygon)
        if np.allclose(p[0], p[-1]):
            p = p[:-1]
        q = np.roll(p, -1, axis=0)
        area = (p[:, 0] * q[:, 1] - q[:, 0] * p[:, 1]).sum()
        if (area < 0) != (i > 0):
            p = p[::-1]
        paths.append(p)
    flat = np.concatenate(paths)
    pos = np.c_[flat, np.zeros(len(flat), "f")]
    f = mapbox_earcut.triangulate_float32(
        flat, np.cumsum([len(x) for x in paths], dtype="uint32")
    ).reshape(-1, 3)
    nn = np.empty_like(pos)
    nn[:] = [0.0, 0.0, 1.0]
    half = v([0, 0, depth / 2])
    bits = [Shape(pos + half, f, nn), Shape(pos - half, f[:, ::-1], -nn)]
    for p in paths:
        a = np.c_[p, np.zeros(len(p), "f")]
        b = np.roll(a, -1, axis=0)
        c = np.stack((a - half, b - half, b + half, a + half), axis=1)
        ix = np.arange(len(a))[:, None] * 4 + np.array([0, 1, 2, 0, 2, 3])
        bits.append(Shape(c, ix))
    return join(*bits)


def arch(inn=1, out=1.3, depth=1, start=0, end=pi, n=48):
    t = np.linspace(start, end, n + 1)
    p = np.column_stack([np.cos(t), np.sin(t)])
    if end - start >= tau - 0.00001:
        return solid(p[:-1] * out, depth, [p[:-1] * inn])
    return solid(np.r_[p * out, p[::-1] * inn], depth)


def mat(color, metal=0.0, rough=0.52, bright=0, wear=0.2, kind=0, p1=0, p2=0):
    if isinstance(color, str):
        rgb = v([int(color.lstrip("#")[i : i + 2], 16) / 255 for i in (0, 2, 4)]) ** 2.15
    else:
        rgb = color
    return (*rgb, metal, rough, bright, wear, kind, p1, p2, 0, 0)


steel = mat("7f8994", 0.89, 0.34, wear=0.39)
gun = mat("394353", 0.88, 0.34, wear=0.4)
black = mat("121820", 0.46, 0.51, wear=0.22)
blue = mat("16376A", 0.37, 0.37, wear=0.23)
bronze = mat("b4723a", 0.91, 0.39, wear=0.63)
gold = mat("e4ac52", 0.91, 0.28, wear=0.34)
silver = mat("cfd8db", 0.93, 0.26, wear=0.17)
stone = mat("ac9b83", 0.04, 0.8, wear=0.72)
marble = mat("e3dbc6", 0, 0.52, wear=0.39)
oil = mat("13161b", 0.85, 0.21, wear=0.18)
fire = mat("ff8726", 0.18, 0.32, 9, 0.2)


def lit(color="ffba60", power=5):
    return mat(color, 0, 0.4, power, 0)


def _spans(rows, *, max_writes=8, merge_gap=256):
    """Cover sorted active rows with a handful of writes, measured in instance records.

    Skipping a hole saves its bytes, but another WebGPU write crosses the native
    interface. Only split at the largest gaps of at least 32 KiB (256 records).
    """
    if not len(rows):
        return ()
    gaps = np.diff(rows)
    cuts = np.flatnonzero(gaps > merge_gap)
    if len(cuts) >= max_writes:
        cuts = np.sort(cuts[np.argsort(-gaps[cuts], kind="stable")[: max_writes - 1]])
    starts = [int(rows[0]), *(int(rows[i + 1]) for i in cuts)]
    ends = [*(int(rows[i]) + 1 for i in cuts), int(rows[-1]) + 1]
    return tuple(slice(a, b) for a, b in zip(starts, ends))


class Scene:
    """A set of indexed meshes, transform groups and per-sample callbacks.

    Construct the graph first, then call Projector.use(scene). Groups are
    parent-first. The root is group zero. Mesh identity, including cached
    primitives, determines draw batches. An instance takes 128 bytes.
    """

    def __init__(self, small=False):
        self.items = []
        self.small = small
        self.transforms = [(0, I)]
        self.parent = 0
        self.events = []
        self.particles = []

    def group(self, move=I, parent=None):
        self.transforms.append((self.parent if parent is None else parent, move))
        return len(self.transforms) - 1

    def under(self, group):
        self.parent = group

    @contextmanager
    def scope(self, move=I, *, parent=None):
        """Temporarily attach new objects to a child of the current group."""
        previous = self.parent
        self.parent = self.group(move, parent)
        try:
            yield self.parent
        finally:
            self.parent = previous

    def add(self, mesh, m=I, surf=steel, parent=None, extra=None):
        """Add one object or an array of 4x4 object-to-parent transforms."""
        if callable(m):
            parent = self.group(m, parent)
            m = I
        self.items.append((mesh, m, surf, self.parent if parent is None else parent, extra))

    def box(self, p, size, surf=steel, b=0.025, rot=I, **kwargs):
        self.add(cube(b, 1 if b < 0.02 else 2), T(p) @ rot @ S(size), surf, **kwargs)

    def cyl(self, p, r, h, surf=steel, rot=I, n=40, b=0.02, **kwargs):
        self.add(drum(n, b), T(p) @ rot @ S(r, h, r), surf, **kwargs)

    def hoop(self, p, r, w, surf=steel, rot=I, n=96, **kwargs):
        self.add(rim(round(w / r, 5), n), T(p) @ rot @ S(r), surf, **kwargs)

    def link(self, a, b, r, surf=steel, n=12, **kwargs):
        self.add(drum(n, 0), bar(a, b, r), surf, **kwargs)

    def beam(self, a, b, w, d, surf=steel, **kwargs):
        self.add(cube(0), bar(a, b, w, d), surf, **kwargs)

    def pipe(self, pts, r, surf=steel, n=10, **kwargs):
        self.add(ribbon(pts, r, n), I, surf, **kwargs)

    def finalize(self):
        """Pack unique meshes once and compile motion inherited from parent groups."""
        if not self.items:
            raise ValueError("A scene needs at least one mesh")
        # Count and group first. Allocate the exact payload once even for
        # thousands of calls to add(), keeping both draw and callback order.
        batches = {}
        instances = 0
        for mesh, transform, material, group, extra in self.items:
            matrices = v(transform).reshape(-1, 4, 4)
            batches.setdefault(mesh, []).append((matrices, material, group, extra))
            instances += len(matrices)
        if not instances:
            raise ValueError("A scene needs at least one instance")

        self.base = np.zeros((instances, 8, 4), "f")
        self.groups = np.empty(instances, np.int32)
        self.ranges = []
        vertices, indices = [], []
        first_vertex = first_index = cursor = 0
        for mesh, parts in batches.items():
            first = cursor
            for transforms, material, group, extra in parts:
                n = len(transforms)
                records = self.base[cursor : cursor + n]
                records[:, :4] = transforms.transpose(0, 2, 1)
                records[:, 4:7] = v(material).reshape(-1, 3, 4)
                if extra is not None:
                    records[:, 7] = extra
                self.groups[cursor : cursor + n] = group
                cursor += n
            vertices.append(mesh.data)
            indices.append(mesh.indices + first_vertex)
            self.ranges.append((mesh.indices.size, cursor - first, first_index, 0, first))
            first_vertex += len(mesh.data)
            first_index += mesh.indices.size
        self._plan_motion()
        return np.concatenate(vertices), np.concatenate(indices)

    def _plan_motion(self):
        count = len(self.transforms)
        if self.groups.min() < 0 or self.groups.max() >= count:
            raise ValueError("Instance references a missing transform group")
        self.transforms_np = np.repeat(I[None], count, axis=0)
        moving = np.zeros(count, bool)
        self._updates = []
        for i, (parent, move) in enumerate(self.transforms[1:], 1):
            if not 0 <= parent < i:
                raise ValueError(f"Group {i} must follow its parent, got {parent}")
            moving[i] = moving[parent] or callable(move)
            if moving[i]:
                self._updates.append((i, parent, move))
            else:
                self.transforms_np[i] = self.transforms_np[parent] @ move

        self.dynamic = self.base.copy()
        self.used = np.flatnonzero(self.groups)
        animated = moving[self.groups]
        # An event is allowed to modify any record. In that case restore
        # parented transforms before each event and send the full buffer.
        if self.events:
            self._moving = self.used
            self.updates = (slice(0, len(self.base)),)
        else:
            fixed = self.used[~animated[self.used]]
            self._apply(fixed)
            self._moving = np.flatnonzero(animated)
            self.updates = _spans(self._moving)

    def _apply(self, rows):
        if len(rows):
            parents = self.transforms_np[self.groups[rows]]
            self.dynamic[rows, :4] = self.base[rows, :4] @ parents.transpose(0, 2, 1)

    def pose(self, frame):
        """Evaluate this shutter instant. The result is reused by the next call."""
        world = self.transforms_np
        for i, parent, move in self._updates:
            world[i] = world[parent] @ (move(frame) if callable(move) else move)
        self._apply(self._moving)
        for event in self.events:
            event(frame, self.dynamic, self.base)
        return self.dynamic
