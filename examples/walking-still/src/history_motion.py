"""An articulated company under load.

All stations and joint numbers use the same metre survey as the traveller.
Each pair of legs takes its phase from ground distance. Above the waist two
linked solves meet actual grips on a rope, spear or shield. The little matrix
palettes are sampled in batches, then interpolated at exposure time.
"""

from dataclasses import dataclass
from math import pi

import numpy as np
from monument.geometry import Shape, mat
from monument.space import I, unit, v

from walker_form import (
    ARM,
    CHEST,
    COLLAR,
    FIRST,
    FOOT,
    FOREARM,
    HEAD,
    NECK,
    OTHER,
    PALM,
    PELVIS,
    SECOND,
    SHIN,
    SPINE,
    THIGH,
    THUMB,
    TOE,
    Form,
    ramp,
    side,
)

# A closed hand is shaped in bind space. Reuse its spare digit slots for the
# weapon, the hem of the kilt and the free end of a head-cloth or scarf.
WEAPON = FIRST
FRONT = SECOND
BACK = THUMB
SCARF = SECOND + OTHER
PENNANT = THUMB + OTHER
TASSEL = PENNANT + 1
JOINTS = TASSEL + 1
F = Form(False)
HZ = 36
MATERIAL = 246
INDEX = 249
TRACK = -4.57
PLANE = -0.008
ROPE = 0.267
GRIP_HEIGHT = 0.91


@dataclass(frozen=True)
class Performer:
    role: str
    seed: int
    scale: float = 1.0
    phase: float = 0.0
    x: float = 0.0
    attitude: int = 0
    front_grip: tuple[float, float] = (0.371, -1.277)


def slide(t):
    """Metres the runners have travelled. Pull, coast, pull again."""
    return 0.734 * t + 0.019 * np.sin(10.646 * t - 0.73) + 0.007 * np.sin(5.323 * t)


def advance(t):
    return 0.556 * (t - 4.46)


def xyz(x, y, z):
    return np.stack(np.broadcast_arrays(x, y, z), axis=-1).astype("f")


def rotate(axis, t):
    c = np.cos(t)
    s = np.sin(t)
    out = np.empty(np.shape(c) + (3, 3), "f")
    i = (axis + 1) % 3
    j = (axis + 2) % 3
    out[..., axis, :] = out[..., :, axis] = 0.0
    out[..., axis, axis] = 1.0
    out[..., i, i] = out[..., j, j] = c
    out[..., i, j] = -s
    out[..., j, i] = s
    return out


def rx(t):
    return rotate(0, t)


def ry(t):
    return rotate(1, t)


def rz(t):
    return rotate(2, t)


def mul(m, p):
    return np.einsum("...ij,...j->...i", m, p)


def point(m, p):
    return mul(m[..., :3, :3], p) + m[..., :3, 3]


def place(old, new, r):
    n = np.broadcast_shapes(np.shape(new)[:-1], np.shape(r)[:-2])
    out = np.broadcast_to(I, n + (4, 4)).copy()
    out[..., :3, :3] = r
    out[..., :3, 3] = new - mul(r, old)
    return out


def length(x):
    return np.linalg.norm(x, axis=-1)


def segment(a, b, p, q, reference=None):
    """Shortest rotation onto the new axis, length correction along it only."""
    u = unit(b - a)
    if reference is not None:
        u = mul(reference, u)
    w = unit(q - p)
    k = np.cross(u, w)
    z = np.zeros_like(k[..., 0])
    skew = np.stack(
        (
            xyz(z, -k[..., 2], k[..., 1]),
            xyz(k[..., 2], z, -k[..., 0]),
            xyz(-k[..., 1], k[..., 0], z),
        ),
        axis=-2,
    )
    r = (
        np.eye(3, dtype="f")
        + skew
        + (skew @ skew) / np.maximum(0.00001, 1.0 + np.sum(u * w, -1))[..., None, None]
    )
    d = (length(q - p) / length(b - a) - 1.0)[..., None, None]
    basis = r + d * w[..., :, None] * u[..., None, :]
    return place(a, p, basis @ reference if reference is not None else basis)


