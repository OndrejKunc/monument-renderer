"""Four independent footprints, a loaded shoulder and a freely curling trunk.

Build the moving joint matrices at shutter-independent intervals. The centre
of each stance is solved in world space against the same earthwork used by
the render. During support the whole foot stays still in that space. A
shorter wheelbase and quicker return let calves match their mothers.
"""

from dataclasses import dataclass
from math import cos, floor, sin, tau

import numpy as np
from monument.geometry import Shape, mat
from monument.space import I, S, T, Y, series, unit, v
from scipy.ndimage import gaussian_filter1d, maximum_filter1d

from earthwork import land_height

BODY, HEAD, LEFT_EAR, RIGHT_EAR, TAIL, BRUSH, BLINK = range(7)
LEG, NOSE = 7, 23
# Bind positions, from scapula or hip down to the centre of the foot cushion.
FORE = v([(1.006, 2.273), (0.829, 1.457), (1.143, 0.875), (1.091, 0.204)])
HIND = v([(-1.138, 2.167), (-0.831, 1.362), (-1.256, 0.683), (-1.127, 0.204)])
LEGS = ((FORE, 1.0), (FORE, -1.0), (HIND, 1.0), (HIND, -1.0))
PHASE = (0.766, 0.266, 0.0, 0.5)
SNOUT = v(
    [
        (2.284, 2.787, 0.0),
        (2.414, 2.592, 0.0),
        (2.478, 2.333, 0.0),
        (2.508, 2.089, 0.0),
        (2.529, 1.841, 0.0),
        (2.558, 1.609, 0.0),
        (2.603, 1.373, 0.0),
        (2.679, 1.131, 0.0),
        (2.761, 0.913, 0.0),
        (2.901, 0.727, 0.012),
        (3.076, 0.623, 0.031),
        (3.263, 0.647, 0.044),
        (3.377, 0.744, 0.043),
        (3.39, 0.864, 0.045),
    ]
)
COUNT = NOSE + len(SNOUT)
HZ = 24


@dataclass(frozen=True)
class Animal:
    x: float
    z: float
    size: float
    pace: float
    phase: float
    yaw: float
    # Variant 0 is an old male, 1 an adult cow, 2 a juvenile, 3 a calf.
    variant: int
    tint: int
    close: bool = True
    # Elevation of the nose, from a low sweep to a lifted trumpet.
    call: float = 0.0
    # Optional beat when this animal answers the others, in stage seconds.
    answer: float | None = None

    @property
    def stride(self):
        return (2.107, 2.074, 1.983, 1.771)[self.variant]

    @property
    def tracks(self):
        return (0.511, 0.497, 0.474, 0.477)[self.variant]

    def transform(self, t):
        return (
            T(self.x + t * self.pace * cos(self.yaw), 0.0, self.z - t * self.pace * sin(self.yaw))
            @ Y(self.yaw)
            @ S(self.size)
        )


def ease(a, b, x):
    u = np.clip((x - a) / (b - a), 0.0, 1.0)
    return u * u * (3.0 - 2.0 * u)


def rotate(axis, t):
    """Entire time series of right handed rotations around a coordinate axis."""
    x, y, z = axis, (axis + 1) % 3, (axis + 2) % 3
    c, s = np.cos(t), np.sin(t)
    m = np.empty((len(t), 3, 3), dtype="f")
    m[:, x, x] = 1.0
    m[:, x, y] = m[:, y, x] = m[:, x, z] = m[:, z, x] = 0.0
    m[:, y, y] = m[:, z, z] = c
    m[:, z, y] = s
    m[:, y, z] = -s
    return m


def affine(matrix, centre, pos=None):
    """Rotate or stretch at a pivot. Optionally relocate that pivot."""
    m = np.broadcast_to(I, (len(matrix), 4, 4)).copy()
    m[:, :3, :3] = matrix
    m[:, :3, 3] = (centre if pos is None else pos) - matrix @ v(centre)
    return m


def map_point(frames, p):
    return frames[:, :3, :3] @ v(p) + frames[:, :3, 3]


