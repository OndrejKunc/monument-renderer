"""Billboard particles, evaluated continuously on the GPU at exposure time."""

import numpy as np
from .engine import ADD, HDR, attachment, g
from .space import v


class Sparks:
    def __init__(self, ren, points):
        d = ren.device
        if not hasattr(ren, "sparks"):
            ren.sparks = ren.compile(
                ren.program.source("sparks"), "particle", "glint", [HDR], blend=ADD
            )
        a = np.concatenate(points)
        self.n = len(a)
        self.buffer = d.create_buffer_with_data(data=a, usage=g.BufferUsage.STORAGE)
        self.bind = ren.bind(
            ren.sparks, [0, 1, 2], override={1: dict(buffer=self.buffer), 2: ren.depth}
        )

    def emit(self, enc, ren, state):
        p = enc.begin_render_pass(color_attachments=[attachment(ren.sum, True)])
        p.set_pipeline(ren.sparks)
        p.set_bind_group(0, self.bind)
        p.draw(6, self.n)
        p.end()


def spray(
    scene,
    n,
    at=0.0,
    pos=(0, 0, 0),
    spread=(2, 2, 2),
    vel=(0, 0.35, 0),
    variation=(0.15, 0.12, 0.15),
    g=(0, 0, 0),
    color=(3, 1.76, 0.66),
    r=0.012,
    life=3,
    mode=0,
    seed=1,
    span=None,
):
    rng = np.random.default_rng(seed)
    q = np.zeros((n, 16), "f")
    q[:, :3] = v(pos) + rng.uniform(-1, 1, (n, 3)) * v(spread)
    q[:, 4:7] = v(vel) + rng.normal(size=(n, 3)) * v(variation)
    q[:, 7] = life * rng.uniform(0.61, 1.38, n)
    q[:, 3] = at + (rng.random(n) * (span or 0.0) if mode in [1, 3] else -q[:, 7] * rng.random(n))
    q[:, 8:11] = v(color) * rng.uniform(0.28, 1.4, (n, 1))
    q[:, 11] = r * np.exp(rng.normal(-0.28, 0.6, n))
    q[:, 12:15] = g
    q[:, 15] = mode
    scene.particles.append(q)
    return q
