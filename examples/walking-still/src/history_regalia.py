"""Hand-worked wire and stone inlays, formed to the ruler's arms."""

from math import pi, tau

import numpy as np
from monument.geometry import ball
from monument.space import S, T, v

from walker_cloth import loop
from walker_form import ARM, FOREARM, OTHER, along
from walker_gear import Fittings
from walker_mesh import rings


def bracelets(actor, gold, lapis, turquoise):
    """The wide sleeve bind encloses the seam on the fitted linen shirt.

    The cuff is a separate tapered cone around the forearm. The two rims
    turn under toward the skin so a low angle never sees an open tube.
    """
    coral = actor.material(109, "c54a28", 0.24, 0.343, wear=0.144)
    a = actor.form
    # Long axis, start and stop levels, ellipse at the ends. The sleeve
    # edge is cut horizontally. The wrist follows the bones of the arm.
    for profile in (
        (ARM, a.shoulder, a.elbow, 1.128, 1.206, 0.062, 0.089, 0.065, 0.084),
        (FOREARM, a.elbow, a.wrist, 0.916, 0.998, 0.038, 0.054, 0.035, 0.05),
    ):
        _form(actor, profile, gold, lapis, turquoise, coral)


def _form(actor, profile, gold, lapis, turquoise, coral):
    arm, high, low, lo, hi, xlo, xhi, zlo, zhi = profile
    full = arm == ARM
    basis = np.eye(3) if full else along(high - low, (0.0, 0.0, 1.0))
    length = (hi - lo) * np.linalg.norm(high - low) / (high[1] - low[1])
    mid = high + (low - high) * ((0.5 * (lo + hi) - high[1]) / (low[1] - high[1]))
    for k, j in ((1, 0), (-1, OTHER)):
        fittings = Fittings(actor, arm + j)

        def station(t, u, d=0.0, k=k):
            bulge = 0.002 * np.sin(pi * u) + d
            rx = xlo + (xhi - xlo) * u + bulge
            rz = zlo + (zhi - zlo) * u + bulge
            x = rx * np.cos(t)
            z = rz * np.sin(t)
            if full:
                y = (u - 0.5) * (hi - lo)
                z += (u - 0.5) * (hi - lo) * (high[2] - low[2]) / (high[1] - low[1])
            else:
                y = (u - 0.5) * length
                x -= 0.0025
                z += 0.0027
            p = np.stack(np.broadcast_arrays(x, y, z), axis=-1) @ basis.T + mid
            p[..., 2] *= k
            return p

        t = np.linspace(0.0, tau, 88, endpoint=False)[None, :]
        cut = v(
            [
                0.023,
                0.0,
                0.019,
                0.067,
                0.137,
                0.203,
                0.315,
                0.489,
                0.605,
                0.804,
                0.9,
                0.973,
                1.0,
                0.968,
            ]
        )[:, None]
        lip = np.zeros_like(cut)
        lip[:3, 0] = (-0.031, -0.006, -0.001)
        lip[-2:, 0] = (-0.004, -0.027)
        rim = station(t, cut, lip)
        fittings.mesh(rings(rim, flip=k < 0), lapis if full else gold)
        cadence = 26 if full else 15
        for u, r, metal in (
            (0.067, 0.0037, gold),
            (0.17, 0.0021, turquoise if not full else gold),
            (0.836, 0.0021, turquoise if not full else gold),
            (0.939, 0.0037, gold),
        ):
            fittings.mesh(loop(station(t[0], u), r), metal)
        for i in range(cadence):
            centre = i * tau / cadence + 0.089
            phase = centre + pi / cadence * v([-0.82, 0.0, 0.82, 0.0, -0.82])
            path = station(phase, v([0.51, 0.797, 0.51, 0.223, 0.51]), 0.001)
            fittings.cable(path, 0.0017, gold if full else lapis, 5)
            focal = station(centre, 0.514, 0.0011)
            fittings.mesh(
                ball(7, 4), turquoise if i % 3 else coral, T(focal) @ S(0.0034, 0.007, 0.0034)
            )
        fittings.send()


def uraeus(g, gold, lapis, carnelian):
    """Raised cobra with a fan hood and the rolled body on the diadem."""
    from monument.space import X, Z

    from walker_mesh import tube

    # The collar rests between the brows. The hood reverses its curve
    # before the head leans out over the rail.
    g.disk([0.151, 1.628, 0], 0.024, 0.008, gold, Z(pi / 2))
    g.disk([0.157, 1.628, 0], 0.017, 0.006, lapis, Z(pi / 2))
    g.mesh(ball(16, 12), carnelian, T(0.163, 1.627, 0) @ S(0.008, 0.015, 0.011))
    hood = tube(
        [
            (0.157, 1.633, 0.007, 0.008),
            (0.149, 1.648, 0.007, 0.009),
            (0.141, 1.662, 0.006, 0.016),
            (0.14, 1.675, 0.006, 0.021),
            (0.143, 1.688, 0.005, 0.023),
            (0.146, 1.699, 0.006, 0.017),
            (0.151, 1.706, 0.006, 0.009),
            (0.153, 1.709, 0.002, 0.003),
        ],
        32,
    )
    g.mesh(rings(hood), gold)
    for k in (-1, 1):
        for i in range(3):
            g.cable(
                [
                    [0.147, 1.666 + i * 0.008, 0.002 * k],
                    [0.146, 1.671 + i * 0.008, (0.011 + i * 0.001) * k],
                    [0.143, 1.676 + i * 0.007, (0.017 + i * 0.001) * k],
                ],
                0.0013,
                lapis,
                5,
            )
        g.cable(hood[:, k * 8], 0.0021, gold, 6)
    g.mesh(ball(19, 12), gold, T(0.156, 1.702, 0) @ Z(-0.33) @ S(0.016, 0.008, 0.01))
    for k in (-1, 1):
        g.mesh(
            ball(9, 6),
            carnelian,
            T(0.161, 1.703, 0.0081 * k) @ X(pi / 2) @ S(0.0026, 0.0023, 0.0026),
        )
    g.cable([[0.16, 1.696, 0], [0.166, 1.696, 0], [0.17, 1.695, 0.0]], 0.001, lapis, 5)
