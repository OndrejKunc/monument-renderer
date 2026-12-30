"""Walking Still • loom, cutting table and mobile cloth panels.

The long hems have their own vertex pass. Each cross-section is swept around
the changing position of both lower limbs, still following the same hip and
knee matrices as the underlying trousers.
"""

from math import pi

import numpy as np

from monument.geometry import Shape, gridcols, ribbon, join, cube, drum, ball
from monument.space import I, T, S, X, Y, Z, unit, v
from walker_cloth import edge, leg_wrap, loop, trunk
from walker_form import ARM, FOREARM, SHIN, THIGH, CHEST, PELVIS, OTHER, side, ramp, along
from walker_mesh import rings, strands


def gown(actor, length, tint, border, pattern=0, width=1.0, pleats=19, asym=0.0):
    """Pleated, bound skirt. The front fold is doubled around the placket."""
    u = np.linspace(0, 1, 55)[:, None]
    t = np.linspace(-pi, pi, 177)[None, :-1]
    co, si = np.cos(t), np.sin(t)
    drape = (
        0.019 * np.sin(3 * t - 0.4) + 0.011 * np.sin(5 * t) + asym * (0.36 - 0.61 * co + 0.29 * si)
    )
    y = 0.942 - u * (length + drape)
    fold = np.sin(pleats * t + 1.6 * np.sin(3 * t) + 1.4 * u) + 0.36 * np.sin(
        pleats * 2 * t - 1.6 * u
    )
    r = 0.151 + 0.041 * np.sin(1.48 * u) + 0.013 * fold * (0.43 + 0.58 * u)
    extent = 0.201 + 0.036 * np.sin(1.4 * u) + 0.01 * fold
    x = 0.017 + r * co * (1 + 0.249 * u)
    z = extent * si * width
    panel = np.stack((x, y, z), axis=-1)
    fabric = actor.material(140, tint, rough=0.672, wear=0.214, arg=length, opt=pattern)
    edge_mat = actor.material(
        141, border, 0.38 if pattern else 0.09, 0.476, wear=0.143, arg=length, opt=pattern
    )
    leg_wrap(actor, rings(panel, flip=False), fabric, 0.71)
    for index in (-1, -3):
        leg_wrap(actor, loop(panel[index], 0.0032), edge_mat, 0.71)
    if pattern:
        for index in (-6, 88, 91):
            path = panel[index] if index < 0 else panel[:, index]
            trim = loop(path, 0.002) if index < 0 else ribbon(path, 0.0021, 7)
            leg_wrap(actor, trim, edge_mat, 0.71)
    return panel


def trail(
    actor, tint, border, *, width=0.39, length=0.789, reach=0.443, hem=0.017, pattern=0, fray=0
):
    """A woven cloth panel hanging behind the two shoulder points. The ambient
    channel carries contact shadows at the gathers, never a screen-space mask.
    """
    u = np.linspace(0, 1, 51)[:, None]
    t = np.linspace(-1, 1, 81)[None, :]
    fold = np.sin(19 * t + 0.84 * np.sin(t * 7) + 4 * u) + 0.48 * np.sin(39 * t - 1.16 * u)
    width = 0.209 + (width - 0.209) * u
    x = -0.085 - 0.119 * (1 - t * t) - reach * u**1.25 + 0.026 * fold
    x -= 0.094 * np.sin(pi * u) * t * t
    x += (0.109 - 0.077 * t * t) * (1.0 - ramp(0.001, 0.143, u))
    y = 1.352 - 0.033 * t * t - u * length + 0.054 * t * t * u - 0.015 * fold
    y += hem * u**4 * (0.36 * np.sin(t * 24) + np.sin(t * 11.31))
    z = (width - 0.059 * (1.0 - ramp(0.001, 0.132, u))) * t + 0.023 * np.cos(5.5 * u + t * 4.31)
    p = np.stack((x, y, z), axis=2)
    material = actor.material(142, tint, rough=0.64, wear=0.233, arg=length, opt=pattern)
    trim = actor.material(142, border, 0.26, 0.546, wear=0.147, arg=length, opt=0)
    shell = Shape(p, gridcols(len(t[0]), len(u)), ambient=0.83 + 0.11 * np.sin(19 * t + 4 * u))
    trunk(actor, shell, material)
    for line in (p[-1], p[-3], p[:, 0], p[:, -1]):
        trunk(actor, ribbon(line, 0.0032, 6), trim)
    if fray:
        rng = np.random.default_rng(8143)
        roots = p[-1, rng.integers(0, p.shape[1], fray)]
        u = np.linspace(0, 1, 5)[None, :, None]
        length = rng.uniform(0.017, 0.068, (fray, 1, 1))
        points = roots[:, None] + length * u * v([-0.94, -0.87, 0.011])
        points[:, :, 2] += 0.0031 * np.sin(np.arange(fray)[:, None] + 0.17 * u[:, :, 0])
        radius = rng.uniform(0.00072, 0.0018, (fray, 1)) * (1.013 - u[:, :, 0])
        trunk(actor, strands(points, radius, 3), trim)
    return p


