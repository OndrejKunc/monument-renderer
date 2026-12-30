"""Population LOD. In a long column the last ranks are only a few pixels high."""

from collections import defaultdict
from functools import lru_cache

import numpy as np
from monument.geometry import ball, cube, join, mat
from monument.space import S, T, X, bar, v

from history_craft import taper
from history_figures import SWATCHES, troupe


@lru_cache(maxsize=12)
def outline(role, pose):
    """The distant ranks keep the distinctive silhouettes of the near actors."""
    snow = role == "soldier"
    east = role == "guard"
    worker = role == "hauler"
    store = defaultdict(list)

    def put(dye, mesh, m):
        store[dye].append(mesh.place(m))

    def stick(dye, a, b, w, depth=None):
        put(dye, cube(0), bar(a, b, w, depth))

    tone = "cloak" if snow and pose == 1 else "navy" if snow else "wine" if east else "linen"
    for side in (-1, 1):
        x = 0.106 * side
        stick(
            "skin" if worker else "hide",
            (x, 0.788, 0.0),
            (x * 0.977, 0.024, 0.044 * side),
            0.116,
            0.131,
        )
        elbow = (side * 0.247, 1.103, 0.061)
        if worker:
            wrist = (side * 0.069, 1.12, 0.311)
        elif side > 0:
            wrist = (side * 0.219, 1.233, 0.261)
        else:
            wrist = (side * 0.241, 0.856, 0.133)
        stick(tone, (0.187 * side, 1.36, 0.0), elbow, 0.121)
        stick(tone, elbow, wrist, 0.103)
    low = 0.41 if snow else 0.567
    put(tone, taper(1.0, 0.736, 5), T(y=0.5 * (1.0 + low)) @ S(0.246, 1.0 - low, 0.184))
    put("iron" if east else tone, taper(0.831, 1.0, 5), T(y=1.177) @ S(0.225, 0.527, 0.156))
    put("skin", ball(5, 3), T(0.0, 1.574, 0.02) @ S(0.096, 0.127, 0.106))
    if worker:
        put("cream", ball(5, 3), T(0.0, 1.667, -0.01) @ S(0.124, 0.077, 0.139))
    elif east:
        put("iron", ball(5, 3), T(0.0, 1.671, -0.017) @ S(0.117, 0.091, 0.131))
        put("scarlet", cube(0), T(y=1.787) @ S(0.043, 0.16, 0.061))
        stick("shaft", (0.199, 0.127, 0.381), (0.249, 2.447, 0.177), 0.033)
        put("bronze", taper(1.0, 0.011, 4), T(0.244, 2.549, 0.177) @ S(0.038, 0.211, 0.041))
    else:
        put(
            "felt", taper(0.871, 1.0, 5), T(0.0, 1.739, -0.019) @ X(-0.079) @ S(0.134, 0.246, 0.136)
        )
        if pose != 1:
            put("scarlet", cube(0), T(-0.061, 1.926, 0.01) @ S(0.061, 0.151, 0.064))
            stick("cream", (-0.157, 1.421, 0.133), (0.121, 1.044, 0.157), 0.057, 0.029)
            stick("cream", (0.157, 1.421, 0.133), (-0.121, 1.044, 0.157), 0.057, 0.029)
        stick("shaft", (0.198, 0.179, 0.341), (0.247, 2.14, 0.216), 0.043)
        stick("bright", (0.241, 2.071, 0.223), (0.257, 2.43, 0.198), 0.022)
    return [(dye, join(*pieces)) for dye, pieces in store.items()]


def cast(s, role, transforms, seed=82, lod=1, gait=0.0, poses=None):
    """Each actor is authored standing towards +Z. Positive gait advances one
    footfall by 0.627*gait metres and is paired with an external dolly.
    """
    matrices = v(transforms).reshape(-1, 4, 4)
    if not len(matrices):
        return
    if lod < 2:
        troupe(s, role, matrices, seed, lod, gait, poses)
        return
    rng = np.random.default_rng(seed)
    allocation = rng.integers(2, size=len(matrices))
    for pose in (0, 1):
        ms = matrices[allocation == pose]
        n = len(ms)
        if not n:
            continue
        ph = rng.uniform(-0.576, 0.576, n) if gait else rng.uniform(0.0, 6.28, n)
        motion = np.c_[ph, np.full(n, gait), np.zeros((n, 2))]
        for dye, batch in outline(role, pose):
            metallic = dye in ("bright", "bronze", "iron")
            colors = SWATCHES[dye][1].split()
            swatch = v(
                [
                    mat(
                        color,
                        0.79 if metallic else 0.017,
                        0.373 if metallic else 0.741,
                        wear=0.19,
                        kind=214,
                    )
                    for color in colors
                ]
            )
            s.add(batch, ms, swatch[rng.integers(len(swatch), size=n)], extra=motion)
