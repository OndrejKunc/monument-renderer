"""Equilibrium cuts for the families lining the stair.

The free length below each sash is settled once, in the same projective
cloth system as the traveller. There is no walking cycle to bake. The
cloth follows a fixed stance at the floor and moves with the hips and the
wind during the shot. Seam tape, embroidery, tassels and knots all sample
this one equilibrium surface before their blend weights are packed.
"""

from functools import lru_cache
from math import cos, pi, sin, tau

import numpy as np

from walker_form import ramp

YOKE = 0.938


def hemheight(s):
    if s % 4 in (1, 2) or s % 3 == 0:
        return 0.083 + 0.018 * cos(2.94 * s)
    return 0.177 + 0.043 * sin(s * 3.1)


def cut(s, kneel, width, weight, top, bottom, u, t):
    """Arc lengths are authored at the individual belt, seat and hem."""
    spread = 0.111 * sin(4.27 * s)
    turn = sin(5.72 * s) * 0.341
    yaw = u + 0.147 * np.sin(2.0 * u + 0.418 * s) + 0.058 * np.cos(4.0 * u + 0.141 * s)
    a = yaw * (8 + s % 4) + 0.211 * np.sin(3.0 * yaw + s + 1.82 * t) + 0.18 * s
    wrinkle = (
        np.sin(a + turn * t) + 0.39 * np.sin(2.0 * a - 0.24 * t) + 0.31 * np.cos(6.0 * u + 0.83 * s)
    )
    c, d = np.cos(u), np.sin(u)
    hip = ramp(0.0, 0.181, t)
    waist = 0.016 * np.cos(2.0 * u + 0.731 * s) * np.exp(-(((t - 0.086) / 0.106) ** 2))
    raw_y = top + (bottom - top) * t
    if kneel:
        # The weight tips back onto one heel. The tapestry is taut over
        # two offset knees, with a folded return between them.
        bias = 0.036 * cos(s)
        seat = 0.095 * hip + 0.071 * t + 0.114 * t**3
        back = 0.149 + 0.041 * hip + 0.061 * t * t
        z0 = 0.161 + 0.043 * hip + 0.052 * t * t
        knee = ramp(0.21, 0.83, t)
        hipwise = 1.0 - ramp(0.0, 0.59, t)
        radial = 0.011 * wrinkle * (0.26 + 0.72 * hip + 0.403 * t**3)
        radial += 0.011 * np.sin(15.0 * u + 2.331 * s) * t**4
        radial += 0.0023 * np.sin(39.0 * t + 3.0 * d + 0.417 * s) * hip
        z = (z0 * (1.0 + (width - 1.0) * (0.487 + 0.354 * hipwise)) + radial) * d
        front = ramp(0.023, 0.87, c)
        x = (0.134 * hipwise + seat + radial) * c
        x = np.where(c < 0.0, (back + radial) * c, x)
        x -= 0.037 * t + 0.014 * t * t
        rise = np.exp(-(((abs(z) - 0.127) / 0.084) ** 2))
        # A pair of rounded kneecaps underneath a taut bridge of cloth,
        # with one knee taking a little more of the weight of the torso.
        joint = 0.804 + 0.051 * cos(0.39 * s) * np.tanh(12.0 * z)
        bulge = np.exp(-(((t - joint) / 0.183) ** 2))
        tuck = np.exp(-(((t - 0.531) / 0.141) ** 2))
        wrinkle0 = 0.011 * np.cos(31.0 * t + 7.13 * d + 0.813 * s)
        x += front * (0.081 * rise * bulge - 0.039 * tuck + 0.021 * bulge + wrinkle0 * bulge)
        z += d * (0.023 * bulge - 0.016 * tuck + 0.017 * t**6)
        x += front * (
            0.108 * rise * knee
            - 0.076 * knee * np.exp(-((z / 0.096) ** 2))
            + bias * np.tanh(14.0 * z)
        )
        z += 0.018 * t * d + 0.017 * np.sin(2.0 * u + 0.251 * s) * t
        y = (
            raw_y
            + (0.034 * rise + 0.012 * d) * front * np.sin(pi * t)
            + 0.0041 * wrinkle * np.sin(pi * t)
        )
    else:
        hipline = 0.0127 * np.exp(-(((t - 0.207) / 0.183) ** 2))
        loose = 0.017 + 0.011 * cos(2.63 * s)
        front = 0.148 + 0.025 * hip + hipline + t * (0.016 + loose)
        z0 = 0.174 + 0.033 * hip + 0.007 * hipline + t * (0.011 + loose)
        # Long vertical folds, off-centre from the knot. The foot that
        # stands further forward pulls only its half of the garment.
        reach = 0.689 * spread * np.tanh(4.37 * d) * hip * (0.187 + 0.813 * t)
        crease = 0.0162 * wrinkle * (0.411 + 0.29 * hip + 0.63 * t)
        crease += 0.0032 * np.cos(18.0 * u - 1.071 * t + s) * t
        crease += waist
        x = 0.014 + (front + 0.087 * (weight - 1.0) + crease) * c + reach
        z = (z0 * (1.0 + (width - 1.0) * (0.517 + 0.411 * (1.0 - t))) + crease) * d
        z += t * t * (0.011 * sin(s) + 0.0065 * np.sin(3.0 * u + 0.127 * s))
        y = raw_y + 0.006 * np.sin(3.0 * u + 0.781 * s) - 0.027 * t * np.cos(u + 0.527 * s)
        y += 0.013 * np.sin(2.0 * u - 0.683 * s) * t + 0.012 * t * t * np.sin(7.0 * u + 0.79 * s)
    return np.stack((x, y, z), -1)


