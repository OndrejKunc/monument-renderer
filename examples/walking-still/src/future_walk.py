"""Rain commuters. Distance-driven two-link legs and counter-rotating shoulders.

A foot rolls around its sole while the body passes over a fixed pavement
coordinate. No time integration, so a temporal sample or camera cut can
be evaluated in any order. Matrix tables are shared by all three passes.
"""

from functools import lru_cache

import numpy as np
from monument.geometry import Shape, join
from monument.space import v
from numpy import cos, pi, sin

from future_works import Parts

PELVIS, CHEST, HEAD, UMBRELLA, HEM = range(5)
THIGH, SHIN, FOOT, UPPER, FOREARM, CASE = range(5, 11)
OTHER = 6
JOINTS = 17


def ramp(lo, hi, x):
    w = np.clip((x - lo) / (hi - lo), 0.0, 1.0)
    return w * w * (3.0 - 2.0 * w)


class Wardrobe(Parts):
    """Two influences per vertex, split by garment, not material."""

    part = "coat"
    side = 1

    def set(self, material, *meshes):
        shape = join(*meshes)
        y = shape.data[:, 1]
        k = OTHER if self.side < 0 else 0
        if self.part == "coat":
            lower = y < 0.915
            a = np.where(lower, HEM, PELVIS)
            b = np.where(lower, PELVIS, CHEST)
            w = np.where(lower, ramp(0.638, 0.915, y), ramp(0.948, 1.303, y))
        elif self.part == "head":
            a, b, w = CHEST, HEAD, ramp(1.429, 1.548, y)
        elif self.part == "leg":
            a, b, w = k + THIGH, k + SHIN, 1.0 - ramp(0.409, 0.531, y)
        elif self.part == "arm":
            a, b, w = k + UPPER, k + FOREARM, 1.0 - ramp(1.014, 1.169, y)
        else:
            a = {"shoe": k + FOOT, "pack": CHEST, "case": k + CASE, "canopy": UMBRELLA}[self.part]
            b, w = a, 0.0
        shape.data[:, 6] = a + 32 * b
        shape.data[:, 7] = w
        super().set(material, shape)


def xyz(x, y, z):
    return np.stack(np.broadcast_arrays(x, y, z), axis=-1)


def apply(m, p):
    return (m[:, :3, :3] @ np.asarray(p)[..., None])[..., 0] + m[:, :3, 3]


def unit(x):
    return x / np.linalg.norm(x, axis=1, keepdims=True)


def pivot(x, y, z, yaw=0.0, pitch=0.0, roll=0.0, center=(0.0, 0.0, 0.0)):
    """Performer-local T @ Y @ Z @ X around a bind-space centre."""
    a, b = cos(yaw), sin(yaw)
    c, d = cos(pitch), sin(pitch)
    e, f = cos(roll), sin(roll)
    out = np.zeros((len(x), 4, 4))
    out[:, :3, 0] = xyz(a * c, d, -b * c)
    out[:, :3, 1] = xyz(b * f - a * d * e, c * e, b * d * e + a * f)
    out[:, :3, 2] = xyz(a * d * f + b * e, -c * f, a * e - b * d * f)
    out[:, :3, 3] = xyz(x, y, z) - (out[:, :3, :3] @ xyz(*center)[..., None])[..., 0]
    out[:, 3, 3] = 1
    return out


def hinge(center, yaw, pitch, roll):
    x, y, z = center
    return pivot(x + np.zeros_like(pitch), y, z, yaw, pitch, roll, center)


def bone(top, bottom, y0, y1, side):
    along = (top - bottom) / (y0 - y1)
    up = unit(along)
    front = unit(xyz(up[:, 1], -up[:, 0], 0.0))
    out = np.zeros((len(top), 4, 4))
    out[:, :3, 0] = front
    out[:, :3, 1] = along
    out[:, :3, 2] = np.cross(front, up)
    out[:, :3, 3] = top - out[:, :3, :3] @ (0.0, y0, side * 0.096)
    out[:, 3, 3] = 1
    return out


def leg(hip, ankle, side):
    # Knee pole slightly out from sagittal, with the ankle on the ground.
    reach = ankle - hip
    d = np.linalg.norm(reach, axis=1)
    u = reach / d[:, None]
    pole = np.array([1.0, 0.0, side * 0.077])
    forward = unit(pole - u * (u @ pole)[:, None])
    a, b = 0.429, 0.378
    line = (a * a - b * b + d * d) / (2.0 * d)
    knee = hip + line[:, None] * u + np.sqrt(np.maximum(0.0, a * a - line**2))[:, None] * forward
    return bone(hip, knee, 0.896, 0.467, side), bone(knee, ankle, 0.467, 0.089, side)


