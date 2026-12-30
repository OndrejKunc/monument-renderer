"""An audience on the steps. Each response is timed to the man's approach.

The three boughs are real, skinned props. Follow a stem through the opening
hand, through free flight and all the way to rest on the paving below.
"""

from dataclasses import dataclass
from math import cos, pi, sin, tau

import numpy as np
from monument.geometry import Shape, gridcols, join, ribbon
from monument.space import S, T, Y, unit, v

from history_motion import (
    CHEST,
    FIRST,
    FOREARM,
    FOOT,
    OTHER,
    PALM,
    SECOND,
    TASSEL,
    THUMB,
    TOE,
    WEAPON,
    Company,
    F,
    Performer,
    arm,
    clasp,
    foot,
    grasp,
    hinge,
    length,
    mul,
    place,
    point,
    ramp,
    rx,
    ry,
    rz,
    side,
    xyz,
)
from history_people import frame_y, loaded, shoulder, standing, unladen
from history_visitors import Visitor

KNEEL = 0.432
THROW = (1.61, 3.98, 6.48)
ROAD = (-2.33, -0.286, 2.966, 5.291, 7.884)
FLIGHT = 0.731
HANDLE = 0.194


@dataclass(frozen=True)
class Witness(Performer):
    row: int = 0
    z: float = -1.93
    angle: float = 0.0

    @property
    def age(self):
        return 0.647 * self.x - 0.51

    @property
    def height(self):
        return -0.004 if self.row < 0 else 0.173 + 0.17 * self.row

    @property
    def root(self):
        place = T(self.x, self.height, self.z) @ Y(-pi / 2 + self.angle) @ S(self.scale)
        if self.role == "cast":
            return place
        # Vary stock and shoulder breadth separately from stature. Keep
        # the two feet and the work of the hands in the same model frame.
        girth = 0.938 + 0.091 * sin(0.767 * self.seed) + (0.052 if self.seed % 4 in (0, 3) else 0.0)
        return place @ S(1.0 + 0.037 * cos(1.47 * self.seed), 1.0, girth)


def fingers(m, rel):
    """The fingers relax before the stem leaves the palm."""
    open0 = ramp(-0.057, 0.069, rel) * (1.0 - 0.191 * ramp(0.36, 0.78, rel))
    angle = 1.231 - 1.117 * open0
    roll = -0.25 + 0.22 * open0
    bend = F.hand @ rz(roll) @ rx(angle) @ rz(-roll)
    near = place(F.knuckle, F.knuckle, bend @ F.hand.T)
    distal = bend @ rx(1.126 - 0.81 * open0)
    far = place(F.fingers, point(near, F.fingers), distal @ F.hand.T)
    thumb = (
        F.hand @ rz(-0.154 + 0.176 * open0) @ ry(0.483 - 0.381 * open0) @ rx(0.373 - 0.37 * open0)
    )
    pinch = place(F.thumb, F.thumb, thumb @ F.hand.T)
    mirror = S(1.0, 1.0, -1.0)
    for joint, rot in ((FIRST, near), (SECOND, far), (THUMB, pinch)):
        m[:, joint + OTHER] = m[:, PALM + OTHER] @ mirror @ rot @ mirror


def release_arm(m, a, t, rel):
    """Let the empty hand follow the leaf, then settle by the left thigh.

    Blend bone directions rather than wrist positions. The elbow keeps
    its outside arc even when the wrist comes very close to the body.
    The hand relaxes a little later than the shoulder.
    """
    delay = 0.051 * sin(a.phase)
    drop = ramp(0.183, 1.034 + delay, rel)[:, None]
    trail = ramp(0.266, 1.107 + delay, rel)[:, None]
    turn = m[:, CHEST, :3, :3]
    root = shoulder(m, -1)
    elbow = point(m[:, FOREARM + OTHER], side(F.elbow, -1))
    palm = m[:, PALM + OTHER]
    wrist = point(palm, side(F.wrist, -1))
    sway = np.sin(2.07 * t + a.phase)
    up = mul(turn, xyz(-0.177 + 0.026 * sway, -0.97, -0.219))
    low = mul(turn, xyz(0.422 + 0.072 * sway, -0.902, -0.077))
    upper = unit((1.0 - drop) * unit(elbow - root) + drop * unit(up))
    initial = unit(wrist - elbow)
    lower = unit((1.0 - trail) * initial + trail * unit(low))
    goal = root + 1.048 * (length(F.elbow - F.shoulder) * upper + length(F.wrist - F.elbow) * lower)
    mirror = np.diag(v([1.0, 1.0, -1.0]))
    axes = palm[:, :3, :3] @ mirror @ F.hand @ mirror
    thumb = (1.0 - trail) * axes[:, :, 0] + trail * mul(turn, v([0.96, 0.11, 0.219]))
    back = unit(-lower + (1.0 - trail) * (axes[:, :, 1] + initial))
    arm(m, -1, root, frame_y(back, thumb), goal, upper, closed=False)


