"""Walking Still • bind stations for the two adult actors, in local metres.

The wardrobe, inverse kinematics and skinning all consult this one survey.
+X faces upstage along the road, +Y up, +Z is the actor's right.
"""

from functools import lru_cache

import numpy as np


PELVIS, SPINE, CHEST, NECK, HEAD = range(5)
THIGH, SHIN, FOOT, TOE, COLLAR, ARM, FOREARM, PALM, FIRST, SECOND, THUMB = range(5, 16)
OTHER = 11
FINGERTIPS = 27  # Four individual PIP hinges for the camera-side hand.
OPPOSITION = 31
RIGHT, LEFT = 1, -1
COUNT = 32


def vec(p):
    return np.asarray(p, np.float32)


def normalized(p):
    return p / max(1e-8, float(np.linalg.norm(p)))


def along(y, z):
    """Orthonormal basis from a tangent and pole direction."""
    y = normalized(vec(y))
    x = normalized(np.cross(y, z))
    return np.column_stack((x, y, np.cross(x, y))).astype("f")


def side(a, k):
    return a * vec([1, 1, k])


def ramp(a, b, x):
    u = np.clip((x - a) / (b - a), 0, 1)
    return u * u * (3 - 2 * u)


@lru_cache(None)
class Form:
    def __init__(self, woman=False):
        self.woman = woman

        def choose(m, f):
            return vec(f if woman else m)

        self.scale = 1.047 if woman else 1.068
        self.hip = choose((0.007, 0.875, 0.091), (-0.004, 0.865, 0.092))
        self.waist = choose((0.006, 0.951, 0), (0.0, 0.955, 0))
        self.rib = choose((0.011, 1.117, 0), (0.0, 1.099, 0))
        self.throat = choose((-0.006, 1.351, 0), (-0.001, 1.319, 0))
        self.atlas = choose((0.018, 1.475, 0), (0.028, 1.444, 0))
        self.eye = choose((0.12182, 1.57371, 0.03292), (0.1202, 1.53321, 0.03283))
        self.knee = choose((-0.012, 0.458, 0.133), (-0.007, 0.45, 0.109))
        self.ankle = choose((-0.052, 0.075, 0.176), (-0.032, 0.072, 0.125))
        self.toe = choose((0.059, 0.019, 0.219), (0.073, 0.021, 0.151))
        self.foot_angle = 0.353 if not woman else 0.242
        self.shoulder = choose((-0.009, 1.31, 0.178), (-0.003, 1.283, 0.155))
        self.elbow = choose((-0.009, 1.074, 0.289), (-0.029, 1.06, 0.233))
        self.wrist = choose((0.061, 0.89, 0.371), (0.018, 0.883, 0.332))
        self.knuckle = choose((0.09, 0.806, 0.408), (0.052, 0.802, 0.373))
        self.fingers = choose((0.104, 0.761, 0.425), (0.065, 0.76, 0.398))
        # Local hand Y points towards the wrist, X towards the index MCP.
        self.hand = along(
            self.wrist - self.knuckle, choose((-0.24, 0.26, 0.95), (-0.26, 0.26, 0.91))
        )
        self.thumb = choose((0.099, 0.853, 0.372), (0.059, 0.846, 0.344))
        # Measure in the local palmar frame. The four proximal joints form
        # an arch and the little finger turns inwards more than the index.
        self.digits = choose(
            [
                (0.036, -0.14, -0.011),
                (0.014, -0.148, 0.0),
                (-0.006, -0.143, 0.0),
                (-0.028, -0.132, 0.001),
            ],
            [
                (0.027, -0.161, -0.003),
                (0.008, -0.169, 0.005),
                (-0.009, -0.159, 0.006),
                (-0.032, -0.147, 0.004),
            ],
        )
        self.pip = self.wrist + self.digits @ self.hand.T
        self.fold = self.wrist + self.hand @ choose(
            (0.046, -0.081, -0.037), (0.048, -0.101, -0.035)
        )
        self.separators = choose([0.02452, 0.00356, -0.01856], [0.01719, 0.00024, -0.02131])


def body_z(y, woman):
    """Inside edge of sleeve in spread bind pose, mirrored about the spine."""
    return np.interp(
        y,
        [0.63, 0.85, 1.0, 1.08, 1.18, 1.28, 1.35, 1.399],
        [0.24, 0.224, 0.158, 0.157, 0.150, 0.14, 0.16, 0.21]
        if woman
        else [0.261, 0.258, 0.21, 0.2, 0.179, 0.148, 0.166, 0.21],
    )