def segment(a, b, p, q):
    # Draw a muscle from p to q. Scale along its length with a little
    # compensating expansion across its width as the weight comes down.
    d = q - p
    rest = b - a
    l = np.linalg.norm(d[:, :2], axis=-1)
    angle = np.arctan2(-d[:, 0], d[:, 1])
    delta = np.arctan2(-rest[0], rest[1])
    r = rotate(2, angle)
    ratio = l / np.linalg.norm(rest)
    r[:, :, 1] *= ratio[:, None]
    r[:, :, 0] *= np.clip(1.0 - 0.28 * (ratio - 1.0), 0.92, 1.084)[:, None]
    r[:, 2, 1] = d[:, 2] / np.linalg.norm(rest)
    return affine(r @ rotate(2, np.full(len(angle), -delta)), a, p)


def stance_fraction(animal, i):
    return (0.667 if i < 2 else 0.636) - 0.017 * (animal.variant == 3)


def balance(animal, phases):
    """Shift the pelvis towards the loaded pads as each pair trades weight.

    Integrate over part of a stride. The load moves from heel to toe much
    faster than the trunk can follow, particularly for a trotting calf.
    """
    duty = np.array([stance_fraction(animal, i) for i in range(4)])
    contact = phases / duty
    pressure = ease(0.0, 0.196, contact) * ease(1.0, 0.775, contact)
    fore = pressure[:, :2]
    hind = pressure[:, 2:]
    fore *= 0.561 / fore.sum(axis=1, keepdims=True)
    hind *= 0.439 / hind.sum(axis=1, keepdims=True)
    lateral = (pressure[:, ::2] - pressure[:, 1::2]).sum(axis=1) * animal.tracks
    stride = HZ * animal.stride * animal.size / animal.pace
    sway = gaussian_filter1d(lateral, stride * 0.154, mode="nearest")
    # Shorter legs, faster cadence. Calves make a narrower, quicker weave.
    return sway * (0.267 if animal.variant == 3 else 0.361)


def footprint(animal, times, cycle, i, kind, origin):
    """Contact along each real step. Height tangents are sampled across the pad."""
    fore = i < 2
    body, side = LEGS[i]
    ankle_x = body[-1, 0]
    ankle_z = animal.tracks * side
    shift = PHASE[i]
    stance = stance_fraction(animal, i)
    scale = animal.size
    stride = animal.stride
    phase = cycle + shift
    landings = np.floor(phase).astype("i")
    f = phase - landings
    # A quintic keeps acceleration continuous at the change of support.
    u = np.clip((f - stance) / (1.0 - stance), 0.0, 1.0)
    step = u * u * u * (10.0 + u * (6.0 * u - 15.0))
    x = ankle_x + stride * (stance * 0.5 - f + step)
    fly = np.sin(np.pi * u) ** 2
    z = ankle_z + side * fly * (0.061 if fore else 0.036)
    # Every touchdown chooses one immutable point on the moving stage.
    ticks = np.arange(np.min(landings), np.max(landings) + 2)
    radius = 0.228 if fore else 0.206
    angles = np.arange(8) * tau / 8.0
    pad_x = np.r_[0.0, np.cos(angles)] * radius
    pad_z = np.r_[0.0, np.sin(angles)] * radius
    centres = (ticks - animal.phase - shift + 0.5 * stance) * stride + ankle_x
    xz = (centres[:, None] + pad_x) * scale
    zz = (ankle_z + pad_z) * scale
    cs, sn = cos(animal.yaw), sin(animal.yaw)
    elevation = land_height(
        animal.x - origin + cs * xz + sn * zz, animal.z - sn * xz + cs * zz, kind
    )
    # Ground triangles become coarser toward the distant hills. Cover those
    # steps a little deeper to account for an unresolved rock or furrow.
    sink = 0.029 if animal.close else 0.101
    support = (elevation.mean(axis=1) * 0.71 + 0.29 * elevation[:, 0] - sink) / scale
    slope_x = np.clip(elevation @ pad_x / (4.0 * radius * radius * scale), -0.212, 0.212)
    slope_z = np.clip(elevation @ pad_z / (4.0 * radius * radius * scale), -0.157, 0.157)
    k = landings - ticks[0]

    def connect(data):
        return data[k] + (data[k + 1] - data[k]) * step

    bed = connect(support)
    toe = np.sin(tau * u)
    roll = -0.334 * toe * fly**0.36 if fore else -0.23 * toe * fly**0.36
    lift = (0.201 if fore else 0.169) * fly + 0.139 * np.abs(roll)
    # Ascending or descending a bank needs extra clearance midway through.
    lift += 0.22 * fly * np.abs(support[k + 1] - support[k])
    pitch = connect(slope_x) + roll
    slope = connect(slope_z) + 0.072 * side * fly
    sole = np.column_stack([x, bed + lift, z])
    toe_axis = rotate(2, pitch) @ rotate(0, -slope) @ rotate(1, np.full(len(times), -0.043 * side))
    pad = affine(toe_axis, (ankle_x, 0.0, ankle_z), sole)
    return pad, bed, fly, f