def casting(m, a, t):
    rel = t - a.age
    u = np.clip(rel / FLIGHT, 0.0, 1.0)
    # Gather low, lift and release on the upswing. The outside tangent
    # keeps the left upper arm clear of the ribs and the hand on the heart.
    lift = ramp(-0.381, 0.117, rel)
    draw = ramp(0.149, 0.736, rel)
    hold = xyz(
        0.246 + 0.231 * lift - 0.289 * draw,
        1.11 + 0.354 * lift - 0.339 * draw - 0.044 * np.sin(3.43 * t) * draw,
        -0.297 + 0.081 * lift - 0.049 * draw,
    )
    grip = point(m[:, CHEST], hold)
    slope = 0.257 + 0.351 * lift - 0.264 * draw
    twist = -0.141 - 0.041 * np.sin(t + a.seed)
    basis = ry(twist) @ rx(-slope) @ ry(pi / 2)
    loaded(m, -1, grip, basis[:, :, 1], v([-0.147, -0.843, -0.667]), bend=-1.0)
    release_arm(m, a, t, rel)
    fingers(m, rel)
    # Use the release pose itself, independently of the sample rate.
    start, rot = throw_start(a)
    landing = v([1.373, (-a.height - 0.003) / a.scale + 0.01284, 0.047])
    path = start + u[:, None] * (landing - start)
    path[:, 1] += 0.5 * 9.81 / a.scale * FLIGHT**2 * u * (1.0 - u)
    rebound = ramp(FLIGHT, FLIGHT + 0.137, rel)
    path[:, 1] += 0.029 * np.sin(pi * rebound)
    path[:, 0] += 0.197 * np.sin(pi * u)
    path[:, 2] += 0.158 * np.sin(pi * u)
    roll = ramp(0.0, 1.0, u)
    theta = (0.257 + 0.351 * ramp(-0.381, 0.117, 0.0)) * (1.0 - roll) + pi * 0.5 * roll
    orientation = rot * (1.0 - roll) - 0.057 * roll + 0.134 * np.sin(pi * u)
    flutter = 0.427 * np.sin(2 * pi * u) * np.sin(pi * u)
    flying = ry(orientation) @ rx(-theta) @ ry(pi / 2 + flutter)
    m[:, WEAPON] = place(
        v([0.0, 0.0, 0.0]),
        np.where((rel > 0.0)[:, None], path, grip),
        np.where((rel > 0.0)[:, None, None], flying, basis),
    )


def bough(m, k, a, t, near, breath):
    wave = np.sin((3.91 + 0.19 * k) * t + 1.175 * k + a.phase)
    local = v([-0.09, -0.392, 0.817 * k])
    high = 0.191 * near + 0.057 * wave + 0.021 * breath
    wrist = xyz(0.244 + 0.043 * wave, 1.197 + high, (0.266 - 0.019 * wave + 0.013 * breath) * k)
    if a.row < 0:
        wrist[:, 1] -= 0.073
        wrist[:, 0] -= 0.036
        wrist[:, 2] += 0.047 * k
    elif a.row > 0:
        wrist[:, 0] -= 0.042
        wrist[:, 1] += 0.091
    root = shoulder(m, k)
    at = point(m[:, CHEST], wrist)
    pole = mul(m[:, CHEST, :3, :3], local)
    elbow = hinge(
        root, at, pole, 1.048 * length(F.elbow - F.shoulder), 1.048 * length(F.wrist - F.elbow)
    )
    f = unit(at - elbow)
    desired = mul(
        m[:, CHEST, :3, :3],
        xyz((0.361 if a.row <= 0 else 0.024) + 0.219 * wave, 1.0, k * (0.173 * breath + 0.031)),
    )
    axis = unit(desired - 0.63 * np.sum(f * desired, axis=1, keepdims=True) * f)
    if a.row < 0:
        axis = unit(axis + mul(m[:, CHEST, :3, :3], v([-0.081, 0.0, 0.341 * k])))
    basis = frame_y(axis, f)
    hand = basis @ clasp(k)
    pos = at + mul(hand, grasp(k))
    arm(m, k, root, hand, pos, pole)
    m[:, WEAPON] = place(v([0.0, 0.0, 0.0]), pos, basis)


