"""Walking Still • articulated machine hands and a sliding grip.

The same proximal, intermediate and distal hinges are used on both hands.
At the bridge they curl around a 42 mm rail. In the grass the fan opens
again, with each digit lagging the one beside it by a few frames.
"""

from functools import lru_cache
from math import pi, sin, cos

import numpy as np

from monument.geometry import ball, drum, join, ribbon, cube
from monument.space import T, S, X, Y, Z, smooth, v
from walker_form import PALM, OTHER, side
from walker_mesh import rings
from walker_gear import Fittings
from walker_pose import mix, rx, rz, window, xyz


# Index to little finger, measured along the palm frame.
KNUCKLES = [(0.031, -0.081), (0.01, -0.085), (-0.011, -0.081), (-0.031, -0.076)]
LENGTHS = [
    (0.041, 0.026, 0.021),
    (0.045, 0.028, 0.022),
    (0.042, 0.027, 0.02),
    (0.036, 0.022, 0.018),
]


def local(at, orient):
    matrix = T(at)
    matrix[:3, :3] = orient
    return matrix


@lru_cache(maxsize=24)
def motion(p, k):
    """Populate one palette of fifteen independently mounted rigid links."""
    t, rail = p.clock, p.rail if k < 0 else 0.0
    root, basis, curl, opposition = p.palms[k]
    palm = local(root, basis)
    bones = [palm]
    shade = p.shade if k > 0 else 0.0
    for i, ((x, y), lengths) in enumerate(zip(KNUCKLES, LENGTHS)):
        # No lateral rake on the grasped cylinder. The little finger closes
        # first and opens last, even when the heel is reversing direction.
        reach = window(t, 120.23, 121.02, 123.02, 123.67) if k < 0 else 0.0
        flex = curl * (0.73 + 0.139 * i) + 0.029 * sin(t * 3.71 - i)
        flex = mix(flex, 0.038 + 0.026 * i, reach)
        # Three phalanges sweep the same circular arc with small variations
        # in total reach. Their pads touch the side and underside of the bar.
        pitch = (0.94 * flex, 1.171 * flex, 0.736 * flex)
        # Tangencies to a 21 mm cylinder at each link's physical pad radius.
        clamp = (
            (1.491, 0.566, 1.062),
            (1.604, 0.55, 1.21),
            (1.492, 0.603, 1.101),
            (1.362, 0.569, 0.776),
        )[i]
        rake = ((1.38 - i) * 0.077 + 0.019 * sin(2.1 * t + i)) * (1.0 - reach)
        rake += shade * (0.047 * (1 - i) - 0.014)
        orientation = basis @ rz(rake)
        joint = root + basis @ v([x, y, 0.0])
        for j, length in enumerate(lengths):
            delay = 0.059 * j + 0.009 * (3 - i)
            release = 0.059 * j - 0.008 * i
            hold = (
                window(t, 121.308 + delay, 121.471 + delay, 122.429 - release, 122.592 - release)
                if k < 0
                else 0.0
            )
            angle = mix(pitch[j], clamp[j], hold)
            orientation = orientation @ rx(angle * k)
            bones.append(local(joint, orientation))
            joint = joint - orientation[:, 1] * length

    # Thumb opposition is offset from the line of the four other MCPs,
    # leaving a natural gap between its first metacarpal and the index.
    joint = root + basis @ v([0.026, -0.024 + 0.009 * rail, -(0.008 + 0.011 * rail) * k])
    thumb = basis @ rz(mix(0.71 + opposition * 0.17, 1.214, rail))
    free = window(t, 121.054, 121.297, 121.343, 121.465) + window(
        t, 122.464, 122.586, 122.722, 122.878
    )
    for j, length in enumerate((0.038, 0.029, 0.022)):
        angle = mix([0.411, 0.413, 0.357][j], [0.937, 0.314, 1.003][j], rail)
        angle += free * 0.617 * (k < 0) * (j == 0)
        yaw = mix([0.0, -0.349, -0.39][j], [0.0, -0.737, -0.817][j], rail)
        thumb = thumb @ rz(yaw) @ rx(angle * k)
        bones.append(local(joint, thumb))
        joint = joint - thumb[:, 1] * length
    return bones


