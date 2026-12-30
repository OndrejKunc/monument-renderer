"""A winter retreat. Frozen ground, surging ranks, one drummer.

Each row has its own marching speed. The knees take up the difference in
height between the two soles, including the uneven powder below the toes.
Steel and timber pivot from the hands, except on the planted front line.
"""

from dataclasses import dataclass
from functools import lru_cache
from math import cos, pi, sin, tau

import numpy as np
from monument.space import I, S, T, Y, unit, v

from history_motion import (
    CHEST,
    HEAD,
    JOINTS,
    OTHER,
    PELVIS,
    WEAPON,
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
    posture,
    ramp,
    rx,
    ry,
    rz,
    side,
    stand,
    xyz,
)
from history_people import frame_y, loaded, shoulder, unladen

STEP = 0.411
TAP = 0.233
DRUM = v([0.406, 1.003, 0.0])
GRID = (-52.0, 63.0, 321, 10.0, -63.0, 228)


@lru_cache(maxsize=1)
def field():
    from history_courts import snowbank

    x0, x1, nx, z0, z1, nz = GRID
    z, x = np.meshgrid(np.linspace(z0, z1, nz), np.linspace(x0, x1, nx), indexing="ij")
    return x, snowbank(x, z), z


def snow(x, z):
    """Height of the actual pair of triangles in the field under a boot."""
    x0, x1, nx, z0, z1, nz = GRID
    u = np.clip((x - x0) * (nx - 1) / (x1 - x0), 0.0, nx - 1.001)
    w = np.clip((z - z0) * (nz - 1) / (z1 - z0), 0.0, nz - 1.001)
    i, j = np.asarray(u).astype("i"), np.asarray(w).astype("i")
    u, w = u - i, w - j
    f = field()[1]
    return (
        f[j, i] * (1.0 - np.maximum(u, w))
        + f[j + 1, i + 1] * np.minimum(u, w)
        + f[j, i + 1] * np.maximum(0.0, u - w)
        + f[j + 1, i] * np.maximum(0.0, w - u)
    )


@dataclass(frozen=True)
class Trooper(Performer):
    z: float = -3.0
    angle: float = -pi * 0.5
    duty: str = "rest"
    pace: float = 0.0
    flag: float = 0.0

    @property
    def y(self):
        return snow(self.x, self.z)

    @property
    def root(self):
        return T(self.x, self.y, self.z) @ Y(self.angle) @ S(self.scale)

    def advance(self, t):
        return (t - 2.14) * self.pace

    def floor(self, d, x, z):
        """Read the snow in the walking man's local shoe coordinates."""
        q = x * self.scale + d
        e = z * self.scale
        s, c = sin(self.angle), cos(self.angle)
        return (snow(self.x + c * q + s * e, self.z - s * q + c * e) - self.y) / self.scale


def tread(a, k, t, d, phase):
    ankle, toe = foot(t, a, d, k, phase)
    # Tilt the sole about a point between the heel and toe. The reading
    # follows the planted boot, independently of the bob of the shoulders.
    ref = side(F.ankle, k) + v([0.061, -0.088, k * 0.017])
    ctr = point(ankle, ref)
    x, z = ctr[:, 0], ctr[:, 2]
    h = a.floor(d, x, z)
    pitch = (a.floor(d, x + 0.107, z) - a.floor(d, x - 0.107, z)) / 0.214
    roll = (a.floor(d, x, z + 0.062) - a.floor(d, x, z - 0.062)) / 0.124
    slope = rx(-np.arctan(roll)) @ rz(np.arctan(pitch))
    pivot = xyz(x, 0.0, z)
    settle = place(pivot, xyz(x, h - 0.012, z), slope)
    return settle @ ankle, settle @ toe