def gesture(m, k, a, t, near, breath):
    wave = np.sin((3.91 + 0.19 * k) * t + 1.175 * k + a.phase)
    pole = v([-0.47, -0.627, 0.618 * k])
    if a.role == "offer":
        # A two-handled bowl is raised with both arms. Solve the person's
        # fingers from the handles, so neither hand has to slide on the rim.
        chest = m[:, CHEST]
        at = point(
            chest,
            xyz(
                0.387 + 0.054 * near + 0.012 * breath,
                1.016 + 0.151 * near + 0.016 * breath,
                0.019 * breath,
            ),
        )
        local = ry(0.109 * breath) @ rz(0.047 * breath + 0.011 * near)
        frame = place(v([0.0, 0.0, 0.0]), at, local)
        grip = point(frame, v([0.0, 0.0, k * HANDLE]))
        loaded(m, k, grip, local[:, :, 1], v([-0.171, -0.91, 0.612 * k]))
        m[:, WEAPON] = frame
    elif a.role == "cast" and k == -1:
        casting(m, a, t)
    elif a.role == "bough" and k == a.attitude:
        bough(m, k, a, t, near, breath)
    elif a.role == "gather":
        # The thumbs almost meet as he inclines his head.
        wrist = xyz(0.274 + 0.021 * breath, 1.176 + 0.064 * near + 0.021 * breath, 0.078 * k)
        unladen(
            m,
            k,
            wrist,
            v([-0.096, -0.926, k * 0.583]),
            v([-1.0, 0.41, 0.2 * k]),
            v([0.34, 1.0, -0.033 * k]),
            0.657,
        )
    elif a.role == "gift" or (a.role == "vow" and k != a.attitude):
        wrist = xyz(
            0.336 + 0.046 * near + 0.016 * wave,
            1.132 + 0.112 * near + 0.033 * wave,
            k * (0.111 + 0.073 * near + 0.029 * wave),
        )
        unladen(m, k, wrist, pole, v([-0.17, -0.09, 0.86 * k]), v([1.0, 0.073, -0.044 * k]), 0.51)
    elif (a.role == "welcome" and k == a.attitude) or a.role == "call":
        # A wave starts beside the shoulder, and follows the passer-by.
        height = 0.71 + 0.20 * near + 0.083 * np.sin(2.42 * t + a.phase + k * 0.59)
        sweep = 0.086 * np.sin(t * (3.073 + 0.37 * cos(a.seed)) + a.phase) + 0.023 * wave
        wrist = xyz(
            0.231 + 0.038 * wave,
            1.267 + 0.396 * height + 0.066 * wave,
            k * (0.233 + 0.067 * breath + sweep),
        )
        unladen(
            m,
            k,
            wrist,
            v([0.17, -0.37, k * 0.83]),
            v([0.013, 0.071, 0.93 * k]),
            xyz(0.154 + 0.267 * wave, 1.0, k * (1.61 * sweep + 0.29 * wave)),
            0.542,
        )
    elif a.role == "bough":
        wrist = xyz(
            0.164 + 0.039 * wave, 0.881 + 0.031 * breath + 0.047 * near, k * (0.278 + 0.033 * wave)
        )
        unladen(
            m,
            k,
            wrist,
            v([-0.716, 0.024, 0.313 * k]),
            v([1.0, 0.04, 0.137 * k]),
            v([0.211, -0.887, 0.097 * k]),
            0.437,
        )
    elif a.role in ("vow", "cast") or a.role == "welcome" and a.seed % 2:
        # A hand over the heart.
        wrist = xyz(0.229 + 0.005 * wave, 1.167 + 0.037 * near + 0.019 * wave, 0.123 * k)
        unladen(m, k, wrist, pole, v([0.17, 1.0, 0.014]), v([0.16, 0.33, -0.91 * k]), 0.691)
    else:
        wrist = xyz(0.086 + 0.059 * wave, 0.914 + 0.036 * breath, k * (0.286 + 0.017 * wave))
        unladen(m, k, wrist, v([-1.0, 0.08, 0.29 * k]), v([1.0, 0.17, 0.023 * k]))


