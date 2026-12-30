"""An eagle rides the air coming over the ridge.

Local X points forward. The tail fans behind the body. The primaries
separate towards their tips while the secondaries overlap to carry lift.
"""

from functools import lru_cache
from math import atan, cos, sin, tau

import numpy as np
from monument.geometry import ball, join, mat, ribbon, surface
from monument.space import S, T, X, Y, Z, smooth
from score import BY_NAME, travel


ANCHOR = travel(45.0) - travel(BY_NAME["fields"].time)
RADIUS = 21.5
RATE = 0.59


def glide(t):
    """Bank into a thermal, then drop below the line of the pass."""
    d = t - 45.0
    # After one turn drift away instead of repeating the arc over the field.
    a = min(d, 4.23)
    coasting = max(d - a, 0.0) * RADIUS * RATE
    yaw = 0.54 - RATE * a
    x = 10.0 + RADIUS * (sin(0.54) - sin(yaw)) + cos(yaw) * coasting
    z = -8.7 + RADIUS * (cos(yaw) - cos(0.54)) + sin(yaw) * coasting
    h = 2.16 + 1.23 * d - 0.412 * d * d
    roll = atan(RADIUS * RATE * RATE / 9.81)
    roll = roll * (1.0 - smooth(3.63, 4.79, d)) + 0.089 * sin(2.46 * d - 0.4)
    # The ridge lift carries it back out over the cloud bank.
    lift = max(0.0, d - 4.1)
    dip = max(0.0, d - 2.19)
    h += 2.06 * lift * lift - 0.231 * dip * dip
    pitch = atan((1.23 - 0.824 * d + 4.12 * lift - 0.462 * dip) / (RATE * RADIUS))
    return T(ANCHOR + x, h, z) @ Y(-yaw) @ Z(pitch) @ X(-roll)


def vane(root, tip, radius, cupping):
    """A cambered vane with a curved rachis and a notched trailing edge."""
    s = np.linspace(0.0, 1.0, 19)[:, None]
    u = np.linspace(-1.0, 1.0, 7)[None, :]
    x, y, z = root
    a, b, c = tip
    span = np.hypot(a - x, c - z)
    w = radius * (0.07 + 0.93 * np.sin(np.pi * s**1.19) ** 0.47)
    edge = u * w * (1.0 + 0.267 * u)
    fall = np.sin(np.pi * s)
    xx = x + (a - x) * s + edge * (c - z) / span
    zz = z + (c - z) * s - edge * (a - x) / span
    yy = y + (b - y) * s + cupping * fall - 0.17 * u * u * w
    return surface(xx, yy, zz)


@lru_cache(maxsize=1)
def wing():
    # Shoulder, elbow and wrist taper into the thumb. End each section
    # inside its neighbour so the silhouettes stay closed in a downstroke.
    z = np.linspace(0.0, 0.781, 42)[:, None]
    front = np.interp(
        z, [0.0, 0.26, 0.46, 0.61, 0.702, 0.781], [0.131, 0.079, 0.12, 0.19, 0.132, 0.047]
    )
    back = np.interp(z, [0.0, 0.22, 0.59, 0.78], [-0.103, -0.168, -0.112, -0.047])
    u = np.linspace(0.0, tau, 22, endpoint=False)[None, :]
    x = front + (0.5 + 0.5 * np.cos(u)) * (back - front)
    h = 0.033 + 0.079 * z + 0.026 * np.sin(z * 5.81)
    y = h + (0.041 - 0.036 * z) * np.sin(u) - 0.017 * np.cos(u)
    arm = surface(x, y, z, closed=True)
    plates = []
    for j in range(17):
        q = j / 16
        s = 0.052 + 0.557 * q
        end = -0.193 - 0.047 * np.sin(3.37 * q) - 0.073 * q
        plates.append(
            vane(
                (0.014, 0.042 + 0.065 * q, s), (end, 0.007 + 0.041 * q, s + 0.133 * q), 0.033, 0.013
            )
        )
    # Each outer quill splits clear of the next. The outer hand turns
    # up into the stream. Their unequal tips break the leading silhouette.
    for j, (end, span) in enumerate(
        (
            (-0.302, 0.816),
            (-0.302, 0.892),
            (-0.276, 0.962),
            (-0.229, 1.038),
            (-0.158, 1.09),
            (-0.079, 1.122),
            (0.018, 1.115),
            (0.097, 1.064),
            (0.149, 0.965),
            (0.181, 0.831),
        )
    ):
        q = j / 9
        plates.append(
            vane(
                (-0.063 + 0.206 * q, 0.071 + 0.006 * j, 0.51 + 0.169 * q),
                (end, 0.058 + 0.155 * q + 0.016 * sin(j * 0.64), span),
                0.047 - 0.013 * q,
                -0.031,
            )
        )
    return arm, join(*plates)


def stroke(t, side):
    # A shallow correction during the bank, then a kick into the glide.
    u = t - 44.69
    effort = (smooth(0.0, 0.167, u) - smooth(0.42, 0.748, u)) + 0.51 * (
        smooth(1.33, 1.49, u) - smooth(1.72, 1.997, u)
    )
    tip = 0.087 + 0.061 * sin(4.91 * u + 0.36 * side) + effort * 0.488 * sin(9.73 * u - 0.29)
    return (
        T(0.0, 0.026, 0.057 * side)
        @ X(-side * tip)
        @ T(0.0, -0.026, -0.057 * side)
        @ S(1.0, 1.0, side)
    )


def raptor(s):
    walnut = mat("34231b", 0.01, 0.739, wear=0.16)
    primaries = mat("221e1c", 0.0, 0.78, wear=0.183)
    rufous = mat("945631", 0.03, 0.59, wear=0.127)
    torso = ball(28, 16).place(S(0.243, 0.087, 0.089))
    nape = ball(21, 13).place(T(0.17, 0.037, 0.0) @ S(0.11, 0.062, 0.059))
    beak = ribbon(
        [[0.247, 0.047, 0.0], [0.277, 0.044, 0.0], [0.307, 0.039, 0.0], [0.319, 0.008, 0.0]],
        [0.024, 0.025, 0.014, 0.003],
        9,
    )
    tail = join(
        *(
            vane(
                (-0.094, 0.018, q * 0.026),
                (-0.448 + 0.048 * q * q, 0.017 - 0.016 * q * q, 0.147 * q),
                0.031,
                0.013,
            )
            for q in np.linspace(-1.0, 1.0, 12)
        )
    )
    arm, vanes = wing()
    with s.scope(lambda c: glide(c.t)):
        s.add(torso, surf=walnut)
        s.add(nape, surf=rufous)
        s.add(beak, surf=mat("a5753f", 0.017, 0.614))
        s.add(tail, lambda c: Y(0.109 * sin(c.t * 3.71)), primaries)
        for side in (-1, 1):
            with s.scope(lambda c, k=side: stroke(c.t, k)):
                s.add(arm, surf=walnut)
                s.add(vanes, surf=primaries)
