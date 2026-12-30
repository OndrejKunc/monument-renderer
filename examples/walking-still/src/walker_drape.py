"""An inertial garment for Monument. Solve a woven skirt on the actual stride.

The waist is constrained to the moving pelvis. The weft circles the body.
Stretch, shear and bending are separate constraints. The local/global
projection is prefactored once for the whole performance. Nothing depends
on shot order, direction of travel through the shot, lens or shutter.
"""

from dataclasses import dataclass
from functools import lru_cache
from hashlib import sha256
from pathlib import Path
import os

import numpy as np
from scipy.sparse import coo_matrix, diags, eye
from scipy.sparse.linalg import splu

from score import CACHE, FPS, step
from walker_form import THIGH, SHIN, PELVIS, OTHER, side
from walker_pose import pose, xyz


@dataclass(frozen=True)
class Cut:
    start: float
    stop: float
    drop: float
    flare: float = 0.0
    wind: float = 1.0
    memory: float = 1.0
    boot: float = 0.0

    @property
    def records(self):
        return round((self.stop - self.start) * FPS) + 1


LINEN = Cut(68.0, 74.5, 0.709)
DAMASK = Cut(63.75, 69.0, 0.766, 0.048, 0.78, 1.173, 0.019)
WARMUP = 1.0
ROWS = 29
COLS = 72
SUBSTEPS = 3
PAD = 5
DT = 1.0 / (SUBSTEPS * FPS)
ANGLE = np.arange(COLS) * 2 * np.pi / COLS
A = np.broadcast_to(ANGLE, (ROWS, COLS))
U = np.broadcast_to(np.linspace(0.0, 1.0, ROWS)[:, None], A.shape)


def length(p):
    return np.sqrt(np.einsum("...i,...i->...", p, p))


def cut(pattern=LINEN):
    """A pair of flared panels gathered into one oval waistband."""
    u, t = U, A
    c, s = np.cos(t), np.sin(t)
    upper = np.exp(-(((u - 0.186) / 0.13) ** 2))
    gather = 0.012 * np.sin(10.0 * t - 1.11 * u + 1.23 * np.sin(3 * t - 0.7 * u)) + 0.005 * np.sin(
        15 * t + 3.0 * u
    )
    gather += 0.0023 * np.sin(22 * t + 2.0 * u + np.sin(t * 7))
    crimp = gather * (0.23 + upper * 0.84 + 1.03 * u)
    x = 0.016 + (0.149 + (0.069 + pattern.flare) * u + 0.012 * upper + crimp) * c
    y = (
        0.939
        - (pattern.drop - 0.038 * np.cos(t + 0.172) + 0.015 * np.sin(2.0 * t - 0.517)) * u
        + 0.0045 * np.sin(t + 1.172)
        - 0.006 * u * np.cos(2.0 * t - 0.04)
    )
    z = (0.189 + (0.019 + pattern.flare * 0.84) * u + 0.011 * upper + crimp) * s
    return np.stack((x, y, z), axis=-1) * 1.068


def operators(rest):
    n = COLS * ROWS
    j = np.arange(n).reshape(ROWS, COLS)
    right = np.roll(j, -1, axis=1)
    pairs = []

    # Distinct warp, weft and two bias directions. The cloth can
    # buckle and drape but the three lengths cannot vary arbitrarily.
    def add(i, j, k, stretch):
        i, j = i.ravel(), j.ravel()
        pairs.append((i, j, np.full(len(i), k), length(rest[i] - rest[j]) * stretch))

    add(j, right, 2.1e5, 1.034)
    add(j[:-1], j[1:], 3.9e5, 1.0)
    add(j[:-1], right[1:], 2.36e4, 1.013)
    add(right[:-1], j[1:], 4.23e4, 1.013)
    a, b, w, d = [np.concatenate(values) for values in zip(*pairs)]
    rows = np.arange(len(a))
    edge = coo_matrix(
        (np.tile([1.0, -1.0], len(a)), (np.repeat(rows, 2), np.column_stack((a, b)).ravel())),
        shape=(len(a), n),
    ).tocsr()
    force = (edge.T @ diags(w * (DT * DT))).tocsr()

    def bend(triples, k):
        cols = np.stack(triples, axis=-1).reshape(-1, 3)
        count = len(cols)
        b = coo_matrix(
            (np.tile([1.0, -2.0, 1.0], count), (np.repeat(np.arange(count), 3), cols.ravel())),
            shape=(count, n),
        )
        return (b.T @ b) * (k * DT * DT)

    # Suppress the sharp horizontal crease that a step would make at
    # the kneecap. Let the much softer vertical folds gather and release.
    warp = bend([j[:-2], j[1:-1], j[2:]], 1.57e4)
    weft = bend([np.roll(j, 1, axis=1), j, right], 1.46e3)
    pin = np.zeros(n)
    pin[:COLS] = 173.0
    pin[COLS : 2 * COLS] = 0.71
    lhs = eye(n) + diags(pin) + force @ edge + warp + weft
    # The weft retains a gentle memory of old pleats gathered high at the
    # waist. This is a soft curvature constraint, not a displacement.
    creases = weft @ rest
    return splu(lhs.tocsc()).solve, edge, force, d[:, None], pin[:, None], creases


