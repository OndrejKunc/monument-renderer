"""Motion on the far side of the transfer plane.

A quiet extension through the hips, two independently trailing knees and
counter-rotation at the atlas. Each foot resumes the ground clock before
it lands. The shell still uses the measured terminal stance.
"""

from copy import copy
from functools import lru_cache
from math import sin

import numpy as np
from scipy.interpolate import PchipInterpolator
from monument.space import T, Z, X, v, mix, unit
from walker_form import (
    HEAD,
    NECK,
    THIGH,
    SHIN,
    FOOT,
    TOE,
    ARM,
    FOREARM,
    PALM,
    FIRST,
    SECOND,
    THUMB,
    OTHER,
    OPPOSITION,
    FINGERTIPS,
    side,
)
from walker_reach import elbow_axis
from walker_pose import pose, xyz, linked, place, window

# Height above the original trajectory and forward pitch. His first flight
# preserves eye contact. The second runs out into a long dive past the rings.
_ARC = (
    (157.37, 0.0, 0.0),
    (157.55, 0.026, -0.036),
    (158.31, 0.372, -0.057),
    (159.87, 0.629, 0.094),
    (161.53, 0.506, 0.063),
    (163.11, 0.378, 0.14),
    (165.43, 0.284, 0.053),
    (168.11, 0.306, 0.094),
    (170.31, 0.427, 0.13),
    (173.73, 0.591, 0.154),
    (175.91, 0.307, 0.054),
    (177.19, 0.0, 0.0),
    (181.43, 0.0, 0.0),
    (182.71, 0.411, 0.29),
    (184.23, 0.691, 0.943),
    (186.13, 0.461, 1.147),
    (188.58, 0.737, 0.934),
    (190.93, 0.494, 0.428),
    (192.84, 0.269, 0.121),
    (194.53, 0.0, 0.0),
)
_TRACK = PchipInterpolator([row[0] for row in _ARC], [row[1:] for row in _ARC])


@lru_cache(maxsize=32)
def altitude(t):
    if t < 157.37 or t > 194.53:
        return 0.0, 0.0
    h, theta = _TRACK(t)
    return float(h), float(theta)


def decelerate(x, half):
    if abs(x) >= half:
        return max(0.0, x)
    return (x + half) ** 2 / (4.0 * half)


def suspend(s, start, end, half):
    """Smoothed clamp of an even number of steps. Velocity never reverses."""
    if s < start - half or s > end + half:
        return s
    if s < 0.5 * (start + end):
        return s - decelerate(s - start, half)
    return end + decelerate(s - end, half)


def tracker(t, s):
    phase = suspend(s, 296.668, 332.668, 0.651)
    phase = suspend(phase, 341.933, 363.933, 0.894)
    return phase