def tunic(actor, tint, border, *, pattern=0, drop=0.038, button=False):
    """Quilted or woven cut from waist to collar with raised placket."""
    u = np.linspace(0, 1, 54)[:, None]
    t = np.linspace(0, 2 * pi, 153)[None, :-1]
    co, si = np.cos(t), np.sin(t)
    h = 0.905 + 0.502 * u
    y = h - drop * (1.0 - u) ** 2 + 0.013 * np.sin(3 * t + 0.47) * (1 - u)
    levels = [0.905, 0.933, 1.016, 1.13, 1.231, 1.294, 1.343, 1.381, 1.407]
    r = np.interp(h, levels, [0.163, 0.153, 0.149, 0.163, 0.167, 0.155, 0.137, 0.116, 0.103])
    z = np.interp(h, levels, [0.208, 0.194, 0.193, 0.2, 0.208, 0.218, 0.221, 0.166, 0.095])
    wrinkle = 0.0032 * np.sin(t * 16 + u * 5) + 0.0037 * np.cos(24 * u + 4 * t + np.sin(11 * t))
    qx = 0.018 + (r + wrinkle) * np.sign(co) * abs(co) ** 0.771
    qz = (z + wrinkle) * np.sign(si) * abs(si) ** 0.722
    q = np.stack((qx, y, qz), axis=2)
    mat = actor.material(143, tint, rough=0.631, wear=0.217, arg=1, opt=pattern)
    trim = actor.material(109, border, 0.54 if pattern else 0.127, 0.449)
    trunk(actor, rings(q), mat)
    for i in [0, -1]:
        edge(actor, q[i], 0.0053, trim, True)
    if button:
        for side0 in (-1, 1):
            path = q[:, side0 * 5].copy()
            path[:, 0] += 0.005
            edge(actor, path, 0.0031, trim)
            for i in range(7):
                at = path[11 + 5 * i]
                trunk(
                    actor, drum(19, 0.094).place(T(at) @ Z(pi / 2) @ S(0.012, 0.008, 0.012)), trim
                )
                trunk(
                    actor, ball(12, 7).place(T(at + [0.006, 0, 0]) @ S(0.004, 0.008, 0.008)), trim
                )
    return q