def load_leg(animal, idx, body, pad, swing, phase):
    # Hock/carpi dip just before the foot leaves the ground. The hind knee
    # flexes forward while the elbow retracts behind the shoulder.
    fore = idx < 2
    joints, side = LEGS[idx]
    track = animal.tracks * side
    a, b, c, d = np.column_stack((joints, np.full(4, track)))
    shoulder = map_point(body, a)
    shoulder[:, 0] += (0.181 if fore else 0.099) * np.cos(tau * (phase + 0.103))
    shoulder[:, 1] += 0.048 * np.sin(tau * phase) - 0.033 * np.sin(phase * 2.0 * tau)
    ankle = map_point(pad, d)
    reach = shoulder - ankle
    lower = ankle + ((c[1] - d[1]) / (a[1] - d[1])) * reach
    lower[:, 0] += 0.069 + 0.133 * swing if fore else -0.091 - 0.141 * swing
    lower[:, 1] -= 0.089 * swing
    lower[:, 2] += side * 0.039 * swing
    spread = lower - shoulder
    direction = unit(np.column_stack((-spread[:, 1], spread[:, 0], np.zeros(len(swing)))))
    bend = (0.134 if fore else 0.241) + (0.142 if fore else 0.136) * swing
    bend -= 0.091 * (reach[:, 1] - (a[1] - d[1]))
    bend -= 0.093 * (reach[:, 0] ** 2)
    joint = shoulder + spread * ((a[1] - b[1]) / (a[1] - c[1]))
    joint += direction * ((-1.0 if fore else 1.0) * np.maximum(0.074, bend))[:, None]
    joint[:, 2] += side * 0.038
    return np.stack(
        (
            segment(a, b, shoulder, joint),
            segment(b, c, joint, lower),
            segment(c, d, lower, ankle),
            pad,
        ),
        axis=1,
    )


def neck_and_head(animal, t, cycle, body, ice):
    seed = tau * animal.phase
    juvenile = animal.variant >= 2
    nod = (
        (-0.032 if ice else 0.008)
        + 0.047 * np.sin(2.0 * cycle - 0.17)
        + 0.038 * np.cos(cycle + seed)
    )
    nod += 0.027 * np.sin(0.797 * t + seed) + 0.072 * animal.call
    nod += 0.054 * juvenile * np.sin(3.43 * t + seed)
    turn = -(0.087 + 0.106 * np.sin(0.763 * t + seed)) + 0.071 * np.sin(cycle - 0.7)
    if ice and animal.close and animal.variant == 0:
        # A glance toward the fire as the two travellers draw level.
        turn -= 0.207 * np.exp(-(((t - 1.773) / 0.951) ** 2))
        nod += 0.091 * np.sin(1.476 * t + 0.071)
        # The bull raises his head into the wind as the traveller turns
        # uphill. Keep the sweeping arc of ivory above the human profile.
        salute = ease(2.491, 4.113, t)
        nod += (0.607 - 0.177 * ease(4.391, 5.443, t)) * salute
        turn -= 0.076 * salute
    if animal.variant == 3:
        turn += 0.203 + 0.161 * np.sin(0.974 * t + seed)
    if animal.answer is not None:
        glance = np.exp(-(((t - animal.answer + 0.356) / 1.037) ** 2))
        # The calf looks up toward its mother. The lead bull turns out
        # from the line of march just before raising the tip of his trunk.
        nod += (0.161 if animal.variant == 3 else 0.094) * glance
        turn += (0.149 if animal.variant == 3 else -0.143) * glance
    roll = 0.033 * np.sin(cycle + seed) + 0.046 * np.sin(1.47 * t + seed)
    if ice and animal.close and animal.variant == 0:
        roll += 0.079 * np.exp(-(((t - 4.215) / 0.714) ** 2))
    orient = rotate(1, turn) @ rotate(2, nod) @ rotate(0, roll)
    return body @ affine(orient, (1.423, 2.633, 0.0))