def driver(t, waist):
    p = pose(t, step(t))
    a = p.form
    belt = p.bones[PELVIS]
    pin = waist @ belt[:3, :3].T / a.scale + belt[:3, 3]
    legs = []
    for k, j in ((1, 0), (-1, OTHER)):
        legs.append(
            [
                xyz(p.bones[q + j], side(pt, k))
                for q, pt in ((THIGH, a.hip), (SHIN, a.knee), (SHIN, a.ankle))
            ]
        )
    return np.vstack([pin, np.asarray(legs).reshape(-1, 3)])


def capsules(points, joints, boot=0.0):
    """Inequality projection against swept thigh, knee and calf stations."""
    for leg in joints:
        for i in (0, 1):
            a = leg[i]
            axis = leg[i + 1] - a
            x = points - a
            t = np.clip((x @ axis) / (axis @ axis), 0.0, 1.0)
            x -= t[:, None] * axis
            if i == 0:
                radius = 0.114 - 0.037 * t
                x[:, 0] -= 0.013 * t * (1.0 - t) * 4.0
            else:
                radius = (
                    0.077 - 0.030 * t + boot * t**3 + 0.016 * np.exp(-(((t - 0.386) / 0.261) ** 2))
                )
            dist = length(x)
            points += x * np.maximum(0.0, radius / np.maximum(dist, 1.0e-7) - 1.0)[:, None]
    return points


def solve(drivers, pattern):
    """Work in the tracking frame, in metres. Advance before every sample."""
    p = cut(pattern).reshape(-1, 3)
    integrate, edges, force, rest, pin, creases = operators(p)
    p += drivers[0, :COLS].mean(0) - p[:COLS].mean(0)
    previous = p.copy()
    motion = np.empty((pattern.records + 2 * PAD, ROWS, COLS, 4), "f")
    u = U.reshape(-1, 1)
    wake = np.maximum(0.0, -np.cos(A.ravel()))[:, None]
    wind = -pattern.wind * (2.3 + 6.4 * wake) * u**1.53
    count = 0
    for i, targets in enumerate(drivers):
        t = i * DT + pattern.start - WARMUP
        seam = targets[:-6]
        legs = targets[-6:].reshape(2, 3, 3)
        # Integrate damped velocity and external loads. The walk itself
        # supplies the initial impulse, through the legs and the waist.
        predicted = p + 0.961 * (p - previous)
        predicted[:, 1] -= 9.81 * DT * DT
        predicted[:, 0] += (DT * DT) * wind[:, 0] * (1.0 + 0.267 * np.cos(4.7 * t))
        predicted[:, 2] += (DT * DT) * u[:, 0] * (0.4 + 0.68 * np.sin(5.3 * t))
        previous = p
        p = predicted.copy()
        predicted += pattern.memory * creases * (0.393 + 0.68 * np.exp(-(((u - 0.24) / 0.28) ** 2)))
        predicted[: len(seam)] += pin[: len(seam)] * seam
        for iteration in range(7):
            e = edges @ p
            rhs = predicted + force @ (e * rest / np.maximum(1.0e-7, length(e)[:, None]))
            p = integrate(rhs)
            if iteration >= 3:
                capsules(p, legs, pattern.boot)
        p[:COLS] = seam[:COLS]
        if i >= round(WARMUP / DT) - PAD * SUBSTEPS and i % SUBSTEPS == 0:
            row = motion[count]
            row[:, :, :3] = p.reshape(ROWS, COLS, 3)
            row[:, :, 3] = 1.0
            count += 1
    if count != pattern.records + 2 * PAD or not np.isfinite(motion).all():
        raise ValueError("Incomplete drapery")
    # A two-sided low-pass removes residual pressure chatter at contact,
    # leaving the cadence and the pinned waistband exactly in phase.
    from scipy.ndimage import gaussian_filter1d

    motion[:, 1:, :, :3] = gaussian_filter1d(motion[:, 1:, :, :3], 1.262, axis=0)
    return motion[PAD:-PAD].copy()


@lru_cache(maxsize=2)
def cloth(pattern=LINEN):
    """Cache only the simulation. The same geometry drives both cameras."""
    rest = cut(pattern)[:2].reshape(-1, 3)
    t0 = pattern.start - WARMUP
    t1 = pattern.stop + PAD / FPS
    drivers = np.asarray([driver(t0 + i * DT, rest) for i in range(round((t1 - t0) / DT) + 1)])
    stamp = sha256(Path(__file__).read_bytes())
    stamp.update(repr(pattern).encode("ascii"))
    stamp.update(drivers.tobytes())
    folder = CACHE / "weave"
    folder.mkdir(parents=True, exist_ok=True)
    file = folder / (stamp.hexdigest() + ".npy")
    if file.exists():
        return np.load(file, allow_pickle=False)
    data = solve(drivers, pattern)
    tmp = file.with_suffix(f".{os.getpid()}.part.npy")
    np.save(tmp, data)
    tmp.replace(file)
    return data


if __name__ == "__main__":
    import time

    start = time.perf_counter()
    field = cloth()
    print(field.shape, round(time.perf_counter() - start, 2), "seconds")
