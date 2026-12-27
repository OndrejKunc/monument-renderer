"""Paired silver fountains, with smaller, softer crowns beyond the skyline.

Positions are in metres, velocities and accelerations in world units. Gold
afterglow is emitted along each actual curved path. No sprite cards.
"""

from form import *
from etoile_square import COMETS
from embers import spray

VOLLEYS = (78.491, 79.309, 81.631, 82.937)
CROWNS = (
    (-51.31, 46.317, -41.37, 78.479, 16.91),
    (59.713, 52.711, -57.93, 78.717, 17.41),
    (37.141, 58.331, -33.19, 79.296, 19.37),
    (-67.117, 47.331, -63.77, 79.417, 21.11),
    (81.693, 51.117, -71.73, 80.833, 17.73),
    (-53.173, 53.617, -41.91, 81.619, 22.17),
    (51.713, 44.417, -38.7, 81.731, 19.41),
    (-97.731, 51.713, -49.91, 82.837, 18.79),
)


def fireflower(s, centre, t, speed, seed, colour, size=0.11, rays=97):
    """Emit the persistent cores, then small coasting sparks shed by each.

    A quadratic approximation to drag is adequate over a core's short burn.
    The dimmer fragments inherit the same velocity field and lose momentum
    rapidly. No part of a trace is lit ahead of the travelling core.
    """
    rng = np.random.default_rng(seed)
    birth = t + rng.uniform(-0.011, 0.029, (rays, 1))
    centre = v(centre)
    tend = rng.uniform(0.813, 1.193, (rays, 1))
    yaw = rng.uniform(-pi, pi)
    index = np.arange(rays)
    h = (index + rng.uniform(0.03, 0.97, rays)) * 2.0 / rays - 1.0
    r = np.sqrt(1.0 - h * h)
    a = yaw + index * 2.399963 + rng.normal(0.0, 0.081, rays)
    up = v([0.217, 1.431, -0.393])
    gravity = v([0.0, -9.81, 0.0])
    direction = v(np.c_[r * np.cos(a), h, r * np.sin(a)])
    launch = direction * speed * rng.uniform(0.779, 1.071, (rays, 1)) + up
    drag = -0.614 * launch + gravity
    hot = spray(
        s,
        rays,
        at=t,
        pos=centre,
        spread=(0.021, 0.021, 0.021),
        color=colour,
        r=size,
        mode=3,
        seed=seed,
        span=0.021,
    )
    hot[:, 3] = birth[:, 0]
    hot[:, 4:7] = launch
    hot[:, 7] = tend[:, 0]
    hot[:, 11] = size * rng.uniform(0.711, 1.17, rays)
    hot[:, 12:15] = drag
    hot[:, 8:11] *= rng.uniform(1.717, 2.411, (rays, 1))
    # Tail particles arise along the core path. Each flies independently
    # from that moment on and inherits the local velocity of the hot core.
    steps = 21
    by = np.repeat(index, steps)
    x = (np.tile(np.arange(steps), rays)[:, None] + rng.random((len(by), 1))) / steps
    age = tend[by] * x * 0.791
    point = centre + age * (launch[by] + 0.5 * age * drag[by])
    speed0 = launch[by] + age * drag[by]
    tail = spray(s, len(by), at=t, mode=3, r=size * 0.65, life=0.397, seed=seed + 17)
    tail[:, :3] = point
    tail[:, 3] = (birth[by] + age)[:, 0]
    tail[:, 4:7] = speed0 * rng.uniform(0.117, 0.441, (len(by), 1)) + rng.normal(
        0.0, 0.271, point.shape
    )
    tail[:, 7] = rng.uniform(0.217, 0.57, len(by)) * (1.0 - 0.41 * x[:, 0])
    tail[:, 8:11] = hot[by, 8:11] * rng.uniform(0.083, 0.471, (len(by), 1)) * (1.0 - 0.671 * x)
    tail[:, 11] = size * rng.uniform(0.337, 0.941, len(by))
    tail[:, 12:15] = gravity - 0.51 * tail[:, 4:7]


def stage_comets(s):
    # The five pairs fire from the actual nozzle mouths. Outward drift is
    # limited to the empty stone apron well inside the public barrier.
    rng = np.random.default_rng(349)
    for k, t in enumerate(VOLLEYS):
        for i, p in enumerate(COMETS):
            pair = i // 2
            sign = np.sign(p[0])
            strength = (0.876, 1.17, 1.071, 0.743)[k]
            start = t + 0.029 * pair
            count = 153
            v0 = 17.131 + 1.013 * pair
            core = (31.941, 17.361, 4.413) if k % 2 == 0 else (27.331, 19.361, 9.731)
            q = spray(
                s,
                count,
                at=start,
                pos=p,
                spread=(0.033, 0.0, 0.033),
                g=(0.471, -14.53, -0.497),
                color=core,
                r=0.053,
                life=1.073,
                mode=3,
                seed=1133 + i + 27 * k,
                span=0.291,
            )
            q[:, 4] = sign * np.clip(rng.normal(1.693 + 0.373 * pair, 0.873, count), 0.217, 4.31)
            q[:, 5] = np.clip(rng.normal(v0, 3.717, count) * strength, 8.771, 28.131)
            q[:, 6] = rng.normal(-0.731 + 0.27 * pair, 1.037, count)
            q[:, 7] = np.minimum(q[:, 7], 0.117 * q[:, 5])
            q[:, 11] = np.clip(q[:, 11], 0.014, 0.097)
            q[:19, 5] *= 0.411
            q[:19, 7] *= 0.43
            q[:19, 11] *= 1.417


def illumination(s, mode):
    if mode == "arch":
        return
    stage_comets(s)
    for j, (x, y, z, t, speed) in enumerate(CROWNS):
        colour = ((24.1, 14.611, 4.17), (17.411, 18.11, 21.337), (28.1, 13.61, 3.617))[j % 3]
        fireflower(s, (x, y, z), t, speed, 1711 + j, colour, 0.117, 101 + j % 3 * 13)