class Crowd:
    def __init__(self, cast, epoch):
        self.epoch = epoch
        kind, _, _, _, z, _, height, speed = np.array(cast).T
        self.facing = np.where(z < 0.0, 1.0, -1.0)
        self.speed = speed / height
        self.walking = speed > 0.0
        self.hood = kind == 1
        self.coat = kind == 0
        self.bag = kind == 2
        i = np.arange(len(cast))
        self.seed = 2.0 * pi * np.mod(0.618033989 * i + 0.317, 1.0)
        self.cadence = np.clip(
            1.284 + 0.466 * self.speed + 0.107 * cos(4.683 * i + 1.512), 1.6, 2.067
        )
        # A hurried messenger quickens his cadence instead of lengthening
        # the stride past the reach of a straight leg.
        self.stride = np.where(
            self.walking, np.minimum(1.316, 2.0 * self.speed / self.cadence), 1.18
        )

    def advance(self, t):
        phase = self.seed
        elapsed = t - self.epoch
        # A little deceleration as a person checks the road, another
        # irregularity from walking against the wind. Both alter foot timing.
        distance = elapsed * self.speed + self.walking * (
            0.064 * (sin(1.36 * elapsed + phase) - sin(phase))
            + 0.019 * (sin(2.43 * elapsed + 2.0 * phase) - sin(2.0 * phase))
        )
        beat = distance / self.stride + phase / (2.0 * pi)
        return distance, beat

    def foot(self, side, x, beat):
        w = self.walking
        u = np.mod(beat + (0.5 if side < 0 else 0.0), 1.0)
        phase = self.seed
        # The next footprint is approached during the swing only. The stance
        # includes heel strike, full load and a final pivot about the toe.
        release = 0.598 + 0.012 * cos(phase)
        f = np.clip((u - release) / (1.0 - release), 0.0, 1.0)
        swing = f * f * (3.0 - 2.0 * f)
        toe = ramp(0.431, release, u) * (1.0 - ramp(release, 0.836, u))
        heel = 1.0 - ramp(0.0, 0.118, u) + ramp(0.829, 1.0, u)
        angle = w * ((0.198 + 0.024 * sin(phase)) * heel - (0.676 + 0.052 * cos(phase)) * toe)
        pivot_x = np.where(angle > 0.0, -0.064, 0.182)
        at = x + self.stride * (0.231 - u + swing)
        idle = side * 0.095 * sin(1.88 * phase)
        footfall = np.where(w, at, idle)
        lift = w * (0.078 + 0.012 * cos(phase)) * sin(pi * f) ** 2
        # A small arcing path brings the feet past one another. Each lateral
        # offset is picked by footprint index so it stays put through support.
        j = np.floor(beat + (0.5 if side < 0 else 0.0))
        lane = 0.009 * (
            sin(j * 1.72 + phase) * (1.0 - swing) + sin((j + 1.0) * 1.72 + phase) * swing
        )
        z = (
            side * np.where(w, 0.079 + 0.018 * sin(pi * f) ** 2, 0.108 + 0.014 * cos(phase))
            + lane * w
        )
        # Only the **sole** is attached to the pavement, not the ankle.
        return pivot(footfall + pivot_x, lift, z, pitch=angle, center=(pivot_x, 0.0, side * 0.096))

    def pose(self, t):
        seed = self.seed
        w = self.walking
        x, beat = self.advance(t)
        a = beat * 2.0 * pi
        tick = t - self.epoch
        breath = sin(tick * 2.013 + seed)
        footwave = w * cos(a - 0.09)
        sway = w * sin(a - 0.54)
        linger = 0.018 * sin(0.931 * tick + seed)
        yaw = -0.143 * footwave + (1.0 - w) * 0.054 * sin(seed)
        lean = -0.036 - 0.029 * self.hood + 0.014 * cos(seed * 2.0)
        roll = 0.04 * sway - 0.013 * breath
        # Pelvis moves toward the stance leg. Its vertical excursion is
        # limited by the actual ankle reach, particularly on long strides.
        z = 0.023 * sway + np.where(w, 0.0, linger)
        height = 0.867 - w * 0.021 * cos(2.0 * a - 0.89) + 0.003 * breath
        bank = np.zeros((len(x), JOINTS, 4, 4))
        anchors = {}
        for side, k in ((1, 0), (-1, OTHER)):
            foot = bank[:, FOOT + k] = self.foot(side, x, beat)
            ankle = apply(foot, (0.0, 0.089, side * 0.096))
            # Positive Y rotation maps +Z to +X.
            hip = xyz(
                x + side * 0.096 * sin(-yaw), -side * 0.096 * roll, z + side * 0.096 * cos(yaw)
            )
            dx, _, dz = (hip - ankle).T
            limit = ankle[:, 1] - hip[:, 1] + np.sqrt(np.maximum(0.001, 0.804**2 - dx**2 - dz**2))
            # A smooth minimum avoids a snap as the opposite leg takes load.
            height = 0.5 * (height + limit - np.sqrt((height - limit) ** 2 + 0.000055))
            anchors[k] = hip, ankle
        for side, k in ((1, 0), (-1, OTHER)):
            hip, ankle = anchors[k]
            hip[:, 1] += height
            bank[:, THIGH + k], bank[:, SHIN + k] = leg(hip, ankle, side)
        pelvis = bank[:, PELVIS] = pivot(x, height, z, -yaw, roll=roll, center=(0.0, 0.896, 0.0))
        # Wind catching the loose hem. Flare over the leading thigh.
        hem = pelvis.copy()
        hem[:, :3, 0] *= (1.0 + self.coat * (0.24 + 0.07 * w * cos(2.0 * a - 0.34)))[:, None]
        hem[:, :3, 3] += xyz(
            self.coat * (0.057 + 0.008 * sin(3.76 * tick + seed)), 0.0, -0.014 * sway
        )
        bank[:, HEM] = hem
        chest = bank[:, CHEST] = pivot(
            x,
            height + 0.003 * breath,
            z,
            yaw * 0.66,
            lean - 0.016 * w * cos(2.0 * a - 0.475),
            -0.042 * sway + 0.015 * cos(seed),
            center=(0.0, 0.896, 0.0),
        )
        # Stagger the attention cues. Some check a signal, others look up
        # from their footing or follow somebody crossing the street.
        glance = 0.5 + 0.5 * cos(0.94 * tick + seed * 3.0)
        focus = ramp(0.43, 0.998, glance)
        eye = self.facing * (0.084 + (0.262 + 0.185 * sin(seed)) * focus) + 0.17 * sin(seed * 2.7)
        pitch = -0.07 + 0.088 * cos(2.1 * seed) + focus * 0.113 + 0.018 * sin(3.2 * tick + seed)
        bank[:, HEAD] = chest @ hinge(
            (0.029, 1.49, 0.0), eye - yaw * 0.62, pitch, 0.024 * breath + 0.031 * sway
        )
        bank[:, UMBRELLA] = chest @ hinge(
            (0.156, 1.163, 0.191),
            -0.038 * sway,
            0.028 * breath + 0.021 * sin(a - 0.53) * w,
            -0.033 + 0.042 * sway,
        )
        for side, k in ((1.0, 0), (-1.0, OTHER)):
            loaded = (side < 0.0) & self.bag
            lift = side * w * cos(a - 0.22)
            arc = 0.269 + 0.055 * cos(seed) - 0.164 * loaded
            back = -0.047 - 0.038 * cos(seed * 1.4) - arc * lift + 0.022 * breath
            out = side * (0.037 + 0.035 * lift**2 + 0.023 * loaded)
            upper = chest @ hinge((0.017, 1.346, side * 0.194), 0.028 * lift, back, -out)
            flex = 0.115 + 0.071 * sin(2.37 * seed) - 0.061 * lift + 0.066 * loaded
            fore = upper @ hinge((-0.044, 1.086, side * 0.241), 0.0, flex, 0.011 * breath)
            bank[:, UPPER + k] = upper
            bank[:, FOREARM + k] = fore
            handle = (0.046, 0.769, side * 0.283)
            hand = apply(fore, handle)
            bank[:, CASE + k] = pivot(
                *hand.T, 0.026 * breath, 0.083 * lift + 0.026 * sin(seed), center=handle
            )
        return bank.astype("f")


