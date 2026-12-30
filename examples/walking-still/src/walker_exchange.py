"""Shared fixation targets in the final shot.

The eye vectors are expressed at the surface of each 12.12 mm globe in
head space. Clipping is anatomical. A rapid gaze change reaches its limit
briefly, then the rotating neck brings the new subject into easy reach.
"""

from math import atan2, cos, hypot, sin

import numpy as np

from monument.space import smooth
from walker_form import HEAD
from walker_pose import window


def _local(actor, vector):
    x, y, z = actor.bones[HEAD, :3, :3].T @ vector
    az = min(0.565, max(-0.565, atan2(z, x)))
    el = min(0.204, max(-0.331, atan2(y, hypot(x, z))))
    return np.array([sin(az) * cos(el), sin(el)])


def eyes(t, him, her):
    """The eye pursues a partner, then leads a turn toward the shared hill."""
    direction = her.head - him.head
    # The ridge is the same in both world views. A brief beat on the
    # shallows precedes the climb toward the light.
    ridge = np.array([1.0, 0.232, 0.013])
    low = np.array([1.0, 0.063, -0.011])
    ahead = low + (ridge - low) * smooth(217.81, 218.103, t)
    there = max(window(t, 216.616, 216.813, 220.513, 220.712), smooth(222.074, 222.268, t))
    a = _local(him, direction) * (1.0 - there) + _local(him, ahead) * there
    # Her eyes lift from her fingertips before she starts walking. Hold
    # him in focus for a moment after he has turned away, then follow.
    ground = np.array([1.0, -0.471, 0.126])
    watch = ground + (ridge - ground) * smooth(213.04, 214.481, t)
    near = window(t, 214.501, 214.704, 218.611, 218.874)
    b = _local(her, watch) * (1.0 - near) + _local(her, -direction) * near
    # Individual fixations, a few degrees apart. The offsets are tiny
    # compared with the pursuit motion. The anatomical centres differ.
    a *= 0.01161
    # Limit the leading saccade to the aperture still visible under
    # the brow on the final turn. The head finishes catching up.
    a[0] += (max(-0.00384, a[0]) - a[0]) * smooth(220.456, 220.75, t)
    b *= 0.01169
    a[1] -= 0.001214
    b[1] += 0.000414
    a[0] += 0.000239 * window(t, 214.12, 214.183, 215.28, 215.361)
    a[1] += 0.000282 * window(t, 220.109, 220.193, 221.942, 222.034)
    a[0] -= 0.000391 * window(t, 222.083, 222.185, 223.641, 223.713)
    a[1] += 0.000183 * window(t, 225.839, 225.917, 226.41, 226.517)
    b[1] -= 0.000479 * window(t, 215.49, 215.598, 215.901, 215.983)
    b[0] -= 0.000426 * window(t, 217.23, 217.329, 218.075, 218.204)
    b[1] -= 0.000312 * window(t, 220.75, 220.836, 221.52, 221.632)
    b[0] += 0.000573 * window(t, 219.306, 219.396, 220.096, 220.167)
    b[0] -= 0.000342 * window(t, 220.756, 220.854, 221.76, 221.845)
    # At long range the iris clears the upper rim naturally. The eye
    # follows the head towards the ridge as the short focus relaxes.
    b[1] -= 0.000716 * smooth(218.76, 219.602, t)
    b[1] += 0.000169 * smooth(225.401, 225.475, t)
    return a, b
