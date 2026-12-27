"""Lighting interface for launch_path.py and ignition_lens.wgsl.

For the pad, install the flow volume once and set c.sun=ignition.SUN.
At altitude use terra.install instead. Both rigs should use
launch_path.prime_fx(c) followed by light(c) on each shutter sample.
"""

from math import sin
import numpy as np
from ignition_solver import SUN, atmosphere
from space import unit, v, smooth
from launch_path import BURN, LIGHT


def install(scene, sun=SUN):
    """The vapour atlas contains the direct visibility of this particular sun."""
    if np.linalg.norm(sun) < 1e-6:
        raise ValueError("Sun direction is degenerate")
    scene.atlas = atmosphere() if np.array_equal(v(sun), SUN) else atmosphere(tuple(unit(v(sun))))
    return scene


def light(c, first=0, power=1.0, vapour=1.0):
    """Place reflected firelight. Reserve four consecutive lamps and aux[3].

    power controls flame radiance together with its illumination of surfaces.
    vapour scales the optical thickness of the simulated steam. At altitude
    only the core and its boosters contribute lights.
    """
    if first not in (0, 1, 2):
        raise ValueError("Expected four adjacent lamp slots")
    t = c.t
    pos, axis, right = c.aux[:3, :3]
    main, boost, rise = c.aux[:3, 3]
    pad = c.type == 445
    c.aux[3] = (first + 1, power, vapour, 445.0)
    warm = (1.0 - smooth(BURN + 0.14, BURN + 0.57, t)) * main
    lift = boost * (1.0 - smooth(LIGHT + 0.11, LIGHT + 0.48, t))
    rr = 1.0 + 0.037 * sin(137.1 * t) + 0.03 * sin(88.52 * t)
    primary = main * v([0.93, 0.788, 0.739]) + warm * v([1.51, 0.612, 0.107])
    if not pad:
        primary = main * v([0.75, 0.79, 1.0])
    c.lamp(first, pos - 1.42 * axis, primary * (39.0 * power * rr), 1.31)
    spread = (boost + lift * 0.567) * power * rr
    c.lamp(first + 1, pos - 3.91 * axis, v([1469.0, 648.0, 168.0]) * spread, 4.76)
    if pad:
        contact = 1.0 - smooth(13.0, 89.0, float(rise))
        delay = smooth(BURN + 0.41, BURN + 0.91, t) * 0.081 + smooth(LIGHT + 0.21, LIGHT + 0.573, t)
        e = power * delay * contact
        for j, k in enumerate((-1.0, 1.0)):
            pulse = 1.0 + 0.105 * sin(47.2 * t + 3.19 * k) + 0.053 * sin(113.5 * t + 1.48 * k)
            c.lamp(first + 2 + j, [k * 26.7, 5.6, 0.0], v([646.0, 221.0, 51.0]) * pulse * e, 5.25)
    else:
        for j, k in enumerate((-1.0, 1.0)):
            c.lamp(
                first + 2 + j,
                pos - 2.64 * axis + right * 3.144 * k,
                v([97.0, 48.0, 17.0]) * spread,
                2.7,
            )
    return c
