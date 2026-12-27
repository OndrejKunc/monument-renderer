"""Fixed flagstaffs and the standards held in the torchlit procession."""

from form import *
from etoile_boulevard import SQ, SIDEWALK, PAVE, rays, PEWTER, LEAF, RIVET
from etoile_stone import rods, dress
from abbey_vigil import LOWER, UPPER, POST_AXIS, walker
from etoile_procession import reduce_shape

# Codes select the already shared heraldry palette. All national flags here
# have a pattern reproducible using the actual divisions of the fabric.
ORDER = (3, 8, 2, 6, 10, 7, 9, 16, 4, 14, 15, 12, 11, 17, 5)
RATIO = {
    2: 5 / 3.0,
    5: 1.6,
    6: 1.6,
    7: 18 / 11.0,
    9: 37 / 28.0,
    10: 2.0,
    14: 1.5,
    15: 1.5,
    17: 15 / 13.0,
}


def weave(s, q, h, height, code, phase, level):
    w = RATIO.get(code, 1.5) * h
    pigment = mat("103878", 0.043, 0.55, 0.0, 0.141, 7, code, phase)
    m = q @ T(w * 0.5, height - h * 0.5, 0.0) @ S(w, h, h)
    res = ((91, 61), (44, 31), (24, 17), (14, 9))[level]
    s.add(panel(*res), m, pigment, extra=(0.0, 0.0, 0.0, 277.0))


def hydraulic(s, base, h=2.89, top=9.41, code=0, phase=0.0, level=1):
    r = 0.043
    q = base @ T(x=r)
    weave(s, q, h, top, code, phase, level)
    # Counterweighted cast base, joint, safety rail and the two hoist ropes.
    s.add(
        lathe(
            [
                (0.0, 0.0),
                (0.467, 0.0),
                (0.471, 0.069),
                (0.417, 0.109),
                (0.377, 0.117),
                (0.337, 0.231),
                (0.244, 0.251),
                (0.117, 0.477),
                (0.103, 0.619),
                (0.0, 0.641),
            ],
            15,
        ),
        base,
        PEWTER,
    )
    s.add(drum(10, 0.0), base @ T(y=0.531 * top) @ S(r, 1.062 * top, r), RIVET)
    s.add(wheel(0.819, 11), base @ T(y=0.621) @ S(0.11, 0.091, 0.11), LEAF)
    s.add(wheel(0.817, 10), base @ T(y=1.41) @ S(0.069, 1.711, 0.069), PEWTER)
    s.add(ball(11, 6), base @ T(y=1.067 * top) @ S(0.113, 0.173, 0.113), LEAF)
    s.add(drum(10, 0.0), base @ T(y=1.049 * top) @ S(0.097, 0.107, 0.097), RIVET)
    rods(s, base, (-0.153, 0.519, 0.0), (-0.081, 1.044 * top, 0.0), 0.011, RIVET, 5)
    rods(s, base, (-0.097, 0.517, 0.0), (-0.097, 1.043 * top, 0.0), 0.013, PEWTER, 5)
    for k in (0.0, 0.249, 0.511, 0.751, 1.0):
        m = base @ T(y=top - k * h)
        s.add(drum(12, 0.0), m @ S(0.064, 0.037, 0.064), LEAF)
        if level < 2:
            s.add(rim(0.113, 12, 5), m @ S(0.067), LEAF)


def positions():
    # Keep a generous corridor directly in front of the inscription and
    # vertical flag. All poles are secured in the clear strip behind the chain.
    for j in range(24):
        theta = (j + 0.5) * tau / 24.0
        if abs(sin(theta)) < 0.179:
            continue
        x, z = 42.47 * sin(theta), 42.47 * cos(theta)
        code = ORDER[(j + 3) % len(ORDER)]
        if j in (1, 9, 15, 21):
            code = 0
        if j == 22:
            code = 3
        if j == 2:
            code = 8
        if j == 20:
            code = 6
        if j == 3:
            code = 4
        yield T(x, SQ, z) @ Y(0.227 + 0.211 * sin(j * 2.731)), 2.767, 8.911, code, 1.533 * j
    for i, road in enumerate(rays()):
        for k in (-1, 1):
            count = 3 if i in (0, 6) else 1
            for j in range(count):
                x = k * (road.wide - 0.869)
                z = 89.317 + 11.371 * j
                point = road.position(z, x, PAVE - 0.011)
                code = ORDER[(2 * i + j + 3 + k) % len(ORDER)]
                if i == 0:
                    code = (6, 4, 0)[j] if k == -1 else (3, 8, 0)[j]
                if i in (1, 3, 7, 9) and k == 1:
                    code = 0
                height = 11.341 if i == 0 else 8.731
                yield (
                    T(point) @ Y(0.217 + 0.149 * sin(1.37 * i + j + k)),
                    3.53 if i == 0 else 2.441,
                    height,
                    code,
                    1.37 * i + 0.71 * j + k,
                )


def procession_flags(s, mode):
    for frame, h, top, code, phase in positions():
        x, _, z = frame[:3, 3]
        if mode == "arch" and z > 23.0:
            continue
        if mode == "people" and z > 88.0:
            continue
        if mode == "high":
            level = 2
        elif z > 23.0 and abs(x) < 31.0:
            level = 0
        elif z > -0.5:
            level = 1
        else:
            level = 2
        hydraulic(s, frame, h, top, code, phase, level)


def hand_flags(s, positions, sizes, bearings, seed):
    """Two-point grip. Pole, both hands and the boundary of the fabric
    turn about one common frame, so neither the pole nor cloth can drift.
    """
    from abbey_vigil import dress_group

    rng = np.random.default_rng(seed)
    prev = s.parent
    for j, (pos, h, yaw) in enumerate(zip(positions, sizes, bearings)):
        p = T(pos) @ Y(yaw) @ S(h)
        phase = rng.uniform(-pi, pi)
        code = 0 if j % 3 == 0 else ORDER[(7 * j + 5) % len(ORDER)]
        size = rng.uniform(0.617, 0.984)

        def sway(c, p=p, phase=phase):
            d = c.t - 76.77
            weight = sin(d * 2.371 + phase)
            return p @ Z(0.049 * weight) @ X(-0.033 + 0.023 * cos(d * 3.13 + phase))

        s.under(s.group(sway, prev))
        dress_group(s, 1 if seed == 112 and pos[2] > 57.0 else 0, j % 8, I[None], rng, True)
        # Local Y is the line through the centres of both curled palms.
        across = Y(0.331 - yaw)[:3, 0]
        u = unit(across - POST_AXIS * np.dot(across, POST_AXIS))
        m = T(LOWER - 0.529 * POST_AXIS)
        m[:3, :3] = np.column_stack([u, POST_AXIS, np.cross(u, POST_AXIS)])
        top = 2.579 + size * 0.59
        rods(s, m, (0.0, 0.0, 0.0), (0.0, top + 0.079, 0.0), 0.017, PEWTER, 7)
        weave(s, m @ T(x=0.017), size, top, code, phase, 2 if seed == 112 else 3)
        s.add(ball(7, 4), m @ T(y=top + 0.081) @ S(0.047), LEAF)
        s.under(prev)
