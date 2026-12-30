"""Walking Still • wearable geometry for Monument, in common bind space."""

from contextlib import contextmanager
from functools import lru_cache
from pathlib import Path

import numpy as np

from monument.geometry import Shape, gridcols, mat, normals
from monument.space import I, unit, v
from walker_form import Form, COUNT, pack, skin
from walker_pose import pose


ASSETS = Path(__file__).resolve().parents[1] / "assets" / "walker"


@lru_cache(maxsize=2)
def anatomy(woman):
    """Fitted underlayer, exposed limbs, head. Shared across all acts."""
    raw = np.load(ASSETS / ("female.npz" if woman else "male.npz"))
    xyz = v(raw["xyz"]) * 1.0e-6
    tri = np.cumsum(raw["tri"], dtype=np.int32).reshape(-1, 3)
    # Supplement the original hand with its five independent distal hinges,
    # including for older body caches built with a shared curl.
    uv = raw["uv"]
    hand = (xyz[:, 2] > 0.285) & (xyz[:, 1] < 0.897) & (xyz[:, 1] > 0.613)
    uv[hand] = pack(skin(xyz[hand], Form(woman)))
    return Shape(xyz, tri, uv=uv, ambient=0.16 + 0.84 * v(raw["ao"]) / 255.0)


def select(mesh, faces=None, pos=None, normal=None, light=None):
    """Subset with continuous boundary normals even on material seams."""
    f = mesh.indices if faces is None else mesh.indices[faces]
    used = np.zeros(len(mesh.data), bool)
    used[f] = True
    ids = np.cumsum(used, dtype=np.uint32) - 1
    x = mesh.data[used].copy()
    if pos is not None:
        x[:, :3] = pos[used]
    if normal is not None:
        x[:, 3:6] = normal[used]
    if light is not None:
        x[:, 8] *= v(light)[used]
    return Shape(x[:, :3], ids[f], x[:, 3:6], x[:, 6:8], x[:, 8])


def refined_ends(mesh, active=None):
    """One local subdivision step on the toes and fingers only.

    The new point is projected towards both endpoint tangent planes. Split
    the boundary triangles as well, so each new edge has one shared vertex.
    Interpolating the actual joint influences retains the original contact.
    """
    p = mesh.data[:, :3]
    x, y, z = p.T
    if active is None:
        active = (y < 0.102) | ((abs(z) > 0.293) & (y < 0.851))
    tri = mesh.indices
    m = active[tri]
    count = m.sum(1)
    if not np.any(count == 3):
        return mesh
    full = tri[count == 3]
    rim = count == 2
    # Rim triangles are rotated to have their only uncut corner first.
    turn = np.argmin(m[rim], axis=1)
    order = (turn[:, None] + np.arange(3)[None, :]) % 3
    a, b, c = np.take_along_axis(tri[rim], order, axis=1).T
    i = np.concatenate((full.ravel(), b)).astype(np.int64)
    j = np.concatenate((full[:, [1, 2, 0]].ravel(), c)).astype(np.int64)
    keys = np.minimum(i, j) * len(p) + np.maximum(i, j)
    edge, seq = np.unique(keys, return_inverse=True)
    lo, hi = edge // len(p), edge % len(p)
    seq = (seq + len(p)).astype(np.uint32)
    ab, bc, ca = seq[: 3 * len(full)].reshape(-1, 3).T
    cut = seq[3 * len(full) :]
    i, j, k = full.T
    face = np.vstack(
        (
            tri[count < 2],
            np.stack((a, b, cut), 1),
            np.stack((a, cut, c), 1),
            np.stack((i, ab, ca), 1),
            np.stack((j, bc, ab), 1),
            np.stack((k, ca, bc), 1),
            np.stack((ab, bc, ca), 1),
        )
    )
    start, end = mesh.data[lo], mesh.data[hi]
    mid = 0.5 * (start + end)
    radius = 0.5 * (end[:, :3] - start[:, :3])
    for n, sign in ((start[:, 3:6], -1.0), (end[:, 3:6], 1.0)):
        height = np.sum(n * radius, axis=1, keepdims=True)
        mid[:, :3] += sign * np.clip(height * 0.236, -0.00059, 0.00059) * n
    mid[:, 3:6] = unit(mid[:, 3:6])
    w = np.zeros((len(edge), COUNT), "f")
    for points in (start, end):
        pair = points[:, 6:8].astype(np.int32)
        ids = np.stack((pair >> 19, (pair >> 14) & 31), axis=2).reshape(-1, 4)
        weight = np.stack(((pair >> 7) & 127, pair & 127), axis=2).reshape(-1, 4)
        np.add.at(w, (np.arange(len(edge))[:, None], ids), weight)
    mid[:, 6:8] = pack(w)
    data = np.vstack((mesh.data, mid))
    return Shape(data[:, :3], face, data[:, 3:6], data[:, 6:8], data[:, 8])