@lru_cache(maxsize=87)
def settle(seed, kneel, width, weight, bottom, pleat=True):
    # Reuse the lead actor's four directional constraints, bending terms,
    # and sparse solve. Every style supplies its own rest lengths.
    from walker_drape import COLS, ROWS, length, operators

    t = np.linspace(0.0, 1.0, ROWS)[:, None]
    u = tau * np.arange(COLS) / COLS
    rest = cut(seed, kneel, width, weight, YOKE, bottom, u, t)
    if not pleat:
        return rest
    rest = rest.reshape(-1, 3)
    solve, edges, force, d, pin, memory = operators(rest)
    p = rest.copy()
    down = np.array([[0.0, -0.00063, 0.0]])
    load = np.repeat(0.193 + 0.227 * (1.0 - t), COLS, axis=1).reshape(-1, 1)
    target = (
        rest * pin
        + down
        + memory * np.repeat(0.174 + 0.417 * (1.0 - t) ** 2, COLS, axis=1).reshape(-1, 1)
    )
    if kneel:
        # A low bias load draws the hanging front of the cloth across
        # both knees. Keep the hem on the stone and let it spread laterally.
        direction = np.repeat(np.sin(u[None, :] + 0.453 * seed), ROWS, axis=0) * np.sin(pi * t)
        target[:, 2] += 0.00091 * direction.ravel()
    for _ in range(19):
        stretch = edges @ p
        allowed = d / np.maximum(length(stretch)[:, None], 1.0e-7)
        p = solve(p + (rest - p) * load + target + force @ (stretch * allowed))
        if kneel:
            p[:, 1] = np.maximum(bottom, p[:, 1])
            p[-COLS:, 1] = bottom
    grid = p.reshape(ROWS, COLS, 3)
    if not np.all(np.isfinite(grid)):
        raise ValueError("Invalid draped garment")
    return grid


def garment(surface, y, u, bottom):
    """Periodic samples in the finished fabric, including across its seam."""
    rows, cols = surface.shape[:2]
    h = np.minimum((rows - 1.0) * np.clip((YOKE - y) / (YOKE - bottom), 0.0, 1.0), rows - 1.00001)
    w = (u / tau % 1.0) * cols
    i, j = np.floor(h).astype(int), np.floor(w).astype(int)
    a, b = (h - i)[..., None], (w - j)[..., None]
    j1 = (j + 1) % cols
    p = surface[i, j % cols] * (1.0 - b) + surface[i, j1] * b
    q = surface[i + 1, j % cols] * (1.0 - b) + surface[i + 1, j1] * b
    return p * (1.0 - a) + q * a
