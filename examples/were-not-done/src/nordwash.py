"""Spray geometry. The wave contact, rolled lips and ballistic trajectories
are evaluated together in the geometry pass, including the shadow caster.
"""

from form import *


@lru_cache(None)
def spindrift(n, seed):
    # Preseeded octahedra. Each vertex of an octahedron keeps the same six
    # random variates. 'normal' is the unit offset about the droplet centre.
    g = np.random.default_rng(seed)
    q = g.uniform(0.001, 0.999, (n, 6))
    k = v([[-1, 0, 0], [0, 0, -1], [1, 0, 0], [0, 0, 1], [0, 1, 0], [0, -1, 0]])
    faces = np.array(
        [(0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4), (1, 0, 5), (2, 1, 5), (3, 2, 5), (0, 3, 5)]
    )
    ix = 6 * np.arange(n)[:, None, None] + faces[None]
    p = np.repeat(q, 6, axis=0)
    return Shape(p[:, :3], ix, np.tile(k, (n, 1)), p[:, 3:5], p[:, 5])


def leading(c):
    return T(c.aux[2, 0], 0.0, c.aux[2, 1])


def bow(s, length, beam, speed, scale, track=leading, detail=2, seed=1337):
    """length is measured from the centre of flotation to the stem."""
    par = s.parent
    s.under(s.group(track))
    args = (length, beam, speed, scale)
    sheet = panel(*((66, 12), (104, 21), (201, 31))[detail])
    for side in (-1, 1):
        for lane in range((1, 2, 4)[detail]):
            s.add(sheet, I, mat("b9d1da", 0.0, 0.366, 0.0, 0.0, 108, side, lane), extra=args)
        n = (0, 871, 6894)[detail]
        if n:
            s.add(
                spindrift(n, seed + side),
                I,
                mat("c9d7dd", 0.0, 0.578, 0.0, 0.0, 109, side, 0),
                extra=args,
            )
    s.under(par)