def snout(animal, t, k, head, ice=False):
    """Forward kinematics, preserving the length of every muscular section."""
    seed = tau * animal.phase
    young = animal.variant == 3
    wave = np.sin(0.967 * t + seed)
    call = animal.call * (0.45 + 0.55 * np.cos(0.664 * t + seed))
    if animal.variant == 1 and animal.close:
        # A mother's low trumpet above the calf, then a slow recovery.
        call += 0.877 * np.exp(-(((t - 6.257) / 1.176) ** 2))
    if animal.variant == 0 and animal.close:
        call += 0.483 * np.exp(-(((t - 2.713) / 1.129) ** 2))
    if animal.answer is not None:
        call += (0.414 if young else 0.591) * np.exp(-(((t - animal.answer) / 1.171) ** 2))
    joint = map_point(head, SNOUT[0])
    result = []
    for i, base in enumerate(SNOUT):
        u = i / (len(SNOUT) - 1)
        # Drive the massive base from the skull. The prehensile end arrives
        # several beats later with an independent curl and a searching twist.
        theta = 0.123 * np.sin(k - 0.982 * u) + 0.088 * np.sin(k * 1.41 + seed - 2.27 * u)
        theta += 0.141 * wave + 0.077 * np.sin(t * 0.623 + seed) + 0.079 * young
        theta *= ease(0.0, 0.46, u)
        theta += 1.131 * call * ease(0.137, 0.812, u)
        theta += ease(0.51, 1.0, u) * (
            0.536 * np.sin(1.463 * t + seed - 1.921 * u) + 0.197 * np.sin(k * 1.871)
        )
        # The relaxed end unfurls as the heavy base swings. The adults
        # carry it much lower than the calf, which reaches up and out.
        theta += (young * 0.617 - 0.811 * (1.0 - young)) * ease(0.46, 1.0, u)
        if animal.close and animal.variant == 0:
            theta += 0.537 * np.sin(t * 1.63 + seed) * ease(0.131, 0.893, u)
            if ice:
                # The free end still hangs down when the skull lifts.
                theta -= 0.486 * ease(2.591, 4.319, t) * ease(0.071, 0.636, u)
        swing = (0.134 * np.cos(0.891 * k - 1.16 * u) + 0.068 * np.sin(0.872 * t + seed)) * ease(
            0.0, 0.563, u
        )
        swing -= young * 0.283 * ease(0.233, 0.727, u)
        r = head[:, :3, :3] @ rotate(0, swing) @ rotate(2, theta)
        result.append(affine(r, base, joint))
        if i + 1 < len(SNOUT):
            joint = joint + r @ (SNOUT[i + 1] - base)
    return np.stack(result, axis=1)


def bank_clearance(a, t, pose, kind, origin):
    """Lift the trunk, including its low bend, as the river bank rises."""
    cs, sn = cos(a.yaw), sin(a.yaw)
    for _ in range(3):
        centres = (pose[:, :, :3, :3] @ SNOUT[None, :, :, None])[..., 0] + pose[:, :, :3, 3]
        x, y, z = np.moveaxis(centres[:, 7:] * a.size, -1, 0)
        advance = x + a.pace * t[:, None]
        bed = land_height(a.x - origin + cs * advance + sn * z, a.z - sn * advance + cs * z, kind)
        if kind == "pond":
            bed = np.maximum(0.021, bed)
        lack = np.maximum(0.0, (bed - y) / a.size + 0.159).max(axis=1)
        if lack.max() < 0.002:
            break
        # A soft lead on the reflex keeps gravel-scale detail out of the pose.
        motion = gaussian_filter1d(maximum_filter1d(lack, 13), 4.0)
        reach = np.minimum(0.511, 1.187 * motion)
        pivot = centres[:, 0]
        lift = rotate(2, reach)
        pose[:, :, :3, 3] = pivot[:, None] + np.einsum(
            "nij,nkj->nki", lift, pose[:, :, :3, 3] - pivot[:, None]
        )
        pose[:, :, :3, :3] = lift[:, None] @ pose[:, :, :3, :3]