def hinge(root, target, preferred, a, b):
    # The nearest elbow on the intersection circle of the upper and lower
    # limbs. A slight stretch beyond full reach keeps loaded fingers sealed.
    d = target - root
    axis = unit(d)
    l = length(d)
    along = (l * l + a * a - b * b) / np.maximum(0.01, 2.0 * l)
    pole = unit(preferred - axis * np.sum(axis * preferred, axis=-1, keepdims=True))
    rise = np.sqrt(np.maximum(0.00001, a * a - along * along))
    return root + along[..., None] * axis + rise[..., None] * pole


def foot(t, actor, distance, k, phase):
    soldier = actor.role in ("guard", "march", "stone", "rub", "lift", "watch", "column", "deck")
    boot = 0.013 if soldier else 0.0
    if actor.role in ("haul", "march", "ramp", "column"):
        step_length = {"haul": 0.433, "march": 0.336, "ramp": 0.398, "column": 0.411}[actor.role]
        h = (phase + (1.0 - k) * 0.5) % 2.0
        release = 1.167 if actor.role == "haul" else 1.113
        swing = ramp(release, 2.0, h)
        rise = np.sin(pi * swing)
        x = (0.5 * release - h + 2.0 * swing) * step_length / actor.scale
        z = k * (0.104 + 0.019 * rise)
        heel = 0.106 * (1.0 - ramp(0.0, 0.137, h)) + 0.106 * ramp(1.81, 2.0, h)
        toe = 0.478 * ramp(release - 0.203, release + 0.09, h) * (1.0 - ramp(1.27, 1.732, h))
        pitch = heel - toe
        lift = (0.074 if soldier else 0.088) * rise
        # The toe stays down through push-off. Roll the heel down in the
        # first part of the transfer rather than sliding the entire sole.
        pivot = np.where(pitch > 0.0, -0.041, 0.121)
        extension = toe * (1.0 - ramp(release, release + 0.246, h))
        yaw = k * (0.089 + 0.056 * np.sin(3.64 + actor.seed))
    else:
        spacing = 0.138 + 0.024 * np.sin(1.77 * actor.seed)
        stagger = 0.11 * np.sin(4.27 * actor.seed) + (0.07 if actor.attitude == 3 else 0.0)
        if actor.role in ("stone", "rub"):
            spacing, stagger = 0.164, -0.133
        elif actor.role == "lift":
            spacing, stagger = 0.111, 0.108
        x = np.zeros_like(t) + k * stagger
        z = k * spacing
        pitch, lift, pivot, extension = 0.0, 0.0, 0.0, 0.0
        yaw = k * (0.17 + 0.083 * np.sin(1.717 * actor.seed))
    c, s = np.cos(pitch), np.sin(pitch)
    delta = mul(ry(-yaw), xyz((1.0 - c) * pivot - s * 0.074, 0.0, 0.0))
    p = xyz(x, 0.074 * c - s * pivot + lift + boot, z) + delta
    roll = ry(-yaw) @ rz(pitch)
    ankle = place(side(F.ankle, k), p, roll @ ry(k * F.foot_angle))
    ball = side(F.toe, k)
    toe = place(ball, point(ankle, ball), roll @ rz(extension) @ ry(k * F.foot_angle))
    return ankle, toe


def grasp(k):
    """Centre of the cylinder in unscaled hand space.

    The main character's measured grip is in world metres. Members of the
    crowd are rescaled after posing so theirs must be in bind metres.
    """
    return v([0.0, -0.0898, -0.03447 * k]) / F.scale


def clasp(k):
    """From the palm to the object's basis with +Y along the haft."""
    return rx(0.03791 * k) @ rz(pi * 0.5 + 0.09032)