def mount(s, cast, epoch, garments, coats, canopies):
    """One local matrix per joint and person, independent of the dolly."""
    crowd = Crowd(cast, epoch)
    # Use a cache local to the scene. The render loop may seek in either
    # direction while accumulating temporal samples.
    sample = lru_cache(1)(crowd.pose)
    from monument.space import S, T, Y

    for style in range(3):
        ids = [i for i, row in enumerate(cast) if row[0] == style]
        count = len(ids)
        if not count:
            continue
        palette = Shape([[0.0, 0.0, 0.0]], [[0, 0, 0]], [[0.0, 1.0, 0.0]])
        for j in range(JOINTS):
            for i in ids:
                s.add(palette, lambda c, j=j, i=i: sample(c.t)[i, j], parent=0)
        frames = v([T(*cast[i][2:5]) @ Y(cast[i][5]) @ S(cast[i][6]) for i in ids])
        colors = [cast[i][1] for i in ids]
        finish = {"coat": v([coats[c] for c in colors]), "cap": v([canopies[c] for c in colors])}
        finish["sleeve"] = finish["coat"].copy()
        finish["sleeve"][:, 7] = 352.0
        # Scene.finalize groups each unique shape, preserving first use order.
        # Each style owns a palette, then one row per garment finish.
        for j, (key, mesh) in enumerate(garments(style)):
            extra = np.tile([(JOINTS + j) * count, count, 0.0, 0.0], (count, 1))
            s.add(mesh, frames, finish.get(key, key), extra=extra)
