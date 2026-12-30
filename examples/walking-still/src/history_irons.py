"""A flat masonry chisel and keyed mallet, measured from the hand.

The traveller and his crew use the same iron. The lip is broad and ground
from both sides. The striking end has a mushroom cap over a tapered ferrule.
"""

from functools import lru_cache
from math import pi, tau

import numpy as np
from monument.geometry import Shape, cube, drum, gridcols, join, lathe, ribbon
from monument.space import S, T, Z, v

TIP = 0.237
CAP = 0.098
MALLET = 0.293
FACE = 0.111


@lru_cache(None)
def chisel(close):
    n = 31 if close else 12
    grip = lathe(
        [
            (0.0, -0.091),
            (0.016, -0.089),
            (0.017, -0.081),
            (0.017, -0.074),
            (0.0142, -0.058),
            (0.0139, 0.051),
            (0.0153, 0.057),
            (0.0157, 0.064),
            (0.0147, 0.079),
            (0.0, 0.08),
        ],
        n,
        flutes=9,
        ripple=0.009,
        smoothness=True,
    )
    hoop = lathe(
        [
            (0.014, 0.059),
            (0.0162, 0.061),
            (0.017, 0.07),
            (0.0168, 0.079),
            (0.014, 0.081),
            (0.009, 0.081),
        ],
        n,
    )
    cap = lathe(
        [
            (0.0, -CAP),
            (0.014, -0.097),
            (0.017, -0.095),
            (0.0188, -0.091),
            (0.018, -0.084),
            (0.0174, -0.08),
            (0.014, -0.08),
        ],
        n,
    )
    bands = [
        drum(n, 0.16).place(T(y=y) @ S(r, 0.003, r))
        for y, r in ((-0.081, 0.0181), (-0.072, 0.0173), (0.059, 0.0161), (0.073, 0.0178))
    ]
    if close:
        t = np.linspace(0.0, tau * 11, 157)
        lacing = ribbon(
            np.c_[0.014 * np.cos(t), -0.059 + 0.115 * t / t[-1], 0.014 * np.sin(t)], 0.00093, 6
        )
    else:
        lacing = drum(n, 0.1).place(T(y=-0.059) @ S(0.0147, 0.004, 0.0147))
    # Small octagonal cutting iron. Duplicate the corners for the highlights.
    profile = v(
        [
            [0.076, 0.0103, 0.0103],
            [0.083, 0.011, 0.011],
            [0.089, 0.0091, 0.0091],
            [0.172, 0.0092, 0.0092],
            [0.185, 0.0096, 0.0087],
            [0.207, 0.0141, 0.0069],
            [0.22, 0.0173, 0.0054],
            [0.228, 0.0186, 0.0042],
            [TIP - 0.0003, 0.0186, 0.00049],
            [TIP, 0.0183, 0.00043],
        ]
    )
    y, half, d = profile.T[:, :, None]
    x = v([1.0, 1.0, 0.616, -0.616, -1.0, -1.0, -0.616, 0.616, 1.0])[None, :]
    z = v([0.572, -0.572, -1.0, -1.0, -0.572, 0.572, 1.0, 1.0, 0.572])[None, :]
    q = np.stack(np.broadcast_arrays(half * x, y, d * z), -1)

    def bevel(q):
        return join(*(Shape(q[:, i : i + 2], gridcols(2, len(q))) for i in range(8)))

    edge = join(bevel(q[-3:]), Shape(q[-1, :8], [[0, i + 1, i + 2] for i in range(6)]))
    return (
        ("shaft", grip),
        ("brass", join(hoop, *bands)),
        ("iron", cap),
        ("band", lacing),
        ("tempered", bevel(q[:-2])),
        ("bright", edge),
    )


def carry(actor):
    materials = {
        "shaft": actor.material(110, "96502c", 0.03, 0.587, wear=0.214),
        "band": actor.material(106, "57291a", 0.09, 0.651, wear=0.239),
        "brass": actor.material(109, "c39551", 0.724, 0.381, wear=0.269),
        "iron": actor.material(114, "675c54", 0.71, 0.387, wear=0.32),
        "tempered": actor.material(114, "afa294", 0.78, 0.339, wear=0.216),
        "bright": actor.material(109, "e1d3bb", 0.89, 0.243, wear=0.073),
    }
    for kind, mesh in chisel(True):
        actor.rigid(mesh, materials[kind], lambda p, c: p.shaft)


@lru_cache(None)
def mallet(close):
    # A straight ash handle passes through a beech head. The narrow wedge at
    # the top is flush with the tenon. Brass pins retain the two iron hoops.
    n = 24 if close else 10
    stem = lathe(
        [
            (0.0, -0.087),
            (0.014, -0.087),
            (0.0187, -0.081),
            (0.0187, -0.066),
            (0.014, -0.054),
            (0.014, 0.077),
            (0.017, 0.172),
            (0.018, 0.218),
            (0.022, 0.238),
            (0.019, MALLET + 0.059),
            (0.0, MALLET + 0.059),
        ],
        n,
        flutes=4,
        ripple=0.036,
        smoothness=True,
    )
    pivot = T(y=MALLET) @ Z(-pi / 2)
    head = lathe(
        [
            (0.0, -FACE),
            (0.054, -FACE),
            (0.061, -0.106),
            (0.063, -0.097),
            (0.058, -0.064),
            (0.059, 0.062),
            (0.064, 0.091),
            (0.062, 0.103),
            (0.057, 0.111),
            (0.0, 0.111),
        ],
        n,
        flutes=8,
        ripple=0.013,
        smoothness=True,
    ).place(pivot)
    rings = [drum(n, 0.1).place(pivot @ T(y=y) @ S(0.0635, 0.014, 0.0635)) for y in (-0.078, 0.078)]
    key = cube(0.07, 1).place(T(y=MALLET + 0.061) @ S(0.024, 0.012, 0.009))
    return (("shaft", stem), ("lacing", head), ("iron", join(*rings)), ("brass", key))