def arm(m, k, shoulder, hand, grip, pole, closed=True):
    j = 0 if k == 1 else OTHER
    offset = grasp(k) if closed else v([0.0, 0.0, 0.0])
    wrist = grip - mul(hand, offset)
    reach = 1.048
    elbow = hinge(
        shoulder,
        wrist,
        pole,
        reach * length(F.elbow - F.shoulder),
        reach * length(F.wrist - F.elbow),
    )
    bind = F.hand if k == 1 else np.diag([1.0, 1.0, -1.0]) @ F.hand @ np.diag([1.0, 1.0, -1.0])
    palm = hand @ bind.T
    # Keep the deltoid aligned to its own shoulder girdle and preserve
    # forearm pronation as the thumb closes across the loaded handle.
    m[:, ARM + j] = segment(
        side(F.shoulder, k), side(F.elbow, k), shoulder, elbow, m[:, COLLAR + j, :3, :3]
    )
    m[:, FOREARM + j] = segment(side(F.elbow, k), side(F.wrist, k), elbow, wrist, palm)
    m[:, PALM + j] = place(side(F.wrist, k), wrist, palm)


def cadence(t):
    lift = ramp(0.74, 1.336, t) * (1.0 - ramp(1.587, 2.067, t))
    drive = ramp(1.402, 1.984, t) * (1.0 - ramp(2.013, 2.742, t))
    return lift, drive


def hauling_arms(m, k, shoulder, actor, t, beat):
    """A common taut cable runs to the right of each man's hip."""
    jitter = np.sin(actor.seed * 2.841)
    if actor.attitude == 1 and k == 1:
        # The lead man marks one downbeat for the second file. His left
        # hand stays on the hauling line as the other gives the signal.
        lift, drive = cadence(t)
        swing = np.sin(beat - 0.35)
        grip = shoulder + xyz(
            0.196 - 0.249 * lift + 0.192 * drive + 0.026 * swing,
            -0.163 + 0.641 * lift + 0.145 * drive + 0.036 * np.sin(2.0 * beat),
            0.179 - 0.044 * lift - 0.077 * drive + 0.036 * swing,
        )
        hand = rx(0.071 * swing) @ rz(1.901 + 1.031 * lift - 0.318 * drive)
        arm(m, k, shoulder, hand, grip, v([-0.673, -0.391, 0.441]))
        return
    x = (-0.059 + 0.063 * jitter) if k == 1 else actor.front_grip[0]
    grip = v([x * actor.scale, GRIP_HEIGHT, ROPE]) / actor.scale
    roll = (0.471 + 0.217 * jitter if k == 1 else actor.front_grip[1]) + 0.089 * np.sin(beat + 0.1)
    hand = rx(roll) @ rz(-pi * 0.5) @ clasp(k)
    aim = grip + mul(hand, v([0.0, 0.301, 0.03447 * k]))
    flex = v([-0.067, -0.027, 0.069]) if k == 1 else v([0.019, -0.063, -0.036])
    arm(m, k, shoulder, hand, grip, aim - shoulder + flex)


def acknowledgement(actor, t):
    lag = 0.193 * np.clip(actor.x, -1.7, 7.26) + 0.093 * np.sin(actor.seed)
    return ramp(0.331, 1.31, t - lag)


def tip_height(actor):
    if actor.attitude == 3:
        return 3.819 + 0.137 * np.cos(actor.seed)
    return 2.337 + 0.109 * np.sin(actor.seed * 2.997)


