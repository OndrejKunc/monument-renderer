"""The tread rings out like a strike in a foundry."""

from math import floor, ceil, pi
import numpy as np
from monument.space import v, smooth
from monument.particles import spray
from monument.geometry import Shape, mat, gridcols, ball
from score import BY_NAME, ENDS, step


def steps(s, name):
    rng = np.random.default_rng(1160)
    lo = BY_NAME[name].time - 1.6
    hi = ENDS[name] + 1.6
    if name == "strand":
        hi = 203.66
    for hit in range(ceil(step(lo)), floor(step(hi)) + 1):
        a, b = lo, hi
        # Both sets solve the same sub-frame heel strike from different
        # handles. Converge to the same float32 birth time on either side.
        for _ in range(32):
            now = (a + b) * 0.5
            if step(now) < hit:
                a = now
            else:
                b = now
        if 157.47 < now < 176.97 or 181.91 < now < 194.36:
            continue
        radius = 0.004 if name == "strand" else 0.0067
        n = 54
        w = 1 if hit % 2 == 0 else -1
        cloud = spray(
            s,
            n,
            at=now,
            pos=(0.28, 0.006, 0.087 * w),
            spread=(0.093, 0.01, 0.063),
            vel=(-1.27, 0.21, 0.0),
            variation=(0.296, 0.167, 0.379),
            life=0.943,
            r=radius,
            color=(2.84, 1.81, 0.647) if w == 1 else (3.81, 1.22, 0.317),
            g=(-0.19, -0.44, 0),
            mode=1,
            seed=hit + 274,
            span=0.051,
        )
        # The same fire follows the same heel across the spiral boundary.
        flicker = np.random.default_rng(1160 + hit) if 176.97 <= now <= 181.91 else rng
        cloud[:, 8:11] *= flicker.uniform(0.217, 1.12, (n, 1)) * smooth(204.61, 201.0, now)


def harp(s):
    """A many-stranded light bridge. The vertex pass rolls the trusses into a
    single arc. All the wires have their own slack and a fixed dock in space."""
    paths, brightness, types = [], [], []
    rng = np.random.default_rng(182)
    # A 4K camera can follow individual fibres across the entire arch.
    n = 529
    x = np.linspace(-6.0, 46.0, n)
    for side in (-1, 1):
        for lane in range(89):
            a = rng.uniform(0.0, 2 * pi)
            z = side * rng.uniform(0.73, 1.19)
            y = rng.uniform(-0.234, 0.09)
            coil2 = lane > 58
            if coil2:
                z = side * rng.uniform(1.46, 2.46)
                y = rng.uniform(0.02, 1.06)
            u = rng.normal(0.31, 0.09)
            xyz = np.stack(
                (x, y + 0.03 * np.cos(x * u + a * 2), z + 0.11 * np.sin(x * u + a)), axis=1
            )
            paths.append(xyz)
            brightness.append(rng.uniform(0.21, 1.21))
            types.append(side * (2 if coil2 else 1))
    # Triangle strips have a physical cross-section, so they roll with the view.
    path = v(paths)
    width = rng.uniform(0.00112, 0.0047, (len(path), 1, 1))
    v0 = np.stack(
        (
            path + [0, -1.0, -0.51] * width,
            path + [0, 1.0, -0.51] * width,
            path + [0, 0.0, 1.16] * width,
        ),
        axis=2,
    )
    uv = np.zeros((*v0.shape[:3], 2), "f")
    uv[:, :, :, 0] = np.array(types)[:, None, None]
    uv[:, :, :, 1] = rng.uniform(-1.0, 1.0, size=(len(path), 1, 1))
    ids = gridcols(3, n, True)[None] + np.arange(len(path))[:, None, None] * 3 * n
    ao = np.broadcast_to(np.array(brightness)[:, None, None], v0.shape[:3])
    s.add(Shape(v0, ids, uv=uv, ambient=ao), surf=mat("efd8a7", 0, 0.45, 0, 0, 463))
    # Fine tracer particles along the supports and their suspension chains.
    n = 17893
    x = rng.uniform(-4, 36, n)
    k = rng.choice((-1, 1), n)
    pos = np.column_stack((x, rng.normal(0.04, 0.137, n), k * rng.uniform(0.676, 2.15, n)))
    w = np.minimum(0.014, rng.lognormal(-4.94, 0.557, n))
    from monument.space import series

    s.add(
        ball(7, 4),
        series(pos, w),
        mat("f7c77f", 0, 0.3, 0, 0, 464),
        extra=np.column_stack((k, rng.random(n), rng.random(n), rng.random(n))),
    )