def mounted(g, actor, k, index):
    """The oldest organic fingertip is replaced first. A closed bearing
    disappears into a joint before the next phalanx has to carry load.
    """
    base = 116.44 if k > 0 else 118.64
    if not index:
        start = base + 0.199
    elif index >= 13:
        start = base + 0.145 + 0.058 * (15 - index)
    else:
        start = base - 0.113 + 0.091 * (2 - (index - 1) % 3) + 0.011 * ((index - 1) // 3)

    def locate(p, c):
        if c.t < start:
            return T(0, -50, 0)
        q = motion(p, k)[index]
        if c.t >= start + 0.152:
            return q
        width = max(0.001, smooth(start, start + 0.152, c.t))
        return q @ S(width, 1.0 if index else width, width)

    for surface, pieces in g.parts.items():
        actor.rigid(join(*pieces), surface, locate)


def link(actor, f, k, index, length, wide, terminal):
    """Each rotary joint straddles the next. A flexor opposite the
    extensor crosses the pin, with a textured rubber pad on the last link.
    """
    g = Fittings(actor, PALM)
    r = wide
    x_axis = Z(pi / 2)
    g.disk([0.0, -0.001, 0.0], 0.789 * r, 1.654 * r, f.black, x_axis, 17)
    for sign in (-1, 1):
        for d, w, s, m in [
            (0.747, 0.68, 0.197, f.steel),
            (0.843, 0.537, 0.177, f.copper),
            (0.932, 0.392, 0.081, f.black),
            (0.991, 0.243, 0.141, f.silver),
        ]:
            g.disk([sign * r * d, -0.001, 0.0], w * r, s * r, m, x_axis, 11 if w > 0.25 else 6)
        g.bar(
            [r * 0.59 * sign, -0.002, 0.0],
            [r * 0.488 * sign, -length + 0.002, -0.0013 * k],
            r * 0.252,
            f.carbon,
            8,
        )
        g.bar(
            [r * 0.652 * sign, -0.003, 0.0026 * k],
            [r * 0.46 * sign, -length + 0.004, 0.0028 * k],
            r * 0.083,
            f.silver if sign > 0 else f.gold,
            6,
        )
    g.bar([0.0, -0.003, 0.0], [0.0, -length + 0.003, 0.0], r * 0.253, f.black, 8)
    g.disk([0.0, -0.4 * length, 0.0], r * 0.373, 0.41 * length, f.steel, n=11)
    g.disk([0.0, -0.28 * length, 0.0], r * 0.421, 0.0017, f.gold, n=11)
    g.cable(
        [
            [0.0, -0.002, 0.43 * k * r],
            [0.0, -0.009, 0.72 * k * r],
            [0.0, -length + 0.003, 0.61 * k * r],
            [0.0, -length, 0.33 * k * r],
        ],
        0.00134,
        f.copper,
        6,
    )
    g.box(
        [0.0, -0.626 * length, -0.488 * k * r],
        (r * 1.164, length * 0.541, 0.496 * r),
        f.black,
        bevel=0.22,
    )
    if terminal:
        g.mesh(
            ball(16, 10),
            f.black,
            T(0, -length * 0.832, -k * r * 0.154) @ S(0.806 * r, 0.81 * r, 0.706 * r),
        )
        g.box(
            [0.0, -0.671 * length, 0.563 * k * r],
            (r * 1.221, length * 0.51, 0.326 * r),
            f.ceramic,
            bevel=0.229,
        )
    mounted(g, actor, k, index)


def articulated(actor, f, k):
    """Separate metacarpals surround a small fan of hydraulic tendons.
    Preserve the gap at each web and the arc of the thumb saddle.
    """
    from walker_machine import curve

    g = Fittings(actor, PALM)
    g.stud((0, 0, 0), 0.021, f.black, 20)
    g.disk((0, -0.013, 0.0), 0.024, 0.012, f.steel)
    g.hoop((0, -0.016, 0.0), 0.024, 0.0017, f.gold)
    g.disk([0.0, -0.023, 0.0], 0.021, 0.009, f.carbon)
    g.hoop([0.0, -0.025, 0.0], 0.02, 0.0015, f.copper)
    for j, (x, y) in enumerate(KNUCKLES):
        at = [x, y, 0.0]
        g.bar([0.42 * x, -0.018, 0.003 * k], at, 0.0056, f.carbon)
        g.bar([0.34 * x, -0.024, -0.008 * k], [x, y + 0.004, -0.006 * k], 0.0023, f.silver)
        g.disk([x, y + 0.007, 0.0], 0.0079, 0.013, f.steel, Z(pi / 2), 14)
        g.box([x, y + 0.012, -0.006 * k], (0.012, 0.017, 0.007), f.black, bevel=0.228)
        g.disk([x, y + 0.007, 0.009 * k], 0.0042, 0.003, f.gold, X(pi / 2), 11)
        g.disk([x, y + 0.007, 0.011 * k], 0.0022, 0.003, f.black, X(pi / 2), 6)
        for i, col in enumerate((f.copper, f.silver, f.gold)):
            q = curve(
                [
                    [0.274 * x, -0.004, 0.021 * k],
                    [0.531 * x, -0.026, 0.018 * k],
                    [0.833 * x, -0.047, 0.012 * k],
                    [x, y + 0.012, 0.007 * k],
                ],
                13,
            )
            g.cable(q + [(i - 1) * 0.0027, 0.0, 0.0], 0.00116, col, 6)
        g.cable(
            curve(
                [
                    [0.62 * x, -0.012, -0.012 * k],
                    [0.79 * x, -0.036, -0.007 * k],
                    [x, y + 0.004, -0.011 * k],
                ],
                13,
            ),
            0.0014,
            f.copper,
            6,
        )
    for direction in (-1, 1):
        g.bar(
            [0.024 * direction, -0.018, 0.0],
            [0.032 * direction, -0.062, 0.003 * k],
            0.0032,
            f.steel,
        )
        g.stud([0.024 * direction, -0.021, 0.0], 0.0072, f.black, 11)
    g.bar([0.0, -0.018, 0.0], [0.026, -0.023, -0.014 * k], 0.0084, f.steel)
    g.stud([0.026, -0.021, -0.014 * k], 0.0091, f.black, 13)
    for depth, r, m in [
        (0.019, 0.011, f.black),
        (0.022, 0.0084, f.steel),
        (0.024, 0.0071, f.gold),
        (0.026, 0.0055, f.black),
        (0.027, 0.0029, f.blue),
    ]:
        g.disk([0.0, -0.024, depth * k], r, 0.003, m, X(pi / 2), 19)
    mounted(g, actor, k, 0)
    for i, lengths in enumerate(LENGTHS):
        for j, length in enumerate(lengths):
            width = (0.0092 if i != 3 else 0.0082) * (1.0 - 0.079 * j)
            link(actor, f, k, 1 + i * 3 + j, length, width, j == 2)
    for j, length in enumerate((0.038, 0.029, 0.022)):
        link(actor, f, k, 13 + j, length, 0.0115 * (1.0 - 0.082 * j), j == 2)