def sample(animal, t, kind, origin):
    """Local 37-joint skeleton. Each animal gets a distinct phase and stride."""
    ice = kind == "ice"
    cycle = animal.phase + t * animal.pace / (animal.stride * animal.size)
    k = cycle * tau
    seed = animal.phase * tau
    tracks = [footprint(animal, t, cycle, i, kind, origin) for i in range(4)]
    sway = balance(animal, np.column_stack([track[3] for track in tracks]))
    support = np.column_stack([track[1] for track in tracks])
    # Body follows the average of all four contact heights with small lag.
    levels = gaussian_filter1d(support, HZ * 0.256, axis=0, mode="nearest")
    tip = np.clip(0.411 * (levels[:, :2] - levels[:, 2:]).mean(axis=1), -0.133, 0.133)
    bank = np.clip(0.469 * (levels[:, 1::2] - levels[:, 0::2]).mean(axis=1), -0.093, 0.093)
    bob = 0.049 * np.sin(k * 2.0 + 0.637) + 0.009 * np.cos(k * 4.0) + 0.013 * np.cos(k + seed)
    shift = np.column_stack(
        [
            0.039 * np.sin(2.0 * k + 0.29),
            levels.mean(axis=1) + bob,
            sway + 0.014 * np.cos(k + seed),
        ]
    )
    axes = (
        rotate(0, bank - 0.359 * sway + 0.021 * np.cos(k + 0.234))
        @ rotate(1, 0.047 * np.sin(k + 0.179))
        @ rotate(2, tip + 0.021 * np.sin(k * 2.0 + 0.21))
    )
    pivot = v([0.0, 1.924, 0.0])
    body = affine(axes, pivot, shift + pivot)
    head = neck_and_head(animal, t, k, body, ice)
    result = np.empty((len(t), COUNT, 4, 4), dtype="f")
    result[:, BODY] = body
    result[:, HEAD] = head
    for side, slot in ((1.0, LEFT_EAR), (-1.0, RIGHT_EAR)):
        phase = seed + side * 0.263
        fan = 0.164 * np.sin(1.373 * k + phase) + 0.103 * np.cos(1.37 * t + phase)
        # A quick double flap, with asynchronous recovery on either side.
        flick = np.maximum(0.0, np.cos(1.941 * t + phase)) ** 3
        fan += flick * (0.243 + 0.093 * np.sin(9.71 * t + phase))
        if animal.answer is not None:
            fan += 0.181 * np.exp(-(((t - animal.answer + 0.147 * side) / 0.837) ** 2))
        if ice:
            fan *= 0.424
        fan += 0.146
        hinge = rotate(1, fan * side) @ rotate(0, -0.116 * np.sin(k + side * 0.391) * side)
        result[:, slot] = head @ affine(hinge, (1.836, 2.627, 0.539 * side))
    tailwave = 0.314 * np.sin(k + 0.54) + 0.239 * np.sin(1.737 * t + seed)
    extension = -0.103 + 0.174 * np.cos(k * 1.467 + seed)
    if not ice and animal.close and animal.variant == 0:
        # A flick along the rear flank clears the raised hand in profile.
        extension += 0.191 * np.exp(-(((t - 17.984) / 0.633) ** 2))
    tail = body @ affine(
        rotate(0, tailwave) @ rotate(2, extension), (-1.714, 2.242 if ice else 2.532, 0.0)
    )
    result[:, TAIL] = tail
    result[:, BRUSH] = tail @ affine(
        rotate(0, 0.381 * np.cos(k - 0.784)) @ rotate(2, 0.214 * np.sin(2.911 * t + seed)),
        (-2.101, 1.433, 0.047),
    )
    closed = np.maximum(0.0, np.cos(t * 1.691 + seed)) ** 154
    lid = np.broadcast_to(I, (len(t), 4, 4)).copy()
    lid[:, 1, 3] = -0.064 * closed
    lid[:, 0, 3] = 0.006 * closed
    result[:, BLINK] = head @ lid
    for i, (pad, _support, swing, f) in enumerate(tracks):
        first = LEG + i * 4
        result[:, first : first + 4] = load_leg(animal, i, body, pad, swing, f)
    result[:, NOSE:] = snout(animal, t, k, head, ice)
    if animal.close:
        bank_clearance(animal, t, result[:, NOSE:], kind, origin)
    return result