@lru_cache(maxsize=16)
def voyager(t, s):
    h, tilt = altitude(t)
    hang = window(t, 157.41, 158.69, 175.93, 177.14)
    soar = window(t, 181.44, 183.17, 192.93, 194.34)
    air = hang + soar
    phase = tracker(t, s)
    if h <= 0.0 and phase == s:
        return pose(t, s)
    base = pose(t, phase)
    actor = copy(base)
    a = actor.form
    b = actor.bones = actor.bones.copy()
    sc = a.scale
    look = window(t, 157.71, 159.42, 161.78, 163.17)
    lift = air * (0.059 + 0.126 * sin(0.79 * (t - 158.31)))
    cruise = window(t, 183.11, 185.19, 189.349, 191.78)

    def blended(start, target, amount, length):
        return unit(mix(unit(start), unit(v(target)), amount)) * length

    # Release the ankle last, transferring its existing toe bend to a
    # pointed foot. The two sides occupy different planes even in profile.
    for k, j in ((1, 0), (-1, OTHER)):
        hip, knee, ankle, toe = (side(p, k) for p in (a.hip, a.knee, a.ankle, a.toe))
        top = xyz(b[THIGH + j], hip)
        q0 = xyz(b[SHIN + j], knee)
        p0 = xyz(b[FOOT + j], ankle)
        sweep = sin(1.364 * (t - 157.44) + k * 1.77)
        separation = (0.18 + 0.069 * sweep) * k
        reach = blended(
            q0 - top,
            [0.075 - separation + 0.038 * sweep, -1.0, k * (0.091 + 0.014 * sweep)],
            air,
            sc * np.linalg.norm(knee - hip),
        )
        lower = blended(
            p0 - q0,
            [-0.335 + 0.111 * sweep - 0.076 * k, -1.0, k * 0.072],
            air,
            sc * np.linalg.norm(ankle - knee),
        )
        q = top + reach
        b[THIGH + j], b[SHIN + j] = linked(
            hip, knee, ankle, top, q, q + lower, v([0.0, 0.0, 1.0]), sc
        )
        relax = air * (-0.659 + 0.101 * sweep - 0.391 * cruise)
        m = T(q + lower) @ Z(relax) @ T(-p0)
        b[FOOT + j] = m @ b[FOOT + j]
        b[TOE + j] = m @ b[TOE + j]

        # Leave one hand free for the recurring gesture at the star.
        amount = air * (1.0 - actor.shade) ** 2 if k > 0 else air
        if amount <= 0.0:
            continue
        shoulder, elbow, wrist = (side(pt, k) for pt in (a.shoulder, a.elbow, a.wrist))
        root = xyz(b[ARM + j], shoulder)
        elbow0 = xyz(b[FOREARM + j], elbow)
        wrist0 = xyz(b[PALM + j], wrist)
        fan = 0.31 + 0.23 * look + 0.31 * cruise + 0.16 * sin(0.873 * t + 0.61 * k)
        upper = blended(
            elbow0 - root,
            [-0.163 + lift, -1.0, k * fan],
            amount,
            sc * np.linalg.norm(shoulder - elbow),
        )
        fore = blended(
            wrist0 - elbow0,
            [0.064 + lift, -1.0, k * (fan + 0.112)],
            amount,
            sc * np.linalg.norm(elbow - wrist),
        )
        mid = root + upper
        new = mid + fore
        # Sliding between the flying and raised arms must keep the same
        # elbow hinge even when the effective weight is close to zero.
        hinge = (
            elbow_axis(upper, fore, actor.shade) if k > 0 and actor.shade else v([0.0, 0.0, 1.0])
        )
        b[ARM + j], b[FOREARM + j] = linked(shoulder, elbow, wrist, root, mid, new, hinge, sc)
        ref = b[PALM + j, :3, :3]
        # Rotate the whole hand about the wrist. Its small knuckles keep
        # their local flex and do not have to be re-solved in camera space.
        direction = unit(ref @ (side(a.knuckle, k) - wrist))
        # Carry the small relaxed wrist deflection relative to the old
        # forearm. Blending absolute directions gives a second unwanted
        # hinge halfway between the flying and the upright pose.
        tangent = unit(unit(fore) + (direction - unit(wrist0 - elbow0)) * (1.0 - 0.55 * amount))
        r = np.cross(direction, tangent)
        cross = np.array([[0, -r[2], r[1]], [r[2], 0, -r[0]], [-r[1], r[0], 0]], "f")
        align = np.eye(3) + cross + cross @ cross / max(0.01, 1.0 + direction @ tangent)
        move = place(wrist0, new, align)
        fingers = [PALM + j, FIRST + j, SECOND + j, THUMB + j]
        if k > 0:
            fingers.extend(range(FINGERTIPS, OPPOSITION + 1))
        b[fingers] = move @ b[fingers]
        if k > 0:
            actor.hand = xyz(move, actor.hand)
        else:
            actor.other_hand = xyz(move, actor.other_hand)

    pivot = actor.hip
    bank = air * 0.029 * sin(1.73 * t) + cruise * 0.141 * sin(1.041 * t)
    m = T(pivot + v([0.0, h, 0.0])) @ Z(-tilt) @ X(bank) @ T(-pivot)
    neck = xyz(b[NECK], a.throat)
    correction = T(neck) @ Z(tilt * 0.73) @ T(-neck)
    b[NECK] = correction @ b[NECK]
    b[HEAD] = correction @ b[HEAD]
    actor.bones = b = m @ b
    actor.hip = xyz(m, pivot)
    actor.head = xyz(b[HEAD], a.eye * v([1.0, 1.0, 0.0]))
    actor.look = unit(b[HEAD, :3, 0])
    actor.hand = xyz(m, actor.hand)
    actor.other_hand = xyz(m, actor.other_hand)
    # This is a shallow copy of a cached walking pose. A new dictionary
    # keeps the grip and its transform coherent without touching that pose.
    actor.palms = {}
    for k, j in ((1, 0), (-1, OTHER)):
        palm = b[PALM + j]
        _, axes, curl, opposition = base.palms[k]
        carried = (palm[:3, :3] / sc) @ (base.bones[PALM + j, :3, :3].T / sc)
        actor.palms[k] = (xyz(palm, side(a.wrist, k)), carried @ axes, curl, opposition)
    actor.wrist, actor.palm = actor.palms[1][:2]
    actor.foot = xyz(b[FOOT], a.toe)
    actor.left_foot = xyz(b[FOOT + OTHER], side(a.toe, -1))
    heel = a.ankle - v([0.03, a.ankle[1] - 0.001, 0.007])
    actor.heel = xyz(b[FOOT], heel)
    actor.left_heel = xyz(b[FOOT + OTHER], side(heel, -1))
    return actor