def military(a, t):
    m = np.broadcast_to(I, (len(t), JOINTS, 4, 4)).copy()
    moving = a.role == "column"
    d = a.advance(t)
    phase = d / STEP + a.phase
    beat = pi * phase
    breath = np.sin((2.313 + 0.296 * sin(a.seed)) * t + a.phase * tau)
    drift = np.sin(1.813 * t + 2.041 * a.seed)
    gust = ramp(1.69, 3.717, t)
    fatigue = 0.5 + 0.5 * sin(a.seed * 1.371)
    dx = 1.28 * t - a.x
    glance = np.arctan2(dx, -a.z) - pi * 0.5 - a.angle
    regard = 0.869 * np.tanh(glance)
    if moving:
        sway = 0.039 * np.cos(beat - 0.471)
        lift = 0.047 * np.sin(beat + 0.093)
        rise = 0.029 * np.sin(beat - 0.461) ** 2
        twist = ry(0.137 * np.cos(beat + 0.096)) @ rx(lift)
        pitch = -0.119 - 0.151 * fatigue - 0.071 * gust + 0.025 * np.cos(beat * 2)
        turn = -0.113 * np.cos(beat - 0.601)
        nod = 0.083 - 0.176 * fatigue - 0.087 * gust + 0.067 * np.sin(beat - 0.733)
        lean = -0.036 * drift + 0.063 * np.cos(beat + 0.349)
        watch = 0.327 + 0.261 * np.sin(a.seed)
        look = (
            -watch * ramp(0.231, 1.811, t - 0.21 * a.x) * (1.0 - ramp(1.9, 3.301, t - 0.21 * a.x))
        )
        shift = 0.039 + 0.013 * np.sin(beat * 2)
    else:
        sway = 0.027 * breath
        rise = 0.013 + 0.007 * breath
        twist = ry(0.079 * regard) @ rx(0.014 * breath)
        pitch = -0.043 - 0.086 * fatigue - 0.039 * gust + 0.019 * breath
        turn = 0.221 * regard + 0.037 * drift
        nod = 0.153 + 0.047 * breath - 0.021 * gust - 0.079 * fatigue
        lean = -0.023 * drift + 0.027 * breath
        look = regard - turn
        shift = 0.007 + 0.017 * drift
        if a.duty == "drum":
            pitch += 0.039
            nod -= 0.083 + 0.073 * np.sin(6.647 * t)
            look *= 0.593
        if a.duty == "shelter":
            nod -= 0.139 + 0.143 * gust
            pitch -= 0.087
    ground = a.floor(d, 0.0, 0.0)
    hip = xyz(shift, 0.839 + rise + ground - 0.019 * fatigue, sway)
    stand(m, a, t, d, phase, hip, twist, feet=lambda k: tread(a, k, t, d, phase))
    posture(m, a, t, beat, pitch, turn, lean, nod, look, 0.007 * breath)
    return m, beat, breath


def roll(m, a, k, t):
    """Alternating fast and slow taps. The round ends meet the skin and
    rebound from its actual position as the drum shifts against the belt."""
    h = (2.114 * t + a.phase + (k < 0) * 0.5) % 1.0
    hit = (ramp(0.613, 1.0, h)) ** 1.67
    back = ramp(0.0, 0.627, h) - hit
    axis0 = -0.285 + 0.644 * back
    tip = xyz(DRUM[0] + 0.024 * np.sin(2.63 * t + k), DRUM[1] + 0.01 + 0.236 * back, 0.099 * k)
    direction = xyz(0.247 * np.cos(axis0), np.sin(axis0), -k * 0.969 * np.cos(axis0))
    direction = unit(mul(m[:, PELVIS, :3, :3], direction))
    grip = point(m[:, PELVIS], tip) - TAP * direction
    loaded(m, k, grip, direction, v([-0.147, -0.697, 0.763 * k]), bend=-k, clearance=0.269)
    j = 0 if k == 1 else OTHER
    m[:, WEAPON + j] = place(v([0.0, 0.0, 0.0]), grip, frame_y(direction, v([1.0, 0.0, 0.0])))


def flag_frame(a):
    # A standard stands on the snow during the halt. Its two handles
    # are part of the same pole. The top is also the origin of the cloth.
    x, z = 0.406, -0.019
    phi = a.angle - 0.23
    r = ry(-phi) @ rz(-0.079)
    return place(v([0.0, 0.0, 0.0]), v([x, a.floor(0.0, x, z) - 0.057, z]), r)