def honour(a, t):
    breath = np.sin(t * (1.71 + 0.261 * np.sin(a.seed)) + a.phase)
    swing = np.sin(2.27 * t + 1.93 * a.phase)
    dx = 1.268 * t - a.x
    close = np.exp(-0.516 * (dx + 0.134) ** 2)
    bow = close * (0.83 + 0.18 * breath) if a.role in ("gather", "vow") else 0.0
    if a.role == "gather":
        bow *= 1.149 + 0.447 * sin(a.seed)
    sight = np.arctan2(dx, -a.z) - a.angle
    follow = 0.91 * np.tanh(sight * 1.04) + 0.061 * breath
    kneel = a.row < 0
    nod = 0.238 if kneel else -0.031
    turn = 0.181 * follow + 0.027 * swing
    pitch = -0.039 - 0.204 * bow + 0.024 * breath - 0.037 * cos(1.49 * a.seed)
    if a.role == "offer":
        pitch -= 0.071 * close
    if a.role in ("gift", "bough", "welcome"):
        turn += 0.081 * sin(a.seed) * close
        pitch -= 0.047 * close
    if a.role == "cast":
        turn = 0.039 + 0.107 * np.sin(4.79 * (t - a.age))
        pitch = -0.09 - 0.117 * np.exp(-(((t - a.age) / 0.287) ** 2)) + 0.018 * breath
    if kneel:
        pitch -= 0.066 + 0.077 * bow

    def sandal(k):
        # Bound both edges of a 268 mm last in the actual yaw of the shoe,
        # then solve the whole leg from the ankle lifted by the leather.
        pose, tip = foot(t, a, 0.0, k, t)
        sole = a.root @ pose[0]
        forward = side(F.toe - F.ankle, k)
        u = unit(forward * v([1.0, 0.0, 1.0]))
        v0 = v([-u[2], 0.0, u[0]])
        extent = 0.138 * abs(sole[2, :3] @ u) + 0.061 * abs(sole[2, :3] @ v0)
        centre = point(sole, side(F.ankle, k) + 0.077 * u)[2] + 1.93 + 0.601 * a.row
        edge = 0.285 - extent
        shift = (np.clip(centre, -edge, edge) - centre) / a.root[2, 0]
        for joint in (pose, tip):
            joint[:, 0, 3] += shift
            joint[:, 1, 3] += 0.013
        return pose, tip

    m = standing(
        a,
        t,
        pitch=pitch,
        turn=turn,
        lean=0.024 * swing,
        nod=nod + 0.057 * close - 0.179 * bow + 0.044 * swing,
        glance=follow - turn,
        shift=0.017 * close + 0.007 * breath,
        sway=0.021 * swing,
        height=(0.875 - KNEEL if kneel else 0.855) - 0.019 * bow + 0.005 * swing,
        breath=0.006 * breath,
        rock=0.016 * breath,
        feet=None if kneel else sandal,
    )
    m[:, TASSEL] = T(0.0, -KNEEL if kneel else 0.0, 0.0)
    if kneel:
        # The lower legs are tucked inside the robe. Route the two floor
        # contacts along the shin from the toes to the kneecap.
        for k, j in ((1, 0), (-1, OTHER)):
            m[:, FOOT + j] = T(-0.179, -0.005, -0.042 * k)
            m[:, TOE + j] = T(0.212, -0.005, -0.052 * k)
    return m, close, breath


def throw_start(a):
    t = np.array([a.age])
    m = honour(a, t)[0]
    h = ramp(-0.381, 0.117, 0.0)
    start = point(m[0, CHEST], v([0.246 + 0.231 * h, 1.11 + 0.354 * h, -0.297 + 0.081 * h]))
    return start, -0.141 - 0.041 * sin(a.age + a.seed)


def animate(a, t):
    t = np.asarray(t, dtype="f")
    m, close, breath = honour(a, t)
    for k in (1, -1):
        gesture(m, k, a, t, close, breath)
    return m