def strands(path, rad, width=5, squash=1.0, ao=1.0):
    """Variable-radius tapered locks, fibres and braids in one indexed mesh.

    The normal basis follows the whole lock, so large clumps have a continuous
    specular streak even as they bend under a collar or over the brow.
    """
    q = v(path)
    count, steps, _ = q.shape
    d = unit(np.gradient(q, axis=1))
    base = np.where(np.abs(d[:, 0, 0:1]) < 0.87, v([1, 0, 0]), v([0, 0, 1]))
    a = unit(np.cross(d[:, 0], base))
    a = unit(a[:, None, :] - d * (d * a[:, None, :]).sum(2, keepdims=True))
    b = np.cross(d, a)
    turn = np.arange(width, dtype="f") * (2 * np.pi / width)
    c = a[:, :, None, :] * np.cos(turn)[None, None, :, None]
    s = b[:, :, None, :] * np.sin(turn)[None, None, :, None]
    surface = q[:, :, None, :] + v(rad)[:, :, None, None] * (c + s * squash)
    f = gridcols(width, steps, True)[None] + (np.arange(count) * width * steps)[:, None, None]
    return Shape(
        surface,
        f,
        unit(c + s / squash),
        ambient=np.broadcast_to(v(ao), (count, steps))[:, :, None].repeat(width, axis=2),
    )


def rings(coords, ao=1.0, flip=True):
    """Wrapped concentric rings, indexed vertically first."""
    h, w, _ = coords.shape
    f = gridcols(w, h, True)
    if flip:
        f = f[:, ::-1]
    return Shape(coords, f, ambient=np.broadcast_to(v(ao), (h, w)))


def tube(profile, n=96):
    """Anatomical lathe, profile rows are x, y, radius along x, radius along z."""
    a = np.arange(n) * np.pi * 2 / n
    x, y, r, z = v(profile).T[:, :, None]
    return np.stack(np.broadcast_arrays(x + r * np.cos(a), y, z * np.sin(a)), axis=2)


class Actor:
    """Bind the joints once. Any number of materials may share the same rig.

    A fresh shape per skinned batch guarantees contiguous palette-relative
    indexing, including when a reflection calls build() under another parent.
    """

    def __init__(self, scene, name, woman=False, shell=False):
        self.scene, self.name, self.woman, self.shell = scene, name, woman, shell
        self.form = Form(woman)
        from walker_portrait import HORIZON, traveller

        self.contemporary = name in HORIZON and not woman
        self.mesh = traveller() if self.contemporary else anatomy(woman)
        self.gate = None
        self.anchor = (0.0, 0.0, 0.0)
        self.offset = COUNT
        self._mounted = []
        self.frame = lambda c: pose(c.t, c.step, woman, shell)
        self.palette = Shape([[0, 0, 0]], [[0, 0, 0]], [[0, 1, 0]])
        for i in range(COUNT):
            scene.add(self.palette, lambda c, j=i: self.frame(c).bones[j], parent=0)

    def material(self, tag, color, metal=0, rough=0.54, glow=0, wear=0.12, arg=0, opt=0):
        base = mat(color, metal, rough, glow, wear, tag, arg, opt)
        if self.woman:
            # One marker shared by her hair, clothes, skin and ornaments.
            return (*base[:10], -91.0, 0.0)
        # A shell keeps its original material. The departure changes time
        # and pose without suddenly replacing the metal, face or hair.
        return (*base[:10], -92.0, 0.0) if self.shell else base

    @contextmanager
    def changing(self, time, duration=0.48, pivot=None):
        """Draw a set of parts out of a socket. Negative duration retracts."""
        last = self.gate
        self.gate = (time, duration, pivot)
        try:
            yield
        finally:
            self.gate = last

    @contextmanager
    def pinned(self, point):
        """Share one material point between a garment and its attachments."""
        previous = self.anchor
        self.anchor = point
        try:
            yield
        finally:
            self.anchor = previous

    def sew(self, mesh, material, weights=None):
        """Use embedded suit weights, rigid bone number or custom skin array."""
        piece = Shape.__new__(Shape)
        piece.indices = mesh.indices
        piece.data = mesh.data if weights is None else mesh.data.copy()
        if weights is not None:
            if isinstance(weights, int):
                piece.data[:, 6:8] = [(weights << 19) + (127 << 7), 0]
            else:
                piece.data[:, 6:8] = pack(weights)
        centre = self.anchor
        if self.gate and self.shell and self.gate[1] < 0:
            return
        if self.gate and not self.shell:
            time, duration, pivot = self.gate
            material = (*material[:10], time, duration)
            centre = piece.data[:, :3].mean(0) if pivot is None else pivot
        self.scene.add(piece, I, material, extra=(*centre, self.offset))
        self.offset += 1

    def cloth(self, mesh, material):
        self.sew(mesh, material, skin(mesh.data[:, :3], self.form))

    def rigid(self, mesh, material, move):
        """A socket-local object in front of the actor, still mirrorable."""
        # Defer these until the palette and skinned batches are complete.
        if not hasattr(self, "_rigid"):
            self._rigid = []
        self._rigid.append((mesh, material, move))

    def mount(self, callback):
        self._mounted.append(callback)

    def finish(self):
        for callback in self._mounted:
            callback()
        for mesh, material, move in getattr(self, "_rigid", ()):
            self.scene.add(mesh, lambda c, m=move: m(self.frame(c), c), material)