def military_arms(m, k, shoulder, actor, t, beat):
    j = 0 if k == 1 else OTHER
    seed = actor.seed
    step = actor.role == "march"
    energy = np.sin(beat)
    drift = np.sin(1.83 * t + seed)
    salute = acknowledgement(actor, t) if not step else 0.0
    if k == 1:
        # The wrist turns around the spear. The butt stays still throughout a
        # sentry's acknowledgement. In motion it rises clear of the stair.
        inclination = 0.028 * np.cos(seed * 1.63) - 0.031 + 0.016 * drift + 0.047 * salute
        if step:
            inclination += 0.042 * energy - 0.074
        if actor.attitude == 3:
            inclination = 0.023 * energy + 0.021 * drift
        tilt = rz(inclination) @ rx(0.017 * np.sin(seed + 0.793 * t) - 0.021)
        pos = xyz(
            (0.218 if step else 0.329) + 0.025 * np.sin(seed),
            0.122 + 0.036 * energy if step else 0.001,
            0.302,
        )
        h = (
            (0.999 if step else 1.194)
            + 0.049 * np.cos(seed * 1.89)
            + 0.063 * salute
            + 0.021 * drift
        )
        grip = pos + tilt[:, :, 1] * h[:, None]
        hand = tilt @ ry((0.167 if step else 0.33) + 0.071 * drift) @ clasp(k)
        m[:, WEAPON + j] = place(v([0.0, 0.0, 0.0]), pos, tilt)
        tie = v([0.0, tip_height(actor), 0.0])
        gust = rx(0.137 * np.sin(1.723 * t + seed)) @ rz(
            0.194 * np.sin(4.49 * t + seed) + 0.149 * energy
        )
        m[:, TASSEL] = place(tie, point(m[:, WEAPON], tie), tilt @ gust)
    else:
        roll = 0.074 * np.sin(seed + 0.91 * t)
        tip = -0.137 + 0.217 * salute if not step else -0.167 + 0.086 * energy
        tilt = ry(-0.043 + 0.119 * drift) @ rz(tip) @ rx(roll)
        level = (
            (1.093 if step else 1.137 + 0.072 * salute)
            + 0.041 * np.cos(1.351 * seed)
            + 0.027 * drift
        )
        if step:
            level += 0.028 * energy
        grip = xyz(0.391 + 0.032 * drift, level, -0.254 - 0.027 * energy)
        hand = tilt @ ry(0.0 if step else -0.33) @ clasp(k)
        tilt = tilt @ ry((0.221 if step else 0.457) + 0.139 * np.sin(1.91 * seed) + 0.121 * drift)
        if actor.attitude == 2:
            grip = xyz(0.26 + 0.032 * drift, 1.04 + 0.067 * salute + 0.024 * drift, -0.277)
            tilt = rz(-0.427 + 0.061 * drift) @ rx(0.127 + 0.013 * energy)
            hand = tilt @ ry(-0.214) @ clasp(k)
        m[:, WEAPON + j] = place(v([0.0, 0.0, 0.0]), grip, tilt)
    wrist = grip - mul(hand, grasp(k))
    wished = wrist + hand[:, :, 1] * 0.221
    pole = wished - shoulder + v([-0.086, -0.041, k * 0.037])
    arm(m, k, shoulder, hand, grip, pole)


def labour_arms(m, k, shoulder, actor, t, beat):
    # A worker on a break rests a hand on his belt or lets it fall loosely
    # at his side. Active gestures use the same hinge chain as the pullers.
    wave = np.sin(2.17 * t + actor.seed)
    if actor.attitude in (1, 3) and k == 1:
        target = xyz(0.153, 0.981 + 0.037 * wave, 0.189)
        hand = rz(0.726 + 0.072 * wave) @ ry(0.413)
        pole = v([-0.78, 0.013, 0.93])
    elif actor.attitude == 2 and k == -1:
        target = xyz(0.293 + 0.044 * wave, 1.254 + 0.106 * wave, -0.119)
        hand = rz(1.563 + 0.135 * wave) @ ry(0.491)
        pole = v([-0.319, -0.93, -0.271])
    else:
        target = shoulder + xyz(0.096 + 0.037 * wave, -0.482, 0.059 * k)
        hand = rz(0.362 + 0.11 * wave) @ ry(0.211 * k)
        pole = v([-0.917, -0.172, k * 0.349])
    arm(m, k, shoulder, hand, target, pole, False)


