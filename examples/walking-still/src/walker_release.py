"""A few fine threads run out between the two sets of changing joints."""

import numpy as np
from monument.geometry import surface, mat
from monument.space import I, T, v
from walker_form import HEAD, CHEST, ARM, PALM, THIGH, OTHER
from walker_pose import pose, xyz
from airborne import voyager


# Rest anchors in metres. The release runs up from the trailing knee to the
# temple. Each end stays attached to its own bone while both figures move.
ANCHORS = (
    (THIGH + OTHER, (0.001, 0.573, -0.122), 157.912),
    (THIGH, (0.049, 0.766, 0.112), 158.087),
    (PALM, (0.063, 0.868, 0.383), 158.561),
    (ARM, (0.014, 1.288, 0.199), 158.408),
    (CHEST, (0.063, 1.189, -0.062), 158.791),
    (HEAD, (-0.011, 1.556, 0.056), 158.935),
)


def tether(c, index):
    joint, rest, end = ANCHORS[index]
    if c.t < 157.425 or c.t > end + 0.054:
        return T(0, -5103, 0)
    a = xyz(pose(c.t, c.step, shell=True).bones[joint], v(rest))
    b = xyz(voyager(c.t, c.step).bones[joint], v(rest))
    m = I.copy()
    m[:3, 0] = b - a
    m[:3, 3] = a
    return m


def loom(s):
    u = np.linspace(0, 1, 65)[None, :]
    angle = np.linspace(0, 2 * np.pi, 7)[:, None]
    wire = surface(u, np.sin(angle), np.cos(angle), closed=False)
    for k, (_, _, end) in enumerate(ANCHORS):
        with s.scope(lambda c, k=k: tether(c, k)):
            for i in range(5):
                seed = ((k + 1) * 0.573 + i * 0.813) % 1.0
                s.add(
                    wire, I, mat("d79031", 0.72, 0.27, 0, 0, 468, seed, end + 0.137 * (seed - 0.59))
                )