def bough_mesh(seed, high=True):
    """Date leaf in the tool frame. +Y follows the stem. -X is the sunlit
    face when the branch lies on the ground."""
    rng = np.random.default_rng(seed)
    n = 29 if high else 17
    reach = rng.uniform(0.794, 0.966)
    blade = np.linspace(0.0, 1.0, 17)
    rib = np.column_stack(
        (-0.019 * np.sin(3.21 * blade) ** 2, 0.091 + reach * blade, 0.031 * np.sin(5.41 * blade))
    )
    petiole = np.vstack(([0.0, -0.109, 0.0], [0.0, -0.058, 0.0], [0.0, 0.072, 0.0], rib))
    radii = np.r_[0.011, 0.013, 0.013, 0.012 * (1.0 - 0.86 * blade)]
    central = ribbon(petiole, radii, 7 if high else 5)
    leaves = [[], []]
    for k in (-1, 1):
        for i in range(n):
            t = (i + 1.4 + 0.31 * k + rng.uniform(-0.13, 0.14)) / (n + 2.0)
            p = v([np.interp(t, blade, axis) for axis in rib.T])
            amp = sin(pi * t) ** 0.617
            v0 = np.linspace(0.0, 1.0, 6 if high else 4)[:, None]
            width = (
                (0.021 - 0.008 * t)
                * (0.44 + 0.56 * amp)
                * (0.41 + 0.59 * np.sin(pi * v0))
                * (1 - v0**6)
            )
            y = p[1] + rng.uniform(0.126, 0.206) * v0 * (0.69 + 0.51 * t)
            x = p[0] - rng.uniform(0.013, 0.029) * np.sin(pi * v0) + v0 * (0.003 - p[0])
            z = p[2] + k * (0.012 + amp * rng.uniform(0.14, 0.213)) * v0**0.931
            mid = np.concatenate((x, y, z), axis=-1)
            fold = np.array([-0.279, 0.469, -0.286 * k])
            valley = np.array([0.053, -0.804, 0.221 * k])
            pts = np.stack((mid + width * fold, mid, mid + width * valley), axis=1)
            leaf = Shape(pts, gridcols(3, len(v0)), ambient=0.796 + 0.166 * v0 * np.ones((1, 3)))
            leaves[int(i > n * 0.513 or (i + seed) % 7 < 2)].append(leaf)
    return central, join(*leaves[0]), join(*leaves[1])


def witnesses():
    rng = np.random.default_rng(872)
    for i, x in enumerate(ROAD):
        seed = (28, 49, 88, 81, 62)[i]
        h = (0.997, 0.917, 1.072, 0.938, 0.975)[i]
        role = ("gift", "bough", "gather", "vow", "offer")[i]
        theta = (0.37, 0.19, -0.17, -0.239, -0.314)[i]
        yield Witness(
            role,
            seed,
            h,
            rng.uniform(0.0, tau),
            x,
            (1, -1, 1, -1, 1)[i],
            row=-1,
            z=(-1.137, -1.121, -1.092, -1.12, -1.105)[i],
            angle=theta,
        )
    # Cast each terrace with space either side of the people on the lower
    # steps. Keep the date trunks, shade posts and gateway clear.
    rows = (
        (
            (-5.671, "welcome", -1),
            (-4.76, "gift", -1),
            (-3.947, "gather", 1),
            (-3.12, "bough", 1),
            (-2.16, "vow", -1),
            (-1.341, "bough", 1),
            (-0.396, "welcome", -1),
            (0.654, "offer", 1),
            (1.61, "cast", -1),
            (2.426, "vow", 1),
            (3.174, "welcome", -1),
            (3.98, "cast", -1),
            (4.781, "bough", -1),
            (5.648, "gather", -1),
            (6.48, "cast", -1),
            (7.322, "offer", 1),
            (8.092, "bough", -1),
            (8.75, "vow", 1),
        ),
        (
            (-5.922, "gather", -1),
            (-4.614, "bough", -1),
            (-3.566, "gather", 1),
            (-2.659, "call", -1),
            (-1.762, "vow", -1),
            (-0.962, "bough", 1),
            (-0.041, "gather", 1),
            (1.082, "call", -1),
            (1.997, "bough", 1),
            (2.821, "vow", -1),
            (3.612, "gather", -1),
            (4.36, "listen", 1),
            (5.248, "welcome", -1),
            (6.092, "bough", 1),
            (6.983, "bough", -1),
            (7.947, "listen", -1),
            (8.726, "welcome", -1),
        ),
        (
            (-5.578, "gather", -1),
            (-4.477, "listen", 1),
            (-3.636, "listen", -1),
            (-2.457, "bough", 1),
            (-1.737, "welcome", -1),
            (-0.661, "call", 1),
            (0.479, "bough", -1),
            (1.607, "vow", -1),
            (2.391, "gather", 1),
            (3.473, "welcome", -1),
            (4.898, "welcome", 1),
            (5.851, "gather", 1),
            (6.692, "bough", -1),
            (7.537, "welcome", -1),
        ),
        (
            (-5.997, "bough", -1),
            (-4.597, "bough", 1),
            (-3.839, "welcome", 1),
            (-2.312, "call", -1),
            (-0.655, "bough", 1),
            (0.211, "listen", 1),
            (1.381, "gather", -1),
            (2.868, "gather", -1),
            (3.665, "call", 1),
            (5.133, "bough", 1),
            (6.074, "bough", -1),
            (6.854, "gather", 1),
            (7.723, "call", -1),
        ),
    )
    for row, line in enumerate(rows):
        for i, (x, role, hand) in enumerate(line):
            seed = 115 + row * 29 + i
            h = rng.uniform(0.887, 1.083)
            theta = -0.238 * np.tanh((x - 2.624) * 0.371) + rng.uniform(-0.234, 0.197)
            if role == "cast":
                theta = 0.0
                h = (1.037, 0.958, 1.014)[THROW.index(x)]
            z = -1.945 - 0.601 * row + rng.uniform(-0.019, 0.02)
            phase = rng.uniform(0.0, tau)
            # The opening at the top of the steps frames a kneeling elder.
            if seed in (125, 153, 154, 181, 182, 209, 210):
                continue
            yield Witness(role, seed, h, phase, x, hand, row=row, z=z, angle=theta)