def stand(m, actor, t, distance, phase, hip, twist, feet=None):
    """Support the pelvis between the two soles. Never stretch a leg."""
    seed = actor.seed
    beat = pi * phase
    for k, j in ((1, 0), (-1, OTHER)):
        f, b = foot(t, actor, distance, k, phase) if feet is None else feet(k)
        m[:, FOOT + j] = f
        m[:, TOE + j] = b
        ankle = point(f, side(F.ankle, k))
        base = mul(twist, v([0.0, 0.0, F.hip[2] * k]))
        rem = hip + base - ankle
        reach = length(F.knee - F.hip) + length(F.ankle - F.knee) - 0.0047
        high = (
            ankle[:, 1]
            - base[:, 1]
            + np.sqrt(np.maximum(0.01, reach * reach - rem[:, 0] ** 2 - rem[:, 2] ** 2))
        )
        hip[:, 1] = np.minimum(hip[:, 1], high)
    pelvis = place(F.hip * v([1.0, 1.0, 0.0]), hip, twist)
    m[:, PELVIS] = pelvis
    for k, j in ((1, 0), (-1, OTHER)):
        root = point(pelvis, side(F.hip, k))
        ankle = point(m[:, FOOT + j], side(F.ankle, k))
        knee = hinge(
            root, ankle, v([1.0, 0.0, k * 0.133]), length(F.knee - F.hip), length(F.ankle - F.knee)
        )
        m[:, THIGH + j] = segment(side(F.hip, k), side(F.knee, k), root, knee)
        m[:, SHIN + j] = segment(side(F.knee, k), side(F.ankle, k), knee, ankle)

    # The middle of the skirt follows the foremost thigh over the stride,
    # including a small outward impulse when the advancing knee hits the fold.
    front = m[:, THIGH]
    other = m[:, THIGH + OTHER]
    hit = point(front, v([0.17, 0.54, 0.0]))[:, 0] - point(other, v([0.17, 0.54, 0.0]))[:, 0]
    for joint, sg in ((FRONT, 1.0), (BACK, -1.0)):
        f = ramp(-0.117, 0.117, sg * hit)
        m[:, joint] = other + (front - other) * f[:, None, None]
        m[:, joint] = 0.819 * m[:, joint] + 0.181 * pelvis
        m[:, joint, 1, 3] -= 0.037 * (sg > 0) + 0.013
        m[:, joint, 0, 3] += 0.046 * sg + 0.014 * np.sin(beat + seed + sg)


def posture(m, actor, t, beat, pitch, turn, lean, nod, glance, breath=0.0, pull=False):
    """Layer breathing, carriage and gaze before the two hands meet a prop."""
    seed = actor.seed
    pelvis = m[:, PELVIS]
    spine = ry(turn * 0.59) @ rz(pitch * 0.56) @ rx(lean * 0.53)
    trunk = ry(turn) @ rz(pitch) @ rx(lean)
    m[:, SPINE] = place(F.waist, point(pelvis, F.waist), spine)
    m[:, CHEST] = place(F.rib, point(m[:, SPINE], F.rib) + xyz(0.0, breath, 0.0), trunk)
    m[:, NECK] = place(
        F.throat, point(m[:, CHEST], F.throat), trunk @ ry(0.4 * glance) @ rz(0.49 * nod)
    )
    head = trunk @ ry(glance) @ rz(nod) @ rx(0.042 * np.sin(1.89 * t + seed))
    m[:, HEAD] = place(F.atlas, point(m[:, NECK], F.atlas), head)
    flutter = 0.136 * np.sin(4.817 * t + seed) + 0.077 * np.sin(8.23 * t + seed)
    m[:, SCARF] = place(
        F.atlas, point(m[:, HEAD], F.atlas), head @ ry(flutter) @ rz(0.073 * np.sin(beat))
    )
    for k, j in ((1, 0), (-1, OTHER)):
        roll = -0.097 * k if pull else -0.036 * k
        collar = trunk @ ry(k * (0.186 if pull else 0.111)) @ rx(roll)
        pivot = v([0.0, 1.321, 0.037 * k])
        m[:, COLLAR + j] = place(pivot, point(m[:, CHEST], pivot), collar)
    cap = v([0.061, 1.817, 0.0])
    m[:, PENNANT] = place(cap, point(m[:, HEAD], cap), head @ rx(0.44 * flutter) @ rz(flutter))


