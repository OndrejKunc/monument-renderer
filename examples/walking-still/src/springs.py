"""Two impulses per foot. The heel splits the surface on entry, then
the forefoot sends out a second crest as it rolls into full support.
All launch points are in pool coordinates, not fixed to the following foot.
"""

from functools import lru_cache
from math import tau
import numpy as np
from scipy.optimize import brentq
from monument.geometry import Shape, ball, gridcols, mat
from monument.space import T, series
from score import step, travel


@lru_cache(1)
def contacts():
    from walker_pose import pose

    impacts = []
    for k in range(14):
        strike = brentq(lambda t: step(t) - k, 0.0, 10.0)

        def point(t, fore):
            actor = pose(t, step(t))
            if fore:
                return actor.left_foot if k % 2 else actor.foot
            return actor.left_heel if k % 2 else actor.heel

        # The toe socket sits some 14 mm above the pad. Both events are
        # measured against the actual 21 mm surface, including on the ramp.
        for fore, height, lo, hi in ((False, 0.021, -0.177, -0.018), (True, 0.035, 0.008, 0.163)):
            when = brentq(lambda t: point(t, fore)[1] - height, strike + lo, strike + hi)
            q = point(when, fore)
            x = float(q[0]) + travel(when) - travel(0.0)
            impacts.append((x, float(q[2]), when, float(fore)))
    return tuple(impacts)


def recent(t):
    flags = [(0.0, 0.0, -20.0, 0.0)] * 4
    for hit in contacts():
        if hit[2] > t:
            break
        flags.append(hit)
    return flags[-4:]


def crown():
    """A sheet with rolled lips; each angular sector has its own breakup."""
    n = 373
    cols = 26
    u, theta = np.meshgrid(np.linspace(0, 1, cols), tau * np.arange(n) / n)
    ring = np.stack([np.cos(theta), u, np.sin(theta)], -1)
    uv = np.stack([u, theta], -1)
    faces = gridcols(cols, n + 1) % int(n * cols)
    return Shape(ring, faces, ring, uv)


def jet():
    # One connected flight and its swollen free end. Extra longitudinal
    # resolution at the tip lets the bulb detach without a change of mesh.
    n = 9
    spine = np.r_[np.linspace(0.0, 0.858, 19), np.linspace(0.879, 1.0, 15)]
    theta, r = np.meshgrid(tau * np.arange(n) / n, spine)
    m = np.stack([np.cos(theta), r, np.sin(theta)], -1)
    return Shape(m, gridcols(n, len(spine), True), m)


def impact(s):
    sheet = crown()
    stream = jet()
    seedling = ball(12, 8)
    rng = np.random.default_rng(5432)
    for k, (x, z, t, fore) in enumerate(contacts()):
        # Between water entry and full support the heel still has forward
        # speed. Use a short fan of launches along its actual swept path.
        if not fore:
            end = contacts()[k + 1]
            run = end[0] - x - 0.147
            depth = end[1] - z
            for q in (0.27, 0.93):
                s.add(
                    sheet,
                    T(x + run * q, 0.021, z + depth * q),
                    mat("477283", 0.1, 0.07, 0.0, 0.0, 428, t + 0.092 * q, fore),
                )
        else:
            s.add(sheet, T(x + 0.017, 0.021, z), mat("477283", 0.1, 0.07, 0.0, 0.0, 428, t, fore))
        n = (356 if k < 9 else 121) if not s.small else 89
        angle = rng.uniform(-np.pi, np.pi, n)
        fraction = rng.random(n)
        radius = rng.uniform(0.31, 1.31, n)
        h = rng.uniform(0.22, 1.46, n)
        h *= 0.627 + 0.497 * np.sin(angle) ** 2
        if fore:
            centre = x + 0.021
            vx = radius * np.cos(angle) + 0.154
            a = centre + 0.054 * np.cos(angle)
            b = z + 0.049 * np.sin(angle)
            delay = fraction * 0.053
        else:
            h *= 0.46 + 0.64 * np.sqrt(fraction)
            vx = radius * np.cos(angle) + 0.837 * (1.0 - fraction)
            a = x + run * (1.0 - (1.0 - fraction) ** 1.72) + 0.043 * np.cos(angle)
            b = z + 0.037 * np.sin(angle) + fraction * depth
            delay = 0.107 * fraction
        vz = np.sin(angle) * radius
        d = np.column_stack([a, np.full(n, 0.0186), b])
        width = np.clip(rng.lognormal(-7.09, 0.591, n), 0.00026, 0.00234)
        # A fine, near-spherical tail follows the larger wet rim.
        size = np.column_stack([width, width * (1.027 + 0.209 * h), width])
        s.add(
            seedling,
            series(d, size),
            mat("92b5c9", 0.1, 0.14, 0.0, 0.0, 421),
            extra=np.column_stack((vx, h, vz, t + delay)),
        )
        # A few of the initial streams hold together for the first 60 ms.
        # They share launch points and angles with the individual beads.
        j = np.flatnonzero((radius > 0.39) & (radius < 1.17) & (abs(np.sin(angle)) > 0.33))[
            : 29 if k < 9 else 15
        ]
        launch = np.column_stack(
            (np.hypot(vx[j], vz[j]), 0.61 + 0.56 * h[j], np.arctan2(vz[j], vx[j]), t + delay[j])
        )
        s.add(
            stream,
            series(d[j], np.ones_like(d[j])),
            mat("bfdfff", 0.03, 0.12, 0.0, 0.0, 429),
            extra=launch,
        )