def sash(actor, tint, border, *, width=0.117, sign=1, pattern=0):
    """Bias braid, around one shoulder to the opposite hip."""
    t = np.linspace(0, 2 * pi, 205)[None, :]
    u = np.linspace(-1, 1, 21)[:, None]
    co, si = np.cos(t), np.sin(t) * sign
    y = 1.153 + 0.232 * si + 0.5 * width * u * abs(co) ** 0.67
    y += 0.023 * np.maximum(si, 0.0) ** 6
    level = [0.905, 0.933, 1.016, 1.13, 1.231, 1.294, 1.343, 1.381, 1.407]
    r = np.interp(y, level, [0.163, 0.153, 0.149, 0.163, 0.167, 0.155, 0.137, 0.116, 0.103]) + 0.013
    w = np.interp(y, level, [0.208, 0.194, 0.193, 0.2, 0.208, 0.218, 0.221, 0.166, 0.095]) + 0.013
    # Match the chest superellipse along the bias. Near the shoulder the
    # scarf turns inwards and the extra width lives across the collarbone.
    qz = np.sign(si) * abs(si) ** 0.822 * (0.181 - 0.037 * u)
    qz *= 1.0 - 0.269 * ramp(1.348, 1.403, y)
    z = np.clip(qz, -w, w)
    turn = 1.0 - ramp(0.934, 1.0, abs(si))
    x = 0.018 + turn * (
        0.004 * np.sin(5.41 * u + si * 3) * co
        + r * np.sign(co) * np.maximum(0.009, 1.0 - abs(z / w) ** 2.808) ** 0.36
    )
    q = np.stack((x, y, z), axis=-1)
    material = actor.material(143, tint, rough=0.586, wear=0.161, arg=2, opt=pattern)
    trim = actor.material(109, border, 0.42, 0.424)
    trunk(actor, Shape(q, gridcols(len(t[0]), len(u))), material)
    for i in (0, -1):
        edge(actor, q[i], 0.003, trim)


def band(actor, at, bone, tint, width=0.066, depth=0.0, stripe=None, flute=0.0):
    a = actor.form
    root, end = {
        FOREARM: (a.elbow, a.wrist),
        ARM: (a.shoulder, a.elbow),
        THIGH: (a.hip, a.knee),
        SHIN: (a.knee, a.ankle),
    }[bone]
    radius = np.interp(
        at,
        [0.13, 0.205, 0.28, 0.4, 0.48, 0.56, 0.68, 0.82],
        [0.051, 0.065, 0.073, 0.064, 0.071, 0.089, 0.111, 0.105],
    )
    if bone in (ARM, FOREARM):
        radius = np.interp(
            at, [0.899, 0.981, 1.081, 1.178, 1.273], [0.044, 0.062, 0.066, 0.081, 0.099]
        )
    for k, j in [(1, 0), (-1, OTHER)]:
        origin = side(root + (end - root) * (at - root[1]) / (end[1] - root[1]), k)
        m = along(side(root - end, k), [0, 0, 1])
        u = np.linspace(0, 1, 14)[:, None]
        t = np.linspace(0, 2 * pi, 65)[None, :-1]
        r = (radius + depth + 0.00235 * np.sin(3 * t)) * np.minimum(
            0.99, 0.66 + 3.3 * np.sin(pi * u)
        )
        r += flute * np.sin(18 * u + 1.47 * np.cos(t * 2))
        y = width * (u - 0.5) + 0.0017 * np.sin(t * 3.0)
        q = np.stack((r * np.cos(t), y, r * np.sin(t)), axis=2) @ m.T + origin
        actor.sew(rings(q), actor.material(106, tint, 0.19, 0.54, wear=0.26), bone + j)
        if stripe:
            trim = actor.material(109, stripe, 0.637, 0.417, wear=0.126)
            for i in [2, -3]:
                actor.sew(loop(q[i], 0.0035), trim, bone + j)


def lapels(actor, tint, trim, width=0.047):
    for k in (-1, 1):
        knots = np.array(
            [
                [0.197, 1.083, 0.0],
                [0.199, 1.163, 0.056 * k],
                [0.188, 1.295, 0.09 * k],
                [0.163, 1.341, 0.124 * k],
                [0.115, 1.408, 0.115 * k],
                [-0.016, 1.42, 0.103 * k],
            ]
        )
        u = np.linspace(0, 1, 31)
        tt = np.linspace(0, 1, len(knots))
        center = np.stack([np.interp(u, tt, x) for x in knots.T], axis=1)
        w = np.linspace(0, 1, 11)
        q = center[:, None, :] + w[None, :, None] * v([-0.009, -0.022, width * k])
        q[:, :, 0] += 0.008 * np.sin(w * pi)
        q[:, :, 2] += k * 0.019 * np.sin(3.21 * pi * u[:, None])
        trunk(actor, Shape(q, gridcols(len(w), len(u))), actor.material(105, tint, rough=0.68))
        edge(actor, q[:, 0], 0.0037, actor.material(106, trim, rough=0.51))
