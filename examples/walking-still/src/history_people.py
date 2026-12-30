"""Motion shared by the workshops, city gate and the snowy column."""

import numpy as np
from monument.space import I, unit

from history_motion import (
    COLLAR,
    JOINTS,
    OTHER,
    F,
    arm,
    clasp,
    grasp,
    hinge,
    length,
    mul,
    point,
    posture,
    rx,
    ry,
    side,
    stand,
    xyz,
)


def frame_y(axis, forward):
    """+Y follows the object and X is the projected forward direction."""
    y = unit(axis)
    z = unit(np.cross(forward, y))
    x = np.cross(y, z)
    return np.stack(np.broadcast_arrays(x, y, z), axis=-1)


def shoulder(m, k):
    return point(m[:, COLLAR + (0 if k == 1 else OTHER)], side(F.shoulder, k))


def unladen(m, k, wrist, pole, thumb, direction=None, weight=0.4):
    """Direct a gesture in chest space, keeping the wrist near the forearm.

    The fingertips continue from the elbow. The thumb picks the rotation
    of the palm, which can turn freely without rolling the upper sleeve.
    """
    from history_motion import CHEST

    chest = m[:, CHEST]
    r = chest[:, :3, :3]
    root = shoulder(m, k)
    target = point(chest, wrist)
    side0 = mul(r, pole)
    elbow = hinge(
        root, target, side0, 1.048 * length(F.elbow - F.shoulder), 1.048 * length(F.wrist - F.elbow)
    )
    line = unit(target - elbow)
    if direction is not None:
        line = unit(line * (1.0 - weight) + weight * mul(r, unit(direction)))
    hand = frame_y(-line, mul(r, thumb))
    arm(m, k, root, hand, target, side0, closed=False)


def loaded(m, k, at, axis, pole, *, bend=None, clearance=0.189):
    """Solve hand pronation about a handle without moving the handle.

    An unbent forearm places the elbow on a circle around the grip axis.
    Intersect that circle with the sphere of reach of the upper arm. The
    nearer of the two solutions follows the desired side of the sleeve.
    The usual shortened approach of a working arm allows some wrist flex.
    """
    top = shoulder(m, k)
    axis = unit(axis)
    c = clasp(k)
    e = -c @ grasp(k) + c[:, 1] * 1.048 * length(F.wrist - F.elbow)
    origin = at + axis * e[1]
    d = origin - top
    u0 = unit(d - axis * np.sum(d * axis, -1, keepdims=True))
    v0 = np.cross(u0, axis)
    r = np.hypot(e[0], e[2])
    reach = 1.048 * length(F.shoulder - F.elbow)
    q = (reach**2 - length(d) ** 2 - r**2) / np.maximum(0.0001, 2 * r * np.sum(d * u0, -1))
    # Keep a softly bent elbow just past the tangent of the two circles.
    q = np.clip(q, -0.998, 0.998)
    if bend is None:
        bend = np.sign(np.mean(np.sum(v0 * pole, -1))) or 1
    free = bend * np.sqrt(1.0 - q * q)
    offset = u0 * q[:, None] + v0 * free[:, None]
    x = offset * e[0] - np.cross(offset, axis) * e[2]
    hand = frame_y(axis, x) @ c
    elbow = origin + offset * r
    direction = unit(elbow - top) * (1.0 - clearance) + unit(pole) * clearance
    arm(m, k, top, hand, at, direction)


def standing(
    actor,
    t,
    *,
    pitch,
    turn,
    nod,
    glance,
    lean=0.0,
    shift=0.0,
    sway=0.0,
    height=0.857,
    rock=0.0,
    breath=0.0,
    feet=None,
):
    """Both feet are planted. Keep the centre of mass inside their span."""
    m = np.broadcast_to(I, (len(t), JOINTS, 4, 4)).copy()
    phase = t * 0.391 + actor.phase
    hip = xyz(shift, height + 0.0 * t, sway)
    twist = ry(0.19 * turn) @ rx(rock)
    stand(m, actor, t, 0.0, phase, hip, twist, feet)
    posture(m, actor, t, np.pi * phase, pitch, turn, lean, nod, glance, breath)
    return m