def ford(s, animals, t, poses):
    """Throw drops from the pad only when it lands below the waterline."""
    from score import step, travel

    rng = np.random.default_rng(4332)
    drops = Shape(
        [[0.0, 1.3, -0.17], [0.0, -0.7, 0.76], [0.913, -0.61, -0.58], [-1.0, -0.51, -0.467]],
        [[0, 1, 2], [0, 2, 3], [0, 3, 1], [1, 3, 2]],
    )
    water = mat("accbda", 0.226, 0.146, 0.271, 0.013, 421)
    for j, a in enumerate(animals):
        if not a.close:
            continue
        cycle = a.phase + t * a.pace / (a.stride * a.size)
        for i, (rest, side) in enumerate(LEGS):
            (events,) = np.nonzero(np.diff(np.floor(cycle + PHASE[i])) > 0.0)
            for k in events + 1:
                pad = v((rest[-1, 0], 0.0, side * a.tracks, 1.0))
                centre = a.transform(t[k]) @ poses[k, j, LEG + 4 * i + 3] @ pad
                if centre[1] > -0.021 or abs(centre[0] - travel(t[k]) + travel(0.0)) > 6.36:
                    continue
                n = 172
                direction = rng.uniform(-np.pi, np.pi, n)
                outward = np.column_stack([np.cos(direction), np.zeros(n), np.sin(direction)])
                radius = a.size * rng.uniform(0.193, 0.293, (n, 1))
                pos = centre[:3] + radius * outward
                pos[:, 1] = 0.019
                start = step(t[k]) + rng.uniform(-0.041, 0.171, n)
                velocity = outward * rng.uniform(0.31, 1.53, (n, 1))
                velocity[:, 1] = rng.uniform(0.53, 2.444, n) * a.size**0.41
                size = rng.uniform(0.0019, 0.011, (n, 1)) * v([1.0, 1.43, 0.88])
                s.add(drops, series(pos, size), water, extra=np.column_stack([velocity, start]))


def animate(s, animals, kind, origin):
    """Pack shared dynamic transforms once, independently of mesh batching.

    Scene.finalize sorts instances by mesh identity. Resolve the header index
    from that final ordering before the first exposure, then update the palette
    with one contiguous interpolation per shutter sample.
    """
    ice = kind == "ice"
    low, high = {"pond": (-0.9, 29.3), "savanna": (6.39, 29.3), "ice": (-1.37, 6.51)}[kind]
    t = np.arange(floor(low * HZ), int(high * HZ) + 2) / HZ
    # Array axes are time, animal, joint, and the column-major GPU transform.
    samples = np.stack([sample(a, t, kind, origin) for a in animals], axis=1)
    if kind == "pond":
        ford(s, animals, t[t < 9.3], samples)
    samples = samples.reshape(len(t), -1, 4, 4).transpose(0, 1, 3, 2).copy()
    count = len(animals) * COUNT
    marker = Shape([[0.0, 0.0, 0.0]], [[0, 0, 0]], [[0.0, 1.0, 0.0]])
    s.add(marker, np.broadcast_to(I, (count, 4, 4)), mat("000000", kind=439), parent=0)
    # Pad centres are also used by the soil shader for a soft contact beneath
    # these heavy feet. Their coordinates are those of the rendered instants.
    close = [(i, a) for i, a in enumerate(animals) if a.close]
    toes = v([[p[-1, 0], 0.0, a.tracks * side, 1.0] for _, a in close for p, side in LEGS])
    pad_ids = [i * COUNT + LEG + 4 * k + 3 for i, _ in close for k in range(4)]
    magnitude = v([a.size for _, a in close for _ in LEGS])
    region = None

    def apply(c, records, base):
        nonlocal region
        if region is None:
            tags = base[:, 5, 3]
            (idx,) = np.nonzero(tags == 439)
            if len(idx) != count or idx[-1] - idx[0] != count - 1:
                raise ValueError("Non-contiguous herd joint records")
            region = slice(int(idx[0]), int(idx[-1]) + 1)
            skinned = (tags >= 431) & (tags <= 438)
            base[skinned, 7, 0] = idx[0] + COUNT * base[skinned, 7, 0]
            ground = np.isin(tags, (410.0, 411.0, 420.0))
            base[ground, 6, 2:4] = (idx[0], len(toes))
            records[ground, 6, 2:4] = base[ground, 6, 2:4]
            records[skinned, 7, 0] = base[skinned, 7, 0]
        now = c.local if ice else c.t
        u = np.clip((now - t[0]) * HZ, 0.0, len(t) - 1.001)
        i = int(u)
        joints = records[region, :4]
        joints[:] = samples[i] + np.float32(u - i) * (samples[i + 1] - samples[i])
        m = np.repeat(v([a.transform(now) for _, a in close]), 4, axis=0)
        local = np.einsum("ni,nij->nj", toes, joints[pad_ids])
        contact = records[region.start : region.start + len(toes), 7]
        contact[:, :3] = np.einsum("nij,nj->ni", m[:, :3], local)
        contact[:, 0] -= c.distance + origin
        contact[:, 3] = magnitude

    s.events.append(apply)