def skin(p, form, sleeve=None):
    """C¹ falloffs, then compress a vertex's four strongest influences in pack()."""
    x, y, z = p.T
    z = abs(z)
    a = form
    w = np.zeros((len(p), COUNT), np.float32)
    if sleeve is None:
        sleeve = ramp(-0.024, 0.031, z - body_z(y, a.woman)) * ramp(0.612, 0.65, y)
    dy = y - a.atlas[1]
    skull = ramp(-0.074, 0.039, dy + 0.51 * np.maximum(x - 0.037, 0))
    neck = ramp(-0.031, 0.102, y - a.throat[1]) * (1 - skull) * ramp(0.159, 0.066, z)
    w[:, HEAD] = skull
    w[:, NECK] = neck
    chest = ramp(-0.119, 0.092, y - a.rib[1])
    spine = ramp(-0.084, 0.13, y - a.waist[1])
    q = np.column_stack([x, y, z])
    d = (q - a.shoulder) @ normalized(a.elbow - a.shoulder)
    shoulder = ramp(-0.054, 0.067, d + 0.48 * (z - a.shoulder[2]))
    rotate = ramp(-0.062, 0.019, d) * ramp(0.065, 0.178, z) * ramp(1.158, 1.306, y)
    arm = np.maximum(shoulder * sleeve, rotate * ramp(0.125, 0.206, z))
    collar = np.maximum(0.0, np.maximum(rotate, sleeve) - arm) * (1 - skull - neck)
    elbow = ramp(-0.05, 0.049, (q - a.elbow) @ normalized(a.wrist - a.shoulder))
    wrist = ramp(-0.033, 0.036, (q - a.wrist) @ normalized(a.knuckle - a.elbow))
    in_hand = (q - a.knuckle) @ a.hand
    index = ramp(0.024, -0.024, in_hand[:, 1] - 0.29 * in_hand[:, 0] - 0.008)
    tips = ramp(0.014, -0.014, (q - a.fingers) @ a.hand[:, 1] - 0.33 * in_hand[:, 0])
    thumb = ramp(0.021, 0.048, in_hand[:, 0]) * ramp(-0.012, -0.029, in_hand[:, 2])
    thumb *= ramp(-0.057, -0.033, in_hand[:, 1])
    legs = ramp(0.064, -0.096, y - a.hip[1] + 0.23 * (0.105 - z)) * (1 - sleeve)
    knee = ramp(0.066, -0.053, y - a.knee[1] + 0.073 * x)
    ankle = ramp(0.044, -0.035, y - a.ankle[1] - 0.28 * (x - a.ankle[0]))
    toe = ramp(-0.014, 0.025, (q - a.toe) @ normalized((a.toe - a.ankle) * [1, 0, 1]))
    for k, j in [(1, 0), (-1, OTHER)]:
        m = p[:, 2] * k >= 0 if k == 1 else p[:, 2] < 0
        w[:, THIGH + j] = m * legs * (1 - knee)
        w[:, SHIN + j] = m * legs * knee * (1 - ankle)
        w[:, FOOT + j] = m * legs * knee * ankle * (1 - toe)
        w[:, TOE + j] = m * legs * knee * ankle * toe
        w[:, COLLAR + j] = m * collar
        w[:, ARM + j] = m * arm * (1 - elbow)
        w[:, FOREARM + j] = m * arm * elbow * (1 - wrist)
        palm = m * arm * elbow * wrist
        w[:, PALM + j] = palm * (1 - index) * (1 - thumb)
        w[:, FIRST + j] = palm * index * (1 - tips) * (1 - thumb)
        w[:, SECOND + j] = palm * index * tips * (1 - thumb)
        w[:, THUMB + j] = palm * thumb
    # Each fingertip inherits the position of its parent knuckle, then turns
    # independently. Use the same weights on the sparse fur and the skin.
    finger = (w[:, FIRST] + w[:, SECOND]) > 0.0
    local = (p[finger] - a.wrist) @ a.hand
    slot = (local[:, :1] < a.separators[None, :]).sum(1)
    depth = -local[:, 1]
    fold = -a.digits[slot, 1]
    weight = ramp(fold - 0.016, fold + 0.014, depth)
    distal = (w[finger, FIRST] + w[finger, SECOND]) * weight
    w[finger, FIRST] += w[finger, SECOND] - distal
    w[finger, SECOND] = 0.0
    w[np.flatnonzero(finger), FINGERTIPS + slot] = distal
    pinch = w[:, THUMB] > 0.0
    scale = ramp(0.069, 0.092, -(p[pinch] - a.wrist) @ a.hand[:, 1] - 0.02 * a.woman)
    w[pinch, OPPOSITION] = scale * w[pinch, THUMB]
    w[pinch, THUMB] *= 1.0 - scale
    root = np.clip(1.0 - w.sum(1), 0.0, 1.0)
    w[:, PELVIS] = root * (1 - spine)
    w[:, SPINE] = root * spine * (1 - chest)
    w[:, CHEST] = root * spine * chest
    return w


def pack(w):
    # 2 x 24 exact integer bits in float32. Each pair holds two 5-bit indices
    # and two 7-bit weights. Renormalise in the vertex pass after quantisation.
    ix = np.argsort(-w, axis=1)[:, :4]
    x = np.take_along_axis(w, ix, axis=1)
    value = np.rint(x * (127.0 / np.maximum(1e-8, x.sum(1, keepdims=True)))).astype("i")
    return (
        (ix[:, 0::2] << 19) | (ix[:, 1::2] << 14) | (value[:, 0::2] << 7) | value[:, 1::2]
    ).astype("f")