def pose(actor, t):
    """Sample all joints of one performer at a vector of local times."""
    t = np.asarray(t, dtype="f")
    m = np.broadcast_to(I, (len(t), JOINTS, 4, 4)).copy()
    seed = actor.seed
    pull = actor.role in ("haul", "ramp")
    soldier = actor.role in ("guard", "march")
    marching = actor.role == "march"
    moving = pull or marching
    if actor.role == "haul":
        distance = slide(t)
        phase = distance / 0.433 + actor.phase
    elif actor.role == "ramp":
        distance = 0.67 * t
        phase = distance / 0.398 + actor.phase
    elif marching:
        distance = advance(t)
        phase = distance / 0.336 + actor.phase
    else:
        distance = t * 0.0
        phase = t * 0.477 + actor.phase
    beat = pi * phase
    weight = np.sin(beat - 0.171)
    sway = (0.028 if moving else 0.017) * weight
    rock = 0.013 * np.cos(beat + 0.164)
    pulse = np.sin(1.614 * t + seed) + 0.31 * np.sin(3.97 * t + seed * 3.14)
    accent = np.sin(2.0 * beat + 0.51)
    breath = 0.009 * pulse
    strain = np.sin(9.742 * seed)
    twist = ry((0.097 if moving else 0.031) * np.cos(beat)) @ rx(rock)
    hip = xyz(
        0.018 if pull else 0.0,
        (0.802 if pull else 0.867) - (0.018 if moving else 0.002) * np.cos(2.0 * beat),
        sway,
    )
    stand(m, actor, t, distance, phase, hip, twist)
    look = ramp(1.47, -0.74, actor.x - 1.264 * t + 0.27 * strain)
    if pull:
        pitch = -0.661 - 0.146 * strain - 0.073 * accent - 0.042 * pulse
        turn = -0.426 + 0.079 * np.cos(beat) - 0.089 * np.cos(seed)
        lean = 0.063 + 0.021 * np.cos(beat + seed)
        nod = (
            0.291 + 0.146 * np.sin(1.577 * t + seed) + 0.041 * accent + 0.113 * np.cos(seed * 1.451)
        )
        glance = 0.341 + 0.191 * np.cos(t * 2.437 + seed)
        if actor.attitude == 1:
            lift, drive = cadence(t)
            pitch += 0.204 * lift - 0.086 * drive
            turn -= 0.169 * lift
            glance -= 0.62 * lift - 0.141 * drive
            nod += 0.078 * lift
    elif soldier:
        pitch = -0.057 + 0.016 * accent + 0.013 * pulse
        turn = (0.094 if marching else 0.037) * np.sin(beat + 1.031)
        lean = 0.016 * weight
        nod = -0.043 + 0.034 * accent + 0.032 * pulse - (0.126 * look if not marching else 0.0)
        glance = (0.324 if not marching else 0.118) * (2.0 * look - 1.0) + 0.097 * pulse
        if not marching:
            answer = np.sin(pi * acknowledgement(actor, t))
            nod -= 0.194 * answer
            pitch -= 0.053 * answer
    else:
        pitch = -0.123 + 0.047 * pulse - 0.057 * strain
        turn = 0.149 * np.sin(1.264 * t + seed)
        lean = 0.037 * weight
        nod = 0.07 + 0.179 * np.sin(1.19 * t + seed)
        glance = 0.4 * np.cos(1.343 * t + seed)
    posture(m, actor, t, beat, pitch, turn, lean, nod, glance, breath, pull)
    for k, j in ((1, 0), (-1, OTHER)):
        shoulder = point(m[:, COLLAR + j], side(F.shoulder, k))
        if pull:
            hauling_arms(m, k, shoulder, actor, t, beat)
        elif soldier:
            military_arms(m, k, shoulder, actor, t, beat)
        else:
            labour_arms(m, k, shoulder, actor, t, beat)
    return m