def staff(m, a, t):
    if a.role == "watch":
        frame = flag_frame(a)
        at = frame[:3, 3]
        axis = frame[:3, 1]
        m[:, WEAPON] = frame
        for k in (1, -1):
            h = (1.327 if k == 1 else 1.121) + np.zeros_like(t)
            loaded(
                m, k, at + axis * h[:, None], axis, v([-0.261, -0.543, k * 1.216]), clearance=0.369
            )
    else:
        s = np.sin(a.phase * pi + t * 3.613)
        angle = ry(-a.angle - 0.137) @ rz(-0.091 + 0.023 * s)
        center = point(m[:, CHEST], xyz(0.356, 1.249 + 0.031 * s, 0.019))
        at = center - 0.868 * angle[:, :, 1]
        axis = angle[:, :, 1]
        m[:, WEAPON] = place(v([0.0, 0.0, 0.0]), at, angle)
        for k in (1, -1):
            h = (1.003 if k == 1 else 0.813) + 0.016 * s
            loaded(
                m, k, at + axis * h[:, None], axis, v([-0.26, -0.643, k * 0.961]), clearance=0.327
            )


def present(m, a, t, breath):
    # Sling arms against the coat on the exposed side of the road.
    centre = point(m[:, CHEST], xyz(0.341, 1.147 + 0.026 * breath, 0.019))
    r = m[:, CHEST, :3, :3] @ rx(-0.762 + 0.041 * breath)
    axis = r[:, :, 1]
    for k in (1, -1):
        grip = centre - k * 0.203 * axis
        loaded(m, k, grip, axis, v([-0.347, -0.59, k * 0.82]), clearance=0.281)
    m[:, WEAPON] = place(v([0.0, 0.0, 0.0]), centre - 0.661 * axis, r)


def musket(m, a, k, t, beat, breath):
    s = np.sin(beat - 0.179)
    if a.role == "column":
        # A marching man's hands and his elbows lead the gun. Correct the
        # barrel inclination to keep the hand in a comfortable carrying pose.
        high = 0.086 if a.duty == "high" else 0.0
        chest = m[:, CHEST]
        y = 1.177 + 0.039 * breath + 0.031 * s + high
        root = shoulder(m, k)
        wrist = point(chest, xyz(0.207 - 0.041 * s, y, k * (0.308 + 0.027 * breath)))
        pole = mul(chest[:, :3, :3], v([-0.627, -0.507, 0.441 * k]))
        elbow = hinge(
            root,
            wrist,
            pole,
            1.048 * length(F.shoulder - F.elbow),
            1.048 * length(F.wrist - F.elbow),
        )
        line = unit(wrist - elbow)
        angle = 0.623 + 0.192 * sin(2.567 * a.seed) + 0.072 * s + 0.059 * breath + 0.83 * high
        wished = mul(chest[:, :3, :3], xyz(-np.sin(angle), np.cos(angle), k * 0.039))
        axis = unit(wished - 0.414 * np.sum(wished * line, axis=-1, keepdims=True) * line)
        r = frame_y(axis, line)
        hand = r @ clasp(k)
        grip = wrist + mul(hand, grasp(k))
        arm(m, k, root, hand, grip, pole)
        at = grip - (0.651 - 0.056 * s)[:, None] * axis
        m[:, WEAPON] = place(v([0.0, 0.0, 0.0]), at, r)
        return
    else:
        x, z = 0.361, 0.323 * k
        at = v([x, a.floor(0.0, x, z) - 0.014, z])
        r = rz(0.071 + 0.033 * breath) @ rx(k * (0.003 + 0.026 * np.cos(2.01 * t + a.seed)))
        axis = r[:, :, 1]
        grip = at + axis * (1.119 + 0.039 * breath)[:, None]
    m[:, WEAPON] = place(v([0.0, 0.0, 0.0]), at, r)
    loaded(m, k, grip, axis, v([-0.34, -0.81, 1.116 * k]), clearance=0.326)