def detail(a, small):
    lod = 0 if a.row < 0 or a.role == "cast" else min(3, a.row + 1)
    if a.x < -3.11:
        lod = min(3, lod + 1)
    if a.row == 2 and -1.62 < a.x < 7.0 and not small:
        lod = 2
    return lod


def audience(s):
    company = Company(stage="palms", animate=animate)
    for a in witnesses():
        lod = detail(a, s.small)
        company.add(s, a, a.root, Visitor(a, lod).outfit(), contact=-3.2 < a.x < 8.5)
    company.bind(s)


def carpet(s):
    """The central path remains bare even at the tips of the fronds.
    Leave room in the carpet for the three new arrivals."""
    from monument.geometry import mat
    from monument.space import X

    from history_craft import tint

    rng = np.random.default_rng(8149)
    dyes = [
        mat(code, 0.017, 0.693, wear=0.372, kind=203) for code in ("75683b", "586832", "858c33")
    ]
    for i in range(6):
        group = bough_mesh(753 + i)
        local = np.vstack([mesh.data[:, :3] for mesh in group])
        places = []
        for j in range(11):
            index = i + 6 * j
            sign = 1 if index % 2 else -1
            q = index // 2
            x = -2.709 + 0.378 * q + rng.uniform(-0.111, 0.111)
            if sign < 0 and any(x0 - 0.071 < x < x0 + 1.12 for x0 in THROW):
                continue
            angle = pi / 2 + rng.uniform(-0.581, 0.691)
            flip = pi if rng.integers(2) else 0.0
            frame = Y(angle + flip) @ X(-pi / 2.0) @ Y(pi / 2.0)
            scale = rng.uniform(0.719, 1.121)
            p = (local @ frame[:3, :3].T) * scale
            width = np.ptp(p[:, 2])
            if sign < 0:
                close = min(abs(x - at) for at in ROAD) < 0.747
                scale *= min(1.0, (0.463 if close else 0.814) / width)
                p = (local @ frame[:3, :3].T) * scale
            offset = rng.uniform(0.194, 0.241 if sign < 0 else 0.449)
            z = sign * (offset - min(sign * p[:, 2]))
            places.append(
                T(x - p[:, 0].mean(), -0.003 - min(p[:, 1]) + 0.0017 * (q % 3), z)
                @ frame
                @ S(scale)
            )
        for mesh, dye in zip(group, dyes):
            s.add(mesh, v(places), tint(dye, rng.uniform(0.717, 1.194, len(places))))
