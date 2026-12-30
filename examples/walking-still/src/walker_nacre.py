"""The machine in her human form. A miniature camera obscura in each ear,
and the very same vanes that came out of the phone folded into a clasp.
All pieces share the skin's reveal front and follow their own joint.
"""

from math import pi, tau, cos, sin

import numpy as np

from monument.geometry import ball, ribbon
from monument.space import T, S, X, Y, Z, v
from walker_gear import Fittings, basis
from walker_form import CHEST, HEAD


def finish(actor, code=0):
    def m(i, color, metal, glow=0.0):
        return actor.material(160 + i, color, metal, 0.229, glow, wear=0.056, arg=code)

    return (
        m(0, "102940", 0.81),
        m(1, "ffcc76", 0.89),
        m(2, "84f9fb", 0.36, 0.63),
        m(3, "ffa143", 0.34, 0.83),
        m(4, "5cb4e5", 0.62, 0.11),
    )


def aperture(parts, finish, r):
    dark, gold, blue, hot, glass = finish
    parts.disk((0, -0.153 * r, 0), r, 0.42 * r, dark, n=56)
    for h, size, w, tint in (
        (0.015, 1.0, 0.049, gold),
        (0.081, 0.871, 0.033, blue),
        (0.134, 0.717, 0.053, gold),
        (0.183, 0.537, 0.039, hot),
    ):
        parts.hoop((0, h * r, 0), size * r, w * r, tint, n=56)
    parts.mesh(ball(38, 22), glass, T(0, 0.026 * r, 0) @ S(0.71 * r, 0.144 * r, 0.71 * r))
    for j in range(24):
        turn = j * tau / 24
        x = 0.824 * r * cos(turn)
        z = 0.824 * r * sin(turn)
        parts.box(
            (x, 0.123 * r, z), (0.11 * r, 0.041 * r, 0.029 * r), gold if j % 3 else blue, Y(-turn)
        )
    parts.mesh(ball(32, 16), hot, T(0, 0.164 * r, 0) @ S(0.481 * r, 0.173 * r, 0.481 * r))
    parts.mesh(ball(24, 16), dark, T(0, 0.286 * r, 0) @ S(0.254 * r, 0.086 * r, 0.254 * r))
    parts.stud((-0.113 * r, 0.366 * r, 0.131 * r), 0.058 * r, blue)


def clasp(actor, frame):
    from sibyl import feather

    palette = finish(actor, 3)
    dark, gold, blue, hot, glass = palette
    pin = Fittings(actor, CHEST, frame)
    pin.disk((0.0, -0.013, 0.0), 0.0075, 0.018, dark, n=32)
    aperture(pin, palette, 0.0191)
    for sign in (-1, 1):
        for j in range(12):
            wing = feather(j, sign)
            pin.mesh(wing, glass if j % 4 else blue, X(pi / 2) @ S(0.161, 0.147, 0.051))
        for i in range(4):
            t = np.linspace(0, 1, 25)
            x = 0.011 + (0.017 + 0.0091 * i) * t
            z = -0.046 * np.sin(1.43 * t) * (1.0 - 0.103 * i) - 0.013
            y = 0.001 + 0.0017 * t - 0.003 * t * t
            pin.mesh(
                ribbon(np.column_stack((sign * x, y, z)), 0.00079 * (1.0 - 0.63 * t), 6),
                gold if i % 2 else blue,
            )
            pin.stud((sign * x[-1], y[-1], z[-1]), 0.00123, hot)
    pin.send()


def auricle(actor):
    """The little folded wings of an ear cuff. A few gold filaments
    rest against the hair. A pearl hangs from the pierced lower lobe.
    """
    palette = finish(actor)
    dark, gold, blue, hot, glass = palette
    for k in (-1.0, 1.0):
        centre = v([0.036, 1.515, 0.0875 * k])
        joint = basis(centre, [0.372, 0.016, k], [0.0, 1.0, 0.0])
        mounting = Fittings(actor, HEAD, joint)
        aperture(mounting, palette, 0.00973)
        mounting.disk((0, -0.004, 0), 0.0102, 0.0051, dark, n=56)
        mounting.hoop((0, -0.003, 0), 0.0102, 0.00068, gold, n=54)
        mounting.send()
        g = Fittings(actor, HEAD)
        for i in range(6):
            lane = i / 5.0
            u = np.linspace(0.0, 1.0, 32)
            wave = np.sin(pi * u)
            x = 0.036 + (0.018 - 0.079 * lane) * u + 0.0061 * wave
            y = 1.518 + (0.064 - 0.047 * lane) * u + 0.0093 * wave
            z = k * (0.0875 + 0.0071 * wave - 0.0038 * u)
            path = np.column_stack((x, y, z))
            w = (0.52 + wave**0.93) * (1.017 - u) ** 0.624
            g.cable(path, w * 0.00137, gold if i % 2 == 0 else glass, 9)
            # The little spaces between the edge and the shaft catch
            # narrow slices of dark hair, even in a sunlit profile.
            delta = np.column_stack((wave * 0.0021, wave * 0.0019, k * wave * 0.00094))
            g.cable(path + delta, w * 0.00051, blue if i % 2 == 0 else gold, 7)
            g.stud(path[-1], 0.00081, gold if i % 2 else blue, 8)
        # A seed pearl on her lobe, the frame of a faceted glass drop
        # and a scattering of grains between them.
        for i, r in enumerate((0.00219, 0.00164, 0.00119)):
            g.stud((0.042 - 0.0044 * i, 1.492 + 0.0036 * i, k * (0.082 + 0.002 * i)), r, gold)
        u = np.linspace(0.0, 1.0, 32)
        for w in (-1.0, 1.0):
            x = 0.042 + w * 0.0032 * np.sin(pi * u) ** 1.37
            y = 1.492 - 0.0252 * u
            z = k * (0.082 + 0.0021 * np.sin(pi * u) + 0.001 * u)
            path = np.column_stack((x, y, z))
            g.cable(path, 0.000491, gold, 7)
        g.mesh(ball(20, 14), glass, T(0.042, 1.476, k * 0.084) @ S(0.0021, 0.0051, 0.0021))
        g.stud((0.042, 1.466, k * 0.083), 0.00127, blue)
        g.send()