def free_hand(m, a, k, t, beat, breath):
    if a.role == "column":
        swing = -k * np.cos(beat - 0.714)
        at = xyz(
            0.077 + 0.197 * swing,
            0.909 + 0.083 * swing**2 + 0.031 * breath,
            k * (0.294 + 0.024 * breath),
        )
        unladen(m, k, at, v([-0.879, -0.181, 0.383 * k]), v([1.0, 0.139, 0.091 * k]))
    elif a.duty == "salute":
        h = t - (0.501 * a.x - 0.281)
        salute = ramp(-0.193, 0.431, h) * (1.0 - ramp(1.29, 1.927, h))
        arc = np.sin(pi * salute)
        low = point(m[:, CHEST], xyz(0.121 + 0.027 * breath, 0.91 + 0.016 * breath, k * 0.288))
        high = point(m[:, HEAD], v([0.17, 1.644, 0.096 * k]))
        base = shoulder(m, k)
        pole = xyz(-0.467 + 0.927 * salute, -0.317 - 0.031 * salute, k * 0.961)
        upper = 1.048 * length(F.shoulder - F.elbow)
        lower = 1.048 * length(F.elbow - F.wrist)
        elbow = hinge(base, high, pole, upper, lower + 0.155)
        stop = high + 0.155 * unit(elbow - high)
        wrist = low + (stop - low) * salute[:, None] + xyz(0.143 * arc, 0.0, 0.064 * arc * k)
        elbow = hinge(base, wrist, pole, upper, lower)
        direction = unit(wrist - elbow)
        hand = frame_y(
            -direction, xyz(1.0 - 1.014 * salute, 0.28 + 0.427 * salute, 0.607 * salute * k)
        )
        arm(m, k, base, hand, wrist, pole, False)
    elif a.duty == "shelter":
        h = ramp(1.097, 1.921, t)
        at = xyz(
            0.231 + 0.031 * breath, 1.094 + 0.209 * h + 0.029 * breath, k * (0.116 + 0.026 * breath)
        )
        unladen(
            m,
            k,
            at,
            v([-0.09, -0.78, 0.621 * k]),
            v([0.13, 0.97, 0.201 * k]),
            v([0.101, 0.51, -0.82 * k]),
            0.611,
        )
    elif a.seed % 2:
        unladen(
            m,
            k,
            xyz(0.232, 1.127 + 0.024 * breath, 0.114 * k),
            v([-0.234, -0.679, 0.821 * k]),
            v([0.176, 0.929, 0.213 * k]),
            v([0.146, 0.529, -0.816 * k]),
            0.57,
        )
    else:
        unladen(
            m,
            k,
            xyz(0.081 + 0.056 * breath, 0.893 + 0.031 * breath, 0.293 * k),
            v([-0.371, -0.12, 0.41 * k]),
            v([1.0, 0.0, 0.07 * k]),
        )


def animate(a, t):
    t = np.asarray(t, dtype="f")
    m, beat, breath = military(a, t)
    if a.duty == "drum":
        for k in (1, -1):
            roll(m, a, k, t)
    elif a.duty == "flag":
        staff(m, a, t)
    elif a.duty == "ready":
        present(m, a, t, breath)
    else:
        k = a.attitude
        musket(m, a, k, t, beat, breath)
        free_hand(m, a, -k, t, beat, breath)
    return m


def watch():
    # A halt beside the two horses. The two outside files plant the colours
    # while the rest react to the visitor, the wind and the drum.
    for seed, x, z, angle, scale, duty, k, h in (
        (103, -3.217, -2.047, 0.774, 1.023, "flag", 1, 4.217),
        (88, 0.031, -3.659, 0.547, 1.021, "salute", -1, 0.0),
        (93, 1.291, -3.415, -0.387, 0.961, "shelter", -1, 0.0),
        (84, 2.846, -3.147, -0.133, 0.982, "drum", 1, 0.0),
        (87, 4.601, -3.797, -0.643, 1.057, "salute", -1, 0.0),
        (112, 7.914, -2.443, -0.841, 0.999, "ready", 1, 0.0),
        (91, 9.041, -2.613, -0.426, 1.014, "flag", -1, 4.34),
    ):
        yield Trooper(
            "watch",
            seed,
            scale,
            (0.137 * seed) % 2,
            x,
            k,
            z=z,
            angle=angle - pi * 0.5,
            duty=duty,
            flag=h,
        )


