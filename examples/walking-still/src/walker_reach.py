"""An open hand rises towards the sun. Angles here live on the arm's
two unit spheres. Only the settled pose at the brow has a spatial target.
A reaching gesture can therefore start from either side of the walk cycle.
"""

from math import sin, sqrt

import numpy as np
from scipy.interpolate import CubicSpline

from monument.space import smooth
from walker_form import vec, normalized


# +X forward, +Y up, +Z away from the torso. At the start the forearm
# folds while the humerus is still hanging. Later the open hand sweeps
# past the outside of the cheek and turns towards the brow. The shoulder
# follows that action. The return is slightly lower and nearer the body.
_POSITIONS = (0.0, 0.206, 0.422, 0.563, 0.695, 0.803, 0.904, 1.0)
_ARC = CubicSpline(
    _POSITIONS,
    vec(
        [
            (0.051, -0.963, 0.253, 0.31, -0.948, 0.02),
            (0.129, -0.946, 0.291, 0.829, -0.551, 0.063),
            (0.286, -0.887, 0.372, 0.974, 0.147, 0.124),
            (0.461, -0.678, 0.564, 0.644, 0.749, 0.089),
            (0.606, -0.344, 0.715, 0.346, 0.921, -0.177),
            (0.643, 0.034, 0.765, 0.247, 0.851, -0.463),
            (0.581, 0.367, 0.729, 0.248, 0.704, -0.665),
            (0.491, 0.566, 0.66, 0.291, 0.473, -0.819),
        ]
    ),
    axis=0,
)


def canopy(t, u, k, eye, face, joint, upper, lower, first, second, gust=False):
    """Bring the palm up in an arc, then drift across the eyebrow."""
    fall = (
        14.55 < t < 16.18
        or 133.81 < t < 135.37
        or 172.83 < t < 174.43
        or (220.565 < t < 221.933 and k > 0)
        or (221.588 < t < 222.941 and k < 0)
    )
    drift = 0.0032 * sin(2.42 * t + 0.73) + 0.0023 * sin(3.47 * t - 0.307)
    wrist = eye + face @ vec([0.111 + drift, 0.062 + 0.67 * drift, (0.146 - 0.59 * drift) * k])
    # Pole is slightly ahead of the arm socket. Neither pointing to
    # camera nor straight out to the side gives a comfortable elbow.
    pole = face @ vec([0.097, 0.093, 0.965 * k])
    if gust:
        # Wind has already taken the hat when the fingers reach it.
        wrist = eye + face @ vec([0.089 + drift, 0.072 + 0.019 * sin((t - 80.83) * 5.0), 0.207])
        pole = face @ vec([0.746, -0.064, 0.54])
        fall = t > 81.064
    span = wrist - joint
    length = float(np.linalg.norm(span))
    normal = span / max(0.0001, length)
    lead = (length * length + first * first - second * second) / (2.0 * length)
    radius = sqrt(max(1.0e-6, first * first - lead * lead))
    folded = normal * lead + normalized(pole - normal * (pole @ normal)) * radius
    arc = vec(_ARC(u)).reshape(2, 3)
    if fall and not gust:
        arc += vec([[-0.168, -0.037, -0.079], [0.103, -0.187, -0.132]]) * (4.0 * u * (1.0 - u))
    arc[:, 2] *= k
    # Preserve the measured swing on entry and exit. Maintain a softly
    # extended elbow during the first third of the release.
    leave = smooth(0.0, 0.343, u)
    settle = smooth(0.343 if gust else 0.561, 1.0, u)
    rest = vec(_ARC(0.0)).reshape(2, 3)
    apex = vec(_ARC(1.0)).reshape(2, 3)
    rest[:, 2] *= k
    apex[:, 2] *= k
    a = normalized(
        arc[0] + (upper - rest[0]) * (1.0 - leave) + (normalized(folded) - apex[0]) * settle
    )
    b = normalized(
        arc[1] + (lower - rest[1]) * (1.0 - leave) + (normalized(span - folded) - apex[1]) * settle
    )
    elbow = joint + first * a
    wrist = elbow + second * b
    # A small wrist lag and a little give as the fingers level, with
    # the thumb facing the lower edge of the brow.
    relax = vec([0.013, -0.092, 0])
    align = face @ vec([0.13, 0.119, -k])
    if gust:
        align = face @ vec([-0.166, 0.977, -0.091])
    palm = normalized(b + relax * (1.0 - u) + (align - b) * (0.167 * u))
    outward = vec([-0.17, 0.04, float(k)])
    roll = smooth(0.124, 0.921, u)
    dorsal = outward * (1.0 - roll) + (face @ vec([-0.052, 1.0, 0.026 * k])) * roll
    if gust:
        dorsal = outward * (1.0 - roll) + (face @ vec([0.147, 0.041, 0.989])) * roll
    return elbow, wrist, palm, dorsal, elbow_axis(a, b, u)


def elbow_axis(a, b, u):
    # Carry the axis of the hinge up with the bent elbow. A fixed world
    # axis twists the sleeve as the bones approach the horizontal.
    axis = normalized(np.cross(a, b))
    spin = 0.923 * smooth(0.074, 0.608, u)
    return normalized(vec([0.0, 0.0, 1.0]) * (1.0 - spin) + axis * spin)