class Company:
    """Attach the same skinned bodies to any number of moving parents.

    The first few rows each have their own palette. Rear ranks can share a
    movement while retaining their wardrobe, height, face and stage position.
    """

    def __init__(self, court=False, *, stage=None, animate=pose, ground=200, rate=HZ):
        self.court = court
        self.stage = stage
        self.animate = animate
        self.ground = ground
        self.rate = rate
        self.members = {}
        self.near = []

    def add(self, s, actor, transform, pieces, contact=False):
        idx = self.members.setdefault(actor, len(self.members))
        if contact:
            if idx in self.near:
                raise ValueError("A shared movement cannot determine an individual footprint")
            self.near.append(idx)
        for mesh, material in pieces:
            s.add(mesh, transform, material, extra=(idx, actor.seed, actor.phase, 0.0))

    def bind(self, s):
        from score import BY_NAME

        name = self.stage or ("silk" if self.court else "nile")
        start = BY_NAME[name].time
        hz = self.rate
        t = np.arange(-round(1.22 * hz), int(6.43 * hz)) / hz
        samples = np.stack([self.animate(person, t) for person in self.members], axis=1)
        samples = samples.reshape(len(t), -1, 4, 4).transpose(0, 1, 3, 2).copy()
        count = JOINTS * len(self.members)
        marker = Shape([[0.0, 0.0, 0.0]], [[0, 0, 0]], [[0.0, 1.0, 0.0]])
        s.add(marker, np.broadcast_to(I, (count, 4, 4)), mat("000000", kind=INDEX), parent=0)
        code = 0.0 if self.stage else (-82.0 if self.court else -81.0)
        # Publish heel and ball positions from the actual pose, including
        # foot roll and motion inherited from the column, for contact shadows.
        ids = [i * JOINTS + j for i in self.near for j in (FOOT, TOE, FOOT + OTHER, TOE + OTHER)]
        anchors = v(
            [
                p
                for _ in self.near
                for k in (1, -1)
                for p in [(-0.076, 0.007, k * 0.173, 1.0), (0.062, 0.009, k * 0.221, 1.0)]
            ]
        )
        roster = tuple(self.members)
        scale = v([roster[i].scale for i in self.near]).repeat(4)
        section = None
        roots = None
        flags = flagJoint = flagBody = None

        def apply(c, records, base):
            nonlocal section, roots, flags, flagJoint, flagBody
            if section is None:
                tags = base[:, 5, 3]
                scope = base[:, 6, 3] == code
                # A single-scene build outside the combined procession is
                # useful in diagnostics. Markers there still sort together.
                if not scope.any():
                    scope = base[:, 6, 3] == 0.0
                (idx,) = np.nonzero((tags == INDEX) & scope)
                if len(idx) != count or idx[-1] - idx[0] != count - 1:
                    raise ValueError("Non-contiguous procession joint palette")
                section = slice(int(idx[0]), int(idx[-1]) + 1)
                (active,) = np.nonzero((tags == MATERIAL) & scope)
                person = base[active, 7, 0].astype(int)
                place_id = np.empty(len(self.members), int)
                place_id[person] = active
                roots = place_id[self.near].repeat(4)
                (flags,) = np.nonzero((base[:, 7, 3] == -77.0) & scope)
                carriers = base[flags, 7, 1].astype(int)
                flagJoint = carriers * JOINTS + WEAPON
                flagBody = place_id[carriers]
                base[active, 7, 0] = idx[0] + JOINTS * person
                records[active, 7, 0] = base[active, 7, 0]
                floor = scope & (
                    tags == (self.ground if self.stage else (200 if self.court else 205))
                )
                if self.stage:
                    floor &= np.all(base[:, 7] == 0.0, axis=1)
                    base[floor, 7, 3] = records[floor, 7, 3] = -74.0
                base[floor, 7, :2] = (idx[0], len(ids))
                records[floor, 7, :2] = base[floor, 7, :2]
            u = np.clip((c.t - start - t[0]) * hz, 0.0, len(t) - 1.001)
            i = int(u)
            row = records[section, :4]
            row[:] = samples[i] + np.float32(u - i) * (samples[i + 1] - samples[i])
            if len(flags):
                # The upper hoist rides the pole, including its roll on
                # the step. The wind solve receives the resulting frame.
                body = records[flagBody, :4]
                records[flags, :4] = base[flags, :4] @ row[flagJoint] @ body
                records[flags, 7, 1:3] = body[:, 3, ::2]
            if ids:
                local = np.einsum("ni,nij->nj", anchors, row[ids])
                contact = records[section.start : section.start + len(ids), 7]
                contact[:, :3] = np.einsum("ni,nij->nj", local, records[roots, :4, :3])
                contact[:, 3] = scale

        s.events.append(apply)