def column():
    rng = np.random.default_rng(216)
    for row in range(8):
        first = row < 5
        pace = 0.684 if first else 0.547
        angle = -1.471 - pi * 0.5 if first else -1.262 - pi * 0.5
        for col in range(-9 - row // 4, 11 + row // 3):
            x = 3.28 + 1.191 * col + 0.447 * sin(row * 2.7) + rng.uniform(-0.067, 0.079)
            z = -5.31 - 1.177 * row - (0.0 if first else 0.58) + rng.uniform(-0.104, 0.097)
            if (col + row // 3 + 4) % 11 in (0, 1) or rng.uniform() < 0.057:
                continue
            if row == 0 and 7.31 < x < 13.64:
                continue
            # The entire march must pass outside each gun and wheel.
            if any(
                abs(x - cx) < 3.54 and abs(z - cz) < 1.76
                for cx, cz in ((11.274, -8.84), (-8.2, -6.2), (16.21, -10.9))
            ):
                continue
            height = rng.uniform(0.914, 1.073)
            phase = 0.331 * row + 0.151 * sin(col * 3.667) + rng.uniform(-0.13, 0.13)
            flag = (
                (row == 2 and col == 1) or (row == 6 and col in (-5, 4)) or (row == 3 and col == -7)
            )
            k = -1 if (col + row) % 4 != 1 else 1
            if flag:
                duty = "flag"
                cap = 4.017 + 0.264 * sin(row + 0.71 * col)
            else:
                duty = (
                    "ready" if (col + 2 * row) % 6 == 0 else ("high" if (col - row) % 3 else "walk")
                )
                cap = 0.0
            seed = 51 + (col * 3 + row * 7) % 13
            yield (
                row,
                Trooper(
                    "column",
                    seed,
                    height,
                    phase,
                    x,
                    k,
                    z=z,
                    angle=angle,
                    duty=duty,
                    pace=pace,
                    flag=cap,
                ),
            )


def standards(s, company, a):
    from history_craft import standard

    large = a.role == "watch"

    def banner(position, size, colour, kind, detail, phase):
        # The entire hoist is a child of the pole held by both hands.
        standard(s, position, size, colour, kind, seed=phase, detail=detail, fray=0.847)
        mesh, m, dye, _, motion = s.items[-1]
        motion[:, 1] = company.members[a]
        motion[:, 3] = -77.0
        s.items[-1] = mesh, m, dye, 0, motion

    root = T(0.0, a.flag - 0.104, 0.0)
    if large:
        banner(root, (2.984, 1.736), "97201b", 2, 1.47, 101 + a.seed)
        banner(root @ Y(0.19), (2.31, 0.117), "ceb277", 4, 0.583, 401 + a.seed)
    else:
        banner(root, (2.277, 1.276), "a82119", 2, 0.56, 706 + a.seed)


def guard(s):
    from history_motion import Company
    from history_uniforms import outfit

    company = Company(stage="empire", animate=animate, ground=222)

    def add(a, lod, contact):
        if s.small:
            lod = min(3, lod + 1)
        wear = outfit(a.role, a.seed, a.attitude, a.duty, a.flag, lod)
        company.add(s, a, a.root, wear, contact)
        if a.flag:
            standards(s, company, a)

    for a in watch():
        add(a, 0, True)
    for row, a in column():

        def walk(c, actor=a):
            d = actor.advance(c.local)
            return T(d * cos(actor.angle), 0.0, -d * sin(actor.angle))

        near = -4.1 < a.x < 10.111
        lod = 1 if row == 0 and near else 2 if row < 3 else 3
        with s.scope(walk):
            add(a, lod, row == 0 and near)
    company.bind(s)
